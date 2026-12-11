---
name: reels-studio
description: Make Instagram Reels, TikToks and YouTube Shorts (9:16 vertical video) — editing talking-head footage, faceless voiceover reels, kinetic-text/motion-graphics reels, captions, repurposing long videos into clips, batch variants. Use whenever Kiara asks to make, edit, caption or plan a short-form video.
---

# Reels Studio

A tested local pipeline + playbook for short-form vertical video. Built from what working creators report
(Brooke Lacey, Chris Alarcon, Craig Hewitt, Chris Lema, r/ClaudeAI threads, the video-use / HyperFrames / Remotion skills),
not from marketing pages. Research and sources: `reference/research.md`.

## 0. Cold start (every new session)
1. `bash <this skill>/setup.sh` — idempotent; installs into `~/reels-tools` (models, fonts, Remotion, HyperFrames). ~3–5 min first time, seconds after.
2. `export PATH="$HOME/reels-tools/node_modules/.bin:$PATH"`
3. Read the Project doc `claude/reels/TASTE.md` (if present) — Kiara's accumulated style rules from rejected renders. Apply them.
4. Work in `~/reels/<slug>/` (sources untouched; outputs in `edit/`). Append decisions to `edit/project.md`.

## 1. Pick the workflow (details: `reference/workflows.md`)
| She has / wants | Workflow | Engine |
|---|---|---|
| Raw footage of herself talking | **A. Talking-head edit** | transcribe → EDL → cut.py → captions → finish |
| An idea/script, no footage | **B. Faceless voiceover** | tts.py → transcribe → visuals (stills/kenburns, HyperFrames, Remotion) → captions → finish |
| Text/brand/product animation | **C. Motion graphics** | HyperFrames template (HTML+GSAP) or Remotion template |
| A long video/podcast | **D. Repurpose to clips** | transcribe → pick 20–60 s moments → workflow A per clip |
| Many versions to test | **E. Batch variants / trial reels** | one recipe file, N hooks × clip orders, then schedule (Postiz) |
| A reference reel to copy | style analysis | `inspect_video.py --scenes` + contact sheet → numbers into the brief |

## 2. Always (hard rules — these are what make or break it)
- **Brief first, numbers not adjectives.** Platform, goal/CTA, length, voice, hook line, pacing (cuts/sec). Template: `reference/brief.md`. "Make it funny" fails; observable decisions work.
- **Confirm the plan in plain English before rendering** (cut list / storyboard). Renders are cheap, review time is not.
- **Claude can't watch or listen.** It reads transcripts and still frames. Use `inspect_video.py` (contact sheet, exact frames, `--safezone`) before showing anything; report loudness numbers, don't claim "it sounds good".
- **Frame 0 = thumbnail = hook.** Never black, never a logo. Payoff before the swipe.
- **Safe zone:** text/faces inside x 120–888, y 288–1248 on 1080×1920 (clear on Reels, TikTok and Shorts). Details: `reference/platform-specs.md`.
- **Cuts on word boundaries**, padded 30–200 ms; 30 ms audio fades at every cut; per-segment encode → lossless concat; **captions burned LAST**; master −14 LUFS / −1 dBTP. (All baked into the scripts.)
- **The EDL/TSV is the edit.** Fix a bad cut by editing one row, not by re-prompting.
- **Avoid the AI-slop defaults** (`reference/taste.md`): stacked fading text lines, constant easing, blur-lift on every exit, shake on every beat, SFX on every cut.
- One full render per request; check stills first.
- When she rejects something, add a dated line to `claude/reels/TASTE.md` in the Project.

## 3. Scripts (`scripts/`, all `--help`-documented, tested 2026-12-11)
| Script | Does |
|---|---|
| `transcribe.py IN` | local word-level ASR (Parakeet TDT, ~10× realtime on CPU) → `IN.words.json` + packed transcript |
| `tts.py script.txt -o voice.wav` | local Kokoro voiceover (free; `--voice af_heart`, `--speed 1.08`, `--list`) |
| `cut.py edl.tsv -o cut.mp4` | renders cut list to 1080×1920, face-centred crop, punch-ins (wide/mid/close) |
| `captions.py words.json -o cap.ass` | styled captions: `pop` (default), `karaoke`, `clean`, `boxed`; `--edl` remaps to cut timeline |
| `kenburns.py shots.tsv -o broll.mp4` | stills → moving 9:16 B-roll |
| `finish.py v.mp4 --ass cap.ass [--voice] [--music]` | burns captions, ducks music, loudness-masters, reports LUFS |
| `inspect_video.py v.mp4` | contact sheet / exact frames / safe-zone overlay / scene-cut pacing |
Templates: `templates/hyperframes-vertical/` (HTML+GSAP), `templates/remotion-vertical/` (React). Render commands in `reference/workflows.md`.

## 4. Deliver
Send `final.mp4` (SendUserFile) + a one-line caption suggestion + 3–5 hashtags if asked. Offer a version 2 with a different hook rather than polishing forever.
Posting/scheduling needs a connector (Postiz or HyperFrames are in Claude's connector directory) — Claude can't post to Instagram/TikTok by itself.
