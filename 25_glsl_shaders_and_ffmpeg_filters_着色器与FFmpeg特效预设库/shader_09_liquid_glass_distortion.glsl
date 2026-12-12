#version 300 es
precision highp float;

// ============================================================================
// SHADER_09: Liquid Glass Refraction (液态水波玻璃折射畸变)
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
    vec2 p = uv * 6.0;
    float w1 = sin(p.x * 1.4 + u_time * 1.7) * cos(p.y * 1.3 - u_time * 1.2);
    float w2 = cos((p.x + p.y) * 1.1 - u_time * 2.1);
    vec2 grad = vec2(w1 + w2 * 0.5, w1 - w2 * 0.5);
    vec2 refUv = clamp(uv + grad * 0.022 * amt, 0.0, 1.0);
    vec3 col;
    col.r = texture(u_tex0, clamp(refUv + vec2(0.003, 0.0) * amt, 0.0, 1.0)).r;
    col.g = texture(u_tex0, refUv).g;
    col.b = texture(u_tex0, clamp(refUv - vec2(0.003, 0.0) * amt, 0.0, 1.0)).b;
    float spec = pow(clamp(dot(normalize(vec3(grad, 1.0)), normalize(vec3(0.4, 0.6, 0.8))), 0.0, 1.0), 18.0);
    col += vec3(0.75, 0.90, 1.0) * spec * 0.28 * amt;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
