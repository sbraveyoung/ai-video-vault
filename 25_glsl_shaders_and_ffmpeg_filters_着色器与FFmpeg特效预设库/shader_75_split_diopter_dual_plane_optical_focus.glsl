#version 300 es
precision highp float;

// ============================================================================
// SHADER_75: Split-Diopter Dual-Plane Optical Focus Blend (分光双焦平面融合)
// Algorithm: Signature suspense-cinema split-diopter half-lens optical effect:
//            splits the frame along an orientable optical boundary where both
//            near-field and far-field halves remain razor sharp while a narrow
//            central refraction seam exhibits realistic soft optical blur,
//            micro-magnification step (+4% diopter power on near side), and
//            subtle internal lens-edge glare dispersion.
// Standard Uniforms:
//   u_tex          - Source RGBA video/image texture (输入纹理)
//   u_resolution   - Viewport resolution in pixels (画布分辨率)
//   u_time         - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_split_pos    - Normalized seam position along axis, 0.2..0.8 (默认 0.50)
//   u_split_angle  - Optical split line tilt in degrees, -60..60 (默认 -6.0)
//   u_seam_width   - Soft transition blur seam width, 0.02..0.22 (默认 0.085)
//   u_diopter_zoom - Near-side close-up diopter magnification, 0.0..0.10 (默认 0.038)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_split_pos;
uniform float u_split_angle;
uniform float u_seam_width;
uniform float u_diopter_zoom;

in vec2 v_uv;
out vec4 fragColor;

// Directional optical blur across the beveled glass edge of the half-diopter lens
vec3 sampleSeamBlur(vec2 uv, vec2 axisPerp, vec2 texel, float blurPx) {
    vec3 accum = vec3(0.0);
    float wSum = 0.0;
    for (int i = -6; i <= 6; ++i) {
        float fi = float(i) / 6.0;
        float w = exp(-fi * fi * 2.2);
        vec2 off = axisPerp * (fi * blurPx) * texel;
        // Slight longitudinal optical spread along seam axis as well
        vec2 tangent = vec2(-axisPerp.y, axisPerp.x) * (fi * blurPx * 0.35) * texel;
        accum += texture(u_tex, clamp(uv + off + tangent, texel, 1.0 - texel)).rgb * w;
        wSum += w;
    }
    return accum / max(wSum, 1e-4);
}

// Crisp unsharp micro-focus boost applied independently on each sharp focal plane
vec3 sharpenPlane(vec2 uv, vec2 texel, float amt) {
    vec3 c = texture(u_tex, clamp(uv, texel, 1.0 - texel)).rgb;
    vec3 n = texture(u_tex, clamp(uv + vec2(0.0,  texel.y), texel, 1.0 - texel)).rgb;
    vec3 s = texture(u_tex, clamp(uv + vec2(0.0, -texel.y), texel, 1.0 - texel)).rgb;
    vec3 e = texture(u_tex, clamp(uv + vec2( texel.x, 0.0), texel, 1.0 - texel)).rgb;
    vec3 w = texture(u_tex, clamp(uv + vec2(-texel.x, 0.0), texel, 1.0 - texel)).rgb;
    vec3 lap = c * 4.0 - (n + s + e + w);
    return clamp(c + lap * amt, 0.0, 1.0);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float splitPos = clamp(u_split_pos > 0.0 ? u_split_pos : 0.50, 0.15, 0.85);
    float angRad = radians(u_split_angle != 0.0 ? u_split_angle : -6.0);
    float seamW = clamp(u_seam_width > 0.0 ? u_seam_width : 0.085, 0.015, 0.28);
    float zoomAmt = clamp(u_diopter_zoom >= 0.0 ? u_diopter_zoom : 0.038, 0.0, 0.12);

    // Compute signed distance to the tilted optical split-diopter seam
    vec2 seamNormal = vec2(cos(angRad), sin(angRad));
    vec2 pivot = vec2(splitPos, 0.5);
    float signedDist = dot(v_uv - pivot, seamNormal);

    // Near-plane (left/diopter side: signedDist < 0) receives subtle close-up magnification
    float diopterMask = smoothstep(seamW * 0.55, -seamW * 0.55, signedDist);
    vec2 nearAnchor = vec2(splitPos * 0.5, 0.5);
    vec2 nearUv = (v_uv - nearAnchor) * (1.0 - zoomAmt) + nearAnchor;
    vec2 farUv = v_uv;

    // Both focal planes stay tack-sharp (classic De Palma / thriller dual-plane tension)
    vec3 sharpNear = sharpenPlane(nearUv, texel, 0.26);
    vec3 sharpFar  = sharpenPlane(farUv,  texel, 0.18);
    vec3 dualSharp = mix(sharpFar, sharpNear, diopterMask);

    // Narrow soft refraction smear centered directly over the physical half-lens rim
    float seamProfile = exp(-pow(signedDist / (seamW * 0.42), 2.0));
    vec2 blendUv = mix(farUv, nearUv, diopterMask);
    float blurRadius = mix(2.0, 18.0, seamProfile);
    vec3 seamBlurred = sampleSeamBlur(blendUv, seamNormal, texel, blurRadius);

    // Subtle glass-bevel chromatic dispersion & warm grazing edge veil across seam
    float dispOff = 3.2 * seamProfile;
    float edgeR = texture(u_tex, clamp(blendUv + seamNormal * dispOff * texel, texel, 1.0 - texel)).r;
    float edgeB = texture(u_tex, clamp(blendUv - seamNormal * dispOff * texel, texel, 1.0 - texel)).b;
    vec3 chromaticSeam = vec3(
        mix(seamBlurred.r, edgeR, 0.35),
        seamBlurred.g,
        mix(seamBlurred.b, edgeB, 0.35)
    );

    // Soft glass-edge internal bounce veil (very gentle, never blocks readability)
    float seamSheen = seamProfile * (0.045 + 0.015 * sin(u_time * 0.9 + v_uv.y * 4.0));
    vec3 outRgb = mix(dualSharp, chromaticSeam, seamProfile * 0.88) + vec3(0.96, 0.98, 1.00) * seamSheen;

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), texture(u_tex, v_uv).a);
}
