# Lens dispatch — how each lens runs as a fresh subagent

Read by the main session at Step 3. The lens files themselves are unchanged; this file says
**what each subagent gets and what it must not get.**

## One subagent per lens

- Tool: the client's subagent tool (Claude Code: `Agent`), a **new** agent per lens — never a
  fork of this conversation, never a resumed agent.
- Model: the cheapest tier that reads a plan well. The strongest model only when the plan is
  itself a money-path or other high-risk design.
- Tools for the lens: read-only — `Read`, `Grep`, `Glob`. No write, no shell, no network. It
  reads files; it never edits the plan, the repo, or the vault.
- Run the applicable lenses **in parallel** in one message. Wait for all before synthesis.
- Expected time per lens: 2–4 minutes. One that goes well past that is inspected, not waited
  on; a failed or empty return is retried once, then recorded `not run`.

## What the prompt contains — exactly this, nothing from the chat

1. **The plan path** (absolute). The subagent reads the file; the main session does not paste
   the plan into the prompt, so the agent reads the artefact itself.
2. **The lens file path** (absolute, `references/lens-<name>.md`). "Read this file in full
   first; it is your whole brief."
3. **The reading list** — the files the plan itself links or names, resolved inside the repo or
   the vault; the project's `wiki/projects/<project>-decisions.md` if it exists; the repo's
   `AGENTS.md`/`CLAUDE.md`; a code-graph index if the repo has one (query it before grepping).
   Nothing else. Links that resolve outside the repo or vault, and URLs, are left out and
   named in the synthesis.
4. **The finding format** from SKILL.md Step 3, the **8-finding cap**, and: findings only —
   no praise, no summary of what is fine, no narration of tool use.
5. **For the Requirement lens only:** the paraphrase instruction — two headings, *What this plan
   proposes* and *How the existing system works, per the plan*, 2–5 sentences each, before any
   finding.
   **For the Requirement and Architecture lenses:** "Read `<project>-decisions.md` before
   judging; a decision recorded there is settled — cite it, do not re-open it."
6. **The stop line:** "You have no history of how this plan was made. Judge only what the plan
   and the listed files say. If a required file cannot be read, report `incomplete — <file>`
   instead of findings."

## What the prompt must NOT contain

- Anything the user or the main session said in chat: the reason a choice was made, which
  options were already rejected, what the owner prefers, what Step 1 and Step 2 found.
- The other lenses' findings.
- The main session's own opinion of the plan.
- Secrets — the plan should carry none; if the reading list would include a file with
  one, leave it out and say so.

If the main session finds itself wanting to "give the lens some background", that background is
what belongs **in the plan**. Put it there and re-run; do not put it in the prompt.

## Prompt template

```
Read {lens_file} in full first; it is your whole brief for this review.

Review the plan at {plan_path}.
Reading list (read what you need from these, nothing else):
{reading_list, one path per line}

{paraphrase_block — Requirement lens only}

You have no history of how this plan was made. Judge only what the plan and the listed files
say. Report at most 8 findings, most severe first, each in exactly this shape:

[{LENS}] <one-line claim>
  Why it matters: <concrete consequence — an input, a state, a user who hits it>
  Recommendation: <opinionated; name the option you'd pick>
  Owner's call? yes/no

Findings only: no praise, no summary of what is fine, no narration of your tool use.
If a required file cannot be read, report `incomplete — <file>` instead of findings.
```

## Cost line

Before dispatch, print one line: `Panel: <k> lenses × <plan size in KB> KB plan, fresh
context.` Each lens re-reads the plan, so the cost is roughly `k` × plan tokens plus `k` lens
prompts. For a plan under ~5 pages this is minor; for a 30-page plan it is a real review's cost
and the user should see the number before it is spent.

## Source

Fresh-context reviewer idea from Google's Elephant-Goldfish Model
(`github.com/google/elephant-goldfish-model`, Apache-2.0). Independent rewrite, no files copied.
