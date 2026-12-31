#!/usr/bin/env python3
"""newsflash.py (v11): bright "WHAT-IF NEWS" reels, clearly labelled HYPOTHETICAL (no real network). Big white headline cards swap per beat (catch card in red), a YES/NO poll fills at the end, red lower-third ticker. Story: {"slug","seed","title","ticker","beats":[{"say","card":"HEADLINE","kicker":"BREAKING","warn":true,"poll":[62,38],"hit","hot"}]}
Old docstring: receipt.py (v10): receipt-printer reels. A bright yellow backdrop, the offer as a giant headline
from frame 0, and a till receipt that prints out of a slot line by line (cash amount, the catch in
red, total), then a rubber stamp "ACCEPT?" slams onto it. Short (6–9 s), big word captions.

Story JSON:
{"slug": "...", "seed": 7, "title": "DEAL #23", "headline": "$1,000,000|FOR YOU",
 "lines": [{"l": "CASH", "r": "$1,000,000"}, {"l": "---"}, {"l": "CONDITION:"}, {"l": "NEVER DRIVE AGAIN", "red": true}, ...],
 "beats": [{"say": "...", "print": 3 (lines revealed by the end of this beat), "hit": true, "hot": [...], "stamp": true}]}

Usage: python3 -I receipt.py story.json -o outdir [--speed 1.2] [--music phonk]
"""
import argparse, html, json, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import story_reel2 as v2
from sfx import render_events
from gameshow import voice

E = html.escape
CAP_Y = 1480
SLOT_Y = 560
LINE_H = 86

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Poppins,sans-serif;background:#0a3dff}
#cam{position:absolute;inset:0;transform-origin:540px 800px}
#bg{position:absolute;inset:-300px;background:radial-gradient(60% 40% at 50% 40%,#3d7bff,#0a3dff 60%,#06208f),repeating-linear-gradient(90deg,rgba(255,255,255,.07) 0 4px,transparent 4px 120px)}
#rays{position:absolute;left:-400px;top:-400px;width:1880px;height:1880px;background:repeating-conic-gradient(rgba(255,255,255,.06) 0 8deg,transparent 8deg 20deg);transform-origin:50% 50%}
#tag{position:absolute;left:60px;top:150px;display:flex;gap:18px;align-items:center}
#tag .live{background:#ff1f3d;color:#fff;font:900 54px Poppins,sans-serif;padding:10px 28px;border-radius:14px}
#tag .hyp{background:#fff;color:#0a3dff;font:900 42px Poppins,sans-serif;padding:12px 24px;border-radius:14px}
.card{position:absolute;left:50px;right:50px;top:300px;height:640px;border-radius:44px;background:#fff;box-shadow:0 24px 0 rgba(0,0,0,.25);overflow:hidden;opacity:0}
.card .k{position:absolute;left:0;right:0;top:0;height:120px;background:#ff1f3d;color:#fff;font:900 66px/120px Poppins,sans-serif;text-align:center;letter-spacing:6px}
.card .h{position:absolute;left:40px;right:40px;top:150px;bottom:40px;display:flex;align-items:center;justify-content:center;text-align:center;font:900 HFSpx/1.02 Poppins,sans-serif;color:#0b1020;letter-spacing:-2px}
.card.warn .k{background:#111}
.card.warn .h{color:#ff1f3d}
#poll{position:absolute;left:80px;right:80px;top:1000px;opacity:0}
.pb{position:relative;height:130px;margin-bottom:30px;border-radius:30px;background:rgba(255,255,255,.18);overflow:hidden}
.pb .f{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:30px}
.pb .t{position:absolute;left:36px;top:0;font:900 72px/130px Poppins,sans-serif;color:#fff;-webkit-text-stroke:6px #000;paint-order:stroke fill}
#low{position:absolute;left:0;right:0;top:1660px;height:110px;background:#ff1f3d;overflow:hidden;z-index:5}
#low .lb{position:absolute;left:0;top:0;bottom:0;width:330px;background:#fff;color:#ff1f3d;font:900 52px/110px Poppins,sans-serif;text-align:center;z-index:2}
#tick{position:absolute;left:350px;top:0;white-space:nowrap;font:800 54px/110px Poppins,sans-serif;color:#fff}
.cap{position:absolute;left:50px;right:50px;top:CAPYpx;transform:translateY(-50%);text-align:center;font-family:Poppins,sans-serif;font-weight:900;
 font-size:84px;line-height:1.05;color:#fff;-webkit-text-stroke:9px #000;paint-order:stroke fill;text-shadow:0 8px 0 rgba(0,0,0,.35)}
.cap .hot{color:#FFE14D}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#bar{position:absolute;left:0;top:0;height:14px;width:1080px;background:#FFE14D;transform-origin:left center}
"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("story"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--voice", default="am_michael"); ap.add_argument("--speed", type=float, default=1.2)
    ap.add_argument("--gap", type=float, default=0.06); ap.add_argument("--tail", type=float, default=1.0)
    ap.add_argument("--music", default="phonk"); ap.add_argument("--music-db", default="-13")
    a = ap.parse_args(); st = json.load(open(a.story)); o = os.path.abspath(a.out)
    os.makedirs(f"{o}/hf/assets", exist_ok=True)
    rnd = random.Random(st.get("seed", 7)); py = sys.executable
    wav = f"{o}/voice.wav"; times = voice(st["beats"], wav, a.speed, a.gap, a.voice); total = times[-1][1] + a.tail
    subprocess.run([py, "-I", f"{HERE}/transcribe.py", wav, "-o", f"{o}/voice.words.json"], check=True, stdout=subprocess.DEVNULL)
    words = json.load(open(f"{o}/voice.words.json"))["words"]
    hot = set()
    for b in st["beats"]: hot |= {h.lower() for h in b.get("hot", [])}
    js, sfx, caps, cards = [], [(0.0, "impact", .7)], [], []
    prev = None
    for i, (b, (s, e)) in enumerate(zip(st["beats"], times)):
        if "card" in b:
            cid = f"k{i}"
            cards.append(f'<div id="{cid}" class="card{" warn" if b.get("warn") else ""}"><div class="k">{E(b.get("kicker","BREAKING"))}</div><div class="h">{"<br>".join(E(t) for t in b["card"].split("|"))}</div></div>')
            if prev:
                js.append(f'tl.to("#{prev}", {{x:-1100,duration:.22,ease:"power2.in"}}, {max(0,s-.02):.3f});')
            if i == 0:
                js.append(f'gsap.set("#{cid}", {{opacity:1}});')
                js.append(f'tl.fromTo("#{cid}", {{scale:1.06}}, {{scale:1,duration:.3,ease:"back.out(2)"}}, 0);')
            else:
                js.append(f'tl.fromTo("#{cid}", {{x:1100,opacity:1}}, {{x:0,duration:.25,ease:"back.out(1.6)",immediateRender:false}}, {s+.05:.3f});')
                sfx.append((s + .05, "whoosh", .6))
            prev = cid
        if b.get("hit"):
            js.append(f'tl.to("#cam", {{keyframes:{{x:[0,-24,18,-10,6,0],y:[0,10,-8,5,-2,0]}},duration:.32}}, {s+.35:.3f});')
            sfx.append((s + .35, "impact", .75))
        if "poll" in b:
            y, n = b["poll"]; at = s + .2
            js.append(f'tl.fromTo("#poll", {{opacity:0,y:60}}, {{opacity:1,y:0,duration:.25,immediateRender:false}}, {at:.3f});')
            js.append(f'tl.to("#py .f", {{width:"{y}%",duration:.7,ease:"power2.out"}}, {at+.2:.3f});')
            js.append(f'tl.to("#pn .f", {{width:"{n}%",duration:.7,ease:"power2.out"}}, {at+.3:.3f});')
            sfx += [(at + .2 + q * .07, "tick", .3) for q in range(10)] + [(at + .95, "ding", .6)]
    for k, (s, e, toks) in enumerate(v2.chunks_from_words(words, hot)):
        inner = " ".join(f'<span class="hot">{E(w)}</span>' if h else E(w) for w, h in toks)
        caps.append(f'<div id="c{k}" class="cap clip" data-start="{s:.3f}" data-duration="{e-s:.3f}" data-track-index="7">{inner}</div>')
        if s > 0.05:
            js.append(f'tl.fromTo("#c{k}", {{scale:1.35,opacity:0}}, {{scale:1,opacity:1,duration:.1,ease:"power3.out"}}, {s:.3f});')
    js.append(f'tl.fromTo("#rays", {{rotation:0}}, {{rotation:40,duration:{total:.3f},ease:"none"}}, 0);')
    js.append(f'tl.fromTo("#tag .live", {{opacity:1}}, {{opacity:.35,duration:.35,yoyo:true,repeat:{int(total/.35)},ease:"steps(1)"}}, 0);')
    js.append(f'tl.fromTo("#tick", {{x:0}}, {{x:-{int(total*260)},duration:{total:.3f},ease:"none"}}, 0);')
    longest = max(len(w) for b in st["beats"] if "card" in b for w in b["card"].split("|"))
    hfs = min(150, int(940 / (longest * 0.66)))
    subprocess.run(["cp", v2.GSAP, f"{o}/hf/assets/gsap.min.js"], check=True)
    css = CSS.replace("CAPY", str(CAP_Y)).replace("HFSpx", f"{hfs}px")
    page = f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920">
<div id="cam" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="0">
<div id="bg"></div><div id="rays"></div>
<div id="tag"><div class="live">● LIVE</div><div class="hyp">WHAT-IF NEWS · HYPOTHETICAL</div></div>
{"".join(cards)}
<div id="poll"><div id="py" class="pb"><div class="f" style="background:#00c875"></div><div class="t">YES</div></div><div id="pn" class="pb"><div class="f" style="background:#ff1f3d"></div><div class="t">NO</div></div></div>
<div id="low"><div class="lb">{E(st.get("title","DEAL"))}</div><div id="tick">{E(st.get("ticker","")) * 3}</div></div>
</div>
{chr(10).join(caps)}
<div id="flash" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="9"></div>
<div id="bar" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="10"></div>
</div><script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#bar", {{scaleX:0.02}}, {{scaleX:1,duration:{total:.3f},ease:"none"}}, 0);
{chr(10).join(js)}
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>"""
    open(f"{o}/hf/index.html", "w").write(page)
    open(f"{o}/hf/hyperframes.json", "w").write('{"paths":{"blocks":"compositions","components":"compositions/components","assets":"assets"}}')
    render_events(sfx, total, f"{o}/sfx.wav")
    subprocess.run([py, "-I", f"{HERE}/music.py", "-o", f"{o}/bed.wav", "--seconds", f"{total+1:.1f}", "--style", a.music, "--seed", str(rnd.randint(1, 99))], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-i", f"{o}/sfx.wav", "-filter_complex",
                    "[0]aresample=48000[a];[1]aresample=48000,volume=0.6[b];[a][b]amix=inputs=2:normalize=0:duration=longest",
                    "-ac", "2", f"{o}/voice_sfx.wav"], check=True)
    env = {**os.environ, "PATH": f"{v2.TOOLS}/node_modules/.bin:" + os.environ["PATH"]}
    subprocess.run(["hyperframes", "render", ".", "-o", f"{o}/motion.mp4"], cwd=f"{o}/hf", env=env, check=True, stdout=subprocess.DEVNULL)
    subprocess.run([py, "-I", f"{HERE}/finish.py", f"{o}/motion.mp4", "--voice", f"{o}/voice_sfx.wav", "--music", f"{o}/bed.wav",
                    "--music-db", a.music_db, "-o", f"{o}/{st.get('slug','reel')}.mp4"], check=True)


if __name__ == "__main__":
    main()
