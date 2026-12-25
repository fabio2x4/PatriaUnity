# The road: every chapter, one place each

Every note on a chapter of the 1895 road is in this file, under that chapter's heading, in road order (L5 to L14 in full; L1 to L4 are
documented where the table points). Under each chapter its notes keep their dates, oldest first: the decision, the history, the plan,
what was built and verified, what is still open. What holds for the whole game, learned while authoring one chapter, is gathered in
"Game-wide, learned in the chapters" near the end. Read with `DIARIO.md`, which holds every quote and day used here.

- Never an en dash in anything written for this game: it is his rule, and the fonts are Latin-1 only.
- Older notes kept below were written before a renumbering and say so; "The numbering" gives the old-to-new mapping.

## The road

A chapter's file number is its number on the map. The order is L1 -> ... -> L14, final; the test chapters L21 to L25 are reached only by
`--level`. Since 2026-12-10 no chapter is a placeholder.

| File | Card: place | Card: date | Epigraph (Martí's words unless noted) | Played by | Built by, and where it is documented |
|---|---|---|---|---|---|
| L1 | Montecristi | 1895 | | Martí | `tools/levels/l1.py`; `L1_PLAN.md`, PATRIA.md 3.4a |
| L2 | Cabo Haitiano | 1895 | | Martí | `tools/levels/l2.py`; `CHURCH_PLAN.md`, PATRIA.md 3.4a |
| L3 | Playita de Cajobabo | 11 de abril | | Martí | `tools/levels/l3_playita.py` and L3.json; `COUNTRYSIDE_PLAN.md`, PATRIA.md 3.4b-3.4d |
| L4 | Cueva de Juan Ramírez | 12 y 13 de abril | | Martí | `tools/levels/l4.py`; `L4_PLAN.md`, `PUZZLES_PLAN.md` |
| L5 | Rancho de Tavera | 14 y 15 de abril de 1895 | "Subir lomas hermana hombres." | Martí | `tools/levels/l5.py`; below |
| L6 | Loma de Pavano | 18 de abril de 1895 | "La noche bella no deja dormir." | Gómez | `tools/levels/l6.py`; below |
| L7 | Arroyo Hondo y el Jaibo | 25 de abril de 1895 | "Jornada de guerra." | Gómez | `tools/levels/l7.py` (`l7_arroyo.py`, `l7_ingenio.py`); below, and `INGENIO_PLAN.md` |
| L8 | Camino de La Mejorana | 5 de mayo de 1895 | none | Maceo | `tools/levels/l8.py`; below |
| L9 | La Mejorana | 5 de mayo de 1895 | "En un caballo dorado, en traje de holanda gris." | Martí | `tools/levels/l9.py`; below |
| L10 | Baraguá y el Cauto | 7 al 12 de mayo de 1895 | "¡Ah, Cauto! ¡cuánto tiempo hacía que no te veía!" (Gómez, as Martí writes it) | Martí | `tools/levels/l10.py`; below |
| L11 | Dos Ríos | 13 al 18 de mayo de 1895 | "La seda del agua." | Martí | `tools/levels/l11.py` (2026-12-10); below |
| L12 | La Trocha de Júcaro a Morón | noviembre de 1895 (*Verify*) | none yet | Maceo | `tools/levels/l12.py`; below |
| L13 | La Habana | 24 de febrero de 1899 | none yet | Gómez, no combat | `tools/levels/l13.py`; below |
| L14 | Quinta de los Molinos | marzo de 1899 | none | Gómez, no combat, the end | `tools/levels/l14.py`; below |

`LevelMap.txt` in the repo root is his table of the same road. The status panel's portrait is one picture of Martí (`MN013PORTRAIT`) in
every chapter, Gómez's and Maceo's too (not changed).

### The shape: the three men meet (2026-12-04, 2026-12-06)

Asked 2026-11-22: put in the chapters after the cave in the diary's order, with correct names and dates, each a short stretch of
ground ending in a region that hands on to the next; La Mejorana, Quintín Bandera's camp and Baraguá's mangoes each get explicit game
context; Dos Ríos needs an approach that does not show Martí's death; the game ends on one or two chapters played by Gómez. Asked
2026-12-04: review the diary and see whether any placeholder can be fused or dropped; the game should touch the historical confluence of
Martí, Gómez and Maceo. He took all of my proposal ("go for all"):

- **The shape of the road:** Martí alone (L1-L7), Maceo alone (L8), the three together at La Mejorana (L9; as far as I know the one day
  the three stood together in Cuba, and the 6 May pages are missing, *Verify*), Martí and Gómez west to the Cauto (L10-L11), where
  Martí's road stops; Gómez and Maceo in the invasion (L12); Gómez alone in Havana and the Quinta (L13-L14); the three again as the
  poster's riders of La Mejorana.
- **Arroyo Hondo folds into the cañaveral.** Both cards were "25 de abril de 1895", and the cane plain, the mill whistles and the far
  lights are Arroyo Hondo's night march to the Jaibo. The chapter is "Arroyo Hondo y el Jaibo", epigraph "Jornada de guerra.": a
  new stretch of monte in front of the cañaveral (the thorns and bejucos, the jigüeras, the fight heard through the trunks, the
  stain on the path), then the cañaveral and the ingenio as they were, moved east by the stretch's width.
- **Hato del Medio and Baraguá y el Cauto fuse,** 7 to 12 May, the same plains and the same rain: "Baraguá y el Cauto", "7 al 12 de
  mayo de 1895". The Sabana de Bio in rain with the telegraph wire in the mud, a short stretch of Quintín Bandera's camp, Baraguá's two
  mangoes with one crown (Maceo's place, his protest of 1878; the invasion leaves from them in October 1895), the drop to the Cauto.
  The two executions stay in one chapter, as tone only.
- **The two rain chapters are L3 and L10** (2026-12-05, from the diary): the landing, "Llueve grueso al arrancar. [...] Más chubasco."
  (10 April), and 7 to 12 May, "Lluvia recia." to "con la lluvia continua". Both run Rain 0.85 with lightning, and each holds one rain
  hole, L21's flooding cistern laid in the ground (`tools/levels/rain_holes.py`, art `tools/ballpen/rainholes.py` BP1400-1409): he drops
  into a pit he cannot climb out of, the rain fills it, and afloat he reaches a hanging line and climbs out over the east rim. L3's is a
  sand hole on the beach past the turned boat (1780-2340), out by a liana off an uva caleta; L10's a mud hole in the Sabana de Bio
  (2200-2760), out by the broken telegraph wire off a pole, "El alambre del telégrafo se revuelca en la tierra".
- **Kept:** La Mejorana (the heart: the one chapter with all three from their sheets; the next to author), Dos Ríos (the diary stops;
  the Boca de Dos Ríos is itself a confluence, the Contramaestre into the Cauto, a last image under the diary's last line), Pavano (the
  diary's most famous night; the one to drop if the count must come down again, its night music closing Tavera).

**The players (2026-12-06):** with L6 as Gómez, the road went Martí, Gómez, Martí again, a confusing switch; he said "go for it" to L7
as Gómez too. The road now: Martí L1-L5, Gómez L6-L7, Maceo L8, Martí L9-L11, Maceo L12, Gómez L13-L14. Every change of player falls
on a meeting: the Mayor General embrace (L5 to L6), the camp where Martí waits (L7 to L8), the three at La Mejorana (L8 to L9), Gómez's
camp at Lázaro López (L12 to L13). After Dos Ríos the card is Maceo's, "noviembre de 1895": Martí does not come back, and his death is
never shown (L11). Plan A (L10 played as Gómez) was dropped as a player change, since it would bring back Martí, Gómez, Martí at L9-L11.
Each leader is met once in a chapter (2026-12-07), never twice.

**Days no chapter uses** (2026-12-06): 16 and 17 April (José Pineda's house, the trapiche, pomarrosa rum) and 1 May (the coffee country,
the caracolillo in purple flower).

### The numbering

- **2026-11-22:** the cañaveral moved to after Arroyo Hondo (it had been L5), and every file was renumbered so its number is its place in
  the road; Tavera, Pavano and Arroyo Hondo became L5, L6 and L7, the cañaveral L8 ("Hacia el Jaibo"). Its ground plans keep their names
  (`L5_canaveral.json`, `L5_ingenio.json`), because they name art, not a place in the road.
- **2026-11-24:** Maceo's ride to La Mejorana went in as L9 and every chapter after it moved one number up (L10 to L15).
- **2026-12-04, sixteen chapters become fourteen.** Old to new: L1-L6 as they were; L7 (Arroyo Hondo) and L8 (Hacia el Jaibo) → L7; L9 → L8;
  L10 → L9; L11 and L12 → L10; L13 → L11; L14 → L12; L15 → L13; L16 → L14. Scripts follow their files: `l8.py` → `l7.py`,
  `l8_ingenio.py` → `l7_ingenio.py`, `l9.py` → `l8.py`, `l15.py` → `l13.py`, `l16.py` → `l14.py`, and the backdrops' scripts with them
  (`backdrop_l8.py` → `backdrop_l7.py`, `backdrop_l9.py` → `backdrop_l8.py`, `backdrop_l15.py` → `backdrop_l13.py`, `backdrop_l16.py` →
  `backdrop_l14.py`); folders, ground plans and drawing names keep theirs, since they name art. The `GameLevel` enum ends at L14; the
  save's version goes up, so an older save is set aside (as on 2026-11-01). The map has fourteen marks; Hato del Medio's is gone and
  Arroyo Hondo's mark stands for the fused chapter.
- **Reading older notes:** a note written before 2026-12-04 keeps the numbers of its day. Read L8 (the cañaveral) as L7, L9 (Maceo) as
  L8, L10 as L9, L11 and L12 as L10, L13 as L11, L14 as L12, L15 (Havana) as L13 and L16 (the Quinta) as L14.
- **The files:** `L8.json` → `L7.json`, `L9` → `L8`, `L15` → `L13`, `L16` → `L14`; the scripts and backdrop scripts renamed as listed above, each
  file's own number, `Next` and `kit.write` name changed. Rerun under the new names, L8, L13 and L14 came out byte for byte as the old L9,
  L15 and L16 but for L8's `Next`. `chapters.py` writes L6 and L9 to L12 (L9 borrows the cañaveral at 6400-14400, the same ground as before
  the shift). `GameLevel` ends at L14; `SaveStore.Renumbered` is 4, so a save from before is set aside.
- **Translations:** `English.json` has the new card ("Arroyo Hondo y el Jaibo": "Arroyo Hondo and the Jaibo"; "7 al 12 de mayo de 1895":
  "7 to 12 May 1895") and the five diary lines of the stretch; the two date ranges and "Hacia el Jaibo" that nothing reads any more are
  gone. Items: the pages `sacrificio` (L14) and `campamento` (L13) follow their chapters.
- **The map** (`Chapters.json`): fourteen marks, 3-7 in the south row, 8-11 in the north, evened out. The card on the map shrinks a place
  name too long for it (`ChapterMap.cs`), as "ARROYO HONDO AND THE JAIBO" ran past its edge.

### Placeholders

`tools/levels/chapters.py` wrote a chapter that was not authored yet as a stretch of finished ground borrowed from an earlier chapter
(its ground, treads and drawings moved to x 0, its backdrop, an end trigger 1500px short of the borrowed ground's end, 2600px where a
diary line shows). Since 2026-12-10 its list is empty: every chapter has its own `lN.py`. To author one, give it its own script and take
it out of `CHAPTERS`.

## L5, Rancho de Tavera (14 and 15 April): Martí

### Authored 2026-11-22

The diary's mountain day, 14 April, from the Tacre below the cave over the three lomas to Tavera's rancho at nightfall. `py
tools/levels/l5.py` writes `L5.json` and the ground plan `art/ballpen/plans/L5_tavera.json`. It has 17 ground pieces, `BP891` to `BP941`,
27200 wide. The pieces under the fords are drawn down to 960, so the bed has room for its stones.

| x | Stretch | What is there |
|---|---|---|
| 0-3200 | The Tacre at five in the morning | The cave's fire nearly out and the beds of leaves. The river crossed to the waist and crossed back: two `Wade` fords, the plane narrowed to the strip over them. Bagás high on the banks, caña brava, a garza |
| 3200-9200 | La altísima loma | The long first climb, about 1100px up. The diary's trees in turn behind his line: yaya, majagua, cupey, bagá. The first jutía curled in a lechero's fork at the bench (6250), running up it as he comes |
| 9200-10400 | The first crest | The naranja agria. A rock past it with a page on top, a jump up. The view zooms out |
| 10400-15100 | The second loma | A saddle with a ceiba and a yagruma, then the climb; his palm on the crest |
| 15100-17800 | The third loma | The highest crest (-860); a zunzún at a flower bush |
| 17800-21200 | The Sao del Nejesial | His old palms, mangos, naranjas. Yaguas spread on the ground, Guerra's rancho of horquetas with a page in it, the fire. Cotorras over the clearing. Ruenes' four men at its east edge |
| 21200-24400 | Loma abajo, tibisial abajo | Into the dusk (the sky layer from 20600). Caña brava stands in for the tibisí on both hands |
| 24400-27200 | Tavera's rancho | The rancho of yaguas, the hammock across its entrance, two wax candles lit (a `Glow`), plátanos. Past it the vereda of plátanos, left for the 15th |

- **Companions:** the five who landed with him go on ahead.
  - They wait at the far bank, the lechero and each crest.
  - At the Sao they lie and sit on the yaguas until Ruenes' men come (`sao.hermanos`). Then all nine go down to the rancho.
- **The diary over the walk** (`Voice: Diary`):
  - the fords;
  - the climb's first line;
  - the jutía;
  - the naranja agria;
  - the Sao;
  - "¡Ah hermanos!";
  - "loma abajo, tibisial abajo";
  - he sits in the hammock at the rancho's entrance (a press), the day's last lines, "una paloma y una estrella", then the fade.
- **Pages:**
  - `climbing`, "Loma arriba. Subir lomas hermana hombres.", on the rock at the first crest.
  - `yaguas`, "Lo primero fue coger yaguas, tenderlas por el suelo.", in Guerra's rancho.
- **New drawings,** `tools/ballpen/tavera.py`:
  - `BP887YAYA`: the yaya de hoja fina.
  - `BP888MAJAGUA`: the majagua de Cuba, its flowers on ocre.
  - `BP889LECHERO`: the lechero, forked for the jutía.
  - `BP890RANCHO`: Tavera's rancho.
  - Reused from the cave: the cupey, bagá, naranja agria, yaguas, old lean-to, fire pit and leaf bed.
  - Reused from elsewhere: his palms, the mango, the plátanos, the ceiba, the yagruma, the caña brava and the jutía.
- **The backdrop,** `tools/ballpen/backdrop_l5.py`, folder `0014`:
  - The sierra of Imías in three ranges, higher and greener than the cave's, royal palms on the crests.
  - The green lomas nearer.
  - The dusk layer carries the star and the dove on the near crest, once a screen, so one pair is always in view.
- **Verified 2026-11-22:**
  - Walked end to end headless: every caption in order, both pages taken, the end, then `L5 -> L6 -> L7 -> L8`.
  - Shots at the ford, the climb, the first crest, the Sao and the rancho at dusk.
  - The cave's farallón was taken out of the start: its drawing ends, and the edge showed against the sky.
  - Not play-tested by hand.
- **Next for it:**
  - The 15th, the Mayor General, played on the vereda past the rancho. The ground is already there.
  - The naranja agria knocked down with a stick (a small Trine puzzle).
  - Ruenes' men drawn as themselves; for now they are the companions' silhouettes.
  - The tibisí drawn, instead of caña brava.
- **The sources:**
  - 14 April: the crossing, the climb's trees, the jutía, the oranges, the Sao, Ruenes, the descent to Tavera's.
  - The rancho: Nina Tavera and Miguel Aguirre's, at Arroyo Carlos (CEM 2014, notes 35 and 37).
  - The naming: EcuRed puts the camp at Casa de Tavera, Finca El Descanso, Arroyo de Carlos (Imías), 14-16 April. Cubanet names the
    spot Vega Batea, beside the rancho.

### The Mayor General, built 2026-12-06 (15 April)

An `Embrace` row on Martí's and Gómez's sheets (`marti_poses.embrace`, hip column 44, the two hips 50 apart; `marti.py --only` takes a
row appended at the end and keeps every other row's pixels). Gómez waits under the plátanos at x 24130 on Martí's line; at 24080
(`mayor.general`) the reaction `Embrace`/`EmbraceX`/`EmbraceSide` puts Martí there and holds him 4.6 s while the Leader's `EmbracesOn`
plays the same timing (`Embraces.Frame`: reach, two pats, hold, let go); the naming as a hint, then "Lo abrazo. Me abrazan todos." in the
diary's voice. "Todos" are not shown: no other men are at Tavera.

## L6, Loma de Pavano (16 to 20 April): Gómez

**Built 2026-12-06** (Fabio: "Level Loma de Pavano should be made different, aggressive green mountains, pits, peaks, sporadic falling rocks,
rolling down rocks, dust, packets of dust and small rocks. Wind sound"): `tools/levels/l6.py`, see PATRIA.md "The road after the cave".
The ford, the first climb and its pit, the gorge, the Pomalito, the ridge of teeth, the cumbre and its naranja, dusk, the clearing where the
chapter ends on the night's first line. Not yet: the café cimarrón curtain, the hammocks and the night's music, Martí walking it beside
Gómez, the march to Los Calderos.

**Played by Gómez since 2026-12-06.** Asked that day: Gómez must not come into the game only at the end; he is at Martí's side from
Montecristi on, and the player meets him on the climb. `Chapter.Player` is `SS004GOMEZ` (`l6.py` since it was authored), and he
carries the revolver only, as in the other Gómez and Maceo chapters. The epigraph stays Martí's line. The road was then (L7 is Gómez's
too since later that day, see "The players"): Martí L1-L5, Gómez L6, Martí L7, Maceo L8, the three L9, Martí L10-L11, Maceo L12,
Gómez L13-L14.

This chapter is my proposal, not one of the nine. "La recia loma de Pavano" (18 April) is the diary's other great climb, and its night is
the most famous passage in the diary. A mountain chapter of its own keeps Tavera from carrying both.
- **The way up:** "Por altas lomas pasamos 6 veces el río Jobo". Fords, then the climb, "con el Pomalito en lo alto, y en la cumbre la
  vista de naranja de China".
- **On the crest:** the café cimarrón hanging "como cortinaje tupido" from tree to tree, a curtain to push through, and the view of the
  hoya and the blue mountains.
- **The night, the showpiece:** "La noche bella no deja dormir. Silba el grillo; el lagartijo quiquiquea, y su coro le responde…".
  - Hammocks hung from trunk to trunk in a clearing opened with the machete.
  - The animitas flying slowly round.
  - The forest's music. This is the audio pass's best moment.
  - A Gris stretch: no danger, only the sounds rising.
- **Before dawn on the 19th:** the guide Ramón Rodríguez comes at 2 with hachos and coffee. A torch-lit march "por loma áspera" ends the
  chapter at Caridad Pérez's at Los Calderos: "Pasen sin pena, aquí no tienen que tener pena."

**2026-12-10:** the guao, a Thicket cut with the machete: see "Game-wide", the machete.

## L7, Arroyo Hondo y el Jaibo (25 April): Gómez

### From the diary (2026-11-22)

- **The monte:** "Las espinas nos tajaban. Los bejucos nos ahorcaban y azotaban." Thorns and lianas as the terrain, and a wood of jigüeras.
- **The fight, heard, not fought:** "A las once, redondo tiroteo."
  - José Maceo and Periquito Pérez against Copello's column, out of sight.
  - Bullets strike the trunks near them. The danger is the sound and the splinters, and the task is to keep low and keep moving.
  - "¡Qué bonito es un tiroteo de lejos!" / "Más bonito es de cerca."
- **After:** "¿cómo no me inspira horror, la mancha de sangre que vi en el camino?". A stain on the path, and nothing more.
- **The night march, to end:** over the railway, the far electric lights, torches of cardona, the wounded walking. Then the camp on the
  Jaibo, where he takes medicine out of the jolongo for the wounded. That gives the jolongo a use.
- **The institution:** the paid escuadras lying in ambush, never a face.

### Arroyo Hondo built in front of the cañaveral (2026-12-04)

- **Arroyo Hondo,** `tools/levels/l7_arroyo.py`, x 0-6400 of L7; the cañaveral and the ingenio are built in their own x and moved east
  6400 by `shifted()` in `l7.py` (checked field by field against the old L8: every x moved exactly 6400, nothing else changed).
  Ground `BP1364`-`BP1375` (plan `L7_arroyo.json`), on the deep plane, narrowing to the cañaveral's old tread over its last 800px.

  | x | Stretch | What is there |
  |---|---|---|
  | 0-2000 | The monte | Marabú, aroma and thorns on his line and behind, lianas hanging in front; a ceiba, a bayahonda, a guásima, a yagruma. The diary: "Las espinas nos tajaban. Los bejucos nos ahorcaban y azotaban." |
  | 2000-2980 | The arroyo hondo | Down its bank into the water to the waist (`Wade`) and up the other; bagás and caña brava |
  | 2980-4800 | The jigüeras | Güiras behind and one on his line, gourds emptied on the ground. At 3380, "A las once, redondo tiroteo": six shots over five seconds, splinters off the güira's trunk and earth off the ground near him (emitters `BurstsOn`), the view shaking, the closest making him flinch; then "¡Qué bonito es un tiroteo de lejos!" and "Más bonito es de cerca." |
  | 4800-5600 | The stain | Flat on the path's near half (`BP1363STAIN`), and his line: "¿Cómo no me inspira horror, la mancha de sangre que vi en el camino?" |
  | 5600-6400 | Toward the cane | The monte thinning; a ceiba on his line at 5880 hides where the backdrop changes |

  - **New art,** `tools/ballpen/arroyo.py`: `BP1360JIGUERA` and `BP1361JIGUERAB` (a güira: short trunk, long crooked limbs that branch,
    tufts of narrow leaves, the gourds growing off the wood; a socket in the fork; gris, turquesa and leaf cards), `BP1362GOURDS`,
    `BP1363STAIN` (crimson).
  - **The backdrop:** the cañaveral's sky and far plain stay; over the monte, 0001's two rows of trees (as L8 borrows them) stand in place of
    the near cane plain, cut at 5880 behind the ceiba's trunk.
  - **Fixed on the way:** `head()` placed the wood head by its picture's size, three times its game size since its Density became 3, so a
    rebuild would have stood it 570px too high; it reads the machine's Density now.
- **Verified:** L7 run from its start through the arroyo (wading), the fight and the stain into the cañaveral; shots of each stretch and
  a strip through the shots; L7's end hands on to L8, L6 to L7, L8 to L9, and L9 → L10 → L11 → L12 → L13 walked headless; L12 shot as
  standing in the world from his sheet).

### Played by Gómez (2026-12-06)

- **Why Gómez fits the day:** "Jornada de guerra" is a fight heard through the trunks, and the general was there. Martí writes of him
  that day: a wounded man is pulled along by the leg, "Y Gómez lo monta a su grupa." Not built yet (he walks in the game).
- **Built:** `l7.py` writes `Player=SS004GOMEZ`, `Carries=['revolver']` (no puzzle in L7 uses a carried item). At the chapter's end,
  on the plain past the flood, Martí stands from his own sheet (`Leader`) at a ceiba's foot, turning to Gómez as he comes, and the
  diary says "Ahora hurgo el jolongo y saco de él la medicina para los heridos." The diary lines before it stay, as in L6, in the
  diary's voice. Run headless: the arroyo, the shots and the stain as Gómez; the camp shot. The ingenio was not walked again (the
  two sheets have the same frame height and belt, so the same body).
- **Not changed:** the status panel's portrait is one picture of Martí (`MN013PORTRAIT`) in every chapter, Gómez's and Maceo's too.

- **Still open (2026-12-06 proposal):** the night march over the railway (the far electric lights, cardona torches), the camp on the Jaibo,
  and "Y Gómez lo monta a su grupa" (he lifts the wounded man onto his horse).
- **The cañaveral and the ingenio** (built as L5, then L8; x +6400 in L7 since 2026-12-04): `INGENIO_PLAN.md`, `COUNTRYSIDE_PLAN.md`.
- **2026-12-10:** the guao moved to 6620 at his word, where the monte meets the cane (laid by `l7.py` `GUAO` after the shift; 2 blows,
  headless). The ingenio tints instead of the room wash; the dog a jointed rig (BP1772DOG).

## L8, Camino de La Mejorana (5 May): Maceo

### Authored 2026-11-24 (written as L9)

Asked 2026-11-24: a chapter played as Antonio Maceo, in the middle of the road and in the timeline's order, drawn in ballpen with many
shadows, ribs, pipes and machine pieces; horses alone and in groups; many trees behind, using the rows he drew for 0001 and 0002; at least
20000 long; a wide path, not a line; a huge casa de tabaco with a 3D entrance like the church's and the ingenio's, no door or puzzle, many
leaves hanging, and a straight 3000 walk inside it. Of three places offered (the ride to La Mejorana, Vuelta Abajo in January 1896,
the Duaba landing), he took the ride to La Mejorana, which makes it L9. **La Mejorana and every chapter after it moved one number up**
(L10 to L15), in `chapters.py`, `Chapters.json` (the map) and the `GameLevel` enum (L15 added).

`py tools/levels/l9.py` writes `L9.json` and the ground plan `art/ballpen/plans/L9_mejorana.json`: 15 pieces, `BP959` to `BP1003`, 24000 wide.
The player is `SS005MACEO` (`Chapter.Player`); he carries only the revolver.

| x | Stretch | What is there |
|---|---|---|
| 0-2600 | Maceo's camp | The golden horse saddled by the rancho, the escort's three horses picketed, the fire, palms. His escort (four Companions) go on ahead |
| 2600-6400 | The potreros | A herd of five on the near grass that bolts as he comes, three far off, a white horse alone under the ceiba; palms, mangos |
| 6400-8000 | The arroyo | A `Wade` ford, a bay drinking at it, cañas and bagás |
| 8000-11400 | The monte's edge | A loose black horse, three grazing in a clearing behind |
| 11400-12800 | The vega | Rows of tobacco in flower and topped, into the depth; a bohío. The camera draws back to look up at the house (`Reveals Above`) |
| 12800-16000 | The casa de tabaco | In through the open west doorway (a `Threshold`, as the church's), 3000 straight under the tiers, out at the east gable |
| 16000-20400 | The cafetal | Plátanos, mangos, an orange tree, palms; four horses in a cerca, a loose bay |
| 20400-24000 | Toward La Mejorana | The end at 22520: he mounts his golden horse past the gate (a press) and rides on under Martí's line of the day, "Maceo llega, en un caballo dorado, en traje de holanda gris." |

- **The house,** `tools/ballpen/tabaco.py`, through the church's lens (`W(s, v, t)`): `BP946TABACO` the west gable of boards with its great
  doorway, the guano down over the long south side, its vents propped open, the cumbrera a frayed grooved pipe; `BP947`/`BP948` the band
  (boards, the frame's horcón, inner boards) and the inner face (the day thin between the boards); `BP950TABACONEAR` the near plate
  (`py tools/ballpen/tabaco.py --near` after BP946 is redrawn; it takes about 8 minutes).
- **Inside:** the tiers `BP951`-`BP953` (green, yellowing, cured: the rail, the cuje ends as ribbed sockets, the fringe of leaves) as depth
  props at 0.7, 0.8, 0.9 and 1, horcones `BP954`, sartas swaying close in front `BP955`/`BP956`; the backdrop's `LayerIn0`/`LayerIn1` tinted.
  The east gable `BP949TABACOEAST` stands at 16000, seen from both sides; past it the day's layers (`Cut`).
- **Horses,** `tools/ballpen/animals.py`: `BP942HORSE` bay, `BP943HORSEB` black, `BP944HORSEW` white, `BP945HORSEG` the golden horse,
  saddled and bridled; jointed legs (`FORELOW`, `HINDLOW`, `KneeAt`), which `Animal.cs` folds at the knee and hock as a leg swings
  forward. Behind his line they stand past the plane's far edge, or the tread hides their legs.
- **The backdrop,** `backdrop_l9.py`, folder `0015`: the sierra, the coffee lomas with a casa de tabaco and La Mejorana's chimney far
  off, the potreros; between them 0001's two rows of trees, borrowed by name (`0001\Layer1_*`, `0001\Layer2_*`), drawn lower (a
  negative `Lift`). 0002's rows (autumn reds, bare trees, larches) were left out: not Oriente.
- **Verified 2026-11-24:** run end to end headless: the herds bolt, the doorway's threshold goes in at 13140, `mejorana.road.ends` fires,
  then L9 -> L10 -> L11. Shots at the camp, the herd, the vega, the doorway (a strip), inside, the east gable. Not play-tested by hand.
- **Open:** an epigraph for the card (none yet); the tobacco here is a stretch for the Santiago hinterland (small vegas, not Vuelta Abajo's
  houses). The barn inside is one dense wall of leaves; a gap low down would show the far wall and its light.

## L9, La Mejorana (5 May): Martí, ocre

### History

What happened: Maceo receives Martí and Gómez at the ingenio La Mejorana, 5 km from Dos Caminos (San Luis, today Songo-La Maya; a
memorial park stands there). There is a feast, then the meeting of the three, which goes badly for Martí: Maceo wants the war run by the
generals, Martí wants a civil government. The 6 May pages are missing from the manuscript.

For the game:
- **The arrival.** Maceo's camp in fiesta: chickens killed, the batey full, a crowd of mambises.
- **Maceo rides in.** "en un caballo dorado, en traje de holanda gris". A rider and a horse, the brightest thing in the chapter. This is
  a reason to draw a horse.
- **The closed room.** The three go into the casa de vivienda: a big country house of four rooms with a back patio and a flamboyán, as
  historians describe it (*Verify* in print). The camera stays outside. Through a window or under a door: voices low, then raised, no words.
  - The tone rules say politics inside the revolution is a line or two of mood, never a debate. The room you cannot enter is that line.
- **The night.** "como echados, y con ideas tristes, dormimos". A rancho fangoso open to attack, rain coming.
- **The missing pages, as a beat.** The diary's next page is blank: the 6th was torn out or lost. A page he finds and cannot read.

### Proposed 2026-12-06

Asked 2026-12-06: research the web, the diary and Cuban documents on the places as they were in the 1890s, and give the unfinished
chapters their backgrounds, theme, puzzles, mechanisms, beats, animations and characters. Proposals only; he asked to log them and to
start authoring one (L9 first).

- **Theme:** the feast outside and the closed door. A warm crowded afternoon turns to a wet sad night; the one chapter with all three
  men from their sheets.
- **Backdrop:** far, a blue range south of the Dos Caminos valley (*Verify* which); middle, cane, potreros and the mill's brick
  chimney (EcuRed: the ingenio of Manuel de la Torre y Griñon, 39 caballerías, partido Jutinicú); near, the batey and a flamboyán in
  flower (they bloom in May; one source puts a flamboyán in the house's back patio). Storm clouds build all afternoon.
- **Stretches:** the cañaveral's edge and a potrero of mambí horses; the batey en fiesta (Street crowd of mambises, hens loose, cooks at
  a fire, a pilón); Maceo rides in on the golden horse and the crowd turns (Street `WakesOn`), he dismounts and embraces Martí; the
  casa de vivienda through church.py's lens, the three go in and the camera stays outside: lamplight in the window, voices low then
  raised, no words, no silhouettes; dusk, then the rain: "como echados, y con ideas tristes, dormimos".
- **Puzzle:** the rancho before the flood. The low batey fills in the rain (L21's rising Plane water); he props a fallen horqueta and
  carries yaguas to raise a barbacoa (four horquetas, yaguas on top, as the diary has it). Other ways up: a cart tipped against the
  barn, the flamboyán's low limb.
- **Hidden page:** a torn page (the 6 May pages are missing from the manuscript, CEM 2014 note 205), in a catauro on the barn's rafters.
- **Characters:** Maceo, Gómez, the mambí crowd, cooks, hens, dogs, horses.
- **Animations:** the golden horse at a canter, petals falling, cooking smoke, the lamp flickering in the window, the first rain on
  the yaguas.

**To settle in print:** the La Mejorana house's look (Lubián's *La ruta de Martí*, 1938).

### Built 2026-12-06

`tools/levels/l9.py` (writes L9.json, 0-17700), art in `tools/ballpen/mejorana.py` (BP1467-BP1472), backdrop `tools/ballpen/backdrop_l9.py`
(folder 0019, an afternoon sky and a LayerDusk shown from 10800), ground BP1480-BP1515. Played as Martí, from the proposal above:

- 0-2900 the road with Gómez, "Maceo los ha citado en Bocuey."
- 2900-5000 Maceo rides out on the golden horse (a Rider with the new HaltX/TurnsOn): he reins in at 3780, the diary line, then turns
  and leads them east to the ingenio.
- 5000-7000 the cane with the loaded cart and the escort's horses.
- 7000-11200 the batey en fiesta: trapiche, the camp at its fogones (Street), hens, the owner's table, the flamboyán in flower with the
  catauro on its low limb (400 up). The hidden page ("Faltan en el manuscrito las hojas del 6 de mayo."): push the ox cart east until
  it rests against the brick tendal at the trunk, climb it, catch the limb, push the catauro off; it breaks and the page is in it.
  The casa de vivienda behind with its portal; Maceo embraces him there; after the meal, "Me hiere, y me repugna."
- 11200-17700 at dusk they ride on (a Mount with the new MountFrom, Gómez a Rider beside), the rain coming from 12400, to a rancho
  where he sits on the leaf bed (a press) for the talk and lies back at "como echados, y con ideas tristes, dormimos." Then L10.

Verified headless 2026-12-06: the road to L10 run end to end (every signal, the embrace, the mount from 11500 to 16940, the hand-on to
L10); the page puzzle scripted (cart, limb, catauro breaks from 387px, page shown); shots of the meeting, the batey, the house and the
ride. Not play-tested by hand.

**2026-12-07, his asks** ("you meet them once, then walk a couple of screens and they show up again ... Maceo and Gomez should only
appear once, at the end of the level would be better"; the cañaveral "starts flat"; horses bigger, riders too far back, free horses to
turn like Havana's people):
- Gómez is gone from the road, the house and the ride; Maceo rides out as before, reins in a little before Martí wherever they meet
  (HaltX at most), stands 1.2 s, then wheels round and gallops east at 950 px/s (Rider `Gallop`, `FleeSignal` maceo.rides for the
  line "Maceo vuelve grupas y parte al galope."), out of sight whatever Martí does.
- The batey keeps the camp and the house, no leaders. The ride ends at 16700; Maceo (17000) and Gómez (17220) wait before the rancho,
  the golden horse tied at 18050: the embrace, then on the leaf bed under the rancho's roof he stands for the talk and lies down on
  "dormimos" (Stands, LieDown), then L10.
- The cane wall has its drawn ends (L7's `wall`, now `kit.cane_wall`; L7.json rebuilt byte-identical).
- Horses game-wide: rig `Scale` 1.1 and `Saddle` [6, -124] (was -22: the hip over the croup); riders were drawn 1.2 over a picture
  already baked TALL 1.2, a fifth larger than on foot, now 1.0. Free horses (Animal) turn in 0.6 s through new FRONT and BACK
  pictures (animals.py, BP942-945HORSE*FRONT/BACK), side parts foreshortened by cos and the legs parting before that.
Verified headless: the meeting walking and running, the end from the ride to L10, shots of the horses turning and of L13's riders and
carriages. A hold-Right run from the start stops at the cart against the tendal (a jump is needed there, unchanged). Not play-tested.

**2026-12-07, later** ("the horses that are ridden by men should have a saddle ... the rider is too deep into the horse"; Maceo's
gallop "should be faster than the player can run, but not too much"):
- Every ridden horse wears a criollo saddle, its own picture (animals.py `saddle_cards`, BP1517SADDLE: red blanket under a brown flap,
  seat between cantle and horn, girth) laid on the body at `SaddleAt`, and BP1518STIRRUP on a leather from the saddle's bar. Horseback
  and Havana's mounted riders and caleseros wear it; free horses do not, except the golden horse (rig `Saddled`), whose baked side
  saddle moved to the shared part. Rig `Saddle` (the hip) [6, -150], up from -124: the seat 17 px under the hip sank into the barrel.
- The rider's near boot stands in the stirrup: rider.py and gomez_rider.py write `Foot` (the ball of the near sole) into the rig;
  the pictures rebaked byte-identical. With no boot in it the stirrup hangs.
- Maceo's gallop 500 px/s, was 950. Martí's run is 360 px/s (measured; the 500 in l9.py's notes was old). Chased at a full run
  from his turn, he is out of sight at 7347 as Martí reaches 6200.
Verified headless: shots of Maceo reined in and galloping, Martí's ride, the tied golden horse, L13's riders and volanta. Not play-tested.

Not built from the proposal: the flood and barbacoa puzzle, Maceo's escort riding with him, voices at the talk.

## L10, Baraguá y el Cauto (7 to 12 May): Martí, turquesa, rain 0.85

### History

#### Hato del Medio, from the diary (2026-11-22, written as L11)

- **The Sabana de Bio, in hard rain:** "concha verde, con el monte en torno, y palmeras en él… las sendas negras van por la yerba
  verde, matizada de flor morada y blanca. A la derecha, por lo alto de la sierra espesa, la cresta de pinos. Lluvia recia."
  - The column in the rain, "uno con la yagua a la cabeza".
  - "El alambre del telégrafo se revuelca en la tierra". The Spanish telegraph cut and lying in the mud: something to step over, and the
    institution felled.
  - The mules and oxen at the tail; L5's ox rig can walk here.
- **The loma de la Risueña,** "de suelo rojo y pedregal, combada como un huevo".
- **The camp:** Quintín Bandera's, at Hato del Medio.
  - The stench of slaughtered cattle, the dogs, a drum at the head of the old general's hammock.
  - Quintín Bandera was a veteran of all three wars, black, and a general. Show him as a figure at his hammock, never a caricature.
  - The secret grave of Guillermo Moncada, which Narciso Moncada shows them: a place to stand, not a cutscene.
- **For tone only, not shown:** the court martial of 8 May. The chapter can end on the camp's silence the morning after.

#### Baraguá y el Cauto, from the diary (2026-11-22, written as L12)

- **Baraguá's mangoes:** "son los mangos, aquellos dos troncos con una sola copa, donde Martínez Campos conferenció con Maceo".
  - Two trunks with one crown, where Maceo refused the Zanjón peace in 1878 (the Protesta de Baraguá).
  - Draw it as a landmark you see from far off and walk under. Nothing happens there; the place is the event.
  - In October 1895 the invasion leaves from the same mangoes, so L12 opens where L10 stands.
- **The sudden drop to the Cauto:** "la súbita bajada: '¡Ah, Cauto! —dice Gómez— ¡cuánto tiempo hacía que no te veía!'"
  - The barrancas, "feraces y elevadas", torn in places, the river turbid with the first rains.
  - A `Reveals` zoom over the drop, as L5's roof has.
- **The forest across it:** the diary's longest list of trees. It is this chapter's palette: dagame, guásima, jatía, ateje, cajueirán,
  júcaro, almácigo "de piel de seda", jagua, güira, jigüe, caoba, quiebrahacha, cupey…
- **La Jatía (12 May):** an abandoned cedar house with a zinc corridor, "de cartas y papeles están los suelos llenos". A house of
  papers. If a diary page anywhere hides among others, it is here.
- **Rain:** "Dormimos, apiñados, entre cortinas de lluvia."

**To settle in print:** Hato del Medio's place (Lubián's *La ruta de Martí*, 1938).

### Proposed 2026-12-06

- **Theme:** water and memory. The plains of the old war and the river Gómez greets as a friend; grey-green rain, then the turbid
  brown river, then the clear forest beyond it.
- **The Sabana de Bio:** the green bowl with palms, purple and white flowers, the crest of pines on the sierra to the right, rain
  curtains crossing the far layer, lightning. Telegraph poles march across the middle layer, one span down into the mud hole already
  planned (2200-2760). The column in the rain with yaguas on their heads, mules and oxen at the tail.
- **The loma de la Risueña:** red, stony, "combada como un huevo", a hump of slick red mud.
- **Hato del Medio:** Quintín Bandera's camp: smoke, hides on frames (no gore), dogs, the drum at his hammock. Bandera shown with
  dignity, never a caricature (he needs his own sheet). Narciso Moncada shows Guillermo Moncada's secret grave: a stone under a tree,
  a place to stand. The executions stay out; at most the camp's silence the morning after.
- **Baraguá's mangoes:** two trunks, one crown, seen far off in the backdrop and walked under. No monument in 1895: the obelisk is
  from 1930 and the mangoes round it were replanted then (EcuRed).
- **The drop to the Cauto:** a `Reveals` zoom over torn red-brown barrancas and the wide turbid river; Gómez (`Leader`) at the edge
  says the epigraph. The forest across is the great list of 9 May as a palette: almácigo with peeling red bark, jagua, cupey, caoba.
  It ends at La Jatía, the cedar house with the zinc corridor and the floors full of papers, the rain drumming on the zinc.
- **Mechanisms:** the wire fences ("Hay que echar abajo las cercas de alambre"), a post worked loose by a lever drops the wire; an ox
  cart stuck in the mud freed by L13's plank lever, then a step; the Cauto crossed on horseback (Mount.cs) beside Gómez; the torn banks
  shed clods of wet mud (L6's Rockfall, wet).
- **Hidden page:** in La Jatía, one page among hundreds blowing across the floor, in by an Inside threshold.
- **Characters:** Gómez, Quintín Bandera, Narciso Moncada, the column, mules, oxen, cattle; a calf finding its mother (12 May).
- **Animations:** rain curtains, lightning, the wire writhing (Verlet), the drum, drift on the river, curling almácigo bark.

### Authored 2026-12-08

Fabio: "add terrain before and after the cistern ... the Mangoes of Baraguá ... in the back, in the player plane too. The player will
have to pick up some mangoes at some point to make a furious pig distracted. Use also the beats planned for this level."
`tools/levels/l10.py` writes L10.json whole (it is no longer a placeholder in `chapters.py`, and `rain_holes.into_l10` is gone), on
two deep ground plans (L10_sabana 0-4800, L10_cauto 6400-25600, BP1530-BP1574). Played as Martí, rain 0.85, END 25600, hands on to L11.
- **0-4800 the Sabana de Bio:** palms, telegraph poles marching across, oxen; the diary's "Lluvia recia" and "concha verde" lines.
  Its own backdrop, folder 0020 (`backdrop_l10.py`, built on L9's): the sierra in the rain with pines along its crest, the green bowl
  and its royal palms, the monte.
- **4800-6400 the mud hole**, the cistern beat untouched, moved east whole (`rainholes.MUD_DX` 3200; floor 5600-6160, ramp from 4900).
  Its plane is now deep at both ends, so it meets the deep ground beside it; the sabana's tread is trodden into the lip's pale mud over
  its last 600 px each side.
- **8000-11200 the loma de la Risueña:** a red hump, and down its east side sitting in the slick mud (a `Chute`, 9900-10900).
- **11200-16000 Hato del Medio:** Quintín Bandera's camp (fogones, hides on frames, seated men, the rancho with the drum, horses), then
  Narciso Moncada's caption at Guillermo Moncada's hidden grave under a ceiba (BP1525GRAVE). Bandera has no sheet yet; he is not shown.
- **16000-20800 Baraguá:** a grove of mangoes behind and on the line (BP1520MANGO, BP1521MANGOB, fruit hanging from the crowns), *los
  mangos* themselves, two trunks with one crown, the line running between the trunks (BP1519BARAGUA, with the diary's caption), and
  fallen mangoes to take up (pickups `mango`, `Renews`; item Spent, Most 3, Hand `mango`). Then a sitio with a bohío and a boar tied to
  a stake (BP1524STAKE) under a mango, rope 280 px.
- **The furious boar** (`Pig.cs`, rewritten as a cut-out rig, BP1916JABALI*, art in `tools/ballpen/beasts.py`): wary as he comes inside
  its rope's reach, it charges and butts (15 damage, knockback) and its body blocks him, so a run at it does not get by. A mango thrown
  into its reach takes it: it trots to the fruit, eats it (5 s) and roots where it lay (3 s), and he walks by. Or a well-timed jump
  over it as it comes: it only butts what is before its head, overruns him when he gets behind it and takes 0.5 s to turn.
- **20800-25600 the drop to the Cauto:** Gómez (`Leader`) at the edge, "La súbita bajada." and the epigraph; the torn red barranca
  down to the turbid river, waded (`Wade`); he lies down on the yaguas at its foot (a press), "Dormimos, apiñados, entre cortinas de lluvia.", the chapter ends.
Verified headless: the start, the Risueña chute, the camp captions and Street, the grave signal, the Baraguá caption, the three mangoes
taken, the boar blocking and butting a held run until he falls, a mango thrown from 18995 landing at 19736 in its reach (it goes for it,
eats, and he runs by untouched), jumps timed at 0.95 and 1.00 s from 18950 clearing it, the drop and the hand-on to L11; shots of the
eating boar, the edge, the barranca, the river and the hole's joins. Not play-tested.

**Second pass, 2026-12-08 (Fabio's asks after his first look):**
- **The telegraph line is right for the date.** The diary, 7 May, on the Sabana de Bio: "El alambre del telégrafo se revuelca en la
  tierra." Four poles now, each its own drawing (BP1575-BP1578: a plain one with a braced arm; one leaning east, spliced low, two of
  its four glasses bare; an older thin one with no arm, the glasses on bent brackets; a tall one with its arm sagged and a stay wire to
  a stake), at depth 0.93 in a varied order, the wire strung pin to pin as cards between them (BP1583 on, sagging), and the cut wire
  falling to the grass in loops at the hole.
- **The red rock at 11440 and the red over the camp** were BP272REDSTONE, an old L1 piece misused as a stone and a backing. Gone: the
  Risueña's stones are drawn for it (BP1579-BP1582, red mud with copper stones sunk 14 in it).
- **Quintín Bandera's camp redone to read:** two fogones with three men each seated on cajones facing the fire, the rancho with the
  hammock and the drum at its head (a caption says so, `camp.drum`), the rifles stacked, hides stood on the plane behind his line,
  only two passers-by. Nothing draws in front of the men.
- **The tread past the hole** blends without bands: each piece's paper runs into the next one's over its last 600 px, the near-hole
  tread goes pale into the lip's papel, and the camp's tread starts where the red one falls.
- **No alpha under the ground when the view sinks:** every piece within two widths of the hole, and past the Cauto's edge, has
  `Bottom` 1500.
- **The rope (all ropes, `RopeObject`):** the lean is a push along the swing (600 px/s², `Pump` overrides) that his weight goes into
  over 0.4 s, so one tap is a nudge (about 45 px/s) and a rhythm builds the swing; the speed along it is capped at 860 px/s. Traced:
  L10's wire climbed and pumped, a leap near the east end lands on the rim (3 of 12 timings); L3's two lianas rope to rope and the long
  liana onto the cascada's shelf (4 of 4 timings).
- **Mangoes in the backdrop:** low wide crowns with fruit, in 0020's Layer1 (the sabana) and Layer2 (the monte bands).
- **The boar redrawn:** a criollo boar, wedge-shaped, dark brown going black, bristled along the spine, drawn at density 3; its rope
  ties on behind its neck.

**Third pass, 2026-12-08: the road to Baraguá** (Fabio: "Like in 30 seconds you go from the loma la Risueña to Quintin Banderas Camp
and to Baragua ... he should start in what will be the camp, and then after a good walk, reach Baragua, unless you know by fact that
the loma, the camp and the mangoes were really that close"; and more mango trees in the background near where they appear):
- **The diary's days:** the Risueña and Hato del Medio are both 7 May (the march comes down the loma onto the camp's sabana), the 8th is
  the camp's day, and on the 9th they march from the camp past Baraguá's mangoes to the Cauto. So the camp and the mangoes are a day's
  march apart; the loma and the camp are the same day's walk.
- **New x (END 25600 to 33600):** the sabana, the hole and the Risueña unchanged (0-11200); 11200-12800 the plain at the loma's foot
  (palms, a guásima, flowers); the camp 12800-17600 (was 11200, +1600, nothing in it changed but its x); **17600-24000 the road of
  9 May**, a day's march: the hato's potrero with two oxen, palms and lone trees (majagua, yagruma, guásima) standing apart, a long
  rise to y 480 at 21400 and down its far side, the caption "9 de mayo. De Hato del Medio, hacia el Cauto."; Baraguá 24000-28800
  and the Cauto 28800-33600 (+8000, unchanged within). At a walk (169 px/s) the camp to the mangoes is about 66 s, the road alone 38 s.
- **Mangoes in the background:** a backdrop layer of its own, `LayerMangoes` (rate 0.5, between Layer1 and Layer2, groves in twos and
  threes over the monte, `backdrop_l10.py` `mangoes()`), shown from the road's crest (20600) and gone over the barranca (31200), so
  they come up far off as he walks to them. Behind his line, 7 far mangoes (depth 0.68-0.72, scale
  0.36-0.42) from 22200 on, about 700 apart; at 0.5-0.7 scale they walled the grove off and were cut.
- **The ground:** L10_cauto keeps its 12 pieces (6400-25600, BP1539-1574, CTC on redrawn); the ground past 25600 is a third plan,
  L10_baragua (BP1590-BP1604, stems BG), numbered after the wires. The camp's bare tread now starts at the camp, the foot is green.
- **The fruit redrawn** (Fabio: "make them hang vertically, you have that looking like american football ball, they usually hang from
  the tree 45 degrees counter clockwise"): `baragua.py` draws a mango's own shape, a broad round shoulder at the stalk, the back fuller
  than the belly, narrowing to a small beak; hanging from the shoulder, its long axis 45 degrees (`HANG`, give or take 10)
  counter-clockwise from straight down, the tip out to the lower right. Ripe ones redden on the back near the shoulder, a cheek with
  no contour inside the fruit's edge (a contoured oval read as an eye, a cap as an acorn). Fallen ones and the pickup lie on the
  belly. BP1519-1522 rebuilt; 0020's Layer1, Layer2 and LayerMangoes hang their small fruit the same way.
Verified headless: a held run from 11000 on the ground all the way to the crest, every caption in order (camp, drum, grave, road,
mangos), the three mangoes taken, the boar butting a held run at its new stake (27500), the drop, the banks, the end and the hand-on
to L11. Not play-tested.

**Fourth pass, 2026-12-08: the plane in relief, fruit through the crowns** (Fabio: "the mangoes should exist also a bit to the center of
the tree's foliage, not only on the bottom line"; "We have always done a stripe of terrain ... at the end it is a stripe ... with a hard
line on top. Let's make it look like a 3d thing and feel with depth, with a super irregular shape, like they do it in Trine 2"):
- **Fruit:** `baragua.py` `inner()` hangs fruit through the crown's middle in ones, twos and threes from under the inner lumps, most
  tucked under leaves, on its own random stream so the fruit under the edge stayed where it was: 15 more on BP1520, 11 on BP1521,
  26 on BP1519. The backdrop's far mangoes are unchanged.
- **The plane:** `tools/ballpen/relief.py`, turned on by a plan's `Relief` (`l10.py` `RELIEF`); no other chapter changes. The far
  edge is mounds (up to 68 over the plane's far edge, 13 typical, never more than 4 under it) and tussocks of grass crowding along it; the near rim
  swells forward, lobes and recedes (-24 to +101 from the plane's near edge, 21 typical), and under it the earth's own face is dark under
  the overhang, its grain running down, roots and stones in it, blades hanging over. Across the face, stacked on the tread (cards
  `_1` to `_4`): the column's mud churned along his line in a ragged run that pinches out (`trodden()`, paper by stretch in
  `path_paper()`), puddles mostly in it, stones, and tussocks smaller toward the back; tussocks on the rim in the lip card, over him.
  Every edge is a function of world x, so pieces meet with no seam. Calm at the mud hole (edges and mud 0, so its picture meets the
  plain plane) and at the camp (edges 0.15: the hides, the men and the horses stand at the far edge).
- Collision untouched: the 21 ground lines in L10.json are identical; only the treads' card tops moved. Shot at 3000, 4650, 6550,
  9000, 13000, 20000, 24600, 26200, 27400. Not play-tested.
- 2026-12-10 (Fabio: "hard-lined textures and rectangles of texture change" each side of the mud hole): the hole now takes the
  plan's ground (`rainholes.plan_ground('L10_sabana')`): its rim tread is drawn as a relief tread (the plan's TreadOp, light far
  line, `Joins` x), its front and under cards in umber with the bank face (`bank` op, `Joins` x) instead of plain ocre, tussocks on its
  rim and lip (RIMGRASS, FRONTGRASS), and the east rim's ochre mud as small blots in clusters instead of long slabs and clamped bars.
  Second round the same day: the ramp and the rims no longer on papel but on the trodden mud (`rainholes.plane_mud`, umber with olive and
  brown, drawn per world x), and the sabana's tread on both sides eases into that same mud over 600 px (l10.py `tread_paper`) instead of
  into papel; the hand's swirl goes level at a joined side (motifs.swirl), so the hatching does not turn at the join.
  Collision and L10.json unchanged; the sand hole in L3 untouched. Not play-tested.

Not built from the plan: the crossing on horseback, the forest of the great list and La Jatía (10 to 12 May) with its hidden page;
Quintín Bandera's sheet; purple and white flowers (the flower props are red); the column with yaguas; the wire fences; the ox cart in
the mud; clods shed by the banks; the calf.

## L11, Dos Ríos (13 to 18 May): Martí, rojo

### How it ends (decided 2026-11-22, accepted 2026-12-06, his word again 2026-12-10)

Martí's death is not in the game, not shown and not told. The diary gives a way that needs none: **it stops.** The chapter is the camp by
the Contramaestre, 13 to 17 May, the diary's last days, and on the 18th Martí writing to Manuel Mercado, the letter left unfinished. Its line
(Wikisource, "Campamento de Dos Ríos, 18 de mayo de 1895"): "ya estoy todos los días en peligro de dar mi vida por mi país, y por mi
deber". Then straight to the next card, "noviembre de 1895", played as Maceo (L12): the gap in the dates and the change of player say the
rest. Martí does not come back; Gómez and Maceo meet at L12's end, and Gómez plays L13 and L14.
- **Not taken:** the blank diary page held between the letter and the next card (his suggestion 2, 2026-12-06); a Gómez chapter on 19 May
  searching the river bank (still his death, through another man's grief).
- **The 19th** stays out of the game: what is known of it is in DIARIO.md from Wikipedia only; check it in Gómez's diary before any text
  names it.

### Proposed 2026-12-06

- **Theme:** "la seda del agua". The gentlest chapter, domestic and slow, no danger; the red ink the only hint.
- **Backdrop:** the confluence itself, the thin clear Contramaestre into the wide brown Cauto, two waters meeting in a broad bend; far, the
  blue Sierra Maestra; potreros, cattle, palms; Bellito's old camp, "arboleda oscura, y una gran ceiba". The days 13 to 17 pass in light
  and rain, without fades.
- **Stretches:** the bend and the ceiba; the Pacheco ranchos (hammocks, the Andalusian wife at the pilón, the children, the cheese;
  sources differ on Rafael or José Rosalío Pacheco, keep names light until checked); the swim, a slow current that carries him and cannot
  hurt him; the balseros who cannot float their timber; the 17th (Gómez rides out with 40 horse; Rosalío "con el fango a la rodilla"; Rosa
  Moreno's "tú ve"; Valentín's jarro and the last line); the 18th, the letter.
- **Puzzle:** free the balseros' logs: they float and carry him to the far bank. A helping puzzle, not a fight.
- **Hidden page:** in the ceiba's hollow.
- **Characters:** Gómez and the riders, Rosalío, his wife and children, Valentín, Rosa Moreno and her son, Marcos the Dominican ("¡Hasta
  sus huellas!"), Casiano Leyva in the rain, the balseros.
- **Animations:** the two waters meeting, hammocks swaying, the pilón's beat, the pen writing, the horsemen going east.

### Drawn from scratch 2026-12-10, `tools/levels/l11.py`

Fabio: "author the Dos Rios level, use the notes we have"; "currently there is a pit right at the beginning of L11 that should not be
there. Draw the level from scratch. ... we will not touch Martí's death at all." The placeholder (L1's river road 10400-15200, with the
pit) is gone, and `chapters.py` builds no chapter now. `py tools/levels/l11.py` writes `L11.json` whole and the ground plan
`art/ballpen/plans/L11_dosrios.json`: 15 pieces in relief (as L10's), `BP1790`-`BP1834`, 24000 wide, earthworks on (the far bank's
collision stays sheer). Played as Martí, card ink rojo, card date "13 al 18 de mayo de 1895" (was 13 al 17: the 18th is played). The days
pass by `Moods` with no fade: the 13th dry, the grove darker, the 14th in the chapter's rain (0.6), the 15th in the sun, the 16th and 17th
in the rain again, the 18th quiet and grey. Each day's date goes to the log (Narration); the diary's lines are written into the world.

| x | Stretch | What is there |
|---|---|---|
| 0-3400 | 13 May, the potreros | Palms, two oxen grazing, flowers; a rise to a crest at 2700, and from it the Boca de Dos Ríos far below (`BP1786CONFLUENCE`, a depth prop at 0.74, the camera drawn back over it): "Se encuentran los dos ríos: el Contramaestre entra allí al Cauto." |
| 3400-6600 | Bellito's old camp | "Arboleda oscura, y una gran ceiba.": forest trunks dark behind, an old ceiba deep in them, the mood darker. On his line the great ceiba (`BP1780CEIBAHUECA`) with a hollow 370 up its trunk; a dead limb (`BP1781TOCON`, pushable) lies at 4300; rolled east it stops against the root at the ceiba's foot, and from it he catches the hollow's lip. The page `carino` is in the hollow |
| 6600-8800 | 14 May, in the rain | "¿Hasta qué punto será útil a mi país mi desistimiento?" Palms, a guásima |
| 8800-11200 | The balseros at the Contramaestre | Their timber stacked on the bank (`BP1783MADERA`), three men by it, their raft (`BP1782BALSA`) on the bank: "Los balseros no pueden echar a andar su madera." (a thought). L1's Yaque crossing point for point, moved 800 east and 106 up: pushed down, the raft floats, the current lays it against the far cut bank, and it is ridden or walked over; the channel carries a swimmer back to the shallows |
| 11200-14400 | 15 May, the bath | In the sun: a pool of the Contramaestre (12230-13290), clear and slow, its banks gentle, swum across: "El baño en el Contramaestre: la caricia del agua que corre: la seda del agua." |
| 14400-20600 | 16 and 17 May, Rosalío Pacheco's house | The house of boards with its portal, the pilón by it (`BP1784PILON`), two ranchos with their hammocks, the fire and three men on cajones, two horses. On the 17th Gómez waits in the saddle at 18500 and rides out east as Martí comes up ("El General sale con cuarenta caballos, tras el convoy de Bayamo. Yo me quedo a escribir.", to the log; `Rider`, gone once out of sight); Rosalío with the mud to his knees (19300), Rosa Moreno and her son (19900) |
| 20600-22600 | The 18th, the letter | His rancho; Valentín by it, and the diary's last line as he comes up. The low table (`BP1785MESITA`) on his line at 21700, a cajón by it: at the table A (prompt "Escribir"/"Write") sits him down and the letter is written into the world line by line: "Campamento de Dos Ríos, 18 de mayo de 1895.", "Mi hermano queridísimo:", "ya estoy todos los días en peligro de dar mi vida por mi país, y por mi deber", "Hay efectos de tan delicada honestidad" (no stop: where the transcription leaves it). The fade, then L12's card |
| 22600-24000 | The Contramaestre, risen | Turbid; its shallows waded, its channel too deep, which carries him back: the chapter's east end |

- **New art,** `tools/ballpen/dosrios.py` (BP1780-BP1786): the hollow ceiba (bark on gris, the hollow on umber, a thin May crown), the dead
  limb (bark on snag, its broken and sawn ends on beige, moss), the raft of three cedar trunks lashed with bejuco (the size of L1's
  `BP023LOG`, so it floats the same), the timber pile (round sawn ends, never squared boxes), the pilón with its mano, the low table with
  the letter, the inkwell, the pen and Valentín's jarro with fig leaves, and the confluence (the far monte and palms, the torn barranca,
  the turbid Cauto, the near potrero, the clear Contramaestre coming in from the right between its banks, groves closing both ends).
- **The backdrop,** folder `0022` by `tools/ballpen/backdrop_l11.py` (on L10's, without the mangoes): a May sky with cloud, the Sierra
  Maestra in two ranges, blue far off; the potreros with royal palms and lone trees; the monte along the rivers.
- **Reused:** Gómez's `Rider` and its line (from the placeholder), the Pacheco house (`BP382BOHIOPORTALB`), the ranchos with their hammocks
  (`BP339RANCHO`), the fogón and cajones of L10's camp, the forest trunks and the old ceiba, palms, horses and oxen; the people are the
  Street rigs (`BP1081WORKER`, the mambises, `BP1090WIDOW` for Rosa Moreno).
- **Also:** `Strings.Verb` "write"; the page `carino` in `Items.json` ("El cubano quiere cariño, y no despotismo.", 16 May); English for
  every new line in `English.json`.
- **Verified 2026-12-10, headless:** walked from the start over the crest with no fall (the placeholder's pit is gone); the limb pushed to the
  root stops there, and from it he catches the hollow's lip and takes the page; from the root or the ground alone he cannot (about 30 px
  short). The raft pushed down into the Contramaestre floats and comes to rest across the channel against the far bank (9708); he
  jumps onto it from the shallows, walks it, and jumps up the far bank. At the table A sits him down, the four lines of the letter are
  written, the last without a stop, then the fade and `L11 -> L12`. Shots at every stretch, the grove in L1's forest trunks and the
  river's banks redrawn as earth (earthworks) among them. Not play-tested by Fabio.
- **Not built from the proposal:** the pilón's beat and Rosalío's wife (no rural woman's rig yet, and no children until drawn as
  children), Casiano Leyva riding up in the rain, the balseros' pole as a lever (the raft is pushed), the hammocks swaying, the two waters
  moving, the pen moving on the table.
- ***Verify* in the CEM 2014 text:** the composed lines ("Rosalío, con el fango a la rodilla: ...", "Rosa Moreno, a su hijo: ...", "Los
  balseros no pueden echar a andar su madera.") and the letter's opening "Mi hermano queridísimo:".

### Where else it is named

`tools/levels/l11.py`, `tools/ballpen/dosrios.py`, `tools/ballpen/backdrop_l11.py`, `GameLevel.L11` in `Models/Models.cs`, mark 11 in
`Content/Chapters.json`, `LevelMap.txt` row 11, `DIARIO.md` 13 to 18 May.

## L12, La Trocha de Júcaro a Morón (29 and 30 November 1895): Maceo

Gathered here on 2026-12-08 (his ask: "find all references related to trocha ... reorganize"). Every note this file had on La Trocha is
below, moved whole under the date it was written (the pointers left elsewhere went on 2026-12-10). Read the older parts through the renumbering:
it was L14 and played by Gómez until 2026-12-04.

**Where it sits in the road.** Martí's road stops at Dos Ríos (L11, ending on the unfinished Mercado letter, accepted 2026-12-06); the
next card is "noviembre de 1895", played as Maceo. L12 is the second meeting of the leaders and the last change of player but one: it ends
when Maceo comes into Gómez's camp, and Gómez plays L13 and L14. Maceo plays L8 and L12, one chapter on each side of Martí's death.

### The decision, 2026-12-04 (from "The road at fourteen chapters")

- **La Trocha is played as Maceo,** the second meeting: the night crossing between the forts, ending when he rides into Gómez's camp
  and the two meet as themselves (Lázaro López, dates *Verify*). Maceo gets a chapter on each side of Martí's death; his own death stays
  off screen as Martí's does. The meeting needs a leader standing in the world from his own sheet, which the engine does not have yet:
  the placeholder plays as Maceo and ends on the card's ground; the meeting is built when the chapter is authored.

### History and the first idea, 2026-11-22 (written as L14, played by Gómez)

- **History:**
  - The invasion leaves Mangos de Baraguá on 22 October 1895.
  - Maceo's eastern column crosses the Trocha de Júcaro a Morón on 29 or 30 November (sources differ) and joins Gómez at Lázaro López.
  - One source has Gómez himself crossing it earlier, on 30 October. *Verify* both before the card is final.
- **The trocha is the boss, an institution, as the rules ask:** a fortified line across the island, coast to coast. Forts and
  blockhouses at intervals, a railway, cleared ground, wire.
  - The crossing at night between two forts: a stealth chapter in L5's searchlight language.
  - The garita stands in for the forts now.
- **Tone:** the column passes "sin una baja" in one account. A crossing, not a battle.

### Proposed 2026-12-06: the beats (from "Proposed 2026-12-06: the four placeholders")

- **Theme:** the line across the island, the institution as boss: faceless lanterns in a Limbo/Inside night, a crossing "sin una
  baja", not a battle; dawn and Gómez at its end.
- **History that changes the art:** in November 1895 the line was still mostly the 1870s trocha. The masonry towers of two storeys,
  telephones, gas lamps along the railway (a gas plant at Júcaro) and the 68 blockhouses are Weyler's rebuild of 1896 and 1897. So:
  older, cruder forts (the first were roofed in thatch, EcuRed), the railway, a cleared strip, ditches. **Searchlights would be
  anachronistic:** light comes from fort lanterns and a patrol train's headlamp.
- **Backdrop:** the flat plain north of Ciego de Ávila under the moon, fort lanterns receding to the horizon both ways (coast to
  coast); telegraph poles along the rail, the forts' silhouettes; near, the cleared strip, stumps, felled trunks left lying.
- **Stretches:** the monte at night with the column, the práctico and the vanguard of about 100 zapadores opening a way (Maceo cuts
  with them; OnCuba); the cleared strip, sentries' "¡Alerta!" passed fort to fort, cross when the call moves away, a thrown stone draws
  a lantern off; the ditch and the rail, a patrol train's headlamp sweeping, hide in the zanja, push felled trunks across it as a bridge
  for the horses; the far side, grey dawn on the savanna, the ride into Lázaro López, Gómez from his sheet and the Embrace. Sources:
  crossed the 29th at Santo Tomás, north of Ciego de Ávila (Guerrillero), met Gómez the 30th (Wikipedia).
- **Characters:** Maceo on foot and mounted, the práctico, zapadores, mambí riders, the Spanish only as lanterns and voices, Gómez.
- **Animations:** lanterns swaying, the train's light and smoke, horses' breath, the column filing past.

### Still open, to settle in print

- **The dates and the place:** the crossing on the 29th at Santo Tomás, north of Ciego de Ávila (Guerrillero), the meeting with Gómez on the
  30th at Lázaro López (Wikipedia); one source has Gómez crossing it himself on 30 October. *Verify* before the card names a day.
- **The trocha's state in November 1895:** Quintas's *La trocha por dentro* (2018) would settle it (forts, towers, wire, the railway's
  patrols); the art follows the 1870s line until then.
- **The map's mark:** midway between Júcaro and Morón (`Chapters.json`, Lon -78.750, Lat 21.850), as "The map's positions" has it.

Sources for this chapter: [EcuRed, Trocha Militar](https://www.ecured.cu/Trocha_Militar_de_J%C3%BAcaro_a_Mor%C3%B3n),
[Guerrillero, Los cruces de la trocha](https://guerrillero.cu/los-cruces-de-la-trocha-victoria-definitiva-mambisa),
[OnCuba, El ferrocarril militar](https://oncubanews.com/cuba/sociedad-cuba/historia/el-ferrocarril-militar-de-jucaro-a-moron),
[OnCuba, the crossing](https://oncubanews.com/?p=566812),
[Wikipedia, Invasion from East to West](https://en.wikipedia.org/wiki/Invasion_from_East_to_West_in_Cuba),
[Wikipedia, Trocha from Júcaro to Morón](https://en.wikipedia.org/wiki/Trocha_from_J%C3%BAcaro_to_Mor%C3%B3n).

### Authored 2026-12-08, `tools/levels/l12.py` (not play-tested by Fabio)

The 2026-12-06 beats, drawn after his references in `game refs/Cuba refs/trocha` (the blockhouse photographs, the Fuerte Central and
ingenio Quesada engravings, Cabanellas's paradero, the heliograph tower). 14 pieces, END 22400, as Maceo with revolver and machete,
card ink rojo; night in the sky (backdrop `0021`, `tools/ballpen/backdrop_l12.py`) until a grey dawn from 13000 (`LayerDawn`).

- **0-4400 the monte:** the column waiting and the vanguard as mambí Street rigs; two walls of marabú across the path (1500, 3300)
  that the machete opens (OnUse, as L14's bamboo).
- **4400-5600 the monte's edge:** the view draws back (Reveals, Above 860) over the strip; the forts' lamps along the horizon.
- **5600-10400 the cleared strip:** the blockhouse (`BP1605`) and the Fuerte Central's stockade, barracks and octagonal blockhouse
  (`BP1606`-`BP1608`), the heliograph tower far behind. Each fort's sentry sweeps a linterna sorda slowly near its fort (new `Lantern`
  creature, Pace 70, a soft beam): decorative, it sees no one (no `WakeSignal`). Felled trunks and stumps lie on his line and he walks
  past them. The calls "¡Centinela, alerta!" / "¡Alerta está!" once each as the sweeps turn.
- **10400-12400 the zanja and the railway:** the military railway on its low bank behind the plane (depth 0.94), out from behind the
  Fuerte Central's stockade, running along it (`BP1615RAILWAY`, two tiles) and curving away north to the horizon (`BP1616RAILCURVE`),
  telegraph poles beside it growing smaller as they go. The ditch (11000-11150, 60 deep) at the foot of the embankment (320 over the
  near ground, out of any jump's reach); the felled trunk (`BP1617`, 100 tall) pushed off the lip falls into the ditch and is the one
  step up. The stone trinchera past the embankment.
- **12400-19600:** the column crossing, the golden horse (Mount) carrying him across the savanna at dawn.
- **19600-22400 Lázaro López:** Gómez's camp (fires, men on cajones, horses), Gómez from his sheet, the Embrace, "Desde aquí, la
  invasión sigue hacia el occidente." as he mounts a bay at the camp's east end (a press) and rides on, then L13.

**Changed 2026-12-09 (Fabio):** "the train is terrible. Please remove that immediately. Make the train tracks go parallel to the
player's plane for a bit in the background, and then make it turn north with a curve ... and disappear in the horizon. The watcher
lights beat is too repetitive, we already have that in the Ingenio. I like how you drew the watch towers, but make the light beam be
decorative for now. Not too agressive. I dont ever want to have a beat that resets the player to a previous position." So: the
`Train` creature and its drawings (engine, smoke) are deleted; the railway is redrawn behind the plane as above; the lanterns only
sweep; the crouch covers, the stones and every put-back are gone. The strip has no beat for now.

Verified headless 2026-12-09: both machete cuts; running jumps from the lip and jumps from the ditch floor fall about 30 px short of
the crest; with the trunk in the ditch he catches the ledge and pulls up; the ride, the embrace and the hand-off to L13. After the
change: a held walk from 5400 crosses the strip to the ditch with no sighting and no put-back, each call once; the railway shot from
10000 and 10620 runs along and turns north to the horizon. Not walked whole in one run.

**Changed 2026-12-09, second pass (Fabio, on a frame of the ditch):** the box the trunk is pushed into "is a total square ... This
looks like playing on a carton box world"; the trunk "has spots below, it doesn't spin, it is rounded on one side but shaped as a tooth
paste container on the other"; the tracks turning to the horizon "with nothing else around it ... seem like floating in the void"; the
backgrounds look "like looking at the sea". So, with the beat and every collision line as they were:
- **Earthworks in the tool** (`tools/ballpen/relief.py`, `earthworks()`): any plan in relief now draws each step of its walk line as
  earth, never a box: the face battered out over the low side (the crest stays where he stands and catches the ledge), gullied,
  bulging where it slumps, the toe filled, the lip worn round; other sharp turns worn round too; the face's own grain and shade on the
  tread (`Faces`), no mud or puddles up it. The ditch is a U now. L12's calm over the ditch lets the far edge go ragged (Edges 0.6), and
  the earth fades umber to brown through the ditch's spoil (`EarthStops`) instead of changing at a seam.
- **The ditch going away** (`BP1614DITCHFAR`) is traced from the tread's own far edge and fits the notch: its floor narrowing away,
  water along it, the west wall lit, the embankment's flank in shade.
- **The trunk** (`BP1617LOG`) is a cylinder lying into the depth (straight into it since the fourth pass, its bark turning with it), its far end round; its sawn end is `BP1618LOGEND`, the pushable's
  `Wheel`, so it turns as it rolls; no spots under it, no `Drags`.
- **The railway** ends in the monte, no longer at the horizon: its tiles (250 high now) carry the savanna behind the line and the monte
  along their top, the curve going north into the trees, royal palms over them.
- **The backdrop 0021**: the plain is the monte along the skyline in dark crowns, groves, royal palms in clumps, the savanna's grass and
  marabú in front, after his photographs; the far land lumpy with crowns and the Loma de Cunagua over it toward Morón.

**Changed 2026-12-09, third pass (Fabio, on a frame by the ditch):** the railway's land ended past the curve in a cut slant, the haze
showing behind it; "it should extend more ... more connected to the player plane and the farther backgrounds". Its savanna and monte now
go on east with no track (`BP1620RAILFIELD` x2, then `BP1621RAILFIELDEND` sinking into the plane's far edge in low swells past the
embankment, `trocha.py` `plain_field()`), laid by `rails()` in `l12.py` W / depth apart so they meet; the field's outline runs off every
tile so no line shows where two meet (the railway tiles rebuilt the same way); the curve no longer falls away at its east edge.
Offered, not built: a log revetment on the ditch's far wall (logs laid into the depth, their sawn ends stacked up the face like the
trunk's); shown him as a mock over a frame, awaiting his word.

Verified headless 2026-12-09 after it: the trunk pushed from 10600 rolls off the lip into the ditch, its end turning; from it he
catches the ledge at 11154,240 and pulls up. The collision is unchanged, so the earlier proof that no jump reaches the crest without
the trunk stands.

**Changed 2026-12-09, fourth pass (Fabio, on a frame of the trunk with two arrows):** the trunk's axis ran up-left while the ditch runs
straight into the depth; they "should be parallel". And "the log only spin on the round side ... The surface of the stem stays still".
So `BP1617LOG` now lies straight into the depth, its body going up the picture from the sawn end (160x224, the sawn end's box where it
was in the world), with no mark of its own but strokes going round it; its bark is `BP1622LOGBARK`, 48 frames of one turn (fissures,
two knots, the lopped limb's stub) that the pushable's new `Bark` field draws over the body, the frame for the angle its `Wheel` has
turned, so the marks run over the top as he pushes. Verified headless after it: pushed from 10600 it tips into the ditch and lies along
it; from it he catches the ledge at 11154,240 and pulls up.

**Changed 2026-12-09, fifth pass (Fabio, at 10600):** "only the darker bolder lines of the trunk texture spins, there is a gray fill
texture with thinner lines that dont spin", "Do we have the concept of applying a texture to a 3d object"; the trunk lay "too to the
north"; and "right after where the train track turns, there is a hard line of shadow versus no shadow ... No texture should connect to
other like that". So:
- **The trunk is a textured mesh.** `RolledSkin.cs` lays an unwrapped skin (`BP1622LOGBARK`, 512x256: once round the trunk across,
  end to end down, worked flat) on the visible half of a tapering cylinder, its texture sliding round by the `Wheel`'s angle, shaded
  by vertex light that stays with the upper left; drawn into a target before the frame's batch (`Level.Skins.cs`) at the frame's
  density. The pushable's `Bark` frames are gone: `Skin` + `SkinAxis` (near x, y, r, far x, y, r in the picture; `SkinRound` for a
  body lying another way). `BP1617LOG` holds only its contour, the one mark that stays still on a rolling trunk. Any round body can
  take a `Skin`.
- **Its box is the trunk's middle**, so the near end lies on the near half of the plane and his line runs across its middle; the box
  is where it was in the world (top 460), so the climb is unchanged. Re-proven from 10450 with the fourth pass's script: he pulls up
  onto the embankment at 11147,86.
- **The railway's land joins without a line.** Each tile's field was a `form` shaded on its own, light at its west edge and dark at
  its east, so every join stepped dark to light. Its cards now say `Joins: "x"`, which the pen honours for every shape cut by those
  sides (`form_tone`: no shading toward a joined side; hatching comes in from past it). The straight tiles stood 800 apart at depth
  0.94, overlapping 48px; they stand W / depth back from the curve now, the curve where it was. `tools/ballpen/seams.py L12` measures
  every join (before: steps of 8-23 at the railway's joins; after: 1-5, its pictures' own 3-5).
- **The ground's joins too.** seams.py then flagged ten ground and tread joins: each piece drew its treads' paper stops from its
  own stream, so the colour changed at every join (14400's far tread stepped 20.7 against 6.6 inside). Stops are drawn by place now
  (`kit.at`), terrain.py writes `Joins` on every ground and tread, and all fourteen pieces are rebuilt (collision untouched). Six
  joins still flag at up to twice their pictures' floor; at 1:1 they show uneven pen density, no line.

**Changed 2026-12-10 (Fabio, arrows on the strip's stump and felled trunk: "What are these supposed to be?"):** both were too plain, a
flat grey stump (BP336STUMPB, borrowed from L1) and a grooved tube whose ribbed socket end read as a cut pipe. `trocha.py` draws them in
full now: `felled()` (BP1613FELLED, 330x112) with the butt chopped to a faceted point, the crown end broken off in splinters, stubs of
limbs, a strip of bark torn off, a bejuco round it, its shadow; `stump()` (BP1623STUMP, BP1624STUMPB) with a chopped face stepped where
the tree tore, a splinter standing, rings and checks, fissured bark shaded round, roots into the earth (one a ribbed conduit), a sprout.
Each sits on the plane by its own sink (trunk 32, stumps 12). The rule went into the ballpen skill ("Never a plain picture") and
`build.py` (`PLAIN` warnings, `--plain`). The same day L6, L9, L10 and L14 took L12's tread fix (paper stops by `kit.at`) and their
ground was rebuilt; their level files came out unchanged.

**2026-12-10, the telegraph and the abatis** (Fabio: make both puzzles, "Draw them detailed using the ballpen skill and style ...
Make the level larger and place these in some proportional distance to each other an to the other beats ... The player needs to walk
and enjoy the art"). The chapter is 17 pieces now (END 27200, was 22400): 2400 more strip for the telegraph and 2400 more far side for
the tala; everything east of each insertion moved with it. West to east:
- 1500 / 3300 the marabú (unchanged); 6500 the blockhouse and its sweep (5800-7100).
- **The telegraph, 6921-10521** (poles 600 apart, in the dark between the two sweeps): `BP1625TELEPOLE` (weathered round pole, checks
  and knots, tar at the foot, a crossarm going into the depth at the plane's slant so its near end is over his line, iron brace on a
  ribbed socket, two green-glass insulators, the sentry's tin plate, its mound, grass and shadow), `BP1626TELEWIRE` spans pole to
  pole, `BP1627WIREFALLENW`/`BP1628WIREFALLENE` the cut spans hanging from the next poles and lying along the ground in loose coils.
  By the pole at 9321 a felled trunk (`BP1629SEESAWLOG`) lies across a chest-high stump notched by the axe (`BP1684SEESAWSTUMP`), pivot
  9030, 150 over his line, its east end on the ground by the pole. He jumps onto that end, walks up west past the stump, his weight
  tips it (`Lean` 15, so about 60 px past the stump), and its east end comes to rest on the crossarm (`Catch` -29.4 degrees) and stays;
  he walks back up it and the machete cuts the wire (OnUse `trocha.wire.cut`, `After` `trocha.seesaw.caught`). The two spans go, the
  fallen wire shows, "El alambre cae. La torre sigue llamando, y nadie contesta."; the heliograph tower (now 12100) flashes on
  (`Blink`), and past the Fuerte Central "¡Centinela, alerta!" ... "Nadie contesta." The view draws back over the seesaw (a Reveal
  8580-9471, zoom 0.8) so the ground shows while he is up on it. Not a gate: walking under it is fine.
- 10350-11400 the Fuerte Central's stockade, barracks 10650/11350, the octagonal blockhouse 11100 and its sweep (10500-11800); 12100
  the heliograph tower.
- 13400 the ditch (trunk at 13128), embankment to 13910, its foot 14470; railway from 11100.
- 15400 dawn; the column crossing 14900-15900 (two men standing, the loose horses roaming 14900-15500).
- **The tala, 17360-18600** (`trocha_beats.py`): `BP1685ABATIS` felled trees heaped behind his line, crowns out west with every limb cut
  to a point, butts chopped east, each at its own slant, bejucos through, its shadow; `BP1686ABATISNEAR`/`BP1687ABATISNEARB` limbs
  over the near half; across his line at 17960 the biggest trunk lying obliquely at the plane's slant (`BP1688BIGLOG` contour,
  `BP1689BIGLOGEND` chopped end as its `Wheel`, `BP1690BIGLOGBARK` its `Skin`, `SkinRound` for the slant), pinned by two crossed limbs
  staked and lashed with bejuco under marabú (`BP1691PINLIMBS`); a wall no jump goes over until the cut. The ground rises to it and
  falls away east down a slope (8.7 degrees) to a hollow at 18290-18830 (see the second polish below). The machete at the lashing
  (`abatis.cut`): the limbs split, the wall goes, the trunk is let go (`Rolls` 70) and rolls down into the hollow, rocks back off its
  far bank and lies in its bed; 2.5 s on four zapadores come up (`Walks`), at 6 s they haul two crowns aside (`BP1692DRAGCROWN`/`BP1693DRAGCROWNB`,
  moving `Once`, 260 px each way) walking with them, at 12.5 s (`abatis.onward`) they jog on east and are gone once out of sight; at
  18 s `abatis.open`: the three held riders (`WaitsUntil`) canter through east (320 px/s), down through the hollow behind
  the trunk and up, and are gone for good; at 22 s (`abatis.horse`) the golden horse, kept riderless west of them at 16100 (`ComesOn`/`ComesFrom`), is
  led up by a man at its head holding the rein (Street person `Leads`), at a brisk walk, at a trot once he has walked on past
  MountFrom; he mounts as soon as it is by him, walking or standing, and the man jogs on ahead and is gone.
  Polish the same day (the coordinator, from the shots): nobody is drawn over a horse at any moment (stripped every half second, the
  cut to the ride): the column's crossing men west of the tala stand, its loose horses roam 14900-15500, so no walker wanders among
  the held riders; the big trunk's box sits under its chopped near end (`BIG_BOX`), so at the heap he stands beside the end, never in
  it; its far end's line follows the skin's last ring.
  Second polish (the coordinator: the pit read as "a log propped in a crate", a box with a flat orange V behind it): the pit is now a
  hollow of earth crossing the plane (`l12.swale`): a flat bed 140 wide between two worn banks 200 wide each (half cosines), 127 deep
  from the west lip (G+30), the east lip 50 higher (G-20), so the trunk rolling in climbs the far bank only part way and comes back to
  rest in the bed by itself (traced: rests at 18358 or 18410, box middle 18565 or 18617, the bed 18490-18630; where in it depends on the
  frame time). The trunk's box is under its middle (`BIG_BOX`), so lying in the bed its near end is at the plane's near edge, its far
  end behind, and its top about level with the banks; he walks down the west bank, jumps onto it, walks along it and up the east bank.
  The notch the dip makes in the plane's far edge is `BP1694PITFAR` (`trocha_beats.swale_far`): the hollow going on beyond the plane,
  its sections drawn as broken pen strokes across it, closer and shallower going away and drifting east along the plane's slant
  (`PIT_SLANT` 150) the way the trunk lies, the west bank heavier, gullies and stones down it, tussocks along its lips and over the
  ground's edge, on the tread's own `PaperStops`; placed as a `Tread` so the riders going down into the hollow pass in front of it and
  the treads after it lie over it. The camera draws back over the hollow (`Reveal` `Above` 890, zoom 0.72; too shallow for a drop
  reveal) so the trunk is whole in frame. Riders let through by `WaitsUntil` no longer lift their arms to him as they pass (the
  coachman's greeting, `Mind.Cheer`, is skipped for `Through` vehicles). Street `Bridges` removed (nothing uses them).
  Captions: "Una tala cierra el camino: árboles derribados, las ramas aguzadas.", "Las ramas ceden: el tronco rueda cuesta abajo.",
  "Los zapadores apartan la tala.", "Pasan los caballos, sin una baja." (the ditch's caption now ends "La columna cruza la trocha.").
- 20000-24400 the savanna; 24400 Lázaro López, Gómez at 25700, the end at 26300.

Ground is BP1700-BP1750 (plan L12_trocha, N 1700); the old BP1630-BP1671 pieces were removed from the sheet, Content.mgcb and disk
(nothing else used them). Code: `TroughObject` `Catch`/`CatchSignal` (validator knows it publishes), `DepthProp` `Blink`, Street
`Walks`, `WaitsUntil` (let through and gone, no greeting), `Leads` (a man leading a `Mount` by the rein, `Horseback.Hand`), a
walker sent off the street gone once out of sight, `Mount` `ComesOn`/`ComesFrom` with `Horseback.Lead`, a round pushable with a
`Wheel` turning wheel and skin only. Verified headless (bin\Verify): the seesaw solve `--start 9480,392 --script "Left@5-8.2;Space@5.6-5.9;Right@10-11.8;A@12.4-12.7"`
(caught, cut); negatives with `--remember trocha.seesaw.caught`: jumps from the ground at 9255 and running jumps from the resting
trunk at 9060 and 8990 never cut. The tala `--start 17500,362 --script "Right@5-7;A@7.3-7.7;Right@30-34;Space@34-34.3;Right@34.3-56"`:
cut, roll, rest in the pit, zapadores gone, riders through and gone, he climbs over the trunk, the horse led up at 21516 and mounted; the negative: a run with jumps from 17300 never passes 17779.
After the second polish: `--start 17650,400 --script "A@0.4-0.9;Right@1.5-4.8;Right@10.5-19;Space@12.3-12.45;Right@40-46"`: cut, the
wall gone at 17720, the trunk at rest in the bed by 4.5 s, he walks down, jumps onto it at 18501, walks along its top (feet 601) and
up the east bank, the three riders drive on through the hollow and are gone, the horse is led up to him at 19641 and carries him;
the negative: running jumps from 17400 never pass 17657 before the cut. The ditch
re-proven after the shift: from 12850 with the old script he stands on the embankment at 13823; from 13330 with no trunk he never gets
out. `seams.py L12`: five joins flag at about twice their pictures' floor, as before; at 1:1 no line. Not play-tested by Fabio.

### Changed 2026-12-10, later: the plants never a bare hole, three marabús, the guao moved, grass

Fabio: the marabú and the guao "should have a bit more of leaves. They should be seen low like tuck in the ground but showing some
folliage. Then as he approaches they grow up ... there should be some of the plant always, not a empty hole. Put a couple of marabus or
3 or 4 together or close. Let's move the guao to some other levels"; and the grass that moves as he walks in L12, each tuft "more
crowed, less sepparated".
- **Tucked:** `Thicket` no longer waits as bare earth. Each limb has `TuckAngle`/`TuckScale` in the rig (plants.py): the marabú a low
  bush splayed out of its clump (scales 0.36-0.48, angles out to 1.2 rad), the guao a short stem (0.28) with its leaves splayed low as
  a rosette (0.78). Coming up springs from that pose to the old one. The marabú's clump (`BP1766MARABUROOT`) is drawn always, standing
  at 0.6 tucked, with a third card of leafy shoots; the guao keeps the mound under it. Each plant's limbs off the root are turned and
  sized a touch apart by where it stands, so three together are not copies.
- **More leaves:** the marabú limbs carry sprays along the stem between its knees, at each twig's base and two at its tip; a short
  spray gets fewer, smaller pinnae (seven pairs blotted into black at first) and every spray is kept inside its card.
- **Three marabús** at 1500, 1650, 1800 (scales 1.0, 0.9, 1.06), two blows each (`Hits` 2), signals `thicket.marabu.1..3.hurt/.cut`.
  Verified headless: `--start 1100,300`, Right held and A every 1.1 s from 3 s: they come up one by one, 2 blows each, he is through
  to 5200 by 30 s.
- **The guao** left L12 (the 3300 plant and its caption gone) for Gómez's chapters, the machete added to both `Carries`: L6 at 1620 on
  the río Jobo's bank past the ford (caption at 1200, signals `pavano.guao.*`), L7 at 1060 in Arroyo Hondo's monte of thorns
  (`arroyo.guao.*`, no caption; the diary's line about the thorns is already there). Each comes up and is cut in 2 blows, headless.
- **Grass in L12** (`kind: grass`, Rustle.cs) by `l12.py` `GRASS`: 180-1360, 1940-4380, 4420-5500, 14950-17300, 19300-24300 (never
  the cleared strip, the ditch or round the tala's trunk), Far 48, Near 34, Density 13, Height 22-40. Drawing 1.2-1.3 ms on the savanna.
- **Then, same day:** L7's guao moved to 6620 (see L7).
Not play-tested by Fabio.

### Where else it is named

`tools/levels/l12.py` (authored), `tools/ballpen/trocha.py` (its drawings, BP1605-BP1624; BP1618 is the trunk's end and BP1622 its bark since 2026-12-09), `tools/ballpen/trocha_beats.py` (the telegraph and the tala, BP1625-BP1629 and BP1684-BP1693, 2026-12-10) and `backdrop_l12.py`, `tools/levels/chapters.py` (the placeholder until 2026-12-08), `GameLevel.L12` in `Models/Models.cs`, mark 12 in `Content/Chapters.json`,
the card's translation in `Content/English.json`, `LevelMap.txt` row 12, `STEAM.md` section 7 (full chapter or a beat), `PATRIA.md` 3.4a
"The road after the cave".

## L13, La Habana (24 February 1899): Gómez

### History and the idea (2026-11-22, written as L15)

- **History:**
  - The war ends with Spain's defeat in 1898 and the American occupation.
  - Gómez enters Havana on 24 February 1899, the fourth anniversary of the rising, by the Calzada del Cerro, to crowds.
  - EcuRed's chronology has him at Marianao on the 23rd.
- **For the game:** the war Martí started, won without him, entered under another flag.
  - Crowds, not enemies, so combat is off.
  - The ending is elegiac, not triumphant, as the tone rules ask: an old man on a horse in a city he fought thirty years to reach, and
    the one person who would have stood next to him absent.
- **The last image is yours to choose.** One candidate: a portrait of Martí carried in the crowd.

#### Built 2026-12-01: the city moving

Fabio's ask: "let's start drawing, authoring the Havana chapter with Gómez" from his photographs (`E:\DVLPMNT\Rotonda2x4\Temp Images\game refs\Cuba refs\havana`:
the cathedral square, O'Reilly street, the plantain carts under the portales, El Prado, the Tacón market, the bread man, a volanta, the
crowd and carriages before a palace); no puzzles or mechanisms yet; "add movement to the city: carriages and people abundant, unique, and
intelligent enough to interact and be part of the game". Not play-tested by him.

- **The stretches** (`tools/levels/l15.py`, 16000 wide, ends at 15000 on Martí's "Con todos, y para el bien de todos."):
  0-2400 the Calzada del Cerro (quintas behind columns, palms, the earth road); 2400-6000 a street as O'Reilly is; 6000-8800 the portales
  and the market's stalls; 8800-11400 the cathedral's square (the camera draws back to show the front); 11400-16000 the Prado (laurels,
  benches, a palace's portales), the crowd thickest at the end. The camera is drawn back (Reveals, Zoom 0.7, Above 820) along the
  streets so the fronts show whole.
- **The plane** is 210 deep behind his line and 64 in front: the far pavement under the houses (flags, kerb), the road (cobbles,
  `oblique.cobbles`), the near kerb and pavement he walks. Laid far back, a stone is drawn west of its x by the plane's slant (up to
  ~440px), so each piece lays its street from further east.
- **Palette** (his ask the same day): grey light and dark, beige, firebrick, brown, black, green, no ocre (`pen.py`: `stonelight`,
  `stonedark`, `beige`, `firebrick`, `havgreen`); the Cuban flag on the houses and shop fronts, scarce in hands. **The portales and the
  market (6000-8800) keep the first palette** (ocre ground, lime-yellow, turquoise and white fronts, `*FIRST` drawings, no flags on them,
  16% of the men with flags), so he can see both.
- **Art:** `tools/ballpen/havana.py` (BP1100-BP1116, BP1150-BP1155: `casa()` fronts from a spec, the cathedral, stalls, a bench; flags
  on poles and draped over balconies), `havana_people.py` (BP1076-BP1093: ten men and six women on one set of pivots, walking legs as
  THIGH/SHIN, skirts over a FOOT; the flag and the parasol), `havana_vehicles.py` (BP1094-BP1098: wheel, shaft, volanta, coche, carreta),
  `backdrop_l15.py` (folder 0016: sky, El Morro, the roofs), ground BP1117-BP1146.
- **The people** are `Street` creatures (`WorldObjects/Creatures/Street*.cs`), one per stretch, each one mind over its passers-by and
  carriages:
  - Every passer-by is dressed from three figures (one's legs, another's coat, a third's head); uniforms (two mambises, an American
    soldier) come whole and rarely; the bread man and the vendors are placed by hand. Off either end, out of sight, they come round dressed anew.
  - They walk the far pavement, the near side and across the road; keep to their right of who comes the other way; slow behind the
    slower; stop to talk with someone met (hands making points, the other nodding) and sometimes go on together; look at a shop front;
    wait at the kerb when a carriage is coming, then cross.
  - Carriages keep their lane, slow behind each other and pull up for anyone in the road; parked coches wait with the horse at ease. The
    volanta's calesero rides the horse; the carter walks at the mule's head; fares sit inside.
  - **Gómez:** within 420px they know him: most stop and wave (a flag waved with the whole arm), the quieter men touch their hat brims
    and the quieter women a hand to the breast; coachmen and fares lift a hand; the boldest fall in behind him (14 at most), hurrying
    when left behind and milling about waving when he stops; children run along with him, now ahead, now behind; whoever is on his line
    steps aside. A stone knocked down near them makes them stop and look.
  - Those on the near side of his line are drawn after the ground's near lip, over him (`Creature.DrawFront`, a pass in Level.cs).
- **Second pass, same day** (his asks: cut white roofs on the sides, too many flags, extras smarter and more varied, drawn more like
  his beecat and guitar head):
  - The urns and corner posts over every parapet were drawn above the picture's top and cut: `casa()` leaves 34px over the parapet.
    Pole flags that ran off a front's side now fly the way it has room for, or hang over a balcony.
  - Flags: most houses none, some one, a few two (`flags_for`); the palace one; men carrying flags 3%, 6% at the portales.
  - The people redrawn by `havana_people.py`'s pen pass: parts 1.5x the size seen (rig `Density` 1.5), tone in four close passes and
    crossed in the shadows, thinner contours; the eye a ribbed socket under a heavy brow, the neck a ribbed column, the cheek hollowed;
    every figure has a HEADSHOUT, its mouth open on the teeth. Polainas in bands on the mambises, laced canvas leggings on the American,
    a machete at the hip. New: a sailor (BP1156), a young mambí (BP1157), a Sister of Charity in her cornette (BP1158, whole).
  - Each passer-by has a temper (Street.People.cs): glad (wave, shout "viva" in bursts, mouth open on each), curious (points him out,
    the arm straight at him, and those within 170 are told: they go to the kerb, along toward him, and wait facing his way), busy
    (looks up and hurries on), cold, about one man in twenty of the Spanish years (turns his back and walks off). Cheering spreads to
    a few near. When he stands, a bold one comes up and holds out a hand, shaken. A third joins two talking. Women lift their parasols.
- **Open:** shouts in the crowd, the tram, an epigraph; puzzles later.

#### Built 2026-12-02: the end, the near layer, tempos

His asks: the Cerro's front palm slid about whole once the camera drew back; trees floated at the end; the level ran out ("people
floating and the ground disappearing"); an authored end that is the end of the game as released; arms not all at one speed; Havana
drawings in front of his plane, "not too dark, but light colored". Not play-tested by him.

- **History used:** escorted by General Ludlow and a troop of the 7th US Cavalry, he passed the Parque Central and came to the palace at
  about half past two, reviewed the procession from a balcony, the Prado lined with the patriotic clubs (US press, 25 February to 2 March
  1899). The American flag flew over the palace from 1 January 1899. He lodged at the Quinta de los Molinos.
- **The end** (`l15.py`, art `tools/ballpen/havana_end.py`): the Prado ends at 15000; 15000-19200 the palace's square (a second ground
  plan, `L15_havana_end`, BP1180-BP1185). The Palace of the Captains General (BP1166, nine arches, the middle three bays' balconies left
  out) with the 1899 flag on its parapet (BP1170); the crowd thickest before it, three men carrying Martí's portrait, his own drawing (round
  5's Martí) in a frame with a mourning crape (BP1172, the street's "flag" there). Anywhere east of the portales' west end (`havana.palace`)
  he goes in: a fade, and he stands on the balcony (slab BP1169, a pilaster either end BP1168 he cannot pass, the rail BP1167 drawn over his
  legs); `havana.balcony` makes the whole square hail him again (Street `WakesOn`), a reveal draws back over the drop to the street, Martí's
  line at 9s, the fade at 16s, the end at 19.5s. The chapter is `IsFinal`: the game's end screen follows.
- **Front props under the zoom** (DepthProp, game-wide): while the camera is drawn back, a prop in front keeps its foot under the
  frame's bottom (or, hung, its top over the frame's top), eased in over the first 5% of zoom, so it never shows whole standing on
  nothing. The Prado's dark front laurels are gone.
- **The near layer** (depth 1.3, Darkness 0.06, so pale): his Palm02 and Palm03 in the Cerro, a portales column with its arches'
  springing (BP1160), an iron farol (BP1161), a guardacantón (BP1162), a balcony overhead (BP1164). `NEARBY` in l15.py.
- **Tempos:** every passer-by has its own `Quick` (0.55-1.8: children and the busy quicker, the cold slower) and a `Beat` clock that
  drifts ±22%, which drives waving, shouting, talking hands, the handshake and the arms' springs; every horse its own, for the tail, the
  parked head's sway and a toss now and then, the nod in harness.

#### Built 2026-12-02, second pass: a proper end, the ways through the crowd

His asks: the level still ended in an abyss (off the balcony, over the pilaster and on to the ground's end); a very small person in the
crowd, "scary"; extras flickering left and right near him; arms all at one speed still; Martí's pictures seen only after the fade, so more
of them and more diverse, on the buildings; the cathedral older, darker grey, more detailed; and from the idea list: the tram, the
tenement and its roofs, the banner hoisted on a counterweight, the volanta in the drain, the Maine, a barefoot veteran saluting, the 1884
letter in a bookshop, the palace from inside to the balcony instead of the fade, Gómez on horseback and petals (the last two to judge).
Not play-tested by him; every way below was run headless and shot.

- **The end** (`l15.py` `inside()`, art `tools/ballpen/havana_ways.py`): the palace's door is under the balcony, a threshold as the
  church's (no fade); inside, the zaguán, the patio's far side in two storeys of arches (BP1191), its east wing (BP1224), Columbus in marble
  (BP1193) and two of his palms before it, the arcade under the upper gallery (BP1194), the grand stair rising west from the patio's east
  end (BP1195, sloped), the upper gallery (BP1196, its rail BP1197 over his legs, a one-way floor) back west to the door's line. Past it the
  street sweeps back and he is on the balcony: `havana.balcony` is a press at the rail: he raises his arm to the square (Reaction `Hails`, the Win row) and stands there for good, the square hails him, Martí's
  words at 7s, the fade at 14s, the end at 17.5s. The east pilaster is gone; the palace's east wall (BP1198) ends the chapter at 19200, and
  the camera now never shows past the last solid (Level.Camera `CameraRightmost`, game-wide). The square's people are kept outside the door
  (Street `Outside`). Past the palace the Fuerza (BP1201) and the bay with the Maine's wreck, its mast, twisted iron and a flag (BP1199).
- **The volanta** (3200): stuck under a house built over the street on an arch (BP1225, its opening cut clear by `havana_ways.py
  --compose`), the masonry over it a wall to the sky. The beam on the pavement (BP1209, pushable, 44 tall so he pushes rather than steps
  on it) pushed to the drain is wedged on its stone (`volanta.plank`): a trough as a lever, its pin three quarters along; his weight on the
  long arm knocks it over (`volanta.lever`) and frees the wheel (Street vehicle `StuckUntil`: tipped, a wheel down, then it drives on).
- **The solar** (4156): replaces the fifth house of the row. In by its gate (threshold `the solar gate`, its inside ending at its east
  wall, `To`), a ladder to its gallery, washing on the lines, a ladder to the roof, the roofs at the neighbours' parapets (y -26) along to
  the side street, the workers' ladder down. The crowd packed across the street past it (4960-5800) is a wall 720 tall: too high to be a
  ledge.
- **The bookshop** (7720, BP1219): its tall case, a ladder, the page `campamento` on top (Items.json; English.json).
- **The banner** (11100): banner frame (BP1205) and basket (BP1206) on one rope over the gallows' sheave, as heavy as each other so each
  holds where left; the crate (BP1208) pushed under the basket is the step up; his weight takes the basket down and the banner up 190.
- **The tram** (Prado): a horse car (BP1200, Street vehicle `Follows` a moving platform BP1202, `Once`), waiting at 12600 for the points
  (lever BP1203/BP1204, OnUse `tram.switch`); it runs to 14500; the crowd packed at 13700-14360 is a door that opens as it arrives
  (`prado.parts`) and steps out of its lane (Street `MakeWay`). Rails in the paving.
- **Gómez on horseback** (prototype, to judge): `tools/sprites/gomez_rider.py` poses his own sheet's parts astride (SS004GOMEZRIDE); the
  Cerro's Street draws a horse under him to `MountTo` 2150 and hides his sprite (`Mounted`); past it the horse stands.
- **Petals** (to judge): leaves of BP1220-BP1222 over O'Reilly, the Prado and the palace's square.
- **Martí everywhere:** carried portraits now three (BP1172, an oval with laurel BP1186, a broadside BP1187), held up over the heads (rig
  `High`); on the walls a cloth from a balcony (BP1188), a medallion in its wreath (BP1189), a red print (BP1190), on O'Reilly, the
  portales, the Prado and the palace's front.
- **The veteran:** BP1223VETERAN, barefoot, white-bearded, the machete; `Salutes`: stands to attention for as long as Gómez is by (Prado,
  and before the palace).
- **The crowd:** no children until drawn as children; a body turns over 0.32s, narrowing and widening, after wanting to a moment, and
  faces him only when he is more than 40 off its middle; tempos wider (0.45-2.1), the quick on shorter faster steps, arm swing and wave
  sizes their own; horses' strides by their temper.
- **The cathedral** (BP1113): `concrete` grey, black stains from every ledge, coral pits, chipped corners, weeds and lichen, volutes and
  niches with shells.
- **History, as found:** Gómez's entry route is given as the Calzada del Monte (now Avenida Máximo Gómez) by one source; triumphal arches
  only in a weak blog, so the hoisted thing is a banner; horse cars ran in Havana in 1898-99 (a photograph of a three-horse car), electric
  from 1901.

#### Built 2026-12-02, third pass: the tram without a lever, reins, the palace peopled, ladders down

His asks: no lever for the tram, the cochero starts the horse as soon as Gómez jumps onto the platform; the platform threw him off and
should look a part of the carriage; a moving rope from the horse's neck to his hands; people inside the palace; Down at a ladder's head
crouched instead of taking it, anywhere in the game. Run headless and shot; not play-tested by him.

- **The tram:** the points' lever is gone (BP1203/BP1204 and the old step BP1202 are left drawn, unused; the siding stays in the paving).
  The platform is clear (BP1241TRAMSTEPCLEAR, 90x16) and lies on a deck the tram's body now draws at its rear (`TRAM_STEP` in
  havana_ways.py: deck, dash rail, grab post, iron step). Standing on it publishes `tram.boarded` (moving `BoardedSignal`); 0.6s later
  `tram.go`. The cochero looks back at him as he comes up to the rear, then faces the horse and shakes the reins as it goes.
- **Why he slid off:** a moving platform carried a rider at its speed even while it waited for its signal (MovingObject and
  SlopedMovingObject, game-wide). A waiting platform now carries nothing.
- **Reins** in the Cerro: from the bit (`BitOnHead` in the horses' head pictures) to his fists (`Hand` in SS004GOMEZRIDE.rig.json, from
  gomez_rider.py), sagging and swinging to the horse's step, the far rein behind the neck; the horse left standing has its reins over its
  neck.
- **The palace peopled:** Street crowds can now be `Inside` a threshold, and stand on a `Floor` of their own. The patio has twelve
  people walking about and groups standing (American officers at the stair's foot and in the zaguán, mambí officers by Columbus, a lady and
  a dandy); five at the upper gallery's rail.
- **Second round the same day** (his: "Gomez still slips", "doesn't start moving", "I dont see the rope", "I dont see no Maine wreck
  anywhere"): his bin\Debug exe was older than these changes; it is rebuilt. The tram now has its end wall at the deck's front (clear
  BP1243, so a held Right does not walk him off the deck into the car) and its roof as a one-way ledge (clear BP1242, he may climb up and
  ride there; it starts the tram too). Moving platforms may be `OneWay` now; a moving solid no longer lifts a body pushed into its side
  onto its top, nor pushes by its own speed when it moves away from him. The reins are tan leather inked at the edges, 5px. The Maine:
  the bay picture BP1199 stood behind the palace and the Fuerza where nothing showed it; the wreck is now drawn in the backdrop's bay
  (0016 Layer0, `maine()` in backdrop_l15.py, twice round the panorama), seen over the city from the roofs.
- **The Maine redrawn** (2026-12-03, his: "what's with the cross? Draw it better", from his postcards Fig1ByNJunckerJune2015 and
  Fig3SunsetJunckerJune2015 in game refs/Cuba refs/havana): `maine()` in havana_ways.py, shared by the harbour picture BP1199 and the
  backdrop. No yard across the mast. The mast stands alone out of the water, leaning a little, its fighting top a pale drum high on
  it, the topmast's stump over it, slack stays, a derrick's boom slanting down, a fallen spar and pile stumps at its foot; west of it the
  heap, a length of deck tipped up, torn into horns at its high end, a great arched girder from the water over it, a turret's drum at
  its low end; a lone post further east. No flag (the postcards show none). Iron on a dark card, the drum and the plates' edges on a
  light one.
- **The Maine from the square:** BP1199 again as `the square bay`, in the gap between the Prado's last house (ends 15016) and the
  palace, the wreck seen past the square's corner. From the balcony the depth shift puts the mast behind the palace's corner; the heap,
  the arch and the stays show.
- **Ladders, game-wide:** a fresh Down standing at a ladder's head (one running at least 24px below his feet) takes it going down instead
  of crouching; while climbing down he passes the one-way ledge at its head and any gallery it crosses.
- **The palace cleaned up** (2026-12-03, his: undrawn area right of the far wall, palms that look weird, people floating): the view
  ran 133px past the east wall because the camera's limit started at a fixed 19333 and only grew (Level.Camera.cs; now it starts at
  0, game-wide, every chapter ends on its last solid). The patio palms are out, their crowns sat on the upper gallery. Columbus is at
  half size: at full height his white head rose behind the gallery rail like a person hanging there. The merchant and the widow on the
  gallery moved from over the zaguán, where nothing is drawn behind them, to over the patio.
- **Three more** (2026-12-04, his: the balcony freezes him mid-stride; people still floating upstairs; the tram stops him before the crowd):
  `Stands` no longer cuts him off: the walk he came in with runs down over 1.1 s, his stride slowing with the distance, then he stands and
  breathes (UserControlledSprite.Crouch.cs `Settle`); before, his state stayed Walk with no distance and the frame froze. He now stops at
  the balcony's west end, about 95px on from where the signal fires. The gallery's people rose 44px when he came near: they stepped "back
  out of his way", which on the street is into the plane and on a gallery is into the air; a Street with a `Floor` now keeps them inside
  its bands. The tram's end wall is gone and its rear platform is one-way: he walks through the car to the crowd at 13700, finds it will
  not let him by, and comes back to jump on. Run headless: walked from 12300 he stops against the crowd at 13639; a jump onto the platform
  fires `tram.boarded` and he rides it east.
- **Slow motion, the patio, the sweep** (2026-12-04, his: extras moving in slow motion; people floating on the stairs and spawning like
  crazy; outside things vanishing and appearing as the wall sweeps). The extras' legs turned over once per 2*pi strides of 41px, a step
  every two seconds, and a third of them had their hands at 0.45x: now each walks at a real cadence (1.6 to 2.25 steps a second), its
  step 0.62 to 0.8 of its own leg, its pace their product (about 95 to 150 px/s; he walks 169), the leg swing set so the planted foot
  holds the ground, the knee folding about 55 degrees on the leg swinging through; hand tempos 0.85x to 1.6x (Street.People.cs).
  The patio's walkers walked off its east end onto the stair (their ground was probed from 290, so the stair counted) and came round
  again from the west, dressed anew: a Street `Inside` a building is walled now, its walkers turn back at MinX/MaxX, never leave and
  respawn, and its ground is probed just over its own floor. Outside people were shown or hidden whole by their middle x against the
  sweeping line; whoever straddles it now is drawn by the level in a scissored pass clipped to its side (Level.Thresholds.cs
  `DrawAcrossThresholds`, Creature `Across`/`DrawAcross`), sliced at the line as the palace front is. Shot headless at the door.

#### Planned 2026-12-04: how Havana greeted him, and L16

From the research he brought (`game refs/Cuba refs/Research Máximo Gómez Havana.pdf`, a chat with another AI): a newspaper account of
the journey from Güines reprinted by CubaMemorias, and René González Barrios, *Máximo Gómez y la Quinta de los Molinos*. People at the
railway stations and along the road, about 2,000 at Ciénaga; bands playing patriotic tunes; he shook hands at every stop; banquets, a
dance at Marianao (23 February); private carriages and packed trains; the mayor, Federico Mora, and the council travelled with him; in
Havana cheers, flowers, acclamations and declamations; at Bejucal mambises greeted him with rifle salutes and the Himno de Bayamo; towns
called him "Padre de Cuba" (Placetas, Sagua) and "Apóstol de la Paz" (Cárdenas). He would not enter on 1 January 1899 without his army.
Not built, by the evidence: the Hotel Roma (a letterhead only) and Neptuno y Amargura (the streets do not meet). Bejucal and the
Cacahual are September 1899.

His picks ("go for all"; the last image B; the verse "Yo quiero, cuando me muera" rather than "Cultivo una rosa"):
- **L15:** (1) flowers thrown from balconies, one he catches and keeps (the petals prototype made real); (2) a street band; (3) a line
  of hands held out at a kerb, shaken as he passes; (4) a man reciting verses on a chair, a ring listening; (5) the mayor and the
  council in frock coats and top hats walking behind him; (6) the palace square after the 1899 photograph: palms and a garden in it,
  people on the roof and in every balcony, a white statue (Fernando VII stood there 1834-1955, *Verify*), the clock and bell turret;
  (7) the horse tram packed, riders on its steps and roof; (8) Gómez at the head of a mounted column under the flag in the Cerro.

#### Built 2026-12-04: the greetings, L16, the poster

All of the plan above, run headless and shot; not play-tested by him.

- **L15, how Havana greeted him** (`tools/ballpen/havana_greet.py` BP1255-BP1267, new figures in `havana_people.py` BP1250-BP1254 with
  hats `top`, `kepi`, `hair`; engine `Street.Greeting.cs`, PasserModel `Plays`, `Offers`, `Declaims`, `Escorts`, `Throws`/`ThrowsAt`/`Signal`,
  `Sits`; VehicleModel `Rig`, `Holds`, `Escorts`, `Packed`; carriage kind `rider` and rig `Standing`):
  - Four mambí riders of his escort, one with the flag, ride behind him in the Cerro and stop where he gets down (`BP1265RIDER`, a horse
    and rider, no carriage). The mayor in a top hat and two councillors wait there and walk behind him along O'Reilly to the crush.
  - A row of hands held out at O'Reilly's near kerb (2660-2980): each reaches as he comes and shakes as he passes.
  - Women on O'Reilly's balconies throw flowers that land by him and fade; one, from the green house's long balcony, throws hers past the
    stuck volanta (3306), where it is the item `flowers` (Items.json) once the volanta is freed.
  - The band before the cathedral (10020-10194): cornet, bombardino, snare drum, güiro, in time on the street's clock, harder while he is by.
  - A young man reciting on a chair on the Prado (12000), five listening; to Gómez he opens both arms.
  - The tram packed: every seat, the front platform, between the benches and the roof's front half (the rear half is his).
  - The palace square after the 1899 photograph: the clock and bell turret over the middle (the 1899 flag moved west of it), royal palms
    and a fenced garden before the front, the white statue (Fernando VII, *Verify*), and the other six balconies full, their rails cut from
    the palace's own picture and drawn over the people (`BP1266`/`BP1267`). Not done: people on the roof (they would stand in front of the
    parapet). `IsFinal` is off; L16 follows.

## L14, Quinta de los Molinos (March 1899): Gómez, the end

### Planned 2026-12-04 (written as L16)

- **L16, Quinta de los Molinos** (March 1899; the McKinley letter is signed there on 4 March), about 10,000px of garden, the greens
  only (lime, mid, deep, turquesa on papel, the black key; white and one small red), tall trees in front, soft light, birds:
  0-1600 the gate on Carlos III, mambí sentries; 1600-3600 the veterans camped under the trees, horses, smoke, rifles stacked;
  3600-6000 the Zanja Real gone dry and the old tobacco mill's wheel still, a sluice to open, bamboo and lianas cut with the machete;
  6000-8000 the grotto and its fall, fed by the mill's water, a page behind it; 8000-10000 the house's portico, the lawn, the pond, a
  bench under a ceiba. The quinta's history (Tacón's summer house, the mills on the Zanja, the botanical garden; the grotto) *Verify*.
- **The end:** the water from the mill brings the dry bed into flower; he gathers a ramo; a veteran brings the flag from the camp; at
  the bench he lays both down and sits. The view draws back and the garden prints itself as an ICAIC poster in greens, plate by plate,
  and the poster is the three riders of La Mejorana, Martí, Gómez and Maceo from their own sheets (a picture, not ghosts in the scene).
  Martí's line: "Yo quiero, cuando me muera, / sin patria, pero sin amo, / tener en mi losa un ramo / de flores, ¡y una bandera!"
  (*Versos sencillos* XXV). `IsFinal` moves from L15 to L16; the map gains a sixteenth mark.

### Built 2026-12-04

- **L16, la Quinta de los Molinos** (`tools/levels/l16.py`, art `tools/ballpen/quinta.py` BP1300-BP1327, ground BP1330-BP1350, backdrop
  `backdrop_l16.py` folder 0017; Carries the machete): the gate and two sentries who salute; the camp (six veterans sitting on cajones who lift
  their hats, shelters, rifles stacked, two fogones burning, two horses tied; one with the flag walks behind him to the mill); bamboo across
  the walk at 3560, cut with the machete (A); the dry Zanja in its trench (4300-5020) and its sluice: the bucket hangs at his head's height
  and closes the walk, the old millstone pushed against it is the step, his weight takes it down 76 and the board up (pulley `Reaches`
  publishes `sluice.open`); the water falls into the trench (wade) and the beds flower; 2.5 s later `mill.turns`: the wheel turns
  (`SpinsAfter`) and the sack hoist runs to the aqueduct (G-470); along it over the coral rock, down the grotto's ledges past the fall, the
  page `sacrificio` (Martí to Gómez, 13 September 1892, *Verify*); the lawn, the house's portico, the beds in flower and his animated flower
  and wind tree; the item `ramo` from the beds; the ceiba (`BP090CEIBA` at 1.3), a veteran with the flag waiting under it. A there with the
  ramo publishes `quinta.end`: he sits down (Reaction `Sits`, the LieDown row held at its sitting frame), the ramo lies at his side, the
  fade at 7 s, the end at 10.5 s.
  - Proved headless: the cut; the push and the bucket open the sluice; the cheat without the stone does not reach the bucket (top 185 over
    the walk, and a pulley car is never taken by the ledge catch, only landed on); the hoist carries him up; the aqueduct to the page and
    the ramo; the sit and the poster after it.
- **The poster** (`tools/title/poster.py` writes BP1390POSTER0-6; `PosterPicture.cs`; Chapter `Closing`, played after the final chapter
  and before the end screen): the three riders of La Mejorana from their own sheets on the Street's horses (Martí on the white, Gómez on the
  dark, Maceo on the golden, after "en un caballo dorado"), under a great sun with rays, his royal palms, hills; "Patria" in red, "Martí ·
  Gómez · Maceo" in the key. Seven inks pulled left to right by a squeegee, a hair out of register: pale, lime, mid, deep green (each over
  all darker), turquesa, red, the key. Then the four lines of XXV, one by one. Martí and Maceo astride are `tools/sprites/rider.py`
  (SS003MARTIRIDE, SS005MACEORIDE).
- **His notes the same day** ("the soldiers that accompany Gomez should not have a Marti poster"; L16's plane "too homogeneous"; the
  Quinta is in the city, no mountains behind it):
  - A soldier (a MAMBI or VETERAN rig) carries the street's first flag that is not a portrait, or nothing where the street carries only
    portraits (the palace's balconies and square); the rule sits in `Street.Clothe`, so it holds when a walker or a rider is dressed again.
  - L16's lawn (`l16.py` `lawn_paper`, `lawn_ops`): its paper wanders every 160px through leaf, lime, leaflight, verde and moss, moss under
    the trees, olive in the camp; each tree's shade lies on it in broken blots; gravel paseos along his line (260-1400 by the palms,
    7480-10900 before the house and the ceiba), the track worn through the camp, tufts, fallen leaves, clover; the grass over his feet in runs.
  - L16's backdrop (`backdrop_l16.py`): Havana there is flat, so no swell in any layer; the far city's roofs and towers stand over rows of
    tree crowns on the level, and a nearer row of roofs over the garden wall in Layer1.

## Game-wide, learned in the chapters

What a chapter taught the engine or the drawing tools, which holds in every chapter. Gathered here from the chapters' notes (2026-12-10).

### Who plays, and what he carries (2026-11-22)

- **`Chapter.Player`** names the sheet the player is drawn from: `SS004GOMEZ` in Gómez's chapters (L6, L7, L13, L14), `SS005MACEO` in
  Maceo's (L8, L12), both on Martí's rig; absent means Martí. The HUD portrait is still Martí's.
- **What he carries** is the chapter's `Carries`: Martí the jolongo's list (backpack, revolver, rope, lantern, compass); Gómez and Maceo
  the revolver and, since 2026-12-10, the machete.
- **Leaders in the world** are themselves from their own sheets, never silhouettes: `Leader` (standing, turning to the player; asleep on a `Bed`; `EmbracesOn`), `Rider` (in the saddle, riding out on a signal; L11), `Mount` (a horse the player rides). PATRIA.md "The road after the cave" has the creatures.

### Depth props and companions (2026-11-24, L8)

- **Depth props learned `Tint`, `Cut`, `Inside` and `Outside`** (DepthProp.cs, Level.Depth.cs, Level.Thresholds.cs): before, a depth prop
  drew everywhere, so the barn's tiers floated over the vega and ran on past the east gable.
- **Companions** now read the frame table of the sheet they draw from (`Companion.cs`): with Maceo's denser sheet they would have read Martí's.

### Horses and riding (2026-12-04, L13)

- **Horses and riding** (2026-12-04, his: the bar from the cart to the horse flickers; one robust way to ride, Maceo may ride later):
  the far shaft and the horse's body were both drawn at one depth (and the calesero's forearm with the near shaft). Every carriage now
  asks the frame's ledger for three bands and lays each part a `Depths.Tie` step of its own, front to back: near wheels, the coachman's
  and fares' near arms, near shaft, body, the rest of them in it, the calesero, the horse (`HorseDepth`), far shaft, far wheels, shadow;
  the people in it at half their own steps (`DrawBody` spread/split). The horse is out of Street: `Horse.cs` (`HorseRig` draws it,
  `HorseGait` its going, shared by carriages and riders), `Horseback.cs` (`RiderRig` from any rider .rig.json, `Horseback` the man on
  the horse) and `Mount.cs` (species `Mount`: Mount, Rider, MountTo; L15's is `the cerro horse`, written by l15.py). His seat follows
  the saddle on the horse's own back (it used to bob on a curve of its own): a soft spring, -1.5 to +1px off it in the walk, up to 7px
  back on a start and forward on a stop, a lean of a few degrees, the turn after 8px the other way. The calesero sits on the same saddle.
  For Maceo: a seated picture like gomez_rider.py's and a `Mount` naming it. Traced and shot headless in the Cerro; not play-tested.

### The machete, the marabú and the guao (2026-12-10, L12)

Fabio: the marabú at 1500 "explodes by pressing the action button but there is no visible action coming from the player. That should
never happen. We should always use an animation." Maceo and Gómez always carry the machete, "their historic weapon": on the body, drawn,
used, put back. And the plant comes up out of the ground near him, moves a bit while up, and takes 2 or 3 blows; "we should make both
plants", the marabú and the guao.
- **The machete on the body:** `tools/ballpen/machete.py` draws the machete de cinta (`BP1760MACHETE`) and its vaina full and empty
  (`BP1761VAINA`, `BP1762VAINAEMPTY`), parts of the player rig at four times the sheet's size. `marti.py` `ARMED` (set by gomez.py and
  maceo.py) hangs the full vaina from his belt over the coat in every row (`marti_poses.belt`: BELT_UP 5, BELT_FWD 3, VAINA_BACK 36;
  swung back onto the floor where sitting would put it through). Both sheets rebaked whole (the rig re-poses their rows unchanged,
  checked before), table mark `Machete` 1.
- **The Machete row** (row 41, all three sheets, 9 frames, HipX 44, stowed): 0 reach across for the hilt, 1 take it, 2 draw it along
  the vaina, 3 the guard, 4 wind up over his head, 5 come down, 6 the blow, 7 follow through, 8 back to guard; put back is 3, 2, 1, 0.
  Martí's row was appended with `--only Machete` (every other row pixel for pixel); it shows the vaina only in that row, for L4's machete.
- **Game:** `UserControlledSprite.Machete.cs`. A where something wants the machete (a use spot whose RequiresItem has it, or a creature
  that `WantsMachete`), or X anywhere, draws it and chops;
  more presses chop again from the guard; 1.4 s on guard, or a step or a jump, puts it back. Held still while it is out. The blow lands
  on frame 6: `Chops` counts it, `ChopReach` is where. A use spot that needs the machete fires on the blow, not the press (Level.Signals;
  without the machete A still asks and is told what is lacking), so L4's curtain and trunk, L12's wire and tala and L14's bamboo all
  play the chop now. Only a cut waits for the blow (a trigger's `Chop`, by default an OnUse ending `.cut`); a gate that only asks for
  the machete (L4's `cleft.go`) stays on A, and a press that draws the machete for a cut never opens it: he cuts the curtain, then goes
  in on the next press. Creatures take it through `Creature.Chopped`. A leader's sheet with the mark gets the machete in the jolongo.
  Headless runs take `--carry machete` to start with an item.
- **Verified headless (bin\Verify):** L12 `--start 900,392 --script "Right@1-4.2;A@4.5-4.6;A@5.5-5.6;A@6.5-6.6;Right@9.5-12"`: the
  marabú comes up, stops him at 1377, takes 3 blows, he walks on past it to 1826; `--start 2700,388 --remember thicket.marabu.cut`
  with A twice: the guao comes up, 2 blows, through to 3589; X at 400 draws, chops and puts it back. L14 as Gómez: the bamboo breaks
  on the blow. L4 as Martí `--start 26330,-930 --remember river.risen --carry machete --script "A@1.5-1.6;A@3.0-3.1"`: curtain.cut
  on the blow, cleft.go on the second press, put back at 30305. Not play-tested by Fabio; no sound checked (the trace plays none).
- **The plants:** `tools/ballpen/plants.py` (BP1763-BP1771 and `BP1763MARABU.rig.json`, `BP1768GUAO.rig.json`); the game's `Thicket`
  creature. Heaved earth (`BP1767MOUND`) until he is within 520; then it comes up on a spring that overshoots a little, its limbs
  spreading, the clump growing; up, they sway and lean toward him. It stands in his way by a solid of its own (120 or 110 by 330),
  kicks glance off its thorns, a thrown stone stops on it. Each blow throws its limbs away from the blade, bursts bits off it and
  severs the nearest limbs to him (the guao's leaves before its stem); the last severs all, puffs the earth, opens the way and
  publishes `CutSignal` (remembered, so a checkpoint past it finds it cut). The marabú (1500) takes 3 blows: six limbs out of a clump
  of stem bases, thorny twigs, bipinnate leaves, the pink-over-yellow lanterns. The guao (3300) takes 2: one grey stem with its leaf
  scars and a socket, eight pinnate leaves of spiny leaflets, two gone red. Caption at 2660: "Un guao cierra el paso: su leche quema
  la piel." The old `BP1611TANGLE`/`BP1612TANGLEB` stay as the monte's far marabú.

### Grass tufts, the Z row, thought captions (2026-12-10)

- **Tufts crowded** for every chapter (L21 too): 6-10 blades a tuft (was 3-6; `Blades` [fewest, most] on a grass object), fanned
  0.6 rad in all, roots within 4 px.
- **The Z row** (`Spit`, `marti_poses.speak`): "the arm looks too short", then "the arm comes from his ear, or from
  his back": raised level (78 degrees) the sleeve's top swung out behind his neck. Now the arm reaches down and forward (55, elbow
  22) from a near shoulder brought 4 ahead and 4 down (`near_shoulder`, new in marti.py, zero for every other row), so the sleeve
  runs from shoulder to cuff; rebaked `--only Spit` on all three sheets. Maceo then still read short and "inverted" (his
  open hand part is a cuff and palm with no forearm, standing in for the whole forearm, palm out): `maceo.py` sets
  `poses.OPEN_HAND = False`, so his Z arm keeps its own forearm and hand, the back of the hand seen. Captions in play are now his thought: a pen-ringed cloud
  over his head with dots rising to it (`Caption.DrawThought`), the diary's in warm paper and its hand; the band stays for scenes and
  over a fade.

## The map's positions

Fourteen marks. Montecristi, Cabo Haitiano, Playita and Dos Ríos keep their OpenStreetMap places. The rest are placed from the diary's
route and the places the sources name, and all are *Verify*:
- **Tavera:** Arroyo de Carlos, Imías (EcuRed, Ruta martiana por Imías).
- **Pavano:** the río Jobo/Jojó country, west of Imías.
- **Arroyo Hondo:** the jurisdiction of Guantánamo, east of the valley the night march crosses.
- **Arroyo Hondo y el Jaibo:** the jurisdiction of Guantánamo; the Jaibo, east of Guantánamo, where they camped that night.
- **La Mejorana:** 5 km from Dos Caminos.
- **Baraguá:** Mangos de Baraguá is in the municipality of Mella; Hato del Medio, fused into its chapter, has no mark of its own.
- **La Trocha:** midway between Júcaro and Morón.
- **La Habana:** the city.

The east end is crowded, so ten marks stand on leader lines. Each was checked in a shot to sit on land, except Playita, which already
stood in the sea by its beach.

## Sources

- Martí, *Diario de campaña*, CEM 2014 edition, as transcribed on *Patrias. Actos y Letras* (see DIARIO.md).
- EcuRed: [Ruta martiana por Imías](https://www.ecured.cu/Ruta_martiana_por_Imias), [Reunión de La Mejorana
  (1895)](https://www.ecured.cu/Reunión_de_La_Mejorana_(1895)), [Mangos de Baraguá](https://www.ecured.cu/Baragua_(Mella)),
  [Invasión a Occidente](https://www.ecured.cu/Invasi%C3%B3n_al_occidente), [1899](https://www.ecured.cu/1899).
- Cubanet: [El ascenso de Martí a Mayor General](https://www.cubanet.org/el-ascenso-de-marti-a-mayor-general-un-suceso-no-tan-conocido/),
  [Reunión de La Mejorana](https://www.cubanet.org/reunion-de-la-mejorana-que-paso-entre-marti-gomez-y-maceo/).
- Guerrillero: [Los cruces de la trocha](https://guerrillero.cu/los-cruces-de-la-trocha-victoria-definitiva-mambisa).
- Wikipedia: [Invasion from East to West in Cuba](https://en.wikipedia.org/wiki/Invasion_from_East_to_West_in_Cuba),
  [Trocha from Júcaro to Morón](https://en.wikipedia.org/wiki/Trocha_from_J%C3%BAcaro_to_Mor%C3%B3n).
- Not found online: Hato del Medio's place, and Pavano's exact place. Lubián's *La ruta de Martí* (1938) would settle both.
- More sources for La Mejorana, Baraguá, Pacheco and the trocha: [EcuRed, Mangos de Baraguá](https://www.ecured.cu/Mangos_de_Baragu%C3%A1),
  [EcuRed, Obelisco de Baraguá](https://www.ecured.cu/Obelisco_Erigido_a_la_Protesta_de_Baragu%C3%A1),
  [EcuRed, Rafael Pacheco Cintra](https://www.ecured.cu/Rafael_Pacheco_Cintra); La Trocha's own list is under L12.
- [EcuRed, Trocha Militar](https://www.ecured.cu/Trocha_Militar_de_J%C3%BAcaro_a_Mor%C3%B3n) and the trocha's other sources are listed under L12.
- Martí, letter to Manuel Mercado, "Campamento de Dos Ríos, 18 de mayo de 1895" (Wikisource).
