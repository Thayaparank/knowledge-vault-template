#!/usr/bin/env python3
"""Edit and command guards for Claude Code (standard library only, no network).

As a PreToolUse hook (reads the tool call as JSON on stdin):
    guard.py hook

As a switch, run by the edit-boundary-guards skill:
    guard.py freeze   --session ID PATH [PATH ...]   only these folders may be edited
    guard.py unfreeze --session ID
    guard.py careful  --session ID                   destructive commands ask first
    guard.py uncareful --session ID
    guard.py status   --session ID
    guard.py protect  BRANCH [BRANCH ...]            add branches that are never force-pushed

Three layers:
  always on   deny: recursive delete of a drive root or home folder; force-push to a protected branch
  freeze      deny: Edit/Write/NotebookEdit outside the chosen folders (this session only)
  careful     ask:  destructive shell, git and SQL commands (this session only)

It is not a sandbox. It reads the command text it is given, so a script file, `bash -c "..."`, or a
variable resolved at run time passes unseen. It catches the tired mistake, not an attacker.

Failure behaviour: with no freeze set, an unreadable call is left to the normal permission flow. With
a freeze set, anything that cannot be checked is denied.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

STATE_DIR = Path(os.environ.get("VAULT_GUARD_STATE") or Path.home() / ".claude" / "guard-state")
DEFAULT_PROTECTED = ["main", "master", "develop"]
EDIT_TOOLS = {"Edit", "Write", "NotebookEdit", "MultiEdit"}
SHELL_TOOLS = {"Bash", "PowerShell"}


# ---------------------------------------------------------------- state
def state_file(kind, session):
    return STATE_DIR / ("%s-%s.json" % (kind, re.sub(r"[^A-Za-z0-9_-]", "_", session)))


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def protected_branches():
    try:
        extra = json.loads((STATE_DIR / "protected.json").read_text(encoding="utf-8"))
        return DEFAULT_PROTECTED + [b for b in extra if b not in DEFAULT_PROTECTED]
    except (OSError, ValueError, TypeError):
        return list(DEFAULT_PROTECTED)


# ---------------------------------------------------------------- paths
def norm(path, base=None):
    """Absolute path with links resolved, in the platform's own letter case."""
    path = os.path.expanduser(str(path))
    if base and not os.path.isabs(path):
        path = os.path.join(base, path)
    return os.path.normcase(os.path.realpath(path))


def inside(target, roots):
    for root in roots:
        try:
            if os.path.commonpath([target, root]) == root:
                return True
        except ValueError:  # different drives
            continue
    return False


# ---------------------------------------------------------------- command reading
def simple_commands(command):
    """Split like a shell does: a space, `;`, `|`, `&` or new line inside quotes does not split anything."""
    words, word, started, quote, skip = [], "", False, None, False
    for here, following in zip(command + "\n", command[1:] + "\n\n"):
        if skip:
            word, skip = word + here, False
        elif here == "\\" and (following in "\"'" or (quote is None and following in " ;|&\n")):
            skip = started = True  # an escaped quote or space; any other backslash is part of a Windows path
        elif quote:
            if here == quote:
                quote = None
            else:
                word += here
        elif here in "\"'":
            quote, started = here, True
        elif here.isspace() or here in ";|&":
            if word or started:
                words.append(word)
            word, started = "", False
            if here in ";|&\n" and words:
                yield words
                words = []
        else:
            word += here
    if quote:  # a quote that never closes: read it again without quotes, so nothing after it is missed
        for part in re.split(r"[;|&\n]+", command):
            if part.split():
                yield [w.strip("\"'") for w in part.split()]


def segments(command):
    """The simple commands in a command line, each a list of bare words, without brackets, sudo and VAR=x."""
    for words in simple_commands(command):
        words = [words[0].lstrip("({")] + words[1:]
        last = words[-1]
        for opening, closing in ("()", "{}"):
            while last.endswith(closing) and last.count(closing) > last.count(opening):
                last = last[:-1]
        words = [w for w in words[:-1] + [last] if w] if len(words) > 1 else [w for w in [last.lstrip("({")] if w]
        while words and (words[0] in ("sudo", "command", "env", "nohup") or re.match(r"^\w+=", words[0])):
            words = words[1:]
        if words:
            yield words


def delete_flags(words):
    """(recursive, force, targets) for rm / Remove-Item style commands."""
    recursive = force = False
    targets = []
    for w in words[1:]:
        low = w.lower()
        if low.startswith("--"):
            recursive |= low == "--recursive"
            force |= low == "--force"
        elif re.match(r"^-[a-z]+$", low):
            if words[0].lower() == "rm" and len(low) <= 5 and not low.startswith(("-rec", "-for")):
                recursive |= "r" in low
                force |= "f" in low
            else:  # PowerShell parameters may be shortened: -Rec, -Fo
                recursive |= "-recurse".startswith(low)
                force |= len(low) > 2 and "-force".startswith(low)
        else:
            targets.append(w)
    return recursive, force, targets


def is_root_or_home(target):
    t = target.replace("\\", "/")
    t = re.sub(r"/\*?$", "", t) if t not in ("/", "/*") else "/"
    if t in ("/", "~", "$HOME", "${HOME}", "$env:USERPROFILE", "%USERPROFILE%"):
        return True
    if re.match(r"^([A-Za-z]:|/[A-Za-z])$", t):  # C:  or Git Bash's /c
        return True
    return bool(re.match(r"^([A-Za-z]:|/[A-Za-z])?/(Users|home)/[^/]+$", t, re.I)) or t == "/root"


def git_push(words):
    """(is_push, forced, branches named) for a git command."""
    if words[0].lower() not in ("git", "git.exe"):
        return False, False, []
    at = 1
    while at < len(words) and words[at].startswith("-"):  # git's own options; these take a value: -C folder
        at += 2 if words[at] in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") else 1
    if at >= len(words) or words[at] != "push":
        return False, False, []
    args = words[at + 1:]
    forced = any(a.startswith("--force") or re.match(r"^-[a-z]*f[a-z]*$", a) for a in args)
    refs = [a for a in args if not a.startswith("-")][1:]  # the first bare word is the remote
    forced = forced or any(r.startswith("+") for r in refs)
    names = [re.sub(r"^refs/heads/", "", r.lstrip("+").split(":")[-1]) for r in refs]
    return True, forced, names


ASK_GIT = [
    (r"\bgit\b.*\breset\s+--hard\b", "Discards all uncommitted work."),
    (r"\bgit\b.*\bclean\b.*\s-[a-zA-Z]*f", "Deletes untracked files, which exist nowhere else."),
    (r"\bgit\b.*\b(filter-branch|filter-repo)\b", "Rewrites the whole history. Make a backup first."),
    (r"\bgit\b.*\bbranch\b.*\s-D\b", "Deletes a branch without checking it is merged."),
    (r"\bgit\b.*\bstash\s+(clear|drop)\b", "Deletes stashed work."),
]
SQL_CLIENT = r"(?i)\b(sqlcmd|psql|mysql|mariadb|sqlite3|sqlplus|osql|Invoke-Sqlcmd)\b"
ASK_SQL = [
    (r"(?i)\bDROP\s+(TABLE|DATABASE|SCHEMA|VIEW|PROCEDURE|INDEX)\b", "Drops a database object. Check which environment this is."),
    (r"(?i)\bTRUNCATE\s+(TABLE\s+)?\w", "Empties the whole table."),
    (r"(?i)\bDELETE\s+FROM\b(?![^;]*\bWHERE\b)", "DELETE with no WHERE: removes every row."),
    (r"(?i)\bUPDATE\s+[\w.\[\]\"]+\s+SET\b(?![^;]*\bWHERE\b)", "UPDATE with no WHERE: changes every row."),
]


def check_always(command):
    for words in segments(command):
        if words[0].lower() in ("rm", "remove-item", "ri", "rmdir", "rd", "del"):
            recursive, _, targets = delete_flags(words)
            if recursive and any(is_root_or_home(t) for t in targets):
                return "Recursive delete of a drive root or home folder."
        push, forced, names = git_push(words)
        if push and forced:
            hit = [n for n in names if n in protected_branches()]
            if hit:
                return "Force-push to a protected branch (%s)." % ", ".join(hit)
    return None


def check_careful(command):
    for words in segments(command):
        if words[0].lower() in ("rm", "remove-item", "ri", "rmdir", "rd", "del"):
            recursive, force, _ = delete_flags(words)
            if recursive and force:
                return "Recursive force-delete. Check that the path is the one you expect."
        push, forced, _ = git_push(words)
        if push and forced:
            return "Force-push rewrites remote history."
        line = " ".join(w for w in words if not re.search(r"\s", w))  # a message in quotes is not a command
        if words[0].lower() in ("git", "git.exe"):
            for pattern, why in ASK_GIT:
                if re.search(pattern, line):
                    return why
    # Only real SQL execution counts: searching files for "DROP TABLE" is a read.
    if re.search(SQL_CLIENT, command) or re.match(r"(?i)\s*(DROP|DELETE|TRUNCATE|UPDATE)\s", command):
        for pattern, why in ASK_SQL:
            if re.search(pattern, command):
                return why
    return None


# ---------------------------------------------------------------- hook
def decide(decision, reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": reason,
    }}))


def check_freeze(call, session):
    path = state_file("freeze", session)
    if not path.exists():
        return None
    try:
        allowed = json.loads(path.read_text(encoding="utf-8"))["allowed"]
        roots = [norm(p) for p in allowed]
    except (OSError, ValueError, KeyError, TypeError):
        return "An edit boundary is set but could not be read. The user can say \"unfreeze\" to clear it."
    if not roots:
        return "An edit boundary is set but lists no folder. The user can say \"unfreeze\" to clear it."
    tool_input = call.get("tool_input") or {}
    target = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not target:
        return "An edit boundary is set and this call names no file to check."
    if inside(norm(target, call.get("cwd")), roots):
        return None
    return ("Edit blocked: %s is outside the frozen folders (%s). Only the user can widen the boundary "
            "(\"freeze\" with more folders) or clear it (\"unfreeze\"). Do not work around it." % (target, "; ".join(allowed)))


def hook():
    try:
        call = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        tool, session = call.get("tool_name"), str(call.get("session_id") or "")
    except (ValueError, AttributeError):
        return  # not a readable call: leave it to the normal permission flow
    if tool in EDIT_TOOLS and session:
        reason = check_freeze(call, session)
        if reason:
            decide("deny", reason)
    elif tool in SHELL_TOOLS:
        command = str((call.get("tool_input") or {}).get("command") or "")
        reason = check_always(command)
        if reason:
            decide("deny", "Blocked: %s If this is really wanted, the user runs it in their own terminal." % reason)
        elif session and state_file("careful", session).exists():
            reason = check_careful(command)
            if reason:
                decide("ask", "Careful mode is on. %s" % reason)


# ---------------------------------------------------------------- switch
def main():
    ap = argparse.ArgumentParser(description="Edit and command guards")
    ap.add_argument("action", choices=["hook", "freeze", "unfreeze", "careful", "uncareful", "status", "protect"])
    ap.add_argument("items", nargs="*")
    ap.add_argument("--session")
    a = ap.parse_args()

    if a.action == "hook":
        return hook()
    if a.action == "protect":
        names = protected_branches() + a.items
        write_json(STATE_DIR / "protected.json", sorted(set(names)))
        return print("never force-pushed: " + ", ".join(protected_branches()))
    if not a.session or a.session.startswith("$"):
        sys.exit("--session needs the current session id")

    freeze, careful = state_file("freeze", a.session), state_file("careful", a.session)
    if a.action == "freeze":
        if not a.items:
            sys.exit("name at least one folder")
        missing = [p for p in a.items if not os.path.isdir(os.path.expanduser(p))]
        if missing:
            sys.exit("not a folder: " + ", ".join(missing))
        write_json(freeze, {"allowed": [os.path.realpath(os.path.expanduser(p)) for p in a.items]})
    elif a.action == "unfreeze":
        freeze.unlink(missing_ok=True)
    elif a.action == "careful":
        write_json(careful, {"active": True})
    elif a.action == "uncareful":
        careful.unlink(missing_ok=True)

    if freeze.exists():
        print("edits allowed only in: " + "; ".join(json.loads(freeze.read_text(encoding="utf-8"))["allowed"]))
    else:
        print("edits: no boundary")
    print("careful mode: " + ("on" if careful.exists() else "off"))


if __name__ == "__main__":
    main()
