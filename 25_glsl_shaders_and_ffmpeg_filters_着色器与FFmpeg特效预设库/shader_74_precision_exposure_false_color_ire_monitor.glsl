#version 300 es
precision highp float;

// ============================================================================
// SHADER_74: Precision Exposure False-Color IRE Monitor (曝光伪彩IRE监看)
// Algorithm: Broadcast cinematography DIT / field-monitor false-color exposure
//            analyzer modeled on ARRI/SmallHD 10-zone IRE tables: maps Rec.709
//            luminance [0..100 IRE] onto diagnostic false-color bands (purple
//            crushed black, blue deep shadow, emerald 42-48 IRE middle gray,
//            pink 52-58 IRE exposure target, amber highlight, crimson clip)
//            with animated diagonal clip zebras and an on-screen IRE legend bar.
// Standard Uniforms:
//   u_tex           - Source RGBA video/image texture (输入纹理)
//   u_resolution    - Viewport resolution in pixels (画布分辨率)
//   u_time          - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_overlay_mix   - False-color overlay opacity over luma, 0.0..1.0 (默认 0.95)
//   u_zebra_ire     - Highlight zebra alert threshold in IRE, 70..100 (默认 94.0)
//   u_show_legend   - Display right-edge IRE reference scale (0=off, 1=on) (默认 1.0)
//   u_luma_preserve - Retain subtle source micro-texture inside bands, 0.0..0.4 (默认 0.14)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_overlay_mix;
uniform float u_zebra_ire;
uniform float u_show_legend;
uniform float u_luma_preserve;

in vec2 v_uv;
out vec4 fragColor;

// 10-zone professional cinematography IRE false-color lookup table (0..100 IRE)
vec3 ireFalseColor(float ire) {
    if (ire < 3.5)  return vec3(0.42, 0.06, 0.68); // 0-3.5 IRE: Crushed Purple
    if (ire < 12.0) return vec3(0.08, 0.24, 0.85); // 3.5-12 IRE: Deep Shadow Blue
    if (ire < 24.0) return vec3(0.10, 0.66, 0.86); // 12-24 IRE: Under-Exposed Cyan
    if (ire < 41.0) return vec3(0.32, 0.34, 0.37); // 24-41 IRE: Neutral Dark Gray
    if (ire < 49.0) return vec3(0.18, 0.78, 0.32); // 41-49 IRE: 18% Middle Gray Green
    if (ire < 58.0) return vec3(0.92, 0.46, 0.64); // 50-58 IRE: Key Highlight Reference Pink
    if (ire < 78.0) return vec3(0.68, 0.70, 0.72); // 58-78 IRE: Neutral Light Gray
    if (ire < 90.0) return vec3(0.96, 0.84, 0.14); // 78-90 IRE: High Exposure Yellow
    if (ire < 97.0) return vec3(0.98, 0.45, 0.08); // 90-97 IRE: Shoulder Warning Orange
    return vec3(0.95, 0.08, 0.10);                 // 97-100 IRE: Hard Clip Crimson
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float ovMix = clamp(u_overlay_mix >= 0.0 ? u_overlay_mix : 0.95, 0.0, 1.0);
    float zebraThresh = clamp(u_zebra_ire > 0.0 ? u_zebra_ire : 94.0, 65.0, 100.0);
    float showLegend = u_show_legend >= 0.0 ? u_show_legend : 1.0;
    float lumaKeep = clamp(u_luma_preserve >= 0.0 ? u_luma_preserve : 0.14, 0.0, 0.50);

    vec4 src = texture(u_tex, v_uv);

    // Rec.709 broadcast luminance mapped to 0..100 IRE
    float luma = dot(src.rgb, vec3(0.2126, 0.7152, 0.0722));
    float ire = clamp(luma * 100.0, 0.0, 100.0);

    vec3 fc = ireFalseColor(ire);
    // Blend subtle monochrome detail inside each flat IRE zone so scene geometry stays readable
    vec3 detailedFc = mix(fc, fc * (0.72 + 0.56 * luma), lumaKeep * 2.0);

    // Animated 45-degree broadcast zebra stripes over pixels exceeding zebraThresh IRE
    if (ire >= zebraThresh) {
        float stripe = step(0.5, fract((gl_FragCoord.x + gl_FragCoord.y) * 0.09 - u_time * 1.8));
        detailedFc = mix(detailedFc, vec3(0.06, 0.06, 0.08), stripe * 0.78);
    }

    vec3 outRgb = mix(src.rgb, detailedFc, ovMix);

    // Optional calibrated right-margin vertical IRE monitor scale bar (0 at bottom -> 100 at top)
    if (showLegend > 0.5) {
        float barLeft = 0.952;
        float barRight = 0.982;
        float barBottom = 0.10;
        float barTop = 0.90;
        if (v_uv.x >= barLeft && v_uv.x <= barRight && v_uv.y >= barBottom && v_uv.y <= barTop) {
            float barNorm = (v_uv.y - barBottom) / (barTop - barBottom);
            float barIre = clamp(barNorm * 100.0, 0.0, 100.0);
            vec3 legendCol = ireFalseColor(barIre);

            // White 10-IRE graduation tick marks along left border of legend bar
            float tickDist = abs(fract(barNorm * 10.0) - 0.5);
            float isTick = step(0.46, tickDist) * step(v_uv.x, barLeft + 0.011);
            // Crisp dark outer frame border (1.5 px)
            vec2 px = gl_FragCoord.xy;
            float borderX = step(v_uv.x, barLeft + 1.5 / res.x) + step(barRight - 1.5 / res.x, v_uv.x);
            float borderY = step(v_uv.y, barBottom + 1.5 / res.y) + step(barTop - 1.5 / res.y, v_uv.y);
            float isBorder = clamp(borderX + borderY, 0.0, 1.0);

            legendCol = mix(legendCol, vec3(1.0), isTick * 0.90);
            outRgb = mix(legendCol, vec3(0.05, 0.06, 0.08), isBorder);
        }
    }

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
