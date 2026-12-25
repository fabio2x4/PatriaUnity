// SpriteBatch's own effect (MonoGame SpriteEffect.fx): the vertex through MatrixTransform, the texture times the vertex colour.
Shader "Patria/Sprite"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        [HideInInspector] _SrcBlend ("", Float) = 1
        [HideInInspector] _DstBlend ("", Float) = 10
        [HideInInspector] _SrcBlendA ("", Float) = 1
        [HideInInspector] _DstBlendA ("", Float) = 10
        [HideInInspector] _BlendOp ("", Float) = 0
        [HideInInspector] _BlendOpA ("", Float) = 0
        [HideInInspector] _ColorMask ("", Float) = 15
        [HideInInspector] _ZWrite ("", Float) = 0
        [HideInInspector] _ZTest ("", Float) = 8
        [HideInInspector] _Cull ("", Float) = 0
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" }
        Pass
        {
        Blend [_SrcBlend] [_DstBlend], [_SrcBlendA] [_DstBlendA]
        BlendOp [_BlendOp], [_BlendOpA]
        ColorMask [_ColorMask]
        ZWrite [_ZWrite]
        ZTest [_ZTest]
        Cull [_Cull]
            HLSLPROGRAM
            #pragma vertex XnaSpriteVertex
            #pragma fragment frag
            #pragma multi_compile_local _ PATRIA_POINT
            #pragma multi_compile_local _ PATRIA_WRAP
            #include "Xna.hlsl"

            Texture2D _MainTex;

            float4 frag(XnaPixel i) : SV_Target
            {
                return XNA_SAMPLE(_MainTex, i.uv) * i.color;
            }
            ENDHLSL
        }
    }
}
