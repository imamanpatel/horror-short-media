#!/usr/bin/env python3
"""Folklore explainer, "Mele Wali Raat" part 1: original POV village horror. Hindi narration (Manan), Hinglish subtitles.
usage: HS_SAVED=1 python3 tools/melap1_anim.py <out.mp4> | --times | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, soundfile as sf
import flat_kit as kit
from flat_kit import *
from cast import *
from scipy.signal import butter, sosfilt

CAST["bhoot"] = ("#b9c4c0", "#6f7d78", "#0b0d0d", "#eef0ea", "#c7cbc2")
kit.VOICE_FX, kit.VOICE_TAG = (lambda x, pitch, default: x), "plain1"   # Aman 2026-12-23: plain Manan, no effects on any line
DATA = json.load(open(os.path.join(kit.HERE, "series/melap1/episodes.json"), encoding="utf-8"))
IDS, START, CUE, END, TOTAL = kit.setup("melap1", DATA["hold"])
import direct
IDS, START, CUE, END, TOTAL = direct.apply(kit, DATA)
_gi = [j for j, p in enumerate(CUE["girl"]) if p[3]][0]
IDS, START, CUE, END, TOTAL, COLD = direct.cold_open(kit, "girl", _gi)   # Aman 2026-12-23: scariest moment first
WT = lambda sid, i, w, f=0.: direct.word_time(kit, sid, i, w, f)
EN = {s["id"]: s["hinglish"] for s in DATA["parts"][0]["scenes"]}
P = lambda s, i: CUE[s][min(i, len(CUE[s]) - 1)][1]
def S(s): return CUE[s][0][1]
def F(s): return CUE[s][-1][2]
def talking(sc, t): return any(p[3] and p[1] < t < p[2] for p in CUE[sc])


# ------------------------------------------------------------------ places
def night(c, t, a=1.):
    grad(c, -300, 1100, [(0, "#05060f"), (.6, "#0d1228"), (1, "#1b1f3c")]); glow(c, 820, 300, 260, "#cfe0ff", .35 * a); ell(c, 820, 300, 70, 70); fill(c, "#e8eef8", .9 * a)
    for i in range(14): ell(c, (i * 241) % 1080, 120 + (i * 97) % 640, 3, 3); fill(c, "#ffffff", .25 + .2 * math.sin(t * 2 + i))
def earth(c, y=1150):
    grad(c, y, 2300, [(0, "#17150f"), (1, "#050503")])
def peepal(c, x, y, k, t, eyes=0.):
    """A big old tree, y = ground. eyes = glowing eyes in the branches."""
    c.save(); c.translate(x, y); c.scale(k, k)
    poly(c, [(-90, 0), (90, 0), (60, -520), (-60, -520)]); fill(c, "#1e1611")
    for s, a in ((-1, .55), (1, .6), (-1, 1.1), (1, 1.2), (0, .1)):
        c.move_to(0, -480); c.curve_to(s * 120, -620, s * 240 * a, -700, s * 420 * a, -760 - 80 * a); stroke(c, "#1e1611", 46 - 12 * a)
    for i in range(16):
        bx = -460 + (i * 157) % 920; by = -980 + (i * 83) % 330; ell(c, bx, by, 190, 120); fill(c, "#0f1a12" if i % 2 else "#13211a", .96)
    for i in range(9):  # hanging aerial roots
        rx = -300 + i * 75; c.move_to(rx, -760); c.curve_to(rx + 10, -600, rx - 10 + 8 * math.sin(t + i), -420, rx + 6 * math.sin(t * .8 + i), -280 - (i % 3) * 60); stroke(c, "#241a13", 5, .8)
    if eyes:
        for ex, ey in ((-230, -820), (170, -900), (40, -700)):
            for d in (-22, 22): glow(c, ex + d, ey, 40, "#ffde6a", .7 * eyes); ell(c, ex + d, ey, 9, 6); fill(c, "#fff6c0", eyes)
    c.restore()
def lamp(c, x, y, k, t, a=1.):
    c.save(); c.translate(x, y); c.scale(k, k)
    c.rectangle(-9, -820, 18, 820); fill(c, "#161212"); c.move_to(0, -820); c.line_to(90, -840); stroke(c, "#161212", 14)
    fl = .9 + .1 * math.sin(t * 23) * math.sin(t * 3.1); glow(c, 90, -820, 560, "#ffd27a", .55 * a * fl); ell(c, 90, -818, 26, 16); fill(c, "#fff3c4", a)
    c.restore()
def title(c, s, y, size, col, a=1., k=1.): num(c, s, 540, y, size, col, a, k)
def legs(c, x, y, k, back_feet=False, t=0., walk=1.):
    """Two legs in white pyjama from the knee down, side view walking LEFT; y = ground. back_feet = toes point right (behind)."""
    c.save(); c.translate(x, y); c.scale(k, k)
    for j, ph in enumerate((0, math.pi)):
        sw = walk * 50 * math.sin(t * 4 + ph); lx = sw + (j * 30 - 15)
        c.move_to(lx - 48, -620); c.line_to(lx + 48, -620); c.line_to(lx + 40, -90); c.line_to(lx - 40, -90); c.close_path(); fill(c, "#e9ebe4" if j else "#d6d9d0")
        c.move_to(lx - 48, -620); c.line_to(lx + 48, -620); c.line_to(lx + 40, -90); c.line_to(lx - 40, -90); c.close_path(); stroke(c, "#8f9590", 5)
        sk, dk = CAST["bhoot"][0], CAST["bhoot"][1]; d = 1 if back_feet else -1   # walking left: normal toes point left (-1)
        c.move_to(lx - 34, -100); c.line_to(lx + 34, -100); c.line_to(lx + 30, -10)
        c.curve_to(lx + d * 60 + 30 * (d < 0), 0, lx + d * 150, -6, lx + d * 160, -30); c.curve_to(lx + d * 150, -64, lx + d * 70, -70, lx + d * 30 - 4, -60); c.line_to(lx - 34, -60); c.close_path()
        fill(c, sk, keep=True); stroke(c, dk, 5)
        for n in range(5): ell(c, lx + d * (150 - n * 18), -34 + n * 3, 11, 9); stroke(c, dk, 3)
    c.restore()
def arrow(c, x, y, d, col, a=1.):
    c.move_to(x - 90 * d, y); c.line_to(x + 60 * d, y); stroke(c, col, 16, a); poly(c, [(x + 100 * d, y), (x + 50 * d, y - 40), (x + 50 * d, y + 40)]); fill(c, col, a)
def ghost_fig(c, x, y, k, t, a=1., float_=True):
    """Bhoot full figure from the front, floating; y = where the feet would be."""
    fy = y - (24 + 14 * math.sin(t * 2.2)) * float_
    glow(c, x, fy - 600 * k, 520 * k, "#cfe6ff", .18 * a)
    c.save(); c.push_group(); bust(c, "bhoot", x, fy - 760 * k, k, eyes=.7, look=0, mouth="flat", t=t, ghost=True)
    poly(c, [(x - 230 * k, fy - 300 * k), (x + 230 * k, fy - 300 * k), (x + 260 * k, fy), (x - 260 * k, fy)]); fill(c, "#eef0ea")
    c.pop_group_to_source(); c.paint_with_alpha(.85 * a); c.restore()


def figure(c, who, x, y, k, t, a, col):
    """Small full-body silhouette with each one's tell: bhoot white + floating, pishach red eyes + claws, jinn smoke instead of legs, pret swollen belly + thin neck."""
    c.save(); c.translate(x, y + (-20 - 10 * math.sin(t * 2.4) if who in ("bhoot", "jinn") else 0)); c.scale(k, k)
    glow(c, 0, -260, 300, col, .25 * a)
    body = "#eef0ea" if who == "bhoot" else "#050505"
    if who == "pret":
        ell(c, 0, -230, 120, 140); fill(c, body, a); c.rectangle(-8, -420, 16, 70); fill(c, body, a); ell(c, 0, -470, 60, 70); fill(c, body, a)
        for s_ in (-1, 1): c.move_to(s_ * 110, -300); c.line_to(s_ * 170, -150); stroke(c, body, 12, a); c.move_to(s_ * 50, -110); c.line_to(s_ * 60, 0); stroke(c, body, 14, a)
        for d in (-22, 22): ell(c, d, -470, 8, 6); fill(c, "#ffde6a", a)
    else:
        top = -500 if who != "jinn" else -620
        ell(c, 0, top, 62, 76); fill(c, body, a)
        poly(c, [(-80, top + 70), (80, top + 70), (110, -40 if who != "jinn" else -200), (-110, -40 if who != "jinn" else -200)]); fill(c, body, a)
        if who == "jinn":
            for j in range(6): u = (t * .5 + j / 6) % 1; ell(c, 20 * math.sin(t * 2 + j), -200 + 200 * u, 90 * (1 - u) + 20, 50); fill(c, "#2a4f8f", a * .55 * (1 - u))
            for d in (-22, 22): glow(c, d, top - 5, 22, "#6fa8ff", a); ell(c, d, top - 5, 8, 6); fill(c, "#cfe4ff", a)
        elif who == "pishach":
            for s_ in (-1, 1): poly(c, [(s_ * 40, top - 60), (s_ * 62, top - 130), (s_ * 18, top - 70)]); fill(c, body, a)
            for s_ in (-1, 1):
                c.move_to(s_ * 85, top + 90); c.line_to(s_ * 150, -200); stroke(c, body, 18, a)
                for f in (-1, 0, 1): c.move_to(s_ * 150, -200); c.line_to(s_ * 150 + f * 18, -160); stroke(c, body, 6, a)
                c.move_to(s_ * 40, -40); c.line_to(s_ * 50, 0); stroke(c, body, 20, a)
            for d in (-22, 22): glow(c, d, top - 5, 26, "#ff2a1a", a); ell(c, d, top - 5, 9, 6); fill(c, "#ff6a5a", a)
        else:
            for d in (-22, 22): ell(c, d, top - 5, 9, 7); fill(c, "#1a1a1a", a)
            ell(c, 0, 10, 80, 12); fill(c, "#000000", .0)
    c.restore()


# ------------------------------------------------------------------ scenes
def diya(c, x, y, k, t, lit=1.):
    c.save(); c.translate(x, y); c.scale(k, k); ell(c, 0, 0, 60, 24); fill(c, "#8a4a22"); ell(c, 0, -6, 50, 16); fill(c, "#5a2e12")
    if lit: glow(c, 0, -60, 120, "#ffb040", .7 * lit); c.move_to(-10, -14); c.curve_to(-16, -50, 6 * math.sin(t * 9), -80, 0, -96); c.curve_to(14, -60, 12, -30, 10, -14); fill(c, "#ffd27a", lit)
    c.restore()
GIRL = ("#a8703f", "#64391c", "#140c08", "#c0302a", "#7a1a16")
CAST["girl"] = GIRL
def field(c, t, rows=True, scroll=0.):
    night(c, t); grad(c, 1000, 2300, [(0, "#14170e"), (1, "#050604")])
    if rows:
        for i in range(-10, 11):
            c.move_to(540 + i * 14, 1000); c.line_to(540 + i * 260, 2000); stroke(c, "#1f2616", 6, .8)
        for j in range(12):
            v = ((j / 12) + scroll) % 1; y = 1000 + 1000 * v * v
            c.move_to(-200, y); c.line_to(1300, y); stroke(c, "#232b18", 2 + 6 * v, .5)
COLS = ("#9dff8a", "#ff2a2a", "#c8ffb0", "#ff4a3a", "#6affc8")   # sickly green + blood red: a dead fair
def wheel(c, x, y, r, t, lit=1.):
    c.save(); c.translate(x, y)
    c.move_to(-r * .55, r * 1.15); c.line_to(0, 0); c.line_to(r * .55, r * 1.15); stroke(c, "#2a1d18", 14)
    a0 = t * .25
    c.arc(0, 0, r, 0, 2 * math.pi); stroke(c, "#3a2a20", 10)
    for i in range(12):
        a = a0 + i * math.pi / 6; bx, by = r * math.cos(a), r * math.sin(a); c.move_to(0, 0); c.line_to(bx, by); stroke(c, "#3a2a20", 5)
        rr(c, bx - 26, by, 52, 40, 6); fill(c, "#5a2a22")
        if lit: glow(c, bx, by, 40, COLS[i % 5], .7 * lit); ell(c, bx, by, 9, 9); fill(c, COLS[i % 5], lit)
    for i in range(36):
        if lit and (i + int(t * 6)) % 3: a = i * math.pi / 18; ell(c, r * .72 * math.cos(a), r * .72 * math.sin(a), 5, 5); fill(c, COLS[i % 5], .8 * lit)
    c.restore()
def stall(c, x, y, k, col, lit=1.):
    c.save(); c.translate(x, y); c.scale(k, k)
    c.rectangle(-150, -260, 300, 260); fill(c, "#2a1a12")
    for i in range(6): c.rectangle(-170 + i * 57, -330, 57, 70); fill(c, col if i % 2 else "#f2e6cc", .9)
    if lit: glow(c, 0, -200, 180, "#7aff8a", .45 * lit); ell(c, 0, -230, 18, 24); fill(c, "#c8ffb0", lit)
    for i in range(5): ell(c, -100 + i * 50, -40, 20, 14); fill(c, ("#ff9a3a", "#f4efe2", "#ffd27a", "#ff6a5a", "#a6ff7a")[i], .9)
    c.restore()
def bulbs(c, x0, y0, x1, y1, sag, t, lit=1.):
    for i in range(23):
        u = i / 22; x = lerp(x0, x1, u); y = lerp(y0, y1, u) + sag * 4 * u * (1 - u)
        if lit: glow(c, x, y, 26, COLS[i % 5], .5 * lit); ell(c, x, y, 7, 7); fill(c, COLS[i % 5], lit * (.6 + .4 * math.sin(t * 5 + i)))
def mela(c, t, lit=1., k=1., cx=540, cy=1000):
    c.save(); c.translate(cx, cy); c.scale(k, k); c.translate(-540, -1000)
    glow(c, 540, 900, 900, "#5aff7a", .14 * lit); wheel(c, 760, 640, 300, t, lit)
    bulbs(c, -40, 700, 520, 760, 120, t, lit); bulbs(c, 520, 760, 1120, 690, 120, t, lit)
    stall(c, 220, 1000, .8, "#c0302a", lit); stall(c, 900, 1000, .75, "#2a6ac0", lit)
    c.restore()
def crowd(c, t, n, y, k, a=1., hover=0.):
    for i in range(n):
        x = (i * 173 + 60) % 1200 - 60; kk = k * (.85 + .3 * ((i * 37) % 10) / 10)
        yy = y + 20 * math.sin(i) - hover * (14 + 6 * math.sin(t * 2 + i)); shade(c, x, yy, kk, "it", "#050403", .92 * a, lean=.05 * math.sin(t + i), t=t)
        if a > .3 and (int(t * 3 + i * 7) % 11):
            for d in (-42, 42): glow(c, x + d * kk, yy - 70 * kk, 26 * kk, "#ff2a1a", .9 * a); ell(c, x + d * kk, yy - 70 * kk, 9 * kk, 7 * kk); fill(c, "#ffb0a0", a)
def legs2(c, x, y, k, t, sari, hover):
    c.save(); c.translate(x, y - hover); c.scale(k, k)
    if sari: poly(c, [(-90, -620), (90, -620), (120, -60), (-120, -60)]); fill(c, sari)
    else:
        for d in (-40, 40): c.rectangle(d - 34, -620, 68, 560); fill(c, "#d9d2bf")
    for d in (-40, 40): ell(c, d + 20, -40, 46, 22); fill(c, "#8a5730")
    c.restore()


def fog(c, t, a=1., y0=900):
    for j in range(6):
        x = ((t * (20 + 8 * j) + j * 400) % 1800) - 400; ell(c, x, y0 + j * 160, 520, 70); fill(c, "#b8c8c0", .06 * a)


# ------------------------------------------------------------------ scenes
class Clip:
    """An AI-generated video shot (Kling) painted full-frame under the overlays. Frames are read in order, so rendering stays light."""
    def __init__(s, path): s.cap = cv2.VideoCapture(path); s.n = int(s.cap.get(cv2.CAP_PROP_FRAME_COUNT)); s.fps = s.cap.get(cv2.CAP_PROP_FPS); s.last = -9; s.img = None
    def get(s, i):
        i = max(0, min(s.n - 1, i))
        if i != s.last:
            if i != s.last + 1: s.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ok, f = s.cap.read()
            if ok: s.img = cv2.cvtColor(cv2.resize(f, (1080, 1920), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2BGRA)
            s.last = i
        return s.img
    def paint(s, c, tt, a=1.):
        im = s.get(int(tt * s.fps))
        if im is None: return
        sf_ = cairo.ImageSurface.create_for_data(memoryview(im).cast("B"), cairo.FORMAT_ARGB32, 1080, 1920, 1080 * 4)
        c.save(); c.identity_matrix(); c.set_source_surface(sf_, 0, 0); c.paint_with_alpha(a); c.restore()
import cv2, cairocffi as cairo
KDIR = os.path.join(kit.HERE, "series/melap1/kling")
K_GIRL, K_FEET = Clip(os.path.join(KDIR, "girl.mp4")), Clip(os.path.join(KDIR, "feet.mp4"))
def creep(c, x, y, k, t, a=1.):
    """Over a ghost bust's face: hollow black eyes with red pinpoints, a too-wide thin smile, wet hair strands over the face."""
    c.save(); c.translate(x, y); c.scale(k, k)
    for s_ in (-1, 1):
        ell(c, s_ * 60, 16, 46, 40); fill(c, "#050404", a); glow(c, s_ * 60, 18, 26, "#ff2a1a", .9 * a); ell(c, s_ * 60, 18, 6, 6); fill(c, "#ffb0a0", a)
        c.move_to(s_ * 60, 52); c.curve_to(s_ * 62, 90, s_ * 58, 110, s_ * 64, 140); stroke(c, "#1a0606", 5, .7 * a)   # dark streaks under the eyes
    w = 1 + .05 * math.sin(t * 3)
    c.move_to(-96 * w, 112); c.curve_to(-40, 150, 40, 150, 96 * w, 112); stroke(c, "#140404", 7, a)
    for i in range(9): xx = -64 + i * 16; c.move_to(xx, 124 + 10 * math.sin(i)); c.line_to(xx, 138 + 6 * math.sin(i)); stroke(c, "#e8e2d0", 3, .8 * a)
    for j in range(14):
        hx = -150 + j * 23; c.move_to(hx, -150); c.curve_to(hx - 10, -40, hx + 12 * math.sin(t * 1.2 + j), 80, hx + 8 * math.sin(j * 1.7), 170 + 40 * (j % 3)); stroke(c, "#0a0706", 9, .85 * a)
    c.restore()
def s_cold(c, t):
    """Flash-forward (Kling clip): the ghost girl smiles too wide and pushes the red bangle at you."""
    K_GIRL.paint(c, t + max(0., 5.0 - COLD))
    if t > COLD - .2: dark(c, prog(t, COLD - .2, .2))
def s_hook(c, t):
    h = START["hook"]; tt = t - h
    cam(c, lerp(1.15, 1.0, prog(tt, 0, 3)), 540, 1000); field(c, t)
    lit = prog(tt, .35, .25) if tt < 1.2 else 1.
    if .35 < tt < .6 and int(tt * 30) % 2: lit = 0
    mela(c, t, lit, .9, 540, 1120); crowd(c, t, 9, 1560, .5, lit, 0.)
    if lit: glow(c, 540, 1300, 500, "#5aff7a", .08)
    fog(c, t, lit, 1000); dark(c, .2)
def s_rule(c, t):
    a = S("rule"); cam(c, lerp(1.0, 1.08, prog(t, a, F("rule") - a)), 540, 1000); room(c, 1500)
    rr(c, 620, 520, 340, 420, 10); fill(c, "#05060f"); c.save(); c.rectangle(620, 520, 340, 420); c.clip(); c.translate(790, 760); c.scale(.3, .3); c.translate(-540, -1000); field(c, t, False); mela(c, t, 1.); c.restore()
    rr(c, 620, 520, 340, 420, 10); stroke(c, "#2a1d18", 22); c.move_to(790, 520); c.line_to(790, 940); c.move_to(620, 730); c.line_to(960, 730); stroke(c, "#2a1d18", 12)
    glow(c, 300, 1250, 260, "#ffb040", .45); ell(c, 300, 1250, 30, 40); fill(c, "#ffd27a")
    nani_side(c, t, 330, 980, .9, talk=1 if any(p[1] < t < p[2] for p in CUE["rule"]) else 0)
    dark(c, .15)
def s_go(c, t):
    a = S("go"); u = prog(t, a, F("go") - a); bob = 18 * math.sin(t * 7)
    cam(c, lerp(1.0, 1.25, u), 540, 1000 + bob); field(c, t, True, scroll=t * .6)
    mela(c, t, 1., lerp(.45, .75, u), 540, 1010); crowd(c, t, 6, 1080, .22, .9)
    for side in (-1, 1): hand(c, 540 + side * 330 + 20 * math.sin(t * 7 + side), 1780 + 30 * math.sin(t * 7 + side * 1.5), 1.5, rot=side * .25, flip=side)
KF0 = None
def s_mela(c, t):
    if t >= KF0: return K_FEET.paint(c, t - KF0)
    a = S("mela"); u = prog(t, a, F("mela") - a); cam(c, lerp(1.1, 1.0, u), 540 + 60 * math.sin(t * .4), 1000)
    field(c, t, False); mela(c, t, 1., 1.15, 540, 1000)
    for i in range(10): diya(c, 80 + i * 105, 1420 + 20 * (i % 2), .6, t)
    crowd(c, t, 14, 1640, .62, 1., 0.); fog(c, t, 1., 1100); dark(c, .22)
def s_feet(c, t):
    K_FEET.paint(c, t - KF0)
    if t > WT("feet", 0, "नीचे") + .8: num(c, "ZAMEEN SE UPAR", 540, 560, 90, "#ff3a3a", prog(t, WT("feet", 0, "नीचे") + .8, .3), 1.)
def s_girl(c, t):
    a = S("girl"); gh = [p for p in CUE["girl"] if p[3]]; sp = gh[0][1] if gh else F("girl")
    u = prog(t, a, F("girl") - a); cam(c, lerp(1.0, 1.15, u), 540, 1000)
    field(c, t, False); mela(c, t, 1. - .7 * prog(t, sp, .4), .8, 540, 1000); dark(c, .3 + .3 * prog(t, sp, .4))
    ghost = t > sp - .1
    bust(c, "girl", 360, 760, .95, eyes=.7 if ghost else 1., look=.6, mouth="talk" if talking("girl", t) and not ghost else "flat", t=t, ghost=ghost)
    if ghost: creep(c, 360, 760, .95, t, prog(t, sp - .1, .25))
    if ghost: glow(c, 360, 700, 300, "#9ec8ff", .15)
    wx, wy = 600, 1500   # your wrist: your arm comes in from the bottom right
    arm(c, [(1200, 2150), (900, 1750), (wx + 60, wy + 30)], "#2a4a6a", w=170, sw=110, f=.62)
    hand(c, wx - 40, wy - 40, 1.25, rot=-1.0, skin="#8a5730", line="#5a3418")
    hand(c, 400, 1520, .75, rot=1.2, skin=GIRL[0])   # her small hand holding your wrist
    bang = prog(t, WT("girl", 0, "चूड़ी"), .9)
    bx, by = lerp(380, wx + 70, bang), lerp(1300, wy + 30, bang)
    glow(c, bx, by, 120, "#ff2a1a", .5 * max(bang, .3)); c.save(); c.translate(bx, by); c.rotate(-.7); c.scale(.45, 1); c.arc(0, 0, 95, 0, 2 * math.pi); c.restore(); stroke(c, "#e01f1f", 20)
    if bang >= 1: num(c, "LAAL CHOODI", 540, 380, 80, "#ff4a3a", prog(t, WT("girl", 0, "चूड़ी") + .9, .3), 1.)
def s_choice(c, t):
    cam(c, 1., 540, 960); grad(c, -300, 2300, [(0, "#0c0606"), (1, "#020101")])
    c.rectangle(538, 360, 4, 1100); fill(c, "#ffffff", .2)
    k1 = pop(t, P("choice", 1), .3); k2 = pop(t, P("choice", 2), .3)
    if k1:
        num(c, "1", 270, 560, 260, "#ffd24d", 1., k1)
        c.save(); c.translate(270, 920); c.scale(k1, k1); c.arc(0, 0, 120, .4, 2.6); stroke(c, "#d61f1f", 22); c.arc(14, 10, 120, 3.0, 5.9); stroke(c, "#d61f1f", 22); c.restore()
        num(c, "CHOODI", 270, 1170, 74, "#ffffff", 1., k1); num(c, "TODO", 270, 1250, 74, "#ff6a5a", 1., k1)
    if k2:
        num(c, "2", 810, 560, 260, "#ffd24d", 1., k2)
        for j in range(4): footprint(c, 760 + (j % 2) * 70, 1050 - j * 110, .9, left=j % 2, a=k2, col="#cfe6ff")
        num(c, "BHAAG", 810, 1170, 74, "#ffffff", 1., k2); num(c, "JAO", 810, 1250, 74, "#7ad1ff", 1., k2)
def s_card(c, t): cam(c, 1., 540, 900); field(c, t, False); mela(c, t, .6 + .4 * (math.sin(t * 9) > -.6), .9, 540, 1000); dark(c, .6)


KF0 = WT("feet", 0, "नीचे") - 2.4
kit.SCENES = [(0., s_cold)] + [(START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]


# ------------------------------------------------------------------ English subtitles
HOT = {"mela", "Nani", "mat", "dhol", "saikdon", "pair", "nahi", "laal", "choodi", "1…", "2…", "Comment", "hamesha"}
SPLIT = DATA["split"]
def captions_en():
    L = kit.ass_head()
    L = [x for x in L if not x.startswith("Style: Cap")] + []
    i = L.index("[Events]") - 1
    L.insert(i, "Style: En,Hind,84,&H00FFFFFF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1")
    L.insert(i, "Style: EnG,Hind,84,&H00F0C890,&H000000FF,&H00000000,&H96000000,1,1,0,0,100,100,0,0,1,7,3,5,60,60,0,1")
    def ev(a, b, st, tx, lay=1): L.append(f"Dialogue: {lay},{kit._at(a)},{kit._at(b)},{st},,0,0,0,,{tx}")
    ev(0, END, "Head", "ANDHERA FILES  •  MELE WALI RAAT  •  PART 1", 0)
    ev(0, COLD + .2, "Hook", r"{\pos(540,300)\fs96}IS MELE MEIN\NKOI ZINDA NAHI THA", 3)
    ev(.15, COLD, "EnG", r'{\pos(540,1640)}"Ab aap bhi… hamesha yahin rahoge."')
    ev(START["hook"], START["hook"] + 2.2, "Hook", r"{\pos(540,330)\fs110\fad(0,200)}RAAT 12 BAJE…", 3)
    YEL = r"{\c&H0030C8FF&}"
    for sid in IDS:
        a, b = S(sid), F(sid); chunks = EN[sid]
        gh = [p for p in CUE[sid] if p[3]]
        if gh: b = gh[0][1]; chunks = [x for x in chunks if not x.startswith('"')]
        ph = [p for p in CUE[sid] if not p[3]]; k = 0   # each subtitle chunk belongs to one spoken phrase (SPLIT)
        for (_, x0, x1, _), n in zip(ph, SPLIT[sid]):
            part = chunks[k:k + n]; k += n; w = [max(len(x), 8) for x in part]; u = x0
            for ci, (ch, wt) in enumerate(zip(part, w)):
                d = (x1 - x0) * wt / sum(w)
                body = " ".join(YEL + x + r"{\c&H00FFFFFF&}" if x.strip("…,.") in HOT or x in HOT else x for x in ch.split())
                ev(u, u + d + (.3 if ci == len(part) - 1 else 0), "En", r"{\pos(540,1640)\fscx110\fscy110\t(0,90,\fscx100\fscy100)}" + body); u += d
        for x in EN[sid]:
            if gh and x.startswith('"'): ev(gh[0][1], gh[0][2] + .3, "EnG", r"{\pos(540,1640)}" + x)
    for tx, st, y, dl, col in (("1  ya  2 ?", "Card", 520, .2, r"\c&H0030C8FF&"), ("Comment karo… Part 2 aap chunoge", "Card", 640, .45, r"\fs60"),
                               ("Follow karo,", "Card", 1500, .9, r"\fs64"), ("Part 2 miss mat karna", "Card", 1590, .9, r"\fs64")):
        ev(END + dl, TOTAL, st, r"{\pos(540,%d)\fad(200,0)%s}%s" % (y, col, tx))
    open(f"{kit.CACHE}/subs.ass", "w", encoding="utf-8").write("\n".join(L) + "\n")


def wind(d): x = T(d); return band(noise(x), 300, 1400) * (.4 + .3 * np.sin(2 * np.pi * .23 * x) + .2 * np.sin(2 * np.pi * .61 * x)) * .5
def leaves(d): x = T(d); return band(noise(x), 2500, 8000) * (.3 + .3 * np.sin(2 * np.pi * .4 * x) ** 2) * .5
def heart(): x = T(.5); b = lambda d: np.sin(2 * np.pi * 52 * (x - d)) * np.exp(-np.clip(x - d, 0, None) / .07) * (x >= d); return 1.6 * b(0) + 1.0 * b(.16)
def rwhoosh(d=1.1): x = T(d); return band(noise(x), 400, 6000) * (x / d) ** 3 * 1.2
def rise(d=2.6): x = T(d); f = 180 + 420 * (x / d) ** 2; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .35 + band(noise(x), 2000, 7000) * .25) * (x / d) ** 1.5
def clink(): x = T(1.2); return sum(np.sin(2 * np.pi * f * x) * np.exp(-x / dd) for f, dd in ((2210, .35), (3390, .22), (5120, .12), (1480, .5))) * .4
def drip(): x = T(.35); return np.sin(2 * np.pi * np.cumsum(1700 * np.exp(-x / .03) + 650) / SR) * np.exp(-x / .06) * .8
def insects(d): x = T(d); return np.sin(2 * np.pi * 4600 * x) * (np.sin(2 * np.pi * 28 * x) > .3) * (np.sin(2 * np.pi * .9 * x) > -.2) * .07 + np.sin(2 * np.pi * 3900 * x) * (np.sin(2 * np.pi * 23 * x + 1) > .5) * (np.sin(2 * np.pi * .6 * x + 2) > 0) * .05
def creak(d=1.4): x = T(d); f = 70 + 25 * np.sin(2 * np.pi * .7 * x) + 6 * noise(x).cumsum() / np.sqrt(len(x)); s = ((np.cumsum(f) / SR) % 1 - .5) * 2; return band(s, 250, 1800) * np.sin(np.pi * x / d) ** 2 * .6
def rumble(d): x = T(d); return (band(noise(x), 30, 160) * (.6 + .4 * np.sin(2 * np.pi * 1.3 * x) * np.sin(2 * np.pi * .37 * x)) + np.sin(2 * np.pi * 62 * x + 3 * np.sin(2 * np.pi * 4 * x)) * .25) * np.sin(np.pi * x / d)
def drone(d): x = T(d); return (np.sin(2 * np.pi * 41 * x) + np.sin(2 * np.pi * 46.5 * x) + .4 * band(noise(x), 60, 300)) * np.sin(np.pi * x / d) ** .5 * .45
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, {i: len(CUE[i]) for i in IDS}, END, TOTAL); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], 3.6 - max(0., 5.0 - COLD), [("KOI ZINDA", 360, 150, "&H00FFFFFF&"), ("NAHI THA", 520, 150, "&H002828E6&"), ("MELE WALI RAAT • PART 1", 1600, 80, "&H0030C8FF&")]); sys.exit()   # Kling face at its widest smile; text inside the 3:4 grid crop
    captions_en()
    gh = [p for p in CUE["girl"] if p[3]][0]
    def dhol(d, bpm=150):
        x = T(d); out = np.zeros_like(x); beat = 60 / bpm
        for j in range(int(d / beat)):
            s0 = j * beat; e = np.exp(-np.clip(x - s0, 0, None) / (.12 if j % 2 else .07)) * (x >= s0)
            out += np.sin(2 * np.pi * (48 if j % 2 else 92) * (x - s0)) * e * (1. if j % 4 == 0 else .55)
        return np.tanh(out * 2.2) * .45
    ev = [(0, wind(TOTAL), .25), (0, drone(COLD + .6), .9), (0, boom(2.2, 32), 1.0), (START["hook"] + .35, boom(1.8, 40), .8), (START["hook"] + .35, dhol(max(.5, S("rule") - START["hook"] - .3), 96), .5),
          (S("rule"), dhol(F("rule") - S("rule") + .5, 96), .12), (S("go"), dhol(F("mela") - S("go") + .5, 104), .55), (S("mela"), leaves(3), .3),
          (WT("feet", 0, "नीचे"), boom(2.4, 34), .9), (WT("feet", 0, "नीचे") + .6, sting(), .8),
          (WT("girl", 0, "चूड़ी"), sting(), .4), (gh[1] - .4, drone(gh[2] - gh[1] + 2.5), .8),
          (S("choice"), heart(), .8), (S("choice") + .6, heart(), .8), (P("choice", 1), boom(1.4, 46), .5), (P("choice", 2), boom(1.4, 46), .5), (END, boom(2., 38), .6)]
    kit.mix(ev, S("feet"), hushes=(WT("feet", 0, "नीचे"), gh[1]), seed=61); sys.exit(kit.render(a[0]))
