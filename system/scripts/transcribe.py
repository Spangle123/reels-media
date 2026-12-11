#!/usr/bin/env python3
"""Word-level transcription, fully local (NVIDIA Parakeet TDT 0.6B via sherpa-onnx, ~10x realtime on 2 CPU cores).

Usage:  python3 transcribe.py INPUT(.mp4/.mov/.wav/...) [-o words.json]
Output: words.json  -> {"duration": s, "words": [{"w": "Hello", "s": 0.40, "e": 0.62}, ...]}
        prints a packed phrase-level transcript (breaks on silence >= 0.5 s) for reading/cut decisions.
Caches: if words.json exists and is newer than INPUT, it is reused (never re-transcribe unchanged footage).
English only (Parakeet v2). Keeps fillers ("um", "uh") verbatim-ish, which is what you want for cutting.
"""
import argparse, json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.environ.get("REELS_TOOLS", os.path.expanduser("~/reels-tools"))  # installed by setup.sh
MODEL = os.environ.get("PARAKEET_DIR", os.path.join(TOOLS, "models", "sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"))
SR = 16000
CHUNK = 25.0  # seconds; split at the quietest point near each boundary


def load_audio(path):
    tmp = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", str(SR), tmp], check=True)
    a, _ = sf.read(tmp, dtype="float32"); os.remove(tmp)
    return a


def split_points(a):
    n = len(a); pts = [0]; hop = int(0.02 * SR)
    while n - pts[-1] > CHUNK * SR:
        lo, hi = pts[-1] + int((CHUNK - 5) * SR), min(n, pts[-1] + int(CHUNK * SR))
        seg = a[lo:hi]
        rms = np.sqrt(np.convolve(seg ** 2, np.ones(hop) / hop, mode="same"))
        pts.append(lo + int(np.argmin(rms)))
    pts.append(n)
    return pts


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("input"); ap.add_argument("-o", "--out")
    args = ap.parse_args()
    out = args.out or os.path.splitext(args.input)[0] + ".words.json"
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(args.input):
        print(f"cached: {out}", file=sys.stderr); data = json.load(open(out))
    else:
        import sherpa_onnx
        rec = sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=f"{MODEL}/encoder.int8.onnx", decoder=f"{MODEL}/decoder.int8.onnx",
            joiner=f"{MODEL}/joiner.int8.onnx", tokens=f"{MODEL}/tokens.txt",
            model_type="nemo_transducer", num_threads=os.cpu_count() or 2)
        a = load_audio(args.input); pts = split_points(a); words = []
        for s0, s1 in zip(pts[:-1], pts[1:]):
            st = rec.create_stream(); st.accept_waveform(SR, a[s0:s1]); rec.decode_stream(st)
            r = st.result; off = s0 / SR
            durs = list(r.durations) if getattr(r, "durations", None) else [0.08] * len(r.tokens)
            for tok, t, d in zip(r.tokens, r.timestamps, durs):
                t = float(t) + off; e = t + max(float(d), 0.04)
                if tok.startswith(" ") or not words or words[-1].get("_closed"):
                    words.append({"w": tok.strip(), "s": round(t, 3), "e": round(e, 3)})
                else:  # continuation piece or punctuation
                    words[-1]["w"] += tok; words[-1]["e"] = round(max(words[-1]["e"], e), 3)
            if words: words[-1]["_closed"] = True
        for w in words: w.pop("_closed", None)
        words = [w for w in words if w["w"]]
        data = {"source": os.path.abspath(args.input), "duration": round(len(a) / SR, 3), "words": words}
        json.dump(data, open(out, "w"), indent=0)
        print(f"wrote {out} ({len(words)} words)", file=sys.stderr)
    # packed transcript
    ws = data["words"]; line = []; start = None
    for i, w in enumerate(ws):
        if start is None: start = w["s"]
        line.append(w["w"])
        gap = ws[i + 1]["s"] - w["e"] if i + 1 < len(ws) else 99
        if gap >= 0.5:
            print(f"[{start:07.2f}-{w['e']:07.2f}] {' '.join(line)}" + (f"   (gap {gap:.2f}s)" if gap < 99 else ""))
            line = []; start = None


if __name__ == "__main__":
    main()
