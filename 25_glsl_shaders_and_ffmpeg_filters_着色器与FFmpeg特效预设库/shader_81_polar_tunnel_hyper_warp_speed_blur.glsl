#version 300 es
precision highp float;

// ============================================================================
// SHADER_81: Polar Tunnel Hyper-Warp Speed Blur (极坐标超光速隧道冲刺模糊)
// Algorithm: High-velocity hyperspace tunnel distortion & radial speed blur:
//            1) Transforms pixel coordinates into aspect-corrected polar space
//               `(r, theta)` around an adjustable vanishing point;
//            2) Applies smooth outer-ring barrel vortex twist and logarithmic
//               hyper-warp radial pull while protecting the central focal core;
//            3) Accumulates a 12-tap radially weighted directional streak blur
//               with spectral Doppler RGB dispersion (amber trail / cyan lead).
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_warp_strength  - Radial tunnel speed-blur intensity, 0.0..1.0 (默认 0.48)
//   u_twist_amt      - Outer tunnel vortex twist angle, -1.5..1.5 (默认 0.24)
//   u_core_radius    - Sharp central vanishing corridor radius, 0.05..0.5 (默认 0.18)
//   u_chroma_split   - Radial Doppler RGB spectral spread, 0.0..1.0 (默认 0.55)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_warp_strength;
uniform float u_twist_amt;
uniform float u_core_radius;
uniform float u_chroma_split;

in vec2 v_uv;
out vec4 fragColor;

vec2 warpPolarUv(vec2 p, float aspect, float radialScale, float twistRad) {
    float r = length(p);
    float a = atan(p.y, p.x) + twistRad * r * r;
    vec2 warped = vec2(cos(a), sin(a)) * (r * radialScale);
    return vec2(warped.x / aspect, warped.y) + 0.5;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    float aspect = res.x / res.y;

    float warpStr   = clamp(u_warp_strength >= 0.0 ? u_warp_strength : 0.48, 0.0, 1.0);
    float twistAmt  = clamp(u_twist_amt != 0.0     ? u_twist_amt     : 0.24, -1.8, 1.8);
    float coreRad   = clamp(u_core_radius > 0.0    ? u_core_radius   : 0.18, 0.04, 0.60);
    float chromaSpt = clamp(u_chroma_split >= 0.0  ? u_chroma_split  : 0.55, 0.0, 1.2);

    // Aspect-corrected vector from vanishing point with gentle dynamic breathing drift
    vec2 center = vec2(0.5 + 0.012 * sin(u_time * 1.3), 0.5 + 0.008 * cos(u_time * 1.1));
    vec2 rel = v_uv - center;
    vec2 p = vec2(rel.x * aspect, rel.y);
    float r = length(p);

    // Smooth radial velocity ramp: 0 at core corridor, accelerating toward corners
    float speedMask = smoothstep(coreRad, 0.85, r);
    float speedPow = speedMask * speedMask;
    float pulse = 0.90 + 0.10 * sin(u_time * 7.5 - r * 14.0);

    vec3 acc = vec3(0.0);
    float wSum = 0.0;
    const int TAPS = 12;

    for (int i = 0; i < TAPS; ++i) {
        float fi = float(i) / float(TAPS - 1);
        float w = exp(-fi * 1.9);

        // Radial zoom streak pullback & helical vortex twist along tunnel wall
        float pull = 1.0 - fi * warpStr * 0.26 * speedPow * pulse;
        float tw   = twistAmt * speedMask * (0.35 + 0.65 * fi);

        // Spectral Doppler split: red pulls slightly further inward, blue leads outward
        float caDelta = chromaSpt * 0.028 * fi * speedPow;
        vec2 uvR = clamp(warpPolarUv(p, aspect, pull - caDelta, tw), texel, 1.0 - texel);
        vec2 uvG = clamp(warpPolarUv(p, aspect, pull,           tw), texel, 1.0 - texel);
        vec2 uvB = clamp(warpPolarUv(p, aspect, pull + caDelta, tw), texel, 1.0 - texel);

        vec3 tapRgb = vec3(
            texture(u_tex, uvR).r,
            texture(u_tex, uvG).g,
            texture(u_tex, uvB).b
        );
        acc += tapRgb * w;
        wSum += w;
    }

    vec3 streaked = acc / max(wSum, 1e-4);

    // Subtle procedural high-speed luminous tunnel energy streaks near outer rim
    float ang = atan(p.y, p.x);
    float rayNoise = pow(max(0.0, sin(ang * 28.0 + u_time * 2.5) * cos(ang * 13.0 - u_time * 1.7)), 6.0);
    float streakWave = 0.5 + 0.5 * sin(log(max(r, 0.02)) * 18.0 - u_time * 16.0);
    vec3 hyperGlow = vec3(0.32, 0.78, 1.00) * rayNoise * streakWave * speedPow * warpStr * 0.35;

    // Preserve deep tunnel framing vignette while keeping central vanishing point luminous
    float rimFade = mix(1.0, 0.78, smoothstep(0.58, 1.08, r));
    vec3 outRgb = streaked * rimFade + hyperGlow;

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), texture(u_tex, v_uv).a);
}
