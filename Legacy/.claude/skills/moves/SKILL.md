---
name: moves
description: Patria's animation playtest. Checks that everything that should move when the player acts on it, or when it acts on him, does move - wheels turn, levers come down under his hands, dogs bite and shake, plants give and shed leaves, lamps swing, water ripples, he reels when hurt. Runs the game hidden from the level JSON, acts on each object, measures what changed in its own picture and makes a strip of twelve shots each (tools/playtest/moves.py). Use when Fabio asks whether things animate, says something looks stiff, slides, floats, swaps or does nothing when touched, or after adding or changing an object, creature or interaction.
---

# Moves

    dotnet build PMGuanabo2x4 -p:OutputPath='bin\Verify\'
    py tools/playtest/moves.py --levels L7 --jobs 6                 # a whole chapter, 2 to 8 minutes; all of them take an hour
    py tools/playtest/moves.py --levels L7 --only wagon,lever       # by text in the test's key
    py tools/playtest/moves.py --levels L4,L12 --kinds trigger,creature
    py tools/playtest/moves.py --levels L7 --list                   # the tests, nothing run

Kinds: pushable, creature, trigger, climbable, rope, water, grass, pickup. Each game holds about 3 GB, so it never runs more than six.
Never kill his own running game. Output: `playtests/moves-<stamp>/` (gitignored): REPORT.md, `sheets/<key>.jpg`, results.json.

## Reading it

The verdicts only say where to look; the sheets decide. Read the STILL, RIGID and MISSED rows, open each one's sheet, then look
through the sheets of whatever changed even when it says MOVES.

- **STILL**: acted on, nothing changed. Usually a fault. Right for far things that only breathe, or a man standing.
- **RIGID**: it went somewhere as one stiff picture. Right for a crate or a standing barrel; wrong for wheels, legs, anything that rolls.
- **MISSED**: the test never reached it. Fix the test's start in moves.py, never report the thing as good or bad.
- **MOVES**: its picture changed. Two pictures swapped in one frame also says MOVES: a swap is a fault, look at the shots about the act.

## What common sense expects

| He | The thing | Him |
|---|---|---|
| pushes or pulls | wheels turn with the ground covered, round things roll, a crate slides | leans, hands on it, feet stepping |
| hauls a lever, turns a wheel | its arm goes with his hands and comes back, never two pictures swapped; what it works moves | the haul, the turn |
| cuts a plant | shakes, sheds leaves and twigs in its own colours, falls | the blow |
| walks into a plant or grass | bends away and springs back | stands or slows |
| picks a thing up | goes to his hand | stoops for a stone |
| is hit | the beast bites, shakes, tosses its head, then draws off | reels, blinks; at the last hit says his word and falls |
| comes near a beast | turns its head, warns before it strikes, startles | |
| stands under a hung thing | hangs from something drawn, sways | |
| climbs, swings | rope and vine give | hands on a rung or the rope, never on air |
| enters water | ripples, a splash | wades, treads, swims |
| stands still | | breathes, soles still |

## Fixing

Never two pictures swapped in one frame: give the second one `Arrives` (StillObject.Arrive.cs), and him the work (`Heave`, `Exert`) before it.
A wheel or a disc that he pushes takes `Wheel` and `WheelAt`. At the source: the class (WorldObjects, Creatures, Sprites), the drawing (tools/ballpen, parts drawn apart so they can turn) or the
level builder (tools/levels), never the level JSON alone. Then rerun with `--only`, compare the sheet, and run the playtest skill on
the same beats if how it plays changed. A new kind of object gets a maker in moves.py (MAKERS); a creature that hangs is watched with
`sways`, one that only lives with `lives`.
