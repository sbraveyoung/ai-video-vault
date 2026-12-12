#version 300 es
precision highp float;

// ============================================================================
// SHADER_43: Water-Surface Ripple Caustic Reflection (水面涟漪焦散折射反射)
// Algorithm: 5-component directional + concentric wave interference heightfield,
//            analytic gradient surface normals, Schlick Fresnel grazing glint,
//            and curvature-derived underwater caustic network projection.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_wave_amp    - Refractive displacement amplitude, 0.0..0.04 (默认 0.014)
//   u_wave_freq   - Spatial ripple wave frequency, 4.0..30.0 (默认 13.0)
//   u_caustic_mix - Caustic light mesh intensity, 0.0..1.0 (默认 0.42)
//   u_speed       - Wave propagation phase velocity, 0.2..3.0 (默认 1.25)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_wave_amp;
uniform float u_wave_freq;
uniform float u_caustic_mix;
uniform float u_speed;

in vec2 v_uv;
out vec4 fragColor;

// Superposition of 4 oblique trochoidal wave trains + 2 radial ripple sources
float waterHeight(vec2 p, float freq, float t) {
    float h = 0.0;
    h += 0.34 * sin(dot(p, vec2( 0.86,  0.51)) * freq * 1.00 - t * 2.1);
    h += 0.26 * sin(dot(p, vec2(-0.62,  0.78)) * freq * 1.37 - t * 2.6 + 1.3);
    h += 0.18 * sin(dot(p, vec2( 0.28, -0.96)) * freq * 2.05 - t * 3.3 + 2.7);
    h += 0.12 * sin(dot(p, vec2(-0.94, -0.34)) * freq * 2.83 - t * 4.1 + 0.8);

    float d1 = length(p - vec2(0.32, 0.42));
    float d2 = length(p - vec2(0.76, 0.64));
    h += 0.20 * sin(d1 * freq * 2.6 - t * 3.8) * exp(-d1 * 2.2);
    h += 0.16 * sin(d2 * freq * 3.1 - t * 4.4 + 1.9) * exp(-d2 * 2.6);
    return h;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;

    float amp = clamp(u_wave_amp > 0.0 ? u_wave_amp : 0.014, 0.0, 0.06);
    float freq = clamp(u_wave_freq > 0.0 ? u_wave_freq : 13.0, 3.0, 40.0);
    float caustMix = clamp(u_caustic_mix >= 0.0 ? u_caustic_mix : 0.42, 0.0, 1.2);
    float spd = clamp(u_speed > 0.0 ? u_speed : 1.25, 0.1, 4.0);

    vec2 p = vec2(v_uv.x * aspect, v_uv.y);
    float t = u_time * spd;
    float eps = 0.004;

    // Central finite differences yield surface normal and discrete Laplacian (focusing)
    float hC = waterHeight(p, freq, t);
    float hL = waterHeight(p - vec2(eps, 0.0), freq, t);
    float hR = waterHeight(p + vec2(eps, 0.0), freq, t);
    float hD = waterHeight(p - vec2(0.0, eps), freq, t);
    float hU = waterHeight(p + vec2(0.0, eps), freq, t);

    vec2 grad = vec2(hR - hL, hU - hD) / (2.0 * eps);
    float laplacian = (hL + hR + hD + hU - 4.0 * hC) / (eps * eps);

    // Refracted chromatic sampling via water surface slope
    vec2 refrOff = vec2(grad.x / aspect, grad.y) * (amp * 0.08);
    float r = texture(u_tex, clamp(v_uv + refrOff * 1.12, 0.0, 1.0)).r;
    vec4  g = texture(u_tex, clamp(v_uv + refrOff,        0.0, 1.0));
    float b = texture(u_tex, clamp(v_uv + refrOff * 0.88, 0.0, 1.0)).b;
    vec3 col = vec3(r, g.g, b);

    // Focusing convergence (negative Laplacian of convex wave crests) forms caustic webs
    float causticFocus = pow(clamp(-laplacian * 0.0022, 0.0, 1.0), 2.1);
    float causticSecondary = pow(clamp(abs(hR - hL) * 0.45 * abs(hU - hD), 0.0, 1.0), 1.6);
    float caustic = clamp(causticFocus * 0.95 + causticSecondary * 0.35, 0.0, 1.0);

    // Schlick Fresnel specular highlight from oblique sky/sun light
    vec3 N = normalize(vec3(-grad * 0.06, 1.0));
    vec3 V = vec3(0.0, 0.0, 1.0);
    vec3 L = normalize(vec3(0.35, 0.62, 0.70));
    vec3 H = normalize(V + L);
    float fresnel = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
    float spec = pow(max(dot(N, H), 0.0), 48.0);

    vec3 aquaTint = vec3(0.58, 0.94, 1.0);
    col += aquaTint * caustic * caustMix * 0.72;
    col += vec3(0.85, 0.96, 1.0) * (spec * 0.45 + fresnel * 0.25) * caustMix;

    fragColor = vec4(clamp(col, 0.0, 1.0), g.a);
}
