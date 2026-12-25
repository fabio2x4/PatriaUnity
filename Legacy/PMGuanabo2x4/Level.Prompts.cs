using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Creatures;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Presentation;
using PMGuanabo2x4.Services.Triggers;

namespace PMGuanabo2x4
{
    /// <summary>The button prompt in play (Prompt.cs): which use spot or thicket is nearest, whether he can reach it, and how much of it shows.</summary>
    public partial class Level
    {
        //--- How far off, in world px, a usable thing shows its dot: across, and up or down, from his body to its box.
        private const float DotReach = 520.0f, DotRise = 360.0f;

        //--- Uses of a verb after which its prompt in reach stays the dot; a greyed one always shows whole.
        private const int Learnt = 3;

        //--- Seconds the dot and the whole prompt take to come or go.
        private const float DotEase = 0.25f, WholeEase = 0.18f;

        private Rectangle promptAt;
        private string promptVerb;
        private string promptMissing;
        private float promptDot;
        private float promptWhole;
        private float promptClock;

        /// <summary>World to design units as last drawn, kick included: where the prompt and the written diary lines are put.</summary>
        private Matrix screenFromWorld = Matrix.Identity;

        private readonly Dictionary<TriggerVolume, int> promptFired = new Dictionary<TriggerVolume, int>();
        private readonly Dictionary<string, Texture2D> promptIcons = new Dictionary<string, Texture2D>();
        private int promptChops;

        /// <summary>Across and up or down from one box to the other, zero where they overlap.</summary>
        private static Vector2 Gap(Rectangle a, Rectangle b)
        {
            return new Vector2(Math.Max(0, Math.Max(b.Left - a.Right, a.Left - b.Right)), Math.Max(0, Math.Max(b.Top - a.Bottom, a.Top - b.Bottom)));
        }

        /// <summary>Finds what the prompt marks this frame, counts the verbs worked, and eases the dot and the button in or out.</summary>
        private void UpdatePrompt(float elapsed)
        {
            promptClock += elapsed;
            bool found = false, whole = false;
            RunState run = Game2x4.CurrentRun;

            foreach (TriggerVolume t in triggers)
            {
                promptFired.TryGetValue(t, out int seen);
                if (t.Fired > seen)
                {
                    run.UsedVerb(t.Verb);
                }

                promptFired[t] = t.Fired;
            }

            if (Player != null && Player.Prompted && fadeClock < 0.0f)
            {
                Rectangle body = Player.CollisionRectangle;
                float best = float.MaxValue;

                foreach (TriggerVolume t in triggers)
                {
                    if (!t.Offers)
                    {
                        continue;
                    }

                    bool reach = t.Bounds.Intersects(body);
                    Vector2 gap = Gap(body, t.Bounds);
                    float far = reach ? -1.0f : gap.X;
                    if ((reach || (gap.X <= DotReach && gap.Y <= DotRise)) && far < best)
                    {
                        best = far;
                        promptAt = t.Bounds;
                        promptVerb = t.Verb;
                        promptMissing = t.Missing;
                        whole = reach && (promptMissing != null || run.VerbUses(promptVerb) < Learnt);
                        found = true;
                    }
                }

                //--- A thicket standing, while he carries the machete; its blow is the press.
                if (Player.HasMachete)
                {
                    if (Player.Chops != promptChops && whole && promptVerb == "cut")
                    {
                        run.UsedVerb("cut");
                    }

                    foreach (Creature c in creatures)
                    {
                        if (!c.Present || !c.OffersMachete)
                        {
                            continue;
                        }

                        bool reach = c.WantsMachete(Player.BladeAhead);
                        Vector2 gap = Gap(body, c.Body);
                        float far = reach ? -1.0f : gap.X;
                        if ((reach || (gap.X <= DotReach && gap.Y <= DotRise)) && far < best)
                        {
                            best = far;
                            promptAt = c.Body;
                            promptVerb = "cut";
                            promptMissing = null;
                            whole = reach && run.VerbUses("cut") < Learnt;
                            found = true;
                        }
                    }
                }

                promptChops = Player.Chops;
            }

            promptDot = Ease(promptDot, found && !whole ? 1.0f : 0.0f, elapsed / DotEase);
            promptWhole = Ease(promptWhole, found && whole ? 1.0f : 0.0f, elapsed / WholeEase);
        }

        private static float Ease(float value, float target, float step)
        {
            return value < target ? Math.Min(target, value + step) : Math.Max(target, value - step);
        }

        /// <summary>The picture of a missing item, as the jolongo shows it; null when it has none.</summary>
        private Texture2D PromptIcon(string id)
        {
            if (id == null)
            {
                return null;
            }

            if (!promptIcons.TryGetValue(id, out Texture2D icon))
            {
                string name = Backpack.Item(id)?.Icon;
                icon = !string.IsNullOrWhiteSpace(name) && HasAsset(@"Images\" + name) ? Game.Content.Load<Texture2D>(@"Images\" + name) : null;
                promptIcons[id] = icon;
            }

            return icon;
        }

        private void DrawPrompt(SpriteBatch spriteBatch, Rectangle view)
        {
            if (promptDot <= 0.01f && promptWhole <= 0.01f)
            {
                return;
            }

            Vector2 top = Vector2.Transform(new Vector2(promptAt.Center.X, promptAt.Top), screenFromWorld);
            Texture2D missing = PromptIcon(promptMissing);

            //--- Lacking a thing with no picture, the button greys over the verb all the same.
            Prompt.Draw(spriteBatch, view, top, promptDot, promptWhole, Controls.GlyphFor(Act.Grab), Strings.Verb(promptVerb), missing, promptClock);
        }
    }
}
