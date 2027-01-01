"""Hindi remake of offair.exe's "delivery at the door" POV reel: you open the door, a grinning delivery guy in a yellow raincoat.
REEL=dlv SHOTMOD=shots_dlv python3 render3d.py <frames> [shots]"""
import os, math, numpy as np
os.environ.setdefault("REEL", "dlv")
from shots_w6 import *
import shots_w6 as SW
from dance import capsule
from shots_w6 import M, PALE, mk, FX, onhead, headpt, SS
from shots import light, box, mat, srgb, empty, meshobj, nz, mix
import bpy
# ------------------------------------------------------------------ the delivery guy
_P0 = SW.P
YEL = None
def plaid():
    m = bpy.data.materials.new("plaid"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    c = N.new("ShaderNodeTexChecker"); c.inputs["Scale"].default_value = 44; c.inputs["Color1"].default_value = (*srgb("#e8b41c"), 1); c.inputs["Color2"].default_value = (*srgb("#cf9a14"), 1)
    K.new(c.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .6; return m
def torus_(R, r, n=40, m=8, sx=1., sz=1.):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); bb = np.linspace(0, 2 * math.pi, m, endpoint=False); A_, B_ = np.meshgrid(a, bb, indexing="ij")
    v = np.stack([(R + r * np.cos(B_)) * np.cos(A_) * sx, r * np.sin(B_), (R + r * np.cos(B_)) * np.sin(A_) * sz], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij"); f = np.stack([i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m], -1).reshape(-1, 4).astype(np.int32); return v, f
def hoodmesh(scale=1., peak=.07, flare=.75):
    """a raincoat hood around the head (head-local: x right, -y forward, z up): open in front, peaked at the top, falling to the shoulders"""
    nt, nf = 64, 128; th = np.linspace(-1.25, 1.52, nt); ph = np.linspace(-math.pi, math.pi, nf, endpoint=False)
    EA, EB, EC = .64, .86, -.14                                                                  # the face opening, an ellipse in (angle from front, elevation)
    def pos(t, p):
        r = 1. + (flare * (-.35 - t) if t < -.35 else 0.)
        x, y, z = math.cos(t) * math.cos(p) * 1.3 * r, math.cos(t) * math.sin(p) * 1.22 * r, math.sin(t) * 1.28
        df = (p + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi
        z += peak * math.exp(-(df / .55) ** 2) * max(0., math.sin(t)) ** 4 + .03 * max(0., math.sin(t)) ** 6
        y -= .18 * math.exp(-(df / .6) ** 2) * max(0., math.sin(t)) ** 3
        return (x * scale, (y + .28) * scale, (z + .38) * scale)
    P = np.zeros((nt, nf, 3)); inside = np.zeros((nt, nf), bool)
    for i, t in enumerate(th):
        for j, p in enumerate(ph):
            df = (p + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi; e = (df / EA) ** 2 + ((t - EC) / EB) ** 2
            if e < 1:                                                                            # pull vertices inside the opening out onto its edge
                inside[i, j] = True; k = 1 / math.sqrt(max(e, 1e-6)); df *= k; t2 = EC + (t - EC) * k; P[i, j] = pos(t2, df - math.pi / 2)
            else: P[i, j] = pos(t, p)
    v = P.reshape(-1, 3); fs = []
    for i in range(nt - 1):
        for j in range(nf):
            q = (i * nf + j, i * nf + (j + 1) % nf, (i + 1) * nf + (j + 1) % nf, (i + 1) * nf + j)
            if inside[i, j] and inside[i, (j + 1) % nf] and inside[i + 1, j] and inside[i + 1, (j + 1) % nf]: continue
            fs.append(q)
    return v, np.array(fs, np.int32)
def rider(d):
    ym = mat("rainc2", srgb("#5e4a1c"), rough=.55, sheen=.25, noise=.6, bump=(7, .6, "noise")); dk = mat("hoodin", srgb("#07080a"), rough=.95)
    sk = SW.skinm(PALE); d.limbs(ym, ym, mat("rpant", srgb("#1c1c20"), rough=.8), M["shoe"], scale=1.0); d.torso(ym, w=2.35)
    bn = d.a.data.bones
    Lsk = sum(bn[b].length for b in ("LeftUpLeg", "LeftLeg") if b in bn) * .8                      # the coat hangs from the waist to below the knees, in folds
    a_ = np.linspace(0, 2 * math.pi, 64, endpoint=False); ys = np.linspace(0, -Lsk, 14); vs = []
    for yy in ys:
        k = -yy / Lsk; r0 = 2.0 + 1.0 * k
        for aa in a_: rr = r0 * (1 + (.06 + .08 * k) * math.sin(9 * aa + 1.3 * k)); vs.append((rr * math.cos(aa), yy, rr * math.sin(aa) * .8))
    fs_ = [(i * 64 + j, i * 64 + (j + 1) % 64, (i + 1) * 64 + (j + 1) % 64, (i + 1) * 64 + j) for i in range(13) for j in range(64)]
    d.attach("LowerBack", np.array(vs, float), np.array(fs_, np.int32), ym)
    H = d.head(PALE, None, dict(jaw=.6, W=.82, gaunt=1.2, smile=1.), seed=77, black=True)
    H.off.scale = (H.off.scale[0] * .94, H.off.scale[1], H.off.scale[2] * 1.2)
    bs = H.hairm.node_tree.nodes["Principled BSDF"].inputs; bs["Base Color"].default_value = (.006, .006, .008, 1); bs["Roughness"].default_value = .7
    for kk in ("Specular IOR Level", "Coat Weight", "Sheen Weight"):
        if kk in bs: bs[kk].default_value = .1 if kk.startswith("Spec") else 0.
    bn_ = d.a.data.bones; Lt = sum(bn_[b].length for b in ("LowerBack", "Spine", "Spine1")) * 1.1; zp = mat("zip", srgb("#2a2418"), rough=.4, metal=.5)
    v, f = capsule(Lt, .1, .1, 10, 6); v[:, 2] += 2.0 + .75 * np.clip(v[:, 1] / Lt, 0, 1); d.attach("LowerBack", v, f, zp)   # front zip
    for sx in (-1, 1):                                                                               # pocket flaps
        v, f = capsule(1.0, .12, .12, 8, 6); v = v[:, [1, 0, 2]]; v[:, 0] += sx * 1.0 - .5; v[:, 1] += Lt * .3; v[:, 2] += 2.05; d.attach("LowerBack", v, f, zp)
    v, f = hoodmesh(1.0); meshobj(v, f, ym, None, H.off, False)                                   # the hood
    v, f = hoodmesh(.95); o = meshobj(v, f, dk, None, H.off, False); o.location = (0, .04, 0)       # its dark lining
    nt_ = H.skin.node_tree; N_ = nt_.nodes; bs_ = N_["Principled BSDF"]
    if bs_.inputs["Base Color"].links:
        src = bs_.inputs["Base Color"].links[0].from_socket
        wm_ = N_.new("ShaderNodeMixRGB"); wm_.inputs["Fac"].default_value = .55; wm_.inputs["Color2"].default_value = (.34, .35, .32, 1); nt_.links.new(src, wm_.inputs["Color1"])
        vo = N_.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 8.5
        cr_ = N_.new("ShaderNodeValToRGB"); cr_.color_ramp.elements[0].position = .0; cr_.color_ramp.elements[0].color = (.35, .35, .33, 1); cr_.color_ramp.elements[1].position = .02
        nt_.links.new(vo.outputs["Distance"], cr_.inputs["Fac"])
        mu = N_.new("ShaderNodeMixRGB"); mu.blend_type = "MULTIPLY"; mu.inputs["Fac"].default_value = .85; nt_.links.new(wm_.outputs["Color"], mu.inputs["Color1"]); nt_.links.new(cr_.outputs["Color"], mu.inputs["Color2"])
        nt_.links.new(mu.outputs["Color"], bs_.inputs["Base Color"])
    for ob_ in (getattr(H, "browo", None), getattr(H, "lash", None)):
        if ob_ is not None: ob_.hide_render = True
    sock = bpy.data.materials.new("socket2"); sock.use_nodes = True; Ns, Ks = sock.node_tree.nodes, sock.node_tree.links; bs2 = Ns["Principled BSDF"]
    bs2.inputs["Base Color"].default_value = (.003, .003, .004, 1); bs2.inputs["Roughness"].default_value = 1.
    lw = Ns.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5; rp = Ns.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .12; rp.color_ramp.elements[0].color = (1, 1, 1, 1)
    rp.color_ramp.elements[1].position = .58; rp.color_ramp.elements[1].color = (0, 0, 0, 1); Ks.new(lw.outputs["Facing"], rp.inputs["Fac"]); Ks.new(rp.outputs["Color"], bs2.inputs["Alpha"])
    for sx in (-1, 1): ball(1., sock, (sx * .52, -.78, -.28), (.2, .18, .3), H.off)                 # sunken cheeks
    pw = mat("pupil", (0, 0, 0), emit=(1., 1., .95), estr=12.)
    for e in H.eyes:
        L_ = e.location; ball(1., sock, (L_.x * .95, L_.y - .06, L_.z + .0), (.33, .27, .38), H.off)          # hollow socket
        ball(.042, pw, (L_.x * 1.0, L_.y - .36, L_.z - .03), parent=H.off)                                            # tiny glowing pupil
    xs = np.linspace(-.86, .86, 37); rt = np.random.default_rng(4)                                   # the stretched grin
    for x in xs:
        k = 1 - (x / .88) ** 2; z = -.42 - .16 * k + .22 * (x / .86) ** 4; th = .03 + .065 * k
        ball(1., M["black"], (x, -.84 + .5 * (x / .86) ** 2, z), (.05, .16, th), H.off)
    for x in np.linspace(-.68, .68, 19):
        k = 1 - (x / .88) ** 2; z = -.42 - .16 * k + .22 * (x / .86) ** 4 + .01 + rt.normal(0, .006)
        ball(1., mat("tooth", srgb("#cfc6a0"), rough=.5), (x, -.9 + .5 * (x / .86) ** 2, z), (.028 * rt.uniform(.8, 1.2), .1, (.035 + .02 * k) * rt.uniform(.8, 1.25)), H.off)
    jw = empty((0, 0, 0), H.off); d.jaw = jw                                                        # the jaw: a black opening that grows and a lower row of teeth that drops
    mo = ball(1., mat("mouthin", (.004, .002, .002), rough=1.), (0, -.84, -.6), (.5, .07, 1.), H.off); mo.scale = (1, 1, .01); mo.hide_render = True; d.mouth = mo
    rl = np.random.default_rng(9)
    for x in np.linspace(-.5, .5, 15):
        k = 1 - (x / .88) ** 2; z = -.42 - .16 * k + .22 * (x / .86) ** 4 - .035 + rl.normal(0, .006)
        ball(1., mat("tooth", srgb("#cfc6a0"), rough=.5), (x, -.9 + .5 * (x / .86) ** 2, z), (.026 * rl.uniform(.8, 1.2), .1, (.03 + .015 * k) * rl.uniform(.8, 1.25)), jw)
    fm = SW.skinm(PALE)
    for sd_ in ("Left", "Right"):                                                                    # long thin fingers
        hb_ = sd_ + "Hand"
        if hb_ in bn:
            Lh = bn[hb_].length
            for k_, ox in enumerate((-.24, -.08, .08, .24)):
                v, f = capsule(1.15 - .12 * abs(k_ - 1.5), .085, .055, 10, 6); v[:, 1] += Lh * .7; v[:, 0] += ox; d.attach(hb_, v, f, fm)
    v, f = SW.sph(); bb = mat("bagp", srgb("#5a3e22"), rough=.9, noise=.3)
    pass
    return H
def P(kind):
    if kind == "rider": return rider
    return _P0(kind)
SW.P = P
SW.KS["rider"] = .27
def boxobj(R):
    v, f = SW.sph(); vb = np.sign(v) * np.abs(v) ** .2; o = meshobj(vb * (.95, .62, .6), f, mat("bagp2", srgb("#4e3620"), rough=.9, noise=.35), None); o.location = (0, -50, -50); R["box"] = o
# ------------------------------------------------------------------ set: your doorway at night, corridor with a big window on the city
def flat(R):
    SW.sky(R, (.01, .02, .05)); wm = mat("corrw", srgb("#2c3f4a"), rough=.85, noise=.2); fl = mat("corrf", srgb("#3c6470"), rough=.5); inw = mat("inwall", srgb("#5a3d2a"), rough=.8, noise=.2)
    # the apartment wall with the door opening (y = 0), you stand inside
    box((-12, -.4, 0), (-2.4, 0, 12), inw); box((2.4, -.4, 0), (12, 0, 12), inw); box((-2.4, -.4, 10.6), (2.4, 0, 12), inw)
    for x in (-2.6, 2.4): box((x, -.5, 0), (x + .2, .1, 10.8), M["wood"])
    hg = empty((-2.4, -.2, 0)); R["door"] = hg; dw = mat("doorw", srgb("#3a2414"), rough=.6, noise=.2)
    box((0, -.15, .05), (4.75, .15, 10.5), dw, .04, hg); ball(.2, M["gold"], (4.3, .3, 4.2), parent=hg); hg.rotation_euler = (0, 0, -1.2)
    # open-air gallery outside your door: wet concrete floor, stained walls, a railing, the city beyond
    wet = mat("wetfl", srgb("#1e2628"), rough=.12, noise=.35, bump=(6, .25, "noise")); wst = mat("stainw", srgb("#3a4440"), rough=.9, noise=.65, bump=(5, .4, "noise"))
    box((-14, 0, -.3), (14, 8.4, 0), wet); box((-14, 0, 11), (14, 8.4, 11.4), wst); box((-14.4, 0, 0), (-14, 8.4, 11.4), wst); box((14, 0, 0), (14.4, 8.4, 11.4), wst)
    box((-14, 7.9, -.3), (14, 8.4, 2.4), wst)                                                         # parapet wall
    rl = mat("rail", srgb("#2a2c2e"), rough=.35, metal=.8)
    box((-14, 7.95, 3.9), (14, 8.25, 4.15), rl)
    for x in np.arange(-13.5, 14, .9): box((x - .05, 8.05, 2.4), (x + .05, 8.15, 3.95), rl)
    for x in (-9, 9): box((x - .5, 7.6, 0), (x + .5, 8.4, 11), wst)                                     # gallery pillars
    box((-14, 7.6, 10.2), (14, 8.4, 11), wst)                                                         # beam
    # the city: three depth layers of concrete blocks, windows lit warm, cool and TV-blue, water tanks on the roofs, haze between layers
    rng = np.random.default_rng(3)
    wcols = [((1., .62, .28), 5.), ((1., .78, .45), 4.), ((.75, .88, 1.), 3.5), ((.35, .55, 1.), 2.5), ((1., .9, .7), 4.5)]
    lms = [mat(f"win{i}", (0, 0, 0), emit=c, estr=e) for i, (c, e) in enumerate(wcols)]; dkw = mat("darkwin", srgb("#05080a"), rough=.15)
    tank = mat("tank", srgb("#101214"), rough=.6)
    def block(x0, x1, y, z1, tint, dens, sc, far):
        fm = mat(f"fac{int(x0)}_{int(y)}", srgb(tint), rough=.9, noise=.5, bump=(4, .3, "noise")); box((x0, y, -25), (x1, y + 6 * sc, z1), fm)
        fw, fh = .55 * sc, .8 * sc; nx = int((x1 - x0 - .6 * sc) // (1.1 * sc)); nz = int((z1 + 24) // (1.6 * sc))
        for gx in range(nx):
            for gz in range(nz):
                xx = x0 + .5 * sc + gx * 1.1 * sc; zz = -24 + gz * 1.6 * sc
                if rng.random() < dens: m_ = lms[rng.choice(len(lms), p=[.32, .22, .22, .1, .14])]
                elif far: continue
                else: m_ = dkw
                box((xx, y - .03, zz), (xx + fw, y, zz + fh), m_)
                if not far and rng.random() < .12: box((xx + fw * .1, y - .45, zz - .25), (xx + fw * .9, y - .03, zz + .05), fm)   # AC units / ledges
        if rng.random() < .7:
            for k in range(rng.integers(1, 3)): cx = rng.uniform(x0 + 1, x1 - 1); box((cx - .45 * sc, y + 1, z1), (cx + .45 * sc, y + 2, z1 + 1.1 * sc), tank)
    x = -40.
    while x < 40: w = rng.uniform(5, 9); block(x, x + w, rng.uniform(26, 32), rng.uniform(6, 18), rng.choice(["#2c3230", "#343028", "#28302e", "#302a26"]), .5, 1., False); x += w + rng.uniform(.6, 2.5)
    x = -80.
    while x < 80: w = rng.uniform(8, 14); block(x, x + w, rng.uniform(55, 70), rng.uniform(16, 34), "#1e2628", .42, 1.6, True); x += w + rng.uniform(1, 4)
    x = -160.
    while x < 160: w = rng.uniform(12, 22); block(x, x + w, rng.uniform(120, 150), rng.uniform(25, 60), "#141c20", .32, 2.4, True); x += w + rng.uniform(2, 6)
    for yy, al in ((45, .07), (95, .1), (170, .16)):                                                   # rain haze between the layers
        hz = mat(f"haze{yy}", srgb("#1a2a2e"), emit=(.1, .2, .22), estr=.25); nt__ = hz.node_tree; bsdf = nt__.nodes["Principled BSDF"]; bsdf.inputs["Alpha"].default_value = al
        box((-200, yy, -30), (200, yy + .1, 120), hz)
    box((-400, 260, -40), (400, 262, 300), mat("skyglow", (0, 0, 0), emit=(.05, .11, .13), estr=1.))
    mo = bpy.data.lights.new("moon", "SUN"); mo.energy = .35; mo.color = (.55, .75, .9); mob = bpy.data.objects.new("moon", mo); bpy.context.scene.collection.objects.link(mob); mob.rotation_euler = (math.radians(55), 0, math.radians(200))
    # ceiling tube light over the door
    box((-3, 1.2, 10.7), (3, 1.8, 10.95), mat("tube", (0, 0, 0), emit=(.9, 1., 1.), estr=3.)); R["tube"] = light("AREA", (0, 1.5, 10.5), 260, (.55, 1., .85), 3., (0, 1.5, 0))
    R["face"] = light("SPOT", (2.8, -3.5, 10.5), 850, (.8, .95, 1.), .25, (0, 2.6, 6.0), spot=math.radians(22))
    R["city"] = light("AREA", (0, 8, 6), 260, (.3, .75, .8), 6., (0, 0, 4)); R["rim"] = light("SPOT", (3.5, 7.5, 9.5), 2600, (.45, .8, 1.), .3, (0, 2.6, 6.5), spot=math.radians(35))
    R["rim2"] = light("SPOT", (-3.5, 7.5, 9.5), 1800, (.45, .8, 1.), .3, (0, 2.6, 6.5), spot=math.radians(35)); R["warm"] = light("AREA", (0, -4, 6), 120, (.55, .85, .8), 4., (0, 4, 5))
    # your living room behind you (for the look back)
    lm = mat("lroom", srgb("#6a4a30"), rough=.8, noise=.3); box((-10, -16, -.3), (10, -.4, 0), M["floor"]); box((-10, -16.4, 0), (10, -16, 12), lm); box((-10.4, -16, 0), (-10, -.4, 12), lm); box((10, -16, 0), (10.4, -.4, 12), lm); box((-10, -16, 12), (10, -.4, 12.3), M["wallo"])
    so = mat("sofa", srgb("#26262a"), rough=.7); box((-7, -15, 0), (0, -12.5, 2.6), so, .3); box((-7, -15.8, 2.6), (0, -15, 5.4), so, .3); ball(.9, mat("cushr", srgb("#c04a20"), rough=.8), (-1.5, -14.4, 3.2), (1, .6, .8))
    box((-6, -11, 0), (-1, -8.5, 1.8), M["wood"]); box((-8, -16.05, 5), (-2, -16, 9), M["wood"]); box((-7.6, -16.1, 5.4), (-2.4, -16.05, 8.6), mat("art", srgb("#2d5a7a"), emit=(.25, .3, .4), estr=.3))
    ball(1.1, mat("sunart", srgb("#d04020"), emit=(.8, .2, .1), estr=.8), (-5, -16.15, 6.8), (1, .1, 1))
    box((2, -15.5, 0), (2.3, -15.2, 6.5), M["black"]); ball(1., mat("shade", (0, 0, 0), emit=(1., .8, .5), estr=2.5), (2.15, -15.35, 7.2), (.9, .9, 1.1)); R["lamp"] = light("POINT", (2.15, -14.6, 7.0), 700, (1., .7, .4), .5)
    box((5, -15.5, 0), (8, -12.5, 2.0), M["wood"])                                                  # shoe rack
    # the lock close-up: the inside of the door, somewhere else in the world
    box((-30.5, -.2, 0), (-25.5, .2, 9), dw);
    for z in (4.0, 5.2): ball(.45, mat("lockb", srgb("#d8c8a8"), rough=.3, metal=.3), (-26.5, -.35, z), (1, .3, 1)); box((-26.95, -.5, z - .06), (-26.05, -.4, z + .06), M["black"])
    R["lockl"] = light("AREA", (-27, -5, 6), 500, (1., .8, .6), 4., (-27, 0, 4.5))
def flat2(R): flat(R); boxobj(R)
SW.SETS["dlv"] = flat2
def arm(R, at, to, sleeve="#6a7a48"):
    """your own arm in front of the camera"""
    a, b = np.array(at, float), np.array(to, float); L_ = np.linalg.norm(b - a); v, f = capsule(L_, .55, .5, 18, 8)
    o = meshobj(v, f, mat("sleeve", srgb(sleeve), rough=.8), None); d = (b - a) / L_
    o.location = a; o.rotation_mode = "QUATERNION"; from mathutils import Vector; o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(Vector(d))
    ball(.42, SW.skinm(SW.HUM[1]), tuple(b + d * .4), (1, 1.2, .8))
# ------------------------------------------------------------------ posing an arm toward a point (after the mocap pose is applied)
from mathutils import Vector
def reach(d, side, target, bend=0.):
    arm = d.a; inv = arm.matrix_world.inverted(); tl = inv @ Vector(target); bpy.context.view_layer.update()
    for i, b in enumerate((side + "Arm", side + "ForeArm", side + "Hand")):
        if b not in arm.pose.bones: continue
        pb = arm.pose.bones[b]; h = pb.head.copy(); dv = (tl - h)
        if dv.length < 1e-4: continue
        dv.normalize()
        if bend and i == 0: dv = (dv + Vector((0, 0, -bend))).normalized()
        m = dv.to_track_quat("Y", "Z").to_matrix().to_4x4(); m.translation = h; pb.matrix = m; bpy.context.view_layer.update()
def headw(d): return headpt(d)
# ------------------------------------------------------------------ shots
RD = dict(kind="rider", clip="stand", at=(0, 2.6), face=0., mood="grin", glow=False)
def holdbag(R, C, t, u):
    if "rider" in C:
        d = C["rider"]; m = headpt(d)
        reach(d, "Right", (m[0] - 1.15, m[1] - 2.2, m[2] - 2.4)); reach(d, "Left", (m[0] + 1.15, m[1] - 2.2, m[2] - 2.4))
        pb = d.a.pose.bones; hs = [d.a.matrix_world @ pb[b].tail for b in ("RightHand", "LeftHand") if b in pb]
        if hs: c = sum(hs, Vector((0, 0, 0))) / len(hs); R["box"].location = (c.x, c.y - .1, c.z - .25)
def still(at, look, lens, amp=.012): return FX(at, at, look, look, lens, amp=amp)
SH = []
import json as _js
_J = _js.load(open("/home/claude/dlvvo/jaw.json")) if os.path.exists("/home/claude/dlvvo/jaw.json") else {"env": [], "off": {}}
def jaw_at(x):
    e = _J["env"]; i = x * 100
    if not e or i < 0 or i >= len(e) - 1: return 0.
    j = int(i); return e[j] + (e[j + 1] - e[j]) * (i - j)
def setjaw(d, o):
    if hasattr(d, "jaw"): d.jaw.location = (0, 0, -.14 * o); d.mouth.hide_render = o < .06; d.mouth.scale = (1, 1, .01 + .12 * o); d.mouth.location = (0, -.84, -.6 - .07 * o)
def add(n, t0, t1, cam, cast, **k):
    if n in _J["off"]:
        an0, off = k.get("anim"), _J["off"][n]
        def an1(R, C, t, u, an0=an0, off=off):
            if an0: an0(R, C, t, u)
            if "rider" in C: setjaw(C["rider"], jaw_at(t + off))
        k["anim"] = an1
    SH.append((n, t0, t1, SW.shot(t0, t1, cam, cast, **k)))
def money(R, C, t, u):
    holdbag(R, C, t, u); m = headpt(C["rider"]); e = (m[0] - .1 + .25 * u, m[1] - 2.9, m[2] - 2.0)        # her hand with two ₹100 notes, reaching out
    arm(R, (1.9, -5.6, 3.4), e, "#b0506a") if "armdone" not in R else None; R["armdone"] = 1
    if "note" not in R: R["note"] = box((-.36, -.02, -.17), (.36, .02, .17), mat("note100", srgb("#8a7ab0"), rough=.6, noise=.2))
    R["note"].location = (e[0] + .05, e[1] + .1, e[2] + .3); R["note"].rotation_euler = (.3, 0, .2)
def door(rot):
    def f(R, C, t, u): R["door"].rotation_euler = (0, 0, rot(u)) if callable(rot) else (0, 0, rot)
    return f
def gap2(R, C, t, u):
    R["door"].rotation_euler = (0, 0, -.72 + .06 * SS(0, 1, u)); reach(C["rider"], "Left", (1.35, -2.4, 6.7 - .15 * u))
GAP = FX((3.6, -6.0, 7.3), (3.3, -5.2, 7.2), (1.6, .6, 6.9), (1.6, .6, 6.9), 40)
GR = dict(RD, at=(1.8, .4), face=.25, lean=(.22, 0), hy=.2)
LR = lambda a, b, c, d_: FX(a, b, c, d_, 30)
def lroom(R, C, t, u):
    R["lamp"].data.energy = 3500
    if "ldone" not in R: light("AREA", (0, -9, 11.5), 1400, (1., .8, .6), 6., (0, -9, 0)); box((-10.05, -12.5, 0), (-9.95, -9.2, 8.5), mat("darkdoor", srgb("#010101"), rough=1.)); R["ldone"] = 1
add("p1", 0, 1.4, onhead("rider", (6.2, 5.6), 0, -.9, 40, .35), {"rider": dict(RD)}, anim=holdbag)                                  # "मैम… आपका पिज़्ज़ा"
add("p2", 1.4, 2.95, onhead("rider", (5.0, 4.5), .25, -.3, 46, .35), {"rider": dict(RD, hr=.12)}, anim=holdbag)                    # "इसके… दो सौ रुपये"
add("p3", 2.95, 4.5, onhead("rider", (7.2, 6.6), -.15, -1.0, 38, .5), {"rider": dict(RD)}, anim=money)                               # she hands over the money
add("p4", 4.5, 6.2, onhead("rider", (4.6, 4.2), -.2, .1, 52, .35), {"rider": dict(RD, hr=.25)})
add("p5", 6.2, 8.5, onhead("rider", (4.4, 3.8), .3, .1, 50, .35), {"rider": dict(RD, hy=lambda u: -.3 * SS(0, .6, u), lean=lambda u: (.35 * SS(0, .8, u), 0))})   # "क्या मैं… बाथरूम…"
add("p6", 8.5, 10.6, GAP, {"rider": dict(GR, lean=(.05, 0))}, anim=door(lambda u: -.9 + .2 * SS(0, 1, u)))                          # "ओह… सॉरी…" she starts closing the door
add("p7", 10.6, 13.1, onhead("rider", (3.2, 2.7), 0, .05, 55, .35), {"rider": dict(RD, hr=lambda u: .3 * SS(0, 1, u))})           # "माय टॉयलेट… ब्रोकन"
add("p8", 13.1, 15.0, onhead("rider", (5.8, 5.2), .3, -.9, 40, .35), {"rider": dict(RD, hr=-.15)}, anim=holdbag)                    # "ओह… कोई बात नहीं"
add("p9", 15.0, 17.1, onhead("rider", (4.6, 4.1), -.35, .05, 50, .35), {"rider": dict(RD, hr=.1)})
add("p10", 17.1, 19.2, onhead("rider", (4.2, 3.6), .35, .1, 50, .35), {"rider": dict(RD, hy=lambda u: -.55 * SS(0, .6, u), lean=(.35, 0))})   # "क्या घर में… कोई और भी है?"
add("p11", 19.2, 21.0, LR((0, -2.5, 5.8), (0, -2.5, 5.8), (-4, -16, 3.8), (1, -16, 4.2)), {}, anim=lroom)                           # "हाँ हाँ…" she turns
add("p12", 21.0, 23.0, LR((1.2, -6.6, 5.8), (.6, -7.6, 5.8), (-10, -11, 4.5), (-10, -10.8, 4.4)), {}, anim=lroom)                   # "आरव!" toward the dark bedroom door
add("p13", 23.0, 25.1, onhead("rider", (4.0, 3.7), 0, .05, 52, .35), {"rider": dict(RD)})                                          # "ओके… बाय बाय…" his frozen smile
add("p14", 25.1, 26.4, LR((.6, -7.6, 5.6), (-1.6, -8.8, 5.4), (-10, -10.8, 4.4), (-10, -10.8, 4.4)), {}, anim=lroom)                # nobody answers
add("p15", 26.4, 28.4, onhead("rider", (3.6, 3.1), .1, .05, 54, .35), {"rider": dict(RD, hr=lambda u: -.35 * SS(0, 1, u))})       # "किसी ने जवाब नहीं दिया…"
add("p16", 28.4, 30.0, onhead("rider", (4.8, 4.3), -.3, .0, 48, .35), {"rider": dict(RD, hr=-.3, hy=-.1)})
add("p17", 30.0, 32.2, GAP, {"rider": dict(GR)}, anim=gap2)                                                                        # "आप घर में… अकेली हो ना…?"
add("p18", 32.2, 34.3, onhead("rider", (3.4, 2.9), -.15, .05, 54, .35), {"rider": dict(RD, hr=.2)})                                # "मैं बस दो मिनट…"
add("p19", 34.3, 36.4, GAP, {"rider": dict(GR, lean=(.3, 0))}, anim=gap2)                                                          # "…आपका बाथरूम यूज़ करूँगा…"
add("p20", 36.4, 38.3, onhead("rider", (2.9, 2.4), .1, .05, 55, .35), {"rider": dict(RD, hr=lambda u: .35 * SS(0, 1, u))})
add("p21", 38.3, 39.8, onhead("rider", (2.4, 1.9), 0, .05, 55, .35), {"rider": dict(RD, hr=.35)})                                  # "ठीक है?"
add("p22", 40.95, 44.35, onhead("rider", (3.4, 2.6), 0, .05, 50, .35), {"rider": dict(RD, hr=.35, hy=lambda u: .1 * math.sin(u * 5))})   # the choice + 3-2-1
add("p23", 44.35, 45.95, FX((-26.5, -5.5, 4.8), (-26.5, -4.2, 4.6), (-26.5, 0, 4.5), (-26.5, 0, 4.5), 40), {}, props=lambda R: arm(R, (-24.5, -4.5, 2.0), (-26.2, -1.2, 4.0), "#b0506a"))   # her hand on the lock
from shots_ar import hand_cam as _hc
def covercam(C, t, j):                                                                              # cover still: low, straight-on, head in the upper third, box at the chest
    m = headpt(C["rider"]); _hc((m[0] + .1, m[1] - 5.4, m[2] - 1.5), (m[0], m[1], m[2] - 1.15), t, 34, .6, m, 0)
add("cv", 60.0, 61.0, covercam, {"rider": dict(RD)}, anim=holdbag)
add("c1", 50.0, 52.9, onhead("rider", (2.6, 2.0), 0, .05, 55, .35), {"rider": dict(RD, hr=.3)})                                   # cold open: "आप घर में… अकेली हो ना…?"
import shots as _sh
_sh.SHOTS[:] = SH
