#version 300 es
precision highp float;

// ============================================================================
// SHADER_52: RGB Scanline Interlace & Chroma Subsample Bleed (隔行扫描色度拖尾)
// Algorithm: Emulates analog NTSC/PAL composite broadcast pipeline: RGB->YIQ
//            conversion, asymmetric horizontal low-pass FIR smearing of I/Q
//            chroma carriers (4:1:1 analog bleed), odd/even field interlace
//            comb displacement, and subtle luma ringing.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_chroma_bleed - Horizontal YIQ chroma bandwidth smear px, 1..14 (默认 6.0)
//   u_interlace    - Odd/even field line comb offset strength, 0.0..1.0 (默认 0.55)
//   u_chroma_lag   - Horizontal chroma phase delay in px, -8..8 (默认 2.5)
//   u_intensity    - Wet/dry blend with progressive RGB source, 0.0..1.0 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_chroma_bleed;
uniform float u_interlace;
uniform float u_chroma_lag;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

// SMPTE-C / NTSC RGB <-> YIQ conversion matrices
vec3 rgbToYiq(vec3 c) {
    return vec3(
        dot(c, vec3( 0.2990,  0.5870,  0.1140)),
        dot(c, vec3( 0.5957, -0.2745, -0.3213)),
        dot(c, vec3( 0.2115, -0.5226,  0.3111))
    );
}

vec3 yiqToRgb(vec3 yiq) {
    return vec3(
        dot(yiq, vec3(1.0,  0.9563,  0.6210)),
        dot(yiq, vec3(1.0, -0.2721, -0.6474)),
        dot(yiq, vec3(1.0, -1.1070,  1.7046))
    );
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    vec4 src = texture(u_tex, v_uv);

    float bleedPx = clamp(u_chroma_bleed > 0.0 ? u_chroma_bleed : 6.0, 0.5, 18.0);
    float interlace = clamp(u_interlace >= 0.0 ? u_interlace : 0.55, 0.0, 1.0);
    float lagPx = (abs(u_chroma_lag) > 1e-4) ? clamp(u_chroma_lag, -12.0, 12.0) : 2.5;
    float mixAmt = clamp(u_intensity > 0.0 ? u_intensity : 1.0, 0.0, 1.0);

    // Alternating odd/even scanline field selection toggled at 30Hz field rate
    float fieldParity = mod(floor(gl_FragCoord.y) + floor(u_time * 30.0), 2.0);
    float fieldShift = (fieldParity * 2.0 - 1.0) * 1.15 * interlace * texel.x;
    vec2 fieldUv = clamp(v_uv + vec2(fieldShift, 0.0), 0.0, 1.0);

    // Sharp luminance channel with subtle analog overshoot ringing
    float yCenter = rgbToYiq(texture(u_tex, fieldUv).rgb).x;
    float yLeft   = rgbToYiq(texture(u_tex, clamp(fieldUv - vec2(1.5 * texel.x, 0.0), 0.0, 1.0)).rgb).x;
    float yRight  = rgbToYiq(texture(u_tex, clamp(fieldUv + vec2(1.5 * texel.x, 0.0), 0.0, 1.0)).rgb).x;
    float yFiltered = yCenter + (yCenter - 0.5 * (yLeft + yRight)) * 0.22 * interlace;

    // 9-tap asymmetric low-pass FIR on I and Q chroma (emulating narrow 1.3MHz/0.5MHz bands)
    vec2 iqAccum = vec2(0.0);
    float wSum = 0.0;
    for (int i = -4; i <= 4; i++) {
        float fi = float(i);
        float w = exp(-0.14 * fi * fi);
        float offX = (fi * (bleedPx * 0.35) - lagPx) * texel.x;
        vec3 sYiq = rgbToYiq(texture(u_tex, clamp(fieldUv + vec2(offX, 0.0), 0.0, 1.0)).rgb);
        iqAccum += sYiq.yz * w;
        wSum += w;
    }
    vec2 iqFiltered = iqAccum / max(wSum, 1e-5);

    // Reconstruct RGB and apply subtle interlace scanline darkening on alternate field
    vec3 broadcastRgb = yiqToRgb(vec3(yFiltered, iqFiltered));
    float fieldDim = mix(1.0, 0.84, fieldParity * interlace);
    broadcastRgb *= fieldDim;

    vec3 outCol = mix(src.rgb, clamp(broadcastRgb, 0.0, 1.0), mixAmt);
    fragColor = vec4(outCol, src.a);
}
