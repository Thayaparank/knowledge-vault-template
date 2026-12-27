#!/usr/bin/env python3
"""Auto-prompting: add short reminders to a message before the assistant reads it.

A Claude Code UserPromptSubmit hook. Every word it can add is in auto-prompt.md, beside this file:

    ALWAYS   added to every message
    TOPIC    added when the message matches the block's words
    LONG     added when the message is a long request (LONG_FROM characters of real writing)

It adds nothing to a slash command, or to a message that starts with #plain.

It only matches the message. It never changes, stores or prints it, and it uses no network. If anything
goes wrong it adds nothing, so it can never block a message.

    python auto_prompt.py                     run as the hook (reads JSON on stdin)
    python auto_prompt.py --show "message"    show what would be added to that message
"""
import json
import re
import sys
from pathlib import Path

TEXT_FILE = Path(__file__).resolve().parent / "auto-prompt.md"
LONG_FROM = 240

BLOCK = re.compile(r'<!--\s*(ALWAYS|LONG|TOPIC)(?:\s+words="([^"]+)")?\s*-->(.*?)<!--\s*END\s*-->', re.S)
# Lines that are pasted output, not something the user wrote.
OUTPUT_LINE = re.compile(r'^(PS [A-Za-z]:\\|\$ |\d{4}-\d\d-\d\d|at \S+\(|\||[{}\[\]<]|"[^"]+":|[-=_*#]{3,}$'
                         r'|(PASS|FAIL|OK|WARN|ERROR|INFO|DEBUG)(\s{2,}|:))')


def written_length(message):
    """Characters the user wrote, leaving out code blocks, logs, and bare paths or links."""
    total = 0
    for line in re.sub(r"```.*?```", " ", message, flags=re.S).splitlines():
        line = line.strip()
        is_token = " " not in line and len(line) > 20
        if line and not is_token and not OUTPUT_LINE.match(line) and not re.search(r"\S\s{3,}\S", line):
            total += len(line)
    return total


def additions(message, text):
    message = message.strip()
    if not message or re.match(r"/[\w:-]+(\s|$)|#plain\b", message, re.I):  # /command, but not /a/file/path
        return []
    parts = []
    is_long = written_length(message) >= LONG_FROM
    for kind, words, body in BLOCK.findall(text):
        if kind == "TOPIC":
            try:
                wanted = bool(words) and re.search(words, message, re.I) is not None
            except re.error:
                wanted = False  # one bad pattern skips that block only
        else:
            wanted = kind == "ALWAYS" or is_long
        if wanted and body.strip():
            parts.append(body.strip())
    return parts


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--show":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        parts = additions(" ".join(sys.argv[2:]), TEXT_FILE.read_text(encoding="utf-8"))
        added = "\n\n".join(parts)
        return print("%s\n\n(%d characters added)" % (added or "(nothing added)", len(added)))
    try:
        call = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        parts = additions(str(call.get("prompt") or ""), TEXT_FILE.read_text(encoding="utf-8"))
        if parts:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": "\n\n".join(parts),
            }}))
    except Exception:  # never block or break the user's message
        pass


if __name__ == "__main__":
    main()
