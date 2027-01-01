"""Hindi delivery POV reel: Blender frames -> 1080x1920 30 fps, Hindi captions, A/B choice with countdown, ambience (no voice yet).
python3 tools/dlv_cut.py out.mp4"""
import os, sys, math, subprocess, numpy as np, cv2, soundfile as sf
OUT = sys.argv[1]; FR = "/home/claude/b3d/dlv2"; W, H, FPS, SR = 1080, 1920, 30, 48000
SHOTS = [("p1", 0, 1.4), ("p2", 1.4, 2.95), ("p4", 2.95, 4.4), ("p3", 4.4, 5.95), ("p8", 5.95, 7.0), ("p5", 7.0, 9.3), ("p6", 9.3, 11.4), ("p7", 11.4, 13.9), ("p9", 13.9, 16.0),
         ("p10", 16.0, 18.7), ("p11", 18.7, 20.5), ("p12", 20.5, 22.5), ("p13", 22.5, 24.6), ("p14", 24.6, 25.9), ("p15", 25.9, 27.9), ("p16", 27.9, 29.5), ("p17", 29.5, 31.7),
         ("p18", 31.7, 33.8), ("p19", 33.8, 35.2), ("p21", 35.2, 36.6), ("p22", 36.6, 40.0), ("p23", 40.0, 41.6)]
PAUSES = [(2.15, .9), (6.85, .7)]                                                                  # 1 s breaks after "मैम… आपका पिज़्ज़ा" and after "ये रहे आपके पैसे"
def SP(t): return t + sum(d for at, d in PAUSES if t >= at - 1e-6)
SHOTS = [("p1", 0, 1.4), ("p2", 1.4, 2.15), ("p20", 2.15, 3.05), ("p2", 3.05, 3.85, .75), ("p4", 3.85, 5.3), ("p3", 5.3, 6.85), ("p8", 6.85, 8.6)] + \
        [(k, a + 1.6, b + 1.6) for k, a, b in SHOTS[5:]]                                          # the pause after "pizza" cuts away to his silent stare, then back
OFF = 2.9                                                                                          # cold open: his scariest line first, then "कुछ देर पहले…"
SHOTS = [("c1", 0, OFF)] + [(s_[0], s_[1] + OFF, s_[2] + OFF) + tuple(s_[3:]) for s_ in SHOTS]
END = SHOTS[-1][2]; N = int(round(END * FPS)); INSIDE = ("p11", "p12", "p14", "p23")
HE, SHE, LIE = "&H0030D8FF&", "&H00FFFFFF&", "&H00FFD040&"                                              # his lines yellow, hers white, her lie in blue
CAP = [(0.0, 2.0, HE, "मैम… आपका पिज़्ज़ा।"), (2.2, 4.1, HE, "इसके… दो सौ रुपये।"), (4.4, 5.3, SHE, "थैंक यू…"), (5.45, 6.7, SHE, "ये रहे आपके पैसे।"),
       (7.0, 9.8, HE, "क्या मैं… आपका बाथरूम यूज़ कर सकता हूँ?"), (10.0, 11.45, SHE, "ओह… सॉरी…"), (11.5, 13.6, SHE, "माय टॉयलेट इज़ एक्चुअली ब्रोकन।"),
       (14.0, 15.75, HE, "ओह… कोई बात नहीं…"), (16.0, 18.75, HE, "क्या घर में… कोई और भी है?"), (18.95, 19.75, SHE, "हाँ हाँ…"), (19.9, 22.1, LIE, "आरव! हमारा ऑर्डर आ गया है…!"),
       (22.4, 24.55, SHE, "ओके… बाय बाय…"), (25.9, 27.65, HE, "किसी ने जवाब नहीं दिया…"), (28.0, 30.45, HE, "आप घर में… अकेली हो ना…?"),
       (30.7, 32.3, HE, "मैं बस दो मिनट…"), (32.5, 34.4, HE, "आपका बाथरूम यूज़ करूँगा…"), (35.4, 36.4, HE, "ठीक है?")]
CAP = [(.35, 2.75, HE, "आप घर में… अकेली हो ना…?")] + [(SP(a) + OFF, SP(b) + OFF, c, x) for a, b, c, x in CAP]
CH0, CH1 = SP(36.6) + OFF, SP(40.0) + OFF; COUNT = [(SP(a) + OFF, n) for a, n in [(37.25, "3"), (38.15, "2"), (39.05, "1")]]
STRIKES = [(0.0, 1.0), (OFF - .02, .9)] + [(SP(t) + OFF, s_) for t, s_ in [(6.75, .6), (13.7, .7), (24.7, 1.0), (30.5, .8), (34.5, 1.0)]]   # lightning: (time, strength)
def flash_env(t):
    e = 0.
    for t0, s_ in STRIKES:
        u = t - t0
        if 0 <= u < 1.2: e += s_ * (math.exp(-u / .05) + .7 * math.exp(-max(0, u - .13) / .06) * (u >= .13) + .45 * math.exp(-max(0, u - .34) / .12) * (u >= .34))
    return min(e, 1.6)
def lightning(f, e, inside):
    if e < .01: return f
    e = e * (.35 if inside else 1.)
    x = f.astype(np.float32); x = x * (1 + 1.3 * e) + e * np.array([95, 85, 70])              # cold blue-white light, lifts the shadows
    return np.clip(x, 0, 255).astype(np.uint8)
cache = {}
def frm(name, x):
    d = f"{FR}/{name}"
    if name not in cache: cache[name] = sorted(f for f in os.listdir(d) if f[0].isdigit())
    fs = cache[name]; x = min(max(x, 0), len(fs) - 1); i = int(x); k = x - i
    rd = lambda j: cv2.resize(cv2.imread(f"{d}/{fs[j]}"), (W, H), interpolation=cv2.INTER_CUBIC)
    a = rd(i); return a if k < .05 or i + 1 >= len(fs) else cv2.addWeighted(a, 1 - k, rd(i + 1), k, 0)
Y, X = np.mgrid[0:H, 0:W]; VIG = (np.clip(1.15 - .55 * (((X - W / 2) / (W / 2)) ** 2 + ((Y - H / 2) / (H / 2)) ** 2), .5, 1) * 255).astype(np.uint8); VIG = cv2.merge([VIG] * 3)
# rain: individual drops at different depths (near = big, fast, soft; far = small, faint), wind gusts that tilt it, splashes on the box top
rr = np.random.default_rng(11); ND = 650; LOOP = END                                             # periodic in LOOP so the reel loops cleanly
dep = rr.uniform(.15, 1., ND) ** 1.6; dx0 = rr.uniform(-.15, 1.15, ND) * W; ph0 = rr.uniform(0, 1, ND)
spd = (1700 + 2600 * (1 - dep)) * rr.uniform(.85, 1.15, ND)                                    # px / s
cyc = np.maximum(1, np.round(spd * LOOP / (H * 1.25)))                                          # whole number of falls per loop
spd = cyc * H * 1.25 / LOOP
def wind(t):                                                                                     # slow gusts, periodic in LOOP
    return .16 + .09 * math.sin(2 * math.pi * t / LOOP * 2 + .7) + .05 * math.sin(2 * math.pi * t / LOOP * 5 + 2.1)
BOXTOP = {"p1": 1640, "p8": 1655}
def rain(f, t, shot):
    acc = np.zeros((H // 2, W // 2), np.float32); w_ = wind(t)
    y = ((ph0 + t * spd / (H * 1.25)) % 1.) * H * 1.25 - H * .12
    x = dx0 + w_ * (y + H * .12) - w_ * H * .5
    ln = (.011 + .028 * (1 - dep)) * spd; th = np.where(dep < .3, 3, np.where(dep < .6, 2, 1))
    for i in range(ND):
        x0, y0 = x[i], y[i]; x1, y1 = x0 - w_ * ln[i], y0 - ln[i]
        if y0 < -20 or y1 > H + 20: continue
        a_ = 14 + 62 * (1 - dep[i]) if dep[i] > .3 else 45
        cv2.line(acc, (int(x1 / 2), int(y1 / 2)), (int(x0 / 2), int(y0 / 2)), a_, 1 if th[i] < 3 else 2, cv2.LINE_AA)
    acc = cv2.GaussianBlur(acc, (0, 0), .7); near = np.zeros_like(acc)
    for i in np.where(dep < .28)[0]:                                                              # the closest drops are out of focus
        x0, y0 = x[i], y[i]; x1, y1 = x0 - w_ * ln[i] * 1.4, y0 - ln[i] * 1.4
        if -40 < y0 < H + 40: cv2.line(near, (int(x1 / 2), int(y1 / 2)), (int(x0 / 2), int(y0 / 2)), 50, 4, cv2.LINE_AA)
    acc += cv2.GaussianBlur(near, (0, 0), 4)
    if shot in BOXTOP:                                                                           # splashes on the box top: a tiny crown of droplets and a ring
        yb = BOXTOP[shot] // 2; rs = np.random.default_rng(int(t * 30) // 2)
        for sp_ in range(14):
            k_ = int(t * 30) - sp_; rk = np.random.default_rng(abs(k_) * 7 + 3 + (100000 if k_ < 0 else 0)); n_ = rk.integers(1, 4)
            for _ in range(n_):
                xs = rk.uniform(.08, .92) * W / 2; age = sp_ / 30.
                if age < .18:
                    for q in range(5):
                        an = math.pi * (.15 + .7 * q / 4); r_ = 4 + 60 * age
                        cv2.circle(acc, (int(xs + r_ * math.cos(an) * 1.2), int(yb - r_ * math.sin(an) + 180 * age * age)), 1, 160 * (1 - age / .18), -1, cv2.LINE_AA)
                if age < .3: cv2.ellipse(acc, (int(xs), int(yb + 2)), (int(3 + 40 * age), int(1 + 6 * age)), 0, 0, 360, 110 * (1 - age / .3), 1, cv2.LINE_AA)
    r = cv2.resize(np.clip(acc, 0, 255), (W, H), interpolation=cv2.INTER_LINEAR)
    lum = cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 25) / 255   # drops pick up the light behind them
    r = r * (.35 + .9 * lum)
    out = f.astype(np.float32); out[..., 0] += r * .95; out[..., 1] += r * .98; out[..., 2] += r * .85
    return np.clip(out, 0, 255).astype(np.uint8)
def bloom(f):
    hi = cv2.threshold(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), 232, 255, cv2.THRESH_TOZERO)[1]; m = cv2.merge([hi] * 3)
    g = cv2.GaussianBlur(cv2.bitwise_and(f, m), (0, 0), 14); g2 = cv2.GaussianBlur(cv2.bitwise_and(f, m), (0, 0), 40)
    return cv2.addWeighted(cv2.add(f, cv2.convertScaleAbs(g, alpha=.4)), 1, cv2.convertScaleAbs(g2, alpha=.22), 1, 0)
def grade(f):
    x = f.astype(np.float32) / 255; x = np.clip((x - .03) / .97, 0, 1) ** 1.12                 # crush the blacks a little
    sh = (1 - x.mean(2, keepdims=True)) ** 2; x = x * (1 - .35 * sh) + sh * .35 * x * np.array([1.25, 1.12, .7])   # teal-green in the shadows (BGR)
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)
tmp = OUT + ".v.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
for i in range(N):
    t = i / FPS; sh_ = next(s for s in SHOTS if s[1] <= t < s[2] or s is SHOTS[-1]); k, t0 = sh_[0], sh_[1]; o_ = sh_[3] if len(sh_) > 3 else 0
    f = frm(k, (t - t0 + o_) * 15); f = grade(bloom(f)); f = lightning(f, flash_env(t), k in INSIDE)
    if k not in INSIDE: f = rain(f, t, k)                                                    # rain outside, not inside the flat
    f = cv2.multiply(f, VIG, scale=1 / 255)
    if CH0 <= t < CH1: f = cv2.addWeighted(f, .78, np.zeros_like(f), .22, 0)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
ts = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
ass = ["[Script Info]", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: C,Hind,86,&H0030D8FF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,6,2,2,60,60,560,1",
       "Style: B,Hind,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,3,0,5,0,0,0,1",
       "Style: N,Hind,110,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,5,0,5,0,0,0,1", "", "[Events]",
       "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for a, b, col, c in CAP: ass.append(f"Dialogue: 1,{ts(a)},{ts(b)},C,,0,0,0,,{{\\fad(60,60)\\1c{col}\\t(0,120,\\fscx108\\fscy108)\\t(120,240,\\fscx100\\fscy100)}}{c}")
def boxd(x0, y0, x1, y1, col, a, b, lay=0):
    ass.append(f"Dialogue: {lay},{ts(a)},{ts(b)},B,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\bord0\\shad0\\1c{col}\\fad(120,0)}}m {x0} {y0} l {x1} {y0} {x1} {y1} {x0} {y1}{{\\p0}}")
boxd(140, 1030, 940, 1130, "&H00101010&", CH0, CH1); ass.append(f"Dialogue: 3,{ts(CH0)},{ts(CH1)},B,,0,0,0,,{{\\an5\\pos(540,1080)\\fs64\\fad(120,0)}}तुम क्या करोगे?")
boxd(120, 1170, 960, 1290, "&H0040A030&", CH0 + .15, CH1, 2); ass.append(f"Dialogue: 3,{ts(CH0 + .15)},{ts(CH1)},B,,0,0,0,,{{\\an5\\pos(540,1230)\\fs62\\fad(120,0)}}A  ·  दरवाज़ा बंद करो")
boxd(120, 1320, 960, 1440, "&H003020B0&", CH0 + .3, CH1, 2); ass.append(f"Dialogue: 3,{ts(CH0 + .3)},{ts(CH1)},B,,0,0,0,,{{\\an5\\pos(540,1380)\\fs62\\fad(120,0)}}B  ·  अंदर आने दो")
ass.append(f"Dialogue: 4,{ts(OFF + .05)},{ts(OFF + 1.5)},B,,0,0,0,,{{\\an8\\pos(540,240)\\fs58\\fad(150,250)}}कुछ देर पहले…")
for k, (a, n) in enumerate(COUNT): ass.append(f"Dialogue: 4,{ts(a)},{ts(a + .85)},N,,0,0,0,,{{\\an5\\pos(540,1560)\\t(0,150,\\fscx130\\fscy130)\\t(150,300,\\fscx100\\fscy100)}}{n}")
open(OUT + ".ass", "w").write("\n".join(ass))
# sound: hallway hum, distant city, a sting when his face fills the frame, countdown ticks, the lock
n = int((END + .1) * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(7); a = np.zeros(n)
def bp(x, lo, hi):
    X_ = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X_[(fq < lo) | (fq > hi)] = 0; return np.fft.irfft(X_, len(x))
a += .05 * np.sin(2 * np.pi * 50 * tt) + .03 * np.sin(2 * np.pi * 100 * tt) + .05 * bp(rng.normal(0, 1, n), 80, 600)
a += .06 * bp(rng.normal(0, 1, n), 300, 2500) * (.6 + .4 * np.sin(2 * np.pi * .07 * tt))
gust = np.array([wind(x_) for x_ in tt[::480]]); gust = np.interp(tt, tt[::480], gust)
a += (.12 + .25 * (gust - .16)) * bp(rng.normal(0, 1, n), 1200, 9000)                           # heavy rain, louder in the gusts
for k_ in range(int(END * 30)):                                                                   # drops ticking on the box and railing
    rk = np.random.default_rng(k_ * 7 + 3)
    for _ in range(rk.integers(1, 4)):
        v_ = np.arange(int(.03 * SR)) / SR; i_ = int((k_ / 30 + rk.uniform(0, .033)) * SR); j_ = min(n, i_ + len(v_))
        a[i_:j_] += (.05 * bp(rng.normal(0, 1, len(v_)), 2500, 9000) * np.exp(-v_ / .006))[:j_ - i_]
def put(x, at):
    i = int(at * SR); j = min(n, i + len(x)); a[i:j] += x[:j - i]
u = np.arange(int(2.5 * SR)) / SR
put(.45 * (np.sin(2 * np.pi * 55 * u * (1 - .3 * u / 2.5)) * np.exp(-u / .8) + .4 * bp(rng.normal(0, 1, len(u)), 1500, 6000) * np.exp(-u / .25)), SP(35.2) + OFF)
put(.4 * np.sin(2 * np.pi * 70 * u) * np.exp(-u / .5), 0.0)
for at, _ in COUNT: v = np.arange(int(.12 * SR)) / SR; put(.5 * np.sin(2 * np.pi * 1200 * v) * np.exp(-v / .03), at)
v = np.arange(int(.4 * SR)) / SR; put(.6 * (bp(rng.normal(0, 1, len(v)), 800, 5000) * np.exp(-v / .03) + np.sin(2 * np.pi * 180 * v) * np.exp(-v / .05)), SP(40.85) + OFF)
a = a / max(1e-6, np.abs(a).max()) * .35                                                           # ambience sits under the voices
for t0, s_ in STRIKES:                                                                              # thunder: a sharp crack, then a long rolling rumble
    d_ = 0. if t0 == 0 else .12 + .25 * (1 - s_); L = int(4.0 * SR); w_ = np.arange(L) / SR; rt = np.random.default_rng(int(t0 * 100))
    crack = bp(rt.normal(0, 1, L), 250, 6000) * np.exp(-w_ / .09) * (1 + 1.5 * (rt.uniform(0, 1, L) > .995))
    mod = np.interp(w_, np.linspace(0, 4, 40), rt.uniform(.3, 1, 40))
    rumble = bp(rt.normal(0, 1, L), 22, 170) * mod * np.minimum(1, w_ / .15) * np.exp(-w_ / 1.3)
    th = .5 * crack / np.abs(crack).max() + 1.0 * rumble / np.abs(rumble).max()
    put(.55 * s_ * th / np.abs(th).max(), t0 + d_)
d0, dsr = sf.read("/home/claude/dlvvo/dialogue.wav"); dv = np.zeros(n); ln_ = d0[int(28.0 * SR):int(30.45 * SR)]
dv[int(.35 * SR):int(.35 * SR) + len(ln_)] += ln_; cuts = [0] + [int(at * SR) for at, _ in PAUSES] + [len(d0)]; pieces = []
for j in range(len(cuts) - 1):
    pieces.append(d0[cuts[j]:cuts[j + 1]])
    if j < len(PAUSES): pieces.append(np.zeros(int(PAUSES[j][1] * SR)))
b_ = np.concatenate(pieces)[:n - int(OFF * SR)]; dv[int(OFF * SR):int(OFF * SR) + len(b_)] += b_
a = a + .95 * dv / max(1e-6, np.abs(dv).max())
a = np.clip(a / max(1e-6, np.abs(a).max()) * .8, -1, 1); sf.write(OUT + ".wav", a, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", OUT + ".wav", "-vf", f"ass={OUT}.ass:fontsdir=/home/claude/horror-short-media/fonts", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
for e in (tmp, OUT + ".wav", OUT + ".ass"): os.remove(e)
print("done", OUT, END)
