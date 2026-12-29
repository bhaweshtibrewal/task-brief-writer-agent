#!/usr/bin/env python3
"""Task Brief Writer Agent helper: print a blank brief for a coding sub-agent, or lint a filled one.

  new  [--task ID] [--agent NAME] [--size M]        print a blank brief to fill in
  lint FILE [--max-chars N] [--max-paste-lines N]   check a brief; exit 1 on errors (warnings do not fail)

Lint checks:
  errors   a required field is missing or empty; the brief is over the size cap; "Finished when" is vague or has
           nothing checkable; "May change" is empty or unbounded; the task id has bad characters
  warnings pasted content (a long code block or very long lines: pass a path instead); no path in "Context to read";
           no checkpoint or report size given
Defaults: --max-chars 5000 (env CARD_MAX_CHARS), --max-paste-lines 12. Tune both to your agents.
Standard library only.
"""
import argparse
import os
import re
import sys
from pathlib import Path

FIELDS = ["Goal", "Context to read", "May change", "Workspace", "Finished when", "Checks to run", "Limits",
          "Checkpoints", "Report back"]
TEMPLATE = """BRIEF {task} | agent {agent} | size {size}
Goal: <one sentence; quote the requester's words when they gave them>
Context to read: <paths only, the fewest that do the job; no pasted text>
May change: <files or one folder; nothing else>
Workspace: <branch or worktree, made from the latest main>
Finished when: <a command and the result it must show, or a file that must exist>
Checks to run: <only the tests for what this task touches>
Limits: <headless browser only; commit identity; no push unless stated here>
Checkpoints: <commit and one log line after each step; at about N tool calls write a hand-off note and stop>
Report back: <at most N characters plus the hand-off note>
"""
VAGUE = re.compile(r"\b(looks? (good|fine|right|nice)|works( fine| well)?|is done|as needed|properly|"
                   r"when (it is )?ready|nice|clean enough|should be ok|etc)\b", re.I)
CHECKABLE = re.compile(r"`[^`]+`|\bexit (code )?0\b|\b\d+\b|https?://|[\w.-]+/[\w./-]+|\b[\w-]+\.(py|ts|js|md|json|"
                       r"yml|yaml|html|css|csv|txt|sh)\b|\bpass(es)?\b", re.I)
UNBOUNDED = re.compile(r"^\s*(anything|everything|any files?|all files|whatever|\*|\.|/)\s*$", re.I)
PATHISH = re.compile(r"[\w.-]*/[\w./-]+|\b[\w-]+\.\w{1,5}\b")
TASK_RE = re.compile(r"^BRIEF\s+(.+?)\s*(?:\||$)", re.M)


def parse(text):
    fields = {}
    current = None
    for line in text.splitlines():
        m = re.match(r"^([A-Z][A-Za-z ]+?):\s?(.*)$", line)
        if m and m.group(1) in FIELDS:
            current = m.group(1)
            fields[current] = m.group(2).strip()
        elif current and line.strip() and not line.startswith("BRIEF"):
            fields[current] = (fields[current] + "\n" + line.strip()).strip()
    return fields


def lint(text, max_chars, max_paste_lines):
    errors, warnings = [], []
    if len(text) > max_chars:
        errors.append(f"brief is {len(text)} chars, over the {max_chars} cap: pass paths, cut repeats")
    m = TASK_RE.search(text)
    if not m:
        errors.append("first line must start with: BRIEF <task-id>")
    elif not re.fullmatch(r"[\w.\-]{1,64}", m.group(1), re.ASCII):
        errors.append("task id: use letters, digits, dot, underscore or hyphen, 1 to 64 characters")
    f = parse(text)
    for name in FIELDS:
        value = f.get(name, "")
        if not value or (value.startswith("<") and value.endswith(">")):
            errors.append(f"missing or unfilled field: {name}")
    done = f.get("Finished when", "")
    if done and not done.startswith("<"):
        if VAGUE.search(done):
            errors.append("Finished when is vague: name a command and its result, or a file")
        elif not CHECKABLE.search(done):
            errors.append("Finished when has nothing checkable: add a command, a file path or a number")
    may = f.get("May change", "")
    if may and UNBOUNDED.match(may):
        errors.append("May change is unbounded: list files or one folder")
    ctx = f.get("Context to read", "")
    if ctx and not ctx.startswith("<") and not PATHISH.search(ctx):
        warnings.append("Context to read names no path: point at files, do not describe them")
    lines = text.splitlines()
    in_fence, fence_len = False, 0
    for line in lines:
        if line.strip().startswith("```"):
            if in_fence and fence_len > max_paste_lines:
                warnings.append(f"a pasted block of {fence_len} lines: save it to a file and pass the path")
            in_fence, fence_len = not in_fence, 0
        elif in_fence:
            fence_len += 1
    long_lines = sum(1 for line in lines if len(line) > 400)
    if long_lines:
        warnings.append(f"{long_lines} very long line(s): likely pasted content, pass a path")
    if f.get("Checkpoints") and not re.search(r"\d", f["Checkpoints"]):
        warnings.append("Checkpoints gives no number: say after how many tool calls to hand off")
    if f.get("Report back") and not re.search(r"\d", f["Report back"]):
        warnings.append("Report back gives no size cap")
    return errors, warnings


# Self-setup: project facts from .crew/ (a flag you type wins, then the saved key, then the built-in default).
CREW_SLUG = "task-brief-writer-agent"
CREW_KEYS = {'card_max_chars': ('--max-chars', 'lint'), 'card_max_paste_lines': ('--max-paste-lines', 'lint')}


def _read_crew_keys(path):
    """Read `key: value` lines above the first `## ` heading of a .crew/ file. Missing file: no keys."""
    import re as _re
    keys = {}
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return keys
    for line in text.splitlines():
        if line.startswith("## "):
            break
        m = _re.match(r"^\s*(?:[-*]\s+)?([A-Za-z0-9_]+):\s*(.+?)\s*$", line)
        if m:
            keys[m.group(1).lower()] = m.group(2)
    return keys


def _with_crew_profile(argv):
    """Take out --profile PATH (default .crew/profile.md) and fill flags the user did not type from the saved keys."""
    import os as _os
    path, rest, i = _os.path.join(".crew", "profile.md"), [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--profile" and i + 1 < len(argv):
            path, i = argv[i + 1], i + 2
            continue
        if a.startswith("--profile="):
            path, i = a.split("=", 1)[1], i + 1
            continue
        rest.append(a)
        i += 1
    keys = _read_crew_keys(path)
    keys.update(_read_crew_keys(_os.path.join(_os.path.dirname(path) or ".", CREW_SLUG + ".md")))
    for key, (flag, sub) in CREW_KEYS.items():
        if key not in keys or (sub and sub not in rest) or "-h" in rest or "--help" in rest:
            continue
        if any(x == flag or x.startswith(flag + "=") for x in rest):
            continue
        rest += [flag, keys[key]]
    return rest


def main(argv=None):
    argv = _with_crew_profile(sys.argv[1:] if argv is None else list(argv))
    ap = argparse.ArgumentParser(description="Blank brief or brief lint for coding sub-agents.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("--task", default="<task-id>")
    n.add_argument("--agent", default="<agent>")
    n.add_argument("--size", default="M")
    li = sub.add_parser("lint")
    li.add_argument("file")
    li.add_argument("--max-chars", type=int, default=int(os.environ.get("CARD_MAX_CHARS", "5000")))
    li.add_argument("--max-paste-lines", type=int, default=12)
    args = ap.parse_args(argv)
    if args.cmd == "new":
        print(TEMPLATE.format(task=args.task, agent=args.agent, size=args.size), end="")
        return 0
    text = Path(args.file).read_text(encoding="utf-8")
    errors, warnings = lint(text, args.max_chars, args.max_paste_lines)
    for e in errors:
        print("ERROR  " + e)
    for w in warnings:
        print("WARN   " + w)
    print(f"{len(text)} chars | {len(errors)} error(s) | {len(warnings)} warning(s) | {'FAIL' if errors else 'PASS'}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
