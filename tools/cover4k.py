# 4K reel cover: python3 cover4k.py in.png out.jpg "भाग 1" "title" "hook line"
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
src, out, badge, title, hook = sys.argv[1:6]
im = cv2.resize(cv2.imread(src), (2160, 3840), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); H, W = im.shape[:2]
import os; sh = int(os.environ.get("SHIFT", "0"))                                                  # move the picture up so the face clears the title
if sh: im = np.vstack([im[sh:], np.repeat(im[-1:], sh, 0) * .3])
hi = np.clip(im - 205, 0, 255); im = im + .6 * (cv2.GaussianBlur(hi, (0, 0), 30) + cv2.GaussianBlur(hi, (0, 0), 9))
im = (im - 12) * 1.15                                                                              # contrast
hsv = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 1.15
im = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H * .4) / (H * .62)) ** 2); v = np.clip(1.15 - .7 * r ** 2, .3, 1)
y = np.linspace(0, 1, H)[:, None]; v = v * np.clip(1 - 1.5 * np.maximum(0, (y - .58) / .42) ** 1.2, .12, 1)
im = np.clip(im * v[..., None], 0, 255).astype(np.uint8)
pil = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
F = "/home/claude/horror-short-media/fonts/"; DV, LT = F + "HindDeva-Bold.ttf", F + "HindLatin-Bold.ttf"
def runs(t):
    o = []
    for ch in t:
        dev = '\u0900' <= ch <= '\u097F' or (ch == ' ' and o and o[-1][0])
        if o and o[-1][0] == dev: o[-1][1] += ch
        else: o.append([dev, ch])
    return o
def mtext(y, t, s, fill, stroke, draw=True, maxw=None):
    while True:
        fd = ImageFont.truetype(DV, s, layout_engine=ImageFont.Layout.RAQM); fl = ImageFont.truetype(LT, s, layout_engine=ImageFont.Layout.RAQM)
        rs = [(fd if dv else fl, x) for dv, x in runs(t)]; w = sum(d.textlength(x, font=f) for f, x in rs)
        if not maxw or w <= maxw: break
        s -= 6
    x = (W - w) / 2
    if draw:
        for f, tx in rs: d.text((x, y), tx, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0)); x += d.textlength(tx, font=f)
    return w
w = mtext(0, badge, 140, "white", 0, draw=False); x = (W - w) / 2
d.rounded_rectangle((x - 74, 2290, x + w + 74, 2496), 42, fill=(200, 14, 20)); mtext(2286, badge, 140, "white", 0)
mtext(2570, title, 400, (255, 214, 40), 24, maxw=1960)
mtext(3060, hook, 144, (255, 255, 255), 12, maxw=1960)
pil.save(out, quality=95); pil.resize((360, 640)).save(out.replace(".jpg", "_prev.jpg"))
