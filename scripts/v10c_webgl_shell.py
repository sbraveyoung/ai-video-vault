#!/usr/bin/env python3
"""Shared WebGL2/GLSL shell for Real-Time Transition & Luma-Matte Studios (webgl_25..36)."""

from __future__ import annotations

import json
from pathlib import Path

from v10c_webgl_common import COMMON_TRANSITION_GLSL

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
OUT_DIR = ROOT / "17_html5_webgl_motion_templates_交互式动态视觉模板"

WEBGL_TRANSITION_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>__TITLE__ · WebGL2 转场与 Luma Matte 工作台</title>
<style>
  :root {
    --bg: #07090e;
    --panel: rgba(12, 16, 26, 0.80);
    --border: rgba(255, 255, 255, 0.14);
    --text: #eef3fb;
    --muted: #93a2b8;
    --accent: #38bdf8;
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
    display: block; max-width: 100vw; max-height: 100vh; background: #000;
    box-shadow: 0 24px 80px rgba(0, 0, 0, 0.72), 0 0 0 1px rgba(255, 255, 255, 0.08);
    cursor: crosshair;
  }
  .panel {
    position: fixed; top: 18px; right: 18px; width: 338px;
    max-height: calc(100vh - 36px); overflow-y: auto;
    padding: 15px 16px 13px; border-radius: 16px;
    background: var(--panel);
    backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    border: 1px solid var(--border);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.55);
    transition: opacity 0.22s ease, transform 0.22s ease;
    z-index: 10;
  }
  .panel.hidden { opacity: 0; pointer-events: none; transform: translateX(24px); }
  .panel::-webkit-scrollbar { width: 5px; }
  .panel::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.18); border-radius: 99px; }
  .head { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; margin-bottom: 10px; }
  .title { font-size: 15px; font-weight: 700; letter-spacing: 0.3px; }
  .sub { font-size: 11px; color: var(--muted); margin-top: 3px; line-height: 1.4; }
  .badge {
    font-size: 10px; font-weight: 600; padding: 3px 8px; border-radius: 999px;
    background: rgba(56, 189, 248, 0.16); color: #7dd3fc; border: 1px solid rgba(56, 189, 248, 0.35);
    white-space: nowrap;
  }
  .section { margin-top: 10px; padding-top: 9px; border-top: 1px solid rgba(255, 255, 255, 0.08); }
  .label-row { display: flex; justify-content: space-between; align-items: center; font-size: 12px; margin-bottom: 5px; }
  .val { color: #7dd3fc; font-variant-numeric: tabular-nums; font-size: 11px; }
  .seg { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .btn {
    border: 1px solid var(--border); background: rgba(255, 255, 255, 0.06);
    color: var(--text); border-radius: 10px; padding: 7px 9px;
    font-size: 11.5px; font-weight: 600; cursor: pointer;
    transition: background 0.16s, border-color 0.16s, transform 0.1s;
  }
  .btn:hover { background: rgba(255, 255, 255, 0.12); border-color: rgba(255, 255, 255, 0.28); }
  .btn:active { transform: scale(0.98); }
  .btn.active { background: rgba(56, 189, 248, 0.22); border-color: var(--accent); color: #e0f2fe; }
  .btn.luma-on { background: rgba(248, 250, 252, 0.24); border-color: #ffffff; color: #ffffff; }
  .presets { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 5px; }
  .preset-btn { display: flex; align-items: center; gap: 6px; text-align: left; padding: 7px 8px; font-size: 11px; border-radius: 9px; }
  .swatch { width: 12px; height: 12px; border-radius: 50%; flex-shrink: 0; border: 1px solid rgba(255,255,255,0.45); }
  .slider-wrap { margin-bottom: 8px; }
  input[type="range"] {
    width: 100%; height: 5px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.14); outline: none; -webkit-appearance: none;
  }
  input[type="range"]::-webkit-slider-thumb {
    -webkit-appearance: none; width: 14px; height: 14px; border-radius: 50%;
    background: #38bdf8; border: 2px solid #fff; cursor: pointer;
    box-shadow: 0 0 10px rgba(56, 189, 248, 0.7);
  }
  .actions { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 6px; }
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
  .foot { display: flex; justify-content: space-between; align-items: center; margin-top: 9px; font-size: 10px; color: var(--muted); }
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
    <div class="label-row"><span>输出模式 (Luma Matte 黑白遮罩)</span><span id="outModeVal" class="val">彩色转场</span></div>
    <div class="seg">
      <button id="btnColorMode" class="btn active" type="button">彩色双景预览 A→B</button>
      <button id="btnLumaMode" class="btn" type="button">黑白 Luma Matte</button>
    </div>
  </div>

  <div class="section">
    <div class="label-row"><span>画幅比例</span><span id="resLabel" class="val">1920 × 1080</span></div>
    <div class="seg">
      <button id="btn916" class="btn" type="button">9:16 竖屏 (1080x1920)</button>
      <button id="btn169" class="btn" type="button">16:9 横屏 (1920x1080)</button>
    </div>
  </div>

  <div class="section">
    <div class="slider-wrap">
      <div class="label-row"><span>转场进度 (Progress)</span><span id="vProg" class="val">0%</span></div>
      <input id="slProg" type="range" min="0.000" max="1.000" step="0.002" value="0.000">
    </div>
    <div class="seg" style="margin-bottom:8px;">
      <button id="btnLoop" class="btn active" type="button">自动循环: 开启</button>
      <button id="btnTrigger" class="btn" type="button">单次触发 0→100% (E)</button>
    </div>
    <div class="seg">
      <button id="btnReverse" class="btn" type="button">切换方向 A ↔ B</button>
      <button id="btnImgAB" class="btn" type="button">替换自定义预览图</button>
    </div>
    <input id="fileA" type="file" accept="image/*" style="display:none">
    <input id="fileB" type="file" accept="image/*" style="display:none">
  </div>

  <div class="section">
    <div class="label-row"><span>转场光效配色预设</span><span class="val">点击切换</span></div>
    <div id="presetList" class="presets"></div>
  </div>

  <div class="section">
    <div class="slider-wrap">
      <div class="label-row"><span>转场速度 (Speed)</span><span id="vSpeed" class="val">1.00x</span></div>
      <input id="slSpeed" type="range" min="0.25" max="2.50" step="0.05" value="1.00">
    </div>
    <div class="slider-wrap">
      <div class="label-row"><span>边缘柔和度 (Softness)</span><span id="vSoft" class="val">0.12</span></div>
      <input id="slSoft" type="range" min="0.02" max="0.45" step="0.01" value="0.12">
    </div>
    <div class="slider-wrap">
      <div class="label-row"><span>光效与扭曲强度 (Intensity)</span><span id="vInt" class="val">1.10</span></div>
      <input id="slInt" type="range" min="0.25" max="2.20" step="0.05" value="1.10">
    </div>
    <div class="slider-wrap">
      <div class="label-row"><span>纹理缩放密度 (Scale)</span><span id="vScale" class="val">1.00</span></div>
      <input id="slScale" type="range" min="0.45" max="2.40" step="0.05" value="1.00">
    </div>
  </div>

  <div class="section">
    <div class="actions">
      <button id="btnRec" class="btn btn-rec" type="button">录制导出 WebM 视频</button>
      <button id="btnAutoRec" class="btn" type="button" style="grid-column:1/-1;">一键录制单次完整转场 (0→100%)</button>
      <button id="btnHide" class="btn" type="button">隐藏面板 (H)</button>
      <button id="btnSnap" class="btn" type="button">保存当前帧 PNG</button>
      <button id="btnPause" class="btn" type="button">暂停/继续 (Space)</button>
      <button id="btnReset" class="btn" type="button">重置默认 (R)</button>
    </div>
  </div>

  <div class="foot">
    <span id="fpsLabel">FPS: 60</span>
    <span>快捷键: H隐藏 · Space暂停 · E触发 · L遮罩</span>
  </div>
</aside>

<button id="restorePill" class="restore-pill" type="button">按 H 键或点击显示控制面板</button>

<script>
(function () {
  "use strict";

  const CONFIG = __CONFIG_JSON__;
  const COMMON_GLSL = __COMMON_GLSL_JSON__;
  const TRANSITION_GLSL = __TRANSITION_GLSL_JSON__;

  const canvas = document.getElementById("glCanvas");
  const panel = document.getElementById("panel");
  const restorePill = document.getElementById("restorePill");
  const errBox = document.getElementById("errBox");
  const apiBadge = document.getElementById("apiBadge");
  const resLabel = document.getElementById("resLabel");
  const fpsLabel = document.getElementById("fpsLabel");
  const outModeVal = document.getElementById("outModeVal");

  const btnColorMode = document.getElementById("btnColorMode");
  const btnLumaMode = document.getElementById("btnLumaMode");
  const btn916 = document.getElementById("btn916");
  const btn169 = document.getElementById("btn169");
  const btnLoop = document.getElementById("btnLoop");
  const btnTrigger = document.getElementById("btnTrigger");
  const btnReverse = document.getElementById("btnReverse");
  const btnImgAB = document.getElementById("btnImgAB");
  const fileA = document.getElementById("fileA");
  const fileB = document.getElementById("fileB");
  const btnRec = document.getElementById("btnRec");
  const btnAutoRec = document.getElementById("btnAutoRec");
  const btnHide = document.getElementById("btnHide");
  const btnSnap = document.getElementById("btnSnap");
  const btnPause = document.getElementById("btnPause");
  const btnReset = document.getElementById("btnReset");
  const presetList = document.getElementById("presetList");

  const slProg = document.getElementById("slProg");
  const slSpeed = document.getElementById("slSpeed");
  const slSoft = document.getElementById("slSoft");
  const slInt = document.getElementById("slInt");
  const slScale = document.getElementById("slScale");
  const vProg = document.getElementById("vProg");
  const vSpeed = document.getElementById("vSpeed");
  const vSoft = document.getElementById("vSoft");
  const vInt = document.getElementById("vInt");
  const vScale = document.getElementById("vScale");

  const state = {
    aspect: CONFIG.default_aspect || "16:9",
    lumaMode: false,
    autoLoop: true,
    oneShot: false,
    autoStopRec: false,
    reverse: false,
    paused: false,
    progress: 0.42,
    loopPhase: 0.72,
    speed: CONFIG.defaults.speed,
    softness: CONFIG.defaults.softness,
    intensity: CONFIG.defaults.intensity,
    scale: CONFIG.defaults.scale,
    presetIdx: 0,
    simTime: 1.2,
    mouseX: 0.5,
    mouseY: 0.5,
    hasTexA: 0,
    hasTexB: 0,
    imgPickStage: 0
  };

  function showErr(msg) {
    errBox.style.display = "block";
    errBox.textContent = "WebGL 初始化失败: " + msg;
    window.__studioStatus = { ok: false, api: "none", id: CONFIG.id, error: String(msg), frames: 0 };
  }

  const ctxOpts = { preserveDrawingBuffer: true, antialias: false, alpha: false, powerPreference: "high-performance" };
  let gl = canvas.getContext("webgl2", ctxOpts);
  const isWebGL2 = Boolean(gl);
  if (!gl) gl = canvas.getContext("webgl", ctxOpts) || canvas.getContext("experimental-webgl", ctxOpts);
  if (!gl) { showErr("当前浏览器未启用 WebGL2 / WebGL1。"); return; }
  apiBadge.textContent = isWebGL2 ? "WebGL2 · 60fps" : "WebGL1 · Fallback";

  const vertSrc = isWebGL2
    ? "#version 300 es\nprecision highp float;\nin vec2 a_pos;\nout vec2 vUv;\nvoid main(){vUv=a_pos*0.5+0.5;gl_Position=vec4(a_pos,0.0,1.0);}\n"
    : "precision highp float;\nattribute vec2 a_pos;\nvarying vec2 vUv;\nvoid main(){vUv=a_pos*0.5+0.5;gl_Position=vec4(a_pos,0.0,1.0);}\n";

  const fragHeader = isWebGL2
    ? "#version 300 es\nprecision highp float;\n#define TEX2D(s,u) texture(s,u)\nin vec2 vUv;\nout vec4 outColor;\n"
    : "precision highp float;\n#define TEX2D(s,u) texture2D(s,u)\nvarying vec2 vUv;\n";

  const fragUniforms = [
    "uniform vec2 u_res;",
    "uniform float u_time;",
    "uniform float u_progress;",
    "uniform float u_softness;",
    "uniform float u_intensity;",
    "uniform float u_scale;",
    "uniform float u_lumaMode;",
    "uniform float u_reverse;",
    "uniform vec3 u_colA;",
    "uniform vec3 u_colB;",
    "uniform vec3 u_colC;",
    "uniform vec2 u_mouse;",
    "uniform sampler2D u_texA;",
    "uniform sampler2D u_texB;",
    "uniform float u_hasTexA;",
    "uniform float u_hasTexB;"
  ].join("\n") + "\n";

  const outAssign = isWebGL2 ? "outColor = vec4(finalCol, 1.0);" : "gl_FragColor = vec4(finalCol, 1.0);";
  const fragFooter = "\nvoid main(){\n"
    + "  vec4 r = renderTransition(vUv, u_res, u_progress, u_time);\n"
    + "  float luma = clampLumaEndpoints(r.a, u_progress);\n"
    + "  vec3 finalCol = (u_lumaMode > 0.5) ? vec3(luma) : clamp(r.rgb, 0.0, 1.0);\n"
    + "  " + outAssign + "\n"
    + "}\n";

  const fragSrc = fragHeader + fragUniforms + COMMON_GLSL + "\n" + TRANSITION_GLSL + fragFooter;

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
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program) || "Link failed");
  } catch (e) { showErr(e.message || e); return; }

  const quad = new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]);
  const vbo = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
  gl.bufferData(gl.ARRAY_BUFFER, quad, gl.STATIC_DRAW);
  const aPos = gl.getAttribLocation(program, "a_pos");
  gl.enableVertexAttribArray(aPos);
  gl.vertexAttribPointer(aPos, 2, gl.FLOAT, false, 0, 0);
  gl.useProgram(program);

  function makeDummyTex(unit) {
    const tex = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255]));
    return tex;
  }
  const texA = makeDummyTex(0);
  const texB = makeDummyTex(1);

  const loc = {
    res: gl.getUniformLocation(program, "u_res"),
    time: gl.getUniformLocation(program, "u_time"),
    progress: gl.getUniformLocation(program, "u_progress"),
    softness: gl.getUniformLocation(program, "u_softness"),
    intensity: gl.getUniformLocation(program, "u_intensity"),
    scale: gl.getUniformLocation(program, "u_scale"),
    lumaMode: gl.getUniformLocation(program, "u_lumaMode"),
    reverse: gl.getUniformLocation(program, "u_reverse"),
    colA: gl.getUniformLocation(program, "u_colA"),
    colB: gl.getUniformLocation(program, "u_colB"),
    colC: gl.getUniformLocation(program, "u_colC"),
    mouse: gl.getUniformLocation(program, "u_mouse"),
    texA: gl.getUniformLocation(program, "u_texA"),
    texB: gl.getUniformLocation(program, "u_texB"),
    hasTexA: gl.getUniformLocation(program, "u_hasTexA"),
    hasTexB: gl.getUniformLocation(program, "u_hasTexB")
  };
  gl.uniform1i(loc.texA, 0);
  gl.uniform1i(loc.texB, 1);

  function loadImgToTex(file, tex, unit, flagKey) {
    const img = new Image();
    const url = URL.createObjectURL(file);
    img.onload = function () {
      gl.activeTexture(gl.TEXTURE0 + unit);
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
      state[flagKey] = 1;
      URL.revokeObjectURL(url);
    };
    img.src = url;
  }

  function fitCanvasCss() {
    const vw = window.innerWidth, vh = window.innerHeight;
    const ratio = canvas.width / canvas.height;
    let cw = vw, ch = vw / ratio;
    if (ch > vh) { ch = vh; cw = vh * ratio; }
    canvas.style.width = Math.round(cw) + "px";
    canvas.style.height = Math.round(ch) + "px";
  }

  function setAspect(mode) {
    state.aspect = mode;
    canvas.width = mode === "9:16" ? 1080 : 1920;
    canvas.height = mode === "9:16" ? 1920 : 1080;
    resLabel.textContent = canvas.width + " × " + canvas.height;
    btn916.classList.toggle("active", mode === "9:16");
    btn169.classList.toggle("active", mode === "16:9");
    gl.viewport(0, 0, canvas.width, canvas.height);
    fitCanvasCss();
  }

  function setLumaMode(on) {
    state.lumaMode = on;
    btnColorMode.classList.toggle("active", !on);
    btnLumaMode.classList.toggle("luma-on", on);
    outModeVal.textContent = on ? "黑白 Luma Matte" : "彩色转场";
    if (typeof drawNow === "function") drawNow();
  }

  function syncUI() {
    slProg.value = state.progress.toFixed(3);
    vProg.textContent = Math.round(state.progress * 100) + "%";
    slSpeed.value = state.speed.toFixed(2);
    vSpeed.textContent = state.speed.toFixed(2) + "x";
    slSoft.value = state.softness.toFixed(2);
    vSoft.textContent = state.softness.toFixed(2);
    slInt.value = state.intensity.toFixed(2);
    vInt.textContent = state.intensity.toFixed(2);
    slScale.value = state.scale.toFixed(2);
    vScale.textContent = state.scale.toFixed(2);
    btnLoop.classList.toggle("active", state.autoLoop);
    btnLoop.textContent = state.autoLoop ? "自动循环: 开启" : "自动循环: 手动";
    btnReverse.classList.toggle("active", state.reverse);
  }

  function renderPresets() {
    presetList.innerHTML = "";
    CONFIG.presets.forEach(function (pr, idx) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "btn preset-btn" + (idx === state.presetIdx ? " active" : "");
      const sw = document.createElement("span");
      sw.className = "swatch";
      sw.style.background = "rgb(" + Math.round(pr.a[0]*255) + "," + Math.round(pr.a[1]*255) + "," + Math.round(pr.a[2]*255) + ")";
      const sp = document.createElement("span");
      sp.textContent = pr.name;
      b.appendChild(sw); b.appendChild(sp);
      b.addEventListener("click", function () { state.presetIdx = idx; renderPresets(); });
      presetList.appendChild(b);
    });
  }

  function togglePanel() {
    const hidden = panel.classList.toggle("hidden");
    restorePill.classList.toggle("show", hidden);
  }

  // MediaRecorder WebM 60fps exporter
  let recorder = null, recChunks = [], recStart = 0, recTimer = null;
  function pickMime() {
    const cands = ["video/webm;codecs=vp9", "video/webm;codecs=vp8", "video/webm"];
    for (let i = 0; i < cands.length; i++) {
      if (typeof MediaRecorder !== "undefined" && MediaRecorder.isTypeSupported(cands[i])) return cands[i];
    }
    return "";
  }
  function toggleRecord(autoSingle) {
    if (recorder && recorder.state === "recording") { recorder.stop(); return; }
    if (typeof canvas.captureStream !== "function" || typeof MediaRecorder === "undefined") {
      alert("当前浏览器不支持 canvas.captureStream / MediaRecorder，请使用 Chrome 或 Edge 打开。");
      return;
    }
    recChunks = [];
    const stream = canvas.captureStream(60);
    const mime = pickMime();
    const opts = mime ? { mimeType: mime, videoBitsPerSecond: 16000000 } : { videoBitsPerSecond: 16000000 };
    recorder = new MediaRecorder(stream, opts);
    recorder.ondataavailable = function (ev) { if (ev.data && ev.data.size > 0) recChunks.push(ev.data); };
    recorder.onstop = function () {
      clearInterval(recTimer);
      state.autoStopRec = false;
      btnRec.classList.remove("recording");
      btnRec.textContent = "录制导出 WebM 视频";
      const blob = new Blob(recChunks, { type: mime || "video/webm" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      const suffix = state.lumaMode ? "_LumaMatte_" : "_Color_";
      a.download = CONFIG.id + suffix + state.aspect.replace(":", "x") + "_60fps.webm";
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
    };
    if (autoSingle) {
      state.autoLoop = false;
      state.oneShot = true;
      state.autoStopRec = true;
      state.paused = false;
      state.progress = 0;
      syncUI();
    }
    recorder.start(200);
    recStart = performance.now();
    btnRec.classList.add("recording");
    btnRec.textContent = "录制中 00:00 · 点击停止并导出 WebM";
    recTimer = setInterval(function () {
      const sec = Math.floor((performance.now() - recStart) / 1000);
      btnRec.textContent = "录制中 " + String(Math.floor(sec / 60)).padStart(2, "0") + ":" + String(sec % 60).padStart(2, "0") + " · 点击停止并导出 WebM";
    }, 200);
  }

  btnColorMode.addEventListener("click", function () { setLumaMode(false); });
  btnLumaMode.addEventListener("click", function () { setLumaMode(true); });
  btn916.addEventListener("click", function () { setAspect("9:16"); });
  btn169.addEventListener("click", function () { setAspect("16:9"); });
  btnLoop.addEventListener("click", function () { state.autoLoop = !state.autoLoop; state.oneShot = false; syncUI(); });
  btnTrigger.addEventListener("click", function () { state.autoLoop = false; state.oneShot = true; state.paused = false; state.progress = 0; syncUI(); });
  btnReverse.addEventListener("click", function () { state.reverse = !state.reverse; syncUI(); });
  btnImgAB.addEventListener("click", function () {
    if (state.imgPickStage === 0) { fileA.click(); } else { fileB.click(); }
    state.imgPickStage = 1 - state.imgPickStage;
  });
  fileA.addEventListener("change", function () { if (fileA.files[0]) loadImgToTex(fileA.files[0], texA, 0, "hasTexA"); });
  fileB.addEventListener("change", function () { if (fileB.files[0]) loadImgToTex(fileB.files[0], texB, 1, "hasTexB"); });
  btnHide.addEventListener("click", togglePanel);
  restorePill.addEventListener("click", togglePanel);
  btnRec.addEventListener("click", function () { toggleRecord(false); });
  btnAutoRec.addEventListener("click", function () { toggleRecord(true); });
  btnPause.addEventListener("click", function () { state.paused = !state.paused; });
  btnReset.addEventListener("click", function () {
    state.speed = CONFIG.defaults.speed;
    state.softness = CONFIG.defaults.softness;
    state.intensity = CONFIG.defaults.intensity;
    state.scale = CONFIG.defaults.scale;
    state.presetIdx = 0; state.reverse = false; state.autoLoop = true; state.oneShot = false;
    state.paused = false; state.mouseX = 0.5; state.mouseY = 0.5;
    state.hasTexA = 0; state.hasTexB = 0;
    setLumaMode(false); syncUI(); renderPresets();
  });
  btnSnap.addEventListener("click", function () {
    const a = document.createElement("a");
    a.href = canvas.toDataURL("image/png");
    a.download = CONFIG.id + (state.lumaMode ? "_luma_" : "_color_") + state.aspect.replace(":", "x") + ".png";
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
  });

  slProg.addEventListener("input", function () {
    state.autoLoop = false; state.oneShot = false;
    state.progress = parseFloat(slProg.value);
    syncUI();
    drawNow();
  });
  slSpeed.addEventListener("input", function () { state.speed = parseFloat(slSpeed.value); syncUI(); });
  slSoft.addEventListener("input", function () { state.softness = parseFloat(slSoft.value); syncUI(); });
  slInt.addEventListener("input", function () { state.intensity = parseFloat(slInt.value); syncUI(); });
  slScale.addEventListener("input", function () { state.scale = parseFloat(slScale.value); syncUI(); });

  canvas.addEventListener("pointermove", function (e) {
    if (e.buttons === 1) {
      const r = canvas.getBoundingClientRect();
      state.mouseX = Math.max(0, Math.min(1, (e.clientX - r.left) / Math.max(1, r.width)));
      state.mouseY = Math.max(0, Math.min(1, 1 - (e.clientY - r.top) / Math.max(1, r.height)));
    }
  });
  window.addEventListener("resize", fitCanvasCss);
  window.addEventListener("keydown", function (e) {
    if (e.key === "h" || e.key === "H") { togglePanel(); }
    else if (e.code === "Space") { e.preventDefault(); state.paused = !state.paused; }
    else if (e.key === "e" || e.key === "E") { btnTrigger.click(); }
    else if (e.key === "l" || e.key === "L") { setLumaMode(!state.lumaMode); }
    else if (e.key === "r" || e.key === "R") { btnReset.click(); }
  });

  setAspect(state.aspect);
  setLumaMode(false);
  syncUI();
  renderPresets();

  let lastTs = performance.now(), fpsCount = 0, fpsStart = lastTs, frameCount = 0;
  window.__studioStatus = { ok: true, api: isWebGL2 ? "webgl2" : "webgl1", id: CONFIG.id, error: null, frames: 0 };

  function drawNow() {
    const pr = CONFIG.presets[state.presetIdx];
    gl.uniform2f(loc.res, canvas.width, canvas.height);
    gl.uniform1f(loc.time, state.simTime);
    gl.uniform1f(loc.progress, state.progress);
    gl.uniform1f(loc.softness, state.softness);
    gl.uniform1f(loc.intensity, state.intensity);
    gl.uniform1f(loc.scale, state.scale);
    gl.uniform1f(loc.lumaMode, state.lumaMode ? 1.0 : 0.0);
    gl.uniform1f(loc.reverse, state.reverse ? 1.0 : 0.0);
    gl.uniform3f(loc.colA, pr.a[0], pr.a[1], pr.a[2]);
    gl.uniform3f(loc.colB, pr.b[0], pr.b[1], pr.b[2]);
    gl.uniform3f(loc.colC, pr.c[0], pr.c[1], pr.c[2]);
    gl.uniform2f(loc.mouse, state.mouseX, state.mouseY);
    gl.uniform1f(loc.hasTexA, state.hasTexA);
    gl.uniform1f(loc.hasTexB, state.hasTexB);
    gl.drawArrays(gl.TRIANGLES, 0, 6);
  }

  function frame(now) {
    const dt = Math.min(0.05, Math.max(0.0, (now - lastTs) / 1000));
    lastTs = now;
    if (!state.paused) {
      state.simTime += dt * state.speed;
      if (state.oneShot) {
        state.progress = Math.min(1.0, state.progress + dt * state.speed * 0.65);
        slProg.value = state.progress.toFixed(3);
        vProg.textContent = Math.round(state.progress * 100) + "%";
        if (state.progress >= 1.0) {
          state.oneShot = false;
          if (state.autoStopRec && recorder && recorder.state === "recording") {
            setTimeout(function () { if (recorder && recorder.state === "recording") recorder.stop(); }, 180);
          }
        }
      } else if (state.autoLoop) {
        // Smooth hold-transition-hold loop (0.35s hold A -> 1.5s transition -> 0.45s hold B)
        state.loopPhase = (state.loopPhase + dt * state.speed * 0.58) % 2.1;
        const p = Math.max(0, Math.min(1, (state.loopPhase - 0.30) / 1.35));
        state.progress = p * p * (3.0 - 2.0 * p);
        slProg.value = state.progress.toFixed(3);
        vProg.textContent = Math.round(state.progress * 100) + "%";
      }
    }

    drawNow();
    frameCount++;
    window.__studioStatus.frames = frameCount;

    fpsCount++;
    if (now - fpsStart >= 500) {
      fpsLabel.textContent = "FPS: " + Math.round((fpsCount * 1000) / (now - fpsStart));
      fpsCount = 0; fpsStart = now;
    }
    requestAnimationFrame(frame);
  }
  frame(performance.now());
})();
</script>
</body>
</html>
"""


def write_webgl_transition(spec: dict) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cfg = {
        "id": spec["id"],
        "default_aspect": spec["default_aspect"],
        "defaults": spec["defaults"],
        "presets": spec["presets"],
    }
    html = (
        WEBGL_TRANSITION_HTML
        .replace("__TITLE__", spec["title"])
        .replace("__SUBTITLE__", spec["subtitle"])
        .replace("__CONFIG_JSON__", json.dumps(cfg, ensure_ascii=False))
        .replace("__COMMON_GLSL_JSON__", json.dumps(COMMON_TRANSITION_GLSL, ensure_ascii=False))
        .replace("__TRANSITION_GLSL_JSON__", json.dumps(spec["glsl"], ensure_ascii=False))
    )
    out_path = OUT_DIR / spec["filename"]
    out_path.write_text(html, encoding="utf-8")
    return out_path
