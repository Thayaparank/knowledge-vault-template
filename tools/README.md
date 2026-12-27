# Automations

Six small scripts. Each needs Python 3 and nothing else (crash save also needs git). None uses the
network, and none sends or records what you type. Turn them on or off with `/setup-vault`.

## Hooks — run by themselves while Claude Code works

| Name | When | What it does |
|---|---|---|
| **auto-prompting** | before each message is read | Adds short reminders to your message, such as "do only what was asked". The words are in [hooks/auto-prompt.md](hooks/auto-prompt.md); change them there. Costs a few extra words per message. |
| **crash save** | after edits, at the end of each reply | Keeps a local snapshot of unsaved work, so a crash loses little. Never touches your branch, staging, or files, and never pushes. |
| **privacy reminder** | when a session starts | Says when you have not checked an AI tool's data-sharing setting for 90 days. Dates are in [vault-profile.md](../vault-profile.md). |

## Tools — run on request

| Name | Say, or run | What it does |
|---|---|---|
| **vault check** | "check my vault" · `python tools/vault_check.py` | Finds possible passwords, broken links, pages missing from the index, and broken rules. Reports only. |
| **next steps** | "what is next?" · `python tools/next_steps.py` | Shows the next step of every project in one list. |
| **tag index** | `python tools/tag_index.py` | Rebuilds the Tags section of `wiki/index.md` from the pages' own tags. |

On macOS and Linux the command is usually `python3`.

## Turning a hook on

`/setup-vault` does this for you. By hand: merge the entries you want into the vault's
`.claude/settings.json`, keep what is there, and put the command that works on your machine in place of
`<python>` (`<python> --version` must print a version). To turn one off, delete its entry.

```json
{
  "hooks": {
    "UserPromptSubmit": [
      { "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/auto_prompt.py"], "timeout": 10 } ] }
    ],
    "PostToolUse": [
      { "matcher": "Edit|Write|NotebookEdit", "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/crash_save.py"], "timeout": 30 } ] }
    ],
    "Stop": [
      { "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/crash_save.py"], "timeout": 30 } ] }
    ],
    "PreCompact": [
      { "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/crash_save.py"], "timeout": 30 } ] }
    ],
    "SessionStart": [
      { "matcher": "startup", "hooks": [ { "type": "command", "command": "<python>", "args": ["${CLAUDE_PROJECT_DIR}/tools/hooks/privacy_reminder.py"], "timeout": 10 } ] }
    ]
  }
}
```

These work when Claude Code is opened in the vault folder. To have auto-prompting or crash save in
every folder, put the same entries in `~/.claude/settings.json` with the script's full path. Think
first about a team's or client's repo: crash save writes snapshots into that repo's own `.git` folder
on your machine.

## Getting work back after a crash

In the repo's folder:

```
python <vault>/tools/hooks/crash_save.py list
python <vault>/tools/hooks/crash_save.py restore <new empty folder> 0
```

`0` is the newest. Then copy back what you need. Snapshots stay on this computer, so they are not a
backup: commit and push your work as usual.

## After changing a script

Run `python tools/test_tools.py`. Every line must say PASS.

## Credits

Written for this template. The crash save idea came from [garrytan/gstack](https://github.com/garrytan/gstack)
(MIT); no files were copied.
