#version 300 es
precision highp float;

// ============================================================================
// SHADER_22: Cyberpunk Neon Edge Glow (赛博霓虹轮廓高光描边)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float luma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 px = 1.5 / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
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
    float edge = smoothstep(0.10, 0.48, sqrt(gx * gx + gy * gy));
    vec3 neon = mix(vec3(0.05, 0.92, 1.0), vec3(1.0, 0.16, 0.72), 0.5 + 0.5 * sin(uv.x * 5.0 - u_time * 2.2));
    vec3 src = texture(u_tex0, uv).rgb;
    vec3 col = src * (1.0 - 0.35 * clamp(amt, 0.0, 1.0)) + neon * edge * 1.65 * amt;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
