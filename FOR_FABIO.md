# FOR FABIO

What only Fabio can do or decide, gathered so the work does not stop for each one. Newest last; crossed out once done.

## To do

1. ~~**Sign in and activate the free licence** (Unity runs nothing without it):
   ```powershell
   unity auth login
   unity license --help        # then activate a Personal licence as it shows
   ```
   or in Unity Hub: **Preferences > Licenses > Add > Get a free personal license**.~~ Done 2026-12-24 (Personal, active).
2. **Create the GitHub repo** when you want it pushed:
   ```powershell
   gh repo create PatriaUnity --private --source D:\source\repos\PatriaUnity --remote origin
   ```

3. **Open the project once, after the licence** (Unity imports the packages and compiles; about 10 minutes the first time):
   ```powershell
   & "D:\Unity\Editors\6000.7.1f1\Editor\Unity.exe" -projectPath D:\source\repos\PatriaUnity
   ```
   Then menu **Patria > Set up the slice** (scene, Linear colour, IL2CPP, the Input System; it may ask to restart), and press Play.
   It boots L2 at 7000,492 as `PatriaHost.Arguments` says. Or tell Claude the licence is in, and it does all of this in batch mode.
4. **GitHub LFS room:** the art and audio are LFS (about 300 MB for L2 alone, the whole game several GB). Check the LFS storage and
   bandwidth on your GitHub plan before the first push of the whole game; L2 alone fits a free account.

5. **The C++ workload for IL2CPP** (needed for consoles, and for faster Windows builds; Mono builds meanwhile): in the Visual Studio
   Installer, Visual Studio Community 2022 > Modify > **Desktop development with C++**. Several GB; the installer lets you put the
   shared parts on D: only on a first install, so check C: has room (it had 21 GB free).

## To decide

1. ~~**The church's art in 3D** (`PLAN.md`, "Two ways"): Claude recommends **B, elevations** (each wall drawn flat and wrapped on it), since
   the MonoGame 3D prototype showed the front's south wall picture running out as he reaches the door. Say B, or A first.
   *New, 2026-12-24:* B is cheaper than it sounded. `tools/church3d.py` showed that every stroke of the front sits on a known face
   in 3D, so the elevations are your same strokes put through a flat lens per face, not a redrawing. See
   `shots/church3d_over_bp780.png` (the 3D faces, outlined red, lying exactly on your drawing).~~
   **Decided 2026-12-24: B, elevations.**

2. ~~**Go or no go on Unity**~~ **Decided 2026-12-25: GO**, the shadow decided it (`PLAN.md`, Step 3), now that a stretch is finished to judge by. Play the square to the church door, then the same flat:
   ```powershell
   D:\source\repos\PatriaUnity\Build\Windows\Patria.exe --level L2 --start 7000,492
   D:\source\repos\PatriaUnity\Build\Windows\Patria.exe --level L2 --start 7000,492 --flat
   ```
   The two questions: does it still feel like Patria, and does your ink survive 3D.
