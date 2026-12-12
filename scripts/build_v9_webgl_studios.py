#!/usr/bin/env python3
"""Generate 12 standalone, zero-CDN, 60fps real-time WebGL2/GLSL VFX Studio HTML apps (webgl_01..webgl_12.html).

Strict rules:
- Writes ONLY into 17_html5_webgl_motion_templates_交互式动态视觉模板/webgl_01..12.html
  (never touches canvas_13..24.html or any earlier scripts/media).
- Zero external CDN URLs, zero people/faces/voices.
- Real WebGL2 (#version 300 es) with automatic WebGL1 fallback.
- Includes 9:16 (1080x1920) / 16:9 (1920x1080) toggle, live Speed/Intensity/Scale/Hue sliders,
  color palette presets, H-key hide-panel clean recording mode, PNG snapshot, and
  one-click canvas.captureStream(60) + MediaRecorder WebM export.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
OUT_DIR = ROOT / "17_html5_webgl_motion_templates_交互式动态视觉模板"
sys.path.insert(0, str(ROOT / "scripts"))

from v9_webgl_shaders_a import COMMON_GLSL, SHADERS_A  # noqa: E402
from v9_webgl_shaders_b import SHADERS_B  # noqa: E402

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>__TITLE__ · WebGL2 实时特效工作台</title>
<style>
  :root {
    --bg: #07090e;
    --panel: rgba(12, 16, 26, 0.78);
    --border: rgba(255, 255, 255, 0.14);
    --text: #eef3fb;
    --muted: #93a2b8;
    --accent: #38bdf8;
    --accent2: #a855f7;
    --danger: #f43f5e;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%; height: 100%; overflow: hidden;
    background: var(--bg); color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    user-select: none;
  }
  .stage {
    position: fixed; inset: 0;
    display: flex; align-items: center; justify-content: center;
    background: radial-gradient(circle at center, #111624 0%, #05070b 100%);
  }
  #glCanvas {
    display: block;
    max-width: 100vw; max-height: 100vh;
    background: #000;
    box-shadow: 0 24px 80px rgba(0, 0, 0, 0.72), 0 0 0 1px rgba(255, 255, 255, 0.08);
    cursor: crosshair;
  }
  .panel {
    position: fixed; top: 18px; right: 18px; width: 326px;
    max-height: calc(100vh - 36px); overflow-y: auto;
    padding: 16px 16px 14px;
    border-radius: 16px;
    background: var(--panel);
    backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    border: 1px solid var(--border);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.55);
    transition: opacity 0.22s ease, transform 0.22s ease;
    z-index: 10;
  }
  .panel.hidden { opacity: 0; pointer-events: none; transform: translateX(24px); }
  .head { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 12px; }
  .title { font-size: 16px; font-weight: 700; letter-spacing: 0.3px; }
  .sub { font-size: 11px; color: var(--muted); margin-top: 3px; line-height: 1.4; }
  .badge {
    font-size: 10px; font-weight: 600; padding: 3px 8px; border-radius: 999px;
    background: rgba(56, 189, 248, 0.16); color: #7dd3fc; border: 1px solid rgba(56, 189, 248, 0.35);
    white-space: nowrap;
  }
  .section { margin-top: 12px; padding-top: 11px; border-top: 1px solid rgba(255, 255, 255, 0.08); }
  .label-row { display: flex; justify-content: space-between; align-items: center; font-size: 12px; margin-bottom: 5px; }
  .val { color: #7dd3fc; font-variant-numeric: tabular-nums; font-size: 11px; }
  .seg { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .btn {
    border: 1px solid var(--border); background: rgba(255, 255, 255, 0.06);
    color: var(--text); border-radius: 10px; padding: 8px 10px;
    font-size: 12px; font-weight: 600; cursor: pointer;
    transition: background 0.16s, border-color 0.16s, transform 0.1s;
  }
  .btn:hover { background: rgba(255, 255, 255, 0.12); border-color: rgba(255, 255, 255, 0.28); }
  .btn:active { transform: scale(0.98); }
  .btn.active { background: rgba(56, 189, 248, 0.22); border-color: var(--accent); color: #e0f2fe; }
  .presets { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 6px; }
  .preset-btn {
    display: flex; align-items: center; gap: 6px; text-align: left;
    padding: 7px 8px; font-size: 11px; border-radius: 9px;
  }
  .swatch { width: 12px; height: 12px; border-radius: 50%; flex-shrink: 0; border: 1px solid rgba(255,255,255,0.4); }
  .slider-wrap { margin-bottom: 9px; }
  input[type="range"] {
    width: 100%; height: 5px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.14); outline: none; -webkit-appearance: none;
  }
  input[type="range"]::-webkit-slider-thumb {
    -webkit-appearance: none; width: 14px; height: 14px; border-radius: 50%;
    background: #38bdf8; border: 2px solid #fff; cursor: pointer;
    box-shadow: 0 0 10px rgba(56, 189, 248, 0.7);
  }
  .actions { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 8px; }
  .btn-rec {
    grid-column: 1 / -1;
    background: linear-gradient(135deg, #0284c7 0%, #7c3aed 100%);
    border-color: rgba(255, 255, 255, 0.25); padding: 10px 12px; font-size: 13px;
  }
  .btn-rec.recording {
    background: linear-gradient(135deg, #e11d48 0%, #f97316 100%);
    animation: pulseRec 1.1s infinite ease-in-out;
  }
  @keyframes pulseRec { 0%,100% { box-shadow: 0 0 0 0 rgba(244,63,94,0.55); } 50% { box-shadow: 0 0 0 8px rgba(244,63,94,0); } }
  .foot {
    display: flex; justify-content: space-between; align-items: center;
    margin-top: 10px; font-size: 10px; color: var(--muted);
  }
  .restore-pill {
    position: fixed; bottom: 16px; right: 16px; z-index: 9;
    padding: 7px 12px; border-radius: 999px; font-size: 11px; font-weight: 600;
    background: rgba(12, 16, 26, 0.65); color: rgba(255, 255, 255, 0.78);
    border: 1px solid rgba(255, 255, 255, 0.16); backdrop-filter: blur(10px);
    cursor: pointer; opacity: 0; pointer-events: none; transition: opacity 0.2s;
  }
  .restore-pill.show { opacity: 0.72; pointer-events: auto; }
  .restore-pill:hover { opacity: 1; }
  .err-box {
    display: none; position: fixed; inset: 24px; margin: auto; max-width: 560px; max-height: 220px;
    padding: 18px; border-radius: 14px; background: rgba(28, 10, 16, 0.94);
    border: 1px solid #f43f5e; color: #fecdd3; font-size: 13px; z-index: 20; overflow: auto;
  }
</style>
</head>
<body>
<div class="stage">
  <canvas id="glCanvas" width="1920" height="1080"></canvas>
</div>
<div id="errBox" class="err-box"></div>

<aside id="panel" class="panel">
  <div class="head">
    <div>
      <div class="title">__TITLE__</div>
      <div class="sub">__SUBTITLE__</div>
    </div>
    <span id="apiBadge" class="badge">WebGL2</span>
  </div>

  <div class="section">
    <div class="label-row"><span>画幅比例</span><span id="resLabel" class="val">1920 × 1080</span></div>
    <div class="seg">
      <button id="btn916" class="btn" type="button">9:16 竖屏 (1080x1920)</button>
      <button id="btn169" class="btn" type="button">16:9 横屏 (1920x1080)</button>
    </div>
  </div>

  <div class="section">
    <div class="label-row"><span>主题配色预设</span><span class="val">点击切换</span></div>
    <div id="presetList" class="presets"></div>
  </div>

  <div class="section">
    <div class="slider-wrap">
      <div class="label-row"><span>流动速度 (Speed)</span><span id="vSpeed" class="val">1.00x</span></div>
      <input id="slSpeed" type="range" min="0.00" max="3.00" step="0.05" value="1.00">
    </div>
    <div class="slider-wrap">
      <div class="label-row"><span>视觉强度 (Intensity)</span><span id="vIntensity" class="val">1.15</span></div>
      <input id="slIntensity" type="range" min="0.25" max="2.20" step="0.05" value="1.15">
    </div>
    <div class="slider-wrap">
      <div class="label-row"><span>缩放密度 (Scale)</span><span id="vScale" class="val">1.00</span></div>
      <input id="slScale" type="range" min="0.45" max="2.40" step="0.05" value="1.00">
    </div>
    <div class="slider-wrap">
      <div class="label-row"><span>色相偏移 (Hue)</span><span id="vHue" class="val">0°</span></div>
      <input id="slHue" type="range" min="-180" max="180" step="1" value="0">
    </div>
  </div>

  <div class="section">
    <div class="actions">
      <button id="btnRec" class="btn btn-rec" type="button">录制导出 WebM 视频</button>
      <button id="btnHide" class="btn" type="button">隐藏面板 (H键纯净录制)</button>
      <button id="btnSnap" class="btn" type="button">保存当前帧 PNG</button>
      <button id="btnPause" class="btn" type="button">暂停 / 继续 (Space)</button>
      <button id="btnReset" class="btn" type="button">重置默认 (R)</button>
    </div>
  </div>

  <div class="foot">
    <span id="fpsLabel">FPS: 60</span>
    <span>快捷键: H隐藏 · Space暂停 · R重置</span>
  </div>
</aside>

<button id="restorePill" class="restore-pill" type="button">按 H 键或点击显示控制面板</button>

<script>
(function () {
  "use strict";

  const CONFIG = __CONFIG_JSON__;
  const COMMON_GLSL = __COMMON_GLSL_JSON__;
  const EFFECT_GLSL = __EFFECT_GLSL_JSON__;

  const canvas = document.getElementById("glCanvas");
  const panel = document.getElementById("panel");
  const restorePill = document.getElementById("restorePill");
  const errBox = document.getElementById("errBox");
  const apiBadge = document.getElementById("apiBadge");
  const resLabel = document.getElementById("resLabel");
  const fpsLabel = document.getElementById("fpsLabel");

  const btn916 = document.getElementById("btn916");
  const btn169 = document.getElementById("btn169");
  const btnRec = document.getElementById("btnRec");
  const btnHide = document.getElementById("btnHide");
  const btnSnap = document.getElementById("btnSnap");
  const btnPause = document.getElementById("btnPause");
  const btnReset = document.getElementById("btnReset");
  const presetList = document.getElementById("presetList");

  const slSpeed = document.getElementById("slSpeed");
  const slIntensity = document.getElementById("slIntensity");
  const slScale = document.getElementById("slScale");
  const slHue = document.getElementById("slHue");
  const vSpeed = document.getElementById("vSpeed");
  const vIntensity = document.getElementById("vIntensity");
  const vScale = document.getElementById("vScale");
  const vHue = document.getElementById("vHue");

  const state = {
    aspect: CONFIG.default_aspect,
    speed: CONFIG.defaults.speed,
    intensity: CONFIG.defaults.intensity,
    scale: CONFIG.defaults.scale,
    hue: CONFIG.defaults.hue,
    presetIdx: 0,
    paused: false,
    simTime: 1.6,
    mouseX: 0.5,
    mouseY: 0.5,
    targetMouseX: 0.5,
    targetMouseY: 0.5
  };

  function showErr(msg) {
    errBox.style.display = "block";
    errBox.textContent = "WebGL 初始化失败: " + msg;
    window.__webglStatus = { ok: false, api: "none", error: String(msg), frames: 0 };
  }

  const ctxOpts = { preserveDrawingBuffer: true, antialias: false, alpha: false, powerPreference: "high-performance" };
  let gl = canvas.getContext("webgl2", ctxOpts);
  let isWebGL2 = Boolean(gl);
  if (!gl) {
    gl = canvas.getContext("webgl", ctxOpts) || canvas.getContext("experimental-webgl", ctxOpts);
  }
  if (!gl) {
    showErr("当前浏览器未启用 WebGL2 / WebGL1。");
    return;
  }
  apiBadge.textContent = isWebGL2 ? "WebGL2 · 60fps" : "WebGL1 · Fallback";

  const vertSrc = isWebGL2
    ? "#version 300 es\nprecision highp float;\nin vec2 a_pos;\nout vec2 vUv;\nvoid main(){vUv=a_pos*0.5+0.5;gl_Position=vec4(a_pos,0.0,1.0);}\n"
    : "precision highp float;\nattribute vec2 a_pos;\nvarying vec2 vUv;\nvoid main(){vUv=a_pos*0.5+0.5;gl_Position=vec4(a_pos,0.0,1.0);}\n";

  const fragHeader = isWebGL2
    ? "#version 300 es\nprecision highp float;\nin vec2 vUv;\nout vec4 outColor;\n"
    : "precision highp float;\nvarying vec2 vUv;\n";

  const fragUniforms = [
    "uniform vec2 u_res;",
    "uniform float u_time;",
    "uniform float u_intensity;",
    "uniform float u_scale;",
    "uniform float u_hue;",
    "uniform vec3 u_colA;",
    "uniform vec3 u_colB;",
    "uniform vec3 u_colC;",
    "uniform vec2 u_mouse;"
  ].join("\n") + "\n";

  const fragFooter = isWebGL2
    ? "\nvoid main(){vec3 c=renderEffect(vUv,u_res,u_time);if(abs(u_hue)>0.01){c=hueShift(c,u_hue);}c=clamp(c,0.0,1.0);outColor=vec4(c,1.0);}\n"
    : "\nvoid main(){vec3 c=renderEffect(vUv,u_res,u_time);if(abs(u_hue)>0.01){c=hueShift(c,u_hue);}c=clamp(c,0.0,1.0);gl_FragColor=vec4(c,1.0);}\n";

  const fragSrc = fragHeader + fragUniforms + COMMON_GLSL + "\n" + EFFECT_GLSL + fragFooter;

  function compileShader(type, src) {
    const sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
      const log = gl.getShaderInfoLog(sh) || "Unknown shader error";
      gl.deleteShader(sh);
      throw new Error(log);
    }
    return sh;
  }

  let program;
  try {
    const vs = compileShader(gl.VERTEX_SHADER, vertSrc);
    const fs = compileShader(gl.FRAGMENT_SHADER, fragSrc);
    program = gl.createProgram();
    gl.attachShader(program, vs);
    gl.attachShader(program, fs);
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      throw new Error(gl.getProgramInfoLog(program) || "Program link failed");
    }
  } catch (e) {
    showErr(e.message || e);
    return;
  }

  const quad = new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]);
  const vbo = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
  gl.bufferData(gl.ARRAY_BUFFER, quad, gl.STATIC_DRAW);

  const aPos = gl.getAttribLocation(program, "a_pos");
  gl.enableVertexAttribArray(aPos);
  gl.vertexAttribPointer(aPos, 2, gl.FLOAT, false, 0, 0);
  gl.useProgram(program);

  const loc = {
    res: gl.getUniformLocation(program, "u_res"),
    time: gl.getUniformLocation(program, "u_time"),
    intensity: gl.getUniformLocation(program, "u_intensity"),
    scale: gl.getUniformLocation(program, "u_scale"),
    hue: gl.getUniformLocation(program, "u_hue"),
    colA: gl.getUniformLocation(program, "u_colA"),
    colB: gl.getUniformLocation(program, "u_colB"),
    colC: gl.getUniformLocation(program, "u_colC"),
    mouse: gl.getUniformLocation(program, "u_mouse")
  };

  function fitCanvasCss() {
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const ratio = canvas.width / canvas.height;
    let cw = vw;
    let ch = vw / ratio;
    if (ch > vh) { ch = vh; cw = vh * ratio; }
    canvas.style.width = Math.round(cw) + "px";
    canvas.style.height = Math.round(ch) + "px";
  }

  function setAspect(mode) {
    state.aspect = mode;
    if (mode === "9:16") {
      canvas.width = 1080;
      canvas.height = 1920;
      resLabel.textContent = "1080 × 1920";
    } else {
      canvas.width = 1920;
      canvas.height = 1080;
      resLabel.textContent = "1920 × 1080";
    }
    btn916.classList.toggle("active", mode === "9:16");
    btn169.classList.toggle("active", mode === "16:9");
    gl.viewport(0, 0, canvas.width, canvas.height);
    fitCanvasCss();
  }

  function syncSliders() {
    slSpeed.value = state.speed.toFixed(2);
    slIntensity.value = state.intensity.toFixed(2);
    slScale.value = state.scale.toFixed(2);
    slHue.value = String(Math.round(state.hue));
    vSpeed.textContent = state.speed.toFixed(2) + "x";
    vIntensity.textContent = state.intensity.toFixed(2);
    vScale.textContent = state.scale.toFixed(2);
    vHue.textContent = Math.round(state.hue) + "°";
  }

  function renderPresets() {
    presetList.innerHTML = "";
    CONFIG.presets.forEach(function (pr, idx) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "btn preset-btn" + (idx === state.presetIdx ? " active" : "");
      const sw = document.createElement("span");
      sw.className = "swatch";
      const r = Math.round(pr.a[0] * 255);
      const g = Math.round(pr.a[1] * 255);
      const bl = Math.round(pr.a[2] * 255);
      sw.style.background = "rgb(" + r + "," + g + "," + bl + ")";
      const sp = document.createElement("span");
      sp.textContent = pr.name;
      b.appendChild(sw);
      b.appendChild(sp);
      b.addEventListener("click", function () {
        state.presetIdx = idx;
        renderPresets();
      });
      presetList.appendChild(b);
    });
  }

  function togglePanel() {
    const hidden = panel.classList.toggle("hidden");
    restorePill.classList.toggle("show", hidden);
  }

  // MediaRecorder WebM 60fps exporter
  let recorder = null;
  let recChunks = [];
  let recStart = 0;
  let recTimer = null;

  function pickMime() {
    const cands = ["video/webm;codecs=vp9", "video/webm;codecs=vp8", "video/webm"];
    for (let i = 0; i < cands.length; i++) {
      if (typeof MediaRecorder !== "undefined" && MediaRecorder.isTypeSupported(cands[i])) {
        return cands[i];
      }
    }
    return "";
  }

  function toggleRecord() {
    if (recorder && recorder.state === "recording") {
      recorder.stop();
      return;
    }
    if (typeof canvas.captureStream !== "function" || typeof MediaRecorder === "undefined") {
      alert("当前浏览器不支持 canvas.captureStream / MediaRecorder，请使用 Chrome 或 Edge 打开。");
      return;
    }
    recChunks = [];
    const stream = canvas.captureStream(60);
    const mime = pickMime();
    const opts = mime ? { mimeType: mime, videoBitsPerSecond: 14000000 } : { videoBitsPerSecond: 14000000 };
    recorder = new MediaRecorder(stream, opts);
    recorder.ondataavailable = function (ev) {
      if (ev.data && ev.data.size > 0) recChunks.push(ev.data);
    };
    recorder.onstop = function () {
      clearInterval(recTimer);
      btnRec.classList.remove("recording");
      btnRec.textContent = "录制导出 WebM 视频";
      const blob = new Blob(recChunks, { type: mime || "video/webm" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = CONFIG.id + "_" + state.aspect.replace(":", "x") + "_60fps.webm";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
    };
    recorder.start(250);
    recStart = performance.now();
    btnRec.classList.add("recording");
    btnRec.textContent = "录制中 00:00 · 点击停止并导出 WebM";
    recTimer = setInterval(function () {
      const sec = Math.floor((performance.now() - recStart) / 1000);
      const mm = String(Math.floor(sec / 60)).padStart(2, "0");
      const ss = String(sec % 60).padStart(2, "0");
      btnRec.textContent = "录制中 " + mm + ":" + ss + " · 点击停止并导出 WebM";
    }, 250);
  }

  btn916.addEventListener("click", function () { setAspect("9:16"); });
  btn169.addEventListener("click", function () { setAspect("16:9"); });
  btnHide.addEventListener("click", togglePanel);
  restorePill.addEventListener("click", togglePanel);
  btnRec.addEventListener("click", toggleRecord);
  btnPause.addEventListener("click", function () { state.paused = !state.paused; });
  btnReset.addEventListener("click", function () {
    state.speed = CONFIG.defaults.speed;
    state.intensity = CONFIG.defaults.intensity;
    state.scale = CONFIG.defaults.scale;
    state.hue = CONFIG.defaults.hue;
    state.presetIdx = 0;
    state.paused = false;
    state.targetMouseX = 0.5;
    state.targetMouseY = 0.5;
    syncSliders();
    renderPresets();
  });
  btnSnap.addEventListener("click", function () {
    const a = document.createElement("a");
    a.href = canvas.toDataURL("image/png");
    a.download = CONFIG.id + "_" + state.aspect.replace(":", "x") + ".png";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  });

  slSpeed.addEventListener("input", function () { state.speed = parseFloat(slSpeed.value); syncSliders(); });
  slIntensity.addEventListener("input", function () { state.intensity = parseFloat(slIntensity.value); syncSliders(); });
  slScale.addEventListener("input", function () { state.scale = parseFloat(slScale.value); syncSliders(); });
  slHue.addEventListener("input", function () { state.hue = parseFloat(slHue.value); syncSliders(); });

  canvas.addEventListener("pointermove", function (e) {
    if (e.buttons === 1) {
      const r = canvas.getBoundingClientRect();
      state.targetMouseX = Math.max(0, Math.min(1, (e.clientX - r.left) / Math.max(1, r.width)));
      state.targetMouseY = Math.max(0, Math.min(1, 1 - (e.clientY - r.top) / Math.max(1, r.height)));
    }
  });
  window.addEventListener("resize", fitCanvasCss);
  window.addEventListener("keydown", function (e) {
    if (e.key === "h" || e.key === "H") { togglePanel(); }
    else if (e.code === "Space") { e.preventDefault(); state.paused = !state.paused; }
    else if (e.key === "r" || e.key === "R") { btnReset.click(); }
  });

  setAspect(CONFIG.default_aspect);
  syncSliders();
  renderPresets();

  let lastTs = performance.now();
  let fpsCount = 0;
  let fpsStart = lastTs;
  let frameCount = 0;
  window.__webglStatus = { ok: true, api: isWebGL2 ? "webgl2" : "webgl1", error: null, frames: 0 };

  function frame(now) {
    const dt = Math.min(0.05, Math.max(0.0, (now - lastTs) / 1000));
    lastTs = now;
    if (!state.paused) state.simTime += dt * state.speed;
    state.mouseX += (state.targetMouseX - state.mouseX) * 0.08;
    state.mouseY += (state.targetMouseY - state.mouseY) * 0.08;

    const pr = CONFIG.presets[state.presetIdx];
    gl.uniform2f(loc.res, canvas.width, canvas.height);
    gl.uniform1f(loc.time, state.simTime);
    gl.uniform1f(loc.intensity, state.intensity);
    gl.uniform1f(loc.scale, state.scale);
    gl.uniform1f(loc.hue, state.hue);
    gl.uniform3f(loc.colA, pr.a[0], pr.a[1], pr.a[2]);
    gl.uniform3f(loc.colB, pr.b[0], pr.b[1], pr.b[2]);
    gl.uniform3f(loc.colC, pr.c[0], pr.c[1], pr.c[2]);
    gl.uniform2f(loc.mouse, state.mouseX, state.mouseY);

    gl.drawArrays(gl.TRIANGLES, 0, 6);
    frameCount++;
    window.__webglStatus.frames = frameCount;

    fpsCount++;
    if (now - fpsStart >= 500) {
      const fps = Math.round((fpsCount * 1000) / (now - fpsStart));
      fpsLabel.textContent = "FPS: " + fps;
      fpsCount = 0;
      fpsStart = now;
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
</script>
</body>
</html>
"""


def build_all() -> list[Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    specs = SHADERS_A + SHADERS_B
    written: list[Path] = []
    for sp in specs:
        cfg = {
            "id": sp["id"],
            "default_aspect": sp["default_aspect"],
            "defaults": sp["defaults"],
            "presets": sp["presets"],
        }
        html = (
            HTML_TEMPLATE
            .replace("__TITLE__", sp["title"])
            .replace("__SUBTITLE__", sp["subtitle"])
            .replace("__CONFIG_JSON__", json.dumps(cfg, ensure_ascii=False))
            .replace("__COMMON_GLSL_JSON__", json.dumps(COMMON_GLSL, ensure_ascii=False))
            .replace("__EFFECT_GLSL_JSON__", json.dumps(sp["glsl"], ensure_ascii=False))
        )
        out_path = OUT_DIR / sp["filename"]
        out_path.write_text(html, encoding="utf-8")
        written.append(out_path)
        print(f"[OK] {out_path.name} ({out_path.stat().st_size / 1024:.1f} KB)")
    print(f"[OK] Generated {len(written)} standalone WebGL2/GLSL studio templates in {OUT_DIR.name}/")
    return written


if __name__ == "__main__":
    build_all()
