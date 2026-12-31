"""New Year reel (31 Dec 2026): 12 बजे की दस्तक. Dadi and the boy sit on a charpai; at midnight someone knocks with the boy's voice.
Ends by breaking the fourth wall: Dadi knocks on the viewer's phone screen.
REEL=ny2 SHOTMOD=shots_ny2 python3 render3d.py <frames> [shots]"""
import os, math, numpy as np
os.environ.setdefault("REEL", "ny2")
from shots_w6 import *
import shots_w6 as SW
from dance import capsule
from shots_w6 import M, HUM, PALE, sari, white_hair, ball, mats6, skinm, mk, FX, onhead, headpt, SS, recolor
from shots import light, box, mat, srgb, empty, meshobj, aim, nz
import bpy
LN = SW.TL["ny2"]
def L(i, k=0): return LN[i][k]
# ------------------------------------------------------------------ people
_P0 = SW.P
def torus(R, r, n=40, m=10, sx=1., sz=1., flat=1.):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); b = np.linspace(0, 2 * math.pi, m, endpoint=False); A_, B_ = np.meshgrid(a, b, indexing="ij")
    v = np.stack([(R + r * np.cos(B_)) * np.cos(A_) * sx, r * np.sin(B_) * flat, (R + r * np.cos(B_)) * np.sin(A_) * sz], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij"); f = np.stack([i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m], -1).reshape(-1, 4).astype(np.int32); return v, f
def dadi(d, pale=False):
    """an old woman in a cream saree with a red border: pallu over the head, a red-bordered sash across the chest, a flared hem"""
    pal = PALE if pale else HUM[0]; sk = skinm(pal); cr = mat("sareec", srgb("#efe4cc"), rough=.6, sheen=.5, bump=(22, .25, "wave")); rd = mat("sareer", srgb("#b3121e"), rough=.5, sheen=.5); bl = mat("blouse", srgb("#6e0f1c"), rough=.6, sheen=.3)
    d.limbs(bl, sk, cr, sk, scale=.88); sari(d, cr)
    bn = d.a.data.bones
    L = sum(bn[b].length for b in ("LowerBack", "Spine", "Spine1")); v, f = torus(2.4, .42, sx=1., sz=.74, flat=1.5)
    rot = np.array([[math.cos(.62), -math.sin(.62), 0], [math.sin(.62), math.cos(.62), 0], [0, 0, 1]]); v = v @ rot.T; v[:, 1] += L * .62; d.attach("LowerBack", v, f, rd)      # pallu sash over one shoulder
    for sd_ in ("Left", "Right"):
        b = sd_ + "Leg"
        if b in bn:
            Lg = bn[b].length; v, f = capsule(Lg, 1.25, 1.75); d.attach(b, v, f, cr)                     # draped saree over the shin, flaring to the hem
            v, f = capsule(.5, 1.82, 1.82); v[:, 1] += Lg - .55; d.attach(b, v, f, rd)                       # red border at the hem
        b = sd_ + "UpLeg"
        if b in bn: v, f = capsule(bn[b].length, 1.55, 1.35); d.attach(b, v, f, cr)
    H = d.head(pal, "maa", dict(fem=1., jaw=.88, smile=.15, W=1.05, gaunt=.45, up=.8), seed=21); hg = mat("hairg", srgb("#9a9a9e"), rough=.5, sheen=.4)
    ball(.72, hg, (0, .95, .55), parent=H.off)                                                   # grey bun
    ball(1., cr, (0, .2, .42), (1.25, 1.12, 1.12), H.off)                                        # saree pallu over the head
    v, f = torus(.86, .1, 48, 8, 1.08, .97); o = meshobj(v, f, rd, None, H.off); o.location = (0, -.56, .42)   # its red border framing the face
    for ob in H.off.children_recursive:
        if ob.type == "MESH" and ob.data.materials and ob.data.materials[0] and "hair" in ob.data.materials[0].name.lower() and ob.data.materials[0].name != "hairg": ob.data.materials[0] = hg
    return H
def P(kind):
    if kind == "dadi": return lambda d: dadi(d)
    if kind == "dadiP": return lambda d: dadi(d, True)
    return _P0(kind)
SW.P = P
# ------------------------------------------------------------------ set
PHOTO = "/home/claude/b3d/ny2_dada_photo.png"
def imgmat(name, path, emit=.25, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path); K.new(tx.outputs["Color"], b.inputs["Base Color"]); K.new(tx.outputs["Color"], b.inputs["Emission Color"])
    if alpha: K.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Emission Strength"].default_value = emit; b.inputs["Roughness"].default_value = .5; return m
def plane(x0, x1, z0, z1, y, m):
    v = np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], float); o = meshobj(v, np.array([(0, 1, 2, 3)], np.int32), m, None, None, False); o.data.uv_layers.new(); uv = o.data.uv_layers[0].data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv[i].uv = c
    return o
DX0, DX1, DZ = -6.0, -2.0, 8.4       # door opening in the back wall (y = 9)
def doorroom(R):
    SW.sky(R, (.004, .006, .02)); wm = mat("wallny", srgb("#6a4a7a"), rough=.9, noise=.3, bump=(8, .3, "noise")); Wd, Y, Hh = 11., 9., 12.
    box((-Wd - .5, -30, -.3), (Wd + .5, Y + 8, 0), M["floor"]); box((-Wd - .5, -30, 0), (-Wd, Y, Hh), wm); box((Wd, -30, 0), (Wd + .5, Y, Hh), wm); box((-Wd, -30, Hh), (Wd, Y, Hh + .3), M["wallo"])
    box((-Wd, Y, 0), (DX0, Y + .5, Hh), wm); box((DX1, Y, 0), (Wd, Y + .5, Hh), wm); box((DX0, Y, DZ), (DX1, Y + .5, Hh), wm)
    for x in (DX0, DX1): box((x - .3, Y - .15, 0), (x + .3, Y + .6, DZ + .3), M["wood"])
    box((DX0 - .3, Y - .15, DZ), (DX1 + .3, Y + .6, DZ + .4), M["wood"])
    # outside: a narrow passage with one bulb low behind the door, so its light spills in under the door
    om = mat("outw", srgb("#3a3a40"), rough=.95); box((-9, Y + .5, 0), (1, Y + 6, .0), om); box((-9, Y + 6, 0), (1, Y + 6.4, 10), om); box((-9.4, Y + .5, 0), (-9, Y + 6.4, 10), om); box((1, Y + .5, 0), (1.4, Y + 6.4, 10), om); box((-9.4, Y + .5, 10), (1.4, Y + 6.4, 10.4), om)
    R["out"] = light("POINT", (-4, Y + 5.2, 1.6), 1700, (1., .78, .5), .25)
    R["dsp"] = light("SPOT", (-4, -2, 11), 1800, (.6, .7, 1.), .4, (-4, 9, 4), spot=math.radians(30))
    hg = empty((DX0, Y + .1, 0)); R["door"] = hg; dw = M["wood"]
    box((0, -.12, .6), (DX1 - DX0, .12, DZ - .05), dw, .05, hg)
    for z0, z1 in ((1.0, 3.9), (4.6, 7.7)): box((.5, -.2, z0), (DX1 - DX0 - .5, -.12, z1), mat("dpanel", srgb("#4a2a12"), rough=.6, noise=.3), .05, hg)
    ball(.22, M["gold"], (DX1 - DX0 - .5, -.3, 4.2), parent=hg); box((DX1 - DX0 - .8, -.35, 4.6), (DX1 - DX0 - .3, -.25, 5.6), M["steel"], 0, hg)      # handle + latch
    R["feet"] = [ball(1., M["black"], (x, Y + .85, .3), (.5, .95, .35)) for x in (-4.7, -3.2)]
    # charpai + people sit here (x 1..8)
    box((1, -1.5, 0), (9, 2.5, 2.0), M["wood"], .05); box((1.2, -1.3, 2.0), (8.8, 2.3, 2.3), M["quilt"], .2)
    # wall clock (12 o'clock) above the charpai
    ck = empty((5, Y - .1, 9.3)); R["clock"] = ck; v, f = SW.sph(); meshobj(v * (1.3, .12, 1.3), f, M["white"], None, ck); meshobj(v * (1.42, .1, 1.42), f, M["wood"], None, ck).location = (0, .06, 0)
    for k in range(12): a = k / 12 * 2 * math.pi; box((-.05, -.2, -.05), (.05, -.12, .05), M["black"], 0, ck).location = (1.05 * math.sin(a), 0, 1.05 * math.cos(a))
    R["hh"] = empty((0, -.25, 0), ck); box((-.07, -.05, 0), (.07, .05, .7), M["black"], 0, R["hh"]); R["mh"] = empty((0, -.3, 0), ck); box((-.05, -.05, 0), (.05, .05, 1.05), M["black"], 0, R["mh"])
    # dada's photo with a marigold garland, back wall right
    box((7.0, Y - .25, 4.6), (10.2, Y, 8.8), M["wood"], .05)
    if os.path.exists(PHOTO): plane(7.3, 9.9, 4.9, 8.5, Y - .27, imgmat("dadaph", PHOTO))
    for i in range(22): a = i / 21 * math.pi; ball(.24, M["marigold"], (8.6 + 1.7 * math.cos(a), Y - .45, 6.7 - 2.3 * math.sin(a)))
    # diya on the floor in front of the photo
    ball(.25, M["flame"], (6.5, 4.5, 1.25), (1, 1, 1.6)); ball(.45, M["mud"], (6.5, 4.5, .9), (1, 1, .45)); R["diya"] = light("POINT", (6.5, 4.3, 1.9), 900, (1., .6, .25), .25)
    # window on the right wall: fireworks outside
    R["pane"] = box((10.9, -5, 3.5), (11.0, 1, 9.5), mat("pane", (0, 0, 0), emit=(.15, .25, .7), estr=1.5))
    for i in range(4): z = 3.5 + i * 2.0; box((10.4, -5.1, z - .1), (10.6, 1.1, z + .1), M["black"])
    for y in (-5.1, -2.0, 1.1): box((10.4, y - .12, 3.5), (10.6, y + .12, 9.5), M["black"])
    R["fw"] = light("AREA", (10.4, -2, 6.5), 0., (1., .3, .3), 5., (0, -1, 3))
    R["fill"] = light("AREA", (-2, -16, 9), 700, (.42, .52, 1.), 10., (0, 4, 3)); R["moon"] = light("AREA", (10.3, -2, 7), 500, (.45, .6, 1.), 4., (0, 2, 2))
SW.SETS["ny2"] = doorroom
AGLE = "/home/claude/b3d/ny2_agle.png"
def morning(R, text=False):
    """next morning: daylight through the window, claw marks on the door, and the words"""
    SW.sky(R, (.5, .6, .75)); R["fill"].data.energy = 2600; R["fill"].data.color = (1., .95, .85); R["moon"].data.energy = 0; R["out"].data.energy = 0; R["dsp"].data.energy = 2500; R["dsp"].data.color = (1., .93, .8)
    n = R["pane"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs; n["Emission Color"].default_value = (1., .95, .8, 1); n["Emission Strength"].default_value = 6
    R["sun"] = light("AREA", (10.2, -2, 7), 4500, (1., .9, .7), 5., (-4, 6, 2)); R["diya"].data.energy = 0
    cm = mat("claw", srgb("#1a0503"), rough=.9); hg = R["door"]; rc = np.random.default_rng(11)
    for g in range(7):
        x0, z0 = rc.uniform(.5, 3.0), (rc.uniform(.9, 2.4) if g % 2 else rc.uniform(6.6, 6.9)); a = rc.uniform(-.4, .4)
        for k in range(4):
            o = box((-.03, -.24, 0), (.03, -.22, rc.uniform(.9, 1.4) if z0 > 6 else rc.uniform(1.0, 2.2)), cm, 0, hg); o.location = (x0 + k * .2, -.23, z0); o.rotation_euler = (0, a, 0)
    for f in R["feet"]: f.hide_render = True
    if not text: return
    v = np.array([(.15, -.21, 4.9), (3.85, -.21, 4.9), (3.85, -.21, 6.45), (.15, -.21, 6.45)], float); o = meshobj(v, np.array([(0, 1, 2, 3)], np.int32), imgmat("agle", AGLE, 0., True), None, hg, False); o.data.uv_layers.new(); uv = o.data.uv_layers[0].data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv[i].uv = c
def day(R, C, t, u): R["door"].rotation_euler = (0, 0, 0)
# ------------------------------------------------------------------ animation helpers
FWC = [(1., .25, .2), (.3, 1., .4), (1., .8, .2), (.4, .5, 1.), (1., .3, .9)]
BURSTS = [.4, 1.1, 1.9, 2.3, 2.9, 3.6, 4.4, 5.6, 7.1, 9.0, 11.4, 13.6, 16.0, 19.1, 22.5, 26.0]
def fwk(t):
    e, c = 0., (1, 1, 1)
    for i, b in enumerate(BURSTS):
        if t >= b:
            k = math.exp(-(t - b) / .35) * (1. if b < 6 else .45)
            if k > e: e, c = k, FWC[i % len(FWC)]
    return e, c
KN1 = [3.5, 3.85, 4.2]                                   # first knocks
KN2 = [24.0, 24.3, 24.6, 24.9, 25.25, 25.6, 26.2, 26.5, 27.6, 27.9, 28.2, 28.5]   # louder
KNS = [37.85, 38.45, 39.05]                              # on the viewer's screen
def knock(t, ks, w=.07): return max([0.] + [math.exp(-((t - k) / w) ** 2) for k in ks if t >= k - .2])
def world(R, C, t, u, outon=True):
    e, c = fwk(t); R["fw"].data.energy = 2600 * e; R["fw"].data.color = c
    n = R["pane"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs; n["Emission Color"].default_value = (*[.15 + .85 * e * cc for cc in c], 1) if e > .05 else (.15, .25, .7, 1); n["Emission Strength"].default_value = 1.5 + 6 * e
    R["diya"].data.energy = 900 * (.85 + .15 * nz(t, 1, 6))
    k = knock(t, KN1 + KN2); hard = 1.6 if t > 23 else 1.
    R["door"].rotation_euler = (0, 0, .018 * hard * k * math.sin(t * 90)); R["door"].location.y = 9.1 + .04 * hard * k
    off = t > L(6, 0) and t < 41.2                         # silence: the light outside goes out
    R["out"].data.energy = 0. if (off or not outon) else 1700 * (.9 + .1 * nz(t, 4, 7))
    pace = .25 * math.sin(t * 1.7) if t > 24 else 0.
    for i, f in enumerate(R["feet"]): f.location.x = (-4.7, -3.2)[i] + pace; f.hide_render = off
    mm = 59 + SS(1.9, 2.3, t) if t < 3 else 60
    R["mh"].rotation_euler = (0, mm / 60 * 2 * math.pi, 0); R["hh"].rotation_euler = (0, (11 + mm / 60) / 12 * 2 * math.pi, 0)
def lights_off(R, C, t, u):                                 # the dead-quiet room after the knocks stop
    world(R, C, t, u); R["fill"].data.energy = 200; R["moon"].data.energy = 220
DADI = dict(kind="dadi", clip="sit", at=(2.8, .9), face=0., mood="fear", still=650); BOY = dict(kind="boy", clip="sit", at=(6.6, .9), face=0., mood="fear", still=650)
def jolt(ks, amp=.5):
    """camera that gets hit by a knock on the phone glass"""
    def cm(C, t, j):
        m = headpt(C["dadiP"]); k = knock(t, ks, .05); SW.hand_cam((m[0] + .15 * k * math.sin(t * 70), m[1] - mix(4.2, 3.4, j) + amp * k, m[2] + .1 + .12 * k), m, t, 50, 1.6, m, .02)
    return cm
from shots import mix
SH = []
def add(n, t0, t1, cam, cast, **k): SH.append((n, round(t0, 3), round(t1, 3), SW.shot(t0, t1, cam, cast, **k)))
A = world
# ---------------------------------------------------------------- the reel, timed to the Niraj narration (ny2)
add("n1", 0, 1.6, onhead("dadi", (4.6, 4.0), .25, .05, 58, 1.6), {"dadi": dict(DADI, hy=lambda u: -.35 + .2 * u, hp=-.12)}, anim=A)                       # hook: Dadi's frightened face, fireworks on it
add("n2", 1.6, 3.2, FX((5, 3, 9.3), (5, 4.2, 9.3), (5, 9, 9.3), (5, 9, 9.3), 45), {}, anim=A)                                           # the clock hits 12
add("n3", 3.2, 4.9, FX((-4, -6, 5), (-4, -4.6, 4.8), (-4, 9, 4.2), (-4, 9, 4.2), 36), {}, anim=A)                                        # knock knock knock
add("n4", 4.9, 6.6, FX((-3.6, 3.5, .45), (-3.8, 4.6, .4), (-4, 9.5, .25), (-4, 9.5, .25), 30), {}, anim=A)                              # light under the door, two feet
add("n5", 6.6, 8.2, FX((-4, -1, 4.6), (-4, 1.5, 4.5), (-4, 9, 4.4), (-4, 9, 4.4), 40), {}, anim=A)                                       # "दादी… दरवाज़ा खोलो"
add("n6", 8.2, 9.6, onhead("dadi", (5.0, 4.4), -.6, .05, 55), {"dadi": dict(DADI, hy=lambda u: -.7)}, anim=A)
add("n7", 9.6, 11.2, onhead("boy", (4.2, 3.6), .3, .05, 58, 1.6), {"boy": dict(BOY, mood="shock")}, anim=A)                            # पर मैं तो…
add("n8", 11.2, 12.9, FX((3.2, -15, 4.6), (3.2, -13.8, 4.6), (3.8, 3, 3.6), (3.8, 3, 3.6), 28), {"dadi": dict(DADI, hy=-.6), "boy": dict(BOY, hy=-.6)}, anim=A)   # both on the charpai, the door behind
add("n9", 12.9, 14.8, onhead("dadi", (5.2, 4.4), 2.4, .1, 48), {"dadi": dict(DADI, hy=lambda u: .9 * SS(0, .8, u), lean=(.25, 0)), "boy": dict(BOY, mood="shock", hy=.5)}, anim=A)
add("n10", 14.8, 16.4, onhead("dadi", (4.4, 3.8), .5, .05, 60, 1.6), {"dadi": dict(DADI, mood="whisper", hy=-.8)}, anim=A)
add("n11", 16.4, 18.2, onhead("dadi", (3.2, 2.7), .15, .0, 70, 1.4), {"dadi": dict(DADI, mood="whisper", hy=-.3)}, anim=A)          # "दरवाज़ा मत खोलना"
add("n12", 18.2, 20.0, FX((8.6, 2, 6.7), (8.6, 3.6, 6.7), (8.6, 9, 6.7), (8.6, 9, 6.7), 42), {}, anim=A)                                  # dada's photo, garland
add("n13", 20.0, 21.9, FX((-4, -6, 5), (-4, -5, 5), (-4, 9, 4), (-4, 9, 4), 36), {"dada": dict(kind="dada", clip="walk", at=(-4, 4), face=math.pi, speed=.6, path=(0, 2.4))},
    anim=lambda R, C, t, u: (world(R, C, t, u), setattr(R["door"].rotation_euler, "z", 1.5), R["out"].data.__setattr__("energy", 6000)))          # last year: dada walks out of the open door
add("n14", 21.9, 23.6, onhead("dadi", (4.4, 3.8), .3, .1, 58, 1.6), {"dadi": dict(DADI, mood="sad", hy=-.1)}, anim=A)
add("n15", 23.6, 25.2, FX((-3, -3, 4.8), (-3.5, -1, 4.6), (-4, 9, 4.4), (-4, 9, 4.4), 38), {}, anim=A)                                    # knocks, harder
add("n16", 25.2, 27.0, FX((-3.4, 4.4, .4), (-3.7, 5.3, .38), (-4, 9.5, .25), (-4, 9.5, .25), 30), {}, anim=A)                            # feet pacing
add("n17", 27.0, 28.9, onhead("boy", (4.0, 3.4), -.3, .05, 60, 1.6), {"boy": dict(BOY, mood="shock", hy=-.7)}, anim=A)
add("n18", 28.9, 30.4, FX((3.2, -15, 4.6), (3.2, -14.4, 4.6), (3.8, 3, 3.6), (3.8, 3, 3.6), 28), {"dadi": dict(DADI, hy=-.6), "boy": dict(BOY, hy=-.6)}, anim=lights_off)
add("n19", 30.4, 32.4, FX((-4, -3, 4.4), (-4, -1.2, 4.3), (-4, 9, 4.2), (-4, 9, 4.2), 40), {}, anim=lights_off)                           # silence
add("m1", 31.9, 33.7, FX((-4, -2.5, 7.0), (-4, -1.5, 4.0), (-4, 9, 6.5), (-4, 9, 3.6), 36), {}, props=morning, anim=day)            # सुबह: claw marks on the door
add("m2", 33.7, 35.6, FX((-3.4, 4.6, 3.2), (-3.6, 5.4, 3.6), (-3.8, 9, 3.0), (-4.0, 9, 3.6), 36), {}, props=morning, anim=day)
add("m3", 35.6, 37.3, FX((-4, 2.5, 5.7), (-4, 4.6, 5.7), (-4, 9, 5.7), (-4, 9, 5.7), 40), {}, props=lambda R: morning(R, True), anim=day)              # "अगले साल"
DP = dict(kind="dadiP", clip="stand", at=(2.5, -4), face=0., glow=True, mood="stare")
add("n20", 37.3, 39.5, jolt(KNS), {"dadiP": dict(DP, clip="point", still=520)}, anim=lights_off)                                          # she knocks on YOUR screen
add("n21", 39.5, 41.3, jolt([], 0), {"dadiP": dict(DP, mood="grin")}, anim=lights_off)
add("n22", 41.3, 43.1, FX((-3.6, 4.4, .4), (-3.7, 5.2, .38), (-4, 9.5, .25), (-4, 9.5, .25), 30), {}, anim=lambda R, C, t, u: (lights_off(R, C, t, u), R["out"].data.__setattr__("energy", 1700)))   # "मैं बाहर…": feet are back
add("n23", 43.1, 44.9, onhead("dadiP", (3.0, 2.4), 0, .05, 60, 1.4), {"dadiP": dict(DP, mood="grin")}, anim=lights_off)                    # evil laugh
add("n24", 44.9, 46.5, FX((-4, -2, 4.4), (-4, 0, 4.3), (-4, 9, 4.2), (-4, 9, 4.2), 40), {}, anim=lambda R, C, t, u: (lights_off(R, C, t, u), R["door"].rotation_euler.__setattr__("z", .02 * math.sin(t * 40) * knock(t, [45.2, 45.7, 46.2]))))
# portrait for the wall photo (rendered once, then used as a texture)
add("ph", 0, .1, onhead("dada", (7.5, 7.5), 0, .1, 55, 4., 0.), {"dada": dict(kind="dada", at=(0, 0), face=0., mood="smile")})
import shots as _sh
_sh.SHOTS[:] = SH
