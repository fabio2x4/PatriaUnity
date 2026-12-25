---
name: playtest
description: Patria's automated playtest. Phase 1 (play) runs the game hidden and fast from the level JSON and plays every rope, pool, climbable, drop-through ledge, pushable and hole, plus jump sweeps (tools/playtest/playtest.py). Phase 2 (art), only after a batch of new terrain or ground art, judges the ground he walks on in every chapter (the terrain holding collision lines) for belts (borders running as even bands along his line, like the L5 and L9 stripes), ruled ink borders, seams between pieces, grounds with no top face, and green faces with no reactive grass, then shoots each place in the game (tools/playtest/art.py). Phase 3 (frame) looks at the drawn frames in every chapter for gaps (the ground ending over the frame's foot, the backdrop showing under it, above all while the camera pulls back) and ties (two pictures at one depth, which flicker) (tools/playtest/frame.py). Use when Fabio asks to playtest, test the beats, check the terrain art, look for stripes, belts, bands, seams or missing grass, a gap under the ground, missing terrain, flickering, z-fighting or things at the same depth, or after many new terrains are drawn or anything new draws in the world.
---

# Playtest

Three phases, all from the repo root, all reading `PMGuanabo2x4/Content/Levels/*.json` each run, so moved, added or removed
objects are followed without editing the tools. Output goes in `playtests/` (gitignored). Read only REPORT.md, the result line
and the failures; never page through traces or every shot.

Build the exe first, `dotnet build PMGuanabo2x4 -p:OutputPath='bin\Verify\'` (his `bin\Debug` may be locked by his running
game; never kill his instance). Both tools warn STALE when a .cs file is newer than the exe. Runs are `--hidden`: no window,
real keys ignored, so several may run at once.

Whether things animate when acted on is another tool: the moves skill (tools/playtest/moves.py).

## Phase 1: play (after beat changes)

    py tools/playtest/playtest.py --levels L3 --only rope          # scope it to what changed
    py tools/playtest/playtest.py --kinds hole --levels L4
    py tools/playtest/playtest.py --sweeps --kinds none            # take-off sweeps alone (slow)
    py tools/playtest/playtest.py --list                           # the tests and their play commands, nothing run

Kinds: rope, water, climbable, ledge, pushable, hole (all by default). A new object kind gets a maker in `makers.py` and a judge
in `checks.py`. About 6.5 min for every chapter with `--jobs 4`. Run only the beats a change touched (the standing rule): the
whole set is for a release or when he asks. `playtests/<stamp>/REPORT.md` lists failures first, each with a `play` command
that opens that moment in a window at normal speed.

## Phase 2: art (only after much new terrain)

Not every time: when a batch of terrains, treads, grounds or lips has been drawn or redrawn, or he asks about stripes, bands,
belts, seams or grass.

    py tools/playtest/art.py                          # every chapter, judged and shot (about 12 s judging, then ~5 s a shot / 4 jobs)
    py tools/playtest/art.py --levels L5,L9           # some chapters
    py tools/playtest/art.py --no-shots               # judge the drawings only, run no game (seconds)
    py tools/playtest/art.py --only BELT,GRASS        # keep some kinds
    py tools/playtest/art.py --shoot ALL              # also shoot EVEN and RULED (default shoots BELT, NO FACE, SEAM, GRASS)
    py tools/playtest/art.py --tests                  # also L21-L25

What it judges, for every terrain object with `Surfaces` (the collision lines): the walk line, and over it the pictures he
walks on, a tread's FAR half (border behind his line) and its NEAR half (border in front), or the ground's own picture
where no tread covers it. Columns every 4 px, stretches of 480 px:

| kind | what | the fix |
|---|---|---|
| BELT | both borders' distance from his line wanders under 2.5 px off its own slow course (240 px): a ribbon laid on the land | rerun the builder the report names (terrain.py draws relief edges since 2026-12-21); a hand-drawn tread with `relief.edges` (crests behind, lobes and slumps in front), ballpen skill, "The plane he walks has depth"; `tools/ballpen/dunes.py` is the example |
| EVEN FAR / EVEN NEAR | one border does | the same, on that border |
| RULED | over 85% of a border's columns start on dark ink: one firm line its whole length | `NearLine` under 1 on the `tread` op, a light hatch under the rim instead of a ruled line |
| SEAM | where one tread hands on to the next, a border steps over 10 px or the face's colour jumps | redraw the join so the pieces agree (no seams between pictures) |
| NO FACE | a ground picture whose top is the walk line: a thin strip with no top face in depth | give it a tread (the plane has depth) |
| GRASS | over 32% of a face is green and under 25% of the stretch has reactive grass | lay `kind: grass` there in the chapter builder (`tools/levels/lN.py`, as l12.py's `GRASS`); ask him which chapters first, as the grass memory says |

A drawing marked `"Ruled": true` in `art/ballpen.json` (with its reason: a kerb, a paved floor) is never called BELT, EVEN or
RULED. The thresholds match `tools/ballpen/build.py`'s BELT check, which judges a drawing from its ops when it is built;
this phase judges what the chapters actually place, from the pixels, so it also catches old and non-ballpen ground.

Output, `playtests/art-<stamp>/`: `REPORT.md` (counts, then a table per kind: key, level, world x span, picture, measure,
shot), `findings.json`, `shots/<key>_marked.jpg` (the game at 4.6 s, after the chapter card, standing at the span, the face
boxed in red, the key written on it) and `sheet_NN.jpg` six to a page. Read the sheets for a first look, then **judge each
shot at full size** before calling it a fault: the numbers find candidates, the eye decides.

Fix at the source, never the level JSON. REPORT.md ends with **The fix, by builder**: every BELT, EVEN and RULED picture traced
to the ground plan (`art/ballpen/plans`) and the script that writes it, with the two commands that redraw it. Belts are generated,
not drawn one by one: `tools/ballpen/terrain.py` lays every plan's treads, and since 2026-12-21 its plain plans draw `relief.edges`
play with a short crumble (never a belt), so rerunning the builder fixes the chapter. For each builder:

1. Drift check: on the tree as it is, run the builder and `git diff --stat` its level JSON. It must not change; if it does, the
   builder has drifted from hand edits in the JSON (chapter endings were spliced in): stop and say so, never rebuild over them.
2. Run the builder, then `py tools/ballpen/build.py <the names the report gives> --register` (a few minutes a chapter).
3. The builder's own CUT lines must be no more than before (a new one is a foot the new rim uncovered).
4. Rebuild the exe, rerun `art.py --levels LN`, then shoot the places and judge them at full size.

Pictures not from a plan (drawn whole by a tools/ballpen script: dunes, landings, the cove) are listed apart; their script redraws
them with `relief.edges` as dunes.py does. A tread that must stay even (a kerb, a paved floor) gets `"Ruled": true` on its plan or
piece, with the reason.

Why this section exists (2026-12-21): the 2026-12-15 run reported every L7 tread as BELT, among 197 rows, and nothing was fixed,
because this skill said only to offer. He found the stripes himself in Arroyo Hondo and the cañaveral. A belt in a report is not
done: end every art run with the builder list, fix the chapters he has named or confirmed, and ask in one line about the rest.

## Phase 3: frame (gaps and ties; after a new Reveal, terrain, creature, prop kind or particle, and before a release)

    py tools/playtest/frame.py --levels L7            # one chapter, under a minute
    py tools/playtest/frame.py --only TIE             # or GAP, or LOOSE
    py tools/playtest/frame.py --jobs 3 --levels L1,L2,L4,L6,L9,L11,L13    # all: two halves side by side, about 3 min; six games is the most

The game looks at its own frames (`Level.Faults.cs`: `--faults <file>`, `--visits <file>`), so what it reports was drawn, not reckoned from
the JSON. He is put down every 400 px along every walk line, and runs in and out over both ends of every `Reveals` entry. `REPORT.md` has:

- **GAP**: a key colour stands where the backdrop was; what is left of it at the frame's foot, where the ground's own line is on screen, is
  ground that stops short (2026-12-24, L7's ingenio: teal under the earth as the camera drew back). `moving` means it is there only while
  the view moves: fix the camera (`Level.Camera.cs`, `OverTheFloor` keeps the foot of a drawn-back frame on the world's floor), never by
  hanging more earth. `at rest` means the picture is too short: open its shot, then take the terrain down past the frame's foot in its builder.
  A valley or drop he looks out over is left out and counted; a slit a few px wide where two grounds meet is a seam between them.
- **LOOSE**: a picture's foot, a hung one's top or a side its card cuts, seen with only the backdrop past it. Judge the plants, limbs and
  leaves; a building's or a tool's outline touching its card is no fault. It cannot see a blunt end drawn inside its card: look at the
  shot. **PULLED**: one in front dragged so far by the frame's edge that it is thinned where he stands; place it nearer that ground.
- **TIE**: two pictures at the same depth, overlapping. The world's batch is sorted by an unstable sort, so they trade places from frame to
  frame. Every row is a fault, however small. Two washes of one ink are left out: their order cannot show.
- **Runs cut short** have seen only part of their places: rerun them, never read them as clean.

### The rule for depth

**Nothing drawn in the world shares a depth with anything else, not even with another of its own kind.** It stays in the plane it belongs to
and takes a small step of its own inside it. Never type a bare constant into a `Draw` that runs more than once a frame:

| what | its depth from |
|---|---|
| a solid, a prop, a tread (placed in the level) | `DepthLedger`, asked in `Level.SettleDepths`; file order breaks a tie |
| walkers, carriages, plants in a patch (`Creature.Seat`) | a band of the frame's `FrameLedger`, its parts inside it |
| a creature drawn at a fixed layer | the layer less `Own` (its `Serial`); its parts further apart than all the `Own`s together (0.0000064) |
| the parts of one body, near and far legs included | a step each, no two the same |
| a run of small things (links, puffs, petals, wasps, stones) | `Depths.Link(layer, i)` |
| sparks, leaves, splinters | `Depths.Loose()` |

A float near 0.146 has steps of 0.000000015: closer than `Depths.Tie` (0.0000001) two depths may round into one.

## Rules

- Git stays his. Nothing in `playtests/` is committed.
- Delete old `playtests/art-*` runs once read: shots add up on his disk.
- A belt fixed leaves a ragged far edge; where the backdrop's land shows straight over it, it reads as an abyss (2026-12-23). A chapter
  whose belts are fixed also gets a verge in its builder (`verge.lay`, plus `"Verge"` on its plans; ballpen skill, "Never an abyss").
  Shoot the open stretches and judge whether the plane runs on into the backdrop.
- Belts are faults he has asked fixed (2026-12-14, 2026-12-21): fix the chapters he names by their builder at once. Other chapters
  change their whole look when rebuilt, so list them with their builder commands and ask which to do, in one line, not buried in a table.
- RULED is the softest kind: the approved relief chapters (L10-L12) show it too. Never redraw for RULED alone.
