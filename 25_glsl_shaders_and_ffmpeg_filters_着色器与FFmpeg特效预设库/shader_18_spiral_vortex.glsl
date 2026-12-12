#version 300 es
precision highp float;

// ============================================================================
// SHADER_18: Spiral Energy Vortex Warp (螺旋旋涡时空扭曲滤镜)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 p = uv - 0.5;
    float r = length(p);
    float swirl = (1.0 - smoothstep(0.0, 0.68, r)) * 3.8 * amt;
    float a = swirl + sin(u_time * 1.2) * 0.35 * amt * (1.0 - r);
    float cs = cos(a);
    float sn = sin(a);
    vec2 rp = mat2(cs, -sn, sn, cs) * p + 0.5;
    vec3 col = texture(u_tex0, clamp(rp, 0.0, 1.0)).rgb;
    float ring = exp(-abs(r - 0.28) * 18.0) * 0.22 * amt;
    col += vec3(0.35, 0.72, 1.0) * ring;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
