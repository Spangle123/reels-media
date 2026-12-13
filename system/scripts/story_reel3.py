#!/usr/bin/env python3
"""v3 "flat cartoon" story reels. Same story JSON as v2 (story_reel2.py) but:
- illustrated cartoon characters (thick limbs, faces with blinking eyes/brows, hair, clothes, shoes)
- full-bleed illustrated sets: city (dusk skyline, clouds, street), office (window, shelf, plant, desk), boardroom (screen + table)
- small single-line captions low in the frame (never over the characters); fx (stamp/number/title/chart) in a band above the heads
Cast fields (all optional): label, x, flip, tie, shirt, pants, skin, hair, hairstyle (short|long|bald|cap|bun), color (tag colour).
Usage: python3 story_reel3.py story.json -o outdir [--music tension|phonk|clock]
"""
import os, sys, random

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import story_reel2 as v2

E = v2.E
v2.GROUND, v2.CAP_Y, v2.BUBBLE_UP = 1250, 1345, 860


def fig_html(cid, c):
    sk = c.get("skin", "#F1C27D"); hr = c.get("hair", "#3B2416"); sh = c.get("shirt", c.get("color", "#2F6BFF"))
    pa = c.get("pants", "#2B2F3A"); hs = c.get("hairstyle", "short"); col = c.get("color", sh)
    tie = f'<div class="tie" style="background:{c.get("tiecolor", "#C62828")}"></div>' if c.get("tie") else ""
    hair = {"short": f'<div class="hair short" style="background:{hr}"></div>',
            "long": f'<div class="hair long" style="background:{hr}"></div><div class="hair longb" style="background:{hr}"></div>',
            "bun": f'<div class="hair short" style="background:{hr}"></div><div class="hair bun" style="background:{hr}"></div>',
            "cap": f'<div class="hair cap" style="background:{col}"></div><div class="hair brim" style="background:{col}"></div>',
            "bald": ""}.get(hs, "")
    flip = -1 if c.get("flip") else 1
    return f"""<div id="f{cid}" class="fig clip" data-start="0" data-duration="DUR" data-track-index="4" style="left:{c.get('x', 540)}px;top:{v2.GROUND}px">
 <div class="sc"><div class="flip" style="transform:scaleX({flip})"><div class="jump">
  <div class="tag" style="background:{col};transform:translateX(-50%) scaleX({flip})">{E(c.get('label', ''))}</div>
  <div class="shadow"></div>
  <div class="pel">
   <div class="leg l" style="background:{pa}"><div class="shin" style="background:{pa}"><div class="shoe"></div></div></div>
   <div class="leg r" style="background:{pa}"><div class="shin" style="background:{pa}"><div class="shoe"></div></div></div>
   <div class="torso" style="background:{sh}"><div class="collar"></div>{tie}
    <div class="arm l" style="background:{sh}"><div class="fore" style="background:{sh}"><div class="hand" style="background:{sk}"></div></div></div>
    <div class="arm r" style="background:{sh}"><div class="fore" style="background:{sh}"><div class="hand" style="background:{sk}"></div></div></div>
    <div class="head" style="background:{sk}">{hair}<div class="brow a"></div><div class="brow b"></div>
     <div class="eye a"><div class="pupil"></div></div><div class="eye b"><div class="pupil"></div></div><div class="mouth"></div></div>
   </div>
  </div></div></div></div></div>"""


_old_act = v2.act


def act(cid, name, t, d, c, rnd):
    out = _old_act(cid, name, t, d, c, rnd)
    F = f"#f{cid}"
    # blink once per action, brows for emotion
    out.append(f'tl.to("{F} .eye", {{scaleY:0.1, duration:.06, yoyo:true, repeat:1, ease:"none"}}, {t + min(d * .55, 1.2):.3f});')
    brow = {"sad": (18, -18), "laugh": (-10, 10), "celebrate": (-14, 14), "think": (12, -4), "shrug": (-12, 12), "fall": (20, -20)}.get(name)
    if brow:
        out.append(f'tl.to("{F} .brow.a", {{rotation:{brow[0]}, y:-4, duration:.15}}, {t:.3f});')
        out.append(f'tl.to("{F} .brow.b", {{rotation:{brow[1]}, y:-4, duration:.15}}, {t:.3f});')
    else:
        out.append(f'tl.to("{F} .brow", {{rotation:0, y:0, duration:.15}}, {t:.3f});')
    return out


def _bld(rnd, n, hmin, hmax, wmin, wmax, color, lit):
    out = []
    for _ in range(n):
        x = rnd.randint(-60, 1180); w = rnd.randint(wmin, wmax); h = rnd.randint(hmin, hmax)
        win = f"background-image:repeating-linear-gradient(90deg,transparent 0 14px,{lit} 14px 30px,transparent 30px 44px),repeating-linear-gradient(0deg,transparent 0 22px,{color} 22px 40px);" if lit else ""
        out.append(f'<div class="b" style="left:{x}px;width:{w}px;height:{h}px;background-color:{color};{win}"></div>')
    return "".join(out)


def set_html(i, name, s, d, accent, rnd):
    G = v2.GROUND; js = []
    if name == "office":
        books = "".join(f'<div class="book" style="left:{12+k*26}px;height:{rnd.randint(70,96)}px;background:{rnd.choice(["#E57373","#64B5F6","#FFD54F","#81C784","#BA68C8","#FF8A65"])}"></div>' for k in range(9))
        inner = f"""<div class="wall" style="background:linear-gradient(#F4E3C8,#E9CFA6)"></div>
<div class="window"><div class="wsky"></div><div class="wcity">{_bld(rnd,9,120,300,50,110,'#5C6B8A','#FFE08255')}</div></div>
<div class="shelf">{books}</div><div class="shelf s2">{books}</div>
<div class="plant"><div class="pot"></div><div class="leaf l1"></div><div class="leaf l2"></div><div class="leaf l3"></div></div>
<div class="lamp"></div>
<div class="floor wood"></div>
<div class="desk"><div class="laptop"></div><div class="mug"></div></div>"""
        js.append(f'tl.fromTo("#set{i} .wcity", {{x:0}}, {{x:-40,duration:{d:.3f},ease:"none"}}, {s:.3f});')
    elif name == "boardroom":
        inner = f"""<div class="wall" style="background:linear-gradient(#3E2A1E,#5A3E2B)"></div><div class="panels"></div>
<div class="screen"><svg width="520" height="260" viewBox="0 0 520 260"><path d="M20 220 L120 190 L220 200 L320 120 L420 140 L500 40" fill="none" stroke="{accent}" stroke-width="12" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg></div>
<div class="floor carpet"></div>
<div class="table"></div>"""
        js.append(f'tl.fromTo("#set{i} .screen path", {{strokeDashoffset:1}}, {{strokeDashoffset:0,duration:{min(d,2):.2f},ease:"power1.inOut"}}, {s:.3f});')
    else:  # city / street (default)
        clouds = "".join(f'<div class="cloud" style="left:{rnd.randint(-100,900)}px;top:{rnd.randint(160,420)}px;transform:scale({rnd.uniform(.7,1.3):.2f})"></div>' for _ in range(4))
        inner = f"""<div class="sky" style="background:linear-gradient(#2B3A67 0%,#7B4B94 38%,#F28C6B 72%,#FFC67A 100%)"></div>
<div class="sun"></div><div class="clouds">{clouds}</div>
<div class="layer far">{_bld(rnd,12,300,620,80,160,'#6A5A8C',None)}</div>
<div class="layer mid">{_bld(rnd,10,240,520,90,170,'#45406B','#FFD27A66')}</div>
<div class="layer near">{_bld(rnd,7,180,380,110,200,'#2C2A4A','#FFC86E99')}</div>
<div class="floor street"></div><div class="lamp l1"></div><div class="lamp l2"></div>"""
        js += [f'tl.fromTo("#set{i} .clouds", {{x:0}}, {{x:160,duration:{d:.3f},ease:"none"}}, {s:.3f});',
               f'tl.fromTo("#set{i} .far", {{x:0}}, {{x:-30,duration:{d:.3f},ease:"none"}}, {s:.3f});',
               f'tl.fromTo("#set{i} .mid", {{x:0}}, {{x:-70,duration:{d:.3f},ease:"none"}}, {s:.3f});',
               f'tl.fromTo("#set{i} .near", {{x:0}}, {{x:-130,duration:{d:.3f},ease:"none"}}, {s:.3f});']
    return f'<div id="set{i}" class="set clip" data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="1">{inner}</div>', js


CSS3 = """
@font-face{font-family:'Bangers';src:url(assets/fonts/bangers.woff2) format('woff2')}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden;background:#111}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Poppins,sans-serif;color:#fff}
#cam{position:absolute;inset:0;transform-origin:50% 55%}
.set{position:absolute;inset:0;overflow:hidden}.sky,.wall{position:absolute;inset:0}
.sun{position:absolute;left:640px;top:560px;width:260px;height:260px;border-radius:50%;background:radial-gradient(#FFF3C4,#FFC67A 60%,transparent 70%)}
.clouds{position:absolute;inset:0}.cloud{position:absolute;width:260px;height:70px;background:#FFE7D6;border-radius:40px;opacity:.85}
.cloud::before{content:"";position:absolute;left:50px;top:-40px;width:120px;height:90px;background:#FFE7D6;border-radius:50%}
.layer{position:absolute;left:0;top:0;width:1400px;height:GROUNDpx}.b{position:absolute;bottom:0;border-radius:6px 6px 0 0}
.floor{position:absolute;left:-60px;right:-60px;top:GROUNDpx;height:900px}
.street{background:linear-gradient(#3A3550 0,#3A3550 40px,#2A2738 40px);border-top:10px solid #57507A}
.street::after{content:"";position:absolute;left:0;right:0;top:150px;height:14px;background:repeating-linear-gradient(90deg,#FFD54F 0 90px,transparent 90px 170px)}
.lamp.l1,.lamp.l2{position:absolute;top:760px;width:14px;height:490px;background:#1E1C2E}.lamp.l1{left:70px}.lamp.l2{left:990px}
.lamp.l1::before,.lamp.l2::before{content:"";position:absolute;left:-22px;top:-30px;width:58px;height:34px;border-radius:18px;background:#FFE9A8;box-shadow:0 0 60px 20px #FFD27A88}
.window{position:absolute;left:330px;top:300px;width:600px;height:520px;border:22px solid #FFFFFF;border-radius:10px;overflow:hidden;box-shadow:0 10px 0 #C9A97A}
.wsky{position:absolute;inset:0;background:linear-gradient(#7EC8F2,#CDEBFF)}.wcity{position:absolute;left:0;top:0;width:700px;height:480px}
.shelf{position:absolute;left:40px;top:420px;width:250px;height:20px;background:#8D5A3A}.shelf.s2{top:600px}
.book{position:absolute;bottom:20px;width:22px;border-radius:3px}
.plant{position:absolute;left:880px;top:900px}.pot{position:absolute;left:0;top:200px;width:120px;height:120px;background:#D2694B;border-radius:0 0 30px 30px}
.leaf{position:absolute;width:70px;height:170px;background:#3FA36B;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;transform-origin:50% 100%}
.leaf.l1{left:25px;top:40px}.leaf.l2{left:-10px;top:60px;transform:rotate(-30deg)}.leaf.l3{left:60px;top:60px;transform:rotate(30deg)}
.lamp:not(.l1):not(.l2){position:absolute;left:520px;top:0;width:10px;height:180px;background:#333}
.wood{background:repeating-linear-gradient(90deg,#B07A4E 0 160px,#A06D43 160px 164px);border-top:10px solid #7A4E2E}
.desk{position:absolute;left:250px;top:1110px;width:580px;height:36px;background:#7A4E2E;border-radius:8px;z-index:6}
.desk::before,.desk::after{content:"";position:absolute;top:36px;width:24px;height:110px;background:#5E3B22}.desk::before{left:30px}.desk::after{right:30px}
.laptop{position:absolute;left:220px;top:-90px;width:150px;height:92px;background:#CFD8DC;border:8px solid #455A64;border-radius:8px}
.mug{position:absolute;left:440px;top:-56px;width:46px;height:56px;background:#fff;border-radius:0 0 12px 12px;border:5px solid #333}
.panels{position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 176px,#00000033 176px 180px)}
.screen{position:absolute;left:250px;top:300px;width:580px;height:330px;background:#0E1A2B;border:14px solid #222;border-radius:10px;padding:20px 16px}
.carpet{background:#6B2737;border-top:10px solid #4A1A26}
.table{position:absolute;left:-40px;right:-40px;top:1120px;height:150px;background:linear-gradient(#5A3A26,#3E2819);border-top:16px solid #7A5236;z-index:6}
.fig{position:absolute;width:0;height:0;z-index:5}.sc{position:absolute;left:0;top:0;transform:scale(1.28);transform-origin:0 0}
.flip,.jump{position:absolute;left:0;top:0;transform-origin:0 0}
.shadow{position:absolute;left:-80px;top:-14px;width:160px;height:28px;border-radius:50%;background:#0000004d}
.pel{position:absolute;left:0;top:-270px;width:0;height:0}
.leg{position:absolute;left:-15px;top:0;width:30px;height:132px;border:5px solid #111;border-radius:15px;transform-origin:50% 15px}
.leg.l{transform:rotate(6deg)}.leg.r{transform:rotate(-6deg)}
.shin{position:absolute;left:-5px;top:112px;width:30px;height:132px;border:5px solid #111;border-radius:15px;transform-origin:50% 15px}
.shoe{position:absolute;left:-12px;bottom:-16px;width:58px;height:30px;background:#1A1A1A;border-radius:16px 22px 8px 8px}
.torso{position:absolute;left:-60px;bottom:-20px;width:120px;height:190px;border:6px solid #111;border-radius:46px 46px 24px 24px;transform-origin:50% 100%}
.collar{position:absolute;left:36px;top:-2px;width:36px;height:26px;background:#fff;clip-path:polygon(0 0,100% 0,50% 100%)}
.tie{position:absolute;left:46px;top:20px;width:20px;height:96px;clip-path:polygon(50% 0,100% 12%,75% 100%,25% 100%,0 12%)}
.arm{position:absolute;top:14px;width:30px;height:104px;border:5px solid #111;border-radius:15px;transform-origin:50% 15px}
.arm.l{left:-14px;transform:rotate(18deg)}.arm.r{left:92px;transform:rotate(-18deg)}
.fore{position:absolute;left:-5px;top:86px;width:30px;height:96px;border:5px solid #111;border-radius:15px;transform-origin:50% 15px}
.hand{position:absolute;left:-7px;bottom:-24px;width:36px;height:36px;border:5px solid #111;border-radius:50%}
.head{position:absolute;left:-17px;top:-150px;width:142px;height:150px;border:6px solid #111;border-radius:50% 50% 46% 46%}
.hair{position:absolute}.hair.short{left:-8px;top:-14px;width:146px;height:62px;border-radius:70px 70px 14px 14px;border:6px solid #111}
.hair.long{left:-14px;top:-14px;width:158px;height:70px;border-radius:70px 70px 10px 10px;border:6px solid #111}
.hair.longb{left:-18px;top:30px;width:30px;height:150px;border-radius:12px;border:5px solid #111;box-shadow:150px 0 0 -0px currentColor}
.hair.bun{left:44px;top:-56px;width:50px;height:50px;border-radius:50%;border:6px solid #111}
.hair.cap{left:-8px;top:-22px;width:146px;height:66px;border-radius:70px 70px 6px 6px;border:6px solid #111}
.hair.brim{left:60px;top:26px;width:110px;height:20px;border-radius:10px;border:5px solid #111}
.eye{position:absolute;top:58px;width:30px;height:36px;background:#fff;border:5px solid #111;border-radius:50%;transform-origin:50% 50%}
.eye.a{left:30px}.eye.b{left:76px}.pupil{position:absolute;left:8px;top:10px;width:12px;height:14px;background:#111;border-radius:50%}
.brow{position:absolute;top:42px;width:34px;height:8px;background:#111;border-radius:4px}.brow.a{left:28px}.brow.b{left:74px}
.mouth{position:absolute;left:46px;top:108px;width:40px;height:16px;background:#7A1F1F;border:5px solid #111;border-radius:0 0 22px 22px;transform-origin:50% 0}
.tag{position:absolute;left:0;top:-648px;white-space:nowrap;font-weight:800;font-size:28px;color:#fff;padding:5px 16px;border-radius:999px;border:3px solid #111;text-shadow:0 2px 0 #0006}
.pl{position:absolute;inset:0;z-index:7}.prop{position:absolute;font-family:"Noto Color Emoji";transform:translate(-50%,-50%);line-height:1;filter:drop-shadow(0 12px 18px rgba(0,0,0,.45))}
.fx{position:absolute;left:90px;top:130px;width:900px;height:300px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;z-index:8}
.stamp{font-family:Anton,sans-serif;font-size:118px;color:#FF3B3B;border:12px solid #FF3B3B;border-radius:22px;padding:0 40px;background:#FFFFFFE6}
.num{font-family:Anton,sans-serif;line-height:1;color:#fff;-webkit-text-stroke:8px #111;paint-order:stroke fill;text-shadow:0 8px 0 #111}
.fx .num{zoom:.75}.lbl{font-weight:800;font-size:40px;color:#fff;text-shadow:0 3px 0 #111,0 0 12px #0008}
.end{font-weight:800;font-size:64px;-webkit-text-stroke:6px #111;paint-order:stroke fill}
.ttl{font-family:Anton,sans-serif;font-size:112px;line-height:1;color:#FFC83D;-webkit-text-stroke:8px #111;paint-order:stroke fill;text-shadow:0 8px 0 #111}
.bubble{position:absolute;transform:translate(-50%,-100%);background:#fff;color:#111;border:6px solid #111;border-radius:40px;padding:10px 26px;
 font-family:'Bangers',sans-serif;font-size:60px;white-space:nowrap;z-index:9}
.bubble::after{content:"";position:absolute;left:50%;bottom:-30px;border:16px solid transparent;border-top:18px solid #111;transform:translateX(-50%)}
.cap{position:absolute;left:40px;right:40px;top:CAPYpx;transform:translateY(-50%);text-align:center;font-family:Poppins,sans-serif;font-weight:800;font-size:58px;line-height:1.1;
 white-space:nowrap;color:#fff;text-shadow:0 3px 0 #000,0 0 14px rgba(0,0,0,.85)}
.cap .hot{color:#FFC83D}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#vig{position:absolute;inset:0;background:radial-gradient(85% 65% at 50% 45%,transparent 60%,rgba(0,0,0,.35))}
#bar{position:absolute;left:0;top:0;height:10px;width:1080px;background:ACC;transform-origin:left center}
"""

v2.fig_html, v2.act, v2.set_html, v2.CSS = fig_html, act, set_html, CSS3
v2.THEMES = {"night": "", "paper": "", "neon": ""}  # v3 has its own look

if __name__ == "__main__":
    v2.main()
