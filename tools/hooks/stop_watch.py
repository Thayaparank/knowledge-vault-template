#!/usr/bin/env python3
"""Stop watch: tell the assistant to save its work before a limit cuts it off.

It watches the AI tool's usage, the laptop battery, and how full the conversation is. The limits are in
vault-profile.md under "Stop limits". What to do when one is reached is in AGENTS.md rule 22.

    python stop_watch.py              run as the hook (UserPromptSubmit and PostToolUse, JSON on stdin)
    python stop_watch.py statusline   run as the Claude Code status line: shows the usage, keeps the numbers
    python stop_watch.py check        show the readings now; exit 1 = a limit is reached

Claude Code gives the usage numbers only to its status line, so without the status line only the battery
is watched. It keeps percentages, reset times and conversation ids in the .state folder beside this file. It
uses no network, never stops the work itself, and never turns the computer off.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILE = HERE.parents[1] / "vault-profile.md"
USAGE_FILE, TOLD_FILE = HERE / ".state" / "usage.json", HERE / ".state" / "told.json"
DEFAULTS = {"usage": 90, "battery": 15, "conversation": 80}
WINDOWS = {"five_hour": "5-hour usage", "seven_day": "weekly usage", "spend_limit": "spend limit"}
KEEP_SESSIONS = 20
NO_RESET_TIME = 5 * 3600  # a reading without a reset time is trusted this long


def read_json(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def write_json(path, data):
    path.parent.mkdir(exist_ok=True)
    part = path.with_name("%s.%d" % (path.name, os.getpid()))
    part.write_text(json.dumps(data), encoding="utf-8")
    os.replace(part, path)


def number(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def read_limits():
    """(limits, lines it could not read). A missing or unreadable line takes the default; "off" becomes None."""
    limits, unread = dict(DEFAULTS), []
    try:
        text = PROFILE.read_text(encoding="utf-8")
    except OSError:
        return limits, unread
    section = re.search(r"^## Stop limits\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    for line in re.findall(r"^[-*] (.+)$", section.group(1) if section else "", re.M):
        name = re.search(r"\b(usage|battery|conversation)\b", line, re.I)
        value = re.search(r"\b(\d+|off|no|none)\b", line.rsplit(":", 1)[-1], re.I) if ":" in line else None
        if name and value:
            number_given = value.group(1).isdigit()
            limits[name.group(1).lower()] = int(value.group(1)) if number_given else None
        else:
            unread.append(line)
    return limits, unread


def battery():
    """(percent, running on battery), or None when there is no battery or it cannot be read."""
    try:
        if sys.platform == "win32":
            import ctypes

            class Status(ctypes.Structure):
                _fields_ = [("line", ctypes.c_ubyte), ("flag", ctypes.c_ubyte), ("percent", ctypes.c_ubyte),
                            ("saver", ctypes.c_ubyte), ("left", ctypes.c_ulong), ("full", ctypes.c_ulong)]

            status = Status()
            if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status)) and status.percent <= 100:
                return status.percent, status.line == 0
        elif sys.platform == "darwin":
            out = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, timeout=5).stdout
            found = re.search(r"(\d+)%;\s*([\w ]+)", out)
            if found:
                return int(found.group(1)), found.group(2).strip() == "discharging"
        else:
            for folder in sorted(Path("/sys/class/power_supply").glob("BAT*")):
                return int((folder / "capacity").read_text()), (folder / "status").read_text().strip() == "Discharging"
    except Exception:
        pass
    return None


def live_windows(usage, now):
    """The usage readings that still count: a window's number can only rise until it resets."""
    for key in WINDOWS:
        window = usage.get(key)
        if isinstance(window, dict) and number(window.get("percent")) is not None:
            ends = number(window.get("resets_at")) or (number(window.get("read_at")) or 0) + NO_RESET_TIME
            if ends > now:
                yield key, window["percent"], number(window.get("resets_at"))


def reached(limits, usage, session, power, now):
    """{what: sentence} for every limit that is reached now."""
    found = {}
    if limits["usage"] is not None:
        for key, percent, resets in live_windows(usage, now):
            if percent >= limits["usage"]:
                when = time.strftime(", resets %Y-%m-%d %H:%M", time.localtime(resets)) if resets else ""
                found[key] = "%s is at %d%% (limit %d%%%s)" % (WINDOWS[key], percent, limits["usage"], when)
    if limits["battery"] is not None and power and power[1] and power[0] <= limits["battery"]:
        found["battery"] = "the battery is at %d%% and not charging (limit %d%%)" % (power[0], limits["battery"])
    full = number((usage.get("sessions") or {}).get(session))
    if limits["conversation"] is not None and full is not None and full >= limits["conversation"]:
        found["conversation"] = "this conversation is %d%% full (limit %d%%)" % (full, limits["conversation"])
    return found


def notice(found, told, event):
    """The text for the assistant: in full when a limit is new, one line on later messages, else nothing."""
    stops = [text for key, text in found.items() if key != "conversation"]
    if set(found) - set(told):
        parts = []
        if stops:
            parts.append(
                "STOP POLICY: %s.\nStart nothing new. Finish or undo the small step in hand, then save in the order of "
                "AGENTS.md rule 22 and tell the owner which limit is reached, what is saved, and the next step. If there "
                "is nothing to save yet, say this before starting. Go on only if the owner says so: small steps, saving "
                "after each. Never turn the computer off unless the owner asks for it now." % "; ".join(stops))
        if "conversation" in found:
            parts.append(
                "SAVE NOW: %s. Finish the small step in hand, bring the status, decisions, changelog and log up to date "
                "(AGENTS.md rule 22), and suggest going on in a new conversation. Work may continue."
                % found["conversation"])
        return "\n\n".join(parts)
    if stops and event == "UserPromptSubmit":
        return "STOP POLICY, still on: %s. Small steps only, save after each." % "; ".join(stops)
    return ""


def run_hook():
    call = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    event, session = str(call.get("hook_event_name") or ""), str(call.get("session_id") or "")
    found = reached(read_limits()[0], read_json(USAGE_FILE), session, battery(), time.time())
    all_told = read_json(TOLD_FILE)
    told = all_told.pop(session, [])
    text = notice(found, told, event)
    if set(found) != set(told):
        if found:
            all_told[session] = sorted(found)
        write_json(TOLD_FILE, dict(list(all_told.items())[-KEEP_SESSIONS:]))
    if text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))


def run_statusline():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    usage, now = read_json(USAGE_FILE), time.time()
    given = data.get("rate_limits") or {}
    for key in WINDOWS:
        window = given.get(key) or {}
        if number(window.get("used_percentage")) is not None:
            usage[key] = {"percent": window["used_percentage"], "resets_at": number(window.get("resets_at")), "read_at": now}
    session, full = str(data.get("session_id") or ""), number((data.get("context_window") or {}).get("used_percentage"))
    sessions = usage.get("sessions") or {}
    sessions.pop(session, None)
    if full is not None:
        sessions[session] = full
    usage["sessions"] = dict(list(sessions.items())[-KEEP_SESSIONS:])

    shown = ["%s %d%%" % (WINDOWS[key], percent) for key, percent, _ in live_windows(usage, now)] or ["usage: not given yet"]
    if full is not None:
        shown.append("conversation %d%% full" % full)
    if reached(read_limits()[0], usage, session, None, now):
        shown.insert(0, "LIMIT REACHED")
    print(" | ".join(shown))
    write_json(USAGE_FILE, usage)


def run_check():
    (limits, unread), usage, power, now = read_limits(), read_json(USAGE_FILE), battery(), time.time()
    say = lambda name, value, limit: print("%-14s %-34s limit %s" % (name, value, "off" if limit is None else "%d%%" % limit))
    readings = list(live_windows(usage, now))
    for key, percent, _ in readings:
        minutes = (now - (number(usage[key].get("read_at")) or now)) / 60
        say(WINDOWS[key], "%d%%, read %d min ago" % (percent, minutes), limits["usage"])
    if not readings:
        say("usage", "no reading, ask the owner", limits["usage"])
    say("battery", "%d%%, %s" % (power[0], "on battery" if power[1] else "plugged in") if power else "no battery found", limits["battery"])
    for line in unread:
        print("NOT UNDERSTOOD in vault-profile.md, so the default counts: %s" % line)
    found = reached(limits, usage, "", power, now)
    print("\n%s" % ("STOP: " + "; ".join(found.values()) if found else "No limit reached."))
    return 1 if found else 0


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "hook"
    if mode == "check":
        return run_check()
    try:
        run_statusline() if mode == "statusline" else run_hook()
    except Exception:  # a broken reading must never block a message or a tool
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
