#version 300 es
precision highp float;

// ============================================================================
// SHADER_39: Tilt-Shift Miniature Depth Blur (移轴微缩景观景深模糊)
// Algorithm: Rotatable planar Scheimpflug focal band computing signed circle-
//            of-confusion radius, evaluated via 24-tap Vogel golden-angle
//            bokeh spiral with bright highlight weighting and miniature chroma.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_focus_y    - Focal band vertical center in [0..1] (默认 0.50)
//   u_band_width - Sharp in-focus ribbon half-width, 0.04..0.35 (默认 0.14)
//   u_tilt_deg   - Focal plane tilt angle in degrees, -45..45 (默认 0.0)
//   u_max_blur   - Maximum out-of-focus bokeh radius in px, 2..28 (默认 14.0)
//   u_vibrance   - Miniature toy-scale saturation boost, 0.0..0.6 (默认 0.25)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_focus_y;
uniform float u_band_width;
uniform float u_tilt_deg;
uniform float u_max_blur;
uniform float u_vibrance;

in vec2 v_uv;
out vec4 fragColor;

vec3 adjustVibrance(vec3 col, float amt) {
    float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
    float maxC = max(col.r, max(col.g, col.b));
    float minC = min(col.r, min(col.g, col.b));
    float sat = maxC - minC;
    float boost = 1.0 + amt * (1.0 - sat);
    return mix(vec3(luma), col, boost);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    vec4 src = texture(u_tex, v_uv);

    float focusY = clamp(u_focus_y > 0.0 ? u_focus_y : 0.50, 0.05, 0.95);
    float band = clamp(u_band_width > 0.0 ? u_band_width : 0.14, 0.03, 0.40);
    float tilt = radians(clamp(u_tilt_deg, -60.0, 60.0));
    float maxRad = clamp(u_max_blur > 0.0 ? u_max_blur : 14.0, 1.0, 32.0);
    float vib = clamp(u_vibrance >= 0.0 ? u_vibrance : 0.25, 0.0, 0.7);

    // Signed perpendicular distance from tilted focal line passing through (0.5, focusY)
    vec2 centered = v_uv - vec2(0.5, focusY);
    float distToPlane = abs(-centered.x * sin(tilt) + centered.y * cos(tilt));

    // Smooth quadratic Circle-of-Confusion ramp outside focal band
    float coc = smoothstep(band, band + 0.34, distToPlane);
    coc = pow(coc, 1.15);
    float radiusPx = coc * maxRad;

    vec3 outCol = src.rgb;
    if (radiusPx > 0.35) {
        const int SAMPLES = 24;
        const float GOLDEN_ANGLE = 2.39996323;
        float startAngle = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) * 6.2831853 + 0.0 * u_time;

        vec3 accum = vec3(0.0);
        float wSum = 0.0;
        for (int i = 0; i < SAMPLES; i++) {
            float fi = float(i) + 0.5;
            float rNorm = sqrt(fi / float(SAMPLES));
            float theta = fi * GOLDEN_ANGLE + startAngle;
            vec2 off = vec2(cos(theta), sin(theta)) * (rNorm * radiusPx) * texel;
            vec3 s = texture(u_tex, clamp(v_uv + off, 0.0, 1.0)).rgb;

            // Optical bokeh highlight emphasis (prevents dull gray disc averaging)
            float l = dot(s, vec3(0.2126, 0.7152, 0.0722));
            float w = 1.0 + pow(max(l - 0.65, 0.0), 2.0) * 3.5;
            accum += s * w;
            wSum += w;
        }
        outCol = accum / max(wSum, 1e-5);
    }

    // Miniature diorama color punch & gentle contrast curve
    outCol = adjustVibrance(outCol, vib);
    outCol = smoothstep(vec3(-0.04), vec3(1.04), outCol);

    fragColor = vec4(clamp(outCol, 0.0, 1.0), src.a);
}
