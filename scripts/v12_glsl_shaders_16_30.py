#!/usr/bin/env python3
"""Generate GLSL ES 3.00 fragment shaders shader_16..shader_30 + SHADER_USAGE_GUIDE.md."""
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

SHADERS_16_30: list[tuple[str, str, str, str]] = [
    (
        "shader_16_prism_split.glsl",
        "Optical Prism Spectral Split",
        "水晶三棱镜光谱分色折射",
        """void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    float ang = u_time * 0.45;
    vec2 axis = vec2(cos(ang), sin(ang));
    float facet = sin(dot(uv - 0.5, axis) * 14.0);
    vec2 off = axis * (0.014 + 0.012 * facet) * amt;
    vec3 cR = texture(u_tex0, clamp(uv + off * 1.4, 0.0, 1.0)).rgb * vec3(1.0, 0.15, 0.0);
    vec3 cG = texture(u_tex0, clamp(uv + off * 0.2, 0.0, 1.0)).rgb * vec3(0.0, 0.95, 0.15);
    vec3 cB = texture(u_tex0, clamp(uv - off * 1.2, 0.0, 1.0)).rgb * vec3(0.05, 0.15, 1.0);
    vec3 prism = clamp(cR + cG + cB, 0.0, 1.0);
    vec3 src = texture(u_tex0, uv).rgb;
    fragColor = vec4(mix(src, prism, clamp(amt, 0.0, 1.0)), 1.0);
}
""",
    ),
    (
        "shader_17_hex_pixelate.glsl",
        "Hexagonal Honeycomb Pixelate",
        "六边形蜂窝几何像素化",
        """vec2 hexCenter(vec2 p) {
    vec2 r = vec2(1.0, 1.7320508);
    vec2 h = r * 0.5;
    vec2 a = mod(p, r) - h;
    vec2 b = mod(p - h, r) - h;
    vec2 gv = dot(a, a) < dot(b, b) ? a : b;
    return p - gv;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.05, 2.0);
    float cells = mix(110.0, 22.0, clamp(amt * 0.65, 0.0, 1.0));
    vec2 asp = vec2(u_resolution.x / u_resolution.y, 1.0);
    vec2 p = uv * asp * cells;
    vec2 hc = hexCenter(p);
    vec2 sampleUv = clamp((hc / cells) / asp, 0.0, 1.0);
    vec2 d = abs(p - hc);
    float hexDist = max(d.x, dot(d, vec2(0.5, 0.8660254)));
    float bevel = 1.0 - smoothstep(0.42, 0.50, hexDist) * 0.28;
    vec3 col = texture(u_tex0, sampleUv).rgb * bevel;
    fragColor = vec4(col, 1.0);
}
""",
    ),
    (
        "shader_18_spiral_vortex.glsl",
        "Spiral Energy Vortex Warp",
        "螺旋旋涡时空扭曲滤镜",
        """void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 p = uv - 0.5;
    float r = length(p);
    float swirl = (1.0 - smoothstep(0.0, 0.68, r)) * 3.8 * amt;
    float a = swirl + sin(u_time * 1.2) * 0.35 * amt * (1.0 - r);
    float cs = cos(a);
    float sn = sin(a);
    vec2 rp = mat2(cs, -sn, sn, cs) * p + 0.5;
    vec3 col = texture(u_tex0, clamp(rp, 0.0, 1.0)).rgb;
    float ring = exp(-abs(r - 0.28) * 18.0) * 0.22 * amt;
    col += vec3(0.35, 0.72, 1.0) * ring;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_19_fire_burn_dissolve.glsl",
        "Fire Ember Burn Dissolve",
        "烈焰燃烧余烬溶解遮罩",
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

float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 5; i++) {
        v += a * noise(p);
        p *= 2.03;
        a *= 0.5;
    }
    return v;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec4 src = texture(u_tex0, uv);
    float progress = clamp(u_intensity, 0.0, 1.0);
    float n = fbm(uv * 5.5 + vec2(0.0, -u_time * 0.45));
    float field = mix(n, uv.y * 0.55 + n * 0.45, 0.45);
    float alpha = smoothstep(progress - 0.04, progress + 0.04, field);
    float ember = smoothstep(progress - 0.08, progress + 0.01, field) * (1.0 - smoothstep(progress + 0.01, progress + 0.11, field));
    vec3 flame = mix(vec3(1.0, 0.18, 0.02), vec3(1.0, 0.88, 0.25), clamp(ember * 1.4, 0.0, 1.0));
    vec3 charEdge = src.rgb * smoothstep(progress + 0.02, progress + 0.16, field);
    vec3 col = charEdge * alpha + flame * ember * 2.1;
    fragColor = vec4(clamp(col, 0.0, 1.0), max(alpha, ember));
}
""",
    ),
    (
        "shader_20_frost_freeze_matte.glsl",
        "Crystalline Frost Freeze Matte",
        "冰晶寒霜边缘冻结遮罩",
        """vec2 hash22(vec2 p) {
    p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
    return fract(sin(p) * 43758.5453);
}

float voronoi(vec2 x) {
    vec2 n = floor(x);
    vec2 f = fract(x);
    float md = 8.0;
    for (int j = -1; j <= 1; j++) {
        for (int i = -1; i <= 1; i++) {
            vec2 g = vec2(float(i), float(j));
            vec2 o = hash22(n + g);
            vec2 r = g + o - f;
            md = min(md, dot(r, r));
        }
    }
    return sqrt(md);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 1.5);
    float edgeDist = length((uv - 0.5) * vec2(1.15, 1.0));
    float crystal = voronoi(uv * 16.0) * 0.6 + voronoi(uv * 34.0) * 0.4;
    float frostMask = smoothstep(0.75 - amt * 0.55, 0.95 - amt * 0.32, edgeDist + crystal * 0.28);
    vec2 refractUv = clamp(uv + vec2(crystal - 0.5) * 0.024 * frostMask, 0.0, 1.0);
    vec3 src = texture(u_tex0, refractUv).rgb;
    vec3 ice = vec3(0.76, 0.91, 1.0) * (0.85 + 0.25 * crystal);
    float sparkle = pow(clamp(1.0 - crystal, 0.0, 1.0), 8.0) * (0.6 + 0.4 * sin(u_time * 3.0 + uv.x * 20.0));
    vec3 col = mix(src, mix(src, ice, 0.68) + vec3(sparkle * 0.45), frostMask);
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_21_cinematic_duotone.glsl",
        "Cinematic Teal-Gold Duotone",
        "电影级青金双色调色映射",
        """void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec4 src = texture(u_tex0, uv);
    float amt = clamp(u_intensity, 0.0, 1.0);
    float l = dot(src.rgb, vec3(0.2126, 0.7152, 0.0722));
    l = smoothstep(0.04, 0.96, l);
    vec3 shadowCol = vec3(0.04, 0.16, 0.24);
    vec3 midCol = vec3(0.14, 0.48, 0.56);
    vec3 highCol = vec3(0.98, 0.78, 0.42);
    vec3 duo = l < 0.5
        ? mix(shadowCol, midCol, l * 2.0)
        : mix(midCol, highCol, (l - 0.5) * 2.0);
    fragColor = vec4(mix(src.rgb, duo, amt), src.a);
}
""",
    ),
    (
        "shader_22_neon_edge_glow.glsl",
        "Cyberpunk Neon Edge Glow",
        "赛博霓虹轮廓高光描边",
        """float luma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 px = 1.5 / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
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
    float edge = smoothstep(0.10, 0.48, sqrt(gx * gx + gy * gy));
    vec3 neon = mix(vec3(0.05, 0.92, 1.0), vec3(1.0, 0.16, 0.72), 0.5 + 0.5 * sin(uv.x * 5.0 - u_time * 2.2));
    vec3 src = texture(u_tex0, uv).rgb;
    vec3 col = src * (1.0 - 0.35 * clamp(amt, 0.0, 1.0)) + neon * edge * 1.65 * amt;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_23_cinema_letterbox.glsl",
        "Anamorphic Cinema Letterbox",
        "电影宽银幕2.39比1上下黑边遮幅",
        """void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float bar = 0.125 * clamp(u_intensity, 0.0, 1.5);
    float feather = 1.5 / u_resolution.y;
    float topMask = smoothstep(1.0 - bar + feather, 1.0 - bar - feather, uv.y);
    float botMask = smoothstep(bar - feather, bar + feather, uv.y);
    float mask = topMask * botMask;
    vec4 src = texture(u_tex0, uv);
    float hairline = (1.0 - smoothstep(0.0, 2.0 / u_resolution.y, abs(uv.y - bar)))
                   + (1.0 - smoothstep(0.0, 2.0 / u_resolution.y, abs(uv.y - (1.0 - bar))));
    vec3 col = src.rgb * mask + vec3(0.18, 0.20, 0.24) * hairline * 0.25 * step(0.01, bar);
    fragColor = vec4(col, src.a);
}
""",
    ),
    (
        "shader_24_kaleidoscope.glsl",
        "N-Fold Mirror Kaleidoscope",
        "万花筒几何镜像对称折射",
        """void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 p = uv - 0.5;
    float r = length(p);
    float a = atan(p.y, p.x) + u_time * 0.35;
    float segments = 8.0;
    float sector = 6.2831853 / segments;
    a = mod(a, sector);
    a = abs(a - sector * 0.5);
    vec2 kUv = vec2(cos(a), sin(a)) * r + 0.5;
    kUv = clamp(kUv, 0.0, 1.0);
    vec3 src = texture(u_tex0, uv).rgb;
    vec3 kal = texture(u_tex0, kUv).rgb;
    fragColor = vec4(mix(src, kal, clamp(amt, 0.0, 1.0)), 1.0);
}
""",
    ),
    (
        "shader_25_plasma_energy.glsl",
        "Harmonic Plasma Energy Field",
        "谐波等离子能量波流场",
        """void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 1.5);
    vec2 p = (uv - 0.5) * 6.0;
    float v = sin(p.x + u_time * 1.4);
    v += sin((p.y + u_time * 1.1) * 1.3);
    v += sin((p.x + p.y + u_time) * 0.9);
    v += sin(length(p + vec2(sin(u_time * 0.7), cos(u_time * 0.9))) * 2.2);
    float phase = v * 0.785398;
    vec3 plasma = 0.5 + 0.5 * cos(phase + vec3(0.0, 2.1, 4.2));
    vec3 src = texture(u_tex0, uv).rgb;
    vec3 col = mix(src, 1.0 - (1.0 - src) * (1.0 - plasma * 0.85), clamp(amt, 0.0, 1.0));
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_26_light_leak_sweep.glsl",
        "Analog Film Light Leak Sweep",
        "胶片暖金洋红漏光扫屏",
        """void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 2.0);
    float sweep = fract(u_time * 0.22) * 1.6 - 0.3;
    float d1 = length((uv - vec2(sweep, 0.55)) * vec2(1.4, 0.75));
    float d2 = length((uv - vec2(sweep - 0.25, 0.35)) * vec2(1.1, 0.9));
    float g1 = exp(-d1 * d1 * 5.2);
    float g2 = exp(-d2 * d2 * 4.4);
    vec3 leak = vec3(1.0, 0.45, 0.12) * g1 + vec3(0.96, 0.18, 0.55) * g2 * 0.75;
    vec3 col = 1.0 - (1.0 - src) * (1.0 - clamp(leak * amt, 0.0, 1.0));
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_27_volumetric_fog.glsl",
        "Volumetric Drifting Fog",
        "体积晨雾丁达尔光柱叠层",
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

float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 5; i++) {
        v += a * noise(p);
        p *= 2.02;
        a *= 0.5;
    }
    return v;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 1.5);
    float fog1 = fbm(vec2(uv.x * 3.0 + u_time * 0.08, uv.y * 2.4));
    float fog2 = fbm(vec2(uv.x * 5.2 - u_time * 0.05, uv.y * 4.0 + 3.1));
    float shafts = pow(0.5 + 0.5 * sin((uv.x + uv.y * 0.35) * 14.0 + u_time * 0.3), 3.0) * smoothstep(0.1, 0.95, uv.y);
    float density = clamp((fog1 * 0.6 + fog2 * 0.4) * (1.15 - uv.y * 0.55) + shafts * 0.28, 0.0, 1.0);
    vec3 fogColor = mix(vec3(0.68, 0.78, 0.88), vec3(1.0, 0.93, 0.80), shafts);
    vec3 col = mix(src, fogColor, density * 0.52 * clamp(amt, 0.0, 1.0));
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_28_golden_dust.glsl",
        "Floating Golden Dust Motes",
        "鎏金微尘粒子飘浮叠层",
        """float hash21(vec2 p) {
    p = fract(p * vec2(127.34, 311.71));
    p += dot(p, p + 34.53);
    return fract(p.x * p.y);
}

float dustLayer(vec2 uv, float scale, float speed) {
    vec2 p = uv * scale + vec2(u_time * speed * 0.3, -u_time * speed);
    vec2 id = floor(p);
    vec2 gv = fract(p) - 0.5;
    float n = hash21(id);
    if (n < 0.72) return 0.0;
    vec2 pos = vec2(sin(u_time + n * 25.0), cos(u_time * 0.8 + n * 17.0)) * 0.3;
    float d = length(gv - pos);
    float twinkle = 0.55 + 0.45 * sin(u_time * 3.8 + n * 60.0);
    return smoothstep(0.14, 0.01, d) * twinkle;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec2 asp = vec2(u_resolution.x / u_resolution.y, 1.0);
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 2.0);
    float d = dustLayer(uv * asp, 14.0, 0.25)
            + dustLayer(uv * asp + vec2(4.2, 1.9), 24.0, 0.16) * 0.75
            + dustLayer(uv * asp + vec2(9.1, 6.4), 38.0, 0.10) * 0.5;
    vec3 gold = vec3(1.0, 0.84, 0.42);
    fragColor = vec4(clamp(src + gold * d * 0.95 * amt, 0.0, 1.0), 1.0);
}
""",
    ),
    (
        "shader_29_comic_halftone.glsl",
        "Comic Print Halftone Screen",
        "漫画网点印刷半调滤镜",
        """float halftone(vec2 p, float angle, float freq, float val) {
    float c = cos(angle);
    float s = sin(angle);
    vec2 rp = mat2(c, -s, s, c) * p * freq;
    vec2 g = fract(rp) - 0.5;
    float rad = sqrt(clamp(1.0 - val, 0.0, 1.0)) * 0.48;
    return smoothstep(rad + 0.05, rad - 0.05, length(g));
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec3 src = texture(u_tex0, uv).rgb;
    float amt = clamp(u_intensity, 0.0, 1.0);
    vec2 p = gl_FragCoord.xy / min(u_resolution.x, u_resolution.y);
    float freq = 64.0;
    float kC = halftone(p, 0.2618, freq, src.r);
    float kM = halftone(p, 1.3090, freq, src.g);
    float kY = halftone(p, 0.0000, freq, src.b);
    vec3 printCol = vec3(1.0 - kC, 1.0 - kM, 1.0 - kY);
    vec3 paper = vec3(0.97, 0.95, 0.90);
    vec3 comic = mix(paper, printCol * paper, 0.92);
    fragColor = vec4(mix(src, comic, amt), 1.0);
}
""",
    ),
    (
        "shader_30_motion_echo_trails.glsl",
        "Phosphor Motion Echo Trails",
        "动态多重残影拖尾光效",
        """void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 flow = vec2(cos(u_time * 1.1), sin(u_time * 0.85)) * 0.016 * amt;
    vec3 src = texture(u_tex0, uv).rgb;
    vec3 echo = vec3(0.0);
    float wSum = 0.0;
    for (int i = 1; i <= 6; i++) {
        float fi = float(i);
        float w = exp(-0.42 * fi);
        vec2 eUv = clamp(uv - flow * fi, 0.0, 1.0);
        vec3 s = texture(u_tex0, eUv).rgb;
        vec3 tint = mix(vec3(0.30, 0.85, 1.0), vec3(1.0, 0.35, 0.80), fi / 6.0);
        echo += s * tint * w;
        wSum += w;
    }
    echo /= max(wSum, 0.0001);
    vec3 col = max(src, echo * (0.85 * clamp(amt, 0.0, 1.2)));
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
""",
    ),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fname, title_en, title_zh, body in SHADERS_16_30:
        sid = fname.split("_")[0].upper() + "_" + fname.split("_")[1]
        content = HEADER.format(sid=sid, title_en=title_en, title_zh=title_zh) + body
        (OUT_DIR / fname).write_text(content, encoding="utf-8")
    print(f"Generated {len(SHADERS_16_30)} GLSL shaders (16..30) in {OUT_DIR}")


if __name__ == "__main__":
    main()
