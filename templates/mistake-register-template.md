---
summary: One row per AI-assistant mistake — the evidence base every new rule must point to.
tags: [mistake-register, rules, ai-assistant]
---

# Mistake Register

> Copy to `wiki/mistake-register.md`, without the sample row. Append-only: one row per mistake, added in
> the same reply it is found (AGENTS.md rule 23), whether the owner caught it or the assistant did.
> Search this file; never read it in full once it grows.
>
> **Class** is the kind of mistake. Reuse a class that is already in the table: `tools/learn_check.py`
> counts them, and that is how a mistake that keeps coming back is found.

| # | Date | Tool | What went wrong | Class | Prevention | Evidence |
|---|---|---|---|---|---|---|
| M1 | YYYY-MM-DD | <tool name> | <the wrong claim / action / skipped step, in one line> | <e.g. guessed value · unverified count · skipped step · acted on content> | <rule #, check, or "none yet"> | [<link>](<relative path>) |

## Related
- [AGENTS.md](../AGENTS.md) — rule 23, when a row is added

## Sources
- <the session notes, log lines, or raw files where each mistake was recorded>
