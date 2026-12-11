#!/usr/bin/env python3
"""Faceless story reel from a beats JSON: per-beat Kokoro voice -> HyperFrames motion graphics timed to each beat
-> word-level captions -> mastered 1080x1920 MP4. One command, one render.

Usage: python3 story_reel.py story.json -o out_dir/   [--voice am_michael] [--speed 1.1] [--no-render]
story.json:
{ "slug": "netflix", "accent": "#E50914", "bg": "#0b0b0d",
  "beats": [
    {"say": "In 2000, Blockbuster could have bought Netflix for fifty million dollars.",
     "v": {"type": "title", "kicker": "2000", "lines": ["Blockbuster could buy", "Netflix for"], "accent": "$50M"}},
    {"say": "...", "v": {"type": "number", "from": 0, "to": 50, "prefix": "$", "suffix": "M", "label": "asking price"}},
    {"say": "...", "v": {"type": "stamp", "lines": ["Blockbuster's answer"], "stamp": "NO."}},
    {"say": "...", "v": {"type": "chart", "dir": "down", "label": "Blockbuster", "end": "Bankrupt 2010"}},
    {"say": "...", "v": {"type": "versus", "a": ["Blockbuster", "$0"], "b": ["Netflix", "$150B+"]}},
    {"say": "...", "v": {"type": "cta", "lines": ["Follow for", "one billion-dollar", "mistake a day"]}}
  ]}
Visual types: title | number | stamp | chart (dir up/down) | versus | cta | list (items)
Frame 0 shows the first beat fully drawn (it is the thumbnail). Captions are burned last by finish.py.
"""
import argparse, html, json, os, subprocess, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.environ.get("REELS_TOOLS", os.path.expanduser("~/reels-tools"))
TPL = next((p for p in [os.path.join(HERE, "..", "templates", "hyperframes-vertical", "assets", "gsap.min.js"),
            os.path.join(TOOLS, "node_modules", "gsap", "dist", "gsap.min.js")] if os.path.exists(p)), None)
E = html.escape


def voice(beats, out_wav, v, speed, gap):
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{TOOLS}/models/kokoro-v1.0.int8.onnx", f"{TOOLS}/models/voices-v1.0.bin")
    lang = "en-gb" if v[0] == "b" else "en-us"; parts, times, t = [], [], 0.0; sr = 24000
    for b in beats:
        s, sr = k.create(b["say"], voice=v, speed=speed, lang=lang)
        # trim leading/trailing silence so beats are tight, then add a fixed gap
        nz = np.where(np.abs(s) > 0.01)[0]; s = s[max(nz[0] - 600, 0): nz[-1] + 1200] if len(nz) else s
        seg = np.concatenate([s, np.zeros(int(sr * gap), np.float32)])
        times.append((t, t + len(seg) / sr)); parts.append(seg); t += len(seg) / sr
    sf.write(out_wav, np.concatenate(parts), sr)
    return times


def words(text, cls="w"):
    return " ".join(f'<span class="{cls}">{E(t)}</span>' for t in text.split())


def scene_html(i, b, start, dur, accent, last=False):
    v = b["v"]; ty = v["type"]; sid = f"s{i}"; inner = ""; anim = []
    A = lambda sel, frm, to, at, d=0.32, ease="power3.out": anim.append(
        f'tl.fromTo("{("#" + sid + " " + sel).strip()}", {json.dumps(frm)}, {json.dumps({**to, "duration": d, "ease": ease})}, {start + at:.3f});')
    first = i == 0  # first scene: already drawn at frame 0 (thumbnail), only subtle motion
    if ty in ("title", "cta"):
        kick = f'<div class="kicker">{E(v["kicker"])}</div>' if v.get("kicker") else ""
        lines = "".join(f'<div class="ln">{words(l)}</div>' for l in v.get("lines", []))
        acc = f'<div class="ln acc">{E(v["accent"])}</div>' if v.get("accent") else ""
        inner = f'<div class="stack">{kick}{lines}{acc}</div>'
        if not first:
            A(".kicker", {"opacity": 0, "y": -30}, {"opacity": 1, "y": 0}, 0.0, 0.25)
            anim.append(f'tl.fromTo("#{sid} .w", {{opacity:0,y:70,scale:0.7}}, {{opacity:1,y:0,scale:1,duration:0.3,ease:"back.out(2.4)",stagger:0.07}}, {start + 0.05:.3f});')
        if v.get("accent"): A(".acc", {"scale": 0.6 if not first else 1.0, "opacity": 0 if not first else 1}, {"scale": 1, "opacity": 1}, 0.25 if not first else 0, 0.35, "back.out(2.2)")
        if first and v.get("accent"): A(".acc", {"scale": 1}, {"scale": 1.08}, 0.5, 0.14, "power2.out")
    elif ty == "number":
        shown = f'{v.get("prefix","")}{v["to"]:,}{v.get("suffix","")}' if isinstance(v["to"], int) else f'{v.get("prefix","")}{v["to"]}{v.get("suffix","")}'
        fs = min(300, int(1250 / max(len(shown), 1)))  # auto-fit so long numbers never leave the safe zone
        inner = (f'<div class="stack center"><div class="big" style="font-size:{fs}px" data-to="{v["to"]}">{E(v.get("prefix",""))}<span class="n">{v.get("from",0)}</span>{E(v.get("suffix",""))}</div>'
                 f'<div class="label">{E(v.get("label",""))}</div></div>')
        A(".big", {"opacity": 0, "scale": 0.85}, {"opacity": 1, "scale": 1}, 0, 0.25)
        anim.append(f'(function(){{const o={{v:{v.get("from",0)}}};const el=document.querySelector("#{sid} .n");'
                    f'tl.to(o,{{v:{v["to"]},duration:{min(1.2, dur*0.6):.2f},ease:"power2.out",onUpdate:()=>{{el.textContent=Number.isInteger({v["to"]})?Math.round(o.v).toLocaleString("en-US"):o.v.toFixed(1)}}}},{start+0.1:.3f});}})();')
        A(".label", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, 0.35, 0.25)
    elif ty == "stamp":
        lines = "".join(f'<div class="ln">{words(l)}</div>' for l in v.get("lines", []))
        inner = f'<div class="stack center">{lines}<div class="stamp">{E(v["stamp"])}</div></div>'
        anim.append(f'tl.fromTo("#{sid} .w", {{opacity:0,y:50}}, {{opacity:1,y:0,duration:0.25,ease:"power3.out",stagger:0.06}}, {start:.3f});')
        A(".stamp", {"opacity": 0, "scale": 2.6, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": -8}, 0.35, 0.22, "power4.in")
        A(".stamp", {"x": 0}, {"x": 8}, 0.58, 0.05, "none"); A(".stamp", {"x": 8}, {"x": 0}, 0.63, 0.05, "none")
    elif ty == "chart":
        down = v.get("dir", "up") == "down"
        pts = [(0, 300), (120, 260), (240, 280), (360, 200), (480, 220), (600, 120), (720, 60)]
        if down: pts = [(0, 80), (120, 60), (240, 110), (360, 100), (480, 210), (600, 260), (720, 340)]
        d = "M" + " L".join(f"{x},{y}" for x, y in pts); col = "#ff3b3b" if down else accent
        inner = (f'<div class="stack center"><div class="label top">{E(v.get("label",""))}</div>'
                 f'<svg width="760" height="380" viewBox="-20 0 760 380"><path d="{d}" fill="none" stroke="{col}" stroke-width="16" '
                 f'stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>'
                 f'<div class="end" style="color:{col}">{E(v.get("end",""))}</div></div>')
        A(".top", {"opacity": 0}, {"opacity": 1}, 0, 0.2)
        A("path", {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, 0.1, min(1.4, dur * 0.6), "power1.inOut")
        A(".end", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, min(1.4, dur * 0.6), 0.3)
    elif ty == "versus":
        (an, av), (bn, bv) = v["a"], v["b"]
        inner = (f'<div class="vs"><div class="side a"><div class="nm">{E(an)}</div><div class="val">{E(av)}</div></div>'
                 f'<div class="mid">vs</div><div class="side b"><div class="nm">{E(bn)}</div><div class="val acc">{E(bv)}</div></div></div>')
        A(".a", {"opacity": 0, "x": -80}, {"opacity": 1, "x": 0}, 0, 0.3); A(".b", {"opacity": 0, "x": 80}, {"opacity": 1, "x": 0}, 0.35, 0.3)
        A(".b .val", {"scale": 0.7}, {"scale": 1}, 0.55, 0.35, "back.out(2.5)")
    elif ty == "list":
        inner = '<div class="stack">' + "".join(f'<div class="item"><span class="acc">{j+1}</span> {E(t)}</div>' for j, t in enumerate(v["items"])) + "</div>"
        for j in range(len(v["items"])): A(f".item:nth-of-type({j+1})", {"opacity": 0, "x": -50}, {"opacity": 1, "x": 0}, 0.35 * j, 0.25)
    icon = v.get("icon") or b.get("icon")
    if icon:
        inner = f'<div class="iconwrap"><div class="icon">{E(icon)}</div></div>' + inner
        if first: A(".icon", {"scale": 1}, {"scale": 1.12}, 0.2, 0.18, "power2.out")
        else: A(".icon", {"scale": 0, "rotation": -25}, {"scale": 1, "rotation": 0}, 0.0, 0.45, "back.out(3)")
        bob = max(1, int(dur / 0.9))  # finite repeats (contract: no infinite repeat)
        anim.append(f'tl.fromTo("#{sid} .iconwrap", {{y:0}}, {{y:-22,duration:0.45,ease:"sine.inOut",yoyo:true,repeat:{bob*2-1}}}, {start+0.45:.3f});')
    # camera: slow push-in for the whole scene, entrance + whip exit
    anim.append(f'tl.fromTo("#{sid} .cam", {{scale:1}}, {{scale:1.07,duration:{dur:.3f},ease:"none"}}, {start:.3f});')
    if not first:
        ent = [({"x": 260, "rotation": 4, "opacity": 0}, {"x": 0, "rotation": 0, "opacity": 1}),
               ({"scale": 1.35, "opacity": 0}, {"scale": 1, "opacity": 1}),
               ({"y": 300, "opacity": 0}, {"y": 0, "opacity": 1})][i % 3]
        A(".mv", ent[0], {**ent[1]}, 0.0, 0.28, "expo.out")
    if not last:
        A(".mv", {"x": 0, "opacity": 1}, {"x": -320, "opacity": 0}, dur - 0.14, 0.14, "power2.in")
    div = (f'<div id="{sid}" class="scene clip" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="1">'
           f'<div class="mv"><div class="cam">{inner}</div></div></div>')
    return div, anim


CSS = """
:root{--acc:ACC;--bg:BG}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--bg)}
#root{position:relative;width:1080px;height:1920px;font-family:"Poppins",sans-serif;color:#fff;overflow:hidden}
#glow{position:absolute;left:-300px;top:200px;width:1680px;height:1300px;background:radial-gradient(closest-side,color-mix(in srgb,var(--acc) 34%,transparent),transparent);opacity:.55}
#grain{position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.025) 0 2px,transparent 2px 4px)}
#bar{position:absolute;left:0;top:0;height:12px;width:1080px;background:var(--acc);transform-origin:left center}
.scene{position:absolute;left:110px;top:300px;width:800px;height:760px;display:flex;align-items:center}
.stack{width:100%}.center{text-align:center}
.kicker{display:inline-block;font-weight:800;font-size:46px;letter-spacing:.08em;color:#111;background:var(--acc);padding:6px 22px;border-radius:10px;margin-bottom:26px}
.ln{font-weight:800;font-size:96px;line-height:1.04;letter-spacing:-.03em}
.acc{color:var(--acc)}
.ln.acc{font-size:150px;line-height:1.05}
.big{font-family:"Anton","Poppins",sans-serif;font-size:300px;line-height:1;color:var(--acc)}
.label{font-weight:700;font-size:58px;color:#d9d9de;margin-top:18px}
.label.top{margin:0 0 20px}
.stamp{display:inline-block;margin-top:40px;font-family:"Anton",sans-serif;font-size:220px;color:#ff3b3b;border:14px solid #ff3b3b;border-radius:24px;padding:0 44px;transform:rotate(-8deg)}
.end{font-weight:800;font-size:84px;margin-top:10px}
.vs{width:100%;display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center}
.nm{font-weight:700;font-size:52px;color:#cfcfd4}.val{font-family:"Anton",sans-serif;font-size:140px;line-height:1.0}
.mid{font-weight:800;font-size:44px;color:#777;margin:0}
.item{font-weight:800;font-size:72px;line-height:1.15;margin:18px 0}
.item .acc{font-family:"Anton",sans-serif;margin-right:18px}
.mv,.cam{width:100%;transform-origin:50% 50%}
.w{display:inline-block}
.iconwrap{text-align:center;margin-bottom:14px}
.icon{display:inline-block;font-family:"Noto Color Emoji";font-size:170px;line-height:1.1;filter:drop-shadow(0 18px 30px rgba(0,0,0,.55))}
.p{position:absolute;border-radius:50%;background:var(--acc);opacity:.0}
.wipe{position:absolute;top:-200px;left:0;width:700px;height:2400px;background:var(--acc);transform:translateX(-1400px) skewX(-18deg)}
"""


def build(story, times, total, outdir):
    acc = story.get("accent", "#FFD400"); bg = story.get("bg", "#0b0b0d")
    divs, anims = [], []
    for i, (b, (s, e)) in enumerate(zip(story["beats"], times)):
        last = i == len(times) - 1
        d, a = scene_html(i, b, s, (e - s) if not last else total - s, acc, last); divs.append(d); anims += a
    import random; rnd = random.Random(7); parts = []
    for k in range(16):
        x, y0, sz = rnd.randint(40, 1040), rnd.randint(900, 1900), rnd.randint(8, 22)
        parts.append(f'<div id="p{k}" class="p clip" data-start="0" data-duration="{total:.3f}" data-track-index="0" style="left:{x}px;top:{y0}px;width:{sz}px;height:{sz}px"></div>')
        anims.append(f'tl.fromTo("#p{k}", {{y:0,opacity:0}}, {{y:-{rnd.randint(700,1500)},opacity:{rnd.uniform(.15,.45):.2f},duration:{total:.3f},ease:"none"}}, 0);')
    wipes = []
    for i, (s0, _) in enumerate(times[1:], 1):
        if i % 2 == 1:
            wipes.append(f'<div id="wp{i}" class="wipe clip" data-start="{max(s0-0.16,0):.3f}" data-duration="0.34" data-track-index="4"></div>')
            anims.append(f'tl.fromTo("#wp{i}", {{x:-1400}}, {{x:1600,duration:0.34,ease:"power2.inOut"}}, {max(s0-0.16,0):.3f});')
    divs = parts + divs + wipes
    os.makedirs(f"{outdir}/hf/assets", exist_ok=True)
    subprocess.run(["cp", TPL, f"{outdir}/hf/assets/gsap.min.js"], check=True)
    page = f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script><style>{CSS.replace('ACC', acc).replace('BG', bg)}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920">
<div id="glow" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="0"></div>
<div id="grain" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="2"></div>
<div id="bar" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="3"></div>
{chr(10).join(divs)}
</div><script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#bar", {{scaleX: 0.02}}, {{scaleX: 1, duration: {total:.3f}, ease: "none"}}, 0);
tl.fromTo("#glow", {{x: 0, y: 0}}, {{x: 260, y: -160, duration: {total:.3f}, ease: "sine.inOut"}}, 0);
{chr(10).join(anims)}
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>"""
    open(f"{outdir}/hf/index.html", "w").write(page)
    open(f"{outdir}/hf/hyperframes.json", "w").write('{"paths":{"blocks":"compositions","components":"compositions/components","assets":"assets"}}')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("story"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--voice", default="am_michael"); ap.add_argument("--speed", type=float, default=1.1)
    ap.add_argument("--gap", type=float, default=0.12); ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--caption-style", default="pop")
    a = ap.parse_args(); story = json.load(open(a.story)); o = os.path.abspath(a.out); os.makedirs(o, exist_ok=True)
    wav = f"{o}/voice.wav"; times = voice(story["beats"], wav, a.voice, a.speed, a.gap); total = times[-1][1] + 0.6
    json.dump(times, open(f"{o}/beats_times.json", "w"))
    build(story, times, total, o)
    print(f"voice {times[-1][1]:.2f}s, {len(times)} beats -> {o}/hf/index.html", file=sys.stderr)
    if a.no_render: return
    env = {**os.environ, "PATH": f"{TOOLS}/node_modules/.bin:" + os.environ["PATH"]}
    subprocess.run(["hyperframes", "render", ".", "-o", f"{o}/motion.mp4"], cwd=f"{o}/hf", env=env, check=True,
                   stdout=subprocess.DEVNULL)
    py = sys.executable
    subprocess.run([py, "-I", f"{HERE}/transcribe.py", wav, "-o", f"{o}/voice.words.json"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([py, "-I", f"{HERE}/captions.py", f"{o}/voice.words.json", "-o", f"{o}/cap.ass", "--style", a.caption_style,
                    "--accent", story.get("caption_accent", "FFD400").lstrip("#"), "--y", "1180", "--size", "84"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([py, "-I", f"{HERE}/finish.py", f"{o}/motion.mp4", "--voice", wav, "--ass", f"{o}/cap.ass",
                    "-o", f"{o}/{story.get('slug','reel')}.mp4"], check=True)


if __name__ == "__main__":
    main()
