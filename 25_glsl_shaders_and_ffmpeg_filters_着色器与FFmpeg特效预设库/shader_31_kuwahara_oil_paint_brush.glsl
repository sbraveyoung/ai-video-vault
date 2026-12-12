#version 300 es
precision highp float;

// ============================================================================
// SHADER_31: Kuwahara Oil-Paint Brush Filter (库瓦哈拉油画笔触滤镜)
// Algorithm: Classic 4-quadrant nonlinear edge-preserving Kuwahara filter with
//            optional smoothed quadrant weighting for painterly brush strokes.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_radius     - Brush kernel radius in texels, 1.0..6.0 (默认 4.0)
//   u_sharpness  - Exponent controlling quadrant selection crispness, 1.0..16.0 (默认 8.0)
//   u_intensity  - Wet/dry blend amount with original frame, 0.0..1.0 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_radius;
uniform float u_sharpness;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

float calcLuma(vec3 c) {
    return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

// Compute mean RGB and scalar luminance variance over an axis-aligned sub-quadrant
void sampleQuadrant(vec2 uv, vec2 texel, ivec2 startOff, ivec2 endOff,
                    out vec3 meanCol, out float variance) {
    vec3 sum = vec3(0.0);
    vec3 sumSq = vec3(0.0);
    float count = 0.0;

    for (int j = startOff.y; j <= endOff.y; j++) {
        for (int i = startOff.x; i <= endOff.x; i++) {
            vec2 sampleUv = clamp(uv + vec2(float(i), float(j)) * texel, 0.0, 1.0);
            vec3 c = texture(u_tex, sampleUv).rgb;
            sum += c;
            sumSq += c * c;
            count += 1.0;
        }
    }

    meanCol = sum / max(count, 1.0);
    vec3 varRgb = max(sumSq / max(count, 1.0) - meanCol * meanCol, vec3(0.0));
    variance = calcLuma(varRgb);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    vec4 src = texture(u_tex, v_uv);

    float radF = clamp(u_radius > 0.0 ? u_radius : 4.0, 1.0, 6.0);
    int r = int(floor(radF + 0.5));
    float qExp = clamp(u_sharpness > 0.0 ? u_sharpness : 8.0, 1.0, 16.0);
    float mixAmt = clamp(u_intensity > 0.0 ? u_intensity : 1.0, 0.0, 1.0);

    vec3 m0, m1, m2, m3;
    float v0, v1, v2, v3;

    // Four overlapping corners sharing the center pixel
    sampleQuadrant(v_uv, texel, ivec2(-r, -r), ivec2(0, 0), m0, v0);
    sampleQuadrant(v_uv, texel, ivec2(0, -r),  ivec2(r, 0), m1, v1);
    sampleQuadrant(v_uv, texel, ivec2(-r, 0),  ivec2(0, r), m2, v2);
    sampleQuadrant(v_uv, texel, ivec2(0, 0),   ivec2(r, r), m3, v3);

    // Smooth inverse-variance weighting avoids temporal block popping
    float eps = 1e-4;
    float w0 = 1.0 / pow(v0 + eps, 0.5 * qExp);
    float w1 = 1.0 / pow(v1 + eps, 0.5 * qExp);
    float w2 = 1.0 / pow(v2 + eps, 0.5 * qExp);
    float w3 = 1.0 / pow(v3 + eps, 0.5 * qExp);

    float wSum = w0 + w1 + w2 + w3;
    vec3 painted = (m0 * w0 + m1 * w1 + m2 * w2 + m3 * w3) / max(wSum, 1e-6);

    // Subtle canvas weave relief modulated by luminance gradient
    vec2 canvasCoord = v_uv * res * 0.25;
    float weave = (sin(canvasCoord.x * 1.7) * sin(canvasCoord.y * 1.7)) * 0.015;
    painted = clamp(painted + vec3(weave * (0.6 + 0.4 * sin(u_time * 0.1))), 0.0, 1.0);

    vec3 finalCol = mix(src.rgb, painted, mixAmt);
    fragColor = vec4(finalCol, src.a);
}
