#version 300 es
precision highp float;

// ============================================================================
// SHADER_94: Prism Spectral Dispersion Streak (七彩棱镜色散定向拉丝光带)
// Algorithm: 7-band Cauchy visible-spectrum directional dispersion convolution:
//            1) Rotates sampling axis by `u_angle_deg` and fans 7 wavelength
//               taps (violet 420nm -> red 680nm) along that optical vector;
//            2) Gates dispersion streaks above `u_threshold` so bright specular
//               edges split into crisp rainbow prism flares while clean dark
//               backgrounds stay untouched;
//            3) Energy-conserving spectral normalization prevents white clipping.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_strength       - Dispersion streak reach in UV, 0.0..0.12 (默认 0.036)
//   u_angle_deg      - Dispersion axis angle degrees, 0..360 (默认 18.0)
//   u_threshold      - Highlight extraction threshold, 0.0..0.9 (默认 0.52)
//   u_mix            - Prism streak additive gain, 0.0..1.5 (默认 0.85)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_strength;
uniform float u_angle_deg;
uniform float u_threshold;
uniform float u_mix;

in vec2 v_uv;
out vec4 fragColor;

vec3 spectrumWeight(float t) {
    // 7-band energy-balanced visible spectrum basis (t in [0..1] violet..red)
    vec3 c = vec3(
        smoothstep(0.35, 0.85, t) + 0.28 * (1.0 - smoothstep(0.0, 0.25, t)),
        sin(clamp(t, 0.0, 1.0) * 3.14159265),
        1.0 - smoothstep(0.18, 0.68, t)
    );
    return max(c, 0.0);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float strength = clamp(u_strength > 0.0 ? u_strength : 0.036, 0.0, 0.14);
    float angRad   = (u_angle_deg != 0.0 ? u_angle_deg : 18.0) * 0.0174532925;
    float thresh   = clamp(u_threshold >= 0.0 ? u_threshold : 0.52, 0.0, 0.95);
    float gain     = clamp(u_mix >= 0.0 ? u_mix : 0.85, 0.0, 1.8);

    vec4 base = texture(u_tex, v_uv);

    // Subtle prism angle shimmer over time
    float dynAng = angRad + 0.035 * sin(u_time * 0.9);
    vec2 axis = vec2(cos(dynAng), sin(dynAng) * (res.x / res.y));

    vec3 prismAcc = vec3(0.0);
    vec3 weightNorm = vec3(0.0);

    const int BANDS = 7;
    for (int i = 0; i < BANDS; i++) {
        float t = float(i) / float(BANDS - 1);
        float shift = (t - 0.5) * 2.0 * strength;
        vec2 suv = clamp(v_uv + axis * shift, texel, 1.0 - texel);
        vec3 s = texture(u_tex, suv).rgb;

        float lum = dot(s, vec3(0.2126, 0.7152, 0.0722));
        float gate = smoothstep(thresh, min(1.0, thresh + 0.26), lum);
        vec3 w = spectrumWeight(t);

        prismAcc += s * w * gate;
        weightNorm += w;
    }

    vec3 streak = prismAcc / max(weightNorm, vec3(1e-4));
    vec3 outRgb = base.rgb + streak * gain * 1.45;
    outRgb = outRgb / (1.0 + max(outRgb - 0.85, 0.0) * 0.65);

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), base.a);
}
