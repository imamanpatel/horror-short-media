"""Six short horror reels (week of 30 Dec 2026), each on a concept that went viral (10M+ views) but told fresh.
REEL=r1..r6 SHOTMOD=shots_w6 python3 render3d.py <frames>.  Floor is z=0; mocap people stand ~6.5 tall (S=.30)."""
import os, json, math, numpy as np
from shots import *
from shots import S as SS
import shots as _sh
from lib import SKIN, DEAD
from shots_ar import M, mats, skinm, fixed, onhead, onbone, orbit, headpt, bonept
from dance import Dancer, capsule, ellip
REEL = os.environ.get("REEL", "r1"); TM = json.load(open("/home/claude/w6/timing.json")); TL = {r: v["lines"] for r, v in TM.items()}
SPH = None
def sph():
    global SPH
    if SPH is None: v, f, _, _ = uvsphere(1., 32, 20); SPH = (v, f)
    return SPH
def ball(r, m, loc, sc=(1, 1, 1), parent=None): v, f = sph(); o = meshobj(v * np.array(sc) * r, f, m, None, parent); o.location = loc; return o
def setcol(m, h):
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(h), 1)
# ------------------------------------------------------------------ materials
def mats6():
    mats(); M.update(
        kurta=mat("kurta", srgb("#e8e2d0"), rough=.8, sheen=.3), white=mat("whitec", srgb("#ecebe4"), rough=.85, sheen=.3), shirtb=mat("shb", srgb("#2a5aa8"), rough=.7, sheen=.2),
        shirtg=mat("shg", srgb("#2e7a4a"), rough=.7), shirtr=mat("shr", srgb("#b82a2a"), rough=.7), tee=mat("tee", srgb("#e0b020"), rough=.7), vest=mat("vst", srgb("#3a2a1a"), rough=.8),
        pants=mat("pnt", srgb("#2a2a36"), rough=.75), jeans=mat("jns", srgb("#2a4a8a"), rough=.8), sari_r=mat("sarir", srgb("#d0142e"), rough=.55, sheen=.5), sari_b=mat("sarib", srgb("#1a50d0"), rough=.55, sheen=.5),
        sari_y=mat("sariy", srgb("#e0a020"), rough=.55, sheen=.5), sari_g=mat("sarig", srgb("#2a8a5a"), rough=.55, sheen=.5), uni=mat("uni", srgb("#e8eef8"), rough=.75), skirt=mat("skt", srgb("#1a2a6a"), rough=.7),
        hairb=mat("hairb", srgb("#0c0a0c"), rough=.4, coat=.3), hairw=mat("hairw", srgb("#e6e6ea"), rough=.5, sheen=.5), shoe=mat("shoe", srgb("#1a1410"), rough=.5),
        mud=mat("mud", srgb("#8a5a34"), rough=.55, noise=.5, bump=(5, .5, "noise"), coat=.15), print_=mat("print", srgb("#1a0c04"), rough=.2, coat=.6), wallo=mat("wallo", srgb("#c87a3a"), rough=.9, noise=.4, bump=(7, .4, "noise")),
        wallg=mat("wallg", srgb("#5a7a72"), rough=.9, noise=.3, bump=(8, .3, "noise")), wallp=mat("wallp", srgb("#7a5a8a"), rough=.9, noise=.3, bump=(8, .3, "noise")), floor=mat("floor", srgb("#6a3a22"), rough=.4, noise=.3),
        wood=mat("wood", srgb("#5a3418"), rough=.6, noise=.3, bump=(25, .3, "noise")), steel=mat("steel", srgb("#c8ccd4"), rough=.22, metal=1.), cush=mat("cush", srgb("#8a1a2a"), rough=.8, sheen=.4),
        quilt=mat("quilt", srgb("#6a2a8a"), rough=.85, sheen=.4, bump=(18, .3, "wave")), glass=mat("glass", (.02, .03, .04), rough=.05, coat=1., spec=1.), black=mat("blk", (.003, .003, .004), rough=.6),
        road=mat("road", srgb("#202024"), rough=.35, noise=.3, coat=.4), paint=mat("paint", srgb("#e8e8e0"), rough=.5), carp=mat("carp", srgb("#c8201a"), rough=.25, coat=1., metal=.3),
        eyeg=mat("eyeg", (0, 0, 0), emit=(1., .15, .05), estr=12.), screen=mat("scr", (0, 0, 0), emit=(.6, .85, 1.), estr=4.), flame=mat("flame", (0, 0, 0), emit=(1., .55, .15), estr=20.),
        bulb=mat("bulb", (0, 0, 0), emit=(1., .8, .5), estr=14.), ghost=mat("ghost", srgb("#cfe0ff"), rough=.4, emit=(.55, .7, 1.), estr=.9, alpha=.55), gold=mat("goldx", srgb("#d8a020"), rough=.3, metal=1.),
        marigold=mat("mari", srgb("#ff8a00"), rough=.6, noise=.3), photo=mat("photo", srgb("#8a8478"), rough=.6, noise=.4), sky=mat("sky6", (0, 0, 0), emit=(.03, .05, .14), estr=1.))
# ------------------------------------------------------------------ people
HUM = [dict(base="#b9794f", lip="#9a4f42", flush="#b85a3c", dark="#5a3222"), dict(base="#a8693f", lip="#8a4038", flush="#a84a30", dark="#4a2a1a"), dict(base="#c88a60", lip="#a05a50", flush="#c06a4a", dark="#6a3a28")]
PALE = dict(base="#9aa4ae", lip="#505864", flush="#7a8490", dark="#262a32")
def sari(d, m, w=2.2, fem=True):
    d.torso(m, w=w, hm=m); v, f = capsule(7.0, 2.4, 3.3, 24, 10); v[:, 1] *= -1; d.attach("LowerBack", v, f, m)
def bun(H): ball(.75, M["hairb"], (0, .95, .55), parent=H.off)
def tash(H, m=None):
    for sx in (-1, 1): o = ball(1., m or M["hairb"], (sx * .36, -1.06, -.24), (.4, .13, .11), H.off); o.rotation_euler = (0, sx * .35, 0)
def pigtails(H):
    for sx in (-1, 1): ball(1., M["hairb"], (sx * 1.15, .45, -.2), (.42, .42, .9), H.off); ball(.25, M["shirtr"], (sx * 1.1, .4, .55), parent=H.off)
def white_hair(H):
    for b in ((0, .2, .9, (1.0, 1.0, .5)), (0, .7, .2, (1.0, .6, .8))): ball(1., M["hairw"], b[:3], b[3], H.off)
def eyesglow(H, sc=.13):
    for sx in (-1, 1): ball(sc, M["eyeg"], (sx * .40, -.98, .02), parent=H.off)
def inhand(d, kind, side="Right"):
    v, f = sph(); b = side + "Hand"
    if kind == "phone": vv = v * (.55, .1, 1.0); vv[:, 1] += .4; d.attach(b, vv, f, M["screen"])
    elif kind == "lantern": vv, ff = capsule(1.2, .55, .55, 16, 8); vv[:, 1] += 1.2; d.attach(b, vv, ff, M["bulb"])
    elif kind == "bag": vv = v * (.9, 1.3, .5); vv[:, 1] += 1.6; d.attach(b, vv, f, M["shirtg"])
    elif kind == "stick": vv, ff = capsule(9., .22, .2, 12, 6); vv[:, 1] -= 3.; d.attach(b, vv, ff, M["wood"])
def P(kind):
    """kind -> dresser(d)"""
    def maa(d, sm="sari_r", rev=False, pal=0, black=False):
        sk = skinm(HUM[pal]); d.limbs(M[sm], sk, M[sm], sk, scale=.9, revfeet=rev); sari(d, M[sm]); H = d.head(HUM[pal] if not black else PALE, "maa", dict(fem=1., jaw=.92, smile=.35, W=1.1), seed=21, black=black); bun(H); return H
    def man(d, top="kurta", bot="pants", pal=1, seed=23, base=None, groom="boy"):
        sk = skinm(HUM[pal]); d.limbs(M[top], sk, M[bot], M["shoe"]); d.torso(M[top], hm=M[bot]); return d.head(HUM[pal], groom, base or dict(jaw=1.05), seed=seed)
    D = dict(
        girl=lambda d: (d.limbs(M["uni"], skinm(HUM[2]), M["skirt"], M["shoe"], scale=.85), d.torso(M["uni"], w=2.1, hm=M["skirt"]), pigtails(d.head(HUM[2], "maa", dict(fem=1., jaw=.85, W=1.05, smile=.4, up=.75), seed=31))),
        maa=lambda d: maa(d), maaR=lambda d: maa(d, "sari_r", pal=0), maaB=lambda d: maa(d, "sari_b", pal=0),
        chudail=lambda d: maa(d, rev=True), maaW=lambda d: maa(d, "white"), maaG=lambda d: maa(d, "sari_g"),
        papa=lambda d: tash(man(d, "shirtb", "pants", 1, 23, dict(jaw=1.12, W=1.1))), son=lambda d: man(d, "tee", "jeans", 2, 27, dict(jaw=1.0, smile=.6)),
        f1=lambda d: man(d, "shirtr", "jeans", 1, 33), f2=lambda d: man(d, "shirtg", "pants", 2, 35, dict(jaw=1.1)),
        owner=lambda d: tash(man(d, "vest", "kurta", 1, 41, dict(jaw=1.15, W=1.2, smile=.6))),
        dada=lambda d: (lambda H: (white_hair(H), tash(H, M["hairw"])))(man(d, "kurta", "kurta", 0, 45, dict(jaw=.95, gaunt=.5), None)),
        papaW=lambda d: tash(man(d, "white", "white", 1, 23, dict(jaw=1.12, W=1.1))), boy=lambda d: man(d, "tee", "jeans", 2, 47, dict(jaw=.85, W=1.0, up=.7)),
        boyN=lambda d: man(d, "shirtb", "shirtb", 2, 47, dict(jaw=.85, W=1.0, up=.7)), maaN=lambda d: maa(d, "sari_g"), pret=lambda d: maa(d, "white", black=True))
    return D[kind]
CL = dict(stand=("stand", 1, 900, .5), walk=("16_15", 60, 470, 1.), scared=("79_73", 150, 880, 1.), sit=("13_06", 600, 1300, .3), point=("13_27", 200, 4100, 1.),
          comb=("79_84", 150, 870, 1.), laugh=("79_70", 100, 760, 1.), creep=("77_29", 200, 2000, 1.), sad=("79_71", 150, 1070, 1.), hero=("54_16", 200, 3400, 1.), pull=("18_03", 50, 590, 1.))
KS = dict(girl=.22, boy=.22, boyN=.22)
def mk(name, kind, clip="stand", at=(0, 0), face=0., speed=1., phase=0., start=None, still=None, sway=.35, **o):
    f, c0, c1, sp = CL[clip]; d = Dancer(f, c0, c1, at[0], at[1], S=KS.get(kind, .30), speed=sp * speed, phase=phase, face=face, still=still, sway=sway, start=start)
    P(kind)(d); d.kind = kind; d.x0, d.y0 = at; d.o = o
    for p in o.get("props", ()): inhand(d, p)
    if o.get("glow") and getattr(d, "H", None) is not None: eyesglow(d.H)
    if o.get("noshadow"):
        for ob in bpy.context.scene.objects:
            if ob.type == "MESH" and (ob.parent is d.a or (ob.parent and ob.parent.parent is d.a) or ob.parent in getattr(d, "_eset", ())): ob.visible_shadow = False
    return d
# ------------------------------------------------------------------ sets
def sky(R, c=(.02, .03, .09)): bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (*c, 1)
def room(wm, W=11., Y=9., Hh=12.):
    box((-W - .5, -30, -.3), (W + .5, Y, 0), M["floor"]); box((-W, Y, 0), (W, Y + .5, Hh), wm); box((-W - .5, -30, 0), (-W, Y, Hh), wm); box((W, -30, 0), (W + .5, Y, Hh), wm); box((-W, -30, Hh), (W, Y, Hh + .3), M["wallo"])
def courtyard(R):
    sky(R); box((-40, -40, -.3), (40, 40, 0), M["mud"]); box((-30, 10, 0), (2, 10.6, 12), M["wallo"]); box((6.5, 10, 0), (30, 10.6, 12), M["wallo"]); box((2, 10, 9.6), (6.5, 10.6, 12), M["wallo"])
    box((1.5, 9.8, 0), (2, 10.7, 10), M["wood"]); box((6.5, 9.8, 0), (7, 10.7, 10), M["wood"]); box((1.5, 9.8, 9.5), (7, 10.7, 10), M["wood"])
    box((-1, 17.5, 0), (10, 18, 11.5), M["wallo"]); box((-1.5, 10.6, 0), (-1, 18, 11.5), M["wallo"]); box((10, 10.6, 0), (10.5, 18, 11.5), M["wallo"]); box((-1.5, 10.6, 11.5), (10.5, 18, 12), M["wood"]); box((1.5, 14.6, 0), (7.5, 16.6, 3.2), M["wood"]); R["fire"] = ball(.5, M["flame"], (4.2, 15.2, 3.5), (1, 1, .7)); ball(.8, M["steel"], (4.2, 15.2, 4.0), (1, 1, .6))
    R["kl"] = light("POINT", (6.5, 11.2, 8.5), 3200, (1., .55, .2), .4)
    box((-15, -6, 0), (-14.4, -5.4, 8.5), M["wood"]); box((-15, -.6, 0), (-14.4, 0, 8.5), M["wood"]); box((-15, -6, 8.5), (-14.4, 0, 9.1), M["wood"])
    v, f = sph(); rg = np.random.default_rng(4); pts = [(-13 + 3.4 * i, -3.2 + 2.6 * i) for i in range(7)]
    for i, (x, y) in enumerate(pts):
        a = math.atan2(9.6 - -3.2, 4.2 - -13); sx = -1 if i % 2 else 1; ox, oy = -math.sin(a) * .7 * sx, math.cos(a) * .7 * sx
        e = empty((x + ox, y + oy, .01)); e.rotation_euler = (0, 0, a - math.pi / 2 + math.pi)       # rotated 180: toes point back
        meshobj(v * (.55, .75, .04), f, M["print_"], None, e).location = (0, .55, 0); meshobj(v * (.45, .45, .04), f, M["print_"], None, e).location = (0, -.55, 0)
        for k in range(5): meshobj(v * (.14, .16, .04), f, M["print_"], None, e).location = (-.42 + .21 * k, 1.55 + .1 * math.sin(k), 0)
    R["moon"] = light("AREA", (-14, 30, 26), 16000, (.5, .65, 1.), 8., (0, 0, 0)); R["fill"] = light("AREA", (6, -18, 8), 5000, (.55, .65, 1.), 12., (0, 4, 2))
    R["pr"] = light("SPOT", (-4, 0, 14), 14000, (.75, .85, 1.), .6, (-3, 3, 0), spot=math.radians(40)); sky(R, (.05, .08, .2))
def car(x, y, a=0.):
    e = empty((x, y, 0)); e.rotation_euler = (0, 0, a); box((-4.5, -2, 1), (4.5, 2, 3.2), M["carp"], .4, e); box((-2.6, -1.8, 3.2), (2.2, 1.8, 5.2), M["carp"], .4, e)
    box((-2.5, -1.85, 3.4), (-.3, 1.85, 5.0), M["glass"], .1, e); box((.0, -1.85, 3.4), (2.1, 1.85, 5.0), M["glass"], .1, e)
    for sx in (-3, 3):
        for sy in (-2, 2): o = meshobj(*capsule(.8, 1.0, 1.0, 16, 8), M["black"], None, e); o.location = (sx, sy * 1.02, 1.0); o.rotation_euler = (math.pi / 2, 0, 0)
    for sy in (-1.3, 1.3): ball(.4, M["bulb"], (4.5, sy, 2.4), parent=e)
    return e
def dhaba(R):
    sky(R, (.015, .02, .06)); box((-60, -60, -.3), (60, 60, 0), mat("dirt", srgb("#4a3a2a"), rough=.85, noise=.5, bump=(4, .4, "noise")))
    box((-60, -26, .01), (60, -16, .03), M["road"])
    for i in range(-8, 9): box((i * 7 - 1.5, -21.2, .03), (i * 7 + 1.5, -20.8, .05), M["paint"])
    th = mat("thatch", srgb("#c8a040"), rough=.95, noise=.6, bump=(30, .8, "noise")); box((-8, 12, 0), (10, 18, 7), M["wallo"]); v, f = sph(); o = meshobj(np.c_[v[:, 0] * 12, v[:, 1] * 6, np.clip(v[:, 2], 0, 1) * 4 + 7], f, th, None); o.location = (1, 15, 0)
    for x in (-8, 10): box((x - .25, 5, 0), (x + .25, 5.5, 8), M["wood"])
    box((-8, 5, 8), (10, 13, 8.3), th)
    for i in range(21): u = i / 20; ball(.22, M["bulb"], (-8 + 18 * u, 5.2, 7.6 - 1.2 * math.sin(math.pi * u)))
    box((-3, 1.5, 0), (5, 4.5, 3.0), M["wood"], .05)                                   # table
    for x in (-1.6, 1.0, 3.6): ball(1., M["steel"], (x, 3, 3.05), (1.05, 1.05, .07)); ball(.32, M["marigold"], (x - .35, 3.1, 3.2), (1, 1, .5)); ball(.3, M["steel"], (x + .4, 3.3, 3.2), (1, 1, .55))
    for y in (-.6, 6.6): box((-3.5, y - .9, 1.6), (5.5, y + .9, 1.9), M["wood"])           # benches
    R["car"] = car(-17, -6, .25); R["lan"] = light("POINT", (1, 3, 6.5), 2600, (1., .62, .3), .5)
    R["moon"] = light("AREA", (20, 40, 30), 3000, (.5, .62, 1.), 10., (0, 0, 0)); R["fill"] = light("AREA", (-6, -20, 8), 700, (.45, .55, 1.), 10., (0, 4, 2))
def living(R):
    sky(R); room(M["wallg"]); box((-10.5, 8.6, 0), (-5.5, 9.2, 9), M["wood"]); R["door"] = light("AREA", (-8, 11, 4), 0., (1., .8, .55), 4., (-8, 0, 3))
    box((-2, 3, 0), (8, 6, 2.6), M["cush"], .3); box((-2, 5.2, 2.6), (8, 6.2, 5.6), M["cush"], .3); box((-2.6, 3, 0), (-2, 6.2, 4), M["cush"], .3); box((8, 3, 0), (8.6, 6.2, 4), M["cush"], .3)
    box((-9.5, 3, 0), (-6.5, 6, 2.4), M["wood"]); ball(.7, M["bulb"], (-8, 4.5, 3.4)); R["lamp"] = light("POINT", (-8, 4.5, 4.2), 900, (1., .7, .4), .6)
    R["fill"] = light("AREA", (4, -14, 9), 1200, (.45, .6, 1.), 10., (3, 4, 2)); R["tv"] = light("AREA", (3, -6, 3), 500, (.5, .7, 1.), 3., (3, 4, 3))
def gate(R):
    sky(R, (.03, .04, .08)); box((-60, -60, -.3), (60, 60, 0), M["road"])
    st = mat("pillar", srgb("#b8b0a0"), rough=.8, noise=.3); box((-12, 4, 0), (-9, 7, 12), st); box((9, 4, 0), (12, 7, 12), st)
    for i in range(18): x = -9 + i; box((x - .08, 5.4, 0), (x + .08, 5.6, 9), mat("irong", (.03, .03, .035), rough=.4, metal=.8)).visible_shadow = False
    box((-9, 5.4, 8.6), (9, 5.6, 9), mat("irong2", (.03, .03, .035), rough=.4, metal=.8)).visible_shadow = False; box((-26, 18, 0), (26, 24, 16), mat("school", srgb("#d8a860"), rough=.9, noise=.3))
    for i in range(6):
        for j in range(2): box((-20 + 7.4 * i, 17.9, 4 + 6 * j), (-17 + 7.4 * i, 18, 7.5 + 6 * j), mat("win%d" % (i + 6 * j), (0, 0, 0), emit=(1., .85, .5), estr=.8 if (i + j) % 3 else 0.))
    R["lamp"] = light("SPOT", (0, -6, 16), 9000, (1., .82, .55), .5, (0, 1, 0), spot=math.radians(50)); R["fill"] = light("AREA", (6, -18, 7), 600, (.45, .6, 1.), 10., (0, 3, 3))
    R["flash"] = light("SUN", (0, 0, 0), 0., (.8, .85, 1.), .02, None); R["flash"].location = (-3, 16, 26); aim(R["flash"], (0, -2, 0))
    rn = np.random.default_rng(9); R["rain"] = [box((-.02, -.02, 0), (.02, .02, 1.6), mat("rain", (0, 0, 0), emit=(.7, .8, 1.), estr=1.2)) for _ in range(150)]
    R["rp"] = [(rn.uniform(-14, 14), rn.uniform(-12, 10), rn.uniform(0, 18)) for _ in range(150)]
def room2(R, wm="wallp"):
    sky(R); room(M[wm]); box((-3, 8.7, 6), (3, 9.0, 11), M["wood"], .1); box((-2.6, 8.6, 6.4), (2.6, 8.7, 10.6), M["photo"])
    for i in range(24): a = i / 23 * math.pi; ball(.28, M["marigold"], (2.9 * math.cos(a), 8.5, 6.6 + 1.8 * math.sin(a) - 1.8))
    ball(.3, M["flame"], (0, 7.8, 4.2)); R["diya"] = light("POINT", (0, 7.6, 5), 700, (1., .6, .25), .3); box((-1.4, 7.4, 3.6), (1.4, 8.6, 4.0), M["wood"])
    R["fill"] = light("AREA", (4, -14, 9), 900, (.45, .55, 1.), 10., (0, 4, 2)); R["win"] = light("AREA", (10, 2, 8), 1200, (.5, .65, 1.), 4., (0, 2, 3))
def rocker(x, y, a=0.):
    e = empty((x, y, 0)); e.rotation_euler = (0, 0, a); w = M["wood"]; box((-1.8, -1.6, 1.6), (1.8, 1.6, 2.0), w, .1, e); box((-1.8, 1.3, 2.0), (1.8, 1.7, 6.0), w, .1, e)
    for sx in (-1.7, 1.7):
        box((sx - .15, -1.5, 0), (sx + .15, -1.2, 1.6), w, 0, e); box((sx - .15, 1.2, 0), (sx + .15, 1.5, 1.6), w, 0, e)
        o = meshobj(*capsule(4.2, .18, .18, 10, 6), w, None, e); o.location = (sx, -2.1, .2); o.rotation_euler = (-math.pi / 2, 0, 0)
    return e
def bedroom6(R):
    sky(R); room(M["wallg"]); box((-8, -1, 0), (6, 8.5, 2.4), M["wood"]); box((-8, -1, 2.4), (6, 8.5, 3.0), M["quilt"], .3); box((-8, 7.8, 2.4), (6, 8.6, 6), M["wood"])
    box((10.9, -2, 3), (11.0, 4, 10), mat("winglow", (0, 0, 0), emit=(.25, .4, .9), estr=2.2))            # moonlit window pane
    for i in range(5): z = 3.3 + i * 1.6; box((10.1, -2, z), (10.25, 4, z + .15), M["black"])
    for y in (-2.1, 4.0): box((10.0, y - .15, 3), (10.3, y + .15, 10), M["black"])
    R["moon"] = light("AREA", (10.0, 1, 7.5), 2200, (.5, .65, 1.), 4., (-2, 3, 2.5))
    R["fill"] = light("AREA", (-2, -14, 9), 1100, (.45, .55, 1.), 10., (0, 4, 2))
def lanternroom(R):
    """Pause game: a dark village room, an open window on the back wall, a lantern swinging from the ceiling."""
    sky(R, (.004, .006, .015)); wm = M["wallo"]; Y, Hh = 9., 12.
    box((-12, -30, -.3), (12, Y, 0), M["floor"]); box((-11.5, -30, 0), (-11, Y, Hh), wm); box((11, -30, 0), (11.5, Y, Hh), wm); box((-11, -30, Hh), (11, Y, Hh + .3), M["wood"])
    WX0, WX1, WZ0, WZ1 = 2.6, 7.4, 3.2, 8.4
    box((-11, Y, 0), (WX0, Y + .6, Hh), wm); box((WX1, Y, 0), (11, Y + .6, Hh), wm); box((WX0, Y, 0), (WX1, Y + .6, WZ0), wm); box((WX0, Y, WZ1), (WX1, Y + .6, Hh), wm)
    for x in (WX0, WX1): box((x - .2, Y - .1, WZ0 - .2), (x + .2, Y + .7, WZ1 + .2), M["wood"])
    for z in (WZ0, WZ1): box((WX0 - .2, Y - .1, z - .2), (WX1 + .2, Y + .7, z + .2), M["wood"])
    for i in range(1, 4): x = WX0 + (WX1 - WX0) * i / 4; box((x - .07, Y + .2, WZ0), (x + .07, Y + .35, WZ1), mat("bar%d" % i, (.02, .02, .02), rough=.4, metal=.7))
    box((-30, 22, -5), (30, 23, 30), mat("night", (0, 0, 0), emit=(.05, .08, .2), estr=1.))                   # night sky behind the window
    box((-30, 9.6, -.3), (30, 40, 0), M["mud"])
    box((-9.5, -1, 0), (-1.5, 3.5, 2.0), M["wood"], .05); box((-9.3, -.8, 2.0), (-1.7, 3.3, 2.35), M["quilt"], .2)   # charpai
    box((-10.6, 6.5, 0), (-7.6, 8.8, 4.5), M["wood"]); ball(.9, M["steel"], (-9.1, 7.6, 4.9), (1, 1, .7))          # shelf, pot
    piv = empty((-1.0, 4.0, Hh)); R["piv"] = piv; Lr = 5.2
    o = meshobj(*capsule(Lr, .06, .06, 8, 4), mat("rope", srgb("#8a6a3a"), rough=.9), None, piv); o.location = (0, 0, -Lr / 2)
    box((-.45, -.45, -Lr - .1), (.45, .45, -Lr + .05), M["steel"], .05, piv); ball(.42, M["bulb"], (0, 0, -Lr - .75), (1, 1, 1.3), piv); box((-.5, -.5, -Lr - 1.6), (.5, .5, -Lr - 1.45), M["steel"], .05, piv)
    for sx in (-1, 1):
        for sy in (-1, 1): box((sx * .45 - .04, sy * .45 - .04, -Lr - 1.5), (sx * .45 + .04, sy * .45 + .04, -Lr - .1), M["steel"], 0, piv)
    R["lan"] = light("POINT", (0, -.2, -Lr - .75), 2600, (1., .58, .25), .35, None, piv)
    R["fill"] = light("AREA", (-2, -16, 9), 700, (.45, .55, 1.), 10., (0, 4, 3)); R["moon"] = light("AREA", (5, 20, 10), 1400, (.5, .65, 1.), 6., (5, 9, 5))
SETS = dict(p1=lanternroom, r1=courtyard, r2=dhaba, r3=living, r4=gate, r5=room2, r6=bedroom6)
# ------------------------------------------------------------------ faces
def face(d, t, m):
    H = getattr(d, "H", None)
    if H is None or not m: return
    if m == "shock": H.turn(yaw=.1 * math.sin(t * 7), pitch=.05); H.face(up=1.1, lo=.8, brow=1., knit=-.4, open=.45, smile=-.3)
    elif m == "fear": H.turn(yaw=.2 * math.sin(t * 2.3), pitch=.08); H.look(.3 * math.sin(t * 1.9), 0); H.face(up=.95, brow=.8, knit=-.5, open=.15, smile=-.2)
    elif m == "smile": H.turn(yaw=0, pitch=0); H.look(0, 0); H.face(up=.7, smile=.9, open=.05, brow=.1)
    elif m == "stare": H.turn(yaw=0, pitch=.04); H.look(0, 0); H.face(up=1.15, lo=.9, smile=.95, open=.0, brow=.0)
    elif m == "talk": H.turn(yaw=.1 * math.sin(t), pitch=.0); H.face(up=.65, smile=.3, open=round(.12 + .2 * abs(math.sin(t * 11)), 2))
    elif m == "grim": H.turn(yaw=0, pitch=.12); H.face(up=.5, brow=-.3, knit=.5, smile=.5, open=.1)
    elif m == "sad": H.turn(yaw=0, pitch=.2); H.face(up=.55, brow=.7, knit=-.4, smile=-.3)
    elif m == "whisper": H.turn(yaw=.3, pitch=.05); H.face(up=.9, brow=.8, knit=-.6, open=.15, smile=-.2)
    elif m == "grin": H.turn(yaw=0, pitch=-.05); H.face(up=1.0, smile=1., open=.35, brow=-.3)
# ------------------------------------------------------------------ shot factory
def shot(t0, t1, cam, cast, anim=None, props=None, noblink=()):
    def b():
        mats6(); R = {}; SETS[REEL](R)
        if props: props(R)
        C = {n: mk(n, **dict(kw)) for n, kw in cast.items()}
        for n, kw in cast.items():
            if kw.get("noshadow"):
                for ob in bpy.context.scene.objects:
                    p = ob
                    while p is not None and p is not C[n].a: p = p.parent
                    if p is C[n].a and ob.type == "MESH": ob.visible_shadow = False
        def an(t):
            u = t - t0
            for n, d in C.items():
                o = d.o; p = o.get("path"); dx, dy = (p(u) if callable(p) else (p[0] * u, p[1] * u)) if p else (0, 0)
                d.x, d.y = d.x0 + dx, d.y0 + dy; ln = o.get("lean", 0.); ln = ln(u) if callable(ln) else ln; yw = o.get("yaw", 0.); yw = yw(u) if callable(yw) else yw
                d.at(t, extra_yaw=yw, lean=ln); z = o.get("z", 0.); d.a.location.z = z(u) if callable(z) else z
                face(d, t, o.get("mood")); hy = o.get("hy")
                if hy is not None and d.H is not None: d.H.turn(yaw=hy(u) if callable(hy) else hy, pitch=o.get("hp", 0.))
            if anim: anim(R, C, t, u)
            cam(C, t, SS(t0, t1, t))
        return an
    return b
SH = []
def add(n, t0, t1, cam, cast, **k): SH.append((n, round(t0, 3), round(t1, 3), shot(t0, t1, cam, cast, **k)))
def FX(p0, p1, q0, q1, lens=40, amp=.02, f=2.4): return fixed(p0, p1, q0, q1, lens, f, amp)
def fireflick(R, C, t, u):
    if "kl" in R: R["kl"].data.energy = 3200 * (.85 + .15 * nz(t, 3, 5))
def recolor(C, who, m, keep=("eyeg",)):
    d = C.get(who)
    if d is None or getattr(d, "_rc", False): return
    for ob in bpy.context.scene.objects:
        q = ob
        while q is not None and q is not d.a: q = q.parent
        if q is d.a and ob.type == "MESH" and ob.data.materials and not ob.data.materials[0].name.startswith(keep): ob.data.materials[0] = M[m]
    d._rc = True
def L(i, k=0): return TL[REEL][i][k]
# ================================================================== P1  pause game: लालटेन खिड़की पर आए तब पॉज़ करो
TP, TH = 2.4, .55          # swing period (3 swings = one 7.2 s loop), max angle
def swing(t): return TH * math.sin(2 * math.pi * t / TP)
if REEL == "p1":
    GIRL = dict(kind="girl", clip="scared", still=420, at=(-1.75, -7.6), face=-.9, sway=0.)
    def lan(R, C, t, u, reveal=False):
        th = swing(t); R["piv"].rotation_euler = (0, -th, 0); R["lan"].data.energy = 2600
        g = C.get("girl")
        if g is not None and g.H is not None: g.H.turn(yaw=.35 + .25 * th, pitch=-.12); g.H.look(.35 + .3 * th, .15); g.H.face(up=1.05, lo=.8, brow=.9, knit=-.5, open=.28, smile=-.35)
        if reveal and "rv" in R: R["rv"].data.energy = 6000
    def rvlight(R): R["rv"] = light("SPOT", (4.6, 5.0, 6.8), 0., (1., .7, .45), .3, (5, 11.4, 5.8), spot=math.radians(30))
    CAMG = FX((0.6, -10.5, 5.0), (0.6, -10.5, 5.0), (1.0, 6, 5.6), (1.0, 6, 5.6), 25, amp=0., f=None)
    add("g", 0, TP - 1 / 30, CAMG, {}, anim=lan)
    add("gxd", TP / 4 - 1 / 30, TP / 4 + 1 / 30, FX((5, 2, 6), (5, 2, 6), (5, 10.8, 6), (5, 10.8, 6), 35, amp=0., f=None), {"pret": dict(kind="pret", at=(5.6, 10.4), face=0., z=-1.3, mood="grin", glow=True, sway=0., still=200)}, props=rvlight, anim=lambda R, C, t, u: lan(R, C, t, u, True))
    add("gx", TP / 4 - 1 / 30, TP / 4 + 1 / 30, CAMG, {"pret": dict(kind="pret", at=(5.6, 10.4), face=0., z=-1.3, mood="grin", glow=True, sway=0., still=200)}, props=rvlight, anim=lambda R, C, t, u: lan(R, C, t, u, True))
# ================================================================== R1  माँ के उल्टे पैर
if REEL == "r1":            # timed to the ElevenLabs (Niraj) narration, 30 Dec; hook = the girl's shock on frame 1
    KMAA = dict(kind="chudail", at=(4.2, 13.4), face=math.pi, mood="grin")
    GL = dict(kind="girl", props=("lantern",))
    add("a1", 0, 1.3, onhead("girl", (5.0, 4.4), .3, .05, 55, 1.6), {"girl": dict(GL, at=(-6, -4), mood="shock")}, anim=fireflick)
    add("a2", 1.3, 2.5, FX((-7.7, -6.6, 3.2), (-7.4, -6.0, 2.6), (-6.2, .2, 0), (-6.2, .2, 0), 50), {}, anim=fireflick)
    add("a3", 2.5, 3.6, FX((-11, -7, 9), (-6, -2, 9), (-6, .5, 0), (-1.5, 4.5, 0), 34), {}, anim=fireflick)
    add("a4", 3.6, 5.2, FX((-2.6, 1.2, 1.4), (-2.2, 1.8, 1.0), (-1.0, 4.3, 0), (-1.0, 4.3, 0), 45), {}, anim=fireflick)
    add("a5", 5.2, 7.0, FX((-4, -18, 5), (-2, -15, 5), (-4, 1, 4), (-2, 3, 4), 34), {"girl": dict(GL, clip="walk", at=(-9, -3), speed=.6, face=math.atan2(6.4, -6.0) - math.pi, path=(1.9, 1.5), mood="fear")}, anim=fireflick)
    add("a6", 7.0, 8.6, FX((-12.4, -5.4, 4.6), (-11.8, -4.6, 4.0), (-9.6, -.6, 0), (-9.6, -.6, 0), 40), {}, anim=fireflick)
    add("a7", 8.6, 10.5, onhead("girl", (5.5, 4.6), -.8, .1, 52), {"girl": dict(GL, at=(0, 3), mood="fear", hy=lambda u: -1.2 * SS(.3, .8, u))}, anim=fireflick)
    add("a8", 10.5, 12.8, FX((-1, -6, 5), (0, -3, 5), (4, 12, 4), (4, 12, 4.5), 38), {"girl": dict(GL, at=(-1.5, 2), face=math.pi + .4), "maa": KMAA}, anim=fireflick)
    add("a9", 12.8, 15.6, FX((5.5, 1, 6.5), (5, 3.5, 6.5), (4.2, 13.4, 4.8), (4.2, 13.4, 5.0), 40), {"maa": dict(KMAA, mood=None)}, anim=fireflick)
    add("a10", 15.6, 17.7, FX((-8, -14, 4.6), (-8.5, -12, 4.6), (-14, -3, 4.5), (-12.5, -3, 4.5), 40), {"maa2": dict(kind="maa", clip="walk", at=(-16, -3), face=math.pi / 2 + .3, path=(2.2, .5), props=("bag",), mood="talk")}, anim=fireflick)
    add("a11", 17.7, 19.6, onhead("girl", (5, 4.2), .3, .05, 58, 1.6), {"girl": dict(GL, at=(0, 3), mood="shock", hy=lambda u: 1.0 - 1.0 * SS(.2, .9, u))}, anim=fireflick)
    add("a12", 19.6, 21.2, onhead("maa2", (5.5, 4.6), .8, .05, 52, 1.8), {"maa2": dict(kind="maa", at=(-12.5, -3), face=.35, props=("bag",), mood="talk")}, anim=fireflick)
    add("a13", 21.2, 22.7, onhead("maa", (6.5, 4.8), 0, .1, 50, 1.8), {"maa": dict(KMAA, glow=True, hy=lambda u: 3.1 * SS(.1, 1.0, u), hp=-.05)}, anim=fireflick)
    add("a14", 22.7, 24.8, FX((4.6, 9.0, 1.0), (4.5, 9.6, .8), (4.2, 13.2, .4), (4.2, 13.2, .5), 32), {"maa": dict(KMAA, glow=True)}, anim=fireflick)
# ================================================================== R2  हाईवे का ढाबा
if REEL == "r2":
    OW = dict(kind="owner", at=(1, 7.8), face=math.pi, mood="grim"); F1 = dict(kind="f1", clip="sit", at=(-1.5, 0), face=0., mood="talk"); F2 = dict(kind="f2", clip="sit", at=(2.5, 0), face=0.)
    def headl(R, C, t, u): R["lan"].data.energy = 2600 * (.9 + .1 * nz(t, 2, 4))
    add("b1", 0, 1.5, onhead("owner", (5, 4.4), .4, 0, 55, 1.6), {"owner": dict(OW, face=math.pi + 3.14, mood="grim")}, anim=headl)
    add("b2", 1.5, 3.1, FX((-30, -40, 9), (-26, -36, 8), (-4, 6, 3), (-4, 6, 3), 30), {}, anim=lambda R, C, t, u: (headl(R, C, t, u), setattr(R["car"], "location", (-17 - 18 * (1 - SS(0, 1.4, u)), -6 - 6 * (1 - SS(0, 1.4, u)), 0))))
    add("b3", 3.1, 4.7, FX((1, -12, 5.5), (1, -10.5, 5.3), (1, 1, 3.5), (1, 1, 3.5), 38), {"f1": F1, "f2": F2}, anim=headl)
    add("b4", 4.7, 6.4, FX((-6, -5, 6), (-5, -4, 6), (1.5, 5, 3.5), (1.5, 5, 3.5), 38), {"owner": dict(OW, clip="point", phase=12.), "f1": F1, "f2": F2}, anim=headl)
    add("b5", 6.4, 8.2, FX((1, 2.9, 12), (1, 2.95, 10.5), (1, 3, 3), (1, 3, 3), 34), {}, anim=headl)
    add("b6", 8.2, 9.8, onhead("f1", (5.5, 4.8), -.6, 0, 52), {"f1": dict(F1, mood="fear", hy=lambda u: .5 * math.sin(u * 3))}, anim=headl)
    add("b7", 9.8, 11.8, onhead("f1", (6.5, 6), .7, 0, 50), {"f1": dict(F1, mood="talk"), "owner": OW}, anim=headl)
    add("b8", 11.8, 13.6, onhead("owner", (5.5, 4.8), .5, 0, 56), {"owner": dict(OW, mood="grim", hy=lambda u: .9 * SS(.2, .9, u))}, anim=headl)
    add("b9", 13.6, 15.2, FX((-8, -2, 5), (-9, -3, 5), (-17, -6, 3.5), (-17, -6, 3.8), 40), {}, anim=headl, props=lambda R: None)
    add("b10", 15.2, 17.0, FX((-12, -4.5, 4.6), (-14.5, -5.4, 4.4), (-17.6, -6.1, 4.2), (-17.6, -6.1, 4.2), 45), {"ghost": dict(kind="maaW", at=(-17.9, -6.2), face=-.6, z=-.8, glow=True, mood="stare")}, anim=headl)
    add("b11", 17.0, 18.6, FX((1, -12, 5), (1, -11, 5), (1, 1, 4), (1, 1, 4), 38), {"f1": dict(F1, mood="shock", hy=lambda u: 1.4 * SS(.1, .6, u)), "f2": dict(F2, mood="shock", hy=lambda u: 1.4 * SS(.15, .65, u))}, anim=headl)
    add("b12", 18.6, 20.6, FX((-14.6, -5.0, 4.5), (-15.4, -5.4, 4.3), (-17.6, -6.1, 4.4), (-17.6, -6.1, 4.4), 55), {"ghost": dict(kind="maaW", at=(-17.9, -6.2), face=-.6, z=-.8, glow=True, mood="grin")}, anim=headl)
# ================================================================== R3  बेटा हॉस्टल में
if REEL == "r3":            # timed to the ElevenLabs narration; hook = the son's unblinking stare
    SON = dict(kind="son", clip="sit", at=(4.5, 4.2), face=0., mood="stare"); PAPA = dict(kind="papa", clip="sit", at=(0, 4.2), face=0.)
    def flick(R, C, t, u): R["lamp"].data.energy = 900 * (1 - .8 * max(0, nz(t, 7, 9)) ** 3)
    PH = dict(PAPA, clip="point", still=1500, props=("phone",))
    add("c1", 0, 1.4, onhead("son", (4.6, 4.0), 0, 0, 60, 1.6), {"son": dict(SON, hy=0., hp=-.14)}, anim=flick)
    add("c2", 1.4, 3.0, FX((-2, -8, 5), (-2.5, -7, 5), (-8, 8, 4.5), (-7, 6, 4.5), 38), {"son": dict(kind="son", clip="walk", at=(-8, 8.6), face=math.pi * .9, path=(.6, -2.6), mood="smile")}, anim=lambda R, C, t, u: R["door"].data.__setattr__("energy", 3000 * (1 - SS(1.0, 1.6, u))))
    add("c3", 3.0, 4.3, onhead("papa", (6, 5.5), .5, 0, 52), {"papa": dict(PAPA, mood="smile")}, anim=flick)
    add("c4", 4.3, 6.0, FX((2, -10, 5), (2, -9, 5), (2.2, 4, 3.6), (2.2, 4, 3.6), 36), {"papa": dict(PAPA, mood="smile"), "son": SON}, anim=flick)
    add("c5", 6.0, 8.0, onbone("papa", "RightHand", (4, 3.4), .5, .5, 50, 1.8), {"papa": dict(PH, mood="fear")}, anim=flick)
    add("c6", 8.0, 9.9, onhead("papa", (5, 4.4), -.5, 0, 55), {"papa": dict(PH, mood="fear")}, anim=flick)
    add("c7", 9.9, 11.6, onhead("papa", (4.8, 4.0), .6, 0, 58, 1.6), {"papa": dict(PAPA, clip="comb", still=480, props=("phone",), mood="shock")}, anim=flick)
    add("c8", 11.6, 13.5, onhead("papa", (6.5, 5.6), -.9, .1, 50), {"papa": dict(PH, mood="fear")}, anim=flick)
    add("c9", 13.5, 15.2, onhead("papa", (4.5, 4.0), 0, 0, 62, 1.6), {"papa": dict(PAPA, clip="comb", still=480, props=("phone",), mood="shock")}, anim=flick)
    add("c10", 15.2, 17.8, FX((-3, -4, 5), (-2, -3, 5), (2.5, 4.2, 4.5), (3.5, 4.2, 4.8), 40), {"papa": dict(PAPA, clip="comb", still=480, props=("phone",), mood="shock", hy=lambda u: .8 * SS(.3, 1.4, u)), "son": SON}, anim=flick)
    add("c11", 17.8, 19.9, onhead("son", (7, 6), -2.5, 0, 50), {"son": dict(SON, hy=-.6)}, anim=flick)
    add("c12", 19.9, 21.8, onhead("son", (3.4, 2.6), 0, .05, 70, 1.4), {"son": dict(SON, hy=0., hp=-.12)}, anim=flick)
    add("c13", 21.8, 24.6, onhead("son", (4.6, 4.0), 0, 0, 60, 1.6), {"son": dict(SON, mood="grin", glow=True, hy=lambda u: .5 * SS(0, 1.5, u))}, anim=flick)
# ================================================================== R4  दो माँ
if REEL == "r4":            # timed to the ElevenLabs narration; hook = the two identical mothers on frame 1
    A_ = dict(kind="maaR", at=(-3, 2), face=.2, mood="smile"); B_ = dict(kind="maaB", at=(3, 2), face=-.2, mood="smile", noshadow=True); G_ = dict(kind="girl", at=(0, -2), face=math.pi, props=("bag",))
    def rain(R, C, t, u):
        for o, (x, y, z) in zip(R["rain"], R["rp"]): o.location = (x, y, (z - t * 26) % 18)
        if "flash" in R: R["flash"].data.energy = 14. * max(math.exp(-((t - 10.8) / .08) ** 2), math.exp(-((t - 11.15) / .06) ** 2))
    LIT = lambda R, C, t, u: (rain(R, C, t, u), R["flash"].data.__setattr__("energy", 10.))
    add("d1", 0, 1.6, FX((0, -5.8, 6.0), (0, -5.2, 6.0), (0, 2, 6.0), (0, 2, 6.0), 32, f=2.0), {"A": dict(A_, at=(-1.5, 2)), "B": dict(B_, at=(1.5, 2))}, anim=rain)
    add("d2", 1.6, 3.6, FX((-4, -26, 7), (-2, -22, 6.5), (0, 3, 5), (0, 3, 5), 30), {"A": A_, "B": B_, "girl": G_}, anim=rain)
    add("d3", 3.6, 4.9, onhead("girl", (5, 4.4), .3, .4, 50), {"girl": dict(G_, face=0., mood="fear", hy=lambda u: .6 * math.sin(u * 2))}, anim=rain)
    add("d4", 4.9, 6.3, onhead("A", (5.5, 4.8), .4, 0, 55), {"A": A_}, anim=rain)
    add("d5", 6.3, 7.4, onhead("B", (5.5, 4.8), -.4, 0, 55), {"B": B_}, anim=rain)
    add("d6", 7.4, 9.3, FX((0, -6, 3), (0, -5, 3), (0, 1, 4), (0, 1, 4), 30), {"A": dict(A_, clip="hero", still=240), "B": dict(B_, clip="hero", still=240), "girl": G_}, anim=rain)
    add("d6b", 9.3, 10.6, onhead("girl", (4.6, 4.0), -.4, .3, 54), {"girl": dict(G_, face=0., mood="fear", hy=-.4)}, anim=rain)
    add("d7", 10.6, 12.3, FX((0, -22, 8), (0, -20, 8), (0, 2, 2), (0, 2, 2), 32), {"A": A_, "B": B_, "girl": G_}, anim=rain)
    add("d8", 12.3, 13.6, FX((0, -11, 11), (0, -10, 10), (0, -.5, 0), (0, -.5, 0), 30), {"A": A_, "B": B_}, anim=LIT)
    add("d8b", 13.6, 14.8, FX((-1, -7.5, 6.5), (-1, -7, 6.0), (-1.5, -1, 0), (-1.5, -1, 0), 32), {"A": A_, "B": B_}, anim=LIT)
    add("d9", 14.8, 16.4, onhead("girl", (4.5, 3.8), 0, .3, 60, 1.6), {"girl": dict(G_, face=0., mood="shock")}, anim=rain)
    add("d10", 16.4, 18.0, onhead("B", (5, 4.2), 0, 0, 58, 1.6), {"B": dict(B_, mood="stare")}, anim=rain)
    add("d11", 18.0, 19.4, FX((0, -14, 6), (0, -13, 6), (0, 2, 5), (0, 2, 5), 34), {"A": A_, "B": B_}, anim=rain)
    add("d12", 19.4, 22.0, FX((0, -16, 5), (0, -14, 5), (0, 1, 4.5), (0, 1, 4.5), 34), {"A": A_, "B": B_, "girl": dict(G_, at=(0, -1))}, anim=rain)
# ================================================================== R5  तेरह दिन
if REEL == "r5":
    def chair(R): R["chair"] = rocker(5, 3, -.5)
    DADA = dict(kind="dada", clip="sit", at=(5, 3.2), face=-.5, mood="smile", glow=False); BOY = dict(kind="boyN", at=(-3, -2), face=-.3)
    def ghosty(R, C, t, u):
        R["diya"].data.energy = 700 * (.85 + .15 * nz(t, 1, 6))
        recolor(C, "dada", "ghost", keep=("eyeg", "hairw"))
    def rock(R, C, t, u, amp=.12): R["chair"].rotation_euler = (amp * math.sin(t * 3.2), 0, -.5)
    # timed to the ElevenLabs narration (31 Dec)
    THING = dict(kind="dada", clip="sit", at=(5, 3.2), face=-.5, glow=True, mood="grin")
    FAM = {"maa": dict(kind="maaW", clip="sit", at=(-5, 3), mood="sad"), "papa": dict(kind="papaW", clip="sit", at=(-1, 3), mood="sad")}
    add("e1", 0, 1.4, onhead("dada", (5.5, 4.8), 0, 0, 52, 1.6), {"dada": dict(DADA, mood="stare")}, props=chair, anim=ghosty)
    add("e2", 1.4, 2.9, FX((0, 2, 8.6), (0, 3.5, 8.6), (0, 9, 8.6), (0, 9, 8.6), 40), {}, props=chair, anim=ghosty)
    add("e3", 2.9, 4.4, FX((-4, -14, 5), (-3, -12, 5), (-3, 2, 3), (-3, 2, 3), 36), dict(FAM), props=chair, anim=ghosty)
    add("e4", 4.4, 5.9, FX((-6, -12, 5.5), (-5, -11, 5.5), (2, 3, 3.5), (2, 3, 3.5), 34), dict(FAM, dada=DADA), props=chair, anim=ghosty)
    add("e5", 5.9, 7.4, onhead("boy", (4.5, 4.0), .3, .2, 52), {"boy": dict(BOY, mood="fear")}, props=chair, anim=ghosty)
    add("e6", 7.4, 9.0, onhead("dada", (6, 5.2), -.6, 0, 50), {"dada": dict(DADA, clip="point", phase=7.0)}, props=chair, anim=ghosty)
    add("e6b", 9.0, 10.6, onhead("dada", (4.8, 4.4), .3, 0, 56, 1.6), {"dada": DADA}, props=chair, anim=ghosty)
    add("e7", 10.6, 12.1, onhead("boy", (4.2, 3.8), -.3, .1, 58, 1.6), {"boy": dict(BOY, mood="shock")}, props=chair, anim=ghosty)
    add("e8", 12.1, 13.8, FX((-8, -10, 5), (-7, -9, 5), (1, 1, 4), (0, 0, 4), 36), {"dada": dict(DADA, clip="walk", speed=.5, at=(4, 2.5), face=-2.2, path=(-1.6, -1.2)), "boy": BOY}, props=chair, anim=ghosty)
    add("e9", 13.8, 15.2, FX((-.5, -9, 5), (-.5, -8, 5), (-2.2, -1.4, 4.6), (-2.2, -1.4, 4.6), 45), {"dada": dict(DADA, clip="stand", at=(-1.6, -1.0), face=-2.0, lean=(.35, 0), mood="whisper"), "boy": BOY}, props=chair, anim=ghosty)
    add("e10", 15.2, 17.2, onhead("boy", (4.0, 3.5), 0, .1, 62, 1.6), {"boy": dict(BOY, mood="shock")}, props=chair, anim=ghosty)
    add("e11", 17.2, 18.6, FX((0, -6, 5), (.5, -5, 5), (5, 3, 3), (5, 3, 3), 40), {}, props=chair, anim=ghosty)
    add("e11b", 18.6, 19.7, onhead("boy", (4.5, 4.0), -.4, .2, 55), {"boy": dict(BOY, mood="fear", hy=.6)}, props=chair, anim=ghosty)
    add("e12", 19.7, 21.4, FX((1, -5, 5), (2, -3, 5), (5, 3, 3), (5, 3, 3.2), 42), {}, props=chair, anim=lambda R, C, t, u: (ghosty(R, C, t, u), rock(R, C, t, u)))
    add("e13", 21.4, 23.2, FX((2, -3, 5), (3, -1, 5), (5, 3, 4), (5, 3, 4.5), 45), {"thing": dict(THING, z=lambda u: -3 + 3 * SS(.2, 1.4, u))}, props=chair, anim=lambda R, C, t, u: (rock(R, C, t, u, .2), recolor(C, "thing", "black")))
    add("e14", 23.2, 25.2, onhead("thing", (5.0, 4.6), 0, 0, 55, 1.6), {"thing": THING}, props=chair, anim=lambda R, C, t, u: (rock(R, C, t, u, .2), recolor(C, "thing", "black")))
# ================================================================== R6  नाम लेकर बुलाए
if REEL == "r6":
    BOY = dict(kind="boyN", clip="sit", at=(-3.0, 3.4), z=1.0, face=0.); MAA = dict(kind="maaN", clip="sit", at=(1.0, 3.6), z=1.0, face=0.)
    SIL = dict(kind="maaN", at=(10.6, 1), face=-math.pi / 2, glow=True)
    def sil(R, C, t, u): recolor(C, "sil", "black")
    # timed to the ElevenLabs narration (31 Dec)
    UNDER = dict(kind="maaN", at=(-1, -3.5), face=0., glow=True, mood="grin")
    add("f1", 0, 1.5, FX((3.5, -3.5, 6.5), (4.5, -2.5, 6.5), (10.6, 1, 6.2), (10.6, 1, 6.2), 42), {"sil": SIL}, anim=sil)
    add("f2", 1.5, 3.3, FX((-3.5, -1.5, 9), (-3.5, -.5, 9), (-3.5, 4.5, 3.8), (-3.5, 4.5, 3.8), 45), {"boy": dict(BOY, mood="fear"), "maa": MAA}, anim=sil)
    add("f3", 3.3, 4.8, FX((0, -6, 6), (2, -5, 6), (11, 1, 6.5), (11, 1, 6.5), 38), {"sil": SIL, "boy": BOY, "maa": MAA}, anim=sil)
    add("f5", 4.8, 6.4, FX((8, -2, 6), (8.5, -1, 6), (13, 1, 6.2), (13, 1, 6.2), 50), {"sil": dict(SIL, clip="point", phase=3.)}, anim=sil)
    add("f4", 6.4, 8.2, FX((-8, -8, 6), (-7, -7, 6), (-2, 4, 3.5), (-2, 4, 3.5), 38), {"boy": dict(BOY, mood="fear", hy=lambda u: -1.0 * SS(.2, 1.2, u)), "maa": MAA}, anim=sil)
    add("f6", 8.2, 9.6, onhead("boy", (5, 4.4), .5, .1, 50), {"boy": dict(BOY, mood="fear", hy=lambda u: -1.0)}, anim=sil)
    add("f7", 9.6, 11.2, FX((-1, -7, 6.2), (-.9, -6.2, 6.0), (-1, 3.5, 4.2), (-1, 3.5, 4.2), 40), {"boy": dict(BOY), "maa": dict(MAA, mood="fear", hy=.9)}, anim=sil)
    add("f7b", 11.2, 12.6, onhead("boy", (4.4, 4.0), .2, .1, 56, 1.6), {"boy": dict(BOY, mood="shock")}, anim=sil)
    add("f8", 12.6, 14.4, onhead("maa", (4.6, 4.0), 0, .2, 56, 1.6), {"maa": dict(MAA, mood="whisper")}, anim=sil)
    add("f9", 14.4, 16.3, onhead("maa", (4.0, 3.5), .4, .1, 62, 1.6), {"maa": dict(MAA, mood="fear")}, anim=sil)
    add("f10", 16.3, 17.9, FX((-6, -8, 6), (-5, -7, 6), (2, 3, 4.5), (4, 2, 5), 36), {"boy": dict(BOY, hy=-1.2, mood="shock"), "maa": dict(MAA, hy=-1.2, mood="fear")}, anim=sil)
    add("f11", 17.9, 19.7, FX((2, -4, 6), (5, -1.5, 6), (11, 1, 6.5), (11, 1, 6.5), 40), {}, anim=sil)
    add("f12", 19.7, 21.6, FX((-1, 7, 6.5), (-1, 6.5, 6.2), (-1, -3.5, 4.5), (-1, -3.5, 4.8), 34), {"under": dict(UNDER, face=math.pi), "boy": BOY, "maa": MAA}, anim=lambda R, C, t, u: recolor(C, "under", "black"))
    add("f12b", 21.6, 23.6, onhead("under", (4.8, 4.4), 0, 0, 55, 1.6), {"under": UNDER}, anim=lambda R, C, t, u: recolor(C, "under", "black"))
_sh.SHOTS[:] = SH
