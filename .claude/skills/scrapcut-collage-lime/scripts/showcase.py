#!/usr/bin/env python3
"""Before/after video: the raw clip on the left, the finished edit on the right. Works for any skill's result.

usage: showcase.py RAW.mp4 RESULT.mp4 OUTDIR [--title "Jadi Siap Tayang"] [--over "Dari satu rekaman biasa"] [--under "..."]
                   [--task "Edit klip ini"] [--file mentah.mp4] [--items "Teks ikut ucapan@1.2;Ganti latar@1.6;..."] [--end SECONDS]
then:  node render.mjs OUTDIR RESULT.mp4 OUT.mp4 --page showcase.html
Items get their tick at the second after @, when that effect is first seen."""
import argparse, glob, json, os, subprocess, sys
import numpy as np
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for q in ("raw", "result", "out"): ap.add_argument(q)
ap.add_argument("--title", default="Jadi Siap Tayang"); ap.add_argument("--over", default="Dari satu rekaman biasa"); ap.add_argument("--under", default="")
ap.add_argument("--task", default="Edit klip ini"); ap.add_argument("--file", default="mentah.mp4"); ap.add_argument("--end", type=float)
ap.add_argument("--items", default="Teks ikut ucapan@1;Ganti latar@2;Kolase foto@3;Efek suara@4")
a = ap.parse_args(); D = os.path.abspath(a.out)
dur = lambda v: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], capture_output=True, text=True, check=True).stdout)
end = min(a.end or 1e9, dur(a.result)); fps = 30; ps = []
for v, n, w in ((a.raw, "raw", 760), (a.result, "jadi", 1080)):
    os.makedirs(f"{D}/{n}", exist_ok=True); [os.remove(f) for f in glob.glob(f"{D}/{n}/*.jpg")]
    ps.append(subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-t", str(end), "-i", v, "-vf", f"fps={fps},scale={w}:-2", "-q:v", "3", "-start_number", "0", f"{D}/{n}/%05d.jpg"]))
if any(p.wait() for p in ps): sys.exit("ffmpeg gagal")
x = np.abs(np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-t", str(end), "-i", a.result, "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32))
pk = np.array([q.max() if len(q) else 0 for q in np.array_split(x, 110)]); pk = (pk / max(pk.max(), 1e-6)) ** .7
it = [(lambda t, s: dict(t=t, at=float(s or 0)))(*(q + "@").split("@")[:2]) for q in a.items.split(";")]
json.dump(dict(fps=fps, duration=end, raw=len(os.listdir(D + "/raw")), jadi=len(os.listdir(D + "/jadi")), over=a.over, title=a.title, under=a.under, task=a.task, file=a.file, items=it, peaks=[round(float(v), 3) for v in pk]), open(D + "/showcase.json", "w"), indent=1, ensure_ascii=False)
print(D, round(end, 2), "detik")
