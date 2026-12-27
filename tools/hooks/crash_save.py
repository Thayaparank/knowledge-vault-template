#!/usr/bin/env python3
"""Crash save: keep a local snapshot of unsaved work while an assistant edits a git repo.

A Claude Code hook for PostToolUse (after an edit, at most every 90 seconds), Stop and PreCompact.

It writes the current files into git's own storage and points refs/wip/<branch> at them. It does not
commit to your branch, stage anything, change a file, or push. Files in .gitignore are left out, and so is
a git repo inside this one. If new files add up to more than 50 MB, only files git already tracks are saved.
In the snapshot's name a / in the branch becomes --. If it can't save, it tells the user once.

    python crash_save.py                     run as the hook (reads JSON on stdin)
    python crash_save.py save                take a snapshot of the current repo now
    python crash_save.py list                show the snapshots of this branch
    python crash_save.py restore FOLDER [N]  put snapshot N (0 = newest) into a new, empty folder

Snapshots stay on this computer, so this is not a backup. Remove them with
`git update-ref -d refs/wip/<branch>`. A `git push --mirror` would push them.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

EVERY_SECONDS = 90
MAX_NEW_BYTES = 50 * 1024 * 1024
BUSY = ["rebase-merge", "rebase-apply", "MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_LOG", "index.lock"]
IDENTITY = ["-c", "user.name=crash-save", "-c", "user.email=crash-save@localhost"]


class GitError(Exception):
    pass


def git(repo, *args, index=None, check=True):
    env = dict(os.environ)
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(name, None)
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    r = subprocess.run(["git", "-C", str(repo)] + list(args), capture_output=True, env=env, stdin=subprocess.DEVNULL)
    if r.returncode and check:
        raise GitError("git %s: %s" % (args[0], r.stderr.decode("utf-8", "replace").strip()[:200]))
    return r.stdout.decode("utf-8", "replace").strip() if not r.returncode else ""


def git_path(repo, name):
    return Path(repo) / git(repo, "rev-parse", "--git-path", name)


def find_repo(start):
    start = Path(start)
    while not start.is_dir() and start != start.parent:
        start = start.parent
    top = git(start, "rev-parse", "--show-toplevel", check=False)
    return Path(top) if top else None


def branch_ref(repo):
    name = git(repo, "symbolic-ref", "--quiet", "--short", "HEAD", check=False) or "detached"
    return "refs/wip/" + name.replace("/", "--")  # refs/wip/fix and refs/wip/fix/a could not both exist


def new_files(repo):
    """(bytes in new files, git repos inside this one). Git lists such a repo as a folder: `name/`."""
    total, repos = 0, []
    for name in git(repo, "ls-files", "-o", "--exclude-standard", "-z").split("\0"):
        if name.endswith("/"):
            repos.append(name)
        elif name:
            try:
                total += (Path(repo) / name).stat().st_size
            except OSError:
                pass
    return total, repos


def save(repo, reason):
    """Returns the snapshot id, or a word that says why there is none."""
    if any(git_path(repo, name).exists() for name in BUSY):
        return "busy"
    ref = branch_ref(repo)
    head = git(repo, "rev-parse", "--verify", "--quiet", "HEAD", check=False)
    fd, index = tempfile.mkstemp(prefix="crash-save-")
    os.close(fd)
    os.unlink(index)
    try:
        # A copy of the real index keeps git's record of unchanged files, so only changed files are read.
        real = git_path(repo, "index")
        if real.exists():
            shutil.copy2(real, index)  # with its time: git compares it with the files' times to find changes
        elif head:
            git(repo, "read-tree", "HEAD", index=index)
        size, repos = new_files(repo)
        if size <= MAX_NEW_BYTES:
            git(repo, "add", "-A", "--", ".", *[":(exclude,literal)" + r.rstrip("/") for r in repos], index=index)
        else:
            git(repo, "add", "-u", index=index)
        tree = git(repo, "write-tree", index=index)
    finally:
        for leftover in (index, index + ".lock"):
            if os.path.exists(leftover):
                os.unlink(leftover)
    if tree in (git(repo, "rev-parse", "--verify", "--quiet", ref + "^{tree}", check=False),
                git(repo, "rev-parse", "--verify", "--quiet", "HEAD^{tree}", check=False)):
        return "unchanged"
    message = "crash save (%s)" % reason
    parent = ["-p", head] if head else []
    commit = git(repo, *IDENTITY, "commit-tree", tree, *parent, "-m", message)
    git(repo, *IDENTITY, "update-ref", "--create-reflog", "-m", message, ref, commit)
    return commit[:12]


def hook():
    stamp = None
    try:
        call = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        event = str(call.get("hook_event_name") or "")
        tool_input = call.get("tool_input") or {}
        target = tool_input.get("file_path") or tool_input.get("notebook_path") or call.get("cwd") or os.getcwd()
        repo = find_repo(os.path.join(call.get("cwd") or "", target))
        if not repo:
            return
        stamp = git_path(repo, "crash-save.stamp")
        if event == "PostToolUse" and stamp.exists() and time.time() - stamp.stat().st_mtime < EVERY_SECONDS:
            return
        result = save(repo, event or "hook")
        stamp.write_text("%s  %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), result), encoding="utf-8")
    except Exception as e:  # a failed snapshot must never stop the work, but the user has to know it is off
        note = "failed: %s" % e
        try:
            told = stamp is not None and stamp.exists() and note in stamp.read_text(encoding="utf-8")
            if stamp is not None:
                stamp.write_text("%s  %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), note), encoding="utf-8")
        except OSError:
            told = False
        if not told:
            print(json.dumps({"systemMessage": "Crash save could not take a snapshot, so unsaved work is not protected. " + note}))


def restore(repo, folder, number):
    folder = Path(folder).resolve()
    if folder.exists() and any(folder.iterdir()):
        sys.exit("%s is not empty. Name a new folder, so nothing is overwritten." % folder)
    source = "%s@{%d}" % (branch_ref(repo), number)
    if not git(repo, "rev-parse", "--verify", "--quiet", source, check=False):
        sys.exit("no such snapshot; see: python crash_save.py list")
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        index = os.path.join(d, "index")
        git(repo, "read-tree", source, index=index)
        git(repo, "checkout-index", "-a", "--prefix=%s/" % folder.as_posix(), index=index)
    print("snapshot %d is in %s. Copy back what you need." % (number, folder))


def main():
    args = sys.argv[1:]
    if not args:
        return hook()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    repo = find_repo(os.getcwd())
    if not repo:
        sys.exit("this folder is not in a git repo")
    if args[0] == "save":
        print(save(repo, "by hand"))
    elif args[0] == "list":
        lines = git(repo, "reflog", "show", "--date=iso", branch_ref(repo), check=False).splitlines()
        shown = [re.sub(r"^(\S+) .*@\{([^}]+)\}: (.*)$", r"\1  \2  \3", line) for line in lines]
        print("\n".join("%3d  %s" % (i, line) for i, line in enumerate(shown)) or "no snapshots yet")
    elif args[0] == "restore" and len(args) in (2, 3) and "".join(args[2:]).isdigit() == (len(args) == 3):
        restore(repo, args[1], int(args[2]) if len(args) == 3 else 0)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
