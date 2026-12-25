// The back buffer to the window: flipped once (its memory row 0 is the top), and raw values decoded so an sRGB window shows them as XNA did.
Shader "Patria/Present"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
    }
    SubShader
    {
        Tags { "Queue" = "Overlay" }
        Pass
        {
            Blend Off
            ZWrite Off
            ZTest Always
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            sampler2D _MainTex;

            struct v2f
            {
                float4 position : SV_POSITION;
                float2 uv : TEXCOORD0;
            };

            v2f vert(appdata_img v)
            {
                v2f o;
                o.position = UnityObjectToClipPos(v.vertex);
                o.uv = float2(v.texcoord.x, 1.0 - v.texcoord.y);
                return o;
            }

            //--- The exact sRGB curve, not the 2.2 approximation, so the window's encoding gives back the very bytes.
            float3 ToLinear(float3 c)
            {
                return c <= 0.04045 ? c / 12.92 : pow((c + 0.055) / 1.055, 2.4);
            }

            float4 frag(v2f i) : SV_Target
            {
                float4 c = tex2D(_MainTex, i.uv);
            #ifndef UNITY_COLORSPACE_GAMMA
                c.rgb = ToLinear(c.rgb);
            #endif
                return float4(c.rgb, 1.0);
            }
            ENDHLSL
        }
    }
}
