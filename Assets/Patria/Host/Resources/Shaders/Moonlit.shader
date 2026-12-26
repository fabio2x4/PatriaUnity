// What stands on his line in the nave, him too, where the moon falls on it (Nave3D.DrawLit): the sprite as the game draws it, its paper lit.
Shader "Patria/Moonlit"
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
            #pragma multi_compile_local_fragment _ NAVE_LOFT
            #include "Xna.hlsl"
            #include "Moon.hlsl"

            Texture2D _MainTex;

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

            float4 frag(Pixel i) : SV_Target
            {
                float4 c = XNA_SAMPLE(_MainTex, i.uv) * i.color;
                c.rgb += Moonlit(c.rgb, Moon(float3(i.at, 0.0)));
                return c;
            }
            ENDHLSL
        }
    }
}
