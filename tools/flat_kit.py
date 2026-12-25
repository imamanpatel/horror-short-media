"""Shared kit for flat-drawn animated reels: narration, cairo helpers, people, captions, sounds, render.
A reel script calls setup(series_id, hold) first, defines its scene functions, then kit.run(...). See tools/aaina_anim.py."""
import json, math, os, pickle, re, subprocess, sys
import numpy as np, cv2, cairocffi as cairo, soundfile as sf
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import audio_fx
W, H, FPS, SR = 1080, 1920, 30, audio_fx.SR
CARD = 3.0
VOICE_FX = None  # optional, set before setup(): fn(samples, pitch, default_fx) -> samples, for {f:}/{m:} lines
VOICE_TAG = ""  # change it when VOICE_FX changes, so the cached narration is rebuilt


def setup(series, hold):
    """-> (scene ids, start times, phrase cues, end of story, total)"""
    global CACHE, DATA, SC, IDS, HOLD, START, CUE, END, TOTAL
    CACHE = f"/tmp/flat_{series}"; os.makedirs(CACHE, exist_ok=True)
    DATA = json.load(open(os.path.join(HERE, "series", series, "episodes.json"), encoding="utf-8"))
    SC = DATA["parts"][0]["scenes"]; IDS = [x["id"] for x in SC]; HOLD = hold
    if DATA.get("voice_fx") == "child":  # {f:} lines are a little girl: the same voice, pitched up, dry
        global VOICE_FX, VOICE_TAG
        def child(x, pitch, default):
            if pitch < .8: return default(x, pitch)
            sf.write(f"{CACHE}/_c.wav", x, SR); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{CACHE}/_c.wav", "-af", "rubberband=pitch=1.26:formant=shifted:tempo=1.06", f"{CACHE}/_d.wav"], check=True)
            return audio_fx.reverb(sf.read(f"{CACHE}/_d.wav", dtype="float32")[0], .8, .2, .10, seed=5)[:int(len(x) / 1.06) + int(.2 * SR)]
        VOICE_FX, VOICE_TAG = child, "child1"
    START, CUE, END, TOTAL = narration()
    return IDS, START, CUE, END, TOTAL


def narration():
    saved = os.path.join(HERE, "series", DATA["series_id"], "voice")
    if os.environ.get("HS_SAVED") and os.path.exists(saved + "/timing.json"):  # recorded earlier with tools/voice_only.py
        import shutil
        r = json.load(open(saved + "/timing.json", encoding="utf-8")); shutil.copy(saved + "/voice.wav", f"{CACHE}/voice.wav")
        if os.path.exists(saved + "/raw.wav"): shutil.copy(saved + "/raw.wav", f"{CACHE}/raw.wav")
        return r["start"], {k: [tuple(x) for x in v] for k, v in r["cue"].items()}, r["end"], r["total"]
    p = f"{CACHE}/narr.pkl"
    tts, voice, ghost = audio_fx.narrator(os.path.join(HERE, "models/indic_hi")); print("narrator:", voice, flush=True)
    key = json.dumps([SC, HOLD, "whisper3", voice] + ([VOICE_TAG] if VOICE_TAG else []), ensure_ascii=False)
    if os.path.exists(p):
        k, r = pickle.load(open(p, "rb"))
        if k == key:
            return r
    def whisper(x, pitch=1.):  # Maa is alive: a close, clear whisper, not the smeared ghost voice
        from scipy.signal import butter, sosfilt
        if pitch < .8:  # {m:...} = an older man (Papa, Nana): deeper than the narrator, still clear
            n = int(len(x) / .86); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
            return audio_fx.reverb(x, .9, .22, .12, seed=5)[:n + int(.3 * SR)]
        env = np.convolve(np.abs(x), np.ones(360) / 360, mode="same")
        air = sosfilt(butter(2, [1800, 7000], "band", fs=SR, output="sos"), np.random.default_rng(7).standard_normal(len(x))) * env
        return audio_fx.reverb(x * .9 + air * .8, .9, .22, .14, seed=5)[:len(x) + int(.3 * SR)]
    audio_fx.ghostify = (lambda x, pitch=1.: VOICE_FX(x, pitch, whisper)) if VOICE_FX else whisper
    a, durs, tm, _ = audio_fx.speak(tts, [s["hi"] for s in SC], voice, 1.0, "hi", ghost_voice=ghost, lead=0.1)
    out, cues, starts, pos, shift = [a[:int(.1 * SR)]], {}, {}, 0.1, 0.0
    for s, d, ph in zip(SC, durs, tm):
        starts[s["id"]] = pos + shift
        cues[s["id"]] = [(x[0], x[1] + shift, x[2] + shift, x[3]) for x in ph]
        out.append(a[int(pos * SR):int((pos + d) * SR)])
        h = HOLD.get(s["id"], 0); out.append(np.zeros(int(h * SR), np.float32))
        pos += d; shift += h
    end = pos + shift
    out.append(np.zeros(int((CARD + .1) * SR), np.float32))
    sf.write(f"{CACHE}/raw.wav", np.concatenate(out), SR)
    audio_fx.polish_voice(f"{CACHE}/raw.wav", f"{CACHE}/voice.wav")
    r = (starts, cues, end, end + CARD)
    pickle.dump((key, r), open(p, "wb"))
    return r


def q(sc, i, f=0.0):  # absolute time inside phrase i of a scene
    _, a, b, _ = CUE[sc][i]; return a + (b - a) * f


# ------------------------------------------------------------------ drawing helpers
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def prog(t, a, d): return ease((t - a) / d)
def pop(t, a, d=.28):
    x = clamp((t - a) / d)
    return 0 if x <= 0 else 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k
def blend(a, b, k):
    A, B = rgb(a), rgb(b); return tuple(lerp(p, r, k) for p, r in zip(A, B))
def src(c, col, a=1.):
    c.set_source_rgba(*(rgb(col) if isinstance(col, str) else col), a)
def fill(c, col, a=1., keep=False):
    src(c, col, a); (c.fill_preserve if keep else c.fill)()
def stroke(c, col, w, a=1.):
    src(c, col, a); c.set_line_width(w); c.stroke()
def grad(c, y0, y1, stops, x0=-300, x1=W + 300):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, col in stops: g.add_color_stop_rgb(o, *rgb(col))
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(g); c.fill()
def glow(c, x, y, r, col, a=1., sx=1., sy=1.):
    c.save(); c.translate(x, y); c.scale(sx, sy)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r); R = rgb(col)
    for o, k in ((0, 1), (.25, .62), (.55, .22), (1, 0)): g.add_color_stop_rgba(o, *R, a * k)
    c.set_source(g); c.arc(0, 0, r, 0, 2 * math.pi); c.fill(); c.restore()
def ell(c, x, y, rx, ry, rot=0.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(max(rx, .01), max(ry, .01)); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def poly(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path()
def cam(c, z, cx=540, cy=800, dx=0, dy=0):
    c.translate(cx + dx, cy + dy); c.scale(z, z); c.translate(-cx, -cy)
FONT = cairo.ToyFontFace("Hind", weight=cairo.FONT_WEIGHT_BOLD)
_TX = {}
def deva(c, s, x, y, size, col, align="left"):
    """Devanagari text inside a drawing (cairo's toy text cannot shape it). y = baseline."""
    from PIL import Image, ImageDraw, ImageFont
    key = (s, size, col)
    if key not in _TX:
        f = ImageFont.truetype(HERE + "/fonts/HindDeva-Bold.ttf", int(size * 2), layout_engine=ImageFont.Layout.RAQM); w = int(f.getlength(s)) + 20; h = int(size * 4)
        im = Image.new("L", (w, h)); ImageDraw.Draw(im).text((10, h * .62), s, font=f, fill=255, anchor="ls"); m = np.asarray(im).astype(np.float32) / 255; r, g, b = rgb(col)
        arr = np.ascontiguousarray((np.dstack([m * b, m * g, m * r, m]) * 255).astype(np.uint8)); _TX[key] = (cairo.ImageSurface.create_for_data(bytearray(arr.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4), w, h)
    sf_, w, h = _TX[key]; c.save(); c.translate(x - (w / 4 if align == "center" else 5), y - h * .31); c.scale(.5, .5); c.set_source_surface(sf_, 0, 0); c.paint(); c.restore()
def num(c, s, x, y, size, col, a=1., k=1.):
    if k < .02 or not s: return
    c.save(); c.translate(x, y); c.scale(k, k); c.select_font_face("Hind"); c.set_font_size(size)
    e = c.text_extents(s); c.move_to(-e[2] / 2 - e[0], -e[1] / 2); c.text_path(s)
    src(c, "#000000", a * .8); c.set_line_width(14); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); fill(c, col, a); c.restore()



SCENES = []  # [(start, draw function)], set by the reel script
_y, _x = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_x - W / 2) / (W * .78)) ** 2 + ((_y - H * .48) / (H * .66)) ** 2)
VIG = cv2.merge([(np.clip(1.06 - .62 * np.clip(_r - .28, 0, None) ** 1.4, .25, 1) * 255).astype(np.uint8)] * 3)
_rng = np.random.default_rng(1)
def _paper():
    n = np.zeros((H, W), np.float32)
    for g, a in ((12, 1.), (40, .6), (160, .5)): n += a * cv2.resize(_rng.random((g * 16 // 9, g)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    n = (n - n.mean()) / n.std(); return cv2.merge([np.clip(235 + 11 * n, 190, 255).astype(np.uint8)] * 3)
MASK = cv2.multiply(VIG, _paper(), scale=1 / 235)
GRAIN = [cv2.merge([_rng.integers(0, 13, (H, W), np.uint8)] * 3) for _ in range(6)]
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); buf = np.ndarray((H, W, 4), np.uint8, surf.get_data())




def frame(i):
    t = i / FPS; k = max(j for j, (s, _) in enumerate(SCENES) if s <= t + 1e-6); s0 = SCENES[k][0]
    c = cairo.Context(surf); c.set_source_rgb(0, 0, 0); c.paint(); c.save(); SCENES[k][1](c, t); c.restore(); surf.flush()
    im = cv2.add(cv2.multiply(cv2.cvtColor(buf, cv2.COLOR_BGRA2BGR), MASK, scale=1 / 235), GRAIN[i % 6])
    if k and t - s0 < .16: im = cv2.convertScaleAbs(im, alpha=.35 + .65 * (t - s0) / .16)
    return im


# ------------------------------------------------------------------ sounds
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
def T(d): return np.arange(int(d * SR)) / SR
_R = np.random.default_rng(5)
def noise(x): return _R.standard_normal(len(x))
def boom(d=1.4, f=46): x = T(d); return np.sin(2 * np.pi * f * x * (1 + .25 * np.exp(-x * 9))) * np.exp(-x / (d * .28))
def tick(f=620): x = T(.16); return (np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * f * 1.52 * x)) * np.exp(-x / .022)
def step(): x = T(.28); return band(noise(x), 250, 2600) * np.exp(-((x - .05) / .05) ** 2) * 1.4 + np.sin(2 * np.pi * 75 * x) * np.exp(-x / .05) * .7
def cloth(d=.7): x = T(d); return band(noise(x), 500, 5000) * np.sin(np.pi * x / d) ** 2 * (.7 + .3 * np.sin(2 * np.pi * 9 * x))
def sting(): x = T(1.5); return audio_fx.reverb(band(noise(x), 900, 6500) * np.exp(-x / .16) * 1.1 + sum(np.sin(2 * np.pi * f * x + 4 * np.sin(2 * np.pi * 7 * x)) for f in (622, 659, 932, 987)) * np.exp(-x / .5) * .28 + 1.1 * boom(1.5, 42), 2., .7, .3)


# ------------------------------------------------------------------ captions + mix + render
def _at(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
def ass_head():
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding"]
    for n, sz, col, ol, al, mv in (("Cap", 114, "&H00FFFFFF", 7, 5, 0), ("Ghost", 114, "&H003A3AF0", 7, 5, 0), ("Head", 46, "&H00D8D8D8", 4, 8, 60), ("Hook", 160, "&H00FFFFFF", 12, 5, 0), ("Card", 84, "&H00FFFFFF", 7, 5, 0)):
        L.append(f"Style: {n},Hind,{sz},{col},&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,{ol},3,{al},60,60,{mv},1")
    return L + ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]


PAUSES = {}     # {(phrase text, start): [(pause start, pause end), ...]}: when set, captions follow the real pauses inside a phrase
def _chunk_times(chunks, wt, a, b, gaps):
    """Start and end of every caption chunk; the text's own breaks (… and commas) are pinned to the pauses heard in the voice."""
    for pat in (r"[,…।?!]$", r"[…।?!]$"):
        br = [i for i, c in enumerate(chunks[:-1]) if re.search(pat, c[-1])]
        if br and len(gaps) >= len(br): break
    else: br = []
    gs = sorted(sorted(gaps, key=lambda q: q[0] - q[1])[:len(br)]); seg = list(zip([a] + [q[1] for q in gs], [q[0] for q in gs] + [b])); out = []; i0 = 0
    for (x, y), i1 in zip(seg, [i + 1 for i in br] + [len(chunks)]):
        t = x; W_ = sum(wt[i0:i1])
        for w in wt[i0:i1]: d = (y - x) * w / W_; out.append([t, t + d]); t += d
        i0 = i1
    for k in range(len(out) - 1): out[k][1] = out[k + 1][0]
    return out


def captions(hook, hot, card, hook_end=2.3, cap_y=1440):
    """hook: 2 lines; hot: words shown in yellow; card: [(text, style, y, delay, ass colour or "")]"""
    L = ass_head(); YEL, RED = r"{\c&H0030C8FF&}", r"\c&H002828E6&"
    def ev(a, b, st, tx, lay=1): L.append(f"Dialogue: {lay},{_at(a)},{_at(b)},{st},,0,0,0,,{tx}")
    ev(0, END, "Head", "ANDHERA FILES  •  " + DATA["series_title_hi"], 0)
    for (tx, y), col in zip(hook, ("", RED)): ev(0, hook_end, "Hook", r"{\pos(540,%d)%s\fad(0,200)}%s" % (y, col, tx), 3)
    for sid in IDS:
        for tx, a, b, gh in CUE[sid]:
            chunks, cur = [], []
            for w in tx.split():
                cur.append(w)
                if len(cur) >= 3 or re.search(r"[।?!,…]$", w): chunks.append(cur); cur = []
            if cur: chunks.append(cur)
            wt = [max(len(" ".join(x)), 4) for x in chunks]; tm = _chunk_times(chunks, wt, a, b, PAUSES.get((tx, round(a, 2)), []))
            for ci, (ch, w) in enumerate(zip(chunks, wt)):
                ct, d = tm[ci][0], tm[ci][1] - tm[ci][0]
                body = " ".join(x if gh or x not in hot else YEL + x + r"{\c&H00FFFFFF&}" for x in ch)
                ev(ct, ct + d + (.25 if ci == len(chunks) - 1 else 0), "Ghost" if gh else "Cap", r"{\pos(540,%d)\fscx112\fscy112\t(0,90,\fscx100\fscy100)}" % cap_y + body)
    for tx, st, y, dl, col in card: ev(END + dl, TOTAL, st, r"{\pos(540,%d)\fad(200,0)%s}%s" % (y, col, tx))
    open(f"{CACHE}/subs.ass", "w", encoding="utf-8").write("\n".join(L) + "\n")


def mix(events, cliff, hushes=(), seed=14):
    """events: [(time, samples, gain)]; hushes: times just before which the music drops away."""
    N = int(TOTAL * SR) + 1; fx = np.zeros(N, np.float32)
    for t, x, g in events:
        i = max(int(t * SR), 0); x = x[:max(N - i, 0)]; fx[i:i + len(x)] += (x * g).astype(np.float32)
    sf.write(f"{CACHE}/fx.wav", np.clip(fx * .8, -1, 1), SR)
    mus = audio_fx.score(TOTAL, sorted(START[i] for i in IDS[1:]), cliff, seed=seed)[:N]; tt = np.arange(len(mus)) / SR; g = np.ones(len(mus))
    for h in hushes: g *= 1 - .85 * np.clip((tt - (h - 1.4)) / .9, 0, 1) * (tt < h + .2)
    sf.write(f"{CACHE}/mus.wav", mus * g[:, None], SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{CACHE}/voice.wav", "-i", f"{CACHE}/mus.wav", "-i", f"{CACHE}/fx.wav", "-filter_complex",
        "[0:a]aformat=channel_layouts=stereo:sample_rates=48000,apad,asplit=2[v][key];[1:a]aresample=48000,volume=" + os.environ.get("HS_SCORE_VOL", "0.5") + "[m];[m][key]sidechaincompress=threshold=0.04:ratio=4:attack=30:release=450[md];"
        "[2:a]aformat=channel_layouts=stereo:sample_rates=48000,volume=0.75[f];[md][f][v]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.95[a]",
        "-map", "[a]", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.2f}", f"{CACHE}/mix.m4a"], check=True)


def render(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{CACHE}/mix.m4a",
        "-vf", f"ass={CACHE}/subs.ass:fontsdir={HERE}/fonts", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-maxrate", "8M", "-bufsize", "16M",
        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); return p.wait()


def stills(out, times):
    ims = [cv2.resize(frame(int(float(x) * FPS)), (360, 640), interpolation=cv2.INTER_AREA) for x in times]
    for im, x in zip(ims, times): cv2.putText(im, str(x), (6, 26), 0, .8, (0, 255, 255), 2)
    while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(out, np.vstack([np.hstack(ims[r:r + 6]) for r in range(0, len(ims), 6)]))


def cover(out, t, lines):
    """lines: [(text, y, size, colour)]"""
    cv2.imwrite(f"{CACHE}/cov.png", frame(int(t * FPS)))
    L = ass_head() + [r"Dialogue: 1,0:00:00.00,0:00:05.00,Hook,,0,0,0,,{\pos(540,%d)\fs%d\c%s}%s" % (y, s, c, t_) for t_, y, s, c in lines]
    open(f"{CACHE}/cov.ass", "w", encoding="utf-8").write("\n".join(L) + "\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{CACHE}/cov.png", "-vf", f"ass={CACHE}/cov.ass:fontsdir={HERE}/fonts", "-frames:v", "1", "-update", "1", "-q:v", "2", out], check=True)
