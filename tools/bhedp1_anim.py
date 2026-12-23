#!/usr/bin/env python3
"""Folklore explainer, part 1 of 4: "Bhoot vs Pishach vs Jinn vs Pret" - the BHOOT. Hindi narration, ENGLISH subtitles (experiment).
usage: HS_SAVED=1 python3 tools/bhedp1_anim.py <out.mp4> | --times | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, soundfile as sf
import flat_kit as kit
from flat_kit import *
from cast import *
from scipy.signal import butter, sosfilt

CAST["bhoot"] = ("#b9c4c0", "#6f7d78", "#0b0d0d", "#eef0ea", "#c7cbc2")   # pale, white kurta
CAST["pishach"] = ("#5b3a3a", "#2c1a1a", "#060404", "#2a1414", "#140808")
CAST["jinn"] = ("#3f5f8f", "#1f3354", "#06080f", "#2a3f6a", "#162440")
CAST["pret"] = ("#7d7a62", "#45432f", "#080806", "#4b4a38", "#2c2b20")


def nasal(x, pitch, default):  # {m:} line = the bhoot: deeper, boxy, through the nose
    y = default(x, pitch)
    if pitch >= .8: return y
    s = sosfilt(butter(2, [550, 2600], "band", fs=SR, output="sos"), y) * 1.9
    return (s * .85 + y * .15).astype(np.float32)
kit.VOICE_FX, kit.VOICE_TAG = nasal, "nasal1"

DATA = json.load(open(os.path.join(kit.HERE, "series/bhedp1/episodes.json"), encoding="utf-8"))
IDS, START, CUE, END, TOTAL = kit.setup("bhedp1", DATA["hold"])
import direct
IDS, START, CUE, END, TOTAL = direct.apply(kit, DATA)
WT = lambda sid, i, w, f=0.: direct.word_time(kit, sid, i, w, f)
EN = {s["id"]: s.get("hinglish", s["en"]) for s in DATA["parts"][0]["scenes"]}  # Aman 2026-12-23: Hinglish subtitles
P = lambda s, i: CUE[s][min(i, len(CUE[s]) - 1)][1]
def S(s): return CUE[s][0][1]
def F(s): return CUE[s][-1][2]
def talking(sc, t): return any(p[3] and p[1] < t < p[2] for p in CUE[sc])


# ------------------------------------------------------------------ places
def night(c, t, a=1.):
    grad(c, -300, 1100, [(0, "#05060f"), (.6, "#0d1228"), (1, "#1b1f3c")]); glow(c, 820, 300, 260, "#cfe0ff", .35 * a); ell(c, 820, 300, 70, 70); fill(c, "#e8eef8", .9 * a)
    for i in range(14): ell(c, (i * 241) % 1080, 120 + (i * 97) % 640, 3, 3); fill(c, "#ffffff", .25 + .2 * math.sin(t * 2 + i))
def earth(c, y=1150):
    grad(c, y, 2300, [(0, "#17150f"), (1, "#050503")])
def peepal(c, x, y, k, t, eyes=0.):
    """A big old tree, y = ground. eyes = glowing eyes in the branches."""
    c.save(); c.translate(x, y); c.scale(k, k)
    poly(c, [(-90, 0), (90, 0), (60, -520), (-60, -520)]); fill(c, "#1e1611")
    for s, a in ((-1, .55), (1, .6), (-1, 1.1), (1, 1.2), (0, .1)):
        c.move_to(0, -480); c.curve_to(s * 120, -620, s * 240 * a, -700, s * 420 * a, -760 - 80 * a); stroke(c, "#1e1611", 46 - 12 * a)
    for i in range(16):
        bx = -460 + (i * 157) % 920; by = -980 + (i * 83) % 330; ell(c, bx, by, 190, 120); fill(c, "#0f1a12" if i % 2 else "#13211a", .96)
    for i in range(9):  # hanging aerial roots
        rx = -300 + i * 75; c.move_to(rx, -760); c.curve_to(rx + 10, -600, rx - 10 + 8 * math.sin(t + i), -420, rx + 6 * math.sin(t * .8 + i), -280 - (i % 3) * 60); stroke(c, "#241a13", 5, .8)
    if eyes:
        for ex, ey in ((-230, -820), (170, -900), (40, -700)):
            for d in (-22, 22): glow(c, ex + d, ey, 40, "#ffde6a", .7 * eyes); ell(c, ex + d, ey, 9, 6); fill(c, "#fff6c0", eyes)
    c.restore()
def lamp(c, x, y, k, t, a=1.):
    c.save(); c.translate(x, y); c.scale(k, k)
    c.rectangle(-9, -820, 18, 820); fill(c, "#161212"); c.move_to(0, -820); c.line_to(90, -840); stroke(c, "#161212", 14)
    fl = .9 + .1 * math.sin(t * 23) * math.sin(t * 3.1); glow(c, 90, -820, 560, "#ffd27a", .55 * a * fl); ell(c, 90, -818, 26, 16); fill(c, "#fff3c4", a)
    c.restore()
def title(c, s, y, size, col, a=1., k=1.): num(c, s, 540, y, size, col, a, k)
def legs(c, x, y, k, back_feet=False, t=0., walk=1.):
    """Two legs in white pyjama from the knee down, side view walking LEFT; y = ground. back_feet = toes point right (behind)."""
    c.save(); c.translate(x, y); c.scale(k, k)
    for j, ph in enumerate((0, math.pi)):
        sw = walk * 50 * math.sin(t * 4 + ph); lx = sw + (j * 30 - 15)
        c.move_to(lx - 48, -620); c.line_to(lx + 48, -620); c.line_to(lx + 40, -90); c.line_to(lx - 40, -90); c.close_path(); fill(c, "#e9ebe4" if j else "#d6d9d0")
        c.move_to(lx - 48, -620); c.line_to(lx + 48, -620); c.line_to(lx + 40, -90); c.line_to(lx - 40, -90); c.close_path(); stroke(c, "#8f9590", 5)
        sk, dk = CAST["bhoot"][0], CAST["bhoot"][1]; d = 1 if back_feet else -1   # walking left: normal toes point left (-1)
        c.move_to(lx - 34, -100); c.line_to(lx + 34, -100); c.line_to(lx + 30, -10)
        c.curve_to(lx + d * 60 + 30 * (d < 0), 0, lx + d * 150, -6, lx + d * 160, -30); c.curve_to(lx + d * 150, -64, lx + d * 70, -70, lx + d * 30 - 4, -60); c.line_to(lx - 34, -60); c.close_path()
        fill(c, sk, keep=True); stroke(c, dk, 5)
        for n in range(5): ell(c, lx + d * (150 - n * 18), -34 + n * 3, 11, 9); stroke(c, dk, 3)
    c.restore()
def arrow(c, x, y, d, col, a=1.):
    c.move_to(x - 90 * d, y); c.line_to(x + 60 * d, y); stroke(c, col, 16, a); poly(c, [(x + 100 * d, y), (x + 50 * d, y - 40), (x + 50 * d, y + 40)]); fill(c, col, a)
def ghost_fig(c, x, y, k, t, a=1., float_=True):
    """Bhoot full figure from the front, floating; y = where the feet would be."""
    fy = y - (24 + 14 * math.sin(t * 2.2)) * float_
    glow(c, x, fy - 600 * k, 520 * k, "#cfe6ff", .18 * a)
    c.save(); c.push_group(); bust(c, "bhoot", x, fy - 760 * k, k, eyes=.7, look=0, mouth="flat", t=t, ghost=True)
    poly(c, [(x - 230 * k, fy - 300 * k), (x + 230 * k, fy - 300 * k), (x + 260 * k, fy), (x - 260 * k, fy)]); fill(c, "#eef0ea")
    c.pop_group_to_source(); c.paint_with_alpha(.85 * a); c.restore()


def figure(c, who, x, y, k, t, a, col):
    """Small full-body silhouette with each one's tell: bhoot white + floating, pishach red eyes + claws, jinn smoke instead of legs, pret swollen belly + thin neck."""
    c.save(); c.translate(x, y + (-20 - 10 * math.sin(t * 2.4) if who in ("bhoot", "jinn") else 0)); c.scale(k, k)
    glow(c, 0, -260, 300, col, .25 * a)
    body = "#eef0ea" if who == "bhoot" else "#050505"
    if who == "pret":
        ell(c, 0, -230, 120, 140); fill(c, body, a); c.rectangle(-8, -420, 16, 70); fill(c, body, a); ell(c, 0, -470, 60, 70); fill(c, body, a)
        for s_ in (-1, 1): c.move_to(s_ * 110, -300); c.line_to(s_ * 170, -150); stroke(c, body, 12, a); c.move_to(s_ * 50, -110); c.line_to(s_ * 60, 0); stroke(c, body, 14, a)
        for d in (-22, 22): ell(c, d, -470, 8, 6); fill(c, "#ffde6a", a)
    else:
        top = -500 if who != "jinn" else -620
        ell(c, 0, top, 62, 76); fill(c, body, a)
        poly(c, [(-80, top + 70), (80, top + 70), (110, -40 if who != "jinn" else -200), (-110, -40 if who != "jinn" else -200)]); fill(c, body, a)
        if who == "jinn":
            for j in range(6): u = (t * .5 + j / 6) % 1; ell(c, 20 * math.sin(t * 2 + j), -200 + 200 * u, 90 * (1 - u) + 20, 50); fill(c, "#2a4f8f", a * .55 * (1 - u))
            for d in (-22, 22): glow(c, d, top - 5, 22, "#6fa8ff", a); ell(c, d, top - 5, 8, 6); fill(c, "#cfe4ff", a)
        elif who == "pishach":
            for s_ in (-1, 1): poly(c, [(s_ * 40, top - 60), (s_ * 62, top - 130), (s_ * 18, top - 70)]); fill(c, body, a)
            for s_ in (-1, 1):
                c.move_to(s_ * 85, top + 90); c.line_to(s_ * 150, -200); stroke(c, body, 18, a)
                for f in (-1, 0, 1): c.move_to(s_ * 150, -200); c.line_to(s_ * 150 + f * 18, -160); stroke(c, body, 6, a)
                c.move_to(s_ * 40, -40); c.line_to(s_ * 50, 0); stroke(c, body, 20, a)
            for d in (-22, 22): glow(c, d, top - 5, 26, "#ff2a1a", a); ell(c, d, top - 5, 9, 6); fill(c, "#ff6a5a", a)
        else:
            for d in (-22, 22): ell(c, d, top - 5, 9, 7); fill(c, "#1a1a1a", a)
            ell(c, 0, 10, 80, 12); fill(c, "#000000", .0)
    c.restore()


# ------------------------------------------------------------------ scenes
WHO = (("bhoot", "भूत", "#e9ece4"), ("pishach", "पिशाच", "#ff5a4a"), ("jinn", "जिन्न", "#6fa8ff"), ("pret", "प्रेत", "#d8cf7a"))
def s_hook(c, t):
    cam(c, lerp(1.0, 1.08, prog(t, 0, 6)), 540, 960); night(c, t); earth(c, 1250); dark(c, .2)
    for i, (who, hi, col) in enumerate(WHO):
        x = 150 + i * 260; a = prog(t, .05 + i * .25, .3); y = 1400
        if not a: continue
        figure(c, who, x, y, .9, t, a, col); deva(c, hi, x, 1530, 80, col, "center")
    if t > P("hook", 1) - .1:  # "they are not the same"
        title(c, "4 ≠ 1", 700, 260, "#ff3a3a", 1., pop(t, P("hook", 1) - .1, .3))
def s_what(c, t):
    a = S("what")
    if t < P("what", 1) - .05:
        cam(c, lerp(1.1, 1.0, prog(t, a, 1.5)), 540, 900); night(c, t); earth(c); dark(c, .3)
        title(c, "PART 1", 620, 120, "#d8d8d8", 1., pop(t, a, .25)); title(c, "BHOOT", 860, 300, "#ffffff", 1., pop(t, a + .25, .3))
        deva(c, "भूत", 540, 1130, 150, "#e8d9a6", "center"); return
    u = prog(t, P("what", 1), 6); cam(c, lerp(1.0, 1.12, u), 540, 1000); night(c, t); earth(c, 1250)
    lamp(c, 860, 1300, .8, t, .7 * (1 - prog(t, kit.q("what", 1, .45), .3)) + .3 * (math.sin(t * 30) > .6))
    ghost_fig(c, 460, 1500, .95, t, prog(t, P("what", 1), .5)); dark(c, .15, "#04101e")
    if t > kit.q("what", 1, .7):  # unfinished wish: a half-burnt diya and an unsent letter
        k = pop(t, kit.q("what", 1, .7), .3); c.save(); c.translate(820, 1560); c.scale(k, k)
        rr(c, -150, -100, 300, 200, 16); fill(c, "#e9dcb8"); c.move_to(-110, -50); c.line_to(90, -50); c.move_to(-110, 0); c.line_to(40, 0); stroke(c, "#6b5b3a", 8)
        c.move_to(-150, -100); c.line_to(0, 10); c.line_to(150, -100); stroke(c, "#8b7a55", 6); c.restore()
def s_stuck(c, t):
    a = S("stuck"); u = prog(t, a, F("stuck") - a)
    cam(c, lerp(1.0, 1.1, u), 540, 1100); night(c, t); earth(c, 1150)
    for r in range(3):  # the same circle walked again and again: footprints around one spot
        for j in range(14):
            ang = j / 14 * 2 * math.pi + r * .2; fx = 540 + 330 * math.cos(ang); fy = 1500 + 110 * math.sin(ang)
            footprint(c, fx, fy, .5, left=j % 2, a=.25 + .5 * (r == 2), rot=ang + math.pi / 2)
    ang = t * 1.4; gx = 540 + 330 * math.cos(ang); gy = 1500 + 110 * math.sin(ang)
    back(c, gx, gy - 560, .36, "bhoot"); dark(c, .25, "#04101e")
    glow(c, 540, 1500, 380, "#9ec8ff", .12)
def s_feet(c, t):
    a = S("feet")
    if t < P("feet", 1) - .05:
        cam(c, 1.0, 540, 960); grad(c, -300, 2300, [(0, "#06070e"), (1, "#0d0f1c")]); title(c, "3", 820, 520, "#ffd24d", 1., pop(t, a, .3))
        title(c, "NISHAANIYAN", 1140, 120, "#ffffff", 1., pop(t, a + .3, .3)); return
    b = P("feet", 1); u = prog(t, b, 4); cam(c, lerp(1.0, 1.06, u), 540, 1300); night(c, t, .5); earth(c, 1450)
    glow(c, 540, 1300, 700, "#cfe6ff", .12); legs(c, 560, 1640, 1.7, back_feet=t > WT("feet", 1, "उल्टे"), t=t, walk=.6)
    num(c, "1", 230, 560, 300, "#ffd24d", 1., pop(t, b, .3))
    if t > WT("feet", 1, "उल्टे"):
        k = prog(t, WT("feet", 1, "उल्टे"), .3); arrow(c, 240, 1000, -1, "#9ad1ff", k); arrow(c, 860, 1480, 1, "#ff3a3a", k)
        num(c, "CHALTA", 240, 900, 70, "#9ad1ff", k); num(c, "PANJE", 860, 1390, 70, "#ff3a3a", k)
def s_shadow(c, t):
    a = S("shadow"); u = prog(t, a, F("shadow") - a); cam(c, lerp(1.0, 1.06, u), 540, 1200)
    grad(c, -300, 1100, [(0, "#05060f"), (1, "#141a30")]); grad(c, 1100, 2300, [(0, "#2a2420"), (1, "#0c0a08")]); lamp(c, 540, 1180, 1.0, t)
    for i, (x, who) in enumerate(((210, "papa"), (420, "maa"), (660, "boy"), (880, "bhoot"))):
        y = 1560; real = who != "bhoot"
        if real or t < P("shadow", 2) - .3: poly(c, [(x - 70, y), (x + 70, y), (x + 180 + (x - 540) * .7, y + 300), (x + 40 + (x - 540) * .7, y + 300)]); fill(c, "#000000", .55 if real else .55 * (1 - prog(t, P("shadow", 1), .8)))
        back(c, x, y - 610, .45, who)
    num(c, "2", 540, 620, 300, "#ffd24d", 1., pop(t, a, .3))
    if t > P("shadow", 2) - .2:
        k = pop(t, P("shadow", 2) - .2, .3); glow(c, 880, 1400, 300, "#ff2a1a", .25 * min(k, 1)); num(c, "PARCHHAAIN NAHI", 640, 1820, 76, "#ff3a3a", 1., k)
def s_voice(c, t):
    a = S("voice"); speak = P("voice", 2) if len(CUE["voice"]) > 2 else CUE["voice"][-1][1]
    cam(c, lerp(1.0, 1.25, prog(t, a, F("voice") - a)), 540, 860); grad(c, -300, 2300, [(0, "#05070f"), (1, "#0a0d18")]); glow(c, 540, 860, 700, "#9ec8ff", .14)
    bust(c, "bhoot", 540, 900, 1.25, eyes=.75, look=0, mouth="talk" if talking("voice", t) else "flat", t=t, ghost=True)
    num(c, "3", 230, 560, 300, "#ffd24d", 1., pop(t, a, .3))
    if t > speak - .1:  # sound rings coming out of the nose
        for j in range(4):
            r = ((t - speak) * 1.3 + j * .25) % 1; c.arc(540, 820, 60 + 300 * r, -1.0, 1.0 + math.pi); stroke(c, "#9ad1ff", 6, .7 * (1 - r))
    dark(c, .12)
def s_where(c, t):
    a = S("where"); b = P("where", 1)
    if t < b - .05:
        cam(c, lerp(1.0, 1.15, prog(t, a, b - a)), 540, 1000); night(c, t); earth(c, 1450); peepal(c, 540, 1450, 1.15, t, eyes=prog(t, a + 1.2, .6)); dark(c, .18); return
    cam(c, 1.0, 540, 960); night(c, t, .4); earth(c, 1450); peepal(c, 540, 1450, 1.15, t, eyes=1 - prog(t, WT("where", 1, "लोहा"), .8)); dark(c, .45)
    ki = pop(t, WT("where", 1, "लोहा"), .3); kw = pop(t, WT("where", 1, "पानी"), .3)
    if ki:  # iron: a horseshoe
        c.save(); c.translate(300, 1250); c.scale(ki, ki); c.arc(0, 0, 120, math.pi * .1, math.pi * .9 + math.pi); c.set_line_cap(1); stroke(c, "#9aa3ad", 50); c.restore(); num(c, "LOHA", 300, 1470, 80, "#d5dde6", 1., ki)
    if kw:  # water: a lota
        c.save(); c.translate(780, 1250); c.scale(kw, kw); ell(c, 0, 20, 140, 120); fill(c, "#c98a2a"); rr(c, -60, -150, 120, 70, 10); fill(c, "#b57b22"); ell(c, 0, -150, 90, 20); fill(c, "#3a7bd5"); c.restore(); num(c, "PAANI", 780, 1470, 80, "#9ad1ff", 1., kw)
def s_end(c, t):
    a = S("end"); u = prog(t, a, F("end") - a); cam(c, lerp(1.0, 1.15, u), 540, 1000)
    grad(c, -300, 2300, [(0, "#0b0905"), (1, "#020201")]); glow(c, 540, 1050, 700, "#d8cf7a", .12)
    # the pret: thin limbs, swollen belly, a needle-thin neck (classic hungry-ghost shape), as a shadow
    c.save(); c.push_group(); ell(c, 540, 1180, 230, 260); fill(c, "#000000"); ell(c, 540, 760, 110, 130); fill(c, "#000000")
    c.rectangle(530, 860, 20, 80); fill(c, "#000000")
    for s in (-1, 1): c.move_to(540 + s * 200, 1050); c.line_to(540 + s * 330, 1320); c.line_to(540 + s * 300, 1500); stroke(c, "#000000", 20); c.move_to(540 + s * 90, 1420); c.line_to(540 + s * 110, 1720); stroke(c, "#000000", 24)
    c.pop_group_to_source(); c.paint_with_alpha(.95 * prog(t, a, 1.2)); c.restore()
    for d in (-40, 40): glow(c, 540 + d, 750, 30, "#ffde6a", .8 * prog(t, a + 1, .5))
    title(c, "PART 2", 300, 110, "#d8d8d8", 1., pop(t, a + .1, .25)); title(c, "PRET", 490, 260, "#d8cf7a", 1., pop(t, a + .35, .3))
def s_card(c, t): cam(c, 1., 540, 900); grad(c, -300, 2300, [(0, "#06070e"), (1, "#020204")]); peepal(c, 540, 1500, .9, t, 1.); dark(c, .55)


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]


# ------------------------------------------------------------------ English subtitles
HOT = {"alag", "bhoot.", "adhoori", "maut", "achaanak", "ulte", "parchhaain", "naak", "loha", "paani", "pret.", "bhookha", "Follow", "3"}
SPLIT = {"hook": [2, 1], "what": [1, 3], "stuck": [1, 2], "feet": [1, 2], "shadow": [2, 1], "voice": [2], "where": [1, 3], "end": [1, 1, 1]}
def captions_en():
    L = kit.ass_head()
    L = [x for x in L if not x.startswith("Style: Cap")] + []
    i = L.index("[Events]") - 1
    L.insert(i, "Style: En,Hind,84,&H00FFFFFF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1")
    L.insert(i, "Style: EnG,Hind,84,&H00F0C890,&H000000FF,&H00000000,&H96000000,1,1,0,0,100,100,0,0,1,7,3,5,60,60,0,1")
    def ev(a, b, st, tx, lay=1): L.append(f"Dialogue: {lay},{kit._at(a)},{kit._at(b)},{st},,0,0,0,,{tx}")
    ev(0, END, "Head", "ANDHERA FILES  •  BHOOT vs PISHACH vs JINN vs PRET", 0)
    ev(0, 2.6, "Hook", r"{\pos(540,330)\fs120\fad(0,200)}EK HI CHEEZ?", 3)
    YEL = r"{\c&H0030C8FF&}"
    for sid in IDS:
        a, b = S(sid), F(sid); chunks = EN[sid]
        gh = [p for p in CUE[sid] if p[3]]
        if gh: b = gh[0][1]; chunks = [x for x in chunks if not x.startswith('"')]
        ph = [p for p in CUE[sid] if not p[3]]; k = 0   # each subtitle chunk belongs to one spoken phrase (SPLIT)
        for (_, x0, x1, _), n in zip(ph, SPLIT[sid]):
            part = chunks[k:k + n]; k += n; w = [max(len(x), 8) for x in part]; u = x0
            for ci, (ch, wt) in enumerate(zip(part, w)):
                d = (x1 - x0) * wt / sum(w)
                body = " ".join(YEL + x + r"{\c&H00FFFFFF&}" if x.strip("…,.") in HOT or x in HOT else x for x in ch.split())
                ev(u, u + d + (.3 if ci == len(part) - 1 else 0), "En", r"{\pos(540,1640)\fscx110\fscy110\t(0,90,\fscx100\fscy100)}" + body); u += d
        for x in EN[sid]:
            if gh and x.startswith('"'): ev(gh[0][1], gh[0][2] + .3, "EnG", r"{\pos(540,1640)}" + x)
    for tx, st, y, dl, col in (("PART 2: PRET", "Card", 520, .2, r"\c&H0070D8D8&"), ("Follow karo, miss mat karna", "Card", 640, .45, r"\fs64"),
                               ("Us dost ko tag karo jo raat ko", "Card", 1500, .9, r"\fs64"), ("peepal ke paas se guzarta hai", "Card", 1590, .9, r"\fs64")):
        ev(END + dl, TOTAL, st, r"{\pos(540,%d)\fad(200,0)%s}%s" % (y, col, tx))
    open(f"{kit.CACHE}/subs.ass", "w", encoding="utf-8").write("\n".join(L) + "\n")


def wind(d): x = T(d); return band(noise(x), 300, 1400) * (.4 + .3 * np.sin(2 * np.pi * .23 * x) + .2 * np.sin(2 * np.pi * .61 * x)) * .5
def leaves(d): x = T(d); return band(noise(x), 2500, 8000) * (.3 + .3 * np.sin(2 * np.pi * .4 * x) ** 2) * .5
def heart(): x = T(.5); b = lambda d: np.sin(2 * np.pi * 52 * (x - d)) * np.exp(-np.clip(x - d, 0, None) / .07) * (x >= d); return 1.6 * b(0) + 1.0 * b(.16)
def rwhoosh(d=1.1): x = T(d); return band(noise(x), 400, 6000) * (x / d) ** 3 * 1.2
def rise(d=2.6): x = T(d); f = 180 + 420 * (x / d) ** 2; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .35 + band(noise(x), 2000, 7000) * .25) * (x / d) ** 1.5
def clink(): x = T(1.2); return sum(np.sin(2 * np.pi * f * x) * np.exp(-x / dd) for f, dd in ((2210, .35), (3390, .22), (5120, .12), (1480, .5))) * .4
def drip(): x = T(.35); return np.sin(2 * np.pi * np.cumsum(1700 * np.exp(-x / .03) + 650) / SR) * np.exp(-x / .06) * .8
def insects(d): x = T(d); return np.sin(2 * np.pi * 4600 * x) * (np.sin(2 * np.pi * 28 * x) > .3) * (np.sin(2 * np.pi * .9 * x) > -.2) * .07 + np.sin(2 * np.pi * 3900 * x) * (np.sin(2 * np.pi * 23 * x + 1) > .5) * (np.sin(2 * np.pi * .6 * x + 2) > 0) * .05
def creak(d=1.4): x = T(d); f = 70 + 25 * np.sin(2 * np.pi * .7 * x) + 6 * noise(x).cumsum() / np.sqrt(len(x)); s = ((np.cumsum(f) / SR) % 1 - .5) * 2; return band(s, 250, 1800) * np.sin(np.pi * x / d) ** 2 * .6
def rumble(d): x = T(d); return (band(noise(x), 30, 160) * (.6 + .4 * np.sin(2 * np.pi * 1.3 * x) * np.sin(2 * np.pi * .37 * x)) + np.sin(2 * np.pi * 62 * x + 3 * np.sin(2 * np.pi * 4 * x)) * .25) * np.sin(np.pi * x / d)
def drone(d): x = T(d); return (np.sin(2 * np.pi * 41 * x) + np.sin(2 * np.pi * 46.5 * x) + .4 * band(noise(x), 60, 300)) * np.sin(np.pi * x / d) ** .5 * .45
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, {i: len(CUE[i]) for i in IDS}, END, TOTAL); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], 3.4, [("BHOOT vs PRET", 480, 150, "&H00FFFFFF&"), ("vs PISHACH vs JINN", 640, 110, "&H002828E6&"), ("PART 1: BHOOT", 1760, 110, "&H0030C8FF&")]); sys.exit()
    captions_en()
    ULTE = WT("feet", 1, "उल्टे"); PRET = WT("end", 0, "प्रेत")
    ev = [(0, wind(TOTAL), .3), (0, boom(1.6, 42), .45), (WT("hook", 1, "अलग"), boom(2.2, 36), .9),
          (WT("what", 0, "भूत"), boom(2.4, 34), 1.0), (WT("what", 0, "भूत"), sting(), .35), (WT("what", 1, "अधूरी"), wind(4), .4),
          (F("feet") if False else CUE["feet"][0][2] + .25, heart(), .9), (CUE["feet"][0][2] + .85, heart(), .9), (CUE["feet"][0][2] + 1.45, heart(), 1.0),
          (ULTE - 1.1, rwhoosh(), .8), (ULTE, sting(), .9), (WT("shadow", 0, "रोशनी"), rise(2.4), .7), (CUE["shadow"][1][2] + .1, boom(2.5, 30), .5),
          (CUE["voice"][1][1] - .4, drone(CUE["voice"][1][2] - CUE["voice"][1][1] + 2.5), .8),
          (START["where"], insects(F("where") - START["where"] + 1), 1.), (START["where"] + .3, leaves(F("where") - START["where"]), .4), (START["where"] + 1.2, creak(), .7),
          (WT("where", 1, "लोहा"), clink(), .8), (WT("where", 1, "पानी"), drip(), .8), (WT("where", 1, "पानी") + .45, drip(), .5), (WT("where", 1, "लोहा") - .5, rumble(3), .5),
          (PRET, boom(3.0, 32), 1.1), (PRET, sting(), .5), (CUE["end"][1][1] - .2, rumble(CUE["end"][1][2] - CUE["end"][1][1] + .6), .9),
          (CUE["end"][2][1], rise(CUE["end"][2][2] - CUE["end"][2][1]), .5), (CUE["end"][2][2] + .05, sting(), 1.0), (END, boom(2., 38), .6)]
    kit.mix(ev, START["voice"], hushes=(CUE["shadow"][1][1], CUE["voice"][1][1], PRET), seed=33); sys.exit(kit.render(a[0]))
