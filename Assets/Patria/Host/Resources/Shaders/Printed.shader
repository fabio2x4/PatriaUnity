// The gargoyle's shadow printed once on the church's wall (Square3D.Print): neither ever moves, so no frame pays for it. The wall's picture in,
// the same picture out with its paper darkened where, looking up the light, the gargoyle stands between.
Shader "Patria/Printed"
{
    Properties
    {
        _MainTex ("The wall", 2D) = "white" {}
        _Figure ("Who casts it", 2D) = "black" {}
    }
    SubShader
    {
        Pass
        {
            Blend Off
            ZWrite Off
            ZTest Always
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #include "UnityCG.cginc"
            #include "Taps.hlsl"

            Texture2D _MainTex;
            Texture2D _Figure;
            SamplerState printed_point_clamp_sampler;
            SamplerState printed_linear_clamp_sampler;
            float4 _Wall;       // the wall's X; the Z of its picture's left edge, the Y of its top; how dark the shadow is
            float4 _WallSize;   // its picture's size in the world
            float4 _U, _V;      // a point (x, y, 1) of the figure's plane to its picture; _U.w that plane's Z
            float4 _ToLight;
            float4 _ShadeInk;

            v2f_img vert(appdata_img v)
            {
                return vert_img(v);
            }

            float Figure(float2 uv)
            {
                return all(uv > 0.0) && all(uv < 1.0) ? _Figure.SampleLevel(printed_linear_clamp_sampler, uv, 0).a : 0.0;
            }

            float4 frag(v2f_img i) : SV_Target
            {
                float4 c = _MainTex.SampleLevel(printed_point_clamp_sampler, i.uv, 0);
                float3 p = float3(_Wall.x, _Wall.z + ((1.0 - i.uv.y) * _WallSize.y), _Wall.y + (i.uv.x * _WallSize.x));
                float t = (_U.w - p.z) / _ToLight.z;

                if (t <= 0.0)
                {
                    return c;
                }

                float3 on = float3(p.xy + (_ToLight.xy * t), 1.0);
                float2 uv = float2(dot(_U.xyz, on), dot(_V.xyz, on));
                float soft = 0.6 + (t * 0.016);
                float sum = Figure(uv);

                for (int k = 0; k < 12; k++)
                {
                    float2 tap = Taps[k] * soft;
                    sum += Figure(uv + float2(dot(_U.xy, tap), dot(_V.xy, tap)));
                }

                c.rgb *= lerp(float3(1.0, 1.0, 1.0), _ShadeInk.rgb, (sum / 13.0) * _Wall.w);
                return c;
            }
            ENDHLSL
        }
    }
}
