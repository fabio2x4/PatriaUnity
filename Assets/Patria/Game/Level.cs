using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Audio;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Input;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Particles;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Services.Levels;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Services.Events;
using PMGuanabo2x4.Services.Presentation;
using PMGuanabo2x4.Services.Sheets;
using PMGuanabo2x4.Services.Triggers;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>
    /// This is a game component that implements IUpdateable.
    /// </summary>
    public partial class Level : DrawableGameComponent
    {
        public bool ShowConsole { get; set; } = false;

        #region FIELDS
        private SpriteBatch spriteBatch;
        private UserControlledSprite Player;

        /// <summary>The player, for the pause book's status leaf: what he holds and what he swings.</summary>
        public UserControlledSprite Hero => Player;

        private Viewport viewport;

        private List<Sprite> EnemySprites = new List<Sprite>();
        private List<Sprite> NeutralSprites = new List<Sprite>();
        private AmbienceComponent Ambience;

        //--- World Objects and Models
        public List<Sprite> EnemiesProjectiles = new List<Sprite>();
        private List<AnimatedSpriteModel> AnimatedSpriteModels;
        public List<SpriteModelBase> StillObjectModels;
        public List<StillObject> StillObjects;
        private readonly SolidIndex solidIndex = new SolidIndex();
        public List<Texture2D> TexturesRepository;
        public CommonTextures CommonTextures;

        //--- Level key logic objects
        private AutomatedSprite LevelStep1Actor;
        private AutomatedSprite LevelEndActor;
        private List<AnimatedSpriteModel> LevelActorModels;

        //--- Particle Engines
        public List<ParticleEngineBase> ParticleEngines = new List<ParticleEngineBase>();
        public ParticleEngineBuilder ParticleEngineBuilder;

        //--- Background Layers
        private List<Layer> TopYAxisLayers = new List<Layer>();
        private List<Layer> BottomYAxisLayers = new List<Layer>();
        private List<LayerModel> LayerModel;

        //--- CONTROL VARIABLES
        private int enemySpawnMinMilliseconds = 3000;
        private int enemySpawnMaxMilliseconds = 5000;

        /// <summary>Shortest gap the ramp may reach. Without it the min goes negative and spawns every frame.</summary>
        private const int spawnFloorMilliseconds = 400;

        private int enemyMinSpeed = 1;
        private int enemyMaxSpeed = 5;
        private int nextSpawnTime = 333;
        private int likelihoodAutomated = 65;
        private int nextSpawnTimeChange = 5000;
        private int timeSinceLastSpawnTimeChange = 0;

        /// <summary>Where the player starts when the level file does not say. Its "PlayerStart" overrides this.</summary>
        public static readonly Vector2 PlayerDefaultStartPosition = new Vector2(133, 133);//--- 133 - 5599 - 13333 - 18333 - 20333 - 22833
        public Vector2 PlayerStartPosition = PlayerDefaultStartPosition;
        /// <summary>Respawn points from the level file, in ascending X. Empty means a death returns to the start.</summary>
        private List<Vector2> checkpoints = new List<Vector2>();

        /// <summary>The checkpoint being walked toward. Advances past one whether it is adopted or refused.</summary>
        private int nextCheckpoint;

        /// <summary>What had already happened when the last checkpoint was passed, so a death does not undo it.</summary>
        private readonly ChapterMemory memory = new ChapterMemory();

        /// <summary>Spawn points found standing inside geometry at build time, for the debug console.</summary>
        private string spawnProblems = string.Empty;

        /// <summary>What the distance washes toward. The paper ink unless the chapter names another.</summary>
        private Color haze = PaperInk;

        /// <summary>papel #EFE7D6, the ground the whole ink set is printed on.</summary>
        private static readonly Color PaperInk = new Color(239, 231, 214);

        /// <summary>The chapter's lightning, or null when its storm has none.</summary>
        private Lightning lightning;

        /// <summary>Blown sand and spray, or null in still air.</summary>
        private StormDust dust;

        /// <summary>The halftone shafts of light, or null when the chapter has none.</summary>
        private LightPlate lightPlate;

        public StatusMenu Menu;

        private string CueName;
        private string LevelName { get; set; }
        private string LevelContentLocation { get; set; }

        private ContentManager levelContent;

        /// <summary>Chapter metadata read from the level file: card text, signature ink, what follows.</summary>
        public ChapterModel Chapter { get; private set; }

        /// <summary>True while the pause menu is open over the chapter, so nothing of the chapter's own draws over it.</summary>
        public bool Paused { get; set; }

        /// <summary>What the chapter said the kill line is, or null for the old screen-deep plane.</summary>
        private float? authoredDeathY;

        /// <summary>
        /// The line below which a fall is fatal. The old rule was a plane one screen down, which caps
        /// how deep a chapter may go at the height of the window and is arbitrary for anything that
        /// scrolls; a chapter that wants a pool deeper than that, or a pit shallower, says so.
        /// </summary>
        public float DeathY
        {
            get { return authoredDeathY ?? (WorldBottom - (Player == null ? 0.0f : Player.FrameSizeY / 2.0f)); }
        }

        /// <summary>The top of the world in world Y: negative, so every chapter climbs; 0 only for a chapter that says it is one screen tall.</summary>
        public float TopY { get; private set; }

        /// <summary>How high a chapter that does not say climbs: one screen above the ground.</summary>
        private const float DefaultTopY = -768.0f;

        /// <summary>How far the view sinks before the near grass has gone altogether.</summary>
        /// <summary>Where the near grass is not drawn, as the chapter names it.</summary>
        private List<Vector2> bare;

        /// <summary>How far the grass fades out at the ends of a bare span.</summary>
        private const float BareFall = 400.0f;

        /// <summary>Drawing kept to the scissor rectangle: a layer cut at a wall.</summary>
        private static readonly RasterizerState Scissored = new RasterizerState { CullMode = CullMode.None, ScissorTestEnable = true };

        /// <summary>How much of the near grass shows with the view centred on x: none inside a bare span, all well clear of one.</summary>
        private float GrassAt(float x)
        {
            float shown = 1.0f;

            for (int i = 0; bare != null && i < bare.Count; i++)
            {
                float outside = Math.Max(bare[i].X - x, x - bare[i].Y);
                shown = Math.Min(shown, MathHelper.Clamp(outside / BareFall, 0.0f, 1.0f));
            }

            return shown;
        }

        /// <summary>The bottom of what the camera may show, in world Y: one screen down unless the chapter goes deeper, into a well or a cave.</summary>
        public float WorldBottom { get; private set; }

        /// <summary>Level-scoped signals, so a lever and a door need not know about each other.</summary>
        public EventBus Events { get; private set; }

        private readonly List<TriggerVolume> triggers = new List<TriggerVolume>();
        private List<TriggerModel> triggerModels = new List<TriggerModel>();

        private readonly List<Reaction> reactions = new List<Reaction>();
        private List<ReactionModel> reactionModels = new List<ReactionModel>();

        //--- Emitters that run all chapter, kept apart from the transient explosion engines so
        //--- they can be culled by distance without touching anything combat spawns.
        private readonly List<ParticleEngineBase> ambientEmitters = new List<ParticleEngineBase>();
        private List<EmitterModel> emitterModels = new List<EmitterModel>();

        /// <summary>How far outside the view an ambient emitter still runs.</summary>
        private const float EmitterCullMargin = 300.0f;

        /// <summary>Set by a reaction; acted on at the end of the frame so the level is not disposed mid-update.</summary>
        private bool chapterEndRequested;

        /// <summary>Current shake amplitude in pixels, decaying toward zero.</summary>
        private float shake;

        /// <summary>World X the camera is cutting away to, while focusRemaining lasts.</summary>
        private float focusX;

        private float focusRemaining;

        /// <summary>0 the player is framed, 1 the cutaway point is. Ramped, never switched.</summary>
        private float focusBlend;

        /// <summary>Advances the shake oscillation independently of the camera.</summary>
        private float shakePhase;

        private const float ShakeDecayRate = 6.0f;

        private ChapterCard chapterCard;
        private SpriteFont cardTitleFont;
        private SpriteFont cardBodyFont;

        #endregion

        /// <summary>Removes Menu and Ambience from Game.Components; they accumulated on every level change.</summary>
        protected override void Dispose(bool disposing)
        {
            if (disposing)
            {
                Game.Components.Remove(Menu);
                Game.Components.Remove(Ambience);

                //--- Frees this chapter's textures; nothing outside the level may hold a reference past this.
                if (levelContent != null)
                {
                    levelContent.Unload();
                    levelContent.Dispose();
                    levelContent = null;
                }

                DisposeSilhouettes();
            }

            base.Dispose(disposing);
        }

        /// <summary>Level-scoped content. Disposed with the level, so a chapter's art does not stay resident after it ends.</summary>
        public ContentManager Content
        {
            get { return levelContent; }
        }

        public Level(Game game)
            : base(game)
        {
            this.levelContent = new Services.SortedContent(game.Services, game.Content.RootDirectory);
        }

        public Level(
            Game game,
            LevelBuildCommand command)
            : base(game)
        {
            this.CueName = command.CueName;
            this.LayerModel = command.BackGroundList;
            this.PlayerStartPosition = Game2x4.StartOverride ?? command.PlayerStart ?? PlayerDefaultStartPosition;
            this.checkpoints = command.Checkpoints ?? new List<Vector2>();
            this.haze = ParseHaze(command.Haze);
            this.chapterHaze = this.haze;
            this.AnimatedSpriteModels = command.WorldSprites;
            this.StillObjectModels = command.WorldObjects;
            this.StillObjects = new List<StillObject>();
            this.TexturesRepository = new List<Texture2D>();
            this.levelContent = new Services.SortedContent(game.Services, game.Content.RootDirectory);

            //--- Particle art is the same in every chapter, so it stays on the shared manager.
            this.ParticleEngineBuilder = new ParticleEngineBuilder(game.Content);
            Menu = new StatusMenu(game);
            Ambience = new AmbienceComponent(game);
            Game2x4.SecondaryConsole = string.Empty;
            this.LevelContentLocation = command.LevelContentLocation;
            this.LevelName = command.LevelName;
            Breeze.On = command.Breeze;

            //--- Older level files carry no Chapter block; the defaults reproduce the old behaviour.
            this.Chapter = command.Chapter ?? new ChapterModel { CardSeconds = 0.0f };
            Looks.Wear(this.Chapter.Look);
            Menu.Sheets = levelContent;
            Menu.HeroSheet = string.IsNullOrEmpty(this.Chapter.Player) ? "SS003MARTI" : this.Chapter.Player;
            this.authoredDeathY = command.DeathY;
            this.TopY = Math.Min(0.0f, command.TopY ?? DefaultTopY);
            this.pits = command.Pits ?? new List<PitModel>();
            this.everyGapIsAPit = command.EveryGapIsAPit;
            this.WorldBottom = Math.Max(Game2x4.ClientBounds.Height, command.BottomY ?? 0.0f);
            this.deeps = command.Deeps;
            this.reveals = command.Reveals ?? new List<RevealModel>();
            this.thresholds = command.Thresholds ?? new List<ThresholdModel>();
            this.thresholdsEntered.Clear();
            this.thresholdClock.Clear();
            this.thresholdPast.Clear();
            this.turns = command.Turns ?? new List<TurnModel>();
            this.bare = command.Bare;
            this.chutes = command.Chutes ?? new List<ChuteModel>();
            this.darks = command.Darks ?? new List<float[]>();
            this.rooms = command.Rooms ?? new List<RoomModel>();
            this.moods = command.Moods ?? new List<float[]>();
            this.worldLights = command.Lights ?? new List<LightModel>();
            this.hazes = command.Hazes ?? new List<HazeSpanModel>();

            //--- Built before the world objects, because doors subscribe to it as they are created.
            this.Events = new EventBus();
            SeedRememberedSignals();
            this.triggerModels = command.Triggers ?? new List<TriggerModel>();
            this.reactionModels = command.Reactions ?? new List<ReactionModel>();
            this.emitterModels = command.Emitters ?? new List<EmitterModel>();
            BuildTriggers();
            BuildReactions();
            this.LevelActorModels = command.LevelActors;
        }

        /// <summary>
        /// Allows the game component to perform any initialization it needs to before starting
        /// to run.  This is where it can query for any required services and load content.
        /// </summary>
        public override void Initialize()
        {
            // Add initialization code here
            Game.Components.Add(Menu);
            Game.Components.Add(Ambience);
            base.Initialize();
        }

        /// <summary>Layer art every chapter may share, so grass drawn once is not copied into each chapter folder.</summary>
        public const string SharedLayerFolder = @"Images\Backdrops";

        /// <summary>
        /// Where a layer texture actually lives: the chapter's own folder first, the shared folder above
        /// it otherwise. A chapter that wants its own version of one drops a file of that name beside its
        /// others, and overrides the shared one without having to say so anywhere.
        /// </summary>
        public static string LayerAsset(string location, string name)
        {
            string mine = SharedLayerFolder + @"\" + location + @"\" + name;
            return HasAsset(mine) ? mine : SharedLayerFolder + @"\" + name;
        }

        /// <summary>True when the content pipeline actually built this asset. Asking is cheaper than catching.</summary>
        public static bool HasAsset(string assetName)
        {
            return Services.ImageFolders.Has(assetName);
        }

        /// <summary>
        /// Everyone changes to that look as he plays (a picture gone into, a plant eaten), null for the everyday one: the old look's pages are let
        /// go before the new are loaded, so there is never more than one in memory. It takes a moment; cover it with a fade.
        /// </summary>
        public void WearLook(string look)
        {
            var took = System.Diagnostics.Stopwatch.StartNew();
            Looks.Wear(look);
            Player?.KeepLook();
            Game2x4.Trace?.WriteLine(FormattableString.Invariant($"    look {Looks.Current}, {Player?.Pages.Loaded} pages in {took.ElapsedMilliseconds}ms"));
        }

        protected override void LoadContent()
        {
            spriteBatch = new SpriteBatch(Game.GraphicsDevice);
            // Design-resolution viewport, not the device's: camera and culling stay
            // in logical units no matter how big the window is.
            this.viewport = new Viewport(Game2x4.ClientBounds);
            marginWidth = viewport.Width * ViewMargin;

            //--- PLAYER
            //--- Named explicitly: the content pipeline's own name carries the folder, and the
            //--- sprite looks for <sheet>.anim.json by the bare sheet name.
            string sheetName = string.IsNullOrEmpty(Chapter?.Player) ? "SS003MARTI" : Chapter.Player;
            Texture2D playerSheet = Content.Load<Texture2D>(@"Images\" + Looks.Dress(sheetName));
            playerSheet.Name = sheetName;
            Pebble = Content.Load<Texture2D>(@"Images\BP005PEBBLE");

            Player = new UserControlledSprite(
                playerSheet,
                this.PlayerStartPosition,
                new Point(470, 160),
                7,
                new Point(0, 1),
                new Point(9, 5),
                50,
                1.0f,
                "Marti",
                this);
            Player.TakeInHand(Game2x4.HandOnBoot);
            if (Game2x4.LifeOnBoot >= 0)
            {
                UserControlledSprite.CurrentLife = Math.Min(Game2x4.LifeOnBoot, UserControlledSprite.MaxLife);
                Menu.playerLifeLength = UserControlledSprite.CurrentLife;
            }
            if (Game2x4.CarryOnBoot != null)
            {
                Game2x4.CurrentRun.Carry(Game2x4.CarryOnBoot);
            }

            //--- BACKGROUND LAYERS
            for (int i = 0; i < LayerModel.Count; i++)
            {
                List<Texture2D> textures = new List<Texture2D>();
                foreach (var textr in LayerModel[i].TexturesNames)
                    textures.Add(Content.Load<Texture2D>(LayerAsset(this.LevelContentLocation, textr)));

                // Scale 0 means "as authored"; StretchToDesignWidth suits art of any size.
                float layerScale = LayerModel[i].StretchToDesignWidth
                    ? Layer.ScaleToFitWidth(textures[0])
                    : (LayerModel[i].Scale <= 0f ? 1.0f : LayerModel[i].Scale);

                Layer built = LayerModel[i].Type == LayerType.Top
                    ? (Layer)new TopLayer(textures.ToArray(), LayerModel[i].ScrollRate, layerScale)
                    : new BottomLayer(textures.ToArray(), LayerModel[i].ScrollRate, layerScale);

                built.Fade = MathHelper.Clamp(LayerModel[i].Fade, 0.0f, 1.0f);
                built.Below = LayerModel[i].Below * layerScale;
                built.Lift = LayerModel[i].Lift * layerScale;
                built.Tint = string.IsNullOrWhiteSpace(LayerModel[i].Tint) ? Color.White : ParseHaze(LayerModel[i].Tint);
                built.Shown = LayerModel[i].Shown;
                built.Hidden = LayerModel[i].Hidden;
                built.Cut = LayerModel[i].Cut;
                built.Outside = LayerModel[i].Outside;
                built.Inside = LayerModel[i].Inside;
                built.ShownAfter = LayerModel[i].ShownAfter;
                built.HiddenAfter = LayerModel[i].HiddenAfter;

                if (LayerModel[i].Type == LayerType.Top)
                    TopYAxisLayers.Add(built);
                else
                    BottomYAxisLayers.Add(built);
            }

            //=== WORLD OBJECTS {
            //--- STILL - RESPONSIVE OBJECTS
            //--- A second texture is loaded for anything that has two states to draw — a trap set and
            //--- a trap sprung — or the swap would come back null the first time the jaws closed.
            var distinctStillObjectsTextureNames = StillObjectModels
                .Select(o => o.TextureName)
                .Concat(StillObjectModels.Select(o => o.ShutTexture))
                .Concat(StillObjectModels.Select(o => o.FrontTexture))
                .Concat(StillObjectModels.OfType<StillObjectModel>().Select(o => o.Foot))
                .Concat(StillObjectModels.OfType<TroughObjectModel>().SelectMany(o => new[] { o.NearTexture, o.StandTexture }))
                .Concat(StillObjectModels.OfType<BoardsObjectModel>().SelectMany(o => o.Stages ?? new List<string>()))
                .Concat(StillObjectModels.OfType<CarriageObjectModel>().SelectMany(o => new[] { o.TrolleyTexture, o.ChainTexture }))
                .Concat(StillObjectModels.OfType<WheelObjectModel>().Select(o => o.WheelTexture))
                .Concat(StillObjectModels.OfType<MovingObjectModel>().Select(o => o.Ram))
                .Where(n => !string.IsNullOrWhiteSpace(n) && !Looks.Has(n)) // a leader loads his own sheet, in the look worn
                .Distinct()
                .ToArray();
            for (int i = 0; i < distinctStillObjectsTextureNames.Count(); i++)
            {
                string textureName = distinctStillObjectsTextureNames[i];
                var texture = Content.Load<Texture2D>(@"Images\" + textureName);
                texture.Name = textureName;

                TexturesRepository.Add(texture);
            }

            //--- Triggers may carry art of their own; a plate or a lever has to be visible.
            foreach (TriggerVolume trigger in triggers)
            {
                if (string.IsNullOrWhiteSpace(trigger.TextureName))
                {
                    continue;
                }

                Texture2D art = TexturesRepository.FirstOrDefault(t => t.Name == trigger.TextureName);

                if (art == null)
                {
                    art = Content.Load<Texture2D>(@"Images\" + trigger.TextureName);
                    art.Name = trigger.TextureName;
                    TexturesRepository.Add(art);
                }

                trigger.Texture = art;
            }

            this.MapWorldObjects();

            //--- After the world objects, because an emitter may name one to ride.
            this.BuildEmitters();

            this.CheckSpawnPoints();
            this.CheckGroundCoverage();
            this.CheckOutOfView();

            //--- CAMERA START {
            //--- ######### Camera Limit ##########
            //var tempMaxCameraPositionObj = StillObjectsModel.OrderBy(so => ((StillObjectModel)so).Position.X).Last();

            cameraPosition = Player.Position.X < marginWidth ? 0 : Player.Position.X - (int)(Player.Position.X > viewport.Width ? viewport.Width / 2 : 0);//--- Temp ?
            cameraExact = cameraPosition;            SnapCamera();
            //--- }

            //--- Shared masks, not chapter art; loading them per level would reload them per level.
            this.CommonTextures = new CommonTextures(Game.Content, GraphicsDevice);

            //--- Fonts are shared too, so the card does not pull them into the chapter's manager.
            cardTitleFont = Game.Content.Load<SpriteFont>(@"fonts\Title");
            cardBodyFont = Game.Content.Load<SpriteFont>(@"fonts\Score");
            Caption.Load(Game.Content);
            Prompt.Load(Game.Content);
            chapterCard = new ChapterCard(Chapter, LevelName);

            //--- Weather is the chapter's, not a key's. Dry unless the level file asks for rain.
            Ambience.StartRain(Chapter.Rain);
            lightning = Chapter.Lightning > 0.0f ? new Lightning(Chapter.Lightning) : null;
            dust = Chapter.Dust > 0.0f ? new StormDust(Chapter.Dust, viewport.Bounds) : null;
            dust?.FadeTo(Chapter.DustWaits ? 0.0f : 1.0f, 0.0f);
            lightPlate?.Dispose();
            lightPlate = Chapter.Light > 0.0f ? new LightPlate(GraphicsDevice, Chapter.Light, viewport.Bounds) : null;

            //--- Play Level  sound
            AudioManager.PlayTrack(CueName);

            this.LoadActors();
            this.LoadEnemies();
            this.ControlWorldObjectsDrawingActivation();
            base.LoadContent();

            //tempRainEmitter = ParticleEngineBuilder.Build_Rain_ParticleEngine();
            //ParticleEngineEmitters.Add(tempRainEmitter);
        }

        // TODO: never gets called

        /// <summary>
        /// Lays the haze over the layer just drawn. Distance in a flat print is paleness, and a
        /// sprite batch tint can only darken, so the wash is a sheet of colour rather than a colour.
        /// Drawn between the layers, in the same batch, so each one sits behind more of it.
        /// </summary>
        private void DrawHaze(SpriteBatch spriteBatch, float fade)
        {
            //--- Scaled by the press setting, so F4 can take the distance wash off and put it back; a haze span holds it on.
            float strength = fade * HazeStrengthNow;

            if (strength <= 0.0f || CommonTextures.EmptyTexture4Line == null)
            {
                return;
            }

            spriteBatch.Draw(CommonTextures.EmptyTexture4Line, viewport.Bounds, haze * strength);
        }

        /// <summary>Reads "#RRGGBB". Anything else falls back to the paper ink rather than to black.</summary>
        private static Color ParseHaze(string hex)
        {
            if (string.IsNullOrWhiteSpace(hex))
            {
                return PaperInk;
            }

            string digits = hex.TrimStart('#');
            int value;

            if (digits.Length != 6 || !int.TryParse(digits, System.Globalization.NumberStyles.HexNumber, System.Globalization.CultureInfo.InvariantCulture, out value))
            {
                return PaperInk;
            }

            return new Color((value >> 16) & 0xFF, (value >> 8) & 0xFF, value & 0xFF);
        }

        protected override void UnloadContent()
        {
            AudioManager.StopTrack();
            StopRoar();
            StopWind();
            Game2x4.SetMood(1.0f, 0.0f);
            AnimatedSpriteModels.Clear();
            spriteBatch.Dispose();
            NeutralSprites.Clear();
            EnemySprites.Clear();
            EnemiesProjectiles.Clear();
            TexturesRepository.Clear();
            Menu.Visible = false;
            //CommonTextures.UnloadContent();
            //ParticleEngineBuilder.UnloadContent();
        }

        /// <summary>
        /// Allows the game component to update itself.
        /// </summary>
        /// <param name="gameTime">Provides a snapshot of timing values.</param>
        public override void Update(GameTime gameTime)
        {
            //--- The card runs on real time, so hitstop does not stall the opening.
            if (chapterCard != null)
            {
                chapterCard.Update((float)gameTime.ElapsedGameTime.TotalSeconds);
            }

            UpdateOverlays((float)gameTime.ElapsedGameTime.TotalSeconds);

            //--- Weather too: a hitstop holds the fight, not the sky.
            if (lightning != null)
            {
                lightning.Update((float)gameTime.ElapsedGameTime.TotalSeconds, viewport.Bounds);
            }

            dust?.Update((float)gameTime.ElapsedGameTime.TotalSeconds, viewport.Bounds, cameraPosition, cameraY);
            lightPlate?.Update((float)gameTime.ElapsedGameTime.TotalSeconds, cameraPosition);
            lightClock += (float)gameTime.ElapsedGameTime.TotalSeconds;

            // Hold the whole simulation still for a few frames after an impact. Drawing continues.
            if (HitStop.Consume())
            {
                return;
            }

            UpdateTriggers(gameTime);
            UpdatePrompt((float)gameTime.ElapsedGameTime.TotalSeconds);

            nextSpawnTime -= gameTime.ElapsedGameTime.Milliseconds;
            if (nextSpawnTime < 0)
            {
                SpawnNeutral();

                // //Reset spawn timer
                ResetSpawnTime();
            }

            this.ControlWorldObjectsDrawingActivation();
            this.UpdateSprites(gameTime);
            this.UpdateWorldObjects(gameTime);
            this.UpdateCreatures(gameTime);
            this.UpdateStones(gameTime);
            this.UpdateRustles(Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds));
            this.UpdateDust(Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds));
            this.AdjustSpawnTimes(gameTime);

            //--- Update explosions
            this.UpdateParticleEngines(gameTime);
            this.UpdateAmbientEmitters(gameTime);

            //--- CONSOLE TEMP {
            //--- His life and what he carries, always; in a dev build the player and game panels open and shut with it.
            if (Controls.Pressed(Act.Status))
            {
                ShowConsole = Game2x4.DevKeys && !ShowConsole;
                Menu.Show(StatusShowingType.All);
            }

            Menu.Held = ShowConsole;
            //--- }

            this.CheckIfPlayerPositionInWorldCanBeSaved();
            this.TakeCheckpointHere();

            //--- Only while it is on screen. This is half a dozen LINQ passes over every object and
            //--- sprite in the chapter, and it was running every frame whether or not anyone looked.
            if (ShowConsole)
            {
                BuildConsoleText();
            }

            base.Update(gameTime);

            //--- Last thing in the frame: this disposes the level, so nothing may touch it afterwards.
            if (chapterEndRequested)
            {
                chapterEndRequested = false;
                ((Game2x4)Game).UpdateLevelUp();
            }
        }

        //--- Console layout. The shadowed box starts at x=9 and is 232 wide, text is inset to x=12,
        //--- so anything past ~214 screen px (at the 0.89 draw scale) spills off the shadow. WrapConsole
        //--- keeps every line inside that width.
        private const int ConsoleTop = StatusMenu.Foot + 6; // below the player-life HUD in the top-left corner
        private const int ConsoleBoxX = 9;
        private const int ConsoleBoxWidth = 232;
        private const int ConsoleTextInsetX = 3;
        private const int ConsoleTextInsetY = 3;
        private const int ConsoleBoxGap = 6;
        private const float ConsoleTextScale = 0.89f;
        private const float ConsoleTextMaxWidth = 214f;  // wrap width for the left column (ConsoleBoxWidth - insets)

        private void BuildConsoleText()
        {
            //--- The player sits in the top box, the camera heads this one (see Draw). Everything here is world/engine
            //--- diagnostics, ordered by how often it matters while playing: live entities first,
            //--- then engine/perf counts, then the static world and asset info that rarely changes.
            //--- "on screen / total"; line terrains are the solids whose top is a traced surface line, boxes are the rest.
            int lineTerrains = 0, lineTerrainsOn = 0, lineTerrainsMoving = 0, boxesOn = 0;
            for (int i = 0; i < StillObjects.Count; i++)
            {
                StillObject solid = StillObjects[i];
                if (solid is ISurfaced)
                {
                    lineTerrains++;
                    lineTerrainsOn += solid.ActiveInScreen ? 1 : 0;
                    lineTerrainsMoving += solid is SlopedMovingObject ? 1 : 0;
                }
                else
                {
                    boxesOn += solid.ActiveInScreen ? 1 : 0;
                }
            }

            string diagnostics =
                  "Chapter: " + LevelBuilder.Current + " " + this.LevelName + Environment.NewLine
                  + "Foes: " + EnemySprites.Count(e => e.ActiveInScreen) + " on screen / " + EnemySprites.Count + Environment.NewLine
                  + "Flying Neutrals: " + NeutralSprites.Count + Environment.NewLine
                  + "Line terrains: " + lineTerrainsOn + " on screen / " + lineTerrains
                        + (lineTerrainsMoving == 0 ? string.Empty : ", " + lineTerrainsMoving + " moving") + Environment.NewLine
                  + "Box solids: " + boxesOn + " on screen / " + (StillObjects.Count - lineTerrains) + Environment.NewLine
                  + "Particle Engines: " + ParticleEngines.Count + "; Particles: " + ParticleEngines.Sum(e => e.Particles.Count) + Environment.NewLine
                  + "Collision tests: " + solidIndex.LastCandidateCount + " of " + (solidIndex.StaticCount + solidIndex.MoverCount)
                        + " solids, last query" + Environment.NewLine
                  + "Anim tables: " + AnimationTable.Baked.Count + " baked, " + AnimationTable.HandTyped.Count + " typed" + Environment.NewLine
                ;

            //--- Warnings and failures go to the third box, which shows only when it has something.
            string log =
                  (string.IsNullOrEmpty(Game2x4.SecondaryConsole) ? string.Empty : Game2x4.SecondaryConsole.TrimEnd() + Environment.NewLine)
                  + (LevelBuilder.LastFileError == null ? string.Empty : "Level file: " + LevelBuilder.LastFileError + Environment.NewLine)
                  + (LevelValidator.LastProblemCount == 0 ? string.Empty
                        : "JSON check: " + LevelValidator.ProblemsIn(LevelBuilder.Current) + " here, " + LevelValidator.LastProblemCount
                            + " all chapters, in Levels/Lxx.json.warnings" + Environment.NewLine)
                  + (AnimationTable.Problems.Count == 0 ? string.Empty : "Anim tables: " + AnimationTable.Problems.Count + " short of rows" + Environment.NewLine)
                  + (AnimationTable.LastError == null ? string.Empty : AnimationTable.LastError + Environment.NewLine)
                  + (spawnProblems.Length == 0 ? string.Empty : spawnProblems + Environment.NewLine)
                  + (groundProblems.Length == 0 ? string.Empty : groundProblems + Environment.NewLine)
                  + (lastUnplannedFall.Length == 0 ? string.Empty : lastUnplannedFall + Environment.NewLine)
                ;

            Game2x4.MainConsole = WrapConsole(diagnostics);
            logConsole = log.Length == 0 ? string.Empty : WrapConsole("LOG" + Environment.NewLine + log.TrimEnd());
        }

        /// <summary>The third console box: warnings and failures, empty when there are none.</summary>
        private string logConsole = string.Empty;

        /// <summary>
        /// Re-flows console text so no line reaches past the shadowed box. Existing line breaks are
        /// kept; any line that would overrun is split on spaces, with continuations indented two spaces.
        /// </summary>
        private static string WrapConsole(string text, float maxWidth = ConsoleTextMaxWidth)
        {
            if (string.IsNullOrEmpty(text) || Game2x4.scoreFont == null)
            {
                return text;
            }

            SpriteFont font = Game2x4.scoreFont;
            string[] lines = text.Split(new[] { Environment.NewLine }, StringSplitOptions.None);
            StringBuilder wrapped = new StringBuilder(text.Length + 16);

            for (int i = 0; i < lines.Length; i++)
            {
                AppendWrappedLine(lines[i], font, maxWidth, wrapped);
                if (i < lines.Length - 1)
                {
                    wrapped.Append(Environment.NewLine);
                }
            }

            return wrapped.ToString();
        }

        private static void AppendWrappedLine(string line, SpriteFont font, float maxWidth, StringBuilder wrapped)
        {
            if (line.Length == 0 || font.MeasureString(line).X * ConsoleTextScale <= maxWidth)
            {
                wrapped.Append(line);
                return;
            }

            string current = string.Empty;
            foreach (string word in line.Split(' '))
            {
                string candidate = current.Length == 0 ? word : current + " " + word;
                if (current.Length > 0 && font.MeasureString(candidate).X * ConsoleTextScale > maxWidth)
                {
                    wrapped.Append(current).Append(Environment.NewLine).Append("  ");
                    current = word;
                }
                else
                {
                    current = candidate;
                }
            }

            wrapped.Append(current);
        }

        /// <summary>Box width that holds the widest line of the text, insets included.</summary>
        private static int ConsoleWidest(string text)
        {
            if (string.IsNullOrEmpty(text) || Game2x4.scoreFont == null)
            {
                return 0;
            }

            return (int)Math.Ceiling(Game2x4.scoreFont.MeasureString(text).X * ConsoleTextScale) + (ConsoleTextInsetX * 2) + 2;
        }

        /// <summary>
        /// Draws one shadowed console box sized to its text and returns the Y just past it, so boxes
        /// stack without overlapping however many lines each one holds.
        /// </summary>
        private int DrawConsoleBox(SpriteBatch spriteBatch, string text, int left, int top, int width)
        {
            if (Game2x4.scoreFont == null)
            {
                return top;
            }

            float textHeight = Game2x4.scoreFont.MeasureString(string.IsNullOrEmpty(text) ? " " : text).Y * ConsoleTextScale;
            int boxHeight = (int)textHeight + (ConsoleTextInsetY * 2) + 2;

            spriteBatch.Draw(Menu.DarkContainer, new Rectangle(left, top, width, boxHeight), new Color(255, 255, 255, 189));
            spriteBatch.DrawString(Game2x4.scoreFont, text, new Vector2(left + ConsoleTextInsetX, top + ConsoleTextInsetY), Color.Gold, 0, Vector2.Zero, ConsoleTextScale, SpriteEffects.None, 0);

            return top + boxHeight;
        }

        /// <summary>Draws a layer inside a plain screen-space batch, kept to its side of the wall it is cut at, if any.</summary>
        private void DrawCut(SpriteBatch batch, Layer layer, Action draw)
        {
            Rectangle cut = layer.CutOn(cameraPosition, cameraY, viewport.Bounds, zoom);

            if (cut.IsEmpty)
            {
                return;
            }

            if (cut == viewport.Bounds)
            {
                draw();
                return;
            }

            batch.End();
            GraphicsDevice.ScissorRectangle = VirtualScreen.ToFrame(cut);
            batch.Begin(SpriteSortMode.Deferred, null, null, null, Scissored, null, VirtualScreen.Frame);
            draw();
            batch.End();
            batch.Begin(transformMatrix: VirtualScreen.Frame);
        }

        /// <summary>Set by --seed: the camera steps once an update, so a test run never depends on how often it is drawn.</summary>
        public static bool CameraStepsWithWorld;

        /// <summary>The camera's step, called by the game after each update when <see cref="CameraStepsWithWorld"/> is set.</summary>
        public void StepCamera(float seconds)
        {
            ScrollCamera(seconds);
            ApplyThresholds(seconds);
        }

        public override void Draw(GameTime gameTime)
        {
            //--- First, so the backdrop, the world and the thresholds all see the one camera this frame.
            if (!CameraStepsWithWorld)
            {
                ScrollCamera((float)gameTime.ElapsedGameTime.TotalSeconds);
                ApplyThresholds((float)gameTime.ElapsedGameTime.TotalSeconds);
            }

            StepFaults();
            StepSquare(gameTime);
            StepNave(gameTime);
            WarpTurned();
            RollSkins();
            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);

            //--- A strike lands beyond the land: in front of the sky and its clouds, behind the nearest layer.
            int strikeBehind = Math.Max(1, TopYAxisLayers.Count - 1);
            int index = 0;

            foreach (var topLayer in TopYAxisLayers)
            {
                if (index++ == strikeBehind)
                {
                    lightning?.DrawSky(spriteBatch, CommonTextures.EmptyTexture4Line, viewport.Bounds);
                    dust?.Draw(spriteBatch, CommonTextures.EmptyTexture4Line, StormDust.Far, null);
                }

                //--- A layer kept to a stretch of the chapter, a night sky coming on over the day's, is drawn only where it is there.
                //--- The nave in 3D is drawn in its flat layers' place (DrawNave).
                topLayer.Opacity = topLayer.SideGone || (NaveStage.On && topLayer.Inside == NaveDoor) ? 0.0f : topLayer.PresenceAt(cameraPosition + (viewport.Width * 0.5f)) * (topLayer.ShownBy(Events) ? 1.0f : 0.0f);

                if (topLayer.Opacity <= 0.0f)
                {
                    continue;
                }

                //--- The sky, and a night sky laid over it, do not rise with the camera, so a climb never opens a gap above them.
                bool sky = topLayer.ScrollRate <= TopYAxisLayers[0].ScrollRate;
                DrawCut(spriteBatch, topLayer, () =>
                {
                    topLayer.Draw(spriteBatch, cameraPosition, sky ? 0.0f : cameraY);
                    DrawHaze(spriteBatch, topLayer.Fade * topLayer.Opacity);
                });
            }

            if (strikeBehind >= TopYAxisLayers.Count)
            {
                lightning?.DrawSky(spriteBatch, CommonTextures.EmptyTexture4Line, viewport.Bounds);
                dust?.Draw(spriteBatch, CommonTextures.EmptyTexture4Line, StormDust.Far, null);
            }

            DrawMoodMist(spriteBatch);

            spriteBatch.End();

            // Shake moves the drawn image only. Culling and MaxPlayerPosition keep reading the
            // real camera, so a kick can never change what is simulated.
            Vector2 kick = ShakeOffset((float)gameTime.ElapsedGameTime.TotalSeconds);

            // Rounded so world sprites stay pixel-aligned; the parallax layers keep the
            // unrounded position so their scroll stays smooth.
            // cameraPosition is already whole-pixel; see ScrollCamera.
            Matrix cameraTransform = WorldTransform(kick) * VirtualScreen.Frame;
            if (Player != null)
            {
                Rectangle body = Player.CollisionRectangle;
                thoughtHead = Vector2.Transform(Player.HeadTop, WorldTransform(kick));
                screenFromWorld = WorldTransform(kick);
            }

            if (NaveStage.On)
            {
                DrawNave(cameraTransform);
            }
            else
            {
                DrawShaftsBehind(spriteBatch, cameraTransform);
            }

            BareBackdrop();
            Depths.NewFrame();
            spriteBatch.Begin(SpriteSortMode.BackToFront, BlendState.AlphaBlend, null, null, null, null, cameraTransform);

            //--- Draw the Player
            Player.Draw(gameTime, spriteBatch);

            //--- Draw all Sprites
            foreach (Sprite enemy in EnemySprites.Where(ES => ES.ActiveInScreen))
            {
                enemy.Draw(gameTime, spriteBatch);
            }

            foreach (Sprite neutral in NeutralSprites)
            {
                neutral.Draw(gameTime, spriteBatch);
            }

            foreach (Sprite enemyProjectile in EnemiesProjectiles)
            {
                enemyProjectile.Draw(gameTime, spriteBatch);
            }

            //--- Both are optional. A Patria chapter ends through a reaction, and needs neither.
            if (LevelEndActor != null)
            {
                LevelEndActor.Draw(gameTime, spriteBatch);
            }

            if (LevelStep1Actor != null)
            {
                LevelStep1Actor.Draw(gameTime, spriteBatch);
            }

            //--- Draw World Objects. Visible is what a pulsed hazard uses to go dark between pulses,
            //--- so the gate is here and not in each kind's own Draw, half of which are overridden.
            float viewMiddle = cameraPosition + (viewport.Width * 0.5f);

            foreach (StillObject stillObject in StillObjects.Where(SO => SO.ActiveInScreen && SO.Visible))
            {
                if (stillObject.ShownSpan != null || stillObject.HiddenSpan != null)
                {
                    stillObject.Presence = Layer.Presence(stillObject.ShownSpan, stillObject.HiddenSpan, viewMiddle);
                }

                stillObject.Draw(gameTime, spriteBatch);
                stillObject.DrawCracks(spriteBatch);
            }

            DrawSeams(spriteBatch);
            DrawLampHalos(spriteBatch);
            DrawBehindProps(spriteBatch);
            if (!looking)
            {
                DrawMists(spriteBatch);
            }

            DrawFallsBehind(spriteBatch);
            DrawTroughWater(spriteBatch);
            DrawCreatures(spriteBatch);
            DrawLeaves(spriteBatch);
            DrawRustlesBehind(spriteBatch);
            DrawStones(spriteBatch);
            DrawDust(spriteBatch);

            //--- Plates and levers, under the particles so an effect can play over them.
            foreach (TriggerVolume trigger in triggers)
            {
                trigger.Draw(spriteBatch);
            }

            //--- Particle Engines
            foreach (var exp in ParticleEngines)
            {
                exp.Draw(spriteBatch);
            }

            foreach (var emitter in ambientEmitters)
            {
                if (IsNearCamera(emitter.Position))
                {
                    emitter.Draw(spriteBatch);
                }
            }

            //--- Collider overlay, inside the camera transform so it lines up with the world
            if (ShowConsole)
            {
                foreach (StillObject solid in StillObjects.Where(SO => SO.ActiveInScreen))
                {
                    DebugDraw.Solid(spriteBatch, solid);
                }

                foreach (Sprite enemy in EnemySprites.Where(ES => ES.ActiveInScreen))
                {
                    DebugDraw.Body(spriteBatch, enemy, enemy.Direction);
                }

                //--- Triggers are invisible by nature; green inside, grey spent, blue waiting on a condition.
                foreach (TriggerVolume trigger in triggers)
                {
                    DebugDraw.Outline(spriteBatch, trigger.Bounds, trigger.Spent ? Color.DimGray : !trigger.Ready ? Color.DeepSkyBlue : trigger.Occupied ? Color.Lime : Color.Yellow, 2);
                }

                DrawGroundOverlay(spriteBatch);
                DebugDraw.Body(spriteBatch, Player, Player.Direction);
            }

            LookForTies(spriteBatch, "world");
            NaveStage.Lit = NaveStage.On;
            spriteBatch.End();
            NaveStage.Lit = false;
            DrawAcrossThresholds(spriteBatch, cameraTransform, false);

            DrawClearWater(gameTime, spriteBatch, kick);
            if (!looking)
            {
                DrawMoodGlow(spriteBatch);
            }

            //--- The light, then the near dust, over the world and under the foreground. Light adds; dust is ink and covers.
            if (lightPlate != null && !looking)
            {
                spriteBatch.Begin(SpriteSortMode.Deferred, LightPlate.Add, SamplerState.LinearClamp, null, null, null, VirtualScreen.Frame);
                lightPlate.Draw(spriteBatch, lightning != null ? lightning.Flash : 0.0f);
                spriteBatch.End();
            }

            //--- Weather stops at the ground, so none falls in the tunnel.
            int[] skyFloors = cameraY > 0.0f ? RainFloors() : null;
            Ambience.RainFloors = skyFloors;

            if (dust != null && !looking)
            {
                AmbienceComponent.DrawUnderSky(spriteBatch, skyFloors, () => dust.Draw(spriteBatch, CommonTextures.EmptyTexture4Line, StormDust.Near, lightPlate));
            }

            //--- The near lip of the ground, over his feet.
            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, null, null, null, null, cameraTransform);
            DrawFrontPlates(spriteBatch);
            DrawRustlesFront(spriteBatch);
            spriteBatch.End();

            //--- People on the near side of his line, on that lip.
            spriteBatch.Begin(SpriteSortMode.BackToFront, BlendState.AlphaBlend, null, null, null, null, cameraTransform);
            DrawCreaturesFront(spriteBatch);
            LookForTies(spriteBatch, "front");
            spriteBatch.End();
            DrawAcrossThresholds(spriteBatch, cameraTransform, true);
            LookForGaps();

            // FORE GROUND Z
            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);

            //--- The near grass grows at the top of the ground; under it, in a well or a burrow, it would hang over the cut-away.
            float grass = GrassAt(cameraPosition + (viewport.Width * 0.5f));

            foreach (var bottomLayer in BottomYAxisLayers)
            {
                //--- Gone with the rest of the outside while he is in a room, as the top layers are.
                bottomLayer.Opacity = bottomLayer.SideGone ? 0.0f : bottomLayer.SunkShown(cameraY) * grass * bottomLayer.PresenceAt(cameraPosition + (viewport.Width * 0.5f)) * (bottomLayer.ShownBy(Events) ? 1.0f : 0.0f);

                if (bottomLayer.Opacity <= 0.0f)
                {
                    continue;
                }

                DrawCut(spriteBatch, bottomLayer, () =>
                {
                    bottomLayer.Draw(spriteBatch, cameraPosition, cameraY);
                    DrawHaze(spriteBatch, bottomLayer.Fade);
                });
            }

            spriteBatch.End();

            //--- Scenery nearer than the world, over the grass layers: the dark shapes that frame the play.
            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, null, null, null, null, cameraTransform);
            DrawFrontProps(spriteBatch);
            spriteBatch.End();

            if (dust != null)
            {
                AmbienceComponent.DrawUnderSky(spriteBatch, skyFloors, () => dust.Draw(spriteBatch, CommonTextures.EmptyTexture4Line, StormDust.Front, null));
            }

            DrawNight(spriteBatch, cameraTransform);
            DrawLightsOver(spriteBatch, cameraTransform);
            DrawThresholds(gameTime, spriteBatch, cameraTransform);

            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);

            if (lightning != null)
            {
                lightning.DrawFrame(spriteBatch, CommonTextures.EmptyTexture4Line, viewport.Bounds);
            }

            DrawRecoverFade(spriteBatch);

            //--- Over the foreground, under the console; held back while the pause menu is over the chapter.
            if (chapterCard != null && !Paused)
            {
                chapterCard.Draw(spriteBatch, cardTitleFont, cardBodyFont, CommonTextures.EmptyTexture4Line, viewport);
            }

            if (!Paused)
            {
                DrawOverlays(spriteBatch, CommonTextures.EmptyTexture4Line, viewport.Bounds);
            }

            spriteBatch.End();

            //--- CONSOLE {
            if (ShowConsole)
            {
                spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);

                int consoleTop = ConsoleTop;

                //--- Top box: the player, the values you watch while playing.
                string playerConsole = WrapConsole(Game2x4.PlayerConsole.TrimEnd());

                //--- Below it: the camera as header of the world/engine diagnostics.
                string mainConsole = WrapConsole("CAMERA: " + cameraPosition + ", " + cameraY) + Environment.NewLine + Game2x4.MainConsole.TrimEnd();

                //--- All boxes share the width of the widest line among them.
                int width = Math.Min(ConsoleBoxWidth, Math.Max(ConsoleWidest(playerConsole), Math.Max(ConsoleWidest(mainConsole), ConsoleWidest(logConsole))));

                consoleTop = DrawConsoleBox(spriteBatch, playerConsole, ConsoleBoxX, consoleTop, width);
                consoleTop = DrawConsoleBox(spriteBatch, mainConsole, ConsoleBoxX, consoleTop + ConsoleBoxGap, width);

                //--- Third box: warnings and logged failures, when there are any.
                if (logConsole.Length > 0)
                {
                    DrawConsoleBox(spriteBatch, logConsole, ConsoleBoxX, consoleTop + ConsoleBoxGap, width);
                }

                spriteBatch.End();
            }
            //--- }

            base.Draw(gameTime);
        }

        protected void UpdateSprites(GameTime gameTime)
        {
            // Update player
            this.Player.Update(gameTime, Game2x4.ClientBounds);
            Menu.Feel(Player.Position, (float)gameTime.ElapsedGameTime.TotalSeconds);
            NoteSafeGround();
            UpdateRecoverFade(gameTime);
            UpdateDepthProps((float)gameTime.ElapsedGameTime.TotalSeconds);
            UpdateFalls((float)gameTime.ElapsedGameTime.TotalSeconds);
            UpdateWind((float)gameTime.ElapsedGameTime.TotalSeconds);
            UpdateTroughs((float)gameTime.ElapsedGameTime.TotalSeconds);
            UpdateMood((float)gameTime.ElapsedGameTime.TotalSeconds);
            UpdateLook((float)gameTime.ElapsedGameTime.TotalSeconds);

            if (this.Player.State == SpriteState.Warp)
            {
                ((Game2x4)Game).UpdateLevelUp();
            }

            //--- Advance everything first, then resolve every pairing in one pass.
            for (int i = 0; i < EnemySprites.Count; i++)
            {
                if (EnemySprites[i].ActiveInScreen)
                {
                    EnemySprites[i].Update(gameTime, Game2x4.ClientBounds);
                }
            }

            for (int i = 0; i < NeutralSprites.Count; i++)
            {
                NeutralSprites[i].Update(gameTime, Game2x4.ClientBounds);
            }

            for (int i = 0; i < EnemiesProjectiles.Count; i++)
            {
                EnemiesProjectiles[i].Update(gameTime, Game2x4.ClientBounds);
            }

            this.ResolveCombat();

            // Update level logic objects
            this.UpdateLevelLogicObjects(gameTime);
        }

        private void UpdateWorldObjects(GameTime gameTime)
        {
            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;

            for (int i = 0; i < StillObjects.Count; i++)
            {
                StillObject worldObj = StillObjects.ElementAt(i);
                worldObj.Update(gameTime);

                //--- Alongside Update rather than inside it: every kind overrides Update and none of
                //--- them calls base, so a pulse put there would run for a plain still object only.
                worldObj.UpdateCapabilities(elapsed);

                //--- Broken by weight rather than by a blow, so outside the combat pass; same crash and signal.
                if (worldObj.BreakRequested)
                {
                    BreakOnSignal(worldObj);
                }

                if (worldObj.Broken)
                {
                    //--- A machine's ball stays in the world, hidden, for its machine to make again.
                    if (worldObj is PushableObject { Kept: true })
                    {
                        worldObj.Hidden = true;
                        continue;
                    }

                    KeepSpare(worldObj);
                    StillObjects.RemoveAt(i);
                    solidIndex.Invalidate();
                    i--;
                }
            }

            BringSpares(elapsed);
        }

        /// <summary>A checkpoint where he stands now, with the chapter as it is: the morning after the night, which a death must not undo.</summary>
        public void CheckpointHere()
        {
            checkpointHere = true;
        }

        /// <summary>Asked for by a reaction, taken once he is standing on the ground: getting up takes a frame to put him on his feet.</summary>
        private bool checkpointHere;

        private void TakeCheckpointHere()
        {
            if (!checkpointHere || !Player.OnGround || Player.LyingDown || Player.IsDead())
            {
                return;
            }

            checkpointHere = false;

            //--- A little over where he stands, as an authored checkpoint is, so a ground that rises under his far foot does not bury it.
            Vector2 point = Player.Position - new Vector2(0.0f, 8.0f);

            if (!IsSpawnClear(point))
            {
                spawnProblems = "Checkpoint here refused, blocked at " + (int)point.X + "," + (int)point.Y;
                Game2x4.Trace?.WriteLine("    " + spawnProblems);
                return;
            }

            PlayerStartPosition = point;
            RecordChapterMemory();
            ((Game2x4)Game).SaveProgress();
            Game2x4.Trace?.WriteLine("    checkpoint here at " + (int)point.X + "," + (int)point.Y);
        }

        /// <summary>Moves the respawn point forward once the player has walked past the next checkpoint.</summary>
        private void CheckIfPlayerPositionInWorldCanBeSaved()
        {
            if (nextCheckpoint >= checkpoints.Count)
            {
                return;
            }

            Vector2 point = checkpoints[nextCheckpoint];

            if (this.Player.Position.X < point.X)
            {
                return;
            }

            //--- Never adopt somewhere the player cannot stand. A body spawned inside a solid is
            //--- ejected sideways to the edge of it, which on a platform over a gap is a death, and
            //--- the next respawn repeats it forever. Tested here and not only at build time because
            //--- the world moves: a door may have closed over the point since the chapter started.
            bool adopted = IsSpawnClear(point);

            if (adopted)
            {
                this.PlayerStartPosition = point;

                //--- The chapter is rebuilt from the file on a death, so without this a puzzle
                //--- solved before the checkpoint would be unsolved on the other side of it.
                RecordChapterMemory();
            }
            else
            {
                spawnProblems = "Checkpoint " + nextCheckpoint + " refused, blocked at " + (int)point.X + "," + (int)point.Y;
            }

            //--- Consumed either way. A blocked one must not stop every later checkpoint being reached.
            nextCheckpoint++;

            //--- After the count moves on, so a continue does not take the same checkpoint twice.
            if (adopted)
            {
                ((Game2x4)Game).SaveProgress();
            }
        }

        protected void UpdateParticleEngines(GameTime gameTime)
        {
            for (int i = 0; i < ParticleEngines.Count; ++i)
            {
                ParticleEngines[i].Update(gameTime);

                // If explosion is finished, obliterate it
                if (ParticleEngines[i].IsDead)
                {
                    ParticleEngines.RemoveAt(i);
                    --i;
                }
            }

            //--- RAIN {
            /*
            if (Game2x4.keyboardState.IsKeyDown(Keys.A) && tempCountDown4Rain <= 0)
            {
                Ambience.ToggleRain();

                tempCountDown4Rain = 2999;
            }
            else if (tempCountDown4Rain >= 0)
                tempCountDown4Rain -= gameTime.ElapsedGameTime.Milliseconds;
            */
            //--- RAIN }
        }

        /// <summary>
        /// The two legacy actors, both optional. `LoadActors` only builds them when the level file
        /// names their textures, so a chapter that ends through a reaction instead has neither, and
        /// dereferencing them here was a crash on the first frame of any such chapter.
        /// </summary>
        private void UpdateLevelLogicObjects(GameTime gameTime)
        {
            // final step - orchid
            if (this.LevelEndActor != null && this.LevelEndActor.ActiveInScreen)
            {
                this.LevelEndActor.Update(gameTime, Game2x4.ClientBounds);
            }

            // step 1 - cammy
            if (this.LevelStep1Actor != null && this.LevelStep1Actor.ActiveInScreen)
            {
                this.LevelStep1Actor.Update(gameTime, Game2x4.ClientBounds);
            }
        }
    }
}
