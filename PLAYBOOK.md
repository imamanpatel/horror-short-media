# Horror Shorts playbook (source of truth for the daily run)

## Format (since 2026-12-14: standalone stories, hook-first)
Why: in week 1, 46-64 % of Instagram viewers swiped away in the first 3 s and the average watch was 6-17 s of
55-100 s videos. Almost every viewer is a stranger, so every video must stop the scroll and stand on its own.
- One complete story per video (`total_parts: 1`). Only if a story takes off, continue it as a 2-3 part series,
  and make every part understandable without the others.
- 30-40 s: Hindi 65-85 words, 5-6 scenes. Hard limit 45 s for new videos.
- `hook_hi` (part level): 2-3 very short lines (≤ 16 characters each, "\n" between, the last line shows in red).
  render.py shows it big in the upper middle from the very first frame until scene 2. Example:
  "ऐनाबेल\nvs ब्रह्मराक्षस\nकौन जीतेगा?" or "1500 लोग…\nएक रात में ग़ायब". Digits are fine on screen.
- Scene 1 is the hook: the shocking word or claim comes in the first sentence (in the first 1.5 s), never a
  slow set-up like "कहानी कहती है, एक दीवान था…". Narration starts at 0.1 s; there is no fade from black.
- Scene 1 image = the strongest, brightest picture of the story: a face, eyes or a clear figure. Never open on an
  empty dark landscape.
- Last scene: a sharp verdict or twist, then a comment question ("आप क्या कहते हो? कमेंट करो।"). On screen the CTA
  says "अगली कहानी ➜ फ़ॉलो करो".
- Hindi is written in Devanagari (the voice reads it). Write numbers and acronyms as words in the narration
  (सन पंद्रह सौ तिहत्तर, not 1573; भारतीय पुरातत्व सर्वेक्षण, not ASI).
- Always separate legend from history: "कहते हैं / कहानी कहती है" vs "इतिहास कहता है"; "legend says" vs "records show".
- The header shows "ANDHERA FILES • <title>", no "PART x/y".
- Experiments are welcome (e.g. "who would win" face-offs between two famous legends, like
  `series/annabellevsbrahm`); build them on documented legend claims and label the caption
  "Fictional face-off based on legends."
- Older series still running (Dow Hill, Kuldhara) keep their parts; they got hooks added on 2026-12-14.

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
- Bright, high-contrast pictures with a clear subject; render.py lifts very dark images automatically, but
  avoid near-black frames (Dow Hill P1 opened on a black road and had the worst swipe-away rate, 64 %).
- 4-6 images per standalone story; reuse or crop (close-ups) across scenes. Look at each image; regenerate once if it has text, gore, or a broken face.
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

## Nightly order
- Until 2026-12-31 two series alternated nightly. From 2027-01-02 every night is a new standalone story (next "todo"
  in story_bank.json, or an experiment in state.json rotation.plan). Caption: hook line, blank line, disclaimer, hashtags
  (no "भाग N/M", no "पार्ट N+1 परसों").

## User-supplied scripts
When Aman gives a script, keep his wording; only convert Romanised Hindi to Devanagari so the Hindi voice reads it
correctly. Keep it as its own series (e.g. `series/lucknow`), put its nights in `state.json` rotation.plan,
and shift the rotation so each "परसों" promise still holds. Label the caption "Fictional story" if it isn't a real case.
If Figma is blocked, draw the scenes with cairo, as in `tools/lucknow_art.py`.

## Voice and music (since 2026-12-12)
- Narration is synthesised phrase by phrase (audio_fx.py) with dramatic pauses: "…" = 0.6 s, sentence end ≈ 0.4 s,
  and the final cliffhanger line is spoken slower. Write "…" where a pause should land.
- Wrap a ghost's or a spirit's spoken line in curly braces, e.g. `और कान में आवाज़ आई… {भैया… अलीगंज नहीं चलोगे?}`.
  Character voices: `{f:…}` = female ghost voice (e.g. Annabelle), `{m:…}` = deep, pitched-down male voice
  (e.g. Brahmarakshas). Plain `{…}` uses episodes.json "ghost_voice".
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


## Networks (since 2026-12-16)
Instagram only. Aman stopped YouTube because Shorts weren't reaching an audience. Do not add YouTube to any post unless he asks again.

## First 6 seconds (since 2026-12-16; about half of viewers were leaving at 4-5 s)
Data (Instagram, 16 Dec): Kuldhara P2 (royal diwan + girl, hook-first) 950+ views, 3-s skip 39.8 %, 15.2 s avg watch;
other hook-first reels 47-65 % skip. Every reel so far held ONE still image for the first 6-7 s and lost the hook text at 3.2 s.
- render.py now cuts scene 1 into quick beats every 1.5 s until ~5 s (full frame → punch-in on the upper middle →
  shifted crop), with a white flash and a low hit on each cut. Keep the subject (face/figure) in the upper-middle of the image.
- `hook2_hi` (part level, 2 short lines, last line yellow) appears when the hook ends (3.2 s) and stays ~2.8 s.
  Make it an open question or a number that promises a payoff: "किसकी है\nये आवाज़?", "200 साल बाद…\nआज भी ख़ाली".
- The first spoken sentence IS the shock: never start with filler like "कहते हैं," / "कहानी कहती है" / a place
  introduction. Keep it under ~10 words so a new image arrives by ~4 s. Put "कहते हैं" later if needed.
- Scene 2 should open a loop ("लेकिन असली डर…", "और जो मिला…") that is paid off at the end.
- Topics: royal Rajasthan intrigue / forbidden love + curse did best twice (Bhangarh P2 810, Kuldhara P2 950). Prefer them.


## Voice and story choice (Aman, 2026-12-16)
- Voice: always the Hindi AI voice A (indic_male; indic_female for ghost lines). Use Aman's own recording only when he sends one for that story.
- Stories: the most talked-about / viral horror stories on the internet. Search what is viral before writing each new story; viral ones go first in story_bank.json.
- Tell every story like TRUE HORROR (Aman: "let people decide"): narrate it straight and immersive, as it is told — no hedges such as
  "वायरल कहानी के मुताबिक", "unverified" or "legend says" in the narration or caption. Make the ending let viewers decide:
  "सच या वहम? कमेंट में बताओ 👇" / "आप मानते हो? कमेंट करो".
- Limits that stay: don't add fake proof (no "100% सच, पुलिस ने पुष्टि की", no invented dates/names presented as records),
  never name or show private real people (victims, families) or accuse a real business of a crime; keep Instagram's AI label (isAiGenerated true).
- Caption footer: just hashtags (no disclaimer line); the AI label is set on the post.


## One reel a day at 19:30 IST (Aman, 2026-12-19; REPLACES "Two reels a day" and every 17:30 / 20:30 slot rule)
- Slot: ONE reel daily at 19:30 IST, Instagram only. Follow state.json rotation.plan ("night" holds the exact slot). Anything elsewhere saying 17:30 or 20:30, or "two reels", is obsolete.
- Why: views fell from about 2,800 to 1,400 across the last 5 reels (3-s skip rose 24% to 46%); two a day split a small audience. Fewer, stronger reels.
- Every reel from now on: a countable, concrete hook in the first second (a number, an object, a rule), a share/tag trigger ("आज रात ये चेक करना / किसी दोस्त को टैग करो"), and no look-alike reel two days in a row (alternate drawn / 3D / real-place). Judge a reel on its 24-hour views.
- Keep the plan covering the next 4 days. Quality first: if a reel is not good enough, leave the day empty and say so.

## Drawn "house rule" stories (original fiction, tools/flat_kit.py)
Why: Instagram research on 2026-12-16 (top Hindi horror reels, 7M-17M views): family/home setting, one strange rule someone breaks,
flat drawings, a new shot every 2-4 s, 49-102 s long (most around 60 s), posted 16:44-21:05 IST.
- Write our OWN story every time. Never copy or closely remake another page's story, title, drawing or characters. Already used by others:
  5th roti, stairs counting, 13th step, seven boxes, salt at night, dogs crying/name at night, "Papa gaadi mat rokna", foot outside the bed.
- Shape: shock or odd fact in the first sentence -> the rule -> someone breaks it -> consequence -> twist in the last line that makes people replay.
  95-125 Hindi words, 50-70 s. Vary the twist (don't repeat "it took my place").
- Make it: copy tools/aaina_anim.py to tools/<id>_anim.py; kit.setup(id, holds); one s_<scene>() per scene id in episodes.json; kit.captions, kit.mix, kit.render,
  kit.cover. Check with --stills first (nothing cut off, captions clear of faces at y=1440), then render once (~2 min).
  The living family member's whisper uses {f:...} and stays clear (no smeared ghost voice).
- On-screen hook for 2.3 s, end card with one easy question. Caption: 1-2 short lines that stop before the answer, one question (HAAN/NAA works well), 5-7 hashtags.
  Don't call these stories true.

## Posting through Meta Business Suite (free, no monthly cap)
- Works only in Aman's Chrome, and he must pick the video file himself. Schedule at least 20 minutes ahead. No AI-label option there: he turns it on in the app afterwards.
- So keep reels ready 3 days ahead and hand him a batch: files, covers, captions and slots together.


## Both slots are drawn stories (Aman, 2026-12-16 23:13; replaces the 3-day style comparison)
- Dow Hill and Kuldhara are over (no Part 3). 17:30 and 20:30 are both original drawn "house rule" stories.
- Reusable people, shadows, arms, hands, rooms and wet footprints are in tools/cast.py (CAST = boy, girl, maa, papa, dadi, nana, guard, it). Start a new reel from
  tools/teesrighanti_anim.py. `--times` prints the phrase times; a "…" does not split a phrase, so write "एक। दो। तीन।" when each word needs its own time.
- Devanagari inside a drawing: kit.deva(...) (cairo's own text cannot shape it; the font has no "?"). {m:...} is now a deeper, clear older man (Papa, Nana, guard).
- Twists already used: replaced by the visitor (Chauthi Chappal), trapped in the mirror (Aaine Par Chadar), two shadows behind me (Paanchvi Parchhai), the rule-giver is the ghost
  (Teesri Ghanti), even the ghost is hiding (Khaali Jhoola), wrong floor after all (Chauthi Manzil), Dadi locked in the photo (Tedhi Tasveer).

## Quality and variety gate (Aman, 2026-12-17 — applies to EVERY reel, overrides anything older)
Aman: "Don't let quality slip and don't get repetitive." Benchmark = Chauthi Chappal (16 Dec): 2,022 views in 22 h,
24 % 3-second skip, 29.5 s average watch, 10 shares. Every reel must be at least as tight as that one.

QUALITY — check all of these before a reel is scheduled; fix it, and if it still fails, do NOT post it (an empty slot is
better than a weak reel; tell Aman):
1. Hook readable at 0.1 s; something moves or changes in the first 1.5 s; the first spoken line IS the hook (≤ 10 words).
2. One clear rule or mystery, rising tension, and a twist that pays off the opening. No loose ends, no filler line —
   cut any sentence that doesn't add tension. Ends on a chilling final line/image, then one easy comment question.
3. Hindi pronunciation: read the script as the TTS will say it. Write numbers and English words the way they are spoken,
   avoid words the voice mangles; re-render if anything sounds wrong.
4. Visuals: nothing cut off, captions never cover faces, no still frame held > 4 s, characters consistent across scenes.
5. Score the reel 1-10 on hook, tension, twist and visuals (write the scores in the log). Any score < 7 → rework.

VARIETY — no repetition. Keep state.json "variety_log": for each reel {id, premise_object, rule_giver, setting,
twist_type, hook_pattern, title_pattern, palette}. Before writing a new reel, read the last 10 entries and:
- Title/hook patterns: at most 1 in 4 reels may use a number/ordinal gimmick (चौथी चप्पल, पाँचवीं परछाईं, तीसरी घंटी,
  चौथी मंज़िल already used it 4 times — no new ordinal/number titles until 2027-01-01).
- Never reuse a premise object (slippers, shadow, mirror, bell/door, swing, floor/lift, photo frame are used).
- Rotate who gives the rule (नानी and दादी already used): try a watchman, a landlord, a little brother, a hostel senior,
  a train TT, a doctor, the narrator's own future self, a note found in the house, a WhatsApp message…
- Rotate settings beyond the house: hostel, train, hospital night shift, village well, school, office lift, highway dhaba,
  wedding, cremation ground, hill station homestay. Never the same setting two reels in a row.
- Rotate twist types: narrator was the ghost / rule-giver was the ghost / rule protects the ghost not us / time loop /
  the viewer is pulled in ("अपनी गिनती करो") / someone we trusted lied / the danger was inside all along. No twist type
  twice in a row, and not more than twice in any 7 reels.
- About every 5th reel, break the format: POV ("तुम…") story, a chat-screen story, a sound-led story, or a short
  real-place story, so the feed never looks the same.
- Vary palettes (blue night, sodium orange, sickly green, candle red, monochrome grey) and the opening shot.

## Kit additions (2026-12-17)
- New starting points: tools/jagaanamat_anim.py (train coach, berths from above, cloth over a face, silhouettes through a sheet) and tools/kuenkiawaaz_anim.py
  (well from inside and from above, day/night field, small running figures, a mouth synced to the narration with loud()).
- kit.VOICE_FX + kit.VOICE_TAG (set before kit.setup) give a reel its own {f:}/{m:} voices: child = pitched up, well = the narrator's own voice with echo.
  Keep echo light (first repeat >= 0.35 s, gain <= 0.2), or the words become unclear.
- Used now: sleeper under a sheet / train / time loop; echo / well / narrator's voice was the stolen one.

## Narrator = Manan (Aman, 2026-12-17; replaces "always voice A")
- Voice: Sarvam Bulbul v4 Flash, speaker manan_hi_conversational. {m:} = ratan_hi_documentary, {f:} = simran_hi_narration. Code: audio_fx.SarvamTTS,
  chosen by audio_fx.narrator(), used by tools/flat_kit.py for every drawn reel. render.py (old real-place reels) still uses voice A.
- The key is a network secret for api.sarvam.ai on the Claude environment. It is never in this repo, in a script, in a log or in a chat.
- flat_kit prints "narrator: manan". If it prints the WARNING and "indic_male", Sarvam was not reachable: still make the reel with voice A,
  but say so plainly in the message to Aman. Once Manan has worked for a reel, never re-render that reel with voice A.
- First real Manan reel: send Aman a sample before replacing anything that is scheduled, then tune pace (0.92) and temperature (0.75).
- Full stops and commas make the pauses; Sarvam says "…" can sound choppy (speak() already turns it into a comma).

## Voice from 18 Dec 2026 on: Manan only (Aman's decision, 2026-12-17; this replaces the VOICE paragraph of the nightly task and every older "voice A" rule)
- New reels use Manan. Sarvam (api.sarvam.ai) is reachable ONLY in Claude's "Default" cloud environment (a session started at claude.ai/code on this repo).
  The nightly task and Aman's chats run in another environment, where it is blocked.
- So the nightly task works like this: write series/<id>/episodes.json (with "hold") and the tools/<id>_anim.py drawing. If series/<id>/voice/timing.json exists, render with
  HS_SAVED=1 and schedule as usual. If it does not, test Sarvam once (HS_VOICE=manan python3 tools/voice_only.py <id>). If that is blocked, do NOT schedule the reel with the old voice:
  mark it "needs Manan recording" and ask Aman in one line to open claude.ai/code on this repo and say "record Manan for <ids> with tools/voice_only.py".
- The slots up to 22 Dec 20:30 and 24 Dec 17:30 are taken. The next empty ones are 23 Dec 17:30, 23 Dec 20:30 and 24 Dec 20:30.
- Starting points: tools/lalkamra_anim.py (child, two rooms), khuligaadi_anim.py (car, road, forest), peeliparchi_anim.py (notes, screens), shaadiphoto_anim.py (chat, photos).
- The Devanagari drawing font has no digits, "?", "!" or ",": draw those with num() or c.text_path.

## 3D reels (tools/farsh3d + tools/farsh_3d.py)
- Own C++ ray tracer, about 4 s of CPU per frame at 810x1440, so a 75 s reel needs about an hour on 2 cores. Render with --frames in blocks of 48, then assemble.
- Inspired by github.com/petergpt/cpp-3d-styles (MIT). Compare its views, skip rate and watch time with the drawn reels before making more.

## Re-voicing the older drawn reels with Manan (2026-12-18)
- jagaanamat, tedhitasveer, kuenkiawaaz and chauthimanzil now have "hold" in episodes.json. tools/voice_only.py also runs a reel's own voice effects
  (kuenkiawaaz: the voice from the well), so record with: HS_VOICE=manan python3 tools/voice_only.py <id>, then render anywhere with HS_SAVED=1.

## Kit additions (2026-12-18)
- tools/khaalibistar_anim.py: hospital ward (flickering tube light, curtains, beds, sleeping patients), an ECG monitor whose beeps are synced to the drawn
  spikes (BEATS), a doctor in a white coat with a name badge, a nurse with a cap, a clipboard, a top view of a patient with an oxygen mask.
- tools/angithi_anim.py: wooden hill cabin with a snowy window, an iron brazier whose fire can die to ash and smoke, an old pahadi man with a topi,
  too-long cold hands that fade out at the forearm, a top view of someone under a red quilt (lift the corner, frost, breath mist), a city window.
- Used now: heart monitor / hospital / narrator is the coma patient; brazier / snowy homestay / the rule protected the ghost (it follows him home).

## Real-place reels with Manan (2026-12-19)
- tools/gpblock_anim.py is the starting point for a real-place reel in the drawn reels' pipeline: Figma pictures moved with shot() (zoom on a focus point), relit with
  overlays in image pixels (a window that goes dark or lights up, candle flicker), quick hook beats with white flashes, kit captions and end card. Voice it like a drawn reel:
  HS_VOICE=manan python3 tools/voice_only.py <id>, then HS_SAVED=1. It refuses to render while a picture is still only in Figma (images_pending_figma).
- Every end card now has a share line under the comment ask (fs60, y 1620), e.g. "मेरठ वाले दोस्त को टैग करो".

## PAUSE on new reels (Aman, 2026-12-20)
- Do not make or prepare new reels until Wednesday 2026-12-23, when Aman and Claude plan fresh viral-type content. Leave every already-scheduled post as it is. The nightly task is disabled until then.

## Lesson from 23 Dec experiments (2026-12-24)
- 2026-12-24 lesson: drawn Devanagari house-rule reels (~27% skip, 27-33 s watch) beat both 23 Dec experiments: English/Hinglish folklore explainer (47% skip, 15 s) and half-Kling-3D Mele POV (54% skip, 7 s). Never mix 3D and drawn in one reel; keep Hindi Devanagari text and caption; one post a day.

## ElevenLabs voices + Voice Note series (2026-12-24)
- Voices now come from ElevenLabs (Eleven v4, Aman's free account, his Chrome): Niraj = narrator, Shivank S = Abhishek / ghost lines, Anushri = Maa. One take per phrase, Version 1 downloaded, then `tools/el_sync.py <series> clip1.mp3 ...` (phrase order) builds series/<id>/voice/{raw,voice}.wav + timing.json; render with HS_SAVED=1 HS_SCORE_VOL=0.
- The synthetic background score is off (HS_SCORE_VOL=0): Aman said it killed the creepiness. Voice + SFX only.
- Instagram library audio via Metricool audioConfiguration returns 403 for this account (catalog not available) - don't retry it.
- Aman's editing rule: dialogue in 0-3 s, cuts every 2-3 s, twist by ~35 s, silence + cliffhanger, 85-95 words.
- Scheduled: Voice Note P1 (72 s Niraj) 24 Dec 19:30 (Tedhi Tasveer back to draft); Voice Note P2 25 Dec 19:30.

## 3D reels with Blender (2026-12-24)
- Aman asked for 9/10 animation, "not flat images". Voice Note Part 2 is remade fully in 3D: tools/b3d (sdf.c + lib.py characters, sets.py sets, shots.py shots, render3d.py resumable render at 15 fps), then tools/voicenote2_3d.py paints phone screens, interpolates to 30 fps, grades, subtitles, sound.
- `pip install bpy` works in the cloud workspace; Cycles on 2 cores needs about 8 s a frame at 648x1152 (about 90 minutes a reel). Portrait of Maa: python3 tools/b3d/maa_photo.py first.
- Run: render3d.py <frames>, then HS_SAVED=1 HS_SCORE_VOL=0 python3 tools/voicenote2_3d.py <frames> out.mp4. Backed-up shots (jpg) are in series/voicenote2/shots3d.
- The flat Part 2 is what is scheduled for 25 Dec 19:30 until Aman approves the 3D one.

## VoiceStudio voices (from 25 Dec 2026, until Aman says otherwise)
- Runs on Aman's Mac (engine voxcpm2). Narrator: profile 41815301 "Horror Narrator (locked, low)". Dadi: 2f28198a "Dadi 2 (elderly woman)" - Aman found her flat; since 25 Dec 09:42 Dadi in Tedhi Tasveer comes from ElevenLabs v4, "Dulari Didi - Gentle Old Aunty Character", stability 25%, with emotion tags ([fearful] [whispers], [crying] [pleading]). Characters who must sound emotional: use ElevenLabs.
- Lip sync: every new shots module must point shots.VO at its own series' voice.
- Never pass `instruct`: it overrides the saved voice (wrong gender or pitch, gibberish).
- Short lines come out as gibberish. Generate one long take with `[pause 1200ms]` between phrases, then split at the pauses.
- At most 2-3 generations at a time; 7 crashed it.
- Check every clip: transcribe it (local whisper) and measure pitch (narrator 88-136 Hz, Dadi about 200-215 Hz).
- Takes are saved in the Mac's Downloads as <audio_id>.wav and staged from there. Then tools/el_sync.py.

## 3D: lessons from Tedhi Tasveer
- tools/b3d/timing.py gives phrase times and the pauses inside phrases, shared by the shots and the compositor.
- Hidden heads can still show teeth: park the figure far away (z = -90) instead of only hiding it.
- Flat walls: one mesh with separate front and back quads; boxes sharing corners shade as visible seams.
- Fast zooms ghost when interpolated from 15 fps: render those shots with R3D_FPS=30 into <frames>30.
