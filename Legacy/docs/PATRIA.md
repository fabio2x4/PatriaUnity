# Patria — direction, state and plan

Working handoff document. Read this first after a context reset.

**What the game is becoming:** a 2D action platformer in which José Martí walks a century
of the Cuba built in his name. Real places, Cuban silkscreen art.
**This release (Fabio, 2026-11-01):** his own road in 1895, nine chapters from Montecristi to Dos Ríos; the century
after him is kept for later releases. See *L1A cut in two, and the chapters renumbered* in 3.4a.
Full pitch: https://claude.ai/code/artifact/f2c0359e-603d-444d-abd2-22908b2dd7cd

**The tonal target, in one line:** *Limbo, Trine 2, Zelda, the latest Donkey Kong, Soul Reaver, Inside and Gris, with action
and a story* (Principle 1, section 0). Atmosphere and environmental interaction carry it; combat exists but is not the
point, and never the only verb in a chapter.

---

## 0. Principle 1 — carved in stone (2026-10-31)

Fabio, 2026-10-31: this is the number one principle of the game. Every session works inside it, and no trim, plan or
refactor removes or softens it without his word.

**What the game is.** Cuba, and José Martí walking it. Told in the language of the ICAIC poster, the Cuban silkscreen
(*serigrafía*): flat inks printed on *papel*. Driven by Fabio's own drawings. His pen is the source of the look, and the
tools (ballpen, PMNGInk) serve it and never replace it.

**What it plays like.** Not one game but these together: **Limbo, Trine 2, Zelda, the latest Donkey Kong, Soul Reaver,
Inside and Gris.**
- **Limbo and Inside:** one continuous scene, silhouettes, physical puzzles, no hand-holding.
- **Trine 2:** busy depth, light and water, physical puzzles with more than one way through, and nothing that strands him.
- **Zelda:** what he finds is needed. Items open the way on, in order, so the chapter is played in sequence. A lock seen
  early is opened by an item found later, and going back for it inside the same level is part of the game. A lock says
  what it wants (`OnLacking`).
- **Soul Reaver:** the world itself is the puzzle, a connected place he comes back through.
- **The latest Donkey Kong:** the world moves around him, with things happening at every depth.
- **Gris:** tone and colour carry the feeling: depth by tone, tall trees, restraint.

**What every stretch keeps.** L1A and L3 as they stand on 2026-10-31 are the reference:
- **the ballpen:** terrain, props and buildings drawn in Fabio's ballpoint (`tools/ballpen`, the ballpen skill), the
  default for all new art;
- **tall trees** crossing the view in front, and more at their own depths behind;
- **the puzzles:** physical ones (Trine) and item locks (Zelda), sequential and hard to beat;
- **the colours:** cards that vary within a scene (bark on rojo, brown and crimson; crowns on turquesa; walls on papel,
  ocre and brown), never one ink for a whole stretch;
- **moving parts in the background:** something alive at more than one depth on every screen.

The working recipe for a stretch is in 3.4d. The tone rules are in 1.

---

## 1. What that means concretely

Limbo-like, translated into decisions already made:

- **Not every interaction is combative.** Levers, crates, pressure plates, doors and
  trigger volumes exist and work. A chapter can be built with no fighting at all.
- **Bosses are institutions, not leaders** — a mural, a sightline, a camp, a mob, a
  broadcast. Fidel and Che appear in only two chapters, so they land.
- **Silhouette-first art.** Flat silkscreen inks; if a sprite does not read as a black
  shape at 32px, it is wrong.
- **Restraint in the writing.** Chapter cards give a place, a date and one line. No
  monologues, no on-screen politics.
- **Violence should feel like a cost.** The hit feel is good enough that the game can
  afford to make the player uneasy about using it.
- **One chapter has no combat at all** (the Straits, chapter 08 — a raft, no ground, no
  enemies) and one has combat that deliberately fails (11J, chapter 09 — crowds).

Tone rules agreed: elegiac not triumphant; not a revenge fantasy; not US politics; no
nostalgia for 1958; every date traceable to a source.

---

## 2. What is built and play-tested

Engine, all confirmed working in play:

| Area | State |
|---|---|
| Toolchain | .NET 8, MonoGame 3.8.5.1 DesktopGL, NuGet, no XACT |
| Physics | Frame-rate independent, axis-separated collision, slopes via height field |
| Feel | Knockback, hitstop, invulnerability, coyote time, jump buffering, variable jump |
| Contact shadow | Stays on the last ground under the body, shrinking and fading with height, so a jump reads |
| Camera | Damped follow, speed-driven look-ahead, whole-pixel output |
| Presentation | 1366×768 design resolution letterboxed to any window; F11 / F1-F3 |
| Levels | JSON only, `Content/Levels/*.json`, validated at startup; `PlayerStart` and `Checkpoints` authored per chapter |
| Chapters | `Chapter` block: place, date, epigraph, ink, CombatEnabled, Next, IsFinal |
| Chapter card | Place / date / one line over a band, fades, ignores the camera |
| Actors | Data-driven `Brain`: Idle, Patrol, Watch, Flee, Follow, RangedAttack; a behaviour publishes a signal when it takes over |
| Interaction | EventBus, trigger volumes, animated doors, pushable crates, pressure plates |
| Signals | Platforms start/stop/toggle, enemies spawn, reactions play cues, shake or cut the camera, chain after a delay, end the chapter; triggers gate on `After` / `Until`; `Remember` carries a signal between chapters |
| Restart | Rebuilds every solid, trigger and reaction from the models; a checkpoint restores the signals that had fired, so what was solved stays solved |
| Shaders | `Silkscreen.fx`: palette quantise, paper grain, vignette, plus the layer haze. F4 walks off / paper / paper + haze / half press / full press |
| Content memory | Per-level `ContentManager`, freed on level change |
| Debug | Q console: colliders, trigger volumes (yellow / green / grey), last six signals |
| Level checks | Startup validation cross-references every signal name and cue; mismatches land in `<level>.json.warnings` |
| Sheets | Animation tables read from `<sheet>.anim.json` as PMNGInk bakes them, hand-typed list as fallback |
| Looks | The three men in more than one look, a set of sheets each: `SS003MARTI_SEPIA` (everyday), `_ETCHED`, `_INK` (the original pen, kept for a level or a mode of its own). Levels name only the man; `Chapter.Look` or `Level.WearLook` picks the look, `Looks.cs` holds the list, only the one worn is in memory. Photographs baked by `tools/sprites/photo.py`, cell for cell the pen's. F5 or `--look INK` to try |
| Particles | Emitters declared in the level file, running all chapter or bursting on a signal |

**Animation tables are data.** A sprite reads `Content/Images/<sheet>.anim.json` — exactly
what `PMNGInk bake` writes — and falls back to the list typed into the sprite class only
when there is no file. `SS003MARTI_INK.anim.json` (baked by `tools/sprites/marti.py`) is live; every other sheet is
still hand-typed. The fallback and the file must say the same thing, because both now
drive playback, not just frame widths. Three things matter when baking one:

- **Row order is free.** A sprite finds its row by matching `State`, so a rebaked sheet may
  list its rows in any order. `Loop` is honoured: a row that does not loop plays once and
  then reverts to Stand, or stays down if the state is a dying one.
- **The sheet name is the bare name**, no folder. `Level` sets it on the player's texture
  explicitly, because the content pipeline's own name carries the folder.
- A table that will not parse writes `<sheet>.anim.json.error` beside itself and the
  hand-typed list takes over, so a bad bake degrades rather than crashes.
- **A missing row is silent by nature** — playback keeps whatever was showing, so the wrong
  animation runs with nothing to say why. Each sprite class declares the states it can
  enter, and a sheet short of one writes `<sheet>.anim.warnings`. The Q console shows
  `Anim tables: N baked, M typed`, plus how many sheets are short of rows.

Tools in the solution:

- **`PMNGBishop`** — surface point editor, writes real `SurfaceModel` JSON.
- **`PMNGInk`** — silkscreen pipeline. `ink`, `plate`, `press`, `swap`, `trim`, `pack`,
  `bake`, `newrig`. Verified end to end on a real drawing:
  https://claude.ai/code/artifact/d59e462e-704e-40c6-8f70-bc4b1f3bc764
- **`.claude/skills/silkscreen/`** — the house art style as a skill.
- **`tools/ballpen/`** — Fabio's ballpoint with a hint of biomechanics, drawn from JSON op lists in
  `art/ballpen/` into `BP` textures; `terrain.py` makes ground, tread and lip from walk lines. Since
  2026-10-26 the default for new terrain and props. L3's hillside redrawn is the worked example.
- **`.claude/skills/ballpen/`** — that style as a skill; silkscreen is kept unchanged to go back to.

---

## 3. Pending work, in priority order

**The next work is 3.4d, the cañada longer and its look everywhere (planned 2026-10-29),** after 3.4c, L3 deeper: Trine water, a Limbo log at the river, a Gris palmar
and a Trine gorge, in four milestones. The Phases in section 7 (the 2.5D pass) are built. What follows here is the
backlog from before them.

### 3.1 Interaction, to finish the Limbo layer

- **Remembered state is coarse.** `StartsOpenIf` and `StartsMovingIf` cover a door and a
  platform; a chapter cannot yet start with a crate moved, a trigger spent, or an actor
  gone.
- ~~**A crate cannot rotate**~~ **A crate leans with the ground under it.** It reads the surface
  half its own width either side of its middle and turns to the line between them, eased rather
  than set, so it settles into a hill and comes back level over a crest. Drawn about the middle of
  its **base**, because a box turns on the corner still touching the ground — about its middle it
  would bury one half in the hill and lift the other off it. The collider stays an AABB, which is
  wrong in principle and invisible at this size; what the eye compares is the base against the
  line it sits on.

**A platform can no longer drive a crate into a ceiling.** The crate's mass is not discarded:
the platform is turned back, so platform, crate and lid stack like three solid blocks and the
platform only reaches the lid once the crate is off it. The clamp still holds the crate under
the lid as a backstop, for a support that cannot turn round. Three things had to agree for that
to work, and each was a bug on its own:

- Both ways a crate moves up obey the lid. `RideSupport` carries it with the platform, but
  `SettleOnSupport` also lifts it by up to `SettleReach`, and at a platform's ~1.4px a frame
  that alone walked the crate through a lid a pixel at a time.
- **A surface above the crate is never a landing.** The falling search only accepts ground at
  or below the crate's bottom — correctly, or a crate would snap upward onto things. So a
  pinned crate that loses its support does not land back on the platform underneath it; it
  falls straight through and out of the world. It has to keep the support instead.
- That keeping has to happen **before** the probe test, not after. A platform climbing away
  leaves the 4px settle window entirely, and the old code returned "no support" there long
  before any pin could be consulted. `SupportRoseAbove` separates a support that climbed
  clear above the crate, which is coming back, from one that slid out sideways, which is not.

**A rising platform can now collect a crate.** It never could: the landing search wants a
surface inside the crate's swept box *and* at or below its feet, and a platform climbing at
a pixel a frame has already crossed the feet by the time the two boxes overlap. So a lift
rose straight through a crate and the crate settled on the ground underneath — which is what
a platform passing through a crate looks like. A riser — an `IMotorised` that is active and
moving up — may now reach up by one `StepHeight` to take the crate, and that collection is a
lift like any other, so it obeys the lid too.

**Solids do not collide with each other, and are not meant to.** `HandleCollisions` takes a
`Sprite`: the player and the actors collide with world objects, and world objects ignore one
another entirely. A platform will pass through a static, a door or another platform. Anything
that has to notice a solid asks for itself, which is what the stacking subsystem below does.

#### The stacking subsystem

Three small capability interfaces on top of `StillObject`, so a stack is composable and can be
authored anywhere rather than being a special case wired into one platform:

| Piece | Who has it | What it means |
|---|---|---|
| `Displacement` on `StillObject` | every solid; only movers set it | whole pixels this solid moved this frame |
| `ISupported` | `PushableObject` | rests on something, and names what |
| `IYieldsToLoad` | `MovingObject`, `SlopedMovingObject`, `PushableObject` | can be turned back by what it carries |
| `Level.ClearanceAbove` | the level | the one answer to what is over a body head |

Carrying goes **up** the stack and refusal goes **down** it. A crate rides whatever it rests on
by reading that thing's `Displacement`, so it does not care whether it is standing on a platform
or on another crate — a stack is supports all the way down. When the top of the stack meets a
lid, it calls `TurnBackVertically` on its support; a platform turns round, and a crate has
nothing to turn, so it passes the call on to its own support. The whole column stops as one, and
the platform only reaches the lid once the crate is taken off it.

**A sprite is a load too.** `MovingObject.RideVertical` clamps the rider's rise against the same
headroom test and turns the platform back, so the player is no longer driven head-first into a
ceiling and squeezed out sideways along the shallowest axis. He is not part of the stack — a
sprite has no `Support` and cannot be stood on — but he stops a platform exactly as a crate does.

`Level.ClearanceAbove` is the one implementation of "what is over this body's head", so a crate
and a player cannot disagree about what counts as a lid. It skips the body itself, whatever is
carrying it, anything resting on it, and every `ISurfaced` object.

Two rules keep it honest, and both were bugs first:

- **`Displacement` is what the support did, not what its motor intended.** Read from the
  position it actually landed on, after that platform has rounded itself to whole pixels, so a
  rider can never drift a fraction away from the thing it stands on.
- **What rests on you is a load, not a lid.** The ceiling search skips anything whose
  `ISupported.Support` is this object. Without that a crate reads the crate stacked on it as a
  ceiling, refuses to rise at all, and the column jams on the ground.

Slopes are skipped as ceilings, for the same reason a slope is not solid to a spawn: the
surface solver only ever lands a body on the top of one, so there is no underside to hit.
Under `--trace` a crate says when a lid stops it, once per stop rather than once per frame.

**A crate authored inside the ground is lifted onto it, once.** The falling search accepts only
ground at or below the feet — it has to, or a crate would snap upward onto whatever it passed — so
a body whose authored Y put it a few pixels under the surface fell through the world instead of
resting on it. `PlaceOnGround` runs on the first update, finds the highest surface actually cutting
through the body, and stands it on that. It is a safety net rather than a licence: the line it
writes under `--trace` names the body and where it had to be moved to, and both crates in level 1
write one, because trimming `GR032` changed the collider under an authored Y that used to be right.
They had been falling out of the world within seconds of the chapter starting.

#### The mechanism catalogue

**Naming.** The level file calls them `kind` and the code calls them world objects, which covers
terrain too. The ones with behaviour are **mechanisms**: an authored solid or volume that does
something. Terrain is what you stand on; a mechanism is what you play with.

Built: `door`, `crate` (one wooden crate in any picture: weight 1, two blows or a 180px drop break it, `CrateObjectModel`; `BreakSignal` for what it holds, `Needed` for one that comes back), `pushable` for other bodies (pushed, and pulled with A), `moving` and `slopedMoving` platforms, `responsive`, and trigger
volumes doing duty as levers, plates and buttons — plus the stacking subsystem above, which any
new mechanism inherits by setting `Displacement`.

Wanted, in the Limbo vocabulary, roughly in the order they should be built:

| Mechanism | State |
|---|---|
| ~~**Hazard**~~ | built |
| ~~**Rolling rock**~~ | built |
| ~~**Falling block**~~ | built |
| ~~**Pendulum / hanging platform**~~ | built |
| ~~**Rope / chain**~~ | built, but see below |

#### The next batch, in the order to build it

Fabio's list, 2026-09-04. Three of these are already here in some form — noted so nothing is built
twice — and several of the rest are small because a capability they need already exists.

| Mechanism | What the player does | Typical puzzle use | Where it stands |
|---|---|---|---|
| **Levers** | Pulls, activates | Doors, lifts, machinery | **Built.** A `Triggers[]` entry with `OnUse`, acted on with **E**. The L22 demo lever at 4150 opens a door. A drawn lever is hauled with the `ExertForce` row: the trigger's `Exert` (seconds until it gives), `ExertAt` (the still) and `ExertGrip` (its knob in the picture; he hauls from the side away from the knob), as L7's gallery lever |
| **Switches / buttons** | Activates | Turns mechanisms on and off | **Built.** The same trigger with `OnEnter`; `Requires` decides whether a player, a crate or either holds it down, and `MinWeight` how heavy a crate must be |
| ~~**Traps**~~ | Avoids, disarms, uses | Environmental puzzles | **Built.** `Hurts` makes any solid a trap, and `DisarmsOn` is the lever that makes one safe |
| ~~**Breakable objects**~~ | Destroys, breaks through | Opens a way on | **Built.** `Toughness` on any solid, `BreakSignal` for what it sets off; `BreaksOn` breaks one on a signal, `BreaksInto: Splinters` for wood |
| ~~**Electricity**~~ | Avoids, times, switches | Timing puzzles | **Built.** `OnSeconds` / `OffSeconds` / `PhaseSeconds` pulse a hazard, and `Passable` lets one be walked into |
| ~~**Bear traps**~~ | Triggers, moves, re-uses | Becomes a puzzle object | **Built.** `HoldsFor` seconds of grip; he mashes a direction to cut it short, and it sets again once he is clear. Authored on a `pushable` it can be shoved where you want it |
| ~~**Pulleys**~~ | Moves attached objects | Raises and lowers platforms | **Built.** Two cars on one rope; load decides which way it runs. `Ropes`, `Wheel`, `Rise`, `Drop`, `Settle` |
| ~~**Water**~~ | Swims, floats | Changes traversal entirely | **Built.** A volume with `Buoyancy`, `Drag` and an optional `Bed`; the jump key is a stroke. Chapter 08 can be authored |
| ~~**Floating objects**~~ | Pushes, stands on | Crossing water | **Built.** `"Floats": true` on any `pushable`; a swimmer can shove one, and it can be stood on |
| ~~**Water troughs**~~ | Tips with his weight, a crate's, the water's | Turns water from one place to another; a ramp held by what it holds | **Built 2026-11-26** (Trine 2's logs). `kind: "trough"`: a hollowed palm trunk on a pin (`Pivot`, `Pin`, picture rows `Rim`/`FarRim`/`Bed`/`Belly`, `Ends`), `MaxTilt`, `Mass`, `Lean` (kg more at one end), `Closed` West/East (a riveted plate holds the water), `KnockSignal`, `FullSignal`. The water in it is a shallow-water channel; it pours from a low open end and spills over a brim-full rim. `kind: "spring"` is a jet from a point (`Velocity`, `Flow`, `Thickness`, `RunsOn`/`StopsOn`); in L21 it leaves an iron spout in a limestone column (`BP1018SPOUTROCK`, 23642). Every jet is parcels falling on their own (`WaterStream.cs`), caught by troughs, splashing off him, crates and wood, stirring pools, puddling on the ground (`Level.Troughs.cs`). Art: `tools/ballpen/troughs.py`. Test instance in L21 at 23840-25200 |
| **Inside beats: flooding tank, hand wheel, chain-link fence** | Throws a lever and floats up on the rising water; winds a hung platform to him and rides it back; climbs a fence and goes over its top | Height won by water; a crossing timed off a machine; a way on over a barrier, seen at a slant | **Built 2026-12-05, not play-tested by Fabio.** Three beats at L21's end, written by `tools/levels/l21_beats.py` from the drawings' numbers. **Cistern** 18320-20320: `water` gains `RisesTo`/`RiseSpeed`/`PourFrom` (revealed by `HiddenUntil` at its bed, it rises, waded under 96px deep, full at once if opened before a checkpoint) and `Look: "Plane"` with `Lens` [x0, ground, camT, f, eye] and `Across` [far, near]: the church camera (`tools/ballpen/lens.py`, `WorldObjects/Lens.cs`) draws the surface as a trapezoid, its far half under him and its near half and near face over him in the front pass (`WaterObject.Plane.cs`), with streaks, rings round him and the sluice pouring. Art `tools/ballpen/cistern.py` BP1380-1384. **Winch** 20320-24040: `kind: "wheel"` (`Hub`, `StandHub`, `WheelTexture`, `Drives`, `Sheave`, `Drum`) and `kind: "carriage"` (`Reach`, `Slope`, `Girder`, trolley, chain `Link`, `WindSpeed`/`RollAccel`/`RollMax`, `Arrives`): A at the wheel holds it, Left winds the platform up the girder, Right pays out, letting go it rolls back down carrying him (`WheelObject.cs`, `CarriageObject.cs`, `UserControlledSprite.Wheel.cs`, the 12-frame Wheel row). Art `tools/ballpen/winch.py` BP1385-1391. **Fence** 24700: `kind: "fence"` (`Box` = its line in the picture, `FrontTexture` its near half): Up beside the mesh takes it, Up at the rail (or a push toward the far side) plays FenceOver and leaves him on the far face facing back, a push toward the mesh climbs up like Up, Down or a push away from it climbs down (so one arrow held carries him up, over, down the far face and off), Space lets go; Left/Right never turn him on the mesh, and he is in front of it on the west face, behind it on the east (2026-12-05 second pass); its top is never a ledge (`FenceObject.cs`, `UserControlledSprite.Fence.cs`). Art `tools/ballpen/fence.py` BP1393-1394. The display's end moved to 25700; checkpoints at 18900, 20500, 23900. Stills whose picture reaches 96px past their solid are now culled by the picture too (`Level.Camera.cs`) |
| **Grass that parts, a vine to climb** | Walks through low grass that bends aside round his legs and springs back; climbs a vine over a barbacoa and over its top | Life in the ground he walks; a natural barrier climbed as the fence is | **Built 2026-12-09, not play-tested by Fabio.** `kind: "grass"` (`Line` of world [x, y] points along his line, `Far`/`Near` depth, `Density` clumps per 100px, `Height` [min, max], `Fade`, `Seeds`, `Wind`, `Seed`; TextureName the blade atlas `BP1680GRASSBLADES`): clumps of single pen blades (`tools/ballpen/foliage.py`, several greens and a few seed stalks, `<atlas>.rustle.json` their roots) each clump on a damped spring (`WorldObjects/Rustle.cs`, `Level.Rustle.cs`): his legs press the blades within ~40px of his line aside and forward the way he moves, a landing throws them out, the wind sways them in gusts; springs in view only, asleep at rest; the far half drawn in the world batch at unique depths (0.14845 down), the near half over his feet in the front pass; about 0.1ms a frame for a screen of it. The vine is a `fence` with `Leaves`: `tools/ballpen/vine.py` draws an aguinaldo blanco over a barbacoa of rough poles through the lens (BP1682VINE far half, BP1683VINENEAR near half; stems crossing into a net, heart leaves in six greens, white bells, one stem a ribbed conduit) and writes `BP1682VINE.leaves.json`, loose leaves from `BP1681VINELEAVES` that his body presses and shakes as he climbs. In L21 by `l21_beats.py`: grass 320-1500, 23760-24600, 24800-25120, 25400-25660; the vine across his way at 25250 (320 high) |
| **Rain holes: sand and mud** | Falls into a pit too deep to climb, waits while the rain fills it, swims to a hanging line and climbs out over the rim | Height won by the weather; the chapter's rain as the mechanism | **Built 2026-12-05, not play-tested by Fabio.** The cistern beat in the two rain chapters (L3 the landing, L10 the Sabana de Bio; Rain 0.85), written by `tools/levels/rain_holes.py` (L3 after `l3_playita.py`, L10 from `l10.py` since 2026-12-08), art by `tools/ballpen/rainholes.py` BP1400-1409: the pit drawn through the church lens grounded at its rim, its front over him (`FrontTexture`), the earth under its neighbours, and its walls as clear boxes too, so a body swung on the line is stopped by them. The floor fires `<hole>.floods` and the Plane water rises to 138 under the rim; the water takes its own colours (`Shallow`, `Deep`). L3: the sand hole 1780-2340, a liana off an uva caleta. L10: the mud hole (moved whole to 4800-6400 on 2026-12-08, `rainholes.MUD_DX`, its plane deep at both ends), the broken wire off a telegraph pole (BP1408, rope section BP1409). Traced: dry, he cannot climb out; afloat, A takes the line, Up climbs it, a leap east catches the rim's ledge (L3) or lands on it (L10). **2026-12-06 (Fabio: the west side "looks like cut view of a 3D cube"):** the west wall is gone; he walks down a ramp (760px in L3, 700 in L10, eased at both ends) that is the top face running on down, its own card (`<hole>RAMP`) stacked between the pit and the top face, and the earth in front (`FRONT`) follows its near edge down. The east side is as it was. The water meets the ramp: `Bank` on the Plane water is the slope in world points, and each row of the surface and the near face starts where the ramp is at that height. The view may sink over the whole ramp (`Deeps` from its top), since off a deep it stops at y 768. L3's hole moved east with the new beach: floor 5660-6220, ramp from 4900, a checkpoint past the rim at 6420. L10's floor is 2400-2960, ramp from 1700, its top face on papel (since 2026-12-08 floor 5600-6160, ramp from 4900). Traced again in both: down the ramp, the flood, the line, out east; dry, no way out. **2026-12-11 (Fabio: the L3 cistern should get its water "like what we did for the other cistern"):** L3's sand hole takes the rain in as L10's mud hole does, by a breach broken in its far lip (`breach` in `rainholes.py`), the stream wavering down the wall from it onto a stone, its `PourPath` written by `rain_holes.py`; shot, the flood itself not traced again |
| **The tied boar and the mango** | A boar tied to a stake charges and blocks anyone inside its rope's reach; a mango thrown into the reach draws it off to eat, and he walks by | The Zelda item chain in small: fruit taken up under Baraguá's mangoes is the key to the next beat | **Built 2026-12-08, not play-tested by Fabio.** L10 (`tools/levels/l10.py`, Baraguá 16000-20800): fallen mangoes (pickups `mango`, `Renews`; Items.json Spent, Most 3, Hand `mango`, held kind `mango` that knocks), the boar `Pig.cs` as a cut-out rig (BP1916JABALI*, `tools/ballpen/beasts.py`) at 19500 with `Chain` 280 and `Damage` 15. Wary inside the reach, it charges, butts with knockback and its body blocks him; food lying in reach (`LyingNear`) takes it to trot, eat 5 s (`Eat`) and root 3 s. It butts only what is before its head, so a timed jump clears it; it overruns and takes 0.5 s to turn. Loose (no `Chain`) it roots in MinX..MaxX as before. Traced: a held run is stopped and butted down; a thrown mango lands in reach, it eats, he passes; jumps at 0.95-1.00 s from 18950 clear it |
| **The seesaw that catches** | Walks up a felled trunk lying across a high stump; past the stump his weight tips it, its far end comes to rest on a telegraph pole's crossarm and stays; he climbs it and cuts the wire with the machete | Height won by tipping a lever the right way, and it stays won: the Limbo/Trine plank with a catch | **Built 2026-12-10, not play-tested by Fabio.** `kind: "trough"` with no water (a felled trunk, BP1629SEESAWLOG, on BP1684SEESAWSTUMP) and two new fields: `Catch` (a tilt in degrees; reached, the trough locks there for good) and `CatchSignal` (published as it locks). The OnUse trigger at the crossarm has `After` the catch signal, so nothing cuts the wire before. L12 at 9030 (`tools/levels/l12.py`, `telegraph()`): the spans either side of the pole `BreaksOn` the cut (`Vanish`), the fallen wire shows (`HiddenUntil`), the heliograph lamp goes on flashing (`Blink` on a still or depth prop: seconds lit, dark, lit...), "¡Centinela, alerta!" past the fort with "Nadie contesta." Not a gate. Traced: jump onto the east end, walk west past the stump, it tips and is caught at -29.4 degrees, walk back up east, A cuts; jumps from the ground or the resting trunk never reach the wire |
| **The column held, then let through** | Cuts the lashing that pins the biggest trunk of a felled-tree barrier; the trunk rolls away down the slope and comes to rest in a hollow, its top level with the banks; men come up and drag the crowns aside, riders file through, his horse is led up to him | The chapter's people acting on his deed; a crowd that waits and moves on a signal | **Built 2026-12-10, not play-tested by Fabio.** Street people take `Walks` (a list of `{On, X, Pace}`: on that signal they walk to X at that pace, then stand); Street vehicles take `WaitsUntil` (held parked until the signal, then drive on); `Mount` takes `ComesOn`/`ComesFrom` (the horse kept at ComesFrom, riderless, until the signal, then led up at 210 px/s, 280 once he has walked on past MountFrom, to where he is, never short of MountFrom; he mounts once it is by him); a Street person's `Leads` names a Mount he walks at the head of, the rein in his hand, until it is ridden; a vehicle held by `WaitsUntil` rides through without greeting him and is gone for good once off the street. A round pushable with a `Wheel` turns its wheel and `Skin` as it rolls, never its picture; `Rolls` with `Hangs` is the push it starts with once let go; `SkinRound` lays a skin on a trunk lying obliquely. L12's tala at 17960 (`tala()`), moving `Once` crowns on `StartsOn`. Traced: the cut, the roll into the pit (rests flush at 18433), wall gone, zapadores hauling and gone, riders through and gone, the horse led up by its man and mounted at 21516, no figure over a horse in any half-second frame; running jumps and climbs at the tala never pass 17779 before the cut. **Second polish, same day:** the pit is a hollow of earth (flat bed between worn half-cosine banks, the far lip higher, `l12.swale`) the trunk rolls into and rests in by itself, its box under its middle; the hollow going on beyond the plane drawn in pen (`trocha_beats.swale_far`, BP1694, a `Tread`); the camera draws back over it (`Reveal` `Above`). Traced again: rests in the bed (18358 or 18410 by frame time), he jumps onto it and crosses, the riders go down through the hollow and on, the horse led up and mounted at 19641; before the cut never past 17657 |
| **Round bodies and lamps in 3D** | Shoves a stone, watches the head mill's balls roll out, slips past a sentry's lantern and the purging house's arc lamps | What turns and sweeps reads as a body with depth, its light staying where the world's light is | **Built 2026-12-10, not play-tested by Fabio.** A round pushable drawn as one picture (`Round`/`Rolls`, no `Wheel`) is laid each frame as a dome out to its outline and lit from the upper left while it turns (`WorldObjects/ReliefPicture.cs`, prerendered in `Level.Skins.cs` before the batch, at the frame's density); `"Relief": false` keeps the flat picture. Its albedo is `<Name>Flat` where one exists (`tools/drawings/flatten.py`: the broad drawn light divided out, strokes and alpha kept): `HeadMillBallFlat`, `HeadMillBallCrackedFlat`, `Rock01Flat`; Moon01 as it is. On: L1/L21's head-mill balls, L3/L21's rock, L21's moon. `Lantern` (L12) and `Searchlight` (L7) draw a small 3D model in place of their picture (`WorldObjects/Creatures/LampModel.cs`, `IPrerendered`): solids round their axis, turned about the upright and tilted at the pool (the pool lies 0.3 x the sweep toward the eye), skinned in `BP1751TINSKIN` (`tools/ballpen/lamps.py`), a dark contour, the lens an ellipse glowing brighter as it faces the view; the beam leaves the model's lens, the reach and the sweep are as they were. Wheels and windmills facing the view (L1/L9 carts, L3 windmills, L7 flywheel, L14 mill wheel) stay flat pictures: no clear gain (Fabio, 2026-12-10). Drawing time under `--trace` stays under about 1.1 ms in every chapter shot, frames 16.7 ms apart |

Build order is roughly that table read downward: the three cheap ones that reuse what exists, then
the two that need a new player state, then water and everything that floats on it. **Water is worth
starting early despite its size**, because chapter 08 cannot be authored at all without it and
floating objects are nearly free once it exists.

**The three cheap ones cost nothing new to author.** Traps, breakables and electricity are all
capabilities on `SpriteModelBase`, alongside `Hurts`, and every kind of world object gets them at
once — `Level.AddWorldObject` copies them across and wires the signals, rather than nine
constructors each having to remember. A breakable door, an electrified platform and a spike bed on
a pendulum are all authorable today without a line of code.

**A trap and an arc are the same switch at two speeds.** `DisarmsOn` makes a hazard safe and
`ArmsOn` sets it again; `OnSeconds` and `OffSeconds` turn it off and on by itself, and
`PhaseSeconds` offsets where in that cycle it starts, so a row of them alternates rather than
flashing as one. One `CanHurt` gathers the whole answer — authored to hurt, armed, live in its
pulse, and doing whatever its own kind requires — so `ResolveHazards` asks once and a falling
crate and a switched arc cannot disagree about what a hazard is.

The two halves differ in exactly one place, and it is what the player sees. **A pulsed hazard is
drawn only while it is live**, because an arc that is off has to look off or there is no timing to
read; a hazard that has merely been disarmed is still lying there, so a retracted trap keeps its
sprite and only stops hurting. Disarming stops the pulse for good rather than pausing it, which
means a switched-off arc simply disappears. The gate is `Visible`, tested in the level's draw loop
rather than in each kind's own `Draw`, half of which are overridden.

**The pulse is ticked beside `Update`, not inside it.** Every kind of world object overrides
`Update` and not one of them calls base, so a pulse put there would run for a plain `still` and
nothing else. `Level.UpdateWorldObjects` calls `UpdateHazard` alongside it. It runs whether or not
the thing is on screen, or a row of arcs would fall out of step the moment you looked away.

**`Passable` is what makes an arc an arc.** Current is something you walk into, not something you
bump against, and until now the only way to be non-solid was to be a rope, which decides it in
code. It is a flag on any world object: drawn, culled, found by the hazard sweep, and solid to
nothing. The validator refuses `Toughness` on one, since a shot passes straight through it.

**A breakable is bookkeeping and a signal.** `Toughness` is the damage it absorbs — 50 is two of
the player's shots — and `BreakSignal` is what the level hangs the crash, the dust and the shake
off. The shot that finishes it is still spent on it, so a wall about to go eats the last one.
Breaking sets `Broken`, which the sweep in `UpdateWorldObjects` already removes and which now also
makes `IsSolid` false, so the way is open on the frame it breaks rather than the frame after.
An enemy's stray shot breaks things too: one rule, and the damage comes from `DamageTable` so
there is still one place the numbers in this game are written down.

**A signal can break one too.** `BreaksOn` names a signal that breaks it outright, with or without
`Toughness`, along the path a last shot takes. `BreaksInto: Splinters` replaces the shaken-apart
picture with `ParticleEngine_Splinters`: long thin shards in the wood's own colours, pale torn wood
and a few in key ink, flung out of its whole height, which fall and lie at its foot before fading. A
chapter restarted after it broke seeds the signal, and the solid is simply not built back.

#### Spent things, things in the hand, Topples, the pig (2026-11-08)

These were built for the L4 and L5 puzzles. `PUZZLES_PLAN.md` has the design and the log of the build.
- **The jolongo holds counted, spent things** (`Spent`, `Most`, `Spends`, `Renews`).
- **One thing is held in the hand** (`Held` kinds: stone, orange, fire, leaves). It is stowed by itself while his hands are busy,
  and it is never a reason he cannot climb.
- **Fire** burns down and is put out by water. It lights `Darks`, and triggers ask for it with `Holding`.
- **`Topples`** is a solid that falls over about its foot on a signal; from its first turn its picture is lit live (`ReliefPicture`), so the light stays upper left as it falls (`"Relief": false` keeps it flat).
- **`Arrives`** brings a picture to its place from where the one before it stood, on `HiddenUntil` or its own `On` (then it waits in sight): `From`, `Degrees`, `Stretch`, `About`,
  `Way` (`Eases`, `Falls`, `Springs`), `Was` for the old picture turned the first half of the way. L1's boulder, L2's scuttle and Mercier's door, L3's gate poles, L4's snare, L12's wire.
- **Water** obeys `HiddenUntil`.
- **Layers** take `ShownAfter` and `HiddenAfter`, and lamps take `DimsOn`.
- **Reactions** take `Hands`, `GetsUp` and `Checkpoint`.
- **The pig** goes for oranges and digs.
- **L4's way in uses them** (2026-11-08, step 2):
  - Mesón's **lazo** is a snare that a stone springs. A trap made safe by `DisarmsOn` lies shut for good, and stays so on a rebuild.
  - The **tumba** is a dead trunk on a prop. Trodden, it falls on him; struck high by a stone, it falls across the grieta as a
    bridge. A toppled still's `Solid` now decides what it is once down.
  - The **hollow jagüey** is a page room entered through a `OneWay` mat of duff. Its colliders are drawings with nothing drawn.
  - A **dead cardón** gives the first hacho.
  - Art: `tools/ballpen/traps.py`.

#### Chutes, boards, a ladder pushed over, and the view over him (2026-11-12)

Fabio asked for three beats after Inside's (screenshots in `Rotonda2x4/Temp Images/game refs/inside`), built as mechanisms to use
again, and laid in L4's deeper galleries (`deeper()` / `deeps()` in `tools/levels/l4.py`, PUZZLES_PLAN.md L4-6).
- **Chutes** (the level's `Chutes`: `From`, `To`, `Side`, `Speed`, `Steep`, `Starts`, `Ends`; `Level.Chutes.cs`,
  `UserControlledSprite.Slide.cs`). Inside a chute's span, ground steeper than `Steep` (14 degrees) the way `Side` goes sits him
  down; the slope takes him, faster the steeper, up to `Speed`; the frame turns to the slope about his hip; a jump leaves it;
  level ground stands him up with some of the speed, or on all fours if there is no room. Walked up the wrong way, he sits and
  goes back down: a chute is one way. The ground must stay under 45 degrees, or it is a face (invariant 17).
  **The `Slide` row** is SS001SZ row 32, six frames seated feet first, cut by `SheetSplice slide` from Walk frames turned
  about the hip as LieDown's are. The same command moved the hand strips a row down and cut off the loose frames under them,
  which no row used (kept in `tools/sprites/sources/SS001SZLoose.png`): the sheet went from 6756 to 5568 rows.
- **Boards** (`kind: "boards"`, `BoardsObject.cs`, `UserControlledSprite.Pry.cs`): planks nailed across a way. Held with A and
  pulled away from, he kneels at them and heaves (Crouch frames 1 and 2, rocking back about his knee); after `PullSeconds` a
  plank gives: the next of `Stages`, splinters from its rows in `Planks`, `Torn`, and he goes back on his seat (LieDown frame
  2) and gets up through the kneel. Each plank is a fresh walk up to them. After the last, `Gap` rows at its foot are open:
  crawl under. `Opens` fired before a checkpoint leaves it open. A solid over it (the lintel) keeps it the only way.
  `Body` [x, y, w, h] makes only that part of the picture solid, for one drawn at a slant. **Since 2026-11-13 it is in L2,
  not L4** (Fabio: moved to the town, drawn "not flat" but at the angle of Inside's door): the boarded gate at the edge of
  Cabo Haitiano (`GATE_X` 1050 in `l2.py`), a yard wall running away from the view across his way, its portón boarded
  (`tools/ballpen/gate.py`, BP692-BP695). The wall runs on above the portón, 370 over him, so it is the only way.
  **Since 2026-11-14** the boards are the door of the old church at the end of L2's second street (CHURCH_PLAN.md), four planks
  over a colonial portal he walks through upright once they are off; the gate's drawings stay in the repo, unlaid. Walking into a
  solid he stops 12px short of it, so the hold reached only 10 and the planks could never be pulled: `BoardsObject.Reach` is 18 now.
- **A ladder pushed over** (a `climbable` with `Lean` and `LeansTo`, `ClimbableObject.cs`): it stands at `Lean` degrees about
  the middle of its foot, not climbable; leant into from the side it is to go away from for 0.45s (Strain frames, hands on
  the rail), it goes over to `LeansTo`, gathering speed, publishing `Pushed` and then `Rests`; then it is climbed along its
  rails (`CentreXAt`). Stand its foot far enough from the face it rests on that his body climbs clear of the rock (L4:
  88px for a 560 face at 6 degrees).
- **The view over him** (`Level.Camera.cs`). His feet sit at 640 of 768 everywhere, as in Inside, Limbo and Trine, instead of
  mid-screen once the view had risen. The view moves vertically on a critically damped spring (0.42s, no lurch at the start or
  the end), follows ground only past 26px of slack so rough ground does not bob it, follows a fall at once, and while he goes
  down fast (a fall, a chute) lets his feet come up the screen by up to 256 so he sees where he is going. His head and feet
  never leave the frame whatever the easing. **Every depth prop was placed for the old framing**, so `tools/inland/floats.py
  reframe()` carries a level to the new one once (its `Framing: 640` says so): `kit.write` does it for every level the
  scripts write, `tools/inland/reframe.py` for L3 and the test levels.

#### A capability is a first-class thing now

Hazards, breakables and passables were each spread across four files — the model, the solid, the
builder and the validator — and the fourth is the one that gets forgotten. They are
`IWorldObjectCapability` implementations in `WorldObjects/Capabilities` now, each holding its own
four answers in one place: **how it is spelt** in the level file, **what it wires** when the chapter
is built, **what it refuses**, and **which of its fields name signals**. `Level.AddWorldObject` and
`LevelValidator` both walk one registry, so adding the next one is a class and a line in a list
rather than four edits and a hope.

The line is *any*. A capability is something every kind of world object may have, so it lives on
`SpriteModelBase`; a field only one kind understands — a door's `OpensOn`, a crate's `FallsOn`, a
platform's `StartsOn` — belongs to that kind and stays where it is built.

The bear trap is the first thing built on the rail, and it cost one class plus one line.

#### `--tap`, because a held key has one edge

`--hold` cannot drive anything that counts fresh presses: a key held from the first frame has
exactly one rising edge, at the start, and the trap's struggle saw nothing. `--tap Left` presses and
releases on a six-frame cycle, about five taps a second, which is what a hand does.

The difference is the mechanic:

```
--start 21530,560                 trap bear trap let the player go after 2.22s of 2.20
--start 21530,560 --tap Left      trap bear trap let the player go after 1.00s of 2.20
```

**How long the key is held is part of the input, and six frames is only right for a mash.** The jump
is variable — `MaxJumpTime` is 0.35s and a press let go early is cut to `JumpCutMultiplier` — so a
six-frame tap clears **98px** where a press held out clears **140**, and a run that cannot press a
key as long as a hand does cannot measure what a hand can reach. `--tap Space:24:14` is the key, the
frames down and the frames up; both numbers are optional and default to the old six, so every
invocation already written means what it always did. Each key keeps its own cycle, so
`--tap Left:6,Space:24:14` mashes a direction and holds a jump in the same run.

Measured on the flat at 7200 in chapter 08, the height stops growing past about 21 frames down,
which is `MaxJumpTime` at 60Hz — so **24 frames is a full jump** and anything longer buys nothing.

**This was not a small thing.** Chapter 08 was written up as impassable on foot on the strength of a
walk that could not jump; see 3.4. Before authoring a gap, check it with a press a hand could make.

The whole range still reads out of one walk, `--start 19900,600 --hold Right,X`:

```
    broke cane press wall at 20090
    hazard live wire hurt the player for 15
    signal: spikes.off
    hazard spikes disarmed
    trap bear trap closed on the player for 2.2s
    trap bear trap let the player go after 2.22s of 2.20
    trap bear trap set again
```


#### Where the bottom of the world is

The kill line used to be a plane one screen down — `position.Y > clientBounds.Height - FrameSizeY/2`
— which is a leftover from a game that fitted on one screen. For anything that scrolls it is
arbitrary, and it capped how deep a chapter could go at the height of the window: a pool could not
be more than about a hundred pixels deep before standing on its bed was fatal.

**`DeathY` is now a line the chapter draws.** Absent, it is exactly the old plane, so nothing else
changes. Dos Rios sets `980`, which is well under the pool. Where a fall *should* kill, keep it
shallow; where the ground merely goes down, put it below the ground.

**Water can have a bottom or not, and that is a separate question.** `"Bed": true` makes the
volume's own lower edge solid to whatever is in it, so a pool needs no terrain underneath at all and
can be as deep as the kill line allows. Without it the volume is open below: a body sinks out of the
bottom and falls on, which is the difference between a pool and a channel running over a drop.

#### Water

A region, not a solid and not a hazard, that changes how anything inside it falls. Gravity is
replaced by a push back toward the surface, scaled by how far under the body is, so it sinks a
little, comes back up on its own, and settles floating with its head out. Everything else about the
frame is unchanged — he still collides, still lands, still walks out the far side — because water is
somewhere he is rather than a state he has to be let out of.

`Position` and `Size` are authored rather than taken from art, since water is a region; the volume is
drawn as one flat wash with the surface as a hard line, because there is nothing to shade in a flat
print and a gradient is the one thing this style does not have.

The jump key becomes a stroke, which is what makes getting out as easy as getting in: the far bank
sits at the float line, so he simply swims to it and steps off. There is no swimming row on the
sheet, so he keeps the in-air pose exactly as he does on a rope — revisit both together when the
cast is drawn.

**Three numbers had to be right, and two of them were wrong first:**

- **Buoyancy has to beat gravity.** At 2600 against a gravity of 3400 he sank to the bed and stayed
  there. It settles where the two balance, so the ratio *is* the float line.
- **Drag is on the same scale as the ground's and the air's** — a fraction kept per 1/60s, not per
  second. Authored as 0.02 it was some twenty times too strong: he swam at five pixels a second,
  which reads as being stuck rather than as being slow.
- The float line then decides where the shore goes. The bank is at the height his feet reach while
  floating, so crossing and climbing out is one continuous walk.

#### Floating objects

`"Floats": true` on any `pushable`. In water its gravity is replaced by the same buoyancy, it has no
support and no landing, and because it still sets `Displacement` it can be ridden and stacked exactly
as ever — a raft is a crate that happens to be held up by water.

**A floating body has to be shovable by a swimmer.** A shove needs feet on something, and a swimmer
has none, so the raft was a wall across the middle of the pool — the exact opposite of what it is
for. A body afloat is now shifted by a swimmer pushing into it.

**And he has to be able to get out onto it.** Shoving was the only thing swimming into a raft could
do, so he pushed it ahead of him across the whole pool and never once got aboard. A stroke taken
beside something standing out of the water is a climb instead: the highest solid within `HaulReach`
above his feet and overlapping the twelve pixels either side of him, and he is put on top of it and
over it, since he is beside the thing he is climbing rather than under it. It is one rule for a
raft, a crate and a bank, and it is what makes a boat worth having.

It wants a **fresh** press, so under `--trace` it is driven by `--tap Space` and not by `--hold`.

Proved in one crossing, `--start 22000,540 --hold Right`:

```
    player entered the water at 22051,568
    raft is afloat at 22400,686
    ... swims right at about 90px/s, shoving the raft ahead of it ...
    player left the water at 22953,584
```

and dropped onto the raft from above he stays dry, which is the other half of it.

**The pool replaced the hill.** `GRS20` ran from 21771 to 25110 right where the water wanted to be,
so it is gone; the pool is 900 wide and 250 deep with a bed at 22060, and a `GR001` shore at 22960
picks the walk back up.

#### The mechanism range

They were first put down together on the flat run past the first checkpoint, and that was wrong
twice over: standing next to the old lever and the old crate they read as more of the same, and
standing next to *each other* there was no way to say which of the three you had just walked into.
Scattering them across the best flat rooms in the chapter — 33196, 49872, 72473 — fixed the
crowding and broke something worse. The last mechanism you meet walking Dos Rios was the swinging
crate at 14450, and then eighteen thousand pixels of nothing. **A test range you cannot reach is
not a test range.** That placement was chosen because the headless walker cannot jump gaps, which
is no reason at all to move a room.

The chapter had nowhere to put them. From the falling block onward it is long rocky hills with
only small ledges between: 20015..20235, 20752..20952 and 21072..21690, three platforms over a
void with jumps between them, and after that nothing flat until 33196. So the ground was authored
rather than hunted for. **One `GR001` slab at 19855, 1920 wide, replaces the two ledges, the mound
at 20291 and the raised shelf at 21072** — the four pieces it covers — and joins the hill on
either side into one continuous walk where there were four hops.

| At | What | Room |
|---|---|---|
| 20035 | checkpoint, at the mouth of the range | |
| 20090 | the cracked wall | breakable |
| 20360 / 20420 | the rig, and the bolt hanging off its lead | electricity |
| 20660 / 20860 | the release plate, then the spike bed | disarmable trap |
| 21200 | the bear trap | a trap that holds |
| 21380 | the guao | a hazard with no way round |
| 21760 / 21920 | the two pulley cars, wheel above at 21865 | a pulley |
| 22060 | the pool, 900 wide and 250 deep, bedded | water |
| 22400 | the raft in it | a floating object |
| 22960 | the far shore, at the float line | out the other side |
| 24100 / 24645 | the water troughs: a spring on the high one, the low one stopped at its west end, the shelf at 24960 | his weight tips the high trough east; the water then holds it so, pours into the low one, and the low one, filled, holds still while he walks up it to the shelf |

**The water troughs (2026-11-26)** stand past the far shore, on the flat bank, and were traced, not reasoned: standing on the high trough's east half tips it (knock at 276px/s), the water holds it there once it runs east, and the low trough fills to the `low trough.full` signal in about 2.5s and holds at -24 degrees with him on its raised end. From there a walking jump catches the shelf (3 of 4 take-off times, `--start 24250,300 --script "Right@4-9;Space@6.8-7.2"`), a running one 2 of 4. The negatives: a running jump from the ground passes under it; the empty low trough tips under him past its pin and sets him down; a sprint up the empty trough, jumping about 100px past the pin before it turns, still reaches the shelf at 2 of 6 timings, which was left as a skill shortcut rather than an invisible limit.
Walked straight over, the high trough only reaches -7 degrees before he steps off its east end, so nothing pours east: he has to stop on its east half (2026-11-29 trace). The pool at 22060 is `Clear` since 2026-11-29.
Since 2026-11-29 the low trough is not one use: its `WaterWeight` 0.42 lets him, standing on its very end, outweigh the full knot end. Traced: -24 to -18 to -1 degrees over about 3s, it knocks east down and empties; walked back west it knocks west down and refills to ~780 in about 2s. 0.5 stuck at -7.9 degrees, the spring topping up the knot end as it levelled. The shelf jump still lands, since he takes off before his weight bears at the end. Troughs are a floor only from above for bodies (walked in front of, jumped up through, never a wall or a lid); crates still meet the whole log.
Since 2026-11-30 the troughs never touch: the low trough, shelf and coconut moved 55px east (low pivot 24645,614, shelf 24960, coconut 25095) and the high trough 20px up (pivot 24100,538, its horcón BP1016HORCONTALL redrawn 250 tall); a sweep of both pictures through every pair of angles keeps about 7px clear at the closest pass (70/60 kept 29 and read as an inch of empty air on his screen). A trough's low end throws its water at the speed it has run down the slope (Chezy, `BarkFriction` 0.4), so the high one's pour arcs down across the gap into the knot end; it fills to ~790 in about 3s. A walking jump from 23700 lands on the high trough at 4 of 6 take-off times (`Right@2-4;Space@2.2-2.5` through 2.65). Each trough draws in its own band of depths (`Stack`), the later nearer. The shelf catches from `--start 24250,250 --script "Right@4-10;Space@7.0-7.4"` (and 7.2-7.6; 6.8-7.2 falls short).

Two to four hundred pixels apart on one flat floor, in the order the table above builds them,
about 4,600 past the falling block — which is the cadence the old tour already keeps, the rocks
at 10850 to the rope at 13390 being 2,500. The checkpoint at the mouth means the range can be
walked again from its start without replaying the chapter. The range ends at the pool: the slab runs
out at 22055, the water begins at 22060 and the far shore picks the walk back up at 22960.

**The bolt hangs from a fixture, and the fixture is its own prop.** A pulsed hazard goes dark
between pulses, so anything drawn into the same sheet blinks out with the current — a post that
does that reads as a bug. `PR004RIG` is a separate `still`, passable, with no `Hurts` and no pulse,
and the bolt starts 12 pixels below its insulator and stops short of the floor. The post stands,
the current comes and goes.

#### Verifying a mechanism that needs a hand on the keyboard

`--hold X,Right` leans on those keys for the whole run, merged into the real keyboard state rather
than replacing it. Synthetic keystrokes from outside the process land about one run in three,
which is why the rope's catch was written up as unverifiable; this always lands, and the rope,
the levers and anything else waiting on the act key can now be watched under `--trace` too.

Now that the three share a floor, the whole range reads out of one walk again —
`--start 19900,600 --hold Right,X`:

```
    broke cane press wall at 20090
    hazard live wire hurt the player for 15
    signal: spikes.off
    hazard spikes disarmed
```

He shoots the wall down and walks through where it stood, is burnt once by the wire as he crosses
under the rig, treads on the release plate, and crosses the whole spike bed behind it untouched.
No death anywhere in the run, which is the other thing the slab bought: the old ledges killed the
same walk between every station.

Three controls stand behind that. **Parked in the bolt** at 20815 he is burnt once a cycle and
never between them — the wire is authored `"PhaseSeconds": 0.9` so it starts dark, and the first
burn comes *after* the first `live`, which is the half of the pulse that would otherwise be taken
on trust. **Parked in the bed** at 21560 with the plate never touched, he takes four hits.
**Walking the same line with the spikes' `DisarmsOn` pointed at a signal nothing publishes**, he
crosses the plate and is hit anyway — so he does reach the bed, and the nothing in the run above
is the disarm and not a walk that ended early. The eight validator rules were each tripped on a
corrupted copy of L21 and each reported, including a `DisarmsOn` that names a signal nothing
publishes.

#### The props, and the SVG half of PMNGInk

All three wore borrowed art to begin with, and every one of them lied about what it was. The
breakable wall borrowed `GR033`, which is the door plate, so it read as a tiny door. The live wire
borrowed `Rope01`, so it read as a rope that kept vanishing. The spike bed borrowed `GR031`, which
is a machete, so it read as a machete lying on the floor. Nothing in the legacy set could be
reused: it is photographic props from the old game — bones, a machete, rocks — and none of it is
in this style at all.

**`svg` is the other half of `ink`.** A key plate has only ever come in one way, off a scan of
something Fabio drew. A prop that is *shapes* rather than a drawing — a wall, a bed of spikes, a
railing, a run of terrain — has no drawing to scan, so PMNGInk now rasterises SVG straight to a
key plate and the rest of the pipeline is unchanged:

    dotnet run --project PMNGInk -- svg art/props/PR003SPIKE.svg art/keys/PR003SPIKE.png
    dotnet run --project PMNGInk -- press art/keys/PR003SPIKE.png \
        PMGuanabo2x4/Content/images/PR003SPIKE.png --ink turquesa --offset 2

The source stays in `art/props` as text, editable in any vector editor and readable in a diff,
which no PNG is. It takes the straight-line subset — `rect`, `line`, `polygon`, `polyline`, and
`path` with `M L H V Z`. **A curve command is refused rather than dropped**, because a shape that
quietly loses half its outline is far worse to find than one that will not render; and this style
has no curves anyway, only segments, the way a cut screen does.

Two details are not obvious. It draws at four times size and boxes down, then **thresholds every
pixel back to ink or nothing** — a resampled edge leaves a soft fringe, and a fringe is the one
thing a screen print does not have. And the outline must be *closed*, because `press` derives the
spot plate by flooding in from the border: whatever the flood cannot reach is what gets the ink.
An open outline bleeds and the prop comes back empty.

`PR001WALL` is coursed block in ocre with the split already in it, so it reads as breakable before
anything is shot. `PR002ARC` is a solid bolt with two forks — current is a shape, not a line, and
at 56px a hollow outline reads as string. `PR003SPIKE` is one closed run of teeth on a rail in
turquesa, so the bed reads as one object rather than as ten. `PR004RIG` is the post and cross-arm
the bolt hangs from, in turquesa, pressed with a spot ink under the key — pressed in negro it came
back a black slab, because a spot plate the same colour as the key swallows every line inside it.
`PR005TRAP` and `PR006TRAPSHUT` are the trap set and sprung, on one canvas with one pan so the
swap registers. `PR007GUAO` was the thicket: three stems, twenty fronds, toothed on both edges (removed 2026-12-11, image and every use, for the spawning guao `Thicket`). `PR008CAR` is a
pulley car and `PR009WHEEL` the sheave it runs over, faceted rather than round because this style
has segments and no curves. All of them are drawn
at `Scale: 1`.

This cost one dependency: `SixLabors.ImageSharp.Drawing`, pinned to the 2.1 line because 3.x wants
ImageSharp 4 and PMNGInk is on 3.1.


**A rope is the one mechanism that takes the player's movement away.** Everything else is a solid
he collides with; a rope owns him. `RopeObject` is a pendulum with a rider: `Pivot`, `Length`,
`Angle` to start it off vertical, `Pump` for how hard leaning works the swing. While he holds it,
`EnforcePhysics` hands the frame to the rope before anything else — no gravity, no ground, no
walking — and the rope places him at its end.

**He catches it with the act key and leaves it by jumping.** He leaves with the tangent of the swing, so letting go at the bottom
throws him along the ground and at the top drops him almost still — which is the whole skill of a
rope. A short cooldown stops the jump that released him catching it again on the way past.

**A rope that does not sag reads as a bar.** It is drawn as a bowed line in ten short sections,
deepest at the middle, and the bow flattens as the swing speeds up — a rope pulls taut when it is
working and hangs slack when it is not. The falloff is squared, so it firms up quickly and only
really bows while it is nearly at rest. A half sine is not a catenary, but at this size nothing can
tell them apart.

The art is a strand hanging down the middle of its sheet, so each section is drawn from its own top
with the sheet length running along it, held by the top middle rather than a corner — held by the
corner, every section swings out around its own edge. The rope thickness is the object's `Scale`.

**`Grip` is how far the end reaches into the rider**, so the line finishes in his hands rather than
stopping in the air above his head. It defaults to 20px and is authorable, because how far it should
reach depends entirely on where the hands are in the art.

**On the rope he keeps the jump pose, and keeps his weapons.** `GrabRope` puts him in `Jump` and
leaves firing and the kick alone, which is a decision and not an oversight: there is no hanging
animation, and the in-air pose is the closest thing the sheet has to a body with its feet off the
ground. Shooting from a rope is a small oddity nobody minds while it looks like this.

Revisit both together when the cast is drawn. A hanging row wants its own `SpriteState`, and once he
visibly has two hands on a rope, firing from it stops reading as free and starts reading as wrong.

**The lean is a push in the direction pressed, and nothing more.** It was multiplied by the sign of
the current swing, on the reasoning that pumping means leaning *with* the motion — which is true,
and the multiplication is exactly the wrong way to say it. Pressing right while swinging left then
made the leftward swing faster instead of killing it: the response inverted on every half swing, so
the arrows appeared to work about half the time. Adding the lean directly gives what a player expects
without any cleverness: press the way it is going and it grows, press against it and it dies.

**Momentum, not a kick (2026-12-08, Fabio: "the rope gets too crazy ... there should be angular momentum").** The lean is now a
push along the swing at his hands, 600 px/s² whatever the rope's length (`Pump` overrides it), and his weight goes into it over 0.4 s
and comes back out over 0.15 s. One tap is a nudge of about 45 px/s where it was 100 to 315; a rhythm with the swing still works it
up to 85-90° on a short rope, a little slower than before. The speed along the swing is capped at 860 px/s on top of the old turn cap,
so a long rope never loops. Traced: L10's wire out of the flooded hole, L3's two lianas rope to rope, L3's long liana onto the
cascada's shelf. Found on the way, and broken before the change too (the 00:58 build of that day does the same): L1's jagüey root no
longer puts him on the loma's top; the face stops his swing at about 63° and every leap falls short. The cart is still a way up.

**A rope is taken, not bumped into.** Grabbing needs the act key — `A` — held, so walking into a rope
does nothing. It is read as held rather than tapped, so it can be pressed before arriving and the
catch happens on contact. This also means the catch can no longer be verified without a keyboard;
what a headless run now proves is that an unreached rope is ignored.


**A falling block is a crate that ignores gravity until told otherwise.** `"Hangs": true` nails it
where the file put it; `"FallsOn"` names a signal that cuts it loose, and without one it drops when
the player walks into the column beneath it — which is the whole of the trap. Once released it is an
ordinary body again, so it lands, stacks, and with `"Hurts"` it is lethal on the way down.

A hung body announces itself: `ReleaseSignal` fires the moment it is cut loose and `ImpactSignal`
where it lands, so the shudder, the thud, the shake and the dust are level data rather than code.
Only a real fall lands — a crate settling a pixel onto a platform is not an impact, or the thud
would fire all chapter. The validator knows both, along with `FallsOn`, so a misspelt one is
caught rather than silently never happening.

**A body only lands on ground it actually reached.** The landing search gates a sloped piece on its
bounding box, which for a hill is hundreds of pixels tall — so a body high inside that box found the
surface far below on its very first frame and was placed there at once. It did not fall, it arrived,
which is why a released block appeared to teleport rather than drop. The ground has to be inside the
sweep the body took this frame, not merely somewhere beneath it. This was never seen before because
nothing had been let go from a height over a hill.

**A hazard is dangerous while the world moves it, not while you do.** Asked of what is driving the
body — falling, rolling, being carried — rather than of whether its position changed at all, or
leaning on a fallen block to push it out of the way counted as being hit by it.

**A pendulum is a moving platform whose path is an arc.** `PendulumObject` derives from
`MovingObject` and overrides only the motion: `Pivot`, `Length`, `Swing` in degrees and `Period` in
seconds. Everything else — carrying riders, giving way to a load, starting and stopping on a signal —
is inherited rather than written again, which is the whole reason it is a subclass and not a new kind
of thing. It reports its arc velocity as `Speed` each frame, so the base class's carry works unchanged,
and it draws rotated along the rope. The rope itself is not drawn.

**A rock is a crate that pushes itself.** `"Rolls": -90` on a `pushable` gives it pixels per
second, signed for direction, and with `"Hurts"` it is a boulder. Nothing was duplicated: it
inherits gravity, slope-following, stacking, riders and the ceiling rules, and reuses the push
path's own wall test, so it climbs the same gentle rises a shoved crate does and turns at
anything steeper. Rails turn it rather than stopping it, which is how a corridor trap is authored.

**`Rolls` is a nudge, not a governor.** On a slope, gravity along the surface takes over: the rock
accelerates downhill, loses speed climbing, stops and comes back, capped at `MaxRollSpeed`. On the
flat there is no gradient and it simply keeps the speed it was given. Which way is downhill has to
be *measured* — the surface solver reports an angle with no sign — so the surface is sampled a few
pixels either side of the rock's middle and the lower side wins.

Because gravity can bring the speed to zero at the top of a rise, being a roller is a flag of its
own rather than "speed is not zero", or a rock would freeze the moment it ran out of hill.

It is drawn turning, `rotation += distance / radius`, about the texture's middle rather than its
corner — a rotation about the corner swings the sprite around one edge. It casts the same contact
shadow the player does, on the ground it last rested on, fading and shrinking with height. The
collider stays an AABB, which is wrong for a circle in principle and unnoticeable at these sizes.

**Rails are optional, and a rock without them runs.** `MinX`/`MaxX` bound where a *player* may
shove a crate; leaving them out lets a roller go wherever the ground takes it, off a ledge, and
out of the world, where `OutOfWorldY` marks it `Broken` and the sweep removes it. With rails it
turns at them instead, which also means a pushed rock springs back into its range — so a rock
meant to be pushed anywhere should have none.

Three things had to be fixed before a rock could cross real terrain, and all three were latent in
the crate long before anything rolled:

- **A surface above the body is a ledge, not a wall.** A sloped piece may carry several strips, and
  `GRS05` has one at y 509 over ground at y 715. The wall test read that overhead strip as
  something to turn at, and a rock stopped dead at the lip of a drop it should have rolled over.
- **The ground lookup answered with the topmost strip, whatever its height.** So under that same
  ledge the real floor was never even considered, and anything falling there went straight through
  the terrain and out of the world. `TryGroundY` now takes a `notAbove` line and ignores strips
  over the body's head — a floor, not a ceiling.
- **A fast body outruns the settle window.** At 420px/s a rock covers seven pixels a frame, more
  than the four the settle allows, so on a steep face it left the surface and could never land
  again. It re-acquires the ground after moving, for a drop the size of the step it just took.

Turning against a wall costs most of the speed. A perfect bounce left a rock wedged against a face
steeper than it could climb, flipping at full speed every frame; bleeding it away lets it settle.

**OPEN: the same thing climbing, which is the half that is still missing.** `FollowGroundDown`
catches a body that outran its ground going down; nothing catches one going up, and the moon in
chapter 08 falls out of the world the first time it is shoved east, from about x 3290. Reproduced
with `--level L3 --start 2850,560 --hold Right`:

```
    la luna at 3274,525, rolling 354
    la luna at 3376,606, rolling 306, unsupported
    la luna at 3478,785, rolling 306, unsupported
```

The two halves of the answer disagree. The wall test measures a rise **where the body walks into
it**, which for a roller is its leading edge; the ground lookup under a roller **samples its
centre**. On a rise narrower than the body those stop describing the same thing — the 152px boulder
meets a 54px step, is lifted onto its front edge some 68px above the ground under its middle, the
settle reads that as a long drop and lets go, and it sinks into the hill it was climbing. Falling,
every surface at its x is then above it, and a surface above a body is never a landing, so it falls
for ever.

**One fix was tried and reverted, and the reason is worth keeping.** Refusing the lift whenever the
body would not have ground within the settle window under its middle — "a rise it cannot keep its
footing on is a wall" — reads well and is unplayable: Fabio hit it at once, because a round body
crossing *any* dip is momentarily supported nowhere near its centre, so the boulder stopped dead at
the lip of every hollow it should roll through. **The test cannot be "is the middle supported right
now", because for a ball on real ground the honest answer is often no.** Whatever replaces it has to
tell a rise the body rides over from one it sinks into, and four pixels of settle window is not
enough information to do that. The likelier answer is the one the doc already admits twice — the
collider is an AABB and the body is a circle — so the next attempt should probably give a roller a
real contact point rather than patch the disagreement between two box lookups.

**Weight, and what it buys.** `"Weight": 2.5` on any `pushable`; one is the default and nothing may
weigh nothing. It divides two things, and only two: how far a shove moves the body, and how quickly
rolling resistance takes its speed away. Gravity is deliberately not divided by it — a heavy thing
does not fall or roll downhill faster than a light one, and pretending otherwise reads as wrong.

- **A shove is shared.** The body takes `depth / weight` and whatever it does not absorb ejects the
  player instead, so leaning on a boulder slows him down while a light crate skates away.
- **Momentum survives the shove.** A round thing keeps the speed it was given and goes on without
  the player, then rolling resistance takes it back down. Heavier keeps it longer.

**`PushableObject` is two halves.** `PushableObject.cs` holds what a crate and a rock share —
gravity, support, stacking, pushing, the solid queries — and `PushableObject.Rolling.cs` holds what
makes a thing round: rolling, the slope it answers to, the turn, the shadow. Same split by concern
the `Level` partials use, and for the same reason: one file had grown to 846 lines doing two jobs.

**A floating line is not the ground under you.** A sloped piece may carry a strip far overhead —
`GRS05` has one at y 509 above ground at y 715 — and *every* lookup that walks its strips has to
say how high it is willing to look. Three do, and each was a distinct bug when it did not:

- the wall test read the overhead strip as something to turn at, and stopped a body at the lip of
  a drop it should have rolled over;
- the ground lookup answered with it, so the real floor beneath was never considered and anything
  falling there went through the terrain and out of the world;
- **the slope lookup used by gravity read it under one of its two samples and invented a cliff.**
  That one drove a body sideways for ever: it is what kept a ball rocking in a hollow it could
  never leave, and no amount of friction, damping or rebound tuning touched it, because the
  energy was being manufactured rather than merely not spent.

The third is the one to remember: a gradient is the difference between two samples, so a single
wrong sample does not make the answer slightly wrong, it makes it enormous and the wrong way up.

**That reference now lives in the lookup itself, and it had to.** Each of those three filtered the
*answer* `TryGetSurfaceY` gave them, and that answer had already collapsed the whole polyline to its
topmost line at that x. Where the topmost line was the overhead one, the filter threw away the
entire piece rather than falling back to the ground beneath it, so a body under an overhang was told
there was no ground at all. `TryGetSurfaceY` takes `notAbove` now and skips a line **inside** the
loop, judged on the segment's own Y span rather than on its height at x. A crate and a rock still
ask it their question, which really is "how high is the ground here"; the player no longer does.

#### A sprite collides with the segments, not with a height field

**A height field can only answer what is on top, and a traced outline is not a height field.** The
run of the guitar in chapter 08 goes along the ground, up a face, over the crest and back down: at
most of its x there are two lines, and at some there are four. Asking "how high is the surface at
this x" has no right answer there, and every fix on that footing was a choice about which line to
throw away — which is why the peak could not be stood on, the far curve was not a wall and the
underside was the one part of the shape you could walk through.

So the sprite path does not ask. Each segment is tested against the box it would enter, and where it
sits in that box decides what it is:

- **Floor.** The highest line under the foot span that the body could be lifted onto anyway — its
  feet less a step when walking, its whole height when falling, which is what stops a fast body
  passing through a floor in one frame. Unchanged, because this half was never the problem.
- **Lid.** A line lying above the body's middle and below its crown, against a body that is going
  **up**. One on its way down is passing a floor it has not been caught by yet, and pushing it
  further down is how a near miss becomes a fall through the world — that bug lasted one build.
- **Face.** Any segment whose piece *inside the box* reaches below the body's middle and stands more
  than a step above its feet, measured where the body is walking into it. The leading edge is put
  back to where the face enters the box.

**Blocking is on height, not on angle, and that is not a style choice.** `MaxWalkableSlopeDegrees`
is **85**, so by angle almost nothing in this game is a wall; what makes a face a wall is that it
rises more than `StepHeight` at the edge the body is walking into. Filtering by angle first looked
tidy and let the player walk through the guitar.

Measured at the leading edge rather than at the segment's highest point inside the box, too: a ramp
crossing a 56px body climbs well past a step by the far corner, and taking that as the height turned
every slope over about twenty degrees into a wall.

Under `--trace` a lid says so — `head hit a surface at 4140,489, pushed down 8` — which is how the
three behaviours were told apart. Walking east along the lower ground now stops at the face at
4162; dropped on the crest, he walks the whole top of the shape from 4372 to 5212; and a jump taken
under the arch at 4050, 4100 and 4140 bumps, while one at 4000 does not, because there the overhang
is out of reach.

**A floor is a line the shape can be stood on from outside, and nothing above said so.** Each of
Floor, Lid and Face asks where a segment sits relative to the *body*, and none of them asks which
side of the *shape* the body is on — so the underside of the guitar neck was ground by every test
here, and he walked along it with the piece drawn above him and below him. Fabio sent the picture.

The rule that tells them apart is the ordinary crossing rule, and it needs nothing new in the data:
**count that surface's own lines above the candidate, and an odd number means the body would be
inside the shape.** At x 4000 terrain one carries three lines, and the count sorts them with no
special cases — the crest at 228 has nothing above it and is ground, the underside at 357 has one
and is refused, the floor at 683 has two and is ground again. It is why "the topmost line wins"
could never work: the floor under an arch is the *lowest* of the three and is the one you walk on.

Two details are load-bearing. It is counted **per surface**, not per piece — a floating strip like
`GRS05`'s is its own entry in `Surfaces[]`, and counting it against the ground below would make that
ground odd and refuse it. And the span is **half open at the right end**, or an x sitting under a
vertex two segments share is counted twice, which flips the parity for the ground either side of
every vertex in the chapter.

**It can only change a surface that doubles back, and `terrain one` is the only one in the game.**
Every other traced piece is a monotonic left-to-right contour, where every x carries exactly one
line and the count is always zero. Confirmed rather than reasoned: with the test instrumented to
report each time it refused a line, L21 through L24 fired it **zero** times across a walk apiece, and
L3 fired it four times, all on the neck's underside between x 4076 and 4088.

**A crate asks the same question through the same code.** `PushableObject.IsBlocked` and
`Level.ClearanceAbove` used to answer for themselves: the first read the topmost line under the
footprint and skipped the piece when that line was overhead, so a rock went straight through a face
standing under an arch; the second skipped sloped objects outright, on the reasoning that a traced
piece has no underside, which stopped being true the moment the sprite grew one. Both call
`SurfaceSolver.TryWall` and `TryCeilingY` now. A rock rolling into the face at 4213 turns and comes
to rest against it rather than passing through the shape.

**Inclination is what a line is, and forty-five degrees is the line between the two.** Flatter than
that and it is something to stand on or duck under, and the vertical pass owns it; steeper and it is
a face. This replaced blocking purely on height, which a 151px rock found at once: a 38 degree line
cutting corner to corner through a wide box is a long chord, and clearing it sideways threw the rock
128px across the map. It also makes `MaxWalkableSlopeDegrees`, which is **85**, close to irrelevant
for surfaces — between 45 and 85 degrees the horizontal pass stops a body before the vertical pass
ever gets the chance to walk it up.

**A face has to be ahead of the body, not merely touching it.** Taken from the clipped piece against
the box's middle. Without it a body resting against a wall is blocked from rolling *away* from it,
which is how the same rock ended up pinned to the face it had just bounced off.

**A round thing touches the ground at one point.** The ground lookup takes the highest line under
the *whole* footprint, which is right for a flat-bottomed crate balancing on a rise and wrong for a
ball: on a slope the highest line is its uphill edge, so it floated there and fought whatever put it
back down — a pixel up and a pixel down, every frame it crossed a slope. Rollers sample their centre.

**Rotation follows the ground actually covered**, whatever moved the body — rolling, gravity down a
face, or a shove. Carried motion is taken off first, since a rock riding a platform sideways is being
carried rather than rolling. A shove lands in the collision pass, before the update takes its own
snapshot, so it is banked there and spent on the next turn; without that a pushed rock slid without
turning at all.

**A roller sleeps until it has been seen.** The world updates whether or not anyone is looking at
it, so a rock authored far down the chapter had already rolled away — or run into whatever was
next to it — long before the player arrived. It now stays exactly where the file put it until it
first appears on screen, and from then on keeps running whether or not it is in view. Waking is
one-way: turning away does not politely stop it.

**Rolling resistance, so momentum ends.** Without it a rock that found a hollow rocked in it for
ever, as a frictionless ball would. `RollDrag` bleeds speed while it is on the ground; gravity
beats it comfortably on a slope, and on the flat it brings a rock to rest. That is the trade:
these will not cross a long flat floor for ever, and they are not meant to.

**Gravity is measured across the footprint, not at the middle.** A rock half over the lip of a
drop has its centre on flat ground: sampling a short span either side of the middle told it the
world was level and it sat on the edge for ever. Sampling its own left and right edges lets it
tip over.

**Culling does not lose them.** `Intent.Pushable` is already a mover in `SolidIndex`, so the
broadphase returns it every frame wherever it has rolled to, and the cull re-activates it whenever
it meets the view. Only the drawing and collision stop off-screen; `Update` runs regardless, so a
rock keeps rolling while nobody is watching.

**Hazards are a capability, not a kind.** Any world object takes `"Hurts": 20` in the level file
and damages the player where it touches him, so spikes are a `still` that hurts, a crusher is a
`moving` that hurts, and a rolling rock will be a rock that hurts. One rule, one table entry
(`DamageTable.Hazard`), and nothing new to author but a number — a bed of spikes, an arc of current
and a guao bush are the same line of code with three different drawings above it.

Something that never moves is dangerous wherever it is — a bed of spikes need not be doing anything —
but anything that moves is dangerous only while it does, which `HazardActive` decides.

`ResolveHazards` runs **outside the `CombatEnabled` gate**, deliberately: a chapter with no
fighting still has spikes, and a rock rolling over you is not combat. It lands one hit a frame at
most and then leaves it to the player's invulnerability window, so a bed of spikes is not sixty
hits a second — and the knockback throws him clear, which is what stops it repeating.

**A lethal hit granted no invulnerability.** `UserControlledSprite.TakeHit` set the window only on
the surviving branch, so a body already at low life had none at all and anything touching it landed
a hit every frame. Invisible until a hazard could be stood next to indefinitely: the rock scored 43
hits in twenty seconds against one death, where it should manage six. Set on both branches now.

Two things make this cheaper than it looks. `StillObject.Draw` **already passes a `rotation`** to
the sprite batch — it is `protected` and always zero, so a rolling rock or a swinging platform can
be drawn turning without touching the draw path. And the collider stays an AABB, which is wrong
for a round rock in principle and unnoticeable in practice at these sizes; the crate-on-a-slope
item above is the same trade seen from the other side.

**Riding is already solved for all of them.** Anything that sets `Displacement` carries whatever
rests on it, and is turned back by a load that meets a lid. A pendulum platform gets a rider that
stays on it, and a crate that rides it, without writing either.

### 3.2 The signal layer, as it now stands

Everything below is authored in the level file and rebuilt on restart.

**Published by** a `Triggers[]` entry — `OnEnter`, `OnExit`, `OnUse`, `OnFallIn` (he lands in it from ground above its top) — and by a `Behaviors[]`
entry in an actor's brain, which carries a `Signal` fired when that behaviour takes over.
Order in a brain is priority, so `Watch` sitting under `RangedAttack` fires when an actor
notices you but cannot yet reach you. It is published **on the change, not every frame**:
being noticed is a moment, and the bus would otherwise carry it sixty times a second.

This is the link a sightline chapter needs — Presidio Modelo is a panopticon, and being
seen has to be able to open a door, wake a camp, or end a chapter. A trigger can also be
gated on the state of the chapter: `After` holds it shut until that signal has fired,
`Until` retires it once that signal fires. A gated trigger reads as empty, so opening the
gate under a standing player still fires `OnEnter`. In the Q overlay it outlines blue.

**`OnLacking`** is published when he presses E in a trigger, or walks into one with no `OnUse`, while its `RequiresItem`
is missing, so a lock can say what it wants (see the item chain in 3.4a).

`Remember: true` on a reaction carries its signal into every later chapter of the run,
where another chapter's `After` can test it. It survives death and level change and is
cleared only by a new game.

A remembered signal is a fact, not an event: it is seeded into the bus without dispatching,
so nothing replays. To *start* in a changed state a world object asks for it — a `door`
takes `StartsOpenIf`, a `moving` or `slopedMoving` takes `StartsMovingIf`, and both are
read at build time. **Seeding therefore has to happen before the world objects are built**,
which on a restart means before `MapWorldObjects`, not with the reactions afterwards.

**Passing a checkpoint records every signal that has fired**, and a death seeds them back.
That is the same mechanism as `Remember`, scoped to the chapter rather than the run, so a
door with `StartsOpenIf` is the one thing that makes a puzzle stay solved across a death.
Without it a checkpoint past a puzzle drops the player on the far side of a door that has
closed behind them.

**Subscribed to by:**

| Where | Property | Effect |
|---|---|---|
| `door` world object | `OpensOn` / `ClosesOn` | sinks or rises |
| `moving`, `slopedMoving` | `StartsOn` / `StopsOn` / `TogglesOn` | platform motion |
| `WorldSprites[]` entry | `SpawnsOn` | holds the enemy back until the signal lands |
| `Reactions[]` entry | `On` | everything that is not a solid |
| `Triggers[]` entry | `After` / `Until` | reads the signal as a condition rather than acting on it |

The Riptor past the door in L22 carries a brain that does this: `RangedAttack` at 500, then
`Watch` at 850 publishing `riptor.sees`, then `Patrol`. Walking into its notice growls and
kicks the camera, well before it is close enough to attack.

A `Reactions[]` entry carries `Delay` (seconds; a second signal restarts the wait),
`Once`, and any of `Cue`, `Track` (empty string stops the music), `Publish` (chains
another signal), `Shake` (pixels), `FocusX` + `FocusSeconds` (cut the camera away to a
point, hold, ease back), `EndsChapter`. Several reactions may share one `On`, which is
how a repeating cue and a one-time camera beat sit on the same signal.

A cutaway suspends the clamp that keeps the player inside the view. The clamp is written
against the camera's right edge, so while the camera is elsewhere it would drag the
player across the level.

Signal names are matched at startup in both directions: a name nobody publishes and a
name nobody subscribes to both raise a warning, as does a cue outside the manifest.
A misspelt signal is otherwise invisible — nothing throws, the door simply never opens.
Conditions are checked against every chapter rather than their own, because the signal
they name may belong to an earlier one.

### 3.3 The Dos Ríos skeleton (L21, a test level since 2026-11-01)

`L21.json`, the first Patria chapter, structurally real and visually placeholder. It runs on
the old `GR***` terrain and the level-1 parallax set; the point is a chapter-shaped thing to
walk, not a picture of Cuba. **`Game2x4.FirstChapter` is set to `L21`**, so Enter starts here
rather than at the legacy levels; set it back to `L22` to play the old game.

It runs to x 110,000 and chains on to the old levels: `Chapter.Next` is `L22`, and it ends on
the same `SP008ORCH` warp actor they use, so nothing ends the game early.

| x | Beat |
|---|---|
| 200 | Start. Open ground for a long walk, nothing asked |
| 1900 | The aura. Closes from 1200 away, then dives, strikes and climbs out; leaves after 18s |
| 3450 | A floor plate opens the first gate at 3700, which stays open |
| 5400 | A crate to push onto a plate at 5750, opening the second gate at 6050 |
| 6800 | The first creature |
| 7242 | A lift under an overhang. It carries a crate up, the lid takes the crate off it, and the platform goes on alone |
| 6100–109,949 | Generated terrain: 97 pieces — 58 platforms, 29 slopes, 10 lifts — from 23 measured textures |
| 108,776 | The warp actor, on to L22 |

Ambient birds fly through the whole chapter: `ESP003DKB` and `ESP008DK`, drawn on the
`likelihoodAutomated` weight of 65/35 and spawned at the view's edge. **A neutral has to be
declared in `WorldSprites` to appear**, with `Intent: "Neutral"` and empty `Positions` — the
spawner looks its texture up by name, and an empty `Positions` list is what loads the texture
without placing anything. Two of the three were undeclared and so silently absent. Under
`--trace` each spawn names its sheet, says `NOT DECLARED` when the level never declared it,
and reports how many are still aloft.

**The lift at 7242** replaced a lone moving `GR006` that did nothing. `GR006` at scale 1 runs
between y 698 and 478, carrying a `GR032` crate at 7400 up into a `GR011` overhang at 7370
whose underside sits at 480. The crate is taken off the platform there and hangs under the
lid while the platform finishes its climb, then is collected again on the way down. Three
numbers matter and are easy to get wrong:

- **The platform must rest above the ground, not flush with it.** At the same height the
  crate lands on whichever the solid index returns first, and statics come before movers, so
  it sat on the ground and the lift rose through it. 14px of clearance settles the question,
  and is a small enough step that a crate shoved off can be pushed back on.
- **A lid must clear the platform's apex.** The crate is pinned at `lidBottom + crateHeight`,
  so the platform's top may travel between `lidBottom` and `lidBottom + crateHeight` — any
  higher and the platform draws through the lid, any lower and the crate is never pinned.
  480 against a 55px crate leaves the platform stopping exactly at the overhang.
- **The lid is narrower than the platform on purpose.** It covers 7370 onward, so the left
  end of the platform is open sky and the player can ride up beside the pinned crate. Riding
  up under the lid is safe either way now: the player is clamped by the same headroom rule and
  turns the platform back, rather than being driven into the ceiling and squeezed out sideways.

**The aura's sheet is not a background bird.** `SM003VULT` belongs to the scripted encounter
at 1900 and nothing else; L22–L24 carried a `Neutral` declaration of it that existed only to
feed the spawner, and it is gone.

**The spawn rate ramps, and now settles.** `AdjustSpawnTimes` — original code, from the 2020
import — takes 100ms off both spawn bounds every 5s. The max stops at 500ms on its own guard;
the min had none, so it crossed zero around 150s and `rnd.Next(min, max)` began returning
negative intervals, which spawn on the very next frame. Measured over 300s: 505 spawns against
75 at a flat rate, and 59 birds airborne at once with the count still climbing at the end.
`spawnFloorMilliseconds` holds the min at 400, which leaves the ramp intact but lands it on a
steady ~450ms interval. Measured again: 247 spawns, peak 19 aloft, converging on 16–17 from
about halfway rather than growing all run.

**The `max` guard is the lever if 17 is still too many.** A bird crosses the 1366px view in
6–23s — speed is `rnd.Next(1, 5)` px/frame, applied per frame — so the population is the spawn
rate times that crossing time, and the rate floors where the `enemySpawnMaxMilliseconds > 500`
guard stops it. Raising that guard, not the min, is what buys a quieter sky.

Every beat above has been watched under `--trace`, not merely parsed: the plate at 3450
publishes `gate1.open` and the door at 3700 reports itself open; a crate on the plate at 5750
opens the door at 6050; the creature at 6800 patrols and attacks (it has no brain of its own,
so it falls back to `Brain.Default`); the aura runs its full arc, `aura.arrives` then eight
`aura.pecks` then `aura.leaves`; and standing on the warp hands over, `chapter L21 -> L22`. What
has **not** been verified is playing the 109,949px on a keyboard: the terrain audit below is
geometry, not a playthrough.

**The whole chapter lives inside one screen height.** The player dies on passing
`clientBounds.Height - FrameSizeY / 2`, about y 718 against a 768 design height, so nothing
walkable may sit below the 712 ground band. There is no scrolling down into a valley.

**A walkable top is not a Position.** `SlopedObject` builds its surface as `position +
Vertices[i]`, and those vertex offsets run to 450px, so a slope's Position sits far above the
ground it actually offers. Laying slopes out by Position put their real surfaces at y 987-1137,
below the kill line and so on the far side of a death. The generator now picks the height to
walk at and derives Position from it, as top minus the left vertex.

**Both obvious ways to audit a gap are wrong.** Tracking the furthest edge reached so far
hides a gap whenever an earlier piece sticks out past a later one, and it once reported zero
gaps on a level with thirty-two of them. Comparing each piece with the next one along fails
the other way now that slopes carry several `Surfaces`: a piece's own second strip sorts
between its first and third, and the comparison invents gaps that are not there — it reported
23 on a chapter that has none. What a gap actually is: a hole in the **union** of the walkable
strips. Sweep them in X, keep the furthest right edge reached, and a hole is where the next
strip starts beyond it — then measure the step across that hole, because coverage is not
walkability. `Audit-L24.ps1` does this against the level file in the repo rather than the
generator's own working list, and was checked by deleting a load-bearing piece and seeing the
hole appear.

The long stretch is **generated, not copied**. `New-Terrain.ps1` takes every distinct
`still` and `sloped` piece used by L22, L23 and L24 — 31 of them — measures each from its own
texture times its own scale, and lays them out at random across five height bands 72px apart.
Two rules make it walkable without being played: no horizontal gap over 200px, and the band
only ever steps one at a time, so no jump exceeds the 136px the player can clear. Slopes carry
their own vertices, which are relative and so move with the piece. It is seeded, so rerunning
it reproduces the same level; change the seed for a different one.

Placing terrain by copying a range of another level's objects does not work. The first attempt
did that and left a 900px hole, because the range chosen had been crossed in L22 by a lift that
sat outside it. Widths have to be measured and gaps checked, which is what the script does.

**Neither script has a home.** `New-Terrain.ps1` and `Audit-L24.ps1` exist only in a Claude
session scratchpad under `%LOCALAPPDATA%\Temp\claude\`, which is temporary storage that will
eventually be cleared. They are the only way to regenerate or re-check this chapter's terrain,
so they need somewhere to live — the working agreement says tools are solution projects rather
than scripts, and these two are the first case where that is worth deciding.

**What is still yours:** the epigraph is empty, and every distance and delay in the vulture
episode is a guess. All of them are single numbers in the file.

The vulture is the first actor built out of the signal layer rather than out of code. Its
brain is `Watch` → `Follow` → `Flee` → `Idle`, where `Watch` publishes `vulture.arrives` on
arrival and both `Watch` and `Follow` are held `Until: "vulture.leaves"` — a signal a
reaction publishes fourteen seconds later. Without that gate it would approach, flee, approach
again forever, because a brain picks by range and range does not change when a moment passes.

**`Range` is horizontal only; the vertical test is `VerticalSlack`.** Getting that wrong is
what made the bird useless: `Watch` had a slack of 500, so it took over the moment the vulture
was within 220px *horizontally* while still 200px overhead — holding its altitude so it never
descended, and publishing `vulture.arrives` so the player flinched at nothing visible. The
slack has to be worked out against the colliders: `Follow` stops at `StopAt` 90 above the
player, so `Watch` needs a slack of about 50 to take over exactly there and no sooner.

**A behaviour that stops has to be the last thing that applies, not the first.** The brain
picks the first match, so a `Watch` sitting above `Follow` with a wide `Range` stops an actor
at the edge of that range and it never closes any further. The vulture parked 108px away and
froze there, which read as being hit by something that was not next to you. `Watch.Range` now
sits just inside `Follow.StopAt` (60 against 50), so `Follow` finishes the approach and
`Watch` only takes over once the actor has actually arrived.

**What a creature keeps doing to you is a state, so a state has to keep saying so.** `Signal`
fires once, on the frame a behaviour takes over. Hanging the flinches off it with delays meant
they fired on a stopwatch whether or not the bird was still there — walk away and you were
still being pecked by nothing. `RepeatSignal` + `RepeatSeconds` republish for as long as the
behaviour keeps applying, so the peck stops the moment `Watch` stops. `Signal` still marks the
moment, which is what the departure timer hangs off.

**An attack is a round trip, not a position.** `Swoop` climbs to `Height` above the player,
rests, dives at his centre, publishes its `RepeatSignal` on contact and climbs out again. The
first attempt had the bird close and hold, which glued it to him: it struck every frame it
stayed there, and arriving and leaving were never visible as separate things.

**An attacker that cannot overlap the player can never look like it hit him.** Every enemy
ejects the player out of its own body each frame, along the shallowest axis. On a flier moving
at 300px/s that ejection carried the player sideways across the whole chapter and off the edge
to his death, and it also held the colliders apart so no centre-distance contact test could
ever pass. `Solid: false` on a character skips the ejection; `DrawDepth` decides whether it
passes in front of him (0.01) or behind (0.03, the default). The player is 0.02.

**Measure from collider centres, not `Position`.** `Position` is a sprite's top-left corner,
so a contact test written against it leaves the actor visibly short of what the numbers call
touching. `CenterDistanceX`, `CenterDistanceY`, `PlayerCenter` and `ActorCenter` are on the
context for anything aiming at a body rather than a corner.

**An actor's speed is authorable.** `Character.Speed` in pixels per second; without one an
enemy gets the level's random 55-99, a third of the player's 350, and cannot follow anything
that is walking away. The vulture is 300: it trails him rather than heading him off.

**A flier steers vertically through `Intent.MoveY`.** `Flies` only removes gravity; without a
vertical intent an actor can never leave the altitude it was authored at. `Follow` closes on
both axes, `Flee` leaves upward, `Watch` and `Idle` hold. Only a flier acts on it — everything
else has its Y owned by gravity and the ground.

**A flier needs `Idle` as its fallback, not `Patrol`.** Patrol leaves steering alone and
relies on the ground running out to turn an actor around; a flier has no ground, so it drifted
out of the chapter, stopped being updated, and never came back. `Idle` now means hold still.

**The cast lives in Content/Characters, one file each.** A level names a character
(`"Character": "aura"`) or names one and overrides a field or two
(`{ "Base": "aura", "IsForDebug": true }`); an inline block still works. Behaviour stays in
C# — `Behaviors.cs` holds the verbs — but a character definition is only data, which is why the
six `Character` subclasses with nothing but a `Create()` factory were dead: nothing had called
one since levels became JSON, and the Riptor was defined twice, in two languages, with only the
JSON copy live. Signals a character publishes belong to it, not to a chapter: the aura
publishes `aura.arrives`, `aura.pecks` and stops on `aura.leaves` wherever it appears.

**LevelActors ignore their Character block.** The hint and warp friends are spawned by a
hard-coded texture-name branch in `Level.World.cs`, so the character data L22-L24 carried for
them was parsed and thrown away. Dropped rather than extracted. Worth revisiting when the real
cast exists.

**A chapter can be run with nobody watching it.**
`PMGuanabo2x4.exe --level L21 --start 1400,500 --seconds 32 --trace out.txt` opens a chapter straight from the
command line, quits on its own, and writes what every `IsForDebug` actor is doing plus every
signal the bus carries. Four fixes to the vulture were shipped on arithmetic alone and all
four were wrong; the trace showed the real cause in one run. Reason about an encounter only
after reading its trace.

**Actors can be asked what they are doing.** `IsForDebug: true` on a character puts its state
on the Q console, including `brain:` — the behaviour the brain chose, the distance it measured,
and the movement it asked for. The vulture has it set while its arc is being tuned; take it off
when it reads right. It was `internal` until now, so it could never be set from a level file.

### 3.4a Chapters 1 and 2, De Montecristi a Cabo Haitiano (L1 and L2; L1A until 2026-11-01)

#### The road after the cave, L5 to L14 (2026-11-22; fourteen chapters since 2026-12-04)

`CHAPTERS_PLAN.md` holds it. A chapter's file number is its number on the map. Since 2026-12-04 the road is fourteen chapters, shaped
round the meeting of Martí, Gómez and Maceo: L5 Rancho de Tavera (`l5.py`) → L6 Loma de Pavano, played by Gómez (since 2026-12-06; `l6.py`, folder 0018: green teeth, pits, the loma shedding rocks, wind) → L7 Arroyo Hondo y el Jaibo (the monte
of Arroyo Hondo, then the cañaveral and the ingenio, `l7.py`; played by Gómez since 2026-12-06, Martí waiting at the camp) → L8 Camino de La Mejorana, played by Maceo (`l8.py`) → L9 La Mejorana, the
three together → L10 Baraguá y el Cauto (Hato del Medio fused in) → L11 Dos Ríos (`l11.py`, 2026-12-10: the days 13 to 18 May, ending on the unfinished letter to Mercado; Martí's death never shown) → L12 La
Trocha, played by Maceo, to Gómez's camp (`l12.py`, authored 2026-12-08: the forts and their lanterns, the ditch, the railway going off north) → L13 La Habana and L14 the Quinta de los Molinos, played by Gómez (`Chapter.Player`; L14 ends
the game as released, `IsFinal`, Gómez sitting under the ceiba, then the closing poster `Content/Scenes/Poster.json`). L21 and the test
chapters are reached only by `--level`. Since 2026-12-10 every chapter is authored in its own script; `tools/levels/chapters.py` builds none. The map has fourteen marks.

Since 2026-12-06 (Fabio's three asks, CHAPTERS_PLAN.md "Built 2026-12-06"):
- **L6 authored:** `tools/levels/l6.py` (16000 wide, ground BP1437-BP1466, backdrop `backdrop_l6.py` in 0018): the río Jobo's ford, steep
  climbs and pits (walls to about 36 degrees), four teeth (`PEAKS` 5600, 9100, 10700, 13320), the cumbre and its naranja, dusk, the clearing;
  the diary's 18 April lines; ends on "La noche bella no deja dormir".
- **Rockfall** (`WorldObjects/Creatures/Rockfall.cs`, art `tools/ballpen/rockfall.py` BP1433-BP1436): between MinX and MaxX, every `Pace`
  seconds or so grit trickles for 0.9 s at a spot ahead of him and a rock comes down there, thuds in dust, bounces, rolls, breaks; boulders roll
  off each of `Peaks` every 9-16 s while he is on its slopes; grit runs down slopes in view; the wind lifts dust packets (`Level.Blow`). A fast
  stone costs a blow (`Damage`, half for a small one). Each rock in view is lit live as it tumbles (`ReliefPicture` domes, `"Relief": false` keeps the flat pictures). `Chapter.Dust` adds the blown specks.
- **Wind:** `Chapter.Wind` (0-1) loops `Audio/Wind`, made from noise by `tools/audio/wind.py` (ours, no licence), gusting and louder higher
  up (`Level.Wind.cs`). It follows the global sound switch like every other sound (Fabio, 2026-12-06).
- **Leader** (`WorldObjects/Creatures/Leader.cs`): a leader on the plane from his own sheet, in front of the scenery (0.125), behind the
  player. `Pose: "Asleep"` holds LieDown's last frame on his `Bed` (drawn by the creature, a still would bury him), slanted `Tilt` degrees
  into the plane and shortened by `Squash`, breathing; `WakesOn` plays LieDown back and stands him. Standing, he turns to Martí within 520px.
  Gómez: asleep in L4's cave west of Martí's bed (`general()` in l4.py; a hint as Martí passes; up when `river.risen`), in L1's yard by the
  table, on L3's beach by the boat (row in L3.json), outside L5's rancho; in L11 he is in the saddle (the Rider, below).
- **Ink colouring:** `tools/drawings/inkcolor.py` and the `inkcolor` skill colour his drawings part by part, alpha untouched;
  `Palm02Color`-`Palm06Color`; L13's and L14's near palms use them (Fade 0.1). After his review the same day: fronds in his
  majagua's turquesa (BP888), some single strokes ochre (field kind `lines`), and the ribs out of the stem and the crown kept in his
  black (`keep`): the foliage is never all colour.
- **Gómez rides out (L11, 17 May):** `WorldObjects/Creatures/Rider.cs`, a leader astride a horse driving the same `Horseback` as
  `Mount` by itself: he waits in the saddle (SS004GOMEZRIDE on BP943HORSEB) at x 18500; at 18220 the line "El General sale con cuarenta caballos,
  tras el convoy de Bayamo. Yo me quedo a escribir." and 2.2 s later (`gomez.rides`) he walks the horse on, gathers to `Pace` 300 and
  rides east; past `MaxX` he is gone, only once out of sight. Laid by `l11.py` (by chapters.py until 2026-12-10).
- **The Mayor General (L5, 15 April):** an `Embrace` row on Martí's and Gómez's sheets (`marti_poses.embrace`, hip column 44, the two
  hips 50 apart; `marti.py --only` now takes a row appended at the end and keeps every other row's pixels). Gómez waits under the
  plátanos at x 24130 on Martí's line; at 24080 (`mayor.general`) the reaction `Embrace`/`EmbraceX`/`EmbraceSide` puts Martí there
  and holds him 4.6 s while the Leader's `EmbracesOn` plays the same timing (`Embraces.Frame`: reach, two pats, hold, let go);
  the naming as a hint, then "Lo abrazo. Me abrazan todos." in the diary's voice. "Todos" are not shown: no other men are at Tavera.

#### L1A cut in two, and the chapters renumbered (2026-11-01)

Fabio, 2026-11-01: the chapters are now Martí's own road in 1895, from the diaries. The anachronistic chapters (Habana
Vieja, the Plaza, the Presidio, the Sierra, UMAP, the Malecón, 11 July, Calle Ocho) wait for a later release; they are
kept under `Later` in `Content/Chapters.json`, which the game does not read.

| # | Place | Country | When | Level |
|---|---|---|---|---|
| 1 | Montecristi | República Dominicana | 1 April 1895 | L1 |
| 2 | Cabo Haitiano | Haití | 6 to 9 April | L2 |
| 3 | Playita de Cajobabo | Cuba | 11 April, night | L3 |
| 4 | Cueva de Juan Ramírez, "campamento antiguo, bajo un farallón" ("El templo" is not in Martí's text, *Verify* in Gómez's) | Cuba | 12 and 13 April | L4, dressing only (`L4_PLAN.md`, 2026-11-07) |
| 5 | Rancho de Tavera: Gómez names Martí Mayor General, Ruenes' men there | Cuba | 15 April | not built |
| 6 | Arroyo Hondo, José Maceo's fight (*Verify*) | Cuba | about 25 April | not built |
| 7 | La Mejorana: Martí, Gómez and Antonio Maceo | Cuba | 5 May | not built |
| 8 | Llanos del Cauto, toward Jiguaní (*Verify*) | Cuba | mid-May | not built |
| 9 | Dos Ríos | Cuba | 19 May | not built |

Rows 4 to 8 come from secondary sources and memory; check each against the *Obras completas*, vol. 19, and their
map positions (approximate in `Chapters.json`) against a map. Dos Ríos as 9 is the end of the road the list leads to.
**2026-11-07: the diary was read day by day for these rows, and `DIARIO.md` holds it.** It confirms 6 (25 April) and 7 (5 May)
and dates 4 to 12–13 April. It notes that the diary ends on 17 May and that the 6 May pages are missing. Read it before laying
out any chapter from 4 on.

**The files:**

| Was | Now |
|---|---|
| `L1A.json`, x under 15200 | `L1.json`, Montecristi, the same x |
| `L1A.json`, x 15200 on | `L2.json`, Cabo Haitiano, x less 15200 |
| `L1B.json` | `L3.json` |
| `L2.json`, the Dos Ríos skeleton | `L21.json` |
| `L3.json`, `L4.json`, `L5.json`: Enceladus, Hyperion, Iapetus | `L22.json`, `L23.json`, `L24.json` |
| `L7.json`, the phases' test bed | `L25.json` |

- The test levels sit from L21 so the numbers under it stay the story's. Play runs L1, L2, L3, then on through L21 to
  L24, which is final; L25 stands alone.
- Level names in this document were rewritten to the new numbers throughout, older passages included, except `L1A`:
  passages written before 2026-11-01 keep that name and its x. An L1A x at or past 15200 is that x less 15200 in L2.
- The ballpen plans were renamed with them: `L1_batey`, `L1_river`, `L2_plaza`, `L2_shore`, `L3_*`.
- **Saves are version 3.** Fabio said to forget the old ones: an older save is set aside on load, renamed and not
  deleted, and the title offers a new game.

**Two scripts since 2026-11-03.** `tools/levels/l1.py` builds L1 and `tools/levels/l2.py` builds L2, each whole and in the
game's own x and y: a number in a script is where `--start` finds it. Nothing is shifted or cut any more.
- `kit.py` is what every level script uses: the object makers, ground laid from a ballpen plan, drawings placed on or behind the
  ground, the stand-in ground pieces, and writing the level and its sheet. A new chapter in the same recipe is a new `lN.py` on it.
- `seam.py` is what L1 and L2 agree on: L1's end (26400) is L2's x 0, the backdrop and settings both share, the town's night
  (the dark, mood and haze, each run 3000 past the seam). The first morne that stood in both is gone (3.4, 2026-11-04).
- The sections: `l1_montecristi.py`, `l1_river.py`, `l1_forest.py` (the woods, the deadfall, the forest), `l1_loma.py`,
  `l1_garita.py`; `l2_town.py` (was `cabo.py`), `l2_ship.py` (was `nordstrand.py`). The stand-in props are `props.py` (was `art.py`).
- Rerun `py tools/levels/l1.py` or `l2.py` after a change, `props.py` first if a stand-in prop changed.
- Checked when made: both wrote their levels byte for byte as `l1a.py` had, except 23 Ids in L2 that named an old x (`house at`,
  `doorway at`, `rail at`, now L2's x) and the forest cotorras' `MaxX`, written as the 27000 the old shifts had made it.
- The ground plans `L1_river`, `L2_plaza` and `L2_shore` were moved to the game's x and y; only their placing changed, not a drawing.
- Passages below that speak of `east()`, `halves()`, `DY` or `CUT` describe the old build, and their x are its x.

**The cut** was `halves()` in `tools/l1a/l1a.py` until 2026-11-03. It built the whole road as before, then cut
it at `CUT` (15200 when it was made, 20400 after Milestone 9, 23400 after Milestone 10, 26400 since Milestone 11: `border.AT + border.W`), where the coast road's last piece ends and the edge of Cabo Haitiano begins, and writes `L1.json`
and `L2.json`. Rerun it rather than editing them; rerun after the renaming, it wrote both byte for byte.
- Scenery reaching across the cut is in both: only the morne behind the cape.
- A dark, mood or haze span across the cut runs 3000 on past the end of each half, so neither shows its fall. L2 is
  full night from its first pixel.
- Each half keeps the reactions to the signals it fires, and to what those reactions fire.

**L1's end.** Three tall volumes across the road at `CUT - 900` and 120 apart (25500, 25620 and 25740 since Milestone 11, past the
garita), one item each, chained by `After`: the map, then the oar, then the rope (the Manifesto until 2026-11-03). Without one, its line
says what is missing (*Sin el mapa no se encuentra el camino al Cabo.*, *El remo quedó en la choza del pescador.*, *La soga
quedó en la choza del pescador.*), a short fade, and he is put back where it lies: the checkpoint before the garita (23900) for the map,
the hut's (13200) for the other two. With all three,
`road.ends` fades out and ends the chapter. They stand short of the cut, so the empty world past it never comes into
view.

**L2's start:** `PlayerStart` 100,492, at the chapel on the edge of town. Its card is *Cabo Haitiano, 6 de abril de
1895*. It `Carries` the Manifesto, the map, the oar and the rope, so the chapters map and `--level` can open it.

**L2's church (2026-11-14):** the old colonial church at the end of the second street takes 7200-15200
(`tools/levels/l2_church.py`, art `tools/ballpen/church.py`, plan CHURCH_PLAN.md), and **everything east of 7200 moved 8000
east** for it: the waterfront is 15200-17600, Mercier's house 17600-19200, the Nordstrand from 18300, her helm at 25380. Older
notes giving L2 x past 7200 are 8000 short.

**The map** has nine chapters. The card prints each one's `Country` with its year (*República Dominicana · 1895*), and
the three countries are named on their land (`Countries`). Marks 3 to 9 are close together, so 3, 5, 6, 8 and 9 sit
on leader lines.

**Proved on the Verify build, not play-tested:**
- The validator finds only the usual vertical edges on the ground pieces.
- L1 opens at Gómez's house.
- The road's end without the Manifesto: its line, the fade, and he is put back from 14309 to 13217. Walking on, he
  takes the oar and the rope, and is put back again.
- With all three (a temporary `Carries` on `L1.json`, restored and hash-checked): `road.has.manifesto`,
  `road.has.oar`, `road.ends`, then `chapter L1 -> L2`.
- L2 opens at the chapel at night. Its five reach the davits' station at 16610.
- E at the davits with the compass (a temporary `Carries`, restored and hash-checked): `boat.lowered`, then
  `chapter L2 -> L3` and the crossing.
- L3, L21 and L25 open. The map, from a scratch save with L1 to L3 reached.
- `--start` carries over into the next chapter, so a run through a chapter's end lands the next one at the same x.
  That is the test harness, not the level.

#### The split into 1A and 1B (2026-10-25)

**Fabio split chapter 1 on 2026-10-25.** Something comes before the landing now: Martí's road from
Montecristi in the Dominican Republic to Cabo Haitiano, which is the name of his other diary (*De
Montecristi a Cabo Haitiano*) and the start of the last one (*De Cabo Haitiano a Dos Ríos*). L1A
ends on the *Nordstrand* lowering the boat. The crossing is a cinematic between L1A and L3. **No
swimming or rowing as gameplay** ("hard to get and accomplish with quality"): the game stays an action
game on land, like Limbo, Metroid Dread and Zelda. The swim code stays in the engine, and no level uses it.

- **Ids, until 2026-11-01:** `GameLevel.L1A = 9` and `L1B = 10`. Both chained on an explicit `Next`, because the scan
  at `NextChapter` counted upwards only to `L8`. `L1 = 1` stayed in the enum, but only so that saves made
  before the split could be read. `SaveStore.Migrate` turned `L1` into `L1B` in `Chapter`, `Reached` and
  `Finished`, and dropped that chapter's checkpoint memory. `FirstChapter` was `L1A`. Now the enum is `L1` to `L3`
  and `L21` to `L25`, the scan walks every defined level, and `FirstChapter` is `L1`.
- **The stub:** `L1A.json` has two copies of the inland grove pieces and an `embark` trigger at 2900
  that ends the chapter into L3. The card says only `1895` until the diary research settles the date.
- **The map:** a chapter entry can carry a `Label`, printed instead of its number, and a `From`
  [lon, lat]. `From` draws a small mark there, and the route starts from it. 1A is Cabo Haitiano at
  19.759N 72.200W, from Montecristi at 19.848N 71.646W. 1B is the landing.
- **The plan, in milestones:**
  1. the split
  2. the crossing cinematic (`Chapter.Opening`)
  3. *el jolongo*, the backpack: items carried between chapters, and diary pages
  4. the landing night in L3 (the boat turned over, thorns, swamp, the fence, the farm dog, the
     companions going ahead, sleeping in the house as the ending)
  5. L1A in full, with a sightline zone in the port and a dark hold for the lantern

  The plan lives in `C:\Users\Fabio\.claude\plans\modular-chasing-feigenbaum.md`.
  Milestones 1 to 5 are done.

#### The item chain, the Zelda way (2026-10-31)

Fabio, 2026-10-31: *"i want the existing items, that the player finds, to serve a purpose, to be needed to continue, making
the game or puzzles mandatorily follow a sequential behavior, as Zelda does."* Every item L1A gives is now needed further
on, in order. Built, and traced with and without each item. Not play-tested.

| Found | Item | Opens | Without it |
|---|---|---|---|
| The dead guásima's limb by the garita, 24770: the wind takes it off the garita's bench as he comes under the deck (Milestone 11) | El mapa | L1's end, 25500 | *Sin el mapa no se encuentra el camino al Cabo.* (put back at 23900) |
| Mercier's door, 24930-25190 (either door, under the farol), opened by E: nothing asks for the Manifesto since 2026-11-03 | El jolongo, with the farol inside it: `taken.the jolongo` grants `lantern` 2s later | the dark hold: `hold.lit` reveals the compass | *Oscuro. Sin luz no se encuentra nada.* |
| The fisherman's hut, 13230 | El remo | the battened hatch at 29600 (`hatch.pried`: the boards go to planks and he drops in), and the shore boulder's page at 7500, a walk back west | *Hace falta una palanca.* |
| The hut, 13480 | La soga | the derrick, 26215 (`crane.run`) | *El tablón no sube sin soga.* |
| The hold, 30500, only in the farol's light | La brújula | the davits, 32130: *Bajan el bote.* | *Sin brújula no hay rumbo.* |

- **Fixes from Fabio's play-test, 2026-10-31** (all traced):
  - **The Manifiesto was earned, not handed over:** a `Drift` off the table to the corral's low limb. **Taken out 2026-11-03**
    (Fabio: *"too soon for that kind of pressure ... I dont even think the manifiesto should be what flies. Maybe the map"*). The
    Manifesto lies on Gómez's table as a plain pickup and nothing asks for it; the wind and the gate went to the map, at the garita
    (3.4d Milestone 11). The corral is still the crossing of the hedge. **The pickup is gone too, 2026-11-20** (Fabio: *"That
    documents was not found in the middle of the road historically. Drop that beat."*); the table stays, L2 no longer `Carries` it.
  - **Mercier's door is marked.** It is the only lit door on the waterfront: a farol on the wall between his two doors
    (a world still with `Glow`, which now gives a warm halo as well as lifting the night). The trigger covers both doors.
    Lola calls from the balcony as he comes along the quay: *Mercier lo espera. Toque a la puerta del farol.* (since 2026-11-03; before,
    *Mercier espera carta del General*, when the door wanted the Manifesto).
  - **A crate on a crate is a climb, not a soft-lock.** The ledge catch takes a still crate's top from a real jump (not
    while leaning on it to push). A deck crate shoved down the hatch onto a fruit crate had left him walled in the hold.
  - **A pushed body crosses ground seams.** The sugar cart, pulled west, fell through where one ground piece meets the next
    a few pixels higher. A crate now hands itself to the next surface within a step instead of falling.
  - **Watchers are solid.** He stops at a watcher's body and a watcher stops at his. The grab is measured from the body's edge.
- **The lantern is no longer a pickup on the bridge deck.** The bridge deck says *Yo en el puente.* (`bridge.reached`).
- **The hold has one way in, the hatch.** The scuttle over its ladder (`BP278SCUTTLE`) is solid from above and opens only
  from below, once he is on the ladder (`scuttle.opens`), and then stands swung up (`BP279SCUTTLEOPEN`). The hatch cover is
  `BP277HATCHCOVER`. All three are drawn in `tools/ballpen/ship.py`.
- **No strand.** Without the farol in the hold, he climbs out by a crate and the scuttle, goes down the bow's rope ladder
  and back to Mercier's. Without the compass at the davits, the hatch is already open.
- **A rockfall on the coast road was tried and dropped:** any rock short enough for an oar to move is in reach of the ledge
  catch (its shoulder was 200px up, against a reach of about 290), and one out of reach is too big to lever.
- **Built by** `tools/l1a/l1a.py`, `tools/l1a/nordstrand.py` and `tools/l1a/monte.py` (the Manifiesto). Rerun `art.py`, then `l1a.py`.
- **L3 carries what L1A gave** (`Carries`: jolongo, oar, revolver, rope, lantern, compass), so its locks are uses:
  - **The oar** levers the boat over (`boat.turned`, *Viramos el bote*).
  - **The crab's tunnel is dark** (a `Darks` span with its top at 770). The roots out show only in the farol's light
    (`tunnel.lit`).
  - Both are hand edits in `L3.json`.
- **Engine: `OnLacking` on a trigger.** It is published on a fresh E press in the trigger, or on walking into one with no
  `OnUse`, while its `RequiresItem` is missing. A reaction's `Text` then says what is wanted. The validator counts it as a
  publisher.
- **Proved on the Verify build,** each lock with and without its item. The test copies carried the item and were then
  restored and hash-checked. In L1A: Mercier's door, the hatch, the hold, the scuttle and the davits. In L3: the tunnel and
  the boat. The Manifesto is taken walking from the start. No new load warnings.
- **Not yet:** one run of all of L1A in order by hand, and whether the lines read as hints.

#### The landing night in L3 (2026-10-25)

The diary for 11 April, after the boat: *"Viramos el bote, y el garrafón de agua. Bebemos málaga.
Arriba por piedras, espinas y cenagal. Oímos ruido, y preparamos, cerca de una cerca. Ladeando un
sitio, llegamos a una casa. Dormimos por el suelo."* Each line is a beat, and each beat leaves a
diary page.

- **The five** (`Companion.cs`, `kind: "creature"`, `Species: "Companion"`): drawn from his own
  sheet, Walk and Stand rows, tinted negro. They keep to a list of `Stations`.
  - **Moving on:** they go on to the next station once he is within 320px, unless the station has
    `WaitFor` (the boat, the gate) or a `HoldOn`/`HoldUntil` (the noise) holding them.
  - **Hops:** under 1200px they walk. Further, they wait until both they and the station are out of
    sight, then they are simply there, grounded by searching the world from the top in bands.
  - **Skipping:** a station he is already 600px past, while they are out of sight, is passed over.
  - **`Inside`:** the last station has it, so it is not drawn once they are there; they go into the
    house ahead of him.
  - **Spacing:** `Lead` spreads the five ±90px.
  - **Kicks:** none of them can be kicked.
- **The boat** at the start, on the flat at 1080: E there (`OnUse`) publishes `boat.turned`.
  - The upright boat breaks with the new `BreaksInto: "Vanish"` (a swap, nothing thrown), and the
    hull turned over appears and is solid.
  - The *Viramos el bote* page hops out.
  - The five wait at 1600 until then; that is the only hint the verb gets.
  - The jug stands beside it, and the *Bebemos málaga* page lies at 1720.
  - **2026-12-11** (Fabio: "too many things. The boat, Gomez, the trunk. Too crammed ... the player doesnt animate or change state to
    perfor that action"): Gómez (`gomez at the boat`) and the log's flat (`playita the log`, BP1044) are gone, also from
    `l3_playita.py`. The use spot is the boat's west end only (990-1110) and is still A. It has `Heave: 1.6, HeaveAt: "the boat"`
    (new on triggers): he kneels with his hands on the boat's end and heaves (the Crouch rocking of Pry.cs, every hero's sheet has
    it), stays down 0.35s more, and only then `boat.turned` fires. The boat then rolls over in 0.9s (new `RollsOn` / `RollsIn` /
    `RollSeconds` / `RollLands` on stills, StillObject.Roll.cs): the first picture flattens edge-on as it lifts, the second
    opens out and settles, solid only once down, and publishes `boat.landed`. The page (`HiddenUntil`) and the thud wait for
    `boat.landed`. Traced as Martí, Gómez and Maceo: `--start 880,480 --script "Right@5-5.35;A@5.6-5.8"`.
- **El cenagal** in the hollow:
  - **Mud** is a new `Slows` (0–1) on a still. It scales his push, not his top speed, since pace is
    push against drag: 169 px/s becomes 76. It works on contact, so passable mud slows too.
  - **The layout:** one solid slab that gives 8px (30330, at scale 1.5 over the flattest floor),
    with passable mud either side. Four flat slabs on a curved floor had left a step he could not
    climb.
  - **Mosquitoes** (`Swarm.cs`) find his head between 30080 and 30920 and make him flinch every
    2.8 seconds.
- **Las espinas** on the hillside:
  - A flat-topped outcrop (31560) blocks the walk, and thorn scrub (31790, scale 0.8, `Hurts` 10)
    lies past it.
  - A running jump taken from the outcrop's top between 1.05s and 1.3s into the sweep clears the
    scrub; running off the edge lands in it. Swept by trace.
- **The ridge:**
  - At 33100 `noise.heard` plays a growl. The five hold behind the dry-stone wall (33250) until
    `noise.passes`, 4 seconds later. The *Oímos ruido* page lies there.
  - The gate at 33980 is too high to jump and has `NoLedgeCatch`. E at it opens it (a `Vanish` swap
    to the open gate). The five wait there for it.
- **El sitio** (`PR110`–`PR112`, the farm piece from `tools/inland/farm.py`):
  - The yard is sunk 94px between two rims. The dog (`FarmDog.cs`) is chained at 35029 with a
    170px reach. It sleeps until he is 520px off, then barks (`dog.barks` lights the bohío's window)
    and bites for 10 with a hard knock back.
  - The low way through the yard costs four bites. The high way is the fence's top rail
    (`PR113RAILTOP`, a one-way ledge with `NoLedgeCatch`, so it takes a jump), 80px over the rim.
    Any jump at it between 0.6s and 1.05s crossed without a bite.
  - **Two things learned:**
    - A ground search started inside a solid's box returns its top. The rail's posts made one box
      down to the yard floor, and the dog climbed onto it. The rail is now only its top beam, and
      the posts are passable scenery (`PR101RAIL`).
    - Walking into a ledge at chest height lets the ledge catch take it, which made the high way
      automatic.
- **The bohío** ends the chapter. `landfall` is gone.
  - Rocks behind the house (35782) are its wall, so he stops at the door.
  - E there publishes `house.enter`: a 2-second fade to negro, held 5 seconds, with the HUD hidden.
    *Dormimos por el suelo.* is shown as the page `the-floor`. `EndsChapter` follows at 6.5 seconds,
    into L21.
- **Proved by trace and shot:**
  - Each beat above.
  - The five from the hollow to the house in one run: ahead of him at the outcrop and at the wall,
    held by the noise, at the gate, and then inside.
  - `floats.py` is clean.
- **Not yet:** a single run of the whole chapter from 780 with the boat turned, and the dog and the
  noise use legacy growls until there is an openly licensed bark and rustle.
- **After Fabio played it (same day):** "too short and brief... everything happens too fast"; the five
  "teletransported" again and again; pages too easy, and a page over the thorns grabbed mid-jump was
  "super mario". Three changes:
  - **Room.** `tools/inland/shift.py` moves everything past an x east, keeping the file's
    one-line-per-object layout. Two new pieces were put in with it (`tools/inland/pacing.py`):
    - the dry ground between the hollow and the hillside (31229, `PR114`–`PR116`)
    - the hilltops between the ridge and the farm (36029, `PR117`–`PR119`)

    Each gets copies of his drawings, and `floats.py` is clean. The landing night now runs from
    26429 to 39629, and every position after 31229 in this section moved 1,600 or 3,200 east.
  - **The five appear three times.** Their stations are the boat (`WaitFor boat.turned`), the wall
    (the noise hold) and the house (`Inside`). They wait at the boat until it is out of sight, and
    are at the wall when he gets there.
  - **Pages in crates up high.** The first two stay as they were: the one on the beach, and the one
    the boat gives. Each of the other four is in a crate on top of a stack of limestone.
    - **The stacks:** wine at 1560, uphill at 31700, noise at 35150, the house at 36800. Each is
      `PR120STACK`, a passable picture, with `PR121STACKTOP`, a one-way ledge with `NoLedgeCatch`,
      at 430px.
    - **Hidden:** the top is above what the camera shows from the path, and only the vine
      (`PR025VINE`) up its west face hints at it.
    - **Taking it:** he climbs, shoves the crate off the east edge, it breaks on landing
      (`BreaksOnLanding` 200), and the page shows where it fell (`HiddenUntil <crate>.open`).
    - **Proved:** at all four, by trace.
  - The stone wall is scenery again.

#### El jolongo — items and diary pages (2026-10-25)

**What he carries goes in the jolongo, Martí's cloth bag; what he finds of the diary is kept with
it.**

- **`Content/Items.json` is the catalogue.**
  - Items have an English `Id`, a Spanish `Name` and `Line`, and an `Icon` prop. Pages have an `Id`,
    the `Chapter`, the `Date` and the `Text`.
  - `Verify` marks a page quoted from memory; it is checked in the Milestone 5 research.
  - The first items are `backpack`, `manifesto`, `rope`, `lantern`, `compass`, `oar` and `revolver`.
    The first pages are 9 April's departure and seven lines of 11 April.
  - The item lines are placeholders for Fabio to rewrite.
- **What he has lives in `RunState.Items` and `RunState.Pages`.** Deaths, checkpoints, rebuilds and
  chapters do not touch them; a new game clears them. They are saved (save `Version` 2; a version 1
  save reads as empty).
  - They are not in a checkpoint's memory, so an item taken and then lost to a death stays in the bag.
  - The pickup comes back with the chapter, and taking it again only publishes its signal.
- **A pickup gives an item or a page**: `"Item": "<id>"` or `"Page": "<id>"` on a `pickup`.
  - Taking it shows the item's name, or the page's line, low on the screen with `Caption` (the
    chapter card's band).
  - A page's line holds for 5 seconds. Nothing shows the second time.
- **`Chapter.Carries`** lists what a chapter can assume he has. It is added whenever the chapter
  is built, so a chapter opened from the map or by `--level` is not missing it. L3 and L21 carry
  the jolongo, the oar and the revolver.
- **Scenes give items:** `Grants` is added when the scene ends or is skipped. The crossing gives the
  oar and the revolver ("Nos ceñimos los revólveres").
- **Gates:**
  - A trigger's `RequiresItem` keeps it inert until the item is in the bag.
  - A rope's `RequiresItem` means the rope is not there at all, neither drawn nor catchable, until
    he has it. That is the hook he hangs his own rope from.
- **Reactions gain:**
  - `Text` and `TextSeconds`: one line.
  - `Voice` (2026-11-13, Fabio: Martí's diary must never be read as a hint): `"Diary"` for his own words, drawn in IM FELL DW Pica
    Roman since 2026-12-07, IM FELL English Italic before (`Fonts/Diary.spritefont`, SIL OFL, its licence shipped) on a warm band ruled in ochre, his notebook (`BP696DIARYMARK`)
    before it; anything else is a hint, in Score on the negro band, a bulb (`BP697HINTMARK`) before it. Pages found and a
    scene's lines are the diary; an item's name has no mark. `Caption.cs` dresses each; the marks are a first pass
    (`tools/ballpen/icons.py`). Every `Text` needs its line in `English.json`: a level script names any that lacks one.
  - `Fade` and `FadeHold`: to negro and back. The line draws over the fade, so it can be read in the
    dark.
  - `GrantItem`.
- **The pause menu has JOLONGO**, opened and closed like the controls page.
  - The left column has what he carries: icon, name and line.
  - The right column has `PAGES n / N` and the pages found, by date, in diary order.
- **Icons** are SVG props `PR084`–`PR090`, and `PR091` is a page lying in the world. All are
  stand-ins for Fabio's drawings.
- **The validator** warns when an item or a page named in a level, a `Carries`, a `RequiresItem` or a
  `GrantItem` is not in the catalogue.
- **Placed so far:** the jolongo and the departure page in the L1A stub, and the last-out page at
  1000 in L3.
- **Proved by trace and shot:**
  - Taking the jolongo and the page shows their lines.
  - A restart keeps the jolongo, and taking it again shows nothing.
  - The checkpoint save holds the items and pages, and a continue shows them on the JOLONGO page.
  - In a throwaway copy of L1A:
    - A trigger gated on the compass never fired.
    - A `GrantItem` lantern came in under a fade.
    - A lantern-gated trigger then fired with its line.
  - L21's rope gated on an item not held was not there, and gated on one held it was.
- **Known:** the HUD still draws over a `Fade`; fix it before the house ending in Milestone 4.

#### L1A lowered, the camera untouched (2026-10-26)

**Fabio, on a shot of the Nordstrand's deck mid-screen: "the super high terrain i was referring to earlier, this is what
i want to be lower."** He meant the ground itself, not the view; a camera change (feet always at 640) was rejected and is
in `git stash` ("Trine framing (feet at 640)").

- **`l1a.py` lays everything out on the old line and writes it `DY` = 120 lower.** Every y moves together: positions,
  pivots, the derrick's wheel, triggers, checkpoints, `PlayerStart`, `BottomY` and `DeathY`. The streets and quay now
  walk at about 640–666, near the bottom of the view.
- **The deck is 180 over the quay, not 240**, so on board his feet sit at 480 instead of mid-screen. The derrick lifts
  176. His best jump falls 43px short of the deck, and the ledge catch takes the hull's edge, so he can also climb
  aboard by hand at the red corner; the derrick is the story's way, not the only one.
- **`NoLedgeCatch` is gone (2026-10-26).** Fabio: "the thing you added where the player cannot attach on certain levels,
  or areas, remove it." Removed from the engine (`SpriteModelBase`, `StillObject`, `Level.TryLedgeTop`), from L1A
  (balcony, roof, bridge roof, ship's side), L3 (rock shelf, sea cliff, gate, yard rail, far rocks, noise stack top)
  and from `l1a.py`. Every top his hands can reach can be caught; a puzzle that needs a top out of reach puts it out of
  reach, it does not forbid the hands. Notes about it further down are history.
- **Bees on the coast road (2026-10-26).** `the bees`, a `Swarm` at 5300 (MinX 5050, MaxX 5550) given the bee sheet
  `ESP003DKB`: with a `TextureName` a swarm draws nine animated bees instead of specks. Same behaviour as the
  mosquitoes: they find his head in their stretch and make him flinch every 2.8s. Proved by trace and shot.
  A kick that reaches the cloud swats three; nine swatted and they are gone (`FleeSignal` if set). Proved: three
  kicks, 6, 3, 0 left.
  They follow him like the vulture: `FollowSeconds` 18 on a swarm keeps it on his head anywhere once it has found him,
  then it climbs away and is gone (`HideSignal` if set). Zero, the mosquitoes' default, keeps a swarm over its stretch.
  Proved: found at 5050, still biting him out at 4669, left him at 6160 eighteen seconds on.
- **Combat is on, and the kick is always his (2026-10-26).** Fabio: "let me always combat for now. Only at some
  specific places we will prevent the player from doing it, but he must be able to kick anytime he wants always."
  L1A and L3 have `CombatEnabled` true again. `Level.CanKick` is simply true, and the per-fight arming (`KickArmed`,
  the reaction field `Kick`, L3's crab reactions that used it) is gone. Where combat is to be prevented later, it is
  the firing that goes, never the kick.
- **Blows, and night with real lights (2026-10-28).** Fabio: "the character with a lantern should be able to take a hit
  from a thrown rock or a punch (row 7 in the subzero spritesheet), or a kick ... the kick collides many times with the
  characters. Also, that pitch darkness with the ring of light surrounding the player, that's too old."
  - **F punches**, with SS001SZ's Morph row (row 7), the one the morphingball pitch already played.
  - **One blow per press:** a held S no longer kicks again and again. A press made while he is busy waits 0.2s
    (`BlowBuffer`), so S or F still stands him up out of a crouch and strikes.
  - **Each blow lands once, on the frames its foot or fist is out** (`KickTip`, `PunchTip` in
    `UserControlledSprite.Blows.cs`). The reach runs from his middle to the tip and covers his height. Enemies,
    wood and creatures are each struck once per blow (`Player.Blows`). Before, a kick reached out from its first
    frame, and legacy enemies took it on every frame of contact.
  - **His body keeps its standing width through a kick or a punch**, and the art is placed by his middle
    (`KickMiddleX` 52, `PunchMiddleX` 37). The 110px kick cell had widened his body by 40px, and a blow to the left
    jumped the figure about 30px across the screen.
  - **The watcher can be hit.** A kick, a punch or a thrown stone makes him reel for 0.6s (TakeHit row), driven back
    from the side the blow came from, and leaves him facing that way and looking. If his light finds him there, he
    comes at him as before. `Hits` (default 3) blows put him down for 6s (OutOfBlood row), his lantern on the ground
    behind him. Then he gets up and his count starts again. `HurtSignal` fires on each blow. Proved by trace: kick
    then punch, 1 and 2 of 3; three punches, he goes down and is up six seconds later; a stone from 770px away,
    1 of 3, and the knock does not send him walking.
  - **Night, not a black ring.** Fabio, after the ring was taken out: "it'll be nice that there is certain darkness
    in that area, and the watchers light have effect, or when marti finds the farol, but the circle inside black was
    not cool." `Darks` came back as night (`Level.Night.cs`): a blue-black ink at the span's strength over the whole
    view, drawn into a target of its own. Lights are lifted out of it, each taking away its share of the night under
    it (`Unlight`). The lights are the watcher's cone and a 90px glow round his lamp, on the ground too when he is
    down, and once he has `lantern`, the farol: a 300px pool round Marti with no edge to it (`(1-d^2)^2`). Without
    the farol nothing opens round him; he is simply in the night.
  - **A span may have a top**, a fifth value `[from, to, strength, fall, top]`: its dark only under that world y,
    faded in over 120px above it. The hold is `[17760, 19840, 0.8, 240, 520]`, so its deeper dark stays under the
    deck and the sky over the ship keeps the town's 0.6. The coast road and town keep `[8600, 22400, 0.6, 1800]`.
  - **The frame target is `PreserveContents` now** (`VirtualScreen`): DesktopGL clears a `DiscardContents` target
    when it is bound again, which would wipe the chapter after the night pass.
  - Shot: the first watcher's street (his cone lights the street ahead of him), the deck with the farol, the hold
    without it, and a downed watcher with his lantern glowing on the ground.
- **The watcher has his own sheet, SS002KL (2026-10-28).** Fabio: "create a new spritesheet for the watcher with the
  frames from kunglao ... take only the ones the watcher needs, but plan and anticipate what other stuff that character
  can do, take hit, die, attack". Cut by `tools/sprites/kunglao.py` from the SNES MK3 rip, kept unchanged at
  `tools/sprites/sources/SNESMK3KungLao.png`, at the rip's own scale (about 96px standing); the watchers draw at
  `Scale` 1.3 in L1A and L25. Rows, 160px high, feet 10px over the bottom, his middle at the cell's centre:
  - **Played now:** Stand, Walk, Run (the chase), Punch (his blow when he catches him: it lands 0.15s in, if he is
    still within reach, so a blow of Marti's in that moment stops it), TakeHit (the reel), Fall (backwards, to lying),
    GetUp (the last 0.45s of his 6s down), and Dizzy: Fabio, "use the dizzy row after the second hit". The blow before
    the last (`Hits` - 1, the second of three) reels him as any other, then leaves him swaying where he stands for 2.5s,
    blind and deaf, open to the last blow. Left alone he comes to and his count stays. Traced both ways: dizzy at
    12028 and coming to; dizzy, then a third punch puts him down.
  - **Kick too** (Fabio: "use the kick row when he catches him too"): his catches go punch, kick, punch in turn; the
    kick lands 0.22s in, when the foot is out. Traced: punches, kicks, punches, each one hitting him.
  - **Marti's kick flings him** (Fabio: "use the knockback row when the kick hits him"): KnockBack, about 100px along
    the ground (`FlingSpeed` 520), on his back, up 2s later by GetUp; down for the full 6s if it was the last blow, and
    up dizzy if it was the one before. A punch or a stone still reels him. `Creature.Punched` tells a punch from a kick
    (to everything else it is a kick). Traced: kick, up; kick, up dizzy; kick, knocked down.
  - **Pushed, he blocks** (Fabio: "use the block row when he is pushed"): a crate or the sugar cart shoved into him
    carries him before it, arms up against it (Block), facing it and blind while braced; he is kept clear of its face,
    lantern and all, so it still hides what is behind it. A quarter second after it stops he stands clear and looks.
    He is no longer snapped back inside `MinX`/`MaxX` when he turns, which had pulled him 22px into the cart: pushed
    past the end of his beat, he turns and looks between the cart and the end. Traced: pushed at 14133, clear at 14272.
  - **Cut for later:** Dead (a collapse).
  - New `SpriteState`s: Punch, Block, Dizzy, GetUp, KnockBack. `SheetFigure` takes a sheet name, has a Run row and
    `Has`/`Done`; the companions still use SS001SZ. The lantern hangs from his front hand (18, 47 sheet px).
  - Placing: hips centred for upright rows, the standing foot for the punch and kick, the front of the feet for the
    falls, and the get-up nudged back so he rises where he lay. `--preview` draws every row on a ground line.
  - Kung Lao is Midway's character: one more entry for the asset audit (3.10).
- **L3 lowered past the creek (2026-10-26).** Fabio, on the stones at 25000: "high terrain that blind the depth".
  - `tools/shore/shore.pl`'s walk line past the creek is two low steps now, at most 96 over the beach (it climbed
    244 to 396), and comes down to 640 at the grove.
  - `tools/inland/lower.py` (new, the y twin of `shift.py`) moved everything from the grove (26429) on down 128,
    so the grove meets the beach's 640 and the hilltops crest near 424 instead of 296. That covers ground, drawings,
    creatures, triggers, checkpoints and PutBacks; it reports anything laid out over several lines that it could not
    move, and there was none.
  - Re-pressed: `PR052`, `PR053`, `PR056`/`PR057`, and the dunes tread, whose random draws followed the stones'.
    One drawing behind the path (`palm behind 12`) was sunk 97 so its foot stays hidden; `floats.py` is clean.
  - Proved: a run from 24700 over the stones and through the grove, and from 33000 to the end: the outcrop
    jumped, the noise, the gate, the dog, the house, "Dormimos por el suelo.", then L21. The 36 warnings are the
    same as before.
- **A ladder is climbed facing it**, his back to the view (`ClimbBack`, back parts by `tools/sprites/back_parts.py`): a climbable whose
  picture is named LADDER or RUNG, or with `Ladder: true`; vines, ropes and ratlines keep the profile climb.
- **Ship ladders are `PR194LADDER`**, one rung repeated: a climbable is drawn only as far down as it can be climbed
  (`ClimbableObject.Draw`, repeating the picture when longer), so a short ladder ends at a rung, not mid-leaf.
- **Proved again on the Verify build:** the derrick ride and the caption, the liana to the far bank, the arroyo crate
  out, the hold crate to the ladder, the cart hiding him while the watcher turns at it. `floats.py` is clean, and the
  only warning is the hold checkpoint under the deck, as before.

#### L1A's puzzles, and pages cut to one or two a chapter (2026-10-25, fourth pass)

**Fabio: "Iterate over L1a thinking this time more like trine 2's engine", and the diary pages felt
"like an old already burned out game experience... Let's just hide one by level or two."** The walk
below is unchanged in shape. Progress now comes from physical things combined, each with more than
one way through and none that can strand him.

- **The arroyo on the coast road (6960–7372).**
  - A cut 330px deep: past his ledge reach of about 300 (jump plus his height), so he cannot jump out
    of it alone.
  - The liana: a 200px rope from a ceiba bough (`PR192CEIBA`), pivot 7200,146. He catches it running
    with A held, works it with the arrows, and lets go with Space. Releases between 2.1 and 2.6
    seconds land on the far bank.
  - The crate in its floor: push it to either wall, stand on it, ledge-catch out. Both banks, so he
    can go back west.
  - The far bank (`PR193ARROYOBACK`, hatched, `Depth` 0.995) is behind the cut, and `Deeps` lets the
    view sink there. `inland.build` takes a `bottom` so L1A's ground runs to 980.
  - The rope moved past the arroyo, to the hut at 7600. It is only for the derrick now.
- **The cart in the second street (12800–14400).**
  - Only two doorways, at the ends. Between them is a sugar cart, `PR190CART`: pushable, `Weight`
    1.6, `Hides`, 180 tall.
  - Engine: `Level.Shaded` hides him from a lantern when a solid `Hides` object crosses the line from
    lantern to him. Doorways are recesses, not solids, and keep working as before.
  - Engine: a watcher turns at a pushed body in his way (`Watcher.Barred`), so the cart also
    shortens his beat.
  - Engine: his drawn cone stops at the cart (`Level.LightReach`), so the picture agrees with the
    rule.
- **The derrick (15560).**
  - The cargo board is now a pulley car against a ballast tub (`PR191TUB`, new `Ballast` 1.6).
  - Engine: it is braked until `RunsOn` fires (`crane.run`, E with the rope on the board's middle).
  - The stones outweigh the empty board but not a man on it, so he rises at about 40px/s.
  - The board sits flush in the quay. At 26px proud he stopped against its edge, and E from beside
    it sent the board up without him.
  - Six seconds after `crane.run` a rope ladder comes down the side (`ladder.down`, `HiddenUntil`),
    so stepping off early never strands him on the quay.
  - Every crate-ballast version was dropped: each could leave the tub loaded and the board up with
    him below.
- **The hold.**
  - The ladder stops 360 above the floor, out of his reach.
  - Two fruit crates in the dark; he pushes one against the stern bulkhead, under the ladder.
  - The shelf, the net and the Inagua crate are gone; so is the bridge crate.
  - The deck pieces start 6px under their canvas top (`PAD`): a walking line on the canvas edge lay
    outside the collision box, and crates fell through the hold floor.
- **The Brothers is back:** `PR124SCHOONER`, white sails over the beach off Montecristi, a depth
  prop, out of reach.
- **Pages: three in the game so far.**
  - L1A: `departure`, the roof crate at Mercier's.
  - L3: `boat-over`, under the turned boat; `noise`, the crate on the stack by the fence.
  - Cut from `Items.json` and the levels: sea-sang, inagua, maisi, last-out, wine, uphill, the-house,
    the-floor. The wine, uphill and house stacks, vines and crates went with them.
  - "Dormimos por el suelo." is now the caption on the house fade.
  - The cut lines are kept here for later chapters to place, one or two each.
- **Proved on the Verify build, both ways where there are two:**
  - Arroyo: no exit without the crate; out by the crate; across by the liana.
  - Cart: never seen with the cart between them in 40s; seen and caught on the same spot without it;
    he turns at it.
  - Derrick: braked without the rope; rides up with him; stranded and back aboard by the ladder.
  - Hold: no reach without a crate; up by the crate to the deck.
  - No new warnings, and `floats.py` is clean.
- **Not yet:** one unbroken run of the whole chapter with all four; Fabio playing the liana for feel.

#### L1A as one continuous scene (2026-10-25, third pass)

**Fabio: "Levels should be a single scene unless you beat it at the end. Follow Limbo approach."**
L1A had been four places joined by fades and teleports. It is one walk now, west to east, with
nothing cut out of it and free movement both ways. The only fade is the chapter's end.
`tools/l1a/l1a.py` builds it:

- **Montecristi (0–4800).**
  - Gómez's house, with the Manifesto on the porch table.
  - The five wait there until it is taken, and next appear at the *Nordstrand*'s davits.
  - The town.
- **The coast road west (4800–9600).**
  - "El mar cantaba", the easy first page, lies on the shore.
  - The rope is at a fisherman's hut.
  - Dusk comes on along the road: the dark span starts at 8600 with an 1800px fade-in. `Darks`
    takes a fourth value for that.
  - Some of his palms stand along the way.
- **Cabo Haitiano at night (9600–16000).**
  - The two watchers bite and knock him back; neither fades nor moves him.
  - Mercier's house has the jolongo, Lola, and the roof crate with the 9 April page.
  - The quay ends against the *Nordstrand*'s side.
- **The *Nordstrand* moored at the quay (16000–22400).**
  - With the rope, the derrick's board (E on it) lifts him to the deck. Stepping aboard shows
    "Nos embarcamos." as a caption, with no fade.
  - Then the lantern, the hatch, the dark hold with the compass, the cargo net and the shelf crate
    (the Inagua page), and the ladder up.
  - The bridge roof crate holds the Maisí page.
  - The five wait at the davits, and E there fades into "Bajan el bote." and the crossing.
- **Gran Inagua is no longer a place.** It was the sea leg, and lives on as the hold's diary page.
  - Removed: the schooner, the pier, the salt pans, the flamingos, the freighter, the Maisí light,
    and every sea and its walls.
  - 44 orphaned props were taken out of the sheet, the mgcb and the files.
  - The builder now replaces a sheet entry in place in the file's own layout, so no cut line goes
    stale.
- **Proved, all on the Verify build:**
  - One run from the start to the quay: the Manifesto, the beach page, the rope, both watchers
    biting, and the jolongo, with no move and no water.
  - The derrick aboard, with its caption.
  - The deck into the hold.
  - The hold out by its ladder.
  - The bridge crate.
  - The davits ending into L3 and the crossing.
  - No ground gaps, and no spawn inside a solid.

The fourth pass above changed its puzzles and pages. The two sections below record the earlier passes, kept for the reasons the shape changed.

#### L1A in full (2026-10-25)

**Four shores in one strip, with the sea between them.** Each passage by sea is a trigger with two
reactions: a fade with a line on the black, and a `PutBack` 1.5 seconds later, while it is black, to
the next shore. Rocks, a quay wall or a raised bow close every shore. It is generated whole by
`tools/l1a/art.py` (26 stand-in props, `PR122`–`PR147`) and `tools/l1a/l1a.py`:
- the ground of the three land shores, through `inland.build` (`PR150`–`PR185`)
- the *Nordstrand*'s deck pieces (`PR186`–`PR189`)
- the sheet and mgcb entries, and `L1A.json` itself

Rerun `l1a.py` after any change. It only adds sheet entries that are missing, so delete one first if
its cut line changes.

- **Montecristi, 1 April (0–6400).**
  - Gómez's house, with the Manifesto on the porch table (the item). The five wait there until it is
    taken, and are at the wharf when he gets there.
  - "El mar cantaba" lies on the beach: the first page, and the easy one.
  - The *Brothers* at the wharf. Its trigger fades to "Gran Inagua, abril de 1895".
- **Gran Inagua (7200–13600).**
  - The five are stranded on the beach, waiting for him.
  - The salt pans and the flamingos.
  - The rope is at the salt-raker's hut.
  - The derrick's cargo board runs only with the rope: E on the board publishes `crane.run`. The
    board is a moving platform going up and down to the *Nordstrand*'s deck. It turns back off a
    body standing under it, so it is the board that has to be stood on.
  - The wharf ends in a quay wall, raised in its own ground, too high to climb.
  - The deck trigger fades to "Cabo Haitiano, 6 de abril de 1895". The five go aboard (`Inside`).
- **Cabo Haitiano at night (15200–21600).** A dim dark span, at 0.55.
  - **Two watchers** (`Watcher.cs`):
    - Each walks his beat with a lantern and looks back at each end. His light is a soft cone.
    - If it finds him outside cover, it publishes `seen.first` or `seen.second`: a short fade, and
      he is put back at the start of that street.
    - Doorways and the barrels on the quay are cover (`Hides`). He is hidden while his middle is
      inside one.
    - Proved: standing in a doorway as the watcher passes he is never seen, and in the open he is.
  - **Mercier's house:**
    - The jolongo is at the door, and Lola is on the balcony.
    - A trellis climbs to the balcony, and a drainpipe from its west end to the roof.
    - The 9 April page is in a crate on the roof. Shoved off the east edge, it falls 471px.
  - The quay trigger fades to "Nos embarcamos."
- **The *Nordstrand*, 10 and 11 April (23200–29600).** Night at 0.6.
  - The lantern lies on deck before the hatch. Down the hatch is the hold, dark at 0.97 and wide
    enough to see in only with the lantern. The compass is down there.
  - A cargo net climbs to a shelf. The *Inagua* page is in a crate on the shelf.
  - A ladder climbs back to the deck. The hold's walls are the hull pieces, made deep enough to
    reach below its floor: a face wholly in the top half of a body counts as a lid, and he had run
    straight through it.
  - The bridge has a ladder to its roof, where the *Maisí* page is in a crate.
  - The five wait at the stern davits. E there gives "Bajan el bote." on the black, then
    `EndsChapter` into L3 and its crossing.
- **New engine pieces:**
  - **Reaction `PutBack: [x, y]`** puts him there at once (`Level.PutPlayer`).
  - **`Darks: [[x0, x1, strength]]`** were dark spans: a soft round hole around him, 120px wide, or
    330px with the lantern. Replaced on 2026-10-28 by night that lights open, see "Blows, and night with real lights".
  - **`Hides`** marks cover.
  - **`Watcher`.**
  - **`SheetFigure`** is the one-ink figure from his sheet, now shared by the companions and the
    watchers.
  - **The validator** knows a pickup's default `taken.<Id>` signal, without warning that nothing
    reads it.
- **Proved by trace and shot, in parts:**
  - Montecristi through to Inagua, with the five where they should be.
  - The derrick, from E on the board onto the deck and to Cabo Haitiano.
  - Both watchers, and cover.
  - The house from trellis to roof crate.
  - The hold from the hatch down and back up.
  - The bridge roof.
  - The davits through to the crossing and L3.
- **Fixed after Fabio played it (same day): he went left on arriving at Inagua and was stranded in
  the sea.**
  - **The cause:** the arrival point (7400) was inside the rocks closing the shore (7200–7447), so he
    was pushed out of them westward into the water. The arrival and the checkpoint are at 7520 now.
  - **The net:** every stretch of sea had a net, fading and putting him back on the nearer shore.
    Removed in the second pass below: Fabio wants no fades but the story's.
  - **The check that missed it:** the spawn check, `Level.CheckSpawnPoints`, looks at every
    `PutBack` now, not only the start and the checkpoints. It caught the first watcher's return point
    (moved to 16000), and an L3 checkpoint that the spacing pass had put inside the outcrop (now
    32960).
  - **The rule, per Fabio:** he moves freely in every direction. The only stops are ones that can be
- **Second pass after he played it (same day):**
  - **Bugs he found:**
    - The nets faded him back and forth across the sea.
    - The watchers looped: the second sent him back into its own light, and so it repeated forever.
    - Evenly spaced flamingos "look like a game from the 80s".
  - **His rule: fade only where the story changes place.** That means the three boardings and the
    end, which stand in for chapter changes. Never as a penalty, and never as a safety net.
  - **What changed:**
    - **No nets.** Every shore ends in something visible he cannot pass: the *Brothers*, solid at the
      Montecristi wharf with the boarding trigger just before it; the rocks at Inagua and Cabo
      Haitiano; the quay wall; a rock past the Cabo Haitiano quay's trigger; the ship's bow and
      stern. The water is seen and never reached.
    - **A watcher no longer fades or moves him.** He shouts, comes at him along his own street for
      three seconds, and on reaching him throws him back for 10 (`Damage`), as the farm dog does.
      The street goes on.
    - **The flamingos are gone**, and the salt pans and the doorways are unevenly spaced.
  - **Proved:**
    - The watchers' street walked straight through: seen, chased and caught twice, and never put
      anywhere.
    - Both west ends stop him at the rocks.
    - The wharf boards the *Brothers*.
    - No spawn is inside a solid.
    seen and that the place explains, like the end of a shore at the sea, or the bow and the stern.
- **Not yet:**
  - **A single run from the start to the davits by hand.** The five's last stations depend on
    signals a run from a mid-point skips.
  - **Its own backdrop.** Done 2026-11-04: `0010`, see *The chapters' own backdrops* in 3.4.
  - **Sounds.** The watchers and the derrick use legacy cues.

#### What the sources give for L1A (researched 2026-10-25)

Read from secondary sources quoting the diaries, because no full transcription of either diary
could be fetched. Check these against a printed edition (the *Obras completas*, 1964) before release.

- ***De Montecristi a Cabo Haitiano*** runs from 14 February to 8 April 1895. It covers his rides
  through the Dominican countryside (Santiago, "la ciudad vieja de 1507"), and on 4 March a launch
  from Cabo Haitiano to Montecristi in a storm, where at dawn "El mar cantaba". It also mentions
  Haitian vodou.
  ([Rialta, "La campaña del mar"](https://rialta.org/la-campana-del-mar/))
- **The Montecristi Manifesto** was signed there by Martí and Gómez on 25 March.
- **1 April:** the six leave Montecristi on the schooner *Brothers*
  ([EcuRed](https://www.ecured.cu/Desembarco_por_Playitas_de_Cajobabo)).
  - At Gran Inagua the crew will not go on. There are flamingos in the entry for 5 April.
  - The German fruit freighter *Nordstrand* carries them to Cabo Haitiano, on false passports:
    Francisco Torres for Martí, Marcos Rojas for Gómez.
  - Sources disagree on the schooner (*Brothers* or *Libertad*) and on the day of the transfer
    (the 4th or the 5th).
- **Cabo Haitiano, 6 to 9 April:** Martí stays at Millevoye Mercier's house
  ([josemarti.cu](https://www.josemarti.cu/marti-y-gomez-en-cabo-haitiano/)). On 9 April, the
  first entry of the second diary: *"Lola, jolongo, llorando en el balcón. Nos embarcamos."*
  ([El Fogonero](https://elfogonerovenegas.blogspot.com/2019/04/marti-fija-el-rumbo.html))
- **10 and 11 April:** *"Salimos del Cabo. Amanecemos en Inagua. Izan el bote. Salimos a las 11.
  Pasamos rozando a Maisí, y vemos la farola. Yo en el puente."*
  - The boat was bought at Inagua.
  - At 7:30 at night, in the storm, the *Nordstrand* stops and the boat is lowered.
  - Editions differ on the day the entry is dated (10 or 11), and between "puente" and
    "puño de proa", "Rumbamos mal" and "Rumbos equivocados", and "remo proa" and "remo de proa".
- **Dropped from the plan:** no source puts them across the border river on foot, so the cable
  ferry is out.

#### The crossing, a scene (2026-10-25)

**`Chapter.Opening` names a scene in `Content/Scenes/<name>.json`, played full screen before the
chapter's card.** It plays whenever the chapter is entered from its start: after the chapter before
it, on a new game, or from the chapters map. It never plays on a continue. The chapter is built
underneath it and held still (`Enabled` and `Visible` off, through `Game2x4.ShowLevel`), so its card
waits and its music has already started. Enter, Space or Escape skips the scene. L3 opens on
`Crossing`.

- **What a scene is:**
  - **The player**, `Services/Presentation/Scene.cs`: a timeline of `Beats`, each with `At`, plus
    any of `Caption` and `Seconds`, `Cue`, `Shake` and `Signal`.
  - **Over it:** a fade in and out, and the rain curtains built by the same
    `Build_Rain_ParticleEngine` a chapter uses.
  - **The picture** is code (`IScenePicture`) that answers the signals. `Picture: "Crossing"` is
    `CrossingPicture`.
- **The picture is the title print moving:**
  - L3's sky print, raised so its band of far coast sits high and the boat reads on papel.
  - A cut-paper cloud bank (`PR082`) with the rojo moon (`PR081`) coming down from under it on
    `moon.rises`.
  - The sea drawn by `WaterObject`'s own painter, as a window that moves with the boat
    (`SurfaceAt` is new). It is drawn last, so the hull's bottom and the oar blades sit in it.
  - The stony shore (`PR083`) slides in on `shore` and meets the bow.
- **The boat is a cut-out rig**, posed in code like the crab. Its parts are pressed in papel and
  drawn tinted negro, which is a Limbo silhouette without pressing a prop in negro.
  - **Parts:** the hull (`PR076`) pitches on the drawn swell between stern and bow. The rudder
    (`PR077`) comes off on `rudder.lost` and floats away astern.
  - **The six men**, as the diary has them:
    - Martí at the bow oar, Salas rowing, and Borrero and Gómez helping at the stern. Gómez is in a
      hat (`PR079`).
    - Guerra and Marcos del Rosario sit.
    - The oarsmen lean with the stroke, and an arm runs from each shoulder to the oar's handle
      (`PR080`).
  - All of it is a stand-in until Fabio draws the six.
- **The captions** are the 11 April entry: *Llueve grueso al arrancar*, *El timón se pierde* (with a
  thud and a shake), *Llevo el remo de proa*, *La luna asoma, roja, bajo una nube* and *Arribamos a
  una playa de piedras*. They use `Caption`, the chapter card's band set low; Milestone 3 reuses it.
  L3's card, *Salto. Dicha grande.*, finishes the passage. The wording is to be checked against a
  printed edition in the Milestone 5 research.
- **Testing:**
  - `--scene Crossing` plays the scene alone and quits when it ends.
  - A chapter opened with `--level` skips its own opening, so tests of L3 start in play; a chapter
    entered after it plays its opening.
  - The validator warns when `Opening` names a scene that has no file.
- **Proved:**
  - Shots at 4, 8, 18, 19 and 25 seconds.
  - `--level L1A` held Right walks into `embark`, then the whole scene, then L3's card (shot at 36s).
  - Enter at 13 seconds skips it.
  - Continue from an L3 save opens L3 with no scene.

### 3.4b The postponed verbs (2026-10-26)

After the five L1A/L3 milestones, Fabio picked the verbs that plan had postponed, in four milestones:

  1. **Crouch** (EN3, PZ6): down on his hands and feet, under low things and behind low cover. Done.
  2. **Throwing stones** (PZ7): a noise somewhere else, to draw the dog or a watcher off. Done.
  3. **Lying down** at the bohío (END1): *Dormimos por el suelo.* shown, not only read. Done.
  4. **Backtracking** (CO3): a finished chapter replayed from the map, the jolongo kept, for a missed page. Done.

#### Crouch (milestone 1)

- **The row:** SS001SZ row 20, `Crouch`, three 100px cells built by `tools/sprites/SheetSplice crouch` from
  the loose figure under Swim that goes down on all fours, turned to face right: bent over, on all fours,
  one leg stretched back. The hands keep one place in every cell (x 96), the feet the Push line (157).
  The loose frames moved 160px down; the tool writes only if every old pixel is still there.
- **The verb:** Down held on the ground. He shows the bent frame for 0.08s, then stays on all fours; the
  arrows crawl at 0.4 of a walk, rocking a leg back every 14px. Letting go stands him up.
- **Low is low:** `Sprite.Headroom` takes 77 rows off the top of the collider, so he is 69px tall and
  his feet do not move. Everything that reads `CollisionRectangle` sees it: walls, lids, the watchers.
- **No room, no standing:** he stands only where `Level.ClearanceAbove` gives back the 77px. Under a lid
  letting go of Down keeps him down, and Space does nothing.
- **Acting stands him up:** a jump, the kick or a throw stands him first, if there is room; under a lid
  none of them happens. Down + Space on a one-way ledge still drops through it.
- **Hiding is the light's own geometry, no new rule.** A watcher tests a point 20px under his head and
  his middle against the lantern, 70px over the watcher's feet. Behind a crate 90px tall, standing, the
  line to his head passes over it and he is seen; crouched, both lines go through it.
- **Not on** a rope, a vine, a ledge, in water, in a trap or with a crate in hand. A respawn or a put-back
  stands him whatever is over him.
- **The test bed** (L25) has both:
  - `low lid` at 3720, 95px over the ground, under a wall too tall to climb;
  - `bed watcher` on the boardwalk, 4350 to 4650, and `low cover`, a crate at 4750.
- **Proved by trace and shot:**
  - Standing, he stops at the wall and two jumps do not get him over. Down and Right crawls him through;
    let go under it at 4s and Space at 5s, he stays down, and stands at 4100 as his head clears.
  - Standing behind the crate at 4870 he is seen from 4520. Crouched there, 14 seconds and two passes of
    the watcher, never.
  - Down + Space on `branch a` drops through it.
- **The controls page** has the row, and closes its rows up as verbs are added.
- **Not yet in a chapter.** Where a crawl or a low cover goes in L1A or L3 is Fabio's call: the gate at
  35580 is his drawing with no gap under it.

#### Throwing stones (milestone 2)

- **One stone, in his hand.** A heap (`kind: "pickup"`, `Stone: true`, `Endless: true`) gives him one
  each time he stoops at it with an empty hand, and stays where it is. A thrown stone lies where it lands and is taken again
  by stooping over it. The stone is drawn in his fist (`BP005PEBBLE`); the heap is `BP006STONEPILE`, both
  ballpen drawings. A respawn leaves his hand empty. Single stones (`Stone` without `Endless`) work too,
  but a checkpoint remembers them as taken, so a puzzle should use a heap.
- **D throws.** Held, it winds up for up to 0.7s; let go, the stone leaves his hand at 38° forward, at
  450 to 1100 px/s, about 130 to 780px on the flat, with half his own run added. Only standing on
  something, and not with a crate, rope, vine, ledge or trap in hand. The legacy Morph row is an
  overhand throw and plays for it, holding him still for 0.33s.
- **The flight** (`Level.Stones.cs`): gravity 1500, the ground read past one-way ledges (`FloorBelow`),
  since a beam or a branch is too narrow to catch a stone. Walls turn it back, a crate top stops it, and
  a hard landing bounces once. At most 12 lie in a chapter; a respawn clears them.
- **The knock** is the stone's first contact. It plays `smw_thud` (legacy) and is `Level.Noise`, heard
  by every creature within 600px through `Creature.Hear`. A creature that stops a stone answers
  `Creature.Struck`:
  - **Land crabs** take fright from the knock and warn the others, as from him.
  - **The farm dog** wakes if asleep and runs barking to the knock, to the end of its chain, for 6s; it
    bites nothing while it does. Hit, it only barks the harder at him.
  - **A watcher** walks to the knock along his street, at 1.4 times his pace, and stands looking that
    way for 3s before taking up his beat. His light goes with him: a lure turns him, it does not blind him.
  - **The giant crab's** shell stops a stone, and that is all.
- **A trigger can want a stone:** `Requires: "Stone"`, in flight or lying in it. For a lantern knocked
  down or a bell rung from where he cannot go.
- **Placed:**
  - L3: `farm stones` on the yard's west rim at 37650, out of the dog's notice.
  - L1A (`l1a.py`): `stones at the edge of town` at 10950, out of the first watcher's light.
  - L25: `stone heap` at 4225 by the watcher, and `bed.target` (`Requires: "Stone"`) at 4900, which
    plays a cue.
- **Proved by trace:**
  - L3, on a copy with the rail lifted: with a stone thrown into the yard, the dog barks at it and he
    runs through without a bite; the same run without a throw, it snaps at him twice.
  - L25: the watcher, left alone, sees him at the heap at about 5.7s. With a stone thrown past him at 2s,
    he hears it, goes to look, and sees him at about 8.7s.
  - L25: a stone thrown into `bed.target` fires it; walking through it does not.
  - Shots: the stone in his fist, and the Morph throw with the stone in the air.
- **Found, then changed the next day (see below): the yard rail took him without a jump.** Walking down into the farm's yard,
  the ledge catch takes `the yard rail` (a one-way top 80px over the rim) and he goes over the dog on
  it, so the yard is never entered. `NoLedgeCatch` kept that from happening until it was removed today.
  Crouching gets him under the rail (crouched, the rail is above his reach), but he stands again on the
  slope and is caught. Fabio's call: the rail higher, a gap at the slope, or accept the high way as
  the easy one.

#### Lying down (milestone 3)

- **The row:** SS001SZ row 21, `LieDown`, three 160px cells by `tools/sprites/SheetSplice lie`: the loose
  kneeling figure, Crouch frame 2 on its hands, and Walk frame 7 turned onto its back with a knee up,
  head where his hands went down. Not looping. The loose frames moved another 160px down; the tool
  writes only if every old pixel is still there.
- **A reaction's `LieDown: true`** lays him down where he stands: 0.4s a frame to the floor, then held.
  Nothing he presses gets him up, and he can't kick, throw or fire; a respawn or the next chapter does.
  His collider is the crouched one while he lies.
- **L3's ending:** E at the bohío publishes `house.enter`. He lies down at once, the fade starts 1.2s
  later (2s to negro, held 5s, *Dormimos por el suelo.*), and `EndsChapter` follows at 7.7s.
- **Proved by trace and shot:** `house.enter`, then `player lies down`, the caption, and the three
  frames: on his hands at 0.45s, on his back at 1.2s, and under the fade at 2.6s.
- **Noticed:** the `house.enter` volume (38890–39000) stands left of the door drawn on `PR102BOHIO`
  (about 39060), so he lies against the wall, not at the door. Left as it was.

#### Backtracking for missed pages (milestone 4)

- **Found first: a chapter played from the map emptied the jolongo.** `StartChapter` reset the whole run,
  items and pages with it, and the save written as the chapter opened kept the empty bag. Going back for
  one page cost every other one.
- **Now a chapter chosen on the map brings the bag:** the run is reset (life, ammo, signals) and
  then the items and pages are read back from the save. A new game still starts empty.
- **A page already found is not in the world.** A `pickup` whose `Page` is in the jolongo is not built
  (traced as `already taken`), wherever it lies: in the open, out of a crate, out of the boat. A death
  after taking one no longer brings it back either. Items keep their pickups as before, because a
  `WaitFor` may be listening for one (the five wait on `taken.the manifesto`).
- **The map card** shows `PAGES n / N` under the status of a reached chapter: pages of that chapter in
  `Content/Items.json`, and how many of them the save has.
- **Proved** from a seeded save (L1A and L3 finished, L21 reached, the full bag, `departure` and
  `boat-over` found): the 1B card reads `PAGES 1 / 2`. Enter plays it, the crossing is skipped, the boat
  is turned over and no page comes out of it. The save written as L3 opens still has all seven items
  and both pages.
- **A pocket that only a later item opens: built 2026-10-27**, see "The boulder on Montecristi's beach" below.

#### The verbs drawn out longer (2026-10-27)

Fabio, after playing them: "make those animations a bit longer, closer to real movements, at least 7
different frames for each". `tools/sprites/SheetSplice verbs` redraws rows 20 and 21 and opens 22 and 23,
all from the sheet's own pixels (cut, flipped, turned about a joint, never painted). The first `crouch` and
`lie` commands stay as the record of the first rows. Every other pixel is checked kept; the loose frames
are 320px lower.

| Row | State | Frames | Made of |
|---|---|---|---|
| 20 | `Crouch` | 7, 110px | The old kneeling gesture's stance and drop to one knee, kneeling, the kneel's torso leaning 22° and 45° from the hip to put the hands down, the loose figure's hand down, all fours |
| 21 | `LieDown` | 7, 135px | The old kneeling gesture down to one knee and kneeling, then Walk frame 7 sitting with its legs out and lying back about the hip by 30°, 60° and flat, and settled on Walk frame 3 with both legs down |
| 22 | `Crawl` | 8, 110px | Hands and knees: all fours, the near leg turned out about the hip by degrees, stretched (the loose lunge), and drawn in again; the hands never move |
| 23 | `Throw` | 8, 110px | Stance, arms up before him, the wind-up overhead (five rows out of the raised arms to fit the row), the arm coming over, the release (Morph frame 3), follow-through, bent over, recovering |

- **Crouch:** Down plays the seven frames down at 0.055s each, and he can't crawl until he is there.
  Moving then plays the Crawl row by the ground covered (6px a frame); still, he holds all fours, which is
  also Crawl frame 1. Letting go plays the way down backwards at 0.04s a frame while he stays put;
  standing up to jump, kick or throw is at once.
- **Throw:** D held raises the arm and holds the wind-up, the stone in his fist; let go plays the rest at
  0.06s a frame and the stone leaves his fist on the release frame. He stands his ground throughout and
  can take no stone until the throw is over. The Morph row is the legacy firing's again.
- **LieDown:** 0.22s a frame, about 1.5s to lie flat. The bohío's fade now starts at 1.8s and the chapter
  ends at 8.3s.
- **Placed** by one column per row: his middle (Crouch, 48), the hip (LieDown, 62), his feet (Throw, 41),
  and the hands for the crawl (107), held 33px ahead of his middle as all fours holds them.
- **Proved by shots** across every frame of each, in the game, and the earlier traces rerun: the crawl
  under L25's lid (up at 4100), unseen behind the low crate for 14s, Down + Space through a branch, and a
  throw that the watcher hears.

#### Frames from the original MK3 sheet (2026-10-27)

Fabio showed the SNES MK3 Sub-Zero rip (`E:\DVLPMNT\PEYOTE MARE'S NEST IN GUANABO\temp images\SNES MK3`).
That sheet is the same sprites at 95px, smaller than SS001SZ's 128px, so its frames could only be used
resized. `E:\DVLPMNT\XNA\MK3_SubZero.gif` has them at SS001SZ's own scale, pixel for pixel (its first
walk frame matches exactly), in labelled sections, and is where SS001SZ came from.

- **Checked every section** against the new verbs. Most of what suits a side view is already in
  SS001SZ: the loose frames are its Sweep and Throw. Crouch Kick, Ducking and Crouch Blocking face the
  camera. **New and used:** the end of Falling, reclining and lying flat on his back with his arms at his
  sides.
- **LieDown** is now: to one knee, kneeling, sitting, lying back 30°, then Falling's last three frames
  (reclining, flat, settled), placed by his feet. `tools/sprites/sources/MK3Falling.png` is those frames
  cut unchanged from the GIF (x 345, y 3880, 400 by 80) with the orange made clear, saved as stored
  RGBA so SheetSplice can read it. `verbs` takes it as its third argument.
- **More stones:** heaps in the street below Gómez's house (L1A, 900, from `l1a.py`), before the boat
  where L3 starts (900), and on the crab beach (20300), besides the farm and the edge of Cabo Haitiano.
  Each traced: taken, thrown, heard. A heap is pen on papel and reads quietly on the papel beach.
- **The controls page** now lists crouch, crawl, drop through a ledge, picking up a stone, the throw,
  and E as lever, gate and door: 21 rows.
- **Picked up by stooping (same day, Fabio: a second rock was in his hand the moment he threw).**
  Standing on a heap after a throw put the next stone straight in his fist. A stone, from a heap or
  lying where one landed, is now taken only while he is down with his hand on the ground (Crouch frame 6,
  `ReachingDown`): one stoop, one stone. Proved: standing on L25's heap gives none; down, throw, up, and
  down again gives exactly one each time. The controls row reads ARROW DOWN AT STONES.
- **The heap and the pebble are on turquesa paper**, as the stone beach's boulders were; on papel they
  were lost on the beach. Shot on the beach and on the farm's ocre earth.

#### D picks up, grey stones, and the dog's yard (2026-10-27)

Fabio: pick up with D alone, "not two keys"; the double stone was the loop being too fast; the rocks
grey; and the throw used on the farm dog.

- **D does both.** Empty-handed within 16px of a heap or a stone lying where it landed, D pressed or held
  stoops for one: the Crouch row down to the hand on the ground and back (0.04s a frame, about half a
  second, standing still), the stone taken at the bottom. The throw then wants D let go and pressed again.
  After a stone is taken or thrown there is a 0.5s rest before another can be. Crouching no longer
  picks up. Proved on L25's heap: D held two seconds takes one stone and throws none; pick, throw, pick,
  throw takes and throws one each time; eight taps in under a second take one.
- **Grey:** the heap and the pebble are on `gris` (184, 180, 172), a paper added to `tools/ballpen/pen.py`
  for stone, outside the silkscreen set.
- **The farm dog's yard is the stone's puzzle.** `the yard rail` (`PR113RAILTOP`) is scenery now, not a
  one-way ledge: walking down into the yard, the ledge catch took it and he went over the dog without
  trying. The way is through the yard: take a stone on the west rim (37650, outside the dog's notice),
  throw it to the far side, and cross while it barks there for 6s; or cross without and be bitten.
  Proved: with a stone thrown to 38529 he runs through with no bite; without, two bites. Putting the rail
  back as a deliberate jump is one line (`"OneWay": true`), the top raised out of reach from the slope.

#### The yard rail as a jump (2026-10-27)

Fabio picked the rail back as a deliberate jump, so the dog's yard has two ways: the stone, and the high way.

- **The fence stands on the yard's sunk floor now**, 38070–38390, not rim to rim. `PR101RAIL` is 320 by 210, its
  middle rail broken short of each post so the bays are open (a closed panel fills with paper), and `PR113RAILTOP`
  is a one-way ledge again with its top at 330.
- **Out of a walking catch:** the catch takes any top from his feet to 10px over his head (156px). The rail's ends
  stand over the floor, 175 over the ground where he reaches them on either slope, so walking down into the yard
  never takes it. 94 over the west rim, it takes a running jump from the rim's last stretch.
- **Proved by trace:** walking in, no catch and four bites. Running (Shift) with the jump 0.45–0.7s after 37650,
  he lands on the rail, crosses and drops on the far slope with no bite; at 0.35 or 0.8 he falls into the yard,
  and a walking jump falls short. The stone way unchanged: thrown to 38644, no bite. Shot standing on it.

#### The boulder on Montecristi's beach — a page a later item opens (2026-10-27)

Fabio's pick for L1A's second page. The oar's catalogue line was already *Sirve de palanca, en tierra.*

- **On the beach below the town (4300)** lies a boulder (`BP007BOULDER`, ballpen on `gris`), on the walk east: he
  stops at it and climbs it by the ledge catch. E there (`boulder.pried`, `RequiresItem: oar`) pries it over: a
  `Vanish` swap to `BP008BOULDERROLLED` at 4420, a thud and a shake, and the page `sea-sang` (*El mar cantaba.*,
  marzo de 1895, `Verify`) lies in the sand where it stood.
- **The oar leans on the fisherman's hut** on the coast road (`the oar`, `BP014OAR`, 7630, beside the rope), taken by
  walking past it. Fabio, 2026-10-28: not the map ("I don't like the idea of having to go back in the map much"),
  but "I like to go back in same level". So the boulder stays at 4300, before it, and the page is a walk back west
  over the arroyo (crate to the west wall, ledge catch; proved by trace). It is the oar he rows with in the
  crossing, which still grants it in case he walked past the hut without it.
- **It rolls away from him (2026-10-28).** Coming back from the east he pried it from its east side, where E did
  nothing, and once widened it rolled onto him. Now a trigger on each side (`boulder.rolls.east` from the west side,
  `boulder.rolls.west` from the east, both `Until: boulder.pried`) shows the rolled rock on the far side (4420 or
  4100), and each publishes `boulder.pried`, which breaks the standing rock and reveals the page. Proved from both
  sides: he takes the page, and nothing lands on him.
- **Both rocks are `sloped`**, traced to the dome, so he stands on the stone and not on its box. That showed a
  bug: **a hidden or broken sloped piece still collided** (`SlopedObject.HandleCollisions` never asked `IsSolid`;
  the ground queries did). Walking west, the not-yet-revealed rolled rock stopped him at 4668. Fixed in one line.
- **Generated:** `tools/l1a/l1a.py` has the rocks, the page, the trigger and the reaction, and `L1A.json` was
  given the same lines by hand rather than rerunning the whole build.
- **Proved:** from a seeded save (L1A finished, the full bag), title → CHAPTERS → 1A: E pries it, the page is
  revealed and taken (`page: sea-sang`), and he jumps the rolled rock and walks on. `--level L1A` without the oar:
  E does nothing, he stops at the rock and jumps it both ways. Shots before and after. No new warnings.
- **Pages now:** L1A `sea-sang` and `departure`; L3 `boat-over` and `noise`.

#### L1A's buildings in pen, and Cabo Haitiano's churches (2026-10-28)

Fabio asked for the ballpen tool to draw more like his flower sheet (`Document_2026-10-24_232928.jpg`):
"pipes with lines, the shades and shadows", applied to the bohío and L1A's houses, and the houses where the
lantern watchers walk made into old colonial churches. The new marks and building ops are in the ballpen skill.
- **Drawn by `tools/ballpen/buildings.py`** into `art/ballpen/`: `BP015CHURCH` and `BP016CHAPEL` replace
  PR133/PR134 on the watchers' streets (9700-13800), alternating as before, placed by their own heights (620, 480).
  `BP017HOUSEMERCIER` replaces PR133 for Mercier's house at its size, the balcony and roof ledges unchanged;
  the drainpipe climbable shows `BP022DRAINPIPE`, a grooved pipe, instead of the vine. `BP018DOORWAY` for the
  cover doorways, `BP019HOUSEMC` for Gómez's house and its two neighbours, `BP020HUT` for the fisherman's hut.
- **L3's bohío is `BP021BOHIO`.** Its door is now drawn at 38902-38956, inside `house.enter` (38890-39000),
  which used to stand left of the door. Proved: E at 38900 publishes `house.enter` and he lies down in the doorway.
- `l1a.py` names the new textures; `L1A.json` and `L3.json` were given the same by hand.
- **Shot** at Gómez's house, the hut, the first street, Mercier's house and the bohío. The PR textures are left
  in the content build, unused by these levels.

#### In the hand: carries (2026-11-12)

Fabio: the torch "looks like some sticker attached to the animated sprite"; new rows for holding, things
held low, high, in front, wherever applies; built on the Sub-Zero sheet for now.

- **A carry is a set of rows, not a state.** A row in `SS001SZ.anim.json` may name a `Carry`; while he
  holds a thing whose `Held` entry in `Items.json` names the same `Carry`, Stand, Walk, Run and Jump play
  that row instead of the plain one (`RowFor(state, carry)`), from the frame the plain row had reached.
  A state with no row for the carry keeps its plain row. Stowed (ledge, rope, crate, water) is no carry.
- **Three carries.** Absent (`Low`): in the fist as the plain rows have it, the stone and the orange.
  `High`: the fist raised ahead, the torch lit or not, rows 24 to 27. `Arms`: hugged to his belly under
  both forearms, the armful of leaves, rows 28 to 31.
- **Each frame says where the hand is.** `Grip` is [x, y] a frame, in the cell; the thing is drawn there by
  its own `Grip` point (absent: its middle, seven tenths down), flipped with him. `Over` is [y, size]: a
  strip of square cells in the sheet, the fist or forearms alone about the grip, drawn over the thing, so
  his fingers close on it. Rows without `Grip` (crouch, crawl, blows) place it as before.
- **The rows are built by `tools/sprites/SheetSplice hold`** from the sheet's own pixels: each frame keeps
  its legs and takes a holding body cut under the belt (Walk frame 0 with the forearm lifted 80 degrees
  about the elbow for High, as it is for Arms; Run frames 0 and 5 for High, 3 and 8 for Arms). It finds
  the fist in the plain rows and writes every `Grip` and `Over` into the table. The sheet is now 6756px.
- **Seen in the game:** L4, leaves to the fire, the torch lit, walked, run and jumped; L1, a stone taken,
  walked, run, thrown. Not play-tested by Fabio.
- **Open:** the real figure needs these rows drawn (and a carry held back or over the shoulder, if wanted,
  is one more set of rows and a `Carry` name); crouch, crawl and the blows have no hand points yet.

### 3.4c L3 deeper — four milestones (planned 2026-10-29)

Fabio, 2026-10-29, with four shots in `Rotonda2x4/Temp Images/game refs/new`: a log puzzle like Limbo's, in heavy
ballpoint; a scene of big trees in front of, on and behind his line, the way Gris has it; a Trine 2 scene where many
things move at once, with water falling far back and distance in depth; and water that looks like Trine 2's. All of it
stays in L3.

**What each shot shows, and what we take from it:**

- **`limbo.jpg`:** one heavy black log at the edge of still grey water, the boy pushing it from behind. Mist, one
  white light top left, a vignette closing the frame, the log's splintered end and its reflection, a few flies.
  *Take:* the shove as slow heavy effort (the Strain row), the mass in silhouette, the mist, and nothing else on screen.
- **`gris.jpg`:** trunks at six or more depths, each depth one flat tone, paler with distance. The nearest two are
  almost black and cross the frame top to bottom. Rounded boulders stand as silhouettes, thin branch lines run far
  back, and small things grow along the line. The near hill is hatched, which is exactly ballpen.
  *Take:* depth by tone alone, trunks taller than the view, and hatching only on what is nearest.
- **`trine2.jpg`:** every depth has something moving: a sunbeam with motes, hanging vines, a waterfall behind a wheel,
  shapes in the far haze, leaves in front. *Take:* no depth band is ever still, and the water falls far back with light
  through it.
- **`trine2 water.jpg`:** the water is a lit plane, not a line. Its top face has depth (the far edge sits higher), it
  reflects the wall behind, you see into it, white foam lanes move on it, and a body going in throws spray and white
  water. *Take:* all of it, in the paper look.

| # | Milestone | Where (recommended) | Size | State |
|---|---|---|---|---|
| 1 | **Water, the Trine way** | Engine. A new pool in L25 first, then the scenes of 2 and 4 | large code | built 2026-10-29, trace- and shot-verified, not play-tested |
| 2 | **The log at the river** (Limbo) | L1A: the Yaque's mouth, a new stretch of about 2400px between Montecristi (ends 4800) and the coast road | medium code, heavy art | built 2026-10-29, trace- and shot-verified, not play-tested |
| 3 | **El palmar** (Gris) | L3: a new stretch between the grove's end and the hollow, 29629–36029 (6400px, doubled at his ask) | small code, large art | built 2026-10-29, trace- and shot-verified, not play-tested |
| 4 | **La cañada** (Trine 2) | L3: a new stretch between the dry ground and the hillside, 39229–44029 (4800px) | large, code and art | built 2026-10-29, trace- and shot-verified, not play-tested |

**Order:** 1 first, because 2 and 4 stand in its water. 3 has no water in it, so it can go at any point. Each milestone
ends with something he can walk through in a chapter, and each is verified by trace, by shots, and by a moving strip (see
1) before it is called done. Stretches go in with `tools/inland/shift.py` in L3 and through the layout in
`tools/l1a/l1a.py` in L1A, then `floats.py`, `CheckGroundCoverage` and `CheckSpawnPoints` run.

#### Milestone 1 — Water, the Trine way

**Today:** `WaterObject` draws opaque turquesa columns with a papel crest, three deeper bands and drifting marks. That
look was chosen while the quantise was the look (see "The water, made to look like water"). Two things have changed
since. *Paper alone* is the shipping look, and under it a gradient survives. And Fabio wants light to read as regular
light. So the old argument against a shader no longer holds. It still holds under the two press settings, where this
water is quantised like everything else.

- **A look per volume:** a new `"Look": "Clear"` beside today's `"Print"`. The crossing keeps Print until Fabio picks.
- **Drawn over what is behind it.** Once the world behind the water is drawn, the part of the frame under the water
  is copied to a scratch target. The water quad is then drawn with `Content/Effects/Water.fx`, at `ps_3_0` and through
  MojoShader like `Silkscreen.fx`. The shader does five things:
  - **Refraction:** the copy is sampled through two scrolling ripple fields, and the offset grows with depth.
  - **Absorption:** the tint runs from `Shallow` at the top to `Deep` further down, and the water gets more opaque as
    it deepens (`Clarity`). The bed, and anything standing or floating in it, shows through.
  - **The face:** a band `Face` px tall (default 24) above the line he wades or floats at. It is the plane seen from a
    little above, with the bank and wall behind it reflected in, squeezed and broken by the ripples. It is the tread
    rule of P4 applied to water.
  - **The crest:** one soft bright line where the face meets the front. Where a `Chapter.Light` shaft crosses it, it
    catches the light by adding to it.
  - **Foam:** cell noise scrolled with `Current`, kept to lanes (`FoamLanes`), to the banks, to where something
    breaks the surface, and to the foot of a fall.
  - The ripple and noise textures are made in code at load, as `LightPlate`'s beam is. None of it is drawn art.
- **The surface answers bodies.** The crest becomes a row of springs, one per 6px `Step` column. A body that goes in,
  comes out or moves through pushes the columns under it. The waves run out both ways and die away, and anything
  floating rides them.
- **Splashes** are bursts on the existing emitters, from a new `Splash` shape:
  - **Going in:** sized by the speed of entry. A crown of papel spray, white water on the surface for about 0.6s, and
    rings.
  - **Wading:** a small wake at his shins with each step.
  - **Walking out:** he drips for a second.
- **Wading, not swimming.** A volume with `"Wade": true` is shallow, up to his waist at most. He walks on its bed,
  slowed as by mud (`Slows`), with the wake and a sound. Deep water keeps the float engine, and no level gives it a
  swim row (see the questions).
- **The waterfall, `kind: "falls"`:**
  - **The fall:** a vertical strip of the same shader, flowing down. Streaks stretch along the fall and speed up near
    the bottom. Foam lies along the lip.
  - **The foot:** a white churn that pushes the pool's columns and feeds its foam lanes, with mist rising from it (a
    slow papel Smoke emitter) and spray.
  - **Depth:** a fall takes `Depth` like any depth prop. A far one is hazed and slides slower. A near one can stand in
    front of him, with `FadesOverPlayer`.
  - **The roar** is a loop whose volume follows the distance. `tools/audio/` makes it from shaped noise, as it made
    `Hiss`, so it carries no licence.
- **Far water (later, optional):** the same shader as a depth band with no bodies in it. That is how Montecristi's and
  La Playita's painted sea could come alive.
- **Tooling:**
  - **A moving strip:** `--shots 30 --shot-step 0.1` saves a run of frames from `--shot-at`, and a new
    `tools/shots/strip.py` turns them into a GIF. Motion is the one thing a still cannot show, and it should be judged
    before he plays.
  - **Frame time:** `--trace` writes frame ms every 20 frames. This milestone and the fourth are the heaviest drawing
    in the game.
- **Verify:**
  - **The test pool:** a new one in L25, with a bed, a fall and a crate.
  - **Shots:** before and after, at the same spot.
  - **A strip of a body landing in it:** spray, rings, and the wave reaching the bank.
  - **Floating:** the crate bobs on the columns.
  - **Frame time:** traced with two volumes and a fall on screen.

**Built 2026-10-29, trace- and shot-verified, not play-tested.** What it came to:

- **The pass:** `Content/Effects/Water.fx` (in the mgcb) and `WorldObjects/WaterLook.cs`, loaded once as
  `Game2x4.Water`. `Level.DrawClearWater` runs right after the world batch.
  - It copies the frame target to a scratch target, since the frame cannot be read while it is being drawn into.
  - It draws each clear volume as one strip per 6px column, over that copy.
  - **The vertex colour carries each column's screen surface** (16 bits, offset by 1024) and how stirred it is,
    so the shader knows the local surface without a second texture.
  - **Whatever stands in the water is seen through it:** him wading, the crate's underside, the boat's hull.
  - If the effect fails to load, clear water falls back to the print look.
- **`"Look": "Clear"`** on a `water` volume. Optional fields, with these defaults:
  - `Hue` (2026-12-14): `Blue` (the default) or `Green`, seen through like Ocarina of Time's remade rivers, red lost first with depth; `Mud`, the murky body. Each gives its own `Shallow`, `Deep` and `SeeDepth` (Blue 230, Green 190, Mud 40), which a volume's own fields still override; blue and green volumes carry none.
  - `Face` 26, `Reflect` 0.6, `Foam` 0.6.
  - `Swell` 2 (a breath; the springs do the rest).
- **What the shader does:**
  - refraction through two scrolling ripple fields;
  - absorption to `Deep`, with the body shaded by the ripples and slow rays of light through it;
  - the face: the bank mirrored, squeezed 2.4 times and broken by the ripples, with sheen streaks and glints on it
    and a darker near edge;
  - caustics, stronger where the chapter has `Light`;
  - foam: drifting lanes on the face, along both banks, and wherever the columns were stirred;
  - a bright crest, frothier where stirred.
  - Every texture it uses is made in code: ripples, foam lace, caustic web, streaks, a soft dot and a soft bar.
- **The surface** (`WaterObject.Clear.cs`) is one spring per column, with tension, damping and two spreading passes,
  stepped at 60 Hz.
  - **What moves it:** `Level.WaterBodies` lists him, every pushable and every stone near the water.
  - **Going in faster than 60px/s splashes:** the columns are pushed down, papel spray flies, white water puffs
    up and mist rises, all sized by the speed. The trace writes `splashed into the water at x, speed`.
  - **Moving through the surface** pushes a wave ahead of him and throws a small wake.
  - **Walking out**, he drips for 1.2s.
  - **Spray lands back on the moving surface** and dimples it.
  - **Rain lands on it:** `Chapter.Rain`, or `Rain` on the volume where there is no chapter.
  - **A volume that moves** (the crossing's window of sea) carries its columns along by whole steps, so a ripple
    stays where it was made.
- **Wading:** `"Wade": true` volumes are walked, not swum.
  - He keeps his feet, and is slowed to `Slows`, or 0.55 by default. `UserControlledSprite.WadingIn` names the water.
  - `InWater` now means water deep enough to float in.
  - The ground under a wade is ordinary terrain.
  - He casts no contact shadow while afloat.
- **`kind: "falls"`** (`FallsObject`, `Intent: "Falls"`): `Position`, `Size`, `Depth`, `Flow` (620), and `Front`.
  - **How it is drawn:** a soft-edged sheet with a paler core, three sheets of streaks at their own rates, a bright
    lip, white churn at its foot, and rising mist.
  - **Its depth:** placed and hazed as a depth prop. Behind, it draws among the behind props; on the line, at 0.132;
    with `Front`, in the near-lip pass, over him.
  - **A fall on the line pours into the water under its foot** (`TieFalls`): it pounds and stirs the columns, and
    throws spray and white water.
  - **The validator** takes a fall without a texture or a scale, but not without a `Size`.
- **The roar:** `Audio/Roar.wav` is made by `tools/audio/roar.py` from shaped noise, so it carries no licence. It is a
  6s seamless loop.
  - `AudioManager.Loop` plays it, with volume and pan following the nearest fall.
  - **Not heard yet:** this build has all sound off (`PlayBackgroundMusic = false`). The trace writes `the roar of
    the falls cannot play` once.
- **The crossing takes the new water** (answer 5): a night sea, with rain on it. The boat and the six are mirrored in
  its face, and the hull and oar blades show through it.
- **Tooling:**
  - `--shots N --shot-step s` saves a numbered strip from `--shot-at`.
  - `tools/shots/strip.py <shot> [--crop x,y,w,h] [--scale] [--step]` makes it a GIF.
  - `--trace` writes `frames Xms apart (worst), drawing Yms` every 60 frames.
- **The L25 pool**, 5160–7150, replaces the old end of the test bed (`sandbox.end` moved to 7080):
  - a west bank of crates;
  - `the shallows` (wading, 5679–6000);
  - `the pool` (clear, with a bed, 6000–6600) with `pool crate` afloat;
  - `pool fall` pouring into it, `far fall` at 0.7, and `bank fall` (`Front`) over the west bank;
  - a ceiba, a palm and a rock behind, for the face to mirror.
- **Proved:**
  - **Walking in from 5550:** he splashes into the shallows at 420px/s and wades at 93px/s against 169 dry. He enters
    the pool at 5993 and floats.
  - **A running jump in:** splashes at 540px/s, and the strip shows the crown, the white water and the rings.
  - **The crate** splashes and floats. **The falls** pound and stir the pool, and he is veiled behind the front fall.
  - **Frame time** with the pool and three falls on screen: 16.7ms apart, 0.6ms drawing.
  - **Nothing old broke:** L21's print water is unchanged, L3's opening runs, and the crossing plays to its end.
    L25's only warning is the old `seen.bed`.
  - The strips and shots are kept in `PMGuanabo2x4/bin/Verify/shots/`.
- **Not judged in play:** the motion. The look will be tuned in place in milestones 2 and 4, where real art stands
  round the water. Deep water still floats him with the Swim row; the drift back to the shallows (answer 3) comes
  with milestone 2.

#### Milestone 2 — The log at the river (Limbo)

**Where:** Montecristi lies at the mouth of the Yaque del Norte (*Verify* against a map of 1895). `l1a.py` lays out a new
stretch of about 2400px between the town and the coast road, and moves everything east of it.

- **The mood:** grey morning mist over still water. A new chapter field, **`Moods`**, works like `Darks`:
  `[from, to, fall, saturation, mist, vignette]`, faded in and out over `fall` so the walk into it never cuts.
  - **Grey:** the post pass takes saturation down toward grey and the vignette up.
  - **Mist:** a mist colour lies low over the far layers.
  - **The light:** one soft shaft top left, held open.
  - **Flies:** a few specks drift (a `Swarm` with `Harmless`).
  - Milestones 3 and 4 reuse `Moods`.
- **The log:**
  - **The drawing:** `BP0xxLOG`, about 380 by 90, in heavy ballpoint. The skill now keeps pressure low, so heavy is a
    deliberate new setting in `tools/ballpen` (`"Weight": "heavy"`). It lays crosshatch in four passes to near solid
    and leaves the bark ridges as thin lit stripes. The log has a broken, splintered end and a stub of a branch.
    Pure pen with no paper fill, so it reads as a Limbo silhouette that is still drawn.
  - **The body:** a `pushable` with `Floats` and `Weight` about 2.5, so he strains at it on the bank. Its top is traced,
    so he stands on the bark.
  - **No rowing:** a new `"Steers": false`. Anyone on it is carried and never drives it. It is a log, not a boat.
- **The water:** `Look: Clear`, still, about 360 wide and deep. A running jump covers about 280, so he cannot jump it.
  - **The near bank** shelves down to it, and the log lies above it on a short slope, so it slides in by itself once
    its middle passes the lip.
  - **The far bank** is a cut bank 150 over the water. That is out of a floater's `HaulReach`, but in reach of a jump
    and the ledge catch from the log's top.
- **Ways across, the Trine way.** At least two ways, each working back west as well:
  1. **The bridge:** push the log in. It floats out and stops against the snag, a drowned trunk in the channel, and
     lies across most of the gap. He walks it as it sinks a little under him, then jumps to the far bank.
  2. **Overhead:** the mangrove (*mangle rojo*, as at Montecristi's shore, *Verify*). Its roots arch over the
     channel and make a harder way across: a `Wide` climbable he reaches by a timed jump.
- **No strand:** a fall into the channel must leave a way on, proved by trace. Which way that is depends on Fabio's
  answer to question 3. Every bad order is run as well: the log pushed in before he is ready, and him on the far bank
  without the log.
- **Verify:**
  - **Traces:** each way across, both directions, with its negative (no log, no jump).
  - **A strip of the push:** the strain, the slide in, and the splash and rings.
  - **Shots:** the mood faded in, and the stretch either side.
  - **Run again:** the five's stations, the boulder page, and the oar, after the stretch moves them.

**Built 2026-10-29, trace- and shot-verified, not play-tested.** The river is 4800–7200 in L1A, and everything that
stood at or east of 4800 is now 2400 further east: the bees 7700, the arroyo 9300–9850, the oar 10030, the watchers'
streets, the Nordstrand from 18400, and the davits 24180.

- **Built by `tools/l1a/l1a.py`, which stays the source.** It was checked first: rerun unchanged, it wrote `L1A.json`
  byte for byte, with the props and the mgcb untouched.
  - **What it does now:** it lays everything out on the old line, moves what is at or east of `RIVER_AT` (4800) by
    `RIVER_W` (2400) in `east()`, adds the river in `river()`, and only then applies `DY`.
  - **`east()` moves** positions, pivots, wheels, `MinX`/`MaxX`/`BurrowX`/`WakesAtX`, the stations, the triggers,
    the checkpoints, the start, and the `Darks` and `Deeps` spans. The five share one list of stations, so each
    station is moved once; moved once per companion, they had gone to 33550.
  - **Unchanged:** the `PR` ground pieces keep their names and art.
- **The banks are ballpen terrain** from `art/ballpen/plans/L1_river.json` through `terrain.build(plan, bottom=980)`,
  two 1200px pieces on ocre:
  - `BP026EARTHRVA` (+ tread, lip): the near shore flat to 5400, shelving into the shallows (bed 588 on the old
    line), then the channel's bed at 760.
  - `BP029EARTHRVB`: the cut bank at 6084, its top 150 over the water (398 on the old line), then easing down to
    the coast road.
- **The water**, both clear:
  - `the shallows of the yaque`, 5420–5660: wading, 40 deep.
  - `the yaque`, 5660–6084: 212 deep with a bed, `Current` 22 toward the cut bank, `DriftTo` 5610, `Buoyancy` 4700
    so he floats waist-deep, and grey-green inks.
- **The log** (`the log`, `BP023LOG`, 380 by 92): heavy ballpoint on gris, a knot that is a socket, a riveted seam, a
  splintered end and a frayed stub. It lies at 5100 on the near bank.
  - **Its body:** `Weight` 1.5, `Floats`, `Steers: false`, `Grip` 0.4.
  - **The shove:** heavy, about 40px/s, so it takes about 7s to get it off the bank. As its end runs out over the
    slope it leans down toward the water (the lean is the crate's own, about 31°), then drops in afloat at 5415.
  - **In the water:** he wades after it, pushing; the current lays it against the cut bank (`comes to rest against
    something at 5702`), its east end at 6084. That is the bridge.
- **Ways across, each traced:**
  1. **The bridge:** jump onto the resting log from the shallows, walk it, ledge-catch the cut bank 91px up, and on.
  2. **The ride:** jump on while it still drifts (take-offs 6.0, 6.6 and 7.2s into the run all land). He is carried,
     never steering, and it sits a few pixels lower under him.
  3. **The mangrove's roots** (`BP025ROOTS`, a `Wide` climbable 5600–6120 under `BP024MANGROVE` on the cut bank):
     taken by a jump with Up from the shallows, crossed hand over hand, and stepped off onto the far bank.
  - **Back west:** by the log (walked back onto the near bank), by the roots (taken by Up from the far bank's lip),
    and with no log at all, since the channel carries him to the shallows.
- **No strand:**
  - **A fall into the channel** (a run-jump from the bank, or walking off the far bank) floats him waist-deep in the
    jump pose. He is carried back to the shallows at 70px/s and stands there.
  - **He cannot cross without the log or the roots:** the channel is 424 wide, a running jump covers about 280, and
    the cut bank is out of a floater's reach.
  - **At the shallows' edge**, holding on into the channel, he is carried all the way back before he stands again,
    so he is pushed back about every 1.4s rather than flickering between wading and floating.
- **The view sinks over the river** (a `Deeps` span, 5380–6104), so wading in it or carried back by it the water is
  seen rather than only the near grass.
- **The mood** (`Moods: [[4400, 7500, 700, 0.12, 0.55, 0.35, 0.8]]`):
  - colour down to 12%;
  - mist low over the far layers;
  - the vignette 0.35 stronger;
  - a soft light high on the left;
  - all eased in over 700px.
  - Harmless flies (`Swarm`, `Harmless: true`) hang over the water.
- **Engine, beyond the plan:**
  - **A heavy body could never be pushed.** Overlap comes in whole pixels and a 1/weight share of one rounded to
    nothing, so nothing over about 2 ever moved. The fraction is now carried between frames (`shoveCarry`).
  - **Floating bodies keep an exact position** and are drawn at whole pixels. Rounded every frame, a log pushed in
    gently never sank to its float line and a current of 22px/s never moved it.
  - **A floating body takes the water under its middle** (`Level.WaterUnder`). Lying across the shallows and the
    channel, the log was taking the shallows' still water.
  - **`Grip`** counts only with his feet on a top, not his shoulder against its side. Counted against the side, it
    halved his shove.
  - **`afloat` clears when a body leaves the water.**
  - **Slow entries are not splashes:** entries under 150px/s, wading in, no longer splash.
  - **Changed by these, in L21's pool:** the raft now floats at its true line and stops against the far bank rather
    than riding up onto it. Swimming into it no longer gets him out; a stroke (Space) hauls him onto it, and he walks
    off to the bank. Traced.
- **The ballpen tool:** `"Weight": "heavy"` on a drawing (in the skill), and `tools/ballpen/compact.py`.
- **Checked:** L1A's warnings are the usual vertical edges and the hold checkpoint. Frame time is 16.7ms at 2000,
  4900, 5700 and 6600.
- **Shots and the strip** of the shove and the ride are in `PMGuanabo2x4/bin/Verify/shots/m2/` (`logstrip.gif`).
- **Not yet:**
  - The friction on the log, judged by eye.
  - A run from the start of L1A to the davits, which the five's stations need.
  - The river shows only a band at the foot of the view while he stands on the banks, because the walk line is low
    (as asked on 2026-10-26).
  - The mangrove crown is a stand-in until he draws one.

#### Milestone 3 — El palmar (Gris)

**Where:** a new stretch of L3, about 3200px of near-flat walk with two low mounds, between the grove's end and the
hollow. It is a quiet scene after the majá, which is room between beats (his taste).

- **What it is:** *palmas reales*, royal palms, the straight grey columns that are already Gris's trunks. A palmar at
  seven depths:

  | Band | Depth | What stands there |
  |---|---|---|
  | Far | 0.35 and 0.45 | Pale flat trunks, with thin liana lines between them (Gris's pipes) |
  | Back | 0.6 and 0.75 | Trunks, rounded boulders as silhouettes |
  | Just behind | 0.9 | Trunks |
  | His line | 1.0 | Trunks he walks past, boulders, small life: helechos, bromelias, flowers |
  | Front | 1.25 and 1.5 | Near-black trunks crossing the whole view |

- **Engine:**
  - **`Tall: true` on a depth prop:** drawn from above the view's top to below its bottom at any camera height, its
    picture repeated down its length as a climbable's is. A trunk never shows its top or its foot unless authored with
    a `Foot` piece. `floats.py` learns them.
  - **`HazeColor` on a span or a prop:** Gris's distance goes rose, not papel.
  - **Mist bands:** soft horizontal bands between depths, low over the ground, drifting slowly. They are the one
    gradient here, and they are atmosphere, which is allowed.
  - **Motes:** `StormDust` as a span with a calm wind, at three depths.
- **The art, all ballpen:**
  - **Far trunks** are flat tone only.
  - **Middle trunks** get a few hatched rings and a shaded side.
  - **Front trunks** are drawn in heavy pen, from milestone 2.
  - **The ground** is a hatched hill like the right of the Gris shot: dense hatching near, flat tone far.
- **Front trunks pass in front of him, as in Gris.** Each is at most 90px wide at 1.5, so a walk keeps him covered for
  under 0.3s. Nothing fades.
- **Life:** little, since this is the quiet one. Motes, one bird crossing far off, a *chipojo* on a trunk.
- **Verify:**
  - **Shots** at three camera heights (low ground, a mound, its top).
  - **Two shots 400px apart:** each band slid by its depth.
  - **`floats.py`** clean with tall props.
  - **Frame time** with about forty depth props on screen.

**Built 2026-10-29, trace- and shot-verified, not play-tested.** The palmar is 29629–36029 in L3, **6400px, twice the
plan**: Fabio, seeing the first 3200, found it "too short for its greatness". Everything that stood at or east of 29629
is 6400 further east (the hollow 36029, the dry ground 37629, the hillside 39229, the noise 41100, the bohío's door 45290).

- **Built by `tools/inland/palmar.py`, which stays the source.** Run once after `tools/inland/shift.py L3.json 29629 6400`;
  rerunning replaces what it laid (every Id starts `palmar`, the ground keeps its own) and writes the file byte for byte.
  It lays the ground from `art/ballpen/plans/L3_palmar.json` and `L3_palmar2.json`, the props, two checkpoints
  (32029 and 34429), and the `Moods` and `Hazes` spans.
- **The ground:** four ballpen pieces, `BP032EARTHPMA`, `BP035EARTHPMB`, `BP058EARTHPMC`, `BP061EARTHPMD`, each with its
  tread and lip. Near-flat with three low mounds (the highest top is 500), so the view never rises. The earth turns from
  ocre to rojo over the first 700px and back over the last 700, and so does the tread (`PaperTo`, `PaperAcross`).
- **The art, all ballpen, from `tools/ballpen/palmar.py`** (rerun it, never the JSON):
  - **Trunks** `BP038`–`BP046`, one per band style: far (flat tone only), back (a shaded side and a few rings), just
    behind, his line (the flower sheet's grooved pipe ringed with leaf scars) and front (heavy pen). Each repeats up and
    down (`TileY` in the sheet).
  - **Each trunk on three cards**, at Fabio's ask that they be less red: rojo (the plain name), `BROWN` and `CRIMSON`
    suffixes, picked 40/30/30. The two new papers are in `pen.py` only.
  - **Feet** `BP047`–`BP049`: the swollen base and roots, under a riveted collar that hides the join to the repeat.
  - **Boulders** `BP050`, `BP051` (BP007's op list without its socket); a helecho `BP052`, a bromelia `BP053`, flowers
    `BP054`; the chipojo `BP055` (turquesa) on a trunk; the garza `BP056` (two frames); a liana `BP057`.
- **The seven depths,** as the plan's table:
  - **Far and back** (0.35, 0.45, 0.6, 0.75): tall trunks only, their feet always under the ground, thinning toward
    both ends so the palmar opens rather than stopping like a wall. Lianas hang between neighbouring 0.45 trunks, scaled
    to the gap, so they stay on them as the view slides. Boulders at 0.6 and 0.75.
  - **Just behind** (0.9): trunks on their feet, placed with `floats.worst_rise`.
  - **His line** (1.0): trunks on their feet, every ~440px, drawn behind him; boulders at 0.97; plants every ~400px.
  - **In front** (1.25, 1.5): near-black trunks crossing the whole view, 66 and 88 wide, about one a screen each. He is
    wholly hidden for under 0.2s walking and partly for about half a second, by the arithmetic, not measured.
  - **Mist** at 0.4, 0.52, 0.68 and 0.82, low over the ground, each drifting at its own pace.
- **The spans:**
  - `Moods: [[29329, 36279, 900, 1.0, 0.5, 0.18, 0.0, 0.0, 0.55]]`: the colour left alone, mist 0.5 over the far
    layers, the vignette a little in, **the rain lifted** (rain kept 0) and **the dust gone to motes** (0.55).
  - `Hazes: [{ From: 28629, To: 37029, Fall: 1000, Color: "#EEC6BD" }]`: the distance goes rose, wider than the mood so
    the palmar seen from the grove and the hollow is already washed.
- **Engine:**
  - **`Tall: true` on a still** makes it a depth prop at any `Depth` (absent is 1): its picture repeated down past both
    edges of the view, phased on its authored y so it slides with depth. **`Foot`** names the picture it stands on,
    placed at `Position`; the column then rises from it. A tall prop at 1.0 draws just in front of the tread's far half.
    `DepthProp.Bounds` covers the whole column, for culling.
  - **A prop in front ends out of the frame**, at any height and zoom: its foot under it, or its top over it when its pivot is at the
    top (`DepthProp.Pull`). Trees are whole up to their crowns; a limb from over the view goes on far above it.
  - **`HazeColor` on a behind prop** washes it toward its own colour.
  - **`Hazes` spans** (`HazeSpanModel`) ease the haze toward a colour over the view's middle, for the backdrop layers,
    behind props, mist, falls and flocks, and tint the mood's mist the same. **Over a haze span the wash is drawn whatever
    the press setting** (`Level.HazeStrengthNow`): distance by tone is the whole look there, and the default setting has
    the haze off.
  - **`kind: "mist"`** (`MistObjectModel`, `Intent: "Mist"`, `WorldObjects/MistBand.cs`): `Position`, `Size`, `Depth`,
    `Drift`, `Opacity`. Wisps made in code, two layers at their own pace, soft at both ends, drawn among the behind props
    at their depth in the haze's colour.
  - **`Moods` gained two fields**, `rain kept` (index 7, the share of the rain still falling, by `ParticleEngine_Emitter.Kept`)
    and `motes` (index 8). Motes are the chapter's `StormDust` gone calm: the wind drops to 5%, the flutter slows, the
    specks turn papel and the front ones thin. A chapter with no dust gets one made for the span.
  - **`Species: "Flock"`** (`Creatures/Flock.cs`): birds crossing once from `MinX` to `MaxX` at `Depth`, once he passes
    `WakesAtX`; `Count`, `Frames` (side by side in `TextureName`), `Beats`, `Pace`. Drawn as a silhouette washed by the
    haze at its depth. Milestone 4's cotorras are this.
  - **The validator** knows a mist band without a `Size`, a `Foot` off a tall prop, and a bad `HazeColor` or haze span.
- **Tools:** `build.py` takes `TileY` and `PaperTo`/`PaperAcross`; `terrain.py` takes a `Tread` card per piece;
  `floats.py` checks a tall prop by its `Foot`, and knows the palmar's boulders and feet.
- **Proved:**
  - **The walk:** from 29000 holding Right he crosses all 6400 at 169px/s on the ground and slows only in the hollow's
    old mud. A first run showed one half-second slowdown at 32946 that a second identical run did not, so it was a stall
    of the machine, not the level.
  - **Past it unchanged:** from the hillside's checkpoint he stops at the outcrop at 39499, exactly where the old layout
    stopped him (33099 + 6400). No checkpoint or spawn warning.
  - **Shots** at the entry, the exit and four spots between; **a pair 400px apart**, each band slid by its depth; **a
    strip** of him walking in (mist drifting, motes, the garza crossing). All in `PMGuanabo2x4/bin/Verify/shots/m3/`.
  - **`floats.py`:** 0 drawings show their foot.
  - **Frame time** across the walk, with about forty depth props on screen: 16.7ms apart, 1.4ms drawing at the worst.
- **Not judged in play:** the motion at speed, how the mist reads moving, the boulders' grey against the red, and whether
  the earth should go brown too. The camera never rises here, so "three camera heights" was shot as three places.

#### Milestone 4 — La cañada (Trine 2)

**Where:** a new stretch of L3, about 3600px before the hillside. A gorge where a stream comes down from the
mountains after the night's rain (*Llueve grueso* is the crossing's first caption). No river is named until a source
gives one.

- **Depth:**

  | Band | Depth | What stands there |
  |---|---|---|
  | Far | | The mountains, hazed |
  | Back | 0.45 to 0.6 | A cliff with the main fall (a `falls` about 500 tall, at 0.55), mist, a shaft of light through it |
  | Middle | 0.75 to 0.9 | A smaller cascade down rock steps, a ceiba or jagüey with hanging roots, lianas |
  | His line | 1.0 | The stream crossing his path in a plunge pool (Clear water, wading at the edges, deep in the middle), stepping stones, a fallen trunk over it with `Give`, the liana swing |
  | Front | 1.2 to 1.5 | Tree ferns, *malanga* leaves, lianas |

- **Behind the falls:** a near fall at 1.0, drawn in front of him, with a ledge path behind it. He walks behind the
  water, and it is the natural hidden place.
- **Everything moves.** Each line below is something on screen:
  - **Water:** two falls, the cascade's steps, the pool's foam lanes and rings, drips from leaves into it.
  - **Air:** mist rising, shafts opening and closing, motes in the shafts, and leaves that fall, land on the water
    and ride the current over the lip.
  - **Plants:** a new `Sway` capability swings fronds, ferns and lianas about their pivot. The wind's gusts are shared
    with the dust's, and a rope sways while nobody is on it.
  - **Creatures:** all ambient and harmless, a few lines each in `Creatures/`:
    - a flock of *cotorras* crossing the far band, on paths scaled by depth;
    - a *tocororo* on a branch that flies off as he comes near;
    - a *zunzún* at a flower;
    - *biajacas* leaping in the pool;
    - a *jutía* on a trunk.
- **The puzzle, Trine style:** two or three ways across the pool to the hillside.
  - **The liana swing.**
  - **The log from upstream:** kick loose a log jammed at the top of the cascade. It rides the fall down into the pool
    and floats there as a step, using milestone 2's log.
  - **The ledge behind the falls.**
  - **No strand:** the pool can be waded at its edges, and every way works back west.
- **Sound:** the roar by distance. Birds only with a shipped licence, or made by `tools/audio`.
- **The busiest scene in the game:** a cap on particles, with frame time traced.
- **Verify:**
  - **Strips** at three spots.
  - **Each way across** traced, with its negative.
  - **`floats.py`** clean.
  - **Frame time.**

**Built 2026-10-29, trace- and shot-verified, not play-tested.** The cañada is 39229–44029 in L3 (4800px), between the
dry ground and the hillside. Everything that stood at or east of 39229 is 4800 further east: the hillside 44029, the
outcrop 44360, the noise 45900, the bohío's door 50090.

- **Built by `tools/inland/canada.py`, which stays the source.** Run once after `tools/inland/shift.py L3.json 39229 4800`.
  Rerunning replaces what it laid (every Id starts `gorge`), and it and `palmar.py` rerun over each other byte for byte,
  each keeping the other's spans. The ground is `art/ballpen/plans/L3_canada.json`.
- **The gorge, west to east (world x):**
  - **The approach** climbs from 544 to a rock rim at 400 (40229–40581), the earth turning from ocre to gris.
  - **The rim drops** as a cliff into the pool.
  - **The shallows** (40581–40681) are wading, at the cliff's foot.
  - **The deep** (40681–41131) is clear, 220 deep: `Current` 22 east, `DriftTo` 40629.
  - **The cut bank** (41131) stands 150 over the water, then the ground eases down to the hillside.
- **The near fall** (`Front`) pours down in front of the rim's lip into the shallows, so he walks behind the water at
  the lip and wades behind it below.
- **Ways across, each traced:**
  1. **The log** (`BP023LOG`, milestone 2's) lies across the rim (40129–40509).
     - He pushes it east and it tips off the lip, through the fall, into the deep.
     - It floats. He can ride it while it drifts, and it comes to rest against the cut bank (40752–41132) as a bridge.
     - **With only Right held,** he pushes it in, rides it, ledge-catches the cut bank and walks on to the hillside.
  2. **The liana** (`gorge liana`, pivot 40889,250, length 220, `Sway` 5) hangs from the jagüey's branch (`BP067BRANCH`).
     - **The catch:** a running jump with Shift and A off the log's east end catches it at four take-off times
       0.1s apart (1.5–1.8s into the run).
     - **The swing:** pumped by alternating Left and Right each half swing (about 1.2s), it reaches about 70°.
     - **The release:** letting go between 54° and 79° east lands him on the cut bank or ledge-catches it, a window of
       about 0.2s; at 38° he falls short into the pool.
  3. **No third way.** The ledge behind the falls in the plan turned into the shallows behind the near fall, a place
     only.
     - **Why:** a ledge across the deep would have been a free bridge.
     - **The kick that freed the log** went the same way. With the log between him and any wedge, there was nothing
       he could reach to kick, so the log is pushed, as in milestone 2.
- **No strand:**
  - **Without the log or the liana** a running jump off the rim lands in the pool. The deep carries him to the shallows.
  - **Back up from the shallows:** a jump reaches the rim with a ledge catch (127px short).
  - **Back west from the cut bank:** walk off it into the deep, drift to the shallows, climb the rim, walk the log.
  - **The bad order found and fixed:** stepping off the drifting log's east end, he drifted west into it and pinned it
    against the cliff, pinned himself, for ever.
    - **The fix:** a drifting swimmer now climbs onto a floating body in his way (`FloatingAhead` + `HaulOut`).
    - **A second fix:** climbing out ends the drift (`driftingIn` cleared). Before, he was carried on over the log's top.
  - **The log first lay flush to the lip,** which left no room to stand there, so the ledge catch from the shallows
    failed: a strand. It now leaves 72px.
- **Depth, as the plan's table:**
  - **The far wall** `BP064CLIFF` at 0.55, with `gorge main fall` (110 by 520) in its notch at the same depth, so the
    two never slide apart.
  - **The cascade** `BP065CASCADE` at 0.8, with two falls down its steps (gone since 2026-12-11, with the near fall).
  - **The jagüey** `BP066JAGUEY` at 0.85, a braid of grooved roots with aerial roots, the jutía on it.
  - **Sparse:** royal palms at 0.6 and 0.75, and boulders.
  - **Mist** at 0.6, 0.7 and 0.9.
  - **In front, all swaying:** tree ferns `BP068TREEFERN` (1.3), malanga `BP069MALANGA` (1.25) and lianas
    `BP070LIANAFRONT` (1.4). None is over the pool while the view is on it.
- **Everything moves:**
  - **Water:** the near fall, the main fall, the two on the cascade, the pool's foam and rings, a biajaca's splashes.
    **Since 2026-12-11** (Fabio: "one of them or a couple, but coming from mountains in the back, not simply coming from the
    air"), L3 keeps two falls, the gorge's main fall and the long pool's, each leaving its cliff's notch at the notch's floor and
    fed by a stream down the ravine of a mountain drawn behind the cliff at its depth (`BP1849SOURCEGORGE`,
    `BP1850SOURCEPOOL`, `tools/ballpen/sources.py`); the fall's `Course` runs the stream down the drawn bed. `FallsObject` now
    draws the sheet in 4px slices whose sides waver and spread toward the foot, glassy at the lip and breaking white lower
    down, with a glint along the lip. Laid by `tools/levels/l3_gorge.py`, which reads each drawing's `Pad` from the sheet.
    Same day, later (Fabio: "make the mountains where the waterfall comes from green, it's cuba. Add mimosa and the other grass
    in all this area"): both mountains print on a new ink `sierra` (46,112,58, pen.py), their flanks wooded with rows of far
    crowns, none in the ravine; mimosa, creeper and grass patches in turn every 720px from 43600 to 53600 along the walk line,
    kept out of the pools (`tools/levels/l3_shore.py`, Ids `sand grass 9`-`21`).
  - **Air:** mist rising off the falls and drifting in bands, the chapter's light shafts opening and closing, motes,
    leaves coming down (they ride the pool's current, and lie a moment where they land).
  - **Plants:** fronds, malanga and lianas swaying, and the liana swinging while nobody holds it.
  - **Creatures** (`BP071`–`BP077`, all harmless):
    - six cotorras crossing the far band (`Flock`);
    - the tocororo on the branch, flying off as he nears (`Perch`);
    - the zunzún at its red flowers, darting (`Perch` with `Hovers`);
    - the jutía on the jagüey, running up out of view (`Perch` with `FleesUp`);
    - two biajacas leaping in the deep (`Leap`).
- **The spans:**
  - `Moods`: the palmar's quiet carried on (rain lifted, motes 0.35, mist 0.35), with a soft light high on the left
    (glow 0.25).
  - `Hazes`: rose again, from 38429 to 44629.
  - `Deeps` over the pool, 40521–41191.
- **Engine:**
  - **`Sway` on a depth prop** (with `SwayPivot`, the middle of its foot if absent) swings it about that point. Every
    prop moves to one wind, the dust's gust (`DepthProp.Wind`).
  - **`Sway` on a rope** drives it at its own pendulum beat while nobody is on it.
  - **`Species: "Perch"`** (`Creatures/Perch.cs`): `Startle`, `Hovers`, `FleesUp`, `Pace`, `Frames` (sitting first,
    the last two beat), at any `Depth`.
  - **`Species: "Leap"`** (`Creatures/Leap.cs`): `Count` fish between `MinX` and `MaxX`, splashing out and back in.
  - **`kind: "leaves"`** (`LeavesObjectModel`, `Intent: "Leaves"`, `WorldObjects/LeafFall.cs`): `Position`, `Size`
    (`Size.Y` is the drop to the ground), `Rate` and `Textures`. At most 36 leaves each, and only while the view is near.
  - **`WaterObject.SplashAt`** is public.
  - **Rain on water follows a mood's lull** (`Level.RainNow`).
  - **Behind props keep list order** by a millionth of depth each, not 0.00002. With 200 of them, the old step had put
    the far wall in front of its own fall.
  - **The trace** writes where and how fast he lets go of a rope.
- **The ballpen tool:** `Stack` on a sheet entry lays drawings of the same size over it (the tocororo's red belly over its
  blue body); `tools/ballpen/canada.py` makes the art (rerun it, never the JSON).
- **Checked:**
  - `floats.py` finds no foot showing.
  - Frame time across the gorge: 16.7ms apart, 0.5–1.2ms drawing.
  - From the hillside's checkpoint he stops at the outcrop at 44299, 4800 east of where he stopped before.
  - L1A's river still takes the log in and lays it against its cut bank.
  - **Strips** at the approach, the pool and the cut bank are in `PMGuanabo2x4/bin/Verify/shots/m4/`
    (`approach/f.gif`, `pool/f.gif`, `bank/f.gif`).
- **Not judged in play:**
  - the swing's feel and its window;
  - how busy the scene reads;
  - the creatures' scale;
  - the rose haze over a jungle.
  - **Sound is off in this build,** so the roar by distance is unheard.

#### New engine pieces, each built once

| Milestone | Pieces |
|---|---|
| 1 | `Water.fx` and `Look: Clear`; surface springs; `Splash`; `Wade`; `kind: "falls"`; `--shots` and `strip.py`; frame ms in the trace |
| 2 | `Moods` spans; `Steers: false`; the ballpen tool's `Weight: heavy` |
| 3 | `Tall` depth props and `Foot`; `HazeColor` and `Hazes`; mist bands; motes and the rain's lull in `Moods`; `Flock` |
| 4 | `Sway` on depth props and ropes; `Perch` and `Leap`; `kind: "leaves"`; `SplashAt`; a drifting swimmer climbs onto what floats in his way |

#### Fabio's answers (2026-10-29)

1. **Placement as recommended:** the log in L1A at the Yaque's mouth; the palmar and the cañada in L3.
2. **The log is a bridge with its own friction, and a bit of both.** While it drifts he rides it, carried and never
   steering. Once it lies still against the snag it is a bridge. Wet bark grips less than ground (a friction of its
   own on the log's top), so he slides a little on it.
3. **Deep water drifts him back** to the shallows, afloat, with no swim row.
4. **Rojo** for the palmar, under the red moon. The cañada follows it.
5. **The crossing takes the new water.**
6. **No page** behind the falls. It is a place only.

Milestone 1 started the same day.

#### Questions for Fabio before building (answered above)

1. **Placement:** the log in L1A at the Yaque's mouth, with the palmar and the cañada in L3? Or all three in L3,
   where the cañada's pool could also hold the log?
2. **The log:** a floating bridge he walks (recommended, since he never rides or steers it)? Or Limbo's own move,
   jumping on and riding it as it drifts? The second is closer to the shot, but near the rowing he ruled out.
3. **Falling into deep water:** carried back to the shallows afloat, with no swim row and the in-air pose as on the
   rope? A blow and a throw back to the bank? Or a pit that kills?
4. **The palmar's colour:** rojo, under the red moon of that night (*La luna asoma, roja*), which is Gris's red with a
   reason? Or turquesa? The diary's walk inland is at night. L3 has always been lit as a stormy day, and the cañada
   would follow whichever the palmar takes.
5. **The crossing scene:** keep the print water, or take the clear water?
6. **Behind the falls:** hide a page there, moving `noise` or `boat-over` so the chapter keeps two? Or leave it as a
   place only?

### 3.4d La cañada, longer, and its look everywhere (planned 2026-10-29)

Fabio, 2026-10-29, after the cañada: *"i liked a lot everything you did in position ~40000 and beyond. the rope hanging
from that branch the foreground plants, the puzzle. We need a lot more of that. The entire game should be like that,
unless we have special levels that will look different, but that's for later."*

**What that makes the house recipe** for every stretch from now on, unless a level is named special. Fabio, 2026-10-30:
*"we always want to use that principle"*. It is the default for every new or reworked stretch of every chapter, not one
milestone's look:

- **Depth:** props at several depths with mist and a haze span between them, and the far wall or hills hazed.
- **Tall trees crossing the view in front** (Gris, the palmar): `Tall` trunks at 1.25 and 1.5 in heavy pen, about one a
  screen at each depth, of the place's own trees, and more of them behind at their own depths.
- **Something swaying in front:** ferns, malanga, cañas or lianas at 1.2 to 1.5 (`Sway`).
- **Moving parts behind him:** something going on at more than one depth on every screen: smoke from a fire, washing
  swaying, a figure walking, birds crossing, animals that scatter, a boat rocking.
- **Life:** at least one creature in the near band and one far off (`Perch`, `Leap`, `Flock`), and leaves coming down.
- **Water** wherever the place has a reason for it, moving.
- **A physical crossing** with two or more ways and no state that strands him, where possible with a liana.
- **Ballpen, and colour:** every drawing from the ballpen tool, on cards that vary within a scene (bark on rojo, brown
  and crimson; crowns on turquesa; walls on papel, ocre, brown). No stretch is printed in one ink.
- **The place's own plants and animals**, looked up for that place and that year, not carried over from another chapter.

| # | Milestone | Where | State |
|---|---|---|---|
| 5 | **La cañada alta**: three more crossings up the stream | L3, 9600px at 44029, the hillside moving to 53629 | built 2026-10-29, trace- and shot-verified, not play-tested |
| 6 | **The rest of L3 in the recipe**: the hillside, the ridge and the farm dressed and lived in | L3 53629 to the bohío | built 2026-10-29, trace- and shot-verified, not play-tested |
| 7 | **L1A in the recipe**: Cabo Haitiano extended and lived in, the plaza and the waterfront | L1A, 2400px at 13600 and 2400px at 19200 | built 2026-10-29, trace- and shot-verified, not play-tested |
| 8 | **Montecristi in the recipe**: the bohíos, the corral crossing, almácigos in front, the dry forest | L1A, 3200px at 1600 | built 2026-10-30, trace- and shot-verified, not play-tested |

#### Milestone 5 — La cañada alta

The stream is followed up its gorge toward the hills, which is where the diary goes next (*subimos*). A new stretch of
9600px at 44029, between the cañada's east ground and the hillside, walk line 544 at both ends, so nothing either side
changes. Three scenes, a screen or more of walking between them, each crossing with its own mechanism and a liana in each:

1. **La poza larga (the long pool), about 44600–47100.**
   - **The place:** a rim at 500 with a raft of cañas lying on it, a cliff down to shallows, then a west deep 600 wide.
     Past it stands *la piedra*, a rock 60 over the water. A narrow east deep follows, then the far bank.
   - **Ways over the west deep:**
     - **The chain of two lianas** from a ceiba's branches: catch the first off the rim, let go at the top of its
       swing, catch the second in the air, and let go onto the rock. It is new: one rope to the next.
     - **The raft:** push it off the rim, jump down onto it, and the current carries it to the rock.
   - **From the rock:** a running jump over the narrow east deep, with a ledge catch on the far bank.
   - **No strand:**
     - Fallen in the west deep, he drifts back to the shallows and the rim is a ledge catch up.
     - Fallen in the east deep, he drifts to the rock's east face and climbs out onto it (`HaulOut`).
2. **La cascada (the climb), about 47400–50000.**
   - **The place:** the stream comes down a 300px rock step, a fall behind him into a plunge pool he wades.
   - **Ways up:**
     - **The pulley:** *la batea*, a basket car, at the foot, against a basket of stones up top (`Ballast`). Its rope
       is tied off: E on the rope from the car (`RunsOn`) frees it, and the stones bring him up. This is the derrick's
       proven pattern.
     - **The liana and the roots:** a liana hangs before the step, and the jagüey's roots hang down its face, too high
       to reach from the ground. He swings, lets go with Up held, takes the roots and climbs off the top.
   - **No strand:** the roots never move, so used or not, the pulley costs nothing. Down is a walk off the top.
3. **El barranco (the ravine), about 50400–52600, on the upper ground.**
   - **The place:** a ravine 340 wide with a stream in its bed, and roots down both walls.
   - **Ways across:**
     - **The trunk:** the last flood left a dead trunk caught in the lianas overhead. E on the liana tied off at the
       west rim's stake cuts it loose (`Hangs`, `FallsOn`). It drops into a notch at each rim and lies there as a
       bridge, held by the notches' walls rather than by any rail.
     - **A liana** from a branch over the ravine.
     - **Down and up:** into the bed, wading, and up the far wall's roots. This is also the way back, so the ravine
       cannot strand him.
   - Then the ground comes down to 544 for the hillside.

- **Its look, varied from the cañada below:**
  - **New drawings:**
    - a ceiba with buttress roots;
    - yagrumas, their leaves showing silver;
    - clumps of caña brava, swaying in front and standing behind;
    - white mariposas by the water;
    - a second far wall on another card;
    - the raft, the batea, the stone basket, the wheel on its branch, the dead trunk, the stake and the roots.
  - **The haze turns** from rose to a green-grey over the upper ground. Spans now blend where they meet.
- **Life:**
  - **New:**
    - a cartacuba;
    - butterflies at the mariposas (`Perch` that `Hovers`);
    - a guincho circling far off (`Flock` of one).
  - **Reused:** the garza standing in the shallows and the biajacas.
  - **Leaves** in every scene.
- **Verify:**
  - **Each way across** traced, with its negative and the no-strand walk.
  - **The pulley** run both in order and out of order.
  - **The trunk** dropped, then walked.
  - **Strips** in each scene.
  - **`floats.py`** clean.
  - **Frame time.**
  - **The hillside** reached at 53629 by walking on.

**Built 2026-10-29, trace- and shot-verified, not play-tested.** La cañada alta is 44029–53629 in L3 (9600px). Everything
that stood at or east of 44029 is 9600 further east: the hillside 53629, the outcrop 53960, the noise 55500, the gate 56280,
the bohío's door 59690.

- **Built by `tools/inland/canada2.py`, which stays the source.** Run once after
  `tools/inland/shift.py L3.json 44029 9600`. Every Id it writes starts `upper`.
  - **Reruns:** rerunning replaces what it laid. It, `canada.py` and `palmar.py` rerun over each other byte for byte; its
    block sits after the cañada's last line, where `canada.py` leaves it.
  - **Ground:** `art/ballpen/plans/L3_canada2.json` (`BP110`–`BP127`, drawn to y 1100 for the deeps).
  - **Art:** `tools/ballpen/canada2.py` (`BP090`–`BP109`, `BP128`–`BP130`).
- **The height goes down, not up.**
  - **The plan's upper ground at 180** framed him at mid-screen over a wall of earth: the camera keeps feet mid-screen on
    any ground above the first screen. That is the "no high decks" rule.
  - **So the gorge drops into a bottom at 940** inside a `Deeps` span, where the view sinks and frames him low as the pool
    does. The step climbs from there back up to the walking line, 560.
  - **The ravine's rims are on the walking line** too, with its bed at 940.
- **La poza larga (44029–46900):**
  - **The place:** a rim at 500 with the raft of cañas (`BP095RAFT`), the shallows, a west deep 562 wide, *la piedra*
    (46091–46289, 60 over the water), a wading shelf at its east foot, an east deep 122 wide, and the far bank.
  - **The lianas, unalike (Fabio found the first pair too symmetric):**
    - **The first** is 220 long from a mirrored ceiba limb at 250.
    - **The second** is 300 long from a high limb from the east (`BP129LIMBHIGH`, moss and a bromelia on it) at 170.
    - Both end at 470.
  - **Ways over the west deep, each traced:**
    1. **The raft:** with only Right held he pushes it off the rim, rides it, ledge-catches the rock and goes on.
    2. **The chain:**
       - **The catch:** he takes the first liana off the raft (take-offs 0.7–0.8s) or off the rim.
       - **Rope to rope:** he pumps it and lets go between 39° and 68° east, and the second liana catches him in the air.
       - **Onto the rock:** he pumps that one and lets go between 31° and 91°, and lands on the rock.
       - **Back the other way:** a release back west catches the first liana again.
  - **From the rock** a running jump takes the far bank at every take-off tried.
  - **No strand:**
    - **The west deep** carries him back to the shallows, and a ledge catch takes the rim. That needed the raft set 90px
      back from the lip; at 40 it failed, as the cañada's log did.
    - **The east deep** carries him to the shelf, and a jump takes the rock.
  - **The jam, in place of the raft (2026-12-11, Fabio's pick: pushing a raft beside the gorge's log was the same beat twice):**
    - **The place:** driftwood (`BP1851JAMHEAP`) packed into the shallows against the rim's face holds the pool up; a branch
      (`BP1852JAMKEY`) sticks out of it. The raft is gone. `tools/levels/l3_gorge.py` lays it all (Ids `jam ...`).
    - **The beat:** A at the rim pulls the branch (`jam.breaks`, verb "pull"); half a second later the heap goes over into
      the pool (`jam.gives`) and the shallows and the west deep run off to a trickle (`DrainsOn`, `WaterObject.Drain.cs`,
      the reverse of the cistern's rise). A stone that lay deep at la piedra's foot (`jam bed stone`) is a step on the dry
      bed, and a ledge catch takes the rock. La piedra holds the east basin, which stays full and is swum to the far bank.
    - **Traced:** pull, both pools run off, down into the bed, along it, onto the stone, a ledge catch 23px short, onto the
      rock, into the east deep, and out onto the far bank with Up and a jump. Draining the east deep too was tried and
      dropped: dry, it was a pit no jump left. The lianas are unchanged. Not play-tested by Fabio.
- **La cascada (about 47200–48800):**
  - **The place:** the path walks down to the gorge's bottom at 940. The step's face is 380 high, and *la batea*
    (`BP096BATEA`) sits in its pit short of the step, against a basket of stones (`BP097STONES`, `Ballast` 1.6) hung
    level with the top on the wheel's limb (`BP098WHEELBRANCH`).
  - **Ways up, each traced:**
    1. **The batea:** E on it frees the rope (`batea.run`) and the stones lift him 380px in about 6s (`Speed` 200).
       From the batea he steps down onto the shelf, then jumps up to the top.
    2. **The long liana** (440, before the step) swings him to a rock shelf jutting from the face (`BP130SHELF`, top 630).
       Releases from 34° to 46° land on it or ledge-catch it, and a jump takes the top.
       - **Changed from the plan:** this replaces the roots down the face, which Fabio could not read as the goal ("place
         a solid object up there").
  - **Negatives:**
    - **From the floor** the shelf (310 up) and the face (380) are out of reach.
    - **E from beside the batea** does nothing; it frees the batea only from on it.
    - **With the batea already up**, the liana still gets him to the top.
- **El barranco (about 50900–51600):**
  - **The place:** a ravine 340 wide with a wading stream in its bed and roots down both walls. A notch 40 deep sits in
    each rim.
  - **The dead trunk** (`BP099DEADTRUNK`, `Hangs`) hangs in the lianas overhead (`BP100SNARE`).
  - **Ways across, each traced:**
    1. **The trunk:** E at the stake (`BP102STAKE`, `trunk.cut`) drops it into the notches (`trunk.lands`, a thud and a
       shake). He walks across 14px above the rims.
       - **The notches' walls box it**, with 6px of play. That is the reason it cannot be pushed off, not a rail.
    2. **The liana:** caught off the west rim at take-offs 0.35–0.58s. Releases from 35° to 86° land on the east rim.
    3. **Down and up:** off the rim into the bed, then up the far wall's roots and out with a ledge catch.
       - **The way back west** goes up the west roots into the notch, then out with a jump.
  - **No strand:** with the trunk down the ravine is sealed, so he cannot be under it.
- **The way down:** gentle ground to 544 and the hillside. From the last checkpoint he walks on to the outcrop at 53899,
  9600 east of where he stopped before.
- **Its look:**
  - **Depth:**
    - the far walls (`BP103CLIFFB` on brown, `BP064CLIFF`) at 0.5 with their falls;
    - ceibas (`BP090CEIBA`) at 0.8–0.85, buried deeper than `sunk` measures since their buttresses spread wide;
    - yagrumas on turquesa and gris;
    - caña brava in front (1.3) and behind;
    - white mariposas on his line;
    - the cascade (`BP065CASCADE`) at 0.9 with its falls;
    - mist in each scene.
  - **The haze** is rose over the pool and turns green-grey from 48329. Spans now blend where they meet.
  - **Life:**
    - **New:** a standing garza in the shallows (`BP105GARZASTAND`, flies off), a cartacuba with its red throat stacked
      (`BP106`/`BP107`), butterflies at the mariposas (`BP108`, `Hovers`) and a guincho circling far off (`BP109`,
      a `Flock` of one).
    - **Reused:** three biajacas, a zunzún, and leaves in every scene.
- **Every liana is a liana now:** `BP128LIANACORD`, a thin woody cord, replaces the hemp `Rope01` on the cañada's liana and
  on all four here (Fabio: "make the rope thinner and more real").
- **Engine:**
  - **Climbing out of the water reads ground by its surface** (`DeckTop`). Before, a terrain piece's box over a pool was
    taken for a deck, and he was hauled onto thin air over the water and dropped back, over and over.
    - Boxes are as before. The cañada's log way and L1A's river were retraced and are unchanged.
  - **Haze spans blend over each other** where they meet, rather than the later one jumping in.
  - **The validator** no longer asks a mist band or a leaf fall for a texture.
- **Found, not changed:** `FlipX` works only on depth props. A still on his line draws as drawn, so the "flipped" plants on
  the line in the palmar, the cañada and here are not flipped. The pool's west limb is mirrored in its own ops
  (`mirror()` in `tools/ballpen/canada2.py`) for that reason.
- **Checked:**
  - `floats.py` (now listing the ceibas, yagrumas and back cañas) finds no foot showing.
  - Frames 16.7ms apart, drawing at most 1.4ms.
  - **Strips:** `PMGuanabo2x4/bin/Verify/shots/m5/` (`pool/f.gif`: the chain to the rock; `cascade/f.gif`: the long
    liana to the shelf and up; `ravine/f.gif`: the trunk cut loose and walked).
- **Not judged in play:**
  - the swings' feel and windows;
  - whether the shelf reads as the goal;
  - the climb's length down into the gorge;
  - the colour of the new art.

#### Milestone 6 — The hills and the farm in the recipe

**Built 2026-10-29, trace- and shot-verified, not play-tested.** The hillside, the ridge, the hilltops and the farm (53629–60029)
keep every beat where it was in x and are dressed as the cañada is. Nothing moved east; the bohío's door is still at 59690.

- **Built by `tools/inland/hills.py`, which stays the source.** Every Id it writes starts `hills`; the beats keep their own Ids
  (`the outcrop`, `thorns`, `stone wall`, `noise …`, `the gate`, `the yard …`, `the farm dog`, `the bohio`, …) and are laid by it.
  - **Reruns:** it, `palmar.py`, `canada.py` and `canada2.py` rerun over each other byte for byte in any order. Its three
    triggers (`noise.heard`, `gate.open`, `house.enter`) are replaced where they stand, so the order of the block never
    depends on which script ran last.
  - **Ground:** `art/ballpen/plans/L3_hills.json` (`BP149`–`BP163`), five pieces; the fifth, past the rocks behind the
    bohío, is never walked and only keeps the view from showing the level's end.
  - **Art:** `tools/ballpen/hills.py` (`BP131`–`BP148`, `BP164`).
- **The ground is 100 lower, on the cañada's walk line.**
  - **The hillside** eases from 544 to 528 instead of climbing to 428, so the view frames him as it does in the gorge rather
    than over a band of earth.
  - **Past it** every line and every beat is exactly 100 lower, so the gate, the wall, the yard and its rail keep their
    shapes and heights against the ground.
  - **The stack** by the noise is drawn 100 taller (`BP134STACK`), so its top and the crate stay at -6, out of the view from
    the path. Its climbable is now the aerial roots (`BP101ROOTS`).
- **The beats' props redrawn in pen at their old sizes:** the outcrop as diente de perro (`BP131`, also the rocks behind the
  bohío at 1.3), the thorn scrub as aroma and zarza (`BP132`, drawn at the size it was used), the dry-stone wall (`BP133`),
  the gate as a talanquera of poles (`BP136`/`BP137`), the yard's fence of horcones and its top rail (`BP138`/`BP139`).
- **Las espinas, now two ways over and one through:**
  1. **The outcrop jump, as before:** a ledge catch onto the outcrop, then a running jump with Space held clears the scrub
     from 2.2s to 2.55s into the sweep (0.35s). Walking never clears it, as before.
     - **Changed:** the scrub starts at 54165, 25 nearer the outcrop. On the flatter ground he clipped its last corner at
       every take-off.
  2. **The guásima's liana (new):** 245 long from the knot of a crooked guásima limb from the west (`BP140LIMBGUASIMA`), the
     tree itself behind at 0.85 (`BP141GUASIMA`) with a tocororo on the limb.
     - **The catch:** a jump off the outcrop's top catches it at take-offs from 0.9s to 1.3s.
     - **The hang:** he hangs clear of the scrub; the knot is high at 60 so his feet stay over its tops.
     - **The release:** letting go from 2.5s to 3.1s lands past the scrub unhurt.
  3. **Through it:** walking through costs 10 or 20, as before; nothing strands him.
- **The ridge, traced:**
  - The growl at 55500 and the cotorras bursting out of the far palms at it.
  - The five hold at the wall on the new ground (shot).
  - The page: up the roots, the crate pushed off the stack's top breaks from a drop of 528px, and the page is taken.
  - The gate opened with E.
- **The hilltops:** room between the gate and the farm. An arroyo in a fold of them to wade (it slows him to 93), a garza
  standing in it, white mariposas on its banks with a butterfly, a lone ceiba, a guincho circling.
- **The farm, traced:** the stone way through the dog's yard crosses with no bite; the low way costs four snaps walking, two
  running. On the rail, running jumps from 0.2s to 0.4s cross clean, and the same sweep on the level as it stood before M6
  gives the same result take-off for take-off. E at the door ends the chapter into L21.
- **Its look:**
  - **The sierra far off** at 0.4 (`BP148SIERRA`): rounded ridges with palms on the skyline, whole waves across the sheet so
    it repeats without a seam.
    - **Spacing:** a sheet at 0.4 slides 0.4 as far as the view, so the sheets stand 4000 apart.
    - **The ends:** a drawn end each side (`BP164SIERRAEND`, turned for the east) sinks into the ground.
  - **Royal palms** far (0.45) and few nearer, fewer than the palmar's: on open hills a crownless trunk close by reads as a post.
  - **Yagrumas, cañas and a guásima** behind; ferns, bromelias and flowers on his line; a zunzún at a flower bush.
  - **Swaying in front:** cañas, malanga, a hanging liana, tree ferns, and plátanos at the farm.
  - **The farm:** a platanal behind (`BP143PLATANOBACK`) and on his line, a mango behind the bohío (`BP144MANGO`), a royal
    palm by the yard. Hens in the yard (`BP145`/`BP146`, red combs stacked from `BP147COMB`) scatter as he comes.
  - **Mist and leaves** in each scene.
  - **Mood and haze:** green-grey haze over the hills, turning to an evening ochre from 58000. The rain comes back at the farm
    (`rain kept` 0.45).
  - **Gone:** the raster palms that stood here.
- **Found, not changed:**
  - **The game reads levels from the source `Content` folder** (`ContentPaths` walks up to the csproj), not from the build
    output. A test edit must go into the source file and be put back.
  - **A headless run started mid-level never shows the five.** Their boat station waits for `boat.turned`, and a station
    already in view when he starts is never hopped to. The noise was shot with both lifted in a temporary copy, then the
    level was restored byte for byte.
  - **The chapter's old flat backdrop** (teal shapes, black palms) still shows above the sierra here.
- **Checked:**
  - `floats.py` (now listing the guásima, platanal, mango and sierra) finds no foot showing.
  - Frames 16.7ms apart, drawing at most 1.3ms.
  - **Strips:** `PMGuanabo2x4/bin/Verify/shots/m6/` (`thorns/f.gif`: the liana over the scrub; `ridge/f.gif`: the five at
    the wall through the noise; `farm/f.gif`: a stone thrown past the dog and the yard crossed to the bohío).
- **Not judged in play:**
  - the liana's feel;
  - whether the lowered hillside still reads as climbing (the sierra is meant to say it);
  - the platanal and the hens;
  - the evening haze.

**Two fixes Fabio asked for after M6 (2026-10-29):**

- **A stone strikes a creature once.** A stone that struck the farm dog was set back where it came from and touched the dog
  again on the next frame, 68 times for one throw, and each strike reset the dog's bark. A stone now remembers what it
  struck (`Stone.Hit` in `Level.Stones.cs`) and falls past it: one strike, then the stone lies at the dog's feet. The stone
  way through the yard still crosses with no bite.
- **L1A no longer opens on the five.** Standing at Gómez's house at the start, they confused. They are first met at the
  *Nordstrand*'s davits (stations `boat.lowered`, then inside), changed in `tools/l1a/l1a.py` and the same five lines in
  `L1A.json`. Shot: Gómez's house without them, the five on the deck at the davits; E there still ends the chapter.
  This supersedes "the five wait there until it is taken" in the L1A notes above.

#### Milestone 7 — Cabo Haitiano in the recipe

Fabio, 2026-10-29: *"let's extend l1A to have some of these new additions done to l1b. Let's improve and extend the town section, the
building section before the embarkment. There should be things happening there, like you did for l1b."* Cabo Haitiano at night grows
from 6400px to 11200px: two new scenes, each with its own physical crossing, and the whole town dressed in the cañada's recipe. The
Yaque's banks and the coast road are left as they were, for a later pass.

- **Built by `tools/l1a/l1a.py`, still the source.** After the river's shift it opens 2400px at 13600 (the plaza, where the first
  watcher's street began) and 2400px at 19200 (the waterfront, where Mercier's house stood), with `east(level, at, width)`. Then, after
  `DY`, `tools/l1a/cabo.py` lays the two scenes and the dressing in final coordinates. The art is `tools/ballpen/town.py`
  (`BP165`–`BP184`); the ground is `art/ballpen/plans/L2_plaza.json` and `L2_shore.json` (`BP185`–`BP196`). Rerun, `l1a.py` writes
  `L1A.json` byte for byte.
- **New places:** the plaza 13600–16000; the waterfront and its slip 19200–21600; Mercier's house 21700; the quay and derrick
  22350–23200; the *Nordstrand* from 23200; the davits 28980.
- **The engine, two small additions:**
  - **Lamps lift the night.** A still behind or in front of his line takes `Glow` (radius), `GlowStrength` and `GlowAt` (picture
    pixels): each frame it is on screen it adds a soft light where it is drawn (`DepthProp.Light`, `Level.LightFrom`), wavering a
    little like an oil flame. Street lamps, the cathedral's open door, the sloops' lanterns.
  - **A flock that walks.** `Walks` keeps a `Flock` in one line on the ground, a body and a half apart, with no rise and fall of wings;
    `Glow` and `GlowAt` give each one a candle. That is the procession.

**La plaza (13600–16000).** The cathedral (`BP168`, two towers, a ribbed eye, its door open and lit) stands behind at 0.9. A third
watcher (`seen.third`) walks the plaza floor between 14320 and 15150.
- **Over him, the cañada's way.**
  - Up the laurel's roots (a climbable down its trunk) to its great limb (`BP172`, one-way at 380), and east along it.
  - From the limb's end, the aerial root (a rope from the knot drawn in `BP171LAUREL`). Every release from 1.6s to 3.0s after the jump
    lands on the flat roof of the house at 15190 (`BP169HOUSEPLAZA` at 0.8, the parapet `BP170` its ledge).
  - Also: a running jump off the limb's end, or a walking jump timed at the very end and the ledge catch, reaches the roof. A walking
    jump taken earlier falls short into the street.
  - From the roof's east end he drops past the beat's end. Proved: the whole high way, and the third watcher never sees him.
- **Through, from cover to cover.**
  - The root curtain round the trunk (`BP173`, `Hides`) and the fountain (`BP184`, `Hides`) are cover. Proved: 40s at either, never
    seen; 40s in the open, seen six times. Walking straight across, he is seen and caught.
  - Stones lie at 13760 for the throw past him.
- **Things happening.** The bell has struck as he comes in: bats (`BP178`) burst out of the belfries. The Holy Week procession
  (`BP180`, sixteen women with candles at 0.8) goes by behind the plaza at a walk, west, for about two and a half minutes. Martí was in
  Cabo Haitiano 6–9 April 1895, and Easter fell on 14 April, so this is Holy Week (*Verify* what the town did then). A cat sits on the
  roof he is making for and runs off as he comes. Leaves fall from the laurel; bougainvillea hangs swaying in front; mist lies low.

**El muelle (19200–21600).** A slip of harbour water cuts the waterfront.
- **Its west side is shaped as the Yaque's bank is**, which is what lets a floating thing in and a man out. The quay at 660 runs down a
  slipway onto a shelf at 712 under 40 of water (the shallows, 20017–20240). Then comes the deep to 20640, and the east wharf, raised to
  560, 112 over the water, out of a swimmer's reach.
- **The cayuco** (`BP181`, floating pushable, `Steers` false) lies moored afloat over the shelf. Waded to and shoved east, it is afloat
  at once, the current takes it, and it comes to rest against the wharf's wall. He jumps onto it from the shelf and from its bow onto
  the wharf. Proved end to end.
- **The rope** from a guásima's limb (`BP140`, as on L3's hillside) hangs over the deep. Caught from the moored cayuco, it lets him
  go onto the wharf when he releases at 51°–54°; released earlier, he drops back onto the cayuco or into the water.
- **No strand.** Fallen in, he drifts back to the shelf and wades up the slipway. Proved. Moored where it is, the cayuco cannot be
  jumped from to the wharf (310 short), so shoving it out is a real step.
- **Behind and alive.** The harbour far off (`BP182` at 0.6, Picolet's point and its fort, sloops at anchor), the mornes over it, two
  sloops moored at 0.85 with their lanterns lit, a pelican on the wharf and one on the quay's barrels (`BP179`), fish leaping in the slip.
- **Tried and dropped, and why:**
  - A quay wall straight down into the water: the cayuco tipped over the lip and wedged against the wall.
  - A steep slipway onto deep water: its nose wedged at the foot.
  - A slipway with the cayuco up on the quay: its box rests on the lip while its picture leans down the slope, and he walks against
    the box.
  - Only the Yaque's profile, a gentle slope onto a wadeable shelf, floats it; so it now starts moored on the shelf.
  - An iron ladder for getting out of the water: the drift parked him in the wall's face and the climb wedged him under the quay's
    edge. The shelf replaced it.

**The whole town, dressed.**
- **Far:** the mornes behind it (`BP165`/`BP166` at 0.4, 4000 apart, placed high enough to stand in front of the coast backdrop's dunes)
  with the Citadelle on a peak over the plaza (`BP167`, *Verify* that it is seen from the Cap). Taken out 2026-11-04: backdrop `0010`
  has its own mornes (3.4, *Far props taken out*). The Citadelle is in 0010's night sky since 2026-11-05. A night haze span (`#AEB4C6`) and a mood
  (colour 0.8, mist, vignette, no shaft of light).
- **Behind:** houses at 0.8 between the churches (`BP169HOUSEPLAZAB`, `BP019`), plátanos at the town's edge, his palms in the plaza.
- **Light:** twelve street lamps (`BP174`), lit.
- **In front:** washing on lines across both watchers' streets (`BP176`) and bougainvillea (`BP175`), hung from above the view, swaying,
  printed only half to the key ink so they keep their colour.
- **Life:** cats on the chapel at the town's edge and on a church in the second street (`BP177`).

**Run again after the move:**
- The derrick, with the rope moved beside it for the test only (`L1A.json` restored and hash-checked): the board rides up, "Nos
  embarcamos.", `ladder.down`, the lantern and the compass.
- The five reach their station at the davits; E there gives "Bajan el bote." and ends L1A into L3 and its crossing.
- The boulder and the log lie west of every shift.
- The only load warning is the hold's checkpoint, as before. Frames 16.7ms in the town.
- Strips: `bin/Verify/shots/m7/{plaza,slip,rope}/f.gif`.

**Not judged in play:**
- whether the procession reads at a glance, and how long it should take
- the laurel's root as a swing
- the cayuco's shove
- how dark the town is, with the lamps

#### Cabo Haitiano's houses, the cart, and the Nordstrand as a ship (2026-10-30)

Fabio, after playing M7: *"instead of a flying cat, let's have a couple of pigeons. There are some of the buildings that are identical
churches right next to each other... different French or Spanish colonial buildings, whatever applies historically to that town. The
sugar cart puzzle is good, but we now need to pull it or push it for too long. After the town comes a section that is all high flat
ground, one ocre with a hidden basement, and then the red one... too high, too boring."* That last stretch was the *Nordstrand*: its
three stand-in boxes (`PR186`–`PR189`) did not read as a ship at all.

- **Pigeons, not cats.** The cats sat on `Perch`, which flies off when startled. Each is now two pigeons (`BP197PALOMA`, from
  `tools/ballpen/town.py`): on the plaza house's roof, on the little house at the town's edge, and on the galerie in the second street.
  `cabo.py` places the last two by the house's `Id`, so a moved house carries its pigeons with it.
- **The streets are French, as the Cap was.** Haiti was French, so no Spanish. The Cap was rebuilt in the 19th century in two-storey
  houses with balconies and galeries over the walk, wooden upper floors, tiled roofs and merchants' warehouses. *Verify* the details
  against a heritage survey; the search found only travel sources. The eight churches and chapels are now one chapel at the town's edge and seven
  houses, no two alike side by side. `tools/ballpen/buildings.py` draws them: `BP198GALERIE` (an arcade under a wooden storey and
  balcony, turquesa, and `B` on brown), `BP199BALCON` (stone, iron balcony with rosettes), `BP200MAGASIN` (a warehouse with three
  great doors and a hoist), `BP201CASE` (a wooden house on a plinth, with fretwork, papel, and `B` on turquesa) and `BP202MAISON` (stone below, a jalousied
  gallery above). `l1a.py` places each one by its own drawn size.
- **The cart.** Pushing is slow: about 60px/s at a walk whatever the weight, and 120 running at `Weight` 1.6. The 1160px street took 17s.
  The far doorway is now at old x 13640 (was 14120) and the second watcher's beat ends at 13780. The cart has wheels, so `Weight` is 1.0
  (180px/s running). Proved: walking it to the doorway takes about 12s, never seen; running it, 3s, never seen. Without the cart he is
  seen at all seven start timings, so the cart is still needed.
- **The Nordstrand** is `tools/l1a/nordstrand.py`'s, laid after `cabo.py` in final coordinates. The art is `tools/ballpen/ship.py`
  (`BP203`–`BP225`); `l1a.py` no longer builds any of it. It follows the camera lesson: go down first, then climb.
  - **The quay steps down** from the street (660) at 22340–22620 to a landing stage at the water (940). The view sinks there (a `Deeps`).
    CD's ground reaches 1320, so no strip shows under it. The barrels stand at the head of the steps.
  - **The derrick is on the stage.** The board lifts him 378px to the forecastle (560), past the ledge catch's ~300, so the rope is
    really needed. The mooring hawser runs from a bollard up to the hawse. The rope ladder comes down the bow 6s after `crane.run`.
  - **The decks are on the town's line:** forecastle 23200–23900 at 560, the fore well deck and the waist to 26400 at 620, the open hatch,
    the thin deck over the hold to 28000, the hold ladder's opening, then the poop at 560 to the taffrail at 29700.
  - **It is drawn as a ship:**
    - a black riveted hull with portholes, scuppers and a waterline, the plumb stem and the anchor at the bow
    - the deckhouse with the wheelhouse lit, the lifeboat on its roof and the funnel smoking (an `Emitter`)
    - two masts with stays, a gaff and a furled sail (a *vapor velero*), masthead lanterns lit
    - ventilators, the steam winch, the windlass, the davits with the boat, the helm and the 1895 German ensign
    - the near rail drawn in front of him (`FrontTexture`)
  - **What he can do:** climb the deckhouse's ladder (or ledge-catch it) to the bridge deck (the lantern no longer hangs there; see the item chain in 3.4a). Climb a rope
    ladder up the foremast to the crosstrees. The hold is the same puzzle as before, under the after deck: its far wall is `BP225HOLD`
    (ribs, stringers, stowed bananas), and a third fruit crate stands on deck by the hatch, so it can be shoved down.
  - **Life:** two sailors with a lantern go aft (a `Flock` that `Walks`, behind the deckhouse); pelicans on the bollard and the
    forecastle rail; tackle sways in front.
  - **Engine: `Bare`** spans in a level stop the near grass layers drawing there, fading out over 400px at each end (`Level.GrassAt`).
    Without it the chapter's grass grew in front of the deck.
  - The night, the haze and the far mornes and harbour now run past the stern.
- **Proved on the Verify build** (rope moved beside the board for the test; `L1A.json` restored and hash-checked):
  - The board braked until E with the rope, then the ride up, `ladder.down`, and `aboard` on the forecastle.
  - Running the deck from bow to poop, jumping both openings.
  - The hold: out by a crate pushed to the poop's bulkhead, and no reach of the ladder without one.
  - E at the davits gives `boat.lowered` and ends L1A into L3's crossing.
  - No new load warnings.
- **Not judged in play:** the 7s ride up, how dark the hull reads, and whether the foremast climb wants something at the top.

#### Milestone 8 — Montecristi in the recipe (2026-10-30)

Fabio, 2026-10-30: *"in L1a, let's improve and extend the initial section with the bohios. Let's keep using the idea we had done in L1b
with the foreground and the tall trees ... Moving parts in the back, puzzles, the ballpen and colors. Let's apply to early L1A. Gumbo
limbo trees and other trees from the area."* Montecristi was Gómez's house and two copies of it on bare sand. It is now the dry forest of
the Línea Noroeste, 3200px longer, with a physical crossing at a goat corral.

- **Built by `tools/l1a/monte.py`, laid by `l1a.py` last.** After the town and the ship are laid, `east(level, 1600, 3200)` moves
  everything at or east of 1600 by 3200 (`east()` now also moves `DriftTo`, `Moods`, `Hazes`, `Bare` and `Emitters`), then `monte.lay`
  puts in the new ground and dresses 0–7900 in final coordinates. The art is `tools/ballpen/montecristi.py` (`BP232`–`BP262`); the
  ground is `art/ballpen/plans/L1_batey.json` (`BP226`–`BP231`). Rerun `art.py` then `l1a.py`, as before.
- **Everything east of 1600 is 3200 further east:** the town 4800, the shore boulder 7500, the Yaque 8000, the plaza 16800, the
  waterfront 22400, the *Nordstrand* from 26400, the davits 32130. Checked: every old object moved exactly 3200 and nothing else changed
  but the two below.
- **New places:** Gómez's yard 0–1600 as before; **el batey** 1600–3400 (the bohío with its portal at 1720, the cocina at 2560, the ox
  cart at 2920); **el corral** 3400–4800 (the hedge 3420–3760, the almácigo's trunk at 4010, the aljibe at 3790); the town 4800–6400;
  the shore 6400–8000.

**The corral crossing.** A living fence of tuna and sprouted almácigo stakes (`BP243HEDGE`, `Hurts` 10, passable, 340 wide) stands
across the path: a running jump clears about 320 and lands in it. Inside the corral an almácigo leans west over it with two limbs.
- **The liana** (`BP128LIANACORD`, 230 long) hangs from the socket at the end of the high limb, pivot 3300,172, its end 200 over the
  ground just west of the hedge. A standing jump with A at the hedge's edge catches it, and he hangs clear of the cactus. Pumped, released
  at about 39° east he catches the low limb's edge and pulls up onto it.
- **The low limb** (`BP238LOWLIMB`, one-way, top at 300, 3340–4000) is 340 over the ground, out of reach from it. **The cart**
  (`BP254CARRETA`, pushable, its bed 128 high) pushed east about 250px puts its bed under the limb's west end; from the bed's east end a
  running jump catches the limb. Proved at three take-off times 0.2s apart.
- He walks the limb east and drops off its end at the trunk, past the hedge. Or he drops through it (Down + Space) onto the aljibe's top.
- **Through the cactus** costs one or two blows (10 each), as L3's thorns do; it never walls him in.
- **Back west:** onto the aljibe (150 high, a ledge catch), from its top a jump catches the low limb, walk it west, drop beyond the hedge.
  Proved. No order strands him: the cart can only be pushed into the hedge by walking through it, and both sides always have a way.
- **Negative:** a running jump from the ground under the limb gets his head to about 360, never near the limb at 300, and falls into the
  hedge. Proved.

**The recipe, everywhere in Montecristi:**
- **Tall trees in front:** almácigos (`BP232`/`BP233`, sinuous so the repeat meets, copper bark peeling to paper) at 1.25 and 1.5, about
  one a screen at each, kept off the cart's push and the corral; more at 0.75 and 0.85 with their crowns above the view. Each on rojo,
  brown or crimson.
- **Behind:** almácigos (`BP235`, leaves stacked on turquesa), guayacán in flower over the Manifesto's table (`BP240`, flowers stacked on
  papel), cardones (`BP241`/`BP242`), cana palms (`BP246`), bayahonda (`BP247`), tuna (`BP244`), uva de playa at the shore (`BP248`),
  the stake fences (`BP259`, sprouts stacked), El Morro far off over the bay (`BP249`, depth 0.42, placed so it is gone before the
  river's dip shows its foot). A far band of hills was tried and dropped: it washed out the backdrop's coloured dunes.
- **In front, swaying:** maguey with its flower pole (`BP245`), cana fans hanging from above (`BP260`), washing at the batey.
- **Moving behind him:** smoke from the cocina (an `Emitter`), a man leading his donkey along the far track (`BP252`, a `Flock` that
  `Walks`), frigatebirds over the bay (`BP253`), cotorras out of the corral almácigo, goats that run off the path, goats grazing in the
  corral, hens that run, the *Brothers* rocking at anchor (`Sway` 0.8), leaves and dust.
- **Buildings:** the bohío with its portal (`BP257BOHIO` on papel, `B` on ocre; Gómez's neighbour in the town is now the ocre one), the
  cocina (`BP258`), the aljibe (`BP255`, its coping `BP256` the one-way top). Gómez's house stays the only tiled one.
- **Spans:** a dry-season mood over 0–7700 (colour kept, mist 0.22, glow 0.35, no rain, motes 0.3) and a dust haze `#E6D6B8`.

**Engine:** `Runs` on a `Perch`: frightened, it runs off along the ground at its height, the last two frames its gallop (goats, hens). A
negative `Startle` never takes fright (the corral's goats).

**Checked:** `floats.py` clean; frame time 16.7ms in the batey; no new load warnings (the hold's checkpoint, as before); the log still
floats at the Yaque; E at the davits still ends L1A into L3.

**Not judged in play:** whether the corral reads as a crossing at a glance, the swing's feel at 230, how hidden the cart's use is, the
goats' and the arriero's size, and whether the dust mood suits the opening.

#### Milestone 9 — L1's second half: the deadfall and the tall forest (2026-11-01)

Fabio: *"postpone the night a bit, and add around 2000px more of similar stuff to what we already had in L1 (trees, a pressure plate that
releases a log hanging from lianas that then falls and could hit the player if he is in the wrong spot, but it is also needed to pass a
pit), then let's introduce an area of tall trees using the species from the area, but following exactly this dark forest in The Nightmare
Before Christmas"* (two shots in `E:\DVLPMNT\Rotonda2x4\Temp Images\game refs`). Running log: `L1_PLAN.md` in the repo root.

- **Built by `tools/l1a/road.py`, laid by `l1a.py` last:** `east(level, 15200, 5200)` opens the road where it met the town, `road.lay`
  fills it. The cut moves to 20400 (`CUT = road.AT + road.W`), the item gates to 19500–19740; their put-back is still the hut (13200).
  L2 rebuilds byte-identical. Art: `tools/ballpen/forest.py` (`BP280`–`BP294`); ground: `art/ballpen/plans/L1_woods.json` (`BP295`–`BP300`)
  and `L1_forest.json` (`BP301`–`BP306`), the forest's face and top combed and swirled by `forest.floor`/`tread_floor` after each build.
- **The woods road, 15200–17200:** Montecristi's dry woods again (almácigos front and back, guayacán, bayahonda, cardón, cana, tuna,
  maguey, cotorras, leaves, dust), then **the deadfall**: a ceiba on the pit's west lip (`BP290`), its bare limb east over the pit; the log
  (`BP291`, 300 wide, a hung pushable, `Hurts` 30 while falling) on two lianas (`BP292`, gone on the signal; `BP293` torn ends appear)
  over the pit's deep end, 16660–16960; the trip board (`BP294`) a plate volume across the pit floor's flat part, 16540–16720, its east
  end under the log. Dropped onto with care from the lip he lands west of the log; leapt onto running, under it. Treading it fires
  `deadfall.trips` (once); the log drops in about 0.4s **into** the pit, and lying on its floor it is the step up the east wall.
- **The pit, 16500–17100:** 600 wide; a flat floor under the west wall (262, he climbs back out), then sinking to a 352 east wall that
  only the fallen log puts in reach. A wall must be one clean face.
- **Redone the same day** after Fabio fell into the pit under the hung log and was stuck: the first log (600) landed across the lips and
  sealed the pit over anyone in it. It now falls into the pit, never across it.
- **Engine, from the same play:** the ledge catch took the pit floor at the foot of the east wall as a ledge, since `IsClear` reads only
  the ground's line and called the spot past the wall, inside the earth, clear; the pull-up put him in the ground and he fell under the
  world. `Level.IsUnderGround` now refuses it. And a pushable landing on a body standing under it pressed him down through the floor;
  `PushableObject.ResolveVertical` now puts a standing body out to the nearer side instead.
- **The forest, 17200–20400:** after the film. Straight trunks at every depth: far trunks at 0.62 (`BP280`) and back ones at 0.78 (`BP281`)
  washed toward `#2B1A10`/`#4A3020` by `HazeColor`, so they stand dark; far rows of bare forked crowns (`BP288` at 0.42, `BP289` at 0.55),
  placed so none is in view over the deadfall and none crosses the cut; trunks at 0.9 and on his line on flared feet; dark trunks in
  front at 1.25 and 1.5 (`Darkness` 0.4-0.7 so the bark still shows). The glow is a haze span `#D7893A` and a mood with its mist at 0.95;
  low mist bands; no grass (`Bare`, on to the loma's camp); the floor's top face ocre, combed, with each trunk's shadow long across it.
  Cotorras going over, bats near the end.
- **Varied, 2026-11-03** (Fabio: *"most of the trees look very similar. Let's use my ribbed (ballpen) style a bit more"*): one drawing per
  trunk, `forest.py` `SPECIES`/`COLUMNS` (`BP311`–`BP333`). On his line a ceiba grey and thorned with a collar and a broken ribbed limb, a
  caoba in scaly plates, an almácigo crimson and leaning, a jagüey netted with his ribbed conduits, a great ceiba wound with a ribbed liana,
  a young trunk grown as the conduit itself; three more at 0.9; ribbed, leaning and netted back trunks among the old ones; a jagüey and a
  liana-wound ceiba in front. `road.py` names each trunk's drawing (`LINE_TRUNKS`, `MID_TRUNKS`), spaced unevenly, a pair here, a gap there,
  a dead snag (`BP334`) in one gap. A few of the first trunks (`BP282`/`BP284`/`BP286`/`BP287`) stay among them.
- **The seam** where a trunk's repeat meets its foot is gone: a foot's sheet entry takes `TopFrom: [trunk, 64]`, so `build.py` fades the
  trunk's own first rows into the foot's top (mixed premultiplied, or the clear pixels darken the join), and the foot's pipe follows the
  trunk's line through those rows. Far trunks stand every 70 in the first screens, which hides most of the backdrop's hills there.
- **The night** starts at 20500 since Milestone 10 (19200 after this one, 14200 before); Cabo's moon mood and haze, and its first morne,
  move east with the town.
- **Checked by trace:** dropped in at a walk he is not hit, the log lands, he hops on it, walks it east and catches the east lip into the
  forest; standing under it he is hit and put aside, not through the floor; walking on under it he is hit; a running leap clears the
  board, the log stays hung, and walking back west over the board drops it behind him and the same solve follows; with the log taken out,
  seven running jumps (Shift) along the floor all stay in the pit; out by the west wall with the log down. The forest walked end to end on
  the ground, the gates still putting him back at the hut. Shots at 16380, 18200 and 19300. No new load warnings.
- **Not judged in play:** whether the board reads as a trap before it is trodden, the log's picture leaning on the slope while its box
  stays flat, the forest's density and its colour, a little of the backdrop's hills still showing at the deadfall's end.

#### Milestone 10 — la loma: the carboneros' camp and the first sight of the cape (2026-11-03)

Fabio: *"go with the proposal, let's add all of that after the forest"*: the forest thinning at dusk, a rise with the first sight of Cabo
Haitiano's lights, one physical puzzle with more than one way through and nothing that strands him, a hidden page, the night falling just
before the town. Running log: `L1_PLAN.md`, part two.

- **Built by `tools/l1a/loma.py`, laid by `l1a.py` after `road.py`:** `east(level, 20400, 3000)` opens the road where the forest met the
  town, `loma.lay` fills it. The cut moves to 23400 (26400 since Milestone 11), the gates to 22500–22740 (put-back still the hut). L2 rebuilds byte-identical. Art:
  `tools/ballpen/carbonera.py` (`BP338`–`BP346`) and `forest.py` (stumps, cut wood); ground `art/ballpen/plans/L1_loma.json` (`BP350`–`BP355`).
- **The forest's edge, 20400–20900:** the last trunks, the carboneros' stumps (`BP335`/`BP336`) and stacked wood (`BP337`). The carboneros
  are the ones who hung the deadfall.
- **The camp, 20900–21560:** the kiln (`BP338`, an earth dome with a ribbed chimney, behind at 0.96, smoking from chimney and vent), the
  lean-to (`BP339`), sacks, and **the stump** (his `Stump01` at Scale 0.7, pushable, 101×133, Weight 1.2) at 21100; until 2026-11-20 it
  was a charcoal cart (`BP341CARTSACKS`), but Fabio wanted one cart in the chapter, the batey's.
- **The face, 21560:** 344 high (top 304), out of reach from the ground. The top is flat for 160px past the lip: when it rose 6px east the
  ledge catch's stand box cut into the ground and every catch was refused. **Two ways up:**
  - Push the cart about 340px to the face, jump onto it (130 is inside a standing jump), and from it jump at the wall: the catch takes the lip.
  - **The jagüey's root** (`the jaguey root`, `BP128LIANACORD`, 230 from the west limb's knot at 21320,166): caught from the ground by a standing
    jump with A, pumped Right/Left 1.2s each; let go anywhere from the second Right on and he lands on the top.
  - Back down is a drop off the face. The cart can always be dragged back; the root always hangs.
- **The lookout, 21560–22060:** the jagüey (`BP342`, its crown `BP346` stacked on turquesa, above the view) on the top. **The page:** up its
  hanging roots (`BP344`, climbable) to the high limb (`BP343`, one-way, top 106), where the carboneros' box (`BP1931CRATESPINE`) sits; pushed
  off either end it breaks (`BreaksOnLanding` 180; off the east end it drops 213) and the page `trees` is at 22250. Its text is from
  *Nuestra América* (1891), not the diary, and marked Verify: *¡Los árboles se han de poner en fila, para que no pase el gigante de las
  siete leguas!*
- **Cabo Haitiano's lights** (`BP345CABOLIGHTS`, three copies, each glowing at one cluster of windows): the view only rises about 85px on
  the loma, so depth cannot hide them. At depth 0.75 and x 22050 the face covers them from the camp, and they come out over the far slope.
  Taken out 2026-11-04 with the new backdrop: their foot floated over its hills (3.4, *Far props taken out*); back in 0009's
  LayerNight on 2026-11-05 (3.4, *The night is in the sky*).
- **The night** starts at 20500 and is full on the far slope; the forest's glow ends at the camp; Cabo's moon mood and haze start at 21400.
  Checkpoints at 20700 and on the top at 21920.
- **Checked by trace:** the cart pushed to the face, onto it, lip caught, onto the top; the root released at 4.3–5.3s always lands on top,
  at 4.1s short; seven jumps at the face, walking and running with Shift, never catch; the climb, the limb, the box broken and the page
  taken; the gate puts him back at the hut without the Manifesto. Shots across 20550–22300. `floats.py` clean. No new load warnings.
- **Not judged in play:** whether the root is too generous (two pumps take it past 90°, and at the widest his feet dip about 13×26px into
  the lip's corner for a moment); the page's text; the loma as one large ochre block; the lights' strength; the smoke; the grass back on at
  the camp.

#### Milestone 11 — the garita: the map on the wind (2026-11-03)

Fabio: the wind taking the Manifiesto at the start was *"too soon for that kind of pressure. I dont even think the manifiesto should be
what flies. Maybe the map. And make it a requirement same as the compass. But not the manifiesto. And the wind thing for the map, should
happen later, not at first open scence of the game"*, and *"let's keep extending L1 to the right of the trees"*. Running log: `L1_PLAN.md`,
part three.

- **Montecristi:** the Drift, its line and the `manifesto.behind` hint are gone. The Manifesto lies on the table, taken in passing, and
  nothing asks for it. Mercier's door in L2 opens to E alone (`mercier.shut` gone, Lola's line changed). L2 changed only there and in `Carries`.
- **Built by `tools/l1a/border.py`, laid by `l1a.py` after `loma.py`:** `east(level, 23400, 3000)` opens the road where the loma's far side
  met the town. The cut moves to 26400 and the gates to 25500–25740. Art: `tools/ballpen/guardhouse.py` (`BP356`–`BP362`); ground
  `art/ballpen/plans/L1_border.json` (`BP363`–`BP368`). `border.lay` moves `cabo morne 0` on with the town, as `loma.lay` did.
- **23400–24100:** the road at night, off the loma: cana palms, a bayahonda, cardones, magueyes in front, bats.
- **The garita, 24100:** the border post on four posts, a plank hut under guano on a deck 300 over the road (`BP356GARITA`, its farol
  glowing under the deck; `BP357GARITADECK`, one-way, 24128–24400; the ladder `BP358GARITARUNG`, climbable, on its west side). Empty at
  night. **The map** (`BP362MAP`, item `map`, *El mapa: El camino hasta el Cabo, a lápiz.*) lies on the bench under the deck. As he passes
  24190 a `Drift` (`the map on the wind`) lifts it (*El viento se lleva el mapa.*) to the dead guásima's limb; `map.caught` shows the pickup
  at 24770.
- **The dead guásima, 24900** (`BP360GUASIMA`, grey, bare forks, a ribbed hose from a split): its limb (`BP361GUASIMALIMB`, one-way, top 306,
  24620–24920) is 354 over the road, out of reach from the ground. **Two ways up:**
  - The ladder to the deck and a running jump off its east end (a gap of 220): he lands on the limb.
  - **The water barrel** (`BP359BARREL`, 84×112, pushable), standing west of the ladder at 23990: pushed about 540px east under the deck to
    the limb's tip, he jumps onto it and from it catches the limb.
  - Down is a drop. The barrel can always be pulled back, and the ladder always stands. Past the tree without the map, at 25160:
    *El mapa quedó en la guásima seca.*
- **Checkpoints** at 23900 (the map's put-back) and 25300.
- **Checked by trace:** the opening walked with the Manifesto taken and no wind; the map lifts at 24190 and settles at 24800,274; the barrel
  pushed to the tip, onto it, the limb caught, the map taken; the ladder climbed and three running jumps off the deck (3.15s, 3.3s, 3.45s)
  all land on the limb; three running jumps from the ground under the tip never catch; the hint; the gate without the map puts him back at
  23900, with it `road.has.map` and on to the oar's gate; Mercier opens to E in L2. `floats.py` clean. No new load warnings. Shots 23250–25000.
- **Not judged in play:** whether the deck jump is too easy (with Shift every take-off tried lands on the limb); a player who runs up the
  ladder and off the deck before the map settles passes under it and has to come back for it; the stilt house as a border post (*Verify*
  against what stood on the road in 1895); the map's drawing.


### 3.4 Chapter 3, La Playita (L3; L1B until 2026-11-01) — the skeleton

**Split 2026-10-25: this was `L1.json`, and is `L1B.json` whole, less its water** (see 3.4a); `L3.json` since 2026-11-01. The
crossing's water, the boat, the two pieces of wreckage, `rudder.lost` and `moon.rises` are gone.
`the cove` (`PR073`–`PR075`, from `tools/inland/cove.py` on `inland.build`) fills 18960–20433 with
stony ground from the foot of GRS07's last rock to the beach, with a checkpoint at 19400. The creek
at 24066 is a dry arroyo now: its water is removed, and its bed walks both ways at a run. That coast,
Imías and Cajobabo, is the driest in Cuba. The passages below on the crossing, rowing and the water
are history: the engine still has all of it, and no level uses it.

**Renumbered 2026-10-21: this was `L8.json`.** The landing is where Martí's journey and the game
begin, so it became L1, and the rest moved up one. **Renumbered again the same day** (Fabio) so file order is play order: Dos Ríos
L2, Enceladus L3, Hyperion L4, Iapetus L5 (L21 to L24 since 2026-11-01). Level names in this document were rewritten to these numbers throughout, older passages
included, and again on 2026-11-01 (3.4a); "chapter 08" in the history below means this chapter.

`L3.json`. **It was the balsero crossing of the Florida Straits and is now the landing at Playita de
Cajobabo, 11 April 1895** — Fabio's change, and the right one. The Straits was thematic: one of the
anachronistic chapters, and it touched Martí's own life nowhere at all. The landing is the one
crossing that is his, it has a **primary source in his own words**, and it bookends the game's
opening — he lands on 11 April and dies at Dos Ríos on 19 May, five and a half weeks later.

The beats come straight out of the `Diario de campaña` (*De Cabo Haitiano a Dos Ríos*) and are what
the chapter is built on: heavy rain pushing off, the rudder lost, him on the bow oar at forty-two,
*"La luna asoma, roja, bajo una nube"*, *"Arribamos a una playa de piedras"*, and last out of the
boat bailing it — *"Salto. Dicha grande."*, which is the card's epigraph.

| x | Beat |
|---|---|
**Since 2026-12-06 everything east of 1580 is 5000 further east in the game** (`playita.e()`): Fabio asked for a few screens of
Cuban beach before the terrace. The x below are the old ones unless a row says otherwise; add 5000 past 1580.

| x | Beat |
|---|---|
| 0 | The beach in pen (2026-11-30), from the world's west edge at 0; the crown rock is gone |
| 780 | `PlayerStart`, on the flat at the foot of the fallen log |
| 1580-7300 (game x) | The Cuban beach (2026-12-06): dunes (`DU` 1580-3000), the wet sand (`WS` 3000-4700, crab holes), the sand hole 4700-6520, the last rise (`EA`); uva caletas thick on the dunes, his coconut palms, the mangrove in the hollow between the dunes (BP1422/1424), sandpipers feeding on the wet sand at 1600 and 3990 (BP1430-1432, the Pigeons creature on its own rig), palms behind the plane. Pieces BP1410-1421, `tools/ballpen/playita.py` and `shorebirds.py` |
| 6420 (game x) | Checkpoint, past the hole's east rim |
| 3420 | Checkpoint, west of the lift — 3700 was inside the lift's column |
| 3600 | The lift, dead while the crate stands on its deck; see *The lift out of the steam* below |
| 3934 | ~~Where the moon comes to rest~~: the moon is gone (2026-12-06, Fabio) |
| 4080 | ~~The plate, under the neck against the face, with the wedge standing on it~~: the plate is the deck itself since 2026-12-06 |
| 4900 | Checkpoint, on the slope after the neck, so a crate lost in the gully costs a short retry |
| 5000 | ~~`the crate`~~ gone 2026-11-30 (Fabio), with the bone: see *The bone* below |
| 5546 | The terrace's own peak (2026-11-30): a groove narrower than him, then the cliff's lip at 5597, 179, one jump up |
| 6990 | Checkpoint, at the foot of the valley wall |
| 7165 / 7345 | The pulley: `near car` and `far car`, wheel above at 7315 — see *The rock* below |
| 7475 | `the rock shelf` with `the rock` on it |
| 8526 | GRS05, then GRS06 at 12045 and GRS07 at 15496 — see *After the guitar* below |
| 9240 | The heavy plate on GRS05, `MinWeight 1.8`, publishing `stump.breaks` |
| 9390 | `the stump`, unjumpable until the rock is on the plate |
| 9700 | Checkpoint, past the stump |
| 10750 | The vulture, high over GRS05; wakes on screen and follows him for eighteen seconds — see *The vulture after the stump* below |
| 10880 | The guao, at the foot of GRS05's boulder — see *The guao and the live wire* below |
| 12120 / 15100 | Checkpoints |
| 14150 / 14210 | The wire rig and the live wire, at the run-up to GRS06's second pit; gone since 2026-12-11 (Fabio's ask), `tools/levels/l3_shore.py` takes them out |
| 18960 | `the cove`, where the crossing was until 2026-10-25; checkpoint at 19400 |
| 20431 | *La playa de piedras*; coconuts, shells, a crab and a conch lie on it |
| 22631 | The shore past the crab: dunes and a second crab colony, the dry arroyo at 24031, the stones at 24771 |
| 26429 | Inland: the grove, the hollow (the cenagal, 30130), the hillside (the outcrop and the thorns, 31560), the ridge (the wall and the gate, 33130–33980) |
| 34429 | The farm: the yard and its dog (35029), the rail over it, the bohío; E at its door ends the chapter (2026-10-25; `landfall` is gone) |

`CombatEnabled` false, and **the water runs against him at 26px/s** — the diary records they lost
the rudder and had trouble holding their direction, and a current is what turns a swim into a
crossing.

**The rock at 4213 closes the chapter on foot, and the walk that said otherwise was standing inside
the terrain.** For a while this chapter did reach `landfall`, by two jumps caught at the top of the
arc: one from the floor by the face onto the shape's own *underside* at about 4025, and one off that
onto the crest. The underside was never ground — it is the inside of the neck, and the body walking
it had the piece drawn above and below it. That is fixed (see 3.1), and with it the only way over
the rock is gone. The walk east ends at 4162 with his shoulder against the face, which is where it
was always said to end.

**What was wrong was the measurement, not the level.** `--tap` held every key for six frames, and a
jump here is variable: a press cut that early clears **98px**, and a press held out clears **140**.
Every gap in the chapter was being judged against a jump 42px shorter than the one a hand can make,
and the walk east that "ends at 4162" is a walk that could not jump. `--tap Space:24:14` is the
house setting for anything with a gap in it; six frames is still right for a mash.

Three things are still wrong here, and all three are level design rather than physics:

- **The climb is unmarked and the miss is fatal.** Nothing says the underside of the shape can be
  stood on, and the hollow east of the face is open to `DeathY`. The checkpoint at 3700 is close,
  which is the only thing keeping it fair.
- ~~**The player walks off the top of the world**~~ The chapter sets `TopY: -600` and the camera
  rises to follow him, so the band above y 0 over both peaks is in frame now.
- ~~**The terrain is placeholder.**~~ Redrawn 2026-11-30 (Fabio): the guitar halves are a seboruco
  terrace and cliff in pen (`BP1045TERRACE`, `BP1047CLIFF`) on the same Position, Scale and walk lines,
  so every puzzle here stands; the headstock is the lip of a wave-cut notch, the gully a cleft. The
  dome over the dip at 7886 (the guitar's head) is gone with its picture. The crown rock, the fallen
  log's head, hump and boulder are gone: new beach from x 0, the log kept only round the boat. The
  chips are out of L3, and the pulley is redrawn with a frame. `tools/ballpen/playita.py` draws it,
  `tools/levels/l3_playita.py` lays it. The gully can still be crossed without the crate, by a ledge
  catch on the far lip (5544): proved the same on the file before the redraw.

#### The lift out of the steam (2026-12-06)

Fabio: "remove the first big moon from L3 and change that beat a bit. The platform that rises should rise out of steam or something
after he moves a crate. Today the whole beat seems disconnected and confusing." So the moon is gone, and the beat is one thing on
one spot:

- **The crate stands on the lift's deck** (`the wedge` at 8750, game x), and the plate is the deck's own top at rest
  (`Requires: Pushable`, `lift.stop` on enter, `lift.run` on exit). Off the deck either way, the lift runs; back on it, it stops.
- **The deck is iron over a fissure in the sand** (`BP1426LIFTDECK`, `BP1427LIFTVENT`, drawn in `playita.py`). Two thin leaks
  steam out of the fissure always, so the ground reads as alive; on `lift.run` three columns burst (3.4s) and the deck rises out of
  them.
- **2026-12-11 (Fabio: "let's that smoke look more like steam, there is too much smoke there. What lifts should be something more
  appropiate and better drawn. The crate should be like an old bigger crate that floated away from a ship"):** the emitters are
  `Steam` (a new `ParticleShape`, a soft white patchy puff, `Images/0002PE/12STEAM.png` by `tools/media/steam.py`): two thin leaks
  at the slab's ends always, and two gusts at its quarter points on `lift.run`, fewer and lighter than the smoke was. The deck is a
  seboruco slab (`BP1426LIFTDECK`) on an iron ram (`BP1428LIFTRAM`, `MovingObject.Ram`/`RamFoot`: only as much of the ram shows
  as has come up out of the ground) rising out of the fissure (`BP1427LIFTVENT`), its near lip of stones and the ram's collar
  over it (`BP1429LIFTLIP`). The crate (`BP1936CRATESEA`, Scale 0.25 of a 4x print, 118x98) is a big old ship's crate, hoses with
  suckers round it, barnacled, sargassum on it. The whole lift moved 35px west (`LIFT = e(3565)`), since shoving the
  crate off the east end left his head under the terrace overhang and the slab turned back at 405; traced now: `--start 8600,600
  --script "Right@6.5-9.9;Right@17.2-18.6;Right@25-26.6"` fires `lift.run`, he rides to the top and climbs onto the terrace at
  8975,70. Held Right after `lift.run`, he can step onto the crate and the slab goes up without him; it comes back down for him.
- **2026-12-11, more steam** (Fabio: "We need a bit more of steam in the lift"): the leaks at [150, 300]ms, to 0.5 scale, opacity 140;
  three gusts now (a middle one), 3.4s each at [45, 90]ms, to 0.85, opacity 170.
- **Two ways, both traced:** shove the crate east off the deck standing on it, and the deck rises with him to 210 (`--start
  8480,600 --script "Right@0-4.1"` prints `lift.run` and ends at y 84); or grip it with A and drag it west off, then board the deck
  as it comes down (it shuttles). Idle on the deck, nothing runs.

The sections below are the beat's history; their moon passages describe what was cut.

#### The headstock — the first puzzle

Built 2026-10-09 as the sandbox for Zelda- and Soul Reaver-style puzzles: things the player has to
move before the way opens. The rock at 4213 is crossed from the headstock, and the headstock is
reached by Fabio's lift, which no longer runs by itself.

- **The lift is jammed.** `the lift` has `StartsOn: lift.run` / `StopsOn: lift.stop` and starts dead.
  A plate at 4080 against the face, `Requires: Pushable`, publishes `lift.stop` on enter and
  `lift.run` on exit — and `the wedge`, a crate, stands on it from the start.
- **The wedge can only be pulled.** It is in the corner between the plate and the rock face, so a
  shove only drives it into the face. He grips it with **A** and backs away; the moment it leaves the
  plate the lift runs. Shoving it back stops the lift again, so nothing here can be lost for good.
- **Then he rides up and jumps** onto the headstock, and the camera climbs with him (`TopY`).

**The plate smokes.** Nothing marked it, so nobody would think to move the wedge. Two emitters at
4078–4110: `plate leak` runs always, a thin column out from under the wedge that says the ground
there is alive, and `plate release` bursts on `lift.run`, a thick column as the lift wakes. Smoke
from the ground is the house sign for a pressure mechanism; reuse it. The burst was thinned on
2026-10-20, Fabio finding it too much: `Interval` 12–25 to 18–34 and 2200ms to 1800, about 69 puffs
rather than 119.

**The moon and the lift are two solids** (2026-10-10). The deck rests level with the floor at 686
rather than 668, so the moon rolls onto it. Rolled in from the west it arrives at ~300px/s off the
downhill and crosses the whole deck; shoved back from the east at walking pace it stops on it and
rides to the top and down again. A lift coming down onto the moon stops at its top and turns back.
Two engine rules made that true, both general:

- **A descending platform turns back at a pushable under it that is not its rider** (`BodyBelow` in
  `MovingObject`). It used to sink straight through.
- **A round body stands on a box only where its middle is over it.** It balanced on the lift's end
  with its centre 29px past the edge and rode up like that, overhanging into the headstock.

**The moon goes over the top onto the headstock** (2026-10-20). Shoved east along the raised deck it
used to meet the headstock's tip and come flying back west at −418, taking him with it. The tip's
line starts in mid-air at 3911, and once the moon stood on it, the slope sample 8px behind its middle
missed the line and read the floor 480px below as uphill. A third rule, also general:

- **A slope sample past the end of the line a ball stands on is a drop, not a slope.** Read more than
  a step below the ground under its middle, it counts as level (`ApplySlopeGravity`). The ball goes
  over an edge once its middle has passed it, which the fall already does.

The lift moved 54px east to 3600 with it, so the deck ends 3px short of the tip. Now the moon drops
onto the lip at 3840, rolls down the neck and settles at 4693 in the dip under the crest, short of
the crate. It still rides to the top from either end of the deck without catching the underside.
Proved with the lift parked at its top and the moon on the deck: `--start 3624,40 --script "Right@1-9"`.
The moon push from 3000 is identical before and after the rule.

Proved in two halves, because boarding a moving lift on the right second is a hand's job, not a
script's: the pull (`--start 3900,500 --script "Right@0-1.5;A,Left@1.5-5"`) prints
`took hold of the wedge` then `signal: lift.run`; and with the lift set running for one run,
`--start 3700,480` rides to 210, jumps to y −9 and lands on the headstock at 3950.

**The moon has no rails.** It had `MinX` 2900 / `MaxX` 3170 for a day, on the reasoning that resting
against the dead lift it would wall him in. It does not: from the bump at 3333 he jumps onto it and
over the lift to the wedge. The rails only stopped it crossing the dip, and Fabio wants it to cross.

**But it could jam the wedge, and that was a soft-lock** (found 2026-10-20). Shoved east from 3000 it
crossed the resting deck and stopped against the wedge at 3934, the wedge against the face. To pull
the wedge he has to stand between it and the moon, and the moon filled that space; a roller cannot be
gripped, and the 15px between the wedge and the face is no place to stand. He could jump the moon, but
only to stand in the air under the neck at 4163, a quirk of the face's foot, and go nowhere. (The
`rolling 35` it showed for ever was `--hold Right` handing it his push each frame, not a bug.)

**A round body can be dragged now** (2026-10-20). He takes hold of it with **A** as he does a crate
and backs away; while held it does not roll of itself or bank speed off a slope, it turns as it is
dragged, and let go it is at rest. So a moon jammed against the wedge is hauled back west, he jumps
it into the space that opens, and pulls the wedge. Proved with `--start 2850,300 --script
"Right@0-10.5;A,Left@11-14;Space,Right@14.5-14.9;Right@14.9-17.5;A,Left@18-22"`: the jammed moon is
dragged 179px to 3755, he takes hold of the wedge at 4141, `lift.run` fires, and the moon rides the
deck to the top. It also undoes the rock's old dead end against the far car (see *The rock*).

**A rising platform collects a body resting on something else.** Dragged west, the moon sat on the
floor's line at 689, 3px under the resting deck's top, and the deck rose straight through it: a
resting body was only ever asked of its own support. `CollectedByRiser` gives it to any platform
rising into its feet by up to a step, the same reach the falling path already had.

A kerb stone beside the deck was tried first and taken out on Fabio's word: too much for so small a
place.

#### The bone — the second puzzle, a crate as a step on a lift

**Gone 2026-11-30** (Fabio: "the two peaks should be climbable by jump ... with just a grout separating them, but no need for the bone or
crate"). `ledge 1`, its plate (`bone.rise`) and `the crate` are out. Past the crest TERRAIN01's line climbs on to a peak at 5546, 306; a
V-groove 70px deep and narrower than his body parts it from the cliff, whose face runs up to just under the lip. Proved: a standing jump
from the peak's edge and a running one both land on the lip; walking back west steps down over the groove. What follows is history.

Between the guitar's crest at 5252 and TERRAIN02's west edge at 5597 is a gully with no floor. The
peak's edge is at y 179; the crest is at 374, which no jump closes. The crossing is a stack: crate on
lift, player on crate.

- **`ledge 1` is a lift now**, resting level with the crest at y 378 and rising to 320. It is dead
  until a weight is on it: a plate over its deck at 5345, `Requires: Pushable`, publishes `bone.rise`
  once. The plate sits east of the bone's left end on purpose — at 5300 it caught the crate while it
  was still on the crest, the bone rose, and its side walled the crate off.
- **`the crate` starts at 5000** on the slope up to the crest. He shoves it up and over onto the bone,
  which starts the bone, keeps shoving it along the deck, hops onto it and jumps for the peak. At the
  bone's top the crate puts his feet about 58px under the edge; the bone alone leaves 151, beyond the
  140 a jump clears. Shoved off the bone's far end the crate is lost to the gully, which is what the
  checkpoint at 4900 is for.
- **The crate is the weight, not the step** (measured 2026-10-11 and 2026-10-14). The 151px margin
  above is out of date. With the bone held at its top and no crate, a running jump (Shift) along the
  bone lands on the peak for any top up to y 366, with a window of seven to nine frames from 360 to
  366. With the top at 367 or lower, every take-off, swept a frame at a time, meets the lip of the
  overhang with his head and drops into the gully. So the 48px of travel below is really 11.
  With the top at 320 the crate is still required, because only a pushable on the plate raises the
  bone, but once the bone is up it can be shoved off the far end and he crosses anyway. The crate as
  a step does not need the bone to rise at all: on the bone at rest, every standing jump off it
  reaches the peak.
- **Why not a lift deep in the gully, as first planned:** there is no floor for it to rest on, and a
  crate shoved off the crest perches on a 64° face rather than falling to it. The lift could only be
  at the crest, and there it can only travel 48px before it makes the crate unnecessary. Redrawing the
  shore is the moment to give this a real shaft.
- **The bone used to be a free way across** — crest to bone, bone to peak. It no longer is: it rests at
  crest level, and the only climb is the crate.

Proved by `--start 4850,250 --script "Right@0-8.0;Space,Right@8.3-8.6;Right,Space@9.0-9.6;Right@9.6-12"`,
which lands on the peak at final-jump times of 9.0, 9.4 and 9.8; and its negative, `--start 5200,200
--hold Right --tap Space:24:14` with the crate left behind, which falls into the gully.

**A crate steps up onto a low box as it does onto a slope.** Against a box it was allowed 4px, the
lap of a rising platform, and anything more was a wall — so tipping 5px over the crest left the crate
unable to get onto the bone at all. Up to `StepHeight` is a step now, in `IsBlocked`.

**A falling body is lifted at most half its height onto a line.** It used to be its whole height, to
catch a fast fall that tunnelled through a floor. At the end of TERRAIN02's edge, where the line
stops with no face under it, a body falling past with its head 4px under the line was lifted **143px
in one frame** onto the peak: the only reason the gully was crossable without the crate, and the
reason the first proof of this puzzle was false. Half is the house rule anyway — a line above a
body's middle is a lid. A tighter rule, "only what it fell this frame", broke the crossing run in
3.4: `--start 8300,560` spawns him 66px inside the ground, and something must still lift him out.

A crate now writes its position to `--trace` every twenty frames while it moves, as a rock does.

#### The rock — the third puzzle, a pulley and a heavy plate

**2026-12-11, the barrel, the hatch and the mast** (Fabio: "the pressure plate cannot be that rectangular image, not the exploding
trunk ... the rock should be a bit bigger, and it should be a side wooden barrel that floated away from a ship what he pushes. The
pressure plate should integrate with the ground well"). Written by `rock_beat` in `tools/levels/l3_playita.py`, drawn in
`playita.py`; the x below are the old ones, add 5000. The puzzle is as it was:

- **The rock is a barrel on its side** (`the barrel`, `BP1843BARREL`, Round, Weight 2.0), lying obliquely as L12's tala trunk does:
  its picture only its contour, its near head the `Wheel` (`BP1844BARRELHEAD`: stave ends, four boards, a brand, the tap hole), its
  staves the `Skin` (`BP1845BARRELSKIN`: rusted hoops, the bung). A seventh `SkinAxis` value, new, bellies it halfway
  (`RolledSkin`). Its box is 104 square against the rock's ~90, its box's middle where the rock's was (12700 game x).
  Fixed the same day (Fabio: "the barrell looks strange as hell, it is not cilindrical"): `SkinRound`'s second pair is the
  direction along the body to its far end (0.902, -0.431), not straight up; with up, each round was drawn as a skewed ellipse
  bulging over the head, and the contour's far end (`playita.barrel`, card now 260 wide) curved the same wrong way.
- **The plate is a hatch board off the wreck lying in the sand** (`BP1846HATCH`, the trigger's art at its 150x50, at 14236,638),
  drifted over with sand at its west end and along its near edge.
- **The stump is a broken mast stepped among seboruco stones** (`the mast`, `BP1847MAST`, 44x478; `BP1848MASTSTONES` stay). On
  `mast.falls` (was `stump.breaks`) the hatch levers it over: it topples east in 1.6s (`Topples`) and lies on the sand, 14434-14912
  at 636-680, solid; `mast.lands` shakes 8 with `smw_thud`. Its rows come after `tread 13 near`, or lying it was drawn behind the
  ground. The barrel stops against it, on the hatch, and he climbs the barrel and the mast to go on.
- Traced: `--start 12195,450 --script "Right@2.2-2.75;Space@2.2-2.6;Space@3.1-3.5;Right@3.1-5.8;Right@7.5-60;Space@28-28.4;Space@30-30.4"`:
  the barrel leaves the shelf, he pushes it to 14252, `mast.falls`, the mast lies at 14434,636 478x44, `mast.lands`, and he jumps
  over both and runs on (to the pit at 16304, from holding Right).

**Since 2026-12-14** the holes in terrains three to five (16306, 18279, 19343, 21676) are shallow dips with a floor at 890 (`tools/ballpen/dips.py`): he falls in, says "¡Caramba!" (`dip.fell` by `OnFallIn`, cue `Caramba`), and climbs out either side.

**Since 2026-12-12** the barrel is L12's ditch trunk body (`trocha.LOG`) on a heap of the wreck's crates where the pulley was (`playita.cargo`): a loose barrel rolled to its foot is the way up, a torn net down its east side the way back.

The paragraphs below are the beat's history, the rock, the plate and the stump as they were.

The valley floor between 7030 and 7648, at y 739, holds a pulley, a shelf with a rock on it and a
plank. The plate and the stump are a long push further on, on GRS05's first flat at 9240 and
9390, so the rock has to be brought over the whole of the guitar's body.

- **The pulley lifts nothing; it lets him climb.** He can only ever ride the heavy side down, so the
  cars are a staircase. `near car` hangs at 645 with `Drop 60` and `far car` at 645 with `Rise 60`.
  Standing on the near car takes it to the floor (705) and the far one up to 585, and once nobody is
  on either they creep back level at 20px/s (`Settle`). From the near car on the floor the far car is
  120 up; from the far car the shelf (485) is 100 up, and the car sinks under him at 35px/s. Measured
  from the jump off the near car: a second jump 0.7s, 0.9s or 1.1s later reaches the shelf, and at
  1.3s the far car has sunk too far.
- **Nothing else reaches the shelf.** From either car at rest it is 160 up, from the floor 254.
  Swept from the plateau, the near car and the far car, Shift held: 0 of 71 take-offs land on it.
- **The rock** (`Rock01`, `Round`, `Weight 2.0`) sits on the shelf, `GR014` at 7475. Shoved off the
  east end at 7789 it lands past the bump's crest at 7802, rolls through the dip at 7882 and settles
  at 7932 on its far side. He walks off the shelf's end into the dip behind it and pushes it up and
  over the guitar's body, across the join and along GRS05 until it stops against the stump, on the
  plate. There is no gap on the way, so it cannot be lost.
- **The plate is heavy.** `MinWeight 1.8` on a `Requires: Pushable` trigger, drawn in `GR005` for now:
  the crate (1.2) and the wedge (1.5) do not hold it down, the rock does. It publishes `stump.breaks`
  once, and the stump — `GR018`, 478px, `BreaksOn: stump.breaks`, `BreaksInto: Splinters` — goes to
  splinters. Its top is 474px above the ground it stands on. The plate lies against its west foot,
  and fires as soon as the rock rolls onto it.
  It is a board set into the ground: `GR005` at 150 by 50, its top 20px above GRS05's drawn edge,
  which runs about 30px above the collision line. Trigger art draws behind the ground, so the buried
  part is hidden, and pressed it sinks out of sight. In the guitar's dip, where it first lay, the
  guitar's own art covered it completely.
- **Nothing stops the rock rolling back west, and that is no longer a dead end.** Pushed back into
  the valley it comes to rest against the far car with him east of it. That ended the chapter while a
  roller could not be gripped; now he drags it east off the car, hops over it and pushes on. Proved
  with the rock placed against the far car: dragged 120px, then pushed over the bump and up the slope.
  A plank on the floor (`GR003`) and a 40px step in the floor's line both stopped it once, and both
  were taken out: the plank made no sense there and the step was invisible.
- **The pocket under the shelf was a trap** (2026-10-20, Fabio's screenshot). Coming back west
  after the rock, he walks down the rise into the floor under the shelf, and the far car, left high
  by the quick jump to the shelf, is 124–154px over the floor: too high to jump onto, too low to walk
  under. The rope held it there for ever. With `Settle` it comes back level, 94px up, and a standing
  jump beside it puts him back on the machine and out west (`--start 7195,450 --script
  "Right@2.2-2.75;Space@2.2-2.6;Space@3.1-3.5;Right@3.1-5.8;Right@7.5-8.3;Left@9.5-13;Left,Space@14-14.4;Left@14.4-18"`
  ends at 6753; the old build ends pinned at 7411). Moving the shelf 50px east to clear the jump was
  tried and was not needed: the standing jump clears it where it is, and the gap would have made
  the jump onto the shelf need a run.
- **Checkpoints at 6990 and 9700.** 6990 was refused from the start, until 2026-10-20: at y 560 its
  spawn body overlapped the valley wall's slope, so a death in the valley went back to 4900. It is at
  y 500 now and is adopted. 9700 can only be passed with the stump gone, so a death further on
  never puts the puzzle back. Proved: break it, die in GRS05's pit, respawn at 9700 and walk west
  through where it stood. A restart seeds `stump.breaks` rather than replaying it, so the stump is
  simply absent and does not burst twice.

Proved end to end by `--start 7195,450 --script "Right@2.2-2.75;Space@2.2-2.6;Space@3.1-3.5;Right@3.1-5.8;Right@7.5-60"`:
the cars run, the rock leaves the shelf and rolls into the dip, he walks off the shelf's east end
into the dip behind it at 7877 and pushes it east until it rolls onto the plate, at x 9144, and
`stump.breaks` fires. Holding Right through the drop at a run lands him on top of the rock instead,
and he runs on past it; he has to come back over it to push.

**Everything was too close together at first.** The plate sat in the guitar's dip and the stump
on its body, a screen from the shelf. Moved to GRS05 on Fabio's word, 2026-10-14.

**The rock rolled itself in at first.** With the shelf 70px further east it landed on the bump and
rolled into the dip unaided, so pushing it was nothing. The shelf, cars and wheel moved west until it
landed on the valley side. That was while the plate was in the dip; with the plate on GRS05 the dip
is just the start of the push. **And landing on the valley side boxed him in** (2026-10-20): the rock
stopped on the rise at 7710, 46px from the shelf's end, too narrow for him, so he landed on the
rock and had to go round by the pulley to get behind it. A rock at rest stays put on anything gentler
than about 32°, because rolling resistance takes away more than gravity gives, so on the 16° rise it
never rolled clear. The whole set (both cars, wheel, shelf and rock) moved 80px east, keeping the
jumps as measured, so the rock lands past the crest, where the face is steep enough to roll it on.

**The rock shook on the shelf's edge** (Fabio, 2026-10-20). Once its middle passed the edge it began to
fall, but its body still overlapped the shelf, and the push test read the shelf's corner, 5 to 8px
above its bottom, as a low step ahead and lifted it back on top: fall, lift, fall, every five frames
for 25px. **A box wholly behind a body's middle, in the way it is moving, is one it is leaving**, and
is now neither wall nor step (`IsBlocked`), the same rule the slopes already kept. The shake had been
carrying the rock 40px further before it dropped, so falling clean it landed back on the valley side
of the crest, under the shelf's end; the whole set moved another 45px east (cars 7165 / 7345, wheel
7315, shelf 7475, rock 7655) and it lands past the crest again, settling at 7932. Rerun after the
rule: the rock solve, the wedge pull, the bone crossing and the moon push, all as before.

#### After the guitar: GRS05, GRS06 and GRS07

Three of L23's strips, with L23's surfaces and L23's spacing — GRS06 3519 after GRS05, GRS07 3451 after
GRS06 — at y 472, which puts the bottom of each image at 781. **A terrain's bottom edge must never be
in view**: the camera never goes below y 0, so the bottom of the screen is world 768, and at 454 a
5px strip of nothing showed under the ground. GRS05's first vertex is 18px under TERRAIN02's last, a
step inside `StepHeight` either way. L23 gave GRS07 a copy of GRS06's third hump, lying inside its
rocks; it is left out.

The gaps are L23's. GRS05's pit at 11306 is 235px, and a running jump from 10900 crosses it from any
take-off between 0.60s and 1.35s. With jumps mashed (`--tap Space:24:14`) a run sometimes lands in a
gap, which is the mash's rhythm rather than the gaps; from 12120 the same mash reaches `landfall`
without a death. Checkpoints at 12120 and 15100.

**The crossing moved east by 10472**, to start under GRS07's last rock: water at 18960, 71px wider
so the rock's curved face covers its edge instead of a wedge of sky showing between them; boat 19232,
`rudder.lost` 19772, the stone beach 20431, `moon.rises` 20972, `landfall` 21922, checkpoint 20672.

#### The guao and the live wire, out on the rocks

Two of Dos Ríos' mechanisms, one to a terrain and some 3,300px apart, each put where the ground
around it makes the question. Neither can be shot, since the chapter has no combat, so neither
carries `Toughness`.

- **The guao sits at the east foot of GRS05's boulder**, `PR007GUAO` at 0.7, 10880. (2026-12-11, Fabio: "the old guao plant at 15780 should be removed, the image, and all intances of it. Let's use the new spawning one": it is the `Thicket` guao now, `Stings 12`, standing no wall; L25's decorative one is gone with the image.) The boulder's
  top is a surface and the ground under it is another, 200px lower, so there are two roads past it.
  The low one walks into the thicket: two hits walking (24), and one whichever way he jumps, because
  172px of plant is more than a jump clears. The high one is the boulder: from its top, a running
  jump taken at its east edge clears the thicket clean, and one taken early lands in it. It was
  first tried under the boulder's top, where it stood in front of the rock's face rather than beside it.
- **Gone since 2026-12-11** (Fabio: "remove the electricity beat from L3"; `tools/levels/l3_shore.py`). It was so: **The live wire hangs at the run-up to GRS06's second pit**: the rig at 14150 on the rock, the bolt
  at 14210, `OnSeconds 0.9`, `OffSeconds 1.3`, as in Dos Ríos. The pit is 265px, and a run at it
  passes under the bolt. Struck, he is knocked back west onto the rock and loses 15; no
  struck run fell in. There is a pocket between the bolt and the edge, and a short run from there
  crosses, so the patient way is to slip under in the dark, wait at the brink and then jump.
  Proved by 33 runs crossing every phase of the pulse.

#### Fabio's palm

**`Palm01` is Fabio's ballpoint drawing of a coconut palm, keyed off the scan.** Alpha is how dark the
pen is against the cream paper, floored so stains and the faint horizon line drop out, and every
pixel is negro. Only the largest connected drawing is kept, which takes the scan's border and stray
marks with it. The trunk and the nut are filled with papel, found row by row between their outermost
strokes, so the dunes do not show through the hatching; the fronds stay open. Saved at half the scan,
683x942, and drawn at 0.8 to 0.9.

**It is cut by `PMNGInk drawings`**, the same way props are pressed: the scan is
`art/drawings/Palm01.jpg`, `art/drawings.json` holds how it is cut, and the PNG is build output.
A new drawing is a scan in that folder and an entry on the sheet. `Floor` and `Full` set the
darkness range the pen fades in over, `Link` how far apart strokes may be and still count as one
drawing, and each `Bodies` entry is a solid part, given as `[y, x]` guide points down its middle in
scan pixels, with a window `Half` wide either side. `Feather` fades a body in at its top, so the
trunk melts into the crown rather than stopping on a line. A drawing with no bodies is left open,
which suits anything that is all line. `ink` stays for a key plate that will be pressed; `drawings`
is for a drawing used as it is.

Four stand in L3: on the first screen behind the fallen log (737), on GRS05's hilltop (9566), on
GRS06's first rock (12108) and on GRS07's last plateau (17658). All world objects share one draw band and later in the file
draws nearer, so a palm listed **before** its terrain hides its roots behind the ground and one
listed **after** shows them. Palm 1 is before the fallen log, its roots hidden. Palms 2, 3 and 4 come
after GRS05, GRS06 and GRS07, with the root flare set at the ground's *drawn* edge, which on GRS05
runs about 55px above the collision line. How much root shows depends on how high that edge is on
screen: most of it on GRS07's granite at 547, a good part over GRS05's moss at 565, where black
on dark green reads only faintly, and just the top of the flare on GRS06's rock at 690.

#### Pulling — the verb a block puzzle needs

**Hold A beside a crate on the ground to grip it; back away and it follows.** A is already the reach
key for ropes. Without a pull, a crate shoved into a corner was lost for the chapter, which is the
one thing a block puzzle cannot afford. `PushableObject.Grip.cs`.

- **He grips whichever side the crate touches, not the side he faces.** A and a direction pressed on
  the same frame turned him round first, and the first build never took hold at all for that reason.
  He then faces it and cannot turn while holding.
- **Pulling is slow:** `PullPace` 0.55 of a walk, divided by the crate's `Weight`. No running.
- **Walking into a gripped crate is still a shove** through the ordinary push path; the grip only
  answers backing away. The pull uses the same `IsBlocked` wall and step test as a shove.
- **He lets go** on releasing A, leaving the ground, being caught or roped, if the crate is blocked,
  or if it would have to jump more than 12px in a frame — he was knocked or carried, not walking.
- **Rocks cannot be gripped**, nor floats or hung bodies: a boulder is rolled, a raft is swum.
- **Drawn (2026-10-23):** SS001SZ row 14, Push, hands pinned to the crate face, runs forward on a
  push and backwards on a pull, a frame per 9px moved. When a crate he is pushing into has not moved
  for 0.2s — a rail, a wall, too heavy — he goes to row 18, **Strain**, 0.12s a frame: the push lean
  rocking with the old kneeling gesture's locked arms and flat palms, on the same planted stance. Row 18 was
  built from the sheet's own pixels by `tools/sprites/SheetSplice strain`, which only writes the file
  if every old pixel is still there. Traced on L21's river crate against its rail at 5300.
- **Swim (2026-10-23):** SS001SZ row 19, six 158px cells, a front crawl face down and head forward,
  replacing the four loose frames that hung there (y 2918–3053, cleared; nothing else touched). Each
  frame is a Run torso on Walk legs turned an exact quarter clockwise (`Frame.QuarterTurn`, no
  resampling): the run's arms become one pulling under him and one coming over, the walk's legs a
  flutter kick. `SheetSplice swim` writes only if every pixel outside the strip is unchanged. In water
  he is laid down in it, pinned to the surface (`SwimWaterY` 82), 0.11s a frame while stroking and a
  third of that pace treading; a plunge from a height still takes him under for a moment.

**A rock now climbs a crest under its middle.** A roller's ground is read at its centre, but its
step-up was measured at its leading edge; on L3's narrow bump at 3355 the leading edge was already
on the flat beyond, the crest under its middle was never climbed, it sank into it, and the landing
search — ground at or below the bottom only — never found anything again. It fell out of the world.
`RiseOntoContact` lifts it onto the ground at its contact point after each roll step.

**A platform coming down on a body standing on something now turns back.** It used to drive him
65px into the ground and then pop him up on top of itself. Any descending platform, any chapter.

**`--script "Right@0-1.5;A,Left@1.5-5"`** holds keys between two times, for anything that has to
walk up to something and then act on it. `--hold` and `--tap` cannot sequence.

**It was a sea and it is a canal now.** Four thousand six hundred pixels of open water with its
surface at y 430 put the waterline a full 260px *above* the shore he walks in from, which reads as
the sea standing over the land; and the screen is 768 tall, so half of every frame was flat ink.
It is 1,400 wide with its surface at 620 and a bed at 768 — deep enough to swim in at 148, because
he is 146 tall and floats with his head out, and shallow enough that the bank behind it still reads.
Three floating bodies crossing it, `el bote` at 8760 and two pieces of wreckage at 9430 and 9760,
far enough apart not to jam the channel end to end.

The whole crossing reads out of one run, `--start 8300,560 --hold Right --tap Space`:

```
    player entered the water at 8488,504
    player climbed out onto el bote at 8722,445
    player entered the water at 8953,474
    player climbed out onto wreckage 1 at 9201,452
    signal: rudder.lost
    player climbed out onto wreckage 2 at 9581,452
    player left the water at 9952,489
    signal: moon.rises
    signal: landfall
    chapter L3 -> L22
```

**Settled:** the landing is 1895, so at position 8 in a list that runs forward in time it sat *before*
chapter 01. It became the opening on 2026-10-21, and on 2026-10-25 L1A (Montecristi to Cabo Haitiano)
was put in front of it.

#### Rowing, which is the chapter's verb

The first build of the crossing had no way to use the boat: the current carried it backwards, he
walked off the bow within two seconds, and the rest was a long swim — the boat visibly left behind
in the first screenshot. Two things fixed it, and the second is the one that mattered:

- **A rider drives the boat.** Standing on a floating body, his steering moves that body at 210px/s
  and he is carried with it. A boat that moved out from under its passenger is not a boat.
- **His own walk is cancelled while he is aboard.** Without this his input did both — row and walk —
  and the walk won, because a deck is 120px wide and he crosses it in half a second. `Steering` is
  kept apart from `movement` for exactly this: the boat still has to read what he asked for after
  his own locomotion has been zeroed.

The flag is set by the boat and cleared by the player as he reads it. World objects update *after*
sprites, so it is one frame late and imperceptible.

#### The water, made to look like water

**Not with a shader, and the reason is worth writing down.** The obvious move is a lighting pass —
XNA's own idiom, and `Content/Effects/Silkscreen.fx` targets `ps_3_0`, so the road exists.
It is wrong here twice over. This style has no light source; and the silkscreen pass snaps every
pixel to the nearest of five inks, so any highlight computed in a shader is quantised away on the
very next line. **A shader would spend real work producing something the next pass destroys.**

What water is here is flat shapes that move:

- **A crest of steps, not a curve.** Two sines of different lengths at different speeds, summed and
  rounded to whole pixels, sampled every 6px. The body is drawn per column from that column's own
  crest, which is the whole reason the top edge can undulate at all.
- **The crest is papel and the sea is turquesa.** A turquesa crest on turquesa water is nothing; a
  pale line on dark water is the entire read.
- **Three bands of deeper ink** at 26, 92 and 176 down, each following the swell more slackly the
  further it is. Without them everything below the first band is one empty field of ink.
- **Drifting marks in papel** on three lattices at odd spacings and odd speeds — two at round
  numbers line up into a grid and read as a pattern rather than a sea.
- **It is opaque.** Water was the one thing laid thin, and that was the mistake: a printed ink does
  not let the picture behind it through.

Only the columns inside the view are drawn, snapped to the step grid — a chapter of open sea would
otherwise draw thousands of columns a frame, and unsnapped they crawl sideways as the camera moves.

#### `--shot`, the visual half of `--trace`

`--shot out.png --shot-at 6` saves one frame after six seconds, through the same post pass `EndDraw`
uses, at the design resolution. It closes the one gap `--trace` never could: behaviour has been
checkable since the vulture, but how something *looks* was not.

It paid for itself immediately. The sea was drawn at alpha 120 and the backdrop's trees were plainly
visible through open ocean; and the boat being left behind was a picture, not a line in a timeline.
The first attempt at seeing the game at all captured the desktop and photographed the git client.

**The timeline says where the player is now.** Every twenty frames `--trace` writes his position,
whether he has ground and his horizontal speed, and a roller writes the same with its roll speed —
which is what a stuck body looks like in a file rather than on a screen. A walk that ends with the
same two x values alternating for ever is a body being pushed back by something it is standing on;
a y that grows by a constant step is a body that has lost the ground entirely.

#### Every chapter climbs — unless it says it is one screen tall

**`TopY` is the top of the world, as a negative world Y.** Absent, it is −768, one screen above the
ground, for every chapter (2026-10-22, at Fabio's word: L21's canopy deck had him hitting the old
ceiling at y 0). `"TopY": 0` brings back the one-screen world, where the camera scrolls in X only and
the player is clamped at y 0 — the invisible ceiling that was on L3's headstock. The player may go as
high as `TopY`, and the camera rises to follow him there. On ordinary ground nothing changes: traced, the
camera stays at 0 walking L21, L22 and L23, and L24 lifts up to 19px where its ground is higher. Nothing
below y 768 is ever seen, whatever `DeathY` says — the camera rises, it never sinks.

- **Only ground moves the view.** On the ground the camera puts his feet at mid-screen
  (`GroundLine`); in the air it holds still unless a jump would take him within 64px of an edge.
  Without that every hop on a peak bobbed the whole screen — traced at ±6px a jump before, 0 after.
- **It is slower than the horizontal follow** (rate 4 against 9), because a vertical lurch is the one
  that turns stomachs.
- **The farthest top layer does not move vertically.** It is the sky, and lowering it opened a band
  above it that no fill colour matched. The others drop by their `ScrollRate`, the bottom layers too.
- Culling and shot reaping read `CameraY` as well, so nothing up there is culled or swept as off-screen.

#### The backdrop, and where a chapter's layers live

**Layer art is a chapter's own, or everyone's.** A texture named in `BackGroundList` is looked for in
`images/0001BG/<LevelContentLocation>/` first and in `images/0001BG/` after that, so art that is not
about one place lives once and every chapter names it. Two families live there so far, and both were
the same file copied into all three chapter folders:

- **The grass in front** — `Layer4_0`, `Layer4_1`, `Layer5_0`, `Layer5_1`, which are `Type: "Bottom"`
  and therefore drawn in the foreground pass. Twelve files, three distinct images.
- **The clouds** — `LayerCld_0` to `LayerCld_3`. Twelve files, four distinct images, each a different
  size: `TopLayer` spaces every segment by the width of the *first* texture, so a set of mixed widths
  scatters rather than tiles, which is why it works for clouds and would not for ground.

All of it is one copy now, and L22, L23, L24, L21 and L3 read it from there. A chapter that wants its own version of one
drops a file of that name in its own folder and overrides the shared one, saying nothing anywhere.

The validator resolves every layer name the same way the loader does and reports one it cannot find,
because a misspelt layer is not a missing file anywhere obvious — it is a crash on entering the
chapter. Tripped on a corrupted copy of L3 and reported, then cleared when the name was put back.

**La Playita has a backdrop of its own.** Layer art is loaded from that same pair of folders, and the
chapter's location was `0001` — the forest the first chapter uses. La Playita is `0008`, four tiles drawn
as SVG in `art/backdrops` and pressed by `PMNGInk props art/backdrops.json`. The names are the
existing `Layer0_0` / `Layer0_1` / `Layer1_0` / `Layer1_1`, so the level file's `TexturesNames` did
not change; only the folder it reads them from did.

- **Far, ScrollRate 0.12:** the sky. Papel ground, turquesa cloud in three banks with the key raked
  under each, and the Sierra del Purial across the horizon as a *filled* shape, which is how a key
  plate says black: the spot plate runs under it and the key comes back on top.
- **ScrollRate 0.22, Fade 0.35:** the old photographic clouds, deliberately kept. Fabio wanted both
  kinds in this chapter, and the order is what makes it work rather than read as a mistake: they are
  drawn after the sky, so the opaque papel ground does not hide them, and before the coast, so the
  flat printed clouds pass in front of the soft real ones and the parallax separates the two.
- **Near, ScrollRate 0.38:** the coast in ocre — a headland, palms, a stack off the shore — on a
  transparent ground, so the sky reads through everything above its skyline.
- **Nearer, ScrollRate 0.6, Fade 0.04:** the dunes, `Layer2_0` / `Layer2_1`, papel sand in front of
  the ocre coast with coconut palms in key black. Same rules as the coast: flooded from the top,
  `OffsetX 0`, and both tiles cross each seam at y 540. The palms lean, their fronds hang and are
  toothed underneath, and the nuts hang under the crown, which is what tells them from the coast's
  upright palms. Two palms whose crowns touch enclose the sky between their trunks, and the flood
  prints it papel; they are kept apart.

Three inks and the key across the whole screen: papel sky, turquesa cloud and sea, ocre land, negro
line. The sea is drawn by the water volume and needs no help from the backdrop.

**Four things a tiling layer needs that a prop does not**, each of which was visible before it was
fixed:

- **The flood must not come in from the seams.** `press` derives the spot plate by flooding from the
  border, and a headland runs off its own left, right and bottom — flooded from there the whole band
  came back empty. `"Flood": "top"` names the borders that really are outside the picture.
- **The misregistration must not be sideways.** The house 2px slip leaves the leftmost two columns of
  the spot plate unfilled, which on a transparent ground is a hairline of sky down every tile
  boundary. `"OffsetX": 0` with `"OffsetY": 2` keeps the slip and loses the seam.
- **An outline must close off the canvas, not on it.** A polygon that closes at x 0 draws a stroke
  down the tile edge. The coast runs from x -30 to 1396 and its foot to y 800, so the closing
  segments are clipped away.
- **Every tile must cross each seam at the same height** — 470 for the coast here — or the shore
  steps up and down as the tiles alternate.

**A group's style now actually reaches its children.** `fill="none"` on a `<g>` was ignored, because
every child arrives already carrying SVG's own default of *fill on*, and the renderer only inherited
into a shape that had neither fill nor stroke. Every cloud came back a solid black lump. A shape now
records whether it *stated* a thing, and a group only overrides silence.

#### The chapters' own backdrops (2026-11-04)

Fabio: L1, L2 and L3 all stood in front of La Playita's `0008`; each wants its own, four tiles a layer
instead of two, and the far layers should feel deep, the land filling its tile rather than a strip
drawn along its foot under empty alpha. The black sierra strip and the clouds of `0008` were to go.

- **Folders:** L1 Montecristi `0009`, L2 Cabo Haitiano `0010`, L3 La Playita `0011`. `0008` is left
  as it was, for L25 and because `build.py --props` still writes it from `art/backdrops.json`. The
  clouds (`LayerCld_*`) and the grass in front stay shared in `images/0001BG`.
- **Tiles:** `Layer0_0`..`Layer0_3`, `Layer1_0`..`Layer1_3`, `Layer2_0`..`Layer2_3`, cut from one
  panorama per layer 5464 wide, so the repeat is four screens long. Every skyline and every placement
  comes back to itself at 5464, each tile is drawn 170 wider each side, and its last 130 columns fade
  into the next tile's drawing of the same place, the last into the first, so no seam shows.
- **Heights:** the sky tile is 768 (it never moves up or down); the land tiles are 960, because in a
  pit the camera sits about 350 down and a layer at 0.6 rises 210 with it.
- **Depth:** the land runs solid from its skyline to the tile's foot, in ridges one behind the
  other. Each is darkest at its crest and fades into the mist below it, so the crest of the one in
  front always stands against the pale foot of the one behind; slopes facing away from the light are
  darker. Strokes run along the land, each the skyline flattened a little more with depth.
- **Sky:** papel, long level strokes close and dark overhead, bare toward the horizon. The clouds
  are `sky.py`'s heaps left as paper cut out of those strokes, shaded under, with only a light line
  under the base and up the shadow side: no closed contour. Smaller and flatter toward the horizon,
  wisps low over it.
- **What is in each:** L1, the Cordillera Septentrional, tablelands on the plain, dry ocre hills with
  flat-topped lomas and cardones, the near plain with cardones branching low (one collared, the
  machine), bayahondas, magueys and scrub. El Morro is not in it: the level stands it as a depth
  prop. L2, the Massif du Nord, the green mornes with palms and cases in their folds, the town's ocre
  slope with houses stepping up it, two towers, mangoes and palms. L3, the Purial in three ranges, forested foothills with royal palms, three crests
  of dune with coconut palms, uva caleta and grass, a length of riveted track half buried in one.

Source in `tools/ballpen/backdrop.py` (panorama, tiles, blend), `landscape.py` (the `ridge`, `sky`
and `canopy` ops and the small far-off things) and `backdrop_l1.py`, `backdrop_l2.py`,
`backdrop_l3.py`. Each tile's drawing is written to `art/ballpen/backdrops/<folder>/`; change the
Python and rerun `py tools/ballpen/backdrop.py L1 L2 L3` (or one level, one layer), never the JSON.
About a minute and a half a layer.

- **Far props taken out, 2026-11-04.** Fabio: in L1 "this strange light gray thing" over the loma's far
  slope, and in L2 "this big white mountain" in front of the green mornes, also seen at L1's end. They
  were depth props laid for the old dunes: L2's morne wall (`BP165`/`BP166` at 0.4, the first across
  the seam in `seam.py`), the Citadelle on it (`BP167`), and Cabo Haitiano's lights over the bay from
  the loma (`BP345`, three copies at 0.75). A depth prop draws in front of every backdrop layer, so a
  far shape with a foot cannot stand behind a backdrop's own ridges: each showed its flat bottom
  floating over them. The backdrops' mornes and ranges replace them; the art is kept. If the Citadelle
  or the far lights come back, they go into the backdrop, not the level.

- **The night is in the sky, 2026-11-05.** Fabio: "i dont want the night to be represented by a global
  dark filter on the screen... change the farest background to be night", the dark kept only for the
  Nordstrand's hold or a hole. The world Darks of L1 (from the loma) and L2 are gone; the hold's stays.
  A layer may now carry `Shown` / `Hidden` `[from, to, fall]` (LayerModel), fading by the view's middle.
  L1 lays `0009/LayerNight` over its day sky from `loma.NIGHT` (20500) over 1800, the shared day
  clouds `Hidden` over the same span; L2's `0010/Layer0` is drawn at night. Both are the day's skylines
  on night papers (`night`, `nightfar`, `nightnear`, clouds on `moonlit`), stars and a moon cut out in
  papel, by `night_card` in backdrop.py; a layer's `glows` lay soft lights over its finished tiles.
  The far props came back in them: Cabo Haitiano's lit windows on the far range's face in
  LayerNight (x 3150-3470, in view from the loma's top), the Citadelle on a peak of the Massif in
  0010 (x 1050, in view over the plaza), `landscape.citadel`. The moods and night hazes stay.
- **L1's hills darker than its plain, 2026-11-05.** Fabio asked the two land layers apart, the back
  one darker: `0009/Layer1` is on `umber` (156, 108, 28) now, the plain stays `ocre`.
- **The cardones redrawn the Dominican way, 2026-11-05.** Fabio: "redraw the cardones the dominican
  way". They had read as saguaros, a column with arms elbowing out and balls on top. Now
  `landscape.cayuco` (the cayuco, Stenocereus, of the Línea Noroeste): a short trunk splitting low into a
  tight clump of slim parallel columns of uneven height, blunt tips, lengthwise ribs with the areoles
  in rows. Used by the far ones in 0009's `Layer1`/`Layer2` (`landscape.cardon`, no areoles) and by
  `BP241CARDON` (six columns, 189x420) and `BP242CARDONB` (four, 144x300) in `montecristi.py`.

#### His drawings, round 4: the succulent, the windmill, Martí on the title (2026-11-05)

Fabio asked for a round of his own art in the game: the succulent "not too tiny, at 100% of its size", objects made from the dorado ("a
domestic windmill that is very common in Cuba's countryside... the dorado be the flights"), and his Martí on the title, "remove the red sun
and improve that screen". All three use the round 4 cut-outs (`cutouts/round4/`, pen negro and papel inside; see the drawings notes).

- **The succulent** is `Succulent01`, `round4/flower_machine_600.png` copied as is (402x600), drawn at Scale 1. Twice on L1's coast road,
  behind his line: at 11300 (depth 0.95, flipped, between the bees and the first palm) and at 14760 (0.94, past the last palm before the
  woods). Laid in `tools/levels/l1.py`. A first try in the dry woods at 15990 was buried behind the deadfall ceiba's trunk, and 16420 is
  inside the pit, where the foot sank 300; both dropped. `floats.py` clean.
- **The windmill** comes from `tools/ballpen/windmill.py`: the tower and the wheel's iron are ballpen drawings (`BP376WINDTOWER`,
  `BP377WINDIRON`: grooved angle-iron legs, girts and crossed braces, a ladder up the east leg as a track, the pump rod as a ribbed conduit,
  stone footings, the hub as the flower sheet's eye), and his dorado is laid on them, so the game textures are composites outside
  `art/ballpen.json`: `BP378WINDMILL` (tower, boom, a 250px dorado riding the boom as the vane, tail at the wheel and head out, since a vane is broadest at its end: his word, same day) and `BP379WINDWHEEL` (14 dorados, tails in and
  heads out, narrowed a little for the blades' pitch, the rings over them). Rerun the script; never edit the PNGs.
- **Engine: `Spin`** on a still: degrees a second it turns about `SwayPivot`, the middle of its picture when absent, at a lull's wind,
  faster in a gust (the same `Wind` the fronds sway to). Only depth props turn. The wheels run at -80.
- **Two windmills in L3**, laid by `tools/inland/hills.py` (`windmill()`): the farm's at 58850, depth 0.7, Fade 0.12, pumping over the dog's
  yard with the plátanos in front of its feet; a far one on the hilltops at 56980, depth 0.6, Scale 0.65, Fade 0.35. The wheel is its own
  still 0.0001 nearer than the tower; a prop slides by how far its middle is from the view's, so `windmill()` works the wheel's x back
  from the narrower sheet so the hub stays on the tower in every view. At 58560 and depth 0.8 the guásima's crown hid the wheel: everything
  at the farm stands at 0.8-0.9, so the windmill went back to 0.7.
- **The title** (`MN010TITLE`): the moon, the cloud bank and the left headland are gone; PATRIA is set at 0.85 across the top, the palm
  moved east, and a low sierra stands on the horizon, Oriente as it rose for them from the boat. His Martí (`MN012MARTI`,
  `round4/marti_700.png`) is drawn over the print in code (`Game2x4.TitleMartiAt`, 0,180): flush to the left edge, where his drawing has
  its straight cut, and low enough that the ragged foot of the coat is below the frame; he looks east at the coast. The print's ink is
  papel now, since nothing should take a spot colour; the palm's crown had red specks where it enclosed paper.
- **The stray dorado gone:** `dorado behind 01` (Dorado01 at L3 20590, depth 0.72, laid by `tools/inland/plant.py` on 2026-10-24) floated in the
  back; deleted from L3.json at his ask. plant.py refuses to run on a planted level, so it cannot come back. Dorado01 is in no level now.
- **Checked by shots:** the title; the farm and the hilltops (two frames 0.4s apart show the wheel turned); both succulents. Not judged in
  play: the wheel's speed, the windmill's size against him, whether the far one reads behind the canes.

#### Tracing a surface off the art — `PMNGBishop --auto`

The editor is still a click tool, and for a shape that has to be *judged* it is the right one. For a
long run of ground where the picture already says where the top is, clicking it in is slower and
worse, so Bishop now traces it:

    dotnet run --project PMNGBishop -- --auto Content/images/GRS24.png \
        --below 6 --max 20 --smooth 221 --out GRS24.surfaces.json

It reads the first opaque pixel down each column, sets the line a few pixels **below** it, splits at
gaps, and runs Douglas-Peucker with the tolerance raised until the line fits the budget. It writes
through the game's own `SurfaceModel` and converters, so what comes out is what the loader reads.

- `--below` puts the line under the edge. On the very top pixel he stands on the outermost fringe of
  the art, half in the air; a few pixels down puts his feet in the ground. **6px** is the house value.
- `--max` is the point budget. **Twenty is the house limit** and is all the shape a collider can use.
- `--smooth` median-filters the edge. This is the one that matters: a twig, a reed or a fin is narrow
  and far above the ground, and a straight trace climbs onto it and leaves a cliff nobody can walk
  past. A median over a wide window throws it away and keeps the contour underneath — a mean would be
  dragged up by it instead.
- It is a WinExe and has no console, so the JSON is the report; a summary lands in a `.log` beside it
  and anything thrown lands in a `.error`.

**What it cannot do, and this is the limit worth knowing.** It can only find the boundary between
sky and art. Where the drawing runs off the top of its own frame there is no boundary to find, and
where something wide stands on the ground — a fin six hundred pixels across — no filter can tell it
from the ground simply being higher there. Both are decisions only someone looking at the drawing
can make, which is exactly what the click editor is for.

- **GRS24 traced clean**: 17 points, a real contour, and it is now the opening of Dos Ríos.
- **TERRAIN01**: everything but the fin. Traced from the top it puts a 670px cliff at x 2356; a
  1201-wide median still keeps it, because the fin is about 600 wide and the median tips to it.
- **TERRAIN02**: untraceable as exported. 735 of 784 sampled columns are opaque on row 0 — the
  drawing runs off the top of the frame, so it has no top contour at all.

**A trace that climbs a shape doubles back over itself, and that is now legal.** TERRAIN01's arch
goes up at x 4233 and comes back down at 4746, so between those the piece carries two lines at every
x: the ground at about y 680 and the arch two hundred pixels over the player's head. The validator
says so in `L3.json.warnings`, and what the engine does with it is invariant 17 — a body reads
whichever of them is at its own height. What it cannot do is make the arch's own face climbable: it
is near vertical, so a walk east along that floor stops at x 4048 with the player's shoulder against
it, which is correct and is a level-design question rather than a physics one. The moon, meanwhile,
parks in the notch the tracer left at x 3242 — 23 units deep over 18 across, steeper than a roller
can climb — and a body wedged there is a wall to the player too.

#### The vulture after the stump, and the beach dressing (2026-10-21)

**The aura follows him out of the rock puzzle.** The same character as Dos Ríos (`aura`, from
`Content/Characters`), placed at 10750 in the sky over GRS05, with the two reactions it needs:
`aura.pecks` flinches him, and `aura.arrives` publishes `aura.leaves` eighteen seconds later. Enemies
only update on screen, so it wakes as it comes into view, after he has walked about five hundred
pixels from the checkpoint at 9700 onto the flat before the guao. Here, the chapter before Dos Ríos,
it is an omen rather than a threat: `CombatEnabled` is off, so it never hurts, it only pecks.
Proved by `--start 9750,450 --script "Right@0.5-3.4"`: it arrives, pecks eight times, leaves at
eighteen seconds, and he never dies. Stood under the boulder's top at 10560 instead, it dives onto
that line and perches there over him without reaching him, which reads well enough to keep.

**A flinch is on the ground only now** (`FlinchPlayer`). The stagger takes his steering for its
length, so a peck mid-jump over GRS05's pit at 11306 would have turned the nuisance into a death; in
the air the peck still sounds and nothing else happens. The blind crossing runs died at the same
places with the vulture and without it, so the pit deaths in testing were the script's, not the
bird's.

**Four pieces of beach dressing**, inert and passable, drawn as props and pressed in their own inks:
`PR012COCONUT`, a dried husk fallen from a palm (ocre); `PR013CRAB`, a dead red land crab (rojo);
`PR014SHELL`, a ribbed scallop (papel); `PR015CONCH`, a spiral shell (papel). Seven lie on the stone
beach between 20520 and 21700, sunk 3px into its top at 640, and two on GRS07's plateau under palm 4.
They are placeholders for Fabio's own drawings: the same names and positions will take his art.

#### Dos Ríos opens on the log

`GRS24` at 100, its seventeen traced points, replacing the two flat `GR001` slabs that opened the
chapter. It is a fallen tree over a gully with a rock at either end: the rock at the left is an
83px step and has to be jumped, then the trunk runs the length of it. The gate beat moved with it —
the plate to 4300 and its door to 4600 — onto the flat that follows the log at 4100.

### 3.5 Authoring a new chapter

The two legacy actors are **optional**. `LoadActors` only builds `LevelStep1Actor` and
`LevelEndActor` when the level file names their textures — `SP006ND` and `SP008ORCH` — and
until now `Draw` and `UpdateLevelLogicObjects` dereferenced them anyway, so a chapter
without both crashed on its first frame. A Patria chapter needs neither: it ends with a
trigger publishing a signal and a reaction carrying `EndsChapter`.

A chapter with no way out at all is flagged at startup — no warp actor and no `EndsChapter`
reaction means the player can walk the whole thing and have nowhere to go, which reads as a
design problem rather than a missing line.

**A level file that will not parse ends the game rather than crashing.** `UpdateLevelUp` gets
null back from the builder and calls `EndGame`, so the symptom is the end screen the instant
you press Enter — no exception, no message. The reason is always in `<level>.json.error`, and
that file is the first thing to check when a chapter refuses to start. `.warnings` is the
other file and means something different: the level loaded, but something in it is suspect.

### 3.6 The no-combat chapter

`Chapter.CombatEnabled` now gates the combat pass, firing and the kick. The status panel has no ammo (the morphingball is gone, 2026-12-15): under the life bottle it counts the stones, armfuls of leaves and things he has gathered (`RunState.Gathered`).
Note 11J is a different case — combat should be *present and futile* there, not absent,
so do not reuse the flag for it. Nothing else remains here.

### 3.7 Wave F remainder — presentation

- **No attractor.** `Acceleration` is uniform, so particles cannot be pulled toward a point
  — no drain, no updraft around an obstacle.
- **A checkpoint records what has *happened*, not where things are.** The signals that had
  fired come back, so a door told `StartsOpenIf` reopens; a crate that had been pushed
  halfway does not remember where it was.
- **A refused checkpoint is silent unless the console is up.** It is the right behaviour —
  the player keeps the last good respawn — but nothing on screen says the chapter is a
  checkpoint short. `CheckSpawnPoints` now also writes its verdict under `--trace`, so a
  headless run names every blocked spawn; on screen it is still Q or nothing.
- **The shadow is a soft grey blob**, which is a rendered shadow, not a printed one. The
  style wants a flat hard-edged ink shape, so `13DROPSHDW` is the wrong plate. Cheap to
  replace: the code only needs an image whose width is its long axis.
- **Depth separation stops at the parallax layers.** `Fade` washes a whole layer, so nothing
  inside the world can sit at a distance — a far building has to be its own layer.
- **Still wanted: a bloom** for the Plaza mural, which needs a second target to blur into.

Grain and vignette live in `Silkscreen.fx` beside the ink quantise, because the screen
takes one post effect and chaining two would cost a second render target. F4 walks four
presets: off, paper alone, half press, full press, and names the one it lands on over the
finished image for a moment. **Paper alone is the likely shipping look** — the quantise is
a tool for judging art against the ink set, not a filter to play under. The grain is fixed
to the design pixel and never animated: printed paper does not swim, and it must not grow
when the window is scaled up.

**Aerial perspective is a layer property, not a shader.** Each `BackGroundList` entry takes
`Fade`, 0 to 1, and the chapter takes a `Haze` colour as `#RRGGBB` — the paper ink when it
says nothing. The wash is a sheet of colour laid over each layer as it is drawn, because a
sprite batch tint multiplies and can only ever darken, while distance in a print is
*paleness*. It costs one quad per layer and no render target. L22 fades 0.42 / 0.3 / 0.2 /
0.1 from the furthest in, and the two foreground layers not at all.

The haze is **part of the print, not of the level**, so F4 scales it with everything else:
`off` and `paper` draw none of it, `paper + haze` and both press settings draw all of it.
That is what lets the same backdrop be judged with and without.

**Never hash with `sin()` in this shader.** At `ps_2_0`, where it began, the argument is a pixel coordinate
in the thousands, precision collapses, and the speckle comes out a flat tint — which looks
exactly like the pass not being attached at all. The hash is sine-free and works entirely
inside 0..1.

#### Shader model, and what the ceiling actually is

**XNA 4.0 is a framework version, not a shader model, and the two get confused constantly.** XNA
never exposed shader model 4: it sits on Direct3D 9, and its two profiles were Reach, which is
SM 2.0, and HiDef, which is SM 3.0. SM 4.0 is Direct3D 10 and was never reachable from XNA. The
`ps_4_0_level_9_1` in the effect's `#else` branch is a DirectX *feature level* alias that compiles
down to roughly 9_1 capability; it is not SM 4 either, and on this project it is dead code, because
the platform is DesktopGL and the `#if OPENGL` branch is the one that is used.

**So the real ceiling here is SM 3.0, and the project now sits on it.** `/profile:HiDef` in the
mgcb and `vs_3_0` / `ps_3_0` in `Silkscreen.fx`; MonoGame cross-compiles it for DesktopGL through
MojoShader exactly as it did at 2.0, and the compiled effect went from 4,275 bytes to 6,315. All
five chapters build their content and run on it.

What it buys, and why it was worth taking: `ps_2_0` allows 64 arithmetic instructions and 32
texture reads and has no real branching, which is a tight budget for a pass that quantises to five
inks, lays grain and vignettes in one go. `ps_3_0` allows hundreds, gives dynamic branching and
loops, more interpolators, and enough float precision that the `sin()` hash above would work — the
workaround stays, because it is not worth un-writing something that works.

**What a shader still cannot buy in this style**, and this is the older note restated: the press
settings that quantise the frame snap every pixel to one of five inks, so any highlight computed in
a shader is destroyed on the next line. Under *paper alone*, which is the likely shipping look,
nothing is quantised and a gradient survives — so a lit effect is possible there and nowhere else.
Decide which look is real before spending a pass on one.

**Shader model 4 means leaving DesktopGL, and buys nothing this game draws** (2026-10-11). SM 4.0
and up is Direct3D 10/11 HLSL. MonoGame reaches it only on the `WindowsDX` platform
(`MonoGame.Framework.WindowsDX`, DirectX 11, `ps_4_0` through `ps_5_0`); DesktopGL runs effects
through MojoShader, which stops at 3.0. So 3.0 is the ceiling of the platform, not of the project.
The switch is a package swap, `/platform:Windows` in the mgcb, and the effect's `#else` branch
becoming the live one with `ps_4_0` in place of `ps_4_0_level_9_1` — and the game is then Windows
only. What it would buy is geometry shaders, integer ops, texture arrays and no instruction limit
worth the name; rain, lightning, water and the print pass need none of them. Neither the confetti
rain nor the missing lightning was a shader limit, and both are fixed below without one.

**Weather is chapter data.** `Chapter.Rain`, 0 to 1, starts the ambience rain when the chapter is
built; absent, it is dry, which is every other chapter. The engine was already there and had simply
never been switched on — the only thing that ever started it was a key toggle in `Level.Update`,
commented out long ago.

Three things had to change for it to read as rain rather than as ticks:

- **An emitter given an area scatters over it.** That was written and commented out, so the caller
  moved the emitter itself between frames — every drop born in one frame fell from the same x, and
  the rain came down in columns. A rain emitter now carries the sky as its area, one random point
  per drop, and `AmbienceComponent` has nothing to do per frame.
- **Two curtains, not one.** Far is small, slow, thin and dim; near is long, fast and solid. One
  curtain is a flat screen of ticks at a single speed; two is depth, and it costs a second emitter.
- **The rake and the velocity have to agree.** The drop is drawn along its own fall at -9 degrees,
  which is the angle its x and y velocities actually make. They did not match before.

`StopRain` stopped only the first emitter it found, which is why it wanted fixing at the same time.

**The drop itself was the problem, and no amount of tuning would have found it.** `12RNDRP` is a
grey strip — 142,140,141 at about three quarters alpha, one pixel wide and eight tall — so rain made
of it could only ever be grey confetti, and a tint over it would just dull the grey. `PR010DROP` is
a plain papel streak with no key line at all, 3x22, tapering to its head. Two things had to exist
before it could be drawn that way:

- **A plate can be laid in an ink other than negro.** `"Key": "papel"` on a prop, which `svg` has
  always had as `--ink` and the prop sheet did not. A mark that is a shape and has no line needs it.
- **A particle carries a tint and a per-axis stretch.** Every particle in this game was coloured by
  its own opacity and nothing else — `Color(fade, fade, fade, fade)` — which is why nothing had ever
  been printed in an ink. `Tint` multiplies, so a papel plate becomes whatever the engine asks for,
  and `Stretch` lengthens a drop along its fall without fattening it.

**A drop has to be longer than one frame of its own fall** (2026-10-11). The near drop fell 15px a
frame and was 17px long, so every frame showed it somewhere new, barely touching where it had been:
ticks hopping down the screen, which is what confetti is. Each streak is now about a frame and a
half of its own travel — about 35px at 20px a frame near, 18px at 11 far, the far half as long —
so one frame overlaps the next and the eye reads one thing falling. One pixel across,
up to 30% longer or shorter (`StretchSpread` on any emitter, because rain of one length is a
grid), and about half as many on screen as before: a thousand ticks on screen was the confetti too.
The rake is fourteen degrees, a storm off the sea.

**Rain is dark against a light sky and light against dark ground**, and one ink can only be one of
those. The key-ink streaks were lost over the ochre and the sea, and papel ones are lost in the
sky. So there are three curtains: far in turquesa, near in the key ink, and near again in papel at
a higher opacity, each one lost exactly where another reads.

**The rain lands on the water.** `WaterObject` throws a splash — two papel flecks jumping off the
crest and a dash spreading along it — on columns picked by hashing the column with a 0.32s slot of
time, so nothing is stored and the sea never splashes in step. It scales with `Chapter.Rain`, so a
dry chapter's water is untouched. Rain still falls *through* the land: there is no splash on
terrain, which would need the surface under every drop.

**Lightning is chapter data as well.** `Chapter.Lightning` is the mean seconds between strikes;
each wait is drawn between half and one and a half of it, the first at half, and L3 asks for 9. A
strike is three pulses down the same channel — 70ms, dark, 60ms, dark, then 340ms dying away —
because a real bolt is several return strokes, and one clean flash reads as a camera. During a pulse:

- **The bolt**, papel inside a key line, is drawn in front of the sky and its clouds and **behind the
  nearest `Top` layer**, so it lands beyond the hills and never on the player. Midpoint
  displacement four levels deep with one or two forks; any smoother and it read as a ribbon.
- **The page goes pale**: a papel wash over what is behind the bolt, and a lighter one over the
  whole frame, player included.

`Lightning.cs` has no shader for the same reason the water has none, and both washes are inks, so
every F4 setting keeps them. `--trace` logs every strike. **There is no thunder** — nothing in the
cue table is one. The look was checked with `--shot` on a build that held the flash on; the flicker
itself is 0.58s long and has not been caught in a shot.

**Dust and light are chapter data too** (2026-10-20, a prototype in L3 on Fabio's ask after
Trine 2). **The light is the one deliberate exception to "no gradients, no light source"**: it was
first printed as a halftone screen of papel dots, and Fabio found it weird — he wants regular light,
even in this papel ICAIC world. The dust stays in the print's terms: hard specks in the inks.

- **`Chapter.Dust`**, 0 to 1, is sand and spray blown through the storm (`StormDust.cs`). Hard
  specks at three depths, sharing one wind that swells and shivers: far ones in turquesa, 1px,
  behind the nearest `Top` layer with the bolt; near ones in negro and papel, 2–3px by 1–2, drawn
  out along the wind by the gust, over the world; a few tumbling flecks up to 7px over the
  foreground. Made smaller on Fabio's word after the first pass. Each
  depth takes its own share of the camera's move and of the wind, which is what gives it distance.
  Screen space, like the rain, so nothing is simulated off screen. L3 asks for 0.7.
- **`Chapter.Light`**, 0 to 1, is the **light plate** (`LightPlate.cs`): soft shafts through the
  cloud, raked 14° like the rain. One small beam texture, made once, brightest along its middle near
  the top and fading down its length and out to soft sides, stretched to each shaft and drawn
  filtered. **Light adds**: the shafts are summed onto what is under them (`LightPlate.Add`), because
  an alpha-blended papel beam vanished on the papel sky and barely lifted dark ground; added, it
  whitens the sky at the top and lifts hills, palms and the player like light. Three shafts drift at
  the middle hills' parallax, each opening and closing on its own 11–20s cycle, and a lightning pulse
  opens them all. L3 asks for 0.7. Shafts are 360px wide before their own 0.8–1.5 breadth, with
  sides that fall away slowly, so they read as broad light rather than stripes.
- **Dust caught in the light**: a near speck inside the bright part of an open shaft prints in
  papel. It is the one thing here that is Trine's, and it costs a point test.

Checked by `--shot` over the guitar's neck at 4500 and at the start. The motion has not been
checked: a still cannot show it, and it wants watching in play.

Emitters are level data now. An `Emitters[]` entry carries `Name`, `Position`, `Shape`
(Smoke, Rain, Groovy, Irregular, Colors), `DurationMs` — how long a particle lives, and
for a burst how long it emits — `Interval`, `VelocityX`, `VelocityY`, `Rotation`,
`RotationSpeed`, `Opacity`, `FadeIn` / `FadeOut` / `FadeDelayMs`, `ScaleFrom` / `ScaleTo`
/ `ScaleStartMs` / `ScaleEndMs`, and one of:

- `Always: true` — runs the whole chapter, and is skipped when it is more than 300px
  outside the view. These are kept in their own list, away from the transient engines
  combat spawns, so culling can never drop an explosion.
- `BurstsOn: "signal"` — one burst per signal, which dies on its own.

Plus `Acceleration` and `Drag`, which act on a particle after it is born: wind, a sag, or
dust settling instead of flying off. And `Follows` with `FollowOffset`, which ride the
emission point on `"player"` or on the `Id` of a world object, out from its centre — any
world object can be given an `Id`, which is the level file's only way to name one thing to
another. Particles already emitted keep their own place, so a followed emitter trails
rather than dragging its output along.

Every range is written `[min, max]`, or as a single number when there is no spread.
**Particle velocities are per frame, not per second** — that is the engine's own
convention and every authored value in the file follows it, so forces are expressed the
same way and scaled internally by how many 60Hz frames a step was worth.

#### Saving, the pause menu and the title list (2026-10-21)

The first of three steps agreed with Fabio: save and pause, then a real title screen, then a map of
Cuba as chapter select and progress. Physics puzzles keep finding ways to strand him, so the way
back to the last checkpoint came first.

- **The save** is `%LOCALAPPDATA%\Patria\save.json` (`SaveGame`, `SaveStore`): the chapter, where he
  comes back, the next checkpoint still to pass, the chapter's memory exactly as a death restores it
  (signals, moved and gone solids, spent triggers, dead actors), the signals one chapter tells the
  next, and every chapter ever reached and finished, kept across new games for the map. Written when
  a chapter opens and each time a checkpoint is adopted, after the count moves on, through a
  temporary file so a crash mid-write leaves the old save whole. An unreadable save is set aside as
  `save.json.bad`, not lost.
- **Headless runs never touch it.** A `--level` run saves nothing unless it is given `--save <path>`.
- **Escape no longer quits.** In a chapter it opens the pause menu: RESUME, RESTART FROM CHECKPOINT,
  BACK TO TITLE, QUIT GAME. The chapter stops (its component is disabled)
  and draws still under a negro wash, with its place and date above the choices; the chapter card is
  held back while it is open. Restart is a death without the cost: `RestartFromCheckpoint`. On the
  title Escape still quits.
- **The title list** replaces "Press ENTER": CONTINUE when there is a save, NEW GAME, QUIT.
  Continue opens the saved chapter and `Resume`s it at the checkpoint.
- **Menu text is English for now**, on Fabio's word; Spanish comes later as localisation. Every line
  the player reads in a menu is in `Strings.cs`, so it arrives as a second table. A chapter's
  `Place`, `Date` and `Epigraph` stay as the level file has them.
- **The menus read the merged keyboard**, so `--script` drives them: `"Enter@0.3-0.4;Escape@1.0-1.1;Down@1.3-1.4;Enter@1.6-1.7"`.
  `HandleInput` runs at the top of every frame now rather than only in a chapter.
- **The fonts carry Latin-1** (160–255): they stopped at `~`, and Spanish needs í, ñ, ¿ and ¡.

**Found on the way: a fresh player is 470 wide for a frame.** His collider took its width from the
first animation row read, and until then it was a placeholder 470. Continuing at 3420 put that box
over the moon left at 3751, and the collision pass shoved him 132px west before he had drawn once. He
takes the standing row's width when his table loads now. The spawn check's 40px body stays: it is
the right test for a point whatever the row.

Proved: a new game from the title saves the start and then the checkpoint at 3420 with the moon at
3751 mid-push; Continuar opens there with the moon back at 3751; pause, Down, Enter restarts at
3420,530; Back to title shows CONTINUE. The usual crossings rerun unchanged, and a `--level` run
leaves no save behind.

#### The title screen (2026-10-21)

Step two. The old XNA page, a red controls table under "ALKALOID MARE'S NEST" naming controls that
no longer exist, is gone, and the game is called PATRIA on screen, in the window title and on the
game-over screen. No controls page: the first room teaches.

**The print is `MN010TITLE`**, `art/title/MN010TITLE.svg` pressed by `art/title.json` into
`images/0003MN`, in the ICAIC / OSPAAAL register: one image on a flat ground. *"La luna asoma, roja,
bajo una nube"*, from the diary of the landing night: a rojo moon rising out of a
black sea, pinned under a cut-paper cloud bank, a royal palm on a spit of shore, and PATRIA set heavy
and tight in key black across the papel sky. The menu sits in papel over the sea: CONTINUE, NEW
GAME, CONTROLS, QUIT. L3's storm dust blew across it for a day; Fabio had it taken off.

Three things the press taught, worth knowing for any full-frame print:

- **Any paper a key shape encloses takes the spot ink.** The flood comes in from the border, so
  the letters' counters print rojo, which was kept, since it answers the moon. The palm first sealed
  the whole sky between the moon and itself, because its fronds touched the cloud's underside, and
  that went red too.
- **So the cloud is one open line**, from off the left edge, round its end short of the palm and
  back off the left edge again. Open to the border it stays paper, and the moon, an arc that closes
  against the cloud's underside, is the one shape that takes the ink.
- **A counter is a second figure in the same path, wound the other way**, so it prints as a hole
  under either fill rule.

It is a first print to replace: the cloud still reads a little like a tube, and Martí himself is
Fabio's to draw.

**Replaced 2026-11-05:** the moon and the cloud are gone and his own Martí stands over the print's left; see *His drawings, round 4*
in 3.4.

#### The controls page (2026-10-21)

CONTROLS on the title and in the pause menu opens the keys page, and Escape, Enter or Space closes
it back to whichever menu opened it; from the pause menu Escape does not unpause. It is Fabio's old
heavy metal page (`MN001`, red Iron Maiden lettering on black, a ruled two-column table) rebuilt in
code with his wording, so it can grow: the legacy throws stay, and are named as he named them, until
combat is redone. The rows are `Strings.ControlRows`, read off the input code rather than off the old
picture, which still listed the throws but none of the verbs added since:

| Key | Action |
|---|---|
| Arrows + Shift / Arrows | Run / walk |
| Space / Arrow up | Jump, held for higher |
| Walk into it | Push |
| A, held | Grab, then back away to pull (crates, rocks, the wedge) |
| E, held | Use a lever |
| Z / X | Pitch fire / the machete (draw, cut), or Martí's stick until la cueva (strikes as a kick, cuts nothing), where a chapter fights |
| S | Kick |
| F | Punch |
| Esc | Pause |
| F4 | Colour temperature: the press settings, off to full ink |
| F1 / F2 / F3, F11 or Alt+Enter | Window size, full screen |
| Q | The debug console |

**The face is Metal Mania, not Iron Maiden.** The old page was lettered in an Iron Maiden fan font,
and that lettering is the band's trademark: not licensed for a game. Metal Mania (Open Window, from
Google Fonts) is the nearest legal face: SIL Open Font License 1.1, free to embed even in a sold
game, on the condition that its licence travels with it. `Content/Fonts/MetalMania-Regular.ttf` is
named by path in `Fonts/Metal.spritefont`, and `MetalMania-OFL.txt` is copied beside the game by the
csproj. Any font added later goes in the same way, with its licence, and nothing from a fan site.

#### The chapters map (2026-10-21)

Step three. CHAPTERS on the title opens a map of the island with the ten chapters on it, so the
player sees where the game goes and how far he has come.

- **The map is real geography**, `MN011MAP` (`art/title/MN011MAP.svg`, pressed with the title): Natural
  Earth's 1:50m country outlines, which are public domain, projected 85.4°W–69.3°W by 26.2°N–17.9°N,
  cosine-scaled so the island keeps its shape, simplified to 0.7px and cut one pixel inside the frame
  so land at the edge stays sealed and takes its ink. Cuba, Florida and the Keys, the Bahamas,
  Hispaniola, Jamaica, the Caymans and Turks and Caicos: turquesa sea as the paper, ocre land, and the
  Tropic of Cancer dashed just north of Havana. Florida is in on purpose, for chapter 10 and the
  Straits between. The projection lives in two places, the SVG's generator and `ChapterMap`, and
  they must agree.
- **The chapters are data**, `Content/Chapters.json`: number, place, year where this document gives
  one, longitude and latitude from OpenStreetMap, the level file that plays it if one exists, and an
  offset that fans the four Havana chapters out over the Straits on leader lines to the city. Dos
  Ríos is the Jiguaní one, in Granma, at 20.474N 76.274W, which matches EcuRed's account of the obelisk;
  the landing is 3 km east of Cajobabo village, at about 20.07N 74.47W.
- **A mark per chapter**: a diamond in a key outline, paper inside until its chapter is reached,
  rojo once it has been, key once it is finished, with a dash through it while the chapter is not yet
  built. Rojo dashes join the chapters in the order he reached them, so the route grows with play.
  The chosen chapter's card sits in the open sea south of the west: number, place, year, and REACHED,
  FINISHED, NOT YET REACHED or NOT YET BUILT.
- **Left and right choose; Enter plays a reached chapter from its start** (`StartChapter`), which
  saves that start over wherever the save was. Escape goes back to the title.

**The landing opens the game** (Fabio, 2026-10-21), which settles the spine's open question: the
map numbers it chapter 1 and Dos Ríos chapter 2. In play, L3 leads to L21, Dos Ríos, which hands on to the three legacy Saturn levels
(L22, L23, L24); L24 is `IsFinal` and rolls the ending. They are kept after Dos Ríos until
real chapters replace them. Still to do from the plan: after each chapter, the map drawing the route
on to the next place before its card.

**Split 2026-10-25:** 1A (L1A) at Cabo Haitiano with a small mark at Montecristi (`From`), then 1B
(L3) at the landing; the route runs Montecristi, Cabo Haitiano, Playita. See 3.4a. Shot from a save
that had reached `L1A` and the old `L1`: 1A is key (finished), the old id reads as 1B reached.

Proved: from a save that has reached L3, CHAPTERS opens the map on chapter 8, rojo at Playita de
Cajobabo; Enter on chapter 7 (not built) does nothing; Enter on chapter 8 opens L3 at its start and
saves it.

### 3.8 Structure

`Level` is five partial classes, one per concern:

| File | Lines | What it owns |
|---|---|---|
| `Level.cs` | 650 | The component: fields, construction, load, update, draw |
| `Level.World.cs` | 397 | Level file to objects — solids, depths, actors, enemies, restart |
| `Level.Camera.cs` | 282 | Follow, look-ahead, shake, cutaways, culling |
| `Level.Combat.cs` | 252 | The ordered collision pass and what a hit does |
| `Level.Signals.cs` | 136 | Triggers, reactions, emitters, the end of the chapter |

- **Enemies are still culled by a linear scan**, because sprites have no broadphase of their
  own. There are ~15 of them, so it has never been worth one.
- **`Level` still owns most fields.** The behaviour is split by concern across five
  partials, and the camera and culling state has moved with it, but the rest is one
  `#region FIELDS` in `Level.cs`.

Solid culling goes through `SolidIndex` now: only what was visible last pass can need
switching off, and only what the index returns can need switching on, so the work is the
size of the view rather than the size of the chapter. **Culling owns `ActiveInScreen`** —
`MapWorldObjects` clears the flag on everything it builds, because an object constructed
visible (as `ResponsiveObject` does) would never appear in the visible set and so would
never be switched off again.

Because it now costs the size of the view, it **runs every frame**. The old gate — recompute
only when the camera has drifted, plus a dirty flag for the cases that missed — is gone,
along with the bugs it kept producing: a teleported view leaving everything around it
culled, a mid-chapter spawn arriving invisible, a platform travelling out of shot while the
player stood still. Culling gates collision as well as drawing, so those were not cosmetic.

The debug console text is only built while the console is showing. It is half a dozen LINQ
passes over every object and sprite in the chapter, and it ran every frame regardless.
- **A sprite's playable states are a list in its class.** `CheckCoverage` compares the sheet
  against it, so the list has to be kept honest by hand: a state the code can enter but the
  list does not name is still checked by nothing.
- **`SpriteState` carries legacy names** — `Morph`, `Spit`. Rename
  for Patria eventually; cosmetic.

### 3.9 Not started

- **Localisation.** Cuban Spanish first, English second. Cheap now, expensive later.
- **Cabinet mode.** Attract loop, high-score table, kiosk lock, arcade input mapping.
- **Console porting.** Distant; Nintendo and Sony are conservative about named political
  figures.

### 3.10 Non-code

- **Asset audit.** The game still uses Mortal Kombat, Super Metroid, Donkey Kong and
  Street Fighter sprites, music and voice (since 2026-10-28 also SNES MK3 Kung Lao, as the watchers' SS002KL). Fine privately, not fine publicly. **This gates
  every public release.**
- **Art replacement.** Estimated $1,500–3,500 taking the cheap path: asset packs for
  terrain and backdrops, commission only Martí plus four signature antagonists, cut to a
  four-chapter vertical slice (chapters 01, 03, 04, 08).
- **Surface vertices are 10px off** in both axes from the old PMNGBishop bug. One pass
  over the JSON fixes it; only worth doing if collision visibly disagrees with the art.

---

## 4. Invariants — break these and things get subtly wrong

1. **Whole-pixel movement happens as part of the move, before collision resolves.**
   Rounding after resolution means a sub-pixel gravity step never reaches the int
   collider, contact flickers every other frame, and platforms lose their carry.
2. **Anything whose X can change must be a `mover` in `SolidIndex`.** Statics are
   binary-searched against a cached array of left edges; a moved static goes stale and the
   search walks past it. Cost a real bug with the crate.
3. **Never index an animation table by a fixed row number.** A sheet may have any number of
   rows in any order, so a row is found by matching `State`. Two constructors still counted
   to a literal — `ElementAt(2)` for the evolved foe, `ElementAt(1)` for the player — and the
   first one-row sheet, a flying vulture, threw on construction.
4. **A spawn point must stand clear of geometry.** A body that starts inside a solid is
   ejected along whichever axis is shallowest, and in a wide platform that is *sideways* —
   the player is thrown hundreds of pixels to its edge, usually into whatever the platform
   was bridging, and a respawn there loops forever. A checkpoint at x 5000 y 600 in L22 did
   exactly this: 39px into `GR001`, ejected 525px to its right end, into the gap. The level
   validator cannot catch it — collider sizes come from textures, and textures only exist
   once loaded — so `IsSpawnClear` is checked twice against the real colliders: over every
   spawn point at build time, reported on the Q console, and again **at the moment a
   checkpoint is adopted**, which is the one that guarantees it. A blocked checkpoint is
   refused and consumed, so the player keeps the last good respawn point and the later
   checkpoints still work. **A slope's `CollisionRectangle` is a broadphase gate, not its
   shape.** `SlopedObject` inherits the whole texture box from `StillObject` and uses it only
   to decide whether to run the height-field solver, so treating it as solid buries every
   spawn under a big slope's bounding box — which for a piece like `GRS20` is 3,300 x 450px
   of mostly empty sky. It silently refused a perfectly good checkpoint 9 in L21, standing on
   a platform 200px below a slope it never touched. `StillObject.Blocks(body)` is the test
   now: the rectangle first, then, for anything `ISurfaced`, whether a surface line actually
   passes through the body at its left, centre or right. One implementation on the base, so
   the two sloped kinds cannot disagree.
5. **Resting on something is a state, not a fall that keeps stopping.** Letting gravity
   re-land a crate every frame made it judder by a pixel on a descending platform, and on
   the frames the landing search missed it lost its support entirely and was left behind
   when the platform reversed. `SettleOnSupport` holds it on what it already had.
6. **Exponential damping starts at its fastest.** It is right for chasing a target that
   moves, wrong for a move the game itself begins: however low the rate, the first frames
   are the quickest and it reads as a lurch. Camera cutaways ramp a blend on a smoothstep
   instead, which starts and ends at a standstill.
7. **A burst on a body that moves has to follow it.** An engine emits over 200–550ms, so a
   burst fixed where the hit landed keeps spitting particles at a spot the enemy has walked
   away from. `ParticleEngineBase.Follow` moves the emission point; particles already out
   keep their own place, which is what makes it read as spray coming off a body.
8. **Knockback adds into velocity that doubles as steering.** A walker's `Velocity.X`
   *is* its patrol speed and nothing decays it, so a hit can cancel it permanently.
   Anything that takes knockback needs something to restore its steering.
9. **`kind` must be the first property** in a polymorphic world-object JSON block.
10. **`Level.Events` is constructed before world objects**, because subscribers attach as
   they are built. A rebuild must call `EventBus.Clear()` first, or every restart stacks
   another handler on the same door. Everything that subscribes — doors, platforms,
   reactions, spawn-on-signal enemies — must therefore be rebuilt on every restart, and
   `RestartLevel` is where that list lives.
11. **Measure `PrivateMemorySize64`, not working set.** Working set jumps ~255→715MB at
   random while private memory stays flat at 96MB.
12. **Never cast a float sentinel to int.** `(int)float.MaxValue` is `int.MinValue`; it
   collapsed a rectangle and silently disabled every enemy attack.
13. **`OnUse` always requires the player**, whatever a trigger's `Requires` says.
14. **No two things that can overlap may share a sort depth.** `SpriteSortMode.BackToFront`
    sorts unstably, so equal depths have no defined order and swap between frames as the
    culled set changes. Every world object is given its own depth by `AssignDrawDepths`;
    the layers are sprites 0, contact shadows 0.05, crates ~0.099, doors ~0.109, scenery
    0.132–0.140, trigger art 0.2. Anything new that draws into the world batch needs a
    depth of its own.
15. **Camera shake is a draw-time offset only.** `cameraPosition` feeds culling and
   `MaxPlayerPosition`, so shaking it would change what is simulated, not just what is seen.
16. **Anything that ends or reloads the level waits until the end of the frame.**
    `UpdateLevelUp` disposes the level component; called from inside a signal dispatch it
    would free the objects still being walked. `EndChapter` sets a flag instead.
17. **Every body asks the same code what a wall is.** `SurfaceSolver.TryWall` and `TryCeilingY`
    answer for the player and for a crate alike, and each segment is judged by how it lies: flatter
    than forty-five degrees it is floor or lid and the vertical pass owns it, steeper it is a face,
    and a face blocks only when it lies ahead of the body's middle. `TryGetSurfaceY` is the other
    question — "how high is the ground at this x" — which a landing search still asks, and there a
    piece that doubles back carries two lines at one x, so `notAbove` says how high that body is
    willing to look. Do not answer one question with the other; that was the whole bug.
18. **A spawn point must not sit under a traced shape.** Not solid, so nothing ejects a body there
    and `IsSpawnClear` passes it, but a piece that runs over as well as under carries several
    surfaces at one x and which of them catches a respawning body is a coin toss. Chapter 08 had a
    checkpoint on the inner ramp of a rock whose only way on is into the hollow beneath it: fall,
    respawn, fall, until the lives ran out. `CheckSpawnsUnderSurfaces` reports it at build time and
    on the Q console, in the same place a blocked spawn is reported.
19. **A body authored inside the ground is put on top of it once, on its first update.** A surface
    above a body is never a landing, so without that it falls through the world for ever. The
    trace names the body it moved and where to, and that line means the level file wants fixing.

---

## 5. Working agreements

- **Fabio owns all git operations.** Do not run git commands unless asked. He reviews the
  working tree before committing. Provide a commit message; he commits.
- **Comments are single-line and sparse.** A `<summary>` occupies one line including its
  closing tag. Long explanations belong in the commit message or here, not in source.
- **One source of truth for levels: JSON.** No C# fallback layouts.
- **Tools are separate projects in the solution**, not scripts.
- **Claude does not generate raster art**, and does not suggest image models for character
  frames. Claude authors flat SVG for props and backdrops, writes rig keyframes, and runs
  `PMNGInk`.
- **Build-clean and boots-clean prove almost nothing.** Both of the worst bugs in this
  project passed those and were caught by Fabio playing. State plainly what was verified
  and what was not.

---

## 6. Where the demo content lives

A second crate sits on the mound `GRS02` at x 760, rails 700–880, in the first seconds of
level 1. It is there to show a crate resting on a surface line and riding the slope; the
rails keep it out of the pit either side. Nothing depends on it.

The rest is on the long platform `GR001` (x 3532–5532, collider top y 714):

| x | Thing |
|---|---|
| 4400 | Crate `GR032`, rails 4300–4640 — the right rail stops it *on* the plate, so it can never be shoved past and strand the puzzle |
| 4560 | Pressure plate `GR019`, `Requires: Pushable`, squashes 55% when held — the only opener. Opening plays `HT017DK` |
| 4900 | Door `GR033`, 234px tall at scale 0.25, sinks into the floor over 0.45s; solid as far as it still stands. The first opening cuts the camera to it for 1.2s, and `StartsOpenIf` keeps it open across a death once the checkpoint at 5000 has been passed |
| 5250 | Floor switch `GR019`, `Requires: Player`, `After: door.open`, fires `lift.call` once then stays depressed |
| 5582 | Vertical lift `GR003`, parked at the top until `lift.go` starts it |

Four emitters sit with them: dust that rides the mound crate at x 760, so the follow is
visible in the first seconds of the level; a smoke vent at 4750 running all chapter,
leaning right on a light `Acceleration`; a dust burst at the door's foot that fires on
`door.open` and settles rather than flying off, on `Drag: 0.96`; and a thin smoke that
rides the lift. The two followed emitters are why the crate and the platform carry
`"Id": "mound crate"` and `"Id": "lift"`.

A third crate rests on the lift at x 5620, unrailed. It is there to show a crate riding a
platform both ways and carrying the player standing on it, and it can be shoved off the
edge — a crate that falls out of the world marks itself `Broken` and is swept, rather than
falling for ever. The restart rebuilds it.

**`MinX` / `MaxX` bound where the player may shove a crate, not where a machine may carry
one.** They are opt-in per crate — equal values mean no rails — and a crate riding a
platform is never clamped by them, or a railed crate would slide along the platform under
it. A crate meant to be pushed off an edge simply has none.

The lift is the whole signal layer in one gesture: standing on the switch publishes
`lift.call`; a reaction waits 1.2s, thuds, kicks the camera 6px and publishes `lift.go`;
the platform starts. Press **Q** and watch the signal list.

A `Once` trigger keeps its last occupancy, so a one-shot plate stays visually pressed
rather than springing back the moment it retires.

The floor switch is gated `After: door.open` and the door's opening is `Remember`ed. The
gate is redundant in play — the switch is behind the door anyway — and is there as a
canary: if conditions or seeding break, the lift never comes.

**A full-height jump clears 136px**, apex to standing feet, at roughly 350px/s of
horizontal speed once drag settles. Any wall meant to stop the player has to beat that
plus whatever they can climb on first — the door is 234px for exactly this reason.

**To skip the walk while testing**, add `"PlayerStart": [ x, y ]` at the top level of the
level file — no rebuild, the level is read from the project folder at run time. Useful
spots in L22: `[ 800, 380 ]` the mound and its crate, `[ 4350, 600 ]` the puzzle,
`[ 5300, 600 ]` the floor switch and the lift. Delete the line to start at the beginning
again. In code the fallback is `Level.PlayerDefaultStartPosition`; the `new Point(470, 160)`
beside the player's construction is its **frame size**, not a position.

Press **Q** to see trigger volumes and colliders. **E** acts. **F4** walks the press
settings — off, paper, paper + haze, half press, full press — naming each on screen as it
lands. It works on the title screen too, though the haze only shows in a chapter.

---

## 7. Phases — the 2.5D pass (planned 2026-10-22)

Fabio's list of 2026-10-22, after Trine 2 (screenshots in `Rotonda2x4/Temp Images/game refs`).
Called **Phases**, not waves, so they never get confused with the old Waves 0–4 and A–F. Each phase
ends with something he can see in a chapter, and each is verified with `--trace` and `--shot` before
it is called done.

| Phase | Name | What he asked for | Size | State |
|---|---|---|---|---|
| P1 | **The ground holds** | A solid bottom; falling out only in places meant for it | small | built 2026-10-22 |
| P2 | **Give** | A solid that sinks under his weight and slowly comes back, like a mushroom cap | small | built 2026-10-22 |
| P3 | **Old wood** | Crates of old wood that shatter into big pieces, hold something, or open a way | medium | built 2026-10-22 |
| P4 | **Depth of the path** | The Trine feel: the path has width, the world has layers right around the player | medium code, large art | engine built 2026-10-22; chapter art to come |
| P5 | **Height** | More play in Y — things up the screen to reach and walk on, while the goal stays to the right | large | built 2026-10-22, ledge catch included; looking up not built |
| P6 | **One stretch, all of it** | A stretch of a real chapter built from the five | authoring | built 2026-10-22 in L21's opening |
| P7 | **Creatures that answer him** | Bosses and creatures that read the player and fight back with some sense, starting with a giant crab at the end of L3 | large | crab built 2026-10-23; land crabs, the farm dog; the majá 2026-10-27 |

All of it is trace-verified in the test bed `L25.json` and **none of it is play-tested yet**.

**Order.** P1 first because every later phase is authored on top of it, and it is cheap. P2 and P3
are small and visible, which matters — the physics waves felt invisible. P4 and P5 are the big ones;
P5 leans on P1 (a well can be a descent rather than a death) and on P2/P3 (mushrooms and crates are
how you get up). P4 can run in parallel with anything, because most of it is art.

### P1 — The ground holds

**Today:** `DeathY` defaults to a plane just under the screen, so any gap in the terrain is a death,
whether it was meant or not. L3 sets 900 and L21 980, which moves the plane but not the rule.

- **`Pits` on the chapter** — a list of `{ "X": ..., "Width": ... }` spans. Inside a pit, a fall
  past `DeathY` kills exactly as now. A pit is authored on purpose and must look like one: a cliff
  edge, dark water, a drop with nothing printed under it.
- **Outside a pit, the level owes the player ground.** A build-time check, `CheckGroundCoverage`,
  walks the chapter in 8px columns and reports every span with no solid and no surface between `TopY`
  and 768 that is not inside a pit. It runs where `IsSpawnClear` runs and for the same reason —
  colliders only exist once textures load — so it lands on the Q console and in `--trace`.
- **A fall outside a pit is a level bug, so it is not punished.** He is put back on the last
  ground he stood still on (a static solid, not a mover, and not within a body width of an edge),
  after a short fade, with no life lost, and the trace writes `UNPLANNED FALL at x`. That is a
  recovery, not an invisible floor — nothing is added to the scene, so the realism rule holds.
- Crates and rocks keep today's behaviour: one that leaves the world is marked `Broken` and swept.

**Verify:** run L3 and L21 with the check on and read the gap list — that list *is* the authoring
work for this phase. Then `--start` over a known gap and `--hold Right`: inside a pit he dies,
outside one he is put back and the trace says so.

**Built 2026-10-22, trace-verified, not play-tested.** `Level.Ground.cs` holds all of it.

- `Pits` on the level file, checked by the validator (no width, overlapping). `IsInPit` is the one test.
- **The pit is decided as his feet leave the view, not at the death line.** The first version asked
  at the death line, and air steering had carried him 16px past the right edge of a pit by then, so
  a pit fall was recovered instead of killing. Author a pit to cover the whole hole regardless.
- Outside a pit, below `RecoverY` (the death line, never above the bottom of the view) he is put back
  on `lastSafeGround` with a 0.6s fade from black: still ground, nothing that moves, breaks or hurts,
  under his middle and 28px either side. Sampled every ten frames; cleared on restart, so before he
  has stood anywhere it falls back to the respawn point.
- `CheckGroundCoverage` runs after `CheckSpawnPoints`, in 8px columns from x 0 to the furthest
  solid, and counts statics, traced surfaces and a water bed as ground; movers, pushables, pendulums,
  ropes, pulleys, doors and drop platforms not. Gaps under 24px are ignored. A pit with ground under
  all of it is reported too. The Q overlay draws pits red and gaps orange.
- Traced: L3 off the end of the log at 2474, no pit, put back at 2240 with no restart, three times
  running; the same walk with a temporary pit over the hole falls and restarts at the respawn as before.

**Where the chapters stand: no pits are authored yet, so for now no fall kills anywhere.**
L3 reports 8 gaps — 2472-2624, 5448-5600, 11304-11544, 12024-12064, 13280-13552, 14344-14616,
14984-15024, 16680-16880, all where a traced surface ends; the two 40px ones are slots between
terrain pieces rather than trenches. L21 reports 79, being a chapter of platforms over open drops.
Each one is either a pit to author or ground to add; that call is Fabio's.

**`EveryGapIsAPit: true`** on a chapter brings back the old rule — every fall kills — and turns the
gap report off. L21 carries it, at Fabio's word, until it is reworked; traced, a fall into its gap at
6256 dies and restarts at the checkpoint as before. L3 has neither pits nor the switch, so for now no
fall in it kills.

### P2 — Give

**A capability, so any solid can have it** — a mushroom cap, a plank bridge, a branch, a board on
two stones. Lives on `SpriteModelBase` beside `Hurts` and `Toughness`, one class in
`WorldObjects/Capabilities`, one line in the registry.

| Field | Meaning | Default |
|---|---|---|
| `Give` | Pixels it sinks while he stands on it | 0 (off) |
| `GiveImpact` | Extra sink per unit of landing speed, so a fall from height presses deeper | 0.02 |
| `GiveReturn` | Seconds to come back once he leaves — slow, this is the mushroom | 0.8 |
| `GiveBounce` | How far it overshoots on the way back, 0–1. A cap wobbles; a plank does not | 0 |
| `GiveSquash` | How much the picture flattens at full sink, for soft things | 0 |

- **Down fast, up slow.** A landing is an impulse into a spring-damper on a vertical offset; the
  standing weight holds it at `Give`; leaving lets it ease back over `GiveReturn`. Two rates, because
  a single spring either slams down too slowly or springs back too fast.
- **Crates are weight too.** A crate resting on it counts by its `Weight`, so a mushroom under a
  crate sits lower and a plate-style puzzle falls out for free.
- **Riding is already solved.** The solid sets `Displacement` each frame and is registered as a
  mover in `SolidIndex`, so the player and anything stacked on it follow through `ISupported` /
  `RideVertical`, with no gap opening under his feet.
- Flat pieces first. A traced (sloped) piece needs its surfaces offset too; `SlopedMovingObject`
  already moves surfaces, so it is the template when wanted.
- A soft creak or thud on landing, chosen per material.

**Later, not in this phase:** `ResponsiveObject` — the platform that drops when stood on — is Give
plus a break after a delay. Worth re-expressing it that way once both exist.

**Verify:** `--trace` writes the solid's offset; land on it from a jump and from a ledge, and read
that the offset is deeper for the higher fall, returns over ~0.8s, and that the player's
`Contact.Below` never drops while he stands on it.

**Built 2026-10-22, trace-verified, not play-tested.** `StillObject.Give.cs` and `GiveCapability`.
Only on a `still` object — anything else moves itself and the two would fight; the validator says so.

- **What changed from the plan:** `GiveImpact` is *extra pixels per 100px/s of landing speed*,
  default 1.5, added to the spring's target and fading over 0.2s. Kicking the spring's speed
  instead did nothing at all: the press spring is critically damped at rate 30, and its damping ate
  the kick inside one frame. Traced: landing at 550px/s pressed the 14px cap to 17.6, then eased it
  back to 14.
- **"Pressing" means something is on it**, not "the target is below it". Asked the second way, the
  landing's fading extra never quite reaches zero, so the moment a bouncing cap passed above rest it
  counted as pressed and the stiff spring killed the bounce. Traced after the fix: 14 → −2.3 → 0.
- He is carried by its `Displacement` the same frame, or a quick press would leave him a pixel in the
  air and he would read as falling. Crates ride it through their own support code and count by
  `Weight`: a 1.5 crate held the 8px plank at exactly 12.
- `GiveSquash` flattens the picture on its base and moves the collider top with it, so his feet stay
  on the drawn top. Not judged by eye yet.
- The trace writes `landed on at`, `deepest` and the sink every ten frames.
- **Test bed:** `Content/Levels/L25.json`, "Taller", reached only by `--level L25` (L24 ends the run and
  the map reads `Chapters.json`). The plank is at x 500 and the cap at 950.

### P3 — Old wood

**What exists:** `Toughness`, `BreakSignal`, `BreaksOn`, `BreaksInto: Splinters` (thin shards as
particles), restart that keeps a broken thing broken. **What is missing:** big pieces, ways to break
wood other than shooting, and anything inside.

- **`BreaksInto: "Planks"`** — the solid's own picture cut into four to seven big pieces along its
  boards, each a short-lived debris body: flung out from the hit with a spin, falling, landing on
  the real ground (`TryGetSurfaceY` and collider tops), one dull bounce, a moment lying there, then
  a fade. Not solid — debris that trips him is a nuisance. Drawn in the crate band. Splinters and
  dust go with it, so the two read as one break. **No extra art: the pieces are the crate.**
- **Ways to break it:**
  - **The kick breaks wood.** `ResolveKick` only looks at enemies today; it also hits solids with
    `Toughness`, with `DamageTable.Kick`.
  - **Weight from above.** `BreaksUnder`: a landing faster than this breaks it — a stomp from a ledge,
    a falling block, a rolling rock.
  - **A crate that falls far breaks itself.** `BreaksOnFall` on a `pushable`: shove it off a ledge and
    it shatters at the bottom. That turns "push the crate" into "push the crate *somewhere*".
- **Each hit shows.** A crack plate over it as `Toughness` runs down, two stages, and a small jolt
  per hit, so a crate that took a blow and held is visibly closer to going.
- **`Contains`** — world objects built with the crate and released when it breaks, at its middle.
  Any kind: a pickup, a rock that rolls out, a bird that flies off. That needs a small new kind,
  **`pickup`**: touched, it gives health or ammo through `RunState`, plays a cue, and publishes a
  signal; restart remembers it was taken.
- **Passage** already works — a breakable solid blocking a hole is the whole mechanism. What changes
  is that it can now be wood, kicked through, falling apart properly.
- **Art:** an old crate in two or three variants — slatted, boarded, a barrel-like drum — authored as
  SVG in `art/props` (straight lines only) in ocre with the key plate, plus the two crack plates.

**Verify:** `--script` a kick at a crate and `--shot` the frame after: pieces in the air. Trace the
pieces landing on a slope. Break one, die, restart from the checkpoint: still broken, contents not
duplicated. Push a `BreaksOnFall` crate off a ledge, and push one off a step too short to break it.

**Built 2026-10-22, trace-verified, not play-tested.** `StillObject.Wood.cs`, `ParticleEngine_Planks`,
`PickupObject`, `RevealCapability`; art `PR016CRATE`, `PR017BOARDS`, `PR018CRACK1`, `PR019CRACK2`.

- **Measured by the drop, not the speed.** Both the player and a crate reach their 550px/s top fall
  speed inside about 80px, so speed cannot tell a stomp from a hop. `BreaksUnder` and
  `BreaksOnLanding` are drops in pixels: the player's from the top of his time in the air
  (`DropHeight`), a crate's from where it last rested. Traced: a 196px drop broke the crate; an
  ordinary jump onto the same crate landed him on it and it held.
- `BreaksOnFall` became **`BreaksOnLanding`**, and **`Contains` became `HiddenUntil`** on the thing
  inside, which the crate's `BreakSignal` names. Any object can be hidden that way, not only a
  crate's contents, and the signal is checked and remembered like every other. Revealed, a pickup
  hops out and lands on the ground beneath.
- **The kick hits breakables**, once per kick, in a 24px reach in front of him. Only where combat
  is enabled, since the kick is; in a no-combat chapter wood breaks by weight. Traced: two kicks
  took the 60-toughness boards down.
- **Planks:** the picture cut into two to four boards along its long side, each torn once; flung,
  one dull bounce on the real ground under it, eased flat, faded. A thinned burst of splinters goes
  with them. At 64px the crate came apart as confetti; redrawn at 96×90 it breaks into four
  readable boards.
- **Each blow shows:** a 0.18s jolt and a crack plate over the box, the second once half the
  toughness is gone. Drawn by the level's draw loop, so every kind gets it.
- **`pickup`:** walked into, gives `Health` (up to full), plays `Cue`, publishes `Signal` — made
  from its Id when absent — and a checkpoint remembers it was taken.
- **A remembered `BreakSignal` now means already broken**, whatever broke it, so a restart cannot
  stand a crate back up round the coconut it held. Traced: break, pass a checkpoint, die in the pit,
  and the rebuild writes `old crate already broken` and `coconut already taken`.
- Test bed in L25: the old crate and its coconut at 2400, a shelf crate at 3040 to shove off
  (126px drop, holds; crates break from 180), the boards at 3500.

### P4 — Depth of the path

**What Trine actually does.** The players do walk a line. Look at the screenshots: the depth is all
around that line, not in it.

1. **The path is a tread, not an edge.** The walkway in the first shot has a top face; the feet sit
   in the middle of it, so its back edge is above them and the path visibly continues behind.
2. **Things in front of the line.** The big leaf, the candles, the dark foliage at the bottom are
   between the camera and the player, and cover him and the path in places.
3. **Things just behind the line, moving slightly slower.** The stakes, the mushrooms, the gear —
   close enough to read as near, far enough to slide a little against the path as the camera moves.
4. **Haze between depths**, so distance reads as paleness.

**What the engine has:** far parallax layers with `Fade` (4); the "Bottom" grass layers drawn over the
player (a weak 2, full-width tiles only); world props at exactly the world's scroll rate, all behind
the player. 3.7 already names the gap: *depth separation stops at the parallax layers.*

- **The tread is an art and tracing convention, no code.** Terrain is drawn with a top face 20–40px
  deep, and the surface is traced along the middle of it in `PMNGBishop`, not along its back edge.
  The contact shadow lands in the tread and does most of the work. Not a Z axis: still one line.
- **`FrontTexture` on terrain** — a second picture registered to the same position and scale, drawn
  in the foreground pass: the front lip of the tread, stones, roots, tufts, overlapping his feet by a
  few pixels. Same culling as its terrain; a depth of its own in the foreground pass (invariant 14).
- **Depth props.** `Depth` on a non-solid scenery object: 1 is the world, under 1 is behind it and
  scrolls slower, over 1 is in front and scrolls faster. Drawn at
  `Position + Camera × (1 − Depth)` on both axes, culled by where it appears, never collides. Behind
  props wash toward `Haze` by how far back they are; in-front props darken toward the key ink, which
  is exactly a silkscreen silhouette — Limbo and Trine both frame the play with near-black shapes.
- **An occluder must not hide him.** `FadesOverPlayer` lowers a front prop's alpha while it covers
  the player, and the authoring rule is that nothing in front sits on the line he walks for long.
- **A path that turns away.** At the ends of a stretch, the trail art bends back into a `Depth < 1`
  prop, so it reads as continuing into the distance. Art only.
- **Art:** terrain treads and front lips as SVG (`art/props` / `art/backdrops`), and the organic
  foreground silhouettes — leaves, branches, roots — are the best use of Fabio's scanned drawings
  through `PMNGInk drawings`, because straight-line SVG cannot do a leaf well.

**Verify:** `--shot` the same place at two camera positions and compare: behind props have slid
less than the path, front props more. One `--shot` before and after on the same spot, side by side,
for Fabio to judge.

**Built 2026-10-22, shot-verified, not play-tested.** `Level.Depth.cs`, `DepthProp`; art `PR020FRONDS`,
`PR021VINES`, `PR022TREAD`, `PR023TREADLIP`. In L25 from x 4200.

- **A depth prop is a `still` with `Depth` other than 1**, and it is not a solid at all: kept in
  its own list, out of the broadphase, culled by where it appears. `Fade` and `Darkness` override
  the defaults (paler the further back, darker the nearer); `FlipX` mirrors it.
- **It sits exactly where it was authored when the view is centred on it**, and slides by the
  difference in depth from there. Anchored at camera 0 instead, a 1.3 prop at x 4500 was over a
  thousand pixels from where it was put — unauthorable.
- **The haze behind is laid on in the prop's own shape**: a white cut-out of each picture, made once
  and disposed with the level, drawn over it in the haze colour, because a tint can only darken.
  Behind props draw at 0.150–0.195, behind the terrain band and in front of nothing else that matters.
- **Front props darken toward the key ink by multiplying**, which a tint can do; at 1.3 they are a
  dark turquesa silhouette. They draw in their own camera batch after the grass layers.
- **`FadesOverPlayer` is opt-in.** On by default, a front prop's box overlapping his turned the
  whole clump into a grey ghost when no leaf was over him. The rule is to keep occluders off his line.
- **`FrontTexture`** on any world object: a second picture at the same place and scale, drawn in a
  camera batch after the world and before the grass. The boardwalk's tufts sit over his shoes.
- **The tread** is the boardwalk's 36px top face with its surface traced at y 28, the middle: the far
  edge runs on behind his feet.
- Measured across two shots 400px apart: boardwalk 400, fronds (1.3) 520, palm behind (0.82) about 330.

**The L3 beach, 2026-10-23: a tread around creatures.** Fabio asked for the crabs' sand to read like
Trine's log walkways rather than a line. A single sloped tread would not do there: anything that sinks
into the sand (a buried crab, one ducking into its hole) has to go behind the near half of the face
but stay in front of the far half. So one face is drawn once and pressed in two pieces:
- **`PR045TREADA.svg`** is the whole top face, 50px deep: far edge at y 4–9, near edge at 46, his
  line at 26. It is never pressed whole. The prop sheet presses it twice with **`From` and `Crop`**
  (new in PMNGInk, cut after pressing, so the halves are the same pixels):
  - `PR045TREADAFAR`, rows 0–26: a still with **`Tread: true`**, a depth prop at exactly the world's
    rate, drawn behind everything that stands on the line (0.150).
  - `PR045TREADANEAR`, rows 26–50: a `Passable` still in the terrain band, in front of whatever sinks.
  - Over the burrow the near half is left out; the plug is that patch, and after it caves in the
    far half is the hole's back rim.
- **The lip**, `PR046LIPA` (beach grass, turquesa), is the tread's `FrontTexture`. Depth props take
  one now, drawn with the solids' lips.
- **The sand blocks** keep their collision (the box from 640); their outline moved down 20px, so their
  top strip is clear and the near half shows there. Ashore has the same three pieces (`PR047`, `PR048`).
- The giant crab's limbs stay folded while it is buried or rising; the burrow's cut-away showed them.

**The plane, 2026-11-14 (L2 before the church, CHURCH_PLAN.md).** Fabio: the buildings are drawn as solids seen at a slant while he
walks a flat strip, so their far corners float. His plane needs depth, the far layers do not. The tread there is 134 deep (590 to 724,
his line 660), deep enough for the church front's whole foot, and what lies on it runs into the depth at the front's slant
(`tools/ballpen/oblique.py`). One stretch for now, for his judgement before any other.
**Approved 2026-11-15 for the whole game**: "I don't want the player walking on a thin 2D line ever." Every new ground is drawn on the
deep plane (`tools/levels/plane.py`, the ballpen skill's "The plane he walks has depth"); L2's town is on it from 0 to the ship's bow,
the backdrop's land layers drawn higher by the far edge's rise (CHURCH_PLAN.md). The Nordstrand's decks and the other chapters next.
- The ripples and tufts were laid out once by a throwaway script; the SVGs are ordinary sources now.
- **The line rises and dips** (same day, at his ask): over a dune to 602 and down to 656 before the
  crab, flat from 21141 on, so the arena, the burrow and the cliff are as they were. `the beach` is a
  `sloped` piece now, its canvas from 590, the walk line traced with walls down both sides (the
  burrow's left wall is that segment). The tread and the lip follow the same profile, and the tread's
  halves are split along it rather than cropped: PMNGInk's **`Line` and `Keep`** (above or below).
  The profile lives once in a throwaway script; the numbers are in L3.json and props.json.
- Land crabs stand on the ground under them (`GroundBelow`) and their holes sit on it; the giant crab
  keeps its start height, which is right only because its arena is flat. **Since 2026-12-11** every animal that walks
  (`GiantCrab`, `LandCrab`, `FarmDog`, `Pig`, `Animal`, `Boa`) derives from `Walker` (`WorldObjects/Creatures/Walker.cs`): it
  stands on the player's ground (`GroundBelow`, his step height and snap), stops at a face it cannot step, and falls with his
  gravity off an edge. `Animal` keeps the terrain lines under its plane (`TerrainBelow`, never an edge where there is none).
  The giant crab had been left unshifted by the +5000 of 2026-12-06 and floated on the beach curves at 21440; it is at 26440
  again (`l3_shore.py`), its fight traced to the slam and the hit, the three-kick flight not traced again.
- The checkpoint at 20672 moved up to 430, onto the dune.

**All of L3, laid over the photos (2026-10-23, Fabio's pick over replacing them).** Every walkable top
of L3's traced ground before the beach carries a tread: 25 stretches, `PR049TREAD01`–`25` with lips
`PR049LIP01`–`25`, from the crown rock to GRS07's last rock.
- **`tools/treads/treads.pl`** writes them from the level's own traces. It walks each surface's
  segments and keeps those no steeper than 45° with an even count of lines above them (a floor, not
  an underside or a wall). It joins them into runs, cuts runs near every 2048px, and writes each run's
  face and lip SVG, plus the sheet, level and Content.mgcb snippets to paste. Re-run it if a trace changes.
- **`Over: "<ground Id>"`** on a tread: the photos reach above their traced line, so the far half
  would vanish behind them. A tread laid over one draws just in front of its own picture
  (`PlaceTreadsOverGround`), so whatever already sat behind that photo, like the stump's foot, still
  sits behind the face.
- **Plates draw at 0.131**, on the face and in front of the ground, instead of 0.2, where they were
  behind the treads and even behind the behind-props.
- The beach keeps its own treads behind its creatures (0.1492), because its sand was redrawn to sit under them.

**The shore past the crab (2026-10-24, Fabio: "L3 is too short").** Ashore no longer ends the
chapter. The beach runs on 3,560px, from 22631 to `landfall` at 26191, all silkscreen SVG from one
walk line in `tools/shore/shore.pl`:
- **The dunes**, 22631–24031 (`PR050SANDE`): low rises and dips, with a second crab colony (land crabs
  6–9, three holes) and shells, a conch, a coconut and a dead crab.
- **The creek mouth**, 24031–24771 (`PR051SANDF` and `the creek`, water at 660 over a sandy bed at
  790): he walks down the bank, swims across (the Swim row) and walks out. Its drawn bed sits on the
  line he walks, since no tread covers it.
- **The stones**, 24771–25971 (`PR052STONES`, turquesa boulders): *"Arriba por piedras"*. Two steps
  to jump, 70px and 84px, under the 136 a full jump clears.
- **The rise**, 25971–26431 (`PR053SANDG`), where `landfall` ends the chapter.
- Treads with lips over the dunes and over the stones and rise (`PR054`–`PR057`), grass only on sand.
- Checkpoints at 22300, right after the crab, and 24791, before the stones.
- **Traced:** from 22300 holding right, the colony empties and he swims the creek and stops at the
  first step. Two jumps take him over the stones to `landfall` and L21. Walking back left, he swims the
  creek the other way and walks out.

**Inland, and his drawings in three layers (2026-10-24, Fabio: "extend L3 beyond the crab a lot more", a
scenery walk).** Past the rise the chapter runs on 8,000px, 26429–34429, and `landfall` moved to 34000.
- **Five ground pieces of 1600px**, ocre with papel treads and grass lips, from one walk line in
  `tools/inland/inland.py`: the grove (`PR058`–`PR060`), the grove's end (`PR061`–`PR063`), the hollow
  (`PR064`–`PR066`), the hillside (`PR067`–`PR069`) climbing to 300, and the ridge (`PR070`–`PR072`).
  No gaps, slopes walkable at a run. Checkpoints at 28800 and 31700.
- **A tiling piece takes `OffsetX: 0` and outlines that run off the canvas** (`Flood: top` for the ground,
  `top,bottom` for a tread). The default sideways misregistration left two clear columns at every join,
  and edge outlines drew a seam line.
- **Fabio's scanned drawings** (`Palm02`–`Palm06`, `Tree01`, `Stump01`, `Chip01`, `Dorado01`) go through
  `tools/drawings/ink_cutouts.py`: pen solid negro, papel inside trunks and bodies, gaps open, as Palm01.
  He rejected soft pen alpha: grey and see-through.
- **Placed through the whole chapter by `tools/inland/plant.py`** (seeded; run it on a file without them):
  26 behind (`Depth` 0.6–0.92), 12 on his line like Palm01, 7 in front (1.15–1.3), half `FlipX`, never the
  same picture twice running. He asked for fewer after a first pass of 105 read as crowded.
  - **Behind:** foot just under his line at the height the view will have there. The view keeps the ground
    mid-screen above y 384 (`camY = min(0, ground − 384)`), so a fixed height sank them behind the hills.
  - **On the line:** listed just before the ground they stand on, so it covers their foot; kept off the
    puzzles, the crossing, the lair and the crab colonies.
  - **In front:** single tall palms only, the crown's lower edge 160px+ above his line, the foot below the
    view. The double palm's second crown lands on him.
- **Traced:** from 26000 holding right and run, he walks on ground to 33925, the two checkpoints save and
  `landfall` fires. Shot-verified at the grove, the hollow, the ridge and three front palms.
- **No foot shows (same day, Fabio: "some of my new palms look like floating").** `tools/inland/floats.py`
  slides every drawing through each view it is seen in, as `DepthProp.Apparent` draws it, and measures its
  foot against the ground in front (the tread's far half covers 10px above the line). Water is a hole: no
  palm stands in the sea. `plant.py` uses the same check: a prop behind sinks until its foot never shows,
  or goes elsewhere if that would bury more than 30% of it; one on the line that would hang over a step
  or an edge moves on. Eleven had shown, up to 184px over the drop at the end of the photographed ground.
- **The backdrop palms are his drawings.** The flat SVG palms came out of the dune and coast tiles, and
  the chapter read as a desert, so his palms went back in their place: `ink_cutouts.py --backdrop`
  renders them small (110–260px) with the same pen, into `art/backdrops/drawn/`, and each tile's
  `Drawings` in `art/backdrops.json` lays them over the pressed print by PMNGInk (new: a list of PNGs and
  where, drawn before any `Crop` or `Line`). `tools/drawings/backdrop_palms.py` stands them on the
  tile's own skyline, clear of the seams.
- **Reviewed** in 28 shots, every 1,200px from 700 to 33,100, and again at the crossing, the creek, the
  mushroom and the ridge.

### P5 — Height

**What exists:** `TopY` lets a chapter climb, and the camera rises after the ground he stands on
(L3 uses −600). The rope swings him. **What is missing** is almost every verb that takes a player
*up* in a platformer, and any way for the view to go *down*.

- **Jump-through ledges** — `OneWay` on any solid: solid only to a body whose feet were at or above
  its top the frame before and that is falling. He jumps up through it from below and lands on top;
  **Down + Jump** drops back through. Crates rest on one; the ceiling search skips one. This is the
  single most important piece — branches, shelves, scaffolding and balconies are all one-way.
- **Climbables** — `kind: "climbable"`, a passable volume: a vine, a ladder, a hanging net, a
  drainpipe. Up or the act key takes it; Up/Down climb, Left/Right move along a net, Jump leaves.
  Needs a climb row on Martí's sheet — a rig pose for Fabio; until then a held pose stands in.
- **Ledge catch** *(optional — Fabio to decide)*: a jump that falls just short of a ledge top, within
  about 16px, catches and pulls up. It makes the 136px jump feel generous on vertical routes. Needs
  a hang and a pull-up pose.
- **The view can go down.** `BottomY` lets a chapter's camera sink below 0 — a well, a cave, a
  riverbed — where today it only ever rises. With P1, a hole can be a way down rather than a death.
- **Looking.** Holding Up or Down while standing still for half a second eases the camera ~150px that
  way, so he can see what is above before committing — the invitation to climb.
- **Authoring rule: two storeys.** The goal stays to the right, but every couple of screens there is
  an upper way — reached by a mushroom (P2), a crate stack, a vine or a one-way branch — that rejoins
  the main path, and pays for the detour with a crate holding something (P3).
- The validator warns about anything placed above `TopY` or below `BottomY`, which the camera could
  never show.

**Verify:** `--start` under a one-way ledge, `--hold Up` / `--script "X@0-0.3"` to jump through,
read the landing in the trace; then Down + Jump to drop. Climb a vine to the top and leave it by
jumping. `--shot` with the camera lowered into a well.

**Built 2026-10-22, trace-verified, not play-tested.** `OneWayCapability`, `ClimbableObject`,
`UserControlledSprite.Climb.cs`, `BottomY` and the look in `Level.Camera.cs`; art `PR024BRANCH`, `PR025VINE`.
In L25: branches at 1250 and 1420, the vine at 1690, a high shelf with a crate and a coconut.

- **`OneWay`, on a `still` only**, is decided in the box collision every plain solid shares: a
  horizontal pass never touches it, and a vertical one only when the body's feet were within 4px of
  its top the frame before, it is not rising, and it is not dropping through. It is never a lid, never
  a wall to a crate, and never a blocked spawn. Traced: from the ground under a branch he jumps up
  through it and lands on it; Down + Space on it drops him to the ground.
- **Falling, a one-way steps him up like a solid does**: his feet may be up to `StepHeight` (20) below
  its top. Without it, making L3's rock shelf one-way (2026-10-22, Fabio's word) narrowed the jump onto
  it from the far car: take-offs at 3.5s and 3.6s of `--start 7200,400 --script "Right,LeftShift@2.5-2.9;
  Space@2.5-2.9;Right,LeftShift@T-T+0.6;Space@T-T+0.4"` fell into the pocket, where 3.2–3.6 had all
  landed. With it, 3.2–3.6 land and 3.7 falls short, as before; a jump from the floor under the
  shelf passes up through it and comes back down to the floor, and the rock stays on it.
- **Two bugs the traces found.** A spawn's `previousBottom` started at 0, which a ledge reads as
  "coming down onto me", so anyone spawned under one was teleported on top — now set at construction,
  respawn and recovery. And the Space that dropped him counted as fresh the next frame, with coyote
  time still open, so he jumped straight back onto the ledge.
- **Climbing**: Up takes a climbable in the air, or from the ground on a fresh press; Up/Down climb at
  180px/s — three whole pixels a frame, since 2.5 was rounded to 2 by the move. Space leaps off; at the
  top a step to the side steps off. His feet stop a pixel *inside* the top: level with it, the boxes
  only touched, he was let go, fell and took it again for ever. A narrow climbable holds him to its
  middle; `Wide` lets him cross a net. He keeps the jump pose until a climb row exists.
- The camera treats a climb as ground. Traced: up the vine, onto the shelf, camera from 0 to −263.
- **Looking down**: Down held half a second while standing still eases the view 170px lower; traced
  −263 to −93 and back. **Looking up is not built**: Up is a jump key, so it has nothing free to use.
- **`BottomY`** lets the camera sink below 0, and the death line, the recovery line, the coverage check
  and the overlay all read `WorldBottom` now. A chapter that uses it needs ground art reaching its new
  bottom, or the transparent strip shows.
- **Used in L3 since 2026-10-23, for the crab's burrow (P7).** Three things it needed:
  - **`Deeps`**, the x spans where the view may sink. L3 has old pockets below 768 under the pulley
    that the view was never meant to follow, so `BottomY` alone would have opened them up.
  - **The view only sinks once his feet go below the old framing** (`SinkLine`, 640 of 768).
    Otherwise standing on ordinary ground in a deep put the beach mid-screen.
  - **Solids are switched on for the world's whole height**, not the view's. The view lags a fall,
    and the tunnel floor below it was not there to land on; the culling was always meant to be by x.
  - The near grass layers fade over the first 120px the view sinks, or they hang over the cut-away.
- **Out of the camera's reach** — built at load, not in the validator, because sizes come from the
  textures: `CheckOutOfView` names any object wholly above `TopY` or below `WorldBottom` on the Q console
  and in the trace. Clean on L3, L21 and L25; traced with two L25 branches moved out, both named.

**The ledge catch, built 2026-10-22 at Fabio's word, trace-verified.** `UserControlledSprite.Ledge.cs`.

- **What a jump already reached.** His feet peak 135px up (the jump pose's box is shorter than the
  standing one), and the horizontal pass already lifts a body onto any top within `StepHeight` (20) of
  its feet, so a plain jump lands on tops about 150px up. A catch that only rescued 16px would add
  almost nothing.
- **By the hands since 2026-10-23, at Fabio's word.** Falling, pressing toward it, a top anywhere from
  `HandReach` (10px) over his head down to his feet, that his feet never got above, with room to stand
  on it. It was 32px past the peak; the hands put a whole body-height more wall in reach, so tops
  over about 290px (feet peak 135 + body 146 + reach 10) from the ground he jumps from stay out of it. He hangs 0.15s — Down
  lets go — then pulls up, rising before leaning on.
- **Drawn with SS001SZ row 15, ClimbLedge.** The frames are pinned to the ledge corner, and the climb
  starts on the frame his body is already at, 0.07s a frame from there: a top at his head hangs
  (frame 0–1), at his waist starts pulled half up (2), at his feet starts with the knee over (3).

- **`"NoLedgeCatch": true`** on any solid keeps a top out of the catch. **L3's rock shelf carries it**:
  it is 160px above a pulley car at rest, inside the new reach, and the pulley puzzle depends on it
  being out of reach. Any other top a chapter keeps out of reach on purpose needs the same.
- Catchable: statics, traced terrain, breakables, give and one-way pieces. Not: movers, crates,
  pulley cars, doors — the same list the ground check counts as lasting ground.
- Traced in L25 on a pillar at 3300 (seated on the ground, a step crate beside it). With the 32px
  catch: 27px short, caught and pulled up and walked on; 47px short, fell back; 27px short with
  `NoLedgeCatch`, fell back. With the hands: a full jump from the step (`--start 3195,440`) 26px
  short, from frame 3; a tap jump 101px short, from frame 2; a jump from the ground east of it
  (`--start 3480,500`, Left) 125px short, hangs from frame 1 facing left; all pull up.

### P6 — One stretch, all of it

A stretch of a real chapter, around two screens, rebuilt with treads and front lips, depth props in
front and behind, a mushroom that gives, an upper route by one-way branches and a vine, an old crate
up there holding something, and ground underneath everywhere except one deliberate pit.
**Suggested: Dos Ríos (L21)** — it is forest, which is what the reference shots are. Fabio picks.

**Built 2026-10-22 in Dos Ríos, x 100–3450 (the start to the first gate), trace-verified, not play-tested.**
Fabio chose L21, and Give stays resistance only: no mushroom bounce.

- **Ground route:** the boardwalk tread with its front lip from 900 to 1860, flush with the ground; the
  mushroom at 1000 (`PR026MUSHROOM`, new, a stemmed cap that stands on the ground, Give 14) is jumped
  onto, not walked past; **the pit** is the 128px gap at 2100, made by moving the second ground slab to
  2228. L21 keeps `EveryGapIsAPit`, so the pit kills and restarts like every other L21 gap.
- **Upper route:** mushroom → low branch (1250, top 480) → high branch (1480, top 360) → the canopy
  deck (GR014 at 1720, top 250) holding an old crate with a coconut; or the canopy vine at 1660 from the
  ground straight up to the deck. The deck runs over the pit, and its end drops onto a one-way branch
  at 2330 past it — the reward for going up is the coconut and skipping the jump.
- **Depth:** a guao behind at 450 (0.9) and at 3000 (0.85, flipped), fronds in front at 720 (1.3),
  vines hanging in front at 2700 (1.15).
- Traced: each jump of the upper route lands (the mushroom sank to 20, the 14 plus the landing, and
  settled); two kicks break the crate and the coconut gives 20 life; walking off the deck lands on the
  way-down branch at 2351; the vine climbs from 559 to the deck and a step right walks onto it. Ground
  route from the chapter start: a walking jump over the pit clears from take-offs 1.5–1.9s after 1880,
  a late one falls and restarts; with both jumps he reaches the gate and `gate1.open` fires.
- **Not judged by eye:** silkscreen props over L21's photographic forest clash, as the bricks already do;
  it waits for the chapter's own layer art. The vulture now routes round the deck and swoops on it.

### P7 — Creatures that answer him

Fabio, 2026-10-23: bosses, or creatures in general, that deal with the player more intelligently.
The first is a giant crab at the end of L3. He has to hit it a few times; it runs away and hides,
and that opens the way to what ends the chapter. His choices: the crab's burrow is also the chapter's
way down (`BottomY`), the kick works for this fight only, and it is a crab, not a spider.

**Built 2026-10-23, trace- and shot-verified, not play-tested.** `kind: "creature"` (`CreatureModel`),
`WorldObjects/Creatures/Creature.cs` (body, mind, kick), `GiantCrab.cs`, and `Level.Creatures.cs`.

- **A creature is not a sprite sheet.** It is a cut-out rig of SVG parts, posed in code every frame:
  - shell, eyes, arms, claws, pincers and two-joint legs (`PR027`–`PR033`, rojo);
  - the legs reach the sand by two-bone IK and stride with the ground it covers.
  - Seen from the front, so it never turns: the claw on his side strikes.
  - A stand-in until Fabio draws it; the joints are the parts' pivots, so a drawn set drops in.
- **The fight**, each step published to the trace with its time:
  - **Buried:** only its eyes show over the sand.
  - **Wakes:** when he passes `WakesAtX` it rises and publishes `crab.wakes`, which arms the kick.
  - **Guard:** it keeps a slam's length from him, on the burrow's side of him, inside `MinX`–`MaxX`.
  - **Slam:** the claw goes up with the pincer open, then comes down into the sand for 20.
  - **Stuck:** the claw is in the sand, the one moment a kick hurts it. Any other kick glances off the
    shell and staggers him, without a wound. The slam throws up sand, and the stuck claw itself takes
    the kick, so he kicks what landed beside him.
  - **A hurt shows:** it freezes for 0.12s, the shell is thrown aside and eases back, it blinks dark,
    shell chips fly from the claw and its eyes fold flat. A glance only nudges the shell.
  - **Sweep:** if he crowds it, a low sweep for 10. Walking into its legs throws him back for 5.
  - **Each hurt:** it backs toward the burrow and comes again sooner (shorter wind-up), sometimes
    holding the raised claw a beat as a feint.
  - **After `Hits` (3):** it runs to `BurrowX`, digs in, and publishes `crab.hides`. That caves in the
    sand over the burrow (`BreaksOn`) and takes the kick back.
- **A reaction's `Kick: true/false`** gives the kick to a chapter without combat and takes it back.
  Nothing else of combat comes with it (no firing, no ammo HUD).
- **A respawn starts the fight over**: the rebuilt chapter clears its creatures and the kick, and the
  crab is buried again until he walks back to it.
- **The dust is the fight's (2026-10-24, Fabio's ask).** `Chapter.DustWaits` holds the storm dust down;
  a reaction's `Dust` (0 to 1) and `DustSeconds` thin or thicken it, as a share of the specks drawn. L3:
  `crab.wakes` brings it in over 2.5s, `crab.hides` thins it to nothing over 6s, and a respawn puts it back
  down with the kick. Shot at 5s (blowing), 13s (half) and 18s (gone) of a fight that hides at 10.3s.
- **The lair**, at the end of L3, replacing the GR001 bricks (all silkscreen SVG):
  - the beach blocks with the burrow at 21561, under the crab;
  - the sea cliff on the slab over the tunnel (`PR039CLIFF`, `NoLedgeCatch`, out of reach anyway);
  - the tunnel floor at 1030, and its back wall as a 0.995 depth prop;
  - the roots up the shaft at 22016 (the vine);
  - `landfall`, moved to 22260, on the beach past the cliff.
- **Traced:**
  - From the checkpoint at 20672, three kicks on stuck claws (at 5.35s, 7.95s, 10.25s) hurt it and it
    flees, digs and hides.
  - He walks into the burrow, lands on the tunnel floor with the view sunk to 332, climbs the roots,
    steps ashore, and `landfall` ends the chapter.
  - Left alone it beats him; on respawn it is buried again and wakes as he returns.
- **Not judged by eye yet:** the timings. The wind-up is 0.75s, the claw stays stuck 1.3s, and both
  shorten with each hurt.
- **Land crabs, the small creatures** (2026-10-23, Fabio's pick over a second boss). Five on the beach
  before the giant crab, 20500–20980 (`Species: "LandCrab"`, `LandCrab.cs`, art `PR041`–`PR044`):
  - **Idle:** each potters within 30px of its spot.
  - **Fright:** he frightens one by coming at it inside 230px, or by being inside 120px. It warns the
    crabs within 200px (`Level.AlarmCreatures`, `Creature.Alarm`), so the beach empties together.
  - **Its hole** (`BurrowX`): it scuttles sideways there and ducks in, unless he stands between; it
    peeks out once he has been 300px off for 1.5s, and ducks again if he comes back.
  - **No hole, or cut off:** it runs to the end of its run (`MinX`/`MaxX`), each stopping short by its
    own amount. Cornered, it raises its claws and pinches him if he walks into it (`Damage` 0 here: a
    flinch, as the vulture's peck). Once he is past, it runs the other way.
  - A kick only sends it running. The shared rig helpers (`Part`, `Outward`, `Mirror`, `Turn`) moved
    into `Creature`.
  - **Traced:** walking in from 20600 empties the beach in about two seconds: two duck into holes,
    two are cornered at 20990, one pinches him, and both run back left once he is past.
- **No weather underground:** once the view sinks, rain and blown dust are cut into twelve slices of
  the screen, each stopped at the highest ground in it (`Level.RainFloors`, `AmbienceComponent.DrawUnderSky`).
- **The majá** (2026-10-27, Fabio's pick), a Cuban boa in L3's grove: `Species: "Boa"`, `Boa.cs`, at 27560 with
  its hole (`BurrowX`) at 27760, about 340px long, tail toward him. Trace- and shot-verified, not play-tested.
  - **The body** is twenty lengths laid along the trail its head has made, so it follows the ground and its own
    path; the neck rises into an S when it rears. Ballpen parts on ocre (`BP009`–`BP013`: head, head striking, two
    lengths blotched apart, tail), the eye a socket. A stand-in until Fabio draws it.
  - **Rest:** it lies still until he comes within 190px of any length or 260 of its head, then **rears**, turns
    its head to him and hisses (`Hiss`, a cue made by `tools/audio/hiss.py` from shaped noise, so it carries no
    licence).
  - **Calm:** left 3s with him out of reach, it lies down and **creeps** to its hole (22px/s), goes down it length
    by length, and is gone.
  - **Strike:** inside 250px of its head, a 0.45s wind-up (mouth open), a 0.12s lunge of 150px, then its head lies
    **stuck** on the ground 0.7s, recoils, and waits 0.6s.
  - **The coil:** a strike that lands bites for 10 and coils round him (`IHolds`, new, the bear trap's hold made
    general): pinned, squeezed for 5 every 1.1s, for 2.4s, less with each fresh press, as in the trap. It lets go
    and waits 1.8s before striking again. The near half of each ring draws in front of him.
  - **A kick** on the stuck head hurts it; two and it gives up for its hole at a rush. Anything else only rouses it.
  - **A stone** knocked down within 360px of its head sends it to its hole. The heap `grove stones` is at 26750.
  - **Four ways past, each traced:** wait (roused, backed off, gone in about 20s, then walked through); a stone
    (thrown to 27496, it goes, no bite); two kicks on the stuck head (step in after a short strike, kick, step back,
    again); a strike baited from just outside its reach and a run (Shift) past while it recovers. Walking straight
    in, or walking after the bait, gets him coiled.
  - **Respawn and put-back clear any hold** (`HeldBy`), which the bear trap never did.

### Open questions for Fabio

- **What is inside a crate?** Health and ammo are the obvious pickups, but Patria could do better —
  a page of Martí's verses as the collectible would tie the detour to the story.
- **Tops now in reach:** with the hand catch, which walls in L3–L24 were meant to stay out of it and
  need `NoLedgeCatch`? None has been found yet; L3's rock shelf already carries it.
- **Mushroom bounce:** a `Give` solid that also *launches* him when he jumps from it at the bottom of
  its sink is a natural way up. In, or keep Give as resistance only?
- **Which chapter for P6.**
