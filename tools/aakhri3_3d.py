#!/usr/bin/env python3
"""Aakhri Insaan Part 3 (finale), 3D: smooths the Blender frames to 30 fps, grades, adds subtitles and sound.
frames: SHOTMOD=shots_tv tools/b3d/render3d.py. usage: HS_SAVED=1 HS_SCORE_VOL=0 python3 tools/terahvi_3d.py <framesdir> <out.mp4> | <framesdir> --stills out.jpg t ... | <framesdir> --cover out.jpg"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, functools
try: import cairo
except ImportError: import cairocffi as cairo; sys.modules["cairo"] = cairo
import flat_kit as kit
from flat_kit import *
import audio_fx
import direct
kit.VOICE_FX, kit.VOICE_TAG = (lambda x, pitch, default: x), "plain1"
DATA = json.load(open(os.path.join(kit.HERE, "series/aakhri3/episodes.json"), encoding="utf-8"))
IDS, START, CUE, END, TOTAL = kit.setup("aakhri3", DATA["hold"]); IDS, START, CUE, END, TOTAL = direct.apply(kit, DATA)
src_ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voicenote2_anim.py"), encoding="utf-8").read()
exec("def breath" + src_.split("def breath")[1].split('if __name__')[0])
FR = sys.argv[1]; W, H = 1080, 1920; FPS = 30
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "b3d")); import timing as TM
P_, Q_, G_, _E = TM.load("aakhri3"); T0 = 0.; ENDT = END
SH = [("later3", 0., 4.4), ("nailroti", 4.4, 8.3), ("boyq3", 8.3, 11.3), ("maab", 11.3, 15.7), ("back", 15.7, 22.4), ("shut", 22.4, 25.8), ("empty3", 25.8, 31.0), ("boyl", 31.0, 35.0), ("maag3", 35.0, 39.95), ("grave", 39.95, 42.0), ("black", 42.0, 45.6), ("smile3", 45.6, 48.8), ("black", 48.8, 999.)]
POV = set()
rate = lambda n: 30 if os.path.isdir(f"{FR}30/{n}") else 15
dr = lambda n: f"{FR}30/{n}" if rate(n) == 30 else f"{FR}/{n}"
@functools.lru_cache(16)
def rd(n, i, m=""): return cv2.imread(f"{dr(n)}/{m}{i:04d}.png")
@functools.lru_cache(4)
def cnt(n): return len([f for f in os.listdir(dr(n)) if f[0].isdigit()])
@functools.lru_cache(3)
def flow(n, i):
    a, b = [cv2.cvtColor(cv2.resize(cv2.convertScaleAbs(rd(n, k), alpha=1.6), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for k in (i, i + 1)]
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); h, w = a.shape; g = np.stack(np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)), -1)
    f1, f2 = d.calc(a, b, None), d.calc(b, a, None); R1 = cv2.absdiff(cv2.remap(b, g + f1, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), a); R2 = cv2.absdiff(cv2.remap(a, g + f2, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), b); err = R1.mean(); occ = cv2.GaussianBlur(cv2.dilate(cv2.GaussianBlur(cv2.max(R1, R2), (0, 0), 2), np.ones((15, 15), np.uint8)), (0, 0), 4)
    up = lambda f: cv2.resize(f, (w * 2, h * 2)) * 2; return up(f1), up(f2), err, cv2.resize(occ, (w * 2, h * 2))
def at(n, x, m=""):
    """Frame n[x] at a fractional position, motion-compensated."""
    N = cnt(n); x = min(max(x, 0), N - 1); i = int(x); k = x - i
    if k < .02 or i + 1 >= N: return rd(n, i, m)
    f1, f2, err, occ = flow(n, i)
    if err > 7: return rd(n, i + (k > .5), m)
    h, w = f1.shape[:2]; g = np.stack(np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)), -1)
    a = cv2.remap(rd(n, i, m), g + f2 * k, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); b = cv2.remap(rd(n, i + 1, m), g + f1 * (1 - k), None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m_ = occ; w2 = cv2.merge([np.clip((m_.astype(np.float32) - 16) * 16, 0, 255).astype(np.uint8)] * 3); mixd, near = cv2.addWeighted(a, 1 - k, b, k, 0), rd(n, i, m) if k < .5 else rd(n, i + 1, m)
    return cv2.add(cv2.multiply(mixd, 255 - w2, scale=1 / 255), cv2.multiply(near, w2, scale=1 / 255))      # where the two disagree (a blink), take one real frame instead of a double image

# ------------------------------------------------------------------ finishing
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = cv2.merge([np.clip((1.06 - .62 * (((xx / W - .5) * 1.15) ** 2 + ((yy / H - .47) * .95) ** 2) ** .9 * 1.9) * 255, 60, 255).astype(np.uint8)] * 3)
rg = np.random.default_rng(1); GR = [cv2.merge([cv2.GaussianBlur(rg.normal(0, 1, (H + 64, W + 64)).astype(np.float32), (0, 0), .8)] * 3) for _ in range(2)]; GP = [np.clip(g * 7, 0, 60).astype(np.uint8) for g in GR]; GN = [np.clip(-g * 7, 0, 60).astype(np.uint8) for g in GR]
x_ = np.arange(256) / 255.; LUT = np.stack([np.clip(255 * (x_ ** e * g + o), 0, 255) for e, g, o in ((.88, 1.05, .016), (.91, 1.07, .006), (.90, 1.13, .002))], -1).astype(np.uint8)[:, None, :]   # cool shadows, warm lights
DU = rg.random((46, 6))
def dust(t, amt):
    q = np.zeros((H // 4, W // 4, 3), np.uint8)
    for a, b, c, d, e, f in DU:
        x = (a + .018 * t * (c - .5) + .012 * math.sin(t * .7 + d * 6)) % 1; y = (b - .012 * t * (.4 + d) + .01 * math.sin(t * .9 + e * 6)) % 1; v = int(150 * amt * (.3 + .7 * e) * (.6 + .4 * math.sin(t * 2 + f * 6))); cv2.circle(q, (int(x * W * 4), int(y * H * 4)), int((1.0 + 2.6 * f * f) * 16), (v, int(v * .95), int(v * .85)), -1, cv2.LINE_AA, 4)
    return cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.0), (W, H))
HIT = [(6.0, 6), (15.65, 12), (20.0, 6), (39.95, 8), (47.1, 9)]
def jitter(t, n): a = sum(v * math.exp(-(t - k) * 11) for k, v in HIT if k <= t < k + .5); r = np.random.default_rng(int(t * 30)); return a * r.normal(), a * r.normal()
def frame(i):
    if i / FPS >= ENDT: return np.zeros((H, W, 3), np.uint8)
    t = i / FPS + T0; s_ = next(s for s in SH if s[1] - 1e-6 <= t < s[2] - 1e-6); n, a = s_[0], s_[3] if len(s_) > 3 else s_[1]
    if n == "black": return np.zeros((H, W, 3), np.uint8)
    im = cv2.resize(at(n, (t - a) * rate(n)), (W, H), interpolation=cv2.INTER_CUBIC)
    im = cv2.addWeighted(im, 1.45, cv2.GaussianBlur(im, (0, 0), 1.6), -.45, 0)
    jx, jy = jitter(t, n)
    if jx or jy: im = cv2.warpAffine(im, np.float32([[1.012, 0, jx - 6], [0, 1.012, jy - 11]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    sm = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hi = cv2.subtract(sm, (165, 165, 165, 0)); im = cv2.add(im, cv2.resize(cv2.convertScaleAbs(cv2.GaussianBlur(hi, (0, 0), 14), alpha=.9), (W, H)))   # bloom
    im = cv2.add(im, dust(t, .5 if n in ("later3", "empty3", "back") else .35)); im = cv2.LUT(im, LUT); im = cv2.multiply(im, VIG, scale=1 / 255)
    if t - T0 < .1: im = cv2.convertScaleAbs(im, alpha=.5 + 5 * (t - T0))
    r = np.random.default_rng(i); ox, oy = r.integers(0, 64, 2); g = i % 2; im = cv2.subtract(cv2.add(im, GP[g][oy:oy + H, ox:ox + W]), GN[g][oy:oy + H, ox:ox + W]); return im
kit.frame = frame; kit.W, kit.H, kit.FPS = W, H, FPS
def creak(): x = T(.9); f = 190 + 120 * x + 30 * np.sin(2 * np.pi * 7 * x); return band(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.5 + .5 * np.sin(2 * np.pi * 23 * x)), 250, 2600) * np.sin(np.pi * np.clip(x / .9, 0, 1)) ** .6 * .55
def step(): x = T(.35); return (np.sin(2 * np.pi * 62 * x) * np.exp(-x / .07) + band(noise(x), 200, 1400) * np.exp(-x / .03) * .4) * .9
def scrape(): x = T(.45); return band(noise(x), 500, 3200) * np.sin(np.pi * x / .45) ** .7 * (.6 + .4 * np.sin(2 * np.pi * 31 * x)) * .5
def slam(): x = T(1.4); return (np.sin(2 * np.pi * 52 * x) * np.exp(-x / .22) + band(noise(x), 90, 1600) * np.exp(-x / .06) * 1.1 + band(noise(x), 60, 500) * np.exp(-x / .35) * .3) * 1.1
def knock1(): x = T(.4); return (np.sin(2 * np.pi * 138 * x) * np.exp(-x / .045) + np.sin(2 * np.pi * 83 * x) * np.exp(-x / .08) * .8 + band(noise(x), 300, 2200) * np.exp(-x / .012) * .6) * .9
def rock(): x = T(.7); return band(np.sign(np.sin(2 * np.pi * np.cumsum(95 + 40 * np.sin(np.pi * x / .7)) / SR)), 200, 1500) * np.sin(np.pi * x / .7) ** 1.5 * .35
if __name__ == "__main__":
    a = sys.argv[2:]
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    Y, R_ = r"\c&H0030C8FF&", r"\c&H002828E6&"
    if a[0] == "--cover": kit.cover(a[1], 47.7, [("आखिरी इंसान", 210, 120, "&H00FFFFFF&"), ("PART 3 · अंत", 360, 130, "&H002828E6&")]); sys.exit()
    kit.PAUSES = {(CUE[i][0][0], round(CUE[i][0][1], 2)): list(G_[k]) for k, i in enumerate(IDS)}
    hook = [("रोटी के अंदर", 190), ("इंसानी नाखून", 330)]
    card = [("आखिरी इंसान · समाप्त", "Hook", 330, .1, ""), ("उस लड़के के अंदर कौन था?", "Card", 480, .4, R_), ("कमेंट में बताओ", "Card", 620, .8, ""), ("फ़ॉलो करो", "Card", 1610, 1.1, Y)]
    kit.captions(hook, {"रोटी", "नाखून", "बारी", "पिशाच", "पलकें", "आखिरी", "इंसान", "जन्म", "कब्रिस्तान", "अंदर", "सच"}, card, hook_end=2.6)
    ev = [(0., boom(1.6, 40), .6), (4.4, scrape(), .6), (6.0, sting(), .7), (11.3, boom(1.4, 42), .4), (15.65, slam(), 1.2), (15.65, boom(2., 34), .8), (20.0, sting(), .6), (22.4, breath(1.8), .5),
          (25.8, boom(1.8, 36), .7), (31.0, boom(1.2, 44), .3), (39.95, sting(), .8), (39.95, boom(2., 32), .9), (42.0, boom(2.4, 30), .9), (47.1, sting(), .9)]
    ev = [(o, x, g) for o, x, g in ev if o < ENDT - .1] + [(48.8, boom(2.6, 30), 1.1)]
    kit.mix(ev, ENDT * .8, hushes=[15.6, 41.95, 48.75], seed=97); sys.exit(kit.render(a[0]))
