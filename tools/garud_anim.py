#!/usr/bin/env python3
"""Garud Puran (मरने के बाद), painted stills: slow push, fog, embers, flicker, shake on the narak cuts, subtitles and sound.
usage: HS_SAVED=1 HS_SCORE_VOL=0 python3 tools/garud_anim.py <imgdir> <out.mp4> | <imgdir> --stills out.jpg t ... | <imgdir> --cover out.jpg"""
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
DATA = json.load(open(os.path.join(kit.HERE, "series/garud/episodes.json"), encoding="utf-8"))
IDS, START, CUE, END, TOTAL = kit.setup("garud", DATA["hold"]); IDS, START, CUE, END, TOTAL = direct.apply(kit, DATA)
src_ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voicenote2_anim.py"), encoding="utf-8").read()
exec("def breath" + src_.split("def breath")[1].split('if __name__')[0])
FR = sys.argv[1]; W, H = 1080, 1920; FPS = 30
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "b3d")); import timing as TM
P_, Q_, G_, _E = TM.load("garud"); T0 = 0.; ENDT = END
ST = [START[i] for i in IDS]
import live2d
MOV = {0: ((-60, 0), (60, 0), 0., .3, ('blink', 'drift')), 1: ((0, -40), (0, 40), 0., .5, ('fire', 'drift', 'breathe')), 2: ((-70, 0), (30, 0), 0., .4, ('fire', 'breathe')), 3: ((60, 0), (-40, 0), .1, .3, ('fire', 'breathe')),
       4: ((-40, 0), (40, 0), .2, .4, ('fire',)), 5: ((-30, 20), (30, -20), 0., .3, ('breathe', 'drift')), 6: ((40, 0), (-40, 0), 0., .3, ('slither', 'fire')), 7: ((0, 30), (0, -30), 0., .3, ('fire', 'boil')),
       8: ((-90, 0), (40, 0), 0., .3, ('fire', 'breathe')), 9: ((40, 0), (60, -20), .3, .5, ('fire', 'breathe')), 10: ((0, 0), (0, 0), 0., 0., ('blink',))}
# scene: (image, t0, t1, zoom from, zoom to, centre x0,y0 -> x1,y1, shake)
SC_ = [(0, 1.06, 1.0, (.52, .26), (.5, .5), 0), (1, 1.0, 1.12, (.5, .55), (.5, .5), 0), (2, 1.05, 1.4, (.5, .55), (.5, .3), 0), (3, 1.0, 1.12, (.5, .55), (.45, .6), 0), (3, 1.12, 1.3, (.45, .6), (.42, .66), 0),
       (4, 1.08, 1.2, (.5, .5), (.5, .45), 1), (5, 1.05, 1.25, (.5, .5), (.42, .5), 1), (6, 1.05, 1.2, (.5, .6), (.5, .5), 1), (7, 1.0, 1.2, (.5, .5), (.62, .42), 0), (7, 1.2, 1.55, (.62, .42), (.66, .36), 0), (0, 1.9, 2.4, (.53, .2), (.53, .2), 0)]
SH = [(f"s{k}", 0. if k == 0 else ST[k], ST[k + 1] if k + 1 < len(ST) else ENDT) for k in range(len(ST))] + [("black", ENDT, 999.)]
@functools.lru_cache(12)
def IM(k): im = cv2.imread(f"{FR}/{k}.png"); return cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
@functools.lru_cache(12)
def DP(k): d = cv2.imread(f"{FR}/d{k}.png", 0); return cv2.GaussianBlur(cv2.resize(d, (W, H)).astype(np.float32) / 255., (0, 0), 6)
def lerp(a, b, u): return a + (b - a) * u
def view(k, z, cx, cy, sx=0., sy=0.):
    im = IM(k); M = np.float32([[z, 0, W / 2 - z * cx * W + sx], [0, z, H / 2 - z * cy * H + sy]]); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
FOG = [cv2.resize(cv2.GaussianBlur((np.random.default_rng(s).random((60, 34)) * 255).astype(np.uint8), (0, 0), 3), (W * 2, H), interpolation=cv2.INTER_CUBIC) for s in (1, 2)]
EM = np.random.default_rng(5).random((70, 5))
def embers(t, k, amt):
    o = np.zeros((H, W, 3), np.uint8)
    for x, y, s, ph, sz in EM:
        yy = (y - t * (.04 + .06 * s)) % 1.; xx = (x + .02 * math.sin(t * 1.3 + ph * 6)) % 1.; a = int(255 * amt * (.4 + .6 * math.sin(t * 3 + ph * 9) ** 2))
        cv2.circle(o, (int(xx * W), int(yy * H)), int(2 + 3 * sz), (40, 120 + int(80 * s), 255), -1, cv2.LINE_AA) if a > 30 else None
    return cv2.GaussianBlur(o, (0, 0), 1.2)
def fog(t, amt):
    f = cv2.addWeighted(np.roll(FOG[0], int(t * 25), axis=1)[:, :W], .5, np.roll(FOG[1], int(t * 40), axis=1)[:, :W], .5, 0); f = cv2.convertScaleAbs(f, alpha=amt); return cv2.merge([f, f, f])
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
HIT = [(ST[2], 8), (ST[5], 10), (ST[6], 10), (ST[7], 10)]
def jitter(t, n): a = sum(v * math.exp(-(t - k) * 9) for k, v in HIT if k <= t < k + .6); r = np.random.default_rng(int(t * 30)); return a * r.normal(), a * r.normal()
def frame(i):
    if i / FPS >= ENDT: return np.zeros((H, W, 3), np.uint8)
    t = i / FPS; s_ = next(s for s in SH if s[1] - 1e-6 <= t < s[2] - 1e-6); n = s_[0]
    if n == "black": return np.zeros((H, W, 3), np.uint8)
    k = int(n[1:]); img, z0, z1, c0, c1, shake = SC_[k]; u = (t - s_[1]) / max(s_[2] - s_[1], .1); u = u * u * (3 - 2 * u) * .6 + u * .4
    if k == 0 and t < 1.1: z0, c0 = 2.4, (.53, .2); u = t / 1.1; z1, c1 = 1.0, (.5, .5)   # hook: start on the red eyes, then pull back
    sx = sy = 0.
    if shake: r = np.random.default_rng(i // 2); sx, sy = r.normal(0, 5), r.normal(0, 5)
    jx, jy = jitter(t, n); p0, p1, d0, d1, fx = MOV[k]
    im = live2d.live(img, IM(img), DP(img), t, lerp(z0, z1, u), lerp(c0[0], c1[0], u), lerp(c0[1], c1[1], u), sx + jx, sy + jy, (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u)), lerp(d0, d1, u), fx)
    fl = 1. + (.18 * (math.sin(t * 37) > .6) - .1 * (math.sin(t * 13.7 + k) > .8) if shake else .05 * math.sin(t * 9 + k))
    if k == 9 and s_[2] - t < .5: im = cv2.merge([np.roll(c, int(12 * (j - 1) * math.sin(t * 50)), axis=1) for j, c in enumerate(cv2.split(im))])   # glitch out of the mirror
    im = cv2.convertScaleAbs(im, alpha=fl * (1.35 if img == 4 else .92)); im = cv2.add(im, fog(t, .16 if k in (1, 3, 4, 8, 9) else .08))
    if k in (1, 3, 4, 7): im = cv2.add(im, embers(t, k, .9))
    if k == 10: g = .5 + .5 * math.sin(t * 4); im = cv2.convertScaleAbs(im, alpha=.55 + .35 * g)
    sm = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hi = cv2.subtract(sm, (170, 170, 170, 0)); im = cv2.add(im, cv2.resize(cv2.convertScaleAbs(cv2.GaussianBlur(hi, (0, 0), 14), alpha=.8), (W, H)))
    im = cv2.multiply(im, VIG, scale=1 / 255)
    if t < .1: im = cv2.convertScaleAbs(im, alpha=.5 + 5 * t)
    r = np.random.default_rng(i); ox, oy = r.integers(0, 64, 2); g = i % 2; im = cv2.subtract(cv2.add(im, GP[g][oy:oy + H, ox:ox + W]), GN[g][oy:oy + H, ox:ox + W]); return im
kit.frame = frame; kit.W, kit.H, kit.FPS = W, H, FPS
if __name__ == "__main__":
    a = sys.argv[2:]
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    Y, R_ = r"\c&H0030C8FF&", r"\c&H002828E6&"
    if a[0] == "--cover": kit.cover(a[1], 0.25, [("मरने के बाद", 210, 120, "&H00FFFFFF&"), ("क्या होता है?", 360, 120, "&H002828E6&")]); sys.exit()
    kit.PAUSES = {(CUE[i][0][0], round(CUE[i][0][1], 2)): list(G_[k]) for k, i in enumerate(IDS)}
    hook = [("मरने के बाद", 190), ("क्या होता है?", 330)]
    card = [("पार्ट 2 चाहिए?", "Hook", 330, .1, ""), ("तुम्हें किस नरक से डर लगता है?", "Card", 480, .4, R_), ("कमेंट करो", "Card", 620, .8, ""), ("फ़ॉलो करो", "Card", 1610, 1.1, Y)]
    kit.captions(hook, {"यमदूत", "यमराज", "चित्रगुप्त", "पाप", "झूठ", "धोखा", "तामिस्र", "रौरव", "कुंभीपाक", "नरक", "सज़ा", "जन्म", "गरुड़", "हिसाब", "खुलेगा"}, card, hook_end=2.6)
    ev = [(0., boom(1.8, 38), .7), (ST[1], boom(1.6, 40), .5), (ST[2], boom(2.6, 30), 1.0), (ST[3], sting(), .5), (ST[5], sting(), .9), (ST[5], boom(1.2, 46), .8), (ST[6], sting(), .9), (ST[6], boom(1.2, 46), .8),
          (ST[7], sting(), .9), (ST[7], boom(1.2, 46), .8), (ST[8], boom(2.2, 32), .9), (ST[9], breath(1.8), .5), (ST[10], boom(1.6, 36), .6)]
    ev = [(o, x, g) for o, x, g in ev if o < ENDT - .1] + [(ENDT - .05, boom(2.6, 30), 1.0)]
    kit.mix(ev, ENDT * .8, hushes=[ST[2] - .05, ST[8] - .05, ENDT - .05], seed=113); sys.exit(kit.render(a[0]))
