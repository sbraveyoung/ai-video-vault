#version 300 es
precision highp float;

// ============================================================================
// SHADER_38: Directional Shutter Motion-Blur Pass (定向快门运动模糊滤镜)
// Algorithm: Centered 15-tap linear shutter convolution along an arbitrary angle
//            with interleaved gradient noise dithering to eliminate banding
//            and cosine-bell shutter weighting for cinematic 180-deg exposure.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_angle_deg  - Motion blur direction in degrees, 0..360 (默认 18.0)
//   u_distance   - Blur streak span in normalized UV units, 0.0..0.12 (默认 0.032)
//   u_shutter    - Shutter profile softness (0.0 box .. 1.0 cosine bell, 默认 0.65)
//   u_intensity  - Blend factor with sharp input, 0.0..1.0 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_angle_deg;
uniform float u_distance;
uniform float u_shutter;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

// Jorge Jimenez Interleaved Gradient Noise (fast low-discrepancy dither)
float interleavedGradientNoise(vec2 px) {
    vec3 magic = vec3(0.06711056, 0.00583715, 52.9829189);
    return fract(magic.z * fract(dot(px, magic.xy)));
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec4 src = texture(u_tex, v_uv);

    float deg = (abs(u_angle_deg) > 1e-4) ? u_angle_deg : 18.0;
    float rad = radians(deg);
    float dist = clamp(u_distance > 0.0 ? u_distance : 0.032, 0.0, 0.15);
    float shutterBell = clamp(u_shutter >= 0.0 ? u_shutter : 0.65, 0.0, 1.0);
    float mixAmt = clamp(u_intensity > 0.0 ? u_intensity : 1.0, 0.0, 1.0);

    // Aspect-corrected unit motion direction vector in UV space
    vec2 dir = vec2(cos(rad) / aspect, sin(rad)) * dist;

    // Temporal-jittered sub-tap phase hides discrete step ghosting
    float jitter = interleavedGradientNoise(gl_FragCoord.xy + fract(u_time * 17.3) * 19.0) - 0.5;

    const int TAPS = 15;
    vec3 accum = vec3(0.0);
    float weightSum = 0.0;

    for (int i = 0; i < TAPS; i++) {
        // Centered parameter t in [-0.5, +0.5]
        float t = ((float(i) + 0.5 + jitter) / float(TAPS)) - 0.5;
        vec2 sampleUv = clamp(v_uv + dir * t, 0.0, 1.0);

        // Interpolate between mechanical box shutter and smooth cosine shutter
        float bell = 0.5 + 0.5 * cos(t * 6.2831853);
        float w = mix(1.0, 0.25 + 0.75 * bell, shutterBell);

        // Work in approximate linear light so bright streaks carry energy accurately
        vec3 s = texture(u_tex, sampleUv).rgb;
        accum += (s * s) * w;
        weightSum += w;
    }

    vec3 blurred = sqrt(max(accum / max(weightSum, 1e-6), vec3(0.0)));
    vec3 outCol = mix(src.rgb, blurred, mixAmt);
    fragColor = vec4(clamp(outCol, 0.0, 1.0), src.a);
}
