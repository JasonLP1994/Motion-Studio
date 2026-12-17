# Christmas movies podcast (Slow English #1)
Single phone take (1080p landscape) + a vocabulary PDF that says which words get graphics.
- `edl.py`: hand-picked CUTS for stumbles/fillers (found with a second "verbatim" whisper pass whose prompt includes um/er,
  then located on a 10 ms energy envelope), silence > 0.48 s trimmed to 0.32 s, then every join re-transcribed to check.
- `base.py`: 1440p upscale, punch-in alternation 1.0/1.08, gentle highlight roll-off + warmth.
- `gfx.py`: "Christmas movie night" – admit-one ticket per PDF term at the moment it is said (two slots), marquee
  section headers, question/your-turn cards, extra PDF words list for the viewer's answer, captions with key words in gold.
- `mix.py`: Mixkit #897 bed at -23 dB ducked, soft ticket/marquee SFX. `tt.py`: three TikToks (cinema panel top,
  captions on the seam, face below at native sharpness, CTA end card).
