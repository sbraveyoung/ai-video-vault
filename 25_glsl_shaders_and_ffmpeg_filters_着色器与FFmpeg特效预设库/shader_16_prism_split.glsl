#version 300 es
precision highp float;

// ============================================================================
// SHADER_16: Optical Prism Spectral Split (水晶三棱镜光谱分色折射)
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
    float ang = u_time * 0.45;
    vec2 axis = vec2(cos(ang), sin(ang));
    float facet = sin(dot(uv - 0.5, axis) * 14.0);
    vec2 off = axis * (0.014 + 0.012 * facet) * amt;
    vec3 cR = texture(u_tex0, clamp(uv + off * 1.4, 0.0, 1.0)).rgb * vec3(1.0, 0.15, 0.0);
    vec3 cG = texture(u_tex0, clamp(uv + off * 0.2, 0.0, 1.0)).rgb * vec3(0.0, 0.95, 0.15);
    vec3 cB = texture(u_tex0, clamp(uv - off * 1.2, 0.0, 1.0)).rgb * vec3(0.05, 0.15, 1.0);
    vec3 prism = clamp(cR + cG + cB, 0.0, 1.0);
    vec3 src = texture(u_tex0, uv).rgb;
    fragColor = vec4(mix(src, prism, clamp(amt, 0.0, 1.0)), 1.0);
}
