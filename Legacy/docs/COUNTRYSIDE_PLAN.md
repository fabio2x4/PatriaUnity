# The Cuban countryside: plan and log

Started 2026-11-06. Fabio's ask: ballpen drawings, with the ribbed pipes (`tube`, `Style: "groove"`), of the common things of the Cuban
countryside, to place through L3 and the chapters still to come:
- wells and water pumps;
- better bohíos, drawn from his reference photos;
- a new structure, the tobacco drying house;
- ox carts and plows, some yoked and some lying around without the oxen;
- the cane field, el cañaveral.

Then one or two carts in L3, and a cañaveral chapter, **L5**, played after L3. It is a long flat stretch in daylight with mountains far
off. It gets no puzzles yet; they come later.

References: `E:\DVLPMNT\Rotonda2x4\Temp Images\game refs\Cuba refs\` (`bohios`, `tobaco houses`, `water pumps`, `sugar cane and carretas`).
They are stock photographs (Alamy, Getty, DreamMedia, with watermarks). They are only for **looking at**, as the NBC shots were.
Nothing is traced from them, and nothing from them ships (see the licensed-assets rule). Every drawing is composed in ops.

## Fabio's answers (2026-11-06)

1. **L4 stays as the diary says** (Cueva de Juan Ramírez, 12–14 April), not built now. The cañaveral is a later chapter on the plains
   toward the Cauto. It is **L5 for now, placed after L3**.
2. **The bohíos are redrawn under new names.** The old drawings stay, to be used later.
3. **The plow is the usual Cuban wooden plow,** drawn without references.
4. **Oxen: standing animations only for now, "but not simple gifs".**
5. **L5 is daylight.**
6. **Pumps are drawn, but wells with a pulley go near the houses.**

## What the photographs show

**Bohíos** (4 photos):
- **The roof is most of the house:** a steep hipped roof of guano, about 60% of its height, coming far out past the walls. Today's
  `BP021BOHIO`, `BP257BOHIO` and `BP020HUT` have a short roof on tall walls, so they read as boxes with a hat on.
- **The thatch is shaggy**, not in neat rows:
  - long strands hanging in layers;
  - a ragged fringe at the eave that comes down past the top of the door;
  - a **ridge cap** (cumbrera) of folded palm or yagua pieces lying over the top, curled up at both ends.
- **Walls come in two kinds:**
  - whitewashed vertical boards, with a darker plinth band at the foot;
  - weathered horizontal palm boards (tablas de palma), grey, uneven and gapped.
- **The front:**
  - a portal on rough horcones, sometimes a lean-to roof of its own;
  - a door that is a dark opening or a plank leaf;
  - one small window with turned balusters or a board shutter.
- **Photo 1 shows a double bohío:** two hipped roofs, the front one lower, a third roof behind them. It is a farm that grew room by room.

**Tobacco houses** (4 photos, casas de tabaco):
- **Not a bohío:**
  - a tall, steep **gable** roof (an A, not a hip), its thatch coming down almost to the ground on the long sides;
  - a gable end of weathered horizontal boards, standing tall like a church front;
  - one door low in the middle and two small board shutters high up, for the air;
  - a ridge pole laid along the top;
  - a lean-to shed at one end.
- **Photo 1 is all thatch:** an A-frame whose gable end is also thatched, tied with horizontal poles (cujes) that show as lines.
- **Inside**, through the open door (the photo with the cart): dark, with leaves hanging in rows from the cujes.

**Water pumps** (2 photos), cast-iron pitcher pumps:
- a flanged foot bolted down;
- a standpipe;
- a barrel-shaped cylinder with a cap;
- a curved spout;
- the pump rod coming up out of the cap;
- a long curved handle on a link.

The second pump's spout ends in a **beast's head**. That is his biomechanics already, the other way round, and it goes in.

**Carretas** (8 photos), the cane cart:
- **Two great spoked wheels**, nearly as tall as a man, with a big hub.
- **A long plank bed**, its tongue (pértiga) running forward to the yoke.
- **Stakes** (teleras) standing all round the bed, with poles lashed across them. This is what makes it a cane cart, and today's
  `BP254CARRETA` has none.
- **Loaded:** cane stacked lengthwise, ragged ends sticking out, higher than the stakes.
- **The yoke** is lashed to the horns (yugo frontal), with a pad on the brow.
- **The oxen:** white cebú-like ones and dark criollos, horned, two to a cart and sometimes two pairs.
- **The ground of a cut field:** stubble and a thick litter of trash (leaves and broken cane) lying every way, with the standing cane
  a wall behind and royal palms over it.
- **The tobacco photo's cart is different:** a boxed bed of planks, used for tobacco and everything else.

## The drawings

All of them come from one new script, `tools/ballpen/countryside.py`, numbered from **BP381**. Like `hills.py` and `town.py`, it writes
each `art/ballpen/<Name>.json` and its sheet entry. Change the Python and rerun it, never the JSON.

Rules for every drawing:
- **Size:** drawn at the size used, measured against his sprite.
- **Cards:** papel, ocre, brown, gris.
- **Light:** from the upper left, with cast shadows under every eave, as the flower sheet does.
- **The machine:** one or two pieces in each, never more, listed per drawing below. The ox itself stays a real ox.

### Tool work first: thatch that hangs

The `thatch` op in `architecture.py` lays even rows. As built, it has three more parameters. All are off by default, so every existing
drawing rebuilds byte for byte (checked by hash on all seven thatched drawings):
- `Strand`: lengthens and droops the blades;
- `Shag`: waves each layer's foot by up to that many pixels;
- `Hang`: lets the eave fringe fall in clumps, up to (1 + Hang) times as long.

The cumbrera and the cujes are composed in `countryside.py` (`cumbrera()`, `ties()`) out of the existing ops, so no new op was needed.

### The bohíos, new names

`BP021BOHIO`, `BP257BOHIO(B)` and `BP020HUT` stay as they are.

| Name | What |
|---|---|
| `BP381BOHIO` | Steep shaggy hipped roof, whitewashed boards with a dark plinth, a window with balusters. Machine: the cumbrera frays like a cut hose. Same width as `BP021BOHIO`, its door where that one's is, so it can stand at L3's farm in `house.enter`. |
| `BP382BOHIOPORTAL`, `BP382BOHIOPORTALB` | A portal under its own lean-to on four horcones, with a stool under it (photo 3). On papel, and `B` on ocre. |
| `BP383CHOZA` | A small one: palm boards, one door, the fringe low. |
| `BP384BOHIOTABLA` | Weathered horizontal palm boards, a plank door, a board shutter (photo 4). On gris. |
| `BP385BOHIODOBLE` | The double bohío: two hips and a third roof behind (photo 1). It is the biggest, for a sitio's centre. |

These are stills, so `FlipX` gives the other hand. Where the new ones replace old ones in a level is decided after his look at the
preview. My suggestion is L3's farm and Montecristi's bohíos.

### The tobacco houses

| Name | What |
|---|---|
| `BP386TABACO` | Gable end on. A tall board front, the door low, two shutters high, thatch down both sides close to the ground, a lean-to at the east end. About 1.7x a bohío's height. Machine: the ridge pole is a grooved pipe with a frayed end; the vent over the door is a ribbed eye. |
| `BP387TABACOLARGO` | The long side. A great thatch slope down to a low plank wall, the gable's boards at the west end. For depth 0.6–0.85 behind fields. |
| `BP388TABACOPAJA` | All thatch (photo 1): the gable thatched too, tied with cujes lines. For far off. |
| `BP389TABACODOOR` | The open door's inside, as its own still behind the front: dark, with rows of leaves hanging from cujes. It is there so the door can later open. |

### Wells and pumps

| Name | What |
|---|---|
| `BP390POZO` | **The well by the houses.** A round masonry brocal, two forked horcones with a crossbar, the roldana (pulley) turning on it, the rope down into the dark, and a bucket on the rim. Machine: the pulley's axle is a ribbed eye, the rope frays at its knot. |
| `BP391POZOB` | A plainer one: a curb of planks or stacked stones, one crooked post and an arm, for the poorer sitios. |
| `BP392BOMBA` | The standing pitcher pump: bolted flange, standpipe (a groove tube), the barrel, the spout ending in a beast's head (photo 2), the curved handle on its link, a few drips under the mouth. About his waist high. Drawn now, placed where a richer place stands (L5, toward an ingenio). |
| `BP393BOMBACANOA` | The same pump on a plank cover with a canoa (a trough of half a log) under the spout. |

The pulley wheel and the pump handle are drawn as their own stills on their pivots:
- the wheel can turn (`Spin`, as the windmill's does);
- the handle can later be a lever (E works it, water runs) without a redraw.

### Carts, the plow and the yoke

| Name | What |
|---|---|
| `BP394CARRETACANA` | The cane cart empty: great wheels, plank bed, stakes with lashed poles, the pértiga forward. Machine: the hub is a ribbed eye, the axle a grooved pipe, the lashings `BP128LIANACORD`. |
| `BP395CARRETACARGA` | The same cart loaded with cane, stacked over the stakes, ragged ends out. |
| `BP396CARRETACAJA` | The boxed cart of the tobacco photo, for the vegas and sitios. |
| `BP397CARRETAROTA` | Lying around: one wheel off and leaning on the bed, the bed tipped on its axle end, grass through it. |
| `BP398RUEDA` | A loose cart wheel lying flat in the grass. |
| `BP399ARADO` | **The arado criollo,** the usual Cuban wooden plow, standing. A long beam (timón) running forward to the yoke, one handle (mancera) rising at the back, a wooden sole with an iron share (reja) at its point, and a wedge and a pin holding the beam to the sole. Machine: the share's socket is riveted plate, and the pin is ball-tipped. |
| `BP400ARADOCAIDO` | The plow lying on its side at a field's edge, the beam in the weeds. |
| `BP401YUGO` | The yoke alone lying on the ground, its lashings loose, by a cart without its oxen. |

Today's `BP254CARRETA` stays as it is: it is Montecristi's pushable, and its bed is a step.

### The oxen, alive and standing

Fabio asked for standing only, **"but not simple gifs"**. So an ox is not a sheet of frames played in a loop. It is a **cut-out rig
played live** in the game: drawn in parts, each part moving about its own pivot on its own clock. The whole never repeats.

**The parts.** Each is a ballpen drawing on the ox's card, with its pivot and z-order in a rig file `art/ballpen/rigs/ox.json` (the
PMNGInk `RigDoc` shape: `Parts` with `Pivot`, `Rest`, `Z`):
- body and legs;
- the far legs (a little darker, behind);
- head and neck;
- jaw;
- the near ear and the far ear;
- tail in two pieces (root and switch);
- the dewlap.

There are two coats: a white cebú-like one on papel (`BP402`–`BP405`) and a dark criollo on brown (`BP406`–`BP409`). Loose ones get
horns of three shapes.

**What each part does,** every timer drawn at random within a range, eased in and out, never on a beat:
- **Breathing:** the flank swells and falls about every 3–4s, the rate itself drifting.
- **Chewing the cud:** the jaw grinds in bouts of 20–40 chews, side-weighted, then rests.
- **Ears:** they flick at flies one at a time, now and then both back, and turn toward a sound.
- **Tail:** a slow swing most of the time, a sharp swish at a fly, and a flick when he comes close.
- **The head of a loose ox:** down to graze for a while, up to look, a toss.
- **The head of a yoked pair:** locked to the yoke. The pair can only lower the yoke together, or lean into it.
- **Weight:** now and then the whole body shifts back a few pixels as one leg rests, and settles.
- **A blink;** a skin twitch along the back.

**What the oxen answer.** When he walks near:
- a loose ox lifts its head and turns it his way;
- the ears go to him and the tail goes faster;
- once he is past, they go back to what they were doing.

They never walk off, harm him or block him (`Passable`). This is P7's "creatures that answer him", in the gentlest form.

**The engine piece:**
- A `creature` with `Species: "Ox"`, named by its rig: `Rig` (the rig file) and `Yoked` (paired heads locked to a yoke drawing).
- A new `OxCreature` draws the parts each frame about their pivots and runs the timers above.
- It is seeded per Id, so two oxen side by side never move together.
- A yoked pair is two `Ox` with one yoke still between their heads, standing at a cart's pértiga.

The rig is the same machinery that can later walk them.

**How it is checked:**
- `--shot` frames a few seconds apart, showing no two alike;
- a 60-second `--trace` of each part's angle, showing no period;
- his walk past a loose ox, its head turning.

### The cañaveral

| Name | What |
|---|---|
| `BP410CANA1`–`BP413CANA4` | Clumps of standing cane: jointed stalks (each a thin grooved pipe, the nodes as bands), long arching leaves drawn along their spines, dead leaves hanging. Four widths, taller than him. In front at 1.2–1.5 with `Sway`, and on his line. |
| `BP414CANAFLOR` | A clump in flower, the guin's plumes. A few, not many. |
| `BP415CANAWALL` | The standing field as a band that repeats (whole waves across the sheet, as `BP148SIERRA`), for depth 0.5–0.9, with a drawn end `BP416CANAWALLEND`. |
| `BP417CANACORTADA` | Cut cane: bundles lying in the trash, and a heap ready for the cart. |
| `BP418PAJA` | The trash litter as a top-face texture over the ground's tread in the cut fields, strewn every way. |
| `BP419GUARDARRAYA` | The firebreak road's edge: a dirt track with wheel ruts. Royal palms along it are the palmar's own drawings. |

### L5's backdrop

`tools/ballpen/backdrop_l5.py` writes `images/0001BG/0013` (0012 is left for L4), four tiles a layer, the same way as 0009–0011:
- **Sky:** daylight, high and dry, a few clouds.
- **Far mountains:** blue-grey ridges dark at the crest, the only high ground in sight.
- **The plain:** cane fields as bands, guardarrayas of palms, a far tobacco house or two. Far off, one ingenio's chimney with a thread
  of smoke (an `Emitter`, optional).
- **Near:** the cane wall at its edge.

## Where they go

### L3: one or two carts, and a well

L3 is at 60429 long, and the farm is at 58450–59700: the windmill at 58850, the bohío at 59650.

- **At the farm:**
  - `BP394CARRETACANA` unyoked by the yard, its pértiga on a forked stick, `BP401YUGO` in the grass by it;
  - `BP390POZO` by the bohío.
- **On the hilltops** (around 57000): `BP397CARRETAROTA` lying in the grass, room between beats. It is dressing only, `Passable`.
- **Optionally:** `BP400ARADOCAIDO` at the platanal's edge.

All are laid by `tools/inland/hills.py`. Every Id starts with `hills` so a rerun replaces them. `L3.json` and `hills.py` have
uncommitted changes from the windmills; the run builds on them as they stand.

L3 has no oxen: the farm is at night, and the carts stand idle.

### L5, el cañaveral: daylight, dressing only, no puzzles

`tools/levels/l5.py` on `kit.py` builds `L5.json` whole, as `l1.py` and `l2.py` do.

- **Ground:** `art/ballpen/plans/L5_canaveral.json`, twelve 1600 pieces (19200px). The walk line is near flat (about 690 ± 8 in long
  easy waves, low in the view as Trine 2 frames it; it was 544, a third of the view, until 2026-11-06, and backdrop_l5.py's horizon
  came down from 360 to 480 with it; no BottomY, so the view never sinks) on umber, its tread a deep ocre face (34 over his line,
  42 under) blotched, with two cart ruts and clods. It goes down to world y 768 and past (see the terrain-bottoms rule).
- **Its stretches, west to east:**

| x | Stretch | Dressing |
|---|---|---|
| 0–2400 | **The monte's edge** | Trees thinning out; the first cane appears behind. |
| 2400–5600 | **A sitio** | `BP385BOHIODOBLE` and a bohío, the well `BP390POZO` between them, a boxed cart, hens; a small vega with `BP386TABACO`; the plow standing at a ploughed patch; a loose ox grazing. |
| 5600–9600 | **The guardarraya** | A rutted road between two walls of standing cane, royal palms down both sides, cane swaying in front. |
| 9600–13600 | **The cut field** | The trash underfoot; the standing cane a wall behind. A loaded cart with its yoked pair standing at the pértiga (`BP395CARRETACARGA` + two `Ox`), an empty one, bundles and heaps. The plain opens out and the mountains show. A pump with its canoa (`BP393BOMBACANOA`) at the field's edge. |
| 13600–16400 | **Lying around** | An old cart (`BP397CARRETAROTA`), a wheel, a fallen plow, a yoke in the weeds; a tobacco house far off (`BP387TABACOLARGO`). |
| 16400–19200 | **Back into cane** | Tall cane on both sides, closing in, to the end. |

- **Play order:**
  - `GameLevel.L5 = 5` in `Models.cs`;
  - L3's `Next` becomes `L5`, and L5's is `L21`.
- **Chapter:**
  - one checkpoint every 3200;
  - a trigger at 19000 whose reaction carries `EndsChapter`, so the chapter can be walked and left.
- **The card:** a provisional place, "Hacia el Cauto", and date, both marked *Verify*. The chapters map's rows are not touched until
  the chapter is named.
- **Light:** full day, dry, no rain, `Dust` over the cut field. No night mood anywhere.

## Order of work

Each step ends with a preview sheet over a coloured ground (`--preview`) for his OK before anything goes in a level.

1. **The tool:** `thatch` Strand/Shag/Ties/Hang and the `ridge` op. Old drawings rebuild byte for byte.
2. **The bohíos:** the five new ones.
3. **The tobacco houses.**
4. **The wells and the pumps.**
5. **Carts, the plow, the yoke.**
6. **The oxen:** the parts drawn and the rig file, then `OxCreature` in the engine. Then the checks above: shots, the trace, his walk past.
7. **The cane:** clumps, flower, wall band, cut cane, trash, ruts.
8. **L3:** the carts and the well at the farm and on the hilltops, laid by `hills.py`. Then shots there (`--shot`) and a headless run
   through the farm, showing the old triggers still fire.
9. **L5:** the backdrop, the ground plan, `l5.py`, the enum, `Next` and the card. Then the game built, shots at five places, and a
   headless walk from 0 to the end (`--level L5 --trace`).
10. **Written up** in PATRIA.md (as 3.4d's milestones were) once built and shown.

## Log

- 2026-11-06: plan written; the 19 reference photos read (4 bohíos, 4 tobacco houses, 2 pumps, 9 cane and carts).
- 2026-11-06: Fabio's answers taken in: the cañaveral is L5 after L3, L4 stays the diary's; new names for the bohíos; the usual
  wooden plow; live standing oxen, not loops; daylight; wells with a pulley by the houses, pumps drawn too.
- 2026-11-06: steps 1–5 and 7 drawn (the art only; nothing is in a level yet). `tools/ballpen/countryside.py` writes 31 drawings,
  built and registered in `Content.mgcb`:
  - **Bohíos:** BP381–BP385. Each is walls and guano on two cards (`Stack`, parts named `<Name>_1`...). Sized to his 160px frame: doors
    are 130–146 tall, so the bohíos are taller than BP021 (BP381 is 480x390 against 380x262). In L3, `the bohio`'s Position must move up
    by the height difference when it swaps.
  - **Tobacco houses:** BP386–BP388.
  - **Wells and pumps:** BP390, BP391, BP392, BP393.
  - **Carts:** BP394 (+ `BP394HORQUETA`, the pértiga's forked stick, its own still so a yoked cart has none), BP395–BP398.
  - **Plow and yoke:** BP399 (arado criollo), BP400 (lying flat in weeds, seen foreshortened), BP401 (yoke).
  - **Cane:** BP410–BP414 clumps on 300px-wider sheets so the leaves arch out, BP414 with guin plumes on papel. BP415 is the field wall,
    1600 wide, checked for a seam by laying its two edges side by side. BP416 is its end, BP417 cut cane, BP418 the trash strip, also repeating.
  - **Not yet:** BP389TABACODOOR (waits for a door that opens). BP419GUARDARRAYA's ruts go into L5's ground plan instead of a still.
    The pulley and pump handle are still part of their drawings, and will be split when they move.
  - **Review sheet:** a temporary file in the session scratchpad.
  - **Next:** Fabio's look at the sheet, then step 6 (the oxen rig and `OxCreature`), step 8 (L3) and step 9 (L5).
- 2026-11-06, "go": steps 6, 8 and 9 built and verified in the game (bin/Verify, `--trace`/`--shot`); not play-tested.
  - **The oxen (step 6):**
    - **Parts:** each coat is nine parts, all from `countryside.py`:
      - body and legs, neck and dewlap, head, jaw, ear, tail, switch, lid;
      - the yoke's end `BP404OXYOKE`, shared by both coats.
      - The white cebú is `BP402OX*`, the dark criollo `BP403OX*`.
      - Pivots go in `Content/Images/BP402OX.rig.json` and `BP403OX.rig.json`, which the csproj copies as it does `*.anim.json`.
    - **Neck:** it is its own part, pivoting in the shoulder. Without it a grazing ox's muzzle stopped at its chest.
    - **Size:** the head group is drawn at 0.65 of its first design, and the whole ox stands at `Scale` 0.75 (withers about at his chest).
    - **Engine:** `Ox` in `WorldObjects/Creatures/Ox.cs` (`Species: "Ox"`, `TextureName` the body). `CreatureModel` gains `FlipX` and `Yoke`.
    - **What it does:** breathes, chews in bouts, flicks each ear on its own, swings and swishes its tail with the switch lagging,
      shifts its weight, blinks. A loose ox grazes with its neck down and lifts it. A yoked pair's heads are held to the yoke on one
      shared clock. When he is within 240px its head comes up, its ears go to him and its tail goes faster.
    - **Proved:**
      - a 40 s trace: every ox's events at its own irregular gaps (tail swishes 9.6, 9.7, 9.0, 3.0 s apart; another ox 7.3, 6.0, 6.7, 7.3, 5.7);
      - a strip of frames: the white ox grazing, then its head up at him as he walks past ("lifts its head at him, 239 away");
      - L5 walked end to end, each ox lifting its head as he passes.
  - **L3 (step 8)**, laid by `tools/inland/hills.py` (Fabio's uncommitted windmill change kept):
    - `the bohio` is now `BP381BOHIO`, its foot on the same ground and its door in `house.enter`;
    - the cane cart unyoked behind the dog's yard (depth 0.93), its stick and yoke;
    - `BP390POZO` east of the bohío;
    - `BP397CARRETAROTA` on the hilltops.
    - Checked against a backup of L3.json: exactly those five added and the bohío's texture changed, nothing else.
    - L3's `Next` is `L5`. Ending L3 at the bohío (E at the door) now gives "chapter L3 -> L5".
  - **L5 (step 9):**
    - **Built by:** `tools/levels/l5.py` (the plan `art/ballpen/plans/L5_canaveral.json`, ground `BP420`–`BP458`, 13 pieces);
      `backdrop_l5.py` into `0001BG/0013`; `GameLevel.L5`.
    - **Length:** the chapter ends at 19000 (`canaveral.ends`, fade, `EndsChapter`). Its ground and cane run on to 20800, because
      at 19200 he fell off the end during the fade.
    - **Card:** "Hacia el Cauto", "mayo de 1895", both *Verify*. `Chapters.json` is not touched.
    - **Depth props are not shrunk by depth:** far drawings take an explicit `Scale`, and repeats stand `W x Scale / depth` apart
      (`wall()` in l5.py lays each cane wall as a west end, the sheets and an east end).
    - **Loaded cart:** stands at `Depth` 0.99, so the near ox is in front of its pértiga and the far ox behind it.
  - **Not done:**
    - Montecristi's bohíos and the fisherman's hut still use the old drawings, waiting for his word;
    - the fallen plow at L3's platanal (it would crowd the farm);
    - PATRIA.md's write-up, to follow his look.
