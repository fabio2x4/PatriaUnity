using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Particles
{
	public class ParticleEngine_Fader
	{
		public bool ParticleFadeIn { get; set; }
		public bool ParticleFadeOut { get; set; }
		public int FadeDelay { get; set; }

		public ParticleEngine_Fader(bool particleFadeIn, bool particleFadeOut)
			: this(particleFadeIn, particleFadeOut, 0)
		{
		}

		public ParticleEngine_Fader(bool particleFadeIn, bool particleFadeOut, int fadeDelay)
		{
			ParticleFadeIn = particleFadeIn;
			ParticleFadeOut = particleFadeOut;
			FadeDelay = fadeDelay;
		}

		public int Fade(Particle particle, float ParticleLifeTime)
		{
			int fade = particle.Fade;

			if (ParticleFadeIn && ParticleFadeOut)
			{
				FadeDelay = (int)ParticleLifeTime / 2;
			}

			// Fade in
			if (ParticleFadeIn)
			{
                if (particle.CurrentLifeTime <= ParticleLifeTime - FadeDelay)
				{
                    fade = (int)(((particle.CurrentLifeTime) / (ParticleLifeTime - FadeDelay)) * particle.InitialOpacity);
				}
			}

			// Fade out
			if (ParticleFadeOut)
			{
                if (particle.CurrentLifeTime > FadeDelay)
				{
                    fade = particle.InitialOpacity - (int)(((particle.CurrentLifeTime - FadeDelay) / (ParticleLifeTime - FadeDelay)) * particle.InitialOpacity);
				}
			}

			return fade;
		}
	}
}
