#!/usr/bin/env python3
"""Render a cut list (EDL) into a 1080x1920 vertical video. The TSV *is* the edit: fix a bad cut by editing one row.

Usage: python3 cut.py edl.tsv -o cut.mp4 [--fps 30] [--no-face] [--crf 18]
EDL (tab-separated, header optional, '#' comments allowed):
  source<TAB>start<TAB>end<TAB>shot<TAB>label
  raw/take1.mov  2.42  6.85  mid    HOOK
  raw/take1.mov  9.10  14.30 close  PUNCHLINE
shot = wide (1.0x) | mid (1.2x) | close (1.45x) | a number like 1.3   -- punch-in on the speaker's face
Rules baked in (from people who ship this): cuts snap to what you give (use word times +30-200 ms pad),
re-encode each segment with identical settings, 30 ms audio fades at every boundary (no pops),
then lossless concat (-c copy). Landscape sources are cropped to 9:16 around the detected face.
"""
import argparse, json, os, subprocess, sys, tempfile
import cv2

ZOOM = {"wide": 1.0, "mid": 1.2, "close": 1.45, "-": 1.0, "": 1.0}


def probe(p):
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p]))
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    w, h = int(v["width"]), int(v["height"])
    rot = int((v.get("tags", {}) or {}).get("rotate", 0) or 0)
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd: rot = int(sd["rotation"])
    if abs(rot) in (90, 270): w, h = h, w
    has_a = any(s["codec_type"] == "audio" for s in j["streams"])
    return w, h, has_a


YUNET = os.path.join(os.environ.get("REELS_TOOLS", os.path.expanduser("~/reels-tools")), "models", "yunet.onnx")


def face_center(src, s, e, w, h):
    """Median face centre over 5 sampled frames (YuNet). Falls back to (0.5, 0.4) if no face/model."""
    if not os.path.exists(YUNET): return 0.5, 0.4
    cap = cv2.VideoCapture(src); xs, ys = [], []
    for k in range(5):
        cap.set(cv2.CAP_PROP_POS_MSEC, (s + (e - s) * (k + 0.5) / 5) * 1000)
        ok, fr = cap.read()
        if not ok: continue
        sc = 640 / max(fr.shape[:2]); sm = cv2.resize(fr, None, fx=sc, fy=sc)
        det = cv2.FaceDetectorYN.create(YUNET, "", (sm.shape[1], sm.shape[0]), 0.7)
        _, f = det.detect(sm)
        if f is not None and len(f):
            x, y, fw, fh = max(f[:, :4], key=lambda r: r[2] * r[3])
            xs.append((x + fw / 2) / sc / fr.shape[1]); ys.append((y + fh / 2) / sc / fr.shape[0])
    cap.release()
    if not xs: return 0.5, 0.4
    xs.sort(); ys.sort(); return xs[len(xs) // 2], ys[len(ys) // 2]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("-o", "--out", default="cut.mp4")
    ap.add_argument("--fps", type=int, default=30); ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--no-face", action="store_true"); ap.add_argument("--size", default="1080x1920")
    a = ap.parse_args(); OW, OH = map(int, a.size.split("x"))
    rows = []
    for ln in open(a.edl):
        if ln.startswith("#") or not ln.strip(): continue
        p = ln.rstrip("\n").split("\t")
        if p[0] == "source": continue
        rows.append((p[0], float(p[1]), float(p[2]), p[3] if len(p) > 3 else "", p[4] if len(p) > 4 else ""))
    base = os.path.dirname(os.path.abspath(a.edl)); tmp = tempfile.mkdtemp(prefix="cut_"); parts = []
    for i, (src, s, e, shot, label) in enumerate(rows):
        src = src if os.path.isabs(src) else os.path.join(base, src)
        w, h, has_a = probe(src); d = e - s
        z = float(shot) if shot.replace(".", "", 1).isdigit() else ZOOM.get(shot, 1.0)
        # crop box with target aspect, shrunk by zoom, centred on the face
        ar = OW / OH; cw, ch = (h * ar, h) if w / h > ar else (w, w / ar)
        cw, ch = cw / z, ch / z
        fx, fy = (0.5, 0.4) if a.no_face else face_center(src, s, e, w, h)
        cx = min(max(fx * w, cw / 2), w - cw / 2); cy = min(max(fy * h - ch * 0.08, ch / 2), h - ch / 2)
        vf = (f"crop={int(cw)//2*2}:{int(ch)//2*2}:{int(cx-cw/2)}:{int(cy-ch/2)},scale={OW}:{OH}:flags=lanczos,"
              f"fps={a.fps},format=yuv420p,setsar=1")
        out = os.path.join(tmp, f"{i:03d}.mp4"); part = out + ".part.mp4"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-t", f"{d:.3f}", "-i", src]
        if not has_a: cmd += ["-f", "lavfi", "-t", f"{d:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        cmd += ["-vf", vf, "-af", f"aresample=48000,afade=t=in:st=0:d=0.03,afade=t=out:st={max(d-0.03,0):.3f}:d=0.03",
                "-map", "0:v:0", "-map", "0:a:0" if has_a else "1:a:0",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", str(a.crf), "-r", str(a.fps),
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", part]
        subprocess.run(cmd, check=True); os.replace(part, out); parts.append(out)
        print(f"[{i+1}/{len(rows)}] {label or '-'} {s:.2f}-{e:.2f} zoom={z} face=({fx:.2f},{fy:.2f})", file=sys.stderr)
    lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    part = a.out + ".part.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", part], check=True)
    os.replace(part, a.out)
    total = sum(r[2] - r[1] for r in rows); print(f"wrote {a.out}  ({len(rows)} cuts, {total:.2f}s)")


if __name__ == "__main__":
    main()
