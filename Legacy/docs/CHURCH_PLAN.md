# The old church — L2, Cabo Haitiano (2026-11-14)

Fabio's ask (2026-11-14): a section in L2 that he enters the way he entered L5's ingenio, a building where everything changes,
backgrounds and foregrounds. A closed-down colonial church, opened by prying the planks off its door with strain (the boards he
makes several attempts at), drawn more colonial. Big spider webs and an abandoned church's things inside; no crosses and no direct
religious references. A big spider puzzle on the way out, after Trine 2 (`E:\DVLPMNT\Rotonda2x4\Temp Images\game refs\trine 2`,
two frames: a spider in its web over a stair, a pressure plate, boxes). Out to the world as smoothly as out of the ingenio. Not short
inside. The rest of the level moved to the right.

## Where

L2 x 7200-18400 since 2026-11-18 (the nave 3200 longer: everything past 11400 moved 3200 east again, so add 3200 to every x past
11400 below and in the 2026-11-14 notes). Before that, 7200-15200. **Everything east of 7200 moved 8000 east**: the waterfront
15200-17600, Mercier's house 17600-19200, the Nordstrand from 18300, the helm at 25380. The move was checked number by number: L2.json
rebuilt with the shift alone matched the old one plus 8000 everywhere past 7200, the only other change being nine ship rails named
by their x.

## The route, west to east (game x)

| x | Beat | Built from |
|---|---|---|
| 7200-7740 | The end of the second street; the church across it | ground plan `L2_church` (BP810-BP824) |
| 7740-8040 | **The west front at a slant** (as the gate was: Inside's door), ocre lime over stone, the portal in grey stone (pilasters, a round arch of voussoirs, the entablature, an oculus), the espadaña with its bell arch empty. **Four planks** over the portal (kind `boards`, 1.3s of pulling each, the reach key and away from it); the last off, the portal is open and he walks in upright. A line the first time he comes to it: *La iglesia vieja, clavada con tablas.* | BP780 front, BP781-BP785 planks, BP786 the nave's flank |
| 7898 | **In** (`church.in`, remembered): past the wall's thickness, at every height, on to the chapter's end. The front, the flank and the planks vanish; the dark closes the view west; the town's layers go and the nave's come (`0010/LayerIn0-2`); the room goes dark; moonlight in shafts | BP787, BP788 |
| 7900-8720 | Under the **choir loft**: benches piled, a web across the corner, **bats** out over the nave | BP790, BP791, BP801 |
| 8720-10300 | **The nave**: columns passing close in front, torn webs hanging and swaying in front, the bell fallen from the espadaña, rubble, the **iron-bound chest** | BP794, BP792, BP800, BP802, BP796 |
| 10300-11020 | **The fallen ceiling**: a length of the coffered ceiling come down on its edge, a sheer face 360 over the floor (out of the ledge catch's reach), its beam down the rubble east to the floor; pigeons on it. The chest pushed to it (about 470px) is the step up | BP795 |
| 11020-12260 | The rest of the nave; **stones** by the crossing | BP006 |
| 12260-12500 | **The tribune**, the west pier's masonry base, 240 up: caught from the floor | BP797 |
| 12500-12660 | **The board** on the chandelier's chain, level with the tribune (pulley, Ballast 0.2) | BP765 |
| 12820-13660 | **The great web** filling the east arch, the **spider** at its hub, things wrapped in it; **the chandelier** (pulley, Ballast 0.8) hanging in its west edge from the **sheave** in the vault; the **anchor lines** down the east wall, climbable to the tower door | BP793, BP798, BP799, BP806-BP808 |
| 13660 | **The east wall**, the **tower door** in it at 140-340 (no leaf) | BP789, BP809 |
| 13708-14520 | **Out** onto the sacristy's flat roof (`church.out`); the tower and the apse behind him | BP803, BP805 |
| 14520-14900 | A tiled lean-to down east; off its eave to the street | BP804 |
| 15200 | The waterfront, as before | |

## The spider puzzle

- **The spider** (`Spider` creature, `WorldObjects/Creatures/Spider.cs`) waits at its hub. Whatever touches its web (`Area`, the
  web's rectangle down to the floor) it feels, holds still a third of a second, then runs at along the web (320px/s); on him it
  bites (12), throws him off the anchor lines and away, and goes back up (170px/s) for 2.2s before it will come again. Never off
  its web. A kick sends it back up for a moment.
- **The lure**: the chandelier hangs in the web's west edge. While it moves, and for five seconds after it stops, the spider is at it
  wrapping it and lets him be (`Lure`).
- **The board**: the chandelier outweighs the board and holds it up level with the tribune. His weight on it outweighs the
  chandelier: the board goes down (about 5s) and the chandelier up; off it at the bottom, the chandelier sinks back (about 3.5s) and
  the board comes up. Each run moves the chandelier, so the spider is busy from the moment he steps on until five seconds after it
  has sunk back: off the board, a run under the web to the east wall and up the anchor lines (about 4s) is inside that.
- **A stone** knocked down in the web draws it the same way, for four seconds (`Hear`). The pile is by the crossing.
- Trine 2's frames gave the web over the way up and the weight: here the weight is his own on a counterweight, and the spider itself
  is the gate. Nothing is used up, so nothing strands him: the board always comes back up, and the stones are endless.

## No transition

- **In**: as the ingenio's: `church.in` from past the west wall to the chapter's end at every height; the front, flank and planks
  `BreaksOn` it; the plug behind the door (540 tall, out of the ledge catch) and the dark card `HiddenUntil` it; every inside picture
  `HiddenUntil` it, so nothing of the inside shows over the roofline from the street.
- **Out**: a cut-away, as the ingenio's. Once in, the nave's layers are drawn west of the middle of the east wall and the town's east
  of it (`Cut`); the tower and the apse stand right behind the wall outside, so the doorway shows building and he comes out with it at
  his back. The room's dark runs to the wall and thins out over 360px of the roof. He steps off the anchor lines into the doorway and
  walks out onto the roof without a stop.

## What the engine gained

- `Spider` creature; `CreatureModel.Area` and `CreatureModel.Lure`.
- `UserControlledSprite.ThrowOffClimb`, so a bite takes him off a climbable.
- `BoardsObject.Reach` 18 (was 10): walking into a solid he stops 12px short of it, so the planks could never be pulled. That is
  likely why the gate was taken out of L2 on 2026-11-13.

## The plane before the church (2026-11-14)

Fabio's ask, after a shot of the front's far corner floating over the street: the church is drawn as a solid seen at a slant, but he
walked a flat 2D strip, so the front's foot (605 at its far corner, 715 at its near one) had nothing under its far half. In Trine 2,
Inside and Limbo the ground he walks has depth; the far layers can stay flat, his plane cannot. Applied to the 1000px before the door
only, to show the idea:

- **The plane** is the tread made deep: far edge 70 over his line (590), near edge 64 under it (724), his walk line unchanged at 660, so
  no collision moved. Both corners of the front's foot stand on it. The street opens out to it at 6560-6740 and it narrows back to the
  town's 22/20 under the choir (8150-8400), in the dark (`DEPTH` in `l2_church.py`).
- **Drawn in the front's projection** (`tools/ballpen/oblique.py`): whatever runs into the depth on the plane runs at the front's own
  slant, 230 across for 110 up; only what runs along x stays level. On it: cart ruts along the street, a stone drain across it at 7040,
  and the forecourt from 7350 (a kerb into the depth, then flags in four rows to the front's foot, some gone to earth, cracked, grass in
  the joints). `terrain.py` takes `TreadExtra` (ops in world x, y on the top face); the `tread` op takes `RutsTo`.
- **The second street (5600-7200) is in pen now** (`BP825`-`BP827`, plan `L2_street`) on the stand-in's walk line, which stays in
  `l2.py` for the town's placements and is swapped out when the church is laid.
- **The front, its planks and the flank are listed after the treads**, so the plane's near half no longer covers their feet (it covered
  the planks' lowest ends before). The house and the lamp behind the plane (`cabo street behind 4`, `cabo lamp 7`) stand back from its
  far edge by as much as they did from the old tread; the dark past the west wall reaches 730.
- **Verified:** shots at 6900, 7100, 7300, 7640 and inside at 8250; a walk from 6620 to the planks with no stall, `church.door.seen` as
  before. Not play-tested.
- **To carry it on elsewhere:** a stretch's `TreadDepth` from his line to wherever its standing things' feet reach, and what lies on
  it drawn through `oblique.py`. A depth-1 thing standing nearer than his line is drawn behind him: keep standing things on the far
  half, and only flat things on the near one.

## The plane through the whole town (2026-11-15)

Fabio, having played it: "this is what I was talking about... apply that to the entire level and from now on to everything new we
draw... I don't want the player walking on a thin 2D line ever." And the backdrop looked too low behind the deep plane.

- **One plane, 70 over his line and 64 under it, from 0 to the ship's bow (19200)**: `tools/levels/plane.py` (`Plane`, `FAR`, `NEAR`),
  L2's in `l2_town.PLANE`. It narrows to the old strip only across the slip (16000-16640), where the water cuts it. Under the choir
  and down the nave it stays deep too. No collision moved.
- **The edge of the town, the first street and Mercier's quay are in pen** (`BP828`-`BP836`, plans `L2_edge`, `L2_first`, `L2_quay`,
  written by `l2.py` on the walk lines the town was placed on); the stand-ins (`PR168`-`PR179`) are no longer laid. The plaza and the
  waterfront plans take the plane's depth each build, and their top faces are ocre now: deep and papel they read as white slabs.
- **Behind the plane** every house, lamp, palm, the cathedral and the procession stand back by the far edge's rise (48), the harbour
  excepted, since it runs on behind the ship. **The backdrop's land layers** (Layer1, Layer2, and the nave's LayerIn1, LayerIn2) are
  drawn 48 higher (`Lift`, a new field on a top layer); the skies stay.
- **Not yet: the Nordstrand.** Her decks are part of the hull pictures (`ship.py`), so they are still a thin strip with the rail in
  front; giving them depth is a redraw of the hull pieces, the hatch and the hold's cut-away, next.
- **Verified:** shots at 600, 2500, 3900, 4600, 6900, 7300, 9500, 15600, 16100, 16900, 18450; a run from 3700 east to the first
  watcher as before. Not play-tested.

## The front redrawn, the planks, the dark inside (2026-11-17)

Fabio's ask: the facade and the door redrawn in the ballpen and ribbed styles after his photograph of San Agustín in Trujillo
(`E:\DVLPMNT\Rotonda2x4\Temp Images\game refs\churches`); the planks more heterogeneous, the way in open after a couple of them, not
all; the splinters in the planks' own colours and not perfect rectangles; the church higher, running up out of the screen; inside,
the dark and the rays kept but not a grey fog: a better way with light and dark than a global fog.

- **The front** (`BP780`, four cards): colonial yellow lime (`colonial`, a new card in `pen.py`) over brick courses showing high up;
  crimson trim: plinth, pedestal caps and capitals, the archivolt, the entablature in `plates`, the second stage's pilasters, the niche's
  frame, a broken pediment, the oculus's ring, the cornice on a row of `ribs` (the op takes `Slope` now, so the row follows the front's
  slant); papel work: ribbed strips down the pilasters, the keystone's eye, urns and balls where the saints stood (no saints, no cross),
  a shell of ribs in the niche, the oculus a ribbed eye. A leaf of the old door stands ajar inside the dark. Cornice at 1180 (was 560),
  the espadaña 300 over it: the front runs about 900px up out of the view. The slant (`D`, `S`) is unchanged, so the plane art is too.
- **The flank** (`BP786`, four cards) as tall: the photograph's scrolled crimson border down its corner, bays of ribs under the cornice,
  three barred windows in crimson surrounds, buttresses, an old lantern unlit on a ribbed bracket.
- **The planks** (`PLANKS`, `PRIED`, `PULLS` in `church.py`): six, each its own wood on its own card: yellow pine broad across the arch,
  two crossed over its crown (one old red-painted, flaking), a scrap at the far jamb; in his way, a sound board corner to corner and a
  rotten grey one across the middle. **Only those two come off** (stages `BP782`, `BP783`; `BP784`/`BP785` are gone); the rest are over
  his head where he walks through (`GAP` 262). The rotten one gives in 0.7s, the sound one fights for 1.9s (`Pulls`, new on `boards`).
- **Splinters** (`ParticleEngine_Splinters`): fly from the very pixels the plank was drawn in, found by comparing the picture before and
  after it went, in those pixels' colours, toward him; drawn from ten splinter shapes (torn to a point, split, ragged) and eight chips,
  each with a darker rim and grain. Every other splinter burst in the game (L1's crab, breakable wood) takes the shapes too.
- **Light and dark inside**: a room may take `Ambient` (and `Vault`, `VaultFrom`, `VaultTo`, `ShaftReveal`): it is then lit by a light
  map multiplied over the scene instead of the night laid over it. The ink stays black, the paper goes to the ambient, and every light in
  the room is added into the map: the shafts light what they fall across and pool where they land, lamps, the farol, a flame. The nave:
  ambient `#34323F`, the vault `#16161D` above y 380. The inside layers lost the town's haze (`Fade` 0). The rays in the air and their
  dust are as before. Rooms without `Ambient` (L5's ingenio) are unchanged.
- **Verified**: shots at 7300, 7600, 9500, 12900; the door run: held at the face before, `gives a plank, 1 of 2`, `2 of 2`,
  `church.open`, walked in upright to `church.in`; frames of both tears (grey shards, then brown). Not play-tested.
- **Open**: the ambient's level is a guess on my screen; say lighter or darker. The ingenio (L5) and the cave (L4) could take the same
  light map; not done without his word.

## A broad front, and the dark in the backdrop only (2026-11-17, later)

Fabio, with a sketch of a wall in steep perspective (`game refs\churches\chruch draw.png`, "only the perspective"): the front looked
like a narrow building, because its slant was only as deep as the plane he walks. And inside: "try just leaving the darkness to the
background. Don't apply filters globally. They look like fog."

- **The front** is 575 across, falling 275 (was 230 for 110): the same slant, so the plane's art (`oblique.RUN`) is unchanged. His line
  still meets it at its middle at x 7875, where the portal is. Its far corner stands 137 over his line and its near one sits just
  under the frame. `W(u, v)` is a point on the whole face. The portal's stack (`P(u, v)`) keeps its own frame, `PORTAL` 322 across,
  1.4 times as wide as before. The door's solid column (`BODY`) is 46 wide where it was, so `WALL_W` and the way in did not move. On
  the broad face: crimson pilasters at both corners, a high barred window either side of the portal, the cornice on 24 ribs, more
  brick showing. The flank starts from the new near corner (8189).
- **The forecourt is deeper** (`l2_town.COURT`). The plane's far edge goes from 70 to 145 over his line across 7330-7480, so the
  front's far corner stands on paving, and it comes back to 70 behind the front by 7740 (it showed as a bump under the choir when it
  ran on inside). Flags in three more rows back there, kept to the top face (`on_face`). The last house behind the street moved from
  6950 to 6800 to clear it.
- **Inside, no filter over the scene.** The room is gone: no light map and no night wash. The nave's backdrop layers are drawn darkened
  by a new layer field, `Tint` (`#RRGGBB`, multiplied into the layer's own pixels as it is drawn): LayerIn0 `#26252C`, LayerIn1
  `#47454F`, LayerIn2 `#38363F`. He, the floor and everything in the world keep their own colours. The moonlight shafts are drawn on
  the backdrop, under the world (`Behind`, a new light field), so they never pale what they cross.
- **Verified**: shots at 7300, 7600, 7800, 8150, 9500, 12900; the door run as before (held at 7789, `1 of 2`, `2 of 2`,
  `church.open`, `church.in`). Not play-tested.
- **Open**: the floor inside is the street's earth in full colour, bright against the dark walls; a darker paper for the nave's floor
  is one line in `l2_church.write_plan` if he wants it. The tints are guesses on my screen. The light-map code (`Ambient`) stays in
  `Level.Night.cs`, unused.

## Stone, perspective, a longer nave, real webs, a spider that scares (2026-11-18)

Fabio's ask: the entrance coloured like `game refs\churches\3.jpg` (old rock with stains, not paint), its height and perspective
like `1.jpg` and `2.jpg`, little or none of the right side showing so the building reads wider, the top less straight and cubic
(towers, bells); the inside longer; the webs less cartoony; the big spider scarier and more realistic, half hidden at the top,
harmless, only its legs and eyes moving. He picked the harmless scare that keeps the puzzle, and 3200px more inside.

- **The front is a true perspective now** (`church.py`: `world`/`W(s, v, t)`, `PERSP_*`): a vanishing point to the left and
  the camera tilted up (three-point), so the face falls away to its far corner and its verticals lean in. s runs along the face
  from the portal's middle, v up, t back into the building. The eye's height is solved so the foot still runs at the plane's
  slant (`D`, `S` = 575, 275, `oblique.RUN`), so the forecourt's flags meet it as before. The far corner is at 7645, the near end
  runs out of every view past 9000. The old flank (`BP786`) is no longer laid: nothing east of the front's picture can be seen
  before he is in.
- **Old coral stone** (new cards `coral`, `coralpale`, `lichen`, `olive` for the bells), not paint: coursed ashlar drawn line by
  line in the perspective, pilasters, a string course, blind arches in the bays (each about the portal's size, so the portal stays
  the great opening), high windows, a cornice and a parapet of merlons with balls over the pilasters. Black stains run down from
  every ledge, damp rises at the foot, lichen sits on the ledges. **At the top:** a bell tower at the far corner (belfry with two
  bells, a small dome, a lantern and its ball) and an espadaña over the portal with scrolled shoulders and two arches: one bell
  left, the other arch empty (that is the bell lying in the nave). An old lantern by the portal, a shutter half open over it.
- **The camera looks up at it** (new `Above` on a `Reveals` span, `Level.Camera.cs`): over 6700-7640 it draws back to show about
  1060px over his feet (zoom 0.66, the most L2's `TopY` -400 allows), his feet kept low in the frame; it comes back in before
  the planks. A drop reveal is unchanged.
- **The inside is 3200 longer.** Everything from x 11400 east moved 3200 east (the crossing, the tower door at 16860, the
  sacristy's roof, the lean-to, the waterfront now 18400-20800, Mercier's house 20800, the ship from 21500, the helm at 28580).
  Checked object by object: rebuilt with the move, L2.json matched the old one +3200 past 11400 everywhere, apart from the ship's
  rails (named by their x) and the new pieces. The floor's two new pieces are plan `L2_church2` (BP840-BP845).
- **The nave's second length** (11400-14600): more columns and torn webs, then at 12700 **the roof come down**, its rafters and
  tiles jammed from the floor to the broken vault on a fallen tie-beam that rests on rubble at both ends (`BP847FALLENROOF`). The
  only way on is under the beam on hands and knees (the crouch, PATRIA 3.4b; its first use in a chapter). The solid is a clear still
  (`BP848JAMSOLID`): a traced outline whose face reaches only his upper half is a lid to the engine, not a wall, and he walked
  through it standing. A line the first time: *El techo se vino abajo. Por debajo, a gatas.* Past it, the nave under the broken
  roof, the moon coming in in broad shafts.
- **The webs** (`strand`, `thread`, `tangle`, `film` in `church.py`): threads under a pixel to a pixel wide that wander, cobweb
  tangles in the corners with a dusty sheet, rags of torn web hanging with lint in them; the great web an old orb, its spokes
  uneven, its spiral turns skipping, torn below; the anchor lines ropes of many threads. All on the `silk` card and printed
  **sheer** (new `Sheer` on a drawing in `pen.py`: the whole picture is drawn that much see-through), so the dark shows through.
- **The spider** (`Spider.cs`, `BP806`-`BP808`, `BP846SPIDERTARSUS`): a real one. A brown-black cephalothorax with its grooves,
  eight eyes, fangs and palps, a big hairy abdomen with a faint folium; legs of three segments, banded at the joints, bent at
  the knee. It hangs **head down at its hub (16450, -10), high in the dark**: from the floor only its legs and head show at the
  top of the frame. At rest its legs shift, one is lifted and set down now and then, its front legs rise and feel the web as he
  comes near, and its eyes glint and blink. **Harmless:** it no longer bites. It drops only when he is **on** its web (on the
  anchor lines, or 150px up off the floor), never when he walks under it; reaching him it rears over him and he lets go of the
  web, unhurt, thrown a little off. Its rest after that is 0.4s, so climbing straight back up he meets it again. The board and
  the chandelier still draw it off.
- **Verified** (headless, traces and shots, not play-tested): the look-up from 6850, 7200 and 7500, the close view at 7780; the
  door run (`1 of 2`, `2 of 2`, `church.open`, `church.in`); at the fallen roof standing he stops at 12639, a jump does not get
  him over, crouched he crawls under and stands at 13052; under the web on the floor the spider stays up; climbing while it is
  free he is made to let go six times and ends on the floor, unhurt; the solve: on the board, the spider goes to the chandelier,
  a sprint and a climb unbothered, out the tower door (`church.out`).
- **Open:** the deep forecourt behind the front's far corner still shows as a raised slab of paving from up the street (it did
  before); the zoom-out stops at 0.66 because of L2's `TopY`; the merlons and the tower's height are guesses on my screen.

## Going in as Inside does, and a darker floor (2026-11-18, later)

Fabio, with a frame of Inside (`game refs\bugs\transition.jpg`: the outside on the left, the wall's thickness, the dark hall on the
right): the floor a bit darker inside, not with fog or filters; the way in to feel like the camera going from outside to inside, at
some point just the width of the wall, then dark, not the pitch black square there was.

- **The frame is cut at the west wall now, as Inside's halls are.** West of the wall (x 7852) the street always shows: the town's
  layers, the near grass and the front's far part (`the church front`, `Cut` to the west of the wall). East of it the nave. Between,
  **the wall's section** (`BP849CHURCHSECTION`, 110 wide, `SECTION_*` in `church.py`): rubble masonry over the portal's crown in a
  dark slate, lit at its outer edge; under the crown the passage through the wall, its far side in stone lit from the door, the
  soffit's shade under the crown. Dark, never black (new inks `section`, `sectionlit`, `jamb`).
- **Nothing is swapped by a signal any more; it all goes by where the view is.** As the view's middle goes through the portal
  (`INTO`, 7870 over 200px), the front east of the wall (`the church front near`) and the planks fade, and the section comes. Just
  before, while the front still covers them (`BEHIND`, 7812 over 30px), the town's layers behind it give way to the nave's, so the
  fade is the front over the nave only, with no double exposure. Walking back west it all comes back the same way.
- **The black card (`BP787`) and the plug behind the door (`BP788`) are no longer laid.** He can walk back out to the street and in
  again. `church.in` now fires in the portal (x 7860, his box's right edge), before the fade, so what is inside is there before the
  front fades off it; at the closed planks (held at 7789) it never fires.
- **The floor inside** is a new paper, `nave` (104, 80, 46), darker than `umber`, in the earth's own colour: the street's earth lit
  from the door runs into it over 7922-8222, then `nave` all the way to the lean-to.
- **What the engine gained**: on any world object `Cut` ([from, to] in world x: only that part of its picture is drawn) and `Shown` /
  `Hidden` ([from, to, fall] by the view's middle, as a layer's; drawing only, never what is solid). Bottom layers now take `Shown` /
  `Hidden` as top ones did.
- **Verified** (headless, shots and traces): the walk in from 7700 in 0.1s frames (front whole at the planks, a short dissolve of the
  front over the nave, then street / wall / nave); the door run (`1 of 2`, `2 of 2`, `church.open`, `church.in`); walking back out to
  7343 with no stop; shots inside at 8060, 9500, 15000 and on the sacristy's roof (the way out unchanged). Not play-tested.
- **Open**: the section's width (110) and its greys, and the floor's `nave`, are guesses on my screen. The choir loft's west end
  runs under the section (it rests in the wall).

### Dark through the wall, and the bust in the corner (2026-11-18, later)

Fabio, with `game refs\bugs\overlap.jpg`: in the dissolve the lit front showed over the nave, so he seemed to stand on the wall; it
wants some dark, between the old black square and that overlap; and a colonial statue in the left corner of the way in, so the
frame does not widen all at once.

- ~~The front goes dark before the nave comes~~ (a tinted dark copy of the front): replaced the same day by the threshold below, after
  `overlap2.jpg` showed the dark front still lying over the nave.
- **The bust** (`BP850CHURCHBUST`, `bust()` in `church.py`, `BUST_AT` 7938): a wigged colonial gentleman, nothing of the rite. It is
  in the front's coral stone, nose broken, damp streaks from the cornice, a socket in the worn cartouche. It stands against the wall's
  inner face just past the section, on the plane's far half, `Tint` `BUST_SHADE`, passable. The front covers it until the view goes in.
- **Engine:** `Tint` ("#RRGGBB") on any world object, its picture multiplied by it, as a layer's.
- **Verified** headless: the front whole at the closed planks (7789); the walk in in frames (lit front, dark front, nave with the
  bust); walking back out to 7250 with no stop. Not play-tested.
- **Open**: the bust's size (330 tall, to his 160) and its drawing are mine until he draws one.

### Thresholds: going through a wall as Inside does (2026-11-18, latest)

Fabio, with `overlap2.jpg` and Inside frames `1 entering` to `5 transitioning` in `game refs\bugs`: a solid mechanism for these
transitions. Inside never dissolves one place over another. The building is a black mass beside the outside. The view goes into the
black, the room comes up out of it beside the wall's thickness, and then the outside goes black too.

- **Engine: `Thresholds`** in a level (`ThresholdModel`, `Level.Thresholds.cs`). Each has a wall line `X`, `Into` (Right/Left), an `Ink`
  (near black by default), `Seconds` (0.8) and `Thickness` (the wall's drawn section east of `X`). Since 2026-11-20 (his 'it doesn't
  do the movement Inside does, where for an instant you see the width of the wall as if the camera was penetrating the front') there
  is no black over either side: once his middle crosses `X` going in, the line between what is drawn outside and inside sweeps from
  the view's inside edge to the wall, and a dark band for the wall's thickness rides on it, wide as it comes in, narrowing to
  `Thickness` and fading into the drawn section. Stepping back over the line runs it back. (He was drawn over the band until later that day; now behind it, below.)
  The church door takes 1.4 s.
- **The band goes away (2026-11-20, later: 'the image of the band cannot stick, it should go away'; layers 'like wall images.jpg').**
  The band is no longer parked at the wall. The wall is cut at depth `Near` (1.3, nearer than his line), so its cut lands 1.3 times
  as far from the view's middle as the wall on his line: as he walks in, the cut slides out of the view's west edge faster than the
  room, and the wall's inner face shows between it and his line, widening, as in Inside's frames. The street goes with it. From
  inside facing west, the wall's outer face shows instead. The clock only pushes all of it in from the view's inside edge. No fade,
  and no section still at the wall (`BP849CHURCHSECTION` is no longer laid, nor drawn by church.py).
  `Band` is `BP856CHURCHWALLCUT` (`wall_cut()`, `Thickness` x `Near` = 143 wide), five upright slabs from the top of the view to its
  foot: lime render (`coralpale`), coral facing in courses, rubble core (`coralshade`), brick (`brickcut`), plaster (`gris`), firm
  joins between them. `Face` is `BP857CHURCHWALLFACE` (`wall_face()`), plaster on `jamb`, strokes along the run, darkening toward
  his line, stretched across. The bust moved 30 east to stand clear of the wall's inner face.
- **The band at his crossing (2026-11-20, his 'band max.jpg' and 'marti in front of the band.jpg').** It no longer runs to its true
  place (near the middle of the view) the instant he crosses: it rests at `Anchor` (church.py `BAND_REST`, 8294), where the west
  wall's inner face meets the front's drawn south wall, a wall's thickness east of the drawn corner, and goes to its true place as he
  walks `Settle` (240) on, so it meets him inside the wall's thickness. He is drawn behind it now (it is the wall nearer than him),
  so he passes behind it there; stopped in that stretch he stays behind it.
- **The band's picture after his marks (2026-11-20, 'band.jpg').** A thin lime-concrete architrave (`concrete` card, two fasciae,
  grit, a crack) across it at the south wall's string course; two of his grooved ribbed pipes on the dark `jamb` card through the rubble
  core under it into the brick (drawn at twice the size); the top end darker from world y 20 up; 128 wide (`BAND_W`, was 143), so the
  threshold's `Thickness` is `BAND_W / NEAR`. A drawn band is laid at its own height from `BandTop` now (stretched only when it does
  not cover the view), so the architrave stays level with the front's string course. **The motion is unchanged**: two tries the same
  day (holding it at `Anchor`; sliding it only to the front's near corner with the face opening behind) were rejected ('horrible',
  he crossed through the wall instead of the door) and taken out. Shot headless, not play-tested.
- **What is on which side.** Anything tagged **`Outside: <id>`** is kept to the outside of the sweeping line, whole while he is out;
  anything tagged **`Inside: <id>`** is kept to its inside, gone while he is out. It works on world pictures (any kind drawn by the
  base still, the planks too) and on backdrop layers, top and bottom, through the `Cut` they already had.
- **The church as Inside's buildings (2026-11-20, his 'try A'):** church.py's camera now stands west of the church on the street,
  untilted (`CAM_T`, `PERSP_TILT` 0): the west front is edge on to his way and falls away to the tower at the far corner; it ends at a
  near corner (`SN` 300) just past the portal, and the south wall (`south_wall()`, the `coralshade` card) faces the view flat, in shade,
  buttressed, nearer than his line, to past where any view from the street reaches. Going in, the nave sweeps in behind it. Before, the front was turned 40 degrees with the camera tilted up, and its lit face
  covered the screen where the nave goes. **Open:** whether the wall should go dark (now) or come away some other way; the look-up
  (`Reveals` Above 1060) with the taller front.
- **Rejected 2026-11-20:** the front going to ink in its own outline as he steps in (`nooooo.jpg`, "really bad"). He is drawn
  over the dark, so it never hides him.
- **The front turning** (`Turns`, `Level.Turns.cs`): church.py's lens re-seeing the front from the view's place. Tried 2026-11-20 and
  taken off: the front's far corner slid off the plaza's flat flags (`church separates from the plaza, gap on the left floor`). It
  would need the plaza's ground to turn with it. The engine keeps it; `TURN` in l2_church.py says how to put it back.
- **Level tools:** `kit.Threshold(id, x, shut, open_, behind, into)` gives `entry` for the level and `id` for the tags, and checks that
  the inside is wholly black between `shut` and `open_`.
- **The camera now scrolls first in `Level.Draw`.** The backdrop used to read the camera before the scroll and the world after it,
  so the two could be on different sides of a swap for a frame.
- **By his body's middle, not the view's**, and only `After` a signal (`bug before entering.jpg`): the camera leads him as he walks,
  so by the view's middle the church went black while he was still prying the planks. A swap writes `threshold <id> in/out with him
  at x` to the trace.
- **The church's west door** (`DOOR` in `l2_church.py`): `After` `church.open`; line 7852, `Shut` 7830-7880 (his middle is about 7829
  held at the planks), swap 7890, `Open` 7900-8000, `Behind` 8000-8200. The front and the planks are `Outside`, the section, the bust and the nave's pictures
  `Inside`. The town layers and the near grass are one set cut to [0, 16884], `Outside`, and the nave's layers `Inside`. The dark front
  copy, `LIT`/`DARK` and the split layer sets are gone.
- **Verified** headless: prying the planks and walking in (the front lit all through the prying and after it, black only as he steps
  into the portal); the walk in frame by frame (front lit; the church side going black over him; the nave coming out of the black
  beside the section with the street lit on the left; the street going black); the front whole and lit at the closed planks; walking
  back out to 7580 (the church side goes black, then the street); a respawn at 8058. Not play-tested.
- **Not converted yet:** the church's tower door (the town east of 16884 always shows), L5's ingenio and L4's cave openings. They
  would take the same threshold; say which.

### The gargoyle and the street in front (2026-11-18, latest)

His ask (`game refs\bugs\statue.jpg`): a gargoyle outside, to the left of the church; no grass in front there, the town's things instead.
- **The gargoyle** (`BP851GARGOYLE`, `gargoyle()` in church.py) on a pedestal in the same coral stone as the front, on the forecourt's
  far half at `GARGOYLE_X` 7405 where the plane deepens, listed after the treads with the front. Redrawn the same day after his look
  ("smaller, and drawn better, using my ribbed, biomechanical style"), after the skull-bird sheet: a horned skull with a ribbed socket
  for an eye and an open toothed jaw, the throat a ribbed hose, a ribbed ring at the nape, the spine a ribbed conduit, the wing a bat's
  on ribbed finger conduits with a socket at the wrist, forearm and shin hoses, the tail ending in a ribbed ring. Drawn at 340x460 and
  laid at `Scale` 0.5 with mipmaps, so the ribs are fine (a groove hose shows its ribs only 28 or more across in the drawing): about
  1.4 times his height with the pedestal.
- **No near grass** from 6600 (fading in from 6200) to the nave's end. The church's `Bare` span had never reached the level: l2_ship
  replaced the list instead of adding to it (fixed). The forecourt piece's lip grass stops at the kerb (`COURT_X`).
- **The street close in front** (`clutter()` in l2_church.py, 6420-7640, seed 1895): a hitching post (`BP853`), crates against a barrel
  (`BP854`), an old cannon set muzzle up as a bollard (`BP852`), each once before any repeats, at depth 1.1-1.16, coming up out of the
  frame's foot, and never in front of the gargoyle (`CLEAR`). A lamp (`BP174LAMP` at 1.4) and a wrought-iron railing on its kerb
  (`BP855RAILING`) are in the list but do not fit this seed's run. A depth of 1.3 sank them almost out of the frame while the camera draws back to look up at the front; 1.1-1.16 keeps them
  showing in both views.

### In over the wall, and the inside redrawn (2026-11-18, last)

Fabio started at `--start 7850,-1555`. He landed on the top of the front: the planks' body runs up to the cornice (`BODY`). He walked
east off it into the nave and saw the town's layers there. The door's threshold waits for `church.open`, and he had never opened it.
- **Engine:** a threshold that is waiting also arms (for the rest of the build) once his middle is past its swap. Getting in any other
  way than the door (a start, a fall over the wall) now gives the inside. At the closed planks his middle is 7829, short of the swap at 7890,
  so prying is unchanged. Verified: the same start now falls into the nave with the inside showing (`threshold ... in with him at 7891`);
  the door run is unchanged (planks `1 of 2`, `2 of 2`, `church.open`, `church.in`, in at 7891, back out at 7887).
- **Redrawn after the gargoyle**, each at twice its size, so the strokes are as fine as the gargoyle's:
  - **The bust** (`BP850`, `BUST_DRAW`, laid at `BUST_SCALE` 0.5 with mipmaps): a periwig whose side rolls are ribbed conduits and whose
    curls hang behind the far shoulder; the face three quarters to the door with drilled pupils and the nose broken off; a jabot of
    fluted folds; lapels and buttons; a mantle over the far shoulder with a crack through it; a turned socle; a moulded pedestal with
    a chipped cornice, and a scrolled cartouche worn blank but for a ribbed socket; damp stains.
  - The rest are printed back at their own size (`Print`), so the level and every solid are unchanged: the column (`BP794`, an entasis,
    a capital with echinus and astragal, lime flaked to the brick, a crack, and a riveted iron collar); the fallen ceiling (`BP795`,
    coffers sunk in two steps with a rosette round a ribbed socket, one broken through to the laths; the heap's stones and plaster
    lumps with moulding, tile shards and laths; the beam squared and strapped in iron); the chest (`BP796`, a barrel lid, straps, a lock plate
    with a ribbed socket); the tribune (`BP797`, coursed blocks each its own stone, turned balusters, two gone and one broken); the
    bell (`BP800`, bronze gone green on `olive`, ribbed canons, rings, a worn inscription, the clapper in its mouth, a crack); the
    benches (`BP801`, three piled, turned legs, a back broken off); the rubble (`BP802`, stones and tile shards on two cards).
- Shot in the game at 8000, 9300, 10150, 11200, 14400 and 15600. Not play-tested.

## Columns, the rubble's ends, the crawl made plain (2026-11-18, later)

Fabio, with one frame (`game refs\bugs\3 bugs.jpg`): the columns in front showed their foot as if hanging from the ceiling; the white
mounds under the fallen roof were cut off at their ends; at the fallen roof he walked a way in under the beam and was then stopped
with nothing showing why, until he crouched.

- **The columns** stand from under the frame: their foot at `COLUMN_FOOT` (G + 300 in the old framing) in `l2_church.py`, and
  `BP794` drawn 1500 tall (was 1160), so neither the plinth nor the capital shows, standing, jumping, or up on the fallen ceiling
  where the view rises 218.
- **The tie-beam ends flush with the solid** (`fallen_roof`): it ran 140 past the solid each side, so he walked under its west end
  before the solid stopped him. Now his face meets the beam's end where he stops (12639, unchanged). It is wedged in the jam, not on
  rubble. No rafter comes down outside the solid lower than 200 over the beam's underside.
- **The rubble** (`jam_rubble`) is low (52) and spilt either side of the hole, outside it, highest toward it, its tails running thin
  into the floor well inside the card; the card is wider for it (`JAM_OVER` 330, was 230; the solid has not moved).
- A dark fill under the beam was tried and read as a solid lump, so the gap under it shows the nave through.
- Verified headless: standing he stops at 12639 with the beam's end at his face; crouched he crawls under and walks on to 13434.
  Shots at 12200, 12560, 10700 (on the ceiling), 15250. Not play-tested.

## The square before the church (2026-11-20)

Fabio, after the entrance beat was right: "Most churches are located at a somewhat large square ... the one we have goes from the more
narrow plane where the player walks, to an abrupt widening, and then immediately comes the church. Let's make that a bit longer, without
breaking the rest ... add to the newly enlarged square pigeons, people conversing ... animate them so their movements don't look
repetitive like a GIF image."

- **Everything from the church front east moved 1600 east** (front's portal 9475, west wall 9452, fallen ceiling 11900, the roof jam
  14300, tower door 18460, waterfront 20000, Mercier 22400, the ship from 23100, the helm 30180): the constants in church.py, l2_church.py,
  l2_town.py, l2.py, l2_ship.py and the `L2_shore` plan's X. **Add 1600 to every x past 7200 in the notes above.** Checked as before: L2.json
  rebuilt with the shift alone matched the old one +1600 past 7200 object by object (apart from the ship's rails, named by their x, and one
  clutter piece), and church.py rewrote every drawing byte for byte, so no church art was redrawn. `cabo waterfront tree` is in l2.py at
  his hand-set 20350 now (+1600, 21950).
- **The square** (7200 to the front's foot): the plane opens out from the street's 70 to 165 over 7250-7750 and runs that deep on to
  the front (`l2_town.COURT`). The kerb stays at 7350; the flags run from it to the front (`forecourt()`), drawn across the new piece
  `L2_square` (BP837-BP839, `write_square()`) and the church's first piece (BP810-BP812, redrawn without the street's ruts and grass). The
  look-up (`Reveals`) is 8300-9240; the street clutter in front runs on to 9240; the gargoyle moved with the front (9005).
- **Round it** (`tools/levels/l2_square.py`): three houses behind (BP200, BP199, BP198 at depth 0.8), a royal palm at its back, two
  lamps, a checkpoint at 7800.
- **People talking** (new creature `Gathering`, `WorldObjects/Creatures/Gathering.cs`): two groups, a merchant in white linen and a
  panama leaning on his cane with a clerk in a frock coat and bowler (7860); a market woman with her basket of mangoes and plantains on
  her head, a woman in a shawl and madras, an old man stooped in a loose shirt and straw hat (8460). Cut-out rigs played live, as the
  ox: legs, torso, head, and an arm in two pieces (far arm the same, darker); the cane is stretched from the ground to the hand. The
  talk goes round: one speaks 2.5-8.5s, his hand in beats of its own length (open, low, a reach, a stroke, let fall), sometimes both
  hands; a pause; another takes it up. Listeners nod in runs of one to three, put a hand to the chin now and then; after a bout, about
  one in five, they all laugh. Each breathes and shifts its weight on its own clocks, seeded by its Id. They fall quiet as he passes
  (210px), those facing him lifting their heads; past 330px they take it up again. A stone falling near quiets them too. No body.
- **Pigeons** (new creature `Pigeons`, `Pigeons.cs`): nine on the flags (7650-8750, kept west so none shows from inside the west door),
  four plumages. Each walks with the pigeon's head-bob, pecks in runs, stands and turns its head, preens, turns round (squeezed through
  the turn); a cock puffs and bows and turns about while the nearest hen walks off. When he comes within 165px (270 running) or a stone
  falls among them, one flushes and the rest a beat apart: up on beating wings, a glide, down together on the square well away from him
  (the far side if there is room, else back past him); with nowhere far enough they go high out of the view and come back down once he is
  gone. Nearer than his line a bird is drawn in front of him.
- **Art** (`tools/ballpen/square.py`, BP860-BP870, rigs `Content/Images/<prefix>.rig.json`): people drawn at 330 and laid at Scale 0.42 (his
  body is about 137 seen), pigeons drawn at three times and laid at 0.34, all with mipmaps. A person is a spec in `PEOPLE`; a pose at rest
  takes `ForeLen`, the forearm foreshortened, for hands behind the back or folded in front. New cards in pen.py: `skin`, `skinwarm`,
  `indigo`. Engine: `CreatureModel.Figures` (`FigureModel`: Rig, At, FlipX), `RigFile` and `Spring` (`Rig.cs`).
- **Verified headless:** shots at 7100, 7700, 8100, 8600, 9100 and east of the church (19500-25000); the talk over 12s (turns, a laugh,
  hands to the chin); a walk through the square (the merchants fall quiet at 137, the pigeons flush at 7841 and land past the market
  group, flush again at 8453 and go back west over him); the door run unchanged (`1 of 2`, `2 of 2`, `church.open`, `church.in`, threshold
  in) with nothing of the square showing inside. Not play-tested.
- **Open:** the people are my drawings until he draws them; how loud the square is (more groups, a vendor calling, a dog); whether the
  railing in front (the clutter's run now reaches it) should stay.

## Files

- Art: `tools/ballpen/church.py` (BP780-BP809, and the world numbers the level reads); the nave's layers in `backdrop_l2.py`
  (`LayerIn0-2`, `py tools/ballpen/backdrop.py L2 LayerIn0 LayerIn1 LayerIn2`). Ground: plans `L2_church` (BP810-BP824) and `L2_church2`
  (BP840-BP845), written by the level. Since 2026-11-18 also BP846-BP848 (the spider's foot, the fallen roof and its clear solid) and BP849 (the west wall's section), BP850 (the bust in the corner).
- Level: `tools/levels/l2_church.py`, called by `l2.py`. Run `py tools/levels/l2.py`.

## Verified (headless runs with traces and shots, 2026-11-14)

- **The door**: walked up to, four pulls of the reach key and Left, a plank each (`gives a plank, n of 4`), `church.open`; walked in
  upright, `church.in` at 7868.
- **The fallen ceiling**: from the floor, jumping at it, he never gets up; with the chest pushed to its face, a jump onto the chest and
  a jump from it catch the edge (`caught a ledge at 10306,300`), he pulls up, crosses and walks down the rubble.
- **The spider, the cheat**: run straight at the web from the crossing floor, he is bitten twice before he reaches the anchor lines.
- **The spider, the solve**: from the tribune onto the board; it sinks (about 5s), the spider goes to the chandelier; off the board, a
  run under the web, up the anchor lines unbitten, a step off into the doorway, `church.out`; the spider goes back to its hub only
  after he is out.
- **The stone**: taken at the pile, carried up the tribune and thrown; it lands in the web's reach and the spider runs to it. A
  whole climb on a stone alone was not run.
- **Out**: off the roof, down the lean-to, onto the street and on along the waterfront with nothing in the way.

**Not play-tested by hand.**

## Open, for Fabio

1. The spider is a pen rig (body and three leg segments, since 2026-11-18) until he draws it.
2. Inside, the night outside is in the sky as everywhere in L2, so the tower and the sacristy show bright through the cut-away beside
   the dark nave. A night dark over the exterior there would go against the 2026-11-05 rule (night in the sky only); say if wanted.
3. Since 2026-11-18 it never bites (his ask: harmless): it rears over him and he lets go of the web.
4. From the tribune a running jump clears the board to the crossing floor without moving the chandelier: that way the spider is home
   and bites, so the board (or a stone) is the way.
