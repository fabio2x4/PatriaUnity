// XNA's BasicEffect, lit per pixel as MonoGame's BasicEffect.fx and Lighting.fxh do: three directional lights, Blinn specular.
Shader "Patria/Basic"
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
        [HideInInspector] _ZWrite ("", Float) = 1
        [HideInInspector] _ZTest ("", Float) = 4
        [HideInInspector] _Cull ("", Float) = 2
    }
    SubShader
    {
        Tags { "Queue" = "Geometry" "RenderType" = "Opaque" }
        Pass
        {
            Blend [_SrcBlend] [_DstBlend], [_SrcBlendA] [_DstBlendA]
            BlendOp [_BlendOp], [_BlendOpA]
            ColorMask [_ColorMask]
            ZWrite [_ZWrite]
            ZTest [_ZTest]
            Cull [_Cull]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_local _ PATRIA_POINT
            #pragma multi_compile_local _ PATRIA_WRAP
            #include "Xna.hlsl"

            Texture2D _MainTex;
            float4x4 _XnaWorld;
            float4x4 _XnaWorldInverseTranspose;
            float4 _Diffuse;
            float4 _Emissive;
            float4 _Specular;
            float _SpecularPower;
            float _Lighting;
            float _Textured;
            float _VertexColour;
            float4 _EyePosition;
            float4 _Light0Direction, _Light0Diffuse, _Light0Specular;
            float4 _Light1Direction, _Light1Diffuse, _Light1Specular;
            float4 _Light2Direction, _Light2Diffuse, _Light2Specular;

            struct Vertex
            {
                float3 position : POSITION;
                float3 normal : NORMAL;
                float4 color : COLOR;
                float2 uv : TEXCOORD0;
            };

            struct Pixel
            {
                float4 position : SV_POSITION;
                float4 color : COLOR;
                float2 uv : TEXCOORD0;
                float3 world : TEXCOORD1;
                float3 normal : TEXCOORD2;
            };

            Pixel vert(Vertex v)
            {
                Pixel o;
                o.position = XnaPosition(v.position);
                o.color = v.color;
                o.uv = v.uv;
                o.world = mul(float4(v.position, 1.0), _XnaWorld).xyz;
                o.normal = mul(float4(v.normal, 0.0), _XnaWorldInverseTranspose).xyz;
                return o;
            }

            void AddLight(float3 direction, float3 diffuse, float3 specular, float3 eye, float3 normal, inout float3 sumDiffuse, inout float3 sumSpecular)
            {
                float dotL = dot(-direction, normal);
                float dotH = dot(normalize(eye - direction), normal);
                float zeroL = step(0.0, dotL);
                sumDiffuse += zeroL * dotL * diffuse;
                sumSpecular += pow(max(dotH, 0.000001) * zeroL, _SpecularPower) * specular;
            }

            float4 frag(Pixel i) : SV_Target
            {
                float4 colour = _Textured > 0.5 ? XNA_SAMPLE(_MainTex, i.uv) : float4(1.0, 1.0, 1.0, 1.0);

                if (_VertexColour > 0.5)
                {
                    colour *= i.color;
                }

                if (_Lighting < 0.5)
                {
                    return colour * _Diffuse;
                }

                float3 normal = normalize(i.normal);
                float3 eye = normalize(_EyePosition.xyz - i.world);
                float3 sumDiffuse = 0.0;
                float3 sumSpecular = 0.0;
                AddLight(_Light0Direction.xyz, _Light0Diffuse.rgb, _Light0Specular.rgb, eye, normal, sumDiffuse, sumSpecular);
                AddLight(_Light1Direction.xyz, _Light1Diffuse.rgb, _Light1Specular.rgb, eye, normal, sumDiffuse, sumSpecular);
                AddLight(_Light2Direction.xyz, _Light2Diffuse.rgb, _Light2Specular.rgb, eye, normal, sumDiffuse, sumSpecular);
                colour.a *= _Diffuse.a;
                colour.rgb *= (sumDiffuse * _Diffuse.rgb) + _Emissive.rgb;
                colour.rgb += sumSpecular * _Specular.rgb * colour.a;
                return colour;
            }
            ENDHLSL
        }
    }
}
