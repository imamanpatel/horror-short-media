"""Assemble 'ओ आरव' (silent cut): shots in order, the hook danced again as a re-cut of the h shots, a big text hook
in the first seconds, an end card, and the like/share outro (every reel ends with it).
python3 tools/aarav_cut.py <framesdir> <out.mp4>"""
import sys, os, subprocess, tempfile
FR, OUT = sys.argv[1], sys.argv[2]; FPS = 24; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools", "b3d"))
import re
src = open(os.path.join(HERE, "tools", "b3d", "shots_ar.py"), encoding="utf-8").read().split("SHOTS_AR = [")[1].split("\n]")[0]
SH = {n: (float(a), float(b)) for n, a, b in re.findall(r'\("([a-z0-9]+)", ([0-9.]+), ([0-9.]+),', src)}
main = [n for n in SH if n[0] in "ibr"]; hook = [n for n in SH if n[0] == "h"]; out_ = [n for n in SH if n[0] == "o"]
hook2 = ["h7", "h2", "h3", "h1", "h4", "h6", "h5", "h10", "h8", "h9", "h11", "h12"]
seq = [(n, 0.) for n in main[:12]] + [(n, 0.) for n in hook] + [(n, 0.) for n in main[12:]] + [(n, 0.) for n in hook2] + [(n, 0.) for n in out_] + [("h5", 0.), ("b6", 0.)]
tmp = tempfile.mkdtemp(); parts = []
for k, (n, off) in enumerate(seq):
    a, b = SH[n]; d = f"{FR}/{n}"; cnt = len([f for f in os.listdir(d) if f.endswith(".png") and not f.startswith("m")]); dur = b - a
    if k >= len(seq) - 2: dur = 2.1          # end card plates
    p = f"{tmp}/{k:03d}.mp4"; vf = "format=yuv420p,eq=saturation=1.25:contrast=1.06,vignette=PI/5"
    if k >= len(seq) - 2: vf += ",eq=brightness=-0.16,gblur=sigma=2"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{d}/%04d.png", "-vf", f"scale=1080:1920:flags=lanczos,{vf},tpad=stop_mode=clone:stop_duration=1", "-t", f"{dur:.3f}",
                    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-r", str(FPS), p], check=True); parts.append(p)
open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", f"{tmp}/v.mp4"], check=True)
T = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{tmp}/v.mp4"]).decode()); E = T - 4.2
ts = lambda x: f"0:{int(x // 60):02d}:{x % 60:05.2f}"
# ---- kinetic lyrics: each word pops in on the beat (scale 40 -> 135 -> 100), lines sway, neon colours chosen against the shot
BEAT = .6
LY = [(0., 1.8, "यहाँ आखिर कौन सा सीन है?!"), (1.8, 3.6, "भूत है..."), (3.6, 5.4, "प्रेत है..."), (5.4, 7.2, "पिशाच है..."), (7.2, 8.4, "जिन्न है..."), (8.4, 9.6, "अरे कोई तो बताओ..."),
      (9.6, 12.0, "बूऽऽत! प्रेत! पिशाच! जिन्न!"), (12.0, 14.4, "सबकी अलग-अलग है स्किन!"), (14.4, 16.8, "कोई लटकता, कोई भटकता,"), (16.8, 19.2, "कोई रात में करता डिन-डिन!")]
HOOK = ["अरे नाच रे पिशाच, लगा के ठुमका!", "जिन्न भी आया पहन के झुमका!", "भूत ने मारी ऐसी कमर,", "कब्रिस्तान में मच गया गदर!", "ओ आरव... ओ आरव...", "तेरे पीछे पड़ा है सारा गाँव!", "ओ आरव... ओ आरव...", "तू ही इंसान, बाकी सब भूत-प्रेत जनाब!"]
RAP = ["एक रील में भूत ने पकड़ा,", "दूजी में प्रेत ने जकड़ा!", "तीजी में जिन्न ने घेरा,", "आरव का ही क्यों है डेरा?", "कभी हवेली, कभी श्मशान,", "हर कहानी में वही जवान!", "डायरेक्टर से पूछो यार,", "बाकी लोगों का क्या हुआ रोजगार?"]
HOOK2 = ["ओ आरव... ओ आरव...", "किस्मत तेरी बड़ी खराब!", "भूत भी तुझसे, प्रेत भी तुझसे,", "पिशाच भी माँगे तेरा हिसाब!", "नाच रे पिशाच, लगा के ठुमका!", "जिन्न भी आया पहन के झुमका!", "भूत ने मारी ऐसी कमर,", "कब्रिस्तान में मच गया गदर!"]
for base, L in ((19.2, HOOK), (38.4, RAP), (57.6, HOOK2)): LY += [(base + 2.4 * i, base + 2.4 * (i + 1), x) for i, x in enumerate(L)]
LY += [(76.8, 79.2, "एक बात बता आरव..."), (79.2, 81.6, "तू हर कहानी में बच कैसे जाता है?"), (81.6, 83.2, "क्योंकि..."), (83.2, 86.4, "अगली रील में फिर उसी को मरवाना है!")]
# fill / outline-glow pairs (ASS is BBGGRR): yellow, hot pink, cyan, lime, white-on-violet
PAL = [("&H0012D6FF&", "&H009010A0&"), ("&H00B43CFF&", "&H00301060&"), ("&H00FFF02A&", "&H00804010&"), ("&H0040FF8A&", "&H00105020&"), ("&H00FFFFFF&", "&H00D02AA0&")]
WHO = {"भूत": 2, "प्रेत": 3, "पिशाच": 0, "जिन्न": 1, "आरव": 2, "इंसान": 0, "ठुमका": 1, "झुमका": 0, "गदर": 3, "कमर": 2}
def kin(t0, t1, text, k):
    words = text.split(); n = len(words); dur = (t1 - t0) * 1000; step = min(BEAT * 1000 / 2, (dur * .55) / max(n, 1)); f0, g0 = PAL[k % len(PAL)]; f1, g1 = PAL[(k + 2) % len(PAL)]
    y = 1500 if k % 2 == 0 else 1440; parts = []
    for i, w in enumerate(words):
        d = int(i * step); f, g = (f0, g0) if i % 2 == 0 else (f1, g1)
        for key, c in WHO.items():
            if key in w: f, g = PAL[c]
        parts.append(f"{{\\alpha&HFF&\\fscx40\\fscy40\\1c{f}\\3c{g}\\4c{g}\\t({d},{d + 1},\\alpha&H00&)\\t({d},{d + 130},\\fscx135\\fscy135)\\t({d + 130},{d + 280},\\fscx100\\fscy100)}}{w}")
    sway = "".join(f"\\t({int(j * BEAT * 1000)},{int((j + 1) * BEAT * 1000)},\\frz{(-4 if j % 2 == 0 else 4)})" for j in range(int(dur / (BEAT * 1000)) + 1))
    big = 210 if n <= 3 else (160 if n <= 5 else 126)
    return f"Dialogue: 1,{ts(t0)},{ts(t1)},K,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{big}\\frz3{sway}}}" + " ".join(parts)
ass = f"""[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: K,Hind,120,&H00FFFFFF,&H00FFFFFF,&H00301040,&HA0000000,1,0,0,0,100,100,0,0,1,12,7,5,50,50,0,1
Style: C,Hind,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,6,3,5,40,40,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(kin(a_, b_, x, k) for k, (a_, b_, x) in enumerate(LY)) + f"""
Dialogue: 0,{ts(E)},{ts(T)},C,,0,0,0,,{{\\pos(540,700)\\fad(200,0)\\c&H0030C8FF&\\fs104}}ओ आरव… ओ आरव…
Dialogue: 0,{ts(E + .3)},{ts(T)},C,,0,0,0,,{{\\pos(540,860)\\fad(200,0)\\c&H002828E6&}}पसंद आया तो लाइक करें
Dialogue: 0,{ts(E + .6)},{ts(T)},C,,0,0,0,,{{\\pos(540,990)\\fad(200,0)}}और दोस्तों के साथ शेयर करें
"""
open(f"{tmp}/t.ass", "w", encoding="utf-8").write(ass)
outro = os.path.join(HERE, "assets", "outro", "like_share_niraj.mp3")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/v.mp4", "-f", "lavfi", "-t", f"{T:.3f}", "-i", "anullsrc=r=48000:cl=stereo", "-i", outro,
                "-filter_complex", f"[0:v]ass={tmp}/t.ass:fontsdir={HERE}/fonts[v];[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(E * 1000)}|{int(E * 1000)}[o];[1:a][o]amix=inputs=2:duration=first:normalize=0[a]",
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT], check=True)
print("done", round(T, 2), "s; outro at", round(E, 2))
