#version 300 es
precision highp float;

// ============================================================================
// SHADER_24: N-Fold Mirror Kaleidoscope (万花筒几何镜像对称折射)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 p = uv - 0.5;
    float r = length(p);
    float a = atan(p.y, p.x) + u_time * 0.35;
    float segments = 8.0;
    float sector = 6.2831853 / segments;
    a = mod(a, sector);
    a = abs(a - sector * 0.5);
    vec2 kUv = vec2(cos(a), sin(a)) * r + 0.5;
    kUv = clamp(kUv, 0.0, 1.0);
    vec3 src = texture(u_tex0, uv).rgb;
    vec3 kal = texture(u_tex0, kUv).rgb;
    fragColor = vec4(mix(src, kal, clamp(amt, 0.0, 1.0)), 1.0);
}
