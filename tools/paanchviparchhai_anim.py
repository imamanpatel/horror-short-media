#!/usr/bin/env python3
"""Animated flat-drawn reel "पाँचवीं परछाई" (original story).
usage: python3 tools/paanchviparchhai_anim.py <out.mp4> | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import *
IDS, START, CUE, END, TOTAL = kit.setup("paanchviparchhai", {"hook": .3, "nana": .7, "match": .35, "count": .3, "fifth": .5, "out": .8, "light": .3, "nanasmile": .7, "mine": 1.7})
WHO = ["maa", "girl", "boy", "nana"]; PX = [165, 405, 665, 915]  # the family, left to right
SX = [330, 510, 705, 915]  # their shadows; the fifth one starts at the far left
BLOW = kit.q("nana", 0, .86); STRIKE = kit.q("match", 0, .55); DIE = kit.q("out", 0, .25); ON = kit.q("light", 0, .55); GAZE = kit.q("mine", 1, .15)


def flick(t): return 1 + .06 * math.sin(t * 13) + .05 * math.sin(t * 23.7 + 1)
def walls(c, lit=False):
    room(c, 1130, *(("#1a1526", "#3d2c34", "#2b1e28") if not lit else ("#8f8468", "#b5a67f", "#a3936e")), dado="#231826" if not lit else "#7d5a4a", boards="#2a1a16" if not lit else "#6b4836", trim="#120b12" if not lit else "#553a2e")
def flame(c, x, y, k, t):
    f = flick(t); glow(c, x, y, 420 * k * f, "#ffa640", .55); s = 5 * math.sin(t * 9)
    c.move_to(x - 22 * k, y + 20 * k); c.curve_to(x - 34 * k, y - 20 * k, x - 6 * k + s, y - 50 * k, x + s, y - 92 * k * f); c.curve_to(x + 10 * k + s, y - 50 * k, x + 34 * k, y - 20 * k, x + 22 * k, y + 20 * k); c.close_path(); fill(c, "#ffb13b")
    ell(c, x, y + 2 * k, 12 * k, 26 * k); fill(c, "#fff3c4")
def candle(c, x, y, k, t, lit=1.):
    rr(c, x - 70 * k, y + 210 * k, 140 * k, 26 * k, 12 * k); fill(c, "#b98b3a"); rr(c, x - 30 * k, y + 30 * k, 60 * k, 190 * k, 12 * k); fill(c, "#efe3c8"); rr(c, x - 30 * k, y + 30 * k, 20 * k, 190 * k, 10 * k); fill(c, "#c9b88f"); c.move_to(x, y + 32 * k); c.line_to(x, y + 4 * k); stroke(c, "#2a1a10", 6 * k)
    if lit: flame(c, x, y, k, t)
def family(c, t, eyes=(1, 1, 1, 1), look=(0, 0, 0, 0), mouth=("flat",) * 4, ks=.44, y=985, brow=.6, only=None):
    for i, w in enumerate(WHO):
        if only is None or i in only: bust(c, w, PX[i], y + (26 if w == "girl" else 0) + 2 * math.sin(t * 1.6 + i), ks * (.92 if w == "girl" else 1), eyes=eyes[i], look=look[i], mouth=mouth[i], t=t, brow=brow)
def shadows(c, t, a=.72, it=118, frozen=False, ky=585):
    f = 0 if frozen else 1
    for i, w in enumerate(WHO): shade(c, SX[i] + f * 4 * math.sin(t * 7 + i), ky + (14 if w == "girl" else 0), .50 * (1 + f * .012 * math.sin(t * 11 + i)), w, "#0a0508", a)
    if it is not None: shade(c, it, ky - 60, .56, "it", "#050205", min(a + .12, .95), t=t)
def table(c, lit=False):
    c.rectangle(-300, 1352, 1800, 1300); fill(c, "#24130d" if not lit else "#5d3a26"); c.rectangle(-300, 1340, 1800, 34); fill(c, "#4a2a1a" if not lit else "#8a5a3c"); c.move_to(-300, 1500); c.line_to(1500, 1500); stroke(c, "#000000", 5, .25)
def gloom(c, t):  # the room in the dark: only just visible
    walls(c); family(c, 0, eyes=(0, 0, 0, 0)); table(c); dark(c, .86, "#04060c")
def nums(c, pts, y=300):  # pts: (time, x, text, colour)
    return [(lambda t, p=p: num(c, p[2], p[1], p[4] if len(p) > 4 else y, 120, p[3], k=max(pop(t, p[0]), .01)) if t >= p[0] else None) for p in pts]


def s_hook(c, t):
    H5 = kit.q("hook", 1, .60); cam(c, lerp(1.0, 1.07, t / 6), 540, 760); walls(c); glow(c, 540, 1150, 1150, "#ff9a3c", .62 * flick(t)); shadows(c, t)
    family(c, t, look=(8, 4, -4, -8)); table(c); candle(c, 540, 1130, .9, t)
    for i, x in enumerate([SX[0], SX[1], SX[2], SX[3], 118]):
        s = H5 + i * .2
        if t > s: num(c, str(i + 1), x, 395 if i < 4 else 335, 96 if i < 4 else 140, "#ffffff" if i < 4 else "#ff3b30", k=pop(t, s))


def eyepair(c, x, y, k, look=0., ghost=False, specs=False, a=1.):
    for s in (-1, 1):
        if ghost: glow(c, x + s * 60 * k, y, 110 * k, "#f3f0c0", .6 * a)
        ell(c, x + s * 60 * k, y, 36 * k, 28 * k * a); fill(c, "#f8f3e2"); r = 6 if ghost else 13; ell(c, x + s * 60 * k + look * k, y, r * k, r * k * a); fill(c, "#0a0605")
        if specs: ell(c, x + s * 60 * k, y, 48 * k, 44 * k); stroke(c, "#8a6d2c", 5 * k)
def s_nana(c, t):
    a = START["nana"]; m = CUE["nana"][2]; e = CUE["nana"][-1]
    if t < BLOW:
        cam(c, lerp(1.0, 1.08, prog(t, a, 2)), 540, 800); walls(c); glow(c, 420, 1100, 1000, "#ff9a3c", .6 * flick(t)); shade(c, 820, 470, .95, "nana", "#0a0508", .7)
        bl = prog(t, BLOW - .5, .3); bust(c, "nana", 620, 790, 1.12, eyes=1.1, look=-10, lookv=6, mouth="open" if bl > .4 else "flat", t=t, brow=1)
        candle(c, 265, 1010, 1.15, t + 40 * bl * math.sin(t * 31))
        return
    cam(c, lerp(1.0, 1.10, prog(t, BLOW, 7)), 540, 820); gloom(c, t)
    if t < BLOW + .9:
        for i in range(5): u = (t - BLOW) / .9; c.move_to(265, 1010); c.curve_to(240 + 30 * math.sin(i + u * 4), 900 - 80 * u, 300, 820 - 120 * u, 270 + 18 * i, 700 - 160 * u); stroke(c, "#8d8a96", 5, .22 * (1 - u))
    for i, w in enumerate(WHO):
        s = BLOW + .35 + .18 * i; o = prog(t, s, .15) * (0 if (t + i * .7) % 3.1 < .11 else 1)
        if o > 0: eyepair(c, PX[i], 991 + (26 if w == "girl" else 0), .52 if w != "girl" else .48, look=9 * math.sin(t * 1.9 + i), specs=w == "nana", a=o)
    g = prog(t, kit.q("nana", len(CUE["nana"]) - 1, .55), .3)  # a fifth pair opens above them
    if g > 0: eyepair(c, 540, 600, 1.25, ghost=True, a=g)


def s_match(c, t):
    a = START["match"]; on = t > STRIKE; c.rectangle(-300, -300, 1800, 2600); fill(c, "#07060a"); cam(c, 1 + .06 * prog(t, a, 2), 540, 800)
    x = 560 if on else lerp(330, 560, prog(t, a + .1, STRIKE - a - .1)); y = 820 - (0 if not on else 40 * prog(t, STRIKE, .3))
    if on: k = pop(t, STRIKE, .25); glow(c, x, y - 10, 900 * min(k, 1.1), "#ff9a3c", .5 * flick(t))
    c.save(); c.translate(0, 0); rr(c, 250, 1010, 420, 150, 14); fill(c, "#7a1f24"); c.rectangle(262, 1012, 396, 26); fill(c, "#2a1512"); deva(c, "दियासलाई", 460, 1112, 58, "#f0d9a0", "center"); c.restore()
    c.set_line_cap(R); c.move_to(x + 190, y + 210); c.line_to(x, y); stroke(c, "#d9b98a", 14); ell(c, x, y, 15, 18); fill(c, "#8a1f1a" if not on else "#2a1512")
    if on: flame(c, x, y - 14, 1.25 * min(pop(t, STRIKE, .25), 1.15), t)
    arm(c, [(1180, 1500), (1010, 1300), (x + 260, y + 280)], "#d9cfb4", 150, "#94603a", 96, .6); ell(c, x + 222, y + 244, 66, 58); fill(c, "#a06a42"); c.move_to(x + 240, y + 232); c.line_to(x + 168, y + 176); stroke(c, "#a06a42", 34); c.move_to(x + 250, y + 268); c.line_to(x + 176, y + 214); stroke(c, "#8f5c38", 30)


def s_count(c, t):
    a = START["count"]; n = [CUE["count"][i][1] for i in range(4)]; cam(c, lerp(1.06, 1.16, prog(t, a, 6)), 620, 620); walls(c); glow(c, 700, 1150, 1150, "#ff9a3c", .60 * flick(t)); shadows(c, 0, frozen=True, it=lerp(60, 118, prog(t, n[3] + .6, 1.2)))
    family(c, 0, look=(0, 0, 0, 0)); table(c)
    for i, x in enumerate(SX):
        if t > n[i]: num(c, str(i + 1), x, 395, 112, "#ffffff", k=pop(t, n[i]))


def s_fifth(c, t):
    a = START["fifth"]; p = prog(t, a + .5, CUE["fifth"][-1][2] - a); x = lerp(118, 800, p)
    cam(c, lerp(1.12, 1.42, p), lerp(300, 820, p), 600); walls(c); glow(c, 700, 1150, 1150, "#ff9a3c", .58 * flick(t)); shadows(c, 0, frozen=True, it=None); shade(c, x, 505, lerp(.58, .72, p), "it", "#020102", .93, t=t * 1.6)
    family(c, 0, look=(6, 6, 6, -10), brow=1.2); table(c)


def s_out(c, t):
    a = START["out"]; c.rectangle(-300, -300, 1800, 2600); fill(c, "#07060a"); cam(c, 1 + .05 * prog(t, a, 4), 540, 800)
    k = 1 - prog(t, DIE - .2, .35); x, y = 560, 780
    if k > .02:
        glow(c, x, y, 900 * k, "#ff9a3c", .5 * flick(t)); c.set_line_cap(R); c.move_to(x + 190, y + 210); c.line_to(x, y); stroke(c, "#d9b98a", 14); c.move_to(x + 70, y + 78); c.line_to(x, y); stroke(c, "#1a0f0a", 14); flame(c, x + 40, y + 34, 1.1 * k, t * 1.4)
        arm(c, [(1180, 1500), (1010, 1300), (x + 260, y + 280)], "#d9cfb4", 150, "#94603a", 96, .6); ell(c, x + 222, y + 244, 66, 58); fill(c, "#a06a42"); c.move_to(x + 240, y + 232); c.line_to(x + 168, y + 176); stroke(c, "#a06a42", 34)
    else:
        u = t - DIE; eyepair(c, 700, 860, .95, look=-10, specs=True, a=1 if u % 1.9 > .12 else 0)
        n = prog(t, kit.q("out", 1, .42), .9); r = lerp(170, 330, n)  # something leans in next to him
        if n > 0: eyepair(c, r, 740, 1.05, ghost=True, a=n, look=3)
        br = math.sin(clamp((t - CUE["out"][-1][1]) / 2) * math.pi)
        for i in range(6): ell(c, 470 + i * 34, 900 + 16 * math.sin(i * 2 + t * 2), 60, 34); fill(c, "#aab4c4", .10 * br)


def bulb(c, t, on=True, x=540):
    c.save(); c.translate(x, -40); c.rotate(.05 * math.sin(t * 1.6)); c.move_to(0, 0); c.line_to(0, 210); stroke(c, "#15100c", 8); rr(c, -22, 200, 44, 46, 8); fill(c, "#15100c"); 
    if on: glow(c, 0, 290, 520, "#fff0b8", .75)
    ell(c, 0, 290, 46, 52); fill(c, "#fff7d8" if on else "#50484a"); c.restore()
LIT = [(0, 150, "maa"), (1, 395, "girl"), (2, 640, "boy"), (2, 775, "nana")]  # four shadows... none of them behind Nana
def lit_shadows(c, t, a=.40, it_k=.40, it_y=520):
    for i, x, w in LIT: shade(c, x, 610 if x != 775 else 570, .48 if x != 775 else .53, w, "#2a1a12", a, t=t * .3)
def s_light(c, t):
    a = START["light"]
    if t < ON: c.rectangle(0, 0, W, H); fill(c, "#07060a"); fl = t > ON - .28 and int(t * 22) % 2; cam(c, 1, 540, 760); bulb(c, t, fl); return
    n = CUE["light"][1]; cam(c, lerp(1.0, 1.05, prog(t, ON, 5)), 540, 760); walls(c, True); glow(c, 540, 260, 1300, "#fff3c0", .40); lit_shadows(c, t); bulb(c, t)
    h = prog(t, CUE["light"][-1][1], .3); family(c, t, mouth=("smile" if h > .4 else "flat", "flat", "flat", "smile"), look=(6, 0, 8, 0), brow=0, eyes=(1, 1, 1, 1)); table(c, True); candle(c, 540, 1130, .9, t, 0)
    for i, (_, x, _w) in enumerate(LIT):
        s = n[1] + .45 + i * .3
        if t > s: num(c, str(i + 1), x, 395, 100, "#ffffff", k=pop(t, s))
def s_nanasmile(c, t):
    a = START["nanasmile"]; k = prog(t, a + .6, 3.6); z = lerp(1.35, 1.75, k); cam(c, z, 915, 860, dx=lerp(-170, -340, k)); walls(c, True); glow(c, 540, 260, 1300, "#fff3c0", .36); lit_shadows(c, t)
    g = prog(t, kit.q("nanasmile", 1, .62), .5); family(c, t, mouth=("smile", "flat", "flat", "smile"), look=(0, 0, 0, 0), brow=0, only=(0, 1, 2)); bust(c, "nana", PX[3], 985, .44, mouth="smile", ghost=True if g > .5 else False, t=t, eyes=1.05); table(c, True)
    if g > 0: dark(c, .34 * g, "#1a0508")
def s_mine(c, t):
    a = START["mine"]; g = prog(t, GAZE, 1.3); e = prog(t, CUE["mine"][-1][2] - .1, .9)
    cam(c, lerp(1.0, 1.10, prog(t, a, 4)), 540, 700); walls(c, True); dark(c, .30 + .25 * e, "#140a10"); glow(c, 300, 260, 1000, "#fff3c0", .22)
    shade(c, 430, 560, .78, "boy", "#140a08", .62); shade(c, lerp(600, 735, g), lerp(560, 430, g), lerp(.78, 1.02, g), "it" if g > .35 else "nana", "#050203", .62 + .32 * g, t=t * 1.5)
    if e > 0:
        for s in (-1, 1): glow(c, 735 + s * 52, 385, 70, "#f3f0c0", .7 * e); ell(c, 735 + s * 52, 385, 26, 22 * e); fill(c, "#f8f3e2"); ell(c, 735 + s * 52, 385, 6, 7 * e); fill(c, "#000000")
    bust(c, "boy", 330, 1085, .88, look=lerp(0, 22, g), lookv=-9 * g, eyes=1 + .2 * g, mouth="flat" if e < .3 else "open", brow=1.1)


def s_card(c, t):
    grad(c, 0, H, [(0, "#070509"), (.5, "#1c1210"), (1, "#040305")]); c.save(); c.translate(540, 1010); c.scale(.8, .8); c.translate(-540, -760); glow(c, 540, 900, 700, "#ff9a3c", .5 * flick(t))
    shade(c, 400, 640, .5, "boy", "#000000", .8); shade(c, 690, 580, .6, "it", "#000000", .9, t=t); candle(c, 540, 960, .95, t); c.restore(); c.rectangle(0, 1290, W, 700); fill(c, "#050305", .92)


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
if __name__ == "__main__":
    if sys.argv[1] == "--times": print({i: (round(START[i], 1), [(p[0], round(p[1], 1)) for p in CUE[i]]) for i in IDS}, END); sys.exit()
    if sys.argv[1] == "--stills": kit.stills(sys.argv[2], sys.argv[3:]); sys.exit()
    if sys.argv[1] == "--cover": kit.cover(sys.argv[2], kit.q("hook", 1, .9), [("4 लोग…", 1410, 190, "&H00FFFFFF&"), ("5 परछाइयाँ?", 1580, 200, "&H002828E6&")]); sys.exit()
    kit.captions([("4 लोग…", 185), ("5 परछाइयाँ?", 330)], {"चार", "पाँच", "पाँचवीं…", "मोमबत्ती", "स्थिर", "साँस", "बिजली", "परछाई", "दो"},
        [("पाँचवीं परछाई", "Hook", 330, .15, ""), ("दूसरी परछाई", "Card", 510, .35, ""), ("किसकी थी?", "Card", 615, .35, ""), ("नाना की… या? कमेंट करो", "Card", 1500, .9, r"\c&H0030C8FF&")], hook_end=2.3)
    L = CUE["nana"]; ev = [(0, boom(), .6), (kit.q("hook", 1, .62), boom(1.6, 40), .5), (BLOW, cloth(.5), .8), (kit.q("nana", len(L) - 1, .55), sting(), .55), (STRIKE - .25, cloth(.3), .9), (STRIKE, cloth(.8), .9), (START["fifth"] + .5, boom(2.2, 38), .6),
        (CUE["fifth"][-1][2] - .3, boom(1.8, 42), .6), (DIE, cloth(.4), .6), (CUE["out"][-1][2] - .1, cloth(1.6), .7), (ON - .25, tick(900), .5), (ON, tick(1200), .8), (kit.q("nanasmile", len(CUE["nanasmile"]) - 1, .6), boom(1.8, 40), .8), (GAZE + .2, boom(1.6, 40), .6), (CUE["mine"][-1][2], sting(), 1.05), (END, boom(2.2, 36), 1.)]
    for i in range(4): ev.append((CUE["count"][i][1], tick(500), .5)); ev.append((CUE["light"][1][1] + .45 + i * .3, tick(700), .35))
    kit.mix(ev, START["nanasmile"], hushes=(STRIKE, GAZE), seed=31); sys.exit(kit.render(sys.argv[1]))
