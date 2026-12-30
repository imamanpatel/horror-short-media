"""'ए आरव राजा – भूतन के गाँव में' — Bhojpuri DJ comedy reel to Aman's own song (120 s). Shots follow his choreography
section by section; every shot is one bar (1.86 s at 129 BPM) or shorter. Dancers are CMU mocap (dance.py).
SHOTMOD=shots_ar2 python3 render3d.py <frames>"""
from shots import *
from shots import S as SS
import shots as _sh, numpy as np, math, soundfile as sf
import shots_ar as A
from shots_ar import M, mats, skinm, PISA, JINN, PRET, fixed, onhead, onbone, orbit, headpt, bonept
from dance import Dancer, capsule, ellip
SONG, SR = sf.read("/home/claude/ar2/song.wav"); SONG = SONG.mean(1)
def env(t, w=.06):
    a = SONG[max(0, int((t - w) * SR)):int((t + w) * SR)]; return min(1., float(np.sqrt((a ** 2).mean())) * 4.5) if len(a) else 0.
B0, BAR = 11.84, 4 * 60 / 129.2
def bar(k): return round(B0 + BAR * k, 3)
# clip name: (bvh, first frame, last frame, speed)
CL = dict(lambada=("55_02", 100, 2150, 1.), salsa=("60_01", 200, 2200, .95), twist=("bhoot", 1, 4860, 1.15), whirl=("55_01", 100, 1800, 1.), stand=("stand", 1, 900, .5),
          sneak=("17_03", 300, 1500, 1.), creep=("77_29", 200, 2000, 1.), zombie=("20_08", 10, 210, 1.), march=("20_06", 10, 285, 1.), scared=("79_73", 150, 880, 1.),
          shiver=("79_68", 150, 1170, 1.), laugh=("79_70", 100, 760, 1.), flex=("79_94", 150, 930, 1.), happy=("79_69", 150, 810, 1.), comb=("79_84", 150, 870, 1.),
          sad=("79_71", 150, 1070, 1.), slip=("90_17", 180, 600, 1.), faceplant=("90_16", 240, 720, 1.), rugfall=("90_18", 20, 395, 1.), breakd=("90_28", 100, 770, 1.),
          twistfall=("85_15", 100, 1320, 1.), charleston=("93_03", 50, 440, 1.), hero=("54_16", 200, 3400, 1.), robot=("54_19", 200, 4800, 1.), hippo=("55_20", 1400, 4500, 1.),
          pull=("18_03", 50, 590, 1.), resist=("19_03", 50, 590, 1.), runstop=("16_57", 1, 269, 1.), walk=("16_15", 60, 470, 1.), run=("09_01", 1, 148, 1.),
          point=("13_27", 200, 4100, 1.), sit=("13_06", 300, 1400, 1.), chicken=("18_15", 200, 1800, 1.), chicken2=("20_01", 200, 1800, 1.), cabbage=("15_04", 17640, 22500, 1.))
HERO_UP_R, HERO_UP_L, HERO_BOTH = 240, 2640, 2880          # still frames in 54_16: right arm up, left arm up, both up
SLIP_AT = (456 - 180) / 120.                                # seconds after `start` that the slip lands
PLANT_AT = (480 - 240) / 120.; RUG_AT = (100 - 20) / 120.; STOP_AT = 230 / 120.
# ------------------------------------------------------------------ extra materials, props
def mats2():
    mats(); M.update(kurta=mat("kurta", srgb("#f6f2e4"), rough=.8, sheen=.3), khaki=mat("khaki", srgb("#a8913a"), rough=.75), saffron=mat("saff", srgb("#ff8a10"), rough=.6, sheen=.4),
                     redsari=mat("redsari", srgb("#e0123a"), rough=.55, sheen=.5), whitesari=mat("whsari", srgb("#e8e8e0"), rough=.8, sheen=.3), hairb=mat("hairb", srgb("#0c0a0c"), rough=.4, coat=.3),
                     hairw=mat("hairw", srgb("#e6e6ea"), rough=.5, sheen=.5), wood=mat("wood", srgb("#6a4020"), rough=.7, bump=(25, .3, "noise")), steel=mat("steel", srgb("#c8ccd4"), rough=.25, metal=1.),
                     glass=mat("shades", (.004, .004, .006), rough=.05, coat=1., spec=1.), screen=mat("scr", (0, 0, 0), emit=(.5, .8, 1.), estr=3.), rope=mat("rope", srgb("#b8925a"), rough=.9))
def hat(H, v, f, m, loc, rot=(0, 0, 0)): o = meshobj(v, f, m, None, H.off); o.location = loc; o.rotation_euler = rot; return o
SPH = None
def sph():
    global SPH
    if SPH is None: v, f, _, _ = uvsphere(1., 32, 20); SPH = (v, f)
    return SPH
def shades(d):
    v, f = sph(); H = d.H
    for sx in (-1, 1): hat(H, v * (.36, .1, .26), f, M["glass"], (sx * .42, -1.08, .32))
    hat(H, v * (.2, .05, .05), f, M["glass"], (0, -1.13, .38))
def crown(H, z=1.25):
    v, f = sph(); hat(H, np.c_[v[:, 0] * .8, v[:, 1] * .8, np.clip(v[:, 2], -.2, .5) * .9], f, M["gold"], (0, 0, z))
    for a in range(5): hat(H, v * .14, f, M["gold"], (.7 * math.cos(a * 1.25 + .3), .7 * math.sin(a * 1.25 + .3), z + .55))
def inhand(d, kind, side="Right"):
    v, f = sph(); b = side + "Hand"
    if kind == "phone": vv = v * (.55, .1, 1.0); vv[:, 1] += .4; d.attach(b, vv, f, M["screen"])
    elif kind == "stick": vv, ff = capsule(9., .22, .2, 12, 6); vv[:, 1] -= 3.; d.attach(b, vv, ff, M["wood"])
    elif kind == "can": vv, ff = capsule(1.6, 1.0, .8, 18, 8); vv[:, 1] += .3; d.attach(b, vv, ff, M["steel"])
# ------------------------------------------------------------------ cast (each dresses a Dancer)
def aarav_(d):
    d.limbs(M["sh"], skinm(SKIN), M["jeans"], M["shoe"]); d.torso(M["sh"], hm=M["jeans"]); d.head(SKIN, "boy", dict(jaw=1.02, up=.62, lo=.46), seed=5)
def pisa(d):
    sk = skinm(PISA); d.limbs(sk, sk, M["dhoti"], sk, scale=1.08); d.torso(sk, w=2.7, hm=M["dhoti"]); H = d.head(PISA, None, dict(jaw=1.15, W=1.25, nose=1.2, smile=.9, gaunt=.2), seed=7, black=True)
    v, f, _, _ = uvsphere(1., 16, 12); v = v * (.22, .9, .22); v[:, 1] = -v[:, 1] - .85
    for sx in (-1, 1): o = meshobj(v, f, M["horn"], None, H.off); o.location = (sx * .55, .2, 1.05); o.rotation_euler = (-1.9, 0, sx * .45)
def jinn_(d):
    sk = skinm(JINN); d.limbs(M["vest"], sk, legs=False); d.torso(M["vest"], w=2.6, hm=M["gold"]); v, f = capsule(8.5, 2.3, .25, 24, 12); v[:, 1] *= -1; d.attach("LowerBack", v, f, M["smoke"])
    H = d.head(JINN, None, dict(jaw=1.05, W=1.15, smile=.8, up=.72), seed=9); v, f = sph()
    hat(H, v * (1.0, 1.0, .55), f, M["turban"], (0, .15, 1.3)); hat(H, v * .2, f, M["gold"], (0, -.9, 1.35))
    for sx in (-1, 1): hat(H, v * .07, f, M["gold"], (sx * 1.08, .1, -.35)); hat(H, np.c_[v[:, 0] * .2, v[:, 1] * .2, np.minimum(v[:, 2], .3) * .32 - .1], f, M["gold"], (sx * 1.1, .1, -.72))
def pret_(d):
    sk = skinm(PRET); d.limbs(M["robe"], sk, M["robe"], sk, scale=.9); d.torso(M["robe"], w=2.2, hm=M["robe"]); v, f = capsule(7.2, 2.4, 3.3, 24, 10); v[:, 1] *= -1; d.attach("LowerBack", v, f, M["robe"])
    d.head(PRET, "maa", dict(gaunt=.9, jaw=.92, smile=.7, W=1.2, up=.72, fem=1.), seed=11, black=True)
def sheetghost(d, crown_=False):
    d.limbs(M["sheet"], M["sheet"], legs=False, scale=1.3); d.torso(M["sheet"], w=3.0, hm=M["sheet"])
    v, f = capsule(7.8, 2.9, 4.2, 28, 10); v[:, 1] *= -1; th = np.arctan2(v[:, 2], v[:, 0]); v[:, 1] -= .35 * np.sin(th * 7) * (v[:, 1] < -6.5); d.attach("LowerBack", v, f, M["sheet"])
    e = d.hroot(2.3); v, f = sph(); h = meshobj(v * (1.45, 1.35, 1.6), f, M["sheet"], None, e); h.location = (0, 0, .1)
    for sx in (-1, 1): o = meshobj(v * (.26, .12, .4), f, M["ink"], None, e); o.location = (sx * .5, -1.28, .45)
    o = meshobj(v * (.3, .12, .36), f, M["ink"], None, e); o.location = (0, -1.25, -.45); d.face = 0.; d.H = None
    if crown_:
        class _H: off = e
        crown(_H, 1.6)
ZB = float(os.environ.get("ZB", 1.4))
MUKH = dict(base="#58b03a", lip="#2a5a18", flush="#6ac048", dark="#1a4010"); CHOW = dict(base="#2ab0a8", lip="#106058", flush="#40c8c0", dark="#0a4040")
DADI = dict(base="#9aa890", lip="#4a5444", flush="#8a9880", dark="#2a3428"); CHAC = dict(base="#9a5ad8", lip="#4a1a80", flush="#b070e8", dark="#2a0a50")
def mukhiya_(d):
    sk = skinm(MUKH); d.limbs(M["kurta"], sk, M["kurta"], M["shoe"]); d.torso(M["kurta"], w=2.8, hm=M["kurta"]); v, f = ellip(3.0, 2.6, 2.6, 1.2); v[:, 2] += ZB; d.attach("LowerBack", v, f, M["kurta"])   # belly
    H = d.head(MUKH, None, dict(jaw=1.2, W=1.3, smile=.7), seed=13); v, f = sph(); hat(H, v * (1.05, 1.05, .6), f, M["saffron"], (0, .1, 1.25))
    for sx in (-1, 1): hat(H, v * (.42, .14, .12), f, M["hairb"], (sx * .38, -1.05, -.22), (0, sx * .35, 0))   # moustache
def chowk_(d):
    sk = skinm(CHOW); d.limbs(M["khaki"], sk, M["khaki"], M["horn"]); d.torso(M["khaki"], w=2.4, hm=M["khaki"]); H = d.head(CHOW, None, dict(jaw=1.0, W=1.05, smile=.8, nose=1.3), seed=15)
    v, f = sph(); hat(H, np.c_[v[:, 0], v[:, 1], np.clip(v[:, 2], 0, 1) * .5], f, M["khaki"], (0, .1, .95)); hat(H, v * (.9, .5, .05), f, M["khaki"], (0, -.6, .98)); inhand(d, "stick")
def doodh_(d): sheetghost(d, True); inhand(d, "can")
def daadi_(d):
    sk = skinm(DADI); d.limbs(M["whitesari"], sk, M["whitesari"], sk, scale=.9); d.torso(M["whitesari"], w=2.2, hm=M["whitesari"]); v, f = capsule(7.2, 2.4, 3.4, 24, 10); v[:, 1] *= -1; d.attach("LowerBack", v, f, M["whitesari"])
    H = d.head(DADI, "maa", dict(gaunt=1., jaw=.9, smile=.85, W=1.1, fem=1.), seed=17, black=True); v, f = sph(); hat(H, v * (1.1, 1.0, .9), f, M["hairw"], (0, .45, .45)); inhand(d, "stick")
def chachi_(d):
    sk = skinm(CHAC); d.limbs(M["redsari"], sk, M["redsari"], sk, scale=.9); d.torso(M["redsari"], w=2.2, hm=M["redsari"]); v, f = capsule(7.2, 2.4, 3.4, 24, 10); v[:, 1] *= -1; d.attach("LowerBack", v, f, M["redsari"])
    H = d.head(CHAC, "maa", dict(jaw=.95, smile=.9, W=1.1, fem=1., up=.75), seed=19, black=True); vv, ff = capsule(5.5, 1.2, .5, 18, 8); vv = np.c_[vv[:, 0] * 1.1, vv[:, 2] * .6, -vv[:, 1]]; o = meshobj(vv, ff, M["hairb"], None, H.off); o.location = (0, .85, .6); o.rotation_euler = (-.15, 0, 0)
DRESS = dict(aarav=aarav_, pishach=pisa, jinn=jinn_, pret=pret_, bhoot=sheetghost, mukhiya=mukhiya_, chowk=chowk_, doodh=doodh_, daadi=daadi_, chachi=chachi_)
HOME = dict(aarav=(0, -1), pishach=(-6.2, 4.2), jinn=(6.2, 4.2), bhoot=(-2.8, 7.6), pret=(2.8, 7.6), mukhiya=(-10, 9.5), chowk=(10, 9.5), doodh=(-5, 12), daadi=(5, 12), chachi=(0, 13))
DEFCLIP = dict(aarav="stand", pishach="lambada", jinn="salsa", bhoot="twist", pret="whirl", mukhiya="chicken", chowk="march", doodh="happy", daadi="hippo", chachi="comb")
GHOSTS = ("pishach", "jinn", "bhoot", "pret"); VILL = ("mukhiya", "chowk", "doodh", "daadi", "chachi")
def fd(dx, dy): return math.atan2(dx, -dy)      # face value that turns a dancer to walk along (dx, dy)
def mk(name, clip=None, at=None, face=0., speed=1., phase=0., start=None, still=None, sway=.35, **o):
    clip = clip or DEFCLIP[name]; f, c0, c1, sp = CL[clip]; x, y = at or HOME[name]
    d = Dancer(f, c0, c1, x, y, speed=sp * speed, phase=phase, face=face, still=still, sway=sway, start=start); DRESS[name](d); d.kind = name; d.x0, d.y0 = x, y; d.o = o
    for p in o.get("props", ()):
        if p == "shades": shades(d)
        elif p == "crown": crown(d.H)
        else: inhand(d, p)
    return d
# ------------------------------------------------------------------ the village at night
def village():
    R = {}; w = bpy.context.scene.world.node_tree.nodes["Background"].inputs[0]; w.default_value = (.04, .02, .10, 1)
    box((-90, -90, -.3), (90, 90, 0), mat("mud", srgb("#3a2a22"), rough=.85, noise=.5, bump=(4, .4, "noise")))
    wall = mat("hutwall", srgb("#b8683a"), rough=.9, noise=.4, bump=(6, .5, "noise")); thatch = mat("thatch", srgb("#c8a040"), rough=.95, noise=.6, bump=(30, .8, "noise")); v, f = sph()
    for x, y, r in ((-20, 18, 1.), (-11, 26, .9), (14, 20, 1.1), (24, 28, .9), (2, 32, 1.), (-28, 30, .8)):
        e = empty((x, y, 0)); e.scale = (r,) * 3; box((-4, -3.5, 0), (4, 3.5, 6), wall, .3, e); box((-1.2, -3.6, 0), (1.2, -3.4, 4), mat("door", srgb("#2a1408"), rough=.7), 0, e)
        cv = np.c_[v[:, 0] * 6, v[:, 1] * 5.2, np.clip(v[:, 2], 0, 1) * 5 + 5.6]; o = meshobj(cv, f, thatch, None, e)
    st = mat("stone", srgb("#8a8898"), rough=.8, noise=.5, bump=(12, .6, "noise")); rg = np.random.default_rng(3)
    for i in range(9): x = rg.uniform(-34, -18) if i % 2 else rg.uniform(18, 34); y = rg.uniform(34, 46); o = box((-1, -.3, 0), (1, .3, rg.uniform(2, 3.5)), st, .25); o.location = (x, y, 0)
    tr = mat("tree", srgb("#1a0e10"), rough=.8); lf = mat("leaf", srgb("#14401a"), rough=.8, noise=.4)
    e = empty((-30, 12, 0)); box((-1, -1, 0), (1, 1, 14), tr, .4, e)
    for k in range(7): o = meshobj(v * rg.uniform(4, 6), f, lf, None, e); o.location = (rg.normal() * 4, rg.normal() * 3, 14 + rg.uniform(0, 5))
    mo = meshobj(v * 9, f, mat("moon", (0, 0, 0), emit=(1., .92, .75), estr=2.2), None); mo.location = (24, 95, 36)
    cols = ["#ff3aa8", "#ffd23a", "#3af0ff", "#7cff3a", "#b04aff"]
    for side in (-1, 1): box((side * 19 - .25, 9.75, 0), (side * 19 + .25, 10.25, 11), tr)
    for i in range(41):
        u = i / 40; x = -19 + 38 * u; z = 11 - 3.2 * math.sin(math.pi * u); c = cols[i % 5]; o = meshobj(v * .32, f, mat("bulb" + c, (0, 0, 0), emit=srgb(c), estr=14.), None); o.location = (x, 10, z)
    R["key"] = light("AREA", (-10, -18, 14), 5600, (1., .6, .75), 10., (0, 2, 4)); R["fill"] = light("AREA", (12, -14, 6), 2400, (.45, .8, 1.), 10., (0, 2, 4))
    R["rim"] = light("AREA", (4, 22, 12), 6500, (.8, .4, 1.), 12., (0, 3, 4)); R["moonl"] = light("SUN", (0, 0, 0), 1.3, (.6, .7, 1.), .05, None); R["moonl"].location = (10, 40, 30); aim(R["moonl"], (0, 0, 0))
    R["spots"] = [light("SPOT", (x, -4, 16), 9500, srgb(c), .4, (x * .3, 5, 0), spot=math.radians(16)) for x, c in ((-9, "#ff2a90"), (0, "#ffd23a"), (9, "#2af0ff"))]
    return R
def charpai(x, y):
    m = M["wood"]; box((x - 2.6, y - 1.4, 1.5), (x + 2.6, y + 1.4, 1.8), M["rope"], .05)
    for sx in (-1, 1):
        for sy in (-1, 1): box((x + sx * 2.5 - .2, y + sy * 1.3 - .2, 0), (x + sx * 2.5 + .2, y + sy * 1.3 + .2, 1.9), m)
def throne(x, y): box((x - 2.2, y - 1.5, 0), (x + 2.2, y + 1.5, 2.4), M["gold"], .2); box((x - 2.2, y + 1.0, 2.4), (x + 2.2, y + 1.5, 7.5), M["vest"], .2)
# ------------------------------------------------------------------ faces
def aface(d, t, mood="cool", sing=False):
    H = d.H
    if H is None: return
    o = env(t) if sing else 0.
    if mood == "cool": H.turn(yaw=.12 * math.sin(t * 2.7), pitch=-.12, roll=.1 * math.sin(t * 5.4)); H.face(up=.5, lo=.5, brow=-.2, smile=.75, open=round(.05 + .45 * o, 2))
    elif mood == "scared": H.turn(yaw=.25 * math.sin(t * 9), pitch=.05); H.look(.3 * math.sin(t * 7), 0); H.face(up=1.05, lo=.75, brow=.95, knit=-.5, open=round(.45 + .2 * o, 2), smile=-.3)
    elif mood == "eyes": H.turn(yaw=0, pitch=0); H.look(0, 0); H.face(up=1.15, lo=.85, brow=1., open=.2, smile=-.2)
    elif mood == "confused": H.turn(yaw=.45 * math.sin(t * 2.6), pitch=-.05, roll=.15); H.face(up=.62, brow=.6, knit=.15, open=.18, smile=-.1)
    elif mood == "pray": H.turn(yaw=0, pitch=-.55); H.look(0, .4); H.face(up=.8, brow=.9, knit=-.6, open=.3, smile=-.3)
    elif mood == "angry": H.turn(yaw=.05 * math.sin(t * 6), pitch=.1); H.face(up=.55, brow=-.5, knit=.8, open=round(.3 + .4 * o, 2), smile=-.4)
    elif mood == "serious": H.turn(yaw=0, pitch=.05); H.look(0, 0); H.face(up=.48, lo=.5, brow=-.15, knit=.2, open=0., smile=-.05)
def gface(d, t, mood="grin"):
    H = d.H
    if H is None: return
    if mood == "grin": H.turn(yaw=.1 * math.sin(t * 2.1 + d.x0), pitch=-.08, roll=.12 * math.sin(t * 4.2)); H.face(open=round(.3 + .12 * math.sin(t * 8), 2))
    elif mood == "shock": H.turn(yaw=0, pitch=.1); H.face(up=1.1, brow=1., open=.7)
    elif mood == "laugh": H.turn(yaw=.1 * math.sin(t * 3), pitch=-.3 + .15 * math.sin(t * 14), roll=.1); H.face(up=.35, smile=1., open=round(.6 + .25 * math.sin(t * 16), 2))
    elif mood == "sneaky": H.turn(yaw=.3, pitch=.05); H.face(up=.45, smile=.9, open=.1, brow=-.4)
# ------------------------------------------------------------------ shot factory
def shot(t0, t1, cam, cast, mood="cool", sing=True, gm="grin", poses=None, props=None):
    """cast: {name: dict(clip, at, face, speed, phase, start, still, path, z, lean, jit, yaw, gm, props)}"""
    def b():
        mats2(); R = village()
        if props: props()
        C = {n: mk(n, **dict(kw)) for n, kw in cast.items()}
        def an(t):
            A.sweep(R, t); u = t - t0
            for n, d in C.items():
                o = d.o; p = o.get("path"); dx, dy = (p(u) if callable(p) else (p[0] * u, p[1] * u)) if p else (0, 0)
                d.x, d.y = d.x0 + dx, d.y0 + dy; ln = o.get("lean", 0.); ln = ln(u) if callable(ln) else ln; yw = o.get("yaw", 0.); yw = yw(u) if callable(yw) else yw
                d.at(t, extra_yaw=yw, lean=ln); z = o.get("z", 0.); z = z(u) if callable(z) else z; j = o.get("jit", 0.)
                d.a.location.z = z + (j * nz(t, d.x0, 37) if j else 0.)
                if j: d.a.location.x += j * nz(t, d.y0 + 3, 41); d.a.rotation_euler.y += j * .12 * nz(t, 5, 33)
                if n == "aarav": aface(d, t, o.get("mood", mood), o.get("sing", sing))
                else: gface(d, t, o.get("gm", gm))
            if poses: poses(C, t, u)
            cam(C, t, SS(t0, t1, t))
        return an
    return b
def side(who, d=14, h=4.5, lens=40, lead=0.):      # tracks a walker from the side (camera on -y, moves with them)
    def cm(C, t, j): m = headpt(C[who]); hand_cam((m[0] + lead, m[1] - d, h), (m[0] + lead, m[1] + 2, m[2] - .8), t, lens, 2.8, m, .015)
    return cm
WIDE = lambda d0=-26, d1=-21, h=5.0, lens=34, y=4: fixed((-2, d0, h), (1.5, d1, h - .4), (0, y, 4.8), (0, y, 4.5), lens, 3.2, .03)
VWIDE = lambda: fixed((-3, -36, 7), (2, -31, 6.5), (0, 8, 5), (0, 8, 4.8), 30, 4.0, .03)
LOW = lambda: fixed((-4, -16, 1.2), (3, -14, 1.0), (0, 4, 6), (0, 4, 6.2), 26, 3.2, .03)
TOP = lambda: fixed((0, -12, 32), (0, -8, 34), (0, 3, 0), (0, 3, 0), 30, 4.0, .02)
def circ(r, w=1.2, ph=0.):      # path around Aarav
    return lambda u: (r * math.cos(ph + w * u), r * math.sin(ph + w * u))
def shoulders(n, amp=.35, f=7.7):
    def p(C, t, u):
        if n not in C: return
        pb = C[n].a.pose.bones; k = amp * math.sin(t * f)
        for s_, sg in (("LeftShoulder", 1), ("RightShoulder", -1)):
            if s_ in pb: r = pb[s_].rotation_euler; pb[s_].rotation_euler = (r[0], r[1], r[2] + sg * k)
    return p
def many(*ps):
    def p(C, t, u):
        for q in ps: q(C, t, u)
    return p
def headlook(n, yaw, pitch=0.):
    def p(C, t, u):
        if n in C and C[n].H is not None: C[n].H.turn(yaw=yaw(u) if callable(yaw) else yaw, pitch=pitch)
    return p
G4 = lambda clip=None, **kw: {n: dict(clip=clip, **kw) if clip else dict(**kw) for n in GHOSTS}
SH = []
def add(name, t0, t1, cam, cast, **kw): SH.append((name, t0, t1, shot(t0, t1, cam, cast, **kw)))
# ================================================================== INTRO (whisper) 0 - 11.84
add("i1", 0., 1.7, side("aarav", 13, 4.2, 40), {"aarav": dict(clip="sneak", at=(-5, -1), face=math.pi / 2, path=(2.6, 0), mood="scared", sing=False)})
add("i2", 1.7, 3.4, fixed((0, -12, 5), (0, -11, 5), (0, 0, 4.5), (0, 0, 4.5), 40, 2.4, .02), {"aarav": dict(clip="scared", path=lambda u: (2.2 * SS(.3, .55, u + .0), 0), mood="scared", sing=False)})
add("i3", 3.4, 5.0, onhead("aarav", (6.5, 5.2), 0, .1, 60, 1.6), {"aarav": dict(clip="stand", mood="eyes", yaw=lambda u: 2.4 * (1 - SS(.5, 1.1, u)), sing=False)})
add("i4", 5.0, 6.4, fixed((3, -12, 4.5), (3, -11, 4.5), (2, 2, 4.5), (2, 2, 4.5), 38, 2.4, .02), {"aarav": dict(at=(-2, -1), mood="scared", sing=False),
    "bhoot": dict(clip="walk", at=(4, 9), speed=-1., face=math.pi, path=(0, -3.6))})
add("i5", 6.4, 7.8, fixed((-3, -12, 4.5), (-3, -11, 4.5), (-2, 2, 4.5), (-2, 2, 4.5), 38, 2.4, .02), {"aarav": dict(at=(2, -1), mood="scared", sing=False),
    "pret": dict(clip="creep", at=(-9, 3), face=math.pi / 2, path=(4.2, 0))})
add("i6", 7.8, 9.0, fixed((0, -15, 4.6), (0, -14, 4.6), (0, 2, 4.3), (0, 2, 4.3), 32, 2.4, .02), {"aarav": dict(at=(0, -1), mood="eyes", sing=False), "pishach": dict(clip="slip", start=7.0, at=(9, 2.5), face=-math.pi / 2, path=(-5.5, 0))})
add("i7", 9.0, 10.4, onhead("jinn", (9, 7.5), -1, .2, 48), {"aarav": dict(at=(-2.5, -1), mood="scared", sing=False), "jinn": dict(clip="salsa", at=(2.5, 3), z=lambda u: -9 + 9 * SS(0, .5, u))})
add("i8", 10.4, 11.84, WIDE(-22, -19), dict(aarav=dict(clip="comb", mood="confused", sing=False), **G4()))
# ================================================================== BEAT DROP  bars 0-7
add("d1", bar(0), bar(1), LOW(), {"aarav": dict(at=(-5, -3), mood="scared", sing=False), "bhoot": dict(clip="zombie", at=(0, 6), face=0., path=(0, -2.4))})
add("d2", bar(1), bar(2), fixed((0, -13, 4), (0, -12, 4), (0, 3, 3.5), (0, 3, 3.2), 38, 2.4, .02), {"pret": dict(clip="slip", at=(0, 3), start=bar(1) + 1.0 - SLIP_AT, face=math.pi, gm="shock")})
add("d3", bar(2), bar(3), onbone("pishach", "Spine", (13, 11), 0, .5, 42), {"pishach": dict(clip="shiver", speed=2.4, jit=.35, gm="shock")})
add("d4", bar(3), bar(4), onhead("jinn", (8, 6.5), .8, 0, 55, 1.8), {"jinn": dict(clip="salsa", speed=.42, props=("shades",))})
add("d5", bar(4), bar(5), WIDE(-24, -20, 4.5), {n: dict(clip="cabbage", phase=i * .23, at=(-6 + 4 * i, 3)) for i, n in enumerate(GHOSTS)})
add("d6", bar(5), bar(6), fixed((0, -12, 4.5), (0, -11, 4.5), (0, 3, 4.2), (0, 3, 4.2), 36, 2.4, .02), {"pishach": dict(clip="lambada", at=(-2.2, 3), lean=lambda u: (0, .45 * math.exp(-((u - .8) / .15) ** 2))),
    "jinn": dict(clip="salsa", at=(2.2, 3), lean=lambda u: (0, -.45 * math.exp(-((u - .8) / .15) ** 2)))}, poses=many(headlook("pishach", lambda u: -.9 * SS(1.0, 1.2, u)), headlook("jinn", lambda u: .9 * SS(1.0, 1.2, u))))
add("d7", bar(6), bar(7), WIDE(-22, -21, 5, 36), {"aarav": dict(mood="confused", sing=False), "pishach": dict(clip="hero", still=HERO_UP_R), "jinn": dict(clip="hero", still=HERO_BOTH, face=.6),
    "bhoot": dict(clip="hero", still=HERO_UP_L), "pret": dict(clip="hippo", still=2100, face=-.5)})
add("d8", bar(7), bar(8), onhead("aarav", (7, 6), .5, .1, 58, 1.6), {"aarav": dict(mood="confused", sing=False), "pishach": dict(clip="hero", still=HERO_UP_R), "jinn": dict(clip="hero", still=HERO_BOTH)})
# ================================================================== HOOK  bars 8-17
add("h1", bar(8), bar(9), onbone("aarav", "Spine1", (11, 9.5), 0, .6, 45), dict(aarav=dict(clip="flex"), **G4()))
add("h2", bar(9), bar(10), onbone("aarav", "Spine1", (13, 11.5), .3, .8, 42), dict(aarav=dict(clip="happy"), **G4()), poses=shoulders("aarav"))
add("h3", bar(10), bar(11), side("aarav", 24, 4.5, 28, -3.5), dict(aarav=dict(clip="run", at=(-4, -1), face=math.pi / 2, path=(7., 0), speed=1.1),
    **{n: dict(clip="run", at=(-7.2 - 2.0 * i, .5 + (i % 2) * 2.0), face=math.pi / 2, path=(7., 0), phase=i * .3) for i, n in enumerate(GHOSTS)}))
add("h4", bar(11), bar(12), fixed((2, -17, 4), (2, -16, 4), (0, 1, 3), (0, 1, 3), 36, 2.6, .02), dict(aarav=dict(clip="runstop", start=bar(11) + .35 - STOP_AT + .9, face=math.pi / 2, at=(4, -1)),
    **{n: dict(clip="faceplant", start=bar(11) + .5 + .12 * i - PLANT_AT, face=math.pi / 2, at=(-1 - 2.3 * i, -1 + (i % 2) * 1.6), gm="shock") for i, n in enumerate(GHOSTS)}))
add("h5", bar(12), bar(13), WIDE(-22, -19, 4.8, 36), {"aarav": dict(clip="hero", still=HERO_UP_R), "pishach": dict(clip="hero", still=HERO_UP_L), "jinn": dict(clip="hero", still=HERO_UP_R, face=math.pi),
    "bhoot": dict(clip="hero", still=HERO_BOTH, face=.8), "pret": dict(clip="hippo", still=3000)})
add("h6", bar(13), bar(14), onhead("aarav", (7, 6), -.4, .1, 58, 1.6), dict(aarav=dict(clip="point", phase=7.0), **G4()))
add("h7", bar(14), bar(15), fixed((0, -18, 5), (0, -16, 5), (0, 6, 4.5), (0, 6, 4.5), 36, 2.6, .02), {"aarav": dict(at=(-7, -1)), "jinn": dict(clip="stand", at=(0, 6), z=2.4, props=("crown",)),
    "pishach": dict(clip="march", at=(-4, 4.5)), "pret": dict(clip="march", at=(4, 4.5)), "bhoot": dict(clip="happy", at=(0, 3), lean=(.5, 0))}, props=lambda: throne(0, 6.8))
add("h8", bar(15), bar(16), onbone("pishach", "Hips", (9, 7.5), .5, .5, 45, 2.0), {"pishach": dict(clip="lambada", speed=1.3, lean=lambda u: (0, .12 * math.sin(u * 13)))})
add("h9", bar(16), bar(17), onbone("jinn", "Spine1", (12, 10.5), .8, 1.2, 45), {"jinn": dict(clip="salsa"), "bhoot": dict(clip="cabbage", at=(-3, 6))}, poses=headlook("jinn", lambda u: .5 * math.sin(u * 9)))
add("h10", bar(17), bar(18), orbit("aarav", 13, -.8, .6, 4.5, 36), dict(aarav=dict(clip="charleston"), pishach=dict(clip="breakd"), jinn=dict(clip="chicken"), bhoot=dict(clip="twist", speed=1.4), pret=dict(clip="whirl", speed=1.5)))
# ================================================================== VERSE 1  bars 18-25: the village
VCAST = lambda: dict(aarav=dict(clip="charleston"), **G4(), **{n: dict() for n in VILL})
add("v1", bar(18), bar(19), VWIDE(), dict(aarav=dict(clip="charleston"), pishach=dict(clip="chicken2"), jinn=dict(clip="robot"), bhoot=dict(clip="zombie"), pret=dict(clip="shiver", jit=.2), **{n: dict() for n in VILL}))
add("v2", bar(19), bar(20), fixed((0, -12, 4.5), (0, -11, 4.5), (0, 1, 4.2), (0, 1, 4.2), 38, 2.4, .02), {"aarav": dict(clip="charleston", lean=lambda u: (0, -.4 * math.exp(-((u - 1.0) / .15) ** 2))),
    "bhoot": dict(clip="run", at=(-8, 0), face=math.pi / 2, path=(9, 0))}, poses=headlook("aarav", lambda u: .8 * SS(.9, 1.2, u)))
add("v3", bar(20), bar(21), side("mukhiya", 14, 4.5, 40), {"mukhiya": dict(clip="walk", speed=.7, at=(-4, 2), face=math.pi / 2, path=(1.8, 0), lean=(-.22, 0))})
add("v4", bar(21), bar(22), side("chowk", 14, 4.5, 40), {"chowk": dict(clip="march", at=(3, 2), face=math.pi / 2, path=(-2.2, 0))})
add("v5", bar(22), bar(23), onhead("doodh", (9, 7.5), 1, .3, 48), {"doodh": dict(clip="happy", speed=1.3, at=(0, 3))})
add("v6", bar(23), bar(24), fixed((0, -12, 4), (0, -11, 4), (0, 3, 4), (0, 3, 4), 38, 2.4, .02), {"daadi": dict(clip="hippo", at=(0, 3), lean=lambda u: (.35 * (1 - SS(.6, .9, u)), 0))})
add("v7", bar(24), bar(25), fixed((0, -13, 4.5), (0, -12, 4.5), (0, 3, 4.5), (0, 3, 4.5), 36, 2.4, .02), {"chachi": dict(clip="comb", speed=1.6, at=(0, 3), yaw=lambda u: 1.2 * math.sin(u * 5)),
    "pishach": dict(clip="scared", at=(-3.5, 5), path=lambda u: (-2 * SS(.5, .8, u), 1.5 * SS(.5, .8, u))), "jinn": dict(clip="scared", at=(3.5, 5), path=lambda u: (2 * SS(.5, .8, u), 1.5 * SS(.5, .8, u)))})
add("v8", bar(25), bar(26), fixed((0, -12, 3.2), (0, -11, 3.6), (0, 3, 5), (0, 3, 5), 34, 2.4, .02), {"aarav": dict(clip="comb", mood="pray"), "pishach": dict(clip="whirl", at=(-4.5, 5), speed=1.6),
    "jinn": dict(clip="whirl", at=(4.5, 5), speed=1.6, phase=.4), "mukhiya": dict(clip="whirl", at=(-2, 9), speed=1.6, phase=.8), "chowk": dict(clip="whirl", at=(2, 9), speed=1.6, phase=1.2)})
# ================================================================== VERSE 2  bars 26-34: his bad luck
add("w1", bar(26), bar(27), side("aarav", 11, 3.2, 32), {"aarav": dict(clip="walk", at=(-3, -1), face=math.pi / 2, path=(2.4, 0), props=("shades",))})
add("w2", bar(27), bar(28), fixed((0, -15, 5), (0, -14, 5), (0, 0, 4.4), (0, 0, 4.4), 34, 2.4, .02), {"aarav": dict(clip="twist", mood="scared", props=("shades",)),
    "pret": dict(clip="pull", at=(-2, .4), face=-.6), "pishach": dict(clip="pull", at=(2, .4), face=.6)})
add("w3", bar(28), bar(29), side("aarav", 12, 3.5, 38), {"aarav": dict(clip="creep", at=(0, -1), face=math.pi / 2, path=(1.6, 0), mood="scared", sing=False)})
add("w4", bar(29), bar(30), fixed((-10, -8, 4), (-9, -8, 4), (-14, 20, 4), (-14, 20, 4.2), 36, 2.4, .02), {"aarav": dict(clip="scared", at=(-14, 12), mood="scared"),
    "bhoot": dict(clip="twist", at=(-12, 14.5), z=lambda u: -9 + 9 * SS(.2, .6, u))})
add("w5", bar(30), bar(31), fixed((-22, -2, 4), (-21, -2, 4), (-28, 14, 5), (-28, 14, 5), 36, 2.4, .02), {"aarav": dict(clip="scared", at=(-27, 8), face=-.5, mood="scared"),
    "jinn": dict(clip="salsa", at=(-25, 11), z=lambda u: -9 + 9 * SS(.15, .55, u))})
add("w6", bar(31), bar(32), fixed((4, -14, 5), (4, -13, 5), (0, 1.5, 3.4), (0, 1.5, 4.0), 34, 2.4, .02), {"aarav": dict(clip="sit", start=bar(31) - 1.6 + .9, mood="serious", z=lambda u: 1.2 * SS(.0, .6, u) * (1 - SS(1.2, 1.6, u))),
    "pret": dict(clip="pull", at=(-2.5, 1.2), face=-.8), "bhoot": dict(clip="pull", at=(2.5, 1.2), face=.8)}, props=lambda: charpai(0, 1.2))
add("w7", bar(32), bar(33), fixed((2.5, -9, 6.5), (2.5, -8.5, 6.6), (0, 1.5, 5.5), (0, 1.5, 5.5), 26, 2.8, .03), {"aarav": dict(at=(-.9, 1.2), mood="confused"), "pret": dict(clip="hero", still=HERO_UP_R, at=(1.2, 1.4), props=("phone",), gm="laugh")})
add("w8", bar(33), bar(34), onhead("aarav", (6, 5), 0, 0, 62, 1.6), {"aarav": dict(clip="point", phase=3.0, mood="angry")})
add("w9", bar(34), bar(35), WIDE(-22, -19), dict(aarav=dict(mood="confused"), pishach=dict(clip="run", face=fd(-6, 2), path=(-6, 2)), jinn=dict(clip="run", face=fd(6, 2), path=(6, 2)),
    bhoot=dict(clip="run", face=fd(-3, 6), path=(-3, 6)), pret=dict(clip="run", face=fd(3, 6), path=(3, 6))))
# ================================================================== RAP  bars 35-40
add("r1", bar(35), bar(36), fixed((3, -15, 5), (3, -14, 5), (0, 0, 4.2), (0, 0, 4.2), 34, 2.4, .02), {"aarav": dict(clip="resist", mood="scared"), "bhoot": dict(clip="pull", at=(0, 1.6), face=math.pi),
    "pishach": dict(clip="pull", at=(1.4, -1.6), lean=(.9, 0), face=1.2)})
add("r2", bar(36), bar(37), fixed((0, -19, 4.5), (0, -18, 4.5), (0, 0, 4), (0, 0, 4), 30, 2.6, .02), {"aarav": dict(clip="resist", mood="scared", lean=lambda u: (0, .25 * math.sin(u * 7))),
    "jinn": dict(clip="pull", at=(-2.6, -1), face=-math.pi / 2), "pret": dict(clip="pull", at=(2.6, -1), face=math.pi / 2)})
add("r3", bar(37), bar(38), onhead("aarav", (6.5, 5.5), 0, 0, 58, 1.6), {"aarav": dict(clip="hero", still=HERO_BOTH, mood="angry")})
add("r4", bar(38), bar(39), onbone("aarav", "Spine1", (11, 10), 0, .6, 44), {"aarav": dict(clip="whirl", speed=1.5, mood="scared")})
add("r5", bar(39), bar(40), WIDE(-22, -20, 4.5), dict(aarav=dict(mood="confused"), pishach=dict(clip="robot", speed=1.8), jinn=dict(clip="robot", speed=1.8, phase=4.), pret=dict(clip="robot", speed=1.8, phase=9.),
    bhoot=dict(clip="twistfall", start=bar(39) - .4)))
add("r6", bar(40), bar(41), fixed((0, -16, 4), (0, -14, 4), (0, 3, 4), (0, 3, 4), 34, 2.6, .02), dict(aarav=dict(mood="angry"), **G4("laugh", gm="laugh")))
# ================================================================== FINAL CHORUS  bars 41-53
add("f1", bar(41), bar(42), LOW(), dict(aarav=dict(clip="charleston", speed=1.2), **G4()))
add("f2", bar(42), bar(43), WIDE(-22, -19, 4.5), dict(aarav=dict(clip="charleston", speed=1.2), pishach=dict(clip="charleston", face=math.pi), jinn=dict(clip="charleston", phase=.5, speed=.6),
    bhoot=dict(clip="charleston", speed=1.8), pret=dict(clip="charleston", lean=(0, .5))))
add("f3", bar(43), bar(44), fixed((0, -12, 4), (0, -11, 4), (0, 4, 4), (0, 4, 4), 36, 2.4, .02), {"pishach": dict(clip="lambada", at=(-2.5, 4), face=math.pi), "jinn": dict(clip="shiver", at=(2.5, 4), speed=2., jit=.45)})
add("f4", bar(44), bar(45), fixed((0, -13, 4), (0, -12, 4), (0, 3, 3), (0, 3, 3), 36, 2.4, .02), {"jinn": dict(clip="slip", at=(2, 3), face=-math.pi / 2, start=bar(44) + .9 - SLIP_AT, gm="shock"),
    "bhoot": dict(clip="faceplant", at=(-1.5, 3), face=math.pi / 2, start=bar(44) + 1.0 - PLANT_AT)})
add("f5", bar(45), bar(46), onbone("pishach", "Hips", (8.5, 7.5), 0, .3, 45, 2.0), {"pishach": dict(clip="lambada", speed=1.5, lean=lambda u: (0, .2 * math.sin(u * 14)))})
add("f6", bar(46), bar(47), fixed((0, -14, 4.5), (0, -13, 4.5), (0, 4, 4), (0, 4, 4), 36, 2.4, .02), {"chachi": dict(clip="comb", speed=1.6, at=(0, 3), yaw=lambda u: 1.4 * math.sin(u * 5)),
    "pret": dict(clip="rugfall", at=(-3.2, 5), start=bar(46) + .7 - RUG_AT, gm="shock"), "bhoot": dict(clip="rugfall", at=(3.2, 5), start=bar(46) + .8 - RUG_AT)})
CIRC = {n: dict(clip=c, at=(0, -1), path=circ(5.5, 1.3, i * math.pi / 2)) for i, (n, c) in enumerate(zip(GHOSTS, ("lambada", "salsa", "twist", "whirl")))}
add("f7", bar(47), bar(48), TOP(), dict(aarav=dict(clip="charleston"), **CIRC))
add("f8", bar(48), bar(49), orbit("aarav", 14, .7, -.6, 3.5, 34), dict(aarav=dict(clip="happy"), **CIRC), poses=shoulders("aarav"))
add("f9", bar(49), bar(50), fixed((0, -14, 2.5), (0, -12, 2.8), (0, 0, 6), (0, 0, 6), 32, 2.6, .02), {"aarav": dict(clip="hero", still=HERO_BOTH, props=("crown",)), **{n: dict(clip="stand", at=(4.5 * math.cos(a), -1 + 4.5 * math.sin(a)),
    lean=(.55, 0), face=a + math.pi / 2) for n, a in zip(GHOSTS, (2.2, .9, 2.8, .3))}})
add("f10", bar(50), bar(51), VWIDE(), dict(aarav=dict(clip="charleston"), pishach=dict(clip="lambada"), jinn=dict(clip="salsa"), bhoot=dict(clip="cabbage"), pret=dict(clip="whirl"), **{n: dict() for n in VILL}))
add("f11", bar(51), bar(52), fixed((0, -13, 4), (0, -12, 4), (0, 3, 4), (0, 3, 4), 36, 2.4, .02), {"aarav": dict(clip="charleston", at=(0, 1)), "daadi": dict(clip="hippo", at=(-3.5, 3)), "chachi": dict(clip="comb", at=(3.5, 3), speed=1.5)})
add("f12", bar(52), bar(53), orbit("aarav", 15, -.9, .9, 5, 32), dict(aarav=dict(clip="charleston", speed=1.2), pishach=dict(clip="breakd"), jinn=dict(clip="chicken"), bhoot=dict(clip="twist", speed=1.4), pret=dict(clip="whirl", speed=1.6),
    mukhiya=dict(clip="chicken2"), chowk=dict(clip="march"), doodh=dict()))
add("f13", bar(53), 112.2, WIDE(-24, -20, 5), dict(aarav=dict(mood="confused"), **{n: dict(clip="rugfall", start=bar(53) + .7 - RUG_AT + .05 * i) for i, n in enumerate(GHOSTS)}))
# ================================================================== OUTRO 112.2 - 120
add("o1", 112.2, 113.9, fixed((3.5, -12, 5.6), (3.2, -11, 5.6), (-.6, -.8, 5.4), (-.6, -.8, 5.4), 50, 2.0, .015), {"aarav": dict(mood="confused", sing=False), "pret": dict(clip="stand", at=(-1.6, -.6), face=-1.2, lean=(0, -.25), gm="sneaky")})
add("o2", 113.9, 115.4, onhead("aarav", (7, 6), .3, .1, 56, 1.6), {"aarav": dict(clip="comb", mood="confused", sing=False)})
add("o3", 115.4, 117.4, onhead("aarav", (9, 4.2), 0, 0, 70, 1.4), {"aarav": dict(clip="stand", still=300, mood="serious", sing=False)})
add("o4", 117.4, 118.6, fixed((0, -16, 4.5), (0, -15, 4.5), (0, 3, 4), (0, 3, 4), 34, 2.6, .02), {**{n: dict(clip="stand", still=300 + 40 * i) for i, n in enumerate(GHOSTS)}},
    poses=many(shoulders("pishach", .4, 5), shoulders("jinn", .4, 5), headlook("pishach", lambda u: .6 * math.sin(u * 4)), headlook("jinn", lambda u: -.6 * math.sin(u * 4)), headlook("pret", lambda u: .3 * math.sin(u * 6), .2)))
add("o5", 118.6, 120.0, WIDE(-22, -20), dict(aarav=dict(clip="twist", speed=1.5), pishach=dict(clip="breakd"), jinn=dict(clip="chicken"), pret=dict(clip="pull", at=(4, 5), face=.8),
    bhoot=dict(clip="run", at=(7, 7), face=math.pi / 2, path=(2.5, 0), gm="shock")))
SHOTS_AR2 = SH
_sh.SHOTS[:] = SHOTS_AR2
assert all(b - a <= 2.01 for _, a, b, _ in SHOTS_AR2), [(n, b - a) for n, a, b, _ in SHOTS_AR2 if b - a > 2.01]
# ------------------------------------------------------------------ cover still (not part of the cut)
SH.append(("cover", 100., 102., shot(100., 102., fixed((0, -15, 3.2), (0, -15, 3.2), (0, 2, 5.6), (0, 2, 5.6), 30, 3.5, 0.),
    {"aarav": dict(clip="hero", still=HERO_BOTH, props=("crown", "shades"), mood="cool", sing=False), "pishach": dict(clip="lambada", at=(-3.4, 1.6), phase=3.3), "jinn": dict(clip="salsa", at=(3.4, 1.6), phase=2.1),
     "bhoot": dict(clip="cabbage", at=(-1.8, 4.6), phase=1.0), "pret": dict(clip="whirl", at=(1.8, 4.6), phase=4.0), "chachi": dict(at=(-5.5, 7)), "daadi": dict(at=(5.5, 7)), "mukhiya": dict(at=(0, 9))}, gm="laugh", poses=many(headlook("aarav", float(os.environ.get("AY", -.9)), -.02), headlook("jinn", -.35), headlook("pishach", .3)))))
_sh.SHOTS[:] = SH
