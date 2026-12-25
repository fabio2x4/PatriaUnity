using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Creatures;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Triggers;

namespace PMGuanabo2x4
{
    /// <summary>Stones he throws: an arc, a knock where they land that the creatures hear, and a stone lying there to take again.</summary>
    public partial class Level : IHeldThings
    {
        private sealed class Stone
        {
            public Vector2 At;
            public Vector2 Velocity;
            public bool Resting;
            public bool Heard;
            public float Turn;

            /// <summary>The creature it has already struck, which it then falls past rather than striking again every frame.</summary>
            public Creature Hit;

            /// <summary>What it is, by HeldModel Id: null for a stone.</summary>
            public string Kind;

            /// <summary>Seconds it still burns, or below zero for something that does not.</summary>
            public float Burns = -1.0f;

            public Texture2D Art;
            public Color Tint = Color.White;
        }

        private readonly List<Stone> stones = new List<Stone>();
        private readonly List<StillObject> stoneCandidates = new List<StillObject>();

        private const float StoneGravity = 1500.0f;

        /// <summary>How far the knock of a stone landing carries.</summary>
        public const float NoiseRadius = 600.0f;

        /// <summary>Stones left lying in a chapter before the oldest is cleared.</summary>
        private const int MostStones = 12;

        /// <summary>The pebble he carries and throws, drawn in his hand and in flight.</summary>
        public Texture2D Pebble { get; private set; }

        private static Rectangle StoneBox(Stone stone, Vector2 at)
        {
            return new Rectangle((int)at.X, (int)at.Y, stone.Art.Width, stone.Art.Height);
        }

        private static Rectangle StoneBox(Stone stone)
        {
            return StoneBox(stone, stone.At);
        }

        /// <summary>A stone leaves his hand at that point with that speed.</summary>
        public void ThrowStone(Vector2 from, Vector2 velocity, string kind = null, float burns = -1.0f)
        {
            Stone thrown = Made(kind, burns);
            if (stones.Count >= MostStones)
            {
                int oldest = stones.FindIndex(s => s.Resting);
                stones.RemoveAt(oldest < 0 ? 0 : oldest);
            }

            HeldModel model = Backpack.Hand(kind);
            thrown.At = from - new Vector2(thrown.Art.Width / 2.0f, thrown.Art.Height / 2.0f);
            thrown.Velocity = velocity * (model != null && model.Throw > 0.0f ? model.Throw : 1.0f);
            stones.Add(thrown);

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + (kind ?? "stone") + " thrown from " + (int)from.X + "," + (int)from.Y + " at " + (int)velocity.X + "," + (int)velocity.Y);
            }
        }

        private void UpdateStones(GameTime gameTime)
        {
            float elapsed = Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds);

            for (int i = stones.Count - 1; i >= 0; i--)
            {
                Stone stone = stones[i];

                if (Burn(stone, elapsed))
                {
                    stones.RemoveAt(i);
                    continue;
                }

                if (stone.Resting)
                {
                    continue;
                }

                Fly(stone, elapsed);

                if (stone.At.Y > WorldBottom + 400.0f)
                {
                    stones.RemoveAt(i);
                }
            }
        }

        /// <summary>One step of flight: walls turn it back, a creature in the way is struck, the ground or a top stops it.</summary>
        private void Fly(Stone stone, float elapsed)
        {
            stone.Velocity.Y += StoneGravity * elapsed;
            stone.Turn += stone.Velocity.X * elapsed * 0.05f;

            Rectangle before = StoneBox(stone);
            Vector2 next = stone.At + (stone.Velocity * elapsed);
            Rectangle after = StoneBox(stone, next);

            for (int c = 0; c < creatures.Count; c++)
            {
                if (creatures[c] != stone.Hit && creatures[c].Present && creatures[c].Body.Intersects(after) && creatures[c].Struck(next))
                {
                    stone.Hit = creatures[c];
                    Trace((stone.Kind ?? "stone") + " struck " + creatures[c].Id + " at " + (int)next.X);
                    Knock(stone, next);
                    stone.Velocity = new Vector2(-stone.Velocity.X * 0.25f, Math.Min(0.0f, stone.Velocity.Y));
                    stone.At = new Vector2(before.X, before.Y);
                    return;
                }
            }

            Rectangle swept = Rectangle.Union(before, after);
            QuerySolids(swept, stoneCandidates);
            float floor = float.MaxValue;

            for (int k = 0; k < stoneCandidates.Count; k++)
            {
                StillObject solid = stoneCandidates[k];

                //--- A ledge he stands on is a beam or a branch, too narrow to catch a stone.
                if (!solid.IsSolid || solid.OneWay || solid is ISurfaced || !solid.CollisionRectangle.Intersects(after))
                {
                    continue;
                }

                Rectangle box = solid.CollisionRectangle;

                if (before.Bottom <= box.Top && stone.Velocity.Y >= 0.0f)
                {
                    floor = Math.Min(floor, box.Top);
                }
                else if (before.Top >= box.Bottom && stone.Velocity.Y < 0.0f)
                {
                    next.Y = box.Bottom;
                    stone.Velocity.Y = 0.0f;
                }
                else
                {
                    next.X = stone.At.X;
                    stone.Velocity.X *= -0.35f;
                    Knock(stone, next);
                }
            }

            float ground = FloorBelow(next.X + (stone.Art.Width / 2.0f), stone.At.Y);
            floor = Math.Min(floor, ground);

            if (stone.Velocity.Y >= 0.0f && next.Y + stone.Art.Height >= floor)
            {
                next.Y = floor - stone.Art.Height;
                Knock(stone, next);

                if (stone.Velocity.Y > 260.0f)
                {
                    stone.Velocity = new Vector2(stone.Velocity.X * 0.45f, -stone.Velocity.Y * 0.3f);
                }
                else
                {
                    stone.Velocity = Vector2.Zero;
                    stone.Resting = true;
                    Trace("stone lies at " + (int)next.X + "," + (int)next.Y);
                }
            }

            stone.At = next;
        }

        /// <summary>The first knock is heard; the bounces after it are the same stone.</summary>
        private void Knock(Stone stone, Vector2 at)
        {
            if (stone.Heard)
            {
                return;
            }

            stone.Heard = true;

            //--- Leaves and a hacho land without a knock; a stone and an orange are heard.
            if (!Knocks(stone))
            {
                return;
            }

            Game2x4.PlayCue("smw_thud");
            Noise(at + new Vector2(stone.Art.Width / 2.0f, stone.Art.Height), NoiseRadius);
        }

        /// <summary>A sound at that point: every creature within the radius hears it, each in its own way.</summary>
        public void Noise(Vector2 at, float radius)
        {
            Trace("noise at " + (int)at.X + "," + (int)at.Y);

            for (int i = 0; i < creatures.Count; i++)
            {
                if (creatures[i].Present && Math.Abs(creatures[i].Root.X - at.X) <= Math.Max(radius, creatures[i].Hearing))
                {
                    creatures[i].Hear(at);
                }
            }
        }

        /// <summary>True when there is a stone within his reach: one lying where it landed, or a heap.</summary>
        public bool StoneAt(Rectangle reach)
        {
            return FindStone(reach, out _, out _);
        }

        /// <summary>Takes the thing within his reach: one lying where it landed first, else a stone from a heap; says what it was. False if there is none.</summary>
        public bool TakeStoneAt(Rectangle reach, out string kind, out float burns)
        {
            kind = null;
            burns = -1.0f;

            if (!FindStone(reach, out int lying, out PickupObject heap))
            {
                return false;
            }

            if (lying >= 0)
            {
                kind = stones[lying].Kind;
                burns = stones[lying].Burns;
                stones.RemoveAt(lying);
            }
            else
            {
                heap.GiveStone();
                Gathered(RunState.Stones);
            }

            return true;
        }

        private bool FindStone(Rectangle reach, out int lying, out PickupObject heap)
        {
            heap = null;

            for (lying = 0; lying < stones.Count; lying++)
            {
                if (stones[lying].Resting && StoneBox(stones[lying]).Intersects(reach))
                {
                    return true;
                }
            }

            lying = -1;

            for (int i = 0; i < StillObjects.Count; i++)
            {
                if (StillObjects[i] is PickupObject pickup && pickup.IsStone && pickup.CollisionRectangle.Intersects(reach))
                {
                    heap = pickup;
                    return true;
                }
            }

            return false;
        }

        /// <summary>True when a thrown stone or anything else that knocks, flying or lying, is inside that rectangle.</summary>
        public bool StoneInside(Rectangle area)
        {
            for (int i = 0; i < stones.Count; i++)
            {
                if (Knocks(stones[i]) && StoneBox(stones[i]).Intersects(area))
                {
                    return true;
                }
            }

            return false;
        }

        private void DrawStones(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < stones.Count; i++)
            {
                Stone stone = stones[i];
                Vector2 middle = new Vector2(stone.Art.Width / 2.0f, stone.Art.Height / 2.0f);
                spriteBatch.Draw(stone.Art, stone.At + middle, null, stone.Tint, stone.Resting ? 0.0f : stone.Turn, middle, 1.0f, SpriteEffects.None, Depths.Link(0.048f, i));
            }
        }

        private readonly Dictionary<string, Texture2D> heldArt = new Dictionary<string, Texture2D>(StringComparer.OrdinalIgnoreCase);

        /// <summary>A thing of that kind to throw or to lay down: its picture, its tint, and how long it still burns.</summary>
        private Stone Made(string kind, float burns)
        {
            HeldModel model = Backpack.Hand(kind);
            return new Stone { Kind = kind, Burns = model != null && model.Burns > 0.0f ? burns : -1.0f, Art = HeldTexture(kind), Tint = HeldTint(kind) };
        }

        /// <summary>The picture of a thing he holds: its own, else the pebble standing in for it.</summary>
        public Texture2D HeldTexture(string kind)
        {
            HeldModel model = Backpack.Hand(kind);

            if (model == null || string.IsNullOrWhiteSpace(model.Texture))
            {
                return Pebble;
            }

            if (!heldArt.TryGetValue(model.Texture, out Texture2D art))
            {
                art = HasAsset(@"Images\" + model.Texture) ? Content.Load<Texture2D>(@"Images\" + model.Texture) : null;
                heldArt[model.Texture] = art;
            }

            return art ?? Pebble;
        }

        /// <summary>White over a picture of its own; its Tint over the pebble that stands in while it has none.</summary>
        public Color HeldTint(string kind)
        {
            HeldModel model = Backpack.Hand(kind);
            return model == null || string.IsNullOrWhiteSpace(model.Tint) || HeldTexture(kind) != Pebble ? Color.White : ParseHaze(model.Tint);
        }

        private static bool Knocks(Stone stone)
        {
            return stone.Kind == null || Backpack.Hand(stone.Kind)?.Knocks == true;
        }

        /// <summary>Burns a burning thing down; true once it is out, burnt to ash or put out by water.</summary>
        private bool Burn(Stone stone, float elapsed)
        {
            if (stone.Burns < 0.0f)
            {
                return false;
            }

            stone.Burns -= elapsed;

            if (stone.Burns <= 0.0f)
            {
                Trace((stone.Kind ?? "stone") + " burned out at " + (int)stone.At.X);
                return true;
            }

            if (WaterAt(StoneBox(stone)) != null)
            {
                Trace((stone.Kind ?? "stone") + " put out by the water at " + (int)stone.At.X);
                return true;
            }

            return false;
        }

        /// <summary>A thing laid at that point, its foot on it, still burning for as long as it had left: what was in his hand when something else was put there.</summary>
        public void LayDown(string kind, float burns, Vector2 foot)
        {
            Stone laid = Made(kind, burns);
            laid.At = new Vector2(foot.X - (laid.Art.Width / 2.0f), foot.Y - laid.Art.Height);
            laid.Resting = true;
            laid.Heard = true;
            stones.Add(laid);
            Trace((kind ?? "stone") + " laid down at " + (int)foot.X + "," + (int)foot.Y);
        }

        public bool PlayerHolds(string kind)
        {
            return Player != null && string.Equals(Player.Held, kind, StringComparison.OrdinalIgnoreCase);
        }

        /// <summary>True when one of that kind lies in the area; a burning one only while it burns.</summary>
        public bool LyingIn(string kind, Rectangle area)
        {
            return Lying(kind, area) >= 0;
        }

        public void Take(string kind, Rectangle area)
        {
            if (PlayerHolds(kind))
            {
                Player.EmptyHand();
                Trace(kind + " taken out of his hand");
                return;
            }

            int i = Lying(kind, area);

            if (i >= 0)
            {
                stones.RemoveAt(i);
                Trace(kind + " taken where it lay");
            }
        }

        private int Lying(string kind, Rectangle area)
        {
            for (int i = 0; i < stones.Count; i++)
            {
                if (stones[i].Resting && string.Equals(stones[i].Kind, kind, StringComparison.OrdinalIgnoreCase) && StoneBox(stones[i]).Intersects(area))
                {
                    return i;
                }
            }

            return -1;
        }

        /// <summary>The nearest one of that kind lying within reach of x, its foot; false when there is none: an orange the pig goes for.</summary>
        public bool LyingNear(string kind, float x, float reach, out Vector2 foot)
        {
            foot = Vector2.Zero;
            float best = reach;
            bool any = false;

            for (int i = 0; i < stones.Count; i++)
            {
                Rectangle box = StoneBox(stones[i]);

                if (stones[i].Resting && string.Equals(stones[i].Kind, kind, StringComparison.OrdinalIgnoreCase) && Math.Abs(box.Center.X - x) <= best)
                {
                    best = Math.Abs(box.Center.X - x);
                    foot = new Vector2(box.Center.X, box.Bottom);
                    any = true;
                }
            }

            return any;
        }

        /// <summary>The one of that kind lying nearest that point is gone: eaten.</summary>
        public bool Eat(string kind, Vector2 at, float reach)
        {
            int best = -1;
            float nearest = reach;

            for (int i = 0; i < stones.Count; i++)
            {
                Rectangle box = StoneBox(stones[i]);
                float d = Vector2.Distance(new Vector2(box.Center.X, box.Bottom), at);

                if (stones[i].Resting && string.Equals(stones[i].Kind, kind, StringComparison.OrdinalIgnoreCase) && d <= nearest)
                {
                    nearest = d;
                    best = i;
                }
            }

            if (best < 0)
            {
                return false;
            }

            stones.RemoveAt(best);
            return true;
        }

        /// <summary>The light of every burning thing, in his hand or lying: a hacho in the dark.</summary>
        private void AddHeldGlows()
        {
            for (int i = 0; i < stones.Count; i++)
            {
                HeldModel model = Backpack.Hand(stones[i].Kind);

                if (model != null && model.Glow > 0.0f && stones[i].Burns > 0.0f)
                {
                    Rectangle box = StoneBox(stones[i]);
                    AddGlow(new Vector2(box.Center.X, box.Top), model.Glow, Flicker(0.9f, i));
                }
            }

            HeldModel held = Backpack.Hand(Player?.Held);

            if (held != null && held.Glow > 0.0f && Player.HeldBurns > 0.0f)
            {
                AddGlow(Player.HeldHead(out _), held.Glow, Flicker(0.95f, 99));
            }
        }

        /// <summary>A flame's light, never quite still.</summary>
        private float Flicker(float strength, int seed)
        {
            float t = (float)((Environment.TickCount & int.MaxValue) % 100000) / 1000.0f;
            return strength * (0.9f + (0.06f * (float)Math.Sin((t * 9.0f) + seed)) + (0.04f * (float)Math.Sin((t * 23.0f) + (seed * 3))));
        }

        private static void Trace(string text)
        {
            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + text);
            }
        }
    }
}
