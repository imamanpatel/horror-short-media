"""3D character kit for Andhera Files (Blender/Cycles through bpy). One unit = one head radius; the face looks down -Y, Z is up."""
import bpy, numpy as np, ctypes, math, os, subprocess, time
from mathutils import Vector, Matrix, Euler
from skimage import measure
HERE = os.path.dirname(os.path.abspath(__file__)); SO = "/tmp/sdf.so"
if not os.path.exists(SO) or os.path.getmtime(SO) < os.path.getmtime(HERE + "/sdf.c"):
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", HERE + "/sdf.c", "-o", SO, "-lm"], check=True)
L = ctypes.CDLL(SO); FP = ctypes.POINTER(ctypes.c_float)
def _f(a): a = np.ascontiguousarray(a, np.float32); return a, a.ctypes.data_as(FP)
def sd(kind, q, pts):
    q, qp = _f(q); p, pp = _f(pts); o = np.empty(len(p), np.float32); L.points(kind, qp, pp, len(p), o.ctypes.data_as(FP)); return o
def grad(kind, q, pts, e=.004):
    g = np.stack([sd(kind, q, pts + np.eye(3)[i] * e) - sd(kind, q, pts - np.eye(3)[i] * e) for i in range(3)], 1); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
def surf(kind, q, lo, hi, h):
    lo = np.array(lo, np.float32); n = [int((b - a) / h) + 1 for a, b in zip(lo, hi)]; g = np.empty(n[0] * n[1] * n[2], np.float32)
    q, qp = _f(q); o, op = _f(lo); L.grid(kind, qp, op, ctypes.c_float(h), *n, g.ctypes.data_as(FP)); g = g.reshape(n)
    v, f, _, _ = measure.marching_cubes(g, 0.); v = (v * h + lo).astype(np.float32)
    v -= (sd(kind, q, v)[:, None] * grad(kind, q, v)).astype(np.float32) * .8; return v, f[:, ::-1].astype(np.int32)

# ------------------------------------------------------------------ blender helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (.006, .010, .022, 1); return s
def link(o, parent=None): bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def empty(loc=(0, 0, 0), parent=None): o = bpy.data.objects.new("e", None); o.location = loc; return link(o, parent)
def setmesh(me, v, f, col=None, smooth=True):
    me.clear_geometry(); n = len(f); k = f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel()); me.loops.add(n * k); me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(n, dtype=np.int32) * k)
    me.update(calc_edges=True)
    if smooth: me.shade_smooth()
    if col is not None:
        a = me.attributes.get("col") or me.attributes.new("col", "FLOAT_COLOR", "POINT"); c = np.ones((len(v), 4), np.float32); c[:, :col.shape[1]] = col; a.data.foreach_set("color", c.ravel())
def meshobj(v, f, mat, col=None, parent=None, smooth=True):
    me = bpy.data.meshes.new("m"); setmesh(me, v, f, col, smooth); me.materials.append(mat); return link(bpy.data.objects.new("o", me), parent)
def strands(P, R, mat, parent=None, obj=None):
    """P: (n, k, 3) points, R: (n, k) radii."""
    n, k = P.shape[:2]
    if obj is None or len(obj.data.curves) != n:
        hc = bpy.data.hair_curves.new("h"); hc.add_curves([k] * n); hc.materials.append(mat)
        if obj is None: obj = link(bpy.data.objects.new("hair", hc), parent)
        else: obj.data = hc
    hc = obj.data; hc.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel())
    a = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT"); a.data.foreach_set("value", R.astype(np.float32).ravel()); hc.update_tag(); return obj
def srgb(h): h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def mat(name, color=(.5, .5, .5), rough=.5, attr=False, sss=0., spec=.5, metal=0., bump=None, coat=0., sheen=0., emit=None, estr=0., noise=0., alpha=None, trans=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N, K = t.nodes, t.links; b = N["Principled BSDF"]; I = b.inputs
    I["Base Color"].default_value = (*color, 1); I["Roughness"].default_value = rough; I["Specular IOR Level"].default_value = spec; I["Metallic"].default_value = metal
    I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .03; I["Sheen Weight"].default_value = sheen; I["Transmission Weight"].default_value = trans
    if sss: b.subsurface_method = "BURLEY"; I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = (.20, .07, .035); I["Subsurface Scale"].default_value = .5
    if emit: I["Emission Color"].default_value = (*emit, 1); I["Emission Strength"].default_value = estr
    if alpha is not None: I["Alpha"].default_value = alpha
    src = None; co = N.new("ShaderNodeTexCoord")
    if attr: a = N.new("ShaderNodeAttribute"); a.attribute_name = "col"; src = a.outputs["Color"]
    if noise:
        x = N.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = 2.2; x.inputs["Detail"].default_value = 3; K.new(co.outputs["Object"], x.inputs["Vector"])
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .3; r.inputs["From Max"].default_value = .7; r.inputs["To Min"].default_value = 1 - noise; r.inputs["To Max"].default_value = 1 + noise * .5; K.new(x.outputs[0], r.inputs["Value"])
        g = N.new("ShaderNodeVectorMath"); g.operation = "SCALE"; K.new(r.outputs[0], g.inputs["Scale"])
        if src: K.new(src, g.inputs[0])
        else: g.inputs[0].default_value = color
        src = g.outputs[0]
    if src: K.new(src, I["Base Color"])
    if bump:
        sc, st, kind = bump; x = N.new("ShaderNodeTexNoise" if kind == "noise" else "ShaderNodeTexWave")
        x.inputs["Scale"].default_value = sc; x.inputs["Detail"].default_value = 2; K.new(co.outputs["Object"], x.inputs["Vector"])
        if kind == "wave": x.inputs["Distortion"].default_value = 1.
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = st; bp.inputs["Distance"].default_value = .02; K.new(x.outputs[0], bp.inputs["Height"]); K.new(bp.outputs[0], I["Normal"])
    return m
def light(kind, loc, energy, color=(1, 1, 1), size=1., target=None, parent=None, spot=None, sizey=None):
    l = bpy.data.lights.new("l", kind); l.energy = energy; l.color = color
    if kind == "AREA":
        l.size = size
        if sizey: l.shape = "RECTANGLE"; l.size_y = sizey
    else: l.shadow_soft_size = size
    if spot: l.spot_size = spot; l.spot_blend = .6
    o = link(bpy.data.objects.new("l", l), parent); o.location = loc
    if target is not None: aim(o, target)
    return o
def aim(o, target, roll=0.): d = Vector(target) - Vector(o.location); q = d.to_track_quat("-Z", "Y"); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion()
def camera(loc, target, lens=50, f=None, focus=None, roll=0.):
    s = bpy.context.scene
    if not s.camera: s.camera = link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))); s.camera.data.sensor_fit = "VERTICAL"; s.camera.data.sensor_height = 36
    c = s.camera; c.location = loc; aim(c, target, roll); c.data.lens = lens; c.data.dof.use_dof = f is not None
    if f: c.data.dof.aperture_fstop = f; c.data.dof.focus_distance = (Vector(focus if focus is not None else target) - Vector(loc)).length
    return c
def box(lo, hi, m, bevel=0., parent=None):
    lo, hi = np.array(lo, float), np.array(hi, float); v = np.array([[lo[0] if i & 1 == 0 else hi[0], lo[1] if i & 2 == 0 else hi[1], lo[2] if i & 4 == 0 else hi[2]] for i in range(8)])
    f = np.array([[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]], np.int32); c = (lo + hi) / 2; o = meshobj(v - c, f, m, None, parent, False); o.location = c
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3; o.data.shade_smooth(); 
    return o
def uvsphere(r=1., nu=64, nv=40):
    """Pole along -Y; also returns the polar angle of each vertex."""
    th = np.linspace(0, math.pi, nv); ph = np.linspace(0, 2 * math.pi, nu, endpoint=False); T, H = np.meshgrid(th, ph, indexing="ij")
    v = np.stack([np.sin(T) * np.cos(H), -np.cos(T), np.sin(T) * np.sin(H)], -1).reshape(-1, 3) * r
    i, j = np.meshgrid(np.arange(nv - 1), np.arange(nu), indexing="ij"); a = i * nu + j; b = i * nu + (j + 1) % nu
    return v, np.stack([a, b, b + nu, a + nu], -1).reshape(-1, 4).astype(np.int32), T.ravel(), H.ravel()
def setup(w, h, spp):
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_quality = "FAST"; c.denoising_prefilter = "FAST"
    c.use_light_tree = False; c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 3; c.transparent_max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12
    s.cycles_curves.shape = "RIBBONS"; s.render.resolution_x = w; s.render.resolution_y = h; s.render.use_persistent_data = True; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.compression = 15; return s
def shoot(path): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ people
EYE = np.array([.365, -.70, .02]); ER = .275
DEF = dict(up=.66, lo=.46, open=0., W=1., smile=0., brow=0., jaw=1., nose=1., fem=0., gaunt=0., knit=0.)
def hp(p): return [p[k] for k in ("up", "lo", "open", "W", "smile", "brow", "jaw", "nose", "fem", "gaunt", "knit")]
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def smooth(a, b, x): return float(ss(a, b, x))
SKIN = dict(base="#b9794f", lip="#9a4f42", flush="#b85a3c", dark="#5a3222")
DEAD = dict(base="#8b949c", lip="#4a4a55", flush="#6d7482", dark="#23262e")
MAAS = dict(base="#a96f4c", lip="#8e4238", flush="#a9583c", dark="#52301f")

def skincolor(v, p, pal, rng=np.random.default_rng(4)):
    B, Li, F, D = [np.array(srgb(pal[k])) for k in ("base", "lip", "flush", "dark")]; ax = np.abs(v[:, 0]); y, z = v[:, 1], v[:, 2]
    c = np.repeat(B[None], len(v), 0); mixc = lambda c, C, w: c + (C - c) * w[:, None]
    g = lambda cx, cy, cz, r: np.exp(-((ax - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / r ** 2)
    c = mixc(c, F, .55 * g(.46, -.78, -.32, .24) + .45 * g(0, -1.1, -.28, .16) + .35 * g(.95, .1, 0, .3))
    d = np.sqrt((ax - EYE[0]) ** 2 + (y - EYE[1]) ** 2 + (z - EYE[2]) ** 2); c = mixc(c, D, .22 * np.exp(-((d - .31) / .06) ** 2) * (y < -.6)); c = mixc(c, D * .6, .8 * ss(.292, .280, d) * (y < -.6))
    mw = .22 * p["W"]; op = p["open"]; t = np.clip(ax / mw, 0, 1); th = np.sqrt(1 - t * t); mz = -.62 + p["smile"] * t * t * .07
    lip = ss(1.04, .90, ax / mw) * ss(mz + .030 + .036 * th + op * .05 * th, mz + .012 + .036 * th + op * .05 * th, z) * ss(mz - .046 - .046 * th - op * .24 * th, mz - .028 - .046 * th - op * .24 * th, z) * (y < -.68); c = mixc(c, Li, .8 * lip)
    ins = (y > -.835 + .62 * ax ** 2 + .035) & (np.abs(z - mz + op * .095) < .14 * op * th + .012) & (ax < mw) & (y < -.42); c[ins] = np.array(srgb("#2a0b0b"))
    if not p["fem"]: c = mixc(c, D, .16 * ss(-.40, -.62, z) * ss(-1.25, -1.0, z) * ss(.1, -.3, y))
    return c.astype(np.float32)

class Head:
    """A head on a pivot at the neck. pal: palette, black: solid black eyes, groom: 'boy' | 'maa' | None"""
    def __init__(s, parent=None, pal=SKIN, black=False, groom="boy", seed=1, h=.026, base=None, wet=0., n=9000):
        s.par = {**DEF, **(base or {})}; s.pal, s.black, s.h, s.last = pal, black, h, None
        s.pivot = empty((0, 0, 0), parent); s.off = empty((0, 0, 0), s.pivot)
        s.skin = mat("skin", rough=.46 if not wet else .28, attr=True, sss=.22, spec=.45, bump=(38, .10, "noise"), noise=.12)
        s.ob = link(bpy.data.objects.new("head", bpy.data.meshes.new("head")), s.off); s.ob.data.materials.append(s.skin)
        s.hairm = mat("hair", srgb("#140d0a") if pal is not DEAD else srgb("#0b0c10"), rough=.38, spec=.6); s.eyes = []; s.eyem = mat("eye", attr=True, rough=.12, spec=.6, coat=1.)
        v, f, T, H = uvsphere(ER, 72, 72); bulge = np.exp(-(T / .36) ** 4) * .05; v2 = v * (1 + bulge[:, None]); rn = np.random.default_rng(3); ph = np.interp(H, np.linspace(0, 6.3, 90), rn.random(90))
        if black: col = np.tile(np.array([.004, .004, .005]), (len(v), 1)); col[T < .075] = (1.6, .05, .02)
        else:
            scl = np.array(srgb("#efe6da")) * (1 - .35 * ss(.7, 1.5, T))[:, None] + np.array([.25, .02, .01]) * (.5 * ss(.8, 1.5, T))[:, None]
            ir = np.array(srgb("#4a2512")) * (.55 + 1.1 * ph[:, None]) * (1 - .3 * ss(.3, .46, T))[:, None]; col = np.where((T < .47)[:, None], ir, scl); w = np.exp(-((T - .47) / .035) ** 2)[:, None]; col = col * (1 - .85 * w)
            col[T < .20] = (.002, .002, .002)
        for sx in (-1, 1): e = meshobj(v2, f, s.eyem, col.astype(np.float32), s.off); e.location = EYE * (sx, 1, 1); s.eyes.append(e)
        s.browo = s.lash = None; s.groom = groom; s.rng = np.random.default_rng(seed); s.wet = wet
        s.teeth = meshobj(*_teeth(), mat("teeth", srgb("#d9cdb4") if not black else srgb("#8d8672"), rough=.25, spec=.6), None, s.off)
        s.face(); s.hair(n) if groom else None
    def face(s, **k):
        p = {**s.par, **k}; key = tuple(round(x, 3) for x in hp(p))
        if key == s.last: return
        s.last = key; q = hp(p); v, f = surf(0, q, (-1.12, -1.28, -1.95), (1.12, 1.22, 1.32), s.h); setmesh(s.ob.data, v, f, skincolor(v, p, s.pal)); s.teeth.location = (0, 0, -p["open"] * .0); s.teeth.hide_render = p["open"] < .12
        s.brows(q, p); s.lashes(p)
    def brows(s, q, p):
        r = np.random.default_rng(7); n = 260; P = np.empty((2 * n, 5, 3)); u = r.random(n); w = (r.random(n) - .5) * (.10 - .05 * u) * (.7 if p["fem"] else 1.15)
        x = .13 + .50 * u; z = .40 + p["brow"] * .10 + .10 * np.sin(u * 2.3) - .06 * u + w + p["knit"] * (-.10 * (1 - u)); y = np.full(n, -1.2)
        for _ in range(14): y += np.clip(sd(0, q, np.stack([x, y, z], 1)), -.02, .2) * .9
        nm = grad(0, q, np.stack([x, y, z], 1)); d = np.stack([np.full(n, 1.), np.zeros(n), .55 - 1.1 * u + (r.random(n) - .5) * .5], 1); d -= (d * nm).sum(1)[:, None] * nm; d /= np.linalg.norm(d, axis=1)[:, None]
        for i in range(5): t = i / 4; P[:n, i] = np.stack([x, y, z], 1) + d * (.13 * t) + nm * (.004 + .03 * math.sin(t * 3.1) * .8)
        P[n:] = P[:n] * (-1, 1, 1); R = np.tile(np.array([.0065, .007, .006, .004, .001]), (2 * n, 1)); s.browo = strands(P, R, s.hairm, s.off, s.browo)
    def lashes(s, p):
        n = 46; u = np.linspace(-.93, .93, n); P = np.empty((2 * n, 4, 3)); r0 = ER + .035
        ax = u * .255; arch = np.sqrt(np.clip(1 - (ax - .01) ** 2 / .27 ** 2, 0, 1)); a = p["up"] * arch + .02 + ax * .10; k = np.sqrt(np.clip(r0 ** 2 - ax ** 2, 0, None)); base = np.stack([ax, -k * np.cos(a), k * np.sin(a)], 1)
        for i in range(4): t = i / 3; P[:n, i] = base + np.stack([u * .05 * t, np.full(n, -.075 * t), .055 * t * t + 0 * u], 1) * (1.5 if p["fem"] else 1.)
        P[:n] += EYE; P[n:] = P[:n] * (-1, 1, 1); s.lash = strands(P, np.tile(np.array([.007, .006, .004, .001]), (2 * n, 1)), s.hairm, s.off, s.lash)
    def look(s, x=0., z=0.):
        for e, sx in zip(s.eyes, (-1, 1)): e.rotation_euler = (-z, 0, x)
    def turn(s, yaw=0., pitch=0., roll=0.):
        piv = Vector((0, .15, -1.1)); s.pivot.location = piv; s.off.location = -piv; s.pivot.rotation_euler = Euler((pitch, roll, yaw), "XYZ")
    def hair(s, n):
        r = s.rng; q = hp(s.par); G = []
        while sum(map(len, G)) < n:
            d = r.normal(size=(n * 3, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = d * (.9, 1., .95) + (0, .1, .3)
            for _ in range(5): p -= sd(0, q, p)[:, None] * grad(0, q, p)
            x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; hl = np.interp(y, [-.9, -.55, -.30, -.12, .02, .25, 1.2], [.80, .72, .62, .22, .26, .02, -.40]) + .06 * np.sin(p[:, 0] * 9) * (y < -.4)
            if s.groom == "maa": hl = np.interp(y, [-.9, -.5, -.2, .1, 1.2], [.98, .80, .48, .1, -.3])
            G.append(p[(z > hl) & (y < 1.25)])
        p = np.concatenate(G)[:n]; nm = grad(0, q, p); k = 9; P = np.empty((n, k, 3)); P[:, 0] = p
        if s.groom == "maa": side = np.sign(p[:, 0] + 1e-6); D = np.stack([side * 1.1, np.full(n, .8), np.full(n, -.3)], 1); ln = np.full(n, .6); lift = .02 + .015 * r.random(n); cl = 200; amp = .15
        else:
            cr = np.array([.12, .45, 1.2]); D = p - cr; D /= np.linalg.norm(D, axis=1)[:, None]; fr = ss(.35, -.55, p[:, 1]) * ss(.3, .8, p[:, 2]); D += np.stack([1.0 * fr, -.75 * fr, .45 * fr], 1)
            top = ss(.45, 1., p[:, 2]); ln = (.10 + .42 * top + .06 * fr) * (.7 + .6 * r.random(n)); lift = .02 + .24 * top * (.35 + .9 * r.random(n)); cl = 330; amp = .9
            if s.wet: ln = ln * 1.35 + .12 * fr; lift *= .45; D[:, 2] -= .5 * fr
        gi = r.choice(n, cl, replace=False); own = np.empty(n, int)
        for i in range(0, n, 2000): own[i:i + 2000] = np.argmin(((p[i:i + 2000, None] - p[gi][None]) ** 2).sum(-1), 1)
        jit = r.normal(size=(cl, 3)) * .48; D = D + (jit[own] + r.normal(size=(n, 3)) * .10) * (.12 if s.groom == 'maa' else 1.); cur = p.copy()
        for i in range(1, k):
            t = i / (k - 1); g = grad(0, q, cur, .02); T = D - (D * g).sum(1)[:, None] * g; T /= np.linalg.norm(T, axis=1)[:, None] + 1e-6
            cur = cur + T * (ln / (k - 1))[:, None]; want = lift * math.sin(min(1, t * 1.25) * math.pi * .62) ** .8 + .012; e = want - sd(0, q, cur); cur = cur + g * np.clip(e, -.03, .2)[:, None]; P[:, i] = cur
        for i in range(1, k): w = amp * (i / (k - 1)) ** 1.4 * .75; P[:, i] += (P[gi[own], i] + (p - p[gi[own]]) * .25 - P[:, i]) * w
        R = .0105 * np.linspace(1, .12, k)[None] ** .7 * (.8 + .4 * r.random((n, 1))); s.hairo = strands(P, R, s.hairm, s.off)
        # dark scalp under the strands
        v, f = surf(0, q, (-1.12, -1.0, -.6), (1.12, 1.25, 1.32), .05); x, y, z = v.T; hl = np.interp(y, [-.9, -.55, -.30, -.12, .02, .25, 1.2], [.84, .77, .67, .28, .31, .07, -.35]); keep = (z > hl) & ~((np.abs(x) > .86) & (z < .3) & (np.abs(y - .1) < .22)); m = keep[f].all(1)
        v = v + grad(0, q, v) * .012; meshobj(v.astype(np.float32), f[m], s.hairm, None, s.off)
def _teeth():
    V, F, o = [], [], 0; v, f, _, _ = uvsphere(1., 16, 12)
    for sg, z in ((1, -.585), (-1, -.735)):
        for i in range(-4, 5): x = i * .047; V.append(v * (.026, .02, .036) + (x, -.76 + .9 * x * x, z)); F.append(f + o); o += len(v)
    return np.concatenate(V), np.concatenate(F)

class Body:
    """Kurta with arms. arms: [(elbow), (wrist)] left then right."""
    def __init__(s, parent=None, color="#c8841d", h=.055, folds=.11):
        s.root = empty((0, 0, 0), parent); s.h, s.folds = h, folds; s.m = mat("kurta", srgb(color), rough=.85, sheen=.35, spec=.2, bump=(95, .35, "wave"), noise=.22); s.ob = link(bpy.data.objects.new("body", bpy.data.meshes.new("body")), s.root); s.ob.data.materials.append(s.m); s.last = None
        v, f, _, _ = uvsphere(.05, 16, 10); b = mat("button", srgb("#e8d9b0"), rough=.3)
        s.bt = [meshobj(v * (1, .5, 1), f, b, None, s.root) for _ in range(3)]; s.arms()
    def arms(s, le=(-1.62, -.15, -4.1), lw=(-1.0, -1.35, -4.6), re=(1.62, -.15, -4.1), rw=(1.0, -1.35, -4.6)):
        q = [*le, *lw, *re, *rw, s.folds]; key = tuple(round(x, 3) for x in q)
        if key == s.last: return
        s.last = key; a = np.array([le, lw, re, rw]); lo = np.minimum(a.min(0) - .5, (-1.9, -.95, -5.6)); hi = np.maximum(a.max(0) + .5, (1.9, 1.3, -1.1)); v, f = surf(1, q, lo, hi, s.h); setmesh(s.ob.data, v, f)
        for i, b in enumerate(s.bt):
            p = np.array([[0., -1.4, -2.62 - .40 * i]])
            for _ in range(12): p[:, 1] += sd(1, q, p) * .9
            b.location = p[0] + (0, -.012, 0)
def hand(chains, mt, h=.02, parent=None, nails=()):
    """chains: list of (a, b, r1, r2, k)."""
    q = [len(chains)]; A = []
    for a, b, r1, r2, k in chains: q += [*a, *b, r1, r2, k]; A += [np.array(a) - max(r1, r2) - .16, np.array(a) + max(r1, r2) + .16, np.array(b) - max(r1, r2) - .16, np.array(b) + max(r1, r2) + .16]
    A = np.array(A); v, f = surf(2, q, A.min(0), A.max(0), h); return meshobj(v, f, mt, None, parent)

def sheet(P, m, parent=None, thick=0.):
    n, k = P.shape[:2]; i, j = np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing="ij"); a = i * k + j; o = meshobj(P.reshape(-1, 3), np.stack([a, a + 1, a + k + 1, a + k], -1).reshape(-1, 4).astype(np.int32), m, None, parent)
    if thick: z = o.modifiers.new("s", "SOLIDIFY"); z.thickness = thick
    return o
def saree(parent, color="#7d1420"):
    """Pallu over the head: an arch from one shoulder over the crown to the other, falling open at the front."""
    m = mat("saree", srgb(color), rough=.7, sheen=.5, bump=(60, .3, "wave"), noise=.2); gold = mat("zari", srgb("#c8963a"), rough=.35, metal=.7)
    u = np.linspace(0, 1, 170); w = np.linspace(0, 1, 60); X = np.interp(u, [0, .18, .32], [-.80, -1.42, -1.10]); Z = np.interp(u, [0, .18, .32], [-3.1, -1.75, -.35]); am = (u > .32) & (u < .68); t = (u - .32) / .36 * math.pi
    X = np.where(am, -1.10 * np.cos(t), np.where(u >= .68, -np.interp(1 - u, [0, .18, .32], [-.80, -1.42, -1.10]), X)); Z = np.where(am, -.35 + 1.72 * np.abs(np.sin(t)) ** .8, np.where(u >= .68, np.interp(1 - u, [0, .18, .32], [-3.1, -1.75, -.35]), Z))
    ker = np.ones(15) / 15; X[7:-7] = np.convolve(X, ker, "valid"); Z[7:-7] = np.convolve(Z, ker, "valid"); P = np.empty((170, 60, 3)); front = -.52 - .55 * ss(.30, .0, np.minimum(u, 1 - u))
    for j, v in enumerate(w):
        cl = 1 - .85 * v ** 4; f = .035 * np.sin(u * 70 + 5 * v) * (.3 + v) * (.4 + ss(.35, .1, np.minimum(u, 1 - u))); P[:, j] = np.stack([X * cl * (1 + f), front + (1.45 - front) * v + .03 * np.sin(u * 40), Z * (1 - .12 * v ** 3) + f * .5], 1)
    sheet(P[:, 4:], m, parent, .03); return sheet(P[:, :5], gold, parent, .04)
def phone(parent=None):
    """Slab 1.0 wide, 2.1 high; the screen faces -Y. Returns root, screen material strength node, screen corners (local)."""
    r = empty((0, 0, 0), parent); body = mat("phbody", (.012, .012, .015), rough=.25, metal=.6, coat=.5); o = box((-.5, -.045, -1.05), (.5, .045, 1.05), body, .043, r)
    cam = mat("lens", (.01, .01, .02), rough=.05, coat=1.); 
    for i, z in enumerate((.82, .58)): v, f, _, _ = uvsphere(.09, 24, 16); meshobj(v * (1, .25, 1), f, cam, None, r).location = (-.28, .05, z)
    sm = mat("screen", (.0, .0, .0), rough=.12, emit=(.42, .62, 1.), estr=1.5); s = meshobj(np.array([[-.462, -.0465, -1.0], [.462, -.0465, -1.0], [.462, -.0465, 1.0], [-.462, -.0465, 1.0]]), np.array([[0, 1, 2, 3]], np.int32), sm, None, r, False)
    return r, sm.node_tree.nodes["Principled BSDF"], s
SKINM = lambda pal=SKIN: mat("handskin", srgb(pal["base"]), rough=.48, sss=.2, spec=.4, bump=(30, .12, "noise"), noise=.18)
def nail(parent, p, d, n, m, w=.055):
    v, f, _, _ = uvsphere(1., 20, 14); o = meshobj(v * (w, .016, w * 1.35), f, m, None, parent); o.location = p; y = -Vector(n).normalized(); z = Vector(d).normalized(); x = y.cross(z); o.matrix_local = Matrix.Translation(p) @ Matrix((x, y, x.cross(y))).transposed().to_4x4(); return o
def grip(parent, m, side=1, thumb=(0., 0.), fore=((.30, .70, -1.95), (.45, 1.0, -3.2))):
    """A hand behind the phone, in phone coordinates: fingers curl round one edge, the thumb rests on the other."""
    x = lambda a: a * side; C = []
    C += [((x(.15), .44, -.95), (x(.05), .40, -.25), .33, .30, .3), ((x(fore[0][0]), *fore[0][1:]), (x(.15), .46, -.95), .26, .30, .3), ((x(fore[1][0]), *fore[1][1:]), (x(fore[0][0]), *fore[0][1:]), .25, .25, .2)]
    for i, (z, r) in enumerate(((.12, .098), (-.16, .102), (-.43, .098), (-.68, .086))):
        C += [((x(-.05), .30, z * .7 - .1), (x(-.56), .20, z), r * 1.1, r, .12), ((x(-.56), .20, z), (x(-.60), -.06, z + .02), r, r * .92, .05), ((x(-.60), -.06, z + .02), (x(-.43), -.13, z + .03), r * .92, r * .74, .05)]
    tx, tz = thumb; C += [((x(.30), .30, -.75), (x(.62), .10, -.42), .17, .135, .15), ((x(.62), .10, -.42), (x(.60 + tx * .3), -.10, -.12 + tz * .5), .135, .115, .06), ((x(.60 + tx * .3), -.10, -.12 + tz * .5), (x(.42 + tx), -.155, .12 + tz), .115, .088, .05)]
    o = hand(C, m, .022, parent); nm = mat("nail", srgb("#d9a48c"), rough=.25, coat=.4); d = Vector((x(-.18 + tx * .7), -.055, .24 + tz * .5)); nl = nail(parent, Vector((x(.43 + tx), -.235, .11 + tz)), d, (0, -1, 0), nm, .05); return o, nl
