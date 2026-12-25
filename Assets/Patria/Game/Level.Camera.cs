using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>
    /// Where the view is and what is inside it: follow, look-ahead, shake, cutaways, and the
    /// culling that decides which objects are worth updating and drawing.
    /// </summary>
    public partial class Level
    {
        private const float ViewMargin = 0.50f;

        /// <summary>
        /// How fast the camera closes the gap to its target; higher is snappier.
        /// </summary>
        private const float CameraFollowRate = 9.0f;

        /// <summary>
        /// Seconds a cutaway takes to move across, each way. Exponential damping was the wrong tool
        /// here: it starts at its fastest and decelerates, so however low the rate, the beginning of
        /// the move is a lurch. The cutaway is a timed blend on a smoothstep instead, which starts
        /// and ends at a standstill.
        /// </summary>
        private const float FocusBlendSeconds = 1.4f;

        /// <summary>
        /// How far ahead of the player the view leads, in the direction being faced.
        /// </summary>
        private const float LookAheadDistance = 160.0f;

        /// <summary>
        /// How fast the look-ahead swings when the player changes direction.
        /// </summary>
        private const float LookAheadRate = 1.2f;

        /// <summary>
        /// Horizontal speed at which the full look-ahead applies; below it the lead scales down,
        /// so small aiming adjustments barely move the view and standing still re-centres it.
        /// </summary>
        private const float LookAheadFullSpeed = 300.0f;

        /// <summary>Where his feet sit on screen, the ground at 640 of 768 everywhere: the view is over him, not under.</summary>
        private const float FeetLine = 640.0f / 768.0f;

        /// <summary>How far the ground may wander under him before the view follows, so rough ground does not bob it.</summary>
        private const float GroundSlack = 26.0f;

        /// <summary>How far his feet come up the screen while he goes down fast, a fall or a slide, so he sees where he lands.</summary>
        private const float DescentLead = 256.0f;

        /// <summary>The speeds downward between which that lead comes in, and how fast it builds and lets go.</summary>
        private const float DescentFrom = 150.0f;
        private const float DescentFull = 480.0f;
        private const float DescentRate = 2.2f;
        private const float DescentRelease = 0.9f;

        /// <summary>Seconds the view takes to close on its height: a spring that starts and ends at rest, never a lurch.</summary>
        private const float VerticalSmoothTime = 0.42f;

        /// <summary>The fastest the view moves up or down, short of keeping him in the frame.</summary>
        private const float VerticalMaxSpeed = 1100.0f;

        /// <summary>The nearest his head and his feet may come to the frame's edge, whatever the easing.</summary>
        private const float HeadMargin = 40.0f;
        private const float FootMargin = 56.0f;

        private float cameraY;
        private float cameraExactY;
        private float cameraVelocityY;
        private float verticalTarget;
        private float descent;
        private float lastFeet = float.NaN;
        private float standFeet;
        private bool wasGrounded;

        /// <summary>How far under where he last stood his feet must be before a fall counts as a way down.</summary>
        private const float DescentClear = 40.0f;

        private float lookAhead;
        //--- Grown by every solid as the chapter loads; a fixed 19333 floor here let L13's view run 133px past its east wall into nothing.
        private float maxCameraPosition;

        /// <summary>The furthest east the view's left edge goes: its right edge on the chapter's last solid, never past it into nothing (L13, 2026-12-02).</summary>
        private float CameraRightmost { get { return System.Math.Max(0.0f, maxCameraPosition - viewport.Width); } }
        private float marginWidth;
        private float marginLeft;
        private float marginRight;
        private float cameraPosition;

        public float MaxPlayerPosition
        {
            get
            {
                return cameraPosition + viewport.Width - Player.FrameSizeX;
            }
        }

        /// <summary>Left edge of the view in world X, for anything that has to draw only what is on screen.</summary>
        public float CameraX { get { return cameraPosition; } }

        /// <summary>How wide the view is, in world pixels.</summary>
        public int ViewWidth { get { return viewport.Width; } }

        /// <summary>Top edge of the view in world Y: 0 on the ground, negative while the camera has risen.</summary>
        public float CameraY { get { return cameraY; } }

        /// <summary>The height scenery's parallax reads: a look up only tilts the view, so its own rise is left out and nothing behind lifts off its ground.</summary>
        public float ParallaxY { get { return Revealing ? cameraY : cameraY + ZoomSpillY; } }

        /// <summary>Where the camera wants to be vertically: his feet low in the frame on the ground he last stood on, lower ground followed at once.</summary>
        private float CameraTargetY(bool snap = false)
        {
            float lowest = (InADeep(Player.CollisionRectangle.Center.X) ? WorldBottom : Game2x4.ClientBounds.Height) - viewport.Height;

            if (TopY >= 0.0f && lowest <= 0.0f)
            {
                return 0.0f;
            }

            Rectangle body = Player.CollisionRectangle;
            //--- Looking up, his feet keep their line in the drawn-back frame, so all it gains is over him.
            float wanted = Revealing ? RevealedCameraY(body.Bottom)
                : zoom < 1.0f ? body.Bottom - (viewport.Height * 0.5f) - (((viewport.Height * FeetLine) - (viewport.Height * 0.5f)) / zoom)
                : body.Bottom - (viewport.Height * FeetLine);

            if (snap)
            {
                verticalTarget = wanted;
            }
            else if (Player.OnGround || Player.Climbing != null || revealReturning)
            {
                //--- Only ground moves the view up, so a jump does not bob it; and only once it has wandered past the slack.
                //--- Coming back from a reveal counts too: wading the mud he is not always on ground, and the fall's height must let go.
                verticalTarget = MathHelper.Clamp(verticalTarget, wanted - GroundSlack, wanted + GroundSlack);
            }
            else if (wanted > verticalTarget)
            {
                //--- Falling past where he stood, the view goes down with him.
                verticalTarget = wanted;
            }

            float lead = DescentLead * Smooth01(descent);

            //--- A reveal already shows where he lands; the fall's own lead would only push him off the top.
            if (Revealing)
            {
                lead *= MathHelper.Clamp(1.0f - ((revealBelow - RevealBase) / 400.0f), 0.0f, 1.0f);
            }

            float target = verticalTarget + lookOffset + lead;

            if (zoom >= 1.0f)
            {
                return MathHelper.Clamp(target, TopY, Math.Max(0.0f, lowest));
            }

            //--- Drawn back, the frame's own top and bottom are what must stay inside the world.
            float spill = ZoomSpillY;
            float least = TopY + spill;
            float most = Math.Max(0.0f, lowest) - spill;
            return least <= most ? MathHelper.Clamp(target, least, most) : (least + most) * 0.5f;
        }

        /// <summary>The camera's corner that puts his feet where a reveal wants them: high enough that the drop and its floor are in the frame.</summary>
        private float RevealedCameraY(float feet)
        {
            float half = viewport.Height * 0.5f;

            if (revealReturning)
            {
                float done = MathHelper.Clamp((revealReturnFrom - revealBelow) / Math.Max(1.0f, revealReturnFrom - RevealBase), 0.0f, 1.0f);
                return feet + MathHelper.Lerp(revealReturnOffset, half - (viewport.Height * FeetLine), done) - half;
            }

            float line = MathHelper.Clamp(viewport.Height - (revealBelow * zoom), RevealHeadroom * zoom, viewport.Height * FeetLine);
            return feet - half - ((line - half) / zoom);
        }

        private static float Smooth01(float t)
        {
            t = MathHelper.Clamp(t, 0.0f, 1.0f);
            return t * t * (3.0f - (2.0f * t));
        }

        /// <summary>How hard he is going down, 0 to 1, from his feet's own speed: built quickly, let go slowly.</summary>
        private void UpdateDescent(float elapsed)
        {
            float feet = Player.CollisionRectangle.Bottom;
            float speed = float.IsNaN(lastFeet) || elapsed <= 0.0f ? 0.0f : (feet - lastFeet) / elapsed;
            lastFeet = feet;

            //--- Only a real way down counts: ground that falls away under his feet, or air below where he last stood. A jump's own fall does not.
            bool grounded = Player.OnGround || Player.Climbing != null;
            bool goingDown = grounded ? wasGrounded : feet > standFeet + DescentClear;
            standFeet = grounded ? feet : standFeet;
            wasGrounded = grounded;

            float wanted = goingDown ? MathHelper.Clamp((speed - DescentFrom) / (DescentFull - DescentFrom), 0.0f, 1.0f) : 0.0f;
            descent = MathHelper.Lerp(descent, wanted, Damp(wanted > descent ? DescentRate : DescentRelease, elapsed));

            if (descent < 0.002f && wanted <= 0.0f)
            {
                descent = 0.0f;
            }
        }

        /// <summary>A critically damped spring toward the target: no speed at the start, none at the end.</summary>
        private static float SmoothDamp(float current, float target, ref float velocity, float smoothTime, float maxSpeed, float elapsed)
        {
            if (elapsed <= 0.0f)
            {
                return current;
            }

            float omega = 2.0f / smoothTime;
            float x = omega * elapsed;
            float decay = 1.0f / (1.0f + x + (0.48f * x * x) + (0.235f * x * x * x));
            float change = MathHelper.Clamp(current - target, -maxSpeed * smoothTime, maxSpeed * smoothTime);
            float temp = (velocity + (omega * change)) * elapsed;

            velocity = (velocity - (omega * temp)) * decay;
            return (current - change) + ((change + temp) * decay);
        }

        /// <summary>Whatever the easing, his head and feet stay inside the frame; the view then goes at his own speed.</summary>
        private void KeepInFrame()
        {
            Rectangle body = Player.CollisionRectangle;
            float lowest = Math.Max(0.0f, (InADeep(body.Center.X) ? WorldBottom : Game2x4.ClientBounds.Height) - viewport.Height);
            float least = Math.Min(body.Bottom - viewport.Height + FootMargin, lowest);
            float most = Math.Max(body.Top - HeadMargin, TopY);

            //--- Drawn back, the margins are on the frame, so they are fewer world pixels; the world's ends are the frame's.
            if (zoom < 1.0f)
            {
                float half = viewport.Height * 0.5f;
                float spill = ZoomSpillY;
                least = Math.Min(body.Bottom - half - ((half - FootMargin) / zoom), lowest - spill);
                most = Math.Max(body.Top - half + ((half - HeadMargin) / zoom), TopY + spill);
            }

            if (least <= most)
            {
                cameraExactY = MathHelper.Clamp(cameraExactY, least, most);
            }
        }

        /// <summary>The view's height with the drawn-back frame's foot kept on the world's floor: the zoom and the height ease apart, and between them the frame looked under the ground.</summary>
        private float OverTheFloor(float y)
        {
            float lowest = Math.Max(0.0f, (InADeep(Player.CollisionRectangle.Center.X) ? WorldBottom : Game2x4.ClientBounds.Height) - viewport.Height);

            //--- Coming up out of a deep the view is still under that floor: it keeps that much, and closes on it at its own ease.
            return zoom >= 1.0f ? y : Math.Min(y, lowest - ZoomSpillY + Math.Max(0.0f, y - lowest));
        }

        /// <summary>Where the view may sink below the first screen; null is the whole chapter.</summary>
        private List<Vector2> deeps;

        /// <summary>Where the camera may draw back over a drop; empty in most chapters, where it never does.</summary>
        private List<RevealModel> reveals = new List<RevealModel>();

        /// <summary>How near the camera is: 1, except while a reveal has it drawn back.</summary>
        private float zoom = 1.0f;

        /// <summary>World pixels the frame shows under his feet, eased; RevealBase is the ordinary framing.</summary>
        private float revealBelow = RevealBase;
        private float revealWanted = RevealBase;
        private float revealVelocity;
        private float revealMinZoom = 1.0f;

        /// <summary>Under his feet at the ordinary framing: 768 less the feet line.</summary>
        private const float RevealBase = 128.0f;

        /// <summary>What a reveal keeps over his feet, his body and some air, and what it shows past the ground it finds.</summary>
        private const float RevealHeadroom = 260.0f;
        private const float RevealClear = 220.0f;

        /// <summary>Coming back, the view goes straight from where it was when he landed to the ordinary framing, never by way of the drop's.</summary>
        private bool revealReturning;
        private float revealReturnFrom;
        private float revealReturnOffset;

        /// <summary>How far under the framing the drop must fall before the way back starts, so a step at the edge does not start it.</summary>
        private const float RevealLetGo = 80.0f;

        /// <summary>Seconds to draw back, and the slower return once he is down.</summary>
        private const float RevealOutSeconds = 0.75f;
        private const float RevealBackSeconds = 1.1f;

        /// <summary>The space between the probes that look for a drop.</summary>
        private const float RevealStep = 40.0f;

        /// <summary>The scale a look up has drawn back to, eased; 1 outside one. Seconds to get there and back.</summary>
        private float lookZoom = 1.0f;
        private float lookVelocity;
        private const float LookSeconds = 1.5f;

        /// <summary>How far across each end of a look's stretch the drawing back eases in, half outside it and half in.</summary>
        private const float LookEase = 560.0f;

        /// <summary>The scale the looks want with him at x: eased by his place across each end, so walking up to one is a slow lean back.</summary>
        private float LookWanted(float x)
        {
            float wanted = 1.0f;

            for (int i = 0; i < reveals.Count; i++)
            {
                RevealModel look = reveals[i];

                if (look.Above <= 0.0f)
                {
                    continue;
                }

                float t = Smooth01(Math.Min(x - look.From, look.To - x) / LookEase + 0.5f);
                float full = MathHelper.Clamp(viewport.Height * FeetLine / look.Above, MathHelper.Clamp(look.Zoom, 0.3f, 1.0f), 1.0f);
                wanted = Math.Min(wanted, MathHelper.Lerp(1.0f, full, t));
            }

            return wanted;
        }

        /// <summary>True while the framing is anything but the ordinary one.</summary>
        private bool Revealing { get { return revealBelow > RevealBase; } }

        private RevealModel RevealAt(float x)
        {
            for (int i = 0; i < reveals.Count; i++)
            {
                if (x >= reveals[i].From && x <= reveals[i].To)
                {
                    return reveals[i];
                }
            }

            return null;
        }

        /// <summary>The deepest drop from his feet within reach either side, the nearer ones counting fully and the farthest fading out.</summary>
        private float DropAround(float x, float feet, RevealModel reveal)
        {
            float best = 0.0f;
            float reach = Math.Max(RevealStep, reveal.Reach);

            for (float d = -reach; d <= reach; d += RevealStep)
            {
                //--- The highest ground from the top of the world, so a roof rising ahead is not read as a drop to its underside.
                if (!TryGroundAt((int)(x + d), TopY, WorldBottom, false, out float ground))
                {
                    continue;
                }

                float near = MathHelper.Clamp((reach - Math.Abs(d)) / (reach * 0.5f), 0.0f, 1.0f);
                best = Math.Max(best, (ground - feet) * Smooth01(near));
            }

            return best;
        }

        /// <summary>Measures the drop round him on the ground in a reveal; holds it while he is in the air, so a fall keeps its view to the end.</summary>
        private void UpdateReveal(float elapsed, bool snap)
        {
            Rectangle body = Player.CollisionRectangle;
            RevealModel reveal = reveals.Count > 0 ? RevealAt(body.Center.X) : null;
            bool down = Player.OnGround || Player.Climbing != null || Player.InWater;

            //--- A look up draws back toward its own scale while he is in its stretch, and has no drop to measure.
            float lookWanted = LookWanted(body.Center.X);

            if (snap)
            {
                lookZoom = lookWanted;
                lookVelocity = 0.0f;
            }
            else if (elapsed > 0.0f)
            {
                lookZoom = SmoothDamp(lookZoom, lookWanted, ref lookVelocity, LookSeconds, 4.0f, elapsed);
                if (Math.Abs(lookZoom - lookWanted) < 0.001f && Math.Abs(lookVelocity) < 0.002f)
                {
                    lookZoom = lookWanted;
                    lookVelocity = 0.0f;
                }
            }

            if (reveal == null || reveal.Above > 0.0f)
            {
                revealWanted = RevealBase;
            }
            else if (down || snap)
            {
                revealMinZoom = MathHelper.Clamp(reveal.Zoom, 0.3f, 1.0f);
                float drop = DropAround(body.Center.X, body.Bottom, reveal);
                //--- No more than the ordinary framing for a drop it already shows; past that, the drop and the ground beyond it.
                revealWanted = Math.Max(RevealBase, drop + (RevealClear * Smooth01((drop - RevealBase) / 200.0f)));
            }

            //--- The way back starts, once he is down and the drop has really gone, from the view as it stands, its middle kept that far from his feet at first.
            if (Revealing && !snap && down && revealWanted < revealBelow - RevealLetGo && !revealReturning)
            {
                revealReturning = true;
                revealReturnFrom = revealBelow;
                revealReturnOffset = cameraExactY + (viewport.Height * 0.5f) - body.Bottom;
            }
            else if (revealWanted > revealBelow + 1.0f)
            {
                revealReturning = false;
            }

            if (snap)
            {
                revealBelow = revealWanted;
                revealVelocity = 0.0f;
                revealReturning = false;
            }
            else if (elapsed > 0.0f)
            {
                float time = revealWanted > revealBelow ? RevealOutSeconds : RevealBackSeconds;
                revealBelow = SmoothDamp(revealBelow, revealWanted, ref revealVelocity, time, 4000.0f, elapsed);

                //--- Settled exactly, so outside a reveal the framing is the ordinary one to the last bit.
                if (Math.Abs(revealBelow - revealWanted) < 0.5f && Math.Abs(revealVelocity) < 2.0f)
                {
                    revealBelow = revealWanted;
                    revealVelocity = 0.0f;
                }
            }

            revealReturning = revealReturning && Revealing;
            zoom = Revealing ? MathHelper.Clamp(viewport.Height / (revealBelow + RevealHeadroom), revealMinZoom, 1.0f) : 1.0f;
            zoom = Math.Min(zoom, lookZoom);

            //--- Never more than the world has to show, top to bottom.
            float room = ((InADeep(body.Center.X) ? WorldBottom : Game2x4.ClientBounds.Height) - TopY);
            zoom = Math.Max(zoom, Math.Min(1.0f, viewport.Height / Math.Max(1.0f, room)));
        }

        /// <summary>How far the drawn-back view reaches past the ordinary one on each side, horizontally and vertically.</summary>
        private float ZoomSpillX { get { return zoom >= 1.0f ? 0.0f : viewport.Width * 0.5f * ((1.0f / zoom) - 1.0f); } }

        private float ZoomSpillY { get { return zoom >= 1.0f ? 0.0f : viewport.Height * 0.5f * ((1.0f / zoom) - 1.0f); } }

        /// <summary>The world the frame shows: the view itself, or more round the same middle while the camera has drawn back.</summary>
        public Rectangle ViewWorld
        {
            get
            {
                if (zoom >= 1.0f)
                {
                    return new Rectangle((int)cameraPosition, (int)cameraY, viewport.Width, viewport.Height);
                }

                float sx = ZoomSpillX;
                float sy = ZoomSpillY;
                int left = (int)Math.Floor(cameraPosition - sx);
                int top = (int)Math.Floor(cameraY - sy);
                return new Rectangle(left, top, (int)Math.Ceiling(viewport.Width + (2.0f * sx)) + 1, (int)Math.Ceiling(viewport.Height + (2.0f * sy)) + 1);
            }
        }

        /// <summary>For --trace: a reveal's framing, what it wants, whether it is on its way back, and the view's height target.</summary>
        public string RevealTrace { get { return Revealing ? string.Format(" [below {0:F0} wanted {1:F0} back {2} vt {3:F0}]", revealBelow, revealWanted, revealReturning, verticalTarget) : string.Empty; } }

        /// <summary>The camera's nearness, 1 except under a reveal.</summary>
        public float Zoom { get { return zoom; } }

        /// <summary>Where a world point lands on the frame, the zoom about the view's middle included.</summary>
        public float ScreenX(float worldX)
        {
            return zoom >= 1.0f ? worldX - cameraPosition : (viewport.Width * 0.5f) + ((worldX - cameraPosition - (viewport.Width * 0.5f)) * zoom);
        }

        public float ScreenY(float worldY)
        {
            return zoom >= 1.0f ? worldY - cameraY : (viewport.Height * 0.5f) + ((worldY - cameraY - (viewport.Height * 0.5f)) * zoom);
        }

        /// <summary>The world x under a point on the frame.</summary>
        public float WorldX(float screenX)
        {
            return zoom >= 1.0f ? cameraPosition + screenX : cameraPosition + (viewport.Width * 0.5f) + ((screenX - (viewport.Width * 0.5f)) / zoom);
        }

        /// <summary>The world-to-frame transform: the view's corner, and while drawn back its scale about the middle.</summary>
        private Matrix WorldTransform(Vector2 kick)
        {
            if (zoom >= 1.0f)
            {
                return Matrix.CreateTranslation(-cameraPosition + kick.X, -cameraY + kick.Y, 0.0f);
            }

            float hw = viewport.Width * 0.5f;
            float hh = viewport.Height * 0.5f;
            return Matrix.CreateTranslation(-(cameraPosition + hw), -(cameraY + hh), 0.0f) * Matrix.CreateScale(zoom, zoom, 1.0f) * Matrix.CreateTranslation(hw + kick.X, hh + kick.Y, 0.0f);
        }

        /// <summary>True where the chapter lets the view sink: inside a deep, or anywhere when it names none.</summary>
        private bool InADeep(float x)
        {
            if (deeps == null || deeps.Count == 0)
            {
                return true;
            }

            for (int i = 0; i < deeps.Count; i++)
            {
                if (x >= deeps[i].X && x <= deeps[i].Y)
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>How far the view is leaning down because he is holding Down, standing still.</summary>
        private float lookOffset;
        private float lookHeld;

        /// <summary>Held this long before the view goes, so a tap of Down never moves it.</summary>
        private const float LookDelay = 0.5f;
        private const float LookDistance = 170.0f;
        private const float LookRate = 4.0f;

        /// <summary>Leans the view down while he stands still holding Down, and back when he lets go or moves.</summary>
        private void UpdateLook(float elapsed)
        {
            bool looking = Player.OnGround && Player.Climbing == null && Math.Abs(Player.CurrentVelocity.X) < 1.0f
                && Controls.Held(Act.Down);

            lookHeld = looking ? lookHeld + elapsed : 0.0f;
            float wanted = lookHeld >= LookDelay ? LookDistance : 0.0f;
            lookOffset = MathHelper.Lerp(lookOffset, wanted, Math.Min(1.0f, elapsed * LookRate));
        }

        /// <summary>
        /// Where the camera wants to be: the margin-driven position plus the eased look-ahead.
        /// </summary>
        private float CameraTarget(float elapsed, bool easeLookAhead)
        {
            // Driven by how fast the player is actually travelling, not by which way they face.
            // Facing flips on a single tap and asked the view to swing the full width twice over.
            float desired = MathHelper.Clamp(Player.Direction.X / LookAheadFullSpeed, -1.0f, 1.0f)
                * LookAheadDistance;

            // Eased so a direction change pans the view rather than snapping it.
            lookAhead = easeLookAhead
                ? MathHelper.Lerp(lookAhead, desired, Damp(LookAheadRate, elapsed))
                : desired;

            // Damping only ever approaches its target, so without this the lead keeps creeping
            // by fractions forever and drags the camera's decimals along with it.
            if (Math.Abs(desired - lookAhead) < LookAheadSettleEpsilon)
            {
                lookAhead = desired;
            }

            // Absolute, not relative to where the camera already is. Returning
            // "cameraPosition + lookAhead" made the target recede as the camera chased it,
            // so the view crept forwards every frame and never settled.
            //
            // Centred on the collider, not Position.X: Position.X is the sprite's left edge, so
            // framing on it added the same half-width bias whichever way the player faced, and
            // left more room behind when walking left than ahead when walking right.
            float focus = Player.CollisionRectangle.Center.X + lookAhead;
            float lowest = focus - (viewport.Width - marginWidth);
            float highest = focus - marginWidth;

            if (lowest > highest)
            {
                float middle = (lowest + highest) * 0.5f;
                lowest = middle;
                highest = middle;
            }

            marginLeft = cameraPosition + marginWidth;
            marginRight = cameraPosition + viewport.Width - marginWidth;

            // Hold still while the focus is already framed; move the least amount otherwise.
            float target = MathHelper.Clamp(cameraPosition, lowest, highest);
            return MathHelper.Clamp(target, 0.0f, maxCameraPosition);
        }

        /// <summary>
        /// Below this the camera is placed exactly on target, so it stops churning sub-pixel
        /// values forever; exponential damping only ever approaches its target.
        /// </summary>
        private const float CameraSettleEpsilon = 0.05f;

        /// <summary>
        /// Below this the look-ahead is placed exactly on its target, for the same reason.
        /// </summary>
        private const float LookAheadSettleEpsilon = 0.5f;

        /// <summary>
        /// The smoothed camera before snapping. Kept fractional so the easing is not swallowed
        /// by rounding; cameraPosition is the whole-pixel value everything else reads.
        /// </summary>
        private float cameraExact;

        //--- What the last cull left switched on, so the next one knows what to switch off without
        //--- walking the whole level. Reused, never reallocated.
        private readonly List<StillObject> visibleSolids = new List<StillObject>();
        private readonly List<StillObject> cullCandidates = new List<StillObject>();

        //--- Reused by ClearanceAbove, so a headroom test does not allocate every frame.
        private readonly List<StillObject> clearanceCandidates = new List<StillObject>();

        private void ScrollCamera(float elapsed)
        {
            if (focusRemaining > 0.0f)
            {
                focusRemaining -= elapsed;
            }

            //--- Toward the cutaway while it holds, back to the player once it expires. The same
            //--- ramp both ways, so the return is as unhurried as the departure.
            float wanted = focusRemaining > 0.0f ? 1.0f : 0.0f;
            focusBlend = MathHelper.Clamp(
                focusBlend + (wanted > focusBlend ? 1.0f : -1.0f) * (elapsed / FocusBlendSeconds),
                0.0f,
                1.0f);

            UpdateReveal(elapsed, false);
            float target = CameraTarget(elapsed, true);

            cameraExact = System.Math.Abs(target - cameraExact) < CameraSettleEpsilon
                ? target
                : MathHelper.Lerp(cameraExact, target, Damp(CameraFollowRate, elapsed));

            if (focusBlend > 0.0f)
            {
                //--- Smoothstep: zero velocity at both ends, so nothing lurches when the beat starts.
                float eased = focusBlend * focusBlend * (3.0f - (2.0f * focusBlend));
                float focusTarget = MathHelper.Clamp(focusX - (viewport.Width * 0.5f), 0.0f, maxCameraPosition);

                cameraExact = MathHelper.Lerp(cameraExact, focusTarget, eased);
            }

            cameraExact = MathHelper.Clamp(cameraExact, 0.0f, CameraRightmost);

            //--- Drawn back, the frame's own sides stay inside the chapter.
            if (zoom < 1.0f)
            {
                float spill = ZoomSpillX;
                cameraExact = spill * 2.0f <= CameraRightmost ? MathHelper.Clamp(cameraExact, spill, CameraRightmost - spill) : CameraRightmost * 0.5f;
            }

            // Whole pixels. World sprites sit on the grid, so a fractional camera made them
            // shear against the smoothly-scrolling parallax by a pixel every time it crossed .5.
            cameraPosition = (float)System.Math.Round(cameraExact);

            UpdateDescent(elapsed);
            float targetY = CameraTargetY();

            if (System.Math.Abs(targetY - cameraExactY) < CameraSettleEpsilon && System.Math.Abs(cameraVelocityY) < 1.0f)
            {
                cameraExactY = targetY;
                cameraVelocityY = 0.0f;
            }
            else
            {
                cameraExactY = SmoothDamp(cameraExactY, targetY, ref cameraVelocityY, VerticalSmoothTime, VerticalMaxSpeed, elapsed);
            }

            KeepInFrame();
            cameraY = (float)System.Math.Floor(OverTheFloor(cameraExactY));
        }

        /// <summary>
        /// Places the camera on its target immediately, for spawns and checkpoint restarts.
        /// </summary>
        public void SnapCamera()
        {
            UpdateReveal(0.0f, true);
            cameraExact = CameraTarget(0.0f, false);
            cameraPosition = (float)System.Math.Round(cameraExact);

            descent = 0.0f;
            lastFeet = float.NaN;
            standFeet = Player.CollisionRectangle.Bottom;
            cameraVelocityY = 0.0f;
            cameraExactY = CameraTargetY(true);
            cameraY = (float)System.Math.Round(cameraExactY);
        }

        /// <summary>Kicks the view by the given amplitude in pixels. A stronger shake overrides a weaker one in flight.</summary>
        public void ShakeCamera(float amplitude)
        {
            shake = Math.Max(shake, amplitude);
        }

        /// <summary>Cuts the view away to a point in the world for a while, then lets it ease back to the player.</summary>
        public void FocusCamera(float worldX, float seconds)
        {
            focusX = worldX;
            focusRemaining = seconds;
        }

        /// <summary>True while the camera is anywhere but on the player, the return trip included.</summary>
        public bool CameraIsFocused
        {
            get { return focusBlend > 0.0f; }
        }

        /// <summary>Whole-pixel shake offset, decayed on real time so hitstop holds the kick rather than eating it.</summary>
        private Vector2 ShakeOffset(float elapsed)
        {
            if (shake <= 0.05f)
            {
                shake = 0.0f;
                return Vector2.Zero;
            }

            shakePhase += elapsed;
            shake *= 1.0f - Damp(ShakeDecayRate, elapsed);

            //--- Two unrelated frequencies, so the kick does not read as a clean wobble.
            return new Vector2(
                (float)Math.Round(shake * (float)Math.Sin(shakePhase * 61.0f)),
                (float)Math.Round(shake * (float)Math.Sin(shakePhase * 47.0f)));
        }

        /// <summary>
        /// Frame-rate independent lerp factor: the fraction of the remaining gap to close this step.
        /// </summary>
        private static float Damp(float rate, float elapsed)
        {
            return 1.0f - (float)Math.Exp(-rate * elapsed);
        }

        /// <summary>
        /// Runs every frame. It used to be gated on the camera having moved, with a dirty flag for
        /// the cases that gate missed — a teleported view, a mid-chapter spawn — and it still missed
        /// a platform travelling out of shot while the player stood still. Now that culling costs the
        /// size of the view rather than the size of the chapter, the gate is not worth its bugs.
        /// </summary>
        private void ControlWorldObjectsDrawingActivation()//--- X Axis movement Only
        {
            Rectangle viewportWorld = ViewWorld;

            //--- The world's whole height, not the view's: the view lags a fall, and a floor below it was not there to land on.
            //--- Wider than the view on both sides: the camera moves after this, and what it uncovers must already be on.
            const int Offset = 60;
            var viewportWorldWithOffset = new Rectangle(viewportWorld.X - Offset, (int)TopY, viewportWorld.Width + (2 * Offset), (int)(WorldBottom - TopY));

            //--- Through the broadphase rather than over every solid in the chapter. Only what was
            //--- visible last pass can need switching off, and only what the index returns can need
            //--- switching on, so the work is the size of the view and not the size of the level.
            for (int i = 0; i < visibleSolids.Count; i++)
            {
                visibleSolids[i].ActiveInScreen = false;
            }

            visibleSolids.Clear();
            QuerySolids(viewportWorldWithOffset, cullCandidates);

            for (int i = 0; i < cullCandidates.Count; i++)
            {
                StillObject solid = cullCandidates[i];

                if (viewportWorldWithOffset.Intersects(solid.CollisionRectangle))
                {
                    solid.ActiveInScreen = true;
                    visibleSolids.Add(solid);
                }
            }

            //--- A picture much wider than its solid (a cistern solid only in one wall, a fence by its line) shows while any of it is in view.
            for (int i = 0; i < drawnWide.Count; i++)
            {
                StillObject wide = drawnWide[i];

                if (!wide.ActiveInScreen && viewportWorldWithOffset.Intersects(wide.PictureRectangle))
                {
                    wide.ActiveInScreen = true;
                    visibleSolids.Add(wide);
                }
            }

            ActivateSquare(viewportWorldWithOffset);

            // enemies
            for (int i = 0; i < EnemySprites.Count(); i++)
            {
                Sprite enemy = EnemySprites.ElementAt(i);
                if (enemy.ActiveInScreen)
                {
                    if (!viewportWorldWithOffset.Intersects(enemy.CollisionRectangle))
                    {
                        enemy.ActiveInScreen = false;
                    }
                }
                else
                {
                    if (viewportWorldWithOffset.Intersects(enemy.CollisionRectangle))
                    {
                        enemy.ActiveInScreen = true;
                    }
                }
            }

            // actors - null until LoadActors has run
            if (this.LevelStep1Actor != null)
            {
                this.LevelStep1Actor.ActiveInScreen = viewportWorldWithOffset.Intersects(this.LevelStep1Actor.CollisionRectangle);
            }

            if (this.LevelEndActor != null)
            {
                this.LevelEndActor.ActiveInScreen = viewportWorldWithOffset.Intersects(this.LevelEndActor.CollisionRectangle);
            }

        }
    }
}
