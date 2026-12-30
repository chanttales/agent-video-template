#!/usr/bin/env python3
"""Original voice (untouched) + quiet synthetic cues.
usage: sfx.py VIDEO META.json OUT.wav     cue types: jump coin hit power alarm blip zap"""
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
def sq(d, f, dec, duty=.5):      # square wave, held in short steps like an old sound chip
    t = T(d); st = np.floor(t * 60) / 60; ph = np.cumsum(f(st)) / SR; return np.where(ph % 1 < duty, 1., -1.) * np.exp(-t * dec) * np.minimum(1, t / .002)
C = {
 "jump": (lambda: sq(.2, lambda t: 260 + 1700 * t, 9, .25), .22),
 "coin": (lambda: sq(.32, lambda t: np.where(t < .07, 988, 1319), 9, .5), .2),
 "blip": (lambda: sq(.07, lambda t: 620 + 0 * t, 25, .25), .16),
 "hit": (lambda: np.repeat(rng.standard_normal(1600), 9)[:int(.3 * SR)] * np.exp(-T(.3) * 13) + tone(.3, lambda t: 50 + 90 * np.exp(-t * 25), .003, 9), .6),
 "zap": (lambda: sq(.3, lambda t: 1500 - 4300 * t + 200 * np.sin(t * 400), 7, .3), .2),
 "power": (lambda: sq(.6, lambda t: 220 * 2 ** (np.floor(t * 18) / 6), 2.5, .4), .2),
 "alarm": (lambda: sq(.6, lambda t: np.where((t * 6) % 1 < .5, 440, 330), 1.5, .5), .16)}
for q in m.get("sfx", []):
    f, g = C[q["type"]]; s = f(); s = s / np.sqrt(np.mean(s ** 2)) * voice * g
    a = max(0, int((q["at"] - .02) * SR)); b = min(N, a + len(s)); y[a:b] += s[:b - a, None]
p = np.abs(y).max(); y *= min(1, .95 / p)
with wave.open(o, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
