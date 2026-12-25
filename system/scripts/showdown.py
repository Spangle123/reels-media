#!/usr/bin/env python3
"""showdown.py (v6): split-screen A-vs-B money showdown, generated from kinetic.py by make_showdown.py.
Story: {"slug","seed","a":{emoji,price,label,color},"b":{...},"beats":[{say,show:"a|b|reveal|ask",winner,total:{to,prefix}}]}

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
CAP_Y = 1785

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
 font-size:70px;line-height:1.05;color:#fff;-webkit-text-stroke:9px #000;paint-order:stroke fill;text-shadow:0 8px 0 rgba(0,0,0,.4)}
.cap .hot{color:#FFE14D}

.pan{position:absolute;left:30px;width:1020px;height:780px;border-radius:44px;overflow:hidden;border:8px solid #000;box-shadow:0 14px 0 rgba(0,0,0,.4);transform-origin:center}
.pan .stripes{position:absolute;inset:-400px;background:repeating-linear-gradient(-35deg,rgba(255,255,255,.08) 0 60px,transparent 60px 130px)}
.pan .glow{position:absolute;inset:0;background:radial-gradient(60% 50% at 50% 40%,rgba(255,255,255,.3),transparent 70%)}
.pe{position:absolute;left:0;right:0;top:105px;text-align:center;font-size:200px;line-height:1;filter:drop-shadow(0 16px 0 rgba(0,0,0,.35))}
.pp{position:absolute;left:20px;right:20px;top:335px;text-align:center;font-family:Bangers,sans-serif;font-size:170px;line-height:1;color:#fff;-webkit-text-stroke:10px #000;paint-order:stroke fill;text-shadow:0 12px 0 rgba(0,0,0,.45)}
.pl{position:absolute;left:20px;right:20px;top:530px;text-align:center;font:900 62px Poppins,sans-serif;color:#fff;-webkit-text-stroke:7px #000;paint-order:stroke fill}
.win{position:absolute;right:30px;top:30px;padding:8px 26px;border-radius:20px;background:#FFE14D;color:#000;font-family:Bangers,sans-serif;font-size:72px;border:6px solid #000;opacity:0;transform:rotate(8deg)}
#vs{position:absolute;left:440px;top:820px;width:200px;height:200px;border-radius:50%;background:#FFE14D;border:10px solid #000;font-family:Bangers,sans-serif;font-size:110px;line-height:180px;text-align:center;color:#000;z-index:5;box-shadow:0 10px 0 rgba(0,0,0,.4)}
#tot{position:absolute;left:0;right:0;text-align:center;font-family:Bangers,sans-serif;font-size:130px;color:#FFE14D;-webkit-text-stroke:9px #000;paint-order:stroke fill;opacity:0;z-index:6}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#bar{position:absolute;left:0;top:0;height:14px;width:1080px;background:#FFE14D;transform-origin:left center}
"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("story"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--voice", default="am_michael"); ap.add_argument("--speed", type=float, default=1.3)
    ap.add_argument("--gap", type=float, default=0.03); ap.add_argument("--tail", type=float, default=0.3)
    ap.add_argument("--music", default="phonk"); ap.add_argument("--music-db", default="-13")
    a = ap.parse_args(); st = json.load(open(a.story)); o = os.path.abspath(a.out)
    os.makedirs(f"{o}/hf/assets/fonts", exist_ok=True)
    rnd = random.Random(st.get("seed", 7)); py = sys.executable
    wav = f"{o}/voice.wav"; times = v1.voice(st["beats"], wav, a.voice, a.speed, a.gap); total = times[-1][1] + a.tail
    subprocess.run([py, "-I", f"{HERE}/transcribe.py", wav, "-o", f"{o}/voice.words.json"], check=True, stdout=subprocess.DEVNULL)
    words = json.load(open(f"{o}/voice.words.json"))["words"]
    for k, w in enumerate(words):  # ASR writes "four cents" as "$0.4 cents": show "4 cents"
        m = re.match(r"^\$0\.(\d+)$", w["w"])
        if m and k + 1 < len(words) and words[k + 1]["w"].lower().startswith("cent"): w["w"] = m.group(1)
    hot = set()
    for b in st["beats"]: hot |= {h.lower() for h in b.get("hot", [])}
    divs, js, sfx = [], [], [(0.0, "impact", .6)]
    A, Bo = st["a"], st["b"]
    def panel(pid, o, top):
        return (f'<div id="{pid}" class="pan" style="top:{top}px;background:{o["color"]}">'
                f'<div class="stripes"></div><div class="glow"></div>'
                f'<div class="pe">{E(o["emoji"])}</div><div class="pp">{E(o["price"])}</div>'
                f'<div class="pl">{E(o.get("label",""))}</div><div class="win">WINNER</div></div>')
    divs.append(f'<div id="pans" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="1">'
                + panel("pa", A, 110) + panel("pb", Bo, 930) +
                f'<div id="vs">VS</div><div id="tot"><span class="n">0</span></div></div>')
    js.append('tl.fromTo("#vs", {scale:3,rotation:-30}, {scale:1,rotation:0,duration:.35,ease:"back.out(3)",immediateRender:false}, .05);')
    n_w = max(1, int(total / .6))
    js.append(f'tl.to("#vs", {{rotation:10,duration:.3,yoyo:true,repeat:{2*n_w-1},ease:"sine.inOut"}}, .45);')
    js.append(f'tl.fromTo("#pa .stripes,#pb .stripes", {{x:0}}, {{x:260,duration:{total:.3f},ease:"none"}}, 0);')
    for i, (b, (s, e)) in enumerate(zip(st["beats"], times)):
        d = (e - s) if i < len(times) - 1 else total - s
        show = b.get("show", "")
        if show in ("a", "b"):
            pid = "#pa" if show == "a" else "#pb"
            js.append(f'tl.fromTo("{pid} .pp", {{scale:1}}, {{scale:1.18,duration:.18,yoyo:true,repeat:3,ease:"sine.inOut",immediateRender:false}}, {s:.3f});')
            js.append(f'tl.fromTo("{pid} .pe", {{rotation:0}}, {{rotation:14,duration:.15,yoyo:true,repeat:5,ease:"sine.inOut",immediateRender:false}}, {s:.3f});')
            sfx.append((s, "pop", .5))
        elif show == "reveal":
            w = "#pa" if b.get("winner") == "a" else "#pb"; l = "#pb" if w == "#pa" else "#pa"
            t = b["total"]
            top = 110 if b.get("total_on", b.get("winner")) == "a" else 930
            js.append(f'gsap.set("#tot", {{top:{top+590}}});')
            js.append(f'tl.to("{l}", {{opacity:.35,scale:.94,duration:.3,ease:"power2.out"}}, {s:.3f});')
            js.append(f'tl.to("{w}", {{scale:1.04,duration:.3,ease:"back.out(2)"}}, {s:.3f});')
            js.append(f'tl.fromTo("{w} .win", {{opacity:0,scale:2.5}}, {{opacity:1,scale:1,duration:.25,ease:"power4.out",immediateRender:false}}, {s+.1:.3f});')
            tp = "#pa" if b.get("total_on", b.get("winner")) == "a" else "#pb"
            js.append(f'tl.fromTo("{tp} .pl", {{opacity:1}}, {{opacity:0,duration:.1,immediateRender:false}}, {s+.1:.3f});')
            js.append(f'tl.fromTo("#tot", {{opacity:0}}, {{opacity:1,duration:.15,immediateRender:false}}, {s+.15:.3f});')
            dur = min(1.1, d * .6)
            js.append(f'(function(){{const o={{v:0}};const el=document.querySelector("#tot .n");tl.to(o,{{v:{t["to"]},duration:{dur:.2f},ease:"power2.out",onUpdate:()=>{{el.textContent="{t.get("prefix","")}"+Math.round(o.v).toLocaleString("en-US")+"{t.get("suffix","")}"}}}},{s+.15:.3f});}})();')
            sfx += [(s + .15 + q * .06, "tick", .3) for q in range(int(dur / .06))] + [(s + .15 + dur, "ding", .6), (s, "impact", .7)]
            js.append(f'tl.to("#cam", {{keyframes:{{x:[0,-22,18,-10,6,0]}},duration:.3}}, {s+.05:.3f});')
        elif show == "ask":
            js.append(f'tl.to("#pa,#pb", {{opacity:1,scale:1,duration:.25}}, {s:.3f});')
            js.append(f'tl.to("#pa .win,#pb .win,#tot", {{opacity:0,duration:.15}}, {s:.3f});')
            js.append(f'tl.to("#pa .pl,#pb .pl", {{opacity:1,duration:.15}}, {s:.3f});')
            js.append(f'tl.fromTo("#vs", {{scale:1}}, {{scale:1.6,duration:.2,yoyo:true,repeat:1,immediateRender:false}}, {s:.3f});')
            sfx.append((s, "whoosh", .5))
    # big word-by-word captions
    for k, (s, e, toks) in enumerate(v2.chunks_from_words(words, hot)):
        inner = " ".join(f'<span class="hot">{E(w)}</span>' if h else E(w) for w, h in toks)
        divs.append(f'<div id="c{k}" class="cap clip" data-start="{s:.3f}" data-duration="{e-s:.3f}" data-track-index="7">{inner}</div>')
        if s > 0.05:
            js.append(f'tl.fromTo("#c{k}", {{scale:1.35,opacity:0}}, {{scale:1,opacity:1,duration:.1,ease:"power3.out"}}, {s:.3f});')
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
