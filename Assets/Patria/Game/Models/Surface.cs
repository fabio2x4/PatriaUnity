using System.Collections.Generic;

namespace PMGuanabo2x4.Models
{
    public class Surface
    {
        public Surface()
        {
            this.Lines = new List<Line>();
        }

        public List<Line> Lines { get; set; }

        public float MaxX { get; set; }
        public float MinX { get; set; }
    }

    /// <summary>A solid whose real top is a surface line, not the top of its bounding box.</summary>
    public interface ISurfaced
    {
        List<Surface> Surfaces { get; }
    }
}
