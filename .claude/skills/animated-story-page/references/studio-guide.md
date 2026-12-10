# Rook Studio guide — writing `episode.json`

Pipeline: `episode.json` → `audio.py` (voices, timing, lip-sync, captions, music,
SFX) → `render.cjs` (Chromium draws each frame from SVG, ffmpeg encodes) → MP4.
World coordinates: 1080 × 1920, origin top-left. Episode 01
(`content/rooks-receipts/01-breakfast/episode.json`) is the worked example.

## Top level
```json
{ "id": "02-slug", "title": "…", "file_no": "002", "fps": 30, "width": 1080, "height": 1920,
  "music": { "bpm": 96, "gain": 0.55, "drop_at": "S20", "resume_at": "S21" },
  "cast": { "rook": { "speed": 1.0 } },          // optional voice overrides
  "sets": { "kitchen": { … } },                   // reusable layouts
  "shots": [ … ] }
```

## Shot
| key | meaning |
|---|---|
| `id` | `S01`… |
| `set` | name in `sets` (copies bg, mode, actors, props). `act: {id: {...}}` overrides per actor; `hide: [ids]` drops actors. |
| `bg` | scene (below). `bgp` = scene params. |
| `mode` | `present` (full colour), `archive` (two-colour print + paper), `card` |
| `lines` | `[{who, text, vo?, caption?, delay?}]` spoken in order. `vo: true` = narration (no lip-sync). `caption: false` hides captions for that line. |
| `min` / `hold` | minimum seconds / extra seconds after the last line |
| `actors` | see Actors |
| `props` / `propsFront` | world-space props; `propsFront` draws over the table |
| `camera` | `{z:[from,to], f:[[x,y],[x,y]]}` eased over the shot; or `{cuts:[{at,z,f},…]}` for hard re-framings inside one shot (use for every narration shot > 5 s). `z` = zoom, `f` = point at screen centre. |
| `overlays` | screen-space graphics (below). Each takes `at` and optional `until`. |
| `sfx` | `[{at, name, gain?, dur?}]` |
| `transition` | `cut` (default), `wipe` (paper slides up — use entering/leaving archive), `fade` |
| `captions` | `false` = no captions on this shot |
| `capY` | caption baseline (default 1430; keep key text above ~1540 for platform UI) |

**Negative times** in keyframes, `at`, `until` count back from the shot's end
(e.g. `"drawer": [[0.2,0],[0.7,1],[-1.2,1],[-0.8,0]]`).

## Actors
```json
{ "id": "rook", "x": 915, "y": 1520, "s": 1.0, "facing": -1,
  "pose": [[0,"rest"],[0.35,"hold"]], "expr": "amused", "hold": [[0,null],[0.35,"card"]],
  "glasses": [[0,0],[0.25,1]], "look": [0.6, 0.1], "layer": "window", "enter": {"from":"left","dur":0.45} }
```
Any of `x, y, s, glasses` take numeric keyframes; `pose, expr, hold, facing, look` take step keyframes.
`facing` 1 = right, −1 = left. `y` = feet. Lip-sync, blinking, breathing and
talk-gestures are automatic.

| id | poses | expressions | hold |
|---|---|---|---|
| `rook` | rest hold cup point gesture explain shrug reach chin | neutral amused curious skeptical serious surprised warm | card cup page |
| `pip`, `marla`, `gus` (guinea pigs) | rest hold point wave up frantic hips sleepy | neutral happy frantic sleepy curious confused smug surprised sheepish | — |
| `honk` (goose, use `layer:"window"` in kitchen) | rest | neutral smug | — |

Typical sizes: Rook s 1.0 (≈600 px tall), pigs s 1.3–1.35. In the kitchen,
actors stand behind the table (table top ≈ y 1290); a good single close-up is
`z ≈ 1.9–2.1`, `f ≈ [actor x, 1220–1280]`.

## Scenes (`bg`)
| bg | params (`bgp`) | notes |
|---|---|---|
| `kitchen` | `table:false` | Bunsens' kitchen; window at x 610–980, y 360–880 (clips `layer:"window"` actors) |
| `cabinet` | `drawer` (0–1 kf), `pageIn` (0–1 kf), `label` | Rook's card catalogue — signature ending |
| `endcard` | `subject` | File card end slate |
| `arch_feast` | — | Victorian heavy breakfast |
| `arch_sanitarium` | — | Battle Creek Sanitarium + doctor silhouette |
| `arch_flakes` | — | top-down tray, roller makes flakes |
| `arch_factory` | `postAt` | 1906 factory, conveyor, second box slides in |
| `arch_magazine` | `view: cover|page`, `reveal` kf | magazine cover / page with typewriter quote (edit the quote text in scenes.js) |
| `arch_bacon` | — | 1920s office, falling sales chart, PR silhouette |
| `arch_survey` | — | grid of doctors ticking a box |
| `arch_newspaper` | — | spinning newspaper (illustrative headline) |
| `arch_pamphlet` | — | 1944 government pamphlet |

## Props
`box` (`flip` kf 0→1 turns it to the back), `bowl`. Add more in `PROPS`.

## Overlays
| type | fields |
|---|---|
| `stamp` | `text, x, y, w, size, rot` — big year stamp (pair with `sfx: stamp`) |
| `label` | `text, sub?, x, y, rot` — name tag (use for real people/places) |
| `factcard` | `title, rows:[[label, value, colour?]], foot, y` — data card |
| `flash` | white flash |

## SFX names
stamp thunk ding paper whoosh pop tap tick clink sizzle(dur) drawer flash.
`wipe` transitions add a whoosh automatically.

## Voices (Kokoro-82M, local)
rook `am_michael` · pip `af_sky` (pitched up) · marla `af_bella` · gus `am_puck` · honk `bf_isabella`.
Override per episode in `cast` (`voice, speed, pitch, gain`). Available voices:
see `studio/setup.sh`. Spell numbers as words in `text` when the exact reading matters.

## Adding a new archive scene
In `studio/stage/scenes.js` add to `ARCHIVE`:
```js
myscene(t, p = {}) { return stage(P => `…svg using P.c (ink), P.k (paper), P.d / P.ds (halftone)…`); },
```
It becomes `bg: "arch_myscene"`. `stage()` prints it twice (orange + teal,
offset) for the risograph look. Draw people with `figure(P, 'tophat'|'doctor'|'pr'|'docHead')`
or add a new silhouette type. Animate with `t` (seconds into the shot).
Check it with `--stills` before rendering.

## Adding a character
Write `function name(st) { return '<svg…>' }` in `characters.js` (origin = feet,
facing right, use `st.mouth`, `st.blink`, `st.t`), register it in `CHARACTERS`
and `CHAR_SEED`, add a voice in `audio.py` `CAST`, and add it to the character bible.

## Renders
- `--stills [--shots S01,S05] [--at 0.6] --scale 0.5` → `build/stills/*.png` + `build/contact.png` (always look at it)
- `--scale 0.5` → `build/draft.mp4` quick preview; full: `--workers 3`
- `--from F --to F` render a frame range
