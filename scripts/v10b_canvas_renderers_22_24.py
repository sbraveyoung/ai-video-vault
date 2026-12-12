#!/usr/bin/env python3
"""Canvas2D Studio Specs 22..24 (35mm Film Strip Carousel, Golden Bokeh Card, Minimal Kinetic Title)."""

from __future__ import annotations

SPECS_22_24: list[dict] = [
    {
        "id": "canvas_22",
        "filename": "canvas_22_35mm胶片齿孔滚动条_FilmStripCarouselStudio.html",
        "title": "35mm胶片齿孔滚动条",
        "subtitle": "35mm Film Strip Carousel Studio · 复古胶片齿孔卷轴、柯达边码与漏光滚动条",
        "default_aspect": "16:9",
        "default_bg": "studio",
        "modes": ["横向胶片滚动带", "竖向胶片放映卷", "斜切动态胶片双轨"],
        "presets": [
            {"name": "柯达 500T 琥珀", "a": "#f59e0b", "b": "#ef4444", "c": "#fde68a", "bg1": "#231910", "bg2": "#0d0905"},
            {"name": "富士青蓝电影卷", "a": "#22d3ee", "b": "#0284c7", "c": "#e0f2fe", "bg1": "#0e1d29", "bg2": "#050b12"},
            {"name": "银盐黑白经典", "a": "#e2e8f0", "b": "#64748b", "c": "#ffffff", "bg1": "#1c1f24", "bg2": "#090b0d"},
            {"name": "绿幕帧内抠像卷", "a": "#22c55e", "b": "#16a34a", "c": "#bbf7d0", "bg1": "#0c1411", "bg2": "#050908"},
        ],
        "texts": [
            {"key": "stock", "label": "胶片边码印记", "value": "35MM SAFETY FILM · 500T · CINE"},
        ],
        "sliders": [
            {"key": "speed", "label": "走片速度 (Speed)", "min": -2.5, "max": 2.5, "step": 0.05, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "leak", "label": "胶片漏光光晕", "min": 0.0, "max": 2.0, "step": 0.05, "value": 1.0, "decimals": 2, "unit": ""},
            {"key": "grain", "label": "颗粒与划痕质感", "min": 0.0, "max": 2.0, "step": 0.05, "value": 0.9, "decimals": 2, "unit": ""},
            {"key": "scale", "label": "胶片带宽度缩放", "min": 0.65, "max": 1.35, "step": 0.02, "value": 1.0, "decimals": 2, "unit": "x"},
        ],
        "renderer_js": r"""
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const portrait = h > w;
  const cx = w * 0.5, cy = h * 0.5;
  const sc = st.params.scale;
  const isGreen = st.presetIdx === 3;
  const stockTxt = (st.texts.stock || "35MM SAFETY FILM").trim();

  function drawStrip(stripLen, stripH, offsetPx, framePrefix) {
    const railH = Math.round(stripH * 0.145);
    const frameW = Math.round(stripH * 1.18);
    const frameGap = Math.round(stripH * 0.075);
    const unit = frameW + frameGap;

    // Celluloid dark body
    ctx.fillStyle = "#0a0a0d";
    ctx.fillRect(-stripLen * 0.5, -stripH * 0.5, stripLen, stripH);
    ctx.strokeStyle = "rgba(255,255,255,0.16)";
    ctx.lineWidth = 2;
    ctx.strokeRect(-stripLen * 0.5, -stripH * 0.5, stripLen, stripH);

    // Sprocket holes along top & bottom rails
    const holeStep = Math.round(stripH * 0.145);
    const holeW = Math.round(holeStep * 0.50);
    const holeH = Math.round(railH * 0.56);
    const hOff = ((offsetPx % holeStep) + holeStep) % holeStep;
    ctx.fillStyle = st.bgMode === "green" ? "#00b140" : "#181d29";
    for (let x = -stripLen * 0.5 - holeStep + hOff; x < stripLen * 0.5 + holeStep; x += holeStep) {
      H.roundRect(ctx, x, -stripH * 0.5 + (railH - holeH) * 0.5, holeW, holeH, 5); ctx.fill();
      H.roundRect(ctx, x, stripH * 0.5 - railH + (railH - holeH) * 0.5, holeW, holeH, 5); ctx.fill();
    }

    // Film frames scrolling
    const fOff = ((offsetPx % unit) + unit) % unit;
    const baseIdx = Math.floor(offsetPx / unit);
    const innerH = stripH - railH * 2 - 26;
    const fy = -innerH * 0.5;
    let k = -3;
    for (let x = -stripLen * 0.5 - unit * 2 + fOff; x < stripLen * 0.5 + unit; x += unit) {
      const fNum = Math.abs(baseIdx - k) % 99 + 1;
      k++;
      ctx.save();
      H.roundRect(ctx, x, fy, frameW, innerH, 8);
      ctx.clip();
      if (isGreen) {
        ctx.fillStyle = "#00b140";
        ctx.fillRect(x, fy, frameW, innerH);
      } else {
        const g = ctx.createLinearGradient(x, fy, x + frameW, fy + innerH);
        const phase = fNum * 1.15;
        g.addColorStop(0, fNum % 2 ? H.hexA(pr.a, 0.34) : H.hexA(pr.b, 0.36));
        g.addColorStop(0.55, "#111520");
        g.addColorStop(1, fNum % 3 === 0 ? H.hexA(pr.c, 0.25) : H.hexA(pr.a, 0.22));
        ctx.fillStyle = g;
        ctx.fillRect(x, fy, frameW, innerH);

        // Abstract cinema bokeh orbs inside each plate
        for (let b = 0; b < 3; b++) {
          const bx = x + frameW * (0.2 + 0.3 * b + 0.08 * Math.sin(st.t + phase + b));
          const by = fy + innerH * (0.3 + 0.22 * ((b + fNum) % 3));
          const br = innerH * (0.18 + 0.1 * ((b + fNum) % 2));
          const og = ctx.createRadialGradient(bx, by, 0, bx, by, br);
          og.addColorStop(0, H.hexA(b === 0 ? pr.c : pr.a, 0.48));
          og.addColorStop(1, "rgba(0,0,0,0)");
          ctx.fillStyle = og;
          ctx.beginPath(); ctx.arc(bx, by, br, 0, Math.PI * 2); ctx.fill();
        }
        // Subtle 2.39:1 cinema guide inside plate
        ctx.strokeStyle = "rgba(255,255,255,0.16)";
        ctx.lineWidth = 1.2;
        ctx.strokeRect(x + 14, fy + 14, frameW - 28, innerH - 28);
      }
      ctx.restore();

      // Kodak orange/gold edge code markings
      ctx.fillStyle = H.hexA(pr.a, 0.85);
      ctx.font = "700 " + Math.max(11, Math.round(stripH * 0.032)) + "px monospace";
      ctx.fillText(stockTxt + "   ▶ " + framePrefix + String(fNum).padStart(2, "0") + "A", x + 8, -stripH * 0.5 + railH + 14);
      ctx.fillText("FRAME " + String(fNum).padStart(2, "0") + "  ·  24/60FPS", x + 8, stripH * 0.5 - railH - 4);
    }
  }

  const scrollPx = st.t * 260;
  ctx.save();
  if (st.modeIdx === 0) {
    ctx.translate(cx, cy);
    drawStrip(w + 180, Math.min(h * 0.62, 520) * sc, scrollPx, "A");
  } else if (st.modeIdx === 1) {
    ctx.translate(cx, cy);
    ctx.rotate(Math.PI * 0.5);
    drawStrip(h + 220, Math.min(w * 0.72, 540) * sc, scrollPx, "V");
  } else {
    ctx.save();
    ctx.translate(cx, cy - (portrait ? 260 : 185) * sc);
    ctx.rotate(-0.14);
    drawStrip(Math.max(w, h) * 1.45, (portrait ? 340 : 310) * sc, scrollPx, "L");
    ctx.restore();
    ctx.save();
    ctx.translate(cx, cy + (portrait ? 260 : 185) * sc);
    ctx.rotate(-0.14);
    drawStrip(Math.max(w, h) * 1.45, (portrait ? 340 : 310) * sc, -scrollPx * 1.15, "R");
    ctx.restore();
  }
  ctx.restore();

  // Warm analog film light leaks overlay
  if (st.params.leak > 0.02) {
    ctx.save();
    ctx.globalCompositeOperation = "screen";
    const lx = w * (0.2 + 0.6 * (0.5 + 0.5 * Math.sin(st.t * 0.65)));
    const ly = h * (0.3 + 0.4 * (0.5 + 0.5 * Math.cos(st.t * 0.45)));
    const lr = Math.max(w, h) * 0.42;
    const lg = ctx.createRadialGradient(lx, ly, 0, lx, ly, lr);
    lg.addColorStop(0, H.hexA(pr.a, 0.24 * st.params.leak));
    lg.addColorStop(0.5, H.hexA(pr.b, 0.14 * st.params.leak));
    lg.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = lg;
    ctx.fillRect(0, 0, w, h);
    ctx.restore();
  }

  // Subtle dust specks
  if (st.params.grain > 0.05) {
    const fSeed = Math.floor(st.t * 24);
    ctx.fillStyle = "rgba(255,255,255," + (0.14 * st.params.grain) + ")";
    for (let i = 0; i < Math.round(24 * st.params.grain); i++) {
      ctx.fillRect(H.hash(fSeed * 9.3 + i * 5.7) * w, H.hash(fSeed * 19.7 + i * 3.1) * h, 2, 2);
    }
  }
}
""",
    },
    {
        "id": "canvas_23",
        "filename": "canvas_23_鎏金散景粒子卡片生成器_GoldenBokehCardStudio.html",
        "title": "鎏金散景粒子卡片生成器",
        "subtitle": "Golden Bokeh Particle Card Studio · 奢华黑金焦外散景光斑与烫金流光卡片",
        "default_aspect": "9:16",
        "default_bg": "studio",
        "modes": ["鎏金双线荣誉卡片", "无边框全屏金尘片头", "菱形徽章典藏卡"],
        "presets": [
            {"name": "黑金鎏光盛典", "a": "#fbbf24", "b": "#d97706", "c": "#fef3c7", "bg1": "#221809", "bg2": "#0a0703"},
            {"name": "玫瑰香槟高定", "a": "#fda4af", "b": "#f59e0b", "c": "#fff1f2", "bg1": "#261219", "bg2": "#0d0608"},
            {"name": "翡翠流金典藏", "a": "#34d399", "b": "#fbbf24", "c": "#ecfdf5", "bg1": "#0c221b", "bg2": "#040d0a"},
            {"name": "极夜星钻银蓝", "a": "#93c5fd", "b": "#c084fc", "c": "#f8fafc", "bg1": "#11182c", "bg2": "#050811"},
        ],
        "texts": [
            {"key": "eyebrow", "label": "顶部荣誉眉标", "value": "ANNUAL GALA · PRESTIGE EDITION"},
            {"key": "title", "label": "鎏金主标题", "value": "璀璨盛典之夜"},
            {"key": "sub", "label": "烫金副标题", "value": "LIGHT · GOLD · CINEMA AESTHETICS"},
        ],
        "sliders": [
            {"key": "speed", "label": "漂浮速度 (Speed)", "min": 0.2, "max": 2.2, "step": 0.05, "value": 0.9, "decimals": 2, "unit": "x"},
            {"key": "bokeh", "label": "散景光斑数量", "min": 12, "max": 60, "step": 2, "value": 34, "decimals": 0, "unit": ""},
            {"key": "dust", "label": "金粉星尘密度", "min": 20, "max": 140, "step": 5, "value": 85, "decimals": 0, "unit": ""},
            {"key": "shimmer", "label": "流金辉光强度", "min": 0.3, "max": 2.0, "step": 0.05, "value": 1.2, "decimals": 2, "unit": ""},
        ],
        "renderer_js": r"""
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const portrait = h > w;
  const cx = w * 0.5, cy = h * 0.5;
  const t = st.t;
  const sh = st.params.shimmer;
  const inP = H.easeOutExpo(H.clamp(st.animT / 1.35, 0, 1));

  // Multi-depth soft lens bokeh orbs (circular + hexagonal aperture)
  ctx.save();
  ctx.globalCompositeOperation = "screen";
  const bCount = Math.round(st.params.bokeh);
  for (let i = 0; i < bCount; i++) {
    const depth = 0.35 + H.hash(i * 11.7) * 0.95;
    const bx = ((H.hash(i * 23.1) + Math.sin(t * 0.18 * depth + i) * 0.06 + 10) % 1) * w;
    const by = ((H.hash(i * 41.3) - t * 0.032 * depth + 10) % 1) * h;
    const rad = (24 + H.hash(i * 7.9) * (portrait ? 78 : 96)) * depth;
    const tw = 0.45 + 0.55 * Math.sin(t * (1.2 + depth) + i * 2.1);
    const col = i % 3 === 0 ? pr.c : (i % 3 === 1 ? pr.a : pr.b);

    const rg = ctx.createRadialGradient(bx, by, rad * 0.12, bx, by, rad);
    rg.addColorStop(0, H.hexA(col, 0.10 * tw * sh));
    rg.addColorStop(0.76, H.hexA(col, 0.22 * tw * sh));
    rg.addColorStop(0.94, H.hexA(pr.c, 0.30 * tw * sh));
    rg.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = rg;
    ctx.beginPath();
    if (i % 4 === 0) {
      for (let s = 0; s < 6; s++) {
        const a = (s / 6) * Math.PI * 2 + t * 0.08;
        const px = bx + Math.cos(a) * rad, py = by + Math.sin(a) * rad;
        if (s === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.closePath();
    } else {
      ctx.arc(bx, by, rad, 0, Math.PI * 2);
    }
    ctx.fill();
  }

  // Shimmering rising gold-leaf sparkles
  const dCount = Math.round(st.params.dust);
  for (let i = 0; i < dCount; i++) {
    const px = ((H.hash(i * 19.7) + Math.sin(t * 0.4 + i) * 0.03 + 10) % 1) * w;
    const py = ((H.hash(i * 37.1) - t * (0.04 + H.hash(i * 5.3) * 0.07) + 10) % 1) * h;
    const tw = Math.pow(0.5 + 0.5 * Math.sin(t * 4.2 + i * 3.7), 2);
    const r = 1.5 + H.hash(i * 13.3) * 3.8;
    ctx.fillStyle = H.hexA(i % 2 ? pr.c : pr.a, (0.25 + 0.75 * tw) * sh);
    ctx.beginPath(); ctx.arc(px, py, r, 0, Math.PI * 2); ctx.fill();
    if (tw > 0.72 && i % 5 === 0) {
      // 4-point star glint
      ctx.strokeStyle = H.hexA(pr.c, 0.85 * tw);
      ctx.lineWidth = 1.4;
      const sl = r * 4.5;
      ctx.beginPath();
      ctx.moveTo(px - sl, py); ctx.lineTo(px + sl, py);
      ctx.moveTo(px, py - sl); ctx.lineTo(px, py + sl);
      ctx.stroke();
    }
  }
  ctx.restore();

  // Foil card frame (mode 0 & 2)
  const cardW = portrait ? w * 0.84 : w * 0.66;
  const cardH = portrait ? h * 0.56 : h * 0.62;
  const x = cx - cardW * 0.5, y = cy - cardH * 0.5;
  const foilG = ctx.createLinearGradient(x, y, x + cardW, y + cardH);
  const sPos = (t * 0.35) % 1;
  foilG.addColorStop(0, pr.b);
  foilG.addColorStop(H.clamp(sPos * 0.85, 0.05, 0.88), pr.c);
  foilG.addColorStop(H.clamp(sPos * 0.85 + 0.12, 0.15, 0.96), pr.a);
  foilG.addColorStop(1, pr.b);

  ctx.save();
  ctx.globalAlpha = inP;
  if (st.modeIdx === 0) {
    H.roundRect(ctx, x, y, cardW, cardH, 22);
    ctx.fillStyle = "rgba(8, 8, 12, 0.56)";
    ctx.fill();
    ctx.shadowColor = pr.a; ctx.shadowBlur = 24 * sh;
    ctx.strokeStyle = foilG; ctx.lineWidth = 3.2; ctx.stroke();
    ctx.shadowBlur = 0;
    H.roundRect(ctx, x + 16, y + 16, cardW - 32, cardH - 32, 14);
    ctx.strokeStyle = H.hexA(pr.c, 0.45); ctx.lineWidth = 1.4; ctx.stroke();
  } else if (st.modeIdx === 2) {
    const dR = Math.min(w, h) * (portrait ? 0.40 : 0.42);
    ctx.save();
    ctx.translate(cx, cy);
    ctx.beginPath();
    ctx.moveTo(0, -dR); ctx.lineTo(dR, 0); ctx.lineTo(0, dR); ctx.lineTo(-dR, 0); ctx.closePath();
    ctx.fillStyle = "rgba(8, 8, 12, 0.60)"; ctx.fill();
    ctx.shadowColor = pr.a; ctx.shadowBlur = 28 * sh;
    ctx.strokeStyle = foilG; ctx.lineWidth = 4; ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(0, -dR * 0.90); ctx.lineTo(dR * 0.90, 0); ctx.lineTo(0, dR * 0.90); ctx.lineTo(-dR * 0.90, 0); ctx.closePath();
    ctx.strokeStyle = H.hexA(pr.c, 0.45); ctx.lineWidth = 1.5; ctx.stroke();
    ctx.restore();
  }

  // Ornamental divider & embossed metallic title typography
  ctx.textAlign = "center";
  const eye = (st.texts.eyebrow || "").trim();
  const title = (st.texts.title || "璀璨盛典之夜").trim();
  const sub = (st.texts.sub || "").trim();

  if (eye) {
    ctx.font = "600 " + (portrait ? 22 : 21) + "px monospace, 'PingFang SC'";
    ctx.fillStyle = H.hexA(pr.c, 0.88);
    ctx.fillText(eye, cx, cy - (portrait ? 112 : 104) + (1 - inP) * 18);
  }
  // Filigree diamond divider
  const divW = portrait ? 240 : 320;
  ctx.strokeStyle = foilG; ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(cx - divW, cy - 68); ctx.lineTo(cx - 18, cy - 68);
  ctx.moveTo(cx + 18, cy - 68); ctx.lineTo(cx + divW, cy - 68);
  ctx.stroke();
  ctx.fillStyle = pr.c;
  ctx.beginPath();
  ctx.moveTo(cx, cy - 77); ctx.lineTo(cx + 9, cy - 68); ctx.lineTo(cx, cy - 59); ctx.lineTo(cx - 9, cy - 68); ctx.closePath();
  ctx.fill();

  // Main embossed foil headline
  const tSize = Math.round(portrait ? 82 : 96);
  ctx.font = "700 " + tSize + "px 'Songti SC', 'PingFang SC', Georgia, serif";
  ctx.shadowColor = H.hexA(pr.a, 0.55 * sh); ctx.shadowBlur = 26;
  ctx.fillStyle = foilG;
  ctx.fillText(title, cx, cy + 32 + (1 - inP) * 28);

  if (sub) {
    ctx.shadowBlur = 0;
    ctx.font = "500 " + (portrait ? 24 : 23) + "px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillStyle = H.hexA(pr.c, 0.84);
    ctx.fillText(sub, cx, cy + 104 + (1 - inP) * 20);
  }
  ctx.restore();
}
""",
    },
    {
        "id": "canvas_24",
        "filename": "canvas_24_极简动态排版占位片头_MinimalKineticTitleStudio.html",
        "title": "极简动态排版占位片头",
        "subtitle": "Minimal Kinetic Typography Studio · 瑞士网格极简遮罩弹入与几何线条片头",
        "default_aspect": "16:9",
        "default_bg": "studio",
        "modes": ["遮罩上浮 Reveal", "逐字弹性 Stagger", "双行对撞 Split", "极简杂志居中"],
        "presets": [
            {"name": "瑞士纯白极夜", "a": "#f8fafc", "b": "#38bdf8", "c": "#cbd5e1", "bg1": "#151922", "bg2": "#090b10"},
            {"name": "国际橙先锋排版", "a": "#ff5722", "b": "#fbbf24", "c": "#fff7ed", "bg1": "#1c1310", "bg2": "#0a0807"},
            {"name": "酸性荧光莱姆", "a": "#a3e635", "b": "#22d3ee", "c": "#f7fee7", "bg1": "#131c0d", "bg2": "#070b06"},
            {"name": "建筑灰金高定", "a": "#e5c07b", "b": "#94a3b8", "c": "#f8fafc", "bg1": "#1a1815", "bg2": "#0b0a09"},
        ],
        "texts": [
            {"key": "tag", "label": "顶部编号 / 刊号", "value": "ISSUE 01 // MOTION SYSTEM"},
            {"key": "line1", "label": "主标题第一行", "value": "DESIGN IN"},
            {"key": "line2", "label": "主标题第二行", "value": "PURE MOTION"},
            {"key": "foot", "label": "底部注释短句", "value": "MINIMAL KINETIC EDITORIAL TEMPLATE · 60FPS"},
        ],
        "sliders": [
            {"key": "speed", "label": "排版动画速度", "min": 0.4, "max": 2.4, "step": 0.05, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "scale", "label": "字体视觉比例", "min": 0.65, "max": 1.45, "step": 0.02, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "grid", "label": "建筑辅助网格浓度", "min": 0.0, "max": 1.0, "step": 0.05, "value": 0.45, "decimals": 2, "unit": ""},
            {"key": "tracking", "label": "字母字距微调", "min": -2, "max": 24, "step": 1, "value": 6, "decimals": 0, "unit": "px"},
        ],
        "renderer_js": r"""
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const portrait = h > w;
  const cx = w * 0.5, cy = h * 0.5;
  const sc = st.params.scale;
  const cycle = 6.8, ct = st.animT % cycle;
  const outP = ct > cycle - 0.75 ? H.easeInOutCubic((ct - (cycle - 0.75)) / 0.75) : 0;
  const vis = 1 - outP;

  // Architectural Swiss hairline grid
  if (st.params.grid > 0.01 && st.bgMode !== "alpha") {
    ctx.save();
    ctx.strokeStyle = "rgba(255,255,255," + (0.09 * st.params.grid) + ")";
    ctx.lineWidth = 1;
    const cols = portrait ? 6 : 12;
    const rows = portrait ? 12 : 6;
    for (let i = 1; i < cols; i++) {
      const gx = (w / cols) * i;
      ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, h); ctx.stroke();
    }
    for (let j = 1; j < rows; j++) {
      const gy = (h / rows) * j;
      ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(w, gy); ctx.stroke();
    }
    ctx.restore();
  }

  const tag = (st.texts.tag || "ISSUE 01").trim();
  const l1 = (st.texts.line1 || "DESIGN IN").trim();
  const l2 = (st.texts.line2 || "PURE MOTION").trim();
  const foot = (st.texts.foot || "").trim();

  const padX = portrait ? 84 : 136;
  const fontSize = Math.round((portrait ? 112 : 148) * sc);
  const lineH = Math.round(fontSize * 1.14);
  const pRule = H.easeOutExpo(H.clamp(ct / 0.9, 0, 1)) * vis;
  const p1 = H.easeOutExpo(H.clamp((ct - 0.14) / 0.95, 0, 1)) * vis;
  const p2 = H.easeOutExpo(H.clamp((ct - 0.30) / 0.95, 0, 1)) * vis;
  const pFoot = H.easeOutCubic(H.clamp((ct - 0.55) / 0.85, 0, 1)) * vis;

  ctx.save();
  // Corner index tags
  ctx.globalAlpha = pRule;
  ctx.font = "600 18px monospace";
  ctx.fillStyle = pr.a;
  ctx.fillText(tag, padX, portrait ? 120 : 88);
  ctx.textAlign = "right";
  ctx.fillStyle = "rgba(255,255,255,0.6)";
  ctx.fillText(portrait ? "9:16 VERTICAL" : "16:9 WIDESCREEN", w - padX, portrait ? 120 : 88);
  ctx.textAlign = "left";

  // Top kinetic rule sweep
  ctx.fillStyle = pr.a;
  ctx.fillRect(padX, portrait ? 142 : 108, (w - padX * 2) * pRule, 3);

  const fontStr = "800 " + fontSize + "px -apple-system, 'Helvetica Neue', 'PingFang SC', sans-serif";
  ctx.font = fontStr;
  const alignCenter = st.modeIdx === 3;
  const anchorX = alignCenter ? cx : padX;
  ctx.textAlign = alignCenter ? "center" : "left";

  function drawTracked(str, x, y, color, staggerMode, delayBase) {
    const tr = st.params.tracking;
    const chars = Array.from(str);
    if (!staggerMode && tr === 0) {
      ctx.fillStyle = color; ctx.fillText(str, x, y); return;
    }
    let totalW = 0;
    const widths = chars.map(function (ch) {
      const cw = ctx.measureText(ch).width;
      totalW += cw + tr;
      return cw;
    });
    totalW -= tr;
    let curX = alignCenter ? x - totalW * 0.5 : x;
    ctx.textAlign = "left";
    chars.forEach(function (ch, idx) {
      const cp = staggerMode
        ? H.easeOutBack(H.clamp((ct - delayBase - idx * 0.045) / 0.65, 0, 1)) * vis
        : 1;
      ctx.save();
      ctx.globalAlpha = H.clamp(cp, 0, 1);
      ctx.fillStyle = color;
      const dy = staggerMode ? (1 - cp) * 68 : 0;
      ctx.fillText(ch, curX, y + dy);
      ctx.restore();
      curX += widths[idx] + tr;
    });
    ctx.textAlign = alignCenter ? "center" : "left";
  }

  const y1 = cy - lineH * 0.14;
  const y2 = cy + lineH * 0.84;

  if (st.modeIdx === 1) {
    // Character Stagger Elastic Bounce
    drawTracked(l1, anchorX, y1, "#ffffff", true, 0.15);
    drawTracked(l2, anchorX, y2, pr.a, true, 0.42);
  } else if (st.modeIdx === 2) {
    // Horizontal Split Slide Collision
    ctx.save();
    ctx.globalAlpha = p1;
    drawTracked(l1, anchorX + (1 - p1) * -220, y1, "#ffffff", false, 0);
    ctx.globalAlpha = p2;
    drawTracked(l2, anchorX + (1 - p2) * 220, y2, pr.a, false, 0);
    ctx.restore();
  } else {
    // Crisp Masked Vertical Reveal (mode 0 & 3)
    ctx.save();
    ctx.beginPath(); ctx.rect(0, y1 - fontSize * 0.96, w, fontSize * 1.15); ctx.clip();
    drawTracked(l1, anchorX, y1 + (1 - p1) * fontSize * 1.12, "#ffffff", false, 0);
    ctx.restore();

    ctx.save();
    ctx.beginPath(); ctx.rect(0, y2 - fontSize * 0.96, w, fontSize * 1.15); ctx.clip();
    drawTracked(l2, anchorX, y2 + (1 - p2) * fontSize * 1.12, pr.a, false, 0);
    ctx.restore();
  }

  // Accent block cursor bar beside line 2
  const barW = Math.round(14 * sc);
  const barX = alignCenter ? cx - 60 : padX;
  ctx.globalAlpha = pFoot;
  ctx.fillStyle = pr.b;
  ctx.fillRect(barX, y2 + 34, (alignCenter ? 120 : 160) * pFoot, barW * 0.45);

  if (foot) {
    ctx.font = "500 " + (portrait ? 22 : 20) + "px monospace, 'PingFang SC'";
    ctx.fillStyle = H.hexA(pr.c, 0.8);
    ctx.fillText(foot, anchorX, h - (portrait ? 118 : 78));
  }
  ctx.restore();
}
""",
    },
]
