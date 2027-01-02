# Changelog

All notable changes to Task Brief Writer Agent are listed here. Versions follow semantic versioning.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "Task Brief Writer: tell your coding agent exactly what done means". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

- Fixed: `card_fit.py` asked `git status` about the repo, for `draft` and for `check`. A folder that came with its own `.git/config` could start a program on your computer that way. It compares the files of the brief with the last commit itself now and starts nothing that config names. A plain `git clone` does not bring such a config, a zip or a copied folder can.
- Fixed: with `--repo` on a folder inside a repo, work that is not committed was not seen.
- A file that goes through a git filter, such as Git LFS, is no longer named as "not committed": the script cannot tell without starting the filter.

## v0.5.0

- New: `scripts/card_fit.py check` reads a brief against the repo. It finds paths and test scripts that are not there, files that use
  what the agent will change, work that is not committed and so is missing in a new worktree, finish lines that are true before the
  start and two briefs that write the same file. It runs no command from the brief.
- New: `scripts/card_fit.py draft` fills a first brief from the words of the task: files, who uses them, tests and the test command.
- Changed: `SKILL.md` is shorter and gives a brief before it asks anything. The worked example shows a brief whose form was fine
  and that had four faults.

## v0.4.0

- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `task-brief-writer-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
