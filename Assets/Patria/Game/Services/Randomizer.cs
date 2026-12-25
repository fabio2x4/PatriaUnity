using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;

namespace PMGuanabo2x4.Services
{
    public static class Randomizer
    {
        public static double RandomizeDouble(MinMax4Rnd randomMinMax)
        {
            double min = randomMinMax.Min;
            double max = randomMinMax.Max;

            if (min == max)
                return max;
            else
                return min + (Game2x4.rnd.NextDouble() * (max - min));
        }

        public static float RandomizeFloat(MinMax4Rnd randomMinMax)
        {
            float min = (float)randomMinMax.Min;
            float max = (float)randomMinMax.Max;

            if (min == max)
                return max;
            else
                return min + ((float)Game2x4.rnd.NextDouble() * (max - min));
        }
    }

    public class MinMax4Rnd
    {
        public double Min { get; set; }
        public double Max { get; set; }

        public MinMax4Rnd(double value)
            : this(value, value)
        {
        }

        public MinMax4Rnd(double min, double max)
        {
            Min = min;
            Max = max;
        }
    }


}//--- namespace
