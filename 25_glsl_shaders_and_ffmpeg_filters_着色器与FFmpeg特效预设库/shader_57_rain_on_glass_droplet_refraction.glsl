#version 300 es
precision highp float;

// ============================================================================
// SHADER_57: Rain-on-Glass Procedural Droplet Refraction (雨滴玻璃折射水痕)
// Algorithm: Two-scale gravity-driven cellular raindrop simulation with
//            wiggling downward paths, residual micro-beads in wiped trails,
//            spherical droplet lens refraction, and misted condensation blur.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_rain_density - Grid cell density of raindrops, 4.0..18.0 (默认 9.0)
//   u_fall_speed   - Gravity slide speed multiplier, 0.2..2.5 (默认 0.95)
//   u_fog_blur     - Unwiped glass condensation softness, 0.0..1.0 (默认 0.55)
//   u_refract      - Spherical water bead refraction offset, 0.0..0.12 (默认 0.048)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_rain_density;
uniform float u_fall_speed;
uniform float u_fog_blur;
uniform float u_refract;

in vec2 v_uv;
out vec4 fragColor;

vec2 hash22(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.xx + p3.yz) * p3.zy);
}

// Evaluates one sliding raindrop layer: returns vec3(refrX, refrY, trailClearMask)
vec3 rainLayer(vec2 uv, float t, float scale) {
    vec2 grid = vec2(scale * 1.45, scale * 0.52);
    vec2 st = uv * grid;

    // Per-column staggered vertical drift
    float colId = floor(st.x);
    vec2 colRnd = hash22(vec2(colId, scale * 7.13));
    st.y += t * (0.45 + 0.35 * colRnd.x);

    vec2 cellId = floor(st);
    vec2 gv = fract(st) - 0.5;
    vec2 rnd = hash22(cellId + scale * 19.31);

    // Non-linear sticky-slip downward drop motion with horizontal wiggle
    float phase = fract(t * 0.22 + rnd.y);
    float dropY = -sin(phase * 6.2831853 + sin(phase * 6.2831853) * 0.5) * 0.36;
    float wiggleX = (rnd.x - 0.5) * 0.55 + sin(uv.y * 28.0 + rnd.y * 6.28) * 0.08 * (1.0 - abs(gv.y));

    vec2 dropPos = vec2(wiggleX, dropY);
    vec2 d = gv - dropPos;
    d.y *= 1.65; // Gravity elongates drop slightly vertically
    float mainDrop = smoothstep(0.24, 0.06, length(d));

    // Tiny residual beads left behind above the main drop along its path
    vec2 trailPos = vec2(wiggleX, fract(gv.y * 5.0) - 0.5);
    float aboveDrop = smoothstep(dropY - 0.05, dropY + 0.12, gv.y);
    float fadeTop = smoothstep(0.5, 0.1, gv.y);
    float trailBead = smoothstep(0.13, 0.03, length(vec2(gv.x - wiggleX, trailPos.y * 0.42))) * aboveDrop * fadeTop;

    // Condensation wiping mask behind drop trajectory
    float trailFogClear = smoothstep(0.16, 0.02, abs(gv.x - wiggleX)) * aboveDrop * fadeTop;
    float clearMask = clamp(max(mainDrop, trailFogClear * 0.85), 0.0, 1.0);

    // Approximate dome surface normal for optical refraction
    vec2 normalOffset = d * mainDrop * 1.4 + vec2(gv.x - wiggleX, trailPos.y * 0.25) * trailBead * 0.65;
    return vec3(normalOffset, clearMask);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec2 texel = 1.0 / res;

    float density = clamp(u_rain_density > 0.0 ? u_rain_density : 9.0, 3.0, 24.0);
    float speed = clamp(u_fall_speed > 0.0 ? u_fall_speed : 0.95, 0.1, 3.5);
    float fogBlur = clamp(u_fog_blur >= 0.0 ? u_fog_blur : 0.55, 0.0, 1.0);
    float refrAmt = clamp(u_refract > 0.0 ? u_refract : 0.048, 0.0, 0.15);

    vec2 aspectUv = vec2(v_uv.x * aspect, v_uv.y);
    float t = u_time * speed;

    // Combine large foreground sliding drops + finer background drops
    vec3 l1 = rainLayer(aspectUv, t, density);
    vec3 l2 = rainLayer(aspectUv + vec2(3.71, 1.19), t * 0.72, density * 1.65);

    vec2 refrNormal = l1.xy + l2.xy * 0.55;
    float clearMask = clamp(max(l1.z, l2.z * 0.75), 0.0, 1.0);

    vec2 refrUv = clamp(v_uv - vec2(refrNormal.x / aspect, refrNormal.y) * refrAmt, 0.0, 1.0);

    // Clear refracted sample through water beads & wiped paths
    vec4 clearSample = texture(u_tex, refrUv);

    // 9-tap frosted condensation blur for unwiped misty glass regions
    float mistRad = (3.5 + 7.5 * fogBlur) * (1.0 - clearMask);
    vec3 misty = vec3(0.0);
    if (mistRad > 0.25) {
        float wTotal = 0.0;
        for (int j = -1; j <= 1; j++) {
            for (int i = -1; i <= 1; i++) {
                float w = (i == 0 && j == 0) ? 2.0 : 1.0;
                vec2 off = vec2(float(i), float(j)) * mistRad * texel;
                misty += texture(u_tex, clamp(refrUv + off, 0.0, 1.0)).rgb * w;
                wTotal += w;
            }
        }
        misty /= wTotal;
    } else {
        misty = clearSample.rgb;
    }

    // Subtle raindrop rim specular reflection
    float dropRim = clamp(length(refrNormal) * 2.2, 0.0, 1.0);
    vec3 col = mix(misty, clearSample.rgb, clamp(clearMask + (1.0 - fogBlur), 0.0, 1.0));
    col += vec3(0.75, 0.86, 0.98) * pow(dropRim, 2.4) * 0.18;

    fragColor = vec4(clamp(col, 0.0, 1.0), clearSample.a);
}
