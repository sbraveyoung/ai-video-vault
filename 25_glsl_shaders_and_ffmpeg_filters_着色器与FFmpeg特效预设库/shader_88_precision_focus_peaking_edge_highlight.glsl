#version 300 es
precision highp float;

// ============================================================================
// SHADER_88: Precision Focus-Peaking High-Frequency Edge Highlight
//            (电影监视器精密峰值对焦高频边缘高亮)
// Algorithm: Cinema camera EVF / reference monitor focus-peaking assist:
//            1) Evaluates a combined 3x3 Sobel gradient magnitude and 5-tap
//               high-frequency Laplacian second-derivative sharpness metric in
//               luminance space (rejects smooth color gradients / low-freq blur);
//            2) Applies adaptive noise-floor suppression & crisp threshold
//               gating (`u_peak_thresh`) so only razor-sharp focal planes light up;
//            3) Optionally desaturates/dims the monitor background (`u_bg_desat`)
//               and composites selectable high-visibility peaking ink
//               (`u_color_mode`: 0=Crimson Red, 1=Neon Cyan, 2=Laser Amber).
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_peak_thresh    - High-frequency focus threshold, 0.04..0.50 (默认 0.16)
//   u_peak_gain      - Peaking highlight intensity, 0.2..2.0 (默认 1.15)
//   u_bg_desat       - Background monitor desaturation, 0.0..1.0 (默认 0.72)
//   u_color_mode     - Peaking color (0=Red, 1=Cyan, 2=Amber) (默认 0.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_peak_thresh;
uniform float u_peak_gain;
uniform float u_bg_desat;
uniform float u_color_mode;

in vec2 v_uv;
out vec4 fragColor;

float luma709(vec3 c) {
    return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

vec3 selectPeakingInk(float mode) {
    if (mode > 1.5) {
        return vec3(1.00, 0.78, 0.08); // Mode 2: Laser Amber
    } else if (mode > 0.5) {
        return vec3(0.06, 0.96, 1.00); // Mode 1: Neon Cyan
    }
    return vec3(1.00, 0.14, 0.22);     // Mode 0: Cinema EVF Crimson Red
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float thresh    = clamp(u_peak_thresh > 0.0  ? u_peak_thresh : 0.16, 0.03, 0.65);
    float gain      = clamp(u_peak_gain   >= 0.0 ? u_peak_gain   : 1.15, 0.0,  2.5);
    float bgDesat   = clamp(u_bg_desat    >= 0.0 ? u_bg_desat    : 0.72, 0.0,  1.0);
    float colorMode = clamp(u_color_mode, 0.0, 2.0);

    vec4 src = texture(u_tex, v_uv);

    // 3x3 luminance neighborhood for simultaneous Sobel & high-frequency Laplacian
    float tl = luma709(texture(u_tex, clamp(v_uv + vec2(-texel.x,  texel.y), texel, 1.0 - texel)).rgb);
    float tc = luma709(texture(u_tex, clamp(v_uv + vec2(     0.0,  texel.y), texel, 1.0 - texel)).rgb);
    float tr = luma709(texture(u_tex, clamp(v_uv + vec2( texel.x,  texel.y), texel, 1.0 - texel)).rgb);
    float ml = luma709(texture(u_tex, clamp(v_uv + vec2(-texel.x,      0.0), texel, 1.0 - texel)).rgb);
    float mc = luma709(src.rgb);
    float mr = luma709(texture(u_tex, clamp(v_uv + vec2( texel.x,      0.0), texel, 1.0 - texel)).rgb);
    float bl = luma709(texture(u_tex, clamp(v_uv + vec2(-texel.x, -texel.y), texel, 1.0 - texel)).rgb);
    float bc = luma709(texture(u_tex, clamp(v_uv + vec2(     0.0, -texel.y), texel, 1.0 - texel)).rgb);
    float br = luma709(texture(u_tex, clamp(v_uv + vec2( texel.x, -texel.y), texel, 1.0 - texel)).rgb);

    // Sobel first-order edge energy (normalized)
    float gx = (-tl - 2.0 * ml - bl + tr + 2.0 * mr + br) * 0.25;
    float gy = (-tl - 2.0 * tc - tr + bl + 2.0 * bc + br) * 0.25;
    float sobel = length(vec2(gx, gy));

    // High-frequency 2nd-order Laplacian sharpness discriminates sharp focus from soft edges
    float lap = abs(4.0 * mc - (tc + bc + ml + mr));

    // 2px wider comparison suppresses single-pixel sensor chroma noise while locking true focus
    float n2 = luma709(texture(u_tex, clamp(v_uv + vec2(0.0,  2.0 * texel.y), texel, 1.0 - texel)).rgb);
    float s2 = luma709(texture(u_tex, clamp(v_uv + vec2(0.0, -2.0 * texel.y), texel, 1.0 - texel)).rgb);
    float e2 = luma709(texture(u_tex, clamp(v_uv + vec2( 2.0 * texel.x, 0.0), texel, 1.0 - texel)).rgb);
    float w2 = luma709(texture(u_tex, clamp(v_uv + vec2(-2.0 * texel.x, 0.0), texel, 1.0 - texel)).rgb);
    float wideGrad = (abs(e2 - w2) + abs(n2 - s2)) * 0.25;

    // True in-focus high-frequency score: strong local gradient + steep Laplacian transition
    float focusMetric = sobel * 0.55 + lap * 0.72 + min(sobel, wideGrad) * 0.35;

    // Smoothly gated focus peaking mask with crisp edge rise
    float peakMask = smoothstep(thresh, thresh + 0.14, focusMetric);
    peakMask = clamp(pow(peakMask, 0.85) * gain, 0.0, 1.0);

    // Subtle EVF monitor background treatment: slightly muted monochrome improves peaking clarity
    vec3 monoBg = vec3(mc) * 0.88;
    vec3 baseMonitor = mix(src.rgb, monoBg, bgDesat);

    // Composite vivid peaking overlay with subtle subtle pulse marker on ultra-sharp cores
    vec3 peakInk = selectPeakingInk(colorMode);
    float pulse = 0.94 + 0.06 * sin(u_time * 6.0);
    vec3 outRgb = mix(baseMonitor, peakInk * pulse, peakMask);

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
