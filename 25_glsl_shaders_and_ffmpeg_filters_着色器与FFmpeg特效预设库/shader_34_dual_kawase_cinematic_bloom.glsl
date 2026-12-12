#version 300 es
precision highp float;

// ============================================================================
// SHADER_34: Dual-Kawase Cinematic Bloom Glow (双卡瓦塞电影级辉光散射)
// Algorithm: Single-pass multi-octave Dual-Kawase tent + half-pixel offset
//            upsampling filter with quadratic soft-knee highlight extraction
//            and filmic shoulder compression to prevent clipped highlights.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_threshold  - Luminance knee threshold, 0.2..1.0 (默认 0.65)
//   u_knee       - Soft threshold knee width, 0.05..0.5 (默认 0.22)
//   u_radius     - Base Dual-Kawase spread scale, 0.5..4.0 (默认 1.8)
//   u_intensity  - Bloom additive energy multiplier, 0.0..2.0 (默认 0.85)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_threshold;
uniform float u_knee;
uniform float u_radius;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

// Quadratic soft-knee bright-pass extractor (Karis / Unreal curve)
vec3 extractHighlight(vec3 c, float thresh, float knee) {
    float br = max(c.r, max(c.g, c.b));
    float soft = clamp(br - thresh + knee, 0.0, 2.0 * knee);
    soft = (soft * soft) / max(4.0 * knee, 1e-4);
    float contrib = max(soft, br - thresh) / max(br, 1e-4);
    return c * max(contrib, 0.0);
}

// 8-tap Dual-Kawase upsample tent kernel at octave step `scale`
vec3 kawaseOctave(vec2 uv, vec2 halfPixel, float scale, float thresh, float knee) {
    vec2 d = halfPixel * scale;
    vec3 sum = vec3(0.0);

    // 4 cardinal taps at 2x offset (weight 1 each)
    sum += extractHighlight(texture(u_tex, clamp(uv + vec2(-d.x * 2.0, 0.0), 0.0, 1.0)).rgb, thresh, knee);
    sum += extractHighlight(texture(u_tex, clamp(uv + vec2( d.x * 2.0, 0.0), 0.0, 1.0)).rgb, thresh, knee);
    sum += extractHighlight(texture(u_tex, clamp(uv + vec2(0.0, -d.y * 2.0), 0.0, 1.0)).rgb, thresh, knee);
    sum += extractHighlight(texture(u_tex, clamp(uv + vec2(0.0,  d.y * 2.0), 0.0, 1.0)).rgb, thresh, knee);

    // 4 diagonal taps at 1x offset (weight 2 each)
    sum += 2.0 * extractHighlight(texture(u_tex, clamp(uv + vec2(-d.x,  d.y), 0.0, 1.0)).rgb, thresh, knee);
    sum += 2.0 * extractHighlight(texture(u_tex, clamp(uv + vec2( d.x,  d.y), 0.0, 1.0)).rgb, thresh, knee);
    sum += 2.0 * extractHighlight(texture(u_tex, clamp(uv + vec2(-d.x, -d.y), 0.0, 1.0)).rgb, thresh, knee);
    sum += 2.0 * extractHighlight(texture(u_tex, clamp(uv + vec2( d.x, -d.y), 0.0, 1.0)).rgb, thresh, knee);

    return sum / 12.0;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 halfPixel = 0.5 / res;
    vec4 src = texture(u_tex, v_uv);

    float thresh = clamp(u_threshold > 0.0 ? u_threshold : 0.65, 0.1, 1.0);
    float knee = clamp(u_knee > 0.0 ? u_knee : 0.22, 0.02, 0.5);
    float rad = clamp(u_radius > 0.0 ? u_radius : 1.8, 0.5, 5.0);
    float energy = clamp(u_intensity > 0.0 ? u_intensity : 0.85, 0.0, 2.5);

    // 4-octave geometric cascade (2, 5, 11, 23 texels) emulating Kawase mip chain
    vec3 o1 = kawaseOctave(v_uv, halfPixel, 2.0  * rad, thresh, knee);
    vec3 o2 = kawaseOctave(v_uv, halfPixel, 5.5  * rad, thresh, knee);
    vec3 o3 = kawaseOctave(v_uv, halfPixel, 12.0 * rad, thresh, knee);
    vec3 o4 = kawaseOctave(v_uv, halfPixel, 24.0 * rad, thresh, knee);

    vec3 bloom = o1 * 0.42 + o2 * 0.30 + o3 * 0.18 + o4 * 0.10;

    // Gentle warm film halation tint in wide scatter lobes
    vec3 wideTint = mix(vec3(1.0), vec3(1.06, 0.98, 0.90), 0.35 + 0.05 * sin(u_time * 0.5));
    vec3 hdr = src.rgb + bloom * wideTint * energy;

    // Soft shoulder rolloff preserves highlight saturation without hard clipping
    vec3 finalCol = hdr / (vec3(1.0) + max(hdr - vec3(0.88), vec3(0.0)) * 0.55);
    fragColor = vec4(clamp(finalCol, 0.0, 1.0), src.a);
}
