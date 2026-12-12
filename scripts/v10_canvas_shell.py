#!/usr/bin/env python3
"""Shared HTML/CSS/JS shell for Canvas2D Motion-Graphics Studios (canvas_13..canvas_24)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
OUT_DIR = ROOT / "17_html5_webgl_motion_templates_交互式动态视觉模板"

CANVAS_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>__TITLE__ · Canvas2D 动态视觉工作台</title>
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
    background: radial-gradient(circle at center, #121827 0%, #05070b 100%);
  }
  #stageCanvas {
    display: block;
    max-width: 100vw; max-height: 100vh;
    background: #000;
    box-shadow: 0 24px 80px rgba(0, 0, 0, 0.72), 0 0 0 1px rgba(255, 255, 255, 0.08);
  }
  #stageCanvas.checker {
    background-image:
      linear-gradient(45deg, #1b2230 25%, transparent 25%),
      linear-gradient(-45deg, #1b2230 25%, transparent 25%),
      linear-gradient(45deg, transparent 75%, #1b2230 75%),
      linear-gradient(-45deg, transparent 75%, #1b2230 75%);
    background-size: 24px 24px;
    background-position: 0 0, 0 12px, 12px -12px, -12px 0;
    background-color: #101520;
  }
  .panel {
    position: fixed; top: 18px; right: 18px; width: 336px;
    max-height: calc(100vh - 36px); overflow-y: auto;
    padding: 16px 16px 14px; border-radius: 16px;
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
  .head { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 10px; }
  .title { font-size: 15px; font-weight: 700; letter-spacing: 0.3px; }
  .sub { font-size: 11px; color: var(--muted); margin-top: 3px; line-height: 1.4; }
  .badge {
    font-size: 10px; font-weight: 600; padding: 3px 8px; border-radius: 999px;
    background: rgba(56, 189, 248, 0.16); color: #7dd3fc; border: 1px solid rgba(56, 189, 248, 0.35);
    white-space: nowrap;
  }
  .section { margin-top: 11px; padding-top: 10px; border-top: 1px solid rgba(255, 255, 255, 0.08); }
  .label-row { display: flex; justify-content: space-between; align-items: center; font-size: 12px; margin-bottom: 5px; }
  .val { color: #7dd3fc; font-variant-numeric: tabular-nums; font-size: 11px; }
  .seg { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .seg3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 5px; }
  .seg4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; }
  .btn {
    border: 1px solid var(--border); background: rgba(255, 255, 255, 0.06);
    color: var(--text); border-radius: 10px; padding: 7px 9px;
    font-size: 11.5px; font-weight: 600; cursor: pointer;
    transition: background 0.16s, border-color 0.16s, transform 0.1s;
  }
  .btn:hover { background: rgba(255, 255, 255, 0.12); border-color: rgba(255, 255, 255, 0.28); }
  .btn:active { transform: scale(0.98); }
  .btn.active { background: rgba(56, 189, 248, 0.22); border-color: var(--accent); color: #e0f2fe; }
  .presets { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 5px; }
  .preset-btn { display: flex; align-items: center; gap: 6px; text-align: left; padding: 7px 8px; font-size: 11px; border-radius: 9px; }
  .swatch { width: 12px; height: 12px; border-radius: 50%; flex-shrink: 0; border: 1px solid rgba(255,255,255,0.45); }
  .field { margin-bottom: 7px; }
  .field label { display: block; font-size: 11px; color: var(--muted); margin-bottom: 3px; }
  .txt {
    width: 100%; border-radius: 8px; border: 1px solid rgba(255,255,255,0.16);
    background: rgba(5, 8, 15, 0.72); color: var(--text);
    padding: 6px 9px; font-size: 12px; outline: none; user-select: text;
  }
  .txt:focus { border-color: var(--accent); }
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
  .audio-box { display: none; }
  .audio-box.show { display: block; }
  .audio-meta { font-size: 11px; color: #bae6fd; margin: 5px 0 7px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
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
</style>
</head>
<body>
<div class="stage">
  <canvas id="stageCanvas" width="1920" height="1080"></canvas>
</div>

<aside id="panel" class="panel">
  <div class="head">
    <div>
      <div class="title">__TITLE__</div>
      <div class="sub">__SUBTITLE__</div>
    </div>
    <span class="badge">Canvas2D · 60fps</span>
  </div>

  <div class="section">
    <div class="label-row"><span>画幅比例</span><span id="resLabel" class="val">1920 × 1080</span></div>
    <div class="seg">
      <button id="btn916" class="btn" type="button">9:16 竖屏 (1080x1920)</button>
      <button id="btn169" class="btn" type="button">16:9 横屏 (1920x1080)</button>
    </div>
  </div>

  <div id="bgSection" class="section">
    <div class="label-row"><span>画布背景 / 抠像模式</span><span id="bgLabel" class="val">影院暗底</span></div>
    <div id="bgSeg" class="seg4"></div>
  </div>

  <div id="modeSection" class="section" style="display:none;">
    <div class="label-row"><span>样式版式</span><span id="modeLabel" class="val"></span></div>
    <div id="modeSeg" class="seg"></div>
  </div>

  <div id="audioBox" class="section audio-box">
    <div class="label-row"><span>音频源输入</span><span id="audioBadge" class="val">内置节拍模拟</span></div>
    <div id="audioMeta" class="audio-meta">当前使用内置合成节拍（支持加载本地 WAV/MP3）</div>
    <input id="audioInput" type="file" accept="audio/*,.wav,.mp3,.ogg,.m4a" style="display:none">
    <div class="seg">
      <button id="btnLoadAudio" class="btn" type="button">导入本地 WAV / MP3</button>
      <button id="btnAudioPlay" class="btn" type="button">播放 / 暂停音频</button>
    </div>
    <button id="btnSynthMode" class="btn" type="button" style="width:100%;margin-top:6px;">切回内置合成节拍预览</button>
  </div>

  <div class="section">
    <div class="label-row"><span>配色主题预设</span><span class="val">点击切换</span></div>
    <div id="presetList" class="presets"></div>
  </div>

  <div id="textSection" class="section" style="display:none;">
    <div class="label-row"><span>动态文本内容</span><span class="val">实时渲染</span></div>
    <div id="textFields"></div>
  </div>

  <div class="section">
    <div id="sliderBox"></div>
  </div>

  <div class="section">
    <div class="actions">
      <button id="btnRec" class="btn btn-rec" type="button">录制导出 WebM 视频</button>
      <button id="btnReplay" class="btn" type="button">重播动画 (E)</button>
      <button id="btnHide" class="btn" type="button">隐藏面板 (H)</button>
      <button id="btnSnap" class="btn" type="button">保存当前帧 PNG</button>
      <button id="btnPause" class="btn" type="button">暂停/继续 (Space)</button>
      <button id="btnReset" class="btn" type="button" style="grid-column:1/-1;">重置全部默认参数 (R)</button>
    </div>
  </div>

  <div class="foot">
    <span id="fpsLabel">FPS: 60</span>
    <span>快捷键: H隐藏 · Space暂停 · E重播 · R重置</span>
  </div>
</aside>

<button id="restorePill" class="restore-pill" type="button">按 H 键或点击显示控制面板</button>

<script>
(function () {
  "use strict";

  const CONFIG = __CONFIG_JSON__;
  const canvas = document.getElementById("stageCanvas");
  const ctx = canvas.getContext("2d", { alpha: true });
  const panel = document.getElementById("panel");
  const restorePill = document.getElementById("restorePill");
  const resLabel = document.getElementById("resLabel");
  const fpsLabel = document.getElementById("fpsLabel");
  const btn916 = document.getElementById("btn916");
  const btn169 = document.getElementById("btn169");
  const btnRec = document.getElementById("btnRec");
  const btnReplay = document.getElementById("btnReplay");
  const btnHide = document.getElementById("btnHide");
  const btnSnap = document.getElementById("btnSnap");
  const btnPause = document.getElementById("btnPause");
  const btnReset = document.getElementById("btnReset");
  const presetList = document.getElementById("presetList");
  const sliderBox = document.getElementById("sliderBox");
  const textSection = document.getElementById("textSection");
  const textFields = document.getElementById("textFields");
  const bgSeg = document.getElementById("bgSeg");
  const bgLabel = document.getElementById("bgLabel");
  const modeSection = document.getElementById("modeSection");
  const modeSeg = document.getElementById("modeSeg");
  const modeLabel = document.getElementById("modeLabel");

  const BG_MODES = [
    { id: "studio", label: "影院暗底" },
    { id: "black", label: "纯黑叠加" },
    { id: "green", label: "绿幕抠像" },
    { id: "alpha", label: "透明Alpha" }
  ];

  const state = {
    aspect: CONFIG.default_aspect || "16:9",
    bgMode: CONFIG.default_bg || "studio",
    modeIdx: 0,
    presetIdx: 0,
    paused: false,
    t: 0,
    animT: 0,
    params: {},
    texts: {},
    audio: {
      usingFile: false,
      playing: false,
      fileName: "",
      bins: new Float32Array(64),
      wave: new Float32Array(128),
      level: 0,
      bass: 0,
      mid: 0,
      high: 0
    }
  };

  function initDefaults() {
    state.bgMode = CONFIG.default_bg || "studio";
    state.modeIdx = 0;
    state.presetIdx = 0;
    state.paused = false;
    state.animT = 0;
    CONFIG.sliders.forEach(function (s) { state.params[s.key] = s.value; });
    (CONFIG.texts || []).forEach(function (t) { state.texts[t.key] = t.value; });
  }
  initDefaults();

  // Helpers shared with every studio renderer
  const H = {
    clamp: function (v, a, b) { return Math.max(a, Math.min(b, v)); },
    lerp: function (a, b, t) { return a + (b - a) * t; },
    easeOutCubic: function (x) { x = Math.max(0, Math.min(1, x)); return 1 - Math.pow(1 - x, 3); },
    easeOutExpo: function (x) { x = Math.max(0, Math.min(1, x)); return x >= 1 ? 1 : 1 - Math.pow(2, -10 * x); },
    easeInOutCubic: function (x) { x = Math.max(0, Math.min(1, x)); return x < 0.5 ? 4*x*x*x : 1 - Math.pow(-2*x + 2, 3)/2; },
    easeOutBack: function (x) {
      x = Math.max(0, Math.min(1, x));
      const c1 = 1.70158, c3 = c1 + 1;
      return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
    },
    hash: function (n) { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); },
    roundRect: function (c, x, y, w, h, r) {
      const rr = Math.min(r, Math.abs(w) * 0.5, Math.abs(h) * 0.5);
      c.beginPath();
      c.moveTo(x + rr, y);
      c.arcTo(x + w, y, x + w, y + h, rr);
      c.arcTo(x + w, y + h, x, y + h, rr);
      c.arcTo(x, y + h, x, y, rr);
      c.arcTo(x, y, x + w, y, rr);
      c.closePath();
    },
    hexA: function (hex, a) {
      const h = hex.replace("#", "");
      const n = parseInt(h.length === 3 ? h.split("").map(function(ch){return ch+ch;}).join("") : h, 16);
      return "rgba(" + ((n >> 16) & 255) + "," + ((n >> 8) & 255) + "," + (n & 255) + "," + a + ")";
    },
    drawBackdrop: function (c, w, h, pr, t, mode) {
      c.clearRect(0, 0, w, h);
      if (mode === "alpha") return;
      if (mode === "black") {
        c.fillStyle = "#000000";
        c.fillRect(0, 0, w, h);
        return;
      }
      if (mode === "green") {
        c.fillStyle = "#00b140";
        c.fillRect(0, 0, w, h);
        return;
      }
      const g = c.createRadialGradient(
        w * (0.5 + 0.08 * Math.sin(t * 0.35)), h * (0.44 + 0.06 * Math.cos(t * 0.28)), w * 0.05,
        w * 0.5, h * 0.5, Math.max(w, h) * 0.85
      );
      g.addColorStop(0, pr.bg1 || "#151d30");
      g.addColorStop(0.55, pr.bg2 || "#0b101d");
      g.addColorStop(1, "#04060b");
      c.fillStyle = g;
      c.fillRect(0, 0, w, h);
    }
  };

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
    if (mode === "9:16") {
      canvas.width = 1080; canvas.height = 1920;
      resLabel.textContent = "1080 × 1920";
    } else {
      canvas.width = 1920; canvas.height = 1080;
      resLabel.textContent = "1920 × 1080";
    }
    btn916.classList.toggle("active", mode === "9:16");
    btn169.classList.toggle("active", mode === "16:9");
    fitCanvasCss();
  }

  function renderBgModes() {
    bgSeg.innerHTML = "";
    BG_MODES.forEach(function (m) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "btn" + (state.bgMode === m.id ? " active" : "");
      b.textContent = m.label;
      b.addEventListener("click", function () {
        state.bgMode = m.id;
        bgLabel.textContent = m.label;
        canvas.classList.toggle("checker", m.id === "alpha");
        renderBgModes();
      });
      bgSeg.appendChild(b);
    });
    const cur = BG_MODES.find(function (m) { return m.id === state.bgMode; });
    bgLabel.textContent = cur ? cur.label : "";
    canvas.classList.toggle("checker", state.bgMode === "alpha");
  }

  function renderModes() {
    if (!CONFIG.modes || !CONFIG.modes.length) return;
    modeSection.style.display = "block";
    modeSeg.innerHTML = "";
    CONFIG.modes.forEach(function (label, idx) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "btn" + (state.modeIdx === idx ? " active" : "");
      b.textContent = label;
      b.addEventListener("click", function () {
        state.modeIdx = idx;
        state.animT = 0;
        renderModes();
      });
      modeSeg.appendChild(b);
    });
    modeLabel.textContent = CONFIG.modes[state.modeIdx];
  }

  function renderPresets() {
    presetList.innerHTML = "";
    CONFIG.presets.forEach(function (pr, idx) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "btn preset-btn" + (idx === state.presetIdx ? " active" : "");
      const sw = document.createElement("span");
      sw.className = "swatch";
      sw.style.background = pr.a;
      const sp = document.createElement("span");
      sp.textContent = pr.name;
      b.appendChild(sw); b.appendChild(sp);
      b.addEventListener("click", function () { state.presetIdx = idx; renderPresets(); });
      presetList.appendChild(b);
    });
  }

  const sliderEls = {};
  function renderSliders() {
    sliderBox.innerHTML = "";
    CONFIG.sliders.forEach(function (s) {
      const wrap = document.createElement("div");
      wrap.className = "slider-wrap";
      const row = document.createElement("div");
      row.className = "label-row";
      const nm = document.createElement("span");
      nm.textContent = s.label;
      const vl = document.createElement("span");
      vl.className = "val";
      const inp = document.createElement("input");
      inp.type = "range";
      inp.min = String(s.min); inp.max = String(s.max); inp.step = String(s.step);
      inp.value = String(state.params[s.key]);
      const fmt = function (v) { return (s.decimals ? v.toFixed(s.decimals) : String(Math.round(v))) + (s.unit || ""); };
      vl.textContent = fmt(state.params[s.key]);
      inp.addEventListener("input", function () {
        state.params[s.key] = parseFloat(inp.value);
        vl.textContent = fmt(state.params[s.key]);
      });
      row.appendChild(nm); row.appendChild(vl);
      wrap.appendChild(row); wrap.appendChild(inp);
      sliderBox.appendChild(wrap);
      sliderEls[s.key] = { inp: inp, vl: vl, fmt: fmt };
    });
  }

  function syncSliderUI() {
    CONFIG.sliders.forEach(function (s) {
      const e = sliderEls[s.key];
      if (!e) return;
      e.inp.value = String(state.params[s.key]);
      e.vl.textContent = e.fmt(state.params[s.key]);
    });
  }

  const textEls = {};
  function renderTextFields() {
    if (!CONFIG.texts || !CONFIG.texts.length) return;
    textSection.style.display = "block";
    textFields.innerHTML = "";
    CONFIG.texts.forEach(function (tf) {
      const d = document.createElement("div");
      d.className = "field";
      const lb = document.createElement("label");
      lb.textContent = tf.label;
      const inp = document.createElement("input");
      inp.type = "text"; inp.className = "txt";
      inp.value = state.texts[tf.key] || "";
      inp.addEventListener("input", function () { state.texts[tf.key] = inp.value; });
      d.appendChild(lb); d.appendChild(inp);
      textFields.appendChild(d);
      textEls[tf.key] = inp;
    });
  }

  function syncTextUI() {
    (CONFIG.texts || []).forEach(function (tf) {
      if (textEls[tf.key]) textEls[tf.key].value = state.texts[tf.key] || "";
    });
  }

  // Optional Web Audio file input + live synthetic beat generator (for canvas_14)
  let audioCtx = null, analyser = null, audioEl = null, mediaSrc = null, freqBuf = null, timeBuf = null, audioDest = null;
  if (CONFIG.hasAudio) {
    const audioBox = document.getElementById("audioBox");
    const audioBadge = document.getElementById("audioBadge");
    const audioMeta = document.getElementById("audioMeta");
    const audioInput = document.getElementById("audioInput");
    const btnLoadAudio = document.getElementById("btnLoadAudio");
    const btnAudioPlay = document.getElementById("btnAudioPlay");
    const btnSynthMode = document.getElementById("btnSynthMode");
    audioBox.classList.add("show");

    btnLoadAudio.addEventListener("click", function () { audioInput.click(); });
    audioInput.addEventListener("change", function () {
      const f = audioInput.files && audioInput.files[0];
      if (!f) return;
      if (!audioCtx) {
        const AC = window.AudioContext || window.webkitAudioContext;
        audioCtx = new AC();
        analyser = audioCtx.createAnalyser();
        analyser.fftSize = 512;
        analyser.smoothingTimeConstant = 0.78;
        freqBuf = new Uint8Array(analyser.frequencyBinCount);
        timeBuf = new Uint8Array(analyser.fftSize);
        audioEl = new Audio();
        audioEl.crossOrigin = "anonymous";
        audioEl.loop = true;
        mediaSrc = audioCtx.createMediaElementSource(audioEl);
        audioDest = audioCtx.createMediaStreamDestination();
        mediaSrc.connect(analyser);
        analyser.connect(audioCtx.destination);
        analyser.connect(audioDest);
      }
      if (audioCtx.state === "suspended") audioCtx.resume();
      const objUrl = URL.createObjectURL(f);
      audioEl.src = objUrl;
      audioEl.play().catch(function () {});
      state.audio.usingFile = true;
      state.audio.playing = true;
      state.audio.fileName = f.name;
      audioBadge.textContent = "本地音频实时FFT";
      audioMeta.textContent = "已加载: " + f.name;
    });
    btnAudioPlay.addEventListener("click", function () {
      if (!audioEl || !state.audio.usingFile) return;
      if (audioCtx && audioCtx.state === "suspended") audioCtx.resume();
      if (audioEl.paused) { audioEl.play().catch(function () {}); state.audio.playing = true; }
      else { audioEl.pause(); state.audio.playing = false; }
    });
    btnSynthMode.addEventListener("click", function () {
      if (audioEl) audioEl.pause();
      state.audio.usingFile = false;
      state.audio.playing = false;
      audioBadge.textContent = "内置节拍模拟";
      audioMeta.textContent = "当前使用内置合成节拍（支持加载本地 WAV/MP3）";
    });
  }

  function updateAudioState(t) {
    if (!CONFIG.hasAudio) return;
    const bins = state.audio.bins;
    const wave = state.audio.wave;
    if (state.audio.usingFile && analyser && freqBuf && timeBuf) {
      analyser.getByteFrequencyData(freqBuf);
      analyser.getByteTimeDomainData(timeBuf);
      let bSum = 0, mSum = 0, hSum = 0;
      for (let i = 0; i < 64; i++) {
        const idx = Math.min(freqBuf.length - 1, Math.floor(Math.pow(i / 64, 1.35) * (freqBuf.length * 0.78)));
        const v = freqBuf[idx] / 255;
        bins[i] = bins[i] * 0.35 + v * 0.65;
        if (i < 12) bSum += bins[i];
        else if (i < 36) mSum += bins[i];
        else hSum += bins[i];
      }
      for (let i = 0; i < 128; i++) {
        wave[i] = (timeBuf[Math.floor((i / 128) * timeBuf.length)] - 128) / 128;
      }
      state.audio.bass = bSum / 12;
      state.audio.mid = mSum / 24;
      state.audio.high = hSum / 28;
      state.audio.level = (state.audio.bass * 0.5 + state.audio.mid * 0.35 + state.audio.high * 0.15);
    } else {
      const bpm = state.params.bpm || 124;
      const beat = (t * bpm) / 60;
      const phase = beat % 1;
      const kick = Math.exp(-phase * 7.5);
      const snare = Math.exp(-(((beat + 0.5) % 1) * 9.0)) * 0.72;
      const hat = Math.exp(-(((beat * 4) % 1) * 14.0)) * 0.45;
      let bSum = 0, mSum = 0, hSum = 0;
      for (let i = 0; i < 64; i++) {
        const f = i / 63;
        const lowEnv = Math.exp(-Math.pow((f - 0.08) / 0.14, 2)) * kick * 0.95;
        const midEnv = Math.exp(-Math.pow((f - 0.36 - 0.12 * Math.sin(t * 1.4)) / 0.22, 2)) * (0.42 + 0.45 * snare + 0.25 * Math.sin(t * 3.1 + i * 0.35));
        const hiEnv = Math.exp(-Math.pow((f - 0.76) / 0.22, 2)) * (0.20 + 0.52 * hat + 0.22 * Math.abs(Math.sin(t * 7.2 + i * 0.7)));
        const raw = H.clamp(lowEnv + midEnv + hiEnv + 0.06 * Math.sin(t * 4.5 + i * 0.4), 0.04, 1.0);
        bins[i] = bins[i] * 0.42 + raw * 0.58;
        if (i < 12) bSum += bins[i];
        else if (i < 36) mSum += bins[i];
        else hSum += bins[i];
      }
      for (let i = 0; i < 128; i++) {
        const p = (i / 128) * Math.PI * 2;
        wave[i] = (0.45 * kick * Math.sin(p * 2 + t * 9) + 0.28 * Math.sin(p * 5 - t * 14) + 0.16 * snare * Math.sin(p * 11 + t * 23)) * 0.85;
      }
      state.audio.bass = bSum / 12;
      state.audio.mid = mSum / 24;
      state.audio.high = hSum / 28;
      state.audio.level = (state.audio.bass * 0.5 + state.audio.mid * 0.35 + state.audio.high * 0.15);
    }
  }

  function togglePanel() {
    const hidden = panel.classList.toggle("hidden");
    restorePill.classList.toggle("show", hidden);
  }

  // MediaRecorder WebM 60fps exporter
  let recorder = null, recChunks = [], recStart = 0, recTimer = null;
  function pickMime() {
    const cands = ["video/webm;codecs=vp9,opus", "video/webm;codecs=vp9", "video/webm;codecs=vp8", "video/webm"];
    for (let i = 0; i < cands.length; i++) {
      if (typeof MediaRecorder !== "undefined" && MediaRecorder.isTypeSupported(cands[i])) return cands[i];
    }
    return "";
  }
  function toggleRecord() {
    if (recorder && recorder.state === "recording") { recorder.stop(); return; }
    if (typeof canvas.captureStream !== "function" || typeof MediaRecorder === "undefined") {
      alert("当前浏览器不支持 canvas.captureStream / MediaRecorder，请使用 Chrome 或 Edge 打开。");
      return;
    }
    recChunks = [];
    const stream = canvas.captureStream(60);
    if (CONFIG.hasAudio && state.audio.usingFile && audioDest) {
      audioDest.stream.getAudioTracks().forEach(function (tr) { stream.addTrack(tr); });
    }
    const mime = pickMime();
    const opts = mime ? { mimeType: mime, videoBitsPerSecond: 16000000 } : { videoBitsPerSecond: 16000000 };
    recorder = new MediaRecorder(stream, opts);
    recorder.ondataavailable = function (ev) { if (ev.data && ev.data.size > 0) recChunks.push(ev.data); };
    recorder.onstop = function () {
      clearInterval(recTimer);
      btnRec.classList.remove("recording");
      btnRec.textContent = "录制导出 WebM 视频";
      const blob = new Blob(recChunks, { type: mime || "video/webm" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = CONFIG.id + "_" + state.aspect.replace(":", "x") + "_60fps.webm";
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
    };
    recorder.start(250);
    recStart = performance.now();
    btnRec.classList.add("recording");
    btnRec.textContent = "录制中 00:00 · 点击停止并导出 WebM";
    recTimer = setInterval(function () {
      const sec = Math.floor((performance.now() - recStart) / 1000);
      btnRec.textContent = "录制中 " + String(Math.floor(sec / 60)).padStart(2, "0") + ":" + String(sec % 60).padStart(2, "0") + " · 点击停止并导出 WebM";
    }, 250);
  }

  btn916.addEventListener("click", function () { setAspect("9:16"); });
  btn169.addEventListener("click", function () { setAspect("16:9"); });
  btnHide.addEventListener("click", togglePanel);
  restorePill.addEventListener("click", togglePanel);
  btnRec.addEventListener("click", toggleRecord);
  btnReplay.addEventListener("click", function () { state.animT = 0; state.paused = false; });
  btnPause.addEventListener("click", function () { state.paused = !state.paused; });
  btnReset.addEventListener("click", function () {
    initDefaults();
    renderBgModes(); renderModes(); renderPresets(); syncSliderUI(); syncTextUI();
  });
  btnSnap.addEventListener("click", function () {
    const a = document.createElement("a");
    a.href = canvas.toDataURL("image/png");
    a.download = CONFIG.id + "_" + state.aspect.replace(":", "x") + ".png";
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
  });

  window.addEventListener("resize", fitCanvasCss);
  window.addEventListener("keydown", function (e) {
    const tag = (e.target && e.target.tagName) ? e.target.tagName.toUpperCase() : "";
    if (tag === "INPUT" || tag === "TEXTAREA") return;
    if (e.key === "h" || e.key === "H") { togglePanel(); }
    else if (e.code === "Space") { e.preventDefault(); state.paused = !state.paused; }
    else if (e.key === "e" || e.key === "E") { state.animT = 0; state.paused = false; }
    else if (e.key === "r" || e.key === "R") { btnReset.click(); }
  });

  // Studio-specific renderer function injected below
  __RENDERER_JS__

  setAspect(state.aspect);
  renderBgModes();
  renderModes();
  renderPresets();
  renderSliders();
  renderTextFields();

  let lastTs = performance.now(), fpsCount = 0, fpsStart = lastTs, frameCount = 0;
  window.__studioStatus = { ok: true, api: "canvas2d", id: CONFIG.id, error: null, frames: 0 };

  function loop(now) {
    const dt = Math.min(0.05, Math.max(0.0, (now - lastTs) / 1000));
    lastTs = now;
    const spd = state.params.speed != null ? state.params.speed : 1.0;
    if (!state.paused) {
      state.t += dt * spd;
      state.animT += dt * spd;
    }
    updateAudioState(state.t);
    try {
      const pr = CONFIG.presets[state.presetIdx];
      renderStudio(ctx, canvas.width, canvas.height, state, pr, H);
      frameCount++;
      window.__studioStatus.frames = frameCount;
    } catch (err) {
      window.__studioStatus.ok = false;
      window.__studioStatus.error = String(err && err.message ? err.message : err);
    }
    fpsCount++;
    if (now - fpsStart >= 500) {
      fpsLabel.textContent = "FPS: " + Math.round((fpsCount * 1000) / (now - fpsStart));
      fpsCount = 0; fpsStart = now;
    }
    requestAnimationFrame(loop);
  }
  // Paint initial visible frame immediately (animT starts at 1.15s so opening frame is rich, replay starts at 0)
  state.animT = 1.15;
  state.t = 1.15;
  loop(performance.now());
})();
</script>
</body>
</html>
"""


def write_canvas_studio(spec: dict) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cfg = {
        "id": spec["id"],
        "default_aspect": spec["default_aspect"],
        "default_bg": spec.get("default_bg", "studio"),
        "hasAudio": spec.get("hasAudio", False),
        "modes": spec.get("modes", []),
        "presets": spec["presets"],
        "sliders": spec["sliders"],
        "texts": spec.get("texts", []),
    }
    html = (
        CANVAS_HTML_TEMPLATE
        .replace("__TITLE__", spec["title"])
        .replace("__SUBTITLE__", spec["subtitle"])
        .replace("__CONFIG_JSON__", json.dumps(cfg, ensure_ascii=False))
        .replace("__RENDERER_JS__", spec["renderer_js"])
    )
    out_path = OUT_DIR / spec["filename"]
    out_path.write_text(html, encoding="utf-8")
    return out_path
