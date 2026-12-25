using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Audio;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services;

namespace PMGuanabo2x4
{
    /// <summary>What clear water needs from the chapter: the bodies that move its surface, and its pass after the world.</summary>
    public partial class Level
    {
        //--- Like the depth props, out of the solids: a fall is never in the way.
        private readonly List<FallsObject> falls = new List<FallsObject>();

        /// <summary>One roar for every fall in the chapter, as loud as the nearest one is.</summary>
        private SoundEffectInstance roar;

        /// <summary>Asked for once a chapter: with sound off it never comes, and asking every frame would say so every frame.</summary>
        private bool roarAsked;

        /// <summary>Ties each fall on the line to the water its foot pours into. After the world is built.</summary>
        private void TieFalls()
        {
            for (int i = 0; i < falls.Count; i++)
            {
                falls[i].PoursInto(WaterAt(falls[i].Foot));
            }
        }

        private void UpdateFalls(float elapsed)
        {
            float loudest = 0.0f;
            float pan = 0.0f;
            Vector2 him = Player.CollisionRectangle.Center.ToVector2();

            for (int i = 0; i < falls.Count; i++)
            {
                falls[i].Update(elapsed, CameraVector);

                Rectangle at = falls[i].Apparent(CameraVector);
                float away = Math.Max(0.0f, Math.Max(at.Left - him.X, him.X - at.Right));
                float near = MathHelper.Clamp(1.0f - (away / 1100.0f), 0.0f, 1.0f);
                float loud = falls[i].Shown ? near * near * (falls[i].Depth < 1.0f ? 0.5f + (0.5f * falls[i].Depth) : 1.0f) * 0.7f : 0.0f;

                if (loud > loudest)
                {
                    loudest = loud;
                    pan = MathHelper.Clamp((at.Center.X - him.X) / 700.0f, -1.0f, 1.0f) * 0.6f;
                }
            }

            if (loudest > 0.01f && roar == null && !roarAsked)
            {
                roarAsked = true;
                roar = AudioManager.Loop("Roar");

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    the roar of the falls " + (roar != null ? "starts" : "cannot play"));
                }
            }

            if (roar != null)
            {
                roar.Volume = loudest;
                roar.Pan = pan;
            }
        }

        private void StopRoar()
        {
            roar?.Stop();
            roar?.Dispose();
            roar = null;
            roarAsked = false;
        }

        /// <summary>Inside the world batch: a fall behind at its depth among the behind props, one on the line just in front of the ground.</summary>
        private void DrawFallsBehind(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < falls.Count; i++)
            {
                if (!falls[i].Front)
                {
                    //--- Its own depth, settled at load (SettleDepths).
                    DrawFall(spriteBatch, falls[i], falls[i].DrawAt);
                }
            }
        }

        /// <summary>A fall he walks behind, over him, in the pass with the near lips.</summary>
        private void DrawFallsInFront(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < falls.Count; i++)
            {
                if (falls[i].Front)
                {
                    DrawFall(spriteBatch, falls[i], FallInFront);
                }
            }
        }

        /// <summary>The front pass draws in order; this only keeps the sheet's layers above zero, where a sprite batch clips.</summary>
        private const float FallInFront = 0.01f;

        /// <summary>The depth a fall behind asks the ledger for: at its depth among the behind props, or just in front of the ground on the line.</summary>
        private float FallWants(FallsObject fall)
        {
            return fall.Depth < 1.0f ? BehindDepth(fall.Depth) - 0.0005f : FallOnLine;
        }

        /// <summary>In front of the ground band (0.14) and behind what stands on it.</summary>
        private const float FallOnLine = 0.132f;

        private void DrawFall(SpriteBatch spriteBatch, FallsObject fall, float depth)
        {
            if (!fall.Shown)
            {
                return;
            }

            Rectangle at = fall.Apparent(CameraVector);
            at.Inflate(80, 120);

            if (!at.Intersects(ViewWorld))
            {
                return;
            }

            fall.Draw(spriteBatch, CameraVector, depth, haze, HazeStrengthNow, Game2x4.Water?.Streaks, Game2x4.Water?.Dot, Game2x4.Water?.Bar);
        }

        /// <summary>Him, every crate or log and every stone in flight or lying, that overlaps the area.</summary>
        public void WaterBodies(Rectangle area, List<KeyValuePair<object, Rectangle>> into)
        {
            into.Clear();

            if (Player != null && !Player.IsDead() && Player.CollisionRectangle.Intersects(area))
            {
                into.Add(new KeyValuePair<object, Rectangle>(Player, Player.CollisionRectangle));
            }

            for (int i = 0; i < StillObjects.Count; i++)
            {
                if (StillObjects[i] is PushableObject body && !body.Broken && !body.Hidden && body.CollisionRectangle.Intersects(area))
                {
                    into.Add(new KeyValuePair<object, Rectangle>(body, body.CollisionRectangle));
                }
            }

            for (int i = 0; i < stones.Count; i++)
            {
                Rectangle box = StoneBox(stones[i]);

                if (box.Intersects(area))
                {
                    into.Add(new KeyValuePair<object, Rectangle>(stones[i], box));
                }
            }
        }

        /// <summary>After the world and before anything nearer, so what stands in the water is seen through it.</summary>
        private void DrawClearWater(GameTime gameTime, SpriteBatch spriteBatch, Vector2 kick)
        {
            if (Game2x4.Water == null || waters.Count == 0)
            {
                return;
            }

            Vector2 offset = new Vector2(-cameraPosition + kick.X, -cameraY + kick.Y);

            //--- Drawn back, a world point lands at its position times the zoom plus this.
            if (zoom < 1.0f)
            {
                Matrix world = WorldTransform(kick);
                offset = new Vector2(world.M41, world.M42);
            }

            Game2x4.Water.Draw(GraphicsDevice, spriteBatch, waters, offset, Chapter.Light, zoom);
            Game2x4.Water.Restore(GraphicsDevice, spriteBatch, WorldTransform(kick), batch => DrawTerrainOverWater(gameTime, batch));
        }

        /// <summary>True when a body of water other than this one holds the point: where a pool drawn out to its bank must stop.</summary>
        public bool OtherWaterAt(float x, float y, WaterObject except)
        {
            for (int i = 0; i < waters.Count; i++)
            {
                if (!ReferenceEquals(waters[i], except) && !waters[i].Hidden && waters[i].CollisionRectangle.Contains((int)x, (int)y))
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>The ground's pictures that reach into a clear body of water on the frame: what the water is put behind.</summary>
        private void DrawTerrainOverWater(GameTime gameTime, SpriteBatch batch)
        {
            for (int i = 0; i < StillObjects.Count; i++)
            {
                StillObject ground = StillObjects[i];
                if (!(ground is SlopedObject) || !ground.ActiveInScreen || !ground.Visible || ground.Hidden)
                {
                    continue;
                }

                Rectangle seen = new Rectangle((int)ground.Position.X, (int)ground.Position.Y, (int)(ground.Texture.Width * ground.DrawScale), (int)(ground.Texture.Height * ground.DrawScale));
                for (int k = 0; k < waters.Count; k++)
                {
                    Rectangle pool = waters[k].CollisionRectangle;
                    pool.Inflate(300, 240);
                    if (waters[k].Clear && !waters[k].Hidden && pool.Intersects(seen))
                    {
                        ground.Draw(gameTime, batch);
                        break;
                    }
                }
            }
        }
    }
}
