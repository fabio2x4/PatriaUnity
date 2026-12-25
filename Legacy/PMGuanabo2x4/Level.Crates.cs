using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>What a level does for its crates: what one held comes out where it broke, and a needed one is found again.</summary>
    public partial class Level
    {
        /// <summary>Seconds before a broken needed crate may be back out of his sight, and at the latest in it.</summary>
        private const float SpareUnseen = 1.5f, SpareSeen = 6.0f;

        /// <summary>Further than this from the crate, what it held comes out of the crate and not where it was written.</summary>
        private const float SpillReach = 160.0f;

        private sealed class Spare
        {
            public CrateObjectModel Model;
            public int Index;
            public float Waited;
            public Rectangle Place;
        }

        private readonly List<Spare> spares = new List<Spare>();

        private PushableObject AddPushable(PushableObjectModel model, int index)
        {
            var body = new PushableObject(TexturesRepository.Find(t => t.Name == model.TextureName), new Vector2(model.Position.X, model.Position.Y), model, Player, this);

            //--- A hung body may be cut loose by a signal, the way a door is opened by one.
            if (!string.IsNullOrWhiteSpace(model.FallsOn))
            {
                Events.Subscribe(model.FallsOn, () => body.Release());
            }

            AddWorldObject(body, model, index);
            return body;
        }

        private void SpillCrate(StillObject broken)
        {
            if (string.IsNullOrWhiteSpace(broken.BreakSignal) || !(StillObjectModels[broken.ModelIndex] is CrateObjectModel))
            {
                return;
            }

            Rectangle crate = broken.CollisionRectangle;

            for (int i = 0; i < StillObjects.Count; i++)
            {
                if (StillObjects[i] is PickupObject held && StillObjectModels[held.ModelIndex].HiddenUntil == broken.BreakSignal
                    && Vector2.Distance(held.CollisionRectangle.Center.ToVector2(), crate.Center.ToVector2()) > SpillReach)
                {
                    held.SpillFrom(crate);
                }
            }
        }

        private void KeepSpare(StillObject broken)
        {
            if (broken is PushableObject && StillObjectModels[broken.ModelIndex] is CrateObjectModel { Needed: true } model)
            {
                Rectangle place = broken.CollisionRectangle;
                place.Offset((int)(model.Position.X - broken.Position.X), (int)(model.Position.Y - broken.Position.Y));
                spares.Add(new Spare { Model = model, Index = broken.ModelIndex, Place = place });
            }
        }

        /// <summary>Puts a whole crate where a needed one first stood, once that place is clear: out of his sight if it can be, in a puff of dust if not.</summary>
        private void BringSpares(float elapsed)
        {
            for (int i = spares.Count - 1; i >= 0; i--)
            {
                Spare spare = spares[i];
                spare.Waited += elapsed;
                bool seen = ViewWorld.Intersects(spare.Place);

                if (spare.Waited < (seen ? SpareSeen : SpareUnseen) || !SpareFits(spare.Place))
                {
                    continue;
                }

                spares.RemoveAt(i);
                AddPushable(spare.Model, spare.Index);
                solidIndex.Invalidate();

                if (seen)
                {
                    Puff(spare.Place);
                }

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    another " + (spare.Model.Id ?? "crate") + " at " + spare.Model.Position.X);
                }
            }
        }

        private bool SpareFits(Rectangle place)
        {
            Rectangle about = place;
            about.Inflate(12, 0);

            if (Player != null && Player.CollisionRectangle.Intersects(about))
            {
                return false;
            }

            for (int i = 0; i < StillObjects.Count; i++)
            {
                if (StillObjects[i] is PushableObject other && !other.Hidden && !other.Broken && other.CollisionRectangle.Intersects(about))
                {
                    return false;
                }
            }

            return true;
        }
    }
}
