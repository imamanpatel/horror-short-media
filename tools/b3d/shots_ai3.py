"""Aakhri Insaan Part 3 (finale) in 3D, on the reel clock of series/aakhri3/voice/timing.json.
SHOTMOD=shots_ai3 python3 render3d.py <frames>"""
from shots import *
from shots import S as SS
import shots as _sh, numpy as np
import shots_ai as A
from shots_ai import courtyard, lantern, thali, Person, ROW, glowfill, glow_eyes, mat_dhurrie, village, lamps, stare_all, BOYX, MAAX
import soundfile as _sf, timing
_sh.VO, _sh.SRATE = _sf.read(_sh.ROOT + "/series/aakhri3/voice/raw.wav"); P_, Q_, G_, END = timing.load("aakhri3")
WHO = {"boy": (1, 5), "maa": (2, 4, 6)}
def talking(t, who, amt=.3): return amt * 1.15 * env(t) if any(P_[i] - .05 < t < Q_[i] + .1 for i in WHO[who]) else 0.
def nail(parent, loc):
    v, f, _, _ = uvsphere(1., 32, 14); n = meshobj(v * (.115, .15, .014), f, mat("nail", srgb("#d9b0a0"), rough=.25, coat=.8), None, parent); n.location = loc
    t = meshobj(v * (.085, .035, .017), f, mat("nailtip", srgb("#efe6d6"), rough=.35), None, parent); t.location = (loc[0], loc[1] + .11, loc[2] + .003)
    s = meshobj(v * (.11, .05, .02), f, mat("nailskin", srgb("#5a2a1e"), rough=.6), None, parent); s.location = (loc[0], loc[1] - .11, loc[2] - .004); return n
def later_():       # 0: ten years later. Same courtyard, same row, he is grown. She sets down the roti.
    courtyard(.6); P = village(teen=True); L = lamps(.6)
    def an(t):
        P["boy"].pose(t, pitch=.26, look=(0, -.2)); P["maa"].pose(t, yaw=-.35, pitch=.18, look=(-.2, -.2), smile=.5, W=1.15, up=.7); stare_all(P, t, 0, k=.3)
        j = SS(0, 4.4, t); hand_cam((mix(-9, -3, j), mix(-28, -18, j), mix(1.5, -.4, j)), (mix(-2, BOYX + .6, j), 0, mix(-2.5, -3.2, j)), t, 34, 2.8, (BOYX, -1, -2.5), .02)
    return an
def nailroti():     # 1: the roti tears, and inside is a human fingernail
    courtyard(.3); lamps(.35); mat_dhurrie(); thali((0, -1.0, -6.2), meat=False); r = empty((0, -1.0, -5.92)); ro = mat("roti3", srgb("#c8955a"), rough=.85, noise=.5, bump=(14, .5, "noise")); v, f, _, _ = uvsphere(1., 48, 20); H = []
    for sx in (-1, 1):
        e = empty((0, 0, 0), r); q = v * (.85, .85, .05); q[:, 0] = np.where(sx * q[:, 0] < .03 * np.sin(q[:, 1] * 23), .0, q[:, 0]); meshobj(q, f, ro, None, e); H.append(e)
    nl = nail(r, (0, -.05, .02)); light("AREA", (-2, -4, -3), 120, (1., .62, .3), 2., (0, -1, -5.9)); sp = light("SPOT", (0, -2.2, -3.6), 0, (1., .8, .6), .2, (0, -1.0, -5.9), None, .5)
    def an(t):
        k = SS(4.4, 5.4, t)
        for e, sx in zip(H, (-1, 1)): e.location = (sx * .34 * k, 0, .03 * k); e.rotation_euler = (0, -sx * .22 * k, sx * .06 * k)
        sp.data.energy = 90 * SS(5.6, 6.4, t); j = SS(4.4, 8.3, t)
        hand_cam((.3, mix(-5.4, -3.6, j), mix(-3.6, -4.3, j)), (0, -1.0, -5.9), t, mix(46, 58, j), 1.8, (0, -1.05, -5.9), .012 + .05 * math.exp(-max(t - 6.0, 0) * 4) * (t > 6.0))
    return an
def boyq():         # 2: "माँ… ये… ये किसका है?"
    courtyard(.35); P = village(teen=True); lamps(.6)
    def an(t):
        b = P["boy"]; b.r.location = (BOYX + .025 * nz(t, 1, 20), -.4, .02 * nz(t, 2, 22)); b.pose(t, yaw=.38, pitch=-.02, look=(.3, .1), op=talking(t, "boy"), up=.85, lo=.62, brow=.9, knit=-.5)
        P["maa"].pose(t, yaw=-.3, pitch=.1, look=(-.15, -.05), smile=.55, W=1.15); stare_all(P, t, 0, k=.4)
        bpy.context.view_layer.update(); m = b.h.off.matrix_world @ Vector((0, -.8, -.1)); hand_cam((m.x - 2.4, m.y - 8.4, m.z + .3), tuple(m), t, 56, 1.8, tuple(m), .02)
    return an
def maab():         # 3: "बेटा… आज तुम्हारी बारी है।" her smile spreads, eyes start to burn
    courtyard(.3); P = village(teen=True); lamps(.5)
    def an(t):
        k = SS(12.2, 15.0, t); h = P["maa"]; glow_eyes(h.h, .9 * k) if k > .02 else None
        h.pose(t, yaw=-.3, pitch=.03, roll=.1 * k, look=(.1, 0), op=round(talking(t, "maa", .22), 2), smile=round(mix(.5, 1.3, k), 2), W=round(mix(1.12, 1.55, k), 2), up=round(mix(.62, .86, k), 2), lo=round(mix(.48, .6, k), 2))
        stare_all(P, t, 0, k=1.); bpy.context.view_layer.update(); m = h.h.off.matrix_world @ Vector((0, -.8, .05)); j = SS(11.3, 15.7, t); hand_cam((m.x + .9, m.y - mix(8.6, 5.0, j), m.z), tuple(m), t, 60, 1.6, tuple(m), .012 + .07 * math.exp(-max(t - 15.6, 0) * 5) * (t > 15.6))
    return an
def back():         # 4: he backs away; every head turns with him. Then he remembers: they never blink.
    courtyard(.35); P = village(teen=True); L = lamps(.55)
    def an(t):
        u = SS(15.7, 19.5, t); b = P["boy"]; b.r.location = (BOYX + .03 * nz(t, 1, 18), -.4 - 3.2 * u, .02 * nz(t, 2, 20)); b.pose(t, yaw=.1, pitch=-.05, look=(0, .05), up=.95, lo=.7, brow=1., knit=-.6, op=.08)
        stare_all(P, t, 15.8); glow_eyes(P["maa"].h, .9)
        for i, p in P.items():
            if isinstance(i, int) and SS(19.9, 20.4, t) > .02: glow_eyes(p.h, .5 * SS(19.9, 20.4, t), (1., .3, .05))
        j = SS(15.7, 22.4, t); hand_cam((mix(4, 1.5, j), mix(-22, -16, j), mix(-.5, -1.2, j)), (mix(-1, 0, j), 0, -1.6), t, 34, 3., (0, -1, -1.5), .02)
    return an
def shut():         # 5: "उसने अपनी आँखें बंद कर लीं…" his eyes close and stay closed
    courtyard(.35); P = village(teen=True); lamps(.5)
    def an(t):
        c = SS(23.9, 24.5, t); b = P["boy"]; b.pose(t, yaw=0, pitch=.05, look=(0, 0), up=round(mix(.95, -.3, c), 2), lo=.66, brow=round(mix(1., .3, c), 2), knit=round(-.6 * (1 - c), 2))
        bpy.context.view_layer.update(); m = b.h.off.matrix_world @ Vector((0, -.9, .3)); hand_cam((m.x + .1, m.y - mix(6.0, 4.4, SS(22.4, 25.8, t)), m.z + .05), tuple(m), t, 70, 1.4, tuple(m), .008)
    return an
def empty_():       # 6: he opens them. The whole village is gone. Only माँ, sitting where she always sat.
    courtyard(.55); P = village(teen=True); lamps(.45)
    for i, p in list(P.items()):
        if isinstance(i, int): p.r.location.z = -90
    def an(t):
        h = P["maa"]; glow_eyes(h.h, 1.1); h.pose(t, yaw=-.25, pitch=.02, look=(.05, .02), op=round(talking(t, "maa", .2), 2), smile=.9, W=1.3, up=.82, lo=.58)
        P["boy"].pose(t, yaw=.3, pitch=.05, look=(.25, 0), up=.95, lo=.7, brow=1., knit=-.6)
        bpy.context.view_layer.update(); m = h.h.off.matrix_world @ Vector((0, -.8, 0)); j = SS(25.8, 31.0, t)
        hand_cam((mix(-7, m.x + .6, j), mix(-27, -9.5, j), mix(1.2, m.z, j)), (mix(-2, m.x, j), mix(0, m.y, j), mix(-2.5, m.z, j)), t, mix(30, 50, j), 2.4, tuple(m), .015)
    return an
def boyl():         # 7: "अगर मैं आखिरी इंसान हूँ… तो मुझे जन्म किसने दिया?"
    courtyard(.35); P = village(teen=True); lamps(.45)
    for i, p in list(P.items()):
        if isinstance(i, int): p.r.location.z = -90
    def an(t):
        b = P["boy"]; b.pose(t, yaw=.35, pitch=.0, look=(.25, .05), op=talking(t, "boy", .26), up=.8, lo=.6, brow=.7, knit=-.4)
        bpy.context.view_layer.update(); m = b.h.off.matrix_world @ Vector((0, -.8, -.1)); hand_cam((m.x - 1.6, m.y - mix(8.0, 6.4, SS(31.0, 35.0, t)), m.z + .1), tuple(m), t, 58, 1.8, tuple(m), .012)
    return an
def maag():         # 8: "तुम्हें मैंने जन्म नहीं दिया बेटा…" slow push in, eyes burning
    courtyard(.3); P = village(teen=True); lamps(.4)
    for i, p in list(P.items()):
        if isinstance(i, int): p.r.location.z = -90
    def an(t):
        h = P["maa"]; glow_eyes(h.h, 1.3); h.pose(t, yaw=-.28, pitch=-.04, roll=.06, look=(.08, 0), op=round(talking(t, "maa", .2), 2), smile=.7, W=1.25, up=.86, lo=.6)
        bpy.context.view_layer.update(); m = h.h.off.matrix_world @ Vector((0, -.8, .05)); j = SS(35.0, 40.0, t); hand_cam((m.x + .6, m.y - mix(7.6, 4.2, j), m.z + .05), tuple(m), t, 62, 1.6, tuple(m), .01)
    return an
def grave():        # 9: कब्रिस्तान: crooked graves under the moon, one dug open and empty
    reset_ok = True; mud = mat("gmud", srgb("#3a2c20"), rough=.95, bump=(6, .5, "noise"), noise=.4); box((-60, -60, -7.2), (60, 80, -7.0), mud)
    box((-60, 70, -7), (60, 70.5, 60), mat("sky", (0, 0, 0), emit=(.03, .05, .12), estr=1.)); v, f, _, _ = uvsphere(3., 32, 20); meshobj(v, f, mat("moon", (0, 0, 0), emit=(.85, .92, 1.), estr=4.)).location = (-14, 69, 30)
    st = mat("stone", srgb("#6a6a64"), rough=.85, bump=(10, .5, "noise"), noise=.5); rg = np.random.default_rng(7)
    for i in range(14):
        x, y = rg.uniform(-14, 14), rg.uniform(2, 40); o = box((-.9, -.25, 0), (.9, .25, 2.4), st, .2); o.location = (x, y, -7.0); o.rotation_euler = (rg.normal() * .12, rg.normal() * .1, rg.normal() * .3)
    hole = mat("hole", (.003, .002, .002), rough=1.); box((-1.4, -3.0, -7.06), (1.4, 1.0, -6.99), hole); mound = meshobj(v * (.8, .9, .25), f, mud); mound.location = (2.6, -1, -7.0)
    box((-.9, 1.3, -7.0), (.9, 1.8, -4.4), st, .2); A.hand([((-12, 20, -7), (-11, 20, 6), 1.0, .6, .3), ((-11, 20, 4), (-6, 21, 11), .5, .2, .3), ((-11.5, 20, 3), (-17, 19, 9), .4, .18, .3)], mat("bark", srgb("#1c1510"), rough=.9), .2) if hasattr(A, "hand") else None
    light("SUN", (0, 0, 0), 1.2, (.55, .68, 1.), .02, (0, 30, -12)); light("AREA", (0, -6, 6), 2500, (.5, .64, 1.), 14, (0, 6, -7)); light("AREA", (-10, 30, 4), 1500, (.5, .64, 1.), 10, (0, 0, -7))
    def an(t):
        j = SS(39.6, 42.0, t); hand_cam((mix(1.5, .5, j), mix(-15, -12, j), mix(-1.5, -2.6, j)), (0, mix(10, 6, j), -5.8), t, 30, 4., (0, 4, -6), .02)
    return an
def smile_():       # 10: in the black, his face; at the giggle his eyes light up and he grins
    courtyard(.0); P = village(teen=True, maa=False); A.glowfill(.0)
    for i, p in list(P.items()):
        if isinstance(i, int): p.r.location.z = -90
    rim = light("AREA", (2, -6, -1), 0, (.5, .64, 1.), 3, (0, 0, -1.5))
    def an(t):
        g = SS(47.0, 47.6, t); b = P["boy"]; glow_eyes(b.h, 1.4 * g, (1., .25, .05)) if g > .02 else None; rim.data.energy = 60 + 180 * g
        b.pose(t, yaw=0, pitch=-.03, look=(0, 0), smile=round(mix(0, 1.3, g), 2), W=round(mix(1., 1.4, g), 2), up=.75, lo=.55)
        bpy.context.view_layer.update(); m = b.h.off.matrix_world @ Vector((0, -.8, .05)); hand_cam((m.x, m.y - mix(6.0, 4.8, SS(45.6, 48.8, t)), m.z), tuple(m), t, 62, 1.6, tuple(m), .006)
    return an
SHOTS_AI3 = [("later3", 0., 4.4, later_), ("nailroti", 4.4, 8.3, nailroti), ("boyq3", 8.3, 11.3, boyq), ("maab", 11.3, 15.7, maab), ("back", 15.7, 22.4, back), ("shut", 22.4, 25.8, shut),
             ("empty3", 25.8, 31.0, empty_), ("boyl", 31.0, 35.0, boyl), ("maag3", 35.0, 39.95, maag), ("grave", 39.95, 42.0, grave), ("smile3", 45.6, 48.8, smile_)]
_sh.SHOTS[:] = SHOTS_AI3
