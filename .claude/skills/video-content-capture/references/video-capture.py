"""Video content capture: captions -> timestamped transcript .md, video -> held-scene frames + contact sheets.

Read-only on the inputs. Writes only inside --out.

  python video-capture.py --out <folder> [--video <file.mp4>] [--captions <file.vtt>] [--info <file.info.json>]
                          [--thr 12] [--hold 2] [--floor 10] [--overwrite]

Transcript: one "[mm:ss] text" line per new caption line (YouTube rolling auto-captions de-duplicated),
under a "#" header (title, channel, upload date, duration, URL, language, and the caption source: uploaded
subtitles when the track is in the info JSON's "subtitles", otherwise auto-captions with the ASR warning).

Frames: 1 sample per second. The picture is split into segments wherever the grayscale difference to the
previous second exceeds --thr. The LAST frame of every segment that held still for at least --hold seconds
is kept: slides, cards and screens that animate in are kept fully drawn, and handheld-camera jitter
(1-second segments) is dropped. Then any stretch longer than --floor seconds without a kept frame gets one
every --floor seconds, and the final frame is always kept. Frames are tiled 12 per contact sheet (4x3)
with the timestamp burned in.
"""
import argparse
import glob
import html
import json
import os
import re
import sys


def fmt(sec):
    return "%02d:%02d" % (sec // 60, sec % 60) if sec < 3600 else "%d:%02d:%02d" % (sec // 3600, sec % 3600 // 60, sec % 60)


# ---------------------------------------------------------------- transcript
def vtt_lines(path):
    ts_re = re.compile(r"^(\d\d):(\d\d):(\d\d)\.\d+\s+-->")
    tag_re = re.compile(r"<[^>]+>")
    out, recent, cur = [], [], 0
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.rstrip("\r\n")
            m = ts_re.match(line)
            if m:
                cur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
                continue
            if not line.strip() or "-->" in line or line.startswith(("WEBVTT", "Kind:", "Language:")):
                continue
            text = html.unescape(tag_re.sub("", line)).strip()
            if not text or text in recent:
                continue
            out.append((cur, text))
            recent = (recent + [text])[-3:]
    return out


def write_transcript(captions, info, out_dir):
    lines = vtt_lines(captions)
    lang = re.search(r"\.([\w-]+)\.vtt$", captions)
    lang = lang.group(1) if lang else "unknown"
    title = info.get("title") or os.path.basename(captions)
    vid = info.get("id") or ""
    up = info.get("upload_date") or ""
    up = "%s-%s-%s" % (up[:4], up[4:6], up[6:]) if len(up) == 8 else "unknown"
    # A track listed under the video's uploaded "subtitles" was written by the channel, not by ASR.
    # Anything else (including no info JSON) keeps the auto-caption warning.
    uploaded = lang in (info.get("subtitles") or {})
    if uploaded:
        how = ("--write-subs", "uploaded subtitles, written by the channel, not ASR)")
    else:
        how = ("--write-auto-subs", "YouTube auto-captions) - uncorrected ASR; names and terms may be misheard")
    header = [
        "# " + title,
        "# Channel: %s · uploaded %s · %s · %s views at capture" % (
            info.get("channel", "unknown"), up, info.get("duration_string", "?"), info.get("view_count", "?")),
        "# URL: " + (info.get("webpage_url") or ("https://www.youtube.com/watch?v=" + vid if vid else "unknown")),
        "# Captions: yt-dlp --js-runtimes node --skip-download %s --sub-langs %s --sub-format vtt" % (how[0], lang),
        "# Language: %s (%s" % (lang, how[1]),
        "",
    ]
    body = ["[%s] %s" % (fmt(t), x) for t, x in lines]
    name = re.sub(r"\.[\w-]+\.vtt$", "", os.path.basename(captions)) + ".transcript.md"
    path = os.path.join(out_dir, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(header + body) + "\n")
    words = sum(len(x.split()) for _, x in lines)
    return path, len(lines), words, (lines[-1][0] if lines else 0)


# ---------------------------------------------------------------- frames
def capture_frames(video, out_dir, thr, hold, floor):
    import cv2
    import numpy as np

    frames_dir = os.path.join(out_dir, "frames")
    sheet_dir = os.path.join(frames_dir, "sheets")
    os.makedirs(sheet_dir, exist_ok=True)
    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        sys.exit("cannot open video: " + video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    dur = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    def grab(sec):
        cap.set(cv2.CAP_PROP_POS_MSEC, sec * 1000)
        ok, frame = cap.read()
        return frame if ok else None

    # pass 1: segments of still picture
    segments, start, prev, last = [], 0, None, 0
    for sec in range(0, dur + 1):
        frame = grab(sec)
        if frame is None:
            break
        s = cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (160, 90)).astype(np.float32)
        if prev is not None and float(np.mean(np.abs(s - prev))) > thr:
            segments.append((start, sec - 1))
            start = sec
        prev, last = s, sec
    segments.append((start, last))

    chosen = sorted({end for a, end in segments if end - a + 1 >= hold} | {last})
    if floor:
        filled, cur = [], 0
        for c in chosen:
            while c - cur > floor:
                cur += floor
                filled.append(cur)
            filled.append(c)
            cur = c
        chosen = sorted(set(filled))

    # pass 2: write frames and sheets
    names = []
    for sec in chosen:
        frame = grab(sec)
        if frame is None:
            continue
        name = "%02dm%02ds.jpg" % (sec // 60, sec % 60)
        cv2.imwrite(os.path.join(frames_dir, name), frame, [cv2.IMWRITE_JPEG_QUALITY, 88])
        names.append((sec, name))
    cap.release()

    tw, per = 480, 12
    th = int(tw * h / w)
    for i in range(0, len(names), per):
        chunk = names[i:i + per]
        sheet = np.full((th * 3, tw * 4, 3), 255, np.uint8)
        for j, (sec, name) in enumerate(chunk):
            img = cv2.resize(cv2.imread(os.path.join(frames_dir, name)), (tw, th))
            cv2.rectangle(img, (0, 0), (92, 30), (0, 0, 0), -1)
            cv2.putText(img, fmt(sec), (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            r, c = divmod(j, 4)
            sheet[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = img
        a, b = chunk[0][0], chunk[-1][0]
        cv2.imwrite(os.path.join(sheet_dir, "sheet%02d_%s-%s.jpg" % (
            i // per + 1, fmt(a).replace(":", ""), fmt(b).replace(":", ""))), sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])

    t = [n[0] for n in names]
    gaps = [b - a for a, b in zip(t, t[1:])] or [0]
    return dict(size="%dx%d" % (w, h), duration=dur, segments=len(segments), frames=len(names),
                sheets=(len(names) + per - 1) // per, max_gap=max(gaps), first=t[0] if t else None,
                last=t[-1] if t else None, folder=frames_dir)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--video")
    ap.add_argument("--captions")
    ap.add_argument("--info")
    ap.add_argument("--thr", type=float, default=12.0)
    ap.add_argument("--hold", type=int, default=2)
    ap.add_argument("--floor", type=int, default=10)
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args()
    if not a.video and not a.captions:
        sys.exit("give --video and/or --captions")
    os.makedirs(a.out, exist_ok=True)

    info = {}
    if a.info:
        with open(a.info, encoding="utf-8") as f:
            info = json.load(f)

    if a.captions:
        p, n, words, end = write_transcript(a.captions, info, a.out)
        print("transcript: %s | cue lines %d | words %d | last cue %s" % (p, n, words, fmt(end)))

    if a.video:
        frames_dir = os.path.join(a.out, "frames")
        old = glob.glob(os.path.join(frames_dir, "*.jpg")) + glob.glob(os.path.join(frames_dir, "sheets", "*.jpg"))
        if old and not a.overwrite:
            sys.exit("frames already exist in %s - pass --overwrite to replace them" % frames_dir)
        for f in old:  # only this script's own output: *.jpg inside frames/ and frames/sheets/
            os.remove(f)
        r = capture_frames(a.video, a.out, a.thr, a.hold, a.floor)
        print("frames: {folder} | video {size} {duration}s | segments {segments} | kept {frames} | "
              "sheets {sheets} | max gap {max_gap}s | first {first}s last {last}s".format(**r))


if __name__ == "__main__":
    main()
