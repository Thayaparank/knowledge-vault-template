---
title: Spec — <feature name>
type: feature-spec
project: <project>
date: YYYY-MM-DD
status: draft | approved | built | released
summary: One line — what a person can do after this that they cannot do now.
---

# Spec — <feature name>

> Stages 1, 2, 4 and 8 of [sdlc-workflow.md](../sdlc-workflow.md). Save it as
> `outputs/<project>/NNN-spec-<feature>.md`. Keep it to what is needed to decide and build. Write
> `not known yet` where something is open; never fill a gap with a guess.

## 1. Requirement

- **Who needs it, and why:** <person or role, and the problem today>
- **What must be true afterwards:** <one line each, something a person can check>
- **Not included:** <what this does not do>

## 2. Edge cases

| Case | What should happen |
|---|---|
| <empty, wrong or very large input> | <result the user sees> |
| <no permission, or two people at the same time> | <result> |

## 3. Design

| Layer | What changes |
|---|---|
| Screen or API | <screens, endpoints; no business rules here> |
| Business logic | <rules and calculations> |
| Data | <tables, files, data changes> |

- **Errors and logging:** <what can fail, where it is caught, what is logged; no secrets>
- **Security:** <who may do this, what input is checked>
- **Option not taken:** <the other way, and why not>
- **What could break:** <things that work today and touch this>

## 4. Plan

- [ ] <piece 1: small enough to review in one go>
- [ ] <piece 2>

**Test scenario:** <link to NNN-qa-<feature>.md>
**Approved by the owner:** <date, or "not yet">

## 5. Release

- **Steps, in order:** <scripts, settings, deployment>
- **Way back:** <how to undo it, and when it was tried>
- **Check afterwards:** <what to look at on the live system>
- **Released:** <date and version, or "not yet">
