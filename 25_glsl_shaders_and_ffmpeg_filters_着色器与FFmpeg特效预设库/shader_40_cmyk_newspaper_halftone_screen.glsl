#version 300 es
precision highp float;

// ============================================================================
// SHADER_40: CMYK Newspaper Halftone Dot Screen (CMYK胶印报刊半调网点)
// Algorithm: True subtractive RGB->CMYK separation with classic offset-press
//            rosette screen angles (C=15 deg, M=75 deg, Y=0 deg, K=45 deg),
//            dot-gain modeling, warm newsprint paper fiber, and ink overprint.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_dot_density - Halftone screen lines across height, 40..220 (默认 110.0)
//   u_dot_gain    - Ink absorption spread on paper, 0.8..1.35 (默认 1.06)
//   u_paper_tone  - Warm vintage newsprint tint amount, 0.0..1.0 (默认 0.45)
//   u_intensity   - Mix ratio with original image, 0.0..1.0 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_dot_density;
uniform float u_dot_gain;
uniform float u_paper_tone;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

float hash21(vec2 p) {
    p = fract(p * vec2(127.1, 311.7));
    p += dot(p, p + 34.5);
    return fract(p.x * p.y);
}

mat2 rot2d(float deg) {
    float r = radians(deg);
    float c = cos(r);
    float s = sin(r);
    return mat2(c, -s, s, c);
}

// Compute anti-aliased halftone dot coverage for a single rotated ink plate
float halftonePlate(vec2 screenPos, float angleDeg, float freq, float inkCoverage) {
    vec2 rp = rot2d(angleDeg) * screenPos * freq;
    vec2 cell = fract(rp) - 0.5;
    float dist = length(cell);
    // Area of circle pi*r^2 = coverage => r = sqrt(coverage / pi) * 0.72
    float radius = sqrt(clamp(inkCoverage, 0.0, 1.0)) * 0.66;
    float aa = max(fwidth(dist), 0.035);
    return 1.0 - smoothstep(radius - aa, radius + aa, dist);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec4 src = texture(u_tex, v_uv);

    float density = clamp(u_dot_density > 0.0 ? u_dot_density : 110.0, 28.0, 260.0);
    float gain = clamp(u_dot_gain > 0.0 ? u_dot_gain : 1.06, 0.7, 1.45);
    float paperAmt = clamp(u_paper_tone >= 0.0 ? u_paper_tone : 0.45, 0.0, 1.0);
    float mixAmt = clamp(u_intensity > 0.0 ? u_intensity : 1.0, 0.0, 1.0);

    // RGB -> CMYK with Under-Color Removal (UCR) so blacks print cleanly on K plate
    vec3 rgb = clamp(src.rgb, 0.0, 1.0);
    float k = 1.0 - max(rgb.r, max(rgb.g, rgb.b));
    float invK = 1.0 / max(1.0 - k, 1e-4);
    float c = (1.0 - rgb.r - k) * invK;
    float m = (1.0 - rgb.g - k) * invK;
    float y = (1.0 - rgb.b - k) * invK;

    // Slight UCR adjustment keeps shadow rosettes crisp rather than muddy
    float kPlate = pow(clamp(k, 0.0, 1.0), 1.12) * gain;
    float cPlate = clamp(c * gain, 0.0, 1.0);
    float mPlate = clamp(m * gain, 0.0, 1.0);
    float yPlate = clamp(y * gain, 0.0, 1.0);

    vec2 screenPos = vec2(v_uv.x * aspect, v_uv.y);

    // Classic 4-color offset press rosette angles minimize moire interference
    float dotC = halftonePlate(screenPos, 15.0, density, cPlate);
    float dotM = halftonePlate(screenPos, 75.0, density, mPlate);
    float dotY = halftonePlate(screenPos,  0.0, density, yPlate);
    float dotK = halftonePlate(screenPos, 45.0, density, kPlate);

    // Subtractive CMYK ink absorption model over uncoated newsprint stock
    float paperFiber = (hash21(floor(gl_FragCoord.xy * 0.75)) - 0.5) * 0.045;
    vec3 paperBase = mix(vec3(0.985), vec3(0.945, 0.915, 0.855), paperAmt) + paperFiber;

    vec3 inkC = mix(vec3(1.0), vec3(0.06, 0.68, 0.90), dotC);
    vec3 inkM = mix(vec3(1.0), vec3(0.90, 0.14, 0.54), dotM);
    vec3 inkY = mix(vec3(1.0), vec3(0.97, 0.89, 0.12), dotY);
    vec3 inkK = mix(vec3(1.0), vec3(0.11, 0.11, 0.12), dotK);

    vec3 printed = paperBase * inkC * inkM * inkY * inkK + 0.0 * u_time;
    vec3 finalCol = mix(src.rgb, printed, mixAmt);
    fragColor = vec4(clamp(finalCol, 0.0, 1.0), src.a);
}
