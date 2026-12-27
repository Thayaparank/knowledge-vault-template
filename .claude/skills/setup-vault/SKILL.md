---
name: setup-vault
description: >-
  Sets up this knowledge vault for its owner, or changes the setup later. Asks ten short questions,
  saves the answers in vault-profile.md, shows the plan, then creates the folders, project files,
  approval level, security level, skill choices and automations. Use when the user says "set up my vault", "setup",
  "customise my vault", "change my setup", "add a field", "change the approval level", "make it more secure", "turn a skill or
  an automation on or off", "turn on auto-prompting", "change my stop limits", or opens the vault while vault-profile.md says "not set up". Not for adding notes
  (AGENTS.md section 4) or for starting one more project in a vault that is already set up
  (AGENTS.md section 6).
---

# Set up this vault

The form is [vault-profile.md](../../../vault-profile.md) in the vault root. This skill fills it,
then makes the vault match it. Running it again changes only what the new answers change.

## Rules for the whole run

- **Nothing is changed before the plan is approved** (step 3), except saving the answers.
- **Never delete or overwrite the owner's content.** Rename a folder only while it holds nothing but
  `.gitkeep` or the template's own `README.md`. A folder with notes in it stays, and the new one is
  added beside it.
- **Work inside this vault only.** Each file outside it (the user's `~/.claude/`, a project repo) is
  shown first and needs its own yes.
- No commit and no push unless the user asks.
- Plain words. The owner may not be a developer.

## Step 1 — Read what is there

1. Read `vault-profile.md`. Is this a first setup or a change? Which answers are already filled?
2. List the folders under `raw/` and `wiki/`, and note which ones hold real notes.
3. Check it is the owner's copy: if `git remote -v` points at the public template itself and not
   their own repository, say so. Their notes must not go there. Suggest "Use this template" on GitHub
   with the visibility set to **Private**, or no remote at all.

If the user asked for one specific change ("turn off the video skill"), skip to step 3 with only that.

## Step 2 — Ask

Ask only what is still empty, in two rounds. Use the tool's question form if it has one (Claude Code:
`AskUserQuestion`, four questions at a time, so round 2 takes two forms), otherwise a short numbered
list. Always give the default, and accept "you choose".

**Round 1 — you and your work:** name (1) · field (2) · projects (3) · AI tools (4).

**Round 2 — how it should behave**, using round 1's answers:

- **Folders (5):** propose names from the README table "Adapt the categories to your field". For a
  field not in the table, propose three or four for `raw/` and for `wiki/` that fit their work. Always
  keep `raw/projects/`, `wiki/projects/` and `wiki/decisions/`: the rules depend on them.
- **Approval level (6)** and **security level (7):** explain each choice in one line, from the profile.
  Offer *standard*; *high* when they work with client or company data.
- **Skills (8):** list the skills with one line each. Recommend turning off `spec-drift-report` and
  `grill-with-docs` for someone who does not work with code.
- **Automations (9):** explain each in one line, from the profile. Say plainly that auto-prompting adds
  words to every message, so it uses more of their allowance. Check `python --version` (or `python3`)
  first: without Python, none of them can run, so say so and leave them off.
- **Stop limits (10):** say what happens at a limit (AGENTS.md rule 22): nothing new, save everything,
  tell the owner, never turn the computer off unasked. Offer 90% usage and 15% battery. Write the
  numbers in the profile's *Stop limits* list too; that list is what the stop watch reads.

**Developers get one more question:** their team's policy on disclosing AI help in commits. It goes
into `engineering-rules.md` §4.

Write every answer into the profile's Answer column. Never ask for a password, key or account number;
if one is given, don't write it down, and say where it belongs (AGENTS.md rule 11).

## Step 3 — Show the plan, wait for a yes

One short table: folder names before and after, project files to create, approval level, settings to
add, skills to turn off, automations to turn on, and anything outside the vault. Then ask once: "Set
it up like this?"

## Step 4 — Set it up

Do only the parts the plan names, in this order. The settings come after the folders, because the `raw/`
block also stops this setup from editing there.

1. **Folders.** Rename or create under `raw/` and `wiki/`; keep a `.gitkeep` in each empty one. Then
   update every place that names them: the folder table in `AGENTS.md` §2, the category list and
   template names in `AGENTS.md` §4 (steps 2 and 3), the headings in `wiki/index.md`, and the folder
   tree in `README.md`. Search for the old name afterwards; nothing should still point to it.
2. **Projects.** For each: the four files in `wiki/projects/` from the project templates, filled with
   what the user said and nothing invented; unknown stays `not known yet`. Put whose project it is and
   its code folder in the hub. Write a real first `NEXT ← RESUME HERE`. Add a line to `wiki/index.md`.
3. **Not a developer?** Leave `engineering-rules.md` in place and write `Engineering rules: off` under
   "Set up so far" in the profile. For a developer write `on`: it turns on `engineering-rules.md` and
   `sdlc-workflow.md` together. For a software project that belongs to a team or client, ask whether it has
   its own process, and write the answer in the project's hub.
4. **Settings (Claude Code).** Two files, each merged with what is there. Include only the parts chosen.
   `.claude/settings.json` holds what is true on every computer; `.claude/settings.local.json` holds what
   needs this computer's Python command, and git leaves it out:
   - **Security level** (`settings.json`): the entries of `basic.json` in [tools/security/](../../../tools/security/), and for
     a higher level also `standard.json`, then `high.json`. Join their lists; keep every entry that is
     already there. For *high* also turn on the guards (`settings.local.json`): **Install** in
     [edit-boundary-guards](../edit-boundary-guards/SKILL.md).
   - **Skills turned off** (`settings.json`): `"skillOverrides": { "<skill turned off>": "off" }`.
   - **Hook automations and the status line** (`settings.local.json`): see below.

   Claude Code protects these files, so it asks the user to allow the write. Tell them beforehand what
   the prompt is for. If a write is refused, don't try another way: save the finished JSON under the same
   file name in `outputs/vault-setup/`, tell the user to copy it into `.claude/` themselves, and write
   "pending" beside the security level and the automations in the profile. Never report a block or an
   automation as on before the check in step 5.

   To turn a skill back on, remove its line. For the hook automations (auto-prompting, crash save, stop
   watch, privacy reminder, monthly reminder), add the matching entries from
   [tools/README.md](../../../tools/README.md) → *Turning a hook on*, with the Python command that worked.
   Crash save needs all three of its entries, and a git repo. The stop watch needs both of its entries,
   plus the status line from *The stop watch needs one more setting*; if the user already has a status
   line, ask before replacing it. Turning one off means deleting its entries. The other automations need
   no setting: the profile line is what turns them on.

   If the user works with a different AI tool, say that these settings don't apply there, and name the
   rules that then rest on the written text only.

   **Connected services (MCP):** connect none during the setup. If the user asks for one, finish the setup
   first, then follow [security-layers.md](../../../security-layers.md) → *Connecting a service* with them.
5. **Privacy lines.** In the profile, one `- <tool>: last checked never` line for each AI tool in
   answer 4. Never write a date the user has not confirmed.
6. **Code folders (each one its own yes).** The vault's rules load only when the vault folder is open.
   For a project with code elsewhere, offer the two connections in README → *Connect your project
   repos*. To use the skills there too, offer to copy the chosen skill folders to `~/.claude/skills/`;
   if one with the same name exists there, ask, never overwrite.
7. **Profile and log.** Set the status to `set up`, the date, and fill "Set up so far". Add one line to
   `log.md`.

## Step 5 — Check, then hand over

Open the files; don't answer from memory:

- [ ] every folder in `AGENTS.md` §2 exists, and no file still names an old folder
- [ ] each project has its four files, with no `<angle-bracket>` left except in unused optional parts
- [ ] both settings files are valid JSON
- [ ] security level: ask the user to do the tests in [security-layers.md](../../../security-layers.md) →
      *Check that it works* in a new session. Until then report the level as not checked
- [ ] guards: the freeze test in that skill's **Install** part passed
- [ ] automations: `python tools/test_tools.py` ends in ALL PASS, and `python tools/vault_check.py` is
      clean or every finding is explained
- [ ] each hook automation is in the settings file. They start in the next session, so ask the user to
      open one and say what they see
- [ ] stop watch: `python tools/hooks/stop_watch.py check` shows the limits from the profile. The usage
      numbers appear only after an answer in a new session, so report them as not checked yet
- [ ] `git status` shows only files the plan named

Report what passed, what did not, and what was not checked. Then show three things to try first:

1. Drop a file into `raw/documents/` (or its new name) and say "ingest this".
2. "Resume `<project>`".
3. "Grill me on `<an idea>`", or "review this plan".

Finish with: to change anything, run `/setup-vault` again.
