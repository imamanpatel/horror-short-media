#!/usr/bin/env python3
"""Folklore explainer, part 2 of 4: "Bhoot vs Pishach vs Jinn vs Pret" - the PRET. Hindi narration (Manan), Hinglish subtitles.
usage: HS_SAVED=1 python3 tools/bhedp2_anim.py <out.mp4> | --times | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, soundfile as sf
import flat_kit as kit
from flat_kit import *
from cast import *
from scipy.signal import butter, sosfilt

CAST["bhoot"] = ("#b9c4c0", "#6f7d78", "#0b0d0d", "#eef0ea", "#c7cbc2")
DATA = json.load(open(os.path.join(kit.HERE, "series/bhedp2/episodes.json"), encoding="utf-8"))
IDS, START, CUE, END, TOTAL = kit.setup("bhedp2", DATA["hold"])
import direct
IDS, START, CUE, END, TOTAL = direct.apply(kit, DATA)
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
def pret(c, x, y, k, t, a=1., eyes=1., mouth=0., reach=0., sway=0.):
    """The pret, front view, y = feet: a pot belly, a needle-thin neck, thin long limbs, a pinhole mouth."""
    c.save(); c.translate(x + sway * 30 * math.sin(t * 1.3), y); c.scale(k, k); c.push_group()
    skin, dk = "#3f3d30", "#1a1912"
    for s_ in (-1, 1):  # legs, arms
        c.move_to(s_ * 70, -330); c.line_to(s_ * 90, -170); c.line_to(s_ * 80, 0); stroke(c, skin, 26); c.set_line_cap(1)
        ax = s_ * (300 - 120 * reach); c.move_to(s_ * 160, -640); c.line_to(s_ * 260, -470 - 60 * reach); c.line_to(ax, -330 - 200 * reach); stroke(c, skin, 20)
        for f in (-1, 0, 1): c.move_to(ax, -330 - 200 * reach); c.line_to(ax + s_ * 20 + f * 26, -250 - 200 * reach + abs(f) * 8); stroke(c, "#1a1912", 7)
    ell(c, 0, -470, 230, 250); fill(c, skin); ell(c, -60, -540, 90, 110); fill(c, "#57543f", .5)
    for r in range(4): c.arc(0, -560 + r * 34, 120 - r * 6, .4, math.pi - .4); stroke(c, dk, 5, .5)   # ribs above the belly
    c.rectangle(-9, -820, 18, 110); fill(c, skin); ell(c, 0, -900, 105, 120); fill(c, skin)
    for j in range(11):  # thin wet hair hanging over the face
        hx = -95 + j * 19; c.move_to(hx, -1000); c.curve_to(hx - 8, -940, hx + 10 * math.sin(t * 1.5 + j), -880, hx + 6 * math.sin(j), -800 - 40 * (j % 3)); stroke(c, "#0a0907", 6)
    ell(c, 0, -1005, 108, 40); fill(c, "#0a0907")
    for d in (-40, 40): ell(c, d, -915, 34, 30); fill(c, "#050403"); glow(c, d, -915, 30, "#ffde6a", .8 * eyes); ell(c, d, -915, 6, 6); fill(c, "#fff3b0", eyes)
    for d in (-55, 55): c.move_to(d, -880); c.line_to(d * .7, -850); stroke(c, dk, 5, .7)
    ell(c, 0, -845, 6 + 4 * mouth, 4 + 8 * mouth); fill(c, "#0c0b08")
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def thali(c, x, y, k, a=1., burn=0.):
    c.save(); c.translate(x, y); c.scale(k, k)
    ell(c, 0, 0, 230, 70); fill(c, "#b8a06a", a); ell(c, 0, -6, 200, 56); fill(c, "#d8c08a", a)
    for i, (dx, col) in enumerate(((-110, "#f4efe2"), (-20, "#d99a2b"), (80, "#7a9a3a"), (150, "#c2512b"))): ell(c, dx, -14, 46, 22); fill(c, col, a * (1 - burn))
    if burn:
        for i in range(6): glow(c, -150 + i * 60, -40, 70, "#ff7a1e", .6 * burn * a)
    c.restore()
def diya(c, x, y, k, t, lit=1.):
    c.save(); c.translate(x, y); c.scale(k, k); ell(c, 0, 0, 60, 24); fill(c, "#8a4a22"); ell(c, 0, -6, 50, 16); fill(c, "#5a2e12")
    if lit: glow(c, 0, -60, 120, "#ffb040", .7 * lit); c.move_to(-10, -14); c.curve_to(-16, -50, 6 * math.sin(t * 9), -80, 0, -96); c.curve_to(14, -60, 12, -30, 10, -14); fill(c, "#ffd27a", lit)
    c.restore()
def house(c, x, y, k, t, win=1.):
    c.save(); c.translate(x, y); c.scale(k, k)
    poly(c, [(-330, -520), (0, -760), (330, -520)]); fill(c, "#2a1d18"); c.rectangle(-300, -520, 600, 520); fill(c, "#3a2b24")
    c.rectangle(-90, -260, 180, 260); fill(c, "#1a110d"); rr(c, 140, -420, 120, 120, 6); fill(c, "#ffcf7a", .85 * win); glow(c, 200, -360, 200, "#ffb040", .4 * win)
    c.restore()
def crow(c, x, y, k, t, peck=0.):
    c.save(); c.translate(x, y); c.scale(k, k); ell(c, 0, 0, 90, 50); fill(c, "#121214"); ell(c, 80, -40 + 30 * peck, 40, 34); fill(c, "#121214")
    poly(c, [(112, -44 + 30 * peck), (170, -30 + 50 * peck), (112, -28 + 30 * peck)]); fill(c, "#2a2a2e"); ell(c, 90, -50 + 30 * peck, 6, 6); fill(c, "#e8e8e8")
    poly(c, [(-80, -10), (-170, 10), (-80, 20)]); fill(c, "#121214"); c.move_to(-10, 45); c.line_to(-20, 90); c.move_to(20, 45); c.line_to(25, 90); stroke(c, "#2a2a2e", 6); c.restore()


# ------------------------------------------------------------------ scenes
def s_hook(c, t):
    split = P("hook", 1)
    cam(c, lerp(1.0, 1.1, prog(t, 0, split)), 540, 1100); grad(c, -300, 2300, [(0, "#0b0905"), (1, "#020201")]); glow(c, 540, 1300, 700, "#d8cf7a", .1)
    pret(c, 540, 1620, .95, t, reach=.6 + .4 * math.sin(t * 2) * .3); thali(c, 540, 1660, 1.1, burn=prog(t, WT("hook", 0, "एक दाना", .5), .6))
    if t >= split - .1:
        k = pop(t, split - .1, .3); title(c, "PRET", 330, 240, "#d8cf7a", 1., k); deva(c, "प्रेत", 540, 520, 110, "#e8d9a6", "center")
def s_what(c, t):
    b = P("what", 1)
    if t < b - .05:  # the Garuda Purana: an old book open under a lamp
        cam(c, lerp(1.0, 1.1, prog(t, S("what"), b - S("what"))), 540, 1000); grad(c, -300, 2300, [(0, "#120c06"), (1, "#050302")]); glow(c, 540, 980, 600, "#ffb040", .25)
        rr(c, 170, 900, 740, 480, 20); fill(c, "#7a3a1a"); rr(c, 200, 920, 330, 440, 10); fill(c, "#e9dcb8"); rr(c, 550, 920, 330, 440, 10); fill(c, "#e3d4ac")
        for j in range(8): c.move_to(240, 990 + j * 44); c.line_to(490, 990 + j * 44); c.move_to(590, 990 + j * 44); c.line_to(840, 990 + j * 44)
        stroke(c, "#8b7a55", 5, .7); deva(c, "गरुड़ पुराण", 540, 780, 110, "#f0d9a0", "center"); diya(c, 540, 1560, 1.2, t); return
    cam(c, 1.0, 540, 1000); grad(c, -300, 2300, [(0, "#0a0814"), (1, "#030208")])
    n = min(10, int((t - b) / ((F("what") - b) * .7 / 10)) + 1)
    for i in range(10): diya(c, 130 + (i % 5) * 205, 1500 + (i // 5) * 170, .8, t, 1. if i < n else 0.)
    k = n / 10; c.save(); c.push_group(); ghost_fig(c, 540, 1350, .6, t, 1.); c.pop_group_to_source(); c.paint_with_alpha(.15 + .8 * k); c.restore()
    num(c, str(n), 540, 330, 220, "#ffd24d", 1., 1.); num(c, "DIN", 540, 480, 100, "#ffffff", 1., 1.)
def s_why(c, t):
    b = P("why", 1); u = prog(t, S("why"), F("why") - S("why")); cam(c, lerp(1.0, 1.1, u), 540, 1100); night(c, t, .6); earth(c, 1350)
    ell(c, 760, 1620, 150, 40); fill(c, "#3d6b2a"); ell(c, 760, 1612, 120, 28); fill(c, "#2f5520")   # an empty leaf plate: no pind
    if t < b - .05: num(c, "PINDDAAN?", 540, 520, 110, "#ff3a3a", 1., pop(t, WT("why", 0, "पिंडदान"), .3)); pret(c, 360, 1640, .6, t, .9, sway=1)
    else:
        for j in range(8): v = (t * .25 + j / 8) % 1; c.move_to(-100 + 1300 * v, 700 + j * 120); c.line_to(-20 + 1300 * v, 700 + j * 120); stroke(c, "#9aa6b8", 3, .3 * math.sin(math.pi * v))
        pret(c, lerp(260, 820, prog(t, b, F("why") - b)), 1640, .6, t, .8, sway=1.5)
    dark(c, .18, "#04101e")
def s_look(c, t):
    gh = [p for p in CUE["look"] if p[3]]; sp = gh[0][1] if gh else F("look")
    if t < sp - .05:
        u = prog(t, S("look"), sp - S("look")); cam(c, lerp(1.0, 1.2, u), 540, 1000); grad(c, -300, 2300, [(0, "#0b0905"), (1, "#020201")]); glow(c, 540, 1000, 700, "#d8cf7a", .12)
        pret(c, 540, 1780, 1.25, t)
        if t > WT("look", 0, "घड़े"): c.arc(540, 1780 - 470 * 1.25, 330, 0, 2 * math.pi); stroke(c, "#ffd24d", 8, prog(t, WT("look", 0, "घड़े"), .3))
        if t > WT("look", 0, "सुई"): c.move_to(430, 1780 - 770 * 1.25); c.line_to(650, 1780 - 770 * 1.25); stroke(c, "#ff3a3a", 8, prog(t, WT("look", 0, "सुई"), .3)); arrow(c, 760, 1780 - 765 * 1.25, -1, "#ff3a3a", prog(t, WT("look", 0, "सुई"), .3))
        return
    u = prog(t, sp, F("look") - sp); cam(c, lerp(1.6, 2.1, u), 540, 650); grad(c, -300, 2300, [(0, "#050402"), (1, "#020201")]); glow(c, 540, 700, 500, "#d8cf7a", .15)
    pret(c, 540, 1500, 1.0, t, reach=1., mouth=.5 + .5 * math.sin(t * 14) if talking("look", t) else 0.); dark(c, .15)
def s_home(c, t):
    b = P("home", 1); u = prog(t, S("home"), F("home") - S("home")); cam(c, lerp(1.0, 1.1, u), 540, 1150); night(c, t); earth(c, 1450)
    house(c, 540, 1450, 1.1, t); ang = t * .9; px = 540 + 470 * math.cos(ang); py = 1500 + 70 * math.sin(ang)
    pret(c, px, py, .32, t, .85 if math.sin(ang) > 0 else .45)
    if t > b: glow(c, 760, 1050, 260, "#ffcf7a", .3 * prog(t, b, .8))
    dark(c, .15, "#04101e")
def s_vs(c, t):
    b = P("vs", 1); cam(c, 1., 540, 960); grad(c, -300, 2300, [(0, "#06070e"), (1, "#020204")])
    c.rectangle(538, 300, 4, 1300); fill(c, "#ffffff", .25)
    ka = prog(t, S("vs"), .4); kb = prog(t, b, .4)
    ghost_fig(c, 270, 1120, .45, t, ka); num(c, "BHOOT", 270, 420, 110, "#ffffff", ka, 1.); num(c, "ADHOORI", 270, 1250, 64, "#9ad1ff", ka, 1.); num(c, "ICHCHHA", 270, 1330, 64, "#9ad1ff", ka, 1.)
    if kb: pret(c, 810, 1120, .42, t, kb); num(c, "PRET", 810, 420, 110, "#d8cf7a", kb, 1.); num(c, "ADHOORA", 810, 1250, 64, "#ffd24d", kb, 1.); num(c, "KRIYAKARM", 810, 1330, 64, "#ffd24d", kb, 1.); num(c, "+ BHOOKH", 810, 1410, 64, "#ff6a5a", prog(t, WT("vs", 1, "भूख"), .3), 1.)
def s_remedy(c, t):
    a = S("remedy"); u = prog(t, a, F("remedy") - a); cam(c, lerp(1.0, 1.08, u), 540, 1100); grad(c, -300, 2300, [(0, "#1a1208"), (1, "#070502")]); glow(c, 540, 1300, 700, "#ffb040", .22)
    ell(c, 540, 1500, 260, 70); fill(c, "#3d6b2a"); ell(c, 540, 1490, 230, 56); fill(c, "#2f5520")
    for dx in (-120, 0, 120): ell(c, 540 + dx, 1460, 56, 48); fill(c, "#f1ead8"); ell(c, 540 + dx - 14, 1446, 18, 12); fill(c, "#ffffff", .6)
    diya(c, 230, 1560, 1.0, t); diya(c, 850, 1560, 1.0, t); crow(c, 860, 1330, .9, t, max(0, math.sin(t * 5)) * prog(t, a + 1, .5))
    num(c, "PITRU PAKSH", 540, 520, 110, "#ffd27a", 1., pop(t, WT("remedy", 0, "पितृ"), .3))
    k = prog(t, WT("remedy", 0, "ताकि"), 1.5); c.save(); c.push_group(); pret(c, 540, 1240, .4, t); c.pop_group_to_source(); c.paint_with_alpha(.7 * (1 - k)); c.restore(); glow(c, 540, 900, 300, "#ffffff", .3 * k * (1 - prog(t, WT("remedy", 0, "ताकि") + 1.5, 1)))
def s_end(c, t):
    a = S("end"); u = prog(t, a, F("end") - a); cam(c, lerp(1.0, 1.15, u), 540, 1000)
    grad(c, -300, 2300, [(0, "#120404"), (1, "#020101")]); glow(c, 540, 1050, 700, "#ff2a1a", .12)
    figure(c, "pishach", 540, 1950, 1.7, t, prog(t, a, 1.0), "#ff2a1a")
    title(c, "PART 3", 300, 110, "#d8d8d8", 1., pop(t, a + .1, .25)); title(c, "PISHACH", 490, 220, "#ff4a3a", 1., pop(t, a + .35, .3))
def s_card(c, t): cam(c, 1., 540, 900); grad(c, -300, 2300, [(0, "#0b0905"), (1, "#020201")]); pret(c, 540, 1700, .9, t, .5); dark(c, .55)


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]


# ------------------------------------------------------------------ English subtitles
HOT = {"pret.", "bhookh", "daana", "10", "pinddaan", "shraddh", "Bhookha,", "pyaasa…", "ghade", "sui", "yaad", "adhoori", "kriyakarm", "pitru", "paksh", "pishach.", "insaanon", "Follow"}
SPLIT = DATA["split"]
def captions_en():
    L = kit.ass_head()
    L = [x for x in L if not x.startswith("Style: Cap")] + []
    i = L.index("[Events]") - 1
    L.insert(i, "Style: En,Hind,84,&H00FFFFFF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1")
    L.insert(i, "Style: EnG,Hind,84,&H00F0C890,&H000000FF,&H00000000,&H96000000,1,1,0,0,100,100,0,0,1,7,3,5,60,60,0,1")
    def ev(a, b, st, tx, lay=1): L.append(f"Dialogue: {lay},{kit._at(a)},{kit._at(b)},{st},,0,0,0,,{tx}")
    ev(0, END, "Head", "ANDHERA FILES  •  BHOOT vs PISHACH vs JINN vs PRET", 0)
    ev(0, 2.6, "Hook", r"{\pos(540,330)\fs120\fad(0,200)}HAMESHA BHOOKHA", 3)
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
    for tx, st, y, dl, col in (("PART 3: PISHACH", "Card", 520, .2, r"\c&H004A5AFF&"), ("Follow karo, miss mat karna", "Card", 640, .45, r"\fs64"),
                               ("Us dost ko tag karo jo", "Card", 1500, .9, r"\fs64"), ("hamesha bhookha rehta hai", "Card", 1590, .9, r"\fs64")):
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
    if a[0] == "--cover": kit.cover(a[1], 1.5, [("BHOOT vs PRET", 330, 150, "&H00FFFFFF&"), ("vs PISHACH vs JINN", 490, 110, "&H002828E6&"), ("PART 2: PRET", 1840, 120, "&H0030C8FF&")]); sys.exit()
    captions_en()
    gh = [p for p in CUE["look"] if p[3]][0]; PIS = WT("end", 0, "पिशाच")
    ev = [(0, wind(TOTAL), .3), (0, boom(1.6, 42), .5), (WT("hook", 0, "एक दाना"), rumble(2.5), .8), (P("hook", 1), boom(2.6, 34), 1.0), (P("hook", 1), sting(), .4),
          (S("what"), leaves(2), .2), (CUE["why"][0][1], wind(5), .4), (WT("why", 0, "पिंडदान"), boom(2, 38), .6), (P("why", 1), wind(F("why") - P("why", 1) + 1), .6),
          (WT("look", 0, "घड़े"), boom(1.6, 40), .6), (WT("look", 0, "सुई"), sting(), .6), (gh[1] - .4, drone(gh[2] - gh[1] + 2.5), .8), (gh[1] - .2, rumble(gh[2] - gh[1] + .6), .9),
          (S("home"), insects(F("home") - S("home") + 1), 1.), (S("home") + 1, creak(), .6), (P("home", 1), heart(), .8), (P("home", 1) + .6, heart(), .8),
          (S("vs"), boom(1.6, 44), .5), (P("vs", 1), boom(1.6, 40), .6), (WT("vs", 1, "भूख"), rumble(2), .8),
          (S("remedy"), leaves(3), .3), (WT("remedy", 0, "ताकि"), rise(2), .4),
          (PIS, boom(3.0, 32), 1.1), (PIS, sting(), .5), (CUE["end"][1][1] - .2, rumble(CUE["end"][1][2] - CUE["end"][1][1] + .6), .9),
          (CUE["end"][2][1], rise(CUE["end"][2][2] - CUE["end"][2][1]), .5), (CUE["end"][2][2] + .05, sting(), 1.0), (END, boom(2., 38), .6)]
    kit.mix(ev, START["look"], hushes=(gh[1], PIS), seed=47); sys.exit(kit.render(a[0]))
