using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Particles;
using PMGuanabo2x4.Services.Events;
using PMGuanabo2x4.Services.Triggers;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>
    /// The signal layer: the triggers that publish, the reactions and emitters that answer, and
    /// the request to end the chapter. All of it is rebuilt from the level file on every restart.
    /// </summary>
    public partial class Level
    {
        /// <summary>Rebuilds every trigger from its model, so a restart forgets what was entered or spent.</summary>
        private void BuildTriggers()
        {
            triggers.Clear();

            foreach (TriggerModel model in triggerModels)
            {
                TriggerVolume volume = new TriggerVolume(model) { StartsHeave = StartHeave };

                if (!string.IsNullOrWhiteSpace(model.TextureName) && TexturesRepository != null)
                {
                    volume.Texture = TexturesRepository.FirstOrDefault(t => t.Name == model.TextureName);
                }

                triggers.Add(volume);
            }
        }

        /// <summary>
        /// Marks what is already true as this chapter starts: what earlier chapters remembered, and
        /// what had happened by the last checkpoint. Seeded, not published, so nothing replays its
        /// cues and doors. Must run before anything reads the bus, which on a restart means before
        /// the world objects are rebuilt, not after.
        /// </summary>
        private void SeedRememberedSignals()
        {
            foreach (string remembered in Game2x4.CurrentRun.RememberedSignals)
            {
                Events.Seed(remembered);
            }

            for (int i = 0; i < memory.Signals.Count; i++)
            {
                Events.Seed(memory.Signals[i]);
            }

            //--- What a headless run was told had already happened (--remember), to look at a chapter past its turns.
            foreach (string told in Game2x4.RememberOnBoot)
            {
                Events.Seed(told);
            }
        }

        /// <summary>Rebuilds every reaction, so a restart forgets a spent one-shot and any pending delay.</summary>
        private void BuildReactions()
        {
            reactions.Clear();

            foreach (ReactionModel model in reactionModels)
            {
                Reaction reaction = new Reaction(model, this);
                reaction.Attach(Events);
                reactions.Add(reaction);
            }
        }

        /// <summary>Rebuilds the level's own emitters: the always-on ones start now, the rest wait for their signal.</summary>
        private void BuildEmitters()
        {
            ambientEmitters.Clear();

            foreach (EmitterModel model in emitterModels)
            {
                Func<Rectangle> follow = ResolveFollow(model.Follows, model.FollowOffset);

                if (model.Always)
                {
                    ParticleEngineBase ambient = ParticleEngineBuilder.FromModel(model, true);
                    ambient.Follow = follow;
                    ambientEmitters.Add(ambient);
                }

                if (!string.IsNullOrWhiteSpace(model.BurstsOn))
                {
                    EmitterModel bursting = model;
                    Events.Subscribe(bursting.BurstsOn, () =>
                    {
                        ParticleEngineBase burst = ParticleEngineBuilder.FromModel(bursting, false);
                        burst.Follow = follow;
                        ParticleEngines.Add(burst);
                    });
                }
            }
        }

        /// <summary>
        /// What an emitter rides: the player, or a world object by Id. Resolved once at build time,
        /// so the level file names things and the engine only ever asks a delegate where they are.
        /// </summary>
        private Func<Rectangle> ResolveFollow(string follows, Vector2 offset)
        {
            if (string.IsNullOrWhiteSpace(follows))
            {
                return null;
            }

            int dx = (int)Math.Round(offset.X);
            int dy = (int)Math.Round(offset.Y);

            if (string.Equals(follows, "player", StringComparison.OrdinalIgnoreCase))
            {
                return () => Shift(Player.CollisionRectangle, dx, dy);
            }

            StillObject solid = FindWorldObject(follows);

            //--- A name that matches nothing leaves the emitter where it was authored; the validator says so.
            return solid == null ? null : (Func<Rectangle>)(() => Shift(solid.CollisionRectangle, dx, dy));
        }

        private static Rectangle Shift(Rectangle box, int dx, int dy)
        {
            box.Offset(dx, dy);
            return box;
        }

        /// <summary>Advances the always-on emitters, skipping any far enough off camera to be invisible.</summary>
        private void UpdateAmbientEmitters(GameTime gameTime)
        {
            for (int i = 0; i < ambientEmitters.Count; i++)
            {
                if (IsNearCamera(ambientEmitters[i].Position))
                {
                    ambientEmitters[i].Update(gameTime);
                }
            }
        }

        private bool IsNearCamera(Vector2 worldPosition)
        {
            float spill = ZoomSpillX;
            return worldPosition.X >= cameraPosition - spill - EmitterCullMargin
                && worldPosition.X <= cameraPosition + viewport.Width + spill + EmitterCullMargin;
        }

        /// <summary>Runs every trigger against the player, then dispatches whatever they published.</summary>
        private void UpdateTriggers(GameTime gameTime)
        {
            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;

            //--- Delayed reactions come due before the triggers run, so their signals ride the same drain.
            for (int i = 0; i < reactions.Count; i++)
            {
                reactions[i].Update(elapsed);
            }

            if (triggers.Count == 0)
            {
                Events.Drain();
                return;
            }

            //--- Held rather than tapped, so a lever fires while you stand on it.
            bool usePressed = Controls.Held(Act.Grab);
            Rectangle player = Player.CollisionRectangle;

            //--- What the machete works answers its blow, not the press that asked for it; without it, A asks and is told what is lacking.
            bool armed = Player.HasMachete;
            bool blow = Player.Chops != triggerChops;
            triggerChops = Player.Chops;

            //--- A press that draws the machete for a cut is the cut's alone: a gate on the same spot (L4's cleft) waits for the next.
            bool cutting = armed && WantsMachete(Player);

            for (int i = 0; i < triggers.Count; i++)
            {
                bool use = armed && triggers[i].NeedsMachete ? blow : usePressed && !cutting;
                triggers[i].Update(player, StillObjects, Events, use, elapsed, StoneInside, this, Player.LandedFrom);
            }

            Events.Drain();
        }

        /// <summary>True while A at the player would work a use spot, which comes before stooping for a stone.</summary>
        public bool UseSpotAt(Rectangle player)
        {
            return triggers.Exists(t => t.WantsUse(player)) || (Player != null && Player.HasMachete && CreatureWantsMachete(Player.BladeAhead));
        }

        /// <summary>How long he stays down after his heave, following the thing up as it goes.</summary>
        private const float HeaveFollow = 0.35f;

        /// <summary>Kneels him at the near end of what a Heave use spot works, heaving for its seconds.</summary>
        private void StartHeave(TriggerModel model)
        {
            if (model.Exert > 0.0f)
            {
                StartExert(model);
                return;
            }

            StillObject thing = StillObjects.FirstOrDefault(s => s.Id == model.HeaveAt);

            if (thing == null || Player == null)
            {
                return;
            }

            int side = Player.CollisionRectangle.Center.X < thing.CollisionRectangle.Center.X ? 1 : -1;
            Player.Heave(thing, side, model.Heave + HeaveFollow);
        }

        /// <summary>Stands him at the lever an Exert use spot works, his hands on its knob, hauling until it gives.</summary>
        private void StartExert(TriggerModel model)
        {
            StillObject lever = StillObjects.FirstOrDefault(s => s.Id == model.ExertAt);

            if (lever == null || Player == null)
            {
                return;
            }

            Rectangle box = lever.CollisionRectangle;
            int[] g = model.ExertGrip;
            Vector2 knob = g != null && g.Length == 2 ? lever.Position + (new Vector2(g[0], g[1]) * lever.DrawScale) : new Vector2(box.Center.X, box.Top);
            //--- A lever leans away from where it is hauled from: a knob on its picture's left half is pulled from its right.
            int side = g != null && g.Length == 2 ? (g[0] < lever.Texture.Width / 2 ? -1 : 1) : (Player.CollisionRectangle.Center.X < knob.X ? 1 : -1);
            Player.Exert(knob, side, model.Exert);
            lever.HauledBy(Player);
        }

        /// <summary>The blows the triggers have answered.</summary>
        private int triggerChops;

        /// <summary>True while A would draw the machete: he has it, and a use spot that wants it, or something alive the blade reaches, is there.</summary>
        public bool WantsMachete(UserControlledSprite player)
        {
            if (!player.HasMachete)
            {
                return false;
            }

            Rectangle body = player.CollisionRectangle;
            return triggers.Exists(t => t.NeedsMachete && t.WantsUse(body)) || CreatureWantsMachete(player.BladeAhead);
        }

        /// <summary>
        /// Staggers the player without hurting them. The reaction animation carries the moment: a
        /// vulture that mobs him should read as a nuisance, not as damage.
        /// </summary>
        public void FlinchPlayer()
        {
            //--- On the ground only: a stagger takes his steering, and mid-jump over a pit a nuisance would become a death.
            if (Player != null && Player.OnGround)
            {
                Player.TransitionToState(SpriteState.TakeHit);
            }
        }

        /// <summary>Thins or thickens the chapter's dust, for a storm that belongs to one moment. Nothing in a chapter without dust.</summary>
        public void FadeDust(float strength, float seconds)
        {
            dust?.FadeTo(strength, seconds);
        }

        /// <summary>The kick is his in every chapter, combat or not (Fabio, 2026-10-26: "he must be able to kick anytime he wants").</summary>
        public bool CanKick
        {
            get { return true; }
        }

        /// <summary>Asks for the chapter to end. Acted on at the end of the frame, never mid-dispatch.</summary>
        public void EndChapter()
        {
            chapterEndRequested = true;
        }
    }
}
