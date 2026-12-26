# PROGRESS

The working log of the slice (`PLAN.md`), newest last. A new session reads this first, then `FOR_FABIO.md`.

## 2026-12-24

**Installed (by Claude, his ask):** Unity CLI 1.4.0 and Unity Hub 4.0.4 (winget, user scope, `C:\Users\Fabio\AppData\Local\Microsoft\WindowsApps\unity.exe`).
Editor install path set to `D:\Unity\Editors`; Unity **6000.7.1f1** (6.7 LTS, the newest LTS on 2026-12-24) with `windows-il2cpp`
being installed by `unity install 6000.7.1f1 -m windows-il2cpp`. Not signed in: the licence needs Fabio (`FOR_FABIO.md`).

**Layout decided:**

- `Assets/Patria/Game/`: the game's C# copied from `Legacy/PMGuanabo2x4` (245 files), changed here only.
- `Assets/Patria/Xna/`: `Microsoft.Xna.Framework` rebuilt with no Unity reference, so it compiles and runs outside Unity too:
  `Math/` is MonoGame 3.8.6.1's own source (MIT, `MonoGame-LICENSE.txt`), `Graphics/` reuses MonoGame's platform-free
  `SpriteBatch`/`SpriteBatcher`/`SpriteFont`/states/vertices, and a backend interface does the drawing (Unity in `Host/`, none headless).
- `Assets/Patria/Host/`: Unity only (backend, the host `MonoBehaviour`).
- `Headless/Check/Patria.Check.csproj`: compiles Xna + Game as Unity's profile does (netstandard2.1, C# 9). `dotnet build Headless/Check`
  is the compile check that needs no Unity licence.
- `ThirdParty/monogame-src` (git-ignored): a sparse clone of MonoGame v3.8.6.1, the reference for faithful behaviour.
- Content for the game at runtime: `Assets/StreamingAssets/Content/` (Images as PNG, decoded by our own decoder so headless and Unity get
  the same pixels; Fonts as MonoGame's built `.xnb`, read by our reader; the JSON as is).

**State:** math compiles under C# 9 / netstandard2.1. The game against it: 2,352 errors, all missing XNA types (Texture2D 828,
SpriteBatch 538, GameTime 218, GraphicsDevice 100, ...). Next: the graphics layer.

**Later 2026-12-24:** the XNA layer is written and **the whole game compiles under Unity's profile** (`dotnet build Headless/Check`,
netstandard2.1, C# 9, 0 errors). What the layer is:

- `Xna/Backend.cs`: `IGraphicsBackend` (texture created/changed/disposed, read back, clear, draw, present) and `DrawCall` (the device's
  states, target, texture, effect values and geometry at the moment of the draw); `Backend.ContentRoot`, `Backend.DataRoot`.
- `Xna/Graphics/`: MonoGame's `SpriteBatch`, `SpriteBatcher`, `SpriteBatchItem`, `SpriteFont`, states, vertices, `DxtUtil` copied;
  ours: `GraphicsDevice` (hands every draw to the backend), `Texture2D` (CPU pixels of level 0, the backend holds the GPU copy),
  `RenderTarget2D`, `Effect` (named, parameters made on first ask), `SpriteEffect`, `BasicEffect`, buffers.
- `Xna/Content/ContentManager.cs`: PNG plus MonoGame's TextureProcessor steps in its own float order (magenta key, premultiply); fonts
  read from MonoGame's built `.xnb`; WAV; effects by name. A missing picture becomes 1x1 and is listed in `ContentManager.Missing`.
- `Xna/Game/Game.cs`: MonoGame's own `SortingFilteringCollection`, so components update and draw in its order; `Tick` = one fixed update
  of `TargetElapsedTime` and one draw; `GameWindow`, `GraphicsDeviceManager` (size changes go to the host through `Apply`).
- `Xna/Audio.cs`, `Xna/Input/`: MonoGame's state structs; `Keyboard.Source`, `GamePad.Source`, `AudioBackend.Current` set by the host.
- `Xna/Compat/Polyfills.cs`: the .NET 8 calls Unity lacks (`File.Move` overwrite, `TrimEntries`, `Enum.GetValues<T>`, `SHA256.HashData`).

**Changes to the copied game code so far** (keep this list; each is a place where Assets/Patria/Game differs from Legacy):
`Services/ImageFolders.cs` and `Services/ContentPaths.cs` read `Backend.ContentRoot` and `.png`; the polyfill calls in `Settings.cs`,
`SaveGame.cs`, `Pak.cs`, `LevelValidator.cs`, `Game2x4.cs`, `Game2x4.Looks.cs`, `Models/Models.cs`; `Program.cs` crash-log version line;
`Level.Stones.cs` `TickCount64` to `TickCount`.

**Later 2026-12-24, parity proven headless.** `Headless/Run` (`dotnet build Headless/Run -o Build/Headless`) is the copied game on the
XNA layer as a console exe: it takes the game's own flags (`--level`, `--start`, `--seconds`, `--script`, `--trace`, `--seed` ...).
`Build/` and `Saved/` are git-ignored.

- Same command on `Build/Headless/PatriaHeadless.exe` and on MonoGame's `PMGuanabo2x4\bin\Verify\PMGuanabo2x4.exe` with `--seed 7`:
  **identical traces** (`diff`, ignoring only the `frames ... ms apart` wall-clock lines) for a 6 s walk and a 40 s script through the
  square (`Right@0-12;Right,Space@12-13;Right@13-25;Up@25-27;Right,LeftShift@27-40`). Copies in `traces/`.
- Without `--seed` they differ, because `WaterStream` and `rnd` are seeded from the clock. Always pass `--seed` for parity.
- What it took: MonoGame's zero-time Update before the loop (`Game.Start`), MonoGame's own component ordering, and the whole of L2's
  art. The ground is built from every piece, so pictures missing west of the span meant no ground.
- `--pixel-parity <...Content/bin/DesktopGL/Content/Images> [--fix]`: our PNG decode plus TextureProcessor steps against MonoGame's xnb.
  445 of 452 were identical. The 7 others (JPG/BMP via PIL, one PNG whose colour chunks MonoGame's native importer reads otherwise) hold
  MonoGame's built pixels, listed in `Images/prebuilt.txt` (not processed again). `import_art.py` drops an entry when it recopies the
  picture; rerun `--fix` after.
- Saves, settings and the crash log go to `<repo>/Saved` (`Backend.DataRoot`), never `%LOCALAPPDATA%\Patria`. One crash line from the
  very first run was appended to `%LOCALAPPDATA%\Patria\crash.log` before this was fixed.

**The Unity side is written, not yet run** (the licence first):

- `Packages/manifest.json`: Input System 6.7.0, URP 17.7.0, uGUI 2.7.0 (the editor's bundled versions). `ProjectSettings/ProjectVersion.txt`.
- asmdefs: `Patria.Xna` and `Patria.Game` with `noEngineReferences` and unsafe code; `Patria.Host` (+ `Unity.InputSystem`);
  `Patria.Host.Editor`.
- `Assets/Plugins/SystemTextJson/`: System.Text.Json 8.0.5 (netstandard2.0) and its three dependencies.
- `Host/UnityGraphics.cs`: each DrawCall becomes a pooled Mesh drawn by one CommandBuffer, run at Present. Materials are cached by
  shader, blend, depth, cull and sampler. Effect values go in a MaterialPropertyBlock. Pictures upload lazily, RGBA32 linear.
  Conventions: XNA's top row is memory row 0 on every API (clip y flipped on OpenGL), and Present flips once. Viewport and scissor y
  carry over. Clip depth goes from XNA's 0..1 to reversed-Z or OpenGL by `_XnaClip`. Clear is a drawn triangle, so raw values stay raw.
  Sprites are never culled.
- Shaders (`Host/Resources/Shaders`): Sprite, Clear, Present (exact sRGB decode in a Linear project), Basic (MonoGame's Lighting.fxh),
  and Silkscreen and Water ported from the .fx files (pixel stage unchanged; SpriteEffect's matrix comes in `DrawCall.VertexValues`).
- `Host/UnityAudio.cs` (PCM to AudioClip, pooled AudioSources, MP3 songs by UnityWebRequest), `Host/UnityInput.cs` (Input System keys
  by name, pads with MonoGame's IndependentAxes dead zone; legacy Input fallback), and `Host/PatriaHost.cs` (boots in any scene, MonoGame
  fixed step, `Tick(n)`, IMGUI `Graphics.DrawTexture` of the back buffer).
- `Host/Editor/SliceSetup.cs`: menu Patria > Set up the slice / Build Windows player; batch: `-executeMethod Patria.Host.Editor.SliceSetup.BuildWindows`.
- `Headless/HostCheck`: compiles Xna + Game + Host against the editor's own DLLs (`D:\Unity\Editors\6000.7.1f1\Editor\Data\Managed`).
  **Builds clean.** The Input System branch is compiled only by Unity.

**Unproven until Unity runs** (check first, in this order): the picture shows the right way up; viewport and scissor; the colour exact
(compare a `--shot` with MonoGame's); the Input System key table; System.Text.Json loading under Mono/IL2CPP (a duplicate `Unsafe.dll`
is the likely trouble); audio pitch and pan against XNA's.

**Next:** a Unity `--shot` in the player to compare frames with MonoGame's (the game's own shot code reads back through `ReadBack`).
Then Step 2 of PLAN.md, the 3D church floor.

**Step 2 begun: the church as 3D faces from church.py's own numbers.** `tools/church3d.py` imports Legacy's `church.py` (never runs
its writers). It swaps `W(s, v, t)` for one whose points remember where on the building they are, and runs the six cards
BP780CHURCHFRONT is drawn from with their own seeds. Out come 13 wall faces (front, tower and its side, drum, espadaña, south wall,
three buttresses with their sides) and 828 marks lying on them (openings, coursing, stains, roots: the material for elevations, B).
Written to `Assets/StreamingAssets/Content/Church/church3d.json` (game space: X = DOOR_X + t, Y = GROUND - v, Z = s toward the camera),
plus `shots/church3d.obj`. Its camera too: at X = DOOR_X - 1230, eye 1600 from the portal, untilted, picture shifted (lens shift).
Proved: the faces projected back through an independently written shifted pinhole land within 0.05 px of church.py's drawing
(the 0.1 px rounding of `r1`). `shots/church3d_over_bp780.png` shows the outlines on BP780 itself.

What it means for the A/B question: the marks already sit on the faces in 3D. **B (elevations) need not be redrawn by hand.** The same
ops can be drawn again through a flat projection per face, (s, v) for the front and (t, v) for the south wall. Only the ballpen
renderer is needed, as a copy in this repo's tools (never the Legacy one, whose paths write into Legacy).

**Next in Step 2:** the ground pieces extruded from L2's walk lines with plane.py's depths, the same way (copy of plane.py, depths out
as JSON); then, once Unity runs, the camera and these meshes in a scene.

**Pixel parity, final:** after `--fix`, `PatriaHeadless --pixel-parity ...` reports **452 the same, 0 differ** (Release build, 11 s;
`traces/pixel_parity.txt`). Build the runner with `-c Release`. A `--pixel-parity` run once hung on exit, because `Environment.Exit`
was called inside the module initializer with an exit handler already registered; fixed in `Setup.cs`.

**2026-12-24 evening: Unity runs the game.** Licence active (Personal). First import compiled Patria.Xna/Game/Host/Host.Editor with no
errors, the Input System branch included; System.Text.Json loads, no duplicate Unsafe.dll. `SliceSetup.BuildWindows` (batch) made
`Build/Windows/Patria.exe` (Mono: VS 2022 lacks the C++ workload IL2CPP needs, FOR_FABIO 5). The player takes the game's flags.
Same `--level L2 --start 7000,492 --seed 7 --seconds 4 --hidden --shot ... --shot-at 3` in both builds:
**96.5% of pixels identical, 0.04% differ by more than 8, mean 0.07/255**. The remainder sits on animated things (the figure at
the doorway, a palm), so it is animation phase, not drawing. Right way up, colours exact. Shots in `shots/parity/` (`*_h.png`,
`diff_h.png`). `--hidden` in the host fixes the frame at 1366x768 as MonoGame does; without it each renders at its window size.

**B decided (elevations), and drawn.** `tools/church_elevations.py`: church.py's six cards run again with a flat lens per face. It keeps
the ops lying on that face; ops built in picture space, or on a corner line, go to their card's own face. Drawn by build.draw (imported).
Eight faces in `Assets/StreamingAssets/Content/Church/Elevations/*.png` + `elevations.json` (each face's rectangle). The west front
(tower, bells, espadaña, portal and leaf, pilasters, lichen), the south wall with merlons, buttress fronts and sides, tower side.
`shots/elevations.png`. Full run about 2.5 minutes.

**Next:** a Unity scene with the church built from church3d.json and these elevations, seen through church.py's camera (untilted,
lens shift), beside the game's frame; then the ground from plane.py.

**2026-12-24 night: too dark on screen, fixed.** Fabio saw the player darker than MonoGame. The game's frame was right (the parity
shots read it), but Present decoded sRGB for a target that never encoded it: IMGUI draws with sRGB writes off in a Linear project. Present
now decodes only when `GL.sRGBWrite` is on. New `--screen PATH` (at `--shot-at`) saves the window's own picture through ScreenCapture:
**byte-identical to the frame**, and 96.5% identical to MonoGame's as before. (A desktop grab of the window comes back blank on this Intel
GPU, which puts it on an overlay plane; use `--screen`.)

**The church as real faces.** `Assets/Patria/Host/Church3D.cs` + `Face.shader`: each plane in `elevations.json` is a quad carrying its
elevation, rendered through church.py's lens (`church3d.json` Camera: a point P lands at C + (P - C) 1600 / (1600 - Z) in world, so
s = 0 is 1:1) into a target the size of BP780. `UnityGraphics.Replace` swaps it in where the game draws BP780, so draw order, fades and
`Outside` stay the game's. On by default; `--church-flat` shows the picture, `--church-eye N` moves the eye N px east. Shots
`shots/church3d/three.png` (flat, 3D at rest, eye +400): at rest it lines up with the drawing. Open: the strokes read a little softer
and lighter than BP780's (1 px per unit on a face that comes 1.23x near, and double filtering); elevations at 2x next. The eye stays
still (EyeShift 0) until the plaza's ground is 3D, or the front slides off the flags as Front turns did on 2026-11-20.

**Solution.** `com.unity.ide.visualstudio` 2.0.29 in the manifest; menu Patria > Make the Visual Studio solution (or `-executeMethod Patria.Host.Editor.SliceSetup.MakeSolution`) sets VS 2022 as the script editor and writes `PatriaUnity.sln` (git-ignored, Unity regenerates it).
- `Assets/Patria/Host/Editor/PlainProjects.cs` (OnGeneratedCSProject) makes the generated projects plain C#: no Unity project type (VS without the Unity workload refused them, UpgradeLog.htm), 4.7.2 for the lookup, no System.IO.Compression shim (ZipArchive twice). `dotnet build PatriaUnity.sln` succeeds.

**2026-12-25: smooth and quicker to load.** Measured on L2's walk at 3840x2160 on the UHD 770: 19.7 ms a frame with a late one several times
a second, now 16.7 ms (worst about 19) after the first second.
- **The step was 17 ms.** Unity's `TimeSpan.FromSeconds` rounds to whole milliseconds; `Polyfills.Seconds` keeps the ticks. Never use
  `TimeSpan.FromSeconds` for a step. The player's trace is now the same as MonoGame's (41 lines differed: vx 168 for 169).
- `PatriaHost.Updates`: the nearest whole step each frame, so jitter never skips one and then doubles.
- The first window size is applied (`CreateDevice`), so the game opens at 85% of the desktop, not Unity's full screen. No MSAA: it only touched the
  final full-window quad. The scene's camera is off in the player (its clear cost about a tenth of the GPU; `ClearFlags.Nothing` is worse).
- `UnityGraphics.FinishClear`: a clear waits for the first draw, and black uses the GPU's own.
- `PictureCache`: decoded pictures (.pix), in `Library/PatriaPictures` for the editor and `StreamingAssets/Pictures` in a build (about 510 MB more).
  `--pixel-parity` checks them too: 452 the same, cache 0 wrong. Pictures go to the GPU as they load, not at their first draw.
- MonoGame is not DPI aware: its "4K" frame is 2560x1439 here, Unity's is 3840x2159, so their GPU loads do not compare.
- Open: one hitch of about 170 ms in the first second. The extra copy to the window costs about 5% of the GPU and was left.

**2026-12-25, later: the square and the church front in 3D (the short stretch Fabio asked to finish).** x 7200 to 9475: the ground a plane in
perspective, the church's faces on it, one light, Martí's shadow. On by default; `--flat` draws everything as MonoGame does (byte-identical
to the frame before this). `--church-flat` and `--church-eye` are gone.
- **The lens** (`Game/Level.Square.cs`, `SquareStage`): church.py's (1600 away, 588 over the ground), its eye 1230 west of the view's middle and
  going with it. There a line into the ground has exactly oblique.py's slant, so his tread is laid back on the plane with no new drawing, and
  his line (Z 0) never moves. It eases in over view middles 6300-7100, in the street, and out over 9475-9700, inside the church.
- **Drawn** by `Host/Square3D.cs` + `Stage.shader` (were Church3D, Face) in place of each picture's own draw (`UnityGraphics.Substitute`), straight
  into the frame at its own pixels. Order, fades and the threshold's cut stay the game's. Planks and near jamb are thrown on the faces.
- **What stands on it goes with its flag** (`SquareStage.Slide`): the people, pigeons, gargoyle, palm, two lamps. The houses still go by their Depth.
- **The light** stays put, upper left and before him. Behind him, his shadow ran along the flags' joints and read as one more. The shadow is his
  figure alone (`Level.DrawCast`) looked up along the light, no shadow map; it bends up the plinth and planks. His contact blot is at half.
- **Elevations at 2x** (`PRINT`, `SUPER` in `tools/church_elevations.py`), the same strokes printed finer.
- **Checked:** 3D and `--flat` traces identical over the square and through the door (planks, threshold, nave); 3840x2160 on the UHD 770
  16.7 ms a frame, worst about 22 after the first second. The headless runner's camera y is 1 px off the player's, in both modes.
- **Open:** the people, pigeons and things cast no shadow of the light yet (PLAN.md wants the people and pigeons); from far off the front looks
  wide, as a true lens has it; the nave is flat.

**2026-12-25: GO. Fabio: continue with the Unity plan** (the shadow decided it).

**Both games measured on the same stretch.** L2 from 7000,492, Right held to the church door, seed 7, 3840x2160 full screen, UHD 770, one at a time;
both end at 9389,457. MonoGame is `bin/Verify`, run DPI aware (`__COMPAT_LAYER=HighDpiAware`), or it draws 2560x1439. Task Manager's memory once
settled (it includes the GPU's, which has no memory of its own here):

| | MonoGame | Unity `--flat` | Unity 3D |
|---|---|---|---|
| Memory settled / peak | about 1.73 / 2.20 GB | 2.47 / 2.80 GB | about 2.57 / 2.98 GB |
| of it the GPU's | 1.18 GB | 1.24 GB | 1.34 GB |
| CPU, cores | 0.03-0.18 | 0.21-0.35 | 0.22-0.40 |
| GPU busy | 68-78% | 75-82% | 86-96% |
| Frame | 16.7 ms | 16.7 ms | 16.7 ms |

- The gap is mostly not the 3D (about 0.1 GB) but Unity's side: `Texture2D` keeps every picture's CPU pixels beside the GPU's copy. Likely most of it, not proven;
  only 19 places in the game call GetData. Next: let the CPU copy go after upload and read it back from the .pix when asked.
- At 4K the 3D leaves little GPU to spare on this machine: watch it as more becomes 3D.
- `Build/measure.ps1` (git-ignored) is the sampler. Compile outputs under `Headless/` are no longer tracked.

**2026-12-25, later: the people and the pigeons cast their shadows too** (PLAN.md, "Shadows on the 3D floor"), by the same light as Martí's.
- **How:** `Level.DrawCrowd` draws each one alone in a cell of one target (`Creature.DrawCasts`, `Level.BeginCaster`). Before the frame is begun
  `Square3D.DrawCrowd` + `Crowd.shader` throw each from the plane it stands on (its own depth, its own flag) onto the ground, into a mask kept over
  the world as seen (1.5 px a world px). The darkest is kept, so shadows crossing never add up. Only the shadows the view can see are made.
- Pigeons in the air cast too, softer and paler with height, gone at 400 up. Their drawn blot is at half on the square, as his is.
- **Checked:** `--flat` byte-identical to before; traces the same from 7000 to the church door; Martí's own shadow unchanged (door, walk, jump).
- **60 fps at the church door, really now.** The build before this missed frames there at 4K (about 17.2 ms, worst about 37, ten runs alternating),
  which the note above of 16.7 did not show. Now 16.7-16.8. His shadow is looked for only where he is in his square (`_CastBox`), and the others'
  lookup is only in the ground's own shader variant (`PATRIA_CROWD`). On the UHD 770, forced `[branch]` and code a pixel never uses both cost.
- `Build/try.sh BUILD:label ...` (git-ignored) times the door, one run at a time. Alternate the builds: the GPU's speed drifts by about 0.3 ms.
- **Open:** his shadow does not climb the people. (The lamps, the palm and the gargoyle: below.)
- **Next:** the CPU copy of each picture let go after upload (memory, above); then the nave in 3D.

**2026-12-25, later: the lamps, the palm and the gargoyle cast theirs; the gargoyle before the church; no Unity logo** (Fabio asked for all three).
- **The gargoyle** stands on the eye's side of the church's front, but was drawn before it, so from the west the wall covered its wing and
  tail. In 3D it is now drawn just over the front (`Level.StepSquare`). `--flat` keeps the old order: there they never meet.
- **The lamps** at the back were drawn behind the ground, which hid their feet. They stand on their flag now, over the ground and the palm.
- **Shadows** (`SquareStage.Standers`): each thrown straight from its own picture, the palm's leaning with it in the wind. The lamps' and the
  palm's run off the square's edge and climb the houses: a second mask over the fronts, looked up in `Shaded.shader`. The near lamp's crosses the flags.
  The gargoyle's climbs the church: neither moves, so it is printed once into the wall's picture (`Square3D.Print`, `Printed.shader`), free per frame.
- **The ground behind the church's front is not drawn while its door is shut** (`SquareStage.Shut`): no visible change, and it pays for the new shadows.
- **Splash off** (`SliceSetup.HideSplash`; Unity 6 allows it on Personal). `PatriaHost` shows two black frames before it loads, or the window
  waits in white. The game is on screen about 1 to 2 s sooner.
- **Checked:** `--flat` byte-identical at 7900 and 9200; traces the same from 7000 to the door and through it (planks, threshold, nave); 4K at the
  door and in the middle of the square 16.7 ms.
- **Measured on the UHD 770, not explained:** the ground through Stage.shader without `PATRIA_CROWD` is 2 ms a frame slower than with it, and the church
  with it 1 ms slower than without. Leave each as it is. Time with vsync off: with it on, a small cost only shows as missed frames.
- **Open:** the bollards and the railing close in front cast nothing. The houses still go by their Depth, so a shadow slides a little on them as the view moves.
  The door once open draws the ground behind it again: not timed.
- **Next:** as before, the CPU copy of each picture let go after upload; then the nave in 3D.

**2026-12-25, night: the pictures' CPU copies let go.** L2's square at 4K, measured as in the table above (12 s runs, old build and new):

| | Before | Now | MonoGame (from the table) |
|---|---|---|---|
| Memory settled | 2.59 GB | 1.79 GB | about 1.73 GB |
| Highest seen | 2.87 GB | 2.07 GB | about 2.20 GB |

- **How:** a picture of the content goes from its .pix straight into Unity's memory and on to the GPU (`PictureCache.Stored`, `Texture2D.CopyPixels`).
  When the game asks for its pixels (`GetData`) they are read from the .pix again, only the rows asked for, into the game's own array. What the game
  draws itself (`SetData`) still keeps its pixels, and a render target takes CPU memory only once it is read.
- **Cost:** 611 reads from the start to the nave, 0.36 s in all, nearly all while loading. In play, 1.3 to 1.5 ms a picture when a church plank gives (two each).
  A sheet of Martí's takes about 24 ms: anything that reads one in the middle of play would drop a frame (`ParticleEngine_Basic` reads its target's whole sheet).
  These are with the files already in Windows' cache; not timed from a cold disk.
- **Checked:** `--pixel-parity` 452 the same, cache 0 wrong, now also reading columns, rows and frames; frames identical at 7900 and 9200, 3D and `--flat`;
  traces the same there and from 9300 through the planks and the door into the nave.
- **Not checked:** 60 fps at 4K. Another copy of the game was open and shared the GPU. Nothing drawn per frame changed.
- `BuildWindows -player NAME` builds to `Build/NAME`, for when `Build/Windows` is open.
- **Next:** the nave in 3D.

**2026-12-25, later that night: the nave in 3D, and one moon in it.** The far wall, the roof, the columns and the moonlight. Fabio has not judged the look yet.

- **The room** (`Nave3D.cs`, shaders `Nave`, `NaveFloor`): an arcade with its thickness and its windows cut through, the side aisle behind it, the end walls, the
  sloping ceiling with its boards gone over the roof's fall, tie-beams. Its pictures are new, drawn by `tools/nave.py` with the ballpen of Legacy
  (`py -3 tools/nave.py NAME`, about 30 s a bay; `moon` writes the light's mask and `Church/nave.json`).
- **The columns** are round shafts turned from `BP794`'s own drawing, on square plinths that stand on the floor.
- **The lens** (`Level.Nave.cs`): as far as the square's (1600), its eye 254 over the floor. His line never moves. The threshold's wall parts the two lenses.
- **One moon**, behind the far wall, high to the left. The floor's pools, the beams, and what stands on his line all look back along the same light at one
  picture of the wall's openings (`moon.png`). Everything on his line casts in the pools, he too. The dark is each surface's own light: no filter over the frame.
  The light leans 0.4 east for 0.8 down: at 0.8 his shadow lay along the window bars' and could not be told from them.
- **The player's build ships the room's pictures compressed** (`Nave3D.Ship`, 32 MB): from the PNGs the start took a second longer.
- **Checked:** `--flat` byte-identical at 9200 and 15400; the square at 9200 byte-identical in 3D; traces the same in 3D and `--flat` through the planks and
  the door, at the fallen roof, at the great web and outside to the east. Start 2.8-2.9 s as before.
- **4K:** 16.7 ms at the door's inside, by the first column and at the fallen roof. With vsync on, so only that no frame is missed: the GPU was at 74-79 %, the
  build before at 70-72 %. Memory about 40 MB more.
- **Open:** the choir loft is still a card, as are the fallen ceiling, the roof jam, the tribune and the bell. The nave's old backdrop pictures
  (silhouettes, webs and benches behind) are not drawn in 3D. The old shafts leaned both ways; now all lean one way. The columns cast only a soft dark at their foot.
- `Build/shots_nave.sh`, `Build/try_nave.sh` (git-ignored) take the shots and the times.
- **Next:** Fabio's eye on it; then the choir loft.

**2026-12-26: Martí's head after his photographs** (Fabio's pick: B3, "wiry, tousled"). Bare forehead, higher rounder skull, loose hair, full moustache, the mosca.

- **`tools/marti/heads.py`** draws the three heads (profile, speaking, from behind) from one description; the heights are measured on the portrait with his arms
  crossed, the skull's depth is judged. The pen's have darker hair: at the photographs' light it shrank to grey. The face is still the drawn one.
- **`tools/marti/bake.py --install`** bakes all 44 rows in SEPIA, ETCHED and INK, the riders and the status portrait (about 12 minutes, 8 workers; 18 ran out of
  memory). `--pen` bakes the pen's alone. It works in `Build/marti`; the MonoGame repo and `Legacy/` are only read, so **the MonoGame game keeps the old head**.
- **`import_art.py` and `import_content.py` would bring the old head back**: run `bake.py --baked --install` after them.
- **Checked:** cells, grips, pads and spans the same in all three looks; headless traces the same from 7900 and 9300, and in INK; seen in the player in the square and the nave.
- **Not changed:** `MN012MARTI`, the poster `BP1190MARTIPOSTER` and the portraits the crowds carry.

**2026-12-26: the choir loft in 3D.** Fabio has not judged the look yet.

- **Its front is still `BP790`**, rail, beam, posts and web, on his line and unchanged. Behind it (`Nave3D.BuildLoft`): a deck of boards on joists back to the
  arcade, a row of posts at the arcade and one between with their beams, and the side that looks down the nave, its balustrade seen edge-on as he goes under it.
  Its pictures and numbers are `tools/nave.py`'s (`loft_deck`, `loft_side`, `loft_post`; `LOFT_*` in `nave.json`).
- **The deck stops the moon.** The first window's light falls on it, and only what goes between the broken boards (`DECK_HOLES`, `moon_deck.png`) comes down:
  thin shafts, and a pool broken by the joists. The room and the floor under it are darker too. So the pool there is smaller and dimmer than it was.
- **The beams' pass** is not run where the floor is drawn over it, and looks at the deck only under it: at first it did so over the whole view, and with a sprite
  bake running beside it that build was about 1 ms slower than the one before. The picture is the same.
- **Checked:** `--flat` byte-identical at 10120, the square at 9200 byte-identical in 3D; traces the same in 3D and `--flat` through the planks and the door, and under
  the loft both ways. Far down the nave the walls differ from before by 2 levels of 255 at most. 4K 16.7 ms inside the door and under the loft (vsync on). Start 3.0 s, as the build before beside it.
- **Seen once, not explained:** a player crashed inside Unity while reading the frame back for a `--shot` (`AsyncGPUReadback.Request`, from `UnityGraphics.ReadBack`,
  which this did not touch), with four players and a sprite bake running. Not again in 22 runs. The dump is in `%LOCALAPPDATA%\Temp\Patria\Patria\Crashes`.
- **Open:** the fallen ceiling, the roof jam, the tribune and the bell are cards. Fabio's eye on the nave and the loft.

**2026-12-26, later: the fallen ceiling, the jammed roof and the tribune in 3D.** Fabio has not judged the look yet.

- **Their drawn fronts are still the game's** (`BP795`, `BP847`, `BP797`), on his line and unchanged. Behind each, 300 deep (`Nave3D.BuildFallen`): the ceiling's coffered west face and
  the rubble's slope laid back; the jam's two ragged sides, the end of its tie-beam, and another throw of rafters and rubble behind; the tribune's sides, a rail along its west one.
  Their pictures and numbers are `tools/nave.py`'s (`heap_side`, `heap_slope`, `jam_side`, `jam_back`, `tribune_side`; `Fallen` in `nave.json`).
- **Order:** drawn at the first thing in the world's batch that is not ground, so over the floor and under the chest, the webs and him.
- **The moon** falls on the new sides (`NAVE_MOON` in `Nave.shader`), no longer on the three fronts, which are turned from it. Their shadows are thrown from their whole depth
  (`Level.DrawNaveFigures`), and the floor behind his line under the jam is dark (`UnderJam` in `NaveFloor.shader`). So the pool that lay under the jam is gone.
- **Checked** (`Build/check_fallen.sh OLD`, git-ignored, a minute): `--flat` byte-identical at 11780, 14300 and 17480; 3D byte-identical to the commit before at 9200 and 10120; traces the same in 3D and
  `--flat` past the chest to the ceiling, over it from the east, under the jam and by the tribune. 4K 16.7 ms by the ceiling and by the jam, as the build before (vsync on; GPU 81 % by the jam, 79 % before).
- **Open:** the beams in the air still go through the three. The bell, the benches and the rubble piles are cards. Fabio's eye on the nave, the loft and these.

**2026-12-26, later: the bell and the benches in 3D.** Fabio has not judged the look yet.

- **The bell** (`Nave3D.DrawBell`) is turned along its axis like the columns, a little behind his line (66), in place of `BP800`, whose mouth was painted over its front. Its mouth shows only
  from the east, its headstock is a block. Same strokes, drawn apart: `bell_side`, `bell_mouth`, `bell_yoke`.
- **The benches** (`Nave3D.DrawPews`), all three piles: `BP801` stays on his line; behind it each bench has its seat, 90 deep, its ends and its far legs, from the bottom one up (`pew_seat`, `pew_back`).
- **Shadows** from their depth too (`Level.DeepInNave`). The moon falls on the seats, under the loft only through its broken boards.
- **Fixed:** the east sides of the jam and the tribune took the moon, whose light goes east; now they do not, and the end of the jam's beam is dark.
- **Checked** (`Build/check_pews.sh OLD`, git-ignored): `--flat` identical at 9780, 10780 and 15400; traces the same in 3D and `--flat` from the loft to the chest, and round the pile at 15300;
  4K 16.7 ms by the loft's pile and by the bell, as the build before (vsync on).
- **A shot can land a frame off** when several players run together, so one build can differ from itself: before believing a difference, take each shot again.
- **Open:** the rubble piles are cards; the beams in the air go through what stands in the nave. Fabio's eye on the nave, the loft and all that is in it.
