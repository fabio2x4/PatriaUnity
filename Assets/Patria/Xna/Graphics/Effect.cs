using System;
using System.Collections;
using System.Collections.Generic;
using Patria.Xna;

namespace Microsoft.Xna.Framework.Graphics
{
    /// <summary>An effect is its name and its parameter values; the backend knows what each named effect draws like.</summary>
    public class Effect : GraphicsResource
    {
        private readonly EffectTechnique technique;

        public Effect(GraphicsDevice graphicsDevice, string name)
        {
            GraphicsDevice = graphicsDevice;
            Name = name;
            Parameters = new EffectParameterCollection();
            technique = new EffectTechnique(this);
            Techniques = new EffectTechniqueCollection(technique);
        }

        protected Effect(Effect cloneSource)
            : this(cloneSource.GraphicsDevice, cloneSource.Name)
        {
        }

        public EffectParameterCollection Parameters { get; }
        public EffectTechniqueCollection Techniques { get; }

        public EffectTechnique CurrentTechnique
        {
            get { return technique; }
            set { }
        }

        /// <summary>Runs before the draw, as XNA's does: built-in effects compute their matrices here.</summary>
        protected internal virtual void OnApply() { }

        /// <summary>True for effects with their own vertex stage (SpriteEffect, BasicEffect); the game's .fx files are pixel stages only.</summary>
        public virtual bool HasVertexStage
        {
            get { return false; }
        }

        internal void Apply()
        {
            OnApply();
            GraphicsDevice.CurrentEffect = this;

            if (HasVertexStage)
            {
                GraphicsDevice.VertexEffect = this;
            }
        }

        /// <summary>The values as they are now, for one draw.</summary>
        public virtual EffectValues Snapshot()
        {
            var values = new EffectValues();

            foreach (EffectParameter parameter in Parameters)
            {
                values.Values[parameter.Name] = parameter.Value;
            }

            return values;
        }

        public virtual Effect Clone()
        {
            return new Effect(this);
        }
    }

    public sealed class EffectTechnique
    {
        internal EffectTechnique(Effect effect)
        {
            Passes = new EffectPassCollection(new EffectPass(effect));
        }

        public string Name { get { return "Default"; } }
        public EffectPassCollection Passes { get; }
    }

    public sealed class EffectTechniqueCollection : IEnumerable<EffectTechnique>
    {
        private readonly EffectTechnique only;

        internal EffectTechniqueCollection(EffectTechnique only)
        {
            this.only = only;
        }

        public int Count { get { return 1; } }
        public EffectTechnique this[int index] { get { return only; } }
        public EffectTechnique this[string name] { get { return only; } }
        public IEnumerator<EffectTechnique> GetEnumerator() { yield return only; }
        IEnumerator IEnumerable.GetEnumerator() { return GetEnumerator(); }
    }

    public sealed class EffectPass
    {
        private readonly Effect effect;

        internal EffectPass(Effect effect)
        {
            this.effect = effect;
        }

        public string Name { get { return "P0"; } }

        public void Apply()
        {
            effect.Apply();
        }
    }

    public sealed class EffectPassCollection : IEnumerable<EffectPass>
    {
        private readonly EffectPass only;

        internal EffectPassCollection(EffectPass only)
        {
            this.only = only;
        }

        public int Count { get { return 1; } }
        public EffectPass this[int index] { get { return only; } }
        public EffectPass this[string name] { get { return only; } }
        public IEnumerator<EffectPass> GetEnumerator() { yield return only; }
        IEnumerator IEnumerable.GetEnumerator() { return GetEnumerator(); }
    }

    /// <summary>Parameters are made when first asked for, so every name the game sets reaches the backend.</summary>
    public sealed class EffectParameterCollection : IEnumerable<EffectParameter>
    {
        private readonly Dictionary<string, EffectParameter> parameters = new Dictionary<string, EffectParameter>(StringComparer.Ordinal);

        public int Count { get { return parameters.Count; } }

        public EffectParameter this[string name]
        {
            get
            {
                if (!parameters.TryGetValue(name, out EffectParameter parameter))
                {
                    parameter = new EffectParameter(name);
                    parameters[name] = parameter;
                }

                return parameter;
            }
        }

        public IEnumerator<EffectParameter> GetEnumerator() { return parameters.Values.GetEnumerator(); }
        IEnumerator IEnumerable.GetEnumerator() { return GetEnumerator(); }
    }

    public sealed class EffectParameter
    {
        internal EffectParameter(string name)
        {
            Name = name;
        }

        public string Name { get; }
        public object Value { get; private set; }

        public void SetValue(bool value) { Value = value; }
        public void SetValue(int value) { Value = value; }
        public void SetValue(float value) { Value = value; }
        public void SetValue(float[] value) { Value = value?.Clone(); }
        public void SetValue(Vector2 value) { Value = value; }
        public void SetValue(Vector2[] value) { Value = value?.Clone(); }
        public void SetValue(Vector3 value) { Value = value; }
        public void SetValue(Vector3[] value) { Value = value?.Clone(); }
        public void SetValue(Vector4 value) { Value = value; }
        public void SetValue(Vector4[] value) { Value = value?.Clone(); }
        public void SetValue(Matrix value) { Value = value; }
        public void SetValue(Texture value) { Value = value; }
        public void SetValue(Color value) { Value = value.ToVector4(); }

        public float GetValueSingle() { return Value is float f ? f : 0f; }
        public Vector2 GetValueVector2() { return Value is Vector2 v ? v : Vector2.Zero; }
        public Vector3 GetValueVector3() { return Value is Vector3 v ? v : Vector3.Zero; }
        public Vector4 GetValueVector4() { return Value is Vector4 v ? v : Vector4.Zero; }
        public Matrix GetValueMatrix() { return Value is Matrix m ? m : Matrix.Identity; }
        public Texture2D GetValueTexture2D() { return Value as Texture2D; }
    }

    /// <summary>SpriteBatch's own effect: the sprite matrix times the projection of the viewport, as MonoGame's.</summary>
    public class SpriteEffect : Effect
    {
        private Viewport lastViewport;
        private Matrix projection;

        public SpriteEffect(GraphicsDevice device)
            : base(device, "SpriteEffect")
        {
        }

        public Matrix? TransformMatrix { get; set; }

        public override bool HasVertexStage
        {
            get { return true; }
        }

        /// <summary>The matrix the vertices are drawn with, as MonoGame's MatrixTransform.</summary>
        public Matrix Final { get; private set; }

        protected internal override void OnApply()
        {
            Viewport vp = GraphicsDevice.Viewport;

            if (vp.Width != lastViewport.Width || vp.Height != lastViewport.Height)
            {
                Matrix.CreateOrthographicOffCenter(0, vp.Width, vp.Height, 0, 0, -1, out projection);
                lastViewport = vp;
            }

            Final = TransformMatrix.HasValue ? TransformMatrix.GetValueOrDefault() * projection : projection;
            Parameters["MatrixTransform"].SetValue(Final);
        }
    }

    public sealed class DirectionalLight
    {
        public Vector3 DiffuseColor { get; set; }
        public Vector3 Direction { get; set; } = Vector3.Down;
        public Vector3 SpecularColor { get; set; }
        public bool Enabled { get; set; }
    }

    /// <summary>XNA's BasicEffect as properties; the backend lights and textures it the same way.</summary>
    public class BasicEffect : Effect, IEffectMatrices
    {
        public override bool HasVertexStage
        {
            get { return true; }
        }

        public BasicEffect(GraphicsDevice device)
            : base(device, "BasicEffect")
        {
        }

        public Matrix World { get; set; } = Matrix.Identity;
        public Matrix View { get; set; } = Matrix.Identity;
        public Matrix Projection { get; set; } = Matrix.Identity;
        public Vector3 DiffuseColor { get; set; } = Vector3.One;
        public Vector3 EmissiveColor { get; set; } = Vector3.Zero;
        public Vector3 SpecularColor { get; set; } = Vector3.One;
        public float SpecularPower { get; set; } = 16f;
        public float Alpha { get; set; } = 1f;
        public Vector3 AmbientLightColor { get; set; } = Vector3.Zero;
        public bool LightingEnabled { get; set; }
        public bool PreferPerPixelLighting { get; set; }
        public bool TextureEnabled { get; set; }
        public bool VertexColorEnabled { get; set; }
        public bool FogEnabled { get; set; }
        public float FogStart { get; set; }
        public float FogEnd { get; set; } = 1f;
        public Vector3 FogColor { get; set; }
        public Texture2D Texture { get; set; }
        public DirectionalLight DirectionalLight0 { get; } = new DirectionalLight { Enabled = true, DiffuseColor = Vector3.One };
        public DirectionalLight DirectionalLight1 { get; } = new DirectionalLight();
        public DirectionalLight DirectionalLight2 { get; } = new DirectionalLight();

        public void EnableDefaultLighting()
        {
            LightingEnabled = true;
            AmbientLightColor = new Vector3(0.05333332f, 0.09882354f, 0.1819608f);
            DirectionalLight0.Direction = new Vector3(-0.5265408f, -0.5735765f, -0.6275069f);
            DirectionalLight0.DiffuseColor = new Vector3(1, 0.9607844f, 0.8078432f);
            DirectionalLight0.SpecularColor = new Vector3(1, 0.9607844f, 0.8078432f);
            DirectionalLight0.Enabled = true;
            DirectionalLight1.Direction = new Vector3(0.7198464f, 0.3420201f, 0.6040227f);
            DirectionalLight1.DiffuseColor = new Vector3(0.9647059f, 0.7607844f, 0.4078432f);
            DirectionalLight1.SpecularColor = Vector3.Zero;
            DirectionalLight1.Enabled = true;
            DirectionalLight2.Direction = new Vector3(0.4545195f, -0.7660444f, 0.4545195f);
            DirectionalLight2.DiffuseColor = new Vector3(0.3231373f, 0.3607844f, 0.3937255f);
            DirectionalLight2.SpecularColor = new Vector3(0.3231373f, 0.3607844f, 0.3937255f);
            DirectionalLight2.Enabled = true;
        }

        public override EffectValues Snapshot()
        {
            EffectValues values = base.Snapshot();
            var v = values.Values;
            v["World"] = World;
            v["View"] = View;
            v["Projection"] = Projection;
            v["DiffuseColor"] = DiffuseColor;
            v["EmissiveColor"] = EmissiveColor;
            v["SpecularColor"] = SpecularColor;
            v["SpecularPower"] = SpecularPower;
            v["Alpha"] = Alpha;
            v["AmbientLightColor"] = AmbientLightColor;
            v["LightingEnabled"] = LightingEnabled;
            v["TextureEnabled"] = TextureEnabled;
            v["VertexColorEnabled"] = VertexColorEnabled;
            v["Texture"] = Texture;
            DirectionalLight[] lights = { DirectionalLight0, DirectionalLight1, DirectionalLight2 };

            for (int i = 0; i < 3; i++)
            {
                v["Light" + i + "Enabled"] = lights[i].Enabled;
                v["Light" + i + "Direction"] = lights[i].Direction;
                v["Light" + i + "Diffuse"] = lights[i].DiffuseColor;
                v["Light" + i + "Specular"] = lights[i].SpecularColor;
            }

            return values;
        }
    }

    public interface IEffectMatrices
    {
        Matrix Projection { get; set; }
        Matrix View { get; set; }
        Matrix World { get; set; }
    }
}
