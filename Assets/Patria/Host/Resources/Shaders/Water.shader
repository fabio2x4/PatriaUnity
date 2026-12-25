// Clear water over a copy of the world behind it.
// Ported from Legacy/PMGuanabo2x4/Content/Effects/Water.fx: the pixel stage as it is, drawn with SpriteBatch's vertices.
Shader "Patria/Water"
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
            #pragma fragment MainPS
            #pragma multi_compile_local _ PATRIA_POINT
            #pragma multi_compile_local _ PATRIA_WRAP
            #include "Xna.hlsl"
            SamplerState noise_linear_repeat_sampler;
            //--- The frame as it stood before the water, sampled where the water is drawn.
            Texture2D _MainTex;

            //--- Made in code: r and g two ripple fields, b foam cells, a caustics.
            Texture2D NoiseTexture;

            float2 ScreenSize;

            //--- World pixel of the screen's top left, so the ripples stay put on the world as the view moves.
            float2 Camera;

            //--- Frame pixels to a world pixel: 1, less while the camera is drawn back.
            float Zoom;
            float Time;

            float3 Shallow;
            float3 Deep;
            float3 FoamInk;

            //--- How deep it takes to stop seeing through, how tall the reflecting plane is, and how much it reflects.
            float SeeDepth;
            float Face;
            float Reflect;
            float FoamAmount;
            float Current;
            float Light;

            //--- 0 the murky body (mud), 1 seen through like a clear river: the bed true near the top, the water's colour taking it with depth.
            float Clarity;

            //--- How far its shoreline runs in, 1, or less for water nowhere deep enough to hold all of it.
            float ShoreScale;

            //--- The volume's world left and right, for the foam along its banks.
            float2 Banks;

            float4 MainPS(XnaPixel input) : SV_Target
            {
                float2 screen = input.uv * ScreenSize;

                //--- The column's own surface, carried in the vertex colour: 16 bits of screen y over 1024, then how stirred it is.
                float top = (round(input.color.r * 255.0) * 256.0) + round(input.color.g * 255.0) - 1024.0;
                float stirred = input.color.b;
                float depth = max(0.0, screen.y - top) / Zoom;
                float2 world = (screen / Zoom) + Camera;

                float2 r1 = NoiseTexture.Sample(noise_linear_repeat_sampler, (world * float2(1.0 / 230.0, 1.0 / 70.0)) + float2((Time * 0.025) - (Current * Time / 230.0), Time * 0.04)).rg;
                float2 r2 = NoiseTexture.Sample(noise_linear_repeat_sampler, (world * float2(1.0 / 120.0, 1.0 / 44.0)) + float2(-Time * 0.04, Time * 0.017)).gr;
                float2 n = (r1 + r2) - 1.0;

                //--- What is behind and under it, bent by the ripples more the deeper it is, never taken from above the surface.
                float bend = 1.5 + (min(depth, 140.0) * 0.045);
                float2 under = screen + (n * bend * Zoom);
                under.y = max(under.y, top + 1.0);
                float3 behind = XNA_SAMPLE(_MainTex, under / ScreenSize).rgb;

                //--- Light lost with depth: the colour of the water takes over the further down.
                float d = saturate(depth / SeeDepth);
                float3 filtered = behind * lerp(float3(1.0, 1.0, 1.0), Shallow * 1.9, 0.6);
                float3 murky = lerp(filtered, lerp(Shallow, Deep, d), saturate(0.22 + (d * 0.78)));

                //--- The body is never one flat field: the ripples shade it a little, and light comes down through it in slow rays.
                murky *= 1.0 + (n.y * 0.10 * (1.0 - d));
                float rays = NoiseTexture.Sample(noise_linear_repeat_sampler, float2((world.x / 260.0) + (world.y / 900.0) + (Time * 0.012), Time * 0.02)).r;
                murky += (0.25 + Light) * pow(rays, 4.0) * 0.30 * (1.0 - d) * saturate(depth / Face);

                //--- Clear: red lost first, so what is under it keeps its own colours near the top and goes Shallow's hue, then Deep, further down.
                float3 hue = max(Shallow / max(max(Shallow.r, Shallow.g), max(Shallow.b, 0.01)), 0.02);
                float k = depth / SeeDepth;
                float3 through = pow(hue, 0.35 + (k * 2.5)) * exp(-k * 1.7);
                float caustic = NoiseTexture.Sample(noise_linear_repeat_sampler, (world / 140.0) + float2(Time * 0.03, -Time * 0.02)).a;
                float wavy = NoiseTexture.Sample(noise_linear_repeat_sampler, (world * float2(1.0 / 90.0, 1.0 / 60.0)) + float2(-Time * 0.05, Time * 0.03)).a;
                float3 lit = behind * (1.0 + ((0.25 + Light) * pow(caustic * wavy, 3.0) * 0.8 * saturate(depth / 6.0)));
                float3 clear = (lit * through) + (lerp(Shallow * 0.5, Deep, saturate(k * 1.4)) * (1.0 - through));
                clear *= 1.0 + (n.y * 0.06);
                clear += (0.25 + Light) * pow(rays, 5.0) * 0.18 * exp(-k * 1.5) * saturate(depth / Face);

                float3 colour = lerp(murky, clear, Clarity);

                //--- The plane seen from a little above: the bank behind mirrored and squeezed into it, broken by the ripples.
                float onFace = 1.0 - smoothstep(Face * 0.6, Face, depth);
                float2 mirrored = float2(screen.x + (n.x * 4.0 * Zoom), top - 1.0 - (((depth * 2.4) - (n.y * (1.5 + (depth * 0.12)))) * Zoom));
                float3 reflected = XNA_SAMPLE(_MainTex, mirrored / ScreenSize).rgb;
                colour = lerp(colour, lerp(reflected * 0.9, Shallow, 0.2), Reflect * onFace * (0.5 + (0.5 * (1.0 - saturate(depth / Face)))) * (1.0 - (Clarity * 0.3)));

                //--- Streaks of light along the plane, and its near edge a shade darker so the face reads as a face.
                float sheen = NoiseTexture.Sample(noise_linear_repeat_sampler, (world * float2(1.0 / 300.0, 1.0 / 11.0)) + float2(Time * 0.05 - (Current * Time / 300.0), Time * 0.02)).g;
                colour += pow(saturate(sheen * 1.2), 10.0) * 0.35 * onFace;
                float glint = pow(saturate((n.x * 0.5) + 0.5), 12.0) * onFace;
                colour += glint * 0.45;
                float edge = (depth - Face) / 2.0;
                colour *= 1.0 - (0.22 * exp(-(edge * edge)));
                colour += 0.06 * exp(-((depth - Face - 3.0) * (depth - Face - 3.0)) / 3.0);

                //--- Light moving on the bed of shallow water, where the chapter has light (clear water lays it on what is under it, above).
                colour += (0.15 + Light) * pow(caustic, 4.0) * (1.0 - d) * 0.30 * saturate(depth / 8.0) * (1.0 - Clarity);

                //--- Foam: cells carried by the current, in lanes on the face, along the banks and where something stirred it; clear water keeps the banks and the stirred.
                float cells = NoiseTexture.Sample(noise_linear_repeat_sampler, (world * float2(1.0 / 170.0, 1.0 / 30.0)) + float2(-Current * Time / 170.0, Time * 0.012)).b;
                float bank = exp(-min(world.x - Banks.x, Banks.y - world.x) / 26.0) * exp(-depth / 60.0) * 1.2;
                float drift = NoiseTexture.Sample(noise_linear_repeat_sampler, (world * float2(1.0 / 520.0, 1.0 / 90.0)) + float2(-Current * Time / 520.0, Time * 0.006)).b;
                float lane = ((onFace * 0.5 * smoothstep(0.35, 0.75, drift)) + (exp(-depth / 4.0) * 0.45)) * (1.0 - (Clarity * 0.6));
                float want = saturate((lane + bank + (stirred * 2.0 * exp(-depth / 70.0))) * FoamAmount);
                float foam = saturate((cells - (1.0 - want)) / ((want * 0.8) + 0.08));
                colour = lerp(colour, FoamInk, foam * foam * 0.8);

                //--- Its shore (Fabio, 2026-12-23: the shallow end was one ruled line): where it stands thin over its bed it ends in lobes, by world place,
                //--- breathing a little; past them the ground is only wet. Thick is carried in the column's alpha, 0 to 64 pixels.
                float thick = input.color.a * 64.0;
                float lobes = NoiseTexture.Sample(noise_linear_repeat_sampler, (world * float2(1.0 / 310.0, 1.0 / 120.0)) + float2(0.0, Time * 0.004)).r;
                float crumbs = NoiseTexture.Sample(noise_linear_repeat_sampler, world * float2(1.0 / 74.0, 1.0 / 26.0)).g;
                float shoreLine = ((10.0 + (lobes * 26.0) + (crumbs * 9.0)) * ShoreScale) - (depth * 0.55);
                float over = thick - shoreLine;
                float cover = input.color.a > 0.995 ? 1.0 : saturate(over / 3.0);
                float edgeFoam = input.color.a > 0.995 ? 0.0 : exp(-(over - 2.0) * (over - 2.0) / 7.0) * saturate((crumbs * 2.2) - 0.5);
                colour = lerp(colour, FoamInk, edgeFoam * 0.55);

                //--- The crest: a bright line where the face meets the air, broken along its length, gone toward the shore, frothier where it was stirred.
                float broken = saturate((NoiseTexture.Sample(noise_linear_repeat_sampler, float2((world.x / 210.0) - (Time * 0.02), Time * 0.03)).r * 2.6) - 0.75);
                colour += exp(-depth / 1.2) * ((0.55 * broken * saturate((thick - 26.0) / 30.0)) + stirred);
                colour = lerp(colour, FoamInk, saturate(exp(-depth / 2.0) * stirred * 1.5));

                //--- Past the shoreline, the ground it was drawn over, darkened where it is wet.
                float3 dry = XNA_SAMPLE(_MainTex, input.uv).rgb;
                float wet = saturate((over + 13.0) / 13.0) * saturate(thick / 5.0) * saturate(depth / 9.0);
                colour = lerp(dry * (1.0 - (0.26 * wet)), colour, cover);

                return float4(saturate(colour), 1.0);
            }
            ENDHLSL
        }
    }
}
