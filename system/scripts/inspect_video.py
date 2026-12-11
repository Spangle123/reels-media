#!/usr/bin/env python3
"""Let Claude *see* a video: Claude reads images, not video. Makes a contact sheet + optional single frames.

Usage:
  python3 inspect_video.py in.mp4 -o sheet.jpg [--n 12] [--cols 4]           # timestamped grid of evenly spaced frames
  python3 inspect_video.py in.mp4 --at 0,1.5,7.2 -o frames/                     # exact frames as JPEGs (check hooks/cuts)
  python3 inspect_video.py in.mp4 --safezone -o sz.jpg --at 3.0                 # frame with IG/TikTok UI zones drawn on
  python3 inspect_video.py in.mp4 --scenes                                      # list scene-cut times + mean shot length
Then Read the JPEG(s). Check: hook frame (t=0 is also the thumbnail), text inside safe zone, captions not
covered, faces not cut off, no black/flash frames at cuts. Use --scenes on a reference video to copy its pacing.
"""
import argparse, os, re, subprocess
import cv2, numpy as np


def grab(p, t):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", p, "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "mjpeg", "-q:v", "3", "-"], capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(out, np.uint8), cv2.IMREAD_COLOR)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def safezone(img):
    h, w = img.shape[:2]; sx, sy = w / 1080, h / 1920; ov = img.copy()
    red = (40, 40, 230)
    # Instagram Reels: top ~220px, bottom ~420px (caption/handle/audio), right rail ~120px wide from y~1000
    cv2.rectangle(ov, (0, 0), (w, int(220 * sy)), red, -1)
    cv2.rectangle(ov, (0, int((1920 - 420) * sy)), (w, h), red, -1)
    cv2.rectangle(ov, (int((1080 - 130) * sx), int(1000 * sy)), (w, h), red, -1)
    img = cv2.addWeighted(ov, 0.35, img, 0.65, 0)
    # Cross-platform clear area (TikTok+Reels+Shorts): x 120-888, y 288-1248 (HyperFrames check)
    cv2.rectangle(img, (int(120 * sx), int(288 * sy)), (int(888 * sx), int(1248 * sy)), (60, 220, 60), 3)
    cv2.putText(img, "all-platform safe", (int(130 * sx), int(280 * sy)), cv2.FONT_HERSHEY_SIMPLEX, 1.1 * sx, (60, 220, 60), 2)
    return img


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("-o", "--out", default="sheet.jpg")
    ap.add_argument("--n", type=int, default=12); ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--at"); ap.add_argument("--safezone", action="store_true"); ap.add_argument("--scenes", action="store_true")
    a = ap.parse_args(); D = dur(a.video)
    if a.scenes:
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", a.video, "-vf", "select='gt(scene,0.3)',showinfo", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        ts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r)]
        print("cuts:", ", ".join(f"{t:.2f}" for t in ts))
        print(f"{len(ts)} cuts in {D:.1f}s -> mean shot {D/(len(ts)+1):.2f}s"); return
    if a.at:
        times = [float(x) for x in a.at.split(",")]
        single = len(times) == 1 and a.out.endswith(".jpg")
        if not single: os.makedirs(a.out, exist_ok=True)
        for t in times:
            f = grab(a.video, t)
            if a.safezone: f = safezone(f)
            path = a.out if single else os.path.join(a.out, f"t{t:07.2f}.jpg")
            cv2.imwrite(path, f, [cv2.IMWRITE_JPEG_QUALITY, 90]); print(path)
        return
    times = [D * (i + 0.5) / a.n for i in range(a.n)]; tiles = []
    for t in times:
        f = grab(a.video, t); h, w = f.shape[:2]; s = 360 / h; f = cv2.resize(f, (int(w * s), 360))
        if a.safezone: f = safezone(f)
        cv2.rectangle(f, (0, 0), (110, 30), (0, 0, 0), -1)
        cv2.putText(f, f"{t:6.2f}s", (4, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA); tiles.append(f)
    rows = [np.hstack(tiles[i:i + a.cols] + [np.zeros_like(tiles[0])] * (a.cols - len(tiles[i:i + a.cols])))
            for i in range(0, len(tiles), a.cols)]
    cv2.imwrite(a.out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88]); print(a.out)


if __name__ == "__main__":
    main()
