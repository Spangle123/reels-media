#!/usr/bin/env python3
"""v2 "cartoon" story reels: stickman characters act out the story, props fly, kinetic word captions,
moving sets, original SFX + music. HyperFrames (HTML+GSAP) render. v1 (story_reel.py) stays untouched.

Usage: python3 story_reel2.py story.json -o outdir [--voice am_michael] [--speed 1.18] [--music tension|phonk|clock]
Story JSON (v2). Optional top-level "theme": night (default) | paper (hand-drawn notebook) | neon (synthwave glow).
Per beat also: "bubble": {"A": "NO."} (short reactions/numbers only, never invented quotes of real people), "zoom": "B" (camera push on a character).
Actions also: meet (walk toward the other + handshake).
{ "slug": "...", "accent": "#E50914", "set": "city",
  "cast": {"A": {"label": "NETFLIX", "color": "#E50914", "x": 300, "tie": true},
           "B": {"label": "BLOCKBUSTER CEO", "color": "#1F5BFF", "x": 780, "flip": true}},
  "beats": [ {"say": "...", "set": "office",                       # optional per-beat set change
              "act": {"A": ["walk_in", "talk"], "B": ["laugh"]},   # actions run in sequence within the beat
              "prop": {"emoji": "💰", "do": "drop", "x": 540},       # optional
              "fx": {"type": "stamp", "text": "NO."},               # optional overlay: stamp|number|chart|title
              "hot": ["fifty", "million"] } ] }                     # optional extra caption keywords
Actions: idle, walk_in, run_in, exit, talk, point, shrug, laugh, celebrate, sad, fall, think, wave.
Props do: drop, pop, fly, rain, spin.   Sets: city, office, stage, plain.
"""
import argparse, html, json, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import story_reel as v1  # reuse voice()
from sfx import render_events

TOOLS = os.environ.get("REELS_TOOLS", os.path.expanduser("~/reels-tools"))
GSAP = os.path.join(TOOLS, "node_modules", "gsap", "dist", "gsap.min.js")
E = html.escape
W, H, GROUND, CAP_Y = 1080, 1920, 1170, 1390
BUBBLE_UP = 700


# ---------------- stickman ----------------
def fig_html(cid, c):
    col = c.get("color", "#FFC83D"); tie = '<div class="tie" style="background:%s"></div>' % col if c.get("tie") else ""
    return f"""<div id="f{cid}" class="fig clip" data-start="0" data-duration="DUR" data-track-index="4" style="left:{c.get('x', 540)}px;top:{GROUND}px">
 <div class="sc"><div class="flip" style="transform:scaleX({-1 if c.get('flip') else 1})"><div class="jump"><div class="tag" style="background:{col};transform:translateX(-50%) scaleX({-1 if c.get('flip') else 1})">{E(c.get('label', ''))}</div><div class="pel">
  <div class="leg l"><div class="shin"></div></div><div class="leg r"><div class="shin"></div></div>
  <div class="torso">{tie}<div class="head" style="border-color:{col}"><div class="eye a"></div><div class="eye b"></div><div class="mouth"></div></div>
   <div class="arm l"><div class="fore"></div></div><div class="arm r"><div class="fore"></div></div></div>
 </div></div></div></div></div>"""


def act(cid, name, t, d, c, rnd):
    """GSAP tweens (as JS lines) for one action of character cid from time t for duration d."""
    F = f"#f{cid}"; J = lambda s: f"{F} {s}"; out = []
    def tw(sel, frm, to, at, dur, ease="power2.out", extra=""):
        out.append(f'tl.fromTo("{sel}", {json.dumps(frm)}, {{...{json.dumps(to)}, duration:{dur:.3f}, ease:"{ease}"{extra}}}, {at:.3f});')
    def to(sel, props, at, dur, ease="power2.out", extra=""):
        out.append(f'tl.to("{sel}", {{...{json.dumps(props)}, duration:{dur:.3f}, ease:"{ease}"{extra}}}, {at:.3f});')
    rep = lambda per: max(1, int(d / per)) * 2 - 1
    rest = lambda at: [to(J(".arm.l"), {"rotation": 18}, at, .2), to(J(".arm.r"), {"rotation": -18}, at, .2),
                       to(J(".fore"), {"rotation": 0}, at, .2), to(J(".torso"), {"rotation": 0}, at, .2),
                       to(J(".head"), {"rotation": 0, "y": 0}, at, .2), to(J(".jump"), {"y": 0, "rotation": 0}, at, .2)]
    if name in ("walk_in", "run_in"):
        fast = name == "run_in"; side = -1 if c.get("flip") else 1; x0 = c.get("x", 540)
        dist = 700 * side; dur = min(d, 0.55 if fast else 0.9)
        tw(F, {"x": -dist}, {"x": 0}, t, dur, "power1.out", ",immediateRender:false")
        per = 0.16 if fast else 0.24
        n = max(1, int(dur / per)) * 2 - 1
        to(J(".leg.l"), {"rotation": 28}, t, per, "sine.inOut", f",yoyo:true,repeat:{n}")
        to(J(".leg.r"), {"rotation": -28}, t, per, "sine.inOut", f",yoyo:true,repeat:{n}")
        to(J(".arm.l"), {"rotation": -25}, t, per, "sine.inOut", f",yoyo:true,repeat:{n}")
        to(J(".arm.r"), {"rotation": 25}, t, per, "sine.inOut", f",yoyo:true,repeat:{n}")
        if fast: to(J(".torso"), {"rotation": 12}, t, .1)
        to(J(".leg"), {"rotation": 0}, t + dur, .1); rest(t + dur)
    elif name == "exit":
        side = 1 if c.get("flip") else -1
        to(F, {"x": 800 * side}, t, min(d, .7), "power2.in")
    elif name == "talk":
        to(J(".arm.r"), {"rotation": -110}, t, .18); to(J(".arm.r .fore"), {"rotation": -40}, t, .18)
        to(J(".arm.r .fore"), {"rotation": -10}, t + .18, .22, "sine.inOut", f",yoyo:true,repeat:{rep(.44)}")
        to(J(".head"), {"y": -6}, t, .2, "sine.inOut", f",yoyo:true,repeat:{rep(.4)}")
        to(J(".mouth"), {"scaleY": 2.4}, t, .12, "none", f",yoyo:true,repeat:{rep(.24)}")
    elif name == "point":
        to(J(".arm.r"), {"rotation": -90}, t, .15, "back.out(3)"); to(J(".arm.r .fore"), {"rotation": 0}, t, .15)
        to(J(".torso"), {"rotation": 6}, t, .15)
    elif name == "shrug":
        for s, a, f_ in (("l", 50, 110), ("r", -50, -110)):
            to(J(f".arm.{s}"), {"rotation": a}, t, .18, "back.out(2)"); to(J(f".arm.{s} .fore"), {"rotation": f_}, t, .18, "back.out(2)")
        to(J(".head"), {"rotation": -10}, t, .2); to(J(".jump"), {"y": -12}, t, .15, "sine.inOut", ",yoyo:true,repeat:1")
    elif name == "laugh":
        to(J(".torso"), {"rotation": -12}, t, .15)
        to(J(".arm.l"), {"rotation": -60}, t, .15); to(J(".arm.r"), {"rotation": 60}, t, .15)
        to(J(".arm.l .fore"), {"rotation": -90}, t, .15); to(J(".arm.r .fore"), {"rotation": 90}, t, .15)
        to(J(".jump"), {"y": -10}, t + .15, .08, "sine.inOut", f",yoyo:true,repeat:{rep(.16)}")
        to(J(".mouth"), {"scaleY": 3, "scaleX": 1.5}, t, .1)
    elif name == "celebrate":
        to(J(".arm.l"), {"rotation": 160}, t, .15, "back.out(2)"); to(J(".arm.r"), {"rotation": -160}, t, .15, "back.out(2)")
        to(J(".jump"), {"y": -90}, t + .1, .22, "power2.out", f",yoyo:true,repeat:{min(5, rep(.44))}")
        to(J(".mouth"), {"scaleY": 2.6}, t, .1)
    elif name == "sad":
        to(J(".torso"), {"rotation": 14}, t, .4, "power1.inOut"); to(J(".head"), {"rotation": 18, "y": 8}, t, .4)
        to(J(".arm.l"), {"rotation": 4}, t, .4); to(J(".arm.r"), {"rotation": -4}, t, .4)
        to(J(".mouth"), {"scaleY": .4, "y": 4}, t, .3)
    elif name == "fall":
        side = -1 if c.get("flip") else 1
        to(J(".jump"), {"rotation": 88 * side, "y": 20}, t + .1, .55, "bounce.out")
        to(J(".arm.l"), {"rotation": 120}, t, .2); to(J(".arm.r"), {"rotation": -120}, t, .2)
    elif name == "think":
        to(J(".arm.r"), {"rotation": -150}, t, .2); to(J(".arm.r .fore"), {"rotation": 150}, t, .2)
        to(J(".head"), {"rotation": -8}, t, .25)
    elif name == "wave":
        to(J(".arm.r"), {"rotation": -160}, t, .15); to(J(".arm.r .fore"), {"rotation": -30}, t, .15)
        to(J(".arm.r .fore"), {"rotation": 30}, t + .15, .2, "sine.inOut", f",yoyo:true,repeat:{rep(.4)}")
    elif name == "meet":
        side = -1 if c.get("flip") else 1
        to(F, {"x": 85 * side}, t, .45, "power2.out")
        n = 3
        to(J(".leg.l"), {"rotation": 22}, t, .15, "sine.inOut", f",yoyo:true,repeat:{n}")
        to(J(".leg.r"), {"rotation": -22}, t, .15, "sine.inOut", f",yoyo:true,repeat:{n}")
        to(J(".arm.r"), {"rotation": -80}, t + .4, .15); to(J(".arm.r .fore"), {"rotation": -10}, t + .4, .15)
        to(J(".arm.r"), {"rotation": -70}, t + .55, .12, "sine.inOut", f",yoyo:true,repeat:{rep(.24)}")
    else:  # idle breathing
        to(J(".torso"), {"rotation": 2}, t, .6, "sine.inOut", f",yoyo:true,repeat:{rep(1.2)}")
    return out


# ---------------- props / fx / sets ----------------
def prop_html(i, p, s, d, rnd):
    em = E(p["emoji"]); do = p.get("do", "pop"); x = p.get("x", 540); y = p.get("y", 640); js = []
    if do == "rain":
        items = []
        for k in range(14):
            xx = rnd.randint(60, 1000); dl = rnd.uniform(0, .6); sz = rnd.randint(70, 130)
            items.append(f'<div id="pr{i}_{k}" class="prop" style="left:{xx}px;top:-160px;font-size:{sz}px">{em}</div>')
            js.append(f'tl.fromTo("#pr{i}_{k}", {{y:0,rotation:{rnd.randint(-40,40)}}}, {{y:{rnd.randint(1500,2100)},rotation:{rnd.randint(-200,200)},duration:{rnd.uniform(1.4,2.2):.2f},ease:"power1.in"}}, {s+dl:.3f});')
        body = "".join(items)
    else:
        body = f'<div id="pr{i}" class="prop" style="left:{x}px;top:{y}px;font-size:{p.get("size", 190)}px">{em}</div>'
        sel = f"#pr{i}"
        if do == "drop": js.append(f'tl.fromTo("{sel}", {{y:-1100,rotation:-30}}, {{y:0,rotation:0,duration:.6,ease:"bounce.out"}}, {s:.3f});')
        elif do == "fly": js.append(f'tl.fromTo("{sel}", {{x:-900,y:120,rotation:-15}}, {{x:900,y:-160,rotation:10,duration:{min(d,1.6):.2f},ease:"power1.inOut"}}, {s:.3f});')
        elif do == "spin": js.append(f'tl.fromTo("{sel}", {{scale:0,rotation:-360}}, {{scale:1,rotation:0,duration:.6,ease:"back.out(2)"}}, {s:.3f});')
        else: js.append(f'tl.fromTo("{sel}", {{scale:0}}, {{scale:1,duration:.35,ease:"back.out(3)"}}, {s:.3f});')
        if do in ("drop", "pop", "spin"):
            js.append(f'tl.to("{sel}", {{y:"-=18",duration:.5,ease:"sine.inOut",yoyo:true,repeat:{max(1,int(d/1))*2-1}}}, {s+.6:.3f});')
    return f'<div class="clip pl" data-layout-allow-overlap data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="5">{body}</div>', js


def fx_html(i, f, s, d, accent):
    ty = f["type"]; js = []; sid = f"fx{i}"
    if ty == "stamp":
        body = f'<div class="stamp">{E(f["text"])}</div>'
        js.append(f'tl.fromTo("#{sid} .stamp", {{scale:3,opacity:0,rotation:-25}}, {{scale:1,opacity:1,rotation:-8,duration:.22,ease:"power4.in"}}, {s+.3:.3f});')
        js.append(f'tl.to("#cam", {{keyframes:{{x:[0,-22,18,-12,8,0],y:[0,10,-8,6,-3,0]}},duration:.32}}, {s+.52:.3f});')
    elif ty == "number":
        to_ = f["to"]; shown = f'{f.get("prefix","")}{to_:,}{f.get("suffix","")}' if isinstance(to_, int) else str(to_)
        fs = min(260, int(1150 / max(len(shown), 1)))
        body = f'<div class="num" style="font-size:{fs}px">{E(f.get("prefix",""))}<span class="n">{f.get("from",0)}</span>{E(f.get("suffix",""))}</div><div class="lbl">{E(f.get("label",""))}</div>'
        js.append(f'tl.fromTo("#{sid} .num", {{scale:.4,opacity:0}}, {{scale:1,opacity:1,duration:.3,ease:"back.out(2)"}}, {s:.3f});')
        js.append(f'(function(){{const o={{v:{f.get("from",0)}}};const el=document.querySelector("#{sid} .n");tl.to(o,{{v:{to_},duration:{min(1.0,d*.5):.2f},ease:"power2.out",onUpdate:()=>{{el.textContent=Math.round(o.v).toLocaleString("en-US")}}}},{s+.1:.3f});}})();')
    elif ty == "chart":
        down = f.get("dir", "up") == "down"; col = "#FF3B3B" if down else accent
        pts = [(0, 60), (130, 40), (260, 110), (390, 90), (520, 200), (650, 260), (780, 330)] if down else [(0, 330), (130, 280), (260, 300), (390, 200), (520, 220), (650, 110), (780, 40)]
        dd = "M" + " L".join(f"{x},{y}" for x, y in pts)
        body = (f'<div class="lbl">{E(f.get("label",""))}</div><svg width="820" height="380" viewBox="-20 0 820 380"><path d="{dd}" fill="none" stroke="{col}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>'
                f'<div class="end" style="color:{col}">{E(f.get("end",""))}</div>')
        js.append(f'tl.fromTo("#{sid} path", {{strokeDashoffset:1}}, {{strokeDashoffset:0,duration:{min(1.2,d*.6):.2f},ease:"power1.inOut"}}, {s+.1:.3f});')
        js.append(f'tl.fromTo("#{sid} .end", {{scale:0}}, {{scale:1,duration:.3,ease:"back.out(3)"}}, {s+min(1.2,d*.6):.3f});')
    else:  # title
        body = f'<div class="ttl">{E(f["text"])}</div>'
        js.append(f'tl.fromTo("#{sid} .ttl", {{scale:2.2,opacity:0}}, {{scale:1,opacity:1,duration:.25,ease:"power3.out"}}, {s+.05:.3f});')
    return f'<div id="{sid}" class="fx clip" data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="6">{body}</div>', js


def set_html(i, name, s, d, accent, rnd):
    if name == "city":
        b = "".join(f'<div class="bld" style="left:{x}px;width:{w}px;height:{h}px"></div>' for x, w, h in
                    [(rnd.randint(-40, 1100), rnd.randint(90, 200), rnd.randint(250, 640)) for _ in range(16)])
        inner = f'<div class="sky" style="background:linear-gradient(#0d1030,#2a1640 60%,{accent}44)"></div><div class="city">{b}</div>'
    elif name == "office":
        win = "".join(f'<div class="win" style="left:{140+c*270}px;top:{360+r*230}px"></div>' for r in range(2) for c in range(3))
        inner = f'<div class="sky" style="background:linear-gradient(#1b1d24,#2a2d36)"></div>{win}<div class="desk"></div>'
    elif name == "stage":
        inner = f'<div class="sky" style="background:radial-gradient(60% 50% at 50% 55%,{accent}55,#0b0b0d 70%)"></div><div class="spot"></div>'
    else:
        inner = f'<div class="sky" style="background:radial-gradient(90% 60% at 50% 45%,{accent}40,#0b0b0d 75%)"></div>'
    js = [f'tl.fromTo("#set{i} .city", {{x:0}}, {{x:-120,duration:{d:.3f},ease:"none"}}, {s:.3f});'] if name == "city" else []
    if name == "stage": js.append(f'tl.fromTo("#set{i} .spot", {{x:-200}}, {{x:200,duration:{max(d,.5):.3f},ease:"sine.inOut"}}, {s:.3f});')
    return f'<div id="set{i}" class="set clip" data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="1">{inner}<div class="floor"></div></div>', js


CSS = """
@font-face{font-family:'Permanent Marker';src:url(assets/fonts/pm.woff2) format('woff2')}
@font-face{font-family:'Bangers';src:url(assets/fonts/bangers.woff2) format('woff2')}
.bubble{position:absolute;transform:translate(-50%,-100%);background:#fff;color:#111;border:6px solid #111;border-radius:40px;padding:14px 30px;
 font-family:'Bangers',sans-serif;font-size:74px;letter-spacing:.02em;white-space:nowrap}
.bubble::after{content:"";position:absolute;left:50%;bottom:-34px;border:18px solid transparent;border-top:20px solid #111;transform:translateX(-50%)}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden;background:#0b0b0d}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Poppins,sans-serif;color:#fff}
#cam{position:absolute;inset:0;transform-origin:50% 60%}
.set{position:absolute;inset:0}.sky{position:absolute;inset:0}
.floor{position:absolute;left:-100px;right:-100px;top:GROUNDpx;height:900px;background:linear-gradient(#20222b,#0b0b0d);border-top:6px solid #3a3d48}
.city{position:absolute;left:0;top:0;width:1400px;height:GROUNDpx}.bld{position:absolute;bottom:0;background:#141629;border-top:4px solid #2c2f55;
 background-image:repeating-linear-gradient(0deg,transparent 0 26px,#ffd76a22 26px 36px)}
.win{position:absolute;width:220px;height:180px;border:10px solid #3a3d48;background:linear-gradient(#5f86c9,#9ec3ff)}
.desk{position:absolute;left:330px;top:1040px;width:420px;height:24px;background:#6b4b2f;border-radius:6px}
.spot{position:absolute;left:240px;top:-200px;width:600px;height:1500px;background:linear-gradient(#ffffff22,transparent);clip-path:polygon(40% 0,60% 0,100% 100%,0 100%)}
.fig{position:absolute;width:0;height:0}.sc{position:absolute;left:0;top:0;transform:scale(1.22);transform-origin:0 0}.flip,.jump{position:absolute;left:0;top:0;transform-origin:0 0}
.pel{position:absolute;left:0;top:-210px;width:0;height:0}
.torso{position:absolute;left:-7px;bottom:0;width:14px;height:150px;background:#f4f1ea;border-radius:7px;transform-origin:50% 100%}
.tie{position:absolute;left:-4px;top:14px;width:22px;height:70px;clip-path:polygon(50% 0,100% 15%,70% 100%,30% 100%,0 15%)}
.head{position:absolute;left:-41px;top:-92px;width:96px;height:96px;border-radius:50%;background:#0b0b0d;border:12px solid #f4f1ea}
.eye{position:absolute;top:28px;width:11px;height:15px;background:#f4f1ea;border-radius:6px}.eye.a{left:24px}.eye.b{left:47px}
.mouth{position:absolute;left:28px;top:52px;width:22px;height:6px;background:#f4f1ea;border-radius:4px;transform-origin:50% 0}
.arm{position:absolute;left:0;top:12px;width:14px;height:92px;background:#f4f1ea;border-radius:7px;transform-origin:50% 7px}
.arm.l{transform:rotate(18deg)}.arm.r{transform:rotate(-18deg)}
.fore{position:absolute;left:0;top:82px;width:14px;height:86px;background:#f4f1ea;border-radius:7px;transform-origin:50% 7px}
.leg{position:absolute;left:-7px;top:-4px;width:14px;height:108px;background:#f4f1ea;border-radius:7px;transform-origin:50% 7px}
.leg.l{transform:rotate(8deg)}.leg.r{transform:rotate(-8deg)}
.shin{position:absolute;left:0;top:98px;width:14px;height:110px;background:#f4f1ea;border-radius:7px;transform-origin:50% 7px}
.tag{position:absolute;left:0;top:-560px;white-space:nowrap;font-weight:800;font-size:34px;color:#0b0b0d;padding:6px 18px;border-radius:999px}
.pl{position:absolute;inset:0}.prop{position:absolute;font-family:"Noto Color Emoji";transform:translate(-50%,-50%);line-height:1;filter:drop-shadow(0 16px 24px rgba(0,0,0,.6))}
.fx{position:absolute;left:110px;top:250px;width:860px;height:480px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.stamp{font-family:Anton,sans-serif;font-size:220px;color:#FF3B3B;border:16px solid #FF3B3B;border-radius:26px;padding:0 50px;background:#0b0b0dcc}
.num{font-family:Anton,sans-serif;line-height:1;color:ACC;text-shadow:0 10px 0 #000}.lbl{font-weight:800;font-size:54px;color:#e8e8ee;text-shadow:0 4px 0 #000}
.end{font-weight:800;font-size:76px;text-shadow:0 5px 0 #000}
.ttl{font-family:Anton,sans-serif;font-size:150px;line-height:1;color:ACC;text-shadow:0 10px 0 #000}
.cap{position:absolute;left:60px;right:60px;top:CAPYpx;transform:translateY(-50%);text-align:center;font-family:Anton,sans-serif;font-size:118px;line-height:1.02;
 text-transform:uppercase;color:#fff;-webkit-text-stroke:10px #000;paint-order:stroke fill;text-shadow:0 8px 0 #000}
.cap .hot{color:#FFC83D}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#vig{position:absolute;inset:0;background:radial-gradient(75% 60% at 50% 50%,transparent 55%,rgba(0,0,0,.55))}
#bar{position:absolute;left:0;top:0;height:12px;width:1080px;background:ACC;transform-origin:left center}
"""


THEMES = {
 "night": "",
 "paper": """
#root{background:#f6f1e3}
.set .sky{background:#f6f1e3 !important;background-image:repeating-linear-gradient(0deg,transparent 0 58px,#9db7e8 58px 61px) !important}
.set::after{content:"";position:absolute;left:120px;top:0;bottom:0;width:4px;background:#e57373}
.bld,.win,.desk,.spot,.city{display:none}
.floor{background:transparent !important;border-top:7px solid #1b1b1b !important;border-radius:0}
.torso,.arm,.fore,.leg,.shin{background:#1b1b1b !important}
.head{background:#f6f1e3 !important;border-color:#1b1b1b !important}.eye,.mouth{background:#1b1b1b !important}
.cap{font-family:'Permanent Marker',sans-serif;color:#1b1b1b;-webkit-text-stroke:0;text-shadow:none;font-size:104px}
.cap .hot{color:#1b1b1b;background:linear-gradient(transparent 35%,#ffe14d 35%,#ffe14d 85%,transparent 85%)}
.stamp{background:#f6f1e3 !important;font-family:'Permanent Marker',sans-serif}
.num,.ttl{font-family:'Permanent Marker',sans-serif;text-shadow:4px 4px 0 #1b1b1b33}.lbl,.end{color:#1b1b1b;text-shadow:none}
#vig{background:radial-gradient(80% 65% at 50% 50%,transparent 60%,rgba(120,90,40,.25))}
.bubble{border-color:#1b1b1b}
""",
 "neon": """
#root{background:#07001a}
.set .sky{background:radial-gradient(80% 50% at 50% 30%,#3a0a6b,#07001a 70%) !important}
.bld{background:transparent !important;border:4px solid #ff2bd6 !important;box-shadow:0 0 18px #ff2bd6;background-image:none !important}
.win{border-color:#00e5ff;background:#07001a;box-shadow:0 0 16px #00e5ff}.desk{background:#00e5ff;box-shadow:0 0 16px #00e5ff}
.floor{background:#07001a !important;border-top:6px solid #ff2bd6 !important;box-shadow:0 -6px 30px #ff2bd6;
 background-image:repeating-linear-gradient(90deg,#ff2bd655 0 4px,transparent 4px 120px),repeating-linear-gradient(0deg,#ff2bd655 0 4px,transparent 4px 90px) !important}
.torso,.arm,.fore,.leg,.shin{background:#00e5ff !important;box-shadow:0 0 14px #00e5ff,0 0 4px #fff}
.head{background:#07001a !important;border-color:#00e5ff !important;box-shadow:0 0 18px #00e5ff}.eye,.mouth{background:#00e5ff !important}
.cap{-webkit-text-stroke:0;color:#fff;text-shadow:0 0 18px #ff2bd6,0 0 40px #ff2bd6,0 6px 0 #000}
.cap .hot{color:#00e5ff;text-shadow:0 0 18px #00e5ff,0 0 40px #00e5ff}
.num,.ttl{text-shadow:0 0 24px currentColor}
"""}


def chunks_from_words(words, hot_set):
    out = []; cur = []
    for i, w in enumerate(words):
        cur.append(w); txt = " ".join(x["w"] for x in cur)
        gap = words[i + 1]["s"] - w["e"] if i + 1 < len(words) else 9
        if len(cur) >= 3 or len(txt) > 13 or re.search(r"[.!?,;:]$", w["w"]) or gap > .3:
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for k, c in enumerate(out):
        s = c[0]["s"]; e = out[k + 1][0]["s"] if k + 1 < len(out) else c[-1]["e"] + .4
        toks = []
        for w in c:
            clean = re.sub(r"[^\w$]", "", w["w"]).lower()
            hot = bool(re.search(r"[\d$]", w["w"])) or clean in hot_set
            toks.append((w["w"], hot))
        res.append((s, max(e, s + .2), toks))
    return res


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("story"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--voice", default="am_michael"); ap.add_argument("--speed", type=float, default=1.18)
    ap.add_argument("--music", default="tension"); ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--gap", type=float, default=0.08); ap.add_argument("--tail", type=float, default=0.7)
    ap.add_argument("--music-db", default="-17"); ap.add_argument("--timer", type=int, default=0, help="show a countdown timer pill from N seconds to 0"); ap.add_argument("--punch", action="store_true", help="v4: slam-in hook at 0s + constant camera drift")
    a = ap.parse_args(); st = json.load(open(a.story)); o = os.path.abspath(a.out); os.makedirs(f"{o}/hf/assets", exist_ok=True)
    rnd = random.Random(st.get("seed", 11)); acc = st.get("accent", "#FFC83D")
    wav = f"{o}/voice.wav"; times = v1.voice(st["beats"], wav, a.voice, a.speed, a.gap); total = times[-1][1] + a.tail
    py = sys.executable
    subprocess.run([py, "-I", f"{HERE}/transcribe.py", wav, "-o", f"{o}/voice.words.json"], check=True, stdout=subprocess.DEVNULL)
    words = json.load(open(f"{o}/voice.words.json"))["words"]
    hot = set()
    for b in st["beats"]: hot |= {h.lower() for h in b.get("hot", [])}
    for c in st.get("cast", {}).values(): hot |= {t.lower() for t in re.findall(r"\w+", c.get("label", "")) if len(t) > 3}
    divs, js, sfx = [], [], [(0.0, "impact", .55)]
    cast = st.get("cast", {})
    for cid, c in cast.items(): divs.append(fig_html(cid, c).replace("DUR", f"{total:.3f}"))
    cur_set = st.get("set", "plain"); set_start = 0.0; set_i = 0
    def close_set(end):
        nonlocal set_i
        h_, j_ = set_html(set_i, cur_set, set_start, end - set_start, acc, rnd); divs.insert(0, h_); js.extend(j_); set_i += 1
    for i, (b, (s, e)) in enumerate(zip(st["beats"], times)):
        d = (e - s) if i < len(times) - 1 else total - s
        if b.get("set") and b["set"] != cur_set and i > 0:
            close_set(s); cur_set = b["set"]; set_start = s
        elif b.get("set") and i == 0: cur_set = b["set"]
        if a.punch:  # v4: never a still frame — slow push every beat, hard slam + shake on the hook
            if i == 0:
                js.append('tl.fromTo("#cam", {scale:1.35,rotation:-3}, {scale:1,rotation:0,duration:.35,ease:"expo.out"}, 0);')
                js.append('tl.fromTo("#cam", {x:-14}, {x:0,duration:.05,repeat:5,yoyo:true,ease:"none",immediateRender:false}, .3);')
            js.append(f'tl.fromTo("#root", {{scale:1}}, {{scale:1.07,duration:{d:.3f},ease:"none",immediateRender:false}}, {s:.3f});')
        if i > 0:
            js.append(f'tl.fromTo("#flash", {{opacity:.5}}, {{opacity:0,duration:.16,ease:"power1.out",immediateRender:false}}, {s:.3f});')
            js.append(f'tl.fromTo("#cam", {{scale:1.14,rotation:{rnd.choice([-2,2])}}}, {{scale:1,rotation:0,duration:.45,ease:"expo.out",immediateRender:false}}, {s:.3f});')
            sfx.append((max(0, s - .15), "whoosh", .45))
        for cid, acts in (b.get("act") or {}).items():
            if cid not in cast: continue
            acts = acts if isinstance(acts, list) else [acts]; seg = d / len(acts)
            for k, nm in enumerate(acts):
                if i == 0 and k == 0 and nm in ("walk_in", "run_in"): nm = "idle"  # frame 0 = thumbnail: everyone on screen
                js.extend(act(cid, nm, s + k * seg, seg, cast[cid], rnd))
                if nm in ("walk_in", "run_in"):
                    sfx += [(s + k * seg + q * .2, "tick", .5) for q in range(4)]
                if nm == "fall": sfx.append((s + k * seg + .35, "impact", .6))
                if nm == "celebrate": sfx.append((s + k * seg, "ding", .35))
                if nm == "laugh": sfx.append((s + k * seg, "pop", .3))
        for cid, txt in (b.get("bubble") or {}).items():
            if cid not in cast: continue
            bx = cast[cid].get("x", 540) + (85 if cid in [k for k, v in (b.get("act") or {}).items() if "meet" in (v if isinstance(v, list) else [v])] and not cast[cid].get("flip") else 0)
            bid = f"bb{i}{cid}"
            divs.append(f'<div id="{bid}" class="bubble clip" data-start="{s+.15:.3f}" data-duration="{max(d-.15,.3):.3f}" data-track-index="7" data-layout-allow-overlap style="left:{bx}px;top:{GROUND-BUBBLE_UP}px">{E(txt)}</div>')
            if i > 0 or s > 0: js.append(f'tl.fromTo("#{bid}", {{scale:0}}, {{scale:1,duration:.25,ease:"back.out(3)"}}, {s+.15:.3f});')
            sfx.append((s + .15, "pop", .35))
        if b.get("zoom") in cast:
            zx = cast[b["zoom"]].get("x", 540); zy = GROUND - 420
            js.append(f'tl.to("#cam", {{scale:1.55, transformOrigin:"{zx}px {zy}px", duration:.35, ease:"power3.out"}}, {s+.45:.3f});')
            js.append(f'tl.to("#cam", {{scale:1, duration:.25, ease:"power2.in"}}, {s+d-.25:.3f});')
            sfx.append((s + .45, "whoosh", .3))
        if b.get("prop"):
            h_, j_ = prop_html(i, b["prop"], s, d, rnd); divs.append(h_); js.extend(j_)
            sfx.append((s + (.45 if b["prop"].get("do") == "drop" else .05), {"drop": "impact", "fly": "whoosh", "rain": "ding"}.get(b["prop"].get("do"), "pop"), .4))
        if b.get("fx"):
            f = b["fx"]; h_, j_ = fx_html(i, f, s, d, acc); divs.append(h_)
            js.extend(j_ if i > 0 else [x for x in j_ if "scale:2.2" not in x and "scale:.4" not in x])
            if f["type"] == "stamp": sfx.append((s + .5, "impact", .85))
            if f["type"] == "number": sfx += [(s + .1 + q * .07, "tick", .3) for q in range(int(min(1.0, d * .5) / .07))] + [(s + .1 + min(1.0, d * .5), "ding", .5)]
            if f["type"] == "chart": sfx.append((s + .05, "riser", .3))
            if f["type"] == "title": sfx.append((s + .05, "pop", .45))
    close_set(total)
    last_pop = -9
    for k, (s, e, toks) in enumerate(chunks_from_words(words, hot)):
        inner = " ".join(f'<span class="hot">{E(w)}</span>' if h else E(w) for w, h in toks)
        divs.append(f'<div id="c{k}" class="cap clip" data-start="{s:.3f}" data-duration="{e-s:.3f}" data-track-index="7">{inner}</div>')
        if s > 0.05:
            js.append(f'tl.fromTo("#c{k}", {{scale:1.45,opacity:0,rotation:{rnd.uniform(-4,4):.1f}}}, {{scale:1,opacity:1,rotation:0,duration:.12,ease:"power3.out"}}, {s:.3f});')
        if any(h for _, h in toks) and s - last_pop > .6: sfx.append((s, "pop", .28)); last_pop = s
    subprocess.run(["cp", GSAP, f"{o}/hf/assets/gsap.min.js"], check=True)
    css = (CSS + THEMES.get(st.get("theme", "night"), "")).replace("GROUND", str(GROUND)).replace("CAPY", str(CAP_Y)).replace("ACC", acc)
    os.makedirs(f"{o}/hf/assets/fonts", exist_ok=True)
    for src, dst in [("permanent-marker/files/permanent-marker-latin-400-normal.woff2", "pm.woff2"), ("bangers/files/bangers-latin-400-normal.woff2", "bangers.woff2")]:
        subprocess.run(["cp", os.path.join(TOOLS, "node_modules/@fontsource", src), f"{o}/hf/assets/fonts/{dst}"], check=True)
    if st.get("theme") == "paper":  # hand-drawn "boiling line" jitter, 8 fps steps
        js.append(f'tl.to("#cam", {{rotation:0.5, duration:0.125, ease:"steps(1)", yoyo:true, repeat:{int(total/0.125)}}}, 0);')
    page = f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920">
<div id="cam" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="0">
{chr(10).join(d_ for d_ in divs if 'class="cap' not in d_ and 'class="fx clip' not in d_)}
</div>
{chr(10).join(d_ for d_ in divs if 'class="fx clip' in d_)}
<div id="vig" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="8"></div>
{chr(10).join(d_ for d_ in divs if 'class="cap' in d_)}
<div id="flash" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="9"></div>
<div id="bar" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="10"></div>
{f'<div id="timer" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="11" style="position:absolute;left:390px;width:300px;text-align:center;top:28px;z-index:60;padding:8px 0;border-radius:40px;background:#E53935;color:#fff;font:900 60px Poppins,sans-serif;letter-spacing:2px;box-shadow:0 8px 0 rgba(0,0,0,.35);border:5px solid #fff">00:{a.timer:02d}</div>' if a.timer else ''}
</div><script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#bar", {{scaleX:0.02}}, {{scaleX:1,duration:{total:.3f},ease:"none"}}, 0);
{f'(function(){{const o={{v:{a.timer}}};const el=document.getElementById("timer");tl.to(o,{{v:0,duration:{total:.3f},ease:"none",onUpdate:()=>{{const n=Math.ceil(o.v);el.textContent="00:"+String(n).padStart(2,"0");}}}},0);tl.to("#timer",{{scale:1.12,duration:.25,yoyo:true,repeat:{max(1,int(total/0.5))-1},ease:"sine.inOut"}},0);}})();' if a.timer else ''}
{chr(10).join(js)}
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>"""
    open(f"{o}/hf/index.html", "w").write(page)
    open(f"{o}/hf/hyperframes.json", "w").write('{"paths":{"blocks":"compositions","components":"compositions/components","assets":"assets"}}')
    render_events(sfx, total, f"{o}/sfx.wav")
    subprocess.run(["python3", "-I", f"{HERE}/music.py", "-o", f"{o}/bed.wav", "--seconds", f"{total+1:.1f}", "--style", a.music, "--seed", str(rnd.randint(1, 99))], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-i", f"{o}/sfx.wav", "-filter_complex",
                    "[0]aresample=48000[a];[1]aresample=48000,volume=0.6[b];[a][b]amix=inputs=2:normalize=0:duration=longest",
                    "-ac", "2", f"{o}/voice_sfx.wav"], check=True)
    print(f"{len(times)} beats, {total:.1f}s -> {o}/hf/index.html", file=sys.stderr)
    if a.no_render: return
    env = {**os.environ, "PATH": f"{TOOLS}/node_modules/.bin:" + os.environ["PATH"]}
    subprocess.run(["hyperframes", "render", ".", "-o", f"{o}/motion.mp4"], cwd=f"{o}/hf", env=env, check=True, stdout=subprocess.DEVNULL)
    subprocess.run([py, "-I", f"{HERE}/finish.py", f"{o}/motion.mp4", "--voice", f"{o}/voice_sfx.wav", "--music", f"{o}/bed.wav",
                    "--music-db", a.music_db, "-o", f"{o}/{st.get('slug','reel')}.mp4"], check=True)


if __name__ == "__main__":
    main()
