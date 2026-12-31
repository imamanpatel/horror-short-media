"""Hindi delivery POV reel: Blender frames -> 1080x1920 30 fps, Hindi captions, A/B choice with countdown, ambience (no voice yet).
python3 tools/dlv_cut.py out.mp4"""
import os, sys, math, subprocess, numpy as np, cv2, soundfile as sf
OUT = sys.argv[1]; FR = "/home/claude/b3d/dlv"; W, H, FPS, SR = 1080, 1920, 30, 48000
SHOTS = [("d1", 0, 2.0), ("d2", 2.0, 3.6), ("d3", 3.6, 5.2), ("d4", 5.2, 7.0), ("d5", 7.0, 8.6), ("d6", 8.6, 10.2), ("d7", 10.2, 12.0), ("d8", 12.0, 13.6), ("d9", 13.6, 17.0), ("d10", 17.0, 18.6), ("d11", 18.6, 20.6)]
END = SHOTS[-1][2]; N = int(round(END * FPS))
CAP = [(0.15, 1.9, "मैडम… आपका ऑर्डर।"), (2.1, 3.5, "ओह… सॉरी।"), (3.7, 5.1, "कोई बात नहीं…"), (5.3, 6.9, "घर पर… और कोई है?"), (8.7, 10.1, "आपकी रात अच्छी गुज़रे।"),
       (10.3, 11.9, "बस दो मिनट लगेंगे…"), (12.1, 13.5, "ठीक है?"), (18.7, 20.5, "दो सौ रुपये हुए।")]
CH0, CH1 = 13.6, 17.0; COUNT = [(14.2, "3"), (15.1, "2"), (16.0, "1")]
cache = {}
def frm(name, x):
    d = f"{FR}/{name}"
    if name not in cache: cache[name] = sorted(f for f in os.listdir(d) if f[0].isdigit())
    fs = cache[name]; x = min(max(x, 0), len(fs) - 1); i = int(x); k = x - i
    rd = lambda j: cv2.resize(cv2.imread(f"{d}/{fs[j]}"), (W, H), interpolation=cv2.INTER_CUBIC)
    a = rd(i); return a if k < .05 or i + 1 >= len(fs) else cv2.addWeighted(a, 1 - k, rd(i + 1), k, 0)
Y, X = np.mgrid[0:H, 0:W]; VIG = (np.clip(1.15 - .55 * (((X - W / 2) / (W / 2)) ** 2 + ((Y - H / 2) / (H / 2)) ** 2), .5, 1) * 255).astype(np.uint8); VIG = cv2.merge([VIG] * 3)
RAIN = []                                                                                     # three layers of rain streaks, scrolled down at different speeds
rr = np.random.default_rng(11)
for lay, (nn, ln_, th_, al) in enumerate(((260, 46, 1, .22), (140, 80, 2, .28), (40, 150, 3, .35))):
    img = np.zeros((H * 2, W), np.uint8)
    for _ in range(nn * 2):
        x, y = rr.integers(0, W), rr.integers(0, H * 2); cv2.line(img, (int(x), int(y)), (int(x - ln_ * .12), int(y + ln_)), 255, th_, cv2.LINE_AA)
    RAIN.append((cv2.GaussianBlur(img, (0, 0), .8 + lay * .4), al, (900, 1500, 2300)[lay]))
def rain(f, t):
    acc = np.zeros((H, W), np.float32)
    for img, al, sp in RAIN:
        o = int(t * sp) % H; acc += img[H - o:2 * H - o].astype(np.float32) * al
    r = np.clip(acc, 0, 255).astype(np.uint8); return cv2.add(f, cv2.merge([r, (r * .95).astype(np.uint8), (r * .8).astype(np.uint8)]))
def bloom(f):
    hi = cv2.threshold(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), 170, 255, cv2.THRESH_TOZERO)[1]; m = cv2.merge([hi] * 3)
    g = cv2.GaussianBlur(cv2.bitwise_and(f, m), (0, 0), 14); g2 = cv2.GaussianBlur(cv2.bitwise_and(f, m), (0, 0), 40)
    return cv2.addWeighted(cv2.add(f, cv2.convertScaleAbs(g, alpha=.6)), 1, cv2.convertScaleAbs(g2, alpha=.35), 1, 0)
def grade(f):
    x = f.astype(np.float32) / 255; x = np.clip((x - .03) / .97, 0, 1) ** 1.12                 # crush the blacks a little
    sh = (1 - x.mean(2, keepdims=True)) ** 2; x = x * (1 - .35 * sh) + sh * .35 * x * np.array([1.25, 1.12, .7])   # teal-green in the shadows (BGR)
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)
tmp = OUT + ".v.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
for i in range(N):
    t = i / FPS; k, t0, t1 = next(s for s in SHOTS if s[1] <= t < s[2] or s is SHOTS[-1])
    f = frm(k, (t - t0) * 15); f = grade(bloom(f))
    if k not in ("d5", "d10"): f = rain(f, t)                                                    # rain outside, not inside the flat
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
for a, b, c in CAP: ass.append(f"Dialogue: 1,{ts(a)},{ts(b)},C,,0,0,0,,{{\\fad(60,60)\\t(0,120,\\fscx108\\fscy108)\\t(120,240,\\fscx100\\fscy100)}}{c}")
def boxd(x0, y0, x1, y1, col, a, b, lay=0):
    ass.append(f"Dialogue: {lay},{ts(a)},{ts(b)},B,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\bord0\\shad0\\1c{col}\\fad(120,0)}}m {x0} {y0} l {x1} {y0} {x1} {y1} {x0} {y1}{{\\p0}}")
boxd(140, 1030, 940, 1130, "&H00101010&", CH0, CH1); ass.append(f"Dialogue: 3,{ts(CH0)},{ts(CH1)},B,,0,0,0,,{{\\an5\\pos(540,1080)\\fs64\\fad(120,0)}}तुम क्या करोगे?")
boxd(120, 1170, 960, 1290, "&H0040A030&", CH0 + .15, CH1, 2); ass.append(f"Dialogue: 3,{ts(CH0 + .15)},{ts(CH1)},B,,0,0,0,,{{\\an5\\pos(540,1230)\\fs62\\fad(120,0)}}A  ·  दरवाज़ा बंद करो")
boxd(120, 1320, 960, 1440, "&H003020B0&", CH0 + .3, CH1, 2); ass.append(f"Dialogue: 3,{ts(CH0 + .3)},{ts(CH1)},B,,0,0,0,,{{\\an5\\pos(540,1380)\\fs62\\fad(120,0)}}B  ·  अंदर आने दो")
for k, (a, n) in enumerate(COUNT): ass.append(f"Dialogue: 4,{ts(a)},{ts(a + .85)},N,,0,0,0,,{{\\an5\\pos(540,1560)\\t(0,150,\\fscx130\\fscy130)\\t(150,300,\\fscx100\\fscy100)}}{n}")
open(OUT + ".ass", "w").write("\n".join(ass))
# sound: hallway hum, distant city, a sting when his face fills the frame, countdown ticks, the lock
n = int((END + .1) * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(7); a = np.zeros(n)
def bp(x, lo, hi):
    X_ = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X_[(fq < lo) | (fq > hi)] = 0; return np.fft.irfft(X_, len(x))
a += .05 * np.sin(2 * np.pi * 50 * tt) + .03 * np.sin(2 * np.pi * 100 * tt) + .05 * bp(rng.normal(0, 1, n), 80, 600)
a += .06 * bp(rng.normal(0, 1, n), 300, 2500) * (.6 + .4 * np.sin(2 * np.pi * .07 * tt))
a += .12 * bp(rng.normal(0, 1, n), 1200, 9000) * (.8 + .2 * np.sin(2 * np.pi * .13 * tt))      # heavy rain
def put(x, at):
    i = int(at * SR); j = min(n, i + len(x)); a[i:j] += x[:j - i]
u = np.arange(int(2.5 * SR)) / SR
put(.55 * (np.sin(2 * np.pi * 55 * u * (1 - .3 * u / 2.5)) * np.exp(-u / .8) + .4 * bp(rng.normal(0, 1, len(u)), 1500, 6000) * np.exp(-u / .25)), 12.0)
put(.4 * np.sin(2 * np.pi * 70 * u) * np.exp(-u / .5), 0.0)
for at, _ in COUNT: v = np.arange(int(.12 * SR)) / SR; put(.5 * np.sin(2 * np.pi * 1200 * v) * np.exp(-v / .03), at)
v = np.arange(int(.4 * SR)) / SR; put(.6 * (bp(rng.normal(0, 1, len(v)), 800, 5000) * np.exp(-v / .03) + np.sin(2 * np.pi * 180 * v) * np.exp(-v / .05)), 17.6)
a = np.clip(a / max(1e-6, np.abs(a).max()) * .8, -1, 1); sf.write(OUT + ".wav", a, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", OUT + ".wav", "-vf", f"ass={OUT}.ass:fontsdir=/home/claude/horror-short-media/fonts", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
for e in (tmp, OUT + ".wav", OUT + ".ass"): os.remove(e)
print("done", OUT, END)
