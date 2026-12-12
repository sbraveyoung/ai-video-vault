#version 300 es
precision highp float;

// ============================================================================
// SHADER_10: Convective Heat Haze Shimmer (热浪空气折射上升波动)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float hash21(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
        mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
        f.y
    );
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 q = vec2(uv.x * 12.0, uv.y * 8.0 - u_time * 3.2);
    float nx = noise(q) - 0.5;
    float ny = noise(q + vec2(7.1, 3.4)) - 0.5;
    float heightMask = smoothstep(0.95, 0.15, uv.y);
    vec2 dUv = vec2(nx, ny) * 0.018 * amt * heightMask;
    vec3 col = texture(u_tex0, clamp(uv + dUv, 0.0, 1.0)).rgb;
    col = mix(col, col * vec3(1.05, 1.0, 0.94), 0.25 * amt * heightMask);
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
