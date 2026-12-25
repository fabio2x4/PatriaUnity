using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Events;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    public class SlopedMovingObject : StillObject, IMotorised, ISurfaced, IYieldsToLoad
    {
        private readonly Level Level;
        public List<Surface> Surfaces { get; private set; }
        public Vector2 Speed { get; set; }
        public bool ActiveForMotion { get; set; }
        private int Left;
        private int Right;
        private int Top;
        private int Bottom;

        public SlopedMovingObject(Texture2D textureImage, Vector2 position, Vector2 speed, Point displacementTo, List<SurfaceModel> surfaces, float scale, UserControlledSprite player, Level level, bool active = false)
            : base(textureImage, position, scale, player, Intent.SlopedMoving)
        {
            this.Level = level;
            this.Surfaces = new List<Surface>();
            surfaces.ForEach(
                s =>
                {
                    var surface = new Surface();

                    for (int i = 0; i < s.Vertices.Count - 1; i++)
                    {
                        //--- Scaled with the art, for the same reason SlopedObject does it.
                        var pointA = position + (s.Vertices[i] * scale);
                        var pointB = position + (s.Vertices[i + 1] * scale);

                        if (pointA.X < surface.MinX || !surface.Lines.Any())
                        {
                            surface.MinX = pointA.X;
                        }

                        if (pointB.X > surface.MaxX || !surface.Lines.Any())
                        {
                            surface.MaxX = pointB.X;
                        }

                        surface.Lines.Add(new Line(pointA, pointB));
                    }

                    this.Surfaces.Add(surface);
                });

            this.Speed = speed;
            this.ActiveForMotion = active;
            Left = (int)Math.Min(position.X, displacementTo.X);
            Right = (int)Math.Max(position.X, displacementTo.X);
            Top = (int)Math.Min(position.Y, displacementTo.Y);
            Bottom = (int)Math.Max(position.Y, displacementTo.Y);
        }

        public override void Update(GameTime gameTime)
        {
            Displacement = Vector2.Zero;

            if (ActiveForMotion)
            {
                float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;
                Vector2 before = Position;

                // Apply velocity.
                var displacement = Speed * elapsed;
                Position += displacement;
                Position = new Vector2((float)Math.Round(Position.X), (float)Math.Round(Position.Y));

                //--- What the platform actually did, which is what a rider must follow.
                Displacement = Position - before;

                foreach (var surf in this.Surfaces)
                {
                    foreach (var line in surf.Lines)
                    {
                        line.PointA += displacement;
                        line.PointA = new Vector2((float)Math.Round(line.PointA.X), (float)Math.Round(line.PointA.Y));

                        line.PointB += displacement;
                        line.PointB = new Vector2((float)Math.Round(line.PointB.X), (float)Math.Round(line.PointB.Y));
                    }
                }

                if (Left != Right && ((CollisionRectangle.X <= Left && Speed.X < 0) || (CollisionRectangle.X >= Right && Speed.X > 0)))
                {
                    Speed *= new Vector2(-1, 1);
                }

                if (Top != Bottom && ((CollisionRectangle.Y <= Top && Speed.Y < 0) || (CollisionRectangle.Y >= Bottom && Speed.Y > 0)))
                {
                    Speed *= new Vector2(1, -1);
                }
            }
        }

        /// <summary>Turns the platform round early, for a load it carries that has run into something.</summary>
        public void TurnBackVertically()
        {
            if (Speed.Y < 0.0f)
            {
                Speed *= new Vector2(1, -1);
            }
        }

        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            if (this.Level.ShowConsole)
            {
                foreach (var surface in Surfaces)
                {
                    foreach (var line in surface.Lines)
                    {
                        float angle = (float)Math.Atan2(line.PointB.Y - line.PointA.Y, line.PointB.X - line.PointA.X);
                        float length = (new Vector2(line.PointB.X, line.PointB.Y) - new Vector2(line.PointA.X, line.PointA.Y)).Length();
                        spriteBatch.Draw(CommonTextures.EmptyTexture4Line, new Vector2(line.PointA.X, line.PointA.Y), null, Color.White, angle, Vector2.Zero, new Vector2(length, 1f), SpriteEffects.None, 0);
                    }
                }
            }
            base.Draw(gameTime, spriteBatch);
        }

        public override void HandleCollisions(Sprite sprite, float elapsed = 0, CollisionAxis axis = CollisionAxis.Both)
        {
            if (!this.ActiveInScreen || !CollisionRectangle.Intersects(sprite.CollisionRectangle))
            {
                return;
            }

            foreach (var surface in this.Surfaces)
            {
                if (axis == CollisionAxis.Horizontal)
                {
                    SurfaceSolver.ResolveHorizontal(sprite, surface);
                }
                else if (SurfaceSolver.ResolveVertical(sprite, surface) && ActiveForMotion)
                {
                    // Carry the rider, as the rectangular platforms do.
                    sprite.Position = new Vector2(
                        sprite.Position.X + (Speed.X * elapsed),
                        sprite.Position.Y + (Speed.Y * elapsed));
                }
            }
        }
    }
}
