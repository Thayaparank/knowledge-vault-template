"""Tests for the vault tools and hooks. Everything runs in a temporary copy; nothing real is touched.

    python tools/test_tools.py            exit 0 = all pass
    python tools/test_tools.py crash      one group: vault, prompt, privacy, crash, stop, learn or security
"""
import datetime
import importlib.util
import json
import os
import re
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
    check("auto-prompt: a file path at the start is not a slash command", "DELETING" in added("/Users/sam/notes/old.md delete this"))
    check("auto-prompt: a reset time is not deleting", "DELETING" not in added("what is the reset time?") and "DELETING" in added("reset the list"))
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
    old = "2020-01-01"
    check("privacy: a date with a note still counts", "last checked %s" % old in says(old + " (training off)"))
    write(profile, "## Privacy checks\n\n* Gemini: Last checked: %s\n- Copilot: yes\n" % old)
    out = run(script)[1]
    check("privacy: other wording is not skipped", "Gemini (last checked %s)" % old in out and "Copilot (never checked)" in out, out)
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
    check("crash save: restore with a wrong number says how to use it", run(script, "restore", str(tmp / "b2"), "x", cwd=repo)[0] == 1
          and "Traceback" not in run(script, "restore", str(tmp / "b2"), "x", cwd=repo)[2])

    git(repo, "checkout", "-qb", "fix")
    saved = []
    for before, after in (("aaaa", "bbbb"), ("cccc", "dddd"), ("eeee", "ffff")):  # commit and change within one second
        time.sleep(1.02 - time.time() % 1)
        write(repo / "a.txt", before + "\n")
        git(repo, "commit", "-qam", before)
        write(repo / "a.txt", after + "\n")
        run(script, "save", cwd=repo)
        saved.append(git(repo, "show", "refs/wip/fix:a.txt") == after)
    check("crash save: a same-size change right after a commit is saved", all(saved), saved)
    git(repo, "stash", "-q")
    git(repo, "checkout", "-q", "main")
    git(repo, "branch", "-qD", "fix")
    git(repo, "checkout", "-qb", "fix/a")
    write(repo / "a.txt", "five!\n")
    (repo / "inner").mkdir()
    git(repo / "inner", "init", "-q")
    write(repo / "inner" / "x.txt", "x\n")
    code, out, err = hook("Stop")
    check("crash save: works on fix/a after fix, and with an empty repo inside", git(repo, "show", "refs/wip/fix--a:a.txt") == "five!", out + err)
    shutil.rmtree(repo / "inner", ignore_errors=True)
    write(repo / ".git" / "refs" / "wip" / "fix--b" / "block", "")  # makes the next snapshot name impossible
    git(repo, "checkout", "-qb", "fix/b")
    write(repo / ".git" / "refs" / "wip" / "fix--b" / "block", git(repo, "rev-parse", "HEAD") + "\n")
    first, second = hook("Stop"), hook("Stop")
    check("crash save: a failure is told to the user, once", first[0] == 0 and "systemMessage" in first[1] and "not protected" in first[1] and second[1] == "", first)
    git(repo, "checkout", "-q", "main")
    write(repo / ".git" / "MERGE_HEAD", head)
    write(repo / "a.txt", "four\n")
    hook("Stop")
    check("crash save: skips while a merge is open", hook("Stop") == (0, "", "") and "four" not in git(repo, "show", ref + ":a.txt"))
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
    write(profile, "## Stop limits\n\n- AI usage: **70**\n* Battery: no\n- Conversation: soon\n")
    code, out, _ = run(script, "check")
    check("stop watch: other wording is read, and an unreadable line is named", "limit 70%" in out and "battery" in out and "limit off" in out
          and "NOT UNDERSTOOD" in out and "Conversation: soon" in out, out)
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
    usual = watch.read_limits()[0]
    check("stop watch: no profile takes the defaults", usual == {"usage": 90, "battery": 15, "conversation": 80}, usual)
    low = lambda power: "battery" in watch.reached(usual, {}, "s", power, now)
    check("stop watch: battery counts only when low and not charging",
          low((15, True)) and not low((16, True)) and not low((5, False)) and not low(None))
    power = watch.battery()
    check("stop watch: this computer's battery can be read", power is None or (0 <= power[0] <= 100 and isinstance(power[1], bool)), power)


def test_learning(vault):
    script, reminder = vault / "tools" / "learn_check.py", vault / "tools" / "hooks" / "monthly_reminder.py"
    today = datetime.date.today()
    log, register = vault / "log.md", vault / "wiki" / "mistake-register.md"
    write(vault / "wiki" / "index.md", "# Wiki Index\n")
    code, out, err = run(script)
    check("learning: an empty vault has nothing to look at", code == 0 and "Nothing to look at" in out, out + err)

    template = HERE.parent / "templates" / "mistake-register-template.md"
    if template.exists():  # the real template must be readable by the script
        write(register, template.read_text(encoding="utf-8"))
        check("learning: the template's sample row is not counted", run(script, "mistakes")[0] == 0)
    head = "| # | Date | Tool | What went wrong | Class | Prevention | Evidence |\n|---|---|---|---|---|---|---|\n"
    row = lambda n, kind, prevention: "| M%d | 2026-01-0%d | x | wrong \\| thing | %s | %s | - |\n" % (n, n, kind, prevention)
    write(register, head + row(1, "guessed value", "rule 15") + row(2, "skipped step", "none yet"))
    check("learning: two different mistakes are quiet", run(script, "mistakes")[0] == 0)
    write(register, head + row(1, "guessed value", "rule 15") + row(2, "skipped step", "none yet") + row(3, "Guessed value", "none yet") + row(4, "skipped step", "none yet"))
    code, out, _ = run(script, "mistakes")
    check("learning: a mistake that came back after a rule asks for a hard check", code == 1 and 'guessed value: 2 times (M1, M3). It came back after "rule 15"' in out, out)
    check("learning: a repeated mistake without prevention asks for one", "skipped step: 2 times (M2, M4). No prevention yet" in out, out)

    day = lambda n: (today - datetime.timedelta(days=n)).isoformat()
    line = lambda n, action: "%s | x | %s | a.md\n" % (day(n), action)
    write(log, "# Log\n\n> `YYYY-MM-DD | actor | action | files`\n" + line(1, "wrote weekly report 12") + line(8, "wrote weekly report 11")
          + line(8, "wrote weekly report 11 again") + line(2, "monthly check") + line(3, "monthly check") + line(4, "monthly check")
          + line(100, "cleaned old photos") + line(101, "cleaned old photos") + line(102, "cleaned old photos"))
    check("learning: twice is not repeated, same day counts once, old work is left out", run(script, "work")[0] == 0, run(script, "work")[1])
    with log.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line(0, "Wrote the weekly report 13"))
    code, out, _ = run(script, "work")
    check("learning: three days is repeated work", code == 1 and '"wrote weekly report": on 3 days, last %s' % day(0) in out and "monthly" not in out, out)
    write(vault / "vault-profile.md", "# P\n\n## Repeated work\n\n- wrote weekly report: skill weekly-report\n\n## Other\n")
    check("learning: work already decided is not asked again", run(script, "work")[0] == 0)

    page = "---\nsummary: %s\ntags: [x]\nqueries:  # note\n  - \"%s\"\n---\n# %s\n\n%s\n"
    write(vault / "wiki" / "lessons" / "slow-printer.md", page % ("Printer waits for ink", "printer is slow", "Slow printer", "Change the ink."))
    write(vault / "wiki" / "lessons" / "tamil-note.md", page % ("மின்சாரம் நின்றது", "மின்சாரம் ஏன் நின்றது", "Power", "x"))
    code, out, _ = run(script, "find")
    check("learning: good pages are found, in any language", code == 0 and "2 phrases tried" in out, out)
    write(vault / "wiki" / "lessons" / "lost.md", page % ("Cable order", "screen stays black", "Cable order", "Swap them."))
    code, out, _ = run(script, "find")
    check("learning: a page its own phrase cannot find is reported", code == 1 and '"screen stays black" does not find wiki/lessons/lost.md' in out, out)
    for n in range(4):
        write(vault / "wiki" / "lessons" / ("black-screen-%d.md" % n), "---\nsummary: screen stays black\ntags: [x]\n---\n# Screen stays black\n")
    write(vault / "wiki" / "lessons" / "lost.md", page % ("Cable order", "screen stays black", "Cable order", "The screen."))
    check("learning: a page found too low is reported", "only at place 5" in run(script, "find")[1], run(script, "find")[1])
    check("learning: an unknown part is refused", run(script, "nonsense")[0] == 2)

    def reminds(*entries):
        write(log, "# Log\n\n> `YYYY-MM-DD | actor | action | files`\n" + "".join(entries))
        code, out, err = run(reminder)
        assert (code, err) == (0, ""), err
        return "MONTHLY CHECK is due" in out

    first = today.replace(day=1)
    before = (first - datetime.timedelta(days=1)).isoformat()
    check("monthly: a new vault is not reminded", not reminds() and not reminds("%s | x | setup | -\n" % first))
    check("monthly: due when last month has work", reminds("%s | x | setup | -\n" % before))
    check("monthly: last month's check does not count", reminds("%s | x | monthly check | -\n" % before))
    check("monthly: quiet once it is done", not reminds("%s | x | setup | -\n" % before, "%s | x | Monthly check | -\n" % first))
    log.unlink()
    check("monthly: no log is silent", run(reminder) == (0, "", ""))


def test_security(vault):
    levels = {n: json.loads((vault / "tools" / "security" / (n + ".json")).read_text(encoding="utf-8")) for n in ("basic", "standard", "high")}
    rules = [(n, kind, r) for n, level in levels.items() for kind in ("deny", "ask", "allow") for r in level["permissions"].get(kind, [])]
    bad = [r for r in rules if not re.fullmatch(r"(Bash|PowerShell|Read|Edit)\([^()]+\)|WebFetch|mcp__\*", r[2])]
    check("security: every rule has a known form", not bad, bad)
    check("security: nothing is allowed for free, only denied or asked", not [r for r in rules if r[1] == "allow"])
    check("security: no rule twice", len({r[2] for r in rules}) == len(rules))
    check("security: basic protects raw and refuses force-push", {"Edit(/raw/**)", "Bash(git push --force*)"} <= set(levels["basic"]["permissions"]["deny"]))
    one_shell = [r for _, kind, r in rules if r.startswith("Bash(git") and (r.replace("Bash", "PowerShell", 1) not in [x[2] for x in rules])]
    check("security: git rules cover both shells", not one_shell, one_shell)


def test_vault_tools(vault):
    checker, steps, tags = (vault / "tools" / n for n in ("vault_check.py", "next_steps.py", "tag_index.py"))
    write(vault / "wiki" / "index.md", "# Wiki Index\n\n## Methods\n")
    write(vault / "raw" / "README.md", "# raw\n")
    for name in ("vault-profile.md", "security-layers.md"):  # tools/README.md links to them
        write(vault / name, "# x\n")
    code, out, _ = run(checker)
    check("vault check: an empty vault is clean", code == 0, out)
    check("tag index: an empty vault needs nothing", run(tags, "--check")[0] == 0)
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
    write(vault / "outputs" / "x.py", "pwd = os.getcwd()\n")
    write(vault / ".venv" / "lib" / "readme.md", "[gone](nowhere-else.md)\n")
    write(vault / ".claude" / "settings.json", '{"env": {"T": "%s"}}\n' % fake)
    out2 = run(checker)[1]
    check("vault check: code and .venv are left alone, a key in the settings is found",
          "x.py" not in out2 and "nowhere-else" not in out2 and ".claude/settings.json:1" in out2, out2)
    check("vault check: never prints the secret, skips the placeholder and code", fake not in out and "note.md:3" not in out and "example.md" not in out)

    out = run(steps)[1]
    check("next steps: first open item and waiting count", "garden  plant the beans" in out and "[1 found" in out, out)
    check("next steps: filter by name", "no project status" in run(steps, "zzz")[1])

    write(vault / "wiki" / "methods" / "plain-tags.md", good.replace("[bread, oven]", "oven, Rye"))
    check("tag index: check reports stale", run(tags, "--check")[0] == 1)
    run(tags)
    text = index.read_text(encoding="utf-8")
    check("tag index: shared tag listed, single tag not", "**bread**: [bake-one](methods/bake-one.md), [bake-two]" in text and "**salt**" not in text, text)
    check("tag index: tags without brackets count", "**oven**: [bake-one](methods/bake-one.md), [plain-tags]" in text, text)
    check("tag index: rest of the index kept", text.startswith(base.rstrip()))
    index.write_bytes(text.replace("\n", "\r\n").replace("**oven**", "**old**").encode("utf-8"))
    run(tags)
    check("tag index: Windows line endings are kept", index.read_bytes().count(b"\r\n") == index.read_bytes().count(b"\n") and b"**oven**" in index.read_bytes())
    check("tag index: second run changes nothing", run(tags, "--check")[0] == 0 and "up to date" in run(tags)[1])


groups = {"vault": test_vault_tools, "prompt": test_auto_prompt, "privacy": test_privacy, "crash": test_crash_save, "stop": test_stop_watch, "learn": test_learning, "security": test_security}
for name in sys.argv[1:] or groups:
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d).resolve()
        vault = tmp / "vault"  # a small vault of its own, so the owner's notes never matter
        shutil.copytree(HERE, vault / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        groups[name](tmp if name == "crash" else vault)

print("\n%s" % ("ALL PASS" if not failed else "%d FAILED" % failed))
sys.exit(1 if failed else 0)
