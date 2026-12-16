#!/usr/bin/env python3
"""Animated flat-drawn reel "चौथी मंज़िल" (original story).
usage: python3 tools/chauthimanzil_anim.py <out.mp4> | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import *
IDS, START, CUE, END, TOTAL = kit.setup("chauthimanzil", {"hook": .4, "guard": .3, "stop": .7, "open": .4, "call": .5, "phone": .5, "back": .7, "seven": .4, "window": .5, "end": 2.6})
HALT = kit.q("stop", 1, .38); HQ = kit.q("hook", 0, .5); PH = kit.q("phone", 0, .55); OPENS = kit.q("open", 0, .25); SHUT = CUE["back"][1][1]; GLARE = kit.q("back", len(CUE["back"]) - 1, .35)
MSG = kit.q("phone", 0, .80); N = [p[1] for p in CUE["window"][-3:]]; FOUR = CUE["end"][-1][2] + .15; SEE = FOUR + .75


def talking(sc, t): return any(p[3] and p[1] < t < p[2] for p in CUE[sc])
def button(c, x, y, r, s, lit=0., col="#ffb13b"):
    ell(c, x, y + 6, r + 8, r + 8); fill(c, "#000000", .35); ell(c, x, y, r + 8, r + 8); fill(c, "#6d7680"); ell(c, x, y, r, r); fill(c, "#2b3138")
    if lit: glow(c, x, y, r * 2.4, col, .55 * lit)
    ell(c, x, y, r - 4, r - 4); stroke(c, col if lit else "#8b96a1", 6); c.select_font_face("Hind"); c.set_font_size(r * 1.15); e = c.text_extents(s); c.move_to(x - e[2] / 2 - e[0], y - e[1] / 2); c.text_path(s); fill(c, "#ffe3ad" if lit else "#e8edf2")
def steel(c, y0=-300, y1=2300, x0=-300, x1=1380):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for o, col in ((0, "#39424c"), (.25, "#6b7783"), (.5, "#4c5762"), (.75, "#75818d"), (1, "#39424c")): g.add_color_stop_rgb(o, *rgb(col))
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(g); c.fill()
def display(c, x, y, s, t, k=1., bad=False):
    c.save(); c.translate(x, y); c.scale(k, k); rr(c, -110, -70, 220, 140, 16); fill(c, "#0a0c0f"); rr(c, -110, -70, 220, 140, 16); stroke(c, "#8b96a1", 6)
    if not bad or int(t * 9) % 3: glow(c, 0, 0, 150, "#ff3b30", .45); c.select_font_face("Hind"); c.set_font_size(130); e = c.text_extents(s); c.move_to(-e[2] / 2 - e[0], -e[1] / 2); c.text_path(s); fill(c, "#ff4a3c")
    c.restore()
def home(c, t, smile="smile", talk=False, ghost=False, eyes=1., beckon=0., maa=True):
    """His flat, seen from the lift. Exactly the same drawing both times: that is the point."""
    grad(c, 200, 1150, [(0, "#b9853e"), (.6, "#d9a65a"), (1, "#b07a38")]); grad(c, 1150, 1700, [(0, "#8a4f2c"), (1, "#4d2916")]); c.rectangle(-300, 1136, 1800, 20); fill(c, "#6b3c1e"); glow(c, 540, 430, 800, "#fff0b8", .6)
    c.move_to(540, 100); c.line_to(540, 330); stroke(c, "#4a2c16", 8); poly(c, [(470, 400), (610, 400), (575, 325), (505, 325)]); fill(c, "#c2412d"); ell(c, 540, 404, 60, 18); fill(c, "#fff7d8")
    rr(c, 250, 440, 130, 160, 8); fill(c, "#6b3c1e"); rr(c, 264, 454, 102, 132, 4); fill(c, "#efe3c8"); ell(c, 315, 505, 22, 26); fill(c, "#8a5535"); c.move_to(280, 586); c.curve_to(284, 530, 346, 530, 350, 586); fill(c, "#3f6d8c")
    ell(c, 770, 520, 66, 66); fill(c, "#6b3c1e"); ell(c, 770, 520, 54, 54); fill(c, "#f4ecd6"); c.move_to(770, 520); c.line_to(770, 480); c.move_to(770, 520); c.line_to(796, 534); stroke(c, "#2a180c", 7)
    if maa:
        bust(c, "maa", 540, 735, .74, mouth="talk" if talk else smile, ghost=ghost, eyes=eyes, t=t, brow=0)
        if beckon: hand(c, 772, 850 - 8 * math.sin(t * 5), .62 * beckon, rot=.22 * math.sin(t * 5), skin="#93a69a" if ghost else "#9b6240", flip=-1)
    rr(c, 170, 1040, 740, 44, 14); fill(c, "#6b3c1e"); c.rectangle(230, 1084, 36, 260); c.rectangle(814, 1084, 36, 260); fill(c, "#55300f")
    for x, col in ((330, "#d9542b"), (540, "#e8b93a"), (750, "#5f9a3d")):
        ell(c, x, 1036, 78, 20); fill(c, "#cfd6dc"); ell(c, x, 1028, 60, 22); fill(c, col)
        for i in range(2): u = (t * .5 + i * .5 + x) % 1; c.move_to(x - 12 + i * 24, 1000 - 60 * u); c.curve_to(x - 28 + i * 24, 980 - 60 * u, x + 6 + i * 24, 960 - 60 * u, x - 10 + i * 24, 936 - 60 * u); stroke(c, "#ffffff", 6, .3 * (1 - u))
def lift(c, t, o, inside, s, bad=False, lamp=1.):
    """Inside the lift, looking at its doors. o = how far they are open."""
    steel(c); dx0, dx1, y0, y1 = 170, 910, 330, 1400; c.save(); c.rectangle(dx0, y0, dx1 - dx0, y1 - y0); c.clip(); fill(c, "#000000"); c.rectangle(dx0, y0, dx1 - dx0, y1 - y0); fill(c, "#05070a"); inside() if o > 0 else None
    for sgn in (-1, 1):
        w = 370; x = (dx0 if sgn < 0 else 540) + sgn * w * o; g = cairo.LinearGradient(x, 0, x + w, 0)
        for q_, col in ((0, "#5d6873"), (.5, "#98a4af"), (1, "#56616c")): g.add_color_stop_rgb(q_, *rgb(col))
        c.rectangle(x, y0, w, y1 - y0); c.set_source(g); c.fill(); c.rectangle(x, y0, w, y1 - y0); stroke(c, "#2f3840", 6)
        for i in range(1, 4): c.move_to(x + w * i / 4, y0); c.line_to(x + w * i / 4, y1); stroke(c, "#4a545e", 3, .5)
    c.restore(); c.rectangle(dx0, y0, dx1 - dx0, y1 - y0); stroke(c, "#262d34", 18); display(c, 540, 225, s, t, .95, bad)
    c.rectangle(-300, 1410, 1800, 900); fill(c, "#1b1f24"); c.rectangle(-300, 1400, 1800, 14); fill(c, "#0e1114")
    if lamp < 1: dark(c, .62 * (1 - lamp), "#05070c")


def s_hook(c, t):
    h = CUE["hook"]; cam(c, lerp(1.0, 1.13, t / 4.5), 540, 800); steel(c); rr(c, 250, 470, 580, 900, 40); fill(c, "#20262c"); rr(c, 266, 486, 548, 868, 34); stroke(c, "#8b96a1", 5)
    for i, s in enumerate(["7", "6", "5", "", "3", "2", "1"]):
        x, y = [(400, 590), (680, 590), (400, 790), (680, 790), (400, 990), (680, 990), (540, 1190)][i]
        if s: button(c, x, y, 72, s, lit=1. if s in "35" else 0)
        else:
            p = .5 + .5 * math.sin(t * 6); rr(c, x - 76, y - 76, 152, 152, 18); fill(c, "#59636d"); rr(c, x - 76, y - 76, 152, 152, 18); stroke(c, "#ff3b30", 10, .4 + .6 * p); glow(c, x, y, 220, "#ff3b30", .35 * p)
            for sx in (-1, 1):
                for sy in (-1, 1): ell(c, x + sx * 56, y + sy * 56, 9, 9); fill(c, "#2b3138")
            if t > HQ: num(c, "?", x, y, 130 * pop(t, HQ) + 1, "#ff3b30")
def s_guard(c, t):
    a = START["guard"]; cam(c, lerp(1.0, 1.12, prog(t, a, 7)), 560, 800); room(c, 1480, "#0f1714", "#26352f", "#1b2723", dado="#3b2b25", boards="#24262a", trim="#0a0e0d")
    c.save(); c.translate(130, 420); c.scale(.46, .46); c.rectangle(-60, -140, 760, 1640); fill(c, "#2a3138"); c.rectangle(0, 0, 318, 1480); fill(c, "#77838e"); c.rectangle(322, 0, 318, 1480); fill(c, "#818d98"); c.restore(); display(c, 277, 330, "3" if (t - a) % 2.4 < 1.2 else "5", t, .62)
    glow(c, 700, 1380, 900, "#ffe9a8", .55); bust(c, "guard", 690, 800, 1.16, mouth="talk" if talking("guard", t) else "flat", eyes=1.05, look=-6, t=t, brow=.4)
    c.save(); c.translate(720, 1310); c.rotate(-.1); rr(c, -42, 0, 84, 240, 16); fill(c, "#b9232b"); rr(c, -56, -50, 112, 60, 14); fill(c, "#d8dde2"); glow(c, 0, -60, 260, "#fff6cf", .9); c.restore(); ell(c, 720, 1430, 76, 60); fill(c, "#7d4b2d")
def s_stop(c, t):
    a = START["stop"]; h = t > HALT; sh = 14 * math.exp(-(t - HALT) * 5) * math.sin(t * 60) if h else 1.2 * math.sin(t * 30); n = (t - a) / (HALT - a) * 3; s = "--" if h else str(min(1 + int(n), 3))
    lamp = 1. if not h else (.25 if (t - HALT) % .9 < .12 or .0 < t - HALT < .25 else .85); cam(c, lerp(1.0, 1.10, prog(t, a, 6)), 540, 740, dy=sh); lift(c, t, 0, lambda: None, s, h, lamp); back(c, 540, 1060, .86)
def s_open(c, t):
    a = START["open"]; o = prog(t, OPENS - .3, .9); cam(c, lerp(1.0, 1.12, prog(t, a, 6)), 540, 780); lift(c, t, o, lambda: home(c, t), "--", True, .9); glow(c, 540, 900, 900, "#ffcf7a", .12 * o); back(c, 540, 1180, .80)
def s_call(c, t): a = START["call"]; cam(c, lerp(1.35, 1.52, prog(t, a, 4)), 540, 760); lift(c, t, 1, lambda: home(c, t, talk=talking("call", t), beckon=1, eyes=1.12), "--", True)
def s_phone(c, t):
    a = START["phone"]
    if t < PH:  # one foot over the sill
        cam(c, lerp(1.85, 2.0, prog(t, a, 2)), 540, 1500, dy=-330); lift(c, t, 1, lambda: home(c, t, maa=True), "--", True); c.rectangle(170, 1395, 740, 16); fill(c, "#ffd24d"); p = prog(t, a, .5)
        for x, y in ((650, 1500), (430, lerp(1500, 1330, p))): c.rectangle(x - 52, y - 1300, 104, 1240); fill(c, "#2b3d5c"); rr(c, x - 60, y - 80, 120, 140, 40); fill(c, "#e8e4da"); c.rectangle(x - 60, y + 26, 120, 30); fill(c, "#b9232b")
        return
    cam(c, lerp(1.0, 1.06, prog(t, a, 8)), 540, 800); lift(c, t, 1, lambda: home(c, t), "--", True); dark(c, .55, "#05070c"); y = lerp(2100, 820, prog(t, PH, .4)); v = 5 * math.sin(t * 70) if 0 < t - MSG < .5 else 0
    c.save(); c.translate(540 + v, y); rr(c, -262, -490, 524, 1000, 60); fill(c, "#0b0d10"); rr(c, -238, -466, 476, 952, 44); fill(c, "#10241f"); rr(c, -238, -466, 476, 130, 44); fill(c, "#1b6b57"); c.rectangle(-238, -400, 476, 70); fill(c, "#1b6b57"); ell(c, -170, -392, 40, 40); fill(c, "#f0d9a0"); ell(c, -170, -398, 18, 20); fill(c, "#9b6240"); c.move_to(-202, -362); c.curve_to(-196, -384, -144, -384, -138, -362); fill(c, "#a7324a")
    tx = lambda s, x, yy, z, col: deva(c, s, x, yy, z, col)
    tx("माँ", -112, -376, 50, "#ffffff"); k = pop(t, MSG - .15, .25)
    if k > 0: c.save(); c.translate(-214, -260); c.scale(k, k); rr(c, 0, 0, 410, 250, 26); fill(c, "#f4f7f2"); tx("कहाँ रह गया", 28, 76, 56, "#15201c"); tx("खाना ठंडा", 28, 148, 56, "#15201c"); tx("हो रहा है।", 28, 218, 56, "#15201c"); c.restore()
    c.restore(); hy = y + 330
    for i in range(4): rr(c, 752, hy - 330 + i * 92, 92, 74, 36); fill(c, "#a8703f")
    c.move_to(230, hy + 900); c.curve_to(150, hy + 300, 190, hy + 40, 258, hy - 190); c.curve_to(300, hy - 260, 372, hy - 220, 340, hy - 120); c.curve_to(310, hy + 60, 420, hy + 260, 820, hy + 250); c.line_to(900, hy + 900); c.close_path(); fill(c, "#a8703f")
def s_back(c, t):
    a = START["back"]; o = 1 - .90 * prog(t, SHUT, 1.5) - .10 * prog(t, GLARE + 1.3, .25); g = prog(t, GLARE, .15); cam(c, lerp(1.0, 1.55, prog(t, SHUT, 3.2)), 540, 740); lift(c, t, max(o, 0), lambda: home(c, t, ghost=g > .5, eyes=1.1 if g < .5 else 1.2), "--", True, .8); back(c, 540, lerp(1060, 1500, prog(t, a + .1, 1.2)), .90) if t < SHUT + .6 else None
def s_seven(c, t):
    a = START["seven"]; o = prog(t, a + .35, .7); cam(c, lerp(1.0, 1.16, prog(t, a, 6)), 540, 780); lift(c, t, o, lambda: home(c, t), "7"); glow(c, 540, 900, 900, "#ffcf7a", .14 * o); back(c, 540, lerp(1180, 1240, prog(t, a, 3)), .80)
FY = [1235, 965, 695, 425, 155]
def facade(c, t, four=0., see=0.):
    grad(c, -300, 1500, [(0, "#0b1126"), (1, "#24324f")]); ell(c, 985, 120, 60, 60); fill(c, "#e9ecdf"); glow(c, 985, 120, 260, "#bcd2ff", .5)
    c.rectangle(110, -400, 860, 1790); fill(c, "#5b5566"); c.rectangle(110, -400, 70, 1790); fill(c, "#474254"); grad(c, 1390, 2400, [(0, "#2b2f38"), (1, "#0a0b0e")])
    for i, y in enumerate(FY + [-115]):
        c.rectangle(90, y + 118, 900, 22); fill(c, "#3a3546")
        for x in (270, 810) if i != 3 else (270, 810):
            rr(c, x - 92, y - 92, 184, 184, 6); fill(c, "#332e3d"); rr(c, x - 78, y - 78, 156, 156, 4); fill(c, "#141a2a" if (i + (x > 500)) % 3 else "#57512f"); c.rectangle(x - 4, y - 78, 8, 156); fill(c, "#332e3d")
        rr(c, 540 - 122, y - 104, 244, 208, 6); fill(c, "#332e3d"); rr(c, 540 - 106, y - 90, 212, 180, 4); fill(c, "#141a2a" if i != 3 else "#f0c56a")
        if i == 3:
            c.save(); c.rectangle(540 - 106, y - 90, 212, 180); c.clip(); glow(c, 540, y - 60, 220, "#fff0b8", .7)
            if see > 0: bust(c, "maa", lerp(690, 598, see), y + 6, .34, ghost=True, mouth="smile", eyes=1.1, t=t)
            bust(c, "boy", 500, y + 26, .34, lookv=10, eyes=1.05, mouth="flat" if see < .5 else "open", brow=1.); c.restore()
        else: c.rectangle(536, y - 90, 8, 180); fill(c, "#332e3d")
    for x in (150, 930): rr(c, x - 90, 1330, 180, 80, 30); fill(c, "#122218")
def s_window(c, t):
    a = START["window"]
    if t < N[0] - .25:
        cam(c, lerp(1.0, 1.15, prog(t, a, 4)), 540, 700); room(c, 1420, "#7a5526", "#b5823c", "#8f6229", boards="#5a331c", trim="#4a2a12"); x, y, w, h = 230, 280, 620, 780; c.rectangle(x - 40, y - 40, w + 80, h + 80); fill(c, "#4a2a12"); c.save(); c.rectangle(x, y, w, h); c.clip(); grad(c, y, y + h, [(0, "#0b1126"), (1, "#2b3c60")])
        for i in range(9): bx = x - 40 + i * 84; bh = 180 + (i * 97) % 260; c.rectangle(bx, y + h - bh, 76, bh); fill(c, "#141a2c"); [(c.rectangle(bx + 12 + (j % 3) * 20, y + h - bh + 20 + (j // 3) * 40, 11, 16), fill(c, "#f0c56a" if (i * 7 + j) % 4 == 0 else "#232c44")) for j in range(9)]
        c.restore(); c.rectangle(536, y, 8, h); fill(c, "#4a2a12"); back(c, 540, lerp(1420, 1130, prog(t, a, 1.1)), .82); return
    i = sum(t >= x - .1 for x in N); z = lerp(1.25, 1.05, prog(t, N[0] - .25, 2.5)); cam(c, z, 540, lerp(1000, 800, prog(t, N[0] - .25, 2.5))); facade(c, t)
    for j in range(3):
        if t > N[j] - .05: num(c, str(j + 1), 540, FY[j], 150, "#ffffff", k=pop(t, N[j] - .05))
def s_end(c, t):
    a = START["end"]; e = prog(t, SEE, .7); z = lerp(1.05, 2.5, prog(t, SEE - .5, 2.2)); cam(c, z, 540, lerp(800, 360, prog(t, SEE - .5, 2.2))); facade(c, t, see=e)
    for j in range(3): num(c, str(j + 1), 540, FY[j], 150, "#ffffff")
    if t > FOUR: num(c, "4", 722, FY[3], 125, "#ff3b30", k=pop(t, FOUR))
def s_card(c, t):
    grad(c, 0, H, [(0, "#050709"), (.5, "#1c232b"), (1, "#040305")]); c.save(); c.translate(540, 1050)
    for i, s in enumerate(["5", "", "3"]):
        y = -230 + i * 230
        if s: button(c, 0, y, 84, s, 1)
        else: p = .5 + .5 * math.sin(t * 5); rr(c, -84, y - 84, 168, 168, 18); fill(c, "#59636d"); rr(c, -84, y - 84, 168, 168, 18); stroke(c, "#ff3b30", 10, .4 + .6 * p)
    c.restore()


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def ping(f=880): x = T(1.2); return audio_fx.reverb(np.sin(2 * np.pi * f * x) * np.exp(-x / .25) * .7, 1., .4, .2)
def hum(d): x = T(d); return (np.sin(2 * np.pi * 58 * x) + .5 * np.sin(2 * np.pi * 116 * x) + .18 * band(noise(x), 100, 700)) * np.minimum(1, np.minimum(x / .3, (d - x) / .2)) * .5
def slide(): x = T(.9); return band(noise(x), 200, 2200) * np.sin(np.pi * x / .9) * .8
if __name__ == "__main__":
    import numpy as np, audio_fx
    if sys.argv[1] == "--times": print({i: (round(START[i], 1), [(p[0], round(p[1], 1)) for p in CUE[i]]) for i in IDS}, END); sys.exit()
    if sys.argv[1] == "--stills": kit.stills(sys.argv[2], sys.argv[3:]); sys.exit()
    if sys.argv[1] == "--cover": kit.cover(sys.argv[2], 1.2, [("4 का बटन", 1410, 190, "&H00FFFFFF&"), ("ग़ायब है!", 1580, 200, "&H002828E6&")]); sys.exit()
    kit.captions([("4 का बटन", 180), ("है ही नहीं?", 335)], {"चौथी", "बाहर", "मत", "सातवीं", "रुक", "घर", "माँ", "मैसेज", "तीन।", "बस…", "मुस्कुराती", "नीचे"},
        [("चौथी मंज़िल", "Hook", 330, .15, ""), ("अब वो किस मंज़िल", "Card", 490, .35, ""), ("पर है?", "Card", 590, .35, ""), ("कमेंट में बताओ", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=2.3)
    ev = [(0, boom(), .5), (.1, ping(), .4), (START["stop"], hum(HALT - START["stop"]), .5), (HALT, step(), 1.2), (HALT, boom(1.8, 40), .9), (OPENS - .3, ping(740), .5), (OPENS - .3, slide(), .5), (MSG - .15, ping(1320), .6), (MSG, ping(1760), .45), (SHUT, slide(), .6), (GLARE, sting(), .8),
          (START["seven"] + .25, ping(), .5), (START["seven"] + .35, slide(), .5), (FOUR, boom(2.2, 38), 1.), (SEE + .2, sting(), 1.), (END, boom(2.2, 36), 1.)]
    for x in N: ev.append((x, tick(520), .6))
    kit.mix(ev, START["back"], hushes=(HALT, FOUR), seed=37); sys.exit(kit.render(sys.argv[1]))
