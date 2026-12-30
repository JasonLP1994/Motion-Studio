---
name: youtube-channel
description: >-
  Phillips English channel work after the edit: titles and thumbnails as one pair, YouTube/TikTok
  descriptions and tags, chapters that actually render, comment replies, the weekly upload plan and
  reading a retention export. Use for "title", "thumbnail", "description", "chapters", "hashtags",
  "reply to comments", "plan my week", "what should I post", "why do people stop watching",
  "retention", "write my next video", "script", "audit my channel", or whenever a finished video needs its posting text. Always reads references/voice.md first.
---

# YouTube channel (Phillips English)

Adapted for Phillips English from the ideas in Jake Schincariol's MIT-licensed `youtube-agent-skill`
(see `SOURCES.md`). Scripts here are our own.

**Nothing here publishes.** It writes the text, the user copies and posts. Every finished set goes
into the Content Hub (`pipeline/content-hub.html`, published as the pinned artifact) as well as the chat.

## 0. Before writing anything
Read `references/voice.md`. It holds Jason's voice, audience, house rules and sign-off. Never invent a
number, result or quote. Captions use his exact words, British spelling.

## 1. Title + thumbnail = one pair (`scripts/title_lint.py`)
- Write 8–10 titles, run them all through the linter, keep the best two, show scores and the issue on each.
- **≤ 60 characters** (desktop search cuts there), and the subject + key search words inside the first **40**
  (mobile home feed). Put the learner's search words first ("How to pronounce -ED endings", "Do vs Make").
- Emoji count as characters; one at most, near the end.
- **Thumbnail text: max 3 words, different from the title**, same promise. Write the brief: Jason's expression,
  framing, the words, background contrast at feed size. A number, a name or a mistake ("WORK-ID? ❌") beats adjectives.
- At most two ALL-CAPS words in a title.

```bash
python3 .claude/skills/youtube-channel/scripts/title_lint.py --title "..." --thumb "DO OR MAKE?"
python3 .claude/skills/youtube-channel/scripts/title_lint.py titles.txt   # one per line, ranked
```

## 2. Description, tags, hashtags
- If Jason mentions an article on the website, find it and link it above the sign-off (notes/checks.md → "Website article links").
- **First two lines are all most people see** (above "…more" and the search snippet): say what the learner gets,
  in the words they would type. Then the lesson list, then chapters, then the sign-off from voice.md.
- Write the **three search queries** the video should win; the title and first two lines must contain their words.
- Tags only for disambiguation (spellings, -ED/-ed, "phrasal verbs"), ≤ 15. YouTube: 3–5 hashtags at the end.
  TikTok caption: 10 hashtags, always ending `#phillipsenglish`.

## 3. Chapters (`scripts/chapters_check.py`)
YouTube silently ignores a chapter list unless: first is **0:00**, at least **3**, each **≥ 10 s**, and the
last one is at least 10 s before the end. Times are in the FINAL timeline (after hook + 3 s sting; outro counted
in the duration). Name each chapter as the promise of that section in 3–5 words. Run the checker before handing over:
```bash
python3 .claude/skills/youtube-channel/scripts/chapters_check.py chapters.txt --duration 415
```

## 4. Text hooks (TikTok/Shorts)
On-screen TEXT hooks only, 3–7 words; the spoken hook is in Jason's script, so never suggest spoken hooks.
Different words from his first spoken line. Test: does it confirm what the video gives, and open a question?

## 5. Comments (paste them in)
Triage first and give the counts: **questions** (answer; repeated ones = next video ideas, list them),
**corrections** (if right, thank plainly), **praise** (reply to a few with something specific), **bait** (don't reply).
Replies under 30 words, answer in the first sentence, warm teacher tone, British spelling, no promises of videos
he hasn't agreed to. Say which ONE comment to pin (the question most learners share) and why.

## 6. Weekly plan
Ask what's already filmed or half-edited. Shape: **one anchor** YouTube lesson, **one cheap one** (an IRL/phone
lesson like the coffee or walk videos, or a follow-up to the most-asked comment), **TikToks cut from the anchor**.
Hand back a table (day, platform, title, one-line promise, what exists) and the posting order, plus what to drop
if the week goes wrong. Don't assume a best day: ask for his Studio analytics.

## 7. Retention (`scripts/retention.py`)
Studio → video → Analytics → Engagement → audience retention → download. Then:
```bash
python3 .claude/skills/youtube-channel/scripts/retention.py retention.csv --duration 399 --transcript words.json
```
- **Hook leak** (lost in first 30 s; under ~25% is healthy) → fix the first 15 s of script, never the edit.
- **Cliffs** (steep single drops) → what was said there (with `--transcript`): an unsignposted topic change, a long setup.
- **Slide** (steady middle bleed) → pacing; cut, don't rewrite.
Name ONE biggest leak and one change. If hook and slide are healthy, the problem is packaging: go to section 1.
Feed what we learn into `notes/checks.md` so the next edit uses it.

## 8. Scripts
"Write my next video" → `references/scripts.md`. His opening line stays his; we give the on-screen text hook.

## 9. Ten titles and three thumbnails
- Titles: ten, each from a different formula in `references/title-formulas.md`, linted and ranked. Show the top two and the other eight.
- Thumbnails: make **three that differ in idea**, not colour (e.g. the mistake crossed out / Jason's reaction + 2 words / a question),
  from real frames of him, unretouched face, 1280x720 under 2 MB, readable at 320 px wide. Look at all three at 320 px before sending.
  He uploads them to YouTube's own thumbnail test, if his Studio offers it.

## 10. Whole-channel check
- With Claude in Chrome on his computer: `references/studio-in-chrome.md` (read only).
- Without it: he exports the retention files and we run
  `python3 .claude/skills/youtube-channel/scripts/channel_retention.py "Title=file.csv@399" ...`
- Read the last ten titles as one list, thumbnails at feed size, and upload rhythm. End with ONE fix, what already works, and what to
  leave alone for now. Never a list of twenty problems.
