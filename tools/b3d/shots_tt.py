"""Tedhi Tasveer in 3D: the photo is a real room behind the frame. Times come from series/tedhi3d."""
from shots import *
from shots import S as SS
import shots as _sh, soundfile as _sf; _sh.VO, _sh.SRATE = _sf.read(_sh.ROOT + "/series/tedhi3d/voice/raw.wav")     # lips follow this reel's voice
import timing; P, Q, G, ENDT = timing.load("tedhi3d")
g = lambda k, i, e=1, d=0.: G[k][i][e] if i < len(G[k]) else P[k] + d * (Q[k] - P[k])
OW, OH, GS = 2.9, 3.7, .80      # half opening of the frame, scale of the people in the photo
T_FIX, T_FIVE, T_JERK, T_SLAM = g(5, 0, 1, .5) + .55, g(9, 0, 1, .5), P[10] + .55 * (g(10, 1, 0, .6) - P[10]), g(10, 1, 1, .7) + .55
N4 = [g(1, 0, 1, .5) + x * (Q[1] - g(1, 0, 1, .5)) for x in (.02, .24, .47, .80)]; N5 = [g(11, 0, 1, .3), g(11, 1, 1, .5), g(11, 2, 1, .7), g(11, 3, 1, .85)]
KN = [g(13, 0, 1, .6) + .05 + .26 * i for i in range(3)] + [Q[14] + .12 + .2 * i for i in range(3)]
GREY = srgb("#8f8b86"); TILT = .15
def torus(R, r, m, parent=None, n=40, k=10):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); b = np.linspace(0, 2 * math.pi, k, endpoint=False); A, B = np.meshgrid(a, b, indexing="ij"); v = np.stack([(R + r * np.cos(B)) * np.cos(A), r * np.sin(B), (R + r * np.cos(B)) * np.sin(A)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(k), indexing="ij")
    f = np.stack([i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j], -1).reshape(-1, 4).astype(np.int32); return meshobj(v, f, m, None, parent)
def glasses(parent, y=-1.16):
    m = mat("gold", srgb("#b98a3a"), rough=.25, metal=1.); e = empty((0, y, .02), parent)
    for s in (-1, 1): torus(.30, .022, m, e).location = (s * .375, 0, 0); hand([((s * .67, 0, .05), (s * 1.02, .55, .08), .02, .02, .02), ((s * 1.02, .55, .08), (s * 1.0, 1.25, .02), .02, .02, .02)], m, .02, e)
    hand([((-.08, -.02, .06), (.08, -.02, .06), .022, .022, .01)], m, .012, e); return e
def tint(h, c, rough=.45):
    for n in h.hairm.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED": n.inputs["Base Color"].default_value = (*c, 1); n.inputs["Roughness"].default_value = rough
def moustache(H):
    r = np.random.default_rng(3); n = 420; q = hp(H.par); u = r.random(n) * 2 - 1; x = u * .34; z = -.47 - .05 * np.abs(u) + (r.random(n) - .5) * .07; y = np.full(n, -1.35); 
    for _ in range(16): y += np.clip(sd(0, q, np.stack([x, y, z], 1)), -.02, .2) * .9
    p = np.stack([x, y, z], 1); d = np.stack([np.sign(u) * .8, np.full(n, -.25), np.full(n, -.55)], 1); A = np.stack([p + d * (.17 * i / 4) + np.array([0, -.03 * math.sin(i / 4 * 3), 0]) for i in range(5)], 1); strands(A, np.tile(np.array([.011, .012, .010, .007, .001]), (n, 1)), H.hairm, H.off)
def wallmesh(boxes, m, parent=None):
    """Several boxes as one mesh, so the wall's texture has no seams."""
    V_, F_ = [], []
    for (x0, y0, z0), (x1, y1, z1) in boxes:
        for q in ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)]): F_.append([len(V_) + i for i in range(4)]); V_ += q
    return meshobj(np.array(V_, float), np.array(F_, np.int32), m, None, parent, False)
DADI = dict(base="#b98a68", lip="#94594c", flush="#a9684e", dark="#5e3c2a")
def dadi(parent, dead=False, h=.03, **k):
    """Dadi: grey hair, white cotton saree, gold glasses. dead: the thing that took her place."""
    p = dict(fem=1., jaw=.98, nose=1.02, W=1., up=.50, lo=.36, gaunt=.75, smile=.25, brow=.1); p.update(k); H = Head(parent, DEAD if dead else DADI, dead, groom="maa", base=p, h=h, seed=2); tint(H, GREY); saree(H.off, "#b9b2a2")
    for n in H.skin.node_tree.nodes:
        if n.type == "BUMP": n.inputs["Strength"].default_value = .34
        if n.type == "TEX_NOISE" and n.inputs["Scale"].default_value > 20: n.inputs["Scale"].default_value = 15
    glasses(H.off); B = Body(parent, "#a8a294"); return H, B
class Frame:
    """The crooked photo: an ornate frame, and behind it a real room with the family. Everything hangs from .root and tilts with it."""
    def __init__(s, wo=False, has_dadi=True, five=False, h=.036, bg="#8a8f74"):
        s.root = empty((0, 0, 0)); gold = mat("fgold", srgb("#9a6a26"), rough=.34, metal=.85, bump=(9, .6, "noise"), noise=.35); dk = mat("fdark", srgb("#3c1d0c"), rough=.35, coat=.4, noise=.3); w, hh = OW, OH
        for a, b, m, bv in ((0., .34, gold, .10), (.34, .80, dk, .14), (.80, 1.12, gold, .12)):
            y0 = {0.: -.30, .34: -.55, .80: -.42}[a]
            for lo, hi in (((-w - b, y0, hh + a), (w + b, .3, hh + b)), ((-w - b, y0, -hh - b), (w + b, .3, -hh - a)), ((-w - b, y0, -hh - a), (-w - a, .3, hh + a)), ((w + a, y0, -hh - a), (w + b, .3, hh + a))): box(lo, hi, m, bv, s.root)
        v, f, _, _ = uvsphere(1., 24, 16)
        for sx in (-1, 1):
            for sz in (-1, 1): o = meshobj(v * (.62, .30, .62), f, gold, None, s.root); o.location = (sx * (w + .56), -.52, sz * (hh + .56)); o2 = meshobj(v * (.26, .2, .26), f, gold, None, s.root); o2.location = (sx * (w + .56), -.80, sz * (hh + .56))
        gl = mat("glass", (.02, .02, .02), rough=.06, spec=.5, alpha=.05); meshobj(np.array([[-w, -.1, -hh], [w, -.1, -hh], [w, -.1, hh], [-w, -.1, hh]]), np.array([[0, 1, 2, 3]], np.int32), gl, None, s.root, False)
        s.g = G_ = empty((0, .35, 0), s.root); G_.scale = (GS,) * 3
        wl = mat("pwall", srgb(bg), rough=.9, noise=.3, bump=(7, .3, "noise")); wd = mat("pwood", srgb("#4a2a16"), rough=.5, noise=.4, bump=(4, .4, "wave")); fl = mat("pfloor", srgb("#6d4a30"), rough=.5, noise=.3); Y = 12.
        wallmesh((((-14, Y, -9), (-2.05, Y + .5, 12)), ((2.05, Y, -9), (14, Y + .5, 12)), ((-2.05, Y, 5.0), (2.05, Y + .5, 12))), wl, G_)
        box((-14, 0, -9.5), (14, Y + 9, -9), fl, 0, G_); box((-14, 0, 12), (14, Y + 9, 12.4), wl, 0, G_); box((-14.4, 0, -9), (-14, Y, 12), wl, 0, G_); box((14, 0, -9), (14.4, Y, 12), wl, 0, G_)
        blk = mat("void", (.0015, .0015, .002), rough=1., spec=0.); box((-5, Y + 9, -9), (5, Y + 9.2, 12), blk, 0, G_); box((-5.2, Y + .5, -9), (-5, Y + 9, 12), blk, 0, G_); box((5, Y + .5, -9), (5.2, Y + 9, 12), blk, 0, G_)
        for lo, hi in (((-2.45, Y - .22, -9), (-2.05, Y + .5, 5.4)), ((2.05, Y - .22, -9), (2.45, Y + .5, 5.4)), ((-2.45, Y - .22, 5.0), (2.45, Y + .5, 5.4))): box(lo, hi, wd, .05, G_)
        s.hinge = empty((2.05, Y + .1, 0), G_); dw = mat("pdoor", srgb("#6b3a1c"), rough=.42, noise=.45, bump=(5, .3, "noise"), coat=.2); box((-4.1, 0, -9), (0, .25, 5.0), dw, .05, s.hinge)
        for z0, z1 in ((-8, -2.2), (-1.4, 4.2)):
            for lo, hi in (((-3.6, -.10, z0), (-3.35, .02, z1)), ((-.75, -.10, z0), (-.5, .02, z1)), ((-3.6, -.10, z0), (-.5, .02, z0 + .25)), ((-3.6, -.10, z1 - .25), (-.5, .02, z1))): box(lo, hi, wd, .04, s.hinge)
        kb = meshobj(v * .2, f, mat("brass", srgb("#b98a3a"), rough=.25, metal=1.), None, s.hinge); kb.location = (-3.85, -.22, -1.8)
        def at(x, y, z, k=1.): e = empty((x, y, z), G_); e.scale = (k,) * 3; return e
        s.p = {}
        e = at(-2.75, 7.2, 2.5); H = Head(e, SKIN, seed=3, base=dict(jaw=1.13, nose=1.12, W=1.06, up=.56, lo=.42), h=h); moustache(H); Body(e, "#5a6068"); H.turn(.06); s.p["papa"] = H
        e = at(2.75, 7.4, 1.9); H = Head(e, MAAS, groom="maa", base=dict(fem=1., jaw=.9, nose=.86, W=1.05, up=.50, lo=.36, smile=.6, brow=.3, knit=-.6), h=h); saree(H.off, "#8a1c2a"); Body(e, "#8a1c2a"); vv, ff, _, _ = uvsphere(.06, 16, 10); bd = meshobj(vv * (1, .3, 1), ff, mat("bindi", srgb("#b00c14"), rough=.6), None, H.off); q = hp(H.par); pt = np.array([[0, -1.2, .42]])
        for _ in range(12): pt[:, 1] += sd(0, q, pt) * .9
        bd.location = pt[0]; H.turn(-.08); s.p["maa"] = H
        e = at(-1.55, 4.3, -1.75, .84); H = Head(e, SKIN, seed=1, base=dict(smile=.5, up=.64, lo=.46), h=h); Body(e, "#2f6f86"); H.turn(.05); s.p["boy"] = H
        e = at(1.65, 4.5, -1.35, .92); H, _ = dadi(e, dead=wo, h=h, **(dict(smile=1.1, W=1.7, up=.78, lo=.58, gaunt=.95) if wo else {})); H.turn(-.06); s.p["dadi"] = H; s.dadi = e
        if not has_dadi: s.hide(e, True)
        s.it = None
        if five: e = at(.15, 9.6, 2.9, 1.12); H = Head(e, DEAD, True, seed=5, wet=1., base=dict(smile=1.1, W=1.75, open=.12, gaunt=.85, up=.80, lo=.60), h=h); Body(e, "#15161a"); H.turn(0, .08, .30); s.it, s.p["it"] = e, H; s.hide(e, True)
        s.key = light("AREA", (-3.6, 2.6, 7.2), 520, (1., .90, .72), 2.6, (0, 7.4, 0), G_); s.fill = light("AREA", (5.2, 2.4, 2), 170, (1., .86, .7), 2.4, (0, 7, -1.2), G_); s.low = light("AREA", (0, 1.4, -4.6), 60, (1., .8, .6), 1.6, (0, 6, 0), G_); s.void = light("AREA", (0, 19, 4), 0, (.5, .7, 1.), 2., (0, 8, 0), G_)
    def hide(s, e, h=True):
        for o in [e] + list(e.children_recursive): o.hide_render = h
    def tilt(s, a): s.root.rotation_euler = (0, -a, 0)
    def door(s, o): s.hinge.rotation_euler = (0, 0, -1.45 * o)
    def dim(s, k): s.key.data.energy = 520 * k; s.fill.data.energy = 170 * k; s.low.data.energy = 60 * k
def outer(day=0., lamp=1., diwali=False, table=True):
    """The real wall the photo hangs on, with a hole hidden behind the frame, a side table and a lamp."""
    R = {}; m = mat("rwall", srgb("#4d6a68"), rough=.92, noise=.32, bump=(8, .35, "noise")); a, b = 3.62, 4.42
    wallmesh((((-26, .3, -20), (-a, .6, 24)), ((a, .3, -20), (26, .6, 24)), ((-a, .3, b), (a, .6, 24)), ((-a, .3, -20), (a, .6, -b))), m)
    dado = mat("dado", srgb("#5a2f1a"), rough=.5, noise=.4, bump=(5, .3, "wave")); box((-26, .1, -20), (26, .3, -8.2), dado); box((-26, -.15, -8.2), (26, .3, -7.8), dado, .08)
    tb = mat("table", srgb("#3d2110"), rough=.35, coat=.3, noise=.3); table and box((-6.5, -4.2, -9.6), (6.5, .1, -9.1), tb, .1); br = mat("brass", srgb("#b98a3a"), rough=.25, metal=1.); nail_ = meshobj(*uvsphere(.16, 16, 12)[:2], br); nail_.location = (0, -.1, 6.9); nail_.hide_render = True
    v, f, _, _ = uvsphere(1., 40, 24); vs = mat("vase", srgb("#22405c"), rough=.2, coat=.6); meshobj(v * (.75, .75, .95), f, vs).location = (4.6, -2.2, -8.2); fm = flower(); r = np.random.default_rng(4)
    for i in range(13): o = link(bpy.data.objects.new("f", fm)); o.location = (4.6 + r.normal() * .55, -2.2 + r.normal() * .4, -6.9 + r.random() * .8); o.scale = (.36,) * 3; o.rotation_euler = r.random(3) * 6
    p = v * (.7, .6, .34); p[:, 2] = np.where(p[:, 2] > .05, .05, p[:, 2]); meshobj(p, f, mat("clay", srgb("#7a3b1e"), rough=.7)).location = (-3.9, -2.4, -8.8); fv = v * (.12, .12, .36); fv[:, :2] *= np.clip(1.25 - (v[:, 2:3] + 1) * .55, .05, 2); R["fl"] = fo = meshobj(fv, f, mat("flame", (0, 0, 0), emit=(1., .42, .08), estr=9.)); fo.location = (-3.9, -2.6, -8.35); R["fll"] = light("POINT", (-3.9, -2.9, -7.9), 240 * lamp, (1., .52, .2), .15)
    R["lamp"] = light("AREA", (-7.5, -8, 8.5), 900 * lamp, (1., .72, .44), 2.2, (0, 0, 0)); R["cool"] = light("AREA", (10, -10, 9), 700, (.42, .58, 1.), 5., (0, 0, -1)); R["sun"] = light("AREA", (13, -12, 12), 5200 * day, (1., .90, .74), 1.6, (0, 0, -1))
    if diwali:
        cols = ["#ff4a3a", "#ffc83d", "#3fd07a", "#4aa2ff", "#ff5ad0"]; ms = [mat("led%d" % i, (0, 0, 0), emit=srgb(c), estr=26.) for i, c in enumerate(cols)]; R["led"] = ms; wire = mat("wire", (.01, .03, .01), rough=.6); C = []; v2, f2, _, _ = uvsphere(.13, 14, 10)
        for i in range(46): u = (i % 11.5) / 11.5; p = (-13 + i * .58, -.15, 9.4 - 1.7 * math.sin(math.pi * u) + .15 * (i % 2)); meshobj(v2 * (1, 1, 1.5), f2, ms[i % 5]).location = p; C.append(p)
        hand([(C[i], C[i + 1], .035, .035, .02) for i in range(45)], wire, .06)
    return R
def flick_(R, t, k=1.): R["fll"].data.energy = 240 * k * (1 + .25 * nz(t, 3, 9)); R["fl"].scale = (1, 1, 1 + .2 * nz(t, 4, 9)); R["fl"].rotation_euler = (.1 * nz(t, 5, 6), .15 * nz(t, 6, 7), 0)
def framehands(F, parent):
    """Two hands holding the frame's edges, blue kurta sleeves running down towards us."""
    sk = SKINM(); cl = mat("cuffb", srgb("#22586c"), rough=.85, sheen=.3, bump=(95, .35, "wave"), noise=.2); nm = mat("nailb", srgb("#d9a48c"), rough=.25, coat=.4); out = []
    for sx in (-1, 1):
        e = empty((0, 0, 0), parent); X = sx * (OW + 1.12); C = [((X + sx * .55, -.85, -1.5), (X + sx * .42, -.60, -.6), .44, .42, .2)]
        for i in range(4): z = .30 - i * .34; r = .175 - .012 * abs(i - 1.2); C += [((X + sx * .42, -.55, z * .8 - .3), (X + sx * .22, .02, z), r * 1.1, r, .1), ((X + sx * .22, .02, z), (X - sx * .05, .22, z + .03), r, r * .8, .05)]
        C += [((X + sx * .40, -.85, -1.1), (X + sx * .02, -.86, -.55), .24, .19, .15), ((X + sx * .02, -.86, -.55), (X - sx * .42, -.72, -.12), .185, .13, .06), ((X + sx * .55, -.85, -1.5), (X + sx * .75, -1.6, -3.0), .42, .40, .3)]; hand(C, sk, .035, e); nail(e, Vector((X - sx * .46, -.86, -.08)), (-sx * .7, 0, .7), (0, -1, 0), nm, .085)
        hand([((X + sx * .72, -1.5, -2.8), (X + sx * 1.25, -4.2, -6.6), .58, .85, .1), ((X + sx * 1.25, -4.2, -6.6), (X + sx * 1.6, -7., -10.5), .85, 1.1, .3)], cl, .07, e); out.append(e)
    return out
def look_all(F, to, k, keys=("papa", "maa", "boy")):
    for n in keys: F.p[n].look(to[n][0] * k, to[n][1] * k)
AT_IT = dict(papa=(.42, .10), maa=(-.42, .10), boy=(.30, .34), dadi=(-.30, .32)); AT_US = dict(papa=(.0, -.02), maa=(.0, -.02), boy=(0, .02), dadi=(0, 0))
def hook():     # set straight, it slides crooked again on its own
    F = Frame(); R = outer()
    def an(t): k = SS(.25, 1.0, t); w = math.exp(-max(t - .95, 0) * 2.6) * math.sin(max(t - .95, 0) * 9) * .035; F.tilt(TILT * k + w); flick_(R, t); j = SS(0, P[1], t); hand_cam((.5 - .5 * j, mix(-17.5, -14.5, j), .2), (0, 0, -.35), t, 40, None, None, .04)
    return an
def four():     # the family, counted
    F = Frame(); R = outer(); F.tilt(TILT)
    def an(t): flick_(R, t); j = SS(P[1], Q[1], t); hand_cam((-1.0 + 1.6 * j, mix(-11.5, -9.6, j), .1), (.0, 2., .25), t, 44, None, None, .03)
    return an
def door0():    # past them, to the closed door
    F = Frame(); R = outer(); F.tilt(TILT); F.void.data.energy = 60
    def an(t): flick_(R, t); j = SS(P[2], P[3], t); F.dim(1 - .35 * j); hand_cam((.35 - .2 * j, mix(-7.2, -2.6, j), .55), (.25, 10, .55), t, 40, 3.2, (0, 10, .5), .03)
    return an
def dadi1():    # Dadi herself, by lamplight
    bedroom(0., .5); r = empty(); H, B = dadi(r, h=.026, up=.52); L = light("AREA", (-2.6, -4.2, .6), 330, (1., .66, .34), 1.0, (0, -.5, 0)); light("AREA", (4, 3, 3), 420, (.5, .68, 1.), 1.8, (0, 0, 0)); light("AREA", (3, -5, -1), 40, (.6, .75, 1.), 2, (0, 0, 0)); sk = SKINM(DADI)
    f = empty((0, 0, 0)); hand([((0, 0, -1.3), (0, 0, -.35), .30, .33, .2), ((.02, -.05, -.2), (.0, -.12, .42), .125, .115, .1), ((0, -.12, .42), (.0, -.10, .92), .115, .088, .04)] + [((-.17 * i - .04, -.02, -.2), (-.17 * i - .06, -.30, .10), .12, .115, .08) for i in (1, 2)] + [((-.17 * i - .06, -.30, .10), (-.17 * i - .04, -.36, -.20), .115, .10, .04) for i in (1, 2)] + [((.22, -.05, -.4), (.05, -.38, -.05), .13, .11, .1), ((0, .1, -1.2), (.5, .9, -3.6), .29, .36, .2)], sk, .024, f)
    bang = mat("bang", srgb("#d8d2c4"), rough=.15, coat=1.)
    for i in range(2): o = torus(.40, .035, bang, f); o.rotation_euler = (1.45, .1, 0); o.location = (.05, .1, -1.15 - .11 * i)
    def an(t):
        e = env(t); sp = t > P[4] - .05; k = SS(P[4] - .2, P[4] + .3, t); f.location = (.98, -1.75, mix(-4.4, -1.35, k)); f.rotation_euler = (.12, -.10 + .10 * math.sin(t * 9) * k, .25); L.data.energy = 330 * (1 + .12 * nz(t, 2, 8)); q = SS(g(4, 1, 1, .6), g(4, 1, 1, .6) + .3, t); H.turn(-.10 + .06 * nz(t, 3) + .022 * k * math.sin(t * 31) + .16 * q * math.sin((t - g(4, 1, 1, .6)) * 6.5) * math.exp(-max(t - g(4, 1, 1, .6), 0) * .8), .06 - .08 * k - .07 * q, .05); H.look(.04, .02); H.face(open=round(.34 * e * sp, 2), up=round(mix(.5, .72, k) - .4 * blink(t, P[3] + .7, P[4] + 1.6), 2), lo=round(mix(.36, .5, k), 2), brow=round(.5 * k, 2), knit=round(.5 * k, 2), smile=.1); hand_cam((.5, mix(-9.6, -7.6, SS(P[3], Q[4], t)), .1), (.12, 0, -.28), t, 58, 2.8, (0, -1, 0), .03)
    return an
def fix():      # Diwali: he sets it straight
    F = Frame(); R = outer(diwali=True); H = framehands(F, F.root); F.dim(1.)
    def an(t):
        for i, m in enumerate(R["led"]): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 26 * (.35 + .65 * (math.sin(t * 5 + i * 1.7) > -.2))
        flick_(R, t); inn = SS(P[5] + .3, P[5] + 1.0, t) * (1 - SS(T_FIX + .5, T_FIX + 1.1, t))
        for e, sx in zip(H, (-1, 1)): e.location = (sx * 4.5 * (1 - inn), -3. * (1 - inn), -7.5 * (1 - inn))
        F.tilt(TILT * (1 - SS(T_FIX - .55, T_FIX, t)) - .012 * math.sin(max(t - T_FIX, 0) * 14) * math.exp(-max(t - T_FIX, 0) * 6)); j = SS(P[5], P[6], t); hand_cam((-.4 + .5 * j, mix(-21.5, -19.2, j), .3), (0, 0, .1), t, 42, None, None, .04)
    return an
def day1():     # morning: a crack
    F = Frame(); R = outer(day=1., lamp=.15); F.door(.16)
    def an(t): j = SS(P[6], P[7], t); hand_cam((mix(1.4, .3, j), mix(-10.5, -3.4, j), .5), (.05, 6, mix(.1, .75, j)), t, 40, None, None, .03)
    return an
def day2():     # half open: fingers on the jamb, a red glint
    F = Frame(); R = outer(lamp=.7); F.door(.48); F.dim(.85); F.void.data.energy = 160; light('AREA', (-.2, 8.6, 3.4), 90, (.62, .8, 1.), .8, (-2., 11.8, .7), F.g); pale = mat("pale", srgb("#7f8a90"), rough=.42, sss=.15, bump=(22, .35, "noise"), noise=.55); gh = ghosthand(F.g, pale, mat("nl", srgb("#3a2f33"), rough=.3)); gh.scale = (1.15,) * 3
    for c in F.g.children:
        if c.type == "MESH" and c.data.materials and c.data.materials[0].name.startswith("nl"): c.parent = gh; c.location = c.location
    ey = mat("glint", (0, 0, 0), emit=(1., .05, .02), estr=20.); v, f, _, _ = uvsphere(.055, 12, 8); E = [meshobj(v, f, ey, None, F.g) for _ in range(2)]
    def an(t): h = SS(P[7] + .5, P[7] + 1.1, t); gh.location = (mix(-.9, -2.02, h), 11.75, .9); on = t > g(7, 0, 1, .5) and not (.10 < (t - g(7, 0, 1, .5)) % 1.4 - .9 < .2); [setattr(e, "location", (-1.80 + .36 * i, 15.4, 2.3 + .05 * i)) or setattr(e, "hide_render", not on) for i, e in enumerate(E)]; j = SS(P[7], P[8], t); hand_cam((1.55 - .2 * j, mix(-3.0, -1.2, j), .9), (-.75, 9, 1.0), t, 42, None, None, .03)
    return an
def day3():     # wide open, nobody in it
    F = Frame(); R = outer(lamp=.5); F.door(1.); F.dim(.5); F.void.data.energy = 240
    def an(t): j = SS(P[8], P[9], t); F.door(mix(.6, 1., SS(P[8], g(8, 0, 1, .4) + .6, t))); hand_cam((-.3 + .3 * j, mix(-5.6, -3.2, j), .6), (0, 8, .75), t, 42, None, None, .03); look_all(F, AT_IT, SS(P[8] + 1.2, P[8] + 1.7, t), ("papa", "maa", "boy", "dadi"))
    return an
def five():     # five people
    F = Frame(five=True); R = outer(lamp=.6); F.door(1.); F.void.data.energy = 130
    def an(t):
        on = t > T_FIVE; F.it.location.z = 2.9 if on else -90.; bl = 0. if T_FIVE - .16 < t < T_FIVE or T_FIVE + .10 < t < T_FIVE + .16 else 1.; F.dim(.85 * bl + .02); R["lamp"].data.energy = 540 * max(bl, .12); F.hide(F.it, not on); H = F.p["it"]; look_all(F, AT_IT, 1., ("papa", "maa", "boy", "dadi")); k = SS(T_FIVE + .2, T_FIVE + 1.4, t); H.turn(.05, .08, mix(.0, .42, k)); H.face(smile=round(mix(.4, 1.25, k), 2), W=round(mix(1.3, 1.85, k), 2)); j = SS(P[9], P[10], t); z = SS(T_FIVE + .35, P[10], t); hand_cam((0, mix(-9.4, -4.4, z), mix(.2, 1.15, z)), (.05, 5, mix(.35, 1.75, z)), t, 42, None, None, .03 + .10 * math.exp(-abs(t - T_FIVE) * 4), 2.)
    return an
def tilt_():    # he jerks it crooked, the door slams
    F = Frame(five=True); R = outer(lamp=.7); H = framehands(F, F.root); F.hide(F.it, False)
    def an(t):
        inn = SS(P[10], P[10] + .35, t) * (1 - SS(T_SLAM - .3, T_SLAM + .1, t))
        for e, sx in zip(H, (-1, 1)): e.location = (sx * 4.5 * (1 - inn), -3. * (1 - inn), -7.5 * (1 - inn))
        k = SS(T_JERK, T_JERK + .22, t); sl = SS(T_SLAM - .12, T_SLAM, t); q = math.exp(-max(t - T_SLAM, 0) * 6) * (t > T_SLAM); F.tilt(TILT * k + .02 * q * math.sin(t * 60)); F.door(1 - sl); fl = 1. if t < T_JERK or t > T_SLAM + .25 else (.25 + .75 * (math.sin(t * 47) > 0)); F.dim(fl); dark_ = t > T_JERK + .25; F.hide(F.it, dark_ and fl < .5 or t > T_SLAM - .15); F.hide(F.dadi, t > T_SLAM - .02 and t < T_SLAM + .12)
        hand_cam((.15, mix(-19.5, -12.2, SS(T_JERK + .5, T_SLAM, t)), .2), (0, 0, .1), t, 42, None, None, .04 + .12 * q, 3.)
    return an
def count(i):   # one face at a time... and then the thing in Dadi's place
    def b():
        F = Frame(wo=True, h=.030); R = outer(lamp=.6); F.tilt(TILT); n = ("wide", "papa", "maa", "boy", "dadi")[i]; F.dim(.85); H = F.p.get(n)
        def an(t):
            bpy.context.view_layer.update(); t0 = b.t0; look_all(F, AT_US, 1.)
            if i == 0: hand_cam((0, -11.6, .1), (0, 2, .1), t, 43, None, None, .03); return
            c = H.off.matrix_world @ Vector((0, -.9, -.12)); d = Vector((c.x * .55, c.y - (4.6 if i < 4 else mix(4.2, 2.7, SS(t0, t0 + 1.5, t))), c.z * .8 + .1)); hand_cam(tuple(d), tuple(c), t, 48, None, None, .02 if i < 4 else .035, 2.)
            if i == 4: k = SS(t0 + .25, t0 + 1.0, t); H.look(mix(-.55, 0, k), 0); H.turn(-.06 + .1 * k, 0, .25 * k); H.face(smile=round(mix(.7, 1.3, k), 2), W=round(mix(1.3, 1.85, k), 2), open=round(.10 * k, 2))
            else: H.look(0, 0)
        return an
    return b
def chair():    # Dadi's chair, still rocking
    F = Frame(wo=True); F.tilt(TILT); F.dim(.7); R = outer(lamp=.8, table=False); box((-26, -34, -20.4), (26, .3, -20), mat("cfl", srgb("#5a3a26"), rough=.42, noise=.4, bump=(4, .3, "wave")))
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split(".")[0] in ("vase", "fm", "clay", "flame", "petal", "flower"): o.hide_render = True
    R["fll"].data.energy = 0; wd = mat("cw", srgb("#6a3a1c"), rough=.35, coat=.3, noise=.3); r = empty((0, -6.5, -20)); C = []
    for sx in (-1, 1):
        X = sx * 2.1; pts = [(X, 4.2 * math.sin(a), 4.6 - 9.2 * math.cos(a) * .5 - .0) for a in np.linspace(-.85, .85, 12)]; C += [(pts[i], pts[i + 1], .20, .20, .02) for i in range(11)]
        C += [((X, -1.9, .4), (X, -1.7, 5.0), .19, .17, .1), ((X, 1.8, .4), (X, 2.6, 10.6), .20, .16, .1), ((X, -2.3, 5.0), (X, 2.1, 5.2), .20, .20, .1), ((X, -1.8, 2.9), (X, 1.9, 2.7), .18, .18, .1)]
    C += [((-2.1, y, z), (2.1, y, z), .17, .17, .08) for y, z in ((-1.8, 2.9), (1.9, 2.7), (2.6, 10.5), (2.3, 8.0))] + [((x, 1.95, 3.0), (x, 2.5, 10.4), .12, .12, .05) for x in (-1.3, -.45, .45, 1.3)]; hand(C, wd, .075, r); box((-2.1, -1.95, 2.85), (2.1, 1.95, 3.15), wd, .08, r)
    n, k = 60, 50; U, V_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k), indexing="ij"); s_ = V_ * 9.5; y = np.where(s_ < 5, 1.65 - .0 * s_ + .35 * np.clip(1 - s_ / 5, 0, 1) * 2, 1.65 - (s_ - 5) * .85); z = np.where(s_ < 5, 9.6 - s_ * 1.22, 3.35 - .0 * s_); y = np.where(s_ > 8.8, -2.1, y); z = np.where(s_ > 8.8, 3.35 - (s_ - 8.8) * 2.2, z); x = (U - .5) * 3.5 + .25 * np.sin(V_ * 6); f_ = .09 * np.sin(U * 26 + 3 * V_) * (.5 + V_); sheet(np.stack([x, y - np.abs(f_) * .6 - .15, z + f_ + .12], -1), mat("shawl", srgb("#b9b2a2"), rough=.85, sheen=.5, bump=(60, .3, "wave")), r, .05)
    e = glasses(r, 0); e.location = (.25, -.3, 3.75); e.rotation_euler = (-1.35, 0, .35); light("AREA", (9, -17, -4), 1500, (.45, .62, 1.), 3., (0, -6.5, -16)); light("AREA", (-10, -13, -10), 900, (1., .62, .3), 2., (0, -6.5, -16))
    def an(t): a = .13 * math.sin((t - P[12]) * 3.1 + .6) * math.exp(-(t - P[12]) * .12); r.rotation_euler = (a, 0, 0); r.location = (0, -6.5 - 2.6 * a, -19.75); j = SS(P[12], P[12] + 1.2, t); hand_cam((mix(-1.5, -2.6, j), mix(-31, -21.5, j), mix(-8, -10.5, j)), (.1, -5, mix(-8.2, -14.6, j)), t, 42, None, None, .05)
    return an
def knock_():   # the door inside the photo shakes
    F = Frame(wo=True); R = outer(lamp=.45); F.tilt(TILT); F.dim(.55); gl = light("AREA", (0, 14, -3), 0, (1., .75, .42), 2.5, (0, 6, -3), F.g)
    def an(t): j = max([math.exp(-(t - k) * 9) for k in KN if t >= k] + [0]); F.door(.035 * j * abs(math.sin(t * 55))); F.void.data.energy = 60; F.dim(.55 * (1 - .5 * j)); look_all(F, AT_IT, .6 * SS(KN[0], KN[0] + .4, t), ("papa", "maa", "boy")); F.p["dadi"].look(0, 0); k = SS(P[13], P[14], t); hand_cam((.3, mix(-8.2, -3.8, k), .45), (.12, 9, mix(.3, .6, k)), t, 42, None, None, .03 + .10 * j, 3.)
    return an
def last():     # the frame starts to straighten itself
    F = Frame(wo=True, h=.030); R = outer(lamp=.6); F.dim(.8); pale = SKINM(DADI); gh = ghosthand(F.g, pale, mat("nl", srgb("#8a6a5c"), rough=.3)); gh.scale = (1.05,) * 3
    for c in F.g.children:
        if c.type == "MESH" and c.data.materials and c.data.materials[0].name.startswith("nl"): c.parent = gh
    A, Z = P[14], ENDT
    def an(t):
        k = SS(A + .5, Q[14] + .2, t); j = max([math.exp(-(t - q) * 9) for q in KN if t >= q] + [0]); F.tilt(TILT * (1 - k) + .012 * nz(t, 3, 11) * (1 - k)); o = SS(A + 1.5, A + 2.6, t); F.door(.22 * o + .02 * j); h = SS(A + 2.0, A + 2.7, t); gh.location = (mix(-.9, -2.02, h), 11.75, .2); F.hide(gh, h < .02); H = F.p["dadi"]; m = SS(Q[14] - .5, Q[14] + .3, t); look_all(F, AT_US, 1.); H.look(mix(-.35, .02, m), 0); H.turn(-.06, 0, .32 * m); H.face(smile=round(mix(.5, 1.35, m), 2), W=round(mix(1.2, 1.9, m), 2), open=round(max(.16 * m, .30 * env(t) * (t < Q[14])), 2)); R["lamp"].data.energy = 540 * (1 - .5 * j) * (1 - .55 * m)
        z = SS(g(14, 1, 1, .6) - .5, Z - .15, t); bpy.context.view_layer.update(); c = H.off.matrix_world @ Vector((0, -.9, -.1)); hand_cam((mix(.3, c.x * .5, z), mix(-13.2, c.y - 3.3, z), mix(.2, c.z * .8 + .1, z)), (mix(0, c.x, z), mix(0, c.y, z), mix(0, c.z, z)), t, 42, None, None, .03 + .07 * j, 2.)
    return an
CT = [P[11]] + N5 + [P[12]]
SHOTS_TT = [("hook", 0., P[1], hook), ("four", P[1], P[2], four), ("door0", P[2], P[3], door0), ("dadi1", P[3], P[5], dadi1), ("fix", P[5], P[6], fix), ("day1", P[6], P[7], day1), ("day2", P[7], P[8], day2), ("day3", P[8], P[9], day3), ("five", P[9], P[10], five), ("tilt", P[10], P[11], tilt_)]
SHOTS_TT += [("count%d" % i, CT[i], CT[i + 1], count(i)) for i in range(5)] + [("chair", P[12], P[13], chair), ("knock", P[13], P[14], knock_), ("last", P[14], ENDT, last)]
import shots as _s; _s.SHOTS[:] = SHOTS_TT
