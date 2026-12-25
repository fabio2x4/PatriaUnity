using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Services.Sheets;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// A man with a lantern walking a street at night between MinX and MaxX, stopping at each end to look
    /// back. His light is a soft cone ahead of him; if it falls on him outside cover he shouts (WakeSignal)
    /// and comes at him along his street, and on reaching him throws him back for Damage. No fade and no
    /// putting back: being seen costs a blow and the ground, and the street goes on. A kick, a punch or a
    /// thrown stone makes him reel and turn to where it came from; Hits of them put him down for a while.
    /// Drawn from his own sheet, SS002KL (tools/sprites/kunglao.py), in sheet pixels times Scale.
    /// </summary>
    public sealed class Watcher : Creature
    {
        private static readonly Color Negro = new Color(20, 17, 14);

        private const float WalkSpeed = 70.0f;
        private const float LookSeconds = 2.2f;

        /// <summary>How far his light reaches, and how wide it opens at its end, either side of its middle.</summary>
        private const float Reach = 360.0f;
        private const float Spread = 110.0f;

        /// <summary>The lantern hanging from his front hand, in sheet pixels from his feet; and how far round it its own glow lifts the night.</summary>
        private const float HandForward = 18.0f, LanternHeight = 47.0f;
        private const float LampGlow = 90.0f;

        /// <summary>His body in sheet pixels, where a blow lands.</summary>
        private const float BodyWidth = 34.0f, BodyHeight = 96.0f;

        private const float Cooldown = 3.0f;
        private const float ChaseSpeed = 190.0f;
        private const float ChaseSeconds = 3.0f;
        /// <summary>How near his body must come to Martí's to take hold, now that neither walks through the other.</summary>
        private const float GrabGap = 10.0f;

        /// <summary>His blows when he catches him, a punch and a kick in turn: each frame, and how far into each the fist or foot is out.</summary>
        private const float BlowFrameSeconds = 0.07f, PunchLands = 0.15f, KickLands = 0.22f;

        /// <summary>How long a blow has him reeling, how hard it pushes him, and how long the last one keeps him down.</summary>
        private const float StaggerSeconds = 0.6f;
        private const float RecoilSpeed = 220.0f;
        private const float DownSeconds = 6.0f;

        /// <summary>Each frame of the reel, of the fall, and of getting up, which begins this long before he is on his feet.</summary>
        private const float ReelFrameSeconds = 0.12f, FallFrameSeconds = 0.08f, RiseFrameSeconds = 0.09f;
        private const float RiseSeconds = 0.45f;

        /// <summary>A kick flings him: how fast along the ground, and how long he is down when it was not the last blow.</summary>
        private const float FlingSpeed = 520.0f, KnockedSeconds = 2.0f;

        /// <summary>How long the blow before the last leaves him dizzy, and each frame of the swaying.</summary>
        private const float DizzySeconds = 2.5f, DizzyFrameSeconds = 0.12f;

        private readonly SheetFigure figure;
        private Texture2D cone;
        private int facing = 1;
        private float looking;
        private float cooldown;
        private float chasing;
        private float grabCooldown;
        private bool walking;
        private float stagger;
        private float down;
        private float recoil;
        private int hits;
        private float punching = -1.0f;
        private bool punchLanded;
        private float lands;
        private bool kickNext;
        private bool rising;
        private float dizzy;
        private bool dazed;
        private bool lastDown;

        /// <summary>A crate or cart shoved into him: the one last seen against him, where it was, and how long his guard stays up after it stops.</summary>
        private PushableObject pusher;
        private float pusherX;
        private float shoved;
        private bool blocking;
        private const float ShoveHold = 0.25f;

        /// <summary>Where a stone knocked down in his street sends him to look, or NaN.</summary>
        private float heardX = float.NaN;
        private const float HeardLookSeconds = 3.0f;
        private readonly List<StillObject> ahead = new List<StillObject>();

        public Watcher(Level level, CreatureModel model)
            : base(level, model)
        {
            string sheet = model.TextureName ?? "SS002KL";
            figure = new SheetFigure(SheetPages.Load(level.Content, sheet));
        }

        public override bool Present { get { return true; } }

        /// <summary>Where he stands, to be struck; nothing while he lies down.</summary>
        public override Rectangle Body
        {
            get { return down > 0.0f ? Rectangle.Empty : new Rectangle((int)(Root.X - (BodyWidth / 2 * Scale)), (int)(Root.Y - (BodyHeight * Scale)), (int)(BodyWidth * Scale), (int)(BodyHeight * Scale)); }
        }

        public override Rectangle Bounds
        {
            get { return new Rectangle((int)Root.X - (int)Reach - 80, (int)Root.Y - 200, (int)(Reach * 2) + 160, 220); }
        }

        /// <summary>A kick throws him off his feet and along the ground.</summary>
        public override KickResult Kicked(int fromSide)
        {
            Hit(fromSide, "is kicked", true);
            return KickResult.Hurt;
        }

        public override KickResult Punched(int fromSide)
        {
            Hit(fromSide, "is punched");
            return KickResult.Hurt;
        }

        /// <summary>A stone thrown at him stops on him and drives him back from the side it came from.</summary>
        public override bool Struck(Vector2 at)
        {
            Hit(at.X < Root.X ? 1 : -1, "is hit by a stone");
            return true;
        }

        /// <summary>A blow travelling toward fromSide: he reels away from it, or is flung, faces where it came from, and goes down at the last.</summary>
        private void Hit(int fromSide, string how, bool flung = false)
        {
            hits++;
            chasing = 0.0f;
            punching = -1.0f;
            blocking = false;
            heardX = float.NaN;
            facing = -fromSide;
            Publish(model.HurtSignal);
            Trace(how + " at " + (int)Root.X + ", " + hits + " of " + Math.Max(1, model.Hits));
            bool last = hits >= Math.Max(1, model.Hits);

            if (flung && figure.Has(SpriteState.KnockBack))
            {
                //--- Off his feet and along the ground on his back; up again soon, unless it was the last blow.
                down = last ? DownSeconds : KnockedSeconds;
                lastDown = last;
                stagger = 0.0f;
                dizzy = 0.0f;
                dazed = !last && hits == Math.Max(1, model.Hits) - 1 && figure.Has(SpriteState.Dizzy);
                recoil = fromSide * FlingSpeed;
                rising = false;
                figure.Play(SpriteState.KnockBack, FallFrameSeconds);
                AudioManager.PlayCue(last ? "Hurt02" : "HT001MKBigHit");
                Trace(last ? "is knocked down" : "is knocked back");
                return;
            }

            if (last)
            {
                down = DownSeconds;
                lastDown = true;
                stagger = 0.0f;
                dizzy = 0.0f;
                recoil = 0.0f;
                rising = false;
                figure.Play(figure.Has(SpriteState.Fall) ? SpriteState.Fall : SpriteState.OutOfBlood, FallFrameSeconds);
                AudioManager.PlayCue("Hurt02");
                Trace("goes down");
                return;
            }

            stagger = StaggerSeconds;
            dizzy = 0.0f;
            dazed = hits == Math.Max(1, model.Hits) - 1 && figure.Has(SpriteState.Dizzy);
            recoil = fromSide * RecoilSpeed;
            figure.Play(SpriteState.TakeHit, ReelFrameSeconds);
            AudioManager.PlayCue("HT001MKBigHit");
        }

        private Vector2 Lantern
        {
            get { return new Vector2(Root.X + (facing * HandForward * Scale), Root.Y - (LanternHeight * Scale)); }
        }

        /// <summary>True when that point is inside his light.</summary>
        private bool Lit(Vector2 point)
        {
            float ahead = (point.X - Lantern.X) * facing;

            if (ahead < 0.0f || ahead > Reach)
            {
                return false;
            }

            float half = 40.0f + (Spread * (ahead / Reach));
            return Math.Abs(point.Y - Lantern.Y) <= half;
        }

        /// <summary>True when something pushed into his street stands just ahead of him; he turns at it as at the end of his beat.</summary>
        private bool Barred()
        {
            Rectangle feet = new Rectangle((int)Root.X + (facing > 0 ? 8 : -28), (int)Root.Y - 60, 20, 50);
            level.QuerySolids(feet, ahead);

            for (int i = 0; i < ahead.Count; i++)
            {
                if (ahead[i] is PushableObject body && !body.Hidden && body.CollisionRectangle.Intersects(feet))
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>A crate or cart pushed into him carries him before it, his arms up against it (Block); true while it does.</summary>
        private bool Shoved(float elapsed)
        {
            float half = BodyWidth / 2.0f * Scale;
            Rectangle against = new Rectangle((int)(Root.X - half) - 6, (int)Root.Y - 60, (int)(half * 2) + 12, 50);
            level.QuerySolids(against, ahead);
            PushableObject crate = null;

            for (int i = 0; i < ahead.Count && crate == null; i++)
            {
                if (ahead[i] is PushableObject body && !body.Hidden && body.CollisionRectangle.Intersects(against))
                {
                    crate = body;
                }
            }

            if (crate != null)
            {
                Rectangle face = crate.CollisionRectangle;
                int side = Root.X >= face.Center.X ? 1 : -1;
                bool coming = crate == pusher && (face.Center.X - pusherX) * side > 0.5f;
                pusher = crate;
                pusherX = face.Center.X;

                if (coming)
                {
                    //--- Kept clear of its face, lantern and all, so it moves him as far as it moves and still hides what is behind it.
                    float clear = Math.Max(half, HandForward * Scale) + 4.0f;
                    Root.X = side > 0 ? Math.Max(Root.X, face.Right + clear) : Math.Min(Root.X, face.Left - clear);
                    shoved = ShoveHold;

                    if (!blocking)
                    {
                        blocking = true;
                        facing = -side;
                        chasing = 0.0f;
                        heardX = float.NaN;
                        figure.Play(SpriteState.Block, 0.08f);
                        Trace("is pushed by " + (crate.Id ?? "a crate") + " at " + (int)Root.X);
                    }
                }
            }
            else
            {
                pusher = null;
            }

            shoved = Math.Max(0.0f, shoved - elapsed);

            if (blocking && shoved <= 0.0f)
            {
                blocking = false;
                figure.Release();
                looking = LookSeconds;
                Trace("stands clear at " + (int)Root.X);
            }

            return blocking;
        }

        /// <summary>A stone knocked down near his street: he goes along it to look that way, his light with him.</summary>
        public override void Hear(Vector2 at)
        {
            if (chasing > 0.0f || stagger > 0.0f || dizzy > 0.0f || down > 0.0f || Math.Abs(at.X - Root.X) > Reach + 200.0f)
            {
                return;
            }

            heardX = MathHelper.Clamp(at.X, model.MinX, model.MaxX);
            facing = at.X >= Root.X ? 1 : -1;
            looking = 0.0f;
            Trace("hears a stone at " + (int)at.X + " and goes to look");
        }

        /// <summary>Lit, and nothing solid that hides him standing between.</summary>
        private bool Sees(Vector2 point)
        {
            return Lit(point) && !level.Shaded(Lantern, point);
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            cooldown = Math.Max(0.0f, cooldown - elapsed);
            grabCooldown = Math.Max(0.0f, grabCooldown - elapsed);
            chasing = Math.Max(0.0f, chasing - elapsed);
            walking = false;
            Rectangle him = player.CollisionRectangle;

            if (down > 0.0f || stagger > 0.0f || dizzy > 0.0f)
            {
                Reel(elapsed);
                return;
            }

            if (punching >= 0.0f)
            {
                Punch(elapsed, player);
                StandApart(player, Root.X);
                return;
            }

            float was = Root.X;

            if (Shoved(elapsed))
            {
            }
            else if (chasing > 0.0f)
            {
                //--- After him, as far as his own street goes.
                facing = him.Center.X >= Root.X ? 1 : -1;
                float to = MathHelper.Clamp(him.Center.X, model.MinX, model.MaxX);

                if (!Barred())
                {
                    Root.X += Math.Sign(to - Root.X) * Math.Min(Math.Abs(to - Root.X), ChaseSpeed * elapsed);
                    walking = Math.Abs(to - Root.X) > 1.0f;
                }

                if (grabCooldown <= 0.0f && Gap(him) < GrabGap && !player.IsDead() && !player.IsInvulnerable)
                {
                    grabCooldown = 1.2f;
                    bool kick = kickNext && figure.Has(SpriteState.Kick);
                    kickNext = !kickNext;
                    punching = 0.0f;
                    punchLanded = false;
                    lands = kick ? KickLands : PunchLands;
                    figure.Play(kick ? SpriteState.Kick : SpriteState.Punch, BlowFrameSeconds);
                    Trace("catches him at " + him.Center.X + (kick ? ", kicks" : ", punches"));
                }
            }
            else if (!float.IsNaN(heardX))
            {
                float to = heardX;
                Root.X += Math.Sign(to - Root.X) * Math.Min(Math.Abs(to - Root.X), WalkSpeed * 1.4f * elapsed);
                walking = Math.Abs(to - Root.X) > 1.0f;

                //--- There: he stands looking toward the knock, then takes up his beat again.
                if (!walking)
                {
                    heardX = float.NaN;
                    looking = HeardLookSeconds;
                }
            }
            else if (looking > 0.0f)
            {
                looking -= elapsed;
            }
            else
            {
                bool barred = Barred();

                if (!barred)
                {
                    Root.X += facing * WalkSpeed * elapsed;
                    walking = true;
                }

                if (barred || (facing > 0 && Root.X >= model.MaxX) || (facing < 0 && Root.X <= model.MinX))
                {
                    if (barred)
                    {
                        Trace("turns at something in his way at " + (int)Root.X);
                    }

                    facing = -facing;
                    looking = LookSeconds;
                }
            }

            StandApart(player, was);
            float ground = level.GroundBelow(Root.X, Root.Y - 40.0f);
            Root.Y = ground == float.MaxValue ? Root.Y : ground;
            figure.Update(elapsed, walking, chasing > 0.0f ? 1.4f : 0.6f, chasing > 0.0f && walking);

            //--- Braced against a cart, his face is in it.
            bool seen = !blocking && (Sees(new Vector2(him.Center.X, him.Top + 20)) || Sees(new Vector2(him.Center.X, him.Center.Y))) && !level.PlayerHidden();

            if (seen && cooldown <= 0.0f && !player.IsDead())
            {
                cooldown = Cooldown;
                chasing = ChaseSeconds;
                Trace("sees him at " + him.Center.X + " from " + (int)Root.X);
                Publish(model.WakeSignal);
            }
        }

        /// <summary>Daylight between his body and Martí's along the street; zero when they touch.</summary>
        private float Gap(Rectangle him)
        {
            return Math.Abs(him.Center.X - Root.X) - ((him.Width / 2.0f) + (BodyWidth / 2.0f * Scale));
        }

        /// <summary>Solid to Martí both ways: he does not walk into him, and Martí walking into him is stopped at his body.</summary>
        private void StandApart(UserControlledSprite player, float was)
        {
            Rectangle body = Body;
            Rectangle him = player.CollisionRectangle;

            //--- Over his head is not through him: a jump still clears him; nor is Martí back in his cover, where a watcher that PassesHidden walks by.
            if (body.IsEmpty || player.IsDead() || !body.Intersects(him) || him.Bottom <= body.Top + 16 || (model.PassesHidden && level.PlayerHidden()))
            {
                return;
            }

            int side = him.Center.X >= Root.X ? 1 : -1;
            float touch = (him.Width / 2.0f) + (BodyWidth / 2.0f * Scale);

            //--- His own step into Martí is taken back first, so Martí is never pushed into a wall behind him.
            if ((Root.X - was) * side > 0.0f)
            {
                Root.X = side > 0 ? Math.Max(was, Math.Min(Root.X, him.Center.X - touch)) : Math.Min(was, Math.Max(Root.X, him.Center.X + touch));
            }

            float overlap = touch - Math.Abs(him.Center.X - Root.X);

            if (overlap > 0.0f)
            {
                player.Position = new Vector2(player.Position.X + (side * overlap), player.Position.Y);
            }
        }

        /// <summary>Standing his ground through his blow; it lands if he is still within reach when the fist or foot is out.</summary>
        private void Punch(float elapsed, UserControlledSprite player)
        {
            punching += elapsed;
            Rectangle him = player.CollisionRectangle;

            if (!punchLanded && punching >= lands)
            {
                punchLanded = true;

                if (Gap(him) < GrabGap + 16.0f && !player.IsDead() && !player.IsInvulnerable)
                {
                    Trace("hits him at " + him.Center.X);
                    player.TakeHit(new DamageInfo
                    {
                        Amount = model.Damage,
                        Direction = new Vector2(facing, -0.4f),
                        Knockback = 420f,
                        KnockUp = 160f,
                        HitStopFrames = 3,
                    });
                }
            }

            if (punchLanded && figure.Done)
            {
                punching = -1.0f;
                figure.Release();
            }

            figure.Update(elapsed, false);
        }

        /// <summary>Driven back by the blow, or lying where he fell, until he is on his feet looking where it came from.</summary>
        private void Reel(float elapsed)
        {
            if (down > 0.0f)
            {
                down -= elapsed;
                Root.X += recoil * elapsed;
                recoil = Ease(recoil, 0.0f, 5.0f, elapsed);

                if (!rising && down <= RiseSeconds && figure.Has(SpriteState.GetUp))
                {
                    rising = true;
                    figure.Play(SpriteState.GetUp, RiseFrameSeconds);
                }

                if (down <= 0.0f && dazed)
                {
                    //--- Up from the blow before the last, and swaying on his feet.
                    dazed = false;
                    dizzy = DizzySeconds;
                    figure.Play(SpriteState.Dizzy, DizzyFrameSeconds);
                    Trace("gets up dizzy at " + (int)Root.X);
                }
                else if (down <= 0.0f)
                {
                    hits = lastDown ? 0 : hits;
                    figure.Release();
                    looking = HeardLookSeconds;
                    Trace("gets up at " + (int)Root.X);
                }
            }
            else if (dizzy > 0.0f)
            {
                dizzy -= elapsed;

                if (dizzy <= 0.0f)
                {
                    figure.Release();
                    looking = HeardLookSeconds;
                    Trace("comes to at " + (int)Root.X);
                }
            }
            else
            {
                stagger -= elapsed;
                Root.X += recoil * elapsed;
                recoil = Ease(recoil, 0.0f, 6.0f, elapsed);

                if (stagger <= 0.0f && dazed)
                {
                    //--- The blow before the last leaves him swaying where he stands, open to the last.
                    dazed = false;
                    dizzy = DizzySeconds;
                    figure.Play(SpriteState.Dizzy, DizzyFrameSeconds);
                    Trace("is dizzy at " + (int)Root.X);
                }
                else if (stagger <= 0.0f)
                {
                    figure.Release();
                    looking = HeardLookSeconds;
                }
            }

            float ground = level.GroundBelow(Root.X, Root.Y - 40.0f);
            Root.Y = ground == float.MaxValue ? Root.Y : ground;
            figure.Update(elapsed, false);
        }

        public override void Draw(SpriteBatch batch)
        {
            cone ??= MakeCone(batch.GraphicsDevice);

            if (down > 0.0f)
            {
                //--- The lantern on the ground by his feet, still alight, its light gone with it.
                figure.Draw(batch, Root, Scale, facing < 0, Negro, 0.05f);
                Vector2 lamp = new Vector2(Root.X + (facing * 30.0f * Scale), Root.Y - 7);
                batch.Draw(CommonTextures.EmptyTexture4Line, new Rectangle((int)lamp.X - 5, (int)lamp.Y - 7, 10, 14), null, new Color(239, 200, 120), 0.0f, Vector2.Zero, SpriteEffects.None, 0.049f);
                level.AddGlow(lamp, LampGlow, 0.9f);
                return;
            }

            //--- Ordinary soft light, warm, thinning to nothing at its reach.
            Vector2 from = Lantern;
            SpriteEffects flip = facing > 0 ? SpriteEffects.None : SpriteEffects.FlipHorizontally;
            //--- Cut off where a cart or crate stands in it, so what hides him is seen to.
            float reach = level.LightReach(from, facing, Reach);
            int shown = (int)(cone.Width * (reach / Reach));
            Rectangle area = new Rectangle(facing > 0 ? (int)from.X : (int)(from.X - reach), (int)(from.Y - 40 - Spread), (int)reach, (int)((40 + Spread) * 2));
            Rectangle part = new Rectangle(0, 0, Math.Max(1, shown), cone.Height);
            batch.Draw(cone, area, part, new Color(255, 236, 190) * 0.38f, 0.0f, Vector2.Zero, flip, 0.011f);
            level.AddLight(cone, area, part, flip, 0.9f);
            level.AddGlow(from, LampGlow, 0.9f);

            figure.Draw(batch, Root, Scale, facing < 0, Negro, 0.05f);
            batch.Draw(CommonTextures.EmptyTexture4Line, new Rectangle((int)from.X - 5, (int)from.Y - 7, 10, 14), null, new Color(239, 200, 120), 0.0f, Vector2.Zero, SpriteEffects.None, 0.049f);
        }

        /// <summary>A cone pointing right from its left middle, clear-edged at the sides and fading along its length.</summary>
        private static Texture2D MakeCone(GraphicsDevice device)
        {
            const int w = 180, h = 150;
            Color[] pixels = new Color[w * h];
            float start = 40.0f / (40.0f + Spread);

            for (int y = 0; y < h; y++)
            {
                for (int x = 0; x < w; x++)
                {
                    float along = x / (float)w;
                    float half = (start + ((1.0f - start) * along)) * (h / 2.0f);
                    float off = Math.Abs(y + 0.5f - (h / 2.0f));
                    float edge = MathHelper.Clamp((half - off) / 6.0f, 0.0f, 1.0f);
                    float a = edge * (1.0f - along) * (1.0f - along * 0.3f);
                    pixels[(y * w) + x] = Color.White * a;
                }
            }

            Texture2D texture = new Texture2D(device, w, h);
            texture.SetData(pixels);
            return texture;
        }
    }
}
