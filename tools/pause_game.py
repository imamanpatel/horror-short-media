"""Pause-game reel (horror take on the 'pause when the plug hits the socket' format): one Blender swing of the lantern,
looped three times into a seamless 7.2 s reel. For 3 frames per swing the window shows the chudail; a status line flips
from 'खिड़की: खाली' to 'चुड़ैल!' on exactly those frames, so a paused screenshot proves the win.
python3 tools/pause_game.py <framesdir with g/ and gx/> out.mp4      (frames: REEL=p1 SHOTMOD=shots_w6 R3D_FPS=30 render3d.py)"""
import sys, os, math, subprocess, tempfile
import numpy as np, cv2, soundfile as sf
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FR, OUT = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30
G = [cv2.imread(f"{FR}/g/{i:04d}.png") for i in range(72)]; assert all(g is not None for g in G); GX = [cv2.imread(f"{FR}/gx/{i:04d}.png") for i in range(3)]
N, LOOPS = 72, 3; REV = {17: 0, 18: 1, 19: 2}                     # frame in the swing -> reveal frame
T = N * LOOPS / FPS
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (np.clip(1.08 - .55 * (((xx / W - .5) * 1.1) ** 2 + ((yy / H - .5) * .9) ** 2) ** .9 * 1.9, .35, 1))[..., None]
x_ = np.arange(256) / 255.; LUT = np.stack([np.clip(255 * (x_ ** e * g), 0, 255) for e, g in ((.78, 1.08), (.80, 1.12), (.84, 1.18))], -1).astype(np.uint8)[:, None, :]   # lift the dark room, keep it warm
rg = np.random.default_rng(3); GR = [rg.normal(0, 5, (H, W, 1)).astype(np.float32) for _ in range(4)]
def grade(im, i, rev):
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = cv2.LUT(im, LUT)
    sm = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hi = cv2.subtract(sm, (175, 175, 175, 0)); im = cv2.add(im, cv2.resize(cv2.GaussianBlur(hi, (0, 0), 10), (W, H)))   # lantern bloom
    f = im.astype(np.float32) * VIG + GR[i % 4]
    if rev: f = f * 1.08 + np.array([0, 0, 18], np.float32)         # the reveal frames run a touch hot and red
    return np.clip(f, 0, 255).astype(np.uint8)
tmp = tempfile.mkdtemp(); vp = f"{tmp}/v.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", vp], stdin=subprocess.PIPE)
for i in range(N * LOOPS):
    k = i % N; rv = k in REV; p.stdin.write(grade(GX[REV[k]] if rv else G[k], i, rv).tobytes())
p.stdin.close(); p.wait()
# ------------------------------------------------------------------ text: rule at the top, status line, CTA at the bottom
ts = lambda x: f"0:{int(x // 60):02d}:{x % 60:05.2f}"
rv_times = [((L * N + k) / FPS, (L * N + k + 1) / FPS) for L in range(LOOPS) for k in REV]
ass = """[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: T,Hind,112,&H0000D8FF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,1,10,6,8,40,40,150,1
Style: S,Hind,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,1,6,3,8,40,40,300,1
Style: B,Hind,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,3,14,0,2,60,60,170,1
Style: P,Hind,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB0000000,1,0,0,0,100,100,0,0,3,14,0,5,40,40,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ass += f"Dialogue: 1,{ts(0)},{ts(T)},T,,0,0,0,,लालटेन खिड़की पर आए…\\N{{\\c&H002828FF&}}तब PAUSE करो!\n"
ass += f"Dialogue: 1,{ts(0)},{ts(T)},S,,0,0,0,,खिड़की में कौन है? पकड़ो तो जानें\n"
cut = [0.] + [x for a, b in rv_times for x in (a, b)] + [T]
for j in range(len(cut) - 1):
    a, b = cut[j], cut[j + 1]; on = j % 2 == 1
    txt = "{\\c&H002020FF&}● खिड़की: चुड़ैल!" if on else "{\\c&H0060FF60&}● खिड़की: खाली"
    ass += f"Dialogue: 2,{ts(a)},{ts(b)},P,,0,0,0,,{{\\pos(540,1330)}}{txt}\n"
ass += f"Dialogue: 1,{ts(0)},{ts(T)},B,,0,0,0,,कितनी बार में पकड़ा?\\Nस्क्रीनशॉट कमेंट करो\n"
open(f"{tmp}/t.ass", "w", encoding="utf-8").write(ass)
# ------------------------------------------------------------------ sound: loop-safe drone + rain, a creak at each end of the swing, a sting on the reveal
SR = 48000; n = int(T * SR); t = np.arange(n) / SR; rng = np.random.default_rng(7)
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
a = .10 * np.sin(2 * np.pi * 55 * t) * (.7 + .3 * np.sin(2 * np.pi * t / T)) + .05 * np.sin(2 * np.pi * 82.5 * t)        # drone, whole periods over the loop
a += .05 * band(rng.normal(0, 1, n), 1500, 9000)                                                                              # rain
def put(x, at):
    i = int(at * SR) % n; e = min(n, i + len(x)); a[i:e] += x[:e - i]
    if e - i < len(x): a[:len(x) - (e - i)] += x[e - i:]                                                                    # wrap round: the loop stays seamless
TP = N / FPS
for L in range(LOOPS * 2):
    tc = L * TP / 2 + TP / 4; u = np.arange(int(.35 * SR)) / SR
    put(.10 * band(rng.normal(0, 1, len(u)), 300, 1400) * np.exp(-u / .08) * (1 + .5 * np.sin(2 * np.pi * 9 * u)), tc - .05)  # rope creak at each end
for a0, b0 in rv_times[1::3]:
    u = np.arange(int(.5 * SR)) / SR; put(.35 * band(rng.normal(0, 1, len(u)), 2500, 7000) * np.exp(-u / .12) + .25 * np.sin(2 * np.pi * (900 + 600 * u) * u) * np.exp(-u / .1), a0 - .03)   # sting
u = np.arange(int(1.2 * SR)) / SR; put(.4 * sum(c * np.sin(2 * np.pi * f * u) * np.exp(-u / d) for f, c, d in ((98, 1, .9), (196, .5, .6), (294, .25, .4))), 0.)   # a low bell at 0 s
a = np.tanh(a * 1.4) * .8; sf.write(f"{tmp}/a.wav", np.stack([a, a], 1), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vp, "-i", f"{tmp}/a.wav", "-vf", f"ass={tmp}/t.ass:fontsdir={HERE}/fonts", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
print("done", OUT, round(T, 2), "s; reveal frames at", [round(x, 3) for x, _ in rv_times])
