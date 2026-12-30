# Scripts

| Folder or file | What it does |
|---|---|
| `ai/` | Upscaling, in-between frames, picture to 3D model |
| `blender/` | 3D scenes and renders (one script per piece) |
| `collage/` | Draws the newspaper-collage artwork |
| `denoise/` | Cleans noise from Blender renders |
| `grade/` | Colour grades and LUTs |
| `logo/`, `split-logo.py` | Logo masks and pieces |
| `mech/`, `post/` | Final assembly and finishing passes for motion pieces |
| `pathtrace/` | Exports 3D scenes from Remotion to Blender |
| `showreel/` | Surveys and joins finished videos for a showreel |
| `sound/` | One soundtrack script per motion piece |
| `textures/` | Finds free materials |
| `build-timeline.mjs`, `refine-timing.mjs`, `verify-anchors.mjs`, `transcribe-chunks.mjs` | Word timing for talking-head edits |
| `decimate-stl.mjs` | Makes heavy 3D models lighter |
| `contact-sheet.sh`, `probe-mp4.sh` | Video checks (below) |

## Video checks

These lightweight scripts support the installed short-form/caption skills.

- `bash scripts/contact-sheet.sh renders/check.png notes/frames/first.png notes/frames/mid.png notes/frames/last.png` — combine stills into a single contact sheet, so editing can be checked as one set.
- `bash scripts/probe-mp4.sh renders/example.mp4 1080x1920 30` — report actual codec, fps, duration, dimensions and fail if resolution or fps differ from expectations.

**Run with `bash`**, because files created through the GitHub Contents API may not have the executable bit set. These scripts use the system `ffmpeg`/`ffprobe` and do not contact any server, install packages, modify original footage or require API credits.

Source: `iart-ai/tiktok-video-skills/scripts/`, MIT. See `scripts/IMPORTED-HELPERS-LICENSE` and `.claude/skills/IMPORTED-SKILLS.md`.

These helpers inspect existing assets; they are not a substitute for inspecting the real video and audio before sign-off.
