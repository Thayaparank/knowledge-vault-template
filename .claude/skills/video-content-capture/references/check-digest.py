"""Review check for a video digest (read-only).

  python check-digest.py <digest.md> <transcript.md> <duration_seconds>

Prints: walkthrough coverage (rows, first/last timestamp, largest gap, out-of-order rows), every run of
10+ consecutive words copied from the transcript, the section headings, and the em-dash count.
Pass bar: last row within ~90 s of the end, largest gap <= 90 s, no copied runs except titles.
"""
import re
import sys

digest_p, transcript_p, dur = sys.argv[1], sys.argv[2], int(sys.argv[3])
d = open(digest_p, encoding="utf-8").read()
t_lines = open(transcript_p, encoding="utf-8").read().split("\n")
t = " ".join(re.sub(r"^\[\d+:\d{2}(:\d{2})?\]\s*", "", x) for x in t_lines if not x.startswith("#"))


def words(s):
    return re.findall(r"[a-z0-9']+", s.lower())


sec = d.split("## Timestamped walkthrough", 1)[1].split("\n## ", 1)[0] if "## Timestamped walkthrough" in d else ""
times = [int(m.group(1)) * 60 + int(m.group(2)) for m in re.finditer(r"^\|\s*(\d{1,3}):(\d{2})", sec, re.M)]
gaps = [b - a for a, b in zip(times, times[1:])]
print("walkthrough rows:", len(times), "| first:", times[0] if times else None,
      "| last:", times[-1] if times else None, "| video end:", dur,
      "| max gap:", max(gaps) if gaps else None, "| out of order:", sum(1 for g in gaps if g < 0))

tw = words(t)
grams = set(tuple(tw[i:i + 10]) for i in range(len(tw) - 9))
dw = words(d)
hits, i = [], 0
while i < len(dw) - 9:
    if tuple(dw[i:i + 10]) in grams:
        j = i + 10
        while j < len(dw) and tuple(dw[j - 9:j + 1]) in grams:
            j += 1
        hits.append(" ".join(dw[i:j]))
        i = j
    else:
        i += 1
print("copied 10+ word runs:", len(hits))
for h in hits:
    print("  -", h[:160])
for h in re.findall(r"^## .+$", d, re.M):
    print("section:", h)
print("em-dashes:", d.count("—"))
