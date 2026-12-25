// A face of a 3D building with its elevation on it (straight alpha, as the PNG is): premultiplied out, depth written where the drawing is.
Shader "Patria/Face"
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
            ZWrite On
            ZTest LEqual
            Cull Off
            HLSLPROGRAM
            #pragma vertex XnaSpriteVertex
            #pragma fragment frag
            #include "Xna.hlsl"

            Texture2D _MainTex;

            float4 frag(XnaPixel i) : SV_Target
            {
                float4 c = XNA_SAMPLE(_MainTex, i.uv);
                clip(c.a - 0.02);
                return float4(c.rgb * c.a, c.a);
            }
            ENDHLSL
        }
    }
}
