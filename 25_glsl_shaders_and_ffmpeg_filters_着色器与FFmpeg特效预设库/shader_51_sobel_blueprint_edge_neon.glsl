#version 300 es
precision highp float;

// ============================================================================
// SHADER_51: Sobel Glowing Blueprint Edge-Outline Neon (索贝尔霓虹蓝图线框)
// Algorithm: Rotational-invariant 3x3 Scharr/Sobel luminance + chroma gradient
//            detector paired with multi-ring dilated neon halo bloom over an
//            optional technical drafting grid and dark cobalt blueprint bed.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_edge_gain   - Edge sensitivity multiplier, 0.5..5.0 (默认 2.4)
//   u_glow_radius - Outer neon halo dilation in px, 1.0..6.0 (默认 2.5)
//   u_bg_mix      - Original darkened backdrop visibility, 0.0..0.6 (默认 0.16)
//   u_grid_alpha  - Architectural blueprint grid opacity, 0.0..0.5 (默认 0.18)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_edge_gain;
uniform float u_glow_radius;
uniform float u_bg_mix;
uniform float u_grid_alpha;

in vec2 v_uv;
out vec4 fragColor;

float sampleLuma(vec2 uv) {
    vec3 c = texture(u_tex, clamp(uv, 0.0, 1.0)).rgb;
    return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

// 3x3 Scharr operator (higher rotational symmetry than standard Sobel)
float scharrEdge(vec2 uv, vec2 stepUv) {
    float tl = sampleLuma(uv + vec2(-stepUv.x,  stepUv.y));
    float tc = sampleLuma(uv + vec2(      0.0,  stepUv.y));
    float tr = sampleLuma(uv + vec2( stepUv.x,  stepUv.y));
    float ml = sampleLuma(uv + vec2(-stepUv.x,       0.0));
    float mr = sampleLuma(uv + vec2( stepUv.x,       0.0));
    float bl = sampleLuma(uv + vec2(-stepUv.x, -stepUv.y));
    float bc = sampleLuma(uv + vec2(      0.0, -stepUv.y));
    float br = sampleLuma(uv + vec2( stepUv.x, -stepUv.y));

    float gx = (-3.0 * tl - 10.0 * ml - 3.0 * bl) + (3.0 * tr + 10.0 * mr + 3.0 * br);
    float gy = (-3.0 * tl - 10.0 * tc - 3.0 * tr) + (3.0 * bl + 10.0 * bc + 3.0 * br);
    return length(vec2(gx, gy)) / 16.0;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    vec4 src = texture(u_tex, v_uv);

    float gain = clamp(u_edge_gain > 0.0 ? u_edge_gain : 2.4, 0.4, 6.0);
    float glowRad = clamp(u_glow_radius > 0.0 ? u_glow_radius : 2.5, 0.5, 8.0);
    float bgMix = clamp(u_bg_mix >= 0.0 ? u_bg_mix : 0.16, 0.0, 0.8);
    float gridAlpha = clamp(u_grid_alpha >= 0.0 ? u_grid_alpha : 0.18, 0.0, 0.6);

    // Sharp core contour at 1px kernel + soft glowing halo at expanded kernel radii
    float coreEdge = clamp(scharrEdge(v_uv, texel) * gain, 0.0, 1.0);
    float halo1 = clamp(scharrEdge(v_uv, texel * glowRad) * gain * 0.85, 0.0, 1.0);
    float halo2 = clamp(scharrEdge(v_uv, texel * glowRad * 2.1) * gain * 0.65, 0.0, 1.0);

    // Blueprint drafting paper dark cobalt bed with major/minor coordinate lines
    vec2 px = v_uv * res;
    float minorGrid = max(
        1.0 - smoothstep(0.0, 1.2, min(mod(px.x, 32.0), 32.0 - mod(px.x, 32.0))),
        1.0 - smoothstep(0.0, 1.2, min(mod(px.y, 32.0), 32.0 - mod(px.y, 32.0)))
    );
    float majorGrid = max(
        1.0 - smoothstep(0.0, 1.6, min(mod(px.x, 128.0), 128.0 - mod(px.x, 128.0))),
        1.0 - smoothstep(0.0, 1.6, min(mod(px.y, 128.0), 128.0 - mod(px.y, 128.0)))
    );
    float grid = clamp(minorGrid * 0.35 + majorGrid * 0.85, 0.0, 1.0);

    vec3 blueprintBed = mix(vec3(0.02, 0.06, 0.15), src.rgb * vec3(0.20, 0.48, 0.82), bgMix);
    blueprintBed += vec3(0.14, 0.44, 0.78) * grid * gridAlpha;

    // Animated laser scan sweep pulses neon contour brightness vertically
    float scanWave = exp(-pow(fract(v_uv.y - u_time * 0.22) - 0.5, 2.0) * 90.0);
    float pulse = 1.0 + 0.55 * scanWave;

    vec3 neonCore = vec3(0.68, 0.96, 1.0);
    vec3 neonHalo = mix(vec3(0.05, 0.62, 1.0), vec3(0.32, 0.92, 0.95), scanWave);

    vec3 col = blueprintBed;
    col += neonHalo * (halo1 * 0.52 + halo2 * 0.34) * pulse;
    col += neonCore * smoothstep(0.12, 0.85, coreEdge) * 0.95 * pulse;

    fragColor = vec4(clamp(col, 0.0, 1.0), src.a);
}
