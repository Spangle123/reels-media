# Operating system: how this account learns

Niche: **Billion-Dollar Mistakes**, true business stories as faceless animated reels.
Priority: sustainable revenue > 100K real followers > 1M organic views. Never invent analytics, never buy growth, label AI content.

## Daily loop (every morning, ~7:45 ET)
1. **Pull metrics** (Windsor, instagram connector) for every posted reel. Fill the 24h / 72h / 7d columns in `log/videos.csv` once each reel reaches that age, never earlier. Add `followers_at_check`.
2. **Review** `log/videos.csv` + `log/LEARNINGS.md`. Compare reels only at equal ages (24h vs 24h).
3. **Decide 3 slots:**
   - **Proven:** the best format so far by watch% × shares (baseline phase: the best-performing day-1 structure).
   - **Improved:** the same concept type, fixing the biggest measured weakness (e.g. high skip rate → new hook; low watch% → shorter).
   - **Experimental:** one new approach inside the niche (format, narration style, visuals, length, subtitle style, story structure).
   - Change **one main variable per slot** vs. its comparison reel, and write it in `variable_tested`.
4. **Produce**: fact-check (2+ sources each claim), write story JSON → `stories/`, render with `system/scripts/story_reel.py`, check with `inspect_video.py`, fix, then push the MP4 to `<date>/`.
5. **Publish** via Windsor `create_video_post` from the raw GitHub URL at ~11:30, 15:30 and 20:30 ET (`is_ai_generated: true`), per the approval rule in README.
6. **Log** a row per reel (creative characteristics + cost) and append lessons to `LEARNINGS.md`.

## Production style (from 2026-12-12 evening): v3 flat cartoon (`story_reel3.py`), posting paused until Kiara approves a sample

## Production style (from 2026-12-12)
- **Animated only.** v1 slide style is retired (Kiara: "plain and boring"; data: 52–63% 3-s skip vs 31% for the stickman reel).
- Engine: `system/scripts/story_reel2.py`. Rotate **themes** as the visual experiment variable: `night` (cinematic stickman), `paper` (hand-drawn notebook doodle), `neon` (synthwave glow). Use speech bubbles (reactions/numbers only, never invented quotes of real people), reaction zooms, meet/handshake, props, stamps, counters.
- Every scene needs visible character action plus something moving; no beat over ~4 s without a new visual.

## Decision rules
- **Primary score** = watch_pct_24h (avg watch ÷ length) × (1 + 10 × (shares+saves)/reach). Skip rate is the hook diagnostic.
- Don't drop a format after one weak reel: needs **3 reels below the account median at the same age**.
- Promote a change into the code (`system/`) only after it wins **2 of 3** tests; bump `system/VERSION`, note it in `system/CHANGELOG.md`, keep the old version in git history.
- Under ~1,000 views per reel, results are noise; treat them as directional only.
- Revenue beats views: from ~1K followers, prefer formats that drive saves/profile visits (product intent) over pure views.

## Metric limits (be honest)
- Instagram's API gives no per-reel completion curve; **watch_pct = avg watch time ÷ length** is the proxy.
- Followers gained per reel isn't available for Reels (`media_follows` isn't supported). Use the daily follower delta; Instagram only gives it once the account has 100+ followers.
- Production cost: local tools are $0 per reel (Kokoro, Parakeet, HyperFrames, GitHub, Windsor current plan). The Claude subscription isn't attributed per reel.

## Experiment backlog (rotate through these)
Length 20–25 s vs 35–45 s · hook types: number-first, question, "nobody talks about", POV · narration: male vs female voice, faster speed · structure: twist at end, "would you take this deal?" interactive, part 1/2 cliffhanger, top-3 list · visuals: chart-heavy vs icon-heavy, real-company colour vs house style · captions: pop vs karaoke vs big centre words · loop ending (last frame → first line).

## Update 2026-12-14
- Main format: "What if…" money/business series on the v3 cartoon engine, 2 a day (07:45 and 15:30 ET), ~18–20 s.
- Next single-variable tests: length (≤18 s), personal-finance vs big-number topics, a "Part 2" cliffhanger CTA aimed at follows.

## Update 2026-12-16 — Kiara: "always change if they don't perform well"
- Rule: a format that doesn't beat the best so far gets changed the next day. The baseline to beat is v3: 116–162 views, 32–41% 3-second skip, 40–64% watched, 0 shares/saves/follows.
- v4 (first used on #14, debt chain): the payoff is the first spoken line; a camera slam and shake in the first 0.4 s; constant slow camera push so no frame is still; voice speed 1.3; 4 beats, about 14 s; music 4 dB louder; the CTA asks for a share ("Send this to…") instead of a comment.
- If v4 doesn't beat the baseline, the next changes in order: a new visual style (kinetic text and big icons, no characters), reels of 8–11 s built to loop, a new topic angle, then faster cuts and a new beat.
- 2026-12-17: v4 lost to v3 (skip 43.7%). Switched to v5 kinetic text (kinetic.py). If v5 doesn't beat the best (#7: 162 views, 31.6% skip, 64% watched), the next change is 8–11 s loop-built reels, then a new topic angle.
- 2026-12-19: WINNER is cartoon + "would you take the deal?" dilemmas (#18 197 views / 79% watched). That's the main format now, as a numbered "DEAL #n" series. Next tests, one at a time: countdown timer overlay; a Canva AI 3D version once Kiara OKs it; 8–10 s loop builds.
- 2026-12-20: focus on friend/social "DEAL #n" dilemmas of about 10 s with "send this to …" CTAs (DEAL #3 got 12 shares). Avoid long math dilemmas. Testing a countdown timer.

## Update 2026-12-24: Kiara: "keep changing the STYLE until one works"
- The v3 cartoon look has plateaued (~110–200 views, 0 followers after 30 reels). From now on, every daily run uses a visual style that hasn't been tried yet, unless the last new style clearly beat the best (≥ 250 views, any follows, or 5+ shares).
- Rotation: Canva AI 3D render → Canva anime → Canva claymation → Canva cinematic → Canva storybook/felt puppets, plus local fallbacks in new styles (photo Ken Burns, split-screen price tags).
- Canva reels can't be downloaded or checked here (media.canva.com blocked), so they post only with Kiara's OK.
- First new style: Canva AI 3D Santa reel (VAHeqaobyI4) for 12-24 15:30, if Kiara approves it.
- 12-25: v6 split-screen price tags (lost, ~160 views). 12-26: v7 text-message story (lost badly, 74 and 16 views). 12-27: v8 game show doors (gameshow.py).
- Untried local styles left: bank-app balance ticking up, news-flash lower thirds (clearly hypothetical), photo Ken Burns. Canva styles still need Kiara's OK.
- Takeaway so far: styles with a big, colourful first frame (cartoon, game show) beat dark or text-heavy ones (chat). Keep the first frame bright with the offer in big text.
- 12-28: v8 game show lost (75 / 46 views, 84% skip). v9 bank-app balance (bankapp.py) today. Reach has fallen below ~120 views per reel for 3 days across styles, so the next tests should change length and pacing (6–8 s, offer as text at frame 0) and try Instagram's trial reels, not just the look.
- 12-29: v9 bank app got 9 and 0 views, a reach collapse (likely account-level). v10 receipt today: one normal reel and one trial reel, to compare distribution. If both stay under ~20 views, change no more styles until Kiara checks Account Status. Swapping looks won't fix a distribution block.
- 12-30: blocked. Control reel in the best-ever cartoon format. Plan: if the control also gets under ~20 views, pause new posts (no more styles) until Kiara checks Account Status / recommendations eligibility; one post a day at most until reach returns.
- 12-31: the control proved the cartoon format still gets reach (166 views, 87%). New rule: one cartoon baseline reel a day plus one new-style test, so every new style is compared with a same-day baseline. A new style "wins" only if it beats the same-day cartoon.
