using Microsoft.Xna.Framework;

namespace PMGuanabo2x4
{
    /// <summary>What the player's and the leaders' sheets are drawn multiplied by, so the men share one light (Fabio, 2026-12-15).</summary>
    public static class Inks
    {
        /// <summary>The player, on foot, his held-arm overlay and on horseback: his ocre (look D1; Martí's sheet is lifted in marti.py).</summary>
        public static readonly Color Player = Color.BurlyWood;

        /// <summary>Look D2, kept to try: the player's ocre scaled to full light, the same hue a little brighter. Put it in Player to use it.</summary>
        public static readonly Color PlayerLighter = new Color(255, 211, 155);

        /// <summary>Leaders on foot and riding: Gómez's own light with a little of the player's warmth.</summary>
        public static readonly Color Leader = new Color(255, 230, 200);
    }
}
