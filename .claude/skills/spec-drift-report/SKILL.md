---
name: spec-drift-report
description: >-
  Read-only check that a project's documents still describe its code. Compares the spec, status
  or design docs the user names (vault `outputs/<project>/`, `wiki/projects/<project>-status.md`)
  with the real code in the project's repo and writes a report listing ONLY the differences:
  feature in the doc but missing in code, fields or settings in the doc but not in code, a
  hardcoded value where the doc planned an option, and code built a different way than the doc
  says. Trigger when the user says "drift check <project>", "drift report", "does the spec still
  match the code", "is this doc stale", "check docs against code", or when a resumed project's
  status file is clearly older than its recent commits and the user asks whether it is still
  true. Never edits the doc or the code: it reports, the user decides which side to fix.
---

# Spec drift report — do the documents still describe the code?

A stale document is worse than none: the next session, or a delegate, builds on it. This skill
finds where a project's documents and its code have parted, and reports **only the differences**.
It never fixes them — the user decides whether the doc or the code is the one that is wrong.

## Step 0 — confirm the target (stop and ask if unclear)

Need three things. If the user named them, announce them in one line and go; otherwise ask once:

1. **Project** — and its **repo path**. Take it from the project's hub or status page. Do not search
   the machine for it: if it is not written there, ask.
2. **Which documents** — named files, or "the current spec + status". Default when only the
   project is named: the project's `-status.md` plus every `outputs/<project>/*spec*.md` whose
   front-matter `status` is not `shipped`-and-older-than-90-days. State the list before reading.
3. **A team's or client's repo:** only on an explicit ask, read-only, no git commands beyond
   `log`, `show`, `diff`, `status`.

## Step 1 — map each document to code

For each document, in order (one at a time, so output stays small):

- Pull out every **checkable claim**: file paths, class / function / endpoint / table / setting
  names, field lists, limits and defaults, "X calls Y", "uses library Z", "is live / dormant".
- If the repo has a code-graph index, query it first and read only the files it names. Otherwise
  search for each symbol.
- A claim with no symbol or path to look for is listed under **Not checkable** with the line it
  came from, and a note: *add a file or symbol link here to make the next check cheap.*

## Step 2 — compare and classify

Open the artefact for every difference before writing it down (a search hit, or a missing
one, is a candidate, never a finding). Each difference goes into exactly one kind:

| Kind | Example |
|---|---|
| **Missing in code** | the doc describes a cleanup job; no such job exists |
| **Incomplete model** | the doc lists 5 fields on a record; the code has 3 |
| **Hardcode where an option was planned** | the doc says "setting, default 30"; the code has `30` inline |
| **Built differently** | the doc says "Policy calls the checker"; the code calls it from Application |
| **In code, not in any doc** | a public endpoint, setting or table no document mentions |
| **Doc states a fact the code contradicts** | "replies unchanged", but a test pins a new reply |

Status words ("done", "live", "dormant", a commit hash) are claims too: check them against the
repo (`git log`, the setting's default) like any other.

**What is not drift:** a file the doc lists as *to be created* by an unfinished work order; code
style; anything the doc marks as out of scope or deferred with an owner.

## Step 3 — write the report

File: `outputs/<project>/YYYY-MM-DD-drift-report.md` (vault; never in the code repo). Header block:
`Produced by: <tool token>` · `Reviewer: <vault owner>` · repo path + commit checked · documents
checked. Then, per document:

```markdown
## <document name> (<path>)

- **<kind>** — <one line>. Doc: `<path>:<line>` says "<short quote>". Code: `<path>:<line>` <what it does>.
  Which side looks wrong: doc / code / can't tell — <one reason>.
<or>
No drift detected.

Not checkable: <claims with nothing to look for, one line each>
```

End with one table: kind → count, and the commit the check ran against. Report only
differences — never a list of what matches.

## Step 4 — hand back, change nothing

Tell the user, in a few lines: how many documents, how many differences by kind, the report path.
Then stop. **Do not edit the document, the code, or the status file** — each difference
is the owner's call. "Fix it" is a new instruction, handled the way that project normally works.

One line in `log.md` for the report.

## Hard stops

- Read-only: no edits to any repo, no git commands that change anything, no installs.
- Never search other drives or folders for a repo; never clone or copy one.
- No secrets in the report: quote a setting's name, never its value if it is a secret.
- A document or repo that cannot be read → report `not checked — <reason>`, never "no drift".

## Source

Idea from the `egm-drift-report` skill in `github.com/google/elephant-goldfish-model` (Apache-2.0):
its drift kinds and its "report only differences" rule. Rebuilt independently; no files copied.
