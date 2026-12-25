"""Voice track from one ElevenLabs take per line, several characters. episodes.json scenes carry who / hi / clip / tempo / after (pause in s).
usage: python3 tools/cast_sync.py <series_id>  -> series/<id>/voice/{raw,voice}.wav + timing.json (one cue per line)"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); import audio_fx
SR, sid = 24000, sys.argv[1]; D = json.load(open(f"{HERE}/series/{sid}/episodes.json", encoding="utf-8")); v = f"{HERE}/series/{sid}/voice"; MAXG = D.get("max_pause", .32); CARD = D.get("card", 3.)
def load(p, tempo):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-af", f"atempo={tempo}", "-ac", "1", "-ar", str(SR), "/tmp/_c.wav"], check=True); x = sf.read("/tmp/_c.wav", dtype="float32")[0]
    e = np.convolve(np.abs(x), np.ones(240) / 240, "same"); on = np.where(e > 10 ** (-42 / 20))[0]; x = x[max(0, on[0] - int(.03 * SR)):on[-1] + int(.08 * SR)]; e = np.convolve(np.abs(x), np.ones(480) / 480, "same") > 10 ** (-40 / 20); keep, i, G = [], 0, int(MAXG * SR)
    while i < len(x):
        j = i + int(np.argmax(e[i:] != e[i])) if (e[i:] != e[i]).any() else len(x); keep.append(x[i:j] if e[i] or j - i <= G else np.concatenate([x[i:i + G // 2], x[j - G // 2:j]])); i = j
    x = np.concatenate(keep); return x * (.08 / np.sqrt(np.mean(x[np.abs(x) > 1e-3] ** 2)))
out, t, start, cue = [np.zeros(int(.1 * SR), np.float32)], .1, {}, {}; SC = D["parts"][0]["scenes"]
for s in SC: x = load(f"{v}/clips/{s['clip']}", s.get("tempo", 1.)); start[s["id"]] = t; cue[s["id"]] = [[s["hi"], t, t + len(x) / SR, s["who"] if s["who"] in D.get("ghosts", []) else False]]; g = s.get("after", .22); out += [x, np.zeros(int(g * SR), np.float32)]; t += len(x) / SR + g
y = np.concatenate(out + [np.zeros(int((CARD + .1) * SR), np.float32)]); y = y / np.abs(y).max() * .9; sf.write(f"{v}/raw.wav", y, SR); audio_fx.polish_voice(f"{v}/raw.wav", f"{v}/voice.wav")
json.dump({"ids": [s["id"] for s in SC], "start": start, "cue": cue, "end": t, "total": t + CARD}, open(f"{v}/timing.json", "w"), ensure_ascii=False, indent=1)
for s in SC: c = cue[s["id"]][0]; print(s["id"], s["who"], round(c[1], 2), round(c[2], 2))
print("end", round(t, 2), "total", round(t + CARD, 2))
