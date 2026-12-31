"""Plain-assert tests for card_fit.py on an invented repo made in a temporary folder."""
import contextlib
import io
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "task-brief-writer-agent" / "scripts"))
import card_fit  # noqa: E402

FILES = {
    "package.json": '{"scripts": {"test": "vitest run", "dev": "next dev"}}',
    "tsconfig.json": '{"compilerOptions": {"baseUrl": ".", /* note */ "paths": {"@/*": ["src/*"]}}}',
    "src/lib/rate-limit.ts": "export function limit() { return true }\n",
    "src/routes/login.ts": 'import { limit } from "@/lib/rate-limit"\n',
    "src/routes/signup.ts": "import { limit } from '../lib/rate-limit.js'\n",
    "src/routes/reset.ts": 'const { limit } = require("../lib/rate-limit")\n',
    "tests/login.test.ts": 'import { login } from "../src/routes/login"\n',
    "docs/limits.md": "Five tries.\n",
    "jobs/core.py": "X = 1\n",
    "jobs/run.py": "from jobs import core\nfrom .core import X\n",
}
CARD = """BRIEF T-1 | agent builder | size M
Goal: "limit login"
Context to read: {ctx}
May change: {may}
Workspace: {space}
Finished when: {done}
Checks to run: npm test -- login
Limits: no push
Checkpoints: at 40 calls stop
Report back: 1,500 characters
"""
GOOD = dict(ctx="src/routes/signup.ts, src/routes/reset.ts, docs/limits.md", may="src/lib/rate-limit.ts, src/routes/login.ts, tests/login.test.ts",
            space="new worktree on branch t-1 from the latest main", done="npm test -- login passes with a new test")


def repo(git=True):
    d = pathlib.Path(tempfile.mkdtemp())
    for name, text in FILES.items():
        (d / name).parent.mkdir(parents=True, exist_ok=True)
        (d / name).write_text(text, encoding="utf-8")
    if git:
        for cmd in (["init", "-q", "-b", "main"], ["add", "-A"], ["-c", "user.name=x", "-c", "user.email=x", "commit", "-qm", "one"]):
            subprocess.run(["git", "-C", str(d), *cmd], check=True, capture_output=True)
    return d


def run(d, *cards, cmd="check", extra=()):
    names = []
    for i, c in enumerate(cards):
        p = pathlib.Path(tempfile.mkdtemp()) / f"b{i + 1}.txt"
        p.write_text(c, encoding="utf-8")
        names.append(str(p))
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = card_fit.main([cmd, *names, *extra, "--repo", str(d)])
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue() + err.getvalue()


def card(**kw):
    return CARD.format(**dict(GOOD, **kw))


def test_good_card_is_quiet():
    code, out = run(repo(), card())
    assert code == 0 and "nothing found" in out, out


def test_missing_path_names_the_nearest():
    code, out = run(repo(), card(ctx="docs/security/limits.md, src/routes/signup.ts, src/routes/reset.ts"))
    assert code == 1 and "Did you mean docs/limits.md" in out


def test_users_by_alias_relative_and_require():
    out = run(repo(), card(ctx="docs/limits.md", may="src/lib/rate-limit.ts"))[1]
    assert "used by 3 file(s)" in out and "login.ts" in out and "signup.ts" in out and "reset.ts" in out


def test_test_file_not_named():
    assert "tested in tests/login.test.ts" in run(repo(), card(may="src/routes/login.ts"))[1]


def test_python_imports():
    assert card_fit.Repo(repo()).uses["jobs/core.py"] == {"jobs/run.py"}


def test_uncommitted_work():
    d = repo()
    (d / "src/lib/rate-limit.ts").write_text("export function limit() { return false }\n", encoding="utf-8")
    assert "not committed: src/lib/rate-limit.ts" in run(d, card())[1]


def test_unknown_script_and_filter():
    out = run(repo(), card(done="`npm run test:unit -- login` passes"))[1]
    assert "no script 'test:unit'" in out and "Did you mean 'test'" in out
    assert "matches no test file" in run(repo(), card(done="npm test -- billing passes"))[1]
    assert "matches no test file" not in run(repo(), card(done="npm test -- billing passes", may="tests/billing.test.ts"))[1]


def test_main_is_not_a_workspace_and_true_before():
    out = run(repo(), card(space="main", done="docs/limits.md exists"))[1]
    assert "Workspace is the main branch" in out and "true before the agent starts" in out


def test_two_cards_on_one_file_and_order():
    out = run(repo(), card(), card(may="src/lib/", ctx="src/routes/login.ts, src/routes/signup.ts, src/routes/reset.ts"))[1]
    assert "both write src/lib/rate-limit.ts" in out and "which" in out and "only reads" in out


def test_reviewer_may_change_nothing():
    out = run(repo(), card(may="nothing"))[1]
    assert "names no path" not in out
    assert "names no path" in run(repo(), card(may="whatever helps"))[1]


def test_nothing_checked_is_exit_2():
    empty = tempfile.mkdtemp()
    assert run(empty, card())[0] == 2
    assert run("no-such-folder", card())[0] == 2
    assert run(repo(), "")[0] == 2
    assert run(repo(), "just a note\n")[0] == 2
    assert run(repo(), cmd="check", extra=["no-such-card.txt"])[0] == 2


def test_folder_without_git_says_so():
    code, out = run(repo(git=False), card())
    assert "Not a git repo" in out


def test_draft_names_files_users_and_command():
    code, out = run(repo(), cmd="draft", extra=["add a rate limit to login"])
    assert code == 0 and "src/lib/rate-limit.ts" in out and "src/routes/signup.ts" in out and "npm test -- login" in out
    assert run(repo(), cmd="draft", extra=["zzz qqq"])[0] == 2
    assert run(repo(), cmd="draft", extra=["x", "--start", "nope.ts"])[0] == 2
