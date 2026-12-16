#!/usr/bin/env python3
"""Animated flat-drawn reel "आईने पर चादर" (original story).
usage: python3 tools/aaina_anim.py <out.mp4> | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
IDS, START, CUE, END, TOTAL = kit.setup("aainekichadar", {"wake": .4, "nani": .2, "floor": .2, "mirror": .3, "wave": .3, "eyes": 1.2, "close": 1.4, "cover": .4, "morning": .5, "clock": 1.6})
R = cairo.LINE_CAP_ROUND
OPEN = kit.q("eyes", 0, .58); BLINK = kit.q("close", 0, .55); NEAR = kit.q("close", 1, .52)
MUST, MUSTD = "#c98a1e", "#8a5a10"


# ------------------------------------------------------------------ people
def head(c, eyes=1., skin="#a8703f", dark="#64391c", smile=0., look=0., ghost=False, t=0., mouth=True):
    """Boy's head, centre 0,0, about 330 tall. eyes 0 = shut."""
    if ghost: skin, dark = "#93a69a", "#4c5d55"
    for s in (-1, 1): ell(c, s * 150, 12, 27, 42); fill(c, dark)
    c.move_to(-146, -50); c.curve_to(-152, 90, -98, 190, 0, 194); c.curve_to(98, 190, 152, 90, 146, -50); c.curve_to(138, -178, -138, -178, -146, -50); fill(c, skin)
    for s in (-1, 1): ell(c, s * 84, 74, 30, 20); fill(c, "#c25b3a" if not ghost else "#6d8077", .28)
    c.move_to(-160, 6); c.curve_to(-182, -150, -108, -222, 0, -220); c.curve_to(112, -222, 180, -146, 160, 6); c.curve_to(150, -40, 138, -76, 112, -92)
    c.line_to(84, -52); c.line_to(52, -100); c.line_to(14, -50); c.line_to(-22, -102); c.line_to(-60, -54); c.line_to(-96, -98); c.curve_to(-136, -70, -150, -36, -160, 6); fill(c, "#17100d")
    for s in (-1, 1):
        x = s * 60
        if eyes > .06:
            if ghost: glow(c, x, 14, 95, "#f3f0c0", .55 * eyes)
            ell(c, x, 14, 36, 30 * eyes); fill(c, "#f8f3e2"); r = 5.5 if ghost else 13
            ell(c, x + look, 15, r, min(r * 1.15, 30 * eyes)); fill(c, "#0c0705")
            if not ghost: ell(c, x + look + 4, 10, 4, 4); fill(c, "#ffffff")
        else: c.move_to(x - 33, 12); c.curve_to(x - 14, 28, x + 14, 28, x + 33, 12); c.set_line_cap(R); stroke(c, "#17100d", 8)
        c.move_to(s * 30, -32); c.curve_to(s * 52, -48, s * 78, -46, s * 94, -30); stroke(c, "#17100d", 10)
    c.move_to(-4, 44); c.curve_to(-15, 76, -16, 88, 3, 90); stroke(c, dark, 6)
    if not mouth: return
    if smile > 0:
        w = 34 + 46 * smile; d = 10 + 34 * smile
        c.move_to(-w, 122 - 8 * smile); c.curve_to(-w * .4, 122 + d, w * .4, 122 + d, w, 122 - 8 * smile); c.curve_to(w * .4, 124 + d * .2, -w * .4, 124 + d * .2, -w, 122 - 8 * smile); fill(c, "#120505", keep=True); stroke(c, "#120505", 6)
    else: c.move_to(-24, 130); c.line_to(24, 130); stroke(c, "#4a1f16", 7)
def bust(c, x, y, k, shirt=MUST, **kw):
    c.save(); c.translate(x, y); c.scale(k, k)
    c.move_to(-290, 1100); c.curve_to(-280, 350, -140, 262, -56, 238); c.line_to(56, 238); c.curve_to(140, 262, 280, 350, 290, 1100); c.close_path(); fill(c, shirt)
    c.rectangle(-50, 150, 100, 110); fill(c, "#4c5d55" if kw.get("ghost") else "#64391c")
    c.move_to(-70, 236); c.line_to(0, 330); c.line_to(70, 236); stroke(c, MUSTD, 14)
    for yy in (380, 470, 560): ell(c, 0, yy, 9, 9); fill(c, "#f4e4c0")
    head(c, **kw); c.restore()
def back(c, x, y, k, arm=None, t=0.):
    """The boy from behind, looking into the mirror."""
    c.save(); c.translate(x, y); c.scale(k, k)
    if arm is not None:
        c.save(); c.translate(230, 400); c.rotate(arm); c.move_to(0, 0); c.line_to(60, -250); c.set_line_cap(R); stroke(c, MUSTD, 96); c.move_to(62, -260); c.line_to(80, -330); stroke(c, "#8a5730", 54)
        ell(c, 88, -372, 44, 50); fill(c, "#8a5730")
        for i in range(4): c.move_to(62 + i * 18, -396); c.line_to(48 + i * 28, -462 + 10 * abs(i - 1.5)); stroke(c, "#8a5730", 20)
        c.restore()
    c.move_to(-320, 1200); c.curve_to(-310, 360, -150, 262, -60, 236); c.line_to(60, 236); c.curve_to(150, 262, 310, 360, 320, 1200); c.close_path(); fill(c, "#9c6812")
    c.move_to(-150, 290); c.curve_to(-60, 340, 60, 340, 150, 290); stroke(c, MUSTD, 10)
    c.rectangle(-50, 130, 100, 120); fill(c, "#64391c")
    for s in (-1, 1): ell(c, s * 152, 14, 26, 42); fill(c, "#74441f")
    c.move_to(-158, 20); c.curve_to(-182, -150, -108, -222, 0, -220); c.curve_to(108, -222, 182, -150, 158, 20); c.curve_to(140, 130, 90, 176, 40, 172); c.line_to(14, 192); c.line_to(-16, 172); c.curve_to(-90, 176, -140, 130, -158, 20); fill(c, "#120c0a")
    c.restore()
def nani_side(c, t, x, y, k, talk=0):
    c.save(); c.translate(x, y); c.scale(k, k)
    c.move_to(-270, 1500); c.curve_to(-290, 620, -240, 300, -120, 190); c.line_to(60, 190); c.curve_to(190, 270, 250, 620, 245, 1500); c.close_path(); fill(c, "#1f5a4c")
    def prof():
        c.new_path(); c.move_to(-120, 190); c.curve_to(-118, 110, -146, 60, -142, -20); c.curve_to(-138, -120, -60, -164, 22, -156); c.curve_to(80, -150, 108, -112, 108, -70); c.curve_to(108, -52, 100, -44, 105, -30)
        c.curve_to(120, -6, 152, 22, 152, 36); c.curve_to(150, 48, 128, 46, 118, 48); c.curve_to(114, 58, 124, 64, 121, 71); c.curve_to(117, 77, 108, 77, 108, 81); c.curve_to(112, 86, 121, 92, 117, 99); c.curve_to(112, 108, 104, 107, 103, 114)
        c.curve_to(112, 128, 104, 148, 80, 150); c.curve_to(52, 152, 36, 146, 24, 154); c.curve_to(14, 170, 20, 184, 30, 196); c.close_path()
    prof(); fill(c, "#9b6a44"); c.save(); prof(); c.clip(); glow(c, 170, 20, 220, "#ffd09a", .55); glow(c, -80, 20, 180, "#1d0c08", .8); c.restore()
    c.set_line_cap(R)
    for a, b in (((40, 4), (28, 20)), ((46, 12), (36, 30)), ((86, 52), (74, 82)), ((20, 100), (36, 124)), ((70, -86), (100, -84)), ((66, -98), (98, -97))): c.move_to(*a); c.line_to(*b); stroke(c, "#5f3a22", 4, .8)
    ell(c, 76, -18, 18, 8); fill(c, "#f5ead8"); ell(c, 83, -17, 8, 8); fill(c, "#160b07"); c.move_to(48, -50); c.curve_to(66, -62, 90, -60, 102, -50); stroke(c, "#d8d4cb", 8)
    ell(c, 80, -14, 33, 31); stroke(c, "#e2b64a", 5); c.move_to(47, -16); c.line_to(-52, -26); stroke(c, "#e2b64a", 5); ell(c, 116, 46, 7, 7); fill(c, "#ffd24d")
    o = talk * (3 + 8 * abs(math.sin(t * 11))); c.move_to(121, 74); c.curve_to(104, 76, 92, 82, 86, 88); stroke(c, "#4e1c18", 6); ell(c, 104, 85, 12, o); fill(c, "#2a0a08")
    c.move_to(54, -154); c.curve_to(20, -120, -30, -80, -56, -10); c.line_to(-100, -20); c.curve_to(-80, -120, -20, -170, 54, -164); fill(c, "#cfcbc2")  # grey hair
    c.move_to(20, -176); c.curve_to(-70, -206, -186, -140, -186, 0); c.curve_to(-186, 130, -270, 260, -310, 780); c.curve_to(-230, 820, -120, 810, -66, 740); c.curve_to(-76, 420, -40, 220, -60, 130); c.curve_to(-84, 30, -66, -80, 20, -176); fill(c, "#2a7563", keep=True); stroke(c, "#0c2c25", 4)
    c.move_to(20, -174); c.curve_to(-66, -80, -84, 30, -60, 130); c.curve_to(-42, 220, -80, 420, -68, 738); stroke(c, "#e6c25a", 10); c.restore()


# ------------------------------------------------------------------ room, mirror, cloth
def wall(c, day=0., floor=1300):
    grad(c, -300, floor, [(0, "#171426"), (.6, "#262038"), (1, "#1c1830")] if day < .5 else [(0, "#6f6478"), (1, "#9a8590")])
    for i in range(-3, 12):  # printed wallpaper
        for j in range(-2, 12):
            x, y = i * 130 + (65 if j % 2 else 0), j * 130
            if y < floor - 40: c.save(); c.translate(x, y); c.rotate(.78); rr(c, -11, -11, 22, 22, 5); fill(c, "#4a3c68" if day < .5 else "#b9a3b4", .5); c.restore()
    grad(c, floor, H + 400, [(0, "#2b1c18"), (1, "#0b0706")] if day < .5 else [(0, "#7c5a44"), (1, "#3a281e")]); c.rectangle(-300, floor - 34, W + 600, 34); fill(c, "#120d1a" if day < .5 else "#57404a")
    for y in (floor + 90, floor + 220, floor + 400): c.move_to(-300, y); c.line_to(1400, y)
    stroke(c, "#000000", 5, .3)
def moon(c, x=180, a=.22):
    c.move_to(x - 60, -50); c.line_to(x + 130, -50); c.line_to(x + 620, 1900); c.line_to(x + 160, 1900); c.close_path(); g = cairo.LinearGradient(0, 0, 0, 1700)
    g.add_color_stop_rgba(0, .62, .76, 1, a); g.add_color_stop_rgba(1, .62, .76, 1, 0); c.set_source(g); c.fill()
def arch(c, x, y, w, h, g=0.):
    c.new_path(); r = w / 2 + g; c.move_to(x - g, y + h + g); c.line_to(x - g, y + r * .62); c.curve_to(x - g, y - r * .20, x + w + g, y - r * .20, x + w + g, y + r * .62); c.line_to(x + w + g, y + h + g); c.close_path()
def mirror(c, x, y, w, h, inside, t=0.):
    arch(c, x, y, w, h, 58); fill(c, "#000000", .45); arch(c, x, y, w, h, 46); fill(c, "#5a3214"); arch(c, x, y, w, h, 34); fill(c, "#8a5424"); arch(c, x, y, w, h, 16); fill(c, "#3a1f0c")
    for i in range(7):
        yy = y + h * (.32 + i * .105)
        for s in (x - 26, x + w + 26): ell(c, s, yy, 9, 14); fill(c, "#d9a441", .8)
    for s in (-1, 0, 1): ell(c, x + w / 2 + s * 52, y - 22 + abs(s) * 12, 20 - 5 * abs(s), 26 - 7 * abs(s)); fill(c, "#d9a441")
    c.save(); arch(c, x, y, w, h); c.clip(); inside()
    for dx, ww in ((.10, .10), (.26, .04)):  # glass shine
        c.move_to(x + w * (dx + .42), y - 80); c.line_to(x + w * (dx + .42 + ww), y - 80); c.line_to(x + w * (dx + ww - .10), y + h); c.line_to(x + w * (dx - .10), y + h); c.close_path(); fill(c, "#cfe4ff", .07)
    c.restore()
def refl_bed(c, x, y, k, eyes=0., smile=0., empty=False, t=0.):
    """The bedroom inside the glass: bed seen from its foot, the boy on the pillow. x,y = head centre."""
    c.save(); c.translate(x, y); c.scale(k, k)
    grad(c, -1500, 2200, [(0, "#101a2a"), (.5, "#1c2c40"), (1, "#0d1522")], -1500, 1500)
    c.rectangle(-900, -420, 250, 360); fill(c, "#324b69"); c.rectangle(-890, -410, 230, 340); fill(c, "#6f95bd", .55); c.move_to(-775, -410); c.line_to(-775, -70); c.move_to(-890, -240); c.line_to(-660, -240); stroke(c, "#101a2a", 12)
    rr(c, -430, -330, 860, 640, 60); fill(c, "#3b2416"); rr(c, -392, -292, 784, 560, 44); fill(c, "#54351f")
    for i in range(5): c.rectangle(-330 + i * 160, -280, 16, 500); fill(c, "#2a180d", .7)
    rr(c, -290, -190, 580, 360, 90); fill(c, "#b9c9d6"); rr(c, -262, -166, 524, 316, 80); fill(c, "#d6e2ea")
    if empty: ell(c, 0, 0, 150, 110); fill(c, "#93a9ba", .55)
    else: c.save(); c.scale(.92, .92); head(c, eyes=eyes, smile=smile, ghost=eyes > .06, t=t); c.restore()
    by = 0 if empty else 5 * math.sin(t * 1.7) * (1 if eyes < .06 else 0); top = 210 if not empty else 330
    c.move_to(-470, 1700); c.curve_to(-480, 700, -470, 400, -400, top + 40 + by); c.curve_to(-220, top - 40 + by, 220, top - 40 + by, 400, top + 40 + by); c.curve_to(470, 400, 480, 700, 470, 1700); fill(c, "#7a2f3a", keep=True); stroke(c, "#2a0d13", 8)
    for i in range(-3, 4): c.move_to(i * 130, top + 10 + 12 * abs(i)); c.line_to(i * 150, 1700)
    stroke(c, "#d98a5a", 12, .35)
    for j in range(6): c.move_to(-460, top + 150 + j * 170); c.curve_to(-150, top + 110 + j * 170, 150, top + 110 + j * 170, 460, top + 150 + j * 170)
    stroke(c, "#d98a5a", 12, .35); c.restore()
CL, CLD = "#7d1f3d", "#4a0f22"
def cloth_on(c, x, y, w, h, p=1., t=0., face=0., back_light=0.):
    """Cloth hanging over the mirror; p = how far it has come down."""
    if p <= 0: return
    b = lerp(y - 60, y + h + 70, p); L, Rr = x - 78, x + w + 78; c.save()
    def path():
        c.new_path(); c.move_to(L, y + 40); c.curve_to(L + 60, y - 130, Rr - 60, y - 130, Rr, y + 40); n = 7; c.line_to(Rr + 12, b)
        for i in range(n, 0, -1): u0 = L - 12 + (Rr - L + 24) * i / n; u1 = L - 12 + (Rr - L + 24) * (i - 1) / n; c.curve_to(u0 - 14, b + 44, u1 + 14, b + 44, u1, b + 6 * math.sin(t * 2 + i))
        c.close_path()
    path(); fill(c, CL); path(); c.clip()
    if back_light: glow(c, x + w / 2, y + h * .45, 760, "#ffcf8a", .85 * back_light, .75, 1)
    for i in range(1, 8):  # folds
        u = L + (Rr - L) * i / 8; sw = 5 * math.sin(t * 1.5 + i); c.move_to(lerp(x + w / 2, u, .55), y - 80); c.curve_to(u, y + 180, u + sw, b - 200, u + sw, b + 60); stroke(c, CLD, 20, .5); c.move_to(lerp(x + w / 2, u, .55) + 14, y - 80); c.curve_to(u + 16, y + 180, u + 16 + sw, b - 200, u + 16 + sw, b + 60); stroke(c, "#b8476a", 7, .45)
    for j in range(12):
        for i in range(7): xx, yy = L + 50 + i * 106 + (53 if j % 2 else 0), y + 20 + j * 110; ell(c, xx, yy, 11, 15, .5); fill(c, "#e3b04b", .6); ell(c, xx, yy, 4, 6, .5); fill(c, CLD, .8)
    c.rectangle(L - 40, b - 34, Rr - L + 80, 12); fill(c, "#e3b04b", .8)
    if face > 0:  # something pressing from the other side
        X, Y = x + w / 2, y + h * .36
        for dx, dy, r in ((0, 20, 190), (-190, 270, 90), (190, 270, 90)): glow(c, X + dx, Y + dy, r * 1.5, "#e58aa6", .42 * face); 
        for s in (-1, 1): glow(c, X + s * 72, Y - 24, 70, "#1c0410", .95 * face)
        glow(c, X, Y + 105, 84, "#1c0410", .95 * face, 1.5, .6)
    c.restore()
def heap(c, x, y, k=1.):
    c.save(); c.translate(x, y); c.scale(k, k); ell(c, 0, 66, 330, 50); fill(c, "#000000", .5)
    c.move_to(-320, 70); c.curve_to(-300, -20, -220, 10, -180, -50); c.curve_to(-120, -120, -50, -40, 10, -90); c.curve_to(90, -140, 130, -30, 200, -30); c.curve_to(280, -20, 330, 30, 320, 76); c.curve_to(160, 110, -160, 110, -320, 70); fill(c, CL, keep=True); stroke(c, CLD, 6)
    for a in ((-180, -40, -120, 10, -170, 80), (-60, -50, -20, 20, -60, 92), (20, -80, 60, 0, 40, 94), (150, -30, 170, 20, 130, 88)): c.move_to(a[0], a[1]); c.curve_to(a[2], a[3], a[2], a[3], a[4], a[5]); stroke(c, CLD, 12, .7)
    for px, py in ((-230, 40), (-110, 30), (-10, 10), (90, 30), (220, 34), (-40, 66), (160, 66)): ell(c, px, py, 11, 8, .4); fill(c, "#e3b04b", .7)
    c.restore()


# ------------------------------------------------------------------ scenes
M = (290, 330, 500, 900)  # the mirror in most shots
def s_wake(c, t):
    cam(c, lerp(1.0, 1.10, t / 3.4), 540, 760); wall(c, floor=1500); moon(c, 40, .30)
    def inside():
        grad(c, 400, 1300, [(0, "#1a2c42"), (1, "#0b1420")]); glow(c, 540, 800, 420, "#7fa6c8", .45)
        bl = 0. if 2.35 < t < 2.47 else 1.; bust(c, 540, 800, .92, shirt="#75642f", ghost=True, eyes=bl, smile=prog(t, 2.5, .5) * .8, t=t)
    mirror(c, 270, 520, 540, 640, inside, t)
    # the real boy, asleep in front of it
    rr(c, -80, 1150, 1240, 900, 50); fill(c, "#3b2416"); rr(c, 60, 1120, 560, 250, 100); fill(c, "#c9d6df"); rr(c, 90, 1140, 500, 200, 84); fill(c, "#e1eaf0")
    c.save(); c.translate(330, 1200 + 2 * math.sin(t * 2)); c.rotate(-1.35); c.scale(.72, .72); head(c, eyes=0); c.restore()
    c.move_to(420, 1960); c.curve_to(380, 1500, 430, 1180, 560, 1130 + 5 * math.sin(t * 2)); c.curve_to(800, 1080, 1000, 1130, 1250, 1180); c.line_to(1250, 1960); fill(c, "#7a2f3a", keep=True); stroke(c, "#2a0d13", 8)
    c.move_to(-200, 1960); c.line_to(-200, 1370); c.curve_to(200, 1330, 400, 1360, 1250, 1330); c.line_to(1250, 1960); fill(c, "#6a2733")
    for i in range(7): c.move_to(-150 + i * 210, 1350); c.line_to(-250 + i * 240, 1960)
    stroke(c, "#d98a5a", 11, .3)


def s_nani(c, t):
    a = START["nani"]; g = CUE["nani"][2]; k = prog(t, g[1] - .4, .5); p = prog(t, a + .3, 2.0)
    cam(c, lerp(lerp(1.0, 1.05, (t - a) / 5), 1.42, k), lerp(540, 330, k), lerp(900, 690, k)); wall(c, floor=1420)
    glow(c, 420, 500, 900, "#e08a3a", .30); x, y, w, h = 560, 380, 440, 880
    mirror(c, x, y, w, h, lambda: refl_bed(c, x + w / 2, y + 420, .62, empty=True), t); cloth_on(c, x, y, w, h, p, t)
    by = lerp(y - 40, y + h * .62, p)
    c.set_line_cap(R); nani_side(c, t, 250, 660, 1.15, talk=1 if g[1] < t < g[2] else 0)
    if k < .5:
        hx, hy = 520, min(by, 1120); c.move_to(330, 1010); c.curve_to(400, 1060, 450, lerp(1000, hy, .7), hx - 40, hy + 30); stroke(c, "#2a7563", 88); c.move_to(hx - 60, hy + 36); c.line_to(hx, hy); stroke(c, "#9b6a44", 48); ell(c, hx + 12, hy - 6, 34, 30); fill(c, "#a9764e")
    else:  # finger raised
        y0 = lerp(1200, 0, k); c.move_to(330, 1060 + y0); c.curve_to(420, 1080 + y0, 500, 1020 + y0, 520, 930 + y0); stroke(c, "#2a7563", 84); c.move_to(520, 930 + y0); c.line_to(524, 870 + y0); stroke(c, "#9b6a44", 52); ell(c, 526, 830 + y0, 42, 44); fill(c, "#a9764e"); c.move_to(520, 810 + y0); c.line_to(530, 715 + y0); stroke(c, "#a9764e", 25)
        for i in range(3): c.move_to(498, 895 + i * 13 + y0); c.line_to(548, 895 + i * 13 + y0); stroke(c, ["#d8323c", "#e6c25a", "#2fae84"][i], 8)


def s_floor(c, t):
    a = START["floor"]; k = prog(t, kit.q("floor", 1), .6); cam(c, lerp(1.0, 1.30, k), 540, lerp(800, 1500, k)); wall(c, floor=1290); moon(c, 60, .26)
    mirror(c, *M, lambda: refl_bed(c, 540, 800, .60, empty=False, t=t), t); heap(c, 540, 1270 + lerp(0, 8, k), 1.15); glow(c, 540, 1250, 420, "#9dbcff", .18)


def s_mirror(c, t):
    a = START["mirror"]; u = prog(t, a, 1.3); r = prog(t, kit.q("mirror", 1, .25), .8)
    cam(c, lerp(1.0, 1.12, prog(t, a, 5)), 540, 760); wall(c, floor=1420); moon(c, 60, .2)
    mirror(c, 240, 290, 600, 900, lambda: refl_bed(c, 540, 660, lerp(.62, .80, r), t=t), t); glow(c, 540, 680, 460, "#8fb9e6", .22)
    back(c, 540, lerp(1500, 1230, u), .92, t=t)


def s_wave(c, t):
    a = START["wave"]; cam(c, 1.12, 540, 760); wall(c, floor=1420); moon(c, 60, .2)
    mirror(c, 240, 290, 600, 900, lambda: refl_bed(c, 540, 660, .80, t=t), t); glow(c, 540, 680, 460, "#8fb9e6", .22)
    st = prog(t, CUE["wave"][1][1], .3); back(c, 540, 1230, .92, arm=lerp(.9, .06, prog(t, a, .3)) + .30 * math.sin((t - a) * 11) * (1 - st), t=t)


def s_eyes(c, t):
    a = START["eyes"]; e = clamp((t - OPEN) / .10); sm = prog(t, OPEN + .7, .8)
    cam(c, lerp(1.0, 1.10, prog(t, a, 2)) * lerp(1, 1.28, prog(t, OPEN, .25)), 540, 700); refl_bed(c, 540, 720, 1.35, eyes=e, smile=sm, t=t)
    c.rectangle(-300, -300, 1800, 2600); fill(c, "#04101c", .22)


def s_close(c, t):
    a = START["close"]; near = t > NEAR; sh = 9 * math.exp(-(t - NEAR) * 4) * math.sin(t * 62) if near else 0
    cam(c, lerp(1.0, 1.06, prog(t, a, 4)), 540, 760, sh); wall(c, floor=1500); x, y, w, h = 130, 250, 820, 1120
    def inside():
        refl_bed(c, 540, 640, .74, eyes=1. if t < BLINK + .08 else 0., smile=.9, empty=t >= BLINK + .08, t=t)
        if near:
            d = pop(t, NEAR, .16); fy = lerp(1500, 760, min(d, 1.03)); c.rectangle(0, 0, 1080, 1600); fill(c, "#020812", .45)
            bust(c, 540, fy, 1.62, shirt="#75642f", ghost=True, eyes=1.12, smile=1, t=t, look=3 * math.sin(t * 19))
            for s in (-1, 1):  # palms flat on the glass
                px, py = 540 + s * 318, fy + 330; c.save(); c.translate(px, py); c.rotate(s * .12); ell(c, 0, 0, 72, 78); fill(c, "#a9bbb0"); c.set_line_cap(R)
                for i, (dx, l) in enumerate(((-56, 118), (-20, 148), (18, 150), (54, 124))): c.move_to(dx * .8, -40); c.line_to(dx * 1.15, -l); stroke(c, "#a9bbb0", 35); ell(c, dx * 1.15, -l, 15, 18); fill(c, "#cfdcd2", .8)
                c.move_to(-s * 50, 10); c.line_to(-s * 112, -34); stroke(c, "#a9bbb0", 36); ell(c, 0, 6, 46, 44); fill(c, "#cfdcd2", .5); c.restore()
            br = .5 + .5 * math.sin((t - NEAR) * 4); ell(c, 540, fy + 250, 190, 80); fill(c, "#e4f0f4", .12 + .12 * br)
    mirror(c, x, y, w, h, inside, t)
    b = 1 - abs(t - BLINK - .08) / .13  # his own eyelids
    if b > 0: b = ease(b * 1.3); c.rectangle(-300, -300, 1700, 300 + 960 * b); c.rectangle(-300, 1920 - 960 * b, 1700, 1400); fill(c, "#000000")


def s_cover(c, t):
    a = START["cover"]; p = prog(t, kit.q("cover", 0, .42), .55); f = prog(t, kit.q("cover", 0, .80), .5)
    cam(c, lerp(1.0, 1.10, prog(t, a, 4)), 540, 780); wall(c, floor=1420); moon(c, 60, .2); x, y, w, h = M
    def inside():
        refl_bed(c, 540, 700, .6, empty=True, t=t); bust(c, 540, 720, 1.02, shirt="#75642f", ghost=True, eyes=1.1, smile=1, t=t)
    if p < 1: mirror(c, x, y, w, h, inside, t)
    else: mirror(c, x, y, w, h, lambda: None, t)
    cloth_on(c, x, y, w, h, p, t, face=f * (.8 + .2 * math.sin(t * 5)))
    hy = lerp(1500, 330, prog(t, a, 1.1)) if p < .02 else lerp(300, 1120, p); ry = lerp(1180, 1330, p); c.set_line_cap(R)
    for s in (-1, 1):
        hx = 540 + s * 330; c.move_to(540 + s * 150, ry + 420); c.curve_to(540 + s * 330, ry + 400, 540 + s * 440, (ry + 330 + hy) / 2, hx, hy + 40); stroke(c, "#9c6812", 84); c.move_to(hx + s * 10, hy + 90); c.line_to(hx, hy + 20); stroke(c, "#8a5730", 50); ell(c, hx, hy, 38, 38); fill(c, "#9a6337")
    if p < .02 and t > a + .05: c.save(); c.translate(540, hy + 10); c.scale(1.05, .8); c.move_to(-320, 0); c.curve_to(-150, 120, 150, 120, 320, 0); c.curve_to(330, 170, 200, 330, 0, 330); c.curve_to(-200, 330, -330, 170, -320, 0); fill(c, CL, keep=True); stroke(c, CLD, 6); c.restore()
    back(c, 540, ry + 130, .86, t=t)


def s_morning(c, t):
    a = START["morning"]; g = CUE["morning"][1]; k = prog(t, g[1] - .3, .6); bl = prog(t, a + .1, 1.0)
    cam(c, lerp(1.0, 1.20, k), 540, 720); wall(c, floor=1420); x, y, w, h = 230, 290, 620, 960
    mirror(c, x, y, w, h, lambda: None, t); cloth_on(c, x, y, w, h, 1, t, back_light=bl); glow(c, 540, 760, 900, "#ffb868", .22 * bl)
    # Nani's shadow on the cloth, from the far side
    s = prog(t, kit.q("morning", 0, .45), .8); tk = 1 if g[1] < t < g[2] else 0
    if s > 0:
        c.save(); arch(c, x, y, w, h); c.clip(); c.push_group(); c.save(); c.translate(lerp(200, 500, s), 700); c.scale(1.1, 1.1); D = "#2a0713"
        c.move_to(-260, 900); c.curve_to(-270, 420, -230, 260, -120, 170); c.line_to(60, 170); c.curve_to(170, 260, 220, 440, 220, 900); c.close_path(); fill(c, D)
        c.move_to(-160, 260); c.curve_to(-190, 60, -190, -170, 10, -180); c.curve_to(80, -176, 108, -120, 108, -70); c.curve_to(106, -44, 110, -30, 122, -6); c.curve_to(150, 22, 156, 38, 118, 48); c.line_to(122, 70); c.line_to(106 - 6 * tk, 78); o = tk * 16 * abs(math.sin(t * 10)); c.line_to(118, 90 + o); c.curve_to(112, 110 + o, 112, 146 + o, 74, 150 + o * .5); c.line_to(40, 200); c.line_to(60, 280); c.close_path(); fill(c, D)
        hy = -120 + 26 * math.sin(t * 2.4); c.move_to(120, 420); c.curve_to(200, 320, 220, 180, 216, hy + 70); c.set_line_cap(R); stroke(c, D, 62); ell(c, 216, hy + 30, 38, 44); fill(c, D)
        for i in range(4): c.move_to(194 + i * 15, hy + 10); c.line_to(186 + i * 22, hy - 48); stroke(c, D, 16)
        c.restore(); c.pop_group_to_source(); c.paint_with_alpha(.82 * s); c.restore()
    back(c, 540, 1340, .86, t=t); red = prog(t, kit.q("morning", 1, .45), .6)
    if red > 0: c.rectangle(-400, -400, 2000, 2800); fill(c, "#4a0508", .22 * red)


def clock(c, x, y, r, t, ang):
    ell(c, x, y + 14, r + 44, r + 44); fill(c, "#000000", .45); ell(c, x, y, r + 40, r + 40); fill(c, "#4a2a14"); ell(c, x, y, r + 22, r + 22); fill(c, "#a66b2c"); ell(c, x, y, r, r); fill(c, "#f0e4c6"); ell(c, x, y, r - 14, r - 14); stroke(c, "#3a2412", 4)
    for i in range(60): an = i * math.pi / 30; q0 = r - 22; q1 = r - (42 if i % 5 == 0 else 32); c.move_to(x + q0 * math.sin(an), y - q0 * math.cos(an)); c.line_to(x + q1 * math.sin(an), y - q1 * math.cos(an)); stroke(c, "#2a180c", 7 if i % 5 == 0 else 3)
    c.select_font_face("Hind"); c.set_font_size(r * .23)
    for n in range(1, 13):  # mirror-written, and running right to left
        an = -n * math.pi / 6; px, py = x + (r - 78) * math.sin(an), y - (r - 78) * math.cos(an); c.save(); c.translate(px, py); c.scale(-1, 1); e = c.text_extents(str(n)); c.move_to(-e[2] / 2 - e[0], -e[1] / 2); c.text_path(str(n)); fill(c, "#2a180c"); c.restore()
    c.set_line_cap(R)
    for an, l, wd, col in ((-ang / 12 - .9, .46, 17, "#1c0f07"), (-ang - .4, .68, 11, "#1c0f07"), (-ang * 12, .74, 5, "#c2242c")): c.move_to(x - .12 * r * math.sin(an), y + .12 * r * math.cos(an)); c.line_to(x + l * r * math.sin(an), y - l * r * math.cos(an)); stroke(c, col, wd)
    ell(c, x, y, 15, 15); fill(c, "#c2242c")
def s_clock(c, t):
    a = START["clock"]; b = CUE["clock"][1][1]; e = CUE["clock"][1][2]; k = prog(t, b + .7, .5); f = max(t - (b + .7), 0)
    cam(c, lerp(1.0, 1.10, prog(t, a, 4)), 540, 600); wall(c, floor=1500); glow(c, 540, 450, 900, "#ffb868", .30)
    clock(c, 540, 450, 260, t, .35 * (t - a) + 1.1 * f + (1.3 * max(t - e, 0)) ** 3)
    bust(c, 540, 1075, 1.0, eyes=1 + .18 * k, look=lerp(14, 0, prog(t, a + .3, .4)), t=t, mouth=k <= 0)
    if k > 0: ell(c, 540, 1075 + 132, 20 + 6 * k, 8 + 26 * k); fill(c, "#2a0a08")
    if t > e: d = prog(t, e + .2, 1.2); c.rectangle(-300, -300, 1800, 2600); fill(c, "#000000", .72 * d); c.save(); c.translate(0, 0); c.restore()


def s_card(c, t):
    grad(c, 0, H, [(0, "#070509"), (.5, "#15101c"), (1, "#040305")]); c.save(); c.translate(540, 1060); c.scale(.52, .52); c.translate(-540, -780); cloth_on(c, *M, 1, t, face=.5 + .5 * math.sin(t * 2.4)); c.restore()


kit.SCENES = [(0. if i == "wake" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
if __name__ == "__main__":
    if sys.argv[1] == "--stills": kit.stills(sys.argv[2], sys.argv[3:]); sys.exit()
    if sys.argv[1] == "--cover": kit.cover(sys.argv[2], NEAR + .7, [("आईने पर", 1440, 190, "&H00FFFFFF&"), ("चादर", 1640, 230, "&H002828E6&")]); sys.exit()
    kit.captions([("मेरा अक्स", 220), ("मुझसे पहले जागा", 385)], {"पहले", "जाग", "चादर", "सो", "नहीं", "आँखें", "पास", "ढक", "पार", "उल्टी", "गया।"},
        [("आईने पर चादर", "Hook", 330, .15, ""), ("आपके कमरे में आईना", "Card", 510, .35, ""), ("बिस्तर के सामने है?", "Card", 615, .35, ""), ("हाँ या ना? कमेंट करो", "Card", 1500, .9, r"\c&H0030C8FF&")], hook_end=2.5)
    g = CUE["morning"][1]; e = CUE["clock"][1][2]; b = CUE["clock"][1][1]
    ev = [(0, boom(), .5), (1.9, boom(1.6, 40), .55), (START["nani"] + .3, cloth(1.6), .35), (CUE["nani"][2][1] - .3, boom(1.6, 40), .45), (CUE["floor"][1][1] - .1, cloth(.5), .3), (CUE["floor"][1][1], boom(), .45),
          (kit.q("mirror", 1, .55), boom(1.8, 40), .6), (OPEN, sting(), .9), (BLINK, tick(300), .3), (NEAR, sting(), 1.05), (NEAR, step(), 1.), (kit.q("cover", 0, .40), cloth(.7), .75), (kit.q("cover", 0, .84), boom(1.6, 40), .5), (kit.q("morning", 1, .45), boom(1.8, 40), .6), (b + .7, boom(), .5)]
    for i in range(3): ev.append((START["mirror"] + .15 + i * .42, step(), .35))
    ph = START["clock"]
    while ph < END - .15: ev.append((ph, tick(820 if len(ev) % 2 else 640), .32)); ph += .5 if ph < e else max(.07, .40 - .28 * (ph - e))  # ticking speeds up
    ev.append((END, boom(2.2, 36), 1.))
    kit.mix(ev, START["cover"], hushes=(OPEN, NEAR), seed=21); sys.exit(kit.render(sys.argv[1]))
