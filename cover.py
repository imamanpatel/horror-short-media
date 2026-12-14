#!/usr/bin/env python3
"""Make a 1080x1920 JPG cover (thumbnail) for one part of a series.

usage: python3 cover.py <series_dir> <part> <hi|en> <out.jpg>

Uses, from episodes.json for that part:
  cover_img  (optional) scene image file name in <series_dir>/img; default = first scene's img
  cover_<lang> (optional) 2-3 short lines separated by "\\n"; default = title before "|"
Needs ffmpeg with libass and the fonts/ folder next to this script.
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920


def esc(t):
    return t.replace("\\", "\\\\").replace("{", "(").replace("}", ")")


def main():
    series_dir, part, lang, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    data = json.load(open(os.path.join(series_dir, "episodes.json"), encoding="utf-8"))
    ep = next(p for p in data["parts"] if p["part"] == part)
    img = os.path.join(series_dir, "img", ep.get("cover_img") or ep["scenes"][0]["img"])
    text = ep.get("cover_" + lang) or ep["title_" + lang].split("|")[0].strip()
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    series = data["series_title_" + lang]
    total = data["total_parts"]
    font = "Hind" if lang == "hi" else "Anton"
    badge = (f"भाग {part}/{total}" if lang == "hi" else f"PART {part}/{total}")
    work = tempfile.mkdtemp(prefix="cov_")
    try:
        fontsdir = os.path.join(work, "fonts"); os.makedirs(fontsdir)
        for f in ["HindDeva-Bold.ttf", "HindLatin-Bold.ttf", "Anton.ttf", "Creepster.ttf"]:
            if os.path.exists(os.path.join(HERE, "fonts", f)):
                shutil.copy(os.path.join(HERE, "fonts", f), fontsdir)
        size = 140 if max(len(l) for l in lines) <= 14 else 118
        ev = []
        y = 1130
        for i, l in enumerate(lines):
            col = "&H002828E6" if i == len(lines) - 1 else "&H00FFFFFF"
            ev.append(f"Dialogue: 1,0:00:00.00,0:00:05.00,Big,,0,0,0,,{{\\pos(540,{y})\\c{col}}}{esc(l)}")
            y += int(size * 1.18)
        ass = "\n".join([
            "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            f"Style: Big,{font},{size},&H00FFFFFF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,9,4,8,50,50,0,1",
            "Style: Brand,Creepster,86,&H00E8E8E8,&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,5,0,8,40,40,120,1",
            f"Style: Series,{font},58,&H00DDDDDD,&H000000FF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,4,0,8,40,40,235,1",
            f"Style: Badge,{font},70,&H00FFFFFF,&H000000FF,&H000000B4,&H000000B4,1,0,0,0,100,100,0,0,3,22,0,2,40,40,170,1",
            "", "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
            "Dialogue: 1,0:00:00.00,0:00:05.00,Brand,,0,0,0,,ANDHERA FILES",
            f"Dialogue: 1,0:00:00.00,0:00:05.00,Series,,0,0,0,,{esc(series)}",
        ] + ([f"Dialogue: 1,0:00:00.00,0:00:05.00,Badge,,0,0,0,,{badge}"] if total > 1 else []) + ev) + "\n"
        assp = os.path.join(work, "c.ass")
        open(assp, "w", encoding="utf-8").write(ass)
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
              "eq=contrast=1.15:brightness=-0.05:saturation=0.85,colorbalance=bs=0.06,"
              "vignette=PI/3.2,"
              "drawbox=x=0:y=0:w=iw:h=420:color=black@0.35:t=fill,"
              "drawbox=x=0:y=1000:w=iw:h=920:color=black@0.40:t=fill,"
              f"ass={assp}:fontsdir={fontsdir}")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", img, "-vf", vf,
                            "-frames:v", "1", "-q:v", "3", out], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr[-2000:])
        print("OK", out)
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
