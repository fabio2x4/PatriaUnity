# Skills

The project's Claude skills live in `.claude/skills/<name>/SKILL.md`. Type `/<name>` in Claude Code to run one, or just
ask for the work and Claude picks the skill. Each skill's own SKILL.md has the full rules.

## ballpen

His black-ballpoint drawing style, and the default for any new terrain, ground pieces, treads, lips, rocks or props.
Drawings are JSON in `art/ballpen.json`, drawn by `tools/ballpen`.

    py tools/ballpen/build.py                 # redraw every ballpen picture
    py tools/ballpen/build.py BP001EARTHK     # redraw one
    py tools/ballpen/build.py --preview DIR   # also write previews to look at
    py tools/ballpen/build.py --register      # add new pictures to Content.mgcb
    py tools/ballpen/backdrop.py L3 Layer1    # draw a backdrop layer

Ask: "draw a new rock / tread / prop in ballpen".

Ballpen 2 (`"Manner": "biomech"`, ops in `tools/ballpen/biomech.py`) draws more aggressively: deeper shadows,
nuts, brackets, ribbed conduits grown into the thing. Redraw a placed picture by its place:

    py tools/ballpen/redraw.py L1 12834 --draw --preview DIR   # a ballpen 2 version, same size and box
    py tools/ballpen/redraw.py L1 12834 --draw --swap          # and put it in the level

Ask: "redraw the crate at L1 12834 in ballpen 2".

## inkcolor

Colours one of his pen drawings part by part (a palm's trunk black and grey, fronds turquesa) and keeps every
pixel's alpha, size and stroke as they were.

    py tools/drawings/inkcolor.py [--game] [name ...]

Ask: "give colour to Palm04" or "colour the fronds of ...".

## inspect

Finds every placement of an entity across the chapters (water, a texture, an Id, a trigger, any key), makes a game start
command for each place, shoots it with the entity boxed in red, and writes `REPORT.md` + `manifest.json` in
`inspections/<name>-<stamp>/` (gitignored): the level file line, the builder lines under tools/ that place it, the commands
and the shots. Another agent reads that, writes a verdict per instance, fixes at the builder, then rechecks with `--again`,
which reshoots the same places and lays before beside after.

    py tools/shots/entities.py --kind water --list                 # list the pools and their play commands
    py tools/shots/entities.py --kind water --name pools           # shoot every pool in every chapter
    py tools/shots/entities.py --texture "^BP1843" --levels L3     # a texture in some levels
    py tools/shots/entities.py --section Triggers                  # a top-level section
    py tools/shots/entities.py --again inspections/pools-<stamp> --faults   # reshoot the faults after a fix

Build `bin\Verify` first: `dotnet build PMGuanabo2x4 -p:OutputPath='bin\Verify\'`.

Ask: "inspect all the water pools" or "recheck the pools run".

## media-orphans

Lists the images in `PMGuanabo2x4/Content/Images` the game no longer uses. Report only, it never deletes. Five sections:
orphans (nothing uses them and no tool names them), tool-only (the game never loads them but a tool reads them: keep
them), test-only (only L21-L25 use them), not built (missing from Content.mgcb), missing (in Content.mgcb with no file).

    py tools/media/orphans.py                 # full report
    py tools/media/orphans.py --why NAME      # what uses one image; run it before deleting
    py tools/media/orphans.py --names         # orphan paths only, one a line
    py tools/media/orphans.py --csv FILE      # every image with its status

Orphans set aside are in `PMGuanabo2x4/Content/Images/Unused/`; the scan leaves that folder out. Pictures only the tools
read (sprite parts, pictures the level builders measure) are in `art/tool_inputs/`, found through `tools/media/pictures.py`.

Ask: "run a media cleanup" or "which images are orphaned?".

## Image folders

Content/Images is sorted into six folders: Backdrops, Terrain, Props, Creatures (people and animals), Sprites (frame sheets)
and Interface (menus, HUD, particles); Unused is the parking folder. The JSON beside pictures (rigs, sheets, machines) is in
Content/Rigs. The game finds a picture by its bare name in any folder, and the tools write through tools/media/pictures.py.

    py tools/media/sort_images.py                   # what would move
    py tools/media/sort_images.py --move            # sort anything loose in Images, rewrite Content.mgcb
    py tools/media/sort_images.py --resort --move   # also re-sort Terrain, Props and Creatures by how the chapters use them

Ask: "sort the images" or "why is X in Props".

## silkscreen

The Cuban silkscreen (ICAIC / OSPAAAL) style and the PMNGInk pipeline: inking scans, baking cut-out rigs into sprite
sheets, packing and swapping, SVG props. Used when he names silkscreen, and for PMNGInk's sprite steps.

    dotnet run --project PMNGInk -- <command> [args]
    dotnet run --project PMNGInk -- props                  # every SVG prop
    dotnet run --project PMNGInk -- props --only PR002ARC  # one

Ask: "draw this in silkscreen" or "bake the sheet".
