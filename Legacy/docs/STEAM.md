# STEAM

What Patria needs to be sold on Steam, written 2026-11-11. These are release infrastructure items, built alongside authoring and testing. Replacing borrowed art, audio and fonts is out of scope here; it is handled separately, later.

Status: section 1 built 2026-11-11 (`Controls.cs`), keyboard path verified by headless runs, the pad not yet tried with a controller in hand. Section 2 built 2026-11-11 except the Steam overlay pause (section 4). Section 3 built 2026-11-11 (`tools/ship/publish.ps1`), run headless on L1 and L4, not yet played by hand from the published folder. Section 5 built 2026-11-11: the menus in both languages, and the in-world text in English through `Content/English.json` (a first pass, for Fabio to correct); the Steam language (section 4) is open. Section 4: only the Steam Deck check is done (2026-11-11, from scaled shots); the Steamworks.NET work waits for the app id. Section 6 not started. Section 7 (release strategy) written 2026-12-02, a proposal awaiting Fabio's decision.

## 1. Controls: keyboard and controller

**Today:** 61 direct keyboard reads across 12 files (`UserControlledSprite*.cs`, `Game2x4.cs`, `MenuList.cs`, `ChapterMap.cs`, `Level*.cs`). The only gamepad read is Back for pause (`Game2x4.cs:487`). A controller cannot play the game.

**Build:**

- One `Input` service with named actions: Move, Run, Jump, Crouch, Grab, Use, Kick, Punch, Stone, Pause, menu Up/Down/Confirm/Back. Each action is bound to keys and pad buttons. `Held(action)` and `Pressed(action)` replace every `IsKeyDown(Keys.X)`.
- All 61 sites go through it. `MenuList` and `ChapterMap` take the service instead of a `KeyboardState`.
- The headless rig (`--hold`, `--tap`, scripted steps, `Game2x4.cs:1113`) injects at the same seam, so test runs keep working.
- Stick dead zone; full tilt runs, part tilt walks.
- The controls page (`Strings.ControlRows`) is generated from the bindings and shows keys or buttons depending on the last device touched.
- Debug keys go behind a dev flag: Q (console), F4 (colour temperature), A toggling rain (`Level.cs:1161`, the same key as grab).
- Later, optional: a rebinding screen, rumble.

**As built:**

- `Controls.cs` holds the `Act` enum, the key and pad bindings, and `Controls.Read`, called once a frame from `Game2x4.HandleInput` after the scripted keys are merged in.
- The controls page is a hand-written three-column table in `Strings.ControlRows` (keys, pad, action), not generated from the bindings; a row with an empty side is hidden for that device.
- The four pitch actions (Z, X, C, V) have no pad button.
- Q (console) works only in a Debug build or with `--dev`. F4 stays as it was until the options menu takes it over. The rain toggle on A was already commented out.
- Pad extras beyond the table: Start also confirms in menus, Back also pauses and is the only pad button that quits from the title.
- Not built: rebinding, rumble, button glyphs (prompts are text).

**Controllers covered:** MonoGame DesktopGL reads pads through SDL, which covers Xbox, PlayStation and Switch pads. Steam translates the rest into a standard pad, so the Steam Input API is not needed.

**Proposed pad layout (Fabio to confirm):**

| Action | Keyboard today | Pad |
|---|---|---|
| Move / crouch / climb | Arrows | Left stick or D-pad |
| Run | Shift | Full stick tilt, or RT with the D-pad |
| Jump | Space / Up | A |
| Grab, use, pick up (one hands key since 2026-11-19) | A (hold) | X or RB (hold) |
| Kick / Punch | S / F | B / Y |
| Throw | D (hold, release) | LB (hold, release) |
| Pause | Esc | Start |
| Menu confirm / back | Enter, Space / Esc | A / B |

## 2. Options, settings, pause, crash log

- **Options menu:** there is none; window size and full screen are F-keys only. It needs music volume, effects volume, full screen, language, and the controls page. Reached from the title and the pause menu.
- **Settings file:** `%LocalAppData%\Patria\settings.json`, beside the save, written the same way `SaveStore` writes (temporary file, then move).
- **Pause:** on focus loss, on the Steam overlay opening, and on a controller unplugging.
- **Crash log:** `Program.cs` has no error handling. Wrap `game.Run()` and write the exception to `%LocalAppData%\Patria\crash.log`.

**As built:**

- `OptionsMenu.cs`: MUSIC, EFFECTS, FULL SCREEN, BACK. OPTIONS sits above CONTROLS on the title and pause menus; CONTROLS stays its own line. Every change applies and saves at once.
- `Services/Settings.cs` writes `settings.json`. A `--level` or `--scene` run neither reads nor writes it unless `--settings <path>` names one, so test runs and shots always use the defaults.
- Volumes go to `MediaPlayer.Volume` and `SoundEffect.MasterVolume`. Sound is switched off in the build (`PlayBackgroundMusic = false`), so they have not been heard.
- F11 and Alt+Enter also save the full screen choice; the game starts in full screen when it was left that way.
- A chapter pauses when the window loses focus or the pad comes unplugged (`LostTheHand`), never in a headless run. Neither has been tried by hand.
- `Program.cs` appends to `crash.log` and exits with code 1; under a debugger it does not catch. `--crash x` throws on the first frame to prove it, `--crash-log <path>` moves the file.
- F4 (colour temperature) is still a key only, not saved. Fabio, 2026-11-11: leave it so for now; the look is decided later.

## 3. Release build

- **Self-contained publish** for win-x64, so players need no .NET install. One publish script.
- **Pin MonoGame** to an exact version instead of `3.8.*` (3.8.6.1 is what resolves today).
- **Rename:** the exe and product are still `PMGuanabo2x4` / "Alkaloid Mare's Nest"; they become Patria.
- **Compression:** `Content.mgcb` has `/compress:False` and the output is 1,307 `.xnb` files, 1.87 GB. Turn it on and measure size and load time before keeping it.
- **JSON pak:** levels, scenes, items, chapters and rig/anim tables ship as 19 plain-text files. At publish, pack them into one compressed, scrambled `.pak`, read through one file-opening seam (`LevelSerializer`, `Scene`, `AnimationTable`, `ChapterMap`, `Backpack` and the other JSON readers call it). Debug builds keep loose files so the level tools work as now. The key lives in the exe: this stops Notepad, not a determined person.
- **Images stay `.xnb`.** Anything the game can draw can be extracted; no shipped game prevents it.
- **Licence notices:** a credits file for MonoGame, SDL2, OpenAL Soft, NVorbis and the OFL fonts.

**As built:**

- `pwsh tools/ship/publish.ps1` writes `publish/Patria` (ignored by git): self-contained win-x64, `Patria.exe`, 1,512 files, 0.37 GB. It takes about 100 seconds the first time and 17 after. `-Loose` skips the compression and the pak.
- MonoGame is pinned to 3.8.6.1. The mgcb tool in `.config/dotnet-tools.json` was already pinned, at 3.8.5.1.
- Rename: the product and file description are Patria in every build. The exe is `Patria.exe` only in the published build (`-p:Ship=true`); the dev exe stays `PMGuanabo2x4.exe`, the name the tools and notes launch. Namespaces, the project folder and the window title are unchanged.
- Compression: `Content.mgcb` stays `/compress:False`, so dev builds are as they were. The script builds the content a second time, compressed, into `publish/content` (0.30 GB, kept between runs) and puts that copy in the published folder. Measured: 1.91 GB to 0.37 GB; a warm load of L1 or L4 is 0.3 to 0.5 seconds slower. Kept.
- JSON pak: `Content/patria.pak`, 85 KB, holds the 25 JSON files (levels, scenes, characters, chapters, items, anim and rig tables) as a zip with its bytes scrambled. `ContentPaths.ReadText` and `ContentPaths.Exists` are the seam every reader calls; a pak beside the exe wins, otherwise the loose files as before. With a pak, the game writes no `.error` or `.warnings` files beside the content.
- The crash log of a published build has file names and line numbers (the symbols are inside `Patria.dll`), with paths relative to the project.
- `Licenses/` ships beside the exe: `THIRD-PARTY-NOTICES.txt` and the licence texts of MonoGame, SDL2, OpenAL Soft, NVorbis and .NET. Metal Mania's stays in `Content/Fonts`.
- `Content/Characters/*.json` was never copied to the build output; it is now.

## 4. Steam integration and copy protection

- **Library:** Steamworks.NET. `steam_appid.txt` in dev builds only.
- **Ownership check:** call `SteamAPI.RestartAppIfNecessary(appId)` at startup, then `SteamAPI.Init()`; exit if Steam is not running or the account does not own the game. A copied folder then does not start on a PC without an owning account.
- **Why not Steam's DRM wrapper:** Valve's docs say it does not support .NET executables and point to `RestartAppIfNecessary` instead.
- **Limits:** a Steam emulator defeats the check. No protection holds, and there is nothing US-specific to add technically. Heavier DRM costs money and mostly hurts paying players, so stop here.
- **Legal side (US):** register the copyright with the US Copyright Office; send DMCA takedowns to sites hosting copies.
- **Per frame:** `SteamAPI.RunCallbacks()`; pause when the overlay opens.
- **Steam Cloud:** Auto-Cloud pointed at `%LocalAppData%\Patria`. No code.
- **Optional:** achievements (pages found, chapters finished), a Steam Deck check at 1280×800.
- Headless runs (`--level`) skip Steam entirely.

**Steam Deck check, 2026-11-11 (no Deck in hand; done from shots scaled to 1280×800):**

- The game always draws at 1366×768 and scales into the window, so on the Deck it shows at 1280×720 with a 40-pixel bar above and below, and every screen keeps its layout. Scale: 0.937.
- Valve's text rule: no character under 9 pixels tall at 1280×800, 12 recommended. Capital heights on the Deck, from the fonts' own metrics: captions 14.6; menu lines 13 and up; controls page back line 12.9; item lines, pages, card dates and epigraphs 11.2; map card hints 10.3; HUD counts 10.1; Tropic of Cancer 9.3.
- Under the floor: the country names on the chapter map were 8.7 and are now 9.5 (scale 0.42 to 0.46 in `ChapterMap.cs`). The old credits lines on the Game Over screen (About font, 7.5) are still under it.
- Not a size matter, but seen in the same shots: DOMINICAN REPUBLIC (and REPÚBLICA DOMINICANA) sits on the map's hatching and is hard to read at any size. Moving its `Lat` north in `Chapters.json` would put it on clean ochre; left for Fabio.
- Input: every menu and the whole game answer the pad, nothing asks for typed text, and there is no launcher. Prompts are text (A, B, X, Y, RB, LB, START), which match the Deck's button names; Valve asks for glyphs that match the device, and text may or may not satisfy a reviewer. The four pitch actions have no pad button (section 1), which a reviewer would count against "all functionality on the default controller configuration" if they stay in the game.
- Not checked, and only a Deck or Valve's review can: that it runs under Proton, holds 30 frames a second, and how the 85%-of-desktop starting window behaves there. Valve's pages give no supported way to detect a Deck yet, so the game does not start in full screen by itself on one.

## 5. Spanish

`Strings.cs` is English constants only. Turn it into a table per language, chosen in the options menu, defaulting to the Steam or system language. Check every font has the accented characters and ñ, ¿, ¡.

**As built:**

- `Strings.cs` holds each menu line as English beside Spanish; `Strings.Use("en" | "es")` switches, and menus read their labels each frame, so the change shows at once.
- OPTIONS has a LANGUAGE / IDIOMA row, saved as `Language` in `settings.json`. Until the player chooses, a Spanish system gets Spanish and any other gets English. The Steam language is not read yet; that comes with section 4.
- A `--level` or `--scene` run is in English unless `--lang es` or a `--settings` file says otherwise, so shots and traces do not depend on the PC.
- Fonts: Metal Mania, Bahnschrift and Times New Roman all have every character in the ranges the spritefonts declare (32–126, 160–255), which covers the accents, ñ, ü, ¿ and ¡.
- Seen in Spanish by shots: title, options, controls page, chapter map, pause menu. The Spanish wording is a first pass for Fabio to correct.
- The text in the world (item names and lines, diary pages, film captions, level hints, chapter dates and epigraphs, country names) stays written in Spanish where it was: `Items.json`, `Chapters.json`, the level files and the scenes. `Content/English.json` holds the English of each line, keyed by the Spanish line exactly as written; `Strings.World` looks it up when the language is English. Fabio decided 2026-11-11 that an English player reads all of it in English, the diary included.
- The table has 95 lines, a first pass for Fabio to correct. The diary lines are translated afresh, not taken from a published translation. Place names stay as Martí wrote them (Cabo Haitiano, Cueva de Juan Ramírez).
- A line with no entry is shown in Spanish, and a run with `--trace` writes `no English: ...` for it. So when a Spanish line is edited, or a new one is written in `tools/levels`, its entry in `English.json` has to follow. The test chapters (L21–L25) have no entries.
- The trace still writes a caption in Spanish, as written, in either language.
- Seen in English by shots: the chapter card (L2, L4), a level hint (Lola at the balcony, the longest line, which fits the band), a film caption, and the film caption again from the published build, where the table is in the pak. The jolongo page and the chapter map in English were seen in the Steam Deck check (section 4).
- The F4 toast and the old credits lines on the Game Over screen are still English only.

## 6. Steamworks account and store page

Fabio's side, and it can run in parallel with everything above.

- Steamworks account, $100 fee per game, tax and bank details.
- A Coming Soon page live at least two weeks before release. Valve reviews the page and the build.
- Guides disagree on a 21- or 30-day wait after paying the fee; check Steamworks.
- Capsule art, screenshots, trailer.
- The content survey, including the generative-AI section (it covers content players see; how to answer for the script-drawn art and AI-assisted text is Fabio's call).

## 7. Release strategy

Written 2026-12-02, when Fabio asked whether the chapters could come out over time, as updates or expansions. This is a proposal; nothing here is decided until he says so.

**Updating is not the obstacle.** Steam updates games by itself and installs DLC with a checkbox. The levels are JSON and images, so a new chapter is ordinary content in a normal update; no plugin system is needed. The real question is whether players want to play a linear story in parts.

**The three ways:**

- **Episodes** (each chapter, or group of chapters, sold separately, or a season pass). Telltale, Life is Strange and Kentucky Route Zero did this; KRZ's episodes took seven years and its players complained about the waits. For one person it is the worst fit: every episode is a small launch with its own marketing and reviews, and each wait loses players. Not recommended.
- **Early Access** (sell the first chapters now, add the rest as free updates, then 1.0). It brings money and testing sooner, and the chapters marked "not play-tested" would meet real players. Against it, for a story game:
  - Most people play a story once. Someone who plays the first chapters in Early Access rarely comes back for the rest.
  - Steam's one big launch push is spent on an unfinished game; 1.0 gets a smaller second one.
  - Reviews of the unfinished version stay on the store page.
  - Saves would have to survive new chapters: Continue has to lead into a chapter that did not exist when the save was written.
- **One complete game, possibly shorter, with a free demo now.** Recommended.

**The recommended plan:**

1. **A free Steam demo** of the opening, entered in a **Steam Next Fest**. It brings feedback and wishlists without spending the launch. The slice to choose:
   - L1 and L2, ending at the Nordstrand's helm as she sails for Cuba (a natural cliffhanger), or
   - L1 to L3, ending on Cuban ground.
2. **The 1895 road shipped complete.** Since 2026-12-10 all 14 chapters are authored and none is a placeholder (`CHAPTERS_PLAN.md`; on 2026-12-04 Arroyo Hondo was folded into L7 and Hato del Medio into Baraguá y el Cauto). The sketch below was written when 5 were placeholders (L6, L9 to L12); each has since been built as a full chapter. Some chapters could still become short beats instead of full chapters: a film like the Sailing film, or the map with a diary page and the card's epigraph. The road still runs to Dos Ríos and on to Havana and the Quinta, and the full chapters get the work. Which chapters stay full is Fabio's choice. A first sketch:

   | Chapter | Full chapter or short beat? |
   |---|---|
   | L6 Loma de Pavano | could be a beat (the night, "La noche bella no deja dormir") |
   | L9 La Mejorana | full: the three leaders meet |
   | L10 Baraguá y el Cauto | could be a beat, or one short scene at the river |
   | L11 Dos Ríos | full (authored 2026-12-10, `l11.py`): the end of Martí's road, on the unfinished letter |
   | L12 La Trocha | full (authored 2026-12-08, `l12.py`): Maceo crosses and meets Gómez, handing the road to him |

3. **Expansions after launch:** the other eras from the first Patria plan (`PATRIA.md`), each a story complete in itself, sold as paid DLC or as a second game. Players pay for a new story gladly; they resent buying the middle of one.

## Order

1. Input service and controller support (section 1). The largest code change, and worth having early so play-testing happens on a pad.
2. Options menu, settings file, pause on focus loss, crash log (section 2).
3. Release publish: rename, pin, compression, JSON pak (section 3).
4. Steamworks.NET (section 4). Needs the app id from the Steamworks account.
5. Spanish (section 5).
6. Store page and review (section 6), whenever Fabio starts it.
7. Demo and Next Fest (section 7), once the demo chapters are play-tested and the store page is up.

## Sources

- [Steam Direct (Valve)](https://partner.steamgames.com/steamdirect)
- [Steam DRM documentation (Valve)](https://partner.steamgames.com/doc/features/drm)
- [Steamworks.NET SteamManager notes](https://steamworks.github.io/steammanager)
- [Steam Deck recommendations (Valve)](https://partner.steamgames.com/doc/steamdeck/recommendations)
- [SDL and Steam Input (SDL forum)](https://discourse.libsdl.org/t/sdl-and-steam-input/38082)
- [MonoGame and Steam Deck (MonoGame forum)](https://community.monogame.net/t/monogame-and-steam-deck/17826)
- [Steam AI disclosure on store pages (VGC)](https://www.videogameschronicle.com/news/steam-pages-will-now-disclose-which-games-use-ai-generated-content/)
- [Valve's AI policy update (PC Gamer)](https://www.pcgamer.com/valve-updates-its-steam-policy-on-ai-so-it-can-release-the-vast-majority-of-games-that-use-it)
