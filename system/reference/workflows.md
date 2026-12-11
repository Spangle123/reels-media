# Workflows (copy-paste runnable)

All commands assume: `S=<skill dir>/scripts`, `export PATH="$HOME/reels-tools/node_modules/.bin:$PATH"`, working in `~/reels/<slug>/`.
Each workflow ends with the same QA step (bottom of this file).

---
## A. Talking-head edit (raw footage → reel)
Proven by: Brooke Lacey (5-min phone take → 15 s ad, 8 cuts), Chris Alarcon (7 Shorts/week, "90–95% there"), Chris Lema, video-use.

1. **Inventory.** Put files in `raw/`. `ffprobe` each. Ask her: platform, target length (15/30/60 s), the one point, CTA, must-keep / must-cut moments.
2. **Transcribe.** `python3 $S/transcribe.py raw/take1.mov` → `raw/take1.words.json` + packed transcript (phrases split on ≥0.5 s silence, gaps shown). Cached: never re-transcribe unchanged footage.
3. **Write the cut list** (`edit/edl.tsv`) from the transcript. Pick best take per beat; structure e.g. HOOK → POINT → PROOF → CTA. Start/end on word times, pad 0.05 s before / 0.08 s after. Prefer gaps ≥0.4 s as cut points. Assign shot sizes for rhythm (alternate mid/close, `close` on punchlines).
   ```
   source	start	end	shot	label
   ../raw/take1.mov	12.31	15.02	mid	HOOK
   ../raw/take1.mov	40.10	46.88	close	POINT
   ```
4. **Show her the plan** — the rows as plain sentences + total runtime. Wait for OK.
5. **Render.** `python3 $S/cut.py edit/edl.tsv -o edit/cut.mp4` (landscape sources are face-cropped to 9:16; vertical phone footage just gets the punch-ins).
6. **Verify nothing got clipped:** `python3 $S/transcribe.py edit/cut.mp4` and compare text with the intended quotes (Alarcon's trick).
7. **Captions.** `python3 $S/captions.py raw/take1.words.json --edl edit/edl.tsv -o edit/cap.ass --style pop`
8. **Finish.** `python3 $S/finish.py edit/cut.mp4 --ass edit/cap.ass [--music bed.mp3 --music-db -20] -o edit/final.mp4`
9. QA, deliver.
Optional extras: B-roll/screenshots over talking segments (overlay with ffmpeg `overlay` + `setpts=PTS-STARTPTS+T/TB`, captions still last); grade with a gentle `eq=contrast=1.05:saturation=1.08` per segment.

## B. Faceless voiceover reel (script → video)
1. **Script** (she approves): hook line ≤ 8 words, one idea per line, 110–150 words per 45 s. Save `script.txt`, one beat per line.
2. **Voice.** `python3 $S/tts.py script.txt -o voice.wav --voice af_heart --speed 1.08` (her own recorded voice or ElevenLabs beats Kokoro for hero posts — offer it).
3. **Timing.** `python3 $S/transcribe.py voice.wav` → word times. Plan one visual per 1.5–3 s, landing on key words.
4. **Visuals**, any of:
   - Stills/photos/product shots → `shots.tsv` (image, seconds, move) → `python3 $S/kenburns.py shots.tsv -o broll.mp4`
   - Kinetic text / UI / brand motion → Workflow C, rendered at the voice's length.
   - Her own clips → workflow A's `cut.py` with `--no-face`.
   - AI-generated images (if she has a generator) for artwork; never let an image model render the text — put text in captions/HTML.
5. **Captions** `python3 $S/captions.py voice.words.json -o cap.ass --style pop` (or `clean` for aesthetic/educational).
6. **Finish** `python3 $S/finish.py broll.mp4 --voice voice.wav --ass cap.ass --music bed.mp3 -o final.mp4`

## C. Motion graphics / kinetic text
**HyperFrames** (HTML + GSAP, Apache-2.0, agents write HTML well):
```bash
cp -r <skill>/templates/hyperframes-vertical edit/hf && cd edit/hf
# edit index.html: copy, colours, timings (data-start/data-duration), GSAP tweens
hyperframes check            # lints the contract + safe zone
hyperframes render . -o ../motion.mp4      # ~20 s for 9 s at 1080x1920 here
```
Rules that bite: `class="clip"` + `data-start` + `data-duration` on every timed element; one paused timeline in `window.__timelines["main"]`; no timers/random/network (GSAP is bundled in `assets/`); fonts must be bundled or system. Full docs: `~/reels-tools/vendor/heygen-com_hyperframes/skills/hyperframes/SKILL.md` and `references/types/vertical.md`, `references/motion.md`, `references/captions.md`.

**Remotion** (React; free for individuals/≤3-person companies — source-available license):
```bash
cp -r <skill>/templates/remotion-vertical edit/rv && cd edit/rv && ln -s ~/reels-tools/node_modules node_modules
npx remotion render src/index.ts Reel ../motion.mp4 --browser-executable=/usr/bin/google-chrome --concurrency=2 \
   --props='{"lines":["Hook here.","Beat two.","Beat three.","Follow for more"],"accent":"#ff2d55","bg":"#0d0d0f"}'
```
Official agent rules: `~/reels-tools/vendor/remotion-dev_skills/skills/` (remotion-best-practices, remotion-captions, remotion-render).
Which one? Same result once the brief is good (r/ClaudeAI comparison). Default HyperFrames for text/UI motion; Remotion if data-driven/props batching or she wants React.

Anti-slop for motion: write a scene spec first (what the viewer should understand, which visible action shows it, how long it holds), approve ONE style frame at final quality before building the rest, cut hard between beats, vary easing (fast in, hold, cut). See `taste.md`.

## D. Repurpose a long video into clips
1. Transcribe the whole thing. 2. Pick 3–5 self-contained 20–60 s moments: each must open on a hook sentence that works without context and end on a payoff. List them with timestamps + proposed hook text overlay. 3. She picks. 4. Each becomes an EDL → workflow A (tighten pauses, punch-ins, captions). Downloading from YouTube etc. needs `yt-dlp` and is usually blocked here — ask her to attach the file. Only use footage she has rights to.

## E. Batch variants & trial reels
Pattern from a founder doing 200+ posts/month: one folder per format, one recipe file Claude follows every time, ~6 vertical versions per folder (shuffle clip order, swap hooks from `hooks.txt`), test as Instagram **trial reels** (shown to non-followers), repost winners to the main grid. Implement as: `recipe.md` + `hooks.txt` + loop over EDL variants with `cut.py`/`captions.py`/`finish.py`. Name outputs `<format>_v<N>_<hookslug>.mp4`. Scheduling: Postiz connector (supports Reels incl. trial reels, TikTok) — needs her account.

## Style analysis of a reference reel
`python3 $S/inspect_video.py ref.mp4 --scenes` → cut count & mean shot length; `inspect_video.py ref.mp4 -o ref_sheet.jpg --n 16` → look. Put the numbers in the brief (agents default to slower, more even pacing than the reference).

---
## QA before showing her anything
1. `python3 $S/inspect_video.py edit/final.mp4 -o edit/sheet.jpg --n 12` → Read it: faces framed, captions readable, no black/flash frames.
2. `python3 $S/inspect_video.py edit/final.mp4 --at 0 --safezone -o edit/f0.jpg` → frame 0 is a hook, everything important inside the green box.
3. Check `ffprobe` duration/size = 1080×1920, 30 fps, h264/aac; loudness line from finish.py ≈ −14 LUFS.
4. Max 3 fix-and-re-render loops, then show her with the open issues named.
