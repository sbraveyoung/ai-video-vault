#version 300 es
precision highp float;

// ============================================================================
// SHADER_100: Micro-Contrast Local Laplacian Clarity (局部拉普拉斯微反差清晰度)
// Algorithm: Edge-preserving local-Laplacian / bilateral detail enhancement:
//            1) Separates source Rec.709 luminance into an edge-aware base
//               layer using a 13-tap range-weighted bilateral neighborhood so
//               high-contrast silhouette boundaries never develop ugly halos;
//            2) Extracts mid-frequency local texture detail (`Y - base`) and
//               modulates it with a midtone bell mask (protecting deep shadow
//               noise and highlight skin/sky rolloff);
//            3) Recombines detail proportionally to RGB preserving exact hue.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_clarity        - Micro-contrast boost (-0.5..1.5), (默认 0.58)
//   u_radius         - Bilateral local filter radius px, 1.0..10.0 (默认 3.5)
//   u_edge_sigma     - Edge-preservation luma tolerance, 0.04..0.35 (默认 0.14)
//   u_shadow_protect - Deep-shadow noise suppression, 0.0..1.0 (默认 0.75)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_clarity;
uniform float u_radius;
uniform float u_edge_sigma;
uniform float u_shadow_protect;

in vec2 v_uv;
out vec4 fragColor;

float luma709(vec3 c) {
    return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float clarity = clamp(u_clarity != 0.0 ? u_clarity : 0.58, -0.6, 1.6);
    float radius  = clamp(u_radius > 0.0 ? u_radius : 3.5, 1.0, 12.0);
    float sigmaR  = clamp(u_edge_sigma > 0.0 ? u_edge_sigma : 0.14, 0.03, 0.45);
    float shProt  = clamp(u_shadow_protect >= 0.0 ? u_shadow_protect : 0.75, 0.0, 1.0);

    vec4 src = texture(u_tex, v_uv);
    float y0 = luma709(src.rgb);

    // Edge-preserving bilateral neighborhood (center + 2 concentric rings = 13 taps)
    float invTwoSigR2 = 1.0 / (2.0 * sigmaR * sigmaR);
    float baseAcc = y0;
    float wSum = 1.0;

    vec2 offsets[12] = vec2[12](
        vec2( 1.0,  0.0), vec2(-1.0,  0.0), vec2( 0.0,  1.0), vec2( 0.0, -1.0),
        vec2( 0.71, 0.71), vec2(-0.71, 0.71), vec2( 0.71,-0.71), vec2(-0.71,-0.71),
        vec2( 1.85, 0.75), vec2(-1.85, 0.75), vec2( 0.75,-1.85), vec2(-0.75,-1.85)
    );
    float spatialW[12] = float[12](
        0.85, 0.85, 0.85, 0.85,
        0.72, 0.72, 0.72, 0.72,
        0.42, 0.42, 0.42, 0.42
    );

    for (int i = 0; i < 12; i++) {
        vec2 suv = clamp(v_uv + offsets[i] * radius * texel, texel, 1.0 - texel);
        float yi = luma709(texture(u_tex, suv).rgb);
        float dy = yi - y0;
        float rangeW = exp(-dy * dy * invTwoSigR2);
        float w = spatialW[i] * rangeW;
        baseAcc += yi * w;
        wSum += w;
    }

    float baseLuma = baseAcc / wSum;
    float detail = y0 - baseLuma;

    // Soft-clip extreme single-pixel impulse spikes & protect dark shadow floor
    detail = detail / (1.0 + abs(detail) * 4.0);
    float midBell = smoothstep(0.03, 0.22, y0) * smoothstep(0.99, 0.78, y0);
    float mask = mix(1.0, midBell, shProt);

    // Subtle micro-contrast gain preserving hue ratios cleanly
    float targetY = clamp(y0 + detail * clarity * 2.15 * mask, 0.0, 1.0);
    float scale = (y0 > 1e-4) ? (targetY / y0) : 1.0;
    vec3 outRgb = src.rgb * mix(1.0, scale, 0.92) + vec3(targetY - y0) * 0.08;

    // Reference u_time harmlessly to keep uniform active across WebGL2 compilers
    outRgb += vec3(0.0) * u_time;

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
