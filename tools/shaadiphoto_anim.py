#!/usr/bin/env python3
"""Animated flat-drawn reel "शादी की फ़ोटो" (original story, phone/chat format).
usage: HS_SAVED=1 python3 tools/shaadiphoto_anim.py <out.mp4> | --stills out.jpg t1 t2 ... | --cover out.jpg"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
from flat_kit import *
import cast
from cast import *
cast.CAST.update(chhotu=("#a9ad9b", "#5d6358", "#0f0d0c", "#b98220", "#7a5010"), bride=("#b8845a", "#6b4022", "#17100d", "#c4152b", "#f2c14e"), groom=("#9a6238", "#57341c", "#16100d", "#efe2c2", "#c9972f"), cousin=("#a8703f", "#64391c", "#17100d", "#5a7a3a", "#37501f"))
IDS, START, CUE, END, TOTAL = kit.setup("shaadiphoto", json.load(open(os.path.join(kit.HERE, "series/shaadiphoto/episodes.json"), encoding="utf-8"))["hold"])
P = lambda s, i: CUE[s][i][1]
Q = kit.q
def talking(sc, t): return any(p[3] and p[1] < t < p[2] for p in CUE[sc])
SEE1 = Q("one", 2, .45); SEE2 = P("two", 2); SEE3 = Q("three", 3, .40); FACE = Q("last", 1, .45); PING = Q("new", 0, .30); BED = Q("new", 1, .35); MINE = Q("end", 0, .52); FLASH = CUE["end"][-1][2] + .75
def garland(c, t, y=150, n=13):
    for j in range(3):
        for i in range(n): u = i / (n - 1); ell(c, -60 + 1200 * u, y + j * 70 + 120 * math.sin(math.pi * ((u * 2 + j * .5) % 1)), 25, 25); fill(c, ("#ff9d1e", "#ffd03a", "#e8552a")[(i + j) % 3])
def stage(c, t):
    grad(c, -300, 1400, [(0, "#5c1030"), (.55, "#a3264a"), (1, "#7a1a38")])
    for i in range(9): x = -100 + i * 160; c.move_to(x, -300); c.curve_to(x + 40, 300, x - 30, 800, x + 20, 1400); stroke(c, "#4a0c26", 10, .5)
    for i in range(14): x, y = (i * 173) % 1120 - 20, 200 + (i * 97) % 520; glow(c, x, y, 80, "#ffd88a", .55 + .25 * math.sin(t * 3 + i)); ell(c, x, y, 9, 9); fill(c, "#fff3cf")
    garland(c, t, 60); grad(c, 1330, 2300, [(0, "#8a2a3a"), (1, "#3a0d18")])
def me(c, x, y, k, look=0, smile=True, eyes=1.1, t=0.):  # the other one: a little too pale, always facing us
    bust(c, "chhotu", x, y, k, eyes=eyes, look=look, mouth="smile" if smile else "flat", t=t)
def party(c, t, st, live=False):
    """st 0: back row, 1: middle, 2: right behind, 3: alone"""
    stage(c, t); hop = lambda i: 0
    if st == 0: me(c, 905, 560, .44, t=t)
    for who, x, y, k in (("nana", 150, 640, .60), ("cousin", 390, 600, .56), ("dadi", 690, 620, .58)): bust(c, who, x, y, k, eyes=.9, look=8 if x < 540 else -8, mouth="smile")
    if st == 1: me(c, 880, 700, .74, t=t)
    for who, x, y, k in (("papa", 130, 900, .84), ("maa", 960 if st != 1 else 1060, 920, .84)): bust(c, who, x, y, k, eyes=.95, look=12 if x < 540 else -12, mouth="smile")
    if st == 2: me(c, 545, 690, 1.02, t=t)
    for who, x in (("groom", 350), ("bride", 735)): bust(c, who, x, 1050, .98, eyes=1, look=14 if who == "groom" else -14, mouth="smile")
    c.save(); c.translate(350, 1050); c.scale(.98, .98); c.move_to(-168, -60); c.curve_to(-190, -250, 190, -250, 168, -60); c.curve_to(80, -120, -80, -120, -168, -60); fill(c, "#d8343a"); ell(c, 0, -150, 22, 28); fill(c, "#ffd24d"); c.restore()
    c.save(); c.translate(735, 1050); c.scale(.98, .98); c.move_to(-190, 260); c.curve_to(-230, -120, -120, -236, 0, -236); c.curve_to(120, -236, 230, -120, 190, 260); c.curve_to(176, 20, 140, -130, 0, -186); c.curve_to(-140, -130, -176, 20, -190, 260); fill(c, "#c4152b"); c.set_line_cap(R); ell(c, 0, -116, 15, 20); fill(c, "#ffd24d"); c.restore()
def photo(c, t, st, stamp, draw=None):
    """A picture filling the phone, with its time"""
    c.save(); rr(c, 20, 150, 1040, 1240, 26); c.clip(); (draw or (lambda: party(c, 0, st)))(); c.restore(); rr(c, 20, 150, 1040, 1240, 26); stroke(c, "#0b0d10", 10)
def stamp(c, s, a=1.):
    if a <= 0: return
    c.save(); c.translate(540, 1300); c.scale(a, a); rr(c, -170, -62, 340, 112, 34); fill(c, "#000000", .62); c.restore(); num(c, s, 540, 1293, 84, "#ffd24d", k=a)
def phone_bg(c): grad(c, -300, 2300, [(0, "#0b1216"), (1, "#05080a")])
def bar(c, title="शादी ग्रुप"): c.rectangle(-300, -300, 1800, 450); fill(c, "#125d4f"); ell(c, 120, 74, 46, 46); fill(c, "#ffcf6a"); ell(c, 120, 60, 17, 17); fill(c, "#7a3a1c"); c.move_to(88, 104); c.curve_to(96, 76, 144, 76, 152, 104); fill(c, "#7a3a1c"); deva(c, title, 190, 96, 62, "#ffffff")
def bubble(c, x, y, w, h, col="#ffffff", k=1., left=True):
    if k < .02: return False
    c.save(); c.translate(x if left else x + w, y); c.scale(k, k); c.translate(-(x if left else x + w), -y); rr(c, x, y, w, h, 30); fill(c, col); return True
def chat(c): grad(c, -300, 2300, [(0, "#dfe6dc"), (1, "#cfd9cf")]); [(ell(c, (i * 191) % 1150, 200 + (i * 133) % 1700, 26, 26), stroke(c, "#b9c6ba", 5, .5)) for i in range(26)]
def bedroom(c, t, cold=1.): room(c, 1240, "#0f1826", "#22344c", "#1a2a3e", dado="#16222f", boards="#231a18", trim="#0b121a"); moon(c, 60, .22)
def bed(c, t, eyes=0., who=True):
    rr(c, 90, 640, 900, 300, 40); fill(c, "#4a2c18"); rr(c, 130, 800, 820, 260, 60); fill(c, "#dfe4e6")
    if who: bust(c, "boy", 540, 830, .86, eyes=eyes, look=0, mouth="flat", t=t)
    b = 6 * math.sin(t * 1.9); c.move_to(60, 1120); c.curve_to(300, 1040 + b, 780, 1040 + b, 1020, 1120); c.line_to(1120, 2400); c.line_to(-40, 2400); c.close_path(); fill(c, "#3b5a86")
    for i in range(6): c.move_to(60 - i * 12, 1240 + i * 170); c.curve_to(360, 1180 + i * 170 + b, 720, 1290 + i * 170, 1020 + i * 12, 1230 + i * 170); stroke(c, "#2a4266", 12, .8)

def zoom_to(c, t, a, x, y, z, d=.5): k = prog(t, a, d); cam(c, lerp(1, z, k), 540, 770, lerp(0, (540 - x) * z, k), lerp(0, (770 - y) * z, k))
def ring(c, t, a, x, y, r):
    k = prog(t, a, .35)
    if k > 0: c.new_sub_path(); c.arc(x, y, r, -1.4, -1.4 + 2 * math.pi * k); c.set_line_cap(R); stroke(c, "#ff2d20", 13)
def s_hook(c, t):
    phone_bg(c); c.save(); cam(c, lerp(1.0, 1.10, prog(t, 0, 5)), 800, 700); photo(c, t, 0, ""); ring(c, t, .75, 905, 575, 124); c.restore(); stamp(c, "12:00", pop(t, .25)); w = 1 - prog(t, 0, .22); w > 0 and (c.rectangle(0, 0, W, H), fill(c, "#ffffff", w))
def s_sleep(c, t):
    a = START["sleep"]; cam(c, lerp(1.0, 1.12, prog(t, a, 4)), 540, 840); bedroom(c, t); bed(c, t, eyes=.25 * (1 - prog(t, a + 1.2, .8))); ell(c, 860, 330, 120, 120); fill(c, "#e6dcc0"); ell(c, 860, 330, 104, 104); fill(c, "#faf5e4"); c.set_line_cap(R); c.move_to(860, 330); c.line_to(806, 330); stroke(c, "#1b1410", 12); c.move_to(860, 330); c.line_to(860, 250); stroke(c, "#1b1410", 8)
    c.save(); c.translate(600, 946); c.rotate(-.35); rr(c, 0, -8, 150, 16, 8); fill(c, "#f5fbff"); rr(c, 70, -4, 72, 8, 4); fill(c, "#e23b2e"); c.restore(); glow(c, 540, 800, 240, "#ff5a3c", .22 + .06 * math.sin(t * 3))
def s_group(c, t):
    a = START["group"]; cam(c, lerp(1.0, 1.06, prog(t, a, 5)), 540, 700); chat(c); bar(c); k = pop(t, a + .35)
    for i in range(3):
        if bubble(c, 60, 210 + i * 0, 10, 10, k=0): pass
    if bubble(c, 60, 230, 700, 330, k=k):
        deva(c, "चाची", 96, 296, 50, "#c0392b"); n = 4
        for j in range(4): c.save(); rr(c, 92 + (j % 2) * 318, 318 + (j // 2) * 112, 306, 102, 12); c.clip(); c.translate(92 + (j % 2) * 318, 318 + (j // 2) * 112 - 155 - 60 * (j % 2)); c.scale(.285, .285); party(c, j, 5); c.restore()
        rr(c, 410, 430, 306, 102, 12); fill(c, "#000000", .55); num(c, "+200", 563, 482, 64, "#ffffff"); c.restore()
    if bubble(c, 60, 620, 830, 250, k=pop(t, P("group", 1) - .1)): deva(c, "चाची", 96, 686, 50, "#c0392b"); deva(c, "बेटा कल तू", 96, 764, 70, "#1b2229"); deva(c, "कितना नाचा", 96, 842, 70, "#1b2229"); c.select_font_face("Hind"); c.set_font_size(72); c.move_to(452, 840); c.text_path("!!"); fill(c, "#1b2229"); c.restore()
    if t > CUE["group"][-1][2] + .1 and bubble(c, 420, 930, 600, 130, "#d6f5c6", pop(t, CUE["group"][-1][2] + .1), False): [(ell(c, 640 + i * 70, 995 - 14 * max(0, math.sin(t * 9 - i)), 15, 15), fill(c, "#6d8a66")) for i in range(3)]; c.restore()
def s_one(c, t):
    a = START["one"]; phone_bg(c); c.save(); zoom_to(c, t, P("one", 2), 776, 640, 1.95, 1.1); photo(c, t, 0, ""); ring(c, t, SEE1, 905, 575, 124); c.restore(); stamp(c, "12:00", pop(t, P("one", 1)))
def s_two(c, t): a = START["two"]; sl = 1 - prog(t, a, .25); phone_bg(c); c.save(); c.translate(1080 * sl, 0); zoom_to(c, t, SEE2, 700, 760, 1.45, .7); photo(c, t, 1, ""); c.restore(); stamp(c, "12:30", pop(t, P("two", 1)))
def s_three(c, t):
    a = START["three"]; sl = 1 - prog(t, a, .25); k = prog(t, SEE3, .5); phone_bg(c); c.save(); c.translate(1080 * sl, 0); zoom_to(c, t, P("three", 3), 545, 720, 2.1, 1.8); photo(c, t, 2, "")
    for s in (-1, 1): glow(c, 545 + s * 61, 704, 60, "#fff3c0", .7 * k)
    c.restore(); dark(c, .30 * k, "#12000a"); stamp(c, "1:00", pop(t, a + .3) * (1 - prog(t, P("three", 3), .3)))
def s_last(c, t):
    a = START["last"]; sl = 1 - prog(t, a, .25); k = prog(t, FACE, .10); sh = 14 * math.exp(-(t - FACE) * 4) * math.sin(t * 70) if t > FACE else 0; phone_bg(c); c.translate(1080 * sl + sh, 0)
    def only(): stage(c, 0); dark(c, .55, "#14000a"); k and (me(c, 540, 800, lerp(1.9, 2.15, prog(t, FACE, 2.5)), eyes=1.25, t=t), [glow(c, 540 + s * 125, 830, 130, "#fff3c0", .45) for s in (-1, 1)])
    photo(c, t, 3, "", only)
def caller(c, t, who, x0, **kw):
    c.save(); c.rectangle(x0, -300, 540, 2600); c.clip(); c.translate(x0 - 0, 0); grad(c, -300, 2300, [(0, "#22344c"), (1, "#101a28")] if who == "boy" else [(0, "#6a4a2c"), (1, "#2e1d10")], 0, 540); bust(c, who, 270, 850, .92, **kw); rr(c, 400 if who == "boy" else 60, 790, 62, 190, 18); fill(c, "#0b0d10"); hand(c, 440 if who == "boy" else 84, 930, .72, skin=CAST[who][0], line=CAST[who][1], mode="fist"); c.restore()
def s_call(c, t):
    a = START["call"]; cam(c, lerp(1.0, 1.06, prog(t, a, 5)), 540, 800); caller(c, t, "boy", 0, eyes=1.1, look=8, brow=1.3); caller(c, t, "maa", 540, eyes=1, look=-8, mouth="smile"); c.rectangle(534, -300, 12, 2700); fill(c, "#0b0d10")
def s_hall(c, t):
    a = START["hall"]; m = P("hall", 1) if len(CUE["hall"]) > 1 else a + 1.2
    if t < m - .05: cam(c, lerp(1.0, 1.12, prog(t, a, 3)), 540, 800); grad(c, -300, 2300, [(0, "#6a4a2c"), (1, "#2e1d10")]); bust(c, "maa", 540, 840, 1.36, eyes=1.15, look=0, mouth="talk" if talking("hall", t) else "flat", t=t, brow=1.2); rr(c, 100, 780, 90, 280, 24); fill(c, "#0b0d10"); hand(c, 150, 980, 1.1, skin=CAST["maa"][0], line=CAST["maa"][1], mode="fist"); return
    cam(c, lerp(1.0, 1.18, prog(t, m, 4)), 540, 820); grad(c, -300, 1400, [(0, "#060a14"), (1, "#16233a")]); c.rectangle(90, 330, 900, 1070); fill(c, "#241722"); garland(c, t, 250); c.rectangle(170, 620, 740, 780); fill(c, "#3a4046")
    for i in range(14): c.rectangle(170, 640 + i * 54, 740, 10); fill(c, "#23282d")
    rr(c, 490, 1010, 100, 90, 14); fill(c, "#c9972f"); ell(c, 540, 1010, 34, 40); stroke(c, "#8f979d", 13); rr(c, 250, 440, 580, 130, 16); fill(c, "#7a1230"); deva(c, "शादी हॉल", 540, 535, 88, "#ffd88a", "center"); grad(c, 1400, 2300, [(0, "#12181f"), (1, "#05070a")]); num(c, "1:00", 540, 820, 130, "#ffd24d", k=pop(t, Q("hall", 1, .25) if len(CUE["hall"]) > 1 else m)); dark(c, .10)
def bedshot(c, t, x=540, shadow=0.):
    """The photo: the sleeper from the foot of the bed"""
    grad(c, -300, 2300, [(0, "#142034"), (1, "#0a111c")]); bed(c, 0); glow(c, 540, 900, 900, "#dfeaff", .30)
    if shadow: shade(c, 540, 1180, 1.0, "boy", "#000000", .5 * shadow)
def s_new(c, t):
    a = START["new"]; chat(c); bar(c); k = pop(t, PING)
    if t < BED - .3:
        cam(c, 1., 540, 800); bubble(c, 60, 230, 700, 160) and (deva(c, "चाची", 96, 296, 50, "#c0392b"), deva(c, "कौन सी फ़ोटो", 96, 364, 58, "#1b2229"), c.restore())
        if bubble(c, 60, 450, 900, 800, k=k): deva(c, "नई फ़ोटो", 96, 520, 56, "#125d4f"); rr(c, 92, 550, 836, 660, 18); fill(c, "#9fb0b8"); c.new_sub_path(); c.arc(510, 880, 90, t * 5, t * 5 + 4.4); stroke(c, "#ffffff", 16); c.restore()
        return
    phone_bg(c); c.save(); cam(c, lerp(1.0, 1.14, prog(t, BED - .3, 4)), 540, 800); photo(c, t, 0, "", lambda: bedshot(c, t, shadow=prog(t, BED + 1.2, 1.2))); c.restore()
def s_end(c, t):
    a = START["end"]
    if t < MINE + 1.0:
        cam(c, lerp(1.0, 1.10, prog(t, a, 4)), 540, 700); chat(c); bar(c); bubble(c, 60, 240, 900, 620) and (c.save(), rr(c, 92, 340, 836, 490, 18), c.clip(), c.translate(92, -110), c.scale(.775, .775), bedshot(c, t), c.restore(), deva(c, "भेजने वाला", 96, 316, 56, "#125d4f"), c.restore())
        k = pop(t, MINE)
        if k > .02: c.save(); c.translate(540, 1030); c.scale(k, k); rr(c, -430, -110, 860, 220, 40); fill(c, "#c4201a"); deva(c, "मैं", -330, 46, 150, "#ffffff"); num(c, "98•••••217", 130, 4, 92, "#ffffff"); c.restore()
        return
    f = math.exp(-((t - FLASH) / .06) ** 2) if t < FLASH else math.exp(-(t - FLASH) * 3.2); u = t - FLASH; cam(c, 1.04 + .10 * prog(t, FLASH, 1.5), 540, 800, 12 * math.exp(-max(u, 0) * 4) * math.sin(t * 70) if u > 0 else 0); bedroom(c, t)
    if u < 0: dark(c, .35); bust(c, "boy", 540, 900, 1.2, eyes=1.15, look=10 * math.sin(t * 3), brow=1.5); glow(c, 540, 1250, 520, "#cfeee0", .5); rr(c, 430, 1230, 220, 400, 30); fill(c, "#0b0d10"); dark(c, .18)
    else:
        me(c, 760, 590, 1.10, eyes=1.25, t=t); rr(c, 560, 700, 130, 230, 20); fill(c, "#0b0d10"); ell(c, 596, 742, 13, 13); fill(c, "#ffffff"); glow(c, 596, 742, 420, "#ffffff", .8 * f + .15); hand(c, 690, 830, .8, mode="fist", skin="#a9ad9b", line="#5d6358"); back(c, 330, 1180, 1.25, "boy"); dark(c, .25 * (1 - f))
    if f > .02: c.identity_matrix(); c.rectangle(0, 0, W, H); fill(c, "#ffffff", clamp(f))
    if u > 1.35: c.identity_matrix(); c.rectangle(0, 0, W, H); fill(c, "#000000", prog(t, FLASH + 1.35, .4))
def s_card(c, t): phone_bg(c); c.save(); c.translate(0, 130); photo(c, t, 2, ""); c.restore(); dark(c, .62)


kit.SCENES = [(0. if i == "hook" else START[i], globals()["s_" + i]) for i in IDS] + [(END, s_card)]
def shutter(): x = T(.35); return (band(noise(x), 900, 7000) * (np.exp(-x / .012) + .8 * np.exp(-np.clip(x - .09, 0, None) / .014) * (x > .09))) * 1.3
def ping(f=1046): x = T(.8); return audio_fx.reverb((np.sin(2 * np.pi * f * x) * np.exp(-x / .10) + np.sin(2 * np.pi * f * 1.5 * x) * np.exp(-np.clip(x - .11, 0, None) / .16) * (x > .11)) * .6, .8, .3, .25)[:int(SR)]
def dhol(d): x = T(d); o = np.zeros(len(x)); [o.__iadd__(np.where(x > b, np.sin(2 * np.pi * (95 if i % 3 == 0 else 190) * (x - b)) * np.exp(-np.clip(x - b, 0, None) / .07), 0)) for i, b in enumerate(np.arange(0, d, .21))]; return band(o, 80, 900) * .6 * np.clip((d - x) * 2, 0, 1)
def tone(d): x = T(d); return np.sin(2 * np.pi * 425 * x) * ((x % 1.2) < .45) * .22
if __name__ == "__main__":
    import audio_fx
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, END); sys.exit()
    if a[0] == "--stills": kit.stills(a[1], a[2:]); sys.exit()
    if a[0] == "--cover": kit.cover(a[1], SEE3 + .9, [("ये मैं", 1450, 210, "&H00FFFFFF&"), ("नहीं हूँ", 1650, 210, "&H002828E6&")]); sys.exit()
    kit.captions([("मैं तो 9 बजे", 1430), ("घर चला गया था!", 1580)], {"नौ", "बुख़ार", "नाचा!", "पीछे…", "आगे", "मुझे", "चेहरा।", "किसने", "बंद", "सो", "मेरा", "नई"},
        [("शादी की फ़ोटो", "Hook", 400, .15, ""), ("अपनी पुरानी फ़ोटो देखो…", "Card", 560, .35, ""), ("पीछे कौन खड़ा है?", "Card", 660, .35, ""), ("कमेंट में बताओ", "Card", 1510, .9, r"\c&H0030C8FF&")], hook_end=2.5, cap_y=1500)
    ev = [(0, shutter(), 1.), (0, dhol(3.2), .55), (.75, boom(1.8, 40), .7), (START["group"] + .35, ping(), .8), (P("group", 1) - .1, ping(), .8), (START["one"], dhol(2.6), .40), (SEE1, boom(1.8, 40), .8), (START["two"], cloth(.3), .6), (SEE2, boom(1.8, 40), .8), (START["three"], cloth(.3), .6), (SEE3, boom(2.2, 36), 1.), (SEE3, sting(), .5), (START["last"], cloth(.3), .6), (FACE, sting(), 1.), (FACE, boom(2.4, 34), 1.)]
    ev += [(START["call"], tone(1.3), .7), (P("hall", 1) if len(CUE["hall"]) > 1 else START["hall"] + 1, boom(2, 38), .7), (PING, ping(880), 1.), (BED - .3, shutter(), .7), (BED + 1.2, boom(2, 36), .8), (MINE, boom(2.4, 34), 1.), (FLASH, shutter(), 1.3), (FLASH, sting(), 1.2), (FLASH, boom(2.4, 34), 1.1)]
    kit.mix(ev, START["three"], hushes=(FACE, PING, FLASH), seed=54); sys.exit(kit.render(a[0]))
