#!/usr/bin/env python3
"""Animated flat-drawn reel "ख़ाली बिस्तर" (original story: hospital night shift, the monitor of an empty bed).
usage: HS_SAVED=1 python3 tools/khaalibistar_anim.py <out.mp4> | --times | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import *
CAST["boy"] = ("#a8703f", "#64391c", "#17100d", "#eef3f3", "#9db5bb")  # the young doctor: white coat
CAST["sis"] = ("#a46c44", "#62391d", "#120b08", "#6fa6bd", "#eef3f3")  # the senior sister: blue uniform
IDS, START, CUE, END, TOTAL = kit.setup("khaalibistar", json.load(open(os.path.join(kit.HERE, "series/khaalibistar/episodes.json"), encoding="utf-8"))["hold"])
P = lambda s, i: CUE[s][i][1]
Q = kit.q
def E(s, i): return CUE[s][i][2]
NOTE = START["note"] + .5; WRITE = P("note", 1); CLOCK = START["reach"]; REACH = P("reach", 1); TOUCH = Q("stop", 0, .30); RELEASE = P("pulse", 0) + .35
WRIST = P("pulse", 1); NAME = Q("file", 1, .55); ROAD = Q("date", 0, .32); WHITE = E("date", 0) - .25; DAWN = START["end"]; SMOOTH = P("end", 1); REVEAL = P("end", 2) - .15; DIE = E("end", 2) + .35
BEAT, B0 = .82, .05


def talking(sc, t): return any(p[3] and p[1] < t < p[2] for p in CUE[sc])
def amp(t): return 0. if TOUCH < t < RELEASE else 1.
def ecg(ph):
    return (.12 * math.exp(-((ph - .12) / .03) ** 2) - .15 * math.exp(-((ph - .26) / .012) ** 2) + math.exp(-((ph - .30) / .013) ** 2)
            - .32 * math.exp(-((ph - .34) / .014) ** 2) + .22 * math.exp(-((ph - .56) / .05) ** 2))
def trace(tt): return ecg(((tt - B0) / BEAT) % 1) * amp(tt)
def kick(t):  # 1 just after an R spike, fading
    ph = ((t - B0) / BEAT) % 1; return amp(t) * math.exp(-max(ph - .30, 0) / .08) * (ph > .29)
BEATS = [B0 + .30 * BEAT + k * BEAT for k in range(int(TOTAL / BEAT) + 2)]
BEATS = [b for b in BEATS if amp(b) and b < TOTAL]


def lamp_k(t): return 1. - .55 * (math.sin(t * 23) > .96) - .35 * (abs(math.sin(t * 1.3)) > .995)
def ward(c, t, floor=1320, lit=1., tint="#1b3a44"):
    lit *= lamp_k(t); grad(c, -300, floor, [(0, tint), (.55, "#2c5964"), (1, "#22474f")]); c.rectangle(-300, floor - 400, 1800, 400); fill(c, "#d6ecec", .09)
    for i in range(-3, 16): c.move_to(i * 90, floor - 400); c.line_to(i * 90, floor)
    for y in range(floor - 400, floor, 90): c.move_to(-300, y); c.line_to(1400, y)
    stroke(c, "#0d2429", 3, .45); c.rectangle(-300, floor - 410, 1800, 14); fill(c, "#7fa8ad")
    grad(c, floor, H + 400, [(0, "#2a3f44"), (1, "#081012")])
    for i in range(-6, 14): c.move_to(540 + i * 60, floor); c.line_to(540 + i * 260, H + 300)
    for y in (floor + 80, floor + 220, floor + 440): c.move_to(-300, y); c.line_to(1400, y)
    stroke(c, "#000000", 4, .28); rr(c, 300, 60, 480, 34, 16); fill(c, "#eaffff", .3 + .7 * lit); glow(c, 540, 80, 760, "#bff6ff", .42 * lit, 1.5, .55)
    c.rectangle(-300, floor - 30, 1800, 30); fill(c, "#0e1c20")
def curtain(c, t, x0, x1, y0=140, y1=1300, col="#7fb9b2", a=1.):
    c.rectangle(min(x0, x1) - 40, y0 - 22, abs(x1 - x0) + 80, 14); fill(c, "#9db3b5", a); n = max(int(abs(x1 - x0) / 60), 2)
    for i in range(n):
        x = x0 + (x1 - x0) * i / n; w = (x1 - x0) / n; s = 10 * math.sin(t * 1.3 + i)
        c.move_to(x, y0); c.curve_to(x + w * .3 + s, y0 + 400, x + w * .2 - s, y1 - 400, x + s * .6, y1); c.line_to(x + w + s * .6, y1); c.curve_to(x + w * .8 - s, y1 - 400, x + w * .7 + s, y0 + 400, x + w, y0); c.close_path()
        fill(c, blend(col, "#000000", .18 * (i % 2)), a)
def bed(c, x, y, k=1., lump=False, dent=1.):
    """Side view; y = top of the mattress; head on the left."""
    c.save(); c.translate(x, y); c.scale(k, k)
    for s in (-1, 1): c.rectangle(s * 330 - 12, 60, 24, 300); fill(c, "#7f959b"); ell(c, s * 330, 372, 26, 26); fill(c, "#1c2427")
    c.rectangle(-380, 120, 760, 18); fill(c, "#8fa5aa"); rr(c, -440, -250, 44, 610, 16); fill(c, "#9fb4b8"); rr(c, 396, -110, 40, 470, 16); fill(c, "#9fb4b8")
    rr(c, -400, -10, 800, 96, 26); fill(c, "#e8f1f1"); c.rectangle(-400, 40, 800, 46); fill(c, "#cfe0e2")
    ell(c, -290, -28 + 8 * (1 - dent), 112, 46); fill(c, "#f6fbfb"); ell(c, -290, -24, 60, 14 * dent); fill(c, "#d5e3e5")
    if lump:
        ell(c, -280, -70, 52, 50); fill(c, "#1a120d"); c.move_to(-220, 0); c.curve_to(-160, -110, 60, -90, 200, -60); c.curve_to(300, -40, 360, -60, 390, 0); c.close_path(); fill(c, "#d9e7e8")
    c.move_to(-200, 4); c.line_to(380, 4); stroke(c, "#b9cfd2", 6)
    c.restore()
def note(c, x, y, k, lines=(), rot=0., a=1., size=62):
    if k < .02: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); poly(c, [(-150, -134), (158, -134), (166, 172), (-142, 160)]); fill(c, "#000000", .3 * a)
    poly(c, [(-156, -150), (156, -150), (156, 104), (108, 152), (-156, 152)]); fill(c, "#ffd83a", a); poly(c, [(156, 104), (108, 152), (112, 104)]); fill(c, "#d1a514", a); c.rectangle(-156, -150, 312, 34); fill(c, "#f0bf1f", a)
    for i, s in enumerate(lines): deva(c, s, 0, -30 + i * size * 1.15, size, "#2b2413", "center")
    c.restore()
def monitor(c, x, y, k, t, note_k=0., glow_a=1., pole=True):
    c.save(); c.translate(x, y); c.scale(k, k)
    if pole: c.rectangle(-10, 170, 20, 900); fill(c, "#7f959b")
    glow(c, 0, -20, 520, "#3cff8a", .16 * glow_a * (1 + .8 * kick(t)))
    rr(c, -240, -180, 480, 350, 26); fill(c, "#d9e2e3"); rr(c, -240, -180, 480, 350, 26); stroke(c, "#8ea2a6", 6); rr(c, -210, -150, 420, 260, 12); fill(c, "#041410")
    c.save(); rr(c, -210, -150, 420, 260, 12); c.clip()
    for i in range(1, 6): c.move_to(-210, -150 + i * 44); c.line_to(210, -150 + i * 44)
    stroke(c, "#0f3a26", 2); n = 120; c.move_to(-200, 20)
    for i in range(n + 1): u = i / n; tt = t - (1 - u) * 2.6; c.line_to(-200 + 330 * u, 20 - 120 * trace(tt))
    c.set_line_join(cairo.LINE_JOIN_ROUND); stroke(c, "#3cff8a", 13, .25); c.move_to(-200, 20)
    for i in range(n + 1): u = i / n; tt = t - (1 - u) * 2.6; c.line_to(-200 + 330 * u, 20 - 120 * trace(tt))
    stroke(c, "#7dffb0", 5); ell(c, 130, 20 - 120 * trace(t), 9, 9); fill(c, "#eafff0")
    if amp(t): num(c, "72", 170, -110, 54, "#3cff8a")
    else: num(c, "0", 170, -110, 54, "#ff3a2a")
    c.restore()
    hk = kick(t); ell(c, 150, 140, 14, 14); fill(c, "#ff3a2a" if hk > .3 else "#5a1a14"); ell(c, -170, 140, 22, 22); fill(c, "#c8362b"); ell(c, -170, 140, 10, 10); fill(c, "#ffd0c8", .7)
    if note_k > .02: note(c, 250, -190, .42 * note_k, ["बंद मत", "करना"], .18, size=64)
    c.restore()
def docb(c, x, y, k, badge=True, **kw):
    c.save(); c.translate(x, y); c.scale(k, k); body(c, "boy")
    c.move_to(-56, 238); c.line_to(56, 238); c.line_to(0, 430); c.close_path(); fill(c, "#4f7a9a")
    for s in (-1, 1): c.move_to(s * 30, 240); c.line_to(s * 160, 300); c.line_to(s * 50, 760); c.close_path(); fill(c, "#d4dfe0")
    c.move_to(-96, 250); c.curve_to(-120, 430, -40, 540, 0, 560); c.curve_to(40, 540, 120, 430, 96, 250); c.set_line_cap(R); stroke(c, "#1d2428", 12); ell(c, 0, 580, 28, 28); fill(c, "#b9c2c6")
    if badge: rr(c, 110, 430, 170, 74, 10); fill(c, "#ffffff"); rr(c, 110, 430, 170, 22, 8); fill(c, "#2f6f8a"); deva(c, "डॉ आदित्य", 195, 492, 30, "#1b2a33", "center")
    face(c, "boy", **kw); c.restore()
def sister(c, x, y, k, **kw):
    c.save(); c.translate(x, y); c.scale(k, k); ell(c, 0, -40, 172, 186); fill(c, "#120b08"); ell(c, 0, -205, 78, 52); fill(c, "#120b08"); body(c, "sis"); face(c, "sis", **kw)
    poly(c, [(-112, -150), (112, -150), (90, -238), (-90, -238)]); fill(c, "#f4f8f8"); c.rectangle(-104, -176, 208, 14); fill(c, "#2f6f8a"); c.restore()
def ghostly(c, a, fn):
    c.push_group(); fn(); c.pop_group_to_source(); c.paint_with_alpha(a)
def lying(c, t, x, y, k, eyes=0.):
    """Top view of the doctor asleep on the pillow, oxygen mask, sheet up to the chest."""
    c.save(); c.translate(x, y); c.scale(k, k); ell(c, 0, -40, 330, 210); fill(c, "#f4f9f9"); ell(c, 0, -30, 270, 160); fill(c, "#dfeaeb")
    c.move_to(-420, 1400); c.curve_to(-410, 380, -170, 250, -60, 232); c.line_to(60, 232); c.curve_to(170, 250, 410, 380, 420, 1400); fill(c, "#9fc0c9")
    face(c, "boy", eyes=eyes, mouth="flat"); ell(c, 0, 100, 74, 62); fill(c, "#dff4f6", .55); ell(c, 0, 100, 74, 62); stroke(c, "#8fc8d1", 5); c.move_to(60, 120); c.curve_to(200, 200, 260, 300, 300, 520); stroke(c, "#b9dde3", 14, .8)
    c.rectangle(-460, 440, 920, 1000); fill(c, "#e8f1f1"); c.move_to(-460, 440); c.line_to(460, 440); stroke(c, "#c3d6d8", 16)
    for i in range(4): c.move_to(-300 + i * 180, 520); c.curve_to(-280 + i * 180, 700, -320 + i * 180, 900, -300 + i * 180, 1200); stroke(c, "#c9dadc", 6)
    c.restore()


def s_hook(c, t):
    if t < 1.5:
        cam(c, lerp(1.12, 1.25, prog(t, 0, 1.5)), 540, 900); ward(c, t); monitor(c, 540, 930, 1.6, t, pole=False); return
    if t < 3.0:
        cam(c, lerp(1.0, 1.10, prog(t, 1.5, 1.5)), 540, 1000); ward(c, t); curtain(c, t, -260, 80); bed(c, 520, 1100, 1.05); monitor(c, 830, 760, .72, t); return
    cam(c, lerp(1.0, 1.12, prog(t, 3.0, 1.8)), 540, 1000); ward(c, t); bed(c, 600, 1080, 1.15, dent=1.4); glow(c, 900, 760, 700, "#3cff8a", .22 * (.5 + kick(t))); monitor(c, 930, 720, .6, t)
def s_duty(c, t):
    a = START["duty"]; m = P("duty", 1) - .1
    if t < m:
        cam(c, lerp(1.0, 1.08, prog(t, a, 3)), 540, 820); ward(c, t); curtain(c, t, 760, 1300); docb(c, 520, 880, 1.15, eyes=1.05, look=16 * math.sin(t * 1.6), lookv=-4, brow=.6); return
    u = prog(t, m, 3.4); cam(c, lerp(1.0, 1.25, u), lerp(540, 820, u), 980); ward(c, t)
    for i, xx in enumerate((-120, 380)): bed(c, xx, 1130, .62, lump=True)
    bed(c, 880, 1130, .62); monitor(c, 1030, 860, .44, t); glow(c, 880, 1060, 380, "#3cff8a", .10)
    for xx in (-120, 380): monitor(c, xx + 150, 860, .38, t + 1.7 * (xx > 0) + .4, glow_a=.4)
def s_note(c, t):
    a = START["note"]
    if t < WRITE - .1:
        cam(c, lerp(1.0, 1.12, prog(t, a, 3)), 600, 820); ward(c, t); monitor(c, 470, 880, 1.25, t, note_k=pop(t, NOTE, .35)); return
    cam(c, lerp(1.12, 1.0, prog(t, WRITE, 2.5)), 540, 800); grad(c, -300, 2300, [(0, "#d9e2e3"), (1, "#aebfc2")]); glow(c, 540, 760, 800, "#ffffff", .3)
    n = 1 + int(clamp((t - WRITE) / .55, 0, 2)); L = ["इसे कभी", "बंद मत", "करना"][:n + 1] if t > WRITE + .5 else ["इसे कभी"]
    note(c, 540, 760, 2.4, L, -.04, size=58); deva(c, "सिस्टर", 760, 1130, 50, "#5a4a1a", "center")
def s_beep(c, t):
    a = START["beep"]; m = P("beep", 3) - .1
    if t < m:
        cam(c, 1.04 + .03 * math.sin(t), 540, 800); ward(c, t, lit=.8); c.rectangle(-300, 1080, 1800, 60); fill(c, "#6f8f94"); c.rectangle(-300, 1140, 1800, 400); fill(c, "#3d565b")
        b = 1 if (P("beep", 1) - .1 < t < P("beep", 2) - .1) else -1 if t > P("beep", 2) - .1 else 0
        docb(c, 540, 860, 1.0, eyes=.8 + .3 * kick(t), look=b * 18, lookv=4, brow=.9 * abs(b), mouth="flat")
        c.rectangle(-300, 1080, 1800, 60); fill(c, "#6f8f94"); monitor(c, 920, 640, .42, t, pole=False)
        if kick(t) > .2: glow(c, 920, 640, 320, "#3cff8a", .4 * kick(t))
        return
    cam(c, lerp(1.0, 1.2, prog(t, m, 4)), 600, 980); ward(c, t, lit=.7); curtain(c, t * 2.5, 60, 300); bed(c, 560, 1100, 1.1); monitor(c, 960, 760, .6, t); dark(c, .18)
def s_reach(c, t):
    a = START["reach"]
    if t < REACH - .1:
        cam(c, lerp(1.0, 1.1, prog(t, a, 2)), 540, 700); grad(c, -300, 2300, [(0, "#14272c"), (1, "#0a1416")]); ell(c, 540, 640, 300, 300); fill(c, "#e9f1f1"); ell(c, 540, 640, 300, 300); stroke(c, "#3b5a60", 18)
        for i in range(12): A = i * math.pi / 6; c.move_to(540 + 250 * math.cos(A), 640 + 250 * math.sin(A)); c.line_to(540 + 280 * math.cos(A), 640 + 280 * math.sin(A))
        stroke(c, "#1b2a2e", 8); c.set_line_cap(R); c.move_to(540, 640); c.line_to(540, 450); stroke(c, "#1b2a2e", 16); c.move_to(540, 640); c.line_to(540 + 140 * prog(t, a, .5), 640); stroke(c, "#1b2a2e", 22); ell(c, 540, 640, 18, 18); fill(c, "#c8362b")
        docb(c, 540, 1160, .62, eyes=.75, look=0, lookv=-10, brow=1.4, mouth="flat"); return
    u = prog(t, REACH, E("reach", 1) - REACH + .6); cam(c, 1.0 + .06 * u, 540, 700); ward(c, t, lit=.6); monitor(c, 540, 640, 1.5, t, note_k=1, pole=False)
    hx, hy = lerp(900, 300, u), lerp(1500, 880, u); arm(c, [(1300, 1900), (1100, 1450), (hx, hy + 60)], "#eef3f3", 170, "#a8703f", 100, .7); hand(c, hx, hy, 1.4, rot=-.5, mode="point")
def s_stop(c, t):
    a = START["stop"]; m = P("stop", 0) + (E("stop", 0) - P("stop", 0)) * .74
    if t < TOUCH + .35:
        cam(c, 1.06, 540, 700); ward(c, t, lit=.6); monitor(c, 540, 640, 1.5, t, note_k=1, pole=False); hx, hy = 302, 870; arm(c, [(1300, 1900), (1100, 1450), (hx, hy + 60)], "#eef3f3", 170, "#a8703f", 100, .7); hand(c, hx, hy, 1.4, rot=-.5, mode="point")
        if t > TOUCH: dark(c, 1 - (t - TOUCH) / .35, "#ffffff")
        return
    if t < m:
        z = lerp(1.15, 1.35, prog(t, TOUCH, 2)); cam(c, z, 540, 820, 6 * math.sin(t * 40)); grad(c, -300, 2300, [(0, "#3a0d10"), (1, "#12191b")]); docb(c, 540, 860, 1.2, eyes=1.2, look=0, lookv=0, brow=1.8, mouth="open")
        hand(c, 470, 1330, 1.3, rot=.3, mode="fist"); dark(c, .12 + .1 * math.sin(t * 9), "#300000"); return
    cam(c, lerp(1.0, 1.1, prog(t, m, 2)), 540, 800); grad(c, -300, 2300, [(0, "#0a1416"), (1, "#050a0b")]); monitor(c, 540, 760, 2.0, t, pole=False)
def s_pulse(c, t):
    a = START["pulse"]
    if t < WRIST - .1:
        u = prog(t, RELEASE - .25, .6); cam(c, 1.06, 540, 700); ward(c, t, lit=.6); monitor(c, 540, 640, 1.5, t, note_k=1, pole=False); hx, hy = lerp(302, 900, u), lerp(870, 1500, u)
        arm(c, [(1300, 1900), (1100, 1450), (hx, hy + 60)], "#eef3f3", 170, "#a8703f", 100, .7); hand(c, hx, hy, 1.4, rot=-.5, mode="point" if u < .5 else "open"); return
    cam(c, lerp(1.0, 1.1, prog(t, WRIST, 4)), 540, 900); grad(c, -300, 2300, [(0, "#16323a"), (1, "#0a1618")]); monitor(c, 540, 380, .85, t, pole=False)
    k = kick(t); glow(c, 500, 1270, 520, "#ff3a2a", .45 * k)
    for j in range(2):
        u = ((t - B0) / BEAT - .30 - j * .5) % 1
        if amp(t): ell(c, 470, 1270, 60 + 420 * u, 60 + 420 * u); stroke(c, "#ff6a5a", 10 * (1 - u) + 1, .7 * (1 - u))
    docb(c, 540, 850 + 6 * k, .95, eyes=1.15, look=0, lookv=-14, brow=1.5, mouth="flat"); hand(c, 470, 1270 + 8 * k, 1.2, rot=.3, mode="fist")
    if k > .3: glow(c, 540, 420, 420, "#3cff8a", .35 * k)
def clipboard(c, x, y, k, t, name=0., date=0.):
    c.save(); c.translate(x, y); c.scale(k, k); rr(c, -300, -400, 600, 820, 30); fill(c, "#7a5434"); rr(c, -270, -360, 540, 760, 10); fill(c, "#f7f7f1"); rr(c, -90, -430, 180, 80, 16); fill(c, "#b9c2c6")
    deva(c, "मरीज़", -230, -250, 52, "#2f6f8a")
    for i in range(6): c.rectangle(-230, -160 + i * 90 + (60 if i > 1 else 0), 460 - 90 * (i % 3), 14); fill(c, "#c7cfd0")
    if name > 0: deva(c, "डॉ आदित्य", 0, -150, 84, "#c4201a", "center"); c.move_to(-200, -130); c.line_to(-200 + 400 * name, -130); stroke(c, "#c4201a", 6)
    if date > 0: deva(c, "भर्ती", -230, 60, 56, "#2f6f8a"); deva(c, "पहली ड्यूटी की रात", 0, 160, 54, "#c4201a", "center")
    c.restore()
def s_file(c, t):
    a = START["file"]; m = P("file", 1) - .1
    if t < m:
        cam(c, lerp(1.0, 1.12, prog(t, a, 2)), 600, 1000); ward(c, t, lit=.7); docb(c, 300, 760, .72, eyes=1, look=16, lookv=14, brow=.8); bed(c, 560, 1150, 1.0); clipboard(c, 900, 1210, .34, t); glow(c, 900, 1210, 300, "#ffffff", .25)
        return
    z = lerp(1.0, 1.18, prog(t, m, 3)); cam(c, z, 540, 760, 8 * math.exp(-(t - NAME) * 4) * math.sin(t * 50) if t > NAME else 0); grad(c, -300, 2300, [(0, "#1f3c44"), (1, "#0b1719")]); clipboard(c, 540, 820, 1.2, t, name=prog(t, NAME, .3))
def s_date(c, t):
    a = START["date"]
    if t < ROAD:
        cam(c, lerp(1.0, 1.1, prog(t, a, 2)), 540, 760); grad(c, -300, 2300, [(0, "#1f3c44"), (1, "#0b1719")]); clipboard(c, 540, 820, 1.2, t, name=1, date=prog(t, a + .1, .3)); return
    u = prog(t, ROAD, WHITE - ROAD); cam(c, lerp(1.0, 1.1, u), 540, 900); grad(c, -300, 1050, [(0, "#0e0f12"), (1, "#24262b")]); grad(c, 1050, 2300, [(0, "#2c2e32"), (1, "#0c0d0f")])
    for i in range(8): y = 1050 + (((t * 2.2 + i / 8) % 1) ** 2) * 1100; c.rectangle(530 - (y - 1050) * .02, y, 20 + (y - 1050) * .04, 30 + (y - 1050) * .08); fill(c, "#d9d9d0", .7)
    for s in (-1, 1): r = lerp(14, 260, u ** 2); glow(c, 540 + s * lerp(40, 330, u ** 2), 1050 + 120 * u, r * 3, "#fffbe8", .9); ell(c, 540 + s * lerp(40, 330, u ** 2), 1050 + 120 * u, r, r * .7); fill(c, "#ffffff")
    c.save(); c.translate(260, 1350); c.set_line_cap(R); ell(c, -120, 300, 90, 90); stroke(c, "#111111", 26); ell(c, 160, 300, 90, 90); stroke(c, "#111111", 26); poly(c, [(-170, 240), (190, 240), (120, 120), (-60, 120)]); fill(c, "#4a4d55"); c.restore()
    back(c, 260, 860, .62, "boy"); dark(c, .15 * (1 - u))
    if t > WHITE: dark(c, min(1, (t - WHITE) / .2), "#ffffff")
def s_end(c, t):
    a = START["end"]
    if t < SMOOTH - .1:
        k = prog(t, a, 1.6); cam(c, 1.04, 540, 820); ward(c, t, tint="#3a6c74", lit=1.2); glow(c, 900, 500, 900, "#ffd7a8", .35); sister(c, lerp(1250, 620, k), 880, 1.05, eyes=1, look=-10, mouth="flat"); return
    if t < REVEAL:
        u = prog(t, SMOOTH, REVEAL - SMOOTH); cam(c, lerp(1.0, 1.1, u), 540, 980); ward(c, t, tint="#3a6c74", lit=1.2); glow(c, 900, 500, 900, "#ffd7a8", .3); monitor(c, 960, 840, .55, t)
        c.save(); c.rectangle(-300, -300, 1800, 1440); c.clip(); sister(c, 640, 760, .62, eyes=.6, look=-8, lookv=12, mouth="talk" if talking("end", t) else "flat", t=t); c.restore(); bed(c, 520, 1150, 1.0)
        arm(c, [(700, 980), (620, 1080), (lerp(380, 560, .5 + .5 * math.sin(t * 2.4)), 1120)], "#6fa6bd", 60, "#a46c44", 40, .6); hand(c, lerp(370, 550, .5 + .5 * math.sin(t * 2.4)), 1120, .55, rot=1.4, skin="#a46c44", line="#62391d")
        ghostly(c, .38, lambda: docb(c, 170, 860, .62, eyes=1.1, look=14, brow=1., mouth="flat")); glow(c, 170, 860, 300, "#bff6ff", .15); return
    if t < DIE:
        u = prog(t, REVEAL, DIE - REVEAL); cam(c, lerp(1.25, 1.05, u), 540, 760); grad(c, -300, 2300, [(0, "#b9d3d6"), (1, "#7c9da3")]); lying(c, t, 540, 560, 1.15)
        arm(c, [(1300, 100), (980, 160), (720, 300)], "#6fa6bd", 110, "#a46c44", 70, .6); hand(c, 680, 330, 1.0, rot=-1.9, skin="#a46c44", line="#62391d"); monitor(c, 880, 1100, .5, t, pole=False); return
    u = t - DIE; cam(c, lerp(1.1, 1.25, prog(t, DIE, 3)), 540, 760); grad(c, -300, 2300, [(0, "#8fb1b6"), (1, "#516e74")]); lying(c, t, 540, 560, 1.15)
    tw = max(0., math.sin((u - .9) * 9)) * (.9 < u < 1.3); c.save(); c.translate(260, 1240); c.rotate(-.3 - .35 * tw); hand(c, 0, 0, 1.1, skin="#a8703f"); c.restore()
    dark(c, .30 + .1 * math.sin(t * 7), "#0a1a1e")
    if u > 1.6: dark(c, prog(t, DIE + 1.6, .7))
def s_card(c, t): cam(c, 1., 540, 800); grad(c, -300, 2300, [(0, "#0a1416"), (1, "#050a0b")]); monitor(c, 540, 900, 1.3, t, pole=False); dark(c, .45)


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def beep(f=1046, d=.13): x = T(d); return np.sin(2 * np.pi * f * x) * np.hanning(len(x)) * .6
def flat(d): x = T(d); return np.sin(2 * np.pi * 1046 * x) * np.clip(x / .02, 0, 1) * np.clip((d - x) / .05, 0, 1) * .45
def thump(): x = T(.35); return (np.sin(2 * np.pi * 55 * x) * np.exp(-x / .06) + .6 * np.sin(2 * np.pi * 48 * np.clip(x - .14, 0, None)) * np.exp(-np.clip(x - .14, 0, None) / .06) * (x > .14)) * 1.3
def tickk(): x = T(.06); return band(noise(x), 2000, 7000) * np.exp(-x / .01)
def screech(): x = T(1.4); return band(noise(x), 600, 4000) * np.clip(x / 1.2, 0, 1) ** 2 * (x < 1.25) * .9 + np.sin(2 * np.pi * 380 * x * (1 + .4 * x)) * np.clip(x / 1.2, 0, 1) ** 2 * .3 * (x < 1.25)
if __name__ == "__main__":
    import audio_fx
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, END, TOTAL); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], 1.0, [("ख़ाली", 1420, 230, "&H00FFFFFF&"), ("बिस्तर", 1620, 220, "&H002828E6&")]); sys.exit()
    kit.captions([("बिस्तर ख़ाली…", 190), ("धड़कन चालू", 340)], {"ख़ाली", "धड़कन", "पर्ची", "बंद", "बीप।", "कोई", "तीन", "स्विच", "रुक", "नब्ज़…", "नाम…", "मेरा", "भर्ती…", "पहली"},
        [("ख़ाली बिस्तर", "Hook", 330, .15, ""), ("क्या वो कभी", "Card", 480, .35, ""), ("जाग पाएगा?", "Card", 580, .35, ""), ("कमेंट में बताओ", "Card", 1510, .9, r"\c&H0030C8FF&"), ("नाइट शिफ़्ट वाले दोस्त को टैग करो", "Card", 1620, 1.1, r"\fs60")], hook_end=2.4)
    ev = [(b, beep(), .22 if not (START["beep"] < b < START["reach"]) else .55) for b in BEATS] + [(0, boom(1.6, 42), .5), (NOTE, kit.cloth(.3), .5), (TOUCH, flat(RELEASE - TOUCH), .7), (TOUCH, boom(2.2, 38), 1.), (TOUCH, sting(), .6)]
    ev += [(START["reach"] + .1 * i, tickk(), .5) for i in range(0, 12, 3)] + [(b, thump(), .9) for b in BEATS if WRIST < b < START["file"]] + [(NAME, boom(2.4, 34), 1.), (ROAD, screech(), .8), (WHITE, boom(2.5, 32), 1.), (REVEAL, sting(), .7), (DIE, boom(2.4, 36), .8), (END, boom(2., 38), .7)]
    kit.mix(ev, START["file"], hushes=(TOUCH, NAME, REVEAL), seed=61); sys.exit(kit.render(a[0]))
