#!/usr/bin/env python3
"""Animated flat-drawn reel "ख़ाली झूला" (original story).
usage: python3 tools/khaalijhoola_anim.py <out.mp4> | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
import cast
from cast import *
cast.CAST["woman"] = ("#b4c1b6", "#6c7d74", "#070909", "#e2e4dc", "#b9beb4")
IDS, START, CUE, END, TOTAL = kit.setup("khaalijhoola", {"hook": .3, "empty": .3, "baba": .4, "wake": .5, "window": .9, "cry": .6, "under": .3, "afraid": .4, "whisper": .7, "end": 3.0})
STOPW = kit.q("baba", 2, .55); CRY = kit.q("cry", 0, .48); GO = kit.q("end", 0, .38); SIT = CUE["end"][-1][2] + .1; EYES = SIT + 1.0
def osc(t, A=.34, per=2.6): return A * math.sin(2 * math.pi * t / per)


def sky(c, t, hor=1180):
    grad(c, -300, hor, [(0, "#0a1230"), (.6, "#1c2f55"), (1, "#33507a")])
    for i in range(46): a = .35 + .35 * math.sin(t * 2 + i * 1.7); ell(c, (i * 197.3) % 1300 - 100, (i * 83.1) % 760 - 60, 2.6, 2.6); fill(c, "#e8eeff", a)
    glow(c, 800, 330, 520, "#bcd2ff", .55); ell(c, 800, 330, 108, 108); fill(c, "#eef1e4")
    for x, y, r in ((770, 300, 22), (830, 350, 30), (800, 385, 13)): ell(c, x, y, r, r); fill(c, "#d3d8cb")
def yard(c, t, hor=1180):
    sky(c, t, hor); c.rectangle(-300, hor - 200, 1800, 200); fill(c, "#141c33")  # boundary wall
    for i in range(-2, 14): rr(c, i * 120 - 60, hor - 226, 104, 40, 18); fill(c, "#141c33")
    grad(c, hor, 2400, [(0, "#2a3348"), (.35, "#1a2030"), (1, "#080a10")]); glow(c, 560, hor + 90, 620, "#9db8e8", .20, 1, .25)
    for i in range(40): x = (i * 131.7) % 1500 - 200; y = hor + 30 + (i * 57.3) % 560; c.move_to(x, y); c.line_to(x - 7, y - 24); c.move_to(x + 6, y); c.line_to(x + 12, y - 20)
    stroke(c, "#3d4b66", 4, .6)
def tree(c, t, hor=1180):
    col = "#070a14"; c.move_to(-60, hor + 60); c.curve_to(60, 900, 20, 620, 10, 380); c.line_to(190, 380); c.curve_to(190, 620, 190, 900, 290, hor + 60); c.close_path(); fill(c, col)
    c.move_to(80, 470); c.curve_to(300, 330, 620, 330, 1010, 300); c.line_to(1010, 332); c.curve_to(640, 372, 380, 400, 170, 620); c.close_path(); fill(c, col)
    for i in range(26): x = -120 + (i * 151.3) % 1000; y = 60 + (i * 67.7) % 260 - .12 * x; ell(c, x + 5 * math.sin(t * .9 + i), y, 120, 74, .4); fill(c, "#0a1120" if i % 2 else "#070a14")
def swing(c, ang, sit=0., eyes=0., t=0., px=640, py=345, L=640, half=125, dip=0.):
    """Rope swing seen from the front, going sideways. sit = a figure is on it."""
    c.save(); c.translate(px, py); c.rotate(ang); c.set_line_cap(R)
    if sit > 0:  # a huge, thin, hunched thing: far too tall for the swing
        c.push_group(); c.save(); y0 = L - 4; D = "#020307"
        c.move_to(-96, y0 + 12); c.curve_to(-120, y0 - 160, -150, y0 - 300, -104, y0 - 372); c.curve_to(-60, y0 - 408, 60, y0 - 408, 104, y0 - 372); c.curve_to(150, y0 - 300, 120, y0 - 160, 96, y0 + 12); c.close_path(); fill(c, D)
        c.move_to(0, y0 - 380); c.curve_to(6, y0 - 440, 20, y0 - 440, 24, y0 - 470); stroke(c, D, 44); c.save(); c.translate(20, y0 - 520); c.rotate(.22); ell(c, 0, 0, 84, 118); fill(c, D)
        for i in range(9): x = -78 + i * 19; c.move_to(x, -20); c.curve_to(x * 1.2, 90, x * 1.25, 150, x * 1.4, 220 + 26 * (i % 3)); stroke(c, D, 17)
        c.restore()
        for s in (-1, 1):
            c.move_to(s * 96, y0 - 350); c.curve_to(s * 170, y0 - 300, s * 190, y0 - 200, s * (half - 6), y0 - 250); stroke(c, D, 32)
            for i in range(4): c.move_to(s * (half - 26), y0 - 268 + i * 13); c.line_to(s * (half + 22), y0 - 272 + i * 13); stroke(c, D, 9)
            c.move_to(s * 56, y0); c.curve_to(s * 92, y0 + 110, s * 74, y0 + 200, s * 66, y0 + 330); stroke(c, D, 44); c.move_to(s * 66, y0 + 330); c.line_to(s * 128, y0 + 346); stroke(c, D, 28)
        c.restore(); c.pop_group_to_source(); c.paint_with_alpha(sit)
    for s in (-1, 1): c.move_to(s * half * .92, 0); c.line_to(s * half, L); stroke(c, "#c9ab74", 11); c.move_to(s * half * .92 + 3, 0); c.line_to(s * half + 3, L); stroke(c, "#6d5730", 4)
    c.move_to(-half - 34, L - 12); c.curve_to(-60, L - 6 + dip, 60, L - 6 + dip, half + 34, L - 12); c.line_to(half + 34, L + 20); c.curve_to(60, L + 28 + dip, -60, L + 28 + dip, -half - 34, L + 20); c.close_path(); fill(c, "#8a5a30", keep=True); stroke(c, "#4a2c14", 5)
    if eyes > 0:
        for s in (-1, 1): ex, ey = 20 + s * 36, L - 530 + s * 8; glow(c, ex, ey, 80, "#ffdf8a", .8 * eyes); ell(c, ex, ey, 20, 16 * eyes); fill(c, "#fff3c4"); ell(c, ex, ey, 5, 12 * eyes); fill(c, "#000000")
    c.restore()


def s_hook(c, t): cam(c, lerp(1.0, 1.10, t / 5), 600, 800); yard(c, t); swing(c, osc(t), t=t); tree(c, t); ell(c, 640 + 560 * math.sin(osc(t)), 1250, 190, 22); fill(c, "#04060c", .5)
def s_empty(c, t):
    a = START["empty"]; th = osc(t, .20); cam(c, lerp(1.75, 1.95, prog(t, a, 5)), 640, 985); yard(c, t); swing(c, th, t=t, dip=34); ell(c, 640 + 500 * math.sin(th), 1235, 180, 20); fill(c, "#04060c", .5)
def window(c, t, x, y, w, h, ang, sit=0., eyes=0., z=.62, bars=True):
    """The courtyard through the bedroom window."""
    c.rectangle(x - 46, y - 46, w + 92, h + 92); fill(c, "#2c1a10"); c.rectangle(x - 30, y - 30, w + 60, h + 60); fill(c, "#5c3a20"); c.save(); c.rectangle(x, y, w, h); c.clip()
    c.translate(x + w / 2, y + h / 2); c.scale(z, z); c.translate(-640, -760); yard(c, t); swing(c, ang, sit, eyes, t); tree(c, t); c.restore()
    if bars:
        for i in range(1, 5): c.rectangle(x + w * i / 5 - 6, y, 12, h); fill(c, "#1a100a")
        c.rectangle(x, y + h * .5 - 8, w, 16); fill(c, "#1a100a")
def wallroom(c, warm=0.): room(c, 1420, "#14182a", "#232b44", "#1a2034", dado="#2c2234", boards="#271a18", trim="#0b0d16"); glow(c, 540, 900, 900, "#e08a3a", .30 * warm) if warm else None
def s_baba(c, t):
    a = START["baba"]; m = CUE["baba"]; talk = any(p[3] and p[1] < t < p[2] for p in m); f = prog(t, STOPW, .8); cam(c, lerp(1.0, 1.12, prog(t, a, 9)), 620, 780); wallroom(c, 1.)
    window(c, t, 90, 330, 400, 520, osc(t) * (1 - f) if f < 1 else 0, z=.50)
    bust(c, "nana", 700, 830, 1.10, mouth="talk" if talk else "flat", eyes=1 + .12 * f, look=lerp(-12, 0, f), t=t, brow=f); glow(c, 1000, 1150, 620, "#ffb45a", .28)
    if f > 0: dark(c, .22 * f, "#12040a")
def bed(c, t, eyes, look=0., brow=0., who="boy", x=540, y=820, k=1.1):
    c.save(); c.translate(x, y); c.scale(k, k); rr(c, -440, -330, 880, 900, 50); fill(c, "#3b2416"); rr(c, -404, -296, 808, 560, 40); fill(c, "#54351f"); rr(c, -290, -190, 580, 370, 90); fill(c, "#b9c4d6"); rr(c, -262, -166, 524, 326, 80); fill(c, "#dbe3ee")
    face(c, who, eyes=eyes, look=look, brow=brow); b = 5 * math.sin(t * 1.8)
    c.move_to(-480, 1700); c.curve_to(-480, 700, -470, 400, -410, 250 + b); c.curve_to(-220, 170 + b, 220, 170 + b, 410, 250 + b); c.curve_to(470, 400, 480, 700, 480, 1700); fill(c, "#2f5a6b", keep=True); stroke(c, "#122832", 8)
    for j in range(6): c.move_to(-470, 360 + j * 150); c.curve_to(-150, 320 + j * 150, 150, 320 + j * 150, 470, 360 + j * 150)
    stroke(c, "#8fc1cf", 11, .30); c.restore()
def s_wake(c, t):
    a = START["wake"]; o = kit.q("wake", 0, .62); e = clamp((t - o) / .12); e *= 0 if o + .5 < t < o + .6 else 1; cam(c, lerp(1.0, 1.18, prog(t, a, 4)), 540, 800); wallroom(c); moon(c, 60, .30); bed(c, t, e, look=14 * prog(t, CUE["wake"][1][1], .4), brow=.6); dark(c, .18, "#04101c")
def s_window(c, t):
    a = START["window"]; s = CUE["window"][1][1]; cam(c, lerp(1.0, 1.26, prog(t, s - .2, 2)), 540, 690); wallroom(c); window(c, 0, 190, 300, 700, 820, 0, z=.80); back(c, 540, lerp(1560, 1240, prog(t, a, .9)), .78)
def s_cry(c, t):
    """The bed from the side: the dark gap under it, a white hem showing."""
    a = START["cry"]; b = CRY; k = prog(t, b - .2, 2.4); cam(c, lerp(1.0, 1.45, k), 560, lerp(850, 1090, k)); wallroom(c); window(c, 0, 690, 290, 250, 320, 0, z=.34)
    rr(c, -60, 760, 130, 560, 20); fill(c, "#3b2416"); rr(c, 60, 830, 1160, 130, 50); fill(c, "#dbe3ee"); c.move_to(60, 900); c.curve_to(300, 850, 800, 850, 1200, 900); c.line_to(1200, 1060); c.line_to(60, 1060); c.close_path(); fill(c, "#2f5a6b")
    c.rectangle(0, 1040, 1200, 60); fill(c, "#4a2c18"); c.rectangle(60, 1100, 1140, 240); fill(c, "#020306"); rr(c, 0, 1040, 70, 330, 10); fill(c, "#4a2c18"); rr(c, 1010, 1040, 70, 330, 10); fill(c, "#4a2c18")
    sh = 3 * math.sin(t * 21) * k; g = prog(t, b + .3, .9); c.move_to(400 + sh, 1340); c.curve_to(420, 1270, 500, 1250 - 8 * g, 600, 1290); c.curve_to(680, 1270, 730, 1300, 760 + sh, 1340); c.close_path(); fill(c, "#dfe2da", .85 * g)
    for i in range(3):
        u = (t * .7 + i / 3) % 1
        if t > b: c.new_sub_path(); c.arc(570, 1240, 60 + 260 * u, math.pi * 1.15, math.pi * 1.85); stroke(c, "#a8c8ff", 6, .5 * (1 - u))
    back(c, 300, 560, .0001)
def hairlong(c, n=9, front=False):
    for i in range(n): x = -170 + i * 340 / (n - 1); c.move_to(x * .8, -60); c.curve_to(x * 1.15, 180, x * 1.1, 380, x * 1.25 + 12 * math.sin(i * 2.1), 640 + 50 * (i % 3)); c.set_line_cap(R); stroke(c, "#070909", 46)
def woman(c, x, y, k, t, eyes=1., look=0., mouth="flat", tear=False, finger=0., shake=1.):
    c.save(); c.translate(x + shake * 4 * math.sin(t * 41), y); c.scale(k, k); ell(c, 0, -30, 190, 206); fill(c, "#070909"); hairlong(c); body(c, "woman"); face(c, "woman", eyes=eyes, look=look, mouth=mouth, t=t, brow=1.9)
    for s in (-1, 1):  # hair falling over the cheeks and shoulders
        c.move_to(s * 60, -160); c.curve_to(s * 190, -120, s * 170, 60, s * 178, 240); c.curve_to(s * 190, 420, s * 230, 560, s * 210, 760); c.curve_to(s * 130, 600, s * 120, 300, s * 132, 120); c.curve_to(s * 136, 0, s * 120, -90, s * 60, -160); fill(c, "#0a0d0d")
        ell(c, s * 60, 52, 34, 10); fill(c, "#5b6a62", .5)
    if tear:
        for s in (-1, 1): u = (t * .8 + (s > 0) * .4) % 1; c.move_to(s * 66, 44); c.line_to(s * 70, 120); stroke(c, "#d7ecff", 7, .5); ell(c, s * 70, 50 + 110 * u, 8, 12); fill(c, "#e9f5ff", 1 - u * .6)
    if finger > 0: y0 = lerp(700, 0, finger); arm(c, [(250, 760 + y0), (200, 420 + y0), (44, 300 + y0)], "#cfd3c9", 90, "#b4c1b6", 54, .7); ell(c, 22, 246 + y0, 52, 56); fill(c, "#b4c1b6"); c.move_to(6, 232 + y0); c.line_to(0, 110 + y0); stroke(c, "#bccabf", 32); ell(c, 0, 102 + y0, 12, 16); fill(c, "#8b9a90")
    c.restore()
def under(c):
    c.rectangle(-300, -300, 1800, 2600); fill(c, "#04060a"); c.rectangle(-300, 1330, 1800, 900); fill(c, "#120d10"); c.rectangle(-300, -300, 1800, 560); fill(c, "#2a1a10")
    for i in range(10): c.rectangle(-100 + i * 140, -300, 18, 560); fill(c, "#170d07")
    c.rectangle(-300, 250, 1800, 26); fill(c, "#0d0704"); glow(c, 540, 1500, 900, "#5f86c0", .22, 1, .5)
def s_under(c, t):
    a = START["under"]; L = CUE["under"]; r = prog(t, L[1][1] - .2, .5); h = prog(t, L[3][1] - .2, .8); cam(c, lerp(1.0, 1.12, prog(t, a, 6)), 560, 820); under(c)
    c.save(); c.translate(0, 0); c.push_group(); c.save(); c.translate(670, 900 + 4 * math.sin(t * 17)); c.scale(.92, .92)  # curled up, face in her knees
    c.move_to(-360, 520); c.curve_to(-380, 160, -240, -40, 0, -60); c.curve_to(240, -40, 380, 160, 360, 520); c.close_path(); fill(c, "#d4d8ce"); 
    for i in range(6): c.move_to(-250 + i * 100, 60 + 18 * abs(i - 2.5)); c.curve_to(-270 + i * 106, 240, -280 + i * 112, 380, -300 + i * 120, 515); stroke(c, "#aab0a4", 8, .7)
    for s in (-1, 1): arm(c, [(s * 300, 180), (s * 260, 420), (s * 30, 330)], "#c4c9bd", 84, "#b4c1b6", 50, .7)
    ell(c, 0, -20, 180, 190); fill(c, "#070909")
    for i in range(11): x = -165 + i * 33; c.move_to(x * .8, -60); c.curve_to(x * 1.2, 160, x * 1.1, 300, x * 1.3, 500 + 20 * (i % 3)); c.set_line_cap(R); stroke(c, "#070909" if i % 2 else "#10151a", 40)
    if h > 0:
        for s in (-1, 1): glow(c, s * 44, 60, 60, "#dbe8ff", .6 * h); ell(c, s * 44, 60, 22, 17 * h); fill(c, "#f4f2e4"); ell(c, s * 44, 60, 9, 10 * h); fill(c, "#0c0705")
    c.restore(); c.pop_group_to_source(); c.paint_with_alpha(r)
    c.restore(); c.save(); c.translate(230, lerp(60, 330, prog(t, a + .1, .6))); c.rotate(math.pi); c.scale(.80, .80); c.rectangle(-50, 130, 100, 700); fill(c, "#64391c"); face(c, "boy", eyes=1.12, look=-14 * r, mouth="open" if r > .5 else "flat", brow=1.2); c.restore()
def s_afraid(c, t): a = START["afraid"]; cam(c, lerp(1.0, 1.16, prog(t, a, 6)), 540, 760); under(c); woman(c, 540, 760, 1.28, t, eyes=1.05, look=10 * math.sin(t * 2.3), tear=True)
def s_whisper(c, t):
    a = START["whisper"]; m = CUE["whisper"]; talk = any(p[3] and p[1] < t < p[2] for p in m); g = [p for p in m if p[3]][0][1]; f = prog(t, g - .5, .4); cam(c, lerp(1.0, 1.10, prog(t, a, 6)), 540, 780); under(c)
    woman(c, 690, 780, 1.12, t, eyes=1.1, look=-12 if t < m[-1][1] else 12, mouth="talk" if talk else "flat", finger=f); bust(c, "boy", 215, 930, .92, look=16, eyes=1.15, mouth="flat", brow=1.4)
    if f < 1: y = lerp(1180, 1700, f); arm(c, [(900, 1500 + y - 1180), (640, 1330 + y - 1180), (420, y + 20)], "#cfd3c9", 96, "#b4c1b6", 58, .7); hand(c, 400, y, 1., rot=-1.2, skin="#b4c1b6", line="#6c7d74", mode="fist")
def s_end(c, t):
    a = START["end"]; b = GO; amp = prog(t, b - .1, 1.6); s = prog(t, SIT, .9); e = prog(t, EYES, .2); z = lerp(1.0, 1.5, prog(t, b, 5))
    cam(c, z, 540, lerp(700, 640, amp)); wallroom(c); window(c, t, 150, 270, 780, 900, osc(t - b, .24 * amp) * (1 - .55 * e), sit=s, eyes=e, z=.90)
    for x, l in ((330, 1), (700, 0)):  # two heads at the sill, hiding
        if l: back(c, x, 1330, .60)
        else: c.save(); c.translate(x, 1330); c.scale(.62, .62); ell(c, 0, -10, 178, 214); fill(c, "#070909"); hairlong(c); c.restore()
    if e > 0: dark(c, .25 * e, "#12040a")
def s_card(c, t):
    grad(c, 0, H, [(0, "#05070d"), (.5, "#16213c"), (1, "#040305")]); glow(c, 540, 1120, 620, "#9db8e8", .35); swing(c, osc(t, .14), t=t, px=540, py=720, L=520)
    c.move_to(-40, 700); c.curve_to(300, 690, 700, 730, 1120, 690); c.line_to(1120, 738); c.curve_to(700, 762, 300, 736, -40, 760); c.close_path(); fill(c, "#04060c")
    for i in range(9): ell(c, 40 + i * 130, 752 + 14 * (i % 2), 46, 22, .5); fill(c, "#070b16")


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def creak(up=True):
    x = T(.75); f = (330 + 150 * x / .75) if up else (420 - 130 * x / .75); ph = 2 * np.pi * np.cumsum(f) / SR; g = .5 + .5 * np.sign(np.sin(2 * np.pi * (34 + 22 * x) * x))
    return audio_fx.reverb(band(np.sin(ph + 2.5 * np.sin(ph * .5)) * g + .25 * noise(x) * g, 250, 3200) * np.sin(np.pi * x / .75) ** .7 * .9, .8, .3, .15)
def sob(): x = T(1.1); f = 420 + 60 * np.sin(2 * np.pi * 5.5 * x) - 90 * x; return audio_fx.reverb(band(np.sin(2 * np.pi * np.cumsum(f) / SR) * .6 + noise(x) * .22, 300, 2600) * np.sin(np.pi * x / 1.1) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 4 * x)), 1.4, .5, .4)
if __name__ == "__main__":
    import numpy as np, audio_fx
    if sys.argv[1] == "--times": print({i: (round(START[i], 1), [(p[0], round(p[1], 1)) for p in CUE[i]]) for i in IDS}, END); sys.exit()
    if sys.argv[1] == "--stills": kit.stills(sys.argv[2], sys.argv[3:]); sys.exit()
    if sys.argv[1] == "--cover": kit.cover(sys.argv[2], START["afraid"] + 1.4, [("ख़ाली झूला", 1410, 190, "&H00FFFFFF&"), ("वो आ गया है", 1580, 180, "&H002828E6&")]); sys.exit()
    kit.captions([("इस झूले पर", 190), ("कोई नहीं बैठा…", 340)], {"झूला", "झूला…", "कोई", "सन्नाटा", "रुका", "रोने", "ख़ुद…", "डर", "फिर"},
        [("ख़ाली झूला", "Hook", 330, .15, ""), ("अब झूले पर", "Card", 490, .35, ""), ("कौन बैठा है?", "Card", 590, .35, ""), ("कमेंट में बताओ", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=2.5)
    ev = [(0, boom(), .4), (STOPW, boom(1.8, 40), .6), (CUE["window"][1][1], boom(1.8, 40), .8), (CUE["under"][1][1] - .1, sting(), .8), (CUE["whisper"][-1][1], boom(1.6, 40), .7), (SIT, boom(2.2, 36), .9), (EYES, sting(), 1.1), (END, boom(2.2, 36), 1.)]
    def run(a, b, g, t0=0., per=1.3):
        k = math.ceil((a - t0) / per)
        while t0 + k * per < b: ev.append((t0 + k * per, creak(k % 2 == 0), g)); k += 1
    run(0, START["baba"] + .3, .42); run(START["baba"] + .3, STOPW, .16); run(GO, END, .5, GO)
    s = CRY
    while s < CUE["whisper"][0][1]: ev.append((s, sob(), .26)); s += 1.7
    kit.mix(ev, START["afraid"], hushes=(CUE["wake"][1][2] + .2, GO), seed=35); sys.exit(kit.render(sys.argv[1]))
