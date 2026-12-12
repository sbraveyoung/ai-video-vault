#version 300 es
precision highp float;

// ============================================================================
// SHADER_99: Directional Shutter Motion-Blur Kernel (定向快门角运动模糊卷积核)
// Algorithm: Physical rotary cinema shutter-angle directional motion blur:
//            1) Integrates 15 symmetric taps along `u_angle_deg` proportional
//               to shutter exposure `u_shutter_angle / 360.0` * `u_velocity_px`;
//            2) Applies interleaved gradient noise jitter per pixel to eliminate
//               ghosted multi-tap banding at high whip-pan velocities;
//            3) Uses a raised-cosine rotary shutter efficiency weight curve so
//               moving edges feather naturally like a 180° mechanical shutter.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_velocity_px    - Pixel travel per frame, 0.0..80.0 (默认 22.0)
//   u_angle_deg      - Motion vector angle in degrees, 0..360 (默认 0.0)
//   u_shutter_angle  - Camera shutter degrees (90/180/360), 15..360 (默认 180.0)
//   u_jitter         - Interleaved noise dither amount, 0.0..1.0 (默认 0.65)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_velocity_px;
uniform float u_angle_deg;
uniform float u_shutter_angle;
uniform float u_jitter;

in vec2 v_uv;
out vec4 fragColor;

// Interleaved gradient noise (Jimenez) for clean high-frequency motion dither
float ign(vec2 pix, float t) {
    vec2 p = pix + fract(t * 24.0) * 19.37;
    return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715))));
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float velPx   = clamp(u_velocity_px > 0.0 ? u_velocity_px : 22.0, 0.0, 96.0);
    float angRad  = u_angle_deg * 0.0174532925;
    float shutter = clamp(u_shutter_angle > 0.0 ? u_shutter_angle : 180.0, 15.0, 360.0) / 360.0;
    float jitterA = clamp(u_jitter >= 0.0 ? u_jitter : 0.65, 0.0, 1.0);

    vec2 dirUv = vec2(cos(angRad), sin(angRad)) * (velPx * shutter) * texel;
    float dither = (ign(gl_FragCoord.xy, u_time) - 0.5) * jitterA;

    const int TAPS = 15;
    vec4 acc = vec4(0.0);
    float wSum = 0.0;

    for (int i = 0; i < TAPS; i++) {
        float u = (float(i) + 0.5 + dither) / float(TAPS) - 0.5;
        // Raised-cosine rotary shutter efficiency window
        float w = 0.25 + 0.75 * cos(clamp(u * 2.0, -1.0, 1.0) * 1.5707963);
        vec2 suv = clamp(v_uv + dirUv * u, texel, 1.0 - texel);
        acc += texture(u_tex, suv) * w;
        wSum += w;
    }

    vec4 outCol = acc / max(wSum, 1e-4);
    fragColor = clamp(outCol, 0.0, 1.0);
}
