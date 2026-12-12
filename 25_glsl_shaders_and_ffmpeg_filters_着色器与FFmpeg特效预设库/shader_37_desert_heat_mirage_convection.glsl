#version 300 es
precision highp float;

// ============================================================================
// SHADER_37: Desert Heat-Mirage Convection Displacement (沙漠热浪对流海市蜃楼)
// Algorithm: Buoyancy-driven rising thermal plume using 2D curl-like gradient
//            of 4-octave FBM noise, weighted toward lower horizon band with
//            subtle warm atmospheric extinction and mirage shimmer lift.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_strength   - Refractive wave amplitude, 0.0..0.04 (默认 0.011)
//   u_rise_speed - Upward thermal convection speed, 0.2..4.0 (默认 1.45)
//   u_horizon    - Vertical height where heat intensity tapers, 0.2..1.0 (默认 0.65)
//   u_warmth     - Desert golden shimmer haze tint, 0.0..1.0 (默认 0.28)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_strength;
uniform float u_rise_speed;
uniform float u_horizon;
uniform float u_warmth;

in vec2 v_uv;
out vec4 fragColor;

float hash21(vec2 p) {
    p = fract(p * vec2(234.34, 435.345));
    p += dot(p, p + 34.23);
    return fract(p.x * p.y);
}

float valueNoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

// 4-octave stretched convection FBM (elongated vertically for rising plumes)
float thermalFbm(vec2 p) {
    float v = 0.0;
    float amp = 0.5;
    mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
    for (int i = 0; i < 4; i++) {
        v += amp * valueNoise(p);
        p = rot * p * 2.04 + vec2(13.1, 7.7);
        amp *= 0.5;
    }
    return v;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;

    float amp = clamp(u_strength > 0.0 ? u_strength : 0.011, 0.0, 0.05);
    float speed = clamp(u_rise_speed > 0.0 ? u_rise_speed : 1.45, 0.1, 5.0);
    float horizon = clamp(u_horizon > 0.0 ? u_horizon : 0.65, 0.15, 1.0);
    float warmth = clamp(u_warmth >= 0.0 ? u_warmth : 0.28, 0.0, 1.0);

    // Stronger convection near lower baked ground, tapering smoothly toward sky
    float groundMask = 1.0 - smoothstep(0.05, horizon, v_uv.y);
    groundMask = pow(groundMask, 1.35) * 0.85 + 0.15;

    // Anisotropic rising thermal coordinates
    vec2 flowUv = vec2(v_uv.x * aspect * 9.5, v_uv.y * 5.2 - u_time * speed);
    float eps = 0.04;
    float n0 = thermalFbm(flowUv);
    float nx = thermalFbm(flowUv + vec2(eps, 0.0));
    float ny = thermalFbm(flowUv + vec2(0.0, eps));

    // Finite-difference refractive gradient (curl-rotated for swirling pockets)
    vec2 grad = vec2(ny - n0, -(nx - n0)) / eps;
    vec2 microWave = vec2(
        sin(v_uv.y * 90.0 - u_time * speed * 5.5 + n0 * 6.2831),
        cos(v_uv.x * 55.0 + u_time * speed * 3.1 + n0 * 4.5)
    ) * 0.18;

    vec2 disp = (grad * 0.42 + microWave) * amp * groundMask;
    vec2 warpedUv = clamp(v_uv + vec2(disp.x / aspect, disp.y), 0.0, 1.0);

    // Slight vertical mirage micro-softening across refracted air column
    vec4 s0 = texture(u_tex, warpedUv);
    vec3 s1 = texture(u_tex, clamp(warpedUv + vec2(0.0, 1.5 / res.y) * groundMask, 0.0, 1.0)).rgb;
    vec3 s2 = texture(u_tex, clamp(warpedUv - vec2(0.0, 1.5 / res.y) * groundMask, 0.0, 1.0)).rgb;
    vec3 col = mix(s0.rgb, (s0.rgb * 0.5 + s1 * 0.25 + s2 * 0.25), groundMask * 0.55);

    // Warm desert atmospheric scatter proportional to heat shimmer energy
    float shimmerEnergy = clamp(length(grad) * 0.35 * groundMask, 0.0, 1.0);
    vec3 desertTint = vec3(1.0, 0.86, 0.64);
    col = mix(col, col * vec3(1.06, 0.99, 0.90) + desertTint * 0.08 * shimmerEnergy, warmth);

    fragColor = vec4(clamp(col, 0.0, 1.0), s0.a);
}
