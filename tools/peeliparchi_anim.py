#!/usr/bin/env python3
"""Animated flat-drawn reel "पीली पर्ची" (retelling of the 2015 'post-it notes' internet post; carbon monoxide).
usage: HS_SAVED=1 python3 tools/peeliparchi_anim.py <out.mp4> | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import *
IDS, START, CUE, END, TOTAL = kit.setup("peeliparchi", json.load(open(os.path.join(kit.HERE, "series/peeliparchi/episodes.json"), encoding="utf-8"))["hold"])
P = lambda s, i: CUE[s][i][1]
Q = kit.q
YEL = "#ffd83a"
REC = Q("cam", 1, .55); ERASE = Q("gone", 1, .35); BUB = P("post", 1) + .3; PPM = P("gas", 1); TRUTH = Q("truth", 0, .50); OPENW = Q("end", 1, .72)
def note(c, x, y, k, lines, rot=0., a=1., size=58, curl=0.):
    if k < .02: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); poly(c, [(-150, -134), (158, -134), (166, 172), (-142, 160)]); fill(c, "#000000", .28 * a); poly(c, [(-156, -150), (156, -150), (156, 104 - curl), (108, 152), (-156, 152)]); fill(c, YEL, a); poly(c, [(156, 104 - curl), (108, 152), (112, 104 - curl)]); fill(c, "#d1a514", a); c.rectangle(-156, -150, 312, 34); fill(c, "#f0bf1f", a)
    for i, s in enumerate(lines): deva(c, s, 0, -34 + i * (size * 1.12) + (0 if len(lines) > 2 else 24), size, "#2b2413", "center")
    c.restore()
def wall(c, floor=1300, warm=1.): room(c, floor, "#171c22", "#2d353c", "#20272d", dado="#1a2026", boards="#33261d", trim="#0e1215"); glow(c, 800, 520, 760, "#ffcf85", .20 * warm)
def lamp(c, t, x=860, y=430, on=1.):
    c.rectangle(x - 5, -300, 10, y + 240); fill(c, "#0d1013"); c.move_to(x - 40, y - 60); c.line_to(x + 40, y - 60); c.line_to(x + 110, y + 40); c.line_to(x - 110, y + 40); c.close_path(); fill(c, "#b5482a"); ell(c, x, y + 46, 40, 16); fill(c, "#ffe9b5", on); glow(c, x, y + 90, 520, "#ffd48a", .5 * on)
def table(c, y=1250): c.rectangle(-300, y, 1800, 46); fill(c, "#6b4425"); c.rectangle(-300, y + 46, 1800, 900); fill(c, "#2b1a10"); c.rectangle(-300, y, 1800, 8); fill(c, "#a06c3d")
def door(c, x=240, y=200, w=600, h=1110): c.rectangle(x - 34, y - 34, w + 68, h + 34); fill(c, "#20150e"); c.rectangle(x, y, w, h); fill(c, "#5a3a22"); [(rr(c, x + 60 + i * 260, y + 70 + j * 520, 220, 440, 10), stroke(c, "#37210f", 9)) for i in (0, 1) for j in (0, 1)]; ell(c, x + w - 46, y + 580, 22, 22); fill(c, "#d9b04a")
def haze(c, t, a):  # the gas: you can't see it, we can
    for i in range(9): glow(c, (i * 211 + t * 36) % 1700 - 300, 420 + 150 * (i % 6) + 30 * math.sin(t * .8 + i), 560, "#a9b65a", .17 * a, 1, .42)
def screen(c, x, y, w, h, on=1.):
    rr(c, x - 24, y - 24, w + 48, h + 48, 26); fill(c, "#0b0d10"); rr(c, x, y, w, h, 12); fill(c, "#e9edf0" if on else "#0f1418"); poly(c, [(x - 60, y + h + 24), (x + w + 60, y + h + 24), (x + w + 130, y + h + 90), (x - 130, y + h + 90)]); fill(c, "#23282e"); glow(c, x + w / 2, y + h / 2, w, "#bfe0f2", .30 * on)
def camera(c, x, y, k, t, rec):
    c.save(); c.translate(x, y); c.scale(k, k); rr(c, -70, 50, 140, 34, 14); fill(c, "#14181c"); rr(c, -16, 10, 32, 60, 8); fill(c, "#14181c"); ell(c, 0, -30, 78, 78); fill(c, "#e7eaec"); ell(c, 0, -30, 52, 52); fill(c, "#14181c"); ell(c, 0, -30, 26, 26); fill(c, "#2c4a66"); ell(c, -9, -40, 8, 8); fill(c, "#ffffff", .8)
    if rec and int(t * 2.4) % 2 == 0: ell(c, 46, -86, 10, 10); fill(c, "#ff2d20"); glow(c, 46, -86, 70, "#ff2d20", .8)
    c.restore()
WORDS = [["दूध", "लाना"], ["काग़ज़", "संभालो"], ["दरवाज़ा", "बंद करो"], ["सो", "जाओ"], ["कोई", "आया था"], ["याद", "रखना"], ["खिड़की", "बंद"], ["देर", "हो गई"], ["फ़ोन", "करना"], ["मत", "भूलो"]]
def many(c, t, a, n=10, gap=.16):
    for i in range(n): x, y = 150 + (i % 3) * 390 + 30 * math.sin(i * 5), 250 + (i // 3) * 330 + 34 * math.sin(i * 3.1); note(c, x, y, .86 * pop(t, a + i * gap), WORDS[i], .12 * math.sin(i * 2.3), size=66)

def s_hook(c, t):
    cam(c, lerp(1.10, 1.0, prog(t, 0, 4)), 540, 820); wall(c); c.save(); c.translate(0, 330); many(c, t, -.35, 9, .17); c.restore(); back(c, 540, 1270, .92, "boy"); dark(c, .10)
def s_one(c, t):
    a = START["one"]; m = P("one", 1) - .1
    if t < m: cam(c, lerp(1.0, 1.1, prog(t, a, 3)), 540, 900); wall(c); lamp(c, t); table(c, 1230); bust(c, "boy", 330, 890, 1.0, eyes=1.05, look=14, lookv=12); table(c, 1230); note(c, 740, 1240, .60, [], .10); return
    cam(c, lerp(1.0, 1.12, prog(t, m, 3)), 540, 800); grad(c, -300, 2300, [(0, "#7a4d2a"), (1, "#4a2c16")])
    for i in range(9): c.move_to(-300, -100 + i * 260); c.curve_to(300, -70 + i * 260, 700, -140 + i * 260, 1400, -100 + i * 260); stroke(c, "#3a2110", 5, .5)
    note(c, 540, 760, 2.15, ["दूध लाना", "मत भूलना"], -.05, size=62); ell(c, 960, 330, 150, 150); fill(c, "#e9e3d4"); ell(c, 960, 330, 110, 110); fill(c, "#3b2414")
def s_two(c, t):
    a = START["two"]; m = P("two", 2) - .1
    if t < P("two", 1) - .05: cam(c, lerp(1.0, 1.2, prog(t, a, 2.4)), 540, 620); wall(c); door(c); note(c, 540, 600, .62, [], .06); return
    if t < m: cam(c, lerp(1.0, 1.08, prog(t, P("two", 1), 3)), 540, 800); c.rectangle(-300, -300, 1800, 2700); fill(c, "#5a3a22"); rr(c, 60, 60, 960, 1500, 20); stroke(c, "#37210f", 14); note(c, 540, 760, 2.15, ["काग़ज़", "संभालकर", "रखो"], .05, size=64); return
    cam(c, lerp(1.0, 1.16, prog(t, m, 3)), 540, 780); wall(c); lamp(c, t); bust(c, "boy", 540, 830, 1.36, eyes=1.15, look=14 * math.sin(t * 1.9), brow=1.3); note(c, 250, 1330, .9, [], -.2)
def s_cam(c, t):
    a = START["cam"]; m = P("cam", 1) - .1
    if t < m:
        k = prog(t, a + .5, 1.8); cam(c, lerp(1.0, 1.12, prog(t, a, 4)), 540, 800); c.rectangle(-300, -300, 1800, 2700); fill(c, "#0e1216"); poly(c, [(300, 120), (840, 120), (840, 1330), (300, 1330)]); fill(c, "#f1cf8c"); glow(c, 570, 700, 760, "#ffd48a", .5); poly(c, [(300, 1330), (840, 1330), (1200, 2300), (-60, 2300)]); fill(c, "#ffd48a", .25); shade(c, 570, lerp(700, 640, k), lerp(.72, .92, k), "papa", "#0a0604", .95); c.save(); c.translate(760, 980); c.rotate(.3 * math.sin(t * 4)); ell(c, 0, 0, 34, 34); stroke(c, "#0a0604", 10)
        for i in range(4): c.rectangle(-8 + i * 12 - 12, 30, 9, 84 - 12 * (i % 2)); fill(c, "#0a0604")
        c.restore(); return
    cam(c, lerp(1.0, 1.3, prog(t, m, 2.6)), 560, 760); wall(c, warm=.5); c.rectangle(120, 900, 840, 34); fill(c, "#6b4425"); [(c.rectangle(150 + i * 62, 900 - h, 50, h), fill(c, col)) for i, (h, col) in enumerate(((210, "#7a2f2a"), (180, "#2f5a6a"), (230, "#8a6a2a"), (170, "#4a3a6a")))]; k = prog(t, m, .4); camera(c, 660, lerp(400, 818, k), 1.4, t, t > REC)
    if t > REC: c.move_to(660, 780); c.line_to(1500, 1500); c.line_to(-200, 1500); c.close_path(); fill(c, "#ff4a36", .07)
def s_gone(c, t):
    a = START["gone"]; e = prog(t, ERASE, .12); cam(c, lerp(1.0, 1.12, prog(t, a, 4)), 540, 760, 10 * math.exp(-(t - ERASE) * 5) * math.sin(t * 70) if t > ERASE else 0); grad(c, -300, 2300, [(0, "#1a2026"), (1, "#0b0e11")]); screen(c, 130, 380, 820, 620)
    c.rectangle(130, 380, 820, 84); fill(c, "#2f5a6a"); deva(c, "रिकॉर्डिंग", 540, 440, 54, "#ffffff", "center")
    if e < .5:
        for i in range(3): rr(c, 180, 500 + i * 150, 720, 120, 14); fill(c, "#cfd8dd"); rr(c, 200, 515 + i * 150, 150, 90, 8); fill(c, "#39434b"); poly(c, [(262, 538 + i * 150), (262, 582 + i * 150), (300, 560 + i * 150)]); fill(c, "#ffffff"); rr(c, 380, 540 + i * 150, 380, 22, 10); fill(c, "#8d9aa2"); rr(c, 380, 578 + i * 150, 240, 18, 9); fill(c, "#aeb9bf")
    else: num(c, "0", 540, 640, 230, "#e23b2e", k=pop(t, ERASE)); deva(c, "सब मिटा दिया गया", 540, 900, 66, "#b3231a", "center")
def s_post(c, t):
    a = START["post"]; cam(c, lerp(1.0, 1.10, prog(t, a, 5)), 540, 800); grad(c, -300, 2300, [(0, "#12181e"), (1, "#080a0d")]); screen(c, 130, 250, 820, 640); c.rectangle(130, 250, 820, 70); fill(c, "#d8502e"); ell(c, 180, 285, 20, 20); fill(c, "#ffffff"); full = "मेरे घर में पर्चियाँ कौन लिख रहा है?"; deva(c, "मेरे घर में ये पर्चियाँ", 180, 400, 52, "#1b2229"); deva(c, "कौन लिख रहा है", 180, 468, 52, "#1b2229"); c.select_font_face("Hind"); c.set_font_size(52); c.move_to(508, 466); c.text_path("?"); fill(c, "#1b2229")
    n = int(clamp((t - a) / 2.6) * 7)
    for i in range(n): rr(c, 180, 510 + i * 26, 720 - 90 * (i % 3), 14, 7); fill(c, "#9aa6ae")
    k = pop(t, BUB)
    if k > .02: c.save(); c.translate(540, 780); c.scale(k, k); rr(c, -370, -76, 740, 152, 30); fill(c, "#2f7d5a"); ell(c, -300, 0, 42, 42); fill(c, "#e9edf0"); num(c, "?", -300, 2, 60, "#2f7d5a"); deva(c, "एक अजनबी", -230, 20, 58, "#ffffff"); c.restore()
    for s in (-1, 1): d = 12 * abs(math.sin(t * 13 + s)) * (t < BUB); arm(c, [(540 + s * 620, 2000), (540 + s * 420, 1500), (540 + s * 160, 1180 + d)], "#c98a1e", 150, "#a8703f", 92, .7); hand(c, 540 + s * 150, 1130 + d, 1.25, rot=-s * .25, flip=s)
def s_reply(c, t):
    a = START["reply"]; cam(c, lerp(1.0, 1.10, prog(t, a, 4.5)), 540, 800); grad(c, -300, 2300, [(0, "#1b5c41"), (1, "#0d2f22")]); rr(c, 70, 330, 940, 760, 60); fill(c, "#f2f6f1"); poly(c, [(160, 1080), (300, 1080), (150, 1200)]); fill(c, "#f2f6f1"); ell(c, 170, 430, 52, 52); fill(c, "#2f7d5a"); num(c, "?", 170, 432, 70, "#ffffff"); deva(c, "अजनबी", 250, 452, 60, "#5b6a62")
    L = [("अपने कमरे में", "#1b2229"), ("ज़हरीली गैस", "#c4201a"), ("की जाँच करो।", "#1b2229"), ("अभी।", "#c4201a")]; T0 = (a, Q("reply", 0, .22), Q("reply", 0, .55), P("reply", 1) if len(CUE["reply"]) > 1 else a + 3)
    for i, ((s, col), b) in enumerate(zip(L, T0)):
        if t > b - .05: deva(c, s, 540, 620 + i * 128, 104 if i != 3 else 120, col, "center")
def s_gas(c, t):
    a = START["gas"]; m = P("gas", 1) - .05; n = P("gas", 2) - .05
    if t < n:
        cam(c, lerp(1.0, 1.14, prog(t, a, 5)), 540, 780); wall(c); haze(c, t, 1.2); v = int(lerp(0, 100, prog(t, m - .6, 1.5))); bad = v > 60; rr(c, 260, 420, 560, 640, 60); fill(c, "#e7eaec"); rr(c, 310, 480, 460, 260, 24); fill(c, "#11181a"); num(c, str(v), 500, 600, 190, "#ff3a2a" if bad else "#8df08a"); num(c, "ppm", 690, 690, 46, "#ff8a7a" if bad else "#8df08a"); deva(c, "ज़हरीली गैस", 540, 850, 66, "#2b2f33", "center")
        on = bad and int(t * 5) % 2 == 0; ell(c, 540, 950, 44, 44); fill(c, "#ff2d20" if on else "#7a2a24")
        if on: glow(c, 540, 950, 620, "#ff2d20", .40)
        return
    k = prog(t, n, 4.5); cam(c, lerp(1.0, 1.2, k), 540, 780, 10 * math.sin(t * .9), 0, ); c.translate(540, 800); c.rotate(.05 * math.sin(t * .8)); c.translate(-540, -800); wall(c); bust(c, "boy", 540, 840, 1.36, eyes=lerp(.9, .34, k) * (0 if math.sin(t * 2.1) > .93 else 1), look=6 * math.sin(t * .7), brow=.6); haze(c, t, 1.5 + 1.8 * k); dark(c, .22 * k, "#2a3008")
def s_truth(c, t):
    a = START["truth"]
    if t < TRUTH - .1:
        cam(c, lerp(1.0, 1.12, prog(t, a, 3)), 540, 800); wall(c); haze(c, t, 1.); n = clamp((t - a) / .9); many(c, t, a - 3); dark(c, .25); return
    u = t - TRUTH; cam(c, lerp(1.35, 1.0, prog(t, TRUTH, 2.2)), 540, 820); grad(c, -300, 2300, [(0, "#3a2616"), (1, "#22150b")]); glow(c, 540, 760, 900, "#ffd48a", .25); bust(c, "boy", 540, 330 + 6 * math.sin(t * 1.6), 1.02, eyes=0., mouth="flat"); c.rectangle(-300, 590, 1800, 2000); fill(c, "#4d2f19"); c.rectangle(-300, 590, 1800, 14); fill(c, "#8a5a30"); glow(c, 540, 900, 760, "#ffd48a", .22); note(c, 540, 930, 1.75, [], -.04); w = prog(t, TRUTH, 1.6); c.set_line_cap(R); pts = [(340 + i * 13, 920 + 34 * math.sin(i * 1.15) * (1 if i % 7 else .2)) for i in range(int(30 * w) + 1)]
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; stroke(c, "#2b2413", 9); hx, hy = pts[-1]; c.move_to(hx, hy); c.line_to(hx + 96, hy + 150); stroke(c, "#b3231a", 24); arm(c, [(1200, 1900), (1010, 1300), (hx + 110, hy + 150)], "#c98a1e", 170, "#a8703f", 104, .66); hand(c, hx + 84, hy + 130, 1.35, rot=-.5, mode="fist")
    haze(c, t, 1.4); dark(c, .12)
def s_end(c, t):
    a = START["end"]; m = P("end", 1) - .1
    if t < m: cam(c, lerp(1.12, 1.0, prog(t, a, 3)), 540, 820); wall(c); many(c, t, a - 4); bust(c, "boy", 540, 1130, 1.0, eyes=1., look=0); return
    o = prog(t, OPENW, .7); cam(c, 1.02 + .05 * prog(t, m, 5), 540, 800); grad(c, -300, 2300, [(0, "#5d8a96"), (1, "#2d4a55")])
    for i in range(-3, 14): c.move_to(i * 120, -300); c.line_to(i * 120, 2300); c.move_to(-300, i * 120); c.line_to(1400, i * 120)
    stroke(c, "#d5e8ec", 4, .25); rr(c, 110, 330, 330, 560, 40); fill(c, "#eef1f2"); rr(c, 160, 700, 230, 120, 16); fill(c, "#15191c")
    for i in range(5): x = 186 + i * 45; h = 44 + 14 * math.sin(t * 13 + i * 2); c.move_to(x - 15, 808); c.curve_to(x - 14, 780, x - 4, 780, x, 808 - h); c.curve_to(x + 4, 780, x + 14, 780, x + 15, 808); c.close_path(); fill(c, "#4aa3ff")
    deva(c, "गैस गीज़र", 275, 460, 54, "#2d4a55", "center"); c.set_line_cap(R); c.move_to(275, 890); c.line_to(275, 1100); stroke(c, "#b9c4c8", 22); haze(c, t, 2.4 * (1 - o)); c.rectangle(600, 330, 400, 560); fill(c, "#1c2c33"); grad(c, 345, 875, [(0, "#9fd4ee"), (1, "#e9f6e0")], 615, 985); glow(c, 800, 600, 620, "#fffbe0", .65 * o)
    for s in (0, 1): w = lerp(185, 40, o); x = 615 if s == 0 else 985 - w; c.rectangle(x, 345, w, 530); fill(c, "#dfe9ea"); c.rectangle(x + w * .14, 375, w * .72, 470); fill(c, "#7fa9b8")
    for i in range(6): u = (t * .6 + i / 6) % 1; c.move_to(640 - 500 * u, 480 + i * 60); c.curve_to(560 - 500 * u, 450 + i * 60, 500 - 500 * u, 510 + i * 60, 430 - 500 * u, 480 + i * 60); stroke(c, "#ffffff", 8, .6 * o * math.sin(math.pi * u))
def s_card(c, t): cam(c, 1., 540, 800); wall(c); c.save(); c.translate(0, 560); many(c, t, END - 4, 6); c.restore(); dark(c, .50)


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def paper(): x = T(.22); return band(noise(x), 1500, 7000) * np.exp(-((x - .05) / .05) ** 2) * .9
def pen(d=1.6): x = T(d); return band(noise(x), 2200, 6500) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 6.5 * x))) * .28
def beep(): x = T(.16); return np.sin(2 * np.pi * 2300 * x) * np.hanning(len(x)) * .5
def keys(d): x = T(d); out = np.zeros(len(x)); r = np.random.default_rng(4); [out.__setitem__(slice(i, i + 700), out[i:i + 700] + r.standard_normal(len(out[i:i + 700])) * np.exp(-np.arange(len(out[i:i + 700])) / 120) * .4) for i in np.cumsum(r.integers(2000, 5200, 60)) if i < len(x) - 800]; return band(out, 900, 6000)
def jingle(): x = T(.9); return sum(np.sin(2 * np.pi * f * x) * np.exp(-((x - .12 * i) % .31) / .05) for i, f in enumerate((3100, 3900, 4700))) * np.exp(-x / .4) * .16
def swell(): x = T(2.); return audio_fx.reverb(sum(np.sin(2 * np.pi * f * x) for f in (262, 330, 392)) * np.sin(np.pi * x / 2) * .22, 1.5, .5, .4)[:int(2.6 * SR)]
if __name__ == "__main__":
    import audio_fx
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, END); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], 3.2, [("कौन लिख", 1480, 190, "&H00FFFFFF&"), ("रहा है?", 1660, 190, "&H0030C8FF&")]); sys.exit()
    kit.captions([("मैं अकेला रहता हूँ…", 180), ("तो ये किसने लिखा?", 330)], {"अकेला", "पर्चियाँ", "कौन", "मत", "भूलना।", "किसी", "कैमरा", "मिटा", "अजनबी", "गैस", "याददाश्त", "ख़ुद", "असली", "खिड़की", "खुली"},
        [("पीली पर्ची", "Hook", 330, .15, ""), ("ये रील उसे भेजो", "Card", 480, .35, ""), ("जिसके घर गैस गीज़र है", "Card", 580, .35, ""), ("किसी की जान बच सकती है", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=2.4, cap_y=1480)
    ev = [(0, boom(1.6, 42), .5)] + [(.10 + .17 * i, paper(), .7) for i in range(8)] + [(P("one", 1) - .1, paper(), .9), (P("two", 1) - .05, paper(), .9), (START["cam"] + .5, jingle(), .9), (START["cam"] + 1.5, jingle(), .7), (REC, beep(), .7), (ERASE, boom(2, 38), .9), (ERASE, sting(), .5), (START["post"], keys(BUB - START["post"]), .9), (BUB, beep(), .8), (Q("reply", 0, .22), boom(2, 38), .8)]
    ev += [(P("gas", 1) + .35 + .4 * i, beep(), .6) for i in range(5)] + [(TRUTH, boom(2.4, 34), 1.), (TRUTH + .05, pen(), 1.), (OPENW, cloth(.7), .7), (OPENW + .1, swell(), .6)]
    kit.mix(ev, START["gas"], hushes=(ERASE, TRUTH), seed=53); sys.exit(kit.render(a[0]))
