#!/usr/bin/env python3
"""Faceless B-roll from stills: each image becomes a 1080x1920 clip with a slow push-in/pan, then concatenated.

Usage: python3 kenburns.py shots.tsv -o broll.mp4 [--fps 30]
shots.tsv (tab-separated):  image<TAB>seconds<TAB>move
  move = in (push in) | out (pull out) | left | right | up | down | none
Images of any size/aspect are cover-cropped to 9:16. Each clip is encoded once with identical settings and
concatenated losslessly. Pair with tts.py + transcribe.py + captions.py + finish.py for a voiceover reel.
Tip: time each shot to the voiceover's word timings (a new visual every 1.5-3 s on short-form).
"""
import argparse, os, subprocess, tempfile
import cv2, numpy as np


def ease(t): return 1 - (1 - t) ** 3 if t < 1 else 1.0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("shots"); ap.add_argument("-o", "--out", default="broll.mp4")
    ap.add_argument("--fps", type=int, default=30); a = ap.parse_args()
    W, H = 1080, 1920; base = os.path.dirname(os.path.abspath(a.shots)); tmp = tempfile.mkdtemp(); parts = []
    rows = [l.rstrip("\n").split("\t") for l in open(a.shots) if l.strip() and not l.startswith("#")]
    for i, r in enumerate(rows):
        img = cv2.imread(r[0] if os.path.isabs(r[0]) else os.path.join(base, r[0])); secs = float(r[1])
        move = r[2] if len(r) > 2 else "in"; h, w = img.shape[:2]
        s = max(W / w, H / h) * 1.15; img = cv2.resize(img, (int(w * s) + 1, int(h * s) + 1), interpolation=cv2.INTER_AREA)
        h, w = img.shape[:2]; n = int(round(secs * a.fps)); part = os.path.join(tmp, f"{i:03d}.part.mp4")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                              "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                              "-pix_fmt", "yuv420p", part], stdin=subprocess.PIPE)
        for f in range(n):
            t = ease(f / max(n - 1, 1)) if move in ("in", "out") else f / max(n - 1, 1)
            z = {"in": 1 + 0.12 * t, "out": 1.12 - 0.12 * t}.get(move, 1.06)
            cw, ch = W / z, H / z  # image was pre-scaled to 1.15x cover, so a W x H window always fits
            dx = {"left": -1, "right": 1}.get(move, 0) * (w - cw) / 2 * (t - 0.5)
            dy = {"up": -1, "down": 1}.get(move, 0) * (h - ch) / 2 * (t - 0.5)
            cx, cy = w / 2 + dx, h / 2 + dy
            M = np.array([[W / cw, 0, -(cx - cw / 2) * W / cw], [0, H / ch, -(cy - ch / 2) * H / ch]], np.float32)
            p.stdin.write(cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).tobytes())
        p.stdin.close(); p.wait(); out = part.replace(".part", ""); os.replace(part, out); parts.append(out)
    lst = os.path.join(tmp, "l.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", a.out], check=True)
    print(f"wrote {a.out} ({len(parts)} shots)")


if __name__ == "__main__":
    main()
