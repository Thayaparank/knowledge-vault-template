"""Regression test for video-capture.py's transcript header (read-only on the repo; writes only to a temp dir).

  python -X utf8 test_video_capture.py      -> prints PASS lines, exit 0; any failure raises and exits 1

Bug (2026-11-25): the header always said "YouTube auto-captions ... uncorrected ASR", even for a channel's
uploaded subtitles. The label must follow the info JSON: a track listed under "subtitles" is uploaded;
anything else, including no info JSON, keeps the ASR warning.
"""
import importlib.util
import os
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("video_capture", os.path.join(HERE, "video-capture.py"))
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)

VTT = "WEBVTT\nKind: captions\nLanguage: ta\n\n00:00:00.000 --> 00:00:01.000\nhello\n\n00:00:02.000 --> 00:00:03.000\nworld\n"


def header(lang, info):
    with tempfile.TemporaryDirectory() as d:
        cap = os.path.join(d, "abc.%s.vtt" % lang)
        with open(cap, "w", encoding="utf-8") as f:
            f.write(VTT)
        path, n, words, last = vc.write_transcript(cap, info, d)
        assert (n, words, last) == (2, 2, 2), (n, words, last)
        with open(path, encoding="utf-8") as f:
            return f.read().split("\n")[3:5]


def check(name, lines, must, must_not):
    text = "\n".join(lines)
    assert must in text, (name, text)
    assert must_not not in text, (name, text)
    print("PASS", name)


check("uploaded track -> uploaded label",
      header("ta", {"subtitles": {"ta": []}, "automatic_captions": {"ta-orig": []}}),
      "--write-subs --sub-langs ta", "uncorrected ASR")
check("auto track -> ASR warning",
      header("ta-orig", {"subtitles": {"ta": []}, "automatic_captions": {"ta-orig": []}}),
      "--write-auto-subs --sub-langs ta-orig", "uploaded")
check("no info JSON -> ASR warning",
      header("en-orig", {}),
      "uncorrected ASR", "uploaded")
