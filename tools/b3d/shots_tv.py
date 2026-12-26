"""Terahvi (तेरहवीं) in 3D: what happens if the 13th-day rites are not done. Shots are on the reel clock (series/terahvi/voice/timing.json).
SHOTMOD=shots_tv python3 render3d.py <frames>"""
from shots import *
from shots import S as SS
import shots as _sh, numpy as np, os
from shots_tt import torus, wallmesh, tint, moustache, GREY
import shots_ai as A
from shots_ai import courtyard, lantern, Person, ROW, glowfill, glow_eyes, mat_dhurrie, PISH
import soundfile as _sf
_sh.VO, _sh.SRATE = _sf.read(_sh.ROOT + "/series/terahvi/voice/raw.wav")
PHOTO = "/home/claude/b3d/tv_photo.png"
DEAD = dict(jaw=1.1, gaunt=.45, W=1.02, up=.55, lo=.42, smile=.12)
def portrait():
    os.makedirs(os.path.dirname(PHOTO), exist_ok=True); reset(); setup(576, 720, 24); r = empty(); H = Head(r, PISH, False, groom="boy", seed=31, base=DEAD, h=.02); Body(r, "#e8e0cc"); tint(H, GREY); moustache(H)
    light("AREA", (-3.5, -6, 2.5), 900, (1, .9, .74), 3, (0, 0, 0)); light("AREA", (4, -4, 1), 380, (1, .82, .62), 3, (0, 0, 0)); box((-12, 6, -8), (12, 6.2, 8), mat("w", srgb("#6a6050"), .9, noise=.4)); camera((0, -10, -.1), (0, 0, -.5), 78); shoot(PHOTO)
if not os.path.exists(PHOTO): portrait()
# ------------------------------------------------------------------ props
def uvplane(w, h, m, parent=None):
    me = bpy.data.meshes.new("pp"); me.from_pydata([(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    me.materials.append(m); return link(bpy.data.objects.new("pp", me), parent)
def photoframe(p):
    r = empty(p); fr = mat("pframe", srgb("#2a1a10"), rough=.4, coat=.3); box((-1.2, -.08, -1.45), (1.2, .08, 1.45), fr, .06, r)
    m = bpy.data.materials.new("ph"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(PHOTO); b = N["Principled BSDF"]; K.new(tx.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .35; b.inputs["Coat Weight"].default_value = .5
    uvplane(.98, 1.22, m, r).location = (0, -.1, 0)
    o1, o2 = mat("marigold", srgb("#e8740c"), rough=.8, bump=(40, .5, "noise")), mat("marigold2", srgb("#f0b414"), rough=.8, bump=(40, .5, "noise")); v, f, _, _ = uvsphere(1., 14, 10)
    for i in range(46):
        s_ = i / 45; x = -1.15 + 2.3 * s_; z = 1.35 - 2.5 * math.sin(math.pi * s_) ** 1.3; meshobj(v * .15, f, o1 if i % 3 else o2, None, r).location = (x, -.22, z)
    return r
def diya(p, e=1., parent=None):
    r = empty(p, parent); v, f, _, _ = uvsphere(1., 24, 12); cl = mat("clay", srgb("#8a4a26"), rough=.85, noise=.4); q = v * (.32, .32, .14); q[:, 2] = np.minimum(q[:, 2], .02); meshobj(q, f, cl, None, r)
    fl = mat("dfl", (0, 0, 0), emit=(1., .6, .2), estr=40. * e); o = meshobj(v * (.05, .05, .14), f, fl, None, r); o.location = (.12, 0, .14); l = light("POINT", (.12, 0, .35), 140 * e, (1., .58, .24), .1, None, r); return r, l, fl
def plate(p, parent=None):
    r = empty(p, parent); br = mat("brass", srgb("#b0822e"), rough=.28, metal=1., bump=(40, .05, "noise")); v, f, _, _ = uvsphere(1., 40, 16); meshobj(v * (1.6, 1.6, .08), f, br, None, r); torus(1.62, .07, br, r).rotation_euler = (math.pi / 2, 0, 0)
    bw = meshobj(v * (.55, .55, .28), f, br, None, r); bw.location = (.8, -.3, .12); meshobj(v * (.5, .5, .05), f, mat("dal", srgb("#c89a2a"), rough=.3, coat=.4), None, r).location = (.8, -.3, .33)
    return r
RO = None
def roti_mesh(bites, r=.75):
    v, f, _, _ = uvsphere(1., 56, 20); q = v * (r, r, .045)
    for cx, cy, br in bites:
        d = np.hypot(q[:, 0] - cx, q[:, 1] - cy); m = d < br; dd = np.maximum(d[m], 1e-4); q[m, 0] = cx + (q[m, 0] - cx) / dd * br; q[m, 1] = cy + (q[m, 1] - cy) / dd * br
    rr = np.hypot(q[:, 0], q[:, 1]); s_ = np.minimum(1, r / np.maximum(rr, 1e-4)); q[:, 0] *= s_; q[:, 1] *= s_; return q, f
BITES = [(.7, (.3, -.72, .42)), (1.6, (-.3, -.7, .4)), (2.5, (.68, -.3, .4)), (3.4, (-.68, -.28, .42))]
def ghostify(p, a=.38):
    g = mat("ghost", srgb("#7f98aa"), rough=.45, emit=(.45, .65, 1.), estr=.25, alpha=a)
    def walk(o):
        if o.data is not None and hasattr(o.data, "materials") and len(o.data.materials):
            for i in range(len(o.data.materials)): o.data.materials[i] = g
        for c in o.children: walk(c)
    walk(p.r); g.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = a; return g
def parts(p):
    """Split the ghost into head (minus eyes), eyes, body (kurta + arms), legs (dhoti)."""
    eyes = set(p.h.eyes); head = []
    def walk(o, acc):
        if o.type == "MESH": acc.append(o)
        for c in o.children: walk(c, acc)
    walk(p.h.off, head); head = [o for o in head if o not in eyes]; allm = []; walk(p.r, allm); hs = set(head) | eyes
    legs = [o for o in allm if o not in hs and o.parent is p.r and o.type == "MESH" and o.name.startswith("Mesh") is False and False]
    rest = [o for o in allm if o not in hs]; legs = [o for o in rest if o.parent is p.r]; body = [o for o in rest if o not in legs]
    return head, list(eyes), body, legs
def show(objs, on):
    for o in objs: o.hide_render = not on
def ghost(x=0., y=0., z=0.):
    p = Person(x, y, "vil", 31, "#e8e0cc", 1., base=DEAD, grey=True, mous=True, h=.04); p.r.location.z = z; g = ghostify(p); return p, g
def family(dead_seat=True):
    P = {}
    for i, (x, kd, sd_, c, k, b, gr, mo) in enumerate(ROW): P[i] = Person(x, 0, kd, sd_, c, k, base=b, grey=gr, mous=mo, h=.042)
    mat_dhurrie()
    for i, (x, *_r) in enumerate(ROW): A.thali((x, -3.0, -6.2), meat=False)
    return P
def lamps_(e=1.):
    glowfill(e); return [lantern((x, -1.2, -6.35), e) for x in (-12.2, 7.0)] + [lantern((x, 3.5, 3.5), e * .8) for x in (-20, 14)]
# ------------------------------------------------------------------ shots
def feast():        # 0: the तेरहवीं meal; an empty seat with his garlanded photo, and the food on his plate is being eaten
    courtyard(.5); P = family(); lamps_(); pl = plate((0, -3.0, -6.2)); photoframe((0, 1.0, -4.3)); box((-1.3, .6, -7.0), (1.3, 1.6, -5.8), mat("stool", srgb("#3a2414"), rough=.6, noise=.4), .05)
    diya((-2.5, -1.8, -6.15), .6); ro = mat("roti", srgb("#b07a42"), rough=.85, noise=.5, bump=(14, .5, "noise")); q, f = roti_mesh([]); R1 = meshobj(q, f, ro, None, pl); R1.location = (-.45, .2, .12); R2 = meshobj(q, f, ro, None, pl); R2.location = (-.25, -.05, .18)
    def an(t):
        bs = [b for k, b in BITES if t >= k]; q, f = roti_mesh(bs); setmesh(R2.data, q, f)
        k = SS(3.6, 4.3, t)
        for i, p in P.items():
            x = p.r.location.x; yaw = math.atan2(-x, 6.) * .8 * k; p.pose(t, yaw=yaw, pitch=mix(.2 + .04 * math.sin(t * 2.2 + i), .12, k), look=(-yaw * .6 * k, -.1 * k), brow=round(.6 * k, 2), op=round(.06 * k, 2))
        j = SS(0, 4.6, t); hand_cam((mix(-1.5, .4, j), mix(-15, -9.0, j), mix(-1.0, -2.8, j)), (mix(-.6, 0, j), mix(-1.6, -2.4, j), mix(-4.8, -5.4, j)), t, mix(36, 44, j), 2.4, (0, -3.0, -6.0), .02)
    return an
def pind():         # 1: three पिंड on a banana leaf, a diya. Something gathers above them.
    courtyard(.3); mat_dhurrie(); lf = mat("leaf", srgb("#2f5a1c"), rough=.5, coat=.4, bump=(60, .2, "wave")); v, f, _, _ = uvsphere(1., 48, 16); meshobj(v * (2.6, 1.2, .03), f, lf, None).location = (0, -2.5, -6.94)
    rc = mat("rice", srgb("#e6ddc6"), rough=.8, bump=(90, .5, "noise"), noise=.3)
    for x in (-.9, 0., .9): meshobj(v * (.36, .36, .32), f, rc).location = (x, -2.5, -6.62)
    d, dl, dfl = diya((1.9, -3.1, -6.9)); mist = mat("mist", (0, 0, 0), emit=(.55, .75, 1.), estr=0., alpha=.12); gl = light("POINT", (0, -2.4, -4.), 0, (.55, .72, 1.), .8)
    light("AREA", (-3, -8, -3), 260, (1., .6, .3), 4, (0, -2.5, -6.6)); light("AREA", (6, 6, 2), 500, (.5, .64, 1.), 6, (0, -2.5, -6.6))
    def an(t):
        g = SS(8.0, 11.0, t); gl.data.energy = 300 * g; dl.data.energy = 140 * (1 - .5 * g) * (1 + .15 * nz(t, 1, 14))
        j = SS(4.6, 11.1, t); hand_cam((mix(.8, .2, j), mix(-7.5, -6.2, j), mix(-5.6, -5.0, j)), (0, -2.5, mix(-6.6, -6.0, j)), t, mix(42, 38, j), 2.0, (0, -2.5, -6.6), .012)
    return an
GP = (0., -2.6, 1.2)
def parts_():       # 2: सिर… आँखें… हाथ… पैर… the new body appears piece by piece above the पिंड
    courtyard(.3); mat_dhurrie(); p, g = ghost(*GP); hd, ey, bd, lg = parts(p); light("AREA", (5, -8, 0), 400, (.5, .64, 1.), 6, (0, -2.6, -2)); light("AREA", (-6, 4, 2), 600, (.5, .64, 1.), 6, (0, -2.6, -2))
    v, f, _, _ = uvsphere(1., 32, 12); rc = mat("rice", srgb("#e6ddc6"), rough=.8, bump=(90, .5, "noise"))
    for x in (-.9, 0., .9): meshobj(v * (.36, .36, .32), f, rc).location = (x, -3.6, -6.62)
    diya((1.9, -4.2, -6.9))
    TS = (11.15, 11.85, 12.59, 13.19)
    def an(t):
        show(hd, t >= TS[0]); show(ey, t >= TS[1]); show(bd, t >= TS[2]); show(lg, t >= TS[3])
        fl = max([math.exp(-max(t - a, 0) * 6) * (t >= a) for a in TS]); g.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .25 + 1.8 * fl
        if t >= TS[1]: glow_eyes(p.h, .5 + .8 * math.exp(-max(t - TS[1], 0) * 4))
        p.pose(t, pitch=.05, look=(0, 0)); p.r.location.z = GP[2] + .15 * math.sin(t * 1.7)
        bpy.context.view_layer.update(); m = p.h.off.matrix_world @ Vector((0, -.8, -.6)); j = SS(11.1, 13.9, t); hand_cam((m.x + .6, m.y - mix(9.5, 13., j), m.z - mix(.4, 2.2, j)), (m.x, m.y, m.z - mix(0, 2.6, j)), t, 50, 2.2, tuple(m), .015)
    return an
def journey():      # 3: on the 13th day the body is whole, and the soul leaves through the door
    courtyard(.6); mat_dhurrie(); p, g = ghost(0, -2, 1.0); glow_eyes(p.h, .4); p.r.rotation_euler = (0, 0, math.pi)
    dm = mat("doorlight", (0, 0, 0), emit=(.85, .92, 1.), estr=0.); box((-6, 25.6, -7), (6, 25.9, 4.6), dm); dl = light("AREA", (0, 22, -1), 0, (.75, .85, 1.), 10, (0, 0, -2)); lamps_(.5)
    def an(t):
        k = SS(14.2, 15.6, t); u = SS(15.4, 19.8, t); dm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6 * k; dl.data.energy = 3500 * k
        p.r.location = (0, mix(-2, 23, u), 1.0 + .2 * math.sin(t * 1.5) - 1.5 * u); p.pose(t, pitch=-.05)
        g.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .5 * (1 - SS(18.6, 19.9, t))
        hand_cam((1.5, mix(-26, -20, u), mix(1.5, .2, u)), (0, mix(2, 16, u), mix(-1., -2.5, u)), t, 34, 3.0, (0, mix(-2, 20, u), 0), .015)
    return an
def wander():       # 4: but if a rite is missed... it stays here, unfinished: no legs, no eyes, flickering
    courtyard(.4); mat_dhurrie(); p, g = ghost(3, 4, -1.); hd, ey, bd, lg = parts(p); show(lg, False); show(ey, False); L_ = lamps_(.45)
    for i in range(6): A.thali((-14 + 5.5 * i, -3.0, -6.2), meat=False)
    def an(t):
        fl = 1 - .7 * (nz(t, 3, 9) > .55); g.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .55 * fl; g.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .45 * fl + .08
        u = SS(20.2, 24.8, t); p.r.location = (mix(6, -3, u), mix(5, 1.5, u), -1. + .3 * math.sin(t * 1.3)); p.r.rotation_euler = (0, 0, mix(.9, .5, u)); p.pose(t, pitch=.25, roll=.15 * math.sin(t * .9))
        for r, l in L_: l.data.energy = 1300 * .45 * (1 + .25 * nz(t, r.location.x, 11))
        hand_cam((mix(-8, -6, u), -22, mix(0, -1, u)), (mix(2, -1, u), 2, -2.2), t, 36, 3.0, (mix(5, -2, u), 3, -2), .015)
    return an
def preta():        # 5: प्रेत बनकर: it turns to us, eyes lit, mouth open
    courtyard(.3); mat_dhurrie(); p, g = ghost(0, 0, -1.); hd, ey, bd, lg = parts(p); show(lg, False); lamps_(.35)
    def an(t):
        k = SS(24.95, 25.35, t); glow_eyes(p.h, 1.4 * k, (1., .35, .08)) if k > .01 else None; show(ey, k > .01)
        p.pose(t, yaw=mix(.9, 0, k), pitch=mix(.25, -.05, k), roll=mix(.15, 0, k), look=(0, 0), op=round(.32 * SS(25.3, 25.8, t), 2), W=round(mix(1.02, 1.35, k), 2), up=round(mix(.55, .9, k), 2), lo=round(mix(.42, .65, k), 2), brow=round(-.3 * k, 2), knit=round(.5 * k, 2))
        g.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .5 + 1.2 * k
        bpy.context.view_layer.update(); m = p.h.off.matrix_world @ Vector((0, -.8, -.1)); hand_cam((m.x + .4, m.y - mix(9, 6.2, SS(24.8, 26.6, t)), m.z), tuple(m), t, 58, 1.8, tuple(m), .012 + .06 * math.exp(-max(t - 25.0, 0) * 4) * (t > 25.0))
    return an
SON = (-2.0, -1.0)
def call():         # 6: at night after the तेरहवीं, someone calls his name from behind. Don't turn around.
    courtyard(.7); mat_dhurrie(); s = Person(*SON, "vil", 26, "#3a4a52", 1.02, base=dict(jaw=1.05), mous=True, h=.04); lantern((SON[0] + 3.0, -2.6, -6.35), .9); glowfill(.6)
    p, g = ghost(.4, 6.0, -.6); hd, ey, bd, lg = parts(p); show(lg, False); g.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .4
    def an(t):
        e = SS(28.2, 28.8, t); glow_eyes(p.h, 1.2 * e, (1., .35, .08)) if e > .01 else None; show(ey, e > .01); p.pose(t, pitch=-.05, yaw=-.2)
        tr = SS(31.2, 33.9, t); s.pose(t, yaw=-.75 * tr, pitch=.08, look=(-.25 * SS(29.5, 31.0, t) - .1 * tr, 0), brow=round(.5 * SS(28.5, 30., t), 2), knit=round(-.3 * SS(28.5, 30., t), 2), op=round(.05 * tr, 2))
        bpy.context.view_layer.update(); m = s.h.off.matrix_world @ Vector((0, -.8, -.1)); j = SS(26.6, 34.2, t); hand_cam((m.x + mix(3.5, 1.2, j), m.y - mix(12, 7.0, j), m.z - .2), (m.x + 1.2 * (1 - j), m.y, m.z - .3 * (1 - j)), t, mix(40, 52, j), 2.0, tuple(m), .012)
    return an
SHOTS_TV = [("feast", 0., 4.6, feast), ("pind", 4.6, 11.1, pind), ("parts", 11.1, 13.9, parts_), ("journey", 13.9, 20.0, journey), ("wander", 20.0, 24.8, wander), ("preta", 24.8, 26.6, preta), ("call", 26.6, 34.1, call)]
_sh.SHOTS[:] = SHOTS_TV
