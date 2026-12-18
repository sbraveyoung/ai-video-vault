/* Interactive 50-category Asset & AI Sidecar Hub frontend */
let manifestData = null;
let activeTab = "all";
let activeAspect = "all";
let searchTerm = "";
let aiSearchMode = "hybrid"; // "hybrid" (/api/search) | "neural" (/api/neural_search)
let aiSearchResult = null;   // { mode, query, elapsed_ms, warm, items, matchedPaths: Map<path, {rank, score}> }
let anim3dFrame = null;
const expandedCats = new Set();
const itemByPath = new Map();
const itemById = new Map();

function encPath(rel) {
  return "/" + rel.split("/").map(encodeURIComponent).join("/");
}

function escHtml(val) {
  return String(val ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function normAspectStr(raw) {
  if (!raw) return "";
  return String(raw).trim().toLowerCase().replace(/\//g, ":").replace(/x/g, ":");
}

function inferItemAspect(item) {
  const fromField = normAspectStr(item.aspect || item.aspect_ratio);
  if (fromField) return fromField;
  if (item.width && item.height) {
    const r = item.width / item.height;
    if (Math.abs(r - 9 / 16) < 0.04) return "9:16";
    if (Math.abs(r - 16 / 9) < 0.04) return "16:9";
    if (Math.abs(r - 3 / 4) < 0.04) return "3:4";
    if (Math.abs(r - 1) < 0.04) return "1:1";
  }
  return "";
}

function inferKindFromPath(rel, assetType) {
  const low = (rel || "").toLowerCase();
  const at = (assetType || "").toLowerCase();
  if (low.endsWith(".webm")) return "video_alpha";
  if (low.endsWith(".mp4") || low.endsWith(".mov")) return "video";
  if (low.endsWith(".wav") || low.endsWith(".mp3") || low.endsWith(".m4a")) return "audio";
  if (low.endsWith(".svg")) return "svg";
  if (low.endsWith(".png") || low.endsWith(".jpg") || low.endsWith(".jpeg")) {
    return at.includes("overlay") || at.includes("matte") || at.includes("ui") ? "overlay" : "image";
  }
  if (low.endsWith(".glb")) return "model3d";
  if (low.endsWith(".html")) return "html_studio";
  if (low.endsWith(".cube")) return "lut";
  if (low.endsWith(".glsl")) return "shader";
  if (low.endsWith(".sh")) return "shell";
  return "doc";
}

function hydrateApiItem(apiHit) {
  const rel = apiHit.relative_path || "";
  const existing = (rel && itemByPath.get(rel)) || (apiHit.asset_id && itemById.get(apiHit.asset_id));
  if (existing) return existing;
  const fname = apiHit.file_name || rel.split("/").pop() || apiHit.asset_id || "asset";
  const kind = inferKindFromPath(rel, apiHit.asset_type);
  const tags = [];
  if (apiHit.category) tags.push(apiHit.category.slice(0, 16));
  if (apiHit.asset_type) tags.push(apiHit.asset_type);
  if (apiHit.aspect_ratio) tags.push(apiHit.aspect_ratio);
  return {
    asset_id: apiHit.asset_id || "",
    title: fname.replace(/\.[^.]+$/, ""),
    filename: fname,
    path: rel,
    meta_path: rel ? `${rel}.meta.json` : "",
    size_human: apiHit.license_tier || "vault",
    kind,
    tags,
    usage: apiHit.summary_zh || rel,
    aspect: apiHit.aspect_ratio || "",
    duration: apiHit.duration_sec || null,
  };
}

function stop3DLoop() {
  if (anim3dFrame !== null) {
    cancelAnimationFrame(anim3dFrame);
    anim3dFrame = null;
  }
}

function closeModal() {
  stop3DLoop();
  document.getElementById("modal").classList.remove("open");
  document.getElementById("modal-body").innerHTML = "";
}

function openImageLightbox(item) {
  stop3DLoop();
  document.getElementById("modal-title").textContent = item.title;
  const isChecker = item.kind === "overlay" || item.kind === "svg";
  const body = document.getElementById("modal-body");
  body.innerHTML = `
    <div class="${isChecker ? "media-box checker" : ""}" style="width:100%;max-height:none;display:flex;justify-content:center;border-radius:12px;padding:14px;background-color:#07090f;">
      <img src="${encPath(item.path)}" style="max-width:100%;max-height:68vh;height:auto;object-fit:contain;" />
    </div>
    <div style="font-size:12px;color:#9aa7c2;">${item.width ? `${item.width}×${item.height} · ` : ""}${escHtml(item.size_human)} · ${escHtml(item.usage)}</div>
    <div class="actions">
      <a class="btn btn-primary" href="${encPath(item.path)}" download="${escHtml(item.filename)}">下载原文件 (${escHtml(item.size_human)})</a>
      <a class="btn" href="${encPath(item.path)}" target="_blank" rel="noopener">新标签打开</a>
    </div>
  `;
  document.getElementById("modal").classList.add("open");
}

function openAlphaWebmModal(item) {
  stop3DLoop();
  document.getElementById("modal-title").textContent = `${item.title} · 透明通道 WebM 预览`;
  const webmUrl = encPath(item.alpha_webm);
  document.getElementById("modal-body").innerHTML = `
    <div class="media-box checker" style="width:100%;max-height:none;border-radius:12px;padding:12px;">
      <video src="${webmUrl}" controls autoplay loop playsinline style="max-width:100%;max-height:64vh;height:auto;background:transparent;"></video>
    </div>
    <div style="font-size:12px;color:#9aa7c2;">VP9 yuva420p 原生 Alpha 透明通道，直接拖入剪映/PR/达芬奇/AE 免抠叠加。</div>
    <a class="btn btn-alpha" href="${webmUrl}" download>下载透明 WebM</a>
  `;
  document.getElementById("modal").classList.add("open");
}

async function openDocModal(item) {
  stop3DLoop();
  document.getElementById("modal-title").textContent = item.title;
  document.getElementById("modal-body").innerHTML = `<div style="color:#9aa7c2;">正在读取文件内容…</div>`;
  document.getElementById("modal").classList.add("open");
  const resp = await fetch(encPath(item.path));
  let text = await resp.text();
  const fullText = text;
  if (item.kind === "lut") {
    const lines = text.split("\n");
    text = lines.slice(0, 48).join("\n") + `\n\n... (共 ${lines.length} 行标准 33×33×33 3D LUT 数据，请下载 .cube 文件导入剪映/PR/达芬奇)`;
  } else if (text.length > 60000) {
    text = text.slice(0, 60000) + `\n\n... (文件共 ${text.length} 字符，已展示前 60,000 字符，完整版请点击上方下载)`;
  }
  document.getElementById("modal-body").innerHTML = `
    <div class="actions" style="width:100%;justify-content:flex-end;">
      <button class="btn" id="copy-doc-btn">复制全文</button>
      <a class="btn btn-primary" href="${encPath(item.path)}" download="${escHtml(item.filename)}">下载原文件</a>
    </div>
    <pre class="modal-pre" id="doc-pre"></pre>
  `;
  document.getElementById("doc-pre").textContent = text;
  document.getElementById("copy-doc-btn").onclick = async () => {
    await navigator.clipboard.writeText(fullText);
    document.getElementById("copy-doc-btn").textContent = "已复制";
  };
}

async function openMetaModal(item) {
  stop3DLoop();
  const metaRel = item.meta_path || (item.path + ".meta.json");
  const metaUrl = encPath(metaRel);
  document.getElementById("modal-title").textContent = `${item.title} · AI 侧车 (.meta.json)`;
  document.getElementById("modal-body").innerHTML = `<div style="color:#9aa7c2;">正在加载 ${escHtml(metaRel)} …</div>`;
  document.getElementById("modal").classList.add("open");
  try {
    const resp = await fetch(metaUrl);
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();
    const pretty = JSON.stringify(data, null, 2);
    const comp = data.compositing || {};
    const mt = data.measured_tech || {};
    const mtSummary = Object.entries(mt)
      .slice(0, 8)
      .map(([k, v]) => `${k}: ${typeof v === "object" ? JSON.stringify(v) : v}`)
      .join(" | ");
    document.getElementById("modal-body").innerHTML = `
      <div class="meta-grid">
        <div class="meta-kv"><span class="mk">asset_id</span><span class="mv">${escHtml(data.asset_id || "-")}</span></div>
        <div class="meta-kv"><span class="mk">compositing.mode</span><span class="mv">${escHtml(comp.mode || "-")}</span></div>
        <div class="meta-kv"><span class="mk">安全门禁 (people / vocals)</span><span class="mv">people=${escHtml(Boolean(data.contains_people))} · vocals=${escHtml(Boolean(data.contains_vocals))}</span></div>
        <div class="meta-kv"><span class="mk">category / type</span><span class="mv">${escHtml(data.category || "-")} · ${escHtml(data.asset_type || "-")}</span></div>
      </div>
      <div class="meta-box-text">
        <div><b>摘要 (summary_zh)：</b>${escHtml(data.summary_zh || "-")}</div>
        <div style="margin-top:6px;"><b>AI 导演备注 (ai_director_notes_zh)：</b>${escHtml(data.ai_director_notes_zh || "-")}</div>
        <div style="margin-top:6px;"><b>实测技术参数 (measured_tech)：</b>${escHtml(mtSummary || "-")}</div>
      </div>
      <div class="actions" style="width:100%;justify-content:flex-end;">
        <button class="btn btn-gold" id="copy-meta-btn">复制 JSON</button>
        <a class="btn btn-primary" href="${metaUrl}" download="${escHtml(item.filename + ".meta.json")}">下载 .meta.json</a>
      </div>
      <pre class="modal-pre" id="meta-pre"></pre>
    `;
    document.getElementById("meta-pre").textContent = pretty;
    document.getElementById("copy-meta-btn").onclick = async () => {
      await navigator.clipboard.writeText(pretty);
      document.getElementById("copy-meta-btn").textContent = "已复制 JSON";
    };
  } catch (err) {
    document.getElementById("modal-body").innerHTML = `<div style="color:#fda4af;">加载侧车失败：${escHtml(err.message)} (${escHtml(metaRel)})</div>`;
  }
}

function parseGLB(buffer) {
  const dv = new DataView(buffer);
  if (dv.getUint32(0, true) !== 0x46546C67) throw new Error("Invalid GLB");
  const jsonLen = dv.getUint32(12, true);
  const gltf = JSON.parse(new TextDecoder("utf-8").decode(new Uint8Array(buffer, 20, jsonLen)));
  const binOff = 20 + jsonLen + 8;
  const prim = gltf.meshes[0].primitives[0];
  function readAcc(i) {
    const acc = gltf.accessors[i];
    const bv = gltf.bufferViews[acc.bufferView];
    const start = binOff + (bv.byteOffset || 0) + (acc.byteOffset || 0);
    const comps = acc.type === "VEC3" ? 3 : acc.type === "VEC2" ? 2 : 1;
    const len = acc.count * comps;
    if (acc.componentType === 5126) return new Float32Array(buffer, start, len);
    if (acc.componentType === 5125) return new Uint32Array(buffer, start, len);
    if (acc.componentType === 5123) return new Uint16Array(buffer, start, len);
    throw new Error("Unsupported componentType");
  }
  const pos = readAcc(prim.attributes.POSITION);
  const nrm = readAcc(prim.attributes.NORMAL);
  const col = prim.attributes.COLOR_0 !== undefined ? readAcc(prim.attributes.COLOR_0) : null;
  const idx = readAcc(prim.indices);
  let minX = Infinity, minY = Infinity, minZ = Infinity, maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
  for (let i = 0; i < pos.length; i += 3) {
    minX = Math.min(minX, pos[i]); maxX = Math.max(maxX, pos[i]);
    minY = Math.min(minY, pos[i+1]); maxY = Math.max(maxY, pos[i+1]);
    minZ = Math.min(minZ, pos[i+2]); maxZ = Math.max(maxZ, pos[i+2]);
  }
  const cx = (minX + maxX) / 2, cy = (minY + maxY) / 2, cz = (minZ + maxZ) / 2;
  const sc = 2.1 / Math.max(maxX - minX, maxY - minY, maxZ - minZ, 1e-4);
  const npos = new Float32Array(pos.length);
  for (let i = 0; i < pos.length; i += 3) {
    npos[i] = (pos[i] - cx) * sc; npos[i+1] = (pos[i+1] - cy) * sc; npos[i+2] = (pos[i+2] - cz) * sc;
  }
  return { pos: npos, nrm, col, idx };
}

async function open3DViewer(item) {
  stop3DLoop();
  document.getElementById("modal-title").textContent = `${item.title} · 360° 实时 3D 交互预览`;
  document.getElementById("modal-body").innerHTML = `
    <canvas id="viewer3d-canvas" width="680" height="460"></canvas>
    <div class="actions">
      <button class="btn" id="toggle-spin">暂停自转</button>
      <button class="btn" id="toggle-wire">切换线框</button>
      <a class="btn btn-primary" href="${encPath(item.path)}" download="${escHtml(item.filename)}">下载 .GLB</a>
      ${item.obj_path ? `<a class="btn" href="${encPath(item.obj_path)}" download>下载 .OBJ</a>` : ""}
    </div>
  `;
  document.getElementById("modal").classList.add("open");
  const canvas = document.getElementById("viewer3d-canvas");
  const ctx = canvas.getContext("2d");
  const mesh = parseGLB(await (await fetch(encPath(item.path))).arrayBuffer());
  let rotY = 0.55, rotX = -0.26, autoSpin = true, wire = false, drag = false, lx = 0, ly = 0;
  document.getElementById("toggle-spin").onclick = (e) => { autoSpin = !autoSpin; e.target.textContent = autoSpin ? "暂停自转" : "恢复自转"; };
  document.getElementById("toggle-wire").onclick = () => { wire = !wire; };
  canvas.addEventListener("pointerdown", (e) => { drag = true; lx = e.clientX; ly = e.clientY; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener("pointermove", (e) => { if (!drag) return; rotY += (e.clientX - lx) * 0.011; rotX = Math.max(-1.4, Math.min(1.4, rotX + (e.clientY - ly) * 0.011)); lx = e.clientX; ly = e.clientY; });
  canvas.addEventListener("pointerup", () => { drag = false; });

  const vc = mesh.pos.length / 3, tc = mesh.idx.length / 3;
  const px = new Float32Array(vc), py = new Float32Array(vc), rz = new Float32Array(vc);
  const nx = new Float32Array(vc), ny = new Float32Array(vc), nz = new Float32Array(vc);
  const order = new Int32Array(tc), tz = new Float32Array(tc);

  function render() {
    if (autoSpin && !drag) rotY += 0.012;
    const W = canvas.width, H = canvas.height;
    ctx.clearRect(0, 0, W, H);
    const cy = Math.cos(rotY), sy = Math.sin(rotY), cx = Math.cos(rotX), sx = Math.sin(rotX);
    for (let i = 0; i < vc; i++) {
      const x = mesh.pos[i*3], y = mesh.pos[i*3+1], z = mesh.pos[i*3+2];
      const x1 = x * cy + z * sy, z1 = -x * sy + z * cy;
      const y2 = y * cx - z1 * sx, z2 = y * sx + z1 * cx;
      const d = Math.max(0.6, 4.0 - z2);
      px[i] = W * 0.5 + x1 * 420 / d; py[i] = H * 0.5 - y2 * 420 / d; rz[i] = z2;
      const onx = mesh.nrm[i*3], ony = mesh.nrm[i*3+1], onz = mesh.nrm[i*3+2];
      const nx1 = onx * cy + onz * sy, nz1 = -onx * sy + onz * cy;
      nx[i] = nx1; ny[i] = ony * cx - nz1 * sx; nz[i] = ony * sx + nz1 * cx;
    }
    for (let t = 0; t < tc; t++) {
      const a = mesh.idx[t*3], b = mesh.idx[t*3+1], c = mesh.idx[t*3+2];
      tz[t] = (rz[a] + rz[b] + rz[c]) / 3; order[t] = t;
    }
    order.sort((a, b) => tz[a] - tz[b]);
    for (let k = 0; k < tc; k++) {
      const t = order[k], a = mesh.idx[t*3], b = mesh.idx[t*3+1], c = mesh.idx[t*3+2];
      const fnx = (nx[a]+nx[b]+nx[c])/3, fny = (ny[a]+ny[b]+ny[c])/3, fnz = (nz[a]+nz[b]+nz[c])/3;
      const shade = 0.28 + 0.72 * Math.abs(fnx*0.52 + fny*0.68 + fnz*0.51);
      let r = 210, g = 220, bl = 235;
      if (mesh.col) {
        r = ((mesh.col[a*3]+mesh.col[b*3]+mesh.col[c*3])/3)*255;
        g = ((mesh.col[a*3+1]+mesh.col[b*3+1]+mesh.col[c*3+1])/3)*255;
        bl = ((mesh.col[a*3+2]+mesh.col[b*3+2]+mesh.col[c*3+2])/3)*255;
      }
      const rgb = `rgb(${Math.min(255,Math.round(r*shade))},${Math.min(255,Math.round(g*shade))},${Math.min(255,Math.round(bl*shade))})`;
      ctx.beginPath(); ctx.moveTo(px[a], py[a]); ctx.lineTo(px[b], py[b]); ctx.lineTo(px[c], py[c]); ctx.closePath();
      if (wire) { ctx.strokeStyle = rgb; ctx.lineWidth = 0.9; ctx.stroke(); } else { ctx.fillStyle = rgb; ctx.fill(); }
    }
    anim3dFrame = requestAnimationFrame(render);
  }
  render();
}

function renderCard(item, matchInfo = null) {
  const card = document.createElement("article");
  card.className = matchInfo ? "card ai-match" : "card";
  const url = encPath(item.path);

  if (matchInfo) {
    const sp = document.createElement("span");
    sp.className = "score-pill";
    const scoreTxt = typeof matchInfo.score === "number" ? matchInfo.score.toFixed(3) : String(matchInfo.score ?? "");
    sp.textContent = `#${matchInfo.rank} · ${scoreTxt}`;
    card.appendChild(sp);
  }

  if (item.kind === "image" || item.kind === "overlay" || item.kind === "svg") {
    const box = document.createElement("div");
    const isPort = (item.height || 0) > (item.width || 0) || normAspectStr(item.aspect) === "9:16" || normAspectStr(item.aspect) === "3:4";
    const extraCls = item.kind === "svg" ? "checker svg-box" : (item.kind === "overlay" ? "checker" : "");
    box.className = `media-box ${extraCls} ${isPort ? "portrait" : ""}`;
    const img = document.createElement("img");
    img.src = url; img.loading = "lazy"; img.alt = item.title;
    img.onclick = () => openImageLightbox(item);
    box.appendChild(img);
    card.appendChild(box);
  } else if (item.kind === "video" || item.kind === "video_alpha") {
    const box = document.createElement("div");
    const asp = normAspectStr(item.aspect);
    const isPort = asp === "9:16" || asp === "3:4" || (item.height || 0) > (item.width || 0);
    const isAlpha = item.kind === "video_alpha";
    box.className = `media-box ${isAlpha ? "checker" : ""} ${isPort ? "portrait" : ""}`;
    if (isAlpha || item.alpha_webm) {
      const pill = document.createElement("span");
      pill.className = "alpha-pill";
      pill.textContent = isAlpha ? "原生透明 WebM" : "含透明 WebM";
      box.appendChild(pill);
    }
    const vid = document.createElement("video");
    vid.src = url; vid.controls = true; vid.playsInline = true; vid.preload = "none";
    if (isAlpha) vid.style.background = "transparent";
    box.appendChild(vid);
    card.appendChild(box);
  } else if (item.kind === "audio") {
    const box = document.createElement("div");
    box.className = "audio-box";
    const aud = document.createElement("audio");
    aud.src = url; aud.controls = true; aud.preload = "none";
    box.appendChild(aud);
    card.appendChild(box);
  } else if (item.kind === "model3d" && item.preview_png) {
    const box = document.createElement("div");
    box.className = "media-box";
    const img = document.createElement("img");
    img.src = encPath(item.preview_png); img.loading = "lazy"; img.alt = item.title;
    img.style.cursor = "pointer"; img.onclick = () => open3DViewer(item);
    box.appendChild(img);
    card.appendChild(box);
  } else if (item.kind === "html_studio") {
    const b = document.createElement("div");
    b.className = "studio-banner";
    b.innerHTML = `<span class="st-kicker">HTML5 零依赖离线视觉工作室</span><span class="st-name">${escHtml(item.title)}</span>`;
    card.appendChild(b);
  } else if (item.kind === "shader" || item.kind === "shell") {
    const banner = document.createElement("div");
    banner.className = "code-banner";
    const lbl = item.kind === "shader" ? "GLSL ES 3.00 片段着色器 (.GLSL)" : "macOS FFmpeg 滤镜管线 (.SH)";
    banner.innerHTML = `<span>${lbl}</span><span>${escHtml(item.size_human)}</span>`;
    card.appendChild(banner);
  } else {
    const ext = (item.filename || "").split(".").pop().toUpperCase();
    const banner = document.createElement("div");
    banner.className = "doc-banner";
    const lbl = item.kind === "lut" ? "3D LUT 电影调色预设 (.CUBE)" : `创作工程/文档预设 (.${escHtml(ext)})`;
    banner.innerHTML = `<span>${lbl}</span><span>${escHtml(item.size_human)}</span>`;
    card.appendChild(banner);
  }

  const body = document.createElement("div");
  body.className = "card-body";
  const bits = [];
  if (item.width && item.height) bits.push(`${item.width}×${item.height}`);
  if (item.duration) bits.push(`${item.duration}s`);
  if (item.size_human) bits.push(item.size_human);

  body.innerHTML = `
    <h3 class="card-title">${escHtml(item.title)}</h3>
    <div class="tags">${(item.tags || []).map(t => `<span class="tag">${escHtml(t)}</span>`).join("")}</div>
    <p class="usage">${escHtml(item.usage)}</p>
    <div class="meta-row"><span>${escHtml(bits.join(" · "))}</span><div class="actions"></div></div>
  `;
  const acts = body.querySelector(".actions");

  if (item.kind === "html_studio") {
    const openBtn = document.createElement("a");
    openBtn.className = "btn btn-studio";
    openBtn.href = url; openBtn.target = "_blank"; openBtn.rel = "noopener";
    openBtn.textContent = "打开交互工作室";
    acts.appendChild(openBtn);
  } else if (item.kind === "model3d") {
    const b3d = document.createElement("button");
    b3d.className = "btn btn-gold"; b3d.textContent = "360° 预览"; b3d.onclick = () => open3DViewer(item);
    acts.appendChild(b3d);
    if (item.obj_path) {
      const aObj = document.createElement("a");
      aObj.className = "btn"; aObj.href = encPath(item.obj_path); aObj.download = ""; aObj.textContent = ".OBJ";
      acts.appendChild(aObj);
    }
  } else if (item.kind === "doc" || item.kind === "lut" || item.kind === "shader" || item.kind === "shell") {
    const bv = document.createElement("button");
    bv.className = "btn";
    bv.textContent = (item.kind === "shader" || item.kind === "shell") ? "查看源码" : "在线查看";
    bv.onclick = () => openDocModal(item);
    acts.appendChild(bv);
  }

  if (item.wav_path) {
    const aw = document.createElement("a");
    aw.className = "btn"; aw.href = encPath(item.wav_path); aw.download = ""; aw.textContent = "无损 WAV";
    acts.appendChild(aw);
  }
  if (item.alpha_webm) {
    const bw = document.createElement("button");
    bw.className = "btn btn-alpha"; bw.textContent = "透明 WebM"; bw.onclick = () => openAlphaWebmModal(item);
    acts.appendChild(bw);
  }

  const bm = document.createElement("button");
  bm.className = "btn btn-meta";
  bm.textContent = "AI 侧车 (.meta.json)";
  bm.onclick = () => openMetaModal(item);
  acts.appendChild(bm);

  const dl = document.createElement("a");
  dl.className = "btn btn-primary"; dl.href = url; dl.download = item.filename;
  dl.textContent = item.kind === "model3d" ? "下载 .GLB" : "下载";
  acts.appendChild(dl);

  card.appendChild(body);
  return card;
}

function setAiStatus(html) {
  const el = document.getElementById("ai-search-status");
  if (el) el.innerHTML = html;
}

async function runAiSearch() {
  const input = document.getElementById("ai-search-input");
  const btn = document.getElementById("ai-search-btn");
  const clearBtn = document.getElementById("ai-clear-btn");
  const q = (input.value || "").trim();
  if (!q) {
    clearAiSearch();
    return;
  }

  const endpoint = aiSearchMode === "neural" ? "/api/neural_search" : "/api/search";
  const params = new URLSearchParams({ q, limit: "24" });
  if (activeAspect !== "all") params.set("aspect", activeAspect);
  if (activeTab !== "all") params.set("category", activeTab);

  btn.disabled = true;
  setAiStatus(
    aiSearchMode === "neural"
      ? `<span class="badge-neural">🧠 正在调用 ChromaDB 神经向量引擎…（首次冷启动约 2–5s，随后 &lt;100ms）</span>`
      : `<span class="badge-ok">⚡ 正在执行极速混合语义检索…</span>`
  );

  try {
    const resp = await fetch(`${endpoint}?${params.toString()}`);
    const data = await resp.json();
    if (!resp.ok || !data.ok) {
      throw new Error(data.error || `HTTP ${resp.status}`);
    }
    const items = data.items || [];
    const matchedPaths = new Map();
    items.forEach((hit, idx) => {
      if (hit.relative_path) {
        matchedPaths.set(hit.relative_path, { rank: idx + 1, score: hit.score });
      }
    });
    aiSearchResult = {
      mode: aiSearchMode,
      query: q,
      elapsed_ms: data.elapsed_ms,
      warm: Boolean(data.warm),
      items,
      matchedPaths,
    };
    clearBtn.style.display = "inline-flex";
    const engineLabel = aiSearchMode === "neural"
      ? `ChromaDB 神经检索 (${data.warm ? "Warm 常驻" : "Cold 首次预热"})`
      : "极速混合检索 (SVD + 238词簇)";
    const badgeCls = aiSearchMode === "neural" ? "badge-neural" : "badge-ok";
    setAiStatus(
      `<span class="${badgeCls}">${escHtml(engineLabel)}</span>` +
      `<span>命中 <b>${items.length}</b> 项 · 耗时 <b>${escHtml(data.elapsed_ms)} ms</b></span>`
    );
    renderAll();
  } catch (err) {
    setAiStatus(`<span class="badge-err">检索失败：${escHtml(err.message)}</span>`);
  } finally {
    btn.disabled = false;
  }
}

function clearAiSearch() {
  aiSearchResult = null;
  document.getElementById("ai-search-input").value = "";
  document.getElementById("ai-clear-btn").style.display = "none";
  setAiStatus(`<span>默认开启零人物/无人声安全门禁 · 支持当前类目联动</span>`);
  renderAll();
}

function renderAll() {
  if (!manifestData) return;
  const main = document.getElementById("content");
  main.innerHTML = "";
  const q = searchTerm.trim().toLowerCase();

  // 1) Top highlighted AI semantic search results panel (when active)
  if (aiSearchResult) {
    const sec = document.createElement("section");
    sec.className = "section-block ai-hits-section";
    const modeTitle = aiSearchResult.mode === "neural" ? "🧠 ChromaDB 跨语言神经检索命中" : "⚡ 极速混合语义检索命中";
    const aspBadge = activeAspect !== "all" ? ` · ${activeAspect}` : "";
    sec.innerHTML = `
      <div class="section-head">
        <h2>${modeTitle}：“${escHtml(aiSearchResult.query)}”
          <span class="section-badge">${aiSearchResult.items.length} 项 · ${escHtml(aiSearchResult.elapsed_ms)} ms${escHtml(aspBadge)}</span>
        </h2>
        <button type="button" class="btn" id="inline-clear-ai">返回全库浏览</button>
      </div>
    `;
    if (aiSearchResult.items.length) {
      const grid = document.createElement("div");
      grid.className = "grid";
      aiSearchResult.items.forEach((hit, idx) => {
        const cardItem = hydrateApiItem(hit);
        grid.appendChild(renderCard(cardItem, { rank: idx + 1, score: hit.score }));
      });
      sec.appendChild(grid);
    } else {
      const empty = document.createElement("div");
      empty.style.cssText = "text-align:center;color:#9aa7c2;padding:24px 0;";
      empty.textContent = "当前筛选条件下暂无语义命中，可尝试切换“全部”画幅或放宽类目。";
      sec.appendChild(empty);
    }
    main.appendChild(sec);
    const clr = sec.querySelector("#inline-clear-ai");
    if (clr) clr.onclick = clearAiSearch;
  }

  // 2) Full 50-category gallery with aspect filtering & AI match highlighting
  const matchMap = aiSearchResult ? aiSearchResult.matchedPaths : null;
  for (const cat of manifestData.categories) {
    if (activeTab !== "all" && activeTab !== cat.id) continue;
    const filtered = cat.items.filter(it => {
      if (activeAspect !== "all" && inferItemAspect(it) !== activeAspect) return false;
      if (!q) return true;
      return `${it.title} ${it.filename} ${it.asset_id || ""} ${it.compositing_mode || ""} ${it.usage} ${(it.tags || []).join(" ")}`.toLowerCase().includes(q);
    });
    if (!filtered.length) continue;

    // Bubble AI-matched cards to top inside each category section
    const ordered = matchMap
      ? filtered.slice().sort((a, b) => {
          const ma = matchMap.get(a.path);
          const mb = matchMap.get(b.path);
          if (ma && mb) return ma.rank - mb.rank;
          if (ma) return -1;
          if (mb) return 1;
          return 0;
        })
      : filtered;

    const sec = document.createElement("section");
    sec.className = "section-block";
    sec.innerHTML = `<div class="section-head"><h2>${escHtml(cat.name)} <span class="section-badge">${ordered.length} 项</span></h2></div>`;

    const grid = document.createElement("div");
    grid.className = "grid";
    const defaultLimit = (activeTab === "all" && !q && activeAspect === "all") ? 8 : 60;
    const showAll = expandedCats.has(cat.id) || ordered.length <= defaultLimit;
    const slice = showAll ? ordered : ordered.slice(0, defaultLimit);
    for (const item of slice) {
      const mInfo = matchMap ? matchMap.get(item.path) || null : null;
      grid.appendChild(renderCard(item, mInfo));
    }
    sec.appendChild(grid);

    if (!showAll) {
      const wrap = document.createElement("div");
      wrap.className = "more-wrap";
      const btn = document.createElement("button");
      btn.className = "btn btn-gold";
      btn.textContent = `展开全部 ${ordered.length} 项（还有 ${ordered.length - slice.length} 项）`;
      btn.onclick = () => { expandedCats.add(cat.id); renderAll(); };
      wrap.appendChild(btn);
      sec.appendChild(wrap);
    }
    main.appendChild(sec);
  }

  if (!main.children.length) {
    main.innerHTML = `<div style="text-align:center;color:#9aa7c2;padding:60px 0;">未找到匹配“${escHtml(searchTerm)}”的素材，请清空关键词或切换画幅重试。</div>`;
  }
}

async function init() {
  document.getElementById("modal-close").onclick = closeModal;
  document.getElementById("modal").addEventListener("click", (e) => { if (e.target.id === "modal") closeModal(); });
  document.getElementById("search-input").addEventListener("input", (e) => { searchTerm = e.target.value; renderAll(); });

  // AI semantic search mode toggle
  const modeGroup = document.getElementById("ai-mode-group");
  modeGroup.querySelectorAll(".mode-pill").forEach(btn => {
    btn.onclick = () => {
      aiSearchMode = btn.dataset.mode;
      modeGroup.querySelectorAll(".mode-pill").forEach(el => el.classList.remove("active"));
      btn.classList.add("active");
      if (document.getElementById("ai-search-input").value.trim()) {
        runAiSearch();
      }
    };
  });

  // AI semantic search form submit & clear
  document.getElementById("ai-search-form").addEventListener("submit", (e) => {
    e.preventDefault();
    runAiSearch();
  });
  document.getElementById("ai-clear-btn").onclick = clearAiSearch;

  // Quick aspect-ratio pills
  const aspectGroup = document.getElementById("aspect-pills");
  aspectGroup.querySelectorAll(".aspect-pill").forEach(pill => {
    pill.onclick = () => {
      activeAspect = pill.dataset.aspect;
      aspectGroup.querySelectorAll(".aspect-pill").forEach(el => el.classList.remove("active"));
      pill.classList.add("active");
      if (aiSearchResult && document.getElementById("ai-search-input").value.trim()) {
        runAiSearch();
      } else {
        renderAll();
      }
    };
  });

  const res = await fetch("/manifest.json");
  manifestData = await res.json();
  for (const cat of manifestData.categories) {
    for (const it of cat.items) {
      if (it.path) itemByPath.set(it.path, it);
      if (it.asset_id) itemById.set(it.asset_id, it);
    }
  }

  const s = manifestData.summary;
  const primaryCnt = s.total_primary_assets || s.total_files;
  const sidecarCnt = s.total_meta_sidecars || primaryCnt;
  document.getElementById("summary-line").textContent =
    `共 ${s.total_categories} 大类（01_–50_）· ${primaryCnt.toLocaleString()} 项主资产 + ${sidecarCnt.toLocaleString()} 份 1:1 侧车 (${s.total_size_human}) · 零版权隐患离线可用`;

  const pills = [
    ["总主资产 / 侧车", `${primaryCnt.toLocaleString()} / 1:1`],
    ["实景/空镜/线索", `${s.nature_scenery}+${s.everyday_drama_sets}+${s.story_clues}+${s.era_sets}`],
    ["动态B-Roll/转场", `${s.broll_videos} / ${s.transitions}+${s.alpha_transitions_44}α`],
    ["3D模型 / LUT", `${s.models_3d}套 / ${s.luts}款`],
    ["SVG矢量 / 工作室", `${s.svg_vectors}枚 / ${s.webgl_canvas_studios}套`],
    ["GLSL / FFmpeg", `${s.glsl_shaders}+${s.ffmpeg_recipes}`],
    ["AI剪辑配方 / 剧本", `${s.ai_recipes}配方 / ${s.scripts_43}剧本`],
    ["多平台发布质检", `${s.publish_packs_50}项`],
  ];
  document.getElementById("stats-strip").innerHTML =
    pills.map(([k, v]) => `<span class="stat-pill">${escHtml(k)} <b>${escHtml(v)}</b></span>`).join("");

  const tabs = document.getElementById("tabs");
  const allCnt = manifestData.categories.reduce((acc, c) => acc + c.items.length, 0);
  const defs = [{ id: "all", name: `全部 ${s.total_categories} 大类`, count: allCnt }].concat(
    manifestData.categories.map(c => ({ id: c.id, name: c.name, count: c.primary_asset_count || c.items.length }))
  );
  for (const td of defs) {
    const b = document.createElement("button");
    b.className = `tab-btn ${td.id === activeTab ? "active" : ""}`;
    b.innerHTML = `${escHtml(td.name)} <span class="cnt">${td.count}</span>`;
    b.onclick = () => {
      activeTab = td.id;
      tabs.querySelectorAll(".tab-btn").forEach(el => el.classList.remove("active"));
      b.classList.add("active");
      if (aiSearchResult && document.getElementById("ai-search-input").value.trim()) {
        runAiSearch();
      } else {
        renderAll();
      }
    };
    tabs.appendChild(b);
  }
  renderAll();
}

init();
