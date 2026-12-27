#!/usr/bin/env python3
"""Learning check: is this vault getting better? Read-only: it reports, it never changes anything.

    python tools/learn_check.py              all three parts; exit 0 = nothing to look at, 1 = something is
    python tools/learn_check.py mistakes     kinds of mistake that came back   (wiki/mistake-register.md)
    python tools/learn_check.py work         work done again and again         (log.md)
    python tools/learn_check.py find         saved pages a search cannot find  (the `queries:` lines in wiki/)

What to do with the result is AGENTS.md rule 23. It reads only files in this vault and uses no network.
"""
import datetime
import math
import re
import sys
from pathlib import Path

VAULT = Path(__file__).resolve().parents[1]
WIKI = VAULT / "wiki"
REPEATS, WORK_DAYS, SHAPE_WORDS = 3, 90, 3
FIND_WITHIN = 3
COMMON = set("a an and are as at be but by can do does for from has have how i in is it its my no not of on or so that the "
             "this to was what when where which who why with you your".split())


def read(path):
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def words(text):
    """Lower-case words in any language, without punctuation and everyday English words."""
    return [w for w in re.findall(r"[^\s.,;:!?\"'()\[\]{}<>|/\\`*#=+_\-–—…“”‘’]+", text.lower()) if w not in COMMON]


# --- mistakes ---------------------------------------------------------------------------------------

def mistakes():
    """Every kind of mistake with two or more rows, and whether it came back after a prevention."""
    header, kinds = None, {}
    for line in read(WIKI / "mistake-register.md").splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if "Class" in cells:
            header = cells
        elif header and len(cells) == len(header) and re.fullmatch(r"M\d+", cells[0]):
            row = dict(zip(header, cells))
            if row["Class"] and not row["Class"].startswith("<"):
                kinds.setdefault(row["Class"].lower(), []).append((cells[0], row.get("Prevention", "")))
    found = []
    for kind, rows in sorted(kinds.items(), key=lambda item: -len(item[1])):
        if len(rows) > 1:
            tried = next((p for _, p in rows[:-1] if p and p.lower() not in ("none yet", "none", "-")), None)
            found.append("%s: %d times (%s). %s" % (
                kind, len(rows), ", ".join(number for number, _ in rows),
                "It came back after \"%s\", so more words will not help: use a script, a check or a block." % tried if tried
                else "No prevention yet: propose one."))
    return found


# --- repeated work ----------------------------------------------------------------------------------

def shape(action):
    return " ".join(re.sub(r"\d+", "#", w) for w in words(action)[:SHAPE_WORDS])


def decided():
    """Shapes the owner has already answered, from vault-profile.md -> Repeated work."""
    section = re.search(r"^## Repeated work\s*$(.*?)(?=^## |\Z)", read(VAULT / "vault-profile.md"), re.M | re.S)
    return {shape(name) for name in re.findall(r"^- ([^:\n]+):", section.group(1) if section else "", re.M)}


def repeated_work(today):
    seen, known = {}, decided()
    for line in read(VAULT / "log.md").splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 3:
            continue
        try:
            day = datetime.date.fromisoformat(parts[0].lstrip("- "))
        except ValueError:
            continue
        key = shape(parts[2])
        if key and key not in known and not parts[2].lower().startswith("monthly check") and (today - day).days <= WORK_DAYS:
            seen.setdefault(key, {})[day] = parts[2]
    often = sorted((item for item in seen.items() if len(item[1]) >= REPEATS), key=lambda item: -len(item[1]))
    return ["\"%s\": on %d days, last %s (%s)" % (key, len(days), max(days), days[max(days)][:80]) for key, days in often]


# --- can a saved page be found again ----------------------------------------------------------------

def split_page(path):
    """(the text a search sees first, the rest, the page's own `queries:` phrases)."""
    text = read(path)
    head = re.match(r"---\s*\n(.*?)\n---\s*\n?", text, re.S)
    front = head.group(1) if head else ""
    block = re.search(r"^queries:[^\n]*\n((?:[ \t]*- [^\n]*\n?)+)", front + "\n", re.M)
    asks = []
    if block:
        front = front.replace(block.group(1).rstrip("\n"), "")
        asks = [a.strip().strip("\"'") for a in re.findall(r"^[ \t]*- (.*)$", block.group(1), re.M)]
    body = text[head.end():] if head else text
    title = re.search(r"^# (.+)$", body, re.M)
    first = " ".join([path.stem, title.group(1) if title else "", re.sub(r"^\w+:", "", front, flags=re.M)])
    return set(words(first)), set(words(body)), [a for a in asks if a and not a.startswith("<")]


def hard_to_find():
    """`queries:` phrases whose own page is not among the first results of a plain word search."""
    pages = {p: split_page(p) for p in sorted(WIKI.rglob("*.md")) if p.name not in ("index.md", "README.md", "mistake-register.md")}
    found, asked = [], 0
    for page, (_, _, asks) in pages.items():
        for ask in asks:
            asked += 1
            wanted = set(words(ask))
            weight = {w: math.log(1 + len(pages) / (1 + sum(w in first or w in body for first, body, _ in pages.values()))) for w in wanted}
            score = {p: sum(weight[w] * (3 * (w in first) + (w in body)) for w in wanted) for p, (first, body, _) in pages.items()}
            place = 1 + sum(s > score[page] for p, s in score.items() if p != page)
            where = page.relative_to(VAULT).as_posix()
            if not score[page]:
                found.append("\"%s\" does not find %s: none of its words are on the page" % (ask, where))
            elif place > FIND_WITHIN:
                found.append("\"%s\" finds %s only at place %d" % (ask, where, place))
    return found, asked


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    wanted, total = sys.argv[1:] or ["mistakes", "work", "find"], 0
    for part in wanted:
        if part == "mistakes":
            title, found, advice = "MISTAKES THAT CAME BACK", mistakes(), ""
        elif part == "work":
            title, found = "REPEATED WORK", repeated_work(datetime.date.today())
            advice = "Worth a skill, a prompt page or a script? Write the owner's answer in vault-profile.md, Repeated work."
        elif part == "find":
            found, asked = hard_to_find()
            title = "HARD TO FIND AGAIN (%d phrases tried)" % asked
            advice = "Put the missing words in the page's title, summary or tags."
        else:
            print("Unknown part: %s. Use mistakes, work or find." % part)
            return 2
        total += len(found)
        print("%s: %d" % (title, len(found)))
        for line in found:
            print("  - " + line)
        if found and advice:
            print("  " + advice)
    print("\n" + ("Nothing to look at." if not total else "%d to look at. Nothing was changed." % total))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
