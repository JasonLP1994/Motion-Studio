# Sound, music and attention (Phillips English)

Distilled 21 Dec 2026 from Jason's feedback plus open-source editing skills (see SOURCES.md, "second wave").
**Priority: keep the audience's attention at all times — calmly.** Lessons are not entertainment edits.

## Hierarchy
Voice dominant → effects punctuate → music is *felt, not heard*. Loudness-normalise the voice first, then set
everything else against it (mrpaidsocial sound-design).

## Music
- Calm, tranquil, LOW, instrumental. Warm (little top end), steady loudness (range < ~8 dB), no drops/risers,
  no vocals, no ukulele/whistling "corporate" stock, nothing "epic" (echris6 audio.md; Jason rejected #634).
- ~22–28 dB under the voice while he speaks; it rises a little in pauses and quiz countdowns. If you can follow
  the music while he talks, it's too loud (Overseeros, Mubert). Course/lesson skills go even further: very low bed
  under teaching (Viprasol course-module).
- "Chill still needs a pulse": a beatless pad can feel sleepy; a soft lo-fi pulse is the alternative (echris6).
- We can't listen: **give Jason 2–3 music options cut to the same picture at the same loudness** and let him pick
  by ear (echris6). Change one thing per round and name it by timestamp.

## Sound effects
- Few, purposeful, only on IMPORTANT moments, and then clearly noticeable:
  new word/answer reveals, quiz countdown, section changes. Nothing on B-roll cuts, notes, headings, captions.
- **Real recordings only** (Mixkit SFX free licence / bundled CC0), high-pass ~180–250 Hz, low-pass ~9–10 kHz,
  click-free fades. Synthesised ticks, sine bells, UI blips were rejected ("weird machine"; echris6 clients too).
- Whooshes only on section cuts, short and rumble-free; a whoosh on every card reads cheesy (mrpaidsocial, YildizDikme).
- Land each hit on the exact word/moment; a confirmation bell goes in the gap *after* the answer word, not under speech.
- If Jason dislikes a sound, replace it with a cleaner one from the same family — don't delete the category
  (echris6: "I meant use clean ones instead of random"). The quiz countdown always keeps sound.
- **Set levels per event in the effect's own frequency band** against the same window without effects:
  target +3–4.5 dB in-band lift; a level floor for sparse moments (otherwise the solver makes it inaudible);
  cap so no effect peaks above nearby voice peaks. Implementation: pipeline/projects/very-upgrades/v2/mix8.py.
- **Verify by measuring, never by ear alone**: `scripts/sfx_check.py mix.wav mix_nosfx.wav` lists every effect's
  in-band lift. ~0 dB = buried (v6 had this: every bell under speech was inaudible).

## Camera and pacing (lessons)
- Vary framing so something changes every few seconds, but gently: wide / medium (1.12) / close (≤1.24 on 4K),
  slow eased push-ins and zoom-outs. Avoid very tight faces and frequent punches — creators' clients called them
  "too close", "far too many zoom punches" (YildizDikme, kevinbadi). Keep punches for one hero word per section.
- Lessons can breathe more than entertainment: ~4–8 s per framing is fine (Viprasol course-module).
- B-roll smartly, about one per 30–60 s, only where a line paints a picture; never during quiz questions or the key reveal.
- Never freeze his face as a "dramatic" effect outside the quiz countdown (YildizDikme client complaint).

## QA before delivery
- L1 technical (black/frozen frames, LUFS ≈ −14, true peak ≤ −1), L2 every cut re-transcribed for clipped or
  duplicated words, then SFX lift report (mrpaidsocial video-qa).
- State honestly that nobody has listened; send a short preview of the moments that changed.
