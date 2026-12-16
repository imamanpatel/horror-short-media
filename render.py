#!/usr/bin/env python3
"""Render one horror Short (1080x1920 MP4) from a series episodes.json.

usage: python3 render.py <series_dir> <part> <hi|en> <out.mp4>

Needs: ffmpeg (with libass), kokoro-onnx, soundfile, numpy, Pillow
Model files: models/kokoro-v1.0.onnx, models/voices-v1.0.bin (next to this script)
"""
import json, os, re, subprocess, sys, tempfile, shutil
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
SR = 24000
VOICE = {"hi": ("indic_male", 1.0, "hi"), "en": ("am_onyx", 0.95, "en-us")}
GAP = 0.35  # silence after each scene (s)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit("command failed: " + " ".join(cmd[:6]))


def tts(texts, lang, work):
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(HERE, "models/kokoro-v1.0.onnx"),
               os.path.join(HERE, "models/voices-v1.0.bin"))
    voice, speed, code = VOICE[lang]
    durs, chunks = [], []
    for t in texts:
        clean = t.replace("…", ", ").replace("—", ", ")
        s, sr = k.create(clean, voice=voice, speed=speed, lang=code)
        s = np.concatenate([s, np.zeros(int(GAP * sr), dtype=s.dtype)])
        chunks.append(s)
        durs.append(len(s) / sr)
    lead = np.zeros(int(0.25 * SR), dtype=chunks[0].dtype)
    audio = np.concatenate([lead] + chunks + [np.zeros(int(1.2 * SR), dtype=chunks[0].dtype)])
    raw = os.path.join(work, "voice_raw.wav")
    sf.write(raw, audio, SR)
    return raw, durs, 0.25, len(audio) / SR


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def chunk_words(text, n):
    words = [w for w in re.split(r"\s+", text.strip()) if w]
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= n or re.search(r"[।.?!,…]$", w):
            out.append(" ".join(cur)); cur = []
    if cur:
        out.append(" ".join(cur))
    return out


def build_ass(scenes, lang, timings, total, header, cta, path, hook=None, hook_end=3.0, hook2=None):
    font = "Hind" if lang == "hi" else "Anton"
    size = 108 if lang == "hi" else 110
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Cap,{font},{size},&H00FFFFFF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,7,3,2,70,70,560,1",
        f"Style: Hot,{font},{size},&H0000D7FF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,7,3,2,70,70,560,1",
        f"Style: Ghost,{font},{size},&H003030E0,&H000000FF,&H00000000,&H96000000,1,1,0,0,100,100,0,0,1,7,3,2,70,70,560,1",
        f"Style: Head,{font},52,&H00E6E6E6,&H000000FF,&H00101010,&H64000000,1,0,0,0,100,100,0,0,1,4,0,8,40,40,110,1",
        f"Style: Cta,{font},84,&H00FFFFFF,&H000000FF,&H000000B4,&H96000000,1,0,0,0,100,100,0,0,1,8,0,5,60,60,0,1",
        f"Style: Hook,{font},{124 if lang == 'hi' else 130},&H00FFFFFF,&H000000FF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,1,11,5,5,50,50,0,1",
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    lines.append(f"Dialogue: 0,{ass_time(0)},{ass_time(total)},Head,,0,0,0,,{header}")
    if hook:  # big on-screen hook from the very first frame (stops the scroll)
        hl = [l.strip() for l in hook.split("\n") if l.strip()]
        y = 640 - (len(hl) - 1) * 70
        for i, l in enumerate(hl):
            col = r"\c&H002828E6&" if i == len(hl) - 1 and len(hl) > 1 else ""
            anim = r"{\pos(540,%d)%s\fscx135\fscy135\t(0,160,\fscx100\fscy100)\fad(0,220)}" % (y, col)
            lines.append(f"Dialogue: 3,{ass_time(0)},{ass_time(hook_end)},Hook,,0,0,0,,{anim}{l}")
            y += 150
    if hook2:  # second line takes over when the hook ends, so the screen keeps changing until ~6 s
        hl = [l.strip() for l in hook2.split("\n") if l.strip()]
        y = 640 - (len(hl) - 1) * 70
        for i, l in enumerate(hl):
            col = r"\c&H0000D7FF&" if i == len(hl) - 1 else ""
            anim = r"{\pos(540,%d)%s\fscx135\fscy135\t(0,160,\fscx100\fscy100)\fad(0,220)}" % (y, col)
            lines.append(f"Dialogue: 3,{ass_time(hook_end)},{ass_time(hook_end + 2.8)},Hook,,0,0,0,,{anim}{l}")
            y += 150
    per = 3
    for si, (sc, phs) in enumerate(zip(scenes, timings)):
        for pi, (text, t0, t1, ghost) in enumerate(phs):
            chunks = chunk_words(text, per)
            weights = [max(len(c), 4) for c in chunks]
            tot = sum(weights)
            ct = t0
            last_phrase = pi == len(phs) - 1
            for i, c in enumerate(chunks):
                cd = (t1 - t0) * weights[i] / tot
                hot = (si == 0 and pi == 0 and i == 0) or (sc.get("cliff") and last_phrase)
                style = "Ghost" if ghost else ("Hot" if hot else "Cap")
                pop = r"{\fscx112\fscy112\t(0,90,\fscx100\fscy100)}"
                end = ct + cd if i < len(chunks) - 1 else max(ct + cd, min(t1 + 0.25, ct + cd + 0.4))
                lines.append(f"Dialogue: 1,{ass_time(ct)},{ass_time(end)},{style},,0,0,0,,{pop}{c}")
                ct += cd
    lines.append(f"Dialogue: 2,{ass_time(total - 1.6)},{ass_time(total)},Cta,,0,0,0,,{{\\fad(150,0)}}{cta}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def lift(img, out_png, target=0.30):
    """Brighten very dark images (dark frames get scrolled past)."""
    from PIL import Image
    im = Image.open(img).convert("RGB")
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = float((a @ np.array([0.299, 0.587, 0.114])).mean())
    if lum >= target:
        return img
    g = min(max(np.log(target) / np.log(max(lum, 1e-3)), 0.55), 1.0)
    Image.fromarray((np.clip(a ** g, 0, 1) * 255).astype(np.uint8)).save(out_png)
    return out_png


def scene_clip(img, dur, idx, out):
    img = lift(img, out + ".png")
    frames = max(int(round(dur * FPS)), 1)
    zin = idx % 2 == 0
    z = f"1+0.12*on/{frames}" if zin else f"1.12-0.12*on/{frames}"
    vf = (f"scale={int(W*1.5)}:{int(H*1.5)}:force_original_aspect_ratio=increase,crop={int(W*1.5)}:{int(H*1.5)},"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}"
          + ("" if idx == 0 else ",fade=t=in:st=0:d=0.25"))
    run(["ffmpeg", "-y", "-loop", "1", "-i", img, "-vf", vf, "-frames:v", str(frames),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])


BEAT = 1.5          # seconds per opening beat
BEATS_UNTIL = 5.2   # quick cuts only in the opening seconds
# framings: (zoom start, zoom end, x centre 0..1, y centre 0..1)
FRAMINGS = [(1.00, 1.10, 0.50, 0.50), (1.45, 1.55, 0.50, 0.40), (1.28, 1.36, 0.42, 0.48), (1.15, 1.05, 0.55, 0.45)]


def opening_beats(dur):
    """Cut times (relative to clip start) for the opening scene."""
    t, cuts = BEAT, []
    while t < min(dur - 0.8, BEATS_UNTIL):
        cuts.append(t); t += BEAT
    return cuts


def beat_clip(img, dur, out, work):
    """Scene 1 as quick punch-in cuts with a white flash at each cut, then a slow push for the rest."""
    img = lift(img, out + ".png")
    cuts = opening_beats(dur)
    bounds = [0.0] + cuts + [dur]
    parts = []
    for k in range(len(bounds) - 1):
        d = bounds[k + 1] - bounds[k]
        frames = max(int(round(d * FPS)), 1)
        z0, z1, cx, cy = FRAMINGS[k % len(FRAMINGS)] if k < len(bounds) - 2 or k == 0 else FRAMINGS[3]
        if k == len(bounds) - 2 and k > 0:  # the long tail after the beats: gentle push
            z0, z1, cx, cy = 1.10, 1.20, 0.50, 0.46
        z = f"{z0}+({z1 - z0})*on/{frames}"
        xs = f"max(0,min(iw-iw/zoom,iw*{cx}-iw/zoom/2))"
        ys = f"max(0,min(ih-ih/zoom,ih*{cy}-ih/zoom/2))"
        vf = (f"scale={int(W*1.5)}:{int(H*1.5)}:force_original_aspect_ratio=increase,crop={int(W*1.5)}:{int(H*1.5)},"
              f"zoompan=z='{z}':x='{xs}':y='{ys}':d={frames}:s={W}x{H}:fps={FPS}"
              + ("" if k == 0 else ",fade=t=in:st=0:d=0.12:color=white"))
        c = os.path.join(work, f"b{k}.mp4")
        run(["ffmpeg", "-y", "-loop", "1", "-i", img, "-vf", vf, "-frames:v", str(frames),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", c])
        parts.append(c)
    lst = os.path.join(work, "beats.txt")
    open(lst, "w").write("".join(f"file '{c}'\n" for c in parts))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])
    return cuts


def main():
    series_dir, part, lang, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    data = json.load(open(os.path.join(series_dir, "episodes.json"), encoding="utf-8"))
    ep = next(p for p in data["parts"] if p["part"] == part)
    scenes = ep["scenes"]
    work = tempfile.mkdtemp(prefix="hs_")
    try:
        import audio_fx
        voice_name, speed, code = VOICE[lang]
        voice_name = os.environ.get("HS_VOICE") or data.get("voice") or voice_name
        if ep.get("recording") and lang == "hi" and not os.environ.get("HS_NO_RECORDING"):
            k = None
        elif voice_name.startswith("indic"):
            k = audio_fx.IndicTTS(os.path.join(HERE, "models/indic_hi"))
        else:
            from kokoro_onnx import Kokoro
            k = Kokoro(os.path.join(HERE, "models/kokoro-v1.0.onnx"), os.path.join(HERE, "models/voices-v1.0.bin"))
        speed = float(os.environ.get("HS_SPEED") or data.get("speed") or speed)
        lead = 0.1  # voice starts almost at once
        rc = ep.get("recording") if lang == "hi" and not os.environ.get("HS_NO_RECORDING") else None
        rec = os.path.join(series_dir, rc["file"]) if rc else os.environ.get("HS_VOICE_FILE")
        if rec:
            rc = rc or {}
            field = rc.get("text_field", lang)
            audio, durs, timings, total = audio_fx.from_recording(
                rec, [s.get(field, s[lang]) for s in scenes], lead=lead, tempo=float(rc.get("tempo", 1.0)), work=work,
                speech_span=rc.get("speech_span"), scene_breaks=rc.get("scene_breaks"))
        else:
          audio, durs, timings, total = audio_fx.speak(k, [s[lang] for s in scenes], voice_name, speed, code,
                                                     ghost_voice=data.get("ghost_voice", "indic_female" if voice_name.startswith("indic") else "hf_beta"), lead=lead)
        raw = os.path.join(work, "voice_raw.wav"); sf.write(raw, audio, SR)
        voice = os.path.join(work, "voice.wav")
        if rec:
            run(["ffmpeg", "-y", "-i", raw, "-af", "acompressor=threshold=-22dB:ratio=2.5:attack=5:release=120,"
                 "loudnorm=I=-13:TP=-1.2:LRA=6", voice])
        else:
            audio_fx.polish_voice(raw, voice)
        starts = list(np.cumsum([lead] + durs)[:-1])
        cliff_t = starts[-1] if (scenes[-1].get("cliff") or part < data["total_parts"]) else None
        music = os.path.join(work, "music.wav")
        beat_times = [] if os.environ.get("HS_NO_BEATS") else opening_beats(durs[0] + lead)
        sf.write(music, audio_fx.score(total, sorted(starts + beat_times), cliff_t, seed=part), SR)
        mix = os.path.join(work, "mix.m4a")
        run(["ffmpeg", "-y", "-i", voice, "-i", music, "-filter_complex",
             "[0:a]aformat=channel_layouts=stereo,asplit=2[v][key];"
             f"[1:a]volume={0.38 if rec else 0.5}[m];[m][key]sidechaincompress=threshold=0.04:ratio=4:attack=30:release=450[md];"
             "[v][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.95[a]",
             "-map", "[a]", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", mix])
        # visuals
        clips = []
        for i, (sc, d) in enumerate(zip(scenes, durs)):
            dd = d + (lead if i == 0 else 0) + (1.4 if i == len(scenes) - 1 else 0)
            c = os.path.join(work, f"c{i}.mp4")
            if i == 0 and not os.environ.get("HS_NO_BEATS"):
                beat_clip(os.path.join(series_dir, "img", sc["img"]), dd, c, work)
            else:
                scene_clip(os.path.join(series_dir, "img", sc["img"]), dd, i, c)
            clips.append(c)
        lst = os.path.join(work, "list.txt")
        open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
        base = os.path.join(work, "base.mp4")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])
        # captions
        title = data["series_title_" + lang]
        header = f"ANDHERA FILES  •  {title}"  # no "PART x/y": strangers should not feel they missed the start
        if part < data["total_parts"]:
            cta = ("पार्ट " + str(part + 1) + " ➜ फ़ॉलो करो") if lang == "hi" else f"PART {part+1} ➜ FOLLOW"
        else:
            cta = "अगली कहानी ➜ फ़ॉलो करो" if lang == "hi" else "NEXT STORY ➜ FOLLOW"
        ass = os.path.join(work, "subs.ass")
        hook = ep.get("hook_" + lang)
        hook_end = min(3.2, starts[1] if len(starts) > 1 else 3.2)
        build_ass(scenes, lang, timings, total, header, cta, ass, hook, hook_end, ep.get("hook2_" + lang))
        fontsdir = os.path.join(work, "fonts"); os.makedirs(fontsdir)
        for f in (["HindDeva-Bold.ttf", "HindLatin-Bold.ttf"] if lang == "hi" else ["Anton.ttf"]):
            shutil.copy(os.path.join(HERE, "fonts", f), fontsdir)
        grade = ("eq=contrast=1.10:brightness=0.0:saturation=0.95,"
                 "colorbalance=bs=0.08:bm=0.04:rs=-0.03,"
                 "eq=brightness='0.025*sin(t*23)*sin(t*7)':eval=frame,"
                 "vignette=PI/5,noise=alls=6:allf=t,"
                 f"ass={ass}:fontsdir={fontsdir}")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        run(["ffmpeg", "-y", "-i", base, "-i", mix, "-vf", grade, "-map", "0:v", "-map", "1:a",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "7M", "-bufsize", "14M", "-pix_fmt", "yuv420p",
             "-r", str(FPS), "-c:a", "copy", "-shortest", "-movflags", "+faststart", out])
        print(f"OK {out} {total:.1f}s")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
