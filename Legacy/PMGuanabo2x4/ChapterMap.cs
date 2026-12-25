using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Text.Json.Serialization;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Input;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Levels;

namespace PMGuanabo2x4
{
    /// <summary>
    /// The chapters as places on the island: only those he has reached are on it, rojo once reached, black once
    /// finished, with the route he has walked between them and, where he is, rings going out and the man himself
    /// standing over the mark. Choosing a reached chapter plays it from its start; Up opens its diary pages.
    /// </summary>
    public sealed class ChapterMap
    {
        public sealed class Chapter
        {
            public int Number { get; set; }

            /// <summary>Printed instead of the number when set, for a chapter that splits one: 1A, 1B.</summary>
            public string Label { get; set; }

            /// <summary>Lon and lat the chapter sets out from, when it is a journey rather than a place: a small mark, and the route starts there.</summary>
            public double[] From { get; set; }
            public string Place { get; set; }

            /// <summary>The country the place is in, printed on the card with the year.</summary>
            public string Country { get; set; }
            public string Year { get; set; }
            public double Lon { get; set; }
            public double Lat { get; set; }
            public GameLevel? Level { get; set; }
            public Vector2 Offset { get; set; }
        }

        /// <summary>A country's name, written on the map over its land.</summary>
        public sealed class Country
        {
            public string Name { get; set; }
            public double Lon { get; set; }
            public double Lat { get; set; }

            /// <summary>Degrees the name is turned, for land that shows only as a sliver at the map's edge; turned, it is not kept inside the view.</summary>
            public float Turn { get; set; }
        }

        private sealed class ChapterFile
        {
            public List<Chapter> Chapters { get; set; }
            public List<Country> Countries { get; set; }
        }

        //--- The projection the map is drawn in (tools/title/map.py's WEST, NORTH, PX_LON, PX_LAT): change one, change both.
        private const double West = -85.9;
        private const double North = 26.0;
        private const double PixelsPerLon = 76.3;
        private const double PixelsPerLat = 76.3 * 92.3 / 85.05;
        private const double TropicLat = 23.44;

        private static readonly Color Paper = new Color(239, 231, 214);
        private static readonly Color Key = new Color(20, 17, 14);
        private static readonly Color Rojo = new Color(179, 47, 38);

        private readonly Texture2D art;
        private readonly List<Chapter> chapters;
        private readonly List<Country> countries;
        private IList<GameLevel> reached = new List<GameLevel>();
        private IList<GameLevel> finished = new List<GameLevel>();
        private IList<GameLevel> beaten = new List<GameLevel>();
        private IList<string> pages = new List<string>();
        private int selected;

        /// <summary>The chapter he is in (or was in last, from the title): the rings and his figure stand on it.</summary>
        private GameLevel? here;

        /// <summary>Seconds since the map opened, for the rings and his breath; Update steps it 1/60 s a call.</summary>
        private float clock;

        /// <summary>True while the chosen chapter's pages are open over the map; and how many of them are scrolled past.</summary>
        private bool reading;
        private int readFrom;

        /// <summary>The hero drawn small over where he is, asked for each draw, as his sheet goes with the level it was loaded for; null draws only the rings.</summary>
        public Func<StandingFigure> FigureOf { get; set; }

        private StandingFigure Figure => FigureOf?.Invoke();

        /// <summary>Drawn inside the pause book, whose tabs take the top: no title of its own.</summary>
        public bool InBook { get; set; }

        /// <summary>True while the pages are open: Back closes them rather than the map.</summary>
        public bool Reading => reading;

        /// <summary>True when any chapter has been reached, so there is something on the map to choose.</summary>
        public bool AnyReached => chapters.Exists(IsReached);

        private ChapterMap(Texture2D art, List<Chapter> chapters, List<Country> countries)
        {
            this.art = art;
            this.chapters = chapters;
            this.countries = countries;
        }

        /// <summary>Reads Content/Chapters.json; an unreadable file leaves an empty map rather than a crash.</summary>
        public static ChapterMap Load(Texture2D art)
        {
            var options = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };
            options.Converters.Add(new Vector2Converter());
            options.Converters.Add(new JsonStringEnumConverter());

            try
            {
                ChapterFile file = JsonSerializer.Deserialize<ChapterFile>(ContentPaths.ReadText("Chapters.json"), options);
                return new ChapterMap(art, file?.Chapters ?? new List<Chapter>(), file?.Countries ?? new List<Country>());
            }
            catch (Exception e)
            {
                Game2x4.SecondaryConsole = "Chapters.json: " + e.Message;
                return new ChapterMap(art, new List<Chapter>(), new List<Country>());
            }
        }

        /// <summary>True when opened from the pause menu: looked at only, no chapter played from it.</summary>
        public bool ViewOnly { get; private set; }

        /// <summary>
        /// Opens on where he is: given the chapter he is in, on that one, to look at only; from the title, on the chapter
        /// last played (last), else the latest reached. Only chapters reached can be chosen.
        /// </summary>
        public void Open(IList<GameLevel> reachedSoFar, IList<GameLevel> finishedSoFar, IList<GameLevel> beatenBefore, IList<string> pagesFound = null, GameLevel? inChapter = null, GameLevel? last = null)
        {
            beaten = beatenBefore ?? new List<GameLevel>();
            pages = pagesFound ?? new List<string>();
            reached = new List<GameLevel>(reachedSoFar ?? new List<GameLevel>());
            finished = finishedSoFar ?? new List<GameLevel>();
            selected = 0;
            reading = false;
            readFrom = 0;
            clock = 0.0f;
            ViewOnly = inChapter.HasValue;

            if (inChapter.HasValue && !reached.Contains(inChapter.Value))
            {
                reached.Add(inChapter.Value);
            }

            here = inChapter ?? (last.HasValue && reached.Contains(last.Value) ? last : (reached.Count > 0 ? reached[reached.Count - 1] : (GameLevel?)null));

            int at = here.HasValue ? chapters.FindIndex(c => c.Level == here) : -1;
            if (at >= 0)
            {
                selected = at;
                return;
            }

            for (int i = reached.Count - 1; i >= 0; i--)
            {
                at = chapters.FindIndex(c => c.Level == reached[i]);

                if (at >= 0)
                {
                    selected = at;
                    break;
                }
            }
        }

        /// <summary>The next chapter he has reached that way round, wrapping; where none is, the choice stays.</summary>
        private void Step(int way)
        {
            for (int k = 1; k < chapters.Count; k++)
            {
                int i = (((selected + (way * k)) % chapters.Count) + chapters.Count) % chapters.Count;

                if (IsReached(chapters[i]))
                {
                    selected = i;
                    return;
                }
            }
        }

        /// <summary>The diary pages that belong to a chapter, in the diary's order.</summary>
        private static List<PageModel> PagesIn(Chapter chapter)
        {
            return Backpack.Pages.Where(p => chapter.Level.HasValue && p.Chapter == chapter.Level).ToList();
        }

        private static Vector2 Project(double lon, double lat)
        {
            return new Vector2((float)((lon - West) * PixelsPerLon), (float)((North - lat) * PixelsPerLat));
        }

        private static Vector2 PlaceOf(Chapter chapter)
        {
            return Project(chapter.Lon, chapter.Lat);
        }

        private static Vector2 MarkOf(Chapter chapter)
        {
            return PlaceOf(chapter) + chapter.Offset;
        }

        /// <summary>A mark fanned out on a leader is drawn smaller: Oriente's are many in little room.</summary>
        private static bool IsFanned(Chapter chapter)
        {
            return chapter.Offset != Vector2.Zero;
        }

        private static string NumberOf(Chapter chapter, string format)
        {
            return string.IsNullOrEmpty(chapter.Label) ? chapter.Number.ToString(format) : chapter.Label;
        }

        private static Vector2? StartOf(Chapter chapter)
        {
            return chapter.From != null && chapter.From.Length == 2 ? Project(chapter.From[0], chapter.From[1]) : (Vector2?)null;
        }

        private bool IsReached(Chapter chapter)
        {
            return chapter.Level.HasValue && reached.Contains(chapter.Level.Value);
        }

        private bool IsFinished(Chapter chapter)
        {
            return chapter.Level.HasValue && finished.Contains(chapter.Level.Value);
        }

        /// <summary>
        /// Left and right walk the chapters reached, in order (up and down inside the pause book, whose tabs take left and right).
        /// The pages open only on their own key, the hands key, never on Enter, so nobody lands in them unasked (Fabio, 2026-12-17).
        /// Enter returns the level to play. With the pages open, Up and Down scroll them and Back or Enter closes them.
        /// </summary>
        public GameLevel? Update()
        {
            clock += 1.0f / 60.0f;

            if (chapters.Count == 0)
            {
                return null;
            }

            Chapter chosen = chapters[selected];

            if (reading)
            {
                if (Controls.Pressed(Act.Back) || Controls.Pressed(Act.Confirm) || Controls.Pressed(Act.Grab))
                {
                    reading = false;
                }
                else if (Controls.Pressed(Act.Down))
                {
                    readFrom = Math.Min(readFrom + 1, Math.Max(0, PagesIn(chosen).Count - 1));
                }
                else if (Controls.Pressed(Act.Up))
                {
                    readFrom = Math.Max(0, readFrom - 1);
                }

                return null;
            }

            //--- In the book left and right turn its tabs, so there up and down choose.
            if (Controls.Pressed(InBook ? Act.Down : Act.Right))
            {
                Step(1);
            }
            else if (Controls.Pressed(InBook ? Act.Up : Act.Left))
            {
                Step(-1);
            }

            chosen = chapters[selected];
            if (IsReached(chosen) && PagesIn(chosen).Count > 0 && Controls.Pressed(Act.Grab))
            {
                reading = true;
                readFrom = 0;
                return null;
            }

            if (Controls.Pressed(Act.Confirm) && IsReached(chosen) && !ViewOnly)
            {
                Game2x4.Trace?.WriteLine("    map chose chapter " + NumberOf(chosen, "0") + " (" + chosen.Level + ")");
                return chosen.Level;
            }

            return null;
        }

        public void Draw(SpriteBatch spriteBatch, SpriteFont title, SpriteFont small, Texture2D pixel, Rectangle view, SpriteFont reader = null)
        {
            spriteBatch.Draw(art, view, Color.White);

            if (!InBook)
            {
                spriteBatch.DrawString(title, Strings.Chapters, new Vector2(26, 20), Paper, 0.0f, Vector2.Zero, 1.2f, SpriteEffects.None, 0.0f);
            }

            Vector2 tropic = title.MeasureString(Strings.TropicOfCancer) * 0.45f;
            spriteBatch.DrawString(title, Strings.TropicOfCancer, new Vector2(26, (float)((North - TropicLat) * PixelsPerLat) - tropic.Y - 4), Paper, 0.0f, Vector2.Zero, 0.45f, SpriteEffects.None, 0.0f);

            //--- Centred on its land, and kept inside the view where a country runs off its edge.
            foreach (Country country in countries)
            {
                string name = Strings.World(country.Name).ToUpperInvariant();
                //--- 0.46 keeps the capitals over 9 pixels on a Steam Deck (1280 wide), Valve's floor.
                Vector2 size = title.MeasureString(name) * 0.46f;

                if (country.Turn != 0.0f)
                {
                    spriteBatch.DrawString(title, name, Project(country.Lon, country.Lat), Key * 0.75f, MathHelper.ToRadians(country.Turn), title.MeasureString(name) / 2.0f, 0.46f, SpriteEffects.None, 0.0f);
                    continue;
                }

                Vector2 at = Project(country.Lon, country.Lat) - (size / 2.0f);
                at.X = MathHelper.Clamp(at.X, 8.0f, view.Width - size.X - 8.0f);
                spriteBatch.DrawString(title, name, at, Key * 0.75f, 0.0f, Vector2.Zero, 0.46f, SpriteEffects.None, 0.0f);
            }

            DrawRoute(spriteBatch, pixel);

            //--- Leaders first, so a fanned-out mark sits on its line rather than under it; a dot where the place is.
            foreach (Chapter chapter in chapters)
            {
                if (!IsReached(chapter))
                {
                    continue;
                }

                if (IsFanned(chapter))
                {
                    Line(spriteBatch, pixel, PlaceOf(chapter), MarkOf(chapter), 1.0f, Key);
                    Diamond(spriteBatch, pixel, PlaceOf(chapter), 5.0f, Key);
                }

                if (StartOf(chapter).HasValue)
                {
                    Diamond(spriteBatch, pixel, StartOf(chapter).Value, 9.0f, Key);
                    Diamond(spriteBatch, pixel, StartOf(chapter).Value, 5.0f, IsReached(chapter) ? Rojo : Paper);
                }
            }

            //--- Only where he has been: the rest of the island is still to be walked.
            for (int i = 0; i < chapters.Count; i++)
            {
                if (IsReached(chapters[i]))
                {
                    DrawMark(spriteBatch, title, pixel, chapters[i], i == selected);
                }
            }

            DrawHere(spriteBatch, pixel);
            DrawCard(spriteBatch, title, small, pixel, view);

            if (reading)
            {
                DrawPages(spriteBatch, title, reader ?? small, pixel, view);
            }
        }

        /// <summary>Where he is: rojo rings going out from the mark, and the man himself standing over it, rising and settling.</summary>
        private void DrawHere(SpriteBatch spriteBatch, Texture2D pixel)
        {
            Chapter chapter = here.HasValue ? chapters.Find(c => c.Level == here) : null;

            if (chapter == null)
            {
                return;
            }

            Vector2 at = MarkOf(chapter);
            const float Period = 1.8f;

            for (int ring = 0; ring < 3; ring++)
            {
                float t = ((clock / Period) + (ring / 3.0f)) % 1.0f;
                Ring(spriteBatch, pixel, at, 16.0f + (t * 50.0f), Paper * (0.9f * (1.0f - t)), 5.0f);
                Ring(spriteBatch, pixel, at, 16.0f + (t * 50.0f), Rojo * (1.0f - t), 3.0f);
            }

            if (Figure == null)
            {
                return;
            }

            bool fanned = IsFanned(chapter);
            bool chosen = chapters[selected] == chapter;
            float outer = chosen ? (fanned ? 22.0f : 26.0f) : (fanned ? 14.0f : 18.0f);
            float bob = 3.0f * (float)Math.Abs(Math.Sin(clock * 2.4f));
            //--- He stands on the side away from the nearest mark, so he never hides a chapter beside his (Oriente's are close).
            Chapter nearest = chapters.Where(c => c != chapter && IsReached(c)).OrderBy(c => Vector2.DistanceSquared(MarkOf(c), at)).FirstOrDefault();
            bool left = nearest != null && Vector2.Distance(MarkOf(nearest), at) < 90.0f && MarkOf(nearest).X > at.X;
            Vector2 feet = at + new Vector2(left ? -(outer + 12.0f) : outer + 12.0f, outer * 0.5f - bob);

            //--- His shadow on the paper stays put while he rises off it.
            spriteBatch.Draw(pixel, new Rectangle((int)feet.X - 9, (int)(at.Y + (outer * 0.5f)) - 1, 18, 3), Key * 0.45f);
            Figure.Draw(spriteBatch, feet, 64.0f, clock, Inks.Player, left);
        }

        /// <summary>A ring of dots round a centre, for the rings going out from where he is.</summary>
        private static void Ring(SpriteBatch spriteBatch, Texture2D pixel, Vector2 centre, float radius, Color ink, float dot)
        {
            int dots = Math.Max(16, (int)(radius * 1.6f));

            for (int i = 0; i < dots; i++)
            {
                float a = MathHelper.TwoPi * i / dots;
                spriteBatch.Draw(pixel, centre + (new Vector2((float)Math.Cos(a), (float)Math.Sin(a)) * radius), null, ink, 0.0f, new Vector2(0.5f, 0.5f), dot, SpriteEffects.None, 0.0f);
            }
        }

        /// <summary>The chosen chapter's diary pages on a sheet over the map: each one found in full, each still missing as a gap.</summary>
        private void DrawPages(SpriteBatch spriteBatch, SpriteFont title, SpriteFont reader, Texture2D pixel, Rectangle view)
        {
            Chapter chapter = chapters[selected];
            List<PageModel> inChapter = PagesIn(chapter);
            int found = inChapter.Count(p => pages.Contains(p.Id));

            spriteBatch.Draw(pixel, view, Key * 0.55f);
            Rectangle sheet = new Rectangle((view.Width - 780) / 2, InBook ? 96 : 90, 780, view.Height - (InBook ? 96 + Game2x4.BookFoot + 12 : 90 + 50));
            spriteBatch.Draw(pixel, new Rectangle(sheet.X + 4, sheet.Y + 4, sheet.Width, sheet.Height), Key);
            spriteBatch.Draw(pixel, sheet, Paper);
            spriteBatch.Draw(pixel, new Rectangle(sheet.X, sheet.Y, 10, sheet.Height), Rojo);

            int x = sheet.X + 40;
            int wide = sheet.Width - 80;
            spriteBatch.DrawString(title, Strings.ChapterLabel + " " + NumberOf(chapter, "00") + "  ·  " + Strings.World(chapter.Place).ToUpperInvariant(), new Vector2(x, sheet.Y + 20), Rojo, 0.0f, Vector2.Zero, 0.6f, SpriteEffects.None, 0.0f);
            spriteBatch.DrawString(title, Strings.DiaryPages + "  " + found + " / " + inChapter.Count, new Vector2(x, sheet.Y + 52), Key, 0.0f, Vector2.Zero, 0.85f, SpriteEffects.None, 0.0f);

            float y = sheet.Y + 112;
            float bottom = sheet.Bottom - (InBook ? 26 : 56);

            for (int i = readFrom; i < inChapter.Count && y < bottom; i++)
            {
                PageModel page = inChapter[i];

                if (!pages.Contains(page.Id))
                {
                    spriteBatch.DrawString(reader, "·  ·  ·   " + Strings.PageMissing, new Vector2(x, y), Key * 0.45f);
                    y += reader.LineSpacing + 22;
                    continue;
                }

                spriteBatch.DrawString(reader, Strings.World(page.Date) ?? string.Empty, new Vector2(x, y), Rojo);
                y += reader.LineSpacing + 2;

                foreach (string line in Wrap(reader, Strings.World(page.Text) ?? string.Empty, wide))
                {
                    spriteBatch.DrawString(reader, line, new Vector2(x, y), Key);
                    y += reader.LineSpacing;
                }

                y += 22;
            }

            string hint = (readFrom > 0 || y >= bottom ? Strings.PagesScroll + "      " : string.Empty) + (Controls.UsingPad ? Strings.PagesClosePad : Strings.PagesClose);
            pagesLegend = hint;
            if (InBook)
            {
                return;
            }

            spriteBatch.DrawString(title, hint, new Vector2(x, sheet.Bottom - 40), Key * 0.7f, 0.0f, Vector2.Zero, 0.5f, SpriteEffects.None, 0.0f);
        }

        /// <summary>What the open pages' own keys are, as last drawn.</summary>
        private string pagesLegend = string.Empty;

        /// <summary>The map's part of the pause book's one legend: its own keys, never the tabs' or the closing one.</summary>
        public string Legend
        {
            get
            {
                if (Reading)
                {
                    return pagesLegend;
                }

                if (chapters.Count == 0 || !IsReached(chapters[selected]))
                {
                    return string.Empty;
                }

                return Strings.MapChoose + (PagesIn(chapters[selected]).Count > 0 ? "      " + PadMark(Controls.GlyphFor(Act.Grab)) + "   " + Strings.MapHintReadPages : string.Empty);
            }
        }

        /// <summary>A key or button as the hints print it: a PlayStation shape by its look, else its letter.</summary>
        private static string PadMark(Glyph key)
        {
            switch (key.Mark)
            {
                case "square": return "[]";
                case "cross": return "X";
                case "circle": return "O";
                case "triangle": return "^";
                default: return key.Label;
            }
        }

        /// <summary>Words into lines no wider than wide.</summary>
        internal static List<string> Wrap(SpriteFont font, string text, float wide, float scale = 1.0f)
        {
            var lines = new List<string>();
            var line = new System.Text.StringBuilder();

            foreach (string word in text.Split(' ', StringSplitOptions.RemoveEmptyEntries))
            {
                string tried = line.Length == 0 ? word : line + " " + word;

                if (line.Length > 0 && font.MeasureString(tried).X * scale > wide)
                {
                    lines.Add(line.ToString());
                    line.Clear().Append(word);
                }
                else
                {
                    line.Clear().Append(tried);
                }
            }

            if (line.Length > 0)
            {
                lines.Add(line.ToString());
            }

            return lines;
        }

        /// <summary>The way he has come: rojo dashes through the chapters' places in the order he reached them.</summary>
        private void DrawRoute(SpriteBatch spriteBatch, Texture2D pixel)
        {
            Chapter previous = null;

            foreach (GameLevel level in reached)
            {
                Chapter chapter = chapters.Find(c => c.Level == level);

                if (chapter == null)
                {
                    continue;
                }

                Vector2? from = StartOf(chapter) ?? (previous != null ? PlaceOf(previous) : (Vector2?)null);

                if (from.HasValue)
                {
                    Dashes(spriteBatch, pixel, from.Value, PlaceOf(chapter));
                }

                previous = chapter;
            }
        }

        private static void Dashes(SpriteBatch spriteBatch, Texture2D pixel, Vector2 from, Vector2 to)
        {
            Vector2 along = to - from;
            float length = along.Length();

            for (float d = 0.0f; d < length; d += 16.0f)
            {
                Line(spriteBatch, pixel, from + (along * (d / length)), from + (along * (Math.Min(d + 9.0f, length) / length)), 3.0f, Rojo);
            }
        }

        /// <summary>A diamond in a key outline: paper inside until reached, rojo once reached, key once finished.</summary>
        private void DrawMark(SpriteBatch spriteBatch, SpriteFont font, Texture2D pixel, Chapter chapter, bool chosen)
        {
            Vector2 at = MarkOf(chapter);
            bool fanned = IsFanned(chapter);
            float outer = chosen ? (fanned ? 22.0f : 26.0f) : (fanned ? 14.0f : 18.0f);
            Color fill = IsFinished(chapter) ? Key : IsReached(chapter) ? Rojo : Paper;

            if (chosen)
            {
                Diamond(spriteBatch, pixel, at, outer + 10.0f, Paper);
            }

            Diamond(spriteBatch, pixel, at, outer, Key);
            Diamond(spriteBatch, pixel, at, outer - 6.0f, fill);

            //--- Not built yet: a hollow mark with a dash across it, so a plan reads as a plan.
            if (!chapter.Level.HasValue)
            {
                Line(spriteBatch, pixel, at - new Vector2(4, 0), at + new Vector2(4, 0), 2.0f, Key);
            }

            string number = NumberOf(chapter, "0");
            float type = fanned ? 0.46f : 0.55f;
            Vector2 size = font.MeasureString(number) * type;
            Vector2 label = at + new Vector2(-size.X / 2.0f, -(outer * 0.75f) - size.Y - 2.0f);
            spriteBatch.DrawString(font, number, label + Vector2.One, Key, 0.0f, Vector2.Zero, type, SpriteEffects.None, 0.0f);
            spriteBatch.DrawString(font, number, label, chosen ? Paper : Paper * 0.85f, 0.0f, Vector2.Zero, type, SpriteEffects.None, 0.0f);
        }

        /// <summary>The chosen chapter on a paper card in the open sea south of the west: number, place, year, and whether it can be played.</summary>
        private void DrawCard(SpriteBatch spriteBatch, SpriteFont title, SpriteFont small, Texture2D pixel, Rectangle view)
        {
            if (chapters.Count == 0)
            {
                return;
            }

            Chapter chapter = chapters[selected];
            Rectangle card = InBook ? new Rectangle(28, 506, 540, 196) : new Rectangle(28, 506, 540, 224);

            spriteBatch.Draw(pixel, new Rectangle(card.X + 3, card.Y + 3, card.Width, card.Height), Key);
            spriteBatch.Draw(pixel, card, Paper);
            spriteBatch.Draw(pixel, new Rectangle(card.X, card.Y, 10, card.Height), Rojo);

            int x = card.X + 30;

            //--- A new journey: nothing on the map yet.
            if (!IsReached(chapter))
            {
                spriteBatch.DrawString(title, Strings.NothingReached, new Vector2(x, card.Y + 40), Key, 0.0f, Vector2.Zero, 0.7f, SpriteEffects.None, 0.0f);
                if (InBook)
                {
                    return;
                }

                string backHint = Controls.UsingPad ? Strings.PagesClosePad : Strings.PagesClose;
                spriteBatch.DrawString(title, backHint, new Vector2(x, card.Bottom - 34), Key * 0.75f, 0.0f, Vector2.Zero, 0.5f, SpriteEffects.None, 0.0f);
                return;
            }

            spriteBatch.DrawString(title, Strings.ChapterLabel + " " + NumberOf(chapter, "00"), new Vector2(x, card.Y + 16), Rojo, 0.0f, Vector2.Zero, 0.7f, SpriteEffects.None, 0.0f);
            //--- A long place ("Arroyo Hondo and the Jaibo") is drawn smaller rather than past the card's edge.
            string place = Strings.World(chapter.Place).ToUpperInvariant();
            float fit = System.Math.Min(1.0f, (card.Right - 20 - x) / title.MeasureString(place).X);
            spriteBatch.DrawString(title, place, new Vector2(x, card.Y + 46 + (1.0f - fit) * 12.0f), Key, 0.0f, Vector2.Zero, fit, SpriteEffects.None, 0.0f);

            string where = string.Join(" · ", new[] { Strings.World(chapter.Country), chapter.Year }.Where(part => !string.IsNullOrEmpty(part)));

            if (where.Length > 0)
            {
                spriteBatch.DrawString(small, where, new Vector2(x, card.Y + 92), Key);
            }

            //--- Only what is worth saying: a chapter merely reached says nothing (Fabio, 2026-12-17).
            string status = !chapter.Level.HasValue ? Strings.NotYetBuilt
                : IsFinished(chapter) ? Strings.Finished
                : null;
            if (status != null)
            {
                spriteBatch.DrawString(title, status, new Vector2(x, card.Y + 128), chapter.Level.HasValue ? Rojo : Key * 0.6f, 0.0f, Vector2.Zero, 0.65f, SpriteEffects.None, 0.0f);
            }

            //--- Finished in a play that went on to the end: the flag's white star on its rojo triangle, in the card's corner.
            if (chapter.Level.HasValue && beaten.Contains(chapter.Level.Value))
            {
                DrawStar(spriteBatch, pixel, card);
            }

            //--- What of its diary he has found, a leaf for each page, so a chapter with a page still in it is worth going back to.
            List<PageModel> inChapter = PagesIn(chapter);
            int found = inChapter.Count(p => pages.Contains(p.Id));

            if (inChapter.Count > 0)
            {
                string count = Strings.DiaryPages + "  " + found + " / " + inChapter.Count;
                spriteBatch.DrawString(title, count, new Vector2(x, card.Y + 160), Key * 0.8f, 0.0f, Vector2.Zero, 0.55f, SpriteEffects.None, 0.0f);
                float leafX = x + (title.MeasureString(count).X * 0.55f) + 16.0f;

                for (int i = 0; i < inChapter.Count; i++)
                {
                    Rectangle leaf = new Rectangle((int)leafX + (i * 16), card.Y + 163, 11, 15);
                    spriteBatch.Draw(pixel, leaf, Key);
                    if (!pages.Contains(inChapter[i].Id))
                    {
                        spriteBatch.Draw(pixel, new Rectangle(leaf.X + 2, leaf.Y + 2, leaf.Width - 4, leaf.Height - 4), Paper);
                    }
                }
            }
            else
            {
                spriteBatch.DrawString(title, Strings.NoPagesHere, new Vector2(x, card.Y + 160), Key * 0.5f, 0.0f, Vector2.Zero, 0.55f, SpriteEffects.None, 0.0f);
            }

            if (InBook)
            {
                return;
            }

            bool plays = !ViewOnly;
            bool reads = inChapter.Count > 0;
            string hints = Controls.UsingPad
                ? (plays ? Strings.MapHintsPlayPad : Strings.MapHintsPad)
                : (plays ? Strings.MapHintsPlay : Strings.MapHints);
            if (reads)
            {
                Glyph key = Controls.GlyphFor(Act.Grab);
                hints = PadMark(key) + "  " + Strings.MapHintReadPages + "      " + hints;
            }

            //--- Long hints in a long language are drawn smaller rather than past the card's edge.
            float type = Math.Min(0.5f, (card.Right - 16 - x) / title.MeasureString(hints).X);
            spriteBatch.DrawString(title, hints, new Vector2(x, card.Bottom - 34), Key * 0.75f, 0.0f, Vector2.Zero, type, SpriteEffects.None, 0.0f);
        }

        /// <summary>The card's top right corner as the Cuban flag's hoist: a rojo triangle, and on it the white five-pointed star.</summary>
        private static void DrawStar(SpriteBatch spriteBatch, Texture2D pixel, Rectangle card)
        {
            const int Side = 58;

            for (int row = 0; row < Side; row++)
            {
                int wide = Side - row;
                spriteBatch.Draw(pixel, new Rectangle(card.Right - wide, card.Y + row, wide, 1), Rojo);
            }

            //--- A point straight up, as on the flag, set in the triangle's fat corner.
            Vector2 centre = new Vector2(card.Right - 17.5f, card.Y + 18.0f);
            const float Outer = 11.0f, Inner = Outer * 0.382f;
            var points = new Vector2[10];
            for (int i = 0; i < 10; i++)
            {
                float a = -MathHelper.PiOver2 + (i * MathHelper.Pi / 5.0f);
                float r = i % 2 == 0 ? Outer : Inner;
                points[i] = centre + (new Vector2((float)Math.Cos(a), (float)Math.Sin(a)) * r);
            }

            Fill(spriteBatch, pixel, points, Color.White);
        }

        /// <summary>A closed outline filled a pixel row at a time, even-odd, so a star's points come out whole.</summary>
        private static void Fill(SpriteBatch spriteBatch, Texture2D pixel, Vector2[] points, Color ink)
        {
            float top = points.Min(p => p.Y), bottom = points.Max(p => p.Y);
            var crossings = new List<float>();

            for (float y = (float)Math.Floor(top) + 0.5f; y < bottom; y += 1.0f)
            {
                crossings.Clear();
                for (int i = 0; i < points.Length; i++)
                {
                    Vector2 a = points[i], b = points[(i + 1) % points.Length];
                    if ((a.Y <= y && b.Y > y) || (b.Y <= y && a.Y > y))
                    {
                        crossings.Add(a.X + ((y - a.Y) / (b.Y - a.Y) * (b.X - a.X)));
                    }
                }

                crossings.Sort();
                for (int i = 0; i + 1 < crossings.Count; i += 2)
                {
                    spriteBatch.Draw(pixel, new Vector2(crossings[i], y - 0.5f), null, ink, 0.0f, Vector2.Zero, new Vector2(crossings[i + 1] - crossings[i], 1.0f), SpriteEffects.None, 0.0f);
                }
            }
        }

        private static void Diamond(SpriteBatch spriteBatch, Texture2D pixel, Vector2 centre, float size, Color ink)
        {
            spriteBatch.Draw(pixel, centre, null, ink, MathHelper.PiOver4, new Vector2(0.5f, 0.5f), new Vector2(size * 0.7071f, size * 0.7071f), SpriteEffects.None, 0.0f);
        }

        private static void Line(SpriteBatch spriteBatch, Texture2D pixel, Vector2 from, Vector2 to, float width, Color ink)
        {
            Vector2 along = to - from;

            if (along == Vector2.Zero)
            {
                return;
            }

            spriteBatch.Draw(pixel, from, null, ink, (float)Math.Atan2(along.Y, along.X), new Vector2(0.0f, 0.5f), new Vector2(along.Length(), width), SpriteEffects.None, 0.0f);
        }
    }
}
