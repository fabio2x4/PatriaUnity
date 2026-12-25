using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Presentation;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    public class StatusMenu : Microsoft.Xna.Framework.DrawableGameComponent
    {
        SpriteBatch spriteBatch;
        /// <summary>The chapter's hero standing small beside his bottle, by his sheet.</summary>
        private StandingFigure figure;
        private float figureClock;

        SpriteFont statusFont;

        //--- The life bottle (LifeBottle, tools/ballpen/hud.py), at the bar's size.
        private LifeBottle lifeBottle;
        private static readonly Vector2 BottleAt = new Vector2(48, 4);

        //--- What he has gathered, counted in a row under the bottle: a stone, an armful of leaves, the jolongo.
        private Texture2D stoneIcon, leavesIcon, thingsIcon;
        private const int RowTop = 100, RowHeight = 30;

        /// <summary>The panel's place and width, the height it has with nothing gathered yet, and the counts' space from its right edge and one another.</summary>
        private const int PanelLeft = 6, PanelTop = 4, PanelWide = 284, PanelBare = 96, CountInset = 12, CountGap = 14;

        /// <summary>His feet in the panel and the height his sheet's cell is drawn at.</summary>
        private static readonly Vector2 FigureFeet = new Vector2(28, 93);
        private const float FigureTall = 72.0f;

        /// <summary>The foot of the panel, where the dev panels start under it.</summary>
        public const int Foot = PanelTop + RowTop + RowHeight - 2;

        public Texture2D DarkContainer;

        int showingTime = 3999;
        int timePassedShowingPlayer;
        int currentLife;
        public int playerLifeLength;
        private int lifeSyncDelay = 49;
        private int lifeSyncCountDown;

        private bool showPlayer = true;

        public StatusMenu(Game game)
            : base(game)
        {
            timePassedShowingPlayer = showingTime;
            playerLifeLength = UserControlledSprite.CurrentLife;
            this.DrawOrder = 1;
        }

        protected override void LoadContent()
        {
            spriteBatch = new SpriteBatch(Game.GraphicsDevice);

            statusFont = Game.Content.Load<SpriteFont>(@"fonts\Title");
            lifeBottle = new LifeBottle(Game.Content.Load<Texture2D>(@"Images\BP1887BOTTLE"), Game.Content.Load<Texture2D>(@"Images\BP1887BOTTLEMASK"));
            stoneIcon = Game.Content.Load<Texture2D>(@"Images\BP005PEBBLE");
            leavesIcon = Game.Content.Load<Texture2D>(@"Images\BP592ARMFUL");
            thingsIcon = Game.Content.Load<Texture2D>(@"Images\PR084JOLONGO");
            DarkContainer = Game.Content.Load<Texture2D>(@"Images\0003MN\MN007");
            figure = StandingFigure.Load(Sheets ?? Game.Content, HeroSheet);

            base.LoadContent();
        }

        public override void Update(GameTime gameTime)
        {
            if (showPlayer)
            {
                figureClock += (float)gameTime.ElapsedGameTime.TotalSeconds;
                timePassedShowingPlayer -= Held ? 0 : gameTime.ElapsedGameTime.Milliseconds;

                currentLife = UserControlledSprite.CurrentLife;
                if (playerLifeLength != currentLife)
                {
                    lifeSyncCountDown -= gameTime.ElapsedGameTime.Milliseconds;

                    if (lifeSyncCountDown <= 0)
                    {
                        if (playerLifeLength > currentLife)
                            playerLifeLength--;
                        else if (playerLifeLength < currentLife)
                            playerLifeLength += 10;

                        lifeSyncCountDown = lifeSyncDelay;
                    }
                }

                else if (timePassedShowingPlayer <= 0 && Game2x4.BloodOnBoot == null)
                {
                    showPlayer = false;
                    timePassedShowingPlayer = showingTime;
                    DisableComponent();
                }
            }

            base.Update(gameTime);
        }

        /// <summary>His body's place each frame: a start, a stop or a landing sends the blood against the glass.</summary>
        public void Feel(Vector2 at, float elapsed)
        {
            lifeBottle?.Feel(at, elapsed);
        }

        public override void Draw(GameTime gameTime)
        {
            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);
            if (showPlayer)
            {
                bool counts = AnyGathered;
                spriteBatch.Draw(DarkContainer, new Rectangle(PanelLeft, PanelTop, PanelWide, counts ? RowTop + RowHeight - 2 : PanelBare), new Color(255, 255, 255, 150));
                figure?.Draw(spriteBatch, FigureFeet, FigureTall, figureClock, Inks.Player);
                DrawBottle(gameTime);
                DrawGathered();
            }

            spriteBatch.End();
            base.Draw(gameTime);
        }

        /// <summary>His life as blood in the bottle, following the shown life as it drains or fills.</summary>
        private void DrawBottle(GameTime gameTime)
        {
            float life = playerLifeLength / (float)UserControlledSprite.MaxLife;
            lifeBottle.Draw(spriteBatch, BottleAt, 1.0f, life, (float)gameTime.ElapsedGameTime.TotalSeconds);
        }

        /// <summary>The level's content, where his sheet is loaded already: asked of the game's, a second copy of it stayed in memory for good.</summary>
        public Microsoft.Xna.Framework.Content.ContentManager Sheets { get; set; }

        /// <summary>Whose figure stands in the panel: the chapter's hero, by his sheet; set before the panel loads.</summary>
        public string HeroSheet { get; set; } = "SS003MARTI";

        /// <summary>While true the panel stays up: the dev panels are open under it.</summary>
        public bool Held { get; set; }

        private static bool AnyGathered
        {
            get { return Game2x4.CurrentRun.GatheredCount(RunState.Stones) + Game2x4.CurrentRun.GatheredCount(RunState.Leaves) + Game2x4.CurrentRun.GatheredCount(RunState.Things) > 0; }
        }

        /// <summary>The counts under the bottle, close together against the panel's right edge; a kind he has never had is not shown (Fabio, 2026-12-23).</summary>
        private void DrawGathered()
        {
            RunState run = Game2x4.CurrentRun;
            int right = PanelLeft + PanelWide - CountInset;
            right = DrawCount(thingsIcon, run.GatheredCount(RunState.Things), right);
            right = DrawCount(leavesIcon, run.GatheredCount(RunState.Leaves), right);
            DrawCount(stoneIcon, run.GatheredCount(RunState.Stones), right);
        }

        /// <summary>One count ending at right: its picture fitted to the row, then "x n"; returns where the one before it ends, right itself for none.</summary>
        private int DrawCount(Texture2D icon, int count, int right)
        {
            if (count <= 0)
            {
                return right;
            }

            const float box = 24.0f, type = 0.42f;
            string text = "x" + count.ToString();
            int x = right - (int)Math.Ceiling(statusFont.MeasureString(text).X * type) - (int)box - 5;
            float scale = Math.Min(box / icon.Width, box / icon.Height);
            float y = RowTop + ((RowHeight - (icon.Height * scale)) / 2.0f) - 3.0f;
            spriteBatch.Draw(icon, new Vector2(x + ((box - (icon.Width * scale)) / 2.0f), y), null, Color.White, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
            spriteBatch.DrawString(statusFont, text, new Vector2(x + box + 5, RowTop + 2), Color.White, 0, Vector2.Zero, type, SpriteEffects.None, 0);
            return x - CountGap;
        }

        public void Show(StatusShowingType type)
        {
            showPlayer = true;
            timePassedShowingPlayer = showingTime;//--- If it has to be shown again while already showing

            if (!Enabled)
                Enabled = true;
        }

        private void DisableComponent()
        {
            if (Enabled)
                Enabled = false;
        }

    }
}
