#version 300 es
precision highp float;

// ============================================================================
// SHADER_15: Cinema Vignette and Film Grain (电影光学暗角与35mm胶片颗粒)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float hash21(vec2 p) {
    p = fract(p * vec2(233.34, 851.73));
    p += dot(p, p + 23.45);
    return fract(p.x * p.y);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec4 src = texture(u_tex0, uv);
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 p = (uv - 0.5) * vec2(u_resolution.x / u_resolution.y, 1.0);
    float r2 = dot(p, p);
    float vig = 1.0 - smoothstep(0.18, 0.95, r2) * 0.58 * clamp(amt, 0.0, 1.2);
    float tSeed = fract(u_time * 24.0);
    float g1 = hash21(gl_FragCoord.xy * 0.75 + tSeed * 100.0);
    float g2 = hash21(gl_FragCoord.xy * 0.75 - tSeed * 73.0);
    float grain = ((g1 + g2) - 1.0) * 0.065 * amt;
    vec3 col = src.rgb * vig + vec3(grain);
    fragColor = vec4(clamp(col, 0.0, 1.0), src.a);
}
