---
name: wait-what
description: >-
  Re-explains the immediately preceding answer in plainer language when the user signals
  confusion. Use when the user says "wait what", "wait, what?", "you lost me", "huh?",
  "I don't follow", "too much jargon", "explain that simpler", "explain like I'm five",
  "ELI5", or otherwise indicates the last response didn't land -- and proactively if the assistant's
  own last message leaned on undefined acronyms, invented terms, or dense mechanism-before-why
  explanations. Does not just shorten the previous answer; rebuilds it from the specific point
  of confusion.
---

# /wait-what — re-explain, don't just shorten

Confusion is a signal about a specific point, not a request for fewer words. Treat it that way.

## What to do

1. **Locate the exact break.** Identify the one term, step, or leap in reasoning that most likely
   caused the confusion — don't assume the whole answer needs rework.
2. **Re-explain only that part, in plain language.** Reuse vocabulary already established in the
   conversation, or in the project's own docs (`AGENTS.md`, `CLAUDE.md`, `CONTEXT.md`, README) if present —
   don't introduce new jargon to replace the old jargon.
3. **State the "why" before the mechanism.** If the original answer led with implementation detail,
   flip the order: what problem this solves, then how.
4. **Don't just trim.** A shorter answer that still assumes the same background knowledge fails the
   same way the first one did, just faster.

## What NOT to do

- Don't apologize at length or restate "let me clarify" more than once.
- Don't produce a *shorter but equally dense* answer — that's pruning, not re-explaining.
- Don't invoke this for answers that are merely long but already clear; that's a length/format ask
  ("give me the short version"), not a clarity ask.

## Signs it worked

- The re-explanation is shorter **and** clearer, not just blunter.
- Context the first answer silently assumed is now stated.
- Domain terms are defined inline instead of reused without explanation.
- If used again in the same conversation, clarity holds — it doesn't degrade with repetition.

## Related

For preventing jargon in the first place — settling domain vocabulary into `CONTEXT.md` before
work starts, rather than fixing confusion after — see [grill-with-docs](../grill-with-docs/SKILL.md).
[grill-me](../grill-me/SKILL.md) is a related but distinct, repo-less scoping interview.

## Source

Idea from Matt Pocock's `/wait-what` skill (`github.com/mattpocock/skills`). Independent paraphrase,
not a copy of the original file.
