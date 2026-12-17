#!/usr/bin/env python3
"""kinetic.py — v5 "kinetic text" reel engine: no characters. Every beat is a full-screen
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
    pal = PALETTE[:]; rnd.shuffle(pal)
    for i, (b, (s, e)) in enumerate(zip(st["beats"], times)):
        d = (e - s) if i < len(times) - 1 else total - s
        bg = b.get("bg", pal[i % len(pal)]); cid = f"k{i}"
        big = b.get("big") or ""
        num = b.get("number")
        if num:
            shown = f'{num.get("prefix","")}{num["to"]:,}{num.get("suffix","")}'
            fs = min(250, int(1500 / max(len(shown), 1)))
            bightml = f'<div class="big" style="font-size:{fs}px">{E(num.get("prefix",""))}<span class="n">0</span>{E(num.get("suffix",""))}</div>'
        elif big:
            longest = max(len(x) for x in big.split("|"))
            fs = min(230, int(1500 / max(longest, 1)))
            bightml = f'<div class="big" style="font-size:{fs}px">{"<br>".join(E(x) for x in big.split("|"))}</div>'
        else:
            bightml = ""
        divs.append(f'<div id="{cid}" class="card clip" data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="1" style="background:{bg}">'
                    f'<div class="stripes"></div><div class="glow"></div>'
                    f'<div class="emo">{E(b.get("emoji",""))}</div>{bightml}</div>')
        # entrance: card slides in (not on beat 0 — frame 0 must be a full, readable hook)
        if i > 0:
            dx = rnd.choice([1080, -1080])
            js.append(f'tl.fromTo("#{cid}", {{x:{dx}}}, {{x:0,duration:.18,ease:"power3.out",immediateRender:false}}, {s:.3f});')
            js.append(f'tl.fromTo("#flash", {{opacity:.35}}, {{opacity:0,duration:.14,immediateRender:false}}, {s:.3f});')
            sfx.append((max(0, s - .1), "whoosh", .5))
            js.append(f'tl.fromTo("#{cid} .emo", {{scale:0,rotation:-30}}, {{scale:1,rotation:0,duration:.35,ease:"back.out(2.5)",immediateRender:false}}, {s+.08:.3f});')
            if bightml:
                js.append(f'tl.fromTo("#{cid} .big", {{scale:2.4,opacity:0,yPercent:-50}}, {{scale:1,opacity:1,yPercent:-50,duration:.22,ease:"power4.out",immediateRender:false}}, {s+.18:.3f});')
                sfx.append((s + .25, "impact", .55))
        else:
            js.append('tl.fromTo("#cam", {scale:1.25,rotation:-4}, {scale:1,rotation:0,duration:.4,ease:"expo.out"}, 0);')
        # constant life: emoji wobble + slow push on every card (bounded repeats, deterministic)
        n_wob = max(1, int(d / .5))
        js.append(f'tl.to("#{cid} .emo", {{rotation:8,y:-18,duration:.25,yoyo:true,repeat:{2*n_wob-1},ease:"sine.inOut"}}, {s+.45:.3f});')
        js.append(f'tl.fromTo("#{cid} .stripes", {{x:0}}, {{x:130,duration:{d:.3f},ease:"none",immediateRender:false}}, {s:.3f});')
        js.append(f'tl.fromTo("#{cid} .big", {{scale:1,yPercent:-50}}, {{scale:1.06,yPercent:-50,duration:{max(d-.45,.2):.3f},ease:"none",immediateRender:false}}, {s+.42:.3f});') if bightml else None
        if num:
            js.append(f'(function(){{const o={{v:0}};const el=document.querySelector("#{cid} .n");tl.to(o,{{v:{num["to"]},duration:{min(1.0,d*.55):.2f},ease:"power2.out",onUpdate:()=>{{el.textContent=Math.round(o.v).toLocaleString("en-US")}}}},{s+.15:.3f});}})();')
            sfx += [(s + .15 + q * .06, "tick", .3) for q in range(int(min(1.0, d * .55) / .06))] + [(s + .15 + min(1.0, d * .55), "ding", .55)]
        if b.get("hit"):
            js.append(f'tl.to("#cam", {{keyframes:{{x:[0,-26,20,-12,8,0],y:[0,12,-8,6,-3,0]}},duration:.32}}, {s+.4:.3f});')
            sfx.append((s + .4, "impact", .8))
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
