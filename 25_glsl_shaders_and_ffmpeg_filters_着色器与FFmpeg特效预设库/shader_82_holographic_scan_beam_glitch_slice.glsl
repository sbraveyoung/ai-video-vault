#version 300 es
precision highp float;

// ============================================================================
// SHADER_82: Holographic Scan-Beam Glitch Slice Shift (全息扫描激光切片故障)
// Algorithm: Sci-fi volumetric hologram projection & active scan-beam distortion:
//            1) A sweeping horizontal cyan-violet holographic laser beam traverses
//               the frame at `u_scan_speed` with exponential trailing decay;
//            2) Quantized micro-bands inside the active beam wake undergo
//               deterministic hash-driven horizontal slice jitter & RGB phase
//               channel separation;
//            3) Fine CRT/projection interference scanlines + subtle iridescent
//               Fresnel edge phosphor highlight preserve crisp image legibility.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_scan_speed     - Vertical laser sweep frequency, 0.05..2.0 (默认 0.35)
//   u_glitch_amp     - Horizontal slice shift amplitude, 0.0..0.12 (默认 0.032)
//   u_holo_tint      - Holographic cyan-violet tint mix, 0.0..1.0 (默认 0.42)
//   u_scanline_amt   - Fine projection scanline depth, 0.0..0.5 (默认 0.16)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_scan_speed;
uniform float u_glitch_amp;
uniform float u_holo_tint;
uniform float u_scanline_amt;

in vec2 v_uv;
out vec4 fragColor;

float hash11(float n) {
    return fract(sin(n * 127.1 + 311.7) * 43758.5453123);
}

float hash21(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float scanSpd   = clamp(u_scan_speed   > 0.0  ? u_scan_speed   : 0.35,  0.04, 3.0);
    float glitchAmp = clamp(u_glitch_amp   >= 0.0 ? u_glitch_amp   : 0.032, 0.0,  0.15);
    float holoTint  = clamp(u_holo_tint    >= 0.0 ? u_holo_tint    : 0.42,  0.0,  1.0);
    float scanAmt   = clamp(u_scanline_amt >= 0.0 ? u_scanline_amt : 0.16,  0.0,  0.6);

    // Sweeping horizontal holographic beam (wraps cleanly in [0, 1])
    float beamY = fract(u_time * scanSpd);
    float dy = v_uv.y - beamY;
    // Wrap-around signed distance for seamless looping
    dy = dy - round(dy);

    // Sharp leading laser core + trailing wake behind the scanline
    float beamCore = exp(-abs(dy) * 75.0);
    float beamWake = exp(-max(0.0, -dy) * 14.0) * smoothstep(0.03, -0.005, dy);
    float activeZone = clamp(beamCore + beamWake * 0.85, 0.0, 1.0);

    // Quantized temporal tick & multi-height horizontal slice bands
    float tTick = floor(u_time * 16.0);
    float coarseBand = floor(v_uv.y * 28.0);
    float fineBand   = floor(v_uv.y * 96.0);

    float rndCoarse = hash21(vec2(coarseBand, tTick));
    float rndFine   = hash21(vec2(fineBand, tTick * 1.7 + 3.0));

    // Only trigger glitch offset on select bands amplified near the scan-beam wake
    float gateCoarse = step(0.76 - activeZone * 0.46, rndCoarse);
    float gateFine   = step(0.84 - activeZone * 0.38, rndFine);

    float shiftX = (rndCoarse - 0.5) * 2.0 * glitchAmp * gateCoarse * (0.35 + 0.65 * activeZone)
                 + (rndFine   - 0.5) * 1.1 * glitchAmp * gateFine   * activeZone;

    // Chromatic holographic dispersion peaks at slice tears and beam core
    float rgbSplit = (0.0022 + activeZone * 0.0085 + abs(shiftX) * 0.35);

    vec2 uvBase = vec2(fract(v_uv.x + shiftX), v_uv.y);
    vec2 uvR = clamp(uvBase + vec2( rgbSplit,  0.0008 * activeZone), texel, 1.0 - texel);
    vec2 uvG = clamp(uvBase,                                         texel, 1.0 - texel);
    vec2 uvB = clamp(uvBase - vec2( rgbSplit,  0.0008 * activeZone), texel, 1.0 - texel);

    vec3 sampled = vec3(
        texture(u_tex, uvR).r,
        texture(u_tex, uvG).g,
        texture(u_tex, uvB).b
    );

    // Iridescent cyan-to-violet hologram phase grade based on luminance & scan angle
    float lum = dot(sampled, vec3(0.2126, 0.7152, 0.0722));
    vec3 holoShadow = vec3(0.04, 0.16, 0.28);
    vec3 holoMid    = vec3(0.14, 0.84, 0.96);
    vec3 holoHi     = vec3(0.82, 0.94, 1.00);
    vec3 holoGrad   = mix(mix(holoShadow, holoMid, smoothstep(0.0, 0.62, lum)),
                          holoHi, smoothstep(0.58, 1.0, lum));
    // Subtle magenta harmonic shift inside active wake
    vec3 iridShift  = mix(holoGrad, holoGrad.rbg * vec3(1.05, 0.88, 1.15), beamWake * 0.38);

    vec3 outRgb = mix(sampled, iridShift, holoTint * (0.65 + 0.35 * activeZone));

    // Fine projection horizontal scanlines & laser beam glow bar
    float scanline = 1.0 - scanAmt * (0.5 - 0.5 * sin(v_uv.y * res.y * 1.5707963));
    float flicker  = 0.97 + 0.03 * hash11(floor(u_time * 30.0));
    outRgb *= scanline * flicker;

    // Add luminous holographic laser scan line + wake ionization sheen
    vec3 beamColor = mix(vec3(0.15, 0.88, 1.00), vec3(0.72, 0.45, 1.00), 0.35 * sin(v_uv.x * 9.0 + u_time * 4.0) + 0.35);
    outRgb += beamColor * (beamCore * 0.62 + beamWake * 0.12);

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), texture(u_tex, v_uv).a);
}
