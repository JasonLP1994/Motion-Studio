# House learnings (real Phillips English edits, Nov–Dec 2026)

## Workflow and tech
- Long videos: encode each segment with exact `-frames:v`, join with the concat demuxer. One big filter graph
  over a 1440p lesson ran out of memory.
- Loudnorm in its own pass to a WAV, check its length, then mux. Loudnorm + aresample inside the mux shrank the
  audio (54.8 s of samples in a 63.5 s file).
- Graphics: deterministic HTML/JS (`window.renderAt(t)`, `window.ready`) screenshotted by Playwright; overlays at
  deviceScaleFactor 4/3 for 2560×1440 from a 1920×1080 layout; screen canvases with `scale:'css'`.
- `file://` pages can't `fetch()` local JSON: inline data as `window.DATA=...` in a .js file.
- Name clash: a variable called `top` collides with `window.top`.
- Hiding: toggle `display`, not a parent's `visibility` (children still show).
- Test-render a dozen timestamps and look at them before the full render; text sizes and overlaps almost always
  need one fix pass.
- Sessions can lose their disk: anything worth keeping (skills, scripts, notes) gets committed and pushed.

## What Jason liked
- A different art direction per video, tied to the topic (sticker style for "feeling sick", dusk serif for slow
  motivation, street signs for the walk, red-pen notebook for mistakes, whiteboard-on-the-TV for grammar).
- Graphics that sit inside the studio TV at the right angle, with him in front.
- Synced word highlight in captions; red-pen corrections; UK vs US chips.
- Smooth edits: pauses tightened, stumbles cut, punch-ins on cuts.

## What Jason disliked
- Gamey UI blips/whooshes and electronic beds on motivational content ("this is motivation not gaming").
- The outro on TikToks; spoken-hook suggestions (only text hooks are wanted).
- Blurry results: almost always the source (low-bitrate window capture, 540p CapCut exports). Probe first and say so.
- Green screen (too much lighting effort).
