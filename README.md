# Motion Studio

Where Phillips English videos and motion graphics get made with Claude.

## Find things
| Folder | What's in it |
|---|---|
| `pipeline/` | The code from each Phillips English edit, and the Content Hub page |
| `notes/` | Corrections (`checks.md`), craft rules, old plans and research |
| `templates/` | 13 motion-graphics styles, each with a guide, prompt, preview and poster |
| `src/` and `public/` | Remotion pieces (including the Phillips English intro and sting) and the files they use |
| `scripts/` | Helper tools for sound, checks, 3D and colour |
| `luts/` | Colour grades |
| `.claude/skills/` | Claude's skills. Sources and licences: [`IMPORTED-SKILLS.md`](.claude/skills/IMPORTED-SKILLS.md) |
| `mia-motion-graphics/` | The skill that came with Mia's Motion Graphics Kit |
| `inputs/`, `references/`, `audio/`, `renders/` | Your own files. Empty on GitHub on purpose |

`CLAUDE.md` holds the working rules Claude follows in every chat.

## Your videos stay off GitHub
Footage, transcripts and finished videos are never stored here. Claude sends finished videos to you directly. The only
videos in this repository are the small style previews in `templates/`.

## Turn one lesson into TikToks
Put the lesson in `inputs/` and ask Claude to edit it. You get the YouTube version plus as many full-screen TikToks as
the lesson supports, with titles, descriptions, text hooks and captions. Your original is never changed.

## Getting started
```
npm ci
npm run dev
```
Whisper (for transcription) is rebuilt by the cloud environment's setup script, or by asking Claude.
