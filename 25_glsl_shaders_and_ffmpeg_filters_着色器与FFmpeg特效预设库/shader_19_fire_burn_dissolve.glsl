#version 300 es
precision highp float;

// ============================================================================
// SHADER_19: Fire Ember Burn Dissolve (烈焰燃烧余烬溶解遮罩)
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
        p *= 2.03;
        a *= 0.5;
    }
    return v;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec4 src = texture(u_tex0, uv);
    float progress = clamp(u_intensity, 0.0, 1.0);
    float n = fbm(uv * 5.5 + vec2(0.0, -u_time * 0.45));
    float field = mix(n, uv.y * 0.55 + n * 0.45, 0.45);
    float alpha = smoothstep(progress - 0.04, progress + 0.04, field);
    float ember = smoothstep(progress - 0.08, progress + 0.01, field) * (1.0 - smoothstep(progress + 0.01, progress + 0.11, field));
    vec3 flame = mix(vec3(1.0, 0.18, 0.02), vec3(1.0, 0.88, 0.25), clamp(ember * 1.4, 0.0, 1.0));
    vec3 charEdge = src.rgb * smoothstep(progress + 0.02, progress + 0.16, field);
    vec3 col = charEdge * alpha + flame * ember * 2.1;
    fragColor = vec4(clamp(col, 0.0, 1.0), max(alpha, ember));
}
