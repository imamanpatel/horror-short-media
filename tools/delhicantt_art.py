#!/usr/bin/env python3
"""Build the car / road shots for series/delhicantt by compositing saved scene art (no image service needed).

usage: python3 tools/delhicantt_art.py series/delhicantt/img
"""
import os, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
rng = np.random.default_rng(7)


def load(p):
    return cv2.imread(os.path.join(HERE, "series", p)).astype(np.float32) / 255


LADY = load("dowhill/img/grey_lady.png")
ROAD = load("dowhill/img/death_road.png")
# the source is dark: clean the compression noise before relighting, and keep the hair black
CLEAN = cv2.fastNlMeansDenoisingColored(np.clip(LADY ** 0.6 * 255, 0, 255).astype(np.uint8), None, 7, 7, 5, 15).astype(np.float32) / 255
CLEAN = np.clip((CLEAN - 0.10) / 0.90, 0, 1)


def lady_mask():
    g = np.clip(LADY ** 0.5 * 255, 0, 255).astype(np.uint8)
    m = np.full(g.shape[:2], cv2.GC_BGD, np.uint8)
    m[485:1205, 275:660] = cv2.GC_PR_BGD
    body = np.array([[335, 520], [385, 497], [430, 520], [442, 600], [465, 660], [462, 760], [520, 900], [600, 1060], [560, 1150],
                     [480, 1190], [300, 1170], [310, 1000], [328, 820], [306, 780], [345, 730], [335, 640], [322, 580]])
    cv2.fillPoly(m, [body], cv2.GC_PR_FGD)
    core = np.array([[350, 530], [385, 510], [420, 530], [425, 610], [450, 680], [445, 760], [480, 960], [480, 1150], [325, 1150],
                     [340, 900], [350, 780], [350, 660]])
    cv2.fillPoly(m, [core], cv2.GC_FGD)
    cv2.grabCut(g, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    a = ((m == 1) | (m == 3)).astype(np.float32)
    keep = np.zeros(g.shape[:2], np.uint8)  # drop the bright road the cut-out grabs beside the dress
    cv2.fillPoly(keep, [np.array([[300, 480], [480, 480], [480, 660], [468, 770], [492, 860], [535, 960], [590, 1035], [645, 1085],
                                  [560, 1160], [480, 1195], [285, 1180], [296, 1040], [318, 840], [300, 790], [300, 600]])], 1)
    a = a * keep
    return cv2.GaussianBlur(a, (0, 0), 2.2)


MASK = lady_mask()


def curve(im, g=0.6, gain=1.15):
    return np.clip(np.clip(im, 0, 1) ** g * gain, 0, 1)


def place(src, cx, cy, scale, interp=cv2.INTER_CUBIC, w=W, h=H, border=cv2.BORDER_REFLECT_101):
    """Canvas (w, h) showing src scaled, with src point (cx, cy) at the canvas centre."""
    M = np.float32([[scale, 0, w / 2 - cx * scale], [0, scale, h / 2 - cy * scale]])
    return cv2.warpAffine(src, M, (w, h), flags=interp, borderMode=border)


def hblur(im, n, angle=0):
    k = np.zeros((n, n), np.float32); k[n // 2] = 1
    k = cv2.warpAffine(k, cv2.getRotationMatrix2D((n / 2, n / 2), angle, 1), (n, n)); k /= k.sum()
    return cv2.filter2D(im, -1, k)


def glow(im, x, y, r, bgr, a=1.0, sy=1.0):
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32)
    d = np.sqrt((xx - x) ** 2 + ((yy - y) / sy) ** 2) / r
    return 1 - (1 - im) * (1 - np.exp(-d * d * 3)[..., None] * np.float32(bgr) * a)


def over(bg, fg, a):
    a = a[..., None] if a.ndim == 2 else a
    return bg * (1 - a) + fg * a


def shape(pts, blur=1.5, rounded=0, w=W, h=H):
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.int32(pts)], 255, cv2.LINE_AA)
    if rounded:
        m = cv2.GaussianBlur(m, (0, 0), rounded); m = np.clip((m.astype(np.float32) - 127) * 8 + 127, 0, 255).astype(np.uint8)
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), blur)


def eyes(im, pts, r=7, a=1.0):
    for x, y in pts:
        im = glow(im, x, y, r * 5, (0.95, 0.85, 0.75), 0.45 * a)
        im = glow(im, x, y, r, (1, 1, 1), 1.0 * a, sy=0.7)
    return im


def lady(cx, cy, s, g=0.5, gain=1.25, w=W, h=H):
    """Relit lady + mask on a canvas; src point (cx, cy) at the canvas centre."""
    f = place(CLEAN, cx, cy, s, w=w, h=h)
    f = np.clip(f + (f - cv2.GaussianBlur(f, (0, 0), 1.2 * s)) * 0.7, 0, 1)
    f = np.clip(f ** (g * 1.75) * gain * 1.15, 0, 1)
    f = f * 0.25 + f * f * (3 - 2 * f) * 0.78 * np.float32([1.0, 0.99, 0.97])  # contrast: black hair, bright skin
    f = np.clip(f, 0, 1)
    return f, place(MASK, cx, cy, s, cv2.INTER_LINEAR, w, h, cv2.BORDER_CONSTANT)


def grain(im, s=0.022):
    n = rng.normal(0, s, im.shape[:2]).astype(np.float32)
    return np.clip(im + cv2.GaussianBlur(n, (0, 0), 0.8)[..., None] * 1.5, 0, 1)


def src2(cx, cy, s, x, y):
    return W / 2 + (x - cx) * s, H / 2 + (y - cy) * s


def window_run():
    """Hook: she keeps pace right outside the side window of a speeding car."""
    cx, cy, s = 385, 583, 4.6
    f, m = lady(cx, cy, s, 0.45, 1.3)
    bg = hblur(curve(place(LADY, 250, 560, 2.4), 0.95, 1.05), 161)
    for y, c in ((430, (0.35, 0.65, 1.0)), (560, (0.5, 0.75, 1.0)), (1180, (0.3, 0.5, 0.9))):  # streetlight streaks
        st = np.zeros_like(bg); cv2.line(st, (0, y), (W, y + 14), c, 9); bg = np.clip(bg + hblur(st, 121) * 0.9, 0, 1)
    ghost = hblur(f, 61); gm = hblur(m, 61)
    im = over(bg, ghost, np.roll(gm, 70, 1) * 0.45)
    im = over(im, f, m)
    im = glow(im, 560, 880, 520, (0.55, 0.42, 0.3), 0.5)
    im = eyes(im, [src2(cx, cy, s, 366, 566), src2(cx, cy, s, 387, 565)], 9)
    im = 1 - (1 - im) * (1 - 0.06)  # glass
    for x in (180, 330, 820):  # reflections on the glass
        r = shape([(x, 200), (x + 70, 200), (x - 190, 1500), (x - 260, 1500)], 22); im = np.clip(im + r[..., None] * 0.055, 0, 1)
    win = shape([(70, 560), (330, 250), (1180, 215), (1180, 1390), (60, 1370)], 1.5, 26)
    car = np.zeros((H, W, 3), np.float32) + np.float32([0.045, 0.035, 0.03])
    car = glow(car, 300, 1850, 800, (0.05, 0.22, 0.5), 0.8, 0.6)
    trim = shape([(40, 545), (315, 220), (1200, 185), (1200, 1425), (30, 1405)], 2, 26)
    car = over(car, np.float32([0.12, 0.10, 0.09]) * np.ones_like(car), trim * 0.8)
    sill = shape([(0, 1425), (W, 1440), (W, 1470), (0, 1455)], 8); car = np.clip(car + sill[..., None] * np.float32([0.1, 0.22, 0.4]), 0, 1)
    h = shape([(160, 1610), (470, 1625), (470, 1665), (160, 1655)], 3, 8); car = np.clip(car + h[..., None] * np.float32([0.12, 0.2, 0.32]), 0, 1)
    return over(car, im, win)


def headlights(im, y=1500):
    im = glow(im, 250, y + 500, 900, (0.45, 0.75, 1.0), 0.6, 1.0)
    return glow(im, 830, y + 500, 900, (0.45, 0.75, 1.0), 0.6, 1.0)


def road_lift():
    """She stands on the road edge, caught in the headlights."""
    bg = curve(place(ROAD, 400, 700, 1.42), 0.58, 1.15)
    bg = headlights(bg)
    cx, cy, s = 440, 655, 1.15
    f, m = lady(cx, cy, s, 0.42, 1.35)
    f = np.clip(f * np.float32([0.95, 1.02, 1.1]), 0, 1)
    sh = cv2.GaussianBlur(np.roll(m, (30, 40), (0, 1)), (0, 0), 22)
    im = bg * (1 - 0.45 * sh[..., None])
    im = over(im, f, m)
    halo = cv2.GaussianBlur(m, (0, 0), 45)[..., None] * (1 - m[..., None])
    im = np.clip(im + halo * np.float32([0.35, 0.33, 0.3]) * 0.8, 0, 1)
    return eyes(im, [src2(cx, cy, s, 367, 566), src2(cx, cy, s, 386, 565)], 4)


def lady_close():
    """Face to face: she asks for the lift."""
    cx, cy, s = 385, 610, 5.4
    f, m = lady(cx, cy, s, 0.42, 1.35)
    bg = cv2.GaussianBlur(curve(place(LADY, 400, 560, 3.0), 0.85, 1.0), (0, 0), 14)
    im = over(bg, f, m)
    im = glow(im, 200, 1750, 800, (0.15, 0.45, 0.9), 0.55)
    return eyes(im, [src2(cx, cy, s, 366, 566), src2(cx, cy, s, 387, 565)], 10)


def zoomblur(im, cx, cy, n=24, k=0.012):
    acc = np.zeros_like(im)
    for i in range(n):
        acc += cv2.warpAffine(im, cv2.getRotationMatrix2D((cx, cy), 0, 1 + i * k), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REFLECT_101)
    return acc / n


def mirror(frame_pts, glass_pts, inside, bg):
    fr = shape(frame_pts, 2, 30); gl = shape(glass_pts, 2, 26)
    body = np.ones_like(bg) * np.float32([0.06, 0.05, 0.045])
    im = over(bg, body, fr)
    rim = np.clip(fr - cv2.erode(fr, np.ones((13, 13))), 0, 1); im = np.clip(im + rim[..., None] * np.float32([0.28, 0.24, 0.2]), 0, 1)
    return over(im, inside, gl)


def mirror_run():
    """The wing mirror: the road behind… and she is still there."""
    bg = zoomblur(curve(place(ROAD, 400, 690, 1.42), 0.58, 1.2), 560, 760)
    bg = glow(headlights(bg), 560, 760, 420, (0.4, 0.35, 0.3), 0.4)
    cx, cy, s = 385, 660, 2.55
    f, m = lady(cx, cy, s, 0.45, 1.35)
    ins = over(zoomblur(curve(place(LADY, cx, cy, s), 0.9, 1.0), 540, 930, 16, 0.01), f, m)
    ins = eyes(ins, [src2(cx, cy, s, 366, 566), src2(cx, cy, s, 387, 565)], 6)
    ins = glow(ins, 540, 900, 520, (0.35, 0.3, 0.25), 0.4)
    im = mirror([(120, 560), (900, 500), (985, 640), (960, 1290), (200, 1330), (95, 1200)],
                [(165, 610), (880, 552), (940, 660), (918, 1245), (225, 1282), (145, 1180)], ins, bg)
    door = shape([(0, 1500), (420, 1330), (560, 1325), (760, 1560), (W, 1640), (W, H), (0, H)], 3, 10)
    im = over(im, np.ones_like(im) * np.float32([0.05, 0.04, 0.035]), door)
    edge = np.clip(door - np.roll(door, 10, 0), 0, 1); return np.clip(im + edge[..., None] * np.float32([0.25, 0.22, 0.2]), 0, 1)


def far_ghost():
    """The same bend, years later: a faint figure and red tail-lights."""
    im = curve(place(ROAD, 400, 700, 1.42), 0.55, 1.2)
    cx, cy, s = 385, 830, 0.75
    f, m = lady(cx, cy, s, 0.42, 1.5)
    sx, sy = 40, -70
    f = np.roll(f, (sy, sx), (0, 1)); m = np.roll(m, (sy, sx), (0, 1))
    halo = cv2.GaussianBlur(m, (0, 0), 38)[..., None]
    im = np.clip(im + halo * np.float32([0.5, 0.45, 0.4]), 0, 1)
    im = over(im, f, m * 0.85)
    for x in (250, 830):
        im = glow(im, x, 1560, 330, (0.1, 0.12, 1.0), 0.95, 0.55); im = glow(im, x, 1560, 60, (0.5, 0.6, 1.0), 1.0, 0.5)
    return im


def back_seat():
    """Rear-view mirror: someone is sitting on the back seat."""
    bg = cv2.GaussianBlur(curve(place(ROAD, 400, 640, 1.6), 0.55, 1.15), (0, 0), 9)
    bg = headlights(bg, 1350)
    cx, cy, s = 385, 590, 4.4
    f, m = lady(cx, cy, s, 0.45, 1.3)
    seat = np.ones((H, W, 3), np.float32) * np.float32([0.10, 0.09, 0.10])
    seat = glow(seat, 900, 820, 460, (0.10, 0.2, 0.4), 0.5); seat = glow(seat, 160, 840, 380, (0.5, 0.4, 0.3), 0.5)
    ins = over(seat, f, m)
    ins = eyes(ins, [src2(cx, cy, s, 366, 566), src2(cx, cy, s, 387, 565)], 9)
    stem = shape([(500, 0), (580, 0), (570, 640), (510, 640)], 3); bg = over(bg, np.ones_like(bg) * 0.04, stem)
    im = mirror([(50, 640), (1030, 620), (1050, 1180), (110, 1210)], [(92, 682), (992, 663), (1008, 1140), (145, 1167)], ins, bg)
    dash = shape([(0, 1560), (300, 1500), (780, 1500), (W, 1560), (W, H), (0, H)], 4, 12)
    im = over(im, np.ones_like(im) * np.float32([0.04, 0.035, 0.03]), dash)
    im = glow(im, 330, 1760, 260, (0.15, 0.5, 1.0), 0.6, 0.5)
    return im


if __name__ == "__main__":
    out = sys.argv[1]
    for fn in (window_run, road_lift, lady_close, mirror_run, far_ghost, back_seat):
        if len(sys.argv) > 2 and fn.__name__ not in sys.argv[2:]:
            continue
        cv2.imwrite(os.path.join(out, fn.__name__ + ".png"), (grain(fn()) * 255).astype(np.uint8))
        print(fn.__name__)
