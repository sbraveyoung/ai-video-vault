#!/usr/bin/env python3
"""Canvas2D Studio Specs 19..21 (Cyber HUD Frame, Luxury Podium Light, Chapter Timeline)."""

from __future__ import annotations

SPECS_19_21: list[dict] = [
    {
        "id": "canvas_19",
        "filename": "canvas_19_赛博HUD取景框遥测生成器_CyberHUDFrameStudio.html",
        "title": "赛博HUD取景框遥测生成器",
        "subtitle": "Cyber HUD Viewfinder Studio · 科幻光学取景框、姿态地平仪与实时遥测数据",
        "default_aspect": "16:9",
        "default_bg": "studio",
        "modes": ["战术光学取景框", "无人机遥测叠加", "极简电影监测框"],
        "presets": [
            {"name": "赛博冰青 HUD", "a": "#22d3ee", "b": "#3b82f6", "c": "#e0f2fe", "bg1": "#0b1929", "bg2": "#050b14"},
            {"name": "战术矩阵荧光绿", "a": "#22c55e", "b": "#14b8a6", "c": "#dcfce7", "bg1": "#0a1f16", "bg2": "#040d09"},
            {"name": "赤红警戒装甲", "a": "#f43f5e", "b": "#f97316", "c": "#ffe4e6", "bg1": "#260d14", "bg2": "#0f0508"},
            {"name": "黑金航空仪表", "a": "#fbbf24", "b": "#d97706", "c": "#fef3c7", "bg1": "#1f170b", "bg2": "#0b0804"},
        ],
        "texts": [
            {"key": "unit", "label": "系统代号 (UNIT)", "value": "OPTIC-HUD // MK-VII"},
            {"key": "sector", "label": "坐标 / 镜头标注", "value": "SEC 04 · 35MM ANAMORPHIC · ISO 800"},
        ],
        "sliders": [
            {"key": "speed", "label": "雷达与遥测速率", "min": 0.3, "max": 2.5, "step": 0.05, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "scan", "label": "扫描线与微网格", "min": 0.0, "max": 1.5, "step": 0.05, "value": 0.7, "decimals": 2, "unit": ""},
            {"key": "glow", "label": "荧光辉光强度", "min": 0.2, "max": 2.0, "step": 0.05, "value": 1.1, "decimals": 2, "unit": ""},
            {"key": "margin", "label": "安全框边距", "min": 28, "max": 120, "step": 4, "value": 58, "decimals": 0, "unit": "px"},
        ],
        "renderer_js": r"""
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const portrait = h > w;
  const cx = w * 0.5, cy = h * 0.5;
  const m = st.params.margin;
  const glow = st.params.glow;
  const t = st.t;

  // Fine tactical scanlines + micro grid
  if (st.params.scan > 0.02) {
    ctx.save();
    ctx.fillStyle = H.hexA(pr.a, 0.045 * st.params.scan);
    for (let y = 0; y < h; y += 6) ctx.fillRect(0, y, w, 1.5);
    const sweepY = ((t * 140) % (h + 160)) - 80;
    const sg = ctx.createLinearGradient(0, sweepY - 50, 0, sweepY + 50);
    sg.addColorStop(0, "rgba(0,0,0,0)");
    sg.addColorStop(0.5, H.hexA(pr.a, 0.14 * st.params.scan));
    sg.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = sg;
    ctx.fillRect(0, sweepY - 50, w, 100);
    ctx.restore();
  }

  ctx.save();
  ctx.strokeStyle = pr.a;
  ctx.fillStyle = pr.a;
  ctx.shadowColor = pr.a;
  ctx.shadowBlur = 12 * glow;

  // Four corner L-brackets
  const brLen = portrait ? 68 : 84;
  ctx.lineWidth = 4;
  const corners = [
    [m, m, 1, 1], [w - m, m, -1, 1],
    [m, h - m, 1, -1], [w - m, h - m, -1, -1]
  ];
  corners.forEach(function (c) {
    ctx.beginPath();
    ctx.moveTo(c[0], c[1] + c[3] * brLen);
    ctx.lineTo(c[0], c[1]);
    ctx.lineTo(c[0] + c[2] * brLen, c[1]);
    ctx.stroke();
  });

  // Thin outer telemetry frame with ruler notches
  ctx.lineWidth = 1.4;
  ctx.strokeStyle = H.hexA(pr.a, 0.42);
  ctx.strokeRect(m + 14, m + 14, w - (m + 14) * 2, h - (m + 14) * 2);

  // Top & bottom compass / pitch tick bars
  const tickW = w * 0.46;
  const tickX = cx - tickW * 0.5;
  const shift = (t * 48) % 24;
  ctx.strokeStyle = H.hexA(pr.c, 0.65);
  ctx.beginPath();
  for (let x = tickX; x <= tickX + tickW; x += 24) {
    const px = x + shift - 12;
    if (px < tickX || px > tickX + tickW) continue;
    const major = Math.floor((x - tickX) / 24) % 4 === 0;
    ctx.moveTo(px, m + 22); ctx.lineTo(px, m + (major ? 44 : 33));
    ctx.moveTo(px, h - m - 22); ctx.lineTo(px, h - m - (major ? 44 : 33));
  }
  ctx.stroke();

  // Center rotating optical reticle
  const rMain = Math.min(w, h) * (st.modeIdx === 2 ? 0.12 : 0.19);
  ctx.save();
  ctx.translate(cx, cy);
  // Outer segmented ring
  ctx.save();
  ctx.rotate(t * 0.35);
  ctx.lineWidth = 2.5;
  ctx.strokeStyle = H.hexA(pr.a, 0.78);
  for (let i = 0; i < 4; i++) {
    const a0 = i * Math.PI * 0.5 + 0.18;
    ctx.beginPath(); ctx.arc(0, 0, rMain, a0, a0 + Math.PI * 0.36); ctx.stroke();
  }
  ctx.restore();

  // Counter-rotating inner vernier ring
  ctx.save();
  ctx.rotate(-t * 0.55);
  ctx.lineWidth = 1.6;
  ctx.strokeStyle = H.hexA(pr.c, 0.58);
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * Math.PI * 2;
    const r0 = rMain * 0.74, r1 = rMain * (i % 3 === 0 ? 0.85 : 0.79);
    ctx.beginPath();
    ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0);
    ctx.lineTo(Math.cos(a) * r1, Math.sin(a) * r1);
    ctx.stroke();
  }
  ctx.restore();

  // Artificial horizon roll lines (mode 0 & 1)
  if (st.modeIdx !== 2) {
    ctx.save();
    ctx.rotate(Math.sin(t * 0.6) * 0.12);
    ctx.strokeStyle = H.hexA(pr.c, 0.7);
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(-rMain * 0.52, 0); ctx.lineTo(-rMain * 0.18, 0);
    ctx.moveTo(rMain * 0.18, 0); ctx.lineTo(rMain * 0.52, 0);
    ctx.stroke();
    ctx.restore();
  }
  // Center cross dot
  ctx.beginPath(); ctx.arc(0, 0, 4.5, 0, Math.PI * 2); ctx.fillStyle = pr.c; ctx.fill();
  ctx.restore();

  // Top-left REC blinking indicator + Unit header
  const recBlink = Math.sin(t * 5.2) > -0.2;
  ctx.save();
  ctx.fillStyle = recBlink ? "#f43f5e" : "rgba(244,63,94,0.28)";
  ctx.shadowColor = "#f43f5e"; ctx.shadowBlur = recBlink ? 14 : 0;
  ctx.beginPath(); ctx.arc(m + 42, m + 56, 8, 0, Math.PI * 2); ctx.fill();
  ctx.restore();

  ctx.font = "700 22px monospace";
  ctx.fillStyle = pr.c;
  ctx.fillText("REC  " + (st.texts.unit || "OPTIC-HUD"), m + 62, m + 64);

  // Top-right SMPTE timecode
  const tcF = Math.floor((t * 60) % 60), tcS = Math.floor(t % 60), tcM = Math.floor((t / 60) % 60);
  const tc = "00:" + String(tcM).padStart(2, "0") + ":" + String(tcS).padStart(2, "0") + ":" + String(tcF).padStart(2, "0");
  ctx.textAlign = "right";
  ctx.fillStyle = pr.a;
  ctx.fillText("TC " + tc, w - m - 34, m + 64);
  ctx.textAlign = "left";

  // Left vertical telemetry data feed & mini radar (modes 0 & 1)
  if (st.modeIdx !== 2) {
    const lx = m + 36, ly = h * 0.32;
    ctx.font = "600 15px monospace";
    const metrics = [
      "ALT  " + (1420 + Math.sin(t * 0.8) * 18).toFixed(1) + " M",
      "VEL  " + (68.4 + Math.cos(t * 1.3) * 4.2).toFixed(1) + " M/S",
      "AZM  " + ((t * 14) % 360).toFixed(1) + " DEG",
      "SIG  99.4% LOCK",
      "FPS  60.0 SYNC"
    ];
    metrics.forEach(function (line, i) {
      ctx.fillStyle = i === 3 ? pr.c : H.hexA(pr.a, 0.85);
      ctx.fillText(line, lx, ly + i * 28);
    });

    // Right vertical signal VU bars
    const rx = w - m - 88, ry = h * 0.30;
    for (let i = 0; i < 12; i++) {
      const val = 0.25 + 0.75 * Math.abs(Math.sin(t * (2.6 + i * 0.27) + i));
      ctx.fillStyle = H.hexA(pr.a, 0.22);
      ctx.fillRect(rx, ry + i * 18, 52, 10);
      ctx.fillStyle = val > 0.82 ? pr.c : pr.a;
      ctx.fillRect(rx + (1 - val) * 52, ry + i * 18, val * 52, 10);
    }

    // Bottom-right mini radar sweep
    const rdx = w - m - 96, rdy = h - m - 102, rdr = 58;
    ctx.beginPath(); ctx.arc(rdx, rdy, rdr, 0, Math.PI * 2);
    ctx.strokeStyle = H.hexA(pr.a, 0.55); ctx.lineWidth = 1.8; ctx.stroke();
    ctx.beginPath(); ctx.arc(rdx, rdy, rdr * 0.5, 0, Math.PI * 2); ctx.stroke();
    const ra = t * 2.2;
    ctx.beginPath(); ctx.moveTo(rdx, rdy);
    ctx.arc(rdx, rdy, rdr, ra - 0.7, ra); ctx.closePath();
    ctx.fillStyle = H.hexA(pr.a, 0.26); ctx.fill();
  }

  // Bottom sector status line
  ctx.font = "600 18px monospace";
  ctx.fillStyle = H.hexA(pr.c, 0.82);
  ctx.fillText(st.texts.sector || "35MM ANAMORPHIC", m + 36, h - m - 42);
  ctx.restore();
}
""",
    },
    {
        "id": "canvas_20",
        "filename": "canvas_20_高端展台聚光灯氛围台_LuxuryPodiumLightStudio.html",
        "title": "高端展台聚光灯氛围台",
        "subtitle": "Luxury Podium & Spotlight Stage · 奢华产品展台、体积聚光灯与悬浮光尘",
        "default_aspect": "9:16",
        "default_bg": "studio",
        "modes": ["三层圆阶奢华展台", "极简圆柱光环展台", "悬浮棱镜水晶台"],
        "presets": [
            {"name": "黑金香槟盛典", "a": "#fbbf24", "b": "#b45309", "c": "#fef3c7", "bg1": "#221a0d", "bg2": "#0a0805"},
            {"name": "极夜冰钻蓝银", "a": "#38bdf8", "b": "#6366f1", "c": "#e0f2fe", "bg1": "#111c33", "bg2": "#050914"},
            {"name": "玫瑰流金高定", "a": "#fb7185", "b": "#f59e0b", "c": "#ffe4e6", "bg1": "#26121b", "bg2": "#0c0609"},
            {"name": "翡翠玉石展厅", "a": "#34d399", "b": "#0d9488", "c": "#d1fae5", "bg1": "#0c221d", "bg2": "#040d0b"},
        ],
        "texts": [
            {"key": "brand", "label": "展台底部铭文（可留空）", "value": "COLLECTION · 2026 EDITION"},
        ],
        "sliders": [
            {"key": "speed", "label": "光束摆动速度", "min": 0.2, "max": 2.2, "step": 0.05, "value": 0.85, "decimals": 2, "unit": "x"},
            {"key": "beams", "label": "体积光束亮度", "min": 0.2, "max": 2.0, "step": 0.05, "value": 1.15, "decimals": 2, "unit": ""},
            {"key": "dust", "label": "光尘粒子数量", "min": 12, "max": 120, "step": 6, "value": 66, "decimals": 0, "unit": ""},
            {"key": "elev", "label": "展台高度比例", "min": 0.65, "max": 1.35, "step": 0.02, "value": 1.0, "decimals": 2, "unit": "x"},
        ],
        "renderer_js": r"""
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const portrait = h > w;
  const cx = w * 0.5;
  const t = st.t;
  const bm = st.params.beams;
  const elev = st.params.elev;
  const floorY = h * (portrait ? 0.72 : 0.74);

  // Subtle glossy studio floor gradient & horizon glow
  if (st.bgMode !== "alpha") {
    const fg = ctx.createLinearGradient(0, floorY - 80, 0, h);
    fg.addColorStop(0, "rgba(0,0,0,0)");
    fg.addColorStop(0.28, H.hexA(pr.a, 0.12));
    fg.addColorStop(1, "#030408");
    ctx.fillStyle = fg;
    ctx.fillRect(0, floorY - 80, w, h - floorY + 80);
  }

  // Sweeping volumetric spotlight cones from ceiling
  ctx.save();
  ctx.globalCompositeOperation = "screen";
  const spotDefs = [
    { ox: cx, sway: 0.07, spread: 0.26, col: pr.c, alpha: 0.28 },
    { ox: cx - w * 0.28, sway: 0.14, spread: 0.22, col: pr.a, alpha: 0.22 },
    { ox: cx + w * 0.28, sway: -0.14, spread: 0.22, col: pr.b, alpha: 0.20 }
  ];
  spotDefs.forEach(function (sp, idx) {
    const targetX = cx + Math.sin(t * (0.55 + idx * 0.2) + idx * 2.1) * w * sp.sway;
    const halfBot = w * sp.spread;
    const lg = ctx.createLinearGradient(sp.ox, -40, targetX, floorY + 60);
    lg.addColorStop(0, H.hexA(sp.col, H.clamp(sp.alpha * bm, 0, 0.75)));
    lg.addColorStop(0.6, H.hexA(sp.col, H.clamp(sp.alpha * 0.45 * bm, 0, 0.5)));
    lg.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = lg;
    ctx.beginPath();
    ctx.moveTo(sp.ox - 28, -40);
    ctx.lineTo(sp.ox + 28, -40);
    ctx.lineTo(targetX + halfBot, floorY + 120);
    ctx.lineTo(targetX - halfBot, floorY + 120);
    ctx.closePath();
    ctx.fill();
  });

  // Dramatic backlit halo ring behind product zone
  const haloY = floorY - (portrait ? 340 : 270) * elev;
  const haloR = Math.min(w, h) * (portrait ? 0.30 : 0.28);
  const hg = ctx.createRadialGradient(cx, haloY, haloR * 0.25, cx, haloY, haloR * 1.45);
  hg.addColorStop(0, H.hexA(pr.c, 0.18 * bm));
  hg.addColorStop(0.55, H.hexA(pr.a, 0.14 * bm));
  hg.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = hg;
  ctx.beginPath(); ctx.arc(cx, haloY, haloR * 1.45, 0, Math.PI * 2); ctx.fill();

  ctx.beginPath();
  ctx.arc(cx, haloY, haloR, 0, Math.PI * 2);
  ctx.strokeStyle = H.hexA(pr.a, 0.52 * bm);
  ctx.lineWidth = 3.5;
  ctx.shadowColor = pr.a; ctx.shadowBlur = 24;
  ctx.stroke();
  ctx.restore();

  // Helper to draw beveled luxury cylinder tier
  function drawTier(rx, ry, yTop, height, rimGlow) {
    // Ground ambient reflection ellipse
    ctx.save();
    const refG = ctx.createRadialGradient(cx, yTop + height + 10, rx * 0.1, cx, yTop + height + 10, rx * 1.35);
    refG.addColorStop(0, H.hexA(pr.a, 0.32 * rimGlow));
    refG.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = refG;
    ctx.beginPath(); ctx.ellipse(cx, yTop + height + 10, rx * 1.35, ry * 1.35, 0, 0, Math.PI * 2); ctx.fill();

    // Cylinder side body with metallic specular gradient
    const sideG = ctx.createLinearGradient(cx - rx, yTop, cx + rx, yTop);
    sideG.addColorStop(0, "#0b0d14");
    sideG.addColorStop(0.22, "#242938");
    sideG.addColorStop(0.42, "#131722");
    sideG.addColorStop(0.68, H.hexA(pr.a, 0.38));
    sideG.addColorStop(0.84, "#1a1f2d");
    sideG.addColorStop(1, "#090b10");
    ctx.fillStyle = sideG;
    ctx.beginPath();
    ctx.ellipse(cx, yTop + height, rx, ry, 0, 0, Math.PI);
    ctx.lineTo(cx - rx, yTop);
    ctx.ellipse(cx, yTop, rx, ry, 0, Math.PI, 0, true);
    ctx.closePath();
    ctx.fill();

    // Glowing LED under-rim strip
    ctx.beginPath();
    ctx.ellipse(cx, yTop + height, rx, ry, 0, 0.05, Math.PI - 0.05);
    ctx.strokeStyle = H.hexA(pr.a, 0.85 * rimGlow);
    ctx.lineWidth = 3.5;
    ctx.shadowColor = pr.a; ctx.shadowBlur = 18;
    ctx.stroke();

    // Top polished mirror surface
    ctx.shadowBlur = 0;
    const topG = ctx.createRadialGradient(cx, yTop - ry * 0.25, rx * 0.05, cx, yTop, rx);
    topG.addColorStop(0, H.hexA(pr.c, 0.42));
    topG.addColorStop(0.55, "#1a2030");
    topG.addColorStop(1, "#0c0f18");
    ctx.fillStyle = topG;
    ctx.beginPath(); ctx.ellipse(cx, yTop, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = H.hexA(pr.c, 0.72);
    ctx.lineWidth = 2.2;
    ctx.stroke();
    ctx.restore();
  }

  const baseRx = Math.min(w, h) * (portrait ? 0.34 : 0.32);
  const baseRy = baseRx * 0.24;
  const lev = st.modeIdx === 2 ? Math.sin(t * 1.6) * 14 : 0;

  if (st.modeIdx === 0) {
    drawTier(baseRx * 1.24, baseRy * 1.18, floorY + 20, 48 * elev, 0.75);
    drawTier(baseRx * 0.96, baseRy * 0.95, floorY - 38 * elev, 62 * elev, 1.0);
    drawTier(baseRx * 0.70, baseRy * 0.72, floorY - 102 * elev, 68 * elev, 1.25);
  } else if (st.modeIdx === 1) {
    drawTier(baseRx * 0.92, baseRy * 0.95, floorY - 96 * elev, 130 * elev, 1.25);
  } else {
    drawTier(baseRx * 1.12, baseRy * 1.05, floorY + 26, 36 * elev, 0.65);
    drawTier(baseRx * 0.74, baseRy * 0.74, floorY - 115 * elev + lev, 44 * elev, 1.35);
  }

  // Floating luminous dust motes inside spotlight cones
  const nDust = Math.round(st.params.dust);
  ctx.save();
  ctx.globalCompositeOperation = "screen";
  for (let i = 0; i < nDust; i++) {
    const px = cx + (H.hash(i * 17.3) - 0.5) * w * 0.78 + Math.sin(t * 0.6 + i) * 28;
    const py = ((H.hash(i * 31.7) * h - t * (16 + H.hash(i * 7.9) * 28)) % h + h) % h;
    const r = 1.4 + H.hash(i * 11.3) * 3.4;
    const tw = 0.35 + 0.65 * Math.sin(t * 2.8 + i * 2.3);
    ctx.fillStyle = H.hexA(i % 2 ? pr.c : pr.a, tw * 0.72 * bm);
    ctx.beginPath(); ctx.arc(px, py, r, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();

  // Optional engraved brand plinth label
  const brand = (st.texts.brand || "").trim();
  if (brand) {
    ctx.save();
    ctx.textAlign = "center";
    ctx.font = "600 " + (portrait ? 22 : 20) + "px monospace, 'PingFang SC'";
    ctx.fillStyle = H.hexA(pr.c, 0.78);
    ctx.fillText(brand, cx, h - (portrait ? 110 : 54));
    ctx.restore();
  }
}
""",
    },
    {
        "id": "canvas_21",
        "filename": "canvas_21_章节进度时间轴动画生成器_ChapterTimelineStudio.html",
        "title": "章节进度时间轴动画生成器",
        "subtitle": "Chapter Timeline Studio · 视频章节进度条、里程碑高亮与自动推进动画",
        "default_aspect": "16:9",
        "default_bg": "studio",
        "modes": ["底部浮雕进度条", "顶部极简章节条", "中央全屏章节目录"],
        "presets": [
            {"name": "流光天蓝进度", "a": "#38bdf8", "b": "#6366f1", "c": "#e0f2fe", "bg1": "#101a2e", "bg2": "#060b14"},
            {"name": "黑金纪录片", "a": "#f5b942", "b": "#ea580c", "c": "#fef3c7", "bg1": "#20170c", "bg2": "#0a0704"},
            {"name": "霓虹紫红高能", "a": "#e879f9", "b": "#f43f5e", "c": "#fae8ff", "bg1": "#220f28", "bg2": "#0b060e"},
            {"name": "森系清翠科普", "a": "#34d399", "b": "#06b6d4", "c": "#d1fae5", "bg1": "#0c221d", "bg2": "#050f0d"},
        ],
        "texts": [
            {"key": "chapters", "label": "4个章节名（逗号分隔）", "value": "序幕引入,核心架构,深度拆解,终章展望"},
            {"key": "tag", "label": "系列专栏角标", "value": "DOCUMENTARY TIMELINE"},
        ],
        "sliders": [
            {"key": "speed", "label": "自动推进速率", "min": 0.0, "max": 2.5, "step": 0.05, "value": 0.9, "decimals": 2, "unit": "x"},
            {"key": "manual", "label": "手动进度定位（>0启用）", "min": 0.0, "max": 100.0, "step": 0.5, "value": 0.0, "decimals": 1, "unit": "%"},
            {"key": "scale", "label": "组件缩放 (Scale)", "min": 0.7, "max": 1.35, "step": 0.02, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "glow", "label": "节点光晕强度", "min": 0.2, "max": 2.0, "step": 0.05, "value": 1.15, "decimals": 2, "unit": ""},
        ],
        "renderer_js": r"""
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const portrait = h > w;
  const raw = (st.texts.chapters || "序幕,展开,高潮,尾声").split(/[,，]/).map(function(s){return s.trim();});
  const chaps = [0,1,2,3].map(function(i){ return raw[i] || ("章节 0" + (i + 1)); });
  const prog = st.params.manual > 0.1 ? (st.params.manual / 100) : ((st.animT * 0.085) % 1.0);
  const activeIdx = Math.min(3, Math.floor(prog * 4));
  const sc = st.params.scale;
  const glow = st.params.glow;

  const padX = portrait ? 72 : 118;
  const barW = w - padX * 2;
  const cardH = Math.round((portrait ? 186 : 152) * sc);
  let baseY = h - cardH - (portrait ? 110 : 72);
  if (st.modeIdx === 1) baseY = portrait ? 130 : 66;
  else if (st.modeIdx === 2) baseY = (h - cardH) * 0.54;

  // Center active chapter hero headline when in mode 2 or studio preview
  if (st.modeIdx === 2) {
    ctx.save();
    ctx.textAlign = "center";
    ctx.font = "700 " + Math.round(22 * sc) + "px monospace";
    ctx.fillStyle = pr.a;
    ctx.fillText((st.texts.tag || "CHAPTER") + "  ·  0" + (activeIdx + 1) + " / 04", w * 0.5, baseY - 125 * sc);
    ctx.font = "800 " + Math.round((portrait ? 64 : 78) * sc) + "px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = "#ffffff";
    ctx.shadowColor = H.hexA(pr.a, 0.45 * glow); ctx.shadowBlur = 26;
    ctx.fillText(chaps[activeIdx], w * 0.5, baseY - 42 * sc);
    ctx.restore();
  }

  // Frosted glass dock panel
  ctx.save();
  H.roundRect(ctx, padX - 24, baseY, barW + 48, cardH, 24 * sc);
  ctx.fillStyle = "rgba(10, 15, 28, 0.78)";
  ctx.fill();
  ctx.strokeStyle = H.hexA(pr.c, 0.25);
  ctx.lineWidth = 1.8;
  ctx.stroke();

  // Header strip inside dock
  ctx.font = "700 " + Math.round(18 * sc) + "px monospace, 'PingFang SC'";
  ctx.fillStyle = H.hexA(pr.c, 0.85);
  ctx.fillText((st.texts.tag || "TIMELINE") + "  ·  当前章节: 0" + (activeIdx + 1) + " " + chaps[activeIdx], padX + 8, baseY + 38 * sc);
  ctx.textAlign = "right";
  ctx.fillStyle = pr.a;
  ctx.fillText(Math.round(prog * 100) + "%", padX + barW - 8, baseY + 38 * sc);
  ctx.textAlign = "left";

  // Main horizontal track
  const trackY = baseY + cardH * 0.54;
  const trackH = Math.round(10 * sc);
  H.roundRect(ctx, padX + 8, trackY - trackH * 0.5, barW - 16, trackH, trackH * 0.5);
  ctx.fillStyle = "rgba(255,255,255,0.12)";
  ctx.fill();

  // Glowing active fill
  const fillW = Math.max(trackH, (barW - 16) * prog);
  const fg = ctx.createLinearGradient(padX + 8, trackY, padX + 8 + fillW, trackY);
  fg.addColorStop(0, pr.b); fg.addColorStop(0.65, pr.a); fg.addColorStop(1, pr.c);
  ctx.save();
  ctx.shadowColor = pr.a; ctx.shadowBlur = 18 * glow;
  H.roundRect(ctx, padX + 8, trackY - trackH * 0.5, fillW, trackH, trackH * 0.5);
  ctx.fillStyle = fg;
  ctx.fill();
  ctx.restore();

  // Milestone nodes & labels
  for (let i = 0; i < 4; i++) {
    const frac = i / 3;
    const nx = padX + 8 + (barW - 16) * frac;
    const reached = prog >= frac - 0.005;
    const isCur = i === activeIdx;

    if (isCur) {
      const pulse = (st.t * 1.4) % 1;
      ctx.beginPath(); ctx.arc(nx, trackY, (12 + pulse * 20) * sc, 0, Math.PI * 2);
      ctx.strokeStyle = H.hexA(pr.a, (1 - pulse) * 0.75);
      ctx.lineWidth = 2.5; ctx.stroke();
    }
    ctx.beginPath(); ctx.arc(nx, trackY, (isCur ? 11 : 8) * sc, 0, Math.PI * 2);
    ctx.fillStyle = reached ? pr.c : "#1e293b";
    ctx.fill();
    ctx.strokeStyle = reached ? pr.a : "rgba(255,255,255,0.35)";
    ctx.lineWidth = 3 * sc; ctx.stroke();

    ctx.textAlign = i === 0 ? "left" : (i === 3 ? "right" : "center");
    ctx.font = (isCur ? "700 " : "500 ") + Math.round((portrait ? 20 : 21) * sc) + "px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = isCur ? "#ffffff" : (reached ? H.hexA(pr.c, 0.85) : "rgba(148,163,184,0.72)");
    ctx.fillText("0" + (i + 1) + " " + chaps[i], nx, trackY + 42 * sc);
  }
  ctx.textAlign = "left";
  ctx.restore();
}
""",
    },
]
