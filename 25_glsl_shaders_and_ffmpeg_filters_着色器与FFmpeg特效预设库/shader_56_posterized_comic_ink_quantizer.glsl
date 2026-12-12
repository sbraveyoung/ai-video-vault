#version 300 es
precision highp float;

// ============================================================================
// SHADER_56: Posterized Comic Ink-Band Quantizer (漫画色阶墨线量化滤镜)
// Algorithm: Soft-stepped perceptual luminance + chroma cel-band quantization
//            paired with multi-scale Difference-of-Gaussians (DoG) variable-
//            weight India ink contour outlines and crosshatch shadow lines.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_levels     - Number of tonal cel posterization bands, 3..12 (默认 6.0)
//   u_ink_weight - Contour ink line darkness & sensitivity, 0.0..2.0 (默认 1.0)
//   u_hatch_mix  - Diagonal comic shadow hatching opacity, 0.0..1.0 (默认 0.35)
//   u_saturation - Graphic novel chroma punch, 0.6..1.8 (默认 1.28)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_levels;
uniform float u_ink_weight;
uniform float u_hatch_mix;
uniform float u_saturation;

in vec2 v_uv;
out vec4 fragColor;

float lumaOf(vec3 c) {
    return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

// 5-tap separable-approximation Gaussian luma sample at arbitrary pixel sigma
float blurLuma(vec2 uv, vec2 stepUv) {
    float c = lumaOf(texture(u_tex, uv).rgb) * 0.36;
    c += lumaOf(texture(u_tex, clamp(uv + vec2( stepUv.x, 0.0), 0.0, 1.0)).rgb) * 0.16;
    c += lumaOf(texture(u_tex, clamp(uv - vec2( stepUv.x, 0.0), 0.0, 1.0)).rgb) * 0.16;
    c += lumaOf(texture(u_tex, clamp(uv + vec2(0.0,  stepUv.y), 0.0, 1.0)).rgb) * 0.16;
    c += lumaOf(texture(u_tex, clamp(uv - vec2(0.0,  stepUv.y), 0.0, 1.0)).rgb) * 0.16;
    return c;
}

// Smooth-stepped cel band quantization avoids harsh aliased stair-stepping
float softQuantize(float val, float bands) {
    float scaled = clamp(val, 0.0, 1.0) * bands;
    float idx = floor(scaled);
    float f = fract(scaled);
    float transition = smoothstep(0.42, 0.58, f);
    return (idx + transition) / bands;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    vec4 src = texture(u_tex, v_uv);

    float levels = clamp(u_levels > 0.0 ? u_levels : 6.0, 2.0, 14.0);
    float inkW = clamp(u_ink_weight >= 0.0 ? u_ink_weight : 1.0, 0.0, 2.5);
    float hatchMix = clamp(u_hatch_mix >= 0.0 ? u_hatch_mix : 0.35, 0.0, 1.0);
    float sat = clamp(u_saturation > 0.0 ? u_saturation : 1.28, 0.4, 2.0);

    // Pre-smooth color slightly via 5-tap cross to keep flat cel fills clean
    vec3 smoothCol = (
        src.rgb * 0.40 +
        texture(u_tex, clamp(v_uv + vec2( texel.x, 0.0), 0.0, 1.0)).rgb * 0.15 +
        texture(u_tex, clamp(v_uv - vec2( texel.x, 0.0), 0.0, 1.0)).rgb * 0.15 +
        texture(u_tex, clamp(v_uv + vec2(0.0,  texel.y), 0.0, 1.0)).rgb * 0.15 +
        texture(u_tex, clamp(v_uv - vec2(0.0,  texel.y), 0.0, 1.0)).rgb * 0.15
    );

    float origLuma = max(lumaOf(smoothCol), 1e-4);
    float quantLuma = softQuantize(origLuma, levels);

    // Preserve chromaticity while snapping brightness onto discrete cel bands
    vec3 celCol = smoothCol * (quantLuma / origLuma);
    float celL = lumaOf(celCol);
    celCol = mix(vec3(celL), celCol, sat);

    // Difference-of-Gaussians (DoG) produces crisp calligraphic ink contours
    float gSmall = blurLuma(v_uv, texel * 0.9);
    float gLarge = blurLuma(v_uv, texel * 2.4);
    float dog = gLarge - gSmall;
    float inkLine = smoothstep(0.022, 0.075, dog * (1.2 + 0.8 * inkW));

    // Subtle secondary diagonal cross-hatching inside deep shadow bands
    vec2 px = gl_FragCoord.xy;
    float h1 = 1.0 - smoothstep(0.15, 0.35, abs(fract((px.x + px.y) / 7.5) - 0.5));
    float h2 = 1.0 - smoothstep(0.15, 0.35, abs(fract((px.x - px.y) / 7.5) - 0.5));
    float shadowBand1 = 1.0 - smoothstep(0.18, 0.34, origLuma);
    float shadowBand2 = 1.0 - smoothstep(0.08, 0.18, origLuma);
    float hatch = clamp(h1 * shadowBand1 * 0.55 + h2 * shadowBand2 * 0.70, 0.0, 1.0) * hatchMix;

    vec3 inkColor = vec3(0.04, 0.045, 0.065);
    vec3 comic = mix(celCol, inkColor, clamp(inkLine * clamp(inkW, 0.0, 1.0) + hatch * 0.55, 0.0, 1.0));

    fragColor = vec4(clamp(comic + 0.0 * u_time, 0.0, 1.0), src.a);
}
