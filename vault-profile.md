# Vault Profile — the setup form

> The one place that says how **this** vault is set up. Two ways to fill it:
> **(a)** open this folder in Claude Code and type `/setup-vault`: it asks the questions and does the setup;
> **(b)** fill in the Answer column yourself, then ask your AI tool to "set up my vault".
> To change something later, do either again. Leave a line empty to take the default.
>
> No passwords, keys or account numbers here (AGENTS.md rule 11).

**Status:** not set up
**Last set up:** never

## Answers

| # | Question | Answer | Default if empty |
|---|---|---|---|
| 1 | Your name, or the name to use in notes and the log | | `owner` |
| 2 | Your field: software · research or study · legal or business · writing · other | | general |
| 3 | Projects to start with (name, one line about it, code folder if it has one, yours or a team's/client's) | | none yet |
| 4 | AI tools you use (Claude Code, Copilot, Codex, Gemini, Cursor…) | | Claude Code |
| 5 | Folder names for `raw/` and `wiki/` | | the README's row for your field |
| 6 | How much the assistant asks first: strict · balanced · light | | balanced |
| 7 | Security level: basic · standard · high · none | | standard |
| 8 | Skills to turn off | | none, all on |
| 9 | Automations to turn on: auto-prompting · crash save · privacy reminder · stop watch · monthly reminder · vault check · learning check · next steps · tag index | | all except auto-prompting |
| 10 | Stop limits: at what AI usage and battery level the assistant saves everything and stops | | 90% usage, 15% battery |

## What the answers mean

**Approval level (6).** The assistant follows the level written above in every session.

| Level | Without asking | Asks first |
|---|---|---|
| **strict** | reading, searching, answering | every file change: shows what it will change, then waits |
| **balanced** | reading; notes, status and log files in this vault; code inside a plan you approved | commits, new dependencies, anything outside the plan |
| **light** | everything in *balanced*, plus commits on an approved plan once every check passes | anything outside the plan |

At **every** level the assistant asks before it deletes files, pushes (one yes can cover a working
branch, never `main`), publishes or sends anything,
installs an add-on, changes settings, or touches money or production. The level never switches off a
rule in AGENTS.md.

**Security level (7).** Settings in the AI tool itself, so they hold even if the assistant forgets a rule.
Each level includes the ones before it. Details: [security-layers.md](security-layers.md).

| Level | What it adds |
|---|---|
| **basic** | the assistant's edit tools can't change files in `raw/`, and `git push --force` is refused |
| **standard** | password and key files can't be read; push, delete, install and publish always ask first |
| **high** | commits, web access and connected services ask first; the `edit-boundary-guards` hook is on (needs Python 3) |
| **none** | written rules only |

**Automations (9).** They need Python 3. Details: [tools/README.md](tools/README.md).

| Name | What it does | Runs |
|---|---|---|
| **auto-prompting** | adds short reminders to each message before the assistant reads it; you choose the words. Uses a little more of your AI allowance | by itself |
| **crash save** | keeps a local snapshot of unsaved work | by itself |
| **privacy reminder** | says when an AI tool's data-sharing setting has not been checked for 90 days | by itself |
| **stop watch** | tells the assistant when a stop limit is reached, also in the middle of work. AI usage is seen only on a paid Claude plan with Claude Code's status line showing; the battery needs neither | by itself |
| **monthly reminder** | says when this month's vault check and learning check are due | by itself |
| **vault check** | finds possible passwords, broken links and missing index lines | once a month, and when you ask |
| **learning check** | shows mistakes that came back, work that repeats, and saved pages a search can't find | once a month, and when you ask |
| **next steps** | one list of what is next in every project | when you ask |
| **tag index** | rebuilds the tags in the wiki index | after pages are added |

**Engineering rules.** For software work the assistant follows [engineering-rules.md](engineering-rules.md)
(layers, tests, git) and [sdlc-workflow.md](sdlc-workflow.md) (requirement → design → approval → build →
check → release). The setup turns both on for a developer and off for everyone else.

## Stop limits

When a limit is reached the assistant starts nothing new, saves everything, and tells you (AGENTS.md
rule 22). It never turns the computer off unless you ask. Change a number, or write `off`.

- Usage, percent of the AI tool's limit that is used: 90
- Battery, percent left when not charging: 15
- Conversation, percent full (saves and suggests a new one, does not stop): 80

## Privacy checks

One line per AI tool. Open the tool's own privacy settings, turn off "use my data to improve the
model" if you want it off, then put the date here.

- Claude: last checked never

## Connected services

One line per service (MCP server) the assistant can use. How to add one safely:
[security-layers.md](security-layers.md) → *Connecting a service*. Never write a key here.

- none yet

## Repeated work

Your answers when the learning check finds work that repeats, so it does not ask again. One line each,
`- <the words it showed>: <what was made, or no>`.

## Set up so far

*(filled in by the setup: folders, projects, skills turned off, blocks and automations turned on)*
