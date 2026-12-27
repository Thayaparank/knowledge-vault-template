#!/usr/bin/env python3
"""What is next, across every project. Read-only.

    python tools/next_steps.py            one line per project
    python tools/next_steps.py garden     only projects with "garden" in the name

It reads wiki/projects/*-status.md: the first open line under "RESUME HERE", and how many items wait
under "Found, not approved". The status file is the only place to change them.
"""
import re
import sys
from pathlib import Path

PROJECTS = Path(__file__).resolve().parents[1] / "wiki" / "projects"


def plain(line):
    line = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", line)
    line = re.sub(r"^\s*([-*+]|\d+[.)])\s+(\[ \]\s*)?", "", line)
    return re.sub(r"\*\*|`", "", line).strip()


def section(text, title):
    """The lines under the first heading that contains `title`, up to the next heading."""
    m = re.search(r"^#+ [^\n]*%s[^\n]*\n(.*?)(?=^#+ |\Z)" % re.escape(title), text, re.M | re.S)
    return m.group(1).splitlines() if m else None


def next_step(text):
    lines = section(text, "RESUME HERE")
    if lines is None:
        return "(no RESUME HERE heading)"
    for line in lines:
        done = re.match(r"\s*([-*+]|\d+[.)])?\s*(\[[xX]\]|~~|✅)", line)
        if line.strip() and not done:
            text = plain(line)
            return "(not filled in)" if text.startswith("<") else text
    return "(nothing open)"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    word = sys.argv[1].lower() if len(sys.argv) > 1 else ""
    rows = []
    for p in sorted(PROJECTS.glob("*-status.md")):
        name = p.stem[: -len("-status")]
        if word in name.lower():
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            waiting = sum(1 for x in section(text, "Found, not approved") or [] if re.match(r"- \[ \] \d{4}-", x))
            rows.append((name, next_step(text), waiting))
    if not rows:
        return print("no project status files" + (" for '%s'" % word if word else " yet"))
    width = max(len(r[0]) for r in rows)
    for name, step, waiting in rows:
        print("%-*s  %s%s" % (width, name, step, "  [%d found, waiting for a yes]" % waiting if waiting else ""))


if __name__ == "__main__":
    main()
