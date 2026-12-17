#!/usr/bin/env python3
"""3D reel "फ़र्श में मत देखना" (original story). Direction lives here; pictures come from tools/farsh3d/main.cpp.
usage: HS_SAVED=1 python3 tools/farsh_3d.py --stills out.jpg t1 t2 ... | --frames a b (renders that range) | --cover out.jpg | <out.mp4>"""
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
import numpy as np, cv2
import flat_kit as kit
from flat_kit import band, noise, T, boom, step, cloth, sting, tick, SR, q, prog, lerp, clamp, ease
import audio_fx
HOLD = json.load(open(os.path.join(kit.HERE, "series/farsh/episodes.json"), encoding="utf-8"))["hold"]
IDS, START, CUE, END, TOTAL = kit.setup("farsh", HOLD)
FPS = 24; RW, RH = int(os.environ.get("RW", 810)), int(os.environ.get("RH", 1440))
BIN = "/tmp/farsh_bin"; SRC = os.path.join(kit.HERE, "tools/farsh3d/main.cpp"); WORK = "/tmp/farsh_work"; os.makedirs(WORK, exist_ok=True)
if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(SRC):
    subprocess.run(["g++", "-std=c++20", "-O3", "-march=native", "-ffast-math", "-o", BIN, SRC], check=True)
N = ("ex ey ez tx ty tz fov roll l0 l1 l2 l3 l4 l5 l6 l7 l8 win w0 w1 wall cvis cx cz cyaw cpitch chyaw cmx cmz clean chead gworld gmir gx gz gyaw gtilt "
     "gsmile garm geye glean mvis mx mz myaw bvis bx bz expo time mist focus gpitch").split()
BASE = dict.fromkeys(N, 0.); BASE.update(ey=1.5, ty=1.1, tz=8, fov=60, win=.55, wall=1, w0=-9, w1=30, expo=1.0, cmx=.12, cmz=.62, clean=.45, l1=.40, l4=.28, l7=.22, gyaw=math.pi, cyaw=math.pi, myaw=math.pi)
PI = math.pi
def c(sc, i): return CUE[sc][i][1]
def e(sc, i): return CUE[sc][i][2]
def flick(t, a, n=3, d=.30):
    """1 = lamps on; a short stutter starting at a"""
    x = t - a
    return 1. if x < 0 or x > d else (.12 if int(x / d * 2 * n) % 2 == 0 else .9)
def shake(t, k=1.): return k * .010 * math.sin(t * 1.7), k * .008 * math.sin(t * 2.3 + 1)
def mop(p, t, w=2.3, a=.26, ph=0.):
    s = math.sin(t * w + ph); p.update(cmx=.06 + a * s, cmz=.62 + .06 * math.cos(t * w + ph), clean=.42 + .07 * math.cos(2 * (t * w + ph)), chyaw=.10 * s)
def to(p, a, b, k, keys): p.update({n: lerp(x, y, k) for n, x, y in zip(keys, a, b)})
CAM = ("ex", "ey", "ez", "tx", "ty", "tz", "fov")
APPEAR = .95
STEPS = [q("closer", 0, .60), q("closer", 1, .62), START["behind"] - .25]
OFF = e("end", 1) + .25; JUMP = OFF + 1.75; GONE = JUMP + .62

def shot(t):
    p = dict(BASE); p["time"] = t; hx, hy = shake(t)
    sc = [i for i in IDS if t >= START[i] or i == "hook"][-1] if t < END else "card"
    if sc == "hook":  # the wet stroke of the mop uncovers someone who is not there
        k = prog(t, 0, 4); to(p, (.10, .50, 1.95, .12, .02, 3.6, 58), (.16, .44, 2.25, .18, -.05, 3.7, 52), k, CAM)
        p.update(cvis=1, cx=-.30, cz=4.05, cpitch=.42, l0=.16, l1=.36 * flick(t, APPEAR - .12), w0=-9, w1=lerp(2.9, 6.5, prog(t, .1, 1.1)), gmir=t > APPEAR, gx=.36, gz=4.35, geye=.8, gpitch=.35); mop(p, t, 4.2, .34, -1.2)
    elif sc == "rule":
        a = START["rule"]; m = c("rule", 2); z = q("rule", 2, .50)
        p.update(cvis=1, cx=-.42, cz=2.55, cyaw=.45, cpitch=.10, clean=.1, cmx=.10, cmz=.40, mvis=1, mx=.34, mz=3.75, myaw=PI + .28, bvis=1, bx=-.95, bz=3.1, l0=.10, l1=.40, focus=.05)
        talk = .06 * math.sin(t * 7.3) * math.sin(t * 2.9) if m < t < e("rule", 2) else 0; p["focus"] = .05 + talk
        if t < m: to(p, (.30, 1.30, -.50, 0, 1.12, 4.0, 56), (.22, 1.36, .25, .02, 1.15, 4.0, 54), prog(t, a, m - a), CAM)
        else:
            p.update(cx=-.50, cz=2.35); k = prog(t, z, 1.3); u = prog(t, m, 4)
            to(p, (lerp(-.12, -.06, u), 1.56, lerp(2.15, 2.35, u), .34, 1.50, 3.75, 40), (.02, 1.18, 2.15, .30, -.95, 3.75, 46), k, CAM)
    elif sc == "alone":  # one long pull back down the corridor
        k = (t - START["alone"]) / (START["shine"] - START["alone"]); k = ease(k) * .6 + k * .4
        to(p, (.25, 1.35, 5.4, -.05, 1.05, 9, 54), (.0, .95, .2, 0, .95, 9, 58), k, CAM)
        p.update(cvis=1, cx=-.10, cz=7.7, cpitch=.35, bvis=1, bx=.75, bz=8.3, l1=.30 * flick(t, c("alone", 1) + .2, 3, .4), l2=.34, l4=.16, l5=.0); mop(p, t, 2.0)
    elif sc == "shine":
        b = c("shine", 3) + (e("shine", 3) - c("shine", 3)) * .42
        if t < b:
            k = prog(t, START["shine"], b - START["shine"]); to(p, (0, 1.52, 2.75, 0, .05, 3.9, 62), (0, 1.40, 3.0, 0, -.25, 6.4, 56), k, CAM); p["ex"] += hx; p["ey"] += hy
            p.update(cvis=1, chead=2, cx=.10, cz=2.62, cyaw=0., w0=2.0, w1=lerp(3.3, 9.5, prog(t, START["shine"], (b - START["shine"]) * .75)), l1=.30, l2=.34, l0=.12, l4=.26); mop(p, t, 2.7, .30)
        else:
            k = prog(t, b, 2.4); to(p, (.10, .34, 3.55, 0, -.10, 5.4, 36), (.04, .30, 3.95, 0, -.14, 5.4, 31), k, CAM); p.update(gmir=1, gx=0, gz=5.4, geye=.9, l1=.40, l2=.10, l4=.28)
    elif sc == "up":
        a = START["up"]; k = prog(t, a + .12, .32); to(p, (0, 1.42, 3.2, 0, -.55, 5.4, 56), (0, 1.50, 3.2, 0, 1.28, 8.5, 60), k, CAM); p["ex"] += 2 * hx; p["ey"] += 2 * hy
        d = prog(t, c("up", 1), 2.2); p["ez"] += .35 * d; p.update(l1=.34, l2=.26 * flick(t, c("up", 1) + .5, 2, .25), l4=.28, gmir=t < a + .3, gz=5.4, geye=.9, gpitch=.5)
    elif sc == "down":
        a = START["down"]; m = c("down", 2); k = prog(t, a + .05, .34)
        if t < m: to(p, (0, 1.50, 3.55, 0, 1.2, 8.5, 60), (0, 1.45, 3.30, 0, -.92, 5.3, 54), k, CAM); p["ex"] += hx; p["ey"] += hy
        else: u = prog(t, m, 2.0); to(p, (.02, 1.15, 3.75, 0, -1.40, 5.35, 36), (0, 1.02, 3.95, 0, -1.50, 5.40, 24), u, CAM)
        p.update(gmir=1, gx=0, gz=5.35, geye=1, l1=.42, l2=.16, l4=.26, gtilt=.22 * prog(t, m + .5, 1.2), gpitch=.45 + .55 * prog(t, m - .2, .8))
    elif sc == "pretend":
        a = START["pretend"]; u = (t - a) / (START["closer"] - a); to(p, (.10, 1.22, 1.75, .08, .30, 4.1, 62), (.12, 1.16, 1.9, .10, .22, 4.1, 60), u, CAM)
        o = prog(t, c("pretend", 1) - .1, .5); p.update(cvis=1, cx=-.16, cz=3.95, cpitch=lerp(.06, .44, o), mist=1 - o, gmir=1, gx=.38, gz=6.9, geye=.8, gpitch=.25, l0=.24, l1=.32, l2=.22, l4=.26); mop(p, t, 2.2, .26 * o)
    elif sc == "closer":
        n = sum(t > s for s in STEPS); z = [6.9, 6.0, 5.2, 4.6][n]; u = (t - START["closer"]) / (START["behind"] - START["closer"])
        to(p, (.14, 1.02, 1.85, .10, .02, 4.2, 58), (.16, .95, 2.0, .12, -.14, 4.2, 56), u, CAM)
        fl = min(flick(t, s - .10, 2, .22) for s in STEPS); p.update(cvis=1, cx=-.16, cz=3.95, cpitch=.46, gmir=1, gx=.40, gz=z, geye=.9, gpitch=.25 + .12 * n, l0=.24 * fl, l1=.32 * fl, l2=.22 * fl, l4=.26, gtilt=.10 * n); mop(p, t, 2.6, .28)
    elif sc == "behind":
        u = prog(t, START["behind"], 3.6); to(p, (.12, 1.02, 2.35, .10, -1.02, 4.1, 52), (.10, .96, 2.60, .12, -1.36, 4.15, 38), u, CAM)
        p.update(cvis=1, cx=-.16, cz=3.95, cpitch=.62, clean=.2, cmx=-.62, cmz=.22, gmir=1, gx=.20, gz=4.28, geye=1, gtilt=.30, gpitch=.75, l0=.30, l1=.34, l4=.2, mist=.8)
    elif sc in ("whisper", "no"):
        a = START["whisper"]; u = prog(t, a, START["end"] - a); to(p, (.10, 1.66, 2.72, -.12, 1.60, 4, 32), (.04, 1.66, 2.95, -.14, 1.61, 4, 25), u, CAM)
        g = c("whisper", 1); w = prog(t, g - .1, .3); s = .10 * math.sin((t - c("no", 1)) * 9) * clamp(1 - abs(t - c("no", 1) - .35) / .6) if sc == "no" else 0
        p.update(cvis=1, cx=-.16, cz=3.95, clean=.05, cmx=-.30, cmz=.36, cpitch=lerp(.20, .02, w) + .006 * math.sin(t * 31), chyaw=lerp(0, -.10, w) + s, mist=lerp(.55, 1., w), l0=.20 * flick(t, g - .25, 3, .35), l1=.26, l4=.26, win=.95)
    elif sc == "end":
        a = START["end"]
        if t < OFF + 1.35:  # her reflection, the world turned over so that she stands upright
            u = prog(t, a, OFF - a); to(p, (.0, 1.05, 3.70, 0, -1.34, 5.0, 34), (0, .98, 3.98, 0, -1.50, 5.07, 20), u, CAM); p["roll"] = PI * prog(t, a - .05, .9)
            n = [0 if t > OFF + .30 * i else 1 for i in range(4)]; p.update(gmir=1, gx=0, gz=5.0, geye=1.7, gsmile=prog(t, c("end", 0) + .25, 1.1), gtilt=.28 * prog(t, c("end", 1), 1.2), gpitch=1.0, l1=.40 * n[2], l2=.10 * n[1], l4=.26 * n[0], win=.5 * n[0], l7=0, expo=1. if n[3] else .9)
        else:
            on = JUMP < t < GONE; k = prog(t, JUMP, .5); p.update(ex=.012 * math.sin(t * 60), ey=1.50, ez=lerp(3.62, 3.74, k), tx=0, ty=1.585, tz=4.5, fov=34, l0=0, l1=.42 * on, l4=0, l7=0, win=.35 * on, gworld=on, gx=0, gz=4.42, geye=1, gsmile=1, gtilt=-.22, expo=1. if on else .0)
    else:  # end card: the corridor, the bucket, nobody
        u = prog(t, END, 3); to(p, (0, .95, 1.6, 0, .75, 8, 60), (0, .95, 2.1, 0, .75, 8, 60), u, CAM); p.update(bvis=1, bx=.45, bz=4.4, l1=.22, l4=.22, expo=.75 * prog(t, END, .35))
    return p

def params(ts):
    f = f"{WORK}/p_{os.getpid()}.txt"; open(f, "w").write("\n".join(" ".join(f"{float(shot(t)[n]):.5f}" for n in N) for t in ts)); return f
def pics(ts, w, h, spp=1):
    b = subprocess.run([BIN, str(w), str(h), params(ts), "0", str(len(ts)), str(spp)], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, h, w, 3)[..., ::-1]
def stills(out, ts, w=324, h=576, n=8):
    ims = [cv2.putText(im.copy(), f"{t:.1f}", (6, 24), 0, .7, (0, 255, 255), 2) for im, t in zip(pics(ts, w, h), ts)]
    while len(ims) % n: ims.append(np.zeros((h, w, 3), np.uint8))
    cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + n]) for i in range(0, len(ims), n)]), [1, 90])
def frames(a, b):
    """render frames a..b-1 into WORK/seg_<a>.mkv (near lossless)"""
    out = f"{WORK}/seg_{a:05d}.mkv"
    if os.path.exists(out): return
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RW}x{RH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-threads", "1", "-pix_fmt", "yuv444p", out + ".part.mkv"], stdin=subprocess.PIPE)
    subprocess.run([BIN, str(RW), str(RH), params([i / FPS for i in range(a, b)]), "0", str(b - a), "1"], stdout=enc.stdin, check=True)
    enc.stdin.close(); enc.wait(); os.rename(out + ".part.mkv", out)

def swish(g=1., d=.75): x = T(d); return band(noise(x), 350, 3800) * np.sin(np.pi * x / d) ** 1.5 * .8 * g
def drip(f=1250): x = T(.5); return audio_fx.reverb(np.sin(2 * np.pi * (f + 900 * np.exp(-x * 60)) * x) * np.exp(-x / .035) * .7, 1.6, .5, .5)[:int(1.6 * SR)]
def clunk(): x = T(.5); return audio_fx.reverb(band(noise(x), 120, 1800) * np.exp(-x / .025) * 1.3 + np.sin(2 * np.pi * 88 * x) * np.exp(-x / .09), 1.5, .5, .35)[:int(1.6 * SR)]
def buzz(d=.35): x = T(d); return band(np.sign(np.sin(2 * np.pi * 100 * x)) * (np.random.default_rng(3).random(len(x)) > .35), 300, 5000) * np.hanning(len(x)) * .5
def wet(): x = T(.3); return step() * .8 + band(noise(T(.28)), 900, 5200) * np.exp(-((T(.28) - .07) / .04) ** 2) * .8
def sound():
    ev = [(0, boom(1.6, 40), .5), (APPEAR - .12, buzz(), .8), (APPEAR, boom(2, 38), .8)]
    for a in (0., .75, 1.5, 2.25): ev.append((a, swish(), .55))
    t = START["alone"]
    while t < START["shine"] + 4: ev.append((t, swish(.8, 1.1), .28)); t += 1.5
    for t in (START["alone"] + .9, START["alone"] + 3.1, START["up"] + 1.9, START["behind"] + 2.2, START["no"] + .3): ev.append((t, drip(), .5))
    ev += [(c("alone", 1) + .2, buzz(.4), .6), (c("shine", 3) + (e("shine", 3) - c("shine", 3)) * .42, boom(2.2, 36), 1.), (START["up"] + .12, cloth(.35), .5), (START["down"] + .05, cloth(.35), .5), (START["down"] + .40, sting(), .55), (c("down", 2), boom(2, 38), .7)]
    t = c("pretend", 1)
    while t < START["behind"] - .6: ev.append((t, swish(1, .9), .42)); t += 1.25
    for s in STEPS: ev += [(s - .10, buzz(.25), .6), (s, wet(), 1.1), (s, boom(1.2, 44), .5)]
    ev += [(START["behind"] + .1, boom(2.4, 34), .9), (c("whisper", 1) - .25, buzz(.35), .6), (c("end", 0) + .25, boom(2.4, 34), .8)]
    ev += [(OFF + .30 * i, clunk(), .9) for i in range(4)] + [(JUMP, sting(), 1.35), (JUMP, boom(2.2, 34), 1.2), (GONE, clunk(), .9), (END + .9, drip(), .5)]
    kit.mix(ev, START["behind"], hushes=(START["up"], c("whisper", 1), JUMP), seed=41)
def subs():
    kit.captions([("फ़र्श में", 210), ("मत देखना!", 370)], {"मत", "फ़र्श", "अकेला।", "दो", "पैर।", "कोई", "नहीं", "मुझे", "क़दम", "पीछे", "ठंडी", "नहीं।", "मुस्कुराई।", "दो", "देख"},
        [("फ़र्श में मत देखना", "Card", 330, .15, r"\c&H0030C8FF&"), ("आप होते तो", "Card", 480, .35, ""), ("नीचे देखते?", "Card", 580, .35, ""), ("हाँ या ना? कमेंट करो", "Card", 1500, .9, r"\c&H0030C8FF&")], hook_end=2.4, cap_y=1500)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--times": print({i: round(START[i], 1) for i in IDS}, round(END, 1), round(TOTAL, 1), "off", round(OFF, 1), "jump", round(JUMP, 1))
    elif a[0] == "--stills": stills(a[1], [float(x) for x in a[2:]])
    elif a[0] == "--frames": frames(int(a[1]), int(a[2]))
    elif a[0] == "--cover":
        p = shot(START["pretend"] + 2.2); p.update(ty=.30, gz=5.0, gx=.36); f = f"{WORK}/cov.txt"; open(f, "w").write(" ".join(f"{float(p[n]):.5f}" for n in N))
        b = subprocess.run([BIN, "1080", "1920", f, "0", "1", "4"], stdout=subprocess.PIPE, check=True).stdout; cv2.imwrite(f"{kit.CACHE}/cov.png", np.frombuffer(b, np.uint8).reshape(1920, 1080, 3)[..., ::-1])
        L = kit.ass_head() + [r"Dialogue: 1,0:00:00.00,0:00:05.00,Hook,,0,0,0,,{\pos(540,%d)\fs%d\c%s}%s" % (y, s, col, tx) for tx, y, s, col in [("फ़र्श में", 250, 200, "&H00FFFFFF&"), ("मत देखना", 440, 200, "&H002828E6&")]]
        open(f"{kit.CACHE}/cov.ass", "w", encoding="utf-8").write("\n".join(L) + "\n")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{kit.CACHE}/cov.png", "-vf", f"ass={kit.CACHE}/cov.ass:fontsdir={kit.HERE}/fonts", "-frames:v", "1", "-update", "1", "-q:v", "2", a[1]], check=True)
    else:
        n = int(TOTAL * FPS); segs = [f"{WORK}/seg_{i:05d}.mkv" for i in range(0, n, 48)]; miss = [s for s in segs if not os.path.exists(s)]
        if miss: sys.exit(f"{len(miss)} of {len(segs)} segments are not rendered yet")
        open(f"{WORK}/list.txt", "w").write("".join(f"file '{s}'\n" for s in segs)); subs(); sound()
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{WORK}/list.txt", "-i", f"{kit.CACHE}/mix.m4a", "-vf",
            f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.35,ass={kit.CACHE}/subs.ass:fontsdir={kit.HERE}/fonts,format=yuv420p", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "9M", "-bufsize", "18M", "-c:a", "copy", "-movflags", "+faststart", "-shortest", a[0]], check=True)
