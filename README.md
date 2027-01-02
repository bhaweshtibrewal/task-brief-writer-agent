<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Task Brief Writer Agent: See what your coding agent will trip over before it touches your repo. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Task Brief Writer: tell your coding agent exactly what done means

AI agent skill for any AI assistant or agent.

<h3>See what your coding agent will trip over before it touches your repo.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.3" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/task-brief-writer-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="From the worked example: a brief whose form is fine meets the repo. One file and one test script do not exist, and two other pages use the code it will change." width="100%"></picture></p>

</div>

**Task Brief Writer Agent** (job title: Task Brief Writer) is a free, open-source AI agent skill. It writes short briefs for coding agents with a goal, the files to read, the files it may change and a finish line you can check. Then it holds the brief against your repo and names what the agent would trip over. It works in any AI assistant or agent that loads the open Agent Skills format, local agents included (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>What each fault would have cost</h3>

<img align="right" src="assets/row-1.svg" alt="What each fault would have cost: quoted from the worked example" width="470">

You read what would have gone wrong, not only that a path is missing.

<br clear="all">

<h3>A finish line you can check</h3>

<img align="right" src="assets/row-2.svg" alt="A finish line you can check: a captured run" width="470">

It refuses a brief that says it is done when it works well and asks for a command and its result.

<br clear="all">

<h3>A short brief that passes</h3>

<img align="right" src="assets/row-3.svg" alt="A short brief that passes: a captured run" width="470">

A good brief names the files it may change and a number of tool calls before it must stop.

<br clear="all">

<h3>The goal in the requester's own words</h3>

<img align="right" src="assets/row-4.svg" alt="The goal in the requester's own words: quoted from the worked example" width="470">

The brief starts from what was asked, made specific enough to test.

<br clear="all">

**What it won't do:** deciding how many agents to run (use the [Agent Fleet Dispatcher Agent](https://github.com/bhaweshtibrewal/agent-fleet-dispatcher-agent)) or team limits on tokens (use the [Token Optimization Lead Agent](https://github.com/bhaweshtibrewal/token-optimization-lead-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

1. Drafts a brief from the repo with `card_fit.py draft`: files, what uses them, tests and the test command.
2. Checks a brief against the repo with `card_fit.py check`, and several briefs against each other.
3. Checks the form with `card_lint.py lint`: size, empty fields, vague finish lines, open lists and pasted content.
4. Gives a ten-line shape, with weak-to-strong rewrites for a builder, a research reader and a reviewer.
5. Sorts what comes back: checked by a tool, checked by a person or only claimed.
6. Says what it does not do: how many agents to run goes to the fleet dispatcher, limits for all agents to the token lead.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/task-brief-writer-agent
cd task-brief-writer-agent/examples
python3 ../skills/task-brief-writer-agent/scripts/card_lint.py lint vague.txt
python3 ../skills/task-brief-writer-agent/scripts/card_lint.py lint good.txt
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/task-brief-writer-agent
```

It works in any AI assistant or agent that loads the open Agent Skills format. The routes are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any AI assistant or agent that speaks MCP with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
npx -y bhaweshtibrewal-crew --only task-brief-writer-agent
# the whole crew
npx -y bhaweshtibrewal-crew
```

Add the line as an MCP server in your assistant's settings. Setup lines for each kind of client are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

You get a first result from what you paste, before any question. Then the skill reads `.crew/profile.md` (shared by every
crew member) and `.crew/task-brief-writer-agent.md` if they exist, asks at most 3 short questions with defaults and offers to save the
answers. Skip any question, or say "reconfigure" later. No secrets are stored.

## How it works

1. The skill is one folder: `skills/task-brief-writer-agent/SKILL.md`.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is Markdown and small Python scripts (standard library): no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Never invent a path, a command or a number. What was not checked says so.
- Paths, never pastes. The agent opens the files itself.
- If the user gave words for the goal, quote them.
- You write and check briefs. You start an agent only when the user asks.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "Write the brief for a sub-agent to build this."
- "Check my agent brief before I launch it."
- "My agents keep editing files they should not touch."

## Example prompts

```text
Write a brief for a sub-agent to add rate limiting to the login route, then lint it.

Here are three tasks for parallel agents. Write one brief each and tell me which can run at the same time.
My last agent edited 30 files and never finished. Rewrite its brief so that cannot happen again.
```

</details>

<details>
<summary><b>What it does not do</b></summary>

## What the script does not do

`card_fit.py` follows imports in JavaScript, TypeScript and Python, runs no command from the brief and cannot judge the goal.
`card_fit.py draft "add a rate limit to login"` writes the first brief from the repo.

</details>

<details>
<summary><b>Use it with any AI assistant or agent</b></summary>

## Use it with

Task Brief Writer Agent is one folder in the open Agent Skills format (`skills/task-brief-writer-agent/SKILL.md`), so any AI assistant or agent that loads that format can use it as a skill. This repo's CI checks the format with the Agent Skills validator.

| Where you work | How to add it |
| --- | --- |
| A coding agent that loads skills | Copy `skills/task-brief-writer-agent/` into `.agents/skills/` in the project or `~/.agents/skills/` for every project, or into the skills folder your agent's docs name |
| An assistant with a plugin marketplace | `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install task-brief-writer-agent@bhaweshtibrewal` |
| A chat assistant that takes skill uploads | Upload the folder, a `.zip` of it (ready on the [latest release](https://github.com/bhaweshtibrewal/task-brief-writer-agent/releases/latest)) or `SKILL.md` as a skill, with code execution on where it asks |
| A chat assistant without skills | Add `SKILL.md` to a project and ask it to follow the file |
| Any assistant that speaks MCP | Add `npx -y bhaweshtibrewal-crew --only task-brief-writer-agent` as an MCP server |
| A local agent on a local model | Copy the folder into the agent's skills folder, the same way as a coding agent |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions |

One copy into the shared `.agents/skills/` folder serves every agent that reads it:

```bash
git clone https://github.com/bhaweshtibrewal/task-brief-writer-agent
mkdir -p ~/.agents/skills && cp -R task-brief-writer-agent/skills/task-brief-writer-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. Some hosted assistants give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Task Brief Writer Agent?

Task Brief Writer Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It writes short briefs for coding sub-agents with a goal, read paths, write paths, a checkable finish line and save points, then lints them against a size cap.

### Does Task Brief Writer Agent work with my AI assistant?

Yes. Task Brief Writer Agent is a skill in the open Agent Skills format, so any AI assistant or agent that loads `SKILL.md` folders can use it: coding agents, chat assistants that take skill uploads and local agents. One that does not load skills can follow `AGENTS.md`. Every route is under [Use it with](#use-it-with).

### Can Task Brief Writer Agent run with a local model?

Yes, through any local agent that loads skills. Copy the folder into `~/.agents/skills/` (or the folder that agent's docs name), then start the agent on a local model.

### How is Task Brief Writer Agent installed?

Run `npx skills add bhaweshtibrewal/task-brief-writer-agent`. The other routes are under [Install](#install): a plugin marketplace, a manual copy or `AGENTS.md`.

### Is Task Brief Writer Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install task-brief-writer-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/task-brief-writer-agent
/plugin install task-brief-writer-agent@task-brief-writer-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/task-brief-writer-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/task-brief-writer-agent
cp -R task-brief-writer-agent/skills/task-brief-writer-agent ~/.agents/skills/
```

For one project only, copy into `<project>/.agents/skills/` instead. An agent that reads skills from another folder names it in its docs.

### 5. Any other AI assistant or agent

Copy `skills/task-brief-writer-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The routes are
under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/task-brief-writer-agent/SKILL.md  the workflow (Agent Skills format)
AGENTS.md                         the same workflow for other agents
skills/task-brief-writer-agent/scripts/card_fit.py    draft from the repo, check against the repo
skills/task-brief-writer-agent/scripts/card_lint.py   new (blank brief) and lint
skills/task-brief-writer-agent/references/            field guide, examples, reviewer briefs
tests/                            plain-assert tests (python3 tests/run_all.py)
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
python3 tests/run_all.py   # the tests: standard library only, no network
pip install skills-ref && agentskills validate skills/task-brief-writer-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/task-brief-writer-agent/issues/new?template=agent-got-it-wrong.yml&agent=Task%20Brief%20Writer%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/task-brief-writer-agent/edit/main/skills/task-brief-writer-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Task Brief Writer Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
