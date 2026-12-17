"""Voice pacing, ghost-voice effect and a generated horror score for render.py."""
import math
import os, re, subprocess
import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt

SR = 24000
PAUSE = {"।": 0.28, ".": 0.28, "?": 0.34, "!": 0.32, "…": 0.28}


def _run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stderr[-2000:])


# ---------------------------------------------------------------- text
def split_phrases(text):
    """-> list of (phrase, ghost, pause_after). {…} marks a ghost line (ghost=True, episodes' ghost_voice);
    {f:…} a female character/ghost line, {m:…} a deep male one (ghost="f" / "m")."""
    out = []
    for m in re.finditer(r"\{(?:([mf]):)?([^}]*)\}|([^{]+)", text):
        seg, ghost = (m.group(2), m.group(1) or True) if m.group(3) is None else (m.group(3), False)
        for p in re.findall(r"[^।.?!]+[।.?!]*", seg):
            p = p.strip()
            if not re.search(r"\w", p):
                continue
            end = p[-1]
            out.append((p, ghost, PAUSE.get(end, 0.12)))
    return out


def caption_text(text):
    return re.sub(r"\{[mf]:", "", text).replace("{", "").replace("}", "")


# ---------------------------------------------------------------- dsp
def _ir(seconds, decay, seed, sr=SR):
    rng = np.random.default_rng(seed)
    n = int(seconds * sr)
    t = np.arange(n) / sr
    ir = rng.standard_normal(n) * np.exp(-t / decay)
    sos = butter(2, 5000, "low", fs=sr, output="sos")
    ir = sosfilt(sos, ir)
    ir[: int(0.012 * sr)] *= np.linspace(0, 1, int(0.012 * sr))
    return ir / np.sqrt(np.sum(ir ** 2))


def reverb(x, seconds=2.0, decay=0.6, wet=0.3, seed=1):
    y = fftconvolve(x, _ir(seconds, decay, seed))[: len(x) + int(seconds * SR)]
    dry = np.concatenate([x, np.zeros(len(y) - len(x))])
    return dry * (1 - wet) + y * wet


def ghostify(x, pitch=0.88):
    """Eerie voice: lower, breathy whisper layer, reverse-swell and long tail."""
    tmp_in, tmp_out = "/tmp/_g_in.wav", "/tmp/_g_out.wav"
    sf.write(tmp_in, x, SR)
    _run(["ffmpeg", "-y", "-i", tmp_in, "-af", f"rubberband=pitch={pitch}:formant=preserved,"
          "tremolo=f=6:d=0.25,highpass=f=120", tmp_out])
    low, _ = sf.read(tmp_out)
    low = low[: len(x)] if len(low) >= len(x) else np.pad(low, (0, len(x) - len(low)))
    # whisper: noise shaped by the voice envelope, band-limited
    env = np.abs(x)
    k = int(0.02 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    rng = np.random.default_rng(7)
    sos = butter(2, [1800, 7000], "band", fs=SR, output="sos")
    whisper = sosfilt(sos, rng.standard_normal(len(x))) * env * 2.2
    g = low * 0.85 + whisper * 0.6
    # reverse-reverb swell in front
    pre = fftconvolve(g[::-1], _ir(1.2, 0.35, 3))[: len(g) + int(0.6 * SR)][::-1]
    pre = pre[: int(0.6 * SR)] * 0.5
    tail = reverb(g, 2.5, 0.9, 0.45, seed=5)
    tail = tail[: len(g) + int(1.0 * SR)]  # keep 1 s of echo, then fade (tight pacing since 2026-12-14)
    f = int(0.4 * SR)
    tail[-f:] *= np.linspace(1, 0, f)
    return np.concatenate([pre, tail])


# ---------------------------------------------------------------- speech
def _scene_takes(tts, phrases, voice, speed):
    """Natural delivery: the narrator reads all his neighbouring phrases of a scene in ONE take, and the take is cut at its own
    pauses. Returns {phrase index: samples}; a run whose pauses don't match the text is left out, so it is voiced phrase by phrase."""
    out, i = {}, 0
    while i < len(phrases):
        j = i
        while j < len(phrases) and not phrases[j][1]: j += 1
        if j - i >= 2:
            tx = [re.sub(r"\s*…\s*", ", ", p[0].strip(" …,")) for p in phrases[i:j]]
            full = " ".join(x if re.search(r"[।?!]$", x) else x + "," for x in tx)
            w, _ = tts.create(full, voice=voice, speed=speed)
            e = np.sqrt(np.convolve(w.astype(np.float64) ** 2, np.ones(480) / 480, mode="same")); q = e < 0.035 * np.percentile(e, 95)
            d = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0])); runs = [(a, b) for a, b in zip(d[::2], d[1::2]) if b - a > 0.07 * SR and a > 0.15 * SR and b < len(w) - 0.1 * SR]
            n = np.cumsum([max(len(x), 4) for x in tx]); want = n[:-1] / n[-1] * len(w); m = len(want); tol = 0.16 * len(w) + 0.15 * SR
            best = {(-1, -1): (0.0, [])}  # choose one pause per phrase end: near the expected place, the longer the better
            for k in range(m):
                new = {}
                for (pk, pr), (c, path) in best.items():
                    for r in range(pr + 1, len(runs)):
                        mid = sum(runs[r]) / 2
                        if abs(mid - want[k]) > tol: continue
                        cost = c + abs(mid - want[k]) / SR - 2.2 * min((runs[r][1] - runs[r][0]) / SR, 0.5)
                        if (k, r) not in new or cost < new[(k, r)][0]: new[(k, r)] = (cost, path + [r])
                best = new
            if best:
                cut = [runs[r] for r in min(best.values(), key=lambda v: v[0])[1]]
                st = [0] + [b for a, b in cut]; en = [a for a, b in cut] + [len(w)]
                for x, (a, b) in enumerate(zip(st, en)): out[i + x] = w[max(a - 480, 0): min(b + 960, len(w))].astype(np.float32)
                print(f"  one take, {j - i} phrases", flush=True)
            else: print("  pauses unclear, phrase by phrase:", full[:50], flush=True)
        i = max(j, i) + 1
    return out


CAST_VOICES = {"indic": ("indic_male", "indic_female"), "manan": ("ratan_hi_documentary", "simran_hi_narration")}  # {m:} and {f:} lines


def speak(kokoro, scenes_text, voice, speed, lang, ghost_voice="hf_beta", lead=0.4):
    """Synthesise every scene phrase by phrase.
    Returns audio, per-scene durations, per-scene phrase timings [(text, t0, t1)]."""
    pieces, durs, timings = [np.zeros(int(lead * SR), np.float32)], [], []
    t = lead
    for si, text in enumerate(scenes_text):
        phrases = split_phrases(text)
        scene_t0, ph_t = t, []
        ready = _scene_takes(kokoro, phrases, voice, speed) if voice == "manan" else {}
        for pi, (p, ghost, pause) in enumerate(phrases):
            clean = p.replace("…", ",").replace("।", ".").strip(" ,")
            last_of_last = si == len(scenes_text) - 1 and pi == len(phrases) - 1
            sp = speed * (0.93 if last_of_last else 1.0)
            m, f = CAST_VOICES.get(voice.split("_")[0], ("hm_omega", "hf_beta"))
            v = {"m": m, "f": f, True: ghost_voice}.get(ghost, voice)
            s = ready.get(pi)
            if s is None:
                s, _ = kokoro.create(clean, voice=v, speed=sp * (0.85 if ghost else 1.0), lang=lang)
            s = s.astype(np.float32)
            if ghost:
                gap = np.zeros(int(0.2 * SR), np.float32)
                pieces.append(gap); t += len(gap) / SR
                s = ghostify(s, pitch={"m": 0.74, "f": 0.96}.get(ghost, 0.88)).astype(np.float32)
            ph_t.append((caption_text(p), t, t + len(s) / SR, ghost))
            pieces.append(s); t += len(s) / SR
            pz = np.zeros(int(pause * SR), np.float32)
            pieces.append(pz); t += len(pz) / SR
        tail = np.zeros(int(0.25 * SR), np.float32)
        pieces.append(tail); t += len(tail) / SR
        durs.append(t - scene_t0)
        timings.append(ph_t)
    pieces.append(np.zeros(int(1.4 * SR), np.float32))
    audio = np.concatenate(pieces)
    return audio, durs, timings, len(audio) / SR


def polish_voice(raw_wav, out_wav):
    """Natural, close narrator: no pitch warping, warm low end, small room."""
    _run(["ffmpeg", "-y", "-i", raw_wav, "-af",
          "highpass=f=75,equalizer=f=180:t=q:w=1:g=3,equalizer=f=3500:t=q:w=1.2:g=2,"
          "deesser=i=0.3,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,"
          "aecho=0.85:0.5:28|52:0.10|0.06,loudnorm=I=-15:TP=-1.5", out_wav])


# ---------------------------------------------------------------- score
NOTE = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate(
    ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(name):
    m = re.match(r"([A-G]#?)(\d)", name)
    return NOTE[m.group(1)] * 2 ** (int(m.group(2)) - 4)


# a slightly-off minor lullaby (D minor)
MELODY = ["A4", "D5", "F5", "E5", "D5", "C#5", "D5", None,
          "A4", "D5", "F5", "G5", "F5", "E5", "A4", None,
          "Bb4", "D5", "F5", "E5", "D5", "C#5", "E5", "D5", None, None]
CHORDS = [["D3", "F3", "A3"], ["A#2", "D3", "F3"], ["G2", "A#2", "D3"], ["A2", "C#3", "E3"]]


def _note_name(n):
    return n.replace("Bb", "A#")


def score(total, scene_starts, cliff_t, seed=0):
    """Light horror bed: dark pad + detuned music box + heartbeat/riser for the cliffhanger."""
    rng = np.random.default_rng(seed)
    n = int(total * SR) + 1
    t = np.arange(n) / SR
    out = np.zeros((n, 2), np.float32)

    # pad (band-limited saws, detuned), 8 s per chord with crossfades
    pad = np.zeros(n, np.float32)
    seg = 8.0
    for ci in range(int(total // seg) + 2):
        chord = CHORDS[ci % len(CHORDS)]
        a, b = ci * seg - 1.5, (ci + 1) * seg + 1.5
        i0, i1 = max(int(a * SR), 0), min(int(b * SR), n)
        if i0 >= i1:
            continue
        tt = t[i0:i1]
        env = np.clip(np.minimum((tt - a) / 2.0, (b - tt) / 2.0), 0, 1)
        sig = np.zeros(len(tt))
        for note in chord:
            f0 = hz(_note_name(note))
            for det in (-0.006, 0, 0.007):
                f = f0 * (1 + det)
                for k in range(1, 7):
                    sig += np.sin(2 * np.pi * f * k * tt + rng.random() * 6) / (k ** 1.6)
        pad[i0:i1] += (sig * env).astype(np.float32)
    pad /= (np.max(np.abs(pad)) + 1e-9)
    pad *= 0.20 * (0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t))

    # music box (stops at the cliffhanger)
    box = np.zeros(n, np.float32)
    step, start = 0.62, 1.2
    i = 0
    tm = start
    stop = cliff_t if cliff_t else total
    while tm < stop - 1.0:
        name = MELODY[i % len(MELODY)]
        if name:
            f = hz(_note_name(name)) * 2 ** (rng.uniform(-12, 12) / 1200)
            i0 = int(tm * SR); L = min(int(2.2 * SR), n - i0)
            tt = np.arange(L) / SR
            env = np.exp(-tt / 0.75) * np.minimum(tt / 0.004, 1)
            s = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt)
                 + 0.10 * np.sin(2 * np.pi * 3.01 * f * tt) + 0.07 * np.sin(2 * np.pi * 4.16 * f * tt))
            box[i0:i0 + L] += (s * env * 0.16).astype(np.float32)
        tm += step * (1.0 + rng.uniform(-0.04, 0.06))  # wobbly, like a dying music box
        i += 1
    boxL = reverb(box, 2.6, 0.9, 0.5, seed=11)[:n]
    boxR = reverb(box, 2.6, 0.9, 0.5, seed=12)[:n]

    # low hits at scene changes
    hits = np.zeros(n, np.float32)
    for st in scene_starts[1:]:
        i0 = int(st * SR); L = min(int(1.4 * SR), n - i0)
        if L <= 0:
            continue
        tt = np.arange(L) / SR
        hits[i0:i0 + L] += (np.sin(2 * np.pi * 44 * tt) * np.exp(-tt / 0.45) * 0.30).astype(np.float32)

    # cliffhanger: riser into it, then a heartbeat
    tension = np.zeros(n, np.float32)
    if cliff_t:
        r0, r1 = max(cliff_t - 3.5, 0), cliff_t
        i0, i1 = int(r0 * SR), int(r1 * SR)
        tt = np.arange(i1 - i0) / SR
        frac = tt / max(tt[-1], 1e-6)
        sos = butter(2, [300, 3000], "band", fs=SR, output="sos")
        noise = sosfilt(sos, rng.standard_normal(len(tt)))
        rise = noise * frac ** 2 * 0.18 + np.sin(2 * np.pi * (200 * tt + 120 * tt ** 2)) * frac ** 3 * 0.05
        tension[i0:i1] += rise.astype(np.float32)
        beat = 60 / 64
        bt = cliff_t
        while bt < total - 0.5:
            for off, amp in ((0, 0.55), (0.22, 0.38)):
                j0 = int((bt + off) * SR); L = min(int(0.35 * SR), n - j0)
                if L <= 0:
                    continue
                tt = np.arange(L) / SR
                tension[j0:j0 + L] += (np.sin(2 * np.pi * 52 * tt) * np.exp(-tt / 0.07) * amp).astype(np.float32)
            bt += beat

    out[:, 0] = pad + boxL + hits + tension
    out[:, 1] = pad + boxR + hits + tension
    out /= (np.max(np.abs(out)) + 1e-9)
    return out * 0.7


# ---------------------------------------------------------------- Hindi-native voice (AI4Bharat Indic-TTS)
class IndicTTS:
    """FastPitch + HiFi-GAN trained on native Hindi speakers. Voices: indic_male, indic_female."""

    def __init__(self, model_dir):
        import json, warnings
        warnings.filterwarnings("ignore")
        cfg = os.path.join(model_dir, "fastpitch", "config.json")
        c = json.load(open(cfg))
        want = os.path.join(model_dir, "fastpitch", "speakers.pth")
        if c.get("speakers_file") != want:
            c["speakers_file"] = want
            if "model_args" in c:
                c["model_args"]["speakers_file"] = want
            json.dump(c, open(cfg, "w"))
        from TTS.utils.synthesizer import Synthesizer
        self.s = Synthesizer(tts_checkpoint=os.path.join(model_dir, "fastpitch", "best_model.pth"), tts_config_path=cfg,
                             vocoder_checkpoint=os.path.join(model_dir, "hifigan", "best_model.pth"),
                             vocoder_config=os.path.join(model_dir, "hifigan", "config.json"), use_cuda=False)

    def create(self, text, voice="indic_male", speed=1.0, lang="hi"):
        from scipy.signal import resample_poly
        spk = "female" if "female" in voice else "male"
        text = re.sub(r"[^\u0900-\u097F\s,.!?\-:;]", " ", text).replace("।", ".")
        wav = np.array(self.s.tts(text, speaker_name=spk), dtype=np.float32)
        wav = resample_poly(wav, 160, 147).astype(np.float32)  # 22050 -> 24000
        if abs(speed - 1.0) > 0.01:
            tmp_in, tmp_out = "/tmp/_s_in.wav", "/tmp/_s_out.wav"
            sf.write(tmp_in, wav, SR)
            _run(["ffmpeg", "-y", "-i", tmp_in, "-af", f"rubberband=tempo={speed}:formant=preserved", tmp_out])
            wav, _ = sf.read(tmp_out, dtype="float32")
        # trim leading/trailing silence so our own gaps control pacing
        idx = np.where(np.abs(wav) > 0.01)[0]
        if len(idx):
            wav = wav[max(idx[0] - 240, 0): idx[-1] + 2400]
        return wav, SR


class SarvamTTS:
    """Sarvam Bulbul v4 Flash over its API (narrator = Manan). No key in this code or repo: Claude's network secret for
    api.sarvam.ai adds the api-subscription-key header outside the session. Clips are cached, so a re-render costs nothing."""
    URL = os.environ.get("SARVAM_URL", "https://api.sarvam.ai/text-to-speech")
    NARRATOR = "manan_hi_conversational"

    def __init__(self, pace=0.92, temperature=0.75, cache="/tmp/sarvam_cache"):
        self.pace, self.temperature, self.cache = pace, temperature, cache
        os.makedirs(cache, exist_ok=True)

    def create(self, text, voice="manan", speed=1.0, lang="hi"):
        import base64, hashlib, io, json, time, urllib.error, urllib.request
        body = {"text": text.strip().replace(".", "।"), "language_code": "hi-IN", "model": "bulbul:v4-flash",
                "speaker": self.NARRATOR if voice == "manan" else voice, "pace": round(self.pace * speed, 3),
                "temperature": self.temperature, "speech_sample_rate": SR, "output_audio_codec": "wav"}
        raw = json.dumps(body, ensure_ascii=False, sort_keys=True).encode()
        fn = os.path.join(self.cache, hashlib.sha1(raw).hexdigest() + ".wav")
        if not os.path.exists(fn):
            for k in range(4):
                try:
                    rq = urllib.request.Request(self.URL, raw, {"Content-Type": "application/json"})
                    data = base64.b64decode(json.load(urllib.request.urlopen(rq, timeout=60))["audios"][0])
                    break
                except urllib.error.HTTPError as e:
                    if e.code not in (429, 500, 502, 503) or k == 3:
                        raise RuntimeError(f"Sarvam HTTP {e.code}: {e.read()[:300]!r}") from e
                    time.sleep(2 ** (k + 1))
            sf.read(io.BytesIO(data))  # must be real audio before it is cached
            open(fn, "wb").write(data)
        wav, sr = sf.read(fn, dtype="float32")
        wav = wav.mean(1) if wav.ndim > 1 else wav
        if sr != SR:
            from scipy.signal import resample_poly
            g = math.gcd(sr, SR); wav = resample_poly(wav, SR // g, sr // g).astype(np.float32)
        idx = np.where(np.abs(wav) > 0.01)[0]
        return (wav[max(idx[0] - 240, 0): idx[-1] + 2400] if len(idx) else wav), SR


def narrator(model_dir):
    """-> (tts, voice, ghost voice). Manan when Sarvam answers, otherwise the old voice A with a loud warning.
    HS_VOICE=indic_male forces the old voice; HS_VOICE=manan refuses to fall back."""
    want = os.environ.get("HS_VOICE", "")
    if not want.startswith("indic"):
        try:
            t = SarvamTTS(); t.create("नमस्ते।")
            return t, "manan", CAST_VOICES["manan"][1]
        except Exception as e:
            if want == "manan":
                raise
            print(f"WARNING: Manan (Sarvam) is not available, using the OLD voice A: {e}", flush=True)
    return IndicTTS(model_dir), "indic_male", "indic_female"


# ---------------------------------------------------------------- Aman's own recording
def _vad(x, sr=SR, frame=0.02):
    """Speech activity from 200-4000 Hz band energy. Returns bool per frame and frame length."""
    sos = butter(4, [200, 4000], "band", fs=sr, output="sos")
    b = sosfilt(sos, x)
    n = int(frame * sr)
    e = np.array([np.sqrt(np.mean(b[i:i + n] ** 2)) + 1e-9 for i in range(0, len(b) - n, n)])
    db = 20 * np.log10(e)
    floor = np.percentile(db, 15)
    act = db > floor + 9
    # close tiny gaps (< 120 ms) and drop tiny blips (< 80 ms)
    k = 6
    for i in range(len(act) - k):
        if act[i] and act[i + k] and not act[i + 1:i + k].all():
            act[i + 1:i + k] = True
    out = act.copy(); i = 0
    while i < len(act):
        if act[i]:
            j = i
            while j < len(act) and act[j]:
                j += 1
            if j - i < 4:
                out[i:j] = False
            i = j
        else:
            i += 1
    return out, frame


def _pauses(act, frame, min_len=0.22):
    res, i = [], 0
    while i < len(act):
        if not act[i]:
            j = i
            while j < len(act) and not act[j]:
                j += 1
            if (j - i) * frame >= min_len:
                res.append((i * frame, j * frame))
            i = j
        else:
            i += 1
    return res


def _syllables(t):
    n = 0
    for i, ch in enumerate(t):
        if "\u0915" <= ch <= "\u0939" or "\u0958" <= ch <= "\u095F":
            nxt = t[i + 1:i + 3]
            if not nxt.startswith("\u094d") and not (nxt[:1] == "\u093c" and nxt[1:2] == "\u094d"):
                n += 1
        elif "\u0905" <= ch <= "\u0914":
            n += 1
        elif ch.isdigit():
            n += 1.5
    return max(n, 1)


def from_recording(path, scenes_text, lead=0.4, max_pause=0.6, break_pause=0.75, tempo=1.0, work="/tmp",
                   speech_span=None, scene_breaks=None):
    """Clean Aman's recorded voice, tighten long pauses and time captions to it.
    speech_span=(start, end) and scene_breaks=[pause start times] (original-take seconds) override auto-detection.
    Returns the same shape as speak(): audio, scene durations, phrase timings, total."""
    clean = os.path.join(work, "rec_clean.wav")
    _run(["ffmpeg", "-y", "-i", path, "-ac", "1", "-ar", str(SR), "-af",
          "highpass=f=90,lowpass=f=9000,afftdn=nr=14:nf=-42:tn=1,"
          "equalizer=f=200:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=3,deesser=i=0.35,"
          "acompressor=threshold=-24dB:ratio=3.5:attack=6:release=150:makeup=2,"
          "loudnorm=I=-15:TP=-1.5:LRA=7", clean])
    x, _ = sf.read(clean, dtype="float32")
    act, fr = _vad(x)
    if speech_span:
        s0, s1 = speech_span
    else:
        idx = np.where(act)[0]; s0, s1 = idx[0] * fr, (idx[-1] + 1) * fr
    P = [(a, b) for a, b in _pauses(act, fr, 0.18) if a > s0 and b < s1]
    # phrases + syllable weights
    phrases = []
    for si, text in enumerate(scenes_text):
        for ph in re.findall(r"[^,…।.?!]+[,…।.?!]*", caption_text(text)):
            if re.search(r"\w", ph):
                phrases.append((si, ph.strip(), _syllables(ph)))
    sc_w = [sum(w for s, _, w in phrases if s == si) for si in range(len(scenes_text))]
    speech_time = lambda a, b: (b - a) - sum(max(0, min(q, b) - max(p, a)) for p, q in P)
    def at_share(a, b, share):  # time in [a,b] where `share` of the speaking time has passed
        target, acc, t = speech_time(a, b) * share, 0.0, a
        for p, q in [(p, q) for p, q in P if p >= a and q <= b] + [(b, b)]:
            if acc + (p - t) >= target:
                return t + (target - acc)
            acc += p - t; t = q
        return b
    # scene breaks
    if scene_breaks is None:
        scene_breaks, a = [], s0
        for si in range(len(scenes_text) - 1):
            exp = at_share(a, s1, sc_w[si] / sum(sc_w[si:]))
            cand = [(q - p) - 0.35 * abs((p + q) / 2 - exp) for p, q in P]
            p, q = P[int(np.argmax(cand))]
            scene_breaks.append(p); a = q
    bk = []
    for b in scene_breaks:  # snap to this detector's own pause nearest the given break
        near = [(p, q) for p, q in P if p - 0.7 < b < q + 0.7]
        bk.append(max(near, key=lambda r: r[1] - r[0]) if near else (b, b + 0.3))
    # phrase boundaries inside each scene, snapped to nearby pauses
    bounds = []
    edges = [s0] + [q for _, q in bk]
    ends = [p for p, _ in bk] + [s1]
    for si in range(len(scenes_text)):
        a, b = edges[si], ends[si]
        ws = [w for s, _, w in phrases if s == si]
        cum, tot = 0, sum(ws)
        bounds.append(a)
        for w in ws[:-1]:
            cum += w
            t = at_share(a, b, cum / tot)
            prev = bounds[-1]
            lim = min(0.9, 0.4 * (t - prev))
            near = [(p, q) for p, q in P if a < p and q < b and abs((p + q) / 2 - t) < lim]
            if near:
                p, q = min(near, key=lambda r: abs((r[0] + r[1]) / 2 - t)); t = (p + q) / 2
            bounds.append(max(t, prev + 0.45))
    bounds.append(s1)
    # edit: cut to speech, cap pauses, then tempo; keep a time map
    segs, t = [], s0 - 0.1
    cuts = []
    for p, q in P:
        cap = break_pause if (p, q) in bk else max_pause
        if q - p > cap:
            cuts.append((p + cap / 2, q - cap / 2))
    pieces, mapping, out_t, last = [], [], 0.0, s0 - 0.1
    for c0, c1 in cuts + [(s1 + 0.35, s1 + 0.35)]:
        seg = x[int(last * SR):int(c0 * SR)].copy()
        f = int(0.01 * SR)
        if len(seg) > 2 * f:
            seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        mapping.append((last, c0, out_t)); pieces.append(seg); out_t += len(seg) / SR; last = c1
    y = np.concatenate(pieces)
    def remap(tt):
        for a, b, o in mapping:
            if tt <= b:
                return o + max(tt - a, 0)
        return out_t
    if abs(tempo - 1.0) > 0.01:
        sf.write(os.path.join(work, "rec_t.wav"), y, SR)
        _run(["ffmpeg", "-y", "-i", os.path.join(work, "rec_t.wav"), "-af",
              f"rubberband=tempo={tempo}:formant=preserved", os.path.join(work, "rec_t2.wav")])
        y, _ = sf.read(os.path.join(work, "rec_t2.wav"), dtype="float32")
    conv = lambda tt: lead + remap(tt) / tempo
    y = np.concatenate([np.zeros(int(lead * SR), np.float32), y, np.zeros(int(1.4 * SR), np.float32)])
    total = len(y) / SR
    timings = [[] for _ in scenes_text]
    for k, (si, ph, _) in enumerate(phrases):
        timings[si].append((ph, conv(bounds[k]), conv(bounds[k + 1]), False))
    starts = [lead] + [timings[si][0][1] for si in range(1, len(scenes_text))]
    durs = [e - s for s, e in zip(starts, starts[1:] + [total - 1.4])]
    return y, durs, timings, total


def align_to_reference(rec, ref, ref_timings, hop=0.01):
    """Map phrase timings from a TTS reference of the same script onto Aman's recording (MFCC + DTW)."""
    import librosa
    def feats(y):
        m = librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=20, hop_length=int(hop * SR), n_fft=1024)[1:]
        m = (m - m.mean(1, keepdims=True)) / (m.std(1, keepdims=True) + 1e-6)
        return m
    A, B = feats(ref), feats(rec)
    D, wp = librosa.sequence.dtw(X=A, Y=B, metric="cosine")
    wp = wp[::-1]
    ref_f, rec_f = wp[:, 0], wp[:, 1]
    def map_t(t):
        i = np.searchsorted(ref_f, int(t / hop))
        i = min(i, len(rec_f) - 1)
        return rec_f[i] * hop
    out = []
    for ph in ref_timings:
        out.append([(p, map_t(a), map_t(b), g) for p, a, b, g in ph])
    return out
