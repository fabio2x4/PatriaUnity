using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Services.Presentation
{
    /// <summary>
    /// The crossing of 11 April 1895: six men in the rowboat in silhouette, rowing for the coast through the
    /// rain, the rudder lost, the moon under a cloud, the stones. A cut-out rig posed in code, like the crab.
    /// </summary>
    public sealed class CrossingPicture : IScenePicture
    {
        private static readonly Color Negro = new Color(20, 17, 14);

        private const float SeaY = 540.0f;
        private const float Speed = 70.0f;
        private const float SternX = 430.0f;
        private const float HullLength = 400.0f;
        private const float Waterline = 44.0f;
        private const float StrokeSeconds = 2.4f;

        //--- The sky print raised, so its band of far coast sits high and the boat reads on papel, not on it.
        private const float SkyY = -170.0f;
        private const float OarInboard = 45.0f;

        //--- Hip along the hull from the stern, a hat, an oar. From the diary: "Llevo el remo de proa. Salas
        //--- rema seguido. Paquito Borrero y el General ayudan de popa." Guerra and Marcos del Rosario sit.
        private static readonly (float X, bool Hat, bool Oar)[] Crew =
        {
            (56.0f, true, true), (110.0f, false, true), (172.0f, false, false),
            (228.0f, false, false), (284.0f, false, true), (346.0f, false, true),
        };

        private readonly Texture2D sky;
        private readonly Texture2D hull;
        private readonly Texture2D rudder;
        private readonly Texture2D rower;
        private readonly Texture2D rowerHat;
        private readonly Texture2D oar;
        private readonly Texture2D moon;
        private readonly Texture2D cloudBank;
        private readonly Texture2D shore;
        private readonly Texture2D flat;
        private readonly WaterObject sea;
        private readonly WaterObject[] seas;

        private float clock;
        private float travel;
        private float hullAngle;
        private Vector2 hullCentre;

        private bool rudderLost;
        private Vector2 rudderAt;
        private float rudderTurn;

        private float? moonSince;
        private float? shoreX;

        public CrossingPicture(ContentManager content)
        {
            sky = content.Load<Texture2D>(Level.LayerAsset("0008", "Layer0_0"));
            hull = content.Load<Texture2D>(@"Images\PR076HULL");
            rudder = content.Load<Texture2D>(@"Images\PR077RUDDER");
            rower = content.Load<Texture2D>(@"Images\PR078ROWER");
            rowerHat = content.Load<Texture2D>(@"Images\PR079ROWERHAT");
            oar = content.Load<Texture2D>(@"Images\PR080OAR");
            moon = content.Load<Texture2D>(@"Images\PR081MOON");
            cloudBank = content.Load<Texture2D>(@"Images\PR082CLOUDBANK");
            shore = content.Load<Texture2D>(@"Images\PR083SHORE");

            //--- The water's painter draws with the shared flat texture, which a chapter makes; a scene may come first.
            if (CommonTextures.EmptyTexture4Line == null || CommonTextures.EmptyTexture4Line.IsDisposed)
            {
                CommonTextures.EmptyTexture4Line = new Texture2D(hull.GraphicsDevice, 1, 1, false, SurfaceFormat.Color);
                CommonTextures.EmptyTexture4Line.SetData(new[] { Color.White });
            }

            flat = CommonTextures.EmptyTexture4Line;
            sea = new WaterObject(flat, new WaterObjectModel { Position = new Point(0, (int)SeaY), Size = new Point(Game2x4.DesignWidth + 128, 768 - (int)SeaY + 40), Swell = 11.0f,
                Look = "Clear", Shallow = "#1E5A58", Deep = "#081A1E", SeeDepth = 120.0f, Face = 34.0f, Reflect = 0.7f, Foam = 0.75f }, null, null);
            sea.Rain = 1.0f;
            seas = new[] { sea };
        }

        public void Signal(string name)
        {
            switch (name)
            {
                case "rudder.lost":
                    rudderLost = true;
                    rudderAt = Hull(8.0f, 22.0f) + new Vector2(travel, 0.0f);
                    break;

                case "moon.rises":
                    moonSince = clock;
                    break;

                case "shore":
                    shoreX = travel + Game2x4.DesignWidth - 200.0f;
                    break;
            }
        }

        public void Update(GameTime gameTime)
        {
            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;
            clock += elapsed;
            travel += Speed * elapsed;

            //--- The sea is a window that moves with the boat; its columns stay on their world grid.
            sea.Position = new Vector2(travel - 64.0f, SeaY);
            sea.Update(gameTime);

            //--- The hull rides the drawn surface at stern and bow, so it pitches with the swell under it.
            float stern = sea.SurfaceAt(travel + SternX);
            float bow = sea.SurfaceAt(travel + SternX + HullLength);
            hullAngle = (float)Math.Atan2(bow - stern, HullLength);
            hullCentre = new Vector2(SternX + (HullLength / 2.0f), ((stern + bow) / 2.0f) + 6.0f);

            if (rudderLost)
            {
                rudderAt.Y = sea.SurfaceAt(rudderAt.X) - 18.0f;
                rudderTurn = Math.Min(1.3f, rudderTurn + (elapsed * 0.5f));
            }
        }

        /// <summary>A point given in the hull picture's own pixels, where the pitching hull has it on screen.</summary>
        private Vector2 Hull(float x, float y)
        {
            Vector2 local = new Vector2(x - (HullLength / 2.0f), y - Waterline);
            return hullCentre + Vector2.Transform(local, Matrix.CreateRotationZ(hullAngle));
        }

        public void Draw(SpriteBatch spriteBatch, Rectangle view, Vector2 shake)
        {
            spriteBatch.Begin(SpriteSortMode.Deferred, null, SamplerState.PointClamp, null, null, null, Matrix.CreateTranslation(shake.X, shake.Y, 0.0f) * VirtualScreen.Frame);

            //--- The sky with the far coast along it, barely moving.
            float skyX = -((travel * 0.12f) % sky.Width);
            spriteBatch.Draw(sky, new Vector2(skyX, SkyY), Color.White);
            spriteBatch.Draw(sky, new Vector2(skyX + sky.Width, SkyY), Color.White);

            //--- "La luna asoma, roja, bajo una nube": it comes down out from under the bank.
            if (moonSince.HasValue)
            {
                float t = MathHelper.Clamp((clock - moonSince.Value) / 5.0f, 0.0f, 1.0f);
                float y = MathHelper.Lerp(70.0f, 182.0f, t * t * (3.0f - (2.0f * t)));
                spriteBatch.Draw(moon, new Vector2(930.0f, y), null, Color.White, 0.0f, new Vector2(moon.Width / 2.0f, moon.Height / 2.0f), 1.0f, SpriteEffects.None, 0.0f);
            }

            spriteBatch.Draw(cloudBank, new Vector2(560.0f, 14.0f), null, Color.White, 0.0f, Vector2.Zero, new Vector2(1.0f, 1.3f), SpriteEffects.None, 0.0f);

            //--- The stones they came ashore on, sliding in from the right at the end.
            if (shoreX.HasValue)
            {
                spriteBatch.Draw(shore, new Vector2(shoreX.Value - travel, SeaY - 130.0f), null, Color.White, 0.0f, Vector2.Zero, 1.6f, SpriteEffects.None, 0.0f);
            }

            DrawBoat(spriteBatch);

            //--- The sea last, so the hull's bottom, the oar blades and the lost rudder are seen in it.
            spriteBatch.End();

            if (Game2x4.Water != null)
            {
                Game2x4.Water.Draw(spriteBatch.GraphicsDevice, spriteBatch, seas, new Vector2(shake.X - travel, shake.Y), 0.0f);
                return;
            }

            spriteBatch.Begin(SpriteSortMode.Deferred, null, SamplerState.PointClamp, null, null, null, Matrix.CreateTranslation(shake.X - travel, shake.Y, 0.0f) * VirtualScreen.Frame);
            sea.Draw(null, spriteBatch);
            spriteBatch.End();
        }

        private void DrawBoat(SpriteBatch spriteBatch)
        {
            float stroke = clock * MathHelper.TwoPi / StrokeSeconds;
            Vector2[] shoulders = new Vector2[Crew.Length];

            //--- The men first, so the hull covers them from the hip down.
            for (int i = 0; i < Crew.Length; i++)
            {
                (float x, bool hat, bool rows) = Crew[i];
                float lean = rows ? 0.2f * (float)Math.Sin(stroke) : 0.05f * (float)Math.Sin((stroke * 0.5f) + i);
                Texture2D man = hat ? rowerHat : rower;
                Vector2 hip = Hull(x, 34.0f);
                Vector2 origin = hat ? new Vector2(40.0f, 94.0f) : new Vector2(36.0f, 90.0f);

                spriteBatch.Draw(man, hip, null, Negro, hullAngle + lean, origin, 1.0f, SpriteEffects.None, 0.0f);
                shoulders[i] = hip + Vector2.Transform(new Vector2(-6.0f, -54.0f), Matrix.CreateRotationZ(hullAngle + lean));
            }

            spriteBatch.Draw(hull, hullCentre, null, Negro, hullAngle, new Vector2(HullLength / 2.0f, Waterline), 1.0f, SpriteEffects.None, 0.0f);

            if (!rudderLost)
            {
                spriteBatch.Draw(rudder, Hull(8.0f, 22.0f), null, Negro, hullAngle, new Vector2(9.0f, 4.0f), 1.0f, SpriteEffects.None, 0.0f);
            }
            else
            {
                spriteBatch.Draw(rudder, rudderAt - new Vector2(travel, 0.0f), null, Negro, hullAngle + rudderTurn, new Vector2(18.0f, 30.0f), 1.0f, SpriteEffects.None, 0.0f);
            }

            //--- Oars over the near gunwale, swinging down into the sea; an arm from shoulder to handle.
            for (int i = 0; i < Crew.Length; i++)
            {
                if (!Crew[i].Oar)
                {
                    continue;
                }

                float swing = MathHelper.PiOver2 - 0.5f + (0.5f * (float)Math.Sin(stroke + 0.4f));
                float angle = hullAngle + swing;
                Vector2 pivot = Hull(Crew[i].X - 22.0f, 22.0f);
                Vector2 handle = pivot - (new Vector2((float)Math.Cos(angle), (float)Math.Sin(angle)) * OarInboard);

                spriteBatch.Draw(oar, pivot, null, Negro, angle, new Vector2(48.0f, 8.0f), 1.0f, SpriteEffects.None, 0.0f);
                Limb(spriteBatch, shoulders[i], handle, 7.0f);
            }
        }

        private void Limb(SpriteBatch spriteBatch, Vector2 from, Vector2 to, float width)
        {
            Vector2 along = to - from;
            spriteBatch.Draw(flat, from, null, Negro, (float)Math.Atan2(along.Y, along.X), new Vector2(0.0f, 0.5f), new Vector2(along.Length(), width), SpriteEffects.None, 0.0f);
        }
    }
}
