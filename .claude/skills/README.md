# Skills

One folder per skill, each with a `SKILL.md`. Claude Code loads them when this vault is open; the list
and what to say are in the [main README](../../README.md#skills-included).

- **Turn one off:** run `/setup-vault`, or add `"skillOverrides": { "<name>": "off" }` to
  `.claude/settings.json`.
- **Use one in every folder:** copy its folder to `~/.claude/skills/`.
- **Add your own:** make `<name>/SKILL.md` with a `name` and a `description` that says when to use it
  and when not to. Run `writing-for-agents` on it before you rely on it.
- **Add someone else's:** check it first (AGENTS.md rule 20).
- **Other AI tools:** the files are plain markdown. Ask the tool to read the `SKILL.md` and follow it.

## Needs

| Skill | Needs |
|---|---|
| `edit-boundary-guards` | Python 3, and its hook turned on in the setup |
| `video-content-capture` | Python 3, `yt-dlp`, Node.js, `opencv-python` |
| all others | nothing |

## Credits

These skills are independent rewrites. No files were copied. The ideas came from:

| Skill | Idea from | Upstream licence |
|---|---|---|
| `grill-me`, `grill-with-docs`, `wait-what`, `writing-for-agents` | [mattpocock/skills](https://github.com/mattpocock/skills) | see upstream |
| `edit-boundary-guards`, `plan-review-panel` | [garrytan/gstack](https://github.com/garrytan/gstack) | MIT |
| `spec-drift-report`, `plan-review-panel` | [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) | Apache-2.0 |
