# Changelog: story_reel generator

## v3.0.0 (2026-12-12): story_reel3.py (v2 kept)
- Owner feedback after comparing with top AI accounts: stickman looked amateur, captions covered the action.
- Illustrated flat-cartoon characters (thick outlined limbs, faces with blinking eyes and emotive brows, hair styles, clothes, shoes), 1.28x size.
- Full-bleed illustrated sets with parallax: city at dusk (3 building layers, sun, clouds, street, lamps), office (window view, shelves, plant, desk), boardroom (screen chart, table).
- Small single-line captions at y=1345 (never over characters); fx band y 130–430 above the heads.
- No paid AI video (owner chose no spending).

## v2.1.0 (2026-12-12)
- Themes: paper (hand-drawn notebook, Permanent Marker captions with highlighter, 8 fps line jitter) and neon (synthwave glow); speech bubbles (Bangers); reaction zoom; meet/handshake action. v1 retired from production.

## v2.0.0 (2026-12-12): story_reel2.py (v1 kept)
- Stickman characters with 13 actions (walk/run in, talk, point, shrug, laugh, celebrate, sad, fall, think, wave, exit), sets (city/office/stage), props (drop/pop/fly/rain/spin), fx overlays (stamp + screen shake, counter, chart, title), kinetic word captions from Parakeet timings, flash + camera punch on cuts.
- Original synthesized SFX (sfx.py: whoosh, impact, pop, riser, ding, tick, glitch) placed on visual events; original music beds (music.py).
- Why: owner feedback ("boring presentation") + data (>50% 3-s skip, 9–31% avg watch).

## v1.1.0 (2026-12-11)
- Owner feedback "needs more animation": word-by-word kinetic text, an emoji icon per beat (bounce in + float), alternating slide/zoom/rise entrances, whip exits, a slow camera push per scene, accent wipe on every other cut, drifting background particles.
- Number scenes auto-size so long figures stay in the safe zone. Smaller "versus" layout so it doesn't collide with captions.

## v1.0.0 (2026-12-11)
- First generator: per-beat Kokoro voice → HyperFrames scenes (title/number/stamp/chart/versus/cta/list) → Parakeet word timings → pop captions → −14 LUFS master.
