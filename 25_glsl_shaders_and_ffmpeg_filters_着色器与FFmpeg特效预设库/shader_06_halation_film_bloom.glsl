#version 300 es
precision highp float;

// ============================================================================
// SHADER_06: 35mm Film Halation Bloom (35mm胶片红橙高光光晕扩散)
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
    vec2 px = 1.0 / u_resolution.xy;
    vec4 src = texture(u_tex0, uv);
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec3 halo = vec3(0.0);
    float wSum = 0.0;
    for (int x = -3; x <= 3; x++) {
        for (int y = -3; y <= 3; y++) {
            vec2 o = vec2(float(x), float(y));
            float w = exp(-0.18 * dot(o, o));
            vec3 s = texture(u_tex0, clamp(uv + o * px * 5.0, 0.0, 1.0)).rgb;
            float hi = smoothstep(0.68, 1.0, luma(s));
            halo += s * hi * w;
            wSum += w;
        }
    }
    halo /= max(wSum, 0.0001);
    vec3 halationTint = vec3(1.0, 0.28, 0.08);
    vec3 col = src.rgb + halo * halationTint * (1.35 * amt);
    col = col / (1.0 + col * 0.15 * amt);
    fragColor = vec4(clamp(col, 0.0, 1.0), src.a);
}
