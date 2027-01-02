"""कौआ reel: grade the Blender frames, captions, and a fully synthesised sound design.  python3 kw_cut.py out.mp4 [voice.wav]
Shot frames come from /home/claude/b3d/kw/<shot>/NNNN.png at 15 fps; output is 1080x1920 @ 30 fps."""
import sys, os, glob, math, subprocess, json, numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__) + "/b3d")
FR = "/home/claude/b3d/kw"; OUT = sys.argv[1]; VOICE = sys.argv[2] if len(sys.argv) > 2 else None
FPS, W, H, SR = 30, 1080, 1920, 48000
TL = [("k1", 0.0, 2.0), ("k2", 2.0, 3.8), ("k3", 3.8, 5.4), ("k4", 5.4, 7.0), ("k5", 7.0, 8.6), ("k6", 8.6, 10.2), ("k7", 10.2, 11.2),
      ("k8", 11.2, 13.2), ("k9", 13.2, 14.6), ("k10", 14.6, 16.4), ("k11", 16.4, 18.2), ("k12", 18.2, 19.6), ("k13", 19.6, 21.2), ("k14", 21.2, 22.8),
      ("k15", 22.8, 24.6), ("k16", 24.6, 26.0), ("k17", 26.0, 28.2), ("k18", 28.2, 29.8), ("k19", 29.8, 31.6), ("k20", 31.6, 33.0)]
END = TL[-1][2]; N = int(round(END * FPS))
MORNING = ("k19", "k20")
# ------------------------------------------------------------------ picture
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W * .7)) ** 2 + ((yy - H * .46) / (H * .62)) ** 2); VIG = np.clip(1.1 - .6 * r ** 2, .3, 1.)[..., None].astype(np.float32)
cache = {}
def frm(k, i):
    fs = cache.get(k) or cache.setdefault(k, sorted(glob.glob(f"{FR}/{k}/*.png")))
    return cv2.imread(fs[max(0, min(len(fs) - 1, int(i)))])
rng = np.random.default_rng(3)
tmp = "/tmp/kw_v.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
for i in range(N):
    t = i / FPS; k, t0, t1 = next(s for s in TL if s[1] <= t < s[2] or s is TL[-1])
    im = cv2.resize(frm(k, (t - t0) * 15), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    hi = np.clip(im - 190, 0, 255); im += .5 * cv2.GaussianBlur(hi, (0, 0), 20) + .3 * cv2.GaussianBlur(hi, (0, 0), 5)
    lum = im.mean(2, keepdims=True) / 255
    if k in MORNING: im = (im - 8) * 1.1
    else: im = (im - 4) * 1.22; im = im + (1 - lum) * np.array([12, 5, -4])                # BGR: cold shadows, the diya stays warm
    hsv = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.22, 0, 255)
    im = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) * VIG
    if k == "k20" and t > 32.55: im *= max(0., 1 - (t - 32.55) / .45) ** 2                     # the crow fills the lens, snap to black, loop
    im += rng.normal(0, 3., (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    p.stdin.write(np.clip(im, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
# ------------------------------------------------------------------ captions (timed to the shots until the voice is in)
ts = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
CAP = json.load(open(OUT + ".caps.json")) if os.path.exists(OUT + ".caps.json") else [
    (2.05, 3.7, "हमारे घर का अजीब नियम है…"), (3.7, 5.4, "हर अमावस… हर ज़िंदा इंसान के नाम की थाली।"), (5.4, 7.0, "कौआ आया… सबकी थाली खाई…"),
    (7.0, 8.6, "मेरी थाली के पास आया…"), (8.6, 10.2, "मेरी आँखों में देखा…"), (10.2, 11.2, "और उड़ गया।"), (11.3, 13.2, "बेटा… आज रात दरवाज़ा मत खोलना।"),
    (13.2, 14.6, "रात तीन बजे…"), (14.6, 16.4, "मेरे तकिए पर एक काला पंख पड़ा था।"), (16.4, 18.2, "खिड़की पर वही कौआ बैठा था…"), (18.2, 19.6, "बिना आवाज़ के… मुझे घूरता हुआ।"),
    (19.6, 21.2, "तभी दरवाज़ा खटका… मम्मी मेरा नाम पुकार रही थीं…"), (21.2, 22.8, "दादी ने मना किया था… फिर भी मैंने दरवाज़ा खोल दिया।"),
    (22.8, 26.0, "मम्मी मेरे पास से गुज़र गईं… जैसे मैं वहाँ था ही नहीं।"), (26.0, 28.3, "वो मेरे बिस्तर के पास बैठकर रोने लगीं… बिस्तर पर मैं लेटा था।"), (28.5, 29.7, "ठंडा।"),
    (29.9, 32.2, "उस सुबह… कौए ने मेरी थाली भी खा ली।")]
ass = ["[Script Info]", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: C,Hind,94,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,6,2,2,70,70,520,1",
       "Style: H,Hind,122,&H0000E1FF,&H00FFFFFF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,8,3,8,50,50,250,1", "", "[Events]",
       "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
ass.append(f"Dialogue: 2,{ts(0)},{ts(2.25)},H,,0,0,0,,{{\\fad(0,150)\\t(0,180,\\fscx106\\fscy106)\\t(180,320,\\fscx100\\fscy100)}}कौए ने सबकी थाली खाई…\\Nसिर्फ़ मेरी छोड़ दी")
for a, b, c in CAP: ass.append(f"Dialogue: 1,{ts(a)},{ts(b)},C,,0,0,0,,{{\\fad(70,70)}}{c}")
open(OUT + ".ass", "w").write("\n".join(ass) + "\n")
# ------------------------------------------------------------------ sound: everything synthesised
n = int(END * SR); t = np.arange(n) / SR; out = np.zeros(n); R = np.random.default_rng(11)
def bp(x, lo, hi):
    X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X[(fq < lo) | (fq > hi)] = 0; return np.fft.irfft(X, len(x))
def put(x, at, g=1.):
    i = int(at * SR); j = min(n, i + len(x))
    if 0 <= i < n: out[i:j] += g * x[:j - i]
def norm(x): return x / (np.abs(x).max() + 1e-9)
def seg(a, b): return (t >= a) & (t < b)
def caw(dur=.42, f0=560, rough=1.):
    L = int(dur * SR); w = np.arange(L) / SR; u = w / dur
    f = f0 * (1 + .25 * np.sin(math.pi * u) - .18 * u) * (1 + .02 * R.normal(0, 1, L).cumsum() / np.sqrt(np.arange(1, L + 1)))
    ph = 2 * math.pi * np.cumsum(f) / SR; src = sum(np.sin(k * ph) / k ** .6 for k in range(1, 14))             # harsh, buzzy source
    src *= 1 + .6 * rough * np.sin(2 * math.pi * 73 * w)                                          # throat rattle
    v = sum(g * bp(src, c * .85, c * 1.18) for c, g in ((1050, 1.), (1750, .8), (2900, .45)))       # "kaa" formants
    v += .25 * bp(R.normal(0, 1, L), 1500, 5000)
    env = np.minimum(1, w / .012) * np.exp(-((u - .35) / .5) ** 2) ; return np.tanh(2.2 * norm(v) * env)
def croak(dur=.5): x = caw(dur, 260, 1.6); return bp(x, 120, 2200)
def clink(f0=2300):
    L = int(.9 * SR); w = np.arange(L) / SR; return sum(np.sin(2 * math.pi * f0 * m * w) * np.exp(-w / (.35 / m)) * g for m, g in ((1, 1), (2.76, .5), (5.4, .25), (8.9, .12)))
def tap(): L = int(.06 * SR); w = np.arange(L) / SR; return bp(R.normal(0, 1, L), 900, 6000) * np.exp(-w / .008)
def knockk(): L = int(.35 * SR); w = np.arange(L) / SR; return bp(R.normal(0, 1, L), 50, 700) * np.exp(-w / .035) + .6 * np.sin(2 * math.pi * 95 * w) * np.exp(-w / .06)
def whoosh(dur, lo=150, hi=2200):
    L = int(dur * SR); w = np.arange(L) / SR; return bp(R.normal(0, 1, L), lo, hi) * np.sin(math.pi * w / dur) ** 2
def flaps(dur, rate=7.):
    L = int(dur * SR); w = np.arange(L) / SR; return bp(R.normal(0, 1, L), 90, 1400) * (np.maximum(0, np.sin(2 * math.pi * rate * w)) ** 4)
def creak(dur):
    L = int(dur * SR); w = np.arange(L) / SR; fr = 180 + 120 * np.sin(2 * math.pi * .7 * w) + 30 * R.normal(0, 1, L).cumsum() / np.sqrt(np.arange(1, L + 1))
    pulses = (np.sin(2 * math.pi * np.cumsum(fr) / SR) > .96).astype(float); return bp(np.convolve(pulses, np.exp(-np.arange(300) / 40), "same"), 300, 3500) * np.sin(math.pi * w / dur)
def tick(): L = int(.12 * SR); w = np.arange(L) / SR; return bp(R.normal(0, 1, L), 1800, 7000) * np.exp(-w / .006) + .4 * np.sin(2 * math.pi * 3100 * w) * np.exp(-w / .02)
def bell():
    L = int(3.5 * SR); w = np.arange(L) / SR; return sum(np.sin(2 * math.pi * f * w + R.uniform(0, 6)) * np.exp(-w / d) * g for f, d, g in ((523, 2.2, 1), (1047, 1.4, .5), (1394, 1.1, .35), (1870, .7, .25), (2790, .4, .15)))
def boom(): L = int(1.6 * SR); w = np.arange(L) / SR; return np.sin(2 * math.pi * (32 + 40 * np.exp(-w / .1)) * w) * np.exp(-w / .45)
# beds
wind = bp(R.normal(0, 1, n), 80, 700) * np.interp(t, np.linspace(0, END, 14), R.uniform(.4, 1., 14))
cr = np.zeros(n)                                                                                   # crickets on the roof at night
for k in range(int(11.2 * 3.1)):
    a = k / 3.1 + R.uniform(0, .05); L = int(.09 * SR); w = np.arange(L) / SR; ch = np.sin(2 * math.pi * 4300 * w) * (np.sin(2 * math.pi * 45 * w) > 0) * np.sin(math.pi * w / .09)
    put_i = int(a * SR); cr[put_i:put_i + L] += ch[:max(0, min(L, n - put_i))] * R.uniform(.4, 1)
hum = (np.sin(2 * math.pi * 50 * t) + .5 * np.sin(2 * math.pi * 100 * t) + .2 * bp(R.normal(0, 1, n), 2000, 6000)) * seg(11.2, 13.2)
drone = sum(np.sin(2 * math.pi * f * t + R.uniform(0, 6)) for f in (55., 58.3, 82.4, 87.3)) * (.35 + .65 * np.clip((t - 2) / 30, 0, 1))
birds = np.zeros(n)
for k in range(14):                                                                                # morning sparrows
    a = 29.8 + R.uniform(0, 3.1); L = int(.11 * SR); w = np.arange(L) / SR; f = R.uniform(3000, 5200) + 2500 * w / .11
    i = int(a * SR); birds[i:i + L] += (np.sin(2 * math.pi * np.cumsum(f) / SR) * np.sin(math.pi * w / .11))[:max(0, min(L, n - i))] * R.uniform(.3, 1)
breath = bp(R.normal(0, 1, n), 300, 2400) * np.maximum(0, np.sin(2 * math.pi * .75 * t)) ** 2 * seg(16.4, 19.6)
night = seg(0, 11.2)
out += norm(wind) * .16 * (night + .5 * seg(14.6, 29.8)) + norm(cr) * .05 * night + norm(hum) * .05 + norm(drone) * .11 * (t < 29.8) + norm(birds) * .12 + norm(breath) * .06
# events
put(caw(.46, 600) * .85, 0.0); put(boom() * .6, 0.0)                                                # hook: a harsh caw at 0 s
for a in (4.01, 4.85): put(clink(2350) * .22, a); put(tap() * .5, a)                                # pecking the steel thalis
for a in np.arange(7.05, 8.0, .35): put(tap() * .35, a)                                              # claws on concrete
put(croak(.55) * .35, 9.5)
put(whoosh(.7, 120, 2600) * .7, 10.2); put(caw(.38, 650) * .8, 10.25); put(flaps(.9, 8) * .6, 10.3)   # wings burst
put(np.sin(2 * math.pi * 800 * np.arange(int(.05 * SR)) / SR) * .0, 12.3)
for a in (12.32, 12.41, 12.5): put(tap() * .25, a)                                                   # bulb flicker crackle
for a in np.arange(13.2, 16.4, 1.0): put(tick() * (.6 if a < 14.6 else .3), a)                       # the clock at 3:00
put(whoosh(.5, 800, 5000) * .12, 14.9)                                                                # feather / sheet rustle
for a in (19.8, 20.15, 20.5): put(knockk() * .9, a)
put(bp(R.normal(0, 1, int(.25 * SR)), 1200, 6000) * np.exp(-np.arange(int(.25 * SR)) / SR / .06) * .4, 21.95); put(creak(.8) * .5, 22.05)   # latch, then the door creaks open
for a in np.arange(22.9, 24.6, .62): put(tap() * .2, a)                                               # her footsteps
put(boom() * .55, 23.75)                                                                              # she passes through him
put(boom() * .7, 26.0)                                                                                # reveal
put(bell() * .25, 29.85); put(clink(2350) * .2, 30.2); put(clink(2300) * .16, 30.95)
put(caw(.44, 580) * .9, 31.95); put(flaps(1.0, 9) * .7, 32.0); put(whoosh(.5, 100, 3000) * .8, 32.5)
# the one second of silence before the last line: only her crying (from the voice track) remains
quiet = np.ones(n); quiet[seg(28.6, 29.7)] = 0.; quiet = np.convolve(quiet, np.ones(2400) / 2400, "same"); out *= quiet
out[t > 32.98] = 0.                                                                                   # hard cut for the loop
if VOICE:
    v, vsr = sf.read(VOICE); v = v.mean(1) if v.ndim > 1 else v; v = v[:n]; out = out * (1 - .45 * (np.convolve(np.abs(v), np.ones(4800) / 4800, "same") > .02)); out[:len(v)] += v * .95
out = norm(out) * .89
sf.write(OUT + ".wav", np.stack([out, out], 1), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", OUT + ".wav", "-vf", f"ass={OUT}.ass:fontsdir=/home/claude/horror-short-media/fonts", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
print("done", OUT, END)
