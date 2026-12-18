#!/usr/bin/env python3
"""Voice one drawn/3D story with Manan and save it in series/<id>/voice/ so it can be rendered where Sarvam is not reachable.
usage: HS_VOICE=manan python3 tools/voice_only.py <series id>"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
sid = sys.argv[1]; d = os.path.join(kit.HERE, "series", sid)
hold = json.load(open(d + "/episodes.json", encoding="utf-8"))["hold"]
anim = os.path.join(kit.HERE, "tools", sid + "_anim.py")  # a reel may set its own voice effects (kit.VOICE_FX) before setup(): run that part first
if os.path.exists(anim) and "kit.VOICE_FX" in open(anim, encoding="utf-8").read():
    src = open(anim, encoding="utf-8").read(); src = src[:src.index("IDS, START, CUE, END, TOTAL = kit.setup(")]
    exec(compile(src, anim, "exec"), {"__file__": anim, "__name__": "voice_fx_only"}); print("voice effects from", os.path.basename(anim), kit.VOICE_TAG)
ids, start, cue, end, total = kit.setup(sid, hold)
os.makedirs(d + "/voice", exist_ok=True)
for f in ("raw.wav", "voice.wav"): shutil.copy(f"{kit.CACHE}/{f}", f"{d}/voice/{f}")
json.dump({"ids": ids, "start": start, "cue": cue, "end": end, "total": total}, open(d + "/voice/timing.json", "w"), ensure_ascii=False, indent=1)
print("saved", round(total, 1), "s")
