"""Voice pacing, ghost-voice effect and a generated horror score for render.py."""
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
    """-> list of (phrase, is_ghost, pause_after). {…} marks a ghost line."""
    out = []
    for m in re.finditer(r"\{([^}]*)\}|([^{]+)", text):
        seg, ghost = (m.group(1), True) if m.group(1) is not None else (m.group(2), False)
        for p in re.findall(r"[^।.?!]+[।.?!]*", seg):
            p = p.strip()
            if not re.search(r"\w", p):
                continue
            end = p[-1]
            out.append((p, ghost, PAUSE.get(end, 0.12)))
    return out


def caption_text(text):
    return text.replace("{", "").replace("}", "")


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


def ghostify(x):
    """Eerie voice: lower, breathy whisper layer, reverse-swell and long tail."""
    tmp_in, tmp_out = "/tmp/_g_in.wav", "/tmp/_g_out.wav"
    sf.write(tmp_in, x, SR)
    _run(["ffmpeg", "-y", "-i", tmp_in, "-af", "rubberband=pitch=0.88:formant=preserved,"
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
    return np.concatenate([pre, tail])


# ---------------------------------------------------------------- speech
def speak(kokoro, scenes_text, voice, speed, lang, ghost_voice="hf_beta", lead=0.4):
    """Synthesise every scene phrase by phrase.
    Returns audio, per-scene durations, per-scene phrase timings [(text, t0, t1)]."""
    pieces, durs, timings = [np.zeros(int(lead * SR), np.float32)], [], []
    t = lead
    for si, text in enumerate(scenes_text):
        phrases = split_phrases(text)
        scene_t0, ph_t = t, []
        for pi, (p, ghost, pause) in enumerate(phrases):
            clean = p.replace("…", ",").replace("।", ".").strip(" ,")
            last_of_last = si == len(scenes_text) - 1 and pi == len(phrases) - 1
            sp = speed * (0.93 if last_of_last else 1.0)
            s, _ = kokoro.create(clean, voice=ghost_voice if ghost else voice,
                                 speed=sp * (0.85 if ghost else 1.0), lang=lang)
            s = s.astype(np.float32)
            if ghost:
                gap = np.zeros(int(0.35 * SR), np.float32)
                pieces.append(gap); t += len(gap) / SR
                s = ghostify(s).astype(np.float32)
            ph_t.append((caption_text(p), t, t + len(s) / SR, ghost))
            pieces.append(s); t += len(s) / SR
            pz = np.zeros(int((pause + (0.25 if ghost else 0)) * SR), np.float32)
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
