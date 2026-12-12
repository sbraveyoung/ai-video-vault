#version 300 es
precision highp float;

// ============================================================================
// SHADER_50: Radial Vignette & Optical Corner Falloff (物理光学暗角渐晕)
// Algorithm: Physically motivated cos^4(theta) natural optical illumination
//            falloff combined with mechanical lens-barrel cat's-eye occlusion,
//            configurable anamorphic roundness, and subtle corner warmth shift.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_focal_ratio - Effective half-FOV tan(theta_max), 0.3..1.4 (默认 0.78)
//   u_strength    - Vignette attenuation depth, 0.0..1.5 (默认 0.85)
//   u_roundness   - 0.0 frame-matched ellipse .. 1.0 circular lens (默认 0.45)
//   u_feather     - Mechanical barrel edge softness, 0.15..0.95 (默认 0.52)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_focal_ratio;
uniform float u_strength;
uniform float u_roundness;
uniform float u_feather;

in vec2 v_uv;
out vec4 fragColor;

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec4 src = texture(u_tex, v_uv);

    float tanMax = clamp(u_focal_ratio > 0.0 ? u_focal_ratio : 0.78, 0.25, 1.6);
    float strength = clamp(u_strength >= 0.0 ? u_strength : 0.85, 0.0, 1.8);
    float roundness = clamp(u_roundness >= 0.0 ? u_roundness : 0.45, 0.0, 1.0);
    float feather = clamp(u_feather > 0.0 ? u_feather : 0.52, 0.1, 1.0);

    // Blend between aspect-fitting elliptical geometry and true circular optics
    vec2 d = (v_uv - 0.5) * 2.0;
    vec2 dCirc = vec2(d.x * aspect, d.y) / max(aspect, 1.0);
    vec2 p = mix(d, dCirc * 1.15, roundness);

    // Off-axis ray angle: cos(theta) = 1 / sqrt(1 + (r * tanMax)^2)
    float r = length(p);
    float x = r * tanMax;
    float cosTheta = inversesqrt(1.0 + x * x);

    // Natural optical law: irradiance falls off as cos^4(theta)
    float cos4 = cosTheta * cosTheta * cosTheta * cosTheta;

    // Mechanical lens hood / barrel shading onset near outer corners
    float barrelStart = max(0.35, 1.15 - feather * 0.65);
    float barrel = 1.0 - smoothstep(barrelStart, barrelStart + feather + 0.35, r);

    float opticalTransmission = mix(1.0, cos4 * (0.45 + 0.55 * barrel), clamp(strength, 0.0, 1.0));
    // Extra dramatic darkening when u_strength > 1.0
    if (strength > 1.0) {
        opticalTransmission = pow(max(opticalTransmission, 0.0), strength);
    }

    // Apply in approximate linear light so shadows deepen richly without muddy grays
    vec3 lin = pow(max(src.rgb, vec3(0.0)), vec3(2.2));
    // Slight warm lens-coating tint in deep peripheral falloff
    vec3 tint = mix(vec3(0.94, 0.96, 1.02), vec3(1.0), opticalTransmission);
    vec3 outLin = lin * opticalTransmission * tint;

    // Negligible temporal breath when u_time > 0
    outLin *= 1.0 + 0.002 * sin(u_time * 0.6);
    vec3 srgb = pow(clamp(outLin, 0.0, 1.0), vec3(1.0 / 2.2));

    fragColor = vec4(srgb, src.a);
}
