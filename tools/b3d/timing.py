"""Phrase times of a series: P[k], Q[k], and G[k] = the pauses inside phrase k (start, end)."""
import json, numpy as np, soundfile as sf, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def load(sid):
    x, sr = sf.read(f"{ROOT}/series/{sid}/voice/raw.wav"); T = json.load(open(f"{ROOT}/series/{sid}/voice/timing.json")); n = int(.02 * sr); e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same"))[::n] > .012; C = [c for s in T["ids"] for c in T["cue"][s]]; G = []
    for c in C:
        a, b = int(c[1] / .02), int(c[2] / .02); s = e[a:b]; g = []; i = 0
        while i < len(s):
            j = i
            while j < len(s) and s[j] == s[i]: j += 1
            if not s[i] and j - i > 6 and i > 5: g.append((c[1] + i * .02, c[1] + j * .02))
            i = j
        G.append(g)
    return [c[1] for c in C], [c[2] for c in C], G, T["end"]
