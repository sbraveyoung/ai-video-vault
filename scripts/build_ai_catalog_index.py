#!/usr/bin/env python3
"""Build root AI retrieval layer: ai_catalog_index.jsonl & ai_tag_router.json.

Scans numbered category directories (e.g. 01_..50_) and aggregates every co-located
*.meta.json sidecar into a compact JSONL catalog (with avoid_when_zh, avoid_tags,
mean_luma, color_temp, license_tier) plus an inverted tag/role/mood/aspect/color_temp router.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

CAT_DIR_RE = re.compile(r"^(\d{2})_")
SKIP_DIRS = {"__pycache__", ".git", ".DS_Store", "node_modules", ".venv"}
LUMA_TEXT_RE = re.compile(r"(?:平均亮度|mean\s*luma)\s*[:：]?\s*(\d+(?:\.\d+)?)", re.IGNORECASE)
HEX_COLOR_RE = re.compile(r"^#?([0-9a-fA-F]{6})$")

DEFAULT_AVOID_TAG_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("循环铺底", ("循环铺底", "循环播放", "首尾循环", "持续背景轨", "非无缝循环")),
    ("拉伸变形", ("拉伸", "非等比", "拉宽", "拉扁", "相反横竖屏")),
    ("底部大字幕", ("底部.*字幕", "高密度字幕", "字幕区", "字幕遮挡", "底部安全区", "避让字幕", "底部文案")),
    ("横屏直放", (r"(?:拉伸|铺满|直放|适配)[^。；;]{0,12}16:9", r"16:9\s*横屏")),
    ("竖屏直放", (r"(?:拉伸|铺满|直放|适配)[^。；;]{0,12}9:16", r"9:16\s*竖屏")),
    ("强对白重叠", ("覆盖人声", "盖过人声", "掩盖人声", "对白密集", "强对白", "口播段落", "对白重叠", "压过人声")),
    ("人声冲突", ("人声", "对白", "和声打架", "旋律线.*叠加", "口播")),
    ("高光过曝", ("极亮", "纯白背景", "过曝", "高光", "亮底画面", "亮色视频上方")),
    (
        "禁直接入FFmpeg",
        (
            r"直接.*传入\s*FFmpeg",
            r"直接作为\s*FFmpeg",
            r"直接输入\s*FFmpeg",
            "原生不支持直接解码",
            "无法直接按帧播放",
            "当作视频输入",
            "作为媒体轨道直接输入",
            "不可作为媒体素材直接渲染",
        ),
    ),
    ("禁二次调色", (r"二次\s*LUT", "Log/RAW", "未还原灰片", "强压限", r"LUT\s*过度叠加")),
    ("禁密集堆叠", ("密集堆叠", "高频.*堆叠", "同轨叠加", "低频相撞", "碰撞音效.*错峰", r"不同\s*BPM")),
    ("禁长时静止", ("静止不加微动", "长时停留超过")),
    ("禁脱离伴随文件", ("脱离同目录", "mtllib", "不可独立渲染", "不应重命名")),
    ("禁无对齐放置", (r"未对齐\s*sync_peak", "截断尾部混响", "勿硬切")),
    ("禁人物直出", ("零人物出镜", "零代码画人")),
    ("禁高密度画面硬叠", ("极度杂乱", "满不透明度硬叠", "实心边缘")),
]


def default_vault_root() -> Path:
    return Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parent.parent).resolve()


def load_avoid_tag_rules(root: Path) -> list[tuple[str, list[re.Pattern[str]]]]:
    lexicon_candidates = [
        root / "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库" / "ai_synonym_and_concept_lexicon.json",
    ]
    raw_rules: list[tuple[str, tuple[str, ...]]] = []
    for lex_path in lexicon_candidates:
        if lex_path.is_file():
            try:
                lex_data = json.loads(lex_path.read_text(encoding="utf-8"))
                for item in lex_data.get("avoid_tag_rules") or []:
                    tag = str(item.get("tag") or "").strip()
                    pats = tuple(str(p) for p in (item.get("patterns") or []) if str(p).strip())
                    if tag and pats:
                        raw_rules.append((tag, pats))
            except Exception:
                raw_rules = []
            break
    if not raw_rules:
        raw_rules = DEFAULT_AVOID_TAG_RULES
    compiled: list[tuple[str, list[re.Pattern[str]]]] = []
    for tag, pats in raw_rules:
        compiled.append((tag, [re.compile(p, re.IGNORECASE) for p in pats]))
    return compiled


def parse_hex_rgb(hex_colors: list[Any]) -> list[tuple[int, int, int]]:
    rgbs: list[tuple[int, int, int]] = []
    for item in hex_colors or []:
        m = HEX_COLOR_RE.match(str(item).strip())
        if not m:
            continue
        hx = m.group(1)
        rgbs.append((int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)))
    return rgbs


def extract_mean_luma(
    mt: dict[str, Any],
    comp: dict[str, Any],
    summary_zh: str,
    summary_en: str,
    rgbs: list[tuple[int, int, int]],
) -> float | None:
    raw = mt.get("mean_luma")
    if isinstance(raw, (int, float)) and not isinstance(raw, bool) and math.isfinite(float(raw)):
        val = float(raw)
        if 0.0 < val <= 1.0:
            primary_luma = (
                0.2126 * rgbs[0][0] + 0.7152 * rgbs[0][1] + 0.0722 * rgbs[0][2] if rgbs else None
            )
            is_black_screen_0_255 = (
                str(comp.get("mode") or "") == "screen_blend"
                and val >= 0.85
                and primary_luma is not None
                and primary_luma < 35.0
            )
            if not is_black_screen_0_255:
                val *= 255.0
        return round(max(0.0, min(255.0, val)), 2)

    for text in (summary_zh, summary_en):
        if not text:
            continue
        m = LUMA_TEXT_RE.search(text)
        if m:
            val = float(m.group(1))
            if 0.0 < val <= 1.0:
                val *= 255.0
            return round(max(0.0, min(255.0, val)), 2)

    if rgbs:
        lumas = [0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in rgbs]
        return round(max(0.0, min(255.0, sum(lumas) / len(lumas))), 2)
    return None


def extract_color_temp(
    mt: dict[str, Any],
    summary_zh: str,
    summary_en: str,
    rgbs: list[tuple[int, int, int]],
) -> str | None:
    raw = mt.get("color_temp")
    if raw is not None and str(raw).strip():
        low = str(raw).strip().lower()
        if low in {"warm", "暖", "偏暖", "暖色", "暖调"}:
            return "warm"
        if low in {"cool", "cold", "冷", "偏冷", "冷色", "冷调"}:
            return "cool"
        if low in {"neutral", "中性", "中性色", "中性自然色调"}:
            return "neutral"

    zh = summary_zh or ""
    en = (summary_en or "").lower()
    if any(k in zh for k in ("偏暖", "暖色", "暖调")) or "warm palette" in en:
        return "warm"
    if any(k in zh for k in ("偏冷", "冷色", "冷调")) or "cool palette" in en:
        return "cool"
    if any(k in zh for k in ("中性自然色调", "中性色调", "中性色")) or "neutral palette" in en:
        return "neutral"

    if rgbs:
        avg_rb = sum(r - b for r, _, b in rgbs) / len(rgbs)
        if avg_rb >= 16.0:
            return "warm"
        if avg_rb <= -16.0:
            return "cool"
        return "neutral"
    return None


def extract_avoid_tags(
    data: dict[str, Any],
    avoid_when_zh: str,
    compiled_rules: list[tuple[str, list[re.Pattern[str]]]],
) -> list[str]:
    tags: list[str] = []
    seen: set[str] = set()
    for existing in data.get("avoid_tags") or []:
        t = str(existing).strip()
        if t and t not in seen:
            seen.add(t)
            tags.append(t)
    if avoid_when_zh:
        for tag, patterns in compiled_rules:
            if tag in seen:
                continue
            if any(rx.search(avoid_when_zh) for rx in patterns):
                seen.add(tag)
                tags.append(tag)
    return tags


def luma_bucket(mean_luma: float | None) -> str | None:
    if mean_luma is None:
        return None
    if mean_luma < 70.0:
        return "dark"
    if mean_luma <= 170.0:
        return "mid"
    return "bright"


def infer_aspect_ratio(mt: dict[str, Any]) -> str | None:
    ar = mt.get("aspect_ratio")
    if ar:
        return str(ar)
    w = mt.get("width")
    h = mt.get("height")
    if isinstance(w, (int, float)) and isinstance(h, (int, float)) and w > 0 and h > 0:
        ratio = w / h
        known = [
            (9 / 16, "9:16"),
            (16 / 9, "16:9"),
            (1.0, "1:1"),
            (4 / 3, "4:3"),
            (3 / 4, "3:4"),
            (4 / 5, "4:5"),
            (2.35, "2.35:1"),
            (21 / 9, "21:9"),
        ]
        for target, label in known:
            if abs(ratio - target) < 0.03:
                return label
        g = math.gcd(int(round(w)), int(round(h))) or 1
        return f"{int(round(w)) // g}:{int(round(h)) // g}"
    return None


def find_category_dirs(root: Path, min_cat: int, max_cat: int | None) -> list[Path]:
    dirs: list[tuple[int, Path]] = []
    for entry in sorted(root.iterdir()):
        if not entry.is_dir():
            continue
        m = CAT_DIR_RE.match(entry.name)
        if not m:
            continue
        num = int(m.group(1))
        if num < min_cat:
            continue
        if max_cat is not None and num > max_cat:
            continue
        dirs.append((num, entry))
    dirs.sort(key=lambda item: (item[0], item[1].name))
    return [p for _, p in dirs]


def collect_meta_files(root: Path, cat_dirs: list[Path]) -> list[Path]:
    found: list[Path] = []
    for cat_dir in cat_dirs:
        for dirpath, dirnames, filenames in os.walk(cat_dir):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
            for fname in sorted(filenames):
                if fname.endswith(".meta.json") and not fname.startswith("."):
                    found.append(Path(dirpath) / fname)
    found.sort(key=lambda p: p.relative_to(root).as_posix())
    return found


def build_record(
    root: Path,
    meta_file: Path,
    avoid_rules: list[tuple[str, list[re.Pattern[str]]]],
) -> tuple[dict[str, Any], str]:
    with meta_file.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    meta_rel = meta_file.relative_to(root).as_posix()
    folder_cat = meta_rel.split("/", 1)[0]
    rel_path = data.get("relative_path") or meta_rel[: -len(".meta.json")]
    comp = data.get("compositing") or {}
    mt = data.get("measured_tech") or {}
    summary_zh = str(data.get("summary_zh") or "")
    summary_en = str(data.get("summary_en") or "")
    avoid_when_zh = str(data.get("avoid_when_zh") or "")
    dom_hex = list(mt.get("dominant_hex_colors") or [])
    rgbs = parse_hex_rgb(dom_hex)

    record = {
        "asset_id": str(data.get("asset_id") or Path(rel_path).stem),
        "relative_path": rel_path,
        "meta_path": meta_rel,
        "category": str(data.get("category") or folder_cat),
        "subcategory": str(data.get("subcategory") or ""),
        "asset_type": str(data.get("asset_type") or ""),
        "narrative_role": str(data.get("narrative_role") or ""),
        "aspect_ratio": infer_aspect_ratio(mt),
        "duration_sec": mt.get("duration_sec"),
        "compositing_mode": comp.get("mode"),
        "has_alpha": bool(comp.get("has_alpha", mt.get("has_alpha", False))),
        "loopable": bool(comp.get("loopable", False)),
        "sync_peak_sec": mt.get("sync_peak_sec"),
        "visual_cut_peak_sec": mt.get("visual_cut_peak_sec"),
        "bpm": mt.get("bpm"),
        "recommended_gain_db": comp.get("recommended_gain_db"),
        "contains_people": bool(data.get("contains_people", False)),
        "contains_vocals": bool(data.get("contains_vocals", False)),
        "mood_tags": list(data.get("mood_tags") or []),
        "scene_tags": list(data.get("scene_tags") or []),
        "genre_fit": list(data.get("genre_fit") or []),
        "dominant_hex_colors": dom_hex,
        "mean_luma": extract_mean_luma(mt, comp, summary_zh, summary_en, rgbs),
        "color_temp": extract_color_temp(mt, summary_zh, summary_en, rgbs),
        "avoid_when_zh": avoid_when_zh,
        "avoid_tags": extract_avoid_tags(data, avoid_when_zh, avoid_rules),
        "license_tier": str(data.get("license_tier") or ""),
        "summary_zh": summary_zh,
        "summary_en": summary_en,
    }
    rp_id = str(data.get("room_pack_id") or "").strip()
    if rp_id:
        record["room_pack_id"] = rp_id
    angle_role = str(data.get("camera_angle_role") or "").strip()
    if angle_role:
        record["camera_angle_role"] = angle_role
    raw_siblings = data.get("sibling_angle_paths")
    if isinstance(raw_siblings, list):
        siblings = [str(p).strip() for p in raw_siblings if str(p).strip()]
        if siblings:
            record["sibling_angle_paths"] = siblings
    return record, folder_cat


def build_router(records: list[dict[str, Any]], folder_cats: list[str], cat_dirs: list[Path]) -> dict[str, Any]:
    cat_counts = Counter()
    folder_counts = Counter()
    role_counts = Counter()
    type_counts = Counter()
    mode_counts = Counter()
    aspect_counts = Counter()
    mood_counts = Counter()
    scene_counts = Counter()
    genre_counts = Counter()
    color_temp_counts = Counter()
    luma_bucket_counts = Counter({"dark": 0, "mid": 0, "bright": 0})
    avoid_tag_counts = Counter()
    license_tier_counts = Counter()
    room_pack_counts = Counter()

    by_category: dict[str, list[int]] = defaultdict(list)
    by_role: dict[str, list[int]] = defaultdict(list)
    by_aspect: dict[str, list[int]] = defaultdict(list)
    by_mode: dict[str, list[int]] = defaultdict(list)
    by_genre: dict[str, list[int]] = defaultdict(list)
    by_mood: dict[str, list[int]] = defaultdict(list)
    by_scene: dict[str, list[int]] = defaultdict(list)
    by_color_temp: dict[str, list[int]] = defaultdict(list)
    by_avoid_tag: dict[str, list[int]] = defaultdict(list)
    by_room_pack: dict[str, list[int]] = defaultdict(list)

    alpha_count = 0
    loop_count = 0
    people_count = 0
    vocals_count = 0
    sync_peak_count = 0
    cut_peak_count = 0
    bpm_count = 0
    luma_count = 0

    for idx, (rec, folder_cat) in enumerate(zip(records, folder_cats)):
        cat_counts[rec["category"]] += 1
        folder_counts[folder_cat] += 1
        by_category[folder_cat].append(idx)

        role = rec["narrative_role"]
        if role:
            role_counts[role] += 1
            by_role[role].append(idx)
        if rec["asset_type"]:
            type_counts[rec["asset_type"]] += 1
        mode = rec["compositing_mode"]
        if mode:
            mode_counts[mode] += 1
            by_mode[mode].append(idx)
        ar = rec["aspect_ratio"]
        if ar:
            aspect_counts[ar] += 1
            by_aspect[ar].append(idx)
        for tag in rec["mood_tags"]:
            t = str(tag).strip()
            if t:
                mood_counts[t] += 1
                by_mood[t].append(idx)
        for tag in rec["scene_tags"]:
            t = str(tag).strip()
            if t:
                scene_counts[t] += 1
                by_scene[t].append(idx)
        for tag in rec["genre_fit"]:
            t = str(tag).strip()
            if t:
                genre_counts[t] += 1
                by_genre[t].append(idx)

        ct = rec.get("color_temp")
        if ct:
            color_temp_counts[ct] += 1
            by_color_temp[ct].append(idx)
        lb = luma_bucket(rec.get("mean_luma"))
        if lb:
            luma_count += 1
            luma_bucket_counts[lb] += 1
        for atag in rec.get("avoid_tags") or []:
            t = str(atag).strip()
            if t:
                avoid_tag_counts[t] += 1
                by_avoid_tag[t].append(idx)
        lt = str(rec.get("license_tier") or "").strip()
        if lt:
            license_tier_counts[lt] += 1
        rp = str(rec.get("room_pack_id") or "").strip()
        if rp:
            room_pack_counts[rp] += 1
            by_room_pack[rp].append(idx)

        alpha_count += int(bool(rec["has_alpha"]))
        loop_count += int(bool(rec["loopable"]))
        people_count += int(bool(rec["contains_people"]))
        vocals_count += int(bool(rec["contains_vocals"]))
        sync_peak_count += int(rec["sync_peak_sec"] is not None)
        cut_peak_count += int(rec["visual_cut_peak_sec"] is not None)
        bpm_count += int(rec["bpm"] is not None)

    aliases = {}
    for d in cat_dirs:
        m = CAT_DIR_RE.match(d.name)
        if m:
            aliases[m.group(1)] = d.name

    return {
        "schema_version": "1.0",
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "index_file": "ai_catalog_index.jsonl",
        "total_assets": len(records),
        "category_count": len(folder_counts),
        "category_aliases": aliases,
        "folder_counts": dict(sorted(folder_counts.items())),
        "category_field_counts": dict(sorted(cat_counts.items())),
        "statistics": {
            "has_alpha": alpha_count,
            "loopable": loop_count,
            "contains_people": people_count,
            "contains_vocals": vocals_count,
            "has_sync_peak_sec": sync_peak_count,
            "has_visual_cut_peak_sec": cut_peak_count,
            "has_bpm": bpm_count,
            "has_mean_luma": luma_count,
            "color_temp_counts": dict(color_temp_counts.most_common()),
            "luma_bucket_counts": {
                "dark": luma_bucket_counts["dark"],
                "mid": luma_bucket_counts["mid"],
                "bright": luma_bucket_counts["bright"],
            },
            "avoid_tag_counts": dict(avoid_tag_counts.most_common()),
            "license_tier_counts": dict(license_tier_counts.most_common()),
            "asset_type_counts": dict(type_counts.most_common()),
            "narrative_role_counts": dict(role_counts.most_common()),
            "compositing_mode_counts": dict(mode_counts.most_common()),
            "aspect_ratio_counts": dict(aspect_counts.most_common()),
            "room_pack_counts": dict(room_pack_counts.most_common()),
            "genre_fit_counts": dict(genre_counts.most_common()),
            "top_mood_tags": dict(mood_counts.most_common(80)),
            "top_scene_tags": dict(scene_counts.most_common(80)),
        },
        "lookup_buckets_line_idx": {
            "by_category": dict(sorted(by_category.items())),
            "by_role": dict(sorted(by_role.items())),
            "by_aspect": dict(sorted(by_aspect.items())),
            "by_compositing_mode": dict(sorted(by_mode.items())),
            "by_color_temp": dict(sorted(by_color_temp.items())),
            "by_genre": dict(sorted(by_genre.items())),
            "by_mood": {k: by_mood[k] for k, _ in mood_counts.most_common(120)},
            "by_scene": {k: by_scene[k] for k, _ in scene_counts.most_common(120)},
            "by_avoid_tag": {k: by_avoid_tag[k] for k, _ in avoid_tag_counts.most_common(40)},
            "by_room_pack": dict(sorted(by_room_pack.items())),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build ai_catalog_index.jsonl and ai_tag_router.json")
    parser.add_argument(
        "--root",
        default=str(default_vault_root()),
        help="Repository root directory (default: $AI_VIDEO_VAULT_ROOT or parent of scripts/)",
    )
    parser.add_argument("--min-category", type=int, default=1, help="Minimum category number (default: 1)")
    parser.add_argument("--max-category", type=int, default=None, help="Optional maximum category number")
    parser.add_argument("--index-out", default=None, help="Output JSONL path (default: <root>/ai_catalog_index.jsonl)")
    parser.add_argument("--router-out", default=None, help="Output router JSON path (default: <root>/ai_tag_router.json)")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    avoid_rules = load_avoid_tag_rules(root)
    cat_dirs = find_category_dirs(root, args.min_category, args.max_category)
    meta_files = collect_meta_files(root, cat_dirs)

    records: list[dict[str, Any]] = []
    folder_cats: list[str] = []
    seen_ids: dict[str, str] = {}
    dup_ids = 0

    for mf in meta_files:
        rec, fcat = build_record(root, mf, avoid_rules)
        aid = rec["asset_id"]
        if aid in seen_ids:
            dup_ids += 1
            rec["asset_id"] = f"{aid}__{len(records)}"
        seen_ids[rec["asset_id"]] = rec["relative_path"]
        records.append(rec)
        folder_cats.append(fcat)

    index_path = Path(args.index_out) if args.index_out else root / "ai_catalog_index.jsonl"
    router_path = Path(args.router_out) if args.router_out else root / "ai_tag_router.json"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    router_path.parent.mkdir(parents=True, exist_ok=True)

    with index_path.open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n")

    router = build_router(records, folder_cats, cat_dirs)
    with router_path.open("w", encoding="utf-8") as fh:
        json.dump(router, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print(
        json.dumps(
            {
                "status": "ok",
                "categories": len(cat_dirs),
                "total_indexed": len(records),
                "duplicate_ids_resolved": dup_ids,
                "index_path": str(index_path),
                "router_path": str(router_path),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
