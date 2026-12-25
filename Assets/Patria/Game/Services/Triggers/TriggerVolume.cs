using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Events;
using PMGuanabo2x4.Services.Presentation;

namespace PMGuanabo2x4.Services.Triggers
{
    /// <summary>A region that publishes signals as the player enters, leaves, or acts inside it.</summary>
    public sealed class TriggerVolume
    {
        /// <summary>How much of its height a plate loses when fully pressed.</summary>
        private const float PressedFraction = 0.55f;

        private const float SecondsToPress = 0.12f;

        private readonly TriggerModel model;
        private bool inside;
        private bool spent;
        private bool touchedLast;
        private bool actedLast;

        /// <summary>Marks a one-shot as already used, for a checkpoint restoring what the chapter had become.</summary>
        public void MarkSpent()
        {
            spent = true;
        }

        /// <summary>Whether its After / Until conditions held last frame, for the debug overlay.</summary>
        private bool ready = true;

        /// <summary>Whether After and Until held last frame, whatever is in the jolongo: what a button prompt asks.</summary>
        private bool signalsMet = true;

        /// <summary>0 released, 1 fully pressed. Eased so the plate does not snap.</summary>
        private float press;

        /// <summary>Seconds of his heave left before OnUse fires; negative when he is not heaving here.</summary>
        private float heaving = -1.0f;

        /// <summary>Set by the level: puts him to the heave a Heave use spot asks for.</summary>
        public Action<TriggerModel> StartsHeave { get; set; }

        public TriggerVolume(TriggerModel model)
        {
            this.model = model;
            this.Bounds = new Rectangle(
                (int)model.Position.X,
                (int)model.Position.Y,
                model.Size.X,
                model.Size.Y);
        }

        public Rectangle Bounds { get; private set; }

        /// <summary>Art for this volume, resolved by the level. Null draws nothing.</summary>
        public Texture2D Texture { get; set; }

        public string TextureName
        {
            get { return model.TextureName; }
        }

        public void Draw(SpriteBatch spriteBatch)
        {
            if (Texture == null)
            {
                return;
            }

            //--- Squashes toward its own base while held down, so a plate reads as pressed.
            int height = (int)Math.Round(Bounds.Height * (1.0f - PressedFraction * press));
            Rectangle where = new Rectangle(Bounds.X, Bounds.Bottom - height, Bounds.Width, height);

            //--- On the path's top face: in front of the ground and of a tread's far half laid over it, behind everything that moves.
            spriteBatch.Draw(Texture, where, null, Color.White, 0.0f, Vector2.Zero, SpriteEffects.None, 0.131f);
        }

        /// <summary>True while whatever this trigger wants is overlapping it.</summary>
        public bool Occupied
        {
            get { return inside; }
        }

        public bool Spent
        {
            get { return spent; }
        }

        /// <summary>True when the player is in a use spot that would answer A now.</summary>
        public bool WantsUse(Rectangle player)
        {
            return !spent && heaving < 0.0f && ready && !string.IsNullOrWhiteSpace(model.OnUse) && Bounds.Intersects(player);
        }

        /// <summary>How many times its OnUse has fired: the prompt counts the verbs worked by it.</summary>
        public int Fired { get; private set; }

        /// <summary>True while a button prompt may show here: a use spot not spent whose After and Until hold, with or without its items.</summary>
        public bool Offers
        {
            get { return !spent && heaving < 0.0f && signalsMet && !string.IsNullOrWhiteSpace(model.OnUse); }
        }

        /// <summary>The first thing it asks for that is not in the jolongo, or null: the prompt shows greyed with it.</summary>
        public string Missing
        {
            get
            {
                string[] items = model.RequiredItems.Length > 0 ? model.RequiredItems : string.IsNullOrWhiteSpace(model.Spends) ? Array.Empty<string>() : new[] { model.Spends };
                return Array.Find(items, i => !Game2x4.CurrentRun.Has(i));
            }
        }

        /// <summary>The English key of the word its prompt shows: Verb as written, else read from OnUse.</summary>
        public string Verb
        {
            get { return string.IsNullOrWhiteSpace(model.Verb) ? Prompt.VerbFor(model.OnUse) : model.Verb; }
        }

        /// <summary>True for a use spot cut with the machete: with it, a blow landing in it is the press. A gate that only asks for it stays on A.</summary>
        public bool NeedsMachete
        {
            get
            {
                return !string.IsNullOrWhiteSpace(model.OnUse) && Array.Exists(model.RequiredItems, i => string.Equals(i, "machete", StringComparison.OrdinalIgnoreCase))
                    && (model.Chop ?? model.OnUse.EndsWith(".cut", StringComparison.OrdinalIgnoreCase));
            }
        }

        /// <summary>False while an After or Until condition is holding this trigger shut.</summary>
        public bool Ready
        {
            get { return ready; }
        }

        public void Update(Rectangle player, List<StillObject> solids, EventBus bus, bool usePressed, float elapsed, Func<Rectangle, bool> stoneInside = null, IHeldThings held = null, int? landedFrom = null)
        {
            press = MathHelper.Clamp(press + (inside ? 1.0f : -1.0f) * elapsed / SecondsToPress, 0.0f, 1.0f);

            if (heaving >= 0.0f)
            {
                heaving -= elapsed;
                if (heaving < 0.0f)
                {
                    Fire(bus, held);
                }

                return;
            }

            if (spent)
            {
                return;
            }

            //--- A is read held, so it acts once a press, or once on stepping in with it held.
            bool touching = Bounds.Intersects(player);
            bool acting = usePressed && touching;
            bool actedBefore = actedLast;
            bool asked = string.IsNullOrWhiteSpace(model.OnUse) ? touching && !touchedLast : acting && !actedLast;
            touchedLast = touching;
            actedLast = acting;

            //--- A gated trigger reads as empty, so opening the gate under a standing player still fires OnEnter.
            signalsMet = SignalsMet(bus);
            ready = ConditionsMet(bus);
            if (!ready)
            {
                if (asked && SignalsMet(bus) && !HasRequired)
                {
                    bus.Publish(model.LackingSignal(Game2x4.CurrentRun.Has));
                }

                inside = false;
                return;
            }

            bool holds = string.IsNullOrWhiteSpace(model.Holding) || (held != null && held.PlayerHolds(model.Holding));
            bool byPlayer = (model.Requires == TriggerOccupant.Player || model.Requires == TriggerOccupant.Either) && Bounds.Intersects(player) && holds;
            bool byHeld = !string.IsNullOrWhiteSpace(model.Holding) && held != null && held.LyingIn(model.Holding, Bounds);

            //--- Asked with the wrong thing in his hand, or nothing: the line says what it wants, as for an item.
            if (asked && !holds && !byHeld)
            {
                bus.Publish(model.OnLacking);
            }

            bool byCrate = (model.Requires == TriggerOccupant.Pushable || model.Requires == TriggerOccupant.Either) && AnyPushableInside(solids);
            bool byStone = model.Requires == TriggerOccupant.Stone && stoneInside != null && stoneInside(Bounds);
            bool now = byPlayer || byCrate || byStone || byHeld;

            //--- Acting is always the player's doing, even on a plate that a crate can hold down.
            usePressed = usePressed && Bounds.Intersects(player) && holds;

            //--- Landed in it from ground above its top: he fell in. A hop inside took off below its top.
            if (byPlayer && landedFrom.HasValue && landedFrom.Value < Bounds.Top && !string.IsNullOrWhiteSpace(model.OnFallIn))
            {
                bus.Publish(model.OnFallIn);
                Retire(model.OnFallIn);
            }

            if (now && !inside)
            {
                bus.Publish(model.OnEnter);
                Retire(model.OnEnter);

                if (string.IsNullOrWhiteSpace(model.OnUse))
                {
                    Used(held);
                }
            }
            else if (!now && inside)
            {
                bus.Publish(model.OnExit);
                Retire(model.OnExit);
            }

            if (now && usePressed && !actedBefore)
            {
                //--- A heave or a haul is done in front of you: what it moves goes when he has heaved, or when the lever gives.
                if ((model.Heave > 0.0f || model.Exert > 0.0f) && StartsHeave != null)
                {
                    heaving = model.Heave > 0.0f ? model.Heave : model.Exert;
                    StartsHeave(model);
                }
                else
                {
                    Fire(bus, held);
                }
            }

            inside = now;
        }

        private void Fire(EventBus bus, IHeldThings held)
        {
            Fired++;
            bus.Publish(model.OnUse);
            Retire(model.OnUse);
            Used(held);
        }

        /// <summary>True while the chapter is in a state this trigger is willing to fire in.</summary>
        private bool ConditionsMet(EventBus bus)
        {
            return SignalsMet(bus) && HasRequired;
        }

        /// <summary>True when the jolongo holds all it asks for.</summary>
        private bool HasRequired
        {
            get { return model.RequiredItems.Length > 1 ? Array.TrueForAll(model.RequiredItems, Game2x4.CurrentRun.Has) : Game2x4.CurrentRun.Has(Required); }
        }

        /// <summary>What it asks for in the jolongo: RequiresItem, else the thing it Spends.</summary>
        private string Required
        {
            get { return string.IsNullOrWhiteSpace(model.RequiresItem) ? model.Spends : model.RequiresItem; }
        }

        /// <summary>It fired: one of what it spends out of the jolongo, and the held thing it takes out of his hand.</summary>
        private void Used(IHeldThings held)
        {
            if (!string.IsNullOrWhiteSpace(model.Spends) && Game2x4.CurrentRun.Spend(model.Spends))
            {
                Game2x4.Trace?.WriteLine("    spent: " + model.Spends + ", " + Game2x4.CurrentRun.Count(model.Spends) + " left");
            }

            if (model.TakesHeld && held != null && !string.IsNullOrWhiteSpace(model.Holding))
            {
                held.Take(model.Holding, Bounds);
            }
        }

        /// <summary>True while After and Until hold, whatever is in the jolongo.</summary>
        private bool SignalsMet(EventBus bus)
        {
            if (!string.IsNullOrWhiteSpace(model.After) && !bus.HasFired(model.After))
            {
                return false;
            }

            return string.IsNullOrWhiteSpace(model.Until) || !bus.HasFired(model.Until);
        }

        /// <summary>True when a crate heavy enough rests inside the volume. This is what makes a plate a plate.</summary>
        private bool AnyPushableInside(List<StillObject> solids)
        {
            for (int i = 0; i < solids.Count; i++)
            {
                if (solids[i] is PushableObject crate && crate.Weight >= model.MinWeight && crate.CollisionRectangle.Intersects(Bounds))
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>A one-shot trigger retires only once it has actually fired something.</summary>
        private void Retire(string signal)
        {
            if (model.Once && !string.IsNullOrWhiteSpace(signal))
            {
                spent = true;
            }
        }
    }
}
