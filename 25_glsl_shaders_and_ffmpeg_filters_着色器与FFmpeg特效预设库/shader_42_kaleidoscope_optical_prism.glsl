#version 300 es
precision highp float;

// ============================================================================
// SHADER_42: Kaleidoscope Multi-Mirror Optical Prism (万花筒多面棱镜反射)
// Algorithm: Exact N-fold dihedral polar reflection across configurable mirror
//            wedges, with smooth mirror-seam bevel sheen and subtle prismatic
//            angular chromatic dispersion near high-radius glass facets.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_segments   - Number of mirror symmetry wedges, 3.0..16.0 (默认 8.0)
//   u_rot_speed  - Continuous prism barrel rotation rad/s, -2.0..2.0 (默认 0.28)
//   u_zoom       - Optical zoom factor into mirrored core, 0.5..2.0 (默认 1.05)
//   u_dispersion - Prism glass spectral split strength, 0.0..1.0 (默认 0.35)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_segments;
uniform float u_rot_speed;
uniform float u_zoom;
uniform float u_dispersion;

in vec2 v_uv;
out vec4 fragColor;

const float PI  = 3.14159265359;
const float TAU = 6.28318530718;

// Fold polar angle into alternating mirrored dihedral wedge [0, sector]
vec2 kaleidoscopeUv(vec2 p, float segments, float angleOffset, float zoom, float aspect, out float seamDist) {
    float r = length(p) / max(zoom, 0.25);
    float theta = atan(p.y, p.x) + angleOffset;
    float sector = TAU / max(segments, 3.0);

    float sectorIdx = floor(theta / sector);
    float localTheta = mod(theta, sector);

    // Distance to nearest mirror seam for subtle glass bevel line
    seamDist = min(localTheta, sector - localTheta) * r;

    // Reflect every odd wedge to guarantee C0 continuity across mirror seams
    if (mod(abs(sectorIdx), 2.0) > 0.5) {
        localTheta = sector - localTheta;
    }

    // Re-orient folded wedge back into Cartesian UV space with mirrored repeat wrap
    vec2 folded = vec2(cos(localTheta), sin(localTheta)) * r;
    vec2 uv = vec2(folded.x / aspect, folded.y) * 0.5 + 0.5;
    // Mirror-tile out-of-range UVs smoothly instead of harsh clamping
    uv = abs(mod(uv + 1.0, 2.0) - 1.0);
    return clamp(uv, 0.0, 1.0);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;

    float segs = floor(clamp(u_segments > 0.0 ? u_segments : 8.0, 3.0, 18.0) + 0.5);
    float speed = (abs(u_rot_speed) > 1e-4) ? clamp(u_rot_speed, -3.0, 3.0) : 0.28;
    float zoom = clamp(u_zoom > 0.0 ? u_zoom : 1.05, 0.4, 2.5);
    float disp = clamp(u_dispersion >= 0.0 ? u_dispersion : 0.35, 0.0, 1.2);

    vec2 p = (v_uv - 0.5) * 2.0;
    p.x *= aspect;

    float baseAngle = u_time * speed;
    float dAng = disp * 0.022 * clamp(length(p), 0.0, 1.5);

    float seamR, seamG, seamB;
    vec2 uvR = kaleidoscopeUv(p, segs, baseAngle + dAng, zoom, aspect, seamR);
    vec2 uvG = kaleidoscopeUv(p, segs, baseAngle,        zoom, aspect, seamG);
    vec2 uvB = kaleidoscopeUv(p, segs, baseAngle - dAng, zoom, aspect, seamB);

    float r = texture(u_tex, uvR).r;
    vec4  g = texture(u_tex, uvG);
    float b = texture(u_tex, uvB).b;

    // Subtle polished glass mirror-edge glint
    float seamGlint = (1.0 - smoothstep(0.0, 0.012, seamG)) * 0.14 * disp;
    vec3 col = vec3(r, g.g, b) + vec3(0.92, 0.96, 1.0) * seamGlint;

    fragColor = vec4(clamp(col, 0.0, 1.0), g.a);
}
