#!/usr/bin/env python3
"""Animated flat-drawn reel "चौथी चप्पल" (original story): everything is drawn in cairo, frame by frame.

usage: python3 tools/chappal_anim.py <out.mp4>            full reel
       python3 tools/chappal_anim.py --stills out.jpg 1.0 5.5 ...   contact sheet of single frames
Needs models/indic_hi (tools/setup.sh). Narration is cached in /tmp/cc. Copy this file as the starting point for other reels in this style.
"""
import json, math, os, pickle, re, subprocess, sys
import numpy as np, cv2, cairocffi as cairo, soundfile as sf
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import audio_fx
W, H, FPS, SR = 1080, 1920, 30, audio_fx.SR
CACHE = "/tmp/cc"; os.makedirs(CACHE, exist_ok=True)
SERIES = os.path.join(HERE, "series/chauthichappal")
DATA = json.load(open(os.path.join(SERIES, "episodes.json"), encoding="utf-8"))
SC = DATA["parts"][0]["scenes"]; IDS = [s["id"] for s in SC]
HOLD = {"maa": 0.25, "well": 0.5, "missing": 0.5, "gap": 1.5, "whisper": 0.2, "bed": 0.7, "outside": 0.3, "door2": 0.5}
CARD = 3.0


# ------------------------------------------------------------------ narration
def narration():
    p = f"{CACHE}/narr.pkl"
    key = json.dumps([SC, HOLD, "whisper2"], ensure_ascii=False)
    if os.path.exists(p):
        k, r = pickle.load(open(p, "rb"))
        if k == key:
            return r
    def whisper(x, pitch=1.):  # Maa is alive: a close, clear whisper, not the smeared ghost voice
        from scipy.signal import butter, sosfilt
        env = np.convolve(np.abs(x), np.ones(360) / 360, mode="same")
        air = sosfilt(butter(2, [1800, 7000], "band", fs=SR, output="sos"), np.random.default_rng(7).standard_normal(len(x))) * env
        return audio_fx.reverb(x * .9 + air * .8, .9, .22, .14, seed=5)[:len(x) + int(.3 * SR)]
    audio_fx.ghostify = whisper
    tts = audio_fx.IndicTTS(os.path.join(HERE, "models/indic_hi"))
    a, durs, tm, _ = audio_fx.speak(tts, [s["hi"] for s in SC], "indic_male", 1.0, "hi", ghost_voice="indic_female", lead=0.1)
    out, cues, starts, pos, shift = [a[:int(.1 * SR)]], {}, {}, 0.1, 0.0
    for s, d, ph in zip(SC, durs, tm):
        starts[s["id"]] = pos + shift
        cues[s["id"]] = [(x[0], x[1] + shift, x[2] + shift, x[3]) for x in ph]
        out.append(a[int(pos * SR):int((pos + d) * SR)])
        h = HOLD.get(s["id"], 0); out.append(np.zeros(int(h * SR), np.float32))
        pos += d; shift += h
    end = pos + shift
    out.append(np.zeros(int((CARD + .1) * SR), np.float32))
    sf.write(f"{CACHE}/raw.wav", np.concatenate(out), SR)
    audio_fx.polish_voice(f"{CACHE}/raw.wav", f"{CACHE}/voice.wav")
    r = (starts, cues, end, end + CARD)
    pickle.dump((key, r), open(p, "wb"))
    return r


START, CUE, END, TOTAL = narration()
def q(sc, i, f=0.0):  # absolute time inside phrase i of a scene
    _, a, b, _ = CUE[sc][i]; return a + (b - a) * f


# ------------------------------------------------------------------ drawing helpers
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def prog(t, a, d): return ease((t - a) / d)
def pop(t, a, d=.28):
    x = clamp((t - a) / d)
    return 0 if x <= 0 else 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k
def mix(a, b, k):
    A, B = rgb(a), rgb(b); return tuple(lerp(p, r, k) for p, r in zip(A, B))
def src(c, col, a=1.):
    c.set_source_rgba(*(rgb(col) if isinstance(col, str) else col), a)
def fill(c, col, a=1., keep=False):
    src(c, col, a); (c.fill_preserve if keep else c.fill)()
def stroke(c, col, w, a=1.):
    src(c, col, a); c.set_line_width(w); c.stroke()
def grad(c, y0, y1, stops, x0=-300, x1=W + 300):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, col in stops: g.add_color_stop_rgb(o, *rgb(col))
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(g); c.fill()
def glow(c, x, y, r, col, a=1., sx=1., sy=1.):
    c.save(); c.translate(x, y); c.scale(sx, sy)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r); R = rgb(col)
    for o, k in ((0, 1), (.25, .62), (.55, .22), (1, 0)): g.add_color_stop_rgba(o, *R, a * k)
    c.set_source(g); c.arc(0, 0, r, 0, 2 * math.pi); c.fill(); c.restore()
def ell(c, x, y, rx, ry, rot=0.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(max(rx, .01), max(ry, .01)); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def poly(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path()
def cam(c, z, cx=540, cy=800, dx=0, dy=0):
    c.translate(cx + dx, cy + dy); c.scale(z, z); c.translate(-cx, -cy)
FONT = cairo.ToyFontFace("Hind", weight=cairo.FONT_WEIGHT_BOLD)
def num(c, s, x, y, size, col, a=1., k=1.):
    c.save(); c.translate(x, y); c.scale(k, k); c.select_font_face("Hind"); c.set_font_size(size)
    e = c.text_extents(s); c.move_to(-e[2] / 2 - e[0], -e[1] / 2); c.text_path(s)
    src(c, "#000000", a * .8); c.set_line_width(14); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); fill(c, col, a); c.restore()


# ------------------------------------------------------------------ chappals (seen from above, toes up)
PAIRS = {  # sole, footbed, strap, accent, scale
    "papa": ("#3b2416", "#8a5a35", "#2a160c", "#c08a55", 1.12),
    "maa": ("#5e1426", "#b23a4e", "#e0a83a", "#ffd977", .93),
    "me": ("#123a66", "#2f7fc4", "#f2f2ee", "#ffffff", 1.0),
    "wet": ("#15201c", "#38483c", "#11100e", "#5c6b4e", 1.06)}
def sole(c, g=0.):
    # right foot, about 92 wide x 230 tall, centre at 0,0
    c.new_path(); c.move_to(-14, -116 - g)
    c.curve_to(26 + g, -122 - g, 47 + g, -84, 45 + g, -44); c.curve_to(43 + g, -8, 32 + g, 14, 34 + g, 52)
    c.curve_to(37 + g, 96, 22, 116 + g, 2, 116 + g); c.curve_to(-22, 116 + g, -35 - g, 94, -32 - g, 54)
    c.curve_to(-30 - g, 18, -42 - g, -8, -45 - g, -46); c.curve_to(-47 - g, -84, -40, -112 - g, -14, -116 - g); c.close_path()
def chappal(c, kind, left=False, t=0.):
    s, f, st, ac, k = PAIRS[kind]
    c.save(); c.scale(-k if left else k, k)
    c.save(); c.translate(0, 9); sole(c, 5); fill(c, "#000000", .42); c.restore()
    sole(c, 4); fill(c, s); sole(c, -4); fill(c, f)
    c.save(); sole(c, -4); c.clip()
    ell(c, 2, 74, 24, 30); fill(c, s, .30); ell(c, -3, -58, 33, 38); fill(c, s, .28)
    if kind == "papa":
        for y in range(-100, 110, 16): c.move_to(-50, y); c.line_to(50, y)
        stroke(c, s, 2, .28)
    if kind == "wet":
        for i, (x, y, r) in enumerate([(-20, 60, 22), (18, 88, 20), (24, -60, 16), (-26, -20, 19), (4, 20, 14), (-8, -96, 20), (30, 30, 12)]):
            ell(c, x, y, r, r * .8, i); fill(c, "#4a3320", .85)
        ell(c, -12, -50, 6, 24, .3); fill(c, "#cfe6dd", .25 + .15 * math.sin(t * 2))
    c.restore()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((17, st), (5, ac)):
        c.move_to(-4, -72); c.curve_to(-30, -50, -42, -20, -37, 12); c.move_to(-4, -72); c.curve_to(24, -50, 42, -22, 35, 12); stroke(c, col, w, 1 if w > 9 else .55)
    ell(c, -4, -74, 10, 10); fill(c, st); ell(c, -4, -76, 5, 5); fill(c, ac)
    c.restore()
def pair(c, kind, x, y, k=1., a=1., rot=0., t=0., sy=.74):
    if a <= 0 or k <= 0: return
    if a < 1: c.push_group()
    c.save(); c.translate(x, y); c.scale(k * .96, k * .96 * sy); c.rotate(rot)
    if kind == "wet":
        ell(c, 4, 34, 158, 132); fill(c, "#0a1512", .72); ell(c, -10, 44, 128, 100); fill(c, "#2a4640", .45)
        ell(c, -86, 70, 30, 9, -.4); fill(c, "#b8dccf", .35)
    c.save(); c.translate(-54, 0); c.rotate(-.07); chappal(c, kind, True, t); c.restore()
    c.save(); c.translate(54, 4); c.rotate(.09); chappal(c, kind, False, t); c.restore()
    c.restore()
    if a < 1: c.pop_group_to_source(); c.paint_with_alpha(a)


# ------------------------------------------------------------------ the doorway
FLOOR_Y = 1010
def doorway(c, t, day=0., light=1., gap=0., lamp=True):
    wall = [(0, "#12202b"), (.55, "#1c3038"), (1, "#16262c")] if day < .5 else [(0, "#8fa3a0"), (.6, "#b5b59f"), (1, "#97937c")]
    grad(c, -300, FLOOR_Y, wall)
    # old plaster: painted lower band and cracks
    c.rectangle(-300, 760, W + 600, FLOOR_Y - 760); fill(c, "#4a1f1c" if day < .5 else "#a2574a", .75)
    c.rectangle(-300, 752, W + 600, 10); fill(c, "#0b1114" if day < .5 else "#5b3a30", .6)
    for pts in ([(90, 250), (120, 330), (100, 400), (140, 480)], [(960, 420), (935, 500), (965, 560), (940, 640)], [(985, 780), (960, 850), (985, 900)]):
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; stroke(c, "#05090b", 4, .45)
    grad(c, FLOOR_Y, H + 400, [(0, "#2a2420"), (.4, "#1b1715"), (1, "#0a0908")] if day < .5 else [(0, "#b09a78"), (.5, "#8d7a5d"), (1, "#5d4e3b")])
    for i in range(-6, 7):  # floor boards / stone joints in perspective
        c.move_to(540 + i * 120, FLOOR_Y + 50); c.line_to(540 + i * 300, H + 300)
    stroke(c, "#000000", 4, .28)
    for y in (1120, 1270, 1480, 1760): c.move_to(-300, y); c.line_to(W + 300, y)
    stroke(c, "#000000", 4, .22)
    # frame + door
    rr(c, 268, 208, 544, FLOOR_Y - 208 + 10, 12); fill(c, "#0c0705"); rr(c, 276, 214, 528, 830, 10); fill(c, "#3d2415" if day < .5 else "#6b4327")
    c.rectangle(320, 262, 440, FLOOR_Y - 262); fill(c, "#f2a548" if light else "#050505", max(light, .02) if light else 1)
    if light: glow(c, 540, 700, 520, "#ffd68a", .6 * light, .7, 1)
    c.save(); c.rectangle(320, 262, 440, FLOOR_Y - 262); c.clip()
    for side in (-1, 1):
        w = 220 * (1 - gap * (.55 if side > 0 else .18)); x = 320 if side < 0 else 760 - w
        g = cairo.LinearGradient(x, 0, x + w, 0); A, B = ("#4b2d1a", "#2d190d") if day < .5 else ("#8a5832", "#6a4022")
        g.add_color_stop_rgb(0, *rgb(A if side < 0 else B)); g.add_color_stop_rgb(1, *rgb(B if side < 0 else A))
        c.rectangle(x, 262, w, FLOOR_Y - 262); c.set_source(g); c.fill()
        for y, h in ((300, 190), (520, 190), (740, 220)):
            rr(c, x + w * .14, y, w * .72, h, 6); fill(c, "#000000", .30); rr(c, x + w * .14 + 6, y + 8, w * .72 - 12, h - 14, 5); fill(c, A, .9)
            ell(c, x + w / 2, y + h / 2, w * .13, w * .13); fill(c, "#c08a3e", .55); ell(c, x + w / 2, y + h / 2, w * .07, w * .07); fill(c, "#2a160c", .7)
        c.rectangle(x if side > 0 else x + w - 4, 262, 5, 760); fill(c, "#000000", .7)
    c.restore()
    if gap < .05:
        ell(c, 512, 640, 13, 22); stroke(c, "#c9973f", 7); ell(c, 568, 640, 13, 22); stroke(c, "#c9973f", 7)
    c.rectangle(250, FLOOR_Y - 4, 580, 46); fill(c, "#51402f" if day < .5 else "#9b8565"); c.rectangle(250, FLOOR_Y + 36, 580, 14); fill(c, "#000000", .5)
    if light and gap < .05:
        c.rectangle(322, FLOOR_Y - 12, 436, 8); fill(c, "#ffcf7d", .9 * light)
    # toran (mango leaves)
    c.move_to(262, 226); c.curve_to(400, 262, 680, 262, 818, 226); stroke(c, "#8d2b1d", 7)
    for i in range(13):
        u = i / 12; x = 270 + 540 * u; y = 228 + 26 * math.sin(math.pi * u); sw = .10 * math.sin(t * 1.3 + i * .7)
        c.save(); c.translate(x, y); c.rotate(sw); c.move_to(0, 0); c.curve_to(20, 18, 16, 56, 0, 78); c.curve_to(-16, 56, -20, 18, 0, 0)
        fill(c, "#2f5a2c" if i % 2 else "#3f7436"); c.restore()
        if i % 3 == 0: ell(c, x, y + 4, 15, 15); fill(c, "#e08a1e")
    if lamp and day < .5:
        fl = 1 + .05 * math.sin(t * 17) + .04 * math.sin(t * 29)
        c.move_to(905, 330); c.line_to(905, 420); stroke(c, "#0a0a0a", 6)
        glow(c, 905, 470, 430 * fl, "#ff9d3c", .50); rr(c, 878, 420, 54, 84, 12); fill(c, "#ffcf7a"); rr(c, 870, 412, 70, 14, 5); fill(c, "#1a100a"); rr(c, 870, 500, 70, 14, 5); fill(c, "#1a100a")
        glow(c, 540, 1230, 640, "#ff9a3a", .42 * fl, 1, .42)
    if day > .5: glow(c, 220, 300, 1200, "#fff0c4", .30)
POS = [("papa", 150), ("maa", 386), ("me", 622), ("wet", 872)]
PY = 1190


def s_door1(c, t):
    T0 = START["door1"]; z = lerp(1.0, 1.09, (t - 0) / 6.0)
    cam(c, z, 540, 1080)
    doorway(c, t)
    b = q("door1", 1, .50); four = q("door1", 1, .48)
    for i, (k, x) in enumerate(POS[:3]):
        pair(c, k, x, PY, 1, 1, t=t)
        n = pop(t, .55 + i * .30)
        if n > 0 and t < four + 2.4: num(c, str(i + 1), x, PY - 150, 84, "#ffffff", 1, n)
    k = pop(t, four, .35)
    if k > 0:
        glow(c, 872, PY, 260, "#d4202a", .55 * min(k, 1), 1, .7); pair(c, "wet", 872, PY, k, 1, t=t); num(c, "4", 872, PY - 165, 118, "#ff3b36", 1, k)


def drops(c, t, x, y0, y1, n=3, per=1.1):
    for i in range(n):
        u = ((t + i * per / n) % per) / per; yy = lerp(y0, y1, u * u); ell(c, x + (i - 1) * 46, yy, 6, 13); fill(c, "#cdeee2", .8)


def s_wet(c, t):
    a = START["wet"]; u = (t - a) / 5
    grad(c, -300, H + 300, [(0, "#101a1e"), (.5, "#1d2a2a"), (1, "#060909")])
    cam(c, lerp(1.0, 1.14, u), 540, 830)
    for y in range(200, 1900, 210): c.move_to(-200, y); c.line_to(1300, y + 14)
    stroke(c, "#000000", 6, .35)
    glow(c, 560, 780, 820, "#b98a4c", .46, 1, .9)
    pud = prog(t, a, 4.5)
    ell(c, 540, 880, 370 + 130 * pud, 300 + 90 * pud, .1); fill(c, "#071310", .85)
    ell(c, 525, 895, 330 + 120 * pud, 260 + 80 * pud, .1); fill(c, "#27443d", .55)
    for i in range(3):  # ripples
        r = ((t * .55 + i / 3) % 1); ell(c, 800, 1090, 30 + 130 * r, 15 + 60 * r); stroke(c, "#a8d8c9", 4, .45 * (1 - r))
    c.save(); c.translate(400, 780); c.rotate(-.16); c.scale(2.25, 2.25); chappal(c, "wet", True, t); c.restore()
    c.save(); c.translate(690, 800); c.rotate(.15); c.scale(2.25, 2.25); chappal(c, "wet", False, t); c.restore()
    for x, y, r in ((250, 620, 22), (850, 560, 16), (205, 1010, 28), (880, 930, 18), (560, 1120, 20), (300, 1130, 14)):  # mud clods
        ell(c, x, y, r * 1.4, r, .4); fill(c, "#3c2817")
    drops(c, t, 800, 330, 1080, 1, 1.8)


# ------------------------------------------------------------------ people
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
def lantern(c, x, y, t, k=1.):
    f = 1 + .06 * math.sin(t * 15) + .05 * math.sin(t * 23)
    glow(c, x, y, 620 * k * f, "#ff9a35", .75)
    c.save(); c.translate(x, y); c.scale(k, k)
    c.arc(0, -70, 52, math.pi, 2 * math.pi); stroke(c, "#15100c", 8); rr(c, -44, -80, 88, 22, 8); fill(c, "#2a1c12")
    rr(c, -38, -60, 76, 112, 22); fill(c, "#ffd88c", .92); c.move_to(0, -38 * f); c.curve_to(24, 0, 18, 36, 0, 38); c.curve_to(-18, 36, -24, 0, 0, -38 * f); fill(c, "#fff6d8")
    rr(c, -50, 50, 100, 30, 8); fill(c, "#2a1c12"); c.restore()


def s_maa(c, t):
    a = START["maa"]; g0 = q("maa", 2); ghost = t > g0 - .2
    grad(c, -300, H + 300, [(0, "#0b1216"), (.6, "#16191a"), (1, "#050505")])
    k = prog(t, g0 - .25, .5)
    cam(c, lerp(lerp(1.0, 1.06, (t - a) / 4), 1.34, k), lerp(540, 560, k), lerp(900, 640, k))
    c.rectangle(-200, 1250, 1500, 900); fill(c, "#1b1512")
    glow(c, 780, 900, 900, "#b4581c", .35)
    maa_side(c, t, 400, 640, 1.22, talk=1 if any(s <= t <= e for _, s, e, gh in CUE["maa"] if gh) else 0)
    sway = math.sin(t * 1.4) * 10
    # arm holding the lantern
    c.move_to(500, 1010); c.curve_to(620, 1080, 720, 1000, 800 + sway, 890); c.set_line_cap(cairo.LINE_CAP_ROUND); stroke(c, "#a7324a", 92); c.move_to(700 + sway * .5, 990); c.line_to(806 + sway, 880); stroke(c, "#9a6240", 54)
    for i in range(4): c.move_to(716 + i * 15, 950 - i * 17); c.line_to(756 + i * 15, 988 - i * 17); stroke(c, ["#d21f2b", "#e0a83a"][i % 2], 8)
    lantern(c, 815 + sway, 960, t, 1.0); ell(c, 812 + sway, 862, 34, 28); fill(c, "#b0744c")


def s_well(c, t):
    a = START["well"]; th = q("well", 0, .70); sp = th + .95
    grad(c, -300, H + 300, [(0, "#1a2a24"), (1, "#0a1310")])
    cam(c, lerp(1.0, 1.12, prog(t, a, 4.3)), 540, 820)
    rng = np.random.default_rng(4)
    for _ in range(70):
        x, y = rng.uniform(-100, 1180), rng.uniform(-100, 2000); c.move_to(x, y); c.line_to(x + rng.uniform(-14, 14), y - rng.uniform(20, 46)); stroke(c, "#35523f", 6, .55)
    cx, cy = 540, 820
    for i in range(20):  # stone ring
        an = i * math.pi / 10 + .05; c.save(); c.translate(cx + 470 * math.cos(an), cy + 470 * math.sin(an)); c.rotate(an)
        rr(c, -66, -68, 128, 136, 24); v = .42 + .10 * ((i * 7) % 5) / 4; fill(c, (v * .95, v, v * 1.02)); rr(c, -54, -58, 60, 110, 18); fill(c, "#ffffff", .07); c.restore()
    for i in range(9):  # depth rings
        r = 404 - i * 30; ell(c, cx, cy + i * 5, r, r); v = .20 - i * .019; fill(c, (v * .8, v, v * 1.05))
    ell(c, cx, cy + 44, 168, 168); fill(c, "#03090b"); ell(c, cx - 40, cy + 4, 52, 34, -.5); fill(c, "#b9d6e8", .30)
    c.save(); c.arc(cx, cy + 44, 168, 0, 7); c.clip()
    if t > sp:
        for i in range(3):
            u = (t - sp - i * .22) / 1.3
            if 0 < u < 1: ell(c, cx, cy + 50, 20 + 170 * u, 20 + 170 * u); stroke(c, "#cfeaf2", 9 * (1 - u) + 1, 1 - u)
        e = prog(t, sp + .75, .4)  # something looks back
        if e > 0:
            for s in (-1, 1): glow(c, cx + s * 44, cy + 46, 60, "#e8f3c8", .5 * e); ell(c, cx + s * 44, cy + 46, 17, 10 * e); fill(c, "#f4f7dc", e); ell(c, cx + s * 44, cy + 46, 4, 8 * e); fill(c, "#000000", e)
    c.restore()
    if t < sp:
        u = clamp((t - th) / (sp - th)); k = lerp(2.3, .34, u ** .6)
        if t < th: y0 = lerp(2350, 1500, prog(t, a, 1.0)); x0 = 540 + 12 * math.sin(t * 3)
        else: x0, y0 = 540, lerp(1500, cy + 50, ease(u))
        for s in (-1, 1):
            c.save(); c.translate(x0 + s * 62 * k, y0 + s * 12 * k); c.rotate(s * .15 + u * (5 + s)); c.scale(k, k); chappal(c, "wet", s < 0, t); c.restore()
        if t < th + .25:
            b = 420 * prog(t, th, .25)
            for s in (-1, 1):
                c.move_to(540 + s * 330, 2300 + b); c.curve_to(540 + s * 320, 1980 + b, 540 + s * 250, 1800 + b, x0 + s * 165, y0 + 180 + b); c.set_line_cap(cairo.LINE_CAP_ROUND); stroke(c, "#2c5d8f", 150)
                ell(c, x0 + s * 150, y0 + 130 + b, 66, 74, s * .4); fill(c, "#9a6240"); ell(c, x0 + s * 108, y0 + 90 + b, 24, 48, s * .7); fill(c, "#a86d48")


def s_morning(c, t):
    a = START["morning"]; L = [q("morning", 3, f) for f in (0, .30, .62)]; red = prog(t, L[2], .25)
    z = lerp(1.0, 1.10, prog(t, a, 2.5)); z = lerp(z, 1.20, prog(t, q("morning", 2), .5))
    cam(c, z, 540, 1170)
    doorway(c, t, day=1, light=0, lamp=False)
    xs = [("papa", 255), ("maa", 540), ("wet", 825)]
    order = {"maa": L[0], "papa": L[1], "wet": L[2]}
    for k, x in xs:
        on = pop(t, order[k], .25)
        if on > 0: glow(c, x, PY, 230, "#d4202a" if k == "wet" else "#fff3b0", .75 * min(on, 1), 1, .75)
        pair(c, k, x, PY, 1 + .08 * min(on, 1), 1, t=t)
    if red > 0: c.rectangle(-500, -500, 2500, 3200); fill(c, "#3a0508", .42 * red); pair(c, "wet", 825, PY, 1.12, 1, t=t)


def footprint(c, x, y, k, left, a, col="#0b2a2c"):
    c.save(); c.translate(x, y); c.scale(-k if left else k, k * .8)
    ell(c, 0, 34, 22, 30); fill(c, col, a); ell(c, 4, -20, 30, 36); fill(c, col, a); c.rectangle(-16, 0, 34, 30); fill(c, col, a)
    for i, (dx, dy, r) in enumerate(((-20, -62, 12), (-2, -70, 9), (13, -67, 8), (26, -59, 7), (37, -48, 6))): ell(c, dx, dy, r, r * 1.15); fill(c, col, a)
    ell(c, -8, -26, 6, 15, .3); fill(c, "#d8f2f2", a * .35); c.restore()


def s_missing(c, t):
    a = START["missing"]; grad(c, -300, H + 300, [(0, "#4d4337"), (.5, "#6d5f4a"), (1, "#2b251d")])
    cam(c, lerp(1.0, 1.10, (t - a) / 2.4), 540, 860)
    for y in range(120, 1900, 230): c.move_to(-200, y); c.line_to(1300, y)
    stroke(c, "#000000", 5, .25); glow(c, 540, 900, 760, "#f2dca8", .35)
    for s in (-1, 1):  # clean, dust-free outline where my pair used to be
        c.save(); c.translate(540 + s * 125, 1010); c.rotate(s * .08); c.scale(2.0 * s, 2.0); sole(c, 3); fill(c, "#8f7d60", .9); sole(c, 3); c.set_dash([16, 12]); stroke(c, "#f4ead2", 4.5, .9); c.set_dash([]); c.restore()
    for i in range(7):
        n = prog(t, a + .25 + i * .24, .12)
        if n > 0: k = 1.55 - i * .14; footprint(c, 640 + (62 * k if i % 2 else -62 * k) + i * 12, 700 - i * 118 + i * i * 4, k, i % 2 == 0, .85 * n)


# ------------------------------------------------------------------ looking under the door
def leg(c, x, y, k, kind, lift=0.):
    """Bare grey foot and shin from the front, wearing a chappal. y = ground line."""
    c.save(); c.translate(x, y - lift); c.scale(k, k)
    ell(c, 0, 10 + lift * .6, 92, 17); fill(c, "#000000", .55)
    rr(c, -80, -20, 160, 30, 13); fill(c, PAIRS[kind][0]); rr(c, -78, -24, 156, 18, 9); fill(c, PAIRS[kind][1])
    c.move_to(-46, -520); c.curve_to(-40, -300, -36, -200, -44, -130); c.curve_to(-54, -80, -76, -50, -72, -22); c.line_to(72, -22); c.curve_to(78, -52, 52, -84, 44, -130); c.curve_to(36, -200, 42, -300, 48, -520); c.close_path(); fill(c, "#7f9490")
    c.save(); c.move_to(10, -520); c.curve_to(14, -300, 8, -200, 18, -120); c.curve_to(34, -70, 60, -50, 72, -22); c.line_to(78, -22); c.line_to(60, -520); c.close_path(); fill(c, "#4c5f5d", .75); c.restore()
    for i, dx in enumerate((-52, -24, 2, 27, 49)): r = (19, 14, 13, 12, 10)[i]; ell(c, dx, -24, r, r * 1.05); fill(c, "#8fa49f"); ell(c, dx, -19, r * .6, r * .55); fill(c, "#1e2a28")
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(-34, -24); c.curve_to(-40, -66, -58, -66, -74, -32); c.move_to(-34, -24); c.curve_to(-10, -78, 46, -80, 74, -32); stroke(c, PAIRS[kind][2], 19)
    for i, (dx, h) in enumerate(((-20, 300), (24, 210), (-4, 120))): c.move_to(dx, -h - 120); c.curve_to(dx + 8, -h - 60, dx - 6, -h - 20, dx + 2, -h); stroke(c, "#2d3f3c", 5, .6)
    c.restore()
def s_gap(c, t):
    a = START["gap"]; peek = q("gap", 1, .15); shoe = q("gap", 2); eye = CUE["gap"][2][2] + .35
    if t < peek:  # courtyard at night: wet prints walk towards us, nobody makes them
        grad(c, -300, H + 300, [(0, "#0c1a2a"), (.36, "#17324a"), (.37, "#27434d"), (1, "#0a1418")])
        cam(c, lerp(1.0, 1.12, (t - a) / 2.6), 540, 1000)
        glow(c, 820, 260, 420, "#bcd8f0", .5); ell(c, 820, 260, 74, 74); fill(c, "#e8f1f6")
        c.rectangle(-200, 520, 1500, 200); fill(c, "#0b161d"); c.move_to(120, 530); c.curve_to(90, 300, 160, 220, 130, 60); stroke(c, "#081016", 46)
        for x, y, r in ((60, 40, 150), (220, 120, 130), (-20, 180, 120), (300, 10, 110)): ell(c, x, y, r, r * .8); fill(c, "#081016")
        ell(c, 760, 690, 120, 40); fill(c, "#05090c"); c.rectangle(640, 600, 240, 92); fill(c, "#22323a"); ell(c, 760, 600, 120, 36); fill(c, "#3b4f58"); ell(c, 760, 602, 94, 25); fill(c, "#020405")
        for i in range(8):
            n = prog(t, a + .1 + i * .28, .08); u = i / 7; k = lerp(.35, 2.0, u ** 1.4); x = lerp(730, 500, u) + (1 if i % 2 else -1) * 58 * k; y = lerp(760, 1420, u ** 1.3)
            if n > 0: footprint(c, x, y, k, i % 2 == 0, .95 * n, "#04100f"); 
        return
    # view through the crack under the door
    c.save(); z = lerp(1.0, 1.10, prog(t, peek, 5)); sh = 10 * math.exp(-max(t - eye, 0) * 5) * math.sin(t * 60) if t > eye else 0
    cam(c, z, 540, 860, sh, 0)
    top, bot = 610, 1120
    grad(c, top - 20, bot + 20, [(0, "#1c3c50"), (.45, "#3d6a7a"), (.46, "#35525a"), (1, "#16262b")])
    glow(c, 540, 800, 640, "#a9d3e0", .40, 1, .5)
    c.save(); c.rectangle(-300, top, 1700, bot - top); c.clip()
    for i in range(-8, 9): c.move_to(540 + i * 70, 840); c.line_to(540 + i * 260, 1140)
    stroke(c, "#0c181b", 4, .5)
    stop = shoe - .1; dur = stop - peek
    if t < stop:  # walks in from the right
        u = (t - peek) / dur; x = lerp(1250, 540, ease(u)); ph = u * 4 * math.pi
        leg(c, x - 105, 1045, 1.28, "me", 46 * max(0, math.sin(ph))); leg(c, x + 125, 1035, 1.22, "me", 46 * max(0, -math.sin(ph)))
    else:
        leg(c, 435, 1050, lerp(1.28, 1.38, prog(t, stop, .6)), "me"); leg(c, 665, 1040, lerp(1.22, 1.32, prog(t, stop, .6)), "me")
        glow(c, 550, 1040, 420, "#4aa3ff", .28 * prog(t, shoe, .3), 1, .4)
    if t > eye:  # and it bends down to look back
        d = pop(t, eye, .16); fy = lerp(300, 850, min(d, 1.04))
        c.rectangle(-300, top, 1700, 700); fill(c, "#020607", .55 * min(d, 1))
        ell(c, 540, fy, 470, 300); fill(c, "#5f7672"); ell(c, 540, fy - 30, 430, 250); fill(c, "#7e9691", .8)
        for s in (-1, 1):
            ell(c, 540 + s * 190, fy, 128, 104); fill(c, "#0e1a1a"); ell(c, 540 + s * 190, fy, 88, 74); fill(c, "#f3f1df"); j = 5 * math.sin(t * 23 + s)
            ell(c, 540 + s * 190 + j, fy + 4, 19, 22); fill(c, "#050505")
            for m in range(5): an = m * 1.26 + s; c.move_to(540 + s * 190 + 86 * math.cos(an), fy + 72 * math.sin(an)); c.line_to(540 + s * 190 + 46 * math.cos(an + .25), fy + 38 * math.sin(an + .25))
            stroke(c, "#b3272a", 4, .7)
        rng = np.random.default_rng(3)
        for i in range(26): x = 60 + i * 38; c.move_to(x, fy - 420); c.curve_to(x + rng.uniform(-30, 30), fy - 220, x + rng.uniform(-20, 20), fy - 120, x + rng.uniform(-26, 26), fy - rng.uniform(60, 190)); stroke(c, "#050808", 15)
    c.restore()
    # door bottom + floor edge (dark, close to camera)
    grad(c, -300, top, [(0, "#050302"), (.8, "#170d07"), (1, "#2c190d")]); c.rectangle(-300, top - 14, 1700, 14); fill(c, "#51331c")
    for x in range(-200, 1300, 190): c.move_to(x, -300); c.line_to(x, top - 14)
    stroke(c, "#000000", 7, .7); grad(c, bot, H + 400, [(0, "#1c2225"), (.12, "#0a0c0d"), (1, "#020202")]); c.restore()


def boy_front(c, t, x, y, k=1., eyes=1., skin="#9a6240", dark="#5a331f", look=0.):
    c.save(); c.translate(x, y); c.scale(k, k)
    c.move_to(-280, 1100); c.curve_to(-270, 360, -120, 280, -62, 250); c.line_to(62, 250); c.curve_to(120, 280, 270, 360, 280, 1100); c.close_path(); fill(c, "#2c5d8f")
    c.rectangle(-58, 150, 116, 130); fill(c, dark)
    for s in (-1, 1): ell(c, s * 166, 10, 30, 46); fill(c, dark)
    c.move_to(-160, -60); c.curve_to(-166, 90, -110, 212, 0, 216); c.curve_to(110, 212, 166, 90, 160, -60); c.curve_to(150, -190, -150, -190, -160, -60); fill(c, skin)
    c.move_to(-176, 0); c.curve_to(-190, -170, -110, -236, 10, -232); c.curve_to(130, -230, 190, -150, 174, 0); c.curve_to(160, -60, 130, -100, 70, -104); c.curve_to(0, -80, -80, -110, -120, -86); c.curve_to(-150, -60, -160, -30, -176, 0); fill(c, "#120b08")
    for s in (-1, 1):
        ell(c, s * 68, 10, 38, 30 * eyes); fill(c, "#f6efe0"); ell(c, s * 68 + look, 12, 13, 14 * min(eyes, 1)); fill(c, "#150b07"); ell(c, s * 68 + look + 4, 7, 4, 4); fill(c, "#ffffff")
        c.move_to(s * 34, -44); c.curve_to(s * 58, -66, s * 88, -62, s * 106, -42); stroke(c, "#120b08", 11)
    c.move_to(-6, 30); c.curve_to(-18, 70, -22, 84, 0, 88); stroke(c, dark, 7)
    c.restore()


def s_whisper(c, t):
    a = START["whisper"]; g = CUE["whisper"][1]; talk = g[1] < t < g[2]
    grad(c, -300, H + 300, [(0, "#0a0d12"), (1, "#030304")])
    cam(c, lerp(1.0, 1.2, prog(t, a, 8)), 600, 760)
    glow(c, 360, 1150, 900, "#a8471a", .42)
    boy_front(c, t, 730, 780, 1.32, 1.12 + .06 * math.sin(t * 3), look=-14)
    glow(c, 960, 780, 420, "#000000", .75)
    c.save(); maa_side(c, t, 285, 700, 1.3, talk=1 if talk else 0, lit=.9); c.restore()
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)  # her hand over his mouth
    c.move_to(330, 1330); c.curve_to(480, 1300, 560, 1120, 640, 985); stroke(c, "#8c2238", 120); c.move_to(570, 1090); c.line_to(650, 975); stroke(c, "#8a5535", 70)
    ell(c, 690, 940, 74, 54, -.2); fill(c, "#96603c")
    for i in range(4): c.move_to(720, 908 + i * 25); c.line_to(838 - i * 9, 890 + i * 27); stroke(c, "#4a2817", 33); c.move_to(720, 908 + i * 25); c.line_to(838 - i * 9, 890 + i * 27); stroke(c, "#a06a45", 26)
    c.restore()
    u = prog(t, g[1] + (g[2] - g[1]) * .55, .6)
    if u > 0: c.rectangle(-300, -300, 1800, 2600); fill(c, "#5a0508", .25 * u)


def s_bed(c, t):
    a = START["bed"]; L = [q("bed", 1, f) for f in (0, .32, .70)]; e = prog(t, L[2], .18)
    grad(c, -300, H + 300, [(0, "#0e1822"), (1, "#05090d")])
    cam(c, lerp(1.0, 1.08, prog(t, a, 3)) * lerp(1, 1.30, prog(t, L[2] - .05, .35)), lerp(540, 830, prog(t, L[2] - .05, .35)), 690)
    rr(c, 40, 380, 1000, 1500, 40); fill(c, "#3a2415"); rr(c, 70, 410, 940, 1450, 26); fill(c, "#3d5566")
    glow(c, 300, 500, 700, "#8fb6d6", .38)
    def head(x, kind, on):
        rr(c, x - 140, 520, 280, 230, 60); fill(c, "#a9bcc6" if kind != "it" else "#8c9a9c"); rr(c, x - 124, 534, 248, 196, 50); fill(c, "#c9d8de" if kind != "it" else "#7d8b8a")
        sk = {"maa": "#8a5535", "papa": "#7d4b2d", "it": "#6f8682"}[kind]
        if kind == "maa": ell(c, x, 640, 104, 122); fill(c, "#0e0807"); c.move_to(x + 70, 650); c.curve_to(x + 130, 740, x + 96, 820, x + 112, 880); stroke(c, "#0e0807", 34)
        elif kind == "papa": ell(c, x, 618, 92, 96); fill(c, "#1a120e")
        else:
            ell(c, x, 634, 108, 120); fill(c, "#030606")
            for i in range(9): c.move_to(x - 80 + i * 20, 700); c.curve_to(x - 110 + i * 26, 770, x - 90 + i * 22, 800, x - 112 + i * 28, 850 + 18 * (i % 3)); stroke(c, "#030606", 13)
        ell(c, x, 660, 80, 98); fill(c, sk); c.move_to(x - 4, 664); c.curve_to(x - 12, 690, x - 10, 698, x + 4, 698); stroke(c, "#2a160d", 5, .7)
        if kind == "papa": c.move_to(x - 38, 716); c.curve_to(x - 14, 702, x + 14, 702, x + 38, 716); stroke(c, "#1a120e", 12)
        if kind == "maa": ell(c, x, 620, 7, 7); fill(c, "#d21f2b")
        if kind != "it" or e < .05:
            for s in (-1, 1): c.move_to(x + s * 16, 652); c.curve_to(x + s * 28, 662, x + s * 42, 662, x + s * 54, 650); stroke(c, "#160b07", 6)
            c.move_to(x - 20, 728); c.line_to(x + 20, 728); stroke(c, "#3a1a14", 6)
        else:
            for s in (-1, 1): glow(c, x + s * 35, 652, 70, "#f5f2cf", .55 * e); ell(c, x + s * 35, 652, 25, 21 * e); fill(c, "#f7f4dc"); ell(c, x + s * 35, 653, 5.5, 7); fill(c, "#000000")
            c.move_to(x - 50, 712); c.curve_to(x - 20, 738 + 16 * e, x + 20, 738 + 16 * e, x + 50, 712); c.curve_to(x + 20, 728, x - 20, 728, x - 50, 712); fill(c, "#050202", keep=True); stroke(c, "#050202", 7)
    for x, k, l in ((225, "maa", L[0]), (530, "papa", L[1]), (835, "it", L[2])): head(x, k, 0)
    for x, col, d in ((225, "#7a2036", 0), (530, "#5b4528", 1), (835, "#1d4a78", 2)):
        b = 6 * math.sin(t * 1.6 + d) if d < 2 else 0  # the third one does not breathe
        c.move_to(x - 152, 1900); c.curve_to(x - 160, 1300, x - 158, 1000, x - 140, 850 + b); c.curve_to(x - 60, 800 + b, x + 60, 800 + b, x + 140, 850 + b); c.curve_to(x + 158, 1000, x + 160, 1300, x + 152, 1900); fill(c, col, keep=True); stroke(c, "#04070a", 5, .6)
        for i in range(6): c.move_to(x - 146, 950 + i * 130); c.curve_to(x - 50, 985 + i * 130, x + 50, 925 + i * 130, x + 146, 960 + i * 130)
        stroke(c, "#ffffff", 5, .12)
    for x, l, kd in ((225, L[0], 0), (530, L[1], 0)):
        on = prog(t, l, .2) * (1 - prog(t, L[2] - .05, .2))
        if on > 0: glow(c, x, 660, 230, "#ffe2a0", .35 * on)


def rain(c, t, a=.35, n=90):
    rng = np.random.default_rng(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(n):
        x, y, v, l = rng.uniform(-100, 1250), rng.uniform(0, 2100), rng.uniform(1900, 2700), rng.uniform(50, 110); yy = (y + v * t) % 2100 - 100
        c.move_to(x - yy * .08, yy); c.line_to(x - yy * .08 - l * .08, yy + l)
    stroke(c, "#bcd9e6", 3, a)
def boy_back(c, t, x, y, k):
    """Wet boy from behind, feet at y."""
    c.save(); c.translate(x, y); c.scale(k, k)
    ell(c, 0, 6, 150, 26); fill(c, "#000000", .6)
    for s in (-1, 1):
        c.move_to(s * 18, -250); c.line_to(s * 28, -10); c.line_to(s * 78, -10); c.line_to(s * 84, -250); c.close_path(); fill(c, "#22201f"); ell(c, s * 52, -4, 34, 15); fill(c, "#6a7f7b")
    c.move_to(-100, -230); c.curve_to(-124, -420, -136, -520, -86, -566); c.curve_to(-40, -590, 40, -590, 86, -566); c.curve_to(136, -520, 124, -420, 100, -230); c.close_path(); fill(c, "#1d4467")
    for s in (-1, 1): c.move_to(s * 98, -530); c.curve_to(s * 136, -440, s * 134, -350, s * 126, -270); c.set_line_cap(cairo.LINE_CAP_ROUND); stroke(c, "#193a59", 44); ell(c, s * 125, -250, 21, 30); fill(c, "#6a7f7b")
    c.rectangle(-32, -612, 64, 60); fill(c, "#5c716d"); ell(c, 0, -690, 88, 100); fill(c, "#080a0b")
    for s in (-1, 1): ell(c, s * 88, -676, 14, 24); fill(c, "#5c716d")
    for i in range(7): xx = -66 + i * 22; c.move_to(xx, -640); c.line_to(xx + 4, -590 + 9 * (i % 3)); stroke(c, "#080a0b", 12)
    for i in range(5): u = (t * .8 + i * .23) % 1; ell(c, (-110, -60, 20, 70, 118)[i], lerp(-300, 0, u * u), 5, 11); fill(c, "#cfeaf2", .7)
    c.restore()


def s_outside(c, t):
    a = START["outside"]; off = q("outside", 1, .55)
    cam(c, lerp(1.10, 1.0, prog(t, a, 4)), 540, 1000)
    doorway(c, t, light=.9, lamp=False)
    c.rectangle(-300, -300, 1800, 2600); fill(c, "#07182a", .38)
    glow(c, 540, 1010, 420, "#ffc066", .42, 1.1, .25)
    n = prog(t, off, .4)
    for k, x in (("papa", 108), ("maa", 305)): pair(c, k, x, PY, .92, t=t)
    boy_back(c, t, 525, 1135, 1.02)
    pair(c, "me", 730, PY, .92, t=t)
    if n > 0: glow(c, 948, PY, 230, "#d4202a", .5 * n, 1, .7); pair(c, "wet", 948, lerp(PY - 50, PY, n), .92, n, t=t)
    rain(c, t)


def s_door2(c, t):
    a = START["door2"]; n0, n1 = CUE["door2"][1][1:3]; N = [lerp(n0, n1, f) for f in (0, .28, .56, .84)]; never = q("door2", 2, .42); shut = prog(t, never + .6, .9)
    cam(c, lerp(1.0, 1.08, prog(t, a, 6)), 540, 1120)
    doorway(c, t, light=lerp(1, .0001, shut), gap=lerp(1, 0, shut), lamp=False)
    glow(c, 590, 1150, 620, "#ffb050", .55 * (1 - shut), 1, .45)
    if shut < .98:  # Maa looking out, only a shape against the light
        c.save(); g = 1 - shut; x0, x1 = 320 + 220 * (1 - .18 * g), 760 - 220 * (1 - .55 * g); c.rectangle(x0, 262, x1 - x0, 748); c.clip(); c.translate(588, 560); ell(c, 0, 0, 82, 104); fill(c, "#1b0a0c"); c.move_to(-150, 470); c.curve_to(-150, 160, -110, 60, -60, 20); c.line_to(60, 20); c.curve_to(120, 80, 150, 180, 150, 470); fill(c, "#1b0a0c"); c.restore()
    # my shadow, from where the camera stands
    c.save(); c.translate(820, 1900); c.scale(1, .62); c.move_to(-170, 200); c.curve_to(-160, -240, -130, -420, -70, -470); c.line_to(70, -470); c.curve_to(130, -420, 160, -240, 170, 200); fill(c, "#000000", .55); ell(c, 0, -560, 84, 110); fill(c, "#000000", .55); c.restore()
    c.rectangle(-300, -300, 1800, 2600); fill(c, "#030a12", .15 + .5 * shut)
    for i, (k, x) in enumerate(POS):
        p = pop(t, N[i]); r = k == "wet"
        if r: glow(c, x, PY, 270, "#d4202a", .55 * min(max(p, 0), 1) + .2 * shut, 1, .7)
        dim = 1 - .6 * shut if not r else 1
        pair(c, k, x, PY, 1 + (.10 * min(p, 1) if r else 0), dim, t=t)
        if p > 0: num(c, str(i + 1), x, PY - 158, 108 if r else 82, "#ff3b36" if r else "#ffffff", 1 if r else 1 - shut, p)


def s_card(c, t):
    grad(c, 0, H, [(0, "#070404"), (.5, "#14080a"), (1, "#030202")]); glow(c, 540, 1120, 620, "#8c1420", .55, 1, .7)
    pair(c, "wet", 540, 1120, 2.0 + .04 * math.sin(t * 3), prog(t, END, .4), t=t)


SCENES = [(START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
SCENES[0] = (0.0, s_door1)
# ------------------------------------------------------------------ frame + finishing
_y, _x = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_x - W / 2) / (W * .78)) ** 2 + ((_y - H * .48) / (H * .66)) ** 2)
VIG = cv2.merge([(np.clip(1.06 - .62 * np.clip(_r - .28, 0, None) ** 1.4, .25, 1) * 255).astype(np.uint8)] * 3)
_rng = np.random.default_rng(1)
def _paper():
    n = np.zeros((H, W), np.float32)
    for g, a in ((12, 1.), (40, .6), (160, .5)): n += a * cv2.resize(_rng.random((g * 16 // 9, g)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    n = (n - n.mean()) / n.std(); return cv2.merge([np.clip(235 + 11 * n, 190, 255).astype(np.uint8)] * 3)
MASK = cv2.multiply(VIG, _paper(), scale=1 / 235)
GRAIN = [cv2.merge([_rng.integers(0, 13, (H, W), np.uint8)] * 3) for _ in range(6)]
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); buf = np.ndarray((H, W, 4), np.uint8, surf.get_data())


def frame(i):
    t = i / FPS; k = max(j for j, (s, _) in enumerate(SCENES) if s <= t + 1e-6); s0 = SCENES[k][0]
    c = cairo.Context(surf); c.set_source_rgb(0, 0, 0); c.paint(); c.save(); SCENES[k][1](c, t); c.restore(); surf.flush()
    im = cv2.multiply(cv2.cvtColor(buf, cv2.COLOR_BGRA2BGR), MASK, scale=1 / 235)
    im = cv2.add(im, GRAIN[i % 6])
    d = t - s0
    if k and d < .16: im = cv2.convertScaleAbs(im, alpha=.35 + .65 * d / .16)  # quick dip at each cut
    return im


if __name__ == "__main__":
    if sys.argv[1] == "--stills":
        ims = [cv2.resize(frame(int(float(x) * FPS)), (360, 640), interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]
        for im, x in zip(ims, sys.argv[3:]): cv2.putText(im, x, (6, 26), 0, .8, (0, 255, 255), 2)
        while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(ims[r:r + 6]) for r in range(0, len(ims), 6)])); sys.exit()

    out = sys.argv[1]
    # ---------------- captions
    HOT = {"चार", "चौथी", "गीली…", "मिट्टी", "मत", "छूना।", "कुएँ", "तीन", "ग़ायब", "नीचे", "मेरी", "जगह", "वो।", "मैं?", "चार।", "छूती।", "वाली।"}
    def at(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding"]
    for n, sz, col, ol, al, mv in (("Cap", 114, "&H00FFFFFF", 7, 5, 0), ("Ghost", 114, "&H003A3AF0", 7, 5, 0), ("Head", 46, "&H00D8D8D8", 4, 8, 60), ("Hook", 160, "&H00FFFFFF", 12, 5, 0), ("Card", 84, "&H00FFFFFF", 7, 5, 0)):
        L.append(f"Style: {n},Hind,{sz},{col},&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,{ol},3,{al},60,60,{mv},1")
    L += ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    def ev(a, b, st, tx, lay=1): L.append(f"Dialogue: {lay},{at(a)},{at(b)},{st},,0,0,0,,{tx}")
    ev(0, END, "Head", "ANDHERA FILES  •  चौथी चप्पल", 0)
    for j, (tx, y, col) in enumerate((("3 लोग…", 480, ""), ("4 जोड़ी चप्पल?", 660, r"\c&H002828E6&"))):
        ev(0, 2.3, "Hook", "{\\pos(540,%d)%s\\fad(0,200)}%s" % (y, col.replace("\\\\", "\\"), tx), 3)
    for sid in IDS:
        for tx, a, b, gh in CUE[sid]:
            words = tx.split(); chunks, cur = [], []
            for w in words:
                cur.append(w)
                if len(cur) >= 3 or re.search(r"[।?!,…]$", w): chunks.append(cur); cur = []
            if cur: chunks.append(cur)
            wt = [max(len(" ".join(x)), 4) for x in chunks]; ct = a
            for ci, (ch, w) in enumerate(zip(chunks, wt)):
                d = (b - a) * w / sum(wt); e = ct + d + (.25 if ci == len(chunks) - 1 else 0)
                body = " ".join(x if gh or x not in HOT else "{\\c&H0030C8FF&}" + x + "{\\c&H00FFFFFF&}" for x in ch)
                ev(ct, e, "Ghost" if gh else "Cap", "{\\pos(540,1440)\\fscx112\\fscy112\\t(0,90,\\fscx100\\fscy100)}" + body); ct += d
    ev(END + .15, TOTAL, "Hook", "{\\pos(540,430)\\fad(200,0)}चौथी चप्पल")
    ev(END + .35, TOTAL, "Card", "{\\pos(540,640)\\fad(200,0)}आज रात… अपने घर की")
    ev(END + .35, TOTAL, "Card", "{\\pos(540,745)\\fad(200,0)}चप्पलें गिनना।")
    ev(END + .9, TOTAL, "Card", "{\\pos(540,1430)\\fad(200,0)\\c&H0030C8FF&}कितनी निकलीं? कमेंट करो")
    open(f"{CACHE}/subs.ass", "w", encoding="utf-8").write("\n".join(L) + "\n")

    # ---------------- sound
    N = int(TOTAL * SR) + 1; fx = np.zeros(N, np.float32); R = np.random.default_rng(5)
    from scipy.signal import butter, sosfilt
    def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
    def add(t, x, g=1.):
        i = int(t * SR); x = x[:max(N - i, 0)]; fx[i:i + len(x)] += (x * g).astype(np.float32)
    def T(d): return np.arange(int(d * SR)) / SR
    def boom(d=1.4, f=46): x = T(d); return np.sin(2 * np.pi * f * x * (1 + .25 * np.exp(-x * 9))) * np.exp(-x / (d * .28))
    def tick(): x = T(.16); return (np.sin(2 * np.pi * 620 * x) + .5 * np.sin(2 * np.pi * 940 * x)) * np.exp(-x / .022)
    def drip(): x = T(.22); return np.sin(2 * np.pi * (700 * x + 2600 * x * x)) * np.exp(-x / .045)
    def step(): x = T(.28); return band(R.standard_normal(len(x)), 250, 2600) * np.exp(-((x - .05) / .05) ** 2) * 1.4 + np.sin(2 * np.pi * 75 * x) * np.exp(-x / .05) * .7
    def splash(): x = T(1.3); return band(R.standard_normal(len(x)), 350, 5200) * np.exp(-x / .28) + .9 * boom(1.3, 70)
    def sting(): x = T(1.5); return band(R.standard_normal(len(x)), 900, 6500) * np.exp(-x / .16) * 1.1 + sum(np.sin(2 * np.pi * f * x + 4 * np.sin(2 * np.pi * 7 * x)) for f in (622, 659, 932, 987)) * np.exp(-x / .5) * .28 + 1.1 * boom(1.5, 42)
    for i in range(3): add(.55 + i * .30, tick(), .30)
    add(q("door1", 1, .48), boom(), .65); add(q("door1", 1, .48), tick(), .3)
    for i in range(3): add(START["wet"] + .95 + i * 1.5, audio_fx.reverb(drip(), 1., .4, .4), .45)
    add(q("maa", 2) - .3, boom(1.6, 40), .5)
    th = q("well", 0, .70); w = T(.9); add(th, band(R.standard_normal(len(w)), 300, 1500) * np.sin(np.pi * w / .9) ** 2, .25)
    add(th + .95, audio_fx.reverb(splash(), 2., .7, .45), .7)
    for k, f in enumerate((0, .30)): add(q("morning", 3, f), tick(), .28)
    add(q("morning", 3, .62), boom(), .7); add(START["missing"], boom(1.8, 40), .55)
    for i in range(7): add(START["missing"] + .25 + i * .24, step(), .22)
    for i in range(8): add(START["gap"] + .1 + i * .28, step(), .22 + .05 * i)
    pk, st = q("gap", 1, .15), q("gap", 2) - .1
    for i in range(5): add(lerp(pk + .2, st - .02, i / 4), step(), .75)
    eye = CUE["gap"][2][2] + .35; add(eye, audio_fx.reverb(sting(), 2., .7, .3), 1.0)
    add(q("whisper", 1, .55), boom(1.6, 40), .45); add(q("bed", 1, .70), audio_fx.reverb(sting(), 2., .7, .3), .5)
    a, b = START["outside"], START["door2"] + 1.; x = T(b - a); add(a, band(R.standard_normal(len(x)), 700, 7000) * np.clip(np.minimum(x / .3, (b - a - x) / 1.), 0, 1), .10)
    n0, n1 = CUE["door2"][1][1:3]
    for i, f in enumerate((0, .28, .56)): add(lerp(n0, n1, f), tick(), .32)
    add(lerp(n0, n1, .84), boom(), .7)
    sh = q("door2", 2, .42) + .6; x = T(.85); add(sh, band(np.sign(np.sin(2 * np.pi * (70 * x + 26 * np.sin(2 * np.pi * 1.1 * x)))), 300, 1500) * np.sin(np.pi * x / .85), .10); add(sh + .85, boom(1.2, 60), .9); add(sh + .85, step(), .8)
    sf.write(f"{CACHE}/fx.wav", np.clip(fx * .8, -1, 1), SR)
    mus = audio_fx.score(TOTAL, sorted([START[i] for i in IDS if i != "door1"]), START["outside"], seed=14)[:N]
    tt = np.arange(len(mus)) / SR; duck = 1 - .85 * np.clip((tt - (eye - 1.4)) / .9, 0, 1) * (tt < eye + .2)  # hush before the eyes
    sf.write(f"{CACHE}/mus.wav", mus * duck[:, None], SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{CACHE}/voice.wav", "-i", f"{CACHE}/mus.wav", "-i", f"{CACHE}/fx.wav", "-filter_complex",
        "[0:a]aformat=channel_layouts=stereo:sample_rates=48000,apad,asplit=2[v][key];[1:a]aresample=48000,volume=0.5[m];[m][key]sidechaincompress=threshold=0.04:ratio=4:attack=30:release=450[md];"
        "[2:a]aformat=channel_layouts=stereo:sample_rates=48000,volume=0.75[f];[md][f][v]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.95[a]",
        "-map", "[a]", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.2f}", f"{CACHE}/mix.m4a"], check=True)
    # ---------------- picture
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{CACHE}/mix.m4a",
        "-vf", f"ass={CACHE}/subs.ass:fontsdir={HERE}/fonts", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-maxrate", "8M", "-bufsize", "16M",
        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
