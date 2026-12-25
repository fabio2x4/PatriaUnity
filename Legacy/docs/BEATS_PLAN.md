# Beats plan: no long walks with nothing to do

Asked 2026-12-15: the big gaps of boredom, the chapters that play short because there is nothing in them. This file holds the audit,
the shared pieces every chapter draws on, and each chapter's new beats. Chapter detail also goes under its section in CHAPTERS_PLAN.md
once built.

## The audit (2026-12-15)

Counted from the level JSON: pushables, climbables, ropes, pulleys, doors, pickups, use spots, swims and creatures that act or hurt.
Holes and drawn climbs are not counted, so L1-L4 read thinner than they play. The aim is about one beat every 1600 px.

| Chapter | Width | Beats | Per 1600 px | Longest empty stretch |
|---|---|---|---|---|
| L5 Tavera | 27200 | 4 | 0.2 | 0-10000, 10000-19250 |
| L6 Pavano | 16000 | 4 | 0.4 | 1800-15060 |
| L7 Arroyo Hondo y el Jaibo | 46400 | 25 | 0.9 | 0-6620, 21600-27900 |
| L8 Camino de La Mejorana | 24000 | 3 | 0.2 | 0-16700 |
| L9 La Mejorana | 19200 | 8 | 0.7 | 11500-17000 |
| L10 Baraguá | 33600 | 13 | 0.6 | 5100-18900, 19250-25950 |
| L11 Dos Ríos | 24000 | 11 | 0.7 | 12230-18500 |
| L12 La Trocha | 27200 | 14 | 0.8 | 1800-9170, 18000-25700 |
| L13 La Habana | 19200 | 15 | 1.3 | 15800-19200 |
| L14 Quinta | 11200 | 8 | 1.1 | 0-3440 |

The profiler is `beats.py` in the session scratchpad; a copy belongs under tools/shots if it is kept.

## The rules for a chapter

- Something to do every 1600 to 2400 px, with a screen of plain walking left between story beats (his rule from L1B).
- One mechanism introduced, twisted once, then combined with another. One chase or set piece.
- Three or four enemies, no soldiers. They hurt, never kill and never put him back (no-reset rule): a bite costs a blow and a throw.
- X always answers: the stick or the machete on wood, nests and thickets. **Never on an animal** (Fabio, 2026-12-15: "nobody wants
  to see Martí hitting dogs with a stick, even if they are wild"): dogs and boars are got past by wit, never struck.
- Keep his approved beats as they are (the casa de tabaco's straight walk, the endings); new beats go into the empty stretches.

## The shared pieces

- **Wild dogs, perros jíbaros** (`FarmDog` with `Wild`, built): no post. They lie between MinX and MaxX, wake when he comes near,
  come in to bite (capped, a short throw) and back off to bark. Blows and stones never land on them; a stone's knock draws them
  there for 8 s, wasps send them off for good, and once he is 700 px off they lie down again.
- **Wild boar** (`Pig` with `Wild`, built): loose, no rope. It paws, charges and overruns; after an overrun it stumbles for 1.8 s and
  stands in nobody's way, which is the way by. Food takes it, wasps rout it. Never struck.
- **Wasp nests** (new `Nest` creature): an avispero hanging under a limb. A blow or a stone brings it down; it breaks and the wasps
  go for the nearest living thing: him, or a dog or a boar nearer the nest, which flees the chapter. On him they flinch and sting for
  a few seconds; running outpaces them. So a nest is a hazard to run from, and a tool against the dogs and the boar.
- **Crates with something in them**: already in the engine (`Toughness` + `HiddenUntil`). Mangoes for the boar, stones, a page.
- **Crocodiles** (new, L11's swampy crossings): lie in a ford and surface on a rhythm; past only by timing, a blow glances off.
- **Wild bulls** (open pasture, from the Ox rig): a bull that turns, paws and charges in its potrero; fences and trees are cover.
- Already in the game: the boa (L3), the guao and the marabú (Thicket), the farm dog, the bees.

## Order of work

1. The shared pieces: wild dogs, the boar, the nest (art by tools/ballpen).
2. L5, L8, L6: the three thinnest.
3. L10, L11 (crocodiles), L12, then L9 and L7's empty stretches; bulls where a potrero is.

## Chapters

Each section lists the new beats by x, built or proposed.

### L5, Tavera (built 2026-12-15 in `l5.py` `wild()`, headless only)

- 3560 stones; 3820 a guayacán with a low nest (the stick brings it down; walking away costs a sting every 1.3 s, a run escapes).
- 6650 stones; 7350/7520 two jíbaros on the bench (6450-8500).
- 11950 stones; 12520 a mango with a nest over two sleeping jíbaros at 12680/12820 (11900-13500): a stone from afar looses the wasps on them.
- 13650 the majá (Boa).
- 15950 a jabalí (15500-16800), a guayacán with a nest at 16620 at the end of its ground.
- 21250 stones; three jíbaros at 21520-21680 that wake as he passes and run him down to 24000; a low nest at 22900.

Verified by trace: the low nest falls to the stick and the wasps chase (a run outpaces them); the bench pack wakes together, a stone
thrown past them draws both to the knock, and they lie down again once he is 700 off; at the saddle a full stone brings the nest down
and the wasps sting one dog and then the other, both run off for good (a short stone lands among the dogs instead, and they run to it);
the boar is cleared by jumping its charges; the dusk pack runs him down the slope, five bites to 24000. Seen in shots: the nest, the
dogs, the boar.

### L8, Camino de La Mejorana (built 2026-12-15 in `l8.py` `wild()`, headless only)

Maceo carries the machete here now (`Carries` had only the revolver, from before 2026-12-10). The chapter's mechanism is the machete:
- 5340 a mango with a nest out of the blade's reach (crown 0.3, west of the marabú so its branches do not hide it), a patch of marabú at 5575-5830: cutting the second one shakes the nest down, the wasps come (twist). Traced.
- 8560-8770 a patch of guao at the monte's edge; 9250 stones; 9950/10100 two jíbaros (9300-11300).
- 17150-17460 three fallen mangoes; 18300 a jabalí in the cafetal (17700-19300): a thrown mango takes it, and he walks by while it eats. Traced.

### L6, Loma de Pavano (built 2026-12-15 in `l6.py` `wild()`, headless only)

Fuller than the count says: its pits, teeth and the rockfall are beats the profiler does not see. Added round the rockfall:
- 2700 stones; 4420 a guayacán with a low nest past the first pit (traced: the machete brings it down, the wasps chase him up the slope).
- 7750 stones; 8250/8400 two jíbaros on the gorge floor (7650-9000).
- 12600 a jabalí on the cumbre (12150-13150; traced: charge, overrun, by).

### L10, Baraguá y el Cauto (built 2026-12-15 in `l10.py` `wild()`, headless only)

Grown from the chapter's mango and boar:
- 10350 stones; 11500/11650 two jíbaros on the plain at the loma's foot (10900-12650).
- 18250 a carreta's spilled load: a cajón the stick breaks in two blows, two mangoes in it, and an empty one to push (traced).
- 19500 a guayacán with a low nest over the road.
- 21300 a jabalí loose in the potrero (20700-22000): a thrown mango takes it (traced). The tied boar at 27500 is then the twist.

### L7, Arroyo Hondo y el Jaibo (built 2026-12-15 in `l7.py` `wild()`, cañaveral x; game x is 6400 more)

- 6560-6880 (game x) a patch of guao; 16060-16440 a patch of marabú at the mouth of the cut field.
- 11480 a cajón by the empty cart, broken by the machete in two blows, two mangoes in it; 12650 a jabalí in the cut cane (12100-13400):
  a thrown mango takes it (traced).
- 14100 stones by the rotting cart; 15700/15850 two jíbaros asleep by the choza (14700-16400).

### L9, La Mejorana (built 2026-12-15 in `l9.py` `wild()`)

The road before Maceo rides out: 700 stones; 2050/2200 two jíbaros under a mango at 2080 with a nest in it. A full stone from outside
their notice brings the nest down on them and both run off; a short one draws them to the knock (both traced). The ride at dusk is left
as it is: on horseback there is no jump and nothing to do but ride.

### Engine (2026-12-15)

- The machete breaks wood as the stick does (`ResolveChops` runs `ResolveKickVsSolids` on the blade's reach): before it, Gómez and
  Maceo's blade passed through a cajón.
- `Walker` steps over the few pixels between two ground pieces (`SeamProbe`); dogs had stopped dead at L5 x 8000.
- A nest's swarm, done with one quarry, goes for the next within 600, so a pack is routed whole.

### Left for Fabio

- **L11** is "the gentlest chapter, no danger" in its own plan: crocodiles would go against that, so it has none yet. Say if the
  Contramaestre's crossing should have one (lying in the shallows, past by timing).
- **L12** is the trocha's stealth chapter, its forts and lamps already the threat; its long gaps (1800-9171, 18000-25700) want marabú
  and a dog at a fort more than wild animals. Not touched.
- **Wild bulls** are not built: no chapter has a fenced potrero yet where one belongs.
