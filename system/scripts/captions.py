#!/usr/bin/env python3
"""words.json -> styled .ass captions for 1080x1920, placed inside the Reels/TikTok safe zone.

Usage: python3 captions.py words.json -o captions.ass [--style pop|karaoke|clean|boxed]
         [--chunk 2] [--font "Poppins ExtraBold"] [--size 92] [--y 1180] [--color FFFFFF] [--accent FFD400]
         [--upper] [--offset 0.0] [--edl edl.tsv]
Styles:
  pop     : 1-3 words, uppercase, thick outline, current word in accent colour + slight scale pop (default)
  karaoke : 3-5 words, all visible, current word highlighted
  clean   : 4-7 words sentence case, soft shadow (educational / aesthetic)
  boxed   : 2-4 words on a solid rounded-look box (opaque background)
--edl: remap source-time words onto the output timeline of a cut made with cut.py (keeps only kept words).
Burn with: ffmpeg -i in.mp4 -vf "ass=captions.ass:fontsdir=~/reels-tools/fonts" ...   (or use finish.py)
Safe zone: default y=1180 (centre of caption block) keeps clear of the IG caption/handle (bottom ~420px)
and the right action rail. Use --y 1000 when the bottom of the frame is busy.
"""
import argparse, json, re


def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def bgr(hexrgb):
    h = hexrgb.lstrip("#"); return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}"


def remap(words, edl):
    rows = []
    for ln in open(edl):
        p = ln.rstrip("\n").split("\t")
        if len(p) < 3 or ln.startswith("#") or p[0] == "source": continue
        rows.append((float(p[1]), float(p[2])))
    out, off = [], 0.0
    for s, e in rows:
        for w in words:
            if w["s"] >= s - 0.02 and w["e"] <= e + 0.05:
                out.append({**w, "s": w["s"] - s + off, "e": min(w["e"], e) - s + off})
        off += e - s
    return out


def groups(words, n, maxgap=0.35):
    g = []
    for w in words:
        if g and (len(g[-1]) >= n or w["s"] - g[-1][-1]["e"] > maxgap or re.search(r"[.!?,;:]$", g[-1][-1]["w"])):
            g.append([w])
        elif g: g[-1].append(w)
        else: g.append([w])
    # merge flashes shorter than 0.35s into previous group
    merged = []
    for grp in g:
        if merged and grp[-1]["e"] - grp[0]["s"] < 0.35 and len(merged[-1]) + len(grp) <= n + 1:
            merged[-1] += grp
        else: merged.append(grp)
    return merged


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words"); ap.add_argument("-o", "--out", default="captions.ass")
    ap.add_argument("--style", default="pop", choices=["pop", "karaoke", "clean", "boxed"])
    ap.add_argument("--chunk", type=int, help="max words per caption"); ap.add_argument("--font", default="Poppins ExtraBold")
    ap.add_argument("--size", type=int); ap.add_argument("--y", type=int, default=1180)
    ap.add_argument("--color", default="FFFFFF"); ap.add_argument("--accent", default="FFD400")
    ap.add_argument("--upper", action="store_true"); ap.add_argument("--offset", type=float, default=0.0)
    ap.add_argument("--edl")
    a = ap.parse_args()
    words = json.load(open(a.words))["words"]
    if a.edl: words = remap(words, a.edl)
    n = a.chunk or {"pop": 2, "karaoke": 4, "clean": 6, "boxed": 3}[a.style]
    size = a.size or {"pop": 96, "karaoke": 80, "clean": 64, "boxed": 78}[a.style]
    upper = a.upper or a.style in ("pop", "boxed")
    W, H = 1080, 1920
    outline, shadow, border, back = (8, 0, 1, "&H00000000")
    if a.style == "clean": outline, shadow, back = 3, 3, "&H80000000"
    if a.style == "boxed": border, outline, back = 3, 18, "&H00000000"
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{a.font},{size},{bgr(a.color)},{bgr(a.accent)},{back if a.style!='boxed' else '&H00000000'},{back},-1,0,0,0,100,100,0,0,{border},{outline},{shadow},5,140,200,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []; acc = bgr(a.accent); col = bgr(a.color); pos = f"\\pos({W//2 - 30},{a.y})"
    gs = groups(words, n)
    for gi, g in enumerate(gs):
        g_end = gs[gi + 1][0]["s"] if gi + 1 < len(gs) and gs[gi + 1][0]["s"] - g[-1]["e"] < 0.6 else g[-1]["e"] + 0.15
        toks = [(w["w"].upper() if upper else w["w"]) for w in g]
        if a.style in ("clean", "boxed"):
            ev.append((g[0]["s"], g_end, "{" + pos + "\\fad(60,0)}" + " ".join(toks)))
            continue
        for i, w in enumerate(g):
            s = w["s"]; e = g[i + 1]["s"] if i + 1 < len(g) else g_end
            parts = []
            for j, t in enumerate(toks):
                if j == i:
                    pop = "\\fscx112\\fscy112\\t(0,90,\\fscx100\\fscy100)" if a.style == "pop" else ""
                    parts.append("{\\c" + acc + pop + "}" + t + "{\\c" + col + "\\fscx100\\fscy100}")
                else: parts.append(t)
            ev.append((s, e, "{" + pos + "}" + " ".join(parts)))
    with open(a.out, "w") as f:
        f.write(hdr)
        for s, e, txt in ev:
            f.write(f"Dialogue: 0,{ts(s + a.offset)},{ts(e + a.offset)},Cap,,0,0,0,,{txt}\n")
    print(f"wrote {a.out}: {len(ev)} events, style={a.style}")


if __name__ == "__main__":
    main()
