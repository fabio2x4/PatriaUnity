# L1 second half: plan and log

Started 2026-11-01. Fabio's ask: extend the second half of L1 (the coast road toward Cabo Haitiano).

## The plan

1. **Postpone the night.** The dark now starts on the road before the cut; move it east so the new stretch and the forest are dusk, and night falls at the town.
2. **~2000px more of the coast road**, in the L1 recipe: trees of the area, ballpen, room between beats.
   - A **pressure plate** that lets go of a **log hung from lianas**. The log falls and hurts him if he stands under it, and once down it is the way over a **pit**.
3. **The tall forest**: the area's species (almácigo, ceiba, caoba) bare in the April dry season, drawn exactly after the two Nightmare Before Christmas shots in `E:\DVLPMNT\Rotonda2x4\Temp Images\game refs`:
   - straight, dense trunks at several depths, near ones dark and wide, far ones thin silhouettes with bare forked crowns;
   - a glowing ochre/orange sky behind them;
   - the ground in swirled, combed stripes with long diagonal trunk shadows across it.
4. The gates (Manifesto, oar, rope) and the cut into L2 move east by the inserted width, so L2 is unchanged.

## How it is built

- Rerun the build, never hand-edit L1.json/L2.json: `py tools/levels/l1.py` and `py tools/levels/l2.py` build them whole since 2026-11-03
  (see the end of this file); before, `tools/l1a/l1a.py` built the whole road and cut it in `halves()`.
- The new stretch is opened at the old cut (final x 15200) with `east()`, as monte.py did, and laid by a new `tools/l1a/road.py`.

## The design (final x, final y)

- Opened at 15200 (old cut), `road.W` = 5200: the woods road 15200-17200, the forest 17200-20400. The cut moves to 20400, the gates to 19500-19740.
- **The deadfall** (carboneros' trap): a ceiba on the west lip, its long limb east over the pit; the log (600 wide) hung from it by two lianas, bottom at ~320, out of a jump's catch.
  The pit 16500-16980 (480): west wall ~260 (he climbs back out west), floor sloping down east, east wall ~360 (no way up). A trip board on the west lip, its east end under the log's west end.
  Stepping on it: `deadfall.trips` (Once). The log drops ~0.43s (gravity 3400), Hurts 30 while falling, lands across both lips: the bridge. The lianas vanish, frayed ends appear.
- **The forest**: depth trunks at 0.45-0.9 washed toward a dark brown (`HazeColor`) so they read as silhouettes; the haze span orange and the mood's mist up, so the distance glows; near trunks dark at 1.25/1.5; the ground drawn with combed swirls and long trunk shadows.
- **Night**: the dark starts at 19200 instead of 14200. Cabo's moon mood and haze (and its first morne) start at 20200 instead of 15000.
- Checkpoints: one before the trap (16000), one in the forest (17800). The gates put him back at the hut (13200), as before.

## Log

- 2026-11-01: plan written; refs read (two NBC forest shots).
- 2026-11-01: built. `tools/ballpen/forest.py` (BP280-BP294: forest trunks/feet on gris/brown/ocre, far bare rows, the deadfall ceiba, log, lianas, torn ends, trip board);
  `tools/l1a/road.py` (lays it; `forest.floor` adds the combed swirls and trunk shadows to the forest ground); plans `art/ballpen/plans/L1_woods.json` (BP295-300)
  and `L1_forest.json` (BP301-306). `l1a.py` opens road.W at road.AT last; CUT = 20400, gates 19500-19740; the gates' put-back is still the hut.
  Rerun: `py tools/ballpen/forest.py`, `py tools/l1a/art.py <dir>/l1a_sheet.json`, `py tools/l1a/l1a.py <dir>`, then `py tools/ballpen/build.py --register <BP280..BP306 names>`.
  L2.json rebuilt byte-identical. Not yet: game build, shots, trap trace.
- 2026-11-01: verified in the game (bin/Verify, --trace/--shot). The trap: board drops the log, it hurts if he walks on under it, lands across the pit;
  stepping back he crosses on it. Without the log 7 running jumps all fail. Pit: out west only (a corner part way up the east wall let him out
  and fell him under the ground; walls are now single faces). Forest walked end to end; the gates still put him back at the hut. L2 byte-identical.
  Forest revised after the first shots: narrower trunks, gris/brown cards (ocre 1 in 5), flared feet with no collar, front trunks Darkness 0.5/0.7,
  no grass (Bare), the top face ocre with combing, swirls and shadows, the far rows placed so none is seen over the deadfall.
  Written up as PATRIA.md 3.4d Milestone 9.
- Open for Fabio's eye: does the board read as a trap; the log gets pushed ~60px off the west lip when he walks into it (still crossable);
  forest density/colour; the seam where a trunk's repeat meets its foot; backdrop hills peeking between trunks in the forest's first screens.
- Not touched: git (Fabio reviews the tree first). L1.json/L2.json are rebuilt outputs; rerun the commands above rather than editing them.
- 2026-11-01, after Fabio's play: falling into the pit under the hung log left him stuck. The 600 log landed across both lips and sealed
  the pit over him. Redesigned: the log (300) hangs over the pit's deep end (16660-16960) and falls INTO it as the step up the east wall;
  the trip board is on the pit floor (16540-16720); the pit is 600 wide (east wall at 17100) so no running jump from the floor reaches the
  east lip without the log (7 timings). Two engine fixes found on the way: `Level.IsUnderGround` (the ledge catch no longer takes a floor
  at the foot of a wall and pulls him into the ground), and `PushableObject.ResolveVertical` (a body landing on him puts him aside instead
  of pressing him through the floor). Traced: careful drop + solve, hit when under it, running leap over the board then back, west exit
  with the log down. Shot d7. His running instance (bin/Debug) is untouched; he needs to rebuild to get the fixes.
- 2026-11-03: the hung log redrawn (Fabio: "the ends too flat and the shape looks weird ... only one strange brown color"). `forest.log()` is now
  grey caoba bark in long furrowed plates on gris, sawn round at the west end and splintered at the east, swelling a little; stacked over it
  BP307 (ocre: the end-grain face with rings and checks, two peeled patches, a knot, the fresh wood in the break), BP308 (the heart; rojo, then brown on his word the same day)
  and BP309 (brown, as the lianas: the lashings). Still 300x72, so the trap's physics are unchanged; LASHINGS moved to (50, 258) off the face,
  and BP292/BP293 redrawn to match. Shot hanging and fallen in bin/Verify.

## Part two (2026-11-03): past the forest, and a less even forest

Fabio, 2026-11-03: "go with the proposal, let's add all of that after the forest. I also would like the forest to be less homogeneous.
Like most of the trees look very similar. Let's use my ribbed (ballpen) style a bit more".

### The plan

1. **The forest, varied** (`forest.py`, `road.py`): one drawing per trunk instead of one per depth. Species by their bark: ceibas grey,
   swelling, with prickles and plank buttresses; caobas brown in scaly plates; almácigos copper, peeling, leaning; a jagüey's ribbed roots
   netted down a host trunk. His ribbed conduit (`tube` `rib`, C-ribs) used much more: ribbed limb stubs with frayed ends, lianas spiralling
   round trunks, a collar or a riveted plate here and there, a ribbed eye in a knot. Widths and spacing uneven, pairs and gaps, a broken
   snag and stumps on his line. The front trunks ribbed too, a little less dark so the ribbing reads.
2. **The seam** where a trunk's repeat meets its foot: the foot's top rows are the trunk's own first rows, faded in (`TopFrom` in build.py).
3. **The hills between the trunks** in the forest's first screens: a far row there.
4. **La loma**, opened at the forest's end (20400) with `east()`, W 2800, laid by a new `tools/l1a/loma.py`; the cut to 23200, the gates
   to 22300-22540, the put-back still the hut. L2 unchanged.
   - **20400-20900 the forest thins**: the last trunks, carboneros' stumps and a stack of cut wood, the glow going.
   - **20900-21560 la carbonera**: the smoking kiln (an earth dome, set dressing with its smoke), a lean-to behind, sacks; the **charcoal
     cart** (pushable, ~150 high) parked about 350 short of the face.
   - **21560 the face of the loma**, 340 high (top 300), out of a jump's reach. **Two ways up**: push the cart to the face, climb it and
     catch the lip; or the **jagüey's aerial root** (a rope) hanging from its limb over the face, caught with a jump, swung, let go onto
     the top. No order strands him: the face drops back down, the cart pulls back, the root always hangs.
   - **21560-22000 the lookout**: on top, at nightfall, **Cabo Haitiano's lights** far off over the bay for the first time.
     **The hidden page**: a carbonero's box up on the jagüey's limb, above the view; up its climbable roots, push the box off east and it
     breaks on the slope below, the page in it.
   - **22000-23200 down** the far side of the loma to the town's level (660), the gates on the way.
   - The night: the dark starts at 21000 instead of 19200, full by the lookout; the forest's glow ends at 20900; Cabo's moon mood, haze and
     first morne move east with the town.

### Log
- 2026-11-03: built. **Forest**: `forest.py` draws BP311-BP337: six trunk species on his line (ceiba thorned with a collar, caoba in plates,
  almácigo crimson and leaning, jagüey netted with ribbed roots, a ceiba wound with a ribbed liana, a young trunk grown as his conduit), three
  at 0.9, three back trunks, two front ones, a snag, stumps, cut wood. Each line/0.9 trunk has its own foot whose top is the trunk's own first
  rows (`TopFrom` in build.py, mixed premultiplied), so the seam is gone. `road.py` lays them unevenly (`LINE_TRUNKS`/`MID_TRUNKS` name each
  drawing), back trunks by turn with depths 0.70-0.78, far trunks every 70 in the first screens. Hills still show a little at the deadfall end.
  **La loma**: `tools/l1a/loma.py` (W 3000 at 20400; the cut 23400, gates 22500-22740), art `tools/ballpen/carbonera.py` (BP338-BP346),
  ground `art/ballpen/plans/L1_loma.json` (BP350-BP355). Face 344 at 21560 (top 304, flat 160px past the lip: a top rising east refused the
  ledge catch's stand box). Cart 130 high (a standing jump lands on it). Lights at depth 0.75, x 22050: the view only rises ~85 on the loma,
  so the face hides them from the camp. NIGHT 20500. Page `trees` (Nuestra América, 1891, marked Verify) in Items.json.
  Rerun: `py tools/ballpen/forest.py`, `py tools/ballpen/carbonera.py`, `py tools/l1a/art.py <dir>/l1a_sheet.json`, `py tools/l1a/l1a.py <dir>`,
  then `py tools/ballpen/build.py <BP301-306, BP311-355 names> --register`. L2.json rebuilt byte-identical.
- 2026-11-03: traced in bin/Verify. Cart pushed from the camp to the face, onto it, ledge catch, onto the top. Root caught by a standing jump
  with A, pumped twice: released at 4.3-5.3s every time on the top; at 4.1s short, back to the foot. Seven jumps at the face (walk, run with
  Shift) never reach. Box: up the roots, along the limb, pushed off (213px drop, breaks), page revealed and taken; then the gate put him back
  at the hut for the Manifesto. Shots at 17700-22300.
- Open for Fabio's eye: whether two ways up (cart, root) is right or the root is too generous (2 pumps swing it past 90°, and at the widest
  his feet dip ~13x26px into the lip's corner for a moment); the page's text (Nuestra América, not the diary); the loma's top as one big
  ochre block; the far lights' strength; the old front trunks BP286/287 still flat black (two of five front trunks are the new ribbed ones);
  the kiln's smoke; grass back on at the camp.

## Part three (2026-11-03): the map on the wind, at a garita past the loma

Fabio, 2026-11-03: "Let's keep extending L1 to the right of the trees ... BUt first, i want the mesaage at level start about the
manifiesto being blown by the wind gone. It's too soon for that kind of pressure. I dont even think the manifiesto should be what flies.
Maybe the map. ANd make it a requirement same as the compass. But not the manifiesto. ANd the wind thing for the map, should happen later".

### What changed
- **Montecristi** (`monte.py`): the Drift, its line and the corral hint are gone; the Manifesto is a plain pickup on Gómez's table. Nothing
  asks for it: L1's first gate is the map now, and Mercier's door in L2 opens to E alone (`l1a.py`; Lola: *Mercier lo espera. Toque a la
  puerta del farol.*). L2's `Carries` adds `map`. L2 changed only there.
- **The garita** (`tools/l1a/border.py`, art `tools/ballpen/guardhouse.py` BP356-BP362, ground `art/ballpen/plans/L1_border.json`
  BP363-BP368): `east(level, 23400, 3000)` after loma.py; the cut 26400, gates 25500-25740. The map's gate puts him back at 23900, the
  other two at the hut.
  - 23400-24100 the road at night; 24100 the garita on stilts, the map on its bench, lifted at 24190 to the dead guásima's limb (top 306,
    354 over the road) at 24620-24920; 25160 the hint; 25300 a checkpoint; 25500 the gates.
  - Two ways up: the ladder to the deck, a running jump off it (gap 220); or the water barrel (west of the ladder at 23990) pushed ~540
    under the deck to the limb's tip, a step to catch it from.
- Rerun: `py tools/ballpen/guardhouse.py`, `py tools/l1a/art.py <dir>/l1a_sheet.json`, `py tools/l1a/l1a.py <dir>`, then
  `py tools/ballpen/build.py <BP356-BP368 names> --register`.

### Log
- 2026-11-03: built and traced in bin/Verify. The opening has no wind and no line; the map lifts and settles; barrel route and deck route
  each take the map; three running jumps from the ground never catch; the hint and the map's gate (put back at 23900) fire; with the map
  the gate passes to the oar's. Mercier opens to E in L2. floats.py clean. Shots 23250-25000.
- Open for Fabio's eye: the deck jump may be too easy; a player who races off the deck before the map settles passes it; the garita as a
  border post (Verify); the map's drawing; whether the Manifesto should stay a pickup at all now that nothing needs it.

## 2026-11-03: tools/l1a became tools/levels

Fabio: "cant we have l1.py and l2.py ... what is common for both? What if a want a 3rd level following the coast design?", and the
shared tools "should not live in the l1.py script". The one-walk-then-cut build is gone; each level is built whole in its own x and y.

- `tools/levels/kit.py`: what every level uses (object makers, `ground()` from a plan, `Place` for on/behind/front, `Walk` for the stand-in
  pieces, `level()`, `write()`, `register()`). `seam.py`: what L1 and L2 agree on (END 26400 = L2's 0, backdrop, settings, the town's night, the first morne).
- L1: `l1.py` (the coast road as first built, the gates) with `l1_montecristi`, `l1_river`, `l1_forest` (was road.py), `l1_loma`, `l1_garita` (was border.py).
- L2: `l2.py` (the streets, Mercier's house) with `l2_town` (was cabo.py, x less 12000) and `l2_ship` (was nordstrand.py, x less 12000).
- `props.py` (was art.py) writes the stand-in props and registers them itself; no more `<dir>` argument.
- Rerun: `py tools/levels/props.py` if a stand-in changed, then `py tools/levels/l1.py` and/or `py tools/levels/l2.py`.
- Checked: L1.json byte for byte; L2.json byte for byte once its 23 coordinate Ids are renamed; props.json, Content.mgcb unchanged; either
  order gives the same files. L2 opened headless and shot in the first street.
- `terrain.upsert` now replaces a drawing's entry in place in art/ballpen.json, so the book does not reorder with the build order.

## 2026-11-11: the sweep of L1, L2 and L3

Fabio, after L4's sweep (L4_PLAN.md): "do the same for l1, l2, l3". Shot every 1000px with the new `py tools/shots/sweep.py <level>`
(six frames to a sheet; `--at x,x --wait 5.5` reshoots places after the chapter card), read, fixed, shot again.

- **L1.** The arroyo's ceiba and the far walls of the arroyo and the pit were flat stand-ins: drawn in pen at the same sizes
  (`tools/ballpen/arroyo.py`, BP600-BP602), the liana still under the bough. The washing in the batey showed only its hems, cut by the
  top of the frame: lowered so its line shows. The Yaque's channel was a square tub: its two floor corners are worn round in the plan
  (L1_river.json); the walk into it and the log's drift across were run again and are as before. **The Brothers is out**: her sails
  stood behind the road on dry land, since the backdrop has no sea; one commented line in l1.py puts her back.
- **L2.** The two washing lines, as in L1. Nothing else.
- **L3.** The stony shore (24771-25971) was one turquesa slab with ruled ends and hexagons: earth and stones in pen on the same walk
  line (`tools/ballpen/stones.py`, BP603/BP604); the hollow's mud patches read as riveted plates: BP605MUD. The cañada's far wall
  (BP064CLIFF, used three times) ended in ruled sides: each end is a shoulder now (canada.py). L3.json is edited in place, texture names only.
- **Looked at and left:** the paper turning from one card to another in L3's ground (a wash at full size); the pools in la cañada,
  boxes only where rock walls stand in them; the dark front trunks. **Not touched, for Fabio to say:** L3's first stretch still has the
  photographed props among the pen (Moon01, the GR014 slab and lift, the GR018 stump, the GR032 crates, Rock01, Stump01/Tree01/Chip01).

## 2026-11-11: L1 ends aboard the Brothers; L2 ends at the Nordstrand's helm

Fabio, on the schooner standing on dry land: the boat lowered at the end was wrong for that place, "the level accelerates and squeezes too
many things"; "he should end in the schooner by pressing E when near to it", the way on "the schooner sailing". After the two ships were
told apart: L1 ends at the schooner, the Nordstrand stays at L2's end "but with no boat dropping there", and no companions in that scene.

- **L1, 26400-30000, `l1_harbor.py`.** Past the gates the road comes down to Montecristi's wharf at night: a lamp, the wharf on piles over
  the sea (its deck a one-way ledge, so the sea lies under it; dropped through, the current takes him back to the beach), the bay behind
  at 0.6, and the Brothers moored at its end, solid. `wharf.reached` names her; E at her side is `brothers.boarded`, which ends the chapter.
  The gates stay where they were and end nothing; the map's line says "al muelle" now. Art: `tools/ballpen/harbor.py` (BP606, BP607,
  BP617, BP618), ground `plans/L1_harbor.json` (BP608-BP616).
- **The sailing film.** L2's `Chapter.Opening` is `Sailing` (Content/Scenes/Sailing.json, SailingPicture.cs): her drawing on the swell at
  night, three lines from the record, not the diary: out of Montecristi, the crew's refusal at Gran Inagua, the Nordstrand to the Cape.
- **L2's end.** The five and the davits' trigger are out; the boat hangs in the davits as scenery. E at the helm with the compass is
  `nordstrand.sails` ("Salimos del Cabo."), then the crossing's film as before, where the boat is rowed.
- **Run:** the walk from the shore road to her side and E, into the film and L2; the drop through the deck and out at the beach; the gates
  without the map; the helm without the compass, and with the requirement lifted in a copy, into the crossing.
- **Still open:** L1's night backdrop keeps Cabo Haitiano's lights on its horizon, and seam.END is no longer where L2 begins. The five do
  not appear at the wharf. L2 still opens on land at the edge of the town.

## 2026-11-20: fixes after Fabio's look

His list, each done and shot in bin/Verify (not play-tested by him yet):
- **Floating palms.** The road's Palm03s stood by the drawing's last row, which is loose grass strokes 52px under the solid trunk; they
  stand by the trunk's foot now (`PALM_TRUNK`, `PALM_FOOT` in l1.py), 6px into the tread.
- **The cart.** Its wheel is its own drawing (`BP254CARRETAWHEEL`) that the game turns by the ground the cart covers (`Wheel`, `WheelAt` on
  a pushable, PushableObject); the shadow scribble that left spots under it is gone. The loma's charcoal cart is his stump now
  (`Stump01` at 0.7, at 21100): traced pushed toward the face, stood on, the lip caught, onto the top.
- **Goats.** A new creature, `Animal` (WorldObjects/Creatures/Animal.cs): a cut-out rig of body, neck, head, ear, tail, foreleg,
  hindleg, any coat, read from `<prefix>.rig.json`; it grazes, looks up, ambles within MinX..MaxX, runs off from him within Startle and
  settles again (Startle below zero: only looks up). Goats `BP871GOAT*` (white) and `BP872GOATB*` (brown) from tools/ballpen/animals.py.
  They stand at the tread's far edge now: on his line, behind it, the tread hid their legs (it did the old GIF goats' too).
- **Bohíos.** `BP257BOHIO`, `BP257BOHIOB` and the fisherman's hut `BP020HUT` redrawn as two cards (montecristi.py): grey palm boards on
  gris, brown thatch over them; a straight two-water roof on the portal's horcones, not Cuba's shaggy hips. Gómez's tiled house
  (`BP019HOUSEMC`, also in L2) is unchanged.
- **Bees** out of L1 (Swarm keeps them); **one succulent**, at 11300 (the one at 14760 is gone).
- **The mangrove's roots** (tools/ballpen/mangrove.py): `BP873MANGROVEARCH`, in world place, prop roots out of the trunk into the bank
  and down its face, long arches west over the channel, high where he hangs, then down into the shallows with drop roots; the
  climbable's `BP025ROOTS` is cut from it by build.py's new `Crop`. The climbable's box did not move. `BP024MANGROVE` lost its three stick roots.
- **The reds.** New cards `copper` and `copperdark` (pen.py) for L1's almácigos (BP232-238, BP259 stakes, BP315, BP327); the names keep
  their CRIMSON suffix.
- **The forest.** About half the trunks: line 12 to 8, 0.9 10 to 5, far every 70 to every 230, back every 210 to every 360, front 5 to 3;
  only the species drawings now (the flat BP280-287 ones are out), since with no haze in L1 the flat far trunks stood as pale posts.

## 2026-11-20: his second look

Fabio: the goats "flicker" when two stand at one place; "draw Gomez house differently"; drop the Manifesto, "not found in the middle of
the road historically"; the mangrove's roots "too thick, and coming from too high in the tree"; the cart's wheel "still doesnt turn";
the stump "should present more resistance, and be less uniform".
- **Goats.** Every part of every animal at one depth shared a layer, so two goats at one place swapped parts frame to frame. Each Animal
  takes its own slot in its depth's layer now (24 slots, 0.00001 apart), its parts 0.000001 apart inside it.
- **Gómez's house** is `BP874GOMEZHOUSE` (montecristi.py `gomez_house`), three cards: a masonry plinth and steps on gris, lime-washed
  boards behind a gallery of posts and balusters with louvred doors on papel, a hipped roof of clay tiles on copperdark. At 110, 326.
  `BP019HOUSEMC` stays for the neighbour at 6700 and L2's streets.
- **The Manifesto** pickup is out of the yard; the table stays. L2's `Carries` lost it (l2.py and L2.json, the latter edited in place).
  `manifesto` is still defined in Items.json, unused.
- **The mangrove's roots** (mangrove.py): out of the trunk's foot (480-505) and out of the bank's top and face beside it, rising into the
  arches, at about half the width (5-10 against 14-22). The high arch still runs the climbable's length at 370-386, so his hands are on a root.
- **The cart's wheel** turned only by this frame's `Displacement`, which a shove never shows: the shove lands in the collision pass before
  the snapshot (rollers bank it for the same reason). It turns by where the cart stood last frame now. Shot: the spokes turn.
- **The stump** is `Weight` 2.0 and the new `Drags` 0.85 (PushableObject.Grab): each stride of 14-48px it holds for 60% (12-42% of the
  push given) and slips for the rest, tipping onto its leading edge as it catches. Traced: 6, 8, 20, 10, 14, 10, 6, 16 px per 20 frames,
  about 36px/s against the cart's 60; pushed to the face, stood on, the lip caught, onto the top.
- **Push heights and boxes** (his ask the same evening). A pushable's box is its drawing's now: measured from the picture's alpha when
  the level loads (Services/OpaqueBox.cs: pixels at least half opaque, rows and columns with under 3 such pixels ignored as stray
  strokes, cached per texture), kept 2px in as the whole picture always was, so pictures drawn edge to edge keep the box they had. Nothing
  to run or keep for a new image. An odd shape takes `Box` [x, y, w, h] in picture pixels in its level script: the stump [30, 3, 115, 187]
  (without its root flare), the cart [15, 2, 283, 129] (from the bed's end post, not the shaft's tip). He pushes in one of three rows by
  the box's top over his feet: `PushLow` under 100 (bent over, hands about 54 up), `Push`, `PushHigh` over 150 (arms raised, hands about
  120 up); marti_poses.py `push_low`/`push_high`, appended to the sheet, the old 32 rows pixel-identical. Shot: the arroyo crate low, the
  cart and the stump normal (hands on the trunk now), a stump scaled to 1.4 in a temporary copy high. The stump's solve traced again.
  Strain has one row only, so a stuck low crate strains at chest height. Not run: L3's and L21's pushables (GR032 crates at 0.2 now push
  low; Rock01's 18px margin is now out of its box, so those rocks are about 9px smaller).
- **Stills and climbables take the measured box too** (his ask next). `StillObject.FitBox` is the one place: pushables, every plain still
  on his line (`kind: still`, not a depth prop) and every climbable without a `Size` or a lean; each takes `Box` to override. Sloped,
  moving, door, boards, rope and water objects build their own boxes and are unchanged. Measured offline over every level first: no
  climbable moves more than 2px, and among the solids only these do: L1 the Brothers (top 14 down, bottom 31 up; walked to her side and
  boarded, `brothers.boarded` fires), L3 "over the tunnel"/"ashore" (18 empty rows on top: he walks 18 lower on ashore and steps the 20
  up onto the next ground, traced against the old box in a temporary copy), L3 mud 2 (sides about 15 in; walked through, the slow starts
  at the drawn edge), and 4-11px on L3's noise stack top (its west end 11 further east: the lip catch there not run), L5's rail buffer,
  L25's crates, L4's arm ledge (bottom), L1's low limb (bottom). The guao and the live wire (Hurts) hurt only at their drawing now.

## 2026-11-21: the head mill (L1 26400-28800)

Fabio: "animate this drawing of mine and place it in L1, at the end in a new stretch so we at the same time enlarge the short level"
(Document_2021-05-20_001404, his orange head; cut-out ...xxx.png): "a machinery where spiders enter the machine and they come out from
the mouth as ball"; the spider's legs walk, taken from the picture; the ball "the same moon/rock round object"; the jaw moves a bit,
"more than anything the biomechanics in the face"; keep the orange; a small platform under the head; "in the same plane as the player
but a bit behind ... not interact with the player at all. Only the resulting ball"; "a typical round object that he can push".

- **Where.** Between the garita's gates and the wharf: `tools/levels/l1_mill.py`, AT 26400, W 2400. The wharf and the Brothers moved
  2400 east (`l1_harbor.py` AT = mill.AT + mill.W, `plans/L1_harbor.json` X 28800; nothing else in it changed, compared object by
  object); the night (sky, mood, haze) runs 2400 further (`NIGHT_TO` in l1.py, `seam.backdrop(night_from, night_to)`).
- **Ground.** Two pen pieces on a deep plane (BP880-BP885), the plane easing from the strip at each end; the top face ocre, papel where it
  meets the garita's and the wharf's strips. Level by the head, falling 14 east of it so a ball rolls a little and rests.
- **The head** is a new creature, `Machine` (WorldObjects/Creatures/Machine.cs), at depth 1 on the plane's far half (40 back), drawn
  behind him and the balls, never solid. Head at 0.30 of his drawing (about 500 high), on an iron plinth (BP879MILLPLINTH, ballpen).
  It plays four patches of the drawing: the cheek (coil pumps carrying the tuft, the tuft shivers, the socket's ring swells, the capsule
  slides, the knob turns), the jaw (opens 0..1), the plumes (a sway running out to the tips) and the piston in the neck.
- **The spiders** (his creature on the rod, the round one; 0.22, legs printed at 0.27 so the walk reads) come along the ground from the
  west, out of view, climb the plinth and the bust's cut edge, go up the bust onto the rod and into the neck, darkening into it. Six legs:
  his three near ones, and the same three darker behind, in a tripod gait. When he comes within 1700 two are already on the road.
- **A ball** for each spider taken in: the cheek runs faster (Digest 2.2 s), the jaw opens, the ball (his round stone by the chin, at 0.45,
  83 across) comes up the throat behind the face and out over the lip, and is handed to the level: one of the four pushables `the head
  mill ball 1-4`, round, Weight 0.8, stowed hidden in the head until then (`PushableObject.Stow`/`Drop`). It drops by the chin and rolls
  off east at 280.
- **Balls against balls** (engine, all pushables): a rolling round body that strikes another hands it 85% of its speed; a shove into a
  row of round bodies moves the row (`ShoveRow`/`Nudge`, 4 deep). Before this, two balls touching were a wall: in a first version with a
  dip east of the head they gathered at its bottom and he stood pushing against them.
- **Kicked to pieces.** Each ball is `Toughness` 60 (two kicks) and breaks into pieces. Held Right from the head, he pushed the row
  2400px to the schooner and stood 330 short of her with the boarding use out of reach; the kicks clear it. Traced: pushed there, three
  kicked apart, E/A at her side, `brothers.boarded`, into L2.
- **Made again.** With all four out, the head takes back a broken one first, else one out 8 s and over 1500 from him (out of view), and
  goes on. Within that, the procession stops until a ball is free.
- **The tool, for his next drawing:** `tools/drawings/animate.py` (patches baked as warped frames, parts lifted out, the
  `.machine.json`); this drawing's cut and motions are `tools/drawings/headmill.py`. Previews in `My Drawings Vol.2/cutouts/animated/`.
- **Not play-tested by him.** Open: the night tints the orange a little (the mood's 0.8 saturation); the spiders appear from beyond the
  view's west edge, so standing west of the plinth he sees them come in from off screen; the backdrop is not lifted for the plane here
  (L1's backdrop is the chapter's).

## 2026-11-21: the Spider Grinding Machine, second pass

His name for the beat is the **Spider Grinding Machine** (`BEAT`/`ID` in `l1_mill.py`; the machine's Id is `the spider grinding
machine`, its balls `the spider grinding machine ball 1-4`). He loved the animation and asked that it not change: every frame but
the plumes came out of `headmill.py` byte-identical.

- **The hair cut as the palms' leaves.** `hair()` in `headmill.py`: past the dense mass at their roots only the hoses show (pen as
  alpha, each hose closed across between its ribs so it stays a tube), the card between them clear. Only `HeadMillPlumes.png` changed.
- **Not pale.** The textures were right; the night mood (saturation 0.8) washed his orange. `night_moods()` in `l1.py` lifts the grey
  while the view's middle is within `mill.VIVID` (26900-28100), easing over the mood's 900 fall; a span of the night's own vignette,
  mist and motes at whole colour runs across, so nothing else changes.
- **The cut corner hidden.** A length of the thin ribbed tube under the cheek's ring (`HeadMillPipe`, 16x44, its top at the bust's line, his pen cut along its outline, its top softened over 4 px; the coil until 2026-11-22) stands on
  the plinth over the bust's cut edge.
- **Spiders from a hole.** `BP886MILLHOLE` (ballpen: earth mound, dark mouth, grooved collar), 80 west of the plinth, cut along the
  mouth into BACK (behind the spider) and FRONT (over it). The road starts 34 down in it and comes out of the dark over 40 (`Emerge`);
  then the plinth's face and the pipe's. `Machine` draws `Back` pictures behind the walkers and `Front` ones over them in file order.
- **No gates on the road.** The oar's and the rope's are gone, and on his word the map's too: nothing puts him back. Past the
  guasima without the map the line still says where it is, and L2 carries it anyway. Traced: no map, walked 25200 to 26600. The schooner's use asks for both
  (`RequiresItem: "oar,rope"`: a trigger may now name several items) and its `OnLacking` publishes `brothers.lacks.oar`, `.rope` or
  `.oar.rope`, each a line saying what is missing. Traced: none, oar only, both (boards, L2).
- **Balls into the sea.** They still rest east of the head (his choice: push-driven). One he pushes to the wharf goes past the deck
  (`PassesLedges`), down the beach into the sea, bobs 2.5 s (`Sinks`), sinks slowly off the bottom of the view and is broken, so the
  head makes it again. Traced with a test ball, removed after.
- **Not play-tested by him.**

## 2026-11-21: the map beat removed

On his word: the map beat stood in for the Manifesto, and he should have the map to look at any time without earning it. Gone from
`l1_garita.py`: the map on the garita's bench, its drift on the wind to the guasima's limb, the pickup there, the water barrel that was
the step up to it, the line past the guasima and both map lines in English.json. The garita, its ladder and deck, the guasima and its
limb stay as scenery. L1's chapter `Carries` the map, so it is in the jolongo from the first frame. The Manifesto item, used nowhere
since the 2026-11-20 cut, is out of Items.json and English.json. Traced: 23800 to 25600 with no line and no put back.

## 2026-11-21: the Spider Grinding Machine, third pass

- **The hole 50 west.** `HOLE_MOUTH` in `headmill.py` is -130 (was -80), so the spiders walk the ground to the plinth. Rerun: every
  png byte-identical, only the hole's `At` and the road's first points moved in `HeadMill.machine.json`.
- **Balls that vanished in the air.** A ball he broke or that sank was taken out of the world, and the head's remake never put it
  back: the next one let out was neither updated nor drawn. A machine's balls are `Kept` now: broken or sunk, they stay hidden in the
  world till made again. Traced: one kicked apart, made again, let out, landed and rolled.
- **The drop.** A ball leaves the lips drifting 50 east and takes its 280 roll only on landing (`Drop(roll, drift)`); before, it rolled
  92 in the air and from the hole's side landed out of view. A `Thuds` body landing from 24 or more, in view, kicks the view by up to 2
  (blows use 3-8) and puffs a little dust off the ground (`Level.Dust.cs`).
- **Four in all.** Spiders on the way, the one being chewed and balls on land are never more than four: a spider sets out only for a
  ball inside, broken or in the water. The far-from-him reclaim is gone (a ball left on the road is still in the game). While a ball
  lies under the lips the head chews on instead of letting one out onto it.
- **Runs off screen.** The machine runs whenever he is within 2000 of it (the hole to the chin), and waits as it is beyond. The balls
  are world objects and always ran.
- **The sea calmer.** A sinking body no longer pushes the surface with its own bob (it rides the surface, so that fed on itself) and
  its wake is 0.3 of a swimmer's. Traced: four test balls dropped in together, removed after.
- **The hole at 26900** (his follow-up): `HOLE_MOUTH` -300 from the base's 27200, so the spiders walk 170 more of the road. The
  ground there is level (659 against 658). Rerun: png byte-identical again; the 2000 wake now counts from 26900.
- **The cracked ball and its break** (his ask): a hit ball shows `HeadMillBallCracked` (headmill.py's `cracked()`, pen fissures
  drawn on his ball at source size), so the cracks turn with it; the crack plates are only for bodies without a `Cracked` picture.
  `Mend` brings the whole one back. Broken, it goes to `Shards` (ParticleEngine_Shards): its own picture as it was, turned, cut
  into jagged pieces with inked broken faces, landing on the ground and fading, with grit and a puff (`Level.Puff`). Rerun: the
  other HeadMill outputs byte-identical. Traced: three shots (25 each against 60) crack it, then break it at 27912.
- **Not play-tested by him.**

## 2026-12-10: the loma's stumps

At his ask the carboneros' stumps at the forest edge (`l1_loma.py` `edge()`) are L12's chopped stumps from `trocha.py` `stump()`: `BP1623STUMP` at 20600 and behind at 21000 (depth 0.92, flipped), `BP1624STUMPB` at 20900, both on his line with sink 12. All passable scenery, so no collision changed; only those three objects differ in L1.json. The pushable `Stump01` is untouched. `BP335STUMP`/`BP336STUMPB` are in no level now.
