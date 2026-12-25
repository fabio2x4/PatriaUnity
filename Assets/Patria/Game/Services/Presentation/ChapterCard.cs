using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Services.Presentation
{
    /// <summary>The place, the date and one line, held over the opening of a chapter and then gone.</summary>
    public sealed class ChapterCard
    {
        private const float FadeIn = 0.6f;
        private const float FadeOut = 0.9f;

        private readonly string date;
        private readonly string place;
        private readonly string epigraph;
        private readonly Color ink;
        private readonly float duration;

        private float elapsed;

        public ChapterCard(ChapterModel chapter, string fallbackPlace)
        {
            place = string.IsNullOrWhiteSpace(chapter?.Place) ? fallbackPlace : chapter.Place;
            date = chapter?.Date;
            epigraph = chapter?.Epigraph;
            duration = chapter == null ? 0.0f : chapter.CardSeconds;
            ink = InkColor(chapter?.SignatureInk);
        }

        public bool Done
        {
            get { return elapsed >= duration; }
        }

        public void Update(float seconds)
        {
            if (!Done)
            {
                elapsed += seconds;
            }
        }

        /// <summary>Draws into an untransformed batch, so the card ignores the camera.</summary>
        public void Draw(SpriteBatch spriteBatch, SpriteFont titleFont, SpriteFont bodyFont, Texture2D pixel, Viewport viewport)
        {
            if (Done || string.IsNullOrWhiteSpace(this.place))
            {
                return;
            }

            float alpha = Alpha();
            if (alpha <= 0.0f)
            {
                return;
            }

            //--- Read each frame, so the card follows a change of language.
            string place = Strings.World(this.place);
            string date = Strings.World(this.date);
            string epigraph = Strings.World(this.epigraph);

            Vector2 placeSize = titleFont.MeasureString(place);
            float centreX = viewport.Width * 0.5f;
            float y = viewport.Height * 0.36f;

            //--- A plate behind the type, so the card reads over any background.
            int bandHeight = (int)(placeSize.Y * 2.6f);
            spriteBatch.Draw(pixel, new Rectangle(0, (int)(y - placeSize.Y * 0.75f), viewport.Width, bandHeight), new Color(0, 0, 0, (int)(190 * alpha)));

            if (!string.IsNullOrWhiteSpace(date))
            {
                Vector2 dateSize = bodyFont.MeasureString(date);
                spriteBatch.DrawString(bodyFont, date, new Vector2(centreX - dateSize.X * 0.5f, y - dateSize.Y - 4.0f), ink * alpha);
            }

            spriteBatch.DrawString(titleFont, place, new Vector2(centreX - placeSize.X * 0.5f, y), Color.White * alpha);

            if (!string.IsNullOrWhiteSpace(epigraph))
            {
                Vector2 lineSize = bodyFont.MeasureString(epigraph);
                spriteBatch.DrawString(bodyFont, epigraph, new Vector2(centreX - lineSize.X * 0.5f, y + placeSize.Y + 6.0f), Color.White * (alpha * 0.8f));
            }
        }

        private float Alpha()
        {
            if (elapsed < FadeIn)
            {
                return elapsed / FadeIn;
            }

            float remaining = duration - elapsed;
            return remaining < FadeOut ? MathHelper.Clamp(remaining / FadeOut, 0.0f, 1.0f) : 1.0f;
        }

        /// <summary>Maps a silkscreen ink name to its colour; anything unknown stays paper.</summary>
        private static Color InkColor(string name)
        {
            switch (name?.ToLowerInvariant())
            {
                case "rojo":     return new Color(179, 47, 38);
                case "turquesa": return new Color(22, 112, 106);
                case "ocre":     return new Color(184, 129, 28);
                case "negro":    return new Color(20, 17, 14);
                default:         return new Color(239, 231, 214);
            }
        }
    }
}
