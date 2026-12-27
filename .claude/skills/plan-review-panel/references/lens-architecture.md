# Lens 2 — Architecture (system shape, at project or phase start)

**Not the same as the engineering lens.** Engineering asks *"is this change well built?"* — file by
file, layer by layer. Architecture asks *"is this system the right shape?"* — and it is mostly about
the decisions that are **expensive or impossible to reverse later**.

**When to run it:** a new project, a new phase, a new integration, a new data store, or any change
that alters how components talk to each other. **Skip it** for work inside an established structure
— running it on a bug fix produces noise.

---

## The organising question

**Which decisions here are one-way doors?**

Sort every architectural choice into two piles:

- **Reversible** — a library, a naming convention, an internal method shape. Decide fast, move on,
  do not spend review time here.
- **One-way** — the data model, the trust boundary, the tenancy model, the integration seam, the
  hosting shape, anything with data already written into it. **These are the entire point of this
  lens**, and each one that survives review should become a decision record (`wiki/decisions/`).

Time spent agonising over reversible decisions is time not spent on the ones that will still be
constraining the system in three years.

---

## The questions

### 1. What are the pieces, and who owns which data?

Name the components and, for each, the data it is the **owner** of versus data it merely reads. Two
components writing the same data is the beginning of most consistency problems. If the plan cannot
answer "who owns this record", that is finding #1.

### 2. Where is the trust boundary — and is there exactly one?

Which layer authenticates the caller and decides what they may see? Everything inside it is trusted;
everything outside must be treated as hostile. **Two trust boundaries means neither is enforced.**
Internal services must not re-decide identity — they do not own it.

### 3. How does this meet the existing system?

Most work extends something that already exists and cannot be broken. Ask:

- Is the new thing **isolated** from the existing system, or does it reach into its internals?
- If the new component fails or is removed, does the existing system keep working?
- Does it follow the existing repo's structure, or invent a parallel one alongside it?

### 4. Build, extend, or use what is there?

Three options, always. The plan should say why it picked one:

- **Extend** something that already exists — usually right; cheapest to maintain.
- **Build** new — justified when the existing thing would be distorted by the change.
- **Adopt** a library/service — justified when it is a solved commodity problem.

A plan that builds where extending would work is the most expensive kind of scope error, because it
does not look like scope creep. It looks like architecture.

### 5. The data model — the hardest thing to change

Schema outlives code. For any new or changed data shape:

- What is the **key**, and can it change? (Natural keys usually can.)
- What is **required at write time** versus derived later? Adding a required column to a populated
  table is a migration; adding it at design time is free.
- Multi-tenant: **where does the tenant id live**, and is it on every row that needs it?
- What must be **audited** — who changed this, when? Retrofitting an audit trail is painful.

### 6. Failure and dependency

- If a dependency (DB, external API, model provider, queue) is **down or slow**, what does the user
  see? Timeouts, retries, degraded mode — named, not assumed.
- Are failures **contained**, or does one slow call exhaust a shared resource and take the app down?
- What is **synchronous that could be asynchronous** — and vice versa? Both errors are common.

### 7. Does the shape match the actual load?

Real numbers, not aspiration: how many users, records, requests, documents — **today**, and
plausibly in a year? A design for scale that will not arrive is over-engineering; a design that
falls over at 10× known volume is under-engineering. Say which risk is being taken.

### 8. Can the team that owns this operate and reason about it?

Match the design to the people who will run it. For one person or a small team, an architecture
that needs several specialists is the wrong one, however elegant. Prefer fewer moving parts, boring proven components, and one obvious place
to look when something breaks.

### 9. What has to be written down?

Output of this lens is not only findings — it is **which decisions deserve a decision record**. A one-way-door
decision that lives only in a plan document will be silently contradicted within months.

---

## What a finding looks like here

Bad: "The architecture could be cleaner."

Good: "Both the web API and the search service write to the index table, so neither owns it — a
schema change requires coordinated deploys of two services, and a partial deploy corrupts search
results. Recommend the search service owns writes and the API reads through it. One-way door: this
becomes very expensive once the store is populated. Owner's call: yes."

---

## Rules this lens leans on

- **`engineering-rules.md` §1** — layered architecture, follow the existing structure.
- `wiki/decisions/` — where the one-way doors get recorded.
