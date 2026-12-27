---
name: grill-with-docs
description: >-
  Runs the same structured interview as grill-me, but inside a real repo, writing settled
  answers to disk as it goes: domain vocabulary to CONTEXT.md, and real architecture decisions
  to an ADR file when they clear three gates. Use when the user says "grill with docs", "grill
  this and write it down", or wants to settle domain vocabulary / a design question for the
  current codebase in one sitting. Do not use for effort spanning multiple sessions (chart that
  as decision tickets instead) or when no repo/CONTEXT.md target exists yet (use grill-me).
---

# /grill-with-docs — interview that persists to disk

Same interview mechanism as [grill-me](../grill-me/SKILL.md) (work in rounds covering the whole
answerable frontier, stay honest about vagueness, don't accept passive agreement) — the difference
is entirely in what happens to a resolved answer.

## Where each resolved answer goes

1. **Domain term / glossary entry** — write it to the project's `CONTEXT.md` (or equivalent
   vocabulary doc) as soon as it's resolved, not batched to the end. This is the actual point of
   the skill: agreed vocabulary so nobody re-derives the same term next session.
2. **Architecture Decision Record** — in the project's decisions file, or one page in the vault's
   `wiki/decisions/`. Only write one when the decision clears **all three** gates:
   - Hard to reverse
   - Surprising without the context behind it
   - Involves a real trade-off, not a default with no real alternative
   Most resolved answers do **not** clear this bar. Don't create an ADR by default; the glossary
   is not a spec, and not every answer needs a ledger entry tracing it to a spec/ticket/test.
3. **Everything else** — leave it in the conversation. Persisting everything defeats the purpose:
   a project's docs should hold the vocabulary and the real decisions, not a transcript.

## When to use vs. `grill-me`

- Use this one when there's a real repo to write into and the scope fits one sitting.
- Use plain `grill-me` for abstract planning with no codebase yet, or when nothing should persist.
- For effort too large for one session, chart it as decision tickets instead (a different shape of
  problem — not handled by either grilling skill).

## Related

[grill-me](../grill-me/SKILL.md) is the stateless sibling. [wait-what](../wait-what/SKILL.md) is
the after-the-fact counterpart to both.

## Source

Idea from Matt Pocock's `/grill-with-docs` skill (`github.com/mattpocock/skills`). Independent paraphrase,
not a copy of the original file.
