#version 300 es
precision highp float;

// ============================================================================
// SHADER_41: Luminance Matrix Glyph/Block Quantizer (亮度矩阵字形块量化器)
// Algorithm: Downsamples frame into discrete character cells, maps cell luma
//            to an 8-level procedural 5x5 bitmap glyph ramp (dot -> colon ->
//            plus -> cross -> hash -> full block) with optional phosphor tint.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_cell_px    - Cell width/height in pixels, 6.0..28.0 (默认 10.0)
//   u_mono_mix   - Blend from source RGB (0.0) to emerald matrix phosphor (1.0, 默认 0.65)
//   u_contrast   - Luma curve gain before glyph quantization, 0.6..2.2 (默认 1.2)
//   u_intensity  - Wet/dry blend with original frame, 0.0..1.0 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_cell_px;
uniform float u_mono_mix;
uniform float u_contrast;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

// Evaluates bit (gx, gy) inside a 25-bit packed 5x5 glyph mask
float sampleGlyphBit(int bitmap, ivec2 g) {
    if (g.x < 0 || g.x > 4 || g.y < 0 || g.y > 4) return 0.0;
    int bitIndex = g.y * 5 + g.x;
    return float((bitmap >> bitIndex) & 1);
}

// 8 density-ordered 5x5 geometric ASCII/block glyphs (zero text letters, pure symbols)
int selectGlyphBitmap(int level) {
    if (level <= 0) return 0;          // empty
    if (level == 1) return 4096;       // center dot (2,2)
    if (level == 2) return 131200;     // vertical colon
    if (level == 3) return 465672;     // minus / small dash
    if (level == 4) return 4329604;    // plus (+)
    if (level == 5) return 18157905;   // diagonal cross (X)
    if (level == 6) return 11512810;   // dense grid (#)
    return 33554431;                   // solid 5x5 block
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec4 orig = texture(u_tex, v_uv);

    float cellPx = clamp(u_cell_px > 0.0 ? u_cell_px : 10.0, 5.0, 32.0);
    float monoMix = clamp(u_mono_mix >= 0.0 ? u_mono_mix : 0.65, 0.0, 1.0);
    float contrast = clamp(u_contrast > 0.0 ? u_contrast : 1.2, 0.5, 2.5);
    float mixAmt = clamp(u_intensity > 0.0 ? u_intensity : 1.0, 0.0, 1.0);

    vec2 px = v_uv * res;
    vec2 cellIdx = floor(px / cellPx);
    vec2 cellCenterUv = clamp((cellIdx + 0.5) * cellPx / res, 0.0, 1.0);
    vec2 localUv = fract(px / cellPx);

    // 4-tap box average inside each cell for temporal stability
    vec2 qOff = 0.25 * cellPx / res;
    vec3 cellRgb = 0.25 * (
        texture(u_tex, clamp(cellCenterUv + vec2(-qOff.x, -qOff.y), 0.0, 1.0)).rgb +
        texture(u_tex, clamp(cellCenterUv + vec2( qOff.x, -qOff.y), 0.0, 1.0)).rgb +
        texture(u_tex, clamp(cellCenterUv + vec2(-qOff.x,  qOff.y), 0.0, 1.0)).rgb +
        texture(u_tex, clamp(cellCenterUv + vec2( qOff.x,  qOff.y), 0.0, 1.0)).rgb
    );

    float luma = dot(cellRgb, vec3(0.2126, 0.7152, 0.0722));
    float shaped = clamp((luma - 0.5) * contrast + 0.5, 0.0, 1.0);
    int level = int(clamp(floor(shaped * 7.999), 0.0, 7.0));

    // Map local [0..1] cell with 1-subpixel margin into 5x5 glyph matrix
    ivec2 g = ivec2(floor(localUv * 6.0 - 0.5));
    float glyphOn = sampleGlyphBit(selectGlyphBitmap(level), g);

    // Subtle vertical rain-scan sweep wave across columns
    float colPhase = fract(sin(cellIdx.x * 12.9898) * 43758.5453);
    float sweep = 0.88 + 0.12 * sin(cellIdx.y * 0.22 - u_time * 3.2 + colPhase * 6.2831);

    vec3 phosphor = mix(vec3(0.03, 0.14, 0.09), vec3(0.22, 0.98, 0.62), shaped) * sweep;
    vec3 glyphCol = mix(cellRgb * 1.15, phosphor, monoMix);
    vec3 bgCol = mix(cellRgb * 0.08, vec3(0.01, 0.035, 0.025), monoMix);

    vec3 quantized = mix(bgCol, glyphCol, glyphOn);
    fragColor = vec4(clamp(mix(orig.rgb, quantized, mixAmt), 0.0, 1.0), orig.a);
}
