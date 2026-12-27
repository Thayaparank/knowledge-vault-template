# Automations

Small scripts. Each needs Python 3 and nothing else (crash save also needs git). None uses the
network, and none sends or records what you type. Turn them on or off with `/setup-vault`.

## Hooks — run by themselves while Claude Code works

| Name | When | What it does |
|---|---|---|
| **auto-prompting** | before each message is read | Adds short reminders to your message, such as "do only what was asked". The words are in [hooks/auto-prompt.md](hooks/auto-prompt.md); change them there. Costs a few extra words per message. |
| **crash save** | after edits, at the end of each reply | Keeps a local snapshot of unsaved work, so a crash loses little. Never touches your branch, staging, or files, and never pushes. |
| **stop watch** | before each message, after each tool | Tells the assistant when AI usage, battery or the length of the conversation reaches your limit, so it saves and stops in time. The limits are in [vault-profile.md](../vault-profile.md), what it then does is AGENTS.md rule 22. |
| **privacy reminder** | when a session starts | Says when you have not checked an AI tool's data-sharing setting for 90 days. Dates are in [vault-profile.md](../vault-profile.md). |
| **monthly reminder** | when a session starts | Says when `log.md` has no `monthly check` line for this month, so the two checks below get run. |

## Tools — run on request

| Name | Say, or run | What it does |
|---|---|---|
| **vault check** | "check my vault" · `python tools/vault_check.py` | Finds possible passwords, broken links, pages missing from the index, and broken rules. Reports only. |
| **learning check** | "what can we learn?" · `python tools/learn_check.py` | Shows kinds of mistake that came back, work that repeats, and saved pages that their own `queries:` phrases can't find. Reports only. |
| **next steps** | "what is next?" · `python tools/next_steps.py` | Shows the next step of every project in one list. |
| **tag index** | `python tools/tag_index.py` | Rebuilds the Tags section of `wiki/index.md` from the pages' own tags. |

On macOS and Linux the command is usually `python3`.

## Turning a hook on

`/setup-vault` does this for you. By hand: merge the entries you want into the vault's
`.claude/settings.local.json`, keep what is there, and put the command that works on your machine in place
of `<python>` (`<python> --version` must print a version). To turn one off, delete its entry.

That file is for one computer and git leaves it out, because the Python command can differ. **On a second
computer run `/setup-vault` again**, or the hooks are off there.

```json
{
  "hooks": {
    "UserPromptSubmit": [
      { "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/auto_prompt.py"], "timeout": 10 } ] },
      { "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/stop_watch.py"], "timeout": 10 } ] }
    ],
    "PostToolUse": [
      { "matcher": "Edit|Write|NotebookEdit", "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/crash_save.py"], "timeout": 30 } ] },
      { "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/stop_watch.py"], "timeout": 10 } ] }
    ],
    "Stop": [
      { "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/crash_save.py"], "timeout": 30 } ] }
    ],
    "PreCompact": [
      { "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/crash_save.py"], "timeout": 30 } ] }
    ],
    "SessionStart": [
      { "matcher": "startup", "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/privacy_reminder.py"], "timeout": 10 } ] },
      { "matcher": "startup", "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/monthly_reminder.py"], "timeout": 10 } ] }
    ]
  }
}
```

These work when Claude Code is opened in the vault folder. To have auto-prompting or crash save in
every folder, put the same entries in `~/.claude/settings.json` with the script's full path. Think
first about a team's or client's repo: crash save writes snapshots into that repo's own `.git` folder
on your machine.

## The stop watch needs one more setting

Claude Code gives the usage numbers only to its status line. Put this in the same
`.claude/settings.local.json`, with the full path of your vault and forward slashes on Windows too:

```json
{
  "statusLine": {
    "type": "command",
    "command": "<python> \"<full path of the vault>/tools/hooks/stop_watch.py\" statusline"
  }
}
```

The line then shows something like `5-hour usage 42% | weekly usage 18% | conversation 30% full`.

- **You already have a status line?** This one would replace it in the vault. Keep yours and leave this
  out; the battery is still watched.
- **No numbers?** Claude Code gives them only on a paid Claude plan, after the first answer, in a folder
  you have trusted. A program that shows no status line gives none either. Then tell the assistant yourself
  when a limit is near; it follows the same steps.
- **See the readings:** `python tools/hooks/stop_watch.py check`

It keeps percentages, reset times and conversation ids in `tools/hooks/.state/`, which git leaves out. It never stops the
work by force and never turns the computer off: it tells the assistant, and the assistant follows the rule.

## Permission settings

`tools/security/` holds the ready settings of the three security levels. What they do and how to use them:
[security-layers.md](../security-layers.md).

## Getting work back after a crash

In the repo's folder:

```
python <vault>/tools/hooks/crash_save.py list
python <vault>/tools/hooks/crash_save.py restore <new empty folder> 0
```

`0` is the newest. Then copy back what you need. If crash save can't take a snapshot, it says so once. It
keeps the time of the last one in `.git/crash-save.stamp`. Snapshots stay on this computer, so they are not a
backup: commit and push your work as usual.

## After changing a script

Run `python tools/test_tools.py`. Every line must say PASS.

## Credits

Written for this template. The crash save idea came from [garrytan/gstack](https://github.com/garrytan/gstack)
(MIT); no files were copied.
