#!/usr/bin/env python3
"""Animated flat-drawn reel "लौटते वक़्त मत गिनना" (original story: cremation ground at dusk; the walk back has one person too many).
usage: HS_SAVED=1 python3 tools/shamshaan_anim.py <out.mp4> | --times | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import *
CAST["boy"] = ("#a8703f", "#64391c", "#17100d", "#3d5a80", "#22364f")      # the narrator: blue shirt
CAST["safed"] = ("#a9a79c", "#5d5d55", "#0b0b0b", "#ece9df", "#bdb9aa")     # the extra one: white kurta
IDS, START, CUE, END, TOTAL = kit.setup("shamshaan", json.load(open(os.path.join(kit.HERE, "series/shamshaan/episodes.json"), encoding="utf-8"))["hold"])
P = lambda s, i: CUE[s][i][1]
Q = kit.q
def E(s, i): return CUE[s][i][2]
def talking(sc, t): return any(p[3] and p[1] < t < p[2] for p in CUE[sc])
CNT = CUE["count"][-1]                       # the phrase that holds the counting: one..twelve spread across it
SHOW = START["shadow"] + .2; LAMP = P("shadow", 1); STOP = START["turn"]; SPEAK = P("turn", 1) - .15
HOME = START["end"]; HCOUNT = P("end", 1); FIVE = P("end", 2) + .4


# ------------------------------------------------------------------ places
def hx(a, b, k): return "#%02x%02x%02x" % tuple(int(255 * v) for v in blend(a, b, k))
def sky(c, night=0., t=0.):
    grad(c, -300, 1000, [(0, hx("#241238", "#080b1c", night)), (.55, hx("#6a2a4a", "#14183a", night)), (1, hx("#e8702e", "#2a2448", night))])
    glow(c, 190, 980, 760, "#ff8a2a", .55 * (1 - .5 * night))
    for i in range(9): ell(c, (i * 241) % 1080, 140 + (i * 97) % 520, 3, 3); fill(c, "#ffffff", .35 + .3 * night)
def ground(c, road="#3a2b27"):
    grad(c, 990, 2300, [(0, "#241917"), (1, "#0b0707")])
    poly(c, [(450, 990), (630, 990), (1300, 1960), (-220, 1960)]); fill(c, road)
    poly(c, [(450, 990), (630, 990), (1300, 1960), (-220, 1960)]); stroke(c, "#14100f", 6, .6)
def pyre(c, x, y, k, t, a=1.):
    """Logs + flames, y = ground."""
    c.save(); c.translate(x, y); c.scale(k, k)
    glow(c, 0, -170, 620, "#ff8a2a", .55 * a); glow(c, 0, -170, 260, "#ffd27a", .4 * a)
    for i in range(6): rr(c, -190 + i * 6, -40 - i * 34, 380 - i * 12, 34, 8); fill(c, "#3b2416" if i % 2 else "#4b2e1c")
    for i in range(7):
        fx = -150 + i * 50; hgt = (230 + 110 * math.sin(t * 8 + i * 2.1)) * a; sw = 30 * math.sin(t * 6 + i)
        c.move_to(fx - 40, -200); c.curve_to(fx - 38, -200 - hgt * .5, fx + sw, -200 - hgt * .7, fx + sw * 1.4, -200 - hgt); c.curve_to(fx + 14, -200 - hgt * .6, fx + 46, -200 - hgt * .35, fx + 40, -200); c.close_path(); fill(c, "#ff7a1e" if i % 2 else "#ffb02e", .92)
    for i in range(10): u = (t * .6 + i / 10) % 1; ell(c, -140 + i * 31 + 36 * math.sin(t * 2.4 + i), -260 - 700 * u, 5, 5); fill(c, "#ffd27a", a * (1 - u))
    c.restore()
def gate(c, x, y, k, t=0.):
    """Cremation-ground gate: two brick pillars, an arch board, y = ground."""
    c.save(); c.translate(x, y); c.scale(k, k)
    for s in (-1, 1):
        c.rectangle(s * 300 - 62, -760, 124, 760); fill(c, "#7a3f2c"); c.rectangle(s * 300 - 76, -800, 152, 50); fill(c, "#5a2c1d")
        for j in range(8): c.move_to(s * 300 - 62, -700 + j * 90); c.line_to(s * 300 + 62, -700 + j * 90)
        stroke(c, "#3a1b12", 4, .6)
    rr(c, -300, -900, 600, 130, 14); fill(c, "#2a1810"); rr(c, -300, -900, 600, 130, 14); stroke(c, "#d9a441", 7)
    deva(c, "श्मशान घाट", 0, -800, 74, "#f0d9a0", "center")
    c.restore()
def lamp(c, x, y, k, t, a=1.):
    c.save(); c.translate(x, y); c.scale(k, k)
    c.rectangle(-9, -820, 18, 820); fill(c, "#161212"); c.move_to(0, -820); c.line_to(90, -840); stroke(c, "#161212", 14)
    fl = .9 + .1 * math.sin(t * 23) * math.sin(t * 3.1); glow(c, 90, -820, 520, "#ffd27a", .55 * a * fl); ell(c, 90, -818, 26, 16); fill(c, "#fff3c4", a)
    poly(c, [(70, -806), (110, -806), (330, 0), (-150, 0)]); fill(c, "#ffd27a", .10 * a * fl)
    c.restore()
def pos(i):
    """Screen place of person i in the column: nearest = 0, the one at the very front = 11. -> x, head y, scale, feet y"""
    d = i / 11; k = lerp(.66, .2, d); hy = lerp(1050, 690, d ** .85); x = 540 + (-1 if i % 2 else 1) * lerp(230, 46, d)
    return x, hy, k, hy + 1300 * k
def column(c, t, who_extra=True, shadows=True, shake=0., upto=12, walk=1.):
    """The line of people walking away from us along the road. Index 0 is the nearest, 11 the one at the very front (the extra)."""
    for i in range(upto - 1, -1, -1):
        x, hy, k, fy = pos(i); bob = walk * 9 * k / .4 * math.sin(t * 6.2 + i * 1.3); extra = (i == 11)
        if shadows and not extra: ell(c, x + 120 * k + 50, fy + 4, 300 * k, 26 * k + 4); fill(c, "#000000", .42)
        back(c, x + shake * math.sin(t * 40 + i), hy + bob, k, "safed" if extra else ("papa" if i % 3 == 0 else "boy" if i % 3 == 1 else "dadi"))
def tag(c, n, i, a=1., t=0.):
    x, hy, k, fy = pos(i)
    num(c, str(n), x, hy - 300 * k - 70, int(170 * lerp(1, .62, i / 11)), "#ffd24d" if n < 12 else "#ff3a3a", a, pop(t, 0, .22))
def road_scene(c, t, night=.6, lamp_a=1., cz=1.0, cy=1100):
    sky(c, night, t); ground(c); lamp(c, 380, 1230, .8, t, lamp_a); pyre(c, 150, 1010, .42, t, .9)


# ------------------------------------------------------------------ scenes
def s_hook(c, t):
    if t < 1.9:
        cam(c, lerp(1.0, 1.12, prog(t, 0, 1.9)), 540, 1000); sky(c, .2, t); ground(c, "#33251f"); pyre(c, 800, 1180, .8, t)
        for i in range(12): x = 140 + i * 72; y = 1420 + 14 * math.sin(t * 5 + i); back(c, x, y - 380 + (i % 3) * 14, .26, "papa" if i % 3 == 0 else "boy" if i % 3 == 1 else "dadi")
        return
    cam(c, lerp(1.0, 1.1, prog(t, 1.9, 1.5)), 540, 1000); sky(c, .45, t); ground(c); gate(c, 540, 1180, 1.05); pyre(c, 150, 1060, .5, t)
    for i in range(13): x = 70 + i * 78; y = 1340 + 16 * math.sin(t * 5 + i) + 22 * (i % 2); back(c, x, y - 350, .24, "safed" if i == 12 else "boy" if i % 2 else "papa")
    num(c, "13", 540, 640, 420, "#ff3a3a", 1., pop(t, 2.5, .3))
def s_rule(c, t):
    cam(c, lerp(1.0, 1.12, prog(t, START["rule"], 4)), 540, 900); sky(c, .5, t); ground(c); gate(c, 540, 1420, 1.2); pyre(c, 160, 1150, .5, t, .8)
    glow(c, 540, 1000, 700, "#ffb060", .12); bust(c, "guard", 540, 1000, 1.05, eyes=.9, look=-8, mouth="talk" if talking("rule", t) else "flat", t=t, brow=.5)
    if t > P("rule", 1) - .1: hand(c, 860, 1500, 1.2, rot=-.2, skin="#7d4b2d", line="#472712", mode="point")
def s_why(c, t):
    if t < P("why", 1) - .15:
        cam(c, lerp(1.0, 1.12, prog(t, START["why"], 2)), 540, 900); sky(c, .55, t); ground(c); pyre(c, 800, 1200, .6, t, .8); bust(c, "boy", 540, 940, 1.15, eyes=1.05, look=14, brow=.9, mouth="talk" if talking("why", t) else "flat", t=t); return
    u = prog(t, P("why", 1), 3); cam(c, lerp(1.15, 1.4, u), 560, 780); sky(c, .6, t); ground(c); gate(c, 540, 1500, 1.2); pyre(c, 150, 1200, .5, t, .8)
    bust(c, "guard", 540, 960, 1.15, eyes=.8, look=0, lookv=4, brow=.9, mouth="talk" if talking("why", t) else "flat", t=t); dark(c, .2 * u, "#04101e")
def s_walk(c, t):
    u = prog(t, START["walk"], 7); cam(c, lerp(1.0, 1.06, u), 540, 1200); road_scene(c, t, .7); column(c, t, upto=11); dark(c, .12, "#04101e")
def s_count(c, t):
    cam(c, 1.06, 540, 1200); road_scene(c, t, .75); column(c, t); a, b = CNT[1], CNT[2]
    # "ek, do, teen … gyaarah … baarah": the twelve numbers spread over the last phrase, the last two slow
    spans = [a + (b - a) * (.0 + .62 * j / 10) for j in range(11)] + [a + (b - a) * .8]
    n = sum(1 for x in spans if t >= x)
    if n:
        x, hy, k, fy = pos(n - 1); glow(c, x, hy - 40 * k, 150 + 120 * k, "#ffd24d" if n < 12 else "#ff2a1a", .55)
        num(c, str(n), 540, 520, 400, "#ffd24d" if n < 12 else "#ff3a3a", 1., pop(t, spans[n - 1], .2))
    dark(c, .1, "#04101e")
def s_shadow(c, t):
    u = prog(t, START["shadow"], 6); cam(c, lerp(1.2, 1.9, u), lerp(540, 540, u), lerp(1300, 1040, u)); road_scene(c, t, .8); column(c, t, walk=.6); dark(c, .15, "#04101e")
    k = prog(t, LAMP, .8);
    if k: glow(c, 540, 1040, 200, "#d8e6ff", .22 * k)
def s_turn(c, t):
    if t < SPEAK:
        u = prog(t, STOP, 2.2); cam(c, lerp(1.7, 2.3, u), 540, 980); road_scene(c, t, .9, .8); x, hy, k, fy = pos(11); back(c, x, hy, k, "safed"); dark(c, .35, "#030610"); return
    u = prog(t, SPEAK, 2.5); cam(c, lerp(1.3, 1.6, u), 540, 800); grad(c, -300, 2300, [(0, "#070914"), (1, "#020308")]); glow(c, 540, 820, 640, "#9ec8ff", .12)
    bust(c, "it", 540, 800, 1.2, eyes=1.0 * prog(t, SPEAK, .4), look=0, mouth="flat", t=t); dark(c, .1, "#000000")
def s_end(c, t):
    if t < FIVE:
        u = prog(t, HOME, 6); cam(c, lerp(1.0, 1.1, u), 540, 950); room(c, 1380); glow(c, 540, 800, 900, "#ffb060", .2)
        for i, who in enumerate(("papa", "maa", "girl", "boy")):
            x = 150 + i * 260; bust(c, who, x, 1010, .55, eyes=1.0, mouth="flat", t=t, look=-6)
            if t >= HCOUNT + i * .55: num(c, str(i + 1), x, 640, 210, "#ffd24d", 1., pop(t, HCOUNT + i * .55, .22))
        v = prog(t, HCOUNT + 2.5, 1.5); dark(c, .55 * v, "#02040a"); shade(c, 540, 1000, .55 * (.7 + .3 * v), "it", "#000000", .0 + .8 * v, lean=.1, t=t)
        return
    u = prog(t, FIVE, 2.5); cam(c, lerp(1.0, 1.25, u), 540, 900); room(c, 1380); dark(c, .65, "#02040a"); shade(c, 540, 980, .95, "it", "#000000", .95, lean=.08, t=t)
    glow(c, 540, 760, 400, "#ff2a1a", .25 * u); num(c, "5", 540, 520, 480, "#ff3a3a", prog(t, FIVE, .3), pop(t, FIVE, .3))
def s_card(c, t): cam(c, 1., 540, 900); sky(c, .9, t); ground(c); gate(c, 540, 1400, 1.1); pyre(c, 150, 1200, .45, t, .7); dark(c, .5, "#020610")


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def crackle(d): x = T(d); r = np.random.default_rng(9); out = np.zeros(len(x)); idx = r.integers(0, len(x) - 400, int(d * 26)); [out.__setitem__(slice(i, i + 300), out[i:i + 300] + r.standard_normal(300) * np.exp(-np.arange(300) / 40) * r.random()) for i in idx]; return band(out, 700, 7000) * .7 + band(noise(x), 80, 400) * .12
def wind(d): x = T(d); return band(noise(x), 300, 1400) * (.4 + .3 * np.sin(2 * np.pi * .23 * x) + .2 * np.sin(2 * np.pi * .61 * x)) * .5
def steps(d, gap=.62):
    out = np.zeros(int(d * SR)); r = np.random.default_rng(3)
    for j in range(int(d / gap)):
        s = step() * (.5 + .5 * r.random()); i = int(j * gap * SR); out[i:i + len(s)] += s[:max(len(out) - i, 0)]
    return out
if __name__ == "__main__":
    import audio_fx
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, END, TOTAL); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], 2.6, [("बारह गए…", 1420, 230, "&H00FFFFFF&"), ("तेरह लौटे", 1620, 220, "&H002828E6&")]); sys.exit()
    kit.captions([("बारह गए…", 190), ("तेरह लौटे?", 340)], {"बारह", "तेरह", "गिनना।", "गिन", "ग्यारह", "सफ़ेद", "परछाईं", "उसकी", "गिन", "पाँच।", "चार", "साथ"},
        [("शमशान", "Hook", 330, .15, ""), ("आज रात अपने घर में गिनना", "Card", 480, .35, ""), ("कितने निकले?", "Card", 580, .35, ""), ("कमेंट करो • गिनकर बताओ", "Card", 1510, .9, r"\c&H0030C8FF&"), ("देर रात लौटने वाले दोस्त को टैग करो", "Card", 1620, 1.1, r"\fs60")], hook_end=2.4)
    ev = [(0, crackle(START["walk"]), .5), (0, boom(1.6, 42), .5), (0, wind(TOTAL), .35), (START["walk"], steps(START["turn"] - START["walk"]), .6), (SHOW, sting(), .6), (STOP, boom(2.2, 38), .8),
          (SPEAK, boom(2.2, 36), .8), (HOME, wind(6), .3), (HCOUNT + 2.6, sting(), .7), (FIVE, boom(2.6, 34), .9), (END, boom(2., 38), .7)]
    kit.mix(ev, START["shadow"], hushes=(STOP, SPEAK, FIVE), seed=71); sys.exit(kit.render(a[0]))
