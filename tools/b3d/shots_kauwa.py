"""कौए ने सबकी थाली खाई… सिर्फ़ मेरी छोड़ दी — 20 shots, ~33 s.
SHOTMOD=shots_kauwa R3D_FPS=15 R3D_SC=.8 python3 render3d.py <frames> [k1 ...]"""
import os, math, numpy as np
from mathutils import Vector, Matrix, Euler
import shots_haveli as HV                     # reuses its stone/plaster materials and mesh helpers
import shots_w6 as SW
from shots_w6 import M, ball, skinm, mats6, box, mat, srgb, light, meshobj, empty, capsule, headpt, HUM, PALE
from shots_ar import hand_cam
import shots as _sh
import bpy
SW.REEL = "kw"
nodes_mat, lathe, torus = HV.nodes_mat, HV.lathe, HV.torus
def SS(a, b, x): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3 - 2 * x)
def mix(a, b, j): return a + (b - a) * j

# ------------------------------------------------------------------ the crow: a large Indian jungle crow, not cute
def crowmats():
    if "crowf" in M: return
    m = bpy.data.materials.new("crowf"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.0008, .0008, .0011, 1); b.inputs["Roughness"].default_value = .3
    b.inputs["Coat Weight"].default_value = .0; b.inputs["Coat Roughness"].default_value = .3; b.inputs["Coat Tint"].default_value = (.8, .84, 1., 1)
    b.inputs["Sheen Weight"].default_value = .12; b.inputs["Sheen Tint"].default_value = (.6, .65, 1., 1); b.inputs["Specular IOR Level"].default_value = .5
    tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 38; K.new(tc.outputs["Object"], vo.inputs["Vector"])
    w = N.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 30; w.inputs["Distortion"].default_value = 8; w.inputs["Detail"].default_value = 6; K.new(tc.outputs["Object"], w.inputs["Vector"])
    mm = N.new("ShaderNodeMath"); mm.operation = "ADD"; K.new(vo.outputs["Distance"], mm.inputs[0]); K.new(w.outputs["Fac"], mm.inputs[1])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .38; bp.inputs["Distance"].default_value = .015; K.new(mm.outputs[0], bp.inputs["Height"]); K.new(bp.outputs["Normal"], b.inputs["Normal"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = .22, .4; K.new(vo.outputs["Distance"], rr.inputs["Value"]); K.new(rr.outputs["Result"], b.inputs["Roughness"])
    M["crowf"] = m
    M["beak"] = mat("beak", (.02, .02, .022), rough=.28, coat=.4)
    M["crowleg"] = mat("crowleg", (.03, .03, .032), rough=.6, bump=(40, .4, "noise"))
    M["croweye"] = mat("croweye", (.004, .004, .004), rough=.04, coat=1., spec=1.)

def wing_mesh(span=1.75, chord=.62):
    """flat wing with seven primary 'fingers' at the tip; root at origin, span along +x"""
    pts = []; n = 26
    for i in range(n):
        s = i / (n - 1); x = span * s; c = chord * (1 - .35 * s)
        lead = .05 * math.sin(math.pi * s); pts.append((x, -c * .35 + lead, x * .04))
    trail = []
    for i in range(n):
        s = 1 - i / (n - 1); x = span * s; c = chord * (1 - .35 * s)
        fing = .14 * max(0, s - .62) / .38 * (.5 + .5 * math.cos(s * 7 * math.pi * 2.2)) if s > .62 else 0
        trail.append((x, c * .65 + fing, x * .04))
    ring = pts + trail; v = [(0.5 * span, .1, 0.)] + ring; v = np.array(v) * np.array([1, 1, 1]); f = []
    for i in range(1, len(v)): f.append((0, i, i % (len(v) - 1) + 1))
    v2 = v.copy(); v2[:, 2] -= .025; off = len(v); f2 = [(a + off, c + off, b + off) for a, b, c in f]
    return np.vstack([v, v2]), np.array(f + f2, np.int32)

LAST = {}
from skimage.measure import marching_cubes
def sdf_mesh(parts, lo, hi, h=.018, k=.12):
    """smooth union of ellipsoids -> mesh. parts: (centre, radii, pitch)"""
    xs = [np.arange(lo[i], hi[i] + h, h) for i in range(3)]; X, Y, Z = np.meshgrid(*xs, indexing="ij"); P = np.stack([X, Y, Z], -1)
    d = None
    for c, r, th in parts:
        q = P - np.array(c); cy, sy = math.cos(-th), math.sin(-th); qy = q[..., 1] * cy - q[..., 2] * sy; qz = q[..., 1] * sy + q[..., 2] * cy; q = np.stack([q[..., 0], qy, qz], -1)
        e = (np.linalg.norm(q / np.array(r), axis=-1) - 1) * min(r)
        if d is None: d = e
        else: hh = np.clip(.5 + .5 * (e - d) / k, 0, 1); d = e * (1 - hh) + d * hh - k * hh * (1 - hh)
    v, f, _, _ = marching_cubes(d, 0., spacing=(h, h, h)); v += np.array(lo); return v, f[:, ::-1].astype(np.int32)
_CROWGEO = {}
def crowgeo():
    if not _CROWGEO:
        _CROWGEO["body"] = sdf_mesh([((0, -.3, .9), (.3, .34, .38), 0), ((0, .05, .78), (.29, .45, .3), .35), ((0, .5, .62), (.22, .42, .2), .5), ((.2, .22, .9), (.13, .62, .22), .42), ((-.2, .22, .9), (.13, .62, .22), .42),
                                     ((0, -.46, 1.15), (.2, .2, .25), 0), ((0, -.05, .55), (.25, .3, .22), 0), ((0, -.5, 1.02), (.17, .18, .2), 0)], (-.5, -.85, .25), (.5, 1.15, 1.5))
        _CROWGEO["head"] = sdf_mesh([((0, -.12, .17), (.21, .27, .21), 0), ((0, -.22, .26), (.15, .16, .1), 0), ((0, 0, -.05), (.17, .17, .22), 0)], (-.3, -.45, -.32), (.3, .22, .45), .012, .08)
    return _CROWGEO
def crow(R, at=(0, 0, 0), face=0., key="crow"):
    """a jungle crow built from blended metaballs: lean tilted body, domed head, deep arched beak, long tail. root at the feet, faces -y."""
    crowmats(); F, B = M["crowf"], M["beak"]
    root = empty(at); root.rotation_euler = (0, 0, face); body = empty((0, 0, 0), root)
    G = crowgeo(); meshobj(*G["body"], F, None, body)
    for sx in (-1, 1): p = ball(1., F, (sx * .12, .95, .5), (.05, .45, .03), body); p.rotation_euler = (.5, 0, -sx * .1)      # primary tips over the tail
    v, f = HV.sheet(.34, .95, 10, 8, .12); t = meshobj(v, f, F, None, body); t.location = (0, .92, .6); t.rotation_euler = (-1.15, 0, math.pi)
    neck = empty((0, -.5, 1.3), body); hd = empty((0, 0, 0), neck)
    meshobj(*G["head"], F, None, hd)
    bv, bf = lathe([(0, 0), (.085, 0), (.08, .12), (.062, .28), (.035, .44), (.012, .54), (0, .57)], 20)
    bv = bv[:, [0, 2, 1]]; bv[:, 1] *= -1; bv[:, 2] *= 1.3; bv[:, 2] -= .25 * (bv[:, 1] / .57) ** 2
    bk = meshobj(bv, bf, B, None, hd); bk.location = (0, -.36, .13)
    lids = []
    for sx in (-1, 1):
        ball(.042, M["croweye"], (sx * .175, -.29, .23), parent=hd)
        l = ball(1., F, (sx * .18, -.29, .23), (.05, .05, .05), hd); l.scale = (1, 1, .02); lids.append(l)
    wings = []
    for sx in (-1, 1):                                                                           # open wings: real feather blades, hidden while folded
        p = empty((sx * .26, -.3, 1.12), body); wings.append(p)
        ball(1., F, (sx * .55, .1, 0), (.58, .3, .06), p)
        for i in range(8):                                                                       # secondaries
            x = .18 + i * .1; L = .5 - .01 * i; o = ball(1., F, (sx * x, .12 + L / 2, -.01), (.055, L / 2, .012), p); o.rotation_euler = (0, 0, sx * .03 * i)
        for i in range(9):                                                                       # primaries fanning out
            th = .08 + i * .09; L = .62 + .03 * i; bx = .95 + i * .11; o = ball(1., F, (sx * (bx + math.sin(th) * L / 2), .05 + math.cos(th) * L / 2, -.02), (.06, L / 2, .012), p); o.rotation_euler = (0, 0, sx * th)
    for sx in (-1, 1):
        lg = meshobj(*capsule(.34, .045, .04, 8, 4), M["crowleg"], None, body); lg.location = (sx * .12, -.1, .36); lg.rotation_euler = (-math.pi / 2, 0, 0)
        for a in (-.45, 0, .45, math.pi):
            tv, tf = capsule(.24, .025, .015, 6, 3); to = meshobj(tv, tf, M["crowleg"], None, body); to.location = (sx * .12, -.1, .025); to.rotation_euler = (0, 0, math.pi + a)
    c = dict(root=root, body=body, neck=neck, head=hd, lids=lids, wings=wings, x0=Vector(at), face=face); R[key] = c; LAST.clear(); LAST.update(c)
    fold(c, 0.); return c
def crowhead():
    bpy.context.view_layer.update(); return tuple(LAST["head"].matrix_world @ Vector((0, -.15, .18)))
def croweye(side=1):
    bpy.context.view_layer.update(); return tuple(LAST["head"].matrix_world @ Vector((side * .175, -.29, .23)))

def fold(c, s):
    """s = 0 folded along the body, 1 fully spread"""
    for sx, p in zip((-1, 1), c["wings"]):
        for ch in p.children: ch.hide_render = s <= .08
        a = Euler((mix(0, .1, s), -sx * mix(.2, .85, s), sx * mix(1.2, .1, s)))
        p.rotation_euler = a
def blink(c, k):
    for l in c["lids"]: l.scale = (1, 1, max(.02, k))
def look(c, yaw=0., pitch=0., roll=0.): c["neck"].rotation_euler = (pitch, roll, yaw)

# ------------------------------------------------------------------ props
def steel(): return M.get("steel2") or M.setdefault("steel2", mat("steel2", (.72, .73, .75), rough=.22, metal=1.))
def thali(at, full=False, eaten=False, r=.78, rg=None):
    rg = rg or np.random.default_rng(int(abs(at[0] * 13 + at[1] * 7)))
    v, f = lathe([(0, 0), (r * .85, 0), (r * .97, .05), (r, .13), (r * .96, .12), (r * .84, .035), (0, .035)], 48); o = meshobj(v, f, steel()); o.location = (at[0], at[1], .01)
    rice, roti, dal = M.setdefault("rice", mat("rice", srgb("#e2dccb"), rough=.7, bump=(140, 1., "noise"))), M.setdefault("roti", mat("roti", srgb("#c99a5a"), rough=.75, noise=.6, bump=(30, .5, "noise"))), M.setdefault("dal", mat("dal", srgb("#d9a020"), rough=.3, coat=.4))
    kat = lathe([(0, 0), (.2, 0), (.24, .16), (.22, .17), (.18, .03), (0, .03)], 24)
    k = meshobj(*kat, steel()); k.location = (at[0] + .33, at[1] - .2, .04)
    if full:
        for dx, dy, sc in ((-.28, .02, (.24, .22, .11)), (-.14, -.12, (.18, .16, .09)), (-.34, -.14, (.14, .13, .07))): ball(1., rice, (at[0] + dx, at[1] + dy, .07), sc)   # heap of rice, not an egg
        ro = ball(1., roti, (at[0] + .12, at[1] + .3, .06), (.36, .36, .025)); ro.rotation_euler = (.12, 0, 0)
        ball(1., dal, (at[0] + .33, at[1] - .2, .15), (.19, .19, .02))
    elif eaten:
        for _ in range(14): ball(.025, rice, (at[0] + rg.uniform(-.5, .5), at[1] + rg.uniform(-.5, .5), .05))
        s = ball(1., dal, (at[0] + rg.uniform(-.2, .2), at[1] + rg.uniform(-.2, .2), .045), (.22, .09, .006)); s.rotation_euler = (0, 0, rg.uniform(0, 3))
        pass
    return o

def diya(R, at, power=420):
    v, f = lathe([(0, 0), (.36, .05), (.42, .17), (.26, .22), (0, .19)], 24); v[:, 0] *= 1.2; meshobj(v, f, M.setdefault("clay", mat("clay", srgb("#7a3a1c"), rough=.7))).location = at
    fl = ball(1., M.setdefault("kwflame", mat("kwflame", (0, 0, 0), emit=(1., .58, .18), estr=40.)), (at[0] + .25, at[1], at[2] + .36), (.06, .06, .17)); R["flame"] = fl
    R["diya"] = light("POINT", (at[0] + .25, at[1], at[2] + .6), power, (1., .52, .18), .05); R["diyaE"] = power

def flicker(R, u, base=None):
    if "diya" in R:
        k = 1 + .1 * math.sin(u * 23) + .07 * math.sin(u * 37 + 1) + .05 * math.sin(u * 61); R["diya"].data.energy = (base or R["diyaE"]) * k; R["flame"].scale = (1, 1, .9 + .15 * k)

# ------------------------------------------------------------------ sets
def rooftop(R, morning=False):
    SW.sky(R, (.35, .42, .55) if morning else (.0025, .0035, .009))
    con = nodes_mat("concrete", srgb("#3c3a36") if not morning else srgb("#6a665e"), srgb("#5a5650") if not morning else srgb("#8e887c"), 1.6, rough=(.7, .95), bump=.6, stain=1.2)
    wall = nodes_mat("parapet", srgb("#5a564c"), srgb("#807868"), 2., rough=(.8, 1.), bump=.7, stain=1.4)
    box((-14, -14, -.3), (14, 18, 0), con)
    box((-14, 16, 0), (14, 16.8, 3.6), wall); box((-14, -14, 0), (-13.2, 16.8, 3.6), wall); box((13.2, -14, 0), (14, 16.8, 3.6), wall)
    tank = lathe([(0, 0), (2.0, 0)] + [(2.0 + .12 * (i % 2), .3 + i * .45) for i in range(9)] + [(1.6, 4.6), (.6, 4.9), (0, 4.95)], 48)
    meshobj(*tank, mat("tank", (.015, .015, .017), rough=.5, coat=.2)).location = (-8, 12, 0)
    box((-10.3, 9.8, 0), (-5.7, 14.2, .4), wall)
    rope = mat("rope2", srgb("#8a8a80"), rough=.9)
    for x, y in ((3., 9.5), (10., 13.5)): pl = meshobj(*capsule(7.5, .07, .07, 8, 4), steel(), None); pl.location = (x, y, 0); pl.rotation_euler = (math.pi / 2, 0, 0)
    ln = meshobj(*capsule(8.06, .02, .02, 6, 3), rope); ln.location = (3, 9.5, 7.4); ln.rotation_euler = (0, 0, -1.052)
    for i, (c, s) in enumerate((("#7a2a2a", 1.8), ("#2a3a6a", 1.4))):
        x = 5.0 + 2.6 * i; y = 10.35 + 2.6 * i * 4 / 7; cl = box((x - s / 2, y - .03, 5.2), (x + s / 2, y + .03, 7.4), mat("cloth%d" % i, srgb(c), rough=.9, sheen=.4)); cl.rotation_euler = (0, 0, math.atan2(4, 7))
    # neighbouring roofs in the dark, a few dim windows
    rg = np.random.default_rng(5); dark = mat("nbr", srgb("#1a1a1e") if not morning else srgb("#6a6a70"), rough=.9)
    for k in range(14):
        x = rg.uniform(-40, 40); y = rg.uniform(26, 60); w = rg.uniform(6, 14); h = rg.uniform(-4, 9)
        box((x - w / 2, y, -10), (x + w / 2, y + 8, h), dark)
        if not morning and rg.random() < .6:
            box((x - .8, y - .05, h - 3), (x + .8, y, h - 1.8), mat("nw%d" % k, (0, 0, 0), emit=(1., .7, .35), estr=rg.uniform(.4, 1.2)))
    if morning:
        light("SUN", (0, 0, 20), 3.2, (1., .86, .7), 1., (6, 18, 0)); light("AREA", (0, -10, 16), 900, (.7, .8, 1.), 20., (0, 4, 0))
        box((-60, 80, -10), (60, 81, 60), mat("dawn", (0, 0, 0), emit=(.75, .72, .7), estr=1.))
    else:
        box((-80, 90, -10), (80, 91, 60), mat("amavas", (0, 0, 0), emit=(.012, .018, .04), estr=1.))
        light("AREA", (0, 4, 22), 1600, (.38, .5, .9), 26., (0, 4, 0))                          # cold sky glow, no moon
        light("SPOT", (6, 20, 10), 6500, (.4, .55, 1.), .5, (2, 4.5, 1), spot=.6)              # cold rim from behind
        diya(R, (-.6, 1.3, 0), 300); light("AREA", (.5, -.5, 3.2), 22, (1., .6, .3), 2., (.4, 3.0, 0))
    R["T"] = TT
    for i, p in enumerate(TT): thali(p, full=(i == 0 and not morning), eaten=(i > 0 or morning))
    if morning: diya(R, (-.7, 1.2, 0), 0.); R["flame"].hide_render = True                               # the diya is out
    box((-3.6, 8.6, 0), (-1.6, 10.4, 2.4), mat("trunk", srgb("#3a4a5a"), rough=.35, metal=.6))      # steel trunk he sits on

def corridor(R):
    SW.sky(R, (.001, .001, .002))
    wall = nodes_mat("crwall", srgb("#6e634e"), srgb("#9a8c70"), 2.0, rough=(.8, 1.), bump=.7, stain=1.5)
    fl = nodes_mat("crfloor", srgb("#3a2e26"), srgb("#5a4a3e"), 2.5, rough=(.4, .7), bump=.3)
    box((-4, -14, -.3), (4, 14, 0), fl); box((-4.6, -14, 0), (-4, 14, 12.5), wall); box((4, -14, 0), (4.6, 14, 12.5), wall); box((-4.6, -14, 12.5), (4.6, 14, 13), wall)
    box((-4.6, 14, 0), (4.6, 14.6, 12.5), wall)
    wood = HV.nodes_mat("crdoor", srgb("#2a1a10"), srgb("#4a3020"), 10., rough=(.5, .8), bump=.4)
    box((3.85, 3.5, 0), (4.05, 7.5, 10), wood)                                                  # closed wooden door
    for z in (3, 7): box((3.8, 3.8, z), (3.86, 7.2, z + .15), M.setdefault("iron", mat("iron", (.05, .05, .05), rough=.5, metal=.8)))
    cd = meshobj(*capsule(1.6, .03, .03, 6, 3), M["iron"]); cd.location = (0, .5, 10.95); cd.rotation_euler = (math.pi / 2, 0, 0)
    b = ball(.28, mat("kwbulb", (0, 0, 0), emit=(1., .78, .45), estr=18.), (0, .5, 10.7)); R["bulbm"] = b
    R["bulb"] = light("POINT", (0, .5, 10.1), 2600, (1., .72, .4), .12); R["bulbE"] = 2600

CHECK = None
def bedroom(R, door=0., outside=0.):
    SW.sky(R, (.001, .0015, .003))
    wall = nodes_mat("bdwall", srgb("#5e5646"), srgb("#8a8068"), 1.8, rough=(.8, 1.), bump=.9, stain=1.6)
    fl = nodes_mat("bdfloor", srgb("#3c3630"), srgb("#5c544a"), 3., rough=(.5, .8), bump=.3)
    box((-8.6, -8.6, -.3), (8.6, 8.6, 0), fl)
    box((-8.6, 8, 0), (8.6, 8.6, 12), wall); box((-8.6, -8.6, 0), (-8, 8.6, 12), wall); box((-8.6, -8.6, 12), (8.6, 8.6, 12.5), wall)
    # right wall with the barred window (x = 8), y 0..4, z 4.5..9
    box((8, -8.6, 0), (8.6, 0, 12), wall); box((8, 4, 0), (8.6, 8.6, 12), wall); box((8, 0, 0), (8.6, 4, 4.5), wall); box((8, 0, 9), (8.6, 4, 12), wall)
    box((8, -.3, 4.3), (9.2, 4.3, 4.5), wall)                                                    # outer sill
    for y in np.linspace(.4, 3.6, 5): meshobj(*capsule(4.5, .06, .06, 8, 4), M["iron"]).location = (8.3, y, 6.75)
    box((15, -20, -10), (16, 24, 40), mat("bdnight", (0, 0, 0), emit=(.004, .006, .012), estr=1.))
    R["win"] = light("AREA", (12, 2, 7.5), 5200, (.38, .52, 1.), 4., (0, 2, 3)); R["crowrim"] = light("SPOT", (10.5, 4.5, 8.5), 900, (.45, .58, 1.), .3, (8.4, 2.0, 5.6), spot=.25)
    # front wall with the door (y = -8), opening x 1..5, hinge at x = 5
    box((-8.6, -8.6, 0), (1, -8, 12), wall); box((5, -8.6, 0), (8.6, -8, 12), wall); box((1, -8.6, 10), (5, -8, 12), wall)
    wood = HV.nodes_mat("bddoor", srgb("#2e1e12"), srgb("#50341e"), 10., rough=(.5, .8), bump=.4)
    hinge = empty((5, -8.3, 0)); box((-4, -.12, .18), (0, .12, 10), wood, 0, hinge)
    box((-4, -16, -.3), (10, -8.6, 0), nodes_mat("crfl2", srgb("#5a4a3a"), srgb("#7a6a56"), 2.5, rough=(.5, .8), bump=.3)); R["door"] = hinge; hinge.rotation_euler = (0, 0, -door)   # corridor floor outside the door
    box((-3.7, .12, 5.0), (-3.2, .22, 5.15), M["iron"], 0, hinge)                                 # the latch
    R["outside"] = light("POINT", (3, -12, 8), 1400 * outside, (1., .68, .36), .4)
    # bed against the left wall, head at the back
    bw = HV.nodes_mat("bedw", srgb("#3a2414"), srgb("#5a3a20"), 12., rough=(.5, .8), bump=.3)
    box((-7.9, -3.2, 0), (-3.5, 6.8, 1.7), bw, .05); box((-7.9, 6.6, 0), (-3.5, 7.0, 4.2), bw, .05)
    if True:
        m = bpy.data.materials.new("sheet"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; ch = N.new("ShaderNodeTexChecker"); ch.inputs["Scale"].default_value = 9
        ch.inputs["Color1"].default_value = (*srgb("#232d42"), 1); ch.inputs["Color2"].default_value = (*srgb("#545c6a"), 1); tc = N.new("ShaderNodeTexCoord"); K.new(tc.outputs["Generated"], ch.inputs["Vector"]); K.new(ch.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = .85; b.inputs["Sheen Weight"].default_value = .4; CHECK = m
    CHECK = m
    box((-7.8, -3.0, 1.7), (-3.6, 6.6, 2.5), m, .15)
    R["pillow"] = ball(1., mat("pillow", srgb("#e6e2d8"), rough=.9, sheen=.4), (-5.7, 5.6, 2.75), (1.4, .7, .32))
    # wall clock at 3:00 on the back wall
    cz = (-1, 7.95, 9.5); ck = meshobj(*lathe([(0, 0), (.9, 0), (.95, .12), (0, .12)], 40), mat("clockf", srgb("#e8e4d8"), rough=.5)); ck.location = cz; ck.rotation_euler = (math.pi / 2, 0, 0)
    hm = mat("hands", (.02, .02, .02), rough=.5)
    h1 = box((-.04, -.02, 0), (.04, .02, .5), hm); h1.location = (cz[0] + .25, 7.8, cz[2]); h1.rotation_euler = (0, math.pi / 2, 0); h2 = box((-.03, -.02, 0), (.03, .02, .75), hm); h2.location = (cz[0], 7.79, cz[2] + .375)   # 3:00
    sp = empty((cz[0], 7.77, cz[2])); sh = box((-.012, -.01, 0), (.012, .01, .8), mat("sec", srgb("#b01010"), rough=.5), 0, sp); sh.location = (0, 0, .4); R["sec"] = sp
    # still ceiling fan
    fm = mat("fan", srgb("#b8b4a8"), rough=.4, metal=.4); fr = meshobj(*capsule(1.2, .06, .06, 8, 4), fm); fr.location = (0, 1, 10.8); fr.rotation_euler = (math.pi / 2, 0, 0)
    ball(1., fm, (0, 1, 10.7), (.4, .4, .22))
    for a in range(3): bl = box((0, -.35, -.03), (3.6, .35, .03), fm); bl.location = (0, 1, 10.65); bl.rotation_euler = (0, .05, a * 2.094)
    R["cold"] = light("AREA", (0, 0, 11.5), 520, (.4, .5, .9), 8., (0, 0, 0)); light("AREA", (-2, -6, 9), 260, (.45, .55, .95), 6., (-4, 3, 2)); light("AREA", (1, -2, 9), 220, (.45, .55, .95), 4., (3, -8, 4))

SW.SETS["kw"] = rooftop
TT = [(1.0, 1.6), (.35, 2.9), (-.3, 4.2), (-.95, 5.5)]            # his (full) thali nearest the camera, the three eaten ones behind it

# ------------------------------------------------------------------ people
def boy17(d, dead=False, ghost=False):
    pal = dict(base="#8e8a88", lip="#5a5056", flush="#7a7070", dark="#2a2628") if (dead or ghost) else HUM[2]
    sk = skinm(pal); navy = mat("navytee", srgb("#1c2a4a"), rough=.85, sheen=.3); pj = mat("greypj", srgb("#5a5a60"), rough=.85, sheen=.3)
    d.limbs(navy, sk, pj, sk, scale=.86); d.torso(navy, w=2.15, hm=pj)
    return d.head(pal, "boy", dict(jaw=.9, W=.98, up=.0 if dead else .5, lo=.0 if dead else .32, gaunt=.35, smile=0.), seed=27)
def mummy(d):
    pal = HUM[0]; sk = skinm(pal); mr = mat("maroon", srgb("#5a0f1c"), rough=.75, sheen=.5); dp = mat("dupatta", srgb("#2a0a10"), rough=.7, sheen=.5)
    d.limbs(mr, sk, mr, sk, scale=.86); d.torso(mr, w=2.2, hm=mr)
    v, f = capsule(4.3, 2.35, 2.75, 24, 10); v[:, 1] *= -1; d.attach("LowerBack", v, f, mr)                            # kameez to the knee
    bn = d.a.data.bones; L = sum(bn[b].length for b in ("LowerBack", "Spine", "Spine1")); v, f = torus(2.3, .3, sx=1., sz=.74, flat=1.5)
    rot = np.array([[math.cos(-.62), -math.sin(-.62), 0], [math.sin(-.62), math.cos(-.62), 0], [0, 0, 1]]); v = v @ rot.T; v[:, 1] += L * .6; d.attach("LowerBack", v, f, dp)
    H = d.head(pal, "maa", dict(fem=1., jaw=.9, W=1.04, up=.75, gaunt=.35), seed=21); SW.bun(H)
    ball(.055, mat("bindi", srgb("#c01010"), rough=.4), (0, -1.08, .5), parent=H.off); return H
def dadi2(d):
    pal = HUM[0]; sk = skinm(pal); cr = mat("offw", srgb("#e8e2d2"), rough=.6, sheen=.5, bump=(22, .25, "wave")); gr = mat("greyb", srgb("#5a5a5a"), rough=.5, sheen=.4); bl = mat("blouse3", srgb("#8a8478"), rough=.6)
    d.limbs(bl, sk, cr, sk, scale=.84); SW.sari(d, cr)
    bn = d.a.data.bones; L = sum(bn[b].length for b in ("LowerBack", "Spine", "Spine1")); v, f = torus(2.35, .4, sx=1., sz=.74, flat=1.5)
    rot = np.array([[math.cos(.62), -math.sin(.62), 0], [math.sin(.62), math.cos(.62), 0], [0, 0, 1]]); v = v @ rot.T; v[:, 1] += L * .62; d.attach("LowerBack", v, f, gr)
    H = d.head(pal, "maa", dict(fem=1., jaw=.85, W=1.0, gaunt=.6, up=.7, smile=0.), seed=33)
    ball(.55, M["hairw"], (0, 1.0, .35), parent=H.off)
    for ob in H.off.children_recursive:
        if ob.type == "MESH" and ob.data.materials and ob.data.materials[0] and ob.data.materials[0].name.startswith("hair") and ob.data.materials[0].name not in ("hairw",): ob.data.materials[0] = M["hairw"]
    gm = mat("glasses", (.12, .1, .08), rough=.3, metal=.7)
    for sx in (-1, 1): v, f = torus(.2, .022, 32, 6); o = meshobj(v, f, gm, None, H.off); o.location = (sx * .4, -1.1, .03)
    o = box((-.2, -.01, -.012), (.2, .01, .012), gm, 0, H.off); o.location = (0, -1.12, .06); return H
_P0 = SW.P
def _P(k):
    if k == "boy17": return boy17
    if k == "boydead": return lambda d: boy17(d, True)
    if k == "boyghost": return lambda d: boy17(d, False, True)
    if k == "mummy": return mummy
    if k == "dadi2": return dadi2
    return _P0(k)
SW.P = _P
SW.KS.update(boy17=.27, boydead=.27, boyghost=.27, mummy=.28, dadi2=.27)
SEAT = 665

# ------------------------------------------------------------------ shot factory (each shot picks its own set)
def reach(d, side, target, bend=0.):                                                              # copied here: importing the pizza module would replace SHOTS
    arm = d.a; inv = arm.matrix_world.inverted(); tl = inv @ Vector(target); bpy.context.view_layer.update()
    for i, b in enumerate((side + "Arm", side + "ForeArm", side + "Hand")):
        if b not in arm.pose.bones: continue
        pb = arm.pose.bones[b]; h = pb.head.copy(); dv = (tl - h)
        if dv.length < 1e-4: continue
        dv.normalize()
        if bend and i == 0: dv = (dv + Vector((0, 0, -bend))).normalized()
        m = dv.to_track_quat("Y", "Z").to_matrix().to_4x4(); m.translation = h; pb.matrix = m; bpy.context.view_layer.update()
def kshot(t0, t1, setfn, cam, cast, anim=None):
    def b():
        for k in ("crowf", "beak", "crowleg", "croweye", "steel2", "rice", "roti", "dal", "clay", "kwflame", "iron"): M.pop(k, None)
        mats6(); M["iron"] = mat("iron", (.05, .05, .05), rough=.5, metal=.8); R = {}; setfn(R)
        C = {n: SW.mk(n, **dict(kw)) for n, kw in cast.items()}
        def an(t):
            u = t - t0
            for n, d in C.items():
                o = d.o; p = o.get("path"); dx, dy = (p(u) if callable(p) else (p[0] * u, p[1] * u)) if p else (0, 0)
                d.x, d.y = d.x0 + dx, d.y0 + dy; d.at(t, extra_yaw=o.get("yaw", 0.), lean=o.get("lean", 0.)); d.a.location.z = o.get("z", 0.)
                SW.face(d, t, o.get("mood")); hy = o.get("hy")
                if hy is not None and d.H is not None: d.H.turn(yaw=hy(u) if callable(hy) else hy, pitch=o.get("hp", 0.))
            flicker(R, u)
            if anim: anim(R, C, t, u)
            cam(C, t, SS(t0, t1, t))
        return an
    return b
def FX(p0, p1, q0, q1, lens=40, f=.6, amp=.01, focus=None):
    def cm(C, t, j): hand_cam(tuple(mix(a, b, j) for a, b in zip(p0, p1)), tuple(mix(a, b, j) for a, b in zip(q0, q1)), t, lens, f, focus(C) if focus else tuple(mix(a, b, j) for a, b in zip(q0, q1)), amp)
    return cm

def feather(R):
    crowmats(); L = 1.15; n = 40; v = []; f = []
    for i in range(n):
        u = i / (n - 1); w = .13 * math.sin(math.pi * min(1, u ** .75)) * (1 - .25 * u); notch = .82 + .18 * abs(math.sin(u * 38)); z = .06 * math.sin(math.pi * u)
        v += [(-w * notch, u * L, z - .01), (0, u * L, z + .012), (w * notch * .8, u * L, z - .008)]
    for i in range(n - 1):
        a0 = 3 * i; f += [(a0, a0 + 3, a0 + 4, a0 + 1), (a0 + 1, a0 + 4, a0 + 5, a0 + 2)]
    v = np.array(v); f = np.array(f, np.int32); o = meshobj(v, f, M["crowf"]); o.location = (-5.25, 5.85, 3.11); o.rotation_euler = (.05, 0, 2.6)
    meshobj(*capsule(L * 1.05, .012, .006, 6, 3), M["beak"], None, o).location = (0, -.05, .07)

# ------------------------------------------------------------------ timeline (seconds) — rebuilt on Meta AI's corrected prompts
TL = [("k1", 0.0, 2.2), ("k2", 2.2, 4.0), ("k2b", 4.0, 5.8), ("k2c", 5.8, 7.9), ("k3", 7.9, 9.6), ("k4", 9.6, 10.4), ("k5", 10.4, 11.9), ("k6", 11.9, 13.0), ("k7", 13.0, 14.0),
      ("k8", 14.0, 16.0), ("k8b", 16.0, 17.9), ("k9", 17.9, 18.6), ("k10", 18.6, 20.0), ("k10b", 20.0, 21.3), ("k11", 21.3, 23.0), ("k12", 23.0, 24.5), ("k12b", 24.5, 25.6),
      ("k13", 25.6, 27.0), ("k14b", 27.0, 28.9), ("k14", 28.9, 30.9), ("k14c", 30.9, 32.6), ("k14d", 32.6, 34.1), ("k15", 34.1, 36.0), ("k16", 36.0, 37.7),
      ("k17", 37.7, 39.8), ("k17b", 39.8, 41.3), ("k18", 41.3, 43.2), ("k19", 43.2, 45.0), ("k20", 45.0, 46.6)]
T_ = {n: (a, b) for n, a, b in TL}
SH = []
def add(n, setfn, cam, cast, anim=None): a, b = T_[n]; SH.append((n, a, b, kshot(a, b, setfn, cam, cast, anim)))
def crow_idle(key="crow", blinks=(), tilt=0.):
    def an(R, C, t, u):
        c = R[key]; look(c, yaw=.1 * math.sin(u * 1.3), pitch=tilt, roll=.08 * math.sin(u * .9))
        k = max([0.] + [math.exp(-((u - b) / .06) ** 2) for b in blinks]); blink(c, k)
    return an
def calm(d, up=.42, lo=.3, **k): d.H.face(up=up, lo=lo, open=k.get("open", .02), brow=k.get("brow", .3), knit=k.get("knit", -.2), smile=k.get("smile", -.1))
TF = TT[0]
BOYBG = dict(kind="boy17", clip="stand", at=(-.6, 14.0), face=0., mood=None)                         # frozen in the background, face in shadow
# Shot 1 (0-4 s): low at thali level, 24 mm; three empty thalis and his full one, the crow beside it staring at us
def k1s(R): rooftop(R); crow(R, (2.05, 2.15, 0), face=-.45)
def hookcrow(blinks):
    def an(R, C, t, u): crow_idle(blinks=blinks)(R, C, t, u); calm(C["boy"], .35, .25)
    return an
add("k1", k1s, FX((.35, -1.35, .42), (.42, -1.05, .44), (1.0, 3.0, 1.0), (1.02, 3.0, 1.0), 24, .35, .003, focus=lambda C: crowhead()), {"boy": BOYBG}, hookcrow((1.5,)))
def k2s(R): rooftop(R); crow(R, (2.05, 2.15, 0), face=-.45)
add("k2", k2s, FX((.5, -.75, .46), (.75, -.1, .5), (1.35, 2.1, .75), (1.4, 2.1, .78), 30, .6, .003, focus=lambda C: (1.2, 1.7, .4)), {"boy": BOYBG}, hookcrow((1.0,)))
# Shot 2 (4-7 s): the crow pecks the others' thalis; only the blurred back of his head in the foreground
def k3s(R): rooftop(R); crow(R, (1.3, 3.0, 0), face=-math.pi / 2)
def peck(R, C, t, u, stop=1.15):
    c = R["crow"]; p = max(0, math.sin(u * 7.5)) ** 3 if u < stop else 0; jerk = SS(stop, stop + .15, u)
    look(c, yaw=.05 * math.sin(u * 3) - .6 * jerk, pitch=.9 * p - .25 * jerk); c["body"].rotation_euler = (.35 * p, 0, 0)
def crouch(d, z=1.9):
    bpy.context.view_layer.update(); hp = Vector(headpt(d)); d.a.location.z += z - hp.z; bpy.context.view_layer.update()
add("k3", k3s, FX((3.5, -3.8, 2.6), (3.45, -3.6, 2.55), (1.0, 3.0, .75), (1.0, 3.0, .78), 50, .5, .003, focus=lambda C: crowhead()),
    {"boy": dict(kind="boy17", clip="sit", still=665, at=(2.3, -.15), face=math.pi - .35, mood=None)}, lambda R, C, t, u: (crouch(C["boy"]), peck(R, C, t, u), C["boy"].H.turn(pitch=.3)))
def k4s(R): rooftop(R); crow(R, (.65, 4.3, 0), face=-math.pi / 2)
add("k4", k4s, FX((2.9, 1.9, 1.2), (2.75, 2.1, 1.15), (.2, 4.2, .6), (.2, 4.2, .62), 45, .45, .003, focus=lambda C: crowhead()), {}, lambda R, C, t, u: peck(R, C, t, u, 1.0))
# it walks over to his thali and stops
def k5s(R): rooftop(R); crow(R, (2.1, 3.1, 0), face=-2.6)
def walkto(R, C, t, u):
    c = R["crow"]; s = SS(0, 1.1, u); hop = abs(math.sin(u * 9)) * .12 * (1 - SS(.9, 1.1, u))
    c["root"].location = (mix(2.1, 1.75, s), mix(3.1, 2.2, s), hop); look(c, yaw=-.2 * SS(1.0, 1.5, u), pitch=-.1)
add("k5", k5s, FX((3.3, -.3, .9), (3.2, -.1, .9), (1.5, 2.1, .65), (1.5, 2.1, .7), 40, .5, .004, focus=lambda C: crowhead()), {}, walkto)
# eye to eye: the crow's beak a hand's width from his face
def k6s(R): rooftop(R); crow(R, (1.6, 1.6, 0), face=-math.pi / 2)
def stare(R, C, t, u):
    d = C["boy"]; bpy.context.view_layer.update(); hp = Vector(headpt(d)); d.a.location.z += 1.45 - hp.z; bpy.context.view_layer.update(); hp = Vector(headpt(d))
    c = R["crow"]; c["root"].location = (hp.x + 1.5, hp.y + .05, 0); look(c, yaw=0, pitch=-.12, roll=.25 * SS(.2, 1.2, u)); calm(d, .5, .35, brow=.6, knit=-.4, smile=-.2); d.H.look(0, 0)
add("k6", k6s, lambda C, t, j: (lambda hp: hand_cam((hp[0] + .6, hp[1] - mix(5.6, 5.2, j), hp[2] - .05), (hp[0] + .6, hp[1], hp[2] - .1), t, 60, .3, (hp[0] + .9, hp[1], hp[2]), .002))(headpt(C["boy"])),
    {"boy": dict(kind="boy17", clip="sit", still=665, at=(-.9, 1.55), face=math.pi / 2, mood=None)}, stare)
# wings burst open at the camera
def k7s(R): rooftop(R); crow(R, (1.9, 2.4, 0), face=.0)
def burst(R, C, t, u):
    c = R["crow"]; s = SS(.05, .35, u); fold(c, s); c["root"].location = (1.9, mix(2.4, 1.0, SS(.2, 1.0, u)), 1.6 * SS(.2, 1.0, u)); look(c, pitch=-.2)
    c["body"].rotation_euler = (-.35 * s, 0, 0)
add("k7", k7s, FX((1.9, -1.5, 1.0), (1.9, -1.6, 1.0), (1.9, 2.4, 1.3), (1.9, 1.8, 1.7), 40, .8, .01), {}, burst)
# corridor: tight profile two-shot, dadi grips his wrist and whispers at his ear; half their faces in shadow
def k8s(R): corridor(R); R["bulb"].data.energy = 1500; R["bulbE"] = 1500
def grip(R, C, t, u):
    b, g = C["boy"], C["dadi"]; bpy.context.view_layer.update(); w = Vector(SW.bonept(b, "LeftHand", .5)); reach(g, "Right", tuple(w), .1)
    g.H.turn(yaw=.25, pitch=.1); g.H.face(up=.35, lo=.3, brow=.9, knit=-.6, open=.06 + .08 * abs(math.sin(u * 9)), smile=-.2); calm(b, .48, .34, brow=.7, knit=-.5, smile=-.2)
    k = 1 - .85 * max(0, math.sin(u * 40)) ** 20 * (1 if 1.1 < u < 1.35 else 0); R["bulb"].data.energy = R["bulbE"] * k
add("k8", k8s, FX((-.2, -3.3, 7.35), (-.1, -3.0, 7.35), (.05, 1.15, 7.25), (.05, 1.15, 7.3), 50, .6, .005, focus=lambda C: headpt(C["boy"])),
    {"boy": dict(kind="boy17", clip="stand", at=(-.9, .9), face=1.0, mood=None), "dadi": dict(kind="dadi2", clip="stand", at=(.85, 1.35), face=-2.0)}, grip)
# 3:00 (half a second)
def k9s(R): bedroom(R)
def tick(R, C, t, u): R["sec"].rotation_euler = (0, math.floor(u * 1.0 + 1) * .1047, 0)
add("k9", k9s, FX((-1, 5.6, 9.45), (-1, 5.75, 9.5), (-1, 8, 9.5), (-1, 8, 9.5), 45, .6, .003), {}, tick)
# a black feather on his pillow
def k10s(R): bedroom(R); feather(R)
BOYBED = dict(kind="boy17", clip="sit", still=665, at=(-4.1, 2.6), face=math.pi / 2, mood=None, z=.1)
add("k10", k10s, FX((-6.5, 6.2, 4.9), (-6.45, 6.1, 4.8), (-5.6, 5.4, 3.15), (-5.6, 5.4, 3.15), 40, .4, .003, focus=lambda C: (-5.6, 5.4, 3.15)), {"boy": BOYBED}, lambda R, C, t, u: calm(C["boy"]))
# Shot 3 (16-19 s): big black crow right at the bars, pitch-black night, his silhouette from behind
def k11s(R): bedroom(R); crow(R, (8.55, 2.0, 4.5), face=-math.pi / 2)
add("k11", k11s, FX((-6.9, 2.38, 4.9), (-6.85, 2.38, 4.92), (8.3, 1.95, 5.6), (8.3, 1.95, 5.6), 85, .9, .0015, focus=lambda C: crowhead()), {"boy": BOYBED}, crow_idle(blinks=(1.2,)))
def k12s(R): bedroom(R); crow(R, (8.55, 2.0, 4.5), face=-math.pi / 2)
add("k12", k12s, lambda C, t, j: (lambda e: hand_cam((e[0] - .35, e[1] - mix(1.9, 1.6, j), e[2] + .04), (e[0] - .1, e[1], e[2]), t, 85, .16, e, .001))(croweye(1)), {}, crow_idle(blinks=(.9,)))
# knocking (short)
def k13s(R): bedroom(R)
def knock(R, C, t, u):
    k = max([0.] + [math.exp(-((u - a) / .04) ** 2) for a in (.15, .45, .75)]); R["door"].rotation_euler = (0, 0, .012 * k)
add("k13", k13s, FX((1.0, -1.0, 5.6), (1.2, -1.6, 5.6), (3, -8, 5.2), (3, -8, 5.2), 32, .9, .004), {}, knock)
# over his shoulder: the door opens a few inches and warm light spills in
def k14s(R): bedroom(R, outside=1.)
def latch(R, C, t, u):
    b = C["boy"]; reach(b, "Right", (1.55, -7.75, 5.1 + .02 * math.sin(u * 30)), .05); op = SS(.5, 1.4, u); R["door"].rotation_euler = (0, 0, -.45 * op); R["outside"].data.energy = 1400 * op
add("k14", k14s, FX((-.4, -4.0, 7.4), (-.3, -4.2, 7.35), (2.2, -8.0, 5.2), (2.2, -8.0, 5.2), 35, .8, .004), {"boy": dict(kind="boy17", clip="stand", at=(2.2, -6.1), face=.15, mood=None)}, latch)
# Shot 4 (23-26 s): she walks past him looking only at the bed; he stands in the left foreground
def k15s(R): bedroom(R, door=1.2, outside=1.)
add("k15", k15s, FX((6.3, .6, 6.3), (6.1, .3, 6.3), (1.5, -4.6, 5.6), (1.2, -4.2, 5.6), 35, 1.1, .004),
    {"boy": dict(kind="boy17", clip="stand", at=(2.1, -4.3), face=0., mood=None, hy=lambda u: -1.4 * SS(.5, 1.6, u)),
     "mummy": dict(kind="mummy", clip="walk", at=(3.5, -9.0), face=-2.64, speed=.45, path=(-2.5, 4.6), mood=None)},
    lambda R, C, t, u: (calm(C["boy"], .55, .4, brow=.8, knit=-.6, open=.1, smile=-.4), C["mummy"].H.face(up=.35, lo=.3, brow=.9, knit=-.7, open=.12, smile=-.6)))
def k16s(R): bedroom(R, door=1.2, outside=1.)
add("k16", k16s, FX((3.0, -6.6, 8.0), (2.9, -6.4, 7.95), (-1.5, .5, 5.2), (-1.8, .8, 5.0), 35, 1.1, .004, focus=lambda C: headpt(C["mummy"])),
    {"boy": dict(kind="boy17", clip="stand", at=(2.1, -4.3), face=0., mood=None, hy=-1.5),
     "mummy": dict(kind="mummy", clip="walk", at=(-.9, -.5), face=-2.64, speed=.45, path=(-1.0, 1.85), mood=None)})
# Shot 5 (26-31 s): at bed height. He lies still; she kneels holding his hand; behind her, in shadow, he stands looking at his own body
def lay(d, u):
    d.a.rotation_euler = (-math.pi / 2, 0, 0); d.a.location = (-5.7, -2.8, 2.95); bpy.context.view_layer.update()
    w = d.a.matrix_world; pb = d.a.pose.bones; hw = w @ pb["Hips"].head; hd = w @ pb["Head"].head
    d.a.location = (d.a.location.x + (-5.7 - hd.x), d.a.location.y + (4.7 - hd.y), d.a.location.z + (3.05 - hw.z)); bpy.context.view_layer.update()
def bedscene(R, C, t, u, hold=True):
    lay(C["dead"], u); C["dead"].H.face(up=0., lo=0., open=0., smile=0.)
    m = C["mummy"]; m.a.location.z = -1.15 + .04 * math.sin(u * 9) ** 2; bpy.context.view_layer.update()
    if hold:
        h = Vector(SW.bonept(C["dead"], "LeftHand", .5)); reach(m, "Right", tuple(h + Vector((.05, -.1, .05))), 0); reach(m, "Left", tuple(h + Vector((.05, .12, .1))), 0)
    m.H.turn(pitch=.35, roll=.05 * math.sin(u * 7)); m.H.face(up=.25, lo=.25, brow=.9, knit=-.7, open=.15, smile=-.6)
    if "ghost" in C: C["ghost"].H.turn(pitch=.5); C["ghost"].H.face(up=.35, lo=.3, brow=.5, knit=-.3, open=.02, smile=-.2)
BED = {"dead": dict(kind="boydead", clip="stand", at=(-5.7, 0), face=0., mood=None), "mummy": dict(kind="mummy", clip="sit", still=665, at=(-2.7, 1.2), face=-math.pi / 2, mood=None),
       "ghost": dict(kind="boyghost", clip="stand", at=(-1.6, 3.9), face=-math.pi / 2 - .2, mood=None)}
def bedset(R): bedroom(R, door=1.2, outside=.55); R["cold"].data.energy = 300; light("SPOT", (4, 3.5, 9), 2500, (.4, .52, 1.), .4, (-5.6, 4.6, 3.1), spot=.35)
add("k17", lambda R: bedset(R), FX((-1.2, -3.9, 3.75), (-1.35, -3.5, 3.7), (-4.6, 2.9, 3.2), (-4.6, 2.9, 3.2), 50, 1.0, .002, focus=lambda C: headpt(C["mummy"])), BED, bedscene)
add("k17b", lambda R: bedset(R), lambda C, t, j: (lambda hp: hand_cam((hp[0] + 3.2, hp[1] - mix(2.6, 2.4, j), hp[2] + 1.3), hp, t, 45, .35, hp, .002))(headpt(C["dead"])), BED, bedscene)
add("k18", lambda R: bedset(R), lambda C, t, j: (lambda hp: hand_cam((hp[0] + .35, hp[1] - 2.0, hp[2] + 1.6), hp, t, 55, .25, hp, .002))(headpt(C["dead"])), {"dead": BED["dead"]},
    lambda R, C, t, u: (lay(C["dead"], u), C["dead"].H.face(up=0., lo=0., open=0., smile=0.)))
# morning: the crow takes the last grains from his thali, looks into the lens and flies at it (crop: only the crow)
def k19s(R): rooftop(R, morning=True); crow(R, (1.85, 2.0, 0), face=-1.13)
def lastbite(R, C, t, u):
    c = R["crow"]; p = max(0, math.sin(u * 6)) ** 3 if u < 1.4 else 0; look(c, pitch=.85 * p, yaw=.1); c["body"].rotation_euler = (.3 * p, 0, 0)
add("k19", k19s, FX((.2, -.9, .95), (.3, -.7, .95), (1.45, 1.85, .6), (1.45, 1.85, .62), 42, .5, .004, focus=lambda C: crowhead()), {}, lastbite)
def k20s(R): rooftop(R, morning=True); crow(R, (1.85, 2.0, 0), face=-1.13)
def atcam(R, C, t, u):
    c = R["crow"]; tn = SS(0, .5, u); c["root"].rotation_euler = (0, 0, mix(-1.13, -.4, tn)); look(c, pitch=-.15 * tn)
    fl = SS(.75, 1.4, u); fold(c, min(1, fl * 1.5) * (.6 + .4 * abs(math.sin(u * 20)))); c["root"].location = (1.85 - .8 * fl, mix(2.0, -.2, fl ** 1.4), 1.0 * fl)
add("k20", k20s, FX((1.05, -.45, 1.4), (1.05, -.5, 1.4), (1.75, 1.95, 1.4), (1.7, 1.8, 1.42), 70, .35, .003, focus=lambda C: crowhead()), {}, atcam)

# --- extra shots so the picture follows the narration (none longer than ~2 s)
def k2bs(R): rooftop(R)
add("k2b", k2bs, FX((-1.6, .9, .55), (-1.3, 2.9, .6), (1.0, 2.0, .2), (.4, 4.4, .25), 32, .5, .003), {"boy": BOYBG})             # low track along the four thalis
def k2cs(R): rooftop(R)
add("k2c", k2cs, FX((2.2, -.6, .95), (2.05, -.35, .9), (1.0, 1.6, .12), (1.0, 1.6, .12), 50, .6, .002, focus=lambda C: (1.0, 1.6, .15)), {})   # his full thali in the diya light
def k3s2(R): rooftop(R); crow(R, (1.3, 3.0, 0), face=-math.pi / 2)
def landpeck(R, C, t, u):
    c = R["crow"]; d = SS(0, .55, u); c["root"].location = (1.3, 3.0, 1.6 * (1 - d) ** 2); fold(c, (1 - d) * (.6 + .4 * abs(math.sin(u * 22))) if u < .55 else 0); peck(R, C, t, max(0, u - .6), 1.0)
SH[:] = [x for x in SH if x[0] != "k3"]
add("k3", k3s2, FX((3.5, -3.8, 2.6), (3.45, -3.6, 2.55), (1.0, 3.0, .75), (1.0, 3.0, .78), 50, .5, .003, focus=lambda C: crowhead()),
    {"boy": dict(kind="boy17", clip="sit", still=665, at=(2.3, -.15), face=math.pi - .35, mood=None)}, lambda R, C, t, u: (crouch(C["boy"]), landpeck(R, C, t, u), C["boy"].H.turn(pitch=.3)))
def k8bs(R): corridor(R); R["bulb"].data.energy = 1400; R["bulbE"] = 1400
add("k8b", k8bs, lambda C, t, j: (lambda hp: hand_cam((1.7, mix(-1.3, -1.1, j), 7.3), (hp[0], hp[1], hp[2] - .1), t, 60, .35, hp, .003))(headpt(C["dadi"])),
    {"boy": dict(kind="boy17", clip="stand", at=(-.9, .9), face=1.0, mood=None), "dadi": dict(kind="dadi2", clip="stand", at=(.85, 1.35), face=-2.0)}, grip)
def k10bs(R): bedroom(R); feather(R)
add("k10b", k10bs, FX((-2.2, 5.6, 4.6), (-2.3, 5.4, 4.6), (-5.4, 5.6, 3.4), (-5.3, 5.2, 3.6), 45, .6, .003, focus=lambda C: (-5.25, 5.85, 3.1)), {"boy": BOYBED}, lambda R, C, t, u: calm(C["boy"]))
def k12bs(R): bedroom(R); crow(R, (8.55, 2.0, 4.5), face=-math.pi / 2)
add("k12b", k12bs, FX((9.6, 2.5, 6.6), (9.5, 2.5, 6.55), (-3.8, 2.6, 5.3), (-3.8, 2.6, 5.3), 75, .6, .002, focus=lambda C: headpt(C["boy"])), {"boy": BOYBED},
    lambda R, C, t, u: (crow_idle()(R, C, t, u), calm(C["boy"], .5, .35, brow=.7, knit=-.5)))                                           # over the crow's back, into the room
def k14bs(R): bedroom(R, outside=1.)
def feetlight(R, C, t, u): R["outside"].data.energy = 2200 * (1 - .7 * (math.sin(u * 3.1) > .4))                                               # her shadow moves across the gap
add("k14b", k14bs, FX((3.0, -5.2, .45), (3.0, -5.6, .45), (3.0, -8.1, .2), (3.0, -8.1, .2), 35, .35, .002), {}, feetlight)
def k14s2(R): bedroom(R, outside=.35)
def hesitate(R, C, t, u):
    b = C["boy"]; reach(b, "Right", (1.55, -7.7, 5.1 + .03 * math.sin(u * 30)), .05); R["outside"].data.energy = 500
SH[:] = [x for x in SH if x[0] != "k14"]
add("k14", k14s2, FX((-.4, -4.0, 7.4), (-.3, -4.2, 7.35), (2.2, -8.0, 5.2), (2.2, -8.0, 5.2), 35, .8, .004), {"boy": dict(kind="boy17", clip="stand", at=(2.2, -6.1), face=.15, mood=None)}, hesitate)
def k14cs(R): bedroom(R, outside=1.)
add("k14c", k14cs, FX((-1.7, -6.9, 5.7), (-1.5, -7.0, 5.6), (1.6, -7.85, 5.1), (1.8, -7.9, 5.1), 40, .5, .004), {"boy": dict(kind="boy17", clip="stand", at=(2.2, -6.1), face=.15, mood=None)}, latch)
def k14ds(R): bedroom(R, outside=1.)
def wide_open(R, C, t, u): op = .45 + .6 * SS(0, 1.2, u); R["door"].rotation_euler = (0, 0, -op); R["outside"].data.energy = 1400
add("k14d", k14ds, FX((1.2, -1.0, 7.6), (1.5, -1.6, 7.5), (2.6, -8.2, 5.6), (2.6, -8.2, 5.6), 32, 1.0, .004), {"boy": dict(kind="boy17", clip="stand", at=(2.2, -5.6), face=.1, mood=None)}, wide_open)
SH.sort(key=lambda x: x[1])

_sh.SHOTS[:] = SH
