//--- The nave's lens and the moon through its far wall (Nave3D.cs), for every shader of the room.
#ifndef PATRIA_MOON_INCLUDED
#define PATRIA_MOON_INCLUDED

float4 _NaveLens;   // the view's middle, how much of the depth is on, the eye's Y, the eye's distance from his line
float4 _MoonFall;   // how far the light goes east and down for each px toward the eye; the far wall's Z; the moon's strength now
float4 _MoonArea;   // the corner of the far wall its picture starts at, and that picture's size in the world
float4 _MoonInk;    // the colour the moon adds to what the paper has
Texture2D _MoonTex;
#if defined(NAVE_LOFT)
Texture2D _DeckTex;
float4 _DeckArea;   // where the picture of the choir loft's deck starts in x and z, and one over its size
float4 _Loft;       // the deck's height, its east edge
#endif
SamplerState moon_linear_clamp_sampler;

float2 NaveSeen(float3 p)
{
    float f = p.z / (_NaveLens.w - p.z);
    return float2(p.x + (f * _NaveLens.y * (p.x - _NaveLens.x)), p.y + (f * (p.y - _NaveLens.z)));
}

//--- What of the moon reaches a point: back along its light to the far wall, and whether that is a hole in it. No shadow map.
float Moon(float3 p)
{
    float t = p.z - _MoonFall.z;
    float2 on = (p.xy - (_MoonFall.xy * t) - _MoonArea.xy) / _MoonArea.zw;
    float lit = _MoonTex.SampleLevel(moon_linear_clamp_sampler, on, 0).r * _MoonFall.w;
#if defined(NAVE_LOFT)
    //--- Under the loft, only what comes between its boards: back along the light to the deck, and whether that is a hole in it.
    float up = (p.y - _Loft.x) / _MoonFall.y;
    float2 deck = (p.xz - (float2(_MoonFall.x, 1.0) * up) - _DeckArea.xy) * _DeckArea.zw;
    lit *= up > 0.0 ? _DeckTex.SampleLevel(moon_linear_clamp_sampler, float2(deck.x, 1.0 - deck.y), 0).r : 1.0;
#endif
    return lit;
}

//--- What the moon adds to a paper: its own silver more than the paper's colour. The ink has nothing to give back and stays black.
float3 Moonlit(float3 paper, float lit)
{
    return lerp(paper, dot(paper, float3(0.3, 0.59, 0.11)), 0.55) * _MoonInk.rgb * lit;
}

#endif
