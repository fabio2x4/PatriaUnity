//--- A grass strip bent by the wind: each pixel reads from up-wind by its height's give, the blades' feet held (Services/Presentation/Breeze.cs).

#if OPENGL
    #define SV_POSITION POSITION
    #define PS_SHADERMODEL ps_3_0
#else
    #define PS_SHADERMODEL ps_4_0_level_9_1
#endif

sampler2D Picture : register(s0);

float Clock;
float Wind;
float Bend;
float Stiff;
float Flutter;
float Width;

struct PixelInput
{
    float4 Position : SV_POSITION;
    float4 Color    : COLOR0;
    float2 TexCoord : TEXCOORD0;
};

float4 MainPS(PixelInput input) : COLOR0
{
    float2 uv = input.TexCoord;
    float s = saturate(1.0 - uv.y);
    float along = uv.x * Width * 0.0024;
    float sway = 0.35 + 0.45 * sin(Clock * 1.15 - along) + 0.2 * sin(Clock * 2.6 - along * 1.9 + 1.3);
    float shiver = Flutter * s * s * sin(Clock * 6.1 - along * 3.0 + s * 7.0);

    //--- Still at each tile's sides, so neighbours meet whatever their tiles are.
    float edge = smoothstep(0.0, 0.05, uv.x) * smoothstep(0.0, 0.05, 1.0 - uv.x);
    float give = Bend * Wind * (pow(s, Stiff) * sway + shiver) * edge;
    uv.x -= give / Width;
    return tex2D(Picture, uv) * input.Color;
}

technique Breeze
{
    pass P0
    {
        PixelShader = compile PS_SHADERMODEL MainPS();
    }
}
