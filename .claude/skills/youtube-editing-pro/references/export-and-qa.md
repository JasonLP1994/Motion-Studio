# Export, recording advice and QA

## Recording settings to give the user (blur prevention)
- OBS: canvas and output 2560×1440, 30 fps; Advanced → Recording: HEVC (Apple VT hardware), constant quality
  65–70 or 40,000 Kbps; source = "Insta360 Virtual Camera" as a Video Capture Device, NOT a window/screen capture.
- Healthy studio files: 2560×1440 @ 30 fps, 20–40 Mbps. 2816×1762 or < 5 Mbps = window capture or bad settings.
- Phone: film 1080p/4K in the camera app; send the original via Google Drive (not CapCut/WhatsApp exports);
  turn on TikTok "Upload HD".

## Delivery specs
- YouTube: 2560×1440 (or source size), H.264 CRF 16 (or ~30–50 Mbps), 8-bit, yuv420p, BT.709 tags
  (`-colorspace bt709 -color_primaries bt709 -color_trc bt709`), AAC 192 kbps 48 kHz, `+faststart`.
- TikTok/Shorts: 1080×1920, 30 fps, H.264 CRF 17, same tags and audio.
- Keyframe interval ~1 s on intermediate plates (`-g 30`) for accurate seeks.
- Files over the chat upload limit: re-encode to fit (~6 Mbps for long 1440p) as a separate "share" copy.

## QA checklist (look, don't assume)
- Stills before/after every cut: flash frames, frozen faces, framing jumps, a hand reaching to the camera.
- Every graphic at its peak: text inside safe margins, not over a face, no overflow/wrapping surprises.
- Sync: video and audio durations equal within a frame; lips match at the start and the end.
- Loudness: integrated within ±1 LU of target, true peak ≤ −1 dBTP; music never above the voice.
- Captions: read every cue; names and key terms spelled right.
- Pace: wpm ≤ 190; the opening has no dead air; the ending doesn't cut the last word.
