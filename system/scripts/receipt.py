#!/usr/bin/env python3
"""receipt.py (v10): receipt-printer reels. A bright yellow backdrop, the offer as a giant headline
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
CAP_Y = 1560
SLOT_Y = 560
LINE_H = 86

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Poppins,sans-serif;background:#ffd43b}
#cam{position:absolute;inset:0;transform-origin:540px 800px}
#bg{position:absolute;inset:-300px;background:repeating-linear-gradient(-35deg,rgba(255,255,255,.18) 0 70px,transparent 70px 150px)}
#head{position:absolute;left:30px;right:30px;top:120px;text-align:center;font:900 HFSpx/1 Poppins,sans-serif;color:#fff;-webkit-text-stroke:12px #111;paint-order:stroke fill;text-shadow:0 14px 0 rgba(0,0,0,.25);letter-spacing:-2px}
#head .s{display:block;font-size:76px;margin-top:14px;color:#111;-webkit-text-stroke:0;text-shadow:none;letter-spacing:2px}
#slot{position:absolute;left:70px;right:70px;top:SLOTpx;height:60px;border-radius:30px;background:#1e1e24;box-shadow:0 12px 0 rgba(0,0,0,.25);z-index:3}
#mask{position:absolute;left:120px;right:120px;top:SLOT2px;height:0;overflow:hidden;z-index:2}
#paper{position:absolute;left:0;right:0;top:0;background:#fffdf6;padding:30px 44px 50px;box-shadow:0 20px 40px rgba(0,0,0,.2);
 background-image:linear-gradient(#fffdf6,#fffdf6),radial-gradient(circle at 20px 0,transparent 18px,#fffdf6 19px)}
.ln{height:LHpx;display:flex;justify-content:space-between;align-items:center;font:700 58px "JetBrains Mono",monospace;color:#222}
.ln.red{color:#e0001b;font-weight:800;justify-content:center;font-size:60px}
.ln.big{font-size:66px;font-weight:800}
.ln.dash{color:#999;justify-content:center;letter-spacing:6px}
.ln.ctr{justify-content:center}
#stamp{position:absolute;left:250px;top:1190px;width:600px;height:200px;border:14px solid #e0001b;border-radius:26px;color:#e0001b;text-align:center;
 font:900 100px/172px Poppins,sans-serif;transform:rotate(-12deg);opacity:0;z-index:4;background:rgba(255,255,255,.35)}
.cap{position:absolute;left:50px;right:50px;top:CAPYpx;transform:translateY(-50%);text-align:center;font-family:Poppins,sans-serif;font-weight:900;
 font-size:84px;line-height:1.05;color:#fff;-webkit-text-stroke:9px #000;paint-order:stroke fill;text-shadow:0 8px 0 rgba(0,0,0,.35)}
.cap .hot{color:#ff2d55}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#bar{position:absolute;left:0;top:0;height:14px;width:1080px;background:#111;transform-origin:left center}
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
    lines_html = []
    for ln in st["lines"]:
        if ln["l"] == "---":
            lines_html.append('<div class="ln dash">- - - - - - - -</div>')
        elif "r" in ln:
            lines_html.append(f'<div class="ln{" big" if ln.get("big") else ""}"><span>{E(ln["l"])}</span><span>{E(ln["r"])}</span></div>')
        else:
            cls = "red" if ln.get("red") else "ctr"
            lines_html.append(f'<div class="ln {cls}">{E(ln["l"])}</div>')
    js, sfx, caps = [], [(0.0, "impact", .6)], []
    shown = 0
    for i, (b, (s, e)) in enumerate(zip(st["beats"], times)):
        if "print" in b and b["print"] > shown:
            n = b["print"] - shown; at = s + b.get("print_at", .1); dur = min(max(.25 * n, .3), (e - s) * .8)
            h = 30 + b["print"] * LINE_H + (50 if b["print"] == len(st["lines"]) else 0)
            js.append(f'tl.to("#mask", {{height:{h},duration:{dur:.2f},ease:"steps({n*3})"}}, {at:.3f});')
            js.append(f'tl.to("#slot", {{keyframes:{{y:[0,-4,3,-2,0]}},duration:{dur:.2f}}}, {at:.3f});')
            sfx += [(at + q * .05, "tick", .35) for q in range(int(dur / .05))]
            shown = b["print"]
        if b.get("hit"):
            js.append(f'tl.to("#cam", {{keyframes:{{x:[0,-24,18,-10,6,0],y:[0,10,-8,5,-2,0]}},duration:.32}}, {s+.35:.3f});')
            sfx.append((s + .35, "impact", .75))
        if b.get("stamp"):
            at = s + b.get("stamp_at", .15)
            js.append(f'tl.fromTo("#stamp", {{opacity:0,scale:2.6,rotation:-30}}, {{opacity:1,scale:1,rotation:-12,duration:.16,ease:"power4.in",immediateRender:false}}, {at:.3f});')
            js.append(f'tl.to("#cam", {{keyframes:{{scale:[1,.97,1.01,1]}},duration:.25}}, {at+.16:.3f});')
            js.append(f'tl.fromTo("#flash", {{opacity:.3}}, {{opacity:0,duration:.2,immediateRender:false}}, {at+.16:.3f});')
            sfx.append((at + .16, "impact", .9))
    for k, (s, e, toks) in enumerate(v2.chunks_from_words(words, hot)):
        inner = " ".join(f'<span class="hot">{E(w)}</span>' if h else E(w) for w, h in toks)
        caps.append(f'<div id="c{k}" class="cap clip" data-start="{s:.3f}" data-duration="{e-s:.3f}" data-track-index="7">{inner}</div>')
        if s > 0.05:
            js.append(f'tl.fromTo("#c{k}", {{scale:1.35,opacity:0}}, {{scale:1,opacity:1,duration:.1,ease:"power3.out"}}, {s:.3f});')
    js.append(f'tl.fromTo("#head", {{scale:1.12}}, {{scale:1,duration:.35,ease:"back.out(2)"}}, 0);')
    js.append(f'tl.to("#head", {{scale:1.04,duration:.4,yoyo:true,repeat:{int(total/.4)},ease:"sine.inOut"}}, .4);')
    js.append(f'tl.fromTo("#bg", {{x:0}}, {{x:150,duration:{total:.3f},ease:"none"}}, 0);')
    head = st.get("headline", "DEAL").split("|")
    hfs = min(190, int(1000 / (max(len(head[0]), 1) * 0.66)))
    sub = f'<span class="s">{E(head[1])}</span>' if len(head) > 1 else ""
    subprocess.run(["cp", v2.GSAP, f"{o}/hf/assets/gsap.min.js"], check=True)
    css = (CSS.replace("CAPY", str(CAP_Y)).replace("SLOT2", str(SLOT_Y + 30)).replace("SLOT", str(SLOT_Y))
           .replace("LHpx", f"{LINE_H}px").replace("HFSpx", f"{hfs}px"))
    page = f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920">
<div id="cam" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="0">
<div id="bg"></div><div id="head">{E(head[0])}{sub}</div>
<div id="slot"></div><div id="mask"><div id="paper">{"".join(lines_html)}</div></div>
<div id="stamp">{E(st.get("stamp","ACCEPT?"))}</div>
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
