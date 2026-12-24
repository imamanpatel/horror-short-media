"""Sets and props: bedroom, door, garlanded photo."""
from lib import *
def ripple(nx, ny, w, d, amp, seed=0):
    r = np.random.default_rng(seed); x, y = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-d / 2, d / 2, ny), indexing="ij"); z = 0 * x
    for i in range(26): a = r.random() * 6.3; f = .25 * 1.18 ** i; z += np.abs(np.sin((x * math.cos(a) + y * math.sin(a)) * f + r.random() * 6 + .8 * np.sin(y * f * .6 + i))) / (1 + i * .7)
    return np.stack([x, y, (z - z.mean()) * amp], -1)
def bedroom(curtain=0., moon=1.):
    """Seen from in front of the bed. He sits at the origin (head), bed under and behind him, window right, door left."""
    R = {}; wall = mat("wall", srgb("#3f5a63"), rough=.92, noise=.30, bump=(9, .25, "noise")); wood = mat("wood", srgb("#4a2c1a"), rough=.5, noise=.35, bump=(6, .3, "wave")); W = 17.
    # back wall in four pieces round the window
    x0, x1, z0, z1 = 3.2, 11.2, -3.2, 7.6
    for lo, hi in (((-24, W, -14), (x0, W + .5, 14)), ((x1, W, -14), (24, W + .5, 14)), ((x0, W, z1), (x1, W + .5, 14)), ((x0, W, -14), (x1, W + .5, z0))): box(lo, hi, wall)
    box((-24.5, -14, -14), (-24, W, 14), wall); box((24, -14, -14), (24.5, W, 14), wall); box((-24, -16, 14), (24, W, 14.5), mat("ceil", srgb("#39454c"), rough=.95)); box((-24, -16, -14.5), (24, W, -14), mat("floor", srgb("#4b3a30"), rough=.35, noise=.3))
    for a, b in (((x0 - .4, W - .25, z0 - .4), (x0, W + .3, z1 + .4)), ((x1, W - .25, z0 - .4), (x1 + .4, W + .3, z1 + .4)), ((x0, W - .25, z1), (x1, W + .3, z1 + .4)), ((x0 - .7, W - .7, z0 - .5), (x1 + .7, W + .3, z0))): box(a, b, wood, .05)
    iron = mat("iron", (.02, .02, .022), rough=.5, metal=.8)
    for i in range(1, 6): x = x0 + (x1 - x0) * i / 6; box((x - .09, W + .1, z0), (x + .09, W + .28, z1), iron)
    for z in (.4, 4.0): box((x0, W + .08, z - .09), (x1, W + .3, z + .09), iron)
    box((x0 - 20, W + 14, -30), (x1 + 20, W + 14.2, 40), mat("sky", (0, 0, 0), emit=(.07, .13, .30), estr=.38 * moon))
    v, f, _, _ = uvsphere(1.5, 32, 20); meshobj(v, f, mat("moon", (0, 0, 0), emit=(.8, .9, 1.), estr=5. * moon)).location = (10.4, W + 13, 9.4)
    cm = mat("curtain", srgb("#8a8378"), rough=.8, sheen=.3, noise=.2); R["cur"] = []
    for sx, xc in ((-1, x0 - .3), (1, x1 + .3)): R["cur"].append((sheet(curtainP(sx, xc, 0.), cm), sx, xc))
    box((x0 - 2.6, W - 1.1, z1 + .8), (x1 + 2.6, W - .9, z1 + 1.0), wood)
    # bed
    B = ripple(170, 150, 30, 20, .16, 3); B[..., 1] += 6.; B[..., 2] += -7.9; q = mat("quilt", srgb("#5d2f3a"), rough=.9, sheen=.4, noise=.3, bump=(18, .3, "wave")); sheet(B, q); box((-15, -4, -13), (15, 16, -8.4), wood)
    v, f, _, _ = uvsphere(1., 64, 40); pm = mat("pillow", srgb("#a9a79c"), rough=.9, sheen=.3, noise=.12, bump=(5, .4, "noise"))
    for x, a in ((-7.6, .1), (1.6, -.08)): p = np.sign(v) * np.abs(v) ** .7 * (3.6, .9, 1.9); o = meshobj(p, f, pm); o.location = (x, 14.2, -5.7); o.rotation_euler = (-.5, a, 0)
    box((-13, 16.0, -9), (13, 16.7, -3.2), wood, .2)
    # shelf with books, a clock, a calendar on the wall
    box((-17, W - 2.2, 4.6), (-7.5, W, 4.9), wood, .04); r = np.random.default_rng(5); x = -16.4
    while x < -10.2: w, h = r.uniform(.28, .62), r.uniform(1.5, 2.4); box((x, W - 1.9, 4.9), (x + w, W - .4, 4.9 + h), mat("book", tuple(r.random(3) * .16 + .02), rough=.7), .03); x += w + .03
    v, f, _, _ = uvsphere(.9, 32, 20); meshobj(v * (1, .9, 1), f, mat("pot", srgb("#7a4128"), rough=.6)).location = (-8.9, W - 1.2, 5.6)
    box((-5.2, W - .08, 1.4), (-1.6, W, 6.4), mat("cal", srgb("#b8ab8a"), rough=.8, noise=.3)); box((-5.0, W - .10, 4.0), (-1.8, W - .05, 6.2), mat("cal2", srgb("#7a2a20"), rough=.6, noise=.5))
    # moonlight through the bars, and a cold fill
    R["moon"] = light("AREA", (13., W + 11., 13.), 60000 * moon, (.55, .72, 1.), 2.2, (-1., 4., -6.)); R["fill"] = light("AREA", (9., -6., 7.), 1500 * moon, (.40, .55, .95), 6., (0, 4, -2)); return R
def curtainP(sx, xc, t, blow=1.):
    n, k = 60, 90; u = np.linspace(-1.9, 1.9, k); z = np.linspace(8.4, -4.6, n); U, Z = np.meshgrid(u, z); g = (8.4 - Z) / 13; b = blow * g ** 1.5
    x = xc + U * (1 - .25 * np.sin(g * 3.1)) - sx * b * (.8 + .5 * math.sin(t * 1.3 + sx)); y = 16.0 + .28 * np.sin(U * 7.5 + 1.2 * np.sin(g * 4 + t)) * (.4 + g) - b * (1.1 + .9 * math.sin(t * 1.7 + sx) + .5 * np.sin(U * 1.4 + t * 2.2)); return np.stack([x, y, Z], -1)
def sway(R, t, blow=1.):
    for o, sx, xc in R["cur"]: o.data.vertices.foreach_set("co", curtainP(sx, xc, t, blow).astype(np.float32).ravel()); o.data.update()

def doorset():
    """Night side of the front door; the lit corridor is behind it (+Y). Door 10 wide, 21 high, hinge at x=-5."""
    R = {}; wall = mat("wall", srgb("#4d5f5e"), rough=.9, noise=.35, bump=(7, .3, "noise")); wood = mat("dwood", srgb("#5a3018"), rough=.42, noise=.45, bump=(5, .25, "noise"), coat=.25); dk = mat("frame", srgb("#33190c"), rough=.5, noise=.4, bump=(5, .3, "noise")); br = mat("brass", srgb("#b98a3a"), rough=.28, metal=1.)
    box((-22, 0, 0), (-5.7, 1.2, 30), wall); box((5.7, 0, 0), (22, 1.2, 30), wall); box((-6, 0, 21.8), (6, 1.2, 30), wall)
    for a, b in (((-5.8, -.35, 0), (-5.02, 1.4, 21.9)), ((5.02, -.35, 0), (5.8, 1.4, 21.9)), ((-5.8, -.35, 21.12), (5.8, 1.4, 21.95))): box(a, b, dk, .08)
    fl = mat("tiles", srgb("#5c5048"), rough=.14, noise=.35, spec=.6); 
    for i in range(-5, 5):
        for j in range(-8, 1): box((i * 4.4 + .04, j * 4.4 + .04, -.3), (i * 4.4 + 4.36, j * 4.4 + 4.36, 0), fl, .05)
    box((-22, 1.2, -.3), (22, 24, -.001), mat("cfloor", srgb("#8a7a66"), rough=.3)); box((-22, 24, 0), (22, 24.5, 30), mat("cwall", srgb("#a08a68"), rough=.9, emit=(1., .62, .28), estr=.09)); box((-22.5, -40, 0), (-22, 24, 30), wall); box((-22, -40, 30), (22, 24, 30.4), wall)
    R["hinge"] = h = empty((-5., .5, 0)); gap = .62; box((0, -.35, gap), (10, .35, 21.1), wood, .06, h)
    for zz in ((2.0, 8.6), (9.8, 13.6), (14.8, 19.8)):
        for x in ((.9, 4.7), (5.3, 9.1)):
            for lo, hi in (((x[0], -.50, zz[0]), (x[1], -.34, zz[0] + .28)), ((x[0], -.50, zz[1] - .28), (x[1], -.34, zz[1])), ((x[0], -.50, zz[0]), (x[0] + .28, -.34, zz[1])), ((x[1] - .28, -.50, zz[0]), (x[1], -.34, zz[1]))): box(lo, hi, wood, .07, h)
            box((x[0] + .7, -.44, zz[0] + .7), (x[1] - .7, -.34, zz[1] - .7), wood, .09, h)
    # lever handle on a plate
    box((8.95, -.46, 9.0), (9.75, -.34, 11.9), br, .06, h); R["lever"] = lv = empty((9.35, -.5, 10.9), h); v, f, _, _ = uvsphere(1., 24, 16); meshobj(v * (.24, .42, .24), f, br, None, lv); hand([((0, -.35, 0), (-.3, -.42, 0), .15, .15, .1), ((-.3, -.42, 0), (-1.7, -.40, -.04), .15, .12, .1)], br, .03, lv)
    v2, f2, T2, _ = uvsphere(.16, 20, 14); meshobj(v2, f2, mat("hole", (.002,) * 3), None, h).location = (9.35, -.42, 9.55)
    box((3.9, -.44, 16.9), (6.1, -.34, 17.0), br, .02, h)
    # toran over the door: marigold and leaves; mat and slippers on the floor
    fm = flower(); 
    for i in range(23): x = -5.6 + i * .51; o = link(bpy.data.objects.new("f", fm)); o.location = (x, -.55, 21.0 - .55 * abs(math.sin(i * math.pi / 5.5))); o.scale = (.32,) * 3; o.rotation_euler = (i, i * 2, i * 3)
    leaf = mat("leaf", srgb("#24401c"), rough=.5)
    for i in range(12): v3, f3, _, _ = uvsphere(1., 16, 12); o = meshobj(v3 * (.22, .03, .75), f3, leaf); o.location = (-5.35 + i * .97, -.56, 19.75); o.rotation_euler = (0, .1 * math.sin(i * 5), 0)
    M = ripple(80, 50, 7.4, 3.4, .015, 8); M[..., 1] -= 2.6; M[..., 2] += .09; sheet(M, mat("mat", srgb("#6a3a22"), rough=1., noise=.4, bump=(40, .8, "wave")), None, .1)
    sl = mat("slip", srgb("#27303f"), rough=.6); st = mat("strap", srgb("#8a2020"), rough=.6)
    for x, r in ((-7.6, .2), (-6.6, .05)):
        e = empty((x, -3.6, .16)); e.rotation_euler = (0, 0, r); v, f, _, _ = uvsphere(1., 32, 20); meshobj(np.sign(v) * np.abs(v) ** .8 * (.44, 1.15, .13), f, sl, None, e); hand([((-.36, -.1, .05), (0, -.55, .36), .07, .07, .05), ((.36, -.1, .05), (0, -.55, .36), .07, .07, .05), ((0, -.55, .36), (0, -.85, .1), .06, .05, .05)], st, .03, e)
    R["back"] = light("AREA", (0, 13, 5), 15000, (1., .70, .38), 5., (0, 0, 1.)); R["back2"] = light("AREA", (0, 6.5, 1.0), 1500, (1., .72, .42), 6., (0, -3, .1), sizey=1.2); R["cool"] = light("AREA", (-12, -20, 22), 5200, (.42, .58, 1.), 9., (0, 0, 9)); R["rim"] = light("AREA", (15, -8, 16), 1700, (.45, .6, 1.), 4., (0, 0, 10))
    leg = mat("leg", srgb("#6d7078"), rough=.6, sss=.1); sar = mat("legsar", srgb("#5a0f18"), rough=.8, sheen=.3); R["feet"] = ft = empty((0, 0, 0))
    for sx in (-1, 1):
        x = sx * .95; hand([((x, 2.9, .30), (x + sx * .12, 1.65, .20), .30, .26, .1), ((x, 2.9, .35), (x, 3.0, 3.), .30, .42, .2)] + [((x + sx * .12 + (i - 2) * .115, 1.72, .17), (x + sx * .16 + (i - 2) * .13, 1.40 + .05 * abs(i - 2 + sx), .11), .085, .07, .05) for i in range(5)], leg, .035, ft)
    nm_ = mat("toenail", srgb("#b9a39a"), rough=.25, coat=.6); sil = mat("silver", srgb("#c9c9cf"), rough=.18, metal=1.)
    for sx in (-1, 1):
        x = sx * .95
        for i in range(5): nail(ft, Vector((x + sx * .16 + (i - 2) * .13, 1.43 + .05 * abs(i - 2 + sx), .19)), (0, -1, -.1), (0, 0, 1), nm_, .045)
        for k in range(18): a_ = k / 18 * 2 * math.pi; v_, f_, _, _ = uvsphere(.07, 10, 8); o = meshobj(v_, f_, sil, None, ft); o.location = (x + .40 * math.cos(a_), 2.9 + .36 * math.sin(a_), .62 + .05 * math.sin(a_ * 3))
    P = np.empty((90, 20, 3)); a = np.linspace(0, 2 * math.pi, 90); 
    for j in range(20): rr = 1. + .06 * np.sin(a * 14 + j * .3) + .06 * (19 - j) / 19; P[:, j] = np.stack([2.0 * np.cos(a) * rr, 3.0 + 1.1 * np.sin(a) * rr, np.full(90, .75 + j * .9)], 1)
    sheet(P, sar, ft); return R
_F = {}
def flower():
    """One marigold: ruffled petals round a ball."""
    r = np.random.default_rng(2); V, F, o = [], [], 0; n = 90; k = np.arange(n) + .5; ph = np.arccos(1 - 2 * k / n); th = math.pi * (1 + 5 ** .5) * k; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    u = np.linspace(-1, 1, 6); w = np.linspace(0, 1, 5); U, W_ = np.meshgrid(u, w, indexing="ij")
    for d in D:
        a = np.cross(d, r.normal(size=3)); a /= np.linalg.norm(a); b = np.cross(d, a); wd = .30 * np.sin(np.clip(W_ * 1.1 + .25, 0, 1.4) * 2.2) ; p = d[None, None] * (.45 + .55 * W_)[..., None] + a[None, None] * (U * wd)[..., None] + b[None, None] * (.22 * W_ ** 2 + .05 * np.sin(U * 7) * W_)[..., None]
        i, j = np.meshgrid(np.arange(5), np.arange(4), indexing="ij"); q = i * 5 + j; V.append(p.reshape(-1, 3)); F.append(np.stack([q, q + 1, q + 6, q + 5], -1).reshape(-1, 4) + o); o += 30
    v = np.concatenate(V); c = np.array(srgb("#f08a0c")) * (.35 + .75 * np.clip((np.linalg.norm(v, axis=1) - .4) / .6, 0, 1))[:, None]; me = bpy.data.meshes.new("fl"); setmesh(me, v, np.concatenate(F).astype(np.int32), c.astype(np.float32)); me.materials.append(mat("petal", attr=True, rough=.75, sss=.15)); return me
def photoset(img):
    R = {}; wall = mat("wall", srgb("#4a3f38"), rough=.92, noise=.3, bump=(6, .3, "noise")); box((-14, 1, -14), (14, 1.4, 14), wall); g = mat("gold", srgb("#7a5420"), rough=.35, metal=.85, bump=(14, .5, "noise")); w, h = 2.0, 2.5
    for lo, hi in (((-w - .4, 0.55, h), (w + .4, 1, h + .4)), ((-w - .4, 0.55, -h - .4), (w + .4, 1, -h)), ((-w - .4, 0.55, -h), (-w, 1, h)), ((w, 0.55, -h), (w + .4, 1, h))): box(lo, hi, g, .10)
    m = bpy.data.materials.new("ph"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(img); b = N["Principled BSDF"]; K.new(tx.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .35; b.inputs["Coat Weight"].default_value = .6; b.inputs["Coat Roughness"].default_value = .08; R["tex"] = tx
    o = meshobj(np.array([[-w, .8, -h], [w, .8, -h], [w, .8, h], [-w, .8, h]]), np.array([[0, 1, 2, 3]], np.int32), m, None, None, False); uv = o.data.uv_layers.new(); uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    fm = flower(); r = np.random.default_rng(3); fm2 = fm.copy(); fm2.materials[0] = mat("petal2", srgb("#c9550a"), rough=.75)
    pts = [];  # garland: from the top corners, hanging in a U
    for t in np.linspace(-1, 1, 41): pts.append((t * (w + .28), .34 - .12 * (1 - t * t), h + .25 - 4.1 * (1 - abs(t) ** 2.6)))
    for i, p in enumerate(pts): o = link(bpy.data.objects.new("f", fm if i % 3 else fm2)); o.location = p; o.scale = (.27 + .03 * r.random(),) * 3; o.rotation_euler = r.random(3) * 6
    for sx in (-1, 1):
        for i in range(6): o = link(bpy.data.objects.new("f", fm if i % 2 else fm2)); o.location = (sx * (w + .34), .35, h - .1 - i * .5); o.scale = (.24,) * 3; o.rotation_euler = r.random(3) * 6
    wood = mat("sh", srgb("#3c2212"), rough=.45, bump=(4, .3, "wave")); box((-4.5, -1.6, -4.3), (4.5, 1, -4.0), wood, .06); cl = mat("clay", srgb("#7a3b1e"), rough=.7); R["fl"] = []
    for x in (-1.75, 1.75):
        v, f, T, _ = uvsphere(1., 40, 24); p = v * (.62, .5, .30); p[:, 2] = np.where(p[:, 2] > .05, .05 + .02 * (np.hypot(p[:, 0], p[:, 1]) > .3), p[:, 2]); meshobj(p, f, cl).location = (x, -.7, -3.72); fv = v * (.11, .11, .32); fv[:, 0] *= np.clip(1.25 - (v[:, 2] + 1) * .55, .05, 2); fv[:, 1] *= np.clip(1.25 - (v[:, 2] + 1) * .55, .05, 2)
        fo = meshobj(fv, f, mat("flame", (0, 0, 0), emit=(1., .42, .08), estr=14.)); fo.location = (x, -.95, -3.35); li = light("POINT", (x, -1.05, -3.1), 150, (1., .52, .20), .12); R["fl"].append((fo, li))
    R["cool"] = light("AREA", (-7, -9, 6), 700, (.4, .55, 1.), 3., (0, 1, 0)); return R
def ghosthand(parent, m, nm):
    """Pale fingers coming round the door's edge (edge along Z, front face towards -Y), red bangles on the wrist."""
    C = [((.42, 1.0, -.1), (.32, .55, .0), .30, .32, .2)]; tips = []
    for i in range(4):
        z = .50 - i * .32; r = .125 - .008 * abs(i - 1.2); sp = (1.5 - i) * .07; ln = 1. - .13 * abs(i - 1.4); a, b, c, d = (.40, .50, z * .8), (.16, -.40, z + sp * .4), (-.38 * ln, -.86, z + sp), (-.92 * ln, -.50, z + sp * 1.3 - .05)
        C += [(a, b, r * 1.05, r * .95, .10), (b, c, r * .88, r * 1.06, .04), (c, d, r * .92, r * .60, .05)]; tips.append((d, c))
    C += [((.18, 1.7, -.25), (.42, 1.0, -.1), .22, .27, .2), ((-.45, 3.2, -.6), (.18, 1.7, -.25), .27, .22, .2)]; o = hand(C, m, .024, parent)
    for d, c in tips: v = (Vector(d) - Vector(c)).normalized(); n = Vector((-abs(v.y), -abs(v.x), 0)).normalized(); nail(parent, Vector(d) + v * .05 + n * .062, v, n, nm, .060)
    return o
