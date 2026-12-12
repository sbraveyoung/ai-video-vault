#version 300 es
precision highp float;

// ============================================================================
// SHADER_12: Polar Aurora Light Curtain (极光流体光幕滤镜)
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
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec3 aurora = vec3(0.0);
    for (int i = 0; i < 4; i++) {
        float fi = float(i);
        float wave = sin(uv.x * (3.0 + fi * 1.4) + u_time * (0.45 + fi * 0.12) + fi * 2.1) * 0.14;
        float n = noise(vec2(uv.x * (4.0 + fi * 2.0) + u_time * 0.2, fi * 3.7));
        float bandY = 0.42 + fi * 0.11 + wave + (n - 0.5) * 0.16;
        float ribbon = exp(-abs(uv.y - bandY) * 11.0) * smoothstep(0.0, 0.55, uv.y);
        vec3 c = mix(vec3(0.10, 0.95, 0.62), vec3(0.45, 0.32, 0.98), fi / 3.0);
        aurora += c * ribbon * (0.38 + 0.35 * n);
    }
    vec3 outCol = 1.0 - (1.0 - src) * (1.0 - clamp(aurora * amt, 0.0, 1.0));
    fragColor = vec4(outCol, 1.0);
}
