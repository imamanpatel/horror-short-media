#!/usr/bin/env python3
"""Animated flat-drawn reel "वॉइस नोट 2" (Aman's Part 2 script, 2026-12-24): the other Abhishek behind him, and Maa at the door.
usage: HS_SAVED=1 python3 tools/voicenote2_anim.py <out.mp4> | --times | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import flat_kit as kit
from flat_kit import *
from cast import *
kit.VOICE_FX, kit.VOICE_TAG = (lambda x, pitch, default: x), "plain1"
DATA = json.load(open(os.path.join(kit.HERE, "series/voicenote2/episodes.json"), encoding="utf-8"))
IDS, START, CUE, END, TOTAL = kit.setup("voicenote2", DATA["hold"])
import direct
if isinstance(DATA.get("direction", {}).get("lines"), list): IDS, START, CUE, END, TOTAL = direct.apply(kit, DATA)
def _gaps():
    import soundfile as _sf
    x, sr = _sf.read(f"{kit.CACHE}/voice.wav"); x = x.mean(1) if x.ndim > 1 else x
    e = np.convolve(np.abs(x), np.ones(int(.03 * sr)) / (.03 * sr), "same") > .01; d = np.diff(e.astype(int)); on = np.where(d == 1)[0] / sr; off = np.where(d == -1)[0] / sr
    return [b for a in off for b in on[on > a][:1] if b - a > .25]   # speech restarts after a pause
GAPS = _gaps()
def WT(sid, i, w, f=0.):   # word time, snapped to the nearest pause in the take when one is close (ElevenLabs pauses are long)
    est = direct.word_time(kit, sid, i, w, f); _, a, b, _ = CUE[sid][i]
    near = [g for g in GAPS if a + .2 < g < b - .1 and abs(g - est) < .9]
    return min(near, key=lambda g: abs(g - est)) if near and f == 0 else est
P = lambda s, i: CUE[s][min(i, len(CUE[s]) - 1)][1]
E_ = lambda s, i: CUE[s][min(i, len(CUE[s]) - 1)][2]
def S(s): return CUE[s][0][1]
def F(s): return CUE[s][-1][2]


# ------------------------------------------------------------------ props
def dark_room(c, t, floor=1450):
    room(c, floor, "#0b0d16", "#121626", "#0e111c", dado="#0d1020", boards="#16110e", trim="#07080d")
def bubble(c, s, y, k, red=False):
    """Incoming text bubble inside the phone (phone coordinates)."""
    if k <= .01: return
    w = min(440, 60 + len(s) * 19)
    c.save(); c.translate(-225, y); c.scale(k, k)
    rr(c, 0, -50, w, 96, 22); fill(c, "#202c33"); poly(c, [(0, -50), (-16, -50), (0, -30)]); fill(c, "#202c33")
    deva(c, s, 22, 12, 34, "#ff6b6b" if red else "#e9edef"); num(c, "2:1" + str(3 + int(y > 0)), w - 50, 32, 20, "#8696a0")
    c.restore()
def phone(c, x, y, k, t, mode="text", sender="अभिषेक", sub="आप", msgs=(), glitch=0., selfie_ghost=0.):
    """mode text: chat with incoming text bubbles msgs=[(text, t_in, red)]; selfie: front camera view."""
    c.save(); c.translate(x, y); c.scale(k, k)
    glow(c, 0, 0, 620, "#7fb4ff", .22)
    rr(c, -270, -520, 540, 1040, 60); fill(c, "#0a0a0c"); rr(c, -250, -500, 500, 1000, 46); fill(c, "#0f1a18")
    if mode == "text":
        c.rectangle(-250, -500, 500, 130); fill(c, "#1f2c34"); ell(c, -180, -435, 38, 38); fill(c, "#3a6a58" if sender == "अभिषेक" else "#555b60")
        deva(c, sender, -126, -420, 44, "#e9edef")
        if sub: deva(c, sub, -126 + 30 * len(sender) * .9, -420, 38, "#8696a0")
        for j in range(14): ell(c, -220 + (j * 97) % 440, -330 + (j * 151) % 760, 6, 6); fill(c, "#1b2a26")
        for i, (s, t0, red) in enumerate(msgs):
            if t >= t0: bubble(c, s, -200 + i * 140, pop(t, t0, .25), red)
    else:  # selfie: the front camera shows him, and what stands behind him
        c.save(); rr(c, -250, -500, 500, 1000, 46); c.clip()
        grad(c, -500, 500, [(0, "#2a3350"), (1, "#141a2c")], -250, 250); c.rectangle(-250, -120, 500, 8); fill(c, "#3a4566")
        c.rectangle(-250, 300, 500, 200); fill(c, "#10131f")
        if selfie_ghost > 0:   # behind his shoulder: his own face, but too pale, too still, black eyes
            c.push_group(); bust(c, "boy", 140, 10, .66, eyes=1., mouth="flat", t=0.)
            c.set_operator(kit.cairo.OPERATOR_ATOP); c.rectangle(-250, -500, 500, 1000); fill(c, "#9aa6bc", .5); c.set_operator(kit.cairo.OPERATOR_OVER)
            for d in (-1, 1): ell(c, 140 + d * 37, 30, 23, 23); fill(c, "#000000"); ell(c, 140 + d * 37 + 4, 26, 4, 4); fill(c, "#ff3030")
            c.pop_group_to_source(); c.paint_with_alpha(.9 * selfie_ghost)
        bust(c, "boy", -60, 200, .78, eyes=1.1, look=.1, mouth="flat", t=t); c.restore()
        c.arc(0, 420, 40, 0, 6.3); stroke(c, "#ffffff", 6); ell(c, 0, 420, 30, 30); fill(c, "#ffffff", .8)
        c.rectangle(-250, -500, 500, 60); fill(c, "#000000", .5); num(c, "SELFIE", 0, -470, 26, "#ffd24d")
    if glitch:
        for j in range(8): yy = -500 + ((j * 137 + int(t * 40) * 53) % 1000); c.rectangle(-250, yy, 500, 14); fill(c, "#ff2a2a", .35 * glitch)
    c.restore()
def door(c, x, y, k, t, shake=0., light=1., feet=0., knob=0.):
    c.save(); c.translate(x + shake * 8 * math.sin(t * 90), y); c.scale(k, k)
    c.rectangle(-300, -1100, 600, 1100); fill(c, "#2a1c14"); c.rectangle(-300, -1100, 600, 1100); stroke(c, "#140c08", 26)
    for yy in (-1000, -560): rr(c, -220, yy, 440, 380, 8); stroke(c, "#1a110c", 12)
    c.save(); c.translate(210, -520); c.rotate(-.5 * knob); ell(c, 0, 0, 22, 22); fill(c, "#c8a060"); c.rectangle(-6, -30, 12, 30); fill(c, "#8a6a3a"); c.restore()
    c.rectangle(-60, -760, 120, 26); fill(c, "#0d0a08")
    c.restore()
    c.rectangle(x - 300 * k, y, 600 * k, 16 * k); fill(c, "#ffd9a0", .55 * light); glow(c, x, y + 10, 300 * k, "#ffcf8a", .25 * light)
    for s in (-1, 1):
        if feet: c.rectangle(x + s * 70 * k - 34 * k, y, 68 * k, 16 * k); fill(c, "#000000", .95 * feet)
def abhi(c, x, y, k, t, eyes=1., look=0., mouth="flat", lit=1., shake=0.):
    bust(c, "boy", x + shake * 7 * math.sin(t * 61), y, k, eyes=eyes, look=look, mouth=mouth, t=t); glow(c, x, y + 120 * k, 420 * k, "#7fb4ff", .18 * lit)
def double(c, x, y, k, t, a=1.):
    """The other Abhishek: a dark silhouette, two pale eyes."""
    if a <= 0: return
    shade(c, x, y, k * 1.05, "it", "#020203", .95 * a, t=t)
    for d in (-1, 1): glow(c, x + d * 46 * k, y - 60 * k, 26 * k, "#cfe6ff", .8 * a); ell(c, x + d * 46 * k, y - 60 * k, 8 * k, 6 * k); fill(c, "#ffffff", a)
def photo(c, x, y, k, t):
    """Maa's photo on the wall, with a marigold garland."""
    c.save(); c.translate(x, y); c.scale(k, k)
    rr(c, -230, -300, 460, 600, 10); fill(c, "#3a2414"); rr(c, -200, -270, 400, 540, 6); fill(c, "#c9b994")
    c.save(); rr(c, -200, -270, 400, 540, 6); c.clip(); bust(c, "maa", 0, 20, .7, eyes=1., mouth="flat", t=0.); rr(c, -200, -270, 400, 540, 6); fill(c, "#6a5a3a", .35); c.restore()
    for i in range(23):
        a = math.pi * (i / 22); px, py = -218 * math.cos(a), -262 + 560 * math.sin(a) ** 3
        ell(c, px, py, 22, 22); fill(c, "#f39c12" if i % 2 else "#e67e22"); ell(c, px, py, 8, 8); fill(c, "#b9770e")
    c.restore()


# ------------------------------------------------------------------ scenes
MSG1 = "पीछे मुड़कर मत देखना"
def s_hook(c, t):
    p1, p2, p3 = P("hook", 1), P("hook", 2), P("hook", 3)
    if t < p2 - .05:   # the text arrives from his own number
        cam(c, lerp(1.15, 1.35, prog(t, 0, p2)), 540, 880); grad(c, -300, 2300, [(0, "#04050a"), (1, "#0a0c16")])
        g = prog(t, p1, .3) * (.5 + .5 * math.sin(t * 30)) if t > p1 else 0.
        phone(c, 540, 1000, 1.25, t, "text", msgs=[(MSG1, .5, True)], glitch=g); return
    if t < p3 - .05:   # someone at his ear
        cam(c, lerp(1.25, 1.45, prog(t, p2, p3 - p2)), 540, 760); dark_room(c, t); dark(c, .45)
        double(c, 820, 700, 1.1, t, prog(t, p2 + .4, 1.2) * .7); abhi(c, 520, 860, 1.2, t, eyes=1.1, look=.35, mouth="flat"); return
    cam(c, lerp(1.7, 1.9, prog(t, p3, 2.)), 640, 620); dark_room(c, t); dark(c, .5)   # extreme close: it is right behind him
    double(c, 760, 640, 1.15, t, 1.); abhi(c, 500, 880, 1.15, t, eyes=1.2, look=.4, mouth="o"); dark(c, .12, "#300000")
def s_selfie(c, t):
    scr, other = WT("selfie", 0, "स्क्रीन"), WT("selfie", 0, "और"); turn, empty = P("selfie", 1), WT("selfie", 1, "लेकिन")
    if t < scr - .05:   # he lifts the phone
        cam(c, lerp(1.0, 1.1, prog(t, S("selfie"), scr - S("selfie"))), 540, 1000); dark_room(c, t); dark(c, .4)
        abhi(c, 540, 980, 1.1, t, eyes=1., look=-.1); phone(c, 540, 1720, .5, t, "selfie"); return
    if t < turn - .05:  # the selfie screen: another Abhishek behind him
        cam(c, lerp(1.0, 1.25, prog(t, scr, turn - scr)), 540, 900); grad(c, -300, 2300, [(0, "#04050a"), (1, "#0a0c16")])
        phone(c, 540, 1000, 1.25, t, "selfie", selfie_ghost=prog(t, other - .2, .5)); return
    if t < empty - .05:  # he turns
        cam(c, lerp(1.0, 1.08, prog(t, turn, empty - turn)), 540, 1000); dark_room(c, t); dark(c, .45); back(c, 540, 900, 1.15, "boy"); return
    cam(c, lerp(1.0, 1.1, prog(t, empty, F("selfie") - empty)), 540, 1000); dark_room(c, t); dark(c, .5)   # nobody
    if t > WT("selfie", 1, "कोई"): deva(c, "कोई नहीं", 540, 1100, 110, "#ff3a3a", "center")
def s_msg(c, t):
    b1, b2 = P("msg", 1), P("msg", 2); cut = WT("msg", 2, "वो")
    if t < cut - .05:
        cam(c, lerp(1.1, 1.3, prog(t, S("msg"), cut - S("msg"))), 540, 900); grad(c, -300, 2300, [(0, "#04050a"), (1, "#0a0c16")])
        phone(c, 540, 1000, 1.25, t, "text", sender="अनजान नंबर", sub="", msgs=[("मैं असली अभिषेक हूँ", b1 - .15, False), ("जो तुम्हारे पीछे है", b2 - .15, True)]); return
    cam(c, lerp(1.2, 1.35, prog(t, cut, F("msg") - cut)), 540, 800); dark_room(c, t); dark(c, .45)   # and it is still there
    double(c, 790, 720, 1.1, t, .85); abhi(c, 500, 880, 1.15, t, eyes=1.15, look=0., mouth="o")
def s_maa(c, t):
    v = P("maa", 1); mw = WT("maa", 0, "माँ")
    cam(c, lerp(1.0, 1.15, prog(t, S("maa"), v - S("maa"))) if t < v else lerp(1.25, 1.45, prog(t, v, F("maa") - v)), 540, 1300 if t >= v else 1100)
    dark_room(c, t, 1600); dark(c, .4)
    door(c, 540, 1600, 1.2, t, light=1. + .25 * math.sin(t * 7) * (t > v), feet=prog(t, mw, .5))
    if t > v: glow(c, 540, 1610, 520, "#ffcf8a", .25 + .12 * math.sin(t * 6))
def s_twist(c, t):
    why, msg_t = WT("twist", 0, "क्योंकि"), P("twist", 1); g0, g1 = P("twist", 2), E_("twist", 2)
    if t < why - .05:   # he shakes
        cam(c, 1.25, 540, 800); dark_room(c, t); dark(c, .45); abhi(c, 540, 880, 1.15, t, eyes=1.2, mouth="o", shake=1.); return
    if t < msg_t - .05:  # Maa's photo, garlanded
        cam(c, lerp(1.0, 1.2, prog(t, why, msg_t - why)), 540, 820); dark_room(c, t); dark(c, .35); photo(c, 540, 800, 1.2, t)
        glow(c, 540, 800, 500, "#ffb060", .12); return
    if t < g1 + .3:      # one more message
        cam(c, lerp(1.15, 1.4, prog(t, msg_t, g1 - msg_t)), 540, 900); grad(c, -300, 2300, [(0, "#04050a"), (1, "#0a0c16")])
        phone(c, 540, 1000, 1.25, t, "text", sender="अनजान नंबर", sub="", msgs=[("मैं असली अभिषेक हूँ", -1, False), ("जो तुम्हारे पीछे है", -1, True), ("माँ को अंदर मत आने देना", g0 - .15, True)],
              glitch=prog(t, g0, .3) * .6 * (.5 + .5 * math.sin(t * 25))); return
    if t < g1 + 1.1:     # the handle turns
        cam(c, 1.9, 750, 1000); dark_room(c, t, 1600); dark(c, .45); door(c, 540, 1600, 1.2, t, feet=1., knob=prog(t, g1 + .4, .4)); return
    dark(c, 1.0)         # cut to black
def s_cta(c, t):
    cam(c, 1., 540, 960); grad(c, -300, 2300, [(0, "#020203"), (1, "#000000")])
    door(c, 540, 1500, .7, t, feet=1., light=.6)
def s_card(c, t): cam(c, 1., 540, 900); grad(c, -300, 2300, [(0, "#020203"), (1, "#000000")]); door(c, 540, 1500, .7, t, feet=1., light=.5)


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]


import audio_fx
def breath(d=2.4): x = T(d); return band(noise(x), 300, 2400) * (np.sin(np.pi * ((x % 1.2) / 1.2)) ** 3) * .7
def buzz(): x = T(.9); return np.sin(2 * np.pi * 180 * x) * (np.sin(2 * np.pi * 9 * x) > 0) * np.exp(-x / .6) * .5
def bangles(): x = T(1.2); return sum(np.sin(2 * np.pi * f * x) * np.exp(-((x - d) * 9).clip(0)) * (x > d) for f, d in ((2380, .0), (3120, .12), (2710, .3), (3550, .41))) * .18
def click(): x = T(.25); return band(noise(x), 1500, 6000) * np.exp(-x / .012) * 1.3 + np.sin(2 * np.pi * 900 * x) * np.exp(-x / .02) * .4
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, {i: [(p[0][:20], round(p[1], 1), round(p[2], 1), p[3]) for p in CUE[i]] for i in IDS}, END, TOTAL); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], WT("selfie", 0, "खड़ा", .5), [("पीछे कौन", 330, 120, "&H00FFFFFF&"), ("खड़ा है?", 480, 150, "&H002828E6&")]); sys.exit()
    kit.captions([("पार्ट 2", 190), ("पीछे मत देखना", 340)], {"पीछे", "कान", "एक", "और", "कोई", "नहीं", "असली", "माँ", "मरे", "तीन", "अंदर", "सेल्फ़ी"},
        [("पार्ट 3 चाहिए?", "Hook", 330, .15, ""), ("कमेंट करो", "Card", 480, .35, ""), ("माँ", "Card", 600, .35, r"\c&H002828E6&"), ("फ़ॉलो करो", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=2.4)
    g0, g1 = P("twist", 2), E_("twist", 2)
    ev = [(0, boom(1.6, 42), .6), (.4, buzz(), .9), (P("hook", 1), sting(), .6), (P("hook", 3) - .5, breath(1.6), 1.2), (P("hook", 3), boom(1.8, 38), .9)]
    ev += [(WT("selfie", 0, "और"), sting(), .8), (WT("selfie", 1, "कोई"), boom(1.6, 44), .7), (S("msg") + .2, buzz(), .8), (WT("msg", 2, "वो"), boom(1.4, 40), .6)]
    ev += [(S("maa"), boom(1.6, 40), .5), (P("maa", 1) - .5, bangles(), 1.0), (WT("twist", 0, "मरे"), boom(2., 34), .9), (P("twist", 1) + .3, buzz(), .8), (g0, sting(), .6),
           (g1 + .4, click(), 1.2), (g1 + 1.1, boom(2.6, 30), 1.1), (END, boom(2., 38), .6)]
    kit.mix(ev, S("twist"), hushes=(P("hook", 3), WT("selfie", 1, "लेकिन"), P("maa", 1), g1 + 1.1), seed=91); sys.exit(kit.render(a[0]))
