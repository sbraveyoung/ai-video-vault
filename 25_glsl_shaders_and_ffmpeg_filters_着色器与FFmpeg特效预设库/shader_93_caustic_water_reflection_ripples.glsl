#version 300 es
precision highp float;

// ============================================================================
// SHADER_93: Caustic Water Reflection Ripples (水波焦散折射与镜面涟漪)
// Algorithm: Multi-directional Gerstner-inspired capillary wave surface shader:
//            1) Evaluates analytical heightfield derivatives across 5 crossed
//               wave trains to compute smooth refracted UV normals;
//            2) Computes convergent caustic light-sheet intensity from second-
//               order surface curvature (Laplacian focus ridges);
//            3) Blends chromatic Fresnel aqua shimmer over displaced source.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_wave_scale     - Spatial wave frequency, 4.0..30.0 (默认 12.0)
//   u_refract        - UV refractive displacement strength, 0.0..0.06 (默认 0.018)
//   u_caustic        - Additive caustic highlight strength, 0.0..1.2 (默认 0.42)
//   u_speed          - Ripple animation speed multiplier, 0.0..3.0 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_wave_scale;
uniform float u_refract;
uniform float u_caustic;
uniform float u_speed;

in vec2 v_uv;
out vec4 fragColor;

// Analytical multi-wave height + surface gradient (dx, dy) + curvature
vec4 waterWaveField(vec2 p, float t) {
    float h = 0.0;
    vec2 grad = vec2(0.0);
    float lap = 0.0;

    vec2 dirs[5] = vec2[5](
        vec2( 0.92,  0.39),
        vec2(-0.68,  0.73),
        vec2( 0.34, -0.94),
        vec2(-0.88, -0.47),
        vec2( 0.55,  0.83)
    );
    float freqs[5] = float[5](1.0, 1.48, 2.12, 2.85, 3.65);
    float amps[5]  = float[5](0.36, 0.28, 0.18, 0.12, 0.08);

    for (int i = 0; i < 5; i++) {
        float w = freqs[i];
        float a = amps[i];
        vec2 d = dirs[i];
        float ph = dot(p, d) * w + t * (1.2 + float(i) * 0.37);
        float s = sin(ph);
        float c = cos(ph);
        h += a * s;
        grad += d * (a * w * c);
        lap += -a * w * w * s;
    }
    return vec4(h, grad.x, grad.y, lap);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec2 texel = 1.0 / res;

    float wScale  = clamp(u_wave_scale > 0.0 ? u_wave_scale : 12.0, 3.0, 36.0);
    float refract = clamp(u_refract >= 0.0 ? u_refract : 0.018, 0.0, 0.08);
    float caustic = clamp(u_caustic >= 0.0 ? u_caustic : 0.42, 0.0, 1.5);
    float spd     = clamp(u_speed >= 0.0 ? u_speed : 1.0, 0.0, 4.0);

    vec2 p = (v_uv - 0.5) * vec2(aspect, 1.0) * wScale;
    vec4 wf = waterWaveField(p, u_time * spd);
    vec2 normal2 = wf.yz;

    // Subtle chromatic dispersion across R/G/B refracted water rays
    vec2 uvR = clamp(v_uv + normal2 * refract * 1.08, texel, 1.0 - texel);
    vec2 uvG = clamp(v_uv + normal2 * refract * 1.00, texel, 1.0 - texel);
    vec2 uvB = clamp(v_uv + normal2 * refract * 0.92, texel, 1.0 - texel);

    vec3 baseRgb = vec3(
        texture(u_tex, uvR).r,
        texture(u_tex, uvG).g,
        texture(u_tex, uvB).b
    );

    // Positive curvature focuses parallel rays into bright caustic filaments
    float caustFocus = pow(clamp(wf.w * 0.22 + 0.18, 0.0, 1.0), 3.4);
    float fresnel = clamp(dot(normal2, normal2) * 0.14, 0.0, 0.35);

    vec3 aquaTint = vec3(0.68, 0.94, 1.0);
    vec3 outRgb = baseRgb * (1.0 - fresnel * 0.25)
                + aquaTint * (caustFocus * caustic + fresnel * 0.22);

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), texture(u_tex, uvG).a);
}
