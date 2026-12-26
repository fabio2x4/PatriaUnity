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
            #include "Xna.hlsl"
            #include "Moon.hlsl"

            sampler2D _MainTex;

            XnaPixel vert(XnaVertex v)
            {
                XnaPixel o;
                //--- Times its distance, so the picture on a face going away is laid in true perspective.
                o.position = XnaPosition(float3(NaveSeen(v.position), 0.0)) * ((_NaveLens.w - v.position.z) / _NaveLens.w);
                o.color = v.color;
                o.uv = v.uv;
                return o;
            }

            float4 frag(XnaPixel i) : SV_Target
            {
                float4 c = tex2D(_MainTex, i.uv);
                float a = c.a * i.color.a;
                return float4(c.rgb * i.color.rgb * (2.0 * a), a);
            }
            ENDHLSL
        }
    }
}
