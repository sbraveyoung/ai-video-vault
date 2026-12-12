#version 300 es
precision highp float;

// ============================================================================
// SHADER_79: Moire-Free Stippled Engraving Etching Filter (无摩尔纹铜版点刻蚀刻)
// Algorithm: Authentic archival intaglio copperplate & stipple engraving:
//            1) Dual rotated sinusoidal burin line families (+38 deg & -52 deg)
//               whose line duty-cycle varies smoothly with local tone;
//            2) Interleaved gradient noise stochastic dot stippling in mid-light
//               tones so smooth gradients never band or produce moire;
//            3) Analytic `fwidth()` anti-aliasing + subtle Sobel structural contour
//               inking over warm rag-paper parchment and deep iron-gall ink.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_line_density   - Engraving burin line frequency, 40..220 (默认 115.0)
//   u_stipple_mix    - Stochastic dot stipple weight, 0.0..1.0 (默认 0.42)
//   u_edge_ink       - Sobel structural contour ink weight, 0.0..1.5 (默认 0.55)
//   u_color_tint     - Retain subtle hand-tinted original chroma, 0.0..1.0 (默认 0.22)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_line_density;
uniform float u_stipple_mix;
uniform float u_edge_ink;
uniform float u_color_tint;

in vec2 v_uv;
out vec4 fragColor;

float luma709(vec3 c) {
    return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

// Low-discrepancy interleaved gradient noise avoids periodic moire interference
float interleavedGradientNoise(vec2 px) {
    return fract(52.9829189 * fract(dot(px, vec2(0.06711056, 0.00583715))));
}

mat2 rot2(float a) {
    float c = cos(a), s = sin(a);
    return mat2(c, -s, s, c);
}

// Derivative-filtered anti-aliased engraving wave prevents aliasing at any resolution
float aaLineField(float coord, float threshold) {
    float wave = 0.5 + 0.5 * sin(coord);
    float fw = max(fwidth(coord) * 0.22, 0.06);
    // High frequency fade avoids moire if lines approach Nyquist limit
    float nyquistFade = 1.0 - smoothstep(1.8, 3.6, fwidth(coord));
    float stroke = smoothstep(threshold - fw, threshold + fw, wave);
    return mix(threshold, stroke, nyquistFade);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    vec2 px = v_uv * res;
    float aspect = res.x / res.y;

    float density    = clamp(u_line_density > 0.0 ? u_line_density : 115.0, 32.0, 260.0);
    float stippleMix = clamp(u_stipple_mix >= 0.0 ? u_stipple_mix : 0.42, 0.0, 1.0);
    float edgeInk    = clamp(u_edge_ink >= 0.0 ? u_edge_ink : 0.55, 0.0, 1.6);
    float colorTint  = clamp(u_color_tint >= 0.0 ? u_color_tint : 0.22, 0.0, 1.0);

    vec4 src = texture(u_tex, v_uv);
    float lum = luma709(src.rgb);
    // Gentle tonal S-curve for crisp engraving separation
    float tone = smoothstep(0.04, 0.96, pow(lum, 0.92));

    // Sobel edge detector for fine burin contour etching
    float tl = luma709(texture(u_tex, clamp(v_uv + vec2(-texel.x,  texel.y), texel, 1.0 - texel)).rgb);
    float tc = luma709(texture(u_tex, clamp(v_uv + vec2(     0.0,  texel.y), texel, 1.0 - texel)).rgb);
    float tr = luma709(texture(u_tex, clamp(v_uv + vec2( texel.x,  texel.y), texel, 1.0 - texel)).rgb);
    float ml = luma709(texture(u_tex, clamp(v_uv + vec2(-texel.x,      0.0), texel, 1.0 - texel)).rgb);
    float mr = luma709(texture(u_tex, clamp(v_uv + vec2( texel.x,      0.0), texel, 1.0 - texel)).rgb);
    float bl = luma709(texture(u_tex, clamp(v_uv + vec2(-texel.x, -texel.y), texel, 1.0 - texel)).rgb);
    float bc = luma709(texture(u_tex, clamp(v_uv + vec2(     0.0, -texel.y), texel, 1.0 - texel)).rgb);
    float br = luma709(texture(u_tex, clamp(v_uv + vec2( texel.x, -texel.y), texel, 1.0 - texel)).rgb);
    float gx = -tl - 2.0 * ml - bl + tr + 2.0 * mr + br;
    float gy = -tl - 2.0 * tc - tr + bl + 2.0 * bc + br;
    float edgeMag = clamp(length(vec2(gx, gy)) * 1.45, 0.0, 1.0);

    // Aspect-corrected plate space with subtle organic hand-carved wobble
    vec2 plateUv = vec2((v_uv.x - 0.5) * aspect, v_uv.y - 0.5);
    float wobble = 0.004 * sin(plateUv.y * 24.0 + u_time * 0.15) + 0.003 * cos(plateUv.x * 19.0);

    // Primary engraving hatch (+38 deg) & secondary deep-shadow cross-hatch (-52 deg)
    vec2 p1 = rot2(0.6632) * (plateUv + wobble);
    vec2 p2 = rot2(-0.9076) * (plateUv - wobble * 0.8);

    float hatch1 = aaLineField(p1.y * density * 6.2831853, clamp(1.05 - tone * 1.15, 0.06, 0.96));
    float hatch2 = aaLineField(p2.y * density * 0.82 * 6.2831853, clamp(0.72 - tone * 1.35, 0.04, 0.98));
    float linePlate = min(hatch1, mix(1.0, hatch2, smoothstep(0.58, 0.18, tone)));

    // Moire-free stochastic stipple dots in highlights & midtones
    float ign = interleavedGradientNoise(px * 0.65);
    float stipple = smoothstep(ign - 0.12, ign + 0.12, tone * 1.08);

    float plateTone = mix(linePlate, stipple, stippleMix * smoothstep(0.22, 0.88, tone));
    // Carve crisp contour lines into the plate
    plateTone *= (1.0 - edgeMag * edgeInk * 0.82);

    // Warm antique rag-paper texture & deep sepia-black iron-gall ink
    float paperFiber = (interleavedGradientNoise(px * 0.25) - 0.5) * 0.045;
    vec3 paperRgb = vec3(0.945, 0.912, 0.848) + paperFiber;
    vec3 inkRgb   = vec3(0.115, 0.098, 0.088);
    vec3 etched   = mix(inkRgb, paperRgb, clamp(plateTone, 0.0, 1.0));

    // Optional delicate hand-colored watercolor wash tint over the copperplate print
    vec3 wash = mix(vec3(lum), src.rgb, 0.85);
    vec3 finalRgb = mix(etched, etched * mix(vec3(1.0), wash * 1.12, 0.85), colorTint);

    fragColor = vec4(clamp(finalRgb, 0.0, 1.0), src.a);
}
