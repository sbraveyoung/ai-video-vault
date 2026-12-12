#!/usr/bin/env python3
"""Studio definitions 49..52: Brush Stroke, Glass KPI Wall, Magazine Clipping, Polaroid Scatter."""
from __future__ import annotations

STUDIOS_49_52: list[dict] = [
    {
        "filename": "studio_49_水墨毛笔笔触动画生成器_BrushStrokeAnimator.html",
        "slug": "studio_49_brush_stroke",
        "title_zh": "水墨毛笔笔触动画生成器",
        "title_en": "Brush Stroke Animator",
        "subtitle": "宣纸枯笔飞白 / 鎏金漆刷动态扫掠",
        "badge": "STUDIO 49",
        "init_state": {"headline": "墨韵山河", "subline": "INK BRUSH MOTION TITLE", "brushColor": "#141820", "accentColor": "#c83228", "bgColor": "#f2eadc", "speed": 1.1, "bristles": 24, "thickness": 150, "styleMode": "ink"},
        "presets": [
            {"label": "宣纸朱砂墨", "dot": "#c83228", "vals": {"brushColor": "#141820", "accentColor": "#c83228", "bgColor": "#f2eadc", "styleMode": "ink"}},
            {"label": "黑金漆画刷", "dot": "#f59e0b", "vals": {"brushColor": "#f59e0b", "accentColor": "#fde68a", "bgColor": "#0b0e14", "styleMode": "gold"}},
            {"label": "青绿山水刷", "dot": "#14b8a6", "vals": {"brushColor": "#0f766e", "accentColor": "#2dd4bf", "bgColor": "#eef5f2", "styleMode": "teal"}},
            {"label": "霓虹涂鸦刷", "dot": "#ec4899", "vals": {"brushColor": "#ec4899", "accentColor": "#38bdf8", "bgColor": "#090a14", "styleMode": "neon"}},
        ],
        "controls_html": """
<div class="lr"><span>主标题文案</span></div>
<input class="txt" data-key="headline" placeholder="输入主标题">
<div class="lr"><span>副标题 / 英文角标</span></div>
<input class="txt" data-key="subline" placeholder="输入副标题">
<div class="crow"><span style="font-size:11px;flex:1">笔刷主色 / 强调色 / 底色</span>
  <input type="color" data-key="brushColor"><input type="color" data-key="accentColor"><input type="color" data-key="bgColor"></div>
<div class="swrap"><div class="lr"><span>笔触厚度</span><span class="val" id="val_thickness">150</span></div>
  <input type="range" data-key="thickness" min="60" max="280" step="4" data-unit="px"></div>
<div class="swrap"><div class="lr"><span>飞白笔毛密度</span><span class="val" id="val_bristles">24</span></div>
  <input type="range" data-key="bristles" min="8" max="44" step="2"></div>
<div class="swrap"><div class="lr"><span>运笔速度</span><span class="val" id="val_speed">1.1</span></div>
  <input type="range" data-key="speed" min="0.4" max="2.5" step="0.1" data-unit="x"></div>
""",
        "render_js": """
const splats = Array.from({length:48}, (_,i)=>({
  u:(i*0.6180339)%1, dy:Math.sin(i*12.7)*0.55, r:3+(i*7)%13, delay:0.15+(i%19)*0.035
}));
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){
    ctx.fillStyle = S.bgColor; ctx.fillRect(0,0,w,h);
    const g = ctx.createRadialGradient(w*0.5,h*0.5,w*0.05,w*0.5,h*0.5,w*0.7);
    g.addColorStop(0,'rgba(255,255,255,0.06)'); g.addColorStop(1,'rgba(0,0,0,0.22)');
    ctx.fillStyle = g; ctx.fillRect(0,0,w,h);
  }
  const cycle = 4.5 / Math.max(0.3, S.speed);
  const p = Math.min(1, ((t % cycle) / (cycle * 0.42)));
  const ease = 1 - Math.pow(1 - p, 3);
  const x0 = w * 0.14, x1 = w * 0.86, cy = h * 0.5;
  const thick = S.thickness * (Math.min(w,h)/1080);
  const steps = 64, maxStep = Math.floor(steps * ease);
  const bristles = Math.round(S.bristles);

  ctx.save();
  ctx.lineCap = 'round';
  for(let b=0; b<bristles; b++){
    const f = (b/(bristles-1)) - 0.5;
    const dryGap = Math.abs(f) > 0.34 ? 0.55 : 0.92;
    ctx.beginPath();
    for(let i=0; i<=maxStep; i++){
      const u = i/steps;
      const x = x0 + (x1 - x0) * u;
      const wave = Math.sin(u*Math.PI*2.2 + b*0.35) * thick * 0.08;
      const taper = Math.sin(u*Math.PI) * 0.72 + 0.32;
      const y = cy + f * thick * taper + wave;
      if(i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
    }
    ctx.strokeStyle = S.brushColor;
    ctx.globalAlpha = dryGap * (0.45 + 0.55*(1 - Math.abs(f)*1.5));
    ctx.lineWidth = Math.max(2, (thick / bristles) * (1.25 - Math.abs(f)*0.8));
    ctx.stroke();
  }
  // Accent dry slash & ink drops
  ctx.globalAlpha = 0.85;
  ctx.strokeStyle = S.accentColor;
  ctx.lineWidth = Math.max(3, thick * 0.045);
  ctx.beginPath();
  for(let i=0; i<=maxStep; i++){
    const u = i/steps;
    const x = x0 + (x1-x0)*u;
    const y = cy + thick*0.56 + Math.sin(u*9)*8;
    if(i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
  }
  ctx.stroke();

  splats.forEach(sp=>{
    if(ease < sp.delay) return;
    const k = Math.min(1, (ease - sp.delay)*5);
    const sx = x0 + (x1-x0)*sp.u;
    const sy = cy + sp.dy * thick * 1.45;
    ctx.fillStyle = sp.u > 0.7 ? S.accentColor : S.brushColor;
    ctx.globalAlpha = 0.52 * k;
    ctx.beginPath(); ctx.arc(sx, sy, sp.r * k * (Math.min(w,h)/1080), 0, Math.PI*2); ctx.fill();
  });

  // Headline reveal inside stroke
  const txtAlpha = Math.max(0, Math.min(1, (ease - 0.25) * 2.0));
  ctx.globalAlpha = txtAlpha;
  const isLightBrush = parseInt(S.brushColor.slice(1,3),16) > 130;
  ctx.fillStyle = isLightBrush ? '#0a0d14' : '#f8fafc';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = '800 ' + Math.round(Math.min(w,h)*0.095) + 'px "PingFang SC","Songti SC",serif';
  ctx.fillText(S.headline || '', w*0.5, cy - 4);
  ctx.fillStyle = S.accentColor;
  ctx.font = '700 ' + Math.round(Math.min(w,h)*0.024) + 'px -apple-system,sans-serif';
  ctx.fillText(S.subline || '', w*0.5, cy + thick*0.85);
  ctx.restore();
}
""",
    },
    {
        "filename": "studio_50_毛玻璃KPI数据指标墙_GlassKPICounterWall.html",
        "slug": "studio_50_glass_kpi_wall",
        "title_zh": "毛玻璃 KPI 数据指标墙",
        "title_en": "Glassmorphism KPI Counter Wall",
        "subtitle": "动态增长数字 + 迷你趋势曲线 + 磨砂质感",
        "badge": "STUDIO 50",
        "init_state": {
            "heading": "季度核心增长概览",
            "accent": "#38bdf8", "accent2": "#a855f7", "duration": 2.4, "cols": 2,
            "items": "总播放量|128.4|M|+34.2%\n完播转化率|68.5|%|+11.8%\n日均互动数|42.9|K|+26.5%\n渲染加速比|4.8|x|+82.0%",
        },
        "presets": [
            {"label": "赛博极光蓝紫", "dot": "#38bdf8", "vals": {"accent": "#38bdf8", "accent2": "#a855f7"}},
            {"label": "鎏金财经黑金", "dot": "#f59e0b", "vals": {"accent": "#f59e0b", "accent2": "#f97316"}},
            {"label": "翡翠量化绿", "dot": "#10b981", "vals": {"accent": "#10b981", "accent2": "#06b6d4"}},
            {"label": "珊瑚热力红", "dot": "#f43f5e", "vals": {"accent": "#f43f5e", "accent2": "#fb923c"}},
        ],
        "controls_html": """
<div class="lr"><span>面板总标题</span></div>
<input class="txt" data-key="heading">
<div class="lr"><span>指标行 (名称|数值|单位|涨幅)</span></div>
<textarea class="txt" data-key="items"></textarea>
<div class="crow"><span style="font-size:11px;flex:1">主色 / 辅色</span>
  <input type="color" data-key="accent"><input type="color" data-key="accent2"></div>
<div class="swrap"><div class="lr"><span>增长动画时长</span><span class="val" id="val_duration">2.4</span></div>
  <input type="range" data-key="duration" min="0.8" max="5.0" step="0.2" data-unit="s"></div>
""",
        "render_js": """
function roundRect(ctx,x,y,w,h,r){
  ctx.beginPath(); ctx.roundRect(x,y,w,h,r);
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){
    const bg = ctx.createLinearGradient(0,0,w,h);
    bg.addColorStop(0,'#060913'); bg.addColorStop(1,'#10192e');
    ctx.fillStyle = bg; ctx.fillRect(0,0,w,h);
    [[0.22,0.28,S.accent,0.22],[0.78,0.72,S.accent2,0.22]].forEach(([bx,by,c,a],idx)=>{
      const ox = Math.sin(t*0.7+idx*2)*w*0.04, oy = Math.cos(t*0.6+idx)*h*0.04;
      const g = ctx.createRadialGradient(w*bx+ox,h*by+oy,20,w*bx+ox,h*by+oy,Math.min(w,h)*0.42);
      g.addColorStop(0, c); g.addColorStop(1,'rgba(0,0,0,0)');
      ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = g; ctx.fillRect(0,0,w,h); ctx.restore();
    });
  }
  const rows = (S.items||'').split('\\n').map(l=>l.trim()).filter(Boolean).slice(0,6).map(l=>{
    const p = l.split('|'); return {name:p[0]||'KPI', val:parseFloat(p[1])||0, dec:(p[1]||'').includes('.')?1:0, unit:p[2]||'', delta:p[3]||'+0%'};
  });
  const cols = w < h ? 1 : (rows.length > 4 ? 3 : 2);
  const rCount = Math.ceil(rows.length / cols);
  const padX = w * 0.08, topY = h * 0.19, gap = Math.min(w,h) * 0.03;
  const cw = (w - padX*2 - gap*(cols-1)) / cols;
  const ch = Math.min(h*0.32, (h - topY - h*0.1 - gap*(rCount-1)) / rCount);

  ctx.fillStyle = '#f8fafc'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.font = '800 ' + Math.round(Math.min(w,h)*0.045) + 'px -apple-system,"PingFang SC",sans-serif';
  ctx.fillText(S.heading || '', padX, h*0.105);

  const dur = Math.max(0.5, S.duration);
  rows.forEach((it, idx)=>{
    const c = idx % cols, r = Math.floor(idx / cols);
    const x = padX + c*(cw+gap), y = topY + r*(ch+gap);
    const prog = Math.max(0, Math.min(1, (t - idx*0.14) / dur));
    const ease = 1 - Math.pow(1 - prog, 3);
    const slideY = (1 - ease) * 28;
    ctx.save();
    ctx.globalAlpha = Math.min(1, prog * 2.5);
    ctx.translate(0, slideY);
    roundRect(ctx, x, y, cw, ch, 24);
    ctx.fillStyle = 'rgba(255,255,255,0.075)'; ctx.fill();
    ctx.lineWidth = 1.6;
    const brd = ctx.createLinearGradient(x,y,x+cw,y+ch);
    brd.addColorStop(0,'rgba(255,255,255,0.34)'); brd.addColorStop(1,'rgba(255,255,255,0.06)');
    ctx.strokeStyle = brd; ctx.stroke();

    // Top label & trend pill
    ctx.fillStyle = '#94a3b8';
    ctx.font = '600 ' + Math.round(ch*0.12) + 'px -apple-system,"PingFang SC",sans-serif';
    ctx.fillText(it.name, x + cw*0.08, y + ch*0.21);

    const pillW = cw*0.24, pillH = ch*0.17;
    roundRect(ctx, x+cw-pillW-cw*0.07, y+ch*0.12, pillW, pillH, pillH*0.5);
    ctx.fillStyle = 'rgba(16,185,129,0.2)'; ctx.fill();
    ctx.fillStyle = '#34d399'; ctx.textAlign = 'center';
    ctx.font = '700 ' + Math.round(ch*0.095) + 'px -apple-system,sans-serif';
    ctx.fillText(it.delta, x+cw-pillW*0.5-cw*0.07, y+ch*0.205);

    // Big animated number
    ctx.textAlign = 'left'; ctx.fillStyle = '#ffffff';
    const numStr = (it.val * ease).toFixed(it.dec) + it.unit;
    ctx.font = '800 ' + Math.round(ch*0.30) + 'px -apple-system,sans-serif';
    ctx.fillText(numStr, x + cw*0.08, y + ch*0.53);

    // Mini sparkline
    ctx.beginPath();
    const pts = 18;
    for(let i=0;i<=pts;i++){
      const u = i/pts;
      if(u > ease) break;
      const sx = x + cw*0.08 + cw*0.84*u;
      const sy = y + ch*0.86 - (0.2 + 0.65*u + 0.16*Math.sin(u*9 + idx*2))*ch*0.20;
      if(i===0) ctx.moveTo(sx,sy); else ctx.lineTo(sx,sy);
    }
    ctx.strokeStyle = idx%2===0 ? S.accent : S.accent2;
    ctx.lineWidth = 3.2; ctx.stroke();
    ctx.restore();
  });
}
""",
    },
    {
        "filename": "studio_51_杂志报刊剪报揭幕动效_MagazineClippingReveal.html",
        "slug": "studio_51_magazine_clipping",
        "title_zh": "杂志报刊剪报揭幕动效",
        "title_en": "Magazine Clipping Reveal",
        "subtitle": "撕纸边缘 + 荧光笔高光划词 + 拼贴动效",
        "badge": "STUDIO 51",
        "init_state": {
            "issue": "ISSUE NO. 42 · SPECIAL ARCHIVE",
            "title": "视觉叙事的黄金时代",
            "excerpt": "重构信息密度与画面节奏\n用剪报质感打造高质感纪录片开场",
            "highlightWord": "高质感纪录片开场",
            "paperColor": "#efe6d5", "inkColor": "#16181d", "markColor": "#facc15", "speed": 1.0,
        },
        "presets": [
            {"label": "经典新闻纸荧光黄", "dot": "#facc15", "vals": {"paperColor": "#efe6d5", "inkColor": "#16181d", "markColor": "#facc15"}},
            {"label": "复古牛皮纸朱红", "dot": "#ef4444", "vals": {"paperColor": "#e5d3b3", "inkColor": "#1c1917", "markColor": "#fb7185"}},
            {"label": "暗黑先锋杂志青", "dot": "#22d3ee", "vals": {"paperColor": "#1e2430", "inkColor": "#f8fafc", "markColor": "#0891b2"}},
            {"label": "财经周刊翡翠绿", "dot": "#34d399", "vals": {"paperColor": "#f5f2eb", "inkColor": "#111827", "markColor": "#34d399"}},
        ],
        "controls_html": """
<div class="lr"><span>刊号 / 日期眉标</span></div>
<input class="txt" data-key="issue">
<div class="lr"><span>剪报大标题</span></div>
<input class="txt" data-key="title">
<div class="lr"><span>正文摘录 (支持两行)</span></div>
<textarea class="txt" data-key="excerpt" style="min-height:60px"></textarea>
<div class="crow"><span style="font-size:11px;flex:1">纸色 / 墨色 / 荧光标记色</span>
  <input type="color" data-key="paperColor"><input type="color" data-key="inkColor"><input type="color" data-key="markColor"></div>
<div class="swrap"><div class="lr"><span>播放节奏</span><span class="val" id="val_speed">1.0</span></div>
  <input type="range" data-key="speed" min="0.5" max="2.2" step="0.1" data-unit="x"></div>
""",
        "render_js": """
function drawTornCard(ctx, x, y, w, h, seed){
  ctx.beginPath();
  const steps = 42;
  for(let i=0;i<=steps;i++){
    const u=i/steps; const j = Math.sin(i*17.3+seed)*5 + Math.cos(i*7.1+seed)*3;
    const px = x + w*u, py = y + j;
    if(i===0) ctx.moveTo(px,py); else ctx.lineTo(px,py);
  }
  ctx.lineTo(x+w, y+h);
  for(let i=steps;i>=0;i--){
    const u=i/steps; const j = Math.sin(i*13.9+seed*2)*5 + Math.cos(i*9.7+seed)*3;
    ctx.lineTo(x + w*u, y + h + j);
  }
  ctx.closePath();
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){
    ctx.fillStyle = '#0e1116'; ctx.fillRect(0,0,w,h);
    ctx.strokeStyle = 'rgba(255,255,255,0.04)'; ctx.lineWidth = 1;
    for(let x=0;x<w;x+=48){ ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,h); ctx.stroke(); }
    for(let y=0;y<h;y+=48){ ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(w,y); ctx.stroke(); }
  }
  const s = Math.min(w,h)/1080;
  const tt = t * S.speed;
  const p1 = Math.min(1, tt / 0.65), e1 = 1 - Math.pow(1-p1, 3);
  const p2 = Math.max(0, Math.min(1, (tt - 0.35)/0.6)), e2 = 1 - Math.pow(1-p2, 3);
  const p3 = Math.max(0, Math.min(1, (tt - 0.85)/0.55)), e3 = 1 - Math.pow(1-p3, 3);

  const cw = w * 0.72, ch = h * 0.56;
  ctx.save();
  ctx.translate(w*0.5, h*0.5 + (1-e1)*80);
  ctx.rotate((-0.035 + 0.015*Math.sin(t*0.6)) * e1);
  ctx.scale(0.88 + 0.12*e1, 0.88 + 0.12*e1);
  ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 46; ctx.shadowOffsetY = 22;
  drawTornCard(ctx, -cw/2, -ch/2, cw, ch, 1.4);
  ctx.fillStyle = S.paperColor; ctx.fill();
  ctx.shadowColor = 'transparent';

  // Subtle newsprint rules
  ctx.strokeStyle = S.inkColor; ctx.globalAlpha = 0.22; ctx.lineWidth = 2*s;
  ctx.beginPath(); ctx.moveTo(-cw*0.44, -ch*0.30); ctx.lineTo(cw*0.44, -ch*0.30); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-cw*0.44, ch*0.34); ctx.lineTo(cw*0.44, ch*0.34); ctx.stroke();
  ctx.globalAlpha = 1;

  // Issue header
  ctx.fillStyle = S.inkColor; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.font = '700 ' + Math.round(22*s) + 'px ui-monospace,monospace';
  ctx.fillText(S.issue || '', -cw*0.44, -ch*0.38);

  // Title strip highlight behind headline
  ctx.save();
  ctx.globalAlpha = 0.72;
  ctx.fillStyle = S.markColor;
  ctx.fillRect(-cw*0.44, -ch*0.16, cw*0.84*e2, 82*s);
  ctx.restore();

  ctx.fillStyle = S.inkColor;
  ctx.font = '900 ' + Math.round(72*s) + 'px "PingFang SC","Songti SC",serif';
  ctx.fillText(S.title || '', -cw*0.44, -ch*0.09);

  // Excerpt lines + marker sweep on second line
  const lines = (S.excerpt||'').split('\\n');
  ctx.font = '600 ' + Math.round(34*s) + 'px "PingFang SC",sans-serif';
  lines.slice(0,3).forEach((ln, idx)=>{
    const ly = ch*0.09 + idx*54*s;
    if(idx===1){
      ctx.save(); ctx.globalAlpha = 0.55; ctx.fillStyle = S.markColor;
      ctx.fillRect(-cw*0.44, ly-20*s, cw*0.72*e3, 42*s);
      ctx.restore();
    }
    ctx.fillStyle = S.inkColor;
    ctx.fillText(ln, -cw*0.44, ly);
  });

  // Masking tape corners
  ctx.fillStyle = 'rgba(255,255,255,0.28)';
  ctx.save(); ctx.translate(-cw*0.44, -ch*0.47); ctx.rotate(-0.42); ctx.fillRect(-60*s,-18*s,120*s,36*s); ctx.restore();
  ctx.save(); ctx.translate(cw*0.44, ch*0.46); ctx.rotate(-0.38); ctx.fillRect(-60*s,-18*s,120*s,36*s); ctx.restore();
  ctx.restore();
}
""",
    },
    {
        "filename": "studio_52_拍立得相纸散落堆叠动画_PolaroidStackScatter.html",
        "slug": "studio_52_polaroid_scatter",
        "title_zh": "拍立得相纸散落堆叠动画",
        "title_en": "Polaroid Stack Scatter Animator",
        "subtitle": "支持批量上传本地图片 / 内置抽象胶片画片",
        "badge": "STUDIO 52",
        "init_state": {"count": 5, "spread": 1.0, "speed": 1.0, "bgColor": "#141210", "captions": "01 · MORNING MIST\n02 · GOLDEN HORIZON\n03 · BLUE HOUR ARCH\n04 · RAINY NEON STREET\n05 · AUTUMN LIGHT"},
        "presets": [
            {"label": "暗木桌胶片叠放", "dot": "#d97706", "vals": {"bgColor": "#141210", "spread": 1.0}},
            {"label": "冷灰影棚铺陈", "dot": "#64748b", "vals": {"bgColor": "#181d26", "spread": 1.35}},
            {"label": "暖白奶油相册", "dot": "#e7e5e4", "vals": {"bgColor": "#e7e0d5", "spread": 0.85}},
            {"label": "霓虹暗房散落", "dot": "#38bdf8", "vals": {"bgColor": "#070b14", "spread": 1.2}},
        ],
        "controls_html": """
<div class="lr"><span>上传本地图片 (可多选，留空用内置艺术卡)</span></div>
<input class="txt" type="file" id="imgUpload" accept="image/*" multiple style="padding:4px">
<div class="lr"><span>相纸底部手写题注 (每行一张)</span></div>
<textarea class="txt" data-key="captions" style="min-height:74px"></textarea>
<div class="crow"><span style="font-size:11px;flex:1">桌面底色</span><input type="color" data-key="bgColor"></div>
<div class="swrap"><div class="lr"><span>相纸张数</span><span class="val" id="val_count">5</span></div>
  <input type="range" data-key="count" min="2" max="8" step="1"></div>
<div class="swrap"><div class="lr"><span>散落幅度</span><span class="val" id="val_spread">1.0</span></div>
  <input type="range" data-key="spread" min="0.4" max="1.6" step="0.05"></div>
<div class="swrap"><div class="lr"><span>抛落节奏</span><span class="val" id="val_speed">1.0</span></div>
  <input type="range" data-key="speed" min="0.5" max="2.2" step="0.1" data-unit="x"></div>
""",
        "render_js": """
const userImgs = [];
const PAL = [['#0ea5e9','#1e1b4b','#f59e0b'],['#ec4899','#3b0764','#fb923c'],['#10b981','#064e3b','#fde047'],['#6366f1','#0f172a','#38bdf8'],['#f43f5e','#27272a','#fcd34d']];
function onInit(){
  const inp = document.getElementById('imgUpload');
  inp.onchange = ()=>{
    userImgs.length = 0;
    Array.from(inp.files||[]).slice(0,8).forEach(f=>{
      const im = new Image(); im.src = URL.createObjectURL(f); userImgs.push(im);
    });
    replayAnim(); showToast('已加载 ' + (inp.files?inp.files.length:0) + ' 张本地图片');
  };
}
function drawAbstractArt(ctx, w, h, idx){
  const [c1,c2,c3] = PAL[idx % PAL.length];
  const g = ctx.createLinearGradient(0,0,w,h); g.addColorStop(0,c2); g.addColorStop(1,c1);
  ctx.fillStyle = g; ctx.fillRect(0,0,w,h);
  ctx.fillStyle = c3; ctx.globalAlpha = 0.82;
  ctx.beginPath(); ctx.arc(w*(0.3+0.12*(idx%3)), h*0.36, w*0.18, 0, Math.PI*2); ctx.fill();
  ctx.globalAlpha = 0.55; ctx.fillStyle = '#090d16';
  ctx.beginPath(); ctx.moveTo(0,h); ctx.lineTo(0,h*0.68); ctx.lineTo(w*0.38,h*0.48); ctx.lineTo(w*0.72,h*0.64); ctx.lineTo(w,h*0.44); ctx.lineTo(w,h); ctx.closePath(); ctx.fill();
  ctx.globalAlpha = 1;
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = S.bgColor; ctx.fillRect(0,0,w,h); }
  const n = Math.round(S.count), s = Math.min(w,h)/1080;
  const cw = 370*s, ch = 445*s, pad = 22*s;
  const caps = (S.captions||'').split('\\n');
  for(let i=0;i<n;i++){
    const delay = i * 0.45 / S.speed;
    const p = Math.max(0, Math.min(1, (t - delay) / (0.55 / S.speed)));
    if(p <= 0) continue;
    const ease = 1 - Math.pow(1 - p, 3);
    const angleSeed = ((i*1.73)%1 - 0.5) * 0.48;
    const tx = w*0.5 + (i - (n-1)/2) * 145 * s * S.spread;
    const ty = h*0.5 + Math.sin(i*2.4)*75*s*S.spread;
    const x = tx + (1-ease)*w*0.28*(i%2===0?-1:1);
    const y = ty - (1-ease)*h*0.45;
    const rot = angleSeed + (1-ease)*0.6;
    const sc = 1.32 - 0.32*ease;
    ctx.save();
    ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc);
    ctx.globalAlpha = Math.min(1, p*3);
    ctx.shadowColor = 'rgba(0,0,0,0.48)'; ctx.shadowBlur = 32*s; ctx.shadowOffsetY = 16*s;
    ctx.fillStyle = '#faf8f3'; ctx.fillRect(-cw/2, -ch/2, cw, ch);
    ctx.shadowColor = 'transparent';
    const px = -cw/2 + pad, py = -ch/2 + pad, pw = cw - pad*2, ph = cw - pad*2;
    ctx.save(); ctx.beginPath(); ctx.rect(px,py,pw,ph); ctx.clip();
    const img = userImgs[i];
    if(img && img.complete && img.naturalWidth > 0){
      const ir = img.naturalWidth / img.naturalHeight;
      const dw = ir > 1 ? ph*ir : pw, dh = ir > 1 ? ph : pw/ir;
      ctx.drawImage(img, px+(pw-dw)/2, py+(ph-dh)/2, dw, dh);
    } else {
      ctx.translate(px, py); drawAbstractArt(ctx, pw, ph, i);
    }
    ctx.restore();
    ctx.fillStyle = '#334155'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = '600 ' + Math.round(20*s) + 'px ui-monospace,"PingFang SC",monospace';
    ctx.fillText((caps[i]||('FRAME 0'+(i+1))).trim(), 0, ch/2 - 36*s);
    ctx.restore();
  }
}
""",
    },
]
