using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Services.Events
{
    /// <summary>A signal subscriber that is not a solid: it plays a cue, shakes the camera, chains another signal, or ends the chapter.</summary>
    public sealed class Reaction
    {
        private readonly ReactionModel model;
        private readonly Level level;

        /// <summary>Seconds left before a delayed reaction fires. Negative means nothing is pending.</summary>
        private float countdown = -1.0f;

        private bool spent;

        public Reaction(ReactionModel model, Level level)
        {
            this.model = model;
            this.level = level;
        }

        /// <summary>Subscribes to its signal. Called on every build, after the bus has been cleared.</summary>
        public void Attach(EventBus bus)
        {
            bus.Subscribe(model.On, Trigger);
        }

        private void Trigger()
        {
            if (spent)
            {
                return;
            }

            if (model.Delay > 0.0f)
            {
                countdown = model.Delay;
                return;
            }

            Fire();
        }

        public void Update(float elapsed)
        {
            if (countdown < 0.0f)
            {
                return;
            }

            countdown -= elapsed;

            if (countdown <= 0.0f)
            {
                countdown = -1.0f;
                Fire();
            }
        }

        private void Fire()
        {
            spent = model.Once;

            if (model.Remember)
            {
                Game2x4.CurrentRun.RememberedSignals.Add(model.On);
            }

            if (!string.IsNullOrWhiteSpace(model.Cue))
            {
                AudioManager.PlayCue(model.Cue);
            }

            if (model.Track != null)
            {
                if (model.Track.Length == 0)
                {
                    AudioManager.StopTrack();
                }
                else
                {
                    AudioManager.PlayTrack(model.Track);
                }
            }

            if (model.Shake > 0.0f)
            {
                level.ShakeCamera(model.Shake);
            }

            if (model.FocusSeconds > 0.0f)
            {
                level.FocusCamera(model.FocusX, model.FocusSeconds);
            }

            if (!string.IsNullOrWhiteSpace(model.Publish))
            {
                level.Events.Publish(model.Publish);
            }

            if (model.Flinch)
            {
                level.FlinchPlayer();
            }

            if (model.LieDown)
            {
                level.LayPlayerDown();
            }

            if (model.Stands)
            {
                level.StandPlayerStill();
            }

            if (model.Hails)
            {
                level.HailPlayer();
            }

            if (model.Sits)
            {
                level.SitPlayerDown();
            }

            if (model.Embrace > 0.0f)
            {
                level.EmbracePlayer(model.Embrace, model.EmbraceX, model.EmbraceSide);
            }

            if (model.GetsUp)
            {
                level.WakePlayer();
            }

            if (!string.IsNullOrWhiteSpace(model.Hands))
            {
                level.PutInHand(model.Hands);
            }

            if (model.Checkpoint)
            {
                level.CheckpointHere();
            }

            if (model.Dust.HasValue)
            {
                level.FadeDust(model.Dust.Value, model.DustSeconds);
            }

            if (model.Fade > 0.0f)
            {
                level.FadeScreen(model.Fade, model.FadeHold);
            }

            level.GrantItem(model.GrantItem);
            level.FindPage(model.Page);

            if (model.PutBack != null && model.PutBack.Length == 2)
            {
                level.PutPlayer(new Microsoft.Xna.Framework.Vector2(model.PutBack[0], model.PutBack[1]));
            }

            if (!string.IsNullOrWhiteSpace(model.Text))
            {
                level.ShowCaption(model.Text, model.TextSeconds, null, Presentation.Caption.Parse(model.Voice));
            }

            if (model.EndsChapter)
            {
                level.EndChapter();
            }
        }
    }
}
