#!/usr/bin/env python3
"""chat.py (v7): text-message story reels, generated from kinetic.py by make_chat.py.

kinetic.py — v5 "kinetic text" reel engine: no characters. Every beat is a full-screen
colour card with a giant bouncing emoji, a huge stat/headline, and big word-by-word captions.

Story JSON:
{"slug": "...", "seed": 7, "accent": "#FFC83D",
 "beats": [{"say": "...", "emoji": "💵", "big": "LINE ONE|LINE TWO" (| = line break),
            "number": {"to": 740, "prefix": "$", "suffix": "B"} (optional, replaces big),
            "bg": "#E53935" (optional), "hit": true (optional camera shake), "hot": ["word"]}]}

Usage: python3 -I kinetic.py story.json -o outdir [--speed 1.3] [--music phonk] [--music-db -13]
Writes outdir/<slug>.mp4. Reuses voice / transcribe / sfx / music / finish from the v2/v3 toolchain.
"""
import argparse, html, json, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import story_reel as v1
import story_reel2 as v2
from sfx import render_events

E = html.escape
PALETTE = ["#E53935", "#1565C0", "#6A1B9A", "#00897B", "#EF6C00", "#111111", "#C2185B", "#283593"]
CAP_Y = 1420

CSS = """
@font-face{font-family:'Bangers';src:url(assets/fonts/bangers.woff2) format('woff2')}
*{margin:0;padding:0;box-sizing:border-box}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Poppins,sans-serif;color:#fff;background:#111}
#cam{position:absolute;inset:0;transform-origin:540px 900px}
.card{position:absolute;inset:0}
.card .stripes{position:absolute;inset:-400px;background:repeating-linear-gradient(-35deg,rgba(255,255,255,.07) 0 60px,transparent 60px 130px)}
.card .glow{position:absolute;inset:0;background:radial-gradient(60% 40% at 50% 38%,rgba(255,255,255,.28),transparent 70%)}
.emo{position:absolute;left:0;right:0;top:300px;text-align:center;font-size:380px;line-height:1;filter:drop-shadow(0 22px 0 rgba(0,0,0,.35))}
.big{position:absolute;left:40px;right:40px;top:1040px;text-align:center;font-family:Bangers,sans-serif;line-height:.95;color:#fff;letter-spacing:2px;
 -webkit-text-stroke:10px #000;paint-order:stroke fill;text-shadow:0 14px 0 rgba(0,0,0,.45)}
.cap{position:absolute;left:50px;right:50px;top:CAPYpx;transform:translateY(-50%);text-align:center;font-family:'Poppins Black',Poppins,sans-serif;font-weight:900;
 font-size:84px;line-height:1.05;color:#fff;-webkit-text-stroke:9px #000;paint-order:stroke fill;text-shadow:0 8px 0 rgba(0,0,0,.4)}
.cap .hot{color:#FFE14D}

#phone{position:absolute;inset:0;background:linear-gradient(#0b0f17,#121826)}
#hdr{position:absolute;z-index:5;left:0;right:0;top:0;height:250px;background:#1b2233;border-bottom:2px solid #2b3550;display:flex;align-items:flex-end;padding:0 40px 30px;gap:26px}
#hdr .back{font:300 100px Poppins,sans-serif;color:#4fa3ff;line-height:.8}
#hdr .av{width:120px;height:120px;border-radius:50%;background:#2e3b5a;font-size:72px;line-height:120px;text-align:center}
#hdr .nm{font:800 56px Poppins,sans-serif;color:#fff;display:flex;flex-direction:column}
#hdr .nm span{font:500 34px Poppins,sans-serif;color:#57d38c}
#thread{position:absolute;inset:0}
.bub{position:absolute;max-width:820px;padding:22px 34px;border-radius:44px;font:700 72px/92px Poppins,sans-serif;color:#fff;opacity:0;transform-origin:left bottom}
.bub.them{left:40px;background:#2a3144;border-bottom-left-radius:12px}
.bub.me{right:40px;background:#2f7df6;border-bottom-right-radius:12px;transform-origin:right bottom}
.bub.typing{padding:30px 36px;display:flex;gap:14px}
.bub.typing i{display:block;width:22px;height:22px;border-radius:50%;background:#9aa6c4}
#yn{position:absolute;left:0;right:0;top:1300px;display:flex;justify-content:center;gap:60px;z-index:4}
.btn{opacity:0;padding:28px 56px;border-radius:60px;font:900 80px Poppins,sans-serif;color:#fff;border:6px solid #fff;box-shadow:0 12px 0 rgba(0,0,0,.45)}
.btn.y{background:#1faa59}.btn.n{background:#e5393b}
#inp{position:absolute;left:0;right:0;bottom:0;height:300px;background:#141a27;border-top:2px solid #2b3550}
#inp .box{position:absolute;left:40px;right:170px;top:40px;height:100px;border-radius:50px;border:3px solid #34405e;font:500 46px/94px Poppins,sans-serif;color:#6c789a;padding-left:40px}
#inp .send{position:absolute;right:40px;top:40px;width:100px;height:100px;border-radius:50%;background:#2f7df6;color:#fff;font-size:52px;line-height:100px;text-align:center}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#bar{position:absolute;left:0;top:0;height:14px;width:1080px;background:#FFE14D;transform-origin:left center}
"""



def voice2(beats, out_wav, speed, gap):
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{v1.TOOLS}/models/kokoro-v1.0.int8.onnx", f"{v1.TOOLS}/models/voices-v1.0.bin")
    parts, times, t, sr = [], [], 0.0, 24000
    for b in beats:
        v = b.get("voice") or ("af_heart" if b.get("from") == "me" else "am_michael")
        s, sr = k.create(b["say"], voice=v, speed=speed, lang="en-us")
        nz = np.where(np.abs(s) > 0.01)[0]; s = s[max(nz[0] - 600, 0): nz[-1] + 1200] if len(nz) else s
        lead = 0.35 if b.get("from", "them") == "them" else 0.12   # room for typing dots / bubble pop
        seg = np.concatenate([np.zeros(int(sr * lead), np.float32), s, np.zeros(int(sr * gap), np.float32)])
        times.append((t, t + len(seg) / sr)); parts.append(seg); t += len(seg) / sr
    sf.write(out_wav, np.concatenate(parts), sr)
    return times


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("story"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--voice", default="am_michael"); ap.add_argument("--speed", type=float, default=1.3)
    ap.add_argument("--gap", type=float, default=0.03); ap.add_argument("--tail", type=float, default=0.3)
    ap.add_argument("--music", default="phonk"); ap.add_argument("--music-db", default="-13")
    a = ap.parse_args(); st = json.load(open(a.story)); o = os.path.abspath(a.out)
    os.makedirs(f"{o}/hf/assets/fonts", exist_ok=True)
    rnd = random.Random(st.get("seed", 7)); py = sys.executable
    wav = f"{o}/voice.wav"; times = voice2(st["beats"], wav, a.speed, a.gap); total = times[-1][1] + a.tail
    subprocess.run([py, "-I", f"{HERE}/transcribe.py", wav, "-o", f"{o}/voice.words.json"], check=True, stdout=subprocess.DEVNULL)
    words = json.load(open(f"{o}/voice.words.json"))["words"]
    for k, w in enumerate(words):  # ASR writes "four cents" as "$0.4 cents": show "4 cents"
        m = re.match(r"^\$0\.(\d+)$", w["w"])
        if m and k + 1 < len(words) and words[k + 1]["w"].lower().startswith("cent"): w["w"] = m.group(1)
    hot = set()
    for b in st["beats"]: hot |= {h.lower() for h in b.get("hot", [])}
    divs, js, sfx = [], [], []
    contact, avatar = st.get("contact", "STRANGER"), st.get("avatar", "💼")
    bub, y = [], 320
    for i, (b, (s, e)) in enumerate(zip(st["beats"], times)):
        txt = b.get("text", b["say"]); me = b.get("from") == "me"
        lines = max(1, -(-len(txt) // 17)); h = lines * 92 + 48
        bub.append((i, b, s, e, txt, me, y, h)); y += h + 34
    shift = max(0, y - 1260)   # scroll the thread up if it would run under the Instagram UI
    html_b = []
    for i, b, s, e, txt, me, by, h in bub:
        side = "me" if me else "them"
        html_b.append(f'<div id="b{i}" class="bub {side}" style="top:{by}px">{E(txt)}</div>')
        if not me:
            html_b.append(f'<div id="t{i}" class="bub them typing" style="top:{by}px"><i></i><i></i><i></i></div>')
            js.append(f'tl.fromTo("#t{i}", {{opacity:0,scale:.6}}, {{opacity:1,scale:1,duration:.12,immediateRender:{"false" if i else "true"}}}, {max(0,s-0.02):.3f});')
            js.append(f'tl.to("#t{i}", {{opacity:0,duration:.06}}, {s+0.3:.3f});')
            js.append(f'tl.fromTo("#t{i} i", {{y:0}}, {{y:-12,duration:.12,yoyo:true,repeat:1,stagger:.06,immediateRender:false}}, {s:.3f});')
            at = s + 0.3
        else:
            at = s + 0.05
        js.append(f'tl.fromTo("#b{i}", {{opacity:0,scale:.5,y:40}}, {{opacity:1,scale:1,y:0,duration:.22,ease:"back.out(2.2)",immediateRender:{"false" if i else "true"}}}, {at:.3f});')
        sfx.append((at, "pop", .55))
        if b.get("hit"):
            js.append(f'tl.to("#cam", {{keyframes:{{x:[0,-20,16,-10,6,0]}},duration:.3}}, {at+.25:.3f});')
            sfx.append((at + .2, "impact", .7))
    ls = bub[-1][2] + 0.5
    divs_extra = (f'<div id="yn" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="3">'
                  f'<div class="btn y">✅ YES</div><div class="btn n">NO</div></div>')
    js.append(f'tl.fromTo("#yn .btn", {{opacity:0,y:80,scale:.6}}, {{opacity:1,y:0,scale:1,duration:.3,ease:"back.out(2.5)",stagger:.12,immediateRender:false}}, {ls:.3f});')
    js.append(f'tl.to("#yn .btn", {{scale:1.08,duration:.25,yoyo:true,repeat:5,ease:"sine.inOut"}}, {ls+.45:.3f});')
    sfx.append((ls, "whoosh", .5))
    if shift:
        last_s = bub[-2][2] if len(bub) > 1 else 0
        js.append(f'tl.to("#thread", {{y:-{shift},duration:.4,ease:"power2.inOut"}}, {last_s:.3f});')
    divs.append(f'<div id="phone" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="1">'
                f'<div id="hdr"><div class="back">‹</div><div class="av">{E(avatar)}</div><div class="nm">{E(contact)}<span>online</span></div></div>'
                f'<div id="thread">{"".join(html_b)}</div>'
                f'<div id="inp"><div class="box">Message</div><div class="send">➤</div></div></div>')
    divs.append(divs_extra)
    subprocess.run(["cp", v2.GSAP, f"{o}/hf/assets/gsap.min.js"], check=True)
    subprocess.run(["cp", os.path.join(v2.TOOLS, "node_modules/@fontsource/bangers/files/bangers-latin-400-normal.woff2"), f"{o}/hf/assets/fonts/bangers.woff2"], check=True)
    css = CSS.replace("CAPY", str(CAP_Y))
    page = f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920">
<div id="cam" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="0">
{chr(10).join(x for x in divs if 'class="cap' not in x)}
</div>
{chr(10).join(x for x in divs if 'class="cap' in x)}
<div id="flash" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="9"></div>
<div id="bar" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="10"></div>
</div><script>
const tl = gsap.timeline({{ paused: true }});
gsap.set(".big",{{yPercent:-50}});
tl.fromTo("#bar", {{scaleX:0.02}}, {{scaleX:1,duration:{total:.3f},ease:"none"}}, 0);
{chr(10).join(j for j in js if j)}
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
