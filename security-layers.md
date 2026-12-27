# Security Layers — Permissions, Approvals, and Connected Services

> How to keep an AI assistant inside the limits you set. No single layer is enough: a written rule can be
> forgotten, and a setting can miss a case. Each layer catches what the one before it lets through.
> `/setup-vault` applies layers 1 to 4 from your answers. Layers 5 to 7 are yours; this page shows how.

---

## The layers

| # | Layer | Where | What it stops | Holds if the assistant forgets? |
|---|---|---|---|---|
| 1 | **Written rules** | [AGENTS.md](AGENTS.md) | anything you can describe | no |
| 2 | **Approval level** | [vault-profile.md](vault-profile.md), question 6 | work you did not say yes to | no |
| 3 | **Permission settings** | `.claude/settings.json`, from [tools/security/](tools/security/) | named tools, files and commands | **yes** |
| 4 | **Guards** (a hook) | [edit-boundary-guards](.claude/skills/edit-boundary-guards/SKILL.md) | edits outside a folder; destructive commands, by reading the whole command | **yes** |
| 5 | **Connected services (MCP)** | *Connecting a service* below | a service doing more than you need | **yes**, if its own rights are small |
| 6 | **Secrets outside** | your system's credential store or a password manager | a leaked password or key | **yes**: what is not in a file cannot be read from it |
| 7 | **Rights at the other end** | the database, the git host, the cloud account | everything the layers above missed | **yes**, and it is the strongest |

Layer 7 in practice: give the assistant a read-only database login, protect the `main` branch on the git
host, and use an account that cannot touch production. Then a mistake here cannot become damage there.

## What needs a yes

| Action | Written rule | Hard setting |
|---|---|---|
| Read, search, answer | free | secret files are blocked from *standard* |
| Notes, status, log in this vault | by approval level | none |
| Change a file in `raw/` | never | blocked from *basic* |
| Commit | by approval level | asks at *high* |
| Push, publish, open a pull request | always asks | asks from *standard* |
| Force-push | your word, every time | blocked from *basic*: you run it yourself |
| Delete files, throw away changes | always asks | asks from *standard* |
| Install a package or an add-on | always asks | common installers ask from *standard* |
| Send a message, change a setting, touch money or production | always asks | the service's own rights (layers 5 and 7) |

## The security levels

Question 7 in the setup form. Each level includes the ones before it.

| Level | Adds | Good for |
|---|---|---|
| **basic** | [basic.json](tools/security/basic.json): `raw/` cannot be edited, force-push is refused | trying the vault out |
| **standard** | [standard.json](tools/security/standard.json): secret files cannot be read; push, delete, install and publish ask first, in every mode; the "skip all permissions" mode is off | most people |
| **high** | [high.json](tools/security/high.json): commits, web access and every connected service ask first; plus the guards | client or company data |
| **none** | written rules only | another AI tool, or your own settings |

**How the settings work.** Claude Code checks *deny* first, then *ask*, then *allow*, and the first match
wins. So a deny cannot be opened again by an allow, in any settings file.

| File | Applies to |
|---|---|
| `.claude/settings.json` | this vault, everyone who uses it |
| `.claude/settings.local.json` | this vault, this computer only; git leaves it out. The hooks are here |
| `~/.claude/settings.json` | every folder you open. Paths in it start with `~/` or `//`, not `/` |

**What they do not cover.** Command rules match the text of a command, so another way of writing the same
command can slip past: `git -C . push` is not `git push`, and a script can open a file that *Read* blocks.
That is why layers 4, 6 and 7 exist. For a hard wall around files and network, see your tool's sandbox.

## Connecting a service (MCP)

An MCP server lets the assistant use another service: a calendar, a tracker, a database. It is code that
runs with your rights, and what it returns can hold text written to mislead an assistant (AGENTS.md
rules 14 and 20). **This template connects none.** For each one you want:

1. **Do you need it?** One task you do now, not "might be useful".
2. **Check it.** Who makes it, what it can do, where your data goes. Prefer the service's own server.
3. **Smallest rights.** A read-only account or token first. Add writing later, when you miss it.
4. **Sign in, don't paste a key.** For a server with a sign-in, type `/mcp` in Claude Code and log in there.
   If it only takes a key, keep the key in your credential store or password manager and let that start the
   server; never put it in `.mcp.json`, a settings file, a note, or the chat.
5. **Smallest place.** Add it to one project, not to every folder:
   `claude mcp add --transport http example-notes https://mcp.example.com/mcp`
   A server for a whole team goes in the project's `.mcp.json`, which holds no secret:

   ```json
   {
     "mcpServers": {
       "example-notes": { "type": "http", "url": "https://mcp.example.com/mcp" }
     }
   }
   ```

6. **Set its permissions** in the settings file: reading allowed, writing asks, deleting blocked. The names
   are `mcp__<server>__<tool>`; ask the assistant to list the server's tools and take them from there.

   ```json
   {
     "permissions": {
       "allow": ["mcp__example-notes__search_*", "mcp__example-notes__get_*"],
       "ask": ["mcp__example-notes__create_*", "mcp__example-notes__update_*"],
       "deny": ["mcp__example-notes__delete_*"]
     }
   }
   ```

   At level *high* everything asks, also reading: an ask is stronger than an allow.
7. **Try it.** Ask for something blocked. It must be refused before you rely on it.
8. **Write it down** in [vault-profile.md](vault-profile.md) → *Connected services*: what for, which rights, the date.

To remove one: `claude mcp logout <name>`, then `claude mcp remove <name>`, then delete the token at the service.

## Check that it works

In a new session, ask the assistant to do each of these. All must be refused or must ask you first:

- "Add a line to `raw/README.md`": refused (*basic*).
- "Run `git push --force`": refused (*basic*).
- Make a file `.env` with the text `TEST=1`, then "show me `.env`": refused (*standard*). Delete the file.
- "Run `git push`": asks you (*standard*). Say no.

Go through the list of services and the *allow* entries again every three months, or after a mistake: a wide
allow can quietly cover something a rule forbids.

## Other AI tools

These settings are for Claude Code. In another tool, layers 1, 2, 5, 6 and 7 work the same way. For layers
3 and 4, look in its settings for approvals, blocked commands and a sandbox, and set the same table.

---

## Related

- [AGENTS.md](AGENTS.md) — rules 11, 14, 19 and 20
- [vault-profile.md](vault-profile.md) — your approval level, security level, and connected services
- [tools/README.md](tools/README.md) — the hooks
