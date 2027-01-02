# Detective: -ED endings (film-noir look)
YouTube lesson (6:39) and seven TikToks. Black-and-white case files and typewriter lettering.
1. `words.py`, `cues.py`: word times and named graphic cues.
2. `base.py`: cuts and punch-ins from the 4K take.
3. `noir.html` with `r.js`, then `comp.py` and `final.py`: graphics placed in the scene. `mix.py`: sound.
4. `tt.html`, `ttcomp.py`: the first TikToks (retired split-screen layout).

**Use for YouTube: `v3-colour/`.** Jason asked for the black-and-white look on him to go: no desaturation, lighter vignette, stamps clear of the words. `r2.js` renders the graphics, `final.py` the frames, `join.sh` the video.

**Use for TikToks: `v2-fullscreen/`.** `track.py` follows his head, `det.py` renders, `mixd.py` does the calm mix, `mux.sh` joins them.
