#!/usr/bin/env python3
"""Original voice (untouched) + quiet synthetic cues.
usage: sfx.py VIDEO META.json OUT.wav     cue types: hit pop paper hero tick scratch whoosh"""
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
 "hit": (lambda: mix(tone(1.0, lambda t: 48 + 60 * np.exp(-t * 16), .004, 4), air(.4, 40) * .4), .8),
 "pop": (lambda: tone(.12, lambda t: 420 + 380 * np.exp(-t * 60), .002, 36), .3),
 "paper": (lambda: np.concatenate([air(.09, 3), air(.14, 5) * .6]), .22),
 "hero": (lambda: mix(tone(.3, lambda t: 90 + 120 * np.exp(-t * 30), .003, 14), air(.2, 9) * .5), .42),
 "tick": (lambda: mix(tone(.14, lambda t: 230 + 160 * np.exp(-t * 60), .001, 32), air(.03, 3) * .6), .28),
 "scratch": (lambda: np.concatenate([air(.11, 4), air(.09, 3) * .8, air(.12, 4)]), .14),
 "whoosh": (lambda: air(.4, 18), .3)}
for q in m.get("sfx", []):
    f, g = C[q["type"]]; s = f(); s = s / np.sqrt(np.mean(s ** 2)) * voice * g * q.get("gain", 1)
    a = max(0, int((q["at"] - .02) * SR)); b = min(N, a + len(s)); y[a:b] += s[:b - a, None]
p = np.abs(y).max(); y *= min(1, .95 / p)
with wave.open(o, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
