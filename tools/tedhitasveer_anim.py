#!/usr/bin/env python3
"""Animated flat-drawn reel "टेढ़ी तस्वीर" (original story).
usage: python3 tools/tedhitasveer_anim.py <out.mp4> | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import *
IDS, START, CUE, END, TOTAL = kit.setup("tedhitasveer", {"hook": .4, "four": .4, "dadi": .3, "fix": .6, "ajar": .5, "half": .9, "five": 1.1, "tilt": .5, "who": .5, "where": 1.0, "knock": 3.0})
TILT = -.14; FIX = kit.q("fix", 0, .66); APPEAR = kit.q("five", 1, .50); SLAM = kit.q("tilt", 0, .75); KN = kit.q("knock", 0, .58); LAST = CUE["knock"][-1][2]


def wall(c, t, day=0., floor=1480, deco=False):
    if day: room(c, floor, "#8f9a78", "#b9bf98", "#a5ab86", dado="#7a5744", boards="#7c5038", trim="#5a3a28")
    else: room(c, floor, "#1c1a26", "#33303f", "#272431", dado="#3a2328", boards="#2b1a16", trim="#120d12")
    for i in range(-3, 12):
        for j in range(-2, 9):
            x, y = i * 140 + (70 if j % 2 else 0), j * 140
            for s in range(4): c.save(); c.translate(x, y); c.rotate(s * math.pi / 2 + .78); ell(c, 14, 0, 12, 6); fill(c, "#8c956f" if day else "#4b4759", .5); c.restore()
    if deco:  # Diwali lights and diyas
        for r in range(2):
            c.move_to(-40, 110 + r * 60)
            for k in range(4): c.curve_to(40 + k * 300, 230 + r * 60, 160 + k * 300, 230 + r * 60, 260 + k * 300, 110 + r * 60)
            stroke(c, "#1d2a1a", 5)
            for i in range(22): u = (i % 5.5) / 5.5; y = 110 + r * 60 + 92 * math.sin(math.pi * u); x = -40 + i * 54; col = ["#ff5a4a", "#ffd24d", "#5fd08a", "#6fb2ff"][(i + r) % 4]; a = .55 + .45 * math.sin(t * 5 + i * 1.9); glow(c, x, y + 12, 60, col, .6 * a); ell(c, x, y + 12, 9, 12); fill(c, col)
def photo(c, t, x=540, y=850, k=1.1, tilt=TILT, o=0., it=None, dadi=True, peek=0., fing=0., jolt=0., light=0., itk=.30):
    """The family photo. o = how far the door inside it is open; it = x of the extra person."""
    c.save(); c.translate(x, y - 330 * k); c.move_to(0, -70); c.line_to(-120 * k, 70); c.move_to(0, -70); c.line_to(120 * k, 70); stroke(c, "#15100c", 6); ell(c, 0, -70, 12, 12); fill(c, "#b9b3a6"); c.translate(0, 330 * k); c.rotate(tilt); c.scale(k, k)
    rr(c, -392, -312, 800, 660, 18); fill(c, "#000000", .38); rr(c, -400, -330, 800, 660, 18); fill(c, "#4d2a12"); rr(c, -380, -310, 760, 620, 12); fill(c, "#a9742c"); rr(c, -352, -282, 704, 564, 6); fill(c, "#3a1f0c"); c.rectangle(-340, -270, 680, 540); c.save(); c.clip()
    grad(c, -270, 130, [(0, "#8d9a86"), (1, "#a8ad92")], -360, 360); grad(c, 130, 280, [(0, "#8a6a4c"), (1, "#5f452f")], -360, 360); c.rectangle(-360, 122, 720, 12); fill(c, "#5a4632")
    jx = 6 * jolt * math.sin(t * 70)
    c.rectangle(-98, -236, 196, 370); fill(c, "#3d2716"); c.rectangle(-82, -222, 164, 356); fill(c, "#050507")
    if light: glow(c, 0, 120, 200, "#ffcf7a", .5 * light)
    c.save(); c.rectangle(-82, -222, 164, 356); c.clip()
    if peek > 0:
        ex = lerp(-30, -38, peek); c.save(); c.translate(ex + 8, -70); c.scale(.27, .27); face(c, "it", eyes=peek, mouth="smile" if peek > .8 else None, t=t); c.restore(); c.rectangle(-82 + 164 * 0, -222, 0, 0); c.new_path()
    c.restore()
    w = 164 * math.cos(o * 1.35); sk = 26 * math.sin(o * 1.35); poly(c, [(82 + jx, -222), (82 - w + jx, -222 - sk * .4), (82 - w + jx, 134 + sk), (82 + jx, 134)]); fill(c, "#7d4a26" if o < .05 else "#633a1d", keep=True); stroke(c, "#2a170a", 4); c.save(); c.translate(82 + jx, 0); c.scale(w / 164, 1)
    for yy, hh in ((-200, 130), (-50, 160)): rr(c, -146, yy, 128, hh, 6); stroke(c, "#4a2a12", 7)
    ell(c, -140, -30, 9, 9); fill(c, "#e0b54a"); c.restore()
    if fing > 0:
        for i in range(4): yy = 34 + i * 22; c.move_to(82 - w + 4, yy); c.line_to(82 - w + 4 + 34 * fing, yy + 5); c.set_line_cap(R); stroke(c, "#93a69a", 15)
    for w_, px, kk, yy in (("papa", -252, .30, 20), ("maa", -128, .28, 44), ("boy", 128, .24, 84), ("dadi", 252, .28, 48)):
        if w_ != "dadi" or dadi: bust(c, w_, px, yy, kk, w=.78, mouth="smile" if w_ in ("maa", "boy") else "flat", t=0)
    if it is not None: bust(c, "it", it, 0, itk, w=.72, mouth="smile", t=0)
    c.rectangle(-340, -270, 680, 540); fill(c, "#b98a4a", .14); c.restore()
    poly(c, [(-340, -270), (-120, -270), (-300, 270), (-340, 270)]); fill(c, "#ffffff", .06); c.restore()
def PX(i, k=1.1, x=540, y=850, tilt=TILT):  # where person i stands on screen
    a, b = [(-128, -80), (-252, -110), (252, -80), (128, -30), (0, -130)][i]; a *= k; b *= k; return x + a * math.cos(tilt) - b * math.sin(tilt), y + a * math.sin(tilt) + b * math.cos(tilt)
def hands(c, t, tilt, k=1.1, inn=1., y=850):
    for s in (-1, 1):
        x = 540 + s * (400 * k + 6) * math.cos(tilt) + s * lerp(400, 0, inn); yy = y + s * 400 * k * math.sin(tilt) + 120; arm(c, [(540 + s * 330, 2050), (540 + s * 640, 1500), (x + s * 8, yy + 60)], "#c98a1e", 110, "#8a5730", 66, .74); ell(c, x, yy, 50, 60); fill(c, "#a8703f")
        for i in range(4): c.move_to(x + s * 10, yy - 46 + i * 27); c.line_to(x - s * 52, yy - 54 + i * 28); c.set_line_cap(R); stroke(c, "#b27a48", 24)


def s_hook(c, t): cam(c, lerp(1.0, 1.10, t / 4), 540, 850); wall(c, t); glow(c, 540, 820, 900, "#ffcf8a", .34); photo(c, t, k=1.1, tilt=TILT + .012 * math.sin(t * 2.2))
def s_four(c, t):
    a = START["four"]; m = CUE["four"]; d = prog(t, m[-1][1] - .15, .8); cam(c, lerp(lerp(1.06, 1.12, prog(t, a, 5)), 2.2, d), 540, lerp(850, 800, d)); wall(c, t); glow(c, 540, 820, 900, "#ffcf8a", .34); photo(c, t)
    seq = [kit.q("four", 1, f) for f in (.02, .25, .48, .82)]
    for i in range(4):
        if d < .1 and t > seq[i] > 0: x, y = PX(i); num(c, str(i + 1), x, y - 70, 110, "#ffffff", k=pop(t, seq[i]))
def s_dadi(c, t):
    a = START["dadi"]; talk = any(p[3] and p[1] < t < p[2] for p in CUE["dadi"]); g = [p for p in CUE["dadi"] if p[3]][0][1]; n = prog(t, g - .3, .4); cam(c, lerp(1.0, 1.12, prog(t, a, 5)), 480, 800); wall(c, t); glow(c, 760, 600, 900, "#ffb45a", .42); photo(c, t, 800, 520, .56)
    nani_side(c, t, 310, 760, 1.22, talk=1 if talk else 0); y0 = lerp(800, 0, n); arm(c, [(410, 1280 + y0), (700, 1340 + y0), (770, 1070 + y0)], "#2a7563", 96, "#9b6a44", 56, .8); hand(c, 778, 1020 + y0, .9, rot=.12 * math.sin(t * 8) * n, skin="#a9764e", line="#5f3a22", mode="point")
def s_fix(c, t):
    a = START["fix"]; p = prog(t, FIX - .35, .55); tl = lerp(TILT, 0, p); cam(c, lerp(1.0, 1.06, prog(t, a, 5)), 540, 850); wall(c, t, deco=True); glow(c, 540, 820, 900, "#ffcf8a", .42); photo(c, t, tilt=tl); hands(c, t, tl, inn=prog(t, FIX - 1.0, .5) * (1 - .0))
    if 0 < t - FIX - .15 < .5:
        u = (t - FIX - .15) / .5
        for i in range(8): an = i * math.pi / 4; c.move_to(540 + 560 * math.cos(an), 850 + 480 * math.sin(an)); c.line_to(540 + (560 + 60 * u) * math.cos(an), 850 + (480 + 60 * u) * math.sin(an)); stroke(c, "#ffe9a8", 10, 1 - u)
def s_ajar(c, t):
    a = START["ajar"]; k = prog(t, kit.q("ajar", 0, .6), .9); cam(c, lerp(1.0, 2.1, k), 540, lerp(850, 790, k)); wall(c, t, 1); moon(c, 40, .25); photo(c, t, tilt=0, o=.30, peek=0)
def s_half(c, t):
    a = START["half"]; k = prog(t, a, 3); cam(c, lerp(1.7, 2.3, k), 540, 790); wall(c, t); glow(c, 540, 820, 900, "#ffcf8a", .22); photo(c, t, tilt=0, o=.62, peek=prog(t, kit.q("half", 0, .6), .4), fing=prog(t, a + .3, .5))
def s_five(c, t):
    a = START["five"]; on = t > APPEAR; k = prog(t, APPEAR + .5, 2.2); cam(c, lerp(1.12, 1.8, k) * (1 + .05 * math.exp(-max(t - APPEAR, 0) * 5) * on), 540, lerp(850, 760, k), 8 * math.exp(-max(t - APPEAR, 0) * 5) * math.sin(t * 60) * on); wall(c, t); glow(c, 540, 820, 900, "#ffcf8a", .20); photo(c, t, tilt=0, o=1, it=0 if on else None, itk=.36)
    if on:
        for i in range(5):
            s = APPEAR + .1 * i
            if t > s and k < .5: x, y = PX(i, tilt=0); num(c, str(i + 1), x, y - (80 if i < 4 else 150), 100 if i < 4 else 150, "#ffffff" if i < 4 else "#ff3b30", a=1 - 2 * k, k=pop(t, s))
def s_tilt(c, t):
    a = START["tilt"]; p = prog(t, kit.q("tilt", 0, .40), .35); tl = lerp(0, TILT, p); cl = prog(t, SLAM + .9, .12); sl = CUE["tilt"][1][1] + .35; o = 1 - prog(t, sl, .12); sh = 10 * math.exp(-max(t - sl, 0) * 5) * math.sin(t * 60) if t > sl else 0
    cam(c, 1.06, 540, 850, sh); wall(c, t); glow(c, 540, 820, 900, "#ffcf8a", .24); photo(c, t, tilt=tl, o=o, it=0 if o > .9 else None, itk=.36, dadi=o > .9, peek=0)
    if o <= .9: photo(c, t, tilt=tl, o=o, it=252, dadi=False)
    hands(c, t, tl, inn=prog(t, a, .3) * (1 - prog(t, sl + .3, .5)))
def s_who(c, t):
    a = START["who"]; m = CUE["who"]; cam(c, lerp(1.05, 1.16, prog(t, a, 5)), 540, 830); wall(c, t); glow(c, 540, 820, 900, "#ffcf8a", .28); photo(c, t, it=252, dadi=False)
    for i, j in ((1, 0), (2, 1), (3, 3), (4, 2)):
        if i < len(m) and t > m[i][1]: x, y = PX(j); num(c, str(i), x, y - (70 if j != 2 else 100), 110 if j != 2 else 150, "#ffffff" if j != 2 else "#ff3b30", k=pop(t, m[i][1]))
def s_where(c, t):
    """Her rocking chair, still moving, her glasses on the seat."""
    a = START["where"]; cam(c, lerp(1.0, 1.14, prog(t, a, 4)), 540, 900); wall(c, t, floor=1330); moon(c, 160, .34); photo(c, t, 820, 420, .34, it=252, dadi=False); ell(c, 500, 1350, 330, 34); fill(c, "#000000", .45)
    c.save(); c.translate(500, 1330); c.rotate(.085 * math.sin(t * 2.5)); c.set_line_cap(R); W1 = "#7a4522"
    c.new_sub_path(); c.arc(0, -560, 575, math.pi * .30, math.pi * .70); stroke(c, "#5b3217", 26)
    for x0, x1 in ((-190, -220), (190, 220)): c.move_to(x0, -300); c.line_to(x1, -20); stroke(c, W1, 26)
    for s in (-1, 1): c.move_to(s * 200, -300); c.line_to(s * 178, -860); stroke(c, W1, 30); c.move_to(s * 205, -470); c.line_to(s * 262, -462); stroke(c, W1, 30)
    rr(c, -196, -890, 392, 90, 34); fill(c, "#8a5228")
    for i in range(5): c.move_to(-120 + i * 60, -800); c.line_to(-124 + i * 62, -320); stroke(c, W1, 16)
    rr(c, -226, -330, 452, 54, 20); fill(c, "#8a5228"); c.move_to(-200, -850); c.curve_to(-60, -890, 120, -880, 206, -840); c.curve_to(240, -700, 150, -560, 190, -380); c.curve_to(90, -420, 20, -600, -60, -640); c.curve_to(-160, -680, -210, -760, -200, -850); fill(c, "#2a7563"); c.move_to(206, -840); c.curve_to(240, -700, 150, -560, 190, -380); stroke(c, "#e6c25a", 11)
    for s in (-1, 1): ell(c, -60 + s * 42, -352, 36, 26); fill(c, "#bcd6df", .35); ell(c, -60 + s * 42, -352, 36, 26); stroke(c, "#e2b64a", 7)
    c.restore()
def s_knock(c, t):
    a = START["knock"]; m = CUE["knock"]; j = max([math.exp(-(t - k) * 7) for k in KNS if t >= k] + [0]); s = prog(t, LAST + .7, 1.7); op = .34 * prog(t, LAST + 2.3, .7); k = prog(t, KN - .2, 1.4) * (1 - prog(t, LAST + .2, .7)); cam(c, lerp(1.08, 2.15, k), 540, lerp(850, 800, k)); wall(c, t); glow(c, 540, 820, 900, "#ffcf8a", .18)
    photo(c, t, tilt=lerp(TILT, 0, s), o=op, it=252, dadi=False, jolt=j, light=.5 + .5 * math.sin(t * 6) if t > KN else 0); dark(c, .18 + .12 * s, "#0a0408")
def s_card(c, t): grad(c, 0, H, [(0, "#070508"), (.5, "#241a1a"), (1, "#040305")]); glow(c, 540, 1030, 700, "#ffcf8a", .25); photo(c, t, 540, 1060, .82, tilt=TILT + .02 * math.sin(t * 2), it=252, dadi=False)


KNS = [KN, KN + .26, KN + .52, LAST + .35, LAST + .58, LAST + .81]
kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def knock(): x = T(.5); return audio_fx.reverb((np.sin(2 * np.pi * 120 * x) * np.exp(-x / .05) + .6 * band(noise(x), 200, 1400) * np.exp(-x / .018)) * 1.5, .8, .3, .2)
def door_creak(d=1.1): x = T(d); f = 260 + 170 * (x / d) ** 1.5; g = .5 + .5 * np.sign(np.sin(2 * np.pi * (26 + 26 * x / d) * x)); return audio_fx.reverb(band(np.sin(2 * np.pi * np.cumsum(f) / SR + 2 * np.sin(2 * np.pi * 70 * x)) * g, 220, 3000) * np.sin(np.pi * x / d) ** .6, 1., .4, .2)
if __name__ == "__main__":
    import numpy as np, audio_fx
    if sys.argv[1] == "--times": print({i: (round(START[i], 1), [(p[0], round(p[1], 1)) for p in CUE[i]]) for i in IDS}, END); sys.exit()
    if sys.argv[1] == "--stills": kit.stills(sys.argv[2], sys.argv[3:]); sys.exit()
    if sys.argv[1] == "--cover": kit.cover(sys.argv[2], APPEAR + .70, [("इस तस्वीर को", 1410, 170, "&H00FFFFFF&"), ("सीधा मत करना", 1580, 180, "&H002828E6&")]); sys.exit()
    kit.captions([("इस तस्वीर को", 170), ("सीधा मत करना!", 325)], {"टेढ़ी", "चार", "दरवाज़ा।", "सीधा", "खुला", "आधा।", "पाँच", "बंद", "दादी", "वो।", "दस्तक"},
        [("टेढ़ी तस्वीर", "Hook", 330, .15, ""), ("आप होते तो", "Card", 480, .35, ""), ("सीधी करते?", "Card", 580, .35, ""), ("हाँ या ना? कमेंट करो", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=2.4)
    sl = CUE["tilt"][1][1] + .35
    ev = [(0, boom(), .5), (CUE["four"][-1][1], boom(1.6, 40), .5), (FIX - .3, cloth(.5), .4), (FIX + .15, tick(420), .8), (START["ajar"] + .2, door_creak(), .4), (START["half"], door_creak(1.4), .55), (kit.q("half", 0, .65), boom(1.8, 40), .7), (START["five"], door_creak(1.6), .5), (APPEAR, sting(), 1.05),
          (sl, step(), 1.4), (sl, boom(1.4, 50), .9), (CUE["who"][-1][1], boom(1.8, 40), .8), (START["where"] + .2, door_creak(.8), .25), (START["where"] + 1.45, door_creak(.8), .25), (LAST + .8, cloth(1.4), .35), (LAST + 2.25, door_creak(.8), .7), (END, boom(2.2, 36), 1.)]
    for k in KNS: ev.append((k, knock(), 1.))
    kit.mix(ev, START["where"], hushes=(APPEAR, KN), seed=39); sys.exit(kit.render(sys.argv[1]))
