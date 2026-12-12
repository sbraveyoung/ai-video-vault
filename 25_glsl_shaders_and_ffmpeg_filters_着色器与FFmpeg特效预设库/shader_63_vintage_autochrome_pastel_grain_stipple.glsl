#version 300 es
precision highp float;

// ============================================================================
// SHADER_63: Vintage Autochrome Pastel Grain Stipple (复古奥托克罗姆点彩)
// Algorithm: Recreates 1907 Lumiere Autochrome glass-plate color photography:
//            dyed microscopic potato-starch grains (orange-red, olive-green,
//            violet-blue) distributed via stochastic Voronoi cellular stippling,
//            soft muted pastel dye absorption, and antique glass-plate edge falloff.
// Standard Uniforms:
//   u_tex          - Source RGBA video/image texture (输入纹理)
//   u_resolution   - Viewport resolution in pixels (画布分辨率)
//   u_time         - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_grain_size   - Starch-grain cell size in pixels, 1.5..6.0 (默认 2.6)
//   u_stipple_amt  - Color-mosaic stipple visibility, 0.0..1.0 (默认 0.52)
//   u_pastel_fade  - Antique warm pastel dye lift & fade, 0.0..1.0 (默认 0.58)
//   u_plate_vig    - Glass-plate corner darkening amount, 0.0..1.0 (默认 0.42)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_grain_size;
uniform float u_stipple_amt;
uniform float u_pastel_fade;
uniform float u_plate_vig;

in vec2 v_uv;
out vec4 fragColor;

vec2 hash22(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.xx + p3.yz) * p3.zy);
}

float hash21(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

// Compute nearest Voronoi potato-starch cell ID and interstitial carbon-black border
void starchVoronoi(vec2 coord, out float cellHash, out float edgeDist) {
    vec2 ip = floor(coord);
    vec2 fp = fract(coord);
    float d1 = 8.0;
    float d2 = 8.0;
    vec2 bestCell = ip;

    for (int y = -1; y <= 1; ++y) {
        for (int x = -1; x <= 1; ++x) {
            vec2 nb = vec2(float(x), float(y));
            vec2 jitter = hash22(ip + nb);
            vec2 diff = nb + 0.15 + 0.70 * jitter - fp;
            float d = dot(diff, diff);
            if (d < d1) {
                d2 = d1;
                d1 = d;
                bestCell = ip + nb;
            } else if (d < d2) {
                d2 = d;
            }
        }
    }
    cellHash = hash21(bestCell);
    edgeDist = sqrt(d2) - sqrt(d1);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float grainPx = clamp(u_grain_size > 0.0 ? u_grain_size : 2.6, 1.2, 8.0);
    float stippleAmt = clamp(u_stipple_amt >= 0.0 ? u_stipple_amt : 0.52, 0.0, 1.0);
    float pastelFade = clamp(u_pastel_fade >= 0.0 ? u_pastel_fade : 0.58, 0.0, 1.0);
    float plateVig = clamp(u_plate_vig >= 0.0 ? u_plate_vig : 0.42, 0.0, 1.0);

    // Slight soft optical diffusion typical of early uncorrected Petzval lenses
    vec2 texel = 1.0 / res;
    vec4 center = texture(u_tex, v_uv);
    vec3 softSrc = (
        center.rgb * 0.52 +
        texture(u_tex, v_uv + vec2(texel.x, 0.0) * 1.4).rgb * 0.12 +
        texture(u_tex, v_uv - vec2(texel.x, 0.0) * 1.4).rgb * 0.12 +
        texture(u_tex, v_uv + vec2(0.0, texel.y) * 1.4).rgb * 0.12 +
        texture(u_tex, v_uv - vec2(0.0, texel.y) * 1.4).rgb * 0.12
    );

    // Convert to historical Autochrome dye gamut: orange-vermilion, sage-green, muted violet
    mat3 autochromeMat = mat3(
        0.92, 0.14, 0.04,
        0.10, 0.84, 0.08,
        0.06, 0.12, 0.78
    );
    vec3 pastel = clamp(autochromeMat * softSrc, 0.0, 1.0);

    // Desaturate and lift shadows toward warm cream parchment
    float luma = dot(pastel, vec3(0.299, 0.587, 0.114));
    pastel = mix(vec3(luma), pastel, mix(1.0, 0.76, pastelFade));
    pastel = mix(pastel, pastel * vec3(1.05, 0.99, 0.88) + vec3(0.045, 0.036, 0.022), pastelFade);

    // Evaluate microscopic starch-grain Voronoi mosaic (static per glass plate, subtle drift optional)
    float cellId = 0.0;
    float edgeD = 0.0;
    vec2 plateGrid = gl_FragCoord.xy / grainPx;
    starchVoronoi(plateGrid, cellId, edgeD);

    // Historical Autochrome starch dye ratio: ~33% orange-red, ~38% yellow-green, ~29% violet-blue
    vec3 dyeFilter;
    if (cellId < 0.33) {
        dyeFilter = vec3(1.38, 0.76, 0.44); // Dyed orange-red grain
    } else if (cellId < 0.71) {
        dyeFilter = vec3(0.76, 1.30, 0.62); // Dyed olive-green grain
    } else {
        dyeFilter = vec3(0.74, 0.78, 1.42); // Dyed violet-blue grain
    }

    // Carbon-black lampblack powder fills microscopic gaps between starch grains
    float carbonGap = smoothstep(0.0, 0.16, edgeD);
    vec3 stippled = pastel * mix(vec3(1.0), dyeFilter, stippleAmt * 0.65);
    stippled *= mix(1.0, 0.84 + 0.16 * carbonGap, stippleAmt);

    // Gentle silver-emulsion tonal S-curve & antique glass-plate edge vignette
    vec2 p = (v_uv - 0.5) * 2.0;
    float vig = 1.0 - plateVig * pow(clamp(dot(p, p) * 0.55, 0.0, 1.2), 1.65);
    vec3 finalRgb = mix(center.rgb, stippled, 0.92) * clamp(vig, 0.32, 1.0);

    fragColor = vec4(clamp(finalRgb, 0.0, 1.0), center.a);
}
