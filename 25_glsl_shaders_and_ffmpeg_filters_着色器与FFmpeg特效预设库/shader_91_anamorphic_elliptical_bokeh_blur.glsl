#version 300 es
precision highp float;

// ============================================================================
// SHADER_91: Anamorphic Elliptical Bokeh Blur (宽银幕变形椭圆焦外虚化)
// Algorithm: Physically motivated 2x anamorphic squeeze aperture PSF kernel:
//            1) Samples a golden-angle spiral disc stretched vertically by the
//               anamorphic squeeze ratio (`u_squeeze`) for classic oval bokeh;
//            2) Applies mechanical cat's-eye optical vignetting clipping toward
//               frame corners so off-axis bokeh discs pinch naturally;
//            3) Highlight-weighted luminance blooming preserves specular orbs
//               without muddying midtone shadows.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_radius         - Blur kernel radius in pixels, 0.0..28.0 (默认 11.0)
//   u_squeeze        - Anamorphic vertical bokeh aspect, 1.0..2.6 (默认 2.0)
//   u_catseye        - Corner optical cat's-eye clipping, 0.0..1.0 (默认 0.55)
//   u_bloom          - Specular bokeh highlight lift, 0.0..3.0 (默认 1.45)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_radius;
uniform float u_squeeze;
uniform float u_catseye;
uniform float u_bloom;

in vec2 v_uv;
out vec4 fragColor;

const float GOLDEN_ANGLE = 2.39996323;

float luma709(vec3 c) {
    return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float radius  = clamp(u_radius > 0.0 ? u_radius : 11.0, 0.5, 32.0);
    float squeeze = clamp(u_squeeze >= 1.0 ? u_squeeze : 2.0, 1.0, 2.8);
    float catsEye = clamp(u_catseye >= 0.0 ? u_catseye : 0.55, 0.0, 1.0);
    float bloom   = clamp(u_bloom >= 0.0 ? u_bloom : 1.45, 0.0, 3.5);

    // Subtle organic focus-breathing modulation over time
    float breath = 1.0 + 0.025 * sin(u_time * 1.1);
    float rPx = radius * breath;

    vec2 centered = (v_uv - 0.5) * 2.0;
    float edgeDist = length(centered);
    vec2 edgeDir = edgeDist > 1e-4 ? (centered / edgeDist) : vec2(0.0);

    vec3 acc = vec3(0.0);
    float wSum = 0.0;

    const int TAPS = 28;
    for (int i = 0; i < TAPS; i++) {
        float fi = (float(i) + 0.5) / float(TAPS);
        float r = sqrt(fi);
        float theta = float(i) * GOLDEN_ANGLE;
        vec2 unitDisc = vec2(cos(theta), sin(theta)) * r;

        // Cat's-eye optical barrel occlusion clips the far side of off-axis bokeh
        float proj = dot(unitDisc, edgeDir);
        float catMask = smoothstep(0.95, 0.25, proj * edgeDist * catsEye * 1.35);

        // 2x Anamorphic vertical oval squeeze in pixel space
        vec2 offset = vec2(unitDisc.x / squeeze, unitDisc.y) * rPx * texel;
        vec2 suv = clamp(v_uv + offset, texel, 1.0 - texel);
        vec3 s = texture(u_tex, suv).rgb;

        // Specular highlight weighting for luminous oval bokeh orbs
        float lum = luma709(s);
        float specW = 1.0 + bloom * pow(max(lum - 0.42, 0.0), 2.4) * 5.5;
        float w = max(catMask, 0.06) * specW;

        acc += s * w;
        wSum += w;
    }

    vec3 outRgb = acc / max(wSum, 1e-4);
    float a = texture(u_tex, v_uv).a;
    fragColor = vec4(clamp(outRgb, 0.0, 1.0), a);
}
