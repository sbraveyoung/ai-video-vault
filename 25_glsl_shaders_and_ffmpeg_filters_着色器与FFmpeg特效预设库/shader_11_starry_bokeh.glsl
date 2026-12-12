#version 300 es
precision highp float;

// ============================================================================
// SHADER_11: Starry Lens Bokeh Overlay (星芒光斑散景虚化叠加)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float hash21(vec2 p) {
    p = fract(p * vec2(234.34, 435.345));
    p += dot(p, p + 34.23);
    return fract(p.x * p.y);
}

vec3 bokehLayer(vec2 uv, float scale, float speed) {
    vec2 gv = fract(uv * scale) - 0.5;
    vec2 id = floor(uv * scale);
    vec3 acc = vec3(0.0);
    for (int y = -1; y <= 1; y++) {
        for (int x = -1; x <= 1; x++) {
            vec2 off = vec2(float(x), float(y));
            vec2 cid = id + off;
            float n = hash21(cid);
            if (n > 0.62) {
                vec2 pos = off + vec2(
                    sin(u_time * speed + n * 19.0) * 0.32,
                    cos(u_time * speed * 0.8 + n * 31.0) * 0.32
                );
                float d = length(gv - pos);
                float rad = 0.08 + 0.16 * fract(n * 17.3);
                float disc = smoothstep(rad, rad * 0.65, d) * (0.45 + 0.55 * smoothstep(rad * 0.2, rad * 0.9, d));
                float glint = exp(-d * 18.0) * (0.5 + 0.5 * sin(u_time * 4.0 + n * 40.0));
                vec3 tint = mix(vec3(1.0, 0.82, 0.45), vec3(0.45, 0.82, 1.0), fract(n * 9.1));
                acc += tint * (disc * 0.42 + glint * 0.7);
            }
        }
    }
    return acc;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 asp = vec2(u_resolution.x / u_resolution.y, 1.0);
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec3 b = bokehLayer(uv * asp, 5.0, 0.55) + bokehLayer(uv * asp + vec2(1.7, 0.8), 9.0, 0.85) * 0.65;
    fragColor = vec4(clamp(src + b * amt, 0.0, 1.0), 1.0);
}
