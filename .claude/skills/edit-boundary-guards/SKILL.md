---
name: edit-boundary-guards
description: >-
  Turns the freeze / careful / guard safety boundaries on and off. Use when the user says "freeze",
  "lock edits to this folder", "restrict edits", "only edit X", "unfreeze", "unlock edits", "be
  careful", "careful mode", or "guard mode" -- and suggest it before a risky debugging session,
  production work, or a destructive database or git operation. Freeze blocks file edits outside
  chosen folders; careful makes destructive commands (rm -rf, reset --hard, DROP, DELETE without
  WHERE) ask first; guard turns on both. Per session, so a parallel session is not affected.
---

# Edit boundary guards — freeze · careful · guard

One hook script, [scripts/guard.py](scripts/guard.py), checks edits and shell commands before they
run. This skill is the switch. It needs Python 3 and nothing else.

## First: is the hook installed?

The boundaries do nothing until the hook is registered. Look for `guard.py` under `PreToolUse` in the
vault's `.claude/settings.local.json` or `.claude/settings.json`, or in `~/.claude/settings.json`. If it
is in none of them, say so, and offer to register it (see **Install**). **Never tell the user a boundary is on without this check.**

## Commands

Use the Python command that works on this machine (`python` or `python3`):

```bash
python "${CLAUDE_SKILL_DIR}/scripts/guard.py" freeze --session "${CLAUDE_SESSION_ID}" "<folder>" ["<folder>" ...]
```

| The user wants | Action word |
|---|---|
| Edits only in some folders | `freeze` + one or more existing folders; ask which if not named |
| Remove that boundary | `unfreeze` |
| Destructive commands ask first | `careful` |
| Turn that off | `uncareful` |
| Both (guard mode) | `freeze`, then `careful` |
| What is on now? | `status` |
| Another branch that is never force-pushed | `protect <branch>` (no `--session`; `main`, `master`, `develop` are built in) |

Report the script's own output: what is allowed now, and how to clear it. Only the user decides to
widen or clear a boundary; never clear one to get past a block.

**When it helps.** Freeze: debugging, where the expensive mistake is "fixing" three unrelated files
on the way past. Careful: production, database, or history-rewriting work, or a tired session. It is
off by default because a guard that prompts on ordinary commands trains people to click through.

## Always on once installed

Denied in every session, with no switch: a recursive delete of a drive root or home folder, and a
force-push that names a protected branch. If one is really wanted, the user runs it in their own
terminal.

## Install

Show the user this entry and add it only on their yes. Merge it into the existing file; keep what is
there. Check first that `<python>` really runs: `<python> --version` must print a version.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write|NotebookEdit|Bash|PowerShell",
        "hooks": [
          {
            "type": "command",
            "command": "<python>",
            "args": ["${CLAUDE_PROJECT_DIR}/.claude/skills/edit-boundary-guards/scripts/guard.py", "hook"],
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

- **This vault only:** put it in the vault's `.claude/settings.local.json`. That file is for this computer
  only, because the Python command can differ; on a second computer install it again.
- **Every folder:** copy this skill's folder to `~/.claude/skills/`, and put the entry in
  `~/.claude/settings.json` with the script's full path in place of `${CLAUDE_PROJECT_DIR}/...`.

Then prove it: freeze an empty test folder, try to edit a file outside it, and see the edit blocked.
Unfreeze. To remove the guards, delete the entry.

## Honest limits — state these when asked

- **Not a sandbox.** Freeze covers the edit tools. A shell command can still write outside the
  boundary.
- **It reads the command text.** A script file, `bash -c "..."`, or a variable resolved at run time
  passes unseen. So does a force-push that names no branch, unless careful mode is on.
- **If the hook can't start** (Python moved, file missing), Claude Code shows an error and the call
  goes ahead.
- Works in Claude Code. Other AI tools need their own hook setup.
- It keeps which boundary is on in `~/.claude/guard-state/`, outside the vault.

## Source

Idea from the freeze, careful and guard commands in `github.com/garrytan/gstack` (MIT). Written
independently; no files copied.
