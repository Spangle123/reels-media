#!/usr/bin/env python3
"""Final pass: burn captions LAST, mix voice + music (music auto-ducked under speech), master to -14 LUFS / -1 dBTP.

Usage: python3 finish.py video.mp4 -o final.mp4 [--ass captions.ass] [--voice voice.wav] [--music bed.mp3]
                         [--music-db -18] [--no-duck] [--fontsdir ~/reels-tools/fonts] [--crf 18]
- --voice replaces the video's own audio (faceless/voiceover reels). Without it the video's audio is the dialogue.
- Music: looped/trimmed to length, faded out over the last 1.5 s, sidechain-ducked under the dialogue.
- Loudness: two-pass loudnorm to -14 LUFS integrated, true peak <= -1 dBTP (what IG/TikTok/YT normalise toward).
- Prints measured loudness at the end. Claude cannot listen: report the numbers, let the human judge the mix.
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.environ.get("REELS_TOOLS", os.path.expanduser("~/reels-tools"))  # installed by setup.sh


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def has_audio(p):
    return bool(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).strip())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("-o", "--out", default="final.mp4")
    ap.add_argument("--ass"); ap.add_argument("--voice"); ap.add_argument("--music")
    ap.add_argument("--music-db", type=float, default=-18); ap.add_argument("--no-duck", action="store_true")
    ap.add_argument("--fontsdir", default=os.path.join(TOOLS, "fonts")); ap.add_argument("--crf", type=int, default=18)
    a = ap.parse_args(); D = dur(a.video)
    ins = ["-i", a.video]; fc = []; idx = 1
    if a.voice: ins += ["-i", a.voice]; dia = f"[{idx}:a]"; idx += 1
    elif has_audio(a.video): dia = "[0:a]"
    else: dia = None
    if a.music:
        ins += ["-stream_loop", "-1", "-i", a.music]; m = f"[{idx}:a]"; idx += 1
        fc.append(f"{m}atrim=0:{D:.3f},asetpts=N/SR/TB,volume={a.music_db}dB,afade=t=out:st={max(D-1.5,0):.3f}:d=1.5,aresample=48000[mus]")
    if dia: fc.append(f"{dia}aresample=48000,apad,atrim=0:{D:.3f}[dia]")
    if dia and a.music:
        if a.no_duck: fc.append("[dia][mus]amix=inputs=2:duration=first:normalize=0[mix]")
        else:
            fc.append("[dia]asplit=2[d1][d2]")
            fc.append("[mus][d2]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[duck]")
            fc.append("[d1][duck]amix=inputs=2:duration=first:normalize=0[mix]")
    elif dia: fc.append("[dia]anull[mix]")
    elif a.music: fc.append("[mus]anull[mix]")
    vf = "null"
    if a.ass:
        ass = os.path.abspath(a.ass).replace(":", "\\:"); fd = os.path.abspath(a.fontsdir)
        vf = f"ass='{ass}':fontsdir='{fd}'"
    fc.append(f"[0:v]{vf},format=yuv420p[v]")
    have_mix = any(x.endswith("[mix]") for x in fc)
    # pass 1: measure loudness of the mix
    tgt = "I=-14:TP=-1:LRA=11"
    if have_mix:
        meas = subprocess.run(["ffmpeg", "-v", "info", "-y", *ins, "-filter_complex",
                               ";".join(f for f in fc if not f.startswith("[0:v]")) + f";[mix]loudnorm={tgt}:print_format=json[o]",
                               "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True).stderr
        j = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", meas)[-1])
        ln = (f"loudnorm={tgt}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
              f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
        fc.append(f"[mix]{ln}[aout]")
    part = a.out + ".part.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]"]
    if have_mix: cmd += ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(a.crf), "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", "-t", f"{D:.3f}", part]
    subprocess.run(cmd, check=True); os.replace(part, a.out)
    if have_mix:
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", a.out, "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
        print(f"loudness: {I[-1] if I else '?'} LUFS integrated, true peak {P[-1] if P else '?'} dBFS")
    print(f"wrote {a.out} ({D:.2f}s)")


if __name__ == "__main__":
    main()
