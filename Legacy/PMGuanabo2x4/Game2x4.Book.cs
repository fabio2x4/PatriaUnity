using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Presentation;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>
    /// The pause book (Fabio, 2026-12-17, after Zelda's subscreens): three tabs over the still chapter, turned with the
    /// left and right arrows (Q and E, the shoulders, too). Status: the man himself breathing, big, what he swings and throws, his life, and the log;
    /// Inventory: the jolongo; Map: the chapters he has reached, where he is, and each one's diary pages.
    /// </summary>
    public partial class Game2x4
    {
        private enum BookTab
        {
            Status,
            Inventory,
            Map,
        }

        private const int BookTabs = 3;

        /// <summary>Under the tabs: what each leaf draws from.</summary>
        private const int BookTop = 76;

        /// <summary>How tall the one strip at the foot of every leaf is, where its keys are told (Fabio, 2026-12-23: the same place for all three).</summary>
        public const int BookFoot = 44;

        private static readonly Color BookPaper = new Color(239, 231, 214);
        private static readonly Color BookOchre = new Color(184, 129, 28);
        private static readonly Color BookRojo = new Color(179, 47, 38);
        private static readonly Color BookKey = new Color(20, 17, 14);

        /// <summary>True while the book is open over the pause menu, and its open tab.</summary>
        private bool showingBook;
        private BookTab bookTab;

        /// <summary>Seconds the book has been open, for his breath on the status leaf.</summary>
        private float bookClock;

        /// <summary>The HUD's life bottle, drawn big on the status leaf with blood of its own; loaded the first time the leaf shows.</summary>
        private LifeBottle bookBottle;

        /// <summary>How big the status leaf draws the bottle, against the HUD's.</summary>
        private const float BookBottleZoom = 1.2f;

        /// <summary>His 160-px cell drawn this tall: one zoom for all three heroes, so Martí, Gómez and Maceo keep their heights to one another.</summary>
        private const float FigureCell = 500.0f;

        /// <summary>The weapon on show: its tilt off the level (blade up), how fast it turns about the upright, how long it is drawn.</summary>
        private const float WeaponTilt = -0.55f, WeaponTurn = 1.5f, WeaponLength = 116.0f;

        /// <summary>Each hero's standing figure, loaded the first time the book shows him, with the level's content (his sheet is there already) and let go with it;
        /// with no level, from a content of the title's own.</summary>
        private readonly Dictionary<string, StandingFigure> figures = new Dictionary<string, StandingFigure>(StringComparer.OrdinalIgnoreCase);

        /// <summary>The sheet the chapter's hero is drawn from: Martí, unless the chapter is Gómez's or Maceo's.</summary>
        private string HeroSheet
        {
            get
            {
                string sheet = currentLevelComponent?.Chapter?.Player;
                return string.IsNullOrEmpty(sheet) ? "SS003MARTI" : sheet;
            }
        }

        private ContentManager figuresFrom, titleSheets;

        private StandingFigure FigureFor(string sheet)
        {
            ContentManager from = currentLevelComponent?.Content ?? (titleSheets ??= new SortedContent(Services, Content.RootDirectory));

            if (from != figuresFrom)
            {
                figures.Clear();
                figuresFrom = from;

                if (from != titleSheets)
                {
                    titleSheets?.Unload();
                }
            }

            if (!figures.TryGetValue(sheet, out StandingFigure figure))
            {
                figure = StandingFigure.Load(from, sheet);
                figures[sheet] = figure;
            }

            return figure;
        }

        /// <summary>The hero's name over his figure, by his sheet.</summary>
        private static string HeroName(string sheet)
        {
            string s = sheet.ToUpperInvariant();
            return s.Contains("GOMEZ") ? "MÁXIMO GÓMEZ" : s.Contains("MACEO") ? "ANTONIO MACEO" : "JOSÉ MARTÍ";
        }

        private void OpenBook(BookTab tab)
        {
            showingBook = true;
            bookTab = tab;
            bookClock = 0.0f;
            logBack = 0;
            chapterMap.Open(reached, finished, beaten, CurrentRun.Pages, currentLevel);
            chapterMap.InBook = true;
            chapterMap.FigureOf = () => FigureFor(HeroSheet);
        }

        /// <summary>
        /// Left and right turn the tabs on every leaf, the map's too (it chooses with up and down); Q and E and the shoulders as well.
        /// Back closes the book, unless a chapter's pages are open on the map, which it closes first.
        /// </summary>
        private void UpdateBook(bool back)
        {
            bookClock += 1.0f / 60.0f;
            bool reading = bookTab == BookTab.Map && chapterMap.Reading;

            if (!reading)
            {
                int turn = Controls.Pressed(Act.TabNext) || Controls.Pressed(Act.Right) ? 1
                    : Controls.Pressed(Act.TabPrevious) || Controls.Pressed(Act.Left) ? -1 : 0;

                if (turn != 0)
                {
                    bookTab = (BookTab)(((int)bookTab + turn + BookTabs) % BookTabs);
                    logBack = 0;
                    Trace?.WriteLine("    book tab " + bookTab);
                    return;
                }
            }

            switch (bookTab)
            {
                case BookTab.Status:
                    if (Controls.Pressed(Act.Up))
                    {
                        logBack++;
                    }
                    else if (Controls.Pressed(Act.Down))
                    {
                        logBack = Math.Max(0, logBack - 1);
                    }

                    break;

                case BookTab.Map:
                    chapterMap.Update();
                    break;
            }

            if (back && !reading)
            {
                showingBook = false;
            }
            else if (ConfirmPressed())
            {
                showingBook = false;
            }
        }

        private void DrawBook()
        {
            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);

            if (bookTab == BookTab.Map)
            {
                chapterMap.Draw(spriteBatch, titleFont, scoreFont, pixel, ClientBounds, hintFont);
            }
            else
            {
                spriteBatch.Draw(pixel, ClientBounds, BookKey * 0.92f);

                if (bookTab == BookTab.Status)
                {
                    DrawStatusLeaf();
                }
                else
                {
                    DrawInventoryLeaf();
                }
            }

            DrawTabs();
            DrawLegend(BookLegend());
            spriteBatch.End();
        }

        /// <summary>The open leaf's keys: its own first between the tabs' and the closing one; a chapter's pages open on the map have only theirs.</summary>
        private string BookLegend()
        {
            const string Gap = "      ";

            if (bookTab == BookTab.Map && chapterMap.Reading)
            {
                return chapterMap.Legend;
            }

            string own = bookTab == BookTab.Status ? Strings.LogReadBack : bookTab == BookTab.Map ? chapterMap.Legend : string.Empty;
            return Strings.BookTabs + (own.Length > 0 ? Gap + own : string.Empty) + Gap + (Controls.UsingPad ? Strings.BookClosePad : Strings.BookClose);
        }

        /// <summary>The strip at the foot of every leaf, the tabs' own turned over, with the legend in its middle.</summary>
        private void DrawLegend(string legend)
        {
            int top = ClientBounds.Height - BookFoot;
            spriteBatch.Draw(pixel, new Rectangle(0, top, ClientBounds.Width, BookFoot), BookKey);
            spriteBatch.Draw(pixel, new Rectangle(0, top, ClientBounds.Width, 2), BookRojo);
            Vector2 whole = titleFont.MeasureString(legend);
            float type = Math.Min(0.5f, (ClientBounds.Width - 40) / whole.X);
            spriteBatch.DrawString(titleFont, legend, new Vector2((int)((ClientBounds.Width - (whole.X * type)) / 2.0f), (int)(top + 2 + ((BookFoot - 2 - (whole.Y * type)) / 2.0f))), BookPaper * 0.75f, 0.0f, Vector2.Zero, type, SpriteEffects.None, 0.0f);
        }

        /// <summary>The tabs across the top, the open one on rojo; the keys that turn them at either end.</summary>
        private void DrawTabs()
        {
            spriteBatch.Draw(pixel, new Rectangle(0, 0, ClientBounds.Width, BookTop - 12), BookKey * 0.94f);
            spriteBatch.Draw(pixel, new Rectangle(0, BookTop - 14, ClientBounds.Width, 2), BookRojo);

            string[] names = { Strings.TabStatus, Strings.TabInventory, Strings.TabMap };
            const float Type = 0.8f, Gap = 28.0f, Inset = 22.0f;
            float total = names.Sum(n => (titleFont.MeasureString(n).X * Type) + (Inset * 2.0f)) + (Gap * (names.Length - 1));
            float x = (ClientBounds.Width - total) / 2.0f;

            for (int i = 0; i < names.Length; i++)
            {
                float wide = (titleFont.MeasureString(names[i]).X * Type) + (Inset * 2.0f);
                bool open = (int)bookTab == i;

                if (open)
                {
                    spriteBatch.Draw(pixel, new Rectangle((int)x, 10, (int)wide, BookTop - 24), BookRojo);
                }

                spriteBatch.DrawString(titleFont, names[i], new Vector2((int)(x + Inset), 18), open ? BookPaper : BookPaper * 0.42f, 0.0f, Vector2.Zero, Type, SpriteEffects.None, 0.0f);
                x += wide + Gap;
            }

            string left = "<";
            string right = ">";
            spriteBatch.DrawString(titleFont, left, new Vector2(30, 22), BookPaper * 0.55f, 0.0f, Vector2.Zero, 0.6f, SpriteEffects.None, 0.0f);
            Vector2 rightSize = titleFont.MeasureString(right) * 0.6f;
            spriteBatch.DrawString(titleFont, right, new Vector2(ClientBounds.Width - 30 - rightSize.X, 22), BookPaper * 0.55f, 0.0f, Vector2.Zero, 0.6f, SpriteEffects.None, 0.0f);
        }

        /// <summary>The man standing big on a rojo sun, his name and place over him; what he has in the middle; the log on the right.</summary>
        private void DrawStatusLeaf()
        {
            string sheet = HeroSheet;
            ChapterModel chapter = currentLevelComponent?.Chapter;

            //--- Left: the poster. A rojo sun, his shadow, and him breathing in front of it.
            Vector2 feet = new Vector2(230, 690);
            Disc(new Vector2(feet.X, 400), 168.0f, BookRojo);
            if (DropShadow != null)
            {
                spriteBatch.Draw(DropShadow, new Rectangle((int)feet.X - 120, (int)feet.Y - 16, 240, 32), Color.Black * 0.55f);
            }

            FigureFor(sheet)?.Draw(spriteBatch, feet, FigureCell, bookClock, Inks.Player);

            string name = HeroName(sheet);
            Vector2 nameSize = titleFont.MeasureString(name) * 0.8f;
            spriteBatch.DrawString(titleFont, name, new Vector2((int)(feet.X - (nameSize.X / 2.0f)), BookTop + 8), BookPaper, 0.0f, Vector2.Zero, 0.8f, SpriteEffects.None, 0.0f);
            string where = string.Join("  ·  ", new[] { Strings.World(chapter?.Place), Strings.World(chapter?.Date) }.Where(p => !string.IsNullOrEmpty(p)));
            if (where.Length > 0)
            {
                Vector2 whereSize = scoreFont.MeasureString(where);
                float fit = Math.Min(1.0f, 400.0f / whereSize.X);
                spriteBatch.DrawString(scoreFont, where, new Vector2((int)(feet.X - (whereSize.X * fit / 2.0f)), BookTop + 48), BookPaper * 0.65f, 0.0f, Vector2.Zero, fit, SpriteEffects.None, 0.0f);
            }

            //--- Middle: life, the weapon, what he throws, what he has found.
            const int Mid = 470, MidWide = 380;
            int y = BookTop + 14;

            //--- His life in the same bottle as the HUD's, bigger, its name under the cone.
            bookBottle ??= new LifeBottle(Content.Load<Texture2D>(@"Images\BP1887BOTTLE"), Content.Load<Texture2D>(@"Images\BP1887BOTTLEMASK"));
            float life = UserControlledSprite.CurrentLife / (float)UserControlledSprite.MaxLife;

            //--- On a paper card, as the map's are: the glass is drawn in black ink and would be lost on the dark leaf.
            Vector2 glass = bookBottle.Size * BookBottleZoom;
            Rectangle bottleCard = new Rectangle(Mid - 8, y - 6, MidWide - 20, (int)glass.Y + 12);
            spriteBatch.Draw(pixel, new Rectangle(bottleCard.X + 3, bottleCard.Y + 3, bottleCard.Width, bottleCard.Height), BookKey);
            spriteBatch.Draw(pixel, bottleCard, BookPaper);
            spriteBatch.Draw(pixel, new Rectangle(bottleCard.X, bottleCard.Y, 6, bottleCard.Height), BookRojo);
            bookBottle.Draw(spriteBatch, new Vector2(Mid + 6, y), BookBottleZoom, life, 1.0f / 60.0f);
            Heading(Strings.Life, Mid + 6 + (int)glass.X + 10, y + (int)(glass.Y / 2.0f) - 10);
            y += (int)glass.Y + 18;

            Heading(Strings.Weapon, Mid, y);
            y += 26;
            UserControlledSprite hero = currentLevelComponent?.Hero;
            bool machete = CurrentRun.Has("machete") && hero != null && hero.CanSwing;
            string weaponName = machete ? Strings.MacheteName : hero != null && hero.CanSwing ? Strings.StickName : Strings.Fists;
            Texture2D weapon = machete ? ItemIcon("BP1760MACHETE") : hero != null && hero.CanSwing ? ItemIcon("BP1888STICK") : null;
            y = WeaponRow(weapon, weaponName, Mid, y, 0.0f);

            if (CurrentRun.Has("revolver") && Backpack.Item("revolver") != null)
            {
                y = WeaponRow(ItemIcon(Backpack.Item("revolver").Icon), Strings.RevolverName, Mid, y, MathHelper.PiOver2);
            }

            y += 10;
            Heading(Strings.InHand, Mid, y);
            string held = hero?.Held;
            spriteBatch.DrawString(scoreFont, held == null ? Strings.Nothing : Strings.HeldName(held), new Vector2(Mid + 160, y + 2), BookPaper);
            y += 40;

            //--- What he throws is told once he has had the first of it, never as a zero (Fabio, 2026-12-23).
            int stones = CurrentRun.GatheredCount(RunState.Stones), leaves = CurrentRun.GatheredCount(RunState.Leaves);
            if (stones > 0 || leaves > 0 || Backpack.Items.Any(i => i.Spent && CurrentRun.Count(i.Id) > 0))
            {
                Heading(Strings.Ammo, Mid, y);
                y += 30;
            }

            if (stones > 0)
            {
                y = IconRow(ItemIcon("BP005PEBBLE"), Strings.Stones, "×" + stones, Mid, y, 34);
            }

            if (leaves > 0)
            {
                y = IconRow(ItemIcon("BP592ARMFUL"), Strings.Leaves, "×" + leaves, Mid, y, 34);
            }

            foreach (ItemModel item in Backpack.Items)
            {
                if (item.Spent && CurrentRun.Count(item.Id) > 0)
                {
                    HeldModel hand = Backpack.Hand(item.Hand ?? item.Id);
                    Texture2D icon = ItemIcon(string.IsNullOrEmpty(item.Icon) ? hand?.Texture : item.Icon);
                    y = IconRow(icon, Strings.World(item.Name), "×" + CurrentRun.Count(item.Id) + " / " + item.MostCarried, Mid, y, 34);
                }
            }

            y += 12;
            int pagesFound = Backpack.Pages.Count(p => CurrentRun.Pages.Contains(p.Id));
            Tally(Strings.DiaryPages, pagesFound + " / " + Backpack.Pages.Count, Mid, y, MidWide);
            y += 30;
            Tally(Strings.ChaptersDone, finished.Count.ToString(), Mid, y, MidWide);
            y += 30;
            Tally(Strings.Gathered.ToUpperInvariant(), CurrentRun.GatheredCount(RunState.Things).ToString(), Mid, y, MidWide);

            //--- Right: the log, the newest at the foot, Up reads back.
            const int LogLeft = 900;
            spriteBatch.Draw(pixel, new Rectangle(LogLeft - 26, BookTop + 10, 2, ClientBounds.Height - BookTop - 70), BookPaper * 0.2f);
            Heading(Strings.Log, LogLeft, BookTop + 14);
            DrawLogColumn(new Rectangle(LogLeft, BookTop + 52, ClientBounds.Width - LogLeft - 40, ClientBounds.Height - BookTop - 52 - 56));
        }

        /// <summary>A section's name, small and ochre.</summary>
        private void Heading(string text, int x, int y)
        {
            spriteBatch.DrawString(titleFont, text, new Vector2(x, y), BookOchre, 0.0f, Vector2.Zero, 0.55f, SpriteEffects.None, 0.0f);
        }

        /// <summary>A name and its number at the column's right edge.</summary>
        private void Tally(string name, string value, int x, int y, int wide)
        {
            spriteBatch.DrawString(titleFont, name, new Vector2(x, y), BookPaper * 0.8f, 0.0f, Vector2.Zero, 0.5f, SpriteEffects.None, 0.0f);
            float w = titleFont.MeasureString(value).X * 0.55f;
            spriteBatch.DrawString(titleFont, value, new Vector2(x + wide - w, y - 2), BookPaper, 0.0f, Vector2.Zero, 0.55f, SpriteEffects.None, 0.0f);
        }

        /// <summary>A picture fitted to a box of the row's height, then its name and a count; returns the next row's top.</summary>
        private int IconRow(Texture2D icon, string name, string count, int x, int y, int box)
        {
            int boxWide = box * 2;

            if (icon != null)
            {
                float fit = Math.Min(boxWide / (float)icon.Width, box / (float)icon.Height);
                spriteBatch.Draw(icon, new Vector2(x + ((boxWide - (icon.Width * fit)) / 2.0f), y + ((box - (icon.Height * fit)) / 2.0f)), null, Color.White, 0.0f, Vector2.Zero, fit, SpriteEffects.None, 0.0f);
            }

            float textY = y + ((box - scoreFont.LineSpacing) / 2.0f);
            spriteBatch.DrawString(scoreFont, name ?? string.Empty, new Vector2(x + boxWide + 14, textY), BookPaper);

            if (count != null)
            {
                spriteBatch.DrawString(titleFont, count, new Vector2(x + 310, textY - 2), BookPaper, 0.0f, Vector2.Zero, 0.55f, SpriteEffects.None, 0.0f);
            }

            return y + box + 6;
        }

        /// <summary>A weapon turning slowly about the upright, tilted blade up, its shadow on the ground under it; then its name. Returns the next row's top.</summary>
        private int WeaponRow(Texture2D icon, string name, int x, int y, float phase)
        {
            const int Box = 74, BoxWide = 128;

            if (icon != null)
            {
                float turn = (bookClock * WeaponTurn) + phase;
                float face = (float)Math.Cos(turn);
                float fit = WeaponLength / Math.Max(icon.Width, icon.Height);
                Vector2 centre = new Vector2(x + (BoxWide / 2.0f), y + (Box / 2.0f) - 4.0f + (2.0f * (float)Math.Sin(bookClock * 1.9f)));

                //--- Its shadow, as long as the blade is wide across the ground from here.
                if (DropShadow != null)
                {
                    int shadow = (int)Math.Max(10.0f, WeaponLength * Math.Abs((float)Math.Cos(WeaponTilt) * face));
                    spriteBatch.Draw(DropShadow, new Rectangle((int)centre.X - (shadow / 2), y + Box - 8, shadow, 10), Color.Black * 0.5f);
                }

                //--- Tilted in its own plane, then squashed across by the turn: seen edge on it thins, its back comes round mirrored and darker.
                Matrix spin = Matrix.CreateRotationZ(WeaponTilt) * Matrix.CreateScale(face, 1.0f, 1.0f) * Matrix.CreateTranslation(centre.X, centre.Y, 0.0f) * VirtualScreen.Frame;
                Color lit = Color.Lerp(new Color(150, 140, 128), Color.White, face > 0.0f ? 0.6f + (0.4f * face) : 0.35f * -face);
                spriteBatch.End();
                spriteBatch.Begin(rasterizerState: RasterizerState.CullNone, transformMatrix: spin);
                spriteBatch.Draw(icon, Vector2.Zero, null, lit, 0.0f, new Vector2(icon.Width, icon.Height) / 2.0f, fit, SpriteEffects.None, 0.0f);
                spriteBatch.End();
                spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);
            }

            spriteBatch.DrawString(scoreFont, name ?? string.Empty, new Vector2(x + BoxWide + 14, y + ((Box - scoreFont.LineSpacing) / 2.0f)), BookPaper);
            return y + Box + 4;
        }

        /// <summary>A filled disc, in rows of the pixel: the sun behind him.</summary>
        private void Disc(Vector2 centre, float radius, Color ink)
        {
            for (int dy = (int)-radius; dy <= radius; dy += 2)
            {
                int half = (int)Math.Sqrt((radius * radius) - (dy * dy));
                spriteBatch.Draw(pixel, new Rectangle((int)centre.X - half, (int)centre.Y + dy, half * 2, 2), ink);
            }
        }

        /// <summary>What was told on the road, under the place it was told in, wrapped to the area, the newest at the foot; logBack reads back.</summary>
        private void DrawLogColumn(Rectangle area)
        {
            const float Scale = 0.72f;
            var rows = new List<(string Text, bool Place)>();
            string place = null;

            foreach (LogEntry entry in CurrentRun.Log)
            {
                if (entry.Place != place)
                {
                    place = entry.Place;
                    rows.Add(((Strings.World(place) ?? string.Empty).ToUpperInvariant(), true));
                }

                foreach (string line in ChapterMap.Wrap(hintFont, Strings.World(entry.Text) ?? string.Empty, area.Width - 16, Scale))
                {
                    rows.Add((line, false));
                }
            }

            if (rows.Count == 0)
            {
                spriteBatch.DrawString(titleFont, Strings.LogEmpty, new Vector2(area.X, area.Y), BookPaper * 0.5f, 0.0f, Vector2.Zero, 0.5f, SpriteEffects.None, 0.0f);
                return;
            }

            int textRow = (int)(hintFont.LineSpacing * Scale) + 2, placeRow = textRow + 12;
            logBack = Math.Min(logBack, rows.Count - 1);
            int last = rows.Count - 1 - logBack, firstShown = last, height = 0;
            while (firstShown >= 0 && height + (rows[firstShown].Place ? placeRow : textRow) <= area.Height)
            {
                height += rows[firstShown].Place ? placeRow : textRow;
                firstShown--;
            }

            int y = area.Y;
            for (int i = firstShown + 1; i <= last; i++)
            {
                if (rows[i].Place)
                {
                    spriteBatch.DrawString(titleFont, rows[i].Text, new Vector2(area.X, y + 8), BookOchre, 0.0f, Vector2.Zero, 0.45f, SpriteEffects.None, 0.0f);
                    y += placeRow;
                }
                else
                {
                    spriteBatch.DrawString(hintFont, rows[i].Text, new Vector2(area.X + 16, y), BookPaper, 0.0f, Vector2.Zero, Scale, SpriteEffects.None, 0.0f);
                    y += textRow;
                }
            }
        }

        /// <summary>The jolongo: what he carries, icon, name and line, in two columns; the diary's count at the head.</summary>
        private void DrawInventoryLeaf()
        {
            int pagesFound = Backpack.Pages.Count(p => CurrentRun.Pages.Contains(p.Id));
            spriteBatch.DrawString(titleFont, Strings.DiaryPages + "  " + pagesFound + " / " + Backpack.Pages.Count, new Vector2(110, BookTop + 14), BookOchre, 0.0f, Vector2.Zero, 0.6f, SpriteEffects.None, 0.0f);

            List<ItemModel> carried = Backpack.Items.Where(i => CurrentRun.Has(i.Id)).ToList();

            if (carried.Count == 0)
            {
                spriteBatch.DrawString(titleFont, Strings.BackpackEmpty, new Vector2(110, BookTop + 70), BookPaper * 0.6f, 0.0f, Vector2.Zero, 0.7f, SpriteEffects.None, 0.0f);
                return;
            }

            const int RowHeight = 80, Top = BookTop + 64, ColumnWide = 600;
            int perColumn = Math.Max(1, (ClientBounds.Height - Top - 60) / RowHeight);

            for (int n = 0; n < carried.Count; n++)
            {
                ItemModel item = carried[n];
                int x = 90 + ((n / perColumn) * ColumnWide);
                int y = Top + ((n % perColumn) * RowHeight);
                HeldModel hand = Backpack.Hand(item.Hand ?? item.Id);
                Texture2D icon = ItemIcon(string.IsNullOrEmpty(item.Icon) ? hand?.Texture : item.Icon);

                spriteBatch.Draw(pixel, new Rectangle(x, y, 68, 68), BookPaper * 0.08f);
                if (icon != null)
                {
                    float fit = Math.Min(60.0f / icon.Width, 60.0f / icon.Height);
                    spriteBatch.Draw(icon, new Vector2(x + 34 - (icon.Width * fit / 2.0f), y + 34 - (icon.Height * fit / 2.0f)), null, Color.White, 0.0f, Vector2.Zero, fit, SpriteEffects.None, 0.0f);
                }

                string name = item.Spent ? Strings.World(item.Name) + "  ×" + CurrentRun.Count(item.Id) : Strings.World(item.Name);
                spriteBatch.DrawString(titleFont, name, new Vector2(x + 84, y + 4), BookPaper, 0.0f, Vector2.Zero, 0.62f, SpriteEffects.None, 0.0f);
                string line = Strings.World(item.Line) ?? string.Empty;
                float fitLine = Math.Min(1.0f, (ColumnWide - 110) / Math.Max(1.0f, scoreFont.MeasureString(line).X));
                spriteBatch.DrawString(scoreFont, line, new Vector2(x + 84, y + 38), BookPaper * 0.7f, 0.0f, Vector2.Zero, fitLine, SpriteEffects.None, 0.0f);
            }
        }
    }
}
