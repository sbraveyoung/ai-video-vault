#version 300 es
precision highp float;

// ============================================================================
// SHADER_90: Organic Film Scratch, Dust & Hair Procedural Overlay
//            (有机胶片划痕微尘与片门纤维叠加)
// Algorithm: Fully procedural 16mm/35mm archival celluloid gate wear engine:
//            1) Quantized 24fps film transport clock driving thin wandering
//               vertical projector-rail emulsion scratches (both bright base-
//               layer scratches and dark emulsion grooves);
//            2) Sparse single-frame organic dust specks & micro-debris flashes
//               shaped via jittered multi-cell distance fields;
//            3) Curved Bezier-arc projector gate hair vibrating subtly near
//               an edge corner + warm projector bulb micro-flicker & film grain.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_scratch_amt    - Vertical emulsion scratch intensity, 0.0..1.0 (默认 0.58)
//   u_dust_density   - Single-frame dust & speckle amount, 0.0..1.0 (默认 0.52)
//   u_hair_enable    - Subtle curved gate-hair visibility, 0.0..1.0 (默认 0.65)
//   u_flicker_amt    - Vintage projector lamp flicker, 0.0..0.25 (默认 0.06)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_scratch_amt;
uniform float u_dust_density;
uniform float u_hair_enable;
uniform float u_flicker_amt;

in vec2 v_uv;
out vec4 fragColor;

float hash11(float p) {
    p = fract(p * 0.1031);
    p *= p + 33.33;
    p *= p + p;
    return fract(p);
}

vec2 hash22(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.xx + p3.yz) * p3.zy);
}

// Signed distance to a curved quadratic projector gate-hair filament
float gateHairMask(vec2 uv, float frameIdx) {
    float vib = (hash11(frameIdx * 1.37) - 0.5) * 0.0028;
    vec2 p = uv - vec2(0.14 + vib, 0.12 - vib * 0.6);
    float minD = 1e4;
    for (int i = 0; i < 7; ++i) {
        float t = float(i) / 6.0;
        vec2 pt = vec2(t * 0.075 + 0.014 * sin(t * 5.2 + 0.4), t * 0.055 + 0.018 * cos(t * 4.1));
        minD = min(minD, length(p - pt));
    }
    return 1.0 - smoothstep(0.0011, 0.0026, minD);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    float scratchAmt = clamp(u_scratch_amt  >= 0.0 ? u_scratch_amt  : 0.58, 0.0, 1.0);
    float dustAmt    = clamp(u_dust_density >= 0.0 ? u_dust_density : 0.52, 0.0, 1.0);
    float hairVis    = clamp(u_hair_enable  >= 0.0 ? u_hair_enable  : 0.65, 0.0, 1.0);
    float flickAmt   = clamp(u_flicker_amt  >= 0.0 ? u_flicker_amt  : 0.06, 0.0, 0.3);

    vec4 src = texture(u_tex, v_uv);
    float frame = floor(u_time * 24.0);

    // 1. Procedural wandering vertical rail scratches (3 independent celluloid tracks)
    float brightScratch = 0.0, darkScratch = 0.0;
    for (int i = 0; i < 3; ++i) {
        float fi = float(i);
        float reelTick = floor(frame * (0.04 + 0.025 * fi) + fi * 13.7);
        float xTrack = clamp(hash11(reelTick + fi * 91.3) + (hash11(frame * 0.5 + fi * 27.1) - 0.5) * 0.006
                             + 0.0018 * sin(v_uv.y * (9.0 + fi * 4.0) + frame * 0.15), 0.04, 0.96);
        float segMask = smoothstep(0.25, 0.65, sin(v_uv.y * (5.0 + fi * 3.0) + hash11(frame + fi) * 6.28) * 0.5 + 0.5);
        float isOn = step(0.42 + fi * 0.14, hash11(floor(frame * 0.25) + fi * 41.0));
        float width = mix(0.00055, 0.00125, hash11(fi * 17.3 + reelTick));
        float line = (1.0 - smoothstep(width * 0.4, width * 1.8, abs(v_uv.x - xTrack))) * segMask * isOn;
        if (i == 1) darkScratch = max(darkScratch, line);
        else brightScratch = max(brightScratch, line);
    }

    // 2. Sparse single-frame irregular celluloid dust & micro-lint specks
    float dustDark = 0.0, dustBright = 0.0;
    vec2 cellGrid = vec2(v_uv.x * aspect, v_uv.y) * 26.0;
    vec2 cid = floor(cellGrid), cf = fract(cellGrid);
    vec2 rnd = hash22(cid + vec2(frame * 1.31, frame * 2.17));
    if (rnd.x > (0.986 - dustAmt * 0.022)) {
        vec2 center = 0.25 + 0.5 * hash22(cid * 3.1 + frame);
        float speckR = mix(0.04, 0.14, rnd.y);
        float speck = 1.0 - smoothstep(speckR * 0.45, speckR, length((cf - center) * vec2(1.0 + rnd.y * 1.4, 1.0)));
        if (rnd.y > 0.45) dustDark = speck; else dustBright = speck;
    }

    // 3. Curved aperture gate hair + projector shutter flicker + fine 24fps halide grain
    float hair = gateHairMask(v_uv, frame) * hairVis;
    float flicker = 1.0 + (hash11(frame * 0.87) - 0.5) * 2.0 * flickAmt;
    vec3 outRgb = src.rgb * flicker;
    outRgb = mix(outRgb, vec3(0.96, 0.93, 0.86), brightScratch * scratchAmt * 0.58);
    outRgb = mix(outRgb, outRgb * 0.38,          darkScratch   * scratchAmt * 0.65);
    outRgb = mix(outRgb, outRgb * 0.28,          dustDark      * dustAmt    * 0.80);
    outRgb = mix(outRgb, vec3(0.94, 0.91, 0.85), dustBright    * dustAmt    * 0.55);
    outRgb = mix(outRgb, vec3(0.06, 0.05, 0.05), hair * 0.72);
    outRgb += (hash11(dot(floor(v_uv * res * 0.7), vec2(12.9898, 78.233)) + frame) - 0.5) * 0.026;

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
