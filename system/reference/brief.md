# Brief template (fill before any render; ask only for what's missing)

```markdown
# <slug> — brief
Platform: Reels / TikTok / Shorts / all          Length: __ s            Aspect: 9:16 1080x1920
Goal / ending: (follow / link in bio / buy / comment keyword "__")
Brand: (VIE, an app, personal…) palette #____ #____  font ______   logo? y/n
Voice: her own / Kokoro af_heart / ElevenLabs ____     Music: none / bed A vs B
Hook (frame 0 + first line, ≤8 words): "______"
Beats (one idea each, with seconds):
  1. HOOK  0–2 s  …
  2. …
  n. CTA   …
Pacing: mean shot __ s, cuts on words, punch-ins on: ______
Captions: pop / karaoke / clean / boxed — accent #____
Must keep: ______   Must cut: ______
Reference video(s): ______ (measured: __ cuts / __ s)
Banned for this one: (from TASTE.md + extras)
```

# Cut list (EDL) — `edit/edl.tsv`
Tab-separated; the file *is* the edit. Times in seconds of the source file.
```
source	start	end	shot	label
../raw/take1.mov	12.31	15.02	mid	HOOK
../raw/take2.mov	40.10	46.88	close	POINT
```
shot: wide | mid | close | a zoom number. Pad cuts 0.05 s before the first word and 0.08 s after the last.

# Project memory — `edit/project.md` (append each session)
```markdown
## Session N — YYYY-MM-DD
Strategy: one paragraph
Decisions: takes, cuts, styles and why
Feedback from Kiara: …  (rejections also go to claude/reels/TASTE.md)
Outstanding: …
```

# Prompt recipes Kiara can send
- "Make a reel from the clips I attached. 30 s, hook is '<line>', end on 'follow for part 2'. Show me the cut list first."
- "Faceless reel from this script, warm female voice, pop captions in #FFD400, 9 shots of my product photos."
- "Kinetic-text reel for <brand>: colours #…, 4 beats, 9 s, use HyperFrames."
- "Here's a reel I like (attached). Measure its pacing and make mine match."
- "Cut this 20-min video into 3 clips under 45 s with hooks. List the moments first."
- "Make 6 variants of this with the hooks in hooks.txt for trial reels."
