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
src_ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voicenote2_anim.py"), encoding="utf-8").read()
exec(src_.split("# ------------------------------------------------------------------ props")[0].replace("from cast import *", "").replace("__file__", repr(os.path.abspath(__file__))))   # voice, timing, WT()
exec("def breath" + src_.split("def breath")[1].split('if __name__')[0])                       # breath, buzz, bangles, click
FR = sys.argv[1]; W, H = 1080, 1920; FPS = 30
SH = [("hook1", 0., 2.62), ("hook2", 2.62, 4.75), ("hook3", 4.75, 7.62), ("hook4", 7.62, 10.1), ("selfie1", 10.1, 12.45), ("selfie2", 12.45, 16.3), ("turn", 16.3, 17.45), ("nobody", 17.45, 20.2), ("msg1", 20.2, 22.85), ("msg2", 22.85, 27.1), ("msg3", 27.1, 29.25),
      ("maa1", 29.25, 33.2), ("maa2", 33.2, 36.), ("twist1", 36., 38.), ("photo", 38., 41.7), ("twist2", 41.7, 46.7), ("crack", 46.7, 47.95), ("black", 47.95, 48.6), ("cta", 48.6, 99.)]
POV = {"hook2", "selfie2", "msg2", "twist2"}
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
def bubble(c, s, y, k, size=62, hot=False, tm="2:13"):
    if k <= .01: return
    from PIL import ImageFont
    w = ImageFont.truetype(kit.HERE + "/fonts/HindDeva-Bold.ttf", size, layout_engine=ImageFont.Layout.RAQM).getlength(s); bw = max(w + 74, 300); c.save(); c.translate(44, y); c.scale(k, k)
    rr(c, 4, 6, bw, 158, 34); fill(c, "#000000", .35); poly(c, [(2, 0), (-22, 0), (14, 34)]); fill(c, "#3a1216" if hot else "#1f2c34"); rr(c, 0, 0, bw, 158, 34); fill(c, "#3a1216" if hot else "#1f2c34")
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
        s_, t0, hot = it; k = pop(t, t0, .22) if t0 > 0 else 1.
        if t >= t0: bubble(c, s_, y, k, 62, hot, "2:14" if t0 > 41 else "2:13"); y += 196
    if typ and typ[0] < t < typ[1]: typing(c, y, t)
    rr(c, 30, UH - 150, UW - 190, 104, 52); fill(c, "#1f2c34"); deva(c, "मैसेज", 84, UH - 82, 42, "#7d8b94"); c.arc(UW - 90, UH - 98, 54, 0, 6.3); fill(c, "#1fa45a"); poly(c, [(UW - 110, UH - 122), (UW - 62, UH - 98), (UW - 110, UH - 74)]); fill(c, "#ffffff"); s.flush(); return arr(s)
def corners(c, x, y, w, h, col, a, L=54):
    for sx, sy, px, py in ((1, 1, x, y), (-1, 1, x + w, y), (1, -1, x, y + h), (-1, -1, x + w, y + h)): c.move_to(px + sx * L, py); c.line_to(px, py); c.line_to(px, py + sy * L); stroke(c, col, 7, a)
def selfie(t):
    im = cv2.resize(at("selfieC", (t - 12.45) * 15), (UW, UH), interpolation=cv2.INTER_CUBIC); im = cv2.convertScaleAbs(im, alpha=1.0 - .14 * ease(14.1, 14.8, t), beta=2); s = cairo.ImageSurface(cairo.FORMAT_RGB24, UW, UH); b = np.ndarray((UH, UW, 4), np.uint8, s.get_data()); b[..., :3] = im; b[..., 3] = 255; s.mark_dirty(); c = cairo.Context(s)
    c.rectangle(0, 0, UW, 130); fill(c, "#000000", .55); statusbar(c); c.rectangle(0, UH - 330, UW, 330); fill(c, "#000000", .55); c.arc(UW / 2, UH - 150, 78, 0, 6.3); stroke(c, "#ffffff", 9); c.arc(UW / 2, UH - 150, 62, 0, 6.3); fill(c, "#ffffff", .92)
    deva(c, "फ़ोटो", UW / 2 - 52, UH - 258, 42, "#ffd24d"); deva(c, "वीडियो", UW / 2 - 270, UH - 258, 40, "#c8ccd0"); deva(c, "पोर्ट्रेट", UW / 2 + 160, UH - 258, 40, "#c8ccd0"); c.arc(150, UH - 150, 50, 0, 6.3); fill(c, "#3a4048"); c.arc(UW - 150, UH - 150, 50, 0, 6.3); fill(c, "#3a4048"); c.arc(UW - 150, UH - 150, 22, .6, 5.6); stroke(c, "#ffffff", 6)
    j = 4 * math.sin(t * 7); corners(c, 40 + j, 620 - j, 500, 640, "#ffd24d", .95)       # the camera finds a face... then a second one
    t2 = WT("selfie", 0, "और") + .55
    if t > t2: k = pop(t, t2, .25); on = 1 if t > t2 + .5 or math.sin(t * 40) > 0 else .3; corners(c, 700 - 175 * k, 760 - 215 * k, 350 * k, 430 * k, "#ff3b30", on, 44 * k + 1); deva(c, "दो चेहरे मिले", 520, 505, 54, "#ff6b60") if t > t2 + .15 else None
    s.flush(); return arr(s)
M1, M2, M3 = P("msg", 1) - .08, P("msg", 2) - .08, P("twist", 2) - .10; H1 = P("hook", 1) - .06
def screen(n, t):
    if n == "hook2": return chat(t, "अभिषेक", "आप", [("voice",), ("पीछे मुड़कर मत देखना", H1, True)])
    if n == "selfie2": return selfie(t)
    if n == "msg2": return chat(t, "अनजान नंबर", "ऑनलाइन", [("मैं असली अभिषेक हूँ", M1, False), ("जो तुम्हारे पीछे है", M2, False)], (20., M1) if t < M1 else (M1 + .5, M2) if t < M2 else (M2 + .8, 99))
    return chat(t, "अनजान नंबर", "ऑनलाइन", [("मैं असली अभिषेक हूँ", -1, False), ("जो तुम्हारे पीछे है", -1, False), ("वो मैं नहीं हूँ", -1, False), ("माँ को अंदर मत आने देना", M3, True)], (42.1, M3))
@functools.lru_cache(8)
def cor(n): return {int(k): np.array(v, np.float32) for k, v in json.load(open(f"{FR}/{n}/corners.json")).items()}
def ease(a, b, t): k = min(max((t - a) / (b - a), 0), 1); return k * k * (3 - 2 * k)
def zoom(n, t):
    """Push in on what matters on the screen: (scale, centre x, centre y)."""
    if n == "hook2": k = ease(H1 - .1, 4.5, t); return 1.12 + .48 * k, 540 + 0 * k, 860 - 170 * k
    if n == "msg2": k = ease(22.85, 26.9, t); return 1.18 + .42 * k, 540, 800 - 120 * k
    if n == "twist2": k, j = ease(41.7, 43.9, t), ease(M3 - .02, M3 + .28, t); return 1.12 + .18 * k + .42 * j + .10 * ease(M3, 46.7, t), 540, 830 - 40 * k + 100 * j
    k = ease(14.4, 16.2, t); return 1.10 + .32 * k, 540 + 60 * k, 900 - 60 * k
def pov(n, t, a):
    x = (t - a) * 7.5; N = cnt(n); x = min(max(x, 0), N - 1); i = int(x); k = x - i; C = cor(n); q = C[i] * (1 - k) + C[min(i + 1, N - 1)] * k; q = q[[3, 2, 1, 0]] * (W, H)     # tl tr br bl
    z, cx, cy = zoom(n, t); Z = np.float32([[z, 0, W * .5 - z * cx], [0, z, H * .42 - z * cy]]); Z[0, 2] = min(0, max(Z[0, 2], W - z * W)); Z[1, 2] = min(0, max(Z[1, 2], H - z * H)); q = q * z + Z[:, 2]; b0 = at(n, x); f = W / b0.shape[1]; Zb = Z.copy(); Zb[:, :2] *= f
    im = cv2.warpAffine(b0, Zb, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); m = cv2.warpAffine(at(n, x, "m")[..., 1], Zb, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    M = cv2.getPerspectiveTransform(np.array([[0, 0], [UW, 0], [UW, UH], [0, UH]], np.float32), q.astype(np.float32)); ui = cv2.warpPerspective(screen(n, t), M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); ui = cv2.max(ui, 6); a3 = cv2.merge([m] * 3)
    if n != "selfie2": im = cv2.addWeighted(im, .92, im, 0, 0)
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
BUZZ = [(.15, .5), (H1, .45), (20.45, .75), (M1, .4), (M2, .4), (M3, .7)]
def jitter(t, n):
    a = sum(6 * math.exp(-((t - b) / d) * 3) for b, d in BUZZ if b <= t < b + d) if n in POV else 0
    a += {"twist2": 1.6, "msg2": 1.0, "selfie2": .8}.get(n, 0); a += 9 * math.exp(-(t - 47.2) * 6) if n == "crack" and t > 47.2 else 0; r = np.random.default_rng(int(t * 30)); return a * r.normal(), a * r.normal()
def frame(i):
    t = i / FPS; n, a, b = next(s for s in SH if s[1] - 1e-6 <= t < s[2] - 1e-6)
    if n == "black": return np.zeros((H, W, 3), np.uint8)
    if n == "cta": x = (t - a) * 15; p = x % 58; im = at("cta", p if p <= 29 else 58 - p); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    elif n in POV: im = pov(n, t, a)
    else: im = cv2.resize(at(n, (t - a) * 15), (W, H), interpolation=cv2.INTER_CUBIC)
    if n not in POV: im = cv2.addWeighted(im, 1.45, cv2.GaussianBlur(im, (0, 0), 1.6), -.45, 0)
    jx, jy = jitter(t, n)
    if jx or jy: im = cv2.warpAffine(im, np.float32([[1.012, 0, jx - 6], [0, 1.012, jy - 11]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    sm = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hi = cv2.subtract(sm, (165, 165, 165, 0)); im = cv2.add(im, cv2.resize(cv2.convertScaleAbs(cv2.GaussianBlur(hi, (0, 0), 14), alpha=.9), (W, H)))   # bloom
    im = cv2.add(im, dust(t, .25 if n in POV else .6 if n in ("maa1", "maa2", "photo", "cta", "crack") else .45)); im = cv2.LUT(im, LUT); im = cv2.multiply(im, VIG, scale=1 / 255)
    if n == "cta": im = cv2.convertScaleAbs(im, alpha=.62 * min(1, (t - a) / .5))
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
    if a[0] == "--cover": kit.cover(a[1], 9.2, [("ये मेरे पीछे", 250, 118, "&H00FFFFFF&"), ("कौन है?", 420, 175, "&H002828E6&")]); sys.exit()
    kit.captions([("पार्ट 2", 190), ("पीछे मत देखना", 340)], {"पीछे", "कान", "एक", "और", "कोई", "नहीं", "असली", "माँ", "मरे", "तीन", "अंदर", "सेल्फ़ी"},
        [("पार्ट 3 चाहिए?", "Hook", 330, .15, ""), ("कमेंट करो", "Card", 480, .35, ""), ("माँ", "Card", 600, .35, r"\c&H002828E6&"), ("फ़ॉलो करो", "Card", 1610, .9, r"\c&H0030C8FF&")], hook_end=2.4)
    ev = [(0, boom(1.6, 42), .6), (.12, buzz(), .8), (H1, tick(), 1.), (H1, sting(), .55), (5.6, boom(1.6, 40), .5), (P("hook", 3) - .5, breath(1.6), 1.2), (P("hook", 3), boom(1.8, 38), .9), (WT("selfie", 0, "और"), sting(), .8), (WT("selfie", 0, "और") + .55, tick(), .9),
          (16.5, puff(), .9), (WT("selfie", 1, "कोई"), boom(1.6, 44), .7), (20.45, buzz(), .9), (M1, tick(), 1.), (M2, tick(), 1.), (27.3, boom(1.8, 40), .7), (28.3, sting(), .5), (S("maa"), boom(1.6, 40), .5), (30.88, step(), 1.1), (31.2, step(), 1.2), (P("maa", 1) - .5, bangles(), 1.),
          (34.4, step(), .8), (36.05, breath(1.6), .9), (39.18, puff(), 1.), (WT("twist", 0, "मरे"), boom(2., 34), .8), (40.55, sting(), .8), (M3, tick(), 1.1), (M3, sting(), .5), (46.74, click(), 1.3), (46.96, creak(), 1.0), (47.2, bangles(), 1.2), (47.24, boom(1.2, 36), 1.), (47.95, boom(2.6, 30), 1.1), (END, boom(2., 38), .6)]
    kit.mix(ev, S("twist"), hushes=(P("hook", 3), WT("selfie", 1, "लेकिन"), P("maa", 1), 47.9), seed=91); sys.exit(kit.render(a[0]))
