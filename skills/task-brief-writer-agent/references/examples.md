# Example: weak brief to strong brief

## Weak

```text
Please improve the export feature. Here is the current file:
<300 lines pasted>
Make it work nicely and make sure everything is good. Fix anything else you see.
```

Problems: no single goal, pasted code, no fence on edits ("fix anything else"), no finish line, no limits.

## Strong

```text
BRIEF csv-export-dates | agent builder | size M
Goal: dates in the CSV export use ISO format ("our accountant can't import the file").
Context to read: app/export/csv.py, tests/export/test_csv.py
May change: app/export/csv.py, tests/export/test_csv.py
Workspace: branch csv-export-dates made from the latest main
Finished when: `pytest tests/export -q` passes and a new test checks a 2031-07-09 date
Checks to run: tests/export only
Limits: no browser needed; commit as the repo owner; no push
Checkpoints: commit after the fix and after the test; at about 25 tool calls write a hand-off note and stop
Report back: at most 800 characters plus the hand-off note
```

## Splitting work

"Add the export and the import screens" is two briefs. They can run in parallel only if their May change lists do
not share a file.

# Example: research reader brief

## Weak

```text
Research what other tools charge for this and tell me everything you find.
```

No question, no cap, no format. The reader returns 20,000 characters of pasted pages.

## Strong

```text
BRIEF R-31 | agent reader | size S
Goal: "What do the five tools in research/competitors.txt charge for their entry plan today?"
Context to read: research/competitors.txt
May change: research/r-31-prices.md (create)
Workspace: read only, except the one output file
Finished when: research/r-31-prices.md has one row per tool with price, unit, link and fetch date
Checks to run: none
Limits: public pages only. Never paste whole pages.
Checkpoints: after 20 tool calls, write what you have and stop.
Report back: under 1,500 characters. The table path and any tool you could not read.
```

# Example: reviewer brief

## Weak

```text
Review the branch and tell me if it is OK.
```

The reviewer reads current files instead of the change. It agrees with the author.

## Strong

```text
BRIEF V-12 | agent reviewer | size S
Goal: "Find correctness and security bugs in this change before merge."
Context to read: review/v-12.diff (the diff against main), docs/auth.md
May change: review/v-12-findings.md (create)
Workspace: read only, except the findings file
Finished when: the findings file lists each issue as FILE:LINE with severity, issue and fix. With none it says "no findings"
Checks to run: none
Limits: do not edit code. Do not read the author's notes.
Checkpoints: after 30 tool calls, write findings so far and stop.
Report back: under 1,000 characters. Counts by severity and the findings path.
```
