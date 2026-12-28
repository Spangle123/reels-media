#!/usr/bin/env python3
"""bankapp.py (v9): bank-app balance reels. A bright, generic phone banking screen (no real bank
brand): a huge balance that ticks up to the offer, push-notification banners sliding in (deposit, then
a red "condition" banner = the catch), a recent-activity list where the deposit lands, big word
captions, and ACCEPT / DECLINE buttons at the end.

Story JSON:
{"slug": "...", "seed": 7, "title": "DEAL #21",
 "beats": [{"say": "...", "notif": {"icon": "💸", "title": "Deposit received", "text": "+$2,000,000", "warn": false},
            "balance": 2000000, "tx": {"name": "DEAL #21", "amt": "+$2,000,000"},
            "hit": true, "hot": ["word"], "ask": true}]}
A notif on beat 0 is shown from frame 0 (the hook).

Usage: python3 -I bankapp.py story.json -o outdir [--speed 1.15] [--music phonk]
"""
import argparse, html, json, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import story_reel2 as v2
from sfx import render_events
from gameshow import voice

E = html.escape
CAP_Y = 1340

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Poppins,sans-serif;background:#eef7f2}
#cam{position:absolute;inset:0;transform-origin:540px 600px}
#app{position:absolute;inset:0;background:linear-gradient(#e9fff4,#f7fbff 60%)}
#top{position:absolute;left:0;right:0;top:0;height:640px;background:linear-gradient(140deg,#00c875,#00a2ff);border-radius:0 0 70px 70px;box-shadow:0 20px 50px rgba(0,120,90,.25)}
#top .hi{position:absolute;left:60px;top:250px;font:600 46px Poppins,sans-serif;color:rgba(255,255,255,.9)}
#top .bal{position:absolute;left:50px;right:50px;top:320px;font:800 150px/1 Poppins,sans-serif;color:#fff;letter-spacing:-3px;text-shadow:0 10px 0 rgba(0,0,0,.12);white-space:nowrap}
#top .chip{position:absolute;left:60px;top:510px;padding:12px 30px;border-radius:40px;background:rgba(255,255,255,.22);font:700 40px Poppins,sans-serif;color:#fff}
#top .logo{position:absolute;right:60px;top:240px;width:110px;height:110px;border-radius:30px;background:rgba(255,255,255,.25);font-size:64px;line-height:110px;text-align:center}
#act{position:absolute;left:50px;right:50px;top:690px;height:520px;background:#fff;border-radius:46px;box-shadow:0 16px 40px rgba(0,0,0,.08);overflow:hidden}
#act h3{font:800 46px Poppins,sans-serif;color:#13202b;padding:34px 40px 10px}
#rows{position:absolute;left:0;right:0;top:110px}
.row{position:absolute;left:30px;right:30px;height:120px;display:flex;align-items:center;gap:26px;padding:0 10px;border-bottom:2px solid #eef1f4}
.row .ic{width:86px;height:86px;border-radius:26px;background:#f0f3f7;font-size:50px;line-height:86px;text-align:center}
.row .nm{flex:1;font:700 44px Poppins,sans-serif;color:#13202b}
.row .am{font:800 46px Poppins,sans-serif;color:#13202b}
.row.in .am{color:#00b36b}.row.in{background:#e7fff3;border-radius:24px}
.notif{position:absolute;left:40px;right:40px;top:40px;z-index:6;padding:30px 36px;border-radius:44px;background:rgba(255,255,255,.97);box-shadow:0 24px 60px rgba(0,0,0,.28);display:flex;gap:30px;align-items:center;opacity:0}
.notif .ni{width:120px;height:120px;border-radius:32px;background:#00c875;font-size:72px;line-height:120px;text-align:center;flex:none}
.notif.warn .ni{background:#ff3b3b}
.notif .nt{font:700 40px Poppins,sans-serif;color:#5b6773}
.notif .nx{font:900 72px/1.05 Poppins,sans-serif;color:#13202b}
.notif.warn{border:8px solid #ff3b3b}.notif.warn .nx{color:#e0001b;font-size:62px}
.cap{position:absolute;left:50px;right:50px;top:CAPYpx;transform:translateY(-50%);text-align:center;font-family:Poppins,sans-serif;font-weight:900;
 font-size:84px;line-height:1.05;color:#fff;-webkit-text-stroke:9px #000;paint-order:stroke fill;text-shadow:0 8px 0 rgba(0,0,0,.35)}
.cap .hot{color:#FFE14D}
#pick{position:absolute;left:0;right:0;top:1470px;display:flex;justify-content:center;gap:50px}
.btn{opacity:0;padding:26px 54px;border-radius:60px;font:900 76px Poppins,sans-serif;color:#fff;box-shadow:0 12px 0 rgba(0,0,0,.25)}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#bar{position:absolute;left:0;top:0;height:14px;width:1080px;background:#FFE14D;transform-origin:left center}
"""

BASE_ROWS = [("☕", "Coffee", "-$5.40"), ("🛒", "Groceries", "-$62.18"), ("🚌", "Bus pass", "-$2.90")]


def money(n):
    return f"${n:,.2f}"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("story"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--voice", default="am_michael"); ap.add_argument("--speed", type=float, default=1.15)
    ap.add_argument("--gap", type=float, default=0.08); ap.add_argument("--tail", type=float, default=1.2)
    ap.add_argument("--music", default="phonk"); ap.add_argument("--music-db", default="-13")
    a = ap.parse_args(); st = json.load(open(a.story)); o = os.path.abspath(a.out)
    os.makedirs(f"{o}/hf/assets", exist_ok=True)
    rnd = random.Random(st.get("seed", 7)); py = sys.executable
    wav = f"{o}/voice.wav"; times = voice(st["beats"], wav, a.speed, a.gap, a.voice); total = times[-1][1] + a.tail
    subprocess.run([py, "-I", f"{HERE}/transcribe.py", wav, "-o", f"{o}/voice.words.json"], check=True, stdout=subprocess.DEVNULL)
    words = json.load(open(f"{o}/voice.words.json"))["words"]
    hot = set()
    for b in st["beats"]: hot |= {h.lower() for h in b.get("hot", [])}
    js, sfx, caps, notifs, extra_rows = [], [(0.0, "pop", .6)], [], [], []
    start_bal = st.get("start_balance", 47.12)
    rows_html = "".join(f'<div class="row" style="top:{k*124}px"><div class="ic">{i}</div><div class="nm">{E(n)}</div><div class="am">{E(m)}</div></div>'
                        for k, (i, n, m) in enumerate(BASE_ROWS))
    prev_n = None
    for i, (b, (s, e)) in enumerate(zip(st["beats"], times)):
        if "notif" in b:
            n = b["notif"]; nid = f"n{i}"
            notifs.append(f'<div id="{nid}" class="notif{" warn" if n.get("warn") else ""}"><div class="ni">{E(n.get("icon","💸"))}</div>'
                          f'<div><div class="nt">{E(n.get("title",""))}</div><div class="nx">{E(n.get("text",""))}</div></div></div>')
            if prev_n:
                js.append(f'tl.to("#{prev_n}", {{y:-300,opacity:0,duration:.2,ease:"power2.in"}}, {max(0,s-.05):.3f});')
            if i == 0:
                js.append(f'gsap.set("#{nid}", {{opacity:1}});')
                js.append(f'tl.fromTo("#{nid}", {{scale:1.04}}, {{scale:1,duration:.3,ease:"back.out(2)"}}, 0);')
            else:
                js.append(f'tl.fromTo("#{nid}", {{y:-320,opacity:0}}, {{y:0,opacity:1,duration:.3,ease:"back.out(1.8)",immediateRender:false}}, {s+.05:.3f});')
                sfx.append((s + .05, "pop", .7))
            if n.get("warn"):
                js.append(f'tl.to("#{nid}", {{keyframes:{{x:[0,-22,18,-12,8,0]}},duration:.35}}, {s+.4:.3f});')
                js.append(f'tl.to("#top", {{background:"linear-gradient(140deg,#ff4d4d,#c2003a)",duration:.25}}, {s+.35:.3f});')
                sfx.append((s + .4, "glitch", .6))
            prev_n = nid
        if "balance" in b:
            to = b["balance"]; at = s + b.get("bal_at", .2); dur = min(1.1, (e - s) * .6)
            js.append(f'(function(){{const o={{v:{start_bal}}};const el=document.querySelector("#top .bal");tl.to(o,{{v:{to},duration:{dur:.2f},ease:"power2.out",'
                      f'onUpdate:()=>{{el.textContent="$"+o.v.toLocaleString("en-US",{{minimumFractionDigits:2,maximumFractionDigits:2}})}}}},{at:.3f});}})();')
            js.append(f'tl.fromTo("#top .bal", {{scale:1}}, {{scale:1.08,duration:.18,yoyo:true,repeat:1,transformOrigin:"0 50%",immediateRender:false}}, {at+dur:.3f});')
            js.append(f'tl.fromTo("#flash", {{opacity:.4}}, {{opacity:0,duration:.25,immediateRender:false}}, {at+dur:.3f});')
            sfx += [(at + q * .07, "tick", .3) for q in range(int(dur / .07))] + [(at + dur, "ding", .7)]
            start_bal = to
        if "tx" in b:
            t = b["tx"]; rid = f"r{i}"
            extra_rows.append(f'<div id="{rid}" class="row in" style="top:0px;opacity:0"><div class="ic">💸</div><div class="nm">{E(t["name"])}</div><div class="am">{E(t["amt"])}</div></div>')
            at = s + b.get("tx_at", .3)
            js.append(f'tl.to("#rows .row:not(.in)", {{y:124,duration:.25,ease:"power2.out"}}, {at:.3f});')
            js.append(f'tl.fromTo("#{rid}", {{opacity:0,x:200}}, {{opacity:1,x:0,duration:.3,ease:"back.out(2)",immediateRender:false}}, {at:.3f});')
        if b.get("hit"):
            js.append(f'tl.to("#cam", {{keyframes:{{x:[0,-24,18,-10,6,0],y:[0,10,-8,5,-2,0]}},duration:.32}}, {s+.35:.3f});')
            sfx.append((s + .35, "impact", .75))
        if b.get("ask"):
            ls = s + .3
            js.append(f'tl.fromTo("#pick .btn", {{opacity:0,y:80,scale:.6}}, {{opacity:1,y:0,scale:1,duration:.3,ease:"back.out(2.5)",stagger:.12,immediateRender:false}}, {ls:.3f});')
            js.append(f'tl.to("#pick .btn", {{scale:1.08,duration:.25,yoyo:true,repeat:7,ease:"sine.inOut"}}, {ls+.45:.3f});')
            sfx.append((ls, "whoosh", .5))
    for k, (s, e, toks) in enumerate(v2.chunks_from_words(words, hot)):
        inner = " ".join(f'<span class="hot">{E(w)}</span>' if h else E(w) for w, h in toks)
        caps.append(f'<div id="c{k}" class="cap clip" data-start="{s:.3f}" data-duration="{e-s:.3f}" data-track-index="7">{inner}</div>')
        if s > 0.05:
            js.append(f'tl.fromTo("#c{k}", {{scale:1.35,opacity:0}}, {{scale:1,opacity:1,duration:.1,ease:"power3.out"}}, {s:.3f});')
    js.append(f'tl.to("#cam", {{scale:1.05,duration:{total:.3f},ease:"none"}}, 0);')
    longest = max([len(money(b["balance"])) for b in st["beats"] if "balance" in b] + [8])
    fs = min(150, int(980 / (longest * 0.64)))
    subprocess.run(["cp", v2.GSAP, f"{o}/hf/assets/gsap.min.js"], check=True)
    css = CSS.replace("CAPY", str(CAP_Y))
    page = f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920">
<div id="cam" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="0">
<div id="app"><div id="top"><div class="hi">Total balance</div><div class="logo">🏦</div><div class="bal" style="font-size:{fs}px">{money(st.get("start_balance",47.12))}</div>
<div class="chip">{E(st.get("title","DEAL"))}</div></div>
<div id="act"><h3>Recent activity</h3><div id="rows">{"".join(extra_rows)}{rows_html}</div></div>
<div id="pick"><div class="btn" style="background:#00b36b">ACCEPT</div><div class="btn" style="background:#ff3b3b">DECLINE</div></div></div>
{"".join(notifs)}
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
