# Puzzles for L4 and L5: proposal

Started 2026-11-08. Fabio's ask: puzzles for L4 (la cueva) and L5 (el cañaveral). Use the ideas behind the existing mechanisms (the
bear trap and the rest), but set them in Cuba: there are no bears there. Add new mechanisms where they are needed. The puzzles
should be clever, in the way of Limbo, Zelda, Inside, Metroid and Soul Reaver, and not silly. He picks up things for the jolongo,
**some kept and some spent**, and uses them later. Nothing is always in plain sight, and nothing is hidden only in crates. There is
**back and forth inside a level**, the way Metroid does it.

**Nothing here is built.** It is a proposal for his OK. The questions are at the end.

## What exists, and what it becomes in Cuba

What the engine has now (PATRIA.md 3.1), and what each piece could be in these two chapters. Most of the stand-in art is SVG
(`PR005TRAP`/`PR006TRAPSHUT` is the bear trap in L21). Anything used here gets redrawn in pen with the ballpen tool.

| Engine piece (built) | Cuban form | Where | New code |
|---|---|---|---|
| Bear trap (`HoldsFor`, mash to get free, sets again) | **El lazo**: a majagua noose on a bent yaya sapling (diary: "yaya de hoja fina"), a jutía snare. The noose lies under leaf litter; the bow of the sapling is the only sign. A stone springs it, and the sapling whips up with the noose | L4 | The sprung pose; once sprung by a stone it stays sprung |
| Falling block | **La tumba**: a deadfall. A log propped on a bait stick at a pit's lip. It falls one way if trodden on and another way if struck | L4 | **`Topples`** (below) |
| Pulsed hazard (the old "electricity") | **El panal**: wild bees in a hollow palm (diary: wild bees in a palm). They pour out and go back in on a cycle. Smoke quiets them | kept for a later chapter | Swarm drawing on the pulse |
| Pulley | **La garrucha** of a well (BP390) | kept for later | none |
| Pendulum | **La hamaca**, hung from trunk to trunk (diary) | kept for later | none |
| Breakable, `Planks`, `Vanish` | Dry bejuco burned to ash; a barred door; rotted yaguas | L4, L5 | Burning (below) |
| Water, `Floats` | **El Tacre crecido**: the dry gully found running high at dawn, with trunks on it | L4 | Water `HiddenUntil` (below) |
| Stones (D takes, D throws, creatures hear) | The same stones | both | It grows into "in the hand" (below) |
| Watcher (a sight cone, cover, a blow and no put-back) | A Spanish **flanqueador** on horseback, by day, along the cut field | L5 | Watching by day; the rider drawn |
| `RequiresItem`, `OnLacking`, `Carries`, `HiddenUntil`, `Darks` | All used as they are | both | none |

## The jolongo: two pockets and two hands

Today the jolongo is a set of things that are kept for ever (`RunState.Items`). The proposal gives it three kinds:

1. **Herramientas, kept.** These work as now: a lock asks with `RequiresItem` and says what is missing with `OnLacking`.
   - New in L4: **el machete**. It cuts green bejuco and cuts a lazo free.
   - New in L5: **la aguijada**, the boyero's long pole. It reaches up, lifts a bar through a gap and twists oranges down.
2. **Lo que se gasta, counted.** These are new: `Items.json` gets `"Spent": true` and `"Most": 3`, and `RunState` keeps a count.
   - A trigger with `Spends` takes one when it fires. `RequiresItem` on a spent thing means "at least one".
   - The JOLONGO page shows ×n.
   - **No strand:** everything spent has a source that renews (`Renews` on a pickup, which grows back once he is out of view), and
     every lock that spends one can reach that source without first opening the lock.
   - New: **el hacho de cardona**. The diary has "the cardona for torches": a dry arm of a dead cardón (the art is BP241/242),
     broken off with E. It goes in the bag unlit and is lit at a fire.
3. **En la mano, one thing at a time.** This grows out of the stone. D takes a thing and D throws it or sets it down.
   - It holds a stone (as now), a **lit hacho**, or **an armful of dry leaves**.
   - **His hands are never "full"** (Fabio, 2026-11-08). When he catches a ledge, takes a rope, climbs roots or uses a tool,
     the thing in his hand goes to his belt or the jolongo by itself. He does the climb or the job, and it comes back to his hand
     after. Nothing he holds takes a move away from him.
     - A lit hacho goes into his belt and keeps burning there. So the limits on fire are its time and the water, never the climb.
   - **A lit hacho** burns about 50s and then is ash. Wading deep or swimming puts it out.
     - It carries its own glow in `Darks`.
     - It sets off triggers that want fire (`Requires: Fire`): the fogón, dry bejuco, a trash heap.
   - **What fire does and what the farol does:** the farol (kept) lights the way. The hacho (spent) **burns** things. The machete
     cuts green bejuco, and fire burns dry bejuco. Each tool does its own job.

## L4, la cueva: the shape

The way in is dry, up to evening, with physical puzzles (Limbo, Trine). The cave is one small dungeon (Zelda). The river rises in the
night, under the sleep's fade, which costs nothing to build. The way out is at dawn: the same place, changed (Soul Reaver), and
locks seen on the way in now open (Metroid). It follows the diary: "De mañana nos habíamos mudado a la vera del río, crecido en la
noche, con estruendo de piedras que parecía de tiros" (13 April).

### L4-1 Las trampas del viejo de Mesón (the repechos, about 3600-5600)

"Salimos a buscar a Mesón." Gómez says Mesón was an old man who would not help them. His jutía traps line the climb.

- **The lazo, met first.** It sits on a shelf where he has to walk.
  - Walk in and he is held by the foot until he mashes free. That is the existing grip.
  - A stone thrown in springs it.
  - The sapling's bow is the only tell. It teaches him to read the ground.
- **The tumba at the second grieta.** A guásima log is propped on a bait stick at the near lip, leaning out over the pit.
  - **Tread the stick:** the log drops on him (a blow) and falls into the grieta. He climbs out by the tiers past the thorns
    (another blow). That way always works.
  - **Hit the stick with a stone from back down the slope:** the log falls the other way, across the grieta, and lies there as a
    bridge. Its far end rests on a ledge of the far face, above the tiers. Along it is a high shelf nobody walks.
- **Two ways through, and no strand.** The trick is to see the trap as a tool. This is Limbo's bear trap and Limbo's log.
- **New: `Topples`.** A solid that turns about its foot through a quarter turn on a signal and lies where it lands, with its
  collider swapped. It has two signals and two resting places, one for each way it falls.
  - It is reused at the way out, and later for felling a dead tree with the machete ("Marcos derriba").

### L4-2 El jagüey hueco (el monte claro, on the knoll, about 9000-10500): a page

- **The place.** A jagüey strangled its host tree long ago. The host rotted away and left a hollow cage of roots.
- **From the ground:** a wall of roots. Nothing shows through it.
- **From the top of the knoll (−1040):** a gap shows in its crown below. He drops in through the leaves, which are one-way.
- **Inside:** the page lies on the old host's stump. The inner roots climb out.
- **What kind of hiding:** not a lock and not a crate. A place seen only from above (Metroid's hidden room).
- **The story beat:** the wait, "esperamos, desde las 9, hasta las 2". The companions lie on the yaguas under the guásima while he
  is free to roam. It is a story moment, so they are there.
- **Page:** a diary line of the 12th, his pick from DIARIO.md.

### L4-3 El campamento antiguo (inside the cave, 24600-27200): the machete

The cave becomes a small dungeon, with the camp at its mouth and one back gallery. In order:

1. **The fogón's ember is nearly out.** The wind has piled dry leaves at the back of the cave.
   - He carries an armful to the fogón.
   - The fire takes (`fire.lit`). The cave warms, and the bats pour out.
2. **The camp keeps a stack of cardona hachos**, left there by the men of '68. It is the source that renews.
   - He lights one at the fire.
3. **The back gallery is choked by dead, dry bejuco**, hanging from the roots through the vault.
   - The farol does not move it, and a kick does not either. Fire burns it to ash (`vine.burned`).
   - **Inside: the machete of the Guerra Grande**, rusted, in its leather vaina, on the horqueta of an older rancho.
   - Its line is a stand-in for his words.
4. **The bed.** E at the leaves (BP466): "Dormimos: hojas secas." This is the first night, and it falls in the middle of the
   chapter, not at its end. See *The night and the dawn* below.

**Teaching the hacho before the cave:** one dead cardón on la cuesta gives an arm with E. It is in the bag before he needs one, so
the camp's stack is not the first he sees.

### The night and the dawn (Fabio, 2026-11-08: "dont they sleep there? sounds like the end of a level")

They do sleep in the cave, but only on the first night. The diary has two nights, and the chapter takes both. The 12th ends in the
cave. The 13th begins at dawn: "De mañana nos habíamos mudado a la vera del río". It ends with the second night on the riverbank:
"Cojo hojas secas para mi cama. Asamos boniatos." The first sleep is a turn in the middle of the chapter, as a night at an inn
is in Zelda. The second sleep ends the chapter, so it still ends on a bed of leaves.

What happens, step by step:

1. **E at the bed.** He lies down (the `LieDown` reaction, as at L3's bohío). The screen fades to negro.
2. **The night, in the dark,** with no picture, for about 3s (Fabio, 2026-11-08: 6s "seems too long. Let's try 3 first"):
   - a low roar that grows;
   - the screen shakes in short bursts, the stones rolling like shots;
   - the line: *Crecido en la noche, con estruendo de piedras que parecía de tiros.*
3. **Under the fade the world is swapped,** so he never sees the change happen, only what it left:
   - `river.risen` fires. The dry gully in the saddle is hidden, and the risen water and the trunks the night brought down are
     shown.
   - The sky outside goes from dusk to dawn.
   - The fogón is down to its ember.
4. **He wakes,** standing up out of the leaves. A checkpoint is taken here, so a death after the night never undoes it.
5. **The others have gone ahead to the river.** One companion stands at the cave's mouth and goes when he comes. It is a story
   moment ("nos habíamos mudado"), and it shows him which way to go.
6. **The way out,** below: down the farallón into the saddle, which is now a river.
7. **The vera.** The camp is on the bank. Abraham Leyva and Silvestre come "cargado de carne de puerco, de cañas, de buniatos".
8. **The second night ends the chapter.** He takes dry leaves for his bed, and the boniatos are on the fire. E at the bed:
   *Cojo hojas secas para mi cama. Asamos boniatos.* Fade, and on to L5.

**New for this:**
- the sky changed by a signal, where today it changes only by spans of x;
- the fogón's glow lowered by a signal.

### L4-4 La vera del río (the saddle under the farallón, 23400-24600, at dawn)

- **The new piece.** An arm of the Tacre runs through the saddle under the farallón. The real cave is 65m from the river,
  "a la derecha del río".
- **On the way in (dusk)** it is a dry stony gully, and he crosses its bed. Two things are seen and cannot be had:
  - a **ledge high on its far bank**, out of the catch's reach;
  - a **curtain of green bejuco** over a cleft at the farallón's foot. `OnLacking`: *Hace falta un machete.*
- **At dawn** the gully runs high and brown, with trunks the night brought down (`Floats`). It is the same room in another state.
  - **The water floats him up to the far ledge.** The second page is there.
  - **The machete cuts the curtain.** Through the cleft is the vera, where the camp has moved. The chapter ends there, with the
    second night (above).
  - **A lit hacho goes out in the river.** Fire does not cross the water.
- **The back and forth:** about 1500-3000px back west from the cave, through a stretch he walked the evening before.
- **New: water `HiddenUntil`.** Water is already a solid, but `Level.Water` checks `Hidden` only on what floats in it, not on the
  water itself. The dry gully and the risen water are two states of one place, swapped under the fade.

### L4 in short

- **Kept:** el machete, found in the cave.
- **Spent:** hachos de cardona.
- **Pages:** two. The jagüey, seen from above, and the flood ledge, reached only after the night.
- **Locks seen early and opened later:** the bejuco curtain, and the dry gully's ledge.
- **Unchanged:** the cauce and la cuesta, kept as long walks with room between the beats.

## L5, el cañaveral: the shape

L5 is flat, so its puzzles are about cover, sight and things he moves, not climbing. It carries the machete and the hachos from L4.
It gives **la aguijada**.

### L5-1 La casa de tabaco trancada (the sitio, about 4700): seen early

- **The tobacco house's door is barred from inside** (BP389TABACODOOR, which waits for a door that opens). `OnLacking`:
  *Trancada por dentro.*
- **Through the gaps in the palm boards** he sees light and the cujes hung with leaves up under the roof. Nothing he can take.
- **He comes back with the aguijada.** He puts it through the gap, lifts the tranca, and the door swings open. In the loft among
  the cujes is the page.
- **The back and forth:** about 5500px, there and back. It is optional, because pages are.

### L5-2 El corte, a la vista (the cut field, 9600-13600): Inside and Limbo

**"The cut field"** is what `l5.py` calls the stretch from 9600 to 13600: the part of the cañaveral already harvested in the zafra.
The cane there is cut down to stubble, with trash (BP418PAJA) on the ground and bundles of cut cane. It has the loaded cart with its
yoked oxen, the empty cart, and the pump. The standing cane is pushed far back there. It is the one open stretch of the chapter, with
nothing tall to hide in, which is why a rider can see right across it.

- **The rider.** A Spanish flanqueador rides the far edge of the cut field and stops to look across it.
  - It is the existing Watcher in daylight, with a sight cone. Being seen costs shots and a blow, and the field goes on. No fade.
- **Cover is in the open:** the loaded cart and its yoked pair (Fabio's "cart as cover"), the heaps of cut cane, and the pump.
- **Lying flat in the trash is cover.** That answers 3.4b's open question about where low cover goes in the real chapters.
- **More than one way across:**
  - **timing**, going from cover to cover while he looks away;
  - **a stone** knocked off the far side to turn him;
  - **smoke.** A lit hacho set to a trash heap upwind sends a smoke screen drifting across the field, so he crosses unseen.
- **Smoke means:** a trash heap that burns briefly, and a passable band that blocks sight and drifts with the wind. It is new.
- **The prize: la aguijada**, laid along the top of the loaded cart's cane, out in the open. He climbs the cart under the rider's
  eye. Everything the aguijada opens is behind him (L5-1) or ahead (L5-3).

### L5-3 La choza, el puerco y la talanquera (about 15600-16600): mandatory

Fabio wants the pig in (2026-11-08). It lives at the choza, the poor hut in the "lying around" stretch (BP383 at 15900, with its
well at 15620). The potrero's gate is just past it, where the road goes back into the cane.

- **The naranjo agrio by the choza** (BP469, the L4 drawing).
  - Its oranges hang high. A stone knocks one down, and the aguijada twists them down.
  - They are spent: they go in the jolongo, three at most, and the tree grows more once he is out of view.
- **The pig** roots about the choza's yard. Diary, 14 April: "El puerco se lleva la naranja."
  - Throw it an orange and it trots to where the orange lands, eats it, and roots there.
  - A kick does not move it. It is too heavy.
- **The gate**, the potrero's talanquera across the road:
  - It is barred from the far side, with the tranca high. It is too tall to climb.
  - Barbed wire runs from it on both hands into the cane. Diary, 12 May: "Hay que echar abajo las cercas de alambre".
- **Three ways through:**
  - **The aguijada**, through the boards, lifts the tranca.
  - **The pig.** Throw an orange under the gate. The pig goes after it and roots its way under the bottom board, leaving a hollow
    that he crawls through (the crawl verb).
  - **The machete** cuts into the standing cane beside the gate, a short way into the field. It is the slowest way, and the cane
    closes in on the view.
- **What it needs:** a new creature (pig). Its picture is a cut-out rig like the ox. It goes for oranges as the dog goes for
  stones, and a hollow opens where it roots.

### L5 in short

- **Kept:** la aguijada.
- **Spent:** the hachos from L4, for smoke, and the naranjas, for the pig.
- **Pages:** one, in the tobacco loft.
- **A lock seen early and opened later:** the tobacco house.
- **The mandatory gate:** the talanquera, with three ways through it.

## Build order, if he says yes

1. **The engine pieces.** Each one is proved by trace: the solve, the obvious cheat and every bad order.
   - Counted items: `Spent`, `Most`, `Spends`, `Renews`, the JOLONGO page, save version 3, the validator.
   - In the hand: the stone generalised, and stowed by itself while he climbs or uses a tool. The lit hacho: its burn, the douse,
     its glow, and `Requires: Fire`.
   - `Topples`.
   - Water `HiddenUntil`, the sky changed by a signal, and the fogón's glow lowered by a signal.
   - The pig.
2. **L4's way in:** the lazo, the tumba, the jagüey and the cardón. The art is ballpen in a new `tools/ballpen/traps.py`.
3. **L4's cave, the night and the way out:** the gully, the curtain, the machete, the flood.
4. **L5:** the tobacco house, the rider and the smoke, the gate.

## Fabio's answers (2026-11-08)

1. **L4 goes on into the 13th:** yes. He asked whether they don't sleep in the cave, since that sounds like the end of a level. They
   do, on the first night, in the middle of the chapter. The second night on the riverbank ends it. See *The night and the dawn*.
2. **The machete is found in the cave.**
3. **Hands are never full.** What he holds goes to his belt or the jolongo by itself while he climbs or uses a tool, and comes
   back to his hand after.
4. **The rider, yes.** He asked what "cut field" means; it is explained under L5-2.
5. **The pig, in.** It is at the choza and the gate (L5-3).

## Still open

- **Step 4 next:** L5, the tobacco house, the rider and the smoke, the gate.
- **The pillar's page:** *Silbidos y relinchos: saltamos: apuntamos.* (13 April) is my pick, for his word.
- **Art the engine pieces wait for:** the hacho lit, the armful of leaves, the orange, and the pig. Until it is drawn,
  a thing in the hand is the pebble tinted (`Tint`), and the pig is the dog's body (`PR104DOGBODY`) in the test.
- **Item lines and icons** for the machete, the aguijada, the hacho and the orange are stand-ins for his words and drawings.

## Log

- 2026-11-08: Fabio OK'd the plan ("go ahead with the engine pieces"). He liked the cave in two steps, and wants the night in the
  dark at 3s, not 6.
- 2026-11-08, **step 1 built: the engine pieces.**
  - **Counted things.**
    - `Items.json` items take `Spent`, `Most` (3 by default) and `Hand`, the held kind D takes out of the jolongo.
    - `RunState.Counts` keeps the counts, saved as `Counts` in the save; an older save reads as none.
    - `Carries` and a scene's `Grants` give at least one of a spent thing.
    - The JOLONGO page shows ×n.
    - A trigger's `Spends` takes one as it fires; it is also what the trigger requires, and a held E spends once a press.
    - A pickup's `Renews` grows back once he is 900px off. A spent pickup the jolongo has no room for stays where it lies.
    - New items: `machete`, `goad`, `torch` (spent), `orange` (spent, held as `orange`).
  - **In the hand.**
    - `Items.json` `Held` lists the kinds: `stone`, `orange`, `fire` (burns 50s, glow 260) and `leaves`.
    - `UserControlledSprite.Held` replaces the stone bool. D stoops for any thing lying (it keeps its burn), or a stone from a
      heap. With nothing to stoop for, D takes an orange out of the jolongo.
    - A burning thing burns down in the hand or lying, and water at the hand puts it out. Its glow lifts `Darks`.
    - **Hands never full:** while he climbs, hangs on a rope or a ledge, grips a crate, is held or swims, the thing is stowed. A
      burning one is drawn at his belt and goes on burning; anything else is drawn nowhere until it is back in his hand.
    - Triggers take `Holding` (the kind in his hand, or one lying in the volume) and `TakesHeld`. Asked with the wrong thing,
      they publish `OnLacking`.
    - Reactions take `Hands`, which puts a kind in his hand; what he held lies at his feet.
    - Only a stone or an orange (`Knocks`) is heard landing or counts for a `Requires: Stone` trigger.
  - **`Topples`** (`ToppleCapability`, `StillObject.Topple.cs`), on a plain still: `[{On, Degrees, Seconds, Solid, Hurts, Lands}]`.
    - It turns about its east foot (plus) or west foot (minus), gathering speed. It strikes a body it sweeps with `Hurts`.
    - Once down, it is solid as the box round it turned, or passable with `Solid: false`. `Lands` is published.
    - The first `On` to fire takes it. One fired before a checkpoint lies down at once on a rebuild.
  - **The night:**
    - Water obeys `HiddenUntil` (it holds nothing and is not drawn until then).
    - A backdrop layer takes `ShownAfter` and `HiddenAfter`.
    - A lamp takes `DimsOn` and `DimTo`.
    - Reactions take `GetsUp` and `Checkpoint`. The checkpoint is taken where he stands, 8px over his feet, on the first frame he is
      on the ground and not lying.
  - **The pig** (`Species: "Pig"`). It roots and wanders between `MinX` and `MaxX`. It goes for an orange lying within 520 of it and
    eats it, then roots there 3s. Rooting inside a `Digs` span (`[{MinX, MaxX, Signal}]`) publishes its signal once, and that is
    remembered past a checkpoint. A kick or a stone does not move it.
  - **The validator** checks `Spends` (it must name a spent item), `Holding` and `Hands` (against `Held`), and `TakesHeld` without
    `Holding`. It counts `Digs` signals as published and the new reactions as doing something.
- **Verified headless** (bin/Verify, `--trace`) in a test copy of L5. The copy was restored, and its hash matches the original.
  - Two renewing oranges were taken (x1, x2). D took one out of the jolongo (1 left), and a charged throw sent it to the pig. The
    pig went for it, ate it, rooted and dug its span (`test.dug`).
  - Walking away and back, both oranges grew back. One was taken (x3), and the other stayed lying with the jolongo full.
  - A hacho was taken, then spent at a "fogón" trigger with E (0 left), and `Hands: fire` put fire in his hand. E again said
    *Hace falta un hacho*.
  - The fire set off a `Holding: fire` trigger. That toppled a 224px post west onto him (struck for 10) and revealed a hidden
    wading water. The post lay at 1256,654 224x36, and held him until he jumped it.
  - The fire was put out walking into the water.
  - Leaves were put in his hand, then taken by a `TakesHeld` trigger. That night he lay down, got up 3.6s later, and the checkpoint
    was taken where he stood (2883,526). Its first version was refused, buried by a pixel, and is now lifted 8px.
  - After a death, the rebuild laid the post down at once, and the water and the spent triggers were as they were.
- **Shots:** in a dark span without the farol, the hacho in his hand lights a pool round him, and the test fogón's glow dims at
  its signal.
- **Regressions checked:**
  - L3's farm dog still runs barking at a thrown stone.
  - No level's `.warnings` changed.
- **Not checked:**
  - `ShownAfter`/`HiddenAfter` in a run.
  - The JOLONGO page's ×n on screen.
  - A burning thing at the belt while he climbs.
  - Throwing a lit hacho, which then lies and burns.
- 2026-11-08, **step 2 built: L4's way in** (`tools/levels/l4.py`, art in `tools/ballpen/traps.py`, BP473-BP487).
  - **El lazo** (`lazo()`, x 4850), on the flat at the foot of the first roots. He comes up the slope to it and must cross it to
    take the roots.
    - The bowed yaya (`BP473SNAREBENT`) is its only sign. The noose under the litter is the trap (`HoldsFor` 2.2, shut art
      `BP476SNARESHUT`).
    - Walked into, it holds him by the foot. Its `SnapSignal` and a `Requires: Stone` trigger over the noose both publish
      `snare.sprung`. The bow vanishes, the upright sapling with its cord (`BP474SNAREUP`) shows, and `DisarmsOn` keeps it sprung.
    - Stones heap back at the first grieta's rim (4046).
    - **Moved from the plan's shelf at the roots' top.** There his hand, at the moment of the throw, was already over the noose, so
      no throw could land in it. From the slope below it is an easy throw.
  - **La tumba** (`tumba()`, lip at 6161, rim -620). The second grieta is now a narrow notch (`Profile.notch`): sheer both sides,
    150 across its thorns, 200 deep.
    - A dead guásima trunk (`BP477DEADFALL`, 40x300) stands at the lip on a forked prop (`BP478DEADFALLPROP`).
    - **Trodden** (a trigger on the path under it, 110x170, so a jump does not clear it): it falls west on him (struck for 15) and
      lies on the shelf. He goes down through the thorns (8) and up the far face by the ledge catch.
    - **Struck high by a stone** (a `Requires: Stone` trigger round the trunk 130-290 over the rim): it falls east and lies across
      the notch, from the lip to 140px onto the far rim, as a bridge 40 high.
    - **Changed from the plan:** the stone hits the trunk high, not the stick. A throw cannot reach 300 up, and a push high from
      the west is what sends it east. The far face is one climb by the ledge, not tiers.
    - The plan's "high shelf nobody walks" is not built. The bridge's reward is no thorns and no climb.
    - Stones heap below the shelf (5446). The notch's back wall (`BP487CRACK`) is drawn behind the ground, so it reads as a hole.
  - **El jagüey hueco** (`jaguey()`, x 9420-9690). The knoll is now 270 high and cut sheer at its east end (`Profile.drop`).
    - The cage (`BP479JAGUEYHOLLOW`, its front `BP480JAGUEYFRONT` over him) stands against the cut.
    - **Colliders.** He walks along the knot at the knoll's height. The middle of the knot is a mat of duff, `OneWay`, which
      Down and jump drops him through. The east curtain is solid.
      - The colliders are drawings with nothing drawn (`BP481`-`BP484`), placed exactly where `BP479` draws the roots.
    - **Inside:** the page `waited` on the stump, and roots up through the duff. Outer roots up the curtain bring him onto the knot
      from the east.
    - The jagüey's trunks (`BP066JAGUEY`) rise from the knot.
    - **The page:** *En el monte claro, esperamos, desde las 9, hasta las 2.* (12 April). This is my pick, for Fabio's word.
  - **The dead cardón** (`BP485DEADCARDON`, la cuesta at 22430). Its low dry arm (`BP486TORCH`) is a pickup that gives a hacho.
  - **Kept as they were:** the profile's random draws.
    - `Profile.spend` draws what the replaced pit and slope drew, so every shape after the knoll is as it was.
    - Each ground piece's cobbles now come from a seed of its own, so a change to one piece leaves the others' alone.
    - Pieces D, E, F and G (4800-11200) changed. All 17 were redrawn once for the new seeding.
  - **Checkpoints** avoid the lazo's flat and the tumba's shelf.
  - **Engine:**
    - A trap made safe (`DisarmsOn`) lies shut for good and is never set again.
    - `DisarmsOn` already fired before a checkpoint keeps it safe on a rebuild.
    - A toppled still's `Solid` decides what it is once down, so a passable trunk lies as a solid bridge.
- **Verified headless** in L4 (bin/Verify, `--trace` and shots):
  - **The lazo:**
    - Walked into, it held him 2.2s and then lay sprung.
    - A stone thrown from the slope (from 4608) sprang it, and he walked over it to the roots.
  - **The tumba:**
    - Trodden, the trunk struck him for 15 and lay at 5821,-658 300x40. The thorns struck for 8, and the ledge catch took the far
      face from the floor.
    - A stone from the shelf (from 5889) brought it down east at 6161,-658 300x40. He jumped onto it and crossed.
  - **The jagüey:**
    - He walked over the knot without falling in.
    - Down and jump dropped him in, and he took the page. He climbed out through the duff and off the east end.
    - From the east he climbed the outer roots onto the knot.
  - **The cardón:** walking past gave "Hacho de cardona ×1".
  - **Rebuilds,** in a test copy of L4 with a checkpoint taken where he stood and spikes to die on. The copy was restored, and its
    hash matches.
    - After a death, the lazo lay sprung and did not hold him.
    - The tumba lay across the notch at once.
  - **Warnings:** L4's only warnings are the 34 piece-edge ones, two a piece.
- **Not checked:**
  - Fabio's eye on the art. The jagüey's east edge is still squarer than a tree's, and the page glints through a gap in the roots
    (left as the hint).
  - Thorns are hard to see in the dark notch.
  - A thin vertical tone seam shows at some ground-piece edges in the shots. Whether it was there before the redraw is not checked.
- 2026-11-10, **Fabio's review of step 2, and the fixes.**
  - **The floating tread (his shot at 11153).** Last session redrew pieces F and G (8000-11200) but never rebuilt their treads, so
    the strip was drawn off the old line, floating or under the ground. All 17 pieces rebuilt; only F's and G's treads had changed.
    The game reads the compiled textures, so a rebuild of the art needs a build of the game before a shot shows it.
  - **The seam.** It was there before (HEAD has it): the hatching's strokes started at a canvas edge in their faint taper, so every
    piece had a pale 3px fringe each side. `motifs.ground` takes `Bleed` (strokes start up to that far outside, reading the edge's
    tone); L4's pieces use 40. Off by default, so other levels rebuild byte for byte. A change of hatch direction is left at a seam.
  - **The climbing roots looked like a grill** (his words: flat on the sides, flat on top and bottom). `BP101ROOTS` was a lattice
    tiled down every climb. Now `tools/ballpen/climbs.py` draws each climb's roots to its own face's height: over the lip from a clump
    in the soil, some out of the face lower down, hugging or hanging free, forking into each other (never a rung), some ending
    short in frayed tips, the rest splaying into the ground. The climbable under it is drawn with nothing (`BP488CLIMBCLEAR`).
    - L4: BP489-BP491 (`roots_up` in l4.py asserts each face's height). L3: BP492/BP493 the ravine walls, BP494 the noise stack
      (patched into L3.json and into tools/inland/canada2.py and hills.py). L2's laurel already has its root curtain over the
      climb, so its lattice is simply gone (l2_town.py).
  - **The jagüey** was a 270 box. Its pictures now reach past what holds him (`JX`, `JY`, `JE`, `JB` in traps.py): roots crawling
    west over the knoll, the east end rounding over a shoulder into buttress roots, the front's roots ending unevenly or splaying.
    The front's short horizontal "fusions" (rungs) are now forks.
  - **"I don't know how to enter that cage."** The duff is its own picture now (`BP483`, a sagging mat of dead leaves) and
    `BreaksUnder` 60: a jump onto it breaks it and he drops in (`fig.mat`, answered with a thud as L1's box). Walking over it
    holds; Down and jump still drops him through without breaking it. The hole under it is drawn dark.
  - **Thorns in the notch.** The back wall (`BP487`) is dark only under the lip now, light at the floor. The thorns (`BP132THORNS`,
    L3 and L4) are green stems on moss in black pen contours with black spines (his ask: "green but with borders in the ballpen
    style", after a first green-ink try was "too green, too cartoony").
  - **The companions on the yaguas** (L4-2's beat). A station takes `Lies`: the companion plays the sheet's LieDown and holds it
    until the station's `WaitFor`. In L4 the five lie at 7700-8180 until `woods.leaves` (a trigger at 10900), then go on out of his
    sight to the Tacre's bank at 14380 (flat at 650).
  - **More scrub** (his ask: "a lot of aroma and marabú in Cuba, and cardón"). New: `BP495MARABU`, `BP496MARABUB` (pink and yellow
    catkins), `BP497AROMA` (yellow heads), drawn in traps.py. `scrub()` in l4.py sets them with cardones on his line and behind
    through the repechos, the bajada and la cuesta, from a random stream of its own. Scenery only.
- **Verified headless:**
  - The shot at 11153 and east of the jagüey: the treads lie on the line.
  - Edge columns of the rebuilt earth match the inside to within a few levels (they were 15-30 lighter).
  - **The jagüey:** a jump from the knot broke the duff (126px), and he fell in and took the page. Walking over held, and he went off
    the east shoulder. From inside, the inner roots took him up and out east. Standing on it, Down and jump dropped him through
    without breaking it.
  - The first L4 roots and an L3 ravine wall still climb to the top.
  - **The companions:** they lay down at the yaguas. Past the trigger (moved near them in a test copy, since restored by a
    rebuild), each went on to the bank once out of his sight. The ground was found under them.
  - **Warnings:** L4's are again only the 34 piece-edge ones. None in L2 or L3 name a changed object.
- **Not checked:**
  - His eye on all of it.
  - A whole walk from the yaguas to the bank with the companions.
  - The duff broken before a checkpoint, after a death (the engine keeps a `BreakSignal` broken).
  - Marabú reached Cuba in the 19th century and spread mostly in the 20th, so in 1895 it was less common than now. It is in at his
    word.
- 2026-11-10, **step 3 built: L4's cave, the night and the way out** (he said "continue with step 3, the cave").
  - **Moved to make room:** the cave is 2000 further east (`CAVE` 26600), and the chapter is 21 pieces (END 33600). The pieces
    before the arm (A-O) are as they were. The tread's wander past the old end draws from a stream of its own.
  - **El brazo del Tacre** (`brazo()`, 23400-26600), in place of the saddle.
    - At dusk it is a dry stony bed. It is 360 under the west bank, down by tiers of 120, about 1000 across, and up by tiers to the
      farallón's ledge at -770.
    - **The ledge** (`BP580LEDGE`, 24856-25026, top -720) juts from the farallón, 410 over the bed, with the page on it. He walks
      under it at dusk.
    - **Changed from the plan:** the plan had a ledge "high on its far bank". A pillar in the bed was tried first, but it blocked
      the dusk crossing, so it became the farallón's ledge.
    - At dawn (`river.risen`) the water (`brazo risen`, surface -660, `HiddenUntil`) stands 10 under the west bank and 60 under
      the ledge, high and brown. Two trunks (`BP023LOG`, `Floats`) ride on it.
    - The farallón behind the arm is one long drawing down to the bed (`BP579CLIFFLONG`, `cueva.farallon` given W and H).
      BP460 rebuilds byte for byte.
  - **The cleft** (`BP577CLEFT`) at the farallón's foot on the east bank (`CLEFT_X`, 26430), under green bejuco (`BP578`).
    - E with the machete cuts it (`curtain.cut`, the curtain breaks to splinters). Without it: *Hace falta un machete.*
    - E there after the night (`bank.go`, `After: river.risen`) fades and puts him on the vera.
    - **My choice:** the curtain may be cut at dusk, but the cleft only takes him through after the night, so the first night is
      never skipped. Pressing E before then does nothing.
  - **La cueva** (`cueva()`), from the mouth in:
    - the old yaguas, where the five sleep;
    - the lean-to with his bed under it (`BED_X`);
    - the fogón: its ember breaks to nothing at `fire.lit`, and the lit one (`BP571FIREPITLIT`, Glow 420) shows and dims to 0.35
      at `river.risen`;
    - the hachos (`BP572`) with a hacho that renews at their foot;
    - the leaves the wind piled (`BP570LEAFPILE`);
    - the dead bejuco (`BP573`, solid, 380 high);
    - past it, the back gallery (`BP576GALLERY`), with a horqueta and the machete leaning on it (`BP574`, `BP575`).
  - **The chain** (triggers and reactions in `triggers()`/`reactions()`):
    - E at the leaves gives an armful (`Hands: leaves`). Walked onto the fogón, they light it (`Holding: leaves`, `TakesHeld`).
    - E at the fogón spends a hacho and puts fire in his hand (`Spends`, `After: fire.lit`, `Hands: fire`).
    - Fire held to the bejuco burns it (`Holding: fire`, `BreaksOn`).
  - **The first night:** E at the bed (`cave.sleeps`). He lies down, and *Dormimos: hojas secas.* shows.
    - It fades for 2s, holds 3s in the dark, and comes back over 2s.
    - In the dark: *Crecido en la noche, con estruendo de piedras que parecía de tiros.* Three shakes, and `river.risen`.
    - The dusk sky goes (`HiddenAfter`). He gets up, and a checkpoint is taken where he stands.
  - **La vera** (`vera()`, 30600-32500): past the rock over the cave, under a sheer face of 700, so only the cleft reaches it.
    - The yaguas, a fire, his bed, the river's edge (wading), bagás and caña brava, the farallón behind.
    - E at the bed (`bank.sleeps`): *Cojo hojas secas para mi cama. Asamos boniatos.* Fade, and on to L5.
  - **The companions:** after the bank they lie at the cave's old yaguas until `river.risen`, then go on to the vera. In the
    morning the first waits at the mouth, walks him to the cleft, and goes through after him.
    - Engine: out of sight, a companion now finds the ground from the chapter's `TopY`, not -400, so it lands on the cave floor
      and the vera.
  - **Art fixes on the way:**
    - The vault's west 300 (`cueva.section`, inside) was a pale panel with a hard edge. It is now three darker passes with
      wandering edges (BP462, BP576).
    - The cleft and the curtain were redrawn with no flat edges.
- **Verified headless** (bin/Verify, `--trace`, shots):
  - **One run, from the leaves to L5:**
    - the armful, `fire.lit`, the hacho taken and lit, `vine.burned`, the machete;
    - back to the bed, `cave.sleeps`, `river.risen` under the dark, up again, and a checkpoint at 28267;
    - run west and up to the mouth, E at the cleft: `curtain.cut` and `bank.go`, put at 30785, and a checkpoint;
    - the bed there: `bank.sleeps`, and `chapter L4 -> L5`.
    - The shots show him lying with the line, the dark with the flood's line, the morning, the curtain breaking, and the vera with
      the five at the fire.
  - **The arm at dusk:** he crossed it with Right and jumps, from the west bank into the cave.
    - Under the ledge, jumping, his feet rose to -595 at most, short of its -720, and the page stayed.
  - **The arm at dawn** (a test copy with the water shown, restored, hash matched): he swam out from the west bank, and the first
    trunk jammed against the ledge. He hauled onto the trunk, jumped to the ledge, took the page (`alarm`), swam on and climbed
    out by the east tiers.
  - **Warnings:** L4's are only the piece-edge ones.
- **Not checked:**
  - His eye on all of it.
  - The companions through the cave and the morning in a run from the chapter's start. A `--start` run puts them out of order.
  - A death after the night (the risen water and the dimmed fire are signals, so they should hold).
  - A held E repeats a plain `OnUse` each frame (the armful was given six times in one press). It is harmless here.
  - **Not done:**
    - the bats pouring out at `fire.lit` (a Flock wakes only by x);
    - the flames of the lit fogón stay full in the morning; only its glow dims;
    - Abraham Leyva and Silvestre, and the boniatos, are not drawn. The vera reuses the fire, the bed and the yaguas.
- 2026-11-10, **step 3's open items** (he said "let's continue with L4").
  - **E once a press.** A held E acted every frame on a trigger that spends nothing; now every `OnUse` fires once a press, or once
    on stepping in with E already down. Only L4's leaves and hachos repeat, so no other chapter changes.
  - **The bats pour out at `fire.lit`** (`cueva bats fire`, 14, from the fogón west past the mouth).
    - A Flock takes `WakesOn`, a signal it sets off at instead of an x. One fired before a checkpoint leaves it gone.
    - A Flock at `Depth` 1 flies on the line, in front of the scenery and behind him, drawn from its own sheet lit amber by the
      fire. Behind the line it drew behind the vault, and in black ink it could not be seen against it.
    - A Flock takes `Until`: the dusk bats (`cueva bats out`) no longer pour out of the cave again in the morning after a death.
  - **The fogón in the morning.** The lit one breaks away (`Vanish`) at `river.risen` under the fade. The ember picture (BP464)
    comes back with a low glow (`cueva fogon morning`). The dusk ember goes on `ember.out`, which `fire.lit` and `river.risen` both
    publish, so sleeping before lighting it never shows two embers. `DimsOn` stays in the engine, unused in L4.
  - **Trunk 1** moved from 25500 to 25100. At 25500 it lay on an east-bank tier, 72 over the risen water. Both trunks now float
    in the deep bed, their tops settling near -725 beside the ledge's -720.
  - **The companions in the morning.**
    - A station's "caught up" and "well past" are read along the way it goes. Before, both assumed he travels east. So the
      first companion passed over the mouth and the cleft and stood at the yaguas until `bank.go`.
    - A pass-over no longer also counts the old station as reached in the same frame.
    - While a fade holds the screen at negro (`Level.ScreenDark`), a companion goes straight to its next station. It does not wait
      to be out of sight.
      - So at `river.risen` the four go on to the vera in the dark.
      - At `bank.go` the first is at the vera when the fade lifts. Its goal was in view after the PutBack, so it could never get there.
      - In L2 (`boat.lowered`) and L3 (`house.enter`) this only puts the five Inside while the chapter ends in the dark.
- **Verified headless** (bin/Verify, `--trace`, shots):
  - **E held 1s at the leaves:** one armful (it was six).
  - **The bats:** `cueva bats fire sets off at fire.lit`. Shots show them amber over the vault, going west.
  - **A death after the night** (a test copy with deadly thorns west of the bed, restored by a rebuild, hash matched):
    - After the leaves, the fire, the bed and the night, he walked into the thorns and died.
    - The rebuild put him at the wake checkpoint (28353) with the trunks afloat and 2 spent triggers.
    - The morning fogón showed with no flames. The dusk bats did not set off again.
  - **The morning in order** (a test copy with the five starting at the cave's yaguas, as they arrive from the bank, and the
    machete carried; restored, hash matched):
    - The five lay at the yaguas. He walked to the bed and slept, and the four reached the vera under the dark.
    - He woke and went west, with a jump at the 75px step at 27990. The first companion got up, walked ahead to the mouth (26720) and
      on to the cleft (26490).
    - E there gave `curtain.cut` and `bank.go`, then put him at 30802, with the first already at the vera (30640). The shot shows
      the five at the fire.
  - **Warnings:** L4's are only the 42 piece-edge ones.
- **Not checked:**
  - His eye on the bats and the morning fogón.
  - A run from the chapter's true start to the cave. The yaguas -> bank -> cave hops are eastward and unchanged, but not watched in one run.
  - L2's and L3's endings in a run.
  - **Not done:** Abraham Leyva and Silvestre, and the boniatos (art).
- 2026-11-10, **Abraham Leyva, Silvestre and the boniatos drawn** (he asked for them, "spelled with an O").
  - **The spelling:** the vera's line is now *Cojo hojas secas para mi cama. Asamos boniatos.* DIARIO.md keeps the edition's
    *buniatos* in its quotes.
  - **The art,** in `tools/ballpen/riverbank.py` (BP581-BP586). These are the first people drawn in pen. Each is cards stacked: skin on
    brown, trousers on umber, shirt on papel or gris, the hat on ocre. They are composed on a grid and drawn at 0.8 of it (`MAN`),
    so they stand as tall as Martí.
    - **Abraham Leyva** (`BP581LEYVA`) stands facing west in a yarey hat, barefoot, his trousers rolled. The rosary is at his neck
      ("rosario al cuello"), and the Niña's hen hangs by its feet from his hand.
    - **Silvestre** (`BP582SILVESTRE`) is on his heels at the fire, turning the boniatos with a long stick.
    - **The machine in them** is the machete's vaina at each man's hip, riveted down its seam.
    - **The boniatos:** roasting in the ash at the fogón's front (`BP583BONIATOS`), and spilling from his jaba of yarey (`BP584BASKET`).
    - **The pork:** a pernil hung by a cord from a spit between two forked stakes, over the flames (`BP585ROAST`).
    - **The cañas:** four stalks tied with a leaf (`BP586CANAS`).
  - **The vera laid out again** (`VERA_BED`, `VERA_LAND`, `VERA_FIRE`, `VERA_AT` in l4.py), west to east: his bed under the rock;
    the yaguas, with each companion's station placed on them; the jaba; the fire under the spit, with the boniatos in front;
    Silvestre; the cañas; Abraham by the bank.
    - The black silhouettes draw over everything, so the five stand clear of the two men.
    - He lands at +330, among the five, and walks back to his bed or on to the fire.
- **Verified headless:**
  - Shots of the vera, with the five placed at their stations in a test copy (restored by a rebuild). The two men stand as tall as
    Martí, the pernil hangs over the flames, and Silvestre's stick reaches the fire.
  - E at the bed under the rock: `bank.sleeps`, then `chapter L4 -> L5`.
  - L4's warnings are only the 42 piece-edge ones.
- **Not checked:**
  - His eye on them.
  - The morning run through the cleft again with the new places. The logic is unchanged, but the five's vera goals and his landing moved.
  - No one moves: both men are stills.
- 2026-11-10, **Fabio's review of L4 (his shots at the cauce and la cuesta), and the fixes.**
  - **Floating rocks.** The cauce's cobble strips (`BP470`-`BP472`) stood 30 over the line, on nothing where the tread ran shallow. Each
    now sits on the tread's back edge where it stands (`cauce()`, from `tread_wander()`).
  - **"These steps look terrible", "either smooth curve or sharp edge, too homogeneous."**
    - Between two tiers, a shelf (tilted), a ramp of rubble (22-60 over 55-140, paid back out of the next flat) or a block fallen on
      it. Tiers run 0.35-1.65 of each other. A fifth face, `broken`: two or three chipped risers with narrow ledges, as strata break.
    - `rough()` works the whole line: a swell, a wander and a grain on every segment (most on the faces), and the lips chipped back
      in two facets. Every vertex stays, so each face is as tall as laid. It keeps out of the lazo, the tumba, the jagüey's cut,
      the root climbs, the arm's ledge, and the cave and vera.
    - The tread thins to a few pixels wherever the line is steep (`faced()`). Its band ran up every riser like a stair's nosing.
    - The lazo moved to 4800 (the roots' face moved to 4922). La cuesta's last two flats are shorter to keep the farallón at 23400.
  - **The red-fruit bushes.** Both marabús were the same bush in full flower (24 in L4). There are seven shrubs now (`traps.py`):
    `BP495`, `BP496` and `BP587`-`BP590`, which are marabú and aroma, wide, tall, young and low, most with few flowers or none.
    `shrub()` takes `fan`, `lean` and `bloom`. `scrub()` picks the flowering marabús least, never the same twice running.
  - **The five at the wait.** His answer: "put them in the back, draw depth in that area... sitting, not lying, Martí passes by and
    they do nothing." They sit on a bank behind his line (`BP591WOODSBANK`, depth 0.9) with the yaguas.
    - Engine: a station takes `Sits` (holds that LieDown frame), `Depth`, `Y` and `Anchor` (slid as a depth prop with that middle).
      While sitting a companion faces the others, not him.
  - **The morning** (his pick: line + clearer cleft): on waking, *De mañana nos habíamos mudado a la vera del río.* The cleft is a
    mouth as tall as he is behind thinner bejuco (`BP577`, `BP578`). Walking into the curtain without the machete says *Hace falta un
    machete.* without E. One E with the machete still cuts it and goes through.
- **Verified headless** (bin/Verify, `--trace`, shots), without Shift, holding Right and tapping jump:
  - the house to the first roots (the grieta's thorns, the lazo's 2.2s);
  - those roots' top through the tumba (trodden), the notch, the monte, the bajada, the Tacre's falls and la cuesta to its roots;
  - their top across the dry arm into the cave, up to the dry bejuco;
  - both root climbs with Up;
  - every steep rise outside the roots, the notch and the cave is 93 at most;
  - the bed: the night, `river.risen`, the checkpoint and the waking line;
  - the cleft at dusk: the line on walking in.
  - Shots: la cuesta, the repechos, the cauce, the monte with the five on the bank, the cleft.
  - L4's warnings are only the piece-edge ones (48).
- **Not checked:** the morning's cut and the vera in one run since this change (the cleft's triggers are unchanged); the five
  hopping from the bank to the Tacre in a run from the start.

### 2026-11-10: the cave beat made legible, L4's names in English
- **Fabio played it and could not read it**: the armful and the lit torch drew as the throwing pebble tinted, so "leaves" were rocks;
  "hacho" is an archaic word; the ember fogón showed only light; the leaf pile read as stones; nothing said what to do.
- **Art** (`night.py`, `cave.py`, `traps.py`): the armful in his hand (`BP592ARMFUL`), the cardona torch burning in his hand
  (`BP593TORCHLIT`), both given as `Texture` to the `leaves` and `fire` Held entries in Items.json; the ember fogón with red coals
  and smoke, as tall as the lit one; the leaf pile as whole leaves on brown and ocre; the torch stack and the cardón's torch with
  bound, blackened heads.
- **The item** is `torch`, shown as *Antorcha de cardona*.
- **Martí's lines**, each where its step is: *El fogón, casi apagado. Al fondo, el viento juntó hojas secas.* (`fire.seen`);
  *Hojas secas, para avivar el fogón.* (first `leaves.taken`); *Prendió. Aquí se enciende una antorcha.* (`fire.lit`);
  *Hace falta una antorcha. Hay en el montón.* (`torch.lacking`); *Bejuco seco. Con fuego, arde.* (`vine.seen`, at the vine).
  At the cleft: E before the night, *Por la grieta se baja a la vera del río. De noche no: a dormir en la cueva.*
  (`cleft.night`); coming to it in the morning, *Por la grieta, a la vera del río.* (`cleft.morning`).
- **English coding names** (Fabio: plant and place names may stay, coding names never Spanish): every L4 signal (`fire.lit`,
  `river.risen`, `bank.go`, `deadfall.*`, `snare.sprung`, `woods.leaves`...), the Ids, constants and functions in `l4.py`, the art
  modules (`cave.py`, `traps.py`, `night.py`, `riverbank.py`), the plan (`L4_cave.json`) and L4's own textures. The goad's item Id
  is `goad`.
- **Verified headless:** the whole beat in one run (leaves, fire, torch spent and lit in his hand, vine burned, machete) with
  shots; L4 from the monte with the renamed signals. **Not checked:** the `torch.lacking` line in a run.

### 2026-11-11: through the cleft into a second chamber; no second night
- **Fabio:** "after the dark gap is open, I would expect continuity, he moving to another place in the cave, not sleeping again."
  His picks: the gap leads to **another chamber of the cave**, the **night in the cave stays before the gap**, and **L4 ends on
  reaching the camp**, on his feet.
- **The chamber** (`p.chamber` 30155 to `p.chamber_mouth` 33638, behind the back gallery's rock): the cleft (`cleft.go`, E after
  `river.risen`) lets him out on a ledge; tiers down to a pool the night filled (wade); a 250 root climb (`BP491ROOTSCVC`); tiers down
  to its mouth opening east on the vera. Drawn by `tall(section)` in `cave.py`, a room 700 high: `BP594CHAMBER`, `BP596CHAMBERB`,
  and the mouth turned east, `BP595CHAMBERMOUTH` (`mirrored`). The dark runs on to the mouth.
- **Lines:** E at the cleft before the night, *La grieta sigue por dentro de la piedra. De noche no: a dormir en la cueva.*; coming to
  it in the morning, *La grieta sigue por dentro de la piedra.*; landing in the chamber, *Otra cueva, por dentro de la piedra. Se oye
  el río.*
- **The vera** moved east to `BANK_X` 33800; 23 pieces, END 36800 (ground BP563-BP568 new, CVR-CVU redrawn). Its bed is gone; walking
  up to the camp (`camp.reached`) says *Asamos boniatos.*, fades and ends the chapter.

### 2026-11-11: the cave beat's look, the night made the hinge, the bee's insides
- **Fabio:** the cave beat should look and feel better (the fire, the torch, how he carries it); sleeping must not be optional,
  "maybe the machete shows up trapped only after having slept", by what fits the diary; all of L4 more like Trine 2; the larger
  terrain and cave drawings to take more of the inside of his cat-bee (`Bee (1).avif`).
- **The order now, from the diary** ("Dormimos: hojas secas: Marcos derriba: Silvestre me trae hojas"; the 13th's "estruendo de
  piedras que parecía de tiros"):
  - **Evening:** an armful of leaves lights the fogón (`fire.lit`); a second armful laid under the old shelter makes his bed
    (`bed.made`, the bed drawn only then); E sleeps (`cave.sleeps`, after `bed.made`). E at the bare spot says what is missing.
  - **The back of the cave is shut** by a fall of blocks (`BP597CHOKE`, solid, at `CHOKE_X`), so the vine and the machete cannot
    be reached before the night.
  - **The night** brings the blocks down under the fade (`river.risen`): a low heap (`BP598RUBBLE`) and daylight through the roof.
  - **Morning:** behind it the dry vine with the machete caught in it at chest height. A torch lit at the ember burns the vine,
    the machete drops at its foot, and it cuts the cleft's curtain. So the night is never skipped: no machete, no cleft.
  - The torch can still be lit in the evening; it only lights the way then.
- **Lines** (stand-ins for his words): *Prendió. Ahora, hojas secas para la cama.* / *Primero el fogón. Luego, hojas secas para la
  cama.* / *La cama: hojas secas.* / *Piedras caídas de la bóveda. Por aquí no se pasa.* / *El estruendo de la noche tumbó las
  piedras. Entre el bejuco seco, un machete.* / *Bejuco seco. Con fuego, arde: una antorcha, prendida al rescoldo.*
- **Fire and light, engine** (`Level.Fire.cs`; all off unless asked for, so no other chapter changes):
  - A still takes `Flame` (height) and `FlameAt`: tongues that move, drawn rim to heart, with sparks; and `GlowColor`, the colour its
    light lays on what it lights. The pen keeps only a low bed of flame in `BP571`.
  - A held kind takes `Flame`, `FlameAt` ([x, y], an array), `Tilt` and `GlowColor`. The torch (`BP593`, a short charred cardón arm
    on brown) leans ahead in his fist, rises and falls with his step, its flame trails behind his run and gutters in its last 6s.
  - A level takes `Lights`: `Shaft` (a beam with dust in it), `Fireflies` (cocuyos in a box) and `Glow` (a coloured pool), each with
    `ShownAfter`/`HiddenAfter`. L4 has the shaft through the cave's roof after the night, one in at the chamber's mouth, cocuyos
    and a cool glow over the chamber's pool, and four shafts through the monte claro.
  - Cocuyos are not at the house: its night is in the sky only, and they do not show on pale ground.
- **The bee's insides** (`motifs.py`, ops `ribs` and `plates`, and ground hints of the same names):
  - `ribs`: the thorax, fat ribs bowing over black hollows, a band across them, a ticked strap along their heads, a ribbed eye.
  - `plates`: the abdomen, bands dark and light by turns, riveted patches, a ticked strap.
  - In the cave's sections (BP461, BP462, BP576, BP594-596): bays of ribs down the back wall worked dark, riveted bands in the rock
    over the vault, segmented legs hanging off it. In the farallón (BP460, BP579): bands along the beds, ribs under every third
    ledge. In the ground: every L4 piece has one of the two, and every other piece an older hint with it.
- **Verified headless** (bin/Verify, trace and shots), one run from the leaves: `leaves.taken`, `fire.lit`, `leaves.taken`,
  `bed.made`, `cave.sleeps`, `river.risen` (the choke gone), the wake line, `torch.lit` (1 spent), `rockfall.seen`, `vine.seen`,
  `vine.burned`, *El machete*.
- **A trap found:** Items.json is read with no Point converter, so a Point field there empties the whole catalogue silently (item
  names show as their Ids). `FlameAt` is an int array for that reason.

### 2026-11-11, later: Fabio played it, and the fixes
- **His words:** "now I cannot see the cardón stick, I can take the leaves but the torch cannot be created, the machete is like
  hanging from the roots not behind them, there is a wall of rocks that later disappears, which is surreal... it is too much and
  too repetitive of the same pattern."
- **The torch could not be made:** a torch lit and burnt out in the evening left none in the jolongo, and the stack's pickup only
  grows back 900px off, so the morning had no torch. Now **E at the stack puts an unlit torch in his hand** (`torch.taken`, held
  kind `torch`, `BP599TORCHHELD`), as often as he likes, and **carried into the fire it lights** (`torch.lit`, `Holding: torch`).
  Nothing has to be owned first. A torch in the jolongo from la cuesta's dead cardón still lights with E at the fire. The stack's
  pickup is gone.
- **The stick:** the arm and the stack are on ocre, pale as dry cardón, so they show in the dark; the flame sits on the head.
- **No wall:** the choke is out of the level (`BP597CHOKE` stays in the sheet, unused). At dusk the back of the cave is open and
  empty. The night brings down a mat of dry vine and stones off the vault (`river.risen`: the vine and the rubble appear, daylight
  through the roof), and the old machete with it.
- **The machete is behind the vine,** leaning at the forked post past it, not hung in it. Burn the vine to reach it.
- **Less of the bee, and never the same piece twice:**
  - the cave: one bay of ribs in the camp's vault and one, thin and long, in the chamber; one riveted band over the mouth and one
    in the chamber's east half; the gallery and the chamber's mouth have none. `section()` takes `bay`, `plate` and `legs`;
  - the farallón: one band and one bay on BP460; the long face has one more of each, smaller and different;
  - the ground: one buried thing in every third piece, each kind in turn (ribs, conduit, plates, port, track, seam), so the ribs
    come twice in the chapter and the bands once;
  - `ribs` takes `bow`, `strap` and `band`, and the ground's ribs draw their count, size, bow and trimmings at random.
- **Lines:** *Una antorcha de cardón. Se prende en el fogón.* / *El estruendo de la noche tumbó bejuco y piedras de la bóveda.
  Detrás, un machete.* / *Hace falta una antorcha. En el montón hay: se coge y se trae al fuego.*
- **Verified headless,** one run: leaves, `fire.lit`, `torch.taken`, `torch.lit` (evening), leaves, `bed.made`, `cave.sleeps`,
  `river.risen`, `torch.taken`, `torch.lit` (morning, at the ember), `rockfall.seen`, `vine.burned`, *El machete*.

### 2026-11-11, third pass: his beat put back, the machete after the sleep
- **Fabio played the second pass:** "not good, or I don't understand, he doesn't sleep which is part of the diary, I cannot see the
  machete on the other side of the roots. I cannot see the roots, they got burnt out of invisibility... You removed too much of
  the drawings in the cave and terrains. The beat has nothing to do with what I had before."
- **What had gone wrong:** the vine was hidden until the night but its trigger was not, so a torch burnt it unseen; the bed was
  hidden until leaves were carried to it, so there was nothing to sleep on; the machete and the vine were dark on dark.
- **Asked, and his picks:** the beat is **his, as before this day, with the machete after the sleep**; the bee's pieces **halfway**
  between the first pass and the second.
- **The beat now is the one of 2026-11-10 again**, with one change. Both entries above this one are superseded where they differ.
  - The bed is there from the start and E sleeps. Leaves light the fogón. The stack's torch is walked into and lit with E at the fire.
    The dry vine is there from the start and burns at any time.
  - **The one change:** the machete leans at the forked post only after the night (`HiddenUntil: river.risen`). Before it the
    gallery past the vine holds the post alone, with a line (*Una horqueta vieja, de otro rancho. Nada más.*). In the morning a
    shaft of light falls on it through a crack in the roof, and coming back toward it says *Al fondo, contra la horqueta, brilla
    algo: un machete viejo.*
  - Kept from the second pass, as a safety only: E at the stack puts an unlit torch in his hand, and carried into the fire it
    lights, so the fire can never be out of reach.
  - Gone: the bed made of leaves, the choke, the rubble, the vine falling in the night.
- **Seen in the dark:** the dry vine, the machete, the torch's arm and the stack are on ocre.
- **The bee's pieces, halfway:** each cave sheet has two or three (a bay or two of ribs, a band or two), every one different; the
  farallón has two bands and two bays, the long face four of each; the ground has something in two pieces of three, in the turn
  ribs, conduit, plates, port, ribs, track, plates, seam.
- **Verified headless,** both orders: (1) leaves, fire, torch, vine burnt, the empty gallery's line, sleep, the morning's line, the
  machete taken; (2) sleep first, then leaves, fire, torch, the vine burnt with the machete showing behind it in the shaft, the
  machete taken.

### 2026-11-12: L4-5, the inner galleries (5000px more of cave before the mouth)
- **Fabio:** "we need to extend the cave... a longer stretch after he goes into the crevice and before he sees the friends outside
  with sweet potatoes. Let's add 5000 pixels of cave with some water and puzzles before he sees the light of day."
- **Where:** `inner()` in `l4.py`, between the chamber's root climb (its top, 32382) and the tiers down to the mouth. The chamber's
  ledge, pool, root climb and mouth are as they were; the mouth is at 38588, `BANK_X` 38800, 26 pieces, END 41600. The line is laid
  from a stream of its own, so the tiers to the mouth kept their shapes. No daylight in it: cocuyos and cool glows only.
- **Three crossings, each a physical thing, with room between** (`galleries()`):
  - **The flooded sima** (33185-33835, rims -830, 260 deep, the night's water 110 deep in it). Two lianas hang from knots of roots
    come through the vault (`BP639`, `BP640`), unalike as the cañada's: a running jump with A takes the first, a swing the second,
    a swing the far rim. Fallen in, he wades and climbs roots up either wall (`BP643`, `BP644`). Nothing strands.
  - **The jammed trunk** (lip 34715, sima to 35055). The flood stood a trunk (`BP641`, 44x392) at the lip, its head at the vault,
    stayed by a green vine down to a knob of the floor (`BP642`). It is solid and shuts the gallery. E with the machete anywhere
    along the vine (`trunk.cut`) breaks the vine and the trunk falls east (`Topples`) and lies from the lip onto the far rim.
    Coming to it he says *Un tronco que metió la crecida, trabado contra la bóveda. Lo aguanta un bejuco verde.*
  - **The river inside** (shelf 36145, shallows to 36635, deep to 37205, surface -640, the far rim -890, 250 over the water). A
    trunk (`BP023LOG`) lies aground in the shallows at the deep's edge. Waded into, it is pushed off and across (about 500px)
    until it stops at the far wall; a stroke beside it hauls him onto it, and a jump off its back catches the rim. Coming to the
    shelf: *El río, por dentro de la piedra. La crecida dejó un tronco en el bajo.*
- **Art:** four more vault sheets (`BP630`-`BP633`, `tall(section)`), stalagmites (`BP634`-`BP636`), a column drawn floor to vault
  (`BP637`, scaled to each place), stalactites in front (`BP638`, `BP645`), flowstone (`BP646`) in `cave.py`; the trunk and vine in
  `traps.py`; the sima's roots in `climbs.py`. Ground pieces 23-25 are a second plan, `L4_cave_b.json`, numbered `BP650`-`BP658`,
  since the numbers after `BP568` were taken. `BP563EARTHCVV` and `BP566EARTHCVW` are out of the book, Content.mgcb and disk (those
  pieces are rock now).
- **An engine fault found, and worked round in the level, not fixed:** a swimmer who presses jump beside a sheer rock face is
  "hauled out" onto a point on the face (`DeckTop` takes any surface point between his head and feet), put half his width into
  the rock, and falls through the ground out of the world. So the river's far wall is faced with flowstone (`BP646`), a plain solid
  from the rim into the water, which a swimmer only bumps; and the sima's water is `Wade`. `UserControlledSprite.cs` had someone's
  uncommitted work in exactly that code, so I left it. The Tacre's arm at dawn (deep water against tiers) may have the same fault.
- **Verified headless** (bin/Verify, traces and shots; the machete given by a test copy of the level, put back byte for byte):
  - the sima: run and jump to the first liana, pumped, let go to the second, let go to the far rim, three release times each
    landing; walked off the lip instead, he wades, climbs the east roots with Up and walks on, and falls back in coming west;
  - the trunk: Right and jump held against it uncut, he never passes x 34700; cut, it lies as the bridge and he crosses;
  - the river: the trunk pushed to the wall, hauled onto, the rim caught and pulled up, on to `camp.reached`. The cheats: swimming
    to the wall and mashing jump leaves him against the flowstone; a running jump (Shift) off the trunk's end before it is pushed
    falls short at every take-off time. That cheat DID work twice on the way (wall 200 over the water and 340 of open water, then
    250 and 340): a held running jump carries about 340px while still above take-off height, so the open water is 500 now.
- **One run through all three** (later the same day): from 32950 with the machete, liana to liana, the vine cut, over the trunk,
  the river's trunk pushed and climbed, the rim caught, `camp.reached` and on into L5. Nothing between the crossings stops him.
- **Not checked:** the old chamber (ledge, pool, root climb) joined to it in one run from `cleft.go`; a death and rebuild after
  `trunk.cut` by a run (nothing in the galleries kills him; `Topples` and `BreaksOn` lay themselves down on a rebuild from the
  fired signal, as the way in's deadfall does); his eye on all of it. The
  lianas are dark cords in the dark (cocuyos mark their feet); the flowstone is flat-topped and straighter than the rest.

### 2026-11-12: L4-6, the deeper galleries (three of Inside's beats, as mechanisms)
- **Fabio:** a ramp he slides down, as in Inside, with a new state and sheet row (and the unused rows at the sheet's foot cut, at
  24MB); a door of planks he goes at three times, removing pieces with strain, the third letting him through crawling; a ladder
  almost upright, tilted a little left, that he pushes over to climb to very high ground. "Leave the mechanisms established for
  multiple usages." And the view to show more over him everywhere, smooth and not aggressive.
- **Where:** `deeper()` in `l4.py`, after the river inside, from a stream of its own; 7000px, so the vault sheets keep their 1400
  rhythm to the mouth. Everything east of it moved 7000 (the tiers to the mouth 291 more, off a seam).
- **The chute** (38025-40025, a smoothstep falling 820, 31 degrees at its steepest; the level's `Chutes`, `Side` 1). He sits
  down as it steepens (38226), goes 540 a second, and stands at the foot (39964). One way: going back up it sits him down again.
  *La piedra baja de golpe, lisa y mojada.*
- **The boarded way** (`kind: "boards"`, 40785, three planks, the lowest first, `Gap` 124). A with Left at its face: he kneels and
  heaves 1.3s, a plank gives, he goes back on his seat and gets up; again; again; then Down and Right crawl under. The rock over
  it is solid. *Un tabique de tablas, de los de la Guerra Grande. Podridas: halándolas, se zafan.* Then *Por debajo se pasa,
  agachado.*
- **The ladder** (a climbable with `Lean` -4, `LeansTo` 6, foot 41537, 600 long). Right into it from the west for 0.45s and it
  goes over onto the face's lip; Up climbs it along its rails; Right at the top steps onto the high ground (-630). Daylight
  down a crack over the high ground. *Una escalera vieja de palo, casi derecha. Arriba se ve claro.*
- **Traced** (Verify build): the chute from its lip to the boards; three planks and the crawl; the ladder pushed, climbed and
  stepped off; the high ground over the tiers to `camp.reached` and into L5. **Cheats:** a running jump and a crawl at the
  boards before they give stop at 40718 and 40724 (they start at 40785); Up at the standing ladder takes nothing, and jumping at
  the face gets no higher than -356 against the high ground's -630.
- **Not checked:** one run from the river through all three without a cut; a death and rebuild after `boards.open` and
  `ladder.rests` (both are remembered and laid open/at rest on a rebuild by their signals, not traced); his eye on the art. The
  deep vault sheets meet each other at different heights, which reads as the roof stepping.

### 2026-11-13: the boards go to Cabo Haitiano

- **Fabio:** the cave's new beats look good; move the door of planks to Montecristi or Cabo Haitiano, drawn "not flat but more
  like in the angle" of Inside's door (`Rotonda2x4/Temp Images/game refs/inside/door design only.jpg`).
- **L4:** the boarded way and its lintel are gone from the low gallery (40785), with `boards.seen` and its two lines; the low
  gallery is open floor from the chute's foot to the ladder. `p.boards` stays as a place (dressing, cocuyos, a checkpoint).
- **L2, the edge of the town:** the boarded gate (`GATE_X` 1050, `l2.py`): a yard wall across the back way into the Cap, seen
  at a slant, its portón boarded with six planks, the lowest three coming off (`Gap` 132). `Body` makes only its middle column
  solid. *Un portón tapiado con tablas viejas. Podridas: halándolas, se zafan.* Then *Por debajo se pasa, agachado.*
- **Traced** (Verify build): walked into it from 640, three pulls, the crawl to 1160. **Cheat:** running jumps and Up at the
  wall never get past 962; the wall's top is 370 over his feet.
- **Not checked:** his eye on the gate in play; a death and rebuild after `gate.open`.
