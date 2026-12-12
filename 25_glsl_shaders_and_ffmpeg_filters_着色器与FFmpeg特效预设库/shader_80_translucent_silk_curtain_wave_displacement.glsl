#version 300 es
precision highp float;

// ============================================================================
// SHADER_80: Translucent Silk Curtain Wave Displacement (半透明真丝帷幔波纹折射)
// Algorithm: Physically inspired flowing sheer-silk curtain optical layer:
//            1) Multi-harmonic travelling wind cloth height field `H(uv, t)`
//               with smooth vertical gravity drape attenuation;
//            2) Analytic surface normal derived from partial derivatives
//               `(dH/dx, dH/dy)` driving refractive UV displacement + subtle
//               soft woven-silk blur across deeper folds;
//            3) Anisotropic vertical warp-thread specular sheen + warm backlit
//               subsurface translucency scattered along grazing silk ridges.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_wave_amp       - Cloth refractive displacement strength, 0.0..0.06 (默认 0.018)
//   u_wind_speed     - Flowing breeze propagation speed, 0.1..4.0 (默认 1.15)
//   u_silk_sheen     - Anisotropic silk highlight sheen, 0.0..0.8 (默认 0.28)
//   u_veiling_mist   - Translucent fabric mist diffusion, 0.0..0.6 (默认 0.20)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_wave_amp;
uniform float u_wind_speed;
uniform float u_silk_sheen;
uniform float u_veiling_mist;

in vec2 v_uv;
out vec4 fragColor;

// Multi-harmonic draped silk height field (anchored softer at top rod, fuller toward hem)
float silkHeight(vec2 uv, float t) {
    float drape = 0.45 + 0.55 * smoothstep(0.0, 1.0, uv.y);
    float w1 = sin(uv.x * 11.5 - t * 1.45 + uv.y * 2.4) * 0.52;
    float w2 = sin(uv.x * 19.0 + t * 0.92 - uv.y * 4.8) * 0.28;
    float w3 = cos(uv.x * 6.2  - t * 0.65 + sin(uv.y * 3.1 + t * 0.4) * 1.2) * 0.35;
    float ripple = sin((uv.x * 34.0 + uv.y * 14.0) - t * 2.6) * 0.08;
    return (w1 + w2 + w3 + ripple) * drape;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float waveAmp  = clamp(u_wave_amp     >= 0.0 ? u_wave_amp     : 0.018, 0.0, 0.08);
    float windSpd  = clamp(u_wind_speed   > 0.0  ? u_wind_speed   : 1.15,  0.05, 5.0);
    float sheenAmt = clamp(u_silk_sheen   >= 0.0 ? u_silk_sheen   : 0.28,  0.0, 0.9);
    float mistAmt  = clamp(u_veiling_mist >= 0.0 ? u_veiling_mist : 0.20,  0.0, 0.7);

    float t = u_time * windSpd;
    float eps = 0.0035;

    // Finite-difference cloth surface gradient for refraction and anisotropic lighting
    float hC = silkHeight(v_uv, t);
    float hX = silkHeight(v_uv + vec2(eps, 0.0), t);
    float hY = silkHeight(v_uv + vec2(0.0, eps), t);
    vec2 grad = vec2(hX - hC, hY - hC) / eps;

    // Construct normalized cloth normal (Z pointing toward viewer)
    vec3 normal = normalize(vec3(-grad.x * 0.14, -grad.y * 0.10, 1.0));

    // Refracted UV sampling through translucent folded silk
    vec2 dispUv = clamp(v_uv + normal.xy * waveAmp, texel, 1.0 - texel);
    vec3 sharpBehind = texture(u_tex, dispUv).rgb;

    // Subtle fabric-thickness diffusion (5-tap woven scatter blur increases in deeper folds)
    float foldThickness = clamp(0.45 + 0.55 * (1.0 - normal.z) * 4.5, 0.25, 1.0);
    vec2 blurOff = texel * (2.2 + 4.8 * foldThickness);
    vec3 blurredBehind = (
        sharpBehind * 0.36 +
        texture(u_tex, clamp(dispUv + vec2( blurOff.x, 0.0), texel, 1.0 - texel)).rgb * 0.16 +
        texture(u_tex, clamp(dispUv + vec2(-blurOff.x, 0.0), texel, 1.0 - texel)).rgb * 0.16 +
        texture(u_tex, clamp(dispUv + vec2(0.0,  blurOff.y), texel, 1.0 - texel)).rgb * 0.16 +
        texture(u_tex, clamp(dispUv + vec2(0.0, -blurOff.y), texel, 1.0 - texel)).rgb * 0.16
    );
    vec3 transmitted = mix(sharpBehind, blurredBehind, 0.35 + mistAmt * 0.85);

    // Subtle fine woven warp/weft micro-luster grid
    float warp = 0.5 + 0.5 * sin(v_uv.x * res.x * 0.85 + hC * 4.0);
    float weft = 0.5 + 0.5 * sin(v_uv.y * res.y * 0.85 - hC * 2.5);
    float weaveLuster = 0.94 + 0.06 * mix(warp, weft, 0.4);

    // Anisotropic silk ridge specular highlight + gentle fold self-shading
    vec3 lightDir = normalize(vec3(0.45, 0.35, 0.82));
    vec3 viewDir  = vec3(0.0, 0.0, 1.0);
    vec3 halfVec  = normalize(lightDir + viewDir);
    float ndh = max(dot(normal, halfVec), 0.0);
    float specSilk = pow(ndh, 14.0) * sheenAmt * weaveLuster;

    // Grazing Fresnel rim illumination + soft fold ambient shadow
    float fresnel = pow(1.0 - max(normal.z, 0.0), 2.4);
    float foldShade = mix(0.86, 1.04, 0.5 + 0.5 * clamp(hC * 0.85, -1.0, 1.0));

    vec3 silkColor = vec3(0.98, 0.96, 0.93);
    vec3 veiling = mix(transmitted * foldShade, silkColor, mistAmt * (0.28 + 0.52 * fresnel));
    vec3 outRgb = veiling + silkColor * (specSilk + fresnel * sheenAmt * 0.55);

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), texture(u_tex, v_uv).a);
}
