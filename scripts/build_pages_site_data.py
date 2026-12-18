#!/usr/bin/env python3
"""Deterministic static site data generator for the AI Video Vault GitHub Pages site.

Reads live repository metadata (pure stdlib, zero third-party dependencies):
  - ai_tag_router.json
  - media_shards_manifest.json
  - ai_catalog_index.jsonl (5,428 assets, exact compositing.mode & slim browser search index)
  - 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_synonym_and_concept_lexicon.json (238 clusters)
  - examples/showcase_rehearsal_v1/douyin_9x16/{qc_report.json,timeline.edit.json,final_master.mp4.receipt.json}
  - examples/showcase_rehearsal_v1/wechat_16x9/{qc_report.json,timeline.edit.json,final_master.mp4.receipt.json}
  - mcp_server/ai_video_vault_mcp.py (AST-parsed TOOLS & RESOURCES)
  - skills/*/SKILL.md (frontmatter metadata)

Writes lightweight, portable (zero machine-local paths) JSON to:
  site/data/vault-summary.json
  site/data/asset_catalog_slim.json
"""

from __future__ import annotations

import ast
import gzip
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPO_URL = "https://github.com/sbraveyoung/ai-video-vault"
RELEASE_TAG = "v1.1.0"
RELEASE_URL = f"{REPO_URL}/releases/tag/{RELEASE_TAG}"

# Domain grouping across all 50 categories (01..50, zero overlaps, zero gaps)
DOMAIN_GROUPS: list[dict[str, Any]] = [
    {"id": "all", "label_en": "All 50", "label_zh": "全部 50 类"},
    {"id": "images_sets", "label_en": "Images & Sets", "label_zh": "实景与底板"},
    {"id": "broll_loops", "label_en": "B-Roll & Loops", "label_zh": "空镜与背景"},
    {"id": "audio_stems", "label_en": "Audio & Stems", "label_zh": "配乐与音效"},
    {"id": "transitions_vfx", "label_en": "Transitions & VFX", "label_zh": "转场与光效"},
    {"id": "overlays_ui", "label_en": "Overlays & UI", "label_zh": "包装与字幕"},
    {"id": "3d_shaders", "label_en": "3D & Shaders", "label_zh": "3D 与着色器"},
    {"id": "workflows_scripts", "label_en": "Workflows & Scripts", "label_zh": "引擎与剧本"},
]

# Bilingual curated metadata for all 50 categories (01..50)
CATEGORY_META: dict[str, dict[str, str]] = {
    "01": {
        "domain": "images_sets",
        "title_en": "Images & Multi-Angle Sets",
        "title_zh": "图片素材与四机位实景",
        "desc_en": "92 scenery, 32 drama sets, 8×4-angle continuity room packs, 16 bright daylight sets, 32 native 3:4 Xiaohongshu sets, 80 RGBA UI overlays.",
        "desc_zh": "92 无人物空镜 + 32 日常实景 + 8套四机位正反打套图 + 16 白昼实景 + 32 小红书原生3:4实景 + 80 RGBA 透明 UI。",
    },
    "02": {
        "domain": "audio_stems",
        "title_en": "Audio, BGM & SFX Library",
        "title_zh": "全品类音频与配乐音效",
        "desc_en": "80 60s scores, 160 seamless BGM loops, 36 ACE-Step v1 3.5B instrumentals, 50 drum kits, 60 stingers, 70 ambiences, 300 SFX.",
        "desc_zh": "80 长配乐 + 160 循环 BGM + 36 ACE-Step 纯器乐 + 50 卡点鼓组 + 60 标识 + 70 环境底噪 + 300 高频 SFX。",
    },
    "03": {
        "domain": "transitions_vfx",
        "title_en": "60fps Optical & Matte Transitions",
        "title_zh": "60fps 视频光效与遮罩转场",
        "desc_en": "80 screen-blend optical bursts and 60 luma-matte wipe transitions at 60fps H.264 with measured visual_cut_peak_sec.",
        "desc_zh": "80 滤色光效转场 + 60 LumaMatte 亮度遮罩转场（60fps H.264，含实测 visual_cut_peak_sec 切点峰值）。",
    },
    "04": {
        "domain": "transitions_vfx",
        "title_en": "Particle & Weather VFX Animations",
        "title_zh": "粒子与气象动画特效",
        "desc_en": "130 60fps snow, rain, blossom, light beam, spark, and flame MP4s plus 40 native yuva420p transparent WebM overlays.",
        "desc_zh": "130 支 60fps 雪/雨/樱花/光束/粒子/火焰特效 MP4 + 40 支免抠 yuva420p 真透明 WebM。",
    },
    "05": {
        "domain": "3d_shaders",
        "title_en": "3D Props & glTF Models",
        "title_zh": "3D 模型与 glTF 道具库",
        "desc_en": "105 complete 3D asset packs with glTF 2.0 .glb, .obj/.mtl geometry, and studio preview PNGs.",
        "desc_zh": "105 套完整 glTF 2.0 `.glb` + `.obj`/`.mtl` 几何模型与高清预览图，支持本地 360° 交互旋转。",
    },
    "06": {
        "domain": "transitions_vfx",
        "title_en": "3D LUTs & Storyboard Guides",
        "title_zh": "电影感 3D LUT 与分镜手册",
        "desc_en": "130 FFmpeg-verified 33×33×33 .cube cinematic & LOG-to-Rec.709 3D LUTs plus 10 practical grading playbooks.",
        "desc_zh": "130 款 33×33×33 `.cube` 电影感与 LOG 还原 3D LUT（全量验证 ffmpeg lut3d）+ 10 份调色分镜实战手册。",
    },
    "07": {
        "domain": "broll_loops",
        "title_en": "Mastered Showcase Demos",
        "title_zh": "成片样片与旗舰演练母带",
        "desc_en": "36 reference assembly demos plus 2 turnkey Autopilot flagship masters (demo_37 9:16 & demo_38 16:9, R128 mastered).",
        "desc_zh": "36 支 9:16 & 16:9 组装示范样片 + 2 支一键导演旗舰演练母带（demo_37/38，48kHz R128 混音）。",
    },
    "08": {
        "domain": "broll_loops",
        "title_en": "Dynamic B-Roll & MPS H3 Clips",
        "title_zh": "动态自然空镜与 MPS 实产视频",
        "desc_en": "244 nature, urban, timelapse, and native 3:4 B-Roll clips plus 8 Apple Silicon MPS MiniMax H3 zero-human B-Roll renders.",
        "desc_zh": "244 支自然/延时/都市/3:4 立体声 B-Roll + 8 支 Apple Silicon MPS MiniMax H3 实产空镜（零人物零人声）。",
    },
    "09": {
        "domain": "broll_loops",
        "title_en": "Seamless 6s Motion Backgrounds",
        "title_zh": "6s 无缝循环动态背景",
        "desc_en": "64 seamlessly looping 6-second abstract, cyber, ink-wash, and nebula motion backdrops for explainers and title cards.",
        "desc_zh": "64 支 6s 无缝周期循环的抽象、水墨、赛博与星云动态背景视频，适配科普与商业底板。",
    },
    "10": {
        "domain": "transitions_vfx",
        "title_en": "Tactile Textures & Luma Mattes",
        "title_zh": "质感底纹与静态亮度遮罩",
        "desc_en": "46 film grain, paper, and brushed-metal surface textures plus 24 ink-reveal and split-screen luma matte PNGs.",
        "desc_zh": "46 张胶片/纸纹/金属质感底纹 + 24 张分屏与水墨揭幕亮度遮罩 PNG。",
    },
    "11": {
        "domain": "overlays_ui",
        "title_en": "Broadcast Motion Graphics",
        "title_zh": "动态包装与栏目片头组件",
        "desc_en": "36 broadcast countdowns, lower thirds, audio visualizers, and HUD openers in MP4 plus 16 transparent WebM elements.",
        "desc_zh": "36 支倒计时/字幕条/频谱/HUD 栏目包装 MP4 + 16 支免抠原生透明 WebM。",
    },
    "12": {
        "domain": "overlays_ui",
        "title_en": "Subtitle Styles & Burn-in Presets",
        "title_zh": "字幕样式与剪辑预设库",
        "desc_en": "49 .ass styles, 17 .srt templates, and 50 JSON subtitle presets covering Douyin 9:16, Xiaohongshu 3:4, and 16:9 explainers.",
        "desc_zh": "49 `.ass` + 17 `.srt` + 50 `.json` 抖音/古风/赛博/财经与小红书 3:4 字幕样式与烧录预设。",
    },
    "13": {
        "domain": "3d_shaders",
        "title_en": "360° 3D Prop Turntables",
        "title_zh": "3D 模型 360° 动态旋转视频",
        "desc_en": "48 seamless 1080×1080 360° floating prop turntables in MP4 plus 16 transparent WebM alpha cutouts.",
        "desc_zh": "48 支 1080×1080 360° 悬浮道具无缝旋转 MP4 + 16 支原生透明 WebM。",
    },
    "14": {
        "domain": "overlays_ui",
        "title_en": "Lossless Vector SVGs & Icons",
        "title_zh": "无损矢量装饰与图标组件",
        "desc_en": "300 resolution-independent geometric HUDs, Eastern frames, charts, maps, and badge SVGs (zero character drawings).",
        "desc_zh": "300 枚国风纹样、HUD、图表、地图与徽章无损矢量 SVG（零人物绘制）+ 1 张总览图。",
    },
    "15": {
        "domain": "workflows_scripts",
        "title_en": "AI Prompt & Storyboard Vault",
        "title_zh": "通用提示词与分镜宝典",
        "desc_en": "96 bilingual production prompt guides (MD) and 13 structured JSON prompt & 100-episode blueprint libraries.",
        "desc_zh": "96 份双语提示词与分镜制作宝典 MD + 13 套结构化 JSON 资产库（含 100 集蓝图）。",
    },
    "16": {
        "domain": "workflows_scripts",
        "title_en": "ComfyUI MPS & Automation Tools",
        "title_zh": "本地工作流与剪辑自动化",
        "desc_en": "46 Mac MPS ComfyUI workflows, 17 Python CLIs (R128 mastering, H3/ACE-Step dry-run, Jianying builder), 54 Fusion macros, 46 XML, 36 AE JSX.",
        "desc_zh": "46 Mac MPS ComfyUI 工作流 + 17 Python CLI（R128/MPS 预审/剪映构建）+ 54 Fusion + 46 XML + 36 AE JSX。",
    },
    "17": {
        "domain": "3d_shaders",
        "title_en": "Offline HTML5/WebGL Studios",
        "title_zh": "零 CDN 交互式动态视觉模板",
        "desc_en": "160 zero-CDN offline HTML5/WebGL/Canvas motion studios with real-time parameter controls and WebM/PNG/WAV/SRT export.",
        "desc_zh": "160 套零外部 CDN 离线 HTML5/WebGL 动态工作室，浏览器实时调参导出 WebM/PNG/WAV/SRT。",
    },
    "18": {
        "domain": "images_sets",
        "title_en": "Pixel-Matched Day/Night Pairs",
        "title_zh": "同机位昼夜气象对照场景",
        "desc_en": "16 pixel-aligned (32 PNG) day/night, rain/sun, and seasonal matched pairs engineered for seamless I2V & FL2V morphs.",
        "desc_zh": "16 组（32 张）像素级对齐的同机位昼夜/晴雨/四季对照实景 PNG，专为 I2V/FL2V 延时演进设计。",
    },
    "19": {
        "domain": "images_sets",
        "title_en": "Compositing Plates & Virtual Sets",
        "title_zh": "抠像虚拟演播厅与俯拍台面",
        "desc_en": "36 PBR tabletop flat-lay and studio backplate PNGs plus 16 seamlessly looping 6s virtual broadcast sets.",
        "desc_zh": "36 张 PBR 俯拍台面/虚拟影棚底板 PNG + 16 支 6s 循环虚拟演播厅 MP4。",
    },
    "20": {
        "domain": "images_sets",
        "title_en": "Color Charts & Cinema Aspect Mattes",
        "title_zh": "色彩基准卡与电影遮幅库",
        "desc_en": "6 color/sharpness calibration charts, 2 1kHz sync-clap leaders, and 24 RGBA cinema letterbox aspect mattes.",
        "desc_zh": "6 色彩锐度校准卡 + 2 支 1kHz 同步打板片头 MP4 + 24 张电影画幅透明遮幅 RGBA PNG。",
    },
    "21": {
        "domain": "overlays_ui",
        "title_en": "CTR Covers & Platform Safe Zones",
        "title_zh": "高点击率封面模板与安全区",
        "desc_en": "86 platform UI danger-zone masks and high-CTR cover frame RGBA PNGs for Douyin, WeChat, Xiaohongshu 3:4, and Bilibili.",
        "desc_zh": "86 张抖音/视频号/小红书(含原生3:4)/B站 UI 避让安全区蒙版与高点击率空白封面套版 RGBA PNG。",
    },
    "22": {
        "domain": "overlays_ui",
        "title_en": "Infographic & Data Motion Videos",
        "title_zh": "数据图表与科普动效视频",
        "desc_en": "56 animated bar, line, donut, route, and timer data motion MP4s plus 28 transparent WebM overlays.",
        "desc_zh": "56 支柱状/折线/环形/路线/倒计时数据动效 MP4 + 28 支免抠透明 WebM。",
    },
    "23": {
        "domain": "transitions_vfx",
        "title_en": "Foreground Bokeh & Lens Overlays",
        "title_zh": "前景虚化遮挡与镜头光学层",
        "desc_en": "52 foreground bokeh/foliage RGBA PNGs, 12 optical flare MP4s, and 16 transparent WebM depth-of-field layers.",
        "desc_zh": "52 张前景虚化竹叶/樱花/散景 RGBA PNG + 12 MP4 + 16 透明 WebM 动态镜头层。",
    },
    "24": {
        "domain": "overlays_ui",
        "title_en": "Callouts & Kinetic Info Cards",
        "title_zh": "动态信息卡与标注贴片",
        "desc_en": "28 SFX-synced step, rating, and CTA kinetic callout MP4s plus 12 transparent WebM cards.",
        "desc_zh": "28 支含同步 UI 音效的步骤/评分/三连标注贴片 MP4 + 12 支透明 WebM。",
    },
    "25": {
        "domain": "3d_shaders",
        "title_en": "GLSL Shaders & FFmpeg Filters",
        "title_zh": "着色器与 FFmpeg 特效预设库",
        "desc_en": "100 GLSL ES 3.00 fragment shaders plus 68 executable macOS FFmpeg post-FX filter chain scripts.",
        "desc_zh": "100 支 GLSL ES 3.00 片段着色器 + 68 个可直接运行的 macOS FFmpeg 特效滤镜脚本 + 2 份索引。",
    },
    "26": {
        "domain": "workflows_scripts",
        "title_en": "AI Auto-Edit Engine & Recipes",
        "title_zh": "AI 自动剪辑引擎与镜头配方库",
        "desc_en": "6 core Python engines (retriever, autopilot, renderer, voice compiler, NLE exporter), JSON schema, 124 recipes, and 54 rendered demos.",
        "desc_zh": "6 大核心剪辑引擎 Py（含一键导演/检索/渲染/口播编译/多NLE导出）+ Schema + 124 配方 + 54 样片。",
    },
    "27": {
        "domain": "images_sets",
        "title_en": "Short-Drama Story Clue Inserts",
        "title_zh": "短剧关键线索道具特写",
        "desc_en": "32 zero-human macro evidence, heirloom, and dramatic story clue insert PNGs in 9:16 and 16:9.",
        "desc_zh": "32 张零人物短剧关键证物、信物与剧情线索特写插片 PNG（覆盖 9:16 与 16:9）。",
    },
    "28": {
        "domain": "audio_stems",
        "title_en": "Voice-Pocket Genre Sound Kits",
        "title_zh": "分题材人声槽配乐混音包",
        "desc_en": "16 genre kit manifests plus 32 pre-carved -20 LUFS voice-pocket mixes (1–3.5 kHz dip) in WAV & MP3.",
        "desc_zh": "16 套分题材配乐清单 JSON + 32 条 -20 LUFS 预挖人声槽混音（WAV+MP3），口播零打架。",
    },
    "29": {
        "domain": "overlays_ui",
        "title_en": "Multi-Screen & PiP Frame Rigs",
        "title_zh": "多屏分镜与画中画动态模板",
        "desc_en": "24 split-screen, tri-panel, quad-grid, and PiP frame MP4s plus 12 transparent WebMs with exact slot_bboxes_px.",
        "desc_zh": "24 支双拼/三栏/四宫格多屏与 PiP 边框 MP4 + 12 支透明 WebM，侧车精确标注 slot_bboxes_px。",
    },
    "30": {
        "domain": "overlays_ui",
        "title_en": "Chapter Bumpers & Endcards",
        "title_zh": "片头片尾与章节过场卡",
        "desc_en": "19 chapter bumper cards, 5 dual-window endcards, and 8 transparent WebMs with text_safe_bbox_px metadata.",
        "desc_zh": "19 支章节过场卡 + 5 支双窗片尾 MP4 + 8 支透明 WebM，均含 text_safe_bbox_px 文本安全框。",
    },
    "31": {
        "domain": "transitions_vfx",
        "title_en": "Beat-Sync Grids & Pacing Kits",
        "title_zh": "AI 卡点节奏模板与音画套件",
        "desc_en": "40 BPM beat-grid JSON cut sheets paired with 40 audio-visual beat-synced transition MP4 packs.",
        "desc_zh": "40 份 BPM 节拍网格切点表 JSON + 40 支音画一体卡点转场套件 MP4。",
    },
    "32": {
        "domain": "transitions_vfx",
        "title_en": "Camera Curves & Shake Presets",
        "title_zh": "运镜曲线与手持抖动预设",
        "desc_en": "24 parametric camera curve & handheld shake JSON presets, 16 motion reference MP4s, and 8 transparent WebMs.",
        "desc_zh": "24 份运镜与手持抖动曲线 JSON + 16 支动态参考 MP4 + 8 支透明 WebM。",
    },
    "33": {
        "domain": "audio_stems",
        "title_en": "Tension Risers & Percussion Stems",
        "title_zh": "情绪爬升与分轨打击乐套件",
        "desc_en": "25 dramatic tension risers and 35 tempo-tagged percussion loop stems in 48kHz stereo WAV.",
        "desc_zh": "25 条紧张情绪爬升 Riser + 35 条分轨打击乐循环 WAV（48kHz 立体声）。",
    },
    "34": {
        "domain": "transitions_vfx",
        "title_en": "Film Grain, Halation & Gate Weaves",
        "title_zh": "胶片颗粒光晕与片门画框库",
        "desc_en": "20 65mm/35mm/16mm film grain & halation MP4s, 16 RGBA film gate frames, and 8 FFmpeg film-look scripts.",
        "desc_zh": "20 支 65mm/35mm/16mm 胶片颗粒光晕 MP4 + 16 张片门画框 RGBA + 8 个调色 SH 脚本。",
    },
    "35": {
        "domain": "overlays_ui",
        "title_en": "Golden 3s Hook Openers & Timers",
        "title_zh": "黄金三秒片头钩子与倒计时包",
        "desc_en": "28 high-retention 3-second hook openers (MP4) plus 16 native transparent countdown overlays (WebM).",
        "desc_zh": "28 支黄金三秒片头钩子 MP4 + 16 支原生透明倒计时 WebM，杜绝开头黑屏流失。",
    },
    "36": {
        "domain": "audio_stems",
        "title_en": "Spatial Roomtones & Reverb IRs",
        "title_zh": "场景空间底噪与卷积混响声场",
        "desc_en": "32 layered indoor/outdoor roomtones plus 16 acoustic convolution impulse responses (WAV) ready for FFmpeg afir.",
        "desc_zh": "32 条多维室内外空间底噪 Roomtone + 16 条卷积混响脉冲响应 IR WAV（直连 FFmpeg afir）。",
    },
    "37": {
        "domain": "overlays_ui",
        "title_en": "Sci-Fi HUD Reticles & Timelines",
        "title_zh": "科技 HUD 瞄准镜与时间轴叠层",
        "desc_en": "24 sci-fi and detective HUD reticle/timeline MP4 overlays plus 20 alpha-channel WebM HUDs.",
        "desc_zh": "24 支科幻/警侦 HUD 瞄准镜与时间轴叠层 MP4 + 20 支真透明 WebM。",
    },
    "38": {
        "domain": "images_sets",
        "title_en": "Period & Classical Eastern Sets",
        "title_zh": "年代剧与民国古风实景空镜",
        "desc_en": "24 Republican-era & classical sets, 4×4-angle period room packs (16 PNGs), and 16 dynamic period B-Roll MP4s.",
        "desc_zh": "24 张民国/年代/古风实景 + 4套古风四机位套图(16 PNG) + 16 支动态年代剧 B-Roll MP4。",
    },
    "39": {
        "domain": "transitions_vfx",
        "title_en": "Animated Split Mattes & Wipes",
        "title_zh": "动态分屏遮罩与几何蒙版库",
        "desc_en": "32 animated geometric split-screen and wipe luma-matte MP4s plus 16 static matte PNGs.",
        "desc_zh": "32 支动态几何分屏与划像遮罩 MP4 + 16 张静态 Luma 遮罩 PNG。",
    },
    "40": {
        "domain": "audio_stems",
        "title_en": "4-Track Multitrack Score Stems",
        "title_zh": "全编制四轨分轨配乐库",
        "desc_en": "12 full scores split into 48 discrete stems (drums/bass/harmony/melody WAV) + 12 JSON mix manifests.",
        "desc_zh": "12 套全编制四轨分离配乐（48 条分轨 WAV + 12 份混音清单 JSON），支持动态抽轨压低。",
    },
    "41": {
        "domain": "audio_stems",
        "title_en": "Drama Prop Foley & Action Impacts",
        "title_zh": "短剧道具拟音与动作音效库",
        "desc_en": "80 precision prop, door, teaware, footstep, and action foley WAVs tagged with exact sync_peak_sec.",
        "desc_zh": "80 条短剧高频道具/门窗/器皿/动作拟音 WAV，逐条实测 sync_peak_sec 毫秒级对齐。",
    },
    "42": {
        "domain": "overlays_ui",
        "title_en": "Broadcast Lower Thirds & Titles",
        "title_zh": "栏目字幕条与标题底板动效",
        "desc_en": "24 native alpha WebM lower thirds plus 20 screen-blend title plate MP4s for documentaries and newsrooms.",
        "desc_zh": "24 支原生透明栏目字幕条 WebM + 20 支滤色标题底板 MP4。",
    },
    "43": {
        "domain": "workflows_scripts",
        "title_en": "Standard Shot Scripts & Cue JSONs",
        "title_zh": "AI 短剧与中视频标准分镜剧本库",
        "desc_en": "112 production-ready short-drama & explainer shooting scripts (MD) plus 28 structured shot cue JSONs.",
        "desc_zh": "112 份短剧与中视频标准分镜拍摄剧本 MD + 28 份结构化镜头 Cue JSON。",
    },
    "44": {
        "domain": "transitions_vfx",
        "title_en": "True-Alpha Optical WebM Transitions",
        "title_zh": "真透明 Alpha 转场与遮罩动效",
        "desc_en": "40 native yuva420p VP9 optical & matte transitions for zero-keying direct alpha_over compositing.",
        "desc_zh": "40 支原生 yuva420p 真透明光学与遮罩转场 WebM，免抠直接叠加。",
    },
    "45": {
        "domain": "audio_stems",
        "title_en": "Sound Logos & Brand Mnemonics",
        "title_zh": "片尾声音标识与频道听觉锤",
        "desc_en": "50 crisp 48kHz stereo channel sonic logos and endcard audio mnemonics.",
        "desc_zh": "50 条 48kHz 立体声频道听觉锤与片尾声音标识 WAV。",
    },
    "46": {
        "domain": "overlays_ui",
        "title_en": "Non-Human Callout Bubbles & Boxes",
        "title_zh": "非人物信息气泡与图文信息框",
        "desc_en": "28 quote & info box RGBA PNGs plus 20 animated transparent WebM callout boxes.",
        "desc_zh": "28 张非人物信息气泡/金句图文框 RGBA PNG + 20 支动态展开透明 WebM。",
    },
    "47": {
        "domain": "workflows_scripts",
        "title_en": "End-to-End Regression Benchmarks",
        "title_zh": "AI 全自动剪辑基准测试与回归套件",
        "desc_en": "14-check deterministic regression runner CLI plus 8 retrieval SLA, audio, visual, and continuity benchmark JSONs.",
        "desc_zh": "1 个端到端 14 项回归测试 CLI + 8 项检索 SLA/画质/音频/连续性基准 JSON。",
    },
    "48": {
        "domain": "workflows_scripts",
        "title_en": "Voiceover Pacing & SSML Templates",
        "title_zh": "配音口播气口与台词节奏模板",
        "desc_en": "48 narration breath/pause blueprints (MD) plus 24 SSML prosody rhythm cue JSONs.",
        "desc_zh": "48 份口播气口与停顿蓝图 MD + 24 份 SSML 韵律节奏 Cue JSON。",
    },
    "49": {
        "domain": "overlays_ui",
        "title_en": "Animated SVG Diagrams & Lottie Specs",
        "title_zh": "动态矢量图解与 Lottie 关键帧规范",
        "desc_en": "64 animated technical/concept SVG diagrams plus 28 Lottie keyframe JSON specifications.",
        "desc_zh": "64 枚动态矢量图解 SVG + 28 份 Lottie 关键帧规范 JSON。",
    },
    "50": {
        "domain": "workflows_scripts",
        "title_en": "Multi-Platform QC & Publish Matrix",
        "title_zh": "多平台发布规范与 AI 成片质检矩阵",
        "desc_en": "32 platform SOP guides, 24 delivery pub_profile_*.json specs, and 5 QC/visual-inspection/transcode CLIs.",
        "desc_zh": "32 份主流平台发布 SOP + 24 套平台交付规格 JSON + 5 个 QC/视觉防遮挡巡检/转码/封面 CLI。",
    },
}

SHARD_PRESETS: list[dict[str, Any]] = [
    {
        "id": "short_drama_9x16",
        "label_en": "Short Drama 9:16 Pack",
        "label_zh": "竖屏悬疑短剧包",
        "categories": ["01", "02", "03", "06", "08", "23", "27", "28", "33", "34", "35", "36", "37", "40", "41", "44"],
    },
    {
        "id": "xiaohongshu_3x4",
        "label_en": "Xiaohongshu 3:4 Pack",
        "label_zh": "小红书 3:4 精选包",
        "categories": ["01", "02", "03", "06", "08", "10", "21", "23", "24", "34", "42", "46"],
    },
    {
        "id": "explainer_16x9",
        "label_en": "16:9 Explainer Pack",
        "label_zh": "16:9 科普数据视频包",
        "categories": ["02", "08", "09", "14", "22", "24", "28", "29", "30", "31", "39", "42", "45", "46"],
    },
    {
        "id": "all_40_shards",
        "label_en": "Full 40 Shards",
        "label_zh": "全量 40 媒体分片",
        "categories": "all",
    },
]

SKILL_META_ZH: dict[str, dict[str, str]] = {
    "ai-video-vault-core": {
        "title_en": "Vault Core Protocol",
        "title_zh": "素材库核心总控规范",
        "desc_zh": "50 大类总控入口技能：严禁扫盘与读二进制，强制双路语义检索、零人物零人声门禁与 24 种合成模式路由。",
        "categories": "01–50",
    },
    "short-drama-9x16-suspense": {
        "title_en": "9:16 Short-Drama & Suspense",
        "title_zh": "竖屏悬疑短剧高能流",
        "desc_zh": "面向抖音/视频号/快手/TikTok 9:16 悬疑与都市暗黑短剧：黄金 3 秒钩子、四机位正反打与 27_ 关键证物特写。",
        "categories": "03, 06, 08, 12, 23, 27, 28, 33–37, 40, 41, 43, 44, 48, 50",
    },
    "period-historical-drama": {
        "title_en": "Period & Historical Drama",
        "title_zh": "民国年代与古风叙事流",
        "desc_zh": "民国、古风、宫廷与禅意叙事：冷暖色温一致、18_ 同机位昼夜演进、38_ 古风四机位与 34_ 胶片质感。",
        "categories": "04, 06, 14, 18, 21, 23, 27, 34, 36, 38, 40, 41, 44, 48, 50",
    },
    "explainer-infographic-16x9": {
        "title_en": "16:9 Explainer & Data",
        "title_zh": "横屏深度科普与数据可视化",
        "desc_zh": "面向 B站/YouTube/视频号 16:9 财经与科技科普：章节过场、28_ 人声槽混音与 22_/49_ 动态数据图解。",
        "categories": "09, 14, 17, 22, 24, 28–31, 39, 42, 43, 45, 46, 48–50",
    },
    "commercial-product-showcase": {
        "title_en": "Commercial Product Showcase",
        "title_zh": "商业高奢广告与产品展示",
        "desc_zh": "高点击率商品展示、影棚俯拍与 3D 道具旋转宣传片，原生覆盖 9:16、16:9、小红书 3:4 与电商 1:1。",
        "categories": "05, 09, 13, 19, 21, 23, 24, 30–32, 35, 40, 45, 50",
    },
    "multiplatform-qc-and-nle-handoff": {
        "title_en": "Broadcast QC & NLE Handoff",
        "title_zh": "多平台母带质检与 NLE 移交",
        "desc_zh": "24 套平台交付规格质检、3×3 视觉防遮挡巡检、溯源凭证审计、14 项回归测试与剪映/FCPXML/OTIO 导出。",
        "categories": "16, 26, 47, 50",
    },
}

TOOL_ZH_DESC: dict[str, str] = {
    "vault_doctor": "运行环境与全库 50 大类健康自检（Python、FFmpeg/ffprobe、滤镜链与索引一致性）。",
    "search_assets": "<50ms 多维混合检索（精确标签 + 238 词簇 + 128 维 SVD），默认排除人物与人声。",
    "vault_neural_search": "ChromaDB + 多语言 MiniLM 跨语言神经向量检索，默认走 18920 热守护 <100ms 响应。",
    "get_asset_sidecar": "按 asset_id 或相对路径获取完整 .meta.json 侧车契约（严格限制在仓库根目录内）。",
    "validate_timeline": "预检 .edit.json 时间轴：校验文件存在、零人物/零人声门禁并演练 FFmpeg 滤镜图。",
    "render_timeline": "将时间轴渲染为广播级 BT.709 TV yuv420p H.264 + 48kHz AAC 母带并签发 .receipt.json。",
    "compile_voice_timeline": "基于配音与文案自动编译可执行 .edit.json、同步 .ass 字幕及 36_ 卷积混响声场。",
    "export_nle_project": "无损导出剪映草稿（draft_content.json）、FCPXML 1.10 与 OpenTimelineIO (.otio)。",
    "run_prepublish_qc": "对照 50_/pub_profile_*.json 执行 30 项发布前深度质检与 3×3 视觉防遮挡巡检。",
    "run_director_autopilot": "全本地离线一键导演：零外部 API、零代码画人，直接输出 5 产物平台交付套件。",
}


def sanitize_local_path(value: Any, fallback: str = "") -> str:
    """Strip any machine-local /Users/... or /private/tmp/... path for public JSON."""
    text = str(value or "")
    if not text:
        return fallback
    if "/Users/" in text or text.startswith("/private/tmp/") or text.startswith("/tmp/"):
        return fallback or Path(text).name
    return text


def sanitize_timeline(tl: dict[str, Any], rel_ass_path: str) -> dict[str, Any]:
    """Return a clean, portable copy of timeline.edit.json."""
    out = json.loads(json.dumps(tl))
    if isinstance(out.get("subtitles"), dict):
        out["subtitles"]["path"] = rel_ass_path
    return out


def extract_compositing_modes(root: Path) -> dict[str, list[str]]:
    """Compute top compositing modes per category from ai_catalog_index.jsonl."""
    catalog = root / "ai_catalog_index.jsonl"
    by_cat: dict[str, Counter[str]] = defaultdict(Counter)
    if catalog.is_file():
        with catalog.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                rel = str(rec.get("relative_path") or "")
                cnum = rel.split("/", 1)[0][:2]
                mode = rec.get("compositing_mode") or (rec.get("compositing") or {}).get("mode")
                if cnum.isdigit() and mode:
                    by_cat[cnum][str(mode)] += 1
    result: dict[str, list[str]] = {}
    for cnum in sorted(by_cat):
        result[cnum] = [m for m, _ in by_cat[cnum].most_common(2)]
    return result


def parse_mcp_metadata(mcp_path: Path, total_assets: int) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Safely AST-parse TOOLS and RESOURCES literals from mcp_server/ai_video_vault_mcp.py."""
    tree = ast.parse(mcp_path.read_text(encoding="utf-8"), filename=str(mcp_path))
    tools_raw: list[dict[str, Any]] = []
    resources_raw: dict[str, dict[str, Any]] = {}

    for node in tree.body:
        target_name = None
        value_node = None
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            target_name = node.target.id
            value_node = node.value
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            target_name = node.targets[0].id
            value_node = node.value
        if target_name == "TOOLS" and value_node is not None:
            tools_raw = ast.literal_eval(value_node)
        elif target_name == "RESOURCES" and value_node is not None:
            resources_raw = ast.literal_eval(value_node)

    tools: list[dict[str, Any]] = []
    for t in tools_raw:
        name = str(t["name"])
        desc_en = str(t.get("description") or "").replace("5,372", f"{total_assets:,}")
        schema = t.get("inputSchema") or {}
        props = list((schema.get("properties") or {}).keys())
        req = list(schema.get("required") or [])
        tools.append(
            {
                "name": name,
                "desc_en": desc_en,
                "desc_zh": TOOL_ZH_DESC.get(name, desc_en),
                "required": req,
                "params": props[:6],
                "param_count": len(props),
                "highlight": name in ("vault_neural_search", "run_director_autopilot", "run_prepublish_qc"),
            }
        )

    resources: list[dict[str, Any]] = []
    for uri in sorted(resources_raw):
        ent = resources_raw[uri]
        resources.append(
            {
                "uri": uri,
                "name": str(ent.get("name") or ""),
                "file": str(ent.get("file") or ""),
                "mime_type": str(ent.get("mimeType") or ""),
                "desc_en": str(ent.get("description") or ""),
            }
        )
    return tools, resources


def parse_skills(skills_dir: Path, total_assets: int) -> list[dict[str, Any]]:
    """Parse SKILL.md frontmatter for all modular skills."""
    order = [
        "ai-video-vault-core",
        "short-drama-9x16-suspense",
        "period-historical-drama",
        "explainer-infographic-16x9",
        "commercial-product-showcase",
        "multiplatform-qc-and-nle-handoff",
    ]
    out: list[dict[str, Any]] = []
    if not skills_dir.is_dir():
        return out
    seen: set[str] = set()
    candidates = [skills_dir / slug for slug in order] + sorted(skills_dir.iterdir())
    for d in candidates:
        if not d.is_dir() or d.name in seen:
            continue
        skill_md = d / "SKILL.md"
        if not skill_md.is_file():
            continue
        seen.add(d.name)
        text = skill_md.read_text(encoding="utf-8")
        m_name = re.search(r"^name:\s*(.+)$", text, re.MULTILINE)
        m_desc = re.search(r"^description:\s*(.+)$", text, re.MULTILINE)
        slug = (m_name.group(1).strip() if m_name else d.name).strip("\"'")
        desc_en = (m_desc.group(1).strip() if m_desc else "").strip("\"'").replace("5,372", f"{total_assets:,}")
        meta = SKILL_META_ZH.get(slug, {})
        out.append(
            {
                "id": slug,
                "title_en": meta.get("title_en", slug),
                "title_zh": meta.get("title_zh", slug),
                "desc_en": desc_en,
                "desc_zh": meta.get("desc_zh", desc_en),
                "categories": meta.get("categories", ""),
                "path": f"skills/{d.name}/SKILL.md",
            }
        )
    return out


def summarize_qc(qc: dict[str, Any], receipt: dict[str, Any] | None, demo_file: str, platform_id: str) -> dict[str, Any]:
    """Extract clean, portable broadcast QC & loudness telemetry for a flagship master."""
    probe = qc.get("probe") or {}
    loud = qc.get("loudness") or {}
    vis = qc.get("visual_inspection") or {}
    checks = {c.get("id"): c for c in (qc.get("checks") or [])}
    clip_actual = (checks.get("visual_highlight_clipping") or {}).get("actual") or {}
    occ_actual = (checks.get("visual_safe_zone_occlusion") or {}).get("actual") or {}
    luma_actual = (checks.get("visual_luma_continuity") or {}).get("actual") or {}
    fs_actual = (checks.get("faststart_moov_before_mdat") or {}).get("actual") or {}
    fsize = (checks.get("file_size") or {}).get("actual")

    return {
        "platform_id": platform_id,
        "demo_file": demo_file,
        "profile_id": str(qc.get("profile_id") or ""),
        "verdict": str(qc.get("verdict") or "UNKNOWN"),
        "pass_count": int(qc.get("pass_count") or 0),
        "fail_count": int(qc.get("fail_count") or 0),
        "warn_count": int(qc.get("warn_count") or 0),
        "width": int(probe.get("width") or 0),
        "height": int(probe.get("height") or 0),
        "fps": float(probe.get("fps") or 0),
        "duration_sec": float(probe.get("duration_sec") or 0),
        "video_kbps": int(probe.get("video_kbps") or 0),
        "pix_fmt": str(probe.get("pix_fmt") or ""),
        "profile": str(probe.get("profile") or ""),
        "file_size_mb": float(fsize) if fsize is not None else round(int((receipt or {}).get("output_size_bytes") or 0) / (1024**2), 2),
        "integrated_lufs": float(loud.get("integrated_lufs") or 0),
        "true_peak_dbtp": float(loud.get("true_peak_dbtp") or 0),
        "lra_lu": float(loud.get("lra_lu") or 0),
        "head_black": int((qc.get("head_scan") or {}).get("black_segments_in_head") or 0),
        "head_silence": int((qc.get("head_scan") or {}).get("silence_segments_in_head") or 0),
        "max_clip_pct": float(clip_actual.get("max_clip_pct") or 0),
        "occlusion_issues": int(occ_actual.get("issue_count") or 0),
        "max_delta_luma": float(luma_actual.get("max_delta_luma") or 0),
        "faststart_ok": (checks.get("faststart_moov_before_mdat") or {}).get("status") == "PASS",
        "moov_offset": fs_actual.get("moov_offset"),
        "mdat_offset": fs_actual.get("mdat_offset"),
        "frames_sampled": int(vis.get("frames_sampled") or 0),
        "assets_audited": len((receipt or {}).get("assets_used") or []),
        "timeline_sha256_prefix": str((receipt or {}).get("timeline_sha256") or "")[:16],
        "output_sha256_prefix": str((receipt or {}).get("output_sha256") or "")[:16],
    }


def get_git_tracked_file_count(root: Path, fallback: int) -> int:
    try:
        out = subprocess.check_output(["git", "-C", str(root), "ls-files"], stderr=subprocess.DEVNULL)
        lines = [ln for ln in out.decode("utf-8", errors="ignore").splitlines() if ln.strip()]
        return len(lines) if lines else fallback
    except Exception:
        return fallback


def build_summary(root: Path) -> dict[str, Any]:
    router = json.loads((root / "ai_tag_router.json").read_text(encoding="utf-8"))
    manifest = json.loads((root / "media_shards_manifest.json").read_text(encoding="utf-8"))

    qc_dy = json.loads((root / "examples/showcase_rehearsal_v1/douyin_9x16/qc_report.json").read_text(encoding="utf-8"))
    qc_wx = json.loads((root / "examples/showcase_rehearsal_v1/wechat_16x9/qc_report.json").read_text(encoding="utf-8"))
    tl_dy = json.loads((root / "examples/showcase_rehearsal_v1/douyin_9x16/timeline.edit.json").read_text(encoding="utf-8"))
    tl_wx = json.loads((root / "examples/showcase_rehearsal_v1/wechat_16x9/timeline.edit.json").read_text(encoding="utf-8"))

    rec_dy_p = root / "examples/showcase_rehearsal_v1/douyin_9x16/final_master.mp4.receipt.json"
    rec_wx_p = root / "examples/showcase_rehearsal_v1/wechat_16x9/final_master.mp4.receipt.json"
    rec_dy = json.loads(rec_dy_p.read_text(encoding="utf-8")) if rec_dy_p.is_file() else None
    rec_wx = json.loads(rec_wx_p.read_text(encoding="utf-8")) if rec_wx_p.is_file() else None

    comp_modes = extract_compositing_modes(root)
    totals = manifest.get("totals") or {}
    total_assets = int(router.get("total_assets") or totals.get("primary_assets") or 0)
    sidecars = int(totals.get("sidecars") or total_assets)
    tools, resources = parse_mcp_metadata(root / "mcp_server/ai_video_vault_mcp.py", total_assets)
    skills = parse_skills(root / "skills", total_assets)

    shards_by_num = {str(s["category_num"]): s for s in (manifest.get("shards") or [])}
    folder_counts: dict[str, int] = router.get("folder_counts") or {}
    aliases: dict[str, str] = router.get("category_aliases") or {}

    categories: list[dict[str, Any]] = []
    tarball_total_bytes = 0
    for cnum in sorted(aliases):
        cdir = aliases[cnum]
        shard = shards_by_num.get(cnum) or {}
        meta = CATEGORY_META.get(cnum, {})
        has_media = bool(shard.get("has_binary_media"))
        tb_bytes = int(shard.get("tarball_bytes") or 0) if has_media else 0
        tarball_total_bytes += tb_bytes
        modes = comp_modes.get(cnum) or ["direct_track"]
        categories.append(
            {
                "num": cnum,
                "dir": cdir,
                "domain": meta.get("domain", "workflows_scripts"),
                "title_en": meta.get("title_en", cdir),
                "title_zh": meta.get("title_zh", cdir),
                "desc_en": meta.get("desc_en", ""),
                "desc_zh": meta.get("desc_zh", ""),
                "asset_count": int(folder_counts.get(cdir, shard.get("primary_asset_count", 0))),
                "compositing_modes": modes,
                "primary_mode": modes[0],
                "has_binary_media": has_media,
                "binary_media_count": int(shard.get("binary_media_count") or 0),
                "binary_media_bytes": int(shard.get("binary_media_bytes") or 0),
                "tarball_bytes": tb_bytes,
                "shard_filename": shard.get("shard_filename") if has_media else None,
                "download_url": shard.get("download_url") if has_media else None,
                "tarball_sha256_prefix": str(shard.get("tarball_sha256") or "")[:12] if has_media else None,
                "license_tiers": shard.get("license_tier_counts") or {},
            }
        )

    assert len(categories) == 50, f"Expected 50 categories, got {len(categories)}"
    media_shard_count = sum(1 for c in categories if c["has_binary_media"])
    assert media_shard_count == 40, f"Expected 40 media shards, got {media_shard_count}"

    stats = router.get("statistics") or {}
    git_files = get_git_tracked_file_count(root, int(totals.get("git_tracked_files") or 7101))

    return {
        "schema_version": "1.0",
        "generated_from_manifest_utc": str(manifest.get("generated_at_utc") or ""),
        "repo_url": REPO_URL,
        "release_tag": RELEASE_TAG,
        "release_url": RELEASE_URL,
        "release_base_url": str(manifest.get("base_url") or ""),
        "metrics": {
            "categories": len(categories),
            "primary_assets": total_assets,
            "sidecars": sidecars,
            "total_vault_files": total_assets + sidecars,
            "media_shards": media_shard_count,
            "git_only_categories": len(categories) - media_shard_count,
            "binary_media_files": int(totals.get("binary_media_files") or 0),
            "binary_media_bytes": int(totals.get("binary_media_bytes") or 0),
            "tarball_total_bytes": tarball_total_bytes,
            "git_tracked_files": git_files,
            "git_tracked_bytes": int(totals.get("git_tracked_bytes") or 0),
            "git_clone_approx_mb": 25,
            "mcp_tools": len(tools),
            "mcp_resources": len(resources),
            "skills": len(skills),
            "has_alpha": int(stats.get("has_alpha") or 0),
            "loopable": int(stats.get("loopable") or 0),
            "contains_people": int(stats.get("contains_people") or 0),
            "contains_vocals": int(stats.get("contains_vocals") or 0),
            "license_tiers": totals.get("license_tier_counts") or stats.get("license_tier_counts") or {},
        },
        "domains": DOMAIN_GROUPS,
        "presets": SHARD_PRESETS,
        "categories": categories,
        "showcase": {
            "title_zh": "深夜霓虹·算力暗流",
            "title_en": "Midnight Neon: Compute Undercurrent",
            "report_url": f"{REPO_URL}/blob/master/examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md",
            "script_url": f"{REPO_URL}/blob/master/examples/showcase_rehearsal_v1/script_brief.md",
            "demo_shard_url": f"{str(manifest.get('base_url') or '').rstrip('/')}/cat_07_media.tar.gz",
            "masters": [
                summarize_qc(
                    qc_dy,
                    rec_dy,
                    "07_showcase_demo_成片样片/demo_37_autopilot_rehearsal_9x16_midnight_neon.mp4",
                    "douyin_9x16",
                ),
                summarize_qc(
                    qc_wx,
                    rec_wx,
                    "07_showcase_demo_成片样片/demo_38_autopilot_rehearsal_16x9_midnight_neon.mp4",
                    "wechat_16x9",
                ),
            ],
            "timelines": {
                "douyin_9x16": sanitize_timeline(
                    tl_dy, "examples/showcase_rehearsal_v1/douyin_9x16/subtitles.ass"
                ),
                "wechat_16x9": sanitize_timeline(
                    tl_wx, "examples/showcase_rehearsal_v1/wechat_16x9/subtitles.ass"
                ),
            },
        },
        "mcp": {
            "server_script": "mcp_server/ai_video_vault_mcp.py",
            "protocol_version": "2024-11-05",
            "tools": tools,
            "resources": resources,
        },
        "skills": skills,
    }


def _clean_zh_title(rec: dict[str, Any]) -> str:
    sz = str(rec.get("summary_zh") or "").strip()
    m = re.search(r"「([^」]{2,36})」", sz)
    if m:
        return m.group(1).strip()
    m2 = re.search(r"《([^》]{2,36})》", sz)
    if m2:
        return m2.group(1).strip()
    part = re.split(r"[。；，(（：:]", sz)[0].strip()
    return part[:28] if part else Path(str(rec["relative_path"])).stem


def _clean_en_title(rec: dict[str, Any]) -> str:
    stem = Path(str(rec["relative_path"])).stem
    s = re.sub(r"^(?:cat\d+_)?[a-z]+_\d+_", "", stem, flags=re.IGNORECASE)
    # Split CamelCase tokens cleanly for readable titles and better token search
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)
    s_ascii = re.sub(r"[^\x20-\x7E]+", " ", s)
    s_ascii = re.sub(r"[_\-\s]+", " ", s_ascii).strip()
    if len(s_ascii) >= 4:
        return s_ascii[:40]
    se = str(rec.get("summary_en") or "").strip()
    return re.split(r"[.;(]", se)[0].strip()[:40] or stem[:40]


def _compact_summary_zh(rec: dict[str, Any]) -> str:
    sz = str(rec.get("summary_zh") or "").strip()
    if len(sz) <= 34:
        return sz
    parts = [p.strip() for p in sz.split("。") if p.strip()]
    if len(parts) >= 2 and parts[1].startswith("适合"):
        return parts[1][:34]
    return sz[:34]


def _compact_summary_en(rec: dict[str, Any]) -> str:
    return str(rec.get("summary_en") or "").strip()[:48]


def build_asset_catalog_slim(root: Path) -> dict[str, Any]:
    """Build compact 5,428-asset browser search index + 238 bilingual lexicon clusters.

    Preserves exact ai_catalog_index.jsonl row order so row index i matches row i
    of site/data/neural_embeddings_q8.bin 1:1.
    """
    catalog_path = root / "ai_catalog_index.jsonl"
    lexicon_path = (
        root
        / "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"
        / "ai_synonym_and_concept_lexicon.json"
    )
    if not catalog_path.is_file():
        raise FileNotFoundError(f"Missing catalog index: {catalog_path}")
    if not lexicon_path.is_file():
        raise FileNotFoundError(f"Missing synonym lexicon: {lexicon_path}")

    recs: list[dict[str, Any]] = []
    with catalog_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get("asset_id") and rec.get("relative_path"):
                recs.append(rec)

    lex_data = json.loads(lexicon_path.read_text(encoding="utf-8"))
    lex_clusters: list[list[str]] = []
    for cluster in lex_data.get("clusters") or []:
        terms = [str(t).strip() for t in (cluster.get("terms") or []) if str(t).strip()]
        if terms:
            lex_clusters.append(terms)

    aspects = sorted({str(r.get("aspect_ratio") or "") for r in recs})
    asp_idx = {v: i for i, v in enumerate(aspects)}
    modes = sorted({str(r.get("compositing_mode") or "") for r in recs})
    mode_idx = {v: i for i, v in enumerate(modes)}
    ctemps = sorted({str(r.get("color_temp") or "") for r in recs})
    ct_idx = {v: i for i, v in enumerate(ctemps)}
    licenses = sorted({str(r.get("license_tier") or "") for r in recs})
    lic_idx = {v: i for i, v in enumerate(licenses)}
    cat_dirs: dict[str, str] = {}

    rows: list[list[Any]] = []
    for r in recs:
        rel = str(r["relative_path"])
        if "/" in rel:
            cdir, sub_rel = rel.split("/", 1)
        else:
            cdir, sub_rel = "", rel
        cnum = cdir[:2]
        if cnum:
            cat_dirs[cnum] = cdir

        tzh = _clean_zh_title(r)
        ten = _clean_en_title(r)
        sz = _compact_summary_zh(r)
        se = _compact_summary_en(r)

        tags: list[str] = []
        for k in ("scene_tags", "mood_tags", "genre_fit", "narrative_role"):
            v = r.get(k)
            if isinstance(v, list):
                tags.extend(str(x).strip() for x in v if str(x).strip())
            elif v:
                tags.append(str(v).strip())

        hay = f"{tzh} {ten} {sub_rel} {sz} {se}".lower()
        seen_tags: set[str] = set()
        utags: list[str] = []
        for tag in tags:
            tl = tag.lower()
            if tl in seen_tags or tl in hay:
                continue
            seen_tags.add(tl)
            utags.append(tag)
            if len(utags) >= 5:
                break

        dur = r.get("duration_sec")
        luma = r.get("mean_luma")
        rows.append(
            [
                str(r["asset_id"]),
                int(cnum) if cnum.isdigit() else 0,
                sub_rel,
                tzh,
                ten,
                sz,
                se,
                " ".join(utags),
                asp_idx[str(r.get("aspect_ratio") or "")],
                mode_idx[str(r.get("compositing_mode") or "")],
                round(float(dur), 1) if isinstance(dur, (int, float)) and not isinstance(dur, bool) else None,
                round(float(luma)) if isinstance(luma, (int, float)) and not isinstance(luma, bool) else None,
                ct_idx[str(r.get("color_temp") or "")],
                1 if r.get("contains_people") else 0,
                1 if r.get("contains_vocals") else 0,
                lic_idx[str(r.get("license_tier") or "")],
            ]
        )

    assert len(rows) == 5428, f"Expected 5428 catalog assets, got {len(rows)}"
    assert len(lex_clusters) >= 220, f"Expected >=220 lexicon clusters, got {len(lex_clusters)}"

    return {
        "schema_version": "1.0",
        "count": len(rows),
        "fields": [
            "asset_id",
            "cat_num",
            "relative_path",
            "title_zh",
            "title_en",
            "summary_zh",
            "summary_en",
            "tags_str",
            "aspect_ratio",
            "compositing_mode",
            "duration_sec",
            "mean_luma",
            "color_temp",
            "contains_people",
            "contains_vocals",
            "license_tier",
        ],
        "tables": {
            "cat_dirs": dict(sorted(cat_dirs.items())),
            "aspect_ratios": aspects,
            "compositing_modes": modes,
            "color_temps": ctemps,
            "license_tiers": licenses,
        },
        "lexicon_clusters": lex_clusters,
        "assets": rows,
    }


def main() -> int:
    root = Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parent.parent).resolve()
    data_dir = root / "site" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    # 1. Build vault-summary.json
    out_path = data_dir / "vault-summary.json"
    summary = build_summary(root)

    serialized = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
    assert "/Users/" not in serialized, "Refusing to write machine-local /Users/ path into vault-summary.json"
    assert "/private/tmp/" not in serialized, "Refusing to write machine-local /private/tmp/ path into vault-summary.json"

    out_path.write_text(serialized, encoding="utf-8")
    size_kb = out_path.stat().st_size / 1024
    print(
        f"[OK] Wrote {out_path} ({size_kb:.1f} KB) — "
        f"{summary['metrics']['categories']} categories, "
        f"{summary['metrics']['primary_assets']} assets, "
        f"{summary['metrics']['media_shards']} shards, "
        f"{summary['metrics']['mcp_tools']} MCP tools, "
        f"{summary['metrics']['skills']} skills"
    )

    # 2. Build asset_catalog_slim.json
    slim_path = data_dir / "asset_catalog_slim.json"
    slim_catalog = build_asset_catalog_slim(root)
    slim_serialized = json.dumps(slim_catalog, ensure_ascii=False, separators=(",", ":"))
    assert "/Users/" not in slim_serialized, "Refusing to write machine-local /Users/ path into asset_catalog_slim.json"
    assert "/private/tmp/" not in slim_serialized, "Refusing to write machine-local /private/tmp/ path into asset_catalog_slim.json"

    slim_bytes = slim_serialized.encode("utf-8")
    slim_gz_bytes = gzip.compress(slim_bytes, compresslevel=9)
    raw_mb = len(slim_bytes) / (1024 * 1024)
    gz_kb = len(slim_gz_bytes) / 1024
    assert raw_mb <= 2.2, f"asset_catalog_slim.json exceeded 2.2 MB raw limit: {raw_mb:.2f} MB"
    assert gz_kb <= 700.0, f"asset_catalog_slim.json exceeded 700 KB gzip limit: {gz_kb:.1f} KB"

    slim_path.write_bytes(slim_bytes)
    print(
        f"[OK] Wrote {slim_path} ({raw_mb:.2f} MB raw / {gz_kb:.1f} KB gzip) — "
        f"{slim_catalog['count']} assets, {len(slim_catalog['lexicon_clusters'])} lexicon clusters"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
