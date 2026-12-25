using System;
using System.Collections.Generic;
using System.Text;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Services.Presentation
{
    /// <summary>Who a line is from: his thought (Hint), Martí's own diary (Diary), the name of a thing taken (Item), the road told (Narration, the log only), or a word said aloud (Spoken).</summary>
    public enum Voice
    {
        Hint,
        Diary,
        Item,
        Narration,
        Spoken,
    }

    /// <summary>A line dressed by its voice so a diary line is never read as a hint: in play a thought cloud by his head (Draw Thought),
    /// in a scene or over a fade a band low on the screen (Draw).</summary>
    public static class Caption
    {
        public const float FadeIn = 0.6f;
        public const float FadeOut = 0.9f;

        private static readonly Color Paper = new Color(239, 231, 214);
        private static readonly Color DiaryInk = new Color(240, 224, 186);
        private static readonly Color DiaryBand = new Color(38, 27, 16);
        private static readonly Color Ochre = new Color(196, 146, 62);

        private static SpriteFont hintFont;
        private static SpriteFont diaryFont;
        private static Texture2D hintMark;
        private static Texture2D diaryMark;
        private static Texture2D disc;

        //--- The thought cloud: its ring, paper and writing, the diary's warmer, all muted so it never glares (Fabio, 2026-12-15); the widest a line runs before it wraps, in design units.
        private static readonly Color CloudInk = new Color(78, 70, 60);
        private static readonly Color CloudWriting = new Color(30, 25, 20);
        private static readonly Color CloudPaper = new Color(200, 194, 182);
        private static readonly Color DiaryCloud = new Color(208, 196, 170);
        private static readonly Color DiaryPaper = new Color(222, 210, 184);
        private static readonly Color DiaryWriting = new Color(52, 34, 18);
        private const float CloudWidest = 300.0f, CloudPad = 16.0f, CloudOutline = 2.5f, CloudLift = 46.0f;

        //--- Seconds the dots take to come out of his head before the cloud swells, and the cloud to swell or shrink.
        private const float DotsSeconds = 0.3f, SwellSeconds = 0.35f;

        /// <summary>Loads the fonts and the marks once; a voice whose part is missing falls back to the hint's font and no mark.</summary>
        public static void Load(ContentManager content)
        {
            hintFont ??= TryLoad<SpriteFont>(content, @"fonts\Hint") ?? content.Load<SpriteFont>(@"fonts\Score");
            diaryFont ??= TryLoad<SpriteFont>(content, @"fonts\Diary");
            hintMark ??= TryLoad<Texture2D>(content, @"Images\BP697HINTMARK");
            diaryMark ??= TryLoad<Texture2D>(content, @"Images\BP696DIARYMARK");
        }

        private static T TryLoad<T>(ContentManager content, string name) where T : class
        {
            try
            {
                return content.Load<T>(name);
            }
            catch (ContentLoadException e)
            {
                Game2x4.Trace?.WriteLine("    caption: no " + name + ": " + e.Message);
                return null;
            }
        }

        /// <summary>Reads a voice as written in the JSON; anything else, or nothing, is a hint.</summary>
        public static Voice Parse(string voice)
        {
            return Enum.TryParse(voice, true, out Voice v) ? v : Voice.Hint;
        }

        /// <summary>How visible a caption is at elapsed seconds into a showing of the given length.</summary>
        public static float Alpha(float elapsed, float seconds)
        {
            if (elapsed < 0.0f || elapsed >= seconds)
            {
                return 0.0f;
            }

            float rise = elapsed < FadeIn ? elapsed / FadeIn : 1.0f;
            float fall = seconds - elapsed < FadeOut ? (seconds - elapsed) / FadeOut : 1.0f;
            return MathHelper.Clamp(System.Math.Min(rise, fall), 0.0f, 1.0f);
        }

        /// <summary>A soft-edged white disc, made once, for the cloud's lobes and the dots.</summary>
        private static Texture2D Disc(GraphicsDevice device)
        {
            if (disc != null)
            {
                return disc;
            }

            const int Size = 128;
            var data = new Color[Size * Size];
            float r = (Size / 2.0f) - 1.0f;

            for (int y = 0; y < Size; y++)
            {
                for (int x = 0; x < Size; x++)
                {
                    float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(Size / 2.0f, Size / 2.0f));
                    float a = MathHelper.Clamp(r - d + 0.5f, 0.0f, 1.0f);
                    data[(y * Size) + x] = Color.White * a;
                }
            }

            disc = new Texture2D(device, Size, Size);
            disc.SetData(data);
            return disc;
        }

        private static void Dot(SpriteBatch batch, Vector2 at, float radius, Color color)
        {
            if (radius <= 0.2f)
            {
                return;
            }

            batch.Draw(disc, at, null, color, 0.0f, new Vector2(disc.Width / 2.0f, disc.Height / 2.0f), radius * 2.0f / disc.Width, SpriteEffects.None, 0.0f);
        }

        /// <summary>The words broken into lines no wider than `widest`.</summary>
        private static List<string> Wrap(SpriteFont font, string text, float scale, float widest)
        {
            var lines = new List<string>();
            var line = new StringBuilder();

            foreach (string word in text.Split(' ', StringSplitOptions.RemoveEmptyEntries))
            {
                string tried = line.Length == 0 ? word : line + " " + word;

                if (line.Length > 0 && font.MeasureString(tried).X * scale > widest)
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

        private static float BackOut(float t)
        {
            t = MathHelper.Clamp(t, 0.0f, 1.0f) - 1.0f;
            return 1.0f + (t * t * ((2.2f * t) + 1.2f));
        }

        /// <summary>
        /// The line as his thought (Fabio, 2026-12-10: the band "in the middle of the game" hid the play; "a floating cloud next to the
        /// player head, like if he was reasoning or figuring out and remembering himself"): dots rise out of his head, a cloud of pen-ringed
        /// lobes swells beside them with the words in it, and shrinks back the same way. `head` is the top of his head in design units;
        /// it sits over him on the side with more room, kept in the view. Drawn into an untransformed batch.
        /// </summary>
        public static void DrawThought(SpriteBatch batch, Texture2D pixel, Rectangle view, Vector2 head, string text, float elapsed, float seconds, Voice voice)
        {
            if (elapsed < 0.0f || elapsed >= seconds || string.IsNullOrWhiteSpace(text) || hintFont == null)
            {
                return;
            }

            Disc(batch.GraphicsDevice);
            bool diary = voice == Voice.Diary;
            SpriteFont font = diary && diaryFont != null ? diaryFont : hintFont;
            bool spoken = voice == Voice.Spoken;
            float scale = font == diaryFont ? 0.95f : spoken ? 1.2f : 0.9f;
            Color paper = diary ? DiaryCloud : spoken ? Paper : CloudPaper;
            Color writing = diary ? DiaryWriting : CloudWriting;

            //--- In: the dots one by one, then the cloud swells; out: the cloud shrinks, then the dots go.
            float left = seconds - elapsed;
            float dots = Math.Min(elapsed / DotsSeconds, left / DotsSeconds);
            float swell = Math.Min(BackOut((elapsed - (DotsSeconds * 0.6f)) / SwellSeconds), MathHelper.Clamp((left - (DotsSeconds * 0.4f)) / SwellSeconds, 0.0f, 1.0f));
            swell = Math.Max(0.0f, swell);

            List<string> lines = Wrap(font, text, scale, CloudWidest);
            if (lines.Count > 1)
            {
                //--- Even lines, never a word left alone on the last.
                float even = (font.MeasureString(text).X * scale / lines.Count) + 24.0f;
                List<string> evened = Wrap(font, text, scale, even);
                lines = evened.Count == lines.Count ? evened : lines;
            }
            float lineHeight = font.LineSpacing * scale;
            float textW = 0.0f;
            foreach (string l in lines)
            {
                textW = Math.Max(textW, font.MeasureString(l).X * scale);
            }

            float textH = lineHeight * lines.Count;
            float halfW = (textW / 2.0f) + (CloudPad * 0.4f), halfH = (textH / 2.0f) + (CloudPad * 0.2f);
            float lobe = MathHelper.Clamp(halfH * 0.8f, 17.0f, 26.0f);

            //--- Over him, toward the middle of the view, its foot CloudLift over his head; kept inside the view with its lobes.
            int side = head.X < view.Width * 0.55f ? 1 : -1;
            var centre = new Vector2(head.X + (side * (halfW * 0.55f + 20.0f)), head.Y - CloudLift - halfH - lobe * 0.6f);
            float marginX = halfW + lobe + 8.0f, marginY = halfH + lobe + 8.0f;
            centre.X = MathHelper.Clamp(centre.X, view.Left + marginX, view.Right - marginX);
            centre.Y = MathHelper.Clamp(centre.Y, view.Top + marginY, view.Bottom - marginY);

            //--- The dots from his head toward the cloud's foot, small to large.
            Vector2 from = head + new Vector2(side * 6.0f, -8.0f);
            Vector2 to = new Vector2(MathHelper.Lerp(centre.X, head.X, 0.45f), centre.Y + halfH + (lobe * 0.5f));
            float[] radii = { 3.5f, 5.5f, 8.0f };
            if (spoken)
            {
                //--- Said aloud, not thought: one tail tapering to his mouth instead of the dots.
                Vector2 mouth = head + new Vector2(side * 14.0f, 16.0f);
                const int steps = 26;
                for (int pass = 0; pass < 2; pass++)
                {
                    for (int i = 0; i <= steps * MathHelper.Clamp(swell, 0.0f, 1.0f); i++)
                    {
                        float t = i / (float)steps;
                        Dot(batch, Vector2.Lerp(mouth, to, t), (1.0f + (8.0f * t)) + (pass == 0 ? CloudOutline : 0.0f), pass == 0 ? CloudInk : paper);
                    }
                }
            }

            for (int i = 0; i < radii.Length && !spoken; i++)
            {
                float show = MathHelper.Clamp((dots * radii.Length) - i, 0.0f, 1.0f);
                Vector2 at = Vector2.Lerp(from, to, (i + 1) / (radii.Length + 0.6f));
                Dot(batch, at, (radii[i] + CloudOutline) * show, CloudInk);
                Dot(batch, at, radii[i] * show, paper);
            }

            if (swell <= 0.01f)
            {
                return;
            }

            //--- A block about the words, lobes along its top and foot and one at each end; ink first a little larger, then the paper.
            var lobes = new List<Vector3>();
            int across = Math.Max(2, (int)Math.Ceiling(halfW * 2.0f / (lobe * 1.3f)));
            for (int edge = -1; edge <= 1; edge += 2)
            {
                float shift = edge > 0 ? 0.5f : 0.0f;
                for (int i = 0; i <= across; i++)
                {
                    float t = Math.Min(1.0f, (i + shift) / across);
                    float wobble = 0.85f + (0.25f * (float)Math.Abs(Math.Sin((i * 2.3) + edge)));
                    lobes.Add(new Vector3(centre.X - halfW + (2.0f * halfW * t), centre.Y + (edge * halfH), lobe * wobble));
                }

                lobes.Add(new Vector3(centre.X + (edge * halfW), centre.Y, Math.Max(lobe, halfH) * 1.05f));
            }

            for (int pass = 0; pass < 2; pass++)
            {
                float grow = pass == 0 ? CloudOutline : 0.0f;
                Color c = pass == 0 ? CloudInk : paper;
                foreach (Vector3 l in lobes)
                {
                    Vector2 at = centre + ((new Vector2(l.X, l.Y) - centre) * swell);
                    Dot(batch, at, (l.Z + grow) * swell, c);
                }

                //--- The middle, filled; its edges lie under the lobes.
                if (pass == 1)
                {
                    batch.Draw(pixel, new Rectangle((int)(centre.X - (halfW * swell)), (int)(centre.Y - (halfH * swell)), (int)(2 * halfW * swell) + 1,
                        (int)(2 * halfH * swell) + 1), c);
                }
            }

            float ink = MathHelper.Clamp((swell - 0.6f) / 0.4f, 0.0f, 1.0f);
            if (ink <= 0.0f)
            {
                return;
            }

            float y = centre.Y - (textH / 2.0f);
            foreach (string l in lines)
            {
                float w = font.MeasureString(l).X * scale;
                batch.DrawString(font, l, new Vector2((int)(centre.X - (w / 2.0f)), (int)y), writing * ink, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                y += lineHeight;
            }
        }

        /// <summary>Seconds a diary line wants for its reading, by its length, before the three it stays after.</summary>
        public static float ReadSeconds(string text)
        {
            return MathHelper.Clamp((text?.Length ?? 0) / 30.0f, 0.8f, 3.2f);
        }

        /// <summary>
        /// The diary as a subtitle (Fabio's pick 2026-12-14, option 3 of four): a strip of his paper low in the view just round the words,
        /// a pen rule along its top and foot, Martí's hand shown whole at once (Fabio, 2026-12-15: no typing), the whole fading in and out.
        /// </summary>
        public static void DrawSubtitle(SpriteBatch batch, Texture2D pixel, Rectangle view, string text, float elapsed, float seconds)
        {
            SpriteFont font = diaryFont ?? hintFont;
            if (font == null || string.IsNullOrWhiteSpace(text) || elapsed >= seconds)
            {
                return;
            }

            float u = view.Height / 768.0f;
            float scale = 1.15f * u;
            List<string> lines = Wrap(font, text, scale, 0.62f * view.Width);
            if (lines.Count > 1)
            {
                //--- Even lines, never a word left alone on the last.
                float even = (font.MeasureString(text).X * scale / lines.Count) + (30.0f * u);
                List<string> evened = Wrap(font, text, scale, even);
                lines = evened.Count == lines.Count ? evened : lines;
            }

            float textW = 0.0f;
            foreach (string l in lines)
            {
                textW = Math.Max(textW, font.MeasureString(l).X * scale);
            }

            float alpha = Alpha(elapsed, seconds);
            float lineHeight = font.LineSpacing * scale;
            float textH = lineHeight * lines.Count;
            float top = view.Bottom - (34.0f * u) - textH;

            float padX = 26.0f * u, padY = 10.0f * u;
            var strip = new Rectangle((int)(view.Center.X - (textW / 2.0f) - padX), (int)(top - padY), (int)(textW + (2 * padX)), (int)(textH + (2 * padY)));
            int rule = (int)Math.Max(1, 1.5f * u);
            batch.Draw(pixel, strip, DiaryPaper * (alpha * 0.86f));
            batch.Draw(pixel, new Rectangle(strip.Left, strip.Top, strip.Width, rule), DiaryWriting * (alpha * 0.8f));
            batch.Draw(pixel, new Rectangle(strip.Left, strip.Bottom - rule, strip.Width, rule), DiaryWriting * (alpha * 0.8f));

            float y = top;
            foreach (string l in lines)
            {
                float x = view.Center.X - (font.MeasureString(l).X * scale / 2.0f);
                batch.DrawString(font, l, new Vector2((int)x, (int)y), DiaryWriting * alpha, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                y += lineHeight;
            }
        }

        /// <summary>Draws into an untransformed batch, centred, its mark before it: the diary on a warm band ruled in ochre, in its own hand.</summary>
        public static void Draw(SpriteBatch spriteBatch, Texture2D pixel, Rectangle view, string text, float alpha, Voice voice)
        {
            if (alpha <= 0.0f || string.IsNullOrWhiteSpace(text) || hintFont == null)
            {
                return;
            }

            bool diary = voice == Voice.Diary;
            SpriteFont font = diary && diaryFont != null ? diaryFont : hintFont;
            float scale = 1.0f;
            Texture2D mark = voice == Voice.Diary ? diaryMark : voice == Voice.Hint ? hintMark : null;

            Vector2 size = font.MeasureString(text) * scale;
            float y = view.Height * 0.82f;
            int band = (int)(Math.Max(size.Y, 26.0f) * 2.0f);
            int top = (int)(y - (band / 2.0f));
            int markSize = mark == null ? 0 : (int)(band * 0.78f);
            int gap = mark == null ? 0 : 14;
            float left = (view.Width - size.X - markSize - gap) / 2.0f;

            spriteBatch.Draw(pixel, new Rectangle(0, top, view.Width, band), (diary ? DiaryBand : Color.Black) * (alpha * 0.76f));

            if (diary)
            {
                spriteBatch.Draw(pixel, new Rectangle(0, top, view.Width, 2), Ochre * alpha);
                spriteBatch.Draw(pixel, new Rectangle(0, top + band - 2, view.Width, 2), Ochre * alpha);
            }

            if (mark != null)
            {
                spriteBatch.Draw(mark, new Rectangle((int)left, (int)(y - (markSize / 2.0f)), markSize, markSize), Color.White * alpha);
            }

            spriteBatch.DrawString(font, text, new Vector2((int)(left + markSize + gap), (int)(y - (size.Y / 2.0f))),
                (diary ? DiaryInk : Paper) * alpha, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
        }
    }
}
