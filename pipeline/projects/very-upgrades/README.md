# Stop saying "very": 10 vocabulary upgrades
Four OBS takes (one per "scene"), virtual studio backgrounds with built-in TV screens.
- `edl.py`: multi-source EDL; cuts "Scene N" slates, a repeated "I", two grammar slips ("crucial describe", "enormous describe"),
  "how many of you got right"; silence > 0.5 s → ~0.32 s; quiz: 3 s freeze-frame HOLD inserted before every "The answer is".
- `base.py`: 4K→2560x1440, punch-in alternation 1.0/1.08 (no zoom change across a hold), holds = looped last frame.
- `gfx.py`: graphics live ON the studio screens (rects measured on a 960 grid, mapped through each segment's zoom):
  "software upgrade" card (very X struck → NEW WORD installs with progress bar → meaning → example), sticky notes,
  quiz screens (question left, countdown ring/answer right). Background switch mid-take → white flash + closing card.
  Captions come from a re-transcription of the EDITED audio (punctuated, already in output time).
- `mix.py`: use a cumulative-sum moving average, NOT np.convolve with a 1 s kernel (that hung for an hour on 9 min audio).
- `tt.py`: 9 TikToks: screen content redrawn in a top panel, face crop below, captions above the seam.
