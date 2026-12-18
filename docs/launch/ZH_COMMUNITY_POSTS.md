# 中文技术与创作者社区发布文案包

面向五个中文核心社区定制的即发文案与短视频分镜脚本，严格贴合各平台语境、避免营销腔，所有数据均与仓库实测一致。

- 官方网站（内置浏览器本地 `Transformers.js` AI 语义搜索）：
  https://sbraveyoung.github.io/ai-video-vault/
- GitHub 仓库：
  https://github.com/sbraveyoung/ai-video-vault
- Releases（`v1.2.0` 新手体验包 + 40 个 SHA-256 校验分片）：
  https://github.com/sbraveyoung/ai-video-vault/releases

---

## 1. V2EX 创造者 (`/go/create`)

*社区气质：偏好克制、诚实、讲清工程取舍与真实坑点；避免感叹号堆砌与「最强/颠覆」类形容词。*

### 标题
```text
开源了一套 50 大类 5,428 份资产的本地 AI 视频素材库 + 零依赖 MCP 自动剪辑引擎（AI Video Vault）
```

### 正文
```text
前段时间在折腾用 Claude Code / Cursor 驱动 FFmpeg 自动剪片，反复遇到几个非常具体的工程问题：

1. Agent 写 filter_complex 其实挺强，但本地素材目录没有结构化元数据，Agent 只能不断 ls / ffprobe 烧 token，还会猜错透明通道、黑底滤色模式或者字幕安全区。
2. 随便合成出来的视频经常出现 yuvj420p 色域异常、音频响度飘忽不定，或者被抖音/B站界面遮挡字幕。
3. 想要把近 8 GB 素材放进 Git 仓库根本不现实，clone 门槛太高。

于是按「可检索数据库 + 确定性剪辑运行时」的思路整理并开源了 **AI Video Vault（v1.2.0）**：

- 官网（内置浏览器本地 Transformers.js 语义搜素材，不用安装先体验）：
  https://sbraveyoung.github.io/ai-video-vault/
- GitHub：
  https://github.com/sbraveyoung/ai-video-vault

### 核心设计与工程取舍

1. **50 大类零空缺（01_-50_）+ 1:1 `.meta.json` 侧车（10,856 个文件）**
   包含 5,428 份主资产：空镜/B-Roll、12 套四机位多视角场景、16 组同机位昼夜气象对照图（适配 I2V/FL2V）、130 个验证过的 33x33x33 `.cube` LUT、100 个 GLSL ES 3.00 着色器、160 套零 CDN 离线 HTML5/WebGL 动效工作室、40 支原生 yuva420p 真透明转场、300+ 条 48kHz 拟音/音效、46 套 Apple Silicon MPS ComfyUI 工作流与 24 套平台质检规范。
   每份侧车显式标注 `compositing.mode`（24 种）、`mean_luma`、`color_temp`、`visual_cut_peak_sec`、`sync_peak_sec`、`license_tier` 以及 `contains_people` / `contains_vocals`（默认全过滤，且硬性禁止代码画人）。

2. **轻量 Git 克隆（~25 MB）+ 30 秒新手包（~100–140 MB）**
   Git 仓库只保留引擎、MCP 服务、全部 5,428 份侧车、搜索索引及文本类资产（LUT/GLSL/HTML5/ComfyUI JSON）。重型二进制媒体（压缩后 7.29 GB / 解压后 7.68 GB）拆分为 40 个带 SHA-256 与目录树哈希校验的 GitHub Release 分片，解压带 Tar Slip 防护：
   - 30 秒体验：`python3 scripts/fetch_media_shards.py --preset starter --pull`
   - 按需拉单类：`python3 scripts/fetch_media_shards.py --category 41,44 --pull`

3. **零依赖纯标准库 MCP 服务 + 三路本地语义检索**
   - `mcp_server/ai_video_vault_mcp.py` 仅用 Python 3 标准库实现 JSON-RPC 2.0 stdio，提供 10 个工具与 3 个资源，读取路径严格限制在 `AI_VIDEO_VAULT_ROOT` 内，零遥测。
   - 本地离线混合 SVD 检索 `<50ms`；本地独立 `.venv` 热守护 ChromaDB + MiniLM 跨语种检索 `<50ms`；官网支持纯浏览器端 `Transformers.js` 离线语义检索。

4. **广电级渲染、质检与多 NLE 无损交接**
   强制输出 H.264 High `yuv420p` BT.709 TV + 48 kHz `-14 LUFS` EBU R128 成片并写 `.receipt.json` 溯源收据；配套 24 平台预发布质检与视觉防遮挡巡检；支持无损导出剪映草稿（`draft_content.json`）、FCPXML 1.10 与 OpenTimelineIO（`.otio`），方便人工在 NLE 里二次精修。

协议上每个侧车都标注清晰：代码/引擎/着色器/工作流/HTML5 工作室/文档为 MIT；程序化生成的 LUT/音效/转场/SVG/3D 道具为 CC0-1.0；部分 AI 生成静态空镜明确标为 `AI-Generated-NanoBanana3` 便于按需过滤。

欢迎大家拍砖，尤其是 Linux / Windows 跨平台兼容性或 MCP 工具 schema 方面的建议。
```

---

## 2. 掘金 (Juejin) 深度技术解析

### 标题
```text
为什么 AI Agent 写 FFmpeg 总是翻车？我开源了一套 50 大类本地视频资产库 + 零依赖 MCP 剪辑引擎
```

### 建议标签
`MCP` · `AI Agent` · `FFmpeg` · `开源项目` · `Claude Code`

### 正文
```markdown
## 背景：AI 视频剪辑真正的卡点不在模型，在资产契约

过去一年，用 Claude Code、Cursor 或本地 Agent 调 FFmpeg 拼视频的人越来越多，但真正跑进生产流水线往往在四个地方翻车：

1. **目录黑盒**：Agent 面对一堆 `.mp4`/`.wav` 不知道谁是黑底滤色、谁带 Alpha 透明通道、卡点峰值在第几秒，只能狂扫目录消耗上下文。
2. **检索失灵**：搜「雨夜赛博霓虹竖屏无人物」靠文件名根本搜不到；接云端素材 API 又引入鉴权、费用与隐私问题。
3. **成片不可控**：导出 `yuvj420p` 发灰、响度忽大忽小、字幕压到抖音/小红书底部 UI 按钮上。
4. **无法人工接管**：只能出一版死 MP4，剪辑师想进剪映、Final Cut Pro 或 DaVinci Resolve 精修就得重做。

为了彻底解决这四个工程痛点，我开源了 **AI Video Vault（v1.2.0）** —— 一套 100% 本地优先、零遥测的 50 大类视频资产库与自动化剪辑 MCP 引擎。

- 官网在线体验（内置浏览器本地 `Transformers.js` 语义搜素材）：
  https://sbraveyoung.github.io/ai-video-vault/
- GitHub 仓库：
  https://github.com/sbraveyoung/ai-video-vault

---

## 一、核心架构：轻量 Git（~25 MB）+ 40 个 SHA-256 校验分片

全库包含 **50 个连续大类（`01_`–`50_` 零空缺）**、**5,428 份主资产** 与 **5,428 份 1:1 `.meta.json` 侧车**（共 10,856 个文件，解压总计 7.68 GB）。

为了让开发者 30 秒就能跑起来，仓库做了严格分层：

- **Git 仓库本身仅约 `25 MB`**：包含全部 Python 剪辑/质检引擎、零依赖 MCP 服务、5,428 份 `.meta.json` 侧车、SVD 语义索引、130 个 `33x33x33` `.cube` LUT、100 个 GLSL 着色器、160 套零 CDN HTML5/WebGL 动效工作室、46 套 Mac MPS ComfyUI 工作流与 6 套模块化 AI Skills。
- **重型二进制按需拉取（40 个分片，压缩共 `7.29 GB`）**：`scripts/fetch_media_shards.py` 会对每个分片做单文件 SHA-256 + `tree_sha256` 校验，并在解压时拦截 symlink / 绝对路径 / `..` 目录穿越（Tar Slip 防护）。
- **30 秒新手包（`--preset starter`，约 `100–140 MB`）**：一条命令即可跑通检索、渲染、质检与 NLE 工程导出全链路。

```bash
git clone https://github.com/sbraveyoung/ai-video-vault.git
cd ai-video-vault
python3 scripts/fetch_media_shards.py --preset starter --pull
python3 scripts/vault_doctor.py
```

---

## 二、1:1 `.meta.json` 侧车：把素材变成机器可读的剪辑 API

AI Video Vault 的第一条铁律是：**禁止 Agent `glob` 扫盘，禁止 `read_file` 读二进制媒体**。

所有决策全部通过结构化索引与 1:1 `.meta.json` 侧车完成，侧车内强制包含：

- **24 种 `compositing.mode`**：明确区分 `direct_track`、`screen_blend`（`format=gbrp`）、`alpha_over`（VP9 `yuva420p` 强制前置 `-c:v libvpx-vp9`）、`luma_matte`、`lut3d_grade`、`audio_bus`、`convolution_ir_wav` 等。
- **视觉与听觉定量指标**：`mean_luma`、`color_temp`、`visual_cut_peak_sec`（转场视觉峰值秒数）、`sync_peak_sec`（音效瞬态峰值秒数）、`slot_bboxes_px`（多屏槽位像素框）。
- **多机位连续性**：12 套 4 机位空间包（`room_pack_id` / `camera_angle_role` / `sibling_angle_paths`）与 16 组像素级对齐的昼夜/气象对照空镜（`18_`）。
- **安全与许可闸门**：每份文件显式声明 `contains_people`、`contains_vocals`（检索默认全滤）以及 `license_tier`（`MIT-Code-And-Docs` / `CC0-1.0-Procedural` / `AI-Generated-NanoBanana3`）。

---

## 三、三路本地语义检索：离线 SVD + 热守护 ChromaDB + 浏览器端 Transformers.js

| 检索通道 | 适用场景 | 延迟 | 依赖 |
| :--- | :--- | :--- | :--- |
| 离线混合 SVD (`26_/ai_asset_retriever.py`) | 日常 CLI / MCP 高频精确筛选（画幅/亮度/BPM/色温/机位） | `<50ms` | 仅 NumPy + `ai_semantic_index.npz` |
| 热守护神经检索 (`vault_neural_search`) | 中英跨语种意象检索（ChromaDB + MiniLM） | `<50ms`（热态） | 独立 `.venv` + 本地 `127.0.0.1:18920` |
| 浏览器端本地 AI 检索（官网） | 零安装在线浏览并测试跨语种语义搜索 | 纯浏览器本地推理 | WebAssembly / `Transformers.js` |

---

## 四、零依赖 stdlib MCP 服务（10 工具 + 3 资源 + 6 技能）

`mcp_server/ai_video_vault_mcp.py` 仅依赖 Python 3 标准库实现 MCP `2024-11-05` 协议，同时兼容换行分隔 JSON-RPC 与 `Content-Length` 帧头，全部日志隔离在 `stderr`，并通过 `_resolve_confined()` 将读取严格限制在 `AI_VIDEO_VAULT_ROOT` 内。

一条命令接入 Claude Code：

```bash
claude mcp add ai-video-vault \
  -e AI_VIDEO_VAULT_ROOT="$PWD" \
  -- python3 -B "$PWD/mcp_server/ai_video_vault_mcp.py"
```

10 个工具覆盖完整生产闭环：`vault_doctor` → `search_assets` / `vault_neural_search` → `get_asset_sidecar` → `validate_timeline` → `render_timeline` / `compile_voice_timeline` → `run_prepublish_qc` → `export_nle_project` → `run_director_autopilot`。

---

## 五、广电级质检与无损 NLE 交接

- **渲染红线**：强制输出 H.264 High `yuv420p` BT.709 TV `+faststart`，音频 48 kHz Stereo `-14 LUFS` / `-1.5 dBTP`，并写入 `.receipt.json` 溯源收据。
- **预发布质检（`50_`）**：24 套平台规格配置 + 视觉防遮挡巡检，验证字幕与标题不落入抖音/视频号/小红书/B站 UI 遮挡区。
- **多 NLE 无损交接**：`26_/ai_nle_project_exporter.py` 一键导出 **剪映草稿（`draft_content.json`）**、**FCPXML 1.10** 与 **OpenTimelineIO（`.otio`）**，AI 出粗剪，剪辑师无缝接管精修。

欢迎体验并在 GitHub 上提交 LUT、GLSL 着色器、ComfyUI 工作流或跨平台改进 PR！
```

---

## 3. 即刻 (Jike) 独立开发者动态

*配图建议：`preview_hub/overview.png` + 官网浏览器端 AI 语义搜索截图 + `docs/assets/demo_preview.gif`*

```text
把打磨了很久的本地 AI 视频资产库 + MCP 自动剪辑引擎开源了：AI Video Vault v1.2.0

解决一个很具体的痛点：让 Claude Code / Cursor 这类 Agent 剪视频时不再盲猜路径、写坏色域、无从搜素材。

几个硬核指标：
1. 50 大类（01_-50_）、5,428 份资产 + 5,428 份 1:1 .meta.json 侧车（精确写明 24 种合成模式、亮度色温、卡点峰值与许可协议）
2. 零依赖纯标准库 MCP 服务（10 工具 + 3 资源 + 6 技能），100% 本地运行、零遥测
3. 轻量 Git 克隆仅 ~25 MB；30 秒拉取 --preset starter (~100-140 MB) 即可跑通完整出片 + 质检 + 导出剪映/FCPXML/OTIO
4. 官网直接内置了浏览器本地 Transformers.js 语义搜索，不用克隆就能先搜 5,428 份素材

官网在线搜素材：
https://sbraveyoung.github.io/ai-video-vault/

GitHub 仓库：
https://github.com/sbraveyoung/ai-video-vault
```

---

## 4. B站 60 秒实测口播分镜脚本

**底片与素材准备**：主画面以 `ai_video_vault_launch_teaser_16x9_1080p.mp4` 为视觉骨架，穿插 3 段真实录屏（官网浏览器本地 AI 搜索、终端 `fetch_media_shards.py --preset starter` 与 `ai_director_autopilot.py` / `ai_prepublish_qc_gate.py` 实跑、剪映/FCP 导入工程画面）。

### 60 秒分镜表（16:9 1080p，建议语速 ~240 字/分钟）

| 时间段 | 镜头画面（Visual） | 花字 / 屏幕标注 | 口播台词（VO） |
| :--- | :--- | :--- | :--- |
| `00:00–00:06` | `ai_video_vault_launch_teaser_16x9_1080p.mp4` 高能开场快切，叠加「AI 写 FFmpeg 翻车现场」对比字卡 | 50 大类 · 5,428 资产 · 零依赖 MCP | 让 AI 写 FFmpeg 自动剪视频，最容易翻车的不是代码，而是没素材、猜错透明通道、导出还被平台 UI 挡字幕。 |
| `00:06–00:16` | 切至 `preview_hub/overview.png` 缩放推镜，高亮 `01_`–`50_` 分类与一份 `.meta.json` 侧车 JSON 关键字段 | 1:1 `.meta.json` 侧车 · 24 种合成模式 | 我开源了 AI Video Vault：50 个大类、5,428 份本地素材，每一份都带 1:1 的 `.meta.json` 侧车，直接把混合模式、亮度色温、卡点峰值和开源协议写给 AI 看。 |
| `00:16–00:28` | 录屏：打开 GitHub Pages 官网，中文输入「雨夜赛博霓虹竖屏」，展示浏览器本地 `Transformers.js` 瞬间出图 | 官网纯浏览器本地 AI 语义搜 · 零安装 | 不用先下 8 个 G，直接打开官网就能用浏览器本地的 Transformers.js 跨语种搜全部 5,428 份素材；本地还配了低于 50 毫秒的离线 SVD 和热守护 ChromaDB 双路检索。 |
| `00:28–00:40` | 录屏：`docs/assets/demo_preview.gif` 同款终端操作——`git clone`（~25 MB）→ `--preset starter`（~100–140 MB）→ Claude Code 调 MCP 工具 | ~25 MB 轻克隆 · 30 秒 starter 包 · 10 MCP 工具 | Git 仓库本身只有 25 兆，30 秒拉个一百多兆的 starter 包就能直接开跑；零依赖纯标准库 MCP 服务，一条命令直连 Claude Code、Cursor 和 Codex。 |
| `00:40–00:52` | 录屏：`run_prepublish_qc` 26 项全绿 PASS → 打开导出的剪映草稿 / FCPXML 轨道 | BT.709 · -14 LUFS · 剪映/FCPXML/OTIO | 成片强制广电级 BT.709 与 -14 LUFS 响度，自带 24 平台防遮挡质检，还能无损导出剪映、FCPXML 和 OTIO 工程，AI 出粗剪、你直接精修。 |
| `00:52–01:00` | `ai_video_vault_launch_teaser_16x9_1080p.mp4` 结尾定版卡片（MIT + CC0-1.0 标识） | MIT + CC0-1.0 · 链接在置顶评论 | 代码 MIT、程序化素材 CC0，全部本地运行零遥测。仓库和在线体验地址放在置顶评论，三连支持一下开源！ |

### B站标题（60 字以内）
```text
我把 5,428 份视频素材做成 AI 专属开源库！50 大类 + 零依赖 MCP 自动剪辑，还能直接导剪映/FCP
```

### B站简介 & 置顶评论（复制即用）
```text
开源项目：AI Video Vault（v1.2.0）
- 50 大类（01_-50_）、5,428 份资产 + 5,428 份 1:1 .meta.json 侧车（默认无人物、无人声）
- 轻量 Git 克隆仅 ~25 MB，30 秒拉取 --preset starter（~100-140 MB）即可实跑；全量 40 个 SHA-256 分片（7.29 GB）按需拉取
- 零依赖纯 Python 标准库 MCP 服务（10 工具 + 3 资源 + 6 技能），支持 Claude Code / Cursor / Codex / Antigravity
- 支持无损导出剪映草稿、FCPXML 1.10、OpenTimelineIO（.otio）

官网（免安装体验浏览器本地 AI 语义搜素材）：
https://sbraveyoung.github.io/ai-video-vault/

GitHub 开源仓库（MIT + CC0-1.0）：
https://github.com/sbraveyoung/ai-video-vault
```

---

## 5. 小红书图文（3:4）+ 9:16 短视频脚本

### 方案 A：3:4 图文笔记（6 张图结构）

**标题（20 字内高信息密度）**
```text
开源了！5428份本地视频素材+AI自动剪辑库
```

**6 张图内容规划**
1. **封面图（3:4）**：深色剪辑工作室风，`preview_hub/overview.png` 裁剪底图 + 大字「50 大类 5,428 份素材开源」「连 Claude / Cursor 自动剪片 + 导剪映」（避让小红书 3:4 底部安全区）。
2. **图 2（痛点对比）**：普通素材文件夹 vs 1:1 `.meta.json` 侧车（标出透明通道、LUT、音效峰值、安全区、MIT/CC0 协议）。
3. **图 3（免安装体验）**：官网浏览器端本地 AI 语义搜索截图（实测搜「雨夜霓虹」「古风」「财经图表」）。
4. **图 4（剪辑师最爱的直接可用素材）**：130 个 `.cube` LUT + 40 支真透明 WebM 转场 + 300+ 条 48kHz 拟音音效 + 160 套离线 HTML5 动效工具。
5. **图 5（30 秒上手命令卡片）**：`git clone`（~25 MB）+ `--preset starter`（~100–140 MB）+ `vault_doctor.py` 三行极简命令图。
6. **图 6（无损导剪映 / FCP / Resolve + 开源协议）**：展示导出的剪映/FCPXML 轨道图与 MIT / CC0-1.0 清晰分层说明。

**图文正文**
```text
做 AI 视频工作流和日常剪辑的朋友，这套自己整理的开源素材与自动剪辑库（AI Video Vault v1.2.0）终于发出来了！

不卖课、不引流、完全开源免费、100% 本地运行：

✅ 50 个完整分类、5,428 份本地资产（默认无人物、无人声，安全可用）
✅ 剪辑师直接能用：130 个验证过的 .cube 调色 LUT、40 支真透明转场 WebM、300+ 条 48kHz 音效/拟音、160 套离线网页动效生成器、86 套抖音/小红书 3:4/B站封面安全区模板
✅ AI 玩家直接接入：零依赖 Python MCP 服务（10 工具 + 6 技能），接 Claude Code / Cursor / Codex 自动搜素材、剪片、做 -14 LUFS 响度质检
✅ 不锁死成品：一键无损导出剪映草稿、FCPXML 1.10、OTIO，AI 跑粗剪，打开剪映/达芬奇继续精修
✅ 轻量化拉取：Git 克隆才 ~25 MB，30 秒下个 ~100-140 MB 新手包就能试跑，不用一上来下 7 个多 G

GitHub 搜 `sbraveyoung/ai-video-vault` 就能找到，官网打开还能直接免安装用浏览器本地 AI 语义搜全部 5,428 份素材！

#开源项目 #视频剪辑素材 #AI视频 #MCP #ClaudeCode #独立开发 #剪映 #LUT调色
```

### 方案 B：9:16 竖屏短视频脚本（直接复用 `ai_video_vault_launch_teaser_9x16_1080p.mp4`）

- **画面主素材**：`ai_video_vault_launch_teaser_9x16_1080p.mp4`（原生 1080×1920，已按 9:16 安全区与 `-14 LUFS` 渲染）。
- **30 秒精简口播 / 字幕文案**：
  - `00:00–00:05`：开源了一套 5,428 份素材的本地 AI 视频库，还带 MCP 自动剪辑引擎！
  - `00:05–00:13`：50 个分类，130 个 LUT、40 支真透明转场、300 多条拟音、160 个离线网页动效，每份都带结构化元数据。
  - `00:13–00:22`：Git 只要 25 兆，30 秒拉新手包就能跑；接 Claude Code 或 Cursor 自动剪片，还能无损导剪映和 FCP。
  - `00:22–00:30`：代码 MIT，程序化素材 CC0，官网免安装还能用浏览器本地 AI 搜素材，GitHub 搜 `ai-video-vault` 自取！
