using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    public class SlopedObject : StillObject, ISurfaced
    {
        private readonly Level Level;
        public List<Surface> Surfaces { get; private set; }

        public SlopedObject(Texture2D textureImage, Vector2 position, List<SurfaceModel> surfaces, float scale, UserControlledSprite player, Level level)
            : base(textureImage, position, scale, player, Intent.Sloped)
        {
            this.Level = level;
            this.Surfaces = new List<Surface>();
            surfaces.ForEach(
                s =>
                {
                    var surface = new Surface();

                    for (int i = 0; i < s.Vertices.Count - 1; i++)
                    {
                        //--- Scaled with the art it was traced off. Surfaces used to be taken raw, so a
                        //--- piece drawn at any scale but 1 had its collision line drift away from its
                        //--- own picture; every sloped piece in the game was Scale 1, which is exactly
                        //--- why nobody had met it. Multiplying by 1 leaves all of them untouched.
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
            if (!this.ActiveInScreen || !this.IsSolid || !CollisionRectangle.Intersects(sprite.CollisionRectangle))
            {
                return;
            }

            foreach (var surface in this.Surfaces)
            {
                if (axis == CollisionAxis.Horizontal)
                {
                    SurfaceSolver.ResolveHorizontal(sprite, surface);
                }
                else
                {
                    SurfaceSolver.ResolveVertical(sprite, surface);
                }
            }
        }
    }
}
