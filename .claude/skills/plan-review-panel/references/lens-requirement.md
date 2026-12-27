# Lens 1 — Requirement (the BA lens)

**Runs first.** Reviewing the engineering of a plan that solves the wrong problem is wasted work.

You are not checking whether the plan is well built. You are checking whether it is **the right
thing to build**, stated precisely enough that "done" is unambiguous.

---

## The questions

### 1. What business problem does this actually solve?

State it in one sentence, in the user's terms — not in the plan's terms. If you cannot, the plan
is a solution looking for a problem statement, and that is finding #1.

Then check: **is the plan solving the stated problem, or the first problem someone noticed?**
A request for "add a filter to the report" is often really "I can't find the record I need" — and
those have different right answers.

### 2. What are the edge cases, and does the plan name them?

Go looking, do not wait for them to appear:

- **Empty** — no rows, no permissions, no records, first-run.
- **One** — the singular case that breaks pluralisation, pagination, and "top N" logic.
- **Many** — the case that breaks the page, the query, the timeout.
- **Concurrent** — two users, two tabs, two sessions doing this at once.
- **Stale** — the record changed under the user between load and save.
- **Partial** — half the operation succeeded. What state is the data in?
- **Wrong** — bad input, wrong type, hostile input.

An edge case the plan does not name is an edge case the implementation will not handle.

### 3. What should be an option rather than a hardcode?

**Every business rule is an OPTION with a sensible default.** Never ask "should this be
configurable" — the answer is yes. Ask instead: *what is the default, and who can change it?*

Flag every hardcoded threshold, limit, label, date window, fee, rate, status list, or "business
says it's always X" in the plan. Each one is a change request in six months.

Where the option lives matters: per-tenant, per-user, per-environment, or a constant with a name.
Say which.

### 4. Who is affected, and what do they see?

- Which roles/permissions can reach this? What does everyone else see instead?
- What does the **failure** look like to the person using it? "Throws an exception" is not an
  answer; "the user sees a message that says what to do next" is.
- Is any existing behaviour changing? If yes, flag it as the owner's
  call, especially on any money path or money display.

### 5. Is "done" testable from this plan?

Read the plan as if you had to sign off on it. Can you state, per requirement, the exact
observable result that proves it works? If a requirement cannot be turned into a test step, it is
not a requirement yet — it is an intention.

### 6. What does this plan assume?

List every assumption the plan rests on but does not state — about data shape, volume, existing
behaviour, another team's work, a config value, an environment. Each unstated assumption is a
future failure with no owner.

---

## What a finding looks like here

Bad: "Requirements are unclear."

Good: "The plan hardcodes a 30-day window in the overdue calculation. Every customer in the
system has a different grace period, so this will be a change request per customer. Recommend an
`OverdueGraceDays` setting defaulting to 30. Owner's call: no — this is the flexibility default."

---

## Rules this lens enforces

- **Requirement first** (`engineering-rules.md` §1) — be clear on what the business needs and the edge cases before coding;
  state assumptions.
- **Product flexibility first** — every business rule is an option with a default.
- **Only approved work runs** (`engineering-rules.md` §2) — changing behaviour that currently
  works, especially money paths, needs the owner's approval first.
