#version 300 es
precision highp float;

// ============================================================================
// SHADER_25: Harmonic Plasma Energy Field (谐波等离子能量波流场)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 1.5);
    vec2 p = (uv - 0.5) * 6.0;
    float v = sin(p.x + u_time * 1.4);
    v += sin((p.y + u_time * 1.1) * 1.3);
    v += sin((p.x + p.y + u_time) * 0.9);
    v += sin(length(p + vec2(sin(u_time * 0.7), cos(u_time * 0.9))) * 2.2);
    float phase = v * 0.785398;
    vec3 plasma = 0.5 + 0.5 * cos(phase + vec3(0.0, 2.1, 4.2));
    vec3 src = texture(u_tex0, uv).rgb;
    vec3 col = mix(src, 1.0 - (1.0 - src) * (1.0 - plasma * 0.85), clamp(amt, 0.0, 1.0));
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
