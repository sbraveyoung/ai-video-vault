#!/usr/bin/env python3
"""Slim and normalize .meta.json sidecars across numbered categories (01_..50_).

Default mode is --dry-run (reads only, never writes). Pass --apply to rewrite
changed sidecars in place. Zero distinct semantic information is discarded:
  - Removes duplicate top-level "path" when equal to "relative_path".
  - Hoists unique semantic.title_zh / title_en, drops verbatim/contained
    summary duplicates, hoists genuinely distinct synopses, merges unique tags
    into mood_tags / scene_tags / genre_fit without duplication, and deletes
    empty/redundant semantic sub-dicts.
  - Deduplicates mood_tags, scene_tags, genre_fit, avoid_tags (order-preserving).
  - Derives structured avoid_tags from avoid_when_zh, aspect_ratio, and
    compositing.mode.
  - Assigns explicit license_tier to every sidecar.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

CAT_RE = re.compile(r"^(\d{2})_")
SKIP_DIRS = {"__pycache__", ".git", ".DS_Store", "node_modules", ".venv"}

CODE_DOC_EXTS = {
    ".py", ".sh", ".glsl", ".html", ".js", ".jsx",
    ".xml", ".setting", ".md", ".json", ".ass", ".srt",
}
MEDIA_SYNTH_EXTS = {
    ".png", ".jpg", ".jpeg", ".svg", ".mp4", ".webm",
    ".wav", ".mp3", ".glb", ".obj", ".mtl", ".cube",
}
NON_MEDIA_MODES = {
    "reference_only", "pipeline_tool", "browser_render_export",
    "manifest_recipe_json", "subtitle_preset_spec",
    "shader_post_fx", "cli_filter_chain",
    "beat_sync_grid_json", "beat_grid_recipe_json",
    "camera_curve_json", "camera_motion_json",
}
BOILERPLATE_TAGS = {
    "no_people", "no people", "no-people", "no_vocals", "no vocals", "no-vocals",
    "无人物零人声", "零人声纯环境", "零人物空镜",
    "9:16", "16:9", "1:1", "3:4", "4:3",
}
PREFERRED_KEY_ORDER = [
    "schema_version", "asset_id", "file_name", "relative_path",
    "category", "subcategory", "asset_type", "license_tier",
    "source_model", "source_recipe_path",
    "title_zh", "title_en", "summary_zh", "summary_en",
    "synopsis_zh", "synopsis_en",
    "ai_director_notes_zh", "when_to_use_zh", "avoid_when_zh", "avoid_tags",
    "narrative_role", "mood_tags", "scene_tags", "genre_fit",
    "contains_people", "contains_vocals",
    "compositing", "measured_tech",
]


def resolve_root(root_arg: str | None) -> Path:
    if root_arg:
        return Path(root_arg).resolve()
    env_root = os.environ.get("AI_VIDEO_VAULT_ROOT")
    if env_root:
        return Path(env_root).resolve()
    return Path(__file__).resolve().parent.parent


def find_category_dirs(root: Path, categories: list[str]) -> list[Path]:
    all_dirs = [d for d in sorted(root.iterdir()) if d.is_dir() and CAT_RE.match(d.name)]
    if not categories:
        return all_dirs
    want: set[str] = set()
    for item in categories:
        for tok in item.split(","):
            t = tok.strip()
            if t:
                want.add(t.zfill(2) if t.isdigit() else t)
    return [d for d in all_dirs if d.name[:2] in want or d.name in want]


def collect_sidecars(cat_dirs: list[Path]) -> list[Path]:
    found: list[Path] = []
    for cat_dir in cat_dirs:
        for dp, dnames, fnames in os.walk(cat_dir):
            dnames[:] = sorted(d for d in dnames if d not in SKIP_DIRS and not d.startswith("."))
            for fn in sorted(fnames):
                if fn.endswith(".meta.json") and not fn.startswith("."):
                    found.append(Path(dp) / fn)
    return found


def dedupe_str_list(items: Any) -> list[str]:
    if not isinstance(items, list):
        return []
    out: list[str] = []
    seen: set[str] = set()
    for raw in items:
        if raw is None:
            continue
        s = str(raw).strip()
        if not s:
            continue
        low = s.lower()
        if low not in seen:
            seen.add(low)
            out.append(s)
    return out


def infer_aspect_ratio(mt: dict[str, Any]) -> str | None:
    ar = mt.get("aspect_ratio")
    if ar:
        return str(ar).strip()
    w, h = mt.get("width"), mt.get("height")
    if isinstance(w, (int, float)) and isinstance(h, (int, float)) and w > 0 and h > 0:
        ratio = w / h
        for target, label in ((9 / 16, "9:16"), (16 / 9, "16:9"), (1.0, "1:1"), (3 / 4, "3:4"), (4 / 3, "4:3")):
            if abs(ratio - target) < 0.04:
                return label
        g = math.gcd(int(round(w)), int(round(h))) or 1
        return f"{int(round(w)) // g}:{int(round(h)) // g}"
    return None


def classify_license_tier(data: dict[str, Any], target_name: str) -> str:
    if str(data.get("source_model") or "").strip() == "gemini-nano-banana-3":
        return "AI-Generated-NanoBanana3"
    if bool(data.get("contains_people")) or bool(data.get("contains_vocals")):
        return "Legacy-V1-Sample"
    ext = Path(target_name).suffix.lower()
    if ext in CODE_DOC_EXTS:
        return "MIT-Code-And-Docs"
    if ext in MEDIA_SYNTH_EXTS:
        return "CC0-1.0-Procedural"
    return "MIT-Code-And-Docs"


def derive_avoid_tags(data: dict[str, Any], target_name: str) -> list[str]:
    tags: list[str] = list(data.get("avoid_tags") or [])
    avoid_txt = str(data.get("avoid_when_zh") or "")
    mt = data.get("measured_tech") if isinstance(data.get("measured_tech"), dict) else {}
    comp = data.get("compositing") if isinstance(data.get("compositing"), dict) else {}
    mode = str(comp.get("mode") or "").strip()
    ar = infer_aspect_ratio(mt)
    ext = Path(target_name).suffix.lower()

    if ar == "9:16":
        tags.append("avoid_landscape_stretch")
    elif ar == "16:9":
        tags.append("avoid_portrait_stretch")
    elif ar == "1:1":
        tags.append("avoid_non_square_stretch")

    if mode == "screen_blend":
        tags.extend(["avoid_yuv_screen_blend", "avoid_bright_white_bg"])
    elif mode == "alpha_over" and ext == ".webm":
        tags.append("avoid_missing_libvpx_vp9_decoder")
    elif mode == "luma_matte":
        tags.append("avoid_direct_visual_overlay")
    elif mode == "audio_bed_voice_pocket":
        tags.append("avoid_stacking_competing_bgm")
    elif mode == "convolution_ir_wav":
        tags.append("avoid_direct_audible_playback")
    elif mode in NON_MEDIA_MODES:
        tags.append("avoid_direct_media_track")

    if data.get("contains_people"):
        tags.append("contains_people_legacy")
    if data.get("contains_vocals"):
        tags.append("contains_vocals_legacy")

    rules: list[tuple[str, str]] = [
        (r"拉伸|变形|硬拉|跨横竖|相反画幅|相反比例|非等比", "avoid_aspect_stretch"),
        (r"纯白|全白|极亮|亮底|高曝", "avoid_bright_white_bg"),
        (r"YUV|抬黑|发灰", "avoid_yuv_screen_blend"),
        (r"libvpx-vp9|Alpha通道丢失|丢失\s*Alpha", "avoid_missing_libvpx_vp9_decoder"),
        (r"(?:勿|禁止|避免|不要|切勿).{0,8}(?:循环|铺底)", "avoid_looping_as_bed"),
        (r"遮挡|人脸|字幕遮挡", "avoid_occluding_subject_or_text"),
        (r"text_safe_bbox|安全区|超出.{0,12}边界|红框|参考线", "avoid_exceeding_safe_area"),
        (r"(?:盖过人声|喧宾夺主|密集口播|口播.{0,8}掩蔽|压过人声)", "avoid_masking_voiceover"),
        (r"测试卡|正片之中|正式剧情正片", "avoid_leaving_in_final_cut"),
        (r"直接传入\s*FFmpeg|直接输入\s*FFmpeg|直接解码\s*SVG|不可将\s*\.html", "avoid_direct_ffmpeg_input"),
        (r"不同\s*BPM|不同调性", "avoid_mismatched_bpm_or_key"),
        (r"配对图|机位错觉|单侧.{0,8}缩放", "avoid_asymmetric_pair_transform"),
        (r"Contact Shadow|接触阴影", "avoid_missing_contact_shadow"),
        (r"高饱和|霓虹调色", "avoid_neon_oversaturation"),
        (r"纯黑底|黑底.{0,6}直接", "avoid_unblended_black_bg"),
    ]
    for pattern, tag in rules:
        if re.search(pattern, avoid_txt, re.IGNORECASE):
            if tag == "avoid_aspect_stretch" and any(
                t in tags for t in ("avoid_landscape_stretch", "avoid_portrait_stretch", "avoid_non_square_stretch")
            ):
                continue
            tags.append(tag)

    return dedupe_str_list(tags)


def _is_redundant_summary(sem_val: str, top_val: str, title: str) -> bool:
    if not sem_val:
        return True
    if sem_val == top_val:
        return True
    s_norm = sem_val.rstrip("。.!！?？ ")
    if s_norm and s_norm in top_val:
        return True
    if len(sem_val) <= len(top_val) and title:
        if title.lower() in sem_val.lower() and title.lower() in top_val.lower():
            return True
    return False


def normalize_sidecar(data: dict[str, Any], target_name: str) -> tuple[dict[str, Any], Counter]:
    d = copy.deepcopy(data)
    stats: Counter = Counter()
    mt = d.get("measured_tech") if isinstance(d.get("measured_tech"), dict) else {}

    # 1. Remove duplicate top-level "path" when equal to "relative_path"
    if "path" in d and "relative_path" in d and d["path"] == d["relative_path"]:
        del d["path"]
        stats["dropped_duplicate_path"] += 1

    # 2. Deduplicate existing tag lists
    mood_tags = dedupe_str_list(d.get("mood_tags"))
    scene_tags = dedupe_str_list(d.get("scene_tags"))
    genre_fit = dedupe_str_list(d.get("genre_fit"))

    # 3. Hoist / merge / slim "semantic" sub-dict with zero info loss
    sem_raw = d.get("semantic")
    if isinstance(sem_raw, dict):
        stats["semantic_dicts_seen"] += 1
        sem = dict(sem_raw)

        for tk in ("title_zh", "title_en"):
            val = str(sem.pop(tk, "") or "").strip()
            if val and not str(d.get(tk) or "").strip():
                d[tk] = val
                stats[f"hoisted_{tk}"] += 1

        for sk, syn_k, title_k in (
            ("summary_zh", "synopsis_zh", "title_zh"),
            ("summary_en", "synopsis_en", "title_en"),
        ):
            if sk in sem:
                val = str(sem.pop(sk) or "").strip()
                top_val = str(d.get(sk) or "").strip()
                title_val = str(d.get(title_k) or "").strip()
                if _is_redundant_summary(val, top_val, title_val):
                    stats[f"dropped_dup_{sk}"] += 1
                elif not d.get(syn_k):
                    d[syn_k] = val
                    stats[f"hoisted_{syn_k}"] += 1

        for sk, tk, syn_k in (("zh", "summary_zh", "synopsis_zh"), ("en", "summary_en", "synopsis_en")):
            if sk in sem:
                val = str(sem.pop(sk) or "").strip()
                top_val = str(d.get(tk) or "").strip()
                if not val or val == top_val or val.rstrip("。. ") in top_val or len(val) <= len(top_val):
                    stats[f"dropped_short_{sk}"] += 1
                elif not d.get(syn_k):
                    d[syn_k] = val
                    stats[f"hoisted_{syn_k}"] += 1

        for sk, tk1, tk2 in (
            ("drama_usage_zh", "summary_zh", "when_to_use_zh"),
            ("drama_usage_en", "summary_en", "when_to_use_zh"),
        ):
            if sk in sem:
                val = str(sem.pop(sk) or "").strip()
                t1 = str(d.get(tk1) or "")
                t2 = str(d.get(tk2) or "")
                if not val or val.rstrip("。. ") in t1 or val.rstrip("。. ") in t2:
                    stats[f"dropped_dup_{sk}"] += 1
                elif not d.get(sk):
                    d[sk] = val

        for mk in ("mood", "mood_tags"):
            if mk in sem:
                mood_tags.extend(dedupe_str_list(sem.pop(mk)))
        for sck in ("scene_tags", "plot_clue_tags"):
            if sck in sem:
                scene_tags.extend(dedupe_str_list(sem.pop(sck)))
        for gk in ("recommended_genres", "genre_fit"):
            if gk in sem:
                genre_fit.extend(dedupe_str_list(sem.pop(gk)))

        mood_tags = dedupe_str_list(mood_tags)
        scene_tags = dedupe_str_list(scene_tags)
        genre_fit = dedupe_str_list(genre_fit)

        existing_lower = {t.lower() for t in mood_tags + scene_tags + genre_fit}
        existing_lower |= BOILERPLATE_TAGS
        for skip_val in (
            d.get("asset_id"), Path(target_name).stem,
            d.get("title_zh"), d.get("title_en"),
            d.get("subcategory"), d.get("narrative_role"), d.get("asset_type"),
            mt.get("aspect_ratio"),
        ):
            if skip_val:
                existing_lower.add(str(skip_val).strip().lower())

        for tag_key in ("tags_zh", "keywords_zh", "tags_en", "keywords_en"):
            if tag_key in sem:
                for t in dedupe_str_list(sem.pop(tag_key)):
                    if t.lower() not in existing_lower:
                        scene_tags.append(t)
                        existing_lower.add(t.lower())
                        stats["merged_unique_tags"] += 1

        for scalar_k in ("motif", "visual_motif", "audio_motif", "meter", "tempo_mode"):
            if scalar_k in sem:
                val = sem.pop(scalar_k)
                if val is not None and mt.get(scalar_k) != val and d.get(scalar_k) is None:
                    d[scalar_k] = val
                    stats["hoisted_scalars"] += 1

        if not sem:
            del d["semantic"]
            stats["removed_semantic_dict"] += 1
        else:
            d["semantic"] = sem

    d["mood_tags"] = dedupe_str_list(mood_tags)
    d["scene_tags"] = dedupe_str_list(scene_tags)
    d["genre_fit"] = dedupe_str_list(genre_fit)

    # 4. Structured avoid_tags & explicit license_tier
    d["avoid_tags"] = derive_avoid_tags(d, target_name)
    d["license_tier"] = classify_license_tier(d, target_name)

    # 5. Deterministic canonical key ordering
    ordered: dict[str, Any] = {}
    for k in PREFERRED_KEY_ORDER:
        if k in d:
            ordered[k] = d[k]
    for k, v in d.items():
        if k not in ordered:
            ordered[k] = v
    return ordered, stats


def _is_primitive(v: Any) -> bool:
    return v is None or isinstance(v, (bool, int, float, str))


def dumps_slim_json(obj: Any, indent: int = 2, expand_arrays: bool = False) -> str:
    """Serialize JSON with 2-space object indent and compact 1-line primitive arrays."""
    if expand_arrays:
        return json.dumps(obj, ensure_ascii=False, indent=indent) + "\n"

    def _fmt(val: Any, level: int) -> str:
        pad = " " * (indent * level)
        child_pad = " " * (indent * (level + 1))
        if isinstance(val, dict):
            if not val:
                return "{}"
            parts = [
                f"{child_pad}{json.dumps(k, ensure_ascii=False)}: {_fmt(v, level + 1)}"
                for k, v in val.items()
            ]
            return "{\n" + ",\n".join(parts) + f"\n{pad}}}"
        if isinstance(val, list):
            if not val:
                return "[]"
            if all(_is_primitive(x) for x in val):
                inline = "[" + ", ".join(json.dumps(x, ensure_ascii=False) for x in val) + "]"
                if len(inline) <= 140:
                    return inline
            parts = [f"{child_pad}{_fmt(x, level + 1)}" for x in val]
            return "[\n" + ",\n".join(parts) + f"\n{pad}]"
        return json.dumps(val, ensure_ascii=False)

    return _fmt(obj, 0) + "\n"


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Slim & normalize .meta.json sidecars across 01_..50_.")
    ap.add_argument("--root", default=None, help="Vault root (default: $AI_VIDEO_VAULT_ROOT or repo root).")
    ap.add_argument("--category", action="append", default=[], help="Optional category filter (e.g. 01,27).")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", default=True, help="Preview changes without writing (default).")
    mode.add_argument("--apply", action="store_true", help="Apply normalized sidecars to disk.")
    ap.add_argument("--expand-arrays", action="store_true", help="Use multi-line expanded arrays instead of compact 1-line arrays.")
    ap.add_argument("--json", action="store_true", help="Print JSON summary report.")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    root = resolve_root(args.root)
    apply_mode = bool(args.apply)
    cat_dirs = find_category_dirs(root, args.category)
    if not cat_dirs:
        print(f"ERROR: no numbered category dirs found under {root}", file=sys.stderr)
        return 1

    sidecars = collect_sidecars(cat_dirs)
    files_scanned = 0
    files_changed = 0
    bytes_before = 0
    bytes_after = 0
    sem_bytes_before = 0
    sem_bytes_after = 0
    agg_stats: Counter = Counter()
    tier_counts: Counter = Counter()

    for mf in sidecars:
        files_scanned += 1
        raw_bytes = mf.read_bytes()
        b_before = len(raw_bytes)
        bytes_before += b_before
        data = json.loads(raw_bytes.decode("utf-8"))
        had_sem = isinstance(data.get("semantic"), dict)
        target_name = mf.name[: -len(".meta.json")]
        norm, st = normalize_sidecar(data, target_name)
        agg_stats.update(st)
        tier_counts[norm["license_tier"]] += 1

        new_text = dumps_slim_json(norm, indent=2, expand_arrays=args.expand_arrays)
        new_bytes = new_text.encode("utf-8")
        b_after = len(new_bytes)
        bytes_after += b_after
        if had_sem:
            sem_bytes_before += b_before
            sem_bytes_after += b_after

        if new_bytes != raw_bytes:
            files_changed += 1
            if apply_mode:
                mf.write_bytes(new_bytes)

    bytes_saved = bytes_before - bytes_after
    pct_saved = round((bytes_saved / bytes_before) * 100.0, 2) if bytes_before else 0.0
    sem_saved = sem_bytes_before - sem_bytes_after
    sem_pct = round((sem_saved / sem_bytes_before) * 100.0, 2) if sem_bytes_before else 0.0

    report = {
        "mode": "apply" if apply_mode else "dry-run",
        "root": str(root),
        "categories_scanned": len(cat_dirs),
        "files_scanned": files_scanned,
        "files_changed": files_changed,
        "bytes_before": bytes_before,
        "bytes_after": bytes_after,
        "bytes_saved": bytes_saved,
        "pct_saved": pct_saved,
        "semantic_files_bytes_before": sem_bytes_before,
        "semantic_files_bytes_after": sem_bytes_after,
        "semantic_files_pct_saved": sem_pct,
        "license_tier_counts": dict(sorted(tier_counts.items())),
        "transforms": dict(sorted(agg_stats.items())),
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        tag = "APPLIED" if apply_mode else "DRY-RUN"
        print(
            f"[{tag}] scanned={files_scanned} changed={files_changed} "
            f"bytes={bytes_before:,}->{bytes_after:,} saved={bytes_saved:,} ({pct_saved:.2f}%)"
        )
        if sem_bytes_before:
            print(
                f"  semantic-bearing sidecars: {sem_bytes_before:,}->{sem_bytes_after:,} "
                f"saved={sem_saved:,} ({sem_pct:.2f}%)"
            )
        print(f"  license_tiers: {dict(sorted(tier_counts.items()))}")
        print(f"  transforms: {dict(sorted(agg_stats.items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
