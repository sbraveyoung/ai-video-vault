#version 300 es
precision highp float;

// ============================================================================
// SHADER_32: Edge-Preserving Bilateral Surface Smoother (保边双边滤波柔化器)
// Algorithm: 2D joint spatial-Gaussian x color-range-Gaussian bilateral filter
//            over a 9x9 window; denoises flat surfaces while preserving sharp
//            architectural, product, and landscape boundaries.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_sigma_spatial - Spatial Gaussian sigma in texels, 0.8..4.5 (默认 2.4)
//   u_sigma_range   - Color range Gaussian sigma in [0..1], 0.03..0.35 (默认 0.11)
//   u_intensity     - Blend factor with original source, 0.0..1.0 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_sigma_spatial;
uniform float u_sigma_range;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

float gauss(float x, float sigma) {
    return exp(-(x * x) / (2.0 * sigma * sigma));
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    vec4 centerSample = texture(u_tex, v_uv);
    vec3 centerCol = centerSample.rgb;

    float sigS = clamp(u_sigma_spatial > 0.0 ? u_sigma_spatial : 2.4, 0.5, 5.0);
    float sigR = clamp(u_sigma_range > 0.0 ? u_sigma_range : 0.11, 0.02, 0.45);
    float mixAmt = clamp(u_intensity > 0.0 ? u_intensity : 1.0, 0.0, 1.0);

    float invTwoSigS2 = 0.5 / (sigS * sigS);
    float invTwoSigR2 = 0.5 / (sigR * sigR);

    vec3 accum = vec3(0.0);
    float weightSum = 0.0;

    // 9x9 separable-distance bilateral kernel with perceptual RGB range metric
    const vec3 lumaWeights = vec3(0.299, 0.587, 0.114);
    for (int dy = -4; dy <= 4; dy++) {
        for (int dx = -4; dx <= 4; dx++) {
            float d2 = float(dx * dx + dy * dy);
            float wSpatial = exp(-d2 * invTwoSigS2);

            vec2 offsetUv = clamp(v_uv + vec2(float(dx), float(dy)) * texel, 0.0, 1.0);
            vec3 sampleCol = texture(u_tex, offsetUv).rgb;

            vec3 diff = sampleCol - centerCol;
            float colorDist2 = dot(diff * diff, lumaWeights) * 3.0;
            float wRange = exp(-colorDist2 * invTwoSigR2);

            float w = wSpatial * wRange;
            accum += sampleCol * w;
            weightSum += w;
        }
    }

    vec3 smoothed = accum / max(weightSum, 1e-6);

    // Preserve fine high-frequency micro-contrast only on true edges
    float edgeDelta = length(centerCol - smoothed);
    float microBoost = smoothstep(sigR * 0.6, sigR * 2.2, edgeDelta) * 0.12;
    vec3 refined = clamp(smoothed + (centerCol - smoothed) * microBoost + 0.0 * u_time, 0.0, 1.0);

    fragColor = vec4(mix(centerCol, refined, mixAmt), centerSample.a);
}
