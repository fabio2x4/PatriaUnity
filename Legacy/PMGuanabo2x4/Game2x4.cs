using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Audio;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Input;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Sheets;
using PMGuanabo2x4.Services.Levels;
using PMGuanabo2x4.Services.Presentation;
using System;
using System.Collections.Generic;
using System.Globalization;

namespace PMGuanabo2x4
{
    /// <summary>
    /// This is the main type for your game.
    /// </summary>
    public partial class Game2x4 : Game
    {
        GraphicsDeviceManager graphics;
        SpriteBatch spriteBatch;
        //public static ParticleGameComponent particleComponent;

        private readonly static bool PlayBackgroundMusic = false;//--- DEV ONLY
        private readonly static bool IsUserMouseVisible = true; //--- DEV ONLY the pointer shown over the game while developing; remove this line before release.

        public static KeyboardState keyboardState;

        /// <summary>The developer's keys (Q, the console): on in a Debug build or with --dev, off in a release.</summary>
#if DEBUG
        public static bool DevKeys = true;
#else
        public static bool DevKeys = false;
#endif

        public static Random rnd { get; private set; }
        public static int currentScore
        {
            get { return CurrentRun.Score; }
            set { CurrentRun.Score = value; }
        }

        public static SpriteFont scoreFont;
        public static SpriteFont titleFont;

        public static Level currentLevelComponent;

        /// <summary>
        /// Logical screen size the game is authored against; unrelated to the window size.
        /// </summary>
        public const int DesignWidth = 1366;

        /// <summary>
        /// Logical screen size the game is authored against; unrelated to the window size.
        /// </summary>
        public const int DesignHeight = 768;

        /// <summary>
        /// Scales the design-resolution image into whatever window or fullscreen mode is active.
        /// </summary>
        public static VirtualScreen Screen;

        /// <summary>
        /// Logical screen bounds. Always the design resolution, never the window.
        /// </summary>
        public static Rectangle ClientBounds;

        private KeyboardState previousKeyboardState;
        GameState currentGameState = GameState.Start;
        private static GameLevel currentLevel = GameLevel.Start;

        /// <summary>
        /// Chapter that Enter starts. Change it to walk straight into the one being built, rather
        /// than playing through everything before it; the chapters themselves chain on Chapter.Next.
        /// </summary>
        private const GameLevel FirstChapter = GameLevel.L1;

        /// <summary>Set by --level so a chapter can be opened straight from the command line.</summary>
        private GameLevel? bootLevel;

        /// <summary>Open over a chapter while Escape has it; the chapter stops and draws still behind it.</summary>
        private readonly MenuList pauseMenu = new MenuList()
            .Add(() => Strings.Resume, "resume")
            .Add(() => Strings.TabStatus, "status")
            .Add(() => Strings.Map, "map")
            .Add(() => Strings.RestartFromCheckpoint, "checkpoint")
            .Add(() => Strings.Options, "options")
            .Add(() => Strings.Controls, "controls")
            .Add(() => Strings.BackToTitle, "title")
            .Add(() => Strings.QuitGame, "quit");

        private bool paused;

        /// <summary>--lang en or es, for a run or a shot in one language without touching the settings.</summary>
        private string languageAsked;

        /// <summary>--save named a file, so even a --level run keeps one.</summary>
        private bool saveNamed;

        /// <summary>The title's choices: continue when there is a save, a new game, and leave.</summary>
        private readonly MenuList titleMenu = new MenuList();

        /// <summary>Every chapter ever opened and finished, carried into each save for the map to come.</summary>
        private List<GameLevel> reached = new List<GameLevel>();
        private List<GameLevel> finished = new List<GameLevel>();

        /// <summary>Chapters finished in a play that reached the end, kept through new games: the map's star.</summary>
        private List<GameLevel> beaten = new List<GameLevel>();

        /// <summary>True while a continue opens its chapter, so the chapter's start is not saved over the checkpoint.</summary>
        private bool resuming;

        /// <summary>The menus read edges of the merged keyboard, so a --script run can drive them as a hand does.</summary>

        /// <summary>One white pixel, for the pause wash and the menu bar, before any chapter has loaded its own.</summary>
        private Texture2D pixel;

        /// <summary>The title print.</summary>
        private Texture2D titleArt;

        /// <summary>Fabio's drawing of Martí, laid over the print's left, flush to the edge and cut off below the frame.</summary>
        private Texture2D titleMarti;
        private static readonly Vector2 TitleMartiAt = new Vector2(0, 180);

        /// <summary>True while the controls screen is open, over the title or over the pause menu.</summary>
        private bool showingControls;

        /// <summary>True while the options page is open, over the title or over the pause menu.</summary>
        private bool showingOptions;
        private readonly OptionsMenu optionsMenu = new OptionsMenu();

        /// <summary>--crash throws on the first frame, to prove the crash log is written.</summary>
        private readonly bool crashAsked;

        /// <summary>A run opened by --level or --scene: no settings file, and it never pauses for losing the window.</summary>
        private readonly bool headless;

        /// <summary>--seed: the shared random fixed, so a test run plays the same every time.</summary>
        private int? seed;

        /// <summary>--turbo N: N world steps per frame, each still 1/60 s, so a test runs faster than real time.</summary>
        private int turbo = 1;

        /// <summary>--hidden: no window on the desktop and no real keys, for the playtest runner.</summary>
        private bool hidden;

        /// <summary>Set by --seconds when time is up, so turbo steps stop at once.</summary>
        private bool timeUp;

        /// <summary>How many rows the status leaf's log is read back.</summary>
        private int logBack;

        /// <summary>The game's own voice (Alegreya Sans): the log's lines.</summary>
        private SpriteFont hintFont;

        /// <summary>Item icons for that page, loaded the first time it opens.</summary>
        private readonly Dictionary<string, Texture2D> itemIcons = new Dictionary<string, Texture2D>();

        /// <summary>The controls page's own face, Metal Mania, after Fabio's old heavy metal page.</summary>
        private SpriteFont metalFont;

        /// <summary>The chapters as places on the island, opened from the title.</summary>
        private ChapterMap chapterMap;
        private bool showingMap;

        /// <summary>True while the title asks whether a new game may wipe the journey already walked.</summary>
        private bool askingNewGame;

        /// <summary>--seconds: quits on its own, so a run can be watched without a hand on the keyboard.</summary>
        private float quitAfter;

        /// <summary>A closing scene is playing over the chapter just ended (closingAfter), or has played (closed): the game's end follows it.</summary>
        private bool closingAfter, closed;

        /// <summary>A chapter's opening scene while it plays; the chapter waits under it, built and still.</summary>
        private Scene scene;

        /// <summary>--scene plays one scene alone, with no chapter after it, so it can be watched and shot.</summary>
        private string bootScene;

        /// <summary>--credits rolls the end credits alone, and quits when they are over.</summary>
        private bool bootCredits;

        /// <summary>The end credits while they roll: after the last chapter, or chosen on the title.</summary>
        private Credits credits;

        /// <summary>A chapter opened by --level goes straight to play; the chapters after it open on their scenes.</summary>
        private bool skipOpening;

        /// <summary>--start x,y drops the player somewhere else, so a beat can be reached without playing to it.</summary>
        public static Vector2? StartOverride;

        /// <summary>--trace: where a debug actor writes what it is doing, for a run nobody is watching.</summary>
        public static System.IO.TextWriter Trace;

        internal static Texture2D DropShadow;

        private Effect silkscreen;

        /// <summary>One press setting: how hard the inks are forced, and how much paper shows.</summary>
        private struct PressSetting
        {
            public PressSetting(string name, float inks, float grain, float vignette, float haze)
            {
                this.Name = name;
                this.Inks = inks;
                this.Grain = grain;
                this.Vignette = vignette;
                this.Haze = haze;
            }

            public string Name;
            public float Inks;
            public float Grain;
            public float Vignette;

            /// <summary>Multiplies the per-layer Fade authored in the level, so the distance wash can be judged on and off.</summary>
            public float Haze;
        }

        //--- F4 walks these. Paper alone is the subtle one; the ink quantise is for judging art against the set.
        private static readonly PressSetting[] PressSettings =
        {
            new PressSetting("off", 0.0f, 0.00f, 0.00f, 0.0f),
            new PressSetting("paper", 0.0f, 0.12f, 0.45f, 0.0f),
            new PressSetting("paper + haze", 0.0f, 0.12f, 0.45f, 1.0f),
            new PressSetting("half press", 0.5f, 0.12f, 0.45f, 1.0f),
            new PressSetting("full press", 1.0f, 0.16f, 0.55f, 1.0f),
        };

        /// <summary>
        /// How much of each layer's authored Fade is drawn, from the current press setting. The haze
        /// is part of the print, not of the level, so it is judged with the rest of it on F4.
        /// </summary>
        public static float HazeStrength { get; private set; }

        private int pressSetting;

        //--- Named on screen for a moment when F4 is pressed, because "is the pass on?" is
        //--- otherwise a guess, and the answer decides whether a setting needs tuning or fixing.
        private string pressToast;
        private float pressToastRemaining;
        private const float PressToastSeconds = 1.8f;

        /// <summary>
        /// Score, health and what he has gathered for the current run, owned in one place.
        /// </summary>
        public static RunState CurrentRun = new RunState();

        public static string MainConsole = string.Empty;
        public static string SecondaryConsole = string.Empty;
        public static string PlayerConsole = string.Empty;
        const string GameName = Strings.GameName;

        public int Score
        {
            get { return currentScore; }
        }

        public Game2x4() : this(new string[0])
        {
        }

        /// <summary>
        /// Command line: --level L4 opens that chapter without the start screen, --seconds 20 quits
        /// after twenty, --start x,y parks the player next to what is being tested and --hold X,Right
        /// leans on those keys for the whole run. They exist so a change to an encounter can be
        /// watched rather than argued about, including the ones that need a hand on the keyboard.
        /// </summary>
        /// <summary>Signals a headless run treats as already fired (--remember a,b): a chapter seen past a turn without playing to it.</summary>
        public static string[] RememberOnBoot { get; private set; } = Array.Empty<string>();

        /// <summary>What a headless run puts in his hand at the start (--hand fire), to look at him carrying it.</summary>
        public static string HandOnBoot { get; private set; }

        /// <summary>His life as a headless run opens (--life 40), to look at the bottle part drained; below zero leaves it full.</summary>
        public static int LifeOnBoot { get; private set; } = -1;

        /// <summary>--blood A1..C3: the life bottle's look to run with (BloodLook), its bar kept up all the while.</summary>
        public static string BloodOnBoot { get; private set; }

        /// <summary>--carry: items put in the jolongo as the chapter loads, for a headless run past where they are found.</summary>
        public static string[] CarryOnBoot { get; private set; }

        public Game2x4(string[] args)
        {
            DevKeys |= args != null && Array.IndexOf(args, "--dev") >= 0;
            crashAsked = args != null && Array.IndexOf(args, "--crash") >= 0;
            hidden = args != null && Array.IndexOf(args, "--hidden") >= 0;
            bootCredits = args != null && Array.IndexOf(args, "--credits") >= 0;
            bool settingsNamed = false;

            for (int i = 0; args != null && i < args.Length - 1; i++)
            {
                if (args[i] == "--level"&& Enum.TryParse(args[i + 1], true, out GameLevel asked))
                {
                    bootLevel = asked;
                    skipOpening = true;
                }

                if (args[i] == "--scene")
                {
                    bootScene = args[i + 1];
                }

                if (args[i] == "--seed" && int.TryParse(args[i + 1], NumberStyles.Integer, CultureInfo.InvariantCulture, out int seedAsked))
                {
                    seed = seedAsked;
                }

                if (args[i] == "--turbo" && int.TryParse(args[i + 1], NumberStyles.Integer, CultureInfo.InvariantCulture, out int steps) && steps > 1)
                {
                    turbo = steps;
                }

                if (args[i] == "--seconds")
                {
                    float.TryParse(args[i + 1], out quitAfter);
                }

                if (args[i] == "--start")
                {
                    string[] parts = args[i + 1].Split(',');

                    if (parts.Length == 2 && float.TryParse(parts[0], out float sx) && float.TryParse(parts[1], out float sy))
                    {
                        StartOverride = new Vector2(sx, sy);
                    }
                }

                if (args[i] == "--trace")
                {
                    Trace = System.IO.TextWriter.Synchronized(new System.IO.StreamWriter(args[i + 1]) { AutoFlush = true });
                }

                if (args[i] == "--faults")
                {
                    Level.Faults = new System.IO.StreamWriter(args[i + 1]) { AutoFlush = true };
                }

                if (args[i] == "--visits")
                {
                    Level.Visits = Level.ReadVisits(args[i + 1]);
                }

                if (args[i] == "--hold")
                {
                    heldKeys = ParseKeys(args[i + 1]);
                }

                if (args[i] == "--tap")
                {
                    tappedKeys = ParseTaps(args[i + 1]);
                }

                if (args[i] == "--script")
                {
                    scriptedSteps = ParseScript(args[i + 1]);
                }

                if (args[i] == "--shot")
                {
                    shotPath = args[i + 1];
                }

                if (args[i] == "--shot-native")
                {
                    nativeShots = true;
                }

                if (args[i] == "--shot-at")
                {
                    float.TryParse(args[i + 1], NumberStyles.Float, CultureInfo.InvariantCulture, out shotAfter);
                }

                if (args[i] == "--shots")
                {
                    int.TryParse(args[i + 1], NumberStyles.Integer, CultureInfo.InvariantCulture, out shotsLeft);
                }

                if (args[i] == "--shot-step")
                {
                    float.TryParse(args[i + 1], NumberStyles.Float, CultureInfo.InvariantCulture, out shotStep);
                }

                if (args[i] == "--settings")
                {
                    Settings.Path = args[i + 1];
                    settingsNamed = true;
                }

                if (args[i] == "--lang")
                {
                    languageAsked = args[i + 1];
                }

                if (args[i] == "--crash-log")
                {
                    Program.CrashLogPath = args[i + 1];
                }

                if (args[i] == "--save")
                {
                    SaveStore.Path = args[i + 1];
                    saveNamed = true;
                }

                if (args[i] == "--remember")
                {
                    RememberOnBoot = args[i + 1].Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
                }

                if (args[i] == "--carry")
                {
                    CarryOnBoot = args[i + 1].Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
                }

                if (args[i] == "--look")
                {
                    ParseLooks(args[i + 1]);
                }

                if (args[i] == "--hand")
                {
                    HandOnBoot = args[i + 1];
                }

                if (args[i] == "--life" && int.TryParse(args[i + 1], out int life))
                {
                    LifeOnBoot = life;
                }

                if (args[i] == "--blood")
                {
                    BloodOnBoot = args[i + 1];
                }

                //--- --pad xbox|playstation|nintendo: prompts drawn as for that pad, to shoot them with none plugged in.
                if (args[i] == "--pad")
                {
                    Controls.PretendPad(args[i + 1]);
                }
            }

            //--- A headless run never touches the player's own save unless it names a file of its own.
            if ((bootLevel.HasValue || bootScene != null || bootCredits) && !saveNamed)
            {
                SaveStore.Enabled = false;
            }

            headless = bootLevel.HasValue || bootScene != null || bootCredits;
            Settings.Enabled = !headless || settingsNamed;
            Settings.Load();

            //--- A headless run that names neither a language nor a settings file reads English, whatever the system speaks.
            Strings.Use(languageAsked ?? (Settings.Enabled ? Settings.Current.Language ?? Strings.SystemLanguage : Strings.English));

            graphics = new GraphicsDeviceManager(this);
            Content = new Services.SortedContent(Services, "Content");

            rnd = seed.HasValue ? new Random(seed.Value) : new Random();
            Level.CameraStepsWithWorld = seed.HasValue;

            // Start at the largest whole-ish multiple of the design size that leaves room
            // for the taskbar and window chrome, rather than a fixed 1366x768 that looks
            // tiny on a large monitor.
            Point startSize = hidden && !nativeShots ? new Point(DesignWidth, DesignHeight) : FitToDesktop(0.85f);
            graphics.PreferredBackBufferWidth = startSize.X;
            graphics.PreferredBackBufferHeight = startSize.Y;

            // Stated explicitly rather than inherited from defaults: the physics in
            // Wave 1 depends on knowing which of these is in force.
            graphics.SynchronizeWithVerticalRetrace = true;
            IsFixedTimeStep = true;
            TargetElapsedTime = TimeSpan.FromSeconds(1.0 / 60.0);

            //--- Turbo runs as fast as the machine allows; a hidden run never sleeps for being out of focus.
            if (turbo > 1)
            {
                graphics.SynchronizeWithVerticalRetrace = false;

                //--- One update a frame, however slow: a loaded machine is late, never skips what the shots should see.
                MaxElapsedTime = TargetElapsedTime;
            }

            if (hidden)
            {
                InactiveSleepTime = TimeSpan.Zero;
            }

            Window.AllowUserResizing = true;
            Window.ClientSizeChanged += OnClientSizeChanged;

            IsMouseVisible = IsUserMouseVisible;
        }

        /// <summary>
        /// Largest window matching the design aspect ratio that fits the given fraction of the desktop.
        /// </summary>
        private static Point FitToDesktop(float fraction)
        {
            DisplayMode desktop = GraphicsAdapter.DefaultAdapter.CurrentDisplayMode;

            float fit = Math.Min(
                (desktop.Width * fraction) / DesignWidth,
                (desktop.Height * fraction) / DesignHeight);

            // Never start smaller than the design size unless the desktop genuinely is.
            if (fit < 1.0f && desktop.Width >= DesignWidth && desktop.Height >= DesignHeight)
            {
                fit = 1.0f;
            }

            return new Point(
                (int)Math.Round(DesignWidth * fit),
                (int)Math.Round(DesignHeight * fit));
        }

        private void OnClientSizeChanged(object sender, EventArgs e)
        {
            if (Screen != null)
            {
                Screen.Recalculate(GraphicsDevice);
            }
        }

        /// <summary>
        /// Allows the game to perform any initialization it needs to before starting to run.
        /// This is where it can query for any required services and load any non-graphic
        /// related content.  Calling base.Initialize will enumerate through any components
        /// and initialize them as well.
        /// </summary>
        protected override void Initialize()
        {
            AudioManager.Enabled = PlayBackgroundMusic;

            if (hidden)
            {
                SDL_HideWindow(Window.Handle);
            }

            base.Initialize();
        }

        /// <summary>
        /// LoadContent will be called once per game and is the place to load
        /// all of your content.
        /// </summary>
        protected override void LoadContent()
        {
            // Create a new SpriteBatch, which can be used to draw textures.
            this.spriteBatch = new SpriteBatch(GraphicsDevice);

            // TODO: use this.Content to load your game content here
            // Create a new SpriteBatch, which can be used to draw textures.
            this.spriteBatch = new SpriteBatch(GraphicsDevice);
            this.Window.Title = "[ " + GameName + " v1.0.4.0 Alpha ] on " + GraphicsDevice.Adapter.Description /*+ ". Device Ranking: Tremendo Mojón!"*/;
            scoreFont = Content.Load<SpriteFont>(@"fonts\Score");
            titleFont = Content.Load<SpriteFont>(@"fonts\Title");
            hintFont = Content.Load<SpriteFont>(@"fonts\Hint");
            metalFont = Content.Load<SpriteFont>(@"fonts\Metal");
            Caption.Load(Content);
            DropShadow = Content.Load<Texture2D>(@"Images\\0002PE\13DROPSHDW");

            pixel = new Texture2D(GraphicsDevice, 1, 1);
            pixel.SetData(new[] { Color.White });
            RefreshTitleMenu();

            AudioManager.Load(Content);

            Screen = new VirtualScreen(graphics, DesignWidth, DesignHeight) { NativeShots = nativeShots };
            Screen.CreateTarget(GraphicsDevice);
            LoadSilkscreen();
            LoadWater();

            // Logical bounds are the design resolution, so nothing downstream sees the window size.
            ClientBounds = Screen.Bounds;

            if (Settings.Current.FullScreen)
            {
                Screen.ToggleFullScreen(GraphicsDevice);
            }

            titleArt = Content.Load<Texture2D>(@"Images\0003MN\MN010TITLE");
            titleMarti = Content.Load<Texture2D>(@"Images\0003MN\MN012MARTI");
            chapterMap = ChapterMap.Load(Content.Load<Texture2D>(@"Images\0003MN\MN011MAP"));

            // Checks every level file up front, so a mistake in L3 is reported now rather than
            // when the player finally reaches L3.
            LevelValidator.ValidateAll();

        }

        /// <summary>
        /// UnloadContent will be called once per game and is the place to unload
        /// game-specific content.
        /// </summary>
        protected override void UnloadContent()
        {
            // TODO: Unload any non-ContentManager content here
            if (currentLevelComponent != null)
            {
                currentLevelComponent.Dispose();
            }
        }

        /// <summary>
        /// Allows the game to run logic such as updating the world,
        /// checking for collisions, gathering input, and playing audio.
        /// </summary>
        /// <param name="gameTime">Provides a snapshot of timing values.</param>
        protected override void Update(GameTime gameTime)
        {
            //--- A chapter is drawn once before turbo, since its first draw settles what the steps after it see.
            for (int i = 0; i < turbo && !timeUp && currentLevelComponent == drawnLevel; i++)
            {
                Step(gameTime);
            }

            if (currentLevelComponent != drawnLevel)
            {
                Step(gameTime);
            }
        }

        /// <summary>The chapter the last Draw drew; turbo waits for a new one to be drawn.</summary>
        private Level drawnLevel;

        [System.Runtime.InteropServices.DllImport("SDL2", CallingConvention = System.Runtime.InteropServices.CallingConvention.Cdecl)]
        private static extern void SDL_HideWindow(IntPtr window);

        /// <summary>One world step of 1/60 s; Update takes several under --turbo.</summary>
        private void Step(GameTime gameTime)
        {
            if (crashAsked)
            {
                throw new InvalidOperationException("--crash asked for this");
            }

            //--- Read once, merged with any scripted keys, so the menus answer a --script run as they answer a hand.
            HandleInput();

            bool back = Controls.Pressed(Act.Back);

            HandleDisplayInput();
            StepLooks();

            // Only perform certain actions based on
            // the current game state
            switch (currentGameState)
            {
                case GameState.Start:
                    if (bootCredits)
                    {
                        bootCredits = false;
                        RollCredits();
                        break;
                    }

                    if (bootScene != null)
                    {
                        scene = Scene.Load(bootScene, Content);
                        bootScene = null;
                        currentGameState = GameState.InGame;
                        break;
                    }

                    //--- --level opens a chapter with no hand on the keyboard, which is the only
                    //--- way to watch an encounter play rather than reason about it.
                    if (bootLevel.HasValue)
                    {
                        currentGameState = GameState.InGame;
                        UpdateLevelUp();

                        //--- UpdateLevelUp rolls the ending when a chapter will not build, leaving no
                        //--- component behind. Reading through it turned a bad level file into a crash.
                        ShowLevel();
                        break;
                    }

                    if (showingOptions)
                    {
                        UpdateOptions(back);
                        break;
                    }

                    if (showingControls)
                    {
                        showingControls = !(back || ConfirmPressed());
                        break;
                    }

                    if (askingNewGame)
                    {
                        if (ConfirmPressed())
                        {
                            askingNewGame = false;
                            NewGame();
                        }
                        else if (back)
                        {
                            askingNewGame = false;
                        }

                        break;
                    }

                    if (showingMap)
                    {
                        bool wasReading = chapterMap.Reading;
                        GameLevel? picked = chapterMap.Update();

                        if (back && !wasReading)
                        {
                            showingMap = false;
                        }
                        else if (picked.HasValue)
                        {
                            showingMap = false;
                            StartChapter(picked.Value);
                        }

                        break;
                    }

                    if (Controls.Pressed(Act.Quit))
                    {
                        Exit();
                        break;
                    }

                    string chosen = titleMenu.Update();

                    if (chosen == "continue")
                    {
                        ContinueGame();
                    }
                    else if (chosen == "new")
                    {
                        //--- A journey already walked is asked about before it is wiped.
                        if (reached.Count > 0)
                        {
                            askingNewGame = true;
                        }
                        else
                        {
                            NewGame();
                        }
                    }
                    else if (chosen == "chapters")
                    {
                        SaveGame save = SaveStore.Load();
                        chapterMap.Open(reached, finished, beaten, save?.Pages, null, save?.Chapter);
                        chapterMap.InBook = false;
                        chapterMap.FigureOf = () => FigureFor(HeroSheet);
                        showingMap = true;
                    }
                    else if (chosen == "options")
                    {
                        optionsMenu.Reset();
                        showingOptions = true;
                    }
                    else if (chosen == "controls")
                    {
                        showingControls = true;
                    }
                    else if (chosen == "credits")
                    {
                        RollCredits();
                    }
                    else if (chosen == "quit")
                    {
                        Exit();
                    }
                    break;
                case GameState.InGame:
                    if (Level.VisitsDone)
                    {
                        Exit();
                    }

                    if (quitAfter > 0.0f)
                    {
                        quitAfter -= (float)gameTime.ElapsedGameTime.TotalSeconds;

                        if (quitAfter <= 0.0f)
                        {
                            timeUp = true;
                            Exit();
                        }
                    }

                    if (scene != null)
                    {
                        scene.Update(gameTime, back || ConfirmPressed());

                        if (scene.Done)
                        {
                            scene = null;

                            if (closingAfter)
                            {
                                closingAfter = false;
                                UpdateLevelUp();
                                break;
                            }

                            //--- A scene played alone has nothing after it.
                            if (currentLevelComponent == null)
                            {
                                Exit();
                            }
                        }

                        ShowLevel();
                        break;
                    }

                    if (LostTheHand())
                    {
                        SetPaused(true);
                    }
                    else if (showingOptions)
                    {
                        UpdateOptions(back);
                    }
                    else if (showingControls)
                    {
                        //--- Escape here goes back to the pause menu, not out of it.
                        showingControls = !(back || ConfirmPressed());
                    }
                    else if (showingBook)
                    {
                        UpdateBook(back);
                    }
                    else if ((Controls.Pressed(Act.Pause) || (paused && back)) && currentLevelComponent != null)
                    {
                        SetPaused(!paused);
                    }
                    else if (paused)
                    {
                        ActOnPause(pauseMenu.Update());
                    }
                    break;
                case GameState.End:
                    credits?.Update(gameTime);

                    //--- Over, or never there (Credits.json unreadable): the title, or out of a --credits run.
                    if (credits == null || credits.Done)
                    {
                        credits = null;

                        if (headless)
                        {
                            Exit();
                            break;
                        }

                        currentGameState = GameState.Start;
                        RefreshTitleMenu();
                    }

                    break;
            }

            base.Update(gameTime);

            if (Level.CameraStepsWithWorld && currentLevelComponent != null && currentLevelComponent.Visible)
            {
                currentLevelComponent.StepCamera((float)gameTime.ElapsedGameTime.TotalSeconds);
            }
        }

        /// <summary>
        /// This is called when the game should draw itself.
        /// </summary>
        /// <param name="gameTime">Provides a snapshot of timing values.</param>
        protected override void Draw(GameTime gameTime)
        {
            drawnLevel = currentLevelComponent;
            double drawStarted = frameClock.Elapsed.TotalMilliseconds;

            // Everything below draws into the offscreen target at design resolution.
            Screen.BeginDraw(GraphicsDevice);
            GraphicsDevice.Clear(Color.CornflowerBlue);

            // Only draw certain items based on
            // the current game state. Measured against the design size, not the window.
            int widthOver2 = ClientBounds.Width / 2;
            int heightOver2 = ClientBounds.Height / 2;
            switch (currentGameState)
            {
                case GameState.Start:
                    GraphicsDevice.Clear(Color.Black);
                    spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);

                    if (showingMap)
                    {
                        chapterMap.Draw(spriteBatch, titleFont, scoreFont, pixel, ClientBounds, hintFont);
                    }
                    else
                    {
                        //--- The print, Martí over its left, and the choices over the black sea.
                        spriteBatch.Draw(titleArt, ClientBounds, Color.White);
                        spriteBatch.Draw(titleMarti, TitleMartiAt, Color.White);

                        if (askingNewGame)
                        {
                            DrawNewGameAsk(widthOver2);
                        }
                        else if (!showingControls && !showingOptions)
                        {
                            titleMenu.Draw(spriteBatch, titleFont, pixel, new Vector2(widthOver2, 640), 0.8f);
                        }
                    }

                    spriteBatch.End();
                    break;
                case GameState.InGame:
                    GraphicsDevice.Clear(Color.Black);

                    break;
                case GameState.End:
                    GraphicsDevice.Clear(Color.Black);
                    credits?.Draw(spriteBatch, pixel, ClientBounds);
                    break;
            }

            // Components (Level, StatusMenu, Ambience) also draw into the target.
            base.Draw(gameTime);

            //--- Full screen and opaque, over the waiting chapter's HUD and weather.
            if (scene != null && currentGameState == GameState.InGame)
            {
                scene.Draw(spriteBatch, scoreFont, pixel, ClientBounds);
            }

            if (showingOptions && (currentGameState == GameState.Start || (currentGameState == GameState.InGame && paused)))
            {
                DrawOptions(widthOver2, heightOver2);
            }
            else if (showingControls && (currentGameState == GameState.Start || (currentGameState == GameState.InGame && paused)))
            {
                DrawControls(widthOver2);
            }
            else if (currentGameState == GameState.InGame && paused && showingBook)
            {
                DrawBook();
            }
            else if (currentGameState == GameState.InGame && paused)
            {
                DrawPause(widthOver2, heightOver2);
            }

            ApplyMood();
            Screen.EndDraw(GraphicsDevice, spriteBatch);
            DrawPressToast(gameTime);
            TakeShot(gameTime);
            TraceFrameTime(drawStarted);
        }

        private readonly System.Diagnostics.Stopwatch frameClock = System.Diagnostics.Stopwatch.StartNew();
        private double lastFrameAt;
        private double frameGapSum;
        private double frameGapWorst;
        private double drawSum;
        private int framesTimed;

        /// <summary>Under --trace, every sixty frames: how far apart frames came and how long drawing took, in ms.</summary>
        private void TraceFrameTime(double drawStarted)
        {
            if (Trace == null || currentGameState != GameState.InGame)
            {
                return;
            }

            double now = frameClock.Elapsed.TotalMilliseconds;

            if (lastFrameAt > 0.0)
            {
                double gap = now - lastFrameAt;
                frameGapSum += gap;
                frameGapWorst = Math.Max(frameGapWorst, gap);
                drawSum += now - drawStarted;
                framesTimed++;
            }

            lastFrameAt = now;

            if (framesTimed == 60)
            {
                Trace.WriteLine("    frames " + (frameGapSum / 60.0).ToString("0.0", CultureInfo.InvariantCulture) + "ms apart (worst "
                    + frameGapWorst.ToString("0.0", CultureInfo.InvariantCulture) + "), drawing "
                    + (drawSum / 60.0).ToString("0.0", CultureInfo.InvariantCulture) + "ms");
                framesTimed = 0;
                frameGapSum = 0.0;
                frameGapWorst = 0.0;
                drawSum = 0.0;
            }
        }

        /// <summary>
        /// The keys page, laid out as Fabio's old heavy metal one: red on black, keys centred on the
        /// left, what they do on the right, a rule between and a dotted line under every row.
        /// </summary>
        private void DrawControls(int widthOver2)
        {
            Color red = new Color(196, 26, 22);
            const int top = 84;
            //--- Only the rows the device in hand has an answer for.
            int pick = Controls.UsingPad ? 1 : 0;
            var shown = new List<int>();

            for (int i = 0; i < Strings.ControlRows.Length; i += 3)
            {
                if (Strings.ControlRows[i + pick].Length > 0)
                {
                    shown.Add(i);
                }
            }

            int rows = shown.Count;
            //--- Closer rows as verbs are added, so the list never runs into the back line.
            int rowHeight = Math.Min(37, (ClientBounds.Height - top - 56) / rows);
            float scale = Math.Min(0.8f, rowHeight / 46.0f);
            int left = widthOver2 - 360;
            int split = widthOver2 - 20;
            int right = widthOver2 + 360;

            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);
            spriteBatch.Draw(pixel, ClientBounds, Color.Black);

            Vector2 heading = metalFont.MeasureString(Strings.ControlsTitle) * 1.1f;
            spriteBatch.DrawString(metalFont, Strings.ControlsTitle, new Vector2((int)(widthOver2 - (heading.X / 2)), 24), red, 0.0f, Vector2.Zero, 1.1f, SpriteEffects.None, 0.0f);

            spriteBatch.Draw(pixel, new Rectangle(split, top, 1, rows * rowHeight), red * 0.55f);

            for (int i = 0; i < rows; i++)
            {
                string key = Strings.ControlRows[shown[i] + pick];
                string action = Strings.ControlRows[shown[i] + 2];
                int y = top + (i * rowHeight);

                Vector2 keySize = metalFont.MeasureString(key) * scale;
                Vector2 actionSize = metalFont.MeasureString(action) * scale;
                float middle = y + (rowHeight / 2.0f);

                spriteBatch.DrawString(metalFont, key, new Vector2((int)(((left + split) / 2) - (keySize.X / 2)), (int)(middle - (keySize.Y / 2))), red, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                spriteBatch.DrawString(metalFont, action, new Vector2(split + 18, (int)(middle - (actionSize.Y / 2))), red, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);

                for (int x = left; x < right; x += 4)
                {
                    spriteBatch.Draw(pixel, new Rectangle(x, y + rowHeight - 1, 2, 1), red * 0.45f);
                }
            }

            string backLine = Controls.UsingPad ? Strings.ControlsBackPad : Strings.ControlsBack;

            Vector2 back = metalFont.MeasureString(backLine) * 0.6f;
            spriteBatch.DrawString(metalFont, backLine, new Vector2((int)(widthOver2 - (back.X / 2)), ClientBounds.Height - 40), red * 0.7f, 0.0f, Vector2.Zero, 0.6f, SpriteEffects.None, 0.0f);
            spriteBatch.End();
        }

        private Texture2D ItemIcon(string name)
        {
            if (string.IsNullOrWhiteSpace(name))
            {
                return null;
            }

            if (!itemIcons.TryGetValue(name, out Texture2D icon))
            {
                icon = Level.HasAsset(@"Images\" + name) ? Content.Load<Texture2D>(@"Images\" + name) : null;
                itemIcons[name] = icon;
            }

            return icon;
        }

        /// <summary>The still chapter under a wash of negro, its place and date above the choices.</summary>
        private void DrawPause(int widthOver2, int heightOver2)
        {
            Color paper = new Color(239, 231, 214);

            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);
            spriteBatch.Draw(pixel, ClientBounds, new Color(20, 17, 14) * 0.74f);

            ChapterModel chapter = currentLevelComponent?.Chapter;
            string place = (Strings.World(chapter?.Place) ?? string.Empty).ToUpperInvariant();

            if (place.Length > 0)
            {
                Vector2 size = titleFont.MeasureString(place);
                spriteBatch.DrawString(titleFont, place, new Vector2((int)(widthOver2 - (size.X / 2)), heightOver2 - 170), paper);
            }

            if (!string.IsNullOrEmpty(chapter?.Date))
            {
                string date = Strings.World(chapter.Date);
                Vector2 size = scoreFont.MeasureString(date);
                spriteBatch.DrawString(scoreFont, date, new Vector2((int)(widthOver2 - (size.X / 2)), heightOver2 - 128), paper * 0.6f);
            }

            //--- Low enough that its first line clears the date over eight choices.
            pauseMenu.Draw(spriteBatch, titleFont, pixel, new Vector2(widthOver2, heightOver2 + 52), 0.85f);
            spriteBatch.End();
        }

        /// <summary>Runs the options page; closing it or switching full screen there is carried out here.</summary>
        private void UpdateOptions(bool back)
        {
            if (optionsMenu.Update() || back)
            {
                showingOptions = false;
            }

            if (optionsMenu.FullScreenChanged)
            {
                optionsMenu.FullScreenChanged = false;

                if (Screen != null && Screen.IsFullScreen != Settings.Current.FullScreen)
                {
                    Screen.ToggleFullScreen(GraphicsDevice);
                }
            }
        }

        /// <summary>True when a running chapter should stop by itself: the window is no longer in front, or the pad came unplugged.</summary>
        private bool LostTheHand()
        {
            return !paused && !headless && currentLevelComponent != null && (!IsActive || Controls.PadLost);
        }

        /// <summary>The options over a wash of negro, on the title or on the still chapter.</summary>
        private void DrawOptions(int widthOver2, int heightOver2)
        {
            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);
            spriteBatch.Draw(pixel, ClientBounds, new Color(20, 17, 14) * 0.74f);
            optionsMenu.Draw(spriteBatch, titleFont, pixel, new Vector2(widthOver2, heightOver2 + 30), 0.85f);
            spriteBatch.End();
        }

        /// <summary>--shot-native: shots at the frame's own size, not the design size.</summary>
        private static bool nativeShots;

        /// <summary>--shot: where to save one frame, so a change to how something looks can be seen.</summary>
        private static string shotPath;

        /// <summary>--shot-at: seconds to wait first, so the chapter card is over and the world has settled.</summary>
        private static float shotAfter = 4.0f;

        /// <summary>--shots: how many frames make a strip, numbered beside the --shot path; --shot-step: seconds between them.</summary>
        private static int shotsLeft;
        private static float shotStep = 0.1f;
        private static int shotIndex;

        /// <summary>Saves one frame and forgets the path, so a run leaves exactly one image, or one strip with --shots.</summary>
        private void TakeShot(GameTime gameTime)
        {
            if (shotPath == null)
            {
                return;
            }

            //--- In the world's time, by its own steps: under --turbo a loaded machine plays more than one update a frame.
            shotAfter -= turbo > 1 ? (tapClock - shotClock) / 60.0f : (float)gameTime.ElapsedGameTime.TotalSeconds;
            shotClock = tapClock;

            if (shotAfter > 0.0f)
            {
                return;
            }

            string path = shotPath;

            if (shotsLeft > 0)
            {
                path = System.IO.Path.Combine(System.IO.Path.GetDirectoryName(shotPath) ?? string.Empty,
                    System.IO.Path.GetFileNameWithoutExtension(shotPath) + "_" + shotIndex.ToString("000", CultureInfo.InvariantCulture) + System.IO.Path.GetExtension(shotPath));
                shotIndex++;
                shotAfter += shotStep;

                if (--shotsLeft == 0)
                {
                    shotPath = null;
                }
            }
            else
            {
                shotPath = null;
            }

            try
            {
                Screen.Capture(GraphicsDevice, spriteBatch, path);
                if (currentLevelComponent != null)
                {
                    System.IO.File.WriteAllText(path + ".camera", currentLevelComponent.ShotCamera);
                    System.IO.File.WriteAllText(path + ".bodies", FormattableString.Invariant($"clock\t{tapClock / 60.0f:F3} 0 0 0\n") + currentLevelComponent.ShotBodies);
                }
                //--- The time the save took is not played: a strip's frames are its step apart in the world.
                ResetElapsedTime();

                if (Trace != null)
                {
                    Trace.WriteLine("    shot saved to " + path);
                }
            }
            catch (Exception e)
            {
                SecondaryConsole = "Shot failed: " + e.Message;
            }
        }

        /// <summary>Names the press setting for a moment after F4. Drawn over the finished image, so the pass never touches it.</summary>
        private void DrawPressToast(GameTime gameTime)
        {
            if (pressToastRemaining <= 0.0f || scoreFont == null)
            {
                return;
            }

            pressToastRemaining -= (float)gameTime.ElapsedGameTime.TotalSeconds;

            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);
            spriteBatch.DrawString(scoreFont, pressToast, new Vector2(13, 11), Color.Black, 0, Vector2.Zero, 0.7f, SpriteEffects.None, 0);
            spriteBatch.DrawString(scoreFont, pressToast, new Vector2(12, 10), Color.Gold, 0, Vector2.Zero, 0.7f, SpriteEffects.None, 0);
            spriteBatch.End();
        }

        /// <summary>
        /// Fullscreen toggle and window scaling, handled regardless of game state.
        /// </summary>
        private void HandleDisplayInput()
        {
            KeyboardState keys = Keyboard.GetState();

            bool altEnter = keys.IsKeyDown(Keys.Enter)
                && (keys.IsKeyDown(Keys.LeftAlt) || keys.IsKeyDown(Keys.RightAlt));

            if ((WasPressed(keys, Keys.F11) || (altEnter && !previousKeyboardState.IsKeyDown(Keys.Enter)))
                && Screen != null)
            {
                Screen.ToggleFullScreen(GraphicsDevice);
                Settings.Current.FullScreen = Screen.IsFullScreen;
                Settings.Save();
            }
            else if (WasPressed(keys, Keys.F1) && Screen != null)
            {
                Screen.SetWindowScale(GraphicsDevice, 1.0f);
            }
            else if (WasPressed(keys, Keys.F2) && Screen != null)
            {
                Screen.SetWindowScale(GraphicsDevice, 1.5f);
            }
            else if (WasPressed(keys, Keys.F3) && Screen != null)
            {
                Screen.SetWindowScale(GraphicsDevice, 2.0f);
            }
            else if (WasPressed(keys, Keys.F4))
            {
                //--- Off, paper only, half press, full press.
                pressSetting = (pressSetting + 1) % PressSettings.Length;
                ApplySilkscreen();
            }
            else if (WasPressed(keys, Keys.F5))
            {
                //--- The men's looks in turn, to compare (Fabio, 2026-12-24); it stays through the chapters after.
                NextLook();
            }

            previousKeyboardState = keys;
        }

        private bool WasPressed(KeyboardState keys, Keys key)
        {
            return keys.IsKeyDown(key) && previousKeyboardState.IsKeyUp(key);
        }


        public static void PlayCue(string cueName)
        {
            AudioManager.PlayCue(cueName);
        }

        public void AddScore(int score)
        {
            currentScore += score;
        }

        /// <summary>Keys --hold pins down for the whole run. Empty unless the flag was given.</summary>
        private static Keys[] heldKeys = new Keys[0];

        /// <summary>Keys --tap presses and releases in turn, for anything that counts fresh presses.</summary>
        private static Tap[] tappedKeys = new Tap[0];

        /// <summary>Frames a tapped key is down, and then up, which comes out at about five taps a second.</summary>
        private const int TapFrames = 6;

        private static int tapClock;

        /// <summary>The step the last frame was drawn after, for the shots' time.</summary>
        private int shotClock;

        /// <summary>
        /// One --tap key and how long it is held. The default six frames is a mash, which is what a
        /// struggle wants; a jump wants longer, because the height is variable and a press let go
        /// early is cut to <see cref="MovementProfile.JumpCutMultiplier"/>. A run that cannot press
        /// a key for as long as a hand does cannot measure what a hand can reach.
        /// </summary>
        private readonly struct Tap
        {
            public Tap(Keys key, int down, int up)
            {
                this.Key = key;
                this.Down = down;
                this.Up = up;
            }

            public Keys Key { get; }

            public int Down { get; }

            public int Up { get; }
        }

        private void HandleInput()
        {
            keyboardState = hidden ? new KeyboardState() : Keyboard.GetState();

            //--- A held key has exactly one rising edge, at the start, so nothing that counts fresh
            //--- presses — struggling out of a trap — can be driven by --hold at all. --tap gives it
            //--- an edge every time round, which is the difference between leaning and fighting.
            //--- Each key keeps its own cycle, so one run can mash a direction and hold a jump.
            int frame = tapClock++;
            bool anyTapDown = false;

            for (int i = 0; i < tappedKeys.Length; i++)
            {
                if (frame % (tappedKeys[i].Down + tappedKeys[i].Up) < tappedKeys[i].Down)
                {
                    anyTapDown = true;
                    break;
                }
            }

            float seconds = frame / 60.0f;
            bool anyStepDown = false;

            for (int i = 0; i < scriptedSteps.Length; i++)
            {
                anyStepDown |= seconds >= scriptedSteps[i].From && seconds < scriptedSteps[i].To;
            }

            if (heldKeys.Length == 0 && !anyTapDown && !anyStepDown)
            {
                Controls.Read(keyboardState);
                return;
            }

            //--- Pinned for a headless run, so anything that needs the act key or the fire key can be
            //--- watched under --trace instead of argued about. Synthetic keystrokes from outside the
            //--- process land about one time in three; this always lands. Merged into the real state
            //--- rather than replacing it, so a hand on the keyboard still works while it is on.
            var down = new List<Keys>(keyboardState.GetPressedKeys());
            down.AddRange(heldKeys);

            for (int i = 0; i < tappedKeys.Length; i++)
            {
                if (frame % (tappedKeys[i].Down + tappedKeys[i].Up) < tappedKeys[i].Down)
                {
                    down.Add(tappedKeys[i].Key);
                }
            }

            for (int i = 0; i < scriptedSteps.Length; i++)
            {
                if (seconds >= scriptedSteps[i].From && seconds < scriptedSteps[i].To)
                {
                    down.AddRange(scriptedSteps[i].Keys);
                }
            }

            keyboardState = new KeyboardState(down.ToArray());
            Controls.Read(keyboardState);
        }

        /// <summary>Reads "X,Right" into keys, ignoring any name XNA does not know.</summary>
        private static Keys[] ParseKeys(string names)
        {
            var keys = new List<Keys>();

            foreach (string name in names.Split(','))
            {
                if (Enum.TryParse(name.Trim(), true, out Keys key))
                {
                    keys.Add(key);
                }
            }

            return keys.ToArray();
        }

        /// <summary>Keys --script holds between two times, so a run can walk up to something and then act on it.</summary>
        private static ScriptStep[] scriptedSteps = new ScriptStep[0];

        private readonly struct ScriptStep
        {
            public ScriptStep(Keys[] keys, float from, float to)
            {
                this.Keys = keys;
                this.From = from;
                this.To = to;
            }

            public Keys[] Keys { get; }

            public float From { get; }

            public float To { get; }
        }

        /// <summary>Reads "Right@0-1.5;A,Left@1.5-6" into steps: the keys, then the seconds they are held from and to.</summary>
        private static ScriptStep[] ParseScript(string script)
        {
            var steps = new List<ScriptStep>();

            foreach (string step in script.Split(';'))
            {
                string[] parts = step.Split('@');
                string[] window = parts.Length == 2 ? parts[1].Split('-') : new string[0];

                if (window.Length == 2
                    && float.TryParse(window[0], NumberStyles.Float, CultureInfo.InvariantCulture, out float from)
                    && float.TryParse(window[1], NumberStyles.Float, CultureInfo.InvariantCulture, out float to))
                {
                    steps.Add(new ScriptStep(ParseKeys(parts[0]), from, to));
                }
            }

            return steps.ToArray();
        }

        /// <summary>Reads "Left,Space:24:12" into taps: the key, frames down, frames up.</summary>
        private static Tap[] ParseTaps(string names)
        {
            var taps = new List<Tap>();

            foreach (string name in names.Split(','))
            {
                string[] parts = name.Split(':');

                if (!Enum.TryParse(parts[0].Trim(), true, out Keys key))
                {
                    continue;
                }

                int down = parts.Length > 1 && int.TryParse(parts[1], out int held) && held > 0 ? held : TapFrames;
                int up = parts.Length > 2 && int.TryParse(parts[2], out int clear) && clear > 0 ? clear : TapFrames;

                taps.Add(new Tap(key, down, up));
            }

            return taps.ToArray();
        }

        /// <summary>Clear water's pass, or null, and the flat print stands in for it.</summary>
        public static WaterLook Water;

        private void LoadWater()
        {
            try
            {
                Water = new WaterLook(GraphicsDevice, Content.Load<Effect>(@"Effects\Water"));
            }
            catch (Exception e)
            {
                SecondaryConsole = "Water effect failed to load: " + e.Message;
                Water = null;
            }
        }

        private static float moodSaturation = 1.0f;
        private static float moodVignette;
        private static bool moodChanged;

        /// <summary>A chapter's mood where the view is: how much colour is left, and how much more the edges close in.</summary>
        public static void SetMood(float saturation, float vignette)
        {
            if (saturation == moodSaturation && vignette == moodVignette)
            {
                return;
            }

            moodSaturation = saturation;
            moodVignette = vignette;
            moodChanged = true;
        }

        /// <summary>Hands a changed mood to the post pass, before the frame goes through it.</summary>
        private void ApplyMood()
        {
            if (!moodChanged || silkscreen == null || Screen == null)
            {
                return;
            }

            moodChanged = false;
            SetSilkscreen("Saturation", moodSaturation);
            SetSilkscreen("MoodVignette", moodVignette);
            PressSetting setting = PressSettings[pressSetting];
            Screen.PostEffect = setting.Inks > 0.0f || setting.Grain > 0.0f || setting.Vignette > 0.0f || moodSaturation < 1.0f || moodVignette > 0.0f
                ? silkscreen
                : null;
        }

        /// <summary>Loads the silkscreen post pass and seeds it with the ink set. A missing effect is not fatal.</summary>
        private void LoadSilkscreen()
        {
            try
            {
                silkscreen = Content.Load<Effect>(@"Effects\Silkscreen");
            }
            catch (Exception e)
            {
                SecondaryConsole = "Silkscreen effect failed to load: " + e.Message;
                return;
            }

            SetSilkscreen("Ink0", new Vector3(0.702f, 0.184f, 0.149f)); // rojo
            SetSilkscreen("Ink1", new Vector3(0.086f, 0.439f, 0.416f)); // turquesa
            SetSilkscreen("Ink2", new Vector3(0.722f, 0.506f, 0.110f)); // ocre
            SetSilkscreen("Ink3", new Vector3(0.078f, 0.067f, 0.055f)); // negro
            SetSilkscreen("Ink4", new Vector3(0.937f, 0.906f, 0.839f)); // papel

            //--- Grain is sized in design pixels, so it does not grow with the window.
            SetSilkscreen("ScreenSize", new Vector2(DesignWidth, DesignHeight));
            SetSilkscreen("Saturation", 1.0f);
            SetSilkscreen("MoodVignette", 0.0f);

            ApplySilkscreen();
        }

        /// <summary>Sets a parameter if the compiled effect has one, so a stale shader shows a message rather than crashing at startup.</summary>
        private void SetSilkscreen(string name, Vector3 value)
        {
            EffectParameter parameter = silkscreen.Parameters[name];

            if (parameter == null)
            {
                SecondaryConsole = "Silkscreen has no parameter " + name + "; rebuild the effect.";
                return;
            }

            parameter.SetValue(value);
        }

        private void SetSilkscreen(string name, Vector2 value)
        {
            EffectParameter parameter = silkscreen.Parameters[name];

            if (parameter == null)
            {
                SecondaryConsole = "Silkscreen has no parameter " + name + "; rebuild the effect.";
                return;
            }

            parameter.SetValue(value);
        }

        private void SetSilkscreen(string name, float value)
        {
            EffectParameter parameter = silkscreen.Parameters[name];

            if (parameter == null)
            {
                SecondaryConsole = "Silkscreen has no parameter " + name + "; rebuild the effect.";
                return;
            }

            parameter.SetValue(value);
        }

        /// <summary>Pushes the current press setting and attaches or detaches the pass.</summary>
        private void ApplySilkscreen()
        {
            if (silkscreen == null || Screen == null)
            {
                return;
            }

            PressSetting setting = PressSettings[pressSetting];

            SetSilkscreen("Strength", setting.Inks);
            SetSilkscreen("Grain", setting.Grain);
            SetSilkscreen("Vignette", setting.Vignette);

            HazeStrength = setting.Haze;

            //--- The pass itself is only worth attaching when something in the shader is non-zero, a mood included.
            Screen.PostEffect = setting.Inks > 0.0f || setting.Grain > 0.0f || setting.Vignette > 0.0f || moodSaturation < 1.0f || moodVignette > 0.0f
                ? silkscreen
                : null;

            pressToast = string.Format(
                "F4  press: {0}   inks {1:0.00}  grain {2:0.00}  vignette {3:0.00}  haze {4:0.00}",
                setting.Name,
                setting.Inks,
                setting.Grain,
                setting.Vignette,
                setting.Haze);
            pressToastRemaining = PressToastSeconds;
        }

        /// <summary>The chapter after the one in play: IsFinal ends it, then Next, then the next authored file.</summary>
        private GameLevel? NextChapter()
        {
            if (bootLevel.HasValue)
            {
                GameLevel asked = bootLevel.Value;
                bootLevel = null;
                return asked;
            }

            if (currentLevel == GameLevel.Start)
            {
                return FirstChapter;
            }

            ChapterModel chapter = currentLevelComponent?.Chapter;

            if (chapter != null && chapter.IsFinal)
            {
                return null;
            }

            //--- The story never walks into the test chapters; only --level opens them.
            if (chapter != null && chapter.Next.HasValue && (currentLevel.IsTest() || !chapter.Next.Value.IsTest()))
            {
                return chapter.Next.Value;
            }

            foreach (GameLevel level in Enum.GetValues<GameLevel>())
            {
                if (level > currentLevel && level.IsTest() == currentLevel.IsTest() && LevelSerializer.Exists(level))
                {
                    return level;
                }
            }

            return null;
        }

        public void UpdateLevelUp()
        {
            //--- Chapter order comes from the level files now, not a switch here.
            GameLevel? following = NextChapter();

            //--- The chapter being left was played to its end, unless this is the title opening one.
            if (currentLevel != GameLevel.Start && !resuming && !finished.Contains(currentLevel))
            {
                finished.Add(currentLevel);
            }

            if (following == null)
            {
                //--- The last chapter may close on a scene (L14's poster): the game ends when it does.
                string closing = currentLevelComponent?.Chapter?.Closing;
                if (!closed && Scene.Exists(closing))
                {
                    closed = true;
                    scene = Scene.Load(closing, Content);
                    if (scene != null)
                    {
                        closingAfter = true;
                        ShowLevel();
                        return;
                    }
                }

                closed = false;
                SaveProgress(true);
                this.EndGame();
                return;
            }

            //--- Under --trace, so a chapter handing over can be seen rather than assumed.
            if (Trace != null)
            {
                Trace.WriteLine("    chapter " + currentLevel + " -> " + following.Value);
            }

            currentLevel = following.Value;

            AudioManager.StopTrack();

            this.Components.Remove(currentLevelComponent);

            if (currentLevelComponent != null)
            {
                currentLevelComponent.Dispose();
            }

            Level next = LevelBuilder.BuildLevel(this, currentLevel);

            // Only L1 is authored. Reaching the WarpFriend used to advance to L2, get null
            // back, and throw from Components.Add; roll the ending instead.
            if (next == null)
            {
                currentLevelComponent = null;
                this.EndGame();
                return;
            }

            currentLevelComponent = next;
            this.Components.Add(currentLevelComponent);

            //--- What the chapter can assume he carries, so one opened from the map or by --level is not missing it.
            CurrentRun.Carry(next.Chapter?.Carries);

            //--- Entered from its start, a chapter may open on a scene; it waits, built, until the scene is over.
            if (!resuming && !skipOpening)
            {
                scene = Scene.Load(next.Chapter?.Opening, Content);
                ShowLevel();
            }

            skipOpening = false;

            if (!reached.Contains(currentLevel))
            {
                reached.Add(currentLevel);
            }

            //--- A chapter opened is a place to come back to; a continue keeps the checkpoint it came for.
            if (!resuming)
            {
                SaveProgress();
            }
        }

        /// <summary>Writes where the player is: the chapter, its respawn and memory, and every chapter reached and finished.</summary>
        public void SaveProgress(bool ended = false)
        {
            if (currentLevelComponent == null || currentLevel == GameLevel.Start)
            {
                return;
            }

            //--- The game played to its end: every chapter finished on the way earns its star.
            if (ended)
            {
                beaten = System.Linq.Enumerable.ToList(System.Linq.Enumerable.Union(beaten, finished));
            }

            SaveGame save = new SaveGame
            {
                Chapter = currentLevel,
                Ended = ended,
                Reached = new List<GameLevel>(reached),
                Finished = new List<GameLevel>(finished),
                Beaten = new List<GameLevel>(beaten),
                RememberedSignals = new List<string>(CurrentRun.RememberedSignals),
                Items = new List<string>(CurrentRun.Items),
                Counts = new Dictionary<string, int>(CurrentRun.Counts),
                Pages = new List<string>(CurrentRun.Pages),
                Log = new List<LogEntry>(CurrentRun.Log),
                Verbs = new Dictionary<string, int>(CurrentRun.Verbs),
                Gathered = new Dictionary<string, int>(CurrentRun.Gathered),
            };

            currentLevelComponent.WriteInto(save);
            SaveStore.Write(save);
        }

        /// <summary>Rebuilds the title's list from the save on disk: Continue only when it has a chapter to open.</summary>
        private void RefreshTitleMenu()
        {
            SaveGame save = SaveStore.Load();
            reached = save?.Reached ?? new List<GameLevel>();
            finished = save?.Finished ?? new List<GameLevel>();
            beaten = save?.Beaten ?? new List<GameLevel>();

            titleMenu.Clear();

            if (save != null && save.CanContinue)
            {
                titleMenu.Add(() => Strings.Continue, "continue");
            }

            titleMenu.Add(() => Strings.NewGame, "new");

            //--- The chapters only once one has been reached: a new journey has nothing on the map to choose.
            if (reached.Count > 0)
            {
                titleMenu.Add(() => Strings.Chapters, "chapters");
            }

            titleMenu.Add(() => Strings.Options, "options").Add(() => Strings.Controls, "controls").Add(() => Strings.Credits, "credits").Add(() => Strings.Quit, "quit");
        }

        /// <summary>
        /// The first chapter from its start, a new journey: the chapters reached and finished, the pages and the jolongo are
        /// forgotten, so the map holds only what this game has walked. The save is written over when the chapter opens.
        /// </summary>
        private void NewGame()
        {
            reached = new List<GameLevel>();
            finished = new List<GameLevel>();
            CurrentRun.Reset();
            currentGameState = GameState.InGame;
            PlayCue("Start");
            UpdateLevelUp();

            //--- UpdateLevelUp rolls the ending when a chapter will not build, leaving no
            //--- component behind. Reading through it turned a bad level file into a crash.
            ShowLevel();
        }

        /// <summary>The title's question before a new game wipes the journey: a paper card over the sea where the choices were.</summary>
        private void DrawNewGameAsk(int widthOver2)
        {
            Rectangle card = new Rectangle(widthOver2 - 330, 560, 660, 170);
            spriteBatch.Draw(pixel, new Rectangle(card.X + 4, card.Y + 4, card.Width, card.Height), BookKey);
            spriteBatch.Draw(pixel, card, BookPaper);
            spriteBatch.Draw(pixel, new Rectangle(card.X, card.Y, 10, card.Height), BookRojo);

            Vector2 ask = titleFont.MeasureString(Strings.NewGameAsk) * 0.8f;
            spriteBatch.DrawString(titleFont, Strings.NewGameAsk, new Vector2((int)(widthOver2 - (ask.X / 2.0f)), card.Y + 18), BookRojo, 0.0f, Vector2.Zero, 0.8f, SpriteEffects.None, 0.0f);
            Vector2 warn = scoreFont.MeasureString(Strings.NewGameWarn);
            float fit = Math.Min(1.0f, (card.Width - 40) / warn.X);
            spriteBatch.DrawString(scoreFont, Strings.NewGameWarn, new Vector2((int)(widthOver2 - (warn.X * fit / 2.0f)), card.Y + 72), BookKey, 0.0f, Vector2.Zero, fit, SpriteEffects.None, 0.0f);
            string yesNo = Controls.UsingPad ? Strings.NewGameYesNoPad : Strings.NewGameYesNo;
            Vector2 answer = titleFont.MeasureString(yesNo) * 0.6f;
            spriteBatch.DrawString(titleFont, yesNo, new Vector2((int)(widthOver2 - (answer.X / 2.0f)), card.Y + 116), BookKey * 0.8f, 0.0f, Vector2.Zero, 0.6f, SpriteEffects.None, 0.0f);
        }

        /// <summary>Runs and draws the chapter, unless its opening scene is still playing over it.</summary>
        private void ShowLevel()
        {
            if (currentLevelComponent != null)
            {
                currentLevelComponent.Enabled = scene == null;
                currentLevelComponent.Visible = scene == null;
            }
        }

        /// <summary>A chapter chosen on the map, from its start, with the jolongo and the pages as the save has them. Where he was is written over when it opens.</summary>
        private void StartChapter(GameLevel level)
        {
            CurrentRun.Reset();

            //--- Going back for a page missed is the point of choosing a chapter played before; the bag comes with him.
            SaveGame save = SaveStore.Load();
            CurrentRun.Items.UnionWith(save?.Items ?? new List<string>());
            CurrentRun.Restore(save?.Counts);
            CurrentRun.Pages.AddRange(save?.Pages ?? new List<string>());
            CurrentRun.Restore(save?.Log, save?.Verbs);
            CurrentRun.RestoreGathered(save?.Gathered);

            currentGameState = GameState.InGame;
            bootLevel = level;
            UpdateLevelUp();
            ShowLevel();
        }

        /// <summary>Opens the saved chapter and puts it back as its last checkpoint left it.</summary>
        private void ContinueGame()
        {
            SaveGame save = SaveStore.Load();

            if (save == null || !save.CanContinue)
            {
                NewGame();
                return;
            }

            CurrentRun.Reset();
            foreach (string remembered in save.RememberedSignals)
            {
                CurrentRun.RememberedSignals.Add(remembered);
            }

            CurrentRun.Items.UnionWith(save.Items ?? new List<string>());
            CurrentRun.Restore(save.Counts);
            CurrentRun.Pages.AddRange(save.Pages ?? new List<string>());
            CurrentRun.Restore(save.Log, save.Verbs);
            CurrentRun.RestoreGathered(save.Gathered);

            currentGameState = GameState.InGame;
            bootLevel = save.Chapter;
            resuming = true;
            UpdateLevelUp();
            resuming = false;

            if (currentLevelComponent != null)
            {
                currentLevelComponent.Enabled = true;
                currentLevelComponent.Visible = true;
                currentLevelComponent.Resume(save);
            }
        }

        /// <summary>Stops the chapter where it is and opens the pause menu over it, or closes it and lets the chapter run.</summary>
        private void SetPaused(bool value)
        {
            paused = value && currentLevelComponent != null;
            showingControls = false;
            showingBook = false;
            showingOptions = false;

            if (currentLevelComponent != null)
            {
                currentLevelComponent.Enabled = !paused;
                currentLevelComponent.Paused = paused;
            }

            if (paused)
            {
                pauseMenu.Reset();
            }

            Trace?.WriteLine(paused ? "    paused" : "    resumed");
        }

        private void ActOnPause(string action)
        {
            switch (action)
            {
                case "resume":
                    SetPaused(false);
                    break;

                case "checkpoint":
                    SetPaused(false);
                    currentLevelComponent.RestartFromCheckpoint();
                    Trace?.WriteLine("    restarted from checkpoint at " + (int)currentLevelComponent.PlayerStartPosition.X + "," + (int)currentLevelComponent.PlayerStartPosition.Y);
                    break;

                case "options":
                    optionsMenu.Reset();
                    showingOptions = true;
                    break;

                case "controls":
                    showingControls = true;
                    break;

                case "status":
                    OpenBook(BookTab.Status);
                    break;

                case "backpack":
                    OpenBook(BookTab.Inventory);
                    break;

                case "map":
                    OpenBook(BookTab.Map);
                    break;

                case "title":
                    ReturnToTitle();
                    break;

                case "quit":
                    Exit();
                    break;
            }
        }

        /// <summary>Leaves the chapter for the title. The save already holds the last checkpoint, so Continuar comes back to it.</summary>
        /// <summary>Enter or Space this frame and not the last, for closing a page; Alt+Enter is the full screen toggle, not a choice.</summary>
        private bool ConfirmPressed()
        {
            return Controls.Pressed(Act.Confirm);
        }

        private void ReturnToTitle()
        {
            paused = false;
            showingControls = false;
            showingBook = false;
            showingOptions = false;

            if (currentLevelComponent != null)
            {
                currentLevelComponent.Enabled = false;
                currentLevelComponent.Visible = false;
                Components.Remove(currentLevelComponent);
                currentLevelComponent.Dispose();
                currentLevelComponent = null;
            }

            currentGameState = GameState.Start;
            InitializeGameStatus();
            RefreshTitleMenu();
        }

        /// <summary>The end credits over the whole screen; when they are over, the title.</summary>
        private void RollCredits()
        {
            currentGameState = GameState.End;
            credits = Credits.Load(Content, titleArt);
        }

        private void EndGame()
        {
            this.InitializeGameStatus();
            RollCredits();

            // May already be gone: UpdateLevelUp removes the old level before building the next.
            if (currentLevelComponent == null)
            {
                return;
            }

            currentLevelComponent.Enabled = false;
            currentLevelComponent.Visible = false;
            Components.Remove(currentLevelComponent);
            currentLevelComponent.Dispose();
            currentLevelComponent = null;
        }

        private void InitializeGameStatus()
        {
            currentLevel = GameLevel.Start;
            CurrentRun.Reset();
            AudioManager.StopTrack();
        }
    }
}