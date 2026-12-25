using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Particles
{
    public class ParticleEngineBuilder
    {
        //--- Textures
        public static Texture2D RainDrop;
        public Texture2D Smoke;
        public Texture2D Steam;
        public List<Texture2D> ExplosionGroovyShapes;
        public List<Texture2D> ExplosionIrregularShapes;
        public List<Texture2D> ExplosionColors;

        public ParticleEngineBuilder(ContentManager Content)
        {
            //--- The legacy drop is a grey strip, which is what rain made of it looked like. PR010DROP is
            //--- a plain papel streak with no key line, so the engine tint decides what ink it falls in.
            RainDrop = Content.Load<Texture2D>(@"Images\PR010DROP");
            Smoke = Content.Load<Texture2D>(@"Images\0002PE\11SMK");
            Steam = Content.Load<Texture2D>(@"Images\0002PE\12STEAM");
            ExplosionGroovyShapes = new List<Texture2D>(){ Content.Load<Texture2D>(@"Images\0002PE\00BONE"),
                Content.Load<Texture2D>(@"Images\0002PE\00STAR"), Content.Load<Texture2D>(@"Images\0002PE\00CRCL"),
                Content.Load<Texture2D>(@"Images\0002PE\00SPLT"), Content.Load<Texture2D>(@"Images\0002PE\00NRVN"),
                Content.Load<Texture2D>(@"Images\0002PE\00TRNG")
            };
            ExplosionIrregularShapes = new List<Texture2D>(){ Content.Load<Texture2D>(@"Images\0002PE\00SHP1"),
                Content.Load<Texture2D>(@"Images\0002PE\00SHP2"), Content.Load<Texture2D>(@"Images\0002PE\00SHP3"),
                Content.Load<Texture2D>(@"Images\0002PE\00SHP4")
            };
            ExplosionColors = new List<Texture2D>(){ Content.Load<Texture2D>(@"Images\0002PE\01CLRBLD"),
            Content.Load<Texture2D>(@"Images\0002PE\01CLRBLD2"), Content.Load<Texture2D>(@"Images\0002PE\01CLRFIR"),
            Content.Load<Texture2D>(@"Images\0002PE\01CLRFIR2"), Content.Load<Texture2D>(@"Images\0002PE\01CLRFIR3"),
            Content.Load<Texture2D>(@"Images\0002PE\01CLRPLT"), Content.Load<Texture2D>(@"Images\0002PE\01CLRDST")};
        }

        /// <summary>Shapes an emitter draws from, one set per named shape.</summary>
        public List<Texture2D> ShapesFor(ParticleShape shape)
        {
            switch (shape)
            {
                case ParticleShape.Rain:
                    return new List<Texture2D>() { RainDrop };

                case ParticleShape.Groovy:
                    return ExplosionGroovyShapes;

                case ParticleShape.Irregular:
                    return ExplosionIrregularShapes;

                case ParticleShape.Colors:
                    return ExplosionColors;

                case ParticleShape.Steam:
                    return new List<Texture2D>() { Steam };

                default:
                    return new List<Texture2D>() { Smoke };
            }
        }

        /// <summary>Builds an emitter from level data. Timeless runs all chapter; otherwise it emits for DurationMs and dies.</summary>
        public ParticleEngine_Emitter FromModel(EmitterModel model, bool timeless)
        {
            List<Texture2D> shapes = ShapesFor(model.Shape);
            int duration = Math.Max(1, model.DurationMs);

            ParticleEngine_Emitter emitter = timeless
                ? new ParticleEngine_Emitter(shapes, duration, ParticleEngineLifeTimeMode.Timeless)
                : new ParticleEngine_Emitter(shapes, model.Position, duration);

            emitter.Position = model.Position;
            emitter.RandomEmissionInterval = Range(model.Interval);
            emitter.ParticleVelocityX = Range(model.VelocityX);
            emitter.ParticleVelocityY = Range(model.VelocityY);
            emitter.ParticleRotation = Range(model.Rotation);
            emitter.RotationSpeed = Range(model.RotationSpeed);
            emitter.Opacity = model.Opacity;
            emitter.Acceleration = model.Acceleration;
            emitter.Drag = model.Drag;
            emitter.ParticleFader = new ParticleEngine_Fader(model.FadeIn, model.FadeOut, model.FadeDelayMs);
            emitter.ParticleScaler = new ParticleEngine_Scaler(
                model.ScaleFrom,
                model.ScaleTo,
                model.ScaleStartMs,
                model.ScaleEndMs > 0 ? model.ScaleEndMs : duration);

            return emitter;
        }

        private static MinMax4Rnd Range(RangeModel range)
        {
            return new MinMax4Rnd(range.Min, range.Max);
        }

        //--- Rain
        /// <summary>One curtain of rain: far is short and faint, near is long and dark, and pale is near in papel for dark ground.</summary>
        public static ParticleEngine_Emitter Build_Rain_ParticleEngine(float hard = 1.0f, bool near = true, bool pale = false)
        {
            hard = MathHelper.Clamp(hard, 0.05f, 1.0f);

            //--- Wide on the windward side, since a raked drop drifts 200px downwind on its way down.
            Rectangle sky = new Rectangle(-280, -150, Game2x4.DesignWidth + 280, 80);

            ParticleEngine_Emitter rain = new ParticleEngine_Emitter(new List<Texture2D>() { RainDrop }, sky, near ? 1100 : 1700);
            rain.LifeTimeMode = ParticleEngineLifeTimeMode.Timeless;
            rain.EngineType = ParticleEngineType.Rain;

            //--- Milliseconds between drops; the emitter makes up whole frames at a time, so a fraction is a downpour.
            double gap = (near ? (pale ? 6.0d : 5.5d) : 3.2d) / hard;
            rain.RandomEmissionInterval = new MinMax4Rnd(gap * 0.6d, gap * 1.4d);

            //--- x a quarter of y: fourteen degrees, a storm off the sea.
            rain.ParticleVelocityY = near ? new MinMax4Rnd(18.0f, 22.0f) : new MinMax4Rnd(10.0f, 12.5f);
            rain.ParticleVelocityX = near ? new MinMax4Rnd(4.5f, 5.5f) : new MinMax4Rnd(2.5f, 3.1f);

            //--- The drop is drawn along its own fall, so the rake and the velocity have to agree.
            rain.ParticleRotation = new MinMax4Rnd(-14);
            rain.RotationSpeed = new MinMax4Rnd(0f);

            rain.ParticleFader = new ParticleEngine_Fader(false, true, near ? 900 : 1400);
            rain.ParticleScaler = new ParticleEngine_Scaler(false, 1.0f);

            //--- About a frame and a half of its own fall long: shorter than one frame's fall, a drop strobes as confetti.
            rain.Stretch = near ? new Vector2(0.35f, 1.6f) : new Vector2(0.25f, 0.8f);
            rain.StretchSpread = 0.3f;

            //--- Key ink reads on the sky, papel on the land and sea; far turquesa on both.
            rain.Tint = pale ? new Color(0xEF, 0xE7, 0xD6) : near ? new Color(0x14, 0x11, 0x0E) : new Color(0x16, 0x70, 0x6A);
            rain.Opacity = pale ? 150 : near ? 96 : 72;
            return rain;
        }

        //--- Smoke
        public ParticleEngine_Emitter Build_Smoke_ParticleEngine(Vector2 position)
        {
            ParticleEngine_Emitter smokeEmitter = new ParticleEngine_Emitter(new List<Texture2D>() { Smoke }, position, 2999);
            smokeEmitter.RandomEmissionInterval = new MinMax4Rnd(100, 200);//--- (200)
            smokeEmitter.ParticleVelocityX = new MinMax4Rnd(-0.082f, 0.082f);//--- (-0.052f, 0.052f)
            smokeEmitter.ParticleVelocityY = new MinMax4Rnd(-0.6f);
            smokeEmitter.ParticleRotation = new MinMax4Rnd(0);
            smokeEmitter.RotationSpeed = new MinMax4Rnd(-0.008f, 0.008f);
            smokeEmitter.ParticleFader = new ParticleEngine_Fader(true, true);
            smokeEmitter.ParticleScaler = new ParticleEngine_Scaler(0.15f, 0.7f, 400, smokeEmitter.EmissionDuration);
            return smokeEmitter;
        }

        //--- Not in use - Responsive Object
        public ParticleEngine_Emitter Build_WorldObjectObliteration_ParticleEngine(Rectangle explosionArea, int duration, Texture2D objectTexture)
        {
            ParticleEngine_Emitter explosion = new ParticleEngine_Emitter(ExplosionIrregularShapes, explosionArea, duration);
            explosion.RandomEmissionInterval = new MinMax4Rnd(14);
            explosion.EmissionDuration = 1333;
            explosion.ParticleVelocityX = new MinMax4Rnd(-0.52f, 0.52f);
            explosion.ParticleVelocityY = new MinMax4Rnd(1f);
            explosion.ParticleRotation = new MinMax4Rnd(0);
            explosion.RotationSpeed = new MinMax4Rnd(-0.09f, 0.09f);
            explosion.ParticleFader = new ParticleEngine_Fader(false, true);
            explosion.ParticleScaler = new ParticleEngine_Scaler(0.5f, 0.12f, 400, explosion.EmissionDuration);
            return explosion;
        }

        //--- Blood in Sprite Explosion - Level.KillTarget
        public ParticleEngine_Basic CreateExplosionEngineGroovy(Rectangle target)
        {
            var position = new Vector2(target.Center.X, target.Center.Y);

            ParticleEngine_Basic engine = new ParticleEngine_Basic(ExplosionGroovyShapes, ExplosionColors, position);
            engine.ParticleFader = new ParticleEngine_Fader(false, true);
            engine.ParticleScaler = new ParticleEngine_Scaler(0.5f, 0.12f, 400, engine.EmissionDuration);
            return engine;
        }

        //--- Sprite Explosion considering bullet - Level.KillTarget()
        public ParticleEngine_Basic CreateExplosionEngine(Sprite target, string bullet)
        {
            ParticleEngine_Basic engine = new ParticleEngine_Basic(ExplosionGroovyShapes, target, bullet);
            engine.ParticleFader = new ParticleEngine_Fader(false, true, engine.EmissionDuration / 2);
            engine.ParticleScaler = new ParticleEngine_Scaler(0.5f, 0.12f, 100, engine.EmissionDuration);
            return engine;
        }

        //--- Bullet collision with solid objets - Level.Update() PLAYER PROJECTILES
        public ParticleEngine_Basic CreateExplosionEngine(Sprite target)
        {
            Rectangle currentRectangle4target = new Rectangle(
                target.CurrentFrame.X * target.FrameSizeUnscaled.X,
                target.CurrentFrame.Y * target.FrameSizeUnscaled.Y,
                target.FrameSizeUnscaled.X,
                target.FrameSizeUnscaled.Y);

            //--- A frame rectangle outside the sheet throws rather than returning nothing, and the
            //--- rows of a sheet are not all the same width. Falls back to the whole sheet.
            Rectangle sheet = target.TextureImage.Bounds;
            if (!sheet.Contains(currentRectangle4target) || currentRectangle4target.Width <= 0 || currentRectangle4target.Height <= 0)
            {
                currentRectangle4target = sheet;
            }

            int size4target = currentRectangle4target.Width * currentRectangle4target.Height;
            Color[] color4target = new Color[size4target];
            target.TextureImage.GetData(0, currentRectangle4target, color4target, 0, size4target);

            const int factor = 2;
            var targetArea = new Rectangle(
                target.CollisionRectangle.X + (target.Direction.X >= 0 ? target.CollisionRectangle.Width / factor : 0),
                target.CollisionRectangle.Y,
                target.CollisionRectangle.Width / factor,
                target.CollisionRectangle.Height
                );
            ParticleEngine_Basic engine = new ParticleEngine_Basic(color4target, ExplosionIrregularShapes, targetArea);
            engine.ParticleFader = new ParticleEngine_Fader(false, true, engine.EmissionDuration);
            engine.ParticleScaler = new ParticleEngine_Scaler(currentRectangle4target.Width > 49 ? .49f : .82f, 0.09f, 21, engine.EmissionDuration);

            return engine;
        }

        //--- Responsive Object collision with other solid object
        public ParticleEngine_Basic CreateExplosionEngine(Texture2D targetTexture, Rectangle collisionRectangle)
        {
            ParticleEngine_Basic engine = new ParticleEngine_Basic(targetTexture, ExplosionIrregularShapes, collisionRectangle);
            engine.ParticleFader = new ParticleEngine_Fader(false, true, engine.EmissionDuration);
            engine.ParticleScaler = new ParticleEngine_Scaler(collisionRectangle.Width > 49 ? .49f : .90f, 0.21f, 30, engine.EmissionDuration);
            return engine;
        }

        //--- Wood going to splinters - Level.BreakSolid, for a solid authored BreaksInto Splinters
        public ParticleEngineBase CreateSplinterEngine(Texture2D targetTexture, Rectangle collisionRectangle)
        {
            return new ParticleEngine_Splinters(targetTexture, collisionRectangle);
        }

        public void UnloadContent()
        {
            RainDrop.Dispose();
            Smoke.Dispose();
            Steam.Dispose();
            foreach (var item in ExplosionGroovyShapes)
                item.Dispose();
            foreach (var item in ExplosionIrregularShapes)
                item.Dispose();
            foreach (var item in ExplosionColors)
                item.Dispose();
        }
    }
}
