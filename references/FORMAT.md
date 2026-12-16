# story.json fields
**Top:** `title` (text above the vertical version), `cast`, `shots`, optional `width` (1440) and `samples` (24).
**cast:** your names -> `{ "base": "boy" }`. Change colours by overriding what the preset in `engine/actors.py` (`WHO`) has (`top`, `legs`, `shoe`, `skin`, `hairc`). `"voice"` picks another voice. The 4 presets (boy girl dad chef) also work by their own name without being listed.

## Shot
| field | meaning |
|---|---|
| `set` | the place: `kitchen`, `beach`, `park`, `studio` |
| `camera` | `wide`, `medium`, `close`, `two`, `low`, or `{ "from": [x,y,z], "look": [x,y,z], "to": [x,y,z], "lens": 45, "blur": 0.4 }` |
| `on` | who the camera aims at, e.g. `["dad"]` (default: everyone) |
| `side` | camera from the side, degrees (-40 to 40) |
| `cast` | who is in the shot |
| `props` | `[{ "name": "cake", "at": [x,y,z], "turn": 0, "size": 1, "to": [x,y,z], "t": 0.5, "for": 1 }]` (`to` makes it move) |
| `lines` | `[{ "who": "dad", "text": "...", "wait": 0, "pause": 0.25, "audio": "file.wav" }]`. Someone not in `cast` is heard off-screen |
| `sounds` | `[{ "sound": "ding", "at": 0.5 }]`: step pop click thud crash ding doorbell |
| `start` / `end` | silent seconds before / after the lines |
| `seconds` | shortest length of the shot |

## Person in a shot
`at`: `[x]`, `[x,y]` or `[x,y,z]`. x: left is minus. Without y/z they stand in a good spot on the floor. A person is about 1.6 wide and 4.3 tall; keep two people at least 3.4 apart.
`turn`: 0 faces the camera, plus turns to the right of the picture, minus to the left.
`mood`: neutral happy worried angry shocked sleepy proud. `then` + `then_at` changes it during the shot. `eyes`: `[x,y]` from -1 to 1. `asleep`: true.
`hold`: a small prop in the hand (phone mug pizza cake).
`do`: `[{ "move": "wave", "at": 0.5, "for": 1, "plus": 0 }]`. `at` is seconds or `"line1"`, `"line2"` (when that line starts); `plus` shifts it.
- Moves: walk_in_left walk_in_right walk_to jump shrug wave point hold_up hold_down nod shake look_left look_right look_up look_down look_camera turn sit
- `walk_to`: `"arg": [x]` or `[x,y]`. `turn`: `"arg": degrees`.
- `sit`: on the floor. On a chair: put the `chair` prop at the same place and use `"arg": 0.12`.
