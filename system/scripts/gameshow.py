#!/usr/bin/env python3
"""gameshow.py (v8): game-show reels. A lit stage, a bulb marquee ("DEAL #n"), two doors that
swing open to reveal prizes with confetti, a host voice, big word captions, and DOOR 1 / DOOR 2
pick buttons at the end. Generic look, no real show branding.

Story JSON:
{"slug": "...", "seed": 7, "title": "DEAL #19",
 "doors": [{"emoji": "💵", "prize": "$100K|CASH", "color": "#D32F2F"},
           {"emoji": "🪙", "prize": "COIN|FLIP", "color": "#1565C0"}],
 "beats": [{"say": "...", "open": 0|1 (optional), "hit": true, "hot": ["word"], "ask": true (last beat)}]}

Usage: python3 -I gameshow.py story.json -o outdir [--speed 1.15] [--music phonk]
"""
import argparse, html, json, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import story_reel as v1
import story_reel2 as v2
from sfx import render_events

E = html.escape
CAP_Y = 1300

CSS = """
@font-face{font-family:'Bangers';src:url(assets/fonts/bangers.woff2) format('woff2')}
*{margin:0;padding:0;box-sizing:border-box}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Poppins,sans-serif;color:#fff;background:#12052b}
#cam{position:absolute;inset:0;transform-origin:540px 800px}
#stage{position:absolute;inset:0;background:radial-gradient(80% 55% at 50% 45%,#5b1aa8 0%,#2a0a5e 55%,#12052b 100%)}
#floor{position:absolute;left:-100px;right:-100px;top:1150px;height:900px;background:linear-gradient(#3a0f78,#0c0320);border-top:6px solid #ffcf3f;box-shadow:0 -10px 60px rgba(255,207,63,.45)}
.beam{position:absolute;top:-200px;width:260px;height:1700px;background:linear-gradient(rgba(255,255,220,.38),rgba(255,255,220,0));filter:blur(14px);transform-origin:50% 0}
#bl{left:40px}#br{right:40px}
#marq{position:absolute;left:110px;right:110px;top:150px;height:220px;border-radius:40px;background:#c2185b;border:10px solid #ffcf3f;box-shadow:0 0 50px rgba(255,207,63,.7),0 16px 0 rgba(0,0,0,.4)}
#marq .t{position:absolute;inset:0;text-align:center;font:150px/210px Bangers,sans-serif;letter-spacing:6px;color:#fff;-webkit-text-stroke:8px #000;paint-order:stroke fill}
.bulb{position:absolute;width:26px;height:26px;border-radius:50%;background:#fff6c8;box-shadow:0 0 18px #ffe066}
.door{position:absolute;top:460px;width:420px;height:640px;perspective:1600px}
.frame{position:absolute;inset:-18px;border-radius:24px 24px 6px 6px;background:#ffcf3f;box-shadow:0 0 40px rgba(255,207,63,.6),0 18px 0 rgba(0,0,0,.4)}
.prize{position:absolute;inset:0;border-radius:14px 14px 2px 2px;background:radial-gradient(circle at 50% 40%,#fff8d6,#ffc93c 70%,#e09b00);text-align:center;overflow:hidden}
.prize .pe{position:absolute;left:0;right:0;top:80px;font-size:230px;line-height:1}
.prize .pl{position:absolute;left:10px;right:10px;top:350px;font:96px/.95 Bangers,sans-serif;color:#fff;-webkit-text-stroke:8px #000;paint-order:stroke fill;letter-spacing:2px}
.panel{position:absolute;inset:0;border-radius:14px 14px 2px 2px;transform-origin:0 50%;backface-visibility:hidden;border:8px solid rgba(0,0,0,.35);box-shadow:inset 0 0 0 18px rgba(255,255,255,.12)}
.panel .num{position:absolute;left:0;right:0;top:170px;text-align:center;font:300px/1 Bangers,sans-serif;color:#fff;-webkit-text-stroke:12px #000;paint-order:stroke fill}
.panel .lab{position:absolute;left:0;right:0;top:70px;text-align:center;font:70px/1 Bangers,sans-serif;color:#ffcf3f;-webkit-text-stroke:6px #000;paint-order:stroke fill;letter-spacing:4px}
.panel .knob{position:absolute;right:34px;top:330px;width:46px;height:46px;border-radius:50%;background:#ffcf3f;border:5px solid #000}
.conf{position:absolute;width:22px;height:34px;border-radius:4px;opacity:0}
.cap{position:absolute;left:50px;right:50px;top:CAPYpx;transform:translateY(-50%);text-align:center;font-family:'Poppins Black',Poppins,sans-serif;font-weight:900;
 font-size:84px;line-height:1.05;color:#fff;-webkit-text-stroke:9px #000;paint-order:stroke fill;text-shadow:0 8px 0 rgba(0,0,0,.4)}
.cap .hot{color:#FFE14D}
#pick{position:absolute;left:0;right:0;top:1460px;display:flex;justify-content:center;gap:50px}
.btn{opacity:0;padding:26px 50px;border-radius:60px;font:900 76px Poppins,sans-serif;color:#fff;border:6px solid #fff;box-shadow:0 12px 0 rgba(0,0,0,.45)}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#bar{position:absolute;left:0;top:0;height:14px;width:1080px;background:#FFE14D;transform-origin:left center}
"""

DOOR_X = [90, 570]


def voice(beats, out_wav, speed, gap, v):
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{v1.TOOLS}/models/kokoro-v1.0.int8.onnx", f"{v1.TOOLS}/models/voices-v1.0.bin")
    parts, times, t, sr = [], [], 0.0, 24000
    for b in beats:
        s, sr = k.create(b["say"], voice=b.get("voice", v), speed=speed, lang="en-us")
        nz = np.where(np.abs(s) > 0.01)[0]; s = s[max(nz[0] - 600, 0): nz[-1] + 1200] if len(nz) else s
        seg = np.concatenate([s, np.zeros(int(sr * (gap + b.get("pause", 0))), np.float32)])
        times.append((t, t + len(seg) / sr)); parts.append(seg); t += len(seg) / sr
    sf.write(out_wav, np.concatenate(parts), sr)
    return times


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("story"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--voice", default="am_michael"); ap.add_argument("--speed", type=float, default=1.15)
    ap.add_argument("--gap", type=float, default=0.08); ap.add_argument("--tail", type=float, default=1.2)
    ap.add_argument("--music", default="phonk"); ap.add_argument("--music-db", default="-13")
    a = ap.parse_args(); st = json.load(open(a.story)); o = os.path.abspath(a.out)
    os.makedirs(f"{o}/hf/assets/fonts", exist_ok=True)
    rnd = random.Random(st.get("seed", 7)); py = sys.executable
    wav = f"{o}/voice.wav"; times = voice(st["beats"], wav, a.speed, a.gap, a.voice); total = times[-1][1] + a.tail
    subprocess.run([py, "-I", f"{HERE}/transcribe.py", wav, "-o", f"{o}/voice.words.json"], check=True, stdout=subprocess.DEVNULL)
    words = json.load(open(f"{o}/voice.words.json"))["words"]
    for k, w in enumerate(words):
        m = re.match(r"^\$0\.(\d+)$", w["w"])
        if m and k + 1 < len(words) and words[k + 1]["w"].lower().startswith("cent"): w["w"] = m.group(1)
    hot = set()
    for b in st["beats"]: hot |= {h.lower() for h in b.get("hot", [])}
    js, sfx, caps = [], [(0.0, "impact", .6)], []

    # marquee bulbs around the sign
    bulbs = []
    W, H = 860 - 20, 220 - 20
    for q in range(14):
        bulbs.append((10 + q * W / 13, -14)); bulbs.append((10 + q * W / 13, H + 2))
    for q in range(1, 4):
        bulbs.append((-14, q * H / 4)); bulbs.append((W + 18, q * H / 4))
    bh = "".join(f'<div class="bulb b{q%2}" style="left:{x:.0f}px;top:{y:.0f}px"></div>' for q, (x, y) in enumerate(bulbs))

    doors = []
    for d, (dd, x) in enumerate(zip(st["doors"], DOOR_X)):
        conf = "".join(f'<div class="conf" style="left:{200 + rnd.randint(-20,20)}px;top:{300 + rnd.randint(-20,20)}px;'
                       f'background:{rnd.choice(["#ff3d71","#ffcf3f","#3dd6ff","#7dff6a","#ffffff","#b46bff"])}"></div>' for _ in range(26))
        doors.append(f'<div id="d{d}" class="door" style="left:{x}px"><div class="frame"></div>'
                     f'<div class="prize"><div class="pe">{E(dd["emoji"])}</div><div class="pl">{"<br>".join(E(t) for t in dd["prize"].split("|"))}</div></div>'
                     f'<div class="panel" style="transform-origin:{'0' if d==0 else '100%'} 50%;background:linear-gradient(135deg,{dd.get("color","#D32F2F")},#000 160%)">'
                     f'<div class="lab">DOOR</div><div class="num">{d+1}</div><div class="knob"></div></div>'
                     f'<div class="cbox" style="position:absolute;inset:0;pointer-events:none">{conf}</div></div>')

    js.append('tl.fromTo("#cam", {scale:1.18}, {scale:1,duration:.45,ease:"expo.out"}, 0);')
    js.append(f'tl.fromTo("#bl", {{rotation:-28}}, {{rotation:18,duration:1.6,yoyo:true,repeat:{int(total/1.6)+1},ease:"sine.inOut"}}, 0);')
    js.append(f'tl.fromTo("#br", {{rotation:28}}, {{rotation:-18,duration:1.4,yoyo:true,repeat:{int(total/1.4)+1},ease:"sine.inOut"}}, 0);')
    js.append(f'tl.fromTo(".bulb.b0", {{opacity:1}}, {{opacity:.25,duration:.18,yoyo:true,repeat:{int(total/.18)},ease:"steps(1)"}}, 0);')
    js.append(f'tl.fromTo(".bulb.b1", {{opacity:.25}}, {{opacity:1,duration:.18,yoyo:true,repeat:{int(total/.18)},ease:"steps(1)"}}, 0);')
    js.append(f'tl.to("#marq", {{scale:1.04,duration:.4,yoyo:true,repeat:{int(total/.4)},ease:"sine.inOut"}}, .45);')

    for i, (b, (s, e)) in enumerate(zip(st["beats"], times)):
        if "open" in b:
            d = b["open"]; at = s + b.get("open_at", .25)
            js.append(f'tl.to("#d{d}", {{keyframes:{{x:[0,-8,8,-6,6,0]}},duration:.25}}, {at-.3:.3f});')
            js.append(f'tl.to("#d{d} .panel", {{rotationY:{-108 if d==0 else 108},duration:.45,ease:"power2.in"}}, {at:.3f});')
            js.append(f'tl.fromTo("#d{d} .prize .pe", {{scale:.2,rotation:-25}}, {{scale:1,rotation:0,duration:.45,ease:"back.out(2.5)",immediateRender:false}}, {at+.3:.3f});')
            js.append(f'tl.fromTo("#flash", {{opacity:.45}}, {{opacity:0,duration:.2,immediateRender:false}}, {at+.35:.3f});')
            js.append(f'tl.fromTo("#d{d} .conf", {{opacity:1,x:0,y:0,rotation:0}}, {{opacity:0,duration:1.1,ease:"power2.out",stagger:.01,'
                      f'x:()=>gsap.utils.random(-520,520),y:()=>gsap.utils.random(-560,240),rotation:()=>gsap.utils.random(-540,540),immediateRender:false}}, {at+.35:.3f});')
            sfx += [(at - .3, "riser", .45), (at + .05, "whoosh", .55), (at + .35, "ding", .7), (at + .38, "impact", .45)]
        if b.get("hit"):
            js.append(f'tl.to("#cam", {{keyframes:{{x:[0,-24,18,-10,6,0],y:[0,10,-8,5,-2,0]}},duration:.32}}, {s+.35:.3f});')
            sfx.append((s + .35, "impact", .75))
        if b.get("ask"):
            ls = s + .3
            js.append(f'tl.fromTo("#pick .btn", {{opacity:0,y:80,scale:.6}}, {{opacity:1,y:0,scale:1,duration:.3,ease:"back.out(2.5)",stagger:.12,immediateRender:false}}, {ls:.3f});')
            js.append(f'tl.to("#pick .btn", {{scale:1.08,duration:.25,yoyo:true,repeat:7,ease:"sine.inOut"}}, {ls+.45:.3f});')
            js.append(f'tl.to(".door", {{y:-14,duration:.25,yoyo:true,repeat:7,stagger:.25,ease:"sine.inOut"}}, {ls+.3:.3f});')
            sfx.append((ls, "whoosh", .5))
    for k, (s, e, toks) in enumerate(v2.chunks_from_words(words, hot)):
        inner = " ".join(f'<span class="hot">{E(w)}</span>' if h else E(w) for w, h in toks)
        caps.append(f'<div id="c{k}" class="cap clip" data-start="{s:.3f}" data-duration="{e-s:.3f}" data-track-index="7">{inner}</div>')
        if s > 0.05:
            js.append(f'tl.fromTo("#c{k}", {{scale:1.35,opacity:0}}, {{scale:1,opacity:1,duration:.1,ease:"power3.out"}}, {s:.3f});')
    c0, c1 = st["doors"][0].get("color", "#D32F2F"), st["doors"][1].get("color", "#1565C0")
    subprocess.run(["cp", v2.GSAP, f"{o}/hf/assets/gsap.min.js"], check=True)
    subprocess.run(["cp", os.path.join(v2.TOOLS, "node_modules/@fontsource/bangers/files/bangers-latin-400-normal.woff2"), f"{o}/hf/assets/fonts/bangers.woff2"], check=True)
    css = CSS.replace("CAPY", str(CAP_Y))
    page = f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920">
<div id="cam" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="0">
<div id="stage"></div><div id="floor"></div><div id="bl" class="beam"></div><div id="br" class="beam"></div>
<div id="marq">{bh}<div class="t">{E(st.get("title","DEAL"))}</div></div>
{"".join(doors)}
<div id="pick"><div class="btn" style="background:{c0}">DOOR 1</div><div class="btn" style="background:{c1}">DOOR 2</div></div>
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
