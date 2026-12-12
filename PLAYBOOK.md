# Horror Shorts playbook (source of truth for the daily run)

## Format
- True/famous horror stories told as series of 3 parts (2-4 allowed). One part per day.
- Every part exists in two versions: Hindi (`hi`) and English (`en`). Same images, same scene order.
- 6 scenes per part. Hindi part: 95-115 words (≈50-58 s). English part: 80-95 words (≈42-50 s).
- Scene 1 = hook in the first 2 seconds: a shocking fact or question, never a greeting or intro.
- Middle scenes: one clear beat each, short sentences, pauses written as "…".
- Last scene of parts 1..n-1: cliffhanger question + "पार्ट N+1, परसों रात दस बजे… फ़ॉलो कर लो" (two stories alternate daily, so the next part comes two nights later). Mark it `"cliff": true`.
- Last part: resolve the legend, then give the documented history/explanation, end with a comment question
  ("Would you go inside at night?") + follow for the next true story.
- Hindi is written in Devanagari (the voice reads it). Write numbers and acronyms as words
  (सन पंद्रह सौ तिहत्तर, not 1573; भारतीय पुरातत्व सर्वेक्षण, not ASI). English: numbers as words too.
- Always separate legend from history: "कहते हैं / कहानी कहती है" vs "इतिहास कहता है"; "legend says" vs "records show".

## Content rules
- Only well-known stories with public sources. Research with web search first; put 2+ source URLs in `sources`.
- No gore, no suicide-centred stories, no sexual content, nothing about recent tragedies with identifiable private victims.
- No claims that real living people did crimes. No invented statistics, dates or quotes.
- Don't mock any religion or community; tantrik/sadhu characters stay as legend characters.

## Images
Primary (free): Cloudflare Workers AI via `python3 gen_image.py series/<id>/img/<name>.png "<scene description>"`.
- Uses FLUX.2 klein 4B at 768x1376 (true 9:16), falls back to FLUX.1 schnell. Free plan = 10,000 neurons/day (~60 images).
- Needs env vars CF_ACCOUNT_ID + CF_API_TOKEN and network access to api.cloudflare.com.
- The script adds the house style (dark cinematic, film grain, no text, no gore); pass only the scene description.
- Exit code 2 = not configured or unreachable: use the Figma fallback below for this run.

Fallback: Figma file "Horror Shorts - Scene Art", key miWmz3HIJCbMmOLgeOqkj1 (Starter plan has a low MCP call limit:
each image costs 2 calls, so generate and screenshot one at a time and stop when the limit hits).
- generate_image with model `gemini-3.1-flash-lite-image`, width 1024, height 1820.
- Prompt pattern: "Cinematic dark horror photo, vertical 9:16. <scene>. Cold blue tones / firelight, film grain, no text, no gore."
- Then get_screenshot(nodeId, maxDimension 1376, enableBase64Response true): the PNG is saved in the tool-results
  folder shown as "[Image source: ...png]". Copy that file to `series/<id>/img/<name>.png`.
- 8-11 new images per series; reuse images across scenes/parts. Look at each image; regenerate once if it has text, gore, or a broken face.
- No likeness of real people; historical figures are shown from behind, in silhouette or as stylised portraits.

## episodes.json shape
See `series/bhangarh/episodes.json`. Fields: series_id, series_title_hi, series_title_en, total_parts, sources,
parts[{part, title_hi, title_en, scenes[{img, hi, en, cliff?}]}], hashtags_hi, hashtags_en.
Titles ≤ 90 characters, end with "| <Story> Part N".

## Rendering
`python3 render.py series/<id> <part> <hi|en> renders/<id>_p<part>_<lang>.mp4` (≈2.5 min each).
Check one frame per video with ffmpeg + Read before publishing. Hindi video must be ≤ 60 s; if longer, shorten the script.

## Publishing (Buffer, org "My organization" 6b16c0d489210b1717909464)
- Use the YouTube and Instagram channels that are NOT candleandcosmos, Debug Daisy or debugdaisy.
- Video URL: https://raw.githubusercontent.com/imamanpatel/horror-short-media/main/renders/<file>.mp4 (check HTTP 200).
- One video a day: Hindi version at 22:00 (10 PM) IST on YouTube + Instagram (no English posts) (`dueAt` with +05:30), mode customScheduled, schedulingType automatic.
- YouTube metadata: {type: short, title, categoryId: "24", madeForKids: false, privacy: public, isAiGenerated: true}.
- Instagram metadata: {type: reel, shouldShareToFeed: true, isAiGenerated: true}.
- Description/caption:
  line 1 = hook sentence; line 2 = "Part N/M of <series title>" (Hindi: "भाग N/M"); line 3 = what's next;
  blank line; "Legend + history from public sources. Voice and visuals are AI-generated."; hashtags.

## Growth notes
- Reply-bait question at the end of every final part. Pin nothing automatically.
- Every Sunday, read the last 7 days of post metrics in Buffer and note in state.json which stories did best;
  move similar stories up the story bank.

## Covers
- Every part gets a cover: add `cover_hi` (2 short lines, "\n" between; the last line shows in red) and optionally `cover_img` to the part in episodes.json.
- `python3 cover.py series/<id> <part> hi covers/<id>_p<part>_hi.jpg`, look at it with Read, commit it.
- Pass its raw GitHub URL as `videoThumbnailUrl` in Metricool (Instagram uses it; YouTube shows it only once the channel is verified).

## Alternating stories
- Two series run at once and alternate nightly (see state.json `rotation`). Captions say "परसों रात 10 बजे" for the next part.

## User-supplied scripts
When Aman gives a script, keep his wording; only convert Romanised Hindi to Devanagari so the Hindi voice reads it
correctly. Keep it as its own series (e.g. `series/lucknow`), put its nights in `state.json` rotation.plan,
and shift the rotation so each "परसों" promise still holds. Label the caption "Fictional story" if it isn't a real case.
If Figma is blocked, draw the scenes with cairo, as in `tools/lucknow_art.py`.

## Voice and music (since 2026-12-12)
- Narration is synthesised phrase by phrase (audio_fx.py) with dramatic pauses: "…" = 0.6 s, sentence end ≈ 0.4 s,
  and the final cliffhanger line is spoken slower. Write "…" where a pause should land.
- Wrap a ghost's or a spirit's spoken line in curly braces, e.g. `और कान में आवाज़ आई… {भैया… अलीगंज नहीं चलोगे?}`.
  It is voiced with the ghost voice (episodes.json "ghost_voice", default hf_beta), pitched down with a whisper layer and
  reverse-reverb swell, and its caption shows in red. Use it for 1–2 short lines per part, not narration.
- A generated score plays under the voice (dark pad + out-of-tune music box, low hits at scene changes, a riser and
  heartbeat under the cliffhanger) and ducks while the voice speaks.
- Narrator voice: Hindi-native AI4Bharat Indic-TTS ("indic_male" default, or "indic_female"), set per series with episodes.json "voice" (or env HS_VOICE). Kokoro voices (hm_omega etc.) sound foreign in Hindi; do not use them. Run tools/setup.sh once per workspace (~2 min, 1.5 GB model).
- Pauses: whole sentences are spoken in one go with short breaths between them (~0.3 s). Do not add long silences.

## Aman's own voice recordings
- Save the recording as series/<id>/voice/p<N>_aman.<ext> and add to that part in episodes.json:
  "recording": {"file": "voice/p<N>_aman.mp3", "text_field": "hi_rec", "speech_span": [start, end],
  "scene_breaks": [pause starts between paragraphs], "tempo": 1.06}. Put what he actually said in each scene's
  "hi_rec" (numbers as digits are fine). render.py then uses the recording instead of TTS: removes phone rumble/noise,
  trims the start/end, caps long pauses (0.6 s; 0.75 s between paragraphs), speeds up 6 %, and syncs captions by
  syllable count snapped to his pauses. Without speech_span/scene_breaks it auto-detects them; check the result
  (phone handling noise before he starts speaking can fool the detector; pitch detection with librosa.pyin helps).
- Ask him to leave ~1 s between paragraphs. Voice ends up about 13 dB above the music; final mix ≈ -14 LUFS.
- Caption line becomes "Narrated in our own voice. Visuals are AI-generated."
