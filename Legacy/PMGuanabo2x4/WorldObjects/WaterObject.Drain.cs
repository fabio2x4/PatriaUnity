using System;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>Water held back by a jam that runs off once the jam gives way (L3's poza larga, 2026-12-11): the surface falls to its trickle over the bed.</summary>
    public partial class WaterObject
    {
        private string drainsOn;
        private float drainsTo = float.NaN;
        private float drainSpeed;
        private float outletX;
        private bool draining;

        private const float DefaultDrainSpeed = 60.0f;

        /// <summary>How wide the churn is where it runs out.</summary>
        private const float OutletReach = 70.0f;

        private void BuildDrain(WaterObjectModel model)
        {
            if (!model.DrainsTo.HasValue || string.IsNullOrWhiteSpace(model.DrainsOn))
            {
                return;
            }

            floorY = position.Y + depth;
            drainsOn = model.DrainsOn;
            drainsTo = Math.Min(model.DrainsTo.Value, floorY - 1.0f);
            drainSpeed = model.DrainSpeed > 0.0f ? model.DrainSpeed : DefaultDrainSpeed;
            outletX = model.OutletX ?? position.X;
            wadesAlways = Wade;

            //--- Let go before the last checkpoint: run off already.
            if (level != null && level.Events.HasFired(drainsOn))
            {
                position.Y = drainsTo;
                depth = Math.Max(1, (int)Math.Round(floorY - position.Y));
                Wade = true;
            }
        }

        /// <summary>Down toward its trickle once its signal has come, churning at the outlet as it goes.</summary>
        private void Drain(float elapsed)
        {
            if (float.IsNaN(drainsTo) || level == null)
            {
                return;
            }

            bool was = draining;
            draining = position.Y < drainsTo && level.Events.HasFired(drainsOn);

            if (draining)
            {
                position.Y = Math.Min(drainsTo, position.Y + (drainSpeed * elapsed));
                depth = Math.Max(1, (int)Math.Round(floorY - position.Y));
                Wade = wadesAlways || depth < WadeUnder;

                if (Clear)
                {
                    Churn(outletX - OutletReach, outletX + OutletReach, elapsed);
                }
            }

            if (was != draining && Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + (Id ?? "water") + (draining ? " starts running off" : " has run off") + " at " + (int)position.Y);
            }
        }
    }
}
