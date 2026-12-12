#version 300 es
precision highp float;

// ============================================================================
// SHADER_20: Crystalline Frost Freeze Matte (冰晶寒霜边缘冻结遮罩)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

vec2 hash22(vec2 p) {
    p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
    return fract(sin(p) * 43758.5453);
}

float voronoi(vec2 x) {
    vec2 n = floor(x);
    vec2 f = fract(x);
    float md = 8.0;
    for (int j = -1; j <= 1; j++) {
        for (int i = -1; i <= 1; i++) {
            vec2 g = vec2(float(i), float(j));
            vec2 o = hash22(n + g);
            vec2 r = g + o - f;
            md = min(md, dot(r, r));
        }
    }
    return sqrt(md);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 1.5);
    float edgeDist = length((uv - 0.5) * vec2(1.15, 1.0));
    float crystal = voronoi(uv * 16.0) * 0.6 + voronoi(uv * 34.0) * 0.4;
    float frostMask = smoothstep(0.75 - amt * 0.55, 0.95 - amt * 0.32, edgeDist + crystal * 0.28);
    vec2 refractUv = clamp(uv + vec2(crystal - 0.5) * 0.024 * frostMask, 0.0, 1.0);
    vec3 src = texture(u_tex0, refractUv).rgb;
    vec3 ice = vec3(0.76, 0.91, 1.0) * (0.85 + 0.25 * crystal);
    float sparkle = pow(clamp(1.0 - crystal, 0.0, 1.0), 8.0) * (0.6 + 0.4 * sin(u_time * 3.0 + uv.x * 20.0));
    vec3 col = mix(src, mix(src, ice, 0.68) + vec3(sparkle * 0.45), frostMask);
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
