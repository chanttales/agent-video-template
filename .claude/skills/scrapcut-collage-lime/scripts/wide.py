#!/usr/bin/env python3
"""Save the picture band of wide inserts (landscape shot between blurred bars) as frames.

usage: wide.py VIDEO OUTDIR --band y:h --ranges 0-0.733,29.533-32.433 [--fps 30]
       wide.py VIDEO --find          list the cuts, to see where inserts start and end
Prints the frame ranges to paste into project.json as "wide".
"""
import argparse, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out", nargs="?")
ap.add_argument("--band"); ap.add_argument("--ranges"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--find", action="store_true")
a = ap.parse_args()
if a.find:
    r = subprocess.run(["ffmpeg", "-i", a.video, "-vf", "scale=360:-2,select='gt(scene,0.1)',showinfo", "-f", "null", "-"], capture_output=True, text=True).stderr
    print(" ".join(re.findall(r"pts_time:([\d.]+)", r))); raise SystemExit
os.makedirs(a.out, exist_ok=True); y, h = a.band.split(":")
rs = [[round(float(x) * a.fps) for x in r.split("-")] for r in a.ranges.split(",")]
def cut(r):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", f"fps={a.fps},select='between(n,{r[0]},{r[1]-1})',crop=iw:{h}:0:{y}", "-fps_mode", "passthrough",
                    "-start_number", str(r[0]), "-q:v", "2", f"{a.out}/%05d.jpg"], check=True)
with ThreadPoolExecutor(3) as p: list(p.map(cut, rs))
print(rs)
