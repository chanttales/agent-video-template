#!/usr/bin/env python3
"""Original voice (untouched) + quiet synthetic cues.
usage: sfx.py VIDEO META.json OUT.wav     cue types: the keys of C below"""
import sys, json, subprocess, wave
import numpy as np
v, c, o = sys.argv[1:4]; m = json.load(open(c)); SR = 48000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
N = int(m["duration"] * SR); y = np.zeros((N, 2), np.float32); n = min(N, len(x)); y[:n] = x[:n]
voice = max(.02, np.sqrt(np.mean(x ** 2))) if np.abs(x).max() > .01 else .05; rng = np.random.default_rng(2)
T = lambda d: np.arange(int(d * SR)) / SR
def tone(d, f, a, dec):          # f(t) is a frequency curve
    t = T(d); return np.sin(2 * np.pi * np.cumsum(f(t)) / SR) * np.minimum(1, t / a) * np.exp(-t * dec)
def air(d, k):                   # smoothed noise
    t = T(d); z = np.convolve(rng.standard_normal(len(t)), np.ones(k) / k, "same"); return z * np.sin(np.pi * t / d) ** 2
flat = lambda f: lambda t: f + 0 * t
def mix(*xs):
    n = max(map(len, xs)); return sum(np.pad(q, (0, n - len(q))) for q in xs)
def late(s, z): return np.concatenate([np.zeros(int(s * SR)), z])
def whistle(d): t = T(d); return np.sin(2 * np.pi * np.cumsum(2750 + 90 * np.sin(2 * np.pi * 38 * t)) / SR) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .04)
def crowd(d): t = T(d); z = np.convolve(rng.standard_normal(len(t)), np.ones(26) / 26, "same"); z -= np.convolve(z, np.ones(180) / 180, "same"); return z * np.sin(np.pi * t / d) ** 1.3
C = {
 "hit": (lambda: mix(tone(1.0, lambda t: 48 + 60 * np.exp(-t * 16), .004, 4), air(.4, 40) * .4), .42),
 "thump": (lambda: mix(tone(.3, lambda t: 70 + 90 * np.exp(-t * 40), .002, 15), air(.05, 5) * .7), .36),
 "pop": (lambda: tone(.12, lambda t: 420 + 380 * np.exp(-t * 60), .002, 36), .26),
 "tick": (lambda: mix(tone(.06, flat(1500), .001, 90), air(.02, 2) * .5), .16),
 "roll": (lambda: mix(*[late(i * .055, tone(.04, flat(1250), .001, 110)) for i in range(7)]), .15),
 "paper": (lambda: np.concatenate([air(.09, 3), air(.14, 5) * .6]), .2),
 "page": (lambda: mix(air(.45, 6), late(.1, air(.25, 3) * .5)), .26),
 "scratch": (lambda: np.concatenate([air(.11, 4), air(.09, 3) * .8, air(.12, 4)]), .12),
 "whoosh": (lambda: air(.4, 18), .28),
 "shutter": (lambda: mix(air(.03, 2), late(.07, air(.04, 3) * .8), tone(.08, flat(180), .001, 50) * .6), .3),
 "glitch": (lambda: np.concatenate([np.sign(tone(.03, flat(f), .001, 6)) * .5 * a for f, a in ((220, 1), (900, .6), (90, 1), (1400, .4), (300, .8))]), .11),
 "whistle": (lambda: np.concatenate([whistle(.16), np.zeros(int(.05 * SR)), whistle(.42)]), .13),
 "crowd": (lambda: crowd(2.2), .13),
 "beep": (lambda: tone(.14, flat(880), .004, 16), .13),
 "scan": (lambda: mix(tone(.7, lambda t: 300 + 900 * t, .1, 3.2), air(.6, 10) * .25), .12),
 "flat": (lambda: tone(1.1, flat(740), .01, .8) * np.minimum(1, (1.1 - T(1.1)) / .1), .1),
 "press": (lambda: mix(tone(.16, lambda t: 110 + 60 * np.exp(-t * 50), .002, 22), air(.05, 4), late(.11, air(.06, 6) * .6)), .24),
}
for q in m.get("sfx", []):
    f, g = C[q["type"]]; s = f(); s = s / np.sqrt(np.mean(s ** 2)) * voice * g * q.get("gain", 1)
    a = max(0, int((q["at"] - .02) * SR)); b = min(N, a + len(s))
    if b > a: y[a:b] += s[:b - a, None]
p = np.abs(y).max(); y *= min(1, .95 / p) if p else 1
with wave.open(o, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
