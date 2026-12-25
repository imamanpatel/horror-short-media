"""Build series/<id>/voice/{raw,voice}.wav + timing.json from per-phrase ElevenLabs clips (in phrase order).
usage: python3 tools/el_sync.py <series_id> clip1.mp3 ... clipN.mp3
a clip can carry its own tempo and longest pause: clip.wav@1.0,.5"""
import sys, os, json, pickle, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import audio_fx
SR, CARD = 24000, 3.0
PAUSE = {"।": .28, ".": .28, "?": .34, "!": .32, "…": .28}
sid, clips = sys.argv[1], sys.argv[2:]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(f"{HERE}/series/{sid}/episodes.json", encoding="utf-8"))
SC = D["parts"][0]["scenes"]; ids = [s["id"] for s in SC]; hold = D["hold"]
phr = [(s["id"], p, g) for s in SC for p, g, _ in audio_fx.split_phrases(s["hi"])]
assert len(phr) == len(clips), (len(phr), len(clips))
def load(p):
    if p.startswith("fake:"):  # placeholder: silence-free tone of an estimated length, for layout tests
        n = int(float(p[5:]) * SR); return (np.sin(np.arange(n) / SR * 2 * np.pi * 180) * .1).astype(np.float32)
    p, _, o = p.partition("@"); o = [float(q) for q in o.split(",")] if o else [os.environ.get("EL_TEMPO", "1"), float(os.environ.get("EL_MAXG", ".42"))]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-af", f"atempo={o[0]}", "-ac", "1", "-ar", str(SR), "/tmp/_el.wav"], check=True)
    x = sf.read("/tmp/_el.wav", dtype="float32")[0]
    e = np.convolve(np.abs(x), np.ones(240) / 240, "same"); on = np.where(e > 10 ** (-42 / 20))[0]
    x = x[max(0, on[0] - int(.04 * SR)):on[-1] + int(.08 * SR)]
    e = np.convolve(np.abs(x), np.ones(480) / 480, "same") > 10 ** (-40 / 20); keep, i, MAXG = [], 0, int(o[1] * SR)
    while i < len(x):  # shorten long silences inside a take to MAXG
        j = i
        while j < len(x) and e[j] == e[i]: j += 1
        keep.append(x[i:j] if e[i] or j - i <= MAXG else np.concatenate([x[i:i + MAXG // 2], x[j - MAXG // 2:j]])); i = j
    x = np.concatenate(keep)
    rms = np.sqrt(np.mean(x[np.abs(x) > 1e-3] ** 2)); return x * (.08 / rms)
out, t, start, cue = [np.zeros(int(.1 * SR), np.float32)], .1, {}, {s: [] for s in ids}
for k, ((s, text, gh), p) in enumerate(zip(phr, clips)):
    first = not cue[s]
    g0 = .2 * float(os.environ.get("EL_GAP", "1"))
    if gh: out.append(np.zeros(int(g0 * SR), np.float32)); t += g0
    if first: start[s] = t
    x = load(p); cue[s].append([text, t, t + len(x) / SR, gh]); out.append(x); t += len(x) / SR
    gap = PAUSE.get(text.strip()[-1], .28) * float(os.environ.get("EL_GAP", "1"))
    last = k + 1 == len(phr) or phr[k + 1][0] != s
    if last: gap += .25 * float(os.environ.get("EL_GAP", "1")) + hold.get(s, 0)
    out.append(np.zeros(int(gap * SR), np.float32)); t += gap
end = t; total = end + CARD
out.append(np.zeros(int((CARD + .1) * SR), np.float32))
y = np.concatenate(out); y = y / np.abs(y).max() * .9
v = f"{HERE}/series/{sid}/voice"; os.makedirs(v, exist_ok=True)
sf.write(f"{v}/raw.wav", y, SR); audio_fx.polish_voice(f"{v}/raw.wav", f"{v}/voice.wav")
json.dump({"ids": ids, "start": start, "cue": cue, "end": end, "total": total}, open(f"{v}/timing.json", "w"), ensure_ascii=False, indent=1)
for s in ids:
    for x in cue[s]: print(s, round(x[1], 2), round(x[2], 2), x[3], x[0][:30])
print("end", round(end, 2), "total", round(total, 2))
