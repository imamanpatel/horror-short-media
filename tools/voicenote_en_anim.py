#!/usr/bin/env python3
"""ENGLISH version of the flat-drawn reel "वॉइस नोट" (Aman's script, 2026-12-24): a voice note from your own number at 2:13 AM.
usage: HS_SAVED=1 python3 tools/voicenote_anim.py <out.mp4> | --times | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import flat_kit as kit
from flat_kit import *
from cast import *
kit.VOICE_FX, kit.VOICE_TAG = (lambda x, pitch, default: x), "plain1"   # no ghost effect: the story effects come from the direction
import audio_fx
def _kokoro(md):
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(kit.HERE, "models/kokoro-v1.0.onnx"), os.path.join(kit.HERE, "models/voices-v1.0.bin")), "am_onyx", "am_michael"
audio_fx.narrator = _kokoro; audio_fx.CAST_VOICES["am"] = ("am_michael", "af_heart")
_speak = audio_fx.speak; audio_fx.speak = lambda k, s, v, sp, lang, **kw: _speak(k, s, v, sp, "en-us", **kw)
DATA = json.load(open(os.path.join(kit.HERE, "series/voicenote_en/episodes.json"), encoding="utf-8"))
IDS, START, CUE, END, TOTAL = kit.setup("voicenote_en", DATA["hold"])
import direct
if isinstance(DATA.get("direction", {}).get("lines"), list): IDS, START, CUE, END, TOTAL = direct.apply(kit, DATA)
WT = lambda sid, i, w, f=0.: direct.word_time(kit, sid, i, w, f)
P = lambda s, i: CUE[s][min(i, len(CUE[s]) - 1)][1]
def S(s): return CUE[s][0][1]
def F(s): return CUE[s][-1][2]
def GH(s): return [p for p in CUE[s] if p[3]]
def talking(sc, t): return any(p[3] and p[1] < t < p[2] for p in CUE[sc])


# ------------------------------------------------------------------ props
def dark_room(c, t, floor=1450):
    room(c, floor, "#0b0d16", "#121626", "#0e111c", dado="#0d1020", boards="#16110e", trim="#07080d")
def phone(c, x, y, k, t, mode="chat", play=0., glitch=0., auto=False):
    """A phone held up; y = centre. mode: lock | chat | cctv. play = 0..1 progress of the voice note."""
    c.save(); c.translate(x, y); c.scale(k, k)
    glow(c, 0, 0, 620, "#7fb4ff", .22)
    rr(c, -270, -520, 540, 1040, 60); fill(c, "#0a0a0c"); rr(c, -250, -500, 500, 1000, 46); fill(c, "#0f1a18" if mode != "cctv" else "#0b0b0b")
    if mode == "lock":
        grad(c, -500, 500, [(0, "#101a2e"), (1, "#05070d")], -250, 250); num(c, "2:13", 0, -260, 190, "#e8eefc")
        num(c, "Wednesday", 0, -95, 52, "#b8c2d8")
        rr(c, -220, 40, 440, 150, 26); fill(c, "#1c2330", .95); ell(c, -160, 115, 40, 40); fill(c, "#3a6a58")
        num(c, "Abhishek (You)", 40, 88, 42, "#ffffff"); num(c, "Voice note  0:13", 40, 148, 34, "#b8c2d8")
    elif mode == "chat":
        c.rectangle(-250, -500, 500, 130); fill(c, "#1f2c34"); ell(c, -180, -435, 38, 38); fill(c, "#3a6a58")
        num(c, "Abhishek (You)", 30, -432, 40, "#e9edef"); num(c, "2:13 AM", 150, -330, 30, "#8696a0")
        for j in range(14):  # chat wallpaper dots
            ell(c, -220 + (j * 97) % 440, -330 + (j * 151) % 760, 6, 6); fill(c, "#1b2a26")
        by = 60; rr(c, -230, by - 80, 400, 160, 26); fill(c, "#005c4b")
        tri = 1 if play <= 0 or play >= 1 else 0
        if tri: poly(c, [(-190, by - 34), (-190, by + 34), (-136, by)]); fill(c, "#e9edef")
        else: c.rectangle(-192, by - 32, 18, 64); c.rectangle(-160, by - 32, 18, 64); fill(c, "#e9edef")
        for i in range(26):
            h = 12 + 50 * abs(math.sin(i * 1.7 + (t * 9 if 0 < play < 1 else 0))) * (.4 + .6 * abs(math.sin(i * .9)))
            col = "#53bdeb" if i / 26 < play else "#9fb7b0"; c.rectangle(-110 + i * 9.5, by - h / 2, 5, h); fill(c, col)
        num(c, "0:13", -100, by + 56, 30, "#cfe0da"); num(c, "2:13", 140, by + 56, 28, "#cfe0da")
        if auto:
            rr(c, -230, 200, 400, 120, 22); fill(c, "#005c4b"); poly(c, [(-190, 236), (-190, 284), (-150, 260)]); fill(c, "#e9edef")
            for i in range(26): h = 10 + 36 * abs(math.sin(i * 1.3 + t * 11)); c.rectangle(-120 + i * 9.5, 260 - h / 2, 5, h); fill(c, "#53bdeb")
    else:  # cctv
        grad(c, -500, 500, [(0, "#2a2a2a"), (1, "#0d0d0d")], -250, 250)
        for s in (-1, 1): c.move_to(s * 250, -420); c.line_to(s * 60, -60); c.move_to(s * 250, 480); c.line_to(s * 60, 100); stroke(c, "#5a5a5a", 6)
        c.rectangle(-60, -60, 120, 160); fill(c, "#1a1a1a"); rr(c, -40, -40, 80, 140, 4); stroke(c, "#6a6a6a", 4)
        for i in range(4): c.rectangle(-250, -500 + i * 250, 500, 2); fill(c, "#ffffff", .04)
        for j in range(60): c.rectangle(-250, -500 + j * 17, 500, 1); fill(c, "#000000", .25)
        num(c, "CAM 01   02:14:07", 0, -440, 34, "#e8e8e8")
        if int(t * 2) % 2: ell(c, 200, -444, 12, 12); fill(c, "#ff2a2a")
        c.rectangle(-30, 380, 60, 10); fill(c, "#888888", .0)
    if glitch:
        for j in range(8): yy = -500 + ((j * 137 + int(t * 40) * 53) % 1000); c.rectangle(-250, yy, 500, 14); fill(c, "#ff2a2a", .35 * glitch)
    c.restore()
def door(c, x, y, k, t, shake=0., light=1., feet=0.):
    c.save(); c.translate(x + shake * 8 * math.sin(t * 90), y); c.scale(k, k)
    c.rectangle(-300, -1100, 600, 1100); fill(c, "#2a1c14"); c.rectangle(-300, -1100, 600, 1100); stroke(c, "#140c08", 26)
    for yy in (-1000, -560): rr(c, -220, yy, 440, 380, 8); stroke(c, "#1a110c", 12)
    ell(c, 210, -520, 22, 22); fill(c, "#c8a060"); c.rectangle(-60, -760, 120, 26); fill(c, "#0d0a08")
    c.restore()
    c.rectangle(x - 300 * k, y, 600 * k, 16 * k); fill(c, "#ffd9a0", .55 * light); glow(c, x, y + 10, 300 * k, "#ffcf8a", .25 * light)
    for s in (-1, 1):
        if feet: c.rectangle(x + s * 90 * k - 40 * k, y, 80 * k, 16 * k); fill(c, "#000000", .95 * feet)
def abhi(c, x, y, k, t, eyes=1., look=0., mouth="flat", lit=1.):
    bust(c, "boy", x, y, k, eyes=eyes, look=look, mouth=mouth, t=t); glow(c, x, y + 120 * k, 420 * k, "#7fb4ff", .18 * lit)
def double(c, x, y, k, t, a=1.):
    """The other Abhishek behind him: a dark silhouette with his outline, two pale eyes."""
    if a <= 0: return
    c.save(); c.push_group(); bust(c, "boy", x, y, k, eyes=0., t=t); c.pop_group_to_source(); c.paint_with_alpha(0); c.restore()
    shade(c, x, y, k * 1.05, "it", "#020203", .95 * a, t=t)
    for d in (-1, 1): glow(c, x + d * 46 * k, y - 60 * k, 26 * k, "#cfe6ff", .8 * a); ell(c, x + d * 46 * k, y - 60 * k, 8 * k, 6 * k); fill(c, "#ffffff", a)


# ------------------------------------------------------------------ scenes
def s_hook(c, t):
    b = P("hook", 1); cam(c, lerp(1.25, 1.05, prog(t, 0, 3)), 540, 900); grad(c, -300, 2300, [(0, "#04050a"), (1, "#0a0c16")])
    c.rectangle(-300, 1500, 1800, 900); fill(c, "#141826")   # bed sheet
    phone(c, 540, 1000, 1.25, t, "lock", glitch=prog(t, b, .4) * (.5 + .5 * math.sin(t * 30)) if t > b else 0.)
    if t > b: dark(c, .1 + .1 * math.sin(t * 25), "#300000")
def s_setup(c, t):
    b = P("setup", 1)
    if t < b - .05:
        cam(c, lerp(1.0, 1.1, prog(t, S("setup"), b - S("setup"))), 540, 1000); dark_room(c, t); dark(c, .35)
        abhi(c, 540, 900, 1.15, t, eyes=1., look=.2, mouth="flat"); phone(c, 640, 1640, .55, t, "lock")
        return
    cam(c, lerp(1.0, 1.15, prog(t, b, F("setup") - b)), 540, 760); grad(c, -300, 2300, [(0, "#04050a"), (1, "#0a0c16")])
    phone(c, 540, 1000, 1.25, t, "chat"); c.save(); c.translate(540, 1000); c.scale(1.25, 1.25)
    rr(c, -140, -480, 300, 80, 16); stroke(c, "#ff3a3a", 7, prog(t, b, .4)); c.restore()   # the sender name ringed in red
def s_twist(c, t):
    gh = GH("twist"); g0 = gh[0][1] if gh else F("twist"); g1 = gh[0][2] if gh else F("twist")
    if t < g0 - .1:
        cam(c, lerp(1.0, 1.08, prog(t, S("twist"), g0 - S("twist"))), 540, 1000); dark_room(c, t); dark(c, .35)
        abhi(c, 540, 860, 1.2, t, eyes=1.1, look=.25, mouth="o"); phone(c, 760, 1660, .5, t, "chat", play=prog(t, S("twist"), 2.))
        return
    cam(c, lerp(1.1, 1.3, prog(t, g0, g1 - g0)), 540, 1000); grad(c, -300, 2300, [(0, "#04050a"), (1, "#0a0c16")])
    phone(c, 540, 1000, 1.25, t, "chat", play=prog(t, g0, g1 - g0)); dark(c, .08, "#200000")
def s_knock(c, t):
    gh = GH("knock"); g0 = gh[0][1] if gh else F("knock"); k0 = WT("knock", 0, "knocks", .1)
    knocks = [k0 + .36 * i for i in range(3)]; sh = max((prog(t, kt, .02) * (1 - prog(t, kt + .05, .15)) for kt in knocks), default=0.)
    cam(c, lerp(1.0, 1.1, prog(t, S("knock"), F("knock") - S("knock"))) + .02 * sh, 540, 1100); dark_room(c, t, 1600); dark(c, .4)
    door(c, 540, 1600, 1.2, t, shake=sh, feet=prog(t, knocks[0], .3))
    for i, kt in enumerate(knocks):
        if kt < t < kt + .5: num(c, "KNOCK", 540, 420 + i * 150, 110, "#ffffff", 1 - prog(t, kt + .25, .3), pop(t, kt, .15))
    if t > g0 - .1: glow(c, 540, 1610, 500, "#ffcf8a", .2 + .1 * math.sin(t * 6))
def s_cctv(c, t):
    b = P("cctv", 1)
    if t < b - .05:
        cam(c, lerp(1.0, 1.12, prog(t, S("cctv"), b - S("cctv"))), 540, 1000); grad(c, -300, 2300, [(0, "#04050a"), (1, "#0a0c16")])
        phone(c, 540, 1000, 1.25, t, "cctv"); num(c, "खाली", 540, 1720, 0, "#ffffff", 0.) if False else None
        if t > WT("cctv", 0, "empty"): num(c, "NOBODY", 540, 1760, 100, "#ff3a3a")
        return
    cam(c, lerp(1.0, 1.1, prog(t, b, F("cctv") - b)), 540, 1100); dark_room(c, t, 1600); dark(c, .45)
    door(c, 540, 1600, 1.2, t, feet=1.); phone(c, 860, 1700, .38, t, "cctv")
def s_end(c, t):
    gh = GH("end"); g0 = gh[0][1] if gh else F("end"); g1 = gh[0][2] if gh else F("end")
    back = WT("end", 1, "behind") if gh else F("end")
    if t < g0 - .1:
        cam(c, 1.1, 540, 1000); grad(c, -300, 2300, [(0, "#04050a"), (1, "#0a0c16")]); phone(c, 540, 1000, 1.25, t, "chat", play=1., auto=t > S("end") + 1.)
        return
    u = prog(t, g0, g1 - g0); cam(c, lerp(1.0, 1.18, u), 540, 900); dark_room(c, t); dark(c, .4)
    double(c, 760, 760, 1.15, t, prog(t, back - .6, 1.2))   # it is right behind him
    abhi(c, 500, 900, 1.15, t, eyes=1.15, look=0., mouth="o")
    phone(c, 760, 1700, .45, t, "chat", play=1., auto=True)
    if t > g1 + .4: dark(c, 1.0)   # cut to black
def s_cta(c, t):
    cam(c, 1., 540, 960); grad(c, -300, 2300, [(0, "#020203"), (1, "#000000")])
    k = pop(t, S("cta"), .3); phone(c, 540, 1050, .9, t, "chat", play=0.)
    num(c, "COMMENT", 540, 360, 100, "#ffffff"); num(c, "VOICE NOTE", 540, 520, 120, "#53bdeb", 1., k)
def s_card(c, t): cam(c, 1., 540, 900); grad(c, -300, 2300, [(0, "#020203"), (1, "#000000")]); phone(c, 540, 1100, .8, t, "lock")


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]


import audio_fx
def knock(): x = T(.5); return audio_fx.reverb((np.sin(2 * np.pi * 120 * x) * np.exp(-x / .05) + .6 * band(noise(x), 200, 1400) * np.exp(-x / .018)) * 1.5, .8, .3, .2)
def breath(d=2.4): x = T(d); return band(noise(x), 300, 2400) * (np.sin(np.pi * ((x % 1.2) / 1.2)) ** 3) * .7
def buzz(): x = T(.9); return np.sin(2 * np.pi * 180 * x) * (np.sin(2 * np.pi * 9 * x) > 0) * np.exp(-x / .6) * .5
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, {i: [(p[0][:20], round(p[1], 1), p[3]) for p in CUE[i]] for i in IDS}, END, TOTAL); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], 1.2, [("FROM YOUR OWN", 330, 110, "&H00FFFFFF&"), ("NUMBER?", 480, 150, "&H002828E6&")]); sys.exit()
    kit.captions([("FROM YOUR OWN", 190), ("NUMBER?", 340)], {"two", "own", "number…", "death.", "thirteen", "own.", "shaking", "three", "knocks", "empty.", "voice", "itself."},
        [("WANT PART 2?", "Hook", 330, .15, ""), ("COMMENT", "Card", 480, .35, ""), ("VOICE NOTE", "Card", 590, .35, r"\c&H00EBBD53&"), ("FOLLOW", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=2.6)
    k0 = WT("knock", 0, "knocks", .1); g_end = GH("end")[0] if GH("end") else (None, F("end"), F("end"), 1)
    ev = [(0, boom(1.6, 42), .6), (.2, buzz(), .9), (P("hook", 1), sting(), .7), (P("setup", 1), buzz(), .7), (P("setup", 1) + .5, boom(1.8, 40), .7)]
    ev += [(k0 + .36 * i, knock(), 1.1) for i in range(3)] + [(S("cctv"), boom(1.6, 44), .5), (WT("cctv", 0, "empty"), sting(), .7), (S("end") + 1., buzz(), .8)]
    ev += [(WT("end", 1, "behind") - .4 if GH("end") else F("end"), breath(), 1.0), (g_end[2] + .4, boom(2.6, 30), 1.1), (S("cta"), boom(1.4, 46), .4), (END, boom(2., 38), .6)]
    kit.mix(ev, S("knock"), hushes=(S("twist"), S("knock"), g_end[1], g_end[2] + .4), seed=73); sys.exit(kit.render(a[0]))
