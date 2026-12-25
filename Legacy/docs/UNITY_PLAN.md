# UNITY — the L2 church as a Unity slice (2026-12-22)

Fabio's ask (2026-12-22): see whether Patria should move to Unity, keeping it a 2D/2.5D platformer but rendering the whole player
plane in 3D, the way the cistern, the ingenio and the church already suggest; and plan a vertical slice of the L2 church to decide it.
The background (the code measured, the licences, the console routes) is `LAUNCH.md` Phase 7. Nothing here is decided until he says so;
the MonoGame game stays the game until the slice says otherwise.

## What the slice has to answer

Two questions, each only answerable by Fabio with the slice in his hands:

1. **Does it still feel like Patria?** The same jumps, pulls, crawl, climbs and spider, from a pad and the keyboard.
2. **Does his ink survive 3D?** His pen drawings on real geometry, lit by a light that stays put, at native 4K, moving.

And one the slice answers for itself: is the work to get there the size this plan says, so the rest of the game can be costed?

## The span

L2 x 7000 to 20000, the whole church beat in today's numbers:

| x | Beat |
|---|---|
| 7000-7200 | The end of the second street |
| 7200-9240 | The square: plane opening to 165 deep, flags, kerb at 7350, three houses, palm, lamps, two `Gathering` groups (7860, 8460), the `Pigeons` (8150), the gargoyle (9005), the street clutter in front, the look-up `Reveals` (8300-9240, Above 1060) |
| 9240-9475 | The west front, edge-on, the shaded south wall facing the view, the two planks (`boards`, the church door at 9171) |
| 9452 | The threshold (`the church west door`, 1.4 s, band `BP856CHURCHWALLCUT`, face `BP857CHURCHWALLFACE`, Near 1.3) |
| 9500-10320 | Under the choir loft: the bust, benches, a web, the bats (`Flock` 10000) |
| 10320-11900 | The nave: columns in front, torn webs, the bell, rubble, the chest (pushable, 11300) |
| 11900-12620 | The fallen ceiling, the chest as the step up, two perched pigeons |
| 14300 | The roof come down: the crawl under the tie-beam |
| 16760 | Stones at the crossing |
| 17060-18460 | The tribune, the board (17300) on the chandelier's chain (17730), the great web, `the spider` (18050, -10), the anchor lines (18364) |
| 18460 | The tower door |
| 18508-20000 | The sacristy roof, the lean-to, off its eave to the waterfront's first steps |

94 world objects (63 stills, 14 sloped grounds, 11 creatures of 5 species, 2 pulleys, a pushable, a climbable, the boards, a pickup),
9 moonlight shafts, one mood, 71 textures, the nave's and the town's backdrop layers (`0010`), 11 checkpoints.

**Fallback if it runs long:** stop Slice A at 11900 (street, square, front, threshold, choir, first nave). That holds both questions;
the crawl and the spider then only prove the physics, which the trace already proves (Step 1.6).

## The approach: shared code, Unity draws

**One source, no fork.** The Unity build compiles the very `.cs` files in `PMGuanabo2x4/` into a DLL. The MonoGame game is untouched
and stays the game; any change the port needs in shared code is a small seam that keeps the MonoGame build and its playtest green.
Most of those seams are console work `LAUNCH.md` step 34 asks for anyway.

**The simulation is not ported, it is reused.** Physics, collision, Martí, creatures, beats, triggers, the threshold's clock, the camera
spring: the same code stepping at 1/60 s. Its trace in Unity must match the MonoGame trace for the same script, line for line. That
is how "it feels the same" is proven before Fabio picks up the pad.

**The drawing is what changes**, in two steps: first Unity draws exactly what MonoGame draws (parity), then the plane goes 3D (the
point of the slice).

### How the shared code builds

- `unity/Core/PatriaCore.csproj` (netstandard2.1, `LangVersion latest`) compiles `../PMGuanabo2x4/**/*.cs` except `Program.cs`, plus
  `unity/Core/Xna/**` (the compatibility layer below), referencing `UnityEngine*.dll` from the Unity install. Output goes to
  `unity/Patria/Assets/Plugins/Patria/` with its pdb, so Unity's debugger steps into the game's own sources.
- Why a DLL and not loose scripts: the game keeps modern C# (Unity's compiler stops at C# 9), and Unity writes no `.meta` files into
  `PMGuanabo2x4/`.
- Checked 2026-12-22: the code uses no .NET 8-only library calls that netstandard2.1 lacks (no `Random.Shared`, `ThrowIfNull`,
  `MaxBy`, ranges, `PriorityQueue`); 8 `Math.Clamp` (present in 2.1); 4 `required` members and 1 `record` need the usual polyfill
  attributes. System.Text.Json comes in as its netstandard2.0 package.

### The compatibility layer (`Microsoft.Xna.Framework` on Unity)

146 of the 231 files touch `SpriteBatch`, `GraphicsDevice` or `Texture2D`, so the drawing cannot be peeled off file by file. Instead the
layer gives the game the XNA it was written against, built on Unity:

| XNA | Files using it | On Unity |
|---|---|---|
| `Vector2/3`, `Rectangle`, `Point`, `Color`, `MathHelper`, `Matrix`, `Plane` | 163, 138, 39, 125, 113, 20, 5 | MonoGame's own source, MIT, copied in with its licence (identical math, so identical traces) |
| `GameTime`, `Game`, `DrawableGameComponent` | 53 | A host `MonoBehaviour` that steps the game's own fixed loop (never Unity's `Time`), several steps a frame under `--turbo` |
| `Texture2D` (with `GetData`/`SetData` in 26 files) | 133 | A Unity texture plus a CPU copy of its pixels: the game reads pixels for contact rows, opaque boxes, seams, splinters |
| `SpriteBatch`, `SpriteEffects`, the four state objects | 124, 99, 11-15 | A quad batcher: each `Begin`/`End` becomes a mesh drawn through a command buffer with the matching blend and sampler |
| `RenderTarget2D`, `Viewport` | 7, 3 | `RenderTexture` |
| `SpriteFont` | 11 | The `.spritefont`s baked once to atlases by a small tool |
| `BasicEffect`, vertex and index buffers | 4 | A Unity material and `Mesh` (`ReliefPicture`, `LampModel`, `RolledSkin`, `Level.Turns`) |
| `Effect` | 3 | Hand-ported: `Silkscreen.fx` (the mood pass L2 uses) as a URP full-screen pass. `Water.fx` and `Breeze.fx` are not in the span. |
| `ContentManager` | 16 | Loads by name from the slice's imported textures; `ContentPaths` keeps reading the JSON as today |
| `SoundEffect`, `MediaPlayer`, `Song` | 2-3 | Unity `AudioSource`; sound is off in the build today, so only the cues the beats fire |
| `KeyboardState`, `GamePadState` | 2 | Unity's Input System behind `Controls.cs`, which already is the one seam |

Desktop-only bits behind a guard in shared code: the `SDL_HideWindow` interop (`Game2x4.cs`), the three `LocalApplicationData` paths.

## Step 1: parity, Unity draws what MonoGame draws

1. **Set up** (Fabio): Unity Hub, the current Unity 6 LTS with URP, a Personal licence (free under $200K revenue). Claude: the
   `unity/` folder, the Core project, an empty URP project, `.gitignore` for `Library/`, `Temp/`, `Logs/`, the build output and the
   synced images.
2. **Images**: `tools/unity/sync.py` copies only the span's textures (the 71, the `0010` layers, the three men's paged sheets, the HUD)
   into `unity/Patria/Assets/Synced/` (git-ignored) with their import settings (no compression, mipmaps as the mgcb says, readable).
   The repo grows by text only, which matters under Bitbucket's 1 GB cap.
3. **The layer** above, until `PatriaCore.dll` builds and `--level L2 --start 7000,492` runs a frame.
4. **The harness**: the player build takes the same flags (`--level`, `--start`, `--script`, `--hold`, `--tap`, `--seconds`, `--trace`,
   `--shot`, `--shot-at`, `--turbo`, `--hidden`). The game already parses them; the host only has to pass Unity's command line through and
   save shots from the frame.
5. **Parity in pictures**: shots at 7100, 7700, 8100, 8600, 9100, 9300 (the look-up), the threshold in 0.1 s frames, 10500, 12000,
   14300, 16500, 18050, 18460, 19000, from both builds, set side by side. Differences are found by `tools/unity/compare.py` (per-pixel
   difference, the boxes where it is over a threshold), not by eye alone.
6. **Parity in play**: the door run, the chest to the ceiling, the crawl, the board-and-spider solve, the stone, out over the roof:
   each as a `--script` in both builds, traces diffed. They must match except the timing line.
7. **Fabio plays it** on pad and keyboard. This build is worth having on its own: it is the "same game in Unity" baseline.

## Step 2: the plane in 3D

Everything below is drawn in a perspective camera. The game's coordinates stay as they are: world x is Unity x, world y down is Unity
y up, and depth is Unity z. One Unity unit is 100 game pixels.

### The camera

- **Untilted**, as `buildings-through-a-lens` asks: verticals stay upright. Framing (his feet at 640 of 768) and the look-up come
  from the lens' **shift**, as an architectural camera does it, never from tilting.
- **Calibrated to today's plane** for a start: with the plane at z 0 seen at 1:1, his feet 256 px under the frame's middle, the
  plane's far edge 70 px over his line and its near edge 64 px under it put the far edge about 0.38 D behind his line and the near edge
  0.20 D in front of it (D, the camera's distance). The square's 165 opens it further back the same way. Then tuned by shots.
- **Depths become distances**: a depth prop at `Depth` d stands at z = D (1 - 1/d) toward the camera (the columns at 1.3 come up out of
  the frame's foot, as now); a backdrop layer at `ScrollRate` r at z = D (1/r - 1) behind. Parallax then comes from the lens, not from
  per-layer arithmetic.
- **The look-up** (`Reveals` Above 1060, Zoom 0.6): the camera dollies back and the lens shifts up over the same ease (`LookEase`,
  `LookSeconds`). The `Level.Camera.cs` spring keeps deciding where the view is; Unity only places the lens.

### What becomes real geometry, what stays a card

Every object reaches 3D at least as a **card**: its own `Draw` is run into a capturing `SpriteBatch` in world coordinates, and the quads
it gives are laid at that object's depth. Rigs (the gatherings, the pigeons, the spider, Martí) need no rewrite this way. On top of
that, the slice makes these real:

| Thing | As geometry |
|---|---|
| **The ground** (14 sloped pieces) | Extruded from each piece's walk line, its top face running from the near edge to the far edge `plane.py` gives (and the square's `COURT`), a lip face in front. The tread's ballpen art lies on the top face, the lip art on the lip. Collision never moves. |
| **The church front and south wall** | Built from `church.py`'s own numbers: every face is already given in `W(s, v, t)`, so `church.py` writes the faces as a mesh file (`--mesh`) beside the drawing. |
| **The west wall's thickness** | A real section, capped with the band's slabs (`wall_cut()`: render, coral, rubble core, brick, plaster). |
| **The nave** | Walls and vault behind, the columns in front as real shafts carrying `BP794`'s drawing, the choir loft. The fallen ceiling, roof jam, tribune and bell stay cards at first. |
| **The houses round the square** | Boxes with the drawn fronts on them, only if the cards look flat beside the 3D church (decided from shots). |

**Two ways to put his drawings on the church**, tried in order:

- **A. Camera mapping (no new art):** project today's drawings onto the faces from the place `church.py`'s camera stood. Exact from
  there, and since the front is edge-on to his way, little smear near the door. If the smear shows further off, then B.
- **B. Elevations:** `church.py` draws each face flat in its own frame (same strokes, same cards, same stains, the lens replaced by the
  face's own projection), laid on the face as a texture. A redraw in another projection of a beat he approved, so it is shown to him
  beside A before it is kept (`fabio-keep-his-beats`).

### Light

- **One light that stays put**, upper left, as `light-stays-put` asks, soft (his `regular light`), with soft shadows. Whether cards and
  Martí cast shadows on the 3D floor is an A/B for him.
- **The ink shader:** his black ink stays black whatever the light; only the paper takes the light and the shade. It is the rule the old
  `Ambient` room light was built on (`Level.Night.cs`), now on every lit surface.
- **The nave's moonlight**: the 9 shafts become real lights with soft beams, `ShownAfter` `church.in` as now. The nave's darkness comes
  from the light (and the backdrop `Tint`s kept as a start), never a filter over the frame (`room-light-map`).
- **The silkscreen mood pass** stays the last thing drawn, as now.

### The threshold

The approved motion stays: same clock (1.4 s), same sweep from the view's inside edge to the wall, the wall cut at `Near` 1.3, `Outside`
and `Inside` tags as they are. With real geometry the sweep becomes a clip line through the south wall and the town, and the wall's
thickness shows because it is there. The dark band he approved (`band.jpg`, `marti in front of the band.jpg`) is now the section's
cap. Shown frame by frame beside the MonoGame threshold before anything about it is changed.

### Drawing order

Cards are drawn ink with soft edges, so they are see-through at their rims. Opaque geometry writes depth; cards are drawn after it, back
to front by depth, with their old in-plane order (`layerDepth`) kept inside one depth. This is the most likely place for something to
look wrong, so the parity shots of Step 1 are rerun after Step 2 to see that nothing came forward or went behind that should not.

## Step 3: Fabio judges

- Shots at the same x as Step 1.5 in three columns: MonoGame, Unity parity, Unity 3D. At native 4K (`--shot-native`).
- He plays the span on pad and keyboard in the 3D build.
- Frame time at 4K on his PC (60 fps is the floor), and the memory the span takes.
- His call: **go** (Unity becomes the target: chapters move one at a time on the same tools, the MonoGame game stays playable until each
  is at parity) or **no go** (stay on MonoGame; the shared-code seams and the console prep are kept either way).

## Agents and skills

The work splits into parts that only meet at the compatibility layer's types and the level JSON, so it can run in parallel once Step 1.3
builds. Each skill is written before its agents start, so every agent works by the same rules and the same checks.

| Skill | What it holds |
|---|---|
| `unity-run` | Building `PatriaCore.dll`, building and running the player headless with the game's flags, where shots and traces land (the Unity side of `pmguanabo2x4-run-headless`) |
| `xna-compat` | How the layer is laid out, how to add a missing XNA call (faithful to MonoGame's behaviour, its source as the reference), what never goes into shared code |
| `unity-parity` | Running one script in both builds, diffing traces, comparing shots with `compare.py`, what counts as a pass |
| `plane-mesh` | Ground meshes from the level JSON and `plane.py`, how the tread and lip art map onto them |
| `church-mesh` | `church.py --mesh`, camera mapping (A), elevations (B) |

| Agent | Work | Starts after |
|---|---|---|
| 1 | Math types, `Game` host, `GameTime`, the fixed loop, the harness flags | the Core project exists |
| 2 | `Texture2D`, `RenderTarget2D`, `SpriteBatch`, states, fonts | agent 1's types |
| 3 | Content, audio, input; `sync.py` | agent 1's types |
| 4 | `Silkscreen.fx` and the four `BasicEffect` users | agent 2 |
| 5 | Ground meshes (`plane-mesh`) | Step 1 at parity |
| 6 | Church and nave geometry (`church-mesh`), the threshold on geometry | Step 1 at parity |
| 7 | Camera, light, ink shader, card capture, drawing order | Step 1 at parity |

The main session holds the plan, merges, runs `unity-parity` after every merge and keeps this file current. No agent marks anything
done that has not passed the parity check or been shot; nothing is "play-tested" until Fabio has played it.

## Honest size

- My first figure (4 to 9 months) was one person by hand. With agents writing the code, the typing shrinks to days. What does not shrink:
  getting the drawing order and the threshold right, his judging of every shot, and his playing. A rough guess for the slice: two to four
  weeks to Step 3, most of it checking. The slice exists to replace this guess with a measurement.
- The real risks, in the order they are likely to bite: (1) cards and geometry sorting wrong at soft ink edges; (2) camera-mapped
  drawings smearing, so B is needed and the church's art is redrawn as elevations; (3) the compatibility layer missing an XNA behaviour
  the physics leans on (caught by the trace diff); (4) 4K frame time with many large cards.

## Out of the slice

Other chapters, water (`Water.fx`), the menus, saves, settings, Steam, consoles, music, the map. The slice starts straight in L2 at
`--start`, as a test run does.

## Open, for Fabio

1. Install Unity Hub and the Unity 6 LTS editor with URP, and sign in with a Personal licence (the one step only he can do).
2. The span: the whole church (7000-20000), or Slice A only (7000-11900) first.
3. The church's art in 3D: camera mapping first (A), elevations only if it smears (B), as planned; or straight to B.
4. Whether the people, the pigeons and Martí cast shadows on the 3D floor (shown as an A/B).
