#version 300 es
precision highp float;

// ============================================================================
// SHADER_96: Parchment Ink-Bleed Edge Reveal (宣纸水墨晕染边缘显现遮罩)
// Algorithm: Capillary paper-fiber fluid reveal shader for calligraphy/era cuts:
//            1) Synthesizes multi-octave domain-warped FBM paper capillary field;
//            2) Expands a radial or directional ink-diffusion front driven by
//               `u_progress` (or automated `u_time` cycle) with organic frayed
//               wet-ink soaking fringes;
//            3) Darkens the active wet absorption rim before revealing warm aged
//               parchment paper or composited source imagery underneath.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_progress       - Reveal front progress, 0.0..1.0 (默认 auto from u_time)
//   u_bleed_scale    - Paper capillary noise frequency, 3.0..18.0 (默认 7.5)
//   u_edge_width     - Wet dark ink rim thickness, 0.01..0.18 (默认 0.065)
//   u_paper_warmth   - Unrevealed parchment tint warmth, 0.0..1.0 (默认 0.72)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_progress;
uniform float u_bleed_scale;
uniform float u_edge_width;
uniform float u_paper_warmth;

in vec2 v_uv;
out vec4 fragColor;

float hash21(vec2 p) {
    p = fract(p * vec2(127.1, 311.7));
    p += dot(p, p + 34.5);
    return fract(p.x * p.y);
}

float vnoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
        mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
        f.y
    );
}

float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    mat2 rot = mat2(0.8, 0.6, -0.6, 0.8);
    for (int i = 0; i < 5; i++) {
        v += a * vnoise(p);
        p = rot * p * 2.04 + vec2(11.3, 7.1);
        a *= 0.5;
    }
    return v;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec4 src = texture(u_tex, v_uv);

    float prog  = (u_progress > 0.0) ? clamp(u_progress, 0.0, 1.0) : (0.5 - 0.5 * cos(u_time * 0.75));
    float scale = clamp(u_bleed_scale > 0.0 ? u_bleed_scale : 7.5, 2.0, 22.0);
    float edgeW = clamp(u_edge_width > 0.0 ? u_edge_width : 0.065, 0.01, 0.22);
    float warm  = clamp(u_paper_warmth >= 0.0 ? u_paper_warmth : 0.72, 0.0, 1.0);

    vec2 p = (v_uv - 0.5) * vec2(aspect, 1.0);
    float radial = length(p) * 0.78;

    // Domain-warped fiber diffusion field simulating xuan-paper capillary wicking
    vec2 warp = vec2(fbm(v_uv * scale), fbm(v_uv * scale + vec2(5.2, 1.3)));
    float capillary = fbm(v_uv * scale * 1.45 + warp * 1.15);
    float fiberFine = fbm(v_uv * vec2(42.0, 28.0));

    float field = radial * 0.62 + capillary * 0.58;
    float front = prog * 1.35 - 0.08;
    float reveal = smoothstep(front + edgeW * 0.45, front - edgeW * 0.45, field);

    // Wet pine-soot ink soaking rim along the advancing edge
    float wetRim = exp(-pow((field - front) / max(edgeW * 0.6, 0.01), 2.0)) * smoothstep(0.0, 0.08, prog) * smoothstep(1.0, 0.92, prog);

    vec3 parchment = mix(vec3(0.92, 0.90, 0.86), vec3(0.89, 0.81, 0.66), warm) * (0.88 + 0.18 * fiberFine);
    vec3 inkCol = vec3(0.07, 0.07, 0.09);

    // Source slightly tinted with paper fiber texture as it emerges
    vec3 emerged = mix(src.rgb * (0.94 + 0.09 * fiberFine), src.rgb, reveal);
    vec3 outRgb = mix(parchment, emerged, reveal);
    outRgb = mix(outRgb, inkCol, clamp(wetRim * 0.78, 0.0, 0.85));

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
