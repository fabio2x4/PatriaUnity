// GraphicsDevice.Clear's colour as XNA's raw value: a full-target triangle, no blending.
Shader "Patria/Clear"
{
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

            float4 _ClearColor;

            float4 vert(uint id : SV_VertexID) : SV_POSITION
            {
                float2 p = float2((id << 1) & 2, id & 2);
                return float4((p * 2.0) - 1.0, 0.5, 1.0);
            }

            float4 frag() : SV_Target
            {
                return _ClearColor;
            }
            ENDHLSL
        }
    }
}
