# Research: "Punisher-style" opening titles (weapons, black and white)

Reference: Marvel's The Punisher (Netflix, 2017) main title, by Elastic. Creative director Patrick Clair; lead design
Raoul Marks; design Paul Kim, Jeff Han; animation/compositing Raoul Marks, Yongsub Song. Won a Motion Award (TV title).
Sources: Promax brief, Stash, Art of VFX, Motionographer, ComicBook.com, Yahoo review (links in the chat answer, Nov 2026).
Note: artofvfx.com, stashmedia.tv and promax.org are blocked on this network; facts below come from search summaries.

## What the sequence does (confirmed by sources)
- Shadowy, monochrome; built around weapons, "the primary tool of a sniper".
- Macro shots: "different parts of different guns come in and out of focus" (rack focus is the main camera device).
- "A slow-motion parade of images of weapons and bullets".
- Ends with "a swirling mass of high-powered guns" that "coalesces into the skull symbol" (the emblem made of assault rifles).

## Grammar to take (never the content)
- Pure black and white, deep blacks, hard rim/edge light on metal; parts read by their highlights.
- Extreme macro, very shallow depth of field, slow rack focus between parts; slow motion, objects drifting in space.
- Objects as character: rifles, pistols, magazines, bullets, casings, knife, dog tags, chains, body armour.
- One idea that builds: scattered parts → swirl → they lock into ONE emblem (our own emblem, never the Punisher skull:
  it is Marvel's trademark).
- Restrained credits: small, wide-tracked sans/condensed type set into the negative space, holding still.

## Never copy
- The skull logo or any Marvel/Netflix marks, the show's music, or shot-for-shot layouts.

## Workspace fit
- Hero 3D → Blender Cycles (user prefers render-engine realism; checks.md). Fast recipe: oidn_render at pct 50,
  low spp → RIFE fill → upscale → finish_look. B&W grade = LUT/numpy pass after render.
- Gun models: the user supplies them (Drive "Models" folder) or free CC0/CC-BY models; procedural guns look toy-like.

## Assets found (CC0, Poly Haven, in git-ignored tools/models/polyhaven/)
service_pistol, bolt_action_rifle_7_62 (scope + bullets), ammo_box, fish_knife, stick_grenade. Also available:
machete, ornate_medieval_dagger, old_military_crate, wooden_military_crate, vintage_radio_transceiver, metal_jerrycan_green,
modular_chainlink_fence. No modern assault rifle on Poly Haven. Bullets, casings, chain, dog tags: model procedurally.
Look-dev: scripts/blender/weapon_lookdev.py (black void, hidden strip softboxes from behind, 85 mm f/1.8); first test reads well.
