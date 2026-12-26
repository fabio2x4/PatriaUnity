// A surface of the nave in 3D (Nave3D.cs): the walls, the ceiling, the columns. Drawn by daylight; what light there is comes in the corners'
// colour (half of it, so it can go over 1), and is multiplied in: the ink stays black. Points in game space, through the nave's own lens.
Shader "Patria/Nave"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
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
            //--- What stands out in the room, where the moon can come straight down on it (Nave3D.DrawFallen).
            #pragma multi_compile_local _ NAVE_MOON
            #pragma multi_compile_local_fragment _ NAVE_LOFT
            #include "Xna.hlsl"
            #include "Moon.hlsl"

            sampler2D _MainTex;

            struct Pixel
            {
                float4 position : SV_POSITION;
                float4 color : COLOR;
                float2 uv : TEXCOORD0;
#if defined(NAVE_MOON)
                float3 at : TEXCOORD1;
#endif
            };

            Pixel vert(XnaVertex v)
            {
                Pixel o;
                //--- Times its distance, so the picture on a face going away is laid in true perspective.
                o.position = XnaPosition(float3(NaveSeen(v.position), 0.0)) * ((_NaveLens.w - v.position.z) / _NaveLens.w);
                o.color = v.color;
                o.uv = v.uv;
#if defined(NAVE_MOON)
                o.at = v.position;
#endif
                return o;
            }

            float4 frag(Pixel i) : SV_Target
            {
                float4 c = tex2D(_MainTex, i.uv);
                float a = c.a * i.color.a;
                float3 paper = c.rgb * i.color.rgb * (2.0 * a);
#if defined(NAVE_MOON)
                paper += Moonlit(c.rgb * a, Moon(i.at));
#endif
                return float4(paper, a);
            }
            ENDHLSL
        }
    }
}
