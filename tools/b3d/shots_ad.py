"""Aakhri Din (आखिरी दिन) Part 1 in 3D, same look as आखिरी इंसान: a family spends one last day loving their son.
Reel clock = series/aakhri_din/voice/timing.json. Every shot <= 2 s.  SHOTMOD=shots_ad python3 render3d.py <frames>"""
from shots import *
from shots import S as SS
import shots as _sh, numpy as np
from shots_tt import torus, moustache, wallmesh
import shots_ai as A
from shots_ai import Person, lantern, thali, mat_dhurrie
import soundfile as _sf, timing
_sh.VO, _sh.SRATE = _sf.read(_sh.ROOT + "/series/aakhri_din/voice/raw.wav"); P_, Q_, G_, END = timing.load("aakhri_din")
WHO = {"maa": (2, 5, 11), "abhi": (4, 7, 10), "papa": (6, 13), "behen": (8,)}
def talking(t, who, amt=.3): return round(amt * 1.15 * env(t), 2) if any(P_[i] - .05 < t < Q_[i] + .1 for i in WHO[who]) else 0.
# seats: everyone sits in a row on the dhurrie facing -y; Abhishek in the middle
XP, XM, XA, XB = -7.4, -3.7, 0., 3.6
class Girl(Person):
    def __init__(s, x, y, k=.76, z=-.9):
        s.r = empty((x, y, z)); s.r.scale = (k,) * 3; s.kind = "girl"; v, f_, _, _ = uvsphere(1., 32, 16)
        lg = meshobj(v * (2.1, 1.7, 1.15), f_, mat("frock", srgb("#c2335e"), rough=.85, sheen=.4, noise=.3), None, s.r); lg.location = (0, -.75, (-6.15 - z) / k)
        s.h = Head(s.r, SKIN, groom="maa", seed=41, base=dict(fem=1., jaw=.86, nose=.84, W=1.02, up=.68, lo=.5, smile=.45), h=.032); Body(s.r, "#d8406e")
        hm = mat("pig", srgb("#141010"), rough=.5); rb = mat("ribbon", srgb("#e8202c"), rough=.5)
        for sx in (-1, 1): o = meshobj(v * (.32, .32, .42), f_, hm, None, s.h.off); o.location = (sx * 1.25, .25, -.55); q = meshobj(v * .16, f_, rb, None, s.h.off); q.location = (sx * 1.18, .2, -.12)
def family():
    P = {"papa": Person(XP, .5, "vil", 3, "#3d5a7a", 1.04, pal=SKIN, base=dict(jaw=1.13, nose=1.1, W=1.06, up=.56, lo=.42), mous=True, h=.034),
         "maa": Person(XM, .3, "maa", h=.032), "abhi": Person(XA, -.4, "boy", 1, "#e0a020", 1., pal=SKIN, base=dict(jaw=1.04, up=.62, smile=.3), h=.032), "behen": Girl(XB, -.6)}
    mat_dhurrie()
    for x in (XP, XM, XB): A.thali((x, -3.0, -6.2), meat=False)
    P["thali"] = feast((XA, -3.0, -6.2)); return P
def face(p, dy=-.8, dz=-.05): bpy.context.view_layer.update(); return tuple(p.h.off.matrix_world @ Vector((0, dy, dz)))
def yaw_to(p, x): return math.atan2(x - p.r.location.x, 5.5) * .85
# ------------------------------------------------------------------ props
def feast(p):
    """His favourite food: a brass thali with puris, three katoris and gulab jamuns."""
    r = A.thali(p, meat=False); br = bpy.data.materials["brass"]; v, f, _, _ = uvsphere(1., 32, 14)
    for (x, y), c in zip(((.8, -.35), (.95, .5), (.15, -.95)), ("#e0a018", "#e8641c", "#f2ead6")):
        o = meshobj(v * (.45, .45, .24), f, br, None, r); o.location = (x, y, .14); meshobj(v * (.4, .4, .05), f, mat("food" + c, srgb(c), rough=.3, coat=.5), None, r).location = (x, y, .33)
    gj = mat("gulab", srgb("#6a1e0c"), rough=.2, coat=.9)
    if globals().get("HALF"):   # Part 2: only his half-eaten gulab jamun is left
        e = empty((-.55, -1.1, .24), r); e.rotation_euler = (.65, 0, -.5)   # the bitten face turned toward the camera
        q = v * (.24, .24, .24); q[:, 2] = np.minimum(q[:, 2], .03); meshobj(q, f, gj, None, e)
        c = meshobj(v * (.2, .2, .012), f, mat("gjin", srgb("#a8602c"), rough=.7, noise=.5, bump=(30, .6, "noise")), None, e); c.location = (0, 0, .03)
    else:
        for i in range(3): meshobj(v * .14, f, gj, None, r).location = (-.55 + .25 * i, -.75, .2)
    return r
def clock(p, R=1.6, parent=None):
    """Wall clock facing -y. Returns setter(h, m, s)."""
    r = empty(p, parent); v, f, _, _ = uvsphere(1., 48, 16); wd = mat("cwood", srgb("#5a2a12"), rough=.35, coat=.5)
    meshobj(v * (R * 1.12, .22, R * 1.12), f, wd, None, r); fc = meshobj(v * (R, .1, R), f, mat("cface", srgb("#f1e6cc"), rough=.5), None, r); fc.location = (0, -.16, 0)
    ink = mat("cink", (.01, .008, .006), rough=.4)
    for i in range(12):
        a = i / 12 * 2 * math.pi; e = empty((0, -.27, 0), r); e.rotation_euler = (0, a, 0); box((-.04 if i % 3 else -.08, -.02, R * .78), (.04 if i % 3 else .08, .02, R * .92), ink, 0, e)
    hs = []
    for L_, w, m_, yy in ((.55, .07, ink, -.3), (.82, .045, ink, -.33), (.88, .015, mat("cred", srgb("#c0101c"), rough=.4), -.36)):
        e = empty((0, yy, 0), r); box((-w, -.015, -.12 * R), (w, .015, L_ * R), m_, 0, e); hs.append(e)
    meshobj(v * .09, f, mat("cbrass", srgb("#b98a3a"), rough=.25, metal=1.), None, r).location = (0, -.38, 0)
    def set_(h, m, s=0.):
        for e, a in zip(hs, ((h % 12 + m / 60) / 12, (m + s / 60) / 60, s / 60)): e.rotation_euler = (0, a * 2 * math.pi, 0)
    return set_
def ludo(p):
    r = empty(p); box((-1.4, -1.4, 0), (1.4, 1.4, .1), mat("lboard", srgb("#f4f0e4"), rough=.6), .03, r); v, f, _, _ = uvsphere(1., 20, 12); tk = []
    for (sx, sy), c in zip(((-1, 1), (1, 1), (-1, -1), (1, -1)), ("#d81c1c", "#1a9a3a", "#1a5ad8", "#f0c010")):
        m = mat("l" + c, srgb(c), rough=.45, coat=.3); box((min(0, sx * 1.3), min(0, sy * 1.3), .1), (max(0, sx * 1.3), max(0, sy * 1.3), .12), m, 0, r) if False else box((sx * .5 - .45, sy * .5 - .45, .1), (sx * .5 + .45, sy * .5 + .45, .12), m, 0, r)
        o = meshobj(v * (.13, .13, .2), f, m, None, r); o.location = (sx * .5, sy * .5, .3); tk.append(o)
    return tk
def letterpaper(parent, w=1.5, h=2.0):
    """A sheet of paper with Devanagari-looking handwriting: a top bar per word and a few strokes under it."""
    pp = mat("paper", srgb("#efe7d2"), rough=.8, noise=.2); box((-w, -.01, -h), (w, .01, h), pp, 0, parent); ink = mat("pink", srgb("#1a1a3a"), rough=.5); rg = np.random.default_rng(9)
    for row in range(9):
        z = h - .45 - row * .4; x = -w + .25
        while x < w - .5:
            ww = rg.uniform(.3, .75); box((x, -.025, z - .015), (x + ww, -.012, z + .015), ink, 0, parent)
            for k in range(int(ww / .2)):
                xx = x + .08 + k * .2 + rg.normal() * .03; L_ = rg.uniform(.08, .24); box((xx - .012, -.025, z - L_), (xx + .012, -.012, z), ink, 0, parent)
                if rg.random() < .5: o = box((xx - .1, -.025, z - .16), (xx, -.012, z - .13), ink, 0, parent); o.rotation_euler = (0, rg.normal() * .6, 0)
                if rg.random() < .25: box((xx - .03, -.025, z + .05), (xx + .03, -.012, z + .1), ink, 0, parent)
            x += ww + .15
        if row == 3: x = -w + .25; box((x, -.03, z - .3), (x + 2.2, -.012, z - .27), mat("pred", srgb("#a00c14"), rough=.5), 0, parent)   # the line under "आखिरी दिन"
    return parent
TH = {}
def tear(p, side=1):
    o = meshobj(*uvsphere(.055, 16, 10)[:2], mat("tear", (.3, .34, .4), rough=.01, coat=1., spec=1., emit=(.6, .75, 1.), estr=.08), None, p.h.off); o.hide_render = True; TH[o.name] = p.h; return o
def tear_at(o, k, side=1):
    o.hide_render = k <= 0 or k >= 1
    if o.hide_render: return
    H = TH[o.name]; pt = np.array([[side * mix(.42, .5, k), -2.0, mix(.02, -.42, k)]]); q = hp(H.par)
    for _ in range(14): pt[:, 1] += sd(0, q, pt) * .9
    o.location = (pt[0, 0], pt[0, 1] - .03, pt[0, 2]); o.scale = (.8, .5, 1.6 + .6 * k)
# ------------------------------------------------------------------ sets
def home(night=0.):
    """A warm Indian home: ochre walls, a barred window (sun by day, moon by night), the clock on the wall, a small shrine."""
    R = {}; wall = mat("hwall", srgb("#d08a48"), rough=.9, noise=.3, bump=(8, .3, "noise")); Y = 9.
    box((-50, -50, -7.25), (50, 50, -7.0), mat("hfloor", srgb("#8a4a2a"), rough=.55, noise=.3, bump=(4, .3, "noise")))
    x0, x1, z0, z1 = 9., 17., -2.5, 6.
    wallmesh((((-40, Y, -7), (x0, Y + .5, 16)), ((x1, Y, -7), (40, Y + .5, 16)), ((x0, Y, z1), (x1, Y + .5, 16)), ((x0, Y, -7), (x1, Y + .5, z0))), wall)
    box((-40.5, -40, -7), (-40, Y, 16), wall); box((40, -40, -7), (40.5, Y, 16), wall)
    wd = mat("hwood", srgb("#4a2412"), rough=.45, coat=.3, noise=.3); box((-40, Y - .3, -7), (40, Y, -5.6), wd)
    for i in range(1, 6): x = x0 + (x1 - x0) * i / 6; box((x - .1, Y + .1, z0), (x + .1, Y + .3, z1), mat("iron", (.02, .02, .022), rough=.5, metal=.8))
    for a, b in (((x0 - .4, Y - .3, z0 - .4), (x0, Y + .5, z1 + .4)), ((x1, Y - .3, z0 - .4), (x1 + .4, Y + .5, z1 + .4)), ((x0 - .4, Y - .3, z1), (x1 + .4, Y + .5, z1 + .4)), ((x0 - .9, Y - .8, z0 - .5), (x1 + .9, Y + .5, z0))): box(a, b, wd, .05)
    box((x0 - 30, Y + 16, -30), (x1 + 30, Y + 16.2, 40), mat("hsky", (0, 0, 0), emit=tuple(float(x) for x in mix(np.array((1., .86, .6)), np.array((.02, .03, .09)), night)), estr=mix(2.2, 1., night)))
    R["clock"] = clock((-3.7, Y - .25, 6.2)); R["clock"](9, 10)
    box((-17, Y - 1.2, -.6), (-11, Y, -.3), wd, .04); fr = mat("hframe", srgb("#2a1a10"), rough=.4, coat=.3); box((-15.4, Y - .4, -.3), (-13.4, Y - .2, 2.4), fr, .05)
    box((-15.1, Y - .45, 0), (-13.7, Y - .41, 2.1), mat("hpic", srgb("#e8a030"), rough=.5, emit=(1., .6, .2), estr=.15))
    R["diya"] = A_diya((-12.2, Y - .7, -.15), .8 + .6 * night)
    if night < .5:
        R["sun"] = light("AREA", (24, 26, 10), 26000, (1., .82, .56), 4., (0, 0, -3)); R["fill"] = light("AREA", (-6, -20, 4), 3400, (1., .8, .62), 12., (0, 0, -2))
        R["rim"] = light("AREA", (-16, 6, 6), 1500, (1., .7, .45), 6., (0, 0, -2))
    else:
        R["lan"] = [lantern((x, -1.6, -6.35), .9) for x in (-5.6, 1.8)]; R["moon"] = light("AREA", (22, 26, 10), 2600, (.5, .64, 1.), 4., (0, 0, -3))
        R["fill"] = light("AREA", (-4, -16, -4.5), 1700, (1., .6, .28), 9., (-2, 0, -1))
    return R
def A_diya(p, e=1.):
    r = empty(p); v, f, _, _ = uvsphere(1., 24, 12); q = v * (.32, .32, .14); q[:, 2] = np.minimum(q[:, 2], .02); meshobj(q, f, mat("clay", srgb("#8a4a26"), rough=.85, noise=.4), None, r)
    o = meshobj(v * (.05, .05, .14), f, mat("dfl", (0, 0, 0), emit=(1., .6, .2), estr=40. * e), None, r); o.location = (.12, 0, .14); return light("POINT", (.12, 0, .35), 160 * e, (1., .58, .24), .1, None, r)
def flick(R, t):
    for i, (r, l) in enumerate(R.get("lan", [])): l.data.energy = 1170 * (1 + .12 * nz(t, i + 3, 9))
def gate():
    """Morning outside the house: a compound wall, an iron gate, and a white envelope tucked in its bars."""
    R = {}; box((-60, -60, -7.2), (60, 60, -7.0), mat("dust", srgb("#a07850"), rough=.95, noise=.5, bump=(5, .5, "noise")))
    pw = mat("cwall", srgb("#e0b878"), rough=.9, noise=.35, bump=(7, .4, "noise")); box((-40, 0, -7), (-5.5, 1.2, 1.5), pw); box((5.5, 0, -7), (40, 1.2, 1.5), pw)
    for x in (-5.5, 5.5): box((x - .9, -.2, -7), (x + .9, 1.4, 3.2), pw, .05)
    ir = mat("giron", srgb("#1e3a2a"), rough=.4, metal=.6)
    for i in range(15): x = -4.4 + i * .63; box((x - .07, .4, -6.8), (x + .07, .55, 2.2), ir)
    for z in (-6.2, -2.4, 1.8): box((-4.6, .35, z - .12), (4.6, .6, z + .12), ir)
    env_ = empty((1.25, .2, -1.6)); env_.rotation_euler = (.1, 0, -.12); box((-.75, -.03, -.5), (.75, .03, .5), mat("envl", srgb("#f2efe6"), rough=.7), .02, env_)
    box((-.75, -.04, .05), (.75, -.03, .12), mat("envr", srgb("#b0141c"), rough=.6), 0, env_); R["env"] = env_
    box((-60, 50, -7), (60, 50.5, 60), mat("msky", (0, 0, 0), emit=(1., .82, .62), estr=1.6)); hs = mat("house", srgb("#c88050"), rough=.9, noise=.3); box((-14, 14, -7), (14, 22, 10), hs)
    light("SUN", (0, 0, 0), 4.5, (1., .84, .6), .02, (2, 6, -7)).location = (-20, -30, 12); light("AREA", (6, -14, 0), 3000, (1., .86, .7), 10., (0, 0, -2)); return R
# ------------------------------------------------------------------ poses
def idle(P, t, look_at_abhi=1., sad=1.):
    a = P["abhi"]; a.pose(t, yaw=.04 * nz(t, 2, .7), pitch=.12, look=(0, -.1), op=talking(t, "abhi"), smile=.9, W=1.15, up=.6, lo=.44)
    for n in ("papa", "maa", "behen"):
        p = P[n]; y = yaw_to(p, XA) * look_at_abhi; s = sad if n != "behen" else 0.
        p.pose(t, yaw=y, pitch=.05 + .08 * s, look=(y * .5, -.05), op=talking(t, n), smile=round(mix(.7, .25, s), 2), brow=round(.55 * s, 2), knit=round(-.45 * s, 2))
def cam_on(p, t, t0, t1, d=(7.5, 6.0), side=.9, lens=56, up=.15, amp=.012):
    m = face(p); j = SS(t0, t1, t); hand_cam((m[0] + side, m[1] - mix(*d, j), m[2] + up), m, t, lens, 1.8, m, amp)
def cam_two(p, q, t, t0, t1, d=(11, 9.5), lens=48, amp=.015):
    a, b = face(p), face(q); c = tuple((np.array(a) + np.array(b)) / 2); j = SS(t0, t1, t); hand_cam((c[0] + mix(-.6, .6, j), c[1] - mix(*d, j), c[2] + .3), c, t, lens, 2.4, c, amp)
# ------------------------------------------------------------------ shot factory
def fam(night=0., setup=None, poses=None, cam=None, ludo_=False):
    def b():
        R = home(night); P = family(); tk = ludo((1.8, -5.6, -7.0)) if ludo_ else None; X = setup(P, R) if setup else None
        def an(t):
            flick(R, t); idle(P, t)
            if poses: poses(P, R, t, X)
            cam(P, R, t, X, tk)
        return an
    return b
def close(who, t0, t1, night=0., **k):
    poses = k.pop("poses", None); tr = k.pop("tear", None); setup = (lambda P, R: tear(P[who])) if tr else None
    def ps(P, R, t, X):
        if poses: poses(P, t)
        if tr: tear_at(X, SS(*tr, t))
    return fam(night, setup, ps, lambda P, R, t, X, tk: cam_on(P[who], t, t0, t1, **k))
def two(a, b_, t0, t1, night=0., poses=None, **k):
    return fam(night, None, (lambda P, R, t, X: poses(P, t)) if poses else None, lambda P, R, t, X, tk: cam_two(P[a], P[b_], t, t0, t1, **k))
def wide(t0, t1, night=0., poses=None, lens=34, z=(-1.2, -1.8), d=(-22, -17)):
    def cm(P, R, t, X, tk): j = SS(t0, t1, t); hand_cam((mix(-3.4, -1.2, j), mix(*d, j), mix(*z, j)), (mix(-2.0, -1.4, j), 0, -2.6), t, lens, 2.8, (XA, 0, -2), .03)
    return fam(night, None, (lambda P, R, t, X: poses(P, t)) if poses else None, cm)
def clockshot(t0, t1, hm, night=0., lens=60, d=(7.5, 5.5), tick=None):
    def b():
        R = home(night); P = family()
        def an(t):
            flick(R, t); idle(P, t); h, m, s = hm(t); R["clock"](h, m, s); j = SS(t0, t1, t)
            c = (-3.7, 8.75, 6.2); hand_cam((c[0] + .5, c[1] - mix(*d, j), c[2] - .4), c, t, lens, 2.0, c, .01)
        return an
    return b
def foodshot(t0, t1):
    def cm(P, R, t, X, tk): j = SS(t0, t1, t); c = (XA, -3.0, -6.1); hand_cam((mix(-2.0, 1.4, j), -9.6, -2.4), c, t, 44, 1.8, c, .01)
    return fam(0., None, None, cm)
def ludoshot(t0, t1):
    def ps(P, R, t, X): pass
    def cm(P, R, t, X, tk):
        k = SS(t0 + .5, t0 + 1.0, t); tk[3].location = (mix(.5, -.3, k), mix(-.5, .2, k), .3 + .5 * math.sin(math.pi * k)); j = SS(t0, t1, t); c = (1.8, -5.6, -6.8)
        hand_cam((1.8 + mix(-1.0, 1.0, j), -10.5, -2.4), c, t, 44, 1.6, c, .01)
    return fam(0., None, ps, cm, ludo_=True)
def gateshot(t0, t1, close_=False):
    def b():
        R = gate()
        def an(t):
            j = SS(t0, t1, t)
            if close_: e = tuple(R["env"].location); hand_cam((e[0] + .8, mix(-8.5, -6.5, j), e[2] + .4), e, t, 50, 1.8, e, .012)
            else: hand_cam((mix(-3, 0, j), mix(-24, -19, j), -3.0), (0, 0, -2.4), t, 36, 3.0, (0, 0, -2.5), .03)
        return an
    return b
def papershot(t0, t1, k=0):
    def b():
        box((-30, 12, -30), (30, 12.5, 30), mat("pbg", srgb("#c8783c"), rough=.9, noise=.4)); r = empty((0, 0, 0)); letterpaper(r)
        light("AREA", (-4, -8, 5), 1800, (1., .84, .6), 4., (0, 0, 0)); light("AREA", (6, -4, -2), 500, (1., .8, .6), 3., (0, 0, 0))
        def an(t):
            r.rotation_euler = (.12 + .02 * nz(t, 1, 9), .03 * nz(t, 2, 11), .05 * nz(t, 3, 7)); j = SS(t0, t1, t)
            if k == 0: hand_cam((mix(-1.5, .5, j), mix(-9, -7, j), .8), (0, 0, .3), t, 50, 2.2, (0, 0, 0), .02)
            else: hand_cam((-.2, mix(-4.6, -3.6, j), .3), (-.3, 0, .2 - .4 * j), t, 60, 1.4, (-.3, 0, 0), .02)
        return an
    return b
# per-shot faces
def maa_sad(P, t): P["maa"].pose(t, yaw=yaw_to(P["maa"], XA), pitch=.1, look=(.25, -.05), op=talking(t, "maa"), smile=.2, brow=.7, knit=-.6, up=.5)
def maa_fake(P, t): P["maa"].pose(t, yaw=yaw_to(P["maa"], XA), pitch=.06, look=(.25, 0), op=talking(t, "maa"), smile=.6, W=1.1, brow=.6, knit=-.5, up=.48)
def maa_cry(P, t): P["maa"].pose(t, yaw=yaw_to(P["maa"], XA) * .8, pitch=.08, roll=.05, look=(.2, -.02), op=talking(t, "maa"), smile=.35, brow=.85, knit=-.7, up=.38, lo=.42)
def maa_cook(P, t): P["maa"].pose(t, yaw=-.35, pitch=.05, look=(-.3, 0), op=talking(t, "maa"), smile=.1, brow=.7, knit=-.6, up=.55)
def papa_sad(P, t): P["papa"].pose(t, yaw=yaw_to(P["papa"], XA), pitch=.16, look=(.2, -.1), op=talking(t, "papa"), smile=.15, brow=.6, knit=-.5, up=.5)
def papa_read(P, t): P["papa"].pose(t, yaw=.05, pitch=.32, look=(0, -.3), smile=0., brow=.9, knit=-.7, up=.66, lo=.5)
def papa_whisper(P, t): P["papa"].pose(t, yaw=yaw_to(P["papa"], XA), pitch=.1, roll=-.04, look=(.25, -.02), op=round(talking(t, "papa") * .6, 2), smile=.1, brow=.8, knit=-.7, up=.44)
def abhi_q(P, t): P["abhi"].pose(t, yaw=-.32, pitch=.02, look=(-.3, .05), op=talking(t, "abhi"), smile=.85, W=1.15, up=.66, brow=.3)
def abhi_tease(P, t): P["abhi"].pose(t, yaw=-.25 + .2 * math.sin(t * 1.3), pitch=.0, look=(-.2, .05), op=talking(t, "abhi"), smile=1.1, W=1.25, up=.55)
def abhi_laugh(P, t): P["abhi"].pose(t, yaw=.05, pitch=-.08 + .05 * math.sin(t * 9), look=(0, .05), op=round(.25 + .1 * math.sin(t * 13), 2), smile=1.2, W=1.3, up=.45, lo=.4)
def abhi_worry(P, t): P["abhi"].pose(t, yaw=-.3, pitch=.04, look=(-.32, 0), op=talking(t, "abhi"), smile=.1, brow=.6, knit=-.5, up=.64)
def abhi_soft(P, t): P["abhi"].pose(t, yaw=-.28, pitch=.06, look=(-.3, 0), smile=.45, brow=.3, knit=-.2, up=.6)
def abhi_night(P, t): P["abhi"].pose(t, yaw=.02, pitch=.2, look=(0, -.15), smile=.55, W=1.1, up=.42, lo=.4)
def behen_talk(P, t): P["behen"].pose(t, yaw=-.4, pitch=-.05, look=(-.35, .1), op=talking(t, "behen"), smile=1.0, W=1.2, up=.7)
def behen_giggle(P, t): P["behen"].pose(t, yaw=-.35, pitch=-.1 + .06 * math.sin(t * 11), look=(-.3, .1), op=round(.2 + .1 * math.sin(t * 15), 2), smile=1.3, W=1.3, up=.4)
def both(*fs): return lambda P, t: [f(P, t) for f in fs]
def parents_look(P, t):
    k = SS(37.8, 38.4, t); P["maa"].pose(t, yaw=mix(yaw_to(P["maa"], XA), -.5, k), pitch=.08, look=(mix(.2, -.4, k), 0), smile=.3, brow=.7, knit=-.6, up=.5)
    P["papa"].pose(t, yaw=mix(yaw_to(P["papa"], XA), .45, k), pitch=.1, look=(mix(.2, .4, k), 0), smile=.15, brow=.6, knit=-.5, up=.52)
def frozen(P, t):
    for n in ("papa", "maa", "behen"): p = P[n]; y = yaw_to(p, XA); p.pose(t, yaw=y, pitch=.04, look=(y * .5, 0), smile=0., brow=.9, knit=-.7, up=.7, lo=.52)
    abhi_night(P, t)
NIGHT_HM = lambda t: (11, 57 + min(2.99, (t - 63.85) / 3.6), ((t - 63.85) * 9) % 60)
def to12(t, t12):
    s = (t - t12) * 6.0; return (11 if s < 0 else 12, 59 + min(s, 0) / 60 if s < 0 else 0., (60 + s) % 60 if s < 0 else s % 60)
# ------------------------------------------------------------------ the reel (name, t0, t1, build); every shot <= 2 s
SHOTS_AD = [
 ("h_wide", 0., 1.7, wide(0., 1.7, poses=abhi_laugh)), ("h_maa", 1.7, 3.2, close("maa", 1.7, 3.2, poses=maa_sad, tear=(2.2, 3.6))), ("h_papa", 3.2, 4.5, close("papa", 3.2, 4.5, poses=papa_sad, side=-.8)),
 ("h_clock", 4.5, 5.5, clockshot(4.5, 5.5, lambda t: (9, 10, (t * 6) % 60))), ("h_abhi", 5.5, 7.2, close("abhi", 5.5, 7.2, poses=abhi_laugh, d=(7.0, 5.6))), ("h_two", 7.2, 8.85, two("abhi", "behen", 7.2, 8.85, poses=both(abhi_laugh, behen_giggle))),
 ("m1_maa", 8.85, 10.5, close("maa", 8.85, 10.5, poses=maa_cook, side=-1.2)), ("m1_food", 10.5, 12.2, foodshot(10.5, 12.2)), ("m1_maa2", 12.2, 14.18, close("maa", 12.2, 14.18, poses=maa_sad, d=(6.4, 5.2))),
 ("g_gate", 14.18, 15.9, gateshot(14.18, 15.9)), ("g_env", 15.9, 17.6, gateshot(15.9, 17.6, True)), ("g_paper", 17.6, 19.4, papershot(17.6, 19.4)), ("g_paper2", 19.4, 21.2, papershot(19.4, 21.2, 1)),
 ("g_papa", 21.2, 22.3, close("papa", 21.2, 22.3, poses=papa_read, d=(6.5, 5.6))), ("g_maa", 22.3, 23.44, close("maa", 22.3, 23.44, poses=maa_cry, side=-.6)),
 ("a1_abhi", 23.44, 25.2, close("abhi", 23.44, 25.2, poses=abhi_q, side=-1.)), ("a1_food", 25.2, 26.8, foodshot(25.2, 26.8)), ("a1_abhi2", 26.8, 28.55, close("abhi", 26.8, 28.55, poses=abhi_q, d=(6.4, 5.4), side=-.6)),
 ("m2_maa", 28.55, 30.3, close("maa", 28.55, 30.3, poses=maa_fake, side=.6)), ("m2_abhi", 30.3, 31.4, close("abhi", 30.3, 31.4, poses=abhi_soft, side=-1.2)), ("m2_maa2", 31.4, 32.52, close("maa", 31.4, 32.52, poses=maa_fake, d=(5.8, 5.2))),
 ("p1_papa", 32.52, 34.3, close("papa", 32.52, 34.3, poses=papa_sad, side=1.)), ("p1_two", 34.3, 35.86, two("papa", "abhi", 34.3, 35.86, poses=both(papa_sad, abhi_soft), d=(14, 12.5))),
 ("a2_abhi", 35.86, 37.6, close("abhi", 35.86, 37.6, poses=abhi_tease)), ("a2_par", 37.6, 39.3, two("papa", "maa", 37.6, 39.3, poses=parents_look)), ("a2_abhi2", 39.3, 41.12, close("abhi", 39.3, 41.12, poses=abhi_laugh, side=-.5)),
 ("b_behen", 41.12, 42.9, close("behen", 41.12, 42.9, poses=behen_talk, side=.8, d=(6.2, 5.0))), ("b_ludo", 42.9, 44.6, ludoshot(42.9, 44.6)), ("b_two", 44.6, 46.2, two("abhi", "behen", 44.6, 46.2, poses=both(abhi_laugh, behen_talk))),
 ("b_behen2", 46.2, 47.79, close("behen", 46.2, 47.79, poses=behen_giggle, d=(5.6, 4.8))),
 ("n1_wide", 47.79, 49.5, wide(47.79, 49.5, poses=both(abhi_laugh, behen_giggle), d=(-19, -15))), ("n1_abhi", 49.5, 51.2, close("abhi", 49.5, 51.2, poses=abhi_laugh, side=1.)),
 ("n1_maa", 51.2, 53.0, close("maa", 51.2, 53.0, poses=maa_cry, tear=(51.6, 53.4), d=(7.4, 6.4))), ("n1_maa2", 53.0, 54.7, close("maa", 53.0, 54.7, poses=maa_cry, tear=(52.6, 54.6), d=(5.0, 4.3), lens=70)),
 ("n1_clock", 54.7, 56.01, clockshot(54.7, 56.01, lambda t: (5, 40, (t * 6) % 60))),
 ("a3_abhi", 56.01, 57.2, close("abhi", 56.01, 57.2, poses=abhi_worry, side=-1.)), ("a3_maa", 57.2, 58.33, close("maa", 57.2, 58.33, poses=maa_cry, tear=(56.9, 58.5), side=.4)),
 ("m3_maa", 58.33, 60.1, close("maa", 58.33, 60.1, poses=maa_cry, d=(6.6, 5.8))), ("m3_abhi", 60.1, 61.9, close("abhi", 60.1, 61.9, poses=abhi_worry, d=(6.2, 5.4))), ("m3_maa2", 61.9, 63.85, close("maa", 61.9, 63.85, poses=maa_cry, tear=(62.2, 64.0), d=(5.2, 4.4), lens=66)),
 ("c_clock", 63.85, 65.6, clockshot(63.85, 65.6, NIGHT_HM, 1.)), ("c_wide", 65.6, 67.3, wide(65.6, 67.3, 1., poses=frozen)), ("c_abhi", 67.3, 68.28, close("abhi", 67.3, 68.28, 1., poses=abhi_night)),
 ("p2_papa", 68.28, 70.0, close("papa", 68.28, 70.0, 1., poses=papa_whisper, d=(5.8, 5.0))), ("p2_clock", 70.0, 71.4, clockshot(70.0, 71.4, lambda t: (11, 59, 40 + (t - 70) * 6), 1., 80, (5.0, 4.4))),
 ("p2_abhi", 71.4, 72.06, close("abhi", 71.4, 72.06, 1., poses=abhi_night, d=(5.4, 5.0))),
 ("l_wide", 72.06, 73.9, wide(72.06, 73.9, 1., poses=frozen, lens=40, d=(-16, -13))), ("l_clock", 73.9, 75.0, clockshot(73.9, 75.0, lambda t: to12(t, 74.75), 1., 58, (5.6, 4.8))),
 ("l_abhi", 75.0, 75.92, close("abhi", 75.0, 75.92, 1., poses=abhi_night, d=(4.6, 4.2), lens=70)),
 ("e_fam", 75.92, 77.6, two("maa", "papa", 75.92, 77.6, 1., poses=frozen)), ("e_clock", 77.6, 79.3, clockshot(77.6, 79.3, lambda t: (12, 0, (t - 74.75) * 6 % 60), 1., 60, (7.5, 6.5))),
 ("e_abhi", 79.3, 81.12, close("abhi", 79.3, 81.12, 1., poses=abhi_night, d=(6.4, 4.6))),
 ("e_card1", 81.12, 82.8, wide(81.12, 82.8, 1., poses=frozen, d=(-20, -18))), ("e_card2", 82.8, 84.5, clockshot(82.8, 84.5, lambda t: (12, 0, (t - 74.75) * 6 % 60), 1., 50, (9, 8))),
]
_sh.SHOTS[:] = SHOTS_AD
assert all(b - a <= 2.01 for _, a, b, _ in SHOTS_AD), [(n, b - a) for n, a, b, _ in SHOTS_AD if b - a > 2.01]
assert all(abs(SHOTS_AD[i][2] - SHOTS_AD[i + 1][1]) < 1e-6 for i in range(len(SHOTS_AD) - 1))
