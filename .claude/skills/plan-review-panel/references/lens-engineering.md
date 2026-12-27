# Lens 3 — Engineering

Reviewing **how** the plan proposes to build it. Assumes the requirement lens already passed.

The standard is `engineering-rules.md` §1: build it the way a developer/architect with 15+ years would — never a
throwaway script — and follow the **existing project's** architecture, not a parallel structure
invented for this change.

---

## The questions

### 1. Layering — does each concern sit where it belongs?

- **No business logic in controllers / code-behind / page events.**
- **No SQL in the UI layer.**
- Data access separated from the rules that use it.
- Does the plan follow the layering **this repo already uses**, or introduce a second pattern
  alongside it? Two patterns for the same job is worse than either one.

If the plan is vague about where code lands ("add a method to handle this"), that vagueness is
the finding — name the layer it belongs in.

### 2. Error handling — deliberate, or absent?

- Where is each failure **caught**, and is that the right layer? Catching too early hides it;
  too late loses the context needed to explain it.
- Does anything **swallow** an exception — empty catch, catch-and-log-and-continue, a bare
  `return false`?
- Do failures produce a message that actually says what went wrong?
- Is the approach **consistent with the rest of the codebase**, or ad-hoc try/catch sprinkled in?

### 3. Logging — a layer, or debris?

- Logging separated from business logic (a service/middleware), not `Console.WriteLine` /
  `Debug.Print` scattered through methods.
- Logged **at the boundaries and on failures**, with enough context to diagnose without a repro.
- **No secrets in logs** (`AGENTS.md` rule 11). Check specifically: connection strings, tokens, passwords,
  full request bodies, PII.

### 4. Right-sized diff

Favour the smallest diff that cleanly expresses the change — **but do not compress a necessary
rewrite into a minimal patch.** If the existing foundation is broken, say so plainly: "scrap this
and do X instead" is a legitimate finding, and a cheaper one now than after the patch lands.

Conversely: is the plan rewriting something that only needed a change? That is the same error in
the other direction.

### 5. Engineered enough — neither end of the scale

- **Under-engineered:** fragile, hacky, works for the demo case only, no error path, copy-pasted.
- **Over-engineered:** an abstraction with one implementation, an interface nobody else will
  implement, a factory for a thing constructed once, configuration for something that will never
  change, a pattern applied because it is a pattern.

Ask Brooks's question of every addition: is this solving a real problem, or one we created?

### 6. Repetition

Flag duplication aggressively — but distinguish **the same knowledge expressed twice** (fix it)
from **two things that merely look alike today** (leave them; they will diverge).

### 7. Structural and behavioural change in one step

Refactoring and changing behaviour in the same commit makes review impossible — nobody can tell
which line changed the outcome. If the plan does both, recommend splitting: **make the change
easy, then make the easy change.**

### 8. Reviewability

Is each proposed change small and cohesive enough to be reviewed in one pass? If a step cannot be
reviewed in one sitting, it cannot be safely delegated either — split it.

### 9. Boring by default

New framework, new library, new pattern, new infrastructure — each one spends a limited budget.
Is this the place to spend it? A proven, dull approach that the rest of the codebase already uses
beats a better one nobody else here knows.

If the plan adds a dependency: what does it pull in, is it maintained, and **does it contain
telemetry?** Call that out explicitly before proceeding.

### 10. Reversibility

If this turns out to be wrong, what is the cost of undoing it? Prefer changes that can be turned
off (a default-off setting, a flag) over changes that must be reverted. A dormant change is
recoverable; a live one that reshaped data is not.

---

## What a finding looks like here

Bad: "Error handling could be better."

Good: "Step 4 catches `SqlException` in the page code-behind and returns an empty list. A
connection failure and 'no matching rows' become indistinguishable to the caller, and the user
sees an empty grid with no explanation. Recommend letting it propagate to the existing handler
in `BaseService`, which already logs and surfaces a message. Owner's call: no — matches the
existing pattern."

---

## Rules this lens enforces

- **`engineering-rules.md` §1** — layering, centralized error handling, logging as a cross-cutting
  layer, small reviewable changes.
- **`engineering-rules.md` §5** — zero telemetry, in written code and in added dependencies.
- **`AGENTS.md` rule 11** — no secrets, including in logs.
