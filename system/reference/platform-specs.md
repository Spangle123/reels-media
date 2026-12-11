# Platform specs (checked 2026-12-11 — limits change; re-check if a number matters)

## Export (one master works for Reels, TikTok, Shorts)
- 1080×1920, 9:16, 30 fps (keep source fps if 24/25/60), H.264 High, yuv420p, AAC 48 kHz 192 kbps, `+faststart`. CRF 18 — upload quality, not archive.
- Loudness: −14 LUFS integrated, true peak ≤ −1 dBTP (`finish.py` does two-pass loudnorm and prints the result).
- Cover: Reels let you pick a frame or upload one; TikTok picks from the video. Make frame 0 a strong hook anyway.

## Length
- Instagram: uploads can be long (reported up to 20 min, rolling out unevenly), but **Reels over 3 minutes aren't recommended to non-followers** — Instagram shows this warning itself. Buffer's analysis of 2.7M reels (Nov 2026): 90 s–3 min got the most reach. For discovery-first content, 7–45 s is still the safe default; test longer.
- TikTok: 10 min recorded in-app, up to 60 min uploaded.
- YouTube Shorts: up to 3 min.

## Safe zones on 1080×1920 (what the app UI covers)
- **All-platform clear box (use this by default):** x 120–888, y 288–1248; below y≈840 the right edge narrows to ~780 because TikTok's action rail widens (from the HyperFrames `check` rule).
- Instagram Reels: keep important content in ~1010×1280, starting 220 px from the top and ending 420 px above the bottom; the bottom band holds caption, handle and audio label; right rail holds like/comment/share. Put CTAs upper-middle, never at the bottom.
- TikTok: margins ≈ 108 px top, 320 px bottom, 60 px left, 120 px right; a long caption with hashtags can eat 250+ px of the bottom.
- `inspect_video.py --safezone` draws these on a frame for review.

## Captions (burned in)
- Many people watch muted: caption all speech, and the picture must carry the hook without sound.
- Nothing readable under ~28 px; titles larger than landscape (~1.35×); ~5 English words max per line for a claim — cut words, never shrink the font.
- `captions.py` default puts the caption block centre at y=1180 (inside the clear box, above the IG bottom band); use `--y 1000` if the lower frame is busy.

## Hook & pacing (vertical norms)
- Frame 0 = thumbnail + hook: face, the result, or one bold line already on screen. Never black, never a logo.
- Viewers decide in ~1 s. The change/question lands in the first beat; payoff before the swipe.
- Shots 1–2 s, new beat every 2–4 s; faster than landscape. A seamless loop (last frame → first) is a choice, not a default.
- Talking heads: punch-ins on emphasis, B-roll cut on the sentence, never cover the face with a card.
