#version 300 es
precision highp float;

// ============================================================================
// SHADER_69: High-Speed Whip-Pan Elliptical Motion Blur (高速甩镜椭圆动态模糊)
// Algorithm: Action-cinema swish/whip-pan directional shutter convolution:
//            sweeps 19 Gaussian-weighted taps along an elliptical velocity
//            trajectory with configurable azimuth angle, anisotropic smear
//            stretch, subtle center-to-edge rotational barrel streak, and
//            shutter-angle RGB edge lead/lag micro-dispersion.
// Standard Uniforms:
//   u_tex          - Source RGBA video/image texture (输入纹理)
//   u_resolution   - Viewport resolution in pixels (画布分辨率)
//   u_time         - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_velocity_px  - Peak motion streak length in pixels, 4.0..96.0 (默认 34.0)
//   u_angle_deg    - Whip-pan travel angle in degrees, -180..180 (默认 12.0)
//   u_ellipse_arc  - Peripheral elliptical whip curvature, 0.0..1.0 (默认 0.38)
//   u_chroma_drag  - High-speed shutter R/B edge trail split, 0.0..1.0 (默认 0.28)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_velocity_px;
uniform float u_angle_deg;
uniform float u_ellipse_arc;
uniform float u_chroma_drag;

in vec2 v_uv;
out vec4 fragColor;

// Interleaved gradient noise hides discrete tap banding during intense whip blurs
float interleavedNoise(vec2 px) {
    vec3 magic = vec3(0.06711056, 0.00583715, 52.9829189);
    return fract(magic.z * fract(dot(px, magic.xy)));
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float velPx = clamp(u_velocity_px > 0.0 ? u_velocity_px : 34.0, 0.0, 120.0);
    float angRad = radians(u_angle_deg != 0.0 ? u_angle_deg : 12.0);
    float arcAmt = clamp(u_ellipse_arc >= 0.0 ? u_ellipse_arc : 0.38, 0.0, 1.0);
    float chromaDrag = clamp(u_chroma_drag >= 0.0 ? u_chroma_drag : 0.28, 0.0, 1.0);

    vec4 centerSrc = texture(u_tex, v_uv);
    if (velPx < 0.5) {
        fragColor = centerSrc;
        return;
    }

    // Primary linear whip vector + elliptical peripheral arc acceleration
    vec2 baseDir = vec2(cos(angRad), sin(angRad));
    vec2 orthoDir = vec2(-baseDir.y, baseDir.x);
    vec2 rel = (v_uv - 0.5) * 2.0;
    float radialDist = length(rel);

    // Outer regions sweep faster along a slight curved arc simulating camera nodal rotation
    vec2 perpCurve = orthoDir * (dot(rel, baseDir) * dot(rel, orthoDir)) * arcAmt * 0.55;
    float speedGain = 1.0 + pow(radialDist, 1.4) * arcAmt * 0.65;
    vec2 sweepVec = (baseDir + perpCurve) * velPx * speedGain * texel;

    // Frame-varying sub-tap jitter removes stair-stepping across 19 taps
    float dither = (interleavedNoise(gl_FragCoord.xy + fract(u_time) * 19.0) - 0.5) * 0.095;

    vec3 accum = vec3(0.0);
    float weightSum = 0.0;

    const int HALF_TAPS = 9; // 19 symmetric taps [-9..+9]
    for (int i = -HALF_TAPS; i <= HALF_TAPS; ++i) {
        float normT = (float(i) / float(HALF_TAPS)) + dither;
        // Soft Gaussian-like shutter aperture profile favors core energy while streaking highlights
        float w = exp(-normT * normT * 2.15);

        vec2 uvBase = v_uv + sweepVec * normT;
        vec2 uvR = clamp(uvBase + sweepVec * (0.08 * chromaDrag), texel, 1.0 - texel);
        vec2 uvG = clamp(uvBase, texel, 1.0 - texel);
        vec2 uvB = clamp(uvBase - sweepVec * (0.08 * chromaDrag), texel, 1.0 - texel);

        vec3 tapRgb = vec3(
            texture(u_tex, uvR).r,
            texture(u_tex, uvG).g,
            texture(u_tex, uvB).b
        );

        // Energy boost for bright specular streaks during high-velocity motion
        float tapLuma = dot(tapRgb, vec3(0.2126, 0.7152, 0.0722));
        float specBoost = 1.0 + smoothstep(0.65, 1.0, tapLuma) * 0.55;
        float finalW = w * specBoost;

        accum += tapRgb * finalW;
        weightSum += finalW;
    }

    vec3 blurred = accum / max(weightSum, 1e-4);

    // Subtle micro-contrast retention keeps whip-pan punches crisp rather than milky
    vec3 contrasted = (blurred - 0.5) * 1.05 + 0.5;
    fragColor = vec4(clamp(contrasted, 0.0, 1.0), centerSrc.a);
}
