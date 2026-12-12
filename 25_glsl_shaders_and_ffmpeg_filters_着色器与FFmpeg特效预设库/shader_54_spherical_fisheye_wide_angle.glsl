#version 300 es
precision highp float;

// ============================================================================
// SHADER_54: Spherical Fisheye Wide-Angle Projection (球面广角鱼眼投影)
// Algorithm: True hemispherical fisheye inverse projection blending equidistant
//            (r = f*theta) and stereographic (r = 2f*tan(theta/2)) models with
//            anti-aliased optical circle mask and lateral rim chromatic split.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_fov_deg     - Virtual fisheye field of view in degrees, 90..200 (默认 155.0)
//   u_circle_crop - 0.0 full-frame diagonal fisheye .. 1.0 circular mask (默认 0.35)
//   u_edge_ca     - Lateral lens dispersion near rim, 0.0..0.05 (默认 0.015)
//   u_zoom        - Post-projection framing zoom, 0.6..1.6 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_fov_deg;
uniform float u_circle_crop;
uniform float u_edge_ca;
uniform float u_zoom;

in vec2 v_uv;
out vec4 fragColor;

const float HALF_PI = 1.57079632679;

vec2 fisheyeMap(vec2 p, float halfFovRad, float aspect) {
    float r = length(p);
    if (r < 1e-5) return vec2(0.5);

    // Map radius r in [0..1] to zenith angle theta in [0..halfFov]
    float theta = r * halfFovRad;
    // Stereographic-equidistant hybrid radial projection onto rectilinear sensor plane
    float projectedR = sin(theta) / max(cos(theta * 0.65), 0.18);
    float normDenom = sin(halfFovRad) / max(cos(halfFovRad * 0.65), 0.18);
    float mappedR = projectedR / max(normDenom, 1e-4);

    vec2 dir = p / r;
    vec2 warped = dir * mappedR;
    warped.x /= aspect;
    return warped * 0.5 + 0.5;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;

    float fovDeg = clamp(u_fov_deg > 0.0 ? u_fov_deg : 155.0, 65.0, 210.0);
    float circleCrop = clamp(u_circle_crop >= 0.0 ? u_circle_crop : 0.35, 0.0, 1.0);
    float edgeCa = clamp(u_edge_ca >= 0.0 ? u_edge_ca : 0.015, 0.0, 0.06);
    float zoom = clamp(u_zoom > 0.0 ? u_zoom : 1.0, 0.5, 1.8);

    vec2 p = (v_uv * 2.0 - 1.0) / zoom;
    p.x *= aspect;

    // Normalize radius relative to circular (1.0) vs full diagonal (sqrt(aspect^2+1))
    float maxRadius = mix(length(vec2(aspect, 1.0)), 1.0, circleCrop);
    vec2 pNorm = p / max(maxRadius, 1e-4);
    float rNorm = length(pNorm);

    // Subtle organic breathing lens shift with u_time
    float halfFov = radians(fovDeg * 0.5) * (1.0 + 0.006 * sin(u_time * 0.5));
    halfFov = min(halfFov, HALF_PI * 1.15);

    vec2 uvR = fisheyeMap(pNorm * (1.0 + edgeCa * rNorm), halfFov, aspect / maxRadius);
    vec2 uvG = fisheyeMap(pNorm,                          halfFov, aspect / maxRadius);
    vec2 uvB = fisheyeMap(pNorm * (1.0 - edgeCa * rNorm), halfFov, aspect / maxRadius);

    // Smooth anti-aliased optical barrel aperture and rectangular frame clip
    float circleMask = mix(1.0, 1.0 - smoothstep(0.96, 1.01, rNorm), circleCrop);
    vec2 rectEdge = smoothstep(vec2(0.0), vec2(0.008), uvG) * smoothstep(vec2(0.0), vec2(0.008), 1.0 - uvG);
    float validMask = circleMask * rectEdge.x * rectEdge.y;

    float r = texture(u_tex, clamp(uvR, 0.0, 1.0)).r;
    vec4  g = texture(u_tex, clamp(uvG, 0.0, 1.0));
    float b = texture(u_tex, clamp(uvB, 0.0, 1.0)).b;

    // Subtle dome glass edge vignette
    float domeVig = clamp(1.0 - pow(rNorm, 3.0) * 0.28, 0.0, 1.0);
    fragColor = vec4(vec3(r, g.g, b) * domeVig * validMask, g.a);
}
