"""Ghost maa in an abandoned haveli: one continuous low-angle dolly-in, 11 s.
REEL=hv SHOTMOD=shots_haveli R3D_FPS=24 R3D_SC=.8 python3 render3d.py <frames> hv
She walks away from camera with weight (sari and pallu trail on a spring), stops with her back to us,
only her head turns round, her white eyes open, one second of stillness, then a slow smile."""
import os, math, numpy as np
from mathutils import Vector, Matrix, Euler
os.environ["REEL"] = "hv"
import shots_w6 as SW
from shots_w6 import M, ball, skinm, mats6, box, mat, srgb, light, meshobj, empty, capsule, headpt
from shots_ar import hand_cam
import shots as _sh
import bpy

def SS(a, b, x): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3 - 2 * x)
def mix(a, b, j): return a + (b - a) * j

# ------------------------------------------------------------------ timeline
T1, D = 3.2, 2.4                 # full walk until T1, then a heavy slow-down over D seconds; feet come together at the stop
SPEED, V = .35, 3.75             # clip speed and matching ground speed (units / clip-second)
Y0 = -14.                        # where she starts; she stops near y = +2.7
TURN0, TURN1 = 5.5, 6.9          # only the head turns round
EYE0, EYE1 = 7.0, 7.28           # white eyes open
SMILE0, SMILE1 = 8.3, 9.9        # one second of stillness, then the slow smile
END = 11.0
def tw(t):                       # clip time: walks at full speed, eases to a stop
    if t <= T1: return t
    u = min(t - T1, D); return T1 + u - u * u / (2 * D)
def vel(t): return V * SPEED / .35 * (1. if t <= T1 else max(0., 1 - (t - T1) / D))

def spring(drive, w=4.2, z=.28, dt=1 / 400):   # cloth lag: a damped spring chasing the drive signal
    n = int((END + 1) / dt); th = np.zeros(n); v = 0.; x = 0.
    for i in range(n):
        tgt = drive(i * dt); a = -w * w * (x - tgt) - 2 * z * w * v; v += a * dt; x += v * dt; th[i] = x
    return lambda t: float(np.interp(t, np.arange(n) * dt, th))
GAIT = 1.63                      # one full stride cycle at this clip speed (s)
def gait(t): return math.sin(2 * math.pi * tw(t) / GAIT)
SK_TILT = spring(lambda t: -.055 * vel(t) / 3.75 + .03 * gait(t - .18) * (vel(t) / 3.75), 5.0, .25)        # hem swings back, lags the steps
SK_ROLL = spring(lambda t: .045 * math.sin(math.pi * tw(t) / GAIT - .6) * (vel(t) / 3.75), 5.0, .3)
PL_TILT = spring(lambda t: -.16 * vel(t) / 3.75 + .05 * gait(t - .3) * (vel(t) / 3.75), 3.2, .22)        # pallu trails further, settles later
PL_ROLL = spring(lambda t: .07 * math.sin(math.pi * tw(t) / GAIT - 1.1) * (vel(t) / 3.75), 3.0, .25)

# ------------------------------------------------------------------ materials
def nodes_mat(name, c0, c1, scale=6., crack=None, rough=(.75, .95), bump=.6, stain=None):
    """stone/plaster: two-tone noise, optional voronoi cracks and dark damp stains running down."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = .62
    K.new(tc.outputs["Object"], nz.inputs["Vector"]); cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c0, 1); cr.color_ramp.elements[1].color = (*c1, 1); K.new(nz.outputs["Fac"], cr.inputs["Fac"])
    col = cr.outputs["Color"]; hgt = nz.outputs["Fac"]
    if stain:                                                                                      # damp streaks: noise stretched along z
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.4, 1.4, .12); K.new(tc.outputs["Object"], mp.inputs["Vector"])
        sn = N.new("ShaderNodeTexNoise"); sn.inputs["Scale"].default_value = stain; sn.inputs["Detail"].default_value = 6; K.new(mp.outputs["Vector"], sn.inputs["Vector"])
        sr = N.new("ShaderNodeValToRGB"); sr.color_ramp.elements[0].position = .45; sr.color_ramp.elements[0].color = (1, 1, 1, 1); sr.color_ramp.elements[1].position = .7; sr.color_ramp.elements[1].color = (.28, .3, .26, 1)
        K.new(sn.outputs["Fac"], sr.inputs["Fac"]); mm = N.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"; mm.inputs["Factor"].default_value = 1.
        K.new(col, mm.inputs[6]); K.new(sr.outputs["Color"], mm.inputs[7]); col = mm.outputs[2]
    if crack:
        vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = crack; K.new(tc.outputs["Object"], vo.inputs["Vector"])
        w = N.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = crack * .35; K.new(tc.outputs["Object"], w.inputs["Vector"])
        vr = N.new("ShaderNodeValToRGB"); vr.color_ramp.elements[0].position = .0; vr.color_ramp.elements[0].color = (.08, .07, .06, 1); vr.color_ramp.elements[1].position = .035; vr.color_ramp.elements[1].color = (1, 1, 1, 1)
        K.new(vo.outputs["Distance"], vr.inputs["Fac"]); mm = N.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"; mm.inputs["Factor"].default_value = 1.
        K.new(col, mm.inputs[6]); K.new(vr.outputs["Color"], mm.inputs[7]); col = mm.outputs[2]
        hm = N.new("ShaderNodeMath"); hm.operation = "MULTIPLY"; K.new(nz.outputs["Fac"], hm.inputs[0]); K.new(vr.outputs["Color"], hm.inputs[1]); hgt = hm.outputs[0]
    K.new(col, b.inputs["Base Color"]); rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rough; K.new(nz.outputs["Fac"], rr.inputs["Value"]); K.new(rr.outputs["Result"], b.inputs["Roughness"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; K.new(hgt, bp.inputs["Height"]); K.new(bp.outputs["Normal"], b.inputs["Normal"]); return m

def fogmat(name, a=.12):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.blend_method = "BLEND"; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.72, .78, .9, 1); b.inputs["Roughness"].default_value = 1.
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "drift"; K.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .14; nz.inputs["Detail"].default_value = 4; K.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .38; cr.color_ramp.elements[0].color = (0, 0, 0, 1); cr.color_ramp.elements[1].position = .72; cr.color_ramp.elements[1].color = (a, a, a, 1)
    K.new(nz.outputs["Fac"], cr.inputs["Fac"]); K.new(cr.outputs["Color"], b.inputs["Alpha"]); return m

# ------------------------------------------------------------------ geometry helpers
def lathe(prof, n=40):
    """prof: [(radius, z)] -> closed surface of revolution"""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); v = []
    for r, z in prof:
        for x in a: v.append((r * math.cos(x), r * math.sin(x), z))
    v = np.array(v); f = []
    for i in range(len(prof) - 1):
        for j in range(n): f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    return v, np.array(f, np.int32)

def pillar(x, y, H, wood, stone):
    box((x - 1.15, y - 1.15, 0), (x + 1.15, y + 1.15, .9), stone, .06); box((x - .95, y - .95, .9), (x + .95, y + .95, 1.35), stone, .05)
    prof = [(0, 1.35), (.8, 1.35), (.86, 1.6), (.7, 1.75), (.76, 2.0), (.62, 2.15)]
    z = 2.15
    while z < H - 2.4:                                                                             # turned shaft with carved rings
        prof += [(.55, z + .1), (.55, z + 1.5), (.66, z + 1.62), (.58, z + 1.74), (.66, z + 1.86), (.55, z + 1.98)]; z += 2.0
    prof += [(.55, H - 2.2), (.75, H - 1.9), (.95, H - 1.55), (.8, H - 1.35), (0, H - 1.35)]
    v, f = lathe(prof, 48)
    k = np.arctan2(v[:, 1], v[:, 0]); rr = np.hypot(v[:, 0], v[:, 1]); flute = 1 - .045 * (np.cos(16 * k) > .3) * (rr > .5)   # fluting
    v[:, 0] *= flute; v[:, 1] *= flute; o = meshobj(v, f, wood); o.location = (x, y, 0)
    box((x - 1.5, y - .6, H - 1.35), (x + 1.5, y + .6, H - .9), wood, .06)                           # bracket (toda) under the beam
    for sx in (-1, 1): box((x + sx * 1.1 - .35, y - .5, H - 2.1), (x + sx * 1.1 + .35, y + .5, H - 1.35), wood, .05)

def skirt_mesh(L, n=72, m=16):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); v = []
    for i in range(m):
        s = i / (m - 1); r = mix(1.12, 1.85, s ** 1.25); fold = .09 * s * math.sin(0)
        for x in a:
            rr = r * (1 + (.07 * s + .015) * math.sin(11 * x + 1.7 * s) + .03 * s * math.sin(23 * x))
            v.append((rr * math.cos(x) * 1.0, rr * math.sin(x) * .82, -L * s))
    v = np.array(v); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    return v, np.array(f, np.int32)

def sheet(W, L, n=36, m=22, curve=.45):
    v = []
    for i in range(m):
        s = i / (m - 1)
        for j in range(n):
            u = j / (n - 1) - .5; v.append((u * W * (1 + .3 * s), curve * (1 - 4 * u * u) * .35 + .25 * s + (.06 + .1 * s) * math.sin(u * W * 6.5 + 2 * s) , -L * s))
    v = np.array(v); f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]
    v2 = v.copy(); v2[:, 1] += .04; f2 = [(a + len(v), d + len(v), c + len(v), b + len(v)) for a, b, c, d in f]    # two-sided
    return np.vstack([v, v2]), np.array(f + f2, np.int32)

def torus(R, r, n=40, m=10, sx=1., sz=1., flat=1.):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); b = np.linspace(0, 2 * math.pi, m, endpoint=False); A_, B_ = np.meshgrid(a, b, indexing="ij")
    v = np.stack([(R + r * np.cos(B_)) * np.cos(A_) * sx, r * np.sin(B_) * flat, (R + r * np.cos(B_)) * np.sin(A_) * sz], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij"); f = np.stack([i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m], -1).reshape(-1, 4).astype(np.int32); return v, f

# ------------------------------------------------------------------ the set
def haveli(R):
    SW.sky(R, (.002, .003, .008)); HH = 15.
    stone = nodes_mat("hvstone", srgb("#3a3631"), srgb("#5c564c"), 3.5, crack=.9, rough=(.55, .9), bump=.5)
    wall = nodes_mat("hvwall", srgb("#4a443a"), srgb("#766c5a"), 2.2, crack=.55, rough=(.8, 1.), bump=.8, stain=1.6)
    wood = nodes_mat("hvwood", srgb("#1e120a"), srgb("#3e2614"), 14., rough=(.5, .8), bump=.35)
    R["wood"] = wood
    box((-9, -40, -.3), (9, 20, 0), stone)                                                        # cracked stone floor
    for sx in (-1, 1): box((sx * 9, -40, 0), (sx * 9.6, 20, HH + 1), wall)                          # damp side walls
    box((-9.6, -40, HH), (9.6, 20, HH + .6), wood)                                                 # ceiling
    for y in np.arange(-38, 20, 3.2): box((-9, y - .25, HH - .6), (9, y + .25, HH), wood, .03)     # beams
    # back wall with a tall arched jharokha: the moon comes in behind her
    Y, AX, AZ = 16., 2.6, 9.5
    box((-9, Y, 0), (-AX, Y + .8, HH), wall); box((AX, Y, 0), (9, Y + .8, HH), wall); box((-AX, Y, AZ + AX), (AX, Y + .8, HH), wall)
    for k in range(12):                                                                            # the arch's curve
        a0 = math.pi * k / 12; a1 = math.pi * (k + 1) / 12; x0, x1 = AX * math.cos(a0), AX * math.cos(a1); z0 = AZ + AX * math.sin(a0); z1 = AZ + AX * math.sin(a1)
        box((min(x0, x1), Y, max(z0, z1)), (max(x0, x1), Y + .8, AZ + AX + .01), wall)
    box((-AX - .3, Y - .2, 0), (AX + .3, Y + .1, .5), stone)
    box((-30, 30, -5), (30, 31, 40), mat("hvnight", (0, 0, 0), emit=(.02, .04, .1), estr=1.))   # night beyond the arch
    # rows of carved wooden pillars
    for y in (-26, -18, -10, -2, 6, 13):
        for x in (-5.6, 5.6): pillar(x, y, HH, wood, stone)
    # rubble and a fallen beam
    rg = np.random.default_rng(3)
    for _ in range(28):
        x, y = rg.uniform(-8.5, 8.5), rg.uniform(-34, 15)
        if abs(x) < 2.2: continue
        s = rg.uniform(.15, .55); o = box((x - s, y - s * .8, 0), (x + s, y + s * .8, s * rg.uniform(.5, 1.)), stone, .05); o.rotation_euler = (0, 0, rg.uniform(0, 3))
    o = box((-8.5, 9, 0), (-3.5, 9.7, .6), wood, .05); o.rotation_euler = (0, .06, .5)
    # the one diya, on a broken pillar stump beside where she stops
    DX, DY = 3.3, 2.4
    box((DX - .75, DY - .75, 0), (DX + .75, DY + .75, 3.1), stone, .08)
    v, f = lathe([(0, 0), (.42, .06), (.5, .2), (.3, .26), (0, .22)], 24); v[:, 0] *= 1.25; meshobj(v, f, mat("clay", srgb("#7a3a1c"), rough=.7)).location = (DX, DY, 3.1)
    fl = ball(1., mat("hvflame", (0, 0, 0), emit=(1., .58, .18), estr=40.), (DX + .3, DY, 3.52), (.07, .07, .2)); R["flame"] = fl
    R["diya"] = light("POINT", (DX + .3, DY, 3.75), 520, (1., .52, .18), .06)
    # cold moon from behind her: rim light, and a pale shaft on the floor
    R["moon"] = light("SPOT", (.6, 24, 17), 90000, (.42, .58, 1.), 1.2, (0, 0, 4.5), spot=.55)
    light("AREA", (0, 17, 9), 900, (.4, .55, 1.), 5., (0, 0, 1))
    light("AREA", (0, -38, 10), 380, (.35, .45, .8), 14., (0, 0, 4)); light("AREA", (-8.4, -6, 12.5), 1100, (.4, .52, .95), 5., (-2, -4, 2))   # faint fill + cold light from a high side window                                # faint fill so the hall reads
    # ground fog: drifting alpha layers
    R["fog"] = []
    for k, z in enumerate((.12, .35, .62, .95, 1.35)):
        m = fogmat("fog%d" % k, .36 - .05 * k); o = box((-9, -40, z), (9, 18, z + .01), m); o.visible_shadow = False; R["fog"].append(m)
    # a barely visible figure far back, between the last pillars
    gh = mat("hvfig", srgb("#0c0d10"), rough=.9)
    fig = empty((-3.2, 12.2, 0)); R["fig"] = fig
    meshobj(*capsule(5.2, .75, .9, 16, 8), gh, None, fig).location = (0, 0, 2.6)
    ball(.62, gh, (0, 0, 6.0), (1, 1, 1.2), fig); ball(1., gh, (0, 0, 3.0), (1.1, .9, 3.0), fig)

SW.SETS["hv"] = haveli

# ------------------------------------------------------------------ the mother
PALEW = dict(base="#a7a39e", lip="#46343a", flush="#8a7470", dark="#2a2326")
def ghostmaa(d):
    sk = skinm(PALEW)
    red = mat("sariR", srgb("#6a0612"), rough=.48, sheen=.8, bump=(34, .22, "wave"))
    gold = mat("zari", srgb("#c99020"), rough=.3, metal=1., bump=(70, .6, "noise"))
    blouse = mat("blouse2", srgb("#3e0810"), rough=.6, sheen=.4)
    M["sariR"], M["zari"] = red, gold
    d.limbs(blouse, sk, red, sk, scale=.86); d.torso(red, w=2.2, hm=red)
    bn = d.a.data.bones
    L = sum(bn[b].length for b in ("LowerBack", "Spine", "Spine1")); v, f = torus(2.35, .4, sx=1., sz=.74, flat=1.5)
    rot = np.array([[math.cos(.62), -math.sin(.62), 0], [math.sin(.62), math.cos(.62), 0], [0, 0, 1]]); v = v @ rot.T; v[:, 1] += L * .62; d.attach("LowerBack", v, f, red)   # pallu across the chest
    v, f = torus(2.35, .09, 64, 6, sx=1.13, sz=.88, flat=1.); v = v @ rot.T; v[:, 1] += L * .62; d.attach("LowerBack", v, f, gold)                              # its zari edge
    H = d.head(PALEW, "maa", dict(fem=1., jaw=.9, smile=.0, W=1.0, gaunt=.75, up=.75), seed=21, black=True)
    ball(1., red, (0, .22, .45), (1.27, 1.14, 1.14), H.off)                                           # head covered by the pallu
    v, f = torus(1.0, .055, 64, 8, .95, .85); o = meshobj(v, f, gold, None, H.off); o.location = (0, -.55, .45)   # gold border framing the face
    for ob in H.off.children_recursive:                                                             # hair stays black and mostly hidden
        if ob.type == "MESH" and ob.data.materials and ob.data.materials[0] and "hair" in ob.data.materials[0].name.lower(): ob.hide_render = True
    wm = mat("hveyew", (0, 0, 0), emit=(.92, .95, 1.), estr=1.7)
    d.weyes = [ball(1., wm, (sx * .40, -1.0, .03), (.13, .05, .1), H.off) for sx in (-1, 1)]       # white eyes, shut until they open
    for e in d.weyes: e.scale = (1, 1, .02); e.hide_render = True
    # free cloth: the draped skirt and the pallu tail are placed every frame and trail on springs
    hip = d.a.matrix_world @ d.a.pose.bones["LowerBack"].head
    d.skirt = meshobj(*skirt_mesh(hip.z + .9), red); d.hem = meshobj(*torus(1.0, .07, 96, 6), gold)
    d.pallu = meshobj(*sheet(1.7, 3.5), red); d.pgold = meshobj(*sheet(1.74, .2, 36, 3, .45), gold)
    return H
_P0 = SW.P
SW.P = lambda k: ghostmaa if k == "ghost" else _P0(k)

def place_cloth(d, t):
    bpy.context.view_layer.update(); w = d.a.matrix_world; pb = d.a.pose.bones
    hip = w @ pb["LowerBack"].head; nk = w @ pb["Neck"].head; yaw = d.face
    Ry = Matrix.Rotation(yaw, 4, "Z")
    Ms = Matrix.Translation((hip.x, hip.y, hip.z + 1.0)) @ Ry @ Matrix.Rotation(-SK_TILT(t), 4, "X") @ Matrix.Rotation(SK_ROLL(t), 4, "Y")
    d.skirt.matrix_world = Ms
    L = hip.z + .9; s = 1.; r = 1.85 * 1.0
    d.hem.matrix_world = Ms @ Matrix.Translation((0, 0, -L + .1)) @ Matrix.Diagonal((1.86, 1.86 * .82, 1.0, 1))
    Mp = Matrix.Translation((nk.x, nk.y, nk.z + .35)) @ Ry @ Matrix.Translation((0, .5, 0)) @ Matrix.Rotation(-PL_TILT(t) - .05, 4, "X") @ Matrix.Rotation(PL_ROLL(t), 4, "Y")
    d.pallu.matrix_world = Mp; d.pgold.matrix_world = Mp @ Matrix.Translation((0, .28, -3.45)) @ Matrix.Diagonal((1.3, 1, 1, 1))

# ------------------------------------------------------------------ the shot
def anim(R, C, t, u):
    d = C["maa"]
    d.x, d.y = 0., Y0 + V * tw(u); d.at(tw(u), lean=.05 * (vel(u) / 3.75))
    d.a.location.z = -.08 * (vel(u) / 3.75) * (.5 + .5 * math.cos(4 * math.pi * tw(u) / GAIT))         # weight: she sinks into each step
    H = d.H; ty = SS(TURN0, TURN1, u)
    H.turn(yaw=-2.72 * (ty * ty * (3 - 2 * ty)) ** .9, pitch=-.08 * ty, roll=.06 * math.sin(math.pi * ty))   # only the head turns round
    eo = SS(EYE0, EYE1, u)
    for e in d.weyes: e.hide_render = eo <= 0; e.scale = (1, 1, max(.02, eo))
    sm = SS(SMILE0, SMILE1, u)
    H.face(up=.9 + .2 * eo, lo=.95, smile=-.2 + 1.3 * sm, open=.02 + .3 * SS(SMILE0 + .5, SMILE1, u), brow=-.15 - .45 * sm, knit=.35)
    place_cloth(d, u)
    k = 1 + .1 * math.sin(u * 23) + .07 * math.sin(u * 37 + 1) + .05 * math.sin(u * 61)              # diya flicker
    R["diya"].data.energy = 520 * k; R["flame"].scale = (1, 1, .9 + .15 * k)
    for i, m in enumerate(R["fog"]): m.node_tree.nodes["drift"].inputs["Location"].default_value = (u * (.35 + .12 * i), u * .2, u * .05)
    R["fig"].location.x = -3.2 + .04 * math.sin(u * .7)

def cam(C, t, j):
    d = C["maa"]; hp = Vector(headpt(d)); body = Vector((d.x, d.y, 4.6))
    k = SS(0., END, t); k = k ** 1.05
    p = Vector((mix(1.2, .85, k), mix(-31., hp.y - 3.35, k), mix(1.25, hp.z - .55, k ** 1.3)))      # low angle -> her face
    q = body.lerp(hp, SS(.0, .75, k))
    hand_cam(tuple(p), tuple(q), t, mix(26, 48, k), mix(.9, .32, k), tuple(hp.lerp(body, .25 * (1 - k))), .003)

_sh.SHOTS[:] = [("hv", 0., END, SW.shot(0., END, cam, {"maa": dict(kind="ghost", clip="walk", at=(0, Y0), face=math.pi, speed=SPEED)}, anim=anim))]
