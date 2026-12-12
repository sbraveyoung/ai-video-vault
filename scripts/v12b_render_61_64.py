#!/usr/bin/env python3
"""Studio definitions 61..64: Cinema Aspect Cropper, Cinema Palette Extractor & Swatch Exporter, SRT Shifter/Cleaner, Speed-Ramp FFmpeg Generator."""
from __future__ import annotations

STUDIOS_61_64: list[dict] = [
    {
        "filename": "studio_61_电影画幅裁切与取景框预览器_CinemaAspectCropper.html",
        "slug": "studio_61_cinema_cropper",
        "title_zh": "电影画幅裁切与取景框预览器",
        "title_en": "Cinema Aspect Cropper & Frame-Line Previewer",
        "subtitle": "2.39:1 / 1.85:1 / 4:3 / 9:16 构图参考线 + 无损裁切 PNG 导出",
        "badge": "STUDIO 61",
        "init_state": {"ratio": "2.39", "guide": "thirds", "maskOpacity": 0.78, "zoom": 1.0, "panX": 0, "panY": 0, "lineColor": "#facc15"},
        "presets": [
            {"label": "2.39:1 变形宽银幕", "dot": "#facc15", "vals": {"ratio": "2.39", "guide": "thirds", "maskOpacity": 0.82}},
            {"label": "1.85:1 院线标准", "dot": "#38bdf8", "vals": {"ratio": "1.85", "guide": "thirds", "maskOpacity": 0.75}},
            {"label": "4:3 复古学院派", "dot": "#f97316", "vals": {"ratio": "1.333", "guide": "cross", "maskOpacity": 0.85}},
            {"label": "9:16 竖屏裁切预览", "dot": "#10b981", "vals": {"ratio": "0.5625", "guide": "safe", "maskOpacity": 0.82}},
        ],
        "controls_html": """
<div class="lr"><span>上传待构图/裁切图像 (支持任意本地图)</span></div>
<input class="txt" type="file" id="cropImg" accept="image/*" style="padding:4px">
<div class="lr"><span>目标电影画幅比</span></div>
<select class="txt" data-key="ratio">
  <option value="2.39">2.39:1 Anamorphic 变形宽银幕</option>
  <option value="2.0">2.00:1 Univisium 流媒体宽屏</option>
  <option value="1.85">1.85:1 Academy Flat 院线遮幅</option>
  <option value="1.777">16:9 标准横屏</option>
  <option value="1.333">4:3 复古胶片学院画幅</option>
  <option value="0.75">3:4 小红书封面</option>
  <option value="0.5625">9:16 抖音/短视频竖屏</option>
</select>
<div class="lr"><span>取景参考线叠层</span></div>
<select class="txt" data-key="guide">
  <option value="thirds">三分法网格 (Rule of Thirds)</option>
  <option value="cross">中心十字 + 90% 安全区</option>
  <option value="safe">双层广播安全框 (90% / 80%)</option>
  <option value="none">纯遮幅无参考线</option>
</select>
<div class="crow"><span style="font-size:11px;flex:1">参考线颜色</span><input type="color" data-key="lineColor"></div>
<div class="swrap"><div class="lr"><span>遮幅黑边浓度</span><span class="val" id="val_maskOpacity">0.78</span></div>
  <input type="range" data-key="maskOpacity" min="0.2" max="1" step="0.02"></div>
<div class="swrap"><div class="lr"><span>画面缩放</span><span class="val" id="val_zoom">1.0</span></div>
  <input type="range" data-key="zoom" min="0.6" max="2.4" step="0.05" data-unit="x"></div>
<div class="swrap"><div class="lr"><span>水平平移 X</span><span class="val" id="val_panX">0</span></div>
  <input type="range" data-key="panX" min="-350" max="350" step="5" data-unit="px"></div>
<div class="swrap"><div class="lr"><span>垂直平移 Y</span><span class="val" id="val_panY">0</span></div>
  <input type="range" data-key="panY" min="-350" max="350" step="5" data-unit="px"></div>
""",
        "extra_actions_html": '<button class="btn" style="grid-column:1/-1;background:rgba(250,204,21,0.18);border-color:#facc15" onclick="exportCropped()">✂ 仅导出纯净裁切区域 PNG</button>',
        "render_js": """
let srcImg = null, cropBox = {x:0,y:0,w:1920,h:800};
function onInit(){
  const inp = document.getElementById('cropImg');
  inp.onchange = ()=>{
    const f = inp.files && inp.files[0]; if(!f) return;
    const im = new Image(); im.onload = ()=>{ srcImg = im; showToast('已加载图像 ' + im.naturalWidth + 'x' + im.naturalHeight); };
    im.src = URL.createObjectURL(f);
  };
}
function drawSampleScene(ctx, w, h){
  const g = ctx.createLinearGradient(0,0,0,h);
  g.addColorStop(0,'#0c1e38'); g.addColorStop(0.52,'#28527a'); g.addColorStop(0.75,'#f4a261'); g.addColorStop(1,'#1d2432');
  ctx.fillStyle = g; ctx.fillRect(0,0,w,h);
  ctx.fillStyle = '#fde68a'; ctx.beginPath(); ctx.arc(w*0.64, h*0.44, Math.min(w,h)*0.09, 0, Math.PI*2); ctx.fill();
  ctx.fillStyle = '#0f172a';
  ctx.beginPath(); ctx.moveTo(0,h); ctx.lineTo(0,h*0.66); ctx.lineTo(w*0.28,h*0.46); ctx.lineTo(w*0.54,h*0.62); ctx.lineTo(w*0.82,h*0.40); ctx.lineTo(w,h*0.58); ctx.lineTo(w,h); ctx.closePath(); ctx.fill();
}
function drawSourceLayer(ctx, w, h){
  ctx.save();
  ctx.translate(w*0.5 + S.panX, h*0.5 + S.panY);
  ctx.scale(S.zoom, S.zoom);
  if(srcImg && srcImg.naturalWidth > 0){
    const sc = Math.max(w / srcImg.naturalWidth, h / srcImg.naturalHeight);
    const dw = srcImg.naturalWidth * sc, dh = srcImg.naturalHeight * sc;
    ctx.drawImage(srcImg, -dw/2, -dh/2, dw, dh);
  } else {
    ctx.translate(-w*0.5, -h*0.5); drawSampleScene(ctx, w, h);
  }
  ctx.restore();
}
function exportCropped(){
  const oc = document.createElement('canvas');
  oc.width = Math.max(2, Math.round(cropBox.w)); oc.height = Math.max(2, Math.round(cropBox.h));
  const ox = oc.getContext('2d');
  ox.translate(-cropBox.x, -cropBox.y);
  drawSourceLayer(ox, canvas.width, canvas.height);
  const a = document.createElement('a');
  a.download = 'cropped_' + S.ratio + '_' + oc.width + 'x' + oc.height + '.png';
  a.href = oc.toDataURL('image/png'); a.click();
  showToast('已导出纯净裁切图 ' + oc.width + 'x' + oc.height);
}
function renderFrame(ctx, w, h){
  ctx.clearRect(0,0,w,h);
  drawSourceLayer(ctx, w, h);
  const target = parseFloat(S.ratio) || 2.39;
  let cw = w, ch = w / target;
  if(ch > h){ ch = h; cw = h * target; }
  const cx = (w - cw) / 2, cy = (h - ch) / 2;
  cropBox = {x:cx, y:cy, w:cw, h:ch};

  // Matte mask outside frame
  ctx.fillStyle = 'rgba(0,0,0,' + S.maskOpacity + ')';
  ctx.fillRect(0, 0, w, cy); ctx.fillRect(0, cy+ch, w, h-(cy+ch));
  ctx.fillRect(0, cy, cx, ch); ctx.fillRect(cx+cw, cy, w-(cx+cw), ch);

  // Frame border + guides
  ctx.save();
  ctx.strokeStyle = S.lineColor; ctx.lineWidth = 2.4;
  ctx.strokeRect(cx, cy, cw, ch);
  ctx.globalAlpha = 0.65; ctx.lineWidth = 1.5;
  if(S.guide === 'thirds'){
    for(let i=1;i<=2;i++){
      ctx.beginPath(); ctx.moveTo(cx+cw*i/3, cy); ctx.lineTo(cx+cw*i/3, cy+ch); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(cx, cy+ch*i/3); ctx.lineTo(cx+cw, cy+ch*i/3); ctx.stroke();
    }
  } else if(S.guide === 'cross'){
    ctx.beginPath(); ctx.moveTo(cx+cw/2-28, cy+ch/2); ctx.lineTo(cx+cw/2+28, cy+ch/2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx+cw/2, cy+ch/2-28); ctx.lineTo(cx+cw/2, cy+ch/2+28); ctx.stroke();
    ctx.strokeRect(cx+cw*0.05, cy+ch*0.05, cw*0.9, ch*0.9);
  } else if(S.guide === 'safe'){
    ctx.strokeRect(cx+cw*0.05, cy+ch*0.05, cw*0.9, ch*0.9);
    ctx.setLineDash([8,6]); ctx.strokeRect(cx+cw*0.1, cy+ch*0.1, cw*0.8, ch*0.8);
  }
  ctx.setLineDash([]); ctx.globalAlpha = 0.92;
  ctx.fillStyle = S.lineColor; ctx.font = '700 22px ui-monospace,monospace';
  ctx.fillText('ASPECT ' + S.ratio + ':1  [' + Math.round(cw) + '×' + Math.round(ch) + ']', cx + 16, Math.max(30, cy - 12));
  ctx.restore();
}
""",
    },
    {
        "filename": "studio_62_电影配色提取与色卡导出器_CinemaPaletteExtractor.html",
        "slug": "studio_62_palette_extractor",
        "title_zh": "电影配色提取与色卡导出器",
        "title_en": "Cinema Color Palette Extractor & Swatch Card Exporter",
        "subtitle": "上传任意剧照 -> 自动量化提取 5 组 HEX 色值 -> 一键导出电影色卡 PNG",
        "badge": "STUDIO 62",
        "init_state": {"filmTitle": "NIGHT HORIZON · COLOR STUDY", "scenePreset": "tealOrange", "cardStyle": "dark", "showRGB": True},
        "presets": [
            {"label": "好莱坞青橙夜景", "dot": "#f59e0b", "vals": {"scenePreset": "tealOrange", "cardStyle": "dark"}},
            {"label": "赛博霓虹紫青", "dot": "#ec4899", "vals": {"scenePreset": "cyberNeon", "cardStyle": "dark"}},
            {"label": "胶片北欧森林绿", "dot": "#10b981", "vals": {"scenePreset": "nordicForest", "cardStyle": "light"}},
            {"label": "沙漠暖金日落", "dot": "#ea580c", "vals": {"scenePreset": "desertGold", "cardStyle": "dark"}},
        ],
        "controls_html": """
<div class="lr"><span>上传任意剧照 / 参考图自动取色</span></div>
<input class="txt" type="file" id="palImg" accept="image/*" style="padding:4px">
<div class="lr"><span>色卡电影片名 / 标注</span></div>
<input class="txt" data-key="filmTitle">
<div class="lr"><span>卡片底板风格</span></div>
<select class="txt" data-key="cardStyle">
  <option value="dark">影院暗黑质感卡 (Cinema Dark)</option>
  <option value="light">画册宣纸纯白卡 (Editorial White)</option>
</select>
<label class="lr" style="cursor:pointer"><span>显示 RGB 数值</span><input type="checkbox" data-key="showRGB"></label>
<div class="lr" style="margin-top:6px"><span>提取的 5 组主色 (点击复制 HEX)</span></div>
<div class="swatches" id="swatchGrid"></div>
""",
        "extra_actions_html": '<button class="btn" style="grid-column:1/-1;background:rgba(56,189,248,0.2);border-color:#38bdf8" onclick="exportPNG(\'cinema_palette_card\')">🎨 导出高清电影色卡 PNG</button>',
        "render_js": """
let uploadedImg = null;
let extracted = ['#0B1F2E','#184E68','#2D8B9B','#E08E45','#F4D06F'];
const BUILTIN = {
  tealOrange: ['#081726','#14455E','#2A7F8E','#D97736','#F4C96B'],
  cyberNeon: ['#090617','#2A1354','#7C2AE8','#EC4899','#38BDF8'],
  nordicForest: ['#0D1B18','#1E3F35','#3F6E5C','#94A89A','#DCE3DC'],
  desertGold: ['#1E110B','#69321C','#B85B2A','#E69F4E','#F7DE9C']
};
function rgbToHex(r,g,b){ return '#' + [r,g,b].map(v=>Math.max(0,Math.min(255,Math.round(v))).toString(16).padStart(2,'0')).join('').toUpperCase(); }
function extractKMeans(img){
  const tc = document.createElement('canvas'); tc.width = 72; tc.height = 48;
  const tx = tc.getContext('2d'); tx.drawImage(img, 0, 0, 72, 48);
  const d = tx.getImageData(0,0,72,48).data;
  const pts = [];
  for(let i=0;i<d.length;i+=4){ if(d[i+3]>128) pts.push([d[i],d[i+1],d[i+2]]); }
  if(pts.length < 5) return BUILTIN.tealOrange.slice();
  const K = 5;
  let centers = Array.from({length:K}, (_,k)=>pts[Math.floor((k+0.5)*pts.length/K)].slice());
  for(let it=0;it<10;it++){
    const sums = Array.from({length:K}, ()=>[0,0,0,0]);
    for(const p of pts){
      let bi=0, bd=1e9;
      for(let k=0;k<K;k++){
        const c=centers[k], dist=(p[0]-c[0])**2+(p[1]-c[1])**2+(p[2]-c[2])**2;
        if(dist<bd){ bd=dist; bi=k; }
      }
      sums[bi][0]+=p[0]; sums[bi][1]+=p[1]; sums[bi][2]+=p[2]; sums[bi][3]++;
    }
    for(let k=0;k<K;k++){
      if(sums[k][3]>0) centers[k]=[sums[k][0]/sums[k][3], sums[k][1]/sums[k][3], sums[k][2]/sums[k][3]];
    }
  }
  centers.sort((a,b)=>(a[0]*0.299+a[1]*0.587+a[2]*0.114)-(b[0]*0.299+b[1]*0.587+b[2]*0.114));
  return centers.map(c=>rgbToHex(c[0],c[1],c[2]));
}
function refreshSwatches(){
  const g = document.getElementById('swatchGrid'); if(!g) return;
  g.innerHTML = extracted.map(hex=>'<div class="swcard" style="background:'+hex+'" onclick="copyHex(\\''+hex+'\\')">'+hex+'</div>').join('');
}
function copyHex(h){
  if(navigator.clipboard) navigator.clipboard.writeText(h);
  showToast('已复制色值 ' + h);
}
function onStateChange(k){
  if(k==='preset' || k==='scenePreset'){
    if(!uploadedImg){ extracted = (BUILTIN[S.scenePreset]||BUILTIN.tealOrange).slice(); refreshSwatches(); }
  }
}
function onInit(){
  refreshSwatches();
  const inp = document.getElementById('palImg');
  inp.onchange = ()=>{
    const f = inp.files && inp.files[0]; if(!f) return;
    const im = new Image();
    im.onload = ()=>{ uploadedImg = im; extracted = extractKMeans(im); refreshSwatches(); showToast('已提取 5 组电影主色'); };
    im.src = URL.createObjectURL(f);
  };
}
function renderFrame(ctx, w, h){
  ctx.clearRect(0,0,w,h);
  const dark = S.cardStyle === 'dark';
  if(!S.alpha){ ctx.fillStyle = dark ? '#0b0e14' : '#f4f1ea'; ctx.fillRect(0,0,w,h); }
  const pad = Math.min(w,h)*0.055;
  const imgX = pad, imgY = pad, imgW = w - pad*2, imgH = h * 0.62;

  // Frame image
  ctx.save(); ctx.beginPath(); ctx.roundRect(imgX, imgY, imgW, imgH, 16); ctx.clip();
  if(uploadedImg && uploadedImg.naturalWidth > 0){
    const sc = Math.max(imgW/uploadedImg.naturalWidth, imgH/uploadedImg.naturalHeight);
    const dw = uploadedImg.naturalWidth*sc, dh = uploadedImg.naturalHeight*sc;
    ctx.drawImage(uploadedImg, imgX+(imgW-dw)/2, imgY+(imgH-dh)/2, dw, dh);
  } else {
    const pal = BUILTIN[S.scenePreset] || BUILTIN.tealOrange;
    const g = ctx.createLinearGradient(imgX, imgY, imgX+imgW, imgY+imgH);
    g.addColorStop(0, pal[0]); g.addColorStop(0.35, pal[1]); g.addColorStop(0.62, pal[2]); g.addColorStop(0.84, pal[3]); g.addColorStop(1, pal[4]);
    ctx.fillStyle = g; ctx.fillRect(imgX, imgY, imgW, imgH);
    ctx.fillStyle = pal[4]; ctx.globalAlpha = 0.82;
    ctx.beginPath(); ctx.arc(imgX+imgW*0.72, imgY+imgH*0.36, imgH*0.18, 0, Math.PI*2); ctx.fill();
    ctx.globalAlpha = 0.85; ctx.fillStyle = pal[0];
    ctx.beginPath(); ctx.moveTo(imgX,imgY+imgH); ctx.lineTo(imgX,imgY+imgH*0.74); ctx.lineTo(imgX+imgW*0.32,imgY+imgH*0.54); ctx.lineTo(imgX+imgW*0.64,imgY+imgH*0.70); ctx.lineTo(imgX+imgW,imgY+imgH*0.50); ctx.lineTo(imgX+imgW,imgY+imgH); ctx.closePath(); ctx.fill();
  }
  ctx.restore();

  // Title + 5 Swatch cards
  const textCol = dark ? '#f1f5f9' : '#111827';
  const mutedCol = dark ? '#94a3b8' : '#64748b';
  const titleY = imgY + imgH + h*0.048;
  ctx.fillStyle = textCol; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.font = '800 ' + Math.round(Math.min(w,h)*0.032) + 'px -apple-system,"PingFang SC",sans-serif';
  ctx.fillText(S.filmTitle || '', imgX, titleY);
  ctx.fillStyle = mutedCol; ctx.textAlign = 'right';
  ctx.font = '600 ' + Math.round(Math.min(w,h)*0.018) + 'px ui-monospace,monospace';
  ctx.fillText('5-COLOR K-MEANS PALETTE', imgX + imgW, titleY);

  const swY = titleY + h*0.042, swH = h - swY - pad;
  const gap = Math.min(w,h)*0.016, swW = (imgW - gap*4)/5;
  extracted.forEach((hex, i)=>{
    const sx = imgX + i*(swW+gap);
    ctx.fillStyle = hex;
    ctx.beginPath(); ctx.roundRect(sx, swY, swW, swH*0.68, 12); ctx.fill();
    ctx.fillStyle = textCol; ctx.textAlign = 'center';
    ctx.font = '800 ' + Math.round(Math.min(w,h)*0.023) + 'px ui-monospace,monospace';
    ctx.fillText(hex, sx + swW/2, swY + swH*0.80);
    if(S.showRGB){
      const r=parseInt(hex.slice(1,3),16), gv=parseInt(hex.slice(3,5),16), b=parseInt(hex.slice(5,7),16);
      ctx.fillStyle = mutedCol;
      ctx.font = '600 ' + Math.round(Math.min(w,h)*0.0145) + 'px ui-monospace,monospace';
      ctx.fillText('RGB ' + r + ',' + gv + ',' + b, sx + swW/2, swY + swH*0.93);
    }
  });
}
""",
    },
    {
        "filename": "studio_63_SRT字幕时间轴平移与清洗工具_SRTSubtitleShifterUtility.html",
        "slug": "studio_63_srt_shifter",
        "title_zh": "SRT 字幕时间轴平移与清洗工具",
        "title_en": "SRT Subtitle Timing Shifter & Cleaner Utility",
        "subtitle": "毫秒级整体平移 + 帧率变速缩放 + 清除标签/噪声 + 一键下载 .SRT",
        "badge": "STUDIO 63",
        "init_state": {
            "offsetMs": 500, "speedScale": 1.0, "stripHtml": True, "stripBrackets": True, "reindex": True,
            "srtIn": "1\n00:00:01,000 --> 00:00:03,400\n<i>[轻风拂过]</i> 晨雾漫过山谷，天色渐明。\n\n4\n00:00:04,200 --> 00:00:07,600\n<b>镜头缓缓推进</b>，呈现城市天际线。\n\n9\n00:00:08,500 --> 00:00:11,900\n(低频环境音)  夜幕降临，灯火次第点亮。",
        },
        "presets": [
            {"label": "+0.5s 延后校准", "dot": "#38bdf8", "vals": {"offsetMs": 500, "speedScale": 1.0}},
            {"label": "-1.0s 提前对齐", "dot": "#f43f5e", "vals": {"offsetMs": -1000, "speedScale": 1.0}},
            {"label": "23.976→25fps 加速", "dot": "#f59e0b", "vals": {"offsetMs": 0, "speedScale": 0.959}},
            {"label": "纯清洗不变时", "dot": "#10b981", "vals": {"offsetMs": 0, "speedScale": 1.0}},
        ],
        "controls_html": """
<div class="lr"><span>导入本地 .SRT 字幕文件</span></div>
<input class="txt" type="file" id="srtFile" accept=".srt,.txt" style="padding:4px">
<div class="lr"><span>原始 SRT 内容 (可直接粘贴编辑)</span></div>
<textarea class="txt" data-key="srtIn" id="srtInput" style="min-height:92px"></textarea>
<div class="swrap"><div class="lr"><span>时间轴整体偏移</span><span class="val" id="val_offsetMs">500</span></div>
  <input type="range" data-key="offsetMs" min="-10000" max="10000" step="50" data-unit=" ms"></div>
<div class="swrap"><div class="lr"><span>时间缩放倍率 (帧率换算)</span><span class="val" id="val_speedScale">1.0</span></div>
  <input type="range" data-key="speedScale" min="0.85" max="1.15" step="0.001" data-unit="x"></div>
<label class="lr" style="cursor:pointer"><span>清除 HTML 标签 (&lt;i&gt;/&lt;b&gt;/&lt;font&gt;)</span><input type="checkbox" data-key="stripHtml"></label>
<label class="lr" style="cursor:pointer"><span>清除方/圆括号音效注记 ([...]/(...))</span><input type="checkbox" data-key="stripBrackets"></label>
<label class="lr" style="cursor:pointer"><span>自动重排编号 (1..N)</span><input type="checkbox" data-key="reindex"></label>
<div class="codebox" id="srtPreview"></div>
""",
        "extra_actions_html": '<button class="btn" onclick="copySRT()">📋 复制清洗 SRT</button><button class="btn" onclick="downloadSRT()">⬇ 下载 .SRT 文件</button>',
        "render_js": """
let parsedOrig = [], parsedOut = [], outText = '';
function toMs(h,m,s,ms){ return ((+h*3600)+(+m*60)+(+s))*1000 + (+ms); }
function fmtMs(total){
  const cl = Math.max(0, Math.round(total));
  const h = Math.floor(cl/3600000), m = Math.floor((cl%3600000)/60000), s = Math.floor((cl%60000)/1000), ms = cl%1000;
  return String(h).padStart(2,'0')+':'+String(m).padStart(2,'0')+':'+String(s).padStart(2,'0')+','+String(ms).padStart(3,'0');
}
function processSRT(){
  const raw = (S.srtIn||'').replace(/\\r\\n/g,'\\n').trim();
  const blocks = raw ? raw.split(/\\n\\s*\\n/) : [];
  parsedOrig = []; parsedOut = [];
  const linesOut = [];
  const reTime = /(\\d{2}):(\\d{2}):(\\d{2})[,.](\\d{3})\\s*-->\\s*(\\d{2}):(\\d{2}):(\\d{2})[,.](\\d{3})/;
  blocks.forEach((b, idx)=>{
    const ls = b.split('\\n');
    const ti = ls.findIndex(l=>reTime.test(l));
    if(ti < 0) return;
    const m = ls[ti].match(reTime);
    const s0 = toMs(m[1],m[2],m[3],m[4]), e0 = toMs(m[5],m[6],m[7],m[8]);
    let txt = ls.slice(ti+1).join('\\n');
    if(S.stripHtml) txt = txt.replace(/<[^>]+>/g,'');
    if(S.stripBrackets) txt = txt.replace(/\\[[^\\]]*\\]|\\([^)]*\\)/g,'');
    txt = txt.replace(/[ \\t]{2,}/g,' ').replace(/^\\s+|\\s+$/gm,'').trim();
    if(!txt) return;
    const s1 = Math.max(0, s0 * S.speedScale + S.offsetMs);
    const e1 = Math.max(s1 + 120, e0 * S.speedScale + S.offsetMs);
    const id = S.reindex ? (parsedOut.length + 1) : (ls[0] || (idx+1));
    parsedOrig.push({s:s0, e:e0, txt:ls.slice(ti+1).join(' ')});
    parsedOut.push({id, s:s1, e:e1, txt});
    linesOut.push(id + '\\n' + fmtMs(s1) + ' --> ' + fmtMs(e1) + '\\n' + txt);
  });
  outText = linesOut.join('\\n\\n') + (linesOut.length ? '\\n' : '');
  const box = document.getElementById('srtPreview');
  if(box) box.textContent = outText || '(无有效字幕块)';
}
function copySRT(){ if(navigator.clipboard) navigator.clipboard.writeText(outText); showToast('已复制 ' + parsedOut.length + ' 条清洗后字幕'); }
function downloadSRT(){
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([outText], {type:'text/plain;charset=utf-8'}));
  a.download = 'cleaned_shifted_' + Date.now() + '.srt'; a.click();
  showToast('已下载 .SRT 文件');
}
function onStateChange(){ processSRT(); }
function onInit(){
  processSRT();
  const f = document.getElementById('srtFile');
  f.onchange = ()=>{
    const file = f.files && f.files[0]; if(!file) return;
    const rd = new FileReader();
    rd.onload = ()=>{ S.srtIn = String(rd.result||''); document.getElementById('srtInput').value = S.srtIn; processSRT(); showToast('已导入 ' + file.name); };
    rd.readAsText(file, 'utf-8');
  };
}
function renderFrame(ctx, w, h){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = '#070b14'; ctx.fillRect(0,0,w,h); }
  const s = Math.min(w,h)/1080, pad = 70*s;
  ctx.fillStyle = '#f8fafc'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.font = '800 ' + Math.round(38*s) + 'px -apple-system,"PingFang SC",sans-serif';
  ctx.fillText('SRT 时间轴可视化对比 · ' + parsedOut.length + ' 条有效字幕', pad, 76*s);
  ctx.fillStyle = '#94a3b8'; ctx.font = '600 ' + Math.round(20*s) + 'px ui-monospace,monospace';
  ctx.fillText('OFFSET: ' + (S.offsetMs>=0?'+':'') + S.offsetMs + 'ms  |  SCALE: ' + S.speedScale.toFixed(3) + 'x', pad, 122*s);

  const maxT = Math.max(15000, ...parsedOrig.map(x=>x.e), ...parsedOut.map(x=>x.e)) * 1.06;
  const trackX = pad, trackW = w - pad*2;
  const drawTrack = (y, label, arr, col)=>{
    ctx.fillStyle = '#cbd5e1'; ctx.font = '700 ' + Math.round(20*s) + 'px sans-serif';
    ctx.fillText(label, trackX, y - 24*s);
    ctx.fillStyle = 'rgba(255,255,255,0.06)'; ctx.fillRect(trackX, y, trackW, 64*s);
    arr.forEach(it=>{
      const x1 = trackX + (it.s/maxT)*trackW, bw = Math.max(8, ((it.e-it.s)/maxT)*trackW);
      ctx.fillStyle = col; ctx.beginPath(); ctx.roundRect(x1, y+8*s, bw, 48*s, 8*s); ctx.fill();
    });
  };
  drawTrack(200*s, '原始轨道 ORIGINAL', parsedOrig, 'rgba(148,163,184,0.65)');
  drawTrack(330*s, '校准输出 SHIFTED & CLEANED', parsedOut, 'rgba(56,189,248,0.88)');

  // List first 5 cleaned cue previews
  parsedOut.slice(0,5).forEach((it, i)=>{
    const y = 460*s + i*104*s;
    ctx.fillStyle = 'rgba(255,255,255,0.05)'; ctx.beginPath(); ctx.roundRect(pad, y, trackW, 86*s, 14*s); ctx.fill();
    ctx.fillStyle = '#38bdf8'; ctx.font = '700 ' + Math.round(20*s) + 'px ui-monospace,monospace';
    ctx.fillText('#' + it.id + '   ' + fmtMs(it.s) + '  -->  ' + fmtMs(it.e), pad + 24*s, y + 28*s);
    ctx.fillStyle = '#f8fafc'; ctx.font = '600 ' + Math.round(24*s) + 'px "PingFang SC",sans-serif';
    ctx.fillText(it.txt.replace(/\\n/g,'  /  '), pad + 24*s, y + 62*s);
  });
}
""",
    },
    {
        "filename": "studio_64_变速曲线可视化与FFmpeg表达式生成器_SpeedRampCurveGenerator.html",
        "slug": "studio_64_speed_ramp_curve",
        "title_zh": "变速曲线可视化与 FFmpeg 表达式生成器",
        "title_en": "Speed-Ramp Keyframe Curve & FFmpeg Generator",
        "subtitle": "5节点拖拽调速曲线 + 实时速度球演示 + 自动输出 macOS FFmpeg 命令",
        "badge": "STUDIO 64",
        "init_state": {"dur": 8.0, "fps": 60, "k0": 2.0, "k1": 2.2, "k2": 0.35, "k3": 0.45, "k4": 2.4},
        "presets": [
            {"label": "子弹时间慢放", "dot": "#38bdf8", "vals": {"k0": 2.0, "k1": 2.2, "k2": 0.35, "k3": 0.45, "k4": 2.4}},
            {"label": "快切急刹渐慢", "dot": "#f43f5e", "vals": {"k0": 3.2, "k1": 1.6, "k2": 0.5, "k3": 0.35, "k4": 0.3}},
            {"label": "缓启冲刺加速", "dot": "#f59e0b", "vals": {"k0": 0.4, "k1": 0.5, "k2": 1.4, "k3": 2.8, "k4": 3.5}},
            {"label": "心跳双次慢推", "dot": "#a855f7", "vals": {"k0": 2.2, "k1": 0.4, "k2": 2.4, "k3": 0.4, "k4": 2.2}},
        ],
        "controls_html": """
<div class="swrap"><div class="lr"><span>素材总时长</span><span class="val" id="val_dur">8.0</span></div>
  <input type="range" data-key="dur" min="3" max="30" step="0.5" data-unit="s"></div>
<div class="swrap"><div class="lr"><span>目标补帧帧率</span><span class="val" id="val_fps">60</span></div>
  <input type="range" data-key="fps" min="24" max="60" step="6" data-unit="fps"></div>
<div class="swrap"><div class="lr"><span>节点 1 速度 (0%)</span><span class="val" id="val_k0">2.0</span></div>
  <input type="range" data-key="k0" min="0.25" max="4.0" step="0.05" data-unit="x"></div>
<div class="swrap"><div class="lr"><span>节点 2 速度 (25%)</span><span class="val" id="val_k1">2.2</span></div>
  <input type="range" data-key="k1" min="0.25" max="4.0" step="0.05" data-unit="x"></div>
<div class="swrap"><div class="lr"><span>节点 3 速度 (50%)</span><span class="val" id="val_k2">0.35</span></div>
  <input type="range" data-key="k2" min="0.25" max="4.0" step="0.05" data-unit="x"></div>
<div class="swrap"><div class="lr"><span>节点 4 速度 (75%)</span><span class="val" id="val_k3">0.45</span></div>
  <input type="range" data-key="k3" min="0.25" max="4.0" step="0.05" data-unit="x"></div>
<div class="swrap"><div class="lr"><span>节点 5 速度 (100%)</span><span class="val" id="val_k4">2.4</span></div>
  <input type="range" data-key="k4" min="0.25" max="4.0" step="0.05" data-unit="x"></div>
<div class="codebox" id="ffCmd"></div>
""",
        "extra_actions_html": '<button class="btn" style="grid-column:1/-1;background:rgba(16,185,129,0.2);border-color:#10b981" onclick="copyFF()">📋 复制 macOS FFmpeg 变速命令</button>',
        "render_js": """
let ffText = '', playU = 0;
function buildFFCmd(){
  const ks = [S.k0, S.k1, S.k2, S.k3, S.k4];
  const segDur = S.dur / 4;
  const parts = [], labels = [];
  for(let i=0;i<4;i++){
    const avgSpd = (ks[i] + ks[i+1]) / 2;
    const pts = (1 / Math.max(0.1, avgSpd)).toFixed(4);
    const t0 = (i*segDur).toFixed(2), t1 = ((i+1)*segDur).toFixed(2);
    const smooth = avgSpd < 0.85 ? ',minterpolate=fps=' + Math.round(S.fps) + ':mi_mode=mci:mc_mode=aobmc' : '';
    parts.push('[0:v]trim=start=' + t0 + ':end=' + t1 + ',setpts=' + pts + '*(PTS-STARTPTS)' + smooth + '[v' + i + ']');
    labels.push('[v' + i + ']');
  }
  const fc = parts.join(';\\n') + ';\\n' + labels.join('') + 'concat=n=4:v=1:a=0,fps=' + Math.round(S.fps) + '[v]';
  ffText = '/opt/homebrew/bin/ffmpeg -y -i input.mp4 -filter_complex "' + fc + '" -map "[v]" -an -c:v libx264 -crf 17 -pix_fmt yuv420p output_ramp.mp4';
  const box = document.getElementById('ffCmd'); if(box) box.textContent = ffText;
}
function copyFF(){ if(navigator.clipboard) navigator.clipboard.writeText(ffText); showToast('已复制 FFmpeg 变速命令'); }
function onStateChange(){ buildFFCmd(); }
function onInit(){ buildFFCmd(); }
function sampleSpeed(u){
  const ks = [S.k0, S.k1, S.k2, S.k3, S.k4];
  const pos = Math.max(0, Math.min(3.999, u*4));
  const i = Math.floor(pos), f = pos - i;
  const sm = f*f*(3-2*f);
  return ks[i]*(1-sm) + ks[i+1]*sm;
}
function renderFrame(ctx, w, h, t, dt){
  ctx.clearRect(0,0,w,h);
  if(!S.alpha){ ctx.fillStyle = '#060a13'; ctx.fillRect(0,0,w,h); }
  const s = Math.min(w,h)/1080;
  const gx = w*0.1, gy = h*0.18, gw = w*0.8, gh = h*0.58;
  const toX = u => gx + gw*u;
  const toY = v => gy + gh*(1 - (v - 0.2)/(4.0 - 0.2));

  // Grid + 1.0x reference line
  ctx.save();
  [0.5, 1.0, 2.0, 3.0, 4.0].forEach(val=>{
    const y = toY(val);
    ctx.strokeStyle = val===1.0 ? 'rgba(250,204,21,0.55)' : 'rgba(255,255,255,0.1)';
    ctx.lineWidth = val===1.0 ? 2.2*s : 1.2*s;
    ctx.beginPath(); ctx.moveTo(gx,y); ctx.lineTo(gx+gw,y); ctx.stroke();
    ctx.fillStyle = val===1.0 ? '#facc15' : '#94a3b8';
    ctx.font = '700 ' + Math.round(18*s) + 'px ui-monospace,monospace';
    ctx.textAlign = 'right'; ctx.fillText(val.toFixed(1)+'x', gx-14*s, y+5*s);
  });

  // Area fill under curve
  const cg = ctx.createLinearGradient(0, gy, 0, gy+gh);
  cg.addColorStop(0,'rgba(56,189,248,0.42)'); cg.addColorStop(1,'rgba(56,189,248,0.02)');
  ctx.beginPath(); ctx.moveTo(toX(0), gy+gh);
  for(let i=0;i<=120;i++){ const u=i/120; ctx.lineTo(toX(u), toY(sampleSpeed(u))); }
  ctx.lineTo(toX(1), gy+gh); ctx.closePath(); ctx.fillStyle = cg; ctx.fill();

  // Stroke curve
  ctx.beginPath();
  for(let i=0;i<=120;i++){ const u=i/120; const x=toX(u), y=toY(sampleSpeed(u)); if(i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y); }
  ctx.strokeStyle = '#38bdf8'; ctx.lineWidth = 4.5*s; ctx.stroke();

  // 5 Keyframe handles
  [S.k0,S.k1,S.k2,S.k3,S.k4].forEach((kv,i)=>{
    const x = toX(i/4), y = toY(kv);
    ctx.fillStyle = '#0f172a'; ctx.strokeStyle = '#38bdf8'; ctx.lineWidth = 3.5*s;
    ctx.beginPath(); ctx.arc(x, y, 10*s, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#e0f2fe'; ctx.textAlign = 'center';
    ctx.font = '700 ' + Math.round(18*s) + 'px ui-monospace,monospace';
    ctx.fillText(kv.toFixed(2)+'x', x, y - 22*s);
  });

  // Live speed-modulated playhead dot
  const curSpd = sampleSpeed(playU);
  if(S.playing){ playU = (playU + dt * (curSpd / S.dur)) % 1; }
  const px = toX(playU), py = toY(curSpd);
  ctx.strokeStyle = 'rgba(244,63,94,0.65)'; ctx.lineWidth = 2*s;
  ctx.beginPath(); ctx.moveTo(px, gy); ctx.lineTo(px, gy+gh); ctx.stroke();
  ctx.fillStyle = '#f43f5e'; ctx.shadowColor = '#f43f5e'; ctx.shadowBlur = 18*s;
  ctx.beginPath(); ctx.arc(px, py, 13*s, 0, Math.PI*2); ctx.fill(); ctx.shadowBlur = 0;

  // Motion demo bar at bottom
  const barY = h*0.85;
  ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.beginPath(); ctx.roundRect(gx, barY, gw, 26*s, 13*s); ctx.fill();
  ctx.fillStyle = '#38bdf8'; ctx.beginPath(); ctx.arc(gx + gw*playU, barY + 13*s, 16*s, 0, Math.PI*2); ctx.fill();
  ctx.fillStyle = '#f8fafc'; ctx.textAlign = 'left';
  ctx.font = '800 ' + Math.round(30*s) + 'px -apple-system,"PingFang SC",sans-serif';
  ctx.fillText('实时瞬时倍速: ' + curSpd.toFixed(2) + 'x  ·  FFmpeg 4段平滑变速表达式已就绪', gx, h*0.095);
  ctx.restore();
}
""",
    },
]
