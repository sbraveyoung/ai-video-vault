#version 300 es
precision highp float;

// ============================================================================
// SHADER_86: Vintage Polaroid Faded-Black Lift & Warm Cast (复古拍立得褪黑暖调)
// Algorithm: Authentic SX-70 / 600 instant integral-film photochemical model:
//            1) Characteristic matte black-floor lift (`u_fade_lift`) infused
//               with subtle oxidized cyan-slate dye crossover in deep shadows;
//            2) Creamy warm ivory-amber midtone & highlight emulsion roll-off
//               with gentle red-magenta channel cross-coupling;
//            3) Subtle plastic-meniscus corner softness, warm corner fade
//               vignette, and delicate instant-film organic micro-grain.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_fade_lift      - Matte black-floor toe lift, 0.0..0.18 (默认 0.082)
//   u_warm_cast      - Creamy vintage yellow-amber cast, 0.0..1.0 (默认 0.65)
//   u_cyan_shadow    - Oxidized cool-teal shadow split, 0.0..1.0 (默认 0.48)
//   u_vignette_amt   - Meniscus lens corner shading, 0.0..0.8 (默认 0.38)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_fade_lift;
uniform float u_warm_cast;
uniform float u_cyan_shadow;
uniform float u_vignette_amt;

in vec2 v_uv;
out vec4 fragColor;

float hash21(vec2 p) {
    p = fract(p * vec2(234.34, 435.345));
    p += dot(p, p + 34.23);
    return fract(p.x * p.y);
}

// Per-channel characteristic instant-film D-logE response (lifted toe, soft shoulder)
float instantCurve(float x, float lift, float shoulder, float gammaExp) {
    float g = pow(clamp(x, 0.0, 1.0), gammaExp);
    float s = g * g * (3.0 - 2.0 * g);
    float shaped = mix(g, s, 0.42);
    return lift + shaped * (shoulder - lift);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float fadeLift   = clamp(u_fade_lift    >= 0.0 ? u_fade_lift    : 0.082, 0.0, 0.22);
    float warmCast   = clamp(u_warm_cast    >= 0.0 ? u_warm_cast    : 0.65,  0.0, 1.0);
    float cyanShadow = clamp(u_cyan_shadow  >= 0.0 ? u_cyan_shadow  : 0.48,  0.0, 1.0);
    float vigAmt     = clamp(u_vignette_amt >= 0.0 ? u_vignette_amt : 0.38,  0.0, 0.9);

    vec2 centered = v_uv - 0.5;
    float r2 = dot(centered, centered);

    // Subtle vintage single-element plastic lens softness toward corners
    float softMask = smoothstep(0.08, 0.45, r2);
    vec2 blurOff = texel * (1.2 + 2.4 * softMask);
    vec4 src = texture(u_tex, v_uv);
    vec3 softRgb = (
        src.rgb * 0.44 +
        texture(u_tex, clamp(v_uv + vec2( blurOff.x, 0.0), texel, 1.0 - texel)).rgb * 0.14 +
        texture(u_tex, clamp(v_uv + vec2(-blurOff.x, 0.0), texel, 1.0 - texel)).rgb * 0.14 +
        texture(u_tex, clamp(v_uv + vec2(0.0,  blurOff.y), texel, 1.0 - texel)).rgb * 0.14 +
        texture(u_tex, clamp(v_uv + vec2(0.0, -blurOff.y), texel, 1.0 - texel)).rgb * 0.14
    );
    vec3 rgb = mix(src.rgb, softRgb, softMask * 0.55);

    // Slight nostalgic desaturation typical of aged integral-film dye layers
    float lum = dot(rgb, vec3(0.2126, 0.7152, 0.0722));
    rgb = mix(vec3(lum), rgb, 0.84);

    // Cross-coupled channel curves: lifted cool-slate blue toe + creamy yellow-ivory shoulder
    float rLift = fadeLift * (0.82 - 0.12 * cyanShadow);
    float gLift = fadeLift * (0.96 + 0.06 * cyanShadow);
    float bLift = fadeLift * (1.12 + 0.28 * cyanShadow);

    float rPeak = mix(0.96, 0.985, warmCast);
    float gPeak = mix(0.95, 0.955, warmCast);
    float bPeak = mix(0.93, 0.865, warmCast);

    vec3 polaroid;
    polaroid.r = instantCurve(rgb.r, rLift, rPeak, 0.94);
    polaroid.g = instantCurve(rgb.g, gLift, gPeak, 0.98);
    polaroid.b = instantCurve(rgb.b, bLift, bPeak, 1.06);

    // Subtle midtone honey-cream dye tint (characteristic warm Polaroid nostalgia)
    float midWeight = 4.0 * lum * (1.0 - lum);
    polaroid += vec3(0.036, 0.022, -0.024) * midWeight * warmCast;

    // Gentle asymmetric warm corner fade + subtle darkening meniscus vignette
    float cornerVig = 1.0 - vigAmt * smoothstep(0.06, 0.52, r2);
    polaroid *= mix(vec3(0.94, 0.91, 0.88), vec3(1.0), cornerVig);

    // Fine organic instant-paper emulsion speckle (frozen or 12fps subtle breath)
    vec2 gCell = floor(v_uv * res * 0.68) + floor(u_time * 12.0) * 11.3;
    float grain = (hash21(gCell) - 0.5) * 0.028;
    polaroid += grain * (0.55 + 0.45 * (1.0 - lum));

    fragColor = vec4(clamp(polaroid, 0.0, 1.0), src.a);
}
