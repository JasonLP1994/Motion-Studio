# Pacing and cuts

## Thresholds by content type
| Content | Shorten pauses longer than | Keep mid-sentence | Keep after a sentence | Punch-in |
|---|---|---|---|---|
| Grammar/vocab lesson, TikTok | 0.45 s | 0.25–0.3 s | 0.35–0.45 s | 1.10× |
| Fun/energetic lesson (sketches, film themes) | 0.35 s | 0.22 s | 0.3 s | 1.10–1.15× |
| Motivational / slow English | 0.9–1.0 s | 0.5 s | 0.6–0.9 s | off or rare |
| Vlog / walk | 1.0 s | 0.6 s | 0.6 s | 1.075× |
- Skip any cut that removes less than ~0.4 s (0.25 s in a tight edit).
- Report the result: new length, time removed from speech vs from gaps/ends, words per minute. Over ~190 wpm
  is breathless; removing more than ~45% usually means something went that shouldn't have.

## Where a cut goes
- Plan from word times, then refine each edge to real silence: move a cut-out forward until the audio is quiet
  (room floor + 6 dB) for 30 ms (max +250 ms); move a cut-in back the same way (max −200 ms, never closer than
  100 ms to the word). Whisper often ends words 50–150 ms early: never cut on its end time alone.
- Edge pads that work: start = first word − 0.08–0.12 s, end = last word + 0.12–0.25 s.
- A whisper word lasting > 1 s hides a pause or a restart inside it: find the real sound with an RMS envelope
  (10 ms windows; speech > −37 dB) and split there.
- Snap every edge to the frame grid; audio slices sample-exact with 4–12 ms fades.
- A kept piece under 0.4 s merges with its neighbour (no flicker).
- On-camera production markers ("scene", "cut", "again", "one more time") and everything between a marker and the
  restart go, unless the user wants bloopers.

## Retakes and take selection
- The recording is usually the script said 2–3 times: tag each segment with the sentence it attempts; keep the
  fluent take, later over earlier; inside a fluent run keep the run whole (one cut instead of four).
- Stutters: the same word twice within 0.25 s, or the same two words twice → keep the second.
- Restart: an unfinished fragment followed by a sentence starting with the same words → drop the fragment.
- Two finished sentences starting the same way are NOT auto-cut: decide by ear and meaning.
- Never keep a line that teaches the wrong thing; never invent a line that wasn't said.
- Eyes: blinks and quick glances (< 0.5 s) stay; a real look-away (> 0.5 s) gets the cheapest fix: trim, punch in,
  or hold a graphic over it.

## Punch-ins
- Alternate 100% / 107–110% at jump cuts; switch at cuts that removed ≥ 1 s, otherwise only after ~4 s on one
  framing. A new scene (new location, after B-roll) opens at 100%.
- A 115–120% push only for a punchline: split before its first word and right after its last, so it lasts one line.
- On sources under 1080p keep punch-ins ≤ 1.1× (or off): they magnify softness.
- Anchor the zoom so on-screen elements that graphics are tracked to (a TV, a sign) stay in frame; compute their
  new position from the crop instead of re-tracking.

## When the user says "choppy" or "not smooth"
Measure first: how many cuts per minute, how many came from pause shortening vs scene changes vs zooms. Usual
fixes: loosen pauses, add room at scene edges, stop zooming on scene changes, fewer tiny cuts.
