#version 300 es
precision highp float;

// ============================================================================
// SHADER_70: Nocturnal Starlight Cross-Screen 4-Point Glare (夜间十字四线星芒)
// Algorithm: Optical cross-screen etched glass diffraction filter: isolates
//            high-luminance nocturnal specular point sources (streetlights,
//            water glints, jewelry sparkles) and integrates exponentially
//            attenuating Kawase-style rays along 2 orthogonal diffraction axes
//            with micro-spectral rainbow grating dispersion and gentle twinkle.
// Standard Uniforms:
//   u_tex         - Source RGBA video/image texture (输入纹理)
//   u_resolution  - Viewport resolution in pixels (画布分辨率)
//   u_time        - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_threshold   - Specular luminance cutoff for star spikes, 0.50..0.98 (默认 0.76)
//   u_ray_length  - Half-length of each starlight spike in px, 12.0..120.0 (默认 56.0)
//   u_angle_deg   - Cross-screen filter rotation in degrees, 0..90 (默认 32.0)
//   u_intensity   - Overall diffraction star glare brightness, 0.0..2.0 (默认 0.85)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_threshold;
uniform float u_ray_length;
uniform float u_angle_deg;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

// Extract bright nocturnal specular emitters with smooth quadratic knee
vec3 extractStarCore(vec3 rgb, float thresh) {
    float peak = max(rgb.r, max(rgb.g, rgb.b));
    float luma = dot(rgb, vec3(0.2126, 0.7152, 0.0722));
    float energy = mix(luma, peak, 0.55);
    float mask = smoothstep(thresh, min(thresh + 0.22, 1.02), energy);
    return rgb * mask * mask;
}

// Subtle iridescent spectral modulation along diffraction grating distance
vec3 gratingSpectrum(float distNorm) {
    vec3 phase = vec3(0.0, 2.094395, 4.188790) + distNorm * 4.2;
    return mix(vec3(1.0), 0.72 + 0.28 * cos(phase), 0.26);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float thresh = clamp(u_threshold > 0.0 ? u_threshold : 0.76, 0.35, 0.98);
    float rayLen = clamp(u_ray_length > 0.0 ? u_ray_length : 56.0, 8.0, 160.0);
    float baseAng = radians(u_angle_deg > 0.0 ? u_angle_deg : 32.0);
    float intensity = clamp(u_intensity >= 0.0 ? u_intensity : 0.85, 0.0, 2.5);

    vec4 src = texture(u_tex, v_uv);

    // Gentle atmospheric scintillation rotation + subtle breathing pulse
    float rotAng = baseAng + sin(u_time * 0.45) * 0.045;
    vec2 axisA = vec2(cos(rotAng), sin(rotAng));
    vec2 axisB = vec2(-axisA.y, axisA.x);

    vec3 starAccum = vec3(0.0);
    const int STEPS = 14;

    // Integrate 4 orthogonal diffraction rays (+A, -A, +B, -B) with exponential decay
    for (int s = 1; s <= STEPS; ++s) {
        float tNorm = float(s) / float(STEPS);
        // Quadratic spacing gives dense detail near star core and long graceful tails
        float distPx = rayLen * (tNorm * tNorm);
        float decay = exp(-tNorm * 3.1) * (1.0 - tNorm * 0.35);
        vec3 chroma = gratingSpectrum(tNorm);

        vec2 offA = axisA * distPx * texel;
        vec2 offB = axisB * distPx * texel;

        vec3 tapA1 = extractStarCore(texture(u_tex, clamp(v_uv + offA, texel, 1.0 - texel)).rgb, thresh);
        vec3 tapA2 = extractStarCore(texture(u_tex, clamp(v_uv - offA, texel, 1.0 - texel)).rgb, thresh);
        vec3 tapB1 = extractStarCore(texture(u_tex, clamp(v_uv + offB, texel, 1.0 - texel)).rgb, thresh);
        vec3 tapB2 = extractStarCore(texture(u_tex, clamp(v_uv - offB, texel, 1.0 - texel)).rgb, thresh);

        starAccum += (tapA1 + tapA2 + tapB1 + tapB2) * decay * chroma;
    }

    starAccum /= float(STEPS) * 0.55;

    // Add soft isotropic halo around bright cores to seat the sharp spikes organically
    vec3 softCore = (
        extractStarCore(texture(u_tex, clamp(v_uv + vec2( 3.0,  3.0) * texel, 0.0, 1.0)).rgb, thresh) +
        extractStarCore(texture(u_tex, clamp(v_uv + vec2(-3.0,  3.0) * texel, 0.0, 1.0)).rgb, thresh) +
        extractStarCore(texture(u_tex, clamp(v_uv + vec2( 3.0, -3.0) * texel, 0.0, 1.0)).rgb, thresh) +
        extractStarCore(texture(u_tex, clamp(v_uv + vec2(-3.0, -3.0) * texel, 0.0, 1.0)).rgb, thresh)
    ) * 0.16;

    // Gentle nocturnal starlight twinkle modulation
    float twinkle = 0.92 + 0.08 * sin(u_time * 3.4 + (v_uv.x + v_uv.y) * 9.0);
    vec3 glare = (starAccum + softCore) * intensity * twinkle;

    // Screen-composite prevents harsh digital channel clipping on bright lamps
    vec3 outRgb = 1.0 - (1.0 - src.rgb) * (1.0 - clamp(glare, 0.0, 1.0));
    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
