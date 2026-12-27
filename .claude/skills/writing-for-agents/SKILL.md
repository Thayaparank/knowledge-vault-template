---
name: writing-for-agents
description: >-
  Checklist to run when finalizing any document an agent will read -- a skill, CLAUDE.md/AGENTS.md,
  a spec, a runtime prompt, a README. Use when the user says "tighten this doc", "is this
  agent-readable", "check this skill/CLAUDE.md for bloat", or before shipping a new or edited
  skill/rules file. Default move is deletion, not explanation: remove lines that restate what an
  agent already knows from training, since those cost context on every read without changing
  behavior.
---

# /writing-for-agents — doc discipline for agent-read text

Applies to anything an agent reads: a skill, `CLAUDE.md`/`AGENTS.md`, a spec, a ticket, a runtime
prompt, a README.

## The test for every line

Does this line change what the agent does, or does it just restate something already known from
training / already stated elsewhere in the same doc set? If the latter, delete it — a "no-op" line
costs context on every future read for zero behavior change.

## Two costs to weigh, not just one

- **Context load** — what permanently occupies the agent's window (every rule line, every skill
  description), whether or not the current task needs it.
- **Cognitive load** — the human cost of knowing which document exists and when to consult it.
  Trimming a doc to cut context load can raise cognitive load if it makes a rule harder to find.
  Weigh both before cutting.

## Five things to check before finalizing

1. **Context pointers** — does a reference to external material name it precisely enough that the
   agent will actually go read it, not just note that it exists?
2. **Information hierarchy** — is the main file lean, with detail pushed into files it points to
   (progressive disclosure), rather than everything flattened into one place?
3. **Completion criteria** — does this doc state what "done" looks like, not just what to do? A
   missing stop condition invites declaring victory early.
4. **Leading words** — does the trigger/description use compact, already-familiar terms to anchor
   both *when this fires* and *what it does*, instead of a long paragraph doing that work?
5. **Pruning** — is there duplication, stale material nobody deleted ("sediment"), or the same fact
   stated in two places? Pick one authoritative location and link to it from the other.

## When to run this

Before shipping a new or edited skill, a `CLAUDE.md`/`AGENTS.md` change, or any spec/prompt an
agent will read repeatedly. Not needed for one-off human-facing prose.

## Source

Idea from Matt Pocock's `/writing-for-agents` skill (`github.com/mattpocock/skills`). Independent paraphrase,
not a copy of the original file.
