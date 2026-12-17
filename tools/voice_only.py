#!/usr/bin/env python3
"""Voice one drawn/3D story with Manan and save it in series/<id>/voice/ so it can be rendered where Sarvam is not reachable.
usage: HS_VOICE=manan python3 tools/voice_only.py <series id>"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flat_kit as kit
sid = sys.argv[1]; d = os.path.join(kit.HERE, "series", sid)
hold = json.load(open(d + "/episodes.json", encoding="utf-8"))["hold"]
ids, start, cue, end, total = kit.setup(sid, hold)
os.makedirs(d + "/voice", exist_ok=True)
for f in ("raw.wav", "voice.wav"): shutil.copy(f"{kit.CACHE}/{f}", f"{d}/voice/{f}")
json.dump({"ids": ids, "start": start, "cue": cue, "end": end, "total": total}, open(d + "/voice/timing.json", "w"), ensure_ascii=False, indent=1)
print("saved", round(total, 1), "s")
