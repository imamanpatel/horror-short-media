"""Aakhri Din (आखिरी दिन) Part 2 in 3D: Abhishek learns the truth; at 12 he fades away; only his half-eaten sweet is left.
Reuses the Part 1 home and family (shots_ad). Reel clock = series/aakhri_din2/voice/timing.json. Every shot <= 2 s.
SHOTMOD=shots_ad2 python3 render3d.py <frames>   (shots ending _x are the same shots without Abhishek, for the fade)"""
import shots_ad as B
from shots_ad import *
import shots as _sh, soundfile as _sf, timing
_sh.VO, _sh.SRATE = _sf.read(_sh.ROOT + "/series/aakhri_din2/voice/raw.wav"); B.P_, B.Q_, B.G_, B.END = timing.load("aakhri_din2")
B.WHO.clear(); B.WHO.update({"maa": (3,), "abhi": (2, 4), "papa": (), "behen": (5,)}); B.HALF = True
N = 1.   # the whole part happens at night, before 12
def hide(p):
    for o in [p.r] + list(p.r.children_recursive): o.hide_render = True
def idle2(P, t, gone=False):
    """Night, everyone sad and looking at Abhishek (or at the empty place where he sat)."""
    a = P["abhi"]; a.pose(t, yaw=.03 * nz(t, 2, .7), pitch=.14, look=(0, -.1), op=talking(t, "abhi"), smile=.3, brow=.5, knit=-.4, up=.56)
    for n in ("papa", "maa", "behen"):
        p = P[n]; y = yaw_to(p, XA); p.pose(t, yaw=y, pitch=.12 + (.1 if gone else 0), look=(y * .5, -.08), op=talking(t, n), smile=.1, brow=.8, knit=-.65, up=.5)
def fam2(setup=None, poses=None, cam=None, gone=False, tear_of=None, tr=None):
    def b():
        R = home(N); P = family(); X = None
        if gone: hide(P["abhi"])
        if tear_of: X = tear(P[tear_of])
        if setup: setup(P, R)
        def an(t):
            flick(R, t); idle2(P, t, gone)
            if poses: poses(P, t)
            if X is not None: tear_at(X, SS(*tr, t))
            cam(P, R, t)
        return an
    return b
def C(who, t0, t1, poses=None, gone=False, tear_=None, **k): return fam2(None, poses, lambda P, R, t: cam_on(P[who], t, t0, t1, **k), gone, who if tear_ else None, tear_)
def T2(a, b_, t0, t1, poses=None, gone=False, **k): return fam2(None, poses, lambda P, R, t: cam_two(P[a], P[b_], t, t0, t1, **k), gone)
def W(t0, t1, poses=None, gone=False, lens=34, d=(-22, -17), z=(-1.2, -1.8)):
    tx = -.4 if gone else -1.7    # with him gone, frame the empty place in the middle
    def cm(P, R, t): j = SS(t0, t1, t); hand_cam((tx + mix(-1.2, .8, j), mix(*d, j), mix(*z, j)), (tx + mix(-.3, .3, j), 0, -2.8), t, lens, 2.8, (XA, 0, -2), .03)
    return fam2(None, poses, cm, gone)
def CL(t0, t1, hm, lens=60, d=(7.5, 5.5)): return clockshot(t0, t1, hm, N, lens, d)
def MITHAI(t0, t1, close_=False):
    def cm(P, R, t):
        j = SS(t0, t1, t); c = (XA - .55, -4.1, -5.95)
        if close_: hand_cam((c[0] + mix(-.9, -.3, j), c[1] - 2.4, c[2] + .9), c, t, 70, 1.4, c, .006)
        else: hand_cam((mix(-2.0, 1.4, j), -9.6, -2.4), (XA, -3.0, -6.1), t, 44, 1.8, (XA, -3.0, -6.1), .01)
    return fam2(None, None, cm, True)
# faces
def ab_read(P, t): P["abhi"].pose(t, yaw=.05, pitch=.36, look=(0, -.35), smile=0., brow=.6, knit=-.5, up=.6, lo=.48)
def ab_know(P, t): k = SS(5.0, 5.8, t); P["abhi"].pose(t, yaw=mix(0, -.15, k), pitch=mix(.3, .05, k), look=(mix(0, -.2, k), mix(-.3, 0, k)), smile=0., brow=mix(.5, .95, k), knit=-.6, up=mix(.6, .72, k), lo=.5)
def ab_broken(P, t): P["abhi"].pose(t, yaw=-.28 + .05 * math.sin(t * 1.1), pitch=.1, roll=.03, look=(-.28, 0), op=talking(t, "abhi"), smile=.05, brow=.85, knit=-.7, up=.46, lo=.44)
def ab_smile(P, t): P["abhi"].pose(t, yaw=-.3, pitch=.06, look=(-.3, 0), op=talking(t, "abhi"), smile=.6, W=1.12, brow=.7, knit=-.55, up=.44)
def ab_laugh(P, t): P["abhi"].pose(t, yaw=.05, pitch=-.06 + .05 * math.sin(t * 9), look=(0, .05), op=round(.22 + .1 * math.sin(t * 13), 2), smile=1.1, W=1.25, up=.48, lo=.42)
def maa_cry2(P, t): P["maa"].pose(t, yaw=yaw_to(P["maa"], XA) * .8, pitch=.1, roll=.06, look=(.2, -.04), op=talking(t, "maa"), smile=.1, brow=.95, knit=-.8, up=.36, lo=.42)
def maa_smile(P, t): P["maa"].pose(t, yaw=yaw_to(P["maa"], XA), pitch=.04, look=(.2, 0), smile=.85, W=1.15, brow=.3, up=.52)
def papa_cry(P, t): P["papa"].pose(t, yaw=yaw_to(P["papa"], XA) * .7, pitch=.22, look=(.15, -.15), smile=0., brow=.9, knit=-.75, up=.4, lo=.44)
def papa_smile(P, t): P["papa"].pose(t, yaw=yaw_to(P["papa"], XA), pitch=.02, look=(.2, 0), smile=.85, W=1.12, up=.5)
def beh_cry(P, t): P["behen"].pose(t, yaw=-.38, pitch=.0 + .03 * math.sin(t * 7), roll=-.05, look=(-.35, .05), op=talking(t, "behen"), smile=0., brow=1., knit=-.85, up=.4, lo=.46)
def beh_smile(P, t): P["behen"].pose(t, yaw=-.35, pitch=-.08 + .05 * math.sin(t * 11), look=(-.3, .1), op=round(.18 + .1 * math.sin(t * 15), 2), smile=1.2, W=1.25, up=.45)
def happy(P, t): ab_laugh(P, t); maa_smile(P, t); papa_smile(P, t); beh_smile(P, t)
def fam_cry(P, t): maa_cry2(P, t); papa_cry(P, t); beh_cry(P, t)
def both(*fs): return lambda P, t: [f(P, t) for f in fs]
def paper(t0, t1, k=0):
    def b():
        box((-30, 12, -30), (30, 12.5, 30), mat("pbg", srgb("#5a2a14"), rough=.9, noise=.4)); r = empty((0, 0, 0)); letterpaper(r)
        lantern((-2.6, -3, -2.4), .8); light("AREA", (5, -4, -2), 180, (1., .6, .3), 3., (0, 0, 0))
        def an(t):
            r.rotation_euler = (.12 + .03 * nz(t, 1, 9), .04 * nz(t, 2, 11), .06 * nz(t, 3, 7)); j = SS(t0, t1, t)
            if k == 0: hand_cam((mix(-1.5, .5, j), mix(-9, -7, j), .8), (0, 0, .3), t, 50, 2.2, (0, 0, 0), .02)
            else: hand_cam((-.2, mix(-4.6, -3.6, j), .3), (-.3, 0, .2 - .4 * j), t, 60, 1.4, (-.3, 0, 0), .02)
        return an
    return b
NIGHT = lambda m0, rate=.04: (lambda t: (11, m0 + rate * t, (t * 6) % 60))
TWELVE = 50.6
def at12(t): s = (t - TWELVE) * 6.0; return (11, 59 + s / 3600, 60 + s) if s < 0 else (12, 0, s % 60)
SHOTS_AD2 = [
 ("a_read", 0., 1.7, C("abhi", 0., 1.7, ab_read, d=(6.2, 5.2))), ("a_paper", 1.7, 3.4, paper(1.7, 3.4)), ("a_maa", 3.4, 5.0, C("maa", 3.4, 5.0, maa_cry2, side=.6)),
 ("a_know", 5.0, 6.5, C("abhi", 5.0, 6.5, ab_know, d=(6.0, 4.8))), ("a_papa", 6.5, 7.86, C("papa", 6.5, 7.86, papa_cry, side=-.8)),
 ("b_paper", 7.86, 9.6, paper(7.86, 9.6, 1)), ("b_abhi", 9.6, 11.2, C("abhi", 9.6, 11.2, ab_know, tear_=(9.9, 11.4), d=(5.4, 4.6), lens=66)), ("b_wide", 11.2, 12.63, W(11.2, 12.63)),
 ("c_abhi", 12.63, 14.4, C("abhi", 12.63, 14.4, ab_broken, side=-1.)), ("c_maa", 14.4, 16.1, C("maa", 14.4, 16.1, maa_cry2, tear_=(14.5, 16.3))), ("c_abhi2", 16.1, 17.8, C("abhi", 16.1, 17.8, ab_broken, tear_=(16.3, 18.0), d=(5.6, 4.8))),
 ("c_papa", 17.8, 19.4, C("papa", 17.8, 19.4, papa_cry, d=(6.4, 5.4))), ("c_abhi3", 19.4, 21.15, C("abhi", 19.4, 21.15, ab_broken, tear_=(19.5, 21.4), d=(4.8, 4.2), lens=70)),
 ("d_maa", 21.15, 22.9, C("maa", 21.15, 22.9, maa_cry2, side=-.8)), ("d_abhi", 22.9, 24.6, C("abhi", 22.9, 24.6, ab_broken, side=-1.2)), ("d_maa2", 24.6, 26.42, C("maa", 24.6, 26.42, maa_cry2, tear_=(24.7, 26.6), d=(5.0, 4.3), lens=68)),
 ("e_abhi", 26.42, 28.2, C("abhi", 26.42, 28.2, ab_smile, tear_=(26.5, 28.4), side=-1.)), ("e_maa", 28.2, 29.9, C("maa", 28.2, 29.9, maa_cry2, d=(6.6, 5.8))), ("e_abhi2", 29.9, 31.7, C("abhi", 29.9, 31.7, ab_smile, d=(5.6, 4.8))),
 ("e_two", 31.7, 32.8, T2("maa", "abhi", 31.7, 32.8, both(maa_cry2, ab_smile))), ("e_beh", 32.8, 33.92, C("behen", 32.8, 33.92, beh_cry, side=.8, d=(6.2, 5.2))),
 ("f_beh", 33.92, 35.7, C("behen", 33.92, 35.7, beh_cry, tear_=(34.0, 35.9), d=(5.6, 4.8))), ("f_abhi", 35.7, 36.9, C("abhi", 35.7, 36.9, ab_smile, side=1.)), ("f_beh2", 36.9, 38.04, C("behen", 36.9, 38.04, beh_cry, d=(4.8, 4.2), lens=66)),
 ("g_wide", 38.04, 39.8, W(38.04, 39.8, happy)), ("g_abhi", 39.8, 41.5, C("abhi", 39.8, 41.5, happy, side=-.6)), ("g_beh", 41.5, 43.2, C("behen", 41.5, 43.2, happy, side=.8)),
 ("g_papa", 43.2, 44.9, C("papa", 43.2, 44.9, happy, side=1.)), ("g_maa", 44.9, 46.6, C("maa", 44.9, 46.6, happy, side=.6)), ("g_clock", 46.6, 48.3, CL(46.6, 48.3, NIGHT(56.0, .3))),
 ("g_clock2", 48.3, 50.1, CL(48.3, 50.1, lambda t: at12(t), 70, (5.6, 4.8))),
 ("h_clock", 50.1, 51.2, CL(50.1, 51.2, lambda t: at12(t), 56, (6.0, 5.6))), ("v_abhi", 51.2, 53.0, C("abhi", 51.2, 53.0, ab_smile, d=(6.2, 5.6))), ("v_wide", 53.0, 54.6, W(53.0, 54.6, fam_cry, d=(-18, -16.5))),
 ("h_empty", 54.6, 56.12, W(54.6, 56.12, fam_cry, True, 34, (-19, -16.5))),
 ("i_maa", 56.12, 57.8, C("maa", 56.12, 57.8, maa_cry2, True, (56.2, 58.0), d=(5.4, 4.6), lens=66)), ("i_papa", 57.8, 58.9, C("papa", 57.8, 58.9, papa_cry, True, (57.8, 59.1), d=(5.4, 4.8))),
 ("i_beh", 58.9, 60.05, C("behen", 58.9, 60.05, beh_cry, True, (58.9, 60.2), d=(5.0, 4.4))),
 ("j_thali", 60.05, 61.8, MITHAI(60.05, 61.8)), ("j_mithai", 61.8, 63.5, MITHAI(61.8, 63.5, True)), ("j_mithai2", 63.5, 64.8, MITHAI(63.5, 64.8, True)),
 ("j_par", 64.8, 66.14, T2("papa", "maa", 64.8, 66.14, fam_cry, True)),
 ("k_wide", 66.14, 67.9, W(66.14, 67.9, fam_cry, True)), ("k_maa", 67.9, 69.6, C("maa", 67.9, 69.6, maa_cry2, True, d=(6.4, 5.6))), ("k_beh", 69.6, 71.3, C("behen", 69.6, 71.3, beh_cry, True, d=(5.8, 5.0))),
 ("k_clock", 71.3, 73.0, CL(71.3, 73.0, lambda t: (12, (t - TWELVE) / 60 * 4, (t * 6) % 60), 60, (8, 7))), ("k_papa", 73.0, 74.7, C("papa", 73.0, 74.7, papa_cry, True, side=1.)),
 ("k_mithai", 74.7, 76.4, MITHAI(74.7, 76.4, True)), ("k_wide2", 76.4, 78.1, W(76.4, 78.1, fam_cry, True, 30, (-17, -22))),
 ("k_clock2", 78.1, 79.2, CL(78.1, 79.2, lambda t: (12, 2, (t * 6) % 60), 50, (9, 8.5))), ("k_end", 79.2, 80.5, W(79.2, 80.5, fam_cry, True, 28, (-22, -25))),
 ("l_two", 80.5, 82.2, T2("maa", "behen", 80.5, 82.2, both(maa_smile, beh_smile), True, d=(15, 13))), ("l_mithai", 82.2, 83.7, MITHAI(82.2, 83.7)),
 ("l_end", 83.7, 85.3, W(83.7, 85.3, both(maa_smile, papa_smile, beh_smile), True, 28, (-20, -24))),
]
_sh.SHOTS[:] = SHOTS_AD2 + [("v_abhi_x", 51.2, 53.0, C("abhi", 51.2, 53.0, ab_smile, True, d=(6.2, 5.6))), ("v_wide_x", 53.0, 54.6, W(53.0, 54.6, fam_cry, True, d=(-18, -16.5)))]
assert all(b - a <= 2.01 for _, a, b, _ in SHOTS_AD2), [(n, b - a) for n, a, b, _ in SHOTS_AD2 if b - a > 2.01]
assert all(abs(SHOTS_AD2[i][2] - SHOTS_AD2[i + 1][1]) < 1e-6 for i in range(len(SHOTS_AD2) - 1))
