//--- XNA's conventions in Unity: row-vector matrices, Direct3D's clip depth, rows top first (UnityGraphics.SetValues sets _XnaClip).
#ifndef PATRIA_XNA_INCLUDED
#define PATRIA_XNA_INCLUDED

float4x4 _XnaMatrix;
float4 _XnaClip;

float4 XnaPosition(float3 p)
{
    float4 o = mul(float4(p, 1.0), _XnaMatrix);
    o.y *= _XnaClip.x;
    o.z = (o.z * _XnaClip.y) + (o.w * _XnaClip.z);
    return o;
}

//--- The sampler of s0 as XNA's SamplerState chose it; XNA's linear is trilinear.
#if defined(PATRIA_POINT) && defined(PATRIA_WRAP)
SamplerState xna_point_repeat_sampler;
#define XNA_SAMPLER xna_point_repeat_sampler
#elif defined(PATRIA_POINT)
SamplerState xna_point_clamp_sampler;
#define XNA_SAMPLER xna_point_clamp_sampler
#elif defined(PATRIA_WRAP)
SamplerState xna_trilinear_repeat_sampler;
#define XNA_SAMPLER xna_trilinear_repeat_sampler
#else
SamplerState xna_trilinear_clamp_sampler;
#define XNA_SAMPLER xna_trilinear_clamp_sampler
#endif

#define XNA_SAMPLE(t, uv) t.Sample(XNA_SAMPLER, uv)

struct XnaVertex
{
    float3 position : POSITION;
    float4 color : COLOR;
    float2 uv : TEXCOORD0;
};

struct XnaPixel
{
    float4 position : SV_POSITION;
    float4 color : COLOR;
    float2 uv : TEXCOORD0;
};

XnaPixel XnaSpriteVertex(XnaVertex v)
{
    XnaPixel o;
    o.position = XnaPosition(v.position);
    o.color = v.color;
    o.uv = v.uv;
    return o;
}

#endif
