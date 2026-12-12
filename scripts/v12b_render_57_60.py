#!/usr/bin/env python3
"""Studio definitions 57..60: Liquid Gradient Mesh Morph, Vintage Sonar/Radar Scope, Architectural Blueprint Draw, Neon Tube Sign."""
from __future__ import annotations

STUDIOS_57_60: list[dict] = [
    {
        "filename": "studio_57_液态渐变网格流光变形台_LiquidGradientMeshMorph.html",
        "slug": "studio_57_liquid_mesh",
        "title_zh": "液态渐变网格流光变形台",
        "title_en": "Liquid Gradient Mesh Morph",
        "subtitle": "多核流体色团缓变 + 细微胶片微粒质感",
        "badge": "STUDIO 57",
        "init_state": {"c1": "#0ea5e9", "c2": "#7c3aed", "c3": "#ec4899", "c4": "#f59e0b", "bg": "#060812", "speed": 0.9, "softness": 0.72, "grain": 0.25},
        "presets": [
            {"label": "极光赛博流体", "dot": "#0ea5e9", "vals": {"c1": "#0ea5e9", "c2": "#7c3aed", "c3": "#ec4899", "c4": "#06b6d4", "bg": "#060812"}},
            {"label": "黑金熔岩晚霞", "dot": "#f59e0b", "vals": {"c1": "#f59e0b", "c2": "#dc2626", "c3": "#7c2d12", "c4": "#fbbf24", "bg": "#0c0705"}},
            {"label": "翡翠玉石流光", "dot": "#10b981", "vals": {"c1": "#10b981", "c2": "#0284c7", "c3": "#14b8a6", "c4": "#84cc16", "bg": "#040d0c"}},
            {"label": "奶油丝绸桃粉", "dot": "#fb7185", "vals": {"c1": "#fb7185", "c2": "#fbbf24", "c3": "#c084fc", "c4": "#38bdf8", "bg": "#1a1423"}},
        ],
        "controls_html": """
<div class="crow"><span style="font-size:11px;flex:1">4 组流光色团</span>
  <input type="color" data-key="c1"><input type="color" data-key="c2"><input type="color" data-key="c3"><input type="color" data-key="c4"></div>
<div class="crow"><span style="font-size:11px;flex:1">深层底色</span><input type="color" data-key="bg"></div>
<div class="swrap"><div class="lr"><span>流动速度</span><span class="val" id="val_speed">0.9</span></div>
  <input type="range" data-key="speed" min="0.1" max="2.5" step="0.1" data-unit="x"></div>
<div class="swrap"><div class="lr"><span>羽化柔焦半径</span><span class="val" id="val_softness">0.72</span></div>
  <input type="range" data-key="softness" min="0.3" max="1.2" step="0.04"></div>
<div class="swrap"><div class="lr"><span>质感微噪点</span><span class="val" id="val_grain">0.25</span></div>
  <input type="range" data-key="grain" min="0" max="0.8" step="0.05"></div>
""",
        "render_js": """
let grainPat = null;
function onInit(){
  const gc = document.createElement('canvas'); gc.width = 128; gc.height = 128;
  const gx = gc.getContext('2d'); const im = gx.createImageData(128,128);
  for(let i=0;i<im.data.length;i+=4){
    const v = Math.floor(Math.random()*255);
    im.data[i]=v; im.data[i+1]=v; im.data[i+2]=v; im.data[i+3]=32;
  }
  gx.putImageData(im,0,0);
  grainPat = ctx.createPattern(gc, 'repeat');
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = S.bg; ctx.fillRect(0,0,w,h); }
  const tt = t * S.speed;
  const blobs = [
    {c:S.c1, x:0.25+0.22*Math.sin(tt*0.72), y:0.30+0.24*Math.cos(tt*0.58), r:0.52},
    {c:S.c2, x:0.74+0.20*Math.cos(tt*0.63), y:0.35+0.22*Math.sin(tt*0.81), r:0.54},
    {c:S.c3, x:0.32+0.24*Math.cos(tt*0.51+1.5), y:0.74+0.18*Math.sin(tt*0.69), r:0.50},
    {c:S.c4, x:0.70+0.22*Math.sin(tt*0.55+2.1), y:0.70+0.20*Math.cos(tt*0.74), r:0.48},
    {c:S.c1, x:0.50+0.26*Math.sin(tt*0.44+3.2), y:0.50+0.26*Math.cos(tt*0.47+1.1), r:0.44},
  ];
  ctx.save();
  ctx.globalCompositeOperation = 'screen';
  const dim = Math.max(w,h);
  blobs.forEach(b=>{
    const rad = dim * b.r * S.softness;
    const g = ctx.createRadialGradient(w*b.x, h*b.y, rad*0.04, w*b.x, h*b.y, rad);
    g.addColorStop(0, b.c); g.addColorStop(0.55, b.c + '66'); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0,0,w,h);
  });
  ctx.restore();
  if(grainPat && S.grain > 0.01){
    ctx.save(); ctx.globalAlpha = S.grain;
    ctx.translate((t*190)%128 - 128, (t*130)%128 - 128);
    ctx.fillStyle = grainPat; ctx.fillRect(0,0,w+256,h+256);
    ctx.restore();
  }
}
""",
    },
    {
        "filename": "studio_58_复古声纳雷达扫描仪_VintageSonarRadarScope.html",
        "slug": "studio_58_sonar_radar",
        "title_zh": "复古声纳雷达扫描仪",
        "title_en": "Vintage Sonar / Radar Scope",
        "subtitle": "荧光余辉扫描扇束 + 回波目标闪烁 + 方位刻度",
        "badge": "STUDIO 58",
        "init_state": {"rpm": 14, "rings": 5, "blips": 9, "color": "#22c55e", "bg": "#030b06", "tag": "SECTOR 07 · DEPTH 240M"},
        "presets": [
            {"label": "经典潜艇荧光绿", "dot": "#22c55e", "vals": {"color": "#22c55e", "bg": "#030b06"}},
            {"label": "深海战术冰蓝", "dot": "#38bdf8", "vals": {"color": "#38bdf8", "bg": "#030912"}},
            {"label": "航空塔台琥珀", "dot": "#f59e0b", "vals": {"color": "#f59e0b", "bg": "#0d0802"}},
            {"label": "红警拦截雷达", "dot": "#f43f5e", "vals": {"color": "#f43f5e", "bg": "#110407"}},
        ],
        "controls_html": """
<div class="lr"><span>雷达左下角代号标牌</span></div>
<input class="txt" data-key="tag">
<div class="crow"><span style="font-size:11px;flex:1">荧光束色 / 屏幕底色</span>
  <input type="color" data-key="color"><input type="color" data-key="bg"></div>
<div class="swrap"><div class="lr"><span>扫描转速 RPM</span><span class="val" id="val_rpm">14</span></div>
  <input type="range" data-key="rpm" min="4" max="36" step="1"></div>
<div class="swrap"><div class="lr"><span>同心距圈数</span><span class="val" id="val_rings">5</span></div>
  <input type="range" data-key="rings" min="3" max="8" step="1"></div>
<div class="swrap"><div class="lr"><span>回波信号点数</span><span class="val" id="val_blips">9</span></div>
  <input type="range" data-key="blips" min="2" max="18" step="1"></div>
""",
        "render_js": """
const TARGETS = Array.from({length:18}, (_,i)=>({
  ang: ((i*2.39996) % (Math.PI*2)),
  dist: 0.18 + ((i*0.37) % 0.72),
  code: 'T-' + String(101 + i*7)
}));
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = S.bg; ctx.fillRect(0,0,w,h); }
  const s = Math.min(w,h)/1080, cx = w*0.5, cy = h*0.5, R = Math.min(w,h)*0.41;
  const sweep = (t * (S.rpm / 60) * Math.PI * 2) % (Math.PI * 2);

  ctx.save();
  // Scope disc & subtle grid
  ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI*2);
  ctx.fillStyle = 'rgba(0,0,0,0.45)'; ctx.fill();
  ctx.lineWidth = 3.2*s; ctx.strokeStyle = S.color; ctx.stroke();

  const rings = Math.round(S.rings);
  ctx.strokeStyle = S.color;
  for(let i=1;i<rings;i++){
    ctx.globalAlpha = 0.28; ctx.lineWidth = 1.5*s;
    ctx.beginPath(); ctx.arc(cx, cy, R*(i/rings), 0, Math.PI*2); ctx.stroke();
  }
  ctx.globalAlpha = 0.24;
  for(let a=0;a<12;a++){
    const rad = a*Math.PI/6;
    ctx.beginPath(); ctx.moveTo(cx,cy); ctx.lineTo(cx+Math.cos(rad)*R, cy+Math.sin(rad)*R); ctx.stroke();
  }
  for(let d=0;d<72;d++){
    const rad = d*Math.PI/36, major = d%6===0;
    ctx.globalAlpha = major ? 0.7 : 0.3; ctx.lineWidth = major ? 2*s : 1*s;
    ctx.beginPath();
    ctx.moveTo(cx+Math.cos(rad)*(R-(major?16:8)*s), cy+Math.sin(rad)*(R-(major?16:8)*s));
    ctx.lineTo(cx+Math.cos(rad)*R, cy+Math.sin(rad)*R); ctx.stroke();
  }

  // Sweeping phosphor fan (segmented alpha wedge)
  const segs = 42, fan = 1.15;
  for(let i=0;i<segs;i++){
    const a1 = sweep - (i/segs)*fan, a2 = sweep - ((i+1)/segs)*fan;
    ctx.globalAlpha = (1 - i/segs) * 0.34;
    ctx.fillStyle = S.color;
    ctx.beginPath(); ctx.moveTo(cx,cy); ctx.arc(cx,cy,R,a2,a1); ctx.closePath(); ctx.fill();
  }
  ctx.globalAlpha = 0.96; ctx.lineWidth = 3.5*s;
  ctx.shadowColor = S.color; ctx.shadowBlur = 18*s;
  ctx.beginPath(); ctx.moveTo(cx,cy); ctx.lineTo(cx+Math.cos(sweep)*R, cy+Math.sin(sweep)*R); ctx.stroke();
  ctx.shadowBlur = 0;

  // Blips with decaying persistence after sweep passes
  const nb = Math.round(S.blips);
  for(let i=0;i<nb;i++){
    const tg = TARGETS[i];
    let diff = sweep - tg.ang;
    while(diff < 0) diff += Math.PI*2;
    const decay = Math.exp(-diff * 0.9);
    const bx = cx + Math.cos(tg.ang)*R*tg.dist, by = cy + Math.sin(tg.ang)*R*tg.dist;
    ctx.globalAlpha = 0.12 + 0.88 * decay;
    ctx.fillStyle = S.color;
    ctx.beginPath(); ctx.arc(bx, by, (5 + decay*5)*s, 0, Math.PI*2); ctx.fill();
    if(decay > 0.35){
      ctx.globalAlpha = decay * 0.65; ctx.lineWidth = 2*s;
      ctx.beginPath(); ctx.arc(bx, by, (10 + (1-decay)*34)*s, 0, Math.PI*2); ctx.stroke();
      ctx.font = '700 ' + Math.round(16*s) + 'px ui-monospace,monospace';
      ctx.fillText(tg.code, bx + 14*s, by - 8*s);
    }
  }

  // Telemetry HUD text
  ctx.globalAlpha = 0.85; ctx.fillStyle = S.color;
  ctx.font = '700 ' + Math.round(22*s) + 'px ui-monospace,monospace';
  ctx.textAlign = 'left'; ctx.fillText(S.tag || '', w*0.05, h*0.92);
  const deg = Math.round((sweep * 180 / Math.PI)) % 360;
  ctx.textAlign = 'right'; ctx.fillText('AZM ' + String(deg).padStart(3,'0') + '° · LOCK', w*0.95, h*0.92);
  ctx.restore();
}
""",
    },
    {
        "filename": "studio_59_建筑工程蓝图线条绘制器_ArchitecturalBlueprintDraw.html",
        "slug": "studio_59_blueprint_draw",
        "title_zh": "建筑工程蓝图线条绘制器",
        "title_en": "Architectural Blueprint Line-Draw",
        "subtitle": "氰版工程蓝图逐笔勾勒 + 尺寸标尺 + 图框铭牌",
        "badge": "STUDIO 59",
        "init_state": {"plan": "arch", "title": "STRUCTURAL PAVILION ELEVATION", "scaleTag": "SCALE 1:100 · DWG-2026-A", "bg": "#0b2447", "line": "#e0f2fe", "accent": "#38bdf8", "speed": 1.0},
        "presets": [
            {"label": "经典氰版蓝图", "dot": "#0284c7", "vals": {"bg": "#0b2447", "line": "#e0f2fe", "accent": "#38bdf8"}},
            {"label": "暗黑CAD青线", "dot": "#22d3ee", "vals": {"bg": "#090d14", "line": "#67e8f9", "accent": "#f59e0b"}},
            {"label": "羊皮纸建筑墨线", "dot": "#d6cbb5", "vals": {"bg": "#f0e8d8", "line": "#1e293b", "accent": "#b91c1c"}},
            {"label": "深绿制图板白线", "dot": "#10b981", "vals": {"bg": "#082920", "line": "#ecfdf5", "accent": "#34d399"}},
        ],
        "controls_html": """
<div class="lr"><span>建筑图样类型</span></div>
<select class="txt" data-key="plan">
  <option value="arch">现代拱桥与展馆立面 (Elevation)</option>
  <option value="tower">桁架高塔结构图 (Truss Tower)</option>
  <option value="plan">对称庭院平面图 (Floor Plan)</option>
</select>
<div class="lr"><span>图纸主标题</span></div>
<input class="txt" data-key="title">
<div class="lr"><span>比例尺编号</span></div>
<input class="txt" data-key="scaleTag">
<div class="crow"><span style="font-size:11px;flex:1">底色 / 主线条 / 标注色</span>
  <input type="color" data-key="bg"><input type="color" data-key="line"><input type="color" data-key="accent"></div>
<div class="swrap"><div class="lr"><span>绘制速度</span><span class="val" id="val_speed">1.0</span></div>
  <input type="range" data-key="speed" min="0.4" max="2.5" step="0.1" data-unit="x"></div>
""",
        "render_js": """
function getSegments(plan, w, h){
  const cx=w*0.5, cy=h*0.52, u=Math.min(w,h)*0.001;
  const segs = [];
  const L = (x1,y1,x2,y2,acc)=>segs.push({x1:cx+x1*u,y1:cy+y1*u,x2:cx+x2*u,y2:cy+y2*u,acc:!!acc});
  if(plan==='tower'){
    L(-220,260,220,260); L(-150,260,-70,-280); L(150,260,70,-280); L(-70,-280,70,-280);
    L(0,-350,0,-280,true); L(-55,-280,0,-350); L(55,-280,0,-350);
    for(let i=0;i<6;i++){
      const y1=260-i*90, y2=260-(i+1)*90;
      const w1=150-i*13.3, w2=150-(i+1)*13.3;
      L(-w1,y1,w1,y1); L(-w1,y1,w2,y2,true); L(w1,y1,-w2,y2,true);
    }
    L(-280,260,-280,-280,true); L(-295,260,-265,260,true); L(-295,-280,-265,-280,true);
  } else if(plan==='plan'){
    L(-340,-220,340,-220); L(340,-220,340,220); L(340,220,-340,220); L(-340,220,-340,-220);
    L(-310,-190,310,-190); L(310,-190,310,190); L(310,190,-310,190); L(-310,190,-310,-190);
    L(-120,-190,-120,190); L(120,-190,120,190); L(-310,0,-120,0); L(120,0,310,0);
    for(let a=0;a<24;a++){
      const r1=a*Math.PI/12, r2=(a+1)*Math.PI/12;
      L(Math.cos(r1)*82, Math.sin(r1)*82, Math.cos(r2)*82, Math.sin(r2)*82, true);
    }
    L(-340,275,340,275,true); L(-340,260,-340,290,true); L(340,260,340,290,true);
  } else {
    L(-420,210,420,210); L(-360,210,-360,-90); L(360,210,360,-90); L(-390,-90,390,-90);
    L(-390,-90,0,-250); L(390,-90,0,-250); L(-320,-90,0,-215,true); L(320,-90,0,-215,true);
    for(let x=-280;x<=280;x+=112){ L(x,210,x,-90); L(x+20,210,x+20,-90); }
    for(let a=0;a<20;a++){
      const t1=Math.PI+a*Math.PI/20, t2=Math.PI+(a+1)*Math.PI/20;
      L(Math.cos(t1)*135, 210+Math.sin(t1)*135, Math.cos(t2)*135, 210+Math.sin(t2)*135, true);
    }
    L(-420,275,420,275,true); L(-420,258,-420,292,true); L(420,258,420,292,true);
  }
  return segs;
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = S.bg; ctx.fillRect(0,0,w,h); }
  const s = Math.min(w,h)/1080;
  // Blueprint minor & major grid
  ctx.save();
  ctx.strokeStyle = S.line;
  for(let x=0;x<w;x+=36*s){ ctx.globalAlpha = 0.06; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,h); ctx.stroke(); }
  for(let y=0;y<h;y+=36*s){ ctx.globalAlpha = 0.06; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(w,y); ctx.stroke(); }
  for(let x=0;x<w;x+=180*s){ ctx.globalAlpha = 0.14; ctx.lineWidth=1.4; ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,h); ctx.stroke(); }
  for(let y=0;y<h;y+=180*s){ ctx.globalAlpha = 0.14; ctx.lineWidth=1.4; ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(w,y); ctx.stroke(); }

  // Outer engineering border
  ctx.globalAlpha = 0.6; ctx.lineWidth = 2.4*s;
  ctx.strokeRect(42*s, 42*s, w-84*s, h-84*s);

  const segs = getSegments(S.plan, w, h);
  const progress = Math.min(1, (t * S.speed) / 3.4) * segs.length;
  ctx.lineCap = 'round';
  segs.forEach((sg, idx)=>{
    const local = Math.max(0, Math.min(1, progress - idx));
    if(local <= 0) return;
    const ex = sg.x1 + (sg.x2 - sg.x1)*local;
    const ey = sg.y1 + (sg.y2 - sg.y1)*local;
    ctx.globalAlpha = sg.acc ? 0.92 : 0.96;
    ctx.strokeStyle = sg.acc ? S.accent : S.line;
    ctx.lineWidth = (sg.acc ? 2.4 : 3.4) * s;
    ctx.beginPath(); ctx.moveTo(sg.x1, sg.y1); ctx.lineTo(ex, ey); ctx.stroke();
    if(local < 1){
      ctx.fillStyle = '#ffffff';
      ctx.beginPath(); ctx.arc(ex, ey, 5.5*s, 0, Math.PI*2); ctx.fill();
    }
  });

  // Title block bottom-right
  const tbW = 460*s, tbH = 92*s, tbx = w-42*s-tbW, tby = h-42*s-tbH;
  ctx.globalAlpha = 0.78; ctx.strokeStyle = S.line; ctx.lineWidth = 2*s;
  ctx.strokeRect(tbx, tby, tbW, tbH);
  ctx.fillStyle = S.line; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.font = '700 ' + Math.round(22*s) + 'px ui-monospace,monospace';
  ctx.fillText(S.title || '', tbx + 20*s, tby + 34*s);
  ctx.fillStyle = S.accent;
  ctx.font = '600 ' + Math.round(16*s) + 'px ui-monospace,monospace';
  ctx.fillText(S.scaleTag || '', tbx + 20*s, tby + 66*s);
  ctx.restore();
}
""",
    },
    {
        "filename": "studio_60_霓虹灯管招牌闪烁构建器_NeonTubeSignBuilder.html",
        "slug": "studio_60_neon_sign",
        "title_zh": "霓虹灯管招牌闪烁构建器",
        "title_en": "Neon Tube Sign Flicker Builder",
        "subtitle": "多层辉光玻璃灯管 + 真实电流启动闪烁包络",
        "badge": "STUDIO 60",
        "init_state": {"line1": "OPEN NIGHT", "line2": "CINEMA LOUNGE · 24H", "frame": "rounded", "c1": "#ff2a85", "c2": "#00e5ff", "bg": "#09070d", "flicker": 0.65, "glow": 1.1},
        "presets": [
            {"label": "港风粉青霓虹", "dot": "#ff2a85", "vals": {"c1": "#ff2a85", "c2": "#00e5ff", "bg": "#09070d"}},
            {"label": "暖金爵士酒吧", "dot": "#fbbf24", "vals": {"c1": "#fbbf24", "c2": "#f97316", "bg": "#0d0905"}},
            {"label": "赛博紫蓝电音", "dot": "#a855f7", "vals": {"c1": "#c084fc", "c2": "#38bdf8", "bg": "#070611"}},
            {"label": "荧光翠绿夜市", "dot": "#22c55e", "vals": {"c1": "#4ade80", "c2": "#facc15", "bg": "#050c07"}},
        ],
        "controls_html": """
<div class="lr"><span>主霓虹灯文字</span></div>
<input class="txt" data-key="line1">
<div class="lr"><span>副标语文字</span></div>
<input class="txt" data-key="line2">
<div class="lr"><span>灯管外框造型</span></div>
<select class="txt" data-key="frame">
  <option value="rounded">经典圆角双灯管框</option>
  <option value="diamond">复古菱形灯框</option>
  <option value="circle">圆形徽章灯环</option>
  <option value="none">无外框纯文字</option>
</select>
<div class="crow"><span style="font-size:11px;flex:1">主灯色 / 副灯色 / 墙面底</span>
  <input type="color" data-key="c1"><input type="color" data-key="c2"><input type="color" data-key="bg"></div>
<div class="swrap"><div class="lr"><span>辉光扩散强度</span><span class="val" id="val_glow">1.1</span></div>
  <input type="range" data-key="glow" min="0.3" max="2.0" step="0.1"></div>
<div class="swrap"><div class="lr"><span>电流闪烁频度</span><span class="val" id="val_flicker">0.65</span></div>
  <input type="range" data-key="flicker" min="0" max="1" step="0.05"></div>
""",
        "render_js": """
function drawNeonStroke(ctx, drawFn, color, lw, power, glow){
  ctx.save();
  ctx.lineJoin='round'; ctx.lineCap='round';
  ctx.strokeStyle = color; ctx.shadowColor = color;
  ctx.globalAlpha = 0.28 * power; ctx.shadowBlur = 48 * glow; ctx.lineWidth = lw * 2.2; drawFn();
  ctx.globalAlpha = 0.65 * power; ctx.shadowBlur = 22 * glow; ctx.lineWidth = lw * 1.15; drawFn();
  ctx.globalAlpha = 0.96 * power; ctx.shadowBlur = 8 * glow; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = lw * 0.42; drawFn();
  ctx.restore();
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  const s = Math.min(w,h)/1080;
  if(!S.alpha){
    ctx.fillStyle = S.bg; ctx.fillRect(0,0,w,h);
    // Subtle dark brick texture
    ctx.strokeStyle = 'rgba(255,255,255,0.035)'; ctx.lineWidth = 2*s;
    const bh = 44*s, bw = 110*s;
    for(let r=0; r*bh < h; r++){
      const y = r*bh; ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(w,y); ctx.stroke();
      const off = (r%2)*bw*0.5;
      for(let x=-bw; x<w+bw; x+=bw){ ctx.beginPath(); ctx.moveTo(x+off,y); ctx.lineTo(x+off,y+bh); ctx.stroke(); }
    }
  }
  const buzz = Math.sin(t*53)*Math.sin(t*19.7)*Math.sin(t*3.1);
  const dip = (S.flicker > 0.02 && buzz > (1 - S.flicker*0.42)) ? 0.25 : 1.0;
  const startEnv = t < 0.7 ? (Math.sin(t*38) > 0 ? 0.9 : 0.2) : 1.0;
  const pwr = dip * startEnv;

  // Ambient wall bounce glow
  if(!S.alpha){
    const ag = ctx.createRadialGradient(w*0.5,h*0.5,40,w*0.5,h*0.5,Math.min(w,h)*0.55);
    ag.addColorStop(0, S.c1 + '38'); ag.addColorStop(0.5, S.c2 + '18'); ag.addColorStop(1,'rgba(0,0,0,0)');
    ctx.save(); ctx.globalAlpha = pwr; ctx.fillStyle = ag; ctx.fillRect(0,0,w,h); ctx.restore();
  }

  // Outer tube frame
  const fw = w*0.64, fh = h*0.46;
  if(S.frame !== 'none'){
    drawNeonStroke(ctx, ()=>{
      ctx.beginPath();
      if(S.frame==='rounded') ctx.roundRect(w*0.5-fw/2, h*0.5-fh/2, fw, fh, 46*s);
      else if(S.frame==='circle') ctx.arc(w*0.5, h*0.5, Math.min(w,h)*0.36, 0, Math.PI*2);
      else { ctx.moveTo(w*0.5,h*0.16); ctx.lineTo(w*0.84,h*0.5); ctx.lineTo(w*0.5,h*0.84); ctx.lineTo(w*0.16,h*0.5); ctx.closePath(); }
      ctx.stroke();
    }, S.c2, 10*s, pwr, S.glow);
  }

  // Main neon text
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = '800 ' + Math.round(118*s) + 'px -apple-system,"PingFang SC",sans-serif';
  drawNeonStroke(ctx, ()=>{ ctx.strokeText(S.line1||'', w*0.5, h*0.45); }, S.c1, 7*s, pwr, S.glow);

  ctx.font = '700 ' + Math.round(36*s) + 'px ui-monospace,"PingFang SC",monospace';
  drawNeonStroke(ctx, ()=>{ ctx.strokeText(S.line2||'', w*0.5, h*0.59); }, S.c2, 3.8*s, Math.min(1, pwr+0.15), S.glow*0.9);
}
""",
    },
]
