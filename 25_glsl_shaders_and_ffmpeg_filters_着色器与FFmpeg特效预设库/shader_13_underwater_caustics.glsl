#version 300 es
precision highp float;

// ============================================================================
// SHADER_13: Underwater Light Caustics (深海焦散水波光网折射)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float causticPattern(vec2 p, float t) {
    vec2 i = p;
    float c = 1.0;
    float inten = 0.05;
    for (int n = 0; n < 4; n++) {
        float fn = float(n + 1);
        float tt = t * (1.0 - 2.6 / fn);
        i = p + vec2(
            cos(tt - i.x) + sin(tt + i.y),
            sin(tt - i.y) + cos(tt + i.x)
        );
        c += 1.0 / max(length(vec2(p.x / (sin(i.x + tt) / inten), p.y / (cos(i.y + tt) / inten))), 0.001);
    }
    c /= 4.0;
    c = 1.15 - pow(c, 1.4);
    return pow(clamp(abs(c), 0.0, 1.0), 6.0);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 p = uv * 5.2;
    float c = causticPattern(p, u_time * 0.65);
    vec2 warp = vec2(sin(uv.y * 16.0 + u_time * 2.0), cos(uv.x * 16.0 - u_time * 1.8)) * 0.006 * amt;
    vec3 src = texture(u_tex0, clamp(uv + warp, 0.0, 1.0)).rgb;
    vec3 tint = src * mix(vec3(1.0), vec3(0.74, 0.94, 1.05), 0.55 * clamp(amt, 0.0, 1.0));
    vec3 col = tint + vec3(0.32, 0.88, 1.0) * c * 0.65 * amt;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
