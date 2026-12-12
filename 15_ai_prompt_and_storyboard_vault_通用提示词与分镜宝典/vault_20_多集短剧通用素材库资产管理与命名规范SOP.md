# Vault 20 — 多集短剧通用素材库资产管理与命名规范 SOP
# Multi-Episode Universal Asset Library Taxonomy, Deterministic Naming & NLE Round-Trip SOP

> **定位 / Scope**：当单人创作者或小型团队同时推进 **10–60 集系列 AI 短剧 / 中视频专栏** 时，混乱的文件名（如 `新建文件夹2/最终版_改3_真最终.mp4`）和散落的 LUT、音轨与代理文件会直接拖垮交付效率。本手册完整映射当前资产库的 **17 大标准目录分类体系**，建立**确定性 ID 与版本命名规范、`manifest.json` 资产索引契约**，以及 **剪映 / DaVinci Resolve / Premiere Pro** 跨软件 LUT、分轨音频与低码率代理（Proxy）往返工作流。

---

## 一、17 大核心目录规范分类体系（Canonical 17-Category Repo Taxonomy）

所有新产出素材必须严格归位至对应数字前缀目录，禁止在仓库根目录或桌面随意散放临时文件：

| 目录序号 | 仓库标准目录名 (Exact Canonical Path) | 资产性质与核心用途 | 标准交付格式 |
|---|---|---|---|
| **01** | `01_images_图片素材/` | 通用自然空镜底图、场景底图与透明 UI 贴纸字幕条 | `.png` (sRGB/RGBA), `.jpg` |
| **02** | `02_audio_音频素材/` | 分层音频：`bgm_背景音乐/`、`ambience_自然环境底噪/`、`sfx_高频音效/` | `48kHz WAV` 母带 + `MP3` 预览 |
| **03** | `03_transitions_视频转场/` | 闪白、光效扫过、故障撕裂、叠化遮罩转场视频 | `.mp4` / `.mov` (Alpha/Luma) |
| **04** | `04_animations_动画特效/` | 烟雾、流光、雨雪、颗粒与光学镜头眩光特效层 | `.mp4` / `.mov` (Screen/Alpha) |
| **05** | `05_3d_models_3D模型/` | 建筑器物、几何道具与展台基础 3D 网格资产 | `.glb` / `.obj` / `.stl` |
| **06** | `06_luts_and_templates_调色预设与分镜脚本/` | 60 款 `33×33×33` 电影 `.cube` LUT 与分镜结构文档 | `.cube` + `.md` |
| **07** | `07_showcase_demo_成片样片/` | 全流程声画验收成片与双平台样片基准 | `1080p/4K H.264 .mp4` |
| **08** | `08_broll_videos_动态自然空镜视频/` | 高复用自然、都市、建筑、四季与科幻无缝空镜视频 | `.mp4` (`24/30fps`) |
| **09** | `09_motion_backgrounds_动态循环背景视频/` | 无缝循环纯色渐变、网格光效与科普背景视频床 | `.mp4` (Seamless Loop) |
| **10** | `10_textures_and_mattes_质感底纹与遮罩/` | 胶片灼烧、纸张纹理、水墨遮罩与动态 Luma Matte | `.png` / `.mp4` |
| **11** | `11_motion_graphics_动态包装与片头组件/` | 章节标题卡、进度条、数据条与转场图形包 | `.mov` (Alpha) / `.mp4` |
| **12** | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/` | ASS/SRT 样式模板、字体规范与 NLE 工程预设 | `.ass` / `.json` / `.xml` |
| **13** | `13_3d_turntables_3D模型动态旋转视频/` | 360° 无缝产品/器物旋转展示视频素材 | `.mp4` / `.webm` |
| **14** | `14_vector_svg_and_icons_矢量装饰与图标组件/` | 国风边框、赛博 HUD、科普图标与封面贴纸矢量源 | `.svg` (纯矢量无位图) |
| **15** | `15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典/` | 导演手册 (`vault_01..20.md`)、结构化提示词库与音效表单 | `.md` + `.json` |
| **16** | `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/` | ComfyUI API JSON、NLE 宏脚本与批处理自动化工具 | `.json` / `.py` / `.sh` |
| **17** | `17_html5_webgl_motion_templates_交互式动态视觉模板/` | 浏览器直出 WebGL 着色器转场与动态数据可视化演播室 | `.html` (零外部依赖) |

---

## 二、确定性 ID 与多集短剧文件命名契约（Deterministic Naming Convention）

所有跨集素材、工程文件与渲染输出严格遵循 **下划线分词、前置定宽编号、语义双语后缀、版本号递增** 四大法则，确保任意系统按字母排序即等于严格播放顺序：

### 1. 通用母库资产命名公式
```text
<prefix>_<zero_padded_id>_<短中文语义>_<EnglishPascalOrSnake>[_<关键参数>].<ext>

示例（严格对齐本库实存规范）：
  lut_35_高级灰黑金商务_ExecutiveGreyBlackGold.cube
  bgm_78_知识科普极简律动_铺底版Underbed_128bpm_15s.wav
  amb_68_深夜无人高铁站台远风电流_10s.wav
  sfx_232_干货重点红章盖下重敲_EditorialStampHit.wav
```

### 2. 多集短剧分镜与渲染交付命名公式
```text
<ProjCode>_EP<集号2位>_SC<场号2位>_SH<镜号3位>_<Engine>_<Aspect>_v<版本2位>.<ext>

示例：
  NOIR_EP03_SC02_SH014_H3_9x16_v02.mp4        # 第3集第2场第14镜 MiniMax H3 竖屏第2版
  NOIR_EP03_SC02_SH014_NB_9x16_v01_KF.png     # 对应 Nano Banana Pro 首帧关键帧底图
  NOIR_EP03_MASTER_9x16_14LUFS_v03.mp4        # 第3集完成响度母带校验的发布终版
  NOIR_EP03_STEMS_BGM_v03.wav                 # 第3集独立纯音乐分轨归档（方便换语言或二次剪辑）
```
- **禁用字符红线**：路径与文件名严禁包含空格、`#`、`%`、`&`、`?`、`/`、`\`、全角标点与 `final_final_v2` 类非确定性词汇；版本号一律用 `v01` → `v02` → `v03` 严格单调递增。

---

## 三、`manifest.json` 自动化资产索引与校验机制（Manifest Indexing Contract）

每次向资产库新增批次素材（如新生成 10 条空镜、新入库 20 条音效或新增 Prompt Vault JSON）后，必须执行索引刷新与完整性审计：

1. **核心索引字段标准**：每个入库条目在 `manifest.json` 中至少记录 `id`、`category`、`relative_path`、`size_bytes`、`duration_s`（音视频）、`resolution`（图像/视频）、`sha256_short`（8位校验指纹）与 `tags`。
2. **断链零容忍审计（Zero Broken-Link QA）**：任何 JSON 提示词库或分镜表所引用的 `lut_file`、`amb_file`、`bgm_file`、`sfx_file` 必须能通过脚本在磁盘上 100% 实测解析命中，杜绝仅存在于文档中的“幽灵文件名”。
3. **只读母库隔离（Immutable Library Discipline）**：剪辑工程直接链接母库素材时，**严禁在 NLE 内原地覆写母库源文件**；每部新剧集在外部工作目录建立独立工程包（`Projects/<ProjCode>/01_Edits`, `02_Proxies`, `03_Renders`, `04_Stems`），通过相对引用调用统一母库。

---

## 四、剪映 / DaVinci Resolve / Premiere Pro 往返协作工作流（NLE Round-Trip SOP）

### 1. 4K 素材批处理代理生成（Low-Bitrate Proxy Pipeline）
在轻薄本或高并发剪辑 4K AI 空镜与 ProRes Alpha 特效层时，先批量生成同帧率、同音频通道数的 `960×540` 轻量化代理，剪辑定剪后再一键切换回 4K 原片渲染：

```bash
# 批量为原片生成 960x540 全关键帧低延迟剪辑代理（保留精确时间码与同文件名）
mkdir -p proxies
for f in raw_4k/*.mp4; do
  base=$(basename "$f")
  /opt/homebrew/bin/ffmpeg -y -i "$f" \
    -vf "scale=960:-2" -c:v libx264 -preset veryfast -crf 24 -g 15 -c:a aac -b:a 128k \
    "proxies/$base"
done
```

### 2. 三大 NLE 调色与音频母带往返规范
| 协作环节 | 剪映专业版 (CapCut/JianYing) | DaVinci Resolve Studio | Adobe Premiere Pro |
|---|---|---|---|
| **LUT 一致性** | 导入 `06_luts_.../*.cube` 至“调节→LUT”，全集统一强度 `55%` 并建复合调节层 | 项目设置 Color Science = `DaVinci YRGB`，在独立 Timeline Node 挂 `.cube` | 在调整图层 Lumetri Color → Creative 栏加载 `.cube`，禁止在 Basic 栏重复套用 |
| **四轨分轨导出** | 按 `A1..A4` 分别独奏导出 `48kHz WAV` 分轨，送 FFmpeg 两遍 `loudnorm` | Deliver 页面勾选 `Render one track per channel` 一键输出 4 条独立 Stems | 导出多轨道 WAV 或通过 `OMF / AAF` 交由独立母带管线做 `-14 LUFS` 标准化 |
| **工程交接快照** | 每次重大定剪使用“导出草稿副本”归档为 `EPxx_v02_draft.zip` | 导出 `.drp` 工程文件 + `.xml` 时间线快照，随 `manifest` 同目录留存 | 使用 Project Manager 执行 `Consolidate and Transcode` 打包并保留相对路径 |

> **多集工业化交付终检表**：每集交付前核验 4 项硬指标——① 命名严格符合 `EPxx_MASTER_vXX.mp4`；② 画面零穿帮零乱码；③ 音频满足 `-14.0 ± 0.5 LUFS` 且 True Peak `<= -1.0 dBTP`；④ `4 条独立音频分轨 + 无字幕纯净版（Textless Master）` 同步归档，随时支持跨平台裁切与二次混剪。
