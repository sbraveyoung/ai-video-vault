#version 300 es
precision highp float;

// ============================================================================
// SHADER_45: Volumetric Crepuscular God-Rays Scatter (体积丁达尔耶稣光散射)
// Algorithm: Screen-space radial volumetric light scattering (Mitchell / GPU
//            Gems 3) marching 28 steps toward configurable light coordinates
//            with Beer-Lambert exponential decay and high-luma occlusion mask.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_light_x    - Light source horizontal UV origin, 0.0..1.0 (默认 0.50)
//   u_light_y    - Light source vertical UV origin, 0.0..1.0 (默认 0.78)
//   u_density    - Ray march step stretch density, 0.3..1.4 (默认 0.88)
//   u_decay      - Per-step exponential attenuation, 0.85..0.99 (默认 0.945)
//   u_exposure   - Additive volumetric beam exposure, 0.0..1.5 (默认 0.55)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_light_x;
uniform float u_light_y;
uniform float u_density;
uniform float u_decay;
uniform float u_exposure;

in vec2 v_uv;
out vec4 fragColor;

float hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec4 src = texture(u_tex, v_uv);

    float lx = clamp(u_light_x > 0.0 ? u_light_x : 0.50, 0.0, 1.0);
    float ly = clamp(u_light_y > 0.0 ? u_light_y : 0.78, 0.0, 1.0);
    float density = clamp(u_density > 0.0 ? u_density : 0.88, 0.2, 1.6);
    float decay = clamp(u_decay > 0.0 ? u_decay : 0.945, 0.80, 0.995);
    float exposure = clamp(u_exposure >= 0.0 ? u_exposure : 0.55, 0.0, 2.0);

    // Subtle atmospheric sun drift to breathe life into static scenes
    vec2 lightPos = vec2(lx + 0.015 * sin(u_time * 0.35), ly + 0.008 * cos(u_time * 0.27));

    const int STEPS = 28;
    vec2 rayVec = (v_uv - lightPos);
    vec2 stepDelta = rayVec * (density / float(STEPS));

    // Per-pixel start jitter suppresses concentric banding along rays
    float jitter = hash12(gl_FragCoord.xy + fract(u_time) * 31.0);
    vec2 marchUv = v_uv - stepDelta * jitter;

    float illuminationDecay = 1.0;
    vec3 scatterAccum = vec3(0.0);

    for (int i = 0; i < STEPS; i++) {
        marchUv -= stepDelta;
        vec3 s = texture(u_tex, clamp(marchUv, 0.0, 1.0)).rgb;

        // High-pass occlusion gate isolates bright sky gaps / specular openings
        float luma = dot(s, vec3(0.2126, 0.7152, 0.0722));
        float emitter = smoothstep(0.56, 0.96, luma);

        // Distance attenuation from light center enhances near-source glow
        vec2 dLight = (marchUv - lightPos) * vec2(aspect, 1.0);
        float radialFalloff = exp(-dot(dLight, dLight) * 1.85);

        scatterAccum += s * emitter * (0.45 + 0.55 * radialFalloff) * illuminationDecay;
        illuminationDecay *= decay;
    }

    vec3 shafts = (scatterAccum / float(STEPS)) * exposure * 2.6;

    // Warm golden Mie forward-scattering color tint
    vec3 mieTint = vec3(1.08, 0.96, 0.78);
    vec3 combined = src.rgb + shafts * mieTint;

    // Gentle filmic tone curve protects bright shaft cores from clipping
    combined = combined / (vec3(1.0) + max(combined - vec3(0.92), vec3(0.0)) * 0.45);
    fragColor = vec4(clamp(combined, 0.0, 1.0), src.a);
}
