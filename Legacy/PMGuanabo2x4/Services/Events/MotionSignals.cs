using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Services.Events
{
    /// <summary>
    /// A solid that rests on another solid. What it rests on carries it, and must not mistake it
    /// for a ceiling: a load sits above its support by definition.
    /// </summary>
    public interface ISupported
    {
        StillObject Support { get; }
    }

    /// <summary>
    /// A solid that gives way to the load it carries. A platform turns round; a crate passes the
    /// refusal down to whatever is carrying it, so a whole stack stops as one column.
    /// </summary>
    public interface IYieldsToLoad
    {
        void TurnBackVertically();
    }

    /// <summary>A platform whose motion can be driven from outside, and read by whatever rides it.</summary>
    public interface IMotorised
    {
        bool ActiveForMotion { get; set; }

        /// <summary>Pixels per second. Zero while stopped is not the same as ActiveForMotion being false.</summary>
        Microsoft.Xna.Framework.Vector2 Speed { get; }
    }

    /// <summary>Wires a platform's motion to the signals its model names.</summary>
    public static class MotionSignals
    {
        public static void Attach(EventBus bus, IMotorised platform, IMotionSignalModel model)
        {
            //--- Already running if a remembered signal says it should be, without waiting to be told again.
            if (bus.HasFired(model.StartsMovingIf))
            {
                platform.ActiveForMotion = true;
            }

            bus.Subscribe(model.StartsOn, () => platform.ActiveForMotion = true);
            bus.Subscribe(model.StopsOn, () => platform.ActiveForMotion = false);
            bus.Subscribe(model.TogglesOn, () => platform.ActiveForMotion = !platform.ActiveForMotion);
        }
    }
}
