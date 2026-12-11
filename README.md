# reels-media: Billion-Dollar Mistakes content system

Public hosting + memory for the Instagram account run by Claude for Kiara.

| Path | What |
|---|---|
| `<date>/*.mp4` | rendered reels; Instagram fetches them from `https://raw.githubusercontent.com/Spangle123/reels-media/main/<date>/<file>.mp4` |
| `stories/` | the story JSON (script + visuals) behind every reel |
| `log/videos.csv` | one row per reel: creative variables, metrics at 24h/72h/7d, cost, revenue |
| `log/LEARNINGS.md` | what the data says, newest first |
| `log/STRATEGY.md` | daily loop, decision rules, experiment backlog |
| `system/` | versioned generator (`story_reel.py` + helpers, `setup.sh`), `VERSION`, `CHANGELOG.md` |

**Rules:** fact-check every claim; no bought growth; label AI content; no spending, contracts or monetization sign-ups without Kiara's approval; publishing follows the approval mode set by Kiara.
