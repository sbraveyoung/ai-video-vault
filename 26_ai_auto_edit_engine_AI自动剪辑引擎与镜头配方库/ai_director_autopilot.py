#!/usr/bin/env python3
"""Turnkey AI Director Autopilot for the 50-Category AI Video Vault.

Orchestrates an end-to-end, 100% local, zero-generative-API production bundle using
strictly verified vault assets (`01_`–`50_`, `contains_people=false`, `contains_vocals=false`):
  1. `timeline.edit.json` + platform-safe `subtitles.ass`
  2. `final_master.mp4` + `final_master.mp4.receipt.json` (rendered + 2-pass EBU R128 mastered)
  3. `qc_report.json` + `visual_contact_sheet.png` (50_ pre-publish QC + visual frame inspector)
  4. `nle_handoff/` (Jianying Pro draft + FCPXML 1.10 + Pixar OTIO)
  5. `platform_cover.png` (Shot-1 hero midpoint + 21_ RGBA frame + Pillow Chinese title)
  6. `bundle_manifest.json` (complete paths, durations, QC verdict, safety audit, timings)

Exposes both importable `run_autopilot(...)` Python API and CLI.
"""

from __future__ import annotations

import argparse
import copy
import datetime as _dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

ENGINE_DIR = Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from ai_asset_retriever import AssetRetriever  # noqa: E402
from ai_nle_project_exporter import export_edit_to_nle  # noqa: E402
from ai_timeline_renderer import render_timeline  # noqa: E402
from voice_to_timeline_compiler import (  # noqa: E402
    compile_voice_to_timeline,
    parse_script,
)

TOOL_VERSION = "1.0.0"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
KEN_BURNS_CYCLE = ("zoom_in", "pan_right", "zoom_out", "pan_left")
FONT_CANDIDATES = (
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
)

CAT12 = "12_subtitle_styles_and_presets_字幕样式与剪辑预设"
CAT16 = "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化"
CAT21 = "21_cover_and_thumbnail_templates_高点击率封面模板与安全区"
CAT50 = "50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库"

PLATFORM_SPECS: dict[str, dict[str, Any]] = {
    "douyin_9x16": {
        "aspect": "9:16",
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "profile_rel": f"{CAT50}/pub_profile_01_douyin_9x16_1080p30.json",
        "default_genre": "suspense",
        "r128_preset": "douyin",
        "max_sub_chars_zh": 10,
        "max_sub_font_px": 56,
    },
    "xiaohongshu_3x4": {
        "aspect": "3:4",
        "width": 1080,
        "height": 1440,
        "fps": 30,
        "profile_rel": f"{CAT50}/pub_profile_17_xiaohongshu_3x4_high_detail_1080x1440.json",
        "default_genre": "lifestyle",
        "r128_preset": "douyin",
        "max_sub_chars_zh": 12,
        "max_sub_font_px": 52,
    },
    "wechat_16x9": {
        "aspect": "16:9",
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "profile_rel": f"{CAT50}/pub_profile_04_wechat_channels_16x9.json",
        "default_genre": "tech_explainer",
        "r128_preset": "wechat",
        "max_sub_chars_zh": 20,
        "max_sub_font_px": 50,
    },
    "bilibili_16x9": {
        "aspect": "16:9",
        "width": 1920,
        "height": 1080,
        "fps": 60,
        "profile_rel": f"{CAT50}/pub_profile_07_bilibili_16x9_1080p60.json",
        "default_genre": "tech_explainer",
        "r128_preset": "bilibili",
        "max_sub_chars_zh": 20,
        "max_sub_font_px": 50,
    },
}

PLATFORM_ALIASES: dict[str, str] = {
    "douyin": "douyin_9x16",
    "douyin_9x16": "douyin_9x16",
    "9x16": "douyin_9x16",
    "9:16": "douyin_9x16",
    "xiaohongshu": "xiaohongshu_3x4",
    "xiaohongshu_3x4": "xiaohongshu_3x4",
    "xhs": "xiaohongshu_3x4",
    "xhs_3x4": "xiaohongshu_3x4",
    "3x4": "xiaohongshu_3x4",
    "3:4": "xiaohongshu_3x4",
    "wechat": "wechat_16x9",
    "wechat_16x9": "wechat_16x9",
    "wechat_channels": "wechat_16x9",
    "16x9": "wechat_16x9",
    "16:9": "wechat_16x9",
    "bilibili": "bilibili_16x9",
    "bilibili_16x9": "bilibili_16x9",
    "bili": "bilibili_16x9",
}

GENRE_CONFIGS: dict[str, dict[str, Any]] = {
    "suspense": {
        "voice_genre": "suspense",
        "visual_cats": "08,01,27",
        "visual_query": "悬疑 暗夜 雨夜 办公室 走廊 霓虹 商战",
        "bgm_query": "悬疑 紧张 暗夜 剧情 suspense tension",
        "amb_query": "雨夜 室内 办公室 城市 夜晚 roomtone",
        "sfx_query": "冲击 悬念 低音 门锁 心跳 impact boom",
        "trans_query": "闪白 故障 漏光 glitch light",
        "lut_query": "悬疑 青橙 冷调 电影 teal noir",
        "lut_intensity": 0.45,
        "sub_presets": {
            "9:16": f"{CAT12}/preset_01_抖音高能爆款黄白粗体描边_9x16.ass",
            "3:4": f"{CAT12}/preset_50_小红书极简杂志留白_3x4.ass",
            "16:9": f"{CAT12}/preset_05_电影宽银幕中英双语暖白_16x9.ass",
        },
        "cover_frames": {
            "9:16": f"{CAT21}/cover_31_悬疑红警胶片边框_SuspenseRedAlert_9x16.png",
            "3:4": f"{CAT21}/cover_20_复古英文报刊头版质感3比4框_VintageNewspaper_3x4.png",
            "16:9": f"{CAT21}/cover_32_悬疑红警胶片边框_SuspenseRedAlert_16x9.png",
        },
        "title_fill": (255, 245, 224),
        "accent_fill": (244, 198, 92),
    },
    "period": {
        "voice_genre": "period",
        "visual_cats": "38,08,01,27",
        "visual_query": "古风 民国 庭院 书房 茶楼 烛光",
        "bgm_query": "古风 宫廷 民国 权谋 palace traditional",
        "amb_query": "庭院 烛火 古建筑 细雨 茶室 roomtone",
        "sfx_query": "火漆 纸张 印章 摆钟 古风 foley",
        "trans_query": "水墨 胶片 漏光 ink",
        "lut_query": "古风 暖调 胶片 琥珀 warm film",
        "lut_intensity": 0.42,
        "sub_presets": {
            "9:16": f"{CAT12}/preset_02_古风仙侠衬线烫金柔光_9x16.ass",
            "3:4": f"{CAT12}/preset_50_小红书极简杂志留白_3x4.ass",
            "16:9": f"{CAT12}/preset_34_大唐史诗烫金大字_16x9.ass",
        },
        "cover_frames": {
            "9:16": f"{CAT21}/cover_33_古风鎏金水墨御卷边框_AncientImperialScroll_9x16.png",
            "3:4": f"{CAT21}/cover_20_复古英文报刊头版质感3比4框_VintageNewspaper_3x4.png",
            "16:9": f"{CAT21}/cover_34_古风鎏金水墨御卷边框_AncientImperialScroll_16x9.png",
        },
        "title_fill": (252, 236, 196),
        "accent_fill": (232, 186, 108),
    },
    "lifestyle": {
        "voice_genre": "healing",
        "visual_cats": "08,01",
        "visual_query": "阳光 咖啡 原木 洞石 展台 治愈 日常",
        "bgm_query": "治愈 温暖 轻快 生活 抒情 healing warm",
        "amb_query": "咖啡馆 晨光 室内 微风 自然 roomtone",
        "sfx_query": "茶杯 纸张 轻柔 过渡 gentle whoosh",
        "trans_query": "漏光 柔光 渐变 light",
        "lut_query": "温暖 胶片 奶油 日系 warm film",
        "lut_intensity": 0.32,
        "sub_presets": {
            "9:16": f"{CAT12}/preset_06_治愈系奶油柔和微阴影_9x16.ass",
            "3:4": f"{CAT12}/preset_49_小红书奶油种草标题_3x4.ass",
            "16:9": f"{CAT12}/preset_14_浪漫旅拍柔光手写风_16x9.ass",
        },
        "cover_frames": {
            "9:16": f"{CAT21}/cover_39_高奢极简白金画刊边框_LuxuryWhiteGold_9x16.png",
            "3:4": f"{CAT21}/cover_25_暖杏奶油治愈系圆角3比4框_WarmCreamHealing_3x4.png",
            "16:9": f"{CAT21}/cover_40_高奢极简白金画刊边框_LuxuryWhiteGold_16x9.png",
        },
        "title_fill": (255, 252, 245),
        "accent_fill": (248, 224, 186),
    },
    "tech_explainer": {
        "voice_genre": "explainer",
        "visual_cats": "08,01",
        "visual_query": "科技 中庭 现代 建筑 数据 未来 城市",
        "bgm_query": "科技 科普 财经 商业 节奏 explainer tech",
        "amb_query": "科技 室内 空间 办公 空调 roomtone",
        "sfx_query": "提示 弹窗 科技 机械 click whoosh",
        "trans_query": "扫描 几何 赛博 划像 sweep",
        "lut_query": "科技 财经 冷蓝 现代 cool clean",
        "lut_intensity": 0.35,
        "sub_presets": {
            "9:16": f"{CAT12}/preset_16_科技全息青色扫描_9x16.ass",
            "3:4": f"{CAT12}/preset_50_小红书极简杂志留白_3x4.ass",
            "16:9": f"{CAT12}/preset_04_视频号极简知识黑底白字卡片_16x9.ass",
        },
        "cover_frames": {
            "9:16": f"{CAT21}/cover_35_科技霓虹青赛博角标边框_TechNeonCyanCyber_9x16.png",
            "3:4": f"{CAT21}/cover_17_好物测评对比双栏红蓝角框_ProductCompareFrame_3x4.png",
            "16:9": f"{CAT21}/cover_36_科技霓虹青赛博角标边框_TechNeonCyanCyber_16x9.png",
        },
        "title_fill": (244, 252, 255),
        "accent_fill": (96, 224, 255),
    },
}


def default_repo_root() -> Path:
    env_root = os.environ.get("AI_VIDEO_VAULT_ROOT")
    if env_root:
        return Path(env_root).expanduser().resolve()
    if (ENGINE_DIR / "ai_catalog_index.jsonl").exists():
        return ENGINE_DIR
    return ENGINE_DIR.parent


def resolve_bin(name: str) -> str:
    brew = Path("/opt/homebrew/bin") / name
    if brew.is_file():
        return str(brew)
    found = shutil.which(name)
    if found:
        return found
    raise FileNotFoundError(f"Required binary not found: {name}")


def normalize_platform(platform: str | None) -> str:
    raw = str(platform or "douyin_9x16").strip().lower()
    if raw in PLATFORM_ALIASES:
        return PLATFORM_ALIASES[raw]
    valid = ", ".join(sorted(PLATFORM_SPECS.keys()))
    raise ValueError(f"Unsupported platform '{platform}'. Choose from: {valid}")


def infer_genre(
    genre: str | None,
    *,
    platform_key: str,
    prompt: str | None = None,
    title: str | None = None,
    room_pack: str | None = None,
) -> str:
    if genre:
        g = genre.strip().lower()
        if g in GENRE_CONFIGS:
            return g
        if any(k in g for k in ("period", "era", "ancient", "palace", "古风", "民国", "年代")):
            return "period"
        if any(k in g for k in ("life", "heal", "warm", "food", "coffee", "travel", "vlog", "生活", "治愈", "种草")):
            return "lifestyle"
        if any(k in g for k in ("tech", "explain", "data", "finance", "macro", "scifi", "科普", "科技", "财经", "数据")):
            return "tech_explainer"
        return "suspense"

    if room_pack and room_pack.strip().lower().startswith("era"):
        return "period"
    blob = f"{prompt or ''} {title or ''}".lower()
    if any(k in blob for k in ("古风", "民国", "朝堂", "宫廷", "茶楼", "书院", "酒楼", "玉玺")):
        return "period"
    if any(k in blob for k in ("算力", "供应链", "宏观", "数据", "图表", "科普", "芯片", "科技中庭", "架构", "财经")):
        return "tech_explainer"
    if any(k in blob for k in ("手冲", "咖啡", "阳光", "洞石", "原木", "治愈", "美学", "日常", "家居", "种草")):
        return "lifestyle"
    if any(k in blob for k in ("悬疑", "密会", "对峙", "董事局", "总裁", "雨夜", "凶手", "线索", "反转")):
        return "suspense"
    return str(PLATFORM_SPECS[platform_key]["default_genre"])


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _safe_slug(text: str | None, fallback: str = "autopilot_bundle") -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(text or "")).strip("_")
    return s[:48] or fallback


def _fmt_ass_time(sec: float) -> str:
    s = max(0.0, float(sec))
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    cs = int(round((s % 60.0) * 100))
    if cs >= 6000:
        m += 1
        cs -= 6000
    if m >= 60:
        h += 1
        m -= 60
    return f"{h}:{m:02d}:{cs // 100:02d}.{cs % 100:02d}"


def _wrap_zh_line(text: str, max_chars: int) -> str:
    s = re.sub(r"\s+", " ", str(text or "").strip())
    if len(s) <= max_chars:
        return s
    mid = len(s) // 2
    best = -1
    best_dist = 999
    for idx, ch in enumerate(s):
        if ch in "，。！？；：、· " and 2 <= idx <= len(s) - 2:
            d = abs(idx - mid)
            if d < best_dist:
                best_dist = d
                best = idx + (0 if ch == " " else 1)
    if best > 0:
        left, right = s[:best].strip(), s[best:].strip()
        if left and right:
            return f"{left}\n{right}"
    return f"{s[:mid].strip()}\n{s[mid:].strip()}"


def _danger_clearances(profile: dict[str, Any], width: int, height: int) -> tuple[int, int]:
    """Return (top_clearance_px, bottom_clearance_px) safely outside ui_danger_zones_px."""
    top_h = 0
    bot_h = 0
    for dz in profile.get("ui_danger_zones_px") or []:
        bx, by, bw, bh = [int(v) for v in dz["bbox"]]
        if by <= 4 and bw >= width * 0.5:
            top_h = max(top_h, by + bh)
        if by + bh >= height - 4 and bw >= width * 0.5:
            bot_h = max(bot_h, height - by)
    return top_h + 28, bot_h + 32


def write_platform_safe_ass(
    *,
    preset_abs: Path,
    out_ass: Path,
    cues: list[dict[str, Any]],
    profile: dict[str, Any],
    platform_key: str,
) -> tuple[Path, list[dict[str, Any]]]:
    """Emit a standalone .ass derived from a 12_ preset with MarginV lifted clear of UI danger zones."""
    pspec = PLATFORM_SPECS[platform_key]
    w, h = int(pspec["width"]), int(pspec["height"])
    top_clr, bot_clr = _danger_clearances(profile, w, h)
    max_fs = int(pspec["max_sub_font_px"])
    max_chars = int(pspec["max_sub_chars_zh"])

    raw = preset_abs.read_text(encoding="utf-8-sig", errors="ignore") if preset_abs.is_file() else ""
    play_res_y = h
    for ln in raw.splitlines():
        if ln.strip().lower().startswith("playresy:"):
            try:
                play_res_y = max(1, int(float(ln.split(":", 1)[1].strip())))
            except ValueError:
                pass
    scale_y = h / float(play_res_y)

    hdr_lines: list[str] = []
    style_fmt: list[str] = []
    style_names: list[str] = []
    for ln in raw.splitlines():
        st = ln.strip()
        if st.lower() == "[events]":
            break
        if st.lower().startswith("playresx:"):
            hdr_lines.append(f"PlayResX: {w}")
        elif st.lower().startswith("playresy:"):
            hdr_lines.append(f"PlayResY: {h}")
        elif st.lower().startswith("format:") and not style_fmt:
            style_fmt = [x.strip().lower() for x in st.split(":", 1)[1].split(",")]
            hdr_lines.append(ln)
        elif st.lower().startswith("style:") and style_fmt:
            vals = [x.strip() for x in st.split(":", 1)[1].split(",")]
            row = dict(zip(style_fmt, vals))
            sname = row.get("name", "Main")
            style_names.append(sname)
            fs = min(max_fs, max(28, int(round(float(row.get("fontsize", 54)) * scale_y))))
            align = int(float(row.get("alignment", 2)))
            mv = int(round(float(row.get("marginv", 120)) * scale_y))
            if align in (7, 8, 9):
                mv = max(mv, top_clr)
            elif align in (1, 2, 3):
                mv = max(mv, bot_clr)
            else:
                align = 2
                mv = max(mv, bot_clr)
            row["fontsize"] = str(fs)
            row["alignment"] = str(align)
            row["marginv"] = str(mv)
            hdr_lines.append("Style: " + ",".join(row.get(k, "") for k in style_fmt))
        else:
            hdr_lines.append(ln)

    if not style_names:
        hdr_lines = [
            "[Script Info]",
            "ScriptType: v4.00+",
            f"PlayResX: {w}",
            f"PlayResY: {h}",
            "ScaledBorderAndShadow: yes",
            "WrapStyle: 1",
            "YCbCr Matrix: TV.709",
            "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            f"Style: Main,STHeiti Medium,{max_fs},&H00FFFFFF,&H0026D8FF,&H0012100E,&H88000000,-1,0,0,0,100,100,2,0,1,4,2,2,64,64,{bot_clr},1",
        ]
        style_names = ["Main"]

    main_style = "Main" if "Main" in style_names else style_names[0]
    sub_style = "Sub" if "Sub" in style_names else main_style
    ev_lines = [
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    cleaned: list[dict[str, Any]] = []
    for i, c in enumerate(cues):
        txt = _wrap_zh_line(str(c.get("text") or ""), max_chars)
        if not txt:
            continue
        s = round(max(0.0, float(c.get("start", 0.0))), 3)
        e = round(max(s + 0.25, float(c.get("end", s + 2.5))), 3)
        st_name = str(c.get("style") or (main_style if i in (0, len(cues) - 1) else sub_style))
        if st_name not in style_names:
            st_name = main_style
        ass_txt = "{\\fad(60,60)}" + txt.replace("\n", "\\N")
        ev_lines.append(
            f"Dialogue: 0,{_fmt_ass_time(s)},{_fmt_ass_time(e)},{st_name},,0,0,0,,{ass_txt}"
        )
        cleaned.append({"start": s, "end": e, "style": st_name, "text": txt})

    out_ass.parent.mkdir(parents=True, exist_ok=True)
    out_ass.write_text("\n".join(hdr_lines).rstrip() + "\n\n" + "\n".join(ev_lines) + "\n", encoding="utf-8")
    return out_ass, cleaned


def _derive_narrative_beats(
    *,
    prompt: str | None,
    title: str | None,
    subtitle: str | None,
    script_path: Path | None,
    n_shots: int = 4,
) -> list[dict[str, Any]]:
    if script_path is not None and script_path.is_file():
        parsed = parse_script(script_path=script_path)
        if parsed:
            return parsed[: max(n_shots, 6)]
    t_main = (title or "").strip()
    t_sub = (subtitle or "").strip()
    p_clean = re.sub(r"\s+", " ", (prompt or "").strip())
    chunks = [c.strip() for c in re.split(r"[，,。！？；;、|/]+", p_clean) if c.strip()]
    texts: list[str] = []
    if t_main:
        texts.append(t_main)
    if t_sub:
        texts.append(t_sub)
    for ch in chunks:
        if ch not in texts:
            texts.append(ch)
    fallbacks = [
        t_main or "黄金开场 · 沉浸定场",
        "空间细节缓缓展开",
        "核心线索层层推进",
        "高能收束 · 余韵留白",
    ]
    while len(texts) < n_shots:
        texts.append(fallbacks[len(texts) % len(fallbacks)])
    return [{"text": t, "query": p_clean or t} for t in texts[:n_shots]]


def _pick_room_pack_shots(
    retriever: AssetRetriever,
    room_pack: str,
    *,
    repo_root: Path,
) -> list[dict[str, Any]]:
    res = retriever.search(
        room_pack=room_pack,
        no_people=True,
        no_vocals=True,
        top_k=8,
    )
    hits = [
        r
        for r in res.get("results", [])
        if str(r.get("compositing_mode") or "").lower() == "direct_track"
        and (repo_root / r["relative_path"]).is_file()
    ]
    if not hits:
        raise ValueError(f"No verified non-human assets found for room_pack='{room_pack}'.")
    return hits[:4]


def _pick_prompt_shots(
    retriever: AssetRetriever,
    *,
    aspect: str,
    genre_cfg: dict[str, Any],
    prompt: str | None,
    n_shots: int,
    repo_root: Path,
) -> list[dict[str, Any]]:
    q_main = f"{prompt or ''} {genre_cfg['visual_query']}".strip()
    pool: list[dict[str, Any]] = []
    seen_rel: set[str] = set()

    queries = [
        (genre_cfg["visual_cats"], aspect, q_main, 24),
        ("08,01,38", aspect, prompt or genre_cfg["visual_query"], 24),
        ("08,01,38", aspect, None, 32),
        ("08,01,38", None, q_main, 24),
    ]
    for cats, ar, q, k in queries:
        res = retriever.search(
            category=cats,
            aspect=ar,
            compositing_mode="direct_track",
            query=q,
            luma_min=20.0,
            luma_max=235.0,
            no_people=True,
            no_vocals=True,
            top_k=k,
        )
        for rec in res.get("results", []):
            rel = str(rec.get("relative_path") or "")
            ext = Path(rel).suffix.lower()
            if rel in seen_rel or ext not in (IMAGE_EXTS | {".mp4", ".mov"}):
                continue
            if not (repo_root / rel).is_file():
                continue
            seen_rel.add(rel)
            pool.append(rec)
        if len(pool) >= n_shots * 4:
            break

    if not pool:
        raise RuntimeError(f"No verified non-human direct_track shots available for aspect={aspect}.")

    # Prefer diverse scenes: avoid picking a still + B-roll pair with identical mean_luma & scene
    picked: list[dict[str, Any]] = []
    used_luma_sig: set[tuple[int, str]] = set()
    used_paths: set[str] = set()

    def _luma_ok(cand: dict[str, Any], anchor: float | None) -> bool:
        if anchor is None or cand.get("mean_luma") is None:
            return True
        return abs(float(cand["mean_luma"]) - anchor) <= 95.0

    # Pick shot 1 prioritizing crisp dynamic B-roll (.mp4) when available at top ranks
    top_slice = pool[: min(6, len(pool))]
    first = next((c for c in top_slice if str(c["relative_path"]).lower().endswith(".mp4")), pool[0])
    picked.append(first)
    used_paths.add(first["relative_path"])
    if first.get("mean_luma") is not None:
        used_luma_sig.add((int(round(float(first["mean_luma"]) * 10)), str(first.get("color_temp") or "")))

    anchor_luma = float(first["mean_luma"]) if first.get("mean_luma") is not None else None

    for relax in (False, True):
        for cand in pool:
            if len(picked) >= n_shots:
                break
            rel = cand["relative_path"]
            if rel in used_paths:
                continue
            lsig = (
                (int(round(float(cand["mean_luma"]) * 10)), str(cand.get("color_temp") or ""))
                if cand.get("mean_luma") is not None
                else None
            )
            if not relax:
                if lsig is not None and lsig in used_luma_sig:
                    continue
                if not _luma_ok(cand, anchor_luma):
                    continue
            picked.append(cand)
            used_paths.add(rel)
            if lsig is not None:
                used_luma_sig.add(lsig)
            if cand.get("mean_luma") is not None:
                anchor_luma = float(cand["mean_luma"])

    return picked[:n_shots]


def _pick_first_file(
    retriever: AssetRetriever,
    repo_root: Path,
    attempts: list[dict[str, Any]],
    *,
    exts: set[str] | None = None,
    modes: set[str] | None = None,
    exclude_paths: set[str] | None = None,
) -> dict[str, Any] | None:
    excl = exclude_paths or set()
    for kw in attempts:
        res = retriever.search(no_people=True, no_vocals=True, **kw)
        for rec in res.get("results", []):
            rel = str(rec.get("relative_path") or "")
            if not rel or rel in excl:
                continue
            if exts and Path(rel).suffix.lower() not in exts:
                continue
            if modes and str(rec.get("compositing_mode") or "").lower() not in modes:
                continue
            if (repo_root / rel).is_file():
                return rec
    return None


def _select_cover_frame(
    *,
    platform_key: str,
    genre_key: str,
    profile: dict[str, Any],
    repo_root: Path,
) -> tuple[Path, list[int]]:
    aspect = PLATFORM_SPECS[platform_key]["aspect"]
    g_cand = GENRE_CONFIGS[genre_key]["cover_frames"].get(aspect)
    prof_cands = list((profile.get("cover_spec") or {}).get("frame_template_assets") or [])
    chosen: Path | None = None
    for rel in [g_cand, *prof_cands]:
        if rel and (repo_root / rel).is_file():
            chosen = (repo_root / rel).resolve()
            break
    if chosen is None:
        cat21 = repo_root / CAT21
        tag = aspect.replace(":", "x")
        cands = sorted(cat21.glob(f"cover_*_{tag}.png")) or sorted(cat21.glob("cover_*.png"))
        if not cands:
            raise FileNotFoundError(f"No 21_ RGBA cover frame found for aspect {aspect}.")
        chosen = cands[0].resolve()

    w, h = int(PLATFORM_SPECS[platform_key]["width"]), int(PLATFORM_SPECS[platform_key]["height"])
    vp = list((profile.get("cover_spec") or {}).get("title_safe_bbox_px") or [int(w * 0.08), int(h * 0.14), int(w * 0.84), int(h * 0.72)])
    meta_p = Path(f"{chosen}.meta.json")
    if meta_p.is_file():
        try:
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            tvp = (meta.get("measured_tech") or {}).get("transparent_viewport_bbox")
            if isinstance(tvp, list) and len(tvp) == 4 and tvp[2] >= w * 0.35 and tvp[3] >= h * 0.35:
                vp = [int(v) for v in tvp]
        except Exception:
            pass
    return chosen, vp


def _select_subtitle_preset_path(
    *,
    platform_key: str,
    genre_key: str,
    repo_root: Path,
) -> Path:
    aspect = PLATFORM_SPECS[platform_key]["aspect"]
    rel = GENRE_CONFIGS[genre_key]["sub_presets"].get(aspect)
    if rel and (repo_root / rel).is_file():
        return (repo_root / rel).resolve()
    cat12 = repo_root / CAT12
    tag = aspect.replace(":", "x")
    cands = sorted(cat12.glob(f"preset_*_{tag}.ass")) or sorted(cat12.glob("preset_*.ass"))
    if not cands:
        raise FileNotFoundError(f"No 12_ .ass subtitle preset found for aspect {aspect}.")
    return cands[0].resolve()


def _attach_aux_layers(
    *,
    retriever: AssetRetriever,
    repo_root: Path,
    platform_key: str,
    genre_key: str,
    profile: dict[str, Any],
    shots: list[dict[str, Any]],
    prompt: str | None,
) -> tuple[dict[str, Any] | None, list[dict[str, Any]], dict[str, Any]]:
    """Select verified transitions, subtle LUT, optional safe 22_ overlay, BGM, ambience, and SFX."""
    pspec = PLATFORM_SPECS[platform_key]
    aspect = pspec["aspect"]
    w, h = int(pspec["width"]), int(pspec["height"])
    gcfg = GENRE_CONFIGS[genre_key]

    # Attach peak-aligned transitions between shots (zero timeline drift via micro_xfade=0.0)
    used_trans: set[str] = set()
    for i in range(len(shots) - 1):
        tr = _pick_first_file(
            retriever,
            repo_root,
            [
                {"category": "44,03", "aspect": aspect, "query": gcfg["trans_query"], "top_k": 16},
                {"category": "44,03", "aspect": aspect, "query": None, "top_k": 16},
                {"category": "03", "aspect": None, "query": gcfg["trans_query"], "top_k": 16},
                {"category": "03", "aspect": None, "query": None, "top_k": 16},
            ],
            modes={"alpha_over", "screen_blend"},
            exclude_paths=used_trans,
        )
        if tr:
            used_trans.add(tr["relative_path"])
            shots[i]["transition_out"] = {
                "type": "auto",
                "path": tr["relative_path"],
                "micro_xfade": 0.0,
                "opacity": 0.72,
                "use_audio": False,
            }

    # Subtle 06_ LUT
    global_lut: dict[str, Any] | None = None
    lut = _pick_first_file(
        retriever,
        repo_root,
        [
            {"category": "06", "compositing_mode": "lut3d_grade", "query": gcfg["lut_query"], "top_k": 10},
            {"category": "06", "compositing_mode": "lut3d_grade", "query": None, "top_k": 10},
        ],
        exts={".cube"},
    )
    if lut:
        global_lut = {
            "path": lut["relative_path"],
            "intensity": float(gcfg["lut_intensity"]),
            "stage": "pre_overlays",
        }

    # Optional safe 22_ transparent WebM infographic overlay for tech/data explainers
    overlays: list[dict[str, Any]] = []
    total_dur = sum(float(s.get("duration") or 3.0) for s in shots)
    want_chart = genre_key == "tech_explainer" or any(
        k in (prompt or "") for k in ("数据", "图表", "宏观", "指标", "算力", "科普")
    )
    if want_chart and total_dur >= 6.0:
        chart = _pick_first_file(
            retriever,
            repo_root,
            [
                {"category": "22", "aspect": aspect, "compositing_mode": "alpha_over", "has_alpha": True, "query": prompt or "宏观 数据 科技 仪表", "top_k": 12},
                {"category": "22", "aspect": aspect, "compositing_mode": "alpha_over", "has_alpha": True, "query": None, "top_k": 12},
            ],
            exts={".webm"},
        )
        if chart:
            sb = profile.get("ui_safe_bbox_px") or [int(w * 0.06), int(h * 0.14), int(w * 0.86), int(h * 0.70)]
            ow = int(round(sb[2] * 0.44)) // 2 * 2
            oh = int(round(ow * (9.0 / 16.0 if aspect == "16:9" else 1.0))) // 2 * 2
            oh = min(oh, int(round(sb[3] * 0.48)) // 2 * 2)
            ox = int(sb[0] + sb[2] - ow - 24)
            oy = int(sb[1] + 24)
            ov_start = round(float(shots[0].get("duration") or 3.0) + 0.35, 3)
            ov_end = round(min(total_dur - 0.6, ov_start + 4.2), 3)
            if ov_end - ov_start >= 1.5:
                overlays.append({
                    "path": chart["relative_path"],
                    "mode": "alpha_over",
                    "start": ov_start,
                    "end": ov_end,
                    "x": ox,
                    "y": oy,
                    "width": ow,
                    "height": oh,
                    "scale_mode": "contain",
                    "opacity": 0.90,
                    "loop": False,
                })

    # Audio: BGM (28_ voice-pocket -> 02_), Ambience (36_ -> 02_), Cut SFX (41_ -> 02_)
    bgm = _pick_first_file(
        retriever,
        repo_root,
        [
            {"category": "28", "compositing_mode": "audio_bed_voice_pocket", "query": gcfg["bgm_query"], "min_dur": 10.0, "top_k": 10},
            {"category": "02", "compositing_mode": "audio_bus", "query": gcfg["bgm_query"], "min_dur": 12.0, "top_k": 12},
            {"category": "02", "compositing_mode": "audio_bus", "min_dur": 12.0, "top_k": 12},
        ],
        exts={".wav", ".mp3", ".m4a", ".flac"},
    )
    if not bgm:
        raise RuntimeError("No verified non-vocal BGM found in categories 28_ or 02_.")

    amb = _pick_first_file(
        retriever,
        repo_root,
        [
            {"category": "36", "compositing_mode": "audio_bus", "query": gcfg["amb_query"], "min_dur": 5.0, "top_k": 10},
            {"category": "02", "compositing_mode": "audio_bus", "query": f"ambience 环境 底噪 {gcfg['amb_query']}", "min_dur": 5.0, "top_k": 10},
        ],
        exts={".wav", ".mp3"},
        exclude_paths={bgm["relative_path"]},
    )

    sfx_list: list[dict[str, Any]] = []
    used_sfx: set[str] = {bgm["relative_path"]}
    if amb:
        used_sfx.add(amb["relative_path"])
    for cut_idx in range(1, min(len(shots), 4)):
        sfx = _pick_first_file(
            retriever,
            repo_root,
            [
                {"category": "41,02", "compositing_mode": "audio_bus", "max_dur": 4.0, "query": gcfg["sfx_query"], "top_k": 15},
                {"category": "41", "compositing_mode": "audio_bus", "max_dur": 4.0, "query": None, "top_k": 15},
            ],
            exts={".wav", ".mp3"},
            exclude_paths=used_sfx,
        )
        if sfx:
            used_sfx.add(sfx["relative_path"])
            sfx_list.append({
                "path": sfx["relative_path"],
                "at": f"cut:{cut_idx}",
                "align_peak": True,
                "gain_db": -18.0,
            })

    target_lufs = float(profile.get("target_lufs", -14.0))
    target_tp = round(min(-1.8, float(profile.get("true_peak_dbtp", -1.5)) - 0.3), 2)
    target_lra = min(10.0, float(profile.get("lra_max_lu", 11.0)))

    bgm_gain = 0.0 if str(bgm["relative_path"]).startswith("28_") else -10.0
    audio_cfg: dict[str, Any] = {
        "bgm": {
            "path": bgm["relative_path"],
            "gain_db": bgm_gain,
            "loop": True,
            "fade_in": 0.30,
            "fade_out": 0.55,
        },
        "master": {
            "target_lufs": target_lufs,
            "true_peak_db": target_tp,
            "lra": target_lra,
        },
    }
    if amb:
        audio_cfg["ambience"] = {
            "path": amb["relative_path"],
            "gain_db": -26.0,
            "loop": True,
            "fade_in": 0.25,
            "fade_out": 0.45,
        }
    if sfx_list:
        audio_cfg["sfx"] = sfx_list

    return global_lut, overlays, audio_cfg


def _build_timeline_and_subtitles(
    *,
    repo_root: Path,
    out_dir: Path,
    platform_key: str,
    genre_key: str,
    profile: dict[str, Any],
    prompt: str | None,
    script_path: Path | None,
    recipe_path: Path | None,
    voice_path: Path | None,
    room_pack: str | None,
    title: str | None,
    subtitle: str | None,
    ffmpeg_bin: str,
) -> tuple[dict[str, Any], Path, Path]:
    """Assemble timeline.edit.json + platform-safe subtitles.ass using strictly verified vault assets."""
    pspec = PLATFORM_SPECS[platform_key]
    w, h, fps, aspect = int(pspec["width"]), int(pspec["height"]), int(pspec["fps"]), pspec["aspect"]
    target_lufs = float(profile.get("target_lufs", -14.0))
    target_tp = round(min(-2.0, float(profile.get("true_peak_dbtp", -1.5)) - 0.5), 2)
    target_lra = min(10.0, float(profile.get("lra_max_lu", 11.0)))
    sub_preset_abs = _select_subtitle_preset_path(platform_key=platform_key, genre_key=genre_key, repo_root=repo_root)
    out_tl = out_dir / "timeline.edit.json"
    out_ass = out_dir / "subtitles.ass"
    retriever = AssetRetriever(repo_root=repo_root)

    if recipe_path is not None:
        raw_tl = json.loads(recipe_path.read_text(encoding="utf-8"))
        timeline = copy.deepcopy(raw_tl)
        timeline["canvas"] = {"width": w, "height": h, "fps": fps, "aspect_ratio": aspect}
        timeline.setdefault("video_master", {"crf": 18, "preset": "medium", "fade_in": 0.25, "fade_out": 0.35})
        aud = timeline.setdefault("audio", {})
        aud["master"] = {"target_lufs": target_lufs, "true_peak_db": target_tp, "lra": target_lra}
        sub_cfg = timeline.get("subtitles") or {}
        orig_preset = sub_preset_abs
        if sub_cfg.get("path"):
            cand_p = Path(sub_cfg["path"])
            cand_abs = cand_p if cand_p.is_absolute() else (repo_root / cand_p)
            if cand_abs.is_file():
                orig_preset = cand_abs.resolve()
        cues = list(sub_cfg.get("lines") or [])
        if not cues:
            cues = [{"start": 0.6, "end": 3.4, "style": "Main", "text": title or timeline.get("title_zh") or "AI 自动成片"}]
        ass_path, safe_lines = write_platform_safe_ass(
            preset_abs=orig_preset, out_ass=out_ass, cues=cues, profile=profile, platform_key=platform_key
        )
        timeline["subtitles"] = {"path": str(ass_path.resolve()), "lines": safe_lines}
    elif voice_path is not None:
        compiled = compile_voice_to_timeline(
            voice_path=voice_path,
            script_path=script_path,
            script_text=None if script_path else (prompt or title),
            out_edit_json=out_tl,
            out_ass=out_ass,
            aspect=aspect,
            fps=fps,
            genre=GENRE_CONFIGS[genre_key]["voice_genre"],
            subtitle_style=str(sub_preset_abs),
            title_zh=title,
            repo_root=repo_root,
            ffmpeg_bin=ffmpeg_bin,
        )
        timeline = compiled["timeline"]
        timeline["canvas"] = {"width": w, "height": h, "fps": fps, "aspect_ratio": aspect}
        timeline.setdefault("audio", {})["master"] = {
            "target_lufs": target_lufs,
            "true_peak_db": target_tp,
            "lra": target_lra,
        }
        if room_pack:
            rp_hits = _pick_room_pack_shots(retriever, room_pack, repo_root=repo_root)
            for idx, sh in enumerate(timeline.get("shots") or []):
                picked = rp_hits[idx % len(rp_hits)]
                sh["path"] = picked["relative_path"]
                sh["ken_burns"] = KEN_BURNS_CYCLE[idx % len(KEN_BURNS_CYCLE)]
                sh["zoom_amount"] = 0.09
        cues = list((timeline.get("subtitles") or {}).get("lines") or [])
        ass_path, safe_lines = write_platform_safe_ass(
            preset_abs=sub_preset_abs, out_ass=out_ass, cues=cues, profile=profile, platform_key=platform_key
        )
        timeline["subtitles"] = {"path": str(ass_path.resolve()), "lines": safe_lines}
    else:
        if room_pack:
            visual_hits = _pick_room_pack_shots(retriever, room_pack, repo_root=repo_root)
        else:
            visual_hits = _pick_prompt_shots(
                retriever,
                aspect=aspect,
                genre_cfg=GENRE_CONFIGS[genre_key],
                prompt=prompt or title,
                n_shots=4,
                repo_root=repo_root,
            )

        beats = _derive_narrative_beats(
            prompt=prompt,
            title=title,
            subtitle=subtitle,
            script_path=script_path,
            n_shots=len(visual_hits),
        )
        shot_dur = 3.0 if len(visual_hits) >= 4 else 3.6
        shots: list[dict[str, Any]] = []
        cues: list[dict[str, Any]] = []
        cursor = 0.0
        for idx, rec in enumerate(visual_hits):
            rel = rec["relative_path"]
            sh: dict[str, Any] = {
                "id": f"s{idx + 1:02d}",
                "path": rel,
                "duration": shot_dur,
            }
            if Path(rel).suffix.lower() in IMAGE_EXTS:
                sh["ken_burns"] = KEN_BURNS_CYCLE[idx % len(KEN_BURNS_CYCLE)]
                sh["zoom_amount"] = 0.09
            else:
                src_d = float(rec.get("duration_sec") or 0.0)
                if 0.0 < src_d < shot_dur:
                    sh["loop"] = True
            if rec.get("camera_angle_role"):
                sh["notes"] = f"{rec.get('room_pack_id')}:{rec.get('camera_angle_role')}"
            shots.append(sh)

            btxt = beats[idx % len(beats)]["text"] if beats else (title or f"镜头 {idx + 1}")
            cues.append({
                "start": round(cursor + 0.30, 3),
                "end": round(cursor + shot_dur - 0.25, 3),
                "style": "Main" if idx in (0, len(visual_hits) - 1) else "Sub",
                "text": btxt,
            })
            cursor += shot_dur

        global_lut, overlays, audio_cfg = _attach_aux_layers(
            retriever=retriever,
            repo_root=repo_root,
            platform_key=platform_key,
            genre_key=genre_key,
            profile=profile,
            shots=shots,
            prompt=prompt,
        )
        ass_path, safe_lines = write_platform_safe_ass(
            preset_abs=sub_preset_abs, out_ass=out_ass, cues=cues, profile=profile, platform_key=platform_key
        )
        rec_slug = _safe_slug(f"autopilot_{platform_key}_{room_pack or genre_key}")
        timeline = {
            "schema_version": "1.0",
            "recipe_id": rec_slug,
            "title_zh": title or f"AI 导演自动成片（{platform_key} · {genre_key}）",
            "title_en": f"AI Director Autopilot ({platform_key}, {genre_key})",
            "genre": f"{genre_key}_{aspect.replace(':', 'x')}",
            "description_zh": f"由 ai_director_autopilot.py 全本地自动编排（平台 {platform_key}，题材 {genre_key}，零外部生成模型调用）。",
            "description_en": f"Turnkey offline autopilot bundle ({platform_key}, {genre_key}, zero generative API calls).",
            "canvas": {"width": w, "height": h, "fps": fps, "aspect_ratio": aspect},
            "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.22, "fade_out": 0.30},
            "shots": shots,
            "audio": audio_cfg,
            "subtitles": {"path": str(ass_path.resolve()), "lines": safe_lines},
            "autopilot_metadata": {
                "platform": platform_key,
                "genre": genre_key,
                "room_pack": room_pack,
                "subtitle_source_preset": str(sub_preset_abs.relative_to(repo_root).as_posix()),
                "zero_generative_api_calls": True,
                "zero_code_drawn_characters": True,
            },
        }
        if global_lut:
            timeline["global_lut"] = global_lut
        if overlays:
            timeline["overlays"] = overlays

    out_dir.mkdir(parents=True, exist_ok=True)
    out_tl.write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return timeline, out_tl.resolve(), out_ass.resolve()


def _audit_timeline_safety(timeline: dict[str, Any], repo_root: Path) -> dict[str, Any]:
    """Verify 100% on-disk asset existence and zero contains_people / contains_vocals violations."""
    refs: list[tuple[str, str, bool]] = []
    gl = timeline.get("global_lut")
    if isinstance(gl, dict) and gl.get("path"):
        refs.append(("global_lut", str(gl["path"]), False))
    for i, sh in enumerate(timeline.get("shots") or []):
        if isinstance(sh, dict):
            if sh.get("path"):
                refs.append((f"shot[{i}]", str(sh["path"]), False))
            for tk in ("transition_out", "transition_in"):
                tr = sh.get(tk)
                if isinstance(tr, dict) and tr.get("path"):
                    refs.append((f"shot[{i}].{tk}", str(tr["path"]), False))
    for i, ov in enumerate(timeline.get("overlays") or []):
        if isinstance(ov, dict) and ov.get("path"):
            refs.append((f"overlay[{i}]", str(ov["path"]), False))
    sub = timeline.get("subtitles")
    if isinstance(sub, dict) and sub.get("path"):
        refs.append(("subtitles", str(sub["path"]), False))
    aud = timeline.get("audio") or {}
    if isinstance(aud, dict):
        for k in ("bgm", "music", "ambience", "drums", "rhythm"):
            ent = aud.get(k)
            if isinstance(ent, dict) and ent.get("path"):
                refs.append((f"audio.{k}", str(ent["path"]), False))
        for i, sfx in enumerate(aud.get("sfx") or []):
            if isinstance(sfx, dict) and sfx.get("path"):
                refs.append((f"audio.sfx[{i}]", str(sfx["path"]), False))
        vo = aud.get("voiceover")
        vo_items = vo if isinstance(vo, list) else ([vo] if isinstance(vo, dict) else [])
        for i, v in enumerate(vo_items):
            if isinstance(v, dict) and v.get("path"):
                refs.append((f"audio.voiceover[{i}]", str(v["path"]), True))

    missing: list[dict[str, str]] = []
    people_hits: list[str] = []
    vocal_hits: list[str] = []
    for role, raw_p, is_vo in refs:
        p = Path(raw_p).expanduser()
        abs_p = p.resolve() if p.is_absolute() else (repo_root / p).resolve()
        if not abs_p.is_file():
            missing.append({"role": role, "path": raw_p})
            continue
        meta_p = Path(f"{abs_p}.meta.json")
        if meta_p.is_file():
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            if meta.get("contains_people") is True:
                people_hits.append(f"{role}:{raw_p}")
            if not is_vo and meta.get("contains_vocals") is True:
                vocal_hits.append(f"{role}:{raw_p}")

    if missing:
        raise FileNotFoundError(f"Timeline references missing asset(s): {missing[:5]}")
    if people_hits or vocal_hits:
        raise ValueError(f"Safety violation: people={people_hits}, vocals={vocal_hits}")

    return {
        "verified_assets_count": len(refs),
        "missing_assets_count": 0,
        "contains_people_count": 0,
        "contains_vocals_count": 0,
        "zero_generative_api_calls": True,
        "zero_code_drawn_characters": True,
    }


def _master_r128_in_place(
    *,
    mp4_path: Path,
    receipt_path: Path,
    profile: dict[str, Any],
    platform_key: str,
    repo_root: Path,
) -> dict[str, Any]:
    """Run two-pass EBU R128 mastering with -c:v copy and refresh provenance receipt SHA256."""
    r128_cli = repo_root / CAT16 / "tools" / "auto_episode_loudness_master_r128.py"
    if not r128_cli.is_file():
        raise FileNotFoundError(f"R128 mastering CLI missing: {r128_cli}")

    target_lufs = float(profile.get("target_lufs", -14.0))
    prof_tp = float(profile.get("true_peak_dbtp", -1.5))
    # Keep headroom below profile ceiling so linear R128 + AAC stays strictly <= profile true_peak_dbtp
    master_tp = round(min(-1.7, prof_tp - 0.25), 2)
    target_lra = round(min(10.0, float(profile.get("lra_max_lu", 11.0))), 1)
    bitrate = f"{int(profile.get('audio_bitrate_kbps', 192))}k"
    preset = str(PLATFORM_SPECS[platform_key]["r128_preset"])

    tmp_out = mp4_path.with_name(f"{mp4_path.stem}.r128_tmp.mp4")
    cmd = [
        sys.executable,
        "-B",
        str(r128_cli),
        "-i",
        str(mp4_path),
        "-o",
        str(tmp_out),
        "--preset",
        preset,
        "--lufs",
        f"{target_lufs:.1f}",
        "--tp",
        f"{master_tp:.2f}",
        "--lra",
        f"{target_lra:.1f}",
        "--bitrate",
        bitrate,
    ]
    cp = subprocess.run(cmd, cwd=str(repo_root), capture_output=True, text=True, errors="replace")
    if cp.returncode != 0 or not tmp_out.is_file():
        if tmp_out.exists():
            tmp_out.unlink(missing_ok=True)
        raise RuntimeError(f"R128 mastering failed (rc={cp.returncode}): {cp.stderr[-1000:]}")

    tmp_out.replace(mp4_path)
    parsed: dict[str, Any] = {}
    try:
        parsed = json.loads(cp.stdout) if cp.stdout.strip() else {}
    except json.JSONDecodeError:
        parsed = {"raw_stdout": cp.stdout[-500:]}

    r128_info = (parsed.get("results") or [{}])[0] if isinstance(parsed, dict) else {}
    r128_summary = {
        "tool": f"{CAT16}/tools/auto_episode_loudness_master_r128.py",
        "target_lufs": target_lufs,
        "master_tp_dbtp": master_tp,
        "profile_tp_ceiling_dbtp": prof_tp,
        "target_lra_lu": target_lra,
        "audio_bitrate": bitrate,
        "pre_master_measured_i": r128_info.get("measured_i"),
        "pre_master_measured_tp": r128_info.get("measured_tp"),
        "video_stream_copied": True,
    }

    if receipt_path.is_file():
        rec = json.loads(receipt_path.read_text(encoding="utf-8"))
        rec["output_sha256"] = _sha256_file(mp4_path)
        rec["output_size_bytes"] = mp4_path.stat().st_size
        rec["r128_master"] = r128_summary
        receipt_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return r128_summary


def _run_qc_gate(
    *,
    mp4_path: Path,
    timeline_path: Path,
    profile_path: Path,
    qc_report_path: Path,
    contact_sheet_path: Path,
    repo_root: Path,
) -> dict[str, Any]:
    gate_cli = repo_root / CAT50 / "ai_prepublish_qc_gate.py"
    if not gate_cli.is_file():
        raise FileNotFoundError(f"Pre-publish QC gate missing: {gate_cli}")
    cmd = [
        sys.executable,
        "-B",
        str(gate_cli),
        str(mp4_path),
        "--profile",
        str(profile_path),
        "--timeline",
        str(timeline_path),
        "--visual-inspect",
        "--contact-sheet-out",
        str(contact_sheet_path),
        "--out",
        str(qc_report_path),
        "--quiet",
    ]
    cp = subprocess.run(cmd, cwd=str(repo_root), capture_output=True, text=True, errors="replace")
    if cp.returncode not in (0, 2) or not qc_report_path.is_file():
        raise RuntimeError(f"QC gate failed (rc={cp.returncode}): {cp.stderr[-1000:]}")
    return json.loads(qc_report_path.read_text(encoding="utf-8"))


def _pick_pil_font(size: int) -> Any:
    from PIL import ImageFont

    for fp in FONT_CANDIDATES:
        if os.path.isfile(fp):
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _fit_cover_text(
    draw: Any,
    text: str,
    *,
    max_w: int,
    max_h: int,
    start_px: int,
    min_px: int,
    max_chars_line: int,
) -> tuple[Any, str, int, int]:
    wrapped = _wrap_zh_line(text, max_chars_line) if len(text) > max_chars_line else text
    for sz in range(start_px, min_px - 1, -4):
        font = _pick_pil_font(sz)
        stroke = max(2, sz // 18)
        spacing = max(8, sz // 5)
        box = draw.multiline_textbbox((0, 0), wrapped, font=font, stroke_width=stroke, align="center", spacing=spacing)
        tw, th = box[2] - box[0], box[3] - box[1]
        if tw <= max_w and th <= max_h:
            return font, wrapped, tw, th
    font = _pick_pil_font(min_px)
    box = draw.multiline_textbbox((0, 0), wrapped, font=font, stroke_width=2, align="center", spacing=6)
    return font, wrapped, box[2] - box[0], box[3] - box[1]


def _compose_platform_cover(
    *,
    timeline: dict[str, Any],
    out_cover_png: Path,
    cover_frame_path: Path,
    viewport_bbox: list[int],
    platform_key: str,
    genre_key: str,
    title: str,
    subtitle: str | None,
    repo_root: Path,
    ffmpeg_bin: str,
) -> dict[str, Any]:
    """Extract Shot-1 midpoint hero frame via FFmpeg, overlay 21_ RGBA frame, render Chinese title."""
    from PIL import Image, ImageDraw

    pspec = PLATFORM_SPECS[platform_key]
    w, h = int(pspec["width"]), int(pspec["height"])
    gcfg = GENRE_CONFIGS[genre_key]
    shot0 = (timeline.get("shots") or [{}])[0]
    shot0_raw = str(shot0.get("path") or "")
    shot0_abs = Path(shot0_raw) if Path(shot0_raw).is_absolute() else (repo_root / shot0_raw).resolve()
    if not shot0_abs.is_file():
        raise FileNotFoundError(f"Shot 1 asset missing for cover extraction: {shot0_abs}")

    is_img = shot0_abs.suffix.lower() in IMAGE_EXTS
    shot0_dur = float(shot0.get("duration") or 3.0)
    trim_s = float(shot0.get("trim_start") or 0.0)
    mid_t = max(0.0, trim_s + shot0_dur * 0.5)
    vf = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1"

    with tempfile.TemporaryDirectory(prefix="ai_cover_") as tmpd:
        hero_png = Path(tmpd) / "hero.png"
        cmd = [ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error"]
        if not is_img:
            cmd.extend(["-ss", f"{mid_t:.3f}"])
        cmd.extend(["-i", str(shot0_abs), "-vf", vf, "-frames:v", "1", str(hero_png)])
        cp = subprocess.run(cmd, capture_output=True, text=True)
        if cp.returncode != 0 or not hero_png.is_file():
            # Fallback to frame 0 for short video assets
            cp2 = subprocess.run(
                [ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error", "-i", str(shot0_abs), "-vf", vf, "-frames:v", "1", str(hero_png)],
                capture_output=True, text=True,
            )
            if cp2.returncode != 0 or not hero_png.is_file():
                raise RuntimeError(f"FFmpeg shot-1 hero extract failed: {cp2.stderr[-400:]}")

        base = Image.open(hero_png).convert("RGBA")

    frame = Image.open(cover_frame_path).convert("RGBA")
    if frame.size != (w, h):
        frame = frame.resize((w, h), Image.Resampling.LANCZOS)

    vx, vy, vw, vh = [int(v) for v in viewport_bbox]
    vx = max(0, min(w - 64, vx))
    vy = max(0, min(h - 64, vy))
    vw = max(64, min(w - vx, vw))
    vh = max(64, min(h - vy, vh))

    # Subtle bottom gradient scrim strictly inside transparent_viewport_bbox for crisp contrast
    scrim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    scrim_draw = ImageDraw.Draw(scrim)
    band_h = int(round(vh * 0.38))
    band_y0 = vy + vh - band_h
    for row in range(band_h):
        frac = row / max(1, band_h - 1)
        alpha = int(round(168 * (frac ** 1.35)))
        scrim_draw.line([(vx, band_y0 + row), (vx + vw, band_y0 + row)], fill=(8, 10, 14, alpha))
    comp = Image.alpha_composite(base, scrim)
    comp = Image.alpha_composite(comp, frame)

    # Render clean anti-aliased Chinese typography strictly inside transparent_viewport_bbox
    draw = ImageDraw.Draw(comp)
    pad_x = max(36, int(round(vw * 0.06)))
    pad_y = max(32, int(round(vh * 0.06)))
    avail_w = max(120, vw - 2 * pad_x)
    avail_h_title = max(80, int(round(vh * 0.24)))

    title_txt = (title or "AI 导演自动成片").strip()
    max_chars_line = 9 if w <= 1080 else 14
    start_px = 104 if w >= 1920 else (88 if h >= 1920 else 82)
    t_font, t_wrapped, tw, th = _fit_cover_text(
        draw, title_txt, max_w=avail_w, max_h=avail_h_title, start_px=start_px, min_px=42, max_chars_line=max_chars_line
    )
    t_stroke = max(3, int(getattr(t_font, "size", 64)) // 18)
    t_spacing = max(10, int(getattr(t_font, "size", 64)) // 5)

    sub_txt = (subtitle or "").strip()
    sh = 0
    s_font = None
    s_wrapped = ""
    sw = 0
    gap = 18
    if sub_txt:
        s_font, s_wrapped, sw, sh = _fit_cover_text(
            draw, sub_txt, max_w=avail_w, max_h=int(round(vh * 0.11)),
            start_px=max(32, int(getattr(t_font, "size", 64) * 0.44)), min_px=24,
            max_chars_line=max_chars_line + 6,
        )

    total_block_h = th + (gap + sh if sub_txt else 0)
    ty = max(vy + pad_y, vy + vh - pad_y - total_block_h)
    tx = vx + (vw - tw) // 2

    # Crisp drop shadow + stroke fill
    draw.multiline_text(
        (tx + 4, ty + 5), t_wrapped, font=t_font, fill=(0, 0, 0, 175),
        stroke_width=t_stroke, stroke_fill=(0, 0, 0, 175), align="center", spacing=t_spacing,
    )
    t_fill = (*gcfg["title_fill"], 255)
    draw.multiline_text(
        (tx, ty), t_wrapped, font=t_font, fill=t_fill,
        stroke_width=t_stroke, stroke_fill=(12, 14, 18, 240), align="center", spacing=t_spacing,
    )

    if sub_txt and s_font is not None:
        sx = vx + (vw - sw) // 2
        sy = ty + th + gap
        a_fill = (*gcfg["accent_fill"], 255)
        draw.multiline_text(
            (sx, sy), s_wrapped, font=s_font, fill=a_fill,
            stroke_width=2, stroke_fill=(10, 12, 16, 235), align="center", spacing=8,
        )

    out_cover_png.parent.mkdir(parents=True, exist_ok=True)
    comp.convert("RGB").save(out_cover_png, "PNG")
    return {
        "path": str(out_cover_png.resolve()),
        "width": w,
        "height": h,
        "shot_1_source": shot0_raw,
        "cover_frame_asset": str(cover_frame_path.relative_to(repo_root).as_posix()),
        "transparent_viewport_bbox": [vx, vy, vw, vh],
        "title_rendered": title_txt,
        "subtitle_rendered": sub_txt or None,
    }


def run_autopilot(
    *,
    out_dir: str | Path,
    platform: str = "douyin_9x16",
    prompt: str | None = None,
    script_path: str | Path | None = None,
    recipe_path: str | Path | None = None,
    voice_path: str | Path | None = None,
    room_pack: str | None = None,
    genre: str | None = None,
    title: str | None = None,
    subtitle: str | None = None,
    dry_run: bool = False,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    """Execute turnkey AI Director Autopilot producing a 5-artifact bundle + bundle_manifest.json."""
    t0 = time.perf_counter()
    root = Path(repo_root).expanduser().resolve() if repo_root else default_repo_root()
    platform_key = normalize_platform(platform)
    pspec = PLATFORM_SPECS[platform_key]
    profile_path = (root / pspec["profile_rel"]).resolve()
    if not profile_path.is_file():
        raise FileNotFoundError(f"Platform publish profile missing: {profile_path}")
    profile = json.loads(profile_path.read_text(encoding="utf-8"))

    genre_key = infer_genre(genre, platform_key=platform_key, prompt=prompt, title=title, room_pack=room_pack)
    bundle_dir = Path(out_dir).expanduser().resolve()
    bundle_dir.mkdir(parents=True, exist_ok=True)

    s_path = Path(script_path).expanduser().resolve() if script_path else None
    r_path = Path(recipe_path).expanduser().resolve() if recipe_path else None
    v_path = Path(voice_path).expanduser().resolve() if voice_path else None
    if s_path and not s_path.is_file():
        raise FileNotFoundError(f"Script file not found: {s_path}")
    if r_path and not r_path.is_file():
        raise FileNotFoundError(f"Recipe file not found: {r_path}")
    if v_path and not v_path.is_file():
        raise FileNotFoundError(f"Voice file not found: {v_path}")
    if not any([prompt, s_path, r_path, v_path, room_pack]):
        prompt = title or GENRE_CONFIGS[genre_key]["visual_query"]

    ffmpeg_bin = resolve_bin("ffmpeg")
    eff_title = (title or prompt or f"{platform_key} {genre_key}").strip()[:28]

    # Artifact 1: timeline.edit.json + platform-safe subtitles.ass
    timeline, tl_path, ass_path = _build_timeline_and_subtitles(
        repo_root=root,
        out_dir=bundle_dir,
        platform_key=platform_key,
        genre_key=genre_key,
        profile=profile,
        prompt=prompt,
        script_path=s_path,
        recipe_path=r_path,
        voice_path=v_path,
        room_pack=room_pack,
        title=eff_title,
        subtitle=subtitle,
        ffmpeg_bin=ffmpeg_bin,
    )
    safety = _audit_timeline_safety(timeline, root)
    cover_frame_path, cover_vp = _select_cover_frame(
        platform_key=platform_key, genre_key=genre_key, profile=profile, repo_root=root
    )

    final_mp4 = bundle_dir / "final_master.mp4"
    receipt_json = Path(f"{final_mp4}.receipt.json")
    qc_report_json = bundle_dir / "qc_report.json"
    contact_sheet_png = bundle_dir / "visual_contact_sheet.png"
    nle_dir = bundle_dir / "nle_handoff"
    cover_png = bundle_dir / "platform_cover.png"
    manifest_json = bundle_dir / "bundle_manifest.json"

    if dry_run:
        dry_res = render_timeline(timeline, final_mp4, repo_root=root, ffmpeg_bin=ffmpeg_bin, dry_run=True)
        manifest = {
            "schema_version": "1.0",
            "tool": "ai_director_autopilot.py",
            "version": TOOL_VERSION,
            "generated_at_utc": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "status": "dry_run",
            "ok": True,
            "dry_run": True,
            "platform": platform_key,
            "aspect_ratio": pspec["aspect"],
            "canvas": timeline["canvas"],
            "genre": genre_key,
            "room_pack": room_pack,
            "title": eff_title,
            "subtitle": subtitle,
            "profile_path": str(profile_path),
            "duration_sec": dry_res["duration_sec"],
            "shots_count": dry_res["shots_count"],
            "elapsed_sec": round(time.perf_counter() - t0, 2),
            "safety_audit": safety,
            "render_dry_run": dry_res,
            "planned_cover": {
                "cover_frame_asset": str(cover_frame_path.relative_to(root).as_posix()),
                "transparent_viewport_bbox": cover_vp,
            },
            "artifacts": {
                "timeline_edit_json": str(tl_path),
                "subtitles_ass": str(ass_path),
                "final_master_mp4": str(final_mp4),
                "provenance_receipt_json": str(receipt_json),
                "qc_report_json": str(qc_report_json),
                "visual_contact_sheet_png": str(contact_sheet_png),
                "nle_handoff_dir": str(nle_dir),
                "platform_cover_png": str(cover_png),
                "bundle_manifest_json": str(manifest_json),
            },
        }
        manifest_json.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return manifest

    # Artifact 2: Render MP4 + Provenance Receipt + 2-Pass EBU R128 In-Place Mastering
    render_res = render_timeline(
        timeline,
        final_mp4,
        repo_root=root,
        ffmpeg_bin=ffmpeg_bin,
        dry_run=False,
        emit_receipt=True,
        receipt_path=receipt_json,
    )
    r128_res = _master_r128_in_place(
        mp4_path=final_mp4,
        receipt_path=receipt_json,
        profile=profile,
        platform_key=platform_key,
        repo_root=root,
    )

    # Artifact 3: Pre-Publish QC Gate + Visual Contact Sheet
    qc_rep = _run_qc_gate(
        mp4_path=final_mp4,
        timeline_path=tl_path,
        profile_path=profile_path,
        qc_report_path=qc_report_json,
        contact_sheet_path=contact_sheet_png,
        repo_root=root,
    )

    # Artifact 4: Multi-NLE Lossless Handoff (Jianying Pro + FCPXML 1.10 + OTIO)
    nle_res = export_edit_to_nle(timeline, nle_dir, formats="all", repo_root=root)

    # Artifact 5: Platform Cover PNG (Shot 1 midpoint + 21_ RGBA frame + Pillow Chinese title)
    cover_res = _compose_platform_cover(
        timeline=timeline,
        out_cover_png=cover_png,
        cover_frame_path=cover_frame_path,
        viewport_bbox=cover_vp,
        platform_key=platform_key,
        genre_key=genre_key,
        title=eff_title,
        subtitle=subtitle,
        repo_root=root,
        ffmpeg_bin=ffmpeg_bin,
    )

    qc_ok = int(qc_rep.get("fail_count", 1)) == 0
    manifest = {
        "schema_version": "1.0",
        "tool": "ai_director_autopilot.py",
        "version": TOOL_VERSION,
        "generated_at_utc": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": "ok" if qc_ok else "qc_failed",
        "ok": qc_ok,
        "dry_run": False,
        "platform": platform_key,
        "aspect_ratio": pspec["aspect"],
        "canvas": timeline["canvas"],
        "genre": genre_key,
        "room_pack": room_pack,
        "title": eff_title,
        "subtitle": subtitle,
        "profile_path": str(profile_path),
        "duration_sec": render_res["duration_sec"],
        "shots_count": render_res["shots_count"],
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "safety_audit": safety,
        "r128_master": r128_res,
        "qc_summary": {
            "verdict": qc_rep.get("verdict"),
            "pass_count": qc_rep.get("pass_count"),
            "warn_count": qc_rep.get("warn_count"),
            "fail_count": qc_rep.get("fail_count"),
            "failed_checks": qc_rep.get("failed_checks") or [],
            "loudness": qc_rep.get("loudness"),
        },
        "nle_handoff": nle_res.get("outputs") or {},
        "cover_info": cover_res,
        "artifacts": {
            "timeline_edit_json": str(tl_path),
            "subtitles_ass": str(ass_path),
            "final_master_mp4": str(final_mp4),
            "provenance_receipt_json": str(receipt_json),
            "qc_report_json": str(qc_report_json),
            "visual_contact_sheet_png": str(contact_sheet_png),
            "nle_handoff_dir": str(nle_dir),
            "platform_cover_png": str(cover_png),
            "bundle_manifest_json": str(manifest_json),
        },
    }
    manifest_json.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Turnkey offline AI Director Autopilot (5-artifact production bundle from verified vault assets)."
    )
    p.add_argument("--prompt", default=None, help="Creative prompt / scene brief (ZH or EN).")
    p.add_argument("--script", default=None, help="Optional script file (.txt, 43_ .md, or .json).")
    p.add_argument("--recipe", default=None, help="Optional existing .edit.json recipe to adapt & master.")
    p.add_argument("--voice", default=None, help="Optional voiceover audio (.wav/.mp3/.m4a) via voice_to_timeline_compiler.")
    p.add_argument(
        "--platform",
        default="douyin_9x16",
        choices=sorted(PLATFORM_SPECS.keys()),
        help="Target publish platform profile (default: douyin_9x16).",
    )
    p.add_argument("--room-pack", default=None, help="Optional 4-angle room_pack id (e.g. room_01, eraroom_02).")
    p.add_argument("--genre", default=None, help="Optional genre (suspense, period, lifestyle, tech_explainer).")
    p.add_argument("--title", default=None, help="Chinese cover title & opener caption.")
    p.add_argument("--subtitle", default=None, help="Optional cover subtitle / tagline.")
    p.add_argument("--out-dir", required=True, help="Output directory for the 5-artifact bundle + bundle_manifest.json.")
    p.add_argument("--root", default=None, help="Repository root containing 01_..50_ assets.")
    p.add_argument("--dry-run", action="store_true", help="Compile & validate timeline + FFmpeg graph without encoding.")
    p.add_argument("--compact", action="store_true", help="Print compact single-line JSON manifest summary.")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    res = run_autopilot(
        out_dir=args.out_dir,
        platform=args.platform,
        prompt=args.prompt,
        script_path=args.script,
        recipe_path=args.recipe,
        voice_path=args.voice,
        room_pack=args.room_pack,
        genre=args.genre,
        title=args.title,
        subtitle=args.subtitle,
        dry_run=args.dry_run,
        repo_root=args.root,
    )
    if args.compact:
        print(json.dumps(res, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
