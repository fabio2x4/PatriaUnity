# L4, la Cueva de Juan Ramírez: plan and log

Started 2026-11-07. Fabio's ask: L4 from the diary, with a lot of vertical displacement. Movement in x too, but many climbs and pits
until the cave, then a stretch inside it. Done as L5 was: laid out and drawn with the skills and tools, dressing only, no puzzles yet,
typical Cuban things, in his drawing style.

## What the diary says (DIARIO.md, 12 April)

- **The way there:**
  - at 3 in the morning they call at the house;
  - "Por repechos, muy cargados, salimos a buscar a Mesón, al Tacre";
  - "En el monte claro, esperamos, desde las 9, hasta las 2";
  - "Seguimos por el cauce del Tacre";
  - "Nos metemos en la cueva, campamento antiguo, bajo un farallón a la derecha del río";
  - "Dormimos: hojas secas."
- **Times:** Gómez has them at the cave about six in the evening, so the chapter runs from night through dawn and day to dusk.
- **The bed:** the Tacre's bed is very stony and dry most of the year, but it was up that day (Lubián, in the CEM 2014 notes).
- **The rock:** the cave is in the San Ignacio conglomerate, cobbles set in rock. In life it is a narrow gap under a great block
  (EcuRed); the game makes it a cave he can walk into.
- **The vertical, honestly:** the climbs to the cave were repechos, short steep rises. The great climbs are the 14th's ("Subir lomas
  hermana hombres"), after the cave. L4 takes its height from the repechos and from the Tacre's gorge and dry falls; the 14th's
  climb is left for chapter 5.

## The layout

`tools/levels/l4.py` builds `L4.json` whole, on `kit.py`.
- **The walk line:** a `Profile` laid a feature at a time:
  - flats and slopes;
  - rock faces in four shapes, picked at random so no two climbs read the same: weathered (a scree apron, the face leaning back
    with a bulge or a hollow, the lip rolling over into a shoulder), a dome (one wide round boss), a crag (straight facets that
    kink, perhaps a narrow ledge, a square lip) and a slab (one straight face leaning well back, a crisp edge). Any rise going up
    taller than 105 is broken into tiers of uneven height, the shelves between short or long, level or tilted, so a plain jump
    gets up each one; only the root faces need climbing. Each face takes its foot and shoulder out of the next flat, so the
    features after it stay where they were laid;
  - flats that wander a few pixels, each its own, and slopes bellied out or hollowed;
  - grietas: pits with a floor;
  - pozas: hollows with water.
- **The ground:** drawn from that line as the plan `art/ballpen/plans/L4_cave.json`, seventeen 1600 pieces, `BP500`–`BP550`.
  The tread wanders: its depth behind his line runs 10–40 and in front 18–22 (`TreadDepth`), and its paper wanders through mixes
  of its ink with umber, papel, brown or negro every 150–450 px (`PaperStops`).

| x | Stretch | His feet (y) | Light | What is there |
|---|---|---|---|---|
| 0–2400 | **La casa** | 690 | night | Adela Leyva's bohío with its portal (BP382), the naranja agria, plátanos, a mango, the poorer well, the talanquera left open; bats |
| 2400–7000 | **Los repechos** | 600 to −890 | dawn | Steep rises and rock faces in tiers of 105 at most, each a plain jump; a tall face of 360 with roots; two grietas with thorns at the foot (Hurts 8, climbed out of by tiers). Cardones, tuna, boulders, guano palms at 0.75, a guásima, a cupey, magueys in front, a guincho |
| 7000–11260 | **El monte claro** | −890, a knoll to −1040 | day | Open woods: ceiba, yagrumas, guásimas, cupey, jagüey. Flowers and ferns, a zunzún at the bush, butterflies, cotorras, falling leaves, lianas hanging in front. **The yaguas where they waited**, under the guásima |
| 11260–14400 | **La bajada** | to 640 | day | Drops, a grieta with thorns, a tall face of 420 with roots for going back up, boulders, tuna; the first bagá and caña brava at the bank |
| 14400–20200 | **El cauce del Tacre** | 660 to −200 | afternoon, dusk from 17400 | The stony bed: cobbles on its face (the tread's `Clods`) and along its back (BP470/471), boulders, two pozas and two potholes with water left by the rise, four dry falls to climb, each in two tiers. Bagás, yagrumas, a jagüey, caña brava; a garza in the poza |
| 20200–23400 | **La cuesta** | −170 up to −900, down to −670 | dusk | The second mountain: out of the ravine up its flank by tiers, a grieta with thorns, a tall face of 250 with roots, over the shoulder and down into the saddle under the farallón. Cardones, tuna, boulders, guano palms, a yagruma, a guásima, magueys in front, a guincho |
| 23400–24600 | **El farallón** | −670 to −770 | dusk | The face (BP460), a ledge up to the mouth, lianas in front, **bats coming out of the cave** |
| 24600–27200 | **La cueva** | −770, −690 | inside | The cave in section (BP461, BP462): rock overhead, roots through it, the vault dim. The campamento antiguo: an old lean-to of the Guerra Grande (BP463), its yaguas (BP465), the fogón of three stones with its ember (BP464, Glow). The bed of dry leaves (BP466) at 26640 ends the chapter: "Dormimos: hojas secas." Then a fade. The back of the cave is a wall |

- **Up and down:** from 690 at the house to −1040 on the knoll is 1730px. Down again to 640 at the bank, up the falls and the
  cuesta to −900, down into the saddle and up the farallón to −770 at the cave. `TopY` is −1500.
- **The pits never kill:** every grieta and pothole has a floor and walls of 190–220, got out of by the ledge. Thorns cost a blow,
  water only wets. There is no fade or put-back anywhere.
- **Checkpoints:** nine, one about every 3000, each on a flat and never in a pit.
- **The card:** *Cueva de Juan Ramírez*, *12 de abril de 1895*, "Por repechos, muy cargados."
- **Play order:** `Next` is L5, and L3's `Next` is L4 now. Chapter 4 on the map is L4.

## The drawings

### `tools/ballpen/cave.py`, from BP460

| Name | What |
|---|---|
| `BP460CLIFF` | The farallón from the bed, 1500x1000 on gris. Conglomerate in beds dipping east, cobbles, joints, ledges with grass and bromelias, lianas off the crest. **The machine:** a spring out of a ribbed pipe. Its east end goes dark toward the cave |
| `BP461CAVEMOUTH`, `BP462CAVE` | The cave in section, 1400 and 1500 wide, 700 tall: rock above in heavy pen, the ragged ceiling with knobs and roots, the vault's back wall pale by the mouth and darker going in, the cave's end closing the east side |
| `BP463OLDSHELTER` | The campamento antiguo: horquetas, one fallen, the pole sagging, rotted yaguas hanging |
| `BP464FIREPIT` | Three stones, ash, charred sticks; the ember's Glow at `EMBER_GLOW` |
| `BP465YAGUAS`, `BP466LEAFBED` | Yaguas laid flat with leaves on them; the heap of dry leaves |
| `BP467CUPEY` | The cupey, "de piña estrellada": aerial roots, round leaves, the fruit split into stars |
| `BP468BAGA` | The bagá of the Tacre's bank, its foot in buttresses |
| `BP469ORANGETREE` | The naranja agria, its oranges on an ocre card, stacked |
| `BP470COBBLES`, `BP471COBBLESB` | The Tacre's cobbles along his line, 1600 and 400 wide; they repeat |

### Reused

- **Rock and scrub:** the roots (BP101), thorns (BP132), outcrops (BP131), cardones (BP241/242), tuna (BP244), maguey (BP245), guano
  palms (BP246).
- **Woods:** guásima (BP141), yagruma (BP091), ceiba (BP090), jagüey (BP066).
- **Gorge and riverbank:** cliffs and cascade (BP064/065/103), caña brava (BP092/093), boulders (BP050/051).
- **The house:** plátanos and mango (BP142–144), the portal bohío (BP382), the poorer well (BP391), the open gate (BP137).
- **Creatures:** bats, the guincho, the zunzún, cotorras, butterflies, the garza.

### The backdrop: `tools/ballpen/backdrop_l4.py` into `0001BG/0012`

- **The skies:** the Purial in three ranges, close and high, in the sky's own layer, which never moves up or down. They stay on the
  horizon as he climbs, while the nearer hills fall away under him. The same ranges come three times:
  - by day (`Layer0`);
  - by night (`LayerNight`, shown to 3000);
  - at dusk (`LayerDusk`, on new `dusk` papers, from 17400).
- **Under the ranges, the foothills:** forest, then dry slopes with cardones, in each sky's own papers. The nearer layers fall away as
  he climbs (`Layer1` at 0.38 drops 480px on the knoll), and without these the ranges' pale feet showed as a flat grey band.
- **No photographed clouds:** `LayerCld` sank under the ranges as the view rose. The skies have their own drawn clouds.
- **`Layer1`:** the dry coastal hills of Imías on umber, cardones on their skylines.
- **`Layer2`:** the Tacre's valley, monte with royal palms.
- **Night is in the sky only**, as Fabio asked. The one world dark is inside the cave, a hole (`Darks`), with the fogón lighting it.

### Tool work, all off by default

Every other plan and drawing rebuilds as before.
- **`terrain.py` plan pieces take three new fields:**
  - `Bottom`: drawn only as far down as any view of the piece reaches. Without it, the heights would have been 2300px tall.
  - `Extra`: ops in world pixels, drawn over the earth. Here they are the conglomerate cobbles and beds in each rock step's cut.
  - `GrassRuns`: grass only along the level runs, never up a face.
  - `ToneLine`: the earth's depth and strata measured from a smoother line, so the earth runs on under a step. Without it, every
    face drew a seam straight down to the piece's foot. `motifs.ground` takes it as `tone_line`.
  - `TreadOp`, on a piece: its tread's own fields over the plan's. Here they lay the Tacre's cobbles on the bed's face.
- **Checked:** L5's pieces write byte for byte as before (hash of every `BP42*` drawing and the sheet).
- **`pen.py` gains four papers:** `dusk`, `duskcloud`, `duskfar`, `dusknear`.

## Still open

- **His look.** Nothing is play-tested.
- **The puzzles,** later, as for L5. The grietas, the roots, the pozas and the fogón are the places they could go.
- **Pages:** one or two hidden, when the puzzles come. DIARIO.md has candidates.
- **The river risen in the night,** "con estruendo de piedras que parecía de tiros" (the 13th): a possible event, not built.
- **Companions at the cave** (a story moment): not placed yet.
- **"El templo":** not in Martí's diary, and still to be checked in Gómez's.

## Log

- 2026-11-07: the diary read for 11 April to 17 May (DIARIO.md). L4 laid out, drawn and built as above.
- 2026-11-07, first shots:
  - **Taken out:** the outcrop (BP131) on his line, which read as a grey crate; the gorge walls (BP064/103), which read as flat
    brown and grey blocks; the photographed clouds.
  - **Smaller:** the guano palms, which were too big and hung over him.
  - **Redrawn:** steps ragged; the earth unbroken under them; the vault dark from its first pixel.
- 2026-11-07, verified headless (`bin/Verify`, `--trace`). Holding Right and Shift and tapping jump, he goes:
  - up every step by the ledge, and into each grieta and out of it, with the thorns' blow;
  - up the roots with Up;
  - across the monte, down the bajada, up the Tacre's four falls and out of both potholes;
  - up the farallón's ledges and into the cave.
  - The leaves fire `cave.sleeps`, and the chapter goes on to L5. The whole walk is about two minutes.
- 2026-11-08, Fabio: "make the rock steps less square, more natural. Some of the climbs are unreachable", naming the one before
  4100.
  - **Why it failed:** that face (200, at 3947) leaned back 24px, so the probe past his hands landed on the face itself, never on
    its top, and the catch never took. A walking jump got only partway up it. The earlier headless walk used Shift.
  - **Fixed:** rises are tiers of 105 at most, each with a plain jump; the faces are redrawn as weathered rock (above).
  - **Verified headless without Shift** (Right held, jump tapped): the house to the roots, then the roots with Up, then to the
    leaves, `cave.sleeps` and L5.
  - **Also:** the paper blends across a whole piece where a stretch changes paper (6400, 11200, 14400), instead of cutting at the
    seam. The cascade behind the bed went: it read as a grey box. The pozas' water sits inside its hollow. A short cobble strip
    (`BP472COBBLESC`, 200) fits the shorter flats. Scrub and boulders on a slope stand on the line (`Dress.on(anywhere=True)`).
- 2026-11-08, Fabio: the water in the pits and pozas looked flat, its ends square. Clear water takes `Shore` now (off by default):
  each column is drawn only down to the ground under it, and the foam lies along the banks it really meets. L4's pozas and potholes
  are laid over their whole hollow with it, so they fill it. No other level's water changed.
  Then smoothed: with `Shore` the bed is found under every pixel and drawn in 1px strips, so the edge follows a sloping bank
  without 6px steps; the surface keeps its 6px steps.
- 2026-11-08, Fabio: `Shore` on the water in the other levels too. All 14 clear waters in L1, L2, L3 and L25 have it, in their JSON
  and in the tools that write them (l1_river.py, l2_town.py, inland/canada.py, inland/canada2.py, which hills.py uses). The bed is
  found by `Level.TerrainBelow`, the terrain line only: the old lookup took a deep pool's own bed for ground and would have drawn it
  4px deep, and a branch or a box over a pool would have cut a hole in it. Where no terrain lies under a deep pool, it is drawn to
  its own floor as before. Checked by shots of every pool.
- 2026-11-08, Fabio: the rock steps in the cauce more natural too. The Tacre's dry falls and potholes are water-worn now
  (`Profile.falls`, `Profile.worn`), not the dry slopes' weathered faces:
  - each fall in uneven tiers of 95 at most, with tilted slabs between them, 40-130 long and rising 6-24;
  - each face rising smooth out of a scour hollow and rolling over like a whale's back, with no beds ruled across it;
  - the first tier's scour holding water left by the rise (`cueva scour N`, with `Shore`);
  - the potholes bowls, the floor rounding up into each wall, and their water sized to the real floor.
  - The falls are a little lower (180-190 in place of 200-220), so the farallón and the cave sit 40 higher. The cauce's
    hump and some flats went to make room.
  - `ShoreDip` is 18 now, so pool water reaches the drawn bed's edge, 20 under his line, instead of stopping short of it.
  - Verified headless without Shift from 14300 to the leaves and L5. Shots of the falls, both potholes, and L1's and L3's
    pools.
- **2026-11-08, the climbs made different, a second mountain, the path wandering.** Fabio: the steps looked identical; some
  curved, some sharp; another climb before the cave, since it read as one mountain up and down; a boulder showing under the
  tread in two places; the path too constant in colour and width.
  - Faces come in four shapes, picked at random: weathered, dome, crag (facets, maybe a narrow ledge, a square lip) and slab.
    Tiers are uneven (0.55-1.45 of each other, 105 at most), their shelves 24-130 long and tilted 0-14. Every flat wanders its
    own amount and period; slopes belly out or hollow.
  - **La cuesta**, 20200-23400: two more pieces (`BP545`-`BP550`, seventeen now). Up from the Tacre by tiers, a grieta with
    thorns, roots up a 250 face, the top at −900, down into the saddle under the farallón, a ledge to the mouth at −770. The
    farallón, the cave and the leaves moved 3200 east (`SLOPE`, `CLIFF`, `CAVE` in l4.py); the leaves are at 26640. Nine
    checkpoints. CVN and CVO are earth now, so `BP539ROCKCVN` and `BP542ROCKCVO` were taken out of the book, Content.mgcb and disk.
  - The paper turns across a span about each stretch's start, not a whole piece, so the saddle under the farallón is grey.
    The cave's heavy hatching starts on its inner piece only, with no seam at the farallón's foot.
  - **The boulder:** anything stood `anywhere` now goes to the nearest spot where the ground under it varies 10 at most, out
    of any grieta, and nothing sinks deeper than 18 below the line's highest point under it, which the near tread hides.
  - **The path:** `TreadDepth` in a plan piece varies the tread's depth (10-46 behind his line, 18-22 in front), and
    `PaperStops` on a drawing (pen.py) lets its paper wander through ink mixes along x; L4's treads change mix every 120-380.
    Other levels rebuild byte-identical (L1, L2 checked).
  - Verified headless without Shift: house to the repechos roots, up them with Up, on to the cuesta roots, up them, then to the
    leaves; `cave.sleeps` and L5. Shots of the repechos, the cauce, the cuesta and the farallón.
- **2026-11-11, the cave beat, the light and the bee's insides.** Fabio: the cave beat to look and feel better, the sleep not
  optional, L4 more like Trine 2, more of his cat-bee's insides in the larger drawings. The night is the hinge now: leaves, fire,
  a bed of leaves, sleep; a fall of blocks shuts the back until the night brings it down; the machete is caught in the dry vine
  behind it. Moving flames, coloured light, shafts and cocuyos (Level.Fire.cs); ribs and riveted bands in the cave's sections,
  the farallón and every ground piece. The whole of it is in PUZZLES_PLAN.md's log for this day.
- **2026-11-11, the sweep.** Fabio: "start the level from the beginning, sweep it, walk it, and fix any weird looking images,
  water with square corners, strange looking pieces." Shot every 1000px from the house to the vera (`--start`), read, fixed, shot again.
  - **Water.** Every pool is fitted to the hollow it lies in (`basin()`, `pond()` in l4.py): its surface under the lower rim, its
    ends where the ground comes up through it. Laid as boxes, the potholes' water lay over their east banks, and the vera's river
    floated over its bed with the sky under it. The floor corners of every hollow that holds water are worn round in the walk line
    itself (`round_corner()`), so the pozas, the potholes and the chamber's pool are bowls. Two puddles that lay inside a pothole's
    water are gone.
  - **Things in front that floated.** The five magueys in front showed only the black tip of their flower stalk, in mid-frame on the
    steep rises; they stand behind his line now, whole. The malanga moved off the knoll's slope to the level shoulder (8150).
  - **The vera's cliff** ended in a ruled dark edge against the sky; it is turned (`FlipX`), its sloping shoulder ending it.
  - **The cave's ground** began its heavy hatching at a ruled seam (27200, 32000); the piece each side is worked halfway.
  - **The tread** from 19500 to 20600 read as snow; the gris mixes take less papel.
  - **Looked at and left:** the paper turning from grey to ocre is a smooth wash at full size (it showed as blocks only in my
    reduced sheets); the dome boulders; the notch at the deadfall, square by design; the level's cut end past the vera's east
    wall, which he cannot reach.
  - Verified: L4's warnings are only the piece-edge ones; the cave beat run again after the rebuilds.
- **2026-11-12, the inner galleries.** Fabio: 5000px more of cave, with water and puzzles, between the cleft and the camp. Laid
  between the chamber's root climb and its mouth (`inner()`, `galleries()` in l4.py): a flooded sima crossed on two lianas, a
  flood-jammed trunk felled with the machete as a bridge, the river inside the rock crossed on a floating trunk. 26 pieces, END
  41600, `BANK_X` 38800; pieces 23-25 are `L4_cave_b.json` (BP650-BP658). PUZZLES_PLAN.md's log for this day has it whole.
- **2026-11-12, the deeper galleries and the view over him.** Fabio: three beats after Inside (a long ramp he slides down, a wooden
  door pried open in three goes and crawled under, a ladder nearly upright that he pushes over onto very high ground), built as
  mechanisms to use again; and the camera to show more over him in every chapter, moving smoothly. `deeper()` and `deeps()` in
  l4.py lay 7000px (five of the vault's 1400) after the river inside: the chute 38025-40025 falling 820, the boarded way at
  40785 under a rock lintel (BP685), the ladder's foot at 41537 under a sheer face of 560, the high ground, tiers back up. The
  mouth is at 45879, `BANK_X` 46100, 31 pieces (CWA-CWE past CVZ), END 49600, `TopY` -1700. Art: tools/ballpen/deeper.py
  (BP680-BP685), cave.py (deep sections BP686-BP690, `room()`; the rock cap over every vault sheet, BP691). PUZZLES_PLAN.md
  L4-6 and PATRIA.md 3.1 have the mechanisms. Traced each beat and its cheats, and from the high ground to `camp.reached` and L5.
- **2026-11-13, the boards to L2, the five off the vera.** Fabio: the cave's beats look good; the door of planks goes to the town
  (now L2's boarded gate, PUZZLES_PLAN.md). The boarded way and its lintel left the low gallery (BP681-BP685 stay in deeper.py,
  unused). He saw the five again "next to the boniato cooking ones": their last station stood them on the vera's yaguas; it is
  gone, so after the cleft only Silvestre and Leyva are at the fire. The diary's lines (the night, the vera, *Asamos boniatos*)
  carry `Voice: "Diary"`.
