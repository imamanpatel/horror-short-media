"""4-layer background for the Garud Puran reel (drone, heartbeat, temple bell + wind, narak hits), timed from series/garud/voice/timing.json.
usage: python3 tools/garud_bed.py <out.wav> <total_seconds>"""
import sys, os, json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(f"{HERE}/series/garud/voice/timing.json")); ST = [T["start"][i] for i in T["ids"]]; END = T["end"]; TOT = float(sys.argv[2])
N = int(TOT * SR); t = np.arange(N) / SR; rg = np.random.default_rng(7)
def lp(x, f, o=4): return sosfilt(butter(o, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f, o=4): return sosfilt(butter(o, f, "highpass", fs=SR, output="sos"), x)
def bp(x, a, b, o=3): return sosfilt(butter(o, [a, b], "bandpass", fs=SR, output="sos"), x)
def env(a, b, fi=.6, fo=.8):
    e = np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1); return e * e * (3 - 2 * e)
def rms(x): return np.sqrt(np.mean(x ** 2) + 1e-12)
def norm(x, db): return x / rms(x[np.abs(x) > 1e-5] if (np.abs(x) > 1e-5).any() else x) * 10 ** (db / 20)
IR = (rg.normal(size=int(2.6 * SR)) * np.exp(-np.arange(int(2.6 * SR)) / SR / .7)).astype(np.float32); IR = lp(IR, 5000)
def verb(x, wet=.35): y = fftconvolve(x, IR)[:len(x)]; return x * (1 - wet) + y / rms(y) * rms(x) * wet
# Layer 1: drone, a deep "hmmm" like the hum after a huge temple bell, whole reel
lfo = 1 + .25 * np.sin(2 * np.pi * .07 * t) + .15 * np.sin(2 * np.pi * .023 * t + 1)
dr = sum(a * np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * .05 * t * (k + 1))) for k, (f, a) in enumerate([(55, 1.), (82.4, .5), (110, .35), (164.8, .12), (220.6, .06)]))
dr = dr * lfo + lp(rg.normal(size=N), 180) * 3.; drone = norm(dr * env(0, END + 2.5, 1.5, 2.5), -33)
# Layer 2: slow heartbeat, 0 to Yamraj and from the twist to the end
hb = np.zeros(N); bpm = 62
for a, b in [(0., ST[2]), (ST[8], END + .2)]:
    k = a
    while k < b - .3:
        for off, g in [(0, 1.), (.28, .7)]:
            i = int((k + off) * SR); n = int(.22 * SR)
            if i + n < N: x = np.arange(n) / SR; hb[i:i + n] += g * np.sin(2 * np.pi * (52 + 30 * np.exp(-x * 30)) * x) * np.exp(-x / .06)
        k += 60 / bpm
heart = norm(lp(hb, 160) * (env(0, ST[2], .3, .5) + env(ST[8], END + .2, .8, .6)), -24)
# Layer 3: distant temple bell + wind across the Yamraj darbar and Chitragupta's book
bell = np.zeros(N)
for k in np.arange(ST[2] + .15, ST[5] - 1., 3.2):
    i = int(k * SR); n = int(4.5 * SR); x = np.arange(n) / SR; b_ = sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x / d) for f, a, d in [(392, 1., 2.2), (783.5, .5, 1.6), (1046, .35, 1.1), (1310, .25, .8), (2093, .12, .5)])
    m = min(n, N - i); bell[i:i + m] += b_[:m]
bell = verb(lp(bell, 3500), .6)
wn = bp(rg.normal(size=N), 300, 1800) * (1 + .6 * np.sin(2 * np.pi * .21 * t) + .3 * np.sin(2 * np.pi * .53 * t + 2)); wn = hp(wn, 250)
darbar = norm(bell * env(ST[2], ST[5], .3, 1.), -30) + norm(wn * env(ST[2], ST[5], 1., 1.), -32)
# Layer 4: hits on the narak cuts: whip, hiss + distant cry, boiling oil + boom
hits = np.zeros(N)
def put(x, at):
    i = int(at * SR); m = min(len(x), N - i); hits[i:i + m] += x[:m]
def whip():
    n = int(.35 * SR); x = np.arange(n) / SR; s = hp(rg.normal(size=n), 1800) * np.exp(-x / .025) * 1.6; s[:int(.004 * SR)] *= 3; return verb(s, .25)
def hiss(d=1.4):
    n = int(d * SR); x = np.arange(n) / SR; return hp(bp(rg.normal(size=n), 3500, 11000), 3000) * np.clip(x / .15, 0, 1) * np.exp(-x / .7)
def cry(d=1.3):
    n = int(d * SR); x = np.arange(n) / SR; f0 = 520 + 180 * np.exp(-x * 2) - 120 * x; ph = 2 * np.pi * np.cumsum(f0 * (1 + .02 * np.sin(2 * np.pi * 6 * x))) / SR
    v = sum(np.sin(k * ph) / k for k in range(1, 8)); v = bp(v, 600, 3200); return verb(v * np.clip(x / .1, 0, 1) * np.exp(-x / .5), .55) * .35
def sizzle(d=1.8):
    n = int(d * SR); x = np.arange(n) / SR; c = (rg.random(n) > .9985) * rg.normal(size=n) * 6; s = hp(rg.normal(size=n), 2500) * .4 + lp(c, 6000)
    bub = sum(np.sin(2 * np.pi * rg.uniform(90, 260) * x) * np.exp(-((x - rg.uniform(0, d)) / .03) ** 2) for _ in range(14)); return (s + bub * .8) * np.clip(x / .05, 0, 1) * np.exp(-x / .9)
def boom(d=1.6, f=40): n = int(d * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * f * x * (1 + .3 * np.exp(-x * 9))) * np.exp(-x / (d * .3))
put(norm(whip(), -14), ST[5]); put(norm(whip(), -18), ST[5] + 1.1); put(norm(whip(), -20), ST[5] + 2.0)
put(norm(hiss(), -18), ST[6]); put(norm(cry(), -22), ST[6] + .25)
put(norm(sizzle(), -17), ST[7]); put(norm(boom(), -14), ST[7])
bed = 4.5 * (drone + heart + darbar) + 1.6 * hits; bed = bed / max(1., np.abs(bed).max() / .9)
sf.write(sys.argv[1], np.stack([bed, bed], 1).astype(np.float32), SR); print("ok", round(TOT, 2))
