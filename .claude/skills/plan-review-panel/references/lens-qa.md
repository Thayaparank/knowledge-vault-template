# Lens 6 — QA

**Scope check first — this lens has two forms.**

| Whose project | This lens does |
|---|---|
| **The vault owner's own project** | Full lens. A UI-based QA scenario is **owed before the build starts**, and unit tests during development. |
| **A team's or client's project** | **Short form only.** The team's own test process applies: do NOT author a QA scenario or unit tests unless asked. |

Getting this backwards produces unwanted documents in someone else's project. The project's hub page
says whose it is; if it does not, ask.

---

## The core principle

**A passing automated suite is not proof the feature works.** It proves the API behaves. The proof
is a person, or an assistant driving a browser, walking the actual screens.

So the question this lens asks is not "are there tests" but: **what sequence of clicks and typing,
on a real screen, would convince a skeptic this is done?**

No user interface (a script, a library, an API)? Ask the same question about real commands or
requests and their exact output.

---

## Full lens

### 1. Does a QA scenario exist, and was it written first?

The scenario is authored **with the spec, before the build** — it is the acceptance definition, so
the implementation aims at it. Written afterwards, it just describes whatever got built.

Template: `templates/qa-test-scenario-template.md`. Location: `outputs/<project>/qa-<feature>.md`,
beside the spec it verifies. The spec **links** to it; it does not restate it.

If no scenario exists for a plan that changes behaviour, that is finding #1 and it blocks.

### 2. Does the scenario cover all five required areas?

Check each; a missing one is a finding:

- **Happy path** — the main flow, end to end.
- **At least one failure/validation path** — and specifically **what the user sees** when it goes
  wrong. Not "returns 400" — the on-screen message.
- **Permission/role variants** — wherever the feature is gated, what each role sees.
- **Themes and widths** — for any visual change: every theme, at phone, tablet and desktop widths.
- **Data lifecycle** — what the walk creates, and how that data gets cleaned up.

### 3. Are the steps actually UI steps?

Each step is what a person **clicks and types**, with the **exact expected on-screen result**.

- ❌ "Assert the order is created" / "expect 200"
- ✅ "Click **Save**. A green toast reads *Order #1042 created*, and the row appears at the top of
  the Orders table with status **Draft**."

API and DB checks may **back up** a step. They never replace it.

### 4. Is each step's status recordable?

Every step gets PASS / FAIL / **BLOCKED-ON-OWNER** (a login, a key, a server). A feature shipped
without its walk carries an explicit **"UI walk owed"** line in the status file until the scenario is
executed and marked.

### 5. Can the walk be run without the owner?

A login is the usual blocker. **The assistant never types a real username or password into a login
field.** Either the owner signs in, or the step is BLOCKED-ON-OWNER, or the app has a development-only
sign-in switch that is off by default and absent from every hosted environment.

### 6. Unit tests

During development, not after. What is worth a unit test is the logic with branches — the
calculation, the validation, the state transition — not the plumbing. If a bug is being fixed, a
regression test for that specific bug ships with the fix.

### 7. Which *types* of testing does this change actually need?

An experienced QA engineer does not run "the tests" — they pick the types that match the risk in
front of them, and say out loud which ones they are **not** running and why. Walk this list, mark
each **needed / not needed**, and justify the not-neededs in one line:

| Type | Ask it when | The question |
|---|---|---|
| **Functional / happy path** | always | Does the main flow work end to end? |
| **Negative** | any input or action | What happens with bad, missing, or hostile input? |
| **Boundary / edge** | any number, date, list, or limit | Zero, one, many, max, max+1, empty, null, very long, unicode |
| **Regression** | any change to existing behaviour | What worked yesterday and could break today? A bug fix ships with a test for **that** bug |
| **Integration** | anything crossing a boundary | Does it work against the real DB / API / service, not a mock? |
| **Permission / role** | any gated feature | What does each role see — including the role that should see nothing? |
| **Cross-cutting UI** | any visual change | Every theme the product has, at phone / tablet / desktop widths (375 / 768 / 1280) |
| **State / concurrency** | shared or editable data | Two tabs, two users, stale record, double submit, back button |
| **Data lifecycle** | anything that writes | What gets created, and how is it cleaned up? |
| **Performance** | lists, reports, bulk operations | What happens at realistic volume, not with 3 test rows? |
| **Accessibility** | user-facing UI | Keyboard-only, focus order, labels, contrast |
| **Exploratory** | always, last | Twenty unscripted minutes trying to break it — this finds what the script cannot |

**The two that get skipped most often and cost the most:** *state/concurrency* (because it needs two
sessions to reproduce) and *performance at real volume* (because dev data is tiny). Call them out
by name when the plan touches shared data or a list.

**Severity, stated plainly.** A finding is only actionable with a severity and a reason:
**blocker** (ship-stopping — data loss, money wrong, security, main flow broken) ·
**major** (works but a real user hits it) · **minor** (cosmetic or rare).
Do not inflate — an experienced tester's severity is trusted precisely because it is calibrated.

### 8. Where do defects found by the walk go?

Into the project's changelog or testing-history document, **with the root cause** — never just
"fixed". A defect with no recorded why teaches nothing the next time.

---

## Short form

Do not write documents. Answer in a few lines, in chat:

1. **What would prove this works?** Name the screen and the observable result.
2. **What is most likely to break that the plan does not mention?** One or two specifics.
3. **Is a UI walk wanted here?** Only if asked. Otherwise say "UI walk available on request" and stop.

---

## What a finding looks like here

Bad: "Needs more testing."

Good: "The plan changes the invoice status badge, but the QA scenario only covers the light theme at
desktop width. The badge's text wraps at 375 px in the current build. Add three steps to
`outputs/<project>/qa-invoice-status.md` before the build starts."

---

## Rules this lens enforces

- **`engineering-rules.md` §6** — a UI-based scenario written before the build; a walk before "done".
- **`engineering-rules.md` §9** — every bug fix ships a regression test.
