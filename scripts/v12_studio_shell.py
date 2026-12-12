#!/usr/bin/env python3
"""Shared Zero-CDN HTML5 Interactive Studio Shell for studios 49..72.
Dark glassmorphism UI, responsive aspect switcher (16:9 / 9:16 / 1:1), alpha transparency mode,
PNG snapshot export, WebM MediaRecorder capture, keyboard H panel toggle, zero external URLs.
"""
from __future__ import annotations

import json
from pathlib import Path

OUT_DIR = Path("/Users/sbraveyoung/Downloads/AI/video/17_html5_webgl_motion_templates_交互式动态视觉模板")

CSS = """
:root{--bg:#070a10;--panel:rgba(12,17,28,.86);--border:rgba(255,255,255,.14);--text:#eef3fb;--muted:#93a2b8;--accent:#38bdf8}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100%;height:100%;overflow:hidden;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;user-select:none}
.stage{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at center,#131b2c 0%,#05070c 100%)}
#stageCanvas{display:block;max-width:100vw;max-height:100vh;background:#000;box-shadow:0 24px 80px rgba(0,0,0,.74),0 0 0 1px rgba(255,255,255,.08)}
#stageCanvas.checker{background-image:linear-gradient(45deg,#1b2230 25%,transparent 25%),linear-gradient(-45deg,#1b2230 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#1b2230 75%),linear-gradient(-45deg,transparent 75%,#1b2230 75%);background-size:24px 24px;background-position:0 0,0 12px,12px -12px,-12px 0;background-color:#0f141e}
.panel{position:fixed;top:16px;right:16px;width:356px;max-height:calc(100vh - 32px);overflow-y:auto;padding:15px;border-radius:16px;background:var(--panel);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);border:1px solid var(--border);box-shadow:0 20px 50px rgba(0,0,0,.58);transition:opacity .22s,transform .22s;z-index:20}
.panel.hidden{opacity:0;pointer-events:none;transform:translateX(26px)}
.panel::-webkit-scrollbar{width:5px}.panel::-webkit-scrollbar-thumb{background:rgba(255,255,255,.2);border-radius:99px}
.head{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:9px}
.title{font-size:15px;font-weight:700;line-height:1.3}.sub{font-size:11px;color:var(--muted);margin-top:3px;line-height:1.35}
.badge{font-size:10px;font-weight:700;padding:3px 8px;border-radius:999px;background:rgba(56,189,248,.16);color:#7dd3fc;border:1px solid rgba(56,189,248,.38);white-space:nowrap}
.sec{margin-top:10px;padding-top:9px;border-top:1px solid rgba(255,255,255,.09)}
.lr{display:flex;justify-content:space-between;align-items:center;font-size:11.5px;margin-bottom:5px;color:#d8e2f0}
.val{color:#7dd3fc;font-variant-numeric:tabular-nums;font-size:11px;font-weight:600}
.seg{display:grid;grid-template-columns:1fr 1fr;gap:6px}.seg3{display:grid;grid-template-columns:repeat(3,1fr);gap:5px}
.btn{border:1px solid var(--border);background:rgba(255,255,255,.06);color:var(--text);border-radius:9px;padding:7px 8px;font-size:11.5px;font-weight:600;cursor:pointer;transition:.15s;text-align:center}
.btn:hover{background:rgba(255,255,255,.13);border-color:rgba(255,255,255,.3)}
.btn.active{background:rgba(56,189,248,.22);border-color:var(--accent);color:#e0f2fe}
.pbtn{display:flex;align-items:center;gap:6px;text-align:left;padding:7px 8px;font-size:11px}
.sw{width:11px;height:11px;border-radius:50%;flex-shrink:0;border:1px solid rgba(255,255,255,.45)}
.txt,select.txt{width:100%;border-radius:8px;border:1px solid rgba(255,255,255,.16);background:rgba(5,8,15,.78);color:var(--text);padding:6px 8px;font-size:12px;outline:none;user-select:text;font-family:inherit;margin-bottom:6px}
.txt:focus{border-color:var(--accent)}
textarea.txt{resize:vertical;min-height:82px;line-height:1.45;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11px}
.crow{display:flex;align-items:center;gap:8px;margin-bottom:6px}
input[type=color]{width:34px;height:26px;border:1px solid rgba(255,255,255,.25);border-radius:6px;background:none;cursor:pointer;padding:1px}
.swrap{margin-bottom:7px}
input[type=range]{width:100%;height:5px;border-radius:999px;background:rgba(255,255,255,.15);outline:none;-webkit-appearance:none}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:13px;height:13px;border-radius:50%;background:#38bdf8;border:2px solid #fff;cursor:pointer;box-shadow:0 0 8px rgba(56,189,248,.7)}
.actions{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:8px}
.btn-rec{grid-column:1/-1;background:linear-gradient(135deg,#0284c7,#7c3aed);border-color:rgba(255,255,255,.28);padding:9px 12px;font-size:12.5px}
.btn-rec.recording{background:linear-gradient(135deg,#e11d48,#f97316);animation:pr 1.1s infinite}
@keyframes pr{0%,100%{box-shadow:0 0 0 0 rgba(244,63,94,.55)}50%{box-shadow:0 0 0 8px rgba(244,63,94,0)}}
.hint{font-size:10.5px;color:var(--muted);line-height:1.4;margin-top:4px}
.codebox{width:100%;background:rgba(3,6,12,.9);border:1px solid rgba(56,189,248,.32);border-radius:8px;padding:8px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:10.5px;color:#a5f3fc;user-select:text;white-space:pre-wrap;word-break:break-all;max-height:130px;overflow-y:auto;margin-top:6px}
.swatches{display:grid;grid-template-columns:repeat(5,1fr);gap:5px;margin-top:6px}
.swcard{border-radius:7px;padding:6px 3px;text-align:center;cursor:pointer;border:1px solid rgba(255,255,255,.2);font-size:9.5px;font-weight:700;text-shadow:0 1px 3px rgba(0,0,0,.85)}
.foot{display:flex;justify-content:space-between;align-items:center;margin-top:9px;font-size:10px;color:var(--muted)}
.pill{position:fixed;bottom:16px;right:16px;z-index:19;padding:7px 12px;border-radius:999px;font-size:11px;font-weight:600;background:rgba(12,17,28,.76);color:rgba(255,255,255,.88);border:1px solid rgba(255,255,255,.2);backdrop-filter:blur(10px);cursor:pointer;opacity:0;pointer-events:none;transition:opacity .2s}
.pill.show{opacity:.85;pointer-events:auto}.pill:hover{opacity:1}
.toast{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);padding:8px 16px;border-radius:999px;background:rgba(14,165,233,.92);color:#fff;font-size:12px;font-weight:600;opacity:0;pointer-events:none;transition:opacity .22s;z-index:40}
.toast.show{opacity:1}
"""

COMMON_JS = """
const canvas = document.getElementById('stageCanvas');
const ctx = canvas.getContext('2d');
const panel = document.getElementById('panel');
const pill = document.getElementById('pill');
const toastEl = document.getElementById('toast');
const ASPECTS = {'16:9':[1920,1080],'9:16':[1080,1920],'1:1':[1080,1080]};
const S = Object.assign({aspect:'16:9',alpha:false,playing:true,time:0}, INIT_STATE);
let recorder = null, recChunks = [], recStart = 0, lastTs = performance.now();

function showToast(msg){
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  clearTimeout(showToast._t);
  showToast._t = setTimeout(()=>toastEl.classList.remove('show'), 2200);
}
function applyAspect(a){
  S.aspect = a;
  const [w,h] = ASPECTS[a] || ASPECTS['16:9'];
  canvas.width = w; canvas.height = h;
  document.querySelectorAll('[data-aspect]').forEach(b=>b.classList.toggle('active', b.dataset.aspect===a));
  if(typeof onResize === 'function') onResize(w,h);
}
function toggleAlpha(){
  S.alpha = !S.alpha;
  canvas.classList.toggle('checker', S.alpha);
  const b = document.getElementById('btnAlpha');
  if(b){ b.classList.toggle('active', S.alpha); b.textContent = S.alpha ? '透明底: 开 (Alpha)' : '透明底: 关 (黑/景)'; }
}
function togglePanel(){
  const h = panel.classList.toggle('hidden');
  pill.classList.toggle('show', h);
}
function togglePlay(){
  S.playing = !S.playing;
  const b = document.getElementById('btnPlay');
  if(b) b.textContent = S.playing ? '⏸ 暂停' : '▶ 播放';
}
function replayAnim(){
  S.time = 0; S.playing = true;
  const b = document.getElementById('btnPlay');
  if(b) b.textContent = '⏸ 暂停';
  if(typeof onReset === 'function') onReset();
}
function exportPNG(customName){
  renderFrame(ctx, canvas.width, canvas.height, S.time, 0);
  const a = document.createElement('a');
  a.download = (customName || STUDIO_SLUG) + '_' + Date.now() + '.png';
  a.href = canvas.toDataURL('image/png');
  a.click();
  showToast('已导出 PNG 图像');
}
function toggleRecord(){
  const btn = document.getElementById('btnRec');
  if(recorder && recorder.state === 'recording'){
    recorder.stop();
    btn.classList.remove('recording');
    btn.textContent = '● 录制 WebM 视频';
    return;
  }
  if(!canvas.captureStream){ showToast('当前浏览器不支持 Canvas 录制'); return; }
  const stream = canvas.captureStream(30);
  if(typeof attachAudioToStream === 'function') attachAudioToStream(stream);
  const mime = MediaRecorder.isTypeSupported('video/webm;codecs=vp9') ? 'video/webm;codecs=vp9' : 'video/webm';
  recChunks = [];
  recorder = new MediaRecorder(stream, {mimeType:mime, videoBitsPerSecond:8000000});
  recorder.ondataavailable = e => { if(e.data && e.data.size) recChunks.push(e.data); };
  recorder.onstop = () => {
    const blob = new Blob(recChunks, {type:mime});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = STUDIO_SLUG + '_' + S.aspect.replace(':','x') + '.webm';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url), 5000);
    showToast('WebM 视频已保存');
  };
  recStart = performance.now();
  recorder.start(120);
  btn.classList.add('recording');
  btn.textContent = '■ 停止录制 (0.0s)';
}
function bindUI(){
  document.querySelectorAll('[data-aspect]').forEach(b=>b.onclick=()=>applyAspect(b.dataset.aspect));
  document.querySelectorAll('[data-key]').forEach(el=>{
    const k = el.dataset.key;
    const isRange = el.type === 'range';
    const isCheck = el.type === 'checkbox';
    if(isCheck) el.checked = !!S[k];
    else if(S[k] !== undefined) el.value = S[k];
    const syncLabel = ()=>{
      const lbl = document.getElementById('val_' + k);
      if(lbl) lbl.textContent = (el.dataset.prefix||'') + el.value + (el.dataset.unit||'');
    };
    syncLabel();
    const handler = ()=>{
      S[k] = isCheck ? el.checked : (isRange || el.type === 'number' ? parseFloat(el.value) : el.value);
      syncLabel();
      if(typeof onStateChange === 'function') onStateChange(k, S[k]);
    };
    el.addEventListener('input', handler);
    el.addEventListener('change', handler);
  });
  document.querySelectorAll('[data-preset]').forEach(b=>{
    b.onclick = ()=>{
      const idx = parseInt(b.dataset.preset, 10);
      const p = PRESETS[idx];
      if(!p) return;
      Object.assign(S, p.vals);
      document.querySelectorAll('[data-key]').forEach(el=>{
        const k = el.dataset.key;
        if(p.vals[k] !== undefined){
          if(el.type==='checkbox') el.checked = !!p.vals[k];
          else el.value = p.vals[k];
          const lbl = document.getElementById('val_' + k);
          if(lbl) lbl.textContent = (el.dataset.prefix||'') + el.value + (el.dataset.unit||'');
        }
      });
      document.querySelectorAll('[data-preset]').forEach(x=>x.classList.toggle('active', x===b));
      if(typeof onStateChange === 'function') onStateChange('preset', idx);
    };
  });
  window.addEventListener('keydown', e=>{
    if(e.target && (e.target.tagName==='INPUT'||e.target.tagName==='TEXTAREA'||e.target.tagName==='SELECT')) return;
    if(e.key==='h'||e.key==='H') togglePanel();
    if(e.key===' '){ e.preventDefault(); togglePlay(); }
    if(e.key==='r'||e.key==='R') replayAnim();
  });
}
function tick(now){
  const dt = Math.min(0.05, (now - lastTs) / 1000);
  lastTs = now;
  if(S.playing) S.time += dt;
  if(recorder && recorder.state === 'recording'){
    const sec = ((now - recStart)/1000).toFixed(1);
    const btn = document.getElementById('btnRec');
    if(btn) btn.textContent = '■ 停止录制 (' + sec + 's)';
  }
  renderFrame(ctx, canvas.width, canvas.height, S.time, dt);
  requestAnimationFrame(tick);
}
"""


def build_studio_html(cfg: dict) -> str:
    presets = cfg.get("presets", [])
    preset_html = ""
    if presets:
        btns = "".join(
            f'<button class="btn pbtn{" active" if i==0 else ""}" data-preset="{i}">'
            f'<span class="sw" style="background:{p["dot"]}"></span><span>{p["label"]}</span></button>'
            for i, p in enumerate(presets)
        )
        preset_html = f'<div class="sec"><div class="lr"><span>风格预设 Presets</span></div><div class="seg">{btns}</div></div>'

    controls_html = cfg.get("controls_html", "")
    extra_actions = cfg.get("extra_actions_html", "")
    init_json = json.dumps(cfg.get("init_state", {}), ensure_ascii=False)
    presets_json = json.dumps(presets, ensure_ascii=False)
    slug = cfg["slug"]
    default_aspect = cfg.get("default_aspect", "16:9")

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{cfg["title_zh"]} · {cfg["title_en"]}</title>
<style>{CSS}</style>
</head>
<body>
<div class="stage"><canvas id="stageCanvas" width="1920" height="1080"></canvas></div>
<aside class="panel" id="panel">
  <div class="head">
    <div><div class="title">{cfg["title_zh"]}</div><div class="sub">{cfg["title_en"]} · {cfg["subtitle"]}</div></div>
    <span class="badge">{cfg["badge"]}</span>
  </div>
  <div class="sec">
    <div class="lr"><span>画幅比例 Aspect</span><span class="val">Zero-CDN</span></div>
    <div class="seg3">
      <button class="btn{" active" if default_aspect=="16:9" else ""}" data-aspect="16:9">16:9 横屏</button>
      <button class="btn{" active" if default_aspect=="9:16" else ""}" data-aspect="9:16">9:16 竖屏</button>
      <button class="btn{" active" if default_aspect=="1:1" else ""}" data-aspect="1:1">1:1 方形</button>
    </div>
  </div>
  {preset_html}
  <div class="sec">{controls_html}</div>
  <div class="sec">
    <div class="actions">
      <button class="btn" id="btnPlay" onclick="togglePlay()">⏸ 暂停</button>
      <button class="btn" onclick="replayAnim()">↺ 重播</button>
      <button class="btn" id="btnAlpha" onclick="toggleAlpha()">透明底: 关 (黑/景)</button>
      <button class="btn" onclick="exportPNG()">⬇ 导出 PNG</button>
      {extra_actions}
      <button class="btn btn-rec" id="btnRec" onclick="toggleRecord()">● 录制 WebM 视频</button>
    </div>
    <div class="foot"><span>快捷键: H 隐藏面板 · 空格 暂停 · R 重播</span><button class="btn" style="padding:3px 8px;font-size:10px" onclick="togglePanel()">隐藏</button></div>
  </div>
</aside>
<button class="pill" id="pill" onclick="togglePanel()">⚙ 显示控制台 (H)</button>
<div class="toast" id="toast"></div>
<script>
const STUDIO_SLUG = {json.dumps(slug, ensure_ascii=False)};
const INIT_STATE = {init_json};
const PRESETS = {presets_json};
{COMMON_JS}
{cfg["render_js"]}
applyAspect({json.dumps(default_aspect)});
bindUI();
if(typeof onInit === 'function') onInit();
requestAnimationFrame(tick);
</script>
</body>
</html>
"""


def write_studios(studios: list[dict]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for cfg in studios:
        html = build_studio_html(cfg)
        (OUT_DIR / cfg["filename"]).write_text(html, encoding="utf-8")
    print(f"Wrote {len(studios)} studios into {OUT_DIR}")
