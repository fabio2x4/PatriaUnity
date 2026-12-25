using System.Collections.Generic;
using System.Text.Json.Serialization;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Sprites;
using PMGuanabo2x4.Sprites.Characters;

namespace PMGuanabo2x4
{
    public enum Intent { None, Still, Responsive, Moving, Sloped, SlopedMoving, Friend, Foe, Neutral, Guitar, Morph, Spit, EvolvedFoe, Pushable, Door, Pendulum, Rope, Pulley, Water, Pickup, Climbable, Creature, Falls, Mist, Leaves, Boards, Trough, Spring, Fence, Wheel, Carriage, Grass };
    public enum LayerType { Top, Bottom };
    public enum StatusShowingType { Player, All };
    public enum ObjectStage { Asleep, Stage1, Stage2, Stage3, Stage4, Stage5, Dead };
    public enum ParticleEngineType { Common, First, Second, Third, Fourth, Fifth, Rain, Smoke, ObjectExplosion };
    public enum ParticleEngineLifeTimeMode { Ephemeral, Timeless };
    public enum GameState { Start, InGame, End };
    public enum CollisionType { LineCircle, RectangleRectangle };

    /// <summary>
    /// Which axis a collision pass resolves. One at a time avoids least-penetration corner snags.
    /// </summary>
    public enum CollisionAxis
    {
        /// <summary>
        /// Legacy least-penetration behaviour, both axes at once.
        /// </summary>
        Both,
        Horizontal,
        Vertical
    };

    /// <summary>The story runs L1 (Montecristi) to L11 (Dos Ríos) on Martí's road, L8 and L12 played as Maceo, then L13 and L14 as Gómez; the test levels sit apart from L21.</summary>
    public enum GameLevel
    {
        Start = 0,
        L1 = 1,
        L2 = 2,
        L3 = 3,
        L4 = 4, // la Cueva de Juan Ramírez, 12 April (L4_PLAN.md)
        L5 = 5, // Rancho de Tavera, 14 and 15 April: the three lomas (CHAPTERS_PLAN.md)
        L6 = 6, // la loma de Pavano, 18 April
        L7 = 7, // Arroyo Hondo and the march to the Jaibo, 25 April: the monte, el cañaveral and the ingenio (one chapter since 2026-12-04)
        L8 = 8, // the road to La Mejorana, 5 May, played by Maceo: the casa de tabaco (L9 until 2026-12-04)
        L9 = 9, // La Mejorana, 5 May: the three together
        L10 = 10, // Baraguá and the Cauto, 7 to 12 May (Hato del Medio fused in, 2026-12-04)
        L11 = 11, // Dos Ríos, 13 to 17 May: the diary's last days
        L12 = 12, // la Trocha, November 1895, played by Maceo: to Gómez's camp
        L13 = 13, // La Habana, 24 February 1899, played by Gómez
        L14 = 14, // la Quinta de los Molinos, March 1899, played by Gómez: the end, and the poster after it
        L21 = 21, // the Dos Ríos skeleton
        L22 = 22, // Enceladus
        L23 = 23, // Hyperion
        L24 = 24, // Iapetus
        L25 = 25, // the phases' test bed
    };

    public static class GameLevels
    {
        /// <summary>L21 and after are test beds, opened only by --level, never by the story, the map or Continue.</summary>
        public static bool IsTest(this GameLevel level)
        {
            return level >= GameLevel.L21;
        }
    }

    public interface ISpriteModelBase { }

    /// <summary>
    /// World object description. The "kind" discriminator lets a mixed list round-trip through JSON.
    /// </summary>
    [JsonPolymorphic(TypeDiscriminatorPropertyName = "kind")]
    [JsonDerivedType(typeof(StillObjectModel), "still")]
    [JsonDerivedType(typeof(MovingObjectModel), "moving")]
    [JsonDerivedType(typeof(SlopedObjectModel), "sloped")]
    [JsonDerivedType(typeof(SlopedMovingObjectModel), "slopedMoving")]
    [JsonDerivedType(typeof(PushableObjectModel), "pushable")]
    [JsonDerivedType(typeof(CrateObjectModel), "crate")]
    [JsonDerivedType(typeof(DoorObjectModel), "door")]
    [JsonDerivedType(typeof(PendulumObjectModel), "pendulum")]
    [JsonDerivedType(typeof(RopeObjectModel), "rope")]
    [JsonDerivedType(typeof(PulleyObjectModel), "pulley")]
    [JsonDerivedType(typeof(WaterObjectModel), "water")]
    [JsonDerivedType(typeof(PickupObjectModel), "pickup")]
    [JsonDerivedType(typeof(ClimbableObjectModel), "climbable")]
    [JsonDerivedType(typeof(CreatureModel), "creature")]
    [JsonDerivedType(typeof(FallsObjectModel), "falls")]
    [JsonDerivedType(typeof(MistObjectModel), "mist")]
    [JsonDerivedType(typeof(LeavesObjectModel), "leaves")]
    [JsonDerivedType(typeof(BoardsObjectModel), "boards")]
    [JsonDerivedType(typeof(TroughObjectModel), "trough")]
    [JsonDerivedType(typeof(SpringObjectModel), "spring")]
    [JsonDerivedType(typeof(FenceObjectModel), "fence")]
    [JsonDerivedType(typeof(WheelObjectModel), "wheel")]
    [JsonDerivedType(typeof(CarriageObjectModel), "carriage")]
    [JsonDerivedType(typeof(GrassObjectModel), "grass")]
    public class SpriteModelBase : ISpriteModelBase
    {
        /// <summary>Optional name, so something else in the level file can refer to this object.</summary>
        public string Id { get; set; }

        public string TextureName { get; set; }
        public float Scale { get; set; }
        public Intent Intent { get; set; }

        /// <summary>Damage this does to the player on contact. Zero, the default, is harmless.</summary>
        public int Hurts { get; set; }

        /// <summary>True for something drawn in the world that bodies walk straight through, like an arc of current.</summary>
        public bool Passable { get; set; }

        /// <summary>Damage it absorbs before it is destroyed. Zero, the default, cannot be broken at all.</summary>
        public int Toughness { get; set; }

        /// <summary>Signal published where it breaks, so the crash, the dust and the shake are level data.</summary>
        public string BreakSignal { get; set; }

        /// <summary>Signal that breaks it outright, no shot needed: a weight on a plate bringing down a stump.</summary>
        public string BreaksOn { get; set; }

        /// <summary>What it goes to when it breaks. Pieces, the default, shakes its own picture apart.</summary>
        public BreakStyle BreaksInto { get; set; }

        /// <summary>Breaks when the player or a crate drops onto it from at least this many pixels. Zero, the default, never.</summary>
        public float BreaksUnder { get; set; }

        /// <summary>A crate that breaks itself when it lands from a drop of at least this many pixels. Zero, the default, never.</summary>
        public float BreaksOnLanding { get; set; }

        /// <summary>Signal that makes it appear; until then it is neither drawn nor solid. What a crate holds is revealed this way.</summary>
        public string HiddenUntil { get; set; }

        /// <summary>Signal on which it is gone if it was there and there if it was gone: a lever's up and down pictures at every pull.</summary>
        public string FlipsOn { get; set; }

        /// <summary>Gone at the start, for FlipsOn to bring: the lever's pulled picture.</summary>
        public bool StartsHidden { get; set; }

        /// <summary>A lever's arm, turned on its pivot as he hauls on it.</summary>
        public LeverModel Lever { get; set; }

        /// <summary>How it comes to its place on a signal, from where the picture before it stood.</summary>
        public ArriveModel Arrives { get; set; }

        /// <summary>Signal on which it rolls over about its long axis and is gone: a boat turned over, its upturned hull flattening edge-on as it lifts.</summary>
        public string RollsOn { get; set; }

        /// <summary>True for what HiddenUntil shows as the second half of such a roll: it opens out from edge-on and settles, solid only once down.</summary>
        public bool RollsIn { get; set; }

        /// <summary>Seconds the whole roll takes, out and in; the two halves of one roll give the same. Zero takes 0.9.</summary>
        public float RollSeconds { get; set; }

        /// <summary>Published by a RollsIn as it settles: the thud, and what waited for it to be down.</summary>
        public string RollLands { get; set; }

        /// <summary>[from, to] in world x: only that part of its picture is drawn, a front cut away at a wall.</summary>
        public float[] Cut { get; set; }

        /// <summary>[from, to, fall] by the view's middle, as a layer's: drawn only there, coming in over fall. Never changes what is solid.</summary>
        public float[] Shown { get; set; }

        /// <summary>[from, to, fall] by the view's middle: gone over that stretch, fading out over fall.</summary>
        public float[] Hidden { get; set; }

        /// <summary>"#RRGGBB" its picture is multiplied by, as a layer's; null for its own colours. Drawing only.</summary>
        public string Tint { get; set; }

        /// <summary>A threshold's Id (Level.Thresholds.cs): outside of it, drawn whole until the swap and only on the outside side after;
        /// inside of it, not drawn until the swap and only on the inside side after. Drawing only.</summary>
        public string Outside { get; set; }
        public string Inside { get; set; }

        /// <summary>A turn's Id (Level.Turns.cs): its picture was drawn through that turn's lens and re-seen as the view moves. Drawing only.</summary>
        public string Turn { get; set; }

        /// <summary>A second picture at the same place and scale, drawn in front of the player: the near lip of a path, its stones and roots.</summary>
        public string FrontTexture { get; set; }

        /// <summary>A ledge he jumps up through from below and stands on from above; Down and jump drops him through.</summary>
        public bool OneWay { get; set; }

        /// <summary>Cover: a doorway or a stack of barrels he stands in, where a watcher's light does not find him.</summary>
        public bool Hides { get; set; }

        /// <summary>Signal that arms this hazard, which is how a trap is set again after it has been made safe.</summary>
        public string ArmsOn { get; set; }

        /// <summary>Signal that makes this hazard safe: the lever at the end of the corridor of spikes.</summary>
        public string DisarmsOn { get; set; }

        /// <summary>True if it is safe until ArmsOn fires. Without that signal it is safe for the whole chapter.</summary>
        public bool StartsDisarmed { get; set; }

        /// <summary>Seconds it is live in each pulse. Zero, the default, does not pulse: it is simply always on.</summary>
        public float OnSeconds { get; set; }

        /// <summary>Seconds it is dead between pulses.</summary>
        public float OffSeconds { get; set; }

        /// <summary>Seconds into the cycle it starts, so a row of arcs can alternate rather than flash as one.</summary>
        public float PhaseSeconds { get; set; }

        /// <summary>Seconds it holds the player who steps in it. Zero, the default, catches nobody.</summary>
        public float HoldsFor { get; set; }

        /// <summary>Signal published as the jaws close, for the snap and the shake.</summary>
        public string SnapSignal { get; set; }

        /// <summary>Signal published when he pulls free of it.</summary>
        public string FreedSignal { get; set; }

        /// <summary>Art for the sprung trap. Without it the jaws never visibly close, which reads as broken.</summary>
        public string ShutTexture { get; set; }

        /// <summary>True for a body that rides the surface of water instead of sinking through it.</summary>
        public bool Floats { get; set; }

        /// <summary>Seconds a body bobs on water before it goes down, slowly, and is gone past the water's floor: a machine's ball in the sea. Zero never sinks.</summary>
        public float Sinks { get; set; }

        /// <summary>True for a body that goes by one-way ledges rather than onto them: a ball rolling down the beach beside a wharf.</summary>
        public bool PassesLedges { get; set; }

        /// <summary>True for a heavy body whose landing shakes the view a little and lifts dust off what it lands on: a machine's ball.</summary>
        public bool Thuds { get; set; }

        /// <summary>Pixels it sinks while the player stands on it. Zero, the default, does not give.</summary>
        public float Give { get; set; }

        /// <summary>Mud: the share of his top speed he keeps while standing on it, 0 to 1. Zero, the default, does not slow.</summary>
        public float Slows { get; set; }

        /// <summary>How well feet hold on its top, 0 to 1: wet bark under 1 lets him slide. Zero, the default, is ground.</summary>
        public float Grip { get; set; }

        /// <summary>Extra pixels of sink per 100px/s of landing speed, so a fall from higher presses deeper. Zero uses the default, 1.5.</summary>
        public float GiveImpact { get; set; }

        /// <summary>Seconds it takes to come back once he leaves. Zero uses the default.</summary>
        public float GiveReturn { get; set; }

        /// <summary>How far it overshoots coming back, 0 to 1: a cap wobbles, a plank does not.</summary>
        public float GiveBounce { get; set; }

        /// <summary>How much of the sink is the picture flattening rather than moving, 0 to 1. A cap squashes; a plank moves.</summary>
        public float GiveSquash { get; set; }

        /// <summary>The ways it may fall over about its foot, each on its own signal; the first to come takes it: a deadfall, a dead tree felled.</summary>
        public List<ToppleModel> Topples { get; set; }

        /// <summary>A turning picture lit in relief as it turns (ReliefPicture: a rolling ball, a falling trunk, a tumbling rock); absent is true, false keeps it flat.</summary>
        public bool? Relief { get; set; }
    }

    /// <summary>One way a solid falls over: the signal, how far it turns about its foot, and what it is once down.</summary>
    public class ToppleModel
    {
        public string On { get; set; }

        /// <summary>Degrees it turns about its foot: plus falls east, minus west. Zero takes 90.</summary>
        public float Degrees { get; set; }

        /// <summary>Seconds the fall takes, gathering speed. Zero takes 0.8.</summary>
        public float Seconds { get; set; }

        /// <summary>False lies as scenery once down, a log fallen into a pit; true, the default, is a solid to walk on: a bridge.</summary>
        public bool Solid { get; set; } = true;

        /// <summary>The blow it strikes a body it sweeps through as it falls. Zero strikes nothing.</summary>
        public int Hurts { get; set; }

        /// <summary>Published as it lands, for the thud, the dust and the shake.</summary>
        public string Lands { get; set; }
    }

    public class AnimatedSpriteModel : SpriteModelBase
    {
        public AnimatedSpriteModel()
        {
            this.Positions = new List<Vector2>();
        }

        public AnimatedSpriteModel(Character character)
        {
            this.Character = character;
            this.Positions = new List<Vector2>();

            // fields that are part of Character. Should be removed somewhere in time
            this.TextureName = character.TextureName;
            this.Scale = character.Scale;
            this.Intent = character.Intent;
            this.SheetSize = character.SheetSize;
            this.FrameSize = character.FrameSize;
            this.CollisionCueName = character.TakeHitCueName;
            this.MillisecondsPerFrame = character.MillisecondsPerFrame;
        }

        public Character Character { get; set; }

        /// <summary>
        /// Resolved at load time from TextureName; never part of the level file.
        /// </summary>
        [JsonIgnore]
        public Texture2D Texture { get; set; }
        public Point SheetSize { get; set; }
        public Point FrameSize { get; set; }
        public string CollisionCueName { get; set; }
        public int MillisecondsPerFrame { get; set; }

        /// <summary>Signal that brings this sprite into the world. Absent places it at load time.</summary>
        public string SpawnsOn { get; set; }

        /// <summary>
        /// Collection of positions where the sprite will appear in the world.
        /// </summary>
        public IEnumerable<Vector2> Positions { get; set; }
    }

    public class StillObjectModel : SpriteModelBase
    {
        public Point Position { get; set; }

        /// <summary>The solid part as x, y, width, height in picture pixels, for a shape whose drawn edge is not where it should be met. Measured from the alpha when absent.</summary>
        public int[] Box { get; set; }

        /// <summary>Scenery off the line he walks: 1 is the world, under 1 behind it and slower, over 1 in front and faster. Never solid.</summary>
        public float Depth { get; set; }

        /// <summary>The far half of a path's top face: scenery at exactly the world's rate, drawn behind everything that stands on the path.</summary>
        public bool Tread { get; set; }

        /// <summary>For a tread laid over ground art whose top edge was not lowered for it, that ground's Id: drawn just in front of it.</summary>
        public string Over { get; set; }

        /// <summary>For scenery in front: how far it goes toward the key ink, 0 to 1. Absent, the nearer the darker.</summary>
        public float? Darkness { get; set; }

        /// <summary>For scenery behind: how far it washes toward the haze, 0 to 1. Absent, the further the paler.</summary>
        public float? Fade { get; set; }

        /// <summary>Drawn mirrored, so one picture can stand in more than one place.</summary>
        public bool FlipX { get; set; }

        /// <summary>For scenery in front: thins while it covers the player. Off by default; better kept off the line he walks.</summary>
        public bool FadesOverPlayer { get; set; }

        /// <summary>A column taller than the view, as a royal palm's trunk: its picture repeated up and down past both edges at any camera height.</summary>
        public bool Tall { get; set; }

        /// <summary>For a tall prop, the picture its column stands on, placed at Position; the column then rises from it and never shows below.</summary>
        public string Foot { get; set; }

        /// <summary>For scenery behind: the "#RRGGBB" it washes toward instead of the chapter's haze.</summary>
        public string HazeColor { get; set; }

        /// <summary>Degrees it swings either way about SwayPivot in the wind: a frond, a fern, a hanging liana. Zero is still.</summary>
        public float Sway { get; set; }

        /// <summary>The point it swings about, in picture pixels. Absent is the middle of its foot.</summary>
        public Point? SwayPivot { get; set; }

        /// <summary>Degrees its strongest gust turns it in a Breeze chapter; absent takes Content/Breeze.json's for its picture, 0 keeps it still.</summary>
        public float? Lean { get; set; }

        /// <summary>Degrees a second it turns about SwayPivot (the middle, when absent) at a lull's wind, faster in a gust: a windmill's wheel.</summary>
        public float Spin { get; set; }

        /// <summary>With Spin: still until this signal, then turning at Spin whatever the wind, coming up to speed over a few seconds (L14's mill wheel once the water runs).</summary>
        public string SpinsAfter { get; set; }

        /// <summary>A lamp, a lit window: how far round GlowAt its light lifts the night, and how much at its middle. Zero gives none.</summary>
        public float Glow { get; set; }
        public float GlowStrength { get; set; } = 0.8f;

        /// <summary>Where the light is, in picture pixels. Absent is the middle of the picture.</summary>
        public Point? GlowAt { get; set; }

        /// <summary>Signal after which its light is DimTo of itself: the fogón down to its ember by morning.</summary>
        public string DimsOn { get; set; }

        /// <summary>Share of its light left once DimsOn has fired, 0 to 1.</summary>
        public float DimTo { get; set; }

        /// <summary>The "#RRGGBB" its light lays on what it lights: firelight's amber on a cave wall. Absent lifts the night and adds no colour.</summary>
        public string GlowColor { get; set; }

        /// <summary>Flames this tall, moving, their foot at FlameAt in picture pixels (GlowAt when absent). Zero gives none.</summary>
        public float Flame { get; set; }
        public Point? FlameAt { get; set; }

        /// <summary>Seconds its light is on, off, on, off... over and over, a heliograph's lamp signalling; absent burns steadily.</summary>
        public float[] Blink { get; set; }
    }

    /// <summary>A light with no object of its own: a "Shaft" down through a gap with dust in it, "Fireflies" in a box, or a plain "Glow".</summary>
    public class LightModel
    {
        public string Kind { get; set; }

        /// <summary>A shaft's top middle, the fireflies' box's corner, a glow's middle.</summary>
        public Vector2 Position { get; set; }

        /// <summary>A shaft's breadth and length, the fireflies' box, a glow's reach in X.</summary>
        public Point Size { get; set; }

        /// <summary>Degrees a shaft leans from straight down, its foot going west for a plus.</summary>
        public float Rake { get; set; }

        public string Color { get; set; }
        public float Strength { get; set; } = 0.5f;

        /// <summary>Fireflies in the box, or motes of dust in the shaft.</summary>
        public int Count { get; set; }

        public string ShownAfter { get; set; }
        public string HiddenAfter { get; set; }

        /// <summary>A shaft drawn over the backdrop and under the world, so it lights the dark behind him and never pales what it crosses.</summary>
        public bool Behind { get; set; }

        /// <summary>The threshold (Level.Thresholds.cs) it is inside of, by Id: it comes up as the inside sweeps in, gone while he is out.</summary>
        public string Inside { get; set; }

        /// <summary>Set each frame from Inside: how much of it is there, and whether it has been set yet.</summary>
        [JsonIgnore]
        public float Share { get; set; } = 1.0f;
        [JsonIgnore]
        public bool ShareSet { get; set; }

        /// <summary>Its strength as drawn this frame.</summary>
        [JsonIgnore]
        public float Lit => Strength * Share;
    }

    /// <summary>A room in the chapter's own world, as the ingenio is (Fabio, 2026-11-13: no transition): its dark between two signals.</summary>
    public class RoomModel
    {
        public float From { get; set; }
        public float To { get; set; }

        /// <summary>How dark, 0 to 1, and how far in from each end it takes to come on.</summary>
        public float Dark { get; set; } = 0.6f;
        public float Fall { get; set; }

        /// <summary>The roof's world y, dark only under it; null for dark the whole height.</summary>
        public float? Top { get; set; }

        /// <summary>The light left in it, "#RRGGBB": set, the room is lit by a light map multiplied over it (ink stays ink, the lights show true colour) instead of the night's dark laid over it.</summary>
        public string Ambient { get; set; }

        /// <summary>With Ambient: the light high up under its vault, fading to Ambient by the world y VaultTo.</summary>
        public string Vault { get; set; }
        public float VaultFrom { get; set; }
        public float VaultTo { get; set; }

        /// <summary>With Ambient: how much more a shaft lights what it falls on than the dust it shows in the air.</summary>
        public float ShaftReveal { get; set; } = 2.4f;

        /// <summary>Dark only once ShownAfter has fired and until HiddenAfter has.</summary>
        public string ShownAfter { get; set; }
        public string HiddenAfter { get; set; }

        /// <summary>The threshold (Level.Thresholds.cs) it is inside of, by Id: dark only on the inside of its sweeping line, none while he is out.</summary>
        public string Inside { get; set; }
    }

    /// <summary>A stretch where the camera draws back over a drop near him, so he sees where he will land; the view returns once he is down.</summary>
    public class RevealModel
    {
        public float From { get; set; }
        public float To { get; set; }

        /// <summary>The farthest it draws back, as a scale: 0.55 shows nearly twice as much each way.</summary>
        public float Zoom { get; set; } = 0.6f;

        /// <summary>How far either side of him a drop is looked for; nearer drops count fully, the farthest fade out.</summary>
        public float Reach { get; set; } = 900.0f;

        /// <summary>Over his feet instead of a drop: while he is in the stretch the camera draws back to show this much world over them, to
        /// look up at something tall (L2's church front); 0 is a drop reveal.</summary>
        public float Above { get; set; }
    }

    /// <summary>A wall the view goes through into a building, as Inside's: once his middle crosses the wall's line, the line between what is
    /// drawn outside and inside sweeps from the view's inside edge to the wall, the wall's thickness riding on it, on a clock.</summary>
    public class ThresholdModel
    {
        public string Id { get; set; }

        /// <summary>The wall's outer face in world x: the line the two sides meet at.</summary>
        public float X { get; set; }

        /// <summary>Where his middle must be past to go in, when not at X: further in than a swing outside can carry him (L5's loft opening).</summary>
        public float? At { get; set; }

        /// <summary>"Right" when the inside is east of X, "Left" when west.</summary>
        public string Into { get; set; } = "Right";

        /// <summary>"#RRGGBB" of the dark; near black by default.</summary>
        public string Ink { get; set; }

        /// <summary>A signal it waits for (the door open); until then the outside is all there is.</summary>
        public string After { get; set; }

        /// <summary>How long the line between outside and inside takes to sweep from the view's edge to the wall once his middle crosses X,
        /// in seconds; run back coming out.</summary>
        public float Seconds { get; set; } = 0.8f;

        /// <summary>The wall's thickness in world x on the inside side of X, where the band riding the line settles: its drawn section.</summary>
        public float Thickness { get; set; } = 110.0f;

        /// <summary>A picture of the wall cut through, its layers top to bottom, drawn at Thickness x Near across; and the world y of its top.
        /// Absent, the band is the ink.</summary>
        public string Band { get; set; }
        public float BandTop { get; set; }

        /// <summary>A picture of the wall's face running from the cut back to his line, stretched across as much of it as shows.</summary>
        public string Face { get; set; }

        /// <summary>The depth the wall is cut at, nearer than his line (1): the cut slides past the view faster than the world, so the
        /// band widens and goes off the view's outside edge as he walks in.</summary>
        public float Near { get; set; } = 1.3f;

        /// <summary>Where the band rests in world x as he crosses X, against a drawn wall (the church front's south wall where the west wall's
        /// inner face meets it); it goes to its true place as he walks Settle further in. Absent, it is at its true place from the first.</summary>
        public float? Anchor { get; set; }
        public float Settle { get; set; } = 240.0f;

        /// <summary>Where the inside ends, for what keeps its own people (a street's): past it they are outside again. Absent, it never ends.</summary>
        public float? To { get; set; }
    }

    /// <summary>A front drawn in perspective (tools/ballpen/church.py) seen again from where the view is: each pixel slides by its depth on
    /// the face, so the far parts lag the view and the near parts outrun it, and the face turns as Inside's do.</summary>
    public class TurnModel
    {
        public string Id { get; set; }

        /// <summary>The lens the picture was drawn with: distance, turn and tilt in degrees, the eye's height over the foot.</summary>
        public float[] Lens { get; set; }

        /// <summary>The world point the lens is anchored at (the portal's foot): it never moves.</summary>
        public Vector2 Anchor { get; set; }

        /// <summary>The view's middle in world x where the picture is as drawn.</summary>
        public float Rest { get; set; }

        /// <summary>How much of the true slide is used: 1 is the lens's own, 0 is the flat picture.</summary>
        public float Strength { get; set; } = 1.0f;
    }

    /// <summary>A stretch where the distance washes toward a colour of its own, as Gris's goes rose: faded in and out over Fall.</summary>
    public class HazeSpanModel
    {
        public float From { get; set; }
        public float To { get; set; }
        public float Fall { get; set; }
        public string Color { get; set; }
    }

    /// <summary>Leaves coming down over a stretch, fluttering: on the ground they lie a moment and go, on water they ride its current.</summary>
    public class LeavesObjectModel : SpriteModelBase
    {
        /// <summary>Top left of where they start; they come down at most Size.Y before they lie on the ground.</summary>
        public Point Position { get; set; }

        public Point Size { get; set; }

        /// <summary>Leaves a second, over the whole stretch.</summary>
        public float Rate { get; set; } = 0.6f;

        /// <summary>The pictures, one picked for each leaf. Absent uses TextureName.</summary>
        public List<string> Textures { get; set; }
    }

    /// <summary>A soft band of mist low over the ground at a depth of its own, drifting: between the depths it sits among.</summary>
    public class MistObjectModel : SpriteModelBase
    {
        /// <summary>Top left of the band where the view is centred on it.</summary>
        public Point Position { get; set; }

        public Point Size { get; set; }

        /// <summary>As a depth prop's: under 1 behind the line he walks.</summary>
        public float Depth { get; set; }

        /// <summary>Pixels a second the wisps drift; negative drifts west.</summary>
        public float Drift { get; set; } = 8.0f;

        /// <summary>How thick at its densest, 0 to 1.</summary>
        public float Opacity { get; set; } = 0.5f;
    }

    /// <summary>Water falling: a sheet that flows down, foam at its lip, churn and mist at its foot, and a roar.</summary>
    public class FallsObjectModel : SpriteModelBase
    {
        /// <summary>Top left of the sheet, where it leaves the lip.</summary>
        public Point Position { get; set; }

        /// <summary>How wide the sheet is and how far it falls.</summary>
        public Point Size { get; set; }

        /// <summary>As a depth prop: under 1 behind the line, hazed and sliding slower. Absent, it is on the line.</summary>
        public float Depth { get; set; }

        /// <summary>Pixels a second the water comes down. Zero takes a sensible default.</summary>
        public float Flow { get; set; }

        /// <summary>Drawn over him, for a fall he walks behind.</summary>
        public bool Front { get; set; }

        /// <summary>Where its water comes from: a stream's course [x, y] down a mountain behind it to the lip, at its own depth, drawn running.</summary>
        public int[][] Course { get; set; }
    }

    /// <summary>A vine, a ladder or a net: Up takes it and climbs, jump leaves it.</summary>
    public class ClimbableObjectModel : SpriteModelBase
    {
        public Point Position { get; set; }

        /// <summary>The volume he can climb in. Absent, the drawing's own box, or Box.</summary>
        public Point Size { get; set; }

        /// <summary>The climbable part as x, y, width, height in picture pixels, when the drawing's measured box is not it.</summary>
        public int[] Box { get; set; }

        /// <summary>A net or a trellis he can move across as well as up; a vine or a ladder holds him to its middle.</summary>
        public bool Wide { get; set; }

        /// <summary>A ladder, climbed facing it with his back to the view; left out, a picture named LADDER or RUNG is one.</summary>
        public bool? Ladder { get; set; }

        /// <summary>A ladder standing leaning, in degrees about the middle of its foot, minus to the west: Position is where it would stand upright.</summary>
        public float Lean { get; set; }

        /// <summary>Where it comes to rest once he leans into it the other way and it goes over: climbable only then.</summary>
        public float LeansTo { get; set; }

        /// <summary>Published as it goes over, and as it comes to rest; Rests fired before a checkpoint lays it there at once.</summary>
        public string Pushed { get; set; }
        public string Rests { get; set; }
    }

    /// <summary>Boards nailed across a way, pried off one at a time: held with the reach key and pulled away from, with strain.</summary>
    public class BoardsObjectModel : SpriteModelBase
    {
        public Point Position { get; set; }

        /// <summary>The picture after each plank comes off, in order; TextureName is it whole. All the same size.</summary>
        public List<string> Stages { get; set; }

        /// <summary>For each plank, the rows of the picture [top, bottom] it was in, where its splinters fly from.</summary>
        public List<int[]> Planks { get; set; }

        /// <summary>Rows of the picture open at its foot once the last plank is off: a gap to crawl under.</summary>
        public int Gap { get; set; }

        /// <summary>The part of the picture that is solid [x, y, w, h], for one drawn at a slant; none makes the whole picture solid.</summary>
        public int[] Body { get; set; }

        /// <summary>Seconds of pulling each plank takes. Zero takes 1.2.</summary>
        public float PullSeconds { get; set; }

        /// <summary>Seconds for each plank in turn, where they differ: a rotten one gives soon, a sound one fights. Missing ones take PullSeconds.</summary>
        public List<float> Pulls { get; set; }

        /// <summary>Published as each plank gives, and as the last does; Opens fired before a checkpoint leaves it open.</summary>
        public string Torn { get; set; }
        public string Opens { get; set; }
    }

    /// <summary>Something alive that reads the player and answers him. Species picks its body and its mind.</summary>
    public class CreatureModel : SpriteModelBase
    {
        /// <summary>"GiantCrab", the boss at the end of L1; "LandCrab", the small ones on its beach.</summary>
        public string Species { get; set; }

        /// <summary>A swarm that only hangs about him, as flies over still water do, and never makes him flinch.</summary>
        public bool Harmless { get; set; }

        /// <summary>The ground under its middle, where it starts.</summary>
        public Point Position { get; set; }

        /// <summary>Hurting blows it takes before it gives up the fight.</summary>
        public int Hits { get; set; } = 3;

        /// <summary>It wakes when his middle passes this x. Zero is awake from the start.</summary>
        public float WakesAtX { get; set; }

        /// <summary>A flock that sets off when this signal fires instead, gone already if it fired before a checkpoint.</summary>
        public string WakesOn { get; set; }

        /// <summary>A flock that no longer sets off once this has fired, as dusk bats in the morning.</summary>
        public string Until { get; set; }

        /// <summary>The stretch of ground it holds; it goes no further either way while it fights.</summary>
        public float MinX { get; set; }
        public float MaxX { get; set; }

        /// <summary>Where it goes to ground: when it gives up, or for a land crab, its hole. Zero is none.</summary>
        public float BurrowX { get; set; }

        /// <summary>A full strike's damage; lesser blows are fractions of it.</summary>
        public int Damage { get; set; } = 20;

        /// <summary>Published as it wakes, each time it is hurt, as it gives up, and once it is gone.</summary>
        public string WakeSignal { get; set; }
        public string HurtSignal { get; set; }
        public string FleeSignal { get; set; }
        public string HideSignal { get; set; }

        /// <summary>A HungLamp's: the world y of the beam its chain comes down from (Inside names the threshold it hangs in), and its light's strength.</summary>
        public float HangsFrom { get; set; }
        public float GlowStrength { get; set; } = 0.8f;

        /// <summary>A Thicket's: published as the machete's last blow cuts it down, and read back at a checkpoint past it.</summary>
        public string CutSignal { get; set; }

        /// <summary>A Thicket's rig: the prefix of its &lt;Rig&gt;.rig.json beside the images (tools/ballpen/plants.py).</summary>
        public string Rig { get; set; }

        /// <summary>A Thicket in a chapter without the machete (L3's guao): up, it stands no wall and stings him this much as he pushes through.</summary>
        public int Stings { get; set; }

        /// <summary>A companion's places along the way, in order: it goes on to the next once he has caught up.</summary>
        public List<StationModel> Stations { get; set; }

        /// <summary>A companion's own offset from every station, so a group stands apart rather than in one body.</summary>
        public float Lead { get; set; }

        /// <summary>A chained animal's reach from its post at Position, either way.</summary>
        public float Chain { get; set; }

        /// <summary>A dog's bites before it gives up on him and goes back to lie down where it started. Zero never gives up.</summary>
        public int Bites { get; set; }

        /// <summary>A wild dog or boar: no post or rope, it wakes as he comes near, fights between MinX and MaxX and bolts for good after Hits blows.</summary>
        public bool Wild { get; set; }

        /// <summary>A swarm that, once it finds him, follows him anywhere for this many seconds and then flies off, as the vulture does. Zero keeps it over its stretch.</summary>
        public float FollowSeconds { get; set; }

        /// <summary>A flock's depth, as a depth prop's: under 1 behind the line he walks.</summary>
        public float Depth { get; set; }

        /// <summary>An animal on the plane: how far behind his line it stands on the tread; the further back, the deeper it is drawn.</summary>
        public float Back { get; set; }

        /// <summary>A leader's pose: "Asleep" on his Bed until WakesOn, else standing.</summary>
        public string Pose { get; set; }

        /// <summary>A sleeper's slant into the plane, degrees, his head the further back; and how much the plane foreshortens him in height.</summary>
        public float Tilt { get; set; }
        public float Squash { get; set; } = 1.0f;

        /// <summary>A sleeper's bed, drawn under him at his slant, its foot BedSink px under his.</summary>
        public string Bed { get; set; }
        public float BedSink { get; set; }

        /// <summary>A rockfall's peaks, x: boulders roll off them now and then while he is on their slopes.</summary>
        public float[] Peaks { get; set; }

        /// <summary>A leader's embrace: on this signal he plays the Embrace row for EmbraceSeconds, facing the player (L5's Mayor General).</summary>
        public string EmbracesOn { get; set; }
        public float EmbraceSeconds { get; set; } = 4.0f;

        /// <summary>How many birds in a flock.</summary>
        public int Count { get; set; } = 1;

        /// <summary>Frames side by side in a flock's sheet, and wingbeats a second.</summary>
        public int Frames { get; set; } = 2;
        public float Beats { get; set; }

        /// <summary>A flock's speed along its path, in world pixels a second; a searchlight's pool along its sweep.</summary>
        public float Pace { get; set; }

        /// <summary>A searchlight: how far into its sweep it starts, in passes (0 at MinX, 1 at MaxX, 2 back).</summary>
        public float Phase { get; set; }

        /// <summary>A perched bird or a jutía: how near he comes, in pixels, before it takes fright and is gone. Zero takes 220; below zero, never.</summary>
        public float Startle { get; set; }

        /// <summary>A swimmer: how far above and below its Position it ranges. Zero takes 60.</summary>
        public float Rise { get; set; }

        /// <summary>A goat: frightened, it runs off along the ground at its height instead of flying, the last two frames its gallop.</summary>
        public bool Runs { get; set; }

        /// <summary>A zunzún: it hangs in the air at Position on beating wings instead of sitting.</summary>
        public bool Hovers { get; set; }

        /// <summary>A jutía on a trunk: frightened, it runs straight up out of the view instead of flying off.</summary>
        public bool FleesUp { get; set; }

        /// <summary>A flock that walks, as a procession: in one line along the ground at its height, no rise and fall of wings.</summary>
        public bool Walks { get; set; }

        /// <summary>A light each one carries, a candle: how far round it lifts the night, at that point of its frame in sheet pixels.</summary>
        public float Glow { get; set; }
        public Point? GlowAt { get; set; }

        /// <summary>A paper the wind takes: where it comes to rest.</summary>
        public Point? To { get; set; }

        /// <summary>An ox: faces west instead of east.</summary>
        public bool FlipX { get; set; }

        /// <summary>An ox: the pair it is yoked into. Oxen with the same Yoke hold their heads to it together, and the yoke's end shows on the brow.</summary>
        public string Yoke { get; set; }

        /// <summary>A pig: the spans where its rooting opens a hollow, each publishing its Signal once: under a gate's bottom board.</summary>
        public List<DigModel> Digs { get; set; }

        /// <summary>A watcher that walks on past Martí while he is in cover, as past someone back behind the barrels, instead of stopping at him.</summary>
        public bool PassesHidden { get; set; }

        /// <summary>A spider's web [x, y, w, h] in the world: whatever touches it, it feels, and it goes nowhere off it.</summary>
        public int[] Area { get; set; }

        /// <summary>A lantern: published each time its sweep turns back, while he is near: the sentry's call passed down the line.</summary>
        public string CallSignal { get; set; }

        /// <summary>Points in its picture, in pairs: a lantern's hanging ring.</summary>
        public float[] Marks { get; set; }

        /// <summary>A spider: the Id of a thing hung in its web; while that moves, it goes to it and wraps it, and lets him be.</summary>
        public string Lure { get; set; }

        /// <summary>A spider: now and then it goes about its web on its own and back to its hub, as the nave's small ones do.</summary>
        public bool Roams { get; set; }

        /// <summary>An Animal horse: wears its saddle standing whatever its rig says (the horses waiting at Gómez's house).</summary>
        public bool Saddled { get; set; }

        /// <summary>A gathering's people or a flock of pigeons on the ground: each one's rig, where it stands from Position, and which way it faces.</summary>
        public List<FigureModel> Figures { get; set; }

        /// <summary>A street: the figures its passers-by are dressed from (havana_people.py), mixed so no two are alike; Count of them walk it.</summary>
        public List<string> Wardrobe { get; set; }

        /// <summary>A street: what its people may carry, the flag's picture and the parasol's.</summary>
        public List<string> Holds { get; set; }

        /// <summary>A street's people placed by hand: a vendor at his spot, a flag in the crowd.</summary>
        public List<PasserModel> People { get; set; }

        /// <summary>A street's carriages, each in its lane.</summary>
        public List<VehicleModel> Vehicles { get; set; }

        /// <summary>A street's bands of depth, [from, to] px behind his line: the far pavement, the road, the near side (below zero, in front of him).</summary>
        public float[] Pavement { get; set; }
        public float[] Road { get; set; }
        public float[] Near { get; set; }

        /// <summary>A street: the share of its men who carry a flag (0.03 if not given).</summary>
        public float Flags { get; set; }

        /// <summary>A Mount (L13's Cerro): the horse's prefix, his seated picture (a rider .rig.json), and the x past which he goes on foot.</summary>
        public string Mount { get; set; }
        public string Rider { get; set; }
        public float MountTo { get; set; }

        /// <summary>A Mount he gets on partway (L9's ride at dusk): the x past which he is astride; zero, astride from the chapter's start.</summary>
        public float MountFrom { get; set; }

        /// <summary>A Mount kept back with the column: it stands at ComesFrom until ComesOn, then is led up to him; until it reaches him he goes on foot.</summary>
        public string ComesOn { get; set; }
        public float ComesFrom { get; set; }

        /// <summary>A Rider who comes to meet him (L9, Maceo): the x he reins in at, and the signal that turns him back the way he came.</summary>
        public float HaltX { get; set; }
        public string TurnsOn { get; set; }

        /// <summary>A Rider's pace once turned back, gathered hard: away at a gallop the player cannot keep up with (L9, Maceo); zero, Pace.</summary>
        public float Gallop { get; set; }

        /// <summary>A street standing on a floor of its own, world y, instead of the ground under it: a gallery over a patio. Zero for the ground.</summary>
        public float Floor { get; set; }
    }

    /// <summary>One of a street's people put there by hand: its figure (or null, dressed from the wardrobe), its place, whether it stays there.</summary>
    public class PasserModel
    {
        public string Rig { get; set; }
        public float X { get; set; }
        public float Back { get; set; }
        public bool FlipX { get; set; }
        public bool Stays { get; set; }

        /// <summary>A vendor: turns to who passes and holds out a hand, calling.</summary>
        public bool Calls { get; set; }

        /// <summary>"flag" or "parasol".</summary>
        public string Holds { get; set; }

        public bool Child { get; set; }

        /// <summary>An old soldier of the war: when he sees his general he stands to attention and salutes for as long as he is by.</summary>
        public bool Salutes { get; set; }

        /// <summary>A bandsman: the picture he plays, its rig's Plays saying how ("horn", "drum", "guiro"); played the harder while Gómez is by.</summary>
        public string Plays { get; set; }

        /// <summary>Holds out a hand as Gómez comes along the kerb and shakes his as he passes (the newspaper of 1899: he shook hands at every stop).</summary>
        public bool Offers { get; set; }

        /// <summary>Recites verses standing on a chair this high, his arms going; turns to Gómez and speaks to him when he is near.</summary>
        public float Declaims { get; set; }

        /// <summary>Once it has seen him, walks this far behind him for as long as he is in its street: the mayor and the council.</summary>
        public float Escorts { get; set; }

        /// <summary>From a balcony: the picture of the flowers thrown at him as he passes under; with ThrowsAt, thrown once to land at that x, publishing Signal.</summary>
        public string Throws { get; set; }
        public float ThrowsAt { get; set; }
        public string Signal { get; set; }

        /// <summary>Sits at this height over the ground, on a stool, a log or the ground itself (a little over zero): the veterans in L14's camp.</summary>
        public float Sits { get; set; }

        /// <summary>Where it walks to on each signal, in order (a zapador coming forward, then dragging the limbs aside): stays there after.</summary>
        public List<WalkModel> Walks { get; set; }

        /// <summary>The Id of a Mount whose horse he leads by the rein, walking at its head, until it is ridden.</summary>
        public string Leads { get; set; }
    }

    /// <summary>One of a street's carriages: its body's prefix (its rig beside it), the horse's, where it starts, its lane, its way, whether it stands.</summary>
    public class VehicleModel
    {
        public string Kind { get; set; }
        public string Horse { get; set; }
        public float X { get; set; }
        public float Back { get; set; }
        public int Way { get; set; } = 1;
        public bool Parked { get; set; }

        /// <summary>Stuck where it stands, a wheel down a broken drain and the body tipped, until this signal frees it; then it drives on.</summary>
        public string StuckUntil { get; set; }

        /// <summary>The Id of a moving platform it rides on: a horse tram whose rear platform he stands on. Its body is drawn Offset from the platform's left.</summary>
        public string Follows { get; set; }
        public float Offset { get; set; }

        /// <summary>The figure its driver or rider is dressed as, and "flag" for one who carries the flag.</summary>
        public string Rig { get; set; }
        public string Holds { get; set; }

        /// <summary>A rider of his escort: rides this far behind Gómez once he is near, never ahead of him and never turning back.</summary>
        public float Escorts { get; set; }

        /// <summary>Every seat taken and its standing places too: the horse car of 24 February 1899.</summary>
        public bool Packed { get; set; }

        /// <summary>Stands parked until this signal, then drives on and is gone off the street: the column's riders held at the felled trees.</summary>
        public string WaitsUntil { get; set; }
    }

    /// <summary>One of a gathering or a flock: the prefix its parts and rig are found by, its place from the group's Position, its facing.</summary>
    public class FigureModel
    {
        public string Rig { get; set; }
        public Point At { get; set; }
        public bool FlipX { get; set; }
    }

    /// <summary>A lever's arm: its picture drawn upright, its pivot in the lever's own picture (At) and in the arm's (ArmAt), the degrees from upright it stands at, and how long it is seen once down.</summary>
    public class LeverModel
    {
        public string Arm { get; set; }
        public float[] At { get; set; }
        public float[] ArmAt { get; set; }
        public float Up { get; set; }
        public float Down { get; set; }
        public float DownLength { get; set; } = 1.0f;
    }

    /// <summary>How an arriving picture spends its way: eased, gathering speed, or springing past its rest and back.</summary>
    public enum ArriveWay
    {
        Eases = 0,
        Falls = 1,
        Springs = 2,
    }

    /// <summary>A picture's way to its place: how far off (From), turned (Degrees) and stretched it starts, about a point of its picture (its middle when left out).</summary>
    public class ArriveModel
    {
        /// <summary>The signal; left out, the object's HiddenUntil. With one of its own and no HiddenUntil it is seen waiting where it starts.</summary>
        public string On { get; set; }
        public float[] From { get; set; }
        public float Degrees { get; set; }
        public float[] Stretch { get; set; }
        public float[] About { get; set; }

        /// <summary>The degrees it lies at once there.</summary>
        public float Rests { get; set; }
        public float Seconds { get; set; } = 0.5f;
        public float Delay { get; set; }
        public ArriveWay Way { get; set; }

        /// <summary>The picture it was, turned the first half of the way; Grounded rolls it on its base line; Dust puffs as it stops.</summary>
        public string Was { get; set; }
        public bool Grounded { get; set; }
        public bool Dust { get; set; }

        /// <summary>Picture pixels at its bottom that stay put: the root of what springs up.</summary>
        public int Foot { get; set; }
    }

    /// <summary>A span a pig's rooting opens, and what it says when it does.</summary>
    public class DigModel
    {
        public float MinX { get; set; }
        public float MaxX { get; set; }
        public string Signal { get; set; }
    }

    /// <summary>One walk of a street's person: on the signal, to x, at Pace (its own when zero).</summary>
    public class WalkModel
    {
        public string On { get; set; }
        public float X { get; set; }
        public float Pace { get; set; }
    }

    /// <summary>One place a companion goes to and waits at.</summary>
    public class StationModel
    {
        public float X { get; set; }

        /// <summary>Kept here until this signal fires: the boat turned, the gate open.</summary>
        public string WaitFor { get; set; }

        /// <summary>Stops where it is when HoldOn fires, until HoldUntil does: a noise in the dark.</summary>
        public string HoldOn { get; set; }
        public string HoldUntil { get; set; }

        /// <summary>Indoors: not drawn once there, so it may be gone to as soon as it is out of his sight.</summary>
        public bool Inside { get; set; }

        /// <summary>Lies down there, on yaguas or a bed of leaves, until its WaitFor lets it go on.</summary>
        public bool Lies { get; set; }

        /// <summary>Sits there, held on this frame of the sheet's LieDown row (2 or 3 sit up), facing as it came, until its WaitFor.</summary>
        public int Sits { get; set; }

        /// <summary>Behind his line at this depth, its feet at Y, sliding as a depth prop whose middle is Anchor; 0 is on the line.</summary>
        public float Depth { get; set; }
        public float Y { get; set; }
        public float Anchor { get; set; }
    }

    /// <summary>Something he picks up by walking into it: life back, and a signal the chapter can remember.</summary>
    public class PickupObjectModel : SpriteModelBase
    {
        public Point Position { get; set; }

        /// <summary>Life it gives back, up to his full.</summary>
        public int Health { get; set; }

        /// <summary>Published as he takes it. Also what a checkpoint remembers it by; absent, one is made from its Id or place in the file.</summary>
        public string Signal { get; set; }

        /// <summary>Played as he takes it.</summary>
        public string Cue { get; set; }

        /// <summary>An item from Content/Items.json that goes into the jolongo as he takes it.</summary>
        public string Item { get; set; }

        /// <summary>A diary page from Content/Items.json, read out as he takes it and kept with the others.</summary>
        public string Page { get; set; }

        /// <summary>A stone to throw: taken into his hand when it is empty, and left lying when it is not.</summary>
        public bool Stone { get; set; }

        /// <summary>A heap rather than one thing: it stays when he takes from it.</summary>
        public bool Endless { get; set; }

        /// <summary>Grows back once he is out of view after taking it: an orange on its tree, a cardón's arm. What is spent is never the last there is.</summary>
        public bool Renews { get; set; }
    }

    public class MovingObjectModel : SpriteModelBase, IMotionSignalModel
    {
        public Vector2 Speed { get; set; }
        public Vector2 Position { get; set; }
        public Point DisplacementTo { get; set; }
        public bool ActiveForMotion { get; set; }
        public string StartsOn { get; set; }
        public string StopsOn { get; set; }
        public string TogglesOn { get; set; }
        public string StartsMovingIf { get; set; }

        /// <summary>Goes from Position to DisplacementTo once and stops there, instead of back and forth: a tram's run to its stop.</summary>
        public bool Once { get; set; }

        /// <summary>Published once, the first time he stands on it: a tram's driver seeing him on its platform. Absent publishes nothing.</summary>
        public string BoardedSignal { get; set; }

        /// <summary>[x, y] a rope runs up to from the middle of its top: a hoist's board on its sheave. Absent draws none.</summary>
        public Point? HangsFrom { get; set; }

        /// <summary>A rod under the middle of its deck, cut where it goes into the ground at world y RamFoot: the ram it rises on. Absent draws none.</summary>
        public string Ram { get; set; }
        public int RamFoot { get; set; }
    }

    public class SlopedObjectModel : SpriteModelBase
    {
        public Point Position { get; set; }
        public List<SurfaceModel> Surfaces { get; set; }
    }

    public class SlopedMovingObjectModel : SpriteModelBase, IMotionSignalModel
    {
        public Vector2 Speed { get; set; }
        public Vector2 Position { get; set; }
        public Point DisplacementTo { get; set; }
        public bool ActiveForMotion { get; set; }
        public string StartsOn { get; set; }
        public string StopsOn { get; set; }
        public string TogglesOn { get; set; }
        public string StartsMovingIf { get; set; }
        public List<SurfaceModel> Surfaces { get; set; }
    }

    /// <summary>A platform whose motion a signal can start, stop or toggle.</summary>
    public interface IMotionSignalModel
    {
        string StartsOn { get; }
        string StopsOn { get; }
        string TogglesOn { get; }

        /// <summary>Already moving if this signal has fired, which is how a chapter opens mid-machine.</summary>
        string StartsMovingIf { get; }
    }

    /// <summary>A body the player shoves and drags along the ground: a cart, a trunk, a stone; a wooden crate is a CrateObjectModel.</summary>
    public class PushableObjectModel : SpriteModelBase
    {
        public Point Position { get; set; }

        /// <summary>Left and right limits in world X. Zero width leaves it unbounded.</summary>
        public int MinX { get; set; }
        public int MaxX { get; set; }

        /// <summary>Pixels per second it rolls by itself, signed for direction. Zero, the default, is a crate.</summary>
        public float Rolls { get; set; }

        /// <summary>How heavy it is. One is the default; heavier gives less to a shove and holds its momentum longer.</summary>
        public float Weight { get; set; }

        /// <summary>True for a round body: it rolls, turns as it goes, and answers to the slope under it. Implied by any Rolls.</summary>
        public bool Round { get; set; }

        /// <summary>True if it hangs where it was authored, ignoring gravity, until something drops it.</summary>
        public bool Hangs { get; set; }

        /// <summary>Signal that cuts a hanging body loose. Without one it drops when the player walks under it.</summary>
        public string FallsOn { get; set; }

        /// <summary>[x, y] in the world its rope runs up to; drawn taut while it hangs, a frayed stub after. Absent draws none.</summary>
        public Point? Rope { get; set; }

        /// <summary>[x, y] in the world a hung body is tied off at (a stake), its liana sagging from there to TieAt; once it drops, a slack end lies there.</summary>
        public Point? Tie { get; set; }

        /// <summary>Where the tie meets the body, in its picture's pixels; its top middle when absent.</summary>
        public Point? TieAt { get; set; }

        /// <summary>The strand the tie is drawn with, as a rope's; BP128LIANACORD when absent.</summary>
        public string TieTexture { get; set; }

        /// <summary>How near he comes, in x, before a hung body starts to shake on its rope. Zero keeps it still till he is under it.</summary>
        public float Warns { get; set; }

        /// <summary>Seconds it shakes, growing, before the rope parts.</summary>
        public float Sways { get; set; }

        /// <summary>Signal published the moment it is let go, for whatever should mark the release.</summary>
        public string ReleaseSignal { get; set; }

        /// <summary>Signal published where it lands, for the thud and the dust.</summary>
        public string ImpactSignal { get; set; }

        /// <summary>False for a log: afloat it is carried by the water and by what it was given, and a rider never drives it.</summary>
        public bool? Steers { get; set; }

        /// <summary>A cart's wheel, its own picture, turned by the ground the body covers and drawn over the body at WheelAt.</summary>
        public string Wheel { get; set; }

        /// <summary>The wheel's hub in the body's picture pixels; more pairs, a wheel at each (a wagon's two).</summary>
        public float[] WheelAt { get; set; }

        /// <summary>A round body's skin, unwrapped (across it once round, down it end to end), laid on its body as a turning mesh by the Wheel's angle.</summary>
        public string Skin { get; set; }

        /// <summary>The skinned body in its picture pixels: near end's middle x, y and radius, far end's middle x, y and radius; a seventh, its belly halfway (a barrel).</summary>
        public float[] SkinAxis { get; set; }

        /// <summary>Optional: across the body (its east side) and toward the view (its top) in the picture, as x, y, x, y; a body into the depth leaves it out.</summary>
        public float[] SkinRound { get; set; }

        /// <summary>Its picture once a blow has cracked it, the same size, drawn turned with it in place of the crack plates.</summary>
        public string Cracked { get; set; }

        /// <summary>0 to 1: how unevenly it drags over the ground, catching and lurching instead of creeping; a stump, not a crate.</summary>
        public float Drags { get; set; }

        /// <summary>The solid part as x, y, width, height in picture pixels, for a shape whose drawn edge is not where it should be pushed (a root flare, a shaft). Measured from the alpha when absent.</summary>
        public int[] Box { get; set; }
    }

    /// <summary>A wooden crate: one object whatever its picture. How it is pushed, pulled and broken is written here and never in a level.</summary>
    public class CrateObjectModel : PushableObjectModel
    {
        public const float CrateWeight = 1.0f;

        /// <summary>Two kicks, or two of any blow.</summary>
        public const int CrateToughness = 50;

        /// <summary>Pixels it may drop before landing breaks it.</summary>
        public const float CrateDrop = 180.0f;

        /// <summary>A crate he cannot get on without, as a step or on a plate: once broken, a whole one is found where it stood.</summary>
        public bool Needed { get; set; }

        public CrateObjectModel()
        {
            Weight = CrateWeight;
            Toughness = CrateToughness;
            BreaksInto = BreakStyle.Planks;
            BreaksOnLanding = CrateDrop;
        }
    }

    /// <summary>A rope the player catches by touching it and leaves by jumping.</summary>
    public class RopeObjectModel : SpriteModelBase
    {
        /// <summary>Where it hangs from, in world coordinates.</summary>
        public Point Pivot { get; set; }

        /// <summary>Pixels from the pivot to the end he holds.</summary>
        public float Length { get; set; }

        /// <summary>Degrees from straight down where it starts.</summary>
        public float Angle { get; set; }

        /// <summary>How hard leaning works the swing, in px a second squared along it, whatever its length. Zero takes 600.</summary>
        public float Pump { get; set; }

        /// <summary>Pixels the end reaches into the rider, so it ends in his hands and not above his head.</summary>
        public float Grip { get; set; }

        /// <summary>Unused since the rope became a chain (2026-11-13): it hangs as slack as it is. Kept so older files still read.</summary>
        public float Sag { get; set; }

        /// <summary>The share of its length, from the top, above which it cannot be caught. Zero takes 0.5: the lower half.</summary>
        public float CatchFrom { get; set; }

        /// <summary>Not there at all until this item is in the jolongo: a rope he hangs himself. Absent hangs from the start.</summary>
        public string RequiresItem { get; set; }

        /// <summary>Degrees it swings either way in the wind while nobody is on it, as a liana does. Zero hangs still.</summary>
        public float Sway { get; set; }
    }

    /// <summary>A body of water: a volume that replaces gravity with buoyancy for anything inside it.</summary>
    public class WaterObjectModel : SpriteModelBase
    {
        /// <summary>True when the volume's own lower edge stops what is in it, so the pool has a bed.</summary>
        public bool Bed { get; set; }

        /// <summary>Top-left of the volume. The top edge is the surface.</summary>
        public Point Position { get; set; }

        /// <summary>How wide and how deep. Authored rather than taken from art, since water is a region.</summary>
        public Point Size { get; set; }

        /// <summary>How hard it pushes a body back to the surface. Zero takes a sensible default.</summary>
        public float Buoyancy { get; set; }

        /// <summary>How tall the swell is, crest to trough. Zero takes a sensible default.</summary>
        public float Swell { get; set; }

        /// <summary>Pixels a second it drags what is in it, signed. Negative sets the sea against a crossing.</summary>
        public float Current { get; set; }

        /// <summary>Fraction of speed kept each second while submerged. Zero takes a sensible default.</summary>
        public float Drag { get; set; }

        /// <summary>"Clear" is seen into, reflects and foams (Water.fx); anything else is the flat print.</summary>
        public string Look { get; set; }

        /// <summary>Shallow: he walks its bed, slowed by Slows, instead of floating.</summary>
        public bool Wade { get; set; }

        /// <summary>Flooded mud, waded at any depth: he slogs through it hunched, slower than water, and barely jumps.</summary>
        public bool Mire { get; set; }

        /// <summary>Clear water drawn only down to the ground under it, so a pool fills its hollow and meets its banks instead of ending square.</summary>
        public bool Shore { get; set; }

        /// <summary>Clear water's kind: "Blue" (the default) and "Green" are seen through, "Mud" is murky; each gives its own colours and SeeDepth.</summary>
        public string Hue { get; set; }

        /// <summary>Clear water's colour near the top and far down, as "#RRGGBB", over its Hue's own.</summary>
        public string Shallow { get; set; }

        public string Deep { get; set; }

        /// <summary>How deep it is seen into before its own colour takes over. Zero takes a sensible default.</summary>
        public float SeeDepth { get; set; }

        /// <summary>How tall the reflecting top face is. Zero takes a sensible default.</summary>
        public float Face { get; set; }

        /// <summary>How much the face reflects, 0 to 1. Absent takes a sensible default.</summary>
        public float? Reflect { get; set; }

        /// <summary>How much foam, 0 to 1. Absent takes a sensible default.</summary>
        public float? Foam { get; set; }

        /// <summary>Where it carries him afloat: no stroke and no swim, only drifting back to that x, where the shallows are.</summary>
        public float? DriftTo { get; set; }

        /// <summary>Pixels a second it carries him there. Zero takes a sensible default.</summary>
        public float DriftSpeed { get; set; }

        /// <summary>The surface's world y once it has filled: revealed by HiddenUntil low, it rises to here at RiseSpeed, its bed staying put.</summary>
        public float? RisesTo { get; set; }

        /// <summary>Pixels a second it rises. Zero takes a sensible default.</summary>
        public float RiseSpeed { get; set; }

        /// <summary>Lets it run off on this signal, a jam at its outlet giving way: the surface falls to DrainsTo, its bed staying put.</summary>
        public string DrainsOn { get; set; }

        /// <summary>The surface's world y once it has run off.</summary>
        public float? DrainsTo { get; set; }

        /// <summary>Pixels a second it falls. Zero takes a sensible default.</summary>
        public float DrainSpeed { get; set; }

        /// <summary>The x it runs out at, churned while it drains; absent, its west end.</summary>
        public float? OutletX { get; set; }

        /// <summary>Where it pours in from while rising, a sluice's mouth [x, y]; none pours nothing.</summary>
        public float[] PourFrom { get; set; }

        /// <summary>A stream's course instead of a straight fall: lens points [s, v, t] from the breach down the wall, falling in y.</summary>
        public float[][] PourPath { get; set; }

        /// <summary>The "Plane" look's camera, as tools/ballpen/lens.py writes it: [x0, ground, camT, f, eye].</summary>
        public float[] Lens { get; set; }

        /// <summary>The "Plane" look's far and near edges, s into the depth from his line (far negative).</summary>
        public float[] Across { get; set; }

        /// <summary>The "Plane" look's west bank as world [x, y] points from its top down to the bed: a slope the water meets as it rises.</summary>
        public float[][] Bank { get; set; }
    }

    /// <summary>A chain-link fence across his way, seen at a slant (tools/ballpen/fence.py): solid in its Box, climbed with Up and gone over at its top.</summary>
    public class FenceObjectModel : SpriteModelBase
    {
        public Point Position { get; set; }

        /// <summary>The fence on his line as x, y, width, height in picture pixels: what stops him, its top what he goes over.</summary>
        public int[] Box { get; set; }

        /// <summary>A vine's: Images/Leaves.leaves.json, its leaves that stir as he climbs (Rustle.cs), laid over the picture.</summary>
        public string Leaves { get; set; }
    }

    /// <summary>Low grass over a stretch of his line, blade by blade, parted by his legs and swayed by the wind (Rustle.cs); TextureName its atlas.</summary>
    public class GrassObjectModel : SpriteModelBase
    {
        /// <summary>His line under it as world [x, y] points, west to east.</summary>
        public float[][] Line { get; set; }

        /// <summary>How far behind his line the blades grow, and how far in front.</summary>
        public float Far { get; set; } = 56.0f;
        public float Near { get; set; } = 44.0f;

        /// <summary>Clumps every hundred pixels along it.</summary>
        public float Density { get; set; } = 9.0f;

        /// <summary>[shortest, tallest] blade in game pixels.</summary>
        public float[] Height { get; set; }

        /// <summary>Over how many pixels at each end it thins out.</summary>
        public float Fade { get; set; } = 90.0f;

        /// <summary>The share of blades that are seed stalks.</summary>
        public float Seeds { get; set; } = 0.06f;

        /// <summary>[fewest, most] blades in a tuft; 6 to 10 when left out.</summary>
        public int[] Blades { get; set; }

        public float Wind { get; set; } = 1.0f;
        public int Seed { get; set; } = 1;
    }

    /// <summary>A hand wheel on a stand that winds a carriage toward it while he holds it and pulls (tools/ballpen/winch.py).</summary>
    public class WheelObjectModel : SpriteModelBase
    {
        /// <summary>The middle of the wheel in the world; TextureName is the stand, drawn with its own hub there.</summary>
        public Point Hub { get; set; }

        /// <summary>The stand picture's hub [x, y].</summary>
        public int[] StandHub { get; set; }

        /// <summary>The wheel that turns, drawn about its middle.</summary>
        public string WheelTexture { get; set; }

        /// <summary>The carriage it winds, by Id.</summary>
        public string Drives { get; set; }

        /// <summary>Where the drive chain goes over a sheave up on the gantry, [x, y].</summary>
        public int[] Sheave { get; set; }

        /// <summary>The drum's radius: chain wound per radian turned.</summary>
        public float Drum { get; set; }
    }

    /// <summary>A platform hung on chains from a trolley on a sloping girder: wound west by a wheel, it rolls back east down the girder when let go.</summary>
    public class CarriageObjectModel : SpriteModelBase
    {
        /// <summary>Its picture's top left where it rests, at the girder's low end.</summary>
        public Point Position { get; set; }

        /// <summary>The deck as x, y, width, height in picture pixels.</summary>
        public int[] Box { get; set; }

        /// <summary>How far west it can be wound, in pixels along x.</summary>
        public float Reach { get; set; }

        /// <summary>Pixels up for each pixel west: the girder's fall to the east.</summary>
        public float Slope { get; set; }

        /// <summary>A point on the girder's middle line [x, y]; with Slope, the whole line.</summary>
        public float[] Girder { get; set; }

        public string TrolleyTexture { get; set; }
        public string ChainTexture { get; set; }

        /// <summary>The trolley picture's wheel line [y] and hooks [x1, x2, y]; the carriage picture's chain eyes [x1, x2, y].</summary>
        public float TrolleyWheels { get; set; }
        public float[] Hooks { get; set; }
        public float[] Eyes { get; set; }

        /// <summary>The chain picture's one link as x, y, width, height.</summary>
        public int[] Link { get; set; }

        /// <summary>Pixels a second the wheel winds it; how fast it gathers speed rolling back, and the most it reaches.</summary>
        public float WindSpeed { get; set; }
        public float RollAccel { get; set; }
        public float RollMax { get; set; }

        /// <summary>Published as it comes to rest at the low end after a roll.</summary>
        public string Arrives { get; set; }
    }

    /// <summary>One car of a pulley: two platforms on one rope, where whichever carries more goes down.</summary>
    public class PulleyObjectModel : SpriteModelBase
    {
        public Point Position { get; set; }

        /// <summary>Id of the car on the other end of the rope. Only one of the two names the other.</summary>
        public string Ropes { get; set; }

        /// <summary>Where the rope passes over, in world coordinates. The rope is drawn to it from both cars.</summary>
        public Point Wheel { get; set; }

        /// <summary>How far above its authored position this car may be drawn up.</summary>
        public float Rise { get; set; }

        /// <summary>How far below it may be let down.</summary>
        public float Drop { get; set; }

        /// <summary>Fastest the rope runs, in pixels per second. Zero takes a sensible default.</summary>
        public float Speed { get; set; }

        /// <summary>Load difference that counts as balanced, so a rope does not creep under a rounding error.</summary>
        public float Deadband { get; set; }

        /// <summary>Pixels a second the rope runs back to where both cars were authored while neither outweighs the other. Zero holds.</summary>
        public float Settle { get; set; }

        /// <summary>Signal that frees the rope; until it fires the cars hold wherever they are. Empty runs from the start.</summary>
        public string RunsOn { get; set; }

        /// <summary>Weight the car carries of itself, as a tub of stones does, counted with whatever stands on it.</summary>
        public float Ballast { get; set; }

        /// <summary>Published once when this car has gone the whole of its Drop (or Rise): L14's bucket down, the sluice gate up.</summary>
        public string Reaches { get; set; }
    }

    /// <summary>A hollowed trunk on a pin through its middle: water, him and crates tip it, and it pours from whichever open end is low.</summary>
    public class TroughObjectModel : SpriteModelBase
    {
        /// <summary>The pin, in the world.</summary>
        public Point Pivot { get; set; }

        /// <summary>Where the pin goes through the picture, in picture pixels.</summary>
        public Point Pin { get; set; }

        /// <summary>Picture rows: the near rim he stands on, the far rim, the channel's floor, the belly.</summary>
        public int Rim { get; set; }
        public int FarRim { get; set; }
        public int Bed { get; set; }
        public int Belly { get; set; }

        /// <summary>Picture columns of the two ends.</summary>
        public int[] Ends { get; set; }

        /// <summary>Degrees it starts at, east end down positive.</summary>
        public float Angle { get; set; }

        /// <summary>Degrees either way before it meets its stop.</summary>
        public float MaxTilt { get; set; } = 20.0f;

        /// <summary>West, East or empty: the end stopped with a knot, which holds water instead of pouring it.</summary>
        public string Closed { get; set; }

        /// <summary>Kilograms of trunk; heavier turns slower.</summary>
        public float Mass { get; set; } = 250.0f;

        /// <summary>Kilograms more at one end than the other, east positive: which way it lies empty.</summary>
        public float Lean { get; set; }

        /// <summary>Share of its weight the water in it turns it with; under 1 lets him outweigh a full end, slowly.</summary>
        public float WaterWeight { get; set; } = 1.0f;

        /// <summary>Its picture's near wall, drawn over the water in it and the stream falling in.</summary>
        public string NearTexture { get; set; }

        /// <summary>The forked post under the pin, and where the pin sits in that picture.</summary>
        public string StandTexture { get; set; }
        public Point StandPin { get; set; }

        /// <summary>Published when it hits a stop hard: the thud, the dust.</summary>
        public string KnockSignal { get; set; }

        /// <summary>Published once the water in it outweighs him on its far end; again each time it fills after emptying.</summary>
        public string FullSignal { get; set; }

        /// <summary>Degrees of a stop it is caught at and held, as a trunk whose raised end comes to rest on a crossarm: weight on either end no longer turns it. Absent never catches.</summary>
        public float? Catch { get; set; }

        /// <summary>Published once as it is caught: the knock, the dust.</summary>
        public string CatchSignal { get; set; }
    }

    /// <summary>Water coming from somewhere out of sight: a jet from a point, at a speed and a rate.</summary>
    public class SpringObjectModel : SpriteModelBase
    {
        public Point Position { get; set; }

        /// <summary>Pixels a second it leaves at.</summary>
        public Vector2 Velocity { get; set; }

        /// <summary>How much water a second, in the troughs' units (square pixels of side section).</summary>
        public float Flow { get; set; } = 260.0f;

        /// <summary>How thick the jet is for its flow: 26 falls free as a column, less leaves a narrow pipe.</summary>
        public float Thickness { get; set; } = 26.0f;

        /// <summary>Runs from this signal; empty runs from the start.</summary>
        public string RunsOn { get; set; }

        public string StopsOn { get; set; }
    }

    /// <summary>A platform or weight swinging on a pivot.</summary>
    public class PendulumObjectModel : SpriteModelBase, IMotionSignalModel
    {
        /// <summary>Where it hangs from, in world coordinates. The rope is not drawn.</summary>
        public Point Pivot { get; set; }

        /// <summary>Pixels from the pivot to the middle of the bob.</summary>
        public float Length { get; set; }

        /// <summary>Degrees either side of hanging straight down.</summary>
        public float Swing { get; set; }

        /// <summary>Seconds for one full swing, there and back.</summary>
        public float Period { get; set; }

        public bool ActiveForMotion { get; set; }
        public string StartsOn { get; set; }
        public string StopsOn { get; set; }
        public string TogglesOn { get; set; }
        public string StartsMovingIf { get; set; }
    }

    /// <summary>A solid that stops being solid while it is open.</summary>
    public class DoorObjectModel : SpriteModelBase
    {
        public Point Position { get; set; }
        public string OpensOn { get; set; }
        public string ClosesOn { get; set; }
        public bool StartsOpen { get; set; }

        /// <summary>Starts open if this signal has already fired, which is how a door stays open across chapters.</summary>
        public string StartsOpenIf { get; set; }

        /// <summary>Signal on which it opens if shut and shuts if open (or going so): a shutter that a lever works both ways.</summary>
        public string TogglesOn { get; set; }

        /// <summary>A rolling shutter: it goes up into its lintel to open, its foot rising, instead of sinking into the floor.</summary>
        public bool Rises { get; set; }

        /// <summary>Seconds from shut to open, and back. Zero takes 0.45.</summary>
        public float Seconds { get; set; }
    }

    /// <summary>A chute: a stretch where ground steep enough sits him down and takes him down it feet first, as the ramp in Inside does.</summary>
    public class ChuteModel
    {
        public float From { get; set; }
        public float To { get; set; }

        /// <summary>Fastest he goes down it, in pixels a second along x. Zero takes 520.</summary>
        public float Speed { get; set; }

        /// <summary>The way it goes down: 1 east, -1 west. Zero goes whichever way the ground falls under him.</summary>
        public int Side { get; set; }

        /// <summary>How steep the ground must be under him for him to go down on his seat, in degrees. Zero takes 14.</summary>
        public float Steep { get; set; }

        /// <summary>Published as he sits down to go, and as he comes off the bottom on his feet.</summary>
        public string Starts { get; set; }
        public string Ends { get; set; }
    }

    /// <summary>What a broken solid goes to.</summary>
    public enum BreakStyle
    {
        Pieces = 0,
        Splinters = 1,

        /// <summary>Its own picture in big pieces along its boards, with splinters and dust: old wood.</summary>
        Planks = 2,

        /// <summary>Gone with nothing thrown: a swap for what HiddenUntil the same signal shows, a boat turned over, a gate opened.</summary>
        Vanish = 3,

        /// <summary>Its own picture split into jagged pieces along its shape, turned as it was, with grit: a stone ball.</summary>
        Shards = 4,

        /// <summary>Its own leaves and twigs, in its colours, off all over it: a vine or a thicket cut by the machete.</summary>
        Leaves = 5,
    }

    /// <summary>What has to be inside a trigger for it to count as occupied.</summary>
    public enum TriggerOccupant
    {
        Player = 0,
        Pushable = 1,
        Either = 2,

        /// <summary>A thrown stone, in flight or lying: a lantern knocked, a bell rung, something struck from afar.</summary>
        Stone = 3,
    }

    /// <summary>A region that publishes signals as its occupant enters, leaves, or acts inside it.</summary>
    public class TriggerModel
    {
        public Vector2 Position { get; set; }
        public Point Size { get; set; }
        public string OnEnter { get; set; }
        public string OnExit { get; set; }
        /// <summary>Published when he lands in it from ground above its top: a fall into a dip, not a hop inside it.</summary>
        public string OnFallIn { get; set; }
        public string OnUse { get; set; }

        /// <summary>The word its button prompt shows, as an English key of Strings.Verb ("knock"); left out, guessed from OnUse.</summary>
        public string Verb { get; set; }

        /// <summary>Seconds he kneels and heaves at HeaveAt before OnUse fires: the work done in front of you, not a swap on the press.</summary>
        public float Heave { get; set; }

        /// <summary>The Id of the still he heaves at, his hands on its near end.</summary>
        public string HeaveAt { get; set; }

        /// <summary>Seconds he hauls on the lever at ExertAt (the ExertForce row) before it gives and OnUse fires.</summary>
        public float Exert { get; set; }

        /// <summary>The Id of the still he hauls on, and the point in its picture his hands close on (a lever's knob), as laid.</summary>
        public string ExertAt { get; set; }
        public int[] ExertGrip { get; set; }

        /// <summary>A machete use spot that is a cut, fired by the blow landing; left out, a spot whose OnUse ends ".cut" is one, a gate (L4's cleft) is not.</summary>
        public bool? Chop { get; set; }
        public bool Once { get; set; }

        /// <summary>Pushable makes it a pressure plate. OnUse still needs the player, whatever this says.</summary>
        public TriggerOccupant Requires { get; set; }

        /// <summary>Lightest pushable that holds it down. Zero, the default, takes any crate at all.</summary>
        public float MinWeight { get; set; }

        /// <summary>Inert until this signal has fired. Absent means it works from the start.</summary>
        public string After { get; set; }

        /// <summary>Inert once this signal has fired. Absent means it never expires.</summary>
        public string Until { get; set; }

        /// <summary>Inert until this item is in the jolongo, or every one of several split by commas ("oar,rope"). Absent means it needs nothing.</summary>
        public string RequiresItem { get; set; }

        /// <summary>Published when he presses A in it, or walks into one with no OnUse, while RequiresItem is still missing; for several items, with the missing ones after it ("brothers.lacks.oar").</summary>
        public string OnLacking { get; set; }

        /// <summary>The items RequiresItem names.</summary>
        public string[] RequiredItems
        {
            get { return string.IsNullOrWhiteSpace(RequiresItem) ? System.Array.Empty<string>() : RequiresItem.Split(',', System.StringSplitOptions.RemoveEmptyEntries | System.StringSplitOptions.TrimEntries); }
        }

        /// <summary>What a lack publishes, given what he has: OnLacking for one item, OnLacking with the missing ones after it for several.</summary>
        public string LackingSignal(System.Func<string, bool> has)
        {
            string[] items = RequiredItems;
            if (items.Length < 2 || string.IsNullOrWhiteSpace(OnLacking))
            {
                return OnLacking;
            }

            return OnLacking + "." + string.Join(".", System.Array.FindAll(items, i => !has(i)));
        }

        /// <summary>Every signal a lack may publish, for the validator.</summary>
        public IEnumerable<string> LackingSignals()
        {
            string[] items = RequiredItems;
            if (items.Length < 2 || string.IsNullOrWhiteSpace(OnLacking))
            {
                yield return OnLacking;
                yield break;
            }

            for (int mask = 1; mask < (1 << items.Length); mask++)
            {
                int m = mask;
                yield return LackingSignal(i => (m & (1 << System.Array.IndexOf(items, i))) == 0);
            }
        }

        /// <summary>A spent thing it takes one of from the jolongo as it fires: a hacho lit at the fogón. It is also what it requires.</summary>
        public string Spends { get; set; }

        /// <summary>What must be in his hand as he is in it, or lying in it, by HeldModel Id: "fire", "leaves".</summary>
        public string Holding { get; set; }

        /// <summary>True takes the held thing as it fires: the leaves go on the fire.</summary>
        public bool TakesHeld { get; set; }

        /// <summary>Optional art, stretched to the volume so what is drawn is exactly what triggers.</summary>
        public string TextureName { get; set; }
    }

    /// <summary>What a signal does when nothing physical is listening: sound, camera, chaining, the end of a chapter.</summary>
    public class ReactionModel
    {
        /// <summary>Signal this reacts to.</summary>
        public string On { get; set; }

        /// <summary>Seconds to wait before it fires. A second signal restarts the wait.</summary>
        public float Delay { get; set; }

        /// <summary>True fires it at most once per level build.</summary>
        public bool Once { get; set; }

        /// <summary>Short cue to play.</summary>
        public string Cue { get; set; }

        /// <summary>Music track to switch to. Empty string stops the current one.</summary>
        public string Track { get; set; }

        /// <summary>Another signal to publish, which is how a chapter scripts a sequence.</summary>
        public string Publish { get; set; }

        /// <summary>Camera shake amplitude in pixels. Zero shakes nothing.</summary>
        public float Shake { get; set; }

        /// <summary>World X to cut away to, so the player sees what a lever just did. Needs FocusSeconds.</summary>
        public float FocusX { get; set; }

        /// <summary>Seconds to hold on FocusX before easing back to the player. Zero focuses on nothing.</summary>
        public float FocusSeconds { get; set; }

        /// <summary>True plays the player's hit reaction without hurting them: a stagger, not a wound.</summary>
        public bool Flinch { get; set; }

        /// <summary>True ends the chapter and moves to whatever follows it.</summary>
        public bool EndsChapter { get; set; }

        /// <summary>How much of the chapter's dust blows from now, 0 to 1, reached over DustSeconds. Absent leaves it.</summary>
        public float? Dust { get; set; }

        /// <summary>Seconds the dust takes to reach Dust. Zero is at once.</summary>
        public float DustSeconds { get; set; }

        /// <summary>True carries this signal into every later chapter of the run, where a trigger's After can test it.</summary>
        public bool Remember { get; set; }

        /// <summary>One line, placed by its Voice: his thought by his head, the diary written into the world, narration in the jolongo's log only.</summary>
        public string Text { get; set; }

        /// <summary>Whose line Text is: "Diary" for Martí's own words, "Narration" for the road told (the log only), anything else his thought.</summary>
        public string Voice { get; set; }

        /// <summary>Seconds the line holds, fades included. Zero takes four.</summary>
        public float TextSeconds { get; set; }

        /// <summary>Seconds to go to negro, and the same back. Zero fades nothing.</summary>
        public float Fade { get; set; }

        /// <summary>Seconds held in negro between the two fades.</summary>
        public float FadeHold { get; set; }

        /// <summary>An item put into the jolongo, by Id.</summary>
        public string GrantItem { get; set; }

        /// <summary>A diary page found, by Id: kept, and its line shown.</summary>
        public string Page { get; set; }

        /// <summary>[x, y]: where he is put, at once; with a Fade and a Delay, a passage by sea between two shores of a chapter.</summary>
        public float[] PutBack { get; set; }

        /// <summary>He lies down on the floor where he stands and stays there: a night's sleep at a chapter's end.</summary>
        public bool LieDown { get; set; }

        /// <summary>He stands where he is and nothing moves him again this chapter: an end he watches, on a balcony.</summary>
        public bool Stands { get; set; }

        /// <summary>As Stands, raising his arms to the crowd once first (the Win row): Gómez on L13's balcony.</summary>
        public bool Hails { get; set; }

        /// <summary>True sits him down where he stands for the rest of the chapter, on the ground, his back to what is behind him (L14's end, under the ceiba).</summary>
        public bool Sits { get; set; }

        /// <summary>Seconds of an embrace: he is put with his middle at EmbraceX, facing EmbraceSide, and held in it (L5's Mayor General).</summary>
        public float Embrace { get; set; }
        public float EmbraceX { get; set; }
        public int EmbraceSide { get; set; } = 1;

        /// <summary>He gets up from where he lay: the morning after a night in the middle of a chapter.</summary>
        public bool GetsUp { get; set; }

        /// <summary>A thing put into his hand, by HeldModel Id: a hacho lit at the fogón, an armful of leaves.</summary>
        public string Hands { get; set; }

        /// <summary>True takes a checkpoint where he stands, so a death after the night does not undo it.</summary>
        public bool Checkpoint { get; set; }
    }

    /// <summary>A span a value is randomised inside, written [min, max] or as one number.</summary>
    public struct RangeModel
    {
        public RangeModel(float min, float max)
        {
            this.Min = min;
            this.Max = max;
        }

        public float Min { get; set; }
        public float Max { get; set; }
    }

    /// <summary>Shape set an emitter draws its particles from.</summary>
    public enum ParticleShape
    {
        Smoke = 0,
        Rain = 1,
        Groovy = 2,
        Irregular = 3,
        Colors = 4,

        /// <summary>A soft white puff fading at its edge: vapour, where Smoke is a grey cloud.</summary>
        Steam = 5,
    }

    /// <summary>A particle emitter declared in the level file instead of constructed in code.</summary>
    public class EmitterModel
    {
        /// <summary>Only for reading the file and the debug console.</summary>
        public string Name { get; set; }

        public Vector2 Position { get; set; }
        public ParticleShape Shape { get; set; }

        /// <summary>How long a particle lives, and for a burst how long it emits.</summary>
        public int DurationMs { get; set; } = 2000;

        /// <summary>Milliseconds between emissions. Zero would divide by zero and is clamped to one.</summary>
        public RangeModel Interval { get; set; }

        public RangeModel VelocityX { get; set; }
        public RangeModel VelocityY { get; set; }

        /// <summary>Wind or sag, added to a particle as it lives. Same per-frame units as the velocities.</summary>
        public Vector2 Acceleration { get; set; }

        /// <summary>Fraction of its velocity a particle keeps each frame. 1, the default, is no drag.</summary>
        public float Drag { get; set; } = 1.0f;

        /// <summary>Degrees.</summary>
        public RangeModel Rotation { get; set; }

        public RangeModel RotationSpeed { get; set; }
        public int Opacity { get; set; } = 255;
        public bool FadeIn { get; set; }
        public bool FadeOut { get; set; } = true;

        /// <summary>Ignored when both fades are on; the fader then splits the lifetime in half.</summary>
        public int FadeDelayMs { get; set; }

        public float ScaleFrom { get; set; } = 1.0f;
        public float ScaleTo { get; set; } = 1.0f;
        public int ScaleStartMs { get; set; }
        public int ScaleEndMs { get; set; }

        /// <summary>True runs it for the whole chapter, culled when it is far off camera.</summary>
        public bool Always { get; set; }

        /// <summary>What the emission point rides: "player", or the Id of a world object. Absent stays put.</summary>
        public string Follows { get; set; }

        /// <summary>Where on the followed body to emit from, out from its centre. A chimney is not the middle of a boat.</summary>
        public Vector2 FollowOffset { get; set; }

        /// <summary>Signal that fires one burst of it. An emitter with neither this nor Always never runs.</summary>
        public string BurstsOn { get; set; }
    }

    public class SurfaceModel
    {
        public List<Vector2> Vertices { get; set; }
    }

    public struct SpriteSheetState
    {
        public int FrameWidth { get; set; }
        public int FrameLength { get; set; }
        public SpriteState State { get; set; }

        /// <summary>Baked by PMNGInk and carried through, but playback does not honour it yet; states end by changing state.</summary>
        public bool Loop { get; set; }

        /// <summary>The carry this row is for, a HeldModel's Carry; absent on a state's plain row.</summary>
        public string Carry { get; set; }

        /// <summary>His holding hand in each frame, [x, y] in the cell; what he holds is drawn there.</summary>
        public int[][] Grip { get; set; }

        /// <summary>[page, x, y, left, top, width, height]: his near arm alone, drawn over what he holds; the box of the cell it covers, side by side a frame each.</summary>
        public int[] Front { get; set; }

        /// <summary>His hip's column in a cell wider than his body, which the cell is placed by; 0 is the cell's middle.</summary>
        public int HipX { get; set; }

        /// <summary>The width the code was fitted to, when the art needed more: the extra columns are on the right; 0 when it did not.</summary>
        public int Body { get; set; }

        /// <summary>[page, x, y] in sheet pixels: the top left of the row's strip on a paged sheet; absent, page 0 at the row's index times the frame height.</summary>
        public int[] At { get; set; }

        /// <summary>[left, top, bottom]: sheet pixels of art past each cell, drawn but never counted in the cell's coordinates; absent, none.</summary>
        public int[] Pad { get; set; }

        /// <summary>Each frame's drawn columns [left, right) in the cell, measured by tools/sprites/pages.py; absent on hand-typed sheets.</summary>
        public int[][] Span { get; set; }

        /// <summary>The Machete row's weapon per frame, [x, y, degrees] in the cell: in his fist, or its hilt at his belt before he draws it.</summary>
        public float[][] Weapon { get; set; }
    }

    public struct LayerModel
    {
        public float ScrollRate { get; set; }
        public List<string> TexturesNames { get; set; }
        public LayerType Type { get; set; }

        /// <summary>
        /// Draw multiplier. Leave 0 for 1:1; set it to use art authored at another size.
        /// </summary>
        public float Scale { get; set; }

        /// <summary>
        /// When true, the layer is scaled so one segment spans the design width, whatever its pixel size.
        /// </summary>
        public bool StretchToDesignWidth { get; set; }

        /// <summary>
        /// How far this layer is washed toward the chapter's haze colour, 0 to 1. Distance in a flat
        /// print is carried by how pale a thing is, and it is what keeps a silhouette off its backdrop.
        /// </summary>
        public float Fade { get; set; }

        /// <summary>[from, to, fall]: the layer is there only while the view's middle is in that stretch, coming in over fall.</summary>
        public float[] Shown { get; set; }

        /// <summary>[from, to, fall]: the layer goes over that stretch, fading out over fall; the night sky's day clouds.</summary>
        public float[] Hidden { get; set; }

        /// <summary>A threshold's Id it is outside or inside of, as a world object's (Level.Thresholds.cs).</summary>
        public string Outside { get; set; }
        public string Inside { get; set; }

        /// <summary>[from, to] in world x: the layer is drawn only on the part of the screen over that stretch, cut at a wall as Inside's halls are.</summary>
        public float[] Cut { get; set; }

        /// <summary>Signal after which the layer is there: the dawn sky of the morning after a night in the chapter.</summary>
        public string ShownAfter { get; set; }

        /// <summary>Signal after which the layer is gone: the dusk sky once the night has passed.</summary>
        public string HiddenAfter { get; set; }

        /// <summary>For a bottom layer, the pixels of its strip drawn under the frame while the view is on the ground: its room to rise as the view sinks.</summary>
        public float Below { get; set; }

        /// <summary>For a top layer, how many pixels higher on the screen it is drawn: a deep plane in front covers more of its foot.</summary>
        public float Lift { get; set; }

        /// <summary>"#RRGGBB" the layer's own pixels are multiplied by as drawn: a dark interior's walls, with nothing laid over the scene.</summary>
        public string Tint { get; set; }
    }

    public struct PositionScaleInfo //--- Not in use. For having only one StageObjectInfo with the texture and a list of position-scales for each instance
    {
        public Point Position { get; set; }
        public float Scale { get; set; }
    }
}
