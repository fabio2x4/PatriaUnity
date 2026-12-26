# Patria in Unity

The Unity version of Patria, started 2026-12-24 as a vertical slice of the L2 church (`PLAN.md`). The MonoGame game in
`C:\Users\Fabio\source\repos\pmguanabo2x4` is only ever read: `tools/import_legacy.py` copies its code, data, tools and docs into
`Legacy/`, and `tools/import_art.py` copies the pictures a slice uses into `Assets/Patria/Art/`.

## Install (once)

In PowerShell. Editors go to D:, where there is room.

```powershell
# 1. Unity Hub, and the Unity command line that installs editors
winget install --id Unity.UnityHub -e
winget install --id Unity.CLI -e

# 2. Open a new PowerShell window so `unity` is on the PATH, then sign in (opens the browser)
unity --version
unity auth login

# 3. Editors on D:
New-Item -ItemType Directory -Force D:\Unity\Editors
unity install-path --help          # shows the exact flag; then, for example:
unity install-path -s D:\Unity\Editors

# 4. The current Unity 6 LTS (6.3) with Windows IL2CPP builds, Visual Studio support and the offline manual
unity editors -r                   # lists the releases; the LTS is marked
unity install lts -m windows-il2cpp visualstudio documentation

# 5. Check
unity editors -i
unity preflight
```

If `unity install-path` or `unity install` asks for something else, the Hub window does the same: Unity Hub, **Preferences > Installs**
sets the folder to `D:\Unity\Editors`; **Installs > Install Editor > Unity 6.3 LTS** with *Windows Build Support (IL2CPP)*.

**Licence:** Unity Hub, **Preferences > Licenses > Add > Get a free personal license**. Personal is free while revenue and funding stay
under $200K in the last 12 months. Consoles need Pro later (`Legacy/docs/LAUNCH.md` Phase 7).

URP and the Input System are not editor modules: they are packages, set in `Packages/manifest.json` when the project is made.

## Play the current game

Build `PatriaUnity.sln` in Visual Studio, then run the player:

```powershell
D:\source\repos\PatriaUnity\Build\Windows\Patria.exe --level L2 --start 10000,492
```

The build runs Unity too when anything in the project changed (`Directory.Build.targets`), so close the Unity editor first.
Rebuild Solution runs it whatever changed.

## GitHub

Create the empty repo, then point this one at it:

```powershell
gh repo create PatriaUnity --private --source D:\source\repos\PatriaUnity --remote origin
git -C D:\source\repos\PatriaUnity lfs env
```

Pictures, audio and fonts go through Git LFS (`.gitattributes`). Check the LFS storage your GitHub plan includes before the whole game's
art comes over (about 1 GB of pictures).

## Refresh from the MonoGame game

```powershell
py -3 tools\import_legacy.py                      # Legacy/ replaced whole; Legacy/SOURCE.txt names the commit
py -3 tools\import_art.py --level L2 --span 7000 20000
```
