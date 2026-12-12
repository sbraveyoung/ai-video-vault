#version 300 es
precision highp float;

// ============================================================================
// SHADER_55: Liquid Swirl Vortex Time-Warp Distortion (液态旋涡时空扭曲)
// Algorithm: Differential logarithmic-spiral angular shear coupled with
//            advected fluid ripple turbulence and 5-tap tangential rotational
//            motion streak sampling for seamless liquid vortex transitions.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_twist      - Peak angular swirl twist in radians, -6.0..6.0 (默认 2.6)
//   u_radius     - Vortex outer influence radius, 0.2..1.5 (默认 0.78)
//   u_ripple     - Liquid eddy perturbation depth, 0.0..1.0 (默认 0.35)
//   u_speed      - Time-warp flow rotation speed, 0.0..3.0 (默认 1.1)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_twist;
uniform float u_radius;
uniform float u_ripple;
uniform float u_speed;

in vec2 v_uv;
out vec4 fragColor;

vec2 swirlWarp(vec2 uv, float twist, float rad, float ripple, float t, float aspect) {
    vec2 p = uv - 0.5;
    p.x *= aspect;

    float dist = length(p);
    float normR = clamp(1.0 - dist / max(rad, 0.05), 0.0, 1.0);
    // Smooth quartic bell concentrates angular shear smoothly toward vortex core
    float envelope = normR * normR * (3.0 - 2.0 * normR);

    float theta = atan(p.y, p.x);
    float eddy = sin(dist * 24.0 - t * 3.8 + theta * 3.0) * 0.16 * ripple * envelope;
    float spin = twist * envelope * envelope + eddy;

    float c = cos(spin);
    float s = sin(spin);
    vec2 rotated = mat2(c, -s, s, c) * p;

    // Subtle radial pinch pulls fluid lines inward along spiral arms
    rotated *= 1.0 - 0.12 * envelope * ripple * sin(t * 1.4 + dist * 6.0);
    rotated.x /= aspect;

    vec2 outUv = rotated + 0.5;
    // Mirror-fold smoothly at canvas boundary to prevent streak clamping artifacts
    outUv = abs(mod(outUv + 1.0, 2.0) - 1.0);
    return clamp(outUv, 0.0, 1.0);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;

    float twist = (abs(u_twist) > 1e-4) ? clamp(u_twist, -8.0, 8.0) : 2.6;
    float rad = clamp(u_radius > 0.0 ? u_radius : 0.78, 0.15, 1.8);
    float ripple = clamp(u_ripple >= 0.0 ? u_ripple : 0.35, 0.0, 1.2);
    float spd = clamp(u_speed >= 0.0 ? u_speed : 1.1, 0.0, 4.0);

    float t = u_time * spd;
    float dynamicTwist = twist * (0.75 + 0.25 * sin(t * 0.9));

    // 5-tap tangential rotational blur with slight RGB phase lag for liquid shimmer
    vec3 col = vec3(0.0);
    float alpha = 1.0;
    float wSum = 0.0;
    for (int i = -2; i <= 2; i++) {
        float fi = float(i);
        float w = exp(-0.45 * fi * fi);
        float tapTwist = dynamicTwist * (1.0 + fi * 0.045);

        vec2 uvR = swirlWarp(v_uv, tapTwist * 1.03, rad, ripple, t, aspect);
        vec2 uvG = swirlWarp(v_uv, tapTwist,        rad, ripple, t, aspect);
        vec2 uvB = swirlWarp(v_uv, tapTwist * 0.97, rad, ripple, t, aspect);

        float r = texture(u_tex, uvR).r;
        vec4  g = texture(u_tex, uvG);
        float b = texture(u_tex, uvB).b;

        col += vec3(r, g.g, b) * w;
        if (i == 0) alpha = g.a;
        wSum += w;
    }

    col /= max(wSum, 1e-5);
    fragColor = vec4(clamp(col, 0.0, 1.0), alpha);
}
