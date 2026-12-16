# Brick Story — free starter skill

One sentence → a finished brick animation Short: toy-brick people with real brick joints, printed faces that talk,
built and rendered in Blender with code only. You get a widescreen film and a captioned vertical Short (9:16).
Rendered on your own computer. Free voices, sound made in code, no account, no API key, no AI video.

![demo](assets/demo.gif)

How to use: put this folder in your project's skills folder (Claude Code: `.claude/skills/brick-story-lite/`,
OpenCode / Antigravity: `.agents/skills/brick-story-lite/`), open the project in your AI tool and type:

> Use the brick story skill. Make a 20-second Short: a guy stuck on an island orders pizza, and it actually arrives.

Needs Blender 5+, ffmpeg and uv. The AI installs the rest. Comes with 4 characters, 12 props, 3 places, the basic
moves and one finished example story (`stories/castaway`).

Try the example yourself: `uv run tools/make.py stories/castaway --draft` (a quick small video, about 10 minutes
on a laptop) → `stories/castaway/out/castaway_draft_short.mp4`.

Want the full skill (13 characters, 35+ props, 11 detailed places, all the moves, more example films, updates)?
It's in my community: https://erikkos.com
