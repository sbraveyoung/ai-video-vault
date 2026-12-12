#!/usr/bin/env python3
"""Generate GLSL ES 3.00 fragment shaders shader_01..shader_15 in 25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/."""
from __future__ import annotations

from pathlib import Path

OUT_DIR = Path("/Users/sbraveyoung/Downloads/AI/video/25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库")

HEADER = """#version 300 es
precision highp float;

// ============================================================================
// {sid}: {title_en} ({title_zh})
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

"""

SHADERS_01_15: list[tuple[str, str, str, str]] = [
    (
        "shader_01_anamorphic_flare.glsl",
        "Anamorphic Lens Flare",
        "电影变形宽银幕蓝金水平拉丝眩光",
        """float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec4 src = texture(u_tex0, uv);
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec3 streak = vec3(0.0);
    float totalW = 0.0;
    for (int i = -10; i <= 10; i++) {
        float fi = float(i);
        float w = exp(-0.045 * fi * fi);
        vec2 off = vec2(fi * 0.012 * (0.6 + 0.4 * amt), 0.0);
        vec3 s = texture(u_tex0, clamp(uv + off, 0.0, 1.0)).rgb;
        float hi = smoothstep(0.62, 1.0, luma(s));
        streak += s * hi * w;
        totalW += w;
    }
    streak /= max(totalW, 0.0001);
    float shimmer = 0.92 + 0.08 * sin(u_time * 3.2 + uv.y * 18.0);
    vec3 tint = mix(vec3(0.22, 0.58, 1.0), vec3(1.0, 0.78, 0.42), uv.x);
    vec3 col = src.rgb + streak * tint * (1.45 * amt * shimmer);
    fragColor = vec4(clamp(col, 0.0, 1.0), src.a);
}
""",
    ),
    (
        "shader_02_chromatic_aberration.glsl",
        "Radial Chromatic Aberration",
        "镜头径向RGB色散色差",
        """void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 dir = uv - vec2(0.5);
    float dist = length(dir);
    float pulse = 1.0 + 0.12 * sin(u_time * 2.5);
    vec2 shift = dir * dist * 0.028 * clamp(u_intensity, 0.0, 2.0) * pulse;
    float r = texture(u_tex0, clamp(uv + shift, 0.0, 1.0)).r;
    float g = texture(u_tex0, uv).g;
    float b = texture(u_tex0, clamp(uv - shift, 0.0, 1.0)).b;
    float a = texture(u_tex0, uv).a;
    fragColor = vec4(r, g, b, a);
}
""",
    ),
    (
        "shader_03_crt_scanlines.glsl",
        "CRT Monitor Scanlines",
        "复古CRT显像管曲率扫描线",
        """vec2 barrel(vec2 uv, float k) {
    vec2 p = uv * 2.0 - 1.0;
    p *= 1.0 + k * dot(p, p);
    return p * 0.5 + 0.5;
}

void main() {
    vec2 uv0 = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 uv = barrel(uv0, 0.14 * amt);
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
        fragColor = vec4(0.0, 0.0, 0.0, 1.0);
        return;
    }
    vec2 px = vec2(1.5 / u_resolution.x, 0.0) * amt;
    vec3 col;
    col.r = texture(u_tex0, clamp(uv + px, 0.0, 1.0)).r;
    col.g = texture(u_tex0, uv).g;
    col.b = texture(u_tex0, clamp(uv - px, 0.0, 1.0)).b;
    float scan = 0.84 + 0.16 * sin(uv.y * u_resolution.y * 1.65 + u_time * 6.0);
    float triad = 0.93 + 0.07 * sin(gl_FragCoord.x * 2.1);
    float roll = 0.96 + 0.04 * sin(uv.y * 10.0 - u_time * 3.0);
    vec2 vig = uv * (1.0 - uv);
    float vMask = pow(clamp(vig.x * vig.y * 16.0, 0.0, 1.0), 0.25);
    col *= mix(1.0, scan * triad * roll * vMask, clamp(amt, 0.0, 1.0));
    fragColor = vec4(col, 1.0);
}
""",
    ),
    (
        "shader_04_watercolor_bleed.glsl",
        "Watercolor Pigment Bleed",
        "水彩纸纹颜料晕染滤镜",
        """float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 4; i++) {
        v += a * noise(p);
        p *= 2.04;
        a *= 0.5;
    }
    return v;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 1.5);
    float n1 = fbm(uv * 10.0 + u_time * 0.08);
    float n2 = fbm(uv * 10.0 + vec2(5.2, 1.3) - u_time * 0.06);
    vec2 warp = (vec2(n1, n2) - 0.5) * 0.022 * amt;
    vec3 c0 = texture(u_tex0, clamp(uv + warp, 0.0, 1.0)).rgb;
    vec3 c1 = texture(u_tex0, clamp(uv + warp * 1.8 + vec2(0.004, -0.004), 0.0, 1.0)).rgb;
    vec3 paint = mix(c0, c1, 0.35);
    float edge = length(c0 - c1);
    paint -= vec3(edge * 0.55 * amt);
    float paper = 0.93 + 0.14 * fbm(uv * 48.0);
    paint = mix(texture(u_tex0, uv).rgb, paint * paper, clamp(amt, 0.0, 1.0));
    fragColor = vec4(clamp(paint, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_05_ink_wash_edge.glsl",
        "Chinese Ink Wash Edge",
        "水墨丹青勾边宣纸晕染",
        """float luma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

float hash21(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 px = 1.5 / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 1.5);
    float tl = luma(texture(u_tex0, uv + px * vec2(-1.0,  1.0)).rgb);
    float tc = luma(texture(u_tex0, uv + px * vec2( 0.0,  1.0)).rgb);
    float tr = luma(texture(u_tex0, uv + px * vec2( 1.0,  1.0)).rgb);
    float ml = luma(texture(u_tex0, uv + px * vec2(-1.0,  0.0)).rgb);
    float mr = luma(texture(u_tex0, uv + px * vec2( 1.0,  0.0)).rgb);
    float bl = luma(texture(u_tex0, uv + px * vec2(-1.0, -1.0)).rgb);
    float bc = luma(texture(u_tex0, uv + px * vec2( 0.0, -1.0)).rgb);
    float br = luma(texture(u_tex0, uv + px * vec2( 1.0, -1.0)).rgb);
    float gx = -tl - 2.0 * ml - bl + tr + 2.0 * mr + br;
    float gy = -tl - 2.0 * tc - tr + bl + 2.0 * bc + br;
    float edge = smoothstep(0.14, 0.55, sqrt(gx * gx + gy * gy));
    vec3 src = texture(u_tex0, uv).rgb;
    float gray = luma(src);
    float wash = smoothstep(0.08, 0.92, gray);
    vec3 xuan = vec3(0.94, 0.92, 0.87) * (0.96 + 0.06 * hash21(floor(uv * 240.0)));
    vec3 ink = vec3(0.07, 0.08, 0.10);
    vec3 sumi = mix(ink, xuan, wash * (1.0 - 0.82 * edge));
    sumi = mix(sumi, src * vec3(0.95, 0.93, 0.88), 0.18);
    fragColor = vec4(mix(src, sumi, clamp(amt, 0.0, 1.0)), 1.0);
}
""",
    ),
    (
        "shader_06_halation_film_bloom.glsl",
        "35mm Film Halation Bloom",
        "35mm胶片红橙高光光晕扩散",
        """float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 px = 1.0 / u_resolution.xy;
    vec4 src = texture(u_tex0, uv);
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec3 halo = vec3(0.0);
    float wSum = 0.0;
    for (int x = -3; x <= 3; x++) {
        for (int y = -3; y <= 3; y++) {
            vec2 o = vec2(float(x), float(y));
            float w = exp(-0.18 * dot(o, o));
            vec3 s = texture(u_tex0, clamp(uv + o * px * 5.0, 0.0, 1.0)).rgb;
            float hi = smoothstep(0.68, 1.0, luma(s));
            halo += s * hi * w;
            wSum += w;
        }
    }
    halo /= max(wSum, 0.0001);
    vec3 halationTint = vec3(1.0, 0.28, 0.08);
    vec3 col = src.rgb + halo * halationTint * (1.35 * amt);
    col = col / (1.0 + col * 0.15 * amt);
    fragColor = vec4(clamp(col, 0.0, 1.0), src.a);
}
""",
    ),
    (
        "shader_07_radial_speed_blur.glsl",
        "Radial Zoom Speed Blur",
        "径向高速动感放射模糊",
        """void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 center = vec2(0.5);
    vec2 dir = uv - center;
    float amt = clamp(u_intensity, 0.0, 2.0) * 0.045;
    vec3 acc = vec3(0.0);
    float wSum = 0.0;
    for (int i = 0; i < 16; i++) {
        float t = float(i) / 15.0;
        float w = 1.0 - t * 0.6;
        vec2 sampleUv = clamp(uv - dir * t * amt * (1.0 + 0.15 * sin(u_time * 4.0)), 0.0, 1.0);
        acc += texture(u_tex0, sampleUv).rgb * w;
        wSum += w;
    }
    vec3 blurred = acc / wSum;
    float mask = smoothstep(0.12, 0.65, length(dir));
    vec3 src = texture(u_tex0, uv).rgb;
    fragColor = vec4(mix(src, blurred, mask), 1.0);
}
""",
    ),
    (
        "shader_08_glitch_vhs_tear.glsl",
        "VHS Tracking Glitch Tear",
        "故障VHS磁带水平撕裂与色偏",
        """float hash11(float p) {
    return fract(sin(p * 127.1) * 43758.5453123);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    float tBucket = floor(u_time * 14.0);
    float band = floor(uv.y * 28.0);
    float rnd = hash11(band + tBucket * 31.7);
    float tear = step(0.84, rnd) * (hash11(band * 7.3 + tBucket) - 0.5) * 0.14 * amt;
    float wave = sin(uv.y * 45.0 + u_time * 22.0) * 0.003 * amt;
    vec2 u = vec2(fract(uv.x + tear + wave), uv.y);
    float split = (0.008 + abs(tear) * 0.35) * amt;
    float r = texture(u_tex0, clamp(u + vec2(split, 0.0), 0.0, 1.0)).r;
    float g = texture(u_tex0, u).g;
    float b = texture(u_tex0, clamp(u - vec2(split, 0.0), 0.0, 1.0)).b;
    float snow = (hash11(uv.x * 317.0 + uv.y * 913.0 + u_time * 60.0) - 0.5) * 0.14 * amt;
    float trackBar = smoothstep(0.96, 1.0, sin(uv.y * 6.0 - u_time * 1.4));
    vec3 col = vec3(r, g, b) + vec3(snow) + vec3(trackBar * 0.18 * amt);
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_09_liquid_glass_distortion.glsl",
        "Liquid Glass Refraction",
        "液态水波玻璃折射畸变",
        """void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 p = uv * 6.0;
    float w1 = sin(p.x * 1.4 + u_time * 1.7) * cos(p.y * 1.3 - u_time * 1.2);
    float w2 = cos((p.x + p.y) * 1.1 - u_time * 2.1);
    vec2 grad = vec2(w1 + w2 * 0.5, w1 - w2 * 0.5);
    vec2 refUv = clamp(uv + grad * 0.022 * amt, 0.0, 1.0);
    vec3 col;
    col.r = texture(u_tex0, clamp(refUv + vec2(0.003, 0.0) * amt, 0.0, 1.0)).r;
    col.g = texture(u_tex0, refUv).g;
    col.b = texture(u_tex0, clamp(refUv - vec2(0.003, 0.0) * amt, 0.0, 1.0)).b;
    float spec = pow(clamp(dot(normalize(vec3(grad, 1.0)), normalize(vec3(0.4, 0.6, 0.8))), 0.0, 1.0), 18.0);
    col += vec3(0.75, 0.90, 1.0) * spec * 0.28 * amt;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_10_heat_haze_shimmer.glsl",
        "Convective Heat Haze Shimmer",
        "热浪空气折射上升波动",
        """float hash21(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
        mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
        f.y
    );
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 q = vec2(uv.x * 12.0, uv.y * 8.0 - u_time * 3.2);
    float nx = noise(q) - 0.5;
    float ny = noise(q + vec2(7.1, 3.4)) - 0.5;
    float heightMask = smoothstep(0.95, 0.15, uv.y);
    vec2 dUv = vec2(nx, ny) * 0.018 * amt * heightMask;
    vec3 col = texture(u_tex0, clamp(uv + dUv, 0.0, 1.0)).rgb;
    col = mix(col, col * vec3(1.05, 1.0, 0.94), 0.25 * amt * heightMask);
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_11_starry_bokeh.glsl",
        "Starry Lens Bokeh Overlay",
        "星芒光斑散景虚化叠加",
        """float hash21(vec2 p) {
    p = fract(p * vec2(234.34, 435.345));
    p += dot(p, p + 34.23);
    return fract(p.x * p.y);
}

vec3 bokehLayer(vec2 uv, float scale, float speed) {
    vec2 gv = fract(uv * scale) - 0.5;
    vec2 id = floor(uv * scale);
    vec3 acc = vec3(0.0);
    for (int y = -1; y <= 1; y++) {
        for (int x = -1; x <= 1; x++) {
            vec2 off = vec2(float(x), float(y));
            vec2 cid = id + off;
            float n = hash21(cid);
            if (n > 0.62) {
                vec2 pos = off + vec2(
                    sin(u_time * speed + n * 19.0) * 0.32,
                    cos(u_time * speed * 0.8 + n * 31.0) * 0.32
                );
                float d = length(gv - pos);
                float rad = 0.08 + 0.16 * fract(n * 17.3);
                float disc = smoothstep(rad, rad * 0.65, d) * (0.45 + 0.55 * smoothstep(rad * 0.2, rad * 0.9, d));
                float glint = exp(-d * 18.0) * (0.5 + 0.5 * sin(u_time * 4.0 + n * 40.0));
                vec3 tint = mix(vec3(1.0, 0.82, 0.45), vec3(0.45, 0.82, 1.0), fract(n * 9.1));
                acc += tint * (disc * 0.42 + glint * 0.7);
            }
        }
    }
    return acc;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 asp = vec2(u_resolution.x / u_resolution.y, 1.0);
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec3 b = bokehLayer(uv * asp, 5.0, 0.55) + bokehLayer(uv * asp + vec2(1.7, 0.8), 9.0, 0.85) * 0.65;
    fragColor = vec4(clamp(src + b * amt, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_12_aurora_curtain.glsl",
        "Polar Aurora Light Curtain",
        "极光流体光幕滤镜",
        """float hash21(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
        mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
        f.y
    );
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec3 aurora = vec3(0.0);
    for (int i = 0; i < 4; i++) {
        float fi = float(i);
        float wave = sin(uv.x * (3.0 + fi * 1.4) + u_time * (0.45 + fi * 0.12) + fi * 2.1) * 0.14;
        float n = noise(vec2(uv.x * (4.0 + fi * 2.0) + u_time * 0.2, fi * 3.7));
        float bandY = 0.42 + fi * 0.11 + wave + (n - 0.5) * 0.16;
        float ribbon = exp(-abs(uv.y - bandY) * 11.0) * smoothstep(0.0, 0.55, uv.y);
        vec3 c = mix(vec3(0.10, 0.95, 0.62), vec3(0.45, 0.32, 0.98), fi / 3.0);
        aurora += c * ribbon * (0.38 + 0.35 * n);
    }
    vec3 outCol = 1.0 - (1.0 - src) * (1.0 - clamp(aurora * amt, 0.0, 1.0));
    fragColor = vec4(outCol, 1.0);
}
""",
    ),
    (
        "shader_13_underwater_caustics.glsl",
        "Underwater Light Caustics",
        "深海焦散水波光网折射",
        """float causticPattern(vec2 p, float t) {
    vec2 i = p;
    float c = 1.0;
    float inten = 0.05;
    for (int n = 0; n < 4; n++) {
        float fn = float(n + 1);
        float tt = t * (1.0 - 2.6 / fn);
        i = p + vec2(
            cos(tt - i.x) + sin(tt + i.y),
            sin(tt - i.y) + cos(tt + i.x)
        );
        c += 1.0 / max(length(vec2(p.x / (sin(i.x + tt) / inten), p.y / (cos(i.y + tt) / inten))), 0.001);
    }
    c /= 4.0;
    c = 1.15 - pow(c, 1.4);
    return pow(clamp(abs(c), 0.0, 1.0), 6.0);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 p = uv * 5.2;
    float c = causticPattern(p, u_time * 0.65);
    vec2 warp = vec2(sin(uv.y * 16.0 + u_time * 2.0), cos(uv.x * 16.0 - u_time * 1.8)) * 0.006 * amt;
    vec3 src = texture(u_tex0, clamp(uv + warp, 0.0, 1.0)).rgb;
    vec3 tint = src * mix(vec3(1.0), vec3(0.74, 0.94, 1.05), 0.55 * clamp(amt, 0.0, 1.0));
    vec3 col = tint + vec3(0.32, 0.88, 1.0) * c * 0.65 * amt;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_14_rain_droplets_lens.glsl",
        "Rain Droplets on Camera Lens",
        "镜头雨滴滑落折射滤镜",
        """float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

vec2 dropLayer(vec2 uv, float t) {
    vec2 aspect = vec2(2.0, 1.0);
    vec2 st = uv * aspect;
    st.y += t * 0.22;
    vec2 id = floor(st);
    vec2 gv = fract(st) - 0.5;
    float n = hash21(id);
    t += n * 6.2831;
    float w = uv.y * 10.0;
    float x = (n - 0.5) * 0.72;
    x += (0.4 - abs(x)) * sin(3.0 * w) * pow(sin(w), 6.0) * 0.45;
    float y = -sin(t + sin(t + sin(t) * 0.5)) * 0.42;
    y -= (gv.x - x) * (gv.x - x);
    vec2 dropPos = (gv - vec2(x, y)) / aspect;
    float drop = smoothstep(0.055, 0.025, length(dropPos));
    vec2 trailPos = (gv - vec2(x, t * 0.22)) / aspect;
    trailPos.y = (fract(trailPos.y * 8.0) - 0.5) / 8.0;
    float trail = smoothstep(0.028, 0.01, length(trailPos));
    float fogTrail = smoothstep(-0.04, 0.04, dropPos.y) * smoothstep(0.45, y, gv.y);
    return dropPos * drop * 2.4 + trailPos * trail * fogTrail * 0.8;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 d = dropLayer(uv * 5.0, u_time * 0.9) + dropLayer(uv * 9.0 + vec2(3.1, 1.7), u_time * 1.15) * 0.65;
    vec3 col = texture(u_tex0, clamp(uv - d * 0.45 * amt, 0.0, 1.0)).rgb;
    float highlight = clamp(length(d) * 5.5, 0.0, 1.0);
    col += vec3(0.75, 0.86, 1.0) * highlight * 0.16 * amt;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_15_vignette_grain.glsl",
        "Cinema Vignette and Film Grain",
        "电影光学暗角与35mm胶片颗粒",
        """float hash21(vec2 p) {
    p = fract(p * vec2(233.34, 851.73));
    p += dot(p, p + 23.45);
    return fract(p.x * p.y);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec4 src = texture(u_tex0, uv);
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 p = (uv - 0.5) * vec2(u_resolution.x / u_resolution.y, 1.0);
    float r2 = dot(p, p);
    float vig = 1.0 - smoothstep(0.18, 0.95, r2) * 0.58 * clamp(amt, 0.0, 1.2);
    float tSeed = fract(u_time * 24.0);
    float g1 = hash21(gl_FragCoord.xy * 0.75 + tSeed * 100.0);
    float g2 = hash21(gl_FragCoord.xy * 0.75 - tSeed * 73.0);
    float grain = ((g1 + g2) - 1.0) * 0.065 * amt;
    vec3 col = src.rgb * vig + vec3(grain);
    fragColor = vec4(clamp(col, 0.0, 1.0), src.a);
}
""",
    ),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fname, title_en, title_zh, body in SHADERS_01_15:
        sid = fname.split("_")[0].upper() + "_" + fname.split("_")[1]
        content = HEADER.format(sid=sid, title_en=title_en, title_zh=title_zh) + body
        (OUT_DIR / fname).write_text(content, encoding="utf-8")
    print(f"Generated {len(SHADERS_01_15)} GLSL shaders (01..15) in {OUT_DIR}")


if __name__ == "__main__":
    main()
