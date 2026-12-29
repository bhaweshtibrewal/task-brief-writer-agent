# Worked example: one brief from request to launch

Invented repo, paths and ids.

## 1. Request

"Our login route has no rate limit. Get an agent to add one. Five tries a minute per address."

## 2. Size and split

One deliverable (the limit and its tests), one owner. Size M. Sizing and how many agents to run belong to Agent
Fleet Dispatcher Agent; here the requester already decided: one builder.

## 3. The brief

```text
BRIEF T-207 | agent builder | size M
Goal: "Add rate limiting to the login route so one address cannot try more than 5 passwords a minute."
Context to read: src/routes/login.ts, src/lib/rate-limit.ts, docs/security/limits.md
May change: src/routes/login.ts, tests/login-rate-limit.test.ts
Workspace: new worktree on branch t-207-login-limit from the latest main
Finished when: npm test -- login-rate-limit prints 4 passed, 0 failed
Checks to run: npm test -- login
Limits: headless browser only. Do not push. Do not touch other routes.
Checkpoints: commit after each step. After 40 tool calls write HANDOFF.md and stop.
Report back: under 1,500 characters: what changed, test output, open questions.
```

## 4. Lint

```text
$ python3 S/card_lint.py lint brief.txt
700 chars | 0 error(s) | 0 warning(s) | PASS
```

## 5. Launch

Launched with the brief file as the prompt. Tagged T-207 because this setup tracks cost by task.

## 6. What came back

A 1,100 character report: two files changed, `4 passed, 0 failed`, one open question (should the limit also apply
per account, not only per address). The question goes back to the requester. A follow-up is a new brief.
