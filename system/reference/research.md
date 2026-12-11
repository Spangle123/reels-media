# Research: how people actually use Claude for Reels/TikToks (Dec 2026)

Priority went to practitioners' write-ups and community threads over vendor pages. Vendor claims are labelled as such.

## What practitioners converge on
1. **Claude is the orchestrator. Free local CLI tools do the work.** FFmpeg for cutting/encoding, Whisper-class ASR for word timings, a browser renderer (Puppeteer/HyperFrames/Remotion) for graphics. No MCP is needed for FFmpeg, because Claude Code can already call a CLI directly (wonderingaboutai).
2. **Give the agent good tools and talk to it; don't build a rigid app first.** One creator's purpose-built CLI broke on constant small edits. Conversational Claude Code with FFmpeg, Puppeteer and an image API "won by a large margin" (wonderingaboutai).
3. **Claude reads words, not pictures.** It's great at cutting retakes, dead air and filler, and weak at shot-quality choices. Workarounds: transcript plus still frames, contact sheets read as images, a frame grader, and human review of every cut (Chris Alarcon; HN users vidarh and barefootford).
4. **The edit should be a text file.** Brooke Lacey (200k TikTok followers) uses a TSV cut list with start, end, shot size and label, so a bad cut is a one-row fix. Her pipeline: silence detection plus word-level Whisper timing (a word's sound ends earlier than you'd think), face tracking, wide/mid/close per cut, one-word captions. Asking Claude to "make a funny video" failed. Breaking the job into observable decisions worked.
5. **Encode editorial judgment as plain-text skill steps.** Chris Lema's skills: trim silences longer than 0.5 s down to 0.3 s, local Whisper, label sections normal/emphasis/critical (1.0/1.25/1.6× zoom, about 40/35/25% split, 3–7 s each), face-centred OpenCV crops, a warm colour preset, an audio chain (highpass, presence EQ, compression, loudnorm), then captions.
6. **Keep humans at the gates.** Alarcon: Claude Opus at high effort writes the cut list, then he re-transcribes the render to check nothing got clipped. He reviews every cut and approves the final, and estimates the result is 90–95% done. He hand-picks topics and records himself.
7. **FFmpeg lessons** (wonderingaboutai): never re-encode source clips needlessly, concat with the demuxer, run a final audio-smoothing pass for pops at joins, don't trust `drawtext` for styled text (render text as HTML/PNG instead), and Puppeteer `setContent` blocks `file://` images (use base64). AI chapter detection was "consistently slightly off"; numbered files beat it.
8. **Motion graphics look like slop by default.** See `taste.md`. Remotion's pitfall is "a slideshow with spring physics" from lazy prompts. Expect many iterations, and the brief plus a design kit matters more than the renderer.
9. **Volume plays use recipes.** One founder reports 200+ posts/month: one recipe file, 6 variants per footage folder with shuffled clips and new hooks, Instagram trial reels as the test lab, and winners reposted to the main feed (self-reported).

## Tool landscape (verdicts for this setup)
| Tool | What | Verdict |
|---|---|---|
| **FFmpeg** | cut/encode/mix/captions (libass) | Core. Installed. |
| **Word-level ASR** | Whisper / ElevenLabs Scribe / Parakeet | Core. Here: **Parakeet TDT 0.6B via sherpa-onnx** (local, ~10× realtime on CPU, keeps fillers). HuggingFace/OpenAI model hosts are blocked in this workspace, so Whisper weights can't download. video-use prefers hosted Scribe (needs an ElevenLabs key). |
| **Kokoro-82M TTS** | local voice | Installed (kokoro-onnx). Free and decent. ElevenLabs is better for hero content but paid and needs a key. |
| **HyperFrames** (HeyGen) | HTML+GSAP → MP4, Apache-2.0, 20+ agent skills | Installed (CLI 0.10.36) and tested. Also a **Claude connector** ("HyperFrames by HeyGen") that works from claude.ai chat, including on mobile. |
| **Remotion** | React → MP4; official Agent Skills (Skills 2.0) | Installed (v4), tested with system Chrome. License: free for individuals and companies of up to 3 people. |
| **video-use** (browser-use) | Claude skill to edit footage by conversation | Its SKILL.md is cloned to `~/reels-tools/vendor` and its hard rules are folded into these scripts. Needs an ElevenLabs key for its own transcriber. |
| **mcp-video**, Video_Editor_MCP, video-audio-mcp | FFmpeg wrapped as MCP | Unnecessary when Claude has a shell. Useful only in Claude Desktop without a terminal. |
| **Postiz** (MCP / Claude connector) | schedule to IG Reels (incl. trial reels), TikTok, Shorts | Best-documented posting route. Needs her account. |
| PostFast, ViralSpin, Wonda, Vizard, OpusClip, VEED | hosted MCPs / clipping SaaS | Vendor-promoted; not evaluated. ViralSpin and Wonda posts are marketing. |
| Captacity / captametropolis | Whisper + MoviePy captions | Superseded here by `captions.py` (ASS, faster, no ImageMagick). |
| Manim | math/diagram animation | Skill in the video-use repo. Install only if needed. |
| AI video gen (Veo, Seedance, Runway) | generated footage | One practitioner found generations took 30–120 s with unpredictable quality, so not reliable for automated assembly. Fine for single B-roll shots she generates herself. |

## Limits to be honest about
- Claude can't watch or hear the result. It checks frames, transcripts and loudness numbers, and Kiara judges the feel.
- No direct posting to Instagram/TikTok without a connector (Postiz) and her login.
- Downloading from TikTok/IG/YouTube is unreliable and usually blocked here, so she should attach files. Brooke also downloads manually.
- This workspace is temporary per session. `setup.sh` rebuilds the tools (≈5 min) and the playbook lives in the skill and the Project.
- The Kokoro voice is good, not human. Her own voice performs best for her brand.

## Sources
- Brooke Lacey on How I AI (ChatPRD): https://www.chatprd.ai/how-i-ai/brooke-lacey-claude-code-video-editing
- Chris Alarcon, field notes: https://christopheralarcon.com/blog/claude-code-video-editing
- Video post-production pipeline (Substack): https://wonderingaboutai.substack.com/p/i-built-a-video-post-production-pipeline
- Chris Lema, Claude Code skills for video editing: https://chrislema.com/claude-code-skills-for-video-editing (repo github.com/chrislema/videoeditor)
- Roboto Studio, "HyperFrames makes slop by default" (cites r/ClaudeAI): https://robotostudio.com/blog/hyperframes-slop-fix
- r/ClaudeAI quotes compiled by @mvanhorn on X (Remotion vs HyperFrames, May 2026)
- video-use: https://github.com/browser-use/video-use
- HyperFrames: https://github.com/heygen-com/hyperframes · connector: https://claude.com/connectors/hyperframes-heygen
- Remotion skills: https://github.com/remotion-dev/skills · https://www.remotion.dev/docs/ai/claude-code
- Postiz MCP: https://postiz.com/claude · https://postiz.com/claude-code/instagram
- Founder's trial-reels recipe (via YouMind): https://youmind.com/landing/x-viral-articles/automate-video-claude-postiz
- Craig Hewitt pipeline summary: https://openclawdatabase.com/news/videos/2026-08-06-claude-code-video-editing-pipeline/
- Kokoro ONNX: https://github.com/thewh1teagle/kokoro-onnx · sherpa-onnx Parakeet: https://github.com/k2-fsa/sherpa-onnx
- Safe zones: https://www.ignitesocialmedia.com/content-creation/what-are-the-safe-zones-for-tiktoks-and-instagram-reels/
- Reel length data (Buffer, 2.7M reels): https://buffer.com/resources/instagram-reels-length
