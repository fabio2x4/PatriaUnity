using Microsoft.Xna.Framework;
using System.Collections.Generic;

namespace PMGuanabo2x4.Models
{
    public class LevelBuildCommand
    {
        public string LevelContentLocation { get; set; }
        public string LevelName { get; set; }
        public string CueName { get; set; }

        /// <summary>Chapter metadata. Absent in older files, which then behave exactly as before.</summary>
        public ChapterModel Chapter { get; set; }

        /// <summary>
        /// Where the player starts and respawns. Absent uses the engine default, so this is also
        /// the way to drop yourself next to the thing you are testing without touching code.
        /// </summary>
        public Vector2? PlayerStart { get; set; }

        /// <summary>
        /// Where a death sends the player back to, in ascending X. Reaching one moves the respawn
        /// point forward for the rest of the chapter. Absent means the chapter has none.
        /// </summary>
        public List<Vector2> Checkpoints { get; set; }

        /// <summary>
        /// What the distance washes toward, as "#RRGGBB". Absent uses the paper ink, which is the
        /// right answer for a print; a chapter with its own weather can say otherwise.
        /// </summary>
        public string Haze { get; set; }

        /// <summary>
        /// The line below which a fall is fatal, in world Y. Absent keeps the old behaviour, which is
        /// a plane one screen down — arbitrary for a chapter that scrolls, and the reason a pool
        /// could never be deeper than about a hundred pixels. Set it per chapter: shallow where a
        /// drop should kill, deep where the ground merely goes down.
        /// </summary>
        public float? DeathY { get; set; }

        /// <summary>How far above y 0 the world goes, as a negative world Y; the camera rises to follow him up to it. Absent is one screen up; 0 is the old one-screen world.</summary>
        public float? TopY { get; set; }

        /// <summary>Where on screen his feet were taken to be when its depth props were placed (tools/inland/floats.py reframe); the game only carries it.</summary>
        public int Framing { get; set; }

        /// <summary>Plants bend in the wind by Content/Breeze.json: its pictures behind, on his line and in front, each turned whole by its own gusts.</summary>
        public bool Breeze { get; set; }

        /// <summary>How far down the world goes, in world Y; the camera sinks to follow him there. Absent is one screen deep.</summary>
        public float? BottomY { get; set; }

        /// <summary>The x spans, [from, to], where the view may sink to BottomY: a well, a burrow. Absent is the whole chapter.</summary>
        public List<Vector2> Deeps { get; set; }

        /// <summary>Where the camera may draw back over a drop (Level.Camera.cs); absent, it never does.</summary>
        public List<RevealModel> Reveals { get; set; }

        /// <summary>Walls the view goes through into a building, as Inside's (Level.Thresholds.cs); absent, none.</summary>
        public List<ThresholdModel> Thresholds { get; set; }

        /// <summary>Fronts drawn in perspective that turn as the view moves (Level.Turns.cs); absent, none.</summary>
        public List<TurnModel> Turns { get; set; }

        /// <summary>Chutes he slides down on his seat (Level.Chutes.cs).</summary>
        public List<ChuteModel> Chutes { get; set; }

        /// <summary>The x spans, [from, to], where the near grass is not drawn: a ship's deck, a stone quay. It fades out over a few hundred pixels at each end.</summary>
        public List<Vector2> Bare { get; set; }

        /// <summary>The x spans that are night, [from, to, how dark 0 to 1, how far it takes to fall, top, bottom]: lanterns and the farol light them.</summary>
        public List<float[]> Darks { get; set; }

        /// <summary>Rooms he goes into without leaving the chapter, an ingenio's halls: dark only between the signals that he went in and came out.</summary>
        public List<RoomModel> Rooms { get; set; }

        /// <summary>Lights with no object of their own: shafts, fireflies, coloured glows.</summary>
        public List<LightModel> Lights { get; set; }

        /// <summary>The x spans with a mood of their own, [from, to, fall, saturation, mist, vignette, glow, rain kept, motes]: Limbo's grey, Gris's colour.</summary>
        public List<float[]> Moods { get; set; }

        /// <summary>The x spans whose distance washes toward a colour of its own instead of Haze.</summary>
        public List<HazeSpanModel> Hazes { get; set; }

        /// <summary>The only places a fall past DeathY kills. Outside them a fall is a level bug, and the player is put back on the ground he last stood on.</summary>
        public List<PitModel> Pits { get; set; }

        /// <summary>Every fall kills, as before Pits existed; for a chapter of open drops not yet reworked.</summary>
        public bool EveryGapIsAPit { get; set; }

        /// <summary>Regions that publish signals as the player moves through the chapter.</summary>
        public List<TriggerModel> Triggers { get; set; }

        /// <summary>What those signals do beyond moving solids: sound, camera, chaining, the end of the chapter.</summary>
        public List<ReactionModel> Reactions { get; set; }

        /// <summary>Particle emitters, either running all chapter or bursting on a signal.</summary>
        public List<EmitterModel> Emitters { get; set; }
        public List<LayerModel> BackGroundList { get; set; }
        public List<AnimatedSpriteModel> WorldSprites { get; set; }
        public List<SpriteModelBase> WorldObjects { get; set; }

        /// <summary>
        /// First element in the collection (actor) would be the first step in level control logic, the last one would be the final level control logic.
        /// </summary>
        public List<AnimatedSpriteModel> LevelActors { get; set; }
    }
}