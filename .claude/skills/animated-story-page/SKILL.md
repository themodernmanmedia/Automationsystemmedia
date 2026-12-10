---
name: animated-story-page
description: Produce finished animated episodes (MP4, 9:16, ~2 min) for "Rook's Receipts" — an original Instagram/TikTok/Shorts page where Rook, a raven archivist, reveals who invented everyday habits — entirely inside Claude Code with the local Rook Studio (code-drawn characters, offline voices, lip-sync, captions, music, SFX, ffmpeg). Use when the user asks for a new episode, topic ideas, a script, a shot list, a render, a revision of an episode, or for "that animation page" format from docs/research/quiet-wolf-format-teardown.md. Never uses Higgsfield, vidIQ or any paid generation service.
---

# Animated story page: Rook's Receipts

A 90–150 s vertical (1080×1920, 30 fps) animated episode. Rook, a raven who
collects old ads, receipts and documents, answers "Who decided we do this?"
The format's mechanics come from `docs/research/quiet-wolf-format-teardown.md`;
the character, look, cast, voice and sign-off are our own. **Never use wolves,
pinstripe suits, sepia noir, the "herd/levers" vocabulary or any other identifying
element of @quietwolfzz.**

**Everything is made locally by Rook Studio (`studio/`).** Do **not** use
Higgsfield, vidIQ, or any other paid/remote image, video or voice generator for
this page, even if those tools are connected.

## Reference files
| File | Use it for |
|---|---|
| `references/character-bible.md` | Rook + cast, visual style, voice. Read before any script or scene. |
| `references/episode-template.md` | Beat sheet, timings, script + fact-sheet format. |
| `references/studio-guide.md` | **How to build `episode.json`**: scenes, actors, poses, expressions, props, overlays, camera, SFX, and how to add new scenes/characters. Read before step 4. |
| `references/topic-bank.md` | Topic leads and the scoring rule. |
| `references/qc-checklist.md` | Gate before anything is called finished. |

## Workflow
Stop for the user's approval at ★.

1. **Topic** — score it (topic bank). Output title, one-line thesis, pillar.
2. **Research & fact sheet** — 5–8 dated facts, each with a citable source;
   mark `verified` / `drop`. No source → no claim. Nothing fabricated.
3. ★ **Script** (`episode-template.md`) — show script + fact sheet, wait.
4. **Shot list → `episode.json`** (`studio-guide.md`). 20–30 shots; long
   narration shots use `camera.cuts` so the picture changes every ~3–4 s.
   Reuse existing scenes; if the topic needs new archive art, add a scene
   function to `studio/stage/scenes.js` (guide explains how).
5. **Audio** — `python3 studio/audio.py <ep>/episode.json <ep>/build`
   (voices, timeline, lip-sync, captions, music, SFX → `build/master.wav`).
6. **Look before rendering** —
   `node studio/render.cjs <ep>/build --stills --scale 0.5` and **Read
   `build/contact.png`**. Fix framing, overlaps, unreadable art, anything that
   looks wrong or reads as a different object; repeat until clean.
7. **Render** — `node studio/render.cjs <ep>/build --workers 3`
   (≈ 6–10 min for 2½ min of video) → `build/<id>.mp4`. Send it to the user.
8. **Packaging** — `post.md`: cover text (3–5 words), caption (3-line recap +
   "Sources in comments" + guide link + AI disclosure), 3–5 hashtags, pinned
   comment with sources.
9. **QC** — run `qc-checklist.md`, report pass/fail honestly.

First run on a new machine: `bash studio/setup.sh` (installs Kokoro TTS and
downloads the voice model to `~/.cache/rook-studio`; needs ffmpeg, node, the
preinstalled Playwright Chromium).

Episode files live in `content/rooks-receipts/<NN>-<slug>/`:
`factsheet.md`, `script.md`, `episode.json`, `post.md`; renders go to `build/`
(git-ignored — share the MP4, don't commit it).

## Non-negotiables
- Original characters only, on-model every shot.
- Every factual claim traceable to `factsheet.md`; on-screen documents show only
  sourced text or are clearly illustrative (no invented quotes or headlines
  presented as real).
- Real people appear only as generic silhouettes with a name label, never as
  likenesses.
- Disclose AI/synthetic voices in the caption.
