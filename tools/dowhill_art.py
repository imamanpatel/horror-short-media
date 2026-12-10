#!/usr/bin/env python3
"""Draw stand-in scenes for series/dowhill while Figma is blocked (no AI image service needed).

usage: python3 tools/dowhill_art.py <out_dir> [name ...]
Output is 768x1376 with a cold blue grade + grain so it sits next to the photo-style images.
"""
import math, os, sys
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lucknow_art import (W, H, new, rgb, vgrad, glow, fill, poly, rrect, ellipse,
                         to_np, noise_field, fog, soft, bloom)

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(HERE, "series", "dowhill", "img")


def pine(c, x, base, h, w, col):
    """Tall Himalayan pine/cryptomeria silhouette."""
    tiers = 9
    c.move_to(x, base - h)
    pts = []
    for i in range(1, tiers + 1):
        y = base - h + h * i / tiers * 0.92
        ww = w * (0.25 + 0.75 * i / tiers) / 2
        pts.append((y, ww))
    for y, ww in pts:
        c.line_to(x + ww, y); c.line_to(x + ww * 0.45, y - h / tiers * 0.25)
    c.line_to(x + w * 0.05, base)
    c.line_to(x - w * 0.05, base)
    for y, ww in reversed(pts):
        c.line_to(x - ww * 0.45, y - h / tiers * 0.25); c.line_to(x - ww, y)
    c.close_path(); fill(c, col)


def finish(img, seed):
    """Cold grade, vignette, grain, resize to 768x1376."""
    f = img.astype(np.float32)
    f = f * np.array([1.08, 0.98, 0.86])[None, None, :]  # BGR: push blue, pull red
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W / 1.3)) ** 2 + ((yy - H / 2) / (H / 1.25)) ** 2)
    f *= np.clip(v, 0.25, 1)[:, :, None]
    rng = np.random.default_rng(seed)
    f += rng.normal(0, 7, (H, W, 1))
    out = np.clip(f, 0, 255).astype(np.uint8)
    out = cv2.addWeighted(out, 0.85, soft(out, 1.2), 0.15, 0)
    return cv2.resize(out, (768, 1376), interpolation=cv2.INTER_AREA)


def window_grid(c, x0, y0, cols, rows, ww, wh, gx, gy, lit=None, arch=True):
    for r in range(rows):
        for k in range(cols):
            x = x0 + k * (ww + gx); y = y0 + r * (wh + gy)
            c.new_sub_path()
            if arch:
                c.move_to(x, y + wh); c.line_to(x, y + ww / 2)
                c.arc(x + ww / 2, y + ww / 2, ww / 2, math.pi, 2 * math.pi)
                c.line_to(x + ww, y + wh); c.close_path()
            else:
                c.rectangle(x, y, ww, wh)
            if lit and (r, k) in lit:
                fill(c, "#9fb3c4", 0.9)
            else:
                fill(c, "#07090c")
            # mullion
            c.set_source_rgba(*rgb("#2a3038"), 1); c.set_line_width(3)
            c.move_to(x + ww / 2, y + ww / 2); c.line_to(x + ww / 2, y + wh); c.stroke()
            c.move_to(x, y + wh * 0.55); c.line_to(x + ww, y + wh * 0.55); c.stroke()


def s_school_exterior():
    s, c = new()
    vgrad(c, [(0, "#1a2129"), (0.4, "#56616c"), (0.62, "#3a424b"), (1, "#0d1013")])
    # far pine ridge
    for i in range(22):
        x = i * 52 - 10; h = 380 + (i * 37 % 160)
        pine(c, x, 900, h, 120, "#2f3740")
    img_far = None
    # building body (stone, two storeys + attic), slightly off-centre
    bx0, bx1, by = 90, 960, 1180
    stone = "#3b3f44"; roof = "#1c1f23"
    # main block
    c.rectangle(bx0, 820, bx1 - bx0, by - 820); fill(c, stone)
    # gables
    for gx in (bx0 + 40, 620, bx1 - 150):
        poly(c, [(gx - 20, 820), (gx + 130, 690), (gx + 280, 820)]); fill(c, stone)
        poly(c, [(gx - 34, 826), (gx + 130, 676), (gx + 294, 826), (gx + 280, 830), (gx + 130, 694), (gx - 20, 830)]); fill(c, roof)
    # long roof line
    c.rectangle(bx0 - 10, 806, bx1 - bx0 + 20, 18); fill(c, roof)
    # clock / bell tower
    tx = 440
    c.rectangle(tx, 560, 150, 620); fill(c, "#34383d")
    poly(c, [(tx - 12, 566), (tx + 75, 380), (tx + 162, 566)]); fill(c, roof)
    c.rectangle(tx + 73, 330, 4, 60); fill(c, roof)
    ellipse(c, tx + 75, 640, 42, 42); fill(c, "#1a1d21")
    c.set_source_rgba(*rgb("#5a5f66"), 1); c.set_line_width(4)
    c.move_to(tx + 75, 640); c.line_to(tx + 75, 610); c.stroke()
    c.move_to(tx + 75, 640); c.line_to(tx + 96, 652); c.stroke()
    window_grid(c, tx + 45, 720, 2, 2, 24, 70, 12, 50)
    # windows left wing / right wing
    window_grid(c, bx0 + 30, 860, 6, 2, 40, 105, 18, 55, lit=set())
    window_grid(c, 620, 860, 6, 2, 40, 105, 18, 55, lit={(0, 3)})
    # door
    c.new_sub_path(); c.move_to(tx + 40, by); c.line_to(tx + 40, by - 120)
    c.arc(tx + 75, by - 120, 35, math.pi, 2 * math.pi); c.line_to(tx + 110, by); c.close_path(); fill(c, "#060708")
    # stone course lines
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(2)
    for y in range(840, by, 34):
        c.move_to(bx0, y); c.line_to(bx1, y); c.stroke()
    # ground / lawn
    poly(c, [(0, by), (W, by), (W, H), (0, H)]); fill(c, "#14181b")
    poly(c, [(tx + 30, by), (tx + 120, by), (tx + 340, H), (tx - 200, H)]); fill(c, "#1f2427")
    # foreground pines framing
    pine(c, 40, H + 40, 1500, 330, "#07090b")
    pine(c, 1000, H + 40, 1350, 300, "#07090b")
    pine(c, 900, H + 60, 900, 220, "#0b0e11")
    img = to_np(s)
    # faint figure in the lit window
    lx = 620 + 3 * 58 + 20; ly = 905
    cv2.ellipse(img, (lx, ly), (9, 11), 0, 0, 360, (28, 26, 24), -1, cv2.LINE_AA)
    cv2.rectangle(img, (lx - 13, ly + 10), (lx + 13, ly + 52), (28, 26, 24), -1, cv2.LINE_AA)
    img = fog(img, 21, 0.45, 300, 1000, (175, 172, 165))
    img = fog(img, 22, 0.45, 1050, 1600, (160, 158, 152))
    img = fog(img, 23, 0.12, 0, H, (150, 150, 148), ramp=False)
    img = bloom(img, 150, 20, 0.35)
    return finish(img, 5)


def s_corridor():
    s, c = new()
    vx, vy = 512, 860
    vgrad(c, [(0, "#0a0c0f"), (1, "#0a0c0f")])
    # far end wall with window
    ex0, ey0, ex1, ey1 = 392, 700, 632, 1040
    c.rectangle(ex0, ey0, ex1 - ex0, ey1 - ey0); fill(c, "#1a1e23")
    # ceiling
    poly(c, [(0, 0), (W, 0), (ex1, ey0), (ex0, ey0)]); fill(c, "#0d0f12")
    # floor
    poly(c, [(0, H), (W, H), (ex1, ey1), (ex0, ey1)]); fill(c, "#1b1814")
    # walls
    poly(c, [(0, 0), (ex0, ey0), (ex0, ey1), (0, H)]); fill(c, "#23272c")
    poly(c, [(W, 0), (ex1, ey0), (ex1, ey1), (W, H)]); fill(c, "#1c1f23")
    # floor boards
    c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(2)
    for i in range(-12, 13):
        c.move_to(vx + (ex1 - ex0) / 2 * i / 12, ey1); c.line_to(vx + W * 1.4 * i / 12, H); c.stroke()

    def lerp_wall(t, left=True):
        """point on wall top/bottom edge at depth t (0 = near, 1 = far)."""
        if left:
            x = 0 + (ex0 - 0) * t
        else:
            x = W + (ex1 - W) * t
        top = 0 + (ey0 - 0) * t
        bot = H + (ey1 - H) * t
        return x, top, bot

    # left wall: tall arched windows with moonlight
    for t0 in (0.12, 0.42, 0.64, 0.79):
        t1 = t0 + (0.16 if t0 < 0.3 else 0.09 if t0 < 0.6 else 0.06)
        xa, ta, ba = lerp_wall(t0); xb, tb, bb = lerp_wall(t1)
        ya0 = ta + (ba - ta) * 0.22; ya1 = ta + (ba - ta) * 0.72
        yb0 = tb + (bb - tb) * 0.22; yb1 = tb + (bb - tb) * 0.72
        poly(c, [(xa, ya0), (xb, yb0), (xb, yb1), (xa, ya1)]); fill(c, "#8fa4b8", 0.85)
        # light patch on the floor
        fx0 = xa + 120 * (1 - t0); fx1 = xb + 90 * (1 - t1)
        c.set_source_rgba(*rgb("#1a1f25"), 1); c.set_line_width(max(2, 10 * (1 - t0)))
        c.move_to((xa + xb) / 2, (ya0 + yb0) / 2); c.line_to((xa + xb) / 2, (ya1 + yb1) / 2); c.stroke()
    # right wall: doors
    for t0 in (0.2, 0.5, 0.72):
        t1 = t0 + (0.12 if t0 < 0.4 else 0.07)
        xa, ta, ba = lerp_wall(t0, False); xb, tb, bb = lerp_wall(t1, False)
        ya0 = ta + (ba - ta) * 0.38; yb0 = tb + (bb - tb) * 0.38
        poly(c, [(xa, ya0), (xb, yb0), (xb, bb), (xa, ba)]); fill(c, "#0d0b09")
        poly(c, [(xa, ya0), (xb, yb0), (xb, yb0 + 6), (xa, ya0 + 10)]); fill(c, "#3a332b")
    # end window
    wx0, wy0, wx1, wy1 = 462, 760, 562, 950
    c.new_sub_path(); c.move_to(wx0, wy1); c.line_to(wx0, wy0 + 50)
    c.arc((wx0 + wx1) / 2, wy0 + 50, 50, math.pi, 2 * math.pi); c.line_to(wx1, wy1); c.close_path()
    fill(c, "#a9bccd")
    # boy silhouette standing at the end window
    bx, bb_ = 512, 1034
    ellipse(c, bx, bb_ - 150, 15, 18); fill(c, "#050607")
    poly(c, [(bx - 26, bb_ - 128), (bx + 26, bb_ - 128), (bx + 30, bb_ - 50), (bx - 30, bb_ - 50)]); fill(c, "#050607")
    c.rectangle(bx - 22, bb_ - 52, 18, 52); fill(c, "#050607")
    c.rectangle(bx + 4, bb_ - 52, 18, 52); fill(c, "#050607")
    img = to_np(s)
    img = bloom(img, 140, 30, 0.6)
    # dusty light haze
    img = fog(img, 31, 0.35, 500, 1400, (150, 160, 170))
    img = fog(img, 32, 0.15, 0, H, (120, 125, 130), ramp=False)
    return finish(img, 6)


def s_red_eyes():
    base = cv2.imread(os.path.join(IMG, "pine_forest.png"))
    img = cv2.resize(base, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    img *= 0.62
    img = np.clip(img, 0, 255).astype(np.uint8)
    lay = np.zeros_like(img, np.float32)
    for (x, y) in [(250, 1240), (306, 1236)]:
        cv2.ellipse(lay, (x, y), (13, 6), -4, 0, 360, (40, 40, 255), -1, cv2.LINE_AA)
    glowl = cv2.GaussianBlur(lay, (0, 0), 22) * 1.4 + cv2.GaussianBlur(lay, (0, 0), 5) * 1.2 + lay * 0.6
    core = np.zeros_like(img, np.float32)
    for (x, y) in [(250, 1240), (306, 1236)]:
        cv2.ellipse(core, (x, y), (6, 3), -4, 0, 360, (150, 170, 255), -1, cv2.LINE_AA)
    out = img.astype(np.float32) + glowl + cv2.GaussianBlur(core, (0, 0), 1.5)
    out = np.clip(out, 0, 255).astype(np.uint8)
    rng = np.random.default_rng(7)
    out = np.clip(out.astype(np.float32) + rng.normal(0, 5, (H, W, 1)), 0, 255).astype(np.uint8)
    return cv2.resize(out, (768, 1376), interpolation=cv2.INTER_AREA)


SCENES = {k[2:]: v for k, v in globals().items() if k.startswith("s_")}

if __name__ == "__main__":
    out = sys.argv[1]
    names = sys.argv[2:] or list(SCENES)
    os.makedirs(out, exist_ok=True)
    for n in names:
        cv2.imwrite(os.path.join(out, n + ".png"), SCENES[n]())
        print("ok", n)
