// The nave's floor (Nave3D.DrawFloor): his own tread laid back on its plane, the moon's pools on it with the window bars in them, and in the
// pools the shadows of him and of what stands on his line.
Shader "Patria/NaveFloor"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _FiguresTex ("What stands on his line", 2D) = "black" {}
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
            #pragma multi_compile_local_fragment _ NAVE_LOFT
            #include "Xna.hlsl"
            #include "Moon.hlsl"
            #include "Taps.hlsl"

            Texture2D _MainTex;
            Texture2D _FiguresTex;
            SamplerState floor_trilinear_clamp_aniso8_sampler;
            float4 _Figures;    // the corner of the world his line's figures are kept from, and one over that piece's size
            float4 _Floor;      // the light with no moon by his line and at the far wall's foot; how far that takes; how dark a shadow is out of the moon

            float4 _JamOver;    // the jammed roof over the floor: its west and east sides, how far back along the light its foot is, how deep it goes

            struct Pixel
            {
                float4 position : SV_POSITION;
                float4 color : COLOR;
                float2 uv : TEXCOORD0;
                float3 at : TEXCOORD1;
            };

            Pixel vert(XnaVertex v)
            {
                Pixel o;
                o.position = XnaPosition(float3(NaveSeen(v.position), 0.0)) * ((_NaveLens.w - v.position.z) / _NaveLens.w);
                o.color = v.color;
                o.uv = v.uv;
                o.at = v.position;
                return o;
            }

            float Figure(float2 uv)
            {
                return _FiguresTex.SampleLevel(moon_linear_clamp_sampler, uv, 0).a;
            }

            float Shadow(float3 p)
            {
                float2 uv = (p.xy - (_MoonFall.xy * p.z) - _Figures.xy) * _Figures.zw;

                if (p.z <= 0.0 || uv.y <= 0.0)
                {
                    return 0.0;
                }

                //--- Firm at their feet, softer the further it falls.
                float2 soft = (0.6 + (p.z * 0.02)) * _Figures.zw;
                float sum = Figure(uv);

                for (int i = 0; i < 12; i++)
                {
                    sum += Figure(uv + (Taps[i] * soft));
                }

                return sum / 13.0;
            }

            //--- Behind his line the figures say nothing; there the roof hanging over the floor stops the moon, wherever its light would come through that depth.
            float UnderJam(float3 p)
            {
                float most = _JamOver.w + p.z;
                float x0 = _JamOver.x + (_MoonFall.x * _JamOver.z), x1 = _JamOver.y + (_MoonFall.x * most);
                return saturate((p.x - x0) / 16.0) * saturate((x1 - p.x) / 16.0) * saturate((most - _JamOver.z) / 30.0) * step(p.z, 0.0);
            }

            float4 frag(Pixel i) : SV_Target
            {
                float4 c = _MainTex.Sample(floor_trilinear_clamp_aniso8_sampler, i.uv) * i.color;
                //--- The earth's face under the near edge is turned from the moon.
                float face = step(i.at.y, 660.5);
                float shade = max(Shadow(i.at), UnderJam(i.at)) * face;
                float still = lerp(_Floor.x, _Floor.y, saturate(-i.at.z / _Floor.z)) * (1.0 - (_Floor.w * shade));
#if defined(NAVE_LOFT)
                //--- Under the loft the room's own light is less too.
                still *= 1.0 - (0.4 * saturate((_Loft.y + 40.0 - i.at.x) / 160.0) * saturate((120.0 - i.at.z) / 240.0));
#endif
                c.rgb = (c.rgb * still) + Moonlit(c.rgb, Moon(i.at) * (1.0 - shade) * face);
                return c;
            }
            ENDHLSL
        }
    }
}
