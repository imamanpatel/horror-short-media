#!/usr/bin/env python3
"""Animated flat-drawn reel "कुएं की आवाज़" (original story, sound-led: the narrator's own voice is the twist).
usage: python3 tools/kuenkiawaaz_anim.py <out.mp4> | --times | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, soundfile as sf
import flat_kit as kit
import audio_fx
from flat_kit import *
from cast import *
CAST["boy"] = ("#a8703f", "#64391c", "#17100d", "#2f7f8c", "#1c5560"); CAST["chhotu"] = ("#b07a4a", "#6b4022", "#17100d", "#d8d2bd", "#9a8f70")


def well_voice(x):
    """The narrator's own voice, coming back up a stone shaft."""
    y = band(x, 110, 4200) * 1.15; n = len(x) + int(1.5 * SR); o = np.zeros(n, np.float32)
    for d, g in ((0, 1.), (.36, .20), (.72, .10), (1.05, .05)): i = int(d * SR); o[i:i + len(y)] += (y * g).astype(np.float32)[:n - i]
    o = audio_fx.reverb(o, 1.4, .45, .15, seed=9)[:n]; f = int(.5 * SR); o[-f:] *= np.linspace(1, 0, f); return o.astype(np.float32)
def child(x):
    sf.write("/tmp/_c_in.wav", x, SR); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/_c_in.wav", "-af", "rubberband=pitch=1.26:tempo=1.06", "/tmp/_c_out.wav"], check=True)
    y, _ = sf.read("/tmp/_c_out.wav", dtype="float32"); return audio_fx.reverb(y, .4, .12, .08, seed=5)[:len(y) + int(.1 * SR)]
kit.VOICE_FX = lambda x, pitch, default: well_voice(x) if pitch < .8 else child(x); kit.VOICE_TAG = "well4"
IDS, START, CUE, END, TOTAL = kit.setup("kuenkiawaaz", {"hook": .35, "bhai": .3, "shout": .9, "silence": 1.1, "home": .7, "night": .3, "run": .35, "lean": .5, "save": .9, "mute": .9, "end": 2.7})
P = lambda s, i: CUE[s][i][1]
KOI = kit.q("hook", 0, .62); ASK = P("hook", 1) - .12; NO = P("hook", 2); YELL = kit.q("shout", 1, .62); OPENM = kit.q("home", 1, .25); GRAB = kit.q("save", 0, .5); YANK = kit.q("save", 0, .68); GONE = kit.q("mute", 0, .62)
DOWN = kit.q("end", 0, .26); WHO = kit.q("end", 0, .60); FIN = CUE["end"][0][2]; ECHO = FIN + .25
_raw, _ = sf.read(f"{kit.CACHE}/raw.wav", dtype="float32"); _e = np.convolve(np.abs(_raw), np.ones(1200) / 1200, mode="same"); _e = np.clip(_e / np.percentile(_e[_e > .01], 90), 0, 1)
def loud(t): return float(_e[min(max(int(t * SR), 0), len(_e) - 1)])
def talking(sc, t): return any(p[3] and p[1] < t < p[2] - .9 * (sc != "bhai") for p in CUE[sc])


# ------------------------------------------------------------------ the well
DAY = ("#f3c56a", "#f7e2a0", "#e9a94a"); NIGHT = ("#1d1640", "#3a2c6e", "#140f2c")
def bricks(c, x, y, r0, n, k, cols, dim=.80):
    """Stone courses around (x, y); each ring is larger and darker (looking up) or smaller and darker (looking down)."""
    rings = [r0 * k ** j for j in range(n + 1)]
    order = range(n - 1, -1, -1) if k > 1 else range(n)
    for j in order:
        a, b = rings[j], rings[j + 1]; m = 14; R_ = (a + b) / 2; w_ = abs(b - a)
        ell(c, x, y, max(a, b), max(a, b)); fill(c, blend("#000000", cols[2], dim ** j * .55))
        for i in range(m):
            th = (i + .5 * (j % 2)) * 2 * math.pi / m; c.new_sub_path(); c.arc(x, y, R_, th + .035, th + 2 * math.pi / m - .035); stroke(c, blend("#05060a", cols[(i * 5 + j * 3) % 2], dim ** j), w_ * .86)
def up(c, t, sky=DAY, night=False, who=(), rings=None, r=330, y=640, shut=0.):
    """From the bottom of the well, looking up. who = [(name, x, y, scale, kwargs)]"""
    c.rectangle(-400, -400, 1900, 2800); fill(c, "#05060a"); bricks(c, 540, y, r * 1.02, 7, 1.27, ("#6f6a45", "#5d5f3e", "#33351f") if not night else ("#3b3a5c", "#2e2c4c", "#171530"), .74)
    c.save(); ell(c, 540, y, r, r); c.clip(); grad(c, y - r, y + r, [(0, sky[0]), (.6, sky[1]), (1, sky[2])])
    if night: ell(c, 540 - r * .45, y - r * .5, r * .16, r * .16); fill(c, "#eef0dc"); glow(c, 540 - r * .45, y - r * .5, r * .8, "#c8c0ff", .5)
    else: glow(c, 540 + r * .4, y - r * .5, r * 1.1, "#fffbe0", .9)
    for n, dx, dy, k, kw in who: bust(c, n, 540 + dx, y + dy, k, t=t, **kw)
    c.restore(); ell(c, 540, y, r + 4, r + 4); stroke(c, "#1a1a10" if not night else "#0c0a1c", 16)
    if rings is not None: waves(c, t, 540, y, rings, r)
def waves(c, t, x, y, a, r, col="#fff3c0", n=5, v=620, w=12):
    for i in range(n):
        u = t - a - i * .17
        if 0 < u < 1.5: ell(c, x, y, r + u * v, r + u * v); stroke(c, col, w, .75 * (1 - u / 1.5))
def down(c, t, night=False, z=0., water=True, hands=False):
    """Leaning over the rim, looking down. z 0..1 = falling in."""
    g = ("#b98a3e", "#8f6a2c") if not night else ("#2a2350", "#191434"); grad(c, -400, 2400, [(0, g[0]), (1, g[1])]); rnd = [((i * i * 37 + i * 211) % 1200 - 60, (i * i * 53 + i * 419) % 2000 - 40) for i in range(46)]
    for px, py in rnd: c.move_to(px, py); c.line_to(px + 10, py - 34); c.move_to(px, py); c.line_to(px - 12, py - 26)
    stroke(c, "#6d7a2c" if not night else "#3b3a6c", 7, .7)
    c.save(); s = 1 + 3.2 * z; c.translate(540, 760); c.scale(s, s); ell(c, 0, 14, 520, 520); fill(c, "#000000", .3)
    for i in range(18): th = i * 2 * math.pi / 18; c.save(); c.rotate(th); rr(c, 398, -76, 118, 150, 26); fill(c, ("#a9a08a", "#8f8872", "#b8ae95")[i % 3] if not night else ("#4f4a78", "#443f6a", "#5a5488")[i % 3]); c.restore()
    ell(c, 0, 0, 404, 404); fill(c, "#0a0b0a"); bricks(c, 0, 0, 400, 7, .80, ("#6f6a45", "#5d5f3e", "#33351f") if not night else ("#3b3a5c", "#2e2c4c", "#171530"), .66); ell(c, 0, 0, 86, 86); fill(c, "#020304")
    if water: ell(c, -20, -18, 34, 12); fill(c, "#f3dc9a" if not night else "#8f8ad0", .25 + .1 * math.sin(t * 3))
    c.restore()
    if hands:
        for s_ in (-1, 1): arm(c, [(540 + s_ * 420, 1900), (540 + s_ * 400, 1500), (540 + s_ * 290, 1230)], "#2f7f8c", 130, "#a8703f", 70, .8); hand(c, 540 + s_ * 285, 1180, 1.0, rot=-s_ * .2, flip=-s_)
def wellside(c, x, y, k, night=False):
    c.save(); c.translate(x, y); c.scale(k, k); A = ("#a9a08a", "#8f8872", "#746d58") if not night else ("#544e80", "#443f6a", "#332f54")
    for s in (-1, 1): c.rectangle(s * 190 - 14, -560, 28, 560); fill(c, "#5a3a20" if not night else "#241a3a")
    c.rectangle(-230, -580, 460, 30); fill(c, "#6b4526" if not night else "#2c2046"); ell(c, 0, -565, 34, 34); fill(c, "#3a2412" if not night else "#18102c"); c.move_to(0, -540); c.line_to(0, -60); stroke(c, "#c9b184" if not night else "#6a6296", 8)
    c.rectangle(-240, -40, 480, 230); fill(c, A[2]); ell(c, 0, 190, 240, 50); fill(c, A[2])
    for j in range(3):
        for i in range(5): rr(c, -236 + i * 96 + (j % 2) * 30 - 10, -8 + j * 66, 84, 54, 12); fill(c, A[(i + j) % 2])
    ell(c, 0, -40, 250, 66); fill(c, A[0]); ell(c, 0, -40, 200, 46); fill(c, "#050607"); c.restore()
def field(c, t, night=False, hz=900, v=0.):
    if night: grad(c, -400, hz, [(0, "#120d2c"), (.7, "#33276a"), (1, "#5a4390")]); ell(c, 850, 260, 80, 80); fill(c, "#f0eedc"); glow(c, 850, 260, 420, "#c8b8ff", .5); [(ell(c, i * 173 % 1080, i * 97 % 640, 3, 3), fill(c, "#ffffff", .6)) for i in range(22)]
    else: grad(c, -400, hz, [(0, "#e58f3c"), (.6, "#f6c767"), (1, "#fbe7ae")]); ell(c, 820, 420, 120, 120); fill(c, "#fff6cf"); glow(c, 820, 420, 620, "#fff1b0", .8)
    for i in range(7): x = (i * 330 - t * 60 * v) % 2300 - 500; ell(c, x, hz - 30, 240, 120); fill(c, "#8a8a3a" if not night else "#1d1742")
    grad(c, hz, 2400, [(0, "#e0b032"), (.35, "#b98a26"), (1, "#5f4312")] if not night else [(0, "#2d2458"), (.4, "#1d1740"), (1, "#0b0820")])
    for j in range(9):
        yy = hz + 20 + j * j * 13
        for i in range(16): x = (i * 92 + j * 37 - t * v * (90 + 60 * j)) % 1480 - 200; c.move_to(x, yy + 46); c.line_to(x + 5, yy); ell(c, x + 5, yy - 4, 9 + j, 8 + j); fill(c, "#f7d23e" if not night else "#4a3f86", .9)


def person(c, x, y, k, who, t, run=True, lamp=False):
    """Small full figure running to the right; y = feet."""
    skin, dk, hair, cl, trim = CAST[who]; p = t * 13; c.save(); c.translate(x, y - (14 * abs(math.sin(p)) if run else 0) * k); c.scale(k, k); c.set_line_cap(R)
    for s in (0, math.pi): a = .75 * math.sin(p + s) if run else .1 * (1 if s else -1); c.move_to(0, -210); c.line_to(120 * math.sin(a), -110); c.line_to(120 * math.sin(a) - 70 * max(0, math.cos(p + s)) * run, -8 - 30 * max(0, math.cos(p + s)) * run); stroke(c, "#2b3d5c" if who != "maa" else dk, 44)
    if who == "maa": c.move_to(-70, -470); c.line_to(80, -470); c.curve_to(120, -300, 150, -150, 160, -70); c.line_to(-190 - 20 * math.sin(p), -60); c.curve_to(-130, -200, -90, -340, -70, -470); fill(c, cl); c.move_to(-60, -460); c.curve_to(-190, -420, -300, -380 + 30 * math.sin(p), -400, -330 + 40 * math.sin(p + 1)); c.line_to(-380, -250 + 40 * math.sin(p + 1)); c.curve_to(-260, -300, -130, -320, -70, -330); fill(c, blend(cl, "#000000", .2)); c.move_to(160, -70); c.line_to(-190 - 20 * math.sin(p), -60); stroke(c, trim, 12)
    else: rr(c, -74, -470, 150, 290, 44); fill(c, cl)
    ar = .5 * math.sin(p); c.move_to(40, -430); c.line_to(150, -370 - 60 * lamp + 40 * ar * (not lamp)); c.line_to(210, -430 + 30 * ar * (not lamp)); stroke(c, skin, 38); c.save(); c.translate(10, -590); c.scale(.62, .62); c.rotate(.06); face(c, who, eyes=1.15, look=12, mouth="open", brow=1.3); c.restore()
    if lamp: lantern(c, 216, -330, 1.)
    c.restore()
def lantern(c, x, y, k):
    c.save(); c.translate(x, y); c.scale(k, k); glow(c, 0, 0, 420, "#ffb84a", .7); c.new_sub_path(); c.arc(0, -56, 44, math.pi, 2 * math.pi); stroke(c, "#2a1a10", 9); rr(c, -36, -58, 72, 20, 6); fill(c, "#3a2416"); rr(c, -32, -40, 64, 80, 12); fill(c, "#ffe08a"); ell(c, 0, 4, 13, 24); fill(c, "#fffbe6"); rr(c, -40, 38, 80, 20, 6); fill(c, "#3a2416"); c.restore()


def s_hook(c, t):
    if t < ASK:
        o = prog(t, KOI - .05, .12); cam(c, lerp(1.0, 1.13, t / 2.4), 540, 640, dx=4 * math.sin(t * 2)); up(c, t, rings=KOI, who=[("chhotu", 168, 150, .50, dict(look=-10, lookv=14, eyes=1.1, brow=1)), ("boy", -96, lerp(190, 92, ease(t / .5)), .74, dict(lookv=14, eyes=1.05, mouth="open" if t > .12 and (o or int(t * 7) % 2) else "flat"))]); return
    z = prog(t, ASK, NO - ASK + .3); sh = 12 * math.exp(-(t - NO) * 4) * math.sin(t * 65) if t > NO else 0; c.save(); cam(c, 1, 540, 760, sh); down(c, t, z=z ** 1.6); c.restore()
    if t > NO: k = pop(t, NO, .3); dark(c, .35, "#180204"); waves(c, t, 540, 760, NO, 120, "#ff4a3c", 5, 760, 14); c.save(); c.translate(540, 800); c.scale(k * 1.0 + .001, k + .001); deva(c, "नहीं।", 8, 8, 330, "#000000", "center"); deva(c, "नहीं।", 0, 0, 330, "#ff3b30", "center"); c.restore()
def s_bhai(c, t):
    a = START["bhai"]; m = P("bhai", 1) - .1; n = P("bhai", 2) - .05
    if t < m:
        k = prog(t, a + .25, .22); cam(c, lerp(1.02, 1.10, prog(t, a, 3)), 560, 780); field(c, t); wellside(c, 170, 1060, .95); bust(c, "boy", 640, 800, 1.12, look=-15, eyes=1.2, t=t, mouth="open" if k < .5 else None, brow=1.); bust(c, "chhotu", 250, 1010, .82, look=14, lookv=-8, eyes=1.1, mouth="flat", brow=1.2)
        if k > 0:
            arm(c, [(330, 1260), (430, 1210), (lerp(380, 600, k), lerp(1200, 970, k))], "#d8d2bd", 84, "#b07a4a", 52, .5); c.save(); c.translate(lerp(390, 636, k), lerp(1190, 946, k)); c.rotate(1.35); c.scale(1.0, 1.0); c.set_line_cap(R)
            for i in range(4): c.move_to(-48 + i * 32, 0); c.line_to(-52 + i * 34, -104 - 12 * (i in (1, 2))); stroke(c, "#b07a4a" if i % 2 else "#a97344", 34)
            ell(c, 0, 14, 66, 58); fill(c, "#b07a4a"); c.restore()
        return
    z = 1.0 if t < n else 1.28; cam(c, z + .07 * prog(t, m if t < n else n, 3), 540, 760); field(c, t); wellside(c, 930, 1010, .8); dark(c, .18 if t < n else .34, "#3a1604"); bust(c, "chhotu", 480, 820, 1.28, look=8 if t < n else 0, eyes=1.12, mouth="talk" if talking("bhai", t) else "flat", t=t, brow=1.3)
def s_shout(c, t):
    a = START["shout"]; m = P("shout", 1) - .08
    if t < m: cam(c, lerp(1.0, 1.06, prog(t, a, 2)), 540, 760); field(c, t); wellside(c, 150, 1040, .9); bust(c, "boy", 590, 800 + 8 * math.sin(t * 16), 1.22, look=-10, mouth="smile", eyes=.8, t=t); return
    y = t > YELL; sh = 14 * math.exp(-(t - YELL) * 1.6) * math.sin(t * 70) if y else 0; k = lerp(.80, 1.12, prog(t, YELL - .1, .2)); cam(c, lerp(1.05, 1.16, prog(t, m, 2)), 540, 640, sh, sh * .6); up(c, t, rings=YELL, who=[("boy", 0, 130 - 60 * (k - .8), k, dict(lookv=12, eyes=1.1 if not y else .5, mouth="open", brow=-.6))])
    if y: c.save(); c.translate(540, 640); waves(c, t, 0, 0, YELL + .35, 200, "#ffffff", 5, 900, 18); c.restore()
def s_silence(c, t):
    a = START["silence"]; k = prog(t, a, 4.2); r = lerp(300, 150, k); up(c, t, r=r, y=lerp(640, 700, k), who=[("boy", 0, r * .30, r / 420, dict(lookv=14, eyes=1.1, mouth="flat", brow=1.3))]); dark(c, .10 + .25 * k)
    d = (t - a - 1.1) % 1.7
    if 0 < d < .9 and t > a + 1.1: ell(c, 540 + 60, 820 + d * d * 1500, 7, 15); fill(c, "#cfe3e0", .8)
def s_home(c, t):
    a = START["home"]; m = P("home", 1) - .08
    if t < m:
        cam(c, lerp(1.0, 1.08, prog(t, a, 3)), 480, 780); room(c, 1400, "#3a2413", "#7a4a22", "#5a3418", boards="#3a2212", trim="#23130a"); glow(c, 880, 1240, 900, "#ff9a3a", .55 + .06 * math.sin(t * 13))
        for i in range(3): rr(c, 640 + i * 130, 420, 100, 90, 16); fill(c, ("#b9b4a8", "#c98a4a", "#a3a8a8")[i])
        c.rectangle(600, 508, 480, 18); fill(c, "#2c180c"); maa_side2(c, t, 330, 760, 1.18, talk=1 if t < P("home", 0) + 1.5 else 0); bust(c, "boy", 850, 1010, .80, look=-14, eyes=1.1, brow=1., t=t); return
    o = prog(t, OPENM, .35); z = prog(t, kit.q("home", 1, .55), 1.9); cam(c, 1 + 3.4 * z ** 1.5, 540, 968, 0, lerp(-120, -140, z)); room(c, 1600, "#2c1a10", "#5a3418", "#3c2210", trim="#1d1008"); glow(c, 900, 900, 900, "#ff9a3a", .35); bust(c, "boy", 540, 760, 1.5, eyes=1.1 + .15 * o, mouth=None if o > .05 else "flat", t=t, brow=1.6 * o)
    if o > .05:  # his mouth is a well now
        c.save(); ell(c, 540, 968, 62 * (.5 + .5 * o), 78 * o); c.clip(); fill(c, "#050505"); c.rectangle(400, 800, 300, 340); fill(c, "#050505"); bricks(c, 540, 968, 80, 6, .78, ("#8a8466", "#6f6a50", "#33301f"), .72); ell(c, 540, 968, 17, 17); fill(c, "#000000"); c.restore(); ell(c, 540, 968, 62 * (.5 + .5 * o), 78 * o); stroke(c, "#4a1f16", 9)
def maa_side2(c, t, x, y, k, talk=0):
    maa_side(c, t, x, y, k, talk=talk)
def s_night(c, t):
    a = START["night"]; m = P("night", 1) - .08; n = P("night", 2) - .1
    if t < m:
        cam(c, lerp(1.0, 1.10, prog(t, a, 4)), 540, 720); room(c, 1500, "#100b26", "#241b4a", "#191338", trim="#0a0718"); x, y, w, h = 520, 250, 460, 620; c.rectangle(x - 28, y - 28, w + 56, h + 56); fill(c, "#0a0718"); c.save(); c.rectangle(x, y, w, h); c.clip(); c.translate(x - 80, y - 60); c.scale(.62, .62); field(c, t, True); wellside(c, 480, 980, .62, True); waves(c, t, 480, 950, a + .5, 60, "#ff6a5c", 5, 260, 10); waves(c, t, 480, 950, a + 1.7, 60, "#ff6a5c", 5, 260, 10); c.restore()
        c.rectangle(x + w / 2 - 6, y, 12, h); c.rectangle(x, y + h / 2 - 6, w, 12); fill(c, "#0a0718"); bust(c, "boy", 330, 900, 1.15, look=14, lookv=-5, eyes=1.2, mouth="flat", brow=1.2); dark(c, .10, "#0a0628"); return
    if t < n: cam(c, lerp(1.05, 1.28, prog(t, m, 2.0)), 540, 900); field(c, t, True); wellside(c, 540, 1060, 1.5, True); glow(c, 540, 1000, 330, "#ff4a3c", .25 + .1 * math.sin(t * 8), 1.2, .4); return
    z = prog(t, n, 5); cam(c, 1, 540, 760, 5 * math.sin(t * 3)); down(c, t, True, z=.12 + .5 * z); dark(c, .16, "#180224")
    for i in range(3): waves(c, t, 540, 760, n + .1 + i * .95, 100, "#ff6a5c", 3, 560, 12)
def s_run(c, t):
    a = START["run"]; m = P("run", 1) - .08; n = P("run", 2) - .08
    if t < n: bx = lerp(-300, 290, prog(t, m - .1, .7)); cam(c, 1.06, 540, 900, 0, 6 * math.sin(t * 26)); field(c, t, True, v=1.); person(c, lerp(-150, 640, prog(t, a - .1, .9)), 1330, 1.02, "maa", t, lamp=True); person(c, bx, 1350, .86, "boy", t + .2) if t > m - .1 else None; return
    k = prog(t, n, 1.8); cam(c, lerp(1.0, 1.12, k), 540, 760, 8 * math.sin(t * 21), 12 * abs(math.sin(t * 12))); field(c, t, True, v=1.4); glow(c, 900, 700, 700, "#ffb84a", .25); bust(c, "boy", 520, 800, 1.36, look=14, eyes=1.25, mouth="open", brow=1.7, t=t)
def s_lean(c, t):
    a = START["lean"]; m = P("lean", 1); k = prog(t, a, 1.6) * .45 + prog(t, m, 2.2) * .55; h = prog(t, m + .15, 2.2); cam(c, lerp(1.02, 1.12, k), 540, 640, 4 * math.sin(t * 3)); r = 345
    up(c, t, NIGHT, True, r=r, who=[("maa", lerp(60, 0, k), lerp(230, 70, k), lerp(.58, 1.02, k), dict(lookv=13, eyes=1.15, brow=1.3, mouth="flat" if t < m else "open"))]); lantern(c, 800, lerp(720, 660, k), .9)
    for s in (-1, 1):
        if h > 0: x, y = 540 + s * lerp(330, 170, h), lerp(2100, 1180, h); arm(c, [(540 + s * 330, 2300), (540 + s * 420, 1700), (x, y + 70)], "#2c3a44", 120, "#93a69a", 74, .35); hand(c, x, y + 10, 1.05, rot=s * .16 + .08 * math.sin(t * 5 + s), skin="#93a69a", line="#4c5d55", flip=-s)
def s_save(c, t):
    a = START["save"]; pulled = t > YANK + .55
    if not pulled:
        g = prog(t, GRAB, .18); y = prog(t, YANK, .4); sh = 9 * math.sin(t * 55) * (g > .9); cam(c, 1.08, 540, 800, sh - 90 * y, 30 * y); field(c, t, True); wellside(c, 930, 900, 1.5, True)
        c.move_to(1300, 420); c.curve_to(900, 520, 620, 800 + 60 * (1 - g), 330 - 60 * y, 990 + 90 * (1 - g)); c.line_to(400 - 60 * y, 1230 + 60 * (1 - g)); c.curve_to(760, 1030, 1000, 860, 1300, 800); c.close_path(); fill(c, "#a7324a", keep=True); stroke(c, "#5a1526", 6); c.move_to(1300, 800); c.curve_to(1000, 860, 760, 1030, 400 - 60 * y, 1230 + 60 * (1 - g)); stroke(c, "#e0a83a", 16)
        for d in (60, 120, 180): c.move_to(1300, 420 + d * 2); c.curve_to(920, 540 + d * 1.7, 660, 830 + d * 1.2, 360 - 60 * y, 1010 + d * 1.1); stroke(c, "#5a1526", 6, .6)
        hx = lerp(-200, 400, g) - 60 * y; arm(c, [(hx - 420, 1560), (hx - 260, 1330), (hx - 20, 1130)], "#2f7f8c", 150, "#a8703f", 92, .62); hand(c, hx, 1100, 1.35, rot=.9, mode="fist"); arm(c, [(hx - 330, 1700), (hx - 60, 1430), (hx + 120, 1080)], "#2f7f8c", 150, "#a8703f", 92, .62); hand(c, hx + 140, 1030, 1.35, rot=.9, mode="fist"); return
    b = YANK + .55; k = prog(t, b, .25); cam(c, lerp(1.15, 1.04, prog(t, b, 1.6)), 540, 800, 10 * math.exp(-(t - b) * 4) * math.sin(t * 50)); field(c, t, True); wellside(c, 920, 1000, .9, True); glow(c, 920, 960, 300, "#ff4a3c", .28, 1, .4); br = 6 * math.sin(t * 9); bust(c, "maa", 360, 830 + br, 1.12, look=15, eyes=1.2, mouth="open", brow=1.6, t=t); bust(c, "boy", 640, 1010 + br, .98, look=15, eyes=1.15, mouth="flat", brow=1.4, t=t)
def s_mute(c, t):
    a = START["mute"]; g = prog(t, GONE, .9); cam(c, lerp(1.0, 1.2, prog(t, a, 5)), 540, 800); grad(c, -300, 2300, [(0, "#54505e"), (.5, "#8b8794"), (1, "#3a3744")]); glow(c, 540, 600, 800, "#e8e2f2", .35); bust(c, "boy", 540, 760, 1.36, eyes=1., mouth=None, t=t, brow=.5)
    if g < 1: w = 24 * 1.36; c.move_to(540 - w, 760 + 130 * 1.36); c.line_to(540 + w, 760 + 130 * 1.36); stroke(c, "#4a1f16", 10, 1 - g)
def mouth_in_dark(c, t, k, o):
    """Only a mouth, down there in the water, telling this story."""
    for s in (-1, 1): e = prog(t, WHO + .25, .3); glow(c, 540 + s * 128, 590, 150, "#f3f0c0", .40 * e); ell(c, 540 + s * 128, 590, 46, 33 * e); fill(c, "#f4efd8"); ell(c, 540 + s * 128, 593, 7, 9 * e); fill(c, "#0c0705")
    c.set_line_cap(R)
    for i in range(17): x = 540 + (i - 8) * 52; c.move_to(x, 330 + 4 * (i - 8) ** 2); c.curve_to(x - 14, 560, x + 18, 760, x + 12 * math.sin(i * 2.1 + t), 900 + 70 * (i % 3) + 5 * (i - 8) ** 2); (stroke(c, "#10151a", 24, k) if abs(i - 8) > 3 else c.new_path())
    w, h = 158 - 18 * o, 9 + 122 * o; glow(c, 540, 880, 430, "#93a69a", .30 * k, 1.2, .8); ell(c, 540, 880, w + 22, h + 26); fill(c, "#414d47", k); ell(c, 540, 880, w, h); fill(c, "#090103", k)
    if h > 34:
        c.save(); ell(c, 540, 880, w, h); c.clip()
        for i in range(8): rr(c, 540 - 168 + i * 42, 880 - h - 20, 38, 62, 10); fill(c, "#8d8a74", k)
        ell(c, 540, 880 + h, 120, h * .6); fill(c, "#42161c", k); c.restore()
def s_end(c, t):
    a = START["end"]
    if t < DOWN: cam(c, lerp(1.16, 1.24, prog(t, a, 1)), 540, 800); grad(c, -300, 2300, [(0, "#54505e"), (.5, "#8b8794"), (1, "#3a3744")]); bust(c, "boy", 540, 760, 1.36, eyes=1.15, mouth=None, t=t, brow=.8); return
    if t < WHO: z = ((t - DOWN) / (WHO - DOWN)) ** 1.6; down(c, t, True, z=z * 1.5, water=False); dark(c, .55 * z); return
    c.rectangle(-300, -300, 1800, 2700); fill(c, "#030406"); bricks(c, 540, 760, 1250, 4, .84, ("#22243a", "#1b1c30", "#0c0c18"), .62); ell(c, 540, 760, 620, 620); fill(c, "#030406"); o = loud(t) if t < FIN + .05 else loud(t - ECHO + CUT) * .85 if t < ECHO + FIN - CUT else 0; cam(c, lerp(1.0, 1.10, prog(t, WHO, 4)), 540, 760); mouth_in_dark(c, t, prog(t, WHO, .2), o)
    for i in range(2): waves(c, t, 540, 820, WHO + .1 + i * 1.3, 320, "#8f9a94", 3, 420, 8)
CUT = kit.q("end", 0, .60)
def s_card(c, t): cam(c, 1.0, 540, 760, 0, 250); down(c, t, True, z=.02); dark(c, .30, "#05030f"); e = prog(t, END + .5, .2) * (0 if (t - END) % 1.9 > 1.75 else 1); [(ell(c, 540 + s * 34, 760, 17, 14 * e), fill(c, "#f4efd8"), ell(c, 540 + s * 34, 761, 4, 5 * e), fill(c, "#0c0705")) for s in (-1, 1)]


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def drip(f=1.): x = T(.5); return audio_fx.reverb(np.sin(2 * np.pi * (900 * f + 900 * x) * x) * np.exp(-x / .03), 1.6, .6, .5)
def crickets(d): x = T(d); return band(noise(x), 4200, 5200) * (np.sin(2 * np.pi * 17 * x) > .2) * (np.sin(2 * np.pi * .9 * x) > -.3) * np.minimum(1, np.minimum(x / .4, (d - x) / .4)) * .5
def birds(d):
    x = T(d); o = np.zeros_like(x)
    for p in np.arange(.2, d - .4, .83): w = T(.14); i = int(p * SR); o[i:i + len(w)] += np.sin(2 * np.pi * (3100 + 900 * np.sin(2 * np.pi * 14 * w)) * w) * np.sin(np.pi * w / .14) * .25
    return o
def yell(): x = T(1.0); f0 = 260 + 40 * np.sin(np.pi * x); ph = 2 * np.pi * np.cumsum(f0) / SR; s = sum(np.sin(k * ph) / k for k in range(1, 16)); s = band(s, 600, 1500) * 1.2 + band(s, 200, 600) * .5; return well_voice((s * np.sin(np.pi * np.clip(x, 0, 1)) ** .6 * .45).astype(np.float32))
if __name__ == "__main__":
    if sys.argv[1] == "--times": print({i: (round(START[i], 1), [(p[0], round(p[1], 1), round(p[2], 1)) for p in CUE[i]]) for i in IDS}, END); sys.exit()
    if sys.argv[1] == "--stills": kit.stills(sys.argv[2], sys.argv[3:]); sys.exit()
    if sys.argv[1] == "--cover": kit.cover(sys.argv[2], KOI + .45, [("कुएं ने", 1240, 250, "&H00FFFFFF&"), ("जवाब दिया!", 1490, 270, "&H002828E6&")]); sys.exit()
    kit.captions([("कुएं ने", 1080), ("जवाब दिया!", 1245)], {"आवाज़", "चिल्लाया।", "गूँज", "मेरी", "कुएं", "अंदर", "माँ", "रोकता", "झुकने", "खींच", "नहीं", "कौन", "सोचो…", "कभी"},
        [("कुएं की आवाज़", "Hook", 330, .15, ""), ("ये आवाज़", "Card", 490, .35, ""), ("किसकी है?", "Card", 590, .35, ""), ("कमेंट में बताओ", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=ASK)
    seg = lambda a, b: _raw[int(a * SR):int(b * SR)].copy()
    ev = [(0, boom(1.4, 46), .6), (KOI + .30, well_voice(seg(KOI, CUE["hook"][0][2])), .55), (0, birds(START["shout"] + 1), .35), (NO, boom(2.0, 38), 1.), (NO, sting(), .5), (START["bhai"] + .3, step(), .9), (YELL, yell(), .8), (YELL, boom(1.6, 44), .7),
          (START["silence"] + 1.6, drip(), .7), (START["silence"] + 3.2, drip(.9), .6), (OPENM, boom(2.0, 38), .7), (START["night"], crickets(START["lean"] - START["night"]), .10), (P("night", 2) - .1, boom(2., 38), .6), (START["lean"], drip(.8), .5), (P("lean", 1) + .2, boom(2.2, 36), .8), (GRAB, cloth(.5), 1.), (GRAB, step(), 1.), (YANK, cloth(.7), 1.2), (YANK + .5, step(), 1.3), (YANK + .5, boom(1.8, 40), .8),
          (GONE, boom(2., 38), .6), (DOWN, cloth(1.), .7), (WHO, boom(2.2, 34), 1.), (ECHO, well_voice(seg(CUT, FIN + .05)), .85), (ECHO + 1.75, drip(.8), .6), (END, boom(2.2, 36), .9), (END + 1.2, drip(), .5)]
    for i in range(int((START["lean"] - START["run"]) / .24)): ev.append((START["run"] + i * .24, step(), .35))
    kit.mix(ev, START["lean"], hushes=(NO, START["silence"] + 1.2, WHO), seed=77); sys.exit(kit.render(sys.argv[1]))
