#version 300 es
precision highp float;

// ============================================================================
// SHADER_66: Architectural Blueprint Cross-Hatch Shading (建筑蓝图排线素描)
// Algorithm: Technical architectural cyanotype blueprint & draftsman ink
//            cross-hatching renderer: computes isotropic Scharr structural
//            contours, maps 4 tonal strata onto rotating +/-45 deg & orthogonal
//            architectural pen-hatch rasters with subtle drafting grid rules,
//            and renders onto deep Prussian cyanotype paper with white chalk lines.
// Standard Uniforms:
//   u_tex          - Source RGBA video/image texture (输入纹理)
//   u_resolution   - Viewport resolution in pixels (画布分辨率)
//   u_time         - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_hatch_pitch  - Hatching line spacing in pixels, 4.0..18.0 (默认 8.0)
//   u_edge_gain    - Architectural contour edge sharpness, 0.5..4.0 (默认 2.2)
//   u_grid_opacity - Subtle drafting blueprint grid visibility, 0.0..0.5 (默认 0.16)
//   u_paper_mix    - Blend from original plate to full cyanotype, 0.0..1.0 (默认 0.92)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_hatch_pitch;
uniform float u_edge_gain;
uniform float u_grid_opacity;
uniform float u_paper_mix;

in vec2 v_uv;
out vec4 fragColor;

float sampleLuma(vec2 uv) {
    vec3 c = texture(u_tex, clamp(uv, 0.0, 1.0)).rgb;
    return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

// Anti-aliased procedural drafting pen stroke along rotated coordinate axis
float hatchStroke(vec2 px, float angleRad, float pitch, float widthPx) {
    float c = cos(angleRad);
    float s = sin(angleRad);
    float coord = px.x * c + px.y * s;
    float along = -px.x * s + px.y * c;
    // Slight organic hand-drafted wobble along stroke length
    float wobble = sin(along * 0.045) * 0.35;
    float dist = abs(fract((coord + wobble) / pitch) - 0.5) * pitch;
    return 1.0 - smoothstep(widthPx * 0.5 - 0.45, widthPx * 0.5 + 0.55, dist);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float pitch = clamp(u_hatch_pitch > 0.0 ? u_hatch_pitch : 8.0, 3.0, 22.0);
    float edgeGain = clamp(u_edge_gain > 0.0 ? u_edge_gain : 2.2, 0.3, 5.0);
    float gridOp = clamp(u_grid_opacity >= 0.0 ? u_grid_opacity : 0.16, 0.0, 0.65);
    float paperMix = clamp(u_paper_mix >= 0.0 ? u_paper_mix : 0.92, 0.0, 1.0);

    vec4 src = texture(u_tex, v_uv);

    // 3x3 Scharr operator for accurate rotational-invariant architectural edges
    float tl = sampleLuma(v_uv + vec2(-texel.x,  texel.y));
    float tc = sampleLuma(v_uv + vec2(     0.0,  texel.y));
    float tr = sampleLuma(v_uv + vec2( texel.x,  texel.y));
    float ml = sampleLuma(v_uv + vec2(-texel.x,      0.0));
    float mc = sampleLuma(v_uv);
    float mr = sampleLuma(v_uv + vec2( texel.x,      0.0));
    float bl = sampleLuma(v_uv + vec2(-texel.x, -texel.y));
    float bc = sampleLuma(v_uv + vec2(     0.0, -texel.y));
    float br = sampleLuma(v_uv + vec2( texel.x, -texel.y));

    float gx = (3.0 * tl + 10.0 * ml + 3.0 * bl) - (3.0 * tr + 10.0 * mr + 3.0 * br);
    float gy = (3.0 * tl + 10.0 * tc + 3.0 * tr) - (3.0 * bl + 10.0 * bc + 3.0 * br);
    float edge = clamp((length(vec2(gx, gy)) / 16.0) * edgeGain, 0.0, 1.0);
    edge = smoothstep(0.14, 0.68, edge);

    // 4-tier cross-hatching density controlled by inverted luminance (dark -> dense hatch)
    vec2 px = gl_FragCoord.xy;
    float h1 = hatchStroke(px,  0.785398, pitch, 1.15);        // +45 deg primary shade
    float h2 = hatchStroke(px, -0.785398, pitch, 1.10);        // -45 deg cross shade
    float h3 = hatchStroke(px,  0.000000, pitch * 0.85, 0.95); // Vertical shadow fill
    float h4 = hatchStroke(px,  1.570796, pitch * 0.72, 0.90); // Horizontal deep core

    float tone = mc;
    float hatchMask = 0.0;
    hatchMask = max(hatchMask, h1 * smoothstep(0.82, 0.62, tone) * 0.42);
    hatchMask = max(hatchMask, h2 * smoothstep(0.60, 0.40, tone) * 0.56);
    hatchMask = max(hatchMask, h3 * smoothstep(0.38, 0.22, tone) * 0.68);
    hatchMask = max(hatchMask, h4 * smoothstep(0.20, 0.08, tone) * 0.80);

    // Major (64px) & minor (16px) orthographic blueprint drafting grid
    vec2 majorCell = abs(fract(px / 64.0) - 0.5) * 64.0;
    vec2 minorCell = abs(fract(px / 16.0) - 0.5) * 16.0;
    float majorLine = 1.0 - smoothstep(0.4, 1.1, min(majorCell.x, majorCell.y));
    float minorLine = 1.0 - smoothstep(0.3, 0.9, min(minorCell.x, minorCell.y));
    float grid = clamp(majorLine * 0.85 + minorLine * 0.30, 0.0, 1.0) * gridOp;

    // Cyanotype Prussian-blue rag paper texture + subtle luminous white drafting ink
    float paperGrain = (hash21(floor(px * 0.5)) - 0.5) * 0.045;
    vec3 prussianDark = vec3(0.032, 0.115, 0.245);
    vec3 prussianMid  = vec3(0.075, 0.245, 0.465);
    vec3 cyanInk      = vec3(0.76, 0.92, 1.00);
    vec3 chalkWhite   = vec3(0.95, 0.98, 1.00);

    vec3 paperBase = mix(prussianDark, prussianMid, 0.35 + 0.65 * tone) + paperGrain;
    vec3 blueprint = mix(paperBase, cyanInk, clamp(grid + hatchMask * 0.52, 0.0, 0.85));
    blueprint = mix(blueprint, chalkWhite, edge);

    // Subtle scanner sweep highlight for live architectural presentation polish
    float scanLine = exp(-pow((v_uv.y - fract(u_time * 0.14)) * 24.0, 2.0)) * 0.09;
    blueprint += vec3(0.45, 0.85, 1.0) * scanLine;

    vec3 outRgb = mix(src.rgb, blueprint, paperMix);
    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
