"""'ओ आरव' — comedy item song (silent cut): Bhoot, Pret, Pishach and Jinn dance in a kabristan behind an exhausted Aarav,
the only human in every horror story. Dancers are CMU mocap (dance.py). Every shot <= 2 s.
SHOTMOD=shots_ar python3 render3d.py <frames>"""
from shots import *
from shots import S as SS
import shots as _sh, numpy as np, math
import dance as D
from dance import Dancer, capsule, ellip
PISA = dict(base="#b8322a", lip="#5a0e0e", flush="#d0402e", dark="#4a0a08")
JINN = dict(base="#3f82d6", lip="#1e3a80", flush="#5a96e8", dark="#102a60")
PRET = dict(base="#a3b0a6", lip="#5a6460", flush="#8a9890", dark="#3a4440")
AX, AY = 0., -1.
POS = {"pishach": (-6.2, 4.2), "jinn": (6.2, 4.2), "bhoot": (-2.8, 7.6), "pret": (2.8, 7.6)}
CLIP = {"pishach": ("55_02", 100, 2150, 1.0, 0.), "jinn": ("60_01", 200, 2200, .95, 3.), "bhoot": ("bhoot", 1, 4860, 1.15, 0.), "pret": ("55_01", 100, 1800, 1.0, 5.),
        "aarav": ("stand", 1, 900, .5, 0.), "yawn": ("yawn", 180, 480, .8, 0.)}
M = {}
def mats():
    M.update(sh=mat("tshirt", srgb("#f2c21a"), rough=.75, sheen=.3), jeans=mat("jeans", srgb("#2a4a8a"), rough=.8, bump=(60, .2, "noise")), shoe=mat("shoe", srgb("#f0f0f0"), rough=.5),
             dhoti=mat("dhoti", srgb("#ff7a12"), rough=.7, sheen=.3), vest=mat("vest", srgb("#7a1aa8"), rough=.45, coat=.4), gold=mat("gold", srgb("#e8b23a"), rough=.22, metal=1.),
             robe=mat("robe", srgb("#d8d8cc"), rough=.9, noise=.4, bump=(20, .5, "noise")), sheet=mat("sheet", srgb("#f4f4f8"), rough=.55, sheen=.6, sss=.3, emit=(.7, .75, 1.), estr=.25),
             smoke=mat("smoke", srgb("#6a3ad8"), rough=.4, emit=(.55, .25, 1.), estr=2.2), ink=mat("ink", (.005, .005, .008), rough=.15, coat=1.), horn=mat("horn", srgb("#2a1a12"), rough=.35, coat=.5),
             turban=mat("turban", srgb("#e83a8a"), rough=.6, sheen=.4))
def skinm(pal): return mat("sk" + pal["base"], srgb(pal["base"]), rough=.5, sss=.2, spec=.4, noise=.15, bump=(30, .1, "noise"))
# ------------------------------------------------------------------ cast
def aarav(clip="aarav", x=AX, y=AY):
    c, a, b, sp, ph = CLIP[clip]; d = Dancer(c, a, b, x, y, speed=sp, phase=ph, sway=.9)
    d.limbs(M["sh"], skinm(SKIN), M["jeans"], M["shoe"]); d.torso(M["sh"], hm=M["jeans"]); d.head(SKIN, "boy", dict(jaw=1.02, up=.4, lo=.5), seed=5); d.kind = "aarav"; return d
def pishach():
    c, a, b, sp, ph = CLIP["pishach"]; x, y = POS["pishach"]; d = Dancer(c, a, b, x, y, speed=sp, phase=ph); sk = skinm(PISA)
    d.limbs(sk, sk, M["dhoti"], sk, scale=1.08); d.torso(sk, w=2.7, hm=M["dhoti"]); H = d.head(PISA, None, dict(jaw=1.15, W=1.25, nose=1.2, smile=.9, gaunt=.2), seed=7, black=True)
    v, f, _, _ = uvsphere(1., 16, 12); v = v * (.22, .9, .22); v[:, 1] = -v[:, 1] - .85
    for sx in (-1, 1): o = meshobj(v, f, M["horn"], None, H.off); o.location = (sx * .55, .2, 1.05); o.rotation_euler = (-1.9, 0, sx * .45)
    d.kind = "pishach"; return d
def jinn():
    c, a, b, sp, ph = CLIP["jinn"]; x, y = POS["jinn"]; d = Dancer(c, a, b, x, y, speed=sp, phase=ph); sk = skinm(JINN)
    d.limbs(M["vest"], sk, legs=False); d.torso(M["vest"], w=2.6, hm=M["gold"]); v, f = capsule(8.5, 2.3, .25, 24, 12); v[:, 1] *= -1; d.attach("LowerBack", v, f, M["smoke"])
    H = d.head(JINN, None, dict(jaw=1.05, W=1.15, smile=.8, up=.72), seed=9)
    v, f, _, _ = uvsphere(1., 32, 20); o = meshobj(v * (1.0, 1.0, .55), f, M["turban"], None, H.off); o.location = (0, .15, 1.3)
    g = meshobj(v * .2, f, M["gold"], None, H.off); g.location = (0, -.9, 1.35)
    for sx in (-1, 1):
        r = meshobj(v * (.07, .07, .07), f, M["gold"], None, H.off); r.location = (sx * 1.08, .1, -.35)
        j = meshobj(np.c_[v[:, 0] * .2, v[:, 1] * .2, np.minimum(v[:, 2], .3) * .32 - .1], f, M["gold"], None, H.off); j.location = (sx * 1.1, .1, -.72)   # jhumka
    d.kind = "jinn"; return d
def pret():
    c, a, b, sp, ph = CLIP["pret"]; x, y = POS["pret"]; d = Dancer(c, a, b, x, y, speed=sp, phase=ph); sk = skinm(PRET)
    d.limbs(M["robe"], sk, M["robe"], sk, scale=.9); d.torso(M["robe"], w=2.2, hm=M["robe"]); v, f = capsule(7.2, 2.4, 3.3, 24, 10); v[:, 1] *= -1; d.attach("LowerBack", v, f, M["robe"])
    d.head(PRET, "maa", dict(gaunt=.9, jaw=.92, smile=.7, W=1.2, up=.72, fem=1.), seed=11, black=True); d.kind = "pret"; return d
def bhoot():
    c, a, b, sp, ph = CLIP["bhoot"]; x, y = POS["bhoot"]; d = Dancer(c, a, b, x, y, speed=sp, phase=ph)
    d.limbs(M["sheet"], M["sheet"], legs=False, scale=1.3); d.torso(M["sheet"], w=3.0, hm=M["sheet"])
    v, f = capsule(7.8, 2.9, 4.2, 28, 10); v[:, 1] *= -1; th = np.arctan2(v[:, 2], v[:, 0]); v[:, 1] -= .35 * np.sin(th * 7) * (v[:, 1] < -6.5); d.attach("LowerBack", v, f, M["sheet"])
    e = d.hroot(2.3); v, f, _, _ = uvsphere(1., 40, 28); h = meshobj(v * (1.45, 1.35, 1.6), f, M["sheet"], None, e); h.location = (0, 0, .1)
    for sx in (-1, 1): o = meshobj(v * (.26, .12, .4), f, M["ink"], None, e); o.location = (sx * .5, -1.28, .45)
    o = meshobj(v * (.3, .12, .36), f, M["ink"], None, e); o.location = (0, -1.25, -.45)
    d.kind = "bhoot"; d.face = 0.; return d
# ------------------------------------------------------------------ set
def kabristan():
    R = {}; w = bpy.context.scene.world.node_tree.nodes["Background"].inputs[0]; w.default_value = (.05, .015, .09, 1)
    box((-80, -80, -.3), (80, 80, 0), mat("mud", srgb("#2c2230"), rough=.85, noise=.5, bump=(4, .4, "noise")))
    st = mat("stone", srgb("#8a8898"), rough=.8, noise=.5, bump=(12, .6, "noise")); rg = np.random.default_rng(3)
    for i in range(26):
        x = rg.uniform(-30, 30); y = rg.uniform(13, 42); h = rg.uniform(2.2, 4.5); o = box((-1, -.3, 0), (1, .3, h), st, .25); o.location = (x, y, 0); o.rotation_euler = (rg.normal() * .06, 0, rg.normal() * .2)
        if i % 4 == 0: c = box((-.25, -.2, h), (.25, .2, h + 2.2), st, .05); c.location = (x, y, 0); c2 = box((-1, -.2, h + 1.2), (1, .2, h + 1.6), st, .05); c2.location = (x, y, 0)
    tr = mat("tree", srgb("#140c14"), rough=.8)
    for x, y, s_ in ((-24, 24, 1.), (22, 30, 1.2), (-12, 40, .9)):
        e = empty((x, y, 0)); e.scale = (s_,) * 3; box((-.5, -.5, 0), (.5, .5, 12), tr, .2, e)
        for k in range(5): b_ = box((0, -.18, 0), (5 - k * .6, .18, .36), tr, .1, e); b_.location = (0, 0, 6 + k * 1.3); b_.rotation_euler = (0, -.5 + .2 * (k % 2), k * 1.3)
    v, f, _, _ = uvsphere(1., 48, 24); mo = meshobj(v * 9, f, mat("moon", (0, 0, 0), emit=(1., .92, .75), estr=2.2), None); mo.location = (-26, 90, 34)
    cols = ["#ff3aa8", "#ffd23a", "#3af0ff", "#7cff3a", "#b04aff"]; bl = []
    for side in (-1, 1): box((side * 19 - .25, 9.75, 0), (side * 19 + .25, 10.25, 11), tr)
    for i in range(41):
        u = i / 40; x = -19 + 38 * u; z = 11 - 3.2 * math.sin(math.pi * u); c = cols[i % 5]; o = meshobj(v * .32, f, mat("bulb" + c, (0, 0, 0), emit=srgb(c), estr=14.), None); o.location = (x, 10, z); bl.append(o)
    R["key"] = light("AREA", (-10, -18, 14), 5200, (1., .55, .75), 10., (0, 2, 4)); R["fill"] = light("AREA", (12, -14, 6), 2200, (.45, .8, 1.), 10., (0, 2, 4))
    R["rim"] = light("AREA", (4, 22, 12), 6000, (.75, .35, 1.), 12., (0, 3, 4)); R["moonl"] = light("SUN", (0, 0, 0), 1.2, (.6, .7, 1.), .05, None); R["moonl"].location = (-10, 40, 30); aim(R["moonl"], (0, 0, 0))
    R["spots"] = [light("SPOT", (x, -4, 16), 9000, srgb(c), .4, (x * .3, 5, 0), spot=math.radians(16)) for x, c in ((-9, "#ff2a90"), (0, "#ffd23a"), (9, "#2af0ff"))]
    return R
def sweep(R, t):
    for i, l in enumerate(R["spots"]): ph = t * 1.7 + i * 2.1; aim(l, (math.sin(ph) * 9, 5 + 3 * math.cos(ph * .7), 0)); l.data.energy = 9000 * (.75 + .25 * math.sin(t * 6.3 + i))
# ------------------------------------------------------------------ faces
def tired(d, t, k=1.):
    H = d.H; H.turn(yaw=.08 * math.sin(t * .7), pitch=.18 * k, roll=.05 * math.sin(t * .5)); H.look(.15 * math.sin(t * .9), -.12)
    H.face(up=round(.42 - .12 * k + .25 * (math.sin(t * 2.3) > .96), 2), lo=.5, brow=round(.1 + .2 * k, 2), knit=round(-.45 * k, 2), smile=round(-.15 * k, 2), open=round(.08 + .06 * math.sin(t * 1.3), 2))
def grin(d, t, open_=.3):
    H = d.H; H.turn(yaw=.1 * math.sin(t * 2.1), pitch=-.08, roll=.12 * math.sin(t * 4.2)); H.face(open=round(open_ + .12 * math.sin(t * 8), 2))
def faces(C, t, aarav_k=1.):
    for n, d in C.items():
        if n == "aarav": tired(d, t, aarav_k)
        elif getattr(d, "H", None) is not None and d.kind != "bhoot": grin(d, t)
# ------------------------------------------------------------------ shot factory
def cast(skip=(), aclip="aarav", near=None):
    C = {"aarav": aarav(aclip)}
    for n, fn in (("pishach", pishach), ("jinn", jinn), ("pret", pret), ("bhoot", bhoot)):
        if n in skip: continue
        if near and n in near: POS_save = POS[n]; POS[n] = near[n]; C[n] = fn(); POS[n] = POS_save
        else: C[n] = fn()
    return C
def headpt(d, dy=-.8):
    bpy.context.view_layer.update(); e = d.H.off if getattr(d, "H", None) is not None else d.hroot; return tuple(e.matrix_world @ Vector((0, dy, 0)))
def bonept(d, b, frac=.5):
    bpy.context.view_layer.update(); pb = d.a.pose.bones[b]; return tuple(d.a.matrix_world @ (pb.head * (1 - frac) + pb.tail * frac))
def S_(t0, t1, cam, skip=(), aclip="aarav", near=None, ak=1., poses=None, faint=None):
    def b():
        mats(); R = kabristan(); C = cast(skip, aclip, near)
        def an(t):
            sweep(R, t)
            for n, d in C.items():
                lean = 0.
                if n == "aarav" and faint: lean = (0., 1.42 * SS(*faint, t) ** 1.6)   # topples sideways, in front of the ghosts
                d.at(t, lean=lean)
            faces(C, t, ak)
            if poses: poses(C, t)
            cam(C, t, SS(t0, t1, t))
        return an
    return b
def fixed(pos0, pos1, tgt0, tgt1, lens=35, f=2.8, amp=.02, focus=None):
    def cm(C, t, j):
        p = tuple(mix(a, b, j) for a, b in zip(pos0, pos1)); q = tuple(mix(a, b, j) for a, b in zip(tgt0, tgt1)); hand_cam(p, q, t, lens, f, focus(C) if focus else q, amp)
    return cm
def onhead(who, d=(9, 7), side=1.2, up=.3, lens=55, f=1.8, amp=.015):
    def cm(C, t, j): m = headpt(C[who]); hand_cam((m[0] + side, m[1] - mix(*d, j), m[2] + up), m, t, lens, f, m, amp)
    return cm
def onbone(who, bone, d=(9, 7), side=0., up=0., lens=50, f=2.2):
    def cm(C, t, j): m = bonept(C[who], bone); hand_cam((m[0] + side, m[1] - mix(*d, j), m[2] + up), m, t, lens, f, m, .015)
    return cm
def orbit(who, r=12, a0=-.6, a1=.6, h=4., lens=40):
    def cm(C, t, j):
        m = headpt(C[who]); a = mix(a0, a1, j); hand_cam((m[0] + r * math.sin(a), m[1] - r * math.cos(a), h), (m[0], m[1] + 3, m[2] - 1.5), t, lens, 2.8, m, .01)
    return cm
WIDE = lambda d0=-24, d1=-19, h0=4.5, h1=4., lens=34: fixed((-2, d0, h0), (1.5, d1, h1), (0, 4, 4.8), (0, 4, 4.5), lens, 3.2, .03)
LOW = lambda: fixed((-4, -16, 1.2), (3, -14, 1.0), (0, 4, 6), (0, 4, 6.2), 26, 3.2, .03)
TOP = lambda: fixed((0, -12, 30), (0, -8, 32), (0, 3, 0), (0, 3, 0), 30, 4.0, .02)
NEAR = {"bhoot": (1.8, .6)}; NEARP = {"pret": (-1.8, .6)}; NEARJ = {"jinn": (2.2, .4)}
def lookat(name, who):
    def p(C, t):
        A = C["aarav"].H; d = C[who].a.location; x = d.x - C["aarav"].a.location.x; A.turn(yaw=max(-.6, min(.6, x * .12)), pitch=.12)
    return p
def confused(C, t): C["aarav"].H.turn(yaw=.55 * math.sin(t * 2.6), pitch=-.05); C["aarav"].H.face(up=.62, brow=.6, knit=.1, open=.15, smile=-.1)
def why(C, t): C["aarav"].H.turn(yaw=0, pitch=-.35); C["aarav"].H.face(up=.55, brow=.8, knit=-.5, open=.25, smile=-.2)
def lean_in(C, t):
    for n in ("pishach", "jinn", "pret", "bhoot"):
        if n in C: C[n].a.rotation_euler.x = .18 * SS(76.8, 77.6, t)
SHOTS_AR = [
 # intro: who's who
 ("i1", 0., 1.8, S_(0., 1.8, WIDE(-26, -21), ak=.6, poses=confused)), ("i2", 1.8, 3.6, S_(1.8, 3.6, onhead("bhoot", (11, 8.5), -1.))), ("i3", 3.6, 5.4, S_(3.6, 5.4, onhead("pret", (10, 8), 1.))),
 ("i4", 5.4, 7.2, S_(5.4, 7.2, onhead("pishach", (10, 8), 1.2))), ("i5", 7.2, 8.4, S_(7.2, 8.4, onhead("jinn", (10, 8.5), -1.2))), ("i6", 8.4, 9.6, S_(8.4, 9.6, onhead("aarav", (8, 6.5)), poses=confused)),
 # beat drop
 ("b1", 9.6, 11.2, S_(9.6, 11.2, LOW())), ("b2", 11.2, 12.8, S_(11.2, 12.8, onbone("pishach", "Spine", (16, 13), 0, 0, 40))), ("b3", 12.8, 14.4, S_(12.8, 14.4, onbone("jinn", "Spine", (16, 13), 0, 0, 40))),
 ("b4", 14.4, 16.0, S_(14.4, 16.0, fixed((0, -8, 5), (0, -6, 5), (0, 7.6, 5), (0, 7.6, 5.2), 38, 2.4, .02))), ("b5", 16.0, 17.6, S_(16.0, 17.6, onhead("aarav", (9, 7.5), -.8, .2, 45, 2.0))), ("b6", 17.6, 19.2, S_(17.6, 19.2, TOP())),
 # hook: the dance behind tired Aarav
 ("h1", 19.2, 20.8, S_(19.2, 20.8, WIDE(-24, -17))), ("h2", 20.8, 22.4, S_(20.8, 22.4, onbone("pishach", "Hips", (9, 7.5), .5, .5, 45, 2.0))), ("h3", 22.4, 24.0, S_(22.4, 24.0, onhead("jinn", (7, 5.5), .8, .2, 60))),
 ("h4", 24.0, 25.6, S_(24.0, 25.6, onbone("bhoot", "LowerBack", (12, 10), -.5, .5, 45))), ("h5", 25.6, 27.2, S_(25.6, 27.2, fixed((-14, -22, 16), (-8, -24, 14), (0, 6, 2), (0, 6, 2), 28, 4.0, .02))),
 ("h6", 27.2, 28.8, S_(27.2, 28.8, onhead("aarav", (7, 6), .6, .1, 60, 1.6))), ("h7", 28.8, 30.4, S_(28.8, 30.4, orbit("aarav", 13, -.7, .5, 4.5, 38))), ("h8", 30.4, 32.0, S_(30.4, 32.0, LOW())),
 ("h9", 32.0, 33.6, S_(32.0, 33.6, onbone("aarav", "Spine1", (14, 12), 0, .5, 45), aclip="yawn")), ("h10", 33.6, 35.2, S_(33.6, 35.2, onhead("pret", (8, 6.5), -1., .2, 55))),
 ("h11", 35.2, 36.8, S_(35.2, 36.8, fixed((-20, -10, 4), (-14, -12, 4), (0, 4, 4), (2, 4, 4), 32, 3.0, .03))), ("h12", 36.8, 38.4, S_(36.8, 38.4, onhead("aarav", (5.5, 4.8), 0, 0, 75, 1.4), ak=1.3)),
 # rap: in every reel, him again
 ("r1", 38.4, 40.0, S_(38.4, 40.0, fixed((3, -10, 5), (2, -9, 5), (.6, 0, 5.5), (.6, 0, 5.5), 40, 2.2, .02), near=NEAR, poses=lookat("r1", "bhoot"))),
 ("r2", 40.0, 41.6, S_(40.0, 41.6, fixed((-3, -10, 5), (-2, -9, 5), (-.6, 0, 5.5), (-.6, 0, 5.5), 40, 2.2, .02), near=NEARP, poses=lookat("r2", "pret"))),
 ("r3", 41.6, 43.2, S_(41.6, 43.2, fixed((4, -11, 5), (3, -10, 5.5), (1, 0, 5.5), (1, 0, 6), 40, 2.2, .02), near=NEARJ, poses=lookat("r3", "jinn"))),
 ("r4", 43.2, 44.8, S_(43.2, 44.8, onhead("aarav", (7, 6), 0, -1.2, 55, 1.6), poses=why)), ("r5", 44.8, 46.4, S_(44.8, 46.4, fixed((22, -16, 6), (18, -18, 5), (0, 4, 4), (0, 4, 4), 30, 3.2, .03))),
 ("r6", 46.4, 48.0, S_(46.4, 48.0, onhead("pishach", (7.5, 6), -1., .2, 55))), ("r7", 48.0, 49.6, S_(48.0, 49.6, onbone("jinn", "Spine", (13, 11), 1, 1, 42))),
 ("r8", 49.6, 51.2, S_(49.6, 51.2, onbone("aarav", "Spine1", (12, 10), 0, 1, 42))), ("r9", 51.2, 52.8, S_(51.2, 52.8, onhead("bhoot", (9, 7), 1., 0, 50))),
 ("r10", 52.8, 54.4, S_(52.8, 54.4, fixed((6, 26, 5), (2, 24, 6), (0, 0, 4), (0, 0, 4), 32, 3.2, .03))), ("r11", 54.4, 56.0, S_(54.4, 56.0, fixed((0, -60, 5), (0, -55, 5), (0, 3, 5), (0, 3, 5), 110, 4.0, .01))),
 ("r12", 56.0, 57.6, S_(56.0, 57.6, fixed((-1, -4, 5), (1, -3, 5.5), (-1.5, 6, 6), (1.5, 6, 6), 38, 2.8, .02))),
 # (57.6-76.8: the hook again, re-cut from the h shots by the compositor)
 # ending: how does he always survive? he doesn't
 ("o1", 76.8, 78.4, S_(76.8, 78.4, fixed((0, -17, 6), (0, -14, 6.5), (0, 2, 5), (0, 2, 5.2), 34, 2.8, .02), near={"pishach": (-3, 1.2), "jinn": (3, 1.2), "bhoot": (-1.5, 3.5), "pret": (1.5, 3.5)}, poses=lean_in)),
 ("o2", 78.4, 80.0, S_(78.4, 80.0, onhead("aarav", (6.5, 5.8), .5, .2, 62, 1.6), near={"pishach": (-3, 1.2), "jinn": (3, 1.2), "bhoot": (-1.5, 3.5), "pret": (1.5, 3.5)}, poses=confused)),
 ("o3", 80.0, 81.6, S_(80.0, 81.6, onhead("pishach", (6.5, 5.5), 1.2, .1, 58), near={"pishach": (-3, 1.2), "jinn": (3, 1.2), "bhoot": (-1.5, 3.5), "pret": (1.5, 3.5)})),
 ("o4", 81.6, 83.2, S_(81.6, 83.2, fixed((1, -19, 5), (2, -18, 4.5), (1.5, 1, 3.8), (2.5, 1, 3.0), 32, 2.8, .02), near={"pishach": (-3, 1.2), "jinn": (3, 1.2), "bhoot": (-1.5, 3.5), "pret": (1.5, 3.5)}, faint=(82.2, 83.2), ak=1.5)),
 ("o5", 83.2, 84.8, S_(83.2, 84.8, fixed((-12, -3, 2.5), (-11, -3, 2.2), (0, 0, 1.5), (0, 0, 1.2), 40, 2.4, .02), near={"pishach": (-3, 1.2), "jinn": (3, 1.2), "bhoot": (-1.5, 3.5), "pret": (1.5, 3.5)}, faint=(81.0, 82.0), ak=2.)),
 ("o6", 84.8, 86.4, S_(84.8, 86.4, fixed((0, -6, 24), (0, -4, 27), (0, 1, 0), (0, 1, 0), 30, 4.0, .02), near={"pishach": (-5, 0), "jinn": (6.5, 2), "bhoot": (-2, 4.5), "pret": (2, 4.5)}, faint=(80., 81.), ak=2.)),
]
_sh.SHOTS[:] = SHOTS_AR
assert all(b - a <= 2.01 for _, a, b, _ in SHOTS_AR)
