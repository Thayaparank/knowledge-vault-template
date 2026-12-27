# Lens 5 — Operability

Not "does the code work" — **can this be shipped, watched, and undone by a tired person at an
awkward hour.**

---

## The questions

### 1. How does it reach the environment it has to run in?

Every new artifact needs a path to being deployed and used. Name it, or flag its absence:

- New **DB object** → does it follow this repo's own release standard (migrations, ordered
  release scripts, object files)? A plan that ignores it ships a change no release picks up.
- New **script / tool** → where does it live, who runs it, is it committed?
- New **config value** → which environments need it, and what happens in the ones that do not
  have it yet?
- New **endpoint / page / job** → how is it registered, and is it reachable by the right roles?

Code with no distribution path is code nobody can use. If the plan defers this, it goes in the
explicit **"NOT in scope"** list — never silently dropped.

### 2. The four gates

Lint, typecheck, tests, build. For this plan:

- Do all four currently pass on this branch? If not, that is the first task, not this plan.
- Will the plan's changes plausibly keep them green?
- **Judge a gate on the tool's own exit code**, and read the tail of its output. A gate piped
  through `tail`/`head` reports the pipe's exit status, not the tool's — a failed build can
  read as exit 0.

### 3. What happens when it goes wrong in production?

- **How would anyone find out?** If the only detection is a user complaining, say so.
- **What is the rollback?** Revert the commit / flip a setting / restore data / nothing-possible.
  If the answer is "nothing possible", that changes how carefully the change should ship — and it
  is the owner's call.
- **Is any part of this irreversible?** Data migrations, deletes, schema drops, anything writing
  to a shared/production store. Irreversible steps get called out by name.

### 4. Live or dormant?

Every change is one or the other, and the owner must be told which:

- **Live** — behaviour changes for users the moment it ships.
- **Dormant** — gated behind a default-off setting or flag; ships but does nothing yet.

A plan that does not say which is incomplete. Prefer dormant for anything touching behaviour that
currently works.

### 5. Branch and repo correctness

- Which **repo** and which **branch**? Verify, do not assume — some repos hold more than one
  application or release line on different branches.
- Is the base branch **fresh**? A feature branch should be cut from a just-updated base.
- If work will be pushed: is `@{u}` the branch's own remote, and not a shared integration branch?

### 6. Does it fit this project's existing standards?

Read the repo's own `AGENTS.md`/`CLAUDE.md`. Project-specific standards outrank general good practice —
a "better" approach that fights the repo's conventions is a worse approach.

### 7. Is the work sized for supervision?

If a task is too big to review in one pass, it is too big to delegate. Break the plan
into pieces where each has a written spec and an acceptance check (a grep, a test, a screen).
Name the acceptance check for each piece — "it works" is not one.

### 8. Documentation and tracking obligations

What has to be updated alongside the code, per this project's own conventions? Typically: the
repo CHANGELOG, the project `-status.md` / `-changelog.md`, and any testing-history doc. Name
them so they are not remembered too late.

Follow the project's policy on disclosing AI assistance (`engineering-rules.md` §4), the same way in
commits, PRs, and docs.

---

## What a finding looks like here

Bad: "Deployment needs thought."

Good: "Step 6 adds a column with a hand-run script. This repo ships schema changes only through
numbered migrations, so a loose script will not be picked up by the release. Recommend turning
step 6 into a migration with a rollback before any SQL is written. Owner's call: no — this is the repo's existing standard."

---

## Rules this lens enforces

All in `engineering-rules.md`: §2 live or dormant, and approval for irreversible steps · §3 task
sizing and written acceptance checks · §4 git discipline · §7 database changes are releases · §8
judge a check by its own exit code.
