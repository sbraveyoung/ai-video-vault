#version 300 es
precision highp float;

// ============================================================================
// SHADER_48: Infrared False-Color Aerochrome Foliage Shift (红外胶片伪彩滤镜)
// Algorithm: Emulates Kodak Aerochrome III 1443 color-infrared film with yellow
//            #12 minus-blue filter: chlorophyll-rich green foliage undergoes
//            Wood-effect reflection into vibrant crimson/magenta while blue
//            skies deepen into dramatic navy/cobalt and warm stone stays ivory.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_ir_shift    - Chlorophyll crimson reflectance push, 0.0..1.5 (默认 1.0)
//   u_sky_deepen  - Cobalt/indigo Rayleigh sky darkening, 0.0..1.0 (默认 0.65)
//   u_hue_rotate  - Fine infrared crimson-to-coral hue trim in deg, -35..35 (默认 0.0)
//   u_intensity   - Mix with natural visible spectrum, 0.0..1.0 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_ir_shift;
uniform float u_sky_deepen;
uniform float u_hue_rotate;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

// Rodrigues rotation around achromatic (1,1,1) axis for clean hue shift
vec3 rotateHue(vec3 col, float deg) {
    float rad = radians(deg);
    const vec3 k = vec3(0.57735027);
    float c = cos(rad);
    float s = sin(rad);
    return col * c + cross(k, col) * s + k * dot(k, col) * (1.0 - c);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec4 src = texture(u_tex, v_uv);

    float irShift = clamp(u_ir_shift > 0.0 ? u_ir_shift : 1.0, 0.0, 1.6);
    float skyDeep = clamp(u_sky_deepen >= 0.0 ? u_sky_deepen : 0.65, 0.0, 1.0);
    float hueDeg = clamp(u_hue_rotate, -45.0, 45.0);
    float mixAmt = clamp(u_intensity > 0.0 ? u_intensity : 1.0, 0.0, 1.0);

    vec3 rgb = clamp(src.rgb, 0.0, 1.0);

    // Estimate synthetic near-infrared reflectance (Wood effect peaks on foliage greens)
    float greenDominance = max(rgb.g - max(rgb.r, rgb.b) * 0.78, 0.0);
    float foliageMask = smoothstep(0.02, 0.28, greenDominance);
    float syntheticNIR = clamp(rgb.g * 1.15 + greenDominance * 1.45 * irShift + rgb.r * 0.18 - rgb.b * 0.25, 0.0, 1.25);

    // Classic Aerochrome dye coupler swap:
    //   NIR -> Cyan-forming (renders Red/Crimson)
    //   Red -> Yellow-forming (renders Green/Amber)
    //   Green -> Magenta-forming (renders Blue/Cyan)
    vec3 aero;
    aero.r = clamp(syntheticNIR * 1.08, 0.0, 1.0);
    aero.g = clamp(rgb.r * 0.78 + rgb.b * 0.16 - foliageMask * 0.42 * irShift, 0.0, 1.0);
    aero.b = clamp(rgb.g * 0.42 + rgb.b * 0.52 - foliageMask * 0.20 * irShift, 0.0, 1.0);

    // Blend vivid crimson-magenta boost specifically on chlorophyll foliage zones
    vec3 crimsonFoliage = vec3(
        clamp(0.68 + 0.32 * rgb.g, 0.0, 1.0),
        clamp(0.08 + 0.16 * rgb.r, 0.0, 1.0),
        clamp(0.18 + 0.20 * rgb.b, 0.0, 1.0)
    ) * (0.65 + 0.55 * dot(rgb, vec3(0.3, 0.6, 0.1)));
    aero = mix(aero, crimsonFoliage, foliageMask * clamp(irShift * 0.75, 0.0, 1.0));

    // Deepen high-blue Rayleigh sky zones (minus-blue yellow filter absorption)
    float blueDominance = smoothstep(0.05, 0.32, rgb.b - max(rgb.r, rgb.g) * 0.85);
    vec3 deepSky = vec3(aero.r * 0.28, aero.g * 0.46, clamp(aero.b * 0.85 + 0.12, 0.0, 1.0));
    aero = mix(aero, deepSky, blueDominance * skyDeep);

    // Fine hue trim + subtle film contrast curve
    aero = rotateHue(aero, hueDeg);
    aero = smoothstep(vec3(-0.03), vec3(1.03), aero);

    // Subtle 35mm IR halation grain using u_resolution and u_time
    float gNoise = fract(sin(dot(v_uv * res, vec2(19.19, 73.73)) + floor(u_time * 24.0)) * 43758.5453);
    aero += (gNoise - 0.5) * 0.018;

    fragColor = vec4(clamp(mix(src.rgb, aero, mixAmt), 0.0, 1.0), src.a);
}
