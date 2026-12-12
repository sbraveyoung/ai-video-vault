#!/usr/bin/env python3
"""Studio definitions 69..72: Ancient Seal Stamp Press, Live Weather Overlay Mixer, Bauhaus Poster Motion, Seamless Tileable Texture Generator."""
from __future__ import annotations

STUDIOS_69_72: list[dict] = [
    {
        "filename": "studio_69_古风篆刻印章盖章动画生成器_AncientSealStampAnimator.html",
        "slug": "studio_69_ancient_seal_stamp",
        "title_zh": "古风篆刻印章盖章动画生成器",
        "title_en": "Ancient Seal Stamp Press Animator",
        "subtitle": "朱文/白文四字篆印 + 落印冲击震动 + 宣纸石刻残边质感",
        "badge": "STUDIO 69",
        "init_state": {"chars": "清风朗月", "style": "yin", "shape": "square", "inkColor": "#b8221e", "paperColor": "#efe6d3", "distress": 0.55, "size": 340},
        "presets": [
            {"label": "朱砂白文方印", "dot": "#b8221e", "vals": {"style": "yin", "shape": "square", "inkColor": "#b8221e", "paperColor": "#efe6d3"}},
            {"label": "丹红朱文细框", "dot": "#dc2626", "vals": {"style": "yang", "shape": "square", "inkColor": "#c42820", "paperColor": "#f4ecd9"}},
            {"label": "古籍朱文圆章", "dot": "#991b1b", "vals": {"style": "yang", "shape": "circle", "inkColor": "#a81d1a", "paperColor": "#e9dec6"}},
            {"label": "暗金御玺印记", "dot": "#d97706", "vals": {"style": "yin", "shape": "square", "inkColor": "#d49b38", "paperColor": "#111318"}},
        ],
        "controls_html": """
<div class="lr"><span>印章铭文 (推荐 2 或 4 个汉字)</span></div>
<input class="txt" data-key="chars" maxlength="4">
<div class="lr"><span>篆刻阴阳文样式</span></div>
<select class="txt" data-key="style">
  <option value="yin">白文印 (红底白字 · 雄浑厚重)</option>
  <option value="yang">朱文印 (白底红框红字 · 清雅疏朗)</option>
</select>
<div class="lr"><span>印面轮廓</span></div>
<select class="txt" data-key="shape">
  <option value="square">经典古风方印</option>
  <option value="circle">雅致引首圆章</option>
</select>
<div class="crow"><span style="font-size:11px;flex:1">印泥朱砂色 / 宣纸底色</span>
  <input type="color" data-key="inkColor"><input type="color" data-key="paperColor"></div>
<div class="swrap"><div class="lr"><span>印面尺寸</span><span class="val" id="val_size">340</span></div>
  <input type="range" data-key="size" min="180" max="520" step="10" data-unit="px"></div>
<div class="swrap"><div class="lr"><span>石刻残边做旧</span><span class="val" id="val_distress">0.55</span></div>
  <input type="range" data-key="distress" min="0" max="1" step="0.05"></div>
""",
        "render_js": """
const CHIPS = Array.from({length:140}, (_,i)=>({
  x: ((Math.sin(i*19.3)*43758.5)%1 + 1)%1 - 0.5,
  y: ((Math.sin(i*67.1)*24634.6)%1 + 1)%1 - 0.5,
  r: 2 + (i*5)%7
}));
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){
    ctx.fillStyle = S.paperColor; ctx.fillRect(0,0,w,h);
    const vg = ctx.createRadialGradient(w*0.5,h*0.5,w*0.1,w*0.5,h*0.5,w*0.72);
    vg.addColorStop(0,'rgba(255,255,255,0.08)'); vg.addColorStop(1,'rgba(0,0,0,0.18)');
    ctx.fillStyle = vg; ctx.fillRect(0,0,w,h);
  }
  const s = Math.min(w,h)/1080, sz = S.size * s;
  const hitT = 0.42;
  const p = Math.min(1, t / hitT);
  const scale = p < 1 ? (2.1 - 1.1 * (p*p)) : (1 + Math.exp(-(t-hitT)*14)*Math.sin((t-hitT)*42)*0.05);
  const shake = (t >= hitT && t < hitT + 0.25) ? Math.sin((t-hitT)*95)*(1-(t-hitT)/0.25)*9*s : 0;

  ctx.save();
  ctx.translate(w*0.5 + shake, h*0.5 + shake*0.5);
  ctx.rotate(-0.04);
  ctx.scale(scale, scale);
  ctx.globalAlpha = Math.min(1, p * 1.4);

  const r = sz*0.5;
  ctx.beginPath();
  if(S.shape==='circle') ctx.arc(0, 0, r, 0, Math.PI*2);
  else ctx.roundRect(-r, -r, sz, sz, sz*0.07);

  if(S.style === 'yin'){
    ctx.fillStyle = S.inkColor; ctx.fill();
  } else {
    ctx.lineWidth = sz * 0.055; ctx.strokeStyle = S.inkColor; ctx.stroke();
    ctx.lineWidth = sz * 0.015; ctx.beginPath();
    if(S.shape==='circle') ctx.arc(0,0,r-sz*0.06,0,Math.PI*2);
    else ctx.roundRect(-r+sz*0.06,-r+sz*0.06,sz*0.88,sz*0.88,sz*0.04);
    ctx.stroke();
  }

  // Traditional seal reading order: top-right, bottom-right, top-left, bottom-left
  const cs = Array.from((S.chars||'印章').trim()).slice(0,4);
  ctx.fillStyle = S.style==='yin' ? (S.alpha ? '#ffffff' : S.paperColor) : S.inkColor;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const fontFam = '"Songti SC","STKaiti","STFangsong","PingFang SC",serif';
  if(cs.length <= 2){
    ctx.font = '900 ' + Math.round(sz*0.36) + 'px ' + fontFam;
    cs.forEach((ch,i)=>ctx.fillText(ch, (i===0?1:-1)*sz*0.20, 0));
  } else {
    ctx.font = '900 ' + Math.round(sz*0.33) + 'px ' + fontFam;
    const pos = [[0.21,-0.21],[0.21,0.22],[-0.21,-0.21],[-0.21,0.22]];
    cs.forEach((ch,i)=>ctx.fillText(ch, pos[i][0]*sz, pos[i][1]*sz));
  }

  // Carved stone distress chips
  if(S.distress > 0.02){
    ctx.fillStyle = S.alpha ? 'rgba(0,0,0,0.25)' : S.paperColor;
    ctx.globalAlpha = 0.65 * S.distress;
    const cnt = Math.round(CHIPS.length * S.distress);
    for(let i=0;i<cnt;i++){
      const c = CHIPS[i];
      ctx.beginPath(); ctx.arc(c.x*sz*0.98, c.y*sz*0.98, c.r*s, 0, Math.PI*2); ctx.fill();
    }
  }
  ctx.restore();

  // Impact dust halo burst on stamp contact
  if(t >= hitT && t < hitT + 0.65){
    const u = (t - hitT) / 0.65;
    ctx.save(); ctx.globalAlpha = (1-u)*0.45; ctx.strokeStyle = S.inkColor; ctx.lineWidth = (1-u)*6*s;
    ctx.beginPath(); ctx.arc(w*0.5, h*0.5, sz*0.52 + u*sz*0.32, 0, Math.PI*2); ctx.stroke();
    ctx.restore();
  }
}
""",
    },
    {
        "filename": "studio_70_实时气象叠层混合器_LiveWeatherOverlayMixer.html",
        "slug": "studio_70_weather_mixer",
        "title_zh": "实时气象叠层混合器",
        "title_en": "Live Weather Overlay Mixer",
        "subtitle": "暴雨 + 飞雪 + 流动浓雾 + 随机闪电实时混合 -> 直接录制 WebM 叠加视频",
        "badge": "STUDIO 70",
        "init_state": {"rain": 0.72, "snow": 0.15, "fog": 0.45, "lightning": 0.45, "wind": 0.3, "bg": "#060a14"},
        "presets": [
            {"label": "暴风雨闪电夜", "dot": "#38bdf8", "vals": {"rain": 0.95, "snow": 0.0, "fog": 0.48, "lightning": 0.85, "wind": 0.65}},
            {"label": "静谧寒冬鹅毛雪", "dot": "#e2e8f0", "vals": {"rain": 0.0, "snow": 0.9, "fog": 0.35, "lightning": 0.0, "wind": 0.25}},
            {"label": "山谷晨雾细雨", "dot": "#94a3b8", "vals": {"rain": 0.35, "snow": 0.0, "fog": 0.85, "lightning": 0.0, "wind": 0.12}},
            {"label": "风雪雷电极境", "dot": "#a855f7", "vals": {"rain": 0.45, "snow": 0.75, "fog": 0.65, "lightning": 0.7, "wind": 0.8}},
        ],
        "controls_html": """
<div class="swrap"><div class="lr"><span>雨势密度 Rain</span><span class="val" id="val_rain">0.72</span></div>
  <input type="range" data-key="rain" min="0" max="1" step="0.05"></div>
<div class="swrap"><div class="lr"><span>降雪密度 Snow</span><span class="val" id="val_snow">0.15</span></div>
  <input type="range" data-key="snow" min="0" max="1" step="0.05"></div>
<div class="swrap"><div class="lr"><span>流动雾气 Fog</span><span class="val" id="val_fog">0.45</span></div>
  <input type="range" data-key="fog" min="0" max="1" step="0.05"></div>
<div class="swrap"><div class="lr"><span>雷电闪光频度 Lightning</span><span class="val" id="val_lightning">0.45</span></div>
  <input type="range" data-key="lightning" min="0" max="1" step="0.05"></div>
<div class="swrap"><div class="lr"><span>风向倾斜角 Wind</span><span class="val" id="val_wind">0.3</span></div>
  <input type="range" data-key="wind" min="-1" max="1" step="0.05"></div>
<div class="crow"><span style="font-size:11px;flex:1">暗底颜色 (可切透明底导 Alpha WebM)</span><input type="color" data-key="bg"></div>
""",
        "render_js": """
const DROPS = Array.from({length:360}, (_,i)=>({x:(i*0.6180339)%1, y:(i*0.381966)%1, spd:0.85+(i%7)*0.18, len:22+(i%5)*11}));
const FLAKES = Array.from({length:240}, (_,i)=>({x:(i*0.75487)%1, y:(i*0.56984)%1, r:2+(i%6)*1.4, spd:0.12+(i%5)*0.04, ph:i*1.3}));
function renderFrame(ctx, w, h, t, dt){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = S.bg; ctx.fillRect(0,0,w,h); }
  const s = Math.min(w,h)/1080;

  // Lightning burst & jagged bolt
  let flash = 0;
  if(S.lightning > 0.05){
    const cycle = t * (0.4 + S.lightning * 0.9);
    const f = cycle - Math.floor(cycle);
    if(f < 0.075){
      flash = Math.sin((f/0.075)*Math.PI) * (0.45 + 0.55*S.lightning);
      ctx.fillStyle = 'rgba(200,228,255,' + (flash * 0.36) + ')';
      ctx.fillRect(0,0,w,h);
      ctx.save(); ctx.strokeStyle = 'rgba(230,245,255,' + Math.min(1, flash*1.4) + ')';
      ctx.shadowColor = '#7dd3fc'; ctx.shadowBlur = 24*s; ctx.lineWidth = 3.6*s;
      let bx = w * (0.2 + ((Math.floor(cycle)*0.618)%0.6)), by = 0;
      ctx.beginPath(); ctx.moveTo(bx, by);
      for(let k=1;k<=12;k++){
        bx += Math.sin(k*9.3 + Math.floor(cycle)*5)*52*s; by = (k/12)*h*0.72;
        ctx.lineTo(bx, by);
      }
      ctx.stroke(); ctx.restore();
    }
  }

  // Drifting mist / fog layers
  if(S.fog > 0.02){
    for(let i=0;i<5;i++){
      const fx = ((t*(0.03 + i*0.012)*(S.wind>=0?1:-1) + i*0.23)%1.4 - 0.2) * w;
      const fy = h*(0.45 + i*0.13);
      const rad = w*0.42;
      const g = ctx.createRadialGradient(fx, fy, 10, fx, fy, rad);
      g.addColorStop(0,'rgba(210,225,245,' + (0.16*S.fog) + ')'); g.addColorStop(1,'rgba(210,225,245,0)');
      ctx.fillStyle = g; ctx.fillRect(0,0,w,h);
    }
  }

  // Rain streaks
  const rn = Math.round(DROPS.length * S.rain);
  ctx.strokeStyle = 'rgba(186,230,253,0.58)'; ctx.lineWidth = 1.6*s; ctx.lineCap = 'round';
  ctx.beginPath();
  for(let i=0;i<rn;i++){
    const d = DROPS[i];
    if(S.playing){ d.y = (d.y + dt*d.spd*1.45)%1; d.x = (d.x + dt*S.wind*0.45 + 1)%1; }
    const x1 = d.x*w, y1 = d.y*h;
    ctx.moveTo(x1, y1); ctx.lineTo(x1 + S.wind*26*s, y1 + d.len*s);
  }
  ctx.stroke();

  // Snow flakes
  const sn = Math.round(FLAKES.length * S.snow);
  ctx.fillStyle = 'rgba(248,250,252,0.82)';
  for(let i=0;i<sn;i++){
    const f = FLAKES[i];
    if(S.playing){ f.y = (f.y + dt*f.spd)%1; f.x = (f.x + dt*(S.wind*0.16 + Math.sin(t*1.5+f.ph)*0.03) + 1)%1; }
    ctx.beginPath(); ctx.arc(f.x*w, f.y*h, f.r*s, 0, Math.PI*2); ctx.fill();
  }
}
""",
    },
    {
        "filename": "studio_71_包豪斯几何海报动态工作室_BauhausPosterMotionStudio.html",
        "slug": "studio_71_bauhaus_poster",
        "title_zh": "包豪斯几何海报动态工作室",
        "title_en": "Geometric Bauhaus Poster Motion Studio",
        "subtitle": "现代主义红黄蓝几何构成 + 旋转圆弧与动态排版",
        "badge": "STUDIO 71",
        "init_state": {"headline": "BAUHAUS", "sub": "FORM FOLLOWS MOTION · 1919–2026", "c1": "#d92b2b", "c2": "#f2b705", "c3": "#1d4ed8", "paper": "#f2ece1", "ink": "#141414", "speed": 1.0},
        "presets": [
            {"label": "经典魏玛三原色", "dot": "#d92b2b", "vals": {"c1": "#d92b2b", "c2": "#f2b705", "c3": "#1d4ed8", "paper": "#f2ece1", "ink": "#141414"}},
            {"label": "瑞士红黑构成", "dot": "#dc2626", "vals": {"c1": "#dc2626", "c2": "#18181b", "c3": "#a1a1aa", "paper": "#fafaf9", "ink": "#09090b"}},
            {"label": "午夜赛博包豪斯", "dot": "#38bdf8", "vals": {"c1": "#f43f5e", "c2": "#facc15", "c3": "#38bdf8", "paper": "#0c1018", "ink": "#f8fafc"}},
            {"label": "复古暖陶青绿", "dot": "#0d9488", "vals": {"c1": "#c2410c", "c2": "#eab308", "c3": "#0d9488", "paper": "#efe6d5", "ink": "#1c1917"}},
        ],
        "controls_html": """
<div class="lr"><span>海报主标</span></div><input class="txt" data-key="headline">
<div class="lr"><span>底部副标</span></div><input class="txt" data-key="sub">
<div class="crow"><span style="font-size:11px;flex:1">红 / 黄 / 蓝 / 底纸 / 墨线</span>
  <input type="color" data-key="c1"><input type="color" data-key="c2"><input type="color" data-key="c3"><input type="color" data-key="paper"><input type="color" data-key="ink"></div>
<div class="swrap"><div class="lr"><span>几何律动速度</span><span class="val" id="val_speed">1.0</span></div>
  <input type="range" data-key="speed" min="0.2" max="2.5" step="0.1" data-unit="x"></div>
""",
        "render_js": """
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = S.paper; ctx.fillRect(0,0,w,h); }
  const tt = t * S.speed, s = Math.min(w,h)/1080;
  const cx = w*0.5, cy = h*0.48, u = Math.min(w,h)*0.22;

  ctx.save();
  // Bauhaus structural grid
  ctx.strokeStyle = S.ink; ctx.globalAlpha = 0.14; ctx.lineWidth = 2*s;
  for(let i=1;i<6;i++){
    ctx.beginPath(); ctx.moveTo(w*i/6, 0); ctx.lineTo(w*i/6, h); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, h*i/6); ctx.lineTo(w, h*i/6); ctx.stroke();
  }
  ctx.globalAlpha = 1;

  // Kinetic Blue Quarter-Disc
  ctx.save(); ctx.translate(cx - u*0.65, cy - u*0.2); ctx.rotate(Math.sin(tt*0.7)*0.45);
  ctx.fillStyle = S.c3; ctx.beginPath(); ctx.moveTo(0,0); ctx.arc(0,0,u*1.35,-Math.PI*0.5,Math.PI*0.5); ctx.closePath(); ctx.fill();
  ctx.restore();

  // Kinetic Yellow Circle orbiting slightly
  ctx.fillStyle = S.c2;
  ctx.beginPath(); ctx.arc(cx + u*0.58 + Math.cos(tt*0.9)*u*0.18, cy - u*0.42 + Math.sin(tt*0.9)*u*0.14, u*0.76, 0, Math.PI*2); ctx.fill();

  // Kinetic Red Triangle
  ctx.save(); ctx.translate(cx - u*0.15, cy + u*0.55); ctx.rotate(Math.sin(tt*0.55)*0.12);
  ctx.fillStyle = S.c1; ctx.beginPath(); ctx.moveTo(0,-u*0.95); ctx.lineTo(u*0.92,u*0.65); ctx.lineTo(-u*0.92,u*0.65); ctx.closePath(); ctx.fill();
  ctx.restore();

  // Heavy Bauhaus Black Bars & Concentric Ring
  ctx.fillStyle = S.ink;
  ctx.fillRect(cx - u*1.55, cy + u*0.12 + Math.sin(tt*1.2)*18*s, u*3.1, 22*s);
  ctx.strokeStyle = S.ink; ctx.lineWidth = 14*s;
  ctx.beginPath(); ctx.arc(cx + u*0.58, cy - u*0.42, u*0.42 + Math.sin(tt*1.4)*14*s, 0, Math.PI*2); ctx.stroke();

  // Bold Geometric Poster Typography
  ctx.fillStyle = S.ink; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.font = '900 ' + Math.round(92*s) + 'px -apple-system,"Helvetica Neue",sans-serif';
  ctx.fillText(S.headline || '', w*0.07, h*0.13);
  ctx.fillStyle = S.c1; ctx.fillRect(w*0.07, h*0.86, w*0.86, 6*s);
  ctx.fillStyle = S.ink;
  ctx.font = '700 ' + Math.round(24*s) + 'px ui-monospace,monospace';
  ctx.fillText(S.sub || '', w*0.07, h*0.91);
  ctx.restore();
}
""",
    },
    {
        "filename": "studio_72_无缝平铺程序化纹理生成器_SeamlessTileTextureGenerator.html",
        "slug": "studio_72_seamless_tile_texture",
        "title_zh": "无缝平铺程序化纹理生成器",
        "title_en": "Seamless Tileable Texture Generator",
        "subtitle": "真周期性无缝平铺算法 (大理石/石材/拉丝金属/水磨石/电路) + 2x2 拼缝质检 + PNG 导出",
        "badge": "STUDIO 72",
        "default_aspect": "1:1",
        "init_state": {"pattern": "voronoi", "scale": 6, "seed": 42, "tile2x2": True, "c1": "#0f172a", "c2": "#38bdf8", "c3": "#e2e8f0", "exportSize": 1024},
        "presets": [
            {"label": "冷蓝晶石 Voronoi", "dot": "#38bdf8", "vals": {"pattern": "voronoi", "c1": "#0f172a", "c2": "#38bdf8", "c3": "#e2e8f0", "scale": 6}},
            {"label": "鎏金大理石脉纹", "dot": "#f59e0b", "vals": {"pattern": "marble", "c1": "#111318", "c2": "#d97706", "c3": "#fef3c7", "scale": 4}},
            {"label": "水磨石建筑颗粒", "dot": "#fb7185", "vals": {"pattern": "terrazzo", "c1": "#ece7df", "c2": "#e11d48", "c3": "#0f766e", "scale": 8}},
            {"label": "拉丝钛合金纹理", "dot": "#94a3b8", "vals": {"pattern": "brushed", "c1": "#1e293b", "c2": "#64748b", "c3": "#cbd5e1", "scale": 7}},
        ],
        "controls_html": """
<div class="lr"><span>无缝纹理算法类型</span></div>
<select class="txt" data-key="pattern">
  <option value="voronoi">周期性 Voronoi 晶体石纹</option>
  <option value="marble">无缝周期性大理石流脉</option>
  <option value="terrazzo">建筑水磨石颗粒斑点</option>
  <option value="brushed">无缝水平拉丝金属质感</option>
  <option value="herringbone">几何人字拼花砖纹</option>
  <option value="circuit">科技周期电路网格</option>
</select>
<div class="crow"><span style="font-size:11px;flex:1">底色 / 主纹色 / 高光色</span>
  <input type="color" data-key="c1"><input type="color" data-key="c2"><input type="color" data-key="c3"></div>
<div class="swrap"><div class="lr"><span>周期密度 (整数保证绝对无缝)</span><span class="val" id="val_scale">6</span></div>
  <input type="range" data-key="scale" min="2" max="14" step="1"></div>
<div class="swrap"><div class="lr"><span>随机种子</span><span class="val" id="val_seed">42</span></div>
  <input type="range" data-key="seed" min="1" max="99" step="1"></div>
<div class="lr"><span>导出无缝单砖分辨率</span></div>
<select class="txt" data-key="exportSize">
  <option value="512">512 × 512 px</option>
  <option value="1024">1024 × 1024 px</option>
  <option value="2048">2048 × 2048 px</option>
</select>
<label class="lr" style="cursor:pointer"><span>2×2 平铺拼缝质检预览</span><input type="checkbox" data-key="tile2x2"></label>
""",
        "extra_actions_html": '<button class="btn" style="grid-column:1/-1;background:rgba(16,185,129,0.22);border-color:#10b981" onclick="exportTilePNG()">🧩 导出单张无缝平铺 PNG</button>',
        "render_js": """
const tileCanvas = document.createElement('canvas');
tileCanvas.width = 512; tileCanvas.height = 512;
const tctx = tileCanvas.getContext('2d');
function hexRGB(h){ return [parseInt(h.slice(1,3),16), parseInt(h.slice(3,5),16), parseInt(h.slice(5,7),16)]; }
function lerpC(a,b,t){ return [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t]; }
function hash2(ix, iy, p, seed){
  const wx = ((ix % p) + p) % p, wy = ((iy % p) + p) % p;
  const n = Math.sin(wx*127.1 + wy*311.7 + seed*74.7) * 43758.5453;
  return n - Math.floor(n);
}
function pNoise(u, v, period, seed){
  const x = u*period, y = v*period, ix = Math.floor(x), iy = Math.floor(y);
  const fx = x-ix, fy = y-iy, sx = fx*fx*(3-2*fx), sy = fy*fy*(3-2*fy);
  const a=hash2(ix,iy,period,seed), b=hash2(ix+1,iy,period,seed), c=hash2(ix,iy+1,period,seed), d=hash2(ix+1,iy+1,period,seed);
  return (a*(1-sx)+b*sx)*(1-sy) + (c*(1-sx)+d*sx)*sy;
}
function buildTile(targetCanvas, sz){
  targetCanvas.width = sz; targetCanvas.height = sz;
  const gx = targetCanvas.getContext('2d');
  const per = Math.max(2, Math.round(S.scale)), seed = Math.round(S.seed);
  const c1 = hexRGB(S.c1), c2 = hexRGB(S.c2), c3 = hexRGB(S.c3);
  if(S.pattern === 'voronoi' || S.pattern === 'marble'){
    const img = gx.createImageData(sz, sz), data = img.data;
    for(let y=0;y<sz;y++){
      const v = y/sz;
      for(let x=0;x<sz;x++){
        const u = x/sz;
        let val = 0;
        if(S.pattern === 'voronoi'){
          const px = u*per, py = v*per, ix = Math.floor(px), iy = Math.floor(py);
          let d1 = 9, d2 = 9;
          for(let oy=-1;oy<=1;oy++){
            for(let ox=-1;ox<=1;ox++){
              const rx = ix+ox+hash2(ix+ox,iy+oy,per,seed), ry = iy+oy+hash2(ix+ox,iy+oy,per,seed+19);
              const d = Math.hypot(rx-px, ry-py);
              if(d<d1){ d2=d1; d1=d; } else if(d<d2){ d2=d; }
            }
          }
          val = Math.min(1, Math.max(0, (d2 - d1) * 1.45));
        } else {
          const n = pNoise(u,v,per,seed)*0.6 + pNoise(u,v,per*2,seed+7)*0.3 + pNoise(u,v,per*4,seed+13)*0.1;
          val = 0.5 + 0.5 * Math.sin((u*per*2 + n*4.5) * Math.PI);
          val = Math.pow(val, 2.2);
        }
        const rgb = val < 0.5 ? lerpC(c1,c2,val*2) : lerpC(c2,c3,(val-0.5)*2);
        const idx = (y*sz+x)*4;
        data[idx]=rgb[0]; data[idx+1]=rgb[1]; data[idx+2]=rgb[2]; data[idx+3]=255;
      }
    }
    gx.putImageData(img,0,0);
  } else if(S.pattern === 'terrazzo'){
    gx.fillStyle = S.c1; gx.fillRect(0,0,sz,sz);
    const chips = per * 26;
    for(let i=0;i<chips;i++){
      const cx = hash2(i,1,997,seed)*sz, cy = hash2(1,i,997,seed+11)*sz;
      const r = sz * (0.012 + hash2(i,i,997,seed+3)*0.032);
      const col = i%3===0 ? S.c2 : (i%3===1 ? S.c3 : '#94a3b8');
      for(const ox of [-sz,0,sz]) for(const oy of [-sz,0,sz]){
        gx.fillStyle = col; gx.beginPath();
        for(let k=0;k<5;k++){
          const a = k*Math.PI*2/5 + i;
          const rr = r*(0.65 + 0.35*hash2(i+k,k,97,seed));
          const px = cx+ox+Math.cos(a)*rr, py = cy+oy+Math.sin(a)*rr;
          k?gx.lineTo(px,py):gx.moveTo(px,py);
        }
        gx.closePath(); gx.fill();
      }
    }
  } else if(S.pattern === 'brushed'){
    gx.fillStyle = S.c1; gx.fillRect(0,0,sz,sz);
    for(let y=0;y<sz;y++){
      const v = pNoise(0.2, y/sz, per*8, seed);
      gx.fillStyle = 'rgba(' + c3.join(',') + ',' + (0.05 + v*0.26) + ')';
      gx.fillRect(0, y, sz, 1.5);
    }
    for(let i=0;i<per*40;i++){
      const y = hash2(i,2,997,seed)*sz, len = sz*(0.15 + hash2(3,i,997,seed)*0.5), x = hash2(i,i,997,seed+5)*sz;
      gx.fillStyle = 'rgba(' + c2.join(',') + ',0.22)';
      gx.fillRect(x,y,len,1.5); gx.fillRect(x-sz,y,len,1.5);
    }
  } else if(S.pattern === 'herringbone'){
    gx.fillStyle = S.c1; gx.fillRect(0,0,sz,sz);
    const step = sz / per;
    gx.strokeStyle = S.c3; gx.lineWidth = Math.max(2, step*0.08);
    for(let r=0;r<per;r++) for(let c=0;c<per;c++){
      const x = c*step, y = r*step, flip = (r+c)%2===0;
      gx.fillStyle = flip ? S.c2 : S.c1; gx.fillRect(x,y,step,step);
      gx.beginPath();
      if(flip){ gx.moveTo(x,y); gx.lineTo(x+step,y+step); } else { gx.moveTo(x+step,y); gx.lineTo(x,y+step); }
      gx.stroke();
    }
  } else {
    gx.fillStyle = S.c1; gx.fillRect(0,0,sz,sz);
    const step = sz / per;
    gx.strokeStyle = S.c2; gx.lineWidth = Math.max(2, step*0.07);
    for(let r=0;r<per;r++) for(let c=0;c<per;c++){
      const x = c*step, y = r*step, k = hash2(c,r,per,seed);
      gx.beginPath();
      if(k > 0.5){ gx.moveTo(x,y+step*0.5); gx.lineTo(x+step*0.5,y+step*0.5); gx.lineTo(x+step*0.5,y+step); }
      else { gx.moveTo(x+step*0.5,y); gx.lineTo(x+step*0.5,y+step*0.5); gx.lineTo(x+step,y+step*0.5); }
      gx.stroke();
      gx.fillStyle = S.c3; gx.beginPath(); gx.arc(x+step*0.5, y+step*0.5, step*0.11, 0, Math.PI*2); gx.fill();
    }
  }
}
function exportTilePNG(){
  const sz = parseInt(S.exportSize, 10) || 1024;
  const ex = document.createElement('canvas');
  buildTile(ex, sz);
  const a = document.createElement('a');
  a.download = 'seamless_' + S.pattern + '_' + sz + 'px.png';
  a.href = ex.toDataURL('image/png'); a.click();
  showToast('已导出 ' + sz + '×' + sz + ' 无缝平铺纹理 PNG');
}
function onStateChange(){ buildTile(tileCanvas, 512); }
function onInit(){ buildTile(tileCanvas, 512); }
function renderFrame(ctx, w, h){
  ctx.clearRect(0,0,w,h);
  const rep = S.tile2x2 ? 2 : 1;
  const tw = w / rep, th = h / rep;
  for(let r=0;r<rep;r++) for(let c=0;c<rep;c++){
    ctx.drawImage(tileCanvas, c*tw, r*th, tw, th);
  }
  if(S.tile2x2){
    ctx.save(); ctx.strokeStyle = 'rgba(56,189,248,0.55)'; ctx.setLineDash([10,8]); ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(w*0.5,0); ctx.lineTo(w*0.5,h); ctx.moveTo(0,h*0.5); ctx.lineTo(w,h*0.5); ctx.stroke();
    ctx.restore();
  }
}
""",
    },
]
