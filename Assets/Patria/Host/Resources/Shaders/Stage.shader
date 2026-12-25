// A face of the square in 3D (Square3D.cs): the ground, the church. Its points are in game space (Z toward the eye), seen through the
// square's lens (Level.Square.cs) into the world's own pixels and then through the game's own matrix, so zoom and shake are the game's.
// One light, far off, that stays put. The ink stays black whatever it does: light and shade are multiplied in, so only the paper takes them.
Shader "Patria/Stage"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _CastTex ("His figure", 2D) = "black" {}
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
            Texture2D _CastTex;
            SamplerState stage_trilinear_clamp_aniso8_sampler;
            SamplerState stage_linear_clamp_sampler;

            float4 _Lens;       // the view's middle, how much of the depth is on, the eye's offset west of the middle, the eye's Y
            float _Distance;    // the eye's distance from his line
            float4 _Rest;       // the eye's X the flat pictures were drawn from; and the picture's corner, for one thrown on the faces
            float4 _Picture;    // that picture's size, and 1 when it is thrown so
            float _Straight;    // 1 for a picture whose colours are not yet multiplied by its alpha
            float4 _ToLight;    // the way to the light; w what a face turned from it still gets
            float4 _Normal;
            float4 _Ink;        // what the game multiplies the picture by: its fade
            float4 _Cast;       // his figure's square of the world: corner, size; w how dark the shadow is
            float4 _ShadeInk;   // what the paper is multiplied by in full shadow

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
                float3 p = v.position;
                float f = p.z / (_Distance - p.z);
                float2 seen = float2(p.x + (f * (_Lens.z + (_Lens.y * (p.x - _Lens.x)))), p.y + (f * (p.y - _Lens.w)));
                //--- Times its distance, so the picture on a face going away is laid in true perspective.
                o.position = XnaPosition(float3(seen, 0.0)) * ((_Distance - p.z) / _Distance);
                o.color = v.color;
                o.uv = v.uv;
                o.at = p;
                return o;
            }

            static const float2 Taps[12] =
            {
                float2(-0.326, -0.406), float2(-0.840, -0.074), float2(-0.696, 0.457), float2(-0.203, 0.621), float2(0.962, -0.195), float2(0.473, -0.480),
                float2(0.519, 0.767), float2(0.185, -0.893), float2(0.507, 0.064), float2(0.896, 0.412), float2(-0.322, -0.933), float2(-0.792, -0.598)
            };

            //--- He stands on Z 0, so the way from a point to the light crosses his figure in one place: no shadow map, and no edge to its grain.
            float Shadow(float3 p)
            {
                float t = p.z / -_ToLight.z;

                if (_Cast.w <= 0.0 || t <= 0.0 || dot(_Normal.xyz, _ToLight.xyz) <= 0.0)
                {
                    return 0.0;
                }

                float2 uv = (p.xy + (_ToLight.xy * t) - _Cast.xy) / _Cast.z;

                if (any(uv < -0.1) || any(uv > 1.1))
                {
                    return 0.0;
                }

                //--- Firm at his feet, softer the further it falls.
                float soft = (0.6 + (t * 0.016)) / _Cast.z;
                float sum = _CastTex.SampleLevel(stage_linear_clamp_sampler, uv, 0).a;

                for (int i = 0; i < 12; i++)
                {
                    sum += _CastTex.SampleLevel(stage_linear_clamp_sampler, uv + (Taps[i] * soft), 0).a;
                }

                return (sum / 13.0) * _Cast.w;
            }

            float4 frag(Pixel i) : SV_Target
            {
                float2 uv = i.uv;
                bool inside = true;

                if (_Picture.z > 0.5)
                {
                    float f = i.at.z / (_Distance - i.at.z);
                    float2 rest = float2(i.at.x + (f * (i.at.x - _Rest.x)), i.at.y + (f * (i.at.y - _Lens.w)));
                    uv = (rest - _Rest.yz) / _Picture.xy;
                    inside = all(uv > 0.0) && all(uv < 1.0);
                }

                float4 c = _MainTex.Sample(stage_trilinear_clamp_aniso8_sampler, uv);
                c.rgb *= _Straight > 0.5 ? c.a : 1.0;
                c *= i.color * _Ink * (inside ? 1.0 : 0.0);
                float facing = saturate(dot(_Normal.xyz, _ToLight.xyz) / 0.54);
                c.rgb *= lerp(_ToLight.w, 1.0, facing);
                c.rgb *= lerp(float3(1.0, 1.0, 1.0), _ShadeInk.rgb, Shadow(i.at));
                return c;
            }
            ENDHLSL
        }
    }
}
