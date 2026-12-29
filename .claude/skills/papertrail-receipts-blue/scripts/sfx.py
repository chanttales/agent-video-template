#!/usr/bin/env python3
"""Original voice (untouched) + quiet synthetic cues.
usage: sfx.py VIDEO META.json OUT.wav     cue types: pop thud wipe print pen tear"""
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
C = {
 "pop": (lambda: tone(.12, lambda t: 520 + 500 * np.exp(-t * 60), .002, 38), .55),
 "thud": (lambda: tone(.5, lambda t: 46 + 70 * np.exp(-t * 30), .004, 9), .9),
 "wipe": (lambda: air(.7, 18), .4),
 "print": (lambda: np.concatenate([air(.035, 3) * (1 if i % 2 else .7) for i in range(8)]), .3),
 "pen": (lambda: air(.32, 6) * (1 + .6 * np.sin(2 * np.pi * 17 * T(.32))), .2),
 "tear": (lambda: air(.5, 2) * (.35 + rng.random(len(T(.5))) ** 6 * 2.2) * np.exp(-T(.5) * 3), .5)}
for q in m.get("sfx", []):
    f, g = C[q["type"]]; s = f(); s = s / np.sqrt(np.mean(s ** 2)) * voice * g
    a = max(0, int((q["at"] - .02) * SR)); b = min(N, a + len(s)); y[a:b] += s[:b - a, None]
p = np.abs(y).max(); y *= min(1, .95 / p)
with wave.open(o, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
