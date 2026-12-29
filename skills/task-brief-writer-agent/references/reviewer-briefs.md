# Reviewer briefs

A reviewer brief uses the same shape with three changes.

1. **Context to read** lists a saved diff file (for example `review/changes.diff`), plus the paths of the files
   it touches. A sub-agent that has no terminal has no way to call git, so "review the branch" makes it read current files and miss
   what changed.
2. **May change** is "nothing" or a single findings file. Reviewers do not fix.
3. **Finished when** is "a findings list in review/findings.md, each line FILE:LINE, severity, issue, fix".

Give the reviewer what the code must do and the risks to look for. Do not give it the author's own conclusions: a
reviewer told the answer tends to confirm it.

Allow one fix round after a review. Then run the tests and move on.
