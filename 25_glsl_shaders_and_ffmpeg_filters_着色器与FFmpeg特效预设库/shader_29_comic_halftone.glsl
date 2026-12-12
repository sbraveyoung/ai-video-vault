#version 300 es
precision highp float;

// ============================================================================
// SHADER_29: Comic Print Halftone Screen (漫画网点印刷半调滤镜)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float halftone(vec2 p, float angle, float freq, float val) {
    float c = cos(angle);
    float s = sin(angle);
    vec2 rp = mat2(c, -s, s, c) * p * freq;
    vec2 g = fract(rp) - 0.5;
    float rad = sqrt(clamp(1.0 - val, 0.0, 1.0)) * 0.48;
    return smoothstep(rad + 0.05, rad - 0.05, length(g));
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 1.0);
    vec2 p = gl_FragCoord.xy / min(u_resolution.x, u_resolution.y);
    float freq = 64.0;
    float kC = halftone(p, 0.2618, freq, src.r);
    float kM = halftone(p, 1.3090, freq, src.g);
    float kY = halftone(p, 0.0000, freq, src.b);
    vec3 printCol = vec3(1.0 - kC, 1.0 - kM, 1.0 - kY);
    vec3 paper = vec3(0.97, 0.95, 0.90);
    vec3 comic = mix(paper, printCol * paper, 0.92);
    fragColor = vec4(mix(src, comic, amt), 1.0);
}
