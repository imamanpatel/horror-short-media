# Horror Shorts pipeline

Daily true-horror Shorts/Reels, Hindi + English, as 3-part series.

## Folder layout
- `render.py` – builds one 1080x1920 MP4 (voice, captions, music bed, visuals) from a series' `episodes.json`
- `story_bank.json` – queue of upcoming stories and content rules
- `state.json` – which series/part posts next, channel and posting settings, run log
- `series/<id>/episodes.json` – scripts (Hindi + English) for every part, plus image per scene
- `series/<id>/img/` – scene art (generated in Figma file "Horror Shorts - Scene Art")
- `renders/` – finished videos, `<series>_p<part>_<hi|en>.mp4`

## Rendering by hand
```
pip install kokoro-onnx soundfile numpy pillow
# models/ needs kokoro-v1.0.onnx and voices-v1.0.bin from
# https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
python3 render.py series/bhangarh 1 hi renders/bhangarh_p1_hi.mp4
```
Voices: Hindi `hm_omega`, English `am_onyx` (Kokoro, offline, Apache-2.0).
Fonts: Hind, Anton (SIL Open Font License).

## Daily automation
A scheduled task runs in the cloud every day at 1:17 PM IST (your Mac does not need to be on).
It works from the GitHub repo imamanpatel/horror-short-media: writes and renders the next part in both
languages, pushes the videos there and queues them in Buffer (Hindi 7:30 PM, English 9:30 PM IST).
Rules for scripts, images and posting are in PLAYBOOK.md. This Movies/HorrorShorts folder is a local copy.

## To switch to your own voice later
Record each scene as `series/<id>/voice/p<part>_<lang>_<scene>.wav` and ask Claude to
update `render.py` to use recordings when they exist.
