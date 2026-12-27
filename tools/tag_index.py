#!/usr/bin/env python3
"""Rebuild the "Tags" section at the end of wiki/index.md from the pages' own `tags:` lines.

    python tools/tag_index.py            write the section
    python tools/tag_index.py --check    change nothing; exit 1 if the section is out of date

Only the text between the two tag-index markers is written. A tag is listed when two or more pages
share it.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

WIKI = Path(__file__).resolve().parents[1] / "wiki"
INDEX = WIKI / "index.md"
START, END = "<!-- tag-index:start -->", "<!-- tag-index:end -->"
MIN_PAGES = 2


def page_tags(text):
    head = re.match(r"---\s*\n(.*?)\n---", text, re.S)
    if not head:
        return []
    one_line = re.search(r"^tags:[ \t]*\[(.*?)\]", head.group(1), re.M | re.S)
    if one_line:
        found = one_line.group(1).split(",")
    else:
        block = re.search(r"^tags:[ \t]*\n((?:[ \t]*- .*(?:\n|$))+)", head.group(1), re.M)
        found = [x.strip()[1:] for x in block.group(1).splitlines()] if block else []
    return sorted({t.strip().strip("\"'").lower() for t in found if t.strip() and "<" not in t})


def build():
    tags = defaultdict(list)
    for p in sorted(WIKI.rglob("*.md")):
        if p.name not in ("index.md", "README.md"):
            for tag in page_tags(p.read_text(encoding="utf-8-sig", errors="replace")):
                tags[tag].append("[%s](%s)" % (p.stem, p.relative_to(WIKI).as_posix()))
    lines = ["- **%s**: %s" % (tag, ", ".join(pages)) for tag, pages in sorted(tags.items()) if len(pages) >= MIN_PAGES]
    return "\n".join([START, "*Made by `tools/tag_index.py`. Don't edit by hand.*", ""]
                     + (lines or ["*(no tag is shared by two pages yet)*"]) + [END])


def main():
    text = INDEX.read_text(encoding="utf-8")
    new = build()
    if START in text and END in text:
        updated = text[: text.index(START)] + new + text[text.index(END) + len(END):]
    else:
        updated = text.rstrip() + "\n\n## Tags\n" + new + "\n"
    if updated == text:
        return print("tag index is up to date")
    if "--check" in sys.argv:
        sys.exit("tag index is out of date: run python tools/tag_index.py")
    with open(INDEX, "w", encoding="utf-8", newline="\n") as f:
        f.write(updated)
    print("tag index rebuilt")


if __name__ == "__main__":
    main()
