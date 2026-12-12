#version 300 es
precision highp float;

// ============================================================================
// SHADER_35: Voronoi Crystal Glass Refraction (沃罗诺伊水晶棱面折射滤镜)
// Algorithm: Analytic 2D Worley/Voronoi cellular tessellation computing F1 & F2
//            distances, facet normals, crystal bevel highlights, and chromatic
//            Snell-style refractive UV displacement across facets.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_cell_scale - Voronoi facet density across height, 4.0..48.0 (默认 14.0)
//   u_refract    - Refractive UV offset strength, 0.0..0.08 (默认 0.026)
//   u_dispersion - Chromatic dispersion across crystal edges, 0.0..1.0 (默认 0.45)
//   u_drift      - Slow crystal shimmer speed, 0.0..2.0 (默认 0.35)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_cell_scale;
uniform float u_refract;
uniform float u_dispersion;
uniform float u_drift;

in vec2 v_uv;
out vec4 fragColor;

vec2 hash22(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.xx + p3.yz) * p3.zy);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;

    float scale = clamp(u_cell_scale > 0.0 ? u_cell_scale : 14.0, 3.0, 64.0);
    float refr = clamp(u_refract > 0.0 ? u_refract : 0.026, 0.0, 0.12);
    float disp = clamp(u_dispersion >= 0.0 ? u_dispersion : 0.45, 0.0, 1.5);
    float drift = clamp(u_drift >= 0.0 ? u_drift : 0.35, 0.0, 3.0);

    vec2 p = vec2(v_uv.x * aspect, v_uv.y) * scale;
    vec2 ip = floor(p);
    vec2 fp = fract(p);

    float f1 = 8.0;
    float f2 = 8.0;
    vec2 bestVec = vec2(0.0);
    vec2 secondVec = vec2(0.0);
    vec2 bestId = vec2(0.0);

    // 3x3 neighborhood search for nearest (F1) and second-nearest (F2) cell seeds
    for (int j = -1; j <= 1; j++) {
        for (int i = -1; i <= 1; i++) {
            vec2 neighbor = vec2(float(i), float(j));
            vec2 cellId = ip + neighbor;
            vec2 rnd = hash22(cellId);
            vec2 seed = 0.5 + 0.42 * sin(u_time * drift + 6.2831853 * rnd);
            vec2 diff = neighbor + seed - fp;
            float d = dot(diff, diff);

            if (d < f1) {
                f2 = f1;
                secondVec = bestVec;
                f1 = d;
                bestVec = diff;
                bestId = cellId;
            } else if (d < f2) {
                f2 = d;
                secondVec = diff;
            }
        }
    }

    // Exact perpendicular distance to nearest Voronoi bisector edge
    vec2 bisectorDir = normalize(secondVec - bestVec + vec2(1e-5));
    float edgeDist = dot(0.5 * (bestVec + secondVec), bisectorDir);

    // Facet surface normal tilted per cell + steepened along crystal bevel
    vec2 facetTilt = (hash22(bestId + 19.37) - 0.5) * 2.0;
    float bevel = 1.0 - smoothstep(0.0, 0.14, edgeDist);
    vec2 normal2d = normalize(facetTilt * 0.7 + bestVec * 0.8 + bisectorDir * bevel * 1.4 + vec2(1e-5));

    vec2 refractOff = vec2(normal2d.x / aspect, normal2d.y) * refr;
    vec2 caShift = refractOff * (0.35 * disp);

    float r = texture(u_tex, clamp(v_uv + refractOff + caShift, 0.0, 1.0)).r;
    vec4  g = texture(u_tex, clamp(v_uv + refractOff,           0.0, 1.0));
    float b = texture(u_tex, clamp(v_uv + refractOff - caShift, 0.0, 1.0)).b;

    // Fresnel specular reflection along sharp crystal bevels
    vec3 lightDir = normalize(vec3(0.45, 0.72, 0.53));
    vec3 surfN = normalize(vec3(normal2d * (0.45 + 0.55 * bevel), 1.0));
    float spec = pow(max(dot(surfN, lightDir), 0.0), 22.0);
    float rimGlint = bevel * (0.18 + 0.45 * spec);

    vec3 col = vec3(r, g.g, b) + vec3(0.88, 0.95, 1.0) * rimGlint;
    fragColor = vec4(clamp(col, 0.0, 1.0), g.a);
}
