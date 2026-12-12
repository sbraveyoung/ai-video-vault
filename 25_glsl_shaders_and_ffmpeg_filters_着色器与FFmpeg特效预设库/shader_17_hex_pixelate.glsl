#version 300 es
precision highp float;

// ============================================================================
// SHADER_17: Hexagonal Honeycomb Pixelate (六边形蜂窝几何像素化)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

vec2 hexCenter(vec2 p) {
    vec2 r = vec2(1.0, 1.7320508);
    vec2 h = r * 0.5;
    vec2 a = mod(p, r) - h;
    vec2 b = mod(p - h, r) - h;
    vec2 gv = dot(a, a) < dot(b, b) ? a : b;
    return p - gv;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.05, 2.0);
    float cells = mix(110.0, 22.0, clamp(amt * 0.65, 0.0, 1.0));
    vec2 asp = vec2(u_resolution.x / u_resolution.y, 1.0);
    vec2 p = uv * asp * cells;
    vec2 hc = hexCenter(p);
    vec2 sampleUv = clamp((hc / cells) / asp, 0.0, 1.0);
    vec2 d = abs(p - hc);
    float hexDist = max(d.x, dot(d, vec2(0.5, 0.8660254)));
    float bevel = 1.0 - smoothstep(0.42, 0.50, hexDist) * 0.28;
    vec3 col = texture(u_tex0, sampleUv).rgb * bevel;
    fragColor = vec4(col, 1.0);
}
