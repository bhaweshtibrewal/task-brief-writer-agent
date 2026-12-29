# Field guide

| Field | What goes in | Why it matters |
|---|---|---|
| BRIEF line | Task id, agent, size | The id ties the builder, tester and reviewer of one deliverable together |
| Goal | One sentence, the requester's words quoted | The agent optimises for this line. Vague goals give vague work |
| Context to read | Paths only | Pasted text bloats every call the agent makes. Paths let it read what it needs |
| May change | Files or one folder | Stops drive-by edits and lets parallel agents run without clashing |
| Workspace | Branch or worktree from the latest main | A shared or stale checkout makes agents fight or fix code that is already fixed |
| Finished when | Command plus expected result, or a file | The agent can stop on its own and you can check in seconds |
| Checks to run | The touched tests only | Full suites in every agent burn time and machine power |
| Limits | Browser mode, commit identity, push rules | Visible browser windows steal focus. Wrong identity is hard to undo |
| Checkpoints | Commit per step, a tool-call count for hand-off | Long runs lose quality as context grows. A fresh agent with a hand-off note does better |
| Report back | A size cap plus the hand-off note | Long reports flood the caller's context |

## Choosing numbers

Pick numbers that fit your model and your tasks, then tune them from your own usage data:

- Brief size cap: a few thousand characters is plenty for one deliverable.
- Checkpoint: the call count after which quality tends to drop in your runs.
- Report size: enough for what changed, where and what is left.

## The hand-off note

When the agent stops at a checkpoint it writes: what is done (with commits), what is left, the exact next step and
any approach that failed so the next agent does not retry it.
