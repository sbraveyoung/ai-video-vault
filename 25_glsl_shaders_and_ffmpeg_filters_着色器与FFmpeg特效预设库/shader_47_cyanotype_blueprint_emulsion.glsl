#version 300 es
precision highp float;

// ============================================================================
// SHADER_47: Cyanotype Blueprint Photographic Emulsion (铁盐蓝晒摄影工艺)
// Algorithm: Simulates 1842 Herschel ferric-ferrocyanide Prussian Blue
//            cyanotype print chemistry with UV-sensitive orthochromatic density
//            mapping, 4-stop Prussian blue palette LUT, cold-press cotton rag
//            paper texture, and subtle hand-coated brush-edge density falloff.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_exposure   - UV sunlight exposure density, 0.5..1.8 (默认 1.08)
//   u_paper_grain - Cotton rag watercolor paper texture depth, 0.0..1.0 (默认 0.35)
//   u_edge_coat  - Hand-brushed emulsion border softness, 0.0..1.0 (默认 0.40)
//   u_intensity  - Mix with original image, 0.0..1.0 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_exposure;
uniform float u_paper_grain;
uniform float u_edge_coat;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

float paperNoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
        mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
        u.y
    );
}

// 4-anchor sensitometric Prussian blue gradient (Dmax indigo -> mid cyan -> cream paper)
vec3 prussianBlueRamp(float t) {
    vec3 dMax   = vec3(0.025, 0.075, 0.195); // Deep ferric ferrocyanide shadow
    vec3 midInk = vec3(0.075, 0.255, 0.485); // Classic Prussian blue midtone
    vec3 skyInk = vec3(0.365, 0.615, 0.790); // Washed highlight cyan
    vec3 paper  = vec3(0.945, 0.935, 0.895); // Warm unbleached cotton rag

    if (t < 0.33) return mix(dMax, midInk, t / 0.33);
    if (t < 0.70) return mix(midInk, skyInk, (t - 0.33) / 0.37);
    return mix(skyInk, paper, (t - 0.70) / 0.30);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec4 src = texture(u_tex, v_uv);

    float expGain = clamp(u_exposure > 0.0 ? u_exposure : 1.08, 0.4, 2.2);
    float grainAmt = clamp(u_paper_grain >= 0.0 ? u_paper_grain : 0.35, 0.0, 1.0);
    float edgeCoat = clamp(u_edge_coat >= 0.0 ? u_edge_coat : 0.40, 0.0, 1.0);
    float mixAmt = clamp(u_intensity > 0.0 ? u_intensity : 1.0, 0.0, 1.0);

    // Cyanotype sensitizer responds strongly to blue/UV light, weakly to red
    float uvDensity = dot(src.rgb, vec3(0.18, 0.47, 0.35));

    // Characteristic D-logE S-curve of ferric ammonium citrate emulsion
    float exposed = clamp(pow(uvDensity, 1.0 / expGain), 0.0, 1.0);
    exposed = smoothstep(0.05, 0.96, exposed);

    // Two-octave cold-press cotton rag paper fiber texture
    vec2 paperCoord = vec2(v_uv.x * aspect, v_uv.y) * 160.0;
    float coarseFiber = paperNoise(paperCoord * 0.45);
    float fineGrain = paperNoise(paperCoord * 2.1 + vec2(17.3, 9.1));
    float paperRelief = ((coarseFiber * 0.6 + fineGrain * 0.4) - 0.5) * grainAmt;

    // Irregular hand-coated brush border reveals cream rag margins
    vec2 edgeDist = min(v_uv, 1.0 - v_uv);
    float brushWobble = (paperNoise(vec2(v_uv.x * 14.0, v_uv.y * 14.0)) - 0.5) * 0.025;
    float coatMask = smoothstep(0.012, 0.055, min(edgeDist.x, edgeDist.y) + brushWobble);
    float finalTone = mix(1.0, clamp(exposed + paperRelief * 0.16, 0.0, 1.0), mix(1.0, coatMask, edgeCoat));

    vec3 cyanPrint = prussianBlueRamp(finalTone);
    cyanPrint *= 1.0 + paperRelief * 0.12 + 0.0 * u_time;

    vec3 outCol = mix(src.rgb, cyanPrint, mixAmt);
    fragColor = vec4(clamp(outCol, 0.0, 1.0), src.a);
}
