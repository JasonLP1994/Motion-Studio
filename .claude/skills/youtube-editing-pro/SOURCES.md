# Sources

Ideas were studied and rewritten in our own words for Phillips English; no files were copied unless noted.

| Repo | Licence | What we learned |
|---|---|---|
| [social-media-skills/video-editing-skill](https://github.com/social-media-skills/video-editing-skill) | MIT | Pause thresholds by style, edge refinement by ear, filler/stutter/retake rules, punch-in rules, voice chain, SRT/chapter rules |
| [jakeschincariol/youtube-agent-skill](https://github.com/jakeschincariol/youtube-agent-skill) | MIT | First-15-seconds shape, retention diagnosis (hook leak / cliffs / slide), title+thumbnail as one unit, chapter validity, Shorts selection |
| [appariciojunior/video-editor-skills](https://github.com/appariciojunior/video-editor-skills) | CC BY-NC 4.0 | Read for ideas only (no text copied): class vs vlog pause values, scene room, zoom only on jump cuts, music levels under speech vs B-roll, "literal foley is cheesy", export colour tags |
| [wrg32786/aigent-talking-head](https://github.com/wrg32786/aigent-talking-head) | Apache-2.0 | Face-safe text placement, one emphasis per phrase, crisp text, measuring reference reels |
| [kurbaitaev/ghost-editor](https://github.com/kurbaitaev/ghost-editor) | MIT | Take selection from multi-take recordings, glance vs look-away rule, SFX levels relative to voice and density, B-roll rules |
| [linuxmatters/jivetalking](https://github.com/linuxmatters/jivetalking) | GPL-3.0 | Read for ideas only: adaptive voice chain (80 Hz high-pass, measured compressor threshold, conditional de-esser, two-pass linear normalisation) |
| [WyattBlue/auto-editor](https://github.com/WyattBlue/auto-editor) | Unlicense | Margin/threshold silence cutting; useful as a quick first pass, but cut from words for final edits |

Inspected 2026-12-13.

## Second wave (21 Dec 2026): sound, music, attention
| Repo | Licence | What we learned |
|---|---|---|
| [mrpaidsocial/mrpaidsocial-video-editor-agent](https://github.com/mrpaidsocial/mrpaidsocial-video-editor-agent) | none stated (read only) | VO→SFX→bed hierarchy, bed ~19–20 dB under VO peaks, whooshes only on section cuts, hits on the exact word, verify in dB; 4-layer video QA |
| [echris6/motion-video-kit](https://github.com/echris6/motion-video-kit) | MIT | Client-rejection lessons: synthesised SFX rejected, real recordings with HP/LP, per-event in-band levels with floors and caps, replace (don't delete) disliked sounds, offer 2–3 music options at equal loudness |
| [Viprasol-Tech/claude-video-editing-skills](https://github.com/Viprasol-Tech/claude-video-editing-skills) | MIT | course-module pacing (slower for lessons, minimal music), longform-retention re-engagement beats |
| [YildizDikme/claude-video-edit](https://github.com/YildizDikme/claude-video-edit) | MIT | No sound on transitions by default, music 18–22 dB under voice, client complaints about too-close faces/punch-ins/freezes |
| [kevinbadi/open-edits](https://github.com/kevinbadi/open-edits) | MIT | Punches must be rare: one hero word per section |
Distilled into references/sound-music-attention.md. No files copied except our own scripts.
