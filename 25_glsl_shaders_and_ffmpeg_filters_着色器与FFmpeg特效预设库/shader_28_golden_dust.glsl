#version 300 es
precision highp float;

// ============================================================================
// SHADER_28: Floating Golden Dust Motes (鎏金微尘粒子飘浮叠层)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float hash21(vec2 p) {
    p = fract(p * vec2(127.34, 311.71));
    p += dot(p, p + 34.53);
    return fract(p.x * p.y);
}

float dustLayer(vec2 uv, float scale, float speed) {
    vec2 p = uv * scale + vec2(u_time * speed * 0.3, -u_time * speed);
    vec2 id = floor(p);
    vec2 gv = fract(p) - 0.5;
    float n = hash21(id);
    if (n < 0.72) return 0.0;
    vec2 pos = vec2(sin(u_time + n * 25.0), cos(u_time * 0.8 + n * 17.0)) * 0.3;
    float d = length(gv - pos);
    float twinkle = 0.55 + 0.45 * sin(u_time * 3.8 + n * 60.0);
    return smoothstep(0.14, 0.01, d) * twinkle;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 asp = vec2(u_resolution.x / u_resolution.y, 1.0);
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 2.0);
    float d = dustLayer(uv * asp, 14.0, 0.25)
            + dustLayer(uv * asp + vec2(4.2, 1.9), 24.0, 0.16) * 0.75
            + dustLayer(uv * asp + vec2(9.1, 6.4), 38.0, 0.10) * 0.5;
    vec3 gold = vec3(1.0, 0.84, 0.42);
    fragColor = vec4(clamp(src + gold * d * 0.95 * amt, 0.0, 1.0), 1.0);
}
