# Taste: how to not make AI slop

The look comes from the brief, not the renderer. In an r/ClaudeAI comparison, HyperFrames and Remotion "pretty much gave the same result" once a step-by-step brief and a design kit were loaded. One user's 50 s Remotion launch video took ~100 prompts, and the first versions "looked like a powerpoint". Another user named pacing as the tell: constant easing, no tension and release, no sharp cuts.

## Process rules
1. **Brief with numbers.** Every adjective becomes a number: cuts per 10 s, mean shot length, type size, accent colour hex, hold time per card.
2. **Measure references, don't describe them.** `inspect_video.py ref.mp4 --scenes` (one analysed reference: 31 cuts in 54.7 s, so a 1.71 s mean shot). Agents default to slower, more even pacing than the reference.
3. **Lock the voiceover first.** Every cut is timed to its words.
4. **Storyboard to word timings**, then build **one style frame at final quality** and get it approved before building the rest.
5. **Scene spec before code:** for each graphic, what the viewer should understand, which visible action shows it, how long the finished state holds (≈1 s per 3 words to read), and what counts as failure.
6. **Separate building from checking.** A critic pass (or a fresh sub-agent) roasts the render with timecodes; then Kiara watches. Fix → re-render, 3 loops max.
7. **Break the work into observable decisions** (word boundaries, shot size, caption timing, asset placement). "Make it funny/viral" fails.

## Defaults to ban by name (what agents add unprompted)
- Stacked lines of text fading in one by one
- Flat static backgrounds that only change on cuts
- Blur-and-lift on every exit; the same ease on everything; `linear` anything
- Punch-in or screen shake on every "important" moment
- Sheens, drop shadows, 3D tilts on every scene
- A whoosh/riser on every cut (about 8 effects in 18 s reads as designed, about 20 reads as generic)
- Two new things revealed at once (the eye can only follow one)
- Labelling an action ("Content updated") instead of showing it happen

## Craft defaults that work
- Ease-out-cubic for single reveals, ease-in-out for continuous moves; fast in (0.2–0.3 s), hold, hard cut.
- Grow each scene from the last (reuse objects/layout/camera) rather than cutting to a fresh blank frame.
- Put UI and product shots inside real context (a phone, a hand, a desk), not floating on a blank page.
- Keep a laugh or reaction after a punchline: the reaction *is* the beat.
- Music ducks −12 to −15 dB under speech and ramps out before the end card. Let Kiara choose between 2 contrasting beds; Claude can only measure, not hear.
- Assert fonts loaded (`document.fonts.check(...)`): a failed web font silently ships as near-Arial.

## TASTE log (Kiara's personal rules)
Lives in the Project as `claude/reels/TASTE.md`. Only add lines from **rejected renders**, with date + what was wrong + the rule. Read it at the start of every video. It's a quality floor, not a house style.
