#version 300 es
precision highp float;

// ============================================================================
// SHADER_01: Anamorphic Lens Flare (电影变形宽银幕蓝金水平拉丝眩光)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec4 src = texture(u_tex0, uv);
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec3 streak = vec3(0.0);
    float totalW = 0.0;
    for (int i = -10; i <= 10; i++) {
        float fi = float(i);
        float w = exp(-0.045 * fi * fi);
        vec2 off = vec2(fi * 0.012 * (0.6 + 0.4 * amt), 0.0);
        vec3 s = texture(u_tex0, clamp(uv + off, 0.0, 1.0)).rgb;
        float hi = smoothstep(0.62, 1.0, luma(s));
        streak += s * hi * w;
        totalW += w;
    }
    streak /= max(totalW, 0.0001);
    float shimmer = 0.92 + 0.08 * sin(u_time * 3.2 + uv.y * 18.0);
    vec3 tint = mix(vec3(0.22, 0.58, 1.0), vec3(1.0, 0.78, 0.42), uv.x);
    vec3 col = src.rgb + streak * tint * (1.45 * amt * shimmer);
    fragColor = vec4(clamp(col, 0.0, 1.0), src.a);
}
