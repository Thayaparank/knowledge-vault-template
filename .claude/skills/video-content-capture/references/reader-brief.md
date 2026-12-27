# Reader brief: one video, delegated digest (template)

Copy everything below the line into the subagent prompt. Fill every `<...>`; delete a bracketed
optional block when it does not apply. One video per subagent. The main session still runs the
review in SKILL.md step 4 and step 6; this brief does not replace it.

---

Write an audio + visual digest of one video. Captions and frames are already captured. Do NOT edit
any other vault file (no log.md, no index, no git).

VIDEO: "<exact title>", channel "<channel>", <watch URL or "local mp4, no URL">, <m:ss> (<seconds> s),
uploaded <YYYY-MM-DD or "unknown">, <views or "unknown"> views at capture. Spoken in <language>.
Local mp4: <path>.

LOCAL FOLDER (outside the vault): <folder>
- <transcript file>: <uploaded subtitles (track `<key>`) | auto-captions (`<key>`, speech recognition, names may be wrong) | local faster-whisper>, <lines> lines, <words> words, last cue <mm:ss>
- frames\: <kept> held-scene frames, <floor> s floor, <segments> segments; frames\sheets\: <sheets> contact sheets (timestamps burned in)
- <id>.info.json: read the `description` field for links, chapters and sources

STEPS
1. Read the transcript in full. <If not English: translate meaning to English as you go; use the screens to confirm names and numbers.>
2. Open EVERY contact sheet in frames\sheets\ with the Read tool (they are images). Open the full-res
   frame from frames\ for every screen whose text matters: diagrams, terminals, settings, prompts,
   tables, price or spec cards, charts, end cards. Two rules:
   (a) never write "unreadable" or "too small to read" unless you opened the full-res frame AND a
       neighbouring frame and it is still illegible; name the frames you tried;
   (b) when you summarise a card or table, include every row and every line, not only the
       highlighted ones.
   A card that animates in: the kept frame is the last before the cut; if it is partial, open the
   neighbouring frames. Every number must come from a screen or be marked "said in audio, not shown".
3. Vault context (read-only): <files to read, e.g. an earlier digest on the same topic>. Search
   wiki/ for <channel, tool and topic names>. Owner facts that bear on the verdict: <e.g. hardware,
   current tools, plans>.
4. Write the digest to <vault>/outputs/videos/<YYYY-MM-DD>-<subject>-<channel>-video-digest.md
   from <skill folder>/references/digest-template.md:
   - front matter date <YYYY-MM-DD>, produced_by: <actor token>
   - Sources block with the numbers above; Review line "pending main-session review"; link
     <related vault notes>
   - Verdict: one short paragraph measured against the vault (adopt / harvest the idea / park / skip),
     naming vault pages by relative link
   - Timestamped walkthrough in English, paraphrased; one row per topic change, every 30-90 s, first
     row near 00:00, last row within 90 s of the end, no gap over 90 s; mark sponsor/promo segments
   - <Optional table, e.g. "Machines, prices and numbers shown": every item with timestamp and "screen" or "audio only">
   - On-screen content the audio does not carry
   - Key takeaways: 5-8 plain bullets
   Rules: at most three short direct quotes, each under 15 words. Never copy 10+ consecutive words
   from the transcript (titles excepted). No em dashes. Plain English, short sentences. Do not
   invent anything. Never copy an API key, token or password seen on screen; say one was visible.
5. Run: python -X utf8 "<skill folder>/references/check-digest.py" "<digest path>" "<transcript path>" <seconds>
   Fix any gap over 90 s, a late last row, copied runs or em dashes; re-run until it passes.
6. Report back (under 300 words): digest path, final check output, the verdict paragraph, the key
   names and numbers, the full-res frames you opened, and anything still unreadable with the frames
   you tried.
