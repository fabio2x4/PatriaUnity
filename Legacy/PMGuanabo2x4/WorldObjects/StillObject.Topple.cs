using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Combat;

namespace PMGuanabo2x4
{
    /// <summary>Topples: a log propped on a stick, a dead tree, that falls over about its foot on a signal and lies where it lands.</summary>
    public partial class StillObject
    {
        /// <summary>Radians it has turned so far, and will turn in all; zero for one standing.</summary>
        private float toppleAngle;
        private float toppleTarget;
        private float toppleSpeed;
        private float toppleAcceleration;

        /// <summary>The corner of its foot it turns about, in picture pixels.</summary>
        private Vector2 topplePivot;

        private ToppleModel toppleWay;

        /// <summary>Its picture lit in relief at its turn, so its light stays at the upper left as it falls; null keeps the flat picture.</summary>
        private ReliefPicture toppleLight;
        private Level toppleLevel;
        private bool toppleHit;
        private Rectangle toppledBox;

        /// <summary>True while it is falling: neither solid nor stood on, but it strikes what it sweeps.</summary>
        public bool Toppling { get; private set; }

        /// <summary>True once it has started to fall, whichever way.</summary>
        public bool Toppled { get { return toppleWay != null; } }

        private const float DefaultToppleSeconds = 0.8f;

        /// <summary>Wires the ways it may fall. The first signal to come takes it; one fired before a checkpoint lays it down at once.</summary>
        /// <param name="lit">Its picture's name when it is lit in relief as it turns (its Flat taken as albedo if there is one); null keeps it flat.</param>
        public void ConfigureTopples(List<ToppleModel> ways, Level level, string lit = null)
        {
            toppleLevel = level;
            if (lit != null && textureImage != null)
            {
                toppleLight = new ReliefPicture(ReliefPicture.Albedo(level.Content, lit, textureImage));
            }

            foreach (ToppleModel way in ways)
            {
                if (level.Events.HasFired(way.On))
                {
                    StartTopple(way, true);
                    return;
                }
            }

            foreach (ToppleModel way in ways)
            {
                ToppleModel falling = way;
                level.Events.Subscribe(falling.On, () => StartTopple(falling, false));
            }
        }

        private void StartTopple(ToppleModel way, bool atOnce)
        {
            if (toppleWay != null)
            {
                return;
            }

            toppleWay = way;
            float degrees = way.Degrees == 0.0f ? 90.0f : way.Degrees;
            toppleTarget = MathHelper.ToRadians(degrees);

            //--- Falling east it turns clockwise about its east foot, falling west the other way about its west foot.
            topplePivot = new Vector2(degrees > 0.0f ? textureImage.Width : 0.0f, textureImage.Height);

            float seconds = way.Seconds > 0.0f ? way.Seconds : DefaultToppleSeconds;
            toppleAcceleration = 2.0f * Math.Abs(toppleTarget) / (seconds * seconds);
            toppleSpeed = 0.0f;
            Toppling = !atOnce;
            ToppleTrace("topples " + (degrees > 0.0f ? "east" : "west") + " on " + way.On);

            if (atOnce)
            {
                toppleAngle = toppleTarget;
                Landed(false);
            }
        }

        /// <summary>One frame of the fall: it gathers speed as a falling body does, and strikes him if it sweeps through him.</summary>
        private void UpdateTopple(float elapsed)
        {
            if (!Toppling)
            {
                return;
            }

            toppleSpeed += toppleAcceleration * elapsed;
            float step = toppleSpeed * elapsed;
            float left = Math.Abs(toppleTarget) - Math.Abs(toppleAngle);
            toppleAngle += Math.Sign(toppleTarget) * Math.Min(step, left);

            if (!toppleHit && toppleWay.Hurts > 0 && Player != null && !Player.IsDead() && SweepsThrough(Player.CollisionRectangle))
            {
                toppleHit = true;
                Player.TakeHit(DamageTable.Hazard(DamageInfo.DirectionBetween(WorldPivot, Player.Position), toppleWay.Hurts));
                ToppleTrace("struck the player for " + toppleWay.Hurts);
            }

            if (step >= left)
            {
                Landed(true);
            }
        }

        private void Landed(bool announce)
        {
            Toppling = false;
            toppleAngle = toppleTarget;
            toppledBox = TurnedBox(toppleAngle);
            //--- Once down, Solid decides: a trunk he walked past standing can lie as a bridge.
            Passable = !toppleWay.Solid;
            toppleLevel?.SolidsChanged();
            ToppleTrace("lies at " + toppledBox.X + "," + toppledBox.Y + " " + toppledBox.Width + "x" + toppledBox.Height + (toppleWay.Solid ? string.Empty : ", passable"));

            if (announce && !string.IsNullOrWhiteSpace(toppleWay.Lands))
            {
                toppleLevel?.Events.Publish(toppleWay.Lands);
            }
        }

        /// <summary>The foot corner it turns about, in the world.</summary>
        private Vector2 WorldPivot
        {
            get { return position + (topplePivot * scale); }
        }

        /// <summary>A picture point turned about the pivot, in the world.</summary>
        private Vector2 Turned(Vector2 picture, float angle)
        {
            Vector2 d = (picture - topplePivot) * scale;
            float c = (float)Math.Cos(angle), s = (float)Math.Sin(angle);
            return WorldPivot + new Vector2((d.X * c) - (d.Y * s), (d.X * s) + (d.Y * c));
        }

        /// <summary>The box round the picture turned that far: what it is solid as once it lies.</summary>
        private Rectangle TurnedBox(float angle)
        {
            Vector2 a = Turned(Vector2.Zero, angle), b = Turned(new Vector2(textureImage.Width, 0), angle);
            Vector2 c = Turned(new Vector2(0, textureImage.Height), angle), d = Turned(new Vector2(textureImage.Width, textureImage.Height), angle);
            float x0 = Math.Min(Math.Min(a.X, b.X), Math.Min(c.X, d.X)), x1 = Math.Max(Math.Max(a.X, b.X), Math.Max(c.X, d.X));
            float y0 = Math.Min(Math.Min(a.Y, b.Y), Math.Min(c.Y, d.Y)), y1 = Math.Max(Math.Max(a.Y, b.Y), Math.Max(c.Y, d.Y));
            return new Rectangle((int)Math.Round(x0), (int)Math.Round(y0), (int)Math.Round(x1 - x0), (int)Math.Round(y1 - y0));
        }

        /// <summary>True when the body is on the line down the middle of the falling thing, its long way, within half its thickness.</summary>
        private bool SweepsThrough(Rectangle body)
        {
            bool tall = textureImage.Height >= textureImage.Width;
            float thick = (tall ? textureImage.Width : textureImage.Height) * scale * 0.5f;
            Rectangle reach = body;
            reach.Inflate((int)thick, (int)thick);

            for (int k = 0; k <= 8; k++)
            {
                float t = k / 8.0f;
                Vector2 along = tall ? new Vector2(textureImage.Width * 0.5f, textureImage.Height * (1.0f - t)) : new Vector2(textureImage.Width * t, textureImage.Height * 0.5f);
                Vector2 at = Turned(along, toppleAngle);

                if (reach.Contains((int)at.X, (int)at.Y))
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>Its picture turned about its foot while it falls or lies; false for one standing, which is drawn as ever.</summary>
        private bool DrawToppled(SpriteBatch spriteBatch)
        {
            if (toppleWay == null)
            {
                return false;
            }

            if (toppleLight?.Picture != null)
            {
                //--- Lit for its turn and drawn turned: the same place, pivot and size as the flat picture.
                float k = toppleLight.Density;
                spriteBatch.Draw(toppleLight.Picture, WorldPivot + JoltOffset, null, Color.White, toppleAngle, topplePivot * k, scale / k, SpriteEffects.None, DrawDepth);
                return true;
            }

            spriteBatch.Draw(textureImage, WorldPivot + JoltOffset, null, Color.White, toppleAngle, topplePivot, scale, SpriteEffects.None, DrawDepth);
            return true;
        }

        /// <summary>True when its picture is lit in relief as it falls, laid each frame before the sprite batch (PrerenderLight).</summary>
        public bool LitLive => toppleLight != null;

        /// <summary>Lays its picture lit for the turn it has fallen through, once it has started to fall; before the frame's sprite batch begins.</summary>
        public bool PrerenderLight(GraphicsDevice device)
        {
            if (toppleLight == null || toppleWay == null || Broken || Hidden)
            {
                return false;
            }

            toppleLight.Render(device, toppleAngle, false);
            return true;
        }

        /// <summary>Lets go of the picture it lays each frame; the chapter is being rebuilt.</summary>
        public virtual void Dispose()
        {
            toppleLight?.Dispose();
            toppleLight = null;
        }

        private void ToppleTrace(string text)
        {
            Game2x4.Trace?.WriteLine("    " + (Id ?? Intent.ToString()) + " " + text);
        }
    }
}
