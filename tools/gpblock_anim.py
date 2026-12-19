#!/usr/bin/env python3
"""Real-place reel "जीपी ब्लॉक, मेरठ" (the locked house: four men by candlelight in the upstairs window, a girl in red at the door).
Pictures from Figma (series/gpblock/img), moved and relit with the flat kit; narration = Manan (tools/voice_only.py gpblock).
usage: HS_SAVED=1 python3 tools/gpblock_anim.py <out.mp4> | --times | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import dark
IDS, START, CUE, END, TOTAL = kit.setup("gpblock", json.load(open(os.path.join(kit.HERE, "series/gpblock/episodes.json"), encoding="utf-8"))["hold"])
P = lambda s, i: CUE[s][i][1]
Q = kit.q
def E(s, i): return CUE[s][i][2]
IMGDIR = os.path.join(kit.HERE, "series/gpblock/img")
B1, B2 = 1.4, 2.8  # hook beats
LIGHT = Q("light", 0, .55); LAUGH = P("four", 1) - .05 if len(CUE["four"]) > 1 else Q("four", 0, .6)
FACE = P("girl", 1) - .05 if len(CUE["girl"]) > 1 else Q("girl", 0, .6)
GONE = Q("gone", 0, .45); LOCK = P("gone", 2) - .05 if len(CUE["gone"]) > 2 else Q("gone", 0, .85)
BACK = E("end", 0) + .2 if len(CUE["end"]) > 1 else END - 3  # the window lights up again
GLASS = (380, 383, 97, 147)  # upstairs window glass in house.png (image pixels)
CANDLE = (427, 503)  # candle in house.png
CANDLE4 = (386, 790)  # candle in four.png

_IMG = {}
def img(name):
    if name not in _IMG:
        p = os.path.join(IMGDIR, name)
        if not os.path.exists(p):  # girl.png still in Figma: a stand-in (blurry preview or plain), only for checking stills, never for a render
            if len(sys.argv) > 1 and not sys.argv[1].startswith("--"): sys.exit(f"missing {p}: fetch it from Figma first (episodes.json images_pending_figma)")
            p = os.path.join(kit.CACHE, "standin_" + name)
            if not os.path.exists(p):
                im = np.zeros((1376, 768, 3), np.uint8); im[:] = (60, 30, 30); cv2.imwrite(p, im)
        _IMG[name] = cairo.ImageSurface.create_from_png(p)
    return _IMG[name]
def flick(t, s=0): return .8 + .12 * math.sin(t * 23 + s) + .08 * math.sin(t * 41 + 2 * s)
def shot(c, name, z, fx, fy, over=None, dx=0, dy=0):
    """Paint picture `name` filling the frame, zoom z, the image point (fx, fy) (fractions) near the upper middle; over(c) draws in image pixels."""
    s = img(name); iw, ih = s.get_width(), s.get_height(); k = max(W / iw, H / ih) * z
    ox = min(0, max(W - iw * k, 540 - fx * iw * k + dx)); oy = min(0, max(H - ih * k, 820 - fy * ih * k + dy))
    c.save(); c.translate(ox, oy); c.scale(k, k); c.set_source_surface(s, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint()
    if over: over(c)
    c.restore()
def window(lit, t):
    def f(c):
        x, y, w, h = GLASS
        if lit < 1: c.rectangle(x, y, w, h); fill(c, "#0d1218", .93 * (1 - lit))
        if lit > 0: glow(c, *CANDLE, 120, "#ffb060", .35 * lit * flick(t)); glow(c, x + w / 2, y + h / 2, 150, "#ff9a40", .18 * lit * flick(t, 1), 1., 1.3)
    return f
def candle4(t, a=1.):
    return lambda c: glow(c, *CANDLE4, 260, "#ffb060", .4 * a * flick(t))
def flash(c, t, at, d=.18):
    if at <= t < at + d: dark(c, .8 * (1 - (t - at) / d), "#ffffff")


def s_hook(c, t):
    fx, fy = (GLASS[0] + GLASS[2] / 2) / 768, (GLASS[1] + GLASS[3] / 2) / 1376
    if t < B1: shot(c, "house.png", lerp(1.3, 1.45, t / B1), .52, .36, window(1, t))
    elif t < B2: shot(c, "house.png", lerp(2.6, 2.75, (t - B1) / (B2 - B1)), fx, fy, window(1, t))
    else: shot(c, "house.png", lerp(4.0, 4.4, prog(t, B2, 3)), CANDLE[0] / 768, CANDLE[1] / 1376 - .02, window(1, t))
    flash(c, t, B1); flash(c, t, B2)
def s_place(c, t):
    a = START["place"]; shot(c, "house.png", lerp(1.0, 1.06, prog(t, a, 4)), .5, .45, window(0, t)); dark(c, .12, "#06101c")
def s_light(c, t):
    a = START["light"]; lit = clamp((t - LIGHT) / .12) * (1 if t > LIGHT + .35 or t < LIGHT + .1 else .3)
    shot(c, "house.png", lerp(1.0, 1.9, prog(t, a, LIGHT - a + 1.2)), .55, .34, window(lit, t))
    if t < LIGHT: dark(c, .15, "#06101c")
def s_four(c, t):
    a = START["four"]
    if t < LAUGH: shot(c, "four.png", lerp(1.0, 1.15, prog(t, a, LAUGH - a)), .5, .52, candle4(t))
    else: shot(c, "four.png", lerp(1.6, 1.75, prog(t, LAUGH, 3)), .5, .5, candle4(t), dx=4 * math.sin(t * 31) * (t < LAUGH + .5)); flash(c, t, LAUGH)
def s_girl(c, t):
    a = START["girl"]
    if t < FACE: shot(c, "girl.png", lerp(1.0, 1.12, prog(t, a, FACE - a)), .5, .45)
    else: shot(c, "girl.png", lerp(2.0, 2.25, prog(t, FACE, 3)), .5, .33); flash(c, t, FACE)
    dark(c, .08 + .05 * math.sin(t * 5), "#200000")
def s_gone(c, t):
    a = START["gone"]
    if t < GONE: shot(c, "four.png", lerp(1.6, 1.8, prog(t, a, GONE - a)), .5, .52, candle4(t)); return
    if t < LOCK: shot(c, "house.png", lerp(1.15, 1.05, prog(t, GONE, LOCK - GONE)), .5, .4, window(0, t)); dark(c, .15, "#06101c"); flash(c, t, GONE, .3); return
    shot(c, "house.png", lerp(2.3, 2.5, prog(t, LOCK, 3)), .437, .64, window(0, t)); dark(c, .1, "#06101c"); flash(c, t, LOCK)
def s_end(c, t):
    a = START["end"]; lit = 0. if t < BACK else clamp((t - BACK) / .1) * (.5 + .5 * (math.sin((t - BACK) * 17) > -.3))
    shot(c, "house.png", lerp(1.0, 1.7, prog(t, a, END - a)), .55, .34, window(lit, t)); dark(c, .18 * (1 - lit), "#06101c")
def s_card(c, t): shot(c, "house.png", 1.7, .55, .34, window(1, t)); dark(c, .5)


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def crackle(d): x = T(d); r = np.random.default_rng(9); out = np.zeros(len(x)); idx = r.integers(0, len(x) - 400, int(d * 14)); [out.__setitem__(slice(i, i + 300), out[i:i + 300] + r.standard_normal(300) * np.exp(-np.arange(300) / 40) * r.random()) for i in idx]; return band(out, 900, 7000) * .5
def wind(d): x = T(d); return band(noise(x), 150, 900) * (.6 + .4 * np.sin(2 * np.pi * .13 * x)) * .5
def laugh():  # distant, wordless murmur of men in another room
    x = T(1.8); f = 140 + 30 * np.sin(2 * np.pi * 3.1 * x); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(2 * np.pi * 4.3 * x) > .2)
    return audio_fx.reverb(band(s + .3 * noise(x), 200, 1400) * np.sin(np.pi * x / 1.8), 1.2, .5, .25, seed=3) * .5
if __name__ == "__main__":
    import audio_fx
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, END, TOTAL, {"LIGHT": round(LIGHT, 1), "GONE": round(GONE, 1), "BACK": round(BACK, 1)}); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], 2.0, [("बंद मकान में", 1420, 190, "&H00FFFFFF&"), ("4 आदमी?", 1620, 230, "&H002828E6&")]); sys.exit()
    kit.captions([("बंद मकान में", 190), ("4 आदमी?", 340)], {"चार", "मोमबत्ती…", "बंद", "जीपी", "रात", "खिड़की", "मोमबत्ती,", "लाल", "ग़ायब।", "ताला।", "टैग"},
        [("जीपी ब्लॉक, मेरठ", "Hook", 330, .15, r"\fs120"), ("आप रात को उस", "Card", 480, .35, ""), ("गली से गुज़रते?", "Card", 580, .35, ""), ("हाँ या ना • कमेंट करो", "Card", 1510, .9, r"\c&H0030C8FF&"), ("मेरठ वाले दोस्त को टैग करो", "Card", 1620, 1.1, r"\fs60")], hook_end=2.4)
    ev = [(0, boom(1.6, 42), .5), (0, wind(TOTAL), .3), (B1, tick(), .5), (B2, tick(), .5), (0, crackle(START["place"]), .4), (LIGHT, boom(2., 40), .8), (LIGHT, crackle(6), .4),
          (Q("four", 0, .3), laugh(), .5), (LAUGH, laugh(), .7), (LAUGH, tick(), .4), (FACE, sting(), .7), (GONE, boom(2.4, 34), 1.), (LOCK, tick(380), .6), (BACK, sting(), .6), (BACK, boom(2., 38), .8)]
    kit.mix(ev, START["gone"], hushes=(GONE, BACK), seed=73); sys.exit(kit.render(a[0]))
