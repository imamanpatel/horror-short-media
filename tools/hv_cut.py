"""Haveli ghost-maa scene: grade the 24 fps Blender frames and build the sound.  python3 hv_cut.py out.mp4"""
import sys, os, glob, math, subprocess, numpy as np, cv2, soundfile as sf
FR = "/home/claude/b3d/hv/hv"; OUT = sys.argv[1]; FPS = 24; W, H = 1080, 1920; SR = 48000
files = sorted(glob.glob(FR + "/*.png")); N = len(files); END = N / FPS
# ------------------------------------------------------------------ picture
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W * .7)) ** 2 + ((yy - H * .45) / (H * .62)) ** 2); VIG = np.clip(1.08 - .55 * r ** 2, .35, 1.)[..., None].astype(np.float32)
rng = np.random.default_rng(1)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "/tmp/hv_v.mp4"], stdin=subprocess.PIPE)
for i, f in enumerate(files):
    im = cv2.resize(cv2.imread(f), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    hi = np.clip(im - 185, 0, 255); im += .55 * cv2.GaussianBlur(hi, (0, 0), 22) + .35 * cv2.GaussianBlur(hi, (0, 0), 6)      # glow on the diya, eyes, moon
    lum = im.mean(2, keepdims=True) / 255
    im = (im - 6) * 1.12; im = im + (1 - lum) * np.array([10, 4, -4]) * .8                    # BGR: cold shadows, keep the warm diya
    hsv = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.18, 0, 255)
    im = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) * VIG
    im += rng.normal(0, 3.2, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)                  # fine film grain
    p.stdin.write(np.clip(im, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
# ------------------------------------------------------------------ sound (all synthesised)
n = int(END * SR); t = np.arange(n) / SR; out = np.zeros(n); R = np.random.default_rng(7)
def bp(x, lo, hi):
    X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X[(fq < lo) | (fq > hi)] = 0; return np.fft.irfft(X, len(x))
def put(x, at, g=1.):
    i = int(at * SR); j = min(n, i + len(x))
    if i < n: out[i:j] += g * x[:j - i]
def env(a, d, L): w = np.arange(int(L * SR)) / SR; return np.minimum(1, w / max(a, 1e-4)) * np.exp(-w / d)
# wind through the haveli + a low drone
gust = np.interp(t, np.linspace(0, END, 12), R.uniform(.4, 1., 12))
amb = bp(R.normal(0, 1, n), 120, 900) * gust * .5 + bp(R.normal(0, 1, n), 30, 110) * .8 + .25 * np.sin(2 * math.pi * 49 * t) * (1 + .3 * np.sin(2 * math.pi * .13 * t))
amb /= np.abs(amb).max()
# the diya: a soft flutter
fl = bp(R.normal(0, 1, n), 600, 4000) * (R.uniform(0, 1, n) > .9993) * 2.5; fl = np.convolve(fl, np.exp(-np.arange(400) / 60), "same")
# footsteps with payal (anklet bells), on her steps
def payal(k=7):
    L = int(.55 * SR); w = np.arange(L) / SR; s = np.zeros(L)
    for _ in range(k):
        f0 = R.uniform(3200, 6800); dt = R.uniform(0, .07); e = np.where(w > dt, np.exp(-(w - dt) / R.uniform(.08, .18)), 0)
        s += e * (np.sin(2 * math.pi * f0 * w) + .5 * np.sin(2 * math.pi * f0 * 2.76 * w)) * R.uniform(.5, 1)
    return s / np.abs(s).max()
def thud():
    L = int(.35 * SR); w = np.arange(L) / SR; return bp(R.normal(0, 1, L), 40, 260) * np.exp(-w / .05) * 3
STEPS = [(.0, .5), (.17, 1.), (1.8, 1.), (3.44, .9), (5.35, .55)]          # 0 s: a distant jingle as the hook
for at, g in STEPS:
    put(payal(8) * .32 * g, at);
    if at > 0: put(thud() * .5 * g, at)
# neck creak while only the head turns (5.5–6.9)
L = int(1.5 * SR); w = np.arange(L) / SR; cr = np.zeros(L)
for k in range(int(1.4 * 38)):                                              # a slow ratchet of tiny clicks
    c0 = int((k / 38 + R.uniform(0, .008)) * SR)
    if c0 < L - 900: cr[c0:c0 + 900] += bp(R.normal(0, 1, 900), 300, 2600) * np.exp(-np.arange(900) / 120) * R.uniform(.4, 1)
cr += .35 * bp(R.normal(0, 1, L), 80, 400) * np.sin(math.pi * w / 1.5); put(cr / np.abs(cr).max() * .55, 5.5)
# eyes open: a low hit with a thin high tone
L = int(1.2 * SR); w = np.arange(L) / SR
hit = np.sin(2 * math.pi * (38 + 30 * np.exp(-w / .08)) * w) * np.exp(-w / .35) + .25 * np.sin(2 * math.pi * 1860 * w) * np.exp(-w / .25) + .3 * bp(R.normal(0, 1, L), 60, 3000) * np.exp(-w / .05)
# the slow smile: a rising, dissonant drone and a breath, then cut
L = int((END - 8.3) * SR); w = np.arange(L) / SR; ramp = (w / w[-1]) ** 1.6
dr = sum(np.sin(2 * math.pi * f * w + R.uniform(0, 6)) for f in (73.4, 77.8, 110., 116.5, 155.6)) * ramp
dr += .5 * bp(R.normal(0, 1, L), 900, 5000) * ramp ** 2 * (1 + .6 * np.sin(2 * math.pi * 3.1 * w))
# mix: ambience ducks to nothing for the one second of silence
duck = np.ones(n); duck[(t > 7.25) & (t < 8.3)] = 0.; duck = np.convolve(duck, np.ones(1200) / 1200, "same")
out += (amb * .45 + fl * .08) * duck
put(hit / np.abs(hit).max() * .9, 7.0)
out[(t > 7.32) & (t < 8.3)] *= 0.
put(dr / np.abs(dr).max() * .5, 8.3)
fade = np.ones(n); fade[-int(.04 * SR):] = np.linspace(1, 0, int(.04 * SR)); out *= fade
out = out / np.abs(out).max() * .9
sf.write("/tmp/hv_a.wav", np.stack([out, out], 1), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/hv_v.mp4", "-i", "/tmp/hv_a.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
print("done", OUT, round(END, 2))
