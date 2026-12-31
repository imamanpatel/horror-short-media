"""Covers for the still-image reels: a zoomed, graded still with a big Devanagari title (libass, Hind) inside the
Instagram grid-safe middle. python3 tools/still_cover.py r1 out.jpg"""
import sys, os, subprocess, tempfile, cv2, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1080, 1920
C = {  # image, zoom, centre (0..1 of the image), title lines, small line
 "r1": ("r1_08", 2.3, (.63, .42), ["माँ के पैर", "उल्टे क्यों थे?"], "रसोई में कौन था…"),
 "r2": ("r2_05", 1.25, (.45, .45), ["तीसरी थाली", "किसके लिए?"], "हम तो दो ही थे…"),
 "r3": ("r3_07", 1.1, (.5, .42), ["बेटा हॉस्टल में था…", "तो घर में कौन?"], "उसकी पलकें नहीं झपकीं"),
 "r4": ("r4_01", 1.05, (.5, .38), ["असली माँ", "कौन है?"], "लाल या नीली?"),
 "r1b": ("r1b_c", 1.0, (.5, .5), ["माँ के पैर", "उल्टे क्यों थे?"], "रसोई में कौन था…"),
 "r3b": ("r3b_c", 1.0, (.5, .5), ["बेटा हॉस्टल में था…", "तो घर में कौन?"], "उसकी पलकें नहीं झपकीं"),
 "r4b": ("r4b_c", 1.0, (.5, .45), ["असली माँ", "कौन है?"], "लाल या नीली?"),
 "ny": ("ny_c", 1.0, (.5, .5), ["माँ ने 4 थालियाँ", "क्यों लगाईं?"], "घर में तो अब 3 ही लोग थे…"),
 "ny2": ("ny2_c", 1.0, (.5, .5), ["12 बजे दरवाज़ा", "मत खोलना"], "बाहर से मेरी ही आवाज़ आई…"),
 "r5": ("r5_00", 1.15, (.5, .5), ["तेरह दिन बाद", "कुर्सी पर कौन?"], "वो दादाजी नहीं थे…"),
 "r6": ("r6_05", 1.2, (.5, .45), ["रात में नाम लेकर", "बुलाए तो…"], "जवाब मत देना"),
}
R, OUT = sys.argv[1], sys.argv[2]; k, z, (cx, cy), title, sub = C[R]
TY = {"r4": 1350, "r4b": 1350}.get(R, 1255)  # first title line; keep it inside the grid-safe 285-1635 band
im = cv2.imread(f"/home/claude/w6/img/{k}.png"); h, w = im.shape[:2]
s = max(W / w, H / h) * z; im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC)
x0 = int(np.clip(cx * im.shape[1] - W / 2, 0, im.shape[1] - W)); y0 = int(np.clip(cy * im.shape[0] - H / 2, 0, im.shape[0] - H)); im = im[y0:y0 + H, x0:x0 + W]
im = cv2.convertScaleAbs(im, alpha=1.12, beta=-8)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
v = np.clip(1.08 - .7 * (((xx / W - .5) * 1.1) ** 2 + ((yy / H - .45) * .9) ** 2) ** .9 * 1.9, .25, 1)
band = 1 - .62 * np.exp(-((yy / H - (TY + 150) / H) / .13) ** 2)  # darker band behind the title
im = (im * (v * band)[..., None]).clip(0, 255).astype(np.uint8)
tmp = tempfile.mkdtemp(); cv2.imwrite(f"{tmp}/b.png", im)
t1, t2 = title
ass = f"""[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: T,Hind,150,&H0000E6FF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,1,12,8,5,40,40,0,1
Style: S,Hind,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,1,8,5,5,40,40,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:01.00,T,,0,0,0,,{{\\pos(540,{TY})\\c&H00FFFFFF&\\fs{150 if len(t1) < 14 else 112}}}{t1}
Dialogue: 0,0:00:00.00,0:00:01.00,T,,0,0,0,,{{\\pos(540,{TY + 165})\\fs{150 if len(t2) < 14 else 118}}}{t2}
Dialogue: 0,0:00:00.00,0:00:01.00,S,,0,0,0,,{{\\pos(540,{TY + 300})\\c&H002828E6&}}{sub}
"""
open(f"{tmp}/c.ass", "w", encoding="utf-8").write(ass)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/b.png", "-vf", f"ass={tmp}/c.ass:fontsdir={HERE}/fonts", "-frames:v", "1", "-q:v", "2", OUT], check=True)
print("cover", OUT)
