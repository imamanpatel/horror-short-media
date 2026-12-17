"""Reusable flat-drawn people for flat_kit reels: front faces, busts, backs, profiles, shadows, hands.
Head centre is 0,0 and about 330 tall. eyes: 0 shut .. 1 open; mouth: None | "flat" | "smile" | "open" | "talk"."""
import math
from flat_kit import *
R = cairo.LINE_CAP_ROUND
CAST = {  # skin, dark skin, hair, clothes, trim
    "boy": ("#a8703f", "#64391c", "#17100d", "#c98a1e", "#8a5a10"), "girl": ("#b07a4a", "#6b4022", "#17100d", "#8c4a9c", "#5f2d6c"),
    "maa": ("#9b6240", "#5f361e", "#120b08", "#a7324a", "#e0a83a"), "papa": ("#8d5732", "#532f18", "#16100d", "#3f6d8c", "#274a63"),
    "dadi": ("#9b6a44", "#5f3a22", "#cfcbc2", "#1f6a58", "#e6c25a"), "nana": ("#94603a", "#57341c", "#d4d0c8", "#d9cfb4", "#a89a78"),
    "it": ("#93a69a", "#4c5d55", "#060808", "#39463f", "#1f2a25"), "guard": ("#7d4b2d", "#472712", "#14100d", "#4d6148", "#2e3c2b"),
    "chhotu": ("#b07a4a", "#6b4022", "#17100d", "#4f8f4a", "#2f5f2c")}


def face(c, who="boy", eyes=1., look=0., lookv=0., mouth="flat", t=0., ghost=False, brow=0.):
    skin, dark, hair, cl, trim = CAST[who]; it = who == "it"
    if ghost or it: skin, dark = "#93a69a", "#4c5d55"
    g = ghost or it
    for s in (-1, 1): ell(c, s * 150, 12, 27, 42); fill(c, dark)
    if who in ("maa", "dadi", "girl", "it"):  # hair behind
        ell(c, 0, -30, 176, 196); fill(c, hair)
    if who == "it":
        for i in range(13): x = -168 + i * 28; c.move_to(x, -20); c.curve_to(x - 16, 180, x + 14, 300, x + 10 * math.sin(i * 2.3), 440 + 60 * (i % 3)); c.set_line_cap(R); stroke(c, hair, 34)
    c.move_to(-146, -50); c.curve_to(-152, 90, -98, 190, 0, 194); c.curve_to(98, 190, 152, 90, 146, -50); c.curve_to(138, -178, -138, -178, -146, -50); fill(c, skin)
    for s in (-1, 1): ell(c, s * 84, 74, 30, 20); fill(c, "#6d8077" if g else "#c25b3a", .28)
    if who in ("boy", "chhotu"):
        c.move_to(-160, 6); c.curve_to(-182, -150, -108, -222, 0, -220); c.curve_to(112, -222, 180, -146, 160, 6); c.curve_to(150, -40, 138, -76, 112, -92)
        c.line_to(84, -52); c.line_to(52, -100); c.line_to(14, -50); c.line_to(-22, -102); c.line_to(-60, -54); c.line_to(-96, -98); c.curve_to(-136, -70, -150, -36, -160, 6); fill(c, hair)
    elif who in ("papa", "guard"):
        c.move_to(-158, 0); c.curve_to(-178, -150, -104, -216, 4, -214); c.curve_to(116, -216, 176, -140, 158, 0); c.curve_to(146, -50, 128, -96, 92, -112); c.curve_to(20, -132, -50, -116, -104, -96); c.curve_to(-138, -70, -150, -40, -158, 0); fill(c, hair)
    elif who == "nana":
        for s in (-1, 1): c.move_to(s * 160, 20); c.curve_to(s * 186, -60, s * 170, -120, s * 128, -138); c.curve_to(s * 132, -80, s * 142, -40, s * 160, 20); fill(c, hair)
    else:  # centre parting
        for s in (-1, 1): c.move_to(0, -176); c.curve_to(s * 110, -190, s * 172, -110, s * 160, 30); c.curve_to(s * 150, -40, s * 100, -92, 0, -140); c.close_path(); fill(c, hair)
        if who == "maa": c.move_to(0, -176); c.line_to(0, -128); stroke(c, "#d21f2b", 9)
    if who in ("dadi", "nana"):
        for yy in (-74, -56): c.move_to(-60, yy + 8); c.curve_to(-20, yy, 20, yy, 60, yy + 8); stroke(c, dark, 4, .6)
        for s in (-1, 1): c.move_to(s * 34, 70); c.curve_to(s * 58, 96, s * 62, 110, s * 60, 130); stroke(c, dark, 5, .7)
    for s in (-1, 1):
        x = s * 60
        if eyes > .06:
            if g: glow(c, x, 14, 95, "#f3f0c0", .55 * min(eyes, 1))
            ell(c, x, 14, 36, 30 * eyes); fill(c, "#f8f3e2"); r = 5.5 if g else 13
            ell(c, x + look, 15 + lookv, r, min(r * 1.15, 30 * eyes)); fill(c, "#0c0705")
            if not g: ell(c, x + look + 4, 10 + lookv, 4, 4); fill(c, "#ffffff")
        else: c.move_to(x - 33, 12); c.curve_to(x - 14, 28, x + 14, 28, x + 33, 12); c.set_line_cap(R); stroke(c, "#17100d", 8)
        b = brow * 14  # brow > 0 = worried
        if not it: c.move_to(s * 30, -32 - b); c.curve_to(s * 52, -48 - b * .5, s * 78, -46, s * 94, -30 + b * .4); stroke(c, hair if who not in ("dadi", "nana") else "#bdb8ae", 10)
    if who in ("dadi", "nana"):
        for s in (-1, 1): ell(c, s * 60, 16, 48, 44); stroke(c, "#e2b64a", 6)
        c.move_to(-14, 10); c.curve_to(-6, 2, 6, 2, 14, 10); stroke(c, "#e2b64a", 6)
    c.move_to(-4, 44); c.curve_to(-15, 76, -16, 88, 3, 90); stroke(c, dark, 6)
    if who in ("maa", "dadi"): ell(c, 0, -62, 10, 12); fill(c, "#d21f2b" if who == "maa" else "#7a2a2a"); ell(c, 22, 80, 6, 6); fill(c, "#ffd24d")
    if who in ("papa", "guard", "nana"):
        col = hair; c.move_to(-58, 122); c.curve_to(-40, 98, -12, 96, 0, 106); c.curve_to(12, 96, 40, 98, 58, 122); c.curve_to(30, 116, 12, 118, 0, 120); c.curve_to(-12, 118, -30, 116, -58, 122); fill(c, col, keep=True); stroke(c, col, 5)
    y0 = 14 if who in ("papa", "guard", "nana") else 0
    if mouth == "smile":
        w, d = (80, 44) if g else (48, 22)
        c.move_to(-w, 114 + y0); c.curve_to(-w * .4, 122 + d + y0, w * .4, 122 + d + y0, w, 114 + y0); c.curve_to(w * .4, 124 + d * .2 + y0, -w * .4, 124 + d * .2 + y0, -w, 114 + y0); fill(c, "#120505", keep=True); stroke(c, "#120505", 6)
    elif mouth == "open": ell(c, 0, 138 + y0, 24, 32); fill(c, "#2a0a08")
    elif mouth == "talk": o = 5 + 17 * abs(math.sin(t * 10)); ell(c, 0, 134 + y0, 28, o); fill(c, "#2a0a08")
    elif mouth == "flat": c.move_to(-24, 130 + y0); c.line_to(24, 130 + y0); stroke(c, "#4a1f16", 7)
    if who == "guard":  # cap
        c.move_to(-170, -70); c.curve_to(-190, -230, 190, -230, 170, -70); c.curve_to(80, -110, -80, -110, -170, -70); fill(c, "#2e3c2b"); c.move_to(-150, -78); c.curve_to(-70, -122, 70, -122, 150, -78); c.curve_to(90, -40, -90, -40, -150, -78); fill(c, "#161d15"); ell(c, 0, -140, 24, 24); fill(c, "#d9a441")


def body(c, who, ghost=False, w=1.):
    skin, dark, hair, cl, trim = CAST[who]
    if ghost: dark = "#4c5d55"
    c.move_to(-290 * w, 1300); c.curve_to(-280 * w, 350, -140 * w, 262, -56, 238); c.line_to(56, 238); c.curve_to(140 * w, 262, 280 * w, 350, 290 * w, 1300); c.close_path(); fill(c, cl)
    c.rectangle(-50, 150, 100, 110); fill(c, dark)
    if who == "maa" or who == "dadi":  # pallu across
        c.move_to(-60, 236); c.curve_to(40, 330, 190, 560, 250, 1300); c.line_to(60, 1300); c.curve_to(40, 800, -60, 420, -190, 300); c.close_path(); fill(c, "#000000", .16); c.move_to(-60, 236); c.curve_to(40, 330, 190, 560, 250, 1300); stroke(c, trim, 12)
    elif who in ("papa", "guard"):
        for s in (-1, 1): c.move_to(0, 330); c.line_to(s * 74, 226); c.line_to(s * 110, 290); c.close_path(); fill(c, trim)
        c.move_to(0, 330); c.line_to(0, 1300); stroke(c, trim, 7)
    elif who != "it":
        c.move_to(-70, 236); c.line_to(0, 330); c.line_to(70, 236); stroke(c, trim, 14)
        for yy in (380, 470, 560): ell(c, 0, yy, 9, 9); fill(c, "#f4e4c0")


def bust(c, who, x, y, k, w=1., **kw):
    c.save(); c.translate(x, y); c.scale(k, k); body(c, who, kw.get("ghost", False), w); face(c, who, **kw)
    if who in ("maa", "dadi") and kw.get("ghost") is None and False: pass
    c.restore()


def back(c, x, y, k, who="boy", turn=0.):
    skin, dark, hair, cl, trim = CAST[who]
    c.save(); c.translate(x, y); c.scale(k, k)
    c.move_to(-320, 1300); c.curve_to(-310, 360, -150, 262, -60, 236); c.line_to(60, 236); c.curve_to(150, 262, 310, 360, 320, 1300); c.close_path(); fill(c, blend(cl, "#000000", .22)); c.move_to(-150, 290); c.curve_to(-60, 340, 60, 340, 150, 290); stroke(c, trim, 10)
    c.rectangle(-50, 130, 100, 120); fill(c, dark)
    for s in (-1, 1): ell(c, s * 152, 14, 26, 42); fill(c, blend(skin, "#000000", .25))
    c.move_to(-158, 20); c.curve_to(-182, -150, -108, -222, 0, -220); c.curve_to(108, -222, 182, -150, 158, 20); c.curve_to(140, 130, 90, 176, 40, 172); c.line_to(14, 192); c.line_to(-16, 172); c.curve_to(-90, 176, -140, 130, -158, 20); fill(c, hair)
    c.restore()


def shade(c, x, y, k, who="boy", col="#000000", a=.6, lean=0., t=0., soft=True):
    """A shadow on the wall: one flat silhouette (grouped, so overlaps do not darken)."""
    c.push_group(); c.save(); c.translate(x, y); c.transform(cairo.Matrix(1, 0, lean, 1, 0, 0)); c.scale(k, k); L = 1
    if who == "it":  # too tall, thin, long fingers
        ell(c, 0, -60, 128, 168); fill(c, col); c.move_to(-120, -60); c.curve_to(-170, 200, -190, 420, -170, 620); c.line_to(170, 620); c.curve_to(190, 420, 170, 200, 120, -60); fill(c, col)
        c.move_to(-170, 1500); c.curve_to(-190, 600, -170, 330, -60, 230); c.line_to(60, 230); c.curve_to(170, 330, 190, 600, 170, 1500); fill(c, col)
        for s in (-1, 1):
            r = 26 * math.sin(t * 1.7 + s); c.move_to(s * 150, 380); c.curve_to(s * 260, 520, s * 320, 420, s * (330 + r * .4), 220 + r); c.set_line_cap(R); stroke(c, col, 44)
            for i in range(5): c.move_to(s * 330, 230 + r); c.line_to(s * (270 + i * 34), 60 + r + 16 * abs(i - 2)); stroke(c, col, 15)
    else:
        c.move_to(-300, 1500); c.curve_to(-285, 350, -140, 262, -56, 238); c.line_to(56, 238); c.curve_to(140, 262, 285, 350, 300, 1500); fill(c, col); c.rectangle(-52, 120, 104, 130); fill(c, col); ell(c, 0, -10, 158, 206); fill(c, col)
        for s in (-1, 1): ell(c, s * 154, 12, 26, 42); fill(c, col)
        if who == "girl":
            for s in (-1, 1): c.move_to(s * 120, 60); c.curve_to(s * 230, 100, s * 220, 260, s * 190, 340); c.set_line_cap(R); stroke(c, col, 52)
        if who == "maa": ell(c, 0, -20, 180, 214); fill(c, col); ell(c, 130, 130, 70, 70); fill(c, col)
    c.restore(); c.pop_group_to_source(); c.paint_with_alpha(a)


def hand(c, x, y, k=1., rot=0., skin="#a8703f", line="#64391c", mode="open", flip=1):
    """Front hand. open = palm, point = index finger out, fist."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k * flip, k); c.set_line_cap(R)
    if mode == "open":
        for i, (dx, l) in enumerate(((-50, 112), (-18, 142), (16, 144), (48, 118))): c.move_to(dx * .8, -30); c.line_to(dx * 1.15, -l); stroke(c, skin, 33)
        c.move_to(-44, 14); c.line_to(-106, -30); stroke(c, skin, 34)
    if mode == "point": c.move_to(-30, -20); c.line_to(-34, -150); stroke(c, skin, 34)
    ell(c, 0, 0, 66, 62); fill(c, skin)
    if mode in ("point", "fist"):
        for i in range(3 if mode == "point" else 4): c.move_to(-44 + i * 26 + (22 if mode == "point" else 0), -40); c.line_to(-44 + i * 26 + (22 if mode == "point" else 0), 6); stroke(c, line, 4, .6)
    c.restore()
def arm(c, pts, sleeve, w=84, skin="#8a5730", sw=50, f=.72):
    """Arm along a quadratic curve pts=[shoulder, elbow, wrist]; the sleeve covers the first f of it."""
    (x0, y0), (x1, y1), (x2, y2) = pts; P = lambda u: ((1 - u) ** 2 * x0 + 2 * u * (1 - u) * x1 + u * u * x2, (1 - u) ** 2 * y0 + 2 * u * (1 - u) * y1 + u * u * y2)
    c.set_line_cap(R)
    for a, b, col, ww in ((f - .05, 1., skin, sw), (0., f, sleeve, w)):
        c.move_to(*P(a))
        for i in range(1, 13): c.line_to(*P(a + (b - a) * i / 12))
        c.set_line_join(cairo.LINE_JOIN_ROUND); stroke(c, col, ww)


# ------------------------------------------------------------------ profiles (from Chauthi Chappal and Aaine Par Chadar)
def profile(c, flip=False):
    """Head in profile facing right, roughly 300 tall, neck at (0,170)."""
    c.new_path(); c.move_to(-120, 190)
    c.curve_to(-118, 110, -150, 60, -146, -20); c.curve_to(-142, -120, -60, -168, 22, -160)
    c.curve_to(82, -154, 112, -116, 114, -70); c.curve_to(114, -52, 108, -44, 112, -30)
    c.curve_to(122, -8, 146, 14, 148, 28); c.curve_to(148, 38, 130, 40, 122, 44)   # nose
    c.curve_to(120, 52, 132, 58, 130, 66); c.curve_to(128, 72, 118, 72, 118, 76); c.curve_to(120, 80, 128, 84, 125, 92); c.curve_to(120, 102, 112, 100, 110, 108)
    c.curve_to(114, 124, 108, 142, 84, 146); c.curve_to(54, 150, 34, 142, 22, 150); c.curve_to(14, 168, 20, 184, 30, 196); c.close_path()
def maa_side(c, t, x, y, k=1., flip=False, talk=0., lit=1.):
    c.save(); c.translate(x, y); c.scale(-k if flip else k, k)
    # body in saree
    c.move_to(-270, 1500); c.curve_to(-290, 620, -230, 300, -120, 190); c.line_to(60, 190); c.curve_to(190, 270, 240, 620, 235, 1500); c.close_path(); fill(c, "#6d1a2c")
    c.move_to(60, 190); c.curve_to(190, 270, 240, 620, 235, 1500); c.line_to(160, 1500); c.curve_to(165, 660, 130, 330, 20, 215); c.close_path(); fill(c, "#a7324a", .9 * lit)
    profile(c); fill(c, "#8a5535"); c.save(); profile(c); c.clip(); glow(c, 170, 30, 210, "#ffc27a", .75 * lit); glow(c, -80, 20, 190, "#1d0c08", .85); c.restore()
    # eye, brow, lips, bindi, nose ring
    ell(c, 76, -22, 21, 10, .08); fill(c, "#f5ead8"); ell(c, 84, -21, 9, 10); fill(c, "#160b07")
    c.move_to(46, -54); c.curve_to(66, -68, 92, -64, 104, -54); stroke(c, "#1a0c07", 8)
    ell(c, 110, -78, 8, 10); fill(c, "#d21f2b"); ell(c, 118, 40, 8, 9); stroke(c, "#ffd24d", 4)
    o = talk * (3 + 8 * abs(math.sin(t * 11)))
    c.move_to(129, 68); c.curve_to(112, 70, 98, 78, 92, 84); stroke(c, "#4e1c18", 6); ell(c, 112, 79, 12, o); fill(c, "#2a0a08")
    # pallu over the head
    c.move_to(58, -166); c.curve_to(-40, -214, -190, -150, -190, -10); c.curve_to(-190, 120, -270, 260, -310, 760); c.curve_to(-230, 800, -120, 790, -66, 730)
    c.curve_to(-76, 420, -40, 220, -56, 130); c.curve_to(-70, 30, -40, -70, 62, -136); c.close_path(); fill(c, "#8c2238", keep=True); stroke(c, "#3c0b17", 4)
    c.move_to(60, -140); c.curve_to(-42, -74, -72, 30, -58, 130); c.curve_to(-42, 220, -80, 420, -68, 728); stroke(c, "#e0a83a", 10)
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




# ------------------------------------------------------------------ rooms
def moon(c, x=180, a=.22):
    c.move_to(x - 60, -50); c.line_to(x + 130, -50); c.line_to(x + 620, 1900); c.line_to(x + 160, 1900); c.close_path(); g = cairo.LinearGradient(0, 0, 0, 1700)
    g.add_color_stop_rgba(0, .62, .76, 1, a); g.add_color_stop_rgba(1, .62, .76, 1, 0); c.set_source(g); c.fill()
def room(c, floor=1300, top="#171426", mid="#262038", low="#1c1830", dado=None, boards="#2b1c18", trim="#120d1a"):
    grad(c, -300, floor, [(0, top), (.6, mid), (1, low)])
    if dado: c.rectangle(-300, floor - 330, W + 600, 330); fill(c, dado); c.rectangle(-300, floor - 338, W + 600, 10); fill(c, trim)
    grad(c, floor, H + 400, [(0, boards), (1, "#0b0706")]); c.rectangle(-300, floor - 30, W + 600, 30); fill(c, trim)
    for y in (floor + 90, floor + 220, floor + 400): c.move_to(-300, y); c.line_to(1400, y)
    stroke(c, "#000000", 5, .3)
def dark(c, a, col="#000000"): c.rectangle(-500, -500, 2200, 3000); fill(c, col, a)
def footprint(c, x, y, k, left=False, a=1., col="#6fa6b5", rot=0.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(-k if left else k, k)
    c.move_to(-26, -50); c.curve_to(-44, 0, -22, 40, -26, 76); c.curve_to(-24, 112, 26, 112, 26, 76); c.curve_to(28, 36, 44, 0, 34, -44); c.curve_to(20, -76, -14, -76, -26, -50); fill(c, col, a)
    for i, (dx, dy, r) in enumerate(((-28, -86, 14), (-6, -98, 11), (12, -98, 9.5), (27, -90, 8.5), (40, -76, 7.5))): ell(c, dx, dy, r, r * 1.2); fill(c, col, a)
    c.restore()
