using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>
    /// The round half of a pushable: what makes it a rock rather than a box. It rolls under its own
    /// weight, answers to the slope it is standing on, turns as it goes and casts a contact shadow.
    /// Everything a crate and a rock share — gravity, support, stacking, pushing — is in the other half.
    /// </summary>
    public partial class PushableObject
    {
        /// <summary>Pixels per second it rolls by itself, signed. Zero is an ordinary crate.</summary>
        private float rollSpeed;

        /// <summary>True for anything authored to roll. Kept apart from the speed, which gravity may bring to zero at the top of a rise.</summary>
        private readonly bool isRoller;

        //--- Ground covered by a shove, banked until the next update turns the body by it.
        private float pendingTurn;

        /// <summary>Acceleration along a surface, in pixels per second squared.</summary>
        private const float RollGravity = 1400.0f;

        /// <summary>Fastest a rock may roll, so a long hill does not turn it into a bullet.</summary>
        private const float MaxRollSpeed = 420.0f;

        /// <summary>How much speed survives a turn against a wall. A perfect bounce never settles.</summary>
        private const float BounceLoss = 0.35f;

        /// <summary>Below this it is treated as stopped, so a rock does not shuffle for ever.</summary>
        private const float RestSpeed = 12.0f;

        /// <summary>Rolling resistance as a deceleration. Gravity beats it on anything steeper than about six degrees.</summary>
        private const float RollDecel = 150.0f;

        /// <summary>How far either side of its contact point the surface is sampled to find which way is down.</summary>
        private const float SlopeSample = 8.0f;

        /// <summary>False until the thing has been on screen once, so it waits to be found rather than running the chapter alone.</summary>
        private bool awake;

        /// <summary>Height over which the shadow fades out, matching the player's.</summary>
        private const float ShadowFadeHeight = 260.0f;

        /// <summary>Where the ground under it last was, so the shadow stays put while it is in the air.</summary>
        private float shadowGroundY = float.MinValue;

        //--- Sub-pixel roll is banked, or a slow rock is rounded away to nothing every frame.
        private float rollRemainder;

        private int rollTick;

        /// <summary>
        /// Carries a rock along under its own steam. Reuses the push path's wall test, so a rock
        /// climbs the same gentle rises a shoved crate does and turns at anything steeper.
        /// </summary>
        private void Roll(GameTime gameTime)
        {
            if (!isRoller)
            {
                return;
            }

            //--- Asleep until it has been seen once. Otherwise a rock authored far down the chapter has
            //--- already rolled away, or run into whatever was next to it, long before the player
            //--- arrives — the world updates whether or not anyone is looking at it. Once woken it
            //--- keeps running off-screen, so it does not politely stop the moment you turn away.
            if (!awake)
            {
                awake = ActiveInScreen;
                return;
            }

            float elapsed = Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds);

            //--- Under --trace, so where a rock went and how fast can be read off a run nobody watched.
            if (Game2x4.Trace != null && ++rollTick % 20 == 0)
            {
                Game2x4.Trace.WriteLine("    " + (Id ?? "roller") + " at " + ((int)position.X) + "," + ((int)position.Y)
                    + ", rolling " + rollSpeed.ToString("F0") + (support == null ? ", unsupported" : string.Empty));
            }

            //--- Held, it goes only where his hands take it, and is at rest when he lets go.
            if (Player != null && ReferenceEquals(Player.Gripped, this))
            {
                rollSpeed = 0.0f;
                rollRemainder = 0.0f;
                return;
            }

            ApplySlopeGravity(elapsed);
            ApplyRollingDrag(elapsed);

            //--- Banked rather than dropped: the collider is an int, so a slow rock would otherwise
            //--- be rounded away to nothing every frame and never move at all.
            rollRemainder += rollSpeed * elapsed;

            int dx = (int)rollRemainder;
            rollRemainder -= dx;

            if (dx == 0)
            {
                return;
            }

            float target = position.X + dx;

            //--- Rails, if the level bothered to give it any, turn it rather than stopping it dead.
            if (maxX > minX && (target < minX || target > maxX))
            {
                rollSpeed = -rollSpeed;
                return;
            }

            if (IsBlocked(target))
            {
                //--- One ball into another hands it most of its speed, as on a billiard table, and keeps a little.
                PushableObject struck = blocker;
                if (struck != null && struck.isRoller && !struck.hanging && !struck.Hidden)
                {
                    struck.rollSpeed = rollSpeed * 0.85f;
                    struck.awake = true;
                    rollSpeed *= 0.15f;
                    if (Math.Abs(rollSpeed) < RestSpeed)
                    {
                        rollSpeed = 0.0f;
                    }

                    return;
                }

                //--- Turned, and most of the speed is lost in the turn. A perfect bounce left a rock
                //--- wedged against a face steeper than it can climb, flipping at full speed every
                //--- frame; bleeding it away lets it come to rest instead. Gravity can still start it
                //--- again if it is resting on a slope.
                rollSpeed *= -BounceLoss;

                if (Math.Abs(rollSpeed) < RestSpeed)
                {
                    rollSpeed = 0.0f;
                }

                return;
            }

            position.X = (float)Math.Round(target);

            if (stepUp > 0)
            {
                position.Y -= stepUp;
                fallSpeed = 0.0f;
            }
            else if (!RiseOntoContact())
            {
                //--- Downhill, follow the surface. A fast rock covers more ground in a frame than the
                //--- 4px settle window allows, so on a steep face it ends up under the surface — and
                //--- the landing search only accepts ground at or below it, so it could never land
                //--- again and fell through the world. Allowed a drop the size of the step it took.
                FollowGroundDown(Math.Abs(dx) + SettleReach);
            }

        }

        /// <summary>Lifts a rock onto the ground at its contact point. The wall test reads the leading edge, so a crest passing under its middle was never climbed and the rock sank into it.</summary>
        private bool RiseOntoContact()
        {
            Rectangle here = CollisionRectangle;
            level.QuerySolids(here, neighbours);

            int rise = 0;

            for (int i = 0; i < neighbours.Count; i++)
            {
                StillObject other = neighbours[i];
                int top;

                if (ReferenceEquals(other, this) || !other.IsSolid || !TryGroundY(other, here, out top, here.Bottom - StepHeight))
                {
                    continue;
                }

                if (top < here.Bottom && top >= here.Bottom - StepHeight)
                {
                    rise = Math.Max(rise, here.Bottom - top);
                }
            }

            if (rise == 0)
            {
                return false;
            }

            position.Y -= CeilingClearance(rise);
            fallSpeed = 0.0f;
            return true;
        }

        /// <summary>
        /// Re-acquires the ground under the body after a horizontal move, for drops up to a reach.
        /// Searches rather than following the old support, because a body that outran its support
        /// has already been handed back to gravity and has none to follow.
        /// </summary>
        private void FollowGroundDown(int reach)
        {
            Rectangle here = CollisionRectangle;
            Rectangle probe = here;
            probe.Height += reach;

            level.QuerySolids(probe, neighbours);

            int landing = int.MaxValue;
            StillObject found = null;

            for (int i = 0; i < neighbours.Count; i++)
            {
                StillObject other = neighbours[i];

                if (ReferenceEquals(other, this) || !other.IsSolid)
                {
                    continue;
                }

                int top;
                if (!TryGroundY(other, probe, out top, here.Bottom))
                {
                    continue;
                }

                if (top >= here.Bottom && top < landing)
                {
                    landing = top;
                    found = other;
                }
            }

            if (found == null || landing - here.Bottom > reach)
            {
                return;
            }

            position.Y += landing - here.Bottom;
            fallSpeed = 0.0f;
            support = found;
        }

        /// <summary>
        /// Gravity along whatever surface it is sitting on, so a rock runs away downhill and dies
        /// going up. Sampled either side of its middle: the surface solver reports an angle without
        /// a sign, and which way is downhill is the whole question.
        /// </summary>
        private void ApplySlopeGravity(float elapsed)
        {
            ISurfaced surfaced = support as ISurfaced;

            if (surfaced == null)
            {
                return;
            }

            //--- A short span about its contact point, not across its whole width. A ball touches at
            //--- one point and feels the slope there; sampling its edges let a body straddling a sharp
            //--- step read the face beside it as its own ground and jitter against it. It is also the
            //--- right test for tipping: a ball goes over a lip when its middle passes the lip.
            float middle = CollisionRectangle.Center.X;
            float uphill;
            float downhill;

            float floor = CollisionRectangle.Bottom - StepHeight;

            if (!TryHighestSurfaceY(surfaced, middle - SlopeSample, floor, out uphill)
                || !TryHighestSurfaceY(surfaced, middle + SlopeSample, floor, out downhill))
            {
                return;
            }

            //--- A sample past the end of the line its middle is on reads the ground far below: a drop, which it goes over only once its middle has passed.
            float contact;
            if (TryHighestSurfaceY(surfaced, middle, floor, out contact))
            {
                uphill = uphill - contact > StepHeight ? contact : uphill;
                downhill = downhill - contact > StepHeight ? contact : downhill;
            }

            //--- Lower on this screen means larger Y, so a positive gradient falls away to the right.
            float gradient = (downhill - uphill) / (SlopeSample * 2.0f);

            rollSpeed = MathHelper.Clamp(rollSpeed + (RollGravity * gradient * elapsed), -MaxRollSpeed, MaxRollSpeed);
        }

        /// <summary>Rolling resistance, so a rock trapped in a hollow runs down instead of rocking for ever.</summary>
        private void ApplyRollingDrag(float elapsed)
        {
            if (support == null || rollSpeed == 0.0f)
            {
                return;
            }


            //--- A constant deceleration, not a fraction of the speed, and not divided by the weight.
            //--- Rolling resistance is a force proportional to weight, and dividing by that same weight
            //--- to get an acceleration cancels it: a heavy rock and a light one slow at the same rate.
            //--- It also actually stops. A decay proportional to speed only ever approaches zero, so a
            //--- body trapped in a hollow — where gravity keeps handing it back what it lost — rocked
            //--- there for ever, and the heavier it was the longer it took.
            float lost = RollDecel * elapsed;

            if (Math.Abs(rollSpeed) <= lost + RestSpeed)
            {
                rollSpeed = 0.0f;
                return;
            }

            rollSpeed -= Math.Sign(rollSpeed) * lost;
        }


        /// <summary>Topmost surface line of a sloped object at one x, across all the strips it carries.</summary>
        private static bool TryHighestSurfaceY(ISurfaced surfaced, float x, float notAbove, out float y)
        {
            y = float.MaxValue;
            bool found = false;

            for (int i = 0; i < surfaced.Surfaces.Count; i++)
            {
                float candidate;
                float slope;

                //--- Only what the body could be standing on. A piece may carry a line floating far
                //--- overhead, and reading that as the ground under one of the two samples invented a
                //--- cliff: gravity then drove the body sideways for ever, in a hollow it never left.
                if (SurfaceSolver.TryGetSurfaceY(surfaced.Surfaces[i], x, out candidate, out slope, notAbove) && candidate >= notAbove && candidate < y)
                {
                    y = candidate;
                    found = true;
                }
            }

            return found;
        }

        /// <summary>
        /// Turns the drawn rock by the distance it just covered. A wheel of this radius rolling
        /// without slipping, which is all the eye asks of it.
        /// </summary>
        private void Turn(float dx)
        {
            float radius = CollisionRectangle.Width / 2.0f;

            if (radius > 0.0f)
            {
                rotation += dx / radius;
            }
        }

        /// <summary>Drawn about its middle rather than its corner, or a turning rock swings around one edge.</summary>
        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            if (isRoller && wheel == null)
            {
                DrawShadow(spriteBatch);

                Texture2D picture = Picture;
                Vector2 middle = new Vector2(picture.Width / 2.0f, picture.Height / 2.0f);
                ReliefPicture lit = RollerRelief;

                if (lit?.Picture != null)
                {
                    spriteBatch.Draw(lit.Picture, position + (middle * scale) + JoltOffset, null, Color.White, rotation, middle * lit.Density, scale / lit.Density,
                        SpriteEffects.None, DrawDepth);
                    return;
                }

                spriteBatch.Draw(picture, position + (middle * scale) + JoltOffset, null, Color.White, rotation, middle, scale, SpriteEffects.None, DrawDepth);
                return;
            }

            DrawRope(spriteBatch);
            DrawTie(spriteBatch);
            if (hanging && swayAngle != 0.0f && rope.HasValue && !Hidden)
            {
                //--- Swinging, it turns about the rope's top, not its own foot.
                Vector2 pivot = (rope.Value - position) / scale;
                spriteBatch.Draw(Texture, rope.Value + JoltOffset, null, Tint * Presence, swayAngle, pivot, scale, SpriteEffects.None, DrawDepth);
                return;
            }

            DrawSkin(spriteBatch);
            if (rotation == 0.0f)
            {
                base.Draw(gameTime, spriteBatch);
                DrawWheel(spriteBatch);
                return;
            }

            //--- A box leans on its base rather than turning about its middle, which would bury one
            //--- half of it in the hill and lift the other off it.
            Vector2 foot = new Vector2(Texture.Width / 2.0f, Texture.Height);

            spriteBatch.Draw(Texture, position + (foot * scale) + JoltOffset, null, Color.White, rotation, foot, scale, SpriteEffects.None, DrawDepth);
            DrawWheel(spriteBatch);
        }

        /// <summary>
        /// The liana it is tied off with (Fabio, 2026-12-12: "rope to cut cannot be seen"): sagging from the stake up to the body while it
        /// hangs; once untied, its end lies slack down the stake and on the ground. Drawn with a rope's strand, link by link.
        /// </summary>
        private void DrawTie(SpriteBatch spriteBatch)
        {
            if (!tie.HasValue || tieStrand == null || Hidden)
            {
                return;
            }

            Vector2 a = tie.Value;
            if (hanging)
            {
                Vector2 at = position + (tieAt * scale);
                if (swayAngle != 0.0f && rope.HasValue)
                {
                    at = rope.Value + Vector2.Transform(at - rope.Value, Matrix.CreateRotationZ(swayAngle));
                }

                float sag = Vector2.Distance(a, at) * 0.08f;
                Vector2 dip = ((a + at) * 0.5f) + new Vector2(0.0f, sag);
                for (int i = 0; i < TieLinks; i++)
                {
                    DrawStrand(spriteBatch, Bezier(a, dip, at, i / (float)TieLinks), Bezier(a, dip, at, (i + 1) / (float)TieLinks));
                }

                return;
            }

            //--- Let go: the end hangs down the stake and lies a little way along the ground, frayed where it was worked loose.
            Vector2[] slack = { a, a + new Vector2(-4.0f, 22.0f), a + new Vector2(2.0f, 46.0f), a + new Vector2(18.0f, 58.0f), a + new Vector2(40.0f, 60.0f) };
            for (int i = 0; i < slack.Length - 1; i++)
            {
                DrawStrand(spriteBatch, slack[i], slack[i + 1]);
            }

            Texture2D line = CommonTextures.EmptyTexture4Line;
            Vector2 end = slack[slack.Length - 1];
            for (int k = -1; k <= 1; k++)
            {
                spriteBatch.Draw(line, end, null, new Color(38, 30, 22) * Presence, k * 0.4f, new Vector2(0.0f, 0.5f), new Vector2(8.0f, 1.2f), SpriteEffects.None, DrawDepth + 0.001f);
            }
        }

        /// <summary>Links in a tie's sag: enough that the bends never show.</summary>
        private const int TieLinks = 12;

        private static Vector2 Bezier(Vector2 a, Vector2 b, Vector2 c, float t)
        {
            float u = 1.0f - t;
            return (u * u * a) + (2.0f * u * t * b) + (t * t * c);
        }

        /// <summary>One link of the tie, the strand's art turned along it as a rope draws its sections.</summary>
        private void DrawStrand(SpriteBatch spriteBatch, Vector2 from, Vector2 to)
        {
            Vector2 leg = to - from;
            float span = leg.Length();
            if (span < 0.5f)
            {
                return;
            }

            float lean = (float)Math.Atan2(leg.Y, leg.X) - MathHelper.PiOver2;
            Vector2 hold = new Vector2(tieStrand.Width * 0.5f, 0.0f);
            spriteBatch.Draw(tieStrand, from + JoltOffset, null, Color.White * Presence, lean, hold, new Vector2(1.0f, (span + 1.5f) / tieStrand.Height), SpriteEffects.None,
                DrawDepth + 0.001f);
        }

        /// <summary>Its rope: taut to the middle of its top while it hangs, swinging with it; once parted, a frayed stub hanging still.</summary>
        private void DrawRope(SpriteBatch spriteBatch)
        {
            Texture2D line = CommonTextures.EmptyTexture4Line;
            if (!rope.HasValue || line == null || Broken)
            {
                return;
            }

            Vector2 top = rope.Value;
            Vector2 end;
            if (hanging)
            {
                Vector2 tie = position + new Vector2(Texture.Width * scale * 0.5f, 0.0f) - top;
                end = top + Vector2.Transform(tie, Matrix.CreateRotationZ(swayAngle));
            }
            else
            {
                end = top + new Vector2(0.0f, 46.0f);
            }

            Vector2 along = end - top;
            spriteBatch.Draw(line, top, null, new Color(38, 30, 22) * Presence, (float)Math.Atan2(along.Y, along.X), new Vector2(0.0f, 0.5f),
                new Vector2(along.Length(), 3.0f), SpriteEffects.None, DrawDepth + 0.001f);
            if (!hanging)
            {
                //--- The parted end, a few strands spread.
                for (int k = -1; k <= 1; k++)
                {
                    spriteBatch.Draw(line, end, null, new Color(38, 30, 22) * Presence, MathHelper.PiOver2 + (k * 0.35f), new Vector2(0.0f, 0.5f),
                        new Vector2(10.0f, 1.5f), SpriteEffects.None, DrawDepth + 0.001f);
                }
            }
        }

        /// <summary>True when a skin is laid on its body as it turns, or its round picture is lit in relief.</summary>
        public bool HasSkin => skin != null || relief != null;

        /// <summary>Lets go of the pictures it lays each frame: its skin and its reliefs; the chapter is being rebuilt.</summary>
        public override void Dispose()
        {
            base.Dispose();
            skin?.Dispose();
            relief?.Dispose();
            crackedRelief?.Dispose();
        }

        /// <summary>The round body's picture lit in relief, the cracked one once it is cracked.</summary>
        private ReliefPicture RollerRelief => Cracked != null && ReferenceEquals(Picture, Cracked) ? crackedRelief : relief;

        /// <summary>Lays its skin on its body for the angle its end has turned, and its round picture lit; before the frame's sprite batch begins.</summary>
        public void RenderSkin(GraphicsDevice device)
        {
            if (Presence <= 0.0f || Broken)
            {
                return;
            }

            skin?.Render(device, wheelTurn);
            if (isRoller)
            {
                RollerRelief?.Render(device, rotation, false);
            }
        }

        /// <summary>Its skin as laid this frame (RenderSkin), under its picture, which holds only what stays still as it turns: its contour.</summary>
        private void DrawSkin(SpriteBatch spriteBatch)
        {
            if (skin?.Picture == null || Presence <= 0.0f || Hidden)
            {
                return;
            }

            Vector2 foot = new Vector2(Texture.Width / 2.0f, Texture.Height);
            float k = skin.Density;
            spriteBatch.Draw(skin.Picture, position + (foot * scale) + JoltOffset, null, Tint * Presence, rotation, foot * k, scale / k, SpriteEffects.None,
                Math.Min(1.0f, DrawDepth + (Depths.Part * 0.5f)));
        }

        /// <summary>A cart's wheels over its body at their hubs, leaning with the body, turned by the ground it has covered.</summary>
        private void DrawWheel(SpriteBatch spriteBatch)
        {
            if (wheel == null || Presence <= 0.0f)
            {
                return;
            }

            Vector2 foot = new Vector2(Texture.Width / 2.0f, Texture.Height);
            Vector2 middle = new Vector2(wheel.Width / 2.0f, wheel.Height / 2.0f);

            foreach (Vector2 at in wheelsAt)
            {
                Vector2 hub = position + (foot * scale) + Vector2.Transform((at - foot) * scale, Matrix.CreateRotationZ(rotation)) + JoltOffset;
                spriteBatch.Draw(wheel, hub, null, Tint * Presence, wheelTurn, middle, scale, SpriteEffects.None, Math.Max(0.0f, DrawDepth - Depths.Part));
            }
        }

        /// <summary>
        /// The same contact shadow the player casts, on whatever it is resting on. It fades and
        /// shrinks with height so a rock in the air still reads as being over a spot on the ground.
        /// </summary>
        private void DrawShadow(SpriteBatch spriteBatch)
        {
            if (Game2x4.DropShadow == null || shadowGroundY <= float.MinValue)
            {
                return;
            }

            float height = shadowGroundY - CollisionRectangle.Bottom;
            float away = MathHelper.Clamp(height / ShadowFadeHeight, 0.0f, 1.0f);

            float shadowScale = CollisionRectangle.Width / (float)Game2x4.DropShadow.Width * MathHelper.Lerp(1.0f, 0.55f, away);
            float alpha = MathHelper.Lerp(0.5f, 0.15f, away);

            float width = Game2x4.DropShadow.Width * shadowScale;
            float shadowHeight = Game2x4.DropShadow.Height * shadowScale;

            Vector2 where = new Vector2(
                CollisionRectangle.Center.X - (width * 0.5f),
                shadowGroundY - (shadowHeight * 0.5f));

            //--- Same depth the player's uses: over the ground, under the body.
            spriteBatch.Draw(Game2x4.DropShadow, where, null, Color.Black * alpha, 0, Vector2.Zero, shadowScale, SpriteEffects.None, 0.0505f);
        }

        /// <summary>Pushing only works from the ground, so a body cannot shove a crate in mid-air.</summary>
    }
}
