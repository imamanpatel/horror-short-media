#!/usr/bin/env python3
"""Tedhi Tasveer, 3D version: smooths the Blender frames to 30 fps, grades, adds subtitles and sound.
frames: SHOTMOD=shots_tt tools/b3d/render3d.py. usage: HS_SAVED=1 HS_SCORE_VOL=0 python3 tools/tedhi_3d.py <framesdir> <out.mp4> | <framesdir> --stills out.jpg t ... | <framesdir> --cover out.jpg"""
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
DATA = json.load(open(os.path.join(kit.HERE, "series/tedhi3d/episodes.json"), encoding="utf-8"))
IDS, START, CUE, END, TOTAL = kit.setup("tedhi3d", DATA["hold"]); IDS, START, CUE, END, TOTAL = direct.apply(kit, DATA)
PH = [c for s_ in IDS for c in CUE[s_]]; PP = [c[1] for c in PH]; QQ = [c[2] for c in PH]
src_ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voicenote2_anim.py"), encoding="utf-8").read()
exec("def breath" + src_.split("def breath")[1].split('if __name__')[0])
FR = sys.argv[1]; W, H = 1080, 1920; FPS = 30
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "b3d")); import timing; P_, Q_, G_, ENDT = timing.load("tedhi3d")
g = lambda k, i, e=1, d=0.: G_[k][i][e] if i < len(G_[k]) else P_[k] + d * (Q_[k] - P_[k])      # the same times as tools/b3d/shots_tt.py
T_FIX, T_FIVE, T_JERK, T_SLAM = g(5, 0, 1, .5) + .55, g(9, 0, 1, .5), P_[10] + .55 * (g(10, 1, 0, .6) - P_[10]), g(10, 1, 1, .7) + .55
N5 = [g(11, 0, 1, .3), g(11, 1, 1, .5), g(11, 2, 1, .7), g(11, 3, 1, .85)]; KN = [g(13, 0, 1, .6) + .05 + .26 * i for i in range(3)] + [Q_[14] + .12 + .2 * i for i in range(3)]; CT = [P_[11]] + N5 + [P_[12]]
SH = [("hook", 0., P_[1]), ("four", P_[1], P_[2]), ("door0", P_[2], P_[3]), ("dadi1", P_[3], P_[5]), ("fix", P_[5], P_[6]), ("day1", P_[6], P_[7]), ("day2", P_[7], P_[8]), ("day3", P_[8], P_[9]), ("five", P_[9], P_[10]), ("tilt", P_[10], P_[11])] + [("count%d" % n_, CT[i], CT[i + 1]) for i, n_ in enumerate((0, 2, 1, 3, 4))] + [("chair", P_[12], P_[13]), ("knock", P_[13], P_[14]), ("last", P_[14], ENDT), ("black", ENDT, 99.)]
POV = set()
rate = lambda n: 30 if os.path.isdir(f"{FR}30/{n}") else 15     # fast moves are rendered at a true 30 fps (R3D_FPS=30, <framesdir>30): interpolation ghosts there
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
HIT = [(T_FIVE, 5), (T_SLAM, 16), (N5[3], 5)] + [(k, 9) for k in KN]
def jitter(t, n): a = sum(v * math.exp(-(t - k) * 11) for k, v in HIT if k <= t < k + .5); r = np.random.default_rng(int(t * 30)); return a * r.normal(), a * r.normal()
def frame(i):
    t = i / FPS; n, a, b = next(s for s in SH if s[1] - 1e-6 <= t < s[2] - 1e-6)
    if n == "black": return np.zeros((H, W, 3), np.uint8)
    im = cv2.resize(at(n, (t - a) * rate(n)), (W, H), interpolation=cv2.INTER_CUBIC)
    im = cv2.addWeighted(im, 1.45, cv2.GaussianBlur(im, (0, 0), 1.6), -.45, 0)
    jx, jy = jitter(t, n)
    if jx or jy: im = cv2.warpAffine(im, np.float32([[1.012, 0, jx - 6], [0, 1.012, jy - 11]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    sm = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hi = cv2.subtract(sm, (165, 165, 165, 0)); im = cv2.add(im, cv2.resize(cv2.convertScaleAbs(cv2.GaussianBlur(hi, (0, 0), 14), alpha=.9), (W, H)))   # bloom
    im = cv2.add(im, dust(t, .7 if n == "day1" else .45)); im = cv2.LUT(im, LUT); im = cv2.multiply(im, VIG, scale=1 / 255)
    if t < .1: im = cv2.convertScaleAbs(im, alpha=.5 + 5 * t)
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
    if a[0] == "--cover": kit.cover(a[1], T_FIVE + .9, [("इस तस्वीर को", 210, 112, "&H00FFFFFF&"), ("सीधा मत करना", 360, 150, "&H002828E6&")]); sys.exit()
    kit.PAUSES = {(c[0], round(c[1], 2)): G_[k] for k, c in enumerate(PH)}
    kit.captions([("इस तस्वीर को", 190), ("सीधा मत करना", 330)], {"टेढ़ी", "बंद", "सीधा", "दरवाज़ा", "खुला", "पाँच", "वो", "दादी", "दस्तक", "बाहर", "मत"},
        [("आप होते तो सीधी करते?", "Hook", 330, .1, ""), ("हाँ या ना?", "Card", 480, .4, r"\c&H002828E6&"), ("कमेंट करो", "Card", 600, .4, ""), ("फ़ॉलो करो", "Card", 1610, .8, r"\c&H0030C8FF&")], hook_end=2.6)
    ev = [(0, boom(1.6, 40), .6), (.25, scrape(), 1.), (P_[2] + .1, boom(1.4, 42), .5), (P_[3], bangles(), .8), (T_FIX - .55, scrape(), 1.), (T_FIX, step(), .6), (P_[6] + .5, creak(), .7), (P_[7] + .35, creak(), .9), (P_[8] + .3, creak(), 1.1), (T_FIVE, sting(), .9), (T_FIVE, boom(2., 34), .9), (T_FIVE + 1.2, breath(1.6), .7),
          (T_JERK, scrape(), 1.2), (T_SLAM, slam(), 1.3)] + [(k, step(), .55) for k in N5[:3]] + [(N5[3], sting(), .9), (N5[3], boom(1.8, 36), .8), (P_[12] + .1, rock(), 1.), (P_[12] + 1.1, rock(), .9)] + [(k, knock1(), 1.2) for k in KN[:3]] + [(P_[14] + .5, scrape(), .6), (P_[14] + 1.5, creak(), .7)] + [(k, knock1(), 1.5) for k in KN[3:]] + [(ENDT, boom(2.6, 30), 1.1)]
    kit.mix(ev, P_[8], hushes=(T_FIVE, N5[3], KN[0], ENDT - .05), seed=71); sys.exit(kit.render(a[0]))
