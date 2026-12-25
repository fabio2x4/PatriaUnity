---
name: inkcolor
description: Colour one of Fabio's pen drawings part by part (a palm's trunk black and grey, its fronds in his majagua's turquesa with some strokes ochre-yellow) while every pixel's alpha, the picture's size and his strokes stay exactly as they were. Use when he asks to give colour to his drawings or their ink, to colour a part of a drawing differently, or to replace a grey/washed copy of his drawing with a coloured one. Tool: tools/drawings/inkcolor.py.
---

# Ink colouring

His drawings are cut by round 6 (see the ballpen skill, "His scans: round 6"): pen negro, papel inside the solid body, the
fronds and hair pen alone with their coverage as alpha. This skill colours that print **by part**, never the whole picture
one way, and changes nothing else:

- **Alpha byte for byte, size the same.** The tool asserts it on every picture it writes. Only RGB changes.
- **His strokes kept.** Each pixel is read as ink `k` over paper `1-k` (along negro..papel); the coloured pixel is the part's
  ink colour over the part's paper colour by the same `k`. Stroke weight, soft edges and hatching come through untouched.
- **Tone from density.** A part's `ink` ramp runs from faint strokes (0) to dense ones (1), read 60% from the stroke density
  round the pixel and 40% from the pixel itself, so a frond's thick middle goes dark and its tips go light.
- **Variation in patches or lines.** An `alt` ramp is mixed in by a field. The default field is soft noise blots, the part's lower
  side, its outer edge (patches, never bands). Field `kind: 'lines'` puts the alt colour on single strokes instead: sparse noise
  smeared along each spot's stroke direction (structure tensor, line-integral convolution), so some lines turn yellow and the
  rest stay. The palm fronds use it since 2026-12-06: Fabio wanted "a darker green like this one" (BP888MAJAGUA's turquesa
  #167069) "and some lines in yellow" (its flowers' ochre). Lines, not blots: the blot version was the first try he did not see.
- **Keep his structure in black.** Never colour all of a part's ink. A part's `keep` (length, at, gain) finds the long heavy
  strokes, a frond's rib out of the stem and the crown they leave from, and leaves them in his NEGRO over everything else
  (Fabio, 2026-12-06: "it cannot be just green and yellow for all the foliage... leave some structure in the drawing with black
  original ink"). The palms keep about a fifth of their ink black (at 0.88, length 26).

## Run

    py tools/drawings/inkcolor.py [--game] [name ...]

Writes `cutouts/color/<name>.png` and `cutouts/color/preview_<name>.png` (his print over the coloured one, on the game's
grounds) beside his scans; `--game` also writes `Content/Images/<name>.png`. A new texture needs its block in
`Content/Content.mgcb` (copy the source texture's: mipmaps and premultiplied alpha on). Look at the preview before placing.

## Adding a drawing

1. A row in `COLORINGS`: the new texture name (English, `<Source>Color`), `source` (a texture name in Content/Images or
   a path to any PNG of his in the round 6 print), how it is parted, a palette per part, a `seed`.
2. Parts, one of:
   - `parts='auto'`: `body` is the solid body round 6 laid (a palm's trunk found by round 6's own `trunk()`, its foot
     sought above loose ground strokes; `crowned=False` takes all the solid, for a stump or the wood head); `rest` is the pen-only rest.
   - `mask='path.png'` with `keys={'#FF0000': 'part'}`: a mask he or I paint at any size, one flat colour a part; unpainted is `rest`.
   - `boxes=[('part', (x0, y0, x1, y1)), ...]` as fractions, later boxes over earlier ones; the rest is `rest`.
   Parts meet over `SEAM` px, blended, so no seam line shows.
3. A palette in `PALETTES`: `ink` stops `(t, '#RRGGBB')`, optional `paper` (None keeps papel), optional `alt` with its
   `field` (`noise`, `blots` = noise grid size, `down`, `out`, `at` = threshold, `gain`).

## In the game

- The coloured palms are `Palm02Color`-`Palm06Color`, the near layer palms in L13 La Habana and L14 Quinta de los
  Molinos (2026-12-06, his ask: they had been washed grey by `Fade` 0.35 / 0.3; now `Fade` 0.1).
- The uncoloured originals stay; going back is a `TextureName` change in the level script.
- Keep a chapter's palette in mind: colour lifts a drawing forward, so a coloured one belongs in front or at his plane,
  not in the far rows meant to read as one ink.
