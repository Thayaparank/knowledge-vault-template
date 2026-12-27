#!/usr/bin/env python3
"""Monthly reminder: say when this month's vault check and learning check have not been done yet.

A Claude Code SessionStart hook. It looks in log.md for a "monthly check" line of this month. A vault
whose first log line is from this month is new, so it gets no reminder yet. It reads log.md only, prints
nothing when the check is done, changes nothing, and uses no network.
"""
import datetime
import re
from pathlib import Path

LOG = Path(__file__).resolve().parents[2] / "log.md"
ENTRY = re.compile(r"^(\d{4}-\d\d)-\d\d \|[^|\n]*\|\s*(monthly check\b)?", re.M | re.I)


def due(text, month):
    entries = ENTRY.findall(text)
    return any(when < month for when, _ in entries) and not any(when == month and check for when, check in entries)


def main():
    try:
        text = LOG.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return
    today = datetime.date.today()
    if due(text, today.strftime("%Y-%m")):
        print("MONTHLY CHECK is due. First do what the owner asks. Then say in one line that it is due, run "
              "tools/vault_check.py and tools/learn_check.py, report what they found in a few lines, and propose; "
              "change nothing without the owner's yes. At the end add this line to log.md: "
              "%s | <your tool's name> | monthly check | <files touched, or none>" % today.isoformat())


if __name__ == "__main__":
    main()
