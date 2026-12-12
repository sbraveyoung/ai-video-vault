#version 300 es
precision highp float;

// ============================================================================
// SHADER_98: Tungsten-to-Daylight Kelvin White Balance (色温开尔文与色调矩阵校正)
// Algorithm: Analytic Planckian locus Kelvin chromatic adaptation in linear RGB:
//            1) Converts Rec.709 gamma pixels to linear optical luminance;
//            2) Computes reference white chromaticity ratios between source
//               color temperature (`u_src_kelvin`, e.g. 3200K tungsten) and
//               target (`u_dst_kelvin`, e.g. 6500K D65 daylight) via Tanner-
//               Helland blackbody curve + CIE Duv green-magenta tint trim;
//            3) Applies luminance-preserving Bradford-like channel gains so
//               exposure stays locked while color temperature shifts naturally.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_src_kelvin     - Source illuminant Kelvin, 2200..10000 (默认 5600.0)
//   u_dst_kelvin     - Target illuminant Kelvin, 2200..10000 (默认 3400.0)
//   u_tint_duv       - Green(-) / Magenta(+) Duv offset, -0.5..0.5 (默认 0.0)
//   u_preserve_luma  - Luminance lock factor, 0.0..1.0 (默认 0.92)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_src_kelvin;
uniform float u_dst_kelvin;
uniform float u_tint_duv;
uniform float u_preserve_luma;

in vec2 v_uv;
out vec4 fragColor;

// Blackbody illuminant RGB approximation (Kelvin 1800..12000) in linear light
vec3 kelvinToLinearRgb(float kelvin) {
    float k = clamp(kelvin, 1800.0, 12000.0) / 100.0;
    float r, g, b;
    if (k <= 66.0) {
        r = 255.0;
        g = 99.4708025861 * log(max(k, 1.0)) - 161.1195681661;
        b = (k <= 19.0) ? 0.0 : (138.5177312231 * log(max(k - 10.0, 1.0)) - 305.0447927307);
    } else {
        r = 329.698727446 * pow(max(k - 60.0, 1.0), -0.1332047592);
        g = 288.1221695283 * pow(max(k - 60.0, 1.0), -0.0755148492);
        b = 255.0;
    }
    vec3 srgb = clamp(vec3(r, g, b) / 255.0, 0.02, 1.0);
    return pow(srgb, vec3(2.2));
}

void main() {
    vec4 src = texture(u_tex, v_uv);

    float srcK = clamp(u_src_kelvin > 0.0 ? u_src_kelvin : 5600.0, 2000.0, 11000.0);
    float dstK = clamp(u_dst_kelvin > 0.0 ? u_dst_kelvin : 3400.0, 2000.0, 11000.0);
    float duv  = clamp(u_tint_duv, -0.5, 0.5);
    float lock = clamp(u_preserve_luma >= 0.0 ? u_preserve_luma : 0.92, 0.0, 1.0);

    // Subtle slow daylight-shift breathing option if u_time animated externally
    float kDrift = 1.0 + 0.005 * sin(u_time * 0.5);
    vec3 wSrc = kelvinToLinearRgb(srcK);
    vec3 wDst = kelvinToLinearRgb(dstK * kDrift);

    // Chromatic adaptation ratio + Green/Magenta Duv trim
    vec3 wbGain = wDst / max(wSrc, vec3(0.05));
    wbGain.g *= exp(-duv * 0.45);
    wbGain.rb *= exp(duv * 0.22);

    vec3 lin = pow(max(src.rgb, 0.0), vec3(2.2));
    float lumaBefore = dot(lin, vec3(0.2126, 0.7152, 0.0722));

    vec3 adapted = lin * wbGain;
    float lumaAfter = max(dot(adapted, vec3(0.2126, 0.7152, 0.0722)), 1e-5);
    adapted *= mix(1.0, lumaBefore / lumaAfter, lock);

    // Gentle highlight gamut rolloff avoiding clipped channel hue twist
    vec3 outLin = adapted / (1.0 + max(adapted - 0.92, 0.0) * 0.45);
    vec3 outRgb = pow(clamp(outLin, 0.0, 1.0), vec3(1.0 / 2.2));

    fragColor = vec4(outRgb, src.a);
}
