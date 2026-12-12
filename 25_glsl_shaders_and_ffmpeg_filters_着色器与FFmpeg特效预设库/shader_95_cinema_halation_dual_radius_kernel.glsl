#version 300 es
precision highp float;

// ============================================================================
// SHADER_95: Cinema Halation Dual-Radius Emulsion Kernel (35mm 电影胶片双半径红晕)
// Algorithm: Physically inspired Kodak Vision3 film-base anti-halation bleed:
//            1) Extracts super-threshold specular light in linearized Rec.709;
//            2) Evaluates a dual-radius isotropic ring kernel: a tight inner
//               orange-amber core (`r1`) plus a wide outer crimson scatter halo
//               (`r2`) mimicking back-reflected red-sensitive emulsion exposure;
//            3) Composites back via filmic screen-like tone rolloff so highlights
//               bloom warmly around high-contrast edges without harsh clipping.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_threshold      - Highlight halation trigger luma, 0.4..0.95 (默认 0.68)
//   u_inner_radius   - Tight inner core scatter px, 1.0..12.0 (默认 4.5)
//   u_outer_radius   - Wide crimson scatter radius px, 6.0..36.0 (默认 16.0)
//   u_intensity      - Halation optical bleed gain, 0.0..2.0 (默认 0.88)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_threshold;
uniform float u_inner_radius;
uniform float u_outer_radius;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

vec3 extractSpec(vec2 uv, vec2 texel, float thresh) {
    vec3 c = texture(u_tex, clamp(uv, texel, 1.0 - texel)).rgb;
    vec3 lin = pow(max(c, 0.0), vec3(2.2));
    float lum = dot(lin, vec3(0.2126, 0.7152, 0.0722));
    float gate = smoothstep(thresh, min(1.0, thresh + 0.25), pow(lum, 1.0 / 2.2));
    return lin * gate;
}

vec3 ringBlur(vec2 uv, vec2 texel, float rPx, float thresh) {
    vec3 acc = vec3(0.0);
    const int N = 12;
    for (int i = 0; i < N; i++) {
        float a = float(i) * (6.2831853 / float(N));
        vec2 off = vec2(cos(a), sin(a)) * rPx * texel;
        acc += extractSpec(uv + off, texel, thresh);
    }
    return acc / float(N);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float thresh = clamp(u_threshold > 0.0 ? u_threshold : 0.68, 0.35, 0.96);
    float rIn    = clamp(u_inner_radius > 0.0 ? u_inner_radius : 4.5, 1.0, 14.0);
    float rOut   = clamp(u_outer_radius > 0.0 ? u_outer_radius : 16.0, 5.0, 42.0);
    float inten  = clamp(u_intensity >= 0.0 ? u_intensity : 0.88, 0.0, 2.2);

    vec4 src = texture(u_tex, v_uv);
    vec3 baseLin = pow(max(src.rgb, 0.0), vec3(2.2));

    // Dual-radius scatter (tight amber inner bleed + broad deep-red base reflection)
    vec3 innerScatter = ringBlur(v_uv, texel, rIn, thresh);
    vec3 outerScatter = ringBlur(v_uv, texel, rOut, thresh);

    // Subtle emulsion flicker breath
    float pulse = 1.0 + 0.015 * sin(u_time * 5.0);
    vec3 halation = (innerScatter * vec3(1.00, 0.42, 0.10) * 0.58
                   + outerScatter * vec3(0.95, 0.14, 0.03) * 0.85) * inten * pulse;

    // Filmic screen-weighted addition in linear light
    vec3 combined = baseLin + halation * (1.0 - baseLin * 0.55);
    vec3 outRgb = pow(clamp(combined, 0.0, 1.0), vec3(1.0 / 2.2));

    fragColor = vec4(outRgb, src.a);
}
