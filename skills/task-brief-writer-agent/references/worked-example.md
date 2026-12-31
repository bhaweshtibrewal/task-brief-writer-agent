# Worked example: a brief that looked right

Invented app and invented files. Tidecount shows tide times and has a login. One person builds it with coding agents.

## 1. The request

"Our login route has no rate limit. Get an agent to add one. Five tries a minute per address."

## 2. The brief

```text
BRIEF T-207 | agent builder | size M
Goal: "Add rate limiting to the login route so one address cannot try more than 5 passwords a minute."
Context to read: src/routes/login.ts, docs/security/limits.md
May change: src/lib/rate-limit.ts, src/routes/login.ts, tests/login.test.ts
Workspace: new worktree on branch t-207-login-limit from the latest main
Finished when: npm run test:unit -- login prints 4 passed, 0 failed
Checks to run: npm test -- login
Limits: headless browser only. Do not push. Do not touch other routes.
Checkpoints: commit after each step. After 40 tool calls write HANDOFF.md and stop.
Report back: under 1,500 characters: what changed, test output, open questions.
```

The form is fine: `card_lint.py lint` says `687 chars | 0 error(s) | 0 warning(s) | PASS`.

## 3. The brief against the repo

```text
$ python3 S/card_fit.py check b1.txt --repo .
b1.txt
  STOP  Context to read: docs/security/limits.md is not in the repo. Did you mean docs/limits.md?
  STOP  package.json has no script 'test:unit'. Did you mean 'test'?
  LOOK  src/lib/rate-limit.ts is used by 2 file(s) the brief does not name: src/routes/reset.ts, src/routes/signup.ts
  LOOK  not committed: src/lib/rate-limit.ts. A new worktree or branch from main will not have this. Commit it first
1 brief(s) against 8 files: 2 to stop, 2 to look at.
```

What each would have cost:

- The agent looks for a document that is not there and guesses the limits.
- It can never reach its own finish line, because the command does not exist.
- It changes the limiter for login. Sign-up and password reset use the same function and break, and no test in the brief looks there.
- Yesterday's half-done work in the limiter is missing in the worktree. The agent writes it a second time, and the merge collides.

## 4. The corrected lines

```text
Context to read: src/routes/login.ts, src/routes/signup.ts, src/routes/reset.ts, docs/limits.md
Finished when: npm test -- login passes with a new test: the sixth try inside a minute is refused
Checks to run: npm test. The calls in signup.ts and reset.ts keep working without a change
```

And one `git commit` before the start. The second run of `check` says `nothing found`.

## 5. What came back

A report of 1,100 characters: two files changed, the new test in the output (checked by a tool) and one open question: should the
limit also count for each account? The question goes to the founder. The answer is a new brief.
