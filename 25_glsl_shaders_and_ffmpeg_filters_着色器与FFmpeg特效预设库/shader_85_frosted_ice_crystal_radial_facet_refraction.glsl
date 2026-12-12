#version 300 es
precision highp float;

// ============================================================================
// SHADER_85: Frosted Ice-Crystal Radial Facet Refraction (冰晶放射棱面霜冻折射)
// Algorithm: Procedural crystalline frost & refractive ice-facet window optics:
//            1) Builds a polar-warped Voronoi cellular crystal lattice whose
//               facets grow organically inward from frame edges;
//            2) Computes per-facet random optical normal vectors (`cellHash`)
//               and sharp crystal ridge boundary distance (`F2 - F1`);
//            3) Applies crisp planar refractive UV offsets inside each facet,
//               micro-frosted Gaussian scatter in denser outer ice, and icy
//               cyan-white Fresnel glints sparkling along crystal seams.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_frost_reach    - Radial inward frost coverage, 0.0..1.0 (默认 0.62)
//   u_crystal_scale  - Facet lattice density, 4.0..26.0 (默认 11.0)
//   u_refract_str    - Planar facet UV refraction strength, 0.0..0.08 (默认 0.028)
//   u_glint_amt      - Crystalline ridge specular glint, 0.0..1.0 (默认 0.55)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_frost_reach;
uniform float u_crystal_scale;
uniform float u_refract_str;
uniform float u_glint_amt;

in vec2 v_uv;
out vec4 fragColor;

vec2 hash22(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.xx + p3.yz) * p3.zy);
}

// Voronoi crystal cells returning: xy = facet normal seed, z = F1, w = edge distance (F2 - F1)
vec4 iceVoronoi(vec2 x) {
    vec2 n = floor(x);
    vec2 f = fract(x);
    float f1 = 8.0;
    float f2 = 8.0;
    vec2 bestSeed = vec2(0.0);

    for (int j = -1; j <= 1; ++j) {
        for (int i = -1; i <= 1; ++i) {
            vec2 g = vec2(float(i), float(j));
            vec2 o = hash22(n + g);
            // Very subtle ice shimmer drift
            o = 0.5 + 0.42 * sin(6.2831853 * o + 0.15);
            vec2 r = g + o - f;
            float d = dot(r, r);
            if (d < f1) {
                f2 = f1;
                f1 = d;
                bestSeed = o;
            } else if (d < f2) {
                f2 = d;
            }
        }
    }
    return vec4(bestSeed * 2.0 - 1.0, sqrt(f1), sqrt(f2) - sqrt(f1));
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    float aspect = res.x / res.y;

    float frostReach = clamp(u_frost_reach   >= 0.0 ? u_frost_reach   : 0.62, 0.0, 1.0);
    float crysScale  = clamp(u_crystal_scale > 0.0  ? u_crystal_scale : 11.0, 3.0, 30.0);
    float refractStr = clamp(u_refract_str   >= 0.0 ? u_refract_str   : 0.028, 0.0, 0.10);
    float glintAmt   = clamp(u_glint_amt     >= 0.0 ? u_glint_amt     : 0.55, 0.0, 1.2);

    vec2 p = (v_uv - 0.5) * vec2(aspect, 1.0);
    float rad = length(p);
    float ang = atan(p.y, p.x);

    // Radial crystalline coordinate distortion creates natural star-burst frost ferns
    vec2 radialLattice = p * crysScale + vec2(cos(ang * 6.0), sin(ang * 6.0)) * 0.22;
    vec4 vCoarse = iceVoronoi(radialLattice);
    vec4 vFine   = iceVoronoi(radialLattice * 2.35 + vec2(3.7, -2.1));

    // Irregular organic frost growth boundary creeping inward from borders
    float innerClear = mix(0.72, 0.08, frostReach);
    float crystalPerturb = (vCoarse.z * 0.18 + vFine.z * 0.08);
    float frostMask = smoothstep(innerClear, innerClear + 0.42, rad + crystalPerturb);

    // Per-facet stepped planar refraction + subtle chromatic ice dispersion
    vec2 facetNormal = normalize(vCoarse.xy * 0.78 + vFine.xy * 0.22 + vec2(1e-4));
    vec2 refractOff  = facetNormal * refractStr * frostMask;

    vec2 uvR = clamp(v_uv + refractOff * 1.12, texel, 1.0 - texel);
    vec2 uvG = clamp(v_uv + refractOff,        texel, 1.0 - texel);
    vec2 uvB = clamp(v_uv + refractOff * 0.88, texel, 1.0 - texel);
    vec3 refracted = vec3(texture(u_tex, uvR).r, texture(u_tex, uvG).g, texture(u_tex, uvB).b);

    // Frosted micro-scatter diffusion inside thicker outer ice crystals
    vec2 fb = texel * (3.5 * frostMask);
    vec3 diffused = refracted * 0.40
        + texture(u_tex, clamp(uvG + vec2( fb.x,  fb.y), texel, 1.0 - texel)).rgb * 0.15
        + texture(u_tex, clamp(uvG + vec2(-fb.x,  fb.y), texel, 1.0 - texel)).rgb * 0.15
        + texture(u_tex, clamp(uvG + vec2( fb.x, -fb.y), texel, 1.0 - texel)).rgb * 0.15
        + texture(u_tex, clamp(uvG + vec2(-fb.x, -fb.y), texel, 1.0 - texel)).rgb * 0.15;
    vec3 iceBase = mix(refracted, diffused, frostMask * 0.58);

    // Crisp crystal seam ridge lines & animated light-angle specular sparkle
    float ridgeCoarse = 1.0 - smoothstep(0.015, 0.085, vCoarse.w);
    float ridgeFine   = 1.0 - smoothstep(0.012, 0.075, vFine.w);
    vec2 lightDir = vec2(cos(u_time * 0.55), sin(u_time * 0.55));
    float facetSpec = pow(max(0.0, dot(facetNormal, lightDir)), 5.0) * 0.65 + 0.35;

    // Cool glacial blue-white frost veil & bright specular facet edges
    vec3 glacialTint = vec3(0.84, 0.94, 1.00);
    vec3 frosted = mix(iceBase, mix(iceBase, glacialTint, 0.36), frostMask * 0.72);
    vec3 glints = vec3(0.88, 0.97, 1.00) * (ridgeCoarse * 0.75 + ridgeFine * 0.40) * facetSpec * frostMask * glintAmt;

    vec3 outRgb = mix(texture(u_tex, v_uv).rgb, frosted + glints, clamp(frostMask * 1.15, 0.0, 1.0));
    fragColor = vec4(clamp(outRgb, 0.0, 1.0), texture(u_tex, v_uv).a);
}
