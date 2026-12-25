//--- Forces the finished frame into the silkscreen ink set, so any art reads as one print.

#if OPENGL
    #define SV_POSITION POSITION
    #define VS_SHADERMODEL vs_3_0
    #define PS_SHADERMODEL ps_3_0
#else
    #define VS_SHADERMODEL vs_4_0_level_9_1
    #define PS_SHADERMODEL ps_4_0_level_9_1
#endif

sampler2D Screen : register(s0);

float3 Ink0;
float3 Ink1;
float3 Ink2;
float3 Ink3;
float3 Ink4;

//--- 0 leaves the frame untouched, 1 snaps every pixel to an ink.
float Strength;

//--- Paper, applied after the inks: speckle in the ink density and a darkening toward the edges.
float Grain;
float Vignette;

//--- A chapter's mood over a stretch: 1 keeps the colour, 0 is grey; and how much more the edges close in.
float Saturation;
float MoodVignette;

//--- Design resolution, so one speck is one authored pixel whatever the window is scaled to.
float2 ScreenSize;

//--- Sine-free, because sin() of a coordinate in the thousands lost all its precision at ps_2_0,
//--- where this began, and the speckle collapsed to a flat tint. ps_3_0 would cope; it still works.
float Hash(float2 p)
{
    float3 seed = frac(float3(p.x, p.y, p.x) * 0.1031);
    seed += dot(seed, float3(seed.y, seed.z, seed.x) + 33.33);
    return frac((seed.x + seed.y) * seed.z);
}

struct PixelInput
{
    float4 Position : SV_POSITION;
    float4 Color    : COLOR0;
    float2 TexCoord : TEXCOORD0;
};

float4 MainPS(PixelInput input) : COLOR0
{
    float4 src = tex2D(Screen, input.TexCoord) * input.Color;
    float3 c = src.rgb;
    float grey = dot(c, float3(0.299, 0.587, 0.114));
    c = lerp(float3(grey, grey, grey), c, Saturation);

    //--- Squared distance: same ordering as the real one, without five square roots.
    float3 best = Ink0;
    float bestD = dot(c - Ink0, c - Ink0);

    float d = dot(c - Ink1, c - Ink1);
    if (d < bestD) { bestD = d; best = Ink1; }

    d = dot(c - Ink2, c - Ink2);
    if (d < bestD) { bestD = d; best = Ink2; }

    d = dot(c - Ink3, c - Ink3);
    if (d < bestD) { bestD = d; best = Ink3; }

    d = dot(c - Ink4, c - Ink4);
    if (d < bestD) { bestD = d; best = Ink4; }

    float3 printed = lerp(c, best, Strength);

    //--- Fixed to the pixel, never animated: paper does not swim between frames.
    float speck = Hash(floor(input.TexCoord * ScreenSize));
    printed *= 1.0 + (speck - 0.5) * Grain;

    //--- Squared distance from the middle, so the fall-off is gentle until the corners.
    float2 offset = input.TexCoord - 0.5;
    printed *= 1.0 - (Vignette + MoodVignette) * saturate(dot(offset, offset) * 2.2);

    return float4(saturate(printed), src.a);
}

technique Silkscreen
{
    pass P0
    {
        PixelShader = compile PS_SHADERMODEL MainPS();
    }
}
