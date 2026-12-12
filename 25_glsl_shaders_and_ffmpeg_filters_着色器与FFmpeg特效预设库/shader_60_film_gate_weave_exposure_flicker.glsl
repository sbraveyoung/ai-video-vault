#version 300 es
precision highp float;

// ============================================================================
// SHADER_60: Film Print Gate-Weave & Subtle Exposure Flicker (35mm片门抖动闪烁)
// Algorithm: Authentic mechanical 35mm theatrical projection gate instability:
//            24fps quantized sub-pixel horizontal/vertical registration weave,
//            organic shutter exposure flicker, fine silver-halide emulsion
//            grain weighted in midtones, and subtle projector aperture vignette.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_weave_px   - Peak mechanical gate weave amplitude in px, 0.0..6.0 (默认 1.8)
//   u_flicker    - Frame-to-frame exposure flicker depth, 0.0..0.25 (默认 0.055)
//   u_grain      - 35mm photochemical emulsion grain amount, 0.0..0.20 (默认 0.045)
//   u_fps        - Projection cadence for discrete frame quantization, 12..30 (默认 24.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_weave_px;
uniform float u_flicker;
uniform float u_grain;
uniform float u_fps;

in vec2 v_uv;
out vec4 fragColor;

float hash11(float p) {
    p = fract(p * 0.1031);
    p *= p + 33.33;
    p *= p + p;
    return fract(p);
}

float hash21(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

// Smooth cubic interpolation across discrete film frames for realistic gate inertia
float smoothFrameNoise(float frameFloat, float seed) {
    float f0 = floor(frameFloat);
    float frac = fract(frameFloat);
    float u = frac * frac * (3.0 - 2.0 * frac);
    float a = hash11(f0 + seed) * 2.0 - 1.0;
    float b = hash11(f0 + 1.0 + seed) * 2.0 - 1.0;
    return mix(a, b, u);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float weavePx = clamp(u_weave_px >= 0.0 ? u_weave_px : 1.8, 0.0, 8.0);
    float flickerAmt = clamp(u_flicker >= 0.0 ? u_flicker : 0.055, 0.0, 0.30);
    float grainAmt = clamp(u_grain >= 0.0 ? u_grain : 0.045, 0.0, 0.25);
    float fps = clamp(u_fps > 0.0 ? u_fps : 24.0, 8.0, 60.0);

    float frameStep = floor(u_time * fps);
    float slowDrift = u_time * (fps * 0.18);

    // Combine slow sprocket-rail lateral wander + tiny per-frame registration jitter
    float weaveX = (smoothFrameNoise(slowDrift, 11.7) * 0.72 + (hash11(frameStep * 1.13 + 3.1) - 0.5) * 0.56) * weavePx;
    float weaveY = (smoothFrameNoise(slowDrift * 0.85, 29.3) * 0.52 + (hash11(frameStep * 1.71 + 9.4) - 0.5) * 0.48) * weavePx * 0.65;

    // Tiny micro-overscan prevents edge pixel reveal during mechanical gate weave
    float overscan = 1.0 - (weavePx * 2.2) / min(res.x, res.y);
    vec2 wovenUv = (v_uv - 0.5) * overscan + 0.5 + vec2(weaveX, weaveY) * texel;

    // Gentle rotational micro-tilt (+/- 0.08 deg) from film gate spring tension
    float microAngle = smoothFrameNoise(slowDrift * 0.6, 53.9) * 0.0014 * weavePx;
    float c = cos(microAngle);
    float s = sin(microAngle);
    vec2 centered = wovenUv - 0.5;
    wovenUv = mat2(c, -s, s, c) * centered + 0.5;

    vec4 src = texture(u_tex, clamp(wovenUv, 0.0, 1.0));

    // Organic tungsten bulb & rotary shutter exposure flicker + slight warm/cool drift
    float rawFlicker = (hash11(frameStep * 2.37 + 17.0) - 0.5) * 1.3 + smoothFrameNoise(slowDrift * 1.4, 71.2) * 0.5;
    float exposureMul = 1.0 + rawFlicker * flickerAmt;
    vec3 colorTempDrift = vec3(1.0 + rawFlicker * flickerAmt * 0.22, 1.0, 1.0 - rawFlicker * flickerAmt * 0.18);

    vec3 col = src.rgb * exposureMul * colorTempDrift;

    // Bell-shaped film grain envelope (peaks in midtones, quiet in crushed blacks & clipped highlights)
    float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
    float grainResponse = 4.0 * luma * (1.0 - luma);
    float g1 = hash21(floor(gl_FragCoord.xy) + frameStep * 13.37);
    float g2 = hash21(floor(gl_FragCoord.xy * 0.5) + frameStep * 29.11);
    float triGrain = (g1 + g2 - 1.0); // Triangular PDF approximates Gaussian silver grain
    col += vec3(triGrain) * grainAmt * (0.35 + 0.65 * grainResponse);

    // Subtle soft-corner projector gate aperture falloff
    vec2 gateP = (v_uv - 0.5) * 2.0;
    float gateMask = clamp(1.0 - pow(dot(gateP, gateP) * 0.48, 2.2) * 0.18, 0.0, 1.0);
    col *= gateMask;

    fragColor = vec4(clamp(col, 0.0, 1.0), src.a);
}
