#!/usr/bin/env python3
"""GLSL Real-Time Transition & Luma-Matte Shaders 25..30."""

from __future__ import annotations

TRANSITIONS_25_30: list[dict] = [
    {
        "id": "webgl_25",
        "filename": "webgl_25_水墨笔触溶解转场机_InkDissolveTransitionStudio.html",
        "title": "水墨笔触溶解转场机",
        "subtitle": "Ink Brush Dissolve Transition · 东方水墨宣纸晕染溶解与黑白 Luma Matte 遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 1.0, "softness": 0.10, "intensity": 1.15, "scale": 1.0},
        "presets": [
            {"name": "徽墨金边晕染", "a": [0.10, 0.11, 0.14], "b": [0.92, 0.72, 0.28], "c": [0.98, 0.94, 0.84]},
            {"name": "青绿丹青泼墨", "a": [0.06, 0.34, 0.32], "b": [0.16, 0.82, 0.68], "c": [0.88, 0.98, 0.94]},
            {"name": "朱砂红墨洇散", "a": [0.42, 0.06, 0.08], "b": [0.96, 0.28, 0.22], "c": [1.00, 0.86, 0.78]},
            {"name": "极夜玄墨银辉", "a": [0.05, 0.06, 0.09], "b": [0.64, 0.78, 0.96], "c": [0.95, 0.97, 1.00]},
        ],
        "glsl": r"""
vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  vec2 asp = vec2(res.x / res.y, 1.0);
  vec2 q = uv * asp * 3.2 * u_scale;
  // Warped organic ink-bleed fbm field + brush sweep directional bias
  vec2 warp = vec2(fbm(q + vec2(1.4, 3.2)), fbm(q + vec2(6.1, -2.5)));
  float inkNoise = fbm(q * 1.35 + warp * 1.85);
  float brushStreak = fbm(vec2(uv.x * 2.2 * u_scale, uv.y * 10.5 * u_scale + warp.x * 2.2));
  float field = mix(inkNoise, brushStreak, 0.32) * 0.72 + (uv.x * 0.22 + uv.y * 0.06);
  // Subtle micro-splatter droplets
  float speck = smoothstep(0.76, 0.96, vnoise(q * 5.8 + warp * 2.0)) * 0.14;
  field = clamp(field - speck, 0.0, 1.0);

  float soft = max(0.015, u_softness * 0.65);
  float thr = mix(-soft - 0.06, 1.0 + soft + 0.06, p);
  float mask = 1.0 - smoothstep(thr - soft, thr + soft, field);

  // Wet ink bleed distortion near boundary
  float rim = mask * (1.0 - mask) * 4.0;
  vec2 dUv = (warp - 0.5) * 0.032 * rim * u_intensity;
  vec3 cA = sampleSceneA(uv + dUv);
  vec3 cB = sampleSceneB(uv - dUv * 0.6);

  // Dark wet-ink halo & subtle gold paper-bleed rim
  vec3 col = mix(cA, cB, mask);
  float darkRim = smoothstep(0.05, 0.85, rim);
  col = mix(col, u_colA * 0.45, darkRim * 0.68 * clamp(u_intensity, 0.3, 1.4));
  float goldEdge = pow(rim, 2.2) * (0.45 + 0.55 * vnoise(q * 4.0 + t * 0.3));
  col += u_colB * goldEdge * 0.75 * u_intensity;
  return vec4(col, mask);
}
""",
    },
    {
        "id": "webgl_26",
        "filename": "webgl_26_赛博故障RGB撕裂转场机_CyberGlitchTransitionStudio.html",
        "title": "赛博故障RGB撕裂转场机",
        "subtitle": "Cyber Glitch RGB Tear Transition · 故障切片撕裂、色差偏移与数字方格遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 1.1, "softness": 0.06, "intensity": 1.20, "scale": 1.0},
        "presets": [
            {"name": "赛博电青洋红", "a": [0.08, 0.96, 1.00], "b": [1.00, 0.14, 0.62], "c": [0.92, 0.98, 1.00]},
            {"name": "黑客矩阵荧光绿", "a": [0.16, 1.00, 0.44], "b": [0.08, 0.78, 0.96], "c": [0.85, 1.00, 0.90]},
            {"name": "高能警戒赤橙", "a": [1.00, 0.24, 0.24], "b": [1.00, 0.76, 0.12], "c": [1.00, 0.94, 0.84]},
            {"name": "深紫电浆故障", "a": [0.68, 0.24, 1.00], "b": [0.18, 0.88, 1.00], "c": [0.95, 0.88, 1.00]},
        ],
        "glsl": r"""
vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  float peak = sin(p * PI);
  float qT = floor(t * 28.0);
  float rows = 14.0 * u_scale;
  float bandId = floor(uv.y * rows);
  float rndRow = hash21(vec2(bandId, qT * 0.13 + floor(p * 12.0)));
  float blockId = hash21(floor(uv * vec2(12.0, 22.0) * u_scale) + vec2(3.7, 9.1));

  // Staggered glitch tear offset peaking at midpoint
  float tear = (rndRow - 0.5) * 0.28 * peak * u_intensity;
  float microTear = (hash21(vec2(floor(uv.y * 90.0), qT)) - 0.5) * 0.05 * peak * u_intensity;
  vec2 gUv = vec2(fract(uv.x + tear + microTear), uv.y);

  // Digital block threshold mask for clean Luma Matte
  float field = mix(blockId, hash21(vec2(bandId, 5.3)), 0.48) * 0.78 + uv.x * 0.22;
  float soft = max(0.01, u_softness * 0.35);
  float thr = mix(-soft, 1.0 + soft, p);
  float mask = smoothstep(thr + soft, thr - soft, field);

  // RGB chromatic split sampling
  float split = 0.028 * peak * u_intensity;
  vec3 cA = vec3(
    sampleSceneA(gUv + vec2(split, 0.0)).r,
    sampleSceneA(gUv).g,
    sampleSceneA(gUv - vec2(split, 0.0)).b
  );
  vec3 cB = vec3(
    sampleSceneB(gUv - vec2(split, 0.0)).r,
    sampleSceneB(gUv).g,
    sampleSceneB(gUv + vec2(split, 0.0)).b
  );
  vec3 col = mix(cA, cB, mask);

  // High-voltage glitch neon bars & scanline flicker
  float barFlash = step(0.84, rndRow) * peak * u_intensity;
  col += mix(u_colA, u_colB, step(0.5, blockId)) * barFlash * 0.78;
  float scan = 0.90 + 0.10 * sin(uv.y * res.y * 1.4);
  col *= mix(1.0, scan, peak * 0.65);
  return vec4(col, mask);
}
""",
    },
    {
        "id": "webgl_27",
        "filename": "webgl_27_电影光斑炫光扫屏转场机_LightLeakTransitionStudio.html",
        "title": "电影光斑炫光扫屏转场机",
        "subtitle": "Anamorphic Light Leak Transition · 变形宽银幕光斑扫屏与柔焦亮度遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.95, "softness": 0.20, "intensity": 1.25, "scale": 1.0},
        "presets": [
            {"name": "柯达暖金漏光", "a": [1.00, 0.62, 0.18], "b": [1.00, 0.26, 0.16], "c": [1.00, 0.94, 0.76]},
            {"name": "科幻变形蓝炫光", "a": [0.16, 0.74, 1.00], "b": [0.48, 0.34, 1.00], "c": [0.90, 0.97, 1.00]},
            {"name": "落日玫瑰虹彩", "a": [1.00, 0.34, 0.58], "b": [1.00, 0.74, 0.32], "c": [1.00, 0.90, 0.94]},
            {"name": "翡翠棱镜光晕", "a": [0.16, 0.94, 0.66], "b": [0.18, 0.64, 1.00], "c": [0.88, 1.00, 0.94]},
        ],
        "glsl": r"""
vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  float peak = sin(p * PI);
  float sweepX = mix(-0.35, 1.35, p);
  float distX = uv.x - sweepX;

  // Soft diagonal optical wipe mask
  float wave = (fbm(vec2(uv.y * 3.0 * u_scale, t * 0.35)) - 0.5) * 0.16;
  float soft = max(0.06, u_softness * 1.15);
  float mask = smoothstep(soft, -soft, distX + (uv.y - 0.5) * 0.25 + wave);

  // Subtle exposure bloom & gentle zoom breath during flare peak
  vec2 zUv = (uv - 0.5) * (1.0 - 0.06 * peak * u_intensity) + 0.5;
  vec3 cA = sampleSceneA(zUv);
  vec3 cB = sampleSceneB(zUv);
  vec3 col = mix(cA, cB, mask);

  // Anamorphic horizontal streak + organic film burn bokeh clouds
  float coreStreak = exp(-abs(distX) * (5.2 / max(0.4, u_scale)));
  float horizBeam = exp(-abs(uv.y - (0.5 + 0.12 * sin(p * 4.0))) * 7.5) * exp(-abs(distX) * 2.4);
  float cloud = fbm(uv * vec2(2.6, 3.8) * u_scale + vec2(-p * 2.2, t * 0.2));
  float leak = (coreStreak * (0.65 + 0.75 * cloud) + horizBeam * 1.25) * peak * u_intensity;

  // Soft lens bokeh discs riding the flare wave
  float b1 = exp(-length((uv - vec2(sweepX + 0.08, 0.36)) * vec2(res.x / res.y, 1.0)) * 5.2);
  float b2 = exp(-length((uv - vec2(sweepX - 0.09, 0.68)) * vec2(res.x / res.y, 1.0)) * 6.5);
  vec3 flareCol = u_colA * leak * 0.85 + u_colB * (cloud * coreStreak * peak) * 0.75 + u_colC * (horizBeam * 0.9 + (b1 + b2) * 0.55) * peak * u_intensity;
  col = 1.0 - (1.0 - col) * (1.0 - clamp(flareCol, 0.0, 0.96));
  return vec4(col, mask);
}
""",
    },
    {
        "id": "webgl_28",
        "filename": "webgl_28_水波涟漪折射转场机_WaterRippleTransitionStudio.html",
        "title": "水波涟漪折射转场机",
        "subtitle": "Water Ripple Refraction Transition · 液态同心涟漪折射与扩散波纹遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.95, "softness": 0.10, "intensity": 1.15, "scale": 1.0},
        "presets": [
            {"name": "深海琉璃冰青", "a": [0.16, 0.88, 1.00], "b": [0.18, 0.44, 0.98], "c": [0.90, 0.98, 1.00]},
            {"name": "翡翠碧波涟漪", "a": [0.14, 0.94, 0.68], "b": [0.06, 0.58, 0.64], "c": [0.88, 1.00, 0.95]},
            {"name": "流金液态水银", "a": [1.00, 0.78, 0.32], "b": [0.76, 0.44, 0.14], "c": [1.00, 0.96, 0.82]},
            {"name": "幻紫霓虹水幕", "a": [0.76, 0.38, 1.00], "b": [0.22, 0.84, 1.00], "c": [0.96, 0.90, 1.00]},
        ],
        "glsl": r"""
vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  vec2 asp = vec2(res.x / res.y, 1.0);
  vec2 center = mix(vec2(0.5), u_mouse, 0.65);
  vec2 d = (uv - center) * asp;
  float dist = length(d);
  float maxR = length(asp) * 0.85;
  float front = mix(-0.18, maxR + 0.18, p);
  float delta = dist - front;

  // Multi-ring liquid wave packet centered around expanding transition front
  float env = exp(-delta * delta * (26.0 / max(0.35, u_scale)));
  float freq = 34.0 * u_scale;
  float wave = sin(delta * freq - t * 6.0) * env;
  float crest = cos(delta * freq - t * 6.0) * env;

  // Refractive radial UV offset
  vec2 dir = dist > 0.0001 ? (d / dist) : vec2(0.0);
  vec2 disp = dir * wave * 0.055 * u_intensity * sin(p * PI);
  float ca = 0.014 * abs(crest) * u_intensity * sin(p * PI);

  float soft = max(0.02, u_softness * 0.75);
  float mask = smoothstep(soft, -soft, delta - wave * 0.045);

  vec3 cA = vec3(
    sampleSceneA(uv + disp + dir * ca).r,
    sampleSceneA(uv + disp).g,
    sampleSceneA(uv + disp - dir * ca).b
  );
  vec3 cB = vec3(
    sampleSceneB(uv - disp * 0.75 + dir * ca).r,
    sampleSceneB(uv - disp * 0.75).g,
    sampleSceneB(uv - disp * 0.75 - dir * ca).b
  );
  vec3 col = mix(cA, cB, mask);

  // Specular caustic shimmer along wave ridges
  float spec = pow(max(0.0, crest), 3.0) * sin(p * PI) * u_intensity;
  col += mix(u_colA, u_colC, 0.55) * spec * 0.85;
  col += u_colB * env * 0.18 * sin(p * PI);
  return vec4(col, mask);
}
""",
    },
    {
        "id": "webgl_29",
        "filename": "webgl_29_六边形蜂窝翻转转场机_HexGridTransitionStudio.html",
        "title": "六边形蜂窝翻转转场机",
        "subtitle": "Hexagonal Grid Flip Transition · 精密六边形蜂窝波浪翻转与几何遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.95, "softness": 0.06, "intensity": 1.15, "scale": 1.0},
        "presets": [
            {"name": "科技全息冰蓝", "a": [0.22, 0.84, 1.00], "b": [0.38, 0.44, 1.00], "c": [0.90, 0.98, 1.00]},
            {"name": "黑金蜂巢装甲", "a": [1.00, 0.76, 0.24], "b": [0.85, 0.46, 0.08], "c": [1.00, 0.95, 0.78]},
            {"name": "赛博霓虹紫青", "a": [0.84, 0.30, 1.00], "b": [0.16, 0.92, 0.96], "c": [0.98, 0.90, 1.00]},
            {"name": "翡翠晶格矩阵", "a": [0.18, 0.94, 0.62], "b": [0.08, 0.66, 0.84], "c": [0.88, 1.00, 0.94]},
        ],
        "glsl": r"""
vec4 hexCoords(vec2 p) {
  vec2 r = vec2(1.0, 1.7320508);
  vec2 h = r * 0.5;
  vec2 a = mod(p, r) - h;
  vec2 b = mod(p - h, r) - h;
  vec2 gv = dot(a, a) < dot(b, b) ? a : b;
  vec2 id = p - gv;
  return vec4(gv, id);
}

float hexDist(vec2 p) {
  p = abs(p);
  return max(dot(p, normalize(vec2(1.0, 1.7320508))), p.x);
}

vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  vec2 asp = vec2(res.x / res.y, 1.0);
  float density = 6.5 * u_scale;
  vec2 gp = (uv - 0.5) * asp * density;
  vec4 hc = hexCoords(gp);
  vec2 gv = hc.xy;
  vec2 id = hc.zw;

  // Per-cell staggered diagonal wave + organic jitter
  vec2 cellUv = id / (density * asp) + 0.5;
  float jitter = hash21(id + vec2(4.1, 7.3));
  float delay = clamp((cellUv.x * 0.55 + cellUv.y * 0.25) + jitter * 0.22 - 0.06, 0.0, 0.85);
  float cellP = clamp((p * 1.45 - delay * 0.62) / 0.55, 0.0, 1.0);
  float smoothCell = cellP * cellP * (3.0 - 2.0 * cellP);

  // Simulate horizontal 3D tile flip squeeze around cellP = 0.5
  float flipScale = abs(cos(smoothCell * PI));
  float hd = hexDist(vec2(gv.x / max(0.06, flipScale), gv.y));
  float insideHex = smoothstep(0.50, 0.45, hd);

  float soft = max(0.015, u_softness * 0.45);
  float mask = smoothstep(0.5 - soft, 0.5 + soft, smoothCell);

  // Sample slightly shifted UV inside flipping tile
  vec2 tileShift = gv * (1.0 - flipScale) * 0.06 * u_intensity;
  vec3 cA = sampleSceneA(uv + tileShift);
  vec3 cB = sampleSceneB(uv - tileShift);
  vec3 baseCol = mix(cA, cB, step(0.5, smoothCell));

  // Beveled luminous hex grid edge during active flip
  float actv = sin(smoothCell * PI);
  float border = smoothstep(0.42, 0.49, hd) * actv;
  vec3 col = mix(u_colA * 0.14, baseCol, insideHex);
  col += mix(u_colA, u_colC, 0.5) * border * 1.35 * u_intensity;
  col += u_colB * (1.0 - insideHex) * actv * 0.45 * u_intensity;
  // Blend cleanly back to pure scene at endpoints
  float endBlend = smoothstep(0.0, 0.04, p) * smoothstep(1.0, 0.96, p);
  col = mix(mix(sampleSceneA(uv), sampleSceneB(uv), step(0.5, p)), col, endBlend);
  return vec4(col, mask);
}
""",
    },
    {
        "id": "webgl_30",
        "filename": "webgl_30_涡流黑洞旋转转场机_VortexSwirlTransitionStudio.html",
        "title": "涡流黑洞旋转转场机",
        "subtitle": "Black-Hole Vortex Swirl Transition · 引力旋涡扭曲吸入与螺旋光圈遮罩",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.95, "softness": 0.10, "intensity": 1.25, "scale": 1.0},
        "presets": [
            {"name": "星际吸积盘金橙", "a": [1.00, 0.64, 0.18], "b": [0.95, 0.28, 0.16], "c": [1.00, 0.94, 0.80]},
            {"name": "虫洞跃迁幽蓝", "a": [0.22, 0.78, 1.00], "b": [0.46, 0.24, 1.00], "c": [0.90, 0.97, 1.00]},
            {"name": "量子紫电奇点", "a": [0.80, 0.26, 1.00], "b": [1.00, 0.24, 0.64], "c": [0.98, 0.90, 1.00]},
            {"name": "翡翠时空旋涡", "a": [0.16, 0.96, 0.68], "b": [0.08, 0.60, 0.92], "c": [0.88, 1.00, 0.94]},
        ],
        "glsl": r"""
vec4 renderTransition(vec2 uv, vec2 res, float p, float t) {
  vec2 asp = vec2(res.x / res.y, 1.0);
  vec2 center = mix(vec2(0.5), u_mouse, 0.55);
  vec2 d = (uv - center) * asp;
  float r = length(d);
  float ang = atan(d.y, d.x);
  float peak = sin(p * PI);

  // Gravitational swirl angle stronger near core
  float swirl = peak * (3.6 * u_intensity) * exp(-r * (1.8 / max(0.45, u_scale)));
  vec2 dA = rot2(swirl) * d * (1.0 + 0.45 * peak * exp(-r * 2.0));
  vec2 dB = rot2(-swirl * 0.85) * d * (1.0 - 0.28 * peak * exp(-r * 2.0));
  vec2 uvA = dA / asp + center;
  vec2 uvB = dB / asp + center;

  // Spiral expanding iris mask for Luma Matte
  float spiralWave = sin(ang * 3.0 - r * 8.0 * u_scale + p * 8.0) * 0.08;
  float radiusLimit = mix(-0.18, length(asp) * 0.95, p);
  float soft = max(0.03, u_softness * 0.95);
  float mask = smoothstep(radiusLimit + soft, radiusLimit - soft, r + spiralWave);

  vec3 cA = sampleSceneA(uvA);
  vec3 cB = sampleSceneB(uvB);
  vec3 col = mix(cA, cB, mask);

  // Glowing accretion ring + spiral energy filaments
  float ring = exp(-abs(r - radiusLimit * 0.72) * 14.0) * peak * u_intensity;
  float arms = pow(0.5 + 0.5 * sin(ang * 4.0 - r * 14.0 * u_scale + t * 3.0), 4.0) * exp(-r * 2.2) * peak;
  col += u_colA * ring * 0.95 + u_colB * arms * 0.75 * u_intensity + u_colC * pow(ring, 2.0) * 0.8;
  // Event horizon core darkening flash right at peak
  float core = exp(-r * 9.0) * pow(peak, 2.5);
  col = mix(col, u_colC * 0.9, core * 0.45);
  return vec4(col, mask);
}
""",
    },
]
