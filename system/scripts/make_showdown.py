#!/usr/bin/env python3
"""Builds showdown.py (v6 split-screen A-vs-B engine) from kinetic.py. Run once after editing kinetic.py."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "kinetic.py")).read()
start = src.index('    divs, js, sfx = [], [], [(0.0, "impact", .6)]')
end = src.index('    # big word-by-word captions')
new = '''    divs, js, sfx = [], [], [(0.0, "impact", .6)]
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
'''
src = src[:start] + new + src[end:]
css_add = '''
.pan{position:absolute;left:30px;width:1020px;height:780px;border-radius:44px;overflow:hidden;border:8px solid #000;box-shadow:0 14px 0 rgba(0,0,0,.4);transform-origin:center}
.pan .stripes{position:absolute;inset:-400px;background:repeating-linear-gradient(-35deg,rgba(255,255,255,.08) 0 60px,transparent 60px 130px)}
.pan .glow{position:absolute;inset:0;background:radial-gradient(60% 50% at 50% 40%,rgba(255,255,255,.3),transparent 70%)}
.pe{position:absolute;left:0;right:0;top:105px;text-align:center;font-size:200px;line-height:1;filter:drop-shadow(0 16px 0 rgba(0,0,0,.35))}
.pp{position:absolute;left:20px;right:20px;top:335px;text-align:center;font-family:Bangers,sans-serif;font-size:170px;line-height:1;color:#fff;-webkit-text-stroke:10px #000;paint-order:stroke fill;text-shadow:0 12px 0 rgba(0,0,0,.45)}
.pl{position:absolute;left:20px;right:20px;top:530px;text-align:center;font:900 62px Poppins,sans-serif;color:#fff;-webkit-text-stroke:7px #000;paint-order:stroke fill}
.win{position:absolute;right:30px;top:30px;padding:8px 26px;border-radius:20px;background:#FFE14D;color:#000;font-family:Bangers,sans-serif;font-size:72px;border:6px solid #000;opacity:0;transform:rotate(8deg)}
#vs{position:absolute;left:440px;top:820px;width:200px;height:200px;border-radius:50%;background:#FFE14D;border:10px solid #000;font-family:Bangers,sans-serif;font-size:110px;line-height:180px;text-align:center;color:#000;z-index:5;box-shadow:0 10px 0 rgba(0,0,0,.4)}
#tot{position:absolute;left:0;right:0;text-align:center;font-family:Bangers,sans-serif;font-size:130px;color:#FFE14D;-webkit-text-stroke:9px #000;paint-order:stroke fill;opacity:0;z-index:6}
'''
src = src.replace('#flash{position:absolute', css_add + '#flash{position:absolute', 1)
src = src.replace('CAP_Y = 1420', 'CAP_Y = 1785', 1)
src = src.replace('font-size:84px;line-height:1.05', 'font-size:70px;line-height:1.05', 1)
src = src.replace('"""kinetic.py', '"""showdown.py (v6): split-screen A-vs-B money showdown, generated from kinetic.py by make_showdown.py.\nStory: {"slug","seed","a":{emoji,price,label,color},"b":{...},"beats":[{say,show:"a|b|reveal|ask",winner,total:{to,prefix}}]}\n\nkinetic.py', 1)
open(os.path.join(HERE, "showdown.py"), "w").write(src)
print("wrote showdown.py")
