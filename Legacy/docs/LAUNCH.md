# LAUNCH

Everything to do, in order, to take Patria from today to a release on Steam, written 2026-12-02. It covers the company, the legal protection, Steamworks, the demo, the game and the launch. The technical details live in `STEAM.md`; the release strategy is its section 7. Replacing borrowed content is handled separately, as `STEAM.md` says. Phase 7 (2026-12-22) covers consoles, and why the game stays on MonoGame for them rather than moving to Unity.

This is not legal or tax advice. The costs are US figures as of 2026 and change; check each one where it is paid. Steps marked **(code)** are work Claude can do in the repo; the rest are Fabio's.

## Phase 1. The name and the company

1. **Check the title.** Search "Patria" on the USPTO trademark search (tmsearch.uspto.gov) in classes 9 (software) and 41 (entertainment), and on the Steam store. If another game or a live trademark in those classes uses it, choose the final title now, before anything carries the name.
2. **Choose the company name** and check it is free in your state's business registry. It can differ from the game's title.
3. **One hour with a lawyer** (optional, strongly advised). Bring this list. Ask about: the LLC in your state, the trademark filing, the assignment of the game's rights to the LLC, and the AI disclosure in the copyright registration.
4. **Form a single-member LLC** in your home state: file the articles of organization with the state. Use a registered agent service (about $50 to $300 a year) so your home address is not the company's public address.
5. **Write an operating agreement**, even for one member. A template is enough.
6. **Get an EIN** from the IRS at irs.gov. Free, online, minutes.
7. **Open a business bank account** in the LLC's name. Keep the game's money and costs only there.
8. **Check for a local business licence** in your city or county, if it asks for one for a home business.
9. **Assign the game to the LLC:** a short signed document transferring the copyright in Patria (code, art, text, music) from you to the LLC. From then on the LLC owns the game.
10. **File the trademark** for the final title, with the LLC as owner, on an "intent to use" basis (it can be filed before release). About $350 per class; classes 9 and 41.

## Phase 2. Steamworks

11. **Open the Steamworks account** at partner.steamgames.com as the LLC, not as yourself.
    - Pay the $100 Steam Direct fee (Valve returns it after the game makes $1,000).
    - Do the tax interview with the LLC's EIN (form W-9), the bank details and the identity check.
    - Answer the EU trader question as a trader; the details Steam shows are the LLC's and the registered agent's.
    - Steam gives an **app id**. The waiting period before a release can happen starts here (about 30 days; check the exact rule in Steamworks).
12. **Steamworks in the game (code).** `STEAM.md` section 4: Steamworks.NET, the ownership check, `RunCallbacks`, pausing when the overlay opens, the Steam language, Steam Cloud. Achievements are optional.
13. **Create the demo app** in Steamworks: a demo is its own app id, attached to the main game.

## Phase 3. Store page and demo

14. **Make the store page material:**
    - capsule images in every size Steam asks for,
    - at least five screenshots,
    - a trailer,
    - the description in English and Spanish,
    - the content survey, including the generative-AI section.
15. **Submit the Coming Soon page** for Valve's review and make it live. Wishlists start counting from here, so the earlier the better. It must be live at least two weeks before release.
16. **Choose the demo slice** (`STEAM.md` section 7): L1 and L2, ending at the Nordstrand's helm, or L1 to L3.
17. **Play-test the demo chapters by hand,** on keyboard and on a pad, from the published build (`pwsh tools/ship/publish.ps1`). Before publishing, take out the mouse pointer shown for development (`IsMouseVisible = true` in `Game2x4.cs`, marked DEV ONLY).
18. **Upload the demo** with SteamPipe **(code: the upload script)**, submit it for review, and release it.
19. **Register for the next Steam Next Fest** in Steamworks. Registration closes weeks before each festival (they run in February, June and October); the game must not be released yet.
20. **Run the Next Fest week:** watch the demo's reviews and feedback, and gather what to fix.

## Phase 4. Finish the game

21. **Decide section 7 of `STEAM.md`:** which placeholder chapters become full chapters and which become short beats.
22. **Author the remaining chapters** and play-test each by hand, start to end.
23. **Replace the placeholder art with your drawings** where it is AI-made or script-drawn (Martí's parts first). Hand-made work is what copyright protects best (step 28).
24. **Fix what the demo and Next Fest taught.**
25. **Finish the English** in `Content/English.json` and correct the Spanish menus (`STEAM.md` section 5).
26. **Check it on a Steam Deck** if one is at hand, or submit for Valve's Deck review (`STEAM.md` section 4).

## Phase 5. Release

27. **Release:**
    - Set the date on the store page.
    - Upload the 1.0 build **(code: the same SteamPipe script)** and pass Valve's build review.
    - Launch.
    - Post the launch as a Steam event on the store page.
28. **Register the copyright** with the US Copyright Office (copyright.gov, about $45 to $65), with the LLC as the claimant. Do it within 3 months of release, so the stronger legal remedies apply from day one. Disclose any AI-generated material and claim the human-made work: your drawings, the writing, the code, and how everything is selected and arranged.

## Phase 6. After launch

29. **Patches** as players report problems, through the same upload script.
30. **Copies:** if a site hosts the game or your art without permission, send it a DMCA takedown notice. The registration (step 28) and the trademark (step 10) are what give these force.
31. **Taxes:** keep the game's records in the LLC's account; pay estimated tax each quarter on what Steam pays out. An accountant for the first year's return is worth it.
32. **Expansions:** the other eras from `PATRIA.md`, each a complete story, as paid DLC or a second game (`STEAM.md` section 7).

## Costs, roughly

| Item | Cost |
|---|---|
| LLC filing | about $50 to $500 once, by state, plus any yearly fee (California at least $800 a year) |
| Registered agent | about $50 to $300 a year |
| EIN | free |
| Lawyer, one hour | about $200 to $500 |
| Trademark, 2 classes | about $700 |
| Steam Direct fee | $100, returned after $1,000 in revenue |
| Copyright registration | about $45 to $65 |

## Phase 7. Consoles: PlayStation, Xbox, Nintendo

Written 2026-12-22, when Fabio asked what moving the game to Unity would take, so that it can also come out on PlayStation, Xbox and Nintendo. **Conclusion: stay on MonoGame.** MonoGame already runs on all three consoles. A move to Unity means rewriting most of the engine side of the game, costs a Unity Pro licence, and adds nothing for Steam. Nothing here is decided until Fabio says so.

### The code as measured on 2026-12-22

| | |
|---|---|
| Game code | 231 C# files, about 63,000 lines, on .NET 8 and MonoGame 3.8.6.1 DesktopGL |
| XNA types in game logic | `Vector2` 2,711 times, `Rectangle` 1,478, `MathHelper` 628. They run through every creature, every physics pass and every collision. |
| Drawing | Immediate-mode `SpriteBatch` everywhere: 560 `Draw(` calls, 53 `Begin`s, 23 render targets, 644 `Texture2D` references. Textures are built or read on the CPU with `GetData`/`SetData` in 26 files (fire, water, night, splinters, depth cuts, contact rows). |
| Shaders | 3 HLSL effects (`Water.fx`, `Silkscreen.fx`, `Breeze.fx`) and 4 `BasicEffect` 3D uses (`ReliefPicture`, `LampModel`, `RolledSkin`, `Level.Turns`) |
| Architecture | `Game2x4 : Game`, with `Level`, `StatusMenu` and the other components on `DrawableGameComponent`. A fixed 1/60 s step, and one `ContentManager` per chapter, unloaded at the end of each chapter. |
| Content | About 2,930 PNGs (785 MB of source images), 70 WAVs, 7 spritefonts. Levels, rigs, scenes and items are plain JSON. |
| Test rig | 27 command-line flags (`--level`, `--script`, `--turbo`, `--shot`, `--hidden`, ...). The playtest, inspect, sweep and strip tools launch the exe through them, and about 59,000 lines of Python write the JSON the game reads. |

### What a move to Unity would involve

The game logic is C#, so Unity looks easy. It is not: Unity has no `SpriteBatch`, no `Game` loop and no `ContentManager`, and those are the parts this game is built on.

| Layer | Work in Unity |
|---|---|
| Math types (`Vector2`, `Rectangle`, `MathHelper`, `Color`) | **Small.** MonoGame's source is MIT-licensed, so these types can be copied in and the logic left untouched. |
| Physics, creatures, beats, level loading | **Medium.** The logic carries over, but every `Update(GameTime)` / `Draw(SpriteBatch)` pair has to be reconnected to Unity's update loop. |
| Rendering: 560 draw sites, render targets, blend and sampler states, the water-over-the-frame pass, the native-resolution frame | **Large.** Either rebuild everything as GameObjects and SpriteRenderers, which reorganises the whole game, or write a `SpriteBatch` replacement on Unity's low-level drawing, which keeps the code but gives up most of what Unity offers. |
| The 3 shaders and the BasicEffect 3D | **Medium.** Rewritten as Unity shaders, the look matched by eye. |
| Runtime textures (`GetData`/`SetData` in 26 files) | **Medium.** Each moves to Unity's own texture-pixel calls. |
| Content (64 `Content.Load` calls, per-chapter unloading) | **Medium.** Moves to Unity's asset loading; the import of 2,900 images is set up again. |
| Audio and input | **Small to medium.** `Controls.cs` is already one seam for input. |
| JSON | **Medium.** Unity does not include System.Text.Json, which all 11 file types use, and `CharacterConverter` uses reflection, fragile under Unity's IL2CPP console compiler. |
| Headless rig and its tools (`--script`, `--turbo`, `--shot`, traces) | **Large and easy to forget.** The playtest, inspect and sweep skills depend on it; all of it rebuilt on Unity's batch mode. |
| C# language | **Small.** No C# features newer than Unity's current C# 9 except 4 `required` members. Unity's move to modern .NET (C# 14) is planned for Unity 6.8 and still experimental. |

**Cost of the move:**

- **Time:** about 4 to 9 months of porting with no new chapters, plus a long regression pass on feel: every rope, pool, climb and light re-checked against how it plays now.
- **Licence:** consoles need **Unity Pro**; Unity Personal cannot build for PlayStation, Xbox or Switch. Pro is a 12-month commitment per seat, about $1,800 a year in 2024 (check today's price), with no indie discount for console work.
- **Steam:** Unity adds nothing; the plan in `STEAM.md` already works on MonoGame.

### The MonoGame route

- **MonoGame already supports consoles.** The PlayStation 4/5, Xbox and Switch code lives in private repositories that open once a platform holder approves the developer:
  - PlayStation: register as a PlayStation Partner, then request access in their PS4 and PS5 forums.
  - Xbox: join ID@Xbox, then email idsetup@xbox.com to request Xbox developer verification.
  - Nintendo: through the Nintendo developer portal. Switch 2 is not confirmed in MonoGame's official docs; ask there.
- **Track record:** Stardew Valley, Celeste and Axiom Verge are among the well-known games that reached consoles on MonoGame, XNA or FNA. Several porting studios specialise in these ports.
- **NativeAOT:** MonoGame has moved its console backends to it (the game compiled straight to machine code); in March 2026 only PlayStation was left to switch over. That is where this game's real console risks are, and they can be tested on the PC today.

### The real console problems (in Unity too)

1. **Reflection-based JSON.** All 11 `JsonSerializer.Deserialize<T>` calls and the reflection in `CharacterConverter` (line 106) break under NativeAOT and IL2CPP alike. The fix is a source-generated JSON context for those 11 types, about a day of work.
2. **Desktop-only calls:**
   - the `SDL_HideWindow` interop in `Game2x4.cs`,
   - three `LocalApplicationData` paths: save, settings and the crash log.
   Consoles have their own save-data APIs, so all three go through one seam, as `ContentPaths` already does for reading content.
3. **Memory:**
   - 2,932 of 2,939 textures are built as uncompressed `Color`.
   - All images together come to about 6.3 GB once loaded as uncompressed pixels.
   - 29 sprite sheets are wider than 4096 px, up to 8172.
   - Per-chapter unloading helps, but Switch 1 has about 3 GB usable. GPU-compressed textures and a memory budget per chapter are needed. Switch 2 (12 GB) and PS5/Xbox Series are much easier.
4. **CPU work on weaker hardware.** Textures built on the CPU at load and at runtime, and the native 4K frame, need profiling on Switch-class hardware.
5. **Certification rules** for every platform: suspend and resume, users and accounts, controller loss, trophies and achievements, button glyphs. The same work in any engine; Unity's platform packages make it slightly easier.

### Steps

33. **Ship Steam on MonoGame** as Phases 1 to 6 say.
34. **Make the code console-ready (code),** a few days, and it helps on PC too:
    - a source-generated JSON context, and no reflection in `CharacterConverter`,
    - save, settings and the crash log through one platform seam,
    - the SDL interop and the debug flags behind a guard,
    - a desktop build with `PublishAot=true`. If Patria runs under NativeAOT on the PC, most of the console code risk is gone.
35. **A texture-compression and memory budget per chapter (code),** measured on the worst chapter.
36. **Once the game sells on Steam,** apply to ID@Xbox, PlayStation Partners and Nintendo, or hand the port to a porting studio or publisher, the way most solo developers on MonoGame or FNA reach consoles.

The only reasons to choose Unity would be wanting to work in its editor, or a publisher insisting on it. Neither fits Patria's workflow (JSON levels, Python builders, the headless test rig).

**Revised the same day:** Fabio wants the whole player plane rendered in 3D. That is a real reason for Unity, since in MonoGame it means writing a 3D renderer by hand. The decision now waits on a Unity vertical slice of the L2 church, planned in `UNITY_PLAN.md`.

### Sources

- [MonoGame console access](https://docs.monogame.net/articles/console_access.html)
- [MonoGame (Wikipedia)](https://en.wikipedia.org/wiki/MonoGame)
- [MonoGame board minutes, March 2026 (NativeAOT)](https://gamedev.net/news/2307-board-meeting-minutes-march-2026/)
- [MonoGame forum: Xbox branch access](https://community.monogame.net/t/ps5-and-xbox-series-support/19236)
- [Unity CoreCLR status, June 2026](https://discussions.unity.com/t/coreclr-scripting-and-serialization-update-june-2026/1723299)
- [Unity CoreCLR status, March 2026](https://discussions.unity.com/t/coreclr-scripting-and-ecs-status-update-march-2026/1711852)
- [Unity CoreCLR backend docs (6000.7)](https://docs.unity.com/en-us/engine/6000.7/manual/programming-environment/scripting-backends/coreclr.md)
- [Unity Personal](https://unity.com/en/products/unity-personal)
- [Unity Pro](https://unity.com/en/products/unity-pro)
- [Unity Pro console terms](https://support.unity.com/hc/en-us/articles/49975408236948-Are-there-discounts-or-trial-extensions-for-Unity-Pro-console-development)
- [Game Developer: Unity Pro required for consoles](https://www.gamedeveloper.com/programming/going-forward-unity-devs-will-need-unity-pro-to-publish-on-consoles)
