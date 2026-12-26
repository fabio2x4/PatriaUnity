// A house at the square's back with the shadows that climb its front (Square3D.DrawHouse): the sprite as the game draws it, its paper darkened.
Shader "Patria/Shaded"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _CrowdTex ("The shadows on the fronts", 2D) = "black" {}
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" }
        Pass
        {
            Blend One OneMinusSrcAlpha
            ZWrite Off
            ZTest Always
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #include "Xna.hlsl"

            Texture2D _MainTex;
            Texture2D _CrowdTex;
            SamplerState shaded_linear_clamp_sampler;
            float4 _Crowd;      // as Stage.shader's, over the fronts
            float4 _CrowdSize;
            float4 _ShadeInk;

            struct Pixel
            {
                float4 position : SV_POSITION;
                float4 color : COLOR;
                float2 uv : TEXCOORD0;
                float2 on : TEXCOORD1;
            };

            Pixel vert(XnaVertex v)
            {
                Pixel o;
                o.position = XnaPosition(v.position);
                o.color = v.color;
                o.uv = v.uv;
                o.on = (v.position.xy - _Crowd.xy) / _CrowdSize.xy;
                return o;
            }

            float4 frag(Pixel i) : SV_Target
            {
                float4 c = XNA_SAMPLE(_MainTex, i.uv) * i.color;
                //--- Outside what is kept the clamp finds its edge, which is always clear.
                float shade = _CrowdTex.SampleLevel(shaded_linear_clamp_sampler, i.on, 0).r * _Crowd.z;
                c.rgb *= lerp(float3(1.0, 1.0, 1.0), _ShadeInk.rgb, shade);
                return c;
            }
            ENDHLSL
        }
    }
}
