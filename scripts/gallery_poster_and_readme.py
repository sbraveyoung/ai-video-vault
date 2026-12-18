#!/usr/bin/env python3
"""Helper for 50-category README.md and 2400x1350 overview.png poster generation."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageOps


def _bin(name: str) -> str:
    brew = Path("/opt/homebrew/bin") / name
    return str(brew) if brew.exists() else (shutil.which(name) or name)


ROOT = Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parents[1]).resolve()
DEVGATE_OVERVIEW = Path.home() / ".local-preview" / "builds" / "ai-video-assets" / "overview.png"
HUB_OVERVIEW = ROOT / "preview_hub" / "overview.png"
FFMPEG = _bin("ffmpeg")
FONT_HEITI = "/System/Library/Fonts/STHeiti Medium.ttc"
FONT_HIRAGINO = "/System/Library/Fonts/Hiragino Sans GB.ttc"

CAT_DESCRIPTIONS: dict[str, str] = {
    "01": "92 无人物自然空镜 + 32 日常实景 + 32 现代四机位套图(8套) + 16 高明度白昼实景 + 32 小红书原生3:4实景 + 80 RGBA 透明UI + 8 V1",
    "02": "80 60s 长配乐(WAV+MP3) + 160 循环 BGM(WAV+MP3) + 36 ACE-Step v1 3.5B 纯器乐(18曲 WAV+MP3) + 50 卡点鼓组 + 60 片头尾标识 + 70 环境底噪 + 300 音效 SFX + 4 VO",
    "03": "80 滤色光效 + 60 LumaMatte 亮度遮罩 60fps H.264 转场（含实测 `visual_cut_peak_sec`）",
    "04": "130 支 60fps 雪/雨/樱花/光束/粒子/火焰特效 MP4 + 40 支免抠 `yuva420p` 透明 WebM",
    "05": "105 套完整 glTF 2.0 `.glb` + `.obj`/`.mtl` + 高清 `_preview.png`（内置 360° 交互预览）",
    "06": "130 款 `33×33×33` `.cube` 电影感与 LOG 还原 3D LUT（全量通过 `ffmpeg lut3d`）+ 10 份实战手册",
    "07": "36 支 9:16 & 16:9 组装示范样片 + 2 支 Autopilot 旗舰实拍演练母带（`demo_37`/`demo_38`，含 48kHz R128 混音）",
    "08": "244 支自然/延时/都市/实景/原生 3:4 立体声 B-Roll + 8 支 Apple Silicon MPS MiniMax H3 实产 B-Roll（零人物零人声）",
    "09": "64 支 6s 无缝周期循环抽象/水墨/赛博/星云动态背景视频",
    "10": "46 张胶片颗粒/纸纹/金属质感底纹 + 24 张分屏/水墨揭幕亮度遮罩 PNG",
    "11": "36 支倒计时/字幕条/频谱/HUD 栏目包装 MP4 + 16 支原生透明 WebM",
    "12": "49 `.ass` + 17 `.srt` + 50 `.json` 抖音/古风/赛博/财经/纪录片与小红书原生 3:4 字幕样式及烧录预设",
    "13": "48 支 1080×1080 360° 悬浮道具无缝旋转 MP4 + 16 支透明 WebM",
    "14": "300 枚国风/HUD/图表/地图/徽章无损矢量 SVG + 1 张缩略图总览",
    "15": "96 份双语提示词与分镜制作宝典 MD + 13 大结构化 JSON 资产库（含 100 集蓝图）",
    "16": "46 Mac MPS ComfyUI JSON + 17 Python CLI（含 MPS H3/ACE-Step 预审脚本）+ 54 Fusion 宏 + 46 XML + 36 AE JSX + 2 指南",
    "17": "160 套零外部 CDN 离线 HTML5/WebGL/Canvas 动态工作室（实时调参导出 WebM/PNG/WAV/SRT）",
    "18": "16 组（32 张）像素级对齐同机位昼夜/晴雨/四季光学对照场景 PNG（I2V/FL2V 专用）",
    "19": "36 张 PBR 俯拍台面/虚拟影棚底板 PNG + 16 支 6s 循环动态演播厅 MP4",
    "20": "6 色彩/锐度校准卡 + 2 支 1kHz 同步打板片头 MP4 + 24 张电影画幅透明遮幅 RGBA PNG",
    "21": "86 张抖音/视频号/小红书(含原生 3:4)/B站 UI 避让安全区蒙版与高点击率空白封面套版 RGBA PNG",
    "22": "56 支柱状/折线/环形/路线/倒计时数据动效 MP4 + 28 支免抠透明 WebM",
    "23": "52 张前景虚化竹叶/樱花/散景 RGBA PNG + 12 MP4 + 16 透明 WebM 动态镜头层",
    "24": "28 支含同步 UI 音效的步骤/评分/三连标注贴片 MP4 + 12 支透明 WebM",
    "25": "100 支 GLSL ES 3.00 片段着色器 + 68 个 macOS 可执行 FFmpeg 滤镜脚本 + 2 份索引",
    "26": "6 引擎 Py（含一键导演 `ai_director_autopilot`/检索/渲染/配音编译/多NLE导出）+ 1 Schema + 1 词库 + 124 配方 + 54 渲染样片",
    "27": "32 张短剧关键证物/信物/细节特写插片 PNG（9:16 & 16:9，零人物）",
    "28": "16 套分题材成套配乐 JSON 清单 + 32 条 `-20 LUFS` 预挖人声槽混音（WAV+MP3）",
    "29": "24 支双拼/三栏/四宫格多屏与 PiP 边框 MP4 + 12 支透明 WebM（含精确 `slot_bboxes_px`）",
    "30": "19 支章节过场卡 + 5 支双窗片尾 MP4 + 8 支透明 WebM（含 `text_safe_bbox_px`）",
    "31": "40 份 BPM 节拍网格切点表 JSON + 40 支音画一体卡点转场套件 MP4",
    "32": "24 份运镜与手持抖动曲线 JSON + 16 支动态参考 MP4 + 8 支透明 WebM",
    "33": "25 条情绪爬升 Riser + 35 条分轨打击乐循环 WAV（48kHz 立体声）",
    "34": "20 支 65mm/35mm/16mm 胶片颗粒与光晕 MP4 + 16 张片门画框 RGBA PNG + 8 调色 SH",
    "35": "28 支黄金三秒片头钩子 MP4 + 16 支原生透明倒计时 WebM",
    "36": "32 条多维室内外空间底噪 Roomtone + 16 条卷积混响脉冲响应 IR WAV（支持 `afir`）",
    "37": "24 支科幻/侦测 HUD 瞄准镜与时间轴 MP4 + 20 支透明 WebM",
    "38": "24 张民国/年代/古风实景 + 16 张年代古风四机位套图(4套) PNG + 16 支动态年代剧 B-Roll MP4",
    "39": "32 支动态几何分屏与划像遮罩 MP4 + 16 张静态 Luma 遮罩 PNG",
    "40": "12 套全编制四轨分离配乐（48 条分轨 WAV + 12 份混音清单 JSON）",
    "41": "80 条短剧高频道具/门窗/茶具/脚步/动作拟音 WAV（含 `sync_peak_sec`）",
    "42": "24 支原生透明栏目字幕条 WebM + 20 支滤色标题底板 MP4",
    "43": "112 份短剧与中视频标准分镜拍摄剧本 MD + 28 份结构化镜头 Cue JSON",
    "44": "40 支原生 `yuva420p` 真透明光学与遮罩转场 WebM（免抠直叠）",
    "45": "50 条片尾声音标识与频道听觉锤 WAV（48kHz 立体声）",
    "46": "28 张非人物信息气泡/金句图文框 RGBA PNG + 20 支动态展开透明 WebM",
    "47": "1 个端到端 AI 剪辑回归套件 CLI + 8 项检索 SLA/画质/音频/连续性基准 JSON",
    "48": "48 份口播气口与停顿蓝图 MD + 24 份 SSML 韵律节奏 Cue JSON",
    "49": "64 枚动态矢量图解 SVG + 28 份 Lottie 关键帧规范 JSON",
    "50": "32 份主流平台发布 SOP MD + 24 套 `pub_profile_*.json` 交付规格 + 5 个 QC/视觉巡检/转码/封面 CLI",
}


def fmt_size(num: int) -> str:
    if num >= 1024 ** 3:
        return f"{num / (1024 ** 3):.2f} GB"
    if num >= 1024 ** 2:
        return f"{num / (1024 ** 2):.2f} MB"
    if num >= 1024:
        return f"{num / 1024:.1f} KB"
    return f"{num} B"


def _extract_frame(video_path: Path, out_jpg: Path, ts: str = "00:00:02.0") -> Path | None:
    try:
        subprocess.run(
            [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-ss", ts, "-i", str(video_path),
             "-frames:v", "1", "-q:v", "2", str(out_jpg)],
            check=True,
        )
        return out_jpg if out_jpg.exists() else None
    except Exception:
        return None


def _make_checker(w: int, h: int, sq: int = 16) -> Image.Image:
    im = Image.new("RGB", (w, h), (22, 27, 40))
    dr = ImageDraw.Draw(im)
    for y in range(0, h, sq):
        for x in range(0, w, sq):
            if ((x // sq) + (y // sq)) % 2 == 0:
                dr.rectangle((x, y, x + sq - 1, y + sq - 1), fill=(36, 44, 62))
    return im


def build_overview_poster(manifest: dict[str, Any]) -> None:
    s = manifest["summary"]
    W, H = 2400, 1350
    canvas = Image.new("RGB", (W, H), (10, 13, 21))
    d = ImageDraw.Draw(canvas)
    f_title = ImageFont.truetype(FONT_HEITI, 42)
    f_sub = ImageFont.truetype(FONT_HIRAGINO, 21)
    f_cap = ImageFont.truetype(FONT_HIRAGINO, 18)
    f_stat_big = ImageFont.truetype(FONT_HEITI, 26)
    f_stat = ImageFont.truetype(FONT_HIRAGINO, 17)

    d.text((54, 22), "50 大类全品类 AI 原生创作资产库（01_–50_ 零空缺 · 1:1 侧车全校验）", font=f_title, fill=(246, 249, 255))
    d.text(
        (54, 80),
        f"{s['total_primary_assets']:,} 主资产 + {s['total_meta_sidecars']:,} 侧车 ({s['total_size_human']}) · "
        f"{s['broll_videos']} B-Roll · {s['luts']} LUT · {s['models_3d']} 3D · {s['svg_vectors']} SVG · "
        f"{s['webgl_canvas_studios']} 工作室 · {s['ai_recipes']} AI剪辑配方",
        font=f_sub,
        fill=(128, 214, 250),
    )

    def pick(glob_dir: str, pat: str, idxs: list[int]) -> list[Path]:
        lst = sorted(p for p in (ROOT / glob_dir).glob(pat) if not p.name.endswith(".meta.json"))
        return [lst[min(i, len(lst) - 1)] for i in idxs] if lst else []

    def overlay_tile(p: Path) -> Image.Image:
        ov = Image.open(p).convert("RGBA")
        bg = _make_checker(560, 260)
        ov_fit = ImageOps.contain(ov, (520, 236), Image.Resampling.LANCZOS)
        bg.paste(ov_fit, ((560 - ov_fit.width) // 2, (260 - ov_fit.height) // 2), ov_fit)
        return bg

    tiles: list[tuple[Image.Image | None, str]] = []
    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        # 1. 01 everyday drama set
        for p in pick("01_images_图片素材/everyday_drama_sets_日常短剧实景空镜", "*.png", [2]):
            tiles.append((Image.open(p).convert("RGB"), f"01 日常实景(32) · {p.stem[7:24]}"))
        # 2. 01 nature scenery
        for p in pick("01_images_图片素材/nature_scenery_自然风光与通用空镜", "*.png", [0]):
            tiles.append((Image.open(p).convert("RGB"), f"01 自然空镜(92) · {p.stem.split('_')[2][:10]}"))
        # 3. 27 story clue macro insert
        for p in pick("27_story_clue_inserts_短剧关键线索道具特写", "*.png", [0]):
            tiles.append((Image.open(p).convert("RGB"), f"27 线索特写(32) · {p.stem[10:26]}"))
        # 4. 38 period drama set
        for p in pick("38_era_period_drama_sets_年代剧与民国古风实景空镜", "*.png", [0]):
            tiles.append((Image.open(p).convert("RGB"), f"38 年代古风(40) · {p.stem[7:24]}"))
        # 5-6. 18 matched day/night pair
        for p in pick("18_matched_scene_pairs_同机位昼夜气象对照场景", "*.png", [0, 1]):
            tiles.append((Image.open(p).convert("RGB"), f"18 同机位对照 · {p.stem.split('_')[2][:9]}"))
        # 7. 19 studio podium / flat-lay plate
        for p in pick("19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面", "plate_*.png", [1]):
            tiles.append((Image.open(p).convert("RGB"), f"19 影棚台面(52) · {p.stem.split('_')[2][:9]}"))
        # 8. 08 dynamic B-Roll frame
        for vp in pick("08_broll_videos_动态自然空镜视频", "*.mp4", [128]):
            fr = _extract_frame(vp, td / "vf_broll.jpg")
            if fr:
                tiles.append((Image.open(fr).convert("RGB"), f"08 动态B-Roll(252) · {vp.stem.split('_')[2][:8]}"))
        # 9. 20 calibration chart
        for p in pick("20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库", "cal_*.png", [1]):
            tiles.append((Image.open(p).convert("RGB"), f"20 色彩基准 · {p.stem.split('_')[2][:9]}"))
        # 10. 21 cover template RGBA
        for p in pick("21_cover_and_thumbnail_templates_高点击率封面模板与安全区", "cover_*.png", [0]):
            tiles.append((overlay_tile(p), f"21 封面安全区(86) · {p.stem.split('_')[2][:8]}"))
        # 11. 23 foreground bokeh RGBA
        for p in pick("23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层", "fg_*.png", [2]):
            tiles.append((overlay_tile(p), f"23 前景虚化(80) · {p.stem.split('_')[2][:8]}"))
        # 12. 34 film gate weave RGBA
        for p in pick("34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库", "gate_*.png", [0]):
            tiles.append((overlay_tile(p), f"34 胶片片门(44) · {p.stem.split('_')[2][:8]}"))
        # 13. 46 caption box RGBA
        for p in pick("46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库", "box_*.png", [0]):
            tiles.append((overlay_tile(p), f"46 信息气泡(48) · {p.stem.split('_')[2][:8]}"))
        # 14. 05 3D model preview
        for p in pick("05_3d_models_3D模型", "*_preview.png", [79]):
            tiles.append((Image.open(p).convert("RGB"), f"05 3D模型({s['models_3d']}套) · {p.stem.split('_')[2][:8]}"))
        # 15. 14 SVG contact sheet
        svg_sheet = ROOT / "14_vector_svg_and_icons_矢量装饰与图标组件/svg_contact_sheet_preview.png"
        if svg_sheet.exists():
            tiles.append((Image.open(svg_sheet).convert("RGB"), f"14 矢量组件 · {s['svg_vectors']} 枚 SVG 装饰与图标"))
        # 16. Grand 50-Category Milestone Card
        tiles.append((None, "01_–50_ 全栈里程碑 · 检索/渲染/回归/多平台质检闭环"))

    cols, rows = 4, 4
    px, py, gx, gy = 54, 134, 22, 20
    tw = (W - px * 2 - gx * (cols - 1)) // cols
    th = (H - py - 34 - gy * (rows - 1)) // rows

    for i, (img, label) in enumerate(tiles[:16]):
        r, c = divmod(i, cols)
        x0, y0 = px + c * (tw + gx), py + r * (th + gy)
        if img is not None:
            fit = ImageOps.fit(img, (tw, th - 34), Image.Resampling.LANCZOS)
            canvas.paste(fit, (x0, y0))
        else:
            d.rectangle((x0, y0, x0 + tw, y0 + th - 34), fill=(17, 26, 46))
            d.text((x0 + 18, y0 + 14), "50 大类 AI 原生全栈里程碑", font=f_stat_big, fill=(247, 203, 114))
            lines = [
                f"• 规模: 50 大类 · {s['total_primary_assets']:,} 主资产 + 1:1 侧车",
                f"• 音频: 02/28/33/36/40/41/45 全栈配乐/分轨/拟音/IR",
                f"• 视觉: {s['luts']} LUT · {s['models_3d']} 3D · {s['svg_vectors']} SVG · 40 Alpha WebM",
                f"• 引擎: 26_ 124 配方 + 47_ 回归 + 50_ 24平台质检",
                f"• 代码: {s['webgl_canvas_studios']} HTML5工作室 · {s['glsl_shaders']} GLSL · {s['ffmpeg_recipes']} SH",
                f"• 校验: ai_meta_validator --strict & verify_assets 0错",
            ]
            for li, ln in enumerate(lines):
                d.text((x0 + 18, y0 + 58 + li * 29), ln, font=f_stat, fill=(208, 226, 252))
        d.rectangle((x0, y0 + th - 34, x0 + tw, y0 + th), fill=(18, 24, 38))
        d.rectangle((x0, y0, x0 + tw, y0 + th), outline=(58, 84, 126), width=2)
        d.text((x0 + 12, y0 + th - 29), label, font=f_cap, fill=(228, 238, 255))

    out_targets = [HUB_OVERVIEW]
    if (Path.home() / ".local-preview").exists():
        out_targets.append(DEVGATE_OVERVIEW)
    for out in out_targets:
        out.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(out, format="PNG", optimize=True)
        print(f"[OK] Saved overview poster -> {out} ({fmt_size(out.stat().st_size)})")


def update_readme(manifest: dict[str, Any]) -> None:
    s = manifest["summary"]
    rows: list[str] = []
    for cat in manifest["categories"]:
        code = cat["code"]
        dname = cat["dir"]
        cnt = cat["primary_asset_count"]
        desc = CAT_DESCRIPTIONS.get(code, cat["name"])
        rows.append(f"| `{dname}/` | **{cnt}** | {desc} |")
    table = "\n".join(rows)

    md = f"""# AI Video Vault — 50 大类全品类 AI 原生视频创作资产库

> 严格零代码画人、默认无人物/无人声安全门禁、100% 确定性校验通过：**{s['total_categories']} 个连续类目（`01_`–`50_` 零空缺）· {s['total_primary_assets']:,} 项主资产 + {s['total_meta_sidecars']:,} 份 1:1 `.meta.json` 侧车（总计 {s['total_files_with_sidecars']:,} 文件 · {s['total_size_human']}）**。
> 全面适配 **AI 自动剪辑 Agent（Antigravity / Claude Code / Codex / Cursor）/ 剪映（CapCut）/ Premiere Pro / Final Cut Pro / DaVinci Resolve / After Effects / Blender / ComfyUI (Mac MPS) / OBS / Seedance / Veo / MiniMax H3 / LTX-2.5**。

- GitHub 开源仓库：
  https://github.com/sbraveyoung/ai-video-vault
- GitHub Releases (`v1.1.0`) 40 个二进制媒体分片：
  https://github.com/sbraveyoung/ai-video-vault/releases/tag/v1.1.0
- 本地交互媒体、AI 语义检索栏与侧车浏览器（`preview_hub/server.py`，支持 HTTP 206 Range、3D 拖拽、`.meta.json` 弹窗、`/api/search` 极速混合检索与 `/api/neural_search` ChromaDB 热守护）：
  http://127.0.0.1:18920/

![50 大类资产总览](./preview_hub/overview.png)

## Quick Start for Humans & AI Agents / 30 秒极速上手

本 Git 仓库为**轻量化代码 + 侧车 + 语义索引架构**（`< 45 MB` 即可克隆全部代码、引擎、配方、文档与 `{s['total_meta_sidecars']:,}` 份 `.meta.json` 语义侧车）；重体积二进制媒体（视频/音频/PNG/3D/LUT）拆分为 **40 个确定性 SHA-256 校验分片**托管于 GitHub Releases `v1.1.0`，按需拉取：

```bash
# 1) 克隆轻量主仓（约 40 MB，含全部 5,428 份 .meta.json、索引、MCP Server 与剪辑引擎）
git clone https://github.com/sbraveyoung/ai-video-vault.git
cd ai-video-vault

# 2) 按需从 GitHub Releases v1.1.0 拉取并 SHA-256 校验二进制媒体分片
python3 scripts/fetch_media_shards.py --list
python3 scripts/fetch_media_shards.py --category 27 --pull          # 单类目快速试用
python3 scripts/fetch_media_shards.py --category 01,02,03,08 --pull # 按场景批量拉取
python3 scripts/fetch_media_shards.py --category all --pull         # 全量 40 分片（~7.7 GB）

# 3) 环境自检与语义检索
python3 scripts/vault_doctor.py
python3 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_asset_retriever.py --query "雨夜霓虹" --aspect 9:16 --top-k 5
```

## 3 Integration Pathways / 三大接入路径

1. **MCP Protocol & Modular Skills（AI Agent 首选）**：
   - 零第三方依赖 JSON-RPC 2.0 stdio 服务：`mcp_server/ai_video_vault_mcp.py`（配置示例 `mcp_server/mcp_config_example.json`），暴露 **10 Tools**（`vault_doctor`、`search_assets`、`vault_neural_search`、`get_asset_sidecar`、`validate_timeline`、`render_timeline`、`compile_voice_timeline`、`export_nle_project`、`run_prepublish_qc`、`run_director_autopilot`）与 **3 Resources**（`vault://manual/agents`、`vault://manual/spec`、`vault://index/router`）。
   - 6 套模块化风格技能包与一键全局部署：`skills/*/SKILL.md` + `scripts/install_global_integration.py`（18 条全局技能软链、4 份 MCP 客户端配置与 `127.0.0.1:18920` 常驻 `LaunchAgent`）。
2. **CLI Engine, Dual Semantic Search & Director Autopilot（Python 流水线）**：
   - **双路语义检索**：`26_/ai_asset_retriever.py`（精确词项 + 238 词簇 + 128 维 SVD `ai_semantic_index.npz`，`<50ms`）与本仓独立 `.venv` 维护的 `.chroma/` ChromaDB + 多语言 MiniLM 跨语言神经索引（`scripts/chroma_search.py` 经 `18920` `/api/neural_search` 热守护 `<100ms` 响应）。
   - **一键导演成片**：`26_/ai_director_autopilot.py` 面向 `douyin_9x16` / `xiaohongshu_3x4` / `wechat_16x9` / `bilibili_16x9` 全本地生成 5 产物套件（时间轴与字幕、R128 成片与 `.receipt.json` 溯源凭证、50_ 深度视觉防遮挡 QC 报告、多 NLE 工程、平台封面与清单）。
3. **Multi-NLE Handoff & Local Preview Hub（专业剪辑师与团队）**：
   - `26_/ai_nle_project_exporter.py` 与 `16_/tools/auto_jianying_draft_builder.py --from-edit-json` 无损导出剪映草稿（`draft_content.json`）、FCPXML 1.10 与 OpenTimelineIO `.otio` 工程；`preview_hub/server.py` 提供本地 206 Range 音视频预览、3D `.glb` 交互旋转与 `.meta.json` 侧车透视。

## Flagship Showcase Rehearsal / 旗舰全自动离线出片演练

- 完整演练报告与一键复现命令：[`examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md`](./examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md)
- 四幕分镜脚本：[`examples/showcase_rehearsal_v1/script_brief.md`](./examples/showcase_rehearsal_v1/script_brief.md)
- 演练双平台成片样片（`07_showcase_demo_成片样片/`）：`demo_37_autopilot_rehearsal_9x16_midnight_neon.mp4`（抖音 9:16，`-14.0 LUFS`，26 PASS / 0 FAIL）与 `demo_38_autopilot_rehearsal_16x9_midnight_neon.mp4`（微信视频号/B站 16:9，`-16.3 LUFS`，26 PASS / 0 FAIL），对应轻量时间轴、字幕、QC 报告、溯源凭证（`.receipt.json`）及剪映/FCPXML/OTIO 工程全部随 Git 仓直接检出。

## AI Agent 与工程入口文档

- 总控手册：[`AGENTS.md`](./AGENTS.md)
- Claude Code 桥接：[`CLAUDE.md`](./CLAUDE.md)
- 引擎接入与合成规范：[`AI_EDITOR_INTEGRATION_SPEC.md`](./AI_EDITOR_INTEGRATION_SPEC.md)
- 开源许可协议：[`LICENSE`](./LICENSE) · 媒体分片清单：`media_shards_manifest.json`
- 全库检索与双语义索引：`ai_catalog_index.jsonl`（{s['total_primary_assets']:,} 行）、`ai_tag_router.json`、128 维离线 SVD 矩阵 `ai_semantic_index.npz` 与 `.chroma/` 神经向量索引

## 50 大分类资产全景总表（`01_`–`50_`）

| 分类目录 | 主资产数 | 核心内容与亮点 |
| :--- | ---: | :--- |
{table}

## 离线工作室、着色器与全链路回归

- **离线工作室与着色器**：`17_` 160 套零 CDN 离线 HTML5/WebGL 工作室在浏览器实时调参导出 WebM/PNG/WAV/SRT；`25_` 100 个 GLSL ES 3.00 着色器与 68 个 macOS FFmpeg 脚本开箱即跑；全库 `.meta.json` 侧车已精简归一并标注 `license_tier` 与 `avoid_tags`。
- **14 项确定性回归与质检**：运行 `47_/run_ai_editor_regression.py --quick`、`50_/ai_prepublish_qc_gate.py --deep --visual-inspect`、`scripts/verify_assets.py` 与 `mcp_server/test_mcp_stdio.py` 验证全链路端到端健康度。
"""
    (ROOT / "README.md").write_text(md, encoding="utf-8")
    print(f"[OK] Updated README.md ({len(md)} chars, {len(rows)} categories)")
