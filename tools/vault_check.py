#!/usr/bin/env python3
"""Vault health check. Read-only: it reports, it never fixes.

    python tools/vault_check.py        exit 0 = clean, 1 = something to look at

FIX NOW   possible secrets, broken links, wiki pages missing from the index
RULES     file names, missing summary / tags / Related / Sources, long pages, project files
TIDY      long log lines, a log or index that should be split

A possible secret is reported by file and line only; its value is never printed.
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

VAULT = Path(__file__).resolve().parents[1]
PAGE_LINES, LOG_LINE, LOG_BYTES, INDEX_LINES = 200, 200, 50 * 1024, 400
PROJECT_PARTS = ("-status", "-decisions", "-changelog")
SECRETS = [
    ("private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("AWS key", r"\bAKIA[0-9A-Z]{16}\b"),
    ("GitHub token", r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})"),
    ("AI service key", r"\bsk-[A-Za-z0-9_-]{20,}"),
    ("Google key", r"\bAIza[0-9A-Za-z_-]{35}"),
    ("Slack token", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("password in a connection text", r"(?i)\b(password|pwd)\s*=\s*(?!<|\*|\.\.\.|\$|\{|%|[\w.]+\()[^\s;\"'`]{6,}"),
    ("password in a link", r"://[^/\s:@<]+:(?!<)[^/\s:@]{4,}@"),
]
TEXT_TYPES = {".md", ".txt", ".json", ".yml", ".yaml", ".env", ".ini", ".cfg", ".config", ".csv", ".sql", ".ps1", ".sh", ".py"}
SKIP_FOLDERS = {".git", "node_modules", "__pycache__", ".obsidian", ".venv", "venv"}


def rel(path):
    return path.relative_to(VAULT).as_posix()


def files():
    for p in sorted(VAULT.rglob("*")):
        if p.is_file() and not SKIP_FOLDERS & set(p.relative_to(VAULT).parts[:-1]):
            yield p


def read(path):
    return path.read_text(encoding="utf-8-sig", errors="replace")


def without_code(text):
    """The same text with code blocks and `code` blanked, so an example link is not checked."""
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))
    text = re.sub(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", blank, text, flags=re.M | re.S)
    return re.sub(r"`[^`\n]*`", blank, text)


def links(path, text):
    """(line number, target text, target path) for each link to a local file."""
    for m in re.finditer(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)", without_code(text)):
        target = unquote(m.group(1).split("#")[0])
        if target and "<" not in target and not re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            yield text.count("\n", 0, m.start()) + 1, target, (path.parent / target).resolve()


def check():
    now, rules, tidy = [], [], []
    pages = {}
    for p in files():
        if p.suffix.lower() not in TEXT_TYPES and not p.name.startswith(".env"):
            continue
        text = read(p)
        if not rel(p).startswith(("tools/", ".claude/skills/")):  # those hold patterns and test samples
            for n, line in enumerate(text.splitlines(), 1):
                for kind, pattern in SECRETS:
                    if re.search(pattern, line):
                        now.append("possible secret (%s): %s:%d" % (kind, rel(p), n))
        if p.suffix.lower() == ".md":
            pages[p] = text

    # raw/ is evidence and templates/ are blanks, so their links are not checked
    for p, text in pages.items():
        if rel(p).split("/")[0] not in ("raw", "templates"):
            for n, target, full in links(p, text):
                if not full.exists():
                    now.append("broken link: %s:%d -> %s" % (rel(p), n, target))

    wiki = VAULT / "wiki"
    listed = {full for p, t in pages.items() if p.name == "index.md" and wiki in p.parents for _, _, full in links(p, t)}
    names = {p.stem for p in pages if p.parent == wiki / "projects"}
    for p, text in pages.items():
        if wiki not in p.parents or p.name in ("index.md", "README.md"):
            continue
        where = rel(p)
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", p.stem):
            rules.append("file name is not kebab-case: %s" % where)
        part = next((x for x in PROJECT_PARTS if p.stem.endswith(x)), None) if p.parent == wiki / "projects" else None
        if part:
            hub = p.stem[: -len(part)]
            if part == "-status":
                count = len(re.findall(r"^#+ .*RESUME HERE", text, re.M))
                if count != 1:
                    rules.append("%s 'RESUME HERE' heading, should be one: %s" % (count or "no", where))
                for other in PROJECT_PARTS[1:]:
                    if hub + other not in names:
                        rules.append("project file missing: wiki/projects/%s%s.md" % (hub, other))
            if hub not in names:
                rules.append("no hub page wiki/projects/%s.md for %s" % (hub, where))
            continue
        if p.resolve() not in listed:
            now.append("not in the index: %s" % where)
        head = re.match(r"---\s*\n(.*?)\n---", text, re.S)
        for field in ("summary", "tags"):
            if not head or not re.search(r"^%s:[ \t]*(\S|\n[ \t]*- )" % field, head.group(1), re.M):
                rules.append("no %s: %s" % (field, where))
        if p.parent != wiki / "projects":
            for heading in ("Related", "Sources"):
                if not re.search(r"^## %s\b" % heading, text, re.M):
                    rules.append("no '## %s' section: %s" % (heading, where))
        if text.count("\n") > PAGE_LINES and p.name != "mistake-register.md":  # that one only grows
            rules.append("longer than %d lines, split it: %s" % (PAGE_LINES, where))

    log, index = VAULT / "log.md", wiki / "index.md"
    if log.exists():
        text = read(log)
        for n, line in enumerate(text.splitlines(), 1):
            if re.match(r"\d{4}-\d\d-\d\d \|", line) and len(line) > LOG_LINE:
                tidy.append("log line over %d characters: log.md:%d" % (LOG_LINE, n))
        if len(text.encode("utf-8")) > LOG_BYTES:
            tidy.append("log.md is over 50 KB: move the old lines to an archive file")
    if index.exists() and read(index).count("\n") > INDEX_LINES:
        tidy.append("wiki/index.md is over %d lines: split it by category" % INDEX_LINES)
    return [("FIX NOW", sorted(set(now))), ("RULES", rules), ("TIDY", tidy)]


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    total = 0
    for title, found in check():
        total += len(found)
        print("%s: %d" % (title, len(found)))
        for line in found:
            print("  - " + line)
    print("\n" + ("Clean." if not total else "%d to look at. Nothing was changed." % total))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
