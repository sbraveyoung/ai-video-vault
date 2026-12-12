#version 300 es
precision highp float;

// ============================================================================
// SHADER_07: Radial Zoom Speed Blur (径向高速动感放射模糊)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 center = vec2(0.5);
    vec2 dir = uv - center;
    float amt = clamp(u_intensity, 0.0, 2.0) * 0.045;
    vec3 acc = vec3(0.0);
    float wSum = 0.0;
    for (int i = 0; i < 16; i++) {
        float t = float(i) / 15.0;
        float w = 1.0 - t * 0.6;
        vec2 sampleUv = clamp(uv - dir * t * amt * (1.0 + 0.15 * sin(u_time * 4.0)), 0.0, 1.0);
        acc += texture(u_tex0, sampleUv).rgb * w;
        wSum += w;
    }
    vec3 blurred = acc / wSum;
    float mask = smoothstep(0.12, 0.65, length(dir));
    vec3 src = texture(u_tex0, uv).rgb;
    fragColor = vec4(mix(src, blurred, mask), 1.0);
}
