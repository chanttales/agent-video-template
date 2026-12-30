#!/usr/bin/env python3
"""Render the 3D shots of project.json with Blender Cycles (pip install bpy).

usage: scenes.py PROJECT_DIR [--shots id,id] [--stills 1.2,3.4] [--width 540] [--samples 12]
Writes PROJECT_DIR/plates/00000.jpg ... (one per rendered frame) and screen.json (laptop screen corners).
Units: a pawn is 1 high. Floor z=0, camera looks towards +y. Existing plates are kept, so a stopped run resumes.
"""
import argparse, json, math, os, sys, time, random
for q in (os.environ.get("TACHVERSE_BPY"), os.path.expanduser("~/.cache/tachverse-video/bpy")):
    if q and os.path.isdir(q): sys.path.append(q)
import bpy, bmesh
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--shots"); ap.add_argument("--stills"); ap.add_argument("--out")
ap.add_argument("--width", type=int, default=540); ap.add_argument("--samples", type=int, default=12); ap.add_argument("--time", action="store_true", help="print the time of every frame")
a = ap.parse_args()
PD = os.path.abspath(a.project); PJ = json.load(open(PD + "/project.json")); FPS = PJ.get("fps", 30)
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
OUT = a.out or PD + "/plates"; os.makedirs(OUT, exist_ok=True)
rnd = lambda x: math.floor(x + .5)  # same rounding as the browser
cl = lambda x: max(0., min(1., x)); io = lambda x: (lambda k: k * k * (3 - 2 * k))(cl(x)); eo = lambda x: 1 - (1 - cl(x)) ** 3
lerp = lambda p, q, k: [u + (v - u) * k for u, v in zip(p, q)]
UP = []  # functions of time, run before every frame
MATS = {}

def track(keys, t, f=io):
    """[[time, duration, value], ...] -> value at t"""
    v = keys[0][2]
    for s, d, w in keys[1:]:
        k = f((t - s) / d) if d else float(t >= s)
        v = lerp(v, w, k) if isinstance(w, list) else v + (w - v) * k
    return v

# ---- materials ---------------------------------------------------------------------------------
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree
    return m, n, n.nodes["Principled BSDF"]

def noise(n, scale, detail, stretch=(1, 1, 1), kind="ShaderNodeTexNoise"):
    c = n.nodes.new("ShaderNodeTexCoord"); mp = n.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
    x = n.nodes.new(kind); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail
    n.links.new(c.outputs["Object"], mp.inputs[0]); n.links.new(mp.outputs[0], x.inputs["Vector"]); return x

def ramp(n, src, stops):
    r = n.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1) if len(c) == 3 else c
    n.links.new(src, r.inputs[0]); return r

def bump(n, b, src, k, dist=.02):
    u = n.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = k; u.inputs["Distance"].default_value = dist
    n.links.new(src, u.inputs["Height"]); n.links.new(u.outputs[0], b.inputs["Normal"])

def mat(name):
    if name in MATS: return MATS[name]
    m, n, b = nodes(name); I = b.inputs
    def flat(c, r, metal=0): I["Base Color"].default_value = (*c, 1); I["Roughness"].default_value = r; I["Metallic"].default_value = metal
    if name == "marble":
        flat((.86, .85, .82), .28); x = noise(n, 2.2, 8); x.inputs["Distortion"].default_value = 1.4
        n.links.new(ramp(n, x.outputs[0], [(.44, (.9, .89, .86)), (.5, (.72, .7, .67)), (.55, (.9, .89, .86))]).outputs[0], I["Base Color"])
    elif name == "black": flat((.012, .012, .014), .22); I["Coat Weight"].default_value = .5
    elif name == "gold": flat((1, .66, .2), .2, 1); x = noise(n, 14, 4); n.links.new(ramp(n, x.outputs[0], [(.3, (.16,) * 3), (.7, (.3,) * 3)]).outputs[0], I["Roughness"])
    elif name == "darkfloor":
        flat((.012, .012, .014), .3); x = noise(n, 1.1, 9)
        n.links.new(ramp(n, x.outputs[0], [(.3, (.16,) * 3), (.7, (.42,) * 3)]).outputs[0], I["Roughness"]); bump(n, b, noise(n, 5, 6).outputs[0], .12)
    elif name == "plaster": flat((.83, .83, .82), .85); bump(n, b, noise(n, 30, 5).outputs[0], .05)
    elif name in ("desk", "oak"):
        x = noise(n, 1.6, 8, (.5, 9, 9)); x.inputs["Distortion"].default_value = .5
        d = [(.3, (.085, .038, .016)), (.5, (.19, .092, .04)), (.72, (.3, .155, .07))] if name == "desk" else [(.3, (.42, .27, .15)), (.5, (.56, .38, .22)), (.72, (.66, .47, .29))]
        n.links.new(ramp(n, x.outputs[0], d).outputs[0], I["Base Color"]); I["Roughness"].default_value = .38 if name == "desk" else .5; bump(n, b, x.outputs[0], .12)
    elif name == "alu": flat((.62, .63, .65), .3, 1)
    elif name == "key": flat((.02, .02, .022), .5)
    elif name == "off": flat((0, 0, 0), .12)
    elif name == "stampred": flat((.55, .03, .02), .15); I["Coat Weight"].default_value = 1
    elif name == "leather": flat((.05, .02, .012), .45); bump(n, b, noise(n, 60, 3).outputs[0], .2)
    elif name == "leaf": flat((.05, .13, .05), .5)
    elif name == "roof": flat((.05, .043, .042), .5)
    elif name == "window": flat((0, 0, 0), .4); I["Emission Color"].default_value = (1, .62, .25, 1); I["Emission Strength"].default_value = 3
    else: raise SystemExit("unknown material: " + name)
    MATS[name] = m; return m

# ---- geometry -----------------------------------------------------------------------------------
def obj(name, bm=None, m=None, smooth=True, data=None):
    if bm is not None:
        data = bpy.data.meshes.new(name); bm.to_mesh(data); bm.free()
        if smooth:
            for f in data.polygons: f.use_smooth = True
    o = bpy.data.objects.new(name, data); bpy.context.collection.objects.link(o)
    if m: o.data.materials.append(mat(m) if isinstance(m, str) else m)
    return o

def bevel(o, w, seg=3):
    b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = .6
    o.modifiers.new("n", "WEIGHTED_NORMAL"); return o

def box(x, y, z, sx, sy, sz, m, bev=.02, name="box"):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    o = obj(name, bm, m); o.location = (x, y, z)
    return bevel(o, bev) if bev else o

def lathe(prof, m, seg=64, name="lathe"):
    bm = bmesh.new(); vs = [bm.verts.new((r, 0, z)) for r, z in prof]; es = [bm.edges.new(q) for q in zip(vs, vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj(name, bm, m)

def smooth_prof(pts, n=6):
    """Catmull-Rom through the points; a repeated point keeps a hard edge"""
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for j in range(n):
            t = j / n; out.append(tuple(max(0, .5 * (2 * b + (c - z) * t + (2 * z - 5 * b + 4 * c - d) * t * t + (3 * b - z - 3 * c + d) * t ** 3)) for z, b, c, d in zip(p0, p1, p2, p3)))
    return out + [pts[-1]]
HEAD = [(.185 * math.cos(q), .83 + .185 * math.sin(q)) for q in [(-62 + i * 152 / 20) * math.pi / 180 for i in range(21)]]
PAWN = [(0, 0), (.32, 0)] + smooth_prof([(.32, 0), (.34, .03), (.34, .09), (.315, .125), (.27, .14), (.285, .17), (.27, .21), (.2, .25), (.145, .34), (.115, .46), (.105, .57), (.12, .6), (.21, .615), (.22, .635), (.2, .655), (.12, .665)]) + HEAD[:-1] + [(0, 1.015)]
COIN = {}
def coin_mesh():
    if "m" not in COIN:
        bm = bmesh.new(); N = 120; pr = [(0, .034), (.2, .034), (.215, .04), (.235, .04), (.25, .032), (.25, .008), (.235, 0), (0, 0)]; rings = []
        for r, z in pr:
            rings.append([bm.verts.new((0, 0, z))] if r == 0 else [bm.verts.new(((r - (.004 if i % 2 and r > .24 else 0)) * math.cos(i * 2 * math.pi / N), (r - (.004 if i % 2 and r > .24 else 0)) * math.sin(i * 2 * math.pi / N), z)) for i in range(N)])
        for u, v in zip(rings, rings[1:]):
            for i in range(N):
                j = (i + 1) % N
                if len(u) == 1: bm.faces.new((u[0], v[i], v[j]))
                elif len(v) == 1: bm.faces.new((v[0], u[j], u[i]))
                else: bm.faces.new((u[i], v[i], v[j], u[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("coin"); bm.to_mesh(me); bm.free(); me.materials.append(mat("gold")); COIN["m"] = me
    return COIN["m"]

# ---- props: every one reads its own options from project.json ------------------------------------------
def P_pawn(p):
    """x y scale color; fall {at, dir}; rise [[t, dur, z]]; gold (time it turns to gold); hop [times]"""
    o = lathe(PAWN, p.get("color", "marble"), name="pawn"); s = p.get("scale", 1); x, y = p.get("x", 0), p.get("y", 0); f = p.get("fall")
    g = lathe(PAWN, "gold", name="pawngold") if "gold" in p else None
    if g:
        for q in (o, g): q.data.materials.clear()
        m, n, b = nodes("turn"); w = mat("marble"); I = b.inputs
        c = n.nodes.new("ShaderNodeTexCoord"); sp = n.nodes.new("ShaderNodeSeparateXYZ"); gt = n.nodes.new("ShaderNodeMath"); gt.operation = "LESS_THAN"
        n.links.new(c.outputs["Object"], sp.inputs[0]); n.links.new(sp.outputs[2], gt.inputs[0])
        mx = n.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.86, .85, .82, 1); mx.inputs[7].default_value = (1, .66, .2, 1)
        n.links.new(gt.outputs[0], mx.inputs[0]); n.links.new(mx.outputs[2], I["Base Color"]); n.links.new(gt.outputs[0], I["Metallic"]); I["Roughness"].default_value = .22
        o.data.materials.append(m); bpy.data.objects.remove(g); UP.append(lambda t: setattr(gt.inputs[1], "default_value", -.1 + 1.2 * io((t - p["gold"]) / .6)))
    def up(t):
        z = p.get("z", 0) + (track([[0, 0, 0]] + p["rise"], t) if "rise" in p else 0)
        for h in p.get("hop", []):
            k = (t - h) / .34
            if 0 < k < 1: z += .3 * 4 * k * (1 - k)
        M = Matrix.Translation((x, y, z)) @ Matrix.Scale(s, 4)
        if f and t > f["at"]:
            k = (t - f["at"]) / .5; ang = 100 * (k * k if k < 1 else 1 - .05 * abs(math.sin(min(k - 1, 1) * 2 * math.pi)) * max(0, 2 - k)); d = math.radians(f.get("dir", 0)); v = Vector((math.cos(d), math.sin(d), 0))
            pv = v * .34; M = M @ Matrix.Translation(pv) @ Matrix.Rotation(math.radians(ang), 4, Vector((0, 0, 1)).cross(v)) @ Matrix.Translation(-pv)
        o.matrix_world = M
    UP.append(up)

def P_coins(p):
    """x y n scale; grow [start, end] = coins arrive one by one; seed"""
    r = random.Random(p.get("seed", 1)); s = p.get("scale", 1); n = p["n"]; g = p.get("grow")
    for i in range(n):
        o = obj("coin", data=coin_mesh()); jx, jy, ro = r.uniform(-.012, .012), r.uniform(-.012, .012), r.uniform(0, 6)
        z = p.get("z", 0) + i * .04 * s; T = g[0] + (g[1] - g[0]) * i / max(1, n - 1) if g else -9
        def up(t, o=o, z=z, T=T, jx=jx, jy=jy, ro=ro):
            k = (t - T) / .22; o.hide_render = k <= 0; h = 0 if k >= 1 else (1 - k * k) * 1.4
            o.matrix_world = Matrix.Translation((p["x"] + jx * s, p.get("y", 0) + jy * s, z + h)) @ Matrix.Rotation(ro, 4, "Z") @ Matrix.Scale(s, 4)
        UP.append(up)

def P_house(p):
    """x y scale turn; small wooden house with lit windows"""
    s = p.get("scale", 1); R = Matrix.Translation((p.get("x", 0), p.get("y", 0), 0)) @ Matrix.Rotation(math.radians(p.get("turn", 0)), 4, "Z") @ Matrix.Scale(s, 4)
    parts = [box(0, 0, .3, .9, .7, .6, p.get("color", "oak"), .015), box(-.18, -.352, .2, .2, .02, .4, "leather", .005), box(.22, -.352, .34, .22, .02, .2, "window", .005), box(.27, .1, .95, .12, .12, .3, p.get("color", "oak"), .01)]
    bm = bmesh.new(); v = [bm.verts.new(q) for q in [(-.45, -.34, .6), (.45, -.34, .6), (0, -.34, .96), (-.45, .34, .6), (.45, .34, .6), (0, .34, .96)]]
    for q in [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1)]: bm.faces.new([v[i] for i in q])
    parts.append(obj("gable", bm, p.get("color", "oak"), False))
    for sg in (-1, 1):
        q = box(0, 0, 0, .7, .86, .05, "roof", .01); q.matrix_world = Matrix.Translation((sg * .25, 0, .8)) @ Matrix.Rotation(sg * .675, 4, "Y"); parts.append(q)
    bpy.context.view_layer.update()
    for q in parts: q.matrix_world = R @ q.matrix_world

def P_text(p):
    """text x y z size color; at (reveal starts) dur; ghost (0-1, faint before that); solid: real 3D letters; glow: strength. fall {at}: letters collapse"""
    font = bpy.data.fonts.load(FONTS + "/anton.ttf", check_existing=True)
    def curve(s, solid):
        c = bpy.data.curves.new("text", "FONT"); c.body = s; c.font = font; c.size = p.get("size", 1); c.align_x = "CENTER"; c.extrude = p.get("depth", .12) if solid else .001
        if solid: c.bevel_depth = .008; c.bevel_resolution = 2
        return c
    if p.get("solid"):
        o = obj("text", data=curve(p["text"], True)); o.data.materials.append(mat(p.get("color", "marble"))); o.matrix_world = Matrix.Translation((p.get("x", 0), p.get("y", 0), p.get("z", 0))) @ Matrix.Rotation(math.radians(p.get("turn", 0)), 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
        return
    o = obj("text", data=curve(p["text"], False)); m, n, b = nodes("glow"); c = {"red": (.9, .012, .01), "gold": (1, .5, .06), "white": (1, .98, .94)}[p.get("color", "red")]
    n.nodes.remove(b); em = n.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*c, 1); gl = n.nodes.new("ShaderNodeMath"); gl.operation = "MULTIPLY"  # letters stay opaque and only their light changes: no grain
    tc = n.nodes.new("ShaderNodeTexCoord"); sp = n.nodes.new("ShaderNodeSeparateXYZ"); mr = n.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0
    k = n.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; gh = n.nodes.new("ShaderNodeMath"); gh.operation = "MAXIMUM"; gh.inputs[1].default_value = 0
    for u, v in [(tc.outputs["Object"], sp.inputs[0]), (sp.outputs[0], mr.inputs[0]), (mr.outputs[0], k.inputs[0]), (k.outputs[0], gh.inputs[0]), (gh.outputs[0], gl.inputs[0]), (gl.outputs[0], em.inputs[1]), (em.outputs[0], n.nodes["Material Output"].inputs[0])]: n.links.new(u, v)
    o.data.materials.append(m); o.matrix_world = Matrix.Translation((p.get("x", 0), p.get("y", 0), p.get("z", 0))) @ Matrix.Rotation(math.pi / 2, 4, "X")
    bpy.context.view_layer.update(); w = o.dimensions[0] / 2 + .05
    def up(t):
        q = (t - p["at"]) / p.get("dur", .3); e = -w + (2 * w + .8) * cl(q); mr.inputs[1].default_value = e - .8; mr.inputs[2].default_value = e
        v = 1 - io((t - p["to"]) / .15) if "to" in p else 1; k.inputs[1].default_value = v; gh.inputs[1].default_value = p.get("ghost", 0) * v * io((t - p.get("from", -1)) / .2); gl.inputs[1].default_value = p.get("glow", 1) * (1 + 1.2 * math.exp(-max(0, t - p["at"]) * 5)); o.hide_render = (q <= 0 and gh.inputs[1].default_value <= 0) or ("to" in p and t > p["to"] + .15)
    UP.append(up)

SCREEN = []
def P_laptop(p):
    """x y turn open; the screen is filled later with the speaker, sharp and in sync"""
    W, D, H = 3.1, 2.1, 1.0; asp = p.get("aspect", 1080 / 606); w = W - .16; h = w / asp; TH = h + .2
    R = Matrix.Translation((p.get("x", 0), p.get("y", 0), 0)) @ Matrix.Rotation(math.radians(p.get("turn", 0)), 4, "Z"); A = Matrix.Translation((0, D / 2 - .02, .1)) @ Matrix.Rotation(math.radians(-p.get("open", 14)), 4, "X") * 1
    base = [box(0, 0, .055, W, D, .09, "alu", .035), box(0, -.62, .102, 1.05, .72, .004, "alu", .01), box(0, .38, .1, W - .3, .98, .006, "off", .01)]
    for r in range(5):
        N = 13; kw = (W - .36) / N
        for c in range(N):
            if r == 0 and 3 < c < 9: continue
            base.append(box(-(W - .36) / 2 + kw * (c + .5), .02 + r * .185, .112, kw * .86, .155, .022, "key", .008))
    base.append(box(0, .02, .112, kw * 4.9, .155, .022, "key", .008))
    lid = [box(0, .02, TH / 2, W, .05, TH, "alu", .02), box(0, -.008, TH / 2, W - .05, .012, TH - .05, "off", .004)]
    bpy.context.view_layer.update()
    for q in base: q.matrix_world = R @ q.matrix_world
    for q in lid: q.matrix_world = R @ A @ q.matrix_world
    zc = TH / 2 + .02; SCREEN[:] = [R @ A @ Vector(v) for v in [(-w / 2, -.016, zc + h / 2), (w / 2, -.016, zc + h / 2), (w / 2, -.016, zc - h / 2), (-w / 2, -.016, zc - h / 2)]]
    L = bpy.data.lights.new("scr", "AREA"); L.energy = p.get("spill", 14); L.size = w; L.color = (1, .82, .74); l = bpy.data.objects.new("scr", L); bpy.context.collection.objects.link(l); l.matrix_world = R @ A @ Matrix.Translation((0, -.1, zc)) @ Matrix.Rotation(math.pi / 2, 4, "X"); l.visible_camera = False

def P_paper(p):
    """x y turn w; title, rows [[left, right]], big, foot = what is printed. stamp {at, text, x, y, turn}"""
    TW, TH = 1240, 1754; im = Image.new("RGB", (TW, TH), (240, 232, 214)); d = ImageDraw.Draw(im); A = lambda z: ImageFont.truetype(FONTS + "/anton.ttf", z); S = lambda z: ImageFont.truetype(FONTS + "/schibsted.ttf", z); ink = (26, 24, 24)
    fit = lambda s, z, w: next(q for q in range(z, 10, -2) if d.textlength(s, font=A(q)) <= w)
    d.text((90, 90), p["title"], font=A(fit(p["title"], 110, TW - 180)), fill=ink); d.line((90, 250, TW - 90, 250), fill=ink, width=5); y = 300
    for l, r in p.get("rows", []): d.text((90, y), l, font=S(44), fill=(120, 112, 100)); d.text((520, y), r, font=S(44), fill=ink); y += 74
    d.line((90, y + 26, TW - 90, y + 26), fill=(170, 160, 145), width=3); d.text((90, y + 60), p.get("label", ""), font=S(48), fill=(120, 112, 100)); d.text((84, y + 120), p["big"], font=A(fit(p["big"], 230, TW - 170)), fill=ink); y += 480
    d.line((90, y, TW - 90, y), fill=(170, 160, 145), width=3); d.text((90, y + 40), p.get("foot", ""), font=S(40), fill=(120, 112, 100))
    def sheet(img, w, z, name, alpha=False):
        path = f"{PD}/tex-{name}.png"; img.save(path); m, n, b = nodes(name); t = n.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=False); n.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .8
        if alpha: n.links.new(t.outputs[1], b.inputs["Alpha"])
        h = w * img.height / img.width; bm = bmesh.new(); uv = bm.loops.layers.uv.new(); N = 24; v = [[bm.verts.new(((i / N - .5) * w, (j / N - .5) * h, z + (0 if alpha else .05 * (max(0, i / N - .8) / .2) ** 2 * (max(0, j / N - .7) / .3) ** 2))) for i in range(N + 1)] for j in range(N + 1)]
        for j in range(N):
            for i in range(N):
                f = bm.faces.new((v[j][i], v[j][i + 1], v[j + 1][i + 1], v[j + 1][i]))
                for l, (g, k) in zip(f.loops, [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]): l[uv].uv = (g / N, k / N)
        return obj(name, bm, m)
    R = Matrix.Translation((p.get("x", 0), p.get("y", 0), 0)) @ Matrix.Rotation(math.radians(p.get("turn", 0)), 4, "Z"); w = p.get("w", 3); sheet(im, w, .006, "paper").matrix_world = R
    q = p.get("stamp")
    if q:
        f = A(230); tw = int(d.textlength(q["text"], font=f)); s = Image.new("RGBA", (tw + 130, 380), (0, 0, 0, 0)); e = ImageDraw.Draw(s); red = (200, 18, 14, 235); e.rounded_rectangle((12, 12, tw + 118, 368), 34, outline=red, width=16); e.text((65, 28), q["text"], font=f, fill=red)
        r = random.Random(4); px = s.load()
        for _ in range(2600):
            u, v, z = r.randrange(s.width), r.randrange(s.height), r.choice([1, 1, 2, 3])
            for i in range(z):
                for j in range(z):
                    if u + i < s.width and v + j < s.height: c = px[u + i, v + j]; px[u + i, v + j] = (*c[:3], int(c[3] * .35))
        sw = q.get("w", 1.5); M = R @ Matrix.Translation((q["x"], q["y"], 0)) @ Matrix.Rotation(math.radians(q.get("turn", 10)), 4, "Z"); k = sheet(s, sw, .012, "ink", True); k.matrix_world = M; sh = sw * s.height / s.width
        parts = [box(0, 0, .12, sw * 1.04, sh * 1.1, .2, "black", .03), lathe(smooth_prof([(.0, .2), (.2, .2), (.16, .3), (.09, .5), (.1, .7), (.22, .85), (.24, 1.0), (.15, 1.16), (0, 1.2)]), "stampred")]; bpy.context.view_layer.update(); L = [o.matrix_world.copy() for o in parts]
        def up(t):
            u = t - q["at"]; k.hide_render = u < 0; z = 3.4 * (1 - cl((u + .22) / .22) ** 2) if u < 0 else 1.6 * io((u - .14) / .2); y = 0 if u < .14 else 5 * io((u - .14) / .3)
            for o, l in zip(parts, L): o.matrix_world = M @ Matrix.Translation((y, 0, z)) @ l; o.hide_render = u < -.24 or u > .44
        UP.append(up)

def P_books(p):
    r = random.Random(p.get("seed", 3)); x = p["x"]
    for i in range(p.get("n", 6)):
        w = r.uniform(.2, .3); h = r.uniform(1.5, 1.9); box(x + w / 2, p["y"], h / 2, w * .95, 1.2, h, "leather", .02)
        for z in (.18, .82): box(x + w / 2, p["y"], h * z, w * .97, 1.21, .02, "gold", 0)
        x += w
def P_box(p): box(p["x"], p["y"], p["z"], *p["size"], p.get("color", "oak"), p.get("bevel", .02))
PROPS = {k[2:]: v for k, v in globals().items() if k.startswith("P_")}

# ---- sets and light --------------------------------------------------------------------------------------------
def light(kind, loc, look, energy, size=1, color=(1, 1, 1), keys=None, spot=None, blend=.6):
    """keys [[time, duration, energy]]"""
    L = bpy.data.lights.new("l", kind); L.color = color; L.energy = energy; o = bpy.data.objects.new("l", L); bpy.context.collection.objects.link(o)
    if kind == "AREA": L.size = size
    elif kind == "SUN": L.angle = size
    else: L.shadow_soft_size = size
    if kind == "SPOT": L.spot_size = math.radians(spot or 40); L.spot_blend = blend
    o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
    if keys: UP.append(lambda t: setattr(L, "energy", track([[0, 0, energy]] + keys, t)))
    return o

def window(look, d, energy, color, soft, cols=2, rows=3, pane=(1.5, 1.7), bar=.22, slide=0, t0=0):
    """sunlight through a window: soft frame shadows drift slowly"""
    d = Vector(d).normalized(); light("SUN", Vector(look) - d * 20, look, energy, soft, color); q = d.to_track_quat("Z", "Y").to_matrix().to_4x4(); W, H = cols * (pane[0] + bar) + bar, rows * (pane[1] + bar) + bar; bars = [(0, H / 2 + 10, 40, 20), (0, -H / 2 - 10, 40, 20), (W / 2 + 10, 0, 20, 40), (-W / 2 - 10, 0, 20, 40)]
    bars += [(-W / 2 + bar / 2 + i * (pane[0] + bar), 0, bar, H) for i in range(cols + 1)] + [(0, -H / 2 + bar / 2 + i * (pane[1] + bar), W, bar) for i in range(rows + 1)]; os_ = []
    for x, y, w, h in bars: o = box(0, 0, 0, w, h, .05, "black", 0); o.visible_camera = o.visible_glossy = o.visible_diffuse = False; os_.append((o, x, y))
    def up(t):
        for o, x, y in os_: o.matrix_world = Matrix.Translation(Vector(look) - d * 9) @ q @ Matrix.Rotation(.12, 4, "Z") @ Matrix.Translation((x + slide * (t - t0), y, 0))
    UP.append(up)

def world(c, k):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = k

def build(s):
    bpy.ops.wm.read_factory_settings(use_empty=True); UP.clear(); MATS.clear(); COIN.clear(); SCREEN.clear(); kind = s["set"]; alarm = s.get("alarm"); lk = s.get("lights", {})
    plane = lambda m, z=0: box(0, 8, z - .05, 80, 60, .1, m, 0)
    if kind == "stage":      # black room, glossy floor, hard rim light. alarm = time the light turns red
        world((0, 0, 0), 0); plane("darkfloor"); off = [[alarm, .25, 0]] if alarm else None; k = lk.get("key", 1)
        light("SPOT", (-2.5, -5, 7), (0, 0, .4), 900 * k, .5, spot=lk.get("spot", 26), keys=[[alarm, .3, 420 * k]] if alarm else lk.get("keys"))
        light("AREA", (-6, 5, 4), (0, 1, 1), 420, 3, keys=[[alarm, .25, 60]] if alarm else None); light("AREA", (6, 5, 4), (0, 1, 1), 420, 3, keys=[[alarm, .25, 60]] if alarm else None)
        if alarm:
            for x in (-6, 6): light("AREA", (x, 4, 3.5), (0, 1, 1), 0, 3, (1, .02, .01), [[alarm, .25, 1500]])
            light("AREA", (0, 9, 6), (0, 0, 0), 0, 5, (1, .02, .01), [[alarm, .25, 900]])
        if "reveal" in lk: light("AREA", (0, -4, 7), (0, 3, .5), 0, 5, keys=[[lk["reveal"], .25, 700]])
    elif kind == "gallery":  # white room, window light
        world((.84, .9, 1), .5); bm = bmesh.new(); y0 = s.get("wall", 4); pr = [(-14, 0), (y0 - 1.2, 0)] + [(y0 - 1.2 + 1.2 * math.sin(q * math.pi / 20), 1.2 - 1.2 * math.cos(q * math.pi / 20)) for q in range(1, 11)] + [(y0, 16)]
        v = [[bm.verts.new((x, y, z)) for y, z in pr] for x in (-30, 30)]
        for i in range(len(pr) - 1): bm.faces.new((v[0][i], v[1][i], v[1][i + 1], v[0][i + 1]))
        obj("cyc", bm, "plaster"); window(lk.get("look", [-.4, .8, 1.3]), lk.get("dir", [.62, .75, -.55]), lk.get("sun", 4), (1, .97, .92), .035, slide=.05, t0=s["at"], cols=lk.get("cols", 3), rows=lk.get("rows", 3))
    elif kind in ("desk", "table"):  # warm wooden table; desk = dim study, table = sunlit close-up
        plane("desk" if kind == "desk" else "oak")
        if kind == "desk":
            world((1, .7, .45), .16); box(0, 7, 4, 40, .2, 10, "oak", 0); box(0, 6.6, 4.9, 40, .9, .14, "desk", .02); P_books(dict(x=-3.1, y=3.4, n=7)); light("AREA", (4, 1, 5), (0, 0, 0), 520, 1.2, (1, .74, .46)); light("AREA", (-5, -3, 5), (0, 0, .5), 330, 3, (1, .84, .68)); light("AREA", (-3, 4, 6), (-1, 7, 3), 260, 2, (1, .66, .38))
            m, n, b = nodes("lamp"); b.inputs["Emission Color"].default_value = (1, .66, .32, 1); b.inputs["Emission Strength"].default_value = 5; lathe([(.35, 0), (.75, .9)], m).location = (2.45, 4.6, 2.7); box(2.45, 4.6, 1.4, .06, .06, 2.7, "gold", .01); box(2.45, 4.6, .04, .8, .8, .08, "gold", .02); light("POINT", (2.45, 4.2, 2.7), (0, 0, 0), 160, .3, (1, .66, .35))
        else: world((1, .86, .7), .35); window(lk.get("look", [0, .5, 0]), lk.get("dir", [.5, .35, -.8]), lk.get("sun", 4), (1, .86, .66), .03, slide=.04, t0=s["at"], bar=.3)
    else: raise SystemExit("unknown set: " + kind)
    for p in s.get("props", []):
        if p["type"] not in PROPS: raise SystemExit("unknown prop: " + p["type"])
        PROPS[p["type"]](p)
    c = s["cam"]; cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co); sc = bpy.context.scene; sc.camera = co
    cam.sensor_fit = "VERTICAL"; cam.angle = math.radians(c.get("fov", 30)); cam.dof.use_dof = True; cam.dof.aperture_fstop = 1; P0 = c["pos"]; L0 = c["look"]
    def up(t):
        k = (t - s["at"]) / (s["to"] - s["at"]); q = k if c.get("ease") == "linear" else k * .55 + .45 * eo(k * 1.6); p = Vector(lerp(P0, c.get("pos2", P0), q)); l = Vector(lerp(L0, c.get("look2", L0), q))
        for h in c.get("shake", []):
            u = t - h
            if 0 <= u < .5: p.z += .05 * math.sin(u * 60) * math.exp(-u * 9); p.x += .03 * math.sin(u * 47) * math.exp(-u * 9)
        co.location = p; co.rotation_euler = (l - p).to_track_quat("-Z", "Y").to_euler(); f = Vector(lerp(c.get("focus", L0), c.get("focus2", c.get("focus", L0)), io((t - c.get("rack", s["at"])) / .5) if "focus2" in c else 0)); cam.dof.focus_distance = (f - p).length; cam.dof.aperture_fstop = cam.lens / 1000 / (2 * c.get("blur", .03))
    UP.append(up); r = sc.render; r.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4
    r.use_persistent_data = True; r.resolution_x = a.width; r.resolution_y = round(a.width * 16 / 9 / 2) * 2; r.resolution_percentage = 100; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 96; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = s.get("exposure", 0); return sc, co

still = [float(x) for x in a.stills.split(",")] if a.stills else None; want = a.shots.split(",") if a.shots else None; T0 = time.time(); done = 0; corners = {}
if os.path.exists(PD + "/screen.json"): corners = json.load(open(PD + "/screen.json"))
devnull = os.open(os.devnull, os.O_WRONLY); real = os.dup(1)
for s in PJ["shots"]:
    f0, f1 = rnd(s["at"] * FPS), rnd(s["to"] * FPS); st = s.get("step", 2); fr = [f for f in range(f0, f1) if (f - f0) % st == 0 or f == f1 - 1]
    if still: fr = [rnd(x * FPS) for x in still if f0 <= rnd(x * FPS) < f1]
    if want and s["id"] not in want or not fr: continue
    sc, co = build(s)
    if SCREEN:
        for f in range(f0, f1):
            for u in UP[-1:]: u(f / FPS)
            bpy.context.view_layer.update(); corners[str(f)] = [[round(v[0], 5), round(1 - v[1], 5)] for v in (world_to_camera_view(sc, co, q) for q in SCREEN)]
        json.dump(corners, open(PD + "/screen.json", "w"))
    for f in fr:
        path = f"{OUT}/{f:05d}.jpg"
        if os.path.exists(path) and not still: continue
        for u in UP: u(f / FPS)
        sc.render.filepath = path; t0 = time.time(); os.dup2(devnull, 1); bpy.ops.render.render(write_still=True); os.dup2(real, 1); done += 1
        if a.time: print(f, round(time.time() - t0, 2), flush=True)
    print(s["id"], len(fr), "frames", round(time.time() - T0), "s total,", round((time.time() - T0) / max(1, done), 2), "s each", flush=True)
