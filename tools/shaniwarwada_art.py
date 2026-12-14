#!/usr/bin/env python3
"""Draw stand-in scenes for series/shaniwarwada while Figma is blocked (no AI image service needed).

usage: python3 tools/shaniwarwada_art.py <out_dir> [name ...]
Output is 768x1376 with grade + grain so it sits next to the photo-style images.
"""
import math, os, sys
import numpy as np
import cv2
import cairocffi as cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lucknow_art import (W, H, new, rgb, vgrad, glow, fill, poly, rrect, ellipse,
                         to_np, noise_field, fog, soft, bloom, text)


def finish(img, seed, warm=False):
    f = img.astype(np.float32)
    f *= np.array([0.86, 0.97, 1.1] if warm else [1.08, 0.98, 0.88])[None, None, :]  # BGR
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.5 * (((xx - W / 2) / (W / 1.3)) ** 2 + ((yy - H / 2) / (H / 1.25)) ** 2)
    f *= np.clip(v, 0.3, 1)[:, :, None]
    f += np.random.default_rng(seed).normal(0, 7, (H, W, 1))
    out = np.clip(f, 0, 255).astype(np.uint8)
    out = cv2.addWeighted(out, 0.85, soft(out, 1.2), 0.15, 0)
    return cv2.resize(out, (768, 1376), interpolation=cv2.INTER_AREA)


def arch(c, x, y, w, h):
    """Pointed (cusped) arch opening, x,y = bottom-left."""
    c.move_to(x, y); c.line_to(x, y - h + w * 0.55)
    c.curve_to(x, y - h + w * 0.1, x + w * 0.35, y - h + w * 0.02, x + w / 2, y - h)
    c.curve_to(x + w * 0.65, y - h + w * 0.02, x + w, y - h + w * 0.1, x + w, y - h + w * 0.55)
    c.line_to(x + w, y); c.close_path()


def bastion(c, x, base, w, h, col):
    c.move_to(x, base); c.line_to(x + w * 0.06, base - h); c.line_to(x + w * 0.94, base - h)
    c.line_to(x + w, base); c.close_path(); fill(c, col)
    # merlons
    n = 5; mw = w * 0.88 / (2 * n - 1)
    for i in range(n):
        mx = x + w * 0.06 + i * 2 * mw
        c.move_to(mx, base - h); c.line_to(mx, base - h - mw * 0.9)
        c.arc(mx + mw / 2, base - h - mw * 0.9, mw / 2, math.pi, 0); c.line_to(mx + mw, base - h); c.close_path()
        fill(c, col)


def palace(c, base=1500, col="#0b0d12", lit=True):
    # long wall
    c.rectangle(0, base - 430, W, 430); fill(c, col)
    for i in range(14):
        mx = i * 80 - 10
        c.move_to(mx, base - 430); c.line_to(mx, base - 470)
        c.arc(mx + 20, base - 470, 20, math.pi, 0); c.line_to(mx + 40, base - 430); c.close_path(); fill(c, col)
    bastion(c, -60, base, 260, 560, col)
    bastion(c, W - 200, base, 260, 560, col)
    bastion(c, 250, base, 190, 620, col)
    bastion(c, 584, base, 190, 620, col)
    # gate between the inner bastions
    arch(c, 440, base, 144, 330); fill(c, "#1c140c")
    c.save(); arch(c, 440, base, 144, 330); c.clip()
    for k in range(5):  # iron spikes on the doors
        for r in range(4):
            c.arc(458 + k * 27, base - 250 + r * 60, 5, 0, 2 * math.pi); fill(c, "#3b2a18")
    c.set_source_rgba(0, 0, 0, 0.8); c.set_line_width(4); c.move_to(512, base - 330); c.line_to(512, base); c.stroke()
    c.restore()
    if lit:
        for x, y in [(330, base - 470), (670, base - 470)]:
            glow(c, x, y, 70, "#ffb15a", 0.7)
            c.rectangle(x - 9, y - 14, 18, 28); fill(c, "#ffd59a")


def boy(c, cx, base, h, col="#07070a", rim="#ffb35c", run=True):
    """Silhouette of a young Maratha prince: pagadi, angarkha, running toward the viewer."""
    u = h / 100.0; top = base - h
    # legs (running stride)
    poly(c, [(cx - 6 * u, top + 62 * u), (cx - 1 * u, top + 62 * u), (cx - 9 * u, top + 97 * u), (cx - 15 * u, top + 96 * u)]); fill(c, col)
    poly(c, [(cx + 1 * u, top + 62 * u), (cx + 7 * u, top + 62 * u), (cx + 11 * u, top + 90 * u), (cx + 5 * u, top + 91 * u)]); fill(c, col)
    # flared angarkha
    c.move_to(cx - 8 * u, top + 17 * u)
    c.curve_to(cx - 10 * u, top + 35 * u, cx - 14 * u, top + 52 * u, cx - 19 * u, top + 70 * u)
    c.line_to(cx + 18 * u, top + 70 * u)
    c.curve_to(cx + 13 * u, top + 52 * u, cx + 10 * u, top + 35 * u, cx + 8 * u, top + 17 * u)
    c.close_path(); fill(c, col)
    # arms: one reaching forward/up (calling for help), one back
    c.set_line_width(5.5 * u); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*rgb(col))
    c.move_to(cx + 7 * u, top + 20 * u); c.line_to(cx + 20 * u, top + 30 * u); c.line_to(cx + 30 * u, top + 18 * u); c.stroke()
    c.move_to(cx - 7 * u, top + 20 * u); c.line_to(cx - 18 * u, top + 36 * u); c.line_to(cx - 24 * u, top + 50 * u); c.stroke()
    # open hand
    for a in (-0.9, -0.5, -0.1, 0.3):
        c.move_to(cx + 30 * u, top + 18 * u); c.line_to(cx + 30 * u + 4 * u * math.cos(a - 1), top + 18 * u + 4 * u * math.sin(a - 1)); c.stroke()
    # neck, head
    c.rectangle(cx - 2 * u, top + 10 * u, 4 * u, 8 * u); fill(c, col)
    ellipse(c, cx, top + 7 * u, 4.6 * u, 5.8 * u); fill(c, col)
    # pagadi (Maratha turban, tilted, with a side knot)
    c.move_to(cx - 6 * u, top + 4 * u)
    c.curve_to(cx - 7 * u, top - 4 * u, cx + 6 * u, top - 6 * u, cx + 8 * u, top + 1 * u)
    c.curve_to(cx + 10 * u, top + 3 * u, cx + 6 * u, top + 5 * u, cx + 4 * u, top + 4 * u)
    c.close_path(); fill(c, col)
    ellipse(c, cx + 7 * u, top - 2 * u, 2.6 * u, 2 * u); fill(c, col)
    # rim light from the torch behind (right edge strokes)
    c.set_source_rgba(*rgb(rim), 0.85); c.set_line_width(1.6 * u)
    c.move_to(cx + 8 * u, top + 17 * u); c.curve_to(cx + 10 * u, top + 35 * u, cx + 13 * u, top + 52 * u, cx + 18 * u, top + 70 * u); c.stroke()
    c.move_to(cx + 4.6 * u, top + 4 * u); c.curve_to(cx + 5 * u, top + 8 * u, cx + 4 * u, top + 11 * u, cx + 2 * u, top + 13 * u); c.stroke()
    c.move_to(cx + 8 * u, top + 1 * u); c.curve_to(cx + 6 * u, top - 6 * u, cx - 2 * u, top - 6 * u, cx - 6 * u, top - 2 * u); c.stroke()


def guard(c, cx, base, h, col="#050506", sword=True, torch=False):
    u = h / 100.0; top = base - h
    poly(c, [(cx - 9 * u, top + 60 * u), (cx - 1 * u, top + 60 * u), (cx - 3 * u, top + 98 * u), (cx - 9 * u, top + 98 * u)]); fill(c, col)
    poly(c, [(cx + 1 * u, top + 60 * u), (cx + 9 * u, top + 60 * u), (cx + 9 * u, top + 98 * u), (cx + 3 * u, top + 98 * u)]); fill(c, col)
    c.move_to(cx - 11 * u, top + 16 * u); c.line_to(cx - 15 * u, top + 66 * u); c.line_to(cx + 15 * u, top + 66 * u)
    c.line_to(cx + 11 * u, top + 16 * u); c.close_path(); fill(c, col)
    c.rectangle(cx - 2.5 * u, top + 9 * u, 5 * u, 8 * u); fill(c, col)
    ellipse(c, cx, top + 7 * u, 5 * u, 6 * u); fill(c, col)
    ellipse(c, cx, top + 2 * u, 7 * u, 4 * u); fill(c, col)  # turban
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*rgb(col)); c.set_line_width(6 * u)
    c.move_to(cx + 11 * u, top + 19 * u); c.line_to(cx + 17 * u, top + 40 * u); c.stroke()
    c.move_to(cx - 11 * u, top + 19 * u); c.line_to(cx - 17 * u, top + 40 * u); c.stroke()
    if sword:  # curved talwar raised
        c.set_line_width(2.2 * u); c.set_source_rgba(*rgb("#c9d2dc"), 0.9)
        c.move_to(cx + 17 * u, top + 40 * u); c.curve_to(cx + 24 * u, top + 20 * u, cx + 26 * u, top + 5 * u, cx + 22 * u, top - 12 * u); c.stroke()
    if torch:
        c.set_line_width(2.5 * u); c.set_source_rgb(*rgb("#2a1a0c"))
        c.move_to(cx - 17 * u, top + 40 * u); c.line_to(cx - 21 * u, top + 12 * u); c.stroke()
        glow(c, cx - 21 * u, top + 8 * u, 40 * u, "#ff9a3a", 0.9)
        ellipse(c, cx - 21 * u, top + 8 * u, 3 * u, 6 * u); fill(c, "#ffe2a0")


def corridor(c, warm="#ff9a3a"):
    vgrad(c, [(0, "#120a06"), (0.6, "#1d1109"), (1, "#0a0604")])
    vx, vy = 512, 820
    # receding arches
    for i in range(7):
        t = 0.55 ** i
        w = 900 * t; h = 1500 * t
        x = vx - w / 2; y = vy + (1500 - 820) * t * 0.95 + 10
        c.save()
        c.rectangle(0, 0, W, H); arch(c, x, y, w, h); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        shade = 0.10 + 0.06 * i
        c.set_source_rgba(0.08 + shade * 0.4, 0.05 + shade * 0.25, 0.03, 1); c.fill(); c.restore()
    # floor
    poly(c, [(0, H), (W, H), (vx + 40, vy + 20), (vx - 40, vy + 20)]); fill(c, "#140c07", 0.6)


SCENES = {}


def scene(f):
    SCENES[f.__name__[2:]] = f
    return f


@scene
def s_boy_run():
    s, c = new()
    corridor(c)
    # moon window far end
    glow(c, 512, 800, 380, "#cfe0ff", 0.6)
    arch(c, 382, 1040, 260, 470); fill(c, "#dbe6ff")
    c.arc(512, 700, 70, 0, 2 * math.pi); fill(c, "#ffffff")
    # torches on the walls
    for x, y in [(150, 640), (874, 640), (290, 760), (734, 760)]:
        glow(c, x, y, 190 if x in (150, 874) else 110, "#ff9a3a", 0.85)
        ellipse(c, x, y, 12, 22); fill(c, "#ffe7b0")
    # long guard shadows on the walls
    c.save(); c.translate(120, 520); c.scale(1.0, 1.25)
    guard(c, 0, 600, 600, col="#000000", sword=True); c.restore()
    c.save(); c.translate(905, 520); c.scale(-1.0, 1.25)
    guard(c, 0, 600, 600, col="#000000", sword=True); c.restore()
    # glow behind the boy so the figure reads
    glow(c, 512, 1180, 520, "#ffb35c", 0.55, 1.0, 1.2)
    boy(c, 500, 1720, 980)
    img = to_np(s)
    img = fog(img, 3, 0.22, 1300, H, (90, 120, 160))
    return finish(bloom(img, 190, 30, 0.7), 11, warm=True)


@scene
def s_palace_moon():
    s, c = new()
    vgrad(c, [(0, "#0d1a33"), (0.5, "#27406b"), (0.8, "#3b5680"), (1, "#0b0e14")])
    glow(c, 512, 520, 620, "#dfe9ff", 0.5)
    c.arc(512, 520, 220, 0, 2 * math.pi); fill(c, "#f4f6ff")
    for x, y, r in [(450, 470, 40), (570, 590, 55), (590, 440, 24), (470, 610, 30)]:
        c.arc(x, y, r, 0, 2 * math.pi); fill(c, "#dfe3f0", 0.7)
    palace(c, 1560)
    c.rectangle(0, 1560, W, H - 1560); fill(c, "#07080b")
    img = to_np(s)
    img = fog(img, 5, 0.35, 1350, 1700, (150, 165, 190))
    return finish(bloom(img, 200, 30, 0.6), 12)


@scene
def s_ghost_gate():
    s, c = new()
    vgrad(c, [(0, "#0d1a33"), (0.5, "#27406b"), (0.8, "#3b5680"), (1, "#0b0e14")])
    glow(c, 780, 360, 420, "#dfe9ff", 0.5)
    c.arc(780, 360, 140, 0, 2 * math.pi); fill(c, "#f4f6ff")
    palace(c, 1560, lit=False)
    c.rectangle(0, 1560, W, H - 1560); fill(c, "#07080b")
    # pale boy on the rampart
    glow(c, 512, 990, 230, "#cfe6ff", 0.6, 0.7, 1.2)
    c.save(); c.push_group()
    boy(c, 512, 1115, 260, col="#e8f2ff", rim="#ffffff")
    c.pop_group_to_source(); c.paint_with_alpha(0.75); c.restore()
    img = to_np(s)
    img = fog(img, 8, 0.4, 1250, 1750, (150, 165, 190))
    return finish(bloom(img, 190, 30, 0.7), 13)


@scene
def s_letter():
    s, c = new()
    vgrad(c, [(0, "#0b0704"), (1, "#140c06")])
    # candle top-left
    glow(c, 250, 380, 520, "#ffae4a", 0.55)
    c.rectangle(225, 420, 50, 300); fill(c, "#e9dcc0")
    ellipse(c, 250, 380, 16, 38); fill(c, "#fff1c0")
    # parchment (tilted)
    c.save(); c.translate(540, 1080); c.rotate(-0.08)
    g = cairo.LinearGradient(-380, -420, 380, 420)
    g.add_color_stop_rgb(0, *rgb("#e8cf98")); g.add_color_stop_rgb(1, *rgb("#a9824c"))
    rrect(c, -380, -430, 760, 860, 14); c.set_source(g); c.fill()
    c.set_source_rgba(0.3, 0.18, 0.08, 0.35)
    for i in range(7):
        c.rectangle(-300, -330 + i * 52, 600 - (i % 3) * 90, 7); c.fill()
    c.restore()
    img = to_np(s)
    img = text(img, (512, 1110), "धरा", 230, (40, 22, 10), anchor="mm")
    img = text(img, (520, 1420), "मारा", 230, (200, 18, 18), anchor="mm")
    s2 = cairo.ImageSurface.create_for_data(np.dstack([img, np.full((H, W), 255, np.uint8)]).copy(), cairo.FORMAT_ARGB32, W, H)
    c2 = cairo.Context(s2)
    # strike through "धरा"
    c2.set_source_rgba(0.75, 0.05, 0.05, 0.95); c2.set_line_width(16); c2.set_line_cap(cairo.LINE_CAP_ROUND)
    c2.move_to(330, 1150); c2.line_to(700, 1040); c2.stroke()
    # quill held by a bangled hand coming in from the right
    c2.set_line_cap(cairo.LINE_CAP_ROUND)
    c2.set_source_rgb(*rgb("#9a6a44")); c2.set_line_width(110)
    c2.move_to(1150, 1330); c2.line_to(840, 1250); c2.stroke()
    ellipse(c2, 790, 1240, 70, 48); fill(c2, "#a87650")
    for k in range(4):
        c2.set_source_rgba(*rgb(["#d4a017", "#b01010"][k % 2]), 1); c2.set_line_width(12)
        ellipse(c2, 930 + k * 30, 1270 + k * 8, 14, 62); c2.stroke()
    c2.set_source_rgb(*rgb("#1a120c")); c2.set_line_width(9)
    c2.move_to(745, 1300); c2.line_to(960, 860); c2.stroke()
    c2.move_to(960, 860); c2.curve_to(900, 820, 930, 700, 1010, 640)
    c2.curve_to(1020, 720, 1000, 820, 960, 860); c2.close_path(); fill(c2, "#e8e2d4")
    img = to_np(s2)
    return finish(bloom(img, 200, 25, 0.5), 14, warm=True)


@scene
def s_guards():
    s, c = new()
    corridor(c)
    glow(c, 512, 900, 600, "#ff8c2a", 0.45)
    for x, sc, t in [(300, 820, True), (720, 820, False), (512, 1000, False), (180, 1050, False), (860, 1060, True)]:
        guard(c, x, 820 + sc * 0.95, sc, torch=t)
    img = to_np(s)
    img = fog(img, 9, 0.2, 1300, H, (120, 80, 50))
    return finish(bloom(img, 180, 30, 0.7), 15, warm=True)


@scene
def s_fire():
    s, c = new()
    vgrad(c, [(0, "#1a0a05"), (0.5, "#5a1e08"), (0.85, "#c2470f"), (1, "#100604")])
    palace(c, 1560, col="#0a0606", lit=False)
    rng = np.random.default_rng(4)
    for i in range(60):
        x = rng.uniform(-50, W + 50); h = rng.uniform(200, 700); w = rng.uniform(60, 160)
        base = 1600 + rng.uniform(-40, 60)
        col = ["#ff6a1a", "#ff9a2a", "#ffd060"][i % 3]
        c.move_to(x - w / 2, base)
        c.curve_to(x - w / 2, base - h * 0.5, x + w * 0.4, base - h * 0.6, x, base - h)
        c.curve_to(x + w * 0.2, base - h * 0.55, x + w / 2, base - h * 0.4, x + w / 2, base)
        c.close_path(); fill(c, col, 0.55)
    c.rectangle(0, 1580, W, H - 1580); fill(c, "#080404")
    img = to_np(s)
    img = fog(img, 21, 0.4, 0, 1000, (40, 40, 45))
    return finish(bloom(img, 170, 35, 0.8), 16, warm=True)


if __name__ == "__main__":
    out = sys.argv[1]
    names = sys.argv[2:] or list(SCENES)
    os.makedirs(out, exist_ok=True)
    for n in names:
        cv2.imwrite(os.path.join(out, n + ".png"), SCENES[n]())
        print("ok", n)
