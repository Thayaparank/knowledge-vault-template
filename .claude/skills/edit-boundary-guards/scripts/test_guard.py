"""Tests for guard.py. Uses a temporary folder for all state; nothing real is touched.

    python test_guard.py      exit 0 = all pass
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

GUARD = str(Path(__file__).resolve().parent / "guard.py")
failed = 0


def run(args, env, stdin=""):
    return subprocess.run([sys.executable, GUARD] + args, input=stdin.encode("utf-8"),
                          capture_output=True, env=env)


def decision(env, tool, session="s1", raw=None, **tool_input):
    call = raw if raw is not None else json.dumps(
        {"session_id": session, "tool_name": tool, "tool_input": tool_input, "cwd": env["TEST_CWD"]})
    r = run(["hook"], env, call)
    assert r.returncode == 0, r.stderr.decode()
    out = r.stdout.decode().strip()
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out else None


def check(name, got, want):
    global failed
    ok = got == want
    failed += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  got %r, want %r" % (got, want)))


with tempfile.TemporaryDirectory() as d:
    src, src_old = os.path.join(d, "src"), os.path.join(d, "src-old")
    os.makedirs(src)
    os.makedirs(src_old)
    env = dict(os.environ, VAULT_GUARD_STATE=os.path.join(d, "state"), TEST_CWD=d)
    sh = lambda c, **k: decision(env, k.pop("tool", "Bash"), command=c, **k)

    # always on
    for c in ["rm -rf /", "rm -fr ~", "rm -r -f $HOME", 'rm -rf "C:/"', "cd x && rm -rf /c/Users/sam", "sudo rm -rf /home/sam/",
              "rm -rf /*", "git push --force origin main", "git push origin main -f",
              "git push --force-with-lease origin HEAD:main", "git push origin +develop", "git -C repo push -f origin master"]:
        check("deny   " + c, sh(c), "deny")
    check("deny   Remove-Item home", sh("Remove-Item -Recurse -Force C:\\Users\\sam", tool="PowerShell"), "deny")

    # ordinary work is left alone
    for c in ["rm -rf ./build", "rm -f notes.txt", "rm -rf ~/projects/tmp", "git push origin main", "git push -u origin feature",
              "git push --force origin feature", 'echo "rm -rf /"', "git commit -m 'no force push to main'", "git reset --hard", "DROP TABLE x"]:
        check("silent " + c, sh(c), None)

    # quotes: a folder name with a space is one word, and a commit message is not a command
    for c in ['rm -rf "C:/Users/John Smith/vault/tmp-build"', "rm -rf '/Users/John Smith/vault/tmp'", "rm -rf /home/john\\ smith/vault/tmp",
              'git commit -m "docs: never push --force to main"', 'git commit -m "notes" -m "step one; rm -rf ~ is always denied"',
              'git commit -m "list:\nrm -rf / is denied\n"', "git stash push -f main", 'git commit -m "say \\"hi\\"; rm -rf /"']:
        check("silent " + c.replace("\n", " "), sh(c), None)
    check("silent Remove-Item in a folder with a space",
          sh('Remove-Item -Recurse -Force "C:\\Users\\John Smith\\vault\\tmp"', tool="PowerShell"), None)
    for c in ['rm -rf "C:/Users/John Smith"', 'rm -rf "/home/john smith/"', "rm -rf ${HOME}", "(rm -rf ~)", "echo 'done' && rm -rf /", "echo it's fine; rm -rf /",
              "git -c a.b=c -C 'my repo' push --force origin main", 'git push --force "origin" "main"', "echo a\nrm -rf /"]:
        check("deny   " + c.replace("\n", " "), sh(c), "deny")
    check("deny   Remove-Item home with a space", sh('Remove-Item -Recurse -Force "C:\\Users\\John Smith\\"', tool="PowerShell"), "deny")

    # careful mode, this session only
    run(["careful", "--session", "s1"], env)
    for c in ["rm -rf ./build", "git push --force origin feature", "git push -f", "git reset --hard HEAD~1", "git clean -fdx",
              "git branch -D old", "git stash clear", 'psql -c "DROP TABLE users"', 'sqlcmd -Q "DELETE FROM users"',
              'mysql -e "UPDATE users SET a=1"', "TRUNCATE TABLE users"]:
        check("ask    " + c, sh(c), "ask")
    check("ask    Remove-Item", sh("Remove-Item .\\build -Recurse -Force", tool="PowerShell"), "ask")
    for c in ['git commit -m "undo reset --hard"', "grep -rn 'DROP TABLE' ./docs", 'psql -c "DELETE FROM users WHERE id=1"', "git clean -n", "git branch -d old", "ls -la"]:
        check("silent " + c, sh(c), None)
    check("silent careful is per session", sh("git reset --hard", session="s2"), None)
    run(["uncareful", "--session", "s1"], env)
    check("silent after uncareful", sh("git reset --hard"), None)

    # freeze, this session only
    ed = lambda p, **k: decision(env, k.pop("tool", "Edit"), file_path=p, **k)
    check("silent edit with no freeze", ed(os.path.join(d, "a.md")), None)
    check("exit 1 freeze on a missing folder", run(["freeze", "--session", "s1", os.path.join(d, "nope")], env).returncode, 1)
    check("exit 1 unfilled session id", run(["freeze", "--session", "${CLAUDE_SESSION_ID}", src], env).returncode, 1)
    run(["freeze", "--session", "s1", src], env)
    check("silent edit inside", ed(os.path.join(src, "new", "a.md")), None)
    check("silent relative path inside", ed("src/a.md"), None)
    check("deny   edit outside", ed(os.path.join(d, "a.md")), "deny")
    check("deny   look-alike folder", ed(os.path.join(src_old, "a.md"), tool="Write"), "deny")
    check("deny   climbing out", ed(os.path.join(src, "..", "a.md")), "deny")
    check("deny   notebook outside", decision(env, "NotebookEdit", notebook_path=os.path.join(d, "n.ipynb")), "deny")
    check("deny   no path while frozen", decision(env, "Edit"), "deny")
    check("silent other session", ed(os.path.join(d, "a.md"), session="s2"), None)
    Path(d, "state", "freeze-s1.json").write_text("broken", encoding="utf-8")
    check("deny   unreadable boundary", ed(os.path.join(src, "a.md")), "deny")
    run(["unfreeze", "--session", "s1"], env)
    check("silent after unfreeze", ed(os.path.join(d, "a.md")), None)

    # odd input and extra branches
    check("silent unreadable call", decision(env, "Bash", raw="not json"), None)
    run(["protect", "release"], env)
    check("deny   added branch", sh("git push -f origin release"), "deny")
    check("deny   built-in branch still protected", sh("git push -f origin main"), "deny")

print("\n%s" % ("ALL PASS" if not failed else "%d FAILED" % failed))
sys.exit(1 if failed else 0)
