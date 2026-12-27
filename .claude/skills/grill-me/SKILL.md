---
name: grill-me
description: >-
  Runs a structured interview to turn a vague idea into a committed, specific scope before any
  spec or code is written. Use when the user says "grill me", "grill this idea", "interview me
  on this", "help me think this through", or has a half-formed idea they want to commit to
  without yet knowing the specifics -- for a feature, a piece of writing, or a business decision.
  Do not use for questions that need a prototype to answer (UI feel, exact wording -- build first,
  then grill what's left), for scope too large for one session (split it first), or when the idea
  is already fully specified.
---

# /grill-me — interview a vague idea into a committed scope

The output tracks the quality of the user's answers, not the agent's guesses. This skill's job is
to ask good questions in the right order — not to write the spec on the user's behalf.

## How to run it

1. **Work in rounds, not single questions.** A round covers every question whose prerequisites are
   already answered — the whole current "frontier" at once. Never ask a question that depends on
   something still unresolved; wait for the round that unblocks it.
2. **Stay stateless.** Don't write files or scaffold a workspace during the interview. The only
   output is the clarified thinking — that feeds into whatever spec/plan step comes next, as a
   separate action.
3. **Push back, don't just record.** If an answer is vague, ask a follow-up in the same round
   rather than accepting it and moving on — a vague answer just relocates the vagueness downstream.
4. **Stop when it's genuinely unanswerable from thought alone.** If a question needs a prototype to
   resolve (how something feels, exact wording, a format choice you'd only know by seeing it),
   name that explicitly and move it to "build first, then decide" instead of forcing an answer.

## When NOT to run it

- The scope is too large for one session — split the work into pieces and grill one piece.
- The idea is already fully specified — grilling a finished spec just burns rounds.

## Failure modes to watch for

- **Passive agreement.** If the user is agreeing through every round without pushing back, the
  output is "confident nonsense" — decisions that sound settled but weren't actually made by them.
  Surface this if it happens: ask something sharper, or ask them directly if they actually hold
  this position.
- **Over-grilling.** If rounds keep spawning more rounds and the idea never reaches
  implementation, that's a failure in the other direction — call it and wrap up with what's
  settled so far.

## Signs it worked

- The user disagreed with or corrected something raised mid-interview.
- Rounds show real dependency order — later rounds build on earlier answers, not speculation.
- At least one answer surprised the user — something they hadn't consciously decided before.
- They can defend every choice afterward, because they made it, not the agent.

## Related

[wait-what](../wait-what/SKILL.md) is the after-the-fact counterpart: it re-explains a confusing
answer once one exists. `grill-me` works before any answer/implementation exists, resolving
vagueness through interview instead. [grill-with-docs](../grill-with-docs/SKILL.md) is the same
interview run statefully inside a repo, persisting vocabulary and qualifying decisions to disk.

## Source

Idea from Matt Pocock's `/grill-me` skill (`github.com/mattpocock/skills`). Independent paraphrase,
not a copy of the original file.
