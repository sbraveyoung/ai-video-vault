#!/usr/bin/env python3
"""GLSL procedural shader definitions (07..12) for Wave A WebGL2/GLSL Studio templates."""

from __future__ import annotations

SHADERS_B: list[dict] = [
    {
        "id": "webgl_07",
        "filename": "webgl_07_雨夜玻璃折射流光_RainGlassRefractionStudio.html",
        "title": "雨夜玻璃折射流光",
        "subtitle": "Rain-on-Glass GLSL Studio · 实时雨夜车窗水珠折射与散景霓虹流光",
        "default_aspect": "9:16",
        "defaults": {"speed": 0.95, "intensity": 1.15, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "赛博霓虹雨夜窗", "a": [0.06, 0.90, 1.00], "b": [1.00, 0.22, 0.66], "c": [1.00, 0.78, 0.34]},
            {"name": "暖街灯影微雨", "a": [1.00, 0.68, 0.26], "b": [0.95, 0.34, 0.26], "c": [0.42, 0.80, 0.95]},
            {"name": "港风霓虹翡翠夜", "a": [0.16, 0.92, 0.66], "b": [1.00, 0.76, 0.20], "c": [1.00, 0.26, 0.36]},
            {"name": "深蓝静谧雨夜", "a": [0.28, 0.64, 1.00], "b": [0.14, 0.34, 0.78], "c": [0.85, 0.94, 1.00]},
        ],
        "glsl": r"""
vec3 rainLayer(vec2 uv, float t) {
  vec2 aspect = vec2(2.0, 1.0);
  vec2 st = uv * aspect;
  st.y += t * 0.22;
  vec2 id = floor(st);
  vec2 gv = fract(st) - 0.5;
  float n = hash21(id);
  float tt = t + n * 6.2831;
  float w = uv.y * 8.0;
  float x = (n - 0.5) * 0.76;
  x += (0.4 - abs(x)) * sin(3.0 * w) * pow(sin(w), 6.0) * 0.45;
  float y = -sin(tt + sin(tt + sin(tt) * 0.5)) * 0.42;
  y -= (gv.x - x) * (gv.x - x);

  vec2 dropPos = (gv - vec2(x, y)) / aspect;
  float drop = smoothstep(0.055, 0.025, length(dropPos));

  vec2 trailPos = (gv - vec2(x, t * 0.22)) / aspect;
  trailPos.y = (fract(trailPos.y * 8.0) - 0.5) / 8.0;
  float trail = smoothstep(0.028, 0.012, length(trailPos));
  float fogTrail = smoothstep(-0.05, 0.05, dropPos.y);
  fogTrail *= smoothstep(0.45, y, gv.y);
  trail *= fogTrail;
  fogTrail *= smoothstep(0.05, 0.02, abs(dropPos.x));

  vec2 offs = drop * dropPos + trail * trailPos;
  return vec3(offs, clamp(drop + trail * 0.6 + fogTrail * 0.35, 0.0, 1.0));
}

vec3 cityBokeh(vec2 uv, float blurAmt, float t) {
  vec3 col = mix(vec3(0.02, 0.03, 0.06), u_colB * 0.14 + u_colA * 0.08, clamp(1.0 - uv.y, 0.0, 1.0));
  for (int i = 0; i < 16; i++) {
    float fi = float(i);
    vec2 h = hash22(vec2(fi * 3.17, fi * 7.91 + 1.3));
    vec2 pos = vec2(fract(h.x + t * (0.012 + h.y * 0.015) * (mod(fi, 2.0) * 2.0 - 1.0)), 0.12 + h.y * 0.78);
    float d = length((uv - pos) * vec2(1.0, 1.0));
    float rad = (0.045 + 0.075 * hash21(vec2(fi, 4.2))) * (1.0 + blurAmt * 0.55);
    float disc = smoothstep(rad + 0.025 * blurAmt, rad * 0.65, d);
    float rim = exp(-pow((d - rad * 0.85) / (0.018 + 0.01 * blurAmt), 2.0)) * 0.35;
    vec3 bc = mod(fi, 3.0) < 0.5 ? u_colA : (mod(fi, 3.0) < 1.5 ? u_colB : u_colC);
    col += bc * (disc * 0.45 + rim) * (0.65 + 0.35 * sin(t * 1.4 + fi * 2.1));
  }
  return col;
}

vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 aspectUv = (uv - 0.5) * vec2(res.x / res.y, 1.0) + 0.5;
  vec2 st = (aspectUv - 0.5) * 4.5 * u_scale;
  vec3 d1 = rainLayer(st, t);
  vec3 d2 = rainLayer(st * 1.65 + vec2(3.7, 1.9), t * 1.15);

  vec2 refr = d1.xy * 1.4 + d2.xy * 0.9 + (u_mouse - 0.5) * 0.04;
  float clarity = clamp(d1.z + d2.z * 0.8, 0.0, 1.0);
  vec3 col = cityBokeh(aspectUv + refr * 1.6, mix(1.35, 0.25, clarity), t);
  // Specular wet catchlight glint on each water droplet
  float glint = pow(clamp(length(d1.xy) * 26.0 + length(d2.xy) * 18.0, 0.0, 1.0), 2.0);
  col += vec3(0.85, 0.94, 1.0) * glint * 0.45;
  return col * u_intensity;
}
""",
    },
    {
        "id": "webgl_08",
        "filename": "webgl_08_全息科幻雷达扫描仪_HoloRadarStudio.html",
        "title": "全息科幻雷达扫描仪",
        "subtitle": "Holo Radar GLSL Studio · 实时全息声呐扫描环与目标脉冲指示(无文字纯图形)",
        "default_aspect": "16:9",
        "defaults": {"speed": 1.0, "intensity": 1.15, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "战术电光青", "a": [0.04, 0.94, 1.00], "b": [0.16, 0.52, 1.00], "c": [0.85, 1.00, 1.00]},
            {"name": "高危猩红警戒", "a": [1.00, 0.18, 0.24], "b": [1.00, 0.52, 0.12], "c": [1.00, 0.90, 0.72]},
            {"name": "深海翡翠声呐", "a": [0.08, 1.00, 0.62], "b": [0.06, 0.72, 0.82], "c": [0.86, 1.00, 0.92]},
            {"name": "星际紫金导航", "a": [0.76, 0.36, 1.00], "b": [1.00, 0.76, 0.26], "c": [0.96, 0.92, 1.00]},
        ],
        "glsl": r"""
vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 p = (uv - 0.5) * vec2(res.x / res.y, 1.0) * (2.25 / u_scale);
  p -= (u_mouse - 0.5) * 0.18;
  float r = length(p);
  float a = atan(p.y, p.x); // -pi..pi

  vec3 col = vec3(0.0);

  // Subtle polar grid crosshairs
  float crossL = (exp(-abs(p.x) * 160.0) + exp(-abs(p.y) * 160.0)) * step(r, 0.96);
  col += u_colB * crossL * 0.32;

  // Concentric calibration range rings
  float rings = 0.0;
  for (int i = 1; i <= 4; i++) {
    float rr = float(i) * 0.23;
    rings += exp(-abs(r - rr) * 155.0);
  }
  col += u_colA * rings * 0.68;

  // 72 radial precision ticks on outer ring
  float tickA = abs(fract((a / 6.2831853) * 72.0) - 0.5);
  float tick = smoothstep(0.18, 0.05, tickA) * smoothstep(0.88, 0.89, r) * smoothstep(0.95, 0.94, r);
  col += u_colC * tick * 0.65;

  // Counter-rotating dashed orbital HUD arcs
  float dash1 = step(0.35, fract((a + t * 0.45) * 0.9549));
  float arc1 = exp(-abs(r - 1.01) * 110.0) * dash1;
  float dash2 = step(0.45, fract((a - t * 0.70) * 0.6366));
  float arc2 = exp(-abs(r - 0.58) * 130.0) * dash2;
  col += u_colB * arc1 * 0.85 + u_colA * arc2 * 0.65;

  // Expanding concentric sonar pulse waves
  for (int k = 0; k < 2; k++) {
    float wp = fract(t * 0.38 + float(k) * 0.5);
    float wr = wp * 0.96;
    float wave = exp(-abs(r - wr) * 48.0) * (1.0 - wp) * smoothstep(0.0, 0.12, wp);
    col += u_colA * wave * 0.85;
  }

  // Rotating sweeping radar beam + exponential phosphor persistence tail
  float sweepA = mod(-t * 1.45, 6.2831853) - 3.1415926;
  float delta = mod(sweepA - a + 6.2831853, 6.2831853);
  float inDisk = smoothstep(0.94, 0.91, r);
  float fan = exp(-delta * 2.6) * step(delta, 1.75) * inDisk;
  float needle = exp(-delta * 65.0) * inDisk;
  col += u_colA * fan * 0.48 + u_colC * needle * 1.35;

  // 6 pulsing target lock blips lit up when the sweep passes over them
  for (int b = 0; b < 6; b++) {
    float fb = float(b);
    float ta = -2.6 + fb * 1.04 + sin(fb * 2.1) * 0.25;
    float tr = 0.28 + fract(fb * 0.37 + 0.15) * 0.56;
    vec2 tp = vec2(cos(ta), sin(ta)) * tr;
    float td = length(p - tp);
    float tDelta = mod(sweepA - ta + 6.2831853, 6.2831853);
    float decay = exp(-tDelta * 1.35);
    float pingR = 0.018 + (1.0 - decay) * 0.075;
    float blip = exp(-td * 75.0) + exp(-abs(td - pingR) * 140.0) * 0.85;
    col += mix(u_colA, u_colC, decay) * blip * decay * 1.35;
  }

  // Center emitter dot
  col += u_colC * exp(-r * 65.0) * 1.2;
  return col * u_intensity;
}
""",
    },
    {
        "id": "webgl_09",
        "filename": "webgl_09_星河曲速穿梭隧道_StarfieldWarpStudio.html",
        "title": "星河曲速穿梭隧道",
        "subtitle": "Starfield Warp GLSL Studio · 实时3D深空星流超光速跃迁隧道",
        "default_aspect": "16:9",
        "defaults": {"speed": 1.0, "intensity": 1.15, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "深空曲速冰蓝", "a": [0.16, 0.72, 1.00], "b": [0.52, 0.28, 1.00], "c": [0.92, 0.98, 1.00]},
            {"name": "紫金星河虫洞", "a": [0.82, 0.28, 1.00], "b": [1.00, 0.68, 0.24], "c": [1.00, 0.94, 0.86]},
            {"name": "超新星烈焰跃迁", "a": [1.00, 0.48, 0.14], "b": [1.00, 0.18, 0.36], "c": [1.00, 0.96, 0.78]},
            {"name": "翡翠星门穿梭", "a": [0.10, 0.98, 0.72], "b": [0.12, 0.62, 1.00], "c": [0.90, 1.00, 0.96]},
        ],
        "glsl": r"""
vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 p = (uv - 0.5) * vec2(res.x / res.y, 1.0);
  p -= (u_mouse - 0.5) * 0.25;
  float r = max(length(p), 0.001);
  float a = atan(p.y, p.x);

  // Swirling subtle cosmic nebula wormhole tunnel backdrop
  float tunnelZ = 1.6 / (r + 0.14) - t * 1.45;
  float neb = fbm(vec2(a * 2.2 + t * 0.18, tunnelZ * 0.65 * u_scale));
  vec3 col = mix(u_colB, u_colA, neb) * pow(neb, 2.2) * smoothstep(0.05, 0.65, r) * 0.72;

  // 10 depth-sorted radial starfield warp layers zooming past camera
  for (int i = 0; i < 10; i++) {
    float fi = float(i);
    float z = fract(fi * 0.10 - t * 0.34);
    float fade = smoothstep(0.0, 0.22, z) * smoothstep(1.0, 0.72, z);
    float depthScale = mix(14.0, 1.1, z) * u_scale;

    vec2 sp = rot2(fi * 0.62 + t * 0.06) * p * depthScale;
    vec2 id = floor(sp);
    vec2 gv = fract(sp) - 0.5;
    vec2 rnd = hash22(id + fi * 19.3);
    vec2 starOff = (rnd - 0.5) * 0.68;

    // Stretch star radially outward as it whips close to viewer (hyperspace warp streak)
    vec2 dir = normalize(id + 0.5 + starOff + 0.0001);
    vec2 dVec = gv - starOff;
    float along = dot(dVec, dir);
    float perp = length(dVec - dir * along);
    float stretch = mix(0.04, 0.42, z);
    float star = exp(-(perp * perp) * 320.0) * exp(-pow(along / stretch, 2.0));
    float core = exp(-dot(dVec, dVec) * 260.0);

    vec3 sCol = mix(u_colA, u_colC, rnd.x);
    if (rnd.y > 0.75) sCol = mix(u_colB, u_colC, 0.5);
    col += sCol * (star * 0.95 + core * 0.85) * fade * step(0.58, rnd.y);
  }

  // Soft glowing vanishing-point warp core
  col += mix(u_colA, u_colC, 0.6) * exp(-r * 6.5) * 0.55;
  return col * u_intensity;
}
""",
    },
    {
        "id": "webgl_10",
        "filename": "webgl_10_万花筒水晶棱镜折射_KaleidoscopePrismStudio.html",
        "title": "万花筒水晶棱镜折射",
        "subtitle": "Kaleidoscope Prism GLSL Studio · 实时八重对称棱镜色散与晶面折射",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.9, "intensity": 1.15, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "七彩水晶棱镜", "a": [1.00, 0.22, 0.78], "b": [0.06, 0.90, 1.00], "c": [1.00, 0.82, 0.26]},
            {"name": "蓝宝石钻石切面", "a": [0.16, 0.56, 1.00], "b": [0.36, 0.96, 1.00], "c": [0.96, 0.98, 1.00]},
            {"name": "敦煌鎏金琉璃", "a": [1.00, 0.74, 0.20], "b": [0.88, 0.20, 0.26], "c": [0.16, 0.84, 0.78]},
            {"name": "赛博紫红万花筒", "a": [0.76, 0.18, 1.00], "b": [1.00, 0.16, 0.62], "c": [0.16, 0.92, 1.00]},
        ],
        "glsl": r"""
vec3 prismSample(vec2 p, float t) {
  float r = length(p);
  float a = atan(p.y, p.x) + t * 0.22;
  // 8-fold mirror kaleidoscope sector folding
  float seg = 6.2831853 / 8.0;
  a = mod(a, seg);
  a = abs(a - seg * 0.5);
  vec2 kp = vec2(cos(a), sin(a)) * r * 2.2 * u_scale;

  vec3 acc = vec3(0.0);
  for (int i = 0; i < 4; i++) {
    float fi = float(i);
    kp = abs(kp) / max(dot(kp, kp), 0.22) - vec2(0.72 + 0.12 * sin(t * 0.5 + fi), 0.58 + 0.12 * cos(t * 0.4 - fi));
    kp = rot2(t * 0.18 + fi * 0.4) * kp;
    float d = abs(kp.x) + abs(kp.y);
    float facet = exp(-abs(sin(d * 4.5 - t * 1.4)) * 5.5);
    float edge = 0.035 / (abs(length(kp) - 0.65) + 0.035);
    vec3 c = mod(fi, 3.0) < 0.5 ? u_colA : (mod(fi, 3.0) < 1.5 ? u_colB : u_colC);
    acc += c * (facet * 0.55 + edge * 0.22) * (0.65 - fi * 0.10);
  }
  return acc * exp(-r * 0.35);
}

vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 p = (uv - 0.5) * vec2(res.x / res.y, 1.0);
  p += (u_mouse - 0.5) * 0.16;
  // Prismatic RGB dispersion offset
  vec2 disp = p * 0.025;
  float r = prismSample(p + disp, t).r;
  float g = prismSample(p, t).g;
  float b = prismSample(p - disp, t).b;
  vec3 col = vec3(r, g, b);
  col += u_colC * exp(-length(p) * 5.2) * 0.45;
  return col * u_intensity;
}
""",
    },
    {
        "id": "webgl_11",
        "filename": "webgl_11_烈焰星火旋涡粒子_FireEmberVortexStudio.html",
        "title": "烈焰星火旋涡粒子",
        "subtitle": "Fire & Ember Vortex GLSL Studio · 实时炽焰流体热浪与旋转升腾火星",
        "default_aspect": "9:16",
        "defaults": {"speed": 1.0, "intensity": 1.15, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "炽焰黑金火星", "a": [1.00, 0.42, 0.08], "b": [0.95, 0.10, 0.04], "c": [1.00, 0.92, 0.52]},
            {"name": "幽蓝等离子炼火", "a": [0.12, 0.78, 1.00], "b": [0.10, 0.24, 0.95], "c": [0.88, 0.98, 1.00]},
            {"name": "仙侠紫雷灵焰", "a": [0.78, 0.24, 1.00], "b": [1.00, 0.16, 0.64], "c": [1.00, 0.88, 1.00]},
            {"name": "翡翠幽冥灵火", "a": [0.14, 1.00, 0.52], "b": [0.04, 0.56, 0.34], "c": [0.86, 1.00, 0.72]},
        ],
        "glsl": r"""
vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 asp = vec2(res.x / res.y, 1.0);
  vec2 p = (uv - 0.5) * asp;
  p.x -= (u_mouse.x - 0.5) * 0.25;

  // Swirling upward fire tornado funnel shape
  float y = uv.y;
  float sway = sin(y * 5.5 - t * 2.2) * 0.09 * (0.25 + y);
  float funnelW = (0.14 + 0.36 * pow(y, 1.15)) / max(u_scale, 0.45);
  float distX = abs(p.x - sway);
  float funnel = exp(-pow(distX / funnelW, 2.0));

  vec2 fUv = vec2(p.x * 3.8 * u_scale + sin(y * 6.0 - t * 2.5) * 0.55, y * 4.2 * u_scale - t * 1.45);
  float n1 = fbm(fUv);
  float n2 = fbm(fUv * 1.85 - vec2(t * 0.6, t * 1.1));
  float fireMask = clamp((funnel * 1.25 + (1.0 - y) * 0.45) * (n1 * 0.65 + n2 * 0.55) - 0.22, 0.0, 1.0);
  fireMask *= smoothstep(1.02, 0.65, y);

  vec3 col = mix(u_colB, u_colA, smoothstep(0.05, 0.55, fireMask)) * fireMask * 1.75;
  col += u_colC * pow(fireMask, 2.8) * 1.45;

  // 3 parallax layers of fast-rising helical glowing embers
  for (int l = 0; l < 3; l++) {
    float fl = float(l) + 1.0;
    vec2 eUv = uv * asp * (7.0 + fl * 5.5) * u_scale;
    eUv.y -= t * (1.25 + fl * 0.55);
    eUv.x += sin(uv.y * 5.0 - t * 1.8 + fl) * 0.9;
    vec2 id = floor(eUv);
    vec2 f = fract(eUv) - 0.5;
    vec2 rnd = hash22(id + fl * 31.7);
    vec2 epos = (rnd - 0.5) * 0.65;
    float d = length((f - epos) * vec2(1.4, 0.65));
    float flick = 0.45 + 0.55 * sin(t * 9.0 + rnd.x * 30.0);
    float spark = exp(-(d * d) * 165.0) * flick * step(0.52, rnd.y) * smoothstep(1.0, 0.15, uv.y);
    col += mix(u_colA, u_colC, rnd.x) * spark * 1.45;
  }

  return col * u_intensity;
}
""",
    },
    {
        "id": "webgl_12",
        "filename": "webgl_12_胶片烧灼漏光滤镜机_FilmBurnLightLeakStudio.html",
        "title": "胶片烧灼漏光滤镜机",
        "subtitle": "Film Burn & Light Leak GLSL Studio · 实时35mm复古漏光、颗粒划痕与过曝烧灼",
        "default_aspect": "16:9",
        "defaults": {"speed": 0.9, "intensity": 1.15, "scale": 1.0, "hue": 0.0},
        "presets": [
            {"name": "柯达暖橙烧灼漏光", "a": [1.00, 0.52, 0.14], "b": [0.95, 0.16, 0.08], "c": [1.00, 0.92, 0.64]},
            {"name": "冷蓝夜片变形光漏", "a": [0.18, 0.68, 1.00], "b": [0.14, 0.24, 0.85], "c": [0.84, 0.96, 1.00]},
            {"name": "浪漫粉金梦幻漏光", "a": [1.00, 0.48, 0.68], "b": [1.00, 0.72, 0.36], "c": [1.00, 0.94, 0.86]},
            {"name": "港风青黄复古胶片", "a": [0.18, 0.82, 0.56], "b": [0.96, 0.68, 0.14], "c": [1.00, 0.94, 0.72]},
        ],
        "glsl": r"""
vec3 renderEffect(vec2 uv, vec2 res, float t) {
  vec2 asp = vec2(res.x / res.y, 1.0);
  vec2 p = (uv - 0.5) * asp;
  // Quantized subtle 24fps film gate flicker
  float t24 = floor(t * 24.0) / 24.0;
  float flicker = 0.90 + 0.10 * sin(t24 * 17.0) * cos(t24 * 11.0);

  // Drifting organic tungsten emulsion light leak flares hugging cinema edges
  vec2 c1 = vec2(-0.78 + 0.24 * sin(t * 0.55), 0.12 + 0.28 * cos(t * 0.42)) + (u_mouse - 0.5) * 0.35;
  vec2 c2 = vec2(0.82 - 0.22 * cos(t * 0.48), -0.18 + 0.26 * sin(t * 0.52));
  vec2 c3 = vec2(0.18 * sin(t * 0.72), 0.54 + 0.10 * cos(t * 0.65));

  float turb = 0.55 + 0.65 * fbm(p * 2.4 * u_scale + vec2(t * 0.18, -t * 0.12));
  float b1 = exp(-dot((p - c1) / vec2(0.38, 0.58), (p - c1) / vec2(0.38, 0.58))) * (0.60 + 0.40 * sin(t * 0.9));
  float b2 = exp(-dot((p - c2) / vec2(0.34, 0.52), (p - c2) / vec2(0.34, 0.52))) * (0.60 + 0.40 * cos(t * 0.8));
  float b3 = exp(-dot((p - c3) / vec2(0.55, 0.24), (p - c3) / vec2(0.55, 0.24))) * 0.58;

  // Periodic smooth film-burn edge sweep (keeps deep cinematic black contrast across dark center)
  float burnPulse = pow(0.5 + 0.5 * sin(t * 0.65), 6.0) * 0.32 * exp(-length(p - vec2(-0.3, 0.0)) * 1.4);
  float exposure = (b1 * 0.95 + b2 * 0.85 + b3 * 0.65) * turb + burnPulse * turb;

  vec3 col = u_colB * clamp(exposure * 1.15, 0.0, 1.0) * 0.82;
  col += u_colA * clamp((exposure - 0.26) * 1.25, 0.0, 1.0) * 0.92;
  col += u_colC * pow(clamp(exposure - 0.56, 0.0, 1.0), 1.5) * 1.15;

  // Authentic 35mm fine organic grain & vertical film scratches
  float grain = (hash21(floor(uv * res * 0.5) + t24 * 137.0) - 0.5) * 0.085;
  float sc1 = exp(-abs(uv.x - fract(0.24 + sin(t24 * 2.1) * 0.02)) * 520.0) * step(0.35, hash21(vec2(t24, 1.7)));
  float sc2 = exp(-abs(uv.x - fract(0.78 + cos(t24 * 1.7) * 0.02)) * 620.0) * step(0.45, hash21(vec2(t24, 5.3)));
  col += vec3(0.95, 0.88, 0.72) * (sc1 + sc2) * 0.35 + max(grain, 0.0);

  // Subtle rounded cinema projector gate border glow
  vec2 q = abs(uv - 0.5) * 2.0;
  float gate = smoothstep(0.95, 0.995, max(q.x, q.y));
  col += u_colA * gate * 0.16;

  return col * flicker * u_intensity;
}
""",
    },
]
