#version 300 es
precision highp float;

// ============================================================================
// SHADER_64: Dynamic Chromatic Prism Edge Dispersion (动态棱镜边缘光谱色散)
// Algorithm: Multi-wavelength 7-band spectral dispersion inspired by flint-glass
//            refraction prisms. Integrates Cauchy dispersion curve across 7
//            wavelengths (violet -> cyan -> emerald -> yellow -> crimson) driven
//            by radial lens eccentricity and local Sobel gradient magnitude so
//            crisp silhouettes exhibit luminous rainbow fringes while smooth
//            regions remain clean.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_dispersion - Peak prism offset in pixels, 1.0..24.0 (默认 9.5)
//   u_edge_bias  - Weighting toward high-contrast edges vs global, 0.0..1.0 (默认 0.65)
//   u_spin_speed - Subtle prism axis oscillation speed in rad/s, 0.0..3.0 (默认 0.45)
//   u_saturation - Spectral fringe chroma saturation boost, 0.5..1.8 (默认 1.25)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_dispersion;
uniform float u_edge_bias;
uniform float u_spin_speed;
uniform float u_saturation;

in vec2 v_uv;
out vec4 fragColor;

// Spectral sensitivity weights for 7 evenly spaced visible-spectrum bands
vec3 spectralWeight(int idx) {
    if (idx == 0) return vec3(0.55, 0.05, 0.95); // Deep Violet
    if (idx == 1) return vec3(0.10, 0.38, 1.00); // Royal Blue
    if (idx == 2) return vec3(0.05, 0.85, 0.85); // Cyan
    if (idx == 3) return vec3(0.18, 1.00, 0.25); // Emerald Green
    if (idx == 4) return vec3(0.95, 0.92, 0.08); // Solar Yellow
    if (idx == 5) return vec3(1.00, 0.46, 0.05); // Tangerine
    return vec3(1.00, 0.08, 0.12);               // Deep Red
}

float lumaAt(vec2 uv) {
    return dot(texture(u_tex, clamp(uv, 0.0, 1.0)).rgb, vec3(0.2126, 0.7152, 0.0722));
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float dispPx = clamp(u_dispersion > 0.0 ? u_dispersion : 9.5, 0.5, 28.0);
    float edgeBias = clamp(u_edge_bias >= 0.0 ? u_edge_bias : 0.65, 0.0, 1.0);
    float spinSpd = clamp(u_spin_speed >= 0.0 ? u_spin_speed : 0.45, 0.0, 4.0);
    float satBoost = clamp(u_saturation > 0.0 ? u_saturation : 1.25, 0.4, 2.2);

    vec4 src = texture(u_tex, v_uv);

    // Local Sobel gradient estimates optical contrast edge strength
    float tl = lumaAt(v_uv + vec2(-texel.x,  texel.y));
    float tc = lumaAt(v_uv + vec2(     0.0,  texel.y));
    float tr = lumaAt(v_uv + vec2( texel.x,  texel.y));
    float ml = lumaAt(v_uv + vec2(-texel.x,      0.0));
    float mr = lumaAt(v_uv + vec2( texel.x,      0.0));
    float bl = lumaAt(v_uv + vec2(-texel.x, -texel.y));
    float bc = lumaAt(v_uv + vec2(     0.0, -texel.y));
    float br = lumaAt(v_uv + vec2( texel.x, -texel.y));

    float gx = -tl - 2.0 * ml - bl + tr + 2.0 * mr + br;
    float gy = -tl - 2.0 * tc - tr + bl + 2.0 * bc + br;
    float edgeMag = clamp(length(vec2(gx, gy)) * 1.4, 0.0, 1.0);

    // Combine radial lens vector with subtle rotating prism facet refraction vector
    vec2 radial = v_uv - 0.5;
    float rDist = length(radial);
    float prismAng = u_time * spinSpd + 0.55;
    vec2 prismAxis = vec2(cos(prismAng), sin(prismAng));
    vec2 dispDir = normalize(mix(radial + vec2(1e-5), prismAxis, 0.35));

    // Cubic radial falloff + contrast edge gate keeps center sharp and edges prismatic
    float radialFactor = pow(clamp(rDist * 1.45, 0.0, 1.0), 1.45);
    float strength = mix(radialFactor, max(radialFactor * 0.65, edgeMag), edgeBias);
    vec2 maxShift = dispDir * dispPx * strength * texel;

    vec3 accum = vec3(0.0);
    vec3 normWeight = vec3(0.0);

    for (int i = 0; i < 7; ++i) {
        // Non-linear Cauchy refractive index curve spreads violet faster than red
        float t = float(i) / 6.0;
        float cauchy = (t - 0.5) * 2.0 + 0.18 * pow(1.0 - t, 2.0) - 0.06;
        vec2 sampleUv = clamp(v_uv + maxShift * cauchy, texel, 1.0 - texel);
        vec3 col = texture(u_tex, sampleUv).rgb;
        vec3 w = spectralWeight(i);
        accum += col * w;
        normWeight += w;
    }

    vec3 dispersed = accum / max(normWeight, vec3(1e-4));

    // Enhance fringe purity without clipping neutral midtones
    float dLuma = dot(dispersed, vec3(0.2126, 0.7152, 0.0722));
    dispersed = mix(vec3(dLuma), dispersed, mix(1.0, satBoost, strength));

    // Preserve fine source texture in flat low-dispersion zones
    vec3 finalRgb = mix(src.rgb, dispersed, clamp(0.25 + 0.75 * strength, 0.0, 1.0));
    fragColor = vec4(clamp(finalRgb, 0.0, 1.0), src.a);
}
