using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Particles
{
	public class ParticleEngine_Scaler
	{
		public float ScaleFrom { get; set; }
		public float ScaleTo { get; set; }
		public int ScaleStartTime { get; set; }	// Scale start time in milliseconds
		public int ScaleEndTime { get; set; }	// Scale end time in milliseconds

		public ParticleEngine_Scaler(bool active, float scale)
			: this(active, scale, scale, 0, 0)
		{
		}

		public ParticleEngine_Scaler(float scaleFrom, float scaleTo, int scaleStartTime, int scaleEndTime)
			: this(true, scaleFrom, scaleTo, scaleStartTime, scaleEndTime)
		{
		}

		private ParticleEngine_Scaler(bool active, float scaleFrom, float scaleTo, int scaleStartTime, int scaleEndTime)
		{
			ScaleFrom = scaleFrom;
			ScaleTo = scaleTo;
			ScaleStartTime = scaleStartTime;
			ScaleEndTime = scaleEndTime;
		}

		public void Scale(Particle particle, float ParticleLifeTime)
		{
			if (particle.CurrentLifeTime < ScaleStartTime)
			{
				particle.Scale = ScaleFrom;
			}
            else if (particle.CurrentLifeTime >= ScaleEndTime)
			{
				particle.Scale = ScaleTo;
			}
			else
			{
                particle.Scale = ScaleFrom + (((particle.CurrentLifeTime - ScaleStartTime) / (ScaleEndTime - ScaleStartTime)) * (ScaleTo - ScaleFrom));
			}
		}
	}
}
