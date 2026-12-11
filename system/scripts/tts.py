#!/usr/bin/env python3
"""Local, free voiceover with Kokoro-82M (kokoro-onnx). No API key, no watermark.

Usage:
  python3 tts.py script.txt -o voice.wav [--voice af_heart] [--speed 1.08] [--pause 0.25]
  python3 tts.py --text "One line." -o line.wav
  python3 tts.py --list            # list voices
Script format: one beat per line. Blank lines = longer pause. Lines starting with # are ignored.
Good voices: af_heart (warm F, best overall), af_bella, af_nicole (whispery), am_michael, am_fenrir,
             bf_emma (British F), bm_george (British M).  Short-form pacing: --speed 1.05-1.15.
Then run transcribe.py on voice.wav to get exact word timings for captions/cuts.
Quality note: good but not ElevenLabs-level. For hero content, offer ElevenLabs/real voice.
"""
import argparse, os, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.environ.get("REELS_TOOLS", os.path.expanduser("~/reels-tools"))  # installed by setup.sh
MD = os.environ.get("KOKORO_DIR", os.path.join(TOOLS, "models"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script", nargs="?"); ap.add_argument("--text"); ap.add_argument("-o", "--out", default="voice.wav")
    ap.add_argument("--voice", default="af_heart"); ap.add_argument("--speed", type=float, default=1.08)
    ap.add_argument("--pause", type=float, default=0.22, help="silence between lines (s)")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{MD}/kokoro-v1.0.int8.onnx", f"{MD}/voices-v1.0.bin")
    if a.list:
        print("\n".join(sorted(k.get_voices()))); return
    text = a.text if a.text else open(a.script).read()
    lang = "en-gb" if a.voice[:1] == "b" else "en-us"
    chunks, sr = [], 24000
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("#"): continue
        if not line:
            chunks.append(np.zeros(int(sr * a.pause * 2), np.float32)); continue
        s, sr = k.create(line, voice=a.voice, speed=a.speed, lang=lang)
        chunks += [s.astype(np.float32), np.zeros(int(sr * a.pause), np.float32)]
    audio = np.concatenate(chunks) if chunks else np.zeros(1, np.float32)
    sf.write(a.out, audio, sr)
    print(f"wrote {a.out} ({len(audio)/sr:.2f}s, voice={a.voice}, speed={a.speed})", file=sys.stderr)


if __name__ == "__main__":
    main()
