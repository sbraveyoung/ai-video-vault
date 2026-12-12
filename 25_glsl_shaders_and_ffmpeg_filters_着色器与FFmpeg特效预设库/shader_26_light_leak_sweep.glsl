#version 300 es
precision highp float;

// ============================================================================
// SHADER_26: Analog Film Light Leak Sweep (胶片暖金洋红漏光扫屏)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 2.0);
    float sweep = fract(u_time * 0.22) * 1.6 - 0.3;
    float d1 = length((uv - vec2(sweep, 0.55)) * vec2(1.4, 0.75));
    float d2 = length((uv - vec2(sweep - 0.25, 0.35)) * vec2(1.1, 0.9));
    float g1 = exp(-d1 * d1 * 5.2);
    float g2 = exp(-d2 * d2 * 4.4);
    vec3 leak = vec3(1.0, 0.45, 0.12) * g1 + vec3(0.96, 0.18, 0.55) * g2 * 0.75;
    vec3 col = 1.0 - (1.0 - src) * (1.0 - clamp(leak * amt, 0.0, 1.0));
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
