#version 300 es
precision highp float;

// ============================================================================
// SHADER_89: Chromatic Barrel-Pincushion Macro Lens Optics (色散桶枕微距光学畸变)
// Algorithm: Physical Brown-Conrady macro-lens radial & chromatic optics:
//            1) Dual-order radial distortion polynomial `r' = r*(1 + k1*r^2 + k2*r^4)`
//               smoothly sweeping between wide-angle barrel (`k1 > 0`) and
//               tele-macro pincushion (`k1 < 0`) with auto edge-zoom safety;
//            2) Separate Abbe-number dispersion offsets for Red, Green, and Blue
//               wavelengths producing authentic lateral chromatic fringing;
//            3) Shallow macro field-curvature peripheral blur & clean optical
//               lens-barrel bezel clamp preventing edge texture smearing.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_k1             - Primary barrel(+)/pincushion(-) coeff, -0.45..0.55 (默认 0.22)
//   u_k2             - Secondary 4th-order optical coeff, -0.2..0.2 (默认 0.06)
//   u_dispersion     - Chromatic Abbe lateral dispersion, 0.0..0.12 (默认 0.036)
//   u_macro_blur     - Field-curvature corner falloff blur px, 0.0..10.0 (默认 4.2)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_k1;
uniform float u_k2;
uniform float u_dispersion;
uniform float u_macro_blur;

in vec2 v_uv;
out vec4 fragColor;

// Brown-Conrady optical ray mapping with auto-zoom scale compensation
vec2 brownConradyUv(vec2 uv, float aspect, float k1, float k2, float zoomComp) {
    vec2 p = (uv - 0.5) * vec2(aspect, 1.0) * zoomComp;
    float r2 = dot(p, p);
    float r4 = r2 * r2;
    float radialFactor = 1.0 + k1 * r2 + k2 * r4;
    vec2 distorted = p * radialFactor;
    return vec2(distorted.x / aspect, distorted.y) + 0.5;
}

// Smooth optical boundary mask (soft matte bezel outside [0, 1] instead of edge repeat)
float boundsMask(vec2 uv, vec2 texel) {
    vec2 edge = smoothstep(vec2(0.0), texel * 3.0, uv)
              * smoothstep(vec2(0.0), texel * 3.0, 1.0 - uv);
    return edge.x * edge.y;
}

// Soft 5-tap macro field-curvature blur per channel
float sampleChannelBlurred(vec2 uv, vec2 texel, float blurPx, int chan) {
    vec2 d = texel * blurPx;
    vec4 c0 = texture(u_tex, clamp(uv, texel, 1.0 - texel));
    vec4 c1 = texture(u_tex, clamp(uv + vec2( d.x,  d.y), texel, 1.0 - texel));
    vec4 c2 = texture(u_tex, clamp(uv + vec2(-d.x,  d.y), texel, 1.0 - texel));
    vec4 c3 = texture(u_tex, clamp(uv + vec2( d.x, -d.y), texel, 1.0 - texel));
    vec4 c4 = texture(u_tex, clamp(uv + vec2(-d.x, -d.y), texel, 1.0 - texel));
    vec4 avg = c0 * 0.40 + (c1 + c2 + c3 + c4) * 0.15;
    if (chan == 0) return avg.r;
    if (chan == 1) return avg.g;
    return avg.b;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    float aspect = res.x / res.y;

    float k1      = clamp(u_k1 != 0.0 ? u_k1 : 0.22, -0.55, 0.65);
    float k2      = clamp(u_k2 != 0.0 ? u_k2 : 0.06, -0.25, 0.25);
    float disp    = clamp(u_dispersion >= 0.0 ? u_dispersion : 0.036, 0.0, 0.15);
    float blurMax = clamp(u_macro_blur >= 0.0 ? u_macro_blur : 4.2,   0.0, 12.0);

    // Subtle organic macro breathing modulation on lens focal plane
    float breath = 1.0 + 0.015 * sin(u_time * 1.4);
    float k1Dyn = k1 * breath;

    // Auto-scale slightly inward for barrel distortion so corners remain comfortably filled
    float zoomComp = k1Dyn > 0.0 ? (1.0 / (1.0 + k1Dyn * 0.22)) : (1.0 + abs(k1Dyn) * 0.16);

    // Wavelength-dependent refractive index: Blue refracts stronger than Green than Red
    vec2 uvR = brownConradyUv(v_uv, aspect, k1Dyn - disp, k2, zoomComp);
    vec2 uvG = brownConradyUv(v_uv, aspect, k1Dyn,        k2, zoomComp);
    vec2 uvB = brownConradyUv(v_uv, aspect, k1Dyn + disp, k2, zoomComp);

    // Radial field curvature distance (macro lenses curve focal plane sharply near borders)
    vec2 normPos = (v_uv - 0.5) * 2.0;
    float rNorm = length(normPos);
    float fieldBlur = blurMax * smoothstep(0.38, 1.25, rNorm);

    float rVal = sampleChannelBlurred(uvR, texel, fieldBlur * 1.08, 0) * boundsMask(uvR, texel);
    float gVal = sampleChannelBlurred(uvG, texel, fieldBlur,        1) * boundsMask(uvG, texel);
    float bVal = sampleChannelBlurred(uvB, texel, fieldBlur * 1.12, 2) * boundsMask(uvB, texel);

    vec3 outRgb = vec3(rVal, gVal, bVal);

    // Gentle optical barrel port shading toward extreme outer corners
    float portVig = mix(1.0, 0.78, smoothstep(0.62, 1.38, rNorm));
    outRgb *= portVig;

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), texture(u_tex, clamp(uvG, texel, 1.0 - texel)).a);
}
