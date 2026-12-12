#!/usr/bin/env python3
"""Studio definitions 65..68: Geometric Particle Dissolve, Bokeh DOF Simulator, Holographic Card 3D Tilt, Retro Digital Score/Timer."""
from __future__ import annotations

STUDIOS_65_68: list[dict] = [
    {
        "filename": "studio_65_几何粒子溶解重组工作室_GeometricParticleDissolve.html",
        "slug": "studio_65_particle_dissolve",
        "title_zh": "几何粒子溶解重组工作室",
        "title_en": "Geometric Particle Dissolve Studio",
        "subtitle": "纯几何图徽 / 上传 PNG 标志像素采样 -> 旋涡粒子吹散与聚拢",
        "badge": "STUDIO 65",
        "init_state": {"shape": "hex", "dissolve": 0.0, "autoCycle": True, "turbulence": 1.1, "size": 3.4, "c1": "#38bdf8", "c2": "#f59e0b", "bg": "#050811"},
        "presets": [
            {"label": "赛博六边形星芒", "dot": "#38bdf8", "vals": {"shape": "hex", "c1": "#38bdf8", "c2": "#a855f7", "bg": "#050811"}},
            {"label": "黑金八角徽章", "dot": "#f59e0b", "vals": {"shape": "star", "c1": "#fbbf24", "c2": "#ea580c", "bg": "#0a0806"}},
            {"label": "翡翠几何莲纹", "dot": "#10b981", "vals": {"shape": "lotus", "c1": "#34d399", "c2": "#06b6d4", "bg": "#040d0c"}},
            {"label": "钻石棱镜晶体", "dot": "#f43f5e", "vals": {"shape": "diamond", "c1": "#fb7185", "c2": "#38bdf8", "bg": "#0a0510"}},
        ],
        "controls_html": """
<div class="lr"><span>上传 PNG 几何标志/徽标 (可选，严禁人物)</span></div>
<input class="txt" type="file" id="logoUpload" accept="image/png,image/svg+xml,image/*" style="padding:4px">
<div class="lr"><span>内置纯几何图形</span></div>
<select class="txt" data-key="shape">
  <option value="hex">双层精密六边形徽标</option>
  <option value="star">八角星芒罗盘</option>
  <option value="lotus">对称几何花瓣纹</option>
  <option value="diamond">多面晶体菱形</option>
</select>
<div class="crow"><span style="font-size:11px;flex:1">粒子色1 / 色2 / 背景</span>
  <input type="color" data-key="c1"><input type="color" data-key="c2"><input type="color" data-key="bg"></div>
<label class="lr" style="cursor:pointer"><span>自动循环溶解/聚拢</span><input type="checkbox" data-key="autoCycle"></label>
<div class="swrap"><div class="lr"><span>手动溶解进度</span><span class="val" id="val_dissolve">0.0</span></div>
  <input type="range" data-key="dissolve" min="0" max="1" step="0.02"></div>
<div class="swrap"><div class="lr"><span>湍流飞散幅度</span><span class="val" id="val_turbulence">1.1</span></div>
  <input type="range" data-key="turbulence" min="0.2" max="2.5" step="0.1"></div>
<div class="swrap"><div class="lr"><span>微粒半径</span><span class="val" id="val_size">3.4</span></div>
  <input type="range" data-key="size" min="1.5" max="7.0" step="0.2" data-unit="px"></div>
""",
        "render_js": """
let particles = [], uploadedLogo = null;
function sampleParticles(){
  const oc = document.createElement('canvas'); oc.width = 240; oc.height = 240;
  const ox = oc.getContext('2d');
  ox.clearRect(0,0,240,240);
  if(uploadedLogo && uploadedLogo.naturalWidth > 0){
    const sc = Math.min(200/uploadedLogo.naturalWidth, 200/uploadedLogo.naturalHeight);
    const dw = uploadedLogo.naturalWidth*sc, dh = uploadedLogo.naturalHeight*sc;
    ox.drawImage(uploadedLogo, (240-dw)/2, (240-dh)/2, dw, dh);
  } else {
    ox.strokeStyle = '#ffffff'; ox.fillStyle = '#ffffff'; ox.lineWidth = 10; ox.translate(120,120);
    if(S.shape==='hex'){
      for(const r of [92, 54]){
        ox.beginPath();
        for(let i=0;i<6;i++){ const a=i*Math.PI/3-Math.PI/6; const x=Math.cos(a)*r, y=Math.sin(a)*r; i?ox.lineTo(x,y):ox.moveTo(x,y); }
        ox.closePath(); ox.stroke();
      }
      ox.beginPath(); ox.arc(0,0,20,0,Math.PI*2); ox.fill();
    } else if(S.shape==='star'){
      ox.beginPath();
      for(let i=0;i<16;i++){ const a=i*Math.PI/8; const r=i%2===0?96:38; const x=Math.cos(a)*r, y=Math.sin(a)*r; i?ox.lineTo(x,y):ox.moveTo(x,y); }
      ox.closePath(); ox.fill();
    } else if(S.shape==='lotus'){
      for(let i=0;i<8;i++){ ox.save(); ox.rotate(i*Math.PI/4); ox.beginPath(); ox.ellipse(0,-56,22,52,0,0,Math.PI*2); ox.stroke(); ox.restore(); }
      ox.beginPath(); ox.arc(0,0,24,0,Math.PI*2); ox.fill();
    } else {
      ox.beginPath(); ox.moveTo(0,-98); ox.lineTo(86,0); ox.lineTo(0,98); ox.lineTo(-86,0); ox.closePath(); ox.stroke();
      ox.beginPath(); ox.moveTo(0,-55); ox.lineTo(48,0); ox.lineTo(0,55); ox.lineTo(-48,0); ox.closePath(); ox.fill();
    }
  }
  const d = ox.getImageData(0,0,240,240).data;
  particles = [];
  for(let y=0;y<240;y+=4){
    for(let x=0;x<240;x+=4){
      const i = (y*240+x)*4;
      if(d[i+3] > 90){
        const seed = Math.sin(x*12.9898+y*78.233)*43758.5453;
        const r = seed - Math.floor(seed);
        particles.push({
          nx:(x-120)/120, ny:(y-120)/120,
          ang: r*Math.PI*2, dist: 0.4 + ((x*y)%100)/75,
          delay: (x/240)*0.45 + r*0.2,
          c: uploadedLogo ? ('rgb('+d[i]+','+d[i+1]+','+d[i+2]+')') : null,
          mix: (x+y)/480
        });
      }
    }
  }
}
function onStateChange(k){ if(k==='shape'||k==='preset'){ uploadedLogo=null; sampleParticles(); } }
function onInit(){
  sampleParticles();
  const inp = document.getElementById('logoUpload');
  inp.onchange = ()=>{
    const f = inp.files && inp.files[0]; if(!f) return;
    const im = new Image(); im.onload = ()=>{ uploadedLogo=im; sampleParticles(); showToast('已采样 ' + particles.length + ' 枚图形微粒'); };
    im.src = URL.createObjectURL(f);
  };
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = S.bg; ctx.fillRect(0,0,w,h); }
  const s = Math.min(w,h)/1080, rad = Math.min(w,h)*0.34;
  const phase = S.autoCycle ? (0.5 - 0.5*Math.cos(t*0.95)) : S.dissolve;
  const cx = w*0.5, cy = h*0.5;
  for(let i=0;i<particles.length;i++){
    const p = particles[i];
    const lp = Math.max(0, Math.min(1, (phase*1.35 - p.delay*0.7) / 0.65));
    const ease = lp*lp*(3-2*lp);
    const swirl = ease * S.turbulence * 2.4;
    const dx = Math.cos(p.ang + swirl)*p.dist*rad*ease*1.45 + Math.sin(t*2+i)*12*ease*s;
    const dy = Math.sin(p.ang + swirl)*p.dist*rad*ease*1.15 - ease*rad*0.42;
    const px = cx + p.nx*rad + dx;
    const py = cy + p.ny*rad + dy;
    ctx.globalAlpha = Math.max(0.08, 1 - ease*0.78);
    ctx.fillStyle = p.c || (p.mix > 0.5 ? S.c1 : S.c2);
    const sz = S.size * s * (1 + ease*0.55);
    ctx.beginPath(); ctx.arc(px, py, sz, 0, Math.PI*2); ctx.fill();
  }
  ctx.globalAlpha = 1;
}
""",
    },
    {
        "filename": "studio_66_镜头散景景深虚化模拟器_BokehDOFSimulator.html",
        "slug": "studio_66_bokeh_dof",
        "title_zh": "镜头散景景深虚化模拟器",
        "title_en": "Bokeh Depth-of-Field Blur Simulator",
        "subtitle": "f/1.2 大光圈物理散景形状 + 焦点拉焦推演 + 多层光学光斑",
        "badge": "STUDIO 66",
        "init_state": {"focus": 0.45, "aperture": 1.4, "blades": 6, "orbs": 68, "swirl": 0.35, "c1": "#fbbf24", "c2": "#38bdf8", "bg": "#060812"},
        "presets": [
            {"label": "夜市暖金六角散景", "dot": "#fbbf24", "vals": {"c1": "#fbbf24", "c2": "#fb7185", "bg": "#08060b", "blades": 6, "aperture": 1.4}},
            {"label": "赛博雨夜蓝粉光斑", "dot": "#38bdf8", "vals": {"c1": "#38bdf8", "c2": "#ec4899", "bg": "#050814", "blades": 0, "aperture": 1.2}},
            {"label": "经典漩涡老镜头", "dot": "#a855f7", "vals": {"c1": "#f59e0b", "c2": "#818cf8", "bg": "#060711", "blades": 8, "swirl": 0.85}},
            {"label": "晨林翡翠光斑", "dot": "#34d399", "vals": {"c1": "#34d399", "c2": "#fde047", "bg": "#040c0a", "blades": 6, "aperture": 1.8}},
        ],
        "controls_html": """
<div class="lr"><span>光圈叶片形状</span></div>
<select class="txt" data-key="blades">
  <option value="0">圆形光圈 (Circular f/1.2)</option>
  <option value="6">六边形光圈 (Hexagonal 6-Blade)</option>
  <option value="8">八边形电影光圈 (Octagonal 8-Blade)</option>
</select>
<div class="crow"><span style="font-size:11px;flex:1">暖光色 / 冷光色 / 夜空底</span>
  <input type="color" data-key="c1"><input type="color" data-key="c2"><input type="color" data-key="bg"></div>
<div class="swrap"><div class="lr"><span>焦点平面位置 (自动呼吸拉焦)</span><span class="val" id="val_focus">0.45</span></div>
  <input type="range" data-key="focus" min="0" max="1" step="0.02"></div>
<div class="swrap"><div class="lr"><span>光圈值 (越小散景越大)</span><span class="val" id="val_aperture">1.4</span></div>
  <input type="range" data-key="aperture" min="1.2" max="8.0" step="0.2" data-prefix="f/"></div>
<div class="swrap"><div class="lr"><span>边缘猫眼旋涡感</span><span class="val" id="val_swirl">0.35</span></div>
  <input type="range" data-key="swirl" min="0" max="1" step="0.05"></div>
<div class="swrap"><div class="lr"><span>光源点密度</span><span class="val" id="val_orbs">68</span></div>
  <input type="range" data-key="orbs" min="20" max="120" step="4"></div>
""",
        "render_js": """
const ORBS = Array.from({length:120}, (_,i)=>({
  x: (Math.sin(i*37.1)*43758.5 % 1 + 1) % 1,
  y: (Math.sin(i*91.7)*24634.6 % 1 + 1) % 1,
  z: (i + 0.5) / 120,
  baseR: 12 + (i*13)%38,
  tint: i%3
}));
function drawPoly(ctx, r, sides, rxScale){
  ctx.beginPath();
  if(!sides || sides < 3){
    ctx.ellipse(0, 0, r*rxScale, r, 0, 0, Math.PI*2);
  } else {
    for(let i=0;i<sides;i++){
      const a = i*Math.PI*2/sides;
      const px = Math.cos(a)*r*rxScale, py = Math.sin(a)*r;
      if(i===0) ctx.moveTo(px,py); else ctx.lineTo(px,py);
    }
    ctx.closePath();
  }
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){
    const bg = ctx.createLinearGradient(0,0,0,h);
    bg.addColorStop(0, S.bg); bg.addColorStop(1, '#020308');
    ctx.fillStyle = bg; ctx.fillRect(0,0,w,h);
  }
  const s = Math.min(w,h)/1080;
  const focusZ = Math.max(0, Math.min(1, S.focus + Math.sin(t*0.75)*0.22));
  const fFactor = 2.8 / Math.max(1.0, S.aperture);
  const sides = parseInt(S.blades, 10) || 0;
  const n = Math.round(S.orbs);

  ctx.save();
  ctx.globalCompositeOperation = 'screen';
  for(let i=0;i<n;i++){
    const o = ORBS[i];
    const coc = Math.abs(o.z - focusZ) * fFactor;
    const rad = Math.max(4, (o.baseR * 0.28 + coc * 86) * s);
    const px = ((o.x + Math.sin(t*0.18 + i)*0.025 + 1)%1) * w;
    const py = ((o.y + Math.cos(t*0.14 + i*1.3)*0.02 + 1)%1) * h;
    const dx = px - w*0.5, dy = py - h*0.5;
    const edgeDist = Math.hypot(dx,dy) / (Math.hypot(w,h)*0.5);
    const ang = Math.atan2(dy, dx) + Math.PI*0.5;
    const catEye = Math.max(0.45, 1 - edgeDist * S.swirl * 0.55);
    const col = o.tint===0 ? S.c1 : (o.tint===1 ? S.c2 : '#fff7ed');
    const alpha = Math.max(0.08, Math.min(0.85, 0.72 / (1 + coc*2.2)));

    ctx.save();
    ctx.translate(px, py); ctx.rotate(ang);
    drawPoly(ctx, rad, sides, catEye);
    ctx.fillStyle = col; ctx.globalAlpha = alpha * 0.45; ctx.fill();
    ctx.strokeStyle = col; ctx.lineWidth = Math.max(1.5, rad*0.09); ctx.globalAlpha = alpha * 0.85; ctx.stroke();
    ctx.restore();
  }
  ctx.restore();

  // Focus distance HUD bar bottom
  ctx.save();
  ctx.fillStyle = 'rgba(255,255,255,0.72)'; ctx.font = '700 ' + Math.round(18*s) + 'px ui-monospace,monospace';
  ctx.fillText('FOCUS PLANE ' + (focusZ*10).toFixed(1) + 'm  ·  APERTURE f/' + Number(S.aperture).toFixed(1), 42*s, h - 38*s);
  ctx.restore();
}
""",
    },
    {
        "filename": "studio_67_全息镭射3D倾斜产品卡工作室_HolographicCard3DTilt.html",
        "slug": "studio_67_holo_card_3d",
        "title_zh": "全息镭射 3D 倾斜产品卡工作室",
        "title_en": "Holographic Product Card 3D Tilt Studio",
        "subtitle": "彩虹衍射镭射高光 + 金属拉丝边框 + 鼠标交互/自动悬浮展示",
        "badge": "STUDIO 67",
        "init_state": {"tier": "EDITION · 001 / 500", "title": "PRISM CORE PRO", "subtitle": "4K OPTICAL SHADER HARDWARE MODULE", "spec1": "60 FPS", "spec2": "10-BIT", "spec3": "ZERO-CDN", "foil": 0.85, "tilt": 1.0, "c1": "#0f172a", "c2": "#38bdf8"},
        "presets": [
            {"label": "黑曜彩虹全息", "dot": "#38bdf8", "vals": {"c1": "#0f172a", "c2": "#38bdf8", "foil": 0.88}},
            {"label": "钛金限量典藏", "dot": "#f59e0b", "vals": {"c1": "#1c150c", "c2": "#fbbf24", "foil": 0.78}},
            {"label": "极光紫晶铂金", "dot": "#c084fc", "vals": {"c1": "#150e24", "c2": "#c084fc", "foil": 0.92}},
            {"label": "翡翠陶瓷卡面", "dot": "#10b981", "vals": {"c1": "#061c17", "c2": "#34d399", "foil": 0.75}},
        ],
        "controls_html": """
<div class="lr"><span>上传卡片主图 (产品/几何图标，可选)</span></div>
<input class="txt" type="file" id="cardArt" accept="image/*" style="padding:4px">
<div class="lr"><span>顶部限量编号</span></div><input class="txt" data-key="tier">
<div class="lr"><span>产品主标题</span></div><input class="txt" data-key="title">
<div class="lr"><span>副说明文字</span></div><input class="txt" data-key="subtitle">
<div class="crow"><span style="font-size:11px;flex:1">卡体底色 / 金属描边</span>
  <input type="color" data-key="c1"><input type="color" data-key="c2"></div>
<div class="swrap"><div class="lr"><span>镭射彩虹光泽强度</span><span class="val" id="val_foil">0.85</span></div>
  <input type="range" data-key="foil" min="0.1" max="1.4" step="0.05"></div>
<div class="swrap"><div class="lr"><span>3D 悬浮倾斜幅度</span><span class="val" id="val_tilt">1.0</span></div>
  <input type="range" data-key="tilt" min="0.2" max="1.8" step="0.05"></div>
""",
        "render_js": """
let artImg = null, ptrX = 0, ptrY = 0, ptrActive = false;
function onInit(){
  const inp = document.getElementById('cardArt');
  inp.onchange = ()=>{
    const f = inp.files && inp.files[0]; if(!f) return;
    const im = new Image(); im.onload = ()=>{ artImg=im; showToast('已载入产品卡主图'); };
    im.src = URL.createObjectURL(f);
  };
  canvas.onpointermove = e=>{
    const r = canvas.getBoundingClientRect();
    ptrX = ((e.clientX-r.left)/r.width)*2 - 1; ptrY = ((e.clientY-r.top)/r.height)*2 - 1; ptrActive = true;
  };
  canvas.onpointerleave = ()=>{ ptrActive = false; };
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){
    const bg = ctx.createRadialGradient(w*0.5,h*0.45,40,w*0.5,h*0.5,Math.max(w,h)*0.7);
    bg.addColorStop(0,'#172033'); bg.addColorStop(1,'#05070d');
    ctx.fillStyle = bg; ctx.fillRect(0,0,w,h);
  }
  const s = Math.min(w,h)/1080;
  const tx = (ptrActive ? ptrX : Math.sin(t*1.15)) * S.tilt;
  const ty = (ptrActive ? ptrY : Math.cos(t*0.85)*0.65) * S.tilt;
  const cw = 540*s, ch = 760*s;

  ctx.save();
  ctx.translate(w*0.5, h*0.5);
  // Pseudo-3D affine perspective skew & scale foreshortening
  ctx.transform(1 - Math.abs(tx)*0.08, ty*0.08, -tx*0.08, 1 - Math.abs(ty)*0.06, tx*22*s, ty*14*s);

  // Drop shadow
  ctx.shadowColor = 'rgba(0,0,0,0.65)'; ctx.shadowBlur = 55*s; ctx.shadowOffsetX = -tx*28*s; ctx.shadowOffsetY = 28*s - ty*18*s;
  ctx.beginPath(); ctx.roundRect(-cw/2, -ch/2, cw, ch, 32*s);
  ctx.fillStyle = S.c1; ctx.fill();
  ctx.shadowColor = 'transparent';

  ctx.save(); ctx.clip();
  // Subtle micro-grid
  ctx.strokeStyle = 'rgba(255,255,255,0.05)'; ctx.lineWidth = 1;
  for(let x=-cw/2;x<cw/2;x+=24*s){ ctx.beginPath(); ctx.moveTo(x,-ch/2); ctx.lineTo(x,ch/2); ctx.stroke(); }

  // Artwork window
  const ax = -cw*0.42, ay = -ch*0.35, aw = cw*0.84, ah = ch*0.46;
  ctx.save(); ctx.beginPath(); ctx.roundRect(ax, ay, aw, ah, 20*s); ctx.clip();
  if(artImg && artImg.naturalWidth > 0){
    const sc = Math.max(aw/artImg.naturalWidth, ah/artImg.naturalHeight);
    ctx.drawImage(artImg, ax+(aw-artImg.naturalWidth*sc)/2, ay+(ah-artImg.naturalHeight*sc)/2, artImg.naturalWidth*sc, artImg.naturalHeight*sc);
  } else {
    const ag = ctx.createLinearGradient(ax, ay, ax+aw, ay+ah);
    ag.addColorStop(0,'#0b1120'); ag.addColorStop(0.5, S.c2 + '55'); ag.addColorStop(1,'#1e1b4b');
    ctx.fillStyle = ag; ctx.fillRect(ax, ay, aw, ah);
    // Floating geometric crystal prism centerpiece
    ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 3*s;
    for(let i=0;i<3;i++){
      ctx.save(); ctx.translate(0, ay+ah*0.5); ctx.rotate(t*0.5 + i*1.047);
      ctx.strokeRect(-72*s, -72*s, 144*s, 144*s); ctx.restore();
    }
  }
  ctx.restore();

  // Holographic rainbow foil diffraction sweep driven by tilt
  const shift = (tx + ty) * 260 * s;
  const holo = ctx.createLinearGradient(-cw/2 + shift, -ch/2, cw/2 + shift, ch/2);
  holo.addColorStop(0.0, 'rgba(255,0,128,0)');
  holo.addColorStop(0.28, 'rgba(56,189,248,0.42)');
  holo.addColorStop(0.45, 'rgba(250,204,21,0.48)');
  holo.addColorStop(0.62, 'rgba(236,72,153,0.44)');
  holo.addColorStop(0.78, 'rgba(52,211,153,0.36)');
  holo.addColorStop(1.0, 'rgba(255,255,255,0)');
  ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = 0.62 * S.foil;
  ctx.fillStyle = holo; ctx.fillRect(-cw/2, -ch/2, cw, ch);
  ctx.restore();

  // Text & specs
  ctx.fillStyle = S.c2; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.font = '700 ' + Math.round(18*s) + 'px ui-monospace,monospace';
  ctx.fillText(S.tier || '', ax, -ch*0.42);
  ctx.fillStyle = '#ffffff';
  ctx.font = '800 ' + Math.round(42*s) + 'px -apple-system,"PingFang SC",sans-serif';
  ctx.fillText(S.title || '', ax, ch*0.19);
  ctx.fillStyle = '#94a3b8';
  ctx.font = '600 ' + Math.round(17*s) + 'px ui-monospace,sans-serif';
  ctx.fillText(S.subtitle || '', ax, ch*0.26);

  [S.spec1, S.spec2, S.spec3].forEach((sp, i)=>{
    const bw = (aw - 20*s)/3, bx = ax + i*(bw+10*s), by = ch*0.33;
    ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.beginPath(); ctx.roundRect(bx, by, bw, 58*s, 12*s); ctx.fill();
    ctx.fillStyle = '#e2e8f0'; ctx.textAlign = 'center';
    ctx.font = '700 ' + Math.round(20*s) + 'px ui-monospace,monospace';
    ctx.fillText(sp, bx + bw/2, by + 29*s);
  });
  ctx.restore();

  // Metallic rim highlight
  const rim = ctx.createLinearGradient(-cw/2, -ch/2, cw/2, ch/2);
  rim.addColorStop(0, '#ffffff'); rim.addColorStop(0.5, S.c2); rim.addColorStop(1, '#ffffff');
  ctx.lineWidth = 4*s; ctx.strokeStyle = rim;
  ctx.beginPath(); ctx.roundRect(-cw/2, -ch/2, cw, ch, 32*s); ctx.stroke();
  ctx.restore();
}
""",
    },
    {
        "filename": "studio_68_复古数码管计时记分牌叠层_RetroDigitalScoreTimer.html",
        "slug": "studio_68_retro_digital_timer",
        "title_zh": "复古数码管计时记分牌叠层",
        "title_en": "Retro Digital Score / Timer Overlay",
        "subtitle": "真 7 段 LED / 辉光管倒计时、秒表、双队比分叠层 (支持透明 WebM)",
        "badge": "STUDIO 68",
        "init_state": {"mode": "countdown", "startSec": 60, "scoreA": 24, "scoreB": 18, "label": "TIME REMAINING", "color": "#ff3b30", "bg": "#08090c", "glow": 1.1},
        "presets": [
            {"label": "经典赛场红 LED", "dot": "#ff3b30", "vals": {"color": "#ff3b30", "bg": "#08090c"}},
            {"label": "复古辉光管琥珀", "dot": "#f59e0b", "vals": {"color": "#f59e0b", "bg": "#0c0804"}},
            {"label": "VFD 荧光青绿", "dot": "#2dd4bf", "vals": {"color": "#2dd4bf", "bg": "#040c0c"}},
            {"label": "战术冰蓝秒表", "dot": "#38bdf8", "vals": {"color": "#38bdf8", "bg": "#050914"}},
        ],
        "controls_html": """
<div class="lr"><span>显示模式</span></div>
<select class="txt" data-key="mode">
  <option value="countdown">倒计时器 (MM:SS.CC)</option>
  <option value="stopwatch">正计时秒表 (MM:SS.CC)</option>
  <option value="score">双队记分牌 (HOME - AWAY)</option>
</select>
<div class="lr"><span>顶部状态标签</span></div><input class="txt" data-key="label">
<div class="swrap"><div class="lr"><span>倒计时初始秒数</span><span class="val" id="val_startSec">60</span></div>
  <input type="range" data-key="startSec" min="5" max="300" step="5" data-unit="s"></div>
<div class="seg" style="margin-bottom:6px">
  <div><div class="lr"><span>主队比分</span><span class="val" id="val_scoreA">24</span></div><input type="range" data-key="scoreA" min="0" max="99" step="1"></div>
  <div><div class="lr"><span>客队比分</span><span class="val" id="val_scoreB">18</span></div><input type="range" data-key="scoreB" min="0" max="99" step="1"></div>
</div>
<div class="crow"><span style="font-size:11px;flex:1">数码管光色 / 面板底色</span>
  <input type="color" data-key="color"><input type="color" data-key="bg"></div>
<div class="swrap"><div class="lr"><span>发光辉度</span><span class="val" id="val_glow">1.1</span></div>
  <input type="range" data-key="glow" min="0.2" max="2.0" step="0.1"></div>
""",
        "render_js": """
const SEG_MAP = {'0':[1,1,1,1,1,1,0],'1':[0,1,1,0,0,0,0],'2':[1,1,0,1,1,0,1],'3':[1,1,1,1,0,0,1],'4':[0,1,1,0,0,1,1],'5':[1,0,1,1,0,1,1],'6':[1,0,1,1,1,1,1],'7':[1,1,1,0,0,0,0],'8':[1,1,1,1,1,1,1],'9':[1,1,1,1,0,1,1],'-':[0,0,0,0,0,0,1]};
function drawDigit(ctx, ch, x, y, dw, dh, col, glow){
  const t = dw * 0.16, half = dh * 0.5;
  const segs = [
    [x+t, y, dw-t*2, t],
    [x+dw-t, y+t, t, half-t*1.4],
    [x+dw-t, y+half+t*0.4, t, half-t*1.4],
    [x+t, y+dh-t, dw-t*2, t],
    [x, y+half+t*0.4, t, half-t*1.4],
    [x, y+t, t, half-t*1.4],
    [x+t, y+half-t*0.5, dw-t*2, t]
  ];
  const mask = SEG_MAP[ch] || [0,0,0,0,0,0,0];
  segs.forEach(([sx,sy,sw,sh], i)=>{
    const on = mask[i] === 1;
    ctx.save();
    ctx.fillStyle = on ? col : 'rgba(255,255,255,0.06)';
    if(on){ ctx.shadowColor = col; ctx.shadowBlur = 22 * glow; }
    ctx.beginPath(); ctx.roundRect(sx, sy, sw, sh, t*0.35); ctx.fill();
    ctx.restore();
  });
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = S.bg; ctx.fillRect(0,0,w,h); }
  const s = Math.min(w,h)/1080;
  let disp = '00:00.00';
  if(S.mode === 'score'){
    disp = String(Math.round(S.scoreA)).padStart(2,'0') + '-' + String(Math.round(S.scoreB)).padStart(2,'0');
  } else {
    const val = S.mode==='countdown' ? Math.max(0, S.startSec - t) : t;
    const m = Math.floor(val/60), sc = Math.floor(val%60), cs = Math.floor((val%1)*100);
    disp = String(m).padStart(2,'0') + ':' + String(sc).padStart(2,'0') + '.' + String(cs).padStart(2,'0');
  }
  const dw = (S.mode==='score'?145:112)*s, dh = dw * 1.85, gap = dw * 0.24;
  const totalW = disp.split('').reduce((acc,c)=>acc + ((c===':'||c==='.')?dw*0.42:dw) + gap, -gap);
  const bx = w*0.5 - totalW*0.5 - 64*s, by = h*0.5 - dh*0.5 - 78*s, bw = totalW + 128*s, bh = dh + 150*s;

  // Bezel housing
  ctx.fillStyle = 'rgba(10,12,18,0.88)';
  ctx.strokeStyle = 'rgba(255,255,255,0.16)'; ctx.lineWidth = 3*s;
  ctx.beginPath(); ctx.roundRect(bx, by, bw, bh, 26*s); ctx.fill(); ctx.stroke();

  ctx.fillStyle = S.color; ctx.globalAlpha = 0.85; ctx.textAlign = 'center';
  ctx.font = '700 ' + Math.round(24*s) + 'px ui-monospace,monospace';
  ctx.fillText(S.label || '', w*0.5, by + 40*s); ctx.globalAlpha = 1;

  let cx = w*0.5 - totalW*0.5, cy = h*0.5 - dh*0.5 + 16*s;
  for(const ch of disp){
    if(ch===':' || ch==='.'){
      ctx.save(); ctx.fillStyle = S.color; ctx.shadowColor = S.color; ctx.shadowBlur = 18*S.glow;
      const dx = cx + dw*0.21;
      if(ch===':'){
        ctx.beginPath(); ctx.arc(dx, cy+dh*0.33, 9*s, 0, Math.PI*2); ctx.arc(dx, cy+dh*0.67, 9*s, 0, Math.PI*2); ctx.fill();
      } else {
        ctx.beginPath(); ctx.arc(dx, cy+dh*0.88, 9*s, 0, Math.PI*2); ctx.fill();
      }
      ctx.restore();
      cx += dw*0.42 + gap;
    } else {
      drawDigit(ctx, ch, cx, cy, dw, dh, S.color, S.glow);
      cx += dw + gap;
    }
  }
}
""",
    },
]
