using System;
using System.Text;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Creatures;

namespace PMGuanabo2x4
{
    /// <summary>What stands where in a --shot, written beside it for tools/playtest/moves.py.</summary>
    public partial class Level
    {
        /// <summary>One line a body: its Id, a tab, and its rectangle in the world. Him first, then the creatures, then whatever moves, opens or is pushed.</summary>
        public string ShotBodies
        {
            get
            {
                StringBuilder text = new StringBuilder();
                Add(text, "him", Player.CollisionRectangle);
                foreach (Creature c in creatures)
                {
                    if (c.Present)
                    {
                        Add(text, c.Id, c.Body.IsEmpty ? c.Bounds : c.Body);
                    }
                }

                foreach (StillObject o in StillObjects)
                {
                    if (o.GetType() != typeof(StillObject) && !string.IsNullOrEmpty(o.Id))
                    {
                        Add(text, o.Id, o.CollisionRectangle);
                    }
                }

                return text.ToString();
            }
        }

        private static void Add(StringBuilder text, string id, Rectangle r)
        {
            text.Append(FormattableString.Invariant($"{id}\t{r.X} {r.Y} {r.Width} {r.Height}\n"));
        }
    }
}
