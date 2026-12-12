#version 300 es
precision highp float;

// ============================================================================
// SHADER_77: 3-Strip Technicolor Matrix Emulsion (三剥离特艺彩色胶片矩阵)
// Algorithm: Recreates classic 1930s-1950s Process 4 imbibition dye-transfer:
//            1) Beam-splitter RGB negative separation into Cyan/Magenta/Yellow
//               printing matrices with authentic silver-density key boost;
//            2) Subtractive dye absorption cross-talk pushing skies/foliage
//               into lush emerald-cyan and reds/ambers into velvety scarlet;
//            3) Hurter-Driffield filmic toe/shoulder density curve plus gentle
//               nitrate print warm highlight roll-off and fine dye-cloud micro-grain.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_dye_density    - Subtractive dye saturation density, 0.0..1.5 (默认 0.85)
//   u_key_contrast   - Silver key-print density contrast, 0.0..1.0 (默认 0.45)
//   u_warm_stock     - Archival warm print base tint, 0.0..1.0 (默认 0.35)
//   u_mix            - Dry/wet blend ratio, 0.0..1.0 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_dye_density;
uniform float u_key_contrast;
uniform float u_warm_stock;
uniform float u_mix;

in vec2 v_uv;
out vec4 fragColor;

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

// Smooth Hurter-Driffield filmic S-curve preserving shadow floor & highlight roll
vec3 hdCurve(vec3 x, float strength) {
    vec3 s = x * x * (3.0 - 2.0 * x);
    vec3 toeLift = mix(vec3(0.014, 0.012, 0.016), vec3(0.985, 0.975, 0.945), s);
    return mix(x, toeLift, strength);
}

void main() {
    vec4 src = texture(u_tex, v_uv);
    vec3 rgb = src.rgb;

    float dyeDensity = clamp(u_dye_density > 0.0 ? u_dye_density : 0.85, 0.0, 1.5);
    float keyCont    = clamp(u_key_contrast >= 0.0 ? u_key_contrast : 0.45, 0.0, 1.0);
    float warmStock  = clamp(u_warm_stock >= 0.0 ? u_warm_stock : 0.35, 0.0, 1.0);
    float wetMix     = clamp(u_mix > 0.0 ? u_mix : 1.0, 0.0, 1.0);

    // Work in approximate linear light for physically consistent subtractive absorption
    vec3 lin = pow(max(rgb, vec3(0.0)), vec3(2.2));

    // Classic 3-strip beam-splitter optical density records
    // Red record -> Cyan dye; Green record -> Magenta dye; Blue record -> Yellow dye
    float recR = lin.r;
    float recG = lin.g;
    float recB = lin.b;

    // Cross-record mattes give Technicolor its iconic crimson reds and deep emerald-teals
    float cyanDye    = clamp(1.0 - (recR * 1.06 - recG * 0.04 - recB * 0.02), 0.0, 1.0);
    float magentaDye = clamp(1.0 - (recG * 1.05 - recR * 0.08 + recB * 0.03), 0.0, 1.0);
    float yellowDye  = clamp(1.0 - (recB * 0.92 + recG * 0.14 - recR * 0.06), 0.0, 1.0);

    // Subtractive imbibition transmittance matrix (non-ideal organic dye side-absorptions)
    vec3 cyanTrans    = vec3(1.0 - 0.94 * cyanDye,    1.0 - 0.18 * cyanDye,    1.0 - 0.08 * cyanDye);
    vec3 magentaTrans = vec3(1.0 - 0.12 * magentaDye, 1.0 - 0.88 * magentaDye, 1.0 - 0.24 * magentaDye);
    vec3 yellowTrans  = vec3(1.0 - 0.04 * yellowDye,  1.0 - 0.09 * yellowDye,  1.0 - 0.90 * yellowDye);

    vec3 techLin = cyanTrans * magentaTrans * yellowTrans;

    // Optional silver B&W key-image print reinforces shadow richness & micro-definition
    float keyLuma = dot(lin, vec3(0.28, 0.59, 0.13));
    float keyPlate = mix(1.0, smoothstep(0.0, 0.92, pow(keyLuma, 0.82)) * 0.35 + 0.72, keyCont);
    techLin *= keyPlate;

    // Blend linear input with 3-strip dye-transfer reconstruction
    vec3 blendedLin = mix(lin, techLin, clamp(dyeDensity * 0.78, 0.0, 1.0));

    // Re-encode to display gamma and apply Hurter-Driffield print curve
    vec3 graded = pow(max(blendedLin, vec3(0.0)), vec3(1.0 / 2.2));
    graded = hdCurve(graded, 0.38 + 0.24 * keyCont);

    // Subtle ivory-nitrate print stock base warmth in highlights
    float hiMask = smoothstep(0.45, 0.98, dot(graded, vec3(0.2126, 0.7152, 0.0722)));
    vec3 stockTint = mix(vec3(1.0), vec3(1.03, 1.00, 0.94), warmStock * hiMask);
    graded *= stockTint;

    // Fine organic dye-cloud grain (zero harsh digital speckle)
    vec2 grainCoord = floor(v_uv * max(u_resolution, vec2(1.0)) * 0.75) + fract(u_time * 24.0) * 17.0;
    float gNoise = (hash21(grainCoord) - 0.5) * 0.022;
    graded += gNoise * (0.4 + 0.6 * (1.0 - hiMask));

    vec3 outRgb = mix(rgb, clamp(graded, 0.0, 1.0), wetMix);
    fragColor = vec4(outRgb, src.a);
}
