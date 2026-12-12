#!/usr/bin/env python3
"""Standalone schema and 1:1 parity auditor for numbered video library categories and .meta.json sidecars."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parents[2]).resolve()
CAT_RE = re.compile(r"^(\d{2})_")
SKIP_DIRS = {"__pycache__", ".git", ".DS_Store", "node_modules", ".venv"}
CDN_RE = re.compile(
    r"(?:src|href)\s*=\s*['\"]https?://|unpkg\.com|jsdelivr\.net|cdnjs\.cloudflare\.com|fonts\.googleapis\.com",
    re.IGNORECASE,
)
REQUIRED_KEYS = (
    "schema_version",
    "asset_id",
    "file_name",
    "relative_path",
    "category",
    "asset_type",
    "summary_zh",
    "summary_en",
    "contains_people",
    "contains_vocals",
    "compositing",
    "measured_tech",
)
STRICT_KEYS = ("ai_director_notes_zh", "when_to_use_zh", "narrative_role", "mood_tags", "scene_tags", "genre_fit")
VALID_MODES = {
    "direct_track",
    "screen_blend",
    "alpha_over",
    "luma_matte",
    "lut3d_grade",
    "chroma_key",
    "overlay_blend",
    "multiply_blend",
    "audio_bus",
    "audio_bed_voice_pocket",
    "convolution_ir_wav",
    "reference_or_tool",
    "reference_only",
    "pipeline_tool",
    "browser_render_export",
    "subtitle_burn_in",
    "subtitle_preset_spec",
    "manifest_recipe_json",
    "3d_scene_import",
    "shader_post_fx",
    "cli_filter_chain",
    "beat_sync_grid_json",
    "beat_grid_recipe_json",
    "camera_curve_json",
    "camera_motion_json",
    "screen_or_luma_blend",
    "overlay_or_multiply",
    "add_blend",
}


def find_target_dirs(root: Path, categories: list[str]) -> list[Path]:
    all_dirs = [d for d in sorted(root.iterdir()) if d.is_dir() and CAT_RE.match(d.name)]
    if not categories:
        return all_dirs
    want: set[str] = set()
    for item in categories:
        for tok in item.split(","):
            t = tok.strip()
            if t:
                want.add(t.zfill(2) if t.isdigit() else t)
    matched = [d for d in all_dirs if d.name[:2] in want or d.name in want]
    return matched


def validate_sidecar(meta_path: Path, root: Path, strict: bool) -> tuple[list[str], list[str], str | None]:
    errors: list[str] = []
    warnings: list[str] = []
    asset_id: str | None = None
    try:
        data = json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"{meta_path.name}: invalid JSON ({exc})"], warnings, None

    if not isinstance(data, dict):
        return [f"{meta_path.name}: top-level JSON must be an object"], warnings, None

    for key in REQUIRED_KEYS:
        if key not in data:
            errors.append(f"{meta_path.name}: missing required key '{key}'")

    asset_id = str(data.get("asset_id") or "")
    expected_asset_name = meta_path.name[: -len(".meta.json")]
    asset_path = meta_path.parent / expected_asset_name

    if data.get("file_name") and data["file_name"] != expected_asset_name:
        errors.append(f"{meta_path.name}: file_name '{data['file_name']}' != '{expected_asset_name}'")

    if root in meta_path.resolve().parents:
        exp_rel = asset_path.resolve().relative_to(root.resolve()).as_posix()
        if data.get("relative_path") and data["relative_path"] != exp_rel:
            errors.append(f"{meta_path.name}: relative_path mismatch '{data['relative_path']}' != '{exp_rel}'")

    comp = data.get("compositing")
    if not isinstance(comp, dict) or not comp.get("mode"):
        errors.append(f"{meta_path.name}: compositing.mode missing")
    elif strict and comp["mode"] not in VALID_MODES:
        warnings.append(f"{meta_path.name}: unusual compositing.mode '{comp['mode']}'")

    mt = data.get("measured_tech")
    if not isinstance(mt, dict):
        errors.append(f"{meta_path.name}: measured_tech must be an object")

    if strict:
        for key in STRICT_KEYS:
            if not data.get(key):
                warnings.append(f"{meta_path.name}: missing strict field '{key}'")
        if isinstance(comp, dict) and not comp.get("ffmpeg_snippet"):
            warnings.append(f"{meta_path.name}: missing compositing.ffmpeg_snippet")
        if asset_path.exists() and isinstance(mt, dict) and "file_size_bytes" in mt:
            actual_sz = asset_path.stat().st_size
            if int(mt["file_size_bytes"]) != actual_sz:
                warnings.append(f"{meta_path.name}: file_size_bytes {mt['file_size_bytes']} != disk {actual_sz}")
        if asset_path.suffix.lower() == ".html" and asset_path.exists():
            txt = asset_path.read_text(encoding="utf-8", errors="ignore")
            m = CDN_RE.search(txt)
            if m:
                errors.append(f"{asset_path.name}: external CDN/URL reference found ({m.group(0)})")

    return errors, warnings, asset_id or None


def audit_directory(cat_dir: Path, root: Path, strict: bool) -> dict[str, Any]:
    assets: list[Path] = []
    metas: list[Path] = []
    for dp, dnames, fnames in os.walk(cat_dir):
        dnames[:] = sorted(d for d in dnames if d not in SKIP_DIRS and not d.startswith("."))
        for fn in sorted(fnames):
            if fn.startswith("."):
                continue
            p = Path(dp) / fn
            if fn.endswith(".meta.json"):
                metas.append(p)
            else:
                assets.append(p)

    meta_set = {m.resolve() for m in metas}
    asset_set = {a.resolve() for a in assets}
    missing = [a.relative_to(root).as_posix() for a in assets if Path(f"{a}.meta.json").resolve() not in meta_set]
    orphans = [
        m.relative_to(root).as_posix()
        for m in metas
        if (m.parent / m.name[: -len(".meta.json")]).resolve() not in asset_set
    ]

    errors: list[str] = [f"Missing sidecar: {p}" for p in missing] + [f"Orphan sidecar: {p}" for p in orphans]
    warnings: list[str] = []
    seen_ids: dict[str, str] = {}

    for m in metas:
        errs, warns, aid = validate_sidecar(m, root, strict)
        errors.extend(errs)
        warnings.extend(warns)
        if aid:
            if aid in seen_ids:
                errors.append(f"Duplicate asset_id '{aid}': {m.name} and {seen_ids[aid]}")
            seen_ids[aid] = m.name

    return {
        "category": cat_dir.name,
        "asset_count": len(assets),
        "meta_count": len(metas),
        "missing_sidecars": len(missing),
        "orphan_sidecars": len(orphans),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors[:50],
        "warnings": warnings[:50],
    }


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Fast standalone schema & 1:1 .meta.json parity auditor for numbered library categories or a single sidecar."
    )
    ap.add_argument("--root", default=str(ROOT), help="Repository root directory.")
    ap.add_argument("--category", action="append", default=[], help="Category number/prefix (e.g. 17 or 16,17). Repeatable.")
    ap.add_argument("--file", default=None, help="Audit a single asset or .meta.json file.")
    ap.add_argument("--strict", action="store_true", help="Enable strict field, file-size, and HTML zero-CDN checks.")
    ap.add_argument("--json-report", default=None, help="Write JSON report to file path (or '-' for stdout JSON only).")
    ap.add_argument("--dry-run", action="store_true", help="List discovered target scope without writing report files.")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(args.root).resolve()

    if args.file:
        target = Path(args.file).resolve()
        meta = target if target.name.endswith(".meta.json") else Path(f"{target}.meta.json")
        if not meta.exists():
            print(json.dumps({"ok": False, "error": f"Sidecar not found: {meta}"}, ensure_ascii=False, indent=2))
            return 1
        errs, warns, aid = validate_sidecar(meta, root, args.strict)
        report = {
            "mode": "single_file",
            "meta_path": str(meta),
            "asset_id": aid,
            "strict": args.strict,
            "ok": len(errs) == 0,
            "errors": errs,
            "warnings": warns,
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if not errs else 1

    dirs = find_target_dirs(root, args.category)
    if not dirs:
        print("ERROR: no matching numbered categories found.", file=sys.stderr)
        return 1

    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "root": str(root),
            "strict": args.strict,
            "categories": [d.name for d in dirs],
        }, ensure_ascii=False, indent=2))
        return 0

    results = [audit_directory(d, root, args.strict) for d in dirs]
    total_assets = sum(r["asset_count"] for r in results)
    total_metas = sum(r["meta_count"] for r in results)
    total_errors = sum(r["error_count"] for r in results)
    total_warnings = sum(r["warning_count"] for r in results)
    report = {
        "root": str(root),
        "strict": args.strict,
        "ok": total_errors == 0,
        "categories_checked": len(results),
        "total_assets": total_assets,
        "total_metas": total_metas,
        "total_errors": total_errors,
        "total_warnings": total_warnings,
        "results": results,
    }

    if args.json_report == "-":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        if args.json_report:
            Path(args.json_report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(
            f"[{'PASS' if report['ok'] else 'FAIL'}] checked={len(results)} categories, "
            f"assets={total_assets}, metas={total_metas}, errors={total_errors}, warnings={total_warnings}"
        )
        for r in results:
            if r["error_count"]:
                print(f"  FAIL {r['category']}: {r['error_count']} error(s) — {r['errors'][0]}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
