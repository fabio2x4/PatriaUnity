using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Particles;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>
    /// One ordered collision pass per frame, replacing five hand-rolled nested loops.
    /// </summary>
    public partial class Level
    {
        /// <summary>
        /// Anything consumed this frame. Marked here and swept at the end, so no list is
        /// mutated while another pass is walking it.
        /// </summary>
        private readonly HashSet<Sprite> spent = new HashSet<Sprite>();

        /// <summary>
        /// Reused broadphase results, so projectile-versus-world does not allocate.
        /// </summary>
        private readonly List<StillObject> solidCandidates = new List<StillObject>();

        //--- Reused so the hazard sweep does not allocate every frame.
        private readonly List<StillObject> hazardCandidates = new List<StillObject>();

        //--- What a shot takes off a breakable solid: the same numbers a sprite takes, without the
        //--- knockback and hit stop a wall has no use for. Read from the table so there is still
        //--- one place the damage in this game is written down.
        private static readonly int EnemyShotDamage = DamageTable.EnemyProjectile(Vector2.Zero).Amount;

        private void ResolveCombat()
        {
            spent.Clear();

            //--- Outside the gate on purpose: a chapter with no fighting still has spikes, and a
            //--- rock rolling over you is not combat. Hazards are the world, not the fight.
            ResolveHazards();

            //--- Sweeps still run when combat is off, so anything already in flight is reaped.
            if (Chapter.CombatEnabled)
            {
                ResolveEnemyShotsVsPlayer();
                ResolveShotsVsSolids(EnemiesProjectiles, EnemyShotDamage);
            }

            if (CanKick)
            {
                ResolveKick();
            }

            SweepProjectiles(EnemiesProjectiles);
            SweepEnemies();
            SweepNeutrals();
        }

        private void ResolveEnemyShotsVsPlayer()
        {
            for (int q = 0; q < EnemiesProjectiles.Count; q++)
            {
                Sprite shot = EnemiesProjectiles[q];
                if (spent.Contains(shot) || !shot.CollisionRectangle.Intersects(Player.CollisionRectangle))
                {
                    continue;
                }

                HitPlayer(shot);
                spent.Add(shot);
            }
        }

        /// <summary>
        /// Projectiles against the world, through the broadphase rather than a LINQ scan of
        /// every solid in the level for every shot.
        /// </summary>
        private void ResolveShotsVsSolids(List<Sprite> shots, int damage)
        {
            for (int i = 0; i < shots.Count; i++)
            {
                Sprite shot = shots[i];
                if (spent.Contains(shot))
                {
                    continue;
                }

                Rectangle bounds = shot.CollisionRectangle;
                QuerySolids(bounds, solidCandidates);

                for (int s = 0; s < solidCandidates.Count; s++)
                {
                    StillObject solid = solidCandidates[s];

                    // Sloped surfaces are polylines, not boxes; their bounding rectangle
                    // would stop shots in mid-air over the slope.
                    //--- A shot stops at anything solid, and at anything breakable. IsSolid alone let
                    //--- it through a door standing open, which is right, but also through a thicket
                    //--- you are meant to be able to cut a way into — a body walks through that and a
                    //--- bullet does not, and only the object itself knows which of the two it is.
                    if (!solid.ActiveInScreen
                        || (!solid.IsSolid && !solid.IsBreakable)
                        || solid.Broken
                        || solid.Intent == Intent.Sloped
                        || solid.Intent == Intent.SlopedMoving
                        || !solid.CollisionRectangle.Intersects(bounds))
                    {
                        continue;
                    }

                    //--- A breakable takes the hit; everything else simply stops the shot. Either way
                    //--- the shot is spent here, so a wall that is about to go still eats the last one.
                    if (solid.IsBreakable && Game2x4.Trace != null)
                    {
                        Game2x4.Trace.WriteLine("    shot " + (solid.Id ?? solid.Intent.ToString()) + " for " + damage);
                    }

                    if (solid.TakeDamage(damage))
                    {
                        BreakSolid(solid);
                    }

                    ParticleEngines.Add(ParticleEngineBuilder.CreateExplosionEngine(shot));
                    spent.Add(shot);
                    break;
                }
            }
        }

        /// <summary>
        /// A solid that has taken its last hit. It goes to pieces where it stood and the sweep in
        /// UpdateWorldObjects removes it, the same way a crate that falls out of the world is removed.
        /// The signal is what a chapter hangs the crash, the dust and the shake off.
        /// </summary>
        private void BreakSolid(StillObject solid)
        {
            if (solid.BreaksInto == BreakStyle.Vanish)
            {
            }
            else if (solid.BreaksInto == BreakStyle.Leaves)
            {
                int area = solid.Texture.Width * solid.Texture.Height;
                int many = Math.Clamp((int)(area * solid.PictureScale * solid.PictureScale / 1800.0f), 30, 110);
                int away = Player.CollisionRectangle.Center.X < solid.PictureMiddle.X ? 1 : -1;
                Leaves().Shed(solid.Texture, Vector2.Zero, solid.Position, 0.0f, new Vector2(solid.PictureScale), false, LeafShape.Oval, many, many / 5, away);
            }
            else if (solid.BreaksInto == BreakStyle.Shards)
            {
                //--- Its picture as it was when the blow came, cracks and turn and all, split into pieces; a puff of its dust.
                ParticleEngines.Add(new ParticleEngine_Shards(solid.Picture, solid.PictureMiddle, solid.Rotation, solid.PictureScale, solid.DrawDepth, GroundBelow));
                Puff(solid.CollisionRectangle);
            }
            else if (solid.BreaksInto == BreakStyle.Planks)
            {
                //--- Big boards that land on whatever is really under them, with a thinner burst of splinters for the tearing.
                ParticleEngines.Add(new ParticleEngine_Planks(solid.Texture, solid.CollisionRectangle, GroundBelow));
                ParticleEngines.Add(new ParticleEngine_Splinters(solid.Texture, solid.CollisionRectangle, 0.15f));
            }
            else
            {
                ParticleEngines.Add(solid.BreaksInto == BreakStyle.Splinters
                    ? ParticleEngineBuilder.CreateSplinterEngine(solid.Texture, solid.CollisionRectangle)
                    : ParticleEngineBuilder.CreateExplosionEngine(solid.Texture, solid.CollisionRectangle));
            }
            Events.Publish(solid.BreakSignal);
            SpillCrate(solid);

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    broke " + (solid.Id ?? solid.Intent.ToString()) + " at " + solid.Position.X.ToString("F0"));
            }
        }

        /// <summary>A burst of leaves and twigs for a plant to shed its own into.</summary>
        public ParticleEngine_Foliage Leaves()
        {
            ParticleEngine_Foliage leaves = new ParticleEngine_Foliage(GroundBelow);
            ParticleEngines.Add(leaves);
            return leaves;
        }

        /// <summary>Splinters off a piece of wood that gave, where it was.</summary>
        public void BurstSplinters(Microsoft.Xna.Framework.Graphics.Texture2D texture, Rectangle where)
        {
            ParticleEngines.Add(new ParticleEngine_Splinters(texture, where, 0.15f));
        }

        /// <summary>Splinters off one piece that came away, from the pixels it was drawn in and in their colours.</summary>
        public void BurstSplinters(List<Vector2> points, List<Color> colours, float ground, float toward, int count)
        {
            ParticleEngines.Add(new ParticleEngine_Splinters(GraphicsDevice, points, colours, ground, toward, count));
        }

        /// <summary>Brings out something that was hidden until a signal: drawn and solid from now on, and a pickup hops out.</summary>
        public void Reveal(StillObject solid)
        {
            if (!solid.Hidden)
            {
                return;
            }

            solid.Hidden = false;
            (solid as PickupObject)?.Pop();

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    revealed " + (solid.Id ?? solid.Intent.ToString()));
            }
        }

        /// <summary>Breaks a solid its BreaksOn signal asked for, the way a last shot would.</summary>
        public void BreakOnSignal(StillObject solid)
        {
            if (solid.Broken)
            {
                return;
            }

            solid.Broken = true;
            BreakSolid(solid);
        }

        //--- One landing per blow for everything it reaches, whichever frames of it overlap.
        private readonly HashSet<Sprite> kickedEnemies = new HashSet<Sprite>();
        private readonly HashSet<StillObject> kickedSolids = new HashSet<StillObject>();
        private int blowSeen;

        /// <summary>A kick or a punch, on the frames its foot or fist is out, against enemies, wood and creatures.</summary>
        private void ResolveKick()
        {
            if (Player.Blows != blowSeen)
            {
                blowSeen = Player.Blows;
                kickedEnemies.Clear();
                kickedSolids.Clear();
                kickedCreatures.Clear();
            }

            Rectangle reach = Player.BlowReach;

            if (reach.IsEmpty)
            {
                return;
            }

            for (int e = 0; e < EnemySprites.Count; e++)
            {
                Sprite enemy = EnemySprites[e];
                if (!enemy.ActiveInScreen || kickedEnemies.Contains(enemy) || !enemy.CollisionRectangle.Intersects(reach))
                {
                    continue;
                }

                kickedEnemies.Add(enemy);
                Vector2 direction = DamageInfo.DirectionBetween(Player.Position, enemy.Position);
                enemy.TakeHit(DamageTable.Kick(direction));
            }

            ResolveKickVsSolids(reach);
            ResolveKickVsCreatures(reach);
        }

        /// <summary>Breakable wood within the blow's reach takes it.</summary>
        private void ResolveKickVsSolids(Rectangle reach)
        {
            bool right = Player.currentLookAt == Sprite.PlayerLookAtOrientation.Right;
            QuerySolids(reach, solidCandidates);

            for (int s = 0; s < solidCandidates.Count; s++)
            {
                StillObject solid = solidCandidates[s];

                if (!solid.IsBreakable || solid.Broken || solid.Hidden || kickedSolids.Contains(solid) || !solid.CollisionRectangle.Intersects(reach))
                {
                    continue;
                }

                kickedSolids.Add(solid);
                int damage = DamageTable.Kick(right ? Vector2.UnitX : -Vector2.UnitX).Amount;

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    kicked " + (solid.Id ?? solid.Intent.ToString()) + " for " + damage);
                }

                if (solid.TakeDamage(damage))
                {
                    BreakSolid(solid);
                }
            }
        }

        private void SweepProjectiles(List<Sprite> shots)
        {
            for (int i = shots.Count - 1; i >= 0; i--)
            {
                Sprite shot = shots[i];
                if (spent.Contains(shot) || shot.IsOutOfBounds(Game2x4.ClientBounds, cameraPosition, cameraY))
                {
                    shots.RemoveAt(i);
                }
            }
        }

        /// <summary>
        /// Reaped whether or not they are on screen. The old check sat inside the
        /// ActiveInScreen branch, so an enemy that died as it left the viewport stayed
        /// in the list for good.
        /// </summary>
        private void SweepEnemies()
        {
            for (int i = EnemySprites.Count - 1; i >= 0; i--)
            {
                Sprite enemy = EnemySprites[i];

                if (enemy.HasFallen(Game2x4.ClientBounds))
                {
                    EnemySprites.RemoveAt(i);
                    continue;
                }

                if (enemy.IsDead())
                {
                    //--- The body goes to pieces where it stood. Without this the last hit simply
                    //--- removed the sprite from the list and it vanished between one frame and the next.
                    ParticleEngines.Add(ParticleEngineBuilder.CreateExplosionEngine(enemy));
                    ParticleEngines.Add(ParticleEngineBuilder.CreateExplosionEngineGroovy(enemy.CollisionRectangle));

                    EnemySprites.RemoveAt(i);
                }
            }
        }

        /// <summary>
        /// Anything authored to hurt, applied to the player where it touches him. A capability rather
        /// than a kind: any solid takes "Hurts", so spikes, a crusher and a rolling rock are one rule.
        /// </summary>
        private void ResolveHazards()
        {
            //--- Skipped outright while he is still flashing from the last one, so the trace reports
            //--- hits that landed rather than frames in contact, and the sweep does no work either.
            if (Player == null || Player.IsDead() || Player.IsInvulnerable)
            {
                return;
            }

            //--- A skin, because a solid hazard is never overlapping by the time this runs: collision
            //--- resolution has already ejected the player out of it, leaving the two exactly touching,
            //--- and Intersects treats touching as apart. Same trap as an attacker that cannot overlap.
            Rectangle body = Player.CollisionRectangle;
            body.Inflate(2, 2);

            QuerySolids(body, hazardCandidates);

            for (int i = 0; i < hazardCandidates.Count; i++)
            {
                StillObject hazard = hazardCandidates[i];

                if (!hazard.CanHurt || !hazard.ActiveInScreen || !hazard.CollisionRectangle.Intersects(body))
                {
                    continue;
                }

                //--- One a frame. The player's invulnerability window decides how often it can land
                //--- again, so a bed of spikes is not sixty hits a second.
                Player.TakeHit(DamageTable.Hazard(DamageInfo.DirectionBetween(hazard.Position, Player.Position), hazard.Hurts));

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    hazard " + (hazard.Id ?? hazard.Intent.ToString()) + " hurt the player for " + hazard.Hurts);
                }

                return;
            }
        }

        private void SweepNeutrals()
        {
            for (int i = NeutralSprites.Count - 1; i >= 0; i--)
            {
                if (NeutralSprites[i].IsOutOfBounds(Game2x4.ClientBounds, cameraPosition, cameraY))
                {
                    NeutralSprites.RemoveAt(i);
                }
            }
        }

        private void HitPlayer(Sprite bullet)
        {
            Vector2 direction = DamageInfo.DirectionBetween(bullet.Position, this.Player.Position);
            this.Player.TakeHit(DamageTable.EnemyProjectile(direction));

            //--- Constructor 1 Blood
            ParticleEngines.Add(ParticleEngineBuilder.CreateExplosionEngineGroovy(bullet.CollisionRectangle));

            //--- Constructor 2 Target
            ParticleEngines.Add(ParticleEngineBuilder.CreateExplosionEngine(bullet, bullet.SpriteName));
        }
    }
}
