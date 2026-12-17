# Voice job (17 Dec 2026)
Record narration with the Sarvam voice Manan for three stories and save only the audio in this repo. Nothing gets posted or scheduled.
1. `pip install --break-system-packages cairocffi soundfile opencv-python-headless scipy`
2. The key for api.sarvam.ai is a network secret of this environment; the proxy adds it. Never look for it, print it or ask for it.
3. For each of `farsh`, `teesrighanti`, `khaalijhoola`: `HS_VOICE=manan python3 tools/voice_only.py <id>` -> series/<id>/voice/{raw.wav,voice.wav,timing.json}.
   HTTP 400: read the error and fix only the request in audio_fx.SarvamTTS (docs: https://docs.sarvam.ai/api-reference-docs/text-to-speech/convert).
   Blocked host, 401 or 403: write the exact error to series/farsh/voice/ERROR.txt, commit, push, stop.
4. Alternatives for comparison: the first two scenes of `farsh` as mp3 in series/farsh/voice/alt/ with speakers mukul_hi_suspense, shubh_hi_stories_dramatic
   and manan_hi_conversational (pace 0.85, temperature 0.9).
5. If simple, transcribe each voice.wav with Sarvam speech-to-text and note wrong or missing words in series/<id>/voice/check.txt.
6. Commit only series/*/voice (and audio_fx.py if you had to fix the request), rebase on origin/main, and push to the main branch.
