#!/usr/bin/env python3
"""Save the source picture as numbered frames, for scenes that show the recording.

usage: film.py VIDEO OUTDIR [--crop w:h:x:y] [--fps 30]
       film.py VIDEO --find        list the camera cuts
--crop keeps only part of the picture, e.g. a landscape shot placed between blurred bars.
"""
import argparse, os, re, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out", nargs="?")
ap.add_argument("--crop"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--find", action="store_true")
a = ap.parse_args()
if a.find:
    r = subprocess.run(["ffmpeg", "-i", a.video, "-vf", "scale=180:-1,select='gt(scene,0.12)',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    print("cuts:", *re.findall(r"pts_time:([0-9.]+)", r)); raise SystemExit
os.makedirs(a.out, exist_ok=True)
vf = f"fps={a.fps}" + (f",crop={a.crop}" if a.crop else "")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", vf, "-q:v", "2", "-start_number", "0", a.out + "/%05d.jpg"], check=True)
print(len(os.listdir(a.out)), "frames in", a.out)
