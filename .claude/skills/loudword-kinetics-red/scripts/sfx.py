#!/usr/bin/env python3
"""Original voice (untouched) + quiet synthetic whooshes on the scene changes.
usage: sfx.py VIDEO CUTS.json OUT.wav"""
import sys, json, subprocess, wave
import numpy as np
v, c, o = sys.argv[1:4]; m = json.load(open(c)); SR = 48000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
N = int(m["duration"] * SR); y = np.zeros((N, 2), np.float32); n = min(N, len(x)); y[:n] = x[:n]
voice = np.sqrt(np.mean(x ** 2)); rng = np.random.default_rng(4)
def whoosh(d, f0, f1):
    k = int(d * SR); t = np.linspace(0, 1, k); e = np.sin(np.pi * t ** .8) ** 2; z = rng.standard_normal(k); lo = bp = 0.; out = np.empty(k)
    f = 2 * np.sin(np.pi * (f0 + (f1 - f0) * e) / SR)
    for i in range(k): lo += f[i] * bp; bp += f[i] * (z[i] - lo - .7 * bp); out[i] = bp
    out *= e; return out / np.sqrt(np.mean(out ** 2))
def boom(d=.9):
    t = np.arange(int(d * SR)) / SR; b = np.sin(2 * np.pi * (45 * t + 9 * (1 - np.exp(-t * 9)))) * np.exp(-t * 5) * np.minimum(1, t * 200); return b / np.sqrt(np.mean(b ** 2))
for i, q in enumerate(m["cuts"]):
    if q["in"] in (None, "cut"): continue
    last = i == len(m["cuts"]) - 1
    s = whoosh(.5, 250, 2600 if q["in"].startswith("whip") else 1300) * voice * .3
    a = int((q["at"] - .08) * SR); b = min(N, a + len(s)); y[a:b] += s[:b - a, None]
    if q["in"] == "iris":
        s = boom() * voice * (.8 if last else .4); a = int((q["at"] + .22) * SR); b = min(N, a + len(s)); y[a:b] += s[:b - a, None]
p = np.abs(y).max(); y *= min(1, .97 / p)
with wave.open(o, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
