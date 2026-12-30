#!/usr/bin/env python3
"""Re-cut a finished reel so no frame holds longer than ~2 s: split into equal beats (<=2 s each),
alternate full frame and a 1.12x punch-in, hard cut between them. Audio untouched.
usage: python3 tools/recut_punch.py in.mp4 out.mp4 [max_beat=1.9]"""
import sys, subprocess, json, math
src, dst = sys.argv[1], sys.argv[2]; maxb = float(sys.argv[3]) if len(sys.argv) > 3 else 1.9
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]).decode().strip())
W, H = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", src]).decode().strip().split("x"))
n = math.ceil(dur / maxb); b = dur / n
parts, cat = [], []
for k in range(n):
    t0, t1 = k * b, min(dur, (k + 1) * b)
    crop = f"crop=iw/1.12:ih/1.12,scale={W}:{H}" if k % 2 else "null"   # punch-in on odd beats
    parts.append(f"[0:v]trim={t0:.3f}:{t1:.3f},setpts=PTS-STARTPTS,{crop}[v{k}];")
    parts.append(f"[0:a]atrim={t0:.3f}:{t1:.3f},asetpts=PTS-STARTPTS[a{k}];")
    cat.append(f"[v{k}][a{k}]")
fc = "".join(parts) + "".join(cat) + f"concat=n={n}:v=1:a=1[v][a]"
subprocess.check_call(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                       "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", dst])
print(f"beats={n} beat={b:.3f}s dur={dur:.2f}")
