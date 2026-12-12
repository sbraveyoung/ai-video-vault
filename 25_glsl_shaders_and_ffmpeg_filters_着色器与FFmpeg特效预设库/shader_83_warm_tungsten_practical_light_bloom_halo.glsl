#version 300 es
precision highp float;

// ============================================================================
// SHADER_83: Warm Tungsten Practical Light Bloom Halo (暖钨丝实景灯柔焦光晕)
// Algorithm: Physically inspired 3200K tungsten practical-lamp optical halation:
//            1) Soft-knee luminance highlight extraction above `u_threshold`
//               weighted toward warm tungsten spectral channels;
//            2) Dual-radius concentric radial-ring bloom sampling (tight core
//               scatter at 5px + wide atmospheric optical veil at 18px);
//            3) Blackbody incandescent spectral tinting (bright golden-white
//               core transitioning into rich amber-orange outer halo) combined
//               via filmic screen-blend that preserves crisp shadow black floors.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_threshold      - Highlight luminance knee threshold, 0.3..0.95 (默认 0.62)
//   u_bloom_gain     - Tungsten halo intensity gain, 0.0..1.5 (默认 0.72)
//   u_halo_radius    - Outer veil radius in pixels, 4.0..32.0 (默认 16.0)
//   u_tungsten_k     - Warm amber shift strength, 0.0..1.0 (默认 0.75)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_threshold;
uniform float u_bloom_gain;
uniform float u_halo_radius;
uniform float u_tungsten_k;

in vec2 v_uv;
out vec4 fragColor;

// Soft-knee tungsten-biased highlight extractor (prevents harsh binary cutoff)
vec3 extractHighlight(vec3 c, float thresh) {
    float lum = dot(c, vec3(0.30, 0.58, 0.12));
    float knee = 0.18;
    float soft = clamp((lum - thresh + knee) / (2.0 * knee), 0.0, 1.0);
    float contrib = max(lum - thresh, 0.0) + soft * soft * knee * 0.5;
    float scale = contrib / max(lum, 1e-4);
    return max(c * scale, vec3(0.0));
}

// Golden-angle concentric multi-ring gather for smooth isotropic circular bloom
void gatherDualBloom(vec2 uv, vec2 texel, float thresh, float outerPx, out vec3 tightBloom, out vec3 wideBloom) {
    tightBloom = vec3(0.0);
    wideBloom  = vec3(0.0);
    float wTight = 0.0;
    float wWide  = 0.0;

    float innerPx = outerPx * 0.30;
    const int SAMPLES = 16;
    const float GOLDEN_ANGLE = 2.39996323;

    for (int i = 0; i < SAMPLES; ++i) {
        float fi = (float(i) + 0.5) / float(SAMPLES);
        float rNorm = sqrt(fi);
        float ang = float(i) * GOLDEN_ANGLE;
        vec2 dir = vec2(cos(ang), sin(ang));

        // Inner tight core halo
        vec2 uvIn = clamp(uv + dir * (rNorm * innerPx) * texel, texel, 1.0 - texel);
        float wi = exp(-rNorm * rNorm * 2.0);
        tightBloom += extractHighlight(texture(u_tex, uvIn).rgb, thresh) * wi;
        wTight += wi;

        // Outer soft atmospheric optical diffusion veil
        vec2 uvOut = clamp(uv + dir * (rNorm * outerPx) * texel, texel, 1.0 - texel);
        float wo = exp(-rNorm * rNorm * 1.35);
        wideBloom += extractHighlight(texture(u_tex, uvOut).rgb, thresh * 0.92) * wo;
        wWide += wo;
    }

    tightBloom /= max(wTight, 1e-4);
    wideBloom  /= max(wWide,  1e-4);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float thresh   = clamp(u_threshold   > 0.0  ? u_threshold   : 0.62, 0.25, 0.95);
    float gain     = clamp(u_bloom_gain  >= 0.0 ? u_bloom_gain  : 0.72, 0.0,  1.8);
    float haloPx   = clamp(u_halo_radius > 0.0  ? u_halo_radius : 16.0, 4.0,  36.0);
    float tungsten = clamp(u_tungsten_k  >= 0.0 ? u_tungsten_k  : 0.75, 0.0,  1.0);

    vec4 src = texture(u_tex, v_uv);

    // Subtle 50/60Hz AC filament micro-breath (imperceptibly organic practical warmth)
    float filamentBreath = 1.0 + 0.025 * sin(u_time * 9.4) + 0.015 * sin(u_time * 3.1);

    vec3 tightCore, wideVeil;
    gatherDualBloom(v_uv, texel, thresh, haloPx, tightCore, wideVeil);

    // 3200K blackbody inner core & 2400K outer amber-gold optical veil tints
    vec3 coreTint = mix(vec3(1.0), vec3(1.06, 0.88, 0.62), tungsten);
    vec3 veilTint = mix(vec3(1.0), vec3(1.12, 0.64, 0.26), tungsten);

    vec3 tungstenBloom = (tightCore * coreTint * 0.85 + wideVeil * veilTint * 1.15) * gain * filamentBreath;

    // Filmic screen blend prevents hard digital clipping on practical bulbs
    vec3 screened = 1.0 - (1.0 - src.rgb) * (1.0 - clamp(tungstenBloom, 0.0, 0.92));

    // Gentle warm ambient halation wrap in mid-highlights while keeping deep blacks rich
    float lum = dot(src.rgb, vec3(0.2126, 0.7152, 0.0722));
    vec3 subtleWarm = mix(vec3(1.0), vec3(1.03, 0.99, 0.94), smoothstep(0.35, 0.85, lum) * tungsten * 0.45);
    vec3 outRgb = screened * subtleWarm;

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
