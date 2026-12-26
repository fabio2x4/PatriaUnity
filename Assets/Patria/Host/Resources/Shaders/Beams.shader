// The moon in the nave's dusty air (Nave3D.DrawBeams). Pass 0, small, before the frame: along each line of sight from the far wall to his line,
// how much of the way is in the light, so a window's bars stripe its beam. Pass 1 adds that to the room.
Shader "Patria/Beams"
{
    Properties
    {
        _MainTex ("Beams", 2D) = "black" {}
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" }
        ZWrite Off
        ZTest Always
        Cull Off

        HLSLINCLUDE
        #pragma target 3.5
        #include "Xna.hlsl"
        #include "Moon.hlsl"

        struct Pixel
        {
            float4 position : SV_POSITION;
            float4 color : COLOR;
            float2 uv : TEXCOORD0;
            float2 at : TEXCOORD1;
        };

        Pixel vert(XnaVertex v)
        {
            Pixel o;
            o.position = XnaPosition(v.position);
            o.color = v.color;
            o.uv = v.uv;
            o.at = v.position.xy;
            return o;
        }
        ENDHLSL

        Pass
        {
            Blend Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag

            #pragma multi_compile_local_fragment _ NAVE_LOFT
            #define STEPS 40

            float4 frag(Pixel i) : SV_Target
            {
                float sum = 0.0;

                for (int k = 0; k < STEPS; k++)
                {
                    float z = _MoonFall.z * ((k + 0.5) / STEPS);
                    //--- Back through the lens to that depth.
                    float f = z / (_NaveLens.w - z);
                    float3 p = float3((i.at + (f * _NaveLens.xz)) / (1.0 + f), z);
                    //--- Denser by the window, thinning as it comes down.
                    sum += Moon(p) * (0.45 + (0.55 * z / _MoonFall.z));
                }

                return sum / STEPS;
            }
            ENDHLSL
        }

        Pass
        {
            Blend One One
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag

            Texture2D _MainTex;
            float4 _BeamInk;

            float4 frag(Pixel i) : SV_Target
            {
                return float4(_MainTex.SampleLevel(moon_linear_clamp_sampler, i.uv, 0).r * _BeamInk.rgb, 0.0);
            }
            ENDHLSL
        }
    }
}
