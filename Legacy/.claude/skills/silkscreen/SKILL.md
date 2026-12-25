---
name: silkscreen
description: House art style and asset pipeline for Patria - Cuban silkscreen (ICAIC / OSPAAAL) sprites, props and backgrounds. Use when drawing, generating, converting, recolouring, packing or baking any game art, when authoring SVG props or backdrops, or when running PMNGInk.
---

# Silkscreen

The art direction is Cuban screen print: ICAIC film posters and OSPAAAL political sheets,
1960s-70s. Every asset is a small number of flat spot inks laid over paper, with a black
key plate of hand-drawn line on top. Nothing is airbrushed, gradated or anti-aliased soft.

## The plates

Every asset separates into plates, exactly as a real screen print does.

| Plate | What it is | Where it comes from |
|---|---|---|
| Key | Black line and hatching | Fabio draws it for anything figurative; Claude authors SVG for a prop that is shapes |
| Spot | One flat colour region | Derived from the key by flood fill, or drawn |
| Paper | The stock underneath | Constant, or transparent for sprites |

Registration is deliberately imperfect: the spot plate sits 1-2px off the key. That offset
is the single strongest signal of the style. Never align them perfectly.

## The inks

Locked. Do not introduce colours outside this set without saying so explicitly.

    rojo      #B32F26
    turquesa  #16706A
    ocre      #B8811C
    negro     #14110E
    papel     #EFE7D6

Three inks maximum per asset, four counting the key. A chapter may lean on one spot ink as
its signature - the Presidio is turquesa and negro only; the Straits is turquesa and papel.

## Rules

- Silhouette first. If it does not read as a black shape at 32px tall, redraw it.
- Hard edges everywhere. No anti-aliasing on the key plate, no dithering on the spot plate.
- No gradients. Depth comes from hatching density on the key plate, never from tint.
- Flat lighting. There is no light source; there is a printing press.
- Type, when it appears, is heavy grotesque, set tight, usually uppercase.
- Grain belongs to the paper, not the ink. Apply it last, over everything.

## Which register

- **Environments and props** - ICAIC, Azcuy end: one dominant image on a flat ground.
- **Bosses and title cards** - OSPAAAL: blunter, one silhouette, minimal type.
- **UI and HUD** - Munoz Bachs: lighter, more playful line, smaller marks.

## Claude's part

Claude cannot draw raster art. It does not attempt to generate sprites, and does not
suggest image models for character frames.

What Claude does:

- **Authors SVG** for flat geometric assets - terrain silhouettes, seawall, railings,
  palms, buildings, rays, stars, backdrop compositions, title plates. These are shapes,
  not drawings, and belong in this style. Source lives in `art/props` with `art/props.json`
  beside it; see "Drawing a prop that has no texture" below for the rules that actually bite.
- **Runs and extends PMNGInk**, the pipeline below.
- **Keeps the level JSON honest** - after any sheet changes, `SheetSize` and `FrameSize`
  for that sprite must match the file. `pack` and `bake` do this; verify it happened.

## Pipeline - PMNGInk

Tool project in the solution, alongside PMNGBishop. Run from the repo root:

    dotnet run --project PMNGInk -- <command> [args]

| Command | Purpose |
|---|---|
| `props [sheet]` | Redraws every prop in art/props.json into Content/images. The usual one |
| `drawings [sheet]` | Cuts every scan in art/drawings.json out of its paper into Content/images: soft pen edge in one ink, stray marks dropped, listed Bodies filled. For a drawing used as it is |
| `svg <in> <out>` | SVG to a key plate on its own, when a prop is not wanted in the sheet |
| `ink <in> <out>` | Phone scan to a clean key plate: threshold to negro, alpha keyed, hatching kept |
| `plate <key> <out>` | Key plate to interior silhouette mask, by flood fill from the border |
| `press <key> <out>` | Composite paper + offset spot ink + key + grain into a finished frame |
| `swap <in> <out>` | Recolour one ink to another across a frame or a whole sheet |
| `pack <dir> <out>` | Frames to a uniform N x M grid, and update the level JSON |
| `bake <rigdir> <out>` | Pose a cut-out rig into **ragged rows**, one action per row |

**Uniform vs ragged.** Simple actors run on the base `Sprite.Update`, which walks a
uniform grid - use `pack`. The player and the evolved foes run on a `SpriteSheetState`
table with a **different cell width per row** (`frameSize.X` is reassigned on every
state change), so `bake` measures each clip's own width from the art and packs rows
ragged. Never feed a uniform sheet to a table-driven sprite; every row but one reads
at the wrong offset.

`bake` writes `<sheet>.anim.json` beside the sheet - State, FrameWidth, FrameLength and
Loop per row - because those numbers are currently retyped by hand into
`UserControlledSprite` and `EvolvedAutomatedSprite` and drift the moment a clip gains a
pose. `--csharp` prints the same table as a `sheetStatesInfo` literal to paste.
`newrig` scaffolds clips in the row order and loop flags the player's switch expects.

Typical run for one character:

    dotnet run --project PMNGInk -- ink   scans/marti_torso.jpg  parts/torso.png
    dotnet run --project PMNGInk -- bake  rigs/marti  ../Content/Images/SS_MARTI.png \
        --frame 470x160 --cols 9 --json ../Content/Levels/L3.json --sprite SS_MARTI

## Animation is cut-out, baked

Characters are drawn once as parts, not once per frame. A character is ~10 files - head,
torso, coat front, coat tail, upper and fore arm each side, thigh and shin each side -
plus a `rig.json` naming pivots and keyframes.

`bake` renders the poses to an ordinary sprite sheet. **The engine never learns what a
bone is**; it keeps reading a grid of frames exactly as it does today. Retiming an
animation costs no redraws.

Draw parts overlapping generously at the joints. Cut-out reads as papery when the seams
show, and a flat style has no shading to hide them.

## Drawing a prop that has no texture

Reference sheets live outside the repo, in `temp images/ICAIC imgs`. What they actually show,
and what a prop has to reproduce to sit next to them:

- **Everything is outlined.** There is a black key line around every shape, and its weight
  varies - heavy on a silhouette, fine on interior detail. A shape with no outline reads as a
  different picture, not as the same picture simplified.
- **The ground is a colour, not always paper.** Bachs prints figures on a black field, OSPAAAL
  on flat blue or orange. A prop is a cut-out over the world, so its ground is transparent -
  but a backdrop should pick a ground ink and commit to it.
- **Interior line is hatching, not shading.** Parallel strokes at varying density. Never a tint,
  never a second lighter version of the same ink.
- **Type is outlined and filled with the paper**, drawn as a shape rather than set.

### The prop sheet

`art/props.json` names every flat prop, its SVG and its ink; `art/props/*.svg` is the drawing.
Both are text and both are committed. **The PNG in `Content/images` is build output.** One
command rebuilds the lot, and nothing intermediate is written to disk:

    dotnet run --project PMNGInk -- props                 # all of them
    dotnet run --project PMNGInk -- props --only PR002ARC # one

Adding a prop is: draw the SVG, add four lines to the sheet, run `props`, register it in
`Content/Content.mgcb` beside the other images, and name it as a `TextureName` in the level.

### Authoring the SVG

Straight lines only - `rect`, `line`, `polygon`, `polyline`, and `path` with `M L H V Z`.
A curve command is refused rather than dropped, because a shape that quietly loses half its
outline is far worse to find than one that will not render. This style has no curves anyway,
only segments, the way a cut screen does.

Four things that will waste an hour if they are not known up front:

- **The outline must close.** The spot plate is derived by flooding in from the border, so
  whatever the flood cannot reach is what gets ink. An open outline bleeds and the prop comes
  back empty.
- **Never press a prop in `negro`.** The spot plate is then the same colour as the key and
  swallows every line inside it; the prop comes back as a black slab. Ink it, and let the key
  read on top.
- **Draw at the size it is used**, and set `Scale: 1` in the level. The renderer supersamples
  four times and thresholds back to ink-or-nothing, so the edge stays hard; scaling in the
  engine instead gives it back the soft fringe.
- **Give it a `viewBox`.** That is the output size unless the sheet overrides it.

Name props `PRnnnNAME`, which is what the level file will call the texture.

## Reuse before drawing

Before asking for a new drawing, check these in order:

1. **Palette swap.** Same key plate, different spot ink, different actor. `swap` does it.
2. **Silhouette variant.** Same rig, one part replaced - a different head, a rifle instead
   of a machete.
3. **Scale and flip.** A larger, darker version of a walker reads as a different enemy.

Only when all three fail is a new set of parts justified. The cast is 15-20 actors and
should cost 5-6 drawn sets.
