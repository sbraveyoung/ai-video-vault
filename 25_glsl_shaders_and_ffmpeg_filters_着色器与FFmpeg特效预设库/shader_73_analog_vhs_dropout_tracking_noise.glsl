#version 300 es
precision highp float;

// ============================================================================
// SHADER_73: Analog VHS Tape Drop-Out & Tracking Noise (VHS磁带掉帧循迹噪点)
// Algorithm: Authentic NTSC/PAL helical-scan VHS magnetic tape artifacts:
//            rolling head-switching distortion band at bottom edge, stochastic
//            horizontal tape drop-out streaks (white/black RF loss spikes),
//            YIQ-bandlimited chroma smear & horizontal color phase lag, and
//            per-scanline sync jitter driven by time.
// Standard Uniforms:
//   u_tex           - Source RGBA video/image texture (输入纹理)
//   u_resolution    - Viewport resolution in pixels (画布分辨率)
//   u_time          - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_tracking_err  - Rolling head-switch & tracking band strength, 0.0..1.0 (默认 0.55)
//   u_dropout_rate  - Horizontal white RF tape drop-out density, 0.0..1.0 (默认 0.38)
//   u_chroma_bleed  - VHS low-bandwidth color phase lag in px, 1.0..16.0 (默认 6.0)
//   u_snow_noise    - Analog magnetic tape luminance snow intensity, 0.0..0.4 (默认 0.12)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_tracking_err;
uniform float u_dropout_rate;
uniform float u_chroma_bleed;
uniform float u_snow_noise;

in vec2 v_uv;
out vec4 fragColor;

float hash11(float p) {
    p = fract(p * 0.1031);
    p *= p + 33.33;
    p *= p + p;
    return fract(p);
}

float hash21(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

// Rec.601 RGB <-> YIQ conversion models real composite NTSC chroma bandwidth separation
vec3 rgbToYiq(vec3 c) {
    return vec3(
        dot(c, vec3(0.299,  0.587,  0.114)),
        dot(c, vec3(0.596, -0.274, -0.322)),
        dot(c, vec3(0.211, -0.523,  0.312))
    );
}

vec3 yiqToRgb(vec3 yiq) {
    return vec3(
        yiq.x + 0.956 * yiq.y + 0.621 * yiq.z,
        yiq.x - 0.272 * yiq.y - 0.647 * yiq.z,
        yiq.x - 1.106 * yiq.y + 1.703 * yiq.z
    );
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float trackErr = clamp(u_tracking_err >= 0.0 ? u_tracking_err : 0.55, 0.0, 1.0);
    float dropRate = clamp(u_dropout_rate >= 0.0 ? u_dropout_rate : 0.38, 0.0, 1.0);
    float chromaPx = clamp(u_chroma_bleed > 0.0 ? u_chroma_bleed : 6.0, 0.5, 22.0);
    float snowAmt  = clamp(u_snow_noise >= 0.0 ? u_snow_noise : 0.12, 0.0, 0.50);

    // Quantize temporal frame to 29.97fps NTSC field cadence
    float field = floor(u_time * 29.97);
    float scanLine = floor(v_uv.y * 240.0);

    // 1) Rolling tracking glitch bar + bottom helical head-switching skew
    float rollCenter = fract(u_time * 0.19);
    float rollDist = abs(v_uv.y - rollCenter);
    float rollBand = exp(-pow(rollDist * 18.0, 2.0)) * trackErr;
    float headSwitch = smoothstep(0.065, 0.0, v_uv.y) * trackErr;

    float lineJitter = (hash11(scanLine * 1.37 + field * 7.13) - 0.5) * (0.0022 + 0.018 * rollBand);
    float switchTear = headSwitch * (0.028 * sin(v_uv.y * 190.0 + field) + 0.014);
    vec2 uv = vec2(fract(v_uv.x + lineJitter + switchTear), v_uv.y);

    // 2) Separate crisp-ish luminance Y from smeared, delayed VHS chroma (I/Q)
    vec4 src = texture(u_tex, clamp(uv, texel, 1.0 - texel));
    float yLuma = rgbToYiq(src.rgb).x;

    vec2 iqAccum = vec2(0.0);
    for (int k = -2; k <= 2; ++k) {
        float shift = (float(k) * 0.55 + 0.65) * chromaPx * texel.x;
        vec3 sCol = texture(u_tex, clamp(uv + vec2(shift, 0.0), texel, 1.0 - texel)).rgb;
        iqAccum += rgbToYiq(sCol).yz;
    }
    vec2 smearedIQ = iqAccum * 0.20;
    // Slight analog color-under phase instability during tracking disturbances
    float phaseShift = rollBand * 0.45 * sin(scanLine * 0.5 + field);
    float cp = cos(phaseShift);
    float sp = sin(phaseShift);
    smearedIQ = mat2(cp, -sp, sp, cp) * smearedIQ;

    vec3 vhsRgb = yiqToRgb(vec3(yLuma, smearedIQ));

    // 3) Stochastic horizontal magnetic tape drop-out streaks (RF signal loss)
    float rowSeed = hash11(scanLine * 3.91 + field * 19.7);
    float trigger = step(1.0 - dropRate * 0.085 - rollBand * 0.18, rowSeed);
    float streakStart = hash11(scanLine * 11.3 + field * 5.7);
    float streakLen = 0.06 + 0.24 * hash11(scanLine * 7.1 + field * 3.3);
    float inStreak = step(streakStart, uv.x) * step(uv.x, streakStart + streakLen);
    float dropoutMask = trigger * inStreak;
    float dropoutTail = smoothstep(streakStart + streakLen, streakStart, uv.x);
    vec3 dropoutCol = mix(vec3(0.08), vec3(0.95, 0.96, 1.0), step(0.25, hash11(scanLine + field)));
    vhsRgb = mix(vhsRgb, dropoutCol, dropoutMask * (0.45 + 0.55 * dropoutTail));

    // 4) Fine magnetic tape snow & subtle 240p interlaced scanline modulation
    float snow = (hash21(vec2(floor(gl_FragCoord.x * 0.5), scanLine) + field * 13.1) - 0.5);
    float scanMod = 0.95 + 0.05 * sin(v_uv.y * 240.0 * 6.2831853);
    vhsRgb = vhsRgb * scanMod + vec3(snow) * (snowAmt + rollBand * 0.24);

    fragColor = vec4(clamp(vhsRgb, 0.0, 1.0), src.a);
}
