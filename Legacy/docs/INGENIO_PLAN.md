# The ingenio — L5's east end (2026-11-13)

Fabio's ask (2026-11-13): at the far right of L5, el cañaveral, an ingenio azucarero. Get in by climbing a rope to a high window
(Inside's farm). The rope should be slack and loose, bending and reacting to him, "not gifs or simple animations". Inside, 1890s
machinery in the background and puzzles like the reference shots. No transition: going in, the cane, the grass and the other
parallax layers go and the halls' layers come. Then out, on to a flooded stretch of mud he does not swim but walks with strain.
References: `E:\DVLPMNT\Rotonda2x4\Temp Images\game refs\inside\group 2` (16 frames of Inside, for looking at only).

His second round, the same day: the rope jumped high when it touched the building's wall; **no gaps or holes in the floor inside,
and not that kind of puzzle there**; the ingenio three or four times longer; the muddy water at the other end was not seen.

His third round, the same day: the lever stood too close to the shutter it opens; the way out was a white rectangle and should be a
smooth passage like Inside's "getting out" shots; the mud a wedge, not a canoe.

His fourth round, the same night: the end still did not look like Inside's shots (`game refs\inside\factory getting out`, seven
frames in order): the exit was a rectangle in a brick slab, with a white line beside it. "Make him walk over a roof of the ingenio for
a while. Then he has to jump from a height to the mud."

His fifth round (2026-11-14): no ladder out; a side opening, a door or window that leads onto the roof, as Inside's does. The fall
is high, which is fine, but the camera must draw back there and show what is coming ("the player cannot be blind"), only in such
places, the camera elsewhere unchanged; and once he lands in the mud it comes smoothly back to its usual nearness.

His sixth round (2026-11-14): a run started mid-refinery (`--start 29700,-255`) came up without the halls' backdrops and walls.
The Kung Lao watchers go. In their place, two lights fixed at the back of the hall on a tower, a wall or a device, sweeping from
one side to the other; Edison's 1880 bamboo-filament lamp makes electric light possible in 1895, and Cuba was early to it. If the
light finds him, a single watchman up high shouts and sends a dog.

The diary gives it room: on 25 April the night march crosses the railway with "the mill whistles at dusk, electric lights at the end
of the plain". On 5 May, at the ingenio La Mejorana, they sleep in "a rancho fangoso" (DIARIO.md). Nothing is said on screen
inside: Inside has no words.

## The route, west to east (game x)

| x | Beat | Built from |
|---|---|---|
| 16400-19300 | Back into the cane, now ending at `CANE_END` | l5.py |
| 19300-20800 | The batey: the mill's narrow-gauge rails, a loaded wagon left on them, a heap of bagasse, the bell in its frame | BP709, BP710, BP717, BP718 |
| 20800 | The casa de calderas. **The hoist rope** hangs off a beam 48px west of the wall, 640 long, its tail coiled on the ground. Climb it, swing toward the wall near its top, leap through the loft opening (y 128-310) | BP698 (façade), rope |
| 20840-24800 | **The mill hall.** The loft and a ladder down off it, the trapiche under it; the engine and its turning flywheel. **The wagon**, pushed along its rails to the buffer, is the step up to the gallery's edge (330 over the floor, out of reach from the floor or the buffer). On the gallery, a deck into the depth at the shutter's slant, **the lever** (560 back from the partition, the two in one view) rolls up **the first shutter**, which closes the way through the partition at the gallery's height, and pulled again lets it down; a landing past it, and the floor of the next hall below, where a second lever by the landing ladder works the same shutter both ways, so he can come back | BP704-BP712, BP721, BP760-BP763, BP1883-BP1884 |
| 24840-28400 | **The boiling house.** The kettle battery on the floor, its fires glowing. **The second shutter** is up only while **the plate** 370px before it is weighed down: off it, he cannot reach the shutter before it is down past his head, so **the hogshead** is pushed onto the plate to hold it | BP713, BP715, BP760, BP761, BP764 |
| 28440-31800 | **The purging house** (sixth round). Centrifuges, racks of sugar-cone moulds. **Two arc lamps** on lattice masts at the back (29380 and 30830, trunnions at y 170) sweep their beams to and fro over the floor, each its own 1000px (28860-29860, 30360-31360), slow at the turns; the lamp's housing turns with its beam. Six hogsheads to hide in, three under each sweep. Between the sweeps, **the watchman** on his lookout (30010, platform y 250), his dog lying at its foot. Lit out of cover for an eighth of a second, he is seen (`seen.ingenio`): the beam stays on him, the watchman shouts with his arm thrown out, and the dog runs at him (400px/s, the hall only) and brings him down, back to the checkpoint at the hall's door (28600). The partition at its end is open low | BP714, BP715, BP767, BP771-BP775, Searchlight, FarmDog (loose) |
| 31840-34800 | **The sugar store.** Sacks stacked; **the hoist** by the east end: on its board he pulls the brake chain and the hoist runs, up and down, the hogshead counterweight against the board, which takes him up its shaft to the east loft | BP705, BP715, BP716, BP765, BP766 |
| 34800-34840 | **The open end** of the store (seventh round, no door): the east loft's floor runs out onto the next roof under the store's eave beam, a cathead over it; above, the casa's upper body (its stepped blocks and the water tank on stilts, Inside's tank). Behind the roof he climbs, **the casa's back range** (34784-35900), the store's back wall turning its corner into it, stepping down east; behind the long roof, lighter, **the far range** (36120-37060): the purging house under its louvred lantern, a lean-to, the chimney | BP768, BP776, BP777 |
| 34840-37120 | **The roofs**, fifth round: a zinc gutter at the wall, then the next roof rising about 30 degrees to the ridge (y -400) at 35970, the ridge with a board and two vent stacks on guy wires, a step down (y -340), the long roof with zinc patches and a third stack, the end over the drop. Dark under them to the ground | BP769, BP770 |
| 37120-38320 | **The drop** of about 1050px off the roof's end into **the flood**, a wedge: deepest 380 out from the end wall, where a walk off the roof comes down, its bed rising steadily east until it runs out to nothing (water `Mire`), opaque brown, the near grass gone over it (`Bare`); a molasses tank on legs, a fence, a cart sunk to its axle. **The camera draws back** over it (`Reveals`, below) | BP719, BP720, BP397, BP398 |
| 39160 | The chapter ends | l5_ingenio.ENDS_AT |

No floor inside has a gap: the partitions are walls the height of the building with their way through low, closed by a shutter or open.

## No transition

- **In**: `ingenio.in` (`Remember`ed, so a death inside keeps it) fires once his body is past the west wall's thickness, beyond any
  swing of the rope. Sixth round: its trigger runs on from there to past the chapter's end at every height, so a `--start` (or
  anything else that puts him) anywhere past the wall is in as well. Before, only the loft opening fired it, and a start in the
  refinery came up with the cane's layers, no halls, no dark and no roofs. The façade vanishes, the dark that closes the view past the west wall appears (BP700), the cane's layers and the
  far grass go, the halls' layers (`0013/LayerIn0`-`2`) come, and the room goes dark (`Rooms`). Shafts of daylight come in at the loft
  opening and the halls' high windows. **Since 2026-11-20 the way in is the church's threshold instead (below, "The casa through
  the church's lens"):** `ingenio.in` still fires there, but only the roofs, the back and far ranges wait on it now.
- **Out** (fifth round, opened up in the seventh): no signal, a cut-away, as Inside's "getting out" is. From `ingenio.in` on, the
  halls' layers fill the view west of `SPLIT_X` (33200); from there to the store's open end (34800) they are drawn only under the
  store's roof line (y -170) and the cane's layers over it (`Cut` with a y band); east of it it is all day. The back range stands
  over that seam, so the open end shows building, never the hills (the fifth round's door showed the hills through it, cut on a
  straight line: Fabio, 2026-11-14). The room's dark is split the same way (a second room with `Top`) and thins out over 460px past
  the open end, so he climbs out of the dark into the day with no edge. He walks off the loft straight onto the next roof and up it.
  The fourth round's ladder and hatch are gone. BP699 (the old lean-to) and BP701 (the white card) are no longer laid; their files stay in the repo.
- **The camera draws back over the drop** (fifth round, `Reveals` in a level: [From, To] in x, `Zoom` the farthest it goes,
  `Reach` how far either side of him it looks). Only inside a reveal, and only while he is on the ground or in water, the camera
  measures the deepest drop within reach of him, the nearer ones counting fully and the farthest fading out, and draws back until
  the drop and the ground past it are in the frame, his feet raised to keep it in view. In the air it holds what it had, so the
  whole fall keeps its view. Once he is down, in the mud, it eases back to the usual nearness in about a second, straight from
  where it was. L5 has one, from the ridge to the mud's end, `Zoom` 0.5: walking, it starts drawing back about 600px before the edge
  and is fully out about 200px before it. A chapter without `Reveals` never zooms, and every pass that turns world into screen keeps its exact old arithmetic
  at zoom 1.

## What the engine gained

- **The rope is a chain now** (`RopeObject.cs`, all ropes in the game). Verlet points 14px apart, slack and inextensible. While
  held, the stretch above his hands is drawn taut under him and the tail below swings on its own inertia. A free rope gives way when
  he walks through it and lies coiled where it reaches the ground. **Up/Down climb along a held rope**, pumping is unchanged, and
  **Space (leap) lets go**: Up no longer does. It is caught anywhere on its lower part (`CatchFrom`, default half), not only at its
  end, and his speed across it becomes swing. A swing into a wall stops against it.
- **A rope against a wall** (second round): a point lands on a top only if it came down onto it; one that runs into a solid's side is
  put back out the way it came. Before, any point under a wall's top was lifted onto it, which threw the tail up the wall. A rider
  caught a hair inside a wall can swing out of it: a step is refused only if it takes him deeper in.
- **Rolling shutters**: a `Door` with `Rises` rolls up into its lintel instead of sinking into the floor, over `Seconds`.
- **Watchers that pass cover**: a Watcher with `PassesHidden` walks on past Martí while he is in cover instead of stopping at his
  body. The ingenio's two had it until the sixth round took them out; the engine keeps it, L2's watchers are as they were.
- **Searchlights** (sixth round, `Searchlight` creature, `Searchlight.cs`): `Position` is the lamp's trunnion, `MinX`/`MaxX` the floor
  its beam's pool sweeps, `Pace` the pool's speed, `Phase` where in its sweep it starts (in passes). Seen through the beam's cone
  out of cover (`PlayerHidden`) for 0.12s, it publishes `WakeSignal` and follows him. The beam is drawn as a cone and a pool that
  lift the night (`AddLight` now takes a turned area) and are laid over it additively (`Level.AddBeam`).
- **A loose dog** (sixth round): a `FarmDog` with `WakesOn` has no post or chain; it lies where it is until that signal, then runs
  at him between `MinX` and `MaxX`. Without `WakesOn` it is L3's chained dog, unchanged.
- **A moving platform with a rope** (`HangsFrom` [x, y]) to a sheave, and a passable moving object no longer pushes him about.
- **Mud** (`Mire` on a water): waded at any depth, at 0.32 of his walk, in the push's slow stride, and a jump starts at half the launch.
- **Rooms** (`Rooms` in a level): a span that is dark only between two signals.
- **Bottom layers** honour `ShownAfter`/`HiddenAfter`, as the top ones did.
- **Layers cut at a wall** (third round): `Cut` [from, to] in world x keeps a top or bottom layer to the screen columns over that
  stretch (a scissor), so two backdrops meet at a wall with no fade and no signal. Fourth round: `Cut` [from, to, top, bottom] also
  keeps it between two world y, so a layer can be cut at a roof line; a layer laid twice with two cuts fills an L.
- **A room with a roof** (fourth round): `Top` on a room makes it dark only under that world y (faded in over 120px under it).
- **No shadow left in the air** (fourth round): his drop shadow stays on the ground he left during a jump, as before, but is gone once
  he has fallen below that ground; off the roof's end it hung in mid-air. This holds everywhere in the game.
- L5's `TopY` is now -1100, so the view can rise over the roofs.
- `--remember a,b` on a headless run seeds signals as already fired, to shoot a chapter past a turn.

## The casa through the church's lens, and the way in as the church's (2026-11-20)

Fabio: "apply the same 3D approach and entrance/cross-view band/sweep beat we have for the church in L2 to the refinery (ingenio) in
L5" (CHURCH_PLAN.md, "Thresholds" and "The church as Inside's buildings"). The rope, the loft opening, the halls and every puzzle are
as they were.

- **The casa drawn in 3D** (`tools/ballpen/casa.py`, `BP875CASA`): the church's camera (its distance, its place 1230 west, no tilt,
  the eye solved so the foot runs at the plane's slant), here standing on the batey. The west gable is edge on to his way and falls
  away to its far corner at the left, lime over brick, quoins at both corners, the loft opening in it on his line (its far jamb's
  reveal lit, the sill seen from above, the shutter swung back flat on the far side), the hoist beam out over the rope on a knee
  brace, the block at the rope's pivot (`ingenio.PIVOT`, unchanged), a ribbed steam pipe down to the ground. Past the near corner
  (21084) the long south wall faces the view flat, lime gone grey in shade, a string course at the loft's floor, three tall louvred
  windows, the main door barred; its tiled roof seen from above, zinc patches, the ventilator along the ridge, the brick chimney
  behind. It replaces the flat façade `BP698` (no longer laid). church.py is not touched: casa.py takes its camera numbers.
- **The batey is a deep plane** (the-plane-has-depth): the cañaveral's last piece (`BP456`-`BP458`, `l5.py` `YARD_DEPTH`) widens from
  the cane's 34 to 170 over his line between 19400 and 19800 and runs that deep to the west wall, so the gable's far corner (20498,
  145 up) stands on it. The casa is listed after the treads, as the church front is.
- **The look up** (`LOOK` 19500-20300, `Reveals` `Above` 1200, `Zoom` 0.55): crossing the batey the camera draws back to show the
  casa to its chimney, as the church's square does; it is back in by the rope.
- **The way in** (`DOOR` in `l5_ingenio.py`, `kit.Threshold`): the gable's line `X` is the west wall (20800). Once his middle is past
  `At` 20850 (the engine's new `At`: at the top of the rope a full swing carries his middle to about 20800, so a crossing at the wall
  would start the sweep and run it back mid-swing), the halls sweep in from the right over 1.4 s behind the gable cut through.
  `Band` `BP877CASAWALLCUT` (84 wide at `Near` 1.3, so the wall is 64.6 thick at his line): lime render, brick facing, the rubble
  core, the brick lining, the mill hall's sooty plaster; the loft's beam end let into it at the floor's height (level with the south
  wall's string course where the band rests), an iron tie under the eaves with its anchor plate, one of his ribbed pipes (a steam
  pipe) through the core. `Face` `BP878CASAWALLFACE`, the gable's inner face. `Anchor` 21163, where the gable's inner face meets the
  south wall; `Settle` 240. Past the face he is behind the opening's near jamb and the gable on from it (`BP876CASANEAR`, `casa.py
  --near`), as in the church.
- **What is on which side**: the casa and its near plate are `Outside`; every still of the halls is `Inside` (over the roof the west
  wall's top and the partitions would show otherwise); the cane's layers and the near grass where the halls are drawn are `Outside`,
  the halls' layers `Inside`; over the store's roof and past its open end the cane always shows, as before. The dark card past the
  west wall (`BP700`) and the wall behind the opening are gone: from inside, west of the sweep the batey and the gable show, and he
  can walk back out over the sill and drop to the batey (the sweep runs back), then climb in again.
- **Engine**: `Rooms` and `Lights` take `Inside: <threshold>`. A room's dark is laid only on the inside of the sweeping line, so the
  halls' dark comes in with them and never lies on the outside's south wall; a light comes up (over 0.6 s) only once the sweep has
  passed its west edge, so the loft opening's daylight shaft never glows on the gable outside. `ThresholdModel.At`.
- **Verified** (headless, traces and shots): the whole way in from the batey (catch the rope, climb, push, leap, pull up onto the
  sill, `ingenio.in`, `threshold the loft opening in with him at 20974`, on along the loft); the sweep frame by frame; walking back
  out (the sweep runs back, he drops to the batey at 20646); a start at 29700,-255 comes up in the halls; walking out of the store's
  open end and up the roof as before. Not play-tested.
- **Open**: the band's width (84) and the face's darkness are guesses, as the church's were; the south wall's grey and the gable's
  sizes are mine; whether the ventilator and the chimney stay.

## Files

- Art: `tools/ballpen/casa.py` (BP875-BP878, the casa in 3D and its threshold's band and face, since 2026-11-20);
  `tools/ballpen/ingenio.py` (BP698-BP721, BP760-BP767, and the world numbers the level reads); halls' layers in
  `backdrop_l5.py` (`LayerIn0`-`2`). Ground: plan `L5_ingenio` (BP722-BP757, twelve pieces from the west wall).
- Level: `tools/levels/l5_ingenio.py`, called by `l5.py`. Run `py tools/levels/l5.py`.

## Verified (headless runs with traces and shots, 2026-11-13, second round)

- **The rope against the wall**: swung into the west wall, he stops against it and the tail hangs down its face; nothing jumps up
  it. Caught a few pixels inside the wall (which used to freeze him there), he swings out. The entry is unchanged: up the rope, a
  lean toward the wall, the leap, onto the loft, `ingenio.in`. L1's corral liana still catches and swings.
- **Mill hall**: the wagon pushed to the buffer (about 4s), up onto it, a jump from its end catches the gallery's edge and pulls up.
  The lever (E) rolls the first shutter up beside him in 2.6s, in view; through it, the landing, and off its end to the floor unhurt
  (the ladder there is for climbing back: Down at a ladder's top does not take it).
- **Boiling house**: the hogshead pushed onto the plate holds the shutter up; over the hogshead and through. **The cheat fails**:
  standing on the plate opens it, but a run from there at full speed finds it down again before he arrives.
- **Purging house**: hidden in the middle hogshead of each watch, the watcher walks past him and on; out behind his back, never
  seen, both watches. Walking straight through in the open: seen and caught by the second.
- **Sugar store**: on the board, E on the brake chain; the board rides up its shaft with the counterweight coming down against it,
  onto the east loft, out of the opening (`ingenio.out`), down the roof, into the flood. The hoist keeps running once freed, so a
  fall off it is never a dead end.
- **The flood**: an opaque brown sheet with no grass over it, him in it to the waist, hunched; about 15s across.

Third round (headless, shots):
- **The lever** at 24240: pulled (E), the shutter at 24800 is up in the same view 2.4s later; walked east, through it, off the landing.
- **The way out**: walking the east loft from 34480, the day shows past the east wall, the halls dark to its west; through the opening,
  down the roof, the halls still dark in the left of the view. No white card, no swap. The hall floor by the west wall shows no near
  grass (it is cut to east of the east wall).
- **The flood**: the mud is a wedge in the shots, deepest under the roof's foot; he lands in it, wades east rising with the bed, leaves
  the mud's slow walk about 36300 and reaches `canaveral.ends`.

Fourth round (headless, traces and shots):
- **The ladder**: from the east loft, Up takes the ladder, he climbs to the hatch and Right steps him off onto the roof at y -170.
- **The roofs**: one walk with Right held from the hatch to the end: up the slope, along the ridge, down the step, about 14s; then
  off the end. Walking east along the loft instead, he stops against the end wall at 34800.
- **The drop**: about 1050px; he splashes into the mud at about 37620 (thigh deep), wades out with the mud's slow walk by about
  37860, and reaches `canaveral.ends`. No fall hurts him in this game.

Fifth round (headless, traces and shots, 2026-11-14):
- **The door**: walking the east loft from 34480 with Right held, he goes through the door and up the next roof without a stop;
  from inside, the door is daylight with the leaf open and a shaft of light in onto the loft.
- **The reveal**: walked from the ridge, zoom 0.90 at 36509, 0.50 by 36929, held 0.50 through the whole fall; in the mud at 37624
  it is back to 1 about a second later, the camera's height moving only 137 to 158 on the way. Run off at full speed, he lands
  further out (about 38080), and it comes back the same way. At the edge the frame shows the mud, the tank and the cart below him.
- **Elsewhere unchanged**: the same scripted L4 run on the build before and after gives the same trace line for line, camera height
  included; L1's opening frame differs only where its randomly placed hens differ from run to run on either build.

Sixth round (headless, traces and shots, 2026-11-14):
- **The start**: `--start 29700,-255` now fires `ingenio.in` on the first frame; the halls' layers, the dark and the walls are there.
- **Seen**: stood in the open at 29500, lamp 0 finds him in about a second; the watchman shouts, the dog is loosed from 29950,
  reaches him and brings him down; he comes back at 28600. Running straight through with Shift held: seen at 29573, the same.
- **Hidden**: stood in the hogshead at 29340 for 16s, the beam passes over him several times (shots) and he is never seen.
- **The route**: from 28600, running between hogsheads and waiting in two of them for the beams to turn (`Right,LeftShift@1.0-2.96;
  4.36-8.39;9.7-12.4` at this build's phases), he reaches 31723 unseen. In play the lamps have been sweeping since the chapter
  loaded, so the waits are read off the beams, not timed.

Seventh round (headless, a trace and shots, 2026-11-14; Fabio: the arc lamps' light ended on a flat line, and the door still split
the building from the hills on a straight line; do as Inside's "getting out", the opening part of the building, building still
behind him on the roof):
- **The beams**: the cone thins to nothing over its last third into its pool on the floor (`MakeSpot` in Level.Fire.cs); no flat foot.
- **The open end**: from the east loft, building through it (the back range), the store's eave beam and cathead over it; on the
  slope the back range behind him, stepped against the sky; on the ridge and the long roof the far range and its chimney ahead.
- **Walking out**: Right held from 34480, he goes off the loft and up the roof without a stop, on the ridge (y -553) by 35923.
- **Elsewhere**: L3's chained farm dog wakes, strains and bites as before.

**Not play-tested by hand**, and the route was proved beat by beat, not in one run.

## Open, for Fabio

1. The rope's new handling reaches every rope in the game. Say if the old ropes should keep the end-only catch.
2. His farol lights 300px round him inside, which lifts the dark Inside would keep. Should the farol go out in the halls?
3. Sixth round: the dog's bite is lethal (`DOG_BITE` 1000 in `l5_ingenio.py`), back to the hall's door, as Inside's dogs are.
   A smaller number makes it a bite he can run on from, the dog after him to the hall's end. The dog and the watchman are pen
   stand-ins (the dog is L3's rig) until he draws them.
4. The door taken out of L2 (BP692-BP695, `tools/ballpen/gate.py`) is kept for later, as asked.
5. Up on the roofs the cane's layers sink with the height, so under the hills the plain shows as a flat teal band, which can read
   as sea. Inside has fog there. The grey fog saved from L1 could go over the roofs, if he wants it.
