# Learnings log (newest first)

## 2026-12-12 12:35: first v2 signal (early, not age-matched)
- Reel 4 (v2 stickman, 20.6 s) at ~4.4 h: **142 views, reach 118, avg watch 10.0 s (49% of length), 3-s skip 30.5%, 1 like**, already more views than reel 1 (v1) had at 18 h.
- v1 at a later age: reel 1 116 views, 31% watch, 52% skip; reel 2 57 views, 63% skip.
- Directional only (n=1 per style, different ages), but skip rate fell ~20 points and watch % rose sharply with the cartoon style + shorter length. Confirm at 24 h before promoting.

## 2026-12-12: first real data (early, not yet age-matched)
- **Evidence** (Windsor, read 07:48 ET; reel 1 at ~18 h, reel 2 at ~11 h):
  - Reel 1 (Netflix, 38.6 s, no music): 116 views, reach 103, avg watch 12.0 s (31%), 3-s skip rate 52.4%, 0 likes/comments/shares/saves.
  - Reel 2 (Kodak, 42.2 s, music + cover): 37 views, reach 37, avg watch 3.8 s (9%), skip rate 52.8%, 0 engagement.
- **Read:** more than half of viewers swipe away in the first 3 seconds on both reels → the hook/first frame is the main problem; viewers who stay leave well before the payoff → too long, too slow. Matches Kiara's feedback ("boring presentation"). n=2 and tiny samples, so directional only.
- **Decision:** switch production to **v2 stickman cartoon** style (characters act the story, kinetic captions, SFX, 20–25 s). Today's 3 slots test hooks inside v2: claim hook (Excite), number-first (Ron Wayne), question (Yahoo).
- **Ops finding:** Windsor cannot read Instagram DMs (missing messaging permission) → the waitlist CTA moves to "comment PLAYBOOK".

## 2026-12-11: baseline batch
- **Evidence: none yet.** Reel 1 posted 18:34 ET to an account with 0 followers. Reels 2–3 queued. No metrics exist, so nothing is concluded.
- **Owner feedback (qualitative, not data):** v1.0 lacked motion → v1.1 added word-by-word text, emoji icons, whip/zoom transitions, a camera push and particles. Also: attention spans are short, so the next batch tests 20–30 s.
- **Open hypotheses to test:**
  1. 20–30 s beats 38–50 s on watch% without losing shares.
  2. Number-first hooks ("$50M…") hold better than claim hooks.
  3. A question CTA ("would you have bought it?") drives comments.

## 2026-12-13 — pivot to "What if…" + v3 cartoon engine
- Kiara approved the v3 illustrated-cartoon look over v2 stickmen and asked for more interesting "what if…" topics. What-if is now the main series.
- Bug fixed: fx text (big numbers/titles) sat inside the zoom camera, so zoom-in beats cropped it ("$1M IN 12 DAYS" clipped). fx layer now renders outside the camera in story_reel2.py (used by v3).
- Process: kill renders by exact PID, never `pgrep -f` pattern (it killed the batch runner).

## 2026-12-14 — first what-if numbers (cached Windsor, not age-matched for #8)
- #7 $1/second (v3, 19.4 s): 162 views, 31.6% 3-s skip, 12.4 s avg watch (~64%), 2 likes. Best views and watch time of any reel so far.
- #8 print money (v3, 24.1 s): 132 views in ~16 h, 36.8% skip, 8.9 s avg (~37%).
- Older v1 reels sit at 53–79% skip; v2 #4 at 30%. v3 + what-if holds the low skip rate and adds watch time.
- Still 0 followers and 0 comments/shares/saves on every reel. The comment CTA isn't landing yet; test a stronger reason to follow (series numbering, "Part 2" cliffhanger).
- Shorter is watched more fully: next test is #9 at 17.9 s.
- Render note: "fall" leaves the character on the ground for later beats; avoid it mid-story. TTS numbers like "eighteen twenty five" transcribe as "$18. 25"; say "eighteen hundred".

## 2026-12-15 snapshot
- Reels 1–8 show the exact same numbers as yesterday (#7 still 162 views). Either they stopped getting views after day 1–2 or Windsor's insight data isn't refreshing; treat the older numbers as possibly stale.
- #9 $1M/day (17.9 s): 130 views, 35.2% skip, 9.8 s avg (~55%), 2 likes. #10 coffee (20.8 s): 116 views at ~16 h, 41% skip, 8.3 s (~40%), 0 likes.
- Ranking holds: big-number money what-ifs (#7, #9) beat personal-finance (#10) and history (#8). Still 0 followers/comments/shares/saves.
- Today's test: #11 opens with a choice question ("$1M or a penny doubled?") to try to get the first comments.
- Render notes: a white name-tag colour is unreadable on the white tag text; use a saturated colour.

## 2026-12-16 snapshot
- Reels 1–10 show identical numbers to yesterday again. Every reel seems to stop at roughly 110–160 views after its first day (Instagram's first test batch to non-followers), or Windsor's insights aren't refreshing after day 1. Treat older numbers as possibly stale.
- #11 penny (17.1 s, choice-question hook): 142 views, 40% skip, 9.3 s avg (~54%), 2 likes, 0 comments. The A-or-B question did NOT produce comments.
- #12 trillion stack (18.6 s): 140 views at ~16 h, 40% skip, 7.8 s avg (~42%).
- Every v3 reel lands in the 116–162 view band with 32–41% skip. The format is steady but nothing has broken out of the first batch; still 0 followers, 0 comments, 0 shares, 0 saves.
- What would move it: more shares and saves (rewatchable or useful facts), stronger first-second visuals, and real trending audio added in the app (we can't do that through the API).
- Render note: the × character renders poorly in stamps; use "21X".

## 2026-12-17 — v4 did not beat v3, so the visual style changes (v5 kinetic text)
- #14 v4 debt chain (payoff-first, slam at 0 s, 14.7 s, share CTA): 130 views at ~16 h, 43.7% 3-s skip (worse), 7.0 s avg (~47%), 1 like, 0 shares. The faster pacing and share CTA didn't help; the skip rate got worse.
- #13 $100,000 bill (v3): 132 views, 39.3% skip, 8.4 s (~43%).
- Older reels haven't changed for 3 days, so the numbers stop after about a day.
- Conclusion: the cartoon characters themselves may be the drag (they read as "kids' cartoon" in the first frame). Today's change: v5 kinetic-text engine (system/scripts/kinetic.py) with full-screen colour cards, a giant emoji, a huge Bangers headline and big stroked captions, and no characters. Also tested: 10–13 s length.
- Engine fix: ASR writes "four cents" as "$0.4 cents"; kinetic.py rewrites it to "4 cents".

## 2026-12-18 — v5 kinetic text lost badly, so back to the cartoon look with a new format (dilemmas)
- #15 last penny (kinetic): 75 views, 56.5% 3-s skip, 5.4 s avg. #16 bill cost (kinetic, 10.4 s): 148 views, 53.4% skip, 4.8 s avg. The worst skip rates since v1. Text-only cards don't hold people.
- Ranking of looks so far by 3-s skip: v3 cartoon (32–41%) > v4 punch cartoon (43%) > v5 kinetic (53–57%).
- Kiara's reference (a top AI account): a 3D-animated second-person dilemma ("Imagine a dead man offers you $400B…") with an on-screen countdown. Today's change: dilemma format ("would you take the deal?") on the v3 cartoon look.
- Canva connector: create-video (H3 Max, 3D render style) works and made a 15 s test ("$10M but never use a phone again"), but the workspace still can't download from media.canva.com, so it can't be checked or captioned. It won't be posted unseen; it waits for Kiara's OK.
- Still 0 followers, comments, shares and saves.

## 2026-12-19 — the DILEMMA format wins (first clear winner)
- #18 "$50K now or $1K/week?" (cartoon dilemma, 12.4 s): 197 views at ~16 h (best ever), 37% skip, 9.8 s avg = 79% watched, 3 likes. Views > reach (197 vs 129), so people rewatched.
- #17 "$1M to live in your car" (10.7 s): 170 views (2nd best ever), 37.9% skip, 7.5 s = 70% watched.
- Both beat the old best (#7: 162 views, 64% watched). Watch-through is the big jump: personal choices hold people to the end.
- #15 kinetic penny grew to 111 views but skip rose to 68%; kinetic stays retired.
- Still 0 followers, comments, shares and saves; the "YES or NO 👇" ask hasn't produced a comment yet.
- Keep: cartoon + dilemma, ≤ 15 s. Today's single new variable: a numbered series ("DEAL #3", "DEAL #4") plus "Follow for a new deal every day", aimed at follows.

## 2026-12-20 — first SHARES (friend dilemmas get shared)
- DEAL #3 "you get $500K, your best friend gets $2M, or nobody gets anything" (10.1 s): 190 views, 12 SHARES (the first shares on the account), 2 likes, 77% watched, 44% 3-s skip. People sent it to the friend it's about.
- DEAL #4 "$10K/month for life or $2M today" (15.6 s, math-heavy): 141 views at ~16 h, 48.7% skip, 47% watched. Long math dilemmas are weaker.
- #18 "$50K or $1K/week" now 200 views (still best views); #17 174.
- Rule: short (≈10 s) SOCIAL dilemmas involving a friend, with a "send this to them" CTA, drive shares, and shares are what spread reels. Keep numbering. Still 0 followers.
- Today's single new variable: a countdown timer pill (top centre, counts 00:10 → 00:00), from Kiara's reference reel. Engine: story_reel2.py --timer N (passes through story_reel3.py).

## 2026-12-21 — countdown timer didn't help, dropped
- DEAL #5 "best friend gets $1M but you never talk again" (timer, 10.4 s): 158 views, 44.6% skip, 6.0 s avg (58%), 1 share, 2 likes.
- DEAL #6 "$250K but friends see your search history" (timer, 11.4 s): 129 views at ~16 h, 52.3% skip, 5.2 s (46%).
- Both lost to DEAL #3 (190 views, 77% watched, 12 shares) and #18 (200 views, 79%). The timer pill (top centre) may add clutter, or these topics were weaker (sad friend loss, embarrassment). The timer is dropped; the engine keeps --timer as an option.
- Older reels have flatlined since day 1 (Instagram's first test batch only). Breaking out needs a reel that gets shares fast.
- Today's single new variable: high-stakes / dramatic dilemmas (dying billionaire, $2B for one night alone in a mansion; button that gives you $1M but a stranger loses $1M), no timer.

## 2026-12-22 — high stakes hold attention; friends drive shares
- DEAL #7 "dying billionaire, $2B, one night alone in his mansion" (11.2 s): 188 views, 35.4% skip, 8.7 s = 78% watched (ties the best retention), 1 like, 0 shares.
- DEAL #8 "button: you get $1M, a stranger loses $1M" (11.7 s): 159 views at ~16 h, 50.5% skip, 66% watched, 0 shares. The abstract moral dilemma hooks less.
- Pattern so far: concrete, vivid stakes (mansion, car, island) hold attention; a named friend in the deal (DEAL #3) gets shares. Today combines them: high stakes plus a friend ("bring one friend" / "switch lives with your best friend").

## 2026-12-23 — stakes + friend combo lost
- DEAL #9 "$10M, 30 days on an island, bring one friend" (11.3 s): 146 views, 35.8% skip, 70% watched, 0 shares.
- DEAL #10 "$100M to switch lives with your best friend forever" (11.7 s): 115 views at ~16 h, 58% skip, 37% watched. The premise is too abstract and takes too long to grasp.
- Mixing the two winners didn't add up. Back to the single best recipes. Today is an A/B across the two reels:
  - DEAL #11: an interactive share mechanic ("you both get $1M only if you BOTH say yes without talking; send this to them and see what they say"). The answer needs the friend, so viewers have a real reason to share.
  - DEAL #12: the #18 recipe ($1M now or $1K/day for 3 years) cut to 9 s and built to loop.
- Reminder: every reel plateaus at ~110–200 views after day 1. Only shares have ever pushed past the first batch (DEAL #3). Still 0 followers.

## 2026-12-24 — the 9 s A-or-B choice wins on watch time
- DEAL #12 "$1M now or $1K/day for 3 years" (9.2 s): 197 views at ~16 h, 82% watched (highest yet), views > reach (197 vs 122) so people rewatched and the loop works. Skip is 50%, so the opening frame is the weak spot.
- DEAL #11 "you both get $1M only if you BOTH say yes" (13.1 s): 160 views, 52% watched, only 1 share. The interactive share ask didn't pull shares the way DEAL #3 did.
- Best recipe now: short (9–10 s) A-or-B money choices with a math payoff that loops. Today's single new variable: a seasonal Christmas framing (Dec 24), on both reels.
- Still 0 followers after 30 reels; total shares 14. Views are capped by Instagram's first test batch (~110–200).

## 2026-12-25 — Christmas framing lost; new STYLE: v6 split-screen showdown
- DEAL #13 "$10K this Christmas or $1K every Christmas" (cartoon, 10.1 s): 148 views, 44.7% skip, 66% watched, 0 shares.
- DEAL #14 "Santa: $5K or $20/day" (cartoon backup, 10.2 s): 147 views, 56.3% skip, 59% watched. The Canva 3D version (VAHeqaobyI4) wasn't approved in time.
- Kiara (12-24): the cartoon style "sucks", so keep changing the STYLE until one works. The cartoon is retired as the main look.
- New today: v6 "showdown" (system/scripts/showdown.py, generated from kinetic.py by make_showdown.py). Two bold price-tag panels (A on top, B below) with a spinning VS badge. Each option pops as it's spoken, then the winner gets a WINNER tag, the loser dims and the total counts up. About 7.5 s, both prices readable at frame 0 (aimed at the 50% early skip). No cover image; frame 0 is the cover.
- Windsor no longer returns reel 1 (Blockbuster), so it may have been removed. To check.

## 2026-12-26 — v6 showdown didn't win; new STYLE: v7 text-message story
- DEAL #15 "$30K or $100/day" (v6 split-screen, 7.4 s): 166 views, 57.1% skip, 78% watched, 1 like.
- DEAL #16 "$50K or $100/week" (v6, 7.8 s): 161 views at ~16 h, 61.7% skip, 69% watched.
- Same plateau (~160 views) and a worse 3-s skip than the cartoon. Price tags alone don't stop the scroll. Retired.
- New today: v7 chat-text story (system/scripts/chat.py, generated from kinetic.py by make_chat.py). A dark phone chat with "Unknown Number"; the offer arrives as texts with typing dots; two voices (them = am_michael, me = af_heart); big YES/NO buttons at the end. A familiar "fake text story" reel format, with no real app branding.

## 2026-12-27 — v7 text-message story LOST badly; new STYLE: v8 game show
- DEAL #17 "$1M but never eat your favorite food" (v7 chat, 9.5 s): 74 views at 24 h (worst ever), 54% skip, 5.7 s watched.
- DEAL #18 "$500/day but wake at 4AM" (v7 chat): 16 views at ~17 h, 64% skip.
- The dark phone screen, with no big text in the first frame, didn't stop the scroll, and reach fell (possibly distribution dipping too). Retired.
- New today: v8 game show (system/scripts/gameshow.py). A purple stage with sweeping spotlights, a bulb marquee "DEAL #n", and two doors that swing open (door 1 hinges left, door 2 right) to show prizes with confetti. Host voice, big captions, DOOR 1 / DOOR 2 buttons. The first line states both options ("A hundred grand, or a shot at a million").

## 2026-12-28 — v8 game show LOST; new STYLE: v9 bank-app balance
- DEAL #19 "$100K or coin flip for $1M" (v8, 11.8 s): 75 views at 24 h, 84% skip (worst skip yet), 3.2 s watched.
- DEAL #20 "dream house you can't sell or $750K" (v8, 13.3 s): 46 views at ~17 h, 60% skip.
- DEAL #18 (v7 chat) grew late to 117 views but with 90% skip.
- Since 12-26 every reel is under ~120 views with skip rising (54–90%), whatever the style. Possible causes: reels too long or too slow to reach the offer (game show took ~3 s to say both options), or the account getting less reach. Style alone isn't the lever. Next ideas after v9: 6–8 s reels with the offer as on-screen text at frame 0, plus a trial reel to non-followers.
- New today: v9 bank-app balance (system/scripts/bankapp.py). A bright mint-to-blue banking screen (generic, no bank brand) with a push notification "+$2,000,000" at frame 0; the balance counts up; a red "Condition" banner (the catch) turns the header red; ACCEPT / DECLINE buttons.

## 2026-12-29 — v9 bank app: REACH COLLAPSE; new STYLE: v10 receipt printer
- DEAL #21 "$2M but your balance is public" (v9): 9 views at 24 h. DEAL #22 "$10K/month but never quit": 0 views at ~17 h.
- Earlier reels kept growing a little (DEAL #20: 46 to 102 views; DEAL #18: 16 to 117), but new reels now get almost no first push. Dropping from ~100 to 0–9 points to the account, not the style: possibly an Instagram restriction, the "not eligible for recommendations" status, or a flag on the fake bank-balance look. Asked Kiara to check Account Status in the Instagram app (we can't see it from here).
- New today: v10 receipt (system/scripts/receipt.py). Bright yellow, a giant "$1,000,000 / FOR YOU. ONE CATCH." from frame 0, a till receipt printing the catch in red, and an ACCEPT? stamp. 6–7 s.
- Test: DEAL #23 posted as a normal reel; DEAL #24 posts at 15:30 as a TRIAL reel (shown to non-followers, auto-shared if it does well) to see if trial reels get the reach normal ones don't.
- 12-29 15:30: the trial reel was REFUSED by Instagram (the account has too few followers for trial reels), so DEAL #24 went out as a normal reel. Trial reels aren't an option until the account has followers.

## 2026-12-30 — v10 receipt: still blocked; CONTROL test with the best-ever format
- DEAL #23 (v10 receipt, normal reel): 2 views at 24 h. DEAL #24 (v10; trial reel refused, posted normal): 0 views at ~17 h.
- DEAL #21: 10 views at ~48 h. DEAL #22: 4 views at ~40 h, 100% skip.
- Verdict: four reels in two styles got 0–10 views, so reach is blocked at the account level. More new styles prove nothing until that's fixed.
- Control today: DEAL #25 in the v3 cartoon A-or-B format (same as DEAL #12, which got 197 views). If it also gets about 0, the block is confirmed.
- No 15:30 post today, to avoid posting into a block (heavy posting into a restriction can make it worse).

## 2026-12-31 — CONTROL RESULT: reach is BACK with the cartoon format
- DEAL #25 (v3 cartoon A-or-B, control): 166 views at 24 h, 87% watched (8.8 of 10.0 s), 42% skip, 2 likes. That's close to the best ever (201 views / 82%).
- The receipt reels stayed at 3 and 1 views.
- So the 0–10-view reels weren't (only) an account block: the newest styles (bank-app UI, receipt) got almost no first push, while the cartoon format still gets 150–200. Possible reasons: the original cartoon characters are judged "original content", the UI/receipt mockups look like templated or low-effort content, or those reels were too short for Instagram to test (5.8–8.5 s).
- Plan: keep the cartoon A-or-B as the BASELINE every day (one slot) and test one new style in the other slot. Today: v11 news-flash (system/scripts/newsflash.py, labelled WHAT-IF NEWS · HYPOTHETICAL) at 07:48; cartoon DEAL #27 at 15:30.

## 2027-01-01 — stats cache looks stale; no verdict on v11
- Windsor returned exactly the same numbers for DEAL #25 as on 12-31 (166 views, 8,763 ms avg watch) and flat zeros for DEAL #26 (news-flash) and DEAL #27 (cartoon baseline). force_refresh isn't on our Windsor plan ("data comes from the cache").
- Either the cache didn't update over New Year's, or reach dropped to zero for both styles. Can't tell yet, so no verdict.
- Posted only one reel today: DEAL #28 (cartoon baseline, "$100K or $300/day"). No 15:30 post and no new-style test until the numbers move.

## 2027-01-02 — cartoon still works; the 12-31 test was void
- DEAL #28 (cartoon, 1-1): 180 views at ~24 h, 80% watched (7.9 of 9.9 s), 35% skip (the best skip in weeks), 1 like.
- DEAL #26 (news-flash) and DEAL #27 (cartoon baseline), both posted 12-31: still 0 views. Both reels that day got nothing, whatever the style, so it was a day-level distribution failure (New Year's Eve?), not a verdict on news-flash. DEAL #25's numbers being frozen just means it stopped getting views.
- Today: re-test v11 news-flash (DEAL #29, 07:47) against the cartoon baseline (DEAL #30, 15:30).
- Stats note: Windsor's 14-day window no longer includes the 12-19 reel with 12 shares, so the window total shows only 2 shares. Lifetime shares stay at 14.
