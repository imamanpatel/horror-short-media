"""Aakhri Insaan (आखिरी इंसान) in 3D: a village eats together every night; the boy is the only human.
Video first, voice later: every line has a fixed slot (L below), and the ElevenLabs takes get fitted into those slots."""
from shots import *
from shots import S as SS
import shots as _sh, numpy as np
from shots_tt import torus, wallmesh, tint, moustache, GREY
# ------------------------------------------------------------------ line slots (s): who, start, end
L = [("nar", 0.0, 7.0), ("boy", 7.0, 9.4), ("maa", 9.4, 12.6), ("boy", 12.6, 13.6), ("maa", 13.6, 17.8), ("nar", 17.8, 22.4), ("vil", 22.4, 25.4),
     ("nar", 25.4, 29.6), ("boy", 29.6, 32.0), ("maa", 32.0, 35.6), ("nar", 35.6, 41.0), ("nar", 41.0, 50.0)]
END = 50.0; BLINK = 19.4; GLOW = 37.0; BREAK = 45.6
def talking(t, who, amt=.32):
    """Mouth opening for a line slot of `who` (no voice yet: a speech-like rhythm)."""
    for w, a, b in L:
        if w == who and a + .15 < t < b - .2: return max(0., amt * (.55 + .45 * math.sin(t * 17.3) * math.sin(t * 6.1 + 1.3)) * (.6 + .4 * nz(t, 7, 9)))
    return 0.
def unblink(t, *at): return blink(t, *at)
PISH = dict(base="#9a7a62", lip="#6e4a40", flush="#8a5a48", dark="#3c2a22")       # a little too pale for a village in lamplight
def glow_eyes(H, k, col=(1., .62, .02)):
    """Yellow eyes: irises turn yellow and glow with strength k (0 = normal eyes)."""
    if not hasattr(H, "gm"):
        H.gm = mat("eyeglow", attr=True, rough=.12, spec=.6, coat=1.); N = H.gm.node_tree.nodes; I = N["Principled BSDF"]; a2 = N.new("ShaderNodeAttribute"); a2.attribute_name = "gl"; H.gm.node_tree.links.new(a2.outputs["Color"], I.inputs["Emission Color"]); H.gm_I = I
        for e in H.eyes:
            me = e.data; v = np.array([p.co[:] for p in me.vertices]); T = np.arccos(np.clip(-v[:, 1] / np.linalg.norm(v, axis=1), -1, 1)); c = np.zeros((len(v), 4), np.float32); c[:, 3] = 1
            c[:, :3] = np.array(srgb("#efe6da")) * .85; ir = T < .47; c[ir, :3] = np.array(col) * (.75 + .5 * np.cos(T[ir] * 9)[:, None] ** 2); c[T < .13, :3] = (.004, .002, .0)
            me.attributes["col"].data.foreach_set("color", c.ravel()); g = np.zeros_like(c); g[:, 3] = 1; g[ir & (T > .13), :3] = col; ga = me.attributes.get("gl") or me.attributes.new("gl", "FLOAT_COLOR", "POINT"); ga.data.foreach_set("color", g.ravel()); me.materials[0] = H.gm
    H.gm_I.inputs["Emission Strength"].default_value = 1.3 * k
# ------------------------------------------------------------------ the courtyard
def courtyard(moon=1.):
    R = {}; mud = mat("mud", srgb("#7a5a3e"), rough=.95, noise=.45, bump=(5, .5, "noise")); fl = mat("floor", srgb("#6a4c33"), rough=.9, noise=.4, bump=(3, .4, "noise"))
    box((-60, -60, -7.2), (60, 60, -7.0), fl)
    wallmesh((((-60, 24, -7), (-6, 25, 9)), ((6, 24, -7), (60, 25, 9)), ((-6, 24, 4.5), (6, 25, 9))), mud)                 # back wall with a dark doorway
    box((-6.4, 23.6, -7), (-6, 25.2, 4.9), mat("frame", srgb("#3a2414"), rough=.6, noise=.4), .05); box((6, 23.6, -7), (6.4, 25.2, 4.9), bpy.data.materials["frame"], .05); box((-6.4, 23.6, 4.5), (6.4, 25.2, 4.9), bpy.data.materials["frame"], .05)
    box((-6, 26, -7), (6, 26.3, 5), mat("void", (.002, .002, .002), rough=1., spec=0.))
    th = mat("thatch", srgb("#5a4426"), rough=.95, bump=(18, .6, "wave"), noise=.4)
    for x in range(-56, 57, 4): o = box((x - 2.3, 21.5, 8.6), (x + 2.3, 26, 9.4), th, .2); o.rotation_euler = (-.35, 0, .05 * nz(x, 3))
    box((-60, 70, -7), (60, 70.5, 60), mat("sky", (0, 0, 0), emit=(.035, .06, .13), estr=1. * moon)); v, f, _, _ = uvsphere(3., 32, 20); meshobj(v, f, mat("moon", (0, 0, 0), emit=(.85, .92, 1.), estr=4. * moon)).location = (30, 69, 34)
    # a dead tree against the sky, left
    bark = mat("bark", srgb("#1c1510"), rough=.9); C = [((-30, 40, -7), (-29, 40, 14), 1.4, .9, .4), ((-29, 40, 12), (-22, 41, 22), .7, .3, .3), ((-29.5, 40, 10), (-38, 39, 19), .6, .25, .3), ((-24, 40.5, 19), (-19, 41, 21), .3, .1, .2)]
    hand(C, bark, .2)
    R["moonl"] = light("SUN", (30, 69, 34), .35 * moon, (.55, .68, 1.), .02, (0, 0, 0))
    return R
def lantern(p, e=1.):
    gl = mat("lgl", (.9, .7, .4), rough=.1, trans=.8, alpha=.5); me = mat("lmet", srgb("#2a2018"), rough=.4, metal=.8); fl = mat("lfl", (0, 0, 0), emit=(1., .55, .15), estr=30. * e)
    r = empty(p); v, f, _, _ = uvsphere(1., 20, 14); meshobj(v * (.55, .55, .75), f, gl, None, r); meshobj(v * (.12, .12, .25), f, fl, None, r); box((-.6, -.6, -.95), (.6, .6, -.75), me, .05, r); box((-.45, -.45, .75), (.45, .45, .95), me, .05, r)
    torus(.5, .04, me, r).location = (0, 0, 1.3); l = light("POINT", (0, 0, 0), 1300 * e, (1., .58, .24), .4, None, r); return r, l
def thali(p, meat=True, parent=None):
    """A brass plate with rotis, and a bowl of dark meat curry next to it (or only rotis)."""
    r = empty(p, parent); br = mat("brass", srgb("#b0822e"), rough=.28, metal=1., bump=(40, .05, "noise")); v, f, _, _ = uvsphere(1., 40, 16)
    pl = v * (1.6, 1.6, .08); meshobj(pl, f, br, None, r); torus(1.62, .07, br, r).rotation_euler = (math.pi / 2, 0, 0)
    ro = mat("roti", srgb("#c8955a"), rough=.85, noise=.5, bump=(14, .5, "noise"))
    for i in range(3 if not meat else 2): o = meshobj(v * (.75, .75, .045), f, ro, None, r); o.location = (-.45 + .1 * i, .2 - .08 * i, .1 + .05 * i); o.rotation_euler = (.04 * i, -.05, i)
    if meat:
        bw = meshobj(v * (.62, .62, .32), f, br, None, r); bw.location = (.75, -.25, .15); cu = mat("curry", srgb("#5a1a0c"), rough=.25, coat=.5); c = meshobj(v * (.55, .55, .06), f, cu, None, r); c.location = (.75, -.25, .38)
        mt = mat("meat", srgb("#4a1e12"), rough=.45, coat=.3, bump=(20, .4, "noise"), noise=.4); rg = np.random.default_rng(abs(int(p[0] * 7 + 500)))
        for i in range(5): o = meshobj(v * (.17, .14, .12), f, mt, None, r); o.location = (.75 + rg.normal() * .2, -.25 + rg.normal() * .2, .44); o.rotation_euler = rg.random(3) * 3
    return r
def mat_dhurrie():
    m = mat("dhurrie", srgb("#7a2a1e"), rough=.92, sheen=.4, bump=(30, .3, "wave"), noise=.3); box((-40, -4.6, -7.05), (40, 1.5, -6.98), m)
class Person:
    """A seated villager: head + kurta, scale k. pal, base: face; kind: 'vil' | 'boy' | 'maa' | 'teen'."""
    def __init__(s, x, y, kind="vil", seed=11, color="#6d6250", k=1., pal=PISH, base=None, z=0., h=.034, grey=False, mous=False):
        s.r = empty((x, y, z)); s.r.scale = (k,) * 3; s.kind = kind; v, f_, _, _ = uvsphere(1., 32, 16); lg = meshobj(v * (2.1, 1.7, 1.15), f_, mat("dhoti", srgb("#8a8270" if kind != "maa" else "#5a1420"), rough=.9, sheen=.3, bump=(60, .3, "wave"), noise=.3), None, s.r); lg.location = (0, -.75, (-6.15 - z) / k)
        if kind == "maa": s.h = Head(s.r, MAAS, groom="maa", base=dict(fem=1., jaw=.9, nose=.88, W=1.04, up=.52, lo=.38, smile=.15, **(base or {})), h=h); saree(s.h.off, "#5a1420"); Body(s.r, "#5a1420")
        else:
            fem = kind == "vilf"; s.h = Head(s.r, pal, groom="maa" if fem else "boy", seed=seed, base=dict(fem=1. if fem else 0., **(base or {})), h=h); Body(s.r, color)
            if fem: saree(s.h.off, color)
            if grey: tint(s.h, GREY)
            if mous: moustache(s.h)
    def pose(s, t, yaw=0., pitch=0., roll=0., look=(0, 0), bl=0., op=0., **f):
        s.h.turn(yaw + .015 * nz(t, s.r.location.x), pitch + .01 * nz(t, s.r.location.x + 3), roll); s.h.look(*look)
        d = dict(up=s.h.par["up"] * (1 - bl) - .3 * bl, open=op); d.update(f); s.h.face(**{k: round(v, 2) for k, v in d.items()})
ROW = [(-17.5, "vil", 21, "#5d5a48", 1., dict(jaw=1.1, gaunt=.3), True, True), (-14.0, "vilf", 22, "#6a3a2a", .95, dict(jaw=.92), False, False), (-10.5, "vil", 23, "#4d5560", 1.03, dict(jaw=1.15, W=1.08), False, True),
       (-7.0, "vilf", 24, "#4a4a2a", .93, dict(gaunt=.5), True, False), (-3.5, "vil", 25, "#6a5a40", 1., dict(nose=1.15, gaunt=.6), True, False), (4.0, "vil", 26, "#3a4a52", 1.02, dict(jaw=1.05), False, True),
       (7.5, "vilf", 27, "#6a2a3a", .94, dict(), False, False), (11.0, "vil", 28, "#5a5040", 1.04, dict(W=1.1, gaunt=.4), True, True)]
BOYX, MAAX = 0.0, 1.9          # the boy sits between the villagers, his mother beside him (a step back)
def village(boy=True, maa=True, glowk=0., teen=False):
    """Everyone, in a row, facing -y. Returns dict of people."""
    P = {}
    for i, (x, kd, sd_, c, k, b, gr, mo) in enumerate(ROW): P[i] = Person(x, 0, kd, sd_, c, k, base=b, grey=gr, mous=mo, h=.042)
    if boy: P["boy"] = Person(BOYX, -.4, "boy", 1, "#8a6a3a", .80 if not teen else 1., pal=SKIN, base=dict(smile=.1, up=.66, lo=.48) if not teen else dict(jaw=1.04, up=.62), h=.032, z=-.8 if not teen else 0.)
    if maa: P["maa"] = Person(MAAX, .9, "maa", h=.032)
    mat_dhurrie()
    for i, (x, *_r) in enumerate(ROW): thali((x, -3.0, -6.2))
    if boy: P["thali"] = thali((BOYX, -3.0, -6.2), meat=False)
    return P
def glowfill(e=1.):
    """What the row of lanterns does to faces: a broad warm light low in front, a cool moon rim from behind."""
    light("AREA", (-4, -14, -4.5), 2000 * e, (1., .60, .28), 9., (-2, 0, -1), None, None, 2.); light("AREA", (14, 18, 10), 2200, (.5, .64, 1.), 10., (0, 0, -1)); light("AREA", (-16, 16, 8), 1800, (.5, .64, 1.), 10., (0, 0, -1))
def lamps(e=1.):
    glowfill(e); return [lantern((x, -1.2, -6.35), e) for x in (-12.2, -1.6, 9.2)] + [lantern((x, 3.5, 3.5), e * .8) for x in (-20, 14)]
def stare_all(P, t, t0, to=(0, -1.5), keys=None, k=None):
    """Villagers turn their heads to look at the boy (or at `to`) from t0, and never blink."""
    for i, p in P.items():
        if not isinstance(i, int): continue
        x = p.r.location.x; kk = SS(t0 + .06 * abs(i - 4.5), t0 + .06 * abs(i - 4.5) + .35, t) if k is None else k
        yaw = math.atan2(BOYX - x, 6.) * .9 * kk; p.pose(t, yaw=yaw, pitch=-.05 * kk, look=(mix(0, -yaw * .6, kk), .05 * kk), smile=round(mix(.15, .6, kk), 2), up=round(mix(.62, .82, kk), 2), lo=round(mix(.44, .56, kk), 2))
# ------------------------------------------------------------------ shots
def wide():          # 0: the whole village eating under lanterns
    courtyard(); P = village(); lamps(); light("AREA", (0, -30, 12), 2500, (.45, .58, 1.), 14., (0, 0, -3))
    def an(t):
        for i, p in P.items():
            if isinstance(i, int): p.pose(t, pitch=.18 + .05 * math.sin(t * 2.2 + i), op=.1 * max(0, math.sin(t * 3 + i * 1.7)))
        P["boy"].pose(t, pitch=.2, look=(0, -.1)); P["maa"].pose(t, pitch=.15, yaw=-.1)
        j = SS(0, 3.6, t); hand_cam((mix(-14, -6, j), mix(-30, -25, j), mix(1.5, .5, j)), (mix(-6, -1, j), 0, -2.6), t, 34, 2.8, (BOYX, 0, -2), .05)
    return an
def plates():        # 1: track along the thalis: meat, meat, meat... and one plate with only rotis
    courtyard(.5); P = village(); lamps(1.2)
    def an(t):
        for i, p in P.items():
            if isinstance(i, int): p.pose(t, pitch=.25)
        j = SS(3.6, 5.4, t); fx = mix(-10.5, -3.5, j); hand_cam((mix(-17, -12, j), -5.2, -5.0), (BOYX + 1, -3.0, -6.1), t, 46, 2.0, (fx, -3.0, -6.0), .02)
    return an
def boyplate():     # 1b: everyone's plate has meat. His has only rotis
    courtyard(.4); P = village(); lamps()
    def an(t):
        for i, p in P.items():
            if isinstance(i, int): p.pose(t, pitch=.25)
        P["boy"].pose(t, pitch=.3, look=(0, -.2)); j = SS(5.4, 7.0, t); hand_cam((BOYX + .4, mix(-10.5, -9.0, j), mix(.2, -.8, j)), (BOYX, -3.0, -6.2), t, 30, 2.8, (BOYX, -3.0, -6.2), .02)
    return an
def boyq():          # 2: "माँ... सबके पास मांस है?" the boy looks up at his mother
    courtyard(.4); P = village(); lamps()
    def an(t):
        P["boy"].pose(t, yaw=.38, pitch=-.05, look=(.25, .08), op=talking(t, "boy"), brow=.35, knit=-.2); P["maa"].pose(t, yaw=-.25, pitch=.1, look=(-.2, -.1))
        for i, p in P.items():
            if isinstance(i, int): p.pose(t, pitch=.22)
        bpy.context.view_layer.update(); b = P["boy"].h.off.matrix_world @ Vector((0, -.8, -.1)); hand_cam((b.x - 2.6, b.y - 10.5, b.z + .2), (b.x + .5, b.y, b.z - .3), t, 55, 2.0, tuple(b), .03)
    return an
def maaw():          # 3: she leans in and whispers, eyes sliding to the villagers
    courtyard(.4); P = village(); lamps()
    def an(t):
        k = SS(9.4, 10.2, t); P["maa"].pose(t, yaw=-.42 * k, pitch=.12 * k, roll=-.06 * k, look=(mix(-.2, .35, SS(11.2, 11.6, t)), -.05), op=talking(t, "maa", .2), brow=-.1, knit=.4); P["boy"].pose(t, yaw=.35, look=(.2, .05))
        for i, p in P.items():
            if isinstance(i, int): p.pose(t, pitch=.22)
        bpy.context.view_layer.update(); m = P["maa"].h.off.matrix_world @ Vector((0, -.8, -.1)); hand_cam((m.x + 2.8, m.y - 9.0, m.z + .1), tuple(m), t, 58, 1.8, tuple(m), .025)
    return an
def boyw():          # 4: "लेकिन क्यों माँ?"
    f = boyq(); return lambda t: f(t)
def maac():          # 5: cold. "पिशाच कभी पलक नहीं झपकाते..." she does not blink; slow push in
    courtyard(.35); P = village(); lamps(.8)
    def an(t):
        P["maa"].pose(t, yaw=-.3, pitch=.04, look=(.05, 0), op=talking(t, "maa", .22), brow=-.2, knit=.5, smile=0.); P["boy"].pose(t, yaw=.35)
        for i, p in P.items():
            if isinstance(i, int): p.pose(t, pitch=.22)
        bpy.context.view_layer.update(); m = P["maa"].h.off.matrix_world @ Vector((0, -.8, .05)); j = SS(13.6, 17.8, t); hand_cam((m.x + 1.4, m.y - mix(8.5, 5.6, j), m.z), tuple(m), t, 60, 1.6, tuple(m), .015)
    return an
def tired():         # 6: one night... the boy's eyes are heavy. He blinks.
    courtyard(.4); P = village(); lamps(.9)
    def an(t):
        bl = blink(t, BLINK); dr = SS(17.8, BLINK - .2, t) * .25
        P["boy"].pose(t, yaw=.02, pitch=.06, look=(0, -.05), bl=min(1, bl + dr), up=round(mix(.62, .22, SS(17.8, BLINK - .3, t)) * (1 - bl) - .3 * bl, 2), lo=.5)
        for i, p in P.items():
            if isinstance(i, int): p.pose(t, pitch=.22)
        bpy.context.view_layer.update(); b = P["boy"].h.off.matrix_world @ Vector((0, -.9, .3)); hand_cam((b.x + .15, b.y - 5.2, b.z + .05), tuple(b), t, 70, 1.4, tuple(b), .01)
    return an
def stare():         # 7: and the whole village is staring at him
    courtyard(.4); P = village(); lamps(.8)
    def an(t):
        stare_all(P, t, 20.15); P["boy"].pose(t, pitch=.1)
        j = SS(20.0, 22.4, t); hand_cam((mix(-4, -2, j), mix(-14, -11, j), -1.2), (-6, 0, -1.2), t, 32, 3., (-6, 0, -1), .02 + .04 * math.exp(-max(t - 20.2, 0) * 5))
    return an
def vil():           # 8: "बेटा... आज तुम्हारी आँखें कुछ ज़्यादा ही थकी हुई लग रही हैं।"
    courtyard(.4); P = village(); lamps(.8); p = P[4]
    def an(t):
        stare_all(P, t, 0, k=1.); k = SS(22.6, 24.4, t); p.pose(t, yaw=math.atan2(BOYX - p.r.location.x, 6.) * .9, roll=.18 * k, look=(-.3, .05), op=talking(t, "vil", .18), smile=round(mix(.6, 1.25, k), 2), W=round(mix(1., 1.35, k), 2), up=.84, lo=.6)
        bpy.context.view_layer.update(); m = p.h.off.matrix_world @ Vector((0, -.8, -.1)); hand_cam((m.x + 3.6, m.y - 8.0, m.z - .3), tuple(m), t, 56, 1.8, tuple(m), .015)
    return an
def reveal():        # 9: over the boy's shoulder: everyone, staring. "बाकी सब... पिशाच थे!"
    courtyard(.35); P = village(); L_ = lamps(.75)
    def an(t):
        stare_all(P, t, 0, k=1.); P["boy"].pose(t, yaw=0, pitch=.08); g = SS(28.3, 28.7, t)
        for i, p in P.items():
            if isinstance(i, int): (glow_eyes(p.h, .6 * g, (1., .25, .05)) if g > .02 else None); p.h.face(smile=round(.6 + .5 * g, 2), W=round(1 + .3 * g, 2), up=.84, lo=.6)
        for r, l in L_: l.data.energy = 1300 * .75 * (1 - .55 * g * (.6 + .4 * math.sin(t * 40)))
        j = SS(25.4, 29.6, t); hand_cam((BOYX + .5, mix(-25, -17, j), mix(.4, -1.0, j)), (BOYX - .4, 0, -1.8), t, 32, 4., (0, 0, -1), .02 + .07 * math.exp(-max(t - 28.4, 0) * 4) * (t > 28.4))
    return an
def boyt():          # 10: "माँ... तुमने मुझे इन सबके बीच क्यों रखा है?" trembling
    courtyard(.35); P = village(); lamps(.7)
    def an(t):
        b = P["boy"]; k = SS(29.6, 30.2, t); b.r.location = (BOYX + .03 * nz(t, 1, 20), -.4, -.8 + .02 * nz(t, 2, 22)); b.pose(t, yaw=.38 * k, pitch=-.02, look=(.3, .1), op=talking(t, "boy", .28), up=.9, lo=.66, brow=.9, knit=-.5)
        stare_all(P, t, 0, k=1.); bpy.context.view_layer.update(); m = b.h.off.matrix_world @ Vector((0, -.8, -.1)); hand_cam((m.x - 2.2, m.y - 8.0, m.z + .3), tuple(m), t, 58, 1.8, tuple(m), .02)
    return an
def maal():          # 11: a slow laugh. "...तो कब का मर चुका होता।"
    courtyard(.35); P = village(); lamps(.7)
    def an(t):
        k = SS(32.0, 33.2, t); lf = SS(34.2, 35.4, t); P["maa"].pose(t, yaw=-.32, pitch=-.12 * lf + .04 * math.sin(t * 7) * lf, roll=.08 * k, look=(.1, 0), op=round(max(talking(t, "maa", .2), .25 * lf * (.5 + .5 * math.sin(t * 13))), 2), smile=round(mix(.1, .9, k), 2), W=round(mix(1.04, 1.15, k), 2), up=.6, lo=.48)
        stare_all(P, t, 0, k=1.); bpy.context.view_layer.update(); m = P["maa"].h.off.matrix_world @ Vector((0, -.8, -.1)); hand_cam((m.x + 2.4, m.y - 8.4, m.z - .4), tuple(m), t, 55, 1.8, tuple(m), .02)
    return an
def maag():          # 12: her eyes start to glow yellow, the smile goes too wide
    courtyard(.3); P = village(); lamps(.55)
    def an(t):
        g = SS(GLOW, GLOW + 1.6, t); s_ = SS(GLOW + 1.0, 40.6, t); h = P["maa"]; glow_eyes(h.h, g) if g > .01 else None
        h.pose(t, yaw=-.28, pitch=.02, roll=.12 * s_, look=(.08, 0), smile=round(mix(.9, 1.35, s_), 2), W=round(mix(1.12, 1.6, s_), 2), up=round(mix(.6, .86, g), 2), lo=round(mix(.48, .6, g), 2), open=round(.20 * s_, 2))
        stare_all(P, t, 0, k=1.); bpy.context.view_layer.update(); m = h.h.off.matrix_world @ Vector((0, -.8, .05)); j = SS(35.6, 41.0, t); hand_cam((m.x + .8, m.y - mix(8.0, 4.6, j), m.z + .05), tuple(m), t, 62, 1.6, tuple(m), .012)
    return an
def later():         # 13: ten years later. The boy, grown, alone at the same mat, holds his last roti
    courtyard(.6); P = village(boy=True, maa=True, teen=True); lamps(.6); sk = SKINM(); rt = empty((BOYX, -2.3, -3.9)); ro = mat("roti2", srgb("#c8955a"), rough=.85, noise=.5, bump=(14, .5, "noise")); v, f, _, _ = uvsphere(1., 40, 16)
    A = meshobj(v * (.62, .62, .05), f, ro, None, rt); A.rotation_euler = (1.25, 0, 0)
    for sx in (-1, 1): hand([((sx * .55, .1, -.15), (sx * .62, -.15, .25), .14, .12, .05), ((sx * .62, .15, -.4), (sx * .9, 1.0, -1.4), .2, .28, .1)], sk, .03, rt)
    def an(t):
        P["boy"].pose(t, pitch=.28, look=(0, -.25), up=.55); glow_eyes(P["maa"].h, .7); P["maa"].pose(t, yaw=-.3, pitch=.15, look=(-.15, -.2), smile=.6, W=1.2, up=.8)
        stare_all(P, t, 0, k=.35)
        j = SS(41.0, 45.2, t); hand_cam((mix(3, 1.2, j), mix(-17, -12.5, j), mix(-.6, -1.4, j)), (BOYX + .3, -1.5, -2.5), t, 40, 2.4, (BOYX, -2.3, -3.9), .02)
    return an
def roti():          # 14: the last roti tears open by itself. Light spills out, and something stirs inside
    courtyard(.3); lamps(.3); mat_dhurrie(); thali((0, -1.0, -6.2), meat=False); r = empty((0, -1.0, -5.92)); ro = mat("roti3", srgb("#c8955a"), rough=.85, noise=.5, bump=(14, .5, "noise")); v, f, _, _ = uvsphere(1., 48, 20)
    H = []
    for sx in (-1, 1):
        e = empty((0, 0, 0), r); q = v * (.85, .85, .05); q[:, 0] = np.where(sx * q[:, 0] < .03 * np.sin(q[:, 1] * 23), .0, q[:, 0]); meshobj(q, f, ro, None, e); H.append(e)
    em = mat("inner", (0, 0, 0), emit=(1., .42, .06), estr=0.); c = meshobj(v * (.03, .8, .02), f, em, None, r); gl = light("POINT", (0, 0, .3), 0, (1., .48, .12), .3, None, r)
    dk = mat("tendril", srgb("#050403"), rough=.85, spec=.1); T = []
    def an(t):
        k = SS(BREAK, BREAK + 1.0, t)
        for e, sx in zip(H, (-1, 1)): e.location = (sx * .32 * k, 0, .05 * k); e.rotation_euler = (0, -sx * .25 * k, sx * .08 * k)
        em.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 14 * k * (1 + .2 * nz(t, 4, 14)); gl.data.energy = 260 * k * (1 + .15 * nz(t, 5, 12)); c.scale = (1 + 8 * k, 1, 1)
        u = SS(BREAK + .6, 47.6, t)
        while T: o = T.pop(); bpy.data.objects.remove(o)
        if u > .02:
            for i in range(6):
                pp = Vector(((i - 2.5) * .06, (i % 3 - 1) * .25, 0)); ch = []; a_ = i * 1.3
                for s_ in range(6): w = Vector((math.sin(a_ + s_ * .9 + t * 2.5) * .12, math.cos(a_ + s_ * .7) * .1, .22)) * (u * 1.2); ch.append((tuple(pp), tuple(pp + w), .05 * (1 - s_ / 6) + .01, .05 * (1 - (s_ + 1) / 6) + .006, .02)); pp = pp + w
                T.append(hand(ch, dk, .015, r))
        hand_cam((.4, -5.4 + .8 * SS(BREAK, 47.6, t), -3.0), (0, -1.0, -5.8), t, 52, 2.2, (0, -1.0, -5.9), .015 + .04 * k * math.exp(-max(t - BREAK, 0) * 3))
    return an
def scared():        # 15: and for the first time, his mother is afraid
    courtyard(.3); P = village(boy=False); L_ = lamps(.5); gl = light("POINT", (MAAX - 1.5, -3.5, -2.5), 0, (1., .5, .15), .5)
    def an(t):
        k = SS(47.75, 48.25, t); h = P["maa"]; glow_eyes(h.h, mix(1., .3, k)); gl.data.energy = 700 * (1 + .2 * nz(t, 3, 14))
        h.r.location = (MAAX, .9 + .5 * k, 0); h.pose(t, yaw=-.32 + .1 * k, pitch=-.12 * k, roll=-.05 * k, look=(-.2, -.15), smile=round(mix(1.2, -.3, k), 2), W=round(mix(1.5, 1.0, k), 2), up=round(mix(.86, 1.05, k), 2), lo=round(mix(.6, .72, k), 2), open=round(.3 * k, 2), brow=round(.9 * k, 2), knit=round(-.6 * k, 2))
        stare_all(P, t, 0, k=1.)
        bpy.context.view_layer.update(); m = h.h.off.matrix_world @ Vector((0, -.8, -.1)); hand_cam((m.x - 1.4, m.y - 7.0, m.z - .6), tuple(m), t, 58, 1.8, tuple(m), .02 + .06 * math.exp(-max(t - 47.8, 0) * 4) * (t > 47.8))
    return an
SHOTS_AI = [("wide", 0., 3.6, wide), ("plates", 3.6, 5.4, plates), ("boyplate", 5.4, 7.0, boyplate), ("boyq", 7.0, 9.4, boyq), ("maaw", 9.4, 12.6, maaw), ("boyw", 12.6, 13.6, boyw), ("maac", 13.6, 17.8, maac),
            ("tired", 17.8, 20.0, tired), ("stare", 20.0, 22.4, stare), ("vil", 22.4, 25.4, vil), ("reveal", 25.4, 29.6, reveal), ("boyt", 29.6, 32.0, boyt), ("maal", 32.0, 35.6, maal),
            ("maag", 35.6, 41.0, maag), ("later", 41.0, 45.2, later), ("roti", 45.2, 47.6, roti), ("scared", 47.6, END, scared)]
_sh.SHOTS[:] = SHOTS_AI
def after():         # 16: "आखिर उस रोटी में ऐसा क्या था?" his face in its light; something rises out of frame
    courtyard(.25); P = village(maa=False, teen=True); lamps(.3); gl = light("POINT", (BOYX, -3.4, -3.6), 0, (1., .46, .12), .5); dk = mat("tendril", srgb("#050403"), rough=.85, spec=.1); T = []; b = P["boy"]
    def an(t):
        k = SS(50.0, 52.6, t); gl.data.energy = 620 * (1 + .3 * nz(t, 3, 13)); b.r.location = (BOYX + .025 * nz(t, 1, 19), -.4 + .25 * k, .02 * nz(t, 2, 21)); b.pose(t, pitch=mix(.22, -.06, k), look=(0, mix(-.32, .10, k)), op=.10 + .16 * k, up=round(mix(.7, 1.0, k), 2), lo=.7, brow=.9, knit=-.6); stare_all(P, t, 0, k=1.)
        while T: bpy.data.objects.remove(T.pop())
        for i, x in enumerate((-1.3, -.75, .8, 1.35)):
            pp = Vector((x * .75, -2.4, -4.4)); ch = []; h = (1.6 + 4.6 * k) * (.8 + .1 * i)
            for s_ in range(7): w = Vector((-x * .05 + .10 * math.sin(i * 2 + s_ + t * 1.8), .03 * math.cos(s_ + i), h / 7)); ch.append((tuple(pp), tuple(pp + w), .15 * (1 - s_ / 7) + .02, .15 * (1 - (s_ + 1) / 7) + .015, .03)); pp = pp + w
            T.append(hand(ch, dk, .025))
        bpy.context.view_layer.update(); m = b.h.off.matrix_world @ Vector((0, -.8, -.1)); hand_cam((m.x + .3, m.y - mix(8.4, 6.6, k), m.z - .5), (m.x, m.y, m.z - .15), t, 55, None, None, .02)
    return an
SHOTS_AI.append(("after", END, 60., after))
# ------------------------------------------------------------------ onto the real voices (ai_time.py)
import ai_time, soundfile as _sf
_sh.VO, _sh.SRATE = _sf.read(_sh.ROOT + "/series/aakhri_insaan/voice/raw.wav"); WHO = {"boy": (1, 3, 8), "maa": (2, 4, 9), "vil": (6,)}; NOW = [0.]
def talking(t, who, amt=.32): return amt * 1.15 * env(NOW[0]) if any(ai_time.P[i] - .05 < NOW[0] < ai_time.Q[i] + .1 for i in WHO[who]) else 0.
def _real(bd):
    def b():
        f = bd()
        def an(t): NOW[0] = t; f(ai_time.O(t))
        return an
    return b
_sh.SHOTS[:] = [(n, ai_time.N(a), ai_time.END if n == "after" else ai_time.N(b), _real(bd)) for n, a, b, bd in SHOTS_AI]
