#version 300 es
precision highp float;

// ============================================================================
// SHADER_05: Chinese Ink Wash Edge (水墨丹青勾边宣纸晕染)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float luma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

float hash21(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 px = 1.5 / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 1.5);
    float tl = luma(texture(u_tex0, uv + px * vec2(-1.0,  1.0)).rgb);
    float tc = luma(texture(u_tex0, uv + px * vec2( 0.0,  1.0)).rgb);
    float tr = luma(texture(u_tex0, uv + px * vec2( 1.0,  1.0)).rgb);
    float ml = luma(texture(u_tex0, uv + px * vec2(-1.0,  0.0)).rgb);
    float mr = luma(texture(u_tex0, uv + px * vec2( 1.0,  0.0)).rgb);
    float bl = luma(texture(u_tex0, uv + px * vec2(-1.0, -1.0)).rgb);
    float bc = luma(texture(u_tex0, uv + px * vec2( 0.0, -1.0)).rgb);
    float br = luma(texture(u_tex0, uv + px * vec2( 1.0, -1.0)).rgb);
    float gx = -tl - 2.0 * ml - bl + tr + 2.0 * mr + br;
    float gy = -tl - 2.0 * tc - tr + bl + 2.0 * bc + br;
    float edge = smoothstep(0.14, 0.55, sqrt(gx * gx + gy * gy));
    vec3 src = texture(u_tex0, uv).rgb;
    float gray = luma(src);
    float wash = smoothstep(0.08, 0.92, gray);
    vec3 xuan = vec3(0.94, 0.92, 0.87) * (0.96 + 0.06 * hash21(floor(uv * 240.0)));
    vec3 ink = vec3(0.07, 0.08, 0.10);
    vec3 sumi = mix(ink, xuan, wash * (1.0 - 0.82 * edge));
    sumi = mix(sumi, src * vec3(0.95, 0.93, 0.88), 0.18);
    fragColor = vec4(mix(src, sumi, clamp(amt, 0.0, 1.0)), 1.0);
}
