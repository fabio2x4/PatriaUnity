// The shadows of the people and the pigeons on the square's ground (Square3D.DrawCrowd), over the world as it is seen; Stage.shader reads them.
// Each quad is a figure's square of the world thrown along the light onto the ground: a point of it looks back up the light to the plane the
// figure stands on, and from there through the square's lens to where the figure was drawn. The darkest is kept, never the sum.
Shader "Patria/Crowd"
{
    Properties
    {
        _MainTex ("Figures", 2D) = "black" {}
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" }
        Pass
        {
            Blend One One
            BlendOp Max
            ZWrite Off
            ZTest Always
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #include "Xna.hlsl"

            Texture2D _MainTex;
            SamplerState crowd_linear_clamp_sampler;

            float4 _Lens;       // as Stage.shader's
            float _Distance;
            float4 _ToLight;

            struct Corner
            {
                float3 position : POSITION;
                float4 color : COLOR;
                float4 plane : TEXCOORD0;   // the figure's square of the world as seen: corner, side; w the depth it stands at
                float4 cell : TEXCOORD1;    // its cell of the figures: corner, size
            };

            struct Pixel
            {
                float4 position : SV_POSITION;
                float4 color : COLOR;
                float3 at : TEXCOORD0;
                nointerpolation float4 plane : TEXCOORD1;
                nointerpolation float4 cell : TEXCOORD2;
            };

            float2 Seen(float3 p)
            {
                float f = p.z / (_Distance - p.z);
                return float2(p.x + (f * (_Lens.z + (_Lens.y * (p.x - _Lens.x)))), p.y + (f * (p.y - _Lens.w)));
            }

            Pixel vert(Corner v)
            {
                Pixel o;
                o.position = XnaPosition(float3(Seen(v.position), 0.0)) * ((_Distance - v.position.z) / _Distance);
                o.color = v.color;
                o.at = v.position;
                o.plane = v.plane;
                o.cell = v.cell;
                return o;
            }

            static const float2 Taps[12] =
            {
                float2(-0.326, -0.406), float2(-0.840, -0.074), float2(-0.696, 0.457), float2(-0.203, 0.621), float2(0.962, -0.195), float2(0.473, -0.480),
                float2(0.519, 0.767), float2(0.185, -0.893), float2(0.507, 0.064), float2(0.896, 0.412), float2(-0.322, -0.933), float2(-0.792, -0.598)
            };

            float Figure(float2 uv, float4 cell)
            {
                return all(uv > 0.0) && all(uv < 1.0) ? _MainTex.SampleLevel(crowd_linear_clamp_sampler, cell.xy + (uv * cell.zw), 0).a : 0.0;
            }

            float4 frag(Pixel i) : SV_Target
            {
                float t = max(0.0, (i.plane.w - i.at.z) / _ToLight.z);
                float2 uv = (Seen(float3(i.at.xy + (_ToLight.xy * t), i.plane.w)) - i.plane.xy) / i.plane.z;

                //--- As his: firm at the feet, softer the further it falls; smaller with the distance, as the figure is.
                float soft = (0.6 + (t * 0.016)) * (_Distance / (_Distance - i.plane.w)) / i.plane.z;
                float sum = Figure(uv, i.cell);

                for (int k = 0; k < 12; k++)
                {
                    sum += Figure(uv + (Taps[k] * soft), i.cell);
                }

                return (sum / 13.0) * i.color.a;
            }
            ENDHLSL
        }
    }
}
