#!/usr/bin/env python3
"""Studio definitions 53..56: Glitch Typewriter Terminal, Circular Audio Spectrum Ring, 3D Rotating Cube, Starfield Parallax."""
from __future__ import annotations

STUDIOS_53_56: list[dict] = [
    {
        "filename": "studio_53_故障打字机终端屏幕生成器_GlitchTypewriterTerminal.html",
        "slug": "studio_53_glitch_terminal",
        "title_zh": "故障打字机终端屏幕生成器",
        "title_en": "Glitch Typewriter Terminal Screen",
        "subtitle": "CRT 扫描线 + RGB 信号故障 + 实时终端敲字",
        "badge": "STUDIO 53",
        "init_state": {
            "prompt": "SYS://SIGNAL_BOOT >", "cps": 28, "glitch": 0.45, "scanlines": 0.65,
            "fgColor": "#22c55e", "bgColor": "#040a07",
            "script": "$ mount /dev/cinema_core --mode=4k\n[OK] SHADER PIPELINE INITIALIZED (30 MODULES)\n[OK] AUDIO MASTER LOCKED AT -14.0 LUFS\n$ render --scene=NIGHT_HORIZON --fps=60\n>>> STREAMING TELEMETRY: 99.84% INTEGRITY\n>>> READY FOR BROADCAST OUTPUT_",
        },
        "presets": [
            {"label": "矩阵荧光绿 CRT", "dot": "#22c55e", "vals": {"fgColor": "#22c55e", "bgColor": "#040a07", "glitch": 0.45}},
            {"label": "复古琥珀终端", "dot": "#f59e0b", "vals": {"fgColor": "#f59e0b", "bgColor": "#0d0803", "glitch": 0.35}},
            {"label": "赛博冰青故障", "dot": "#38bdf8", "vals": {"fgColor": "#38bdf8", "bgColor": "#040812", "glitch": 0.72}},
            {"label": "深红告警控制台", "dot": "#f43f5e", "vals": {"fgColor": "#fb7185", "bgColor": "#100408", "glitch": 0.65}},
        ],
        "controls_html": """
<div class="lr"><span>终端顶部状态栏标题</span></div>
<input class="txt" data-key="prompt">
<div class="lr"><span>终端逐字打印脚本</span></div>
<textarea class="txt" data-key="script" style="min-height:96px"></textarea>
<div class="crow"><span style="font-size:11px;flex:1">荧光字色 / 终端背景</span>
  <input type="color" data-key="fgColor"><input type="color" data-key="bgColor"></div>
<div class="swrap"><div class="lr"><span>打字速率</span><span class="val" id="val_cps">28</span></div>
  <input type="range" data-key="cps" min="8" max="80" step="2" data-unit=" ch/s"></div>
<div class="swrap"><div class="lr"><span>故障抖动强度</span><span class="val" id="val_glitch">0.45</span></div>
  <input type="range" data-key="glitch" min="0" max="1" step="0.05"></div>
<div class="swrap"><div class="lr"><span>扫描线浓度</span><span class="val" id="val_scanlines">0.65</span></div>
  <input type="range" data-key="scanlines" min="0" max="1" step="0.05"></div>
""",
        "render_js": """
const GLITCH_CH = '!@#$%^&*<>[]01/\\|_';
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = S.bgColor; ctx.fillRect(0,0,w,h); }
  const s = Math.min(w,h)/1080;
  const padX = w*0.09, padY = h*0.12, bw = w - padX*2, bh = h - padY*2;

  // Frame bezel
  ctx.save();
  ctx.strokeStyle = S.fgColor; ctx.globalAlpha = 0.55; ctx.lineWidth = 2.4*s;
  ctx.strokeRect(padX, padY, bw, bh);
  ctx.fillStyle = S.fgColor; ctx.globalAlpha = 0.12;
  ctx.fillRect(padX, padY, bw, 56*s);
  ctx.globalAlpha = 1;
  ctx.fillStyle = S.fgColor; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.font = '700 ' + Math.round(24*s) + 'px ui-monospace,Menlo,monospace';
  ctx.fillText(S.prompt + '  [' + t.toFixed(2) + 's]', padX + 24*s, padY + 28*s);

  const raw = S.script || '';
  const totalChars = Math.min(raw.length, Math.floor(t * S.cps));
  const shown = raw.slice(0, totalChars).split('\\n');
  const burst = Math.sin(t*19)*Math.sin(t*7.3) > (1 - S.glitch*0.55);
  const fSize = Math.round(36*s), lh = fSize * 1.62;
  ctx.font = '600 ' + fSize + 'px ui-monospace,Menlo,"PingFang SC",monospace';

  shown.forEach((line, idx)=>{
    let txt = line;
    if(burst && S.glitch > 0.1 && idx === shown.length - 1 && txt.length > 3){
      const k = Math.floor((t*97) % txt.length);
      txt = txt.slice(0,k) + GLITCH_CH[k % GLITCH_CH.length] + txt.slice(k+1);
    }
    const ly = padY + 108*s + idx * lh;
    if(ly > padY + bh - 40*s) return;
    const jx = burst ? (Math.sin(t*120+idx)*14*S.glitch*s) : 0;
    if(S.glitch > 0.05){
      ctx.save(); ctx.globalAlpha = 0.35 * S.glitch;
      ctx.fillStyle = '#ff2a6d'; ctx.fillText(txt, padX + 32*s + jx - 4*s, ly);
      ctx.fillStyle = '#05d9e8'; ctx.fillText(txt, padX + 32*s + jx + 4*s, ly);
      ctx.restore();
    }
    ctx.shadowColor = S.fgColor; ctx.shadowBlur = 12*s;
    ctx.fillStyle = S.fgColor;
    ctx.fillText(txt, padX + 32*s + jx, ly);
    ctx.shadowBlur = 0;
    if(idx === shown.length - 1 && Math.floor(t * 2.5) % 2 === 0){
      const tw = ctx.measureText(txt).width;
      ctx.fillRect(padX + 36*s + tw, ly - fSize*0.48, fSize*0.55, fSize*0.92);
    }
  });

  if(S.scanlines > 0.01){
    ctx.fillStyle = 'rgba(0,0,0,' + (0.38 * S.scanlines) + ')';
    for(let y=0; y<h; y+=6){ ctx.fillRect(0, y, w, 2); }
  }
  ctx.restore();
}
""",
    },
    {
        "filename": "studio_54_环形音频频谱光环生成器_CircularAudioSpectrumRing.html",
        "slug": "studio_54_circular_spectrum",
        "title_zh": "环形音频频谱光环生成器",
        "title_en": "Circular Audio Spectrum Ring",
        "subtitle": "支持本地 WAV/MP3 上传 + 内置 Web Audio 合成节拍试听",
        "badge": "STUDIO 54",
        "init_state": {"label": "SONIC PULSE", "bars": 96, "radius": 240, "gain": 1.35, "bpm": 124, "c1": "#38bdf8", "c2": "#f43f5e", "bg": "#060812"},
        "presets": [
            {"label": "赛博蓝粉脉冲", "dot": "#38bdf8", "vals": {"c1": "#38bdf8", "c2": "#f43f5e", "bg": "#060812"}},
            {"label": "黑金律动光环", "dot": "#f59e0b", "vals": {"c1": "#fbbf24", "c2": "#ea580c", "bg": "#0b0907"}},
            {"label": "翡翠电子声波", "dot": "#10b981", "vals": {"c1": "#34d399", "c2": "#06b6d4", "bg": "#040d0c"}},
            {"label": "紫晶电音环", "dot": "#a855f7", "vals": {"c1": "#c084fc", "c2": "#38bdf8", "bg": "#090612"}},
        ],
        "controls_html": """
<div class="lr"><span>上传本地音频 (WAV / MP3 / OGG)</span></div>
<input class="txt" type="file" id="audUpload" accept="audio/*" style="padding:4px">
<div class="seg" style="margin-bottom:7px">
  <button class="btn" id="btnSynth" onclick="toggleSynth()">▶ 内置合成律动</button>
  <button class="btn" onclick="stopAudio()">■ 停止音频</button>
</div>
<div class="lr"><span>圆心标题文本</span></div>
<input class="txt" data-key="label">
<div class="crow"><span style="font-size:11px;flex:1">光环渐变色 / 背景色</span>
  <input type="color" data-key="c1"><input type="color" data-key="c2"><input type="color" data-key="bg"></div>
<div class="swrap"><div class="lr"><span>频谱柱数</span><span class="val" id="val_bars">96</span></div>
  <input type="range" data-key="bars" min="32" max="160" step="8"></div>
<div class="swrap"><div class="lr"><span>内环半径</span><span class="val" id="val_radius">240</span></div>
  <input type="range" data-key="radius" min="120" max="360" step="10" data-unit="px"></div>
<div class="swrap"><div class="lr"><span>频谱增益</span><span class="val" id="val_gain">1.35</span></div>
  <input type="range" data-key="gain" min="0.4" max="2.5" step="0.05" data-unit="x"></div>
<div class="swrap"><div class="lr"><span>演示节拍 BPM</span><span class="val" id="val_bpm">124</span></div>
  <input type="range" data-key="bpm" min="70" max="170" step="2"></div>
""",
        "render_js": """
let actx = null, analyser = null, freqData = null, mediaEl = null, synthTimer = null, synthOn = false, destNode = null;
function ensureAudio(){
  if(!actx){
    actx = new (window.AudioContext || window.webkitAudioContext)();
    analyser = actx.createAnalyser(); analyser.fftSize = 512; analyser.smoothingTimeConstant = 0.8;
    freqData = new Uint8Array(analyser.frequencyBinCount);
    destNode = actx.createMediaStreamDestination();
    analyser.connect(actx.destination);
    analyser.connect(destNode);
  }
  if(actx.state === 'suspended') actx.resume();
}
function attachAudioToStream(stream){
  if(destNode){ destNode.stream.getAudioTracks().forEach(tr=>stream.addTrack(tr)); }
}
function stopAudio(){
  synthOn = false;
  if(synthTimer){ clearInterval(synthTimer); synthTimer = null; }
  if(mediaEl){ mediaEl.pause(); }
  const b = document.getElementById('btnSynth'); if(b){ b.classList.remove('active'); b.textContent='▶ 内置合成律动'; }
}
function triggerSynthBeat(step){
  if(!actx) return;
  const now = actx.currentTime;
  // Kick on 0,4,8,12 + ambient arpeggio triad
  if(step % 4 === 0){
    const o = actx.createOscillator(), g = actx.createGain();
    o.frequency.setValueAtTime(140, now); o.frequency.exponentialRampToValueAtTime(38, now+0.16);
    g.gain.setValueAtTime(0.45, now); g.gain.exponentialRampToValueAtTime(0.001, now+0.22);
    o.connect(g); g.connect(analyser); o.start(now); o.stop(now+0.24);
  }
  const notes = [220, 261.63, 329.63, 392.0, 440, 329.63, 293.66, 261.63];
  const o2 = actx.createOscillator(), g2 = actx.createGain();
  o2.type = 'triangle'; o2.frequency.setValueAtTime(notes[step % notes.length], now);
  g2.gain.setValueAtTime(0.14, now); g2.gain.exponentialRampToValueAtTime(0.001, now+0.20);
  o2.connect(g2); g2.connect(analyser); o2.start(now); o2.stop(now+0.22);
}
function toggleSynth(){
  if(synthOn){ stopAudio(); return; }
  stopAudio(); ensureAudio(); synthOn = true;
  let step = 0;
  const ms = Math.round((60 / S.bpm) * 250);
  triggerSynthBeat(step++);
  synthTimer = setInterval(()=>triggerSynthBeat(step++), ms);
  const b = document.getElementById('btnSynth'); if(b){ b.classList.add('active'); b.textContent='■ 停止合成律动'; }
}
function onInit(){
  const inp = document.getElementById('audUpload');
  inp.onchange = ()=>{
    const f = inp.files && inp.files[0]; if(!f) return;
    stopAudio(); ensureAudio();
    if(mediaEl) mediaEl.pause();
    mediaEl = new Audio(URL.createObjectURL(f)); mediaEl.loop = true;
    const src = actx.createMediaElementSource(mediaEl);
    src.connect(analyser); mediaEl.play();
    showToast('正在播放: ' + f.name);
  };
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = S.bg; ctx.fillRect(0,0,w,h); }
  const s = Math.min(w,h)/1080, cx = w*0.5, cy = h*0.5;
  const n = Math.round(S.bars), r0 = S.radius * s;
  let live = false;
  if(analyser && freqData){
    analyser.getByteFrequencyData(freqData);
    for(let i=0;i<32;i++) if(freqData[i] > 2){ live = true; break; }
  }
  const beatPhase = (t * (S.bpm / 60)) % 1;
  const kickPulse = live ? (freqData[2]/255) : Math.pow(1 - beatPhase, 3);
  const rad = r0 * (1 + 0.05 * kickPulse);

  // Outer glow ring
  const rg = ctx.createRadialGradient(cx,cy,rad*0.6,cx,cy,rad*1.85);
  rg.addColorStop(0,'rgba(0,0,0,0)'); rg.addColorStop(0.55, S.c1 + '22'); rg.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle = rg; ctx.fillRect(0,0,w,h);

  const lg = ctx.createLinearGradient(cx-rad, cy-rad, cx+rad, cy+rad);
  lg.addColorStop(0, S.c1); lg.addColorStop(1, S.c2);

  ctx.save();
  ctx.strokeStyle = lg; ctx.lineCap = 'round';
  for(let i=0; i<n; i++){
    const ang = (i / n) * Math.PI * 2 - Math.PI * 0.5;
    let mag;
    if(live){
      const bin = Math.floor((i / n) * (freqData.length * 0.55));
      mag = (freqData[bin] / 255);
    } else {
      mag = 0.16 + 0.42*Math.abs(Math.sin(i*0.32 + t*3.8)) * (0.55 + 0.65*kickPulse) + 0.2*Math.abs(Math.cos(i*0.7 - t*5.2));
    }
    const len = (18 + mag * 180 * S.gain) * s;
    const x1 = cx + Math.cos(ang) * rad, y1 = cy + Math.sin(ang) * rad;
    const x2 = cx + Math.cos(ang) * (rad + len), y2 = cy + Math.sin(ang) * (rad + len);
    ctx.lineWidth = Math.max(2.5, (rad * 2 * Math.PI / n) * 0.48);
    ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke();
  }
  ctx.beginPath(); ctx.arc(cx, cy, rad - 8*s, 0, Math.PI*2);
  ctx.lineWidth = 3*s; ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.stroke();
  ctx.fillStyle = '#f8fafc'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = '800 ' + Math.round(42*s) + 'px -apple-system,"PingFang SC",sans-serif';
  ctx.fillText(S.label || '', cx, cy - 8*s);
  ctx.fillStyle = S.c1;
  ctx.font = '600 ' + Math.round(18*s) + 'px ui-monospace,monospace';
  ctx.fillText(live ? 'LIVE AUDIO ANALYSER' : (S.bpm + ' BPM SYNTH PREVIEW'), cx, cy + 36*s);
  ctx.restore();
}
""",
    },
    {
        "filename": "studio_55_3D旋转立方体展示台_Rotating3DCubeShowcase.html",
        "slug": "studio_55_3d_cube",
        "title_zh": "3D 旋转立方体展示台",
        "title_en": "3D Rotating Cube Showcase",
        "subtitle": "真透视深度排序 + 鼠标拖拽旋转 + 6面文案定制",
        "badge": "STUDIO 55",
        "init_state": {"size": 240, "rotX": 0.55, "rotY": 0.85, "wireframe": False, "c1": "#0284c7", "c2": "#7c3aed", "bg": "#060913", "faces": "STUDIO|MOTION|SHADER|4K UHD|ALPHA|RENDER"},
        "presets": [
            {"label": "科技蓝紫金属块", "dot": "#38bdf8", "vals": {"c1": "#0284c7", "c2": "#7c3aed", "bg": "#060913", "wireframe": False}},
            {"label": "黑金奢华魔方", "dot": "#f59e0b", "vals": {"c1": "#d97706", "c2": "#92400e", "bg": "#0a0806", "wireframe": False}},
            {"label": "全息线框蓝图", "dot": "#22d3ee", "vals": {"c1": "#22d3ee", "c2": "#0ea5e9", "bg": "#040b14", "wireframe": True}},
            {"label": "翡翠琉璃体", "dot": "#10b981", "vals": {"c1": "#10b981", "c2": "#0d9488", "bg": "#040f0c", "wireframe": False}},
        ],
        "controls_html": """
<div class="lr"><span>六面文字 (用 | 分隔 6 项)</span></div>
<input class="txt" data-key="faces">
<div class="crow"><span style="font-size:11px;flex:1">主面色 / 副面色 / 背景</span>
  <input type="color" data-key="c1"><input type="color" data-key="c2"><input type="color" data-key="bg"></div>
<div class="swrap"><div class="lr"><span>立方体尺寸</span><span class="val" id="val_size">240</span></div>
  <input type="range" data-key="size" min="120" max="360" step="10"></div>
<div class="swrap"><div class="lr"><span>X 轴自转速度</span><span class="val" id="val_rotX">0.55</span></div>
  <input type="range" data-key="rotX" min="-2" max="2" step="0.05"></div>
<div class="swrap"><div class="lr"><span>Y 轴自转速度</span><span class="val" id="val_rotY">0.85</span></div>
  <input type="range" data-key="rotY" min="-2" max="2" step="0.05"></div>
<label class="lr" style="cursor:pointer"><span>全息透明线框模式</span><input type="checkbox" data-key="wireframe"></label>
<div class="hint">提示：可在画布上直接按住鼠标拖拽改变视角。</div>
""",
        "render_js": """
let drag = false, mx = 0, my = 0, userAx = 0.4, userAy = 0.6;
function onInit(){
  canvas.onpointerdown = e=>{ drag=true; mx=e.clientX; my=e.clientY; };
  window.onpointerup = ()=>{ drag=false; };
  window.onpointermove = e=>{ if(!drag) return; userAy += (e.clientX-mx)*0.008; userAx += (e.clientY-my)*0.008; mx=e.clientX; my=e.clientY; };
}
const VERTS = [[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]];
const FACES = [[4,5,6,7],[1,0,3,2],[5,1,2,6],[0,4,7,3],[0,1,5,4],[3,7,6,2]];
function rot(v, ax, ay){
  let [x,y,z] = v;
  const cy=Math.cos(ay), sy=Math.sin(ay); [x,z] = [x*cy - z*sy, x*sy + z*cy];
  const cx=Math.cos(ax), sx=Math.sin(ax); [y,z] = [y*cx - z*sx, y*sx + z*cx];
  return [x,y,z];
}
function renderFrame(ctx, w, h, t){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){
    const g = ctx.createRadialGradient(w*0.5,h*0.45,40,w*0.5,h*0.5,Math.max(w,h)*0.65);
    g.addColorStop(0,'#162038'); g.addColorStop(1,S.bg);
    ctx.fillStyle = g; ctx.fillRect(0,0,w,h);
  }
  const s = Math.min(w,h)/1080, sz = S.size * s, fov = 1050 * s;
  const ax = userAx + t * S.rotX, ay = userAy + t * S.rotY;
  const tr = VERTS.map(v=>rot(v, ax, ay));
  const labels = (S.faces||'A|B|C|D|E|F').split('|');
  const order = FACES.map((f, idx)=>{
    const pts = f.map(i=>tr[i]);
    const avgZ = (pts[0][2]+pts[1][2]+pts[2][2]+pts[3][2])/4;
    const ux=pts[1][0]-pts[0][0], uy=pts[1][1]-pts[0][1], uz=pts[1][2]-pts[0][2];
    const vx=pts[3][0]-pts[0][0], vy=pts[3][1]-pts[0][1], vz=pts[3][2]-pts[0][2];
    const nx=uy*vz-uz*vy, ny=uz*vx-ux*vz, nz=ux*vy-uy*vx;
    const nl = Math.hypot(nx,ny,nz)||1;
    const shade = Math.max(0.25, Math.min(1, (nx/nl)*0.35 - (ny/nl)*0.45 + (nz/nl)*0.75));
    return {idx, pts, avgZ, shade};
  }).sort((a,b)=>a.avgZ - b.avgZ);

  order.forEach(({idx, pts, shade})=>{
    const proj = pts.map(([x,y,z])=>{
      const d = fov / (fov - z*sz + 420*s);
      return [w*0.5 + x*sz*d, h*0.5 + y*sz*d];
    });
    ctx.beginPath();
    proj.forEach(([px,py],i)=> i===0 ? ctx.moveTo(px,py) : ctx.lineTo(px,py));
    ctx.closePath();
    if(S.wireframe){
      ctx.fillStyle = S.c1 + '1c'; ctx.fill();
      ctx.strokeStyle = idx%2===0 ? S.c1 : S.c2; ctx.lineWidth = 3*s; ctx.stroke();
    } else {
      ctx.save();
      ctx.fillStyle = idx%2===0 ? S.c1 : S.c2; ctx.fill();
      ctx.fillStyle = 'rgba(0,0,0,' + (1 - shade)*0.62 + ')'; ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,0.45)'; ctx.lineWidth = 2.2*s; ctx.stroke();
      ctx.restore();
    }
    const cx = (proj[0][0]+proj[1][0]+proj[2][0]+proj[3][0])/4;
    const cy = (proj[0][1]+proj[1][1]+proj[2][1]+proj[3][1])/4;
    if(shade > 0.32 || S.wireframe){
      ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.font = '800 ' + Math.round(sz*0.18) + 'px -apple-system,sans-serif';
      ctx.fillText((labels[idx%labels.length]||'').trim(), cx, cy);
    }
  });
}
""",
    },
    {
        "filename": "studio_56_多层视差星空深空舞台_StarfieldParallaxStage.html",
        "slug": "studio_56_starfield_parallax",
        "title_zh": "多层视差星空深空舞台",
        "title_en": "Starfield Parallax Depth Stage",
        "subtitle": "3D 景深星云 + 曲速星轨拖尾 + 流星划空",
        "badge": "STUDIO 56",
        "init_state": {"stars": 420, "speed": 1.2, "streak": 0.45, "nebula": 0.65, "c1": "#38bdf8", "c2": "#a855f7", "bg": "#03050c"},
        "presets": [
            {"label": "深空极光星云", "dot": "#38bdf8", "vals": {"c1": "#38bdf8", "c2": "#a855f7", "bg": "#03050c", "speed": 1.2, "streak": 0.45}},
            {"label": "超光速曲速穿梭", "dot": "#e0f2fe", "vals": {"c1": "#7dd3fc", "c2": "#2563eb", "bg": "#02040a", "speed": 3.4, "streak": 0.92}},
            {"label": "黄金银河星尘", "dot": "#f59e0b", "vals": {"c1": "#fbbf24", "c2": "#ea580c", "bg": "#090604", "speed": 0.9, "streak": 0.3}},
            {"label": "玫瑰星云慢漂", "dot": "#f43f5e", "vals": {"c1": "#fb7185", "c2": "#6366f1", "bg": "#08040e", "speed": 0.7, "streak": 0.25}},
        ],
        "controls_html": """
<div class="crow"><span style="font-size:11px;flex:1">星云主色 / 辅色 / 深空底</span>
  <input type="color" data-key="c1"><input type="color" data-key="c2"><input type="color" data-key="bg"></div>
<div class="swrap"><div class="lr"><span>星辰数量</span><span class="val" id="val_stars">420</span></div>
  <input type="range" data-key="stars" min="120" max="900" step="30"></div>
<div class="swrap"><div class="lr"><span>穿梭航速</span><span class="val" id="val_speed">1.2</span></div>
  <input type="range" data-key="speed" min="0.1" max="5.0" step="0.1" data-unit="x"></div>
<div class="swrap"><div class="lr"><span>星轨拖尾长度</span><span class="val" id="val_streak">0.45</span></div>
  <input type="range" data-key="streak" min="0" max="1" step="0.05"></div>
<div class="swrap"><div class="lr"><span>星云雾气浓度</span><span class="val" id="val_nebula">0.65</span></div>
  <input type="range" data-key="nebula" min="0" max="1" step="0.05"></div>
""",
        "render_js": """
const POOL = Array.from({length:900}, (_,i)=>({
  x: (Math.sin(i*12.9898)*43758.5453 % 1) * 2 - 1,
  y: (Math.sin(i*78.233)*24634.6345 % 1) * 2 - 1,
  z: (i + 1) / 900,
  hue: i % 3
}));
function renderFrame(ctx, w, h, t, dt){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = S.bg; ctx.fillRect(0,0,w,h); }
  const cx = w*0.5 + Math.sin(t*0.35)*w*0.04;
  const cy = h*0.5 + Math.cos(t*0.28)*h*0.04;
  if(S.nebula > 0.02){
    [[0.32,0.38,S.c1],[0.68,0.62,S.c2]].forEach(([bx,by,col],i)=>{
      const g = ctx.createRadialGradient(w*bx+Math.sin(t*0.2+i)*60, h*by+Math.cos(t*0.18+i)*50, 20, w*bx, h*by, Math.max(w,h)*0.45);
      g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.save(); ctx.globalAlpha = 0.24 * S.nebula; ctx.fillStyle = g; ctx.fillRect(0,0,w,h); ctx.restore();
    });
  }
  const n = Math.round(S.stars), fov = Math.min(w,h)*0.72;
  ctx.lineCap = 'round';
  for(let i=0; i<n; i++){
    const st = POOL[i];
    if(S.playing){
      st.z -= dt * 0.24 * S.speed;
      if(st.z <= 0.015) st.z += 1.0;
    }
    const px = cx + (st.x / st.z) * fov;
    const py = cy + (st.y / st.z) * fov;
    if(px < -40 || px > w+40 || py < -40 || py > h+40) continue;
    const pz = Math.min(1, st.z + 0.018 * S.speed * (0.2 + S.streak * 2.2));
    const ox = cx + (st.x / pz) * fov, oy = cy + (st.y / pz) * fov;
    const alpha = Math.min(1, (1 - st.z) * 1.45);
    const sz = Math.max(1.2, (1 - st.z) * 4.2);
    ctx.strokeStyle = st.hue===0 ? '#ffffff' : (st.hue===1 ? S.c1 : S.c2);
    ctx.globalAlpha = alpha;
    ctx.lineWidth = sz;
    ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(px, py); ctx.stroke();
  }
  ctx.globalAlpha = 1;
}
""",
    },
]
