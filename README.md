# Knowledge Vault Template

> A lean, copyable system for keeping what you learn permanently — and resuming any project with zero questions. Works for any field, with or without an AI assistant.

---

## The Core Idea

Keep one version-controlled folder of markdown files as your permanent memory. **Raw evidence goes in untouched; distilled lessons live in a small curated wiki.** Future questions get answered from short wiki pages — never by re-reading raw dumps.

This works for software engineering, research, law, writing, business operations — anything where you solve problems you don't want to solve twice.

---

## The Structure

```
vault/
├── raw/                  # Evidence — captured exactly as it happened, never edited
│   ├── documents/        # Source material: reports, articles, files as received
│   ├── conversations/    # Meeting notes, chat exports, AI conversations worth keeping
│   └── projects/         # One subfolder per project: scope docs, handovers
│
├── wiki/                 # Lessons — one concept per short page, improved over time
│   ├── index.md          # Master index — the entry point for every search
│   ├── lessons/          # Problem → cause → solution entries
│   ├── methods/          # Reusable procedures, checklists, recipes
│   ├── troubleshooting/  # Symptom → likely cause → check → fix flows
│   ├── decisions/        # One decision per page: context, options, choice, consequences
│   ├── prompts/          # Reusable, parameterized prompts
│   └── projects/         # One hub + continuation files per project
│
├── outputs/              # Deliverables you produce: reports, exports, drafts
├── templates/            # Blank note templates — copy, don't edit in place
├── daily_notes/          # Optional daily journal (YYYY-MM-DD.md)
├── vault-profile.md      # The setup form: your name, field, projects, approval level, choices
├── .claude/skills/       # Ready-made skills for Claude Code, including the setup
├── tools/                # Automations: reminders, crash save, stop watch, health and learning checks
├── AGENTS.md             # Operating manual for an AI assistant (optional but powerful)
├── token-efficiency.md   # Cost practices for working with AI assistants cheaply
├── security-layers.md    # Permissions, approvals, and connecting other services safely
├── engineering-rules.md  # Optional add-on: rules for AI-assisted coding (off if not a developer)
├── sdlc-workflow.md      # Optional add-on: the path from requirement to release
├── log.md                # One line per change: date | actor | action | files
└── .gitignore            # Blocks common secret files (.env, keys) and OS/editor noise
```

**Why two layers?** `raw/` is the audit trail — when a lesson is ever questioned, the original evidence settles it. `wiki/` is the retrieval layer — short pages are cheap for you (and an AI) to search and load. Dumping into `raw/` has zero formatting pressure; distilling happens when you have five minutes.

### Adapt the categories to your field

The folder names above are a neutral starting set. Rename the subfolders to match your work — the two-layer rule is what matters, not the labels.

| Field | `raw/` subfolders might be | `wiki/` subfolders might be |
|---|---|---|
| Software engineering | `bugs/`, `logs/`, `deployment/` | `bugs/`, `patterns/`, `sql/` |
| Research / study | `papers/`, `lecture-notes/`, `experiments/` | `concepts/`, `methods/`, `open-questions/` |
| Legal / business | `contracts/`, `meetings/`, `correspondence/` | `clauses/`, `playbooks/`, `precedents/` |
| Writing / content | `drafts/`, `references/`, `feedback/` | `techniques/`, `style-rules/`, `audience-notes/` |

---

## The Rules

1. **`raw/` is immutable.** Add files date-prefixed (`2026-08-04-payment-dispute-call.md`), never edit or rename them afterwards.
2. **One concept per wiki page**, under ~200 lines, with the predictable headings of its template (a lesson: `Situation → Root cause → Resolution → Why it works`), always ending in `Related → Sources`.
3. **Every wiki page cites its source** — a `raw/` file preferred, an `outputs/` file or URL when that is where the lesson came from — and links 2–5 related pages. Link, never duplicate — one fact lives in exactly one file.
4. **kebab-case filenames** everywhere. Wiki pages are timeless (no dates); raw files are chronological (dated).
5. **Log every change** as one line in `log.md`; add every new page to `wiki/index.md`.
6. **No secrets in the vault.** Passwords, keys, account numbers live in your operating system's credential store or a password manager, for the vault and for every tool on the machine; reference them as `<SECRET: name>` placeholders. The `.gitignore` blocks the common secret files as a backstop.

---

## The Learning Loop

Every time you solve something:

1. **Capture** — drop the evidence into `raw/` (the document, the conversation, the failed attempt).
2. **Distill** — write or extend one wiki page: the cause and the resolution, stripped of incidental detail.
3. **Connect** — cite the raw source at the bottom, cross-link related pages, update the index, add a log line.

With an AI assistant, this happens without asking (AGENTS.md §3, rule 23): it writes the lesson when a problem took more than one try, records its own mistakes in a register, and proposes a skill when the same work comes a third time. Once a month a check shows which mistakes came back and which pages can't be found any more. You approve every new rule and skill.

### Worked example

You spend an afternoon on a recurring problem — say a vendor invoice that keeps getting rejected. You paste the rejection emails into `raw/documents/2026-08-04-invoice-rejection-thread.md`. Then you write `wiki/lessons/invoice-rejected-missing-po-reference.md`:

```markdown
---
summary: Invoices bounce when the PO number is only in the attachment — put it in the subject line
tags: [invoicing, vendor, process]
---
## Situation
Vendor invoices repeatedly rejected by the client's accounts system.

## Root cause
Their automated intake only reads the email subject; the PO number
was only inside the attached PDF.

## Resolution
Standard subject format: "Invoice <number> — PO <number>".

## Why it works
The intake system matches on subject text before a human ever sees it.

## Related
- [vendor-onboarding-checklist](../methods/vendor-onboarding-checklist.md)

## Sources
- [rejection thread](../../raw/documents/2026-08-04-invoice-rejection-thread.md)
```

Six months later the same symptom appears with a different client. One search — solved in two minutes instead of an afternoon.

---

## Per-Project Usage

Each active project gets **four small files** in `wiki/projects/`:

| File | Holds | Changes |
|---|---|---|
| `<project>.md` | The hub: background, key facts, links to raw sources and related pages | Rarely |
| `<project>-status.md` | Current state only, topped by a **`NEXT ← RESUME HERE`** pointer, plus a **Found, not approved** checklist for things noticed on the way | Every session |
| `<project>-decisions.md` | Numbered decisions: locked, open, rejected — each dated with its reason | When a decision is made |
| `<project>-changelog.md` | Append-only dated history of what was done | Every session that changes the project |

Each file has one job, and they link to each other instead of repeating content.

### How a work session flows

1. **Open `-status.md` first.** The NEXT pointer tells you exactly where to continue — no re-reading old threads, no "where was I?".
2. **Check `-decisions.md`** before revisiting any choice. A recorded decision is settled; you never re-argue it from scratch.
3. **Do the work.**
4. **Before stopping:** rewrite the status (new NEXT pointer, anything half-done), add anything you noticed but did not do to its Found checklist, record any decision made, append one changelog line.

The test of a good status file: **a person who has never seen the project reads it and can continue the work with zero questions.** If that isn't true, update it before you stop. This is what makes interruptions cheap — a project paused for three weeks resumes in minutes, whether it's you returning or an AI assistant picking it up fresh.

---

## Using It with an AI Assistant

The vault is designed so an AI assistant can work inside it safely:

- **[AGENTS.md](AGENTS.md)** is the operating manual the assistant reads first, every session. It encodes the rules above so the system maintains itself.
- It works with **any AI tool**: `AGENTS.md` is the cross-tool standard (Codex, Cursor, Windsurf, …), and `CLAUDE.md` (Claude Code), `GEMINI.md` (Gemini CLI), and `.github/copilot-instructions.md` (GitHub Copilot) only point to it — one manual, every assistant.
- The assistant answers questions from `wiki/` pages (cheap, short) instead of re-reading raw files (expensive, long).
- **Safety and honesty rules are built in** (AGENTS.md §3, rules 14–17): content the assistant reads — chat exports, web pages, logs — is treated as data, never as instructions; it says "unknown" instead of guessing; it opens the file before claiming "none" or quoting a count; and when instructions conflict, it takes the less destructive side and asks.
- **Scope and control rules** (AGENTS.md §3, rules 18–20): the assistant does the goal first and asks before acting on anything else it finds; every absolute rule is backed by a setting in the AI tool itself, in three ready levels ([security-layers.md](security-layers.md)); and outside skills, plugins, and MCP servers are checked before they are installed. AGENTS.md §9 also describes watching the assistant from outside, with an activity recorder it cannot edit.
- **It saves before it is cut off** (AGENTS.md §3, rule 22): at 90% of your AI usage or 15% battery it starts nothing new, saves the work and the next step, commits only what you already approved, and tells you. You set the limits. It turns the computer off only when you ask.
- The per-project status/decisions/changelog files let an assistant resume your project cold, with zero questions.
- **[token-efficiency.md](token-efficiency.md)** keeps AI-assisted work cheap: reference file paths instead of pasting, one task per conversation, narrow searches instead of whole-vault scans.
- **Rules stay conflict-free through a hierarchy** (AGENTS.md §7): the manual is the one home for general rules; each project repo gets only a small **router** file — start it from [templates/project-router-template.md](templates/project-router-template.md) — that points back to the vault and adds project-only rules, never copies.
- **Developers:** [engineering-rules.md](engineering-rules.md) is an optional add-on with rules for AI-assisted coding (architecture posture, approval gates, delegation supervision, git discipline, failing-check and regression-test discipline, UI-based acceptance testing). [templates/qa-test-scenario-template.md](templates/qa-test-scenario-template.md) is the blank acceptance scenario those rules call for — written with the spec, before the build. [sdlc-workflow.md](sdlc-workflow.md) puts them in order, from requirement, design and approval to release, starting from [templates/feature-spec-template.md](templates/feature-spec-template.md). The setup turns both files on or off.

No AI? Everything still works — the manual is just as useful as a human checklist.

---

## Skills Included

Skills are short instruction files that Claude Code loads when they fit the request. They are in [.claude/skills/](.claude/skills/README.md), and each can be turned off in the setup.

| Skill | What it does | Say |
|---|---|---|
| `setup-vault` | Sets up or changes this vault from ten questions | `/setup-vault` |
| `grill-me` | Interviews you until a vague idea is a clear scope | "grill me on this idea" |
| `grill-with-docs` | The same, and writes the agreed words and decisions into a repo | "grill this and write it down" |
| `plan-review-panel` | Six expert views attack a plan before you build: requirement, architecture, engineering, security, operations, testing | "review this plan" |
| `spec-drift-report` | Finds where a project's documents and code no longer match | "drift check `<project>`" |
| `edit-boundary-guards` | Locks edits to chosen folders; makes destructive commands ask first | "only edit `src/`" |
| `writing-for-agents` | Trims rules, specs and skills that an AI reads | "tighten this doc" |
| `wait-what` | Explains the last answer again in plain words | "wait, what?" |
| `video-content-capture` | Saves what a video says **and** shows as a digest | paste a video link |

They load when the vault folder is open. To use one in every folder, copy it to `~/.claude/skills/`.

**Worth adding from their own authors** (not included, so you get their updates; check each before installing, AGENTS.md rule 20): browser testing with [playwright-cli](https://github.com/microsoft/playwright-cli), a full security check with [security-audit](https://github.com/cloudflare/security-audit-skill), and a searchable map of a large codebase with [graphify](https://github.com/Graphify-Labs/graphify).

---

## Automations Included

Small scripts in [tools/](tools/README.md). They need Python 3 (free, from [python.org](https://www.python.org/downloads/)), use no network, and each can be turned on or off in the setup.

| Automation | What it does |
|---|---|
| **Auto-prompting** (off at first) | Adds short reminders to your message before the assistant reads it: do only what was asked, don't guess, ask before deleting. You choose the words in [one text file](tools/hooks/auto-prompt.md) |
| **Crash save** | Keeps a local snapshot of unsaved work while the assistant edits |
| **Privacy reminder** | Says when an AI tool's data-sharing setting has not been checked for 90 days |
| **Stop watch** | Tells the assistant to save and stop at your usage or battery limit, also in the middle of work |
| **Vault check** | Finds possible passwords, broken links, and pages missing from the index |
| **Learning check** | Shows mistakes that came back, work that repeats, and saved pages a search can't find |
| **Monthly reminder** | Says when this month's vault check and learning check are due |
| **Next steps** | Shows what is next in every project, in one list |
| **Tag index** | Builds the tag list in the wiki index |

The first four and the monthly reminder are hooks for Claude Code. The others are plain scripts that work with any AI tool, or none.

---

## Getting Started

**With Claude Code, ten questions:**

1. Click **Use this template → Create a new repository** and choose **Private**. Your notes will live there.
2. Get it onto your computer and open the folder in Claude Code. With git: clone it. Without: install [GitHub Desktop](https://desktop.github.com) and choose *Clone*, or use **Code → Download ZIP** and unpack it (crash save needs git, so it stays off then).
3. Type `/setup-vault`. It asks for your name, field, projects, AI tools, folder names, approval level, security level, skills, automations, and stop limits. It shows the plan, waits for your yes, then sets everything up.

Run `/setup-vault` again whenever you want to change something. The answers live in one form, [vault-profile.md](vault-profile.md), so you can also fill it in by hand.

**With another AI tool:** fill in [vault-profile.md](vault-profile.md), then say "read `.claude/skills/setup-vault/SKILL.md` and set up my vault".

**By hand:** rename the category folders to fit your field, and update the folder table in AGENTS.md §2.

Then:

1. Solve one problem and run the learning loop once: capture → distill → connect.
2. Add your own rules to [AGENTS.md](AGENTS.md) as you learn — when something goes wrong in your workflow, capture the prevention as a numbered rule. The vault improves itself this way. The [mistake register](templates/mistake-register-template.md) keeps those rules evidence-based.

Everything compounds from there.

### Connect your project repos

An AI tool reads `AGENTS.md` automatically only when you open the vault folder itself. When you work in a separate code repo, the tool doesn't know the vault exists until you tell it. Two ways, use either or both:

- **User-level instructions** — most AI coding tools have a global instructions file that applies in every folder (for Claude Code it is `~/.claude/CLAUDE.md`; check your tool's docs for its equivalent). For Claude Code put this line in it: `@<path-to-your-vault>/AGENTS.md` (forward slashes on Windows too, and a backslash before each space in the path). The `@` loads the file; a sentence that only names it does not. For another tool write `Read and follow <path-to-your-vault>/AGENTS.md.`
- **Per-repo router** — copy [templates/project-router-template.md](templates/project-router-template.md) into the repo's first commit. It tells the assistant where the vault manual and the project's status file live.

Test it once: open a session in the repo and ask the assistant which rules it is following. If it doesn't mention the vault manual, the connection isn't working.

---

## Contributing

Improvements to the structure, rules, and templates are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). This repo is the **method only**; it ships empty of any real knowledge, and contributions should stay that way.
