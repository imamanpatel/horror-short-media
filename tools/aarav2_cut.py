"""Assemble 'ए आरव राजा – भूतन के गाँव में': the 67 one-bar shots in order over Aman's song (120 s), kinetic Bhojpuri lyrics
that pop on the beat, a big text hook in the first second, then an end card under the like/share outro (every reel ends with it).
python3 tools/aarav2_cut.py <framesdir> <song.wav> <out.mp4>"""
import sys, os, re, subprocess, tempfile
FR, SONG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; FPS = 24; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(HERE, "tools", "b3d", "shots_ar2.py"), encoding="utf-8").read()
B0, BAR = 11.84, 4 * 60 / 129.2
def bar(k): return round(B0 + BAR * k, 3)
SH = []
for n, a, b in re.findall(r'add\("([a-z0-9]+)", ([^,]+), ([^,]+), ', src): SH.append((n, eval(a), eval(b)))
tmp = tempfile.mkdtemp(); parts = []; SONGLEN = 120.0; END = [("f10", 2.1), ("v1", 2.1)]
seq = [(n, round(b * FPS) - round(a * FPS), False) for n, a, b in SH] + [(n, round(d * FPS), True) for n, d in END]   # whole frames, cumulative: no drift against the song
for k, (n, dur, endc) in enumerate(seq):
    d = f"{FR}/{n}"; p = f"{tmp}/{k:03d}.mp4"; vf = "format=yuv420p,eq=saturation=1.3:contrast=1.07,vignette=PI/5"
    if endc: vf += ",eq=brightness=-0.18,gblur=sigma=2.5"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{d}/%04d.png", "-vf", f"scale=1080:1920:flags=lanczos,{vf},tpad=stop_mode=clone:stop_duration=2", "-frames:v", str(dur),
                    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-r", str(FPS), p], check=True); parts.append(p)
open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", f"{tmp}/v.mp4"], check=True)
T = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{tmp}/v.mp4"]).decode()); E = SONGLEN
ts = lambda x: f"0:{int(x // 60):02d}:{x % 60:05.2f}"
BEAT = 60 / 129.2
def spread(t0, t1, lines): n = len(lines); w = (t1 - t0) / n; return [(t0 + i * w, t0 + (i + 1) * w, x) for i, x in enumerate(lines)]
# Line starts measured from the song itself (Whisper on 3 s windows every 0.75 s, 30 Dec); each line holds until the next one.
TL = [(8.9, "अरे सखिया… सुन ना…"), (10.9, "ई गाँव में कुछ गड़बड़ बा…"), (13.4, "कोई आदमी नाहीं दिखाता…"), (16.1, "सबके चेहरा अजब बा!"),
      (18.2, "भूतवा बा… प्रेतवा बा…"), (19.4, "पिशाचवा बा… जिन्नवा बा…"), (21.9, "ई गाँव हा कि भूतन के मेला बा?"),
      (25.5, "भूतवा! प्रेतवा! पिशाचवा! जिन्नवा!"), (27.9, "सबके अलग-अलग बा चिन्हवा!"), (30.2, "केहू लटकल, केहू भटकल,"), (31.9, "केहू रात भर करे तांडववा!"),
      (33.9, "ए आरव राजा… ए आरव राजा!"), (36.2, "तोहरे पीछे पड़ल बा सारा गाँव!"), (38.0, "ए आरव राजा… ए आरव राजा!"), (40.6, "तू ही इंसान, बाकी सब भूतन के नवाब!"),
      (42.8, "नाच रे पिशाचवा, कमरिया हिला के!"), (44.8, "जिन्नवा आइल बा झुमका लगा के!"), (47.3, "भूतवा मारे ठुमका कमाल,"), (49.3, "शमशान में मचल बा बवाल!"),
      (50.4, "पूरा गाँव पिशाच रहे,"), (51.9, "बस आरव इंसान रहे!"), (54.5, "मुखिया पिशाच, चौकीदार जिन्न,"), (56.1, "दूधवाला भूतन के किंग!"),
      (58.3, "दादी निकली चुड़ैल पुरानी,"), (60.1, "चाची के आत्मा खानदानी!"), (61.5, "आरव हाथ जोड़ के बोलल,"), (62.6, "“माई! ई गाँव में का सब पागल?”"),
      (66.8, "कबहुँ हवेली, कबहुँ मकान,"), (68.3, "हर कहानी में आरव जवान!"), (69.8, "कबहुँ भूतवा, कबहुँ प्रेतवा,"), (71.2, "आरव के पीछे पड़ल बा सबवा!"),
      (72.5, "ना मिले छुट्टी, ना मिले आराम,"), (75.1, "हर रील में आवे ओकर नाम!"), (76.5, "डायरेक्टर से पूछीं आज,"), (77.9, "आरव के छोड़ा, पकड़ा दूसरा के यार!"),
      (80.5, "एक बेर भूतवा पकड़लस,"), (82.2, "दूसर बेर जिन्नवा जकड़लस!"), (83.8, "तीसर बेर पिशाचवा आइल,"), (84.9, "आरव के फेर निशाना बनाइल!"),
      (86.6, "ए भइया! ई का कहानी बा?"), (88.5, "आरव के कौन परेशानी बा?"), (90.5, "गाँव में लाखों लोग रहेला,"), (92.4, "शिकार खाली आरवे बनेला!"),
      (94.3, "ए आरव राजा… ए आरव राजा!"), (96.4, "तोहरे पीछे पड़ल बा सारा गाँव!"), (98.3, "ए आरव राजा… ए आरव राजा!"), (100.2, "तू ही इंसान, बाकी सब भूतन के नवाब!"),
      (104.1, "नाच रे पिशाचवा, कमरिया हिला के!"), (106.5, "जिन्नवा आइल बा झुमका लगा के!"), (108.3, "चुड़ैलिया मारे जब पलटी,"), (109.6, "भूतन के निकल गइल सिट्टी-पिट्टी!"),
      (111.6, "ए आरव… एक बात बतावा…"), (113.9, "हर कहानी में तू ही काहे आवेला?"), (116.3, "काहे कि…"), (117.4, "बाकी सबके बजट खतम हो गइल बा!"), (119.2, "हा हा हा हा हा!")]
LY = [(t, min(TL[i + 1][0] if i + 1 < len(TL) else SONGLEN, t + 3.6), x) for i, (t, x) in enumerate(TL)]
PAL = [("&H0012D6FF&", "&H009010A0&"), ("&H00B43CFF&", "&H00301060&"), ("&H00FFF02A&", "&H00804010&"), ("&H0040FF8A&", "&H00105020&"), ("&H00FFFFFF&", "&H00D02AA0&")]
WHO = {"भूत": 2, "प्रेत": 3, "पिशाच": 0, "जिन्न": 1, "आरव": 2, "इंसान": 0, "ठुमका": 1, "झुमका": 0, "बवाल": 3, "कमरिया": 2, "चुड़ैल": 1, "मुखिया": 3, "राजा": 0, "बजट": 1}
def kin(t0, t1, text, k):
    words = text.split(); n = len(words); dur = (t1 - t0) * 1000; step = min(BEAT * 1000 / 2, (dur * .5) / max(n, 1)); f0, g0 = PAL[k % len(PAL)]; f1, g1 = PAL[(k + 2) % len(PAL)]
    y = 1500 if k % 2 == 0 else 1440; parts = []
    for i, w in enumerate(words):
        d = int(i * step); f, g = (f0, g0) if i % 2 == 0 else (f1, g1)
        for key, c in WHO.items():
            if key in w: f, g = PAL[c]
        parts.append(f"{{\\alpha&HFF&\\fscx40\\fscy40\\1c{f}\\3c{g}\\4c{g}\\t({d},{d + 1},\\alpha&H00&)\\t({d},{d + 130},\\fscx135\\fscy135)\\t({d + 130},{d + 280},\\fscx100\\fscy100)}}{w}")
    sway = "".join(f"\\t({int(j * BEAT * 1000)},{int((j + 1) * BEAT * 1000)},\\frz{(-4 if j % 2 == 0 else 4)})" for j in range(int(dur / (BEAT * 1000)) + 1))
    big = 200 if n <= 3 else (150 if n <= 5 else 118)
    return f"Dialogue: 1,{ts(t0)},{ts(t1)},K,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{big}\\frz3{sway}}}" + " ".join(parts)
ass = f"""[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: K,Hind,120,&H00FFFFFF,&H00FFFFFF,&H00301040,&HA0000000,1,0,0,0,100,100,0,0,1,12,7,5,50,50,0,1
Style: C,Hind,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,6,3,5,40,40,0,1
Style: Q,Hind,150,&H0012D6FF,&H00FFFFFF,&H00200830,&HA0000000,1,0,0,0,100,100,0,0,1,12,6,8,40,40,250,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 2,{ts(0)},{ts(1.9)},Q,,0,0,0,,{{\\fad(0,200)\\t(0,140,\\fscx118\\fscy118)\\t(140,300,\\fscx100\\fscy100)}}पूरे गाँव में\\N{{\\c&H00B43CFF&}}बस एक इंसान?!
""" + "\n".join(kin(a_, b_, x, k) for k, (a_, b_, x) in enumerate(LY)) + f"""
Dialogue: 0,{ts(E)},{ts(T)},C,,0,0,0,,{{\\pos(540,700)\\fad(200,0)\\c&H0030C8FF&\\fs104}}ए आरव राजा…
Dialogue: 0,{ts(E + .3)},{ts(T)},C,,0,0,0,,{{\\pos(540,860)\\fad(200,0)\\c&H002828E6&}}पसंद आया तो लाइक करें
Dialogue: 0,{ts(E + .6)},{ts(T)},C,,0,0,0,,{{\\pos(540,990)\\fad(200,0)}}और दोस्तों के साथ शेयर करें
"""
open(f"{tmp}/t.ass", "w", encoding="utf-8").write(ass)
outro = os.path.join(HERE, "assets", "outro", "like_share_niraj.mp3")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/v.mp4", "-i", SONG, "-i", outro,
                "-filter_complex", f"[0:v]ass={tmp}/t.ass:fontsdir={HERE}/fonts[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[s];[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(E * 1000)}|{int(E * 1000)}[o];[s][o]amix=inputs=2:duration=first:normalize=0,atrim=0:{T:.3f}[a]",
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print("done", round(T, 2), "s; outro at", E)
