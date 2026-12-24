#!/usr/bin/env python3
"""Voice Note Part 2, 3D version: paints the phone screens into the Blender frames, smooths them to 30 fps, grades, adds subtitles and sound.
frames come from tools/b3d/render3d.py. usage: HS_SAVED=1 HS_SCORE_VOL=0 python3 tools/voicenote2_3d.py <framesdir> <out.mp4> | <framesdir> --stills out.jpg t ... | <framesdir> --cover out.jpg"""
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
DATA = json.load(open(os.path.join(kit.HERE, "series/voicenote3/episodes.json"), encoding="utf-8"))
IDS, START, CUE, END, TOTAL = kit.setup("voicenote3", DATA["hold"]); IDS, START, CUE, END, TOTAL = direct.apply(kit, DATA)
PH = [c for s_ in IDS for c in CUE[s_]]; PP = [c[1] for c in PH]; QQ = [c[2] for c in PH]
src_ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voicenote2_anim.py"), encoding="utf-8").read()
exec("def breath" + src_.split("def breath")[1].split('if __name__')[0])
FR = sys.argv[1]; W, H = 1080, 1920; FPS = 30
SH = [("photoM", 0., PP[1]), ("feet", PP[1], PP[2]), ("gap", PP[2], PP[4]), ("abhi", PP[4], PP[4] + 1.5), ("pov", PP[4] + 1.5, PP[8]), ("slide", PP[8], PP[9]), ("photoC", PP[9], PP[10]), ("abhi2", PP[10], PP[11]), ("pov2", PP[11], PP[12]), ("child", PP[12], QQ[12] + .35), ("black", QQ[12] + .35, 99.)]
POV = {"pov", "pov2"}
@functools.lru_cache(16)
def rd(n, i, m=""): return cv2.imread(f"{FR}/{n}/{m}{i:04d}.png")
@functools.lru_cache(4)
def cnt(n): return len([f for f in os.listdir(f"{FR}/{n}") if f[0].isdigit()])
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

# ------------------------------------------------------------------ phone screens (924 x 2000)
UW, UH = 924, 2000
def surf(): s = cairo.ImageSurface(cairo.FORMAT_RGB24, UW, UH); return s, cairo.Context(s)
def arr(s): return np.ndarray((UH, UW, 4), np.uint8, s.get_data())[..., :3].copy()
def latin(c, s, x, y, size, col, a=1., bold=False): c.select_font_face("Hind", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size); c.move_to(x, y); src(c, col, a); c.show_text(s)
def statusbar(c):
    latin(c, "2:13", 56, 74, 42, "#ffffff", 1, True); c.arc(UW / 2, 58, 17, 0, 6.3); fill(c, "#000000")
    for i in range(4): c.rectangle(UW - 236 + i * 14, 72 - 9 * (i + 1), 9, 9 * (i + 1)); fill(c, "#ffffff", 1 if i < 2 else .35)
    rr(c, UW - 148, 40, 64, 32, 8); stroke(c, "#ffffff", 3, .8); rr(c, UW - 142, 46, 14, 20, 4); fill(c, "#ff4d4d"); latin(c, "13", UW - 74, 72, 32, "#ffffff")
def bubble(c, s, y, k, size=62, hot=False, tm="2:13", out=False):
    if k <= .01: return
    from PIL import ImageFont
    w = ImageFont.truetype(kit.HERE + "/fonts/HindDeva-Bold.ttf", size, layout_engine=ImageFont.Layout.RAQM).getlength(s); bw = max(w + 74, 300); c.save(); c.translate(UW - 44 - bw if out else 44, y); c.scale(k, k)
    rr(c, 4, 6, bw, 158, 34); fill(c, "#000000", .35); poly(c, [(2, 0), (-22, 0), (14, 34)]); fill(c, "#005c4b" if out else "#3a1216" if hot else "#1f2c34"); rr(c, 0, 0, bw, 158, 34); fill(c, "#005c4b" if out else "#3a1216" if hot else "#1f2c34")
    deva(c, s, 34, 84, size, "#ff8d85" if hot else "#eef2f4"); latin(c, tm, bw - 92, 138, 30, "#8b9aa3"); c.restore()
def typing(c, y, t):
    rr(c, 44, y, 190, 104, 34); fill(c, "#1f2c34")
    for i in range(3): b = max(0, math.sin(t * 9 - i * .9)); c.arc(92 + i * 48, y + 54 - 12 * b, 13, 0, 6.3); fill(c, "#9fb0ba", .45 + .55 * b)
def voicebubble(c, y):
    rr(c, 44, y, 640, 150, 34); fill(c, "#1f2c34"); poly(c, [(84, y + 46), (84, y + 104), (130, y + 75)]); fill(c, "#aebac1")
    for i in range(38): h = 10 + 46 * abs(math.sin(i * 1.7) * math.sin(i * .6 + 1)); rr(c, 164 + i * 12, y + 75 - h / 2, 6, h, 3); fill(c, "#53bdeb")
    latin(c, "0:07", 164, y + 138, 28, "#8b9aa3"); latin(c, "2:13", 592, y + 138, 28, "#8b9aa3")
def chat(t, name, sub, items, typ=None, me=None):
    s, c = surf(); grad(c, 0, UH, [(0, "#0b141a"), (1, "#0a1115")], 0, UW)
    for j in range(60): x, y = (j * 211) % UW, 260 + (j * 367) % 1560; c.arc(x, y, 9 + j % 14, j, j + 4.2); stroke(c, "#16232b", 4)
    c.rectangle(0, 0, UW, 236); fill(c, "#1b272e"); statusbar(c); c.move_to(56, 168); c.line_to(34, 146); c.line_to(56, 124); c.set_line_cap(cairo.LINE_CAP_ROUND); stroke(c, "#e9edef", 6)
    c.arc(134, 158, 52, 0, 6.3); fill(c, "#6a7a83"); c.arc(134, 142, 20, 0, 6.3); fill(c, "#c5ced3"); c.save(); c.arc(134, 158, 52, 0, 6.3); c.clip(); ell(c, 134, 210, 40, 40); fill(c, "#c5ced3"); c.restore()
    deva(c, name, 212, 160, 56, "#ffffff"); deva(c, "टाइप कर रहा है" if typ and typ[0] < t < typ[1] else sub, 212, 212, 34, "#25d366" if typ and typ[0] < t < typ[1] else "#9fb0ba")
    y = 300
    for it in items:
        if it[0] == "voice": voicebubble(c, y); y += 186; continue
        s_, t0, hot = it[:3]; out = len(it) > 3; k = pop(t, t0, .22) if t0 > 0 else 1.
        if t >= t0: bubble(c, s_, y, k, 62, hot, "2:21" if t0 > 0 else "2:14", out); y += 196
    if typ and typ[0] < t < typ[1]: typing(c, y, t)
    rr(c, 30, UH - 150, UW - 190, 104, 52); fill(c, "#1f2c34"); deva(c, "मैसेज", 84, UH - 82, 42, "#7d8b94"); c.arc(UW - 90, UH - 98, 54, 0, 6.3); fill(c, "#1fa45a"); poly(c, [(UW - 110, UH - 122), (UW - 62, UH - 98), (UW - 110, UH - 74)]); fill(c, "#ffffff"); s.flush(); return arr(s)
M5, M7 = PP[5] - .05, PP[7] - .05; M7b = PP[7] + .45 * (QQ[7] - PP[7]); V12 = PP[11] + .5
OLD = [("जो तुम्हारे पीछे है", -1, False), ("माँ को अंदर मत आने देना", -1, True)]
def screen(n, t):
    if n == "pov": return chat(t, "अनजान नंबर", "ऑनलाइन", OLD + [("कौन है तू", M5, False, True), ("तेरी माँ नहीं", M7, False), ("तेरी माँ की आवाज़ में कुछ और है", M7b, True)], (M5 + .5, M7) if t < M7 else None)
    return chat(t, "अनजान नंबर", "ऑनलाइन", OLD[1:] + [("कौन है तू", -1, False, True), ("तेरी माँ की आवाज़ में कुछ और है", -1, True), ("voice",)] if t > V12 else OLD[1:] + [("कौन है तू", -1, False, True), ("तेरी माँ की आवाज़ में कुछ और है", -1, True)], (PP[11], V12) if t < V12 else None)
@functools.lru_cache(8)
def cor(n): return {int(k): np.array(v, np.float32) for k, v in json.load(open(f"{FR}/{n}/corners.json")).items()}
def ease(a, b, t): k = min(max((t - a) / (b - a), 0), 1); return k * k * (3 - 2 * k)
def zoom(n, t):
    if n == "pov": k = ease(PP[4] + 1.5, QQ[7], t); return 1.12 + .24 * k, 560, 880 + 100 * k
    k = ease(PP[11], PP[12], t); return 1.15 + .2 * k, 540, 860 + 40 * k
def pov(n, t, a):
    x = (t - a) * 7.5; N = cnt(n); x = min(max(x, 0), N - 1); i = int(x); k = x - i; C = cor(n); q = C[i] * (1 - k) + C[min(i + 1, N - 1)] * k; q = q[[3, 2, 1, 0]] * (W, H)     # tl tr br bl
    z, cx, cy = zoom(n, t); Z = np.float32([[z, 0, W * .5 - z * cx], [0, z, H * .42 - z * cy]]); Z[0, 2] = min(0, max(Z[0, 2], W - z * W)); Z[1, 2] = min(0, max(Z[1, 2], H - z * H)); q = q * z + Z[:, 2]; b0 = at(n, x); f = W / b0.shape[1]; Zb = Z.copy(); Zb[:, :2] *= f
    im = cv2.warpAffine(b0, Zb, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); m = cv2.warpAffine(at(n, x, "m")[..., 1], Zb, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    M = cv2.getPerspectiveTransform(np.array([[0, 0], [UW, 0], [UW, UH], [0, UH]], np.float32), q.astype(np.float32)); ui = cv2.warpPerspective(screen(n, t), M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); ui = cv2.max(ui, 6); a3 = cv2.merge([m] * 3)
    im = cv2.addWeighted(im, .92, im, 0, 0)
    return cv2.add(cv2.multiply(im, 255 - a3, scale=1 / 255), cv2.multiply(ui, a3, scale=1 / 255))

# ------------------------------------------------------------------ finishing
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = cv2.merge([np.clip((1.06 - .62 * (((xx / W - .5) * 1.15) ** 2 + ((yy / H - .47) * .95) ** 2) ** .9 * 1.9) * 255, 60, 255).astype(np.uint8)] * 3)
rg = np.random.default_rng(1); GR = [cv2.merge([cv2.GaussianBlur(rg.normal(0, 1, (H + 64, W + 64)).astype(np.float32), (0, 0), .8)] * 3) for _ in range(2)]; GP = [np.clip(g * 7, 0, 60).astype(np.uint8) for g in GR]; GN = [np.clip(-g * 7, 0, 60).astype(np.uint8) for g in GR]
x_ = np.arange(256) / 255.; LUT = np.stack([np.clip(255 * (x_ ** e * g + o), 0, 255) for e, g, o in ((.94, .97, .016), (.97, .99, .006), (.96, 1.05, .002))], -1).astype(np.uint8)[:, None, :]   # cool shadows, warm lights
DU = rg.random((46, 6))
def dust(t, amt):
    q = np.zeros((H // 4, W // 4, 3), np.uint8)
    for a, b, c, d, e, f in DU:
        x = (a + .018 * t * (c - .5) + .012 * math.sin(t * .7 + d * 6)) % 1; y = (b - .012 * t * (.4 + d) + .01 * math.sin(t * .9 + e * 6)) % 1; v = int(150 * amt * (.3 + .7 * e) * (.6 + .4 * math.sin(t * 2 + f * 6))); cv2.circle(q, (int(x * W * 4), int(y * H * 4)), int((1.0 + 2.6 * f * f) * 16), (v, int(v * .95), int(v * .85)), -1, cv2.LINE_AA, 4)
    return cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.0), (W, H))
BUZZ = [(M5, .4), (M7, .5), (M7b, .4), (V12, .6)]
def jitter(t, n):
    a = sum(6 * math.exp(-((t - b) / d) * 3) for b, d in BUZZ if b <= t < b + d) if n in POV else 0
    a += {"pov": 1.2, "pov2": 1.6}.get(n, 0); a += 7 * math.exp(-(t - PP[12] - .15) * 5) if n == "child" and t > PP[12] + .15 else 0; r = np.random.default_rng(int(t * 30)); return a * r.normal(), a * r.normal()
def frame(i):
    t = i / FPS; n, a, b = next(s for s in SH if s[1] - 1e-6 <= t < s[2] - 1e-6)
    if n == "black": return np.zeros((H, W, 3), np.uint8)
    if n in POV: im = pov(n, t, a)
    else: im = cv2.resize(at(n, (t - a) * 15), (W, H), interpolation=cv2.INTER_CUBIC)
    if n not in POV: im = cv2.addWeighted(im, 1.45, cv2.GaussianBlur(im, (0, 0), 1.6), -.45, 0)
    jx, jy = jitter(t, n)
    if jx or jy: im = cv2.warpAffine(im, np.float32([[1.012, 0, jx - 6], [0, 1.012, jy - 11]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    sm = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hi = cv2.subtract(sm, (165, 165, 165, 0)); im = cv2.add(im, cv2.resize(cv2.convertScaleAbs(cv2.GaussianBlur(hi, (0, 0), 14), alpha=.9), (W, H)))   # bloom
    im = cv2.add(im, dust(t, .25 if n in POV else .6 if n in ("feet", "gap", "photoM", "slide") else .45)); im = cv2.LUT(im, LUT); im = cv2.multiply(im, VIG, scale=1 / 255)
    if t < .1: im = cv2.convertScaleAbs(im, alpha=.5 + 5 * t)
    r = np.random.default_rng(i); ox, oy = r.integers(0, 64, 2); g = i % 2; im = cv2.subtract(cv2.add(im, GP[g][oy:oy + H, ox:ox + W]), GN[g][oy:oy + H, ox:ox + W]); return im
kit.frame = frame; kit.W, kit.H, kit.FPS = W, H, FPS
def creak(): x = T(.9); f = 190 + 120 * x + 30 * np.sin(2 * np.pi * 7 * x); return band(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.5 + .5 * np.sin(2 * np.pi * 23 * x)), 250, 2600) * np.sin(np.pi * np.clip(x / .9, 0, 1)) ** .6 * .55
def step(): x = T(.35); return (np.sin(2 * np.pi * 62 * x) * np.exp(-x / .07) + band(noise(x), 200, 1400) * np.exp(-x / .03) * .4) * .9
def tick(): x = T(.12); return np.sin(2 * np.pi * 1150 * x) * np.exp(-x / .025) * .35 + np.sin(2 * np.pi * 1720 * x) * np.exp(-x / .02) * .2
def puff(): x = T(.5); return band(noise(x), 150, 1800) * np.exp(-((x - .12) / .09) ** 2) * .8
if __name__ == "__main__":
    a = sys.argv[2:]
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], PP[12] + 2.2, [("तस्वीर में पीछे", 250, 112, "&H00FFFFFF&"), ("कौन है?", 420, 175, "&H002828E6&")]); sys.exit()
    kit.captions([("पार्ट 3", 190), ("माँ बाहर खड़ी है", 340)], {"माँ", "तीन", "ठंड", "कौन", "पुरानी", "फ़ोटो", "छोटा", "बच्चा", "चेहरा", "अभिषेक", "बारी"},
        [("पार्ट 4 चाहिए?", "Hook", 330, .1, ""), ("कमेंट करो", "Card", 480, .3, ""), ("भैया", "Card", 600, .3, r"\c&H002828E6&"), ("फ़ॉलो करो", "Card", 1610, .7, r"\c&H0030C8FF&")], hook_end=2.2)
    E12 = QQ[12] + .35
    ev = [(0, boom(1.6, 40), .6), (PP[1], sting(), .4), (PP[2], step(), .9), (PP[3] - .4, bangles(), 1.), (PP[3] + .3, breath(2.4), .8), (PP[4], boom(1.4, 42), .5), (M5, tick(), 1.), (M7, buzz(), .8), (M7, tick(), 1.), (M7b, tick(), 1.), (PP[8] + .9, puff(), 1.1), (PP[8] + .9, step(), .5),
          (PP[9] + .55 * (QQ[9] - PP[9]), boom(2., 34), .8), (PP[10], sting(), .6), (V12, buzz(), .9), (PP[12] + .15, sting(), .9), (E12, boom(2.6, 30), 1.1)]
    kit.mix(ev, PP[8], hushes=(PP[3], PP[12], E12 - .05), seed=93); sys.exit(kit.render(a[0]))
