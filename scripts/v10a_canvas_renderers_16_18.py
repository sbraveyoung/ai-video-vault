#!/usr/bin/env python3
"""Canvas2D Studio Specs 16..18 (Cinema Countdown Slate, Split Screen Builder, Ink Scroll Title)."""

from __future__ import annotations

SPECS_16_18: list[dict] = [
    {
        "id": "canvas_16",
        "filename": "canvas_16_电影胶片倒计时场记板_CinemaCountdownSlateStudio.html",
        "title": "电影胶片倒计时场记板",
        "subtitle": "Cinema Countdown & Slate Studio · 35mm SMPTE 雷达倒计时与机械打板动画",
        "default_aspect": "16:9",
        "default_bg": "studio",
        "modes": ["胶片倒计时+场记板", "纯SMPTE雷达倒计时", "纯机械场记打板"],
        "presets": [
            {"name": "柯达复古琥珀", "a": "#f59e0b", "b": "#d97706", "c": "#fef3c7", "bg1": "#261d14", "bg2": "#120e09"},
            {"name": "黑白经典银盐", "a": "#e2e8f0", "b": "#94a3b8", "c": "#ffffff", "bg1": "#23252a", "bg2": "#111215"},
            {"name": "冷调电影青蓝", "a": "#38bdf8", "b": "#0284c7", "c": "#e0f2fe", "bg1": "#111f2b", "bg2": "#080e16"},
            {"name": "赤红警戒打板", "a": "#f43f5e", "b": "#fb923c", "c": "#ffe4e6", "bg1": "#271117", "bg2": "#12070a"},
        ],
        "texts": [
            {"key": "prod", "label": "项目片名 (PROD)", "value": "KINETIC CINEMA · REEL 01"},
            {"key": "scene", "label": "场次镜号 (SCENE / TAKE)", "value": "SC 04B  /  TK 02"},
            {"key": "cam", "label": "机位参数 (CAM / FPS)", "value": "CAM A · 60FPS · 35MM"},
        ],
        "sliders": [
            {"key": "speed", "label": "倒计时流速 (Speed)", "min": 0.4, "max": 2.0, "step": 0.05, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "grain", "label": "胶片颗粒与划痕", "min": 0.0, "max": 2.0, "step": 0.05, "value": 1.0, "decimals": 2, "unit": ""},
            {"key": "jitter", "label": "片门微抖动 (Weave)", "min": 0.0, "max": 2.0, "step": 0.05, "value": 0.8, "decimals": 2, "unit": ""},
            {"key": "vignette", "label": "影院暗角强度", "min": 0.0, "max": 1.0, "step": 0.05, "value": 0.65, "decimals": 2, "unit": ""},
        ],
        "renderer_js": r"""
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const portrait = h > w;
  const cx = w * 0.5, cy = h * 0.5;
  const jitter = st.params.jitter;
  const jx = (H.hash(Math.floor(st.t * 24) * 3.1) - 0.5) * 4.5 * jitter;
  const jy = (H.hash(Math.floor(st.t * 24) * 7.7) - 0.5) * 3.5 * jitter;

  const cycle = 7.0;
  const ct = st.animT % cycle;
  const countNum = Math.max(1, 5 - Math.floor(ct));
  const frac = ct % 1.0;
  const isAction = ct >= 5.0;

  ctx.save();
  ctx.translate(jx, jy);

  // Subtle film sprocket rail edges
  const railW = portrait ? 48 : 66;
  ctx.fillStyle = "rgba(0,0,0,0.52)";
  ctx.fillRect(0, 0, railW, h);
  ctx.fillRect(w - railW, 0, railW, h);
  const perfStep = 64, perfOff = (st.t * 280) % perfStep;
  ctx.fillStyle = "rgba(255,255,255,0.12)";
  for (let py = -perfStep + perfOff; py < h + perfStep; py += perfStep) {
    H.roundRect(ctx, railW * 0.22, py, railW * 0.56, 30, 5); ctx.fill();
    H.roundRect(ctx, w - railW * 0.78, py, railW * 0.56, 30, 5); ctx.fill();
  }

  const drawLeader = (st.modeIdx === 1) || (st.modeIdx === 0 && !isAction);
  const drawSlate = (st.modeIdx === 2) || (st.modeIdx === 0 && isAction);

  if (drawLeader) {
    const num = st.modeIdx === 1 ? (5 - (Math.floor(ct) % 5)) : countNum;
    const rad = Math.min(w, h) * (portrait ? 0.34 : 0.36);

    // Sweeping radar wedge
    const sweepAng = -Math.PI * 0.5 + frac * Math.PI * 2;
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, rad * 1.35, -Math.PI * 0.5, sweepAng);
    ctx.closePath();
    ctx.fillStyle = H.hexA(pr.a, 0.14);
    ctx.fill();
    ctx.restore();

    // Crosshairs
    ctx.strokeStyle = H.hexA(pr.c, 0.42);
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(railW, cy); ctx.lineTo(w - railW, cy);
    ctx.moveTo(cx, 0); ctx.lineTo(cx, h);
    ctx.stroke();

    // Concentric rings
    [1.0, 0.84, 0.62].forEach(function (m, idx) {
      ctx.beginPath();
      ctx.arc(cx, cy, rad * m, 0, Math.PI * 2);
      ctx.strokeStyle = idx === 0 ? pr.c : H.hexA(pr.a, 0.65);
      ctx.lineWidth = idx === 0 ? 5 : 2.2;
      ctx.stroke();
    });

    // Sweep arm
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(sweepAng) * rad * 1.15, cy + Math.sin(sweepAng) * rad * 1.15);
    ctx.strokeStyle = pr.c;
    ctx.lineWidth = 4;
    ctx.stroke();

    // Big countdown numeral
    const pop = 1 + Math.exp(-frac * 10) * 0.14;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(pop, pop);
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.font = "800 " + Math.round(rad * 1.05) + "px monospace, sans-serif";
    ctx.fillStyle = pr.c;
    ctx.shadowColor = pr.a;
    ctx.shadowBlur = 24;
    ctx.fillText(String(num), 0, 8);
    ctx.restore();

    // One-frame flash pop on second boundary
    if (frac < 0.08) {
      ctx.fillStyle = H.hexA(pr.c, (1 - frac / 0.08) * 0.25);
      ctx.fillRect(0, 0, w, h);
    }
  }

  if (drawSlate) {
    const sTime = st.modeIdx === 2 ? (ct % 3.5) : (ct - 5.0);
    const slam = sTime < 0.55 ? H.easeOutCubic(sTime / 0.55) : 1;
    const clapAngle = sTime < 0.65 ? -0.44 * (1 - H.easeOutExpo(H.clamp((sTime - 0.28) / 0.26, 0, 1))) : 0;
    const sw = Math.min(w - railW * 2 - 80, portrait ? 780 : 960);
    const sh = Math.round(sw * 0.62);
    const sx = cx - sw * 0.5;
    const sy = cy - sh * 0.5 + (1 - slam) * 45;
    const barH = Math.round(sh * 0.16);

    ctx.save();
    // Hinged top clap stick
    ctx.save();
    ctx.translate(sx, sy + barH);
    ctx.rotate(clapAngle);
    ctx.fillStyle = "#0e1118";
    H.roundRect(ctx, 0, -barH, sw, barH, 8);
    ctx.fill();
    ctx.save();
    H.roundRect(ctx, 0, -barH, sw, barH, 8);
    ctx.clip();
    ctx.fillStyle = pr.c;
    for (let i = -2; i < 12; i++) {
      ctx.beginPath();
      ctx.moveTo(i * 110, -barH); ctx.lineTo(i * 110 + 52, -barH);
      ctx.lineTo(i * 110 + 18, 0); ctx.lineTo(i * 110 - 34, 0);
      ctx.closePath(); ctx.fill();
    }
    ctx.restore();
    ctx.strokeStyle = pr.a; ctx.lineWidth = 2.5;
    H.roundRect(ctx, 0, -barH, sw, barH, 8); ctx.stroke();
    ctx.restore();

    // Lower stationary stripe + slate board
    ctx.fillStyle = "#0d111a";
    H.roundRect(ctx, sx, sy + barH + 4, sw, sh - barH, 12);
    ctx.fill();
    ctx.strokeStyle = H.hexA(pr.c, 0.55); ctx.lineWidth = 3; ctx.stroke();

    // Grid dividers
    ctx.strokeStyle = H.hexA(pr.a, 0.45); ctx.lineWidth = 2;
    const bTop = sy + barH + 24;
    const row1 = bTop + (sh - barH) * 0.30;
    const row2 = bTop + (sh - barH) * 0.64;
    ctx.beginPath();
    ctx.moveTo(sx + 28, row1); ctx.lineTo(sx + sw - 28, row1);
    ctx.moveTo(sx + 28, row2); ctx.lineTo(sx + sw - 28, row2);
    ctx.stroke();

    ctx.fillStyle = H.hexA(pr.a, 0.9);
    ctx.font = "700 20px monospace";
    ctx.fillText("PRODUCTION", sx + 36, bTop + 26);
    ctx.fillText("SCENE / TAKE", sx + 36, row1 + 30);
    ctx.fillText("CAMERA & TIMECODE", sx + 36, row2 + 30);

    ctx.fillStyle = "#ffffff";
    ctx.font = "800 " + Math.round(sw * 0.044) + "px -apple-system, 'PingFang SC', sans-serif";
    ctx.fillText(st.texts.prod || "CINEMA REEL", sx + 36, bTop + 82);
    ctx.font = "800 " + Math.round(sw * 0.056) + "px monospace";
    ctx.fillStyle = pr.c;
    ctx.fillText(st.texts.scene || "SC 01 / TK 01", sx + 36, row1 + 102);

    const tcF = Math.floor((st.t * 60) % 60), tcS = Math.floor(st.t % 60), tcM = Math.floor((st.t / 60) % 60);
    const tc = "01:" + String(tcM).padStart(2, "0") + ":" + String(tcS).padStart(2, "0") + ":" + String(tcF).padStart(2, "0");
    ctx.font = "700 " + Math.round(sw * 0.032) + "px monospace";
    ctx.fillStyle = pr.a;
    ctx.fillText((st.texts.cam || "60FPS") + "   ·   TC " + tc, sx + 36, row2 + 88);

    // Clap impact flash
    if (sTime > 0.50 && sTime < 0.64) {
      ctx.fillStyle = H.hexA(pr.c, (1 - (sTime - 0.50) / 0.14) * 0.45);
      ctx.fillRect(0, 0, w, h);
    }
    ctx.restore();
  }

  // Film scratches & dust specks
  const gr = st.params.grain;
  if (gr > 0.02) {
    const fSeed = Math.floor(st.t * 24);
    ctx.strokeStyle = "rgba(255,255,255," + (0.09 * gr) + ")";
    ctx.lineWidth = 1.2;
    for (let i = 0; i < Math.round(4 * gr); i++) {
      const sx = H.hash(fSeed * 13.7 + i * 9.3) * w;
      ctx.beginPath(); ctx.moveTo(sx, 0); ctx.lineTo(sx + (H.hash(i + fSeed) - 0.5) * 6, h); ctx.stroke();
    }
    ctx.fillStyle = "rgba(255,255,255," + (0.18 * gr) + ")";
    for (let i = 0; i < Math.round(28 * gr); i++) {
      const dx = H.hash(fSeed * 17.1 + i * 3.7) * w;
      const dy = H.hash(fSeed * 29.3 + i * 5.9) * h;
      const dr = 1 + H.hash(i * 11.3 + fSeed) * 2.4;
      ctx.fillRect(dx, dy, dr, dr);
    }
  }
  ctx.restore();

  // Cinema vignette
  if (st.params.vignette > 0.01 && st.bgMode !== "alpha") {
    const vg = ctx.createRadialGradient(cx, cy, Math.min(w, h) * 0.30, cx, cy, Math.max(w, h) * 0.72);
    vg.addColorStop(0, "rgba(0,0,0,0)");
    vg.addColorStop(1, "rgba(0,0,0," + st.params.vignette + ")");
    ctx.fillStyle = vg;
    ctx.fillRect(0, 0, w, h);
  }
}
""",
    },
    {
        "id": "canvas_17",
        "filename": "canvas_17_多格动态分屏擦除画框_SplitScreenBuilderStudio.html",
        "title": "多格动态分屏擦除画框",
        "subtitle": "Split-Screen Frame Builder · 多格动效分屏画框与剪辑绿幕占位器",
        "default_aspect": "16:9",
        "default_bg": "studio",
        "modes": ["三联竖拼 3-Col", "四格矩阵 2×2", "画报不对称 Bento", "上下/左右双拼"],
        "presets": [
            {"name": "流光霓虹青紫", "a": "#38bdf8", "b": "#a855f7", "c": "#f0abfc", "bg1": "#111629", "bg2": "#060811"},
            {"name": "尊爵黑金边框", "a": "#f5b942", "b": "#b45309", "c": "#fef08a", "bg1": "#1d160b", "bg2": "#090704"},
            {"name": "绿幕抠像填充格", "a": "#22c55e", "b": "#16a34a", "c": "#bbf7d0", "bg1": "#0c1411", "bg2": "#050908"},
            {"name": "杂志纯白留白", "a": "#f8fafc", "b": "#cbd5e1", "c": "#ffffff", "bg1": "#171a21", "bg2": "#0a0c10"},
        ],
        "texts": [
            {"key": "prefix", "label": "画格角标前缀", "value": "CLIP"},
        ],
        "sliders": [
            {"key": "speed", "label": "擦除动效速度", "min": 0.4, "max": 2.4, "step": 0.05, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "gap", "label": "画格间距 (Gap)", "min": 6, "max": 64, "step": 2, "value": 24, "decimals": 0, "unit": "px"},
            {"key": "radius", "label": "画格圆角 (Radius)", "min": 0, "max": 48, "step": 2, "value": 20, "decimals": 0, "unit": "px"},
            {"key": "border", "label": "流光描边宽度", "min": 1, "max": 12, "step": 1, "value": 4, "decimals": 0, "unit": "px"},
        ],
        "renderer_js": r"""
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const portrait = h > w;
  const g = st.params.gap;
  const pad = Math.max(g * 1.5, portrait ? 48 : 64);
  const iw = w - pad * 2, ih = h - pad * 2;
  const cells = [];

  if (st.modeIdx === 0) {
    if (portrait) {
      const ch = (ih - g * 2) / 3;
      for (let i = 0; i < 3; i++) cells.push({ x: pad, y: pad + i * (ch + g), w: iw, h: ch, dir: i % 2 ? -1 : 1 });
    } else {
      const cw = (iw - g * 2) / 3;
      for (let i = 0; i < 3; i++) cells.push({ x: pad + i * (cw + g), y: pad, w: cw, h: ih, dir: i % 2 ? -1 : 1 });
    }
  } else if (st.modeIdx === 1) {
    const cw = (iw - g) * 0.5, ch = (ih - g) * 0.5;
    cells.push({ x: pad, y: pad, w: cw, h: ch, dir: 1 });
    cells.push({ x: pad + cw + g, y: pad, w: cw, h: ch, dir: -1 });
    cells.push({ x: pad, y: pad + ch + g, w: cw, h: ch, dir: -1 });
    cells.push({ x: pad + cw + g, y: pad + ch + g, w: cw, h: ch, dir: 1 });
  } else if (st.modeIdx === 2) {
    if (portrait) {
      const topH = ih * 0.54, botH = ih - topH - g, cw = (iw - g) * 0.5;
      cells.push({ x: pad, y: pad, w: iw, h: topH, dir: 1 });
      cells.push({ x: pad, y: pad + topH + g, w: cw, h: botH, dir: -1 });
      cells.push({ x: pad + cw + g, y: pad + topH + g, w: cw, h: botH, dir: 1 });
    } else {
      const leftW = iw * 0.56, rightW = iw - leftW - g, ch = (ih - g) * 0.5;
      cells.push({ x: pad, y: pad, w: leftW, h: ih, dir: 1 });
      cells.push({ x: pad + leftW + g, y: pad, w: rightW, h: ch, dir: -1 });
      cells.push({ x: pad + leftW + g, y: pad + ch + g, w: rightW, h: ch, dir: 1 });
    }
  } else {
    if (portrait) {
      const ch = (ih - g) * 0.5;
      cells.push({ x: pad, y: pad, w: iw, h: ch, dir: 1 });
      cells.push({ x: pad, y: pad + ch + g, w: iw, h: ch, dir: -1 });
    } else {
      const cw = (iw - g) * 0.5;
      cells.push({ x: pad, y: pad, w: cw, h: ih, dir: 1 });
      cells.push({ x: pad + cw + g, y: pad, w: cw, h: ih, dir: -1 });
    }
  }

  const cycle = 7.0, ct = st.animT % cycle;
  const prefix = (st.texts.prefix || "CLIP").trim();
  const isGreenMatte = st.presetIdx === 2;

  cells.forEach(function (c, i) {
    const inP = H.easeOutExpo(H.clamp((ct - i * 0.14) / 0.95, 0, 1));
    const outP = ct > cycle - 0.85 ? H.easeInOutCubic(H.clamp((ct - (cycle - 0.85) - i * 0.05) / 0.65, 0, 1)) : 0;
    const p = inP * (1 - outP);
    if (p <= 0.005) return;

    const rw = c.w * (portrait ? 1 : p);
    const rh = c.h * (portrait ? p : 1);
    const rx = c.dir < 0 && !portrait ? c.x + c.w - rw : c.x;
    const ry = c.dir < 0 && portrait ? c.y + c.h - rh : c.y;

    ctx.save();
    H.roundRect(ctx, rx, ry, rw, rh, st.params.radius);
    ctx.clip();

    if (isGreenMatte) {
      ctx.fillStyle = "#00b140";
      ctx.fillRect(rx, ry, rw, rh);
    } else {
      const cg = ctx.createLinearGradient(rx, ry, rx + c.w, ry + c.h);
      const ang = st.t * 0.5 + i * 1.4;
      cg.addColorStop(0, i % 2 === 0 ? H.hexA(pr.a, 0.28) : H.hexA(pr.b, 0.30));
      cg.addColorStop(0.5 + 0.18 * Math.sin(ang), "#0d1322");
      cg.addColorStop(1, i % 2 === 0 ? H.hexA(pr.b, 0.25) : H.hexA(pr.a, 0.26));
      ctx.fillStyle = cg;
      ctx.fillRect(rx, ry, rw, rh);

      // Animated kinetic geometric light orb inside placeholder cell
      const ox = c.x + c.w * (0.5 + 0.22 * Math.sin(st.t * 0.8 + i * 2.1));
      const oy = c.y + c.h * (0.5 + 0.22 * Math.cos(st.t * 0.7 + i * 1.7));
      const orad = Math.min(c.w, c.h) * 0.45;
      const og = ctx.createRadialGradient(ox, oy, 0, ox, oy, orad);
      og.addColorStop(0, H.hexA(i % 2 ? pr.b : pr.a, 0.36));
      og.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = og;
      ctx.beginPath(); ctx.arc(ox, oy, orad, 0, Math.PI * 2); ctx.fill();

      // Subtle diagonal blueprint lines
      ctx.strokeStyle = "rgba(255,255,255,0.05)";
      ctx.lineWidth = 1;
      for (let k = -c.h; k < c.w + c.h; k += 54) {
        ctx.beginPath(); ctx.moveTo(c.x + k, c.y); ctx.lineTo(c.x + k - c.h * 0.6, c.y + c.h); ctx.stroke();
      }
    }

    // Cell index pill badge
    const bx = rx + 22, by = ry + 22;
    H.roundRect(ctx, bx, by, 132, 36, 18);
    ctx.fillStyle = "rgba(8, 12, 22, 0.74)";
    ctx.fill();
    ctx.strokeStyle = H.hexA(pr.c, 0.5); ctx.lineWidth = 1.2; ctx.stroke();
    ctx.fillStyle = pr.c;
    ctx.font = "700 17px monospace";
    ctx.fillText(prefix + " 0" + (i + 1), bx + 20, by + 24);
    ctx.restore();

    // Luminous moving border
    ctx.save();
    ctx.shadowColor = pr.a;
    ctx.shadowBlur = 16;
    const bg = ctx.createLinearGradient(rx, ry, rx + rw, ry + rh);
    bg.addColorStop(0, pr.c); bg.addColorStop(0.5, pr.a); bg.addColorStop(1, pr.b);
    H.roundRect(ctx, rx, ry, rw, rh, st.params.radius);
    ctx.strokeStyle = bg;
    ctx.lineWidth = st.params.border;
    ctx.stroke();
    ctx.restore();
  });
}
""",
    },
    {
        "id": "canvas_18",
        "filename": "canvas_18_国风水墨卷轴片头生成器_InkScrollTitleStudio.html",
        "title": "国风水墨卷轴片头生成器",
        "subtitle": "Oriental Ink Scroll Title Studio · 宣纸展卷、水墨远山与朱砂印章片头",
        "default_aspect": "16:9",
        "default_bg": "studio",
        "modes": ["横幅画卷展卷", "竖排古韵诗题"],
        "presets": [
            {"name": "古宣水墨丹青", "a": "#1f2937", "b": "#b91c1c", "c": "#f4ecd8", "bg1": "#29231a", "bg2": "#120f0b"},
            {"name": "青绿千里江山", "a": "#0f766e", "b": "#d97706", "c": "#eef5ec", "bg1": "#112220", "bg2": "#07100f"},
            {"name": "玄金宫廷黑卷", "a": "#fbbf24", "b": "#dc2626", "c": "#161412", "bg1": "#1d1811", "bg2": "#090705"},
            {"name": "烟雨淡墨银灰", "a": "#475569", "b": "#be123c", "c": "#eceff3", "bg1": "#191e26", "bg2": "#0a0d12"},
        ],
        "texts": [
            {"key": "title", "label": "主标题（书画大字）", "value": "山河入画"},
            {"key": "sub", "label": "副标题 / 卷序", "value": "东方意境水墨视觉篇章 · 序"},
            {"key": "seal", "label": "朱砂印章（2-4字）", "value": "墨韵"},
        ],
        "sliders": [
            {"key": "speed", "label": "展卷速度 (Speed)", "min": 0.4, "max": 2.2, "step": 0.05, "value": 1.0, "decimals": 2, "unit": "x"},
            {"key": "mist", "label": "云雾晕染浓度", "min": 0.2, "max": 1.8, "step": 0.05, "value": 1.0, "decimals": 2, "unit": ""},
            {"key": "ink", "label": "墨色深浅层次", "min": 0.4, "max": 1.8, "step": 0.05, "value": 1.05, "decimals": 2, "unit": ""},
            {"key": "particles", "label": "金粉/墨尘粒子", "min": 0, "max": 80, "step": 4, "value": 36, "decimals": 0, "unit": ""},
        ],
        "renderer_js": r"""
function renderStudio(ctx, w, h, st, pr, H) {
  H.drawBackdrop(ctx, w, h, pr, st.t, st.bgMode);
  const portrait = h > w;
  const cx = w * 0.5, cy = h * 0.5;
  const darkPaper = st.presetIdx === 2;
  const cycle = 9.0, ct = st.animT % cycle;
  const openP = H.easeOutExpo(H.clamp(ct / 1.8, 0, 1));
  const textP = H.easeOutCubic(H.clamp((ct - 0.85) / 1.1, 0, 1));
  const sealP = H.easeOutBack(H.clamp((ct - 1.55) / 0.55, 0, 1));
  const closeP = ct > cycle - 1.1 ? H.easeInOutCubic((ct - (cycle - 1.1)) / 1.1) : 0;
  const unfold = Math.max(0.04, openP * (1 - closeP));

  const scrollW = (portrait ? w * 0.88 : w * 0.82) * unfold;
  const scrollH = portrait ? h * 0.66 : h * 0.70;
  const sx = cx - scrollW * 0.5, sy = cy - scrollH * 0.5;

  // Paper body clipped inside scroll
  ctx.save();
  ctx.shadowColor = "rgba(0,0,0,0.62)";
  ctx.shadowBlur = 45;
  ctx.fillStyle = pr.c;
  ctx.fillRect(sx, sy, scrollW, scrollH);
  ctx.restore();

  ctx.save();
  ctx.beginPath(); ctx.rect(sx, sy, scrollW, scrollH); ctx.clip();

  // Warm paper gradient & subtle silk brocade borders
  const pg = ctx.createLinearGradient(sx, sy, sx + scrollW, sy + scrollH);
  pg.addColorStop(0, pr.c);
  pg.addColorStop(0.5, darkPaper ? "#1e1a16" : "#faf5e8");
  pg.addColorStop(1, pr.c);
  ctx.fillStyle = pg;
  ctx.fillRect(sx, sy, scrollW, scrollH);

  // Subtle paper fibers
  ctx.fillStyle = darkPaper ? "rgba(255,215,128,0.03)" : "rgba(120,96,60,0.045)";
  for (let i = 0; i < 65; i++) {
    const fx = sx + H.hash(i * 11.7) * scrollW;
    const fy = sy + H.hash(i * 23.3) * scrollH;
    ctx.fillRect(fx, fy, 18 + H.hash(i * 5.1) * 42, 1.2);
  }

  // Top & bottom brocade gold trim
  ctx.fillStyle = darkPaper ? "rgba(251,191,36,0.22)" : "rgba(160,126,72,0.24)";
  ctx.fillRect(sx, sy, scrollW, 24);
  ctx.fillRect(sx, sy + scrollH - 24, scrollW, 24);
  ctx.fillStyle = darkPaper ? "rgba(251,191,36,0.58)" : "rgba(140,104,52,0.52)";
  ctx.fillRect(sx, sy + 24, scrollW, 2.5);
  ctx.fillRect(sx, sy + scrollH - 26.5, scrollW, 2.5);

  // Layered misty ink mountains
  for (let layer = 0; layer < 3; layer++) {
    const baseY = sy + scrollH * (0.64 + layer * 0.11);
    const amp = scrollH * (0.17 - layer * 0.035);
    const alpha = (0.14 + layer * 0.14) * st.params.ink;
    ctx.beginPath();
    ctx.moveTo(sx - 10, sy + scrollH);
    for (let x = sx - 10; x <= sx + scrollW + 10; x += 18) {
      const nx = (x - cx) * (0.0028 + layer * 0.0014) + st.t * (0.04 + layer * 0.025);
      const ridge = Math.sin(nx * 2.1 + layer * 2.4) * amp
                  + Math.cos(nx * 4.7 - layer) * amp * 0.42
                  + Math.sin(nx * 9.3 + layer * 3.1) * amp * 0.15;
      ctx.lineTo(x, baseY - Math.abs(ridge));
    }
    ctx.lineTo(sx + scrollW + 10, sy + scrollH);
    ctx.closePath();
    const mg = ctx.createLinearGradient(0, baseY - amp, 0, sy + scrollH);
    mg.addColorStop(0, H.hexA(pr.a, H.clamp(alpha, 0.08, 0.72)));
    mg.addColorStop(1, H.hexA(pr.a, 0.02));
    ctx.fillStyle = mg;
    ctx.fill();
  }

  // Ink wash sun / moon disc
  const moonR = Math.min(scrollW, scrollH) * 0.13;
  const mx = cx + scrollW * 0.22, my = sy + scrollH * 0.30;
  const sunG = ctx.createRadialGradient(mx, my, 0, mx, my, moonR * 1.45);
  sunG.addColorStop(0, H.hexA(pr.b, darkPaper ? 0.34 : 0.24));
  sunG.addColorStop(0.65, H.hexA(pr.b, 0.08));
  sunG.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = sunG;
  ctx.beginPath(); ctx.arc(mx, my, moonR * 1.45, 0, Math.PI * 2); ctx.fill();

  // Drifting mist clouds
  for (let m = 0; m < 4; m++) {
    const cloudX = cx + Math.sin(st.t * 0.22 + m * 1.9) * scrollW * 0.34;
    const cloudY = sy + scrollH * (0.56 + m * 0.08);
    const cg = ctx.createRadialGradient(cloudX, cloudY, 0, cloudX, cloudY, scrollW * 0.30);
    cg.addColorStop(0, darkPaper ? "rgba(251,191,36," + (0.07 * st.params.mist) + ")" : "rgba(255,252,245," + (0.45 * st.params.mist) + ")");
    cg.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = cg;
    ctx.fillRect(sx, sy, scrollW, scrollH);
  }

  // Calligraphic title & subtitle
  const titleTxt = (st.texts.title || "山河入画").trim();
  const subTxt = (st.texts.sub || "").trim();
  const sealTxt = (st.texts.seal || "墨韵").trim().slice(0, 4);
  ctx.save();
  ctx.globalAlpha = textP * (1 - closeP);
  const inkCol = darkPaper ? pr.a : "#18181b";
  const fontFam = "'Songti SC', 'STSong', 'Kaiti SC', 'SimSun', Georgia, serif";

  if (st.modeIdx === 1) {
    // Vertical traditional poetry layout
    const fs = Math.round(Math.min(w, h) * 0.085);
    ctx.font = "700 " + fs + "px " + fontFam;
    ctx.fillStyle = inkCol;
    ctx.textAlign = "center";
    const chars = Array.from(titleTxt);
    const lh = fs * 1.16;
    const startY = cy - ((chars.length - 1) * lh) * 0.5 + 16;
    chars.forEach(function (ch, idx) {
      const cp = H.easeOutCubic(H.clamp((ct - 0.85 - idx * 0.14) / 0.65, 0, 1));
      ctx.save();
      ctx.globalAlpha = cp * (1 - closeP);
      ctx.fillText(ch, cx, startY + idx * lh + (1 - cp) * 20);
      ctx.restore();
    });
    if (subTxt) {
      ctx.font = "500 " + Math.round(fs * 0.28) + "px " + fontFam;
      ctx.fillStyle = darkPaper ? "rgba(254,243,199,0.78)" : "rgba(55,65,81,0.78)";
      ctx.fillText(subTxt, cx, sy + scrollH - 64);
    }
  } else {
    const fs = Math.round(Math.min(w, h) * (portrait ? 0.10 : 0.115));
    ctx.font = "700 " + fs + "px " + fontFam;
    ctx.fillStyle = inkCol;
    ctx.textAlign = "center";
    ctx.fillText(titleTxt, cx, cy + fs * 0.14 + (1 - textP) * 24);

    if (subTxt) {
      ctx.font = "500 " + Math.round(fs * 0.25) + "px " + fontFam;
      ctx.fillStyle = darkPaper ? "rgba(254,243,199,0.78)" : "rgba(55,65,81,0.78)";
      ctx.fillText(subTxt, cx, cy + fs * 0.62 + (1 - textP) * 16);
    }
  }

  // Carved cinnabar red seal stamp
  if (sealTxt && sealP > 0.02) {
    const sSize = portrait ? 68 : 74;
    const rx = st.modeIdx === 1 ? cx + 96 : cx + Math.min(scrollW * 0.34, titleTxt.length * 68 + 26);
    const ry = st.modeIdx === 1 ? cy + 90 : cy - 42;
    ctx.save();
    ctx.translate(rx, ry);
    ctx.scale(H.lerp(1.5, 1.0, H.clamp(sealP, 0, 1.15)), H.lerp(1.5, 1.0, H.clamp(sealP, 0, 1.15)));
    ctx.globalAlpha = H.clamp(sealP, 0, 1) * (1 - closeP);
    H.roundRect(ctx, -sSize * 0.5, -sSize * 0.5, sSize, sSize, 8);
    ctx.fillStyle = pr.b;
    ctx.fill();
    ctx.strokeStyle = "rgba(255,245,235,0.72)";
    ctx.lineWidth = 2.5;
    H.roundRect(ctx, -sSize * 0.42, -sSize * 0.42, sSize * 0.84, sSize * 0.84, 5);
    ctx.stroke();
    ctx.fillStyle = "#fff7ed";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.font = "700 " + Math.round(sSize * (sealTxt.length > 2 ? 0.32 : 0.42)) + "px " + fontFam;
    if (sealTxt.length <= 2) {
      ctx.fillText(sealTxt[0] || "", 0, -sSize * 0.17);
      ctx.fillText(sealTxt[1] || "", 0, sSize * 0.19);
    } else {
      ctx.fillText(sealTxt.slice(0, 2), 0, -sSize * 0.16);
      ctx.fillText(sealTxt.slice(2, 4), 0, sSize * 0.18);
    }
    ctx.restore();
  }
  ctx.restore();

  // Floating gold / ink dust particles
  const pCount = Math.round(st.params.particles);
  for (let i = 0; i < pCount; i++) {
    const px = sx + ((H.hash(i * 19.1) + st.t * (0.02 + H.hash(i * 3.3) * 0.03)) % 1) * scrollW;
    const py = sy + ((H.hash(i * 41.7) - st.t * (0.015 + H.hash(i * 7.1) * 0.025) + 10) % 1) * scrollH;
    const prR = 1.5 + H.hash(i * 13.7) * 3.0;
    ctx.beginPath(); ctx.arc(px, py, prR, 0, Math.PI * 2);
    ctx.fillStyle = darkPaper ? H.hexA(pr.a, 0.45) : H.hexA(pr.a, 0.22);
    ctx.fill();
  }
  ctx.restore();

  // Left & right lacquered wooden scroll rollers with gold end caps
  const rodW = portrait ? 28 : 34;
  [sx - rodW * 0.5, sx + scrollW - rodW * 0.5].forEach(function (rx) {
    const rg = ctx.createLinearGradient(rx, sy, rx + rodW, sy);
    rg.addColorStop(0, "#1c120a"); rg.addColorStop(0.35, "#6b4226");
    rg.addColorStop(0.65, "#3b2314"); rg.addColorStop(1, "#120b06");
    ctx.fillStyle = rg;
    H.roundRect(ctx, rx, sy - 24, rodW, scrollH + 48, 8);
    ctx.fill();
    // Gold end finials
    ctx.fillStyle = "#eab308";
    H.roundRect(ctx, rx - 3, sy - 38, rodW + 6, 18, 5); ctx.fill();
    H.roundRect(ctx, rx - 3, sy + scrollH + 20, rodW + 6, 18, 5); ctx.fill();
  });
}
""",
    },
]
