#!/usr/bin/env python3
"""Does the brief fit the repo? Finds what the agent would trip over, before it starts.

  card_fit.py draft "add a rate limit to login" --repo . [--start src/routes/login.ts]
        a brief filled from the repo: files that match the words, who uses them, their tests and the test command
  card_fit.py check brief.txt [brief2.txt ...] --repo .
        STOP   a path that is not there, main as the workspace, a test command the project does not have, two briefs that
               write the same file
        LOOK   work not committed (a new worktree will not have it), files that use what the agent changes and stand nowhere in the
               brief, a finish line that is true before the agent starts, a write list that covers many files

It follows imports in JavaScript, TypeScript and Python. It does NOT see: calls by name at run time, imports in other languages,
whether the goal makes sense or whether the tests pass. It never runs a command from the brief. It only reads, and asks git
for its file list, status and branches. Standard library only, no network.
Exit code: 0 nothing found, 1 something to stop or look at, 2 nothing could be checked.
"""
import argparse
import difflib
import json
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from card_lint import TEMPLATE, parse  # noqa: E402

MANY = 10  # files in a write list: a rule of thumb
CODE = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte", ".py")
SKIP = {".git", "node_modules", "dist", "build", ".next", "out", "coverage", "__pycache__", ".venv", "venv", "vendor"}
TESTISH = re.compile(r"(^|/)(tests?|__tests__|specs?|e2e)/|(^|/)test_[^/]+$|[._-](test|spec|tests)\.[a-z]+$", re.I)
IMPORT_JS = re.compile(r"""(?:\bfrom\s*|\brequire\(\s*|\bimport\(\s*|\bimport\s+|\bmock\(\s*)["']([^"'\n]+)["']""")
IMPORT_PY = re.compile(r"^[ \t]*(?:from[ \t]+([.\w]+)[ \t]+import[ \t]+\(?([^\n#)]*)|import[ \t]+([\w., \t]+))", re.M)
PATH = re.compile(r"(?<![\w@:/.-])(?:\./)?((?:[\w.@()\[\]+-]+/)+[\w.@()\[\]*+-]*|[\w-]+(?:\.[\w-]+)*\.[A-Za-z][A-Za-z0-9]{0,4})(?![\w/])")
RUNNER = re.compile(r"\b(npm|pnpm|yarn|bun)\s+(?:run\s+)?([\w:.-]+)((?:\s+(?:--\s+)?[\w./:@*=-]+)*)|\b(pytest|make|npx|cargo|go|ruff|mypy|tsc)\b([^`\n;,]*)")
STOP_WORDS = set("add the and for from with that this make into when only one not can get new use fix let our their should a an to of in on "
                 "is it be we so no my me all any out up as at by or if".split())


def die(message):
    print("card_fit: " + message, file=sys.stderr)
    sys.exit(2)


class Repo:
    def __init__(self, root):
        self.root = Path(root)
        if not self.root.is_dir():
            die(f"--repo: {root} is not a folder")
        listed = self.git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
        self.is_git = listed is not None
        if self.is_git:
            self.files = {f for f in listed.split("\0") if f and (self.root / f).is_file()}
            state = self.git("status", "--porcelain", "-z", "--untracked-files=all") or ""
            self.dirty = {part[3:] for part in state.split("\0") if len(part) > 3 and part[2] == " "}
            self.branches = {b.strip() for b in (self.git("branch", "--format=%(refname:short)") or "").splitlines()}
        else:
            self.files, self.dirty, self.branches = set(), set(), set()
            for base, dirs, names in os.walk(self.root):
                dirs[:] = [d for d in dirs if d not in SKIP]
                self.files |= {(Path(base) / n).relative_to(self.root).as_posix() for n in names}
        if not self.files:
            die(f"{root} holds no files. Nothing was checked.")
        self.uses = self.imports()

    def git(self, *args):
        try:
            r = subprocess.run(["git", "-C", str(self.root), "-c", "core.fsmonitor=false", *args], capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None

    def text(self, name):
        try:
            path = self.root / name
            return path.read_text(encoding="utf-8", errors="replace") if path.stat().st_size < 1_000_000 else ""
        except OSError:
            return ""

    def imports(self):
        """{file: files that import it}."""
        aliases = self.aliases()
        uses = {}
        for f in self.files:
            if not f.endswith(CODE):
                continue
            for target in self.targets(f, aliases):
                if target != f:
                    uses.setdefault(target, set()).add(f)
        return uses

    def aliases(self):
        """Short names such as @/ from tsconfig.json or jsconfig.json, as (prefix, folder)."""
        out = []
        for name in sorted(f for f in self.files if posixpath.basename(f) in ("tsconfig.json", "jsconfig.json")):
            text = self.text(name)
            base = re.search(r'"baseUrl"\s*:\s*"([^"]+)"', text)
            root = posixpath.normpath(posixpath.join(posixpath.dirname(name), base.group(1) if base else "."))
            for key, value in re.findall(r'"([^"\s]+)/\*"\s*:\s*\[\s*"([^"]+)/\*"', text):
                out.append((key + "/", posixpath.normpath(posixpath.join(root, value))))
        return out

    def targets(self, f, aliases):
        text, here = self.text(f), posixpath.dirname(f)
        if f.endswith(".py"):
            for mod, names, plain in IMPORT_PY.findall(text):
                for one in ([mod] if mod else [p.split(" as ")[0].strip() for p in plain.split(",")]):
                    dots = len(one) - len(one.lstrip("."))
                    base = here
                    for _ in range(max(dots - 1, 0)):
                        base = posixpath.dirname(base)
                    parts = one.lstrip(".").replace(".", "/")
                    roots = [base] if dots else ["", "src", here]
                    tails = [parts] + [posixpath.join(parts, n.split(" as ")[0].strip()) for n in names.split(",") if n.strip()]
                    for r in roots:
                        for tail in tails:
                            stem = posixpath.normpath(posixpath.join(r, tail))
                            yield from (c for c in (stem + ".py", stem + "/__init__.py") if c in self.files)
            return
        for spec in IMPORT_JS.findall(text):
            stems = [posixpath.normpath(posixpath.join(here, spec))] if spec.startswith(".") else []
            stems += [posixpath.join(folder, spec[len(p):]) for p, folder in aliases if spec.startswith(p)]
            for stem in stems:
                bare = re.sub(r"\.(js|jsx|mjs|cjs)$", "", stem)
                options = [stem] + [b + e for b in (stem, bare, stem + "/index") for e in CODE]
                hit = next((o for o in options if o in self.files), None)
                if hit:
                    yield hit

    def under(self, path):
        """The files a path stands for: itself or all files in a folder or all that a pattern matches."""
        path = path.rstrip("/")
        if "*" in path:
            rx = re.compile(re.escape(path).replace(r"\*\*/", "(?:.*/)?").replace(r"\*\*", ".*").replace(r"\*", "[^/]*") + "$")
            return {f for f in self.files if rx.match(f)}
        return {f for f in self.files if f == path or f.startswith(path + "/")}

    def exists(self, path):
        return bool(self.under(path)) or (self.root / path).exists()


def paths(text):
    out = []
    for m in PATH.finditer(re.sub(r"https?://\S+", " ", text)):
        p = m.group(1).rstrip(".")
        if p and not re.fullmatch(r"[\d.]+|e\.g|i\.e", p) and p not in out:
            out.append(p)
    return out


def scripts(repo):
    try:
        return json.loads(repo.text("package.json") or "{}").get("scripts", {})
    except (ValueError, AttributeError):
        return {}


def check_commands(repo, text, may):
    found, done = [], set()
    tests = [f for f in repo.files if TESTISH.search(f)] + [m for m in may if TESTISH.search(m)]
    for m in RUNNER.finditer(text):
        tool, name, rest = m.group(1), m.group(2), (m.group(3) or m.group(5) or "")
        if tool:
            if "package.json" not in repo.files:
                found.append(("STOP", f"'{tool} {name}': there is no package.json at the top of this repo"))
                continue
            have = scripts(repo)
            if name not in have and name not in ("install", "ci", "exec", "dlx", "audit"):
                near = difflib.get_close_matches(name, have, 1)
                found.append(("STOP", f"package.json has no script '{name}'" + (f". Did you mean '{near[0]}'?" if near else f". It has: {', '.join(sorted(have)) or 'none'}")))
                continue
            if not name.startswith("test"):
                continue
            words = [w for w in rest.split() if re.fullmatch(r"[\w./@-]+", w) and not w.startswith("-")]
            word = words[0] if words and "--" in rest or (words and re.search(r"[./-]", words[0])) else None
        elif m.group(4) == "pytest":
            word = next((w.split("::")[0] for w in rest.split() if "/" in w or w.endswith(".py")), None)
        elif m.group(4) == "make":
            target = next((w for w in rest.split() if re.fullmatch(r"[\w-]+", w)), None)
            if target and not re.search(rf"(?m)^{re.escape(target)}\s*:", repo.text("Makefile")):
                found.append(("STOP", f"'make {target}': no such target in the Makefile"))
            continue
        else:
            continue
        if word and word not in done:
            done.add(word)
            if not any(word.strip("/") in t for t in tests):
                found.append(("STOP", f"the test filter '{word}' matches no test file here and none the agent may write"))
    return found


def check(repo, name, text):
    """[(level, message)] and the write list of one brief."""
    f = parse(text)
    may_text = f.get("May change", "")
    if not f:
        die(f"{name}: no field of a brief found. Nothing was checked.")
    nothing = bool(re.match(r"\s*(nothing|none)\b", may_text, re.I))
    may = [] if nothing else paths(may_text)
    context = paths(f.get("Context to read", ""))
    out = []
    if not may and not nothing:
        out.append(("STOP", "May change names no path, so nothing fences the agent"))
    for p in context:
        if not repo.exists(p):
            near = difflib.get_close_matches(p, repo.files, 1, 0.75) or [x for x in repo.files if posixpath.basename(x) == posixpath.basename(p)][:1]
            out.append(("STOP", f"Context to read: {p} is not in the repo" + (f". Did you mean {near[0]}?" if near else "")))
    writes = set()
    for p in may:
        hit = repo.under(p)
        writes |= hit or {p}
        if not hit and "/" in p.rstrip("/") and not (repo.root / posixpath.dirname(p.rstrip("/"))).is_dir():
            out.append(("LOOK", f"May change: {p} is new and so is its folder. A typing mistake?"))
        if len(hit) > MANY:
            out.append(("LOOK", f"May change: {p} covers {len(hit)} files. More than {MANY} is hard to review (rule of thumb). Name the files"))
    known = writes | {x for p in context for x in repo.under(p)}
    for p in sorted(writes & repo.files):
        users = sorted(repo.uses.get(p, set()) - known)
        if users and len(writes) <= 50:
            code, tests = [u for u in users if not TESTISH.search(u)], [u for u in users if TESTISH.search(u)]
            if code:
                out.append(("LOOK", f"{p} is used by {len(code)} file(s) the brief does not name: {some(code)}"))
            if tests:
                out.append(("LOOK", f"{p} is tested in {some(tests)}, which the brief does not name"))
    space = f.get("Workspace", "")
    fresh = re.search(r"\b(worktree|branch|clone)\b", space, re.I)
    if re.fullmatch(r"\W*(the |on |in )*(main|master|trunk)( branch| checkout)?\W*", space, re.I):
        out.append(("STOP", "Workspace is the main branch. Give the agent its own branch or worktree"))
    if fresh:
        lost = sorted(d for d in repo.dirty if d in known)
        if lost:
            out.append(("LOOK", f"not committed: {some(lost)}. A new worktree or branch from main will not have this. Commit it first"))
        for b in re.findall(r"\bbranch\s+([\w./-]+)", space):
            if b in repo.branches and b not in ("main", "master"):
                out.append(("LOOK", f"the branch {b} is already there. Old work may be on it"))
        if "worktree" in space.lower() and (repo.root / "node_modules").is_dir():
            out.append(("LOOK", "a new worktree has no node_modules. Say in the brief how to install"))
    if repo.is_git:
        for p in context:
            if (repo.root / p).exists() and not repo.under(p):
                out.append(("LOOK", f"Context to read: {p} is ignored by git, so it will not be in a new worktree"))
    finish = f.get("Finished when", "")
    for p in paths(finish):
        if re.search(re.escape(p) + r"[`'\"]?\s+(must\s+)?exists?\b", finish) and repo.exists(p):
            out.append(("LOOK", f"Finished when: {p} exists today, so that line is true before the agent starts"))
    out += check_commands(repo, finish + "\n" + f.get("Checks to run", ""), may)
    return list(dict.fromkeys(out)), writes, {x for p in context for x in (repo.under(p) or {p})}


def some(names, n=4):
    return ", ".join(names[:n]) + (f" and {len(names) - n} more" if len(names) > n else "")


def cmd_check(args):
    repo = Repo(args.repo)
    results = []
    for name in args.cards:
        try:
            text = Path(name).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as exc:
            die(f"cannot read {name} ({type(exc).__name__})")
        results.append((name, *check(repo, name, text)))
    stops = looks = 0
    for name, found, _, _ in results:
        print(name)
        for level, message in sorted(found, key=lambda x: x[0] != "STOP"):
            stops, looks = stops + (level == "STOP"), looks + (level == "LOOK")
            print(f"  {level}  {message}")
        if not found:
            print("  nothing found")
    for i, (a, _, wa, ra) in enumerate(results):
        for b, _, wb, rb in results[i + 1:]:
            both = {x for x in wa for y in wb if x == y or y.startswith(x.rstrip("/") + "/")} | {y for y in wb for x in wa if x.startswith(y.rstrip("/") + "/")}
            if both:
                stops += 1
                print(f"  STOP  {a} and {b} both write {some(sorted(both))}. Run one after the other or split the files")
            for first, then, shared in ((a, b, wa & rb - wb), (b, a, wb & ra - wa)):
                if shared:
                    looks += 1
                    print(f"  LOOK  {first} changes {some(sorted(shared))}, which {then} only reads. Run {first} first")
    print(f"{len(results)} brief(s) against {len(repo.files)} files: {stops} to stop, {looks} to look at."
          + ("" if repo.is_git else " Not a git repo: uncommitted work and branches were not checked."))
    return 1 if stops or looks else 0


def cmd_draft(args):
    repo = Repo(args.repo)
    words = [w for w in re.findall(r"\w{3,}", args.task.lower()) if w not in STOP_WORDS]
    start = [s.removeprefix("./") for s in args.start]
    for s in start:
        if s not in repo.files:
            die(f"--start: {s} is not a file in the repo")
    if not start:
        scored = []
        for f in repo.files:
            if f.endswith(CODE) and not TESTISH.search(f):
                low, body = f.lower(), repo.text(f).lower()
                score = sum(3 for w in words if w in low) + sum(1 for w in words if w in body)
                if score >= 3:
                    scored.append((-score, len(f), f))
        start = [f for _, _, f in sorted(scored)[:3]]
        if not start:
            die("no file name matches the words. Name the file with --start. (It looks for the words as they are spelled in the code.)")
    users = sorted({u for s in start for u in repo.uses.get(s, set())} - set(start))
    tests = [u for u in users if TESTISH.search(u)] or sorted(f for f in repo.files if TESTISH.search(f) and any(Path(s).stem.lower() in f.lower() for s in start))
    code = [u for u in users if not TESTISH.search(u)]
    have = scripts(repo)
    word = Path(tests[0]).name.split(".")[0] if tests else "<name of the new test>"
    command = f"npm test -- {word}" if "test" in have else f"pytest {tests[0]}" if tests and tests[0].endswith(".py") else "<the test command>"
    slug = "-".join(words[:3]) or "task"
    values = {
        "Goal": f"\"{args.task.strip()}\"", "Context to read": ", ".join(start + code[:5] + tests[:3]),
        "May change": ", ".join(start + (tests[:1] or ["<a new test file>"])),
        "Workspace": f"new worktree on branch {slug} from the latest main",
        "Finished when": f"{command} passes and includes a new test for the goal: <what it proves>",
        "Checks to run": ", ".join([command] + [f"the tests of {c}" for c in code[:3]]),
        "Limits": "headless browser only. Do not push. Touch nothing outside the list above.",
        "Checkpoints": "commit after each step. At about 40 tool calls write HANDOFF.md and stop.",
        "Report back": "at most 1,500 characters: what changed, the test output, what is open."}
    for line in TEMPLATE.format(task=slug, agent="builder", size="M").splitlines():
        key = line.split(":", 1)[0]
        print(f"{key}: {values[key]}" if key in values else line)
    print(f"\nPicked by words in names and text, so read the list: {', '.join(start)}. Used by {len(code)} other file(s)"
          + (f": {some(code)}." if code else "."), file=sys.stderr)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("draft")
    d.add_argument("task")
    d.add_argument("--start", action="append", default=[])
    c = sub.add_parser("check")
    c.add_argument("cards", nargs="+")
    for p in (d, c):
        p.add_argument("--repo", default=".")
    args = ap.parse_args(argv)
    return {"draft": cmd_draft, "check": cmd_check}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
