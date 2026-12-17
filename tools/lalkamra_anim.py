#!/usr/bin/env python3
"""Animated flat-drawn reel "लाल कमरा" (original story).
usage: HS_SAVED=1 python3 tools/lalkamra_anim.py <out.mp4> | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import *
IDS, START, CUE, END, TOTAL = kit.setup("lalkamra", json.load(open(os.path.join(kit.HERE, "series/lalkamra/episodes.json"), encoding="utf-8"))["hold"])
P = lambda s, i: CUE[s][i][1]
Q = kit.q
PUSH = P("push", 0) + .35; KNOCK = P("push", 2) + .15; BREAK = P("red", 0) + .25; IN = P("red", 1) - .1; RED = Q("red", 2, .45); TODAY = Q("today", 0, .62); EQ = Q("same", 1, .45); DIE = CUE["end"][-1][2] + .35
def talking(sc, t): return any(p[3] and p[1] < t < p[2] for p in CUE[sc])
def carton(c, x, y, w, h, col="#a97a48"):
    c.rectangle(x, y, w, h); fill(c, col); c.rectangle(x, y, w, h * .16); fill(c, blend(col, "#ffffff", .16)); c.rectangle(x + w * .42, y, w * .16, h); fill(c, "#d8c08a", .75); c.rectangle(x, y, w, h); stroke(c, "#4a3018", 5)
def wall(c, floor=1300):
    room(c, floor, "#1c2c3c", "#34506080"[:7], "#2a4152", dado="#22384a", boards="#3a2a20", trim="#131d28"); glow(c, 260, 620, 620, "#8fb6cf", .16)
def win(c, t, x=90, y=330, w=230, h=420):
    c.rectangle(x - 18, y - 18, w + 36, h + 36); fill(c, "#172430"); grad(c, y, y + h, [(0, "#16305a"), (1, "#4c7391")], x, x + w); ell(c, x + w * .66, y + 90, 34, 34); fill(c, "#f1f1dd"); glow(c, x + w * .66, y + 90, 130, "#dfe9ff", .5); c.rectangle(x + w / 2 - 6, y, 12, h); c.rectangle(x, y + h * .5 - 6, w, 12); fill(c, "#172430")
    for i in range(5): xx = x + (t * 60 + i * 61) % w; yy = y + (t * 620 + i * 133) % h; c.move_to(xx, yy); c.line_to(xx - 5, yy + 26)
    stroke(c, "#bcd6ea", 3, .4)
def almirah(c, x, y=470, w=430, h=860):
    c.rectangle(x - 12, y + h - 8, w + 24, 26); fill(c, "#000000", .35); rr(c, x, y, w, h, 12); fill(c, "#5b3219"); rr(c, x - 16, y - 34, w + 32, 50, 10); fill(c, "#74431f")
    for s in (0, 1): rr(c, x + 18 + s * (w / 2 - 6), y + 40, w / 2 - 30, h - 90, 8); fill(c, "#6b3c1c"); rr(c, x + 44 + s * (w / 2 - 6), y + 80, w / 2 - 82, h * .36, 6); stroke(c, "#3b1e0d", 7); rr(c, x + 44 + s * (w / 2 - 6), y + 80 + h * .44, w / 2 - 82, h * .34, 6); stroke(c, "#3b1e0d", 7)
    for s in (-1, 1): ell(c, x + w / 2 + s * 26, y + h * .48, 11, 11); fill(c, "#e0b04a")
def small(c, who, x, y, k, **kw):  # whole person, feet at y
    c.save(); c.translate(x, y); c.scale(k, k); c.translate(0, -980); cl = CAST[who][3]
    for s in (-1, 1): c.rectangle(s * 74 - 42, 620, 84, 330); fill(c, "#2a2f45" if who == "papa" else blend(CAST[who][0], "#000000", .15)); ell(c, s * 78, 958, 66, 28); fill(c, "#1a1210")
    c.save(); c.rectangle(-600, -600, 1200, 1300); c.clip(); body(c, who); c.restore()
    if who == "girl": c.move_to(-150, 420); c.line_to(150, 420); c.line_to(262, 760); c.line_to(-262, 760); c.close_path(); fill(c, cl); c.move_to(-262, 760); c.line_to(262, 760); stroke(c, CAST[who][4], 18)
    face(c, who, **kw); c.restore()
def braids(c, x, y, k):
    for s in (-1, 1):
        for i in range(4): ell(c, x + s * (150 + 7 * i) * k, y + (120 + i * 62) * k, 40 * k, 42 * k); fill(c, "#17100d")
        ell(c, x + s * 174 * k, y + 362 * k, 30 * k, 20 * k); fill(c, "#d21f2b")
def girl(c, x, y, k, **kw): braids(c, x, y, k) if not kw.get("ghost") else None; bust(c, "girl", x, y, k, **kw)
LV = [(1010, 2), (930, 3), (850, 4), (770, 5), (690, 6), (610, 7)]  # height marks: y, age
def redwall(c, t, floor=1330):
    grad(c, -300, floor, [(0, "#4a060b"), (.5, "#a3131b"), (1, "#6e0b12")]); grad(c, floor, 2300, [(0, "#3c0609"), (1, "#120203")]); c.rectangle(-300, floor - 22, 1800, 22); fill(c, "#2b0406")
    for i in range(9): x = -200 + i * 170; c.move_to(x, -300); c.curve_to(x + 14, 300, x - 12, 800, x + 6, floor); stroke(c, "#5e0a10", 4, .55)
    glow(c, 560, 260, 800, "#ff5a3c", .30)
def marks(c, t, n, names=0., x0=330, x1=640, hot=-1, date=0.):
    for i, (y, age) in enumerate(LV[:n]):
        col = "#fff2d0" if i != hot else "#ffd24d"; wob = 3 * math.sin(i * 2.1); c.set_line_cap(R); c.move_to(x0, y + wob); c.line_to(x1, y - wob); stroke(c, col, 9 if i != hot else 13)
        if names > i: deva(c, "परी", x1 + 34, y + 22, 64, col); num(c, str(age), x0 - 46, y, 54, col) if date <= 0 else None
    if date > 0 and n >= 6: num(c, "21", x1 + 66, LV[5][0] - 72, 58, "#ffd24d"); deva(c, "दिसंबर", x1 + 112, LV[5][0] - 52, 56, "#ffd24d")
def doll(c, x, y, k=1.):
    c.save(); c.translate(x, y); c.scale(k, k); c.set_line_cap(R)
    for s in (-1, 1): c.move_to(s * 20, 60); c.line_to(s * 60, 120); stroke(c, "#d9b48a", 20); c.move_to(s * 26, 0); c.line_to(s * 66, 44); stroke(c, "#d9b48a", 17)
    c.move_to(-26, -20); c.line_to(26, -20); c.line_to(58, 84); c.line_to(-58, 84); c.close_path(); fill(c, "#e9e0c8"); ell(c, 0, -62, 46, 48); fill(c, "#e2c09a"); ell(c, 0, -82, 50, 34); fill(c, "#2b1a12")
    for s in (-1, 1): ell(c, s * 17, -58, 8, 8); fill(c, "#120505")
    c.restore()

def s_hook(c, t):
    cam(c, lerp(1.0, 1.14, prog(t, 0, 5)), 540, 800); wall(c); win(c, t, 70, 420); carton(c, 770, 1010, 300, 290); carton(c, 820, 800, 220, 210, "#94683a"); m = P("hook", 1) if len(CUE["hook"]) > 1 else 0
    k = prog(t, .05, .35); girl(c, lerp(480, 520, k), lerp(900, 850, k), 1.28, eyes=1.1, look=8, lookv=-6, mouth="talk" if talking("hook", t) else "flat", t=t)
def s_new(c, t):
    a = START["new"]; m = P("new", 1); cam(c, lerp(1.22, 1.0, prog(t, a, 3)), 540, 850, lerp(60, -40, (t - a) / 6)); wall(c); win(c, t); almirah(c, 620)
    carton(c, 40, 1130, 240, 190); carton(c, 70, 970, 180, 160, "#94683a"); small(c, "papa", 380, 1420, .62, eyes=1, look=10 * math.sin(t * 1.4)); braids(c, 560, 1420 - 980 * .44, .44); small(c, "girl", 560, 1420, .44, eyes=1, look=14)
def s_point(c, t):
    a = START["point"]; cam(c, lerp(1.0, 1.12, prog(t, a, 4)), 620, 820); wall(c); almirah(c, 640, 400, 480, 930); girl(c, 290, 860, 1.05, eyes=1.1, look=16, mouth="talk" if talking("point", t) else "flat", t=t)
    k = prog(t, a + .5, .4)
    if k > 0: arm(c, [(420, 1260), (520, 1230), (lerp(440, 650, k), lerp(1300, 960, k))], "#8c4a9c", 92, "#b07a4a", 50, .6); hand(c, lerp(440, 662, k), lerp(1300, 946, k), .74, rot=.9, skin="#b07a4a", line="#6b4022", mode="point")
def s_push(c, t):
    a = START["push"]; k = prog(t, PUSH, 1.1)
    if t < KNOCK - .45:
        jig = 3 * math.sin(t * 60) * (0 < k < 1); cam(c, lerp(1.0, 1.08, prog(t, a, 4)), 500, 850); wall(c); c.rectangle(300, 440, 450, 880); fill(c, "#4d6b7e", .55); almirah(c, lerp(310, 790, k) + jig)
        if k < 1: bust(c, "papa", lerp(60, 520, k) - 60, 900, .95, eyes=.9, look=14, brow=.8)
        return
    cam(c, 1.1 + .05 * math.sin(t), 540, 800); grad(c, -300, 2300, [(0, "#3c5a6c"), (1, "#22384a")]); glow(c, 540, 800, 620, "#8fb6cf", .28)
    for i in range(3):
        b = KNOCK + .34 * i; u = (t - b) / .7
        if 0 < u < 1: ell(c, 560, 730, 90 + 330 * ease(u), 90 + 330 * ease(u)); stroke(c, "#dff1ff", 10 * (1 - u) + 1, .8 * (1 - u))
    h = max(math.exp(-((t - KNOCK - .34 * i) / .07) ** 2) for i in range(3)); arm(c, [(900, 1900), (760, 1300), (600, 860 - 60 * h)], "#3f6d8c", 170, "#8d5732", 110, .72); hand(c, 590, 800 - 64 * h, 1.7, skin="#8d5732", line="#532f18", mode="fist")
    if t > P("push", 3) if len(CUE["push"]) > 3 else 0: dark(c, .2 * prog(t, P("push", 3), .6))
HOLE = [(-60, -330), (70, -300), (170, -210), (150, -90), (230, 20), (170, 150), (190, 290), (40, 330), (-90, 300), (-210, 330), (-190, 160), (-250, 30), (-160, -110), (-190, -240)]
def s_red(c, t):
    if t < IN:
        u = prog(t, BREAK, .25); sh = 16 * math.exp(-(t - BREAK) * 6) * math.sin(t * 80) if t > BREAK else 0; cam(c, lerp(1.0, 1.16, prog(t, BREAK, 1.2)), 540, 800, sh, sh * .6); grad(c, -300, 2300, [(0, "#3c5a6c"), (1, "#22384a")])
        if u > 0:
            poly(c, [(540 + x * u * 1.25, 800 + y * u * 1.25) for x, y in HOLE]); fill(c, "#16242f"); poly(c, [(540 + x * u * 1.12, 800 + y * u * 1.12) for x, y in HOLE]); fill(c, "#b5161e"); glow(c, 540, 800, 560, "#ff4a36", .75 * u); rng = np.random.default_rng(3)
            for i in range(34): vx, vy = rng.normal(0, 520), rng.normal(-260, 420); d = t - BREAK; x, y = 540 + vx * d, 800 + vy * d + 1300 * d * d; s = 14 + rng.random() * 34; poly(c, [(x, y - s), (x + s, y), (x + s * .2, y + s), (x - s, y + s * .3)]); fill(c, "#587688" if i % 2 else "#8a4a32")
            for i in range(6): ell(c, 540 + 420 * math.cos(i * 1.05) * prog(t, BREAK, 1.4), 900 + 240 * math.sin(i * 1.05), 190, 120); fill(c, "#9fb3bd", .20 * (1 - prog(t, BREAK, 1.6)))
        return
    k = prog(t, RED, .18); cam(c, lerp(1.35, 1.0, prog(t, IN, 2.2)), 540, 850); redwall(c, t); doll(c, 820, 1370, 1.2); c.rectangle(470, -300, 8, 480); fill(c, "#1a0203"); ell(c, 474, 210, 30, 38); fill(c, "#ffd9a0"); glow(c, 474, 210, 420, "#ffb070", .6 * (.8 + .2 * math.sin(t * 13)))
    dark(c, .86 * (1 - k), "#050102")
    if k == 0: glow(c, 540, 800, 300, "#ff2a1c", .25)
def s_marks(c, t):
    a = START["marks"]; n = min(6, int(clamp((t - P("marks", 0) - .3) / .38, 0, 6))); cam(c, lerp(1.0, 1.12, prog(t, a, 5)), 500, 860); redwall(c, t); doll(c, 820, 1380, 1.2); marks(c, t, n)
    m = P("marks", 1)
    if t > m: shade(c, 470, 1010 + 10, .98, "girl", "#2b0305", .42 * prog(t, m, .6), t=t)
def s_name(c, t):
    a = START["name"]; n = Q("name", 0, .55); cam(c, lerp(1.35, 1.5, prog(t, a, 4)), 600, 860); redwall(c, t); marks(c, t, 6, names=clamp((t - n) / .16, 0, 6)); dark(c, .10)
def s_today(c, t):
    a = START["today"]; k = prog(t, a + .2, 1.4); cam(c, lerp(1.5, 1.75, k), 640, lerp(860, 600, k), -90 * k, lerp(0, 200, k)); redwall(c, t); d = prog(t, TODAY, .25); marks(c, t, 6, names=6, hot=5 if k > .6 else -1, date=d)
    if d > 0: glow(c, 760, 560, 330, "#ffd24d", .35 * d * (.8 + .2 * math.sin(t * 9)))
def s_same(c, t):
    a = START["same"]; cam(c, lerp(1.0, 1.22, prog(t, a, 4)), 500, 760); redwall(c, t); marks(c, t, 6, names=6, x0=200, x1=655, hot=5 if t > EQ else -1, date=1); y = 610 + 220 * .92
    girl(c, 470, y, .92, eyes=1.05, look=0, mouth="flat", t=t); k = prog(t, EQ - .3, .3); arm(c, [(1200, 900), (1020, 700), (lerp(1100, 640, k), 592)], "#3f6d8c", 120, "#8d5732", 72, .6)
    c.save(); c.translate(lerp(1100, 560, k), 590); rr(c, -110, -22, 250, 42, 20); fill(c, "#8d5732"); c.restore()
    if t > EQ: c.move_to(200, 610); c.line_to(655, 610); stroke(c, "#ffd24d", 10, .9)
def s_ask(c, t):
    a = START["ask"]; cam(c, lerp(1.0, 1.14, prog(t, a, 3.5)), 540, 760); redwall(c, t); bust(c, "papa", 540, 800, 1.36, eyes=1.15, look=-4, lookv=8, brow=1.5, mouth="flat"); dark(c, .12, "#2a0003")
    up = prog(t, Q("ask", 1, .15), .5) if len(CUE["ask"]) > 1 else 0
    if up: c.move_to(120, 300); c.line_to(960, 300); c.set_dash([26, 22]); stroke(c, "#fff2d0", 8, .55 * up); c.set_dash([]); num(c, "?", 540, 210, 150, "#ffd24d", k=up)
def s_end(c, t):
    a = START["end"]; f = P("end", 1); L = prog(t, f + .2, 3.0)
    if t < DIE:
        z = lerp(1.0, 1.42, prog(t, a, DIE - a)); cam(c, z, 540, 800); redwall(c, t); tw = .9 + .1 * math.sin(t * 31); girl(c, 540, 840, 1.36, eyes=1.12, look=0, mouth="talk" if talking("end", t) else "smile", t=t, brow=-.4); dark(c, lerp(.05, .55, L) * tw, "#0a0001")
        for s in (-1, 1): glow(c, 540 + s * 82, 858, 70, "#fff0c8", .35 * L)
        return
    u = t - DIE; cam(c, 1.05 + .03 * u, 540, 860); redwall(c, t); marks(c, t, 6, names=6, date=1, hot=5); shade(c, 470, 812, .92, "girl", "#1a0103", .62, t=t); doll(c, 820, 1380, 1.2); dark(c, .72 if .0 < u < .25 else .30 + .06 * math.sin(t * 17), "#080001")
    if u > 1.5: dark(c, prog(t, DIE + 1.5, .7))
def s_card(c, t): cam(c, 1., 540, 800); redwall(c, t); c.save(); c.translate(0, 260); marks(c, t, 6, names=6, date=1, hot=5); doll(c, 820, 1080, 1.1); c.restore(); dark(c, .52, "#0a0001")


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def scrape(d=1.1): x = T(d); return band(noise(x), 90, 900) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 23 * x))) * np.sin(np.pi * x / d) ** .5 * .9
def knock(): x = T(.4); return audio_fx.reverb((np.sin(2 * np.pi * 150 * x) + .6 * np.sin(2 * np.pi * 232 * x)) * np.exp(-x / .05) * 1.2, .9, .3, .35)[:int(.9 * SR)]
def crash(): x = T(1.4); return band(noise(x), 80, 5200) * np.exp(-x / .22) * 1.5 + boom(1.4, 48) * 1.1
def chalk(): x = T(.22); return band(noise(x), 1800, 6000) * np.sin(np.pi * x / .22) * .6
def box(): x = T(3.2); return audio_fx.reverb(sum(np.sin(2 * np.pi * f * np.clip(x - .42 * i, 0, None)) * np.exp(-np.clip(x - .42 * i, 0, None) / .35) * (x > .42 * i) for i, f in enumerate((1174, 1396, 1318, 1174, 1108, 1174))) * .35, 2, .7, .4)[:int(4 * SR)]
if __name__ == "__main__":
    import audio_fx
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, END); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], P("end", 1) + .6, [("लाल", 1420, 230, "&H002828E6&"), ("कमरा", 1620, 220, "&H00FFFFFF&")]); sys.exit()
    kit.captions([("मेरा लाल कमरा", 190), ("कहाँ है?", 340)], {"लाल", "लाल।", "अलमारी", "खोखली", "लाइनें", "नाम", "आज", "तारीख़", "बराबर।", "क्यों"},
        [("लाल कमरा", "Hook", 330, .15, ""), ("बेटी को क्या", "Card", 480, .35, ""), ("पहले से पता था?", "Card", 580, .35, ""), ("कमेंट में बताओ", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=2.5)
    ev = [(0, boom(1.6, 42), .5), (PUSH, scrape(), .9)] + [(KNOCK + .34 * i, knock(), 1.) for i in range(3)] + [(BREAK, crash(), .9), (RED, boom(2.2, 38), .9), (START["marks"], box(), .5)]
    ev += [(P("marks", 0) + .3 + .38 * i, chalk(), .8) for i in range(6)] + [(Q("name", 0, .55) + .16 * i, chalk(), .6) for i in range(6)] + [(TODAY, boom(2.4, 36), 1.), (EQ, boom(1.8, 42), .9), (P("end", 0), box(), .45), (DIE, sting(), 1.), (DIE, boom(2.4, 34), 1.), (END, boom(2., 38), .7)]
    kit.mix(ev, START["same"], hushes=(BREAK, TODAY, P("end", 1)), seed=51); sys.exit(kit.render(a[0]))
