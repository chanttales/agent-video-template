#!/usr/bin/env python3
"""Transcribe a clip: Whisper gives readable text, a CTC model gives timing.

usage: transcribe.py VIDEO OUT.json [--lang id] [--models DIR] [--text FILE]

Whisper words are aligned to the CTC characters, so each word gets a start/end.
Pass --text with a corrected transcript to re-time it without Whisper.
Words whose letters barely match get "check": true - listen/verify those.
"""
import argparse, glob, json, os, re, subprocess, difflib
from concurrent.futures import ThreadPoolExecutor
import numpy as np, sherpa_onnx

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--lang", default="id"); ap.add_argument("--text")
ap.add_argument("--models", default=os.path.expanduser("~/.cache/loudword-kinetics-red"))
a = ap.parse_args()
SR = 16000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
pcm = np.frombuffer(raw, np.float32)
dur = len(pcm) / SR

def chunks(limit=25.0, back=8):
    """Cut long audio at the quietest moment before the limit."""
    out, s, n = [], 0, len(pcm)
    while n - s > limit * SR:
        lo, hi = int(s + (limit - back) * SR), int(s + limit * SR)
        w = int(.1 * SR)
        e = [np.square(pcm[i:i + w]).mean() for i in range(lo, hi - w, w // 2)]
        c = lo + int(np.argmin(e)) * (w // 2) + w // 2
        out.append((s, c)); s = c
    return out + [(s, n)]

def run(rec, s, e):
    st = rec.create_stream(); st.accept_waveform(SR, pcm[s:e]); rec.decode_stream(st); return st.result

def whisper():
    if a.text: return open(a.text, encoding="utf-8").read()
    d = glob.glob(a.models + "/sherpa-onnx-whisper-*")[0]
    g = lambda p: sorted(glob.glob(f"{d}/{p}"), key=len)[0]
    w = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=g("*-encoder.onnx"), decoder=g("*-decoder.onnx"),
            tokens=g("*-tokens.txt"), language=a.lang, num_threads=2)
    return " ".join(run(w, s, e).text.strip() for s, e in chunks())

pool = ThreadPoolExecutor(1); job = pool.submit(whisper)

d = glob.glob(a.models + "/sherpa-onnx-omnilingual*")[0]
c = sherpa_onnx.OfflineRecognizer.from_omnilingual_asr_ctc(model=d + "/model.int8.onnx", tokens=d + "/tokens.txt", num_threads=2)
chars, ctc = [], ""
for s, e in chunks(4.5, 3):   # the CTC model drops words on long, fast speech
    r = run(c, s, e); ctc += r.text + " "
    for tok, t in zip(r.tokens, r.timestamps):
        for ch in tok.lower():
            if ch.isalnum(): chars.append((ch, t + s / SR))

text = job.result()
words = text.split()
flat, owner = [], []
for i, wd in enumerate(words):
    for ch in re.sub(r"\W", "", wd.lower()): flat.append(ch); owner.append(i)
hits = {}
for b in difflib.SequenceMatcher(None, flat, [x[0] for x in chars], autojunk=False).get_matching_blocks():
    for k in range(b.size): hits.setdefault(owner[b.a + k], []).append(chars[b.b + k][1])
rows = []
for i, wd in enumerate(words):
    h = hits.get(i, []); n = len(re.sub(r"\W", "", wd)) or 1
    rows.append({"w": wd, "s": h[0] if h else None, "e": h[-1] + .08 if h else None, "check": len(h) / n < .5})
for i, r in enumerate(rows):          # fill gaps by interpolation
    if r["s"] is None:
        p = rows[i - 1]["e"] if i else 0
        nx = next((q["s"] for q in rows[i + 1:] if q["s"] is not None), dur)
        r["s"], r["e"] = p, min(nx, p + .25)
for r in rows: r["s"], r["e"] = round(float(r["s"]), 2), round(float(r["e"]), 2)
json.dump({"duration": round(dur, 3), "text": text, "ctc_text": ctc.strip(), "words": rows},
          open(a.out, "w"), ensure_ascii=False, indent=1)
print("CTC  :", ctc); print("TEXT :", text)
print(" ".join(f"{r['w']}{'(?)' if r['check'] else ''}@{r['s']}" for r in rows))
