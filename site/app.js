(() => {
  "use strict";

  const STORAGE_LANG_KEY = "ai_video_vault_lang_v1";
  const OVERVIEW_FALLBACKS = [
    "./assets/overview.png",
    "../preview_hub/overview.png",
    "https://raw.githubusercontent.com/sbraveyoung/ai-video-vault/master/preview_hub/overview.png",
  ];

  const I18N = {
    en: {
      pageTitle: "AI Video Vault — 50-Category AI-Native Video Asset Library & MCP Engine",
      skipToMain: "Skip to main content",
      navExplorer: "Explorer",
      navPipeline: "Pipeline",
      navShowcase: "Showcase",
      navMcp: "MCP & Agents",
      navQuickStart: "Quick Start",
      btnReleases: "v1.1.0 Releases",
      btnCopy: "Copy",
      btnCopied: "Copied!",
      btnCopyCmd: "Copy Pull Command",
      btnClear: "Clear",
      btnClose: "Close (Esc)",
      heroRailGuard: "ZERO-HUMAN DEFAULT GUARD",
      heroTitle: "Broadcast-Grade Video Asset Vault for AI Agents & Offline Mastering",
      heroLead:
        "50 zero-gap categories (5,428 assets + 1:1 .meta.json sidecars) paired with a zero-dependency 10-tool MCP stdio server, dual hybrid + ChromaDB neural search, turnkey FFmpeg R128 Autopilot Director, and 40 SHA-256 media shards.",
      heroCtaExplore: "Explore 50 Categories & Build Pull Command",
      heroCtaShowcase: "Audit Flagship Rehearsal",
      guardZeroChar: "Zero code-drawn characters",
      guardNoPeople: "Default no_people & no_vocals",
      guardOffline: "100% offline reproducible",
      guardLicense: "MIT Code + CC0 Procedural Media",
      qsTabMcp: "AI Agent / MCP",
      qsTabShards: "Pull Media Shards",
      qsTabAutopilot: "Autopilot Director",
      qsHintMcp: "Pure stdlib JSON-RPC 2.0 stdio server — 10 tools & 3 resources.",
      qsHintShards: "Clone ~25 MB Git repo first, then pull SHA-256 verified binary shards on demand.",
      qsHintAutopilot: "Offline 5-artifact delivery bundle (MP4, R128, QC, NLE handoff, cover).",
      metricCats: "Categories",
      metricAssets: "Primary Assets",
      metricSidecarsSub: "1:1 .meta.json",
      metricTotalFiles: "Total Vault Files",
      metricFilesSub: "Assets + Sidecars",
      metricMcp: "MCP Tools",
      metricMcpSub: "+ 3 Resources · 6 Skills",
      metricShards: "SHA-256 Shards",
      metricShardsSub: "{gb} GB Releases",
      metricClone: "Git Clone",
      metricGitFilesSub: "{files} Git Files",
      expTitle: "50-Category Vault Explorer & Custom Shard Pull Builder",
      expDesc:
        "Search all 50 categories by number, bilingual title, or compositing mode. Toggle any subset or workflow preset to assemble an exact SHA-256 verified pull command.",
      expSearchPlaceholder:
        "Filter by #01–50, title, compositing mode (e.g. alpha_over, audio_bus, 3:4, LUT)...",
      expPresetsLabel: "Quick Presets:",
      expEmptyTitle: "No matching categories found",
      expEmptyDesc: "Try clearing the search query or switching back to All 50 categories.",
      expResetBtn: "Reset Filters",
      loadingCatalog: "Loading live 50-category vault metadata...",
      assetsSuffix: "assets",
      gitIncludedBadge: "Git-included",
      dockZero: "0 selected",
      dockZeroNote: "Click any category or preset above to build a custom shard pull command.",
      dockSelectedFmt: "{sel} selected · {bin} media shards",
      dockAllNote: "All 40 binary shards selected — uses --category all --pull.",
      dockGitOnlyNote: "All selected categories are already included in the lightweight Git clone (0 MB extra download).",
      dockMixedNote: "+ {git} Git-included categories already present in your clone.",
      dockBinaryOnlyNote: "SHA-256 verified download from GitHub Releases v1.1.0.",
      pipeTitle: "50-Category Panorama & 5-Stage Offline Mastering Pipeline",
      pipeDesc:
        "From sub-50ms semantic search to broadcast-compliant MP4 mastering, visual anti-occlusion QC, and multi-NLE handoff — zero external video APIs required.",
      panoramaZoom: "Inspect Full Panorama",
      panoramaCaption:
        "50-category visual asset contact panorama (preview_hub/overview.png) — rendered directly from live vault categories 01_ through 50_.",
      panoramaFallback: "Overview panorama unavailable offline — view preview_hub/overview.png in the repository.",
      pipeScripts: "Scripts / Tools",
      pipeIo: "Input → Output",
      pipeCliLabel: "CLI Invocation",
      showTitle: "End-to-End Autopilot Rehearsal: Midnight Neon",
      showBtnReport: "REHEARSAL_REPORT.md",
      showBtnShard: "cat_07_media.tar.gz",
      showTimelineToggle: "Inspect Real Compiled timeline.edit.json (Douyin 9:16 & WeChat 16:9)",
      showExpandHint: "Expand",
      showCollapseHint: "Collapse",
      showMasterDyTitle: "Flagship 1 — Douyin / Vertical 9:16",
      showMasterDySub: "4-Angle Continuity (room_01 a1→a4) · Suspense Cold Noir",
      showMasterWxTitle: "Flagship 2 — WeChat / Bilibili 16:9",
      showMasterWxSub: "Hybrid Semantic Retrieval + 22_ Alpha Data Overlay",
      showLblLoudness: "Loudness",
      showLblPeak: "True Peak",
      showLblCanvas: "Canvas & Codec",
      showLblBitrate: "Bitrate & Size",
      showLblVisual: "Occlusion / Clip",
      showLblAudit: "Audited Assets",
      showZeroPeople: "0 people · 0 vocals",
      mcpTitle: "AI Agent Ecosystem: 10 MCP Tools, 3 Resources & 6 Domain Skills",
      mcpDesc:
        "Zero-dependency Python JSON-RPC 2.0 stdio server works out of the box with Claude Code, Cursor, Codex, Antigravity, Windsurf, and OpenCode.",
      mcpToolsHeading: "10 MCP Tools (mcp_server/ai_video_vault_mcp.py)",
      mcpSkillsHeading: "6 Modular Production Skills (skills/*/SKILL.md)",
      mcpWarmBadge: "WARM <100ms",
      mcpFlagshipBadge: "FLAGSHIP",
      cfgTabJson: "MCP Client JSON",
      cfgTabInstall: "Global Installer CLI",
      cfgPortableNote:
        "Replace /path/to/ai-video-vault with your local clone path. Set AI_VIDEO_VAULT_ROOT for zero-config discovery across all scripts and MCP calls.",
      archTitle: "Lightweight Git Repository + On-Demand SHA-256 Media Shards",
      archDesc:
        "Clone the complete intelligence layer in seconds without downloading 7+ GB of binary media upfront. Pull only the categories your production needs.",
      archGitTitle: "Code, Sidecars, Indexes & WebGL Studios",
      archRelTitle: "Deterministic Binary Media Packs (SHA-256)",
      archGitItems: [
        "All 5,428 .meta.json semantic sidecars, ai_catalog_index.jsonl, ai_tag_router.json, and 128-dim SVD matrix.",
        "10 Git-included text/code categories: 12_ subtitles, 15_ prompts, 16_ workflows, 17_ 160 offline HTML5/WebGL studios, 25_ shaders, 43_ scripts, 47_ benchmarks, 48_ pacing, 49_ SVGs, 50_ QC specs.",
        "Zero-dependency 10-tool MCP stdio server, 6 modular SKILL.md packs, and showcase rehearsal receipts & NLE handoff files.",
        "Verified in CI: zero heavy binary media tracked in Git (only preview_hub/overview.png allowed).",
      ],
      archRelItems: [
        "40 deterministic per-category .tar.gz archives (cat_01_media.tar.gz .. cat_46_media.tar.gz) totaling 7.29 GB compressed.",
        "Every tarball and every extracted media file is verified against SHA-256 hashes in media_shards_manifest.json.",
        "Safe extraction enforces path-traversal and symlink guards inside scripts/fetch_media_shards.py.",
        "Supports single-category trials (--category 27), preset bundles, or custom mirrors via --base-url.",
      ],
      licenseHeading: "LICENSE TIER DISTRIBUTION (5,428 ASSETS)",
      licenseTag: "MIT CODE + CC0 PROCEDURAL + DOCUMENTED PROVENANCE",
      footerCopy:
        "Open-source 50-category AI-native video asset vault, MCP protocol server, and deterministic FFmpeg mastering toolkit. Code & docs licensed under MIT; procedural assets under CC0-1.0.",
      errLoadData:
        "Failed to load ./data/vault-summary.json. Serve site/ over HTTP (e.g. python3 -m http.server) or run scripts/build_pages_site_data.py.",
    },
    zh: {
      pageTitle: "AI Video Vault — 50 大类 AI 原生视频素材库与 MCP 离线剪辑引擎",
      skipToMain: "跳至主要内容",
      navExplorer: "50 类检索",
      navPipeline: "生产管线",
      navShowcase: "旗舰演练",
      navMcp: "MCP 与技能",
      navQuickStart: "快速上手",
      btnReleases: "v1.1.0 分片下载",
      btnCopy: "复制",
      btnCopied: "已复制",
      btnCopyCmd: "复制拉取命令",
      btnClear: "清空",
      btnClose: "关闭 (Esc)",
      heroRailGuard: "默认零人物 · 零人声安全门禁",
      heroTitle: "面向 AI Agent 与离线广播母带的 50 大类视频资产库",
      heroLead:
        "50 个连续零空缺类目（5,428 项主资产 + 1:1 .meta.json 语义侧车），内置零依赖 10 工具 MCP stdio 服务、双路混合与 ChromaDB 神经检索、一键 FFmpeg R128 导演引擎，以及 40 个 SHA-256 校验媒体分片。",
      heroCtaExplore: "浏览 50 大类 & 生成分片拉取命令",
      heroCtaShowcase: "查看旗舰演练质检报告",
      guardZeroChar: "严禁代码绘制人物与卡通角色",
      guardNoPeople: "默认排除含人物与含人声素材",
      guardOffline: "100% 本地离线可复现",
      guardLicense: "MIT 代码 + CC0 程序化素材",
      qsTabMcp: "AI Agent / MCP",
      qsTabShards: "按需拉取分片",
      qsTabAutopilot: "一键离线导演",
      qsHintMcp: "纯 Python 标准库 JSON-RPC 2.0 stdio 服务——暴露 10 工具与 3 资源。",
      qsHintShards: "先克隆约 25 MB 轻量主仓，再按场景拉取 SHA-256 校验媒体分片。",
      qsHintAutopilot: "零外部生成 API，全本地输出 5 产物平台交付套件（母带/R128/QC/NLE/封面）。",
      metricCats: "资产大类",
      metricAssets: "主资产总数",
      metricSidecarsSub: "1:1 .meta.json 侧车",
      metricTotalFiles: "全库文件总数",
      metricFilesSub: "主资产 + 语义侧车",
      metricMcp: "MCP 工具数",
      metricMcpSub: "+ 3 资源 · 6 技能包",
      metricShards: "SHA-256 分片",
      metricShardsSub: "{gb} GB Releases",
      metricClone: "Git 克隆体积",
      metricGitFilesSub: "{files} Git 跟踪文件",
      expTitle: "50 大类交互式素材浏览器 & 自定义分片拉取构建器",
      expDesc:
        "按编号、中英文名称或合成模式实时检索全部 50 大类；勾选任意类目或场景预设，即刻生成带体积估算与 SHA-256 校验的拉取命令。",
      expSearchPlaceholder:
        "按 01–50 编号、中英文标题或合成模式搜索（如 alpha_over、audio_bus、3:4、LUT）...",
      expPresetsLabel: "场景预设：",
      expEmptyTitle: "未找到匹配的资产大类",
      expEmptyDesc: "请清空关键词或切回「全部 50 类」重新浏览。",
      expResetBtn: "重置筛选",
      loadingCatalog: "正在加载实时 50 大类资产元数据...",
      assetsSuffix: "项资产",
      gitIncludedBadge: "随 Git 克隆",
      dockZero: "已选 0 类",
      dockZeroNote: "勾选上方任意大类或点击场景预设，即可生成精确分片拉取命令。",
      dockSelectedFmt: "已选 {sel} 类 · 含 {bin} 个媒体分片",
      dockAllNote: "已选全部 40 个二进制媒体分片 —— 自动生成 --category all --pull。",
      dockGitOnlyNote: "所选大类均已随轻量 Git 仓库直接检出（无需额外下载媒体分片）。",
      dockMixedNote: "另含 {git} 个已随 Git 检出的代码/文本类目。",
      dockBinaryOnlyNote: "从 GitHub Releases v1.1.0 拉取并执行全量 SHA-256 校验。",
      pipeTitle: "50 大类全景图 & 五阶段全本地离线出片管线",
      pipeDesc:
        "从 <50ms 语义检索到 BT.709 R128 广播级母带、3×3 视觉防遮挡质检与多 NLE 工程无损移交——零外部视频 API 依赖。",
      panoramaZoom: "点击放大查看全景图",
      panoramaCaption:
        "50 大类资产视觉总览图（preview_hub/overview.png）—— 由 01_ 至 50_ 真实库内资产渲染生成。",
      panoramaFallback: "离线环境下未找到总览图 —— 请查看仓库内 preview_hub/overview.png。",
      pipeScripts: "核心脚本 / 工具",
      pipeIo: "输入 → 输出",
      pipeCliLabel: "CLI 调用命令",
      showTitle: "旗舰级全自动离线出片实测：《深夜霓虹·算力暗流》",
      showBtnReport: "演练报告 REHEARSAL_REPORT.md",
      showBtnShard: "下载成片分片 cat_07_media.tar.gz",
      showTimelineToggle: "展开查看真实编译的 timeline.edit.json（抖音 9:16 & 视频号 16:9）",
      showExpandHint: "展开",
      showCollapseHint: "收起",
      showMasterDyTitle: "旗舰母带 1 — 抖音 / 竖屏 9:16",
      showMasterDySub: "room_01 四机位连贯正反打 (a1→a4) · 悬疑冷调黑帮风",
      showMasterWxTitle: "旗舰母带 2 — 视频号 / B站 16:9",
      showMasterWxSub: "混合语义检索 + 22_ 真透明数据图表叠层",
      showLblLoudness: "综合响度",
      showLblPeak: "真峰值",
      showLblCanvas: "画幅与编码",
      showLblBitrate: "码率与体积",
      showLblVisual: "遮挡 / 过曝",
      showLblAudit: "溯源资产审计",
      showZeroPeople: "0 人物 · 0 人声",
      mcpTitle: "AI Agent 生态矩阵：10 MCP 工具 · 3 资源 · 6 模块化技能",
      mcpDesc:
        "零第三方依赖 Python JSON-RPC 2.0 stdio 服务，开箱接入 Claude Code、Cursor、Codex、Antigravity、Windsurf 与 OpenCode。",
      mcpToolsHeading: "10 个 MCP 工具（mcp_server/ai_video_vault_mcp.py）",
      mcpSkillsHeading: "6 套场景化模块化技能包（skills/*/SKILL.md）",
      mcpWarmBadge: "热守护 <100ms",
      mcpFlagshipBadge: "核心能力",
      cfgTabJson: "MCP 客户端 JSON 配置",
      cfgTabInstall: "一键全局安装 CLI",
      cfgPortableNote:
        "将 /path/to/ai-video-vault 替换为你的本地克隆路径；设置 AI_VIDEO_VAULT_ROOT 后所有脚本与 MCP 工具自动识别仓库根路径。",
      archTitle: "轻量 Git 主仓 + 按需 SHA-256 校验媒体分片架构",
      archDesc:
        "数秒克隆完整智能索引、侧车、引擎与 160 套 WebGL 工作室，无需先下载 7+ GB 重媒体；按项目题材按需拉取二进制分片。",
      archGitTitle: "代码、侧车、索引与离线 WebGL 工作室",
      archRelTitle: "确定性 SHA-256 媒体分片包",
      archGitItems: [
        "完整 5,428 份 .meta.json 语义侧车、ai_catalog_index.jsonl、ai_tag_router.json 与 128 维 SVD 矩阵。",
        "10 个纯文本/代码大类直接随 Git 检出：12_ 字幕、15_ 提示词、16_ 工作流、17_ 160 套零 CDN HTML5/WebGL 工作室、25_ 着色器、43_ 剧本、47_ 回归套件、48_ 口播节奏、49_ 动态 SVG、50_ 质检规范。",
        "零依赖 10 工具 MCP stdio 服务、6 套 SKILL.md 技能与旗舰演练溯源凭证 / NLE 工程文件。",
        "CI 强制门禁：严禁重体积二进制媒体进入 Git（仅放行 preview_hub/overview.png）。",
      ],
      archRelItems: [
        "40 个按大类切分的确定性 .tar.gz 压缩包（cat_01_media.tar.gz .. cat_46_media.tar.gz），总压缩体积 7.29 GB。",
        "每个分片压缩包与解压后的每份媒体文件均按 media_shards_manifest.json 执行全量 SHA-256 校验。",
        "scripts/fetch_media_shards.py 内置路径穿越与符号链接安全校验，确保安全落盘。",
        "支持单类目快速试用（--category 27）、场景预设组合，以及 --base-url 自定义离线镜像。",
      ],
      licenseHeading: "资产授权分层分布（5,428 项主资产）",
      licenseTag: "MIT 代码文档 + CC0 程序化素材 + 溯源标注",
      footerCopy:
        "开源 50 大类 AI 原生视频创作资产库、MCP 协议服务与确定性 FFmpeg 广播母带工具链。代码与文档采用 MIT 协议，程序化素材采用 CC0-1.0 协议。",
      errLoadData:
        "未能加载 ./data/vault-summary.json。请通过 HTTP 服务预览 site/ 目录（如 python3 -m http.server），或先执行 scripts/build_pages_site_data.py。",
    },
  };

  const QUICKSTART_TABS = {
    mcp: {
      hintKey: "qsHintMcp",
      code: `# 1. Clone lightweight repo (~25 MB, all 5,428 sidecars & MCP server)
git clone https://github.com/sbraveyoung/ai-video-vault.git
cd ai-video-vault

# 2. Verify environment & run 10-tool MCP protocol self-test
python3 scripts/vault_doctor.py
python3 mcp_server/test_mcp_stdio.py

# 3. Launch pure-stdlib MCP stdio server
AI_VIDEO_VAULT_ROOT="$(pwd)" python3 -B mcp_server/ai_video_vault_mcp.py`,
    },
    shards: {
      hintKey: "qsHintShards",
      code: `# Inspect all 50 categories & 40 SHA-256 media shards
python3 scripts/fetch_media_shards.py --list

# Quick trial: pull single clue-insert category (~77 MB)
python3 scripts/fetch_media_shards.py --category 27 --pull

# Pull a targeted multi-category pack & verify SHA-256
python3 scripts/fetch_media_shards.py --category 01,02,03,08 --pull
python3 scripts/fetch_media_shards.py --category 01,02,03,08 --verify`,
    },
    autopilot: {
      hintKey: "qsHintAutopilot",
      code: `# Dry-run offline Director Autopilot (zero external APIs)
python3 -B 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_director_autopilot.py \\
  --platform douyin_9x16 \\
  --room-pack room_01 \\
  --genre suspense \\
  --title "Midnight Neon" \\
  --out-dir /tmp/vault_autopilot_out \\
  --dry-run`,
    },
  };

  const PIPELINE_STAGES = [
    {
      num: "01",
      kpi: "< 50ms / < 100ms",
      name_en: "Dual Semantic + ChromaDB",
      name_zh: "双路语义与神经检索",
      summary_en:
        "Query 5,428 assets without globbing binaries: exact tags + 238 synonym clusters + 128-dim offline SVD (<50ms), or warm ChromaDB multilingual MiniLM neural vectors (<100ms) with default no_people & no_vocals filters.",
      summary_zh:
        "严禁扫盘与读二进制：精确词项 + 238 词簇 + 128 维离线 SVD 混合检索（<50ms），或通过 18920 热守护调用 ChromaDB 多语言 MiniLM 跨语言神经检索（<100ms），默认排除人物与人声。",
      scripts: "26_/ai_asset_retriever.py · scripts/chroma_search.py · MCP search_assets / vault_neural_search",
      io_en: "ZH/EN Query + aspect / luma / color_temp / room_pack → Ranked asset IDs & .meta.json",
      io_zh: "中英语义词 + 画幅/亮度/色温/四机位 → 排序资产 ID 与精简侧车契约",
      cli: `python3 -B 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_asset_retriever.py \\
  --query "rainy neon night" --aspect 9:16 --luma-max 120 --top-k 6`,
    },
    {
      num: "02",
      kpi: "5-Artifact Kit",
      name_en: "Autopilot Director",
      name_zh: "一键离线导演编排",
      summary_en:
        "Compiles a script, prompt, room_pack, or voiceover into a complete validated timeline.edit.json + safe-zone subtitles.ass + platform cover for douyin_9x16, xiaohongshu_3x4, wechat_16x9, or bilibili_16x9.",
      summary_zh:
        "将分镜脚本、提示词、四机位套图或配音自动编排为可执行 timeline.edit.json、安全区 subtitles.ass 字幕与平台封面，原生支持抖音 9:16、小红书 3:4、视频号与 B站 16:9。",
      scripts: "26_/ai_director_autopilot.py · 26_/voice_to_timeline_compiler.py · MCP run_director_autopilot",
      io_en: "Script / Room Pack / Prompt → timeline.edit.json + subtitles.ass + bundle_manifest.json",
      io_zh: "脚本 / 四机位 / 提示词 → timeline.edit.json + subtitles.ass + 总清单",
      cli: `python3 -B 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_director_autopilot.py \\
  --platform douyin_9x16 --room-pack room_01 --genre suspense \\
  --script examples/showcase_rehearsal_v1/script_brief.md \\
  --title "深夜霓虹·算力暗流" --out-dir /tmp/autopilot_out`,
    },
    {
      num: "03",
      kpi: "BT.709 · -14 LUFS",
      name_en: "FFmpeg R128 Master",
      name_zh: "FFmpeg R128 广播母带",
      summary_en:
        "Deterministic FFmpeg graph: H.264 High yuv420p BT.709 TV +faststart, libvpx-vp9 true-alpha WebM compositing, gbrp screen blends, two-pass EBU R128 loudness mastering (-14/-16 LUFS, -c:v copy), and SHA-256 .receipt.json provenance.",
      summary_zh:
        "确定性 FFmpeg 渲染管线：H.264 High yuv420p BT.709 TV +faststart、libvpx-vp9 真透明叠加、gbrp 滤色混合、双遍 EBU R128 响度母带（-c:v copy 零重编码）并签发 .receipt.json 溯源凭证。",
      scripts: "26_/ai_timeline_renderer.py · 16_/tools/auto_episode_loudness_master_r128.py · MCP render_timeline",
      io_en: "timeline.edit.json → final_master.mp4 + final_master.mp4.receipt.json",
      io_zh: "timeline.edit.json → final_master.mp4 + SHA-256 溯源凭证 .receipt.json",
      cli: `python3 -B 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py \\
  examples/showcase_rehearsal_v1/douyin_9x16/timeline.edit.json \\
  --out /tmp/final_master.mp4 --inspect-frames`,
    },
    {
      num: "04",
      kpi: "30 Checks · 0 FAIL",
      name_en: "3×3 Anti-Occlusion QC",
      name_zh: "3×3 视觉防遮挡质检",
      summary_en:
        "Audits every master against 24 platform delivery profiles: moov-before-mdat faststart, bitrate bounds, first-3s black/silence scan, EBU R128 loudness, plus 3×3 contact-sheet highlight clipping, luma continuity, and UI safe-zone anti-occlusion.",
      summary_zh:
        "对照 24 套主流平台交付规格执行 30 项深度质检：+faststart 原子顺序、码率、前 3 秒黑帧/静音扫描、R128 响度，以及 3×3 视觉联系表的高光过曝、镜间亮度连贯与 UI 安全区防遮挡校验。",
      scripts: "50_/ai_prepublish_qc_gate.py · 50_/ai_visual_frame_inspector.py · MCP run_prepublish_qc",
      io_en: "final_master.mp4 + pub_profile_*.json → qc_report.json + visual_contact_sheet.png",
      io_zh: "final_master.mp4 + 平台规格 JSON → qc_report.json + 3×3 视觉联系表",
      cli: `python3 -B 50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_prepublish_qc_gate.py \\
  /tmp/final_master.mp4 --deep --visual-inspect \\
  --profile 50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json`,
    },
    {
      num: "05",
      kpi: "3 NLE Formats",
      name_en: "Jianying / FCPXML / OTIO",
      name_zh: "多 NLE 无损工程移交",
      summary_en:
        "Exports lightweight, editable multi-track project files for human finishers — Jianying/CapCut drafts (draft_content.json), Final Cut Pro / DaVinci Resolve FCPXML 1.10, and Pixar OpenTimelineIO (.otio) with zero media duplication.",
      summary_zh:
        "一键导出轻量多轨工程供剪辑师二次精剪：剪映/CapCut 草稿（draft_content.json）、Final Cut Pro / 达芬奇 FCPXML 1.10 与 OpenTimelineIO (.otio)，零媒体副本冗余。",
      scripts: "26_/ai_nle_project_exporter.py · 16_/tools/auto_jianying_draft_builder.py · MCP export_nle_project",
      io_en: "timeline.edit.json → jianying_draft/ + *.fcpxml + *.otio",
      io_zh: "timeline.edit.json → 剪映草稿目录 + *.fcpxml + *.otio",
      cli: `python3 -B 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_nle_project_exporter.py \\
  examples/showcase_rehearsal_v1/douyin_9x16/timeline.edit.json \\
  --format all --out-dir /tmp/nle_handoff`,
    },
  ];

  const MCP_CONFIG_SNIPPETS = {
    json: `{
  "mcpServers": {
    "ai-video-vault": {
      "command": "python3",
      "args": [
        "-B",
        "/path/to/ai-video-vault/mcp_server/ai_video_vault_mcp.py"
      ],
      "env": {
        "AI_VIDEO_VAULT_ROOT": "/path/to/ai-video-vault"
      }
    }
  }
}`,
    install: `# Verify local clone & register skills + MCP configs cleanly
python3 scripts/vault_doctor.py
python3 scripts/install_global_integration.py --verify

# Optional: launch local Range-206 media & ChromaDB preview hub
python3 preview_hub/server.py`,
  };

  const state = {
    lang: "en",
    data: null,
    qsTab: "mcp",
    cfgTab: "json",
    activeDomain: "all",
    searchQuery: "",
    selectedCats: new Set(),
    activePreset: null,
    activePipeStage: 0,
    activeTimeline: "douyin_9x16",
    overviewIdx: 0,
  };

  function $(id) {
    return document.getElementById(id);
  }

  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function t(key, vars = null) {
    const dict = I18N[state.lang] || I18N.en;
    let str = dict[key] ?? I18N.en[key] ?? key;
    if (vars && typeof str === "string") {
      for (const [k, v] of Object.entries(vars)) {
        str = str.replaceAll(`{${k}}`, String(v));
      }
    }
    return str;
  }

  function fmtBytes(bytes) {
    const n = Number(bytes || 0);
    if (n <= 0) return "0 MB";
    if (n >= 1024 ** 3) return `${(n / 1024 ** 3).toFixed(2)} GB`;
    if (n >= 1024 ** 2) return `${(n / 1024 ** 2).toFixed(1)} MB`;
    if (n >= 1024) return `${(n / 1024).toFixed(0)} KB`;
    return `${n} B`;
  }

  function fmtNum(n) {
    return Number(n || 0).toLocaleString("en-US");
  }

  function detectInitialLang() {
    const params = new URLSearchParams(window.location.search);
    const paramLang = (params.get("lang") || "").toLowerCase();
    if (paramLang === "zh" || paramLang === "en") return paramLang;
    try {
      const saved = localStorage.getItem(STORAGE_LANG_KEY);
      if (saved === "zh" || saved === "en") return saved;
    } catch {
      // ignore storage errors in restricted contexts
    }
    const navLang = (navigator.language || "").toLowerCase();
    return navLang.startsWith("zh") ? "zh" : "en";
  }

  function setLang(lang, persist = true) {
    state.lang = lang === "zh" ? "zh" : "en";
    document.documentElement.lang = state.lang === "zh" ? "zh-CN" : "en";
    document.title = t("pageTitle");

    if (persist) {
      try {
        localStorage.setItem(STORAGE_LANG_KEY, state.lang);
      } catch {
        // ignore
      }
      const url = new URL(window.location.href);
      url.searchParams.set("lang", state.lang);
      window.history.replaceState({}, "", url.toString());
    }

    document.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.dataset.lang === state.lang));
    });

    applyStaticI18n();
    renderAllDynamic();
  }

  function applyStaticI18n() {
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (key && typeof t(key) === "string") {
        el.textContent = t(key);
      }
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const key = el.getAttribute("data-i18n-placeholder");
      if (key) el.setAttribute("placeholder", t(key));
    });
    updateTimelineSummaryHint();
  }

  function renderQuickStart() {
    const spec = QUICKSTART_TABS[state.qsTab] || QUICKSTART_TABS.mcp;
    $("qs-code").textContent = spec.code;
    $("qs-hint").textContent = t(spec.hintKey);
    document.querySelectorAll("[data-qs-tab]").forEach((btn) => {
      const active = btn.dataset.qsTab === state.qsTab;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", String(active));
    });
  }

  function renderTelemetry() {
    if (!state.data) return;
    const m = state.data.metrics;
    const tbGb = (m.tarball_total_bytes / 1024 ** 3).toFixed(2);
    $("m-categories").textContent = String(m.categories);
    $("m-assets").textContent = fmtNum(m.primary_assets);
    $("m-total-files").textContent = fmtNum(m.total_vault_files);
    $("m-mcp").textContent = String(m.mcp_tools);
    $("m-shards").textContent = String(m.media_shards);
    $("m-shards-gb").textContent = t("metricShardsSub", { gb: tbGb });
    $("m-clone").textContent = `~${m.git_clone_approx_mb} MB`;
    $("m-git-files").textContent = t("metricGitFilesSub", { files: fmtNum(m.git_tracked_files) });

    $("arch-git-size").textContent = `~${m.git_clone_approx_mb} MB · ${fmtNum(m.git_tracked_files)} files`;
    $("arch-rel-size").textContent = `${m.media_shards} .tar.gz shards · ${tbGb} GB`;
  }

  function renderPresets() {
    if (!state.data) return;
    const wrap = $("preset-buttons");
    wrap.innerHTML = state.data.presets
      .map((p) => {
        const label = state.lang === "zh" ? p.label_zh : p.label_en;
        const active = state.activePreset === p.id ? " is-active" : "";
        return `<button type="button" class="preset-btn${active}" data-preset="${escapeHtml(p.id)}">${escapeHtml(label)}</button>`;
      })
      .join("");
  }

  function renderDomainChips() {
    if (!state.data) return;
    const counts = { all: state.data.categories.length };
    for (const c of state.data.categories) {
      counts[c.domain] = (counts[c.domain] || 0) + 1;
    }
    $("domain-chips").innerHTML = state.data.domains
      .map((d) => {
        const label = state.lang === "zh" ? d.label_zh : d.label_en;
        const active = state.activeDomain === d.id ? " is-active" : "";
        const cnt = counts[d.id] || 0;
        return `<button type="button" class="domain-chip${active}" data-domain="${escapeHtml(d.id)}" aria-pressed="${state.activeDomain === d.id}">
          <span>${escapeHtml(label)}</span>
          <span class="domain-chip-count">${cnt}</span>
        </button>`;
      })
      .join("");
  }

  function getFilteredCategories() {
    if (!state.data) return [];
    const q = state.searchQuery.trim().toLowerCase();
    return state.data.categories.filter((c) => {
      if (state.activeDomain !== "all" && c.domain !== state.activeDomain) {
        return false;
      }
      if (!q) return true;
      const hay = [
        c.num,
        c.dir,
        c.title_en,
        c.title_zh,
        c.desc_en,
        c.desc_zh,
        c.primary_mode,
        ...(c.compositing_modes || []),
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }

  function renderCategories() {
    if (!state.data) return;
    const list = getFilteredCategories();
    const grid = $("cat-grid");
    const empty = $("cat-empty");
    $("cat-count-label").textContent = `${list.length} / ${state.data.categories.length}`;

    if (list.length === 0) {
      grid.innerHTML = "";
      grid.hidden = true;
      empty.hidden = false;
      return;
    }

    grid.hidden = false;
    empty.hidden = true;
    const isZh = state.lang === "zh";

    grid.innerHTML = list
      .map((c) => {
        const selected = state.selectedCats.has(c.num);
        const title = isZh ? c.title_zh : c.title_en;
        const desc = isZh ? c.desc_zh : c.desc_en;
        const shardHtml = c.has_binary_media
          ? `<span class="shard-pill shard-pill-binary mono">${escapeHtml(fmtBytes(c.tarball_bytes))}</span>`
          : `<span class="shard-pill shard-pill-git mono">${escapeHtml(t("gitIncludedBadge"))}</span>`;
        return `<div class="cat-row${selected ? " is-selected" : ""}" data-cat-num="${escapeHtml(c.num)}" role="button" tabindex="0" aria-pressed="${selected}">
          <input type="checkbox" class="cat-check" data-cat-check="${escapeHtml(c.num)}" ${selected ? "checked" : ""} aria-label="Select category ${escapeHtml(c.num)} ${escapeHtml(title)}">
          <span class="cat-num mono">${escapeHtml(c.num)}</span>
          <div class="cat-body">
            <div class="cat-title-line">
              <span class="cat-title">${escapeHtml(title)}</span>
            </div>
            <p class="cat-desc">${escapeHtml(desc)}</p>
            <div class="cat-meta-line">
              <span class="mode-pill mono">${escapeHtml(c.primary_mode)}</span>
              <span class="cat-dir-hint mono" title="${escapeHtml(c.dir)}">${escapeHtml(c.dir)}</span>
            </div>
          </div>
          <div class="cat-right">
            <span class="cat-assets mono">${fmtNum(c.asset_count)} ${escapeHtml(t("assetsSuffix"))}</span>
            ${shardHtml}
          </div>
        </div>`;
      })
      .join("");
  }

  function renderShardDock() {
    if (!state.data) return;
    const allMediaNums = state.data.categories.filter((c) => c.has_binary_media).map((c) => c.num);
    const byNum = new Map(state.data.categories.map((c) => [c.num, c]));
    const selected = [...state.selectedCats].sort();

    if (selected.length === 0) {
      $("dock-count").textContent = t("dockZero");
      $("dock-size").textContent = "0 MB";
      $("dock-note").textContent = t("dockZeroNote");
      $("dock-cmd").textContent = "python3 scripts/fetch_media_shards.py --list";
      return;
    }

    const binarySelected = [];
    let gitOnlyCount = 0;
    let totalBytes = 0;

    for (const num of selected) {
      const c = byNum.get(num);
      if (!c) continue;
      if (c.has_binary_media) {
        binarySelected.push(num);
        totalBytes += Number(c.tarball_bytes || 0);
      } else {
        gitOnlyCount += 1;
      }
    }

    $("dock-count").textContent = t("dockSelectedFmt", {
      sel: selected.length,
      bin: binarySelected.length,
    });
    $("dock-size").textContent = fmtBytes(totalBytes);

    if (binarySelected.length === 0) {
      $("dock-note").textContent = t("dockGitOnlyNote");
      $("dock-cmd").textContent =
        "# Selected categories are already included in git clone (no binary tarball download required)\npython3 scripts/vault_doctor.py";
      return;
    }

    const isAllMedia = binarySelected.length === allMediaNums.length;
    if (isAllMedia) {
      $("dock-note").textContent = t("dockAllNote");
      $("dock-cmd").textContent = "python3 scripts/fetch_media_shards.py --category all --pull";
      return;
    }

    $("dock-note").textContent =
      gitOnlyCount > 0 ? t("dockMixedNote", { git: gitOnlyCount }) : t("dockBinaryOnlyNote");
    $("dock-cmd").textContent = `python3 scripts/fetch_media_shards.py --category ${binarySelected.join(",")} --pull`;
  }

  function renderPipeline() {
    const isZh = state.lang === "zh";
    $("pipeline-steps").innerHTML = PIPELINE_STAGES.map((s, idx) => {
      const active = idx === state.activePipeStage;
      return `<button type="button" class="pipe-step${active ? " is-active" : ""}" role="tab" aria-selected="${active}" data-pipe-idx="${idx}">
        <span class="pipe-step-idx mono">STAGE ${s.num}</span>
        <span class="pipe-step-name">${escapeHtml(isZh ? s.name_zh : s.name_en)}</span>
        <span class="pipe-step-kpi mono">${escapeHtml(s.kpi)}</span>
      </button>`;
    }).join("");

    const cur = PIPELINE_STAGES[state.activePipeStage] || PIPELINE_STAGES[0];
    $("pipe-num").textContent = `STAGE ${cur.num}`;
    $("pipe-stage-title").textContent = isZh ? cur.name_zh : cur.name_en;
    $("pipe-stage-summary").textContent = isZh ? cur.summary_zh : cur.summary_en;
    $("pipe-stage-scripts").textContent = cur.scripts;
    $("pipe-stage-io").textContent = isZh ? cur.io_zh : cur.io_en;
    $("pipe-stage-cli").textContent = cur.cli;
  }

  function renderShowcase() {
    if (!state.data) return;
    const sc = state.data.showcase;
    $("link-rehearsal-report").href = sc.report_url;
    $("link-demo-shard").href = sc.demo_shard_url;

    $("rehearsal-grid").innerHTML = sc.masters
      .map((m) => {
        const isDy = m.platform_id === "douyin_9x16";
        const title = isDy ? t("showMasterDyTitle") : t("showMasterWxTitle");
        const sub = isDy ? t("showMasterDySub") : t("showMasterWxSub");
        return `<article class="master-panel">
          <div class="master-head">
            <div>
              <h3 class="master-title">${escapeHtml(title)}</h3>
              <p class="master-subtitle">${escapeHtml(sub)}</p>
            </div>
            <span class="qc-badge mono">${escapeHtml(m.verdict)} · ${m.pass_count} PASS / ${m.fail_count} FAIL</span>
          </div>
          <div class="master-metrics">
            <div class="master-metric">
              <span class="master-metric-label">${escapeHtml(t("showLblLoudness"))}</span>
              <span class="master-metric-val mono">${m.integrated_lufs.toFixed(1)} LUFS</span>
              <span class="master-metric-sub mono">LRA ${m.lra_lu.toFixed(1)} LU</span>
            </div>
            <div class="master-metric">
              <span class="master-metric-label">${escapeHtml(t("showLblPeak"))}</span>
              <span class="master-metric-val mono">${m.true_peak_dbtp.toFixed(1)} dBTP</span>
              <span class="master-metric-sub mono">ceiling ≤ -1.5 dBTP</span>
            </div>
            <div class="master-metric">
              <span class="master-metric-label">${escapeHtml(t("showLblCanvas"))}</span>
              <span class="master-metric-val mono">${m.width}×${m.height}</span>
              <span class="master-metric-sub mono">${m.fps}fps · ${escapeHtml(m.pix_fmt)}</span>
            </div>
            <div class="master-metric">
              <span class="master-metric-label">${escapeHtml(t("showLblBitrate"))}</span>
              <span class="master-metric-val mono">${fmtNum(m.video_kbps)} kbps</span>
              <span class="master-metric-sub mono">${m.file_size_mb} MB · ${m.duration_sec.toFixed(0)}s</span>
            </div>
            <div class="master-metric">
              <span class="master-metric-label">${escapeHtml(t("showLblVisual"))}</span>
              <span class="master-metric-val mono">${m.occlusion_issues} occlusion</span>
              <span class="master-metric-sub mono">${m.max_clip_pct}% clip · ΔY ${m.max_delta_luma}</span>
            </div>
            <div class="master-metric">
              <span class="master-metric-label">${escapeHtml(t("showLblAudit"))}</span>
              <span class="master-metric-val mono">${m.assets_audited} verified</span>
              <span class="master-metric-sub mono">${escapeHtml(t("showZeroPeople"))}</span>
            </div>
          </div>
          <div class="master-foot mono">
            <span class="master-file">${escapeHtml(m.demo_file)}</span>
            <span>LRA ${m.lra_lu.toFixed(1)} LU · SHA ${escapeHtml(m.output_sha256_prefix)}</span>
          </div>
        </article>`;
      })
      .join("");

    renderTimelineViewer();
  }

  function renderTimelineViewer() {
    if (!state.data) return;
    const tl = state.data.showcase.timelines[state.activeTimeline];
    $("tl-code").textContent = JSON.stringify(tl, null, 2);
    document.querySelectorAll("[data-tl]").forEach((btn) => {
      const active = btn.dataset.tl === state.activeTimeline;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", String(active));
    });
  }

  function updateTimelineSummaryHint() {
    const drawer = $("timeline-drawer");
    const hint = drawer?.querySelector(".timeline-summary-hint");
    if (hint) {
      hint.textContent = drawer.open ? t("showCollapseHint") : t("showExpandHint");
    }
  }

  function renderMcpAndSkills() {
    if (!state.data) return;
    const isZh = state.lang === "zh";
    const repoUrl = state.data.repo_url;

    $("mcp-tool-grid").innerHTML = state.data.mcp.tools
      .map((tool) => {
        const desc = isZh ? tool.desc_zh : tool.desc_en;
        let badge = "";
        if (tool.name === "vault_neural_search") {
          badge = `<span class="mcp-tool-badge mono">${escapeHtml(t("mcpWarmBadge"))}</span>`;
        } else if (tool.highlight) {
          badge = `<span class="mcp-tool-badge mono">${escapeHtml(t("mcpFlagshipBadge"))}</span>`;
        }
        const paramsStr = tool.params.length ? `params: ${tool.params.join(", ")}${tool.param_count > tool.params.length ? ", ..." : ""}` : "params: none";
        return `<div class="mcp-tool-row">
          <div class="mcp-tool-head">
            <span class="mcp-tool-name mono">${escapeHtml(tool.name)}</span>
            ${badge}
          </div>
          <p class="mcp-tool-desc">${escapeHtml(desc)}</p>
          <span class="mcp-tool-params mono">${escapeHtml(paramsStr)}</span>
        </div>`;
      })
      .join("");

    $("mcp-resources").innerHTML = state.data.mcp.resources
      .map(
        (r) => `<div class="resource-cell">
        <span class="resource-uri mono">${escapeHtml(r.uri)}</span>
        <span class="resource-file mono">${escapeHtml(r.file)} · ${escapeHtml(r.mime_type)}</span>
      </div>`
      )
      .join("");

    $("skills-list").innerHTML = state.data.skills
      .map((s) => {
        const title = isZh ? s.title_zh : s.title_en;
        const desc = isZh ? s.desc_zh : s.desc_en;
        const url = `${repoUrl}/blob/master/${s.path}`;
        return `<div class="skill-row">
          <div class="skill-row-head">
            <a class="skill-slug mono" href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(s.id)}</a>
            <span class="skill-cats mono">${escapeHtml(title)} · [${escapeHtml(s.categories)}]</span>
          </div>
          <p class="skill-desc">${escapeHtml(desc)}</p>
        </div>`;
      })
      .join("");

    renderConfigSnippet();
  }

  function renderConfigSnippet() {
    $("cfg-code").textContent = MCP_CONFIG_SNIPPETS[state.cfgTab] || MCP_CONFIG_SNIPPETS.json;
    document.querySelectorAll("[data-cfg-tab]").forEach((btn) => {
      const active = btn.dataset.cfgTab === state.cfgTab;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", String(active));
    });
  }

  function renderArchitecture() {
    const dict = I18N[state.lang] || I18N.en;
    $("arch-git-list").innerHTML = dict.archGitItems.map((it) => `<li>${escapeHtml(it)}</li>`).join("");
    $("arch-rel-list").innerHTML = dict.archRelItems.map((it) => `<li>${escapeHtml(it)}</li>`).join("");

    if (!state.data) return;
    const tiers = state.data.metrics.license_tiers || {};
    $("license-metrics").innerHTML = Object.entries(tiers)
      .map(
        ([k, v]) => `<div class="license-cell">
        <span class="license-name mono">${escapeHtml(k)}</span>
        <span class="license-val mono">${fmtNum(v)}</span>
      </div>`
      )
      .join("");
  }

  function renderAllDynamic() {
    renderQuickStart();
    renderTelemetry();
    renderPresets();
    renderDomainChips();
    renderCategories();
    renderShardDock();
    renderPipeline();
    renderShowcase();
    renderMcpAndSkills();
    renderArchitecture();
  }

  async function copyText(text, btn) {
    let ok = false;
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        ok = true;
      } catch {
        ok = false;
      }
    }
    if (!ok) {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try {
        ok = document.execCommand("copy");
      } catch {
        ok = false;
      }
      document.body.removeChild(ta);
    }

    if (ok && btn) {
      const lbl = btn.querySelector(".copy-label");
      const origKey = lbl?.getAttribute("data-i18n") || "btnCopy";
      btn.classList.add("is-copied");
      if (lbl) lbl.textContent = t("btnCopied");
      $("a11y-announce").textContent = t("btnCopied");
      clearTimeout(btn._copyTimer);
      btn._copyTimer = setTimeout(() => {
        btn.classList.remove("is-copied");
        if (lbl) lbl.textContent = t(origKey);
      }, 1800);
    }
  }

  function setupPanoramaFallback() {
    const img = $("panorama-img");
    const btn = $("panorama-btn");
    const lb = $("lightbox");
    const lbImg = $("lightbox-img");

    img.addEventListener("error", () => {
      state.overviewIdx += 1;
      if (state.overviewIdx < OVERVIEW_FALLBACKS.length) {
        img.src = OVERVIEW_FALLBACKS[state.overviewIdx];
      } else {
        btn.disabled = true;
        btn.innerHTML = `<div class="panorama-fallback">${escapeHtml(t("panoramaFallback"))}</div>`;
      }
    });

    btn.addEventListener("click", () => {
      if (btn.disabled) return;
      lbImg.src = img.currentSrc || img.src;
      lb.hidden = false;
      $("lightbox-close").focus();
    });

    const closeLb = () => {
      if (!lb.hidden) {
        lb.hidden = true;
        btn.focus();
      }
    };

    $("lightbox-close").addEventListener("click", closeLb);
    $("lightbox-backdrop").addEventListener("click", closeLb);
    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape") closeLb();
    });
  }

  function toggleCategory(num) {
    state.activePreset = null;
    if (state.selectedCats.has(num)) {
      state.selectedCats.delete(num);
    } else {
      state.selectedCats.add(num);
    }
    renderPresets();
    renderCategories();
    renderShardDock();
  }

  function applyPreset(presetId) {
    if (!state.data) return;
    const preset = state.data.presets.find((p) => p.id === presetId);
    if (!preset) return;
    state.activePreset = preset.id;
    state.selectedCats.clear();
    if (preset.categories === "all") {
      for (const c of state.data.categories) {
        if (c.has_binary_media) state.selectedCats.add(c.num);
      }
    } else {
      for (const num of preset.categories) {
        state.selectedCats.add(num);
      }
    }
    renderPresets();
    renderCategories();
    renderShardDock();
  }

  function bindEvents() {
    document.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.addEventListener("click", () => setLang(btn.dataset.lang, true));
    });

    document.querySelectorAll("[data-qs-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.qsTab = btn.dataset.qsTab;
        renderQuickStart();
      });
    });

    document.querySelectorAll("[data-cfg-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.cfgTab = btn.dataset.cfgTab;
        renderConfigSnippet();
      });
    });

    document.querySelectorAll("[data-tl]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.activeTimeline = btn.dataset.tl;
        renderTimelineViewer();
      });
    });

    $("timeline-drawer").addEventListener("toggle", updateTimelineSummaryHint);

    document.addEventListener("click", (ev) => {
      const copyBtn = ev.target.closest("[data-copy-target]");
      if (copyBtn) {
        const targetEl = $(copyBtn.dataset.copyTarget);
        if (targetEl) copyText(targetEl.textContent || "", copyBtn);
        return;
      }

      const presetBtn = ev.target.closest("[data-preset]");
      if (presetBtn) {
        applyPreset(presetBtn.dataset.preset);
        return;
      }

      const domainBtn = ev.target.closest("[data-domain]");
      if (domainBtn) {
        state.activeDomain = domainBtn.dataset.domain;
        renderDomainChips();
        renderCategories();
        return;
      }

      const pipeBtn = ev.target.closest("[data-pipe-idx]");
      if (pipeBtn) {
        state.activePipeStage = Number(pipeBtn.dataset.pipeIdx || 0);
        renderPipeline();
        return;
      }

      const check = ev.target.closest("[data-cat-check]");
      if (check) {
        ev.stopPropagation();
        toggleCategory(check.dataset.catCheck);
        return;
      }

      const row = ev.target.closest("[data-cat-num]");
      if (row) {
        toggleCategory(row.dataset.catNum);
      }
    });

    $("cat-grid").addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        const row = ev.target.closest("[data-cat-num]");
        if (row && ev.target.tagName !== "INPUT") {
          ev.preventDefault();
          toggleCategory(row.dataset.catNum);
        }
      }
    });

    $("cat-search").addEventListener("input", (ev) => {
      state.searchQuery = ev.target.value || "";
      renderCategories();
    });

    $("btn-reset-filters").addEventListener("click", () => {
      state.searchQuery = "";
      state.activeDomain = "all";
      $("cat-search").value = "";
      renderDomainChips();
      renderCategories();
    });

    $("dock-clear").addEventListener("click", () => {
      state.selectedCats.clear();
      state.activePreset = null;
      renderPresets();
      renderCategories();
      renderShardDock();
    });
  }

  async function init() {
    state.lang = detectInitialLang();
    setupPanoramaFallback();
    bindEvents();
    setLang(state.lang, false);

    try {
      const resp = await fetch("./data/vault-summary.json", { cache: "no-cache" });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      state.data = await resp.json();
      $("status-banner").hidden = true;
      renderAllDynamic();
    } catch (err) {
      const banner = $("status-banner");
      banner.textContent = `${t("errLoadData")} (${err.message})`;
      banner.hidden = false;
      $("cat-grid").innerHTML = `<div class="loading-skeleton">${escapeHtml(t("errLoadData"))}</div>`;
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
