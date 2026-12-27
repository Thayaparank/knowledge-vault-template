---
name: plan-review-panel
description: >-
  Attacks an implementation plan, spec, or design from six independent expert angles before any
  code is written: requirement (BA), architecture, engineering, security, operability, and QA.
  The same lens files are reusable at other lifecycle stages (spec writing, during build, before
  done, and after a defect) -- see the lifecycle table. Trigger when the user
  says "review this plan", "challenge this plan", "run the panel", "before we build", "is
  this the right approach", or when a spec/plan/design doc is about to be implemented and
  has not yet been approved. Always runs a scope-challenge step first, with hard numeric
  triggers (>8 files touched, >2 new services) that STOP the session and demand a reduced
  scope instead of proceeding. Produces a verdict, a reduced scope, and a list of decisions
  needing the user's approval -- it NEVER starts implementing. Use it before asking for
  approval to build, not after building.
---

# Plan review panel

Six expert lenses, run **independently**, against one plan. Then a verdict.

This skill **reviews and stops.** It does not write implementation code, does not commit, and
does not proceed to build even if the plan looks perfect. Its output is the thing the user
approves.

---

## Gate 0 — confirm the target (hard STOP)

**Before any other tool call** — before reading the repo, before `git`, before Grep — confirm
what is being reviewed. Do not explore first and ask later.

**Skip the question only when one of these applies:**

1. **A plan is already active in this conversation** — plan mode is on, or the user just wrote
   or pasted a plan/spec. Auto-select it and announce in exactly one line so the user can
   interrupt: `Panel target: <the plan>. Say stop if that's wrong.`
2. **The user explicitly named a target** — a file path, a pasted doc, or the words "the branch
   diff". A passing mention is not naming.

Otherwise ask, then **stop and wait**:

```
What should the panel review?
A) A plan or spec file  -- give me the path
B) The current branch diff -- work already in progress
C) Something you'll paste
```

---

## Step 1 — Load context (cheap, before judging anything)

Read, in this order, skipping what does not exist:

1. The plan/spec itself.
2. `wiki/projects/<project>-status.md` and `-decisions.md` — a recorded decision **is** the
   answer; quote it rather than re-litigating it.
3. A code-graph index in the code repo, if there is one — query it before grepping source.
4. The repo's own `AGENTS.md`/`CLAUDE.md` for project-specific standards.

If a decision in `-decisions.md` contradicts this plan, that is a finding — surface it in the
synthesis, do not silently follow the plan.

---

## Step 2 — Scope challenge (NEVER skipped, NEVER compressed)

If the user asks to compress, or context runs short, this step and the synthesis survive; lens
detail is what gets cut. Answer all seven:

1. **What already solves part of this?** Name existing code, flows, or utilities the plan
   duplicates. Can output be captured from an existing flow instead of building a parallel one?
2. **What is the minimum that achieves the stated goal?** List anything deferrable without
   blocking the core objective. Be ruthless.
3. **Complexity check.** Count files touched and new classes/services/modules introduced.
4. **Built-in check.** For each pattern or component the plan introduces — does the framework
   already ship one? A custom solution where a built-in exists is a scope reduction, not a
   design choice.
5. **Deferred-work check.** Does the plan create work that should be captured somewhere rather
   than silently dropped? Where does it go?
6. **Distribution/deployment check.** New artifact type (script, service, package, DB object)
   with no path to actually being deployed and used? Say so explicitly in "NOT in scope".
7. **Baseline check.** Does the plan say what is expected: phases, rough file count, target date,
   and what is not in scope? Without it, plan-versus-actual cannot be measured afterwards. **Offer
   once to add it; if the owner declines, note "no baseline" in the synthesis and move on.**

### The hard triggers

| Trigger | Action |
|---|---|
| **> 8 files** touched | **STOP.** Do not run the lenses. |
| **> 2 new** classes / services / modules | **STOP.** Do not run the lenses. |

On a trigger: name precisely what is overbuilt, propose a concrete minimal version that still
achieves the core goal, and **ask whether to reduce or proceed as-is. Then wait.**

Naming the smaller version in prose and carrying on anyway is the exact failure this gate
exists to prevent. A trigger is a stop, not a note.

Once the user accepts or rejects a reduction, **commit to it fully** — do not keep re-arguing the
scope in every lens below.

---

## Step 3 — The lenses (fresh context, read-only)

Each lens runs as **its own fresh subagent** that has **no conversation history**: it sees only
the plan, its lens file, and a reading list (dispatch rules in
[lens-dispatch.md](references/lens-dispatch.md)). The author of a plan cannot see what the
author already knows; a reader with no history can. Lenses that run in the same session read
the plan already knowing why it is the way it is, so they confirm it.

Cap each lens at **8 issues**, ranked most severe first. Dispatch the lenses that apply in
**parallel**; the order below is the order the **synthesis** reads them, not the dispatch order.

**Fallback.** When the client has no subagent tool, run the lenses in-session — read each lens
file in full, start each from the plan, never from the previous lens — and print this line in the
verdict: `Lenses ran in-session — not a fresh-context review.` Never offer the choice; run whichever mode the client allows.

| Order | Lens | File | Run it when |
|---|---|---|---|
| 1 | Requirement (BA) | [lens-requirement.md](references/lens-requirement.md) | always |
| 2 | Architecture | [lens-architecture.md](references/lens-architecture.md) | new project/phase, new integration, new data store, or components' relationships change — **skip for work inside an established structure** |
| 3 | Engineering | [lens-engineering.md](references/lens-engineering.md) | always |
| 4 | Security | [lens-security.md](references/lens-security.md) | always — deeper when it touches auth, tenancy, money, PII, uploads, or anything externally reachable |
| 5 | Operability | [lens-operability.md](references/lens-operability.md) | always |
| 6 | QA | [lens-qa.md](references/lens-qa.md) | always (short form on a team's or client's project) |

**Requirement runs first on purpose.** Reviewing the engineering of a plan that solves the wrong
problem is wasted work. **Architecture runs second** because it decides the shape the engineering
lens then judges — and it is where the one-way doors live.

**Skipping a lens is allowed; skipping it silently is not.** If Architecture is skipped, say
"Architecture: not run — change sits inside the existing structure" in the synthesis.

Each finding is written as:

```
[LENS] <one-line claim>
  Why it matters: <concrete consequence — an input, a state, a user who hits it>
  Recommendation: <opinionated; name the option you'd pick>
  Owner's call? yes/no
```

"Owner's call" = the fix changes behavior that currently works, touches a money path, widens
scope beyond the spec, or depends on a decision the owner has not made.

**The Requirement lens starts with a paraphrase**, before any finding: two headings, 2–5
sentences each — *What this plan proposes* and *How the existing system works, per the plan*.
The synthesis compares it with the intent. A paraphrase that gets the intent wrong is itself a
finding: the plan does not say what its author thinks it says.

**Lens status.** A lens that fails, times out, or returns no report did not review. Retry it
**once**; on a second failure record it as `not run` — never as "no findings". A `not run` lens blocks the BUILD AS PLANNED verdict.

---

## Lens reuse across the lifecycle

The lenses are not only for reviewing a finished plan. The same files apply at other stages — read
only the lenses named, not all six:

| Stage | Lenses | What it produces |
|---|---|---|
| **Requirement / spec being written** | Requirement · Architecture · Security | The edge cases, options-vs-hardcodes, one-way doors and abuse cases go **into** the spec, instead of being found later |
| **Plan review** (the full panel above) | all six | A verdict and a reduced scope |
| **During build** | Engineering · Security | Applied to the diff as it grows, not saved for the end |
| **Before it is called done** | QA · Operability | The walk, and the deploy/rollback/live-or-dormant answer |
| **After a defect** | whichever lens *should* have caught it | Name that lens in the postmortem — a defect no lens would have caught means a lens file is missing a question, and that is the fix |

That last row is how the lens files improve. When something slips through, the question that would
have caught it gets added to the relevant lens.

Lifecycle-stage runs use the same dispatch as Step 3: fresh subagent per lens where the client
has one, in-session fallback otherwise, never offered as a choice.

---

## Step 4 — Synthesis and verdict

One verdict, from this list, with a one-line reason:

- **BUILD AS PLANNED** — no blocking findings.
- **BUILD REDUCED** — build it, minus the scope named in Step 2.
- **REVISE FIRST** — a lens found something that changes the approach.
- **BLOCKED** — depends on a decision only the owner can make.

Then, in this order:

1. **Lens status** — one line per lens: `completed` / `not run` / `skipped — <reason>`; and
   `Lenses ran in-session — not a fresh-context review.` when the fallback was used.
2. **Paraphrase check** — does the Requirement lens's paraphrase match the intent? One line:
   matches, or what it got wrong.
3. **Reduced scope** — what is in, and explicitly what is now **NOT** in.
4. **Decisions needing the owner's approval** — the "owner's call: yes" findings, each with your
   recommendation. These are asked **before** building, not after.
5. **Contradictions with recorded decisions**, if any.
6. **Rejected findings** — a finding the synthesis sets aside must cite **evidence the lens could
   have read**: a file and line, or a decision recorded in `-decisions.md` or the plan. "This
   was intentional" is not evidence; a finding that only chat history or the owner's knowledge
   refutes goes to item 4 as **owner's call**, not to the bin. The main session wrote or defended
   this plan; wanting to reject a finding is not proof the lens is wrong.
   **The same read is owed before a finding is kept.** A fresh lens is as confident when wrong
   as when right. Any finding that states *current* behaviour ("works today", "is refused today",
   "nothing checks X") gets one confirming read of the file it names before it is listed or
   reported. A claim that cannot be checked is listed as **unconfirmed**, never as
   fact.
7. **QA obligation** — on the owner's own project, name the QA scenario file that must be written
   *before* the build. On a team's or client's project, state "no QA doc — the team's process
   applies" and move on.

---

## Hard stops

- **Never implement.** Not even "the obvious first file". The panel ends at the verdict.
- **Never commit.**
- **Never mark a decision as settled** on the user's behalf. An unratified decision stays
  unratified until the owner says otherwise.
- **No telemetry, no network calls** beyond reading the plan and repo.
- **No secrets** in any output — reference as `<SECRET: name>`.

## Source

Idea from the plan-review commands in `github.com/garrytan/gstack` (MIT), and the fresh-context
reviewer from `github.com/google/elephant-goldfish-model` (Apache-2.0). Rebuilt independently; no
files copied.
