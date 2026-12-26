using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Patria.Host.Editor
{
    /// <summary>
    /// Makes the slice's scene and settings, and builds the Windows player. Menu Patria, or in batch mode:
    /// Unity.exe -batchmode -quit -projectPath D:\source\repos\PatriaUnity -executeMethod Patria.Host.Editor.SliceSetup.BuildWindows
    /// With -player NAME it goes to Build/NAME, beside a Build/Windows that is being played or measured against.
    /// </summary>
    public static class SliceSetup
    {
        private const string ScenePath = "Assets/Scenes/Slice.unity";

        [MenuItem("Patria/Set up the slice")]
        public static void SetUp()
        {
            Directory.CreateDirectory("Assets/Scenes");
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var camera = new GameObject("Camera").AddComponent<Camera>();
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = Color.black;
            camera.cullingMask = 0;
            new GameObject("Patria").AddComponent<PatriaHost>();
            EditorSceneManager.SaveScene(scene, ScenePath);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };

            PlayerSettings.companyName = "Patria";
            PlayerSettings.productName = "Patria";
            PlayerSettings.colorSpace = ColorSpace.Linear;
            PlayerSettings.runInBackground = true;
            //--- The game sizes its own window, or goes full screen, as its settings say.
            PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
            //--- Mono until Visual Studio's C++ workload is installed (FOR_FABIO.md); IL2CPP is what consoles need.
            PlayerSettings.SetScriptingBackend(UnityEditor.Build.NamedBuildTarget.Standalone, ScriptingImplementation.Mono2x);
            HideSplash();
            SetInputHandling(1);
            AssetDatabase.SaveAssets();
            Debug.Log("[Patria] slice set up: " + ScenePath);
        }

        /// <summary>Visual Studio as the script editor and PatriaUnity.sln written; the solution is Unity's to regenerate, never kept in git.</summary>
        [MenuItem("Patria/Make the Visual Studio solution")]
        public static void MakeSolution()
        {
            const string devenv = @"C:\Program Files\Microsoft Visual Studio\2022\Community\Common7\IDE\devenv.exe";

            if (File.Exists(devenv))
            {
                Unity.CodeEditor.CodeEditor.SetExternalScriptEditor(devenv);
            }

            Unity.CodeEditor.CodeEditor.CurrentEditor.SyncAll();
            Debug.Log("[Patria] solution: " + Path.GetFullPath("PatriaUnity.sln") + (File.Exists("PatriaUnity.sln") ? "" : " (not written)"));
        }

        [MenuItem("Patria/Build Windows player")]
        public static void BuildWindows()
        {
            if (!File.Exists(ScenePath))
            {
                SetUp();
            }

            HideSplash();
            string[] args = System.Environment.GetCommandLineArgs();
            int named = System.Array.IndexOf(args, "-player");
            string folder = "Build/" + (named >= 0 && named + 1 < args.Length ? args[named + 1] : "Windows");
            var options = new BuildPlayerOptions
            {
                scenes = new[] { ScenePath },
                locationPathName = folder + "/Patria.exe",
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.None,
            };
            var report = BuildPipeline.BuildPlayer(options);
            if (report.summary.result == UnityEditor.Build.Reporting.BuildResult.Succeeded)
            {
                ShipPictures(folder + "/Patria_Data/StreamingAssets/Pictures");
            }

            Debug.Log("[Patria] build " + report.summary.result + ", " + report.summary.totalSize / (1024 * 1024) + " MB, " + report.summary.totalErrors + " errors");

            if (Application.isBatchMode && report.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
            {
                EditorApplication.Exit(1);
            }
        }

        /// <summary>No Unity logo before the game: since Unity 6 a Personal licence may leave it out too. The window waits in black, as the game opens.</summary>
        private static void HideSplash()
        {
            PlayerSettings.SplashScreen.show = false;
            PlayerSettings.SplashScreen.showUnityLogo = false;
            PlayerSettings.SplashScreen.backgroundColor = Color.black;
        }

        /// <summary>Every picture decoded once into Library/PatriaPictures (only the changed ones next time) and copied beside the player's content.</summary>
        private static void ShipPictures(string into)
        {
            var took = System.Diagnostics.Stopwatch.StartNew();
            string cache = Path.GetFullPath("Library/PatriaPictures");
            Patria.Xna.Backend.ContentRoot = Path.Combine(Application.streamingAssetsPath, "Content");
            Patria.Xna.Backend.PictureCache = cache;
            Patria.Xna.Backend.PictureCacheGrows = true;
            int count = Microsoft.Xna.Framework.Content.ContentManager.CachePictures();
            FileUtil.ReplaceDirectory(cache, into);
            count += Nave3D.Ship(Patria.Xna.Backend.ContentRoot, into);
            Debug.Log("[Patria] " + count + " pictures decoded for the player in " + took.ElapsedMilliseconds + " ms");
        }

        /// <summary>Player Settings' Active Input Handling: 0 the old Input Manager, 1 the Input System, 2 both. The editor restarts to apply it.</summary>
        private static void SetInputHandling(int value)
        {
            var settings = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset");

            if (settings.Length == 0)
            {
                return;
            }

            var serialized = new SerializedObject(settings[0]);
            SerializedProperty property = serialized.FindProperty("activeInputHandler");

            if (property != null && property.intValue != value)
            {
                property.intValue = value;
                serialized.ApplyModifiedProperties();
                Debug.Log("[Patria] Active Input Handling set to the Input System; restart the editor if it asks.");
            }
        }
    }
}
