#!/usr/bin/env python3
"""Draw the stylised night illustrations for series/lucknow (no AI image service needed).

usage: python3 tools/lucknow_art.py <out_dir> [name ...]
"""
import math, os, sys
import numpy as np
import cv2
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1820
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DEVA = os.path.join(HERE, "fonts", "HindDeva-Bold.ttf")
FONT_LAT = os.path.join(HERE, "fonts", "HindLatin-Bold.ttf")


# ---------- helpers ----------
def new():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


def rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def vgrad(c, stops, y0=0, y1=H, x0=0, x1=W):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, col in stops:
        g.add_color_stop_rgb(o, *rgb(col))
    c.set_source(g); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.fill()


def glow(c, x, y, r, col, a=1.0, sx=1.0, sy=1.0):
    c.save(); c.translate(x, y); c.scale(sx, sy)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r)
    cr, cg, cb = rgb(col)
    g.add_color_stop_rgba(0, cr, cg, cb, a)
    g.add_color_stop_rgba(0.35, cr, cg, cb, a * 0.45)
    g.add_color_stop_rgba(1, cr, cg, cb, 0)
    c.set_source(g); c.arc(0, 0, r, 0, 2 * math.pi); c.fill(); c.restore()


def fill(c, col, a=1.0):
    c.set_source_rgba(*rgb(col), a); c.fill()


def poly(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()


def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def ellipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()


def to_np(s):
    a = np.ndarray((H, W, 4), np.uint8, s.get_data()).copy()
    return a[:, :, :3].copy()  # BGR order (cairo is BGRA little-endian)


def noise_field(seed, cells=(18, 32), octaves=3):
    rng = np.random.default_rng(seed)
    acc = np.zeros((H, W), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        gw, gh = cells[0] * 2 ** o, cells[1] * 2 ** o
        n = rng.random((gh, gw)).astype(np.float32)
        acc += cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp; amp *= 0.5
    acc /= tot
    return np.clip((acc - acc.min()) / (np.ptp(acc) + 1e-6), 0, 1)


def fog(img, seed, strength=0.35, y0=0, y1=H, col=(150, 150, 140), ramp=True):
    n = noise_field(seed)
    mask = np.zeros((H, W), np.float32)
    band = np.zeros(H, np.float32)
    ys = np.arange(H)
    inb = (ys >= y0) & (ys < y1)
    if ramp:
        mid = (y0 + y1) / 2; half = (y1 - y0) / 2
        band[inb] = 1 - np.abs(ys[inb] - mid) / half
    else:
        band[inb] = 1
    mask = n * band[:, None] * strength
    m3 = mask[:, :, None]
    out = img.astype(np.float32) * (1 - m3) + np.array(col, np.float32)[None, None, :] * m3
    return np.clip(out, 0, 255).astype(np.uint8)


def soft(img, k=3):
    return cv2.GaussianBlur(img, (0, 0), k)


def bloom(img, thresh=170, k=25, amt=0.6):
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = cv2.threshold(small, thresh, 255, cv2.THRESH_TOZERO)[1]
    hi = cv2.GaussianBlur(hi, (0, 0), k / 4)
    hi = cv2.resize(hi, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.addWeighted(img, 1.0, hi, amt, 0)


def text(img, xy, s, size, col=(255, 255, 255), deva=True, anchor="la"):
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_DEVA if deva else FONT_LAT, size)
    d.text(xy, s, font=f, fill=col, anchor=anchor)
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


# ---------- figures ----------
def girl(c, cx, base, h, glow_a=0.55, suit="#dfe3e6", skin="#bdb6ad", hair="#07070a"):
    """Standing woman in a white salwar suit, long open hair, bare feet. base = feet y."""
    top = base - h
    u = h / 100.0
    glow(c, cx, top + 50 * u, 70 * u, "#cfd8e0", glow_a * 0.5, 0.7, 1.2)
    # hair behind (long, to the waist)
    c.move_to(cx - 7 * u, top + 2 * u)
    c.curve_to(cx - 15 * u, top + 10 * u, cx - 14 * u, top + 35 * u, cx - 13 * u, top + 52 * u)
    c.line_to(cx + 13 * u, top + 52 * u)
    c.curve_to(cx + 14 * u, top + 35 * u, cx + 15 * u, top + 10 * u, cx + 7 * u, top + 2 * u)
    c.close_path(); fill(c, hair)
    # salwar legs
    poly(c, [(cx - 8 * u, top + 60 * u), (cx - 1 * u, top + 60 * u), (cx - 2 * u, top + 96 * u), (cx - 7 * u, top + 96 * u)]); fill(c, suit)
    poly(c, [(cx + 1 * u, top + 60 * u), (cx + 8 * u, top + 60 * u), (cx + 7 * u, top + 96 * u), (cx + 2 * u, top + 96 * u)]); fill(c, suit)
    # bare feet
    ellipse(c, cx - 4.5 * u, top + 98 * u, 3.2 * u, 1.6 * u); fill(c, skin)
    ellipse(c, cx + 4.5 * u, top + 98 * u, 3.2 * u, 1.6 * u); fill(c, skin)
    poly(c, [(cx - 6 * u, top + 95 * u), (cx - 3 * u, top + 95 * u), (cx - 3 * u, top + 98 * u), (cx - 6 * u, top + 98 * u)]); fill(c, skin)
    poly(c, [(cx + 3 * u, top + 95 * u), (cx + 6 * u, top + 95 * u), (cx + 6 * u, top + 98 * u), (cx + 3 * u, top + 98 * u)]); fill(c, skin)
    # kurta (flared)
    c.move_to(cx - 9 * u, top + 17 * u)
    c.curve_to(cx - 11 * u, top + 30 * u, cx - 12 * u, top + 50 * u, cx - 15 * u, top + 66 * u)
    c.line_to(cx + 15 * u, top + 66 * u)
    c.curve_to(cx + 12 * u, top + 50 * u, cx + 11 * u, top + 30 * u, cx + 9 * u, top + 17 * u)
    c.close_path(); fill(c, suit)
    # arms hanging
    for sgn in (-1, 1):
        poly(c, [(cx + sgn * 9 * u, top + 18 * u), (cx + sgn * 12.5 * u, top + 20 * u), (cx + sgn * 13.5 * u, top + 48 * u), (cx + sgn * 11 * u, top + 48 * u)]); fill(c, suit)
        ellipse(c, cx + sgn * 12.3 * u, top + 51 * u, 1.8 * u, 3.2 * u); fill(c, skin)
    # neck + head
    poly(c, [(cx - 2 * u, top + 11 * u), (cx + 2 * u, top + 11 * u), (cx + 2.5 * u, top + 17 * u), (cx - 2.5 * u, top + 17 * u)]); fill(c, skin)
    ellipse(c, cx, top + 7 * u, 5 * u, 6.5 * u); fill(c, skin)
    # dupatta across chest
    c.set_line_width(3 * u); c.set_source_rgba(*rgb("#f1f3f4"), 0.9)
    c.move_to(cx - 9 * u, top + 19 * u); c.curve_to(cx - 2 * u, top + 28 * u, cx + 4 * u, top + 26 * u, cx + 9 * u, top + 19 * u); c.stroke()
    # hair in front: crown + strands over the face and shoulders
    c.move_to(cx - 6 * u, top + 9 * u)
    c.curve_to(cx - 6 * u, top - 1 * u, cx + 6 * u, top - 1 * u, cx + 6 * u, top + 9 * u)
    c.curve_to(cx + 3 * u, top + 4 * u, cx - 3 * u, top + 4 * u, cx - 6 * u, top + 9 * u)
    c.close_path(); fill(c, hair)
    for x0, w0, L in [(-6.5, 3.2, 40), (3.3, 3.2, 42), (-1.8, 2.2, 16), (0.6, 1.4, 13)]:
        c.move_to(cx + x0 * u, top + 3 * u)
        c.curve_to(cx + (x0 - 1) * u, top + 15 * u, cx + (x0 + 1) * u, top + 25 * u, cx + (x0 + w0 / 2) * u, top + L * u)
        c.curve_to(cx + (x0 + w0 + 1) * u, top + 25 * u, cx + (x0 + w0) * u, top + 15 * u, cx + (x0 + w0) * u, top + 3 * u)
        c.close_path(); fill(c, hair)


def auto_side(c, x, base, s, body="#1f5a2c", stripe="#d9b21c", hood="#0b0b0b", lights=True):
    """Indian auto-rickshaw, side view facing left. x = front, base = ground, s = length."""
    u = s / 100.0
    if lights:
        glow(c, x - 10 * u, base - 30 * u, 70 * u, "#ffe9b0", 0.8, 1.6, 0.6)
    # canopy
    c.move_to(x + 12 * u, base - 46 * u)
    c.curve_to(x + 15 * u, base - 74 * u, x + 30 * u, base - 80 * u, x + 55 * u, base - 80 * u)
    c.curve_to(x + 85 * u, base - 80 * u, x + 98 * u, base - 72 * u, x + 100 * u, base - 46 * u)
    c.close_path(); fill(c, hood)
    # body
    c.move_to(x + 2 * u, base - 10 * u)
    c.curve_to(x, base - 25 * u, x + 4 * u, base - 44 * u, x + 13 * u, base - 50 * u)
    c.line_to(x + 22 * u, base - 50 * u); c.line_to(x + 26 * u, base - 28 * u)
    c.line_to(x + 60 * u, base - 28 * u); c.line_to(x + 64 * u, base - 50 * u)
    c.line_to(x + 99 * u, base - 50 * u)
    c.curve_to(x + 102 * u, base - 35 * u, x + 101 * u, base - 18 * u, x + 98 * u, base - 10 * u)
    c.close_path(); fill(c, body)
    poly(c, [(x + 3 * u, base - 22 * u), (x + 99 * u, base - 22 * u), (x + 99 * u, base - 18 * u), (x + 2 * u, base - 18 * u)]); fill(c, stripe)
    # windscreen frame + open side
    poly(c, [(x + 12 * u, base - 50 * u), (x + 15 * u, base - 72 * u), (x + 18 * u, base - 72 * u), (x + 16 * u, base - 50 * u)]); fill(c, "#2a2a2a")
    # wheels
    for wx in (x + 12 * u, x + 82 * u):
        c.arc(wx, base - 7 * u, 8 * u, 0, 2 * math.pi); fill(c, "#050505")
        c.arc(wx, base - 7 * u, 3.5 * u, 0, 2 * math.pi); fill(c, "#3a3a3a")
    if lights:
        ellipse(c, x + 1.5 * u, base - 34 * u, 2 * u, 3 * u); fill(c, "#fff6d8")
        glow(c, x + 97 * u, base - 28 * u, 8 * u, "#ff2a1a", 0.9)


def auto_rear(c, cx, base, s, lit_inside=True):
    """Auto-rickshaw seen from behind. s = width."""
    u = s / 100.0
    glow(c, cx - 38 * u, base - 30 * u, 22 * u, "#ff1e10", 0.9)
    glow(c, cx + 38 * u, base - 30 * u, 22 * u, "#ff1e10", 0.9)
    # canopy dome
    c.move_to(cx - 50 * u, base - 70 * u)
    c.curve_to(cx - 50 * u, base - 125 * u, cx + 50 * u, base - 125 * u, cx + 50 * u, base - 70 * u)
    c.close_path(); fill(c, "#0c0c0c")
    # rear window with passenger
    rrect(c, cx - 30 * u, base - 106 * u, 60 * u, 26 * u, 8 * u)
    c.set_source_rgba(*rgb("#3a2a12" if lit_inside else "#111"), 1); c.fill()
    if lit_inside:
        ellipse(c, cx - 8 * u, base - 90 * u, 6 * u, 7 * u); fill(c, "#050505")
        poly(c, [(cx - 20 * u, base - 80 * u), (cx + 4 * u, base - 80 * u), (cx + 2 * u, base - 86 * u), (cx - 18 * u, base - 86 * u)]); fill(c, "#050505")
    # body
    rrect(c, cx - 52 * u, base - 72 * u, 104 * u, 58 * u, 10 * u); fill(c, "#1d4f27")
    poly(c, [(cx - 52 * u, base - 50 * u), (cx + 52 * u, base - 50 * u), (cx + 52 * u, base - 45 * u), (cx - 52 * u, base - 45 * u)]); fill(c, "#c9a419")
    rrect(c, cx - 14 * u, base - 40 * u, 28 * u, 12 * u, 2 * u); fill(c, "#d8d2b8")  # number plate
    for sx in (-1, 1):
        ellipse(c, cx + sx * 38 * u, base - 30 * u, 6 * u, 4 * u); fill(c, "#ff5a40")
        rrect(c, cx + sx * 46 * u - 7 * u, base - 18 * u, 14 * u, 18 * u, 5 * u); fill(c, "#050505")


def man_back(c, cx, base, h, col="#050506"):
    """Head and shoulders of a man seen from behind; base = bottom of frame."""
    u = h / 100.0
    c.move_to(cx - 50 * u, base)
    c.curve_to(cx - 50 * u, base - 40 * u, cx - 40 * u, base - 55 * u, cx - 14 * u, base - 60 * u)
    c.line_to(cx - 10 * u, base - 72 * u)
    c.curve_to(cx - 22 * u, base - 80 * u, cx - 22 * u, base - 115 * u, cx, base - 116 * u)
    c.curve_to(cx + 22 * u, base - 115 * u, cx + 22 * u, base - 80 * u, cx + 10 * u, base - 72 * u)
    c.line_to(cx + 14 * u, base - 60 * u)
    c.curve_to(cx + 40 * u, base - 55 * u, cx + 50 * u, base - 40 * u, cx + 50 * u, base)
    c.close_path(); fill(c, col)


def lamp_post(c, x, ytop, ybase, arm=60, col="#ffb347", a=0.9):
    c.set_source_rgb(*rgb("#0a0a0a")); c.set_line_width(9)
    c.move_to(x, ybase); c.line_to(x, ytop); c.curve_to(x, ytop - 30, x + arm * 0.5, ytop - 30, x + arm, ytop - 20); c.stroke()
    glow(c, x + arm, ytop - 12, 260, col, a * 0.5)
    glow(c, x + arm, ytop - 12, 40, "#fff1c8", a)


def road(c, hy, vx, bw, col="#16161a", dash=True, wet=False):
    poly(c, [(vx - 6, hy), (vx + 6, hy), (W / 2 + bw / 2, H), (W / 2 - bw / 2, H)]); fill(c, col)
    if dash:
        c.set_source_rgba(*rgb("#c9c2a0"), 0.55)
        n = 9
        for i in range(n):
            t0 = (i / n) ** 2; t1 = ((i + 0.45) / n) ** 2
            y0 = hy + (H - hy) * t0; y1 = hy + (H - hy) * t1
            x0 = vx + (W / 2 - vx) * t0; x1 = vx + (W / 2 - vx) * t1
            w0 = 2 + 16 * t0; w1 = 2 + 16 * t1
            poly(c, [(x0 - w0 / 2, y0), (x0 + w0 / 2, y0), (x1 + w1 / 2, y1), (x1 - w1 / 2, y1)]); c.fill()


def skyline(c, base, col="#07080c"):
    """Lucknow-ish skyline: domes, minarets, the Rumi Darwaza style gate."""
    # gate
    gx = W * 0.5
    poly(c, [(gx - 210, base), (gx - 210, base - 330), (gx - 150, base - 420), (gx + 150, base - 420), (gx + 210, base - 330), (gx + 210, base)]); fill(c, col)
    for k in range(-3, 4):
        c.move_to(gx + k * 55 - 8, base - 420); c.line_to(gx + k * 55, base - 470); c.line_to(gx + k * 55 + 8, base - 420); c.close_path(); fill(c, col)
    # arch opening (sky shows through)
    c.move_to(gx - 70, base); c.line_to(gx - 70, base - 200)
    c.curve_to(gx - 70, base - 300, gx + 70, base - 300, gx + 70, base - 200); c.line_to(gx + 70, base); c.close_path()
    c.set_source_rgba(*rgb("#1a2235"), 1); c.fill()
    # minarets
    for mx, mh in [(gx - 360, 520), (gx + 360, 560), (gx - 460, 380), (gx + 470, 400)]:
        poly(c, [(mx - 14, base), (mx - 10, base - mh), (mx + 10, base - mh), (mx + 14, base)]); fill(c, col)
        ellipse(c, mx, base - mh - 10, 18, 22); fill(c, col)
        c.move_to(mx - 3, base - mh - 28); c.line_to(mx, base - mh - 60); c.line_to(mx + 3, base - mh - 28); c.close_path(); fill(c, col)
    # domes / buildings
    for dx, dw, dh in [(gx - 300, 160, 230), (gx + 300, 170, 250)]:
        poly(c, [(dx - dw / 2, base), (dx - dw / 2, base - dh), (dx + dw / 2, base - dh), (dx + dw / 2, base)]); fill(c, col)
        ellipse(c, dx, base - dh, dw * 0.38, dw * 0.42); fill(c, col)
        c.move_to(dx - 3, base - dh - dw * 0.4); c.line_to(dx, base - dh - dw * 0.62); c.line_to(dx + 3, base - dh - dw * 0.4); c.close_path(); fill(c, col)
    poly(c, [(0, base), (0, base - 150), (110, base - 150), (110, base - 210), (200, base - 210), (200, base)]); fill(c, col)
    poly(c, [(W, base), (W, base - 170), (W - 120, base - 170), (W - 120, base - 120), (W - 190, base - 120), (W - 190, base)]); fill(c, col)


# ---------- scenes ----------
def s_lucknow_night():
    s, c = new()
    vgrad(c, [(0, "#05070d"), (0.45, "#0f1626"), (0.62, "#2a2a33"), (1, "#0a0a0c")])
    glow(c, 760, 300, 260, "#c8d2e8", 0.25); c.arc(760, 300, 46, 0, 2 * math.pi); fill(c, "#dfe4ee", 0.9)
    skyline(c, 1150)
    poly(c, [(0, 1150), (W, 1150), (W, H), (0, H)]); fill(c, "#0b0b0e")
    road(c, 1150, 512, 1500, "#141418")
    lamp_post(c, 120, 1020, 1400, 70); lamp_post(c, 900, 1050, 1350, -70, a=0.6)
    img = to_np(s)
    img = fog(img, 1, 0.55, 950, 1450, (120, 115, 105))
    return bloom(img)


def s_hazratganj():
    s, c = new()
    vgrad(c, [(0, "#06070a"), (0.5, "#151820"), (1, "#0b0b0d")])
    # colonnade of shuttered shops on both sides, perspective
    for side in (-1, 1):
        for i in range(7):
            t = i / 7
            x = 512 + side * (90 + 420 * t ** 1.4)
            top = 980 - 520 * t ** 1.2; bot = 1180 + 480 * t ** 1.2
            w = 40 + 160 * t
            poly(c, [(x, top), (x + side * w, top - 20 * t), (x + side * w, bot + 30 * t), (x, bot)]); fill(c, "#121317")
            # shutter lines
            c.set_source_rgba(0.25, 0.25, 0.27, 0.6); c.set_line_width(1 + 2 * t)
            for k in range(8):
                yy = top + 40 + (bot - top - 40) * k / 8
                c.move_to(x, yy); c.line_to(x + side * w, yy); c.stroke()
            # arch above
            c.move_to(x, top); c.curve_to(x, top - 60 * (0.3 + t), x + side * w, top - 60 * (0.3 + t), x + side * w, top - 20 * t)
            c.set_source_rgb(*rgb("#08080a")); c.set_line_width(6 + 10 * t); c.stroke()
    road(c, 1100, 512, 900, "#18181c", dash=False)
    lamp_post(c, 230, 760, 1500, 60); lamp_post(c, 800, 860, 1300, -50, a=0.7)
    # lone man walking away with a bag
    man_back(c, 520, 1360, 160)
    poly(c, [(460, 1360), (580, 1360), (575, 1560), (465, 1560)]); fill(c, "#050506")
    poly(c, [(470, 1560), (505, 1560), (500, 1700), (478, 1700)]); fill(c, "#050506")
    poly(c, [(535, 1560), (570, 1560), (566, 1700), (544, 1700)]); fill(c, "#050506")
    rrect(c, 560, 1300, 50, 90, 10); fill(c, "#0a0a0b")
    img = to_np(s)
    img = fog(img, 2, 0.35, 700, 1300, (110, 120, 135))
    return bloom(img)


def s_auto_stop():
    s, c = new()
    vgrad(c, [(0, "#040508"), (0.55, "#121520"), (1, "#09090b")])
    poly(c, [(0, 1250), (W, 1250), (W, H), (0, H)]); fill(c, "#121215")
    lamp_post(c, 820, 650, 1250, -90)
    glow(c, 700, 1300, 420, "#ffb347", 0.25, 1.4, 0.4)
    auto_side(c, 150, 1300, 640)
    # driver silhouette inside
    ellipse(c, 300, 1035, 26, 30); fill(c, "#030303")
    # Aarav standing by it
    man_back(c, 880, 1250, 120)
    poly(c, [(830, 1250), (930, 1250), (925, 1420), (835, 1420)]); fill(c, "#040405")
    poly(c, [(840, 1420), (875, 1420), (872, 1540), (848, 1540)]); fill(c, "#040405")
    poly(c, [(888, 1420), (922, 1420), (918, 1540), (895, 1540)]); fill(c, "#040405")
    img = to_np(s)
    img = fog(img, 3, 0.3, 800, 1400, (110, 110, 100))
    return bloom(img)


def s_mirror_eyes():
    s, c = new()
    vgrad(c, [(0, "#030304"), (1, "#0a0806")])
    glow(c, 512, 820, 600, "#ff9a3a", 0.12)
    # mirror bracket
    c.set_source_rgb(*rgb("#111")); c.set_line_width(14); c.move_to(512, 0); c.line_to(512, 640); c.stroke()
    rrect(c, 112, 640, 800, 330, 60); fill(c, "#1a1a1a")
    rrect(c, 136, 662, 752, 286, 46)
    g = cairo.LinearGradient(0, 662, 0, 948)
    g.add_color_stop_rgb(0, *rgb("#2a1e12")); g.add_color_stop_rgb(1, *rgb("#0e0a07"))
    c.set_source(g); c.fill()
    # face hint + eyes in the mirror
    c.save(); rrect(c, 136, 662, 752, 286, 46); c.clip()
    glow(c, 512, 800, 300, "#a8703c", 0.35, 1.3, 0.8)
    for ex in (380, 640):
        ellipse(c, ex, 800, 70, 26); fill(c, "#d8cfbf")
        c.arc(ex + 8, 800, 22, 0, 2 * math.pi); fill(c, "#1a0e06")
        c.arc(ex + 8, 800, 9, 0, 2 * math.pi); fill(c, "#000")
        c.arc(ex + 16, 792, 4, 0, 2 * math.pi); fill(c, "#fff")
        # heavy lids
        c.move_to(ex - 80, 790); c.curve_to(ex - 30, 750, ex + 30, 750, ex + 80, 790)
        c.line_to(ex + 80, 760); c.line_to(ex - 80, 760); c.close_path(); fill(c, "#1b120b")
    poly(c, [(240, 700), (450, 735), (445, 748), (236, 716)]); fill(c, "#0d0906")
    poly(c, [(574, 748), (782, 705), (786, 721), (579, 760)]); fill(c, "#0d0906")
    c.restore()
    # glare
    c.set_source_rgba(1, 1, 1, 0.06); poly(c, [(600, 662), (700, 662), (520, 948), (420, 948)]); c.fill()
    # windshield + road below
    poly(c, [(0, 1250), (W, 1250), (W, H), (0, H)]); fill(c, "#060606")
    glow(c, 512, 1220, 520, "#ffe0a0", 0.25, 1.4, 0.35)
    img = to_np(s)
    return bloom(img, 200, 20, 0.4)


def s_auto_road():
    s, c = new()
    vgrad(c, [(0, "#04060b"), (0.5, "#0f1420"), (1, "#0a0a0c")])
    for i, x in enumerate([90, 940, 210, 820, 300, 735]):
        t = i // 2
        lamp_post(c, x, 600 + t * 120, 1000 + t * 60, (60 - t * 15) * (1 if x < 512 else -1), a=0.75 - 0.15 * t)
    road(c, 980, 512, 1700, "#141418")
    auto_rear(c, 512, 1520, 420)
    glow(c, 512, 1600, 380, "#ff2010", 0.18, 1.2, 0.3)
    img = to_np(s)
    img = fog(img, 4, 0.45, 820, 1250, (100, 100, 110))
    return bloom(img)


def s_girl_road():
    s, c = new()
    vgrad(c, [(0, "#020305"), (0.55, "#0b0f18"), (1, "#060607")])
    road(c, 900, 512, 1900, "#111114")
    # headlight beam
    g = cairo.LinearGradient(0, H, 0, 900)
    g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.35); g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0.0)
    c.set_source(g); poly(c, [(130, H), (894, H), (600, 900), (424, 900)]); c.fill()
    # trees either side
    for side in (-1, 1):
        for i in range(10):
            t = i / 10
            x = 512 + side * (160 + 380 * (1 - t))
            hh = 160 + 600 * (1 - t)
            yb = 900 + 300 * (1 - t) ** 2
            poly(c, [(x - 60 * (1 - t) - 20, yb), (x, yb - hh), (x + 60 * (1 - t) + 20, yb)]); fill(c, "#030405")
    girl(c, 512, 1230, 520, glow_a=0.7)
    img = to_np(s)
    img = fog(img, 5, 0.5, 700, 1350, (115, 120, 130))
    return bloom(soft(img, 1.2), 150, 30, 0.7)


def s_girl_close():
    s, c = new()
    vgrad(c, [(0, "#020305"), (0.6, "#0d1118"), (1, "#070708")])
    road(c, 700, 512, 2300, "#121215", dash=True)
    g = cairo.LinearGradient(0, H, 0, 700)
    g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.45); g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0.0)
    c.set_source(g); poly(c, [(0, H), (W, H), (650, 700), (374, 700)]); c.fill()
    girl(c, 512, 1780, 1380, glow_a=0.8)
    img = to_np(s)
    img = fog(img, 6, 0.4, 500, 1500, (120, 125, 135))
    # motion streaks
    img = cv2.addWeighted(img, 0.85, cv2.blur(img, (1, 25)), 0.15, 0)
    return bloom(soft(img, 1.5), 200, 30, 0.45)


def s_auto_inside():
    s, c = new()
    vgrad(c, [(0, "#020202"), (1, "#060504")])
    # windscreen view
    rrect(c, 60, 420, 904, 700, 70)
    g = cairo.LinearGradient(0, 420, 0, 1120)
    g.add_color_stop_rgb(0, *rgb("#0a0e18")); g.add_color_stop_rgb(1, *rgb("#2a2418"))
    c.set_source(g); c.fill()
    c.save(); rrect(c, 60, 420, 904, 700, 70); c.clip()
    poly(c, [(500, 820), (524, 820), (960, 1120), (64, 1120)]); fill(c, "#2c2820")
    glow(c, 512, 1000, 360, "#ffe2a0", 0.45, 1.3, 0.5)
    c.restore()
    # mirror at top centre with eyes
    rrect(c, 362, 360, 300, 110, 30); fill(c, "#151515")
    rrect(c, 374, 370, 276, 90, 24); fill(c, "#2a1d10")
    for ex in (470, 556):
        ellipse(c, ex, 415, 22, 9); fill(c, "#d2c8b6")
        c.arc(ex + 3, 415, 7, 0, 2 * math.pi); fill(c, "#000")
    # driver silhouette + handlebar
    man_back(c, 512, 1460, 460)
    c.set_source_rgb(*rgb("#0d0d0d")); c.set_line_width(30)
    c.move_to(180, 1210); c.curve_to(380, 1160, 640, 1160, 844, 1210); c.stroke()
    # canopy frame / rails
    poly(c, [(0, 0), (W, 0), (W, 340), (0, 340)]); fill(c, "#030303")
    poly(c, [(0, 340), (60, 420), (60, H), (0, H)]); fill(c, "#050505")
    poly(c, [(W, 340), (964, 420), (964, H), (W, H)]); fill(c, "#050505")
    img = to_np(s)
    return bloom(img, 170, 25, 0.5)


def s_hand_shoulder():
    s, c = new()
    vgrad(c, [(0, "#030304"), (1, "#080809")])
    glow(c, 300, 700, 700, "#7d8aa0", 0.22)
    # man's shoulder/neck from behind-left, big
    c.move_to(-50, H)
    c.curve_to(-50, 1300, 150, 1080, 520, 1040)
    c.curve_to(660, 1020, 720, 900, 740, 700)
    c.curve_to(760, 450, 1000, 380, 1100, 420)
    c.line_to(1100, H); c.close_path(); fill(c, "#0c0c0e")
    # rim light on shoulder
    c.set_source_rgba(*rgb("#5e6a80"), 0.6); c.set_line_width(5)
    c.move_to(-50, 1500); c.curve_to(0, 1250, 150, 1080, 520, 1040); c.curve_to(660, 1020, 720, 900, 740, 700); c.stroke()
    # pale hand coming from the top-left onto the shoulder
    skin = "#7f868e"
    c.move_to(-60, 640); c.curve_to(80, 760, 180, 860, 250, 930)
    c.line_to(330, 870); c.curve_to(230, 780, 90, 640, -20, 520); c.close_path(); fill(c, "#9aa0a6")  # sleeve / wrist
    ellipse(c, 330, 975, 105, 70); fill(c, skin)  # palm/back of hand
    fingers = [(375, 1000, 560, 1080, 20), (395, 975, 600, 1040, 19), (390, 950, 590, 985, 18), (370, 925, 545, 935, 16)]
    for x0, y0, x1, y1, wdt in fingers:
        c.set_source_rgb(*rgb(skin)); c.set_line_width(wdt * 2); c.set_line_cap(cairo.LINE_CAP_ROUND)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + 22
        c.move_to(x0, y0); c.curve_to(mx, my - 10, mx + 30, my, x1, y1); c.stroke()
        # long dark nails
        c.set_source_rgb(*rgb("#2a2422")); c.set_line_width(wdt * 1.2)
        c.move_to(x1 - 6, y1 - 2); c.line_to(x1 + 12, y1 + 6); c.stroke()
    c.set_source_rgb(*rgb(skin)); c.set_line_width(36)
    c.move_to(280, 1010); c.curve_to(300, 1080, 350, 1110, 410, 1110); c.stroke()  # thumb
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    # knuckle shading
    c.set_source_rgba(0.3, 0.32, 0.36, 0.35); c.set_line_width(4)
    for x0, y0, x1, y1, wdt in fingers:
        c.move_to(x0 + 40, y0 + 12); c.line_to(x0 + 55, y0 + 18); c.stroke()
    # hair strands hanging from above
    for i in range(14):
        x = 40 + i * 22
        c.set_source_rgba(0.02, 0.02, 0.03, 0.9); c.set_line_width(10 + (i % 3) * 4)
        c.move_to(x, 0); c.curve_to(x + 20, 200, x - 10, 380, x + 15 + i * 3, 520 + (i % 4) * 40); c.stroke()
    img = to_np(s)
    return bloom(soft(img, 1.0), 200, 25, 0.25)


def s_girl_backseat():
    s, c = new()
    vgrad(c, [(0, "#020202"), (1, "#070605")])
    # side opening of the auto with passing sodium light
    poly(c, [(0, 380), (W, 380), (W, 1100), (0, 1100)])
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgb(0, *rgb("#1b1208")); g.add_color_stop_rgb(0.5, *rgb("#3d2a10")); g.add_color_stop_rgb(1, *rgb("#120c06"))
    c.set_source(g); c.fill()
    for x in (180, 620, 900):
        glow(c, x, 700, 220, "#ffae40", 0.35, 0.5, 1.4)
    # seat back + bench
    rrect(c, 40, 900, 944, 420, 40); fill(c, "#1a0f0c")
    rrect(c, 20, 1280, 984, 200, 30); fill(c, "#140b09")
    poly(c, [(0, 1480), (W, 1480), (W, H), (0, H)]); fill(c, "#050404")
    # hunched girl: white suit body bent forward, hair curtain to the floor
    cx = 560
    c.move_to(cx - 150, 1300); c.curve_to(cx - 170, 1150, cx - 120, 960, cx - 30, 900)
    c.curve_to(cx + 60, 860, cx + 160, 950, cx + 170, 1100); c.line_to(cx + 190, 1300); c.close_path(); fill(c, "#d9dde0")
    poly(c, [(cx - 170, 1300), (cx + 200, 1300), (cx + 210, 1360), (cx - 180, 1360)]); fill(c, "#cfd3d6")
    poly(c, [(cx - 120, 1360), (cx - 40, 1360), (cx - 50, 1700), (cx - 110, 1700)]); fill(c, "#c8ccd0")
    poly(c, [(cx + 30, 1360), (cx + 110, 1360), (cx + 100, 1700), (cx + 40, 1700)]); fill(c, "#c8ccd0")
    ellipse(c, cx - 80, 1712, 38, 16); fill(c, "#aaa49c"); ellipse(c, cx + 70, 1712, 38, 16); fill(c, "#aaa49c")
    # bowed head + long hair falling to the floor in front
    ellipse(c, cx + 40, 930, 75, 85); fill(c, "#060608")
    for i in range(26):
        x0 = cx - 40 + i * 6.5
        sway = math.sin(i * 1.7) * 30
        c.set_source_rgba(0.02, 0.02, 0.025, 0.96); c.set_line_width(14)
        c.move_to(x0, 900); c.curve_to(x0 + sway, 1200, x0 - sway, 1500, x0 + sway * 0.5 - 20 + i * 2, 1790); c.stroke()
    img = to_np(s)
    return bloom(soft(img, 1.1), 170, 25, 0.5)


def s_red_signal():
    s, c = new()
    vgrad(c, [(0, "#030407"), (0.55, "#0c0e16"), (1, "#060607")])
    poly(c, [(0, 1100), (W, 1100), (W, H), (0, H)]); fill(c, "#0b0b0d")
    road(c, 1100, 512, 1400, "#101013")
    # chai stall (left)
    poly(c, [(40, 1100), (40, 860), (330, 860), (330, 1100)]); fill(c, "#0a0807")
    poly(c, [(20, 870), (350, 870), (300, 800), (70, 800)]); fill(c, "#1e140b")
    glow(c, 185, 920, 120, "#ffb560", 0.8)
    c.arc(185, 920, 12, 0, 2 * math.pi); fill(c, "#fff0c0")
    ellipse(c, 120, 1060, 40, 25); fill(c, "#2a2218"); poly(c, [(150, 1050), (185, 1030), (190, 1038), (155, 1060)]); fill(c, "#2a2218")
    # ATM booth (right), shutter down, sign dim
    poly(c, [(690, 1100), (690, 820), (990, 820), (990, 1100)]); fill(c, "#0e0f12")
    rrect(c, 730, 840, 220, 60, 6); fill(c, "#1b2a48")
    c.set_source_rgba(0.35, 0.36, 0.38, 0.7); c.set_line_width(3)
    for k in range(10):
        c.move_to(710, 920 + k * 17); c.line_to(970, 920 + k * 17); c.stroke()
    # traffic signal, red glowing
    c.set_source_rgb(*rgb("#0d0d0d")); c.set_line_width(18); c.move_to(512, 1150); c.line_to(512, 520); c.stroke()
    rrect(c, 452, 240, 120, 320, 26); fill(c, "#121212")
    glow(c, 512, 310, 300, "#ff1a0a", 0.6); glow(c, 512, 310, 60, "#ff4030", 1.0)
    c.arc(512, 310, 38, 0, 2 * math.pi); fill(c, "#ff2a18")
    c.arc(512, 410, 38, 0, 2 * math.pi); fill(c, "#2a2008")
    c.arc(512, 505, 38, 0, 2 * math.pi); fill(c, "#0c1f10")
    # wet reflection streak
    glow(c, 512, 1450, 300, "#ff1a0a", 0.3, 0.25, 1.6)
    img = to_np(s)
    img = fog(img, 7, 0.3, 700, 1200, (90, 90, 110))
    img = text(img, (840, 870), "ATM", 46, (150, 170, 210), deva=False, anchor="mm")
    return bloom(img)


def s_phone_map():
    s, c = new()
    vgrad(c, [(0, "#020203"), (1, "#050506")])
    glow(c, 512, 900, 700, "#3d6cff", 0.18)
    # hand silhouette holding phone
    ellipse(c, 512, 1560, 330, 260); fill(c, "#0c0b0b")
    rrect(c, 222, 380, 580, 1160, 70); fill(c, "#0a0a0a")
    rrect(c, 246, 404, 532, 1112, 52); fill(c, "#e7e3da")
    c.save(); rrect(c, 246, 404, 532, 1112, 52); c.clip()
    # map: green patches, roads
    for (x, y, w, h) in [(260, 500, 200, 260), (560, 900, 240, 200), (280, 1150, 180, 220)]:
        rrect(c, x, y, w, h, 20); fill(c, "#c9dcc0")
    c.set_source_rgb(*rgb("#ffffff")); c.set_line_width(26)
    for (a, b, cc, d) in [(246, 650, 778, 760), (400, 404, 520, 1516), (246, 1080, 778, 980), (650, 404, 600, 1516)]:
        c.move_to(a, b); c.line_to(cc, d); c.stroke()
    c.set_source_rgb(*rgb("#f4c95d")); c.set_line_width(30); c.move_to(246, 860); c.line_to(778, 880); c.stroke()
    # route loop in blue
    c.set_source_rgba(*rgb("#3a73f0"), 0.9); c.set_line_width(14)
    c.arc(512, 900, 150, 0, 2 * math.pi); c.stroke()
    # red pin
    c.move_to(512, 900); c.curve_to(470, 840, 450, 800, 450, 770); c.arc(512, 770, 62, math.pi, 0); c.curve_to(574, 800, 554, 840, 512, 900); c.close_path(); fill(c, "#e53935")
    c.arc(512, 770, 24, 0, 2 * math.pi); fill(c, "#8e1b1b")
    # blue dot
    glow(c, 512, 900, 50, "#3a73f0", 0.5); c.arc(512, 900, 18, 0, 2 * math.pi); fill(c, "#ffffff"); c.arc(512, 900, 13, 0, 2 * math.pi); fill(c, "#1a62e8")
    # search bar
    rrect(c, 276, 430, 472, 80, 40); fill(c, "#ffffff")
    c.restore()
    # thumb over the phone edge
    ellipse(c, 230, 1250, 60, 140); fill(c, "#0f0d0c")
    img = to_np(s)
    img = text(img, (512, 470), "हज़रतगंज से अलीगंज", 34, (90, 90, 90), anchor="mm")
    img = text(img, (512, 1010), "बैकुंठ धाम", 64, (30, 30, 30), anchor="mm")
    img = text(img, (512, 1075), "आप यहाँ हैं", 34, (200, 40, 40), anchor="mm")
    return bloom(img, 220, 25, 0.25)


def s_cremation_dawn():
    s, c = new()
    vgrad(c, [(0, "#1b2230"), (0.45, "#4a4f5a"), (0.62, "#6d6a66"), (1, "#141416")])
    # tree line
    for i in range(16):
        x = i * 70 - 20; hh = 120 + (i * 53 % 90)
        ellipse(c, x, 1060 - hh / 2, 70, hh / 1.4); fill(c, "#1a1c20")
    poly(c, [(0, 1060), (W, 1060), (W, H), (0, H)]); fill(c, "#26252a")
    # pyre platforms with embers + smoke
    for (x, y, w) in [(250, 1180, 240), (700, 1240, 280), (420, 1420, 360)]:
        rrect(c, x - w / 2, y, w, 40, 6); fill(c, "#121214")
        poly(c, [(x - w / 2 + 20, y), (x + w / 2 - 20, y), (x + w / 2 - 50, y - 35), (x - w / 2 + 50, y - 35)]); fill(c, "#1b1612")
        glow(c, x, y - 10, w * 0.6, "#ff6a1a", 0.35, 1.0, 0.35)
    # empty auto on the side
    auto_side(c, 600, 1640, 380, lights=False)
    # police light glow
    glow(c, 150, 1500, 260, "#2a5cff", 0.3); glow(c, 260, 1500, 220, "#ff2a2a", 0.22)
    img = to_np(s)
    sm = noise_field(8, (10, 18))
    for (x, top) in [(250, 300), (700, 360), (420, 500)]:
        col_mask = np.exp(-((np.arange(W) - x) ** 2) / (2 * 90 ** 2))[None, :]
        ys = np.arange(H)[:, None]
        v = np.clip((ys - top) / 400.0, 0, 1) * np.clip((1260 - ys) / 150.0, 0, 1)
        v = v.astype(np.float32)
        m = (col_mask * v * sm * 0.55)[:, :, None]
        img = np.clip(img * (1 - m) + np.array([160, 160, 160]) * m, 0, 255).astype(np.uint8)
    img = fog(img, 9, 0.45, 900, 1500, (150, 150, 150))
    return bloom(img, 200, 20, 0.4)


def s_phone_floor():
    s, c = new()
    vgrad(c, [(0, "#040404"), (1, "#0b0a09")])
    # ribbed floor mat
    c.set_source_rgba(0.12, 0.11, 0.1, 1); c.set_line_width(6)
    for k in range(40):
        y = 200 + k * 42
        c.move_to(0, y); c.line_to(W, y + 60); c.stroke()
    # phone tilted
    c.save(); c.translate(512, 1000); c.rotate(-0.35)
    rrect(c, -230, -440, 460, 880, 56); fill(c, "#0b0b0b")
    rrect(c, -212, -422, 424, 844, 44); fill(c, "#0f0c09")
    glow(c, 0, 0, 380, "#ffd08a", 0.25)
    c.arc(-140, -360, 14, 0, 2 * math.pi); fill(c, "#ff2a1a")
    # cracked glass lines
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(2)
    for (a, b, cc, d) in [(60, -100, 200, -300), (60, -100, -120, 80), (60, -100, 180, 200), (60, -100, -60, -380)]:
        c.move_to(a, b); c.line_to(cc, d); c.stroke()
    c.restore()
    glow(c, 512, 1000, 500, "#ffcf7a", 0.15)
    img = to_np(s)
    img = text(img, (400, 640), "REC", 40, (255, 50, 40), deva=False, anchor="mm")
    return bloom(img, 200, 25, 0.4)


def s_phone_video():
    s, c = new()
    vgrad(c, [(0, "#000"), (1, "#000")])
    # screen frame
    rrect(c, 40, 120, 944, 1580, 70); fill(c, "#0a0a0a")
    rrect(c, 64, 144, 896, 1532, 54)
    g = cairo.LinearGradient(0, 144, 0, 1676)
    g.add_color_stop_rgb(0, *rgb("#16120c")); g.add_color_stop_rgb(1, *rgb("#2b2015"))
    c.set_source(g); c.fill()
    c.save(); rrect(c, 64, 144, 896, 1532, 54); c.clip()
    # inside auto: seat + a man sitting alone, a faint pale shape beside him
    rrect(c, 90, 900, 844, 500, 40); fill(c, "#1c120d")
    glow(c, 330, 900, 260, "#c7d0d8", 0.12, 0.7, 1.5)  # faint presence
    man_back(c, 640, 1400, 380, col="#070605")
    ellipse(c, 640, 1035, 70, 80); fill(c, "#2a1d14")  # face (turned toward camera, dark)
    for ex in (615, 665):
        ellipse(c, ex, 1025, 9, 5); fill(c, "#d7cdb8")
    c.restore()
    img = to_np(s)
    img = cv2.addWeighted(img, 0.9, soft(img, 4), 0.25, 0)
    cv2.circle(img, (130, 255), 14, (40, 40, 255), -1, cv2.LINE_AA)
    img = text(img, (160, 230), "REC", 44, (255, 40, 40), deva=False)
    img = text(img, (900, 230), "02:17 AM", 44, (230, 230, 230), deva=False, anchor="ra")
    img = text(img, (512, 1600), "00:47 / 00:47", 40, (200, 200, 200), deva=False, anchor="mm")
    return img


SCENES = {k[2:]: v for k, v in globals().items() if k.startswith("s_")}

if __name__ == "__main__":
    out = sys.argv[1]
    names = sys.argv[2:] or list(SCENES)
    os.makedirs(out, exist_ok=True)
    for n in names:
        img = SCENES[n]()
        cv2.imwrite(os.path.join(out, n + ".png"), img)
        print("ok", n)
