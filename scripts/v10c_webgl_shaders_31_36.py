#!/usr/bin/env python3
"""GLSL Real-Time Transition & Luma-Matte Shaders 31..36."""

from __future__ import annotations

TRANSITIONS_31_36: list[dict] = [
    {
        "id": "webgl_31",
        "filename": "webgl_31_棱镜色散缩放转场机_PrismZoomTransitionStudio.html",
        "title": "棱镜色散缩放转场机",
        "subtitle": "Prism Chromatic Zoom Transition · 光学棱镜极速缩放、径向色散与折射遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 1.05, "softness": 0.12, "intensity": 1.25, "scale": 1.0},
        "presets": [
            {"name": "全光谱钻石色散", "a": [0.24, 0.88, 1.00], "b": [1.00, 0.34, 0.78], "c": [1.00, 0.96, 0.76]},
            {"name": "冰晶电光青蓝", "a": [0.16, 0.94, 1.00], "b": [0.36, 0.42, 1.00], "c": [0.92, 0.98, 1.00]},
            {"name": "流金奢华折射", "a": [1.00, 0.78, 0.28], "b": [1.00, 0.42, 0.18], "c": [1.00, 0.96, 0.84]},
            {"name": "霓虹紫红冲击", "a": [0.84, 0.24, 1.00], "b": [1.00, 0.22, 0.48], "c": [1.00, 0.90, 0.98]},
        ],
        "glsl": r"""
vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  vec2 asp = vec2(res.x / res.y, 1.0);
  vec2 center = mix(vec2(0.5), u_mouse, 0.45);
  vec2 d = uv - center;
  float r = length(d * asp);
  float peak = sin(p * PI);

  // Faceted crystal angle distortion
  float facets = max(4.0, floor(6.0 * u_scale));
  float ang = atan(d.y, d.x);
  float snapAng = floor(ang / (TAU / facets) + 0.5) * (TAU / facets);
  vec2 facetDir = vec2(cos(snapAng), sin(snapAng));

  // Crash-zoom UV for A (zooming in) and B (settling from zoom out)
  float zoomA = mix(1.0, 0.42, p);
  float zoomB = mix(1.75, 1.0, p);
  vec2 uvA = center + d * zoomA + facetDir * 0.045 * peak * u_intensity;
  vec2 uvB = center + d * zoomB - facetDir * 0.045 * peak * u_intensity;

  // Radial RGB chromatic dispersion
  float disp = (0.015 + r * 0.065) * peak * u_intensity;
  vec2 radDir = normalize(d + vec2(0.0001));
  vec3 cA = vec3(
    sampleSceneA(uvA + radDir * disp).r,
    sampleSceneA(uvA).g,
    sampleSceneA(uvA - radDir * disp).b
  );
  vec3 cB = vec3(
    sampleSceneB(uvB - radDir * disp).r,
    sampleSceneB(uvB).g,
    sampleSceneB(uvB + radDir * disp).b
  );

  // Prismatic radial expanding mask
  float prismShape = r * (0.85 + 0.15 * cos((ang - snapAng) * facets));
  float thr = mix(-0.12, length(asp) * 0.85, p);
  float soft = max(0.04, u_softness * 1.05);
  float mask = smoothstep(thr + soft, thr - soft, prismShape);

  vec3 col = mix(cA, cB, mask);
  float facetEdge = exp(-abs(ang - snapAng) * 18.0) * peak * u_intensity;
  float ringEdge = exp(-abs(prismShape - thr) * 14.0) * peak * u_intensity;
  col += (u_colA * facetEdge * 0.55 + mix(u_colB, u_colC, 0.5) * ringEdge * 0.95);
  return vec4(col, mask);
}
""",
    },
    {
        "id": "webgl_32",
        "filename": "webgl_32_烈焰燃烧灰烬转场机_FlameBurnTransitionStudio.html",
        "title": "烈焰燃烧灰烬转场机",
        "subtitle": "Flame Burn & Ash Transition · 炽烈火线烧穿、焦黑炭边与星火灰烬遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.95, "softness": 0.08, "intensity": 1.25, "scale": 1.0},
        "presets": [
            {"name": "赤焰熔岩烈火", "a": [1.00, 0.36, 0.06], "b": [1.00, 0.84, 0.22], "c": [1.00, 0.98, 0.86]},
            {"name": "幽冥青焰鬼火", "a": [0.06, 0.78, 1.00], "b": [0.22, 1.00, 0.72], "c": [0.90, 1.00, 0.98]},
            {"name": "紫莲魔焰灼烧", "a": [0.76, 0.16, 1.00], "b": [1.00, 0.30, 0.62], "c": [1.00, 0.90, 0.98]},
            {"name": "翡翠炼狱星火", "a": [0.12, 0.88, 0.36], "b": [0.84, 1.00, 0.24], "c": [0.96, 1.00, 0.86]},
        ],
        "glsl": r"""
vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  vec2 asp = vec2(res.x / res.y, 1.0);
  vec2 q = uv * asp * 3.4 * u_scale;
  float n1 = fbm(q + vec2(0.0, -t * 0.55));
  float n2 = fbm(q * 2.1 + vec2(n1 * 1.4, -t * 0.95));
  // Bottom-up + organic burn front
  float burnMap = clamp(uv.y * 0.56 + (n1 * 0.32 + n2 * 0.24) - 0.08, 0.0, 1.0);

  float soft = max(0.015, u_softness * 0.55);
  float front = mix(-0.18, 1.18, p);
  float dist = burnMap - front;
  float mask = smoothstep(soft, -soft, dist);

  // Heat-haze shimmer right above the burning edge
  float heatBand = exp(-abs(dist) * 14.0) * sin(p * PI);
  vec2 haze = vec2(sin(uv.y * 45.0 - t * 14.0), cos(uv.x * 38.0 + t * 10.0)) * 0.014 * heatBand * u_intensity;

  vec3 cA = sampleSceneA(uv + haze);
  vec3 cB = sampleSceneB(uv);

  // Charred dark rim just ahead of the flame
  float charRim = smoothstep(0.14, 0.01, dist) * smoothstep(-0.02, 0.04, dist) * sin(p * PI);
  cA *= (1.0 - charRim * 0.85);
  vec3 col = mix(cA, cB, mask);

  // Incandescent orange/white flame front
  float flameCore = exp(-abs(dist - 0.012) * 34.0) * sin(p * PI) * u_intensity;
  float flameOuter = exp(-abs(dist - 0.028) * 15.0) * (0.55 + 0.75 * n2) * sin(p * PI) * u_intensity;
  col += u_colA * flameOuter * 1.15 + u_colB * flameCore * 1.1 + u_colC * pow(flameCore, 2.0) * 0.9;

  // Rising glowing ash embers near flame front
  vec2 eg = floor(uv * asp * 36.0 * u_scale + vec2(0.0, -t * 5.0));
  vec2 ef = fract(uv * asp * 36.0 * u_scale + vec2(0.0, -t * 5.0)) - 0.5;
  float er = hash21(eg);
  if (er > 0.92) {
    float spark = exp(-dot(ef, ef) * 28.0) * exp(-abs(dist) * 6.0) * sin(p * PI);
    col += u_colC * spark * 1.4 * u_intensity;
  }
  return vec4(col, mask);
}
""",
    },
    {
        "id": "webgl_33",
        "filename": "webgl_33_极光丝带划屏转场机_AuroraWipeTransitionStudio.html",
        "title": "极光丝带划屏转场机",
        "subtitle": "Aurora Silk Ribbon Wipe Transition · 流光极光丝带斜划与丝滑波浪遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.95, "softness": 0.14, "intensity": 1.20, "scale": 1.0},
        "presets": [
            {"name": "北极翡翠霓光", "a": [0.10, 0.96, 0.64], "b": [0.16, 0.68, 1.00], "c": [0.80, 0.98, 1.00]},
            {"name": "冰岛紫罗兰流光", "a": [0.74, 0.28, 1.00], "b": [1.00, 0.30, 0.72], "c": [0.96, 0.90, 1.00]},
            {"name": "朝霞流金丝绸", "a": [1.00, 0.72, 0.24], "b": [1.00, 0.38, 0.52], "c": [1.00, 0.96, 0.86]},
            {"name": "极地冰蓝星纱", "a": [0.22, 0.88, 1.00], "b": [0.34, 0.44, 1.00], "c": [0.92, 0.98, 1.00]},
        ],
        "glsl": r"""
vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  float peak = sin(p * PI);
  float diag = uv.x * 0.82 + uv.y * 0.32;
  float wave = sin(uv.y * 6.5 * u_scale + t * 1.6) * 0.08
             + cos(uv.y * 12.0 * u_scale - t * 2.1) * 0.03
             + (fbm(vec2(uv.y * 3.5 * u_scale, t * 0.35)) - 0.5) * 0.12;
  float front = mix(-0.26, 1.38, p);
  float dist = diag + wave - front;

  float soft = max(0.03, u_softness * 0.95);
  float mask = smoothstep(soft, -soft, dist);

  vec2 silkWarp = vec2(wave * 0.12, sin(dist * 14.0) * 0.02) * exp(-abs(dist) * 8.0) * peak * u_intensity;
  vec3 cA = sampleSceneA(uv + silkWarp);
  vec3 cB = sampleSceneB(uv - silkWarp * 0.6);
  vec3 col = mix(cA, cB, mask);

  // Layered flowing aurora ribbons riding across the wipe boundary
  vec3 rib = vec3(0.0);
  for (int i = 0; i < 3; i++) {
    float fi = float(i);
    float off = (fi - 1.0) * 0.075;
    float rw = sin(uv.y * (5.5 + fi * 2.4) * u_scale + t * (1.8 + fi * 0.4) + fi * 2.1) * 0.04;
    float dR = abs(dist + off + rw);
    float glow = exp(-dR * (16.0 - fi * 3.0)) * (0.65 + 0.35 * sin(uv.y * 10.0 + t * 2.5 + fi));
    vec3 rc = (i == 0) ? u_colA : ((i == 1) ? u_colB : u_colC);
    rib += rc * glow;
  }
  col += rib * 0.72 * peak * u_intensity;
  return vec4(col, mask);
}
""",
    },
    {
        "id": "webgl_34",
        "filename": "webgl_34_像素瀑布排序转场机_PixelSortTransitionStudio.html",
        "title": "像素瀑布排序转场机",
        "subtitle": "Pixel Sort Waterfall Transition · 赛博纵向像素拉伸瀑布与条带遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 1.0, "softness": 0.05, "intensity": 1.20, "scale": 1.0},
        "presets": [
            {"name": "电子霓虹青蓝", "a": [0.16, 0.92, 1.00], "b": [0.66, 0.28, 1.00], "c": [0.92, 0.98, 1.00]},
            {"name": "酸性荧光绿金", "a": [0.58, 1.00, 0.22], "b": [0.12, 0.86, 0.88], "c": [0.96, 1.00, 0.86]},
            {"name": "赤橙故障瀑布", "a": [1.00, 0.44, 0.16], "b": [1.00, 0.18, 0.48], "c": [1.00, 0.94, 0.84]},
            {"name": "极简黑白数据流", "a": [0.92, 0.94, 0.98], "b": [0.52, 0.62, 0.76], "c": [1.00, 1.00, 1.00]},
        ],
        "glsl": r"""
vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  float cols = floor(38.0 * u_scale);
  float colId = floor(uv.x * cols);
  float rCol = hash21(vec2(colId, 11.7));
  float rVel = 0.65 + 0.75 * hash21(vec2(colId, 27.3));

  // Staggered vertical waterfall drop per column
  float dropP = clamp((p * 1.48 - rCol * 0.42) * rVel, 0.0, 1.15);
  float frontY = 1.08 - dropP * 1.25;
  float dist = uv.y - frontY;
  float soft = max(0.012, u_softness * 0.35);
  float mask = smoothstep(-soft, soft, dist);

  // Pixel-sorted vertical smearing trail right along the falling front
  float trailLen = 0.26 * sin(p * PI) * u_intensity;
  float inTrail = smoothstep(0.0, 0.05, dist) * smoothstep(trailLen + 0.02, 0.0, dist);
  vec2 sortUvA = vec2((colId + 0.5) / cols, clamp(mix(uv.y, frontY, inTrail * 0.85), 0.0, 1.0));
  vec2 sortUvB = vec2((colId + 0.5) / cols, clamp(uv.y + inTrail * 0.16, 0.0, 1.0));

  vec3 cA = mix(sampleSceneA(uv), sampleSceneA(sortUvA), inTrail * 0.85);
  vec3 cB = mix(sampleSceneB(uv), sampleSceneB(sortUvB), inTrail * 0.65);
  vec3 col = mix(cA, cB, mask);

  // Luminous leading pixel-drip head & subtle column highlight
  float head = exp(-abs(dist) * 42.0) * sin(p * PI) * u_intensity;
  col += mix(u_colA, u_colB, rCol) * inTrail * 0.38 * u_intensity;
  col += u_colC * head * 0.95;
  return vec4(col, mask);
}
""",
    },
    {
        "id": "webgl_35",
        "filename": "webgl_35_电影快门光圈开合转场机_CinemaIrisTransitionStudio.html",
        "title": "电影快门光圈开合转场机",
        "subtitle": "Cinema Mechanical Iris Transition · 多叶片镜头光圈机械开合与锐利遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.95, "softness": 0.03, "intensity": 1.10, "scale": 1.0},
        "presets": [
            {"name": "徕卡黑钛金属", "a": [0.76, 0.82, 0.90], "b": [0.22, 0.26, 0.34], "c": [0.98, 0.99, 1.00]},
            {"name": "阿莱琥珀镀膜", "a": [1.00, 0.72, 0.28], "b": [0.58, 0.34, 0.12], "c": [1.00, 0.94, 0.80]},
            {"name": "蔡司冰蓝反光", "a": [0.26, 0.82, 1.00], "b": [0.16, 0.38, 0.78], "c": [0.90, 0.98, 1.00]},
            {"name": "赤红快门警戒", "a": [1.00, 0.28, 0.36], "b": [0.48, 0.10, 0.16], "c": [1.00, 0.88, 0.90]},
        ],
        "glsl": r"""
vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  vec2 asp = vec2(res.x / res.y, 1.0);
  vec2 center = mix(vec2(0.5), u_mouse, 0.45);
  vec2 d = (uv - center) * asp;
  float r = length(d);
  float ang = atan(d.y, d.x);

  // Number of mechanical aperture blades (6..10 controlled by u_scale)
  float blades = clamp(floor(5.0 + u_scale * 3.0 + 0.5), 5.0, 12.0);
  float maxR = length(asp) * 0.82;

  // Iris closes A -> 0 (0..0.5) then opens 0 -> B (0.5..1.0)
  float openPhase = abs(p * 2.0 - 1.0);
  float easedOpen = openPhase * openPhase * (3.0 - 2.0 * openPhase);
  float irisR = easedOpen * maxR;

  // Polygonal mechanical blade aperture shape with subtle rotation during actuation
  float rotAng = ang + (1.0 - easedOpen) * 0.65;
  float sector = TAU / blades;
  float localA = mod(rotAng + PI, sector) - sector * 0.5;
  float polyR = r * cos(localA);

  float soft = max(0.008, u_softness * 0.22);
  float apertureOpen = smoothstep(irisR + soft, irisR - soft, polyR);

  // Luma Matte: smooth expanding polygonal wipe (0 at p=0 -> 1 at p=1) for direct NLE compositing
  float wipeR = mix(-0.04, maxR + 0.04, p);
  float lumaMask = smoothstep(wipeR + soft * 1.5, wipeR - soft * 1.5, polyR);

  vec3 sceneCol = (p < 0.5) ? sampleSceneA(uv) : sampleSceneB(uv);

  // Brushed metallic blade shading with bevel seams between overlapping blades
  float bladeId = floor((rotAng + PI) / sector);
  float shade = 0.07 + 0.05 * sin(bladeId * 1.7 + r * 6.0);
  float brushed = 0.90 + 0.10 * vnoise(vec2(rotAng * 12.0, r * 45.0));
  float seam = smoothstep(0.025, 0.0, abs(localA - sector * 0.48)) * 0.65;
  vec3 bladeCol = mix(u_colB * 0.35, u_colA * 0.28, shade * 4.0) * brushed + u_colA * seam * 0.35 * u_intensity;

  // Specular metallic highlight right along aperture lip
  float lip = exp(-abs(polyR - irisR) * 55.0) * sin(p * PI) * u_intensity;
  vec3 col = mix(bladeCol, sceneCol, apertureOpen) + u_colC * lip * 0.85;
  return vec4(col, lumaMask);
}
""",
    },
    {
        "id": "webgl_36",
        "filename": "webgl_36_黑金菱形奢华揭幕转场机_LuxuryDiamondTransitionStudio.html",
        "title": "黑金菱形奢华揭幕转场机",
        "subtitle": "Luxury Black-Gold Diamond Transition · 奢华黑金菱格雕花揭幕与鎏金切面遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.90, "softness": 0.05, "intensity": 1.20, "scale": 1.0},
        "presets": [
            {"name": "尊爵黑金盛典", "a": [1.00, 0.78, 0.28], "b": [0.76, 0.48, 0.10], "c": [1.00, 0.96, 0.82]},
            {"name": "玫瑰香槟高定", "a": [1.00, 0.64, 0.72], "b": [0.96, 0.72, 0.34], "c": [1.00, 0.94, 0.95]},
            {"name": "翡翠鎏金珠宝", "a": [0.16, 0.86, 0.58], "b": [0.96, 0.78, 0.28], "c": [0.92, 1.00, 0.94]},
            {"name": "铂金星钻极夜", "a": [0.84, 0.90, 1.00], "b": [0.46, 0.56, 0.74], "c": [1.00, 1.00, 1.00]},
        ],
        "glsl": r"""
vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  vec2 asp = vec2(res.x / res.y, 1.0);
  float tiles = 5.5 * u_scale;
  vec2 gp = (uv - 0.5) * asp * tiles;
  vec2 id = floor(gp);
  vec2 f = fract(gp) - 0.5;

  // Manhattan diamond distance inside each lattice cell
  float dia = abs(f.x) + abs(f.y);

  // Elegant center-out + diagonal golden sweep choreography
  vec2 cUv = (id + 0.5) / (tiles * asp) + 0.5;
  float sweep = (cUv.x * 0.55 + (1.0 - cUv.y) * 0.30) + length(cUv - 0.5) * 0.25;
  float localP = clamp((p * 1.55 - sweep * 0.55) / 0.52, 0.0, 1.0);
  float eased = localP * localP * (3.0 - 2.0 * localP);

  float soft = max(0.015, u_softness * 0.45);
  float mask = smoothstep(eased + soft, eased - soft, dia);

  // Subtle luxury refraction shift inside opening diamond facets
  float actv = sin(eased * PI);
  vec2 shift = f * 0.03 * actv * u_intensity;
  vec3 cA = sampleSceneA(uv + shift);
  vec3 cB = sampleSceneB(uv - shift);
  vec3 col = mix(cA, cB, mask);

  // Double-line gilded diamond bevel rim + travelling foil sheen
  float rimOuter = exp(-abs(dia - eased) * 28.0) * actv;
  float rimInner = exp(-abs(dia - eased + 0.08) * 36.0) * actv * 0.65;
  float sheen = pow(max(0.0, sin((uv.x + uv.y) * 6.0 - t * 2.4)), 6.0);
  vec3 gold = mix(u_colB, u_colA, 0.65) + u_colC * sheen * 0.75;

  // Brief obsidian luxury curtain flash between bevel lines
  float obsidian = smoothstep(0.09, 0.02, abs(dia - eased)) * actv;
  col = mix(col, vec3(0.03, 0.025, 0.02), obsidian * 0.58);
  col += gold * (rimOuter * 1.25 + rimInner * 0.75) * u_intensity;
  return vec4(col, mask);
}
""",
    },
]
