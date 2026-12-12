#version 300 es
precision highp float;

// ============================================================================
// SHADER_58: Dual-Exposure Ghost Trail Echo Blend (双重曝光幽灵残影叠化)
// Algorithm: Creates a cinematic double-exposure step-print trail by blending
//            exponentially weighted spatial-kinematic ghost echoes with
//            complementary warm-amber / cool-cyan split tinting and screen
//            highlight preservation inspired by Wong Kar-wai step-printing.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_offset_x   - Horizontal ghost separation in UV, -0.15..0.15 (默认 0.028)
//   u_offset_y   - Vertical ghost separation in UV, -0.15..0.15 (默认 0.008)
//   u_echo_decay - Exponential decay across 6 echo taps, 0.3..0.9 (默认 0.68)
//   u_split_tint - Complementary teal/amber echo dye split, 0.0..1.0 (默认 0.65)
//   u_intensity  - Overall double-exposure blend, 0.0..1.0 (默认 0.82)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_offset_x;
uniform float u_offset_y;
uniform float u_echo_decay;
uniform float u_split_tint;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

vec3 screenBlend(vec3 a, vec3 b) {
    return 1.0 - (1.0 - a) * (1.0 - b);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec4 src = texture(u_tex, v_uv);

    float offX = (abs(u_offset_x) > 1e-4) ? clamp(u_offset_x, -0.20, 0.20) : 0.028;
    float offY = (abs(u_offset_y) > 1e-4) ? clamp(u_offset_y, -0.20, 0.20) : 0.008;
    float decay = clamp(u_echo_decay > 0.0 ? u_echo_decay : 0.68, 0.25, 0.92);
    float tintAmt = clamp(u_split_tint >= 0.0 ? u_split_tint : 0.65, 0.0, 1.0);
    float mixAmt = clamp(u_intensity >= 0.0 ? u_intensity : 0.82, 0.0, 1.0);

    // Organic shutter-drift sway modulated over playback time
    float sway = 0.82 + 0.18 * sin(u_time * 1.9);
    vec2 baseStep = vec2(offX / max(aspect * 0.56, 0.5), offY) * sway;

    const int ECHOES = 6;
    vec3 forwardTrail = vec3(0.0);
    vec3 backTrail = vec3(0.0);
    float wSum = 0.0;
    float w = 1.0;

    for (int i = 1; i <= ECHOES; i++) {
        float fi = float(i) / float(ECHOES);
        // Forward trail drifts with gentle zoom expansion; counter-ghost drifts opposite
        vec2 fwdUv = clamp(v_uv + baseStep * float(i) * 0.65 + (v_uv - 0.5) * (0.015 * fi), 0.0, 1.0);
        vec2 bwdUv = clamp(v_uv - baseStep * float(i) * 0.45, 0.0, 1.0);

        vec3 fSample = texture(u_tex, fwdUv).rgb;
        vec3 bSample = texture(u_tex, bwdUv).rgb;

        // Emphasize luminous subjects in ghost trails so shadows stay clean
        float fLuma = dot(fSample, vec3(0.2126, 0.7152, 0.0722));
        float bLuma = dot(bSample, vec3(0.2126, 0.7152, 0.0722));
        float fGate = 0.35 + 0.65 * smoothstep(0.20, 0.85, fLuma);
        float bGate = 0.35 + 0.65 * smoothstep(0.20, 0.85, bLuma);

        forwardTrail += fSample * fGate * w;
        backTrail    += bSample * bGate * w;
        wSum += w;
        w *= decay;
    }

    forwardTrail /= max(wSum, 1e-5);
    backTrail    /= max(wSum, 1e-5);

    // Split complementary dye washes on leading vs trailing exposure layers
    vec3 amberDye = mix(vec3(1.0), vec3(1.18, 0.86, 0.56), tintAmt);
    vec3 cyanDye  = mix(vec3(1.0), vec3(0.54, 0.92, 1.16), tintAmt);

    vec3 ghostComposite = clamp(forwardTrail * amberDye * 0.58 + backTrail * cyanDye * 0.42, 0.0, 1.0);

    // Blend half additive-screen (for bright trails) and half soft average (for double exposure)
    vec3 doubleExposed = mix(
        mix(src.rgb, ghostComposite, 0.46),
        screenBlend(src.rgb * 0.86, ghostComposite * 0.62),
        0.52
    );

    fragColor = vec4(clamp(mix(src.rgb, doubleExposed, mixAmt), 0.0, 1.0), src.a);
}
