#!/usr/bin/env python3
"""Animated flat-drawn reel "खुली गाड़ी" (original story).
usage: HS_SAVED=1 python3 tools/khuligaadi_anim.py <out.mp4> | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
from cast import *
IDS, START, CUE, END, TOTAL = kit.setup("khuligaadi", json.load(open(os.path.join(kit.HERE, "series/khuligaadi/episodes.json"), encoding="utf-8"))["hold"])
P = lambda s, i: CUE[s][i][1]
Q = kit.q
MSG = CUE["phone"][-1][1] - .1; LOCK = P("run", 1) + .2; GO = P("run", 2); EYES = P("man", 0) + .35; POINT = P("end", 0) + .25; SHE = Q("end", 1, .42); OPEN = CUE["end"][-1][2] + .55
def talking(sc, t): return any(p[3] and p[1] < t < p[2] for p in CUE[sc])
def pine(c, x, y, h, col):
    for i in range(4): w = h * (.16 + .09 * i); yy = y - h + i * h * .20; poly(c, [(x, yy), (x + w, yy + h * .36), (x - w, yy + h * .36)]); fill(c, col)
    c.rectangle(x - h * .03, y - h * .1, h * .06, h * .12); fill(c, col)
def forest(c, t, hor=760, v=0.):
    grad(c, -300, hor + 20, [(0, "#070d1c"), (.7, "#142540"), (1, "#27435c")]); ell(c, 850, 190, 62, 62); fill(c, "#e9ecd8"); glow(c, 850, 190, 330, "#bfd2ee", .45)
    for i in range(16): pine(c, -160 + i * 92, hor + 12, 230 + 70 * ((i * 7) % 4) / 3, "#0f2033")
    for i in range(5): ell(c, (i * 330 + t * 14) % 1700 - 300, hor - 20 + 22 * (i % 2), 330, 52); fill(c, "#9fb9cc", .13)
def road(c, t, hor=760, v=0.):
    grad(c, hor, 2300, [(0, "#16221f"), (1, "#060a0a")]); poly(c, [(500, hor), (580, hor), (1500, 2100), (-420, 2100)]); fill(c, "#20262b"); poly(c, [(506, hor), (511, hor), (-330, 2100), (-420, 2100)]); fill(c, "#c9c2a0", .5); poly(c, [(569, hor), (574, hor), (1500, 2100), (1410, 2100)]); fill(c, "#c9c2a0", .5)
    for i in range(9):
        z = ((i / 9 + t * v * .5) % 1.) ** 2.4; z2 = min(1.15, z * 1.28 + .004); y, y2 = hor + 1340 * z, hor + 1340 * z2; poly(c, [(540 - 3 - 18 * z, y), (540 + 3 + 18 * z, y), (540 + 3 + 18 * z2, y2), (540 - 3 - 18 * z2, y2)]); fill(c, "#d9d2b0", .75)
    for i in range(12):  # roadside pines, coming closer
        z = ((i // 2 / 6 + t * v * .35) % 1.) ** 2.2 + .03; s = -1 if i % 2 else 1; pine(c, 540 + s * (130 + 1250 * z), hor + 40 + 900 * z, 260 + 1500 * z, blend("#0e1c2a", "#03070a", clamp(z * 2.4)))
def beams(c, y=1500, a=.5):
    for s in (-1, 1): c.move_to(540 + s * 250, y + 400); c.line_to(540 + s * 30, 800); c.line_to(540 + s * 330, 800); c.close_path(); fill(c, "#ffe9b0", .10 * a)
    glow(c, 540, 1180, 640, "#ffe6a8", .42 * a, 1, .5)
def car_back(c, x, y, k, t, door=1., lamp=1., col="#8c2f2a"):
    """Rear of a small car, y = road line. door = driver's door (right) open."""
    c.save(); c.translate(x, y); c.scale(k, k); ell(c, 0, 8, 330, 34); fill(c, "#000000", .5)
    if door > 0: poly(c, [(232, -300), (232 + 190 * door, -262), (232 + 200 * door, -70), (238, -60)]); fill(c, blend(col, "#000000", .25)); poly(c, [(240, -292), (232 + 176 * door, -256), (232 + 180 * door, -188), (242, -190)]); fill(c, "#20313c")
    for s in (-1, 1): rr(c, s * 200 - 44, -70, 88, 84, 18); fill(c, "#0a0a0c")
    c.move_to(-186, -250); c.curve_to(-170, -400, -140, -430, -90, -436); c.line_to(90, -436); c.curve_to(140, -430, 170, -400, 186, -250); c.close_path(); fill(c, blend(col, "#000000", .12)); rr(c, -256, -268, 512, 220, 46); fill(c, col); rr(c, -256, -120, 512, 72, 26); fill(c, blend(col, "#000000", .35))
    c.move_to(-156, -262); c.curve_to(-142, -372, -124, -404, -84, -408); c.line_to(84, -408); c.curve_to(124, -404, 142, -372, 156, -262); c.close_path(); fill(c, blend("#13202a", "#ffcf85", .62 * lamp))
    for s in (-1, 1): rr(c, s * 74 - 38, -336, 76, 80, 22); fill(c, "#2a1c16")  # head rests
    for s in (-1, 1): rr(c, s * 206 - 34, -232, 68, 70, 14); fill(c, "#ff3a26"); glow(c, s * 206, -198, 190, "#ff3a26", .55 + .08 * math.sin(t * 9))
    rr(c, -74, -176, 148, 46, 8); fill(c, "#e8e2c8"); [(rr(c, -56 + i * 23, -162, 15, 20, 3), fill(c, "#4a463c")) for i in range(5)]; c.rectangle(-84, -446, 168, 10); fill(c, "#000000", .3)
    for i in range(4): u = (t * .7 + i / 4) % 1; ell(c, -170 - 60 * u, -36 - 130 * u, 18 + 60 * u, 14 + 40 * u); fill(c, "#c9d3d8", .28 * (1 - u))
    c.restore()
def dash(c, t, wheel=True, jig=0.):
    c.move_to(-300, 1480); c.curve_to(100, 1330, 900, 1330, 1400, 1480); c.line_to(1400, 2300); c.line_to(-300, 2300); c.close_path(); fill(c, "#0d1115")
    if wheel: c.save(); c.translate(790, 1780); c.rotate(.05 * math.sin(t * 1.3)); ell(c, 0, 0, 330, 300); stroke(c, "#1d242b", 54); ell(c, 0, 0, 90, 80); fill(c, "#1d242b"); c.move_to(-300, 0); c.line_to(300, 0); stroke(c, "#1d242b", 46); c.restore()
def pillars(c):
    for s in (-1, 1): poly(c, [(540 + s * 470, -300), (540 + s * 760, -300), (540 + s * 760, 1700), (540 + s * 600, 1700)]); fill(c, "#0a0d11")
    c.rectangle(-300, -300, 1800, 340); fill(c, "#0a0d11")
def cabin(c, t, v=1., night_=1.):
    """Inside the car, looking back at the front seats."""
    grad(c, -300, 2300, [(0, "#0b1017"), (1, "#141a20")]); rr(c, 170, 330, 740, 430, 80); fill(c, "#05080c"); c.save(); rr(c, 186, 346, 708, 398, 70); c.clip(); grad(c, 346, 760, [(0, "#0c1830"), (1, "#274058")], 100, 1000)
    for i in range(7): u = (t * v * .9 + i / 7) % 1; s = -1 if i % 2 else 1; pine(c, 540 + s * (330 - 300 * u), 740 - 60 * u, 420 * (1 - u) + 60, "#081320")
    c.restore()
    for s in (-1, 1): poly(c, [(540 + s * 640, 250), (540 + s * 480, 330), (540 + s * 500, 900), (540 + s * 700, 980)]); fill(c, "#1b3145"); u = (t * v * 1.6 + (s > 0) * .5) % 1; glow(c, 540 + s * 580, 600, 260, "#9cc0de", .22 * (1 - abs(2 * u - 1)))
def seat(c, x, col="#33271f"):
    rr(c, x - 190, 700, 380, 1500, 90); fill(c, col); rr(c, x - 120, 470, 240, 260, 76); fill(c, blend(col, "#ffffff", .06)); rr(c, x - 150, 800, 300, 900, 60); stroke(c, "#000000", 6, .35)
def phone(c, x, y, k, rot, t, lines, on=1.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); rr(c, -190, -370, 380, 740, 54); fill(c, "#0c0d10"); rr(c, -170, -348, 340, 696, 40); fill(c, blend("#14181d", "#e9efe6", on))
    if on > .5:
        c.save(); rr(c, -170, -348, 340, 696, 40); c.clip(); c.rectangle(-170, -348, 340, 92); fill(c, "#1f6f5c"); deva(c, "अनजान नंबर", 0, -288, 36, "#ffffff", "center"); c.restore(); rr(c, -146, -150, 292, 74 + 66 * len(lines), 26); fill(c, "#ffffff")
        for i, s in enumerate(lines): deva(c, s, 0, -86 + i * 66, 48, "#b3141c", "center")
    c.restore(); glow(c, x, y, 620 * k, "#cfeee0", .35 * on)
def rearview(c, t, inside):
    c.rectangle(520, -300, 40, 640); fill(c, "#0a0d11"); c.save(); rr(c, 40, 330, 1000, 560, 130); fill(c, "#05070a"); rr(c, 66, 356, 948, 508, 110); c.clip(); inside(); c.restore(); rr(c, 66, 356, 948, 508, 110); stroke(c, "#2b333b", 8); c.move_to(140, 420); c.line_to(330, 390); stroke(c, "#ffffff", 10, .14)

def s_hook(c, t):
    z = prog(t, 0, 4.4); cam(c, lerp(1.0, 1.22, z), 540, 1000, 4 * math.sin(t * 9), 3 * math.sin(t * 13)); v = .9 * (1 - prog(t, 1.2, 1.6)); forest(c, t); tt = min(t, 1.2) * .9 + max(0, t - 1.2) * .1; road(c, tt, v=1.); beams(c); car_back(c, 560, lerp(985, 1130, z), lerp(.50, .98, z), t, 1., .9 + .1 * math.sin(t * 21)); pillars(c); dash(c, t)
def s_open(c, t):
    a = START["open"]; m = P("open", 1) - .05; n = P("open", 2) - .1
    if t < m: cam(c, 1.9, 420, 1020, 60, -120); forest(c, t); road(c, 0); car_back(c, 560, 1130, .98, t, 1.); return
    if t < n: cam(c, lerp(1.5, 1.7, prog(t, m, 2)), 800, 980, -240, -60); forest(c, t); road(c, 0); beams(c); sw = 1 + .06 * math.sin(t * 2.2); car_back(c, 560, 1130, .98, t, sw); return
    cam(c, lerp(1.0, 1.12, prog(t, n, 3)), 540, 900); cabin(c, t, 0); seat(c, 270); seat(c, 810); glow(c, 540, 120, 800, "#ffd79a", .50); rr(c, 480, 60, 120, 50, 20); fill(c, "#fff0cf"); dash(c, t, False); c.save(); c.translate(820, 1000); c.rotate(.35); c.set_line_cap(R); c.move_to(0, -380); c.line_to(0, 120); stroke(c, "#5b5f63", 26); rr(c, -34, 110, 68, 80, 14); fill(c, "#b9bec2"); c.restore()  # hanging belt
def s_call(c, t):
    a = START["call"]; cam(c, lerp(1.0, 1.16, prog(t, a, 6)), 540, 820); forest(c, t); road(c, 0); glow(c, 540, 1500, 900, "#ffe6a8", .22); car_back(c, 250, 1120, .70, t, 1.); back(c, 700, 1010, 1.02, "boy"); m = P("call", 1); k = prog(t, m, .4)
    for i in range(3):
        u = (t - m - .22 * i) / 1.1
        if 0 < u < 1: c.new_sub_path(); c.arc(700, 900, 220 + 620 * u, math.pi * 1.16, math.pi * 1.84); stroke(c, "#dff1ff", 9 * (1 - u) + 1, .5 * (1 - u))
    if t > P("call", 2):
        e = prog(t, P("call", 2) + .6, .5) * (0 if int(t * 1.1) % 4 == 3 and t % .9 < .1 else 1)
        for s in (-1, 1): glow(c, 170 + s * 19, 560, 60, "#f7e7a0", .7 * e); ell(c, 170 + s * 19, 560, 6, 8); fill(c, "#fff6c8", e)
def s_phone(c, t):
    a = START["phone"]; on = prog(t, a + .7, .2); cam(c, lerp(1.0, 1.18, prog(t, a, 6)), 540, 860); grad(c, -300, 2300, [(0, "#1a1511"), (1, "#3a2b20")])
    for i in range(6): rr(c, -80 + i * 206, -200, 190, 2500, 60); fill(c, "#3f2e22"); rr(c, -80 + i * 206, -200, 190, 2500, 60); stroke(c, "#1a110c", 8, .6)
    glow(c, 540, 820, 900, "#cfeee0", .12 * on); L = ["अपनी गाड़ी", "से मत", "उतरना।"]; n = 3 if t > MSG else 0; phone(c, 540, 830, 1.36, -.10 + .01 * math.sin(t * 40) * (a + .7 < t < a + 1.1), t, L[:n], on)
def s_run(c, t):
    a = START["run"]; n = P("run", 1) - .05
    if t < n: cam(c, 1.1, 540, 820, 14 * math.sin(t * 17), 10 * abs(math.sin(t * 17))); forest(c, t * 9); road(c, t, v=1.6); car_front(c, t); return
    if t < GO - .05:
        cam(c, lerp(1.15, 1.3, prog(t, n, 1.2)), 540, 820); grad(c, -300, 2300, [(0, "#2a2f35"), (1, "#12161a")]); rr(c, 240, 470, 600, 640, 60); fill(c, "#1a1f24"); k = prog(t, LOCK, .09); rr(c, 470, lerp(560, 700, k), 140, 300, 40); fill(c, "#d9dde0"); rr(c, 440, 820, 200, 60, 20); fill(c, "#0a0c0e"); h = lerp(-260, 10, prog(t, LOCK - .3, .3)); arm(c, [(1180, 1500 + h), (900, 1060 + h), (560, 640 + h)], "#c98a1e", 150, "#a8703f", 100, .7); hand(c, 545, 600 + h + 60 * k, 1.5, rot=-.6)
        if k > .5: glow(c, 540, 980, 200, "#ff3a26", .8); ell(c, 540, 980, 16, 16); fill(c, "#ff5a46")
        return
    cam(c, 1.08, 540, 900, 8 * math.sin(t * 19), 6 * math.sin(t * 23)); forest(c, t); road(c, t, v=1.5); beams(c, a=.9); pillars(c); dash(c, t)
def car_front(c, t): back(c, 540, 900 + 18 * abs(math.sin(t * 9)), .92, "boy"); rr(c, 140, 1270, 800, 700, 90); fill(c, "#27465c"); c.rectangle(140, 1330, 800, 18); fill(c, "#6f93a8", .6); glow(c, 220, 1440, 200, "#ffe6a8", .7); glow(c, 860, 1440, 200, "#ffe6a8", .7)
def s_breath(c, t):
    a = START["breath"]; m = Q("breath", 0, .46); cam(c, lerp(1.0, 1.22, prog(t, a, 4)), 540, 610); grad(c, -300, 2300, [(0, "#0a0f15"), (1, "#1c2630")])
    def ins():
        grad(c, 300, 900, [(0, "#0b1219"), (1, "#05080b")], 0, 1100); rr(c, 140, 560, 800, 400, 60); fill(c, "#241a15"); rr(c, 320, 380, 440, 130, 30); fill(c, "#1a2c3d"); u = (t * 1.2) % 1; glow(c, 1000 - 900 * u, 470, 240, "#9cc0de", .25)
        b = max(0, math.sin((t - m) * 2.6)) if t > m else 0; glow(c, 540, 800, 420, "#cfe2ee", .45 * b, 1.1, .5)
    rearview(c, t, ins); bust(c, "boy", 540, 1480, 1.15, eyes=1.15, look=0, lookv=-12 if t > m else 4, brow=1.2)
def s_man(c, t):
    a = START["man"]; k = prog(t, EYES, .25); sh = 9 * math.exp(-(t - EYES) * 4) * math.sin(t * 70) if t > EYES else 0; cam(c, lerp(1.35, 1.6, prog(t, a, 5)), 540, 610, sh, 160)
    def ins(): grad(c, 300, 900, [(0, "#0b1219"), (1, "#05080b")], 0, 1100); tr = 4 * math.sin(t * 47); bust(c, "papa", 540 + tr, lerp(1060, 700, k), .82, eyes=1.2 * k, look=6 * math.sin(t * 5), brow=1.8, mouth="flat"); rr(c, 60, 820, 960, 200, 40); fill(c, "#241a15"); u = (t * 1.2) % 1; glow(c, 1000 - 900 * u, 470, 300, "#9cc0de", .25)
    grad(c, -300, 2300, [(0, "#0a0f15"), (1, "#1c2630")]); rearview(c, t, ins)
def s_say(c, t):
    a = START["say"]; cam(c, lerp(1.0, 1.16, prog(t, a, 6)), 540, 800, 3 * math.sin(t * 11), 2 * math.sin(t * 17)); cabin(c, t); dark(c, .3); tr = 4 * math.sin(t * 43); bust(c, "papa", 540 + tr, 800, 1.42, eyes=1.2, look=8 * math.sin(t * 2.2), brow=1.8, mouth="talk" if talking("say", t) else "flat", t=t)
    if t < Q("say", 1, .9): hand(c, 560 + tr, 1290, 1.15, skin="#8d5732", line="#532f18", mode="point", flip=-1) if False else None
    for i in range(5): u = (t * .5 + i * .21) % 1; ell(c, 540 + (-1) ** i * (96 + 20 * i), 640 + 330 * u, 7, 12); fill(c, "#bfe0ef", .8 * (1 - u))
def s_why(c, t):
    a = START["why"]; cam(c, lerp(1.05, 1.2, prog(t, a, 2.6)), 540, 800, 3 * math.sin(t * 11)); cabin(c, t); bust(c, "boy", 540, 830, 1.4, eyes=1.1, look=0, lookv=-12, brow=1.4, mouth="flat"); c.save(); c.translate(540, 1900); ell(c, 0, 0, 420, 380); stroke(c, "#141a20", 60); c.restore(); dark(c, .10)
def woman(c, x, y, k, t, e): shade(c, x, y, k * 1.04, "it", "#000000", .35); bust(c, "it", x, y, k, eyes=e, look=0, mouth="smile" if e > .6 else None, t=t)
def s_end(c, t):
    a = START["end"]; pan = prog(t, SHE - .35, 1.1); cam(c, lerp(1.0, 1.1, prog(t, a, 3)) + .26 * prog(t, OPEN, .5), 540, 800, lerp(120, -330, pan) + (12 * math.exp(-(t - OPEN) * 4) * math.sin(t * 70) if t > OPEN else 0), 0); cabin(c, t); seat(c, 230); seat(c, 880); fl = .5 + .5 * (math.sin(t * 23) * math.sin(t * 7.1) > 0)
    woman(c, 880, 900, 1.16, t, 1.25 * prog(t, OPEN, .08)); bust(c, "boy", 230, 900, 1.12, eyes=1.15, look=lerp(0, 18, prog(t, SHE - .5, .4)), brow=1.6, mouth="open" if t > SHE else "flat"); k = prog(t, POINT, .4)
    if k > 0: arm(c, [(-60, 2100), (260, 1700), (lerp(200, 560, k), lerp(1900, 1250, k))], "#3f6d8c", 130, "#8d5732", 84, .7); hand(c, lerp(200, 575, k), lerp(1900, 1235, k), 1.16, rot=.75 + .03 * math.sin(t * 40), skin="#8d5732", line="#532f18", mode="point")
    dark(c, .10 if t > OPEN else lerp(.18, .46, pan) * (1 if fl > .6 else 1.2)); g = prog(t, OPEN, .1)
    if g: glow(c, 880, 900, 620, "#d7e6c8", .22 * g)
    if t > OPEN + 1.7: dark(c, prog(t, OPEN + 1.7, .5))
def s_card(c, t): cam(c, 1., 540, 800, 0, 150); forest(c, t); road(c, t, v=.9); car_back(c, 540, 1120, .74, t, 0., .9, "#27465c"); ell(c, 540 - 42, 1120 - 226, 15, 21); fill(c, "#0b0908"); ell(c, 540 + 44, 1120 - 226, 15, 23); fill(c, "#0b0908"); rr(c, 540 + 22, 1120 - 226, 44, 34, 8); fill(c, "#0b0908"); dark(c, .40, "#03060a")


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def engine(d, f=52, a=1.): x = T(d); return (np.sin(2 * np.pi * f * x + 2 * np.sin(2 * np.pi * 7 * x)) + .5 * np.sin(2 * np.pi * 2.02 * f * x) + .3 * band(noise(x), 60, 500)) * .35 * a * np.clip(np.minimum(x, d - x) * 4, 0, 1)
def chime(): x = T(.5); return np.sin(2 * np.pi * 880 * x) * np.exp(-x / .10) * .5
def ping(): x = T(.9); return audio_fx.reverb((np.sin(2 * np.pi * 1318 * x) + np.sin(2 * np.pi * 1760 * x) * (x > .12)) * np.exp(-x / .14) * .6, 1, .4, .3)[:int(1.2 * SR)]
def lock(): x = T(.25); return band(noise(x), 300, 3000) * np.exp(-x / .015) * 1.6 + np.sin(2 * np.pi * 120 * x) * np.exp(-x / .03)
def breath(): x = T(1.5); return band(noise(x), 700, 3200) * (np.sin(np.pi * np.clip(x / .65, 0, 1)) ** 2 * .8 + np.sin(np.pi * np.clip((x - .75) / .7, 0, 1)) ** 2 * .55)
if __name__ == "__main__":
    import audio_fx
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, END); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], 3.4, [("गाड़ी", 250, 220, "&H00FFFFFF&"), ("मत रोकना", 440, 200, "&H002828E6&")]); sys.exit()
    kit.captions([("रात के एक बजे…", 190), ("खाली गाड़ी!", 340)], {"गाड़ी", "खुला।", "कोई", "नहीं।", "जवाब", "मैसेज", "लॉक", "साँस", "आदमी", "छुपा", "क्यों?", "भागकर"},
        [("खुली गाड़ी", "Hook", 330, .15, ""), ("आप होते तो", "Card", 480, .35, ""), ("गाड़ी रोकते?", "Card", 580, .35, ""), ("हाँ या ना? कमेंट करो", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=2.5)
    ev = [(0, boom(1.6, 42), .5), (0, engine(START["open"] + 3), .5), (P("open", 1) + .1, chime(), .5), (P("open", 1) + .9, chime(), .5), (P("open", 2), chime(), .5), (P("call", 2) + .6, boom(2, 38), .7), (START["phone"] + .7, ping(), .8), (MSG, boom(2, 38), .8)]
    ev += [(START["run"] + .30 * i, step(), .9) for i in range(5)] + [(LOCK, lock(), 1.), (GO - .05, engine(START["breath"] - GO + .4, 78), .75), (START["breath"], engine(END - START["breath"], 61), .28), (Q("breath", 0, .46), breath(), .8), (Q("breath", 0, .46) + 2.2, breath(), .9), (EYES, sting(), .7)]
    ev += [(POINT, cloth(.4), .5), (SHE, boom(2.2, 36), .9), (OPEN, sting(), 1.25), (OPEN, boom(2.4, 34), 1.1), (END, boom(2, 38), .7)]
    kit.mix(ev, START["man"], hushes=(MSG, Q("breath", 0, .46), OPEN), seed=52); sys.exit(kit.render(a[0]))
