#version 300 es
precision highp float;

// ============================================================================
// SHADER_76: CinemaScope Anamorphic Breathing Vignette & Focus Roll-Off
//            (宽银幕变形镜头呼吸暗角与边缘柔焦滚降)
// Algorithm: Models classic 2x front-anamorphic cinema glass behavior:
//            1) Subtle longitudinal focus-breathing magnification oscillation;
//            2) Asymmetric cat's-eye elliptical cosine-4th mechanical vignetting
//               (tighter horizontally due to cylindrical front element);
//            3) Radial astigmatic focus roll-off blending crisp center detail
//               into vertically stretched peripheral bokeh blur + faint edge
//               cyan/amber lateral optical aberration.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_breath_amp     - Focus-breathing zoom amplitude, 0.0..0.05 (默认 0.014)
//   u_breath_hz      - Breathing cycle frequency in Hz, 0.05..2.0 (默认 0.28)
//   u_vignette_str   - Elliptical mechanical falloff strength, 0.0..1.0 (默认 0.58)
//   u_rolloff_blur   - Peripheral astigmatic blur radius in px, 0.0..14.0 (默认 6.5)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_breath_amp;
uniform float u_breath_hz;
uniform float u_vignette_str;
uniform float u_rolloff_blur;

in vec2 v_uv;
out vec4 fragColor;

// Vertically elongated 2:1 anamorphic bokeh kernel for peripheral astigmatism
vec3 sampleAnamorphicRolloff(vec2 uv, vec2 texel, float radiusPx, vec2 radialDir) {
    vec3 acc = vec3(0.0);
    float wSum = 0.0;
    vec2 tangDir = vec2(-radialDir.y, radialDir.x);

    for (int i = -4; i <= 4; ++i) {
        float fi = float(i) / 4.0;
        float w = exp(-fi * fi * 2.1);
        // 2x vertical squeeze stretch + slight tangential coma smear
        vec2 offV = vec2(0.0, fi * radiusPx * 1.85) * texel;
        vec2 offT = tangDir * (fi * radiusPx * 0.42) * texel;
        vec2 sUv = clamp(uv + offV + offT, texel, 1.0 - texel);
        acc += texture(u_tex, sUv).rgb * w;
        wSum += w;
    }
    return acc / max(wSum, 1e-4);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    float aspect = res.x / res.y;

    float breathAmp = clamp(u_breath_amp >= 0.0 ? u_breath_amp : 0.014, 0.0, 0.06);
    float breathHz  = clamp(u_breath_hz  > 0.0  ? u_breath_hz  : 0.28,  0.02, 4.0);
    float vigStr    = clamp(u_vignette_str >= 0.0 ? u_vignette_str : 0.58, 0.0, 1.0);
    float blurMax   = clamp(u_rolloff_blur >= 0.0 ? u_rolloff_blur : 6.5,  0.0, 16.0);

    // Smooth dual-harmonic focus breathing (slower organic rack feel)
    float phase = u_time * 6.2831853 * breathHz;
    float breathWave = 0.65 * sin(phase) + 0.35 * sin(phase * 0.5 + 1.15);
    float zoomScale = 1.0 - breathAmp * (0.5 + 0.5 * breathWave);

    // Anamorphic breathing alters horizontal FOV slightly more than vertical FOV
    vec2 centered = v_uv - 0.5;
    vec2 breathScale = vec2(zoomScale, mix(1.0, zoomScale, 0.72));
    vec2 uvB = centered * breathScale + 0.5;

    // Elliptical normalized radius: wider horizontal axis catches barrel shading sooner
    vec2 anamCoord = centered * vec2(2.0 * min(aspect / 1.7778, 1.25), 2.0 * 0.86);
    float rEllip = length(anamCoord);
    vec2 rDir = normalize(anamCoord + vec2(1e-5));

    // Peripheral astigmatism onset outside inner 45% sweet spot
    float edgeMask = smoothstep(0.42, 1.18, rEllip);
    float rollBlurPx = blurMax * edgeMask * edgeMask * (1.0 + 0.18 * breathWave);

    vec3 sharpRgb = texture(u_tex, clamp(uvB, texel, 1.0 - texel)).rgb;
    vec3 softEdge = sampleAnamorphicRolloff(uvB, texel, max(rollBlurPx, 0.5), rDir);

    // Subtle lateral chromatic edge fringing characteristic of vintage cylindrical glass
    float caShift = edgeMask * edgeMask * 2.4;
    float rChan = texture(u_tex, clamp(uvB + rDir * caShift * texel, texel, 1.0 - texel)).r;
    float bChan = texture(u_tex, clamp(uvB - rDir * caShift * texel, texel, 1.0 - texel)).b;
    vec3 edged = mix(sharpRgb, softEdge, edgeMask * 0.82);
    edged.r = mix(edged.r, rChan, edgeMask * 0.32);
    edged.b = mix(edged.b, bChan, edgeMask * 0.32);

    // Physical cos^4 elliptical cat's-eye vignetting with gentle breathing iris modulation
    float cosTheta = cos(clamp(rEllip * 0.62, 0.0, 1.22));
    float cos4 = cosTheta * cosTheta * cosTheta * cosTheta;
    float catEye = mix(1.0, cos4, vigStr * (0.92 + 0.08 * breathWave));

    // Subtle cool-indigo edge shadow absorption inside outer vignette
    vec3 vigTint = mix(vec3(0.88, 0.92, 1.00), vec3(1.0), catEye);
    vec3 finalRgb = edged * catEye * vigTint;

    fragColor = vec4(clamp(finalRgb, 0.0, 1.0), texture(u_tex, v_uv).a);
}
