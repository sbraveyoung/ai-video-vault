#version 300 es
precision highp float;

// ============================================================================
// SHADER_02: Radial Chromatic Aberration (镜头径向RGB色散色差)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 dir = uv - vec2(0.5);
    float dist = length(dir);
    float pulse = 1.0 + 0.12 * sin(u_time * 2.5);
    vec2 shift = dir * dist * 0.028 * clamp(u_intensity, 0.0, 2.0) * pulse;
    float r = texture(u_tex0, clamp(uv + shift, 0.0, 1.0)).r;
    float g = texture(u_tex0, uv).g;
    float b = texture(u_tex0, clamp(uv - shift, 0.0, 1.0)).b;
    float a = texture(u_tex0, uv).a;
    fragColor = vec4(r, g, b, a);
}
