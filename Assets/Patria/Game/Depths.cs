using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;

namespace PMGuanabo2x4
{
    /// <summary>
    /// The one rule for the world batch: no two things share a depth.
    ///
    /// The world is drawn in one SpriteSortMode.BackToFront batch, and that sort is not stable: two
    /// sprites at the same depth come out in whatever order the sort leaves them, and that order
    /// changes from frame to frame as the set of things drawn changes (a particle, a creature coming
    /// on screen). Where two such pictures overlap - the ten pixels where one tread runs under the
    /// next - the overlap flickers. So every placed thing is given a depth of its own by a
    /// DepthLedger at load, a whole Slot from its neighbours, and draws its own parts (a haze wash,
    /// a wheel) a Part in front of itself, never as far as the next thing.
    /// </summary>
    public static class Depths
    {
        /// <summary>Between two things in the world. 270 ulps at 0.2, so float never rounds two together.</summary>
        public const float Slot = 0.000004f;

        /// <summary>Between the parts of one thing: a quarter of a slot, so a part never reaches the next thing.</summary>
        public const float Part = 0.000001f;

        /// <summary>Asks the ledger to put one thing just in front of another without passing a third.</summary>
        public const float Tie = 0.0000001f;

        /// <summary>Where the loose bits begin: sparks, leaves, splinters, in front of everything else in the world.</summary>
        private const float LooseFar = 0.0005f;
        private const float LooseStep = 0.00000001f;
        private static int loose;

        /// <summary>Called as the world's batch begins: the loose bits are counted afresh.</summary>
        public static void NewFrame()
        {
            loose = 0;
        }

        /// <summary>A depth of its own for the next loose bit drawn this frame, the later the nearer.</summary>
        public static float Loose()
        {
            return Math.Max(0.0f, LooseFar - (++loose * LooseStep));
        }

        /// <summary>The depth of the n-th small part of one run (a rope's links, a cloud's puffs), a Tie apart: the later, the nearer.</summary>
        public static float Link(float depth, int n)
        {
            return depth - (n * Tie);
        }

        /// <summary>The depth of the n-th of a run of things that all ask for the same depth: the later, the nearer.</summary>
        public static float Nth(float depth, int n)
        {
            return depth - (n * Slot);
        }
    }

    /// <summary>Something that moves through the depth and is given, every frame, a band of the world's depth no other has.</summary>
    public interface ISeated
    {
        float Layer { get; set; }
    }

    /// <summary>
    /// The DepthLedger's rule for what moves: each frame every walker and carriage in view asks with how far back it stands,
    /// and is given a band of its own inside the range, the further back the deeper, a tie to the lower key. Its parts lie
    /// inside its band, so two people side by side never swap arms or wheels from frame to frame.
    /// </summary>
    public sealed class FrameLedger
    {
        /// <summary>One thing's band: wider than the reach of its parts (a person's -0.5 to +4.9 millionths); a carriage asks for three.</summary>
        public const float Band = 0.000008f;

        private struct Seat
        {
            public float Back;
            public long Key;
            public ISeated Who;
            public float Width;
        }

        private readonly List<Seat> seats = new List<Seat>();

        private static readonly Comparison<Seat> FarFirst = (a, b) => a.Back != b.Back ? b.Back.CompareTo(a.Back) : a.Key.CompareTo(b.Key);

        /// <summary>Asks for `width` bands, its Layer the front of them and its parts reaching back from it.</summary>
        public void Ask(float back, long key, ISeated who, float width = 1.0f)
        {
            seats.Add(new Seat { Back = back, Key = key, Who = who, Width = width });
        }

        /// <summary>Hands the bands out from `far` (deepest) toward `near`, narrowing them only when more ask than fit; then forgets them.</summary>
        public void Settle(float far, float near)
        {
            seats.Sort(FarFirst);
            float widths = 0.0f;
            for (int i = 1; i < seats.Count; i++)
            {
                widths += seats[i].Width;
            }
            float band = widths > 0.0f ? Math.Min(Band, (far - near) / widths) : Band;
            float at = far;
            for (int i = 0; i < seats.Count; i++)
            {
                //--- Each lies wholly in front of the one before: its own bands end where that one's Layer is.
                at -= i == 0 ? 0.0f : seats[i].Width * band;
                seats[i].Who.Layer = at;
            }
            seats.Clear();
        }
    }

    /// <summary>
    /// Hands out unique depths. Everything asks for the depth it wants; Settle walks them from the
    /// back, and anything that would land on or behind the one before it is moved forward just past
    /// it. Order is kept - what wanted to be behind stays behind - and a tie goes to the order of
    /// asking, the later in front, which is the file order: later in the file is nearer the camera.
    /// </summary>
    public sealed class DepthLedger
    {
        private readonly List<Entry> entries = new List<Entry>();

        private struct Entry
        {
            public float Want;
            public int Order;
            public string Who;
            public Action<float> Set;
            public float Span;
        }

        /// <summary>Asks for a depth. Span is how far in front of it the thing's own parts reach, kept clear of the next thing.</summary>
        public void Ask(float want, string who, Action<float> set, float span = 0.0f)
        {
            entries.Add(new Entry { Want = want, Order = entries.Count, Who = who, Set = set, Span = span });
        }

        /// <summary>Gives every entry its depth. Under --trace, names any thing moved far enough to cross something drawn at a fixed depth.</summary>
        public void Settle(TextWriter trace)
        {
            float before = float.MaxValue;
            float worst = 0.0f;
            string worstWho = null;

            foreach (Entry e in entries.OrderByDescending(e => e.Want).ThenBy(e => e.Order))
            {
                float depth = Math.Min(e.Want, before - Depths.Slot);

                if (depth < 0.0f)
                {
                    depth = 0.0f;
                }

                if (e.Want - depth > worst)
                {
                    worst = e.Want - depth;
                    worstWho = e.Who;
                }

                e.Set(depth);
                before = depth - e.Span;
            }

            //--- The fixed depths nearest the placed things sit a ten-thousandth apart.
            if (trace != null && worst > 0.0001f)
            {
                trace.WriteLine("    depth: " + worstWho + " moved " + worst.ToString("0.000000") + " forward to keep every depth unique; something drawn at a fixed depth may now be behind it");
            }
        }
    }
}
