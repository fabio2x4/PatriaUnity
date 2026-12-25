---
name: inspect
description: Find every placement of one kind of entity across all of Patria's chapters (water pools, a texture, an Id, a trigger, any JSON key), build a game start command for each place, shoot each one with the entity boxed in red, and write a report (REPORT.md + manifest.json) that another agent reads to judge the fault, find where to fix it (level file line, builder lines under tools/) and later reshoot the same places before beside after. Use when Fabio asks to inspect, audit, find or check all instances of something across levels ("the pools look square, check them all"), to get start commands or screenshots for every place an entity appears, or to recheck a fix in every place. Tool: tools/shots/entities.py.
---

# Inspect

`py tools/shots/entities.py` from the repo root. It reads the level JSON, then runs the game once per place, one window at a
time (never in parallel: every run opens a window on his desktop). It changes no source file.

## Before shooting

Build the exe the shots use: `dotnet build PMGuanabo2x4 -p:OutputPath='bin\Verify\'` (his `bin\Debug` may be locked by his
running game; never kill his instance). The tool warns `STALE` when a .cs file is newer than the exe. Level JSON is read from
the source `Content/Levels`, so a level rebuild shows without a game build.

## Step 1: find and shoot

    py tools/shots/entities.py --kind water --list                 # count and list, print play commands, shoot nothing
    py tools/shots/entities.py --kind water --name pools           # shoot every pool in every chapter
    py tools/shots/entities.py --texture "^BP1843" --levels L3     # a texture (regex) in some levels
    py tools/shots/entities.py --id "shallows|deep"                # by Id (regex)
    py tools/shots/entities.py --kind water --has Bank             # entities carrying a key
    py tools/shots/entities.py --match "Look.: .Plane"             # regex over the whole entity as JSON
    py tools/shots/entities.py --section Triggers --levels L3      # a top-level section: Triggers, Emitters, Deeps, Checkpoints, WorldSprites...

Filters combine (AND). Default levels: every chapter in `Content/Chapters.json` (L1-L14); `--tests` adds L21-L25. `--list`
first is cheap and shows the count: about 10 seconds a shot, so 44 pools take about 8 minutes. Run long ones in the background.

Output, in `inspections/<name>-<yyyymmdd-hhmm>/` at the repo root (gitignored): give that absolute folder to whoever reads it.

- `<key>.png`: the frame through the post pass, at design size 1366x768. Keys are `L3-04`: the level and its count in the run.
  An entity wider than 1100px is shot every 1000px along it: `<key>.png`, `<key>_1.png`...
- `<key>_box.png`: the same frame with the entity's box in red and its key. The box comes from the `.camera` the game writes
  beside the shot, with depth parallax as cuts.py works it out.
- `sheet_NN.png`: the boxed frames six to a sheet, half size. Read the sheets for a first look, then **judge at full size**.
- `manifest.json`: per instance `key, level, kind, Id, TextureName, box, json (file:line), builder (tools/levels/lN*.py),
  source_hits (tools/ lines naming the Id, builders first), HiddenUntil, shots[{start, play, command, png, boxed, framing}],
  verdict, note`.
- `REPORT.md`: the same as text, with a table and a section per instance.

How each start is chosen: he is dropped (start y = ground - 190) on the ground nearest the entity whose view (feet at 640 of
768) covers the most of it, a little west of a narrow one so he does not stand over it, and at the surface over water. An entity
with `HiddenUntil` gets `--remember <signal>` so it shows. `play` is the command to open the game there and look by hand; `shot`
is the run that took the picture.

`framing` says `on frame`, or `OFF FRAME` when the start did not show the box: shoot that one by hand
(`--start` and `--remember` from the report; see the run-headless notes) rather than trusting the frame.

## Step 2: the reader (another agent or session)

1. Read `REPORT.md`, open the sheets, then each `_box.png` at full size. The box is the JSON rectangle: water drawn as a
   `Plane` or with a `Bank` is drawn in perspective or curved, so the ink can lie off the box.
2. Write a verdict per instance into `manifest.json`: `"verdict": "fault"` or `"ok"`, and a short `"note"`. Leave keys and
   shots as they are: `--again` reads them.
3. Fix at the source. Most levels are written by `tools/levels/lN*.py` (the `builder` field); a fix made only in the level
   JSON is lost on the next rebuild. `source_hits` points at the lines that name the entity; `json` is the line in the level
   file to confirm. Rebuild the level with its builder afterwards.

## Step 3: recheck

    py tools/shots/entities.py --again inspections/pools-20261211-2130 --faults        # only the faults
    py tools/shots/entities.py --again inspections/pools-20261211-2130 --only L3-03,L7-02
    py tools/shots/entities.py --again inspections/pools-20261211-2130                 # all of them

Makes `again-<stamp>/` inside the run: each instance found again in the level as it is now (by Id when unique, else the
same texture nearest the old box), reshot, and `<key>_compare.png` with BEFORE beside AFTER, sheets `compare_NN.png`, a
REPORT.md with `recheck: same box / moved from ... to ... / GONE`, and (on a full recheck) the instances that are new since
the first run. The run's own manifest lists its rechecks.

## Rules

- One game window at a time, always. Never kill a game process the tool did not start.
- Never report a fault fixed without opening the AFTER frame at full size.
- The output folder holds no sources; nothing in it is committed. Git stays his.
- When a new kind of entity has no box (no Size, Surfaces, Area or picture), the tool uses a 40px point at its Position:
  teach `box()` the new shape rather than special-casing names.
