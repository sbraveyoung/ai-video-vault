#version 300 es
precision highp float;

// ============================================================================
// SHADER_23: Anamorphic Cinema Letterbox (电影宽银幕2.39比1上下黑边遮幅)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float bar = 0.125 * clamp(u_intensity, 0.0, 1.5);
    float feather = 1.5 / u_resolution.y;
    float topMask = smoothstep(1.0 - bar + feather, 1.0 - bar - feather, uv.y);
    float botMask = smoothstep(bar - feather, bar + feather, uv.y);
    float mask = topMask * botMask;
    vec4 src = texture(u_tex0, uv);
    float hairline = (1.0 - smoothstep(0.0, 2.0 / u_resolution.y, abs(uv.y - bar)))
                   + (1.0 - smoothstep(0.0, 2.0 / u_resolution.y, abs(uv.y - (1.0 - bar))));
    vec3 col = src.rgb * mask + vec3(0.18, 0.20, 0.24) * hairline * 0.25 * step(0.01, bar);
    fragColor = vec4(col, src.a);
}
