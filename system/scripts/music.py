#!/usr/bin/env python3
"""Original, royalty-free suspense beds for story reels (no samples, no copyrighted material: pure synthesis).

Usage: python3 music.py -o bed.wav --seconds 45 [--style tension|phonk|clock] [--bpm 100] [--seed 1]
  tension : pulsing low ostinato ("dun dun dun"), sub kick, ticking hats, dark drone (default)
  phonk   : heavier 808-style kick + cowbell-ish ostinato, faster
  clock   : ticking-clock suspense with rising drone (good for "countdown" stories)
Mix under narration with finish.py --music bed.wav --music-db -16 (it auto-ducks under the voice).
"""
import argparse
import numpy as np, soundfile as sf

SR = 44100


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)


def tone(f, n, kind="saw"):
    t = np.arange(n) / SR; ph = (f * t) % 1
    if kind == "saw": return 2 * ph - 1
    if kind == "sq": return np.sign(np.sin(2 * np.pi * f * t))
    return np.sin(2 * np.pi * f * t)


def lowpass(x, a=0.08):
    y = np.empty_like(x); acc = 0.0
    # one-pole IIR via cumulative trick in chunks (fast enough for <60 s)
    for i in range(0, len(x), 4096):
        seg = x[i:i + 4096]; out = np.empty_like(seg)
        for j, v in enumerate(seg): acc += a * (v - acc); out[j] = acc
        y[i:i + 4096] = out
    return y


def kick(n, heavy=False):
    t = np.arange(n) / SR; f = (50 if heavy else 55) + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.35 if heavy else 0.18)


def hat(n, rng):
    return rng.standard_normal(n) * env(n, 0.001, 0.025) * 0.35


def make(seconds, style, bpm, seed):
    rng = np.random.default_rng(seed); N = int(seconds * SR); out = np.zeros(N)
    beat = 60 / bpm; e8 = beat / 2; root = 73.42  # D2
    scale = [0, 0, 0, 3, 0, 0, 5, 3] if style != "phonk" else [0, 0, 7, 0, 3, 0, 5, 0]
    i = 0; step = 0
    while i < N:
        n = min(int(e8 * SR), N - i); semis = scale[step % 8] + (12 if style == "phonk" and step % 8 == 2 else 0)
        f = root * 2 ** (semis / 12)
        if style == "phonk":
            note = 0.5 * tone(f * 2, n, "sq") * env(n, 0.002, 0.08)
        else:
            note = 0.55 * (tone(f, n, "saw") + 0.5 * tone(f * 1.005, n, "saw")) * env(n, 0.004, 0.12 if step % 2 else 0.2)
        out[i:i + n] += note
        if step % 2 == 0: out[i:i + n] += 0.9 * kick(n, style == "phonk")
        if style in ("tension", "clock") or step % 2: out[i:i + n] += hat(n, rng) * (1.4 if style == "clock" else 1)
        i += n; step += 1
    t = np.arange(N) / SR
    drone = 0.18 * (tone(root / 2, N, "sin") + 0.6 * tone(root * 1.5 / 2, N, "sin")) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 8))
    if style == "clock": drone *= np.linspace(0.4, 1.3, N)  # rising tension
    out = lowpass(out, 0.12) + drone
    fade = int(SR * 1.2); out[:fade] *= np.linspace(0, 1, fade); out[-fade:] *= np.linspace(1, 0, fade)
    return (out / (np.max(np.abs(out)) + 1e-9) * 0.8).astype(np.float32)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("-o", "--out", default="bed.wav"); ap.add_argument("--seconds", type=float, default=45)
    ap.add_argument("--style", default="tension", choices=["tension", "phonk", "clock"]); ap.add_argument("--bpm", type=float)
    ap.add_argument("--seed", type=int, default=1); a = ap.parse_args()
    bpm = a.bpm or {"tension": 100, "phonk": 130, "clock": 120}[a.style]
    sf.write(a.out, np.stack([make(a.seconds, a.style, bpm, a.seed)] * 2, 1), SR); print(f"wrote {a.out} ({a.style}, {bpm} bpm)")
