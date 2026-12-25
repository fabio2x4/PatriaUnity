// The finished frame forced into the silkscreen ink set.
// Ported from Legacy/PMGuanabo2x4/Content/Effects/Silkscreen.fx: the pixel stage as it is, drawn with SpriteBatch's vertices.
Shader "Patria/Silkscreen"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        [HideInInspector] _SrcBlend ("", Float) = 1
        [HideInInspector] _DstBlend ("", Float) = 10
        [HideInInspector] _SrcBlendA ("", Float) = 1
        [HideInInspector] _DstBlendA ("", Float) = 10
        [HideInInspector] _BlendOp ("", Float) = 0
        [HideInInspector] _BlendOpA ("", Float) = 0
        [HideInInspector] _ColorMask ("", Float) = 15
        [HideInInspector] _ZWrite ("", Float) = 0
        [HideInInspector] _ZTest ("", Float) = 8
        [HideInInspector] _Cull ("", Float) = 0
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" }
        Pass
        {
            Blend [_SrcBlend] [_DstBlend], [_SrcBlendA] [_DstBlendA]
            BlendOp [_BlendOp], [_BlendOpA]
            ColorMask [_ColorMask]
            ZWrite [_ZWrite]
            ZTest [_ZTest]
            Cull [_Cull]
            HLSLPROGRAM
            #pragma vertex XnaSpriteVertex
            #pragma fragment MainPS
            #pragma multi_compile_local _ PATRIA_POINT
            #pragma multi_compile_local _ PATRIA_WRAP
            #include "Xna.hlsl"

            Texture2D _MainTex;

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

            float4 MainPS(XnaPixel input) : SV_Target
            {
                float4 src = XNA_SAMPLE(_MainTex, input.uv) * input.color;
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
                float speck = Hash(floor(input.uv * ScreenSize));
                printed *= 1.0 + (speck - 0.5) * Grain;

                //--- Squared distance from the middle, so the fall-off is gentle until the corners.
                float2 offset = input.uv - 0.5;
                printed *= 1.0 - (Vignette + MoodVignette) * saturate(dot(offset, offset) * 2.2);

                return float4(saturate(printed), src.a);
            }
            ENDHLSL
        }
    }
}
