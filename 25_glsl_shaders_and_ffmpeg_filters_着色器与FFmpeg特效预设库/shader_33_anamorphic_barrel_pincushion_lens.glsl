#version 300 es
precision highp float;

// ============================================================================
// SHADER_33: Anamorphic Barrel & Pincushion Lens Distortion (变形镜头桶形/枕形畸变)
// Algorithm: Brown-Conrady radial optical polynomial (k1*r^2 + k2*r^4) combined
//            with anamorphic horizontal squeeze anisotropy, corner chromatic
//            dispersion, and clean edge border feathering.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_k1         - Primary radial coefficient (-0.6 pincushion .. +0.6 barrel, 默认 0.28)
//   u_k2         - Secondary quartic radial coefficient (-0.3..0.3, 默认 0.08)
//   u_squeeze    - Anamorphic horizontal stretch factor (0.7..1.5, 默认 1.18)
//   u_ca_amount  - Lateral chromatic fringe at edges (0.0..0.04, 默认 0.012)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_k1;
uniform float u_k2;
uniform float u_squeeze;
uniform float u_ca_amount;

in vec2 v_uv;
out vec4 fragColor;

vec2 brownConradyWarp(vec2 uv, float k1, float k2, float squeeze, float aspect) {
    vec2 p = uv * 2.0 - 1.0;
    p.x *= aspect;
    vec2 anam = vec2(p.x / squeeze, p.y);
    float r2 = dot(anam, anam);
    float r4 = r2 * r2;
    float radialFactor = 1.0 + k1 * r2 + k2 * r4;
    vec2 warped = p * radialFactor;
    warped.x /= aspect;
    return warped * 0.5 + 0.5;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;

    float k1 = (abs(u_k1) > 1e-4) ? clamp(u_k1, -0.65, 0.65) : 0.28;
    float k2 = (abs(u_k2) > 1e-4) ? clamp(u_k2, -0.35, 0.35) : 0.08;
    float squeeze = clamp(u_squeeze > 0.0 ? u_squeeze : 1.18, 0.65, 1.6);
    float ca = clamp(u_ca_amount >= 0.0 ? u_ca_amount : 0.012, 0.0, 0.05);

    // Subtle zoom compensation to keep edges framed when barrel-distorted
    float zoomComp = 1.0 / max(1.0 + max(k1, 0.0) * 0.32 + max(k2, 0.0) * 0.12, 0.65);
    vec2 baseUv = (v_uv - 0.5) * zoomComp + 0.5;

    // Slight breath modulation when u_time advances
    float breath = 1.0 + 0.015 * sin(u_time * 0.7);
    vec2 uvR = brownConradyWarp(baseUv, (k1 + ca) * breath, k2, squeeze, aspect);
    vec2 uvG = brownConradyWarp(baseUv,  k1       * breath, k2, squeeze, aspect);
    vec2 uvB = brownConradyWarp(baseUv, (k1 - ca) * breath, k2, squeeze, aspect);

    // Soft anti-aliased edge boundary mask for out-of-frame pixels
    vec2 borderDist = min(uvG, 1.0 - uvG);
    float edgePx = min(borderDist.x * res.x, borderDist.y * res.y);
    float insideMask = smoothstep(-0.75, 1.25, edgePx);

    float r = texture(u_tex, clamp(uvR, 0.0, 1.0)).r;
    vec4  gSample = texture(u_tex, clamp(uvG, 0.0, 1.0));
    float b = texture(u_tex, clamp(uvB, 0.0, 1.0)).b;

    vec3 col = vec3(r, gSample.g, b) * insideMask;
    fragColor = vec4(col, gSample.a);
}
