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
    # corridor outside
    box((-12, 0, -.3), (12, 9, 0), fl); box((-12, 0, 11), (12, 9, 11.4), wm); box((-12.4, 0, 0), (-12, 9, 11), wm); box((12, 0, 0), (12.4, 9, 11), wm)
    box((-12, 8.6, 0), (-4.5, 9, 11), wm); box((4.5, 8.6, 0), (12, 9, 11), wm); box((-4.5, 8.6, 0), (4.5, 9, 2.8), wm); box((-4.5, 8.6, 9.6), (4.5, 9, 11), wm)
    for x in (-4.5, 0, 4.5): box((x - .12, 8.5, 2.8), (x + .12, 8.7, 9.6), M["black"])
    box((-4.5, 8.5, 6.1), (4.5, 8.7, 6.3), M["black"]); box((-4.6, 8.3, 2.6), (4.6, 8.9, 2.85), M["black"])
    # the city: dark towers full of lit windows
    rng = np.random.default_rng(3); tw = mat("tower", srgb("#0b1018"), rough=.9); lw = mat("litw", (0, 0, 0), emit=(1., .75, .35), estr=4.)
    for i in range(9):
        x0 = -16 + i * 4.2 + rng.uniform(-.5, .5); h = rng.uniform(10, 26); y = 30 + rng.uniform(0, 10); box((x0, y, -10), (x0 + 3.6, y + 3, h), tw)
        for gx in range(4):
            for gz in range(int(h + 10) // 2):
                if rng.random() < .45: box((x0 + .3 + gx * .85, y - .05, -9 + gz * 2), (x0 + .7 + gx * .85, y, -8.3 + gz * 2), lw)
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
def add(n, t0, t1, cam, cast, **k): SH.append((n, t0, t1, SW.shot(t0, t1, cam, cast, **k)))
add("d1", 0, 2.0, onhead("rider", (6.2, 5.6), 0, -.9, 40, 2.4), {"rider": dict(RD)}, anim=holdbag)                                          # "मैडम… आपका ऑर्डर"
add("d2", 2.0, 3.6, onhead("rider", (5.6, 5.0), .2, .1, 50, 1.6), {"rider": dict(RD, hy=lambda u: .25 * math.sin(u * 3), hp=.1)})
add("d3", 3.6, 5.2, onhead("rider", (4.6, 4.2), -.2, .1, 52, 1.6), {"rider": dict(RD, hr=.25)})
add("d4", 5.2, 7.0, onhead("rider", (4.4, 3.8), .3, .1, 50, 1.6), {"rider": dict(RD, hy=lambda u: -.5 * SS(0, .6, u), lean=(.35, 0))})        # "घर में… और कोई है?"
add("d5", 7.0, 8.6, FX((0, -2.5, 5.8), (0, -2.5, 5.8), (-4, -16, 3.8), (1, -16, 4.2), 32), {}, props=lambda R: (R["lamp"].data.__setattr__("energy", 3500), light("AREA", (0, -9, 11.5), 1400, (1., .8, .6), 6., (0, -9, 0))))                                                   # you look back: empty room
add("d6", 8.6, 10.2, onhead("rider", (5.8, 5.2), .3, -.9, 40, 2.4), {"rider": dict(RD, hr=-.15)}, anim=holdbag)                               # "आपकी रात अच्छी गुज़रे"
def gap(R, C, t, u):
    R["door"].rotation_euler = (0, 0, -.72 + .06 * SS(0, 1, u)); d = C["rider"]; reach(d, "Left", (1.35, -2.4, 6.7 - .15 * u))
add("d7", 10.2, 12.0, FX((3.6, -6.0, 7.3), (3.3, -5.2, 7.2), (1.6, .6, 6.9), (1.6, .6, 6.9), 40), {"rider": dict(RD, at=(1.8, .4), face=.25, lean=(.22, 0), hy=.2)}, anim=gap)   # he grips the door through the gap
add("d8", 12.0, 13.6, onhead("rider", (2.6, 2.1), 0, .05, 55, 1.4), {"rider": dict(RD, hr=lambda u: .35 * SS(0, 1, u))})                           # "ठीक है?"
add("d9", 13.6, 17.0, onhead("rider", (3.4, 2.6), 0, .05, 50, 1.4), {"rider": dict(RD, hr=.35, hy=lambda u: .1 * math.sin(u * 5))})               # the choice + countdown
add("d10", 17.0, 18.6, FX((-26.5, -5.5, 4.8), (-26.5, -4.2, 4.6), (-26.5, 0, 4.5), (-26.5, 0, 4.5), 40), {},
    props=lambda R: arm(R, (-24.5, -4.5, 2.0), (-26.2, -1.2, 4.0)))                                                                             # your hand on the lock
add("d11", 18.6, 20.6, onhead("rider", (6.6, 6.2), 0, -.9, 40, 2.4), {"rider": dict(RD)}, anim=holdbag)                                       # "दो सौ रुपये हुए" -> loops to d1
import shots as _sh
_sh.SHOTS[:] = SH
