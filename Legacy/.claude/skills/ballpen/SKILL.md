---
name: ballpen
description: Fabio's own black-ballpoint drawing style with a hint of biomechanics, and the tool that draws in it (tools/ballpen). The default for building any new terrain, ground pieces, treads, grass lips, rocks, props or other drawn art for Patria - use it instead of silkscreen whenever terrain or props are asked for. Silkscreen stays as it was, for when Fabio asks for it by name and for PMNGInk's sprite steps (bake, pack, swap).
---

# Ballpen

The art is drawn the way Fabio draws: one black ballpoint on paper, tone built from strokes,
and somewhere in each organic thing a small piece of machine grown into it. His sheets are the
reference, and the tool reproduces their marks:

    C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\                 the 2026 sheets
    C:\Users\Fabio\OneDrive\SHARED LOOT\My Drawings Vol.2\existing ones\   the 2021 ones

Silkscreen is not replaced, only set aside. Its skill, PMNGInk and every `PR` texture are untouched,
so going back is a `TextureName` change in the level.

## What his drawings do

Read from the sheets, not invented. Check them again before a new kind of subject.

- **One pen, tone from density.** No wash, no grey ink. Light areas are paper; mid tones are one
  pass of short parallel strokes; dark is a second pass crossing it; the darkest is a third, or a
  scribble. The fish and the stump show the whole range.
- **Hatching follows the form.** Strokes run across a trunk, along a fin, round a ball. Their
  direction drifts in patches, the way a hand turns; they are never ruled.
- **The contour is firm and uneven.** Drawn in pieces, retraced here and there, heavier on the side
  away from the light. Light comes from the upper left.
- **The paper is the highlight.** A lit stripe down a tube, the cap of a ball, the face of a stump.
- **Shadow is scribbled.** Under a stone, the foot of a trunk, hair - dense loops, not lines.
- **The card can be coloured.** The head is on orange card, the guitar on green. The ink is the
  same black; only the paper changes. Here that is `Paper`: papel, or ocre for earth.

### The flower sheet's manner - the default for new drawings

On 2026-10-28 Fabio asked for more of `Document_2026-10-24_232928.jpg` (the skull-bird on a stalk of
leaves, `cutouts/flower_machine.png`) in everything the tool draws: "pipes with lines, the shades and
shadows". Read at full size, it does four things the older marks did not, and new drawings use them:

- **Strokes run along the form**, long, fine and close, as down each leaf, not at one fixed angle.
  `form` with `Along` (a spine), or `lengthwise` inside the ops.
- **A round thing is shaded round**: paper in a stripe on the lit side, the core shadow past the
  middle, a little light bounced back at the far edge, the contour heavy on the shadow side.
- **Pipes are dense grooves**: dark across the shadow side, thinning to paper ridges in the lit
  stripe. `tube` with `Style: "groove"`.
- **Shadows are cast**: dark where one part lies over another, gone a short way off. The `shadow` op,
  under every cornice, eave, leaf over leaf, column on a wall.

The older ops are unchanged and rebuild byte for byte; only drawings that ask for these get them.
Buildings use the same marks (see **Buildings** below): tiles are rows of grooved pipes, columns and
drainpipes are pipes, a round window is a ribbed eye.

### The biomechanics, as a hint

The subject stays natural - a real palm, a real stone, a real dorado. Into it, one or two
mechanical pieces, drawn in the same pen and shaded the same way, so they read as grown rather than
attached. Never so many that the thing becomes a machine.

| Piece | Where he draws it | Op |
|---|---|---|
| Ribbed conduit - C-shaped ribs, firm on the shadow side, fading before the lit one | every branch of the tree; the head's hoses; the plant's stem | `tube` |
| Collar - a dark band round a trunk or hose | the palm trunk's two bands | `tube` `Bands` |
| Riveted plate - a section with a row of dots | the palm trunk between its bands; the head's skull plate | `tube` `Plate`, `rivets` |
| Socket - ring, inner ring, dark pupil | the three in the tree's fork; the eye on the plant | `port` |
| Ball-tipped pin | the chip's leads | `tube` with `Cap: ball` |
| Track - two rails, rungs, rivets down the middle | the palm roots turning into a chain under the sand | `track` |
| Frayed end - a cut hose coming apart into fibres | the head's conduits; the tree's tips | `tube` `Cap: fray` |

### Ballpen 2: the biomech manner (2026-12-15)

When he wants a picture drawn "more aggressively" - more shadow, more pattern, more iron grown into
it - the drawing's JSON carries `"Manner": "biomech"`. It is a set of defaults, like `Heavy`, that
the drawing's own values still override: forms and hatches go from near white to near black in
three passes with a firm rim, outlines are wider and shaded, tubes are grooved, and every `shadow`
reaches further. `tools/ballpen/biomech.py` adds the ops it wants:

| Op | What it draws |
|---|---|
| `nut` | a hex nut with faceted strokes, a washer under it and a crescent of shadow (`At`, `R`) |
| `bolts` | a row of nuts or rivets along a line |
| `flange` | a ribbed collar where a pipe meets a face |
| `conduit` | a sagging grooved pipe with its cast shadow, `Ends` socket / flange / none (`Start`, `End`, `Width`, `Sag`) |
| `bracket` | an iron corner, two arms, two nuts and a rivet (`Corner`, `Arm`, `Size`) |
| `strap` | an iron band across a part, riveted |
| `vertebrae` | a spine of stacked rings, for cables and grown joints |

Draw it at twice its size and `Print` it down (`redraw.enlarged(op, 2)` scales an op): at one to
one the hatching closes into black on a small prop.

**Asking for a redraw.** He names the place, not the file:

    py tools/ballpen/redraw.py L1 12834                       # what is there, its file lines, its drawn box
    py tools/ballpen/redraw.py L1 12834 --draw --preview DIR  # draw a ballpen 2 version beside it
    py tools/ballpen/redraw.py L1 12834 --draw --swap         # and put it in the level JSON and its builder

It finds the nearest placed picture (props before terrain and backdrops), draws a new numbered
drawing of the same size whose drawn box matches the old one (so the body, its box and its contacts
stay), and `--swap` refuses if the size or the box differ. `--kind crate` uses the crate recipe;
any other silhouette gets straps, nuts and a conduit over its own outline. Ask: "redraw the crate at
L1 12834 in ballpen 2", "give the hedge at L1 3420 more detail". A redraw goes on that one asset,
never on the shared recipe, unless he asks.

## Claude's part

Claude still does not draw raster by hand or use image models. It **composes** drawings out of the
ops below - shapes, lines and parameters in a JSON file - and the tool lays the strokes. His own
scanned drawings stay the premium art and go through `tools/drawings/` (below); this
tool is for what he has not drawn: terrain, stones, small props, the machine in the earth.

## His scans: round 6, the way to cut them

Approved 2026-11-19 ("round 6 looks great. Perfect"). For every scan of his, new or redone:

- **Only the outside is clear.** Paper reachable from the frame once the pen is closed by a round pen
  (r 3 game px) is transparent; the outside then creeps back 8px between strokes, never across one,
  so leaf tips do not get paper teeth. Bare-paper pockets that are really sky (under a drooping frond,
  between two trunks, inside a wheel) are cleared by area and box (`sky`) or by a point (`holes`).
- **Solid where it is a body, see-through where it is complex.** A body (a trunk, a stump, a fish, a
  tree's branches) keeps its paper, opaque. Where the drawing breaks into many thin lines (a palm's
  leaves) only the pen shows, its coverage as alpha, so the thin lines stay light. For a palm the
  trunk is found by following round 5's inside up from the ground row by row while it stays a band
  of steady width; a row wider than 1.5x+6 the trunk below is the crown. The solid fades out over 6
  rows under the crown.
- **Two prints**, both kept: papel (pen negro, paper papel: his pick for the game, "the more yellowish")
  and natural (the scan's own pen and paper, the right one for a drawing on wood).
- **Sizes:** his full size, plus a copy at 1.5x the game height in the cut-outs folder. The game
  texture keeps the size it has: the game renders into a fixed 1366x768 target, so more pixels are
  thrown away, and every placement's `Scale` would move. A new cut of an old texture is laid on the
  old one's foot (`aligned()`), so no placement moves either.
- **Look before swapping:** previews over the game's grounds, then build and shoot it in the level.

    py tools/drawings/round5.py [name]           # round 5: the outside-only cut, every drawing (rows, FILL settings)
    py tools/drawings/round6.py [--game] [name]  # round 6 over it: trunk solid, leaves see-through; --game swaps in

Add a new scan as a row in `round5.py` (`NEW`: crop, scale, game height, ruled lines, clears) and a
`FILL` row if it needs one; add its texture to `CROWNED` or `WHOLE` in `round6.py`. Faint lines that
the dirt filter drops (Tree01's tips) take a `FAINT` boost. `ink_cutouts.py` and `natural_cutouts.py`
skip what `ROUND6` lists, so they never overwrite these textures.

## His drawings, animated

Fabio, 2026-11-21, after his orange head became L1's head mill: "save all of this for future animations
coming from one of my drawings". Nothing is drawn: every frame is his pen and paper, moved.

    py tools/drawings/headmill.py      # the example: the head mill, L1 (l1_mill.py)
    py tools/drawings/woodhead.py      # a jaw and smoke only: the wood head, L5 (l5.py head())

`tools/drawings/animate.py` is the tool; a drawing gets its own script beside it (`headmill.py`):

- **Look first.** `py tools/drawings/animate.py grid <scan> x0 y0 x1 y1 step out.png [zoom] [dark]` crops his
  scan with his pixel coordinates ruled on it (`dark`: the pen's darkness against the card); name every
  part in his full-size pixels before writing a line.
- **Patches** are rectangles of the drawing baked as frames. Each frame bends the whole drawing with
  smooth warps - `turn` about a pivot, `slide`, `squeeze` along an axis (a coil pumping), `swell` about a
  centre - each weighted by a soft mask (`mask`: polygons and circles, feathered; `radial` for a sway
  that leaves the roots still), so nothing tears and the patch's edge, where no warp reaches, meets the
  still drawing exactly. The base is the drawing with each patch's rectangle cleared. Rectangles sit on a
  `snap` grid whose game size is whole, and every frame is shrunk whole and then cut, so no edge seams.
  A `Loop` patch runs on its own clock (`Period`, faster by `Busy` while the machine works); a `Jaw`
  patch is set 0..1 by the machine. Patches never overlap; motions that share a region go in one patch,
  each a whole number of cycles in its period. 10-16 frames, cross-faded by the game.
- **Parts** are lifted out whole (a creature, its legs, a ball) and moved by the game as a rig, each at
  its own `scale` (a creature smaller than the head it walks into). Lift a creature off coloured card
  with its body solid where the pen closes it and the rest as pen only, the pen's colour forced on its
  edges so no card fringes it. Legs are cut as polygons with a hip each; the game swings them, and draws
  them again darker behind for the far side.
- **Keep his colour.** The head keeps its orange card: the natural print of his scan, not round 6's papel. A chapter's mood (its
  `Saturation`) greys a saturated card in the game; lift it over the machine (`night_moods()` in l1.py) rather than repaint the art.
- **Hair and fronds see-through.** Where the drawing breaks into many hoses or strands, cut it as round 6 cuts leaves: pen as alpha,
  each hose closed across between its ribs, the card between them clear (`hair()` in headmill.py). Change only the alpha, and hash
  every other output before and after, so the motion he approved is untouched.
- **The game** plays it as a `Machine` creature (`<prefix>Base` as TextureName; `<prefix>.machine.json`
  beside the images: patches, parts, the walkers' road, the mouth's road, the chew's timings, `Front`
  pictures such as a plinth). Its balls are pushables named `<Id> ball 1..Count`, stowed hidden in it
  until it lets them out. Drawn at depth 1 behind him, never solid.
- **A machine without walkers** (`woodhead.py`, L5's wood head, 2026-11-22): leave out `Walker`, `Mouth` and `Chew`; a `Breath`
  (seconds shut, opening, open, closing) drives the jaw, and `Smoke` (an emitter's fields, `At` in game pixels) is let out only while
  the jaw is over 0.6. The creature's `Depth` under 1 slides it as a depth prop, its smoke with it. A mouth seen from the front opens by
  stretching his own dark slit between the lips (the lower lip dropping, the chin pressed into its last rows), not by a turn.
- **A creature that moves about, as layered sheets** (`beecat.py`, the bee-cat, 2026-11-22): whole frames at the size he asked for
  (cells 500-1000 px, his "don't import it low res"; drawn at Scale 0.5, a whole mip level), one sheet per layer at the same cell, each on
  its own clock: `BeeCatBody` (legs dangling, 12 frames) under `BeeCatWings` (8 frames, each smeared over its slice of the stroke).
  Pieces are lifted as layers rather than warped in place: a lifted piece's soft edge is left in the layer under it too, so no seam opens
  when it moves, and a piece turned about its hip/hinge bends by radius (still near the root, whole at the tips). Wings beat down from
  his pose over the body only, so nothing they hid is ever uncovered. `<prefix>.sheet.json` holds the cell, layers, clocks' rates (hover,
  dash) and points (Centre, Mouth, Sting, Body box); the game's `BeeCat` creature reads it. TextureName names a real picture (`BeeCatBody`):
  the level preloads every TextureName.
- **A drawing held at one end, struggling** (`fish.py`, his fish trunk in L21, 2026-11-30): no baked body frames. The game's `Hooked`
  creature draws the picture in strips of 2 game rows along a spine (`<prefix>.hooked.json`: Spine x per strip, Grip, Struggle tuning),
  each strip arched (turn), flexed toward/away (rows foreshortened) and rolled (narrowed, a little darker), the three as waves from the
  grip out on springs, in bursts and rests (sooner while he is near). A `Band` of rows (the side fin) is swapped for baked frames, made
  by animate.py's turn/squeeze over full-width rows. Loose faint sketch strokes are left out (`KEEP_SKETCH`): bent, they read as ghosts.
- **A plant in the wind** (`tree.py`, `flower.py`, 2026-11-30): a `Machine` with one `Loop` patch and nothing else. The patch is all but
  the foot; a turn about the fork (or the foot) weighted by `radial` and eased to nothing above the patch's bottom row, the tips lagging
  (phase by radius) and fluttering at twice the rate, left and right limbs out of step; stalks and necks turned on their own masks. The
  round5 `<name>_<height>.png` cuts are already at game size: bake them at scale 1, density 1, never shrunk (his ask).
- **A swimmer** (`dorado.py`, 2026-11-30, his "move like swimming"): layered sheets as the bee-cat's; the Body is one tail beat (a wave
  from behind the head growing to the tail, each cross-section turned with the spine, the tail fin foreshortened at either end of its
  sweep, the pectoral fanning in place), the pelvic fin lifted to its own layer. `Faces: -1` when his drawing looks west. The game's
  `Swimmer` cruises its MinX..MaxX, drives and glides, card-turns at the ends and darts away from him (Startle).
- **Size against him**, not against the screen: he is about 160 tall. At the head's own size the spider
  stood taller than him; check every part beside him in a shot before showing it.
- `register()` adds the pictures to Content.mgcb (mipmapped), and `*.machine.json` and `*.sheet.json` are copied by the csproj.

## The print

Same print as his scans' papel cut (see above), so the two sit together:
the pen prints solid **negro**, the paper inside a drawing is opaque (`Paper`, papel by default), and
everything outside is clear. The inks are the silkscreen set - rojo, turquesa, ocre, negro, papel -
used here only as paper colours.

Ink builds up like a ballpoint's: each stroke adds density, coverage is `1 - exp(-density)`, and the
paper's tooth makes light strokes grainy while heavy ones go solid. Shapes are drawn at the size they
are used, three times supersampled.

## The tool

    py tools/ballpen/build.py                     # redraw everything in art/ballpen.json
    py tools/ballpen/build.py BP001EARTHK         # one (or its From parent, which redraws both halves)
    py tools/ballpen/build.py --preview DIR       # also write each over a sky ground, to look at
    py tools/ballpen/build.py --register          # add new ones to Content.mgcb
    py tools/ballpen/terrain.py plan.json out.json  # terrain pieces from walk lines, see below

| File | What it is |
|---|---|
| `art/ballpen.json` | The sheet: every drawing by `Name`, its `Note`, `Mipmaps`, and `From`/`Line`/`Keep` for a half cut from another |
| `art/ballpen/<Name>.json` | A drawing: `Size`, `Seed`, `Light`, `Paper`, `Ops` |
| `art/ballpen/plans/*.json` | Terrain plans for `terrain.py` |
| `tools/ballpen/pen.py` | The pen: strokes, ink, paper tooth, the print |
| `tools/ballpen/motifs.py` | The ops |
| `Content/images/BP*.png` | **Build output.** Never edit; change the JSON and rebuild |

Name ballpoint textures `BPnnnNAME`, so it is plain in a level which pipeline made a piece.

### A drawing

    {
     "Note": "What it is and where it goes.",
     "Size": [260, 170], "Seed": 4, "Paper": "papel",
     "Ops": [
      {"Op": "tube", "Spine": [[150, 120], [232, 150], [258, 166]], "Width": [18, 12], "Bands": [0.35], "Cap2": "fray"},
      {"Op": "form", "Points": [[18, 160], [30, 96], [70, 52], [128, 40], [176, 62], [204, 110], [198, 160]]},
      {"Op": "port", "At": [104, 104], "R": 17}
     ]
    }

Keys are the op's parameters in PascalCase. Points are sheet pixels, y down; curves pass through them.

**`"Weight": "heavy"`** on a drawing leans on the pen, for Limbo's mass (the log, `BP023LOG`, and the mangrove,
`BP024MANGROVE`, at the Yaque in L1): `form` and `hatch` start dark and run to solid, in more passes laid closer, and
contours and tube outlines are thicker, so the paper shows only in thin lit stripes. An op that names a value keeps
it. `py tools/ballpen/compact.py <drawing.json>` writes a drawing back one op to a line after editing it by script.
`art/ballpen/BP004STONE.json` is this example in full.

**`"PaperTo"` and `"PaperAcross": [x0, x1]`** turn the card from `Paper` into another across those x, so a red stretch meets
ocre ground without a seam; a terrain plan piece takes them, and a `"Tread"` card for its top face. **`"TileY": n`** on a
sheet entry fades the last n rows into the first and cuts them off, so the drawing repeats up and down: the palm trunks of
L3's palmar, drawn straight-sided so the repeat's edges meet. Besides the silkscreen inks and `gris`, the cards take
`brown` and `crimson` (the palmar's trunks, 2026-10-29). The palmar's drawings come from `tools/ballpen/palmar.py`
(`BP038`–`BP057`, each trunk and foot on rojo, `BROWN` and `CRIMSON`): change it and rerun it, never the JSON. **`"Stack":
[names]`** on a sheet entry lays drawings of the same size over it, for a second card on part of one (the tocororo's red
belly on its blue body); the cañada's art comes from `tools/ballpen/canada.py` (`BP064`–`BP080`), creatures as frames side
by side facing right. La cañada alta's comes from `tools/ballpen/canada2.py` (`BP090`–`BP109`, `BP128`–`BP130`):
- **Ropes:** every liana a rope draws uses `BP128LIANACORD`, one short section of a thin cord. Ropes stretch a section
  per tenth of their length, so a strand drawn with a full twist turns into chain links.
- **`FlipX` only turns a depth prop.** A still on his line draws as drawn, so one that must face the other way is mirrored
  in its own ops (`mirror()` there).

The hills and the farm come from `tools/ballpen/hills.py` (`BP131`–`BP148`, `BP164`). Among them:
- **The beats' props redrawn at their old sizes**, so their collision is unchanged.
- **A far band that repeats** (`BP148SIERRA`): every ridge is whole waves across the sheet, so its edges meet. Sheets at
  depth d stand `W / d` apart, since a depth prop slides d as far as the view. A drawn end (`BP164SIERRAEND`) sinks into the
  ground each side.
- **`crown()`**: overlapping lumps with leaves breaking their edges, for broad-leaved trees (the guásima, the mango).

L2's old church comes from `tools/ballpen/church.py` (`BP780`-`BP809`; CHURCH_PLAN.md). Its front (2026-11-17, after his photograph of
San Agustín, Trujillo) is the recipe for a colonial front: the `colonial` card (yellow lime) under a `crimson` card of trim and a `papel` card
of ornament; `ribs` under a cornice with `Slope` (S/D) to follow a slanted face, `plates` for an entablature; a plank or a board that comes
off is its own card in its own wood, so its splinters take its colours.
Since 2026-11-18 the front is **old coral stone in perspective** instead (his Santo Domingo photograph): `world`/`W(s, v, t)` project
a point on the face through a camera with a vanishing point and a tilt up, the eye solved so the foot keeps the plane's slant; every
line (courses, arches, cornice) is drawn through it, so the perspective is right; stains are narrow `hatch` runs down from the ledges.
**`"Sheer": 0.6`** on a drawing prints the whole of it that much see-through (the church's webs on the `silk` card).

Cabo Haitiano in L2 comes from `tools/ballpen/town.py` (`BP165`-`BP184`), laid by `tools/levels/l2_town.py`:
- **Lights are part of a drawing.** A lamp, a lit door or a lantern names its flame in picture pixels (`LAMP_LIGHT`,
  `SLOOP_LIGHT`, the cathedral door), and the still carries `Glow`/`GlowAt`, which lifts the night there.
- **A walker is a silhouette.** A `Flock` draws only the cut-out in ink, so a figure (`BP180PENITENT`) is all outline: head,
  mantilla, skirt, the arm out with the candle at `CANDLE`.
- **The laurel places by its knot** (`LAUREL_KNOT`), as the guásima does; the limb he walks is a drawing of its own whose top is
  its first row.
- **Pigeons** (`BP197PALOMA`) sit where the cats did: a cat on a `Perch` flies off, which is wrong.

The *Nordstrand* comes from `tools/ballpen/ship.py` (`BP203`-`BP225`), laid by `tools/levels/l2_ship.py`:
- **Hull pieces share one waterline.** Each piece is drawn from its own world top (`TOPS`) down to `BOTTOM`, so the waterline at
  `WATER` lands at one height in all of them.
- **A dark hull needs a second pass.** The `wall` op tops out pale, so the steel gets a `hatch` laid under the seams and rivets.
  Laid over them, it buries them.
- **Something in front of him on his line** (the deck's rail) is a still with `FrontTexture` set to its own picture.

Montecristi in L1 comes from `tools/ballpen/montecristi.py` (`BP232`-`BP262`), laid by `tools/levels/l1_montecristi.py`:
- **A Tall trunk need not be straight.** The almácigos lean one way and back within one repeat (a sine whose period is `TILE`), so the
  edges still meet.
- **A second card by `Stack`** for leaves and flowers: the almácigo's leaves on turquesa over its red bark, the guayacán's flowers on
  papel over its turquesa crown, the stakes' sprouts. A `fill` (paper) on a card of the same colour does not show; stack it instead.
- **The corral almácigo places by its trunk and knot** (`CORRAL_TRUNK`, `CORRAL_KNOT`); the low limb he walks is its own drawing whose
  top is its first row, as the laurel's is.

The first half of L3 comes from `tools/ballpen/landing.py` (`BP264`-`BP276`), redrawn over the photographs it was built on (GRS23,
GRS05-07: the fallen log and its boulder, the mossy rise and its block, the flat stones and the toadstool, the red stone, its mushrooms
and the granite):
- **The silhouette is the photograph's**, traced from its alpha, so the walk lines laid over it stand and the level only changed
  `TextureName`. The photographs stay, since L21-L23 still use them.
- **Each part is drawn where the photograph has it**: a `Region` claims the silhouette inside it from the parts before it, a part
  with none takes the rest, and each card is a drawing of its own, stacked. `Facets` shade a stone face by face, `Creases` draw its
  edges and beds, `Extra` ops are clipped to the part. `--parts DIR` tints the parts over the photograph, to check a Region.
- **`Print` [w, h] on a drawing** prints it at the size the level stretches it: the fallen log is drawn at 0.7 and printed at
  3500x800 for its `Scale` 0.7, so its strokes are the size seen and its walk lines are untouched.

The chapters' parallax backdrops (2026-11-04, PATRIA 3.4 *The chapters' own backdrops*) come from `tools/ballpen/backdrop.py`,
composed in `backdrop_l1.py`, `backdrop_l2.py`, `backdrop_l3.py` into `images/0001BG/0009`, `0010`, `0011`:
- **Four tiles a layer from one panorama** 5464 wide: skylines (`Wave`) and placements wrap at it, and each tile fades into the next.
- **`ridge`, `sky`, `canopy`** (in `landscape.py`) are the land in bands dark at the crest and fading below it, the sky in level
  strokes, forest as rows of crowns; the far-off palms, cardones, bushes, houses there are drawn at the size seen.
- **A layer is cards back to front**, one paper each, so a white house sits in front of green woods; `py tools/ballpen/backdrop.py L3 Layer1`
  redraws one layer, `--preview DIR` composes the layers with the chapter's haze.

The Cuban countryside (2026-11-06, `COUNTRYSIDE_PLAN.md`) comes from `tools/ballpen/countryside.py` (`BP381`-`BP418`): bohíos, casas de
tabaco, wells and pumps, carretas, the arado criollo, the yoke, cane. Drawn after his reference photographs, never traced:
- **A house is two cards stacked:** walls (whitewash on papel, boards on gris or ocre) and guano (ocre, brown or gris). Its parts are
  `<Name>_1`... beside it, so the walls never take the roof's card.
- **Sized to him:** his frame is 160 tall, doors 130-146.
- **Square dark regions** go through `boxd()`, because `hatch` and `scribble` smooth their region and would round a door's top.
- **A repeating band** (`BP415CANAWALL`, `BP418PAJA`) draws what falls off one edge again at the other with the same seed.
- **The ox is a live rig**, not frames: its parts (`BP402OX*` white, `BP403OX*` dark, `BP404OXYOKE`) and their pivots in
  `Content/Images/<prefix>.rig.json`, both written by `countryside.py`. The game's `Ox` creature moves each part on its own clock.
  A part's pivot moved in the script must be rerun there, never edited in the rig file.
- **Any other beast is an `Animal`** (2026-11-20): `tools/ballpen/animals.py` draws its BODY, NECK, HEAD, EAR, TAIL, FORELEG,
  HINDLEG facing east and writes `<prefix>.rig.json` (pivots, and its Walk/Run/Flee/Graze); the game grazes, walks and runs it,
  the far legs and ear the near ones darkened. The goats are `BP871GOAT*` and `BP872GOATB*`; a new animal is a new set of parts.
- **A climbable inside a drawing** takes its picture from that drawing: a sheet entry with `From` and `Crop` [x0, y0, x1, y1]
  (the mangrove's roots, `tools/ballpen/mangrove.py`), so the two meet without a seam.
- **A depth prop is not shrunk by its depth:** print a far drawing at the size seen with `Scale`, and stand repeats `W x Scale / depth` apart.

The plants the machete cuts come from `tools/ballpen/plants.py`: the marabú, and the guao as a low open shrub on thin stems (never a palm) in
two colourings, dark with crimson low leaves (`BP1768GUAO`) and all green (`BP1899GUAOGREEN`). **They stand in patches** (Fabio, 2026-12-23), three or four together
through `kit.patch`, never one every two screens, and never in front of an animated drawing.

L5's backdrop (the cañaveral, folder `0013`) is `backdrop_l5.py`; L5 itself is `tools/levels/l5.py`.
The old photographed folders `0001` (L21, L22) and `0002` (L23) are in pen since 2026-11-10: `backdrop_0001.py`, `backdrop_0002.py`
(`py tools/ballpen/backdrop.py 0001`), their trees from `tools/ballpen/woods.py` (`tree()` from a spec: broad, cone, multi, flower,
bare with ribbed limbs, snag, pine; `spruce`, `larch`, `shrub`):
- **Same size, same file, same colours.** A `Layer` takes `w` and `ext`, so the tiles keep the photographs' widths and `Layer0_*.jpg`;
  each card's paper is sampled from the photograph it replaces (`fog`, `teal`, `leafdark`, `maple`... in `pen.py`).
- **Each tree where the photograph had it**, a card per tree and paper (a card with nothing in a tile is skipped); three tiles a layer,
  the third after the pattern of the two photographed ones. `Layer2` is the same in both folders, as its photographs were.
The near grass every chapter shares (`Layer5_0`-`_2` in `0001BG` itself, 2026-11-06) is `backdrop_grass.py` (`py tools/ballpen/backdrop.py Grass`):
blades on the `verde` card, drawn on under the frame by `Below`, which the levels take through `kit.grass()`. A layer takes `tiles` and `below`.
The far grass behind it (`Layer4_0`-`_2`, rate 0.96, `py tools/ballpen/backdrop.py Grass Layer4`) is the same script's `far_grass()`: thin blades
in a lighter hand (`thin()`: a fine contour, one pass of tone, or a blade a few pixels wide prints black) on the `moss` card, set so the
drawing averages the photographed strip's grey green; the levels take it through `kit.far_grass()`.

The windmill (2026-11-05) comes from `tools/ballpen/windmill.py`: a ballpen tower and wheel iron (`BP376`, `BP377`) with his round 4
dorados laid on them in Python, so `BP378WINDMILL` and `BP379WINDWHEEL` are composites outside the sheet; rerun the script, not build.py.
The wheel is a still with `Spin` (degrees a second about its middle, with the wind); `windmill()` in `tools/inland/hills.py` keeps its hub
on the tower at any depth.

`--register` alone redraws the whole sheet before registering; name the drawings with it.

**Ops run back to front.** A filled shape hides the marks already made under it, as he would not have
drawn them - so draw what is behind first. In the stone, the conduit comes first and the stone covers
its end.

### The ops

| Op | Parameters (defaults) | Does |
|---|---|---|
| `form` | `Points`, `Angle` 62, `Spacing` 3, `Lo` .08, `Hi` .85, `Rim` .35, `Passes` 3, `Along`, `Sharp`, `Fine` | A closed shape: paper, tone in hatching, contour. The everyday op for stones, posts, lumps. `Along` (a spine) runs the strokes down it and shades it round, as his leaves; `Sharp` keeps straight sides and corners; `Fine` lays the hatching closer and thinner |
| `shadow` | `Points`, `Edge`, `Reach` 18, `Hi` .95, `Sharp` true | A cast shadow over what is already drawn, darkest at `Edge` (the line that casts it), gone by `Reach` |
| `outline` | `Points`, `Closed`, `Width` 1.6, `Weight` 1, `Shade` .5 | A contour in pieces, retraced, heavier away from the light |
| `hatch` | `Region`, as `form` | Tone only, inside a region; `Along` runs it down a spine with no contour (one limb of a branching log) |
| `fill` | `Points`, `Clear`, `Cut` | Paper only; `Clear` cuts it back out (sky between two trunks); `Cut` takes the ink there too (sky enclosed by a photograph's limbs) |
| `scribble` | `Region`, `Density` 1 | Deepest shadow |
| `tube` | `Spine`, `Width` 16 or [start, end], `Ribs` .22 (spacing x width, 0 for none), `Bow` .35, `Cap`/`Cap2` ball/fray/socket, `Bands` [fractions], `Plate` [from, to], `Style` rib/groove, `Hi` .95 | The ribbed conduit. `groove` is the flower sheet's pipe (ribs default .2): shaded round, grooves dark on the shadow side and ridges of paper in the lit stripe; `Hi` lower for a pale one, a clay tile .6-.8 |
| `track` | `Path`, `Width` 16, `Rung` 6 | Rails, rungs, rivets |
| `ball` | `At`, `R` | A sphere |
| `port` | `At`, `R`, `Ribbed` | A socket. `Ribbed` grooves the ring all round and, over R 10, works the pupil dark with a square glint: the flower sheet's eye |
| `rivets` | `Path`, `Spacing` 14, `R` 1.6 | Dots along a path |
| `dot` | `At`, `R` | One rivet or pore |
| `pebble` | `At`, `R`, `Flat` .7 | A small stone |
| `root` | `Start`, `Angle`, `Length`, `Width` 1.6, `Depth` 3 | A root, splitting as it goes |
| `grass` | `Line`, `Spacing` [30, 90], `Clump` [4, 9], `Height` [10, 28], `Lean` .25, `X0`, `X1` | Blades flicked up from a line |
| `ground` | `Line`, `Depth` 340, `Lo` .05, `Hi` .6, `Pebbles` 1, `Roots` 0, `Hints` (auto), `GrassOn` | A ground piece: paper below the line, earth darkening with depth, stones, roots, hints |
| `tread` | `Far`, `Near`, `Lo` .06, `Hi` .55 | A top face seen a little from above |

`Hints` for `ground` lists what is buried: any of `conduit`, `seam` (riveted plate), `port` (a stone
with a socket), `track` (a root turned to track). Left out, a piece gets one per ~900px, chosen by its
seed; `[]` gives none. Each hint finds its own room and darkens the earth round it.

## Buildings

Ops in `tools/ballpen/architecture.py`, sharp-edged, in the flower sheet's manner:

| Op | Parameters (defaults) | Does |
|---|---|---|
| `wall` | `Points`, `Lo` .02, `Hi` .34, `Grain` 0, `Base` 26 | A flat face: paper, fine strokes along `Grain` (0 for stone courses, 90 for boards), darker away from the light and toward its foot |
| `courses` | `Points`, `Course` 14, `Block` 44, `Angle` 0, `Weight` .55, `Joints` true | Masonry over a wall, joints staggered; `Angle: 90, Joints: false` for planks |
| `tiles` | `Points`, `Width` 12, `Angle` 90, `Length` 3.2, `Gap` 1.2, `Hi` .8 | Barrel tiles: short grooved pipes down the slope, each one's open mouth over the one below, the channels dark |
| `thatch` | `Points`, `Course` 16, `Angle` 90, `Fringe` 8, `Strand` 1, `Shag` 0, `Hang` 0 | Guano thatch in layers, each dark at its foot, ragged at the eave. `Strand` lengthens and droops the blades, `Shag` waves each layer's foot by that many pixels, `Hang` lets the fringe fall in clumps: the shaggy guano of the countryside's bohíos |
| `opening` | `At` (top left), `Size`, `Arch` round/segment, `Depth` 10, `Door`, `Louvers` (slat spacing), `Bars` (count), `Plank` 7 | A door or window: the shadow its top and lit-side jamb cast deep into it, the far jamb lit. `Door` hangs planked leaves on riveted straps, `Louvers` persianas, `Bars` turned balusters |

`tools/ballpen/buildings.py` composes them into L1 and L2's buildings and L3's bohío: it writes each
`art/ballpen/<Name>.json` and adds its sheet entry, so **change the Python and rerun it, never the
JSON**: `py tools/ballpen/buildings.py [Name]`, then `py tools/ballpen/build.py <Name> --register`.

| Name | Where |
|---|---|
| `BP015CHURCH`, `BP016CHAPEL` | The watchers' streets in Cabo Haitiano: colonial church with bell tower and ribbed-eye oculus, chapel with espadaña |
| `BP017HOUSEMERCIER`, `BP022DRAINPIPE` | Mercier's house, at PR133's size, balcony at 200 and roof at 6 as the ledges stand; the drainpipe is the climbable's own picture |
| `BP018DOORWAY` | The cover doorways on those streets |
| `BP019HOUSEMC` | Gómez's house and its neighbours in Montecristi, tiled |
| `BP020HUT` | The fisherman's hut on the coast road, a small bohío; the oar leans on its west post |
| `BP021BOHIO` | L3's bohío; its door is drawn inside the `house.enter` volume (38890-39000) |
| `BP198GALERIE`-`BP202MAISON` | Cabo Haitiano's French houses on the watchers' streets: galerie, balcony house, warehouse, wooden case, jalousied maison; `B` variants on another card. No two alike side by side |

In each, one or two pieces of the machine, as everywhere: the oculus an eye, a conduit down the
joint of nave and tower, the bell on a grooved yoke, riveted door straps, a ridge frayed like a cut hose.
A building lit from the upper left flips with `FlipX` like any prop; that is accepted.

## The silkscreen sheets, in pen

Since 2026-10-26 every prop, backdrop tile and title plate that PMNGInk pressed is redrawn in pen
under its own name, so no level, scene or piece of code changed:

    py tools/ballpen/build.py --props                # all of art/props.json, backdrops.json, title.json
    py tools/ballpen/build.py --props PR102BOHIO     # one, or a From parent and both its halves

`tools/ballpen/svgpen.py` only **reads** the silkscreen sheets and SVGs, and every setting means what it
means to PMNGInk: `Ink` becomes the paper inside the drawing, `Flood` finds the outside, `Paper` is a
ground under the frame, `Drawings` are laid over, then `Crop`, then `Line`/`Keep`. The silhouette is
exactly the pressed one. How each is drawn:

- **Ground** (`SAND`/`EARTH` whose first polygon is a top line over two corners): the `ground` op on
  that line, hints and all. A block whose sides stand inside its canvas keeps them.
- **Tread** (first polygon runs right along the far edge and back along the near one): the `tread` op.
- **Lip**: each grass triangle flicked as a blade from its base to its tip.
- **Everything else**: paper in the silhouette, hatching lit from the upper left with each panel its
  lines close shaded on its own, every SVG line drawn by hand, solid black worked in dense crosshatch.
  A backdrop that tiles is drawn a band wider and its edge blended, so the repeat has no seam.
- **Left pressed**: a prop whose `Key` is not negro (the rain drop) or whose `Ink` is negro.

**Going back** to silkscreen is `dotnet run --project PMNGInk -- props` (and `-- props art/backdrops.json`,
`-- props art/title.json`). **A new SVG prop** still goes in `art/props.json` as before, and is drawn with
`--props <Name>` here instead of pressed. A whole new thing is better made as a ballpen drawing in `art/ballpen/`.

## The plane he walks has depth

Fabio, 2026-11-15, for the whole game and **everything drawn from now on**: "I don't want the player walking on
a thin 2D line ever." The ground he walks is a plane seen a little from above, as in Trine 2 (`E:\DVLPMNT\Rotonda2x4\Temp
Images\game refs\trine 2`), Inside and Limbo, and as the forecourt before L2's church; the far backdrop layers stay flat.

- **Deep tread.** A new piece's tread runs `plane.FAR` (70) over his line and `plane.NEAR` (64) under it, not the old
  22/20 strip. A chapter's plane is a `tools/levels/plane.Plane` of (x, far, near); `Plane.depth_in` gives a piece its
  `TreadDepth`, `Plane.walk_line` breaks its line where the depth turns, `Plane.deepen` does a whole plan. Collision
  never moves: his line is where it was. Narrow it only where something cuts across it (a slip of water).
- **What lies on it** runs into the depth at the church front's slant, 230 across for 110 up (`tools/ballpen/oblique.py`:
  `flags`, `border`, `drain`, `quad`, `at`); only what runs along x stays level. Lay it through the piece's `TreadExtra`.
- **What stands on it** stands on its far half or on his line; a building drawn at a slant needs the plane deep enough
  for its whole foot, and is listed after the treads if its near corner comes down onto the near half. Anything nearer
  than his line at depth 1 draws behind him: only flat things on the near half.
- **What stands behind it** stands back from its far edge (`Plane.stand_back` lifts depth props by the far edge's rise),
  and the backdrop's land layers are drawn higher by as much (`plane.lifted`, the layers' `Lift`).
- **The top face is ocre** like the earth under it; a deep papel face reads as a white slab.
- **Relief** (2026-12-08, L10, after Trine 2: "it is a stripe ... with a hard line on top"): a plan's `Relief` (see
  `tools/ballpen/relief.py`) draws the plane with an irregular shape: mounds and tussocks on the far edge, a near rim that
  lobes and recedes over the earth's dark face, mud churned along his line, puddles, stones and tussocks across it (cards `_1`-`_4`
  stacked on the tread). Collision never moves. Calm it (`Calm`) where something stands at the far edge or another picture joins.
- **Earthworks** (2026-12-09, L12's ditch: "a total square ... like playing on a carton box world"): in a plan in relief, every step
  of the walk line (runs steeper than about 72 degrees rising 36 or more) is drawn as earth by `relief.earthworks()`: battered out
  over the low side, gullied, its toe filled, its lip worn round, its face's grain and shade on the tread; other sharp turns worn
  round. Collision never moves, and the crest stays where he stands. `"Earthworks": false` in `Relief` turns it off. A picture that
  must fit the plane's far edge (a ditch going away) traces it from `relief.edges`, never from the walk line.
- **Never a belt** (2026-12-14, L3's dunes: "a strip uniform line on both sides of the player plane, like a belt with some waves ...
  the borders should never be like that"). No terrain's top face has a far and near edge that run as even bands along his line, at
  any depth: the far edge rises and falls behind (crests, mounds, tussocks) and the near one comes forward and recedes (lobes, slumps),
  both by world x from `relief.edges` so pieces meet; calm them only where the plane thins at a lip. On sand or anything that rolls on
  into the same stuff, the near edge is a soft brow (`tread`'s `NearLine` under 1, a light hatch under it in the earth), not a ruled
  line (`tools/ballpen/dunes.py`). `build.py` prints **BELT** for a tread built so, and `build.py --belts` lists every one in the game
  (165 on 2026-12-14, from before the rule); `"Ruled": true` on an entry says why one is even on purpose.
  Since 2026-12-21 `terrain.py`'s plain plans (no `Relief`) draw these edges too: `relief.edges` play lifted by its floor so no edge
  ever recedes past the old rim (feet stay hidden), plus a short-period crumble (`"Edges": {"Far", "Near", "Lobe", "Jag", "Calm"}` on
  the plan; defaults 20, 22, 30, 8), calmed to nothing at the plan's ends; `"Ruled": true` on a plan or piece keeps the old even
  edges. So an old belted chapter is fixed by rerunning its builder, never by hand (the playtest skill's art phase names it).
- **No plant ends in mid-air** (Fabio, 2026-12-24: "they should look like coming from infinite whatever direction they come from, camera
  zoom may not break them"). A plant is drawn whole, crown and all, even what stands over the usual view (the ceiba, the jagüey), or its
  cut end goes far out of every view: a limb from over the view through `canada.from_above`. What the card gains at its top is Pad, and
  the levels follow (`shifts.grow`, `build.shift_levels`). One behind has its foot under the ground's far edge (`kit.behind`, or a
  negative `back`). One in front the engine keeps cut by the frame's edge at any height and zoom (`DepthProp.Pull`): pivot at the top to
  hang, at the foot to stand. A hanging root starts on its branch. `frame.py --only LOOSE` looks for the rest.
- **Never an abyss: the verge** (2026-12-23, L7 after the belts were gone: "a hard change of color, look, and context, that makes it
  believe like the player's plane is one thing and the backgrounds other"). A ragged far edge with the backdrop straight behind it
  reads as a cliff. Wherever the backdrop's land shows over the tread, the level lays a **verge** (`tools/ballpen/verge.py`): a second,
  shallower plane at depth 0.94 that slides a little against the tread. Its paper turns from the tread's colour at the bottom to the
  backdrop's land at its crest (read from the level's own layers by `verge.land`, gone `CREST_EARTH` toward the earth: the backdrop's
  colour laid flat and hatched level reads as water). Its face is hatched light, and tussocks and low scrub (`relief.shrubs`) crowd its
  crest. Its base always stays behind the tread. In the builder, before `kit.write`:
  `names = verge.lay(level, 'LN', spans, low)`, then `build.py <names> --register`. `spans`: world x where it runs (outside only). `low`:
  where it keeps down to its tussocks (a machine's foot behind it, a pour that must reach his line). The plan's
  `"Verge": {"Land", "Blend"}` gives the tread's own far edge a share of that land's colour and tussocks along it (terrain.py), so the
  two planes meet as one country. What stands behind at depth under 0.94 keeps its feet in the verge. Extras and animals at 0.94 stand
  on it (`verge.stand`). L7 first (Arroyo Hondo and the cañaveral).
- **`EarthStops`** on a piece turns its earth's paper into others across it, so neighbours meet in one colour and no seam shows.
- A slope keeps the straight-up face: in the front's projection a slope steeper than about 25 degrees turns its top
  away from the view.

## Terrain

Terrain comes in threes, exactly as `tools/inland/inland.py` makes them, so a ballpoint piece drops in
where a pressed one stood: the **ground** (drawn top 20 under his line, down to world y 790), the
**tread** (by default 22 above his line to 20 below, split along it into `FAR` behind him and `NEAR` in front;
deep on the plane since 2026-11-15, above), and the **lip** (grass over his feet).

1. Write a plan in `art/ballpen/plans/`: the world x of the first piece, the first `BP` number, and
   per piece its walk line `[[x in piece, world y], ...]`, `Paper`, any `Ground` fields, and the plane's
   `TreadDepth` (above).
   `art/ballpen/plans/L3_hillside.json` is the hillside of L3 redrawn.
2. `py tools/ballpen/terrain.py <plan> <summary>` writes the drawings and sheet entries. The summary
   holds each piece's `level` entries - the sloped ground and the tread pair - ready to paste, or to
   take only the `TextureName`s from when the pieces replace existing ones on the same line.
3. `py tools/ballpen/build.py --register`, then build the game.
4. If the ground moved, `py tools/inland/floats.py` for the drawings standing on it.
5. Shoot it (`--shot`, past the title card: `--shot-at 7`) at more than one place before showing him.

Things that bite:

- **The sky is papel too.** Paper ground on a papel sky needs its edge: the tread's far line is drawn
  firm for that reason. Ocre earth (`"Paper": "ocre"`) separates on its own and matches today's ground.
- **Neighbouring pieces meet at the same tone**, because the tone patches fade out over the last 90px
  of each side. The strokes themselves do not continue across - that is texture, and reads as one.
- **Keep the walking line readable.** The tread is light on purpose; don't load it with hints.
- **A walk line broken by `Plane.walk_line` has decimals**: `terrain.py` floors the ground's y, since the game reads a
  position as whole pixels and a `644.0` stops the level loading (it writes `L2.json.error`).
- **A rebuild is deterministic** from `Seed`. Change the seed to get another arrangement of the same
  ground, not the code.
- A 1600px piece takes about ten seconds.

## No picture meets another in a line

Fabio, 2026-12-09, on L12's railway land: "No texture should connect to other like that, it should look natural. There should
always be a clever transition, gradual change of color, texture, material, composition." Wherever two pictures meet (tiles, a
repeat, ground pieces, a stretch and the one after it), the tone and the paper's colour run on across the join; only the strokes
may differ, which reads as one texture.

- **`"Joins": "x"`** on a drawing (`"y"`, `"xy"`) says it goes on in another picture across those sides. A `form`, `hatch` or
  `wall` cut by a joined side is not shaded toward it (`form_tone`: lit across the other way only), and hatching, `tread` and
  `ground` strokes come in from past it (`bleed`), so the hatching does not thin to a pale line at the edge. Without it a band
  that fills a tile is light at its west end and dark at its east, and every join steps. `terrain.py` writes it on every ground
  and tread; a script's repeating band says it on its cards (trocha.py's `joined()`).
- **What varies along x is chosen by place, never by piece.** A paper stop past a piece's end is also the next piece's stop: draw
  it from `kit.at(world_x, 'what')`, not from a stream the pieces share or a seed per piece, or each join changes colour
  (L12's treads to 2026-12-09; l6, l9, l10 and l14 still draw theirs that way). l4.py's stops, made once in world x and sliced,
  are the same thing.
- **A picture set into a relief plane (a hole, a cut) takes the plan's ground** (2026-12-10, L10's mud hole): its tread with the plan's
  `TreadOp` and a light far line, its earth on the piece's `Paper` with the `bank` face, `Joins` x on each, the plane's tussocks
  carried over it (`rainholes.plan_ground()`). Patches on a face are small blots placed whole inside it, never one ring clamped to
  an edge: the lens squashes it to a slab with a ruled end. Its top face is on the plane's mud by world x (`rainholes.plane_mud`), and the
  treads either side ease into that same mud, never into papel. Strokes on a joined side run level (`motifs.swirl` calms within 120 px),
  so the hatching's direction does not change at the join.
- **Two different grounds meet through a passage, never a gradient alone** (Fabio, 2026-12-24, L1's ocre forest floor against the camp's papel
  at 20400: "there should be intermediary rocks ... more intelligently done"). `tools/ballpen/passage.py`: the ground says why it changes. The
  second ground's rock climbs under the first's soil and shows as chips, slabs, then outcrops, the soil left in pockets, over about 1500 px.
  `PaperField` prints the two papers in ragged patches by world x and y; `combing` runs the first ground's lines on over the join, broken where
  rock is up; stones, tufts and the buried bed are stacked cards; the standing rocks (`BP1923`-`BP1926`) are placed by the level. A new one is
  a spec like `L1` there, laid by the builder after its ground (`l1_loma.py`).
- **Tiles at depth d stand `W / d` apart**, or they overlap and a band's end is laid over the next one's start.
- **Measure it:** `py tools/ballpen/seams.py <Level> [--all]` finds every pair of pictures that meet at one depth and compares
  their tone at the line, each side blurred to its tone, against how much each picture steps inside itself. A SEAM is a join
  that steps more than its pictures do. Run it after building art that joins, and look at what it flags in a shot.

## Round bodies that roll

A trunk or anything round that rolls into the depth is a textured mesh in the game, not frames: its skin is drawn **unwrapped**
(across once round, down end to end; marks clear of the sides, which meet round the back; worked flat, since the game lights it),
and the pushable's `Skin` + `SkinAxis` (near x, y, r, far x, y, r in its picture) lay it on the body's visible half, sliding round
with its `Wheel` and shaded by a light that stays. The body's own picture holds only what stays still on a rolling body, its
contour. `trocha.py`'s `log_skin()` and `BP1622LOGBARK` are the example (2026-12-09).

A ball or stone rolling across the view (no `Wheel`) is lit live too, since 2026-12-10 (`ReliefPicture`): its picture is laid as a
dome out to its outline and lit from the upper left while it turns, so its drawn light must not turn with it. Draw such a body's
light softly, or give it a `<Name>Flat` albedo: `tools/drawings/flatten.py` divides the broad drawn light out of a picture, gently,
leaving every stroke and the alpha (`HeadMillBallFlat`, `HeadMillBallCrackedFlat`, `Rock01Flat`); the game takes the Flat by name.
`"Relief": false` on a pushable keeps the flat picture. Wheels and windmills facing the view stay flat pictures (Fabio, 2026-12-10:
the relief showed no clear gain on them, and the L14 mill wheel is his as it is).
The same light holds L6's tumbling rocks and boulder (`Rockfall`, a dome each, `BP1433-1436...Flat`) and every `Topples` trunk once it
starts to fall (a pillow relief, so a log lying west is lit on top, not underneath; `BP477DEADFALLFlat`, `BP641JAMTRUNKFlat`, flattened
across the trunk at share 0.03). `"Relief": false` on any of them keeps the flat picture. A FlipX'd hatched prop is not relit: its shade is
the hatching's density, which no tone can turn round (tried on BP050/BP051, 2026-12-10); draw a second variant lit from the left instead.

The lamps that sweep a beam (L12's `Lantern`, L7's `Searchlight`) are small 3D models (`LampModel.cs`), not pictures: drums, hood and
lens built round their axis, turned about the upright and tilted at the pool, skinned in `BP1751TINSKIN` (hatched sheet tin,
`tools/ballpen/lamps.py`, the way round across, along the drum down) and drawn with a dark contour. A new lamp is a new part list
in `LampModel`, its skin a card like that one: worked even, since the model lights it.

## Never a plain picture

Fabio, 2026-12-09, on L12's stump (flat grey with a few lines) and felled trunk (a grooved tube with a socket for its end): "no image
should be drawn that simple. We always need shadows and details as made with a ballpen." Every drawing, however small, is worked as
his sheets are:

- **Shaded round**: lit on the upper left, the core shadow past the middle, light bounced back at the far edge; the contour heavier
  on the shadow side. No body left as one flat paper.
- **A cast shadow** under it (`shadow`, `scribble` at its foot), and grass or earth breaking the line where it meets the ground.
- **The material's own marks**: bark in fissures and checks, wood in rings and splinters, stone in beds and pits; worked along the
  form, closer where the surface turns away.
- **What happened to it**: a stump is chopped (two faces stepped, a sliver of torn wood, rings, checks), a felled trunk has a chopped
  butt, a broken crown end, stubs of limbs, bark torn off. A bare cylinder with a ring for an end reads as a pipe.
- **A second card** for a second material (cut wood on `beige` over bark on `snag`, leaves on `leaf`), never one paper for all.

`trocha.py`'s `felled()` and `stump()` (`BP1613FELLED`, `BP1623STUMP`, `BP1624STUMPB`) are the examples. `build.py` prints
`PLAIN: n% flat paper` beside any prop whose body is more than a fifth unworked paper; draw it again, don't ship it. A picture
that is plain on purpose says why in its sheet entry (`"Plain": "a Skin, worked flat: the game lights it"`).
`py tools/ballpen/build.py --plain` lists every plain drawing in the sheet.

## Props and scale

Draw at the size used and set `Scale: 1`. A prop the level scales, or one standing in the far layers,
gets `"Mipmaps": true` in the sheet, as his palms do. Check every new prop over a coloured ground with
`--preview` before it goes in a level.

## Crate skins

`tools/ballpen/crates.py` (2026-12-24) draws the skins of the one crate object after parts of his own drawings: the bee-cat's thorax, wing and
abdomen, the guitar head's mouth, eyes and cords (`BP1930`-`BP1944`). Outside the sheet: rerun the script, not build.py. They are printed at 4
times their size for Scale 0.25, so ribs stay fine at 4K; `kit.crate`/`kit.still`/`kit.size` know it (`crates.PRINTED`). Each fills the drawn box
in its `GAME` row exactly, since that box is the crate's body. A new one: a function there, a `GAME` row, then
`py tools/ballpen/crates.py --preview DIR --game NAME`.

## Reuse before drawing

The ladder is the same as ever. Before a new drawing: the same file with another `Seed`; another
`Paper`; another size of the same op list; only then a new one.
