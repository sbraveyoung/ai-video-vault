#version 300 es
precision highp float;

// ============================================================================
// SHADER_27: Volumetric Drifting Fog (体积晨雾丁达尔光柱叠层)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float hash21(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
        mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
        f.y
    );
}

float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 5; i++) {
        v += a * noise(p);
        p *= 2.02;
        a *= 0.5;
    }
    return v;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 1.5);
    float fog1 = fbm(vec2(uv.x * 3.0 + u_time * 0.08, uv.y * 2.4));
    float fog2 = fbm(vec2(uv.x * 5.2 - u_time * 0.05, uv.y * 4.0 + 3.1));
    float shafts = pow(0.5 + 0.5 * sin((uv.x + uv.y * 0.35) * 14.0 + u_time * 0.3), 3.0) * smoothstep(0.1, 0.95, uv.y);
    float density = clamp((fog1 * 0.6 + fog2 * 0.4) * (1.15 - uv.y * 0.55) + shafts * 0.28, 0.0, 1.0);
    vec3 fogColor = mix(vec3(0.68, 0.78, 0.88), vec3(1.0, 0.93, 0.80), shafts);
    vec3 col = mix(src, fogColor, density * 0.52 * clamp(amt, 0.0, 1.0));
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
