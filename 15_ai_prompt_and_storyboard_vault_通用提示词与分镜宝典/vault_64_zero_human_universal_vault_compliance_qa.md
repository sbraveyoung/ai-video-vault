# Vault 64 — 无人物/无人声通用素材库合规质检标准（BT.709 TV / VP9 Alpha / PCM 48kHz / `ai_meta_validator.py --strict`）
# Universal Zero-Human / Zero-Vocal Asset Vault Compliance & Strict QA Standard

> **定位与合规声明 / Scope & Compliance**：本手册为全素材库（46 个编号类目、数千项跨模态资产）的**最高技术验收与内容合规宪章**。任何新建、扩充、改写或批量生成的媒体资产、工作流、脚本、交互工作室与 Markdown 宝典，在合并入库与刷新全库索引之前，必须 100% 通过本手册规定的 **内容安全红线、五类格式硬编码规范、1:1 侧车元数据严审与四步闭环校验脚本**。

---

## 一、内容安全与零代码绘制红线（Zero-Human & Guardrail Charter）

1. **绝对禁止代码绘制人物与卡通角色（`video-character-guard`）**：
   - 严禁使用 PIL、SVG、HTML Canvas、CSS、Three.js 几何体、Manim、Remotion 或任何程序化绘图代码生成真人、历史人物、五官轮廓、火柴人或卡通/拟人动物角色。
   - 全库通用可复用素材默认强制执行 **`contains_people: false`** 与 **`contains_vocals: false`**（无真人肖像、无口播人声/歌词吟唱），确保全球任意题材项目零肖像权、零声音权冲突自由复用。
2. **零商标侵权与零外部网络依赖**：
   - 严禁在空镜、道具、封面模板、剧本分镜或提示词手册中夹带现实名人姓名、受版权保护的影视/动漫 IP 角色或商业品牌商标；
   - `17_` HTML5/WebGL2 离线工作室严禁任何 `http://` / `https://` 外部 CDN 脚本或网络字体链接（`ai_meta_validator.py --strict` 启用正则 `CDN_RE` 硬拦截，命中即判 `ERROR`）。

---

## 二、五大类媒体资产强制编码与物理测量红线（Codec & Signal Specs）

所有待入库的新增媒体文件必须经 `ffprobe` 与 Python 信号分析脚本测量，逐项达标后方可写入 `<filename>.meta.json`：

| 资产大类 | 强制容器 / 编码 / 像素格式 | 色彩与声学物理硬指标 | 绝对禁止的劣化形态 |
| :--- | :--- | :--- | :--- |
| **标准视频轨 & 黑底滤色层** (`03_`/`04_`/`08_`/`09_`/`13_`/`22_`/`29_`/`30_`/`31_`/`32_`/`34_`/`35_`/`38_`/`39_`/`42_`) | MP4 (`+faststart`) / **H.264 High** / **`yuv420p`** | `colorspace=bt709`, `color_primaries=bt709`, `color_trc=bt709`, **`color_range=tv`**；帧率恒定 CFR (`30.0` 或 `60.0 fps`)；宽高偶数（`1080x1920` / `1920x1080` / `1080x1080`） | 严禁 **`yuvj420p`**（Full Range）、严禁 VFR 可变帧率、严禁缺失 `moov` 前置 (`+faststart`) |
| **真透明 Alpha 动态层** (`04_`/`13_`/`22_`/`24_`/`30_`/`32_`/`35_`/`42_`/`44_`) | WebM / **VP9** / **`yuva420p`** | 使用 `-auto-alt-ref 0` 编码；用 `ffprobe -c:v libvpx-vp9` 实测 `pix_fmt=yuva420p`；透明区 `alpha_min=0`、实心区 `alpha_max>=240` | 严禁漏检透明通道（被默认解码器压成不透明黑底）、严禁半透明脏黑边缘 |
| **无损音频 / 拟音 / 分轨 / IR / 听觉锤** (`02_`/`28_`/`33_`/`36_`/`40_`/`41_`/`45_`) | WAV (**`pcm_s16le`**) 或高码率 MP3 | **`48,000 Hz` Stereo (2 ch)**；直流偏移 `abs(dc_offset) < 1e-3`；真峰值上限 `-1.0..-1.5 dBTP`（零数字削波 `0.0 dBFS`）；`45_` 尾 20ms `<= -90 dB`；循环音轨校验 `loop_seam_delta` | 严禁 `44.1 kHz` 混入、严禁 `0 dBFS` 硬削波方波、严禁首尾未过零咔哒爆音 |
| **透明静图 UI / 封面 / 安全区 / 前景** (`01_`/`20_`/`21_`/`23_`/`34_`/`46_`) | PNG (RGBA 8-bit) | 精准测量并写入 `transparent_viewport_bbox` 或 `text_safe_bbox_px`；`39_` 深度蒙版强制 8-bit 灰度防色带抖动（`unique_luma_levels=256`） | 严禁 RGB 无 Alpha 充当透明层、严禁手工瞎填未实测的坐标框 |
| **文本手册 / JSON 配方 / 工作流** (`15_`/`16_`/`26_`/`31_`/`32_`/`40_`/`43_`) | UTF-8 无 BOM (`.md` / `.json`) | JSON 严格语法有效；凡引用库内磁盘路径必须 **100% 磁盘实存（`0 broken refs`）**；`16_` ComfyUI 工作流零 CUDA 独占节点 | 严禁虚构不存在的文件名、严禁 `file_size_bytes` 与磁盘实际字节数不符 |

---

## 三、1:1 侧车（`.meta.json`）严格 Schema 与零警告准则

`16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py --strict` 对全库每一项资产实施 1:1 刚性审计，必须同时满足 **`errors=0` 与 `warnings=0`**：

- **12 项必填基础键 (`REQUIRED_KEYS`)**：`schema_version`、`asset_id`（全局唯一无碰撞）、`file_name`（精确等于去 `.meta.json` 后的文件名）、`relative_path`（相对库根目录精确 POSIX 路径）、`category`、`asset_type`、`summary_zh`、`summary_en`、`contains_people`、`contains_vocals`、`compositing`（含合法 `mode`）、`measured_tech`。
- **7 项严格审查键 (`STRICT_KEYS` + 片段 + 字节一致性)**：`ai_director_notes_zh`、`when_to_use_zh`、`narrative_role`、`mood_tags`、`scene_tags`、`genre_fit`、`compositing.ffmpeg_snippet` 非空，且 `measured_tech.file_size_bytes == os.path.getsize(asset_path)` 精确到 1 字节！
- **1:1 对等性**：`missing_sidecars = 0` 且 `orphan_sidecars = 0`（严禁孤儿 `.meta.json` 或裸奔无侧车文件）。

---

## 四、新资产入库四步标准化自动化验收命令（Full QA Gate）

每次向 `01_`–`46_` 任意目录新增或修改资产并补齐 `.meta.json` 后，必须在仓库根目录依次执行以下验收管线，**全部命令退出码为 `0` 且 `errors=0, warnings=0`** 才允许宣告任务完成：

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python

# 1. 目标类目极速严格 Schema + 1:1 对等 + 字节数 + 零 CDN 审计
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" \
  --category 15 --strict

# 2. 重建全库毫秒级语义检索索引 (ai_catalog_index.jsonl & ai_tag_router.json)
$PY -B "$ROOT/scripts/build_ai_catalog_index.py"

# 3. 刷新全库总清单与交互预览画廊 (manifest.json)
$PY -B "$ROOT/scripts/build_final_manifest_and_gallery.py"

# 4. 运行全库物理编码与完整性总检脚本
$PY -B "$ROOT/scripts/verify_assets.py"
```

### 一键 `ffprobe` 编码合规抽检脚本（检查 BT.709 TV / VP9 Alpha / 48kHz PCM）

```bash
# 视频 BT.709 TV + yuv420p 检查
/opt/homebrew/bin/ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,profile,pix_fmt,color_space,color_range,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 \
  "08_broll_videos_动态自然空镜视频/broll_01_日照金山云海流光空镜_9x16_6s.mp4"

# 真透明 VP9 WebM 检查（必须前置 -c:v libvpx-vp9）
/opt/homebrew/bin/ffprobe -v error -c:v libvpx-vp9 -select_streams v:0 \
  -show_entries stream=codec_name,pix_fmt,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 \
  "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm"

# 音频 48kHz Stereo PCM 检查
/opt/homebrew/bin/ffprobe -v error -select_streams a:0 \
  -show_entries stream=codec_name,sample_rate,channels,duration \
  -of default=noprint_wrappers=1 \
  "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_01_晶透泛音微光和弦_GlassyHarmonicShimmerChord.wav"
```

---

## 五、交付前终审自查表（Final Sign-Off Checklist）

1. **零误覆盖检查**：核查目标类目原有文件数量、时间戳与内容 100% 完好无损。
2. **零死链检查**：对所有新建 `.md` 与 `.json` 中出现的 `NN_.../...` 路径执行磁盘存在性扫描，`broken_refs == 0`。
3. **临时空间清理**：所有验证阶段写入 `/tmp/` 的临时测试 MP4/WAV/PNG 必须在交付前清理干净，绝不残留大体积垃圾文件。
