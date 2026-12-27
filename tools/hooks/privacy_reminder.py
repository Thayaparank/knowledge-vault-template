#!/usr/bin/env python3
"""Privacy reminder: say when the data-sharing setting of an AI tool has not been checked for 90 days.

A Claude Code SessionStart hook. It reads the "Privacy checks" lines in vault-profile.md:

    - Claude: last checked 2026-01-31

It cannot read the setting itself; only a person can, in each tool's own settings page. It prints nothing
when every date is recent. No network, and it changes nothing.
"""
import datetime
import re
from pathlib import Path

PROFILE = Path(__file__).resolve().parents[2] / "vault-profile.md"
MAX_DAYS = 90
LINE = re.compile(r"^[-*] ([^:\n]+):?(.*)$", re.M)


def overdue(text, today):
    section = re.search(r"^## Privacy checks\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    late = []
    for tool, rest in LINE.findall(section.group(1) if section else ""):
        date = re.search(r"\d{4}-\d\d-\d\d", rest)
        try:
            when = datetime.date.fromisoformat(date.group(0)) if date else None
        except ValueError:
            when = None
        if when is None:
            late.append("%s (never checked)" % tool.strip())
        elif (today - when).days > MAX_DAYS:
            late.append("%s (last checked %s)" % (tool.strip(), when))
    return late


def main():
    try:
        late = overdue(PROFILE.read_text(encoding="utf-8"), datetime.date.today())
    except OSError:
        return
    if late:
        print("PRIVACY REMINDER, tell the owner in your first reply: check the data-sharing / model-training "
              "setting of %s. When they confirm it, put today's date in vault-profile.md under Privacy checks."
              % ", ".join(late))


if __name__ == "__main__":
    main()
