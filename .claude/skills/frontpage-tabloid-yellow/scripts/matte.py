#!/usr/bin/env python3
"""Cut the speaker out of a video: colour + alpha WebP frames (RobustVideoMatting, CPU).

usage: matte.py VIDEO OUTDIR [--fps 30] [--start S --end E] [--keep x,y,w,h ...] [--width 1080] [--crop w:h:x:y] [--poly "x,y x,y ..." ...]

--keep  region (0..1 fractions) that is always opaque, for a mic or prop the
        model drops. Feathered. Repeatable.
--crop  use only this part of the picture (pixels), e.g. a landscape clip placed between
        blurred bars. --keep then counts inside the crop.
--poly  same as --keep but any shape, points in pixels of the output frame: for a mic arm
        or laptop, when the camera does not move. Repeatable.
Ranges are split across processes; each warms up on earlier frames so the seams match.
"""
import argparse, os, subprocess, sys
import numpy as np, onnxruntime as ort
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--fps", type=int, default=30); ap.add_argument("--start", type=float, default=0)
ap.add_argument("--end", type=float); ap.add_argument("--width", type=int, default=1080)
ap.add_argument("--keep", action="append", default=[]); ap.add_argument("--jobs", type=int, default=4)
ap.add_argument("--crop"); ap.add_argument("--poly", action="append", default=[])
ap.add_argument("--range", help=argparse.SUPPRESS)
ap.add_argument("--model", default=os.path.expanduser("~/.cache/tachverse-video/rvm.onnx"))
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height:format=duration",
                    "-of", "csv=p=0", a.video], capture_output=True, text=True, check=True).stdout.split()
W0, H0 = map(int, p[0].strip(",").split(",")[:2]); dur = float(p[1])
if a.crop: W0, H0 = map(int, a.crop.split(":")[:2])
W = a.width // 2 * 2; H = round(W * H0 / W0 / 2) * 2
end = min(a.end or dur, dur)
if not a.range:
    f0, f1 = int(a.start * a.fps), int(end * a.fps)
    cut = np.linspace(f0, f1, a.jobs + 1).astype(int)
    ps = [subprocess.Popen([sys.executable] + sys.argv + ["--range", f"{s},{e}"]) for s, e in zip(cut, cut[1:]) if e > s]
    sys.exit(max(q.wait() for q in ps))

s, e = map(int, a.range.split(",")); warm = min(12, s)
so = ort.SessionOptions(); so.intra_op_num_threads = 1; so.log_severity_level = 3
net = ort.InferenceSession(a.model, so, providers=["CPUExecutionProvider"])
keep = np.zeros((H, W), np.float32)
for k in a.keep:
    x, y, w, h = map(float, k.split(","))
    keep[int(y * H):int((y + h) * H), int(x * W):int((x + w) * W)] = 1
if a.keep: keep = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8)), np.float32) / 255
pm = Image.new("L", (W * 2, H * 2)); pd = ImageDraw.Draw(pm)
for q in a.poly: pd.polygon([tuple(float(v) * 2 for v in c.split(",")) for c in q.split()], fill=255)
poly = np.asarray(pm.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str((s - warm) / a.fps), "-i", a.video, "-vf",
                       (f"crop={a.crop}," if a.crop else "") + f"fps={a.fps},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4
ratio = np.array([min(1, 512 / max(W, H))], np.float32)
for i in range(s - warm, e):
    b = ff.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    rgb = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    x = rgb.transpose(2, 0, 1)[None].astype(np.float32) / 255
    fgr, pha, *rec = net.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": ratio})
    if i < s: continue
    al = np.maximum(pha[0, 0], keep)
    al = np.maximum(al, poly)
    # foreground colour removes the old background from soft edges
    f = np.where((pha[0, 0] > .02)[None], fgr[0], x[0]); f = np.where((poly > .5)[None], x[0], f)
    g = None
    im = np.concatenate([f, al[None]]).transpose(1, 2, 0)
    Image.fromarray((im.clip(0, 1) * 255).astype(np.uint8), "RGBA").save(f"{a.out}/{i:05d}.webp", quality=88, method=1)
ff.kill()
