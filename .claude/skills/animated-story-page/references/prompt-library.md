# Prompt library

Always attach the locked reference images (Rook sheet, Bunsen sheet, location
sheets) to every generation. If a face drifts, fix the reference, not the prompt.

## Style suffix (append to every image prompt)
`1960s mid-century modern flat illustration, geometric simplified shapes, risograph print texture with slight colour misregistration and paper grain, limited palette of teal, burnt orange, mustard, cream and ink black, flat bright lighting, vertical 9:16, no text`

Archive mode replaces the palette with: `two-colour risograph, teal and orange on cream paper, halftone dots, vintage advertisement layout`.

## Reference sheet (generate once, then lock)
`Character turnaround sheet of Rook, an anthropomorphic common raven, glossy blue-black feathers with teal sheen, small white feather tuft on top of his head, warm amber-gold eyes, curved black beak, wearing a mustard-yellow cardigan over a cream collared shirt and narrow teal knit tie, round brass reading glasses pushed up on his head, front view, three-quarter view, side view, back view, plus 6 expressions (curious, amused, skeptical, surprised, serious, warm smile), plain cream background, [style suffix]`

`Character sheet of the Bunsens, an anthropomorphic guinea-pig family: Pip (child, ginger and white fur, striped t-shirt), Marla (mother, tan fur, polka-dot dress, coupon binder), Gus (father, brown fur, short-sleeve shirt and tie), front and three-quarter views, [style suffix]`

## Shot image template
`[Framing: close-up / medium / wide / over-the-shoulder] of [character + exact outfit tokens] [action] in [location], [mood via colour], [style suffix]`

## Motion (image-to-video) template
`[Subtle, specific motion: head tilt, blink, wing gesture, card slide], camera [slow push-in / pan left / static], 4–6 seconds, keep character on-model, keep flat illustration style, no morphing, no new characters`
Keep motion small; dialogue close-ups need lip-sync, wide shots carry VO only.

## Voice directions
- Rook: "warm, mid-low, unhurried, lightly amused, short pause before the reveal."
- Pip: "bright, fast, curious child." Marla: "cheerful, quick." Gus: "confident, slightly pompous." Madame Honk: "loud, theatrical."

## Music & SFX
Music bed: light 60s jazz-library feel (vibraphone, upright bass, brushed drums), low under VO; drop to a single held note before the thesis. SFX on every action: paper shuffle, stamp *thunk* on each year, cash-register ding, typewriter, drawer slide.
