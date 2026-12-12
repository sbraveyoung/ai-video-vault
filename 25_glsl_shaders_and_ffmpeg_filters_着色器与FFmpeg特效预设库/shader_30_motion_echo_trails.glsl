#version 300 es
precision highp float;

// ============================================================================
// SHADER_30: Phosphor Motion Echo Trails (动态多重残影拖尾光效)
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
    vec2 flow = vec2(cos(u_time * 1.1), sin(u_time * 0.85)) * 0.016 * amt;
    vec3 src = texture(u_tex0, uv).rgb;
    vec3 echo = vec3(0.0);
    float wSum = 0.0;
    for (int i = 1; i <= 6; i++) {
        float fi = float(i);
        float w = exp(-0.42 * fi);
        vec2 eUv = clamp(uv - flow * fi, 0.0, 1.0);
        vec3 s = texture(u_tex0, eUv).rgb;
        vec3 tint = mix(vec3(0.30, 0.85, 1.0), vec3(1.0, 0.35, 0.80), fi / 6.0);
        echo += s * tint * w;
        wSum += w;
    }
    echo /= max(wSum, 0.0001);
    vec3 col = max(src, echo * (0.85 * clamp(amt, 0.0, 1.2)));
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
