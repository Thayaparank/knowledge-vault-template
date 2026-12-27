"""Tests for the vault tools and hooks. Everything runs in a temporary copy; nothing real is touched.

    python tools/test_tools.py            exit 0 = all pass
    python tools/test_tools.py crash      one group: vault, prompt, privacy, crash or stop
"""
import datetime
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
failed = 0


def check(name, ok, detail=""):
    global failed
    failed += not ok
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  <- %s" % str(detail)[:300]))


def run(script, *args, stdin="", cwd=None):
    r = subprocess.run([sys.executable, str(script)] + list(args), input=stdin.encode("utf-8"), capture_output=True, cwd=cwd)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid"] + list(args),
                       capture_output=True, text=True)
    return r.stdout.strip()


def test_auto_prompt(vault):
    script = vault / "tools" / "hooks" / "auto_prompt.py"

    def added(message, raw=None):
        code, out, _ = run(script, stdin=raw if raw is not None else json.dumps({"prompt": message}))
        assert code == 0
        return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out else ""

    ask = "Please build a small page where my family can add a recipe, give it a photo, and find it later by name. "
    check("auto-prompt: short message gets only the reminder", "REMINDER" in added("hi there") and "LONG" not in added("hi there"))
    check("auto-prompt: long request gets the goal line", "LONG REQUEST" in added(ask * 3))
    check("auto-prompt: a long paste is not a long request", "LONG" not in added("why?\n```\n" + "error line here\n" * 60 + "```"))
    check("auto-prompt: topic by word", "DELETING" in added("delete the old notes") and "SECRETS" in added("save my API key"))
    check("auto-prompt: topic not triggered", "DELETING" not in added("what is next?"))
    check("auto-prompt: slash command and #plain get nothing", added("/setup-vault") == added("#plain delete x") == "")
    check("auto-prompt: non-English message works", "REMINDER" in added("வணக்கம், அடுத்தது என்ன?"))
    check("auto-prompt: bad input is silent", added("", raw="not json") == "" and added("", raw="{}") == "")
    text = vault / "tools" / "hooks" / "auto-prompt.md"
    keep = text.read_text(encoding="utf-8")
    write(text, keep + '\n<!-- TOPIC words="(" -->bad<!-- END -->\n<!-- TOPIC words="garden" -->WATER IT<!-- END -->\n')
    check("auto-prompt: own topic works beside a broken one", "WATER IT" in added("my garden") and "bad" not in added("my ("))
    text.unlink()
    check("auto-prompt: missing text file is silent", added("hello") == "")
    write(text, keep)


def test_privacy(vault):
    script, profile = vault / "tools" / "hooks" / "privacy_reminder.py", vault / "vault-profile.md"
    today = datetime.date.today()

    def says(when):
        write(profile, "# Profile\n\n## Privacy checks\n\n- Claude: last checked %s\n\n## Other\n- X: last checked never\n" % when)
        return run(script)[1]

    check("privacy: never checked warns", "Claude (never checked)" in says("never"))
    check("privacy: old date warns", "PRIVACY" in says(today - datetime.timedelta(days=91)))
    check("privacy: recent date is silent", says(today - datetime.timedelta(days=90)) == "")
    profile.unlink()
    check("privacy: no profile is silent", run(script)[:2] == (0, ""))


def test_crash_save(tmp):
    script, repo = HERE / "hooks" / "crash_save.py", tmp / "repo with space"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    write(repo / "a.txt", "one\n")
    write(repo / ".gitignore", "secret.env\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "base")
    head, ref = git(repo, "rev-parse", "HEAD"), "refs/wip/main"

    def hook(event, path="a.txt"):
        return run(script, stdin=json.dumps({"hook_event_name": event, "cwd": str(repo), "tool_input": {"file_path": str(repo / path)}}))

    hook("Stop")
    check("crash save: nothing changed, no snapshot", git(repo, "rev-parse", "--verify", "-q", ref) == "")
    write(repo / "a.txt", "two\n")
    write(repo / "new" / "b.txt", "new file\n")
    write(repo / "secret.env", "x\n")
    status = git(repo, "status", "--porcelain")
    code, _, err = hook("Stop")
    files = git(repo, "ls-tree", "-r", "--name-only", ref).split()
    check("crash save: changed and new files are saved", code == 0 and git(repo, "show", ref + ":a.txt") == "two" and "new/b.txt" in files, err)
    check("crash save: ignored file is left out", "secret.env" not in files)
    check("crash save: branch, staging and files untouched",
          git(repo, "rev-parse", "HEAD") == head and git(repo, "status", "--porcelain") == status)
    first = git(repo, "rev-parse", ref)
    write(repo / "a.txt", "three\n")
    hook("PostToolUse")
    check("crash save: waits between edits", git(repo, "rev-parse", ref) == first)
    hook("PreCompact")
    check("crash save: always saves before compacting", git(repo, "show", ref + ":a.txt") == "three")
    out = run(script, "list", cwd=repo)[1]
    check("crash save: list shows both", len(out.splitlines()) == 2, out)
    code, out, err = run(script, "restore", str(tmp / "back"), "1", cwd=repo)
    check("crash save: older snapshot restored to a new folder",
          (tmp / "back" / "a.txt").exists() and (tmp / "back" / "a.txt").read_text().strip() == "two", out + err)
    check("crash save: restore refuses a used folder", run(script, "restore", str(tmp / "back"), cwd=repo)[0] == 1)
    write(repo / ".git" / "MERGE_HEAD", head)
    write(repo / "a.txt", "four\n")
    hook("Stop")
    check("crash save: skips while a merge is open", git(repo, "show", ref + ":a.txt") == "three")
    plain = tmp / "not-a-repo"
    plain.mkdir()
    check("crash save: folder without git is silent", run(script, stdin=json.dumps({"hook_event_name": "Stop", "cwd": str(plain)})) == (0, "", ""))


def test_stop_watch(vault):
    script, profile = vault / "tools" / "hooks" / "stop_watch.py", vault / "vault-profile.md"
    state, now = script.parent / ".state", time.time()
    shutil.rmtree(state, ignore_errors=True)

    def limits(usage="90", battery="off", conversation="80"):  # battery off: the test machine's own must not matter
        write(profile, "# P\n\n## Stop limits\n\n- Usage, percent used: %s\n- Battery, percent left: %s\n- Conversation, percent full: %s\n\n## Other\n- Usage: 1\n"
              % (usage, battery, conversation))

    def line(five=None, week=None, full=None, session="s1", resets=3600):
        data = {"session_id": session, "context_window": {"used_percentage": full}, "rate_limits": {}}
        for key, value in (("five_hour", five), ("seven_day", week)):
            if value is not None:
                data["rate_limits"][key] = {"used_percentage": value, "resets_at": now + resets}
        code, out, err = run(script, "statusline", stdin=json.dumps(data))
        assert (code, err) == (0, ""), err
        return out.strip()

    def hook(event="UserPromptSubmit", session="s1"):
        code, out, err = run(script, stdin=json.dumps({"hook_event_name": event, "session_id": session, "prompt": "PRIVATE WORDS"}))
        assert (code, err) == (0, ""), err
        if not out:
            return ""
        answer = json.loads(out)["hookSpecificOutput"]
        assert answer["hookEventName"] == event
        return answer["additionalContext"]

    limits()
    check("stop watch: no reading yet is silent", hook() == "" and "not given yet" in line())
    out = line(89.9, 20, 30)
    check("stop watch: status line shows the numbers", "5-hour usage 89% | weekly usage 20% | conversation 30% full" == out, out)
    check("stop watch: under the limit is silent", hook() == "" and hook("PostToolUse") == "")
    check("stop watch: status line marks a limit", line(90, 20, 30).startswith("LIMIT REACHED"))
    text = hook("PostToolUse")
    check("stop watch: told in the middle of work", "STOP POLICY: 5-hour usage is at 90% (limit 90%, resets " in text and "rule 22" in text, text)
    check("stop watch: told once, then one line per message", hook("PostToolUse") == "" and "still on" in hook())
    check("stop watch: another conversation is told in full", "Start nothing new" in hook(session="s2"))
    check("stop watch: a second limit is told in full", line(95, 91, 30) and "weekly usage is at 91%" in hook("PostToolUse"))
    line(95, 91, 30, resets=-5)
    check("stop watch: silent after the reset time", hook() == "" and hook(session="s2") == "")
    check("stop watch: told again in the next window", line(92) and "Start nothing new" in hook())
    line(5, 5, 85)
    text = hook("PostToolUse")
    check("stop watch: a full conversation saves, does not stop", "SAVE NOW" in text and "STOP POLICY" not in text, text)
    check("stop watch: a full conversation is told once", hook() == "")
    check("stop watch: only that conversation", hook(session="s2") == "")
    line(5, 5, 20)
    hook()
    check("stop watch: told again when it fills up again", line(5, 5, 88) and "SAVE NOW" in hook())
    limits(usage="50")
    check("stop watch: own limit from the profile", line(51, session="s3") and "limit 50%" in hook(session="s3"))
    limits(usage="off", conversation="off")
    check("stop watch: off is off", line(99, 99, 99, session="s4") and hook(session="s4") == "")
    code, out, _ = run(script, "check")
    check("stop watch: check shows the readings", code == 0 and "5-hour usage" in out and "limit off" in out and "No limit" in out, out)
    limits()
    check("stop watch: check reports a limit", run(script, "check")[0] == 1)
    kept = "".join(p.read_text(encoding="utf-8") for p in state.iterdir())
    check("stop watch: keeps numbers only", "PRIVATE" not in kept and sorted(p.name for p in state.iterdir()) == ["told.json", "usage.json"], kept)
    for name in ("usage.json", "told.json"):
        write(state / name, "{broken")
    check("stop watch: a broken file is silent", hook() == "" and run(script, stdin="not json") == (0, "", ""))
    check("stop watch: bad status line input is silent", run(script, "statusline", stdin="[]")[::2] == (0, ""))

    spec = importlib.util.spec_from_file_location("stop_watch", script)
    watch = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(watch)
    profile.unlink()
    usual = watch.read_limits()
    check("stop watch: no profile takes the defaults", usual == {"usage": 90, "battery": 15, "conversation": 80}, usual)
    low = lambda power: "battery" in watch.reached(usual, {}, "s", power, now)
    check("stop watch: battery counts only when low and not charging",
          low((15, True)) and not low((16, True)) and not low((5, False)) and not low(None))
    power = watch.battery()
    check("stop watch: this computer's battery can be read", power is None or (0 <= power[0] <= 100 and isinstance(power[1], bool)), power)


def test_vault_tools(vault):
    checker, steps, tags = (vault / "tools" / n for n in ("vault_check.py", "next_steps.py", "tag_index.py"))
    write(vault / "wiki" / "index.md", "# Wiki Index\n\n## Methods\n")
    write(vault / "raw" / "README.md", "# raw\n")
    write(vault / "vault-profile.md", "# Profile\n")  # tools/README.md links to it
    code, out, _ = run(checker)
    check("vault check: an empty vault is clean", code == 0, out)
    good = "---\nsummary: x\ntags: [bread, oven]\n---\n## Related\n- [b](bake-two.md)\n## Sources\n- [s](../../raw/README.md)\n"
    write(vault / "wiki" / "methods" / "bake-one.md", good)
    write(vault / "wiki" / "methods" / "bake-two.md", good.replace("[bread, oven]", "\n  - bread\n  - salt"))
    index = vault / "wiki" / "index.md"
    base = index.read_text(encoding="utf-8")
    write(index, base + "\n- [one](methods/bake-one.md)\n- [two](methods/bake-two.md)\n")
    code, out, _ = run(checker)
    check("vault check: good pages are clean", code == 0, out)

    write(vault / "wiki" / "methods" / "Bad_Name.md", "text [gone](nowhere.md) and `[code](example.md)`\n")
    fake = "ghp_" + "a1" * 18
    write(vault / "raw" / "documents" / "note.md", "token %s\nPassword=hunter22;\nPassword=<SECRET: db>;\n" % fake)
    write(vault / "wiki" / "projects" / "garden-status.md",
          "## NEXT ← RESUME HERE\n- [x] dig\n- [ ] **plant** the [beans](x)\n\n## Found, not approved\n- [ ] 2026-01-01 · slugs · eat beans\n- [x] 2026-01-01 · done\n")
    code, out, _ = run(checker)
    for part in ["GitHub token): raw/documents/note.md:1", "note.md:2", "Bad_Name.md:1 -> nowhere.md", "not in the index: wiki/methods/Bad_Name.md",
                 "kebab-case: wiki/methods/Bad_Name.md", "no summary: wiki/methods/Bad_Name.md", "missing: wiki/projects/garden-decisions.md",
                 "no hub page wiki/projects/garden.md"]:
        check("vault check finds: " + part, code == 1 and part in out, out)
    check("vault check: never prints the secret, skips the placeholder and code", fake not in out and "note.md:3" not in out and "example.md" not in out)

    out = run(steps)[1]
    check("next steps: first open item and waiting count", "garden  plant the beans" in out and "[1 found" in out, out)
    check("next steps: filter by name", "no project status" in run(steps, "zzz")[1])

    check("tag index: check reports stale", run(tags, "--check")[0] == 1)
    run(tags)
    text = index.read_text(encoding="utf-8")
    check("tag index: shared tag listed, single tag not", "**bread**: [bake-one](methods/bake-one.md), [bake-two]" in text and "**oven**" not in text, text)
    check("tag index: rest of the index kept", text.startswith(base.rstrip()))
    check("tag index: second run changes nothing", run(tags, "--check")[0] == 0 and "up to date" in run(tags)[1])


groups = {"vault": test_vault_tools, "prompt": test_auto_prompt, "privacy": test_privacy, "crash": test_crash_save, "stop": test_stop_watch}
for name in sys.argv[1:] or groups:
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d).resolve()
        vault = tmp / "vault"  # a small vault of its own, so the owner's notes never matter
        shutil.copytree(HERE, vault / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        groups[name](tmp if name == "crash" else vault)

print("\n%s" % ("ALL PASS" if not failed else "%d FAILED" % failed))
sys.exit(1 if failed else 0)
