#!/usr/bin/env python3
"""Rebuild full 50-category (01_..50_) manifest.json, README.md, and multi-category overview.png.

Hydrates dimensions, duration, compositing mode, summary, and tags directly from each asset's
1:1 co-located <filename>.meta.json sidecar (zero ffprobe subprocess overhead) and excludes
*.meta.json from display items while attaching "meta_path" to every item.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parents[1]).resolve()
sys.path.insert(0, str(ROOT / "scripts"))
from gallery_poster_and_readme import build_overview_poster, fmt_size, update_readme  # noqa: E402

CAT_DIR_RE = re.compile(r"^(\d{2})_")
PAIR_RE = re.compile(r"^([a-z0-9]+(?:_[a-z]+)*_\d+)", re.IGNORECASE)
SKIP_DIRS = {"__pycache__", ".git", ".DS_Store", "node_modules", ".venv"}

CAT_LABELS: dict[str, str] = {
    "01": "01 · 图片 / 实景 / 透明UI",
    "02": "02 · 全栈配乐 / 鼓组 / 音效",
    "03": "03 · 60fps 视频转场",
    "04": "04 · 天气光效与动画特效",
    "05": "05 · 3D 模型资产库",
    "06": "06 · 3D LUT 与调色手册",
    "07": "07 · 全流程成片样片",
    "08": "08 · 动态自然空镜 B-Roll",
    "09": "09 · 无缝循环动态背景",
    "10": "10 · 质感底纹与遮罩",
    "11": "11 · 动态包装与片头组件",
    "12": "12 · 字幕样式与烧录预设",
    "13": "13 · 3D 模型旋转视频",
    "14": "14 · 300枚矢量 SVG 组件",
    "15": "15 · AI 提示词与分镜宝典",
    "16": "16 · ComfyUI 与 NLE 自动化",
    "17": "17 · 160套离线 HTML5 工作室",
    "18": "18 · 同机位昼夜气象对照",
    "19": "19 · 虚拟演播厅与俯拍台面",
    "20": "20 · 色彩基准卡与电影遮幅",
    "21": "21 · 封面模板与平台安全区",
    "22": "22 · 数据图表与科普动效",
    "23": "23 · 前景虚化与镜头光学层",
    "24": "24 · 动态信息卡与标注贴片",
    "25": "25 · GLSL 着色器与 FFmpeg",
    "26": "26 · AI 自动剪辑引擎与配方",
    "27": "27 · 短剧关键线索道具特写",
    "28": "28 · 分题材成套配乐混音包",
    "29": "29 · 多屏分镜与画中画模板",
    "30": "30 · 片头片尾与章节过场卡",
    "31": "31 · AI 卡点节奏与音画转场",
    "32": "32 · 运镜曲线与手持抖动预设",
    "33": "33 · 情绪爬升与打击乐分轨",
    "34": "34 · 胶片颗粒光晕与片门画框",
    "35": "35 · 黄金三秒片头钩子与倒计时",
    "36": "36 · 场景空间底噪与混响 IR",
    "37": "37 · 科技 HUD 瞄准镜与时间轴",
    "38": "38 · 年代剧与民国古风实景",
    "39": "39 · 动态分屏遮罩与几何蒙版",
    "40": "40 · 全编制四轨分轨配乐库",
    "41": "41 · 短剧道具拟音与动作音效",
    "42": "42 · 栏目字幕条与标题底板",
    "43": "43 · 短剧与中视频标准分镜剧本",
    "44": "44 · 真透明 Alpha 转场 WebM",
    "45": "45 · 片尾声音标识与听觉锤",
    "46": "46 · 非人物信息气泡与图文框",
    "47": "47 · AI 剪辑基准测试与回归",
    "48": "48 · AI 配音口播气口与节奏",
    "49": "49 · 动态矢量图解与 Lottie",
    "50": "50 · 多平台发布规范与质检门禁",
}


def pair_key(p: Path) -> str:
    m = PAIR_RE.match(p.stem)
    return m.group(1).lower() if m else p.stem.lower()


def aspect_from_meta_or_name(mt: dict[str, Any], name: str) -> str:
    ar = str(mt.get("aspect_ratio") or "").strip()
    if ar:
        return ar.replace(":", "/")
    w, h = mt.get("width"), mt.get("height")
    if isinstance(w, (int, float)) and isinstance(h, (int, float)) and w > 0 and h > 0:
        r = w / h
        if abs(r - 9 / 16) < 0.05:
            return "9/16"
        if abs(r - 16 / 9) < 0.05:
            return "16/9"
        if abs(r - 1.0) < 0.05:
            return "1/1"
        if abs(r - 3 / 4) < 0.05:
            return "3/4"
    low = name.lower()
    if "9x16" in low or "1080x1920" in low:
        return "9/16"
    if "3x4" in low or "1080x1440" in low:
        return "3/4"
    if "1x1" in low or "1080x1080" in low:
        return "1/1"
    return "16/9"


def infer_kind(path: Path, code: str, meta: dict[str, Any]) -> str:
    ext = path.suffix.lower()
    comp = meta.get("compositing") or {}
    mode = str(comp.get("mode") or "")
    has_alpha = bool(comp.get("has_alpha", (meta.get("measured_tech") or {}).get("has_alpha", False)))
    if ext == ".png":
        if has_alpha or mode == "alpha_over" or code in {"21", "46"}:
            return "overlay"
        return "image"
    if ext == ".svg":
        return "svg"
    if ext == ".mp4":
        return "video"
    if ext == ".webm":
        return "video_alpha"
    if ext in {".wav", ".mp3"}:
        return "audio"
    if ext == ".glb":
        return "model3d"
    if ext == ".html":
        return "html_studio"
    if ext == ".cube":
        return "lut"
    if ext == ".glsl":
        return "shader"
    if ext == ".sh":
        return "shell"
    return "doc"


def nice_title(path: Path, meta: dict[str, Any]) -> str:
    parts = path.stem.split("_")
    if len(parts) >= 3 and parts[1].isdigit():
        head = f"{parts[0].upper()} {parts[1]}"
        body = " ".join(parts[2:4]) if len(parts) >= 4 and not parts[2].isdigit() else parts[2]
        return f"{head} · {body}"
    summary = str(meta.get("summary_zh") or "").strip()
    if summary and len(summary) <= 44:
        return summary
    return path.stem


def build_tags(meta: dict[str, Any], ext: str, aspect: str | None, extra_tags: list[str]) -> list[str]:
    tags: list[str] = []
    comp = meta.get("compositing") or {}
    mode = comp.get("mode")
    if mode:
        tags.append(str(mode))
    if aspect and ext in {".png", ".mp4", ".webm", ".svg"}:
        tags.append(aspect)
    for field in ("mood_tags", "genre_fit"):
        for t in (meta.get(field) or [])[:2]:
            s = str(t).strip()
            if s and s not in tags:
                tags.append(s)
    for t in extra_tags:
        if t and t not in tags:
            tags.append(t)
    if not tags:
        tags.append(ext.lstrip(".").upper())
    return tags[:6]


def load_meta(path: Path) -> dict[str, Any]:
    mp = Path(f"{path}.meta.json")
    if not mp.is_file():
        return {}
    try:
        return json.loads(mp.read_text(encoding="utf-8"))
    except Exception:
        return {}


def build_category_items(cat_dir: Path, code: str, primary_files: list[Path]) -> list[dict[str, Any]]:
    # Pair maps inside this category
    webm_by_key: dict[tuple[Path, str], Path] = {}
    paired_webms: set[Path] = set()
    mp4_keys: set[tuple[Path, str]] = set()

    for p in primary_files:
        if p.suffix.lower() == ".mp4":
            mp4_keys.add((p.parent, pair_key(p)))
        elif p.suffix.lower() == ".webm":
            webm_by_key[(p.parent, pair_key(p))] = p

    mp3_stems = {(p.parent, p.stem) for p in primary_files if p.suffix.lower() == ".mp3"}
    glb_stems = {(p.parent, p.stem) for p in primary_files if p.suffix.lower() == ".glb"}

    items: list[dict[str, Any]] = []
    for p in primary_files:
        ext = p.suffix.lower()
        # Deduplicate companion 3D files (bundled onto .glb card)
        if code == "05" and ext in {".obj", ".mtl"} and (p.parent, p.stem) in glb_stems:
            continue
        if code == "05" and p.name.endswith("_preview.png") and (p.parent, p.stem[: -len("_preview")]) in glb_stems:
            continue
        # Deduplicate companion WAV when same-stem MP3 exists (attached via wav_path)
        if ext == ".wav" and (p.parent, p.stem) in mp3_stems:
            continue
        # Deduplicate companion WebM when same-folder matching MP4 exists (attached via alpha_webm)
        if ext == ".webm" and (p.parent, pair_key(p)) in mp4_keys:
            paired_webms.add(p)
            continue

        meta = load_meta(p)
        mt = meta.get("measured_tech") or {}
        comp = meta.get("compositing") or {}
        rel = p.relative_to(ROOT).as_posix()
        sz = p.stat().st_size
        kind = infer_kind(p, code, meta)
        asp = aspect_from_meta_or_name(mt, p.name) if ext in {".png", ".mp4", ".webm", ".svg"} else None

        extra_tags: list[str] = []
        extra: dict[str, Any] = {}
        if ext == ".mp4":
            wm = webm_by_key.get((p.parent, pair_key(p)))
            if wm is not None:
                extra["alpha_webm"] = wm.relative_to(ROOT).as_posix()
                extra_tags.append("含透明WebM")
        elif ext == ".webm":
            extra_tags.append("原生透明WebM")
        elif ext == ".mp3" and p.with_suffix(".wav").is_file():
            extra["wav_path"] = p.with_suffix(".wav").relative_to(ROOT).as_posix()
            extra_tags.append("附无损WAV")
        elif ext == ".glb":
            extra["obj_path"] = (p.parent / f"{p.stem}.obj").relative_to(ROOT).as_posix()
            extra["mtl_path"] = (p.parent / f"{p.stem}.mtl").relative_to(ROOT).as_posix()
            extra["preview_png"] = (p.parent / f"{p.stem}_preview.png").relative_to(ROOT).as_posix()
            extra_tags.append("360°预览")

        item: dict[str, Any] = {
            "asset_id": str(meta.get("asset_id") or p.stem),
            "title": nice_title(p, meta),
            "filename": p.name,
            "path": rel,
            "meta_path": f"{rel}.meta.json",
            "size_bytes": sz,
            "size_human": fmt_size(sz),
            "kind": kind,
            "compositing_mode": str(comp.get("mode") or ""),
            "contains_people": bool(meta.get("contains_people", False)),
            "contains_vocals": bool(meta.get("contains_vocals", False)),
            "tags": build_tags(meta, ext, asp, extra_tags),
            "usage": str(meta.get("summary_zh") or meta.get("when_to_use_zh") or p.stem),
        }
        if asp:
            item["aspect"] = asp
        if mt.get("width") and mt.get("height"):
            item["width"] = int(mt["width"])
            item["height"] = int(mt["height"])
        if mt.get("duration_sec") is not None:
            item["duration"] = round(float(mt["duration_sec"]), 2)
        if mt.get("bpm") is not None:
            item["bpm"] = mt["bpm"]
        if extra:
            item.update(extra)
        items.append(item)

    return items


def build_manifest() -> dict[str, Any]:
    cat_dirs = sorted(
        (d for d in ROOT.iterdir() if d.is_dir() and CAT_DIR_RE.match(d.name)),
        key=lambda d: (int(d.name[:2]), d.name),
    )

    cats: list[dict[str, Any]] = []
    per_cat_counts: dict[str, int] = {}
    total_primary = 0
    total_metas = 0
    primary_bytes = 0
    sidecar_bytes = 0

    for cat_dir in cat_dirs:
        code = cat_dir.name[:2]
        prim: list[Path] = []
        metas: list[Path] = []
        for p in sorted(cat_dir.rglob("*")):
            if not p.is_file() or p.name.startswith(".") or any(part in SKIP_DIRS for part in p.parts):
                continue
            if p.name.endswith(".meta.json"):
                metas.append(p)
                sidecar_bytes += p.stat().st_size
            else:
                prim.append(p)
                primary_bytes += p.stat().st_size

        items = build_category_items(cat_dir, code, prim)
        per_cat_counts[cat_dir.name] = len(prim)
        total_primary += len(prim)
        total_metas += len(metas)

        cats.append({
            "id": f"cat_{code}",
            "code": code,
            "dir": cat_dir.name,
            "name": CAT_LABELS.get(code, f"{code} · {cat_dir.name[3:]}"),
            "badge": f"{len(prim)} 主资产",
            "primary_asset_count": len(prim),
            "meta_sidecar_count": len(metas),
            "items": items,
        })

    # Highlight metrics for overview poster & preview hub pills
    def count_glob(rel: str, pat: str) -> int:
        d = ROOT / rel
        return len([p for p in d.glob(pat) if p.is_file() and not p.name.endswith(".meta.json")]) if d.is_dir() else 0

    total_bytes = primary_bytes + sidecar_bytes
    summary: dict[str, Any] = {
        "total_categories": len(cats),
        "total_primary_assets": total_primary,
        "total_meta_sidecars": total_metas,
        "total_files_with_sidecars": total_primary + total_metas,
        "total_files": total_primary + total_metas,
        "total_indexed_items": sum(len(c["items"]) for c in cats),
        "primary_size_bytes": primary_bytes,
        "primary_size_human": fmt_size(primary_bytes),
        "total_size_bytes": total_bytes,
        "total_size_human": fmt_size(total_bytes),
        "per_category_counts": per_cat_counts,
        "nature_scenery": count_glob("01_images_图片素材/nature_scenery_自然风光与通用空镜", "*.png"),
        "everyday_drama_sets": count_glob("01_images_图片素材/everyday_drama_sets_日常短剧实景空镜", "*.png"),
        "ui_overlays": count_glob("01_images_图片素材/overlays_UI贴纸与字幕条_透明PNG", "*.png"),
        "full_tracks": count_glob("02_audio_音频素材/full_tracks_完整结构长配乐_60s", "*.mp3"),
        "bgm": count_glob("02_audio_音频素材/bgm_背景音乐", "*.mp3"),
        "rhythm_drums": count_glob("02_audio_音频素材/rhythm_drums_卡点鼓组与节拍循环", "*.wav"),
        "stingers": count_glob("02_audio_音频素材/stingers_and_logos_片头片尾音效标识", "*.wav"),
        "ambience": count_glob("02_audio_音频素材/ambience_自然环境底噪", "*.wav"),
        "sfx": count_glob("02_audio_音频素材/sfx_高频音效", "*.wav"),
        "transitions": count_glob("03_transitions_视频转场", "*.mp4"),
        "animations_mp4": count_glob("04_animations_动画特效", "*.mp4"),
        "animations_webm": count_glob("04_animations_动画特效", "*.webm"),
        "models_3d": count_glob("05_3d_models_3D模型", "*.glb"),
        "luts": count_glob("06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE", "*.cube"),
        "showcase_demos": count_glob("07_showcase_demo_成片样片", "*.mp4"),
        "broll_videos": count_glob("08_broll_videos_动态自然空镜视频", "*.mp4"),
        "motion_backgrounds": count_glob("09_motion_backgrounds_动态循环背景视频", "*.mp4"),
        "svg_vectors": count_glob("14_vector_svg_and_icons_矢量装饰与图标组件", "*.svg"),
        "webgl_canvas_studios": count_glob("17_html5_webgl_motion_templates_交互式动态视觉模板", "*.html"),
        "matched_pairs": count_glob("18_matched_scene_pairs_同机位昼夜气象对照场景", "*.png"),
        "covers_safezones": count_glob("21_cover_and_thumbnail_templates_高点击率封面模板与安全区", "*.png"),
        "glsl_shaders": count_glob("25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库", "*.glsl"),
        "ffmpeg_recipes": count_glob("25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库", "*.sh"),
        "ai_recipes": count_glob("26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes", "*.json"),
        "story_clues": count_glob("27_story_clue_inserts_短剧关键线索道具特写", "*.png"),
        "era_sets": per_cat_counts.get("38_era_period_drama_sets_年代剧与民国古风实景空镜", 0),
        "alpha_transitions_44": count_glob("44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库", "*.webm"),
        "scripts_43": per_cat_counts.get("43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库", 0),
        "publish_packs_50": per_cat_counts.get("50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库", 0),
    }

    manifest = {
        "title": "AI短剧 · 抖音短视频 · 微信视频号 50大类全品类 AI 原生创作素材资产库",
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "root": str(ROOT),
        "summary": summary,
        "categories": cats,
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"[OK] manifest.json rebuilt: {summary['total_categories']} categories, "
        f"{summary['total_primary_assets']} primary assets + {summary['total_meta_sidecars']} sidecars "
        f"({summary['total_indexed_items']} display cards, {summary['total_size_human']})"
    )
    return manifest


def main() -> None:
    manifest = build_manifest()
    update_readme(manifest)
    build_overview_poster(manifest)


if __name__ == "__main__":
    main()
