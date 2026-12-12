#!/usr/bin/env python3
"""Canvas2D Studio Specs 13..15 (Glass Lower Third, Audio Spectrum, Kinetic Data Chart)."""

from __future__ import annotations

SPECS_13_15: list[dict] = [
    {
        "id": "canvas_13",
        "filename": "canvas_13_毛玻璃动态字幕条生成器_GlassLowerThirdStudio.html",
        "title": "毛玻璃动态字幕条生成器",
        "subtitle": "Glass Lower-Third Studio · 广播级磨砂玻璃光泽入场字幕条",
        "default_aspect": "16:9",
        "default_bg": "studio",
        "modes": ["左下角经典", "居中宽幕", "右上角简讯", "双行胶囊"],
        "presets": [
            {"name": "冰川极光蓝", "a": "#38bdf8", "b": "#818cf8", "c": "#e0f2fe", "bg1": "#111e34", "bg2": "#090f1d"},
            {"name": "黑金典藏", "a": "#f5b942", "b": "#d97706", "c": "#fef3c7", "bg1": "#231a0d", "bg2": "#0e0a05"},
            {"name": "赛博霓虹紫", "a": "#c084fc", "b": "#f43f5e", "c": "#fae8ff", "bg1": "#221030", "bg2": "#0c0716"},
            {"name": "翡翠玉瓷绿", "a": "#34d399", "b": "#06b6d4", "c": "#d1fae5", "bg1": "#0c2520", "bg2": "#061110"},
        ],
        "texts": [
            {"key": "tag", "label": "顶部角标标签", "value": "VISUAL FEATURE · 01"},
            {"key": "title", "label": "主标题文字", "value": "下一代光影视觉引擎"},
            {"key": "sub", "label": "副标题说明", "value": "4K 60fps 实时渲染 · 动态玻璃质感包装模板"},
        ],
        "sliders": [
            {"key": "speed", "label": "动画速度 (Speed)", "min": 0.3, "max": 2.5, "step": 0.05, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "scale", "label": "字幕条缩放 (Scale)", "min": 0.65, "max": 1.45, "step": 0.02, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "glass", "label": "磨砂通透度 (Glass)", "min": 0.12, "max": 0.85, "step": 0.02, "value": 0.46, "decimals": 2, "unit": ""},
            {"key": "glow", "label": "光晕与扫光强度", "min": 0.2, "max": 2.0, "step": 0.05, "value": 1.15, "decimals": 2, "unit": ""},
            {"key": "radius", "label": "卡片圆角 (Radius)", "min": 4, "max": 44, "step": 1, "value": 22, "decimals": 0, "unit": "px"},
        ],
        "renderer_js": r"""
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const portrait = h > w;
  const sc = st.params.scale * (portrait ? 0.86 : 1.0);
  const cycle = 7.5;
  const ct = st.animT % cycle;
  const inP = H.easeOutExpo(H.clamp(ct / 1.05, 0, 1));
  const subP = H.easeOutCubic(H.clamp((ct - 0.22) / 0.85, 0, 1));
  const outP = ct > cycle - 0.85 ? H.easeInOutCubic((ct - (cycle - 0.85)) / 0.85) : 0;
  const vis = inP * (1 - outP);

  // Subtle ambient bokeh light behind glass when studio mode
  if (st.bgMode === "studio") {
    ctx.save();
    for (let i = 0; i < 6; i++) {
      const bx = w * (0.15 + 0.16 * i) + Math.sin(st.t * (0.4 + i * 0.1) + i) * 70;
      const by = h * (0.28 + 0.11 * (i % 3)) + Math.cos(st.t * 0.35 + i * 2) * 55;
      const br = (portrait ? 160 : 210) + (i % 3) * 65;
      const rg = ctx.createRadialGradient(bx, by, 0, bx, by, br);
      rg.addColorStop(0, H.hexA(i % 2 === 0 ? pr.a : pr.b, 0.22));
      rg.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = rg;
      ctx.beginPath(); ctx.arc(bx, by, br, 0, Math.PI * 2); ctx.fill();
    }
    // Fine reference grid
    ctx.strokeStyle = "rgba(255,255,255,0.035)";
    ctx.lineWidth = 1;
    const gs = 96;
    for (let x = gs; x < w; x += gs) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }
    for (let y = gs; y < h; y += gs) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }
    ctx.restore();
  }

  const tagTxt = (st.texts.tag || "VISUAL FEATURE").trim();
  const titleTxt = (st.texts.title || "动态视觉标题").trim();
  const subTxt = (st.texts.sub || "").trim();

  ctx.save();
  const titleSize = Math.round(52 * sc);
  const subSize = Math.round(24 * sc);
  const tagSize = Math.round(16 * sc);
  ctx.font = "700 " + titleSize + "px -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif";
  const tw = ctx.measureText(titleTxt).width;
  ctx.font = "500 " + subSize + "px -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif";
  const sw = ctx.measureText(subTxt).width;

  const padX = Math.round(44 * sc);
  const padY = Math.round(32 * sc);
  const barW = Math.round(10 * sc);
  const cardW = Math.min(w * 0.88, Math.max(460 * sc, Math.max(tw, sw) + padX * 2 + barW + 32 * sc));
  const cardH = Math.round((st.modeIdx === 3 ? 168 : 196) * sc);
  const rad = st.modeIdx === 3 ? cardH * 0.48 : st.params.radius * sc;

  let x = portrait ? (w - cardW) * 0.5 : 96;
  let y = portrait ? h * 0.72 : h - cardH - 110;
  if (st.modeIdx === 1) { x = (w - cardW) * 0.5; y = portrait ? h * 0.74 : h - cardH - 108; }
  else if (st.modeIdx === 2) { x = portrait ? (w - cardW) * 0.5 : w - cardW - 96; y = portrait ? 180 : 96; }
  else if (st.modeIdx === 3) { x = (w - cardW) * 0.5; y = portrait ? h * 0.76 : h - cardH - 115; }

  const slideX = (1 - inP) * -80 + outP * -50;
  ctx.globalAlpha = H.clamp(vis * 1.15, 0, 1);
  ctx.translate(slideX, 0);

  // Outer ambient glow behind glass card
  ctx.save();
  ctx.shadowColor = H.hexA(pr.a, 0.42 * st.params.glow);
  ctx.shadowBlur = 48 * st.params.glow;
  ctx.shadowOffsetY = 18;
  H.roundRect(ctx, x, y, cardW * H.lerp(0.25, 1, inP), cardH, rad);
  ctx.fillStyle = "rgba(10, 16, 28, " + H.clamp(0.32 + (1 - st.params.glass) * 0.55, 0.25, 0.90) + ")";
  ctx.fill();
  ctx.restore();

  // Clipped frosted glass surface
  const curW = cardW * H.lerp(0.25, 1, inP);
  ctx.save();
  H.roundRect(ctx, x, y, curW, cardH, rad);
  ctx.clip();

  // Frosted inner tint gradient
  const fg = ctx.createLinearGradient(x, y, x + cardW, y + cardH);
  fg.addColorStop(0, "rgba(255,255,255," + (0.16 * st.params.glass + 0.05) + ")");
  fg.addColorStop(0.48, H.hexA(pr.a, 0.14 * st.params.glass));
  fg.addColorStop(1, H.hexA(pr.b, 0.18 * st.params.glass));
  ctx.fillStyle = fg;
  ctx.fillRect(x, y, curW, cardH);

  // Micro horizontal glass reflection lines
  ctx.fillStyle = "rgba(255,255,255,0.03)";
  for (let ly = y + 6; ly < y + cardH; ly += 6) ctx.fillRect(x, ly, curW, 1);

  // Animated diagonal specular sweep glint
  const sweepPos = ((st.t * 0.55) % 2.4) - 0.7;
  const sx = x + sweepPos * cardW;
  const sg = ctx.createLinearGradient(sx - 90, y, sx + 120, y + cardH);
  sg.addColorStop(0, "rgba(255,255,255,0)");
  sg.addColorStop(0.5, "rgba(255,255,255," + (0.18 * st.params.glow) + ")");
  sg.addColorStop(1, "rgba(255,255,255,0)");
  ctx.fillStyle = sg;
  ctx.fillRect(x, y, curW, cardH);

  // Left vertical glowing accent pillar
  const pillarH = (cardH - padY * 1.4) * inP;
  const pillarX = x + Math.round(24 * sc);
  const pillarY = y + (cardH - pillarH) * 0.5;
  const pg = ctx.createLinearGradient(pillarX, pillarY, pillarX, pillarY + pillarH);
  pg.addColorStop(0, pr.c);
  pg.addColorStop(0.45, pr.a);
  pg.addColorStop(1, pr.b);
  ctx.save();
  ctx.shadowColor = pr.a;
  ctx.shadowBlur = 18 * st.params.glow;
  H.roundRect(ctx, pillarX, pillarY, barW, pillarH, barW * 0.5);
  ctx.fillStyle = pg;
  ctx.fill();
  ctx.restore();

  // Text content with staggered upward reveal
  const tx = pillarX + barW + Math.round(24 * sc);
  ctx.textBaseline = "alphabetic";

  // Tag pill
  if (tagTxt) {
    ctx.font = "700 " + tagSize + "px -apple-system, 'PingFang SC', sans-serif";
    const tagW = ctx.measureText(tagTxt).width + Math.round(24 * sc);
    const tagH = Math.round(28 * sc);
    const ty = y + Math.round(28 * sc) + (1 - subP) * 14;
    ctx.globalAlpha = H.clamp(vis * subP, 0, 1);
    H.roundRect(ctx, tx, ty, tagW, tagH, tagH * 0.5);
    ctx.fillStyle = H.hexA(pr.a, 0.24);
    ctx.fill();
    ctx.strokeStyle = H.hexA(pr.c, 0.55);
    ctx.lineWidth = 1.2;
    ctx.stroke();
    ctx.fillStyle = pr.c;
    ctx.fillText(tagTxt, tx + Math.round(12 * sc), ty + Math.round(19 * sc));
  }

  // Main title
  ctx.globalAlpha = H.clamp(vis * inP, 0, 1);
  ctx.font = "700 " + titleSize + "px -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif";
  ctx.fillStyle = "#ffffff";
  ctx.shadowColor = H.hexA(pr.a, 0.35 * st.params.glow);
  ctx.shadowBlur = 14;
  const titleY = y + Math.round((tagTxt ? 114 : 96) * sc) + (1 - inP) * 24;
  ctx.fillText(titleTxt, tx, titleY);

  // Subtitle
  if (subTxt) {
    ctx.shadowBlur = 0;
    ctx.globalAlpha = H.clamp(vis * subP * 0.88, 0, 1);
    ctx.font = "500 " + subSize + "px -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif";
    ctx.fillStyle = pr.c;
    ctx.fillText(subTxt, tx, titleY + Math.round(42 * sc) + (1 - subP) * 16);
  }
  ctx.restore();

  // Crisp glass rim highlight border
  H.roundRect(ctx, x, y, curW, cardH, rad);
  const bgStroke = ctx.createLinearGradient(x, y, x + curW, y + cardH);
  bgStroke.addColorStop(0, "rgba(255,255,255,0.62)");
  bgStroke.addColorStop(0.5, H.hexA(pr.a, 0.45));
  bgStroke.addColorStop(1, "rgba(255,255,255,0.18)");
  ctx.strokeStyle = bgStroke;
  ctx.lineWidth = 2 * sc;
  ctx.stroke();
  ctx.restore();
}
""",
    },
    {
        "id": "canvas_14",
        "filename": "canvas_14_音频可视化波形柱生成器_AudioSpectrumStudio.html",
        "title": "音频可视化波形柱生成器",
        "subtitle": "Audio Spectrum Studio · 支持导入 WAV/MP3 或内置合成节拍实时可视化",
        "default_aspect": "16:9",
        "default_bg": "studio",
        "hasAudio": True,
        "modes": ["镜像柱状频谱", "环形脉冲星环", "双层流体示波器", "LED矩阵频柱"],
        "presets": [
            {"name": "电音霓虹青紫", "a": "#22d3ee", "b": "#a855f7", "c": "#f0abfc", "bg1": "#15122b", "bg2": "#080814"},
            {"name": "赤金重低音", "a": "#fbbf24", "b": "#f43f5e", "c": "#fef08a", "bg1": "#241114", "bg2": "#0c0608"},
            {"name": "翡翠赛博绿", "a": "#10b981", "b": "#38bdf8", "c": "#a7f3d0", "bg1": "#0a201d", "bg2": "#040d0c"},
            {"name": "纯净白金极简", "a": "#f8fafc", "b": "#94a3b8", "c": "#ffffff", "bg1": "#181d27", "bg2": "#090c12"},
        ],
        "texts": [
            {"key": "title", "label": "音频曲目 / 频谱标题", "value": "SYNTHETIC PULSE · 60FPS SPECTRUM"},
        ],
        "sliders": [
            {"key": "speed", "label": "动画速率 (Speed)", "min": 0.4, "max": 2.2, "step": 0.05, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "bpm", "label": "模拟节拍 BPM", "min": 70, "max": 175, "step": 1, "value": 124, "decimals": 0, "unit": " BPM"},
            {"key": "gain", "label": "频谱灵敏度 (Gain)", "min": 0.4, "max": 2.2, "step": 0.05, "value": 1.2, "decimals": 2, "unit": "x"},
            {"key": "bars", "label": "柱体数量 (Bars)", "min": 24, "max": 64, "step": 4, "value": 48, "decimals": 0, "unit": ""},
            {"key": "glow", "label": "霓虹发光强度", "min": 0.0, "max": 2.2, "step": 0.05, "value": 1.25, "decimals": 2, "unit": ""},
        ],
        "renderer_js": r"""
const peaks14 = new Float32Array(64);
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const bins = st.audio.bins;
  const wave = st.audio.wave;
  const n = Math.round(st.params.bars);
  const gain = st.params.gain;
  const glow = st.params.glow;
  const bass = st.audio.bass;
  const cx = w * 0.5, cy = h * 0.5;
  const portrait = h > w;

  for (let i = 0; i < 64; i++) {
    const v = H.clamp(bins[i] * gain, 0, 1.15);
    peaks14[i] = Math.max(v, peaks14[i] - 0.012);
  }

  // Subtle bass pulse aura in studio mode
  if (st.bgMode === "studio") {
    const rg = ctx.createRadialGradient(cx, cy, 20, cx, cy, Math.max(w, h) * (0.35 + bass * 0.16));
    rg.addColorStop(0, H.hexA(pr.a, 0.22 * bass + 0.06));
    rg.addColorStop(0.5, H.hexA(pr.b, 0.10));
    rg.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = rg;
    ctx.fillRect(0, 0, w, h);
  }

  ctx.save();
  ctx.shadowColor = pr.a;
  ctx.shadowBlur = 22 * glow;

  if (st.modeIdx === 0 || st.modeIdx === 3) {
    // Mirrored Bars or LED Matrix Bars
    const spanW = w * (portrait ? 0.86 : 0.78);
    const startX = (w - spanW) * 0.5;
    const step = spanW / n;
    const bw = Math.max(4, step * 0.66);
    const maxH = h * (portrait ? 0.26 : 0.34);

    // Center horizon beam
    const hg = ctx.createLinearGradient(startX, cy, startX + spanW, cy);
    hg.addColorStop(0, "rgba(255,255,255,0)");
    hg.addColorStop(0.5, H.hexA(pr.c, 0.65));
    hg.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = hg;
    ctx.fillRect(startX, cy - 1.5, spanW, 3);

    for (let i = 0; i < n; i++) {
      const bi = Math.min(63, Math.floor((i / n) * 56));
      const v = H.clamp(bins[bi] * gain, 0.03, 1.0);
      const pk = H.clamp(peaks14[bi], 0.03, 1.05);
      const bh = v * maxH;
      const x = startX + i * step + (step - bw) * 0.5;
      const ratio = i / Math.max(1, n - 1);

      const g = ctx.createLinearGradient(x, cy - maxH, x, cy + maxH);
      g.addColorStop(0, pr.c);
      g.addColorStop(0.32, pr.a);
      g.addColorStop(0.5, pr.b);
      g.addColorStop(0.68, pr.a);
      g.addColorStop(1, pr.c);
      ctx.fillStyle = g;

      if (st.modeIdx === 0) {
        H.roundRect(ctx, x, cy - bh - 4, bw, bh, bw * 0.4);
        ctx.fill();
        ctx.globalAlpha = 0.45;
        H.roundRect(ctx, x, cy + 4, bw, bh * 0.68, bw * 0.4);
        ctx.fill();
        ctx.globalAlpha = 1;
        // Peak floating cap
        const py = cy - pk * maxH - 12;
        ctx.fillStyle = pr.c;
        H.roundRect(ctx, x, py, bw, 5, 2.5);
        ctx.fill();
      } else {
        // LED segmented matrix
        const segH = 12, gap = 5;
        const count = Math.max(1, Math.floor(bh / (segH + gap)));
        for (let s = 0; s < count; s++) {
          const sy = cy - 6 - (s + 1) * (segH + gap);
          ctx.fillStyle = s > count - 2 ? pr.c : (s / 18 > 0.5 ? pr.a : pr.b);
          H.roundRect(ctx, x, sy, bw, segH, 3);
          ctx.fill();
          ctx.globalAlpha = 0.32;
          H.roundRect(ctx, x, cy + 6 + s * (segH + gap) * 0.65, bw, segH * 0.65, 2);
          ctx.fill();
          ctx.globalAlpha = 1;
        }
      }
      if (ratio < -1) break;
    }
  } else if (st.modeIdx === 1) {
    // Circular Radial Star Ring
    const baseR = Math.min(w, h) * (portrait ? 0.22 : 0.24) * (1 + bass * 0.08);
    // Expanding shockwaves
    for (let r = 0; r < 3; r++) {
      const rp = (st.t * 0.55 + r * 0.33) % 1;
      ctx.beginPath();
      ctx.arc(cx, cy, baseR * (1.05 + rp * 1.15), 0, Math.PI * 2);
      ctx.strokeStyle = H.hexA(pr.a, (1 - rp) * 0.32 * (0.4 + bass));
      ctx.lineWidth = 2.5;
      ctx.stroke();
    }
    for (let i = 0; i < n; i++) {
      const ang = (i / n) * Math.PI * 2 - Math.PI * 0.5 + st.t * 0.12;
      const bi = Math.min(63, Math.floor((Math.abs((i % (n / 2)) - n / 4) / (n / 4)) * 52));
      const v = H.clamp(bins[bi] * gain, 0.04, 1.0);
      const len = v * Math.min(w, h) * 0.21;
      const x1 = cx + Math.cos(ang) * baseR;
      const y1 = cy + Math.sin(ang) * baseR;
      const x2 = cx + Math.cos(ang) * (baseR + len);
      const y2 = cy + Math.sin(ang) * (baseR + len);
      const lg = ctx.createLinearGradient(x1, y1, x2, y2);
      lg.addColorStop(0, pr.b); lg.addColorStop(0.65, pr.a); lg.addColorStop(1, pr.c);
      ctx.strokeStyle = lg;
      ctx.lineWidth = Math.max(4, (2 * Math.PI * baseR / n) * 0.55);
      ctx.lineCap = "round";
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    }
    // Inner luminous core ring
    ctx.beginPath();
    ctx.arc(cx, cy, baseR * 0.90, 0, Math.PI * 2);
    ctx.strokeStyle = H.hexA(pr.c, 0.72);
    ctx.lineWidth = 3;
    ctx.stroke();
  } else {
    // Dual Layered Fluid Oscilloscope
    const spanW = w * 0.84, sx = (w - spanW) * 0.5, amp = h * 0.24 * gain;
    for (let layer = 0; layer < 3; layer++) {
      ctx.beginPath();
      for (let i = 0; i < 128; i++) {
        const u = i / 127;
        const env = Math.sin(u * Math.PI);
        const wv = wave[i] * (1 - layer * 0.22) + Math.sin(u * 12 + st.t * (3 + layer)) * 0.08 * (0.4 + bass);
        const px = sx + u * spanW;
        const py = cy + wv * amp * env;
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.strokeStyle = layer === 0 ? pr.c : (layer === 1 ? pr.a : pr.b);
      ctx.lineWidth = layer === 0 ? 5 : (layer === 1 ? 3.5 : 2.2);
      ctx.stroke();
    }
  }
  ctx.restore();

  // Subtle title + dB meter HUD footer
  const label = (st.texts.title || "").trim();
  if (label) {
    ctx.save();
    ctx.textAlign = "center";
    ctx.font = "700 " + (portrait ? 26 : 24) + "px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = H.hexA(pr.c, 0.9);
    ctx.fillText(label, cx, h - (portrait ? 150 : 72));
    ctx.font = "500 15px monospace";
    ctx.fillStyle = H.hexA(pr.a, 0.75);
    const srcText = st.audio.usingFile ? ("FILE: " + st.audio.fileName) : ("SYNTH BEAT · " + Math.round(st.params.bpm) + " BPM");
    ctx.fillText(srcText + "  |  LEVEL " + Math.round(st.audio.level * 100) + "%", cx, h - (portrait ? 114 : 42));
    ctx.restore();
  }
}
""",
    },
    {
        "id": "canvas_15",
        "filename": "canvas_15_动态数据对比柱环图生成器_KineticDataChartStudio.html",
        "title": "动态数据对比柱环图生成器",
        "subtitle": "Kinetic Data Chart Studio · 广播级动效数据柱图与多环仪表盘",
        "default_aspect": "16:9",
        "default_bg": "studio",
        "modes": ["柱环联动双视图", "极简横条榜单", "同心光环仪表"],
        "presets": [
            {"name": "金融科技蓝青", "a": "#38bdf8", "b": "#6366f1", "c": "#2dd4bf", "bg1": "#111b2e", "bg2": "#070b15"},
            {"name": "尊享黑金财报", "a": "#fbbf24", "b": "#f59e0b", "c": "#fde68a", "bg1": "#21190c", "bg2": "#0b0804"},
            {"name": "珊瑚霓虹增长", "a": "#fb7185", "b": "#c084fc", "c": "#38bdf8", "bg1": "#231024", "bg2": "#0b0610"},
            {"name": "清翠生态指标", "a": "#34d399", "b": "#10b981", "c": "#a7f3d0", "bg1": "#0c221d", "bg2": "#050f0d"},
        ],
        "texts": [
            {"key": "title", "label": "图表主标题", "value": "2026 核心指标季度增长对比"},
            {"key": "sub", "label": "数据来源 / 副标题", "value": "QUARTERLY PERFORMANCE METRICS · INDEX (%)"},
            {"key": "labels", "label": "4项标签（逗号分隔）", "value": "渲染效率,画质保真,吞吐算力,交互响应"},
        ],
        "sliders": [
            {"key": "speed", "label": "动效速度 (Speed)", "min": 0.4, "max": 2.2, "step": 0.05, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "v1", "label": "指标 1 数值", "min": 10, "max": 100, "step": 1, "value": 92, "decimals": 0, "unit": "%"},
            {"key": "v2", "label": "指标 2 数值", "min": 10, "max": 100, "step": 1, "value": 84, "decimals": 0, "unit": "%"},
            {"key": "v3", "label": "指标 3 数值", "min": 10, "max": 100, "step": 1, "value": 76, "decimals": 0, "unit": "%"},
            {"key": "v4", "label": "指标 4 数值", "min": 10, "max": 100, "step": 1, "value": 68, "decimals": 0, "unit": "%"},
        ],
        "renderer_js": r"""
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const portrait = h > w;
  const vals = [st.params.v1, st.params.v2, st.params.v3, st.params.v4];
  const rawLabels = (st.texts.labels || "指标A,指标B,指标C,指标D").split(/[,，]/).map(function(s){return s.trim();});
  const labels = [0,1,2,3].map(function(i){ return rawLabels[i] || ("项目 0" + (i + 1)); });
  const cols = [pr.a, pr.c, pr.b, "#f8fafc"];

  const cycle = 8.0;
  const ct = st.animT % cycle;
  const headerP = H.easeOutCubic(H.clamp(ct / 0.7, 0, 1));
  const outP = ct > cycle - 0.65 ? H.easeInOutCubic((ct - (cycle - 0.65)) / 0.65) : 0;
  const fade = 1 - outP * 0.95;

  ctx.save();
  ctx.globalAlpha = fade;

  // Header
  const padX = portrait ? 78 : 110;
  const topY = portrait ? 140 : 96;
  ctx.fillStyle = "#ffffff";
  ctx.font = "700 " + (portrait ? 50 : 54) + "px -apple-system, 'PingFang SC', sans-serif";
  ctx.fillText(st.texts.title || "数据增长对比", padX, topY + (1 - headerP) * 20);
  ctx.fillStyle = H.hexA(pr.c, 0.78);
  ctx.font = "500 " + (portrait ? 22 : 21) + "px monospace, 'PingFang SC'";
  ctx.fillText(st.texts.sub || "", padX, topY + 42 + (1 - headerP) * 14);
  ctx.fillStyle = H.hexA(pr.a, 0.45);
  ctx.fillRect(padX, topY + 62, (w - padX * 2) * headerP, 2);

  function drawBars(bx, by, bw, bh) {
    const rowH = bh / 4;
    for (let i = 0; i < 4; i++) {
      const p = H.easeOutExpo(H.clamp((ct - 0.15 - i * 0.12) / 1.15, 0, 1));
      const ry = by + i * rowH;
      const barH = Math.min(46, rowH * 0.36);
      const trackY = ry + rowH * 0.45;
      const curVal = vals[i] * p;

      ctx.font = "600 " + (portrait ? 28 : 26) + "px -apple-system, 'PingFang SC', sans-serif";
      ctx.fillStyle = "rgba(255,255,255,0.92)";
      ctx.textAlign = "left";
      ctx.fillText("0" + (i + 1) + "  " + labels[i], bx, trackY - 16);

      ctx.textAlign = "right";
      ctx.font = "700 " + (portrait ? 34 : 32) + "px monospace, sans-serif";
      ctx.fillStyle = cols[i];
      ctx.fillText(Math.round(curVal) + "%", bx + bw, trackY - 14);
      ctx.textAlign = "left";

      // Track
      H.roundRect(ctx, bx, trackY, bw, barH, barH * 0.5);
      ctx.fillStyle = "rgba(255,255,255,0.08)";
      ctx.fill();

      // Fill bar
      const fillW = Math.max(barH, bw * (curVal / 100));
      const g = ctx.createLinearGradient(bx, trackY, bx + fillW, trackY);
      g.addColorStop(0, H.hexA(cols[i], 0.55));
      g.addColorStop(1, cols[i]);
      ctx.save();
      ctx.shadowColor = cols[i];
      ctx.shadowBlur = 18;
      H.roundRect(ctx, bx, trackY, fillW, barH, barH * 0.5);
      ctx.fillStyle = g;
      ctx.fill();
      ctx.restore();

      // Glowing end dot
      ctx.beginPath();
      ctx.arc(bx + fillW - barH * 0.5, trackY + barH * 0.5, barH * 0.28, 0, Math.PI * 2);
      ctx.fillStyle = "#ffffff";
      ctx.fill();
    }
  }

  function drawRings(rcx, rcy, maxR) {
    const avg = (vals[0] + vals[1] + vals[2] + vals[3]) * 0.25;
    const avgP = H.easeOutExpo(H.clamp((ct - 0.2) / 1.3, 0, 1));
    const sw = maxR * 0.115;
    const gap = sw * 1.48;

    for (let i = 0; i < 4; i++) {
      const p = H.easeOutExpo(H.clamp((ct - 0.18 - i * 0.1) / 1.2, 0, 1));
      const r = maxR - i * gap;
      ctx.beginPath();
      ctx.arc(rcx, rcy, r, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(255,255,255,0.08)";
      ctx.lineWidth = sw;
      ctx.stroke();

      const startA = -Math.PI * 0.5;
      const endA = startA + Math.PI * 2 * (vals[i] / 100) * p;
      ctx.save();
      ctx.shadowColor = cols[i];
      ctx.shadowBlur = 16;
      ctx.beginPath();
      ctx.arc(rcx, rcy, r, startA, endA);
      ctx.strokeStyle = cols[i];
      ctx.lineWidth = sw;
      ctx.lineCap = "round";
      ctx.stroke();
      ctx.restore();
    }
    // Center KPI readout
    ctx.textAlign = "center";
    ctx.fillStyle = "#ffffff";
    ctx.font = "700 " + Math.round(maxR * 0.34) + "px monospace, sans-serif";
    ctx.fillText(Math.round(avg * avgP) + "%", rcx, rcy + maxR * 0.08);
    ctx.fillStyle = H.hexA(pr.c, 0.8);
    ctx.font = "600 " + Math.round(maxR * 0.095) + "px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillText("综合均值 INDEX", rcx, rcy + maxR * 0.24);
    ctx.textAlign = "left";
  }

  if (st.modeIdx === 1) {
    drawBars(padX, topY + 125, w - padX * 2, h - topY - 230);
  } else if (st.modeIdx === 2) {
    drawRings(w * 0.5, (h + topY) * 0.52, Math.min(w, h) * (portrait ? 0.36 : 0.34));
  } else {
    if (portrait) {
      drawRings(w * 0.5, topY + 410, 265);
      drawBars(padX, topY + 750, w - padX * 2, h - topY - 860);
    } else {
      const barW = (w - padX * 2) * 0.54;
      drawBars(padX, topY + 135, barW, h - topY - 220);
      drawRings(padX + barW + (w - padX * 2 - barW) * 0.55, topY + (h - topY) * 0.50, 260);
    }
  }
  ctx.restore();
}
""",
    },
]
