#version 300 es
precision highp float;

// ============================================================================
// SHADER_68: Underwater Volumetric Caustics & Depth Fog (水下体积焦散深海雾)
// Algorithm: Procedural dual-layer refractive water-surface caustic lattice
//            using iterative wave-phase folding, coupled with Beer-Lambert
//            wavelength-dependent depth absorption (strong red attenuation,
//            luminous cyan-emerald transmission), gentle water refraction sway,
//            and volumetric sunlit god-ray shafts from above.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_caustic_str - Refracted caustic web brightness, 0.0..1.2 (默认 0.48)
//   u_depth_fog   - Oceanic blue-teal scattering fog density, 0.0..1.0 (默认 0.42)
//   u_refract_px  - Subtle underwater current UV warp in px, 0.0..14.0 (默认 4.2)
//   u_flow_speed  - Surface wave animation velocity, 0.1..2.5 (默认 0.65)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_caustic_str;
uniform float u_depth_fog;
uniform float u_refract_px;
uniform float u_flow_speed;

in vec2 v_uv;
out vec4 fragColor;

// Iterative interference caustic pattern producing crisp bright filaments & dark cells
float causticPattern(vec2 uv, float t) {
    vec2 p = mod(uv * 6.2831853, 6.2831853) - 250.0;
    vec2 i = p;
    float accum = 1.0;
    const float inten = 0.0055;

    for (int n = 0; n < 4; ++n) {
        float timeStep = t * (1.0 - (3.2 / float(n + 1)));
        i = p + vec2(
            cos(timeStep - i.x) + sin(timeStep + i.y),
            sin(timeStep - i.y) + cos(timeStep + i.x)
        );
        float denom = length(vec2(
            p.x / (sin(i.x + timeStep) / inten),
            p.y / (cos(i.y + timeStep) / inten)
        ));
        accum += 1.0 / max(denom, 0.001);
    }
    accum /= 4.0;
    accum = 1.17 - pow(accum, 1.42);
    return clamp(pow(abs(accum), 7.5), 0.0, 1.5);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    float aspect = res.x / res.y;

    float caustStr = clamp(u_caustic_str >= 0.0 ? u_caustic_str : 0.48, 0.0, 1.5);
    float fogAmt = clamp(u_depth_fog >= 0.0 ? u_depth_fog : 0.42, 0.0, 1.0);
    float refractPx = clamp(u_refract_px >= 0.0 ? u_refract_px : 4.2, 0.0, 20.0);
    float flowSpd = clamp(u_flow_speed > 0.0 ? u_flow_speed : 0.65, 0.05, 3.0);

    float t = u_time * flowSpd;

    // Gentle dual-frequency underwater current refraction warp
    vec2 waveOffset = vec2(
        sin(v_uv.y * 14.0 + t * 1.7) * cos(v_uv.x * 8.0 - t * 1.1),
        cos(v_uv.x * 12.0 + t * 1.3) * sin(v_uv.y * 9.0 + t * 0.9)
    ) * refractPx * texel;

    vec2 refractedUv = clamp(v_uv + waveOffset, texel, 1.0 - texel);
    vec4 src = texture(u_tex, refractedUv);

    // Beer-Lambert spectral absorption in seawater (Red drops fastest, Blue-Green penetrates)
    float depthFactor = mix(0.28, 1.0, 1.0 - v_uv.y) * (0.45 + 0.55 * fogAmt);
    vec3 absorptionCoeff = vec3(1.18, 0.32, 0.16);
    vec3 transmittance = exp(-absorptionCoeff * depthFactor);
    vec3 underwaterRgb = src.rgb * transmittance;

    // Dual-scale perspective-projected sunlit caustic web (brighter near upper water surface)
    vec2 caustUv = vec2((v_uv.x - 0.5) * aspect, v_uv.y);
    float cLayer1 = causticPattern(caustUv * 0.85 + vec2(t * 0.04, 0.0), t * 0.72);
    float cLayer2 = causticPattern(caustUv * 1.35 - vec2(0.0, t * 0.03) + 1.9, t * 0.55);
    float causticNet = (cLayer1 * 0.65 + cLayer2 * 0.45);
    float surfaceAtten = smoothstep(0.0, 0.92, v_uv.y);

    // Diagonal volumetric god-rays penetrating downward from the ocean surface
    float rayAngle = caustUv.x * 5.2 + (1.0 - v_uv.y) * 2.1;
    float rays = 0.5 + 0.5 * sin(rayAngle * 3.1 + t * 0.8) * cos(rayAngle * 1.7 - t * 0.5);
    rays = pow(clamp(rays, 0.0, 1.0), 3.0) * smoothstep(0.15, 1.0, v_uv.y);

    // Scatter caustics more strongly across illuminated surfaces than pitch-black void
    float srcLuma = dot(src.rgb, vec3(0.2126, 0.7152, 0.0722));
    vec3 causticTint = vec3(0.38, 0.96, 1.00);
    vec3 godRayTint = vec3(0.26, 0.78, 0.88);
    underwaterRgb += causticTint * causticNet * caustStr * (0.35 + 0.65 * srcLuma) * (0.35 + 0.65 * surfaceAtten);
    underwaterRgb += godRayTint * rays * caustStr * 0.24;

    // Exponential deep-sea scattering fog color blending toward lower depth
    vec3 deepFogCol = mix(vec3(0.015, 0.145, 0.235), vec3(0.04, 0.34, 0.44), v_uv.y);
    float fogWeight = clamp(fogAmt * (0.20 + 0.48 * (1.0 - v_uv.y)), 0.0, 0.72);
    vec3 outRgb = mix(underwaterRgb, deepFogCol, fogWeight);

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
