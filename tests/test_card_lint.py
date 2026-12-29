"""Plain-assert tests for card_lint.py with invented briefs."""
import contextlib
import io
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "task-brief-writer-agent" / "scripts"))
import card_lint  # noqa: E402

GOOD = """BRIEF recipe-search | agent builder | size M
Goal: add a search box to the recipe list ("let people find a recipe by name").
Context to read: src/recipes/List.tsx, src/recipes/api.ts, docs/search.md
May change: src/recipes/ only
Workspace: branch recipe-search made from the latest main
Finished when: `npm test -- recipes` passes and src/recipes/Search.tsx exists
Checks to run: the recipes test folder only
Limits: headless browser only; commit as the repo owner; no push
Checkpoints: commit after each step; at about 30 tool calls write a hand-off note and stop
Report back: at most 1000 characters plus the hand-off note
"""


def lint(text, cap=5000):
    return card_lint.lint(text, cap, 12)


def test_good_brief_passes():
    errors, warnings = lint(GOOD)
    assert errors == [] and warnings == [], (errors, warnings)


def test_template_is_unfilled():
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        assert card_lint.main(["new", "--task", "t1", "--agent", "a"]) == 0
    errors, _ = lint(out.getvalue())
    assert any("unfilled field: Goal" in e for e in errors)
    assert out.getvalue().startswith("BRIEF t1 | agent a")


def test_vague_finish_line():
    errors, _ = lint(GOOD.replace("`npm test -- recipes` passes and src/recipes/Search.tsx exists", "it looks good"))
    assert any("vague" in e for e in errors), errors


def test_nothing_checkable():
    errors, _ = lint(GOOD.replace("`npm test -- recipes` passes and src/recipes/Search.tsx exists",
                                  "the search feature is there for users"))
    assert any("nothing checkable" in e for e in errors), errors


def test_unbounded_write_and_missing_field():
    errors, _ = lint(GOOD.replace("May change: src/recipes/ only", "May change: anything").replace(
        "Workspace: branch recipe-search made from the latest main\n", ""))
    assert any("unbounded" in e for e in errors)
    assert any("Workspace" in e for e in errors)


def test_size_cap_and_paste_warning():
    pasted = GOOD + "```\n" + "\n".join(f"line {i}" for i in range(20)) + "\n```\n"
    errors, warnings = lint(pasted, cap=len(GOOD) + 10)
    assert any("over the" in e for e in errors)
    assert any("pasted block of 20 lines" in w for w in warnings)


def test_bad_task_id_and_cli_exit():
    errors, _ = lint(GOOD.replace("BRIEF recipe-search", "BRIEF recipe search!"))
    assert errors
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / "b.txt"
        p.write_text(GOOD.replace("Goal: add", "Goal:\nadd").replace("Report back: at most 1000 characters plus the hand-off note", "Report back: short"), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = card_lint.main(["lint", str(p)])
        assert rc == 0 and "no size cap" in out.getvalue(), out.getvalue()
