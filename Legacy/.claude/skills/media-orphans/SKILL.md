---
name: media-orphans
description: List the images in PMGuanabo2x4/Content/Images that the game no longer uses (orphans), plus images only test levels use, images on disk but not in Content.mgcb, and mgcb entries with no file. A report only, it never deletes. Use when Fabio asks for a media cleanup, unused or orphaned images, dead art, what can be deleted, or why an image is (or is not) counted as used. Tool: tools/media/orphans.py.
---

# Media orphans

`py tools/media/orphans.py` from the repo root. About a second; it reads files and changes nothing. Never delete, move or
unlist anything from its output unless he asks for that cleanup by name; then propose the list first (see the
"Keep his beats" and "cut nothing without his OK" rules) and leave git to him.

Orphans he has set aside live in `PMGuanabo2x4/Content/Images/Unused/` (subfolders kept, their Content.mgcb entries
removed so the content build still passes); the scan leaves that folder out. To set aside more, only when he asks:
move only the Orphans section there (never Tool-only) under the same subpath, delete each one's `#begin ... /build:`
block from Content.mgcb, then check the report shows Missing 0, `dotnet build` passes, and every `tools/levels/lN.py`
builder still runs (their output compared to the committed level JSON; put back any `art/` file they rewrite).
Never keep his drawings out: the palms Palm02Color-06Color were set aside on 2026-12-11 and he wanted them used.

## Options

- no option: the report, five sections, each path with its size, `[untracked]` when git does not track it, and for a
  tool-only image `<- tool.py`, the tools that name it.
- `--why NAME`: what reaches one image: the roots that name it, the sidecars, the name + suffix it is built from, or the
  levels that load a backdrop layer. Run it on any orphan before calling it dead.
- `--names`: orphan paths only, one a line.
- `--csv FILE`: every image with status, bytes, in_mgcb, tracked, tools. Write it under $CLAUDE_JOB_DIR/tmp, not the repo.

## Sections

1. **Orphans**: reached by nothing and named by no tool.
2. **Named by a tool**: the game never loads them, but a tool under tools/ or PMNGInk names them, with the tools listed.
   Most are drawn by that tool's recipe and read by nothing. One a tool reads (measures, bakes) belongs in
   `art/tool_inputs/`: since 2026-12-11 every tool finds pictures through `tools/media/pictures.py` (`path(name)`:
   art/tool_inputs when the file is there, else Content/Images; build.py, round6 and the cut scripts write there too, and
   `--register` skips them). Moving a tool's input to Unused broke L1, L2 and L13's builders that day.
3. **Test-only**: reached only from a level no chapter in Chapters.json plays (L21-L25 now). Used by the test beds, so
   not dead; listed so he can choose.
4. **Not built**: on disk but missing from Content.mgcb. The game cannot load these whatever names them; often
   source parts a tool bakes into something else (the machete into the sheets, the clouds).
5. **Missing**: an mgcb entry whose file is gone (breaks the content build).

## What counts as used

Roots: every .cs under PMGuanabo2x4 (comments stripped), Content JSON outside Images/Levels/Characters, and every
level JSON. From there, to a fixed point:

- any name appearing as a word (case ignored) is used;
- a sidecar `Images/X.*.json` or `Characters/X.json` is read only when X is reached;
- C# `+ "SUFFIX"` literals: X + SUFFIX is used when X is reached (Animal's EAR/HEAD, ReliefPicture's Flat);
- C# `EndsWith("S")` literals: a reached XS also reaches X (BP1523PIGBODY gives BP1523PIG; HeadMillBase gives
  HeadMill, so HeadMill.machine.json is read);
- `@"Images\NAME"` literal + a counter: NAME0, NAME1... (the poster plates);
- backdrops in Images/0001BG: a level's LevelContentLocation folder plus its BackGroundList TexturesNames, falling
  back to the shared file in 0001BG when the folder lacks it, as Level.LayerAsset does; also `LayerAsset("0008", ...)`
  calls in the code.

## When the code grows a new way to build a name

If a new loader builds names some other way (a format string, a numbered pad, a table in code), the scan will call its
images orphans. Check with `--why`, then teach `reach()` or `suffixes_and_counters()` in orphans.py the new pattern
rather than special-casing names. Verify by grepping one of the names across the .cs and .json: a true orphan's only
hit is its own `#begin` line in Content.mgcb.
