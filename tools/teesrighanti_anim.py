#!/usr/bin/env python3
"""Animated flat-drawn reel "तीसरी घंटी" (original story).
usage: python3 tools/teesrighanti_anim.py <out.mp4> | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import *
IDS, START, CUE, END, TOTAL = kit.setup("teesrighanti", {"hook": .5, "dadi": .2, "one": .5, "two": .4, "three": .7, "peep": .3, "papa": .3, "floor": .5, "behind": .9, "last": 2.3})
DX, DY, DW, DH, FL = 290, 330, 500, 930, 1260  # the front door, the floor line
P1 = CUE["one"][1]; P2 = CUE["two"][0]; P3 = CUE["three"][-1]
RING1, RING2, RING3 = P1[1] + .05, P2[1] + .05, kit.q("three", 0, .50)
OPEN1 = kit.q("one", 2, .30); OPEN2 = P2[2] + .1; LEAVE = CUE["last"][-1][2] + .45


def hall(c, warm=1.): room(c, FL, "#101e28", "#1b3440", "#152a34", dado="#3a2430", boards="#33221a", trim="#0c1318"); glow(c, 540, 120, 1000, "#e8a860", .26 * warm)
def portrait(c, x, y, k, t=0., empty=False, swing=0.):
    """Dadi's photo with the garland people hang on the photo of someone who has died."""
    c.save(); c.translate(x, y); c.scale(k, k); rr(c, -226, -286, 452, 590, 14); fill(c, "#000000", .4); rr(c, -230, -300, 460, 590, 14); fill(c, "#5a3214"); rr(c, -206, -276, 412, 542, 8); fill(c, "#c08a3c"); c.rectangle(-188, -258, 376, 506); c.save(); c.clip()
    grad(c, -260, 250, [(0, "#8e8a76"), (1, "#5c5a4c")], -200, 200)
    if not empty: bust(c, "dadi", 0, -40, .78, t=t, mouth="flat")
    else: ell(c, 0, 10, 130, 190); fill(c, "#3f3e36", .55); c.move_to(-120, 250); c.curve_to(-60, 180, -80, 60, -20, -60); stroke(c, "#8fb3bd", 7, .5)
    c.restore(); c.save(); c.translate(0, -268); c.rotate(swing)
    for s in (-1, 1):
        for i in range(13): u = i / 12; ell(c, s * 205 * (1 - u) ** .7, 8 + 590 * u ** 1.35, 21, 21); fill(c, "#e98a1c" if i % 2 else "#f4b83a")
    c.restore(); c.restore()
def chime(c, t, ring):  # the bell box above the door
    u = t - ring; s = math.exp(-u * 2.2) if 0 <= u < 1.6 else 0; dx = 9 * s * math.sin(u * 75)
    c.save(); c.translate(540 + dx, 225); rr(c, -70, -48, 140, 96, 16); fill(c, "#e6dcc4"); rr(c, -70, 24, 140, 24, 10); fill(c, "#b9ad90")
    for i in range(4): rr(c, -44, -28 + i * 13, 88, 6, 3); fill(c, "#7d735c")
    for i in range(3):
        if s > .05:
            for d in (-1, 1): c.new_sub_path(); c.arc(0, 0, 110 + i * 34 + 24 * (1 - s), -.5 + (math.pi if d < 0 else 0), .5 + (math.pi if d < 0 else 0)); stroke(c, "#ffd24d", 9, s)
    c.restore()
def outside(c, t, x, y, w, h):
    grad(c, y, y + h, [(0, "#0c1c2a"), (.6, "#1d3a4c"), (1, "#132630")], x, x + w); glow(c, x + w * .5, y + 120, 460, "#9cc7dd", .38)
    c.set_line_cap(R)
    for i in range(34): u = (i * .377 + t * (1.5 + i % 3 * .2)) % 1; px = x + (i * 73.3) % w; c.move_to(px, y + u * h); c.line_to(px - 7, y + u * h + 44)
    stroke(c, "#bfe0ee", 3, .35); c.rectangle(x, y + h - 70, w, 70); fill(c, "#25363c")
def door(c, t, o=0., feet=False):
    c.rectangle(DX - 34, DY - 34, DW + 68, DH + 34); fill(c, "#120c09"); c.rectangle(DX - 26, DY - 26, DW + 52, DH + 26); fill(c, "#4a2c18")
    c.save(); c.rectangle(DX, DY, DW, DH); c.clip(); outside(c, t, DX, DY, DW, DH); c.restore()
    w = DW * math.cos(o * 1.36); sk = 70 * math.sin(o * 1.36)  # hinge on the right
    c.save(); poly(c, [(DX + DW, DY), (DX + DW - w, DY - sk * .5), (DX + DW - w, DY + DH + sk), (DX + DW, DY + DH)]); fill(c, "#7a4a28" if o < .05 else "#5d3820", keep=True); c.clip()
    c.translate(DX + DW, 0); c.scale(w / DW, 1); c.translate(-DW, 0)
    for yy, hh in ((60, 250), (360, 190), (600, 270)):
        for xx in (50, 270): rr(c, xx, DY + yy, 180, hh, 10); fill(c, "#5e3619"); rr(c, xx + 12, DY + yy + 12, 156, hh - 24, 8); fill(c, "#8a5630")
    ell(c, DW / 2, DY + 335, 22, 22); fill(c, "#d9a441"); ell(c, DW / 2, DY + 335, 12, 12); fill(c, "#0a0f14"); rr(c, 22, DY + 530, 24, 130, 10); fill(c, "#d9a441"); rr(c, 14, DY + 440, 110, 26, 10); fill(c, "#b98b3a"); c.restore()
    if o < .05:
        glow(c, 540, DY + DH, 330, "#9cc7dd", .55, 1, .10); c.rectangle(DX, DY + DH - 7, DW, 9); fill(c, "#bfe0ee")
        if feet:
            for s in (-1, 1): c.rectangle(540 + s * 62 - 34, DY + DH - 8, 68, 11); fill(c, "#05090c")
    rr(c, 330, FL + 28, 420, 92, 12); fill(c, "#6b2430"); rr(c, 346, FL + 40, 388, 68, 8); stroke(c, "#d98a5a", 5, .6)
def steps(c, n, k=1.):  # wet footprints coming in from the door
    for i in range(n): footprint(c, 540 + (-1) ** i * (34 + i * 6), FL + 70 + i * 88, (.62 + i * .13) * k, left=i % 2 == 0, a=.85, rot=math.pi)


def s_hook(c, t):
    h = CUE["hook"]; cam(c, lerp(1.0, 1.10, t / 4), 540, 700); hall(c); rings = [0., .75, 1.5]; cur = max([r for r in rings if r <= t] + [0.]); chime(c, t, cur); door(c, t, 0, feet=t > rings[2]); portrait(c, 940, 560, .34, t)
    for i, r in enumerate(rings):
        if t > r and t > 2.35: num(c, str(i + 1), 400 + i * 140, 520, 150, "#ffffff" if i < 2 else "#ff3b30", k=pop(t, max(r, 2.35 + i * .12)))
def s_dadi(c, t):
    a = START["dadi"]; m = CUE["dadi"]; two = kit.q("dadi", 1, .25); three = m[2][1]; talk = 1 if any(p[3] and p[1] < t < p[2] for p in m) else 0
    cam(c, lerp(1.0, 1.10, prog(t, a, 7)), 420, 780); room(c, 1480, "#2a1a14", "#5a3a22", "#432a1a", trim="#1e120c"); glow(c, 760, 520, 1000, "#ffb45a", .45)
    nani_side(c, t, 330, 740, 1.25, talk=talk); n = 3 if t > three else 2 if t > two else 1; k = pop(t, three if n == 3 else two if n == 2 else a, .2)
    arm(c, [(420, 1250), (720, 1300), (800, 1010)], "#2a7563", 96, "#9b6a44", 56, .8); x, y = 806, 960; c.save(); c.translate(x, y); c.scale(max(k, .6), max(k, .6)); c.set_line_cap(R)
    for i in range(n): dx = (i - (n - 1) / 2) * 44; c.move_to(dx * .7, -10); c.line_to(dx * 1.25, -128 + abs(dx) * .2); stroke(c, "#a9764e", 34)
    ell(c, 0, 0, 62, 58); fill(c, "#a9764e"); c.restore(); num(c, str(n) if t > two else "", x, 690, 190, "#ffffff" if n < 3 else "#ff3b30", k=k) if t > two else None
def s_one(c, t):
    a = START["one"]; o = prog(t, OPEN1, .45); cam(c, lerp(1.0, 1.08, prog(t, a, 7)), 540, 760); hall(c); chime(c, t, RING1); door(c, t, o, feet=False); portrait(c, 940, 560, .34, t)
    back(c, 540, lerp(1400, 1150, prog(t, RING1 + .4, 1.0)), lerp(.62, .70, prog(t, RING1, 1)))
    if RING1 < t < RING1 + 1.4: num(c, "1", 800, 225, 150, "#ffffff", k=pop(t, RING1))
def s_two(c, t):
    a = START["two"]; o = prog(t, OPEN2, .3); cam(c, lerp(1.10, 1.22, prog(t, a, 4)), 540, 820); hall(c); chime(c, t, RING2); door(c, t, o); portrait(c, 940, 560, .34, t); steps(c, 2 if o > .9 else 0)
    back(c, 500, 1150, .70)
    if t < RING2 + 1.3: num(c, "2", 800, 300, 150, "#ffffff", k=pop(t, RING2))
def s_three(c, t):
    r = max(t - RING3, 0); sh = 8 * math.exp(-r * 3) * math.sin(r * 60) if t > RING3 else 0; cam(c, lerp(1.0, 1.12, prog(t, RING3, 2)), 540, 800, sh); hall(c, .4); c.save(); c.translate(540, 400); c.scale(2.1, 2.1); c.translate(-540, -225); chime(c, t, RING3); c.restore()
    g = prog(t, RING3, .2); dark(c, .30 * g, "#4a0508"); bust(c, "boy", 540, 1010, 1.05, look=0, lookv=-12, eyes=1 + .22 * g, mouth="open" if g else "flat", brow=1.2)
    if g: num(c, "3", 880, 400, 260, "#ff3b30", k=pop(t, RING3))
def fish(c, t, k, talk=False, push=0.):
    c.rectangle(-300, -300, 1800, 2600); fill(c, "#030405"); c.save(); ell(c, 540, 740, 505, 505); c.clip(); outside(c, t, 0, 200, 1080, 1100); c.save(); c.translate(540 + 5 * math.sin(t * 38), 0); c.translate(0, push * 40)
    bust(c, "papa", 0, 700, k, w=.8, eyes=1.22, look=0, mouth="talk" if talk else "open", t=t, brow=1.5); c.restore()
    if push > 0:
        for s in (-1, 1): hand(c, 540 + s * 345, 930, 1.25 * push, rot=s * .18, skin="#8d5732", flip=-s)
    g = cairo.RadialGradient(540, 740, 300, 540, 740, 505); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, .92); c.set_source(g); c.paint(); c.restore(); ell(c, 540, 740, 508, 508); stroke(c, "#d9a441", 16); ell(c, 540, 740, 528, 528); stroke(c, "#5a3d14", 22)
def s_peep(c, t): a = START["peep"]; cam(c, 1, 540, 740); fish(c, t, lerp(.70, .86, prog(t, a, 4)))
def s_papa(c, t):
    m = CUE["papa"]; fish(c, t, 1.14, talk=any(p[3] and p[1] < t < p[2] for p in m), push=prog(t, START["papa"] + .2, .25))
def s_floor(c, t):
    a = START["floor"]; b = CUE["floor"][1][1]; n = int(clamp((t - b) / .42, 0, 7)); k = prog(t, b, 2.6); cam(c, lerp(1.25, 1.0, k), 540, 1400, dy=lerp(-500, -640, k)); hall(c, .7); c.rectangle(-300, 2300, 1800, 900); fill(c, "#0b0706"); door(c, t, 0, feet=True); steps(c, n)
def leg(c, x, y, k, skin, cloth, hem, wet=False):
    c.save(); c.translate(x, y); c.scale(k, k); ell(c, 0, 44, 110, 26); fill(c, "#000000", .45); c.rectangle(-48, -300, 96, 300); fill(c, skin); c.move_to(-50, -20); c.curve_to(-60, 30, -84, 50, -74, 62); c.line_to(76, 62); c.curve_to(84, 46, 58, 30, 48, -20); c.close_path(); fill(c, skin)
    for i in range(5): ell(c, -58 + i * 29, 54, 17, 17); fill(c, skin); ell(c, -58 + i * 29, 60, 9, 7); fill(c, "#e8d8c8" if not wet else "#4c5d55")
    c.restore()
def s_behind(c, t):
    """Low shot along the floor: his feet in front, hers right behind."""
    a = START["behind"]; b = kit.q("behind", 0, .52); p = prog(t, b, .35); cam(c, lerp(1.0, 1.12, prog(t, a, 3)), 540, 900); grad(c, -300, 760, [(0, "#060c10"), (1, "#152a34")]); grad(c, 760, 2300, [(0, "#3a271d"), (1, "#0b0706")]); c.rectangle(-300, 740, 1800, 24); fill(c, "#0c1318")
    for i in range(5): footprint(c, 800 - (i % 2) * 70, 800 + i * 34, .36 + i * .05, left=i % 2 == 0, a=.7)
    if p > 0:
        for s in (-1, 1): leg(c, 770 + s * 88, lerp(760, 985, p), .98, "#93a69a", None, None, wet=True)
        c.move_to(570, -300); c.line_to(980, -300); c.curve_to(990, 400, 1010, 600, 1000, lerp(600, 830, p)); c.curve_to(880, lerp(630, 872, p), 660, lerp(630, 872, p), 540, lerp(600, 830, p)); c.close_path(); fill(c, "#d8dcd2"); c.rectangle(540, lerp(590, 806, p), 466, 12); fill(c, "#1f6a58")
    for s in (-1, 1): c.save(); rr(c, 330 + s * 118 - 78, -300, 156, 1290, 20); fill(c, "#2b3d5c"); c.restore(); leg(c, 330 + s * 118, 1140, 1.18, "#a8703f", None, None)
    for s in (-1, 1): rr(c, 330 + s * 118 - 84, -300, 168, 1300, 20); fill(c, "#2b3d5c"); c.rectangle(330 + s * 118 - 84, 976, 168, 20); fill(c, "#1c2a42")
def s_last(c, t):
    a = START["last"]
    if t > LEAVE:
        k = prog(t, LEAVE, 2.4); cam(c, lerp(1.0, 1.18, k), 540, 760); hall(c, .8); portrait(c, 540, 740, 1.32, t, empty=True, swing=.05 * math.sin((t - LEAVE) * 5) * math.exp(-(t - LEAVE) * .5)); return
    g = CUE["last"][1]; n = prog(t, a + .25, 1.6); cam(c, lerp(1.0, 1.14, prog(t, a, 6)), 560, 780); room(c, 1500, "#070b0f", "#122530", "#0d1a22", trim="#05080a"); glow(c, 640, 700, 800, "#5f8f9f", .25)
    c.save(); c.translate(lerp(1500, 805, n), lerp(900, 800, n)); c.rotate(-.22); bust(c, "dadi", 0, 0, 1.06, ghost=True, eyes=1., look=-12, mouth="talk" if any(p[3] and p[1] < t < p[2] for p in CUE["last"]) else "smile" if n > .9 else "flat", t=t); c.restore()
    bust(c, "boy", 330, 870, 1.14, look=lerp(0, 18, n), eyes=1.2, mouth="flat" if n < .5 else "open", brow=1.4)
def s_card(c, t): grad(c, 0, H, [(0, "#050709"), (.5, "#10202a"), (1, "#040305")]); portrait(c, 540, 1040, .86, t, empty=True, swing=.03 * math.sin(t * 2))


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def ding(f=1.): x = T(1.5); return audio_fx.reverb((np.sin(2 * np.pi * 659 * f * x) * np.exp(-x / .35) + np.where(x > .38, np.sin(2 * np.pi * 523 * f * (x - .38)) * np.exp(-(x - .38) / .45), 0)) * .8, 1.2, .5, .2)
if __name__ == "__main__":
    import numpy as np, audio_fx
    if sys.argv[1] == "--times": print({i: (round(START[i], 1), [(p[0], round(p[1], 1)) for p in CUE[i]]) for i in IDS}, END); sys.exit()
    if sys.argv[1] == "--stills": kit.stills(sys.argv[2], sys.argv[3:]); sys.exit()
    if sys.argv[1] == "--cover": kit.cover(sys.argv[2], CUE["last"][1][1] + .9, [("तीसरी घंटी", 1410, 200, "&H00FFFFFF&"), ("मत खोलना", 1580, 190, "&H002828E6&")]); sys.exit()
    kit.captions([("तीसरी घंटी पर", 560), ("मत खोलना!", 720)], {"तीसरी", "तीसरी।", "मत", "दो", "अकेला", "पहली", "दूसरी", "पापा", "गीले", "पीछे…", "दादी", "अंदर"},
        [("तीसरी घंटी", "Hook", 330, .15, ""), ("आप होते तो", "Card", 480, .35, ""), ("दरवाज़ा खोलते?", "Card", 580, .35, ""), ("हाँ या ना? कमेंट करो", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=2.3)
    ev = [(0, ding(), .5), (.75, ding(), .5), (1.5, ding(.94), .5), (CUE["dadi"][2][1], boom(1.8, 40), .6), (RING1, ding(), .75), (OPEN1, cloth(.5), .5), (OPEN1, step(), .5), (RING2, ding(), .75), (OPEN2, step(), .6), (RING3, ding(.89), .95), (RING3, sting(), .5),
          (START["papa"] + .2, step(), 1.), (START["papa"] + .25, step(), .9), (kit.q("behind", 0, .52), boom(1.8, 40), .9), (START["last"] + .5, boom(2, 38), .7), (LEAVE, sting(), .9), (END, boom(2.2, 36), 1.)]
    for i in range(7): ev.append((CUE["floor"][1][1] + i * .42, step(), .55))
    x = T(6.); ev.append((START["peep"], band(noise(T(CUE["papa"][-1][2] - START["peep"])), 700, 6000), .05))
    kit.mix(ev, START["behind"], hushes=(RING3, kit.q("behind", 0, .52)), seed=33); sys.exit(kit.render(sys.argv[1]))
