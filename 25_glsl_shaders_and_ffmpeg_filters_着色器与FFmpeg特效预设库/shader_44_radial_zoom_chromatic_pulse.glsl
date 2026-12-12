#version 300 es
precision highp float;

// ============================================================================
// SHADER_44: Radial Zoom Chromatic Aberration Pulse (径向脉冲色散冲击缩放)
// Algorithm: 7-band continuous spectral radial zoom sampling modulated by a
//            BPM-syncable smooth harmonic pulse envelope, preserving crisp
//            center optics while dispersing edges into cinematic rainbow trails.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_bpm        - Rhythmic pulse frequency in beats/min, 60..180 (默认 120.0)
//   u_zoom_amp   - Peak radial zoom stretch strength, 0.0..0.25 (默认 0.085)
//   u_chroma_spread - Spectral separation width, 0.0..1.5 (默认 0.85)
//   u_intensity  - Overall pulse effect multiplier, 0.0..1.5 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_bpm;
uniform float u_zoom_amp;
uniform float u_chroma_spread;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

// Smooth 3-lobe spectral tristimulus weights for normalized wavelength t in [0..1]
vec3 spectralWeight(float t) {
    float r = smoothstep(0.0, 0.35, 1.0 - abs(t - 0.12) * 2.2);
    float g = smoothstep(0.0, 0.42, 1.0 - abs(t - 0.50) * 2.0);
    float b = smoothstep(0.0, 0.35, 1.0 - abs(t - 0.88) * 2.2);
    return vec3(r, g, b);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec4 base = texture(u_tex, v_uv);

    float bpm = clamp(u_bpm > 0.0 ? u_bpm : 120.0, 30.0, 220.0);
    float zoomAmp = clamp(u_zoom_amp > 0.0 ? u_zoom_amp : 0.085, 0.0, 0.30);
    float spread = clamp(u_chroma_spread >= 0.0 ? u_chroma_spread : 0.85, 0.0, 2.0);
    float amt = clamp(u_intensity >= 0.0 ? u_intensity : 1.0, 0.0, 1.8);

    // Beat-locked asymmetric attack/decay pulse envelope
    float beatPhase = fract(u_time * (bpm / 60.0));
    float attack = smoothstep(0.0, 0.08, beatPhase);
    float decay = exp(-beatPhase * 4.2);
    float pulse = (0.22 + 0.78 * attack * decay) * amt;

    vec2 delta = v_uv - 0.5;
    vec2 corrDelta = vec2(delta.x * aspect, delta.y);
    float r2 = dot(corrDelta, corrDelta);

    // Radial falloff keeps center sharp while amplifying edge kinetic burst
    float radialFactor = smoothstep(0.02, 0.85, r2);

    const int BANDS = 7;
    vec3 colorAccum = vec3(0.0);
    vec3 weightAccum = vec3(0.0);

    for (int i = 0; i < BANDS; i++) {
        float t = float(i) / float(BANDS - 1);
        float signedBand = (t - 0.5) * 2.0;

        // Combine inward radial zoom blur with wavelength-dependent lateral refraction
        float scale = 1.0 - pulse * zoomAmp * (0.45 + 0.55 * t) * (0.35 + 0.65 * radialFactor);
        scale -= signedBand * 0.024 * spread * pulse * radialFactor;

        vec2 sampleUv = clamp(0.5 + delta * scale, 0.0, 1.0);
        vec3 s = texture(u_tex, sampleUv).rgb;
        vec3 w = spectralWeight(t);

        colorAccum += s * w;
        weightAccum += w;
    }

    vec3 dispersed = colorAccum / max(weightAccum, vec3(1e-4));

    // Micro contrast punch synced to the beat crest
    float punch = 1.0 + 0.06 * pulse * radialFactor;
    dispersed = clamp((dispersed - 0.5) * punch + 0.5, 0.0, 1.0);

    fragColor = vec4(mix(base.rgb, dispersed, clamp(amt, 0.0, 1.0)), base.a);
}
