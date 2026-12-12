#version 300 es
precision highp float;

// ============================================================================
// SHADER_14: Rain Droplets on Camera Lens (镜头雨滴滑落折射滤镜)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

vec2 dropLayer(vec2 uv, float t) {
    vec2 aspect = vec2(2.0, 1.0);
    vec2 st = uv * aspect;
    st.y += t * 0.22;
    vec2 id = floor(st);
    vec2 gv = fract(st) - 0.5;
    float n = hash21(id);
    t += n * 6.2831;
    float w = uv.y * 10.0;
    float x = (n - 0.5) * 0.72;
    x += (0.4 - abs(x)) * sin(3.0 * w) * pow(sin(w), 6.0) * 0.45;
    float y = -sin(t + sin(t + sin(t) * 0.5)) * 0.42;
    y -= (gv.x - x) * (gv.x - x);
    vec2 dropPos = (gv - vec2(x, y)) / aspect;
    float drop = smoothstep(0.055, 0.025, length(dropPos));
    vec2 trailPos = (gv - vec2(x, t * 0.22)) / aspect;
    trailPos.y = (fract(trailPos.y * 8.0) - 0.5) / 8.0;
    float trail = smoothstep(0.028, 0.01, length(trailPos));
    float fogTrail = smoothstep(-0.04, 0.04, dropPos.y) * smoothstep(0.45, y, gv.y);
    return dropPos * drop * 2.4 + trailPos * trail * fogTrail * 0.8;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 d = dropLayer(uv * 5.0, u_time * 0.9) + dropLayer(uv * 9.0 + vec2(3.1, 1.7), u_time * 1.15) * 0.65;
    vec3 col = texture(u_tex0, clamp(uv - d * 0.45 * amt, 0.0, 1.0)).rgb;
    float highlight = clamp(length(d) * 5.5, 0.0, 1.0);
    col += vec3(0.75, 0.86, 1.0) * highlight * 0.16 * amt;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
