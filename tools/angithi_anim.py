#!/usr/bin/env python3
"""Animated flat-drawn reel "अंगीठी" (original story: snowy hill-station homestay; the fire was for the guest who is always cold).
usage: HS_SAVED=1 python3 tools/angithi_anim.py <out.mp4> | --times | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import *
CAST["boy"] = ("#a8703f", "#64391c", "#17100d", "#7a2733", "#4a1520")  # the traveller: maroon jacket
CAST["nana"] = ("#94603a", "#57341c", "#d4d0c8", "#6b5a44", "#3e3326")  # the old homestay owner: brown pattu coat
IDS, START, CUE, END, TOTAL = kit.setup("angithi", json.load(open(os.path.join(kit.HERE, "series/angithi/episodes.json"), encoding="utf-8"))["hold"])
P = lambda s, i: CUE[s][i][1]
Q = kit.q
def E(s, i): return CUE[s][i][2]
KEY = START["rule"] + .3; FIRE2 = P("rule", 2) - .1; ASK = START["why"]; COLD = P("why", 1); WAKE = START["two"] + .2; OUT = P("two", 1) - .1
WOOD = START["lazy"]; HIDE = P("lazy", 1) + .2; CHAT = Q("teeth", 0, .55); NOTME = P("teeth", 1) - .1; HANDS = START["hands"]; FIND = Q("hands", 0, .58)
TURN = P("turn", 0) + .2; HEAT = P("turn", 1) - .1; LIFT = Q("quilt", 0, .15); NECK = Q("quilt", 0, .55); MORN = START["end"]; SAY = P("end", 1) - .1
HOME = START["home"]; TOUCH = Q("home", 0, .62); DIE = E("home", 0) + .3


def talking(sc, t): return any(p[3] and p[1] < t < p[2] for p in CUE[sc])
def fire_k(t):
    if t < OUT: return 1.
    return 0.
def snow(c, t, x, y, w, h, n=26, v=1.):
    for i in range(n):
        sx = x + (i * 97.3 + 30 * math.sin(t * .9 + i)) % w; sy = y + (t * 90 * v * (1 + .3 * (i % 3)) + i * 151) % h; ell(c, sx, sy, 4 + 3 * (i % 3), 4 + 3 * (i % 3)); fill(c, "#f2f6ff", .8)
def window(c, t, x=110, y=300, w=330, h=440, night=1.):
    c.rectangle(x - 26, y - 26, w + 52, h + 52); fill(c, "#2a160c"); c.save(); c.rectangle(x, y, w, h); c.clip()
    grad(c, y, y + h, [(0, "#0c1a33" if night else "#9cc4e6"), (1, "#36577e" if night else "#e3eef7")], x, x + w)
    poly(c, [(x - 40, y + h * .78), (x + w * .3, y + h * .32), (x + w * .55, y + h * .6), (x + w * .8, y + h * .25), (x + w + 60, y + h * .7), (x + w + 60, y + h), (x - 40, y + h)]); fill(c, "#d9e6f4" if night else "#ffffff")
    poly(c, [(x + w * .3, y + h * .32), (x + w * .38, y + h * .44), (x + w * .22, y + h * .44)]); fill(c, "#ffffff")
    snow(c, t, x, y, w, h, 12); c.restore(); c.rectangle(x + w / 2 - 8, y, 16, h); c.rectangle(x, y + h / 2 - 8, w, 16); fill(c, "#2a160c")
    c.rectangle(x - 34, y + h + 18, w + 68, 26); fill(c, "#f2f6ff")
def cabin(c, t, fire=1., floor=1330, night=1.):
    grad(c, -300, floor, [(0, "#3b2316"), (1, "#5a3620")])
    for i in range(-3, 16): x = i * 96 + 20 * (i % 2); c.move_to(x, -300); c.line_to(x, floor)
    stroke(c, "#24140b", 6, .8)
    for i in range(-3, 16): ell(c, i * 96 + 40, 300 + (i * 173) % 800, 10, 16); fill(c, "#2a170c", .6)
    grad(c, floor, H + 400, [(0, "#4a2a18"), (1, "#120a05")]); c.rectangle(-300, floor - 20, 1800, 20); fill(c, "#24140b")
    for y in (floor + 90, floor + 230, floor + 430): c.move_to(-300, y); c.line_to(1400, y)
    stroke(c, "#000000", 5, .3); window(c, t, night=night)
def warm(c, t, fire, x=540, y=1240):
    fl = .85 + .15 * math.sin(t * 17) * math.sin(t * 5.3); glow(c, x, y, 1100, "#ff9a3c", .45 * fire * fl); glow(c, x, y, 420, "#ffd27a", .35 * fire * fl)
    if fire < 1: dark(c, .55 * (1 - fire), "#04101e"); glow(c, 270, 520, 520, "#9ec8ff", .18 * (1 - fire))
def angithi(c, x, y, k, t, fire=1., smoke=0.):
    """Iron brazier, y = floor."""
    c.save(); c.translate(x, y); c.scale(k, k); c.set_line_cap(R)
    for s in (-1, 1): c.move_to(s * 120, -80); c.line_to(s * 160, 0); stroke(c, "#141414", 22)
    poly(c, [(-210, -330), (210, -330), (150, -70), (-150, -70)]); fill(c, "#2b2a2a"); poly(c, [(-210, -330), (210, -330), (196, -280), (-196, -280)]); fill(c, "#3d3b3a")
    for i in range(4): ell(c, -100 + i * 66, -190, 14, 14); fill(c, "#ff7a2a" if fire > .5 else "#1a1a1a", fire)
    ell(c, 0, -332, 205, 44); fill(c, "#141111")
    for i in range(14):
        cx, cy = -160 + (i * 53) % 320, -336 + 16 * math.sin(i * 2.1); hot = fire * (.6 + .4 * math.sin(t * 6 + i * 1.7))
        ell(c, cx, cy, 34, 18); fill(c, blend("#6f6a66", "#ff5a1a", hot))
    if fire > .02:
        glow(c, 0, -360, 360, "#ff8a2a", .7 * fire)
        for i in range(5):
            fx = -120 + i * 60; hgt = (180 + 90 * math.sin(t * 9 + i * 2.3)) * fire; sw = 26 * math.sin(t * 7 + i)
            c.move_to(fx - 46, -340); c.curve_to(fx - 40, -340 - hgt * .5, fx + sw, -340 - hgt * .7, fx + sw * 1.4, -340 - hgt); c.curve_to(fx + 10, -340 - hgt * .6, fx + 50, -340 - hgt * .4, fx + 46, -340); c.close_path(); fill(c, "#ff9b2e" if i % 2 else "#ffcf4a", .9)
        for i in range(6): u = (t * .8 + i / 6) % 1; ell(c, -80 + i * 30 + 40 * math.sin(t * 3 + i), -400 - 500 * u, 5, 5); fill(c, "#ffd27a", fire * (1 - u))
    else:
        ell(c, 30, -340, 12, 8); fill(c, "#ff4a1a", .5 + .5 * math.sin(t * 3))
    if smoke > 0:
        for i in range(5): u = (t * .25 + i / 5) % 1; ell(c, 20 * math.sin(t + i * 2) + 60 * u * math.sin(i), -380 - 700 * u, 40 + 90 * u, 30 + 60 * u); fill(c, "#b8c4d2", .18 * smoke * (1 - u))
    c.restore()
def oldman(c, x, y, k, **kw):
    bust(c, "nana", x, y, k, **kw); c.save(); c.translate(x, y); c.scale(k, k)
    for s in (-1, 1): c.move_to(s * 40, 236); c.curve_to(s * 200, 260, s * 290, 420, s * 300, 1300); c.line_to(s * 200, 1300); c.curve_to(s * 190, 500, s * 120, 330, s * 10, 260); c.close_path(); fill(c, "#8a7a5e")
    rr(c, -168, -232, 336, 120, 30); fill(c, "#3b3f46"); rr(c, -172, -150, 344, 40, 14); fill(c, "#8c1f2e")
    for i in range(8): poly(c, [(-150 + i * 42, -150), (-129 + i * 42, -112), (-108 + i * 42, -150)]); fill(c, "#2f7a4a" if i % 2 else "#e0a83a")
    c.restore()
def longhand(c, x, y, k, rot=0., t=0., trem=1., col="#8fa3b8", line="#4c5d6e"):
    """A too-long, cold hand, palm down, fingers pointing up (rot turns it)."""
    j = trem * 4 * math.sin(t * 43); c.save(); c.translate(x + j, y); c.rotate(rot); c.scale(k, k); c.set_line_cap(R)
    for i, (dx, l) in enumerate(((-60, 250), (-20, 300), (22, 290), (62, 230))):
        bend = 22 * math.sin(t * 2 + i); c.move_to(dx * .7, -40); c.curve_to(dx * .9, -l * .4, dx * 1.2 + bend, -l * .7, dx * 1.3 + bend * .6, -l); stroke(c, line, 30); c.move_to(dx * .7, -40); c.curve_to(dx * .9, -l * .4, dx * 1.2 + bend, -l * .7, dx * 1.3 + bend * .6, -l); stroke(c, col, 22)
    c.move_to(-60, 20); c.curve_to(-120, -10, -150, -60, -170, -120); stroke(c, col, 26); ell(c, 0, 0, 82, 74); fill(c, col)
    c.move_to(-40, 60); c.line_to(-50, 360); c.line_to(50, 360); c.line_to(40, 60); g = cairo.LinearGradient(0, 120, 0, 360); g.add_color_stop_rgba(0, *rgb(col), 1); g.add_color_stop_rgba(1, *rgb(col), 0); c.set_source(g); c.fill(); c.move_to(-50, 80); c.curve_to(-20, 95, 20, 95, 50, 80); stroke(c, line, 4, .6)
    c.restore()
def sleeper(c, t, x, y, k, eyes=1., lift=0., hot=0., frost=0., look=0., lookv=0.):
    """Top view: the traveller on his pillow under a red quilt pulled to the chin."""
    c.save(); c.translate(x, y); c.scale(k, k)
    if hot: glow(c, 0, 200, 900, "#ff7a2a", .55 * hot)
    ell(c, 0, -40, 330, 200); fill(c, "#ece2cf"); face(c, "boy", eyes=eyes, look=look, lookv=lookv, mouth="flat", brow=1.2 * (eyes > .9))
    c.move_to(-520, 250); c.curve_to(-200, 190, 200, 200, 520, 240); c.line_to(560, 1500); c.line_to(-560, 1500); c.close_path(); fill(c, "#9c2230")
    for i in range(12): px, py = -420 + (i % 4) * 280 + 60 * (i // 4 % 2), 380 + (i // 4) * 260; ell(c, px, py, 46, 46); fill(c, "#e0a83a", .8); ell(c, px, py, 18, 18); fill(c, "#2f7a4a")
    c.move_to(-520, 250); c.curve_to(-200, 190, 200, 200, 520, 240); stroke(c, "#e8c37a", 14)
    if lift > 0:
        poly(c, [(160, 214), (560, 236), (560, 600)]); fill(c, "#02050b"); glow(c, 420, 300, 300, "#9ec8ff", .45 * lift)
        poly(c, [(160, 214), (560, 236 - 300 * lift), (560 - 80 * lift, 600 - 420 * lift)]); fill(c, "#d9b08a"); poly(c, [(160, 214), (560, 236 - 300 * lift), (560 - 80 * lift, 600 - 420 * lift)]); stroke(c, "#e8c37a", 10)
    if frost > 0:
        for i in range(18):
            a = i * 2.4; r = 300 + 140 * math.sin(i * 1.7); px, py = 360 + r * math.cos(a) * .5, 300 + r * math.sin(a) * .6
            for j in range(3): b = j * math.pi / 3; c.move_to(px - 26 * math.cos(b), py - 26 * math.sin(b)); c.line_to(px + 26 * math.cos(b), py + 26 * math.sin(b))
        stroke(c, "#e6f2ff", 3, .45 * frost)
    if hot:
        c.move_to(-520, 250); c.curve_to(-200, 190, 200, 200, 520, 240); c.line_to(560, 1500); c.line_to(-560, 1500); c.close_path(); stroke(c, "#ffb36a", 12, .7 * hot)
    c.restore()
def breath(c, t, x, y, a=1.):
    for i in range(4): u = ((t * .7) + i / 4) % 1; ell(c, x + 120 * u, y - 60 * u, 30 + 70 * u, 20 + 40 * u); fill(c, "#e6f2ff", .35 * a * (1 - u))
def teeth(c, t, x, y, k, a=1.):
    o = 8 + 8 * abs(math.sin(t * 38)); c.save(); c.translate(x, y); c.scale(k, k)
    for r, sgn in ((-o, -1), (o, 1)):
        for i in range(8): rr(c, -150 + i * 38, r + (0 if sgn > 0 else -54), 32, 54, 8); fill(c, "#d9e2e6", a)
    c.restore()


def s_hook(c, t):
    if t < 1.5:
        cam(c, lerp(1.25, 1.15, prog(t, 0, 1.5)), 540, 1100); cabin(c, t); warm(c, t, 1); angithi(c, 540, 1500, 1.25, t)
        for s in (-1, 1): hand(c, 540 - 250 + 20 * math.sin(t * 2), 860, 1.1, rot=.6, skin="#a8703f") if s < 0 else None
        longhand(c, 760, 900, .9, -.5, t); return
    if t < 3.0:
        cam(c, lerp(1.0, 1.08, prog(t, 1.5, 1.5)), 540, 900); cabin(c, t); shade(c, 780, 600, .95, "it", "#120804", .55, lean=-.15, t=t); warm(c, t, 1, 540, 1300)
        bust(c, "boy", 380, 880, .85, eyes=1, look=12, lookv=10, mouth="flat"); angithi(c, 640, 1520, .9, t); return
    cam(c, lerp(1.1, 1.3, prog(t, 3.0, 1.4)), 640, 900); cabin(c, t); warm(c, t, 1); angithi(c, 540, 1560, 1.3, t); longhand(c, 400, 1000, 1.05, .35, t); longhand(c, 820, 1020, 1.05, -.35, t + 1)
def s_rule(c, t):
    a = START["rule"]; m = P("rule", 1) - .1
    if t < m:
        cam(c, lerp(1.0, 1.08, prog(t, a, 3)), 540, 820); cabin(c, t, night=0); glow(c, 270, 520, 700, "#ffffff", .2); oldman(c, 600, 840, 1.0, eyes=.9, look=-10, mouth="flat")
        k = prog(t, KEY, .5); hand(c, lerp(760, 520, k), 1260, 1.0, rot=-.3, skin="#94603a", line="#57341c", mode="fist")
        c.save(); c.translate(lerp(700, 460, k), 1230); c.rotate(-.6); ell(c, 0, 0, 34, 34); stroke(c, "#e0b04a", 12); c.move_to(30, 0); c.line_to(130, 0); stroke(c, "#e0b04a", 12); c.rectangle(100, 0, 12, 30); fill(c, "#e0b04a"); c.restore(); return
    if t < FIRE2:
        cam(c, lerp(1.15, 1.3, prog(t, m, 3)), 560, 760); cabin(c, t, night=0); warm(c, t, .6, 540, 1500); oldman(c, 560, 860, 1.2, eyes=.85, look=0, lookv=4, mouth="talk" if talking("rule", t) else "flat", t=t, brow=.6); return
    cam(c, lerp(1.0, 1.15, prog(t, FIRE2, 2.5)), 540, 1150); cabin(c, t); warm(c, t, 1); angithi(c, 540, 1560, 1.35, t)
def s_why(c, t):
    if t < COLD - .1:
        cam(c, lerp(1.05, 1.15, prog(t, ASK, 2)), 540, 820); cabin(c, t); warm(c, t, .8, 540, 1600); bust(c, "boy", 540, 880, 1.1, eyes=1.05, look=-14, brow=.9, mouth="talk" if talking("why", t) else "flat", t=t); return
    u = prog(t, COLD, 3); cam(c, lerp(1.2, 1.4, u), 560, 760); cabin(c, t); warm(c, t, .7, 540, 1600); oldman(c, 560, 860, 1.2, eyes=.8, look=22 * prog(t, COLD + 1.2, .4), lookv=6, mouth="talk" if talking("why", t) else "flat", t=t, brow=.9)
    dark(c, .25 * u, "#04101e")
def s_two(c, t):
    if t < OUT:
        e = prog(t, WAKE, .5); cam(c, lerp(1.1, 1.0, prog(t, START["two"], 2)), 540, 700); grad(c, -300, 2300, [(0, "#2a1a14"), (1, "#120a06")]); sleeper(c, t, 540, 560, 1.15, eyes=.05 + .95 * e, look=12 * math.sin(t * 2) * e); warm(c, t, .35, 900, 1400); return
    cam(c, lerp(1.0, 1.15, prog(t, OUT, 2.2)), 540, 1150); cabin(c, t); warm(c, t, 0); angithi(c, 540, 1560, 1.35, t, fire=0, smoke=1)
def s_lazy(c, t):
    if t < HIDE - .2:
        u = prog(t, WOOD, 3.5); cam(c, lerp(1.5, 1.7, u), 280, 560); cabin(c, t); warm(c, t, 0)
        c.save(); c.rectangle(110, 300, 330, 440); c.clip()
        for i in range(5): rr(c, 170 + i * 46, 600 - 20 * (i % 2), 40, 120, 8); fill(c, "#5a3620"); ell(c, 190 + i * 46, 600 - 20 * (i % 2), 22, 12); fill(c, "#ffffff")
        snow(c, t * 3, 110, 300, 330, 440, 40, 2.); c.restore(); return
    k = prog(t, HIDE - .2, .7); cam(c, 1.05, 540, 700); grad(c, -300, 2300, [(0, "#101a2a"), (1, "#060b14")]); sleeper(c, t, 540, lerp(560, 640, k), 1.15, eyes=lerp(.6, 0, k))
    c.save(); c.translate(540, 560); c.scale(1.15, 1.15); c.rectangle(-600, lerp(260, 70, k), 1200, 1600); fill(c, "#9c2230"); c.move_to(-600, lerp(260, 70, k)); c.line_to(600, lerp(260, 70, k)); stroke(c, "#e8c37a", 14); c.restore(); dark(c, .2, "#04101e")
def s_teeth(c, t):
    if t < NOTME:
        u = prog(t, START["teeth"], 3); cam(c, lerp(1.0, 1.2, u), 640, 1100); cabin(c, t); warm(c, t, 0); angithi(c, 540, 1560, 1.2, t, fire=0); dark(c, .5, "#020610")
        if t > CHAT - .9: teeth(c, t, 790, 980, 1.25, prog(t, CHAT - .9, .6)); glow(c, 790, 980, 320, "#9ec8ff", .15)
        return
    cam(c, lerp(1.3, 1.4, prog(t, NOTME, 1.5)), 540, 560); grad(c, -300, 2300, [(0, "#101a2a"), (1, "#060b14")]); sleeper(c, t, 540, 560, 1.15, eyes=1.15, look=18, lookv=-4); dark(c, .15, "#04101e")
def s_hands(c, t):
    u = prog(t, HANDS, 5); cam(c, lerp(1.0, 1.15, u), 540, 1100); cabin(c, t); warm(c, t, 0); angithi(c, 540, 1600, 1.4, t, fire=0); dark(c, .35, "#020610")
    k = prog(t, HANDS + .2, 1.2); longhand(c, lerp(200, 400, k), 1040, 1.15, .35, t); longhand(c, lerp(880, 690, k), 1060, 1.15, -.35, t + .7)
    if t > FIND: glow(c, 560, 1100, 300, "#ff4a1a", .2 * (1 - prog(t, FIND, 1.5)))
    breath(c, t, 520, 760, .6)
def s_turn(c, t):
    if t < HEAT:
        r = prog(t, TURN, 1.2); cam(c, lerp(1.15, 1.3, prog(t, START["turn"], 2)), 540, 1000); cabin(c, t); warm(c, t, 0); angithi(c, 540, 1600, 1.4, t, fire=0); dark(c, .4, "#020610")
        longhand(c, lerp(400, 330, r), lerp(1040, 880, r), 1.15 + .9 * r, .35 - .2 * r, t, 1 - .6 * r); longhand(c, lerp(690, 760, r), lerp(1060, 900, r), 1.15 + .9 * r, -.35 + .2 * r, t + .7, 1 - .6 * r); dark(c, .12 * r, "#02060f"); return
    u = prog(t, HEAT, 3.5); cam(c, lerp(1.0, 1.1, u), 540, 700); grad(c, -300, 2300, [(0, "#0a1426"), (1, "#03070e")]); sleeper(c, t, 540, 560, 1.0, eyes=1.1, look=-16, hot=.9 + .1 * math.sin(t * 5))
    shade(c, lerp(1250, 980, u), 380, 1.1, "it", "#000000", .85, lean=.25, t=t)
def s_quilt(c, t):
    u = prog(t, START["quilt"], 5); cam(c, lerp(1.15, 1.4, u), 640, 640); grad(c, -300, 2300, [(0, "#0a1426"), (1, "#03070e")]); l = prog(t, LIFT, 1.)
    sleeper(c, t, 540, 560, 1.0, eyes=1.15 if t < NECK else .05 + .05 * math.sin(t * 30), look=20, lift=l, frost=prog(t, NECK, 1.5), hot=.4 * (1 - l))
    if l > .3: longhand(c, lerp(980, 860, l), lerp(900, 820, l), .7, -2.0, t, .6)
    if t > NECK: breath(c, t * -1, 760, 760, prog(t, NECK, .5)); glow(c, 720, 760, 300, "#cfe6ff", .35 * prog(t, NECK, .5))
def s_end(c, t):
    if t < SAY:
        u = prog(t, MORN, 3); cam(c, lerp(1.0, 1.1, u), 540, 1000); cabin(c, t, night=0); glow(c, 270, 520, 900, "#ffffff", .35); angithi(c, 640, 1600, 1.1, t, fire=0); dark(c, .05, "#9ec8ff")
        oldman(c, 300, 900, .8, eyes=.85, look=18, lookv=14, mouth="flat"); return
    cam(c, lerp(1.2, 1.38, prog(t, SAY, 3)), 560, 800); cabin(c, t, night=0); glow(c, 270, 520, 900, "#ffffff", .3); oldman(c, 560, 860, 1.2, eyes=.75, look=0, lookv=2, brow=1.4, mouth="talk" if talking("end", t) else "flat", t=t)
def city(c, t):
    grad(c, -300, 2300, [(0, "#1a1420"), (1, "#0b080e")]); rr(c, 700, 120, 300, 380, 10); fill(c, "#2a1a10"); grad(c, 140, 480, [(0, "#3a2440"), (1, "#ff9a4a")], 720, 980)
    for i in range(6): c.rectangle(730 + i * 44, 300 + 40 * (i % 3), 34, 180); fill(c, "#1a1020")
    glow(c, 850, 400, 600, "#ffa060", .25)
def s_home(c, t):
    if t < DIE:
        u = prog(t, HOME, DIE - HOME); cam(c, lerp(1.0, 1.25, u), 540, 640); city(c, t); sleeper(c, t, 540, 600, 1.0, eyes=1.0, look=0, lookv=-6, frost=prog(t, HOME + .8, 2.5)); breath(c, t, 600, 820, .8)
        if t > TOUCH: k = prog(t, TOUCH, 1.2); longhand(c, lerp(1150, 860, k), lerp(980, 860, k), .8, -1.9, t, .3)
        return
    u = t - DIE; cam(c, lerp(1.25, 1.35, prog(t, DIE, 3)), 540, 640); city(c, t); sleeper(c, t, 540, 600, 1.0, eyes=1.15, look=14, lookv=4, frost=1); longhand(c, 860, 860, .8, -1.9, t, .3); dark(c, .25 + .08 * math.sin(t * 6), "#04101e")
    if u > 1.6: dark(c, prog(t, DIE + 1.6, .7))
def s_card(c, t): cam(c, 1., 540, 900); cabin(c, t); warm(c, t, 0); angithi(c, 540, 1300, 1.2, t, fire=0, smoke=.6); dark(c, .5, "#020610")


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def crackle(d): x = T(d); r = np.random.default_rng(9); out = np.zeros(len(x)); idx = r.integers(0, len(x) - 400, int(d * 26)); [out.__setitem__(slice(i, i + 300), out[i:i + 300] + r.standard_normal(300) * np.exp(-np.arange(300) / 40) * r.random()) for i in idx]; return band(out, 700, 7000) * .7 + band(noise(x), 80, 400) * .12
def wind(d): x = T(d); return band(noise(x), 300, 1400) * (.4 + .3 * np.sin(2 * np.pi * .23 * x) + .2 * np.sin(2 * np.pi * .61 * x)) * .5
def chatter(d): x = T(d); return band(noise(x), 1500, 6000) * (np.sin(2 * np.pi * 19 * x) > .6) * .6
def keyj(): x = T(.5); return sum(np.sin(2 * np.pi * f * x) * np.exp(-x / .08) for f in (2900, 3700, 4400)) * .2
def hiss(): x = T(1.6); return band(noise(x), 2000, 8000) * np.exp(-x / .5) * .5
if __name__ == "__main__":
    import audio_fx
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, END, TOTAL); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], 0.8, [("बुझने", 1420, 230, "&H00FFFFFF&"), ("मत देना", 1620, 220, "&H002828E6&")]); sys.exit()
    kit.captions([("अंगीठी के पास", 190), ("किसके हाथ?", 340)], {"अंगीठी", "बुझने", "ठंड…", "दो", "बुझ", "सुबह", "दाँत", "नहीं।", "नीले", "मुझमें", "साँस", "गर्दन", "साथ", "गरम"},
        [("अंगीठी", "Hook", 330, .15, ""), ("आप होते तो", "Card", 480, .35, ""), ("लकड़ी डालते?", "Card", 580, .35, ""), ("हाँ या ना • कमेंट करो", "Card", 1510, .9, r"\c&H0030C8FF&"), ("पहाड़ जाने वाले दोस्त को टैग करो", "Card", 1620, 1.1, r"\fs60")], hook_end=2.4)
    ev = [(0, crackle(OUT), .5), (0, boom(1.6, 42), .5), (0, wind(TOTAL), .35), (KEY, keyj(), .8), (OUT, hiss(), .8), (OUT, boom(2.2, 38), .8), (WOOD, wind(4), .6)]
    ev += [(CHAT - .9, chatter(NOTME - CHAT + 1.4), .9), (NOTME, boom(2, 36), .9), (TURN, sting(), .7), (LIFT, kit.cloth(.9), .8), (NECK, boom(2.4, 34), 1.), (TOUCH, sting(), .8), (DIE, boom(2.4, 34), .9), (END, boom(2., 38), .7)]
    kit.mix(ev, START["turn"], hushes=(OUT, NECK, TOUCH), seed=67); sys.exit(kit.render(a[0]))
