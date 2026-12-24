"""Per-line voice direction for flat-kit reels (Aman, 2026-12-23).

episodes.json may hold "direction": {"base": {...}, "lines": [{...}, ...]} - one dict per spoken phrase, in order
(the phrases are the narration cues: one per sentence ending in । ? !). Keys (all optional; a line inherits "base"):
  pitch (semitones), tempo (1 = as recorded, .9 = slower), formant ("shifted"|"preserved"),
  reverb (wet 0-1), echo (0-1, a slow repeating echo), whisper (0-1: mix of a breathy whispered copy), nasal (0-1),
  dist (0-1 soft distortion), band ([lo, hi] Hz: phone speaker), lowpass (Hz: through a door), gain (dB), fade (dB lost by the end of the line), pre / post (extra silence in s),
  double (0-1: a whispered copy of the same words, slightly late and wide, under the line),
  spans: [{"word": "अलग" | "from": .5, "to": 1, "gain": dB, "echo": 0-1, "whisper": 0-1}] - effects on part of a line.
Times of scenes and phrases are rebuilt from the new lengths, so pictures and subtitles follow the slower delivery.
Call after kit.setup():  IDS, START, CUE, END, TOTAL = direct.apply(kit, DATA)"""
import hashlib, json, os, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, stft, istft

SR = 24000


def _ff(x, af):
    """Run an ffmpeg audio filter over a mono float clip."""
    a, b = "/tmp/_dir_in.wav", "/tmp/_dir_out.wav"
    sf.write(a, x, SR); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a, "-af", af, "-ar", str(SR), "-ac", "1", b], check=True)
    return sf.read(b, dtype="float32")[0]


def _whisper(x, seed=3):
    """Breathy copy: keep the spectrum, throw away the pitch (random phase)."""
    f, t, Z = stft(x, SR, nperseg=1024, noverlap=768)
    ph = np.exp(2j * np.pi * np.random.default_rng(seed).random(Z.shape))
    y = istft(np.abs(Z) * ph, SR, nperseg=1024, noverlap=768)[1][:len(x)].astype(np.float32)
    y = sosfilt(butter(2, 350, "high", fs=SR, output="sos"), y)
    return (y / (np.abs(y).max() + 1e-9) * (np.abs(x).max() + 1e-9)).astype(np.float32)


def _echo(x, k, delay=.32, repeats=6):
    """Slow repeating echo, darker each time; returns x with its tail."""
    n = int(delay * SR); out = np.zeros(len(x) + n * repeats, np.float32); out[:len(x)] += x; e = x.copy()
    for r in range(1, repeats + 1):
        e = sosfilt(butter(1, 3200 - 350 * r, "low", fs=SR, output="sos"), e).astype(np.float32) * (.55 * k + .1)
        out[r * n:r * n + len(e)] += e
    return out


def _reverb(x, wet, secs=2.2):
    import audio_fx
    return audio_fx.reverb(x, secs, .65, wet, seed=11).astype(np.float32) if wet > 0 else x


def _nasal(x, k):
    s = sosfilt(butter(2, [550, 2600], "band", fs=SR, output="sos"), x) * 1.8
    return (x * (1 - k) + s * k).astype(np.float32)


def _dist(x, k):
    if k <= 0: return x
    d = 1 + 9 * k; m = np.abs(x).max() + 1e-9
    return (np.tanh(d * x / m) / np.tanh(d) * m).astype(np.float32)


def _place(text, word):
    i = text.find(word)
    return (0., 1.) if i < 0 else (i / len(text), (i + len(word)) / len(text))


def line(x, text, p):
    """Direct one dry phrase. -> (wet clip incl. tails, dry length in samples)"""
    tempo, pitch = p.get("tempo", 1.), p.get("pitch", 0.)
    if tempo != 1 or pitch:
        x = _ff(x, f"rubberband=tempo={tempo}:pitch={2 ** (pitch / 12):.4f}:formant={p.get('formant', 'shifted')}")
    n = len(x); y = x.copy()
    if p.get("band"):  # e.g. [300, 3400] = a phone speaker / voice note
        lo, hi = p["band"]; y = (sosfilt(butter(4, [lo, hi], "band", fs=SR, output="sos"), y) * 1.6).astype(np.float32); y = _dist(y, .15)
    if p.get("lowpass"):  # e.g. 900 = heard through a closed door
        y = (sosfilt(butter(4, p["lowpass"], "low", fs=SR, output="sos"), y) * 1.3).astype(np.float32)
    if p.get("nasal"): y = _nasal(y, p["nasal"])
    if p.get("whisper"): y = (y * (1 - p["whisper"]) + _whisper(x) * p["whisper"] * 1.3).astype(np.float32)
    y = _dist(y, p.get("dist", 0))
    for s in p.get("spans", []):  # effects on a stretch of the line
        a, b = _place(text, s["word"]) if "word" in s else (s.get("from", 0), s.get("to", 1))
        i, j = int(a * n), int(b * n)
        if i >= j: continue
        seg = y[i:j].copy(); g = 10 ** (s.get("gain", 0) / 20)
        if s.get("whisper"): seg = seg * (1 - s["whisper"]) + _whisper(x[i:j], 7) * s["whisper"] * 1.3
        ramp = np.ones(j - i, np.float32); m = min(240, (j - i) // 4); ramp[:m] = np.linspace(0, 1, m); ramp[-m:] = np.linspace(1, 0, m)
        y[i:j] = y[i:j] * (1 - ramp) + seg * g * ramp
        if s.get("echo"):
            tail = _echo(seg * g, s["echo"])[j - i:]
            y = np.concatenate([y, np.zeros(max(0, j + len(tail) - len(y)), np.float32)]); y[j:j + len(tail)] += tail * .9
    if p.get("fade"):
        env = 10 ** (-np.linspace(0, p["fade"], n) / 20); y[:n] *= env.astype(np.float32)
    if p.get("double"):  # whispered copy of the same words under the line, a little late
        w = _whisper(x, 9) * p["double"]; d = int(.07 * SR)
        y = np.concatenate([y, np.zeros(max(0, n + d - len(y)), np.float32)]); y[d:d + n] += w[:len(y) - d]
    if p.get("echo"): y = _echo(y, p["echo"])
    y = _reverb(y, p.get("reverb", 0), 1.6 + 2 * p.get("reverb", 0))
    return (y * 10 ** (p.get("gain", 0) / 20)).astype(np.float32), n


def apply(kit, data):
    d = data.get("direction")
    if not d: return kit.IDS, kit.START, kit.CUE, kit.END, kit.TOTAL
    raw, sr = sf.read(f"{kit.CACHE}/raw.wav", dtype="float32"); assert sr == SR
    key = hashlib.sha1((json.dumps(d, ensure_ascii=False, sort_keys=True) + str(len(raw)) + os.environ.get("HS_TEMPO_SCALE", "1") + os.environ.get("HS_PAUSE_SCALE", "1") + "v1").encode()).hexdigest()[:12]
    cache = f"{kit.CACHE}/direct_{key}.json"
    if os.path.exists(cache) and os.path.exists(f"{kit.CACHE}/voice_{key}.wav"):
        r = json.load(open(cache, encoding="utf-8"))
    else:
        phrases = [(sid, i, ph) for sid in kit.IDS for i, ph in enumerate(kit.CUE[sid])]
        lines = d["lines"]; assert len(lines) == len(phrases), f"direction has {len(lines)} lines, narration has {len(phrases)} phrases"
        out = np.zeros(int((kit.TOTAL + 30) * SR), np.float32)
        t, prev_b, cue, start = phrases[0][2][1], phrases[0][2][1], {s: [] for s in kit.IDS}, {}
        for k, ((sid, i, (text, a, b, gh)), p0) in enumerate(zip(phrases, lines)):
            p = dict(d.get("base", {})); p.update(p0)
            p["tempo"] = p.get("tempo", 1.) * float(os.environ.get("HS_TEMPO_SCALE", 1)); p["post"] = p.get("post", 0) * float(os.environ.get("HS_PAUSE_SCALE", 1)); p["pre"] = p.get("pre", 0) * float(os.environ.get("HS_PAUSE_SCALE", 1))
            if k: t += a - prev_b  # the original pause (with holds) before this phrase
            t += p.get("pre", 0)
            y, n = line(raw[int(a * SR):int(b * SR)], text, p)
            if i == 0: start[sid] = t - (a - kit.START[sid])
            i0 = int(t * SR); out[i0:i0 + len(y)] += y[:len(out) - i0]
            cue[sid].append([text, t, t + n / SR, gh]); t += n / SR + p.get("post", 0); prev_b = b
        end = t + (kit.END - prev_b); total = end + kit.CARD
        y = out[:int((total + .1) * SR)]
        sf.write(f"{kit.CACHE}/raw_directed.wav", y / (np.abs(y).max() + 1e-9) * .9, SR)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{kit.CACHE}/raw_directed.wav", "-af",
                        "highpass=f=60,equalizer=f=160:t=q:w=1:g=2.5,acompressor=threshold=-22dB:ratio=2.5:attack=10:release=150,loudnorm=I=-15:TP=-1.5",
                        "-ar", str(SR), f"{kit.CACHE}/voice_{key}.wav"], check=True)
        r = {"start": start, "cue": cue, "end": end, "total": total}
        json.dump(r, open(cache, "w"), ensure_ascii=False)
    import shutil; shutil.copy(f"{kit.CACHE}/voice_{key}.wav", f"{kit.CACHE}/voice.wav")
    kit.START, kit.END, kit.TOTAL = r["start"], r["end"], r["total"]
    kit.CUE = {s: [tuple(x) for x in v] for s, v in r["cue"].items()}
    return kit.IDS, kit.START, kit.CUE, kit.END, kit.TOTAL


def word_time(kit, sid, i, word, frac_in_word=0.):
    """Approximate time of a word inside phrase i of scene sid (by its position in the text)."""
    text, a, b, _ = kit.CUE[sid][i]; f0, f1 = _place(text, word)
    return a + (b - a) * (f0 + (f1 - f0) * frac_in_word)


def cold_open(kit, sid, i, gap=.5, pad=.25):
    """Flash-forward: put phrase i of scene sid (e.g. the scariest line) at the very start, then the reel from the top.
    Shifts every time by the teaser length and rewrites CACHE/voice.wav. Returns (IDS, START, CUE, END, TOTAL, D)."""
    v, sr = sf.read(f"{kit.CACHE}/voice.wav", dtype="float32")
    text, a, b, gh = kit.CUE[sid][i]
    clip = v[max(0, int((a - .05) * sr)):int((b + pad) * sr)]
    lead = np.zeros(int(.15 * sr), v.dtype)
    teaser = np.concatenate([lead, clip, np.zeros(int(gap * sr), v.dtype)])
    D = len(teaser) / sr
    sf.write(f"{kit.CACHE}/voice.wav", np.concatenate([teaser, v]), sr)
    kit.START = {k: x + D for k, x in kit.START.items()}
    kit.CUE = {k: [(tx, x0 + D, x1 + D, g) for tx, x0, x1, g in v_] for k, v_ in kit.CUE.items()}
    kit.END += D; kit.TOTAL += D
    kit.COLD = (text, .15, .15 + (b + pad - a + .05), gh)
    return kit.IDS, kit.START, kit.CUE, kit.END, kit.TOTAL, D
