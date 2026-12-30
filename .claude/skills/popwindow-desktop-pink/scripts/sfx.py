#!/usr/bin/env python3
"""Original voice (untouched) + quiet synthetic cues.
usage: sfx.py VIDEO META.json OUT.wav     cue types: click pop error type done whoosh off"""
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
C = {
 "click": (lambda: np.concatenate([air(.012, 2), np.zeros(int(.05 * SR)), air(.01, 2) * .6]), .4),
 "pop": (lambda: tone(.12, lambda t: 480 + 420 * np.exp(-t * 60), .002, 36), .4),
 "error": (lambda: chord(.4, (196, 233, 294), 8), .4),
 "type": (lambda: np.concatenate([np.concatenate([air(.01, 2) * (.5 + rng.random() * .5), np.zeros(int((.035 + rng.random() * .03) * SR))]) for _ in range(9)]), .16),
 "done": (lambda: np.concatenate([chord(.11, (784,), 9), chord(.5, (1047, 1319), 7)]), .28),
 "whoosh": (lambda: air(.45, 16), .3),
 "off": (lambda: tone(.6, lambda t: 900 * np.exp(-t * 7) + 40, .003, 5), .5)}
for q in m.get("sfx", []):
    f, g = C[q["type"]]; s = f(); s = s / np.sqrt(np.mean(s ** 2)) * voice * g
    a = max(0, int((q["at"] - .02) * SR)); b = min(N, a + len(s)); y[a:b] += s[:b - a, None]
p = np.abs(y).max(); y *= min(1, .95 / p)
with wave.open(o, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
