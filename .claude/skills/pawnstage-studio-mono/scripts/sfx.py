#!/usr/bin/env python3
"""Original voice (untouched) + quiet synthetic cues.
usage: sfx.py VIDEO META.json OUT.wav     cue types: hit coin tick stamp shine switch whoosh"""
import sys, json, subprocess, wave
import numpy as np
v, c, o = sys.argv[1:4]; m = json.load(open(c)); SR = 48000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
N = int(m["duration"] * SR); y = np.zeros((N, 2), np.float32); n = min(N, len(x)); y[:n] = x[:n]
voice = np.sqrt(np.mean(x ** 2)); rng = np.random.default_rng(2)
T = lambda d: np.arange(int(d * SR)) / SR
def tone(d, f, a, dec):          # f(t) is a frequency curve
    t = T(d); return np.sin(2 * np.pi * np.cumsum(f(t)) / SR) * np.minimum(1, t / a) * np.exp(-t * dec)
def air(d, k):                   # smoothed noise
    t = T(d); z = np.convolve(rng.standard_normal(len(t)), np.ones(k) / k, "same"); return z * np.sin(np.pi * t / d) ** 2
def chord(d, fs, dec): return sum(tone(d, lambda t, f=f: f + 0 * t, .004, dec) for f in fs)
def mix(*xs):
    n = max(map(len, xs)); return sum(np.pad(q, (0, n - len(q))) for q in xs)
C = {
 "hit": (lambda: mix(tone(1.1, lambda t: 46 + 50 * np.exp(-t * 14), .004, 3.4), air(.5, 60) * .5), .85),
 "coin": (lambda: chord(.3, (2310 * rng.uniform(.96, 1.05), 3890, 5240), 17), .16),
 "tick": (lambda: mix(tone(.16, lambda t: 210 + 160 * np.exp(-t * 60), .001, 30), air(.03, 3) * .6), .3),
 "stamp": (lambda: mix(tone(.45, lambda t: 62 + 90 * np.exp(-t * 40), .002, 11), np.concatenate([air(.05, 4), np.zeros(10)])), .95),
 "shine": (lambda: chord(1.0, (1568, 2093, 3136), 4.5), .14),
 "switch": (lambda: mix(tone(.5, lambda t: 70 + 40 * np.exp(-t * 30), .002, 9), air(.03, 2)), .6),
 "whoosh": (lambda: air(.5, 22), .3)}
for q in m.get("sfx", []):
    f, g = C[q["type"]]; s = f(); s = s / np.sqrt(np.mean(s ** 2)) * voice * g * q.get("gain", 1)
    a = max(0, int((q["at"] - .02) * SR)); b = min(N, a + len(s)); y[a:b] += s[:b - a, None]
p = np.abs(y).max(); y *= min(1, .95 / p)
with wave.open(o, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
