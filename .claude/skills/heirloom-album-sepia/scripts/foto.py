#!/usr/bin/env python3
"""Find free photos for a collage, cut the object out, keep the credits.

foto.py search PROJECT_DIR "stack of coins" ["old house" ...] [--n 12]
    -> foto/cari/<query>.jpg (numbered sheet) and .json. LOOK at the sheet, then pick.
foto.py pick PROJECT_DIR "stack of coins" 3 NAME [--cut] [--crop x,y,w,h]
    -> foto/NAME.webp (transparent with --cut) and a line in foto/kredit.json
foto.py add PROJECT_DIR FILE NAME [--cut] [--crop x,y,w,h]     same for a photo you already have

Sources: Wikimedia Commons and Openverse. Only licences that allow commercial use and changes are
shown: public domain, CC0, CC BY (needs the credit). Search in English, it finds far more.
Both sites limit how often one address may ask (Openverse: 10 searches a day without an account), so the
tool waits when told to; a search can take a minute. Run it in the background.
--crop is in fractions 0-1 and happens before the cut.
--outline "x,y x,y ..." (fractions, after the crop) cuts along your own line instead: for drawings and
engravings, where --cut leaves holes.
"""
import argparse, concurrent.futures as cf, html, io, json, os, re, sys, threading, time, urllib.error, urllib.parse, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageOps

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("cmd", choices=["search", "pick", "add"]); ap.add_argument("project"); ap.add_argument("args", nargs="+")
ap.add_argument("--n", type=int, default=12); ap.add_argument("--cut", action="store_true"); ap.add_argument("--crop"); ap.add_argument("--outline")
ap.add_argument("--model", default=os.path.expanduser("~/.cache/tachverse-video/isnet.onnx"))
a = ap.parse_args(); D = os.path.join(a.project, "foto"); S = os.path.join(D, "cari"); os.makedirs(S, exist_ok=True)
slug = lambda q: re.sub(r"\W+", "-", q.lower()).strip("-")
UA = {"User-Agent": "collage-photo-search/1.0"}
LAST = {}; LOCK = threading.Lock()
def get(u, tries=5):  # at most two requests a second per site, and wait when the site says so
    h = urllib.parse.urlparse(u).netloc
    with LOCK: t = max(time.time(), LAST.get(h, 0) + (4 if "/api.php" in u else .6)); LAST[h] = t
    time.sleep(max(0, t - time.time()))
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25) as r: return r.read()
    except urllib.error.HTTPError as e:
        w = e.headers.get("Retry-After", ""); w = int(w) if w.isdigit() else 8
        if e.code != 429 or tries < 2 or w > 90: raise
        with LOCK: LAST[h] = time.time() + w + 1
        return get(u, tries - 1)
text = lambda s: html.unescape(re.sub(r"<[^>]+>", " ", s or "")).split()
FREE = re.compile(r"^(public domain|pd\b|pdm|cc0|cc[- ]?zero|cc[- ]by[- ][1-4]\.\d|no restrictions)", re.I)  # not SA, NC or ND
def commons(q):
    n = 0
    for page in range(4):
        p = dict(action="query", format="json", generator="search", gsrnamespace=6, gsrlimit=50, gsroffset=page * 50, gsrsearch=q + " filetype:bitmap",
                 prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1280, iiextmetadatafilter="LicenseShortName|Artist")
        for k in range(4):  # the search server sometimes says it is busy
            r = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
            if "error" not in r: break
            time.sleep(12)
        else: raise RuntimeError(r["error"]["info"])
        for x in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda x: x["index"]):
            i = x["imageinfo"][0]; m = i.get("extmetadata", {}); v = lambda k: " ".join(text(m.get(k, {}).get("value")))
            if FREE.match(v("LicenseShortName")) and min(i["width"], i["height"]) >= 500:
                n += 1; yield dict(url=i.get("thumburl") or i["url"], page=i["descriptionurl"], by=v("Artist")[:80] or "tidak disebut", licence=v("LicenseShortName"), title=x["title"][5:])
        if n >= a.n or "continue" not in r: return

def openverse(q):
    r = json.loads(get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(dict(q=q, license="cc0,pdm,by", category="photograph", page_size=20))))
    for x in r["results"]:
        if min(x.get("width") or 999, x.get("height") or 999) < 500: continue
        yield dict(url=x["thumbnail"] + "?full_size=true", page=x["foreign_landing_url"], by=(x.get("creator") or "tidak disebut")[:80],
                   licence=("CC " if x["license"] == "by" else "") + x["license"].upper() + " " + (x.get("license_version") or ""), title=x.get("title") or "")

def search(q):
    found = []; err = []
    for f in (commons, openverse):
        try: found.append(list(f(q)))
        except Exception as e: err.append(f"{f.__name__}: {e}")
    mix = [r[i] for i in range(50) for r in found if i < len(r)][:a.n + 2]
    def pic(r):
        try: return r, ImageOps.exif_transpose(Image.open(io.BytesIO(get(r["url"])))).convert("RGB")
        except Exception as e: err.append(f"{r['title'][:30]}: {e}")
    with cf.ThreadPoolExecutor(3) as ex: ok = [x for x in ex.map(pic, mix) if x][:a.n]
    if not ok: return f"{q}: tidak ada hasil. " + "; ".join(err[:3])
    w = 300; sh = Image.new("RGB", (w * 6, w * ((len(ok) + 5) // 6)), "white"); d = ImageDraw.Draw(sh)
    for i, (r, im) in enumerate(ok):
        x, y = i % 6 * w, i // 6 * w; r["file"] = f"{slug(q)}-{i + 1}.jpg"; im.save(f"{S}/{r['file']}", quality=93)
        t = ImageOps.contain(im, (w - 6, w - 6)); sh.paste(t, (x + 3, y + 3)); d.rectangle([x + 3, y + 3, x + 40, y + 30], fill="black"); d.text((x + 10, y + 6), str(i + 1), fill="white", font_size=20)
    sh.save(f"{S}/{slug(q)}.jpg", quality=85); json.dump([r for r, _ in ok], open(f"{S}/{slug(q)}.json", "w"), indent=1, ensure_ascii=False)
    return "\n".join([f"{q}: {S}/{slug(q)}.jpg"] + [f"  {i + 1}. {r['licence']} | {r['by']} | {r['title'][:60]}" for i, (r, _) in enumerate(ok)] + err[:3])

def cut(im):
    import onnxruntime as ort
    ort.set_default_logger_severity(3); net = ort.InferenceSession(a.model, providers=["CPUExecutionProvider"])
    x = np.asarray(im.resize((1024, 1024), Image.LANCZOS), np.float32) / 255 - .5
    m = net.run(None, {net.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]; m = (m - m.min()) / (np.ptp(m) + 1e-6)
    m = Image.fromarray((np.clip((m - .12) / .76, 0, 1) * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS)
    im = im.convert("RGBA"); im.putalpha(m); bb = m.point(lambda v: 255 * (v > 40)).getbbox(); return im.crop(bb) if bb else im

def keep(path, name, info):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if a.crop: x, y, w, h = map(float, a.crop.split(",")); im = im.crop((int(x * im.width), int(y * im.height), int((x + w) * im.width), int((y + h) * im.height)))
    if a.cut: im = cut(im)
    if a.outline:
        q = [tuple(float(v) for v in c.split(",")) for c in a.outline.split()]; m = Image.new("L", (im.width * 2, im.height * 2))
        ImageDraw.Draw(m).polygon([(x * m.width, y * m.height) for x, y in q], fill=255); im = im.convert("RGBA"); im.putalpha(m.resize(im.size, Image.LANCZOS)); im = im.crop(m.resize(im.size).getbbox())
    im.thumbnail((1400, 1400), Image.LANCZOS); im.save(f"{D}/{name}.webp", quality=90)
    k = f"{D}/kredit.json"; c = json.load(open(k)) if os.path.exists(k) else {}; c[name] = info; json.dump(c, open(k, "w"), indent=1, ensure_ascii=False)
    print(f"{D}/{name}.webp", im.size, "|", info.get("licence", "dari pengguna"), "|", info.get("by", ""))

if a.cmd == "search":
    for q in a.args: print(search(q), flush=True)
elif a.cmd == "pick":
    q, n, name = a.args; r = json.load(open(f"{S}/{slug(q)}.json"))[int(n) - 1]
    keep(f"{S}/{r['file']}", name, {k: r[k] for k in ("title", "by", "licence", "page")})
else: keep(a.args[0], a.args[1], {})
