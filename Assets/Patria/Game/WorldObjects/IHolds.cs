using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.WorldObjects
{
    /// <summary>Something that has him and will not let him walk or jump: a trap's jaws, a snake's coils. Fresh presses are his struggle.</summary>
    public interface IHolds
    {
        /// <summary>One frame of holding him; it lets him go itself with BreakFree.</summary>
        void Hold(UserControlledSprite player, float elapsed, bool struggled);
    }
}
