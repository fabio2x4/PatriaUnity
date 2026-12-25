using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Media;

namespace PMGuanabo2x4.Services.Presentation
{
    /// <summary>One credit: a role and who did it; no names prints the role alone, centred.</summary>
    public sealed class CreditsEntry
    {
        public string Role { get; set; }
        public List<string> Names { get; set; } = new List<string>();
    }

    /// <summary>A heading and its credits; a section with none is left out.</summary>
    public sealed class CreditsSection
    {
        public string Heading { get; set; }
        public List<CreditsEntry> Entries { get; set; } = new List<CreditsEntry>();
    }

    /// <summary>Content/Credits.json: what the roll says, in Spanish.</summary>
    public sealed class CreditsModel
    {
        public string Track { get; set; }
        public float Speed { get; set; } = 52.0f;
        public string By { get; set; }
        public string Author { get; set; }
        public List<CreditsSection> Sections { get; set; } = new List<CreditsSection>();
        public List<string> Legal { get; set; } = new List<string>();
        public string Copyright { get; set; }
        public string Thanks { get; set; }
    }

    /// <summary>The end credits: the title print fading to dark, the roll in paper ink on it; held Confirm speeds it, Back twice skips.</summary>
    public sealed class Credits
    {
        private enum Phase { Opening, Roll, Thanks, Closing }

        private enum Align { Left, Center, Right }

        private struct Piece
        {
            public string Text;
            public SpriteFont Font;
            public float Scale;
            public Color Color;
            public float X;
            public float Y;
            public Align Align;
            public float Tracking;
        }

        private static readonly Color Paper = new Color(239, 231, 214);
        private static readonly Color Key = new Color(20, 17, 14);
        //--- The print's rojo, lifted so the headings read on the dark.
        private static readonly Color Rojo = new Color(214, 76, 62);

        private const float OpeningSeconds = 8.0f;
        private const float FadeSeconds = 1.5f;
        private const float FastForward = 6.0f;
        private const float HintSeconds = 3.0f;
        private const float ThanksHold = 2.5f;
        private const float ThanksMost = 12.0f;
        private const float RestMost = 6.0f;
        private const float MusicFade = RestMost + FadeSeconds;
        private const float Gutter = 22.0f;

        private readonly CreditsModel model;
        private readonly Texture2D art;
        private readonly SpriteFont big;
        private readonly List<Piece> pieces = new List<Piece>();
        private float rollHeight;

        private Phase phase = Phase.Opening;
        private float clock;
        private float rolled;
        private float hint;
        private bool skipArmed;

        //--- The music's volume as the options set it, and how far it has faded at the end, 0 to 1.
        private float volume = 1.0f;
        private float faded;
        private float fadedAtClose;

        public bool Done { get; private set; }

        private Credits(CreditsModel model, Texture2D art, SpriteFont big)
        {
            this.model = model;
            this.art = art;
            this.big = big;
        }

        /// <summary>The roll, or null when Credits.json is missing or unreadable.</summary>
        public static Credits Load(ContentManager content, Texture2D titleArt)
        {
            try
            {
                var options = new JsonSerializerOptions { PropertyNameCaseInsensitive = true, ReadCommentHandling = JsonCommentHandling.Skip };
                CreditsModel model = JsonSerializer.Deserialize<CreditsModel>(ContentPaths.ReadText("Credits.json"), options);
                Credits credits = new Credits(model, titleArt, content.Load<SpriteFont>(@"fonts\Credits"));
                credits.Lay();
                AudioManager.StopTrack();
                AudioManager.PlayTrack(model.Track, always: true);
                credits.volume = MediaPlayer.Volume;
                Game2x4.Trace?.WriteLine("    credits begin, roll " + (int)credits.rollHeight + " tall, music " + (AudioManager.CurrentTrack ?? "none") + " " + MediaPlayer.State);
                return credits;
            }
            catch (Exception e)
            {
                Game2x4.SecondaryConsole = "Credits.json: " + e.Message;
                Game2x4.Trace?.WriteLine("    credits unreadable: " + e.Message);
                return null;
            }
        }

        /// <summary>Sets every line of the roll at its height from the roll's top, in design units.</summary>
        private void Lay()
        {
            float middle = Game2x4.DesignWidth / 2.0f;
            float y = 0.0f;
            bool first = true;

            foreach (CreditsSection section in model.Sections.Where(s => s.Entries != null && s.Entries.Count > 0))
            {
                y += first ? 0.0f : 120.0f;
                first = false;

                Add(Strings.World(section.Heading).ToUpperInvariant(), big, 0.34f, Rojo, middle, y, Align.Center, 4.0f);
                y += 52.0f;

                //--- Runs of entries naming the same people print the names once, beside all their roles.
                List<CreditsEntry> entries = section.Entries;
                for (int i = 0; i < entries.Count;)
                {
                    List<string> names = entries[i].Names ?? new List<string>();
                    int run = 1;

                    while (i + run < entries.Count && names.Count > 0 && Same(names, entries[i + run].Names))
                    {
                        run++;
                    }

                    if (names.Count == 0)
                    {
                        Add(Strings.World(entries[i].Role), big, 0.42f, Paper * 0.8f, middle, y, Align.Center, 0.0f);
                        y += 34.0f;
                        i++;
                        continue;
                    }

                    float roles = run * 30.0f;
                    float named = names.Count * 40.0f;
                    float rows = Math.Max(roles, named);

                    for (int r = 0; r < run; r++)
                    {
                        Add(Strings.World(entries[i + r].Role), big, 0.4f, Paper * 0.6f, middle - Gutter, y + ((rows - roles) / 2.0f) + (r * 30.0f), Align.Right, 0.0f);
                    }

                    for (int n = 0; n < names.Count; n++)
                    {
                        Add(names[n], big, 0.52f, Paper, middle + Gutter, y + ((rows - named) / 2.0f) + (n * 40.0f), Align.Left, 0.0f);
                    }

                    y += rows + 14.0f;
                    i += run;
                }
            }

            y += 130.0f;

            foreach (string line in model.Legal ?? new List<string>())
            {
                Add(Strings.World(line), big, 0.3f, Paper * 0.68f, middle, y, Align.Center, 0.0f);
                y += 26.0f;
            }

            if (!string.IsNullOrWhiteSpace(model.Copyright))
            {
                y += 34.0f;
                Add(Strings.World(model.Copyright), big, 0.34f, Paper, middle, y, Align.Center, 0.0f);
                y += 30.0f;
            }

            rollHeight = y;
        }

        private static bool Same(List<string> a, List<string> b)
        {
            return b != null && a.SequenceEqual(b);
        }

        private void Add(string text, SpriteFont font, float scale, Color color, float x, float y, Align align, float tracking)
        {
            pieces.Add(new Piece { Text = text, Font = font, Scale = scale, Color = color, X = x, Y = y, Align = align, Tracking = tracking });
        }

        /// <summary>Held Confirm runs it six times as fast; Back shows the hint, and again while it shows, skips to the thanks.</summary>
        public void Update(GameTime gameTime)
        {
            if (Done)
            {
                return;
            }

            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;
            bool fast = Controls.Held(Act.Confirm);
            bool skip = Controls.Pressed(Act.Back);

            hint = Math.Max(0.0f, hint - elapsed);

            if (Controls.Pressed(Act.Confirm) && phase != Phase.Thanks)
            {
                hint = HintSeconds;
            }

            if (skip && phase != Phase.Thanks && phase != Phase.Closing)
            {
                if (skipArmed && hint > 0.0f)
                {
                    Game2x4.Trace?.WriteLine("    credits skipped at " + (int)rolled + " of " + (int)rollHeight);
                    Enter(Phase.Thanks);
                    return;
                }

                skipArmed = true;
                hint = HintSeconds;
            }

            if (hint <= 0.0f)
            {
                skipArmed = false;
            }

            float speed = fast && phase != Phase.Thanks ? FastForward : 1.0f;
            clock += elapsed * speed;

            //--- The music fades once the roll is at rest, and is silent by the time the screen is dark.
            if (phase == Phase.Thanks)
            {
                faded = Math.Min(1.0f, faded + (elapsed / MusicFade));
            }
            else if (phase == Phase.Closing)
            {
                faded = MathHelper.Lerp(fadedAtClose, 1.0f, Math.Min(1.0f, clock / FadeSeconds));
            }

            if (faded > 0.0f)
            {
                MediaPlayer.Volume = volume * (1.0f - faded);
            }

            switch (phase)
            {
                case Phase.Opening:
                    if (clock >= OpeningSeconds)
                    {
                        Enter(Phase.Roll);
                    }

                    break;

                case Phase.Roll:
                    rolled += model.Speed * elapsed * speed;

                    //--- With a closing card, it comes in over the roll going out; without one, the last line stops at the middle and rests there.
                    if (HasCard && rolled > rollHeight + (Game2x4.DesignHeight * 0.55f))
                    {
                        Enter(Phase.Thanks);
                    }
                    else if (!HasCard && rolled >= RestAt)
                    {
                        rolled = RestAt;
                        Enter(Phase.Thanks);
                    }

                    break;

                case Phase.Thanks:
                    rolled = HasCard ? rolled + (model.Speed * elapsed) : RestAt;

                    if ((clock >= ThanksHold && (Controls.Pressed(Act.Confirm) || skip)) || clock >= (HasCard ? ThanksMost : RestMost))
                    {
                        Enter(Phase.Closing);
                    }

                    break;

                case Phase.Closing:
                    if (clock >= FadeSeconds)
                    {
                        Done = true;
                        Game2x4.Trace?.WriteLine("    credits end, music faded to " + MediaPlayer.Volume.ToString("0.00") + " of " + volume.ToString("0.00"));
                        AudioManager.StopTrack();
                        MediaPlayer.Volume = volume;
                    }

                    break;
            }
        }

        /// <summary>True when Credits.json names a closing card; empty, the roll ends on its last line.</summary>
        private bool HasCard
        {
            get { return !string.IsNullOrWhiteSpace(model.Thanks); }
        }

        /// <summary>How far the roll goes when it ends on its last line: that line at the middle of the screen.</summary>
        private float RestAt
        {
            get { return rollHeight + (Game2x4.DesignHeight / 2.0f) - 45.0f; }
        }

        private void Enter(Phase next)
        {
            fadedAtClose = faded;
            phase = next;
            clock = 0.0f;
            hint = 0.0f;
            skipArmed = false;
        }

        public void Draw(SpriteBatch spriteBatch, Texture2D pixel, Rectangle view)
        {
            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame, samplerState: SamplerState.LinearClamp);
            spriteBatch.Draw(pixel, view, Key);

            switch (phase)
            {
                case Phase.Opening:
                    DrawOpening(spriteBatch, view);
                    break;

                case Phase.Roll:
                    DrawRoll(spriteBatch, view, 1.0f);
                    break;

                case Phase.Thanks:
                    DrawRoll(spriteBatch, view, HasCard ? 1.0f - MathHelper.Clamp(clock / FadeSeconds, 0.0f, 1.0f) : 1.0f);
                    DrawThanks(spriteBatch, view);
                    break;

                default:
                    DrawRoll(spriteBatch, view, HasCard ? 0.0f : 1.0f);
                    DrawThanks(spriteBatch, view);
                    break;
            }

            //--- From the poster's dark at the start, and back to it at the end.
            float dark = phase == Phase.Opening ? 1.0f - (clock / FadeSeconds)
                : phase == Phase.Closing ? clock / FadeSeconds
                : 0.0f;

            if (dark > 0.0f)
            {
                spriteBatch.Draw(pixel, view, Key * MathHelper.Clamp(dark, 0.0f, 1.0f));
            }

            if (hint > 0.0f && phase != Phase.Thanks && phase != Phase.Closing)
            {
                string text = skipArmed ? (Controls.UsingPad ? Strings.CreditsSkipAgainPad : Strings.CreditsSkipAgain) : (Controls.UsingPad ? Strings.CreditsHintPad : Strings.CreditsHint);
                Vector2 size = big.MeasureString(text) * 0.28f;
                float alpha = MathHelper.Clamp(hint / 0.5f, 0.0f, 1.0f);
                Text(spriteBatch, text, big, 0.28f, Paper * (0.6f * alpha), view.Right - 32.0f - size.X, view.Bottom - 32.0f - size.Y, 1.0f);
            }

            spriteBatch.End();
        }

        /// <summary>The title print, and under its name who made it; it fades to the dark before the roll.</summary>
        private void DrawOpening(SpriteBatch spriteBatch, Rectangle view)
        {
            float leave = MathHelper.Clamp((OpeningSeconds - clock) / FadeSeconds, 0.0f, 1.0f);
            spriteBatch.Draw(art, view, Color.White * leave);

            //--- The name alone under the title, with a small line over it only when Credits.json gives one.
            float by = MathHelper.Clamp((clock - 2.2f) / 1.0f, 0.0f, 1.0f) * leave;
            float middle = view.Center.X;
            bool line = !string.IsNullOrWhiteSpace(model.By);

            if (line)
            {
                Centered(spriteBatch, Strings.World(model.By).ToUpperInvariant(), big, 0.32f, Key * (0.7f * by), middle, view.Height * 0.335f, 4.0f);
            }

            Centered(spriteBatch, model.Author, big, 0.68f, Key * by, middle, (view.Height * 0.335f) + (line ? 26.0f : 10.0f), 1.0f);
        }

        private void DrawRoll(SpriteBatch spriteBatch, Rectangle view, float alpha)
        {
            if (alpha <= 0.0f)
            {
                return;
            }

            float top = view.Bottom - rolled;

            foreach (Piece piece in pieces)
            {
                float y = top + piece.Y;

                if (y < -80.0f || y > view.Bottom + 10.0f)
                {
                    continue;
                }

                //--- Each line rests on a whole pixel of the frame, so the roll does not shimmer.
                y = (float)Math.Round(y * VirtualScreen.Density) / VirtualScreen.Density;
                float width = Measure(piece.Text, piece.Font, piece.Scale, piece.Tracking);
                float x = piece.Align == Align.Left ? piece.X : piece.Align == Align.Right ? piece.X - width : piece.X - (width / 2.0f);
                Text(spriteBatch, piece.Text, piece.Font, piece.Scale, piece.Color * alpha, x, y, piece.Tracking);
            }
        }

        private void DrawThanks(SpriteBatch spriteBatch, Rectangle view)
        {
            float alpha = phase == Phase.Thanks ? MathHelper.Clamp((clock - (FadeSeconds * 0.6f)) / FadeSeconds, 0.0f, 1.0f) : 1.0f;
            float middle = view.Center.X;
            float height = big.LineSpacing * 0.8f;
            Centered(spriteBatch, Strings.World(model.Thanks), big, 0.8f, Paper * alpha, middle, (view.Height - height) / 2.0f, 1.0f);
        }

        private void Centered(SpriteBatch spriteBatch, string text, SpriteFont font, float scale, Color color, float middle, float y, float tracking)
        {
            Text(spriteBatch, text, font, scale, color, middle - (Measure(text, font, scale, tracking) / 2.0f), y, tracking);
        }

        /// <summary>Width with the letters spread by tracking design units each, for the spaced capitals of the headings.</summary>
        private static float Measure(string text, SpriteFont font, float scale, float tracking)
        {
            if (string.IsNullOrEmpty(text))
            {
                return 0.0f;
            }

            if (tracking <= 1.0f)
            {
                return font.MeasureString(text).X * scale;
            }

            return text.Sum(c => font.MeasureString(c.ToString()).X * scale) + (tracking * (text.Length - 1));
        }

        private static void Text(SpriteBatch spriteBatch, string text, SpriteFont font, float scale, Color color, float x, float y, float tracking)
        {
            if (string.IsNullOrEmpty(text))
            {
                return;
            }

            if (tracking <= 1.0f)
            {
                spriteBatch.DrawString(font, text, new Vector2(x, y), color, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                return;
            }

            foreach (char c in text)
            {
                string letter = c.ToString();
                spriteBatch.DrawString(font, letter, new Vector2(x, y), color, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                x += (font.MeasureString(letter).X * scale) + tracking;
            }
        }
    }
}
