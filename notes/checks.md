# Checks

DO / DON'T lines from corrections. Read before every render. Part 1 is for lessons, part 2 for sending files, part 3 for motion pieces.

# Part 1: Phillips English lessons and TikToks

## Phillips English creative direction
- DO: Honour the art direction and reference chosen for **each specific video**, including energetic Daily Duppy-inspired, cinematic or experimental styles.
- DON'T: Force every Phillips English lesson into teal cards, fixed typography, a fixed insert count or soft transitions. Each video gets its own style.
- DON'T: Edit lessons with charcoal/teal side-panel teaching cards (the 'Tell me about yourself' teaching-graphics edit was rejected and the skill deleted).
- DO: Build every video edit as a skill stack chosen from the video's content and style (see `motion-stack`): several complementary skills layered under one art direction, listed in the plan. DON'T: Default to a single skill or template.
- DO: On every video upload, take a quick look, then show the motion-stack skill picker with the most relevant options marked (Recommended). DO: When the user says "add this skill too", work it into the current plan without redoing approved parts.

## TikTok layout: FULL SCREEN of Jason (27 Dec 2026, from Jason)
- DON'T use the half-graphics / half-Jason split screen. Jason: "this half and half isn't as effective as a full version of me".
- DO fill the whole frame with Jason and design the graphics to sit OVER the shot, in the space above his head. Never on his face or the countdown on his face.
- How: 1080x1660 crop of the 4K take placed at y=260; the background above his head is extended and softly blurred so the studio (not a black panel) shows behind graphics (y 120-480) and captions (y ~556). Big outlined words with no boxes where possible. Keep the bottom ~370 px free for TikTok's own text and buttons.
- Code: pipeline/projects/very-upgrades/v3-fullscreen/ (vbase.py = vertical base, ttf.py = graphics).
- When the footage shows his upper body (16:9 studio shots), follow the head: `track.py` finds it from skin colour, hair top lands at y~600, graphics y 110-560, captions on his chest at y~1462 (1345 touched his chin when he leaned in) (below the chin, above TikTok's own text). Code: pipeline/projects/noir-detective/v2-fullscreen/ (det.py, mixd.py).
- Redone older TikToks also get the current sound rules (calm low music, real bell/clock only on key moments).
- Bells go in the first real gap AFTER the answer word (mixd.py finds it); cap any effect ~8 dB under nearby voice peaks. A whoosh measured with too narrow a band came out almost as loud as his voice.
- Full-screen TikToks, colour footage: when he leans in, his hair can touch the top of the original frame. Extend the background from an empty-background plate (`comic-superhero/v2-fullscreen/plate.py`), never by mirroring his head. Track the chin too and drop that caption lower so it never covers his mouth. Look at the biggest lean-ins at full size before rendering.
- DO: apply the sound rules to text-led explainers too (PE story Short, 30 Dec): calm pad + gentle piano, a quiet whoosh only when the camera travels to a new section, swoosh into the fs-571513 bell only on 3-4 key reveals. Never a sound per letter, paper piece or label. Check bells in the high band (they stood out 13-27 dB).

## Keep attention at all times: camera + B-roll (21 Dec 2026, from Jason)
- DO vary the framing: something should change on screen every few seconds. Cycle wide / medium / close-up with occasional slow push-ins and zoom-outs (punch-ins 1.0–1.32 on 4K, smooth eased zooms, not snaps). No single framing longer than ~6 s.
- DO use B-roll SMARTLY, not on a timer: only on lines that paint a picture (a story, a joke, an example situation), roughly one every 30–60 s. Never during quiz questions/countdowns, never over the key teaching moment (the new word's reveal stays on Jason or the graphic).
- DO keep the lesson visible during B-roll (a small word chip, captions continue).
- DO move screen-locked graphics to a floating card when a close-up crops the screen out.
- B-roll source: Mixkit Stock Video Free License clips (check the item's license is videoFree). Scripts: pipeline/projects/very-upgrades (p2: shots.py, base2.py, gfx2.py).

## Quizzes
- DO: Give viewers thinking time before every quiz answer. Jason answers straight after the question, so insert a 3 s hold before each answer: freeze + blur the last frame, keep the question on screen, comic 3-2-1 countdown with ticks, then the answer with a "correct" sound. Same in the quiz TikTok.

## Sound effects: when, where, how (21 Dec 2026, from Jason + research)
- DON'T use synthetic UI blips/clicks/"install" beeps or a sound on every graphic. Jason: "they sound like a weird machine".
- DON'T remove everything either: the quiz countdown NEEDS sound.
- DO keep effects few and purposeful (remove any sound you can't justify): dialogue first, music ducked under it, effects last.
  - Rule (Jason): calm, tranquil, LOW music + sound effects that are NOTICEABLE but ONLY on important moments.
  - Important moments = the key word/answer reveal (soft air swoosh into a real soft bell, ~-19 dB under voice peaks), quiz answers (soft bell ~-16 dB), the quiz countdown (one soft wooden tick per second ~-26 dB), new sections / background changes (soft low whoosh ~-20 dB).
  - Nothing on B-roll cuts, notes, headings, captions or "Number X". Recorded sounds (fs-571513 bell, fs-169867 swoosh, fs-816262 quiet whoosh), not synthetic UI beeps. See v2/mix6.py.
  - Whoosh only for real motion/time shifts (e.g. a background change), never on every cut or B-roll.
  - Nothing on sticky notes, B-roll cuts or "Number X" headings.
- Generator: pipeline/projects/very-upgrades/v2/mix4.py (tick() and bell() are synthesised so they sound acoustic, not UI).

## Music under lessons (21 Dec 2026, from Jason + research)
- DO use soothing, relaxing, instrumental music: soft ambient pad / gentle piano, warm (little top end), steady loudness, no beat drops, no vocals. Current default: Mixkit #584 "Rest Now" (5:00, loops once with a 6 s crossfade).
- DON'T use upbeat "corporate positive" tracks (Mixkit #634) under teaching: Jason found them annoying.
- Level: ~22–28 dB under the voice while he speaks (if you can follow the music while he talks, it's too loud), rising a little in pauses and during quiz countdowns.
- Pick tracks by measuring: loudness range under ~8 dB, low brightness, few transient peaks (see v2/mix5.py and the analysis in the very-upgrades README).
- Sources: mubert.com/blog/background-music-for-videos-podcasts-levels, overseeros.com/blog/background-music-volume-under-voiceover, foximusic.com/blog/explainer-video-music-background, community.udemy.com.

## Music and sound by content type
- **Motivational / speech videos:** emotional piano or piano-and-strings only (e.g. Mixkit #22 "Piano Reflections" for calm, #31 "Dreaming Big" for uplifting; line the build-up with the ending). No UI blips, chimes, pops or whooshes. Keep music about 18–21 dB under the voice.
- **Upbeat vocab / IRL videos:** light groove beds and soft UI sounds are OK.

## Phillips English YouTube intro / outro (Phillips English content only)
- DO: End every Phillips English YouTube lesson with the brand outro `phillips-english-intro.mp4` (8 s: "Say it out loud · Every day · PE Phillips English"; Google Drive file id 1KnlT5-yzTeOugJQVhjmegt1sN-0i_DTs). Add it after the last spoken line, with a 0.25 s fade-in.
- DO: Put the Phillips English intro sting on every Phillips English YouTube lesson: the `LogoSting` composition (3 s, real logo pieces, whoosh + impact; render with `npx remotion render src/index.ts LogoSting`, then raise audio +3 dB with a -1 dBTP limiter to about -15 LUFS). Scale it to the lesson's resolution and place it right after the opening hook, not at frame 0, so viewers hear the topic first.
- DON'T: Add the intro or the outro to TikToks/Shorts. They keep their own short endings (e.g. "Comment your score", "Full lesson on YouTube").
- DON'T: Use the Phillips English intro/outro on other brands' or clients' videos (e.g. Phillips Digital).
- DO: Build long videos in pieces (hook / sting / lesson / outro encoded with the same settings, then joined with the concat demuxer). A single filter graph over a 1440p lesson ran out of memory.

## Content workflow: one long video → daily TikToks (Phillips English)
- DO: Treat each long YouTube lesson as the source for a week or more of daily TikToks. After the long edit, cut as many self-contained TikToks as the content supports, not a fixed number (the "Stop Saying Good" test gave 11 from 8 min).
- DO: Mine every type of segment: the hook/intro, each taught word or point as its own short (a recurring series with a shared look and "x/8" numbering), comparisons (A vs B), summary/"not interchangeable" sections, and the quiz split into parts.
- DO: Give series shorts one shared design so viewers recognise them, and give the others their own look based on content. DON'T make every short the same template.
- DO: Caption with the user's exact words. Cut retakes and slips from picture and captions, and never keep a line that teaches the wrong thing (e.g. the "be careful to use it" slip); put the correct tip on screen instead.
- DO: End each short with a 1.5–1.8 s hold and a CTA (follow for the series / comment your score / full lesson on YouTube). No Phillips English intro/outro on TikToks.
- DO: Deliver with a copy-paste TikTok description + 10 hashtags per short, plus a suggested daily posting order that spreads quizzes and series parts out.
- Filming tip to repeat to the user: read every quiz option aloud. (Spoken hooks are covered by the user's script.)
- DO (hooks, from TikTok coach Lana Kearney, @lana.k.social, the user's chosen reference): win the first 3 seconds; test every opener with "Would this stop someone mid-scroll?" before any polish. Use clear, benefit-led or curiosity-led hooks, e.g. "Here's what I wish I knew before…", "If you're struggling with X, try this…", "Let's talk about the biggest mistake people make when…". The spoken hook is already in the user's script: do NOT ask for or suggest spoken hook lines. Only write the on-screen TEXT hook (3–7 words, in one of these formats) for each TikTok. Talk to one learner; no trend-chasing; stay on natural, professional English. Deliver a copy-paste on-screen text hook with every TikTok description.

## Titles and chapters (16 Dec 2026)
- DO keep YouTube titles ≤ 60 characters with the search words in the first 40; run `youtube-channel/scripts/title_lint.py`. DON'T stack "|" and brackets (the old Detective/Coffee titles were 89/80 chars and got cut off).
- DO give every YouTube video 1–3 words of thumbnail text that don't repeat the title.
- DO run `chapters_check.py` with the final duration before handing over chapters.

## YouTube description sign-off (Phillips English)
End every Phillips English YouTube description (including Shorts) with:
```
🌐 Lessons and courses: www.phillipsenglish.com
📱 TikTok: @phillipsenglish
📸 Instagram: @phillipsenglishclub
```
(Instagram handle read from a cropped screenshot. Confirm with Jason if unsure.)

## Website article links (30 Dec 2026, from Jason)
- DO: whenever Jason says there's an article on the website (on camera or in chat), find it and put the full link in the YouTube description, on its own line just above the sign-off: `📖 Read the article: https://www.phillipsenglish.com/blog/...`
- How: list the pages in https://www.phillipsenglish.com/sitemap.xml, read the likely ones in full and match the lesson's actual content, then check the link opens. Always the full https:// address.
- DO call it "Related article" when it covers a nearby topic, not the same lesson. DON'T add a weak match or guess an address: if the article isn't live yet, tell Jason.

## Before delivery: catch these (21 Dec 2026)
- DON'T put ✓ ✗ ✈ in Caladea/serif text: they render as empty boxes. Draw them (`mark()` in very-upgrades/gfx.py) and zoom into a frame with every symbol before sending.
- DO check every on-screen panel in every state for blank screens (e.g. between two lines of an example).
- DO open with the strongest contrast in ~10–12 s, then the sting; the question/intro comes after.
- DO give 3–4 items in a list lesson their own treatment (battery for exhausted, frost for freezing...) and add a silent quick-check card halfway.
- DO make on-screen example text large enough for a phone (~50 px+ at 1440p).
- DO apply sound changes to the TikToks too, not only the YouTube video.
- DON'T: use any paid generation service (Atlas Cloud, Seedream, xAI TTS, MiniMax or similar), not even with a quote. Free tools only; we have our own audio systems. From the Vox skill use only the script and visual system (frames drawn with claude-drawing, motion in Remotion).

## Quality
- DO: Keep maximum quality. When the source is 4K, deliver the YouTube master in 4K (3840×2160, CRF 15) and a separate under-400 MB 1440p copy for sending in chat; TikToks from 4K crops at 1080×1920.

## Long videos (21 Dec 2026)
- DON'T smooth audio envelopes with np.convolve and a 1 s kernel on long audio (O(N·K), hung for an hour). DO use a cumulative-sum moving average.
- DO check each take for a virtual-background switch (sample a corner region over time) before placing screen-locked graphics.

# Part 2: Sending files and working together

## Delivery
- DO: Send finished videos to the user in the chat (SendUserFile).
- DON'T: Commit or push any rendered or source video to GitHub. Videos stay out of the repo (see .gitignore).

## Delivery and the Content Hub
- DO: Run edits in a Claude Code session on Jason's Mac (desktop app) so finished files land on his Mac. Save finals into the Google Drive–synced folder `Phillips English Videos/<YYYY-MM-DD> <project>/` (made in his Drive on 2026-12-15), TikToks numbered in posting order.
- DO: Add every finished project (YouTube title + description with sign-off, each TikTok's text hook + caption, file names) to the Content Hub page: https://claude.ai/artifact/3GfpTbms44RKY5mbekLkSR (source: `pipeline/content-hub.html`; republish to the same URL).
- DON'T: Rely on the chat for files. The Google Drive connector only uploads files under ~7 MB, so videos must go through the Drive-synced folder.
- Reusable edit code lives in `pipeline/` (see its README). Start new projects from the closest example.

## Working habits
- DO: ASK Jason before clearing or deleting project files or branches: list each item first, then delete only what's approved.
- DON'T schedule backup check-ins (send_later / scheduled tasks) for renders: the user finds they slow the workflow. Run renders as tracked background tasks and pick up when they finish.
- DO fetch Drive files over 10 MB (the connector's limit) by asking the user to set the file to "Anyone with the link" and downloading it with curl from drive.usercontent.google.com into its own folder in work/ (never commit it).
- DO write a learnings line in notes/portfolio-learnings.md after every finished video (look, technique, best seconds, reuse, pitfalls), so similar jobs go faster. (User: "make notes from each so you learn and improve".)

# Part 3: Motion graphics, 3D and brand films

## 3D and Blender
- DON'T: Make 3D pieces with a static camera in a dark void and flat painted-on effects (the first painted-statue pass was 'not epic').
- DO: Make 3D pieces cinematic: a designed camera move with shake on impacts, slow motion on the key moment, atmosphere (light shafts, haze, dust), floor reflections, bloom, depth of field, film grade, particles and volume on effects, plus sound design.
- DO: Infinite background in 3D: the backdrop, the fog and the floor's far colour are ONE flat colour, so the floor melts away with no horizon line (the C4D "infinite floor" trick).
- DON'T: Show the lights. No visible light shafts, glows, lens blobs or hotspots on the floor; use out-of-shot omni lights (C4D-style) so only their light on the subject is seen.
- DO: For the Daredevil-titles look: everything bathed in red monochrome (maroon shadows, pink highlights), atmospheric dark tones, soft haze, satin-wet liquid.
- DO: Add see-through smoke drifting near the lens (two parallax layers) for atmosphere in 3D pieces.
- DO: For wet/glossy reflections use an invisible softbox (rectAreaLight, out of shot) plus a clear-coat layer on the liquid only; never a visible light or a point-light hotspot.
- DO: Liquid reveals behave like liquid: show the empty form first, then the liquid flows in and fills it (rivulets, a moving fill front, a glossy leading edge); never make paint just fade away.
- DO: For heavy 3D renders on this CPU machine, pass --timeout=600000 (max-quality frames exceed Remotion's 30s default and the render fails).
- DON'T: settle for the real-time WebGL look on hero 3D pieces; the user reads it as "PS2 game". DO: aim for render-engine realism (bounce light, true reflections in liquid, motion blur, volumetric dust, white specular highlights not crushed by the red grade).
- DON'T: use three-gpu-pathtracer (WebGL) on this machine: with no GPU, SwiftShader never finishes compiling its shader (even a 320x180 test sat 10+ min). For path-traced output use a CPU renderer (Blender Cycles) instead.
- DO: for hero 3D stills/video use Blender Cycles (scripts/blender/render_still.py fed by scripts/pathtrace export): the user approved the look ("this looks better") over the Remotion/WebGL render.
- DO (3D, Blender): give scenes real atmosphere: volumetric haze that scatters the emissive/neon light, real light beams through it, and floating dust. Flat compositor mist is not enough (user: "we need more atmosphere").
- DO: make materials react to light: wet floors with mirror puddles and ripples, satin/coated panels, bump seams. Light with several small hidden raking lights so highlights run along edges. Big hidden area lights show as pale rectangles in glossy surfaces.
- DO: use an infinite floor (cyclorama: floor curving up into a back wall, matched to the world colour) when an object sits in a void, so there's no horizon line.
- DO: architecture/towers need bevelled edges, embossed detail (ledges, bands, fins, recessed seams), varied silhouettes (setbacks, prisms, chamfered or spire tops) and more surface for light. Plain boxes look cheap.
- DO: building facades as cupboard/drawer fronts: modules pushed out by different depths with dark gaps and the odd lit slot (user: "bring them out like cupboards and drawers"). A window grid drowns the 3D detail.
- DO: keep the moody look for hero props: a dark silhouetted object in coloured haze, lit by its own glow, with wet reflections. The user preferred that to a product-lit, detailed retro TV ("this tv vibe looked better").
- DON'T let deep facade pieces (cantilevers, drawers) stick into the line of sight to the words: keep the street walls shallow in front of the text and check the last letters on a full-size frame.
- DO (product 3D, e.g. the slime shoe): the product must look real: real material textures (knit/mesh, leather with stitching, perforations, foam midsole, rubber tread, braided laces, metal eyelets), not flat painted bands. User: "the shoe needs to look like a shoe with shoe textures".
- DO: give product sets real atmosphere (layered haze, drifting smoke, dust, a soft halo behind the subject) and designed lighting (soft key, edge rims, top strip), with no light hotspots on the floor. User: "we need better atmosphere in the background ... the lighting could be improved".
- DO: keep product-set lighting dim and moody: low key light, the set falling into shadow, highlights only on edges. DON'T over-light so blacks turn grey and the haze goes milky. User: "we need dimmer lights not so bright".
- DO give product models real proportions (low collar, tapered toe, rounded cross-section) and a bold, on-concept design graphic; a plain boxy shape with flat panels "doesn't look good".
- DON'T let a bright softbox reflect off black design panels (they turn beige/gold): keep finished black materials low-reflectance; keep the rainbow reflections for the wet/slime phase.
- DO make "venom" slime a web of thin, dark, glossy, branching veins that crawl over the object and across the floor (the classic Blender venom-effect grammar), not just a smooth glossy coat; keep the veins inky (no big softbox reflections on them).
- DO light the slime shoe ident in dark blue and light blue (navy-to-ice softbox, deep blue backdrop glow, icy drain edge, cool grade); no rainbow or orange.
- DO start the slime shoe all white (triple white); the black-and-white design only appears once the slime drains off.
- DON'T hide Cycles noise with ffmpeg median/nlmeans smoothing (it smears, darkens and erases fine detail like veins). DO denoise with scripts/denoise/oidn_render.py (Intel OIDN with albedo + normal passes).
- DO keep dark leather parts a cool near-black (slight blue) under the blue lighting; neutral black read as brown/tan at the heel.
- DO keep the slime/tentacle section dark and moody (low softbox/wall light, edge highlights only); the lights flicker as the tentacles let go, then come up bright for the reveal.
- DO (snow globe / clay diorama): keep the whole scene in ONE colour family like the reference (blue: tiles, cabin, trees, base, backdrop), with snow white/icy and a single warm accent (window/lantern glow, small gold touches). User: "the same style on blue".
- DO (clay diorama / snow globe): frame close like the reference: the little world fills ~60% of the frame width, camera ~33 deg down; DON'T show the whole object small in the middle (user: "more zoomed in ... it seems too far away").
- DO (clay diorama): make materials read as playdough / soft plastic: satin roughness ~0.4, soft clear coat ~0.3, subsurface ~0.2 so rounded corners catch broad highlights and shadow sides stay colourful; let lights reach glossy rays (keep them out of glass with light linking). Props fully smooth (subdivision, no faceting). User: "the lighting hits the corners nicely ... they look more like clay playdough or plastic".
- DO (snow globe): push the material between plastic and playdough: glossier coat and tighter highlights than matte clay, but keep the soft subsurface. User: "slightly more reflection ... we can push it more".
- DO (snow globe): give the globe a soft back shadow on the floor like the reference tile shots.
- DO: make stars and flat ornaments chunky 3D shapes so they still read edge-on when the camera orbits.
- DON'T (clay diorama): light glossy toy materials with one huge soft key plus strong fill/sky: it flattens them and the plastic reflections disappear (user: "too bright ... you can't see the reflections"). DO: one smaller, brighter softbox (hidden from camera, light-linked out of the glass) above-right, low fill/sky, glossy coat ~1.0 / roughness ~0.07, and keep snow just below white (icy blue) so it doesn't clip.
- DO render 3D in Blender **Cycles** (+ OIDN denoise, AI upscale, RIFE in-betweens on smooth shots): the user says it gives the best result. Never switch to Eevee to save time unless the user asks; speed comes from the recipe in notes/ai-enhance.md, not a different engine.
- DO (3D products, e.g. jewellery): search for a real, licensed model first (Objaverse on Hugging Face: CC-BY / CC0, check the licence, credit it in public/models/CREDITS.md) and restyle it, rather than modelling the product from primitives. User: "better to find a model than make it yourself".
- DO (jewellery/product): frame premium: the piece fills 60-80% of the frame, low grazing angles, let parts crop past the edges, shallow focus on macros, slow constant arcs. DON'T leave the product small and centred with empty space around it.
- DO (gems): give step-cut / large stones something white to mirror (diamond-only light-linked cards, floor hidden from transmission rays). DON'T let a low camera show a diamond reflecting the black set (it reads dark grey).
- DO (jewellery): add very slight, slow turns (a few degrees over seconds) so facets roll through the light. DON'T spin fast.
- DO (gems): get saturation from the stones (brighter glass colour, lower absorption density) + a mild saturation lift. DON'T use AgX Punchy on a white studio (it greys the background).
- DON'T grade in ffmpeg with rgb48le/gbrpf32 + blend/colorbalance (purple/teal casts). DO grade in numpy (scripts/grade/shoe_grade.py): lift, saturation, S-curve, screen bloom, vignette, grain.
- DO (SUNO v2 design): fill the white sliver inside the U's shadow solid black (paint and 3D), like the rest of the block. Add any other 'make it black' fixes to MAKE_BLACK in scripts/suno/trace_v2.py.
- DO use the 3D models the user provides (e.g. from the Drive "Models" folder), including fan/game models, for their personal, non-commercial fun projects; don't swap them for licensed stand-ins. Remind them once to keep it non-commercial and credit the modeller if shared. (User: "you should really use the models that I provide ... only for some fun".)
- DO: put a shallow-focus camera's focus object on the hero's front surface and check one full-size still per shot for sharpness before the full render (liquid v1 camera shot was soft throughout).

## Flat 2D and brand films
- DO (Phillips Digital flat 2D): make brand films an infinite loop that starts AND ends on the logo (user: "I want it an infinite loop so the logo is the beginning and end"). Check frame 0 against the last frame (mean diff ~0) and wrap sound tails round the loop.
- DO: use the user's real logo file, cut into masks and recoloured to the film's palette; never redraw it.
- DO (endless-zoom references): keep the zoom CONTINUOUS like the reference: the camera never stops; each scene holds the next inside a portal (logo dot -> room -> monitor -> 3D world -> sun -> logo). DON'T use holds, floods or dissolves between scenes (user: "I want it to be a zoom continuous like the reference"). Drive it with one smooth log-zoom curve whose speed at the end matches the start; check the loop step equals a normal frame step.
- DO: draw anything the camera zooms deep into as vectors, or upscale+smooth raster masks; a small logo JPEG goes jagged at x10+.
- DO (code-drawn characters): ink character and car contours with the brush helper (src/flat2d/brush.tsx `<Ink>`): heavier on the shadow side, pressure wobble, tapered open strokes; keep buildings on a thinner even line so figures pop (user asked for brush strokes, anime feel, "less blocky, more fluid").
- DO: hold renders until SVG <image> masks have loaded (delayRender + Image.decode); otherwise frame 0 can render the logo without its letters.
- DON'T use grayscale PNGs as CSS mask images: masks read ALPHA (save RGBA with alpha = mask), and preload them with <Img> or Remotion renders before they load.

## Effects over footage
- DO overlay a line/blueprint render ON TOP of the footage, only in chosen sections; DON'T replace or dim the footage with a pure line render. (User: "I don't want to just see the line render in any shots, needs to be overlayed".)
- DON'T use a many-segment radial kaleidoscope on weapon footage (user: 'looks a bit shit'). DO use symmetry as a TRANSITION at the END of shots: slow the tail, fold to a single mirror line, then 4 reflections that rotate through the cut, and unwind into the next shot.
- DON'T stretch or eat into shots with effect transitions (mirror/kaleidoscope); the user prefers the original full-length shots. Keep effects as overlays (lines, TV) on the original timing.

## Sound for motion pieces
- DO: check true peak on the encoded MP4, not just the WAV (AAC adds ~1 dB): put a fast limiter before the AAC encode so the file stays at or below -1 dBTP.
- DON'T synthesise sound effects in code (sine/noise "beeps" read as cheap; the user called the synthesised samurai soundtrack bad). DO build sound from real recordings in `.claude/skills/sound-effects/sfx/`, aligned on each sound's peak, with long impacts given a decay so hits stay punchy.
- DO make the biggest moment loud by contrast (near-silence for a few frames before it, long tail after); at -14 LUFS with true peak under -4 dB the limiter levels all the big hits.
