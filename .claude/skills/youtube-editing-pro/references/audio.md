# Audio

## Voice chain (run `scripts/voice_chain.py in.wav out.wav --target -14`)
1. Measure: integrated loudness, speech RMS, room-noise floor (quietest 10% of 50 ms windows).
2. Pre-gain very quiet recordings to about −20 LUFS.
3. `highpass=f=80` (below every voice fundamental; clears rumble and desk thumps).
4. `afftdn` only if the room floor is above about −60 dB; noise reduction ≤ 12 dB or it warbles.
5. `acompressor`: ratio 3:1, threshold = speech RMS + 9 dB (or −24 dB), attack 5–10 ms, release 120–200 ms,
   no make-up gain. Aim for ~3–4 dB of gain reduction on normal speech.
6. `deesser` only when 6–9 kHz is within ~6 dB of 1–3 kHz.
7. Limiter so peaks sit at −2 dBTP (AAC needs headroom), then a **linear two-pass loudnorm** to the target,
   written to a **separate WAV** whose length is checked before muxing. Never loudnorm in the same pass as the video.
- Targets: YouTube −14 LUFS; TikTok −13.5 to −14 LUFS; slow/motivational −14 to −15.
- "Muffled/underwater" voice: measure the spectrum. If 3 kHz+ is > ~20 dB under the total, the mic was covered:
  EQ −3 dB at 250 Hz, +3 dB at 3.5 kHz, +2 dB shelf at 10 kHz. If L and R differ (two mics summed), use one channel.
- A clip that is silent gets boosted into hiss by normalising: leave silent B-roll alone.

## Music bed by content type (see notes/checks.md: Music rules)
| Content | Bed | Level under speech | Level with no speech |
|---|---|---|---|
| Motivational / slow English | piano or piano + strings, build lined up with the ending | −18 to −21 dB under voice | rise 3–6 dB |
| Grammar/vocab lesson | light, unobtrusive groove | −20 to −23 dB | −16 LUFS |
| Fun/film-themed lesson | cinematic/epic or playful bed, changes with sections | −18 to −20 dB | swell into transitions |
| Walk/vlog | relaxed groove | −20 dB | −16 LUFS, rise 1.2 s starting ~0.9 s before B-roll |
- Duck under speech with a smoothed envelope (rise ~1 s, fall ~1 s), not hard gating.
- Check the bed's own loudness over time: library edits often fade early.
- Licence: Mixkit (free, no credit) via `assets.mixkit.co/music/<id>/<id>.mp3`; never Content-ID-registered music on YouTube.

## SFX
- Seasoning, not sauce: 6–12 subtle hits per minute; meme sounds 1–3 per minute and never twice, TikTok only.
- Levels relative to the voice peak: UI pop/tick −14 dB, whoosh −12 dB, impact −8 dB, meme −3 dB.
- Rotate variants (pop-1/2/3) so repeated hits don't machine-gun.
- Align the event inside the file (its loudness peak) to the frame, not the file start.
- A text slam = whoosh leading into an impact on the frame. Meme sounds go in the pause after the punchline.
- Literal foley (zips, cloth) is cheesy; one soft untuned swell into a scene change works.
- Motivational pieces: no UI blips/chimes/whooshes at all.
