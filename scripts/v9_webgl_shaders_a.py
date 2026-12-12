#!/usr/bin/env python3
"""GLSL procedural shader definitions (01..06) for Wave A WebGL2/GLSL Studio templates."""

from __future__ import annotations

COMMON_GLSL = r"""
float hash21(vec2 p) {
  p = fract(p * vec2(234.34, 435.345));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

vec2 hash22(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.xx + p3.yz) * p3.zy);
}

float vnoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

float fbm(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  mat2 rot = mat2(0.80, 0.60, -0.60, 0.80);
  for (int i = 0; i < 5; i++) {
    v += a * vnoise(p);
    p = rot * p * 2.02 + vec2(17.3, 9.1);
    a *= 0.5;
  }
  return v;
}

vec3 hueShift(vec3 col, float deg) {
  float rad = deg * 0.0174532925;
  float c = cos(rad);
  float s = sin(rad);
  vec3 k = vec3(0.57735027);
  return col * c + cross(k, col) * s + k * dot(k, col) * (1.0 - c);
}

mat2 rot2(float a) {
  float c = cos(a);
  float s = sin(a);
  return mat2(c, -s, s, c);
}
"""

SHADERS_A: list[dict] = [
    {
        "id": "webgl_01",
        "filename": "webgl_01_极光流光幕布生成器_AuroraCurtainStudio.html",
        "title": "极光流光幕布生成器",
        "subtitle": "Aurora Curtain GLSL Studio · 实时60fps极光光幕与星夜粒子",
        "default_aspect": "16:9",
        "defaults": {"speed": 1.0, "intensity": 1.15, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "北极翡翠极光", "a": [0.10, 0.96, 0.62], "b": [0.12, 0.72, 1.00], "c": [0.64, 0.28, 1.00]},
            {"name": "冰岛紫罗兰星夜", "a": [0.76, 0.24, 1.00], "b": [1.00, 0.26, 0.76], "c": [0.18, 0.82, 1.00]},
            {"name": "极地流金朝霞", "a": [1.00, 0.74, 0.24], "b": [1.00, 0.36, 0.42], "c": [0.95, 0.92, 0.70]},
            {"name": "纯净黑底滤色极光", "a": [0.04, 1.00, 0.78], "b": [0.40, 0.52, 1.00], "c": [0.92, 0.36, 1.00]},
        ],
        "glsl": r"""
vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 p = (uv - 0.5) * vec2(res.x / res.y, 1.0);
  vec2 m = (u_mouse - 0.5) * 0.25;
  p += m;

  // Deep starry twilight sky gradient (subtle so Screen-blend stays rich)
  vec3 sky = mix(vec3(0.01, 0.02, 0.05), vec3(0.03, 0.06, 0.12), clamp(uv.y * 1.1, 0.0, 1.0)) * 0.65;

  // Crisp subtle twinkling stars
  vec2 sg = floor(uv * vec2(res.x / res.y, 1.0) * 65.0);
  vec2 sf = fract(uv * vec2(res.x / res.y, 1.0) * 65.0) - 0.5;
  float rnd = hash21(sg);
  if (rnd > 0.965) {
    float tw = 0.55 + 0.45 * sin(t * 2.4 + rnd * 90.0);
    float star = exp(-dot(sf, sf) * 65.0) * tw * smoothstep(0.18, 0.55, uv.y);
    sky += vec3(0.85, 0.94, 1.0) * star * 0.85;
  }

  vec3 aur = vec3(0.0);
  for (int i = 0; i < 4; i++) {
    float fi = float(i);
    float layerT = t * (0.28 + fi * 0.09);
    float sx = p.x * (1.2 + fi * 0.45) * u_scale;
    float wave = sin(sx * 1.8 + layerT + fi * 1.7) * 0.16
               + cos(sx * 3.3 - layerT * 1.3 + fi) * 0.07
               + (fbm(vec2(sx * 0.9 + layerT * 0.4, fi * 3.1)) - 0.5) * 0.26;
    float baseY = -0.05 + fi * 0.11 + wave;
    float dy = p.y - baseY;

    // Asymmetric curtain: crisp glowing bottom rim rising into vertical magnetic light rays
    float curtain = dy > 0.0 ? exp(-dy * (3.2 + fi * 0.5)) : exp(dy * 18.0);
    float rays = 0.45 + 0.55 * pow(0.5 + 0.5 * sin(sx * 14.0 + fbm(vec2(sx * 2.5, layerT)) * 6.0 - layerT * 2.0), 1.8);
    float alt = clamp(dy * 2.4, 0.0, 1.0);
    vec3 cBand = mix(u_colA, mix(u_colB, u_colC, alt), clamp(alt * 1.2 + fi * 0.18, 0.0, 1.0));
    aur += cBand * curtain * rays * (0.46 - fi * 0.06);
  }

  vec3 col = sky + aur * u_intensity * 1.25;
  col *= 1.0 - 0.35 * dot(p * vec2(0.5, 0.7), p * vec2(0.5, 0.7));
  return col;
}
""",
    },
    {
        "id": "webgl_02",
        "filename": "webgl_02_水墨丹青流体扩散_InkWashFluidStudio.html",
        "title": "水墨丹青流体扩散",
        "subtitle": "Ink-Wash Fluid GLSL Studio · 实时国风宣纸水墨与青绿丹青晕染",
        "default_aspect": "9:16",
        "defaults": {"speed": 0.85, "intensity": 1.10, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "青绿山水丹青", "a": [0.12, 0.56, 0.52], "b": [0.85, 0.74, 0.44], "c": [0.95, 0.93, 0.86]},
            {"name": "黑曜鎏金墨韵", "a": [0.95, 0.72, 0.22], "b": [0.58, 0.36, 0.12], "c": [0.10, 0.09, 0.08]},
            {"name": "水墨朱砂印韵", "a": [0.82, 0.18, 0.16], "b": [0.32, 0.34, 0.38], "c": [0.94, 0.90, 0.82]},
            {"name": "空灵月白淡雾", "a": [0.68, 0.82, 0.88], "b": [0.22, 0.30, 0.38], "c": [0.04, 0.05, 0.07]},
        ],
        "glsl": r"""
vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 p = (uv - 0.5) * vec2(res.x / res.y, 1.0) * 2.1 * u_scale;
  p += (u_mouse - 0.5) * 0.4;

  // Dual-level domain-warped fluid turbulence for silky ink-wash plumes
  vec2 q = vec2(
    fbm(p + vec2(0.0, 0.0) + t * 0.14),
    fbm(p + vec2(5.2, 1.3) - t * 0.11)
  );
  vec2 r = vec2(
    fbm(p + 3.4 * q + vec2(1.7, 9.2) + t * 0.16),
    fbm(p + 3.4 * q + vec2(8.3, 2.8) - t * 0.13)
  );
  float f = fbm(p + 3.2 * r);

  // Organic mineral pigment edge granulation
  float edge = smoothstep(0.32, 0.68, length(q - r));
  float ridge = pow(clamp(1.0 - abs(f - 0.52) * 3.8, 0.0, 1.0), 2.4);

  vec3 darkInk = vec3(0.03, 0.035, 0.045);
  vec3 col = mix(u_colC * 0.18, u_colA, smoothstep(0.22, 0.72, f));
  col = mix(col, u_colB, smoothstep(0.35, 0.85, length(r) * 0.72) * 0.78);
  col = mix(col, darkInk, smoothstep(0.62, 0.92, dot(q, r)) * 0.65);
  col += (u_colB * 0.75 + vec3(0.25)) * ridge * edge * 0.68;

  // Subtle rice-paper fiber sheen
  float fiber = (vnoise(uv * res * 0.12) - 0.5) * 0.045;
  col = col * u_intensity + fiber;
  return col;
}
""",
    },
    {
        "id": "webgl_03",
        "filename": "webgl_03_赛博霓虹透视矩阵_CyberNeonGridStudio.html",
        "title": "赛博霓虹透视矩阵",
        "subtitle": "Cyber Neon Grid GLSL Studio · 实时3D无限透视激光网格与地平线脉冲",
        "default_aspect": "16:9",
        "defaults": {"speed": 1.0, "intensity": 1.15, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "赛博青粉霓虹", "a": [0.04, 0.94, 1.00], "b": [1.00, 0.14, 0.78], "c": [0.55, 0.25, 1.00]},
            {"name": "黑客翡翠矩阵", "a": [0.06, 1.00, 0.52], "b": [0.05, 0.85, 0.92], "c": [0.75, 1.00, 0.85]},
            {"name": "复古蒸气波落日", "a": [1.00, 0.24, 0.68], "b": [1.00, 0.66, 0.16], "c": [0.36, 0.14, 0.92]},
            {"name": "冰蓝全息战甲", "a": [0.18, 0.68, 1.00], "b": [0.58, 0.92, 1.00], "c": [0.22, 0.30, 0.95]},
        ],
        "glsl": r"""
vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 p = (uv - 0.5) * vec2(res.x / res.y, 1.0);
  p.x += (u_mouse.x - 0.5) * 0.35;
  float horizon = 0.04 + (u_mouse.y - 0.5) * 0.16;

  float dy = p.y - horizon;
  float ay = max(abs(dy), 0.004);
  float z = 0.75 / ay;
  float gx = p.x * z * 1.25 * u_scale;
  float gz = z * 1.15 * u_scale - t * 2.4;

  // Anti-aliased analytical perspective grid lines
  vec2 gridUv = vec2(gx, gz);
  vec2 fw = clamp(vec2(z * 0.012, z * 0.018), 0.008, 0.22);
  vec2 cell = abs(fract(gridUv - 0.5) - 0.5);
  vec2 line = 1.0 - smoothstep(fw * 0.4, fw * 2.2, cell);
  float gridVal = max(line.x, line.y);

  // Depth fade into glowing horizon haze
  float fog = smoothstep(0.01, 0.22, abs(dy)) * exp(-z * 0.055);
  float isCeil = step(0.0, dy);

  // Periodic forward energy scan pulse along Z
  float pulseZ = fract(-t * 0.35) * 18.0 + 1.2;
  float pulse = exp(-pow((z - pulseZ) * 0.65, 2.0)) * fog;

  vec3 gridCol = mix(u_colA, u_colB, isCeil);
  vec3 col = gridCol * gridVal * fog * 1.35 + u_colC * pulse * 1.1;

  // Glowing horizon laser line & subtle synth sun halo
  float hGlow = exp(-abs(dy) * 32.0);
  float sunD = length(vec2(p.x * 0.85, dy - 0.12));
  float sun = smoothstep(0.24, 0.22, sunD) * step(0.0, dy) * (0.45 + 0.55 * step(0.25, fract(dy * 24.0 - t * 0.4)));
  col += mix(u_colB, u_colA, 0.4) * hGlow * 0.95;
  col += mix(u_colB, vec3(1.0, 0.88, 0.65), clamp(dy * 3.5, 0.0, 1.0)) * sun * 0.85;

  // Subtle CRT scanline sheen
  float scan = 0.90 + 0.10 * sin(uv.y * res.y * 1.5);
  return col * u_intensity * scan;
}
""",
    },
    {
        "id": "webgl_04",
        "filename": "webgl_04_丁达尔体积光尘光束_VolumetricGodRaysStudio.html",
        "title": "丁达尔体积光尘光束",
        "subtitle": "Volumetric God-Rays GLSL Studio · 实时电影级体积光束与浮游尘埃粒子",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.9, "intensity": 1.15, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "晨曦金色丁达尔", "a": [1.00, 0.80, 0.42], "b": [1.00, 0.56, 0.20], "c": [1.00, 0.96, 0.84]},
            {"name": "森林翡翠穿林光", "a": [0.76, 1.00, 0.62], "b": [0.22, 0.78, 0.56], "c": [1.00, 0.98, 0.78]},
            {"name": "深海圣光蓝青束", "a": [0.28, 0.88, 1.00], "b": [0.10, 0.46, 0.95], "c": [0.85, 0.98, 1.00]},
            {"name": "冷银月夜体积光", "a": [0.76, 0.86, 1.00], "b": [0.36, 0.48, 0.82], "c": [1.00, 1.00, 1.00]},
        ],
        "glsl": r"""
vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 asp = vec2(res.x / res.y, 1.0);
  vec2 origin = vec2(-0.18 + (u_mouse.x - 0.5) * 0.45, 1.18 + (u_mouse.y - 0.5) * 0.20);
  vec2 delta = (uv - origin) * asp;
  float ang = atan(delta.y, delta.x);
  float dist = length(delta);

  // Volumetric crepuscular shafts modulated by drifting cloud shadows
  float r1 = pow(0.5 + 0.5 * sin(ang * 17.0 * u_scale + t * 0.45), 3.0);
  float r2 = pow(0.5 + 0.5 * sin(ang * 29.0 * u_scale - t * 0.62 + 1.4), 3.6);
  float r3 = pow(0.5 + 0.5 * cos(ang * 11.0 * u_scale + t * 0.30 + 2.5), 2.4);
  float cloudOcc = 0.58 + 0.42 * fbm(vec2(ang * 4.2 + t * 0.12, dist * 1.4 - t * 0.08));
  float atten = exp(-dist * 0.82);
  float beam = (r1 * 0.52 + r2 * 0.42 + r3 * 0.32) * cloudOcc * atten;

  vec3 col = mix(u_colB, u_colA, smoothstep(0.0, 0.75, beam)) * beam * 1.45;
  col += u_colC * exp(-dist * 2.2) * 0.55;

  // 3 parallax layers of sparkling suspended dust motes
  for (int l = 0; l < 3; l++) {
    float fl = float(l) + 1.0;
    vec2 gUv = uv * asp * (8.0 + fl * 7.5) * u_scale;
    gUv += vec2(-t * (0.12 * fl), -t * (0.08 * fl));
    vec2 id = floor(gUv);
    vec2 f = fract(gUv) - 0.5;
    vec2 rnd = hash22(id + fl * 13.7);
    vec2 pos = (rnd - 0.5) * 0.62 + 0.14 * vec2(sin(t * 0.8 + rnd.x * 12.0), cos(t * 0.9 + rnd.y * 12.0));
    float d = length(f - pos);
    float rad = 0.025 + 0.045 * rnd.x;
    float tw = 0.35 + 0.65 * sin(t * (1.8 + rnd.y * 2.5) + rnd.x * 20.0);
    float mote = exp(-(d * d) / (rad * rad)) * tw * (0.35 + 0.95 * beam);
    col += u_colC * mote * (0.55 / fl);
  }

  return col * u_intensity;
}
""",
    },
    {
        "id": "webgl_05",
        "filename": "webgl_05_黑金熔岩流体波纹_MoltenGoldObsidianStudio.html",
        "title": "黑金熔岩流体波纹",
        "subtitle": "Molten Gold & Obsidian GLSL Studio · 实时3D镜面金属波纹与鎏金脉络",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.9, "intensity": 1.15, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "黑曜石鎏金脉络", "a": [1.00, 0.76, 0.24], "b": [0.72, 0.42, 0.08], "c": [1.00, 0.95, 0.74]},
            {"name": "火山赤焰熔岩", "a": [1.00, 0.34, 0.08], "b": [0.78, 0.08, 0.06], "c": [1.00, 0.84, 0.34]},
            {"name": "液态玫瑰金绸缎", "a": [1.00, 0.64, 0.58], "b": [0.56, 0.22, 0.32], "c": [1.00, 0.92, 0.88]},
            {"name": "液态铬银水银", "a": [0.72, 0.84, 0.96], "b": [0.22, 0.28, 0.38], "c": [1.00, 1.00, 1.00]},
        ],
        "glsl": r"""
float moltenHeight(vec2 p, float t) {
  vec2 q = vec2(fbm(p + t * 0.16), fbm(p + vec2(4.2, -2.7) - t * 0.14));
  float h = fbm(p * 1.15 + q * 2.4 + vec2(t * 0.10, -t * 0.08));
  return h + 0.18 * sin(p.x * 2.8 + q.y * 5.0 + t * 0.7);
}

vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 p = (uv - 0.5) * vec2(res.x / res.y, 1.0) * 2.6 * u_scale;
  vec2 e = vec2(0.015, 0.0);

  float h = moltenHeight(p, t);
  float hx = moltenHeight(p + e.xy, t);
  float hy = moltenHeight(p + e.yx, t);
  vec3 N = normalize(vec3((h - hx) * 14.0, (h - hy) * 14.0, 1.0));

  vec3 L1 = normalize(vec3(0.6 + (u_mouse.x - 0.5) * 1.4, 0.5 + (u_mouse.y - 0.5) * 1.4, 0.85));
  vec3 L2 = normalize(vec3(-0.7, -0.4, 0.6));
  vec3 V = vec3(0.0, 0.0, 1.0);
  vec3 H1 = normalize(L1 + V);
  vec3 H2 = normalize(L2 + V);

  float diff1 = max(dot(N, L1), 0.0);
  float spec1 = pow(max(dot(N, H1), 0.0), 42.0);
  float spec2 = pow(max(dot(N, H2), 0.0), 22.0);
  float fresnel = pow(1.0 - max(dot(N, V), 0.0), 3.0);

  // Glowing molten gold veins nestled along fluid fold ridges
  float vein = pow(clamp(1.0 - abs(h - 0.56) * 8.5, 0.0, 1.0), 2.5);
  vec3 obsidian = vec3(0.025, 0.024, 0.032) + u_colB * diff1 * 0.28;
  vec3 col = obsidian;
  col += u_colA * (spec1 * 1.45 + fresnel * 0.55);
  col += u_colB * spec2 * 0.65;
  col += mix(u_colA, u_colC, vein) * vein * 1.35;
  col += u_colC * pow(spec1, 2.0) * 0.95;

  return col * u_intensity;
}
""",
    },
    {
        "id": "webgl_06",
        "filename": "webgl_06_深海焦散水波光网_UnderwaterCausticsStudio.html",
        "title": "深海焦散水波光网",
        "subtitle": "Underwater Caustics GLSL Studio · 实时水下折射焦散光网与微泡光影",
        "default_aspect": "16:9",
        "defaults": {"speed": 1.0, "intensity": 1.15, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "碧海清透焦散", "a": [0.16, 0.88, 1.00], "b": [0.04, 0.36, 0.68], "c": [0.88, 0.99, 1.00]},
            {"name": "深渊幽蓝潜影", "a": [0.14, 0.56, 1.00], "b": [0.02, 0.14, 0.42], "c": [0.68, 0.90, 1.00]},
            {"name": "夕阳金海波光", "a": [1.00, 0.74, 0.32], "b": [0.14, 0.48, 0.64], "c": [1.00, 0.96, 0.82]},
            {"name": "纯黑滤色焦散网", "a": [0.22, 0.92, 1.00], "b": [0.00, 0.00, 0.00], "c": [1.00, 1.00, 1.00]},
        ],
        "glsl": r"""
float causticWeb(vec2 p, float t) {
  vec2 wx = p + 0.55 * vec2(sin(p.y * 1.7 + t * 0.85), cos(p.x * 1.6 - t * 0.75));
  wx += 0.35 * vec2(cos(p.x * 1.3 - p.y * 1.1 - t * 0.65), sin(p.x * 1.1 + p.y * 1.5 + t * 0.80));
  float v1 = sin(wx.x * 2.4 + wx.y * 1.2 + t * 0.90);
  float v2 = sin(wx.x * 1.3 - wx.y * 2.5 - t * 0.85);
  float v3 = sin(wx.x * 1.8 + wx.y * 2.1 - t * 1.35);
  float c1 = 1.0 / (1.0 + pow(abs(v1 + v2) * 4.2, 2.2));
  float c2 = 1.0 / (1.0 + pow(abs(v2 + v3) * 4.4, 2.2));
  return pow(clamp(c1 * 0.68 + c2 * 0.56, 0.0, 1.0), 1.45);
}

vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 p = (uv - 0.5) * vec2(res.x / res.y, 1.0) * 3.6 * u_scale;
  p += (u_mouse - 0.5) * 0.6;

  // Two-scale chromatic RGB refraction dispersion across the water surface
  float cr = causticWeb(p + vec2(0.04, 0.02), t) * 0.78 + causticWeb(p * 1.65, -t * 0.7) * 0.38;
  float cg = causticWeb(p, t) * 0.88 + causticWeb(p * 1.65, -t * 0.7) * 0.44;
  float cb = causticWeb(p - vec2(0.04, 0.02), t) * 0.96 + causticWeb(p * 1.65, -t * 0.7) * 0.52;
  vec3 caus = vec3(cr, cg, cb);

  float depth = mix(0.42, 1.08, clamp(uv.y, 0.0, 1.0));
  vec3 bg = u_colB * (0.18 + 0.42 * uv.y);
  vec3 col = bg + (u_colA * caus * 1.05 + u_colC * pow(caus, vec3(2.2)) * 0.65) * depth;

  // Delicate rising underwater micro-bubbles
  vec2 bUv = uv * vec2(res.x / res.y, 1.0) * 9.0;
  bUv.y -= t * 0.85;
  vec2 bid = floor(bUv);
  vec2 bf = fract(bUv) - 0.5;
  vec2 br = hash22(bid);
  vec2 bpos = (br - 0.5) * 0.55 + vec2(sin(t * 2.0 + br.y * 10.0) * 0.08, 0.0);
  float bd = length(bf - bpos);
  float brad = 0.035 + 0.045 * br.x;
  float ring = smoothstep(brad + 0.015, brad, bd) - smoothstep(brad - 0.01, brad - 0.025, bd);
  col += u_colC * clamp(ring, 0.0, 1.0) * step(0.65, br.y) * 0.55;

  return col * u_intensity;
}
""",
    },
]
