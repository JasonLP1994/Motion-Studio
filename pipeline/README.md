# Phillips English edit pipeline (working code from real edits)

Proven scripts from the Dec 2026 edits. Each project folder is a complete, working example of one art direction;
copy the closest one into a new working folder and adapt it. Read `.claude/skills/youtube-editing-pro/` first.

## Projects
| Folder | Lesson | Look | TikToks |
|---|---|---|---|
| `very-upgrades` | Stronger words than "very" | Clean studio, camera moves, B-roll | Full screen (`v3-fullscreen`) |
| `noir-detective` | -ED endings | Film noir | Full screen (`v2-fullscreen`) |
| `comic-superhero` | Superhero idioms | Comic book | Full screen (`v2-fullscreen`) |
| `screens-collocations` | Collocations | Graphics on the studio screens | Split screen (old) |
| `christmas-podcast` | Christmas films | Podcast | Split screen (old) |
| `npc-dialogue` | 12 natural expressions | Open-world game dialogue | Full screen (`tt.py`) |
| `coffee-verbs` | Coffee-making verbs | Voiceover on phone footage | Vertical footage with a face card |

`common/`: shared sound scripts. `content-hub.html`: the page with every title, description and caption.

## The flow (same for every video)
1. **Download + probe** the source (Drive: `curl -L "https://drive.usercontent.google.com/download?id=ID&export=download&confirm=t"`).
2. **Transcribe** with faster-whisper (`small` model, `word_timestamps=True`, `initial_prompt` with names/terms); re-run unclear
   stretches alone with beam 8. Fix mishearings by hand; captions = Jason's exact words, British spelling.
3. **Cut list** (`segs.json`, source frames @30fps): scene slates ("Scene…"), retakes, stumbles, then pauses
   (energy-based silences ≥0.4–0.5 s trimmed to ~0.3 s). Edges refined to the quietest 10 ms window ±0.25 s.
4. **base.py**: per-segment 4K encode (hqdn3d, light grade, 1.07–1.1 punch-in alternation), concat demuxer, sample-exact audio.
5. **words.py / cues.py**: map word times to the edited timeline; build captions and named cue times → `g/data.js`.
6. **HTML graphics** (`*.html` + `r.js`): deterministic `window.renderAt(t)`; Playwright renders an overlay PNG per frame
   (DSF 2 for 4K) plus an "atlas" of screen/panel canvases.
7. **comp.py**: puts atlas canvases into set screens / walls / papers using the scene's clean background plate
   (median of frames) so Jason stays in front; `final.py` pipes frames into ffmpeg which overlays the PNG sequence.
8. **Quiz countdown**: insert a 3–5 s freeze hold before answers (`renderHold`), with ticks.
9. **mix.py**: `.claude/skills/youtube-editing-pro/scripts/voice_chain.py` voice → music bed by content type (ducked) → SFX relative to voice peak →
   `common/norm.py` two-pass loudnorm (-14 LUFS) to a separate WAV → mux.
10. **YouTube**: hook → intro sting (LogoSting, 3 s) → lesson → brand outro. **TikToks**: full-screen Jason with graphics
    over the shot (the `v*-fullscreen` folders in `projects/`). `ttcomp.py` in older projects is the retired split-screen layout.
11. **Deliver**: final files into the Google Drive–synced folder (see notes/checks.md) and add the project's titles,
    descriptions, hooks and captions to the Content Hub page.

## Gotchas learned
- Film grain (`noise=`) at CRF 15 makes files 10× bigger: re-encode TikToks at ~14 Mbps, YouTube share copies at ~7 Mbps.
- Never loudnorm in the same pass as the video. Encode long videos in pieces. Check disk space before 4K renders.
- `file://` pages can't fetch JSON: inline data as `window.DATA=…` in `data.js`.

## Mac setup (one time)
`brew install ffmpeg node python` · `pip3 install faster-whisper opencv-python-headless numpy pillow` ·
`npm ci` in the repo (Remotion for the intro sting) · `npx playwright install chromium` (on a Mac this is fine).
