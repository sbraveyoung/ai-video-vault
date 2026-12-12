#version 300 es
precision highp float;

// ============================================================================
// SHADER_04: Watercolor Pigment Bleed (水彩纸纹颜料晕染滤镜)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 4; i++) {
        v += a * noise(p);
        p *= 2.04;
        a *= 0.5;
    }
    return v;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 1.5);
    float n1 = fbm(uv * 10.0 + u_time * 0.08);
    float n2 = fbm(uv * 10.0 + vec2(5.2, 1.3) - u_time * 0.06);
    vec2 warp = (vec2(n1, n2) - 0.5) * 0.022 * amt;
    vec3 c0 = texture(u_tex0, clamp(uv + warp, 0.0, 1.0)).rgb;
    vec3 c1 = texture(u_tex0, clamp(uv + warp * 1.8 + vec2(0.004, -0.004), 0.0, 1.0)).rgb;
    vec3 paint = mix(c0, c1, 0.35);
    float edge = length(c0 - c1);
    paint -= vec3(edge * 0.55 * amt);
    float paper = 0.93 + 0.14 * fbm(uv * 48.0);
    paint = mix(texture(u_tex0, uv).rgb, paint * paper, clamp(amt, 0.0, 1.0));
    fragColor = vec4(clamp(paint, 0.0, 1.0), 1.0);
}
