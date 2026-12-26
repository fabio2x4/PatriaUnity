using System;
using System.Collections.Generic;
using System.IO;
using Microsoft.Xna.Framework;
using Patria.Xna;
using PMGuanabo2x4;
using UnityEngine;

namespace Patria.Host
{
    /// <summary>
    /// Runs the MonoGame game's own code in Unity: sets the backends, makes Game2x4 with the game's command line, steps it at
    /// MonoGame's fixed 1/60 s and shows its back buffer over everything. Any scene gets one on Play if it has none.
    /// </summary>
    public sealed class PatriaHost : MonoBehaviour
    {
        [Tooltip("The game's own flags when the player has none of its own, as in RUN.md: --level L2 --start 7000,492 and so on.")]
        public string Arguments = "--level L2 --start 7000,492";

        private Game2x4 game;
        private UnityGraphics graphics;
        private UnityAudio sound;
        private Material present;
        private double drift;
        private bool started;
        private bool loaded;
        private int width;
        private int height;
        private bool fixedSize;
        private string screenPath;
        private double screenAt;
        private double played;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Boot()
        {
            if (FindAnyObjectByType<PatriaHost>() == null)
            {
                new GameObject("Patria").AddComponent<PatriaHost>();
            }
        }

        /// <summary>Frames shown black before the game loads, which holds the window for a second or two: until its first frame Windows paints it white.</summary>
        private const int BlackFrames = 2;

        private void Awake()
        {
            DontDestroyOnLoad(gameObject);
            QualitySettings.vSyncCount = 1;
        }

        private void Load()
        {
            loaded = true;
            Application.targetFrameRate = -1;
            Application.runInBackground = true;

            Backend.ContentRoot = Path.Combine(Application.streamingAssetsPath, "Content");
            //--- In the editor the repo's Saved folder (git-ignored), as the headless runner; a player writes where players write.
            Backend.DataRoot = Application.isEditor ? Path.GetFullPath(Path.Combine(Application.dataPath, "..")) : Application.persistentDataPath;
            //--- Decoded pictures: the editor keeps its own in Library as it meets them, a player's come with its build (SliceSetup.BuildWindows).
            Backend.PictureCache = Application.isEditor ? Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Library", "PatriaPictures")) : Path.Combine(Application.streamingAssetsPath, "Pictures");
            Backend.PictureCacheGrows = Application.isEditor;
            graphics = new UnityGraphics();
            Backend.Graphics = graphics;
            sound = new UnityAudio(this);
            AudioBackend.Current = sound;
            UnityInput.Install();
            GraphicsDeviceManager.Apply = ApplyWindow;
            present = new Material(Shader.Find("Patria/Present"));
            Resolution desktop = Screen.currentResolution;
            Microsoft.Xna.Framework.Graphics.GraphicsAdapter.Desktop = new Microsoft.Xna.Framework.Graphics.DisplayMode(desktop.width, desktop.height);
            Microsoft.Xna.Framework.Graphics.GraphicsAdapter.DefaultAdapter.Description = SystemInfo.graphicsDeviceName;

            string[] args = CommandLine();
            //--- --hidden, as in MonoGame's headless runs: the frame at the game's own size (1366x768), whatever the window is.
            fixedSize = Array.IndexOf(args, "--hidden") >= 0;
            //--- --screen PATH: the window's own picture, as Unity shows it, at --shot-at seconds of play (the game's --shot is its frame before that).
            screenPath = Value(args, "--screen");
            screenAt = double.TryParse(Value(args, "--shot-at"), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out double at) ? at : 3.0;
            //--- L2's square and church front in 3D, with its light and his shadow, unless --flat: then every picture as MonoGame draws it.
            Square3D square = Array.IndexOf(args, "--flat") < 0 ? Square3D.Load(Backend.ContentRoot) : null;

            if (square != null)
            {
                SquareStage.Hosted = true;
                UnityGraphics.Substitute = square.Draw;
                SquareStage.FiguresDrawn = () => graphics.Between(square.DrawFigures);
                Nave3D nave = Nave3D.Load(Backend.ContentRoot, square.Draw);

                if (nave != null)
                {
                    NaveStage.Hosted = true;
                    UnityGraphics.Substitute = nave.Draw;
                    NaveStage.FiguresDrawn = () => graphics.Between(nave.DrawBeams);
                }
            }

            //--- The scene's camera is only there so the editor's Game view has one: it draws nothing, and at 4K its clear costs a tenth of an integrated GPU.
            if (!Application.isEditor)
            {
                foreach (Camera camera in Camera.allCameras)
                {
                    camera.enabled = false;
                }
            }

            game = new Game2x4(args);
            game.Start();
            Resize(Screen.width, Screen.height);
        }

        private void Update()
        {
            if (!loaded && Time.frameCount > BlackFrames)
            {
                Load();
            }

            if (game == null)
            {
                return;
            }

            if (Screen.width != width || Screen.height != height)
            {
                Resize(Screen.width, Screen.height);
            }

            UnityInput.Read();
            double step = game.TargetElapsedTime.TotalSeconds;
            int updates = Updates(Time.unscaledDeltaTime, step);
            played += updates * step;

            if (screenPath != null && played >= screenAt)
            {
                ScreenCapture.CaptureScreenshot(screenPath);
                Debug.Log("[Patria] screen to " + screenPath);
                screenPath = null;
            }

            try
            {
                game.Tick(updates);
            }
            catch (Exception e)
            {
                Debug.LogException(e);
                game = null;
                return;
            }

            sound.Step();

            if (game.Exited)
            {
                game = null;
#if UNITY_EDITOR
                UnityEditor.EditorApplication.isPlaying = false;
#else
                Application.Quit();
#endif
            }
        }

        /// <summary>
        /// The fixed steps this frame takes. Frame times jitter by milliseconds round a 60 Hz screen's steady beat, so the nearest whole step is
        /// taken and what is left over fades: one step a frame, never none and then two. Other rates, and frames truly missed, still keep real time.
        /// </summary>
        private int Updates(double elapsed, double step)
        {
            if (!started)
            {
                //--- The load's own time is not played.
                started = true;
                return 1;
            }

            drift += Math.Min(elapsed, game.MaxElapsedTime.TotalSeconds);
            int updates = Math.Max(0, (int)Math.Floor((drift / step) + 0.5));

            //--- A frame a shade early or late is still one step, up to nearly a step of drift.
            if (elapsed > step * 0.6 && elapsed < step * 1.4 && drift > step * 0.1 && drift < step * 1.9)
            {
                updates = 1;
            }

            drift = (drift - (updates * step)) * 0.98;
            return updates;
        }

        private void OnGUI()
        {
            if (Event.current.type == EventType.Repaint && graphics?.BackBuffer != null)
            {
                //--- IMGUI draws with sRGB writes off in a Linear project, so the bytes go straight through; decoded only if they are on.
                present.SetFloat("_Decode", GL.sRGBWrite ? 1f : 0f);
                Graphics.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), graphics.BackBuffer, present);
            }
        }

        private void OnApplicationFocus(bool focused)
        {
            game?.SetActive(focused);
        }

        private void OnDestroy()
        {
            UnityGraphics.Substitute = null;
            SquareStage.Hosted = false;
            SquareStage.FiguresDrawn = null;
            NaveStage.Hosted = false;
            NaveStage.FiguresDrawn = null;
            game?.Dispose();
        }

        /// <summary>The window's size is the game's: device, back buffer and GameWindow (whose ClientSizeChanged the game listens to).</summary>
        private void Resize(int w, int h)
        {
            width = w;
            height = h;

            if (fixedSize && GraphicsDeviceManager.Current != null)
            {
                w = GraphicsDeviceManager.Current.PreferredBackBufferWidth;
                h = GraphicsDeviceManager.Current.PreferredBackBufferHeight;
            }

            Debug.Log("[Patria] frame " + w + "x" + h + " in a window of " + width + "x" + height);
            graphics.ResizeBackBuffer(w, h);
            game.GraphicsDevice?.Resize(w, h);
            game.Window.SetClientBounds(w, h);
        }

        private static void ApplyWindow(int w, int h, bool fullScreen)
        {
            if (!Application.isEditor)
            {
                Screen.SetResolution(w, h, fullScreen ? FullScreenMode.FullScreenWindow : FullScreenMode.Windowed);
            }
        }

        private static string Value(string[] args, string flag)
        {
            int i = Array.IndexOf(args, flag);
            return i >= 0 && i + 1 < args.Length ? args[i + 1] : null;
        }

        /// <summary>The player's own flags when it was started with any; otherwise Arguments.</summary>
        private string[] CommandLine()
        {
            string[] given = Environment.GetCommandLineArgs();

            if (!Application.isEditor && Array.Exists(given, a => a.StartsWith("--", StringComparison.Ordinal)))
            {
                return given.Length > 1 ? given[1..] : new string[0];
            }

            var words = new List<string>();
            var word = new System.Text.StringBuilder();
            bool quoted = false;

            foreach (char c in Arguments ?? string.Empty)
            {
                if (c == '"')
                {
                    quoted = !quoted;
                }
                else if (c == ' ' && !quoted)
                {
                    if (word.Length > 0)
                    {
                        words.Add(word.ToString());
                        word.Clear();
                    }
                }
                else
                {
                    word.Append(c);
                }
            }

            if (word.Length > 0)
            {
                words.Add(word.ToString());
            }

            return words.ToArray();
        }
    }
}
