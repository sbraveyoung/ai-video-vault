#version 300 es
precision highp float;

// ============================================================================
// SHADER_61: Anamorphic Hexagonal Bokeh Depth Blur (变形镜头六边形焦外散景)
// Algorithm: Physically inspired anamorphic cinema lens circle-of-confusion
//            convolution using a 6-blade hexagonal aperture kernel stretched
//            by anamorphic squeeze ratio (2.0x default). Evaluates radial
//            focus-plane falloff, cat's-eye optical vignetting near frame
//            corners, and highlight energy preservation in pseudo-linear light.
// Standard Uniforms:
//   u_tex          - Source RGBA video/image texture (输入纹理)
//   u_resolution   - Viewport resolution in pixels (画布分辨率)
//   u_time         - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_radius_px    - Maximum bokeh aperture radius in px, 2.0..28.0 (默认 12.0)
//   u_squeeze      - Vertical anamorphic oval bokeh stretch, 1.0..2.5 (默认 1.85)
//   u_focus_radius - Sharp central focus zone radius, 0.0..0.75 (默认 0.28)
//   u_highlight_wt - Specular bokeh highlight bloom weight, 1.0..4.0 (默认 2.2)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_radius_px;
uniform float u_squeeze;
uniform float u_focus_radius;
uniform float u_highlight_wt;

in vec2 v_uv;
out vec4 fragColor;

// Signed distance inside a regular flat-topped hexagon of unit inradius
float hexApertureMask(vec2 p) {
    vec2 q = abs(p);
    float d = max(q.x * 0.8660254 + q.y * 0.5, q.y);
    return smoothstep(1.02, 0.88, d);
}

// Compute cat's-eye optical clipping for off-axis bokeh discs near edges
float catsEyeClip(vec2 offsetUnit, vec2 screenDelta) {
    float r = length(screenDelta);
    vec2 dir = screenDelta / max(r, 1e-4);
    float shift = r * 0.65;
    float dRear = length(offsetUnit + dir * shift);
    return smoothstep(1.32, 1.05, dRear);
}

vec3 toLinear(vec3 c) {
    return pow(max(c, vec3(0.0)), vec3(2.2));
}

vec3 toSrgb(vec3 c) {
    return pow(max(c, vec3(0.0)), vec3(1.0 / 2.2));
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    float aspect = res.x / res.y;

    float maxRad = clamp(u_radius_px > 0.0 ? u_radius_px : 12.0, 1.0, 32.0);
    float squeeze = clamp(u_squeeze > 0.0 ? u_squeeze : 1.85, 1.0, 2.8);
    float focusR = clamp(u_focus_radius >= 0.0 ? u_focus_radius : 0.28, 0.0, 0.85);
    float hiWeight = clamp(u_highlight_wt > 0.0 ? u_highlight_wt : 2.2, 1.0, 5.0);

    // Subtle breathing focus pull over time if focus zone is active
    vec2 centered = (v_uv - 0.5) * vec2(aspect, 1.0);
    float distFromFocus = length(centered);
    float breath = 0.02 * sin(u_time * 0.7);
    float coc = smoothstep(focusR + breath, focusR + 0.45, distFromFocus);

    vec4 centerSample = texture(u_tex, v_uv);
    if (coc < 0.005) {
        fragColor = centerSample;
        return;
    }

    vec3 accum = vec3(0.0);
    float wSum = 0.0;
    vec2 screenDelta = (v_uv - 0.5) * 2.0;

    // 3 concentric hexagonal rings (1 + 6 + 12 + 18 = 37 structured taps)
    const int RINGS = 3;
    float radiusNow = maxRad * coc;

    // Center tap
    vec3 cLin = toLinear(centerSample.rgb);
    float cLuma = dot(cLin, vec3(0.2126, 0.7152, 0.0722));
    float cWt = 1.0 + pow(cLuma, 2.0) * hiWeight;
    accum += cLin * cWt;
    wSum += cWt;

    for (int ring = 1; ring <= RINGS; ++ring) {
        float rf = float(ring) / float(RINGS);
        int steps = ring * 6;
        float angleStep = 6.2831853 / float(steps);
        for (int i = 0; i < 18; ++i) {
            if (i >= steps) break;
            float ang = float(i) * angleStep + 0.5235988; // 30 deg hex blade alignment
            vec2 unitPos = vec2(cos(ang), sin(ang)) * rf;

            float blade = hexApertureMask(unitPos);
            float cats = catsEyeClip(unitPos, screenDelta);
            float aperture = blade * cats;

            // Anamorphic lenses elongate bokeh vertically (compress horizontally)
            vec2 anamOffset = vec2(unitPos.x / squeeze, unitPos.y) * radiusNow * texel;
            vec2 sampleUv = clamp(v_uv + anamOffset, texel, 1.0 - texel);
            vec3 sLin = toLinear(texture(u_tex, sampleUv).rgb);

            float sLuma = dot(sLin, vec3(0.2126, 0.7152, 0.0722));
            // Specular highlights carry more energy into the hexagonal bokeh disc
            float specGain = 1.0 + pow(clamp(sLuma, 0.0, 2.0), 2.2) * hiWeight;
            // Subtle outer aperture ring brightening (spherical aberration edge rim)
            float rim = mix(0.88, 1.18, smoothstep(0.65, 1.0, rf));
            float w = aperture * specGain * rim;

            accum += sLin * w;
            wSum += w;
        }
    }

    vec3 bokehRgb = toSrgb(accum / max(wSum, 1e-5));
    vec3 finalRgb = mix(centerSample.rgb, bokehRgb, coc);
    fragColor = vec4(clamp(finalRgb, 0.0, 1.0), centerSample.a);
}
