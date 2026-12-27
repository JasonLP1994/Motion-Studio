---
name: youtube-editing-pro
description: >-
  The house editing playbook for Phillips English (YouTube lessons, TikToks/Shorts, studio and phone footage).
  Distilled from the best open-source editing skills on GitHub plus what worked and failed on real Phillips
  English edits. Use for any "edit this video", "make it smoother", "make it look professional", "why is it
  blurry", "add music/SFX", "captions", "make TikToks from this", or when planning a YouTube video's hook,
  chapters, title and thumbnail. Covers: cut planning and pacing, punch-ins, take selection, audio chain,
  music/SFX levels, captions and on-screen text, graphics placement, retention, packaging, Shorts, export and QA.
---

# YouTube editing, next level (Phillips English playbook)

> **Jason's #1 goal: keep the audience's attention at all times.** Vary the camera (wide/medium/close, slow push-ins and zoom-outs, nothing static for more than ~6 s) and add B-roll *smartly* — only where a line paints a picture, about one cutaway every 30–60 s, never as an obvious timer. See notes/checks.md → "Keep attention at all times".
> **TikToks are FULL SCREEN Jason** with graphics over the shot above his head; never the split-screen panel layout. See notes/checks.md → "TikTok layout".
> **Sound effects:** few and acoustic (warm clock tick for countdowns, one soft bell for answers/key reveals, whoosh only for real motion). Never synthetic UI blips on every graphic. See notes/checks.md → "Sound effects: when, where, how" and **references/sound-music-attention.md** (research-backed rules + `scripts/sfx_check.py`).

**Priority order:** the user's own instructions for this video → `CLAUDE.md` / `notes/checks.md` → this skill →
the specialist skills (caption-animation, kinetic-typography, short-form-video, longform-to-shorts, ...).

## The workflow (every video)

1. **Probe the source** (`scripts/probe-mp4.sh` or ffprobe): resolution, fps, **bitrate**, rotation, audio rate.
   Flag problems before editing: < 1080p, studio recording under ~15 Mbps, a 2816×1762-type size (screen capture,
   not the camera). Tell the user once, with the fix (see `references/export-and-qa.md`).
2. **Transcribe with word times** (local faster-whisper; pass an `initial_prompt` with names and the lesson's key
   terms; re-run doubtful stretches alone with beam 8). **Read the whole transcript** and fix mishearings by ear
   ("-ing form", not "in form"). Captions use the user's exact words, British spelling.
3. **Plan the cut** (`references/pacing-and-cuts.md`): retakes (keep the last good take), stumbles, "scene"
   markers or production chatter, then pauses. Write the plan (what goes and why) before rendering anything big.
4. **Pick the art direction for THIS video** (motion-art-direction): every video looks different, matched to its
   topic. Decide fonts, palette, the one signature device (a whiteboard, a notebook, street signs...).
5. **Build the base edit** in pieces (one encode per segment with exact `-frames:v`, then the concat demuxer),
   with punch-in alternation to hide jump cuts.
6. **Graphics** (`references/graphics-and-text.md`): every graphic shows what is being said at that moment;
   face-safe; one emphasis per phrase; synced to word times.
7. **Audio** (`references/audio.md`): voice chain → music bed by content type → SFX sparingly → two-pass loudnorm
   to a separate WAV → mux. Run `scripts/voice_chain.py` for the voice.
8. **Package** (`references/retention-and-packaging.md`): YouTube = hook → intro sting → lesson → outro; TikToks =
   self-contained moments with an on-screen text hook; titles, descriptions (with the sign-off), chapters.
9. **QA before sending** (`references/export-and-qa.md`): look at stills at every cut and every graphic, check
   sync, loudness and the words-per-minute, then deliver as a downloadable file (never GitHub).

## Ten rules that separate a pro edit from an amateur one

1. **The first 15 seconds are the whole job**: confirm the click, open a question, prove the payoff exists. No
   channel intro before the hook (the sting goes after it).
2. **Cut from words, refine by ear.** Plan cuts from word timestamps; use the waveform only to move edges to real
   silence. A volume-only cut makes hundreds of nervous pieces.
3. **Fewer, better cuts.** Skip any cut that saves under ~0.4 s: each one is a visible jump.
4. **Hide jump cuts with punch-ins, not effects**: alternate 100% / 107–110%, switch at cuts that remove ≥ 1 s
   or after ~4 s on one framing, never more than 1.2×, a new scene always opens at 100%.
5. **Leave room to breathe**: 0.5 s before the first word of a scene, 0.6 s after the last. Lessons can be tight
   (0.3 s kept pauses); motivational and slow-English pieces keep natural pauses.
6. **A talking head with nothing to look at is a podcast**: mark every beat with what is ON SCREEN.
7. **Sound is half the edit**: clean voice first (high-pass, gentle compression, de-ess, -14 LUFS), music by
   content type, SFX as seasoning (6–12 subtle hits a minute at most, never louder than the voice).
8. **Legibility beats style**: captions ≥ 48 px in vertical, one short line (≤ 42 characters), flat fills, a
   reserved caption band that graphics never enter, never over the face.
9. **One idea per graphic, one emphasis per phrase**, and nothing on screen that isn't being said.
10. **Look before you send**: stills at every cut and graphic; a word clipped, a flash frame, a caption over
    a mouth or text off the edge means it's not finished.

## References
- `references/pacing-and-cuts.md`: thresholds by content type, edge refinement, take selection, punch-ins.
- `references/audio.md`: the voice chain, music beds, SFX levels and density, loudness.
- `references/graphics-and-text.md`: captions, on-screen text, face-safe placement, B-roll and screens.
- `references/retention-and-packaging.md`: hooks, script shape, retention diagnosis, titles/thumbnails, chapters, Shorts.
- `references/export-and-qa.md`: recording settings to give the user, delivery specs, QA checklist.
- `references/house-learnings.md`: what worked and failed on real Phillips English edits.
- `scripts/voice_chain.py`: measured two-pass voice chain (ffmpeg only).
- `SOURCES.md`: where each idea came from, with licences.
