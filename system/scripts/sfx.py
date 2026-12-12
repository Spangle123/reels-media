#!/usr/bin/env python3
"""Original synthesized sound effects (no samples) + an event-list mixer.

Library: whoosh, impact, pop, riser, ding, tick, glitch.
Usage as module: from sfx import render_events; render_events([(t, "whoosh", gain), ...], seconds, "sfx.wav")
"""
import numpy as np, soundfile as sf

SR = 44100
rng = np.random.default_rng(3)


def _env(n, a, r):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)


def _bandnoise(n, lo, hi):
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, n)


def whoosh(d=0.45):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.zeros(n); seg = 2048
    for i in range(0, n, seg):  # swept band-pass noise
        c = 300 + 5000 * np.sin(np.pi * min(i / n, 1)) ** 2
        x[i:i + seg] = _bandnoise(min(seg, n - i), c * 0.5, c * 1.5)
    shape = np.sin(np.pi * t / d) ** 2
    return x * shape / (np.abs(x).max() + 1e-9)


def impact(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    f = 42 + 120 * np.exp(-t * 25)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.35)
    crack = _bandnoise(n, 1500, 9000) * _env(n, 0.001, 0.03)
    return 0.9 * boom + 0.5 * crack


def pop(d=0.12):
    n = int(d * SR); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 30) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.03)


def riser(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * np.cumsum(200 + 1200 * (t / d) ** 2) / SR)
    noise = _bandnoise(n, 2000, 10000) * (t / d) ** 2
    return (0.5 * tone + 0.4 * noise) * (t / d) ** 1.5


def ding(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(1318, 1), (2637, .5), (3951, .25), (1975, .3)])
    return x * _env(n, 0.002, 0.25) / 2


def tick(d=0.04):
    n = int(d * SR); return _bandnoise(n, 3000, 9000) * _env(n, 0.0005, 0.008) * 3


def glitch(d=0.25):
    n = int(d * SR); x = np.sign(np.sin(2 * np.pi * 180 * np.arange(n) / SR)) * 0.4
    x[::7] = rng.standard_normal(len(x[::7])); return x * _env(n, 0.001, 0.1)


LIB = {"whoosh": whoosh, "impact": impact, "pop": pop, "riser": riser, "ding": ding, "tick": tick, "glitch": glitch}
_cache = {}


def render_events(events, seconds, out):
    """events: list of (time_s, name, gain_linear). Writes stereo wav."""
    N = int(seconds * SR) + SR; mix = np.zeros(N)
    for t, name, g in events:
        if name not in _cache: _cache[name] = LIB[name]().astype(np.float64)
        s = _cache[name]; i = max(0, int(t * SR)); j = min(N, i + len(s))
        if j > i: mix[i:j] += g * s[:j - i]
    peak = np.abs(mix).max()
    if peak > 0.95: mix *= 0.95 / peak
    sf.write(out, np.stack([mix, mix], 1).astype(np.float32), SR)
    return out


if __name__ == "__main__":
    import sys
    t = 0.2; ev = []
    for k in LIB: ev.append((t, k, 0.8)); t += 1.4
    print(render_events(ev, t + 1, sys.argv[1] if len(sys.argv) > 1 else "sfx_demo.wav"))
