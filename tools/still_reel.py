"""Cinematic reels from AI stills (week of 30 Dec 2026): Depth Anything parallax (live2d), push-ins and pans, handheld,
rain / lightning / flicker, a hit + flash on scares, big word-chunk captions, a text hook in the first second, a CTA,
then the like/share outro on a darkened last frame. 1080x1920, 30 fps.
python3 tools/still_reel.py r1 out.mp4   (images in /home/claude/w6/img/<reel>_NN.png, voice in /home/claude/w6/<reel>/voice.wav; timings from /home/claude/w6/align.py)"""
import sys, os, math, json, subprocess, tempfile
import numpy as np, cv2, soundfile as sf
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(HERE, "tools")); sys.path.insert(0, "/home/claude/w6")
import live2d
from depth import depth01
W, H, FPS = 1080, 1920, 30
R = sys.argv[1]; OUT = sys.argv[2]; WD = "/home/claude/w6"; _TJ = json.load(open(f"{WD}/timing.json")); RB = R if R in _TJ else R[:2]; TL = _TJ[RB]   # r1b = r1 story told with the Blender frames
def ln(i, k=0): return TL["lines"][i][k]
# shot: (img, t0, t1, z0, z1, (cx0, cy0), (cx1, cy1), dolly, fx)   z = zoom (1 = fill), c = image point at frame centre (0..1)
S = lambda img, t0, t1, z0=1.0, z1=1.12, c0=(.5, .5), c1=None, dolly=.6, fx=(): (img, t0, t1, z0, z1, c0, c1 or c0, dolly, fx)
REEL = {
 "r1": dict(hook="माँ के पैरों के निशान\nउल्टे थे…", cta="आखिरी सेकंड दोबारा देखो\nइसे उस दोस्त को भेजो जो रात को रसोई जाता है", rain=.8, hits=[0.05, 2.5, 16.0, 22.75, 23.6],
     shots=[S(1, 0, 1.2, 1.35, 1.1, (.6, .38)), S(2, 1.2, 2.5, 1.0, 1.25, (.5, .55)), S(0, 2.5, 3.8, 1.25, 1.45, (.35, .7), (.3, .78), .9), S(1, 3.8, 5.3, 1.0, 1.15, (.5, .45)),
            S(10, 5.3, 6.9, 1.0, 1.2, (.5, .7), (.55, .6), .9), S(2, 6.9, 8.6, 1.5, 1.7, (.45, .62)), S(2, 8.6, 10.2, 1.3, 1.5, (.55, .45)),
            S(3, 10.2, 11.9, 1.0, 1.22, (.5, .5), (.52, .42), 1.0), S(3, 11.9, 13.3, 1.35, 1.5, (.5, .4)), S(4, 13.3, 14.9, 1.0, 1.2, (.5, .5), (.56, .52), fx=("fire", "in")), S(4, 14.9, 16.0, 1.7, 1.9, (.58, .5), fx=("fire", "in")),
            S(5, 16.0, 17.6, 1.1, 1.3, (.5, .4)), S(6, 17.6, 19.1, 1.0, 1.15, (.5, .45), (.5, .4), .8), S(6, 19.1, 20.9, 1.3, 1.45, (.5, .38)),
            S(7, 20.9, 22.7, 1.05, 1.3, (.5, .42), fx=("breathe",)), S(8, 22.7, 23.6, 1.5, 1.9, (.55, .45), (.62, .4), .8, ("fire", "in")), S(9, 23.6, 25.4, 2.8, 3.4, (.63, .38), (.64, .37), .6, ("fire", "in"))]),
 "r2": dict(hook="ढाबे वाले ने 3 थालियाँ लगाईं…\nहम तो दो ही थे", cta="तीसरा कौन था? कमेंट में बताओ\nइसे उस दोस्त को भेजो जो रात में ड्राइव करता है", rain=.9, hits=[0.05, 7.8, 16.9, 21.2], lightning=[12.4],
     shots=[S(5, 0, 0.9, 1.6, 1.4, (.45, .42)), S(0, 0.9, 2.2, 1.0, 1.2, (.5, .55)), S(1, 2.2, 3.9, 1.0, 1.15, (.5, .5), (.45, .55)), S(1, 3.9, 5.6, 1.5, 1.7, (.35, .62)),
            S(4, 5.6, 7.0, 1.0, 1.2, (.5, .4)), S(3, 7.0, 8.6, 1.0, 1.2, (.5, .5)), S(3, 8.6, 9.5, 1.5, 1.7, (.5, .45)), S(2, 9.5, 11.0, 1.0, 1.15, (.5, .45)), S(2, 11.0, 12.4, 1.4, 1.55, (.62, .45)),
            S(4, 12.4, 14.0, 1.3, 1.5, (.45, .35)), S(0, 14.0, 15.6, 1.4, 1.8, (.4, .5), (.42, .48), .9), S(1, 15.6, 16.9, 1.6, 2.0, (.8, .5), (.8, .48)),
            S(5, 16.9, 18.6, 1.0, 1.25, (.5, .45), fx=("breathe",)), S(4, 18.6, 20.0, 1.6, 1.8, (.42, .3)), S(5, 20.0, 21.6, 1.5, 1.9, (.45, .4), (.45, .38), .7), S(5, 21.6, 23.3, 2.2, 2.6, (.45, .38))]),
 "r3": dict(hook="बेटा घर आ गया…\nपर वो तो हॉस्टल में था", cta="आखिरी सेकंड में उसकी आँखें देखो\nइसे अपने भाई-बहन को भेजो", rain=0, hits=[0.05, 6.0, 20.3, 21.9],
     shots=[S(8, 0, 1.0, 1.3, 1.1, (.5, .6)), S(0, 1.0, 2.5, 1.0, 1.15, (.5, .5)), S(0, 2.5, 4.2, 1.5, 1.7, (.5, .38)), S(1, 4.2, 5.9, 1.0, 1.15, (.5, .5)),
            S(3, 5.9, 7.4, 1.0, 1.15, (.5, .45)), S(4, 7.4, 8.8, 1.0, 1.15, (.55, .45)), S(4, 8.8, 10.2, 1.7, 1.9, (.58, .3)), S(3, 10.2, 11.6, 1.6, 1.8, (.45, .45)),
            S(2, 11.6, 13.3, 1.0, 1.15, (.5, .5)), S(3, 13.3, 15.1, 1.9, 2.2, (.42, .48)), S(5, 15.1, 16.9, 1.0, 1.15, (.5, .5)), S(5, 16.9, 18.3, 1.6, 1.8, (.68, .55)),
            S(6, 18.3, 19.9, 1.0, 1.15, (.5, .42)), S(7, 19.9, 21.8, 1.0, 1.2, (.5, .45)), S(8, 21.8, 23.6, 1.0, 1.2, (.5, .58)), S(8, 23.6, 25.5, 1.35, 1.6, (.5, .6))]),
 "r4": dict(hook="स्कूल के गेट पर\nदो माँ खड़ी थीं…", cta="असली माँ कौन? लाल या नीली?\nकमेंट में बताओ", rain=.8, hits=[0.05, 10.8, 15.2], lightning=[10.8, 11.3],
     shots=[S(1, 0, 1.2, 1.2, 1.05, (.5, .45)), S(2, 1.2, 2.4, 1.0, 1.15, (.5, .45)), S(0, 2.4, 4.0, 1.0, 1.15, (.5, .5)), S(1, 4.0, 5.2, 1.7, 1.9, (.4, .32)),
            S(1, 5.2, 6.8, 1.7, 1.9, (.6, .32)), S(2, 6.8, 8.4, 1.5, 1.7, (.5, .38)), S(3, 8.4, 9.4, 1.0, 1.15, (.5, .5)), S(4, 9.4, 10.6, 1.0, 1.15, (.5, .5)),
            S(0, 10.6, 12.3, 1.0, 1.2, (.5, .55)), S(5, 12.3, 13.6, 1.05, 1.2, (.42, .5), (.4, .55)), S(6, 13.6, 15.1, 1.0, 1.12, (.5, .5), (.45, .56), .5), S(3, 15.1, 16.9, 1.2, 1.4, (.5, .38)),
            S(3, 16.9, 17.8, 1.8, 2.0, (.5, .32)), S(4, 17.8, 18.8, 1.8, 2.0, (.5, .32)), S(1, 18.8, 20.4, 1.3, 1.5, (.5, .4)), S(1, 20.4, 22.0, 1.6, 1.8, (.5, .38))]),
}
B = lambda name, t0, t1, fx=(): (name, t0, t1, 1., 1., (.5, .5), (.5, .5), 0., fx)      # Blender shot: frames in <frames>/<name>/NNNN.png at 15 fps
REEL["r1b"] = dict(REEL["r1"], frames="/home/claude/b3d/w6r1b", shots=[B("a1", 0, 1.3), B("a2", 1.3, 2.5), B("a3", 2.5, 3.6), B("a4", 3.6, 5.2), B("a5", 5.2, 7.0), B("a6", 7.0, 8.6), B("a7", 8.6, 10.5),
    B("a8", 10.5, 12.8), B("a9", 12.8, 15.6, ("in",)), B("a10", 15.6, 17.7), B("a11", 17.7, 19.6), B("a12", 19.6, 21.2), B("a13", 21.2, 22.7, ("in",)), B("a14", 22.7, 24.8, ("in",))], hits=[0.05, 2.55, 15.7, 21.3, 22.75])
REEL["r3b"] = dict(REEL["r3"], frames="/home/claude/b3d/w6r3b", shots=[B(n, a, b, ("in",)) for n, a, b in (("c1", 0, 1.4), ("c2", 1.4, 3.0), ("c3", 3.0, 4.3), ("c4", 4.3, 6.0), ("c5", 6.0, 8.0), ("c6", 8.0, 9.9), ("c7", 9.9, 11.6),
    ("c8", 11.6, 13.5), ("c9", 13.5, 15.2), ("c10", 15.2, 17.8), ("c11", 17.8, 19.9), ("c12", 19.9, 21.8), ("c13", 21.8, 24.6))])
REEL["r4b"] = dict(REEL["r4"], frames="/home/claude/b3d/w6r4b", rain=.5, lightning=[10.8, 11.15], hits=[0.05, 10.8, 15.2], shots=[B(n, a, b) for n, a, b in (("d1", 0, 1.6), ("d2", 1.6, 3.6), ("d3", 3.6, 4.9), ("d4", 4.9, 6.3), ("d5", 6.3, 7.4),
    ("d6", 7.4, 9.3), ("d6b", 9.3, 10.6), ("d7", 10.6, 12.3), ("d8", 12.3, 13.6), ("d8b", 13.6, 14.8), ("d9", 14.8, 16.4), ("d10", 16.4, 18.0), ("d11", 18.0, 19.4), ("d12", 19.4, 22.0))])
REEL["ny"] = dict(gain=(1.28, 6), hook="माँ ने 4 थालियाँ\nक्यों लगाईं?", cta="अगली थाली किसकी? कमेंट करो\nइसे उसे भेजो जिसके साथ आज रात 12 बजे जागोगे", rain=0, frames="/home/claude/b3d/framesad2",
    hits=[0.05, 28.2, 29.3, 33.8], ticks=[22.9, 23.9, 24.8, 25.6, 26.6, 27.5], fw=(28.2, 29.25), eat=(31.7, 33.4),
    shots=[B(n, a, b, fx) for n, a, b, fx in (("j_thali", 0, 1.5, ()), ("h_empty", 1.5, 3.1, ()), ("k_wide", 3.1, 4.6, ()), ("i_maa", 4.6, 6.3, ()),
        ("v_abhi", 6.3, 8.1, ("mem",)), ("c_abhi2", 8.1, 9.9, ("mem",)), ("v_wide_x", 9.9, 11.6, ()), ("c_maa", 11.6, 13.0, ()), ("i_papa", 13.0, 14.2, ()), ("i_beh", 14.2, 15.5, ()),
        ("k_beh", 15.5, 17.2, ()), ("l_mithai", 17.2, 18.8, ()), ("e_maa", 18.8, 19.9, ()), ("g_clock", 19.9, 21.7, ()), ("g_wide", 21.7, 22.9, ()), ("g_clock2", 22.9, 24.2, ()),
        ("g_beh", 24.2, 25.4, ()), ("g_papa", 25.4, 26.6, ()), ("g_maa", 26.6, 27.9, ()), ("h_clock", 27.9, 29.1, ("fw",)), ("k_wide2", 29.1, 30.7, ("black",)), ("k_wide", 30.7, 32.0, ("black",)),
        ("d_maa2", 32.0, 33.6, ("dim",)), ("k_wide2", 33.6, 35.2, ("on",)), ("k_mithai", 35.2, 36.9, ()), ("j_mithai2", 36.9, 38.3, ()), ("k_maa", 38.3, 40.1, ()), ("k_papa", 40.1, 41.7, ()),
        ("l_end", 41.7, 43.3, ()), ("j_mithai", 43.3, 45.0, ()))])
REEL["r5b"] = dict(hook="कल कुर्सी पे जो बैठेगा…\nवो दादाजी नहीं होंगे", cta="तुम्हारे घर में किसी की कुर्सी खाली है? कमेंट करो\nइसे उसे भेजो जो रात को अकेला रहता है", rain=0, frames="/home/claude/b3d/w6r5b",
    hits=[0.05, 13.8, 19.7, 21.4], shots=[B(n, a, b, ("in",)) for n, a, b in (("e1", 0, 1.4), ("e2", 1.4, 2.9), ("e3", 2.9, 4.4), ("e4", 4.4, 5.9), ("e5", 5.9, 7.4), ("e6", 7.4, 9.0), ("e6b", 9.0, 10.6),
    ("e7", 10.6, 12.1), ("e8", 12.1, 13.8), ("e9", 13.8, 15.2), ("e10", 15.2, 17.2), ("e11", 17.2, 18.6), ("e11b", 18.6, 19.7), ("e12", 19.7, 21.4), ("e13", 21.4, 23.2), ("e14", 23.2, 25.2))])
REEL["r6b"] = dict(hook="रात 3 बजे माँ ने बाहर से पुकारा…\nपर माँ तो बगल में सोई थी", cta="कभी किसी ने रात को नाम लेकर पुकारा? कमेंट करो\nइसे उसे भेजो जो रात को जवाब दे देता है", rain=0, frames="/home/claude/b3d/w6r6b",
    hits=[0.05, 4.8, 11.2, 19.7], shots=[B(n, a, b, ("in",)) for n, a, b in (("f1", 0, 1.5), ("f2", 1.5, 3.3), ("f3", 3.3, 4.8), ("f5", 4.8, 6.4), ("f4", 6.4, 8.2), ("f6", 8.2, 9.6), ("f7", 9.6, 11.2),
    ("f7b", 11.2, 12.6), ("f8", 12.6, 14.4), ("f9", 14.4, 16.3), ("f10", 16.3, 17.9), ("f11", 17.9, 19.7), ("f12", 19.7, 21.6), ("f12b", 21.6, 23.6))])
REEL["ny2"] = dict(gain=(1.18, 4), hook="12 बजे दादी ने दरवाज़ा\nक्यों नहीं खोलने दिया?", cta="न्यू ईयर की रात\nदरवाज़ा मत खोलना", cta_at=37.3, rain=0, frames="/home/claude/b3d/ny2",
    hits=[0.05, 36.06, 37.85], mute=(30.0, 31.9), crack=(39.05, 540, 900),
    knocks=[3.5, 3.85, 4.2, 24.0, 24.3, 24.6, 24.9, 25.25, 25.6, 26.2, 26.5, 27.6, 27.9, 28.2, 28.5, 45.2, 45.7, 46.2], taps=[37.85, 38.45, 39.05],
    fwb=[.4, 1.1, 1.9, 2.3, 2.9, 3.6, 4.4, 5.6, 7.1, 9.0, 11.4, 13.6, 16.0, 19.1, 22.5, 26.0],
    vo2=("/home/claude/w6/el/ny2_end.mp3", 39.5, 1.0), ev2=[(39.74, 41.34, "दरवाज़ा खोलो बेटा…"), (41.94, 42.66, "मैं बाहर…"), (43.05, 44.22, "इंतज़ार कर रही हूँ…"), (44.67, 45.8, "हा हा हा…")],
    shots=[B(n, a, b, fx) for n, a, b, fx in (("n1", 0, 1.6, ()), ("n2", 1.6, 3.2, ()), ("n3", 3.2, 4.9, ()), ("n4", 4.9, 6.6, ()), ("n5", 6.6, 8.2, ()), ("n6", 8.2, 9.6, ()), ("n7", 9.6, 11.2, ()),
        ("n8", 11.2, 12.9, ()), ("n9", 12.9, 14.8, ()), ("n10", 14.8, 16.4, ()), ("n11", 16.4, 18.2, ()), ("n12", 18.2, 20.0, ()), ("n13", 20.0, 21.9, ("mem",)), ("n14", 21.9, 23.6, ()),
        ("n15", 23.6, 25.2, ()), ("n16", 25.2, 27.0, ()), ("n17", 27.0, 28.9, ()), ("n18", 28.9, 30.4, ()), ("n19", 30.4, 31.9, ()), ("m1", 31.9, 33.7, ("on",)), ("m2", 33.7, 35.6, ()), ("m3", 35.6, 37.3, ()),
        ("n20", 37.3, 39.5, ()), ("n21", 39.5, 41.3, ()), ("n22", 41.3, 43.1, ()), ("n23", 43.1, 44.9, ()), ("n24", 44.9, 46.5, ()))])
if R == "ny3":                                                                                # the tight cut: cold open on the screen knock, pauses squeezed
    _k = json.load(open("/home/claude/w6/ny3/map.json")); _f = lambda t: float(np.interp(t, [a for a, b in _k], [b for a, b in _k])); _o = REEL["ny2"]
    _sh = [B("n20", 0, 1.0, ("o8",))] + [B(s_[0], _f(s_[1]), _f(min(s_[2], 45.9)), s_[-1]) for s_ in _o["shots"]]
    REEL["ny3"] = dict(_o, shots=_sh, cta_at=_f(37.3), hits=[0.1] + [_f(h) for h in _o["hits"][1:]], mute=(_f(30.0), _f(31.9)), crack=(_f(39.05), 540, 900),
        knocks=[_f(k) for k in _o["knocks"] if k < 45.9], taps=[0.12] + [_f(k) for k in _o["taps"]], fwb=[1.0 + _f(b) - 1.0 for b in _o["fwb"]],
        vo2=(_o["vo2"][0], _f(39.5), 1.0), ev2=[(_f(a), _f(b), c) for a, b, c in _o["ev2"]])
SP = REEL[R]; SHOTS = SP["shots"]; END = SHOTS[-1][2]; OUTRO = 4.2; T = END + OUTRO; N = int(round(T * FPS))
IMG, DEP = {}, {}
def img(k):
    if k not in IMG:
        im = cv2.imread(f"{WD}/img/{R}_{k:02d}.png"); im = cv2.resize(im, (W, int(im.shape[0] * W / im.shape[1])), interpolation=cv2.INTER_AREA)
        if im.shape[0] < H: im = cv2.resize(im, (int(W * H / im.shape[0]) + 1, H), interpolation=cv2.INTER_CUBIC)
        y0 = (im.shape[0] - H) // 2; x0 = (im.shape[1] - W) // 2; im = im[y0:y0 + H, x0:x0 + W].copy()
        dp = f"{WD}/img/{R}_{k:02d}_d.png"
        if os.path.exists(dp): d = cv2.resize(cv2.imread(dp, 0), (W, H)).astype(np.float32) / 255.
        else: d = depth01(im); cv2.imwrite(dp, (d * 255).astype(np.uint8))
        IMG[k] = im; DEP[k] = cv2.GaussianBlur(d, (0, 0), 5)
    return IMG[k], DEP[k]
# ------------------------------------------------------------------ overlays
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = cv2.merge([np.clip((1.06 - .62 * (((xx / W - .5) * 1.15) ** 2 + ((yy / H - .47) * .95) ** 2) ** .9 * 1.9) * 255, 70, 255).astype(np.uint8)] * 3)
rg = np.random.default_rng(1); GR = [np.clip(cv2.GaussianBlur(rg.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * 6, -40, 40) for _ in range(3)]
x_ = np.arange(256) / 255.; LUT = np.stack([np.clip(255 * (x_ ** e * g + o), 0, 255) for e, g, o in ((.86, 1.08, .02), (.92, 1.06, .005), (.95, 1.10, 0.))], -1).astype(np.uint8)[:, None, :]
RD = np.random.default_rng(7).random((420, 4))
def rain(t, amt):
    q = np.zeros((H // 2, W // 2), np.uint8)
    for x, y, s, l in RD:
        yy_ = ((y + t * (1.6 + 1.2 * s)) % 1.1 - .05) * H / 2; xx_ = ((x + t * .08) % 1.) * W / 2; L = 10 + 26 * l
        cv2.line(q, (int(xx_), int(yy_)), (int(xx_ - L * .12), int(yy_ - L)), int(90 + 120 * s), 1, cv2.LINE_AA)
    q = cv2.resize(cv2.GaussianBlur(q, (0, 0), .7), (W, H)); q = cv2.convertScaleAbs(q, alpha=amt); return cv2.merge([q, q, cv2.convertScaleAbs(q, alpha=.85)])
def hitk(t): return max([0.] + [math.exp(-(t - h) * 7) for h in SP["hits"] if h <= t < h + .8])
CRK = None
if SP.get("crack"):                                                                           # cracked phone glass where she knocked
    _, cx_, cy_ = SP["crack"]; m_ = np.zeros((H, W), np.uint8); hl = np.zeros((H, W), np.uint8); rc = np.random.default_rng(5)
    for k in range(14):
        a_ = k / 14 * 2 * math.pi + rc.normal(0, .15); x_, y_ = cx_, cy_; Lk = rc.uniform(160, 520)
        while math.hypot(x_ - cx_, y_ - cy_) < Lk:
            a_ += rc.normal(0, .25); nx, ny = x_ + 28 * math.cos(a_), y_ + 28 * math.sin(a_); cv2.line(m_, (int(x_), int(y_)), (int(nx), int(ny)), 230, 1, cv2.LINE_AA); cv2.line(hl, (int(x_) + 2, int(y_) + 1), (int(nx) + 2, int(ny) + 1), 200, 1, cv2.LINE_AA)
            if rc.random() < .08: b_ = a_ + rc.choice([-1, 1]) * rc.uniform(.6, 1.2); cv2.line(m_, (int(nx), int(ny)), (int(nx + 90 * math.cos(b_)), int(ny + 90 * math.sin(b_))), 255, 1, cv2.LINE_AA)
            x_, y_ = nx, ny
    for r in (40, 75, 120): cv2.ellipse(m_, (cx_, cy_), (r, int(r * .9)), 0, 0, 360, 200, 1, cv2.LINE_AA)
    cv2.circle(m_, (cx_, cy_), 22, 255, -1, cv2.LINE_AA)
    CRK = (cv2.merge([cv2.GaussianBlur(m_, (0, 0), .7)] * 3), cv2.merge([cv2.GaussianBlur(hl, (0, 0), .8)] * 3))
BF = {}
def bframe(name, x):
    """Blender frame at fractional index x (15 fps source), blended between neighbours, filled to 1080x1920."""
    d = f"{SP['frames']}/{name}"
    if name not in BF: BF[name] = sorted(f for f in os.listdir(d) if f[0].isdigit())
    fs = BF[name]; x = min(max(x, 0), len(fs) - 1); i = int(x); k = x - i
    rd = lambda j: cv2.resize(cv2.imread(f"{d}/{fs[j]}"), (W, H), interpolation=cv2.INTER_CUBIC)
    a = rd(i); return a if k < .05 or i + 1 >= len(fs) else cv2.addWeighted(a, 1 - k, rd(i + 1), k, 0)
def frame(i):
    t = i / FPS; tt = min(t, END - .001); s_ = next(s for s in SHOTS if s[1] - 1e-6 <= tt < s[2] - 1e-6)
    if "frames" in SP:
        k, t0, t1, *_r, fx = s_; hk = hitk(t); r_ = np.random.default_rng(i)
        f = bframe(k, (tt - t0) * 15 + sum(float(x[1:]) for x in fx if isinstance(x, str) and x[:1] == "o" and x[1:].replace(".", "").isdigit()))
        if "gain" in SP: f = cv2.convertScaleAbs(f, alpha=SP["gain"][0], beta=SP["gain"][1])
        if "mem" in fx:                                                                    # memory: warm, soft, flash in
            g = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); f = cv2.addWeighted(cv2.addWeighted(f, .35, g, .65, 0), .85, cv2.GaussianBlur(f, (0, 0), 6), .35, 12)
            f = cv2.add(f, (0, 18, 40, 0)); f = cv2.addWeighted(f, 1, np.full_like(f, 255), max(0, .8 - (tt - t0) * 3), 0)
        if "fw" in fx:                                                                     # fireworks through the window light up the room
            ph = (tt - t0) * 4; col = [(40, 60, 255), (255, 120, 40), (60, 255, 120), (255, 60, 220)][int(ph) % 4]; a_ = max(0, 1 - (ph % 1) * 2.5) * .55
            f = cv2.addWeighted(f, 1, np.full_like(f, col), a_, 0)
        if "black" in fx: f = cv2.convertScaleAbs(f, alpha=.035 + .02 * (r_.random() < .08))
        if "dim" in fx: f = cv2.convertScaleAbs(f, alpha=.32 + .1 * math.sin(tt * 40))
        if "on" in fx: f = cv2.addWeighted(f, 1, np.full_like(f, 255), max(0, .9 - (tt - t0) * 4), 0)
        if hk > .05: f = cv2.warpAffine(f, np.float32([[1.03, 0, hk * 22 * r_.normal() - 16], [0, 1.03, hk * 22 * r_.normal() - 29]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        return finish(f, i, t, fx, hk)
    k, t0, t1, z0, z1, c0, c1, dolly, fx = s_; u = (tt - t0) / max(t1 - t0, .1); u = u * u * (3 - 2 * u) * .55 + u * .45
    im, d = img(k); hk = hitk(t); r_ = np.random.default_rng(i)
    sx, sy = 4 * math.sin(t * 1.1) + 3 * math.sin(t * 2.3) + hk * 22 * r_.normal(), 3 * math.sin(t * .9 + 1) + 2 * math.sin(t * 1.9) + hk * 22 * r_.normal()
    z = z0 + (z1 - z0) * u; cx = c0[0] + (c1[0] - c0[0]) * u; cy = c0[1] + (c1[1] - c0[1]) * u
    par = (40 * math.sin(t * .6 + k), 18 * math.sin(t * .45 + k))
    f = live2d.live(f"{R}{k}", im, d, t, z * 1.07, cx, cy, sx, sy, par, dolly * u * .35, fx)
    return finish(f, i, t, fx, hk)
def finish(f, i, t, fx, hk):
    if t >= END: f = cv2.convertScaleAbs(cv2.GaussianBlur(f, (0, 0), 3), alpha=.42)
    f = cv2.LUT(f, LUT)
    if SP.get("rain") and "in" not in fx: f = cv2.add(f, rain(t, SP["rain"]))
    sm = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hi = cv2.subtract(sm, (150, 150, 150, 0)); f = cv2.add(f, cv2.resize(cv2.convertScaleAbs(cv2.GaussianBlur(hi, (0, 0), 12), alpha=.9), (W, H)))
    for lt in SP.get("lightning", []):
        if lt <= t < lt + .35: f = cv2.convertScaleAbs(f, alpha=1 + 1.6 * math.exp(-(t - lt) * 14), beta=40 * math.exp(-(t - lt) * 14))
    if hk > .4 and .2 < max(h for h in SP["hits"] if h <= t) and t - max(h for h in SP["hits"] if h <= t) < .08: f = cv2.addWeighted(f, .45, np.full_like(f, 255), .55, 0)
    if SP.get("crack") and t >= SP["crack"][0]: f = cv2.subtract(f, CRK[0]); f = cv2.add(f, CRK[1])
    f = cv2.multiply(f, VIG, scale=1 / 255); g = GR[i % 3]; f = np.clip(f.astype(np.float32) + g[..., None], 0, 255).astype(np.uint8)
    return f
# ------------------------------------------------------------------ captions (ASS)
ts = lambda x: f"0:{int(x // 60):02d}:{x % 60:05.2f}"
TXT = json.load(open(f"{WD}/scripts.json"))[RB]
def chunks(text, n=3):
    w = text.replace("—", " — ").split(); out = []; cur = []
    for x in w:
        cur.append(x)
        if len(cur) >= n or x.endswith(("…", "।", "!", "?", ",")): out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    return [c for c in out if c.strip("— ")]
ev = []
UNITS = [(a, b, x) for a, b, _, x in TL["phr"]] if "phr" in TL else [(a, b, x) for (a, b), x in zip(TL["lines"], TXT)]
for a, b, text in UNITS:
    cs = chunks(text); L = sum(len(c) for c in cs); t = a
    for c in cs:
        d = (b - a) * len(c) / L; ev.append(f"Dialogue: 1,{ts(t)},{ts(t + d)},C,,0,0,0,,{{\\fad(40,40)\\t(0,120,\\fscx112\\fscy112)\\t(120,240,\\fscx100\\fscy100)}}{c}"); t += d
for a_, b_, c_ in SP.get("ev2", []): ev.append(f"Dialogue: 1,{ts(a_)},{ts(b_)},C,,0,0,0,,{{\\fad(40,40)\\c&H002020FF&\\t(0,120,\\fscx112\\fscy112)\\t(120,240,\\fscx100\\fscy100)}}{c_}")
hk_ = SP["hook"].replace("\n", "\\N"); cta = SP["cta"].replace("\n", "\\N")
ass = f"""[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Hind,116,&H0000E6FF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,9,4,2,60,60,430,1
Style: Q,Hind,128,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,1,11,6,8,50,50,260,1
Style: E,Hind,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,1,7,4,5,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 2,{ts(0)},{ts(2.6)},Q,,0,0,0,,{{\\fad(0,250)\\t(0,160,\\fscx116\\fscy116)\\t(160,320,\\fscx100\\fscy100)}}{hk_}
Dialogue: 2,{ts(SP.get('cta_at', TL['end']))},{ts(END)},Q,,0,0,0,,{{\\fad(150,100)\\fs84\\c&H0030D8FF&}}{cta}
Dialogue: 0,{ts(END)},{ts(T)},E,,0,0,0,,{{\\pos(540,820)\\fad(200,0)\\c&H0030C8FF&\\fs92}}अगली कहानी के लिए फ़ॉलो करो
Dialogue: 0,{ts(END + .3)},{ts(T)},E,,0,0,0,,{{\\pos(540,980)\\fad(200,0)\\c&H002828E6&}}पसंद आया तो लाइक करें
Dialogue: 0,{ts(END + .6)},{ts(T)},E,,0,0,0,,{{\\pos(540,1100)\\fad(200,0)}}और दोस्तों के साथ शेयर करें
""" + "\n".join(ev) + "\n"
tmp = tempfile.mkdtemp(); open(f"{tmp}/c.ass", "w", encoding="utf-8").write(ass)
# ------------------------------------------------------------------ sound: voice + drone + rain + hits + outro
SR = 48000; v, vsr = sf.read(f"{WD}/{RB}/voice.wav")
if v.ndim > 1: v = v.mean(1)
v = np.interp(np.arange(int(len(v) * SR / vsr)) / SR, np.arange(len(v)) / vsr, v); n = int(T * SR); a = np.zeros(n); a[:min(n, len(v))] += v[:n] * .95
tt = np.arange(n) / SR; rn = np.random.default_rng(3)
drone = .05 * np.sin(2 * np.pi * 55 * tt) + .035 * np.sin(2 * np.pi * 82.4 * tt + np.sin(tt * .7)) + .02 * np.sin(2 * np.pi * 110 * tt) * (1 + np.sin(tt * .3)); dm = np.ones(n)
if "mute" in SP: m0, m1 = SP["mute"]; dm[int(m0 * SR):int(m1 * SR)] = np.clip(np.abs(tt[int(m0 * SR):int(m1 * SR)] - (m0 + m1) / 2) * 0, 0, 0) + .0
a[:int(END * SR)] += (drone * dm)[:int(END * SR)]
if SP.get("rain"):
    nz_ = rn.normal(0, 1, n); k_ = np.ones(9) / 9; nz_ = np.convolve(nz_, k_, "same") - np.convolve(nz_, np.ones(80) / 80, "same"); a[:int(END * SR)] += .05 * SP["rain"] * nz_[:int(END * SR)]
for h in SP["hits"] + SP.get("lightning", []):
    i0 = int(h * SR); L = int(1.6 * SR); e = np.exp(-np.arange(L) / SR * 3.2); boom = (np.sin(2 * np.pi * (48 - 18 * np.arange(L) / L) * np.arange(L) / SR) * .55 + rn.normal(0, 1, L) * .18 * np.exp(-np.arange(L) / SR * 14)) * e
    a[i0:i0 + L] += boom[:max(0, min(L, n - i0))]
def bp(x, lo, hi):
    X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X[(fq < lo) | (fq > hi)] = 0; return np.fft.irfft(X, len(x))
def put(x, at):
    i0 = int(at * SR); e = min(n, i0 + len(x)); a[i0:e] += x[:e - i0]
for tk in SP.get("ticks", []):                                                               # clock ticks on the countdown
    u = np.arange(int(.08 * SR)) / SR; put(.5 * bp(rn.normal(0, 1, len(u)), 2000, 6000) * np.exp(-u / .01), tk)
if "fw" in SP:                                                                               # fireworks: crackle + thumps
    t0, t1 = SP["fw"]
    for k in range(int((t1 - t0) * 4)):
        u = np.arange(int(.6 * SR)) / SR; put(.45 * np.sin(2 * np.pi * 60 * u) * np.exp(-u / .12) + .25 * bp(rn.normal(0, 1, len(u)), 1500, 8000) * np.exp(-u / .25) * (rn.random(len(u)) < .3), t0 + k * .25)
if "eat" in SP:                                                                              # someone eating in the dark
    t0, t1 = SP["eat"]; tq = t0
    while tq < t1:
        u = np.arange(int(.09 * SR)) / SR; put(.22 * bp(rn.normal(0, 1, len(u)), 800, 5000) * np.exp(-u / .03), tq); tq += .16 + .12 * rn.random()
for kt in SP.get("knocks", []):                                                             # knuckles on a wooden door
    u = np.arange(int(.25 * SR)) / SR; put(.75 * (np.sin(2 * np.pi * 120 * u) * np.exp(-u / .035) + .6 * bp(rn.normal(0, 1, len(u)), 200, 1800) * np.exp(-u / .02)), kt)
for kt in SP.get("taps", []):                                                               # knuckles on the phone glass, right in your ear
    u = np.arange(int(.35 * SR)) / SR; put(.9 * (bp(rn.normal(0, 1, len(u)), 1800, 9000) * np.exp(-u / .012) + .8 * np.sin(2 * np.pi * 90 * u) * np.exp(-u / .06)), kt)
for k, bt in enumerate(SP.get("fwb", [])):                                                  # fireworks outside, distant after the first burst
    u = np.arange(int(1.2 * SR)) / SR; g_ = .5 if bt < 6 else .22; put(g_ * (np.sin(2 * np.pi * 55 * u) * np.exp(-u / .15) + .5 * bp(rn.normal(0, 1, len(u)), 1500, 7000) * np.exp(-u / .4) * (rn.random(len(u)) < .25)), bt)
if "vo2" in SP:                                                                              # the woman's voice at the end, with a little room echo
    pth, at, g_ = SP["vo2"]; w2, sr2 = sf.read(pth); w2 = w2.mean(1) if w2.ndim > 1 else w2; w2 = np.interp(np.arange(int(len(w2) * SR / sr2)) / SR, np.arange(len(w2)) / sr2, w2)
    ec = w2.copy()
    for dl, gg in ((.09, .35), (.21, .2), (.37, .1)): d_ = int(dl * SR); ec[d_:] += gg * w2[:-d_]
    put(g_ * 1.3 * ec, at)
o, osr = sf.read(os.path.join(HERE, "assets/outro/like_share_niraj.mp3")); o = o.mean(1) if o.ndim > 1 else o; o = np.interp(np.arange(int(len(o) * SR / osr)) / SR, np.arange(len(o)) / osr, o)
i0 = int(END * SR); a[i0:i0 + len(o)] += o[:max(0, n - i0)] * 1.0
a = a / max(1e-6, np.abs(a).max()) * .93; sf.write(f"{tmp}/a.wav", a.astype(np.float32), SR)
# ------------------------------------------------------------------ encode
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{tmp}/a.wav",
                      "-vf", f"ass={tmp}/c.ass:fontsdir={HERE}/fonts", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); print("done", OUT, round(T, 2))
