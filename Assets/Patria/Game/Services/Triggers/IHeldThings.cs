using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Services.Triggers
{
    /// <summary>What a trigger asks of the things he holds and throws: is one of that kind in his hand, or lying in here.</summary>
    public interface IHeldThings
    {
        bool PlayerHolds(string kind);

        bool LyingIn(string kind, Rectangle area);

        /// <summary>Takes one of that kind: from his hand if he holds it, else the one lying in the area.</summary>
        void Take(string kind, Rectangle area);
    }
}
