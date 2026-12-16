---
name: brick-story-lite
description: (Free starter version) One sentence to a finished brick animation Short - toy-brick people with real brick joints, talking faces, 4 ready characters, 12 props, 3 detailed places, free voices, sound, and both a widescreen film and a captioned vertical Short. Built and rendered in Blender on your own computer with code only, no AI video, no API key. Use when someone wants a brick animation, a toy-brick skit, a "movie scene but it's 2026" Short, or says "use the brick story skill".
---

# Brick Story (free starter): one sentence -> a finished brick film

This is the free starter version. The full skill (13 characters, 35+ props, 11 detailed places, all the moves
including runs, falls and lost heads, more example films, updates) is in the AI Creator Engine community:
https://erikkos.com

The person gives an idea ("a guy stuck on an island orders pizza"). You write `stories/<name>/story.json`, run one
command, look at the picture sheet, fix, render, hand over the video. Run everything from this folder. Don't ask
questions unless the request is empty: pick and go. The person never has to type a command or place anything in
Blender; you do it.

## Setup (first time only, you do it)
Needs **Blender 5+** (free, blender.org), **ffmpeg** and **uv**. Mac: `brew install ffmpeg uv` and
`brew install --cask blender`. Windows: `winget install ffmpeg astral-sh.uv BlenderFoundation.Blender`. Ask before
installing. Blender not found? Set `BLENDER=/path/to/blender`. Tested on a Mac with an M1 chip; Windows is written
for but not tested yet.
Test: `uv run tools/make.py stories/castaway --draft` -> `stories/castaway/out/castaway_draft_short.mp4`.

## 1. Write the story (10-30 seconds, 4-8 shots)
- One situation everybody knows, one modern thing that ruins it. "Stuck on an island, but the pizza app works."
- **The joke must need no explaining.** If a 10-year-old has to ask, pick another.
- Shot 1 shows where we are and what's wrong. Each line under 10 words. One new thing per shot. End on the funniest
  picture, not on an explanation.
- Every line names something you can SHOW with the props and places below.
- Own characters only: no film characters' names or faces. Call it a "brick animation" in titles; toy-brick brand
  names are trademarks, so no brand names or logos.

## 2. Pick from the library (look at the pictures)
- **People** (`catalog/characters.jpg`): boy girl dad chef
- **Props** (`catalog/props.jpg`): table chair plant laptop phone mug pizza cake rock bush tree palm
- **Places** (`catalog/places.jpg`): kitchen beach park (+ `studio`, a plain grey backdrop)
- **Moves** (`catalog/moves.jpg`): walk_in_left walk_in_right walk_to jump shrug wave point hold_up hold_down nod
  shake look_left look_right look_up look_down look_camera turn sit

Something missing? Add it: one small function in `engine/library.py` plus its name in `PROPS` or `SETS`. Copy the
style of the ones there (everything is built from bricks, plates, rods and boxes in code). If the story needs a place
you don't have, rewrite it so it happens in the kitchen, on the beach or in the park.

## 3. story.json
Full field list: `references/FORMAT.md`. Copy `stories/castaway/story.json` and change it. A shot:
```json
{ "set": "kitchen", "camera": "medium",
  "cast": { "dad": { "at": [0], "mood": "happy", "hold": "mug", "do": [ { "move": "jump", "at": "line1" } ] } },
  "lines": [ { "who": "dad", "text": "Who ate my pizza?" } ] }
```
The shot is as long as its lines. Mouths, blinking and small talking gestures are automatic.

## 4. Make it (in this order)
```bash
uv run tools/make.py stories/<name> --sheet
uv run tools/make.py stories/<name> --draft
uv run tools/make.py stories/<name>
```
1. `--sheet`: one picture per shot, a few minutes. Open `out/sheet.jpg` and look at EVERY picture: faces visible,
   nobody cut off, nothing inside anything, the joke's object on screen. Fix and repeat.
2. `--draft`: a small quick video (every second frame, 480 wide) to check timing and the joke. Show it to the person.
3. Full render, in the background. It prints the minutes left; a 15-second film takes about 1-2 hours on an M1,
   faster on a gaming PC. Stopped? Same command continues. Only changed shots render again.

Blender is started fresh for every 12 frames on purpose: long Blender runs leak memory and can freeze a 16 GB
computer. Run one render at a time.

Results: `out/<name>.mp4` (widescreen) and `out/<name>_short.mp4` (vertical 1080x1920: title on top, film in the
middle, captions under it). Draft: `out/<name>_draft.mp4` and `out/<name>_draft_short.mp4`.

## 5. Check before handing over
Pull a frame every half second (`ffmpeg -i out/<name>_short.mp4 -vf fps=2 frames/%03d.png`) and look at them.
Hands, props and hair must not go through each other; held props sit in the hand, nothing floats. Check the sound
with ffmpeg (`ffprobe`, `-af volumedetect`), not by playing it. Say what you fixed and what is still not perfect.

## Voices
Free by default (Microsoft Edge voices through `edge-tts`, needs internet): every character has its own. Change one
with `"voice": "en-GB-RyanNeural"` in `cast` (list: `uvx edge-tts --list-voices`). Better acting: the person records a
line and you add `"audio": "line1.wav"` to it (file next to story.json); the mouth follows the recording.
