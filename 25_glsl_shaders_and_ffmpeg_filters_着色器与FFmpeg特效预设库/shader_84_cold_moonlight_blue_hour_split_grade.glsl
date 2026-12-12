#version 300 es
precision highp float;

// ============================================================================
// SHADER_84: Cold Moonlight Blue-Hour Shadow Split-Grade (冷月光蓝调时刻分离调色)
// Algorithm: Photometric twilight & nocturnal lunar color science:
//            1) Simulates human scotopic Purkinje vision shift (rods boost
//               cyan-blue sensitivity ~507nm while attenuating warm reds);
//            2) Split-tones deep shadows into velvety Prussian midnight navy,
//               midtones into steel-cerulean twilight, and specular highlights
//               into crisp silver-ice moonlight;
//            3) Optionally preserves high-luminance warm practical lamps via a
//               hue/luminance warmth island mask + subtle nocturnal horizon mist.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_moon_depth     - Exposure darkening toward night, 0.0..1.0 (默认 0.42)
//   u_blue_split     - Prussian-silver split-tone strength, 0.0..1.0 (默认 0.78)
//   u_warm_protect   - Protect bright warm practical lamps, 0.0..1.0 (默认 0.65)
//   u_mist_lift      - Subtle cool lunar atmospheric mist, 0.0..0.3 (默认 0.08)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_moon_depth;
uniform float u_blue_split;
uniform float u_warm_protect;
uniform float u_mist_lift;

in vec2 v_uv;
out vec4 fragColor;

void main() {
    vec4 src = texture(u_tex, v_uv);
    vec3 rgb = src.rgb;

    float moonDepth   = clamp(u_moon_depth   >= 0.0 ? u_moon_depth   : 0.42, 0.0, 1.0);
    float blueSplit   = clamp(u_blue_split   >= 0.0 ? u_blue_split   : 0.78, 0.0, 1.0);
    float warmProtect = clamp(u_warm_protect >= 0.0 ? u_warm_protect : 0.65, 0.0, 1.0);
    float mistLift    = clamp(u_mist_lift    >= 0.0 ? u_mist_lift    : 0.08, 0.0, 0.35);

    // Linearize for accurate photometric scotopic transformation
    vec3 lin = pow(max(rgb, vec3(0.0)), vec3(2.2));

    // Photopic (day) vs Scotopic (rod-cell night Purkinje peak at cyan-blue) luminance
    float yPhotopic = dot(lin, vec3(0.2126, 0.7152, 0.0722));
    float yScotopic = dot(lin, vec3(0.062,  0.548,  0.390));

    // Detect genuinely bright warm practical sources (streetlamps, windows, candles)
    float warmth = clamp((rgb.r - rgb.b) * 1.65, 0.0, 1.0);
    float practicalMask = smoothstep(0.52, 0.88, yPhotopic) * smoothstep(0.18, 0.55, warmth) * warmProtect;

    // Nightfall exposure curve: darkens shadows/mids while letting lunar speculars gleam
    float nightGain = mix(1.0, 0.46, moonDepth);
    float nightGamma = mix(1.0, 1.32, moonDepth);
    vec3 nightLin = pow(max(lin * nightGain, vec3(0.0)), vec3(nightGamma));

    // Blend toward scotopic Purkinje desaturation in low light (human eye loses chroma at night)
    float darkFactor = smoothstep(0.68, 0.02, yPhotopic);
    vec3 scotopicVec = vec3(yScotopic * 0.42, yScotopic * 0.68, yScotopic * 1.08);
    nightLin = mix(nightLin, scotopicVec * nightGain * 1.15, darkFactor * 0.52 * blueSplit);

    // Back to display gamma for precision 3-way split-toning
    vec3 nightGammaRgb = pow(max(nightLin, vec3(0.0)), vec3(1.0 / 2.2));
    float yNight = dot(nightGammaRgb, vec3(0.2126, 0.7152, 0.0722));

    // Three-band tonal weights: deep shadow / twilight midtone / silver lunar highlight
    float wShadow = smoothstep(0.45, 0.00, yNight);
    float wHigh   = smoothstep(0.55, 0.96, yNight);
    float wMid    = clamp(1.0 - wShadow - wHigh, 0.0, 1.0);

    vec3 shadowTint = vec3(0.055, 0.115, 0.245); // Prussian midnight indigo
    vec3 midTint    = vec3(0.180, 0.360, 0.560); // Cerulean blue-hour steel
    vec3 highTint   = vec3(0.840, 0.930, 1.000); // Cool silver moonlight

    // Multiply/screen hybrid split grade keeping natural tonal separation
    vec3 gradedShadow = nightGammaRgb + shadowTint * wShadow * 0.38 * blueSplit;
    vec3 gradedMid    = mix(gradedShadow, gradedShadow * (midTint * 1.85 + 0.32), wMid * 0.55 * blueSplit);
    vec3 gradedHigh   = mix(gradedMid, mix(gradedMid, highTint, 0.42), wHigh * 0.55 * blueSplit);

    // Subtle atmospheric lunar mist drifting gently near lower-third horizon
    float mistWave = 0.85 + 0.15 * sin(v_uv.x * 5.0 + u_time * 0.25);
    float lowerFog = smoothstep(0.75, 0.05, v_uv.y) * mistWave;
    vec3 mistColor = vec3(0.16, 0.28, 0.44);
    vec3 withMist  = mix(gradedHigh, max(gradedHigh, mistColor), mistLift * lowerFog * (1.0 - wHigh * 0.7));

    // Restore warm amber practical highlights cleanly so night scenes feel cinematic & alive
    vec3 warmAccent = rgb * vec3(1.06, 0.95, 0.76);
    vec3 finalRgb = mix(withMist, warmAccent, practicalMask);

    // Delicate nocturnal edge framing
    float vig = 1.0 - 0.24 * dot(v_uv - 0.5, v_uv - 0.5) * 2.2;
    finalRgb *= clamp(vig, 0.65, 1.0);

    fragColor = vec4(clamp(finalRgb, 0.0, 1.0), src.a);
}
