---
name: animated-story-page
description: Produce episodes for "Rook's Receipts", an original animated Instagram/TikTok/Shorts page where Rook, a raven archivist, reveals who invented everyday habits and why (consumer-history exposés and short fables). Use when the user asks for a new episode, topic ideas, a script, a storyboard, image/video generation prompts, voice lines, captions, or a full production pack for the raven page, or for "that animation page" format researched in docs/research/quiet-wolf-format-teardown.md.
---

# Animated story page: Rook's Receipts

A 90–150 second vertical (9:16) animated episode, posted 3–4×/week. Rook, a raven
who collects old ads, receipts and documents, answers "Who decided we do this?"
The format's mechanics come from the research in
`docs/research/quiet-wolf-format-teardown.md`; the character, look, cast, voice and
sign-off are our own. **Never use wolves, three-piece pinstripe suits, sepia-noir
styling, the "herd/levers" vocabulary or any other identifying element of
@quietwolfzz.**

## Reference files (read the ones the step needs)
| File | Use it for |
|---|---|
| `references/character-bible.md` | Rook + cast, visual style, voice. Read before any prompt, script or image. |
| `references/episode-template.md` | Beat sheet, timings, script format. Read before writing a script. |
| `references/prompt-library.md` | Image/video/voice prompt templates. Read before generating media. |
| `references/topic-bank.md` | Pre-vetted topics and the topic scoring rule. |
| `references/qc-checklist.md` | Gate before anything is called finished. |

## Workflow

Run the steps in order. Stop for the user's approval at the ★ gates; never spend
generation credits before gate ★2.

1. **Topic.** Pick from `topic-bank.md` or the user's idea. Score it (rule in the
   topic bank). Output: title, one-line thesis ("They didn't sell you X, they sold you Y"),
   pillar (Exposé or Fable).
2. **Research & fact sheet.** Exposés only. Find 5–8 dated facts, each with a
   citable source (official archive, peer-reviewed study, reputable newspaper,
   court/agency record). Mark each fact `verified` or `drop`. No source → no claim.
   Prefer "studies found no clear benefit" over invented certainty. This repo's
   rule applies: nothing fabricated.
3. ★1 **Script.** Follow `episode-template.md`: 230–320 spoken words, every line
   assigned to a speaker, timeline beats tied to fact-sheet rows. Show the user
   the script + fact sheet and wait for approval.
4. **Storyboard / shot list.** 26–34 shots, 3–5 s each. Per shot: #, time, speaker
   + line, framing, action, background, style mode (`present` or `archive`), SFX.
5. ★2 **Prompt pack + cost.** Using `prompt-library.md`, write one image prompt and
   one motion prompt per shot, plus the voice script per character. Estimate credits
   with the generation tool's own estimator before running anything. Show and wait.
6. **Generate.**
   - Character/location stills first (reuse the locked reference images every time).
   - Then image-to-video per shot (≤ 15 s per generation; 4–6 s is typical).
   - Voices per line (ElevenLabs, or the video tool's voiceover).
   - Tools available in this workspace: Higgsfield MCP (`generate_image`,
     `generate_video`, `estimate_*_cost`), vidIQ (`vidiq_image_generate`,
     `vidiq_generate_video`, `vidiq_voiceover_generate`, `vidiq_compose`). Load
     them with ToolSearch. Always quote first; never re-run a paid generation
     without the user asking.
7. **Edit spec.** Cut list in shot order, caption style, music bed, SFX cues,
   grain/texture overlay, end card. If assembling with `vidiq_compose`, pass the
   shots, voice and captions as specified.
8. **Packaging.** Cover text (3–5 words), caption (story recap in 3 short lines +
   "Sources in comments" + free guide link + AI/tool disclosure), 3–5 hashtags,
   pinned comment with the source list.
9. **QC.** Run `qc-checklist.md`. Report pass/fail per item honestly.

Save each episode's text deliverables under `content/rooks-receipts/<NN>-<slug>/`
(`factsheet.md`, `script.md`, `shotlist.md`, `prompts.md`, `post.md`).

## Non-negotiables
- Original character only; on-model every shot (see character bible).
- Every factual claim traceable to a source in `factsheet.md`.
- Disclose AI generation and any paid partnership in the caption.
- No real living private individuals; real companies only with sourced facts, no
  defamatory implication beyond what sources say.
