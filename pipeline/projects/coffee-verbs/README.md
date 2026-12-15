# Coffee verbs (vertical, voiceover over footage)
Two talking-head voiceover recordings laid over nine 4K HLG phone clips.
1. `edl.py` – phrase list → energy-refined cut intervals, tightened pauses, voice_raw.wav + word times (edl.json).
2. `shots.py` – shot list mapped to output time; HLG→SDR with zscale linear + tonemap mobius (direct HLG→709 blows highlights), 1215px crop → 1080x1920; face scenes are an 8:9 rounded card over a blurred copy.
3. `gfx.py` – PIL overlay per frame: step cards (verb + progress), collocation chips, sticky-note definitions, review board, CTA kept off the face.
4. `mix.py` – voice_chain voice, ducked natural footage sound, Mixkit #135 lo-fi bed at −18 dB, soft UI sfx; then common/norm.py to −14 LUFS.
