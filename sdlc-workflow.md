# Software Workflow (SDLC) — Optional Add-on for Developers

> The path from an idea to a released change. The assistant follows it for every software task while
> [vault-profile.md](vault-profile.md) says `Engineering rules: on`. This page says **when** each thing
> happens; the rules themselves are in [engineering-rules.md](engineering-rules.md).
> A team or client project that has its own process uses that one instead: name it in the project's hub.

---

## First: how big is it?

The assistant says the size and the stage in one line before it starts, for example
`Feature · stage 1, requirement`.

| Size | What it is | Stages |
|---|---|---|
| **Small fix** | one known fault in one place, the wanted behaviour is clear | 1 in one sentence, then 5, 6, 7, 9 |
| **Feature or change** | anything new, or a change to how something works | all nine |
| **Trial** | throwaway code to answer a question | say it is a trial, get the owner's yes, build it, write down the answer, delete it. It is never released |
| **Emergency** | production is broken now | 5, 6 and 8 with the way back ready and the owner's yes; the missing stages the same day |

Not sure between two sizes? Take the bigger one.

## The nine stages

| # | Stage | What is done | Where it is written | Go on when |
|---|---|---|---|---|
| 1 | **Requirement** | Who needs what, and why. Edge cases. What is not included. A vague idea: use `grill-me` | [feature spec](templates/feature-spec-template.md) parts 1–2 | the owner agrees this is the need |
| 2 | **Design** | Which layer does what: screen or API, business logic, data. Errors, logging, security, data changes. The option not taken | spec part 3; big choices in the project's `-decisions.md` | every requirement has a place in the design |
| 3 | **Test scenario** | The steps a person will do on the screen, with the exact result expected | [test scenario](templates/qa-test-scenario-template.md) | it covers a normal case and a failing case |
| 4 | **Approval** | Cut the work into small pieces. Large or risky: use `plan-review-panel` | spec part 4 | **the owner says yes to the spec. No code before this** |
| 5 | **Build** | One piece at a time, in the layers the project already has. Tests for logic with branches | the code repo | the piece is complete and readable |
| 6 | **Check** | Lint, types, tests, build. Then walk the test scenario on the real screen | results in the test scenario | everything passes (engineering rules 6 and 8) |
| 7 | **Review and commit** | Read the whole change against the spec. Show a short summary | the commit and the project's `-changelog.md` | the approval level in the profile allows it, or the owner says yes |
| 8 | **Release** | Data changes as ordered scripts with a tested way back. Check the live system afterwards | spec part 5 | the owner says yes to this release |
| 9 | **Learn** | Status and changelog up to date. A fault gets its cause and a regression test. Anything reusable becomes a wiki page | `wiki/` | the next session could continue with zero questions |

## Rules for the path

1. **A stage is never skipped silently.** If one does not fit, the assistant says which one and why.
2. **The stage is written in the project's `-status.md`** (`Stage:` line), so work stopped at any point
   continues at the right place.
3. **Going back is normal.** If building shows that the requirement or design was wrong, change the spec
   first, get the owner's yes for the change, then change the code.
4. **New wishes on the way** go to *Found, not approved* (AGENTS.md rule 18). They get their own path.
5. **A limit is reached in the middle?** The stop policy (AGENTS.md rule 22) comes first.

---

## Related

- [engineering-rules.md](engineering-rules.md) — architecture layers, git, tests, database releases
- [templates/feature-spec-template.md](templates/feature-spec-template.md) — requirement, design, plan and release on one page
- [templates/qa-test-scenario-template.md](templates/qa-test-scenario-template.md) — the test scenario of stage 3
- [AGENTS.md](AGENTS.md) — the general rules
