#!/usr/bin/env python3
"""Animated flat-drawn reel "उसे जगाना मत" (original story: night train, time loop).
usage: python3 tools/jagaanamat_anim.py <out.mp4> | --times | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import *
CAST["boy"] = ("#a8703f", "#64391c", "#17100d", "#b5482a", "#7a2a16")  # rust sweater: he is on a winter train
CAST["papa"] = ("#8d5732", "#532f18", "#3a3634", "#1c2130", "#f0ede4")  # the TT: black coat, white collar
IDS, START, CUE, END, TOTAL = kit.setup("jagaanamat", {"hook": .35, "tt": .35, "alone": .2, "breath": .5, "stop": .6, "watch": .5, "lift": .25, "me": .8, "open": .5, "stuck": .4, "end": 1.1})
P = lambda s, i: CUE[s][i][1]
SHH = P("tt", 2); HALT = kit.q("stop", 0, .62); TURN = kit.q("stop", 2, .42); DROP = kit.q("watch", 0, .25); MINE = kit.q("watch", 1, .45)
PULL = START["lift"] + .25; EYES = START["open"] + .25; WHITE = kit.q("open", 1, .30); COVER = kit.q("stuck", 1, .1); FROZE = P("stuck", 2); SIR = P("end", 1); LAST = P("end", 2)
BY = 1120  # top of the lower berth


def talking(sc, t): return any(p[3] and p[1] < t < p[2] for p in CUE[sc])
def sway(t, k=1.): return 5 * k * math.sin(t * 7.3) + 3 * k * math.sin(t * 11.9), 4 * k * math.sin(t * 14.5)
def spline(c, pts, start=True):
    if start: c.move_to(*pts[0])
    n = len(pts)
    for i in range(n - 1):
        a, b, d, e = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        c.curve_to(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, *d)
def watch(c, x, y, k, rot=0., t=0.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); rr(c, -34, -62, 68, 124, 14); fill(c, "#d0342c"); ell(c, 0, 0, 50, 50); fill(c, "#e6b84a"); ell(c, 0, 0, 41, 41); fill(c, "#f7f4e6")
    for i in range(12): a = i * math.pi / 6; c.move_to(33 * math.cos(a), 33 * math.sin(a)); c.line_to(38 * math.cos(a), 38 * math.sin(a))
    stroke(c, "#3a2a20", 4); c.move_to(0, 0); c.line_to(0, -29); c.move_to(0, 0); c.line_to(22, 0); stroke(c, "#17100d", 6); c.restore()
def night(c, t, x, y, w, h, v=1.):
    grad(c, y, y + h, [(0, "#0a1730"), (.7, "#1d3a57"), (1, "#152b3e")], x, x + w)
    for i in range(7): px = x + w - ((t * 130 * v + i * 170) % (w + 240)) + 60; ell(c, px, y + h * .80, 110, 60 + 26 * (i % 3)); fill(c, "#0a1a24")
    c.rectangle(x, y + h * .82, w, h * .2); fill(c, "#081319")
    if v: px = x + w - (t * 1500 % 2600); c.rectangle(px, y, 22, h); fill(c, "#050c12")
def coach(c, t, v=1., lamp=1.):
    grad(c, -300, 1400, [(0, "#24382f"), (.45, "#57786a"), (1, "#31483f")]); grad(c, 1330, 2300, [(0, "#1d2725"), (1, "#070a0a")])
    for x in (60, 1020): c.move_to(x, -300); c.line_to(x, 1330)
    c.move_to(-300, 860); c.line_to(1400, 860); stroke(c, "#1d2e27", 7, .7)
    rr(c, 190, 340, 700, 440, 44); fill(c, "#8fa39a"); rr(c, 210, 360, 660, 400, 32); fill(c, "#1a2622"); c.save(); rr(c, 222, 372, 636, 376, 26); c.clip(); night(c, t, 222, 372, 636, 376, v); c.restore()
    for y in (440, 520, 600, 680): c.rectangle(216, y, 648, 10)
    fill(c, "#93a69c")
    for x in (130, 950): c.move_to(x, -300); c.line_to(x, 190); stroke(c, "#a9b8b0", 14); stroke(c, "#a9b8b0", 1)
    rr(c, -80, 175, 1240, 96, 26); fill(c, "#173658"); rr(c, -80, 175, 1240, 40, 20); fill(c, "#2c5f94")
    rr(c, 900, 900, 110, 70, 10); fill(c, "#e9e3cc"); num2(c, "23", 955, 935, 50, "#1b2a44")
    rr(c, -80, BY, 1240, 118, 30); fill(c, "#173658"); rr(c, -80, BY, 1240, 48, 22); fill(c, "#2c5f94"); c.rectangle(-80, BY + 110, 1240, 24); fill(c, "#8fa39a"); grad(c, BY + 134, 1400, [(0, "#101816"), (1, "#080c0b")])
    rr(c, 560, 1282, 330, 190, 22); fill(c, "#6b2f22"); rr(c, 576, 1298, 298, 158, 14); fill(c, "#8a4230"); c.rectangle(640, 1282, 22, 190); c.rectangle(790, 1282, 22, 190); fill(c, "#d1a04a"); rr(c, 676, 1256, 100, 34, 14); stroke(c, "#3a1a12", 12)
    glow(c, 540, 150, 900, "#8fe0b8", .22 * lamp)
def num2(c, s, x, y, size, col):
    c.select_font_face("Hind"); c.set_font_size(size); e = c.text_extents(s); c.move_to(x - e[2] / 2 - e[0], y - e[1] / 2); c.text_path(s); fill(c, col)
def lights(c, t, per=1.9, k=1.):  # station lamps sweeping through the coach
    u = (t % per) / per; x = 1500 - 2300 * u; glow(c, x, 700, 560, "#ffc46b", .50 * k, .8, 1.5)
    c.save(); c.move_to(x - 60, 340); c.line_to(x + 90, 340); c.line_to(x - 60, 1330); c.line_to(x - 320, 1330); c.close_path(); fill(c, "#ffdf9a", .16 * k); c.restore()
def sheeted(c, t, turn=0.):
    """Somebody lying on the berth under a white sheet, head on the left. turn = now facing us."""
    H_ = [(86, 0), (100, 110), (190, 178 + 16 * turn), (290, 150), (350, 128), (440, 205 + 25 * turn), (580, 178), (700, 190 + 20 * turn), (800, 150), (880, 140), (930, 196 * (1 - turn) + 120 * turn), (985, 170 * (1 - turn) + 90 * turn), (1010, 0)]
    pts = [(x, BY + 6 - h) for x, h in H_]; rr(c, 60, BY - 66, 300, 74, 30); fill(c, "#c9b98f")
    def path():
        c.new_path(); spline(c, pts); c.line_to(1004, BY + 60)
        for i in range(10): x = 1004 - (i + 1) * 92; c.curve_to(x + 66, BY + 92, x + 26, BY + 92, x, BY + 58 + 10 * (i % 2))
        c.close_path()
    path(); fill(c, "#e6ece4"); c.save(); path(); c.clip(); g = cairo.LinearGradient(0, BY - 190, 0, BY + 90); g.add_color_stop_rgba(0, 1, 1, 1, .5); g.add_color_stop_rgba(.5, .55, .67, .63, .18); g.add_color_stop_rgba(1, .2, .32, .3, .6); c.set_source(g); c.paint(); c.set_line_cap(R)
    for x0, y0, x1, y1, b in ((310, -120, 380, 30, 30), (450, -190, 420, 40, -30), (560, -160, 600, 50, 26), (690, -180, 660, 40, -34), (790, -130, 830, 50, 24), (905, -150, 890, 40, -20), (250, -60, 520, 10, 40)): c.move_to(x0, BY + y0); c.curve_to(x0 + b, BY + y0 * .6, x1 - b, BY + y0 * .2, x1, BY + y1); stroke(c, "#7f968d", 7, .55)
    if turn > .02:  # the cloth lies on a face
        c.save(); c.translate(205, BY - 78); c.rotate(-.22); a = turn
        for s in (-1, 1): glow(c, s * 38, -16, 46, "#12201c", .85 * a, 1, .78)
        glow(c, 0, 66, 52, "#12201c", .85 * a, .78, .85); glow(c, 4, -2, 34, "#ffffff", .7 * a, .45, 1.3); c.move_to(-4, -34); c.curve_to(-16, 4, -14, 18, 4, 22); stroke(c, "#6f877e", 6, .7 * a)
        for s in (-1, 1): c.move_to(s * 30, 60); c.curve_to(s * 60, 50, s * 96, 80, s * 120, 120); stroke(c, "#7f968d", 6, .55 * a)
        c.restore()
    c.restore(); path(); stroke(c, "#5d746b", 5, .8)
def berth(c, t, v=1., turn=0., lit=1.): coach(c, t, v); sheeted(c, t, turn); lights(c, t, k=lit) if v else None


def train(c, t, a, v=1., fog=0., only=-1):
    grad(c, -300, 1000, [(0, "#081126"), (.7, "#1c3d5c"), (1, "#3b6a7c")]); ell(c, 800, 330, 92, 92); fill(c, "#eef0dc"); glow(c, 800, 330, 420, "#c8e0f0", .55)
    c.move_to(-300, 900)
    for i in range(15): c.line_to(-300 + i * 130, 820 - 130 * abs(math.sin(i * 1.7)))
    c.line_to(1500, 1200); c.line_to(-300, 1200); c.close_path(); fill(c, "#12283a"); grad(c, 1000, 2300, [(0, "#0d1f28"), (1, "#04090c")])
    off = -(t - a) * 420 * v; y = 860
    for j in range(-1, 5):
        x = off % 760 + (j - 1) * 760; rr(c, x, y, 738, 210, 22); fill(c, "#17406b"); c.rectangle(x, y + 146, 738, 16); fill(c, "#d8c27a"); c.rectangle(x + 730, y + 70, 40, 100); fill(c, "#0c1a26")
        for w_ in range(7):
            on = (only < 0 and (j * 7 + w_) % 3 != 1) or (only >= 0 and j == 1 and w_ == only); rr(c, x + 40 + w_ * 96, y + 46, 66, 70, 10); fill(c, "#ffd98a" if on else "#0c1f33"); on and glow(c, x + 73 + w_ * 96, y + 80, 110, "#ffd98a", .5)
        for w_ in (120, 220, 520, 620): ell(c, x + w_, y + 224, 30, 30); fill(c, "#080d12")
    c.rectangle(-300, y + 252, 1800, 12); fill(c, "#5c6c72")
    for i in range(16): px = (i * 150 + (off * 1.0 % 150)) - 150; c.rectangle(px, y + 264, 60, 12); fill(c, "#2b3a40")
    if not fog:
        for i in range(8): px = (i * 330 - (t - a) * 900) % 2640 - 700; ell(c, px, 1560, 190, 150); fill(c, "#04090c")
    for i in range(6): u = fog * .30; ell(c, (i * 260 + t * 22) % 1700 - 300, 1090 + 40 * (i % 3), 420, 90); fill(c, "#b9d0d4", u * .6)


def tt(c, x, y, k, t, talk=False, finger=0., eyes=1., look=0.):
    c.save(); c.translate(x, y); c.scale(k, k); body(c, "papa"); poly(c, [(-34, 262), (34, 262), (0, 330)]); fill(c, "#f0ede4"); poly(c, [(-18, 300), (18, 300), (34, 560), (0, 610), (-34, 560)]); fill(c, "#8e1f2a"); rr(c, 96, 450, 130, 44, 8); fill(c, "#e6b84a"); num2(c, "TTE", 161, 472, 34, "#2a1a08")
    face(c, "papa", eyes=eyes, look=look, mouth="talk" if talk else "flat", t=t, brow=.5)
    if finger > 0:
        oy = lerp(700, 0, finger); arm(c, [(212, 440 + oy * .4), (330, 800 + oy), (66, 300 + oy)], "#262d40", 100, "#8d5732", 60, .7); c.save(); c.translate(36, 250 + oy); hand(c, 0, 0, .92, rot=-.06, skin="#8d5732", line="#532f18", mode="point"); c.restore()
    c.restore()
def aisle(c, t):
    grad(c, -300, 2300, [(0, "#1b2d27"), (.5, "#3c5a4e"), (1, "#131e1b")]); poly(c, [(330, 250), (750, 250), (750, 1150), (330, 1150)]); fill(c, "#101a17"); glow(c, 540, 470, 360, "#8fe0b8", .35)
    for s in (-1, 1):
        for i in range(4): z = 1 + i * .55; x = 540 + s * 210 * z; x2 = 540 + s * 210 * (z + .5); poly(c, [(x, 250 - i * 100), (x2, 200 - i * 120), (x2, 1400 + i * 90), (x, 1150 + i * 90)]); fill(c, "#4d6e61" if i % 2 else "#42604f"); [(poly(c, [(x, yy + (yy - 700) * .4 * (z - 1)), (x2, yy + (yy - 700) * .4 * (z - .5)), (x2, yy + 60 + (yy - 700) * .4 * (z - .5)), (x, yy + 50 + (yy - 700) * .4 * (z - 1))]), fill(c, "#245285")) for yy in (430, 940)]


def top(c, t, l=0., cover=1., eyes=0., look=0., right=True, ghost=True, reyes=1., rlook=-14, mouth="flat"):
    """Both berths from above: on the left the sleeper (cover 1 = sheet over the face, 0 = pulled down), on the right him."""
    grad(c, -300, 2300, [(0, "#15201d"), (1, "#0a100e")])
    for i in range(9): c.rectangle(500, -200 + i * 260, 80, 8); fill(c, "#2a3a35")
    for x in (40, 600): rr(c, x, 90, 440, 2100, 40); fill(c, "#173658"); rr(c, x + 14, 104, 412, 2100, 34); fill(c, "#27588b"); rr(c, x + 40, 190, 360, 380, 60); fill(c, "#d8cda8"); rr(c, x + 56, 206, 328, 348, 50); fill(c, "#eae2c6")
    sl = lambda who, x, **kw: bust(c, who, x, 400, .86, w=.76, **kw)
    if right: sl("boy", 820, eyes=reyes, look=rlook, t=t); blanket(c, 600, 640 + 7 * math.sin(t * 2.2), "#6b4a2e", "#8a6440")
    if cover < 1: sl("boy", 260, ghost=ghost, eyes=eyes, look=look, t=t, mouth=mouth)
    sheet_top(c, 40, lerp(800, 150, cover), cover)
def blanket(c, x, y, a, b):
    c.move_to(x + 10, y + 40); c.curve_to(x + 120, y - 10, x + 320, y - 10, x + 430, y + 40); c.line_to(x + 440, 2300); c.line_to(x, 2300); c.close_path(); fill(c, a)
    for i in range(7): c.move_to(x + 12, y + 130 + i * 150); c.curve_to(x + 150, y + 95 + i * 150, x + 300, y + 165 + i * 150, x + 430, y + 125 + i * 150); stroke(c, b, 10, .8)
def sheet_top(c, x, y, cover=1.):
    """White sheet from above; with cover 1 it lies over the head and shows its shape."""
    def path(): c.new_path(); c.move_to(x + 6, y + 60); c.curve_to(x + 70, y - 14, x + 150, y + 24, x + 220, y + 4); c.curve_to(x + 300, y - 16, x + 380, y + 22, x + 436, y + 56); c.line_to(x + 446, 2300); c.line_to(x - 6, 2300); c.close_path()
    path(); fill(c, "#e6ece4"); c.save(); path(); c.clip()
    if cover > .9:
        X, Y = x + 220, 400; ell(c, X, Y + 8, 146, 186); stroke(c, "#8ba198", 26, .22); ell(c, X, Y + 8, 138, 178); stroke(c, "#8ba198", 10, .25)
        for s in (-1, 1): glow(c, X + s * 54, Y + 8, 66, "#1c2c27", .85, 1, .75)
        glow(c, X + 4, Y + 30, 46, "#ffffff", .8, .5, 1.3); c.move_to(X - 2, Y - 6); c.curve_to(X - 18, Y + 56, X - 16, Y + 74, X + 4, Y + 78); stroke(c, "#8ba198", 9, .8); glow(c, X, Y + 124, 60, "#1c2c27", .75, 1, .42); c.move_to(X - 190, 2300); c.curve_to(X - 230, 900, X - 150, 690, X - 60, 640); c.move_to(X + 190, 2300); c.curve_to(X + 230, 900, X + 150, 690, X + 60, 640); stroke(c, "#8ba198", 12, .6)
    for i in range(6): yy = max(y, 560) + 150 + i * 230; c.move_to(x + 30 + 40 * (i % 2), yy); c.curve_to(x + 150, yy + 70, x + 260, yy - 40, x + 410, yy + 50); stroke(c, "#8ba198", 8, .5)
    c.restore(); path(); stroke(c, "#5d746b", 6, .7)


def s_hook(c, t):
    dx, dy = sway(t); cam(c, lerp(1.04, 1.20, ease(t / 2.6)), 430, 980, dx + lerp(0, 60, ease(t / 2.6)), dy); berth(c, t + .95); k = prog(t, .15, .45); x = lerp(1250, 735, k); y = 905
    arm(c, [(x + 560, y + 420), (x + 360, y + 120), (x + 70, y + 8)], "#b5482a", 104, "#a8703f", 56, .62); hand(c, x, y, .92, rot=-1.5, mode="point", flip=-1); watch(c, x + 128, y + 28, .95, rot=1.75)
def s_tt(c, t):
    a = START["tt"]; b = P("tt", 1) - .1
    if t < b: cam(c, lerp(1.2, 1.3, prog(t, a, 2)), 560, 800, dy=80); train(c, t, a); return
    if t < SHH - .1: dx, dy = sway(t, .7); k = prog(t, b, 2.4); cam(c, lerp(1.0, 1.08, k), 540, 800, dx, dy); aisle(c, t); tt(c, 540, lerp(700, 760, k), lerp(.80, 1.0, k), t, look=-10, talk=False); lights(c, t, k=.7); return
    dx, dy = sway(t, .7); m = P("tt", 3); z = 1.0 if t < m else 1.22; cam(c, z + .06 * prog(t, SHH if t < m else m, 3), 540, 760, dx, dy); aisle(c, t); dark(c, .30); tt(c, 540, 780, 1.26, t, talk=talking("tt", t), finger=prog(t, SHH - .1, .3), eyes=1.05)
def s_alone(c, t):
    a = START["alone"]; dx, dy = sway(t, .6); cam(c, lerp(1.0, 1.10, prog(t, a, 6)), 540, 700, dx, dy); top(c, t); lights(c, t, 2.1, .5)
def s_breath(c, t):
    m = P("breath", 1) - .08; n = P("breath", 2) - .05; dx, dy = sway(t, .5)
    if t < m: cam(c, 2.0, 820, 420, dx - 280, dy + 330); top(c, t, rlook=-16, reyes=1.1); return
    if t < n: cam(c, lerp(1.15, 1.28, prog(t, m, 3)), 400, 1020, dx + 110, dy - 60); berth(c, t, lit=.5); return
    cam(c, lerp(1.9, 2.3, prog(t, n, 3.2)), 260, 420, dx * .4 + 280, dy * .4 + 330); top(c, t); dark(c, .22, "#02100c")
def s_stop(c, t):
    a = START["stop"]; m = P("stop", 1) - .08; n = P("stop", 2) - .1
    if t < m: v = 1 - prog(t, a, HALT - a + .1); cam(c, lerp(1.0, 1.16, prog(t, a, 4)), 560, 900, dy=40); d = HALT - a; tt_ = a + (min(t - a, d) - min(t - a, d) ** 2 / (2 * d)); train(c, tt_, a, 1, fog=.4 + .6 * prog(t, a, 2), only=3); return
    if t < n: cam(c, 2.0, 820, 420, -280, 330); top(c, t, rlook=-17, reyes=1.15); dark(c, .18, "#02100c"); return
    h = t > TURN; k = prog(t, TURN, .28); sh = 12 * math.exp(-(t - TURN) * 5) * math.sin(t * 60) if h else 0; cam(c, lerp(1.05, 1.85, prog(t, TURN + .1, 2.0)), 220, 1040, lerp(0, 290, prog(t, TURN + .1, 2.0)) + sh, lerp(0, -200, prog(t, TURN + .1, 2.0))); berth(c, t, 0, turn=k); dark(c, .20, "#02100c")
def dangling(c, x, y, skin, line, sleeve, t, k=1., sw=0.):
    c.save(); c.translate(x, y); c.rotate(sw); c.scale(k, k); arm(c, [(0, -1000), (14, -480), (0, 40)], sleeve, 150, skin, 92, .80); c.save(); c.rotate(math.pi); hand(c, 0, -150, 1.45, skin=skin, line=line); c.restore(); watch(c, 0, 0, 1.35, t=t); c.restore()
def s_watch(c, t):
    a = START["watch"]
    if t < P("watch", 1) - .05:
        k = prog(t, DROP, .28); cam(c, lerp(1.3, 1.5, prog(t, a, 3)), 420, 1180, 120, -260); berth(c, t, 0, turn=1.); sw = .22 * math.exp(-(t - DROP) * 1.6) * math.sin((t - DROP) * 7) if t > DROP else 0
        if k > 0: c.save(); c.rectangle(-300, BY + 40, 1800, 1400); c.clip(); dangling(c, 430, lerp(BY - 90, BY + 150, k), "#93a69a", "#4c5d55", "#b5482a", t, .52, sw); c.restore(); sheet_lip(c)
        dark(c, .12, "#02100c"); return
    cam(c, lerp(1.0, 1.08, prog(t, P("watch", 1), 4)), 540, 760); grad(c, -300, 2300, [(0, "#0f1c18"), (.5, "#2c463c"), (1, "#0a1210")]); glow(c, 540, 700, 700, "#8fe0b8", .25)
    dangling(c, 300, 720, "#93a69a", "#4c5d55", "#b5482a", t, 1.15, .03 * math.sin(t * 2)); k = prog(t, MINE, .35)
    c.save(); c.translate(lerp(1500, 780, k), 720); c.rotate(math.pi); arm(c, [(0, -1400), (-14, -680), (0, 40)], "#b5482a", 172, "#a8703f", 106, .86); hand(c, 0, 150 * 1.15 - 0, 1.66, rot=math.pi, mode="fist"); c.rotate(math.pi); watch(c, 0, 0, 1.55); c.restore()
    if k > .9:
        for x in (300, 780): c.new_sub_path(); c.arc(x, 720, 104 + 10 * math.sin(t * 9), 0, 2 * math.pi); stroke(c, "#ff3b30", 9, .9)
def sheet_lip(c):
    c.move_to(250, BY + 10)
    c.line_to(610, BY + 10); c.line_to(610, BY + 66); c.curve_to(560, BY + 92, 500, BY + 92, 470, BY + 66); c.curve_to(420, BY + 92, 330, BY + 92, 250, BY + 66); c.close_path(); fill(c, "#b9c8c0")
def s_lift(c, t):
    a = START["lift"]; k = prog(t, PULL, .75); cam(c, lerp(1.7, 1.62, k), 260, 480, 280, 260); top(c, t, cover=1. if k <= 0 else .88 * (1 - k), eyes=0); y = lerp(150, 800, 1 - (.88 * (1 - k) if k > 0 else 1.))
    for s in (-1, 1): hand(c, 260 + s * 130, y + 54, .72, rot=s * .1, mode="fist", flip=-s)
def s_me(c, t): a = START["me"]; cam(c, lerp(1.75, 2.15, prog(t, a, 2.6)), 260, 440, 280, 300); top(c, t, cover=0., eyes=0)
def s_open(c, t):
    a = START["open"]; e = prog(t, EYES, .07); sh = 10 * math.exp(-(t - EYES) * 4) * math.sin(t * 70) if t > EYES else 0; cam(c, lerp(2.25, 2.9, prog(t, EYES, 1.6)), 260, 420, 280 + sh, 330); top(c, t, cover=0., eyes=1.25 * e, mouth="open" if t > EYES + .35 else "flat"); dark(c, .22 * e, "#4a0508")
    w = prog(t, WHITE, .45)
    if w > 0: c.identity_matrix(); c.rectangle(0, 0, W, H); fill(c, "#eef2ec", w); fabric(c, t, w * .8)
def fabric(c, t, a=1.):
    c.set_line_cap(R)
    for i in range(7): x = -60 + i * 200; c.move_to(x, -50); c.curve_to(x + 130, 500, x - 90, 1200, x + 110, 2000); stroke(c, "#a9bab1", 16, .30 * a)
    for i in range(48): c.move_to(0, i * 42); c.line_to(W, i * 42)
    stroke(c, "#b9c8c0", 3, .10 * a)
def s_stuck(c, t):
    """Now he is the one on the pillow; the sheet comes up over him."""
    a = START["stuck"]; k = prog(t, COVER, .9); f = t > FROZE; look = 17 * math.sin((t - FROZE) * 9) if f else 0; cam(c, lerp(1.0, 1.10, prog(t, a, 6)), 540, 760)
    grad(c, -300, 2300, [(0, "#27588b"), (1, "#173658")]); rr(c, 110, 250, 860, 900, 130); fill(c, "#d8cda8"); rr(c, 140, 280, 800, 840, 110); fill(c, "#eae2c6"); bust(c, "boy", 540, 740, 1.5, eyes=1.2, look=look, mouth="flat", brow=1.5, t=t)
    y = lerp(1330, 130, k)
    def path(): c.new_path(); c.move_to(-60, y + 40); c.curve_to(200, y - 40, 420, y + 50, 560, y); c.curve_to(760, y - 50, 940, y + 40, 1150, y + 10); c.line_to(1150, 2300); c.line_to(-60, 2300); c.close_path()
    path(); g = cairo.LinearGradient(0, 0, 0, 1800); g.add_color_stop_rgba(0, .90, .93, .90, .66); g.add_color_stop_rgba(.62, .88, .92, .89, .74); g.add_color_stop_rgba(.75, .84, .89, .86, 1); g.add_color_stop_rgba(1, .7, .78, .74, 1); c.set_source(g); c.fill(); c.save(); path(); c.clip(); fabric(c, t, .9); c.restore(); path(); stroke(c, "#7f968d", 7, .8)
def s_end(c, t):
    """What he sees through the cloth: himself, and the TT."""
    a = START["end"]; cam(c, lerp(1.0, 1.10, prog(t, a, 7)), 540, 700); c.rectangle(-300, -300, 1800, 2600); fill(c, "#c4d0c6"); glow(c, 540, 560, 1100, "#fffdf0", .95); n = prog(t, LAST - .5, .5); p = prog(t, SIR - .15, .35); lean = prog(t, LAST, 1.6)
    shade(c, lerp(700, 350, prog(t, a - .3, .9)), 700, 1.02, "boy", "#33443f", .62)
    if p > 0:
        hx, hy = lerp(520, 640, p), lerp(1150, 1080, p); c.push_group(); c.set_line_cap(R); c.move_to(500, 1010); c.curve_to(560, 1010, 600, 1040, hx, hy); stroke(c, "#263732", 96); ell(c, hx, hy, 70, 68); fill(c, "#263732"); c.move_to(hx + 10, hy + 30); c.line_to(hx + 34, hy + 150); stroke(c, "#263732", 40); c.pop_group_to_source(); c.paint_with_alpha(.8 * p)
    if n > 0:
        x, y, k = lerp(1500, 790, n), lerp(640, 720, lean), lerp(1.12, 1.42, lean); shade(c, x, y, k, "papa", "#1c2825", .86); c.push_group(); c.save(); c.translate(x, y); c.scale(k, k); c.set_line_cap(R); c.move_to(-190, 430); c.curve_to(-330, 700, -250, 560, -50, 270); stroke(c, "#3d4f49", 84); ell(c, -40, 244, 64, 58); fill(c, "#4b5f58"); c.move_to(-30, 220); c.line_to(-12, 108); stroke(c, "#4b5f58", 36); c.restore(); c.pop_group_to_source(); c.paint_with_alpha(.95)
    fabric(c, t, 1.)
    if t > CUE["end"][-1][2] + .25: dark(c, prog(t, CUE["end"][-1][2] + .25, .9), "#020403")
def s_card(c, t): cam(c, 1.0, 540, 1040, 0, 60); berth(c, t, lit=.35, turn=prog(t, END + 1.1, .2)); dark(c, .42, "#020807")


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def rail(d, v=lambda x: 1.):
    x = T(d); n = band(noise(x), 60, 420) * .30; out = n.copy(); p = 0.
    while p < d - .4:
        for o, g in ((0, 1.), (.17, .8)):
            i = int((p + o) * SR); w = T(.12); h = (np.sin(2 * np.pi * 92 * w) * 1.1 + band(noise(w), 300, 1800) * .5) * np.exp(-w / .03) * g; out[i:i + len(h)] += h[:max(len(out) - i, 0)]
        p += .74 / max(v(p), .35)
    return out * np.minimum(1, np.minimum(x / .05, (d - x) / .3))
def horn(): x = T(2.0); return audio_fx.reverb(sum(np.sin(2 * np.pi * f * x) for f in (311, 370, 466)) * np.sin(np.pi * np.clip(x / 2, 0, 1)) ** .5 * .16, 2., .8, .6)
def brake(): x = T(1.5); return (np.sin(2 * np.pi * (2300 - 300 * x) * x) * .12 + band(noise(x), 1500, 5000) * .25) * np.sin(np.pi * x / 1.5) ** 1.5
if __name__ == "__main__":
    import numpy as np, audio_fx
    if sys.argv[1] == "--times": print({i: (round(START[i], 1), [(p[0], round(p[1], 1), round(p[2], 1)) for p in CUE[i]]) for i in IDS}, END); sys.exit()
    if sys.argv[1] == "--stills": kit.stills(sys.argv[2], sys.argv[3:]); sys.exit()
    if sys.argv[1] == "--cover": kit.cover(sys.argv[2], START["alone"] + 2.9, [("उसे जगाना", 1230, 250, "&H00FFFFFF&"), ("मत!", 1480, 320, "&H002828E6&")]); sys.exit()
    kit.captions([("मेरी सीट पर", 470), ("कौन सो रहा है?", 630)], {"जगाना", "मत।", "साँस", "तीन", "रुक", "करवट", "घड़ी", "मैंने", "मैं", "था।", "सफ़ेद", "मेरी", "चादर", "हिल"} - {"मैंने", "मैं"},
        [("उसे जगाना मत", "Hook", 330, .15, ""), ("आप होते तो", "Card", 490, .35, ""), ("चादर हटाते?", "Card", 590, .35, ""), ("हाँ या ना? कमेंट करो", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=2.3)
    ev = [(0, rail(HALT - .1), .42), (0, boom(1.6, 42), .8), (START["tt"], horn(), .55), (SHH, boom(1.8, 40), .6), (P("breath", 2), boom(1.8, 38), .6), (HALT - 1.2, brake(), .6), (HALT, step(), 1.), (TURN, cloth(.6), 1.), (TURN + .05, sting(), .8), (DROP, step(), .9), (DROP, cloth(.5), .5), (MINE, boom(1.8, 40), .9),
          (PULL, cloth(.8), 1.1), (START["me"] + .1, boom(2.2, 36), 1.), (EYES, sting(), 1.), (WHITE, cloth(.8), .8), (COVER, cloth(1.), .9), (FROZE, boom(1.8, 40), .7), (START["end"], rail(END - START["end"]), .22), (LAST - .5, step(), .7), (LAST - .1, step(), .7), (CUE["end"][-1][2] + .3, boom(2.4, 34), 1.), (END, rail(2.9), .35)]
    for i in range(int((MINE - DROP) / .5)): ev.append((DROP + .5 * i, tick(900), .35))
    kit.mix(ev, START["me"], hushes=(TURN, PULL, EYES), seed=51); sys.exit(kit.render(sys.argv[1]))
