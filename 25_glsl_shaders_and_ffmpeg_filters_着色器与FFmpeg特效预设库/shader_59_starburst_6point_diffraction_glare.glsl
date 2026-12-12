#version 300 es
precision highp float;

// ============================================================================
// SHADER_59: Starburst 6-Point Diffraction Spike Glare (六芒星衍射星芒炫光)
// Algorithm: Emulates a 6-blade hexagonal iris aperture / cross-screen filter
//            via 3-axis bidirectional Fraunhofer diffraction convolution (0, 60,
//            120 deg) with quadratic highlight threshold and rainbow dispersion.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_threshold   - Specular highlight trigger threshold, 0.4..0.98 (默认 0.74)
//   u_ray_length  - Diffraction spike arm span in UV, 0.02..0.24 (默认 0.11)
//   u_rotation    - Starburst base angle in degrees, 0..180 (默认 15.0)
//   u_rainbow     - Spectral iridescence along diffraction arms, 0.0..1.0 (默认 0.55)
//   u_intensity   - Additive glare multiplier, 0.0..2.0 (默认 0.95)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_threshold;
uniform float u_ray_length;
uniform float u_rotation;
uniform float u_rainbow;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

vec3 brightGate(vec3 c, float thresh) {
    float l = max(c.r, max(c.g, c.b));
    float mask = smoothstep(thresh, min(thresh + 0.24, 1.02), l);
    return c * (mask * mask);
}

// Spectral cosine palette emulating wavelength-dependent aperture diffraction fringes
vec3 diffractionSpectrum(float distNorm) {
    vec3 a = vec3(0.75);
    vec3 b = vec3(0.25);
    vec3 c = vec3(1.0);
    vec3 d = vec3(0.00, 0.33, 0.67);
    return a + b * cos(6.2831853 * (c * distNorm * 1.45 + d));
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec4 src = texture(u_tex, v_uv);

    float thresh = clamp(u_threshold > 0.0 ? u_threshold : 0.74, 0.25, 0.98);
    float rayLen = clamp(u_ray_length > 0.0 ? u_ray_length : 0.11, 0.01, 0.30);
    float baseDeg = (abs(u_rotation) > 1e-4) ? u_rotation : 15.0;
    float rainbow = clamp(u_rainbow >= 0.0 ? u_rainbow : 0.55, 0.0, 1.0);
    float gain = clamp(u_intensity >= 0.0 ? u_intensity : 0.95, 0.0, 2.5);

    // Subtle sparkle rotation breathing with time
    float baseRad = radians(baseDeg) + sin(u_time * 0.65) * 0.035;

    const int STEPS_PER_SIDE = 9;
    vec3 glareAccum = vec3(0.0);

    // 3 axes separated by 60 deg produce classic 6-point hexagonal aperture starburst
    for (int axis = 0; axis < 3; axis++) {
        float angle = baseRad + float(axis) * 1.04719755; // pi / 3
        vec2 dir = vec2(cos(angle) / aspect, sin(angle));

        vec3 axisSum = vec3(0.0);
        float wNorm = 0.0;

        for (int s = 1; s <= STEPS_PER_SIDE; s++) {
            float t = float(s) / float(STEPS_PER_SIDE);
            // Quadratic step spacing gives fine core precision & long tapered spikes
            float stepDist = (t * t) * rayLen;
            float atten = exp(-t * 2.85) * (1.0 - t * 0.25);

            vec3 pCol = brightGate(texture(u_tex, clamp(v_uv + dir * stepDist, 0.0, 1.0)).rgb, thresh);
            vec3 nCol = brightGate(texture(u_tex, clamp(v_uv - dir * stepDist, 0.0, 1.0)).rgb, thresh);

            vec3 fringe = mix(vec3(1.0), diffractionSpectrum(t), rainbow * t);
            axisSum += (pCol + nCol) * fringe * atten;
            wNorm += 2.0 * atten;
        }
        glareAccum += axisSum / max(wNorm, 1e-4);
    }

    // Normalize across 3 diffraction axes and add delicate twinkle modulation
    float twinkle = 0.93 + 0.07 * sin(u_time * 4.2 + v_uv.x * 12.0 + v_uv.y * 9.0);
    vec3 starburst = (glareAccum / 3.0) * (gain * 2.25 * twinkle);

    // Soft highlight knee prevents clipped white halos around bright lights
    vec3 combined = src.rgb + starburst;
    combined = combined / (vec3(1.0) + max(combined - vec3(0.90), vec3(0.0)) * 0.5);
    fragColor = vec4(clamp(combined, 0.0, 1.0), src.a);
}
