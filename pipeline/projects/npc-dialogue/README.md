# NPC English: 12 natural expressions (open-world game look)
YouTube lesson (8:01) and 13 full-screen TikToks. Four virtual sets, each with its own colour; bars that look like game dialogue options; a map "fast travel" between sets.
1. `map.py`: numbers the sentences from the word transcripts. `edl.py`: turns Jason's keep-list of line numbers into frame-exact cuts, with quiz holds and travel slots (`skip.json` = words cut inside a line).
2. `data.py`: every expression, its on-screen rows and the spoken cue for each row. `lib.py`: bars, captions, easing.
3. `yt.py still OUT t...` previews; `yt.py render PART f0 f1 out.mp4` renders a piece (run 3 at once). `map_art.py` draws the map. `join.sh` joins it all.
4. `track.py` (head position), `tt.py` (TikToks), `mix.py` and `ttmix.py` (sound), `asr.py` (listens back to the mix and compares it with the script).
