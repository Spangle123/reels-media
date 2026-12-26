#!/usr/bin/env python3
"""Builds chat.py (v7 text-message story engine) from kinetic.py. Run once after editing kinetic.py.

Story JSON: {"slug","seed","contact":"STRANGER","avatar":"💼",
  "beats":[{"say":"...","from":"them|me","text":"bubble text (defaults to say)","voice":"am_michael"}]}
Each beat is one chat bubble that pops in while its line is spoken. "them" bubbles get a typing
indicator first. Two voices: them = am_michael (default), me = af_heart (default).
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "kinetic.py")).read()

# 1) per-beat voices
src = src.replace(
    'times = v1.voice(st["beats"], wav, a.voice, a.speed, a.gap)',
    'times = voice2(st["beats"], wav, a.speed, a.gap)', 1)
voice2 = '''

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

'''
src = src.replace('\ndef main():', voice2 + '\ndef main():', 1)

# 2) scene: phone chat screen instead of colour cards
start = src.index('    divs, js, sfx = [], [], [(0.0, "impact", .6)]')
end = src.index('    # big word-by-word captions')
scene = '''    divs, js, sfx = [], [], []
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
'''
src = src[:start] + scene + src[end:]

# 3) no word captions: the bubbles are the text
cap_start = src.index('    # big word-by-word captions')
cap_end = src.index('    subprocess.run(["cp", v2.GSAP')
src = src[:cap_start] + src[cap_end:]

css_add = '''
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
'''
src = src.replace('#flash{position:absolute', css_add + '#flash{position:absolute', 1)
src = src.replace('"""kinetic.py', '"""chat.py (v7): text-message story reels, generated from kinetic.py by make_chat.py.\n\nkinetic.py', 1)
open(os.path.join(HERE, "chat.py"), "w").write(src)
print("wrote chat.py")
