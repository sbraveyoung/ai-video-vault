#!/usr/bin/env python3
"""Open-source release exporter & deterministic media shard packager.

Separates lightweight Git-tracked code/docs/recipes/sidecars (< 60 MB) from
heavy binary media shards (~7.1 GB) hostable on Hugging Face Datasets or
Cloudflare R2.

Usage:
  # Generate deterministic manifest across all 50 categories:
  python scripts/export_opensource_release.py --manifest-only --out media_shards_manifest.json

  # Build reproducible media-only .tar.gz shards for specific or all categories:
  python scripts/export_opensource_release.py --build-tarballs /tmp/shards --category 01,27
"""

from __future__ import annotations

import argparse
import datetime as dt
import gzip
import hashlib
import json
import os
import re
import sys
import tarfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

CAT_RE = re.compile(r"^(\d{2})_")
SKIP_DIRS = {"__pycache__", ".git", ".DS_Store", "node_modules", ".venv"}

# Matches .gitignore binary media extensions (excludes .meta.json and text/code/SVG)
BINARY_MEDIA_EXTS = {
    ".mp4", ".webm", ".mov", ".mkv",
    ".wav", ".mp3", ".flac", ".ogg",
    ".png", ".jpg", ".jpeg", ".webp",
    ".glb", ".gltf", ".obj", ".mtl", ".cube",
    ".ttf", ".otf",
}
CODE_DOC_EXTS = {
    ".py", ".sh", ".glsl", ".html", ".js", ".jsx",
    ".xml", ".setting", ".md", ".json", ".ass", ".srt",
}
DEFAULT_BASE_URL = "https://huggingface.co/datasets/YOUR_ORG/ai-video-vault/resolve/main/shards"


def resolve_root(root_arg: str | None) -> Path:
    if root_arg:
        return Path(root_arg).resolve()
    env_root = os.environ.get("AI_VIDEO_VAULT_ROOT")
    if env_root:
        return Path(env_root).resolve()
    return Path(__file__).resolve().parent.parent


def find_category_dirs(root: Path, categories: list[str]) -> list[Path]:
    all_dirs = sorted(
        [d for d in root.iterdir() if d.is_dir() and CAT_RE.match(d.name)],
        key=lambda p: (int(p.name[:2]), p.name),
    )
    if not categories:
        return all_dirs
    want: set[str] = set()
    for item in categories:
        for tok in item.split(","):
            t = tok.strip()
            if t and t.lower() != "all":
                want.add(t.zfill(2) if t.isdigit() else t)
    if not want:
        return all_dirs
    return [d for d in all_dirs if d.name[:2] in want or d.name in want]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def infer_license_tier(meta_path: Path, target_name: str) -> str:
    if meta_path.is_file():
        try:
            d = json.loads(meta_path.read_text(encoding="utf-8"))
            if d.get("license_tier"):
                return str(d["license_tier"])
            if str(d.get("source_model") or "").strip() == "gemini-nano-banana-3":
                return "AI-Generated-NanoBanana3"
            if bool(d.get("contains_people")) or bool(d.get("contains_vocals")):
                return "Legacy-V1-Sample"
        except Exception:
            pass
    ext = Path(target_name).suffix.lower()
    if ext in CODE_DOC_EXTS:
        return "MIT-Code-And-Docs"
    return "CC0-1.0-Procedural"


def compute_tree_sha256(entries: list[dict[str, Any]]) -> str:
    h = hashlib.sha256()
    for ent in sorted(entries, key=lambda x: x["relative_path"]):
        line = f"{ent['relative_path']}\t{ent['size_bytes']}\t{ent['sha256']}\n"
        h.update(line.encode("utf-8"))
    return h.hexdigest()


def scan_category(root: Path, cat_dir: Path, base_url: str, workers: int) -> tuple[dict[str, Any], list[Path]]:
    cat_num = cat_dir.name[:2]
    primary_files: list[Path] = []
    sidecar_files: list[Path] = []
    media_files: list[Path] = []
    git_files: list[Path] = []

    for dp, dnames, fnames in os.walk(cat_dir):
        dnames[:] = sorted(d for d in dnames if d not in SKIP_DIRS and not d.startswith("."))
        for fn in sorted(fnames):
            if fn.startswith("."):
                continue
            p = Path(dp) / fn
            if fn.endswith(".meta.json"):
                sidecar_files.append(p)
            else:
                primary_files.append(p)
                if p.suffix.lower() in BINARY_MEDIA_EXTS:
                    media_files.append(p)
                else:
                    git_files.append(p)

    media_files.sort(key=lambda p: p.relative_to(root).as_posix())
    if workers > 1 and len(media_files) > 1:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            digests = list(ex.map(sha256_file, media_files))
    else:
        digests = [sha256_file(p) for p in media_files]

    media_entries: list[dict[str, Any]] = []
    media_bytes = 0
    for p, dig in zip(media_files, digests):
        sz = p.stat().st_size
        media_bytes += sz
        media_entries.append({
            "relative_path": p.relative_to(root).as_posix(),
            "size_bytes": sz,
            "sha256": dig,
        })

    git_bytes = sum(p.stat().st_size for p in git_files) + sum(p.stat().st_size for p in sidecar_files)

    tier_counts: Counter = Counter()
    for p in primary_files:
        tier = infer_license_tier(Path(f"{p}.meta.json"), p.name)
        tier_counts[tier] += 1

    shard_filename = f"cat_{cat_num}_media.tar.gz" if media_files else None
    download_url = f"{base_url.rstrip('/')}/{shard_filename}" if shard_filename else None

    shard_rec = {
        "category_num": cat_num,
        "category_dir": cat_dir.name,
        "shard_filename": shard_filename,
        "download_url": download_url,
        "has_binary_media": bool(media_files),
        "primary_asset_count": len(primary_files),
        "sidecar_count": len(sidecar_files),
        "binary_media_count": len(media_files),
        "binary_media_bytes": media_bytes,
        "git_tracked_count": len(git_files) + len(sidecar_files),
        "git_tracked_bytes": git_bytes,
        "tree_sha256": compute_tree_sha256(media_entries),
        "tarball_bytes": None,
        "tarball_sha256": None,
        "license_tier_counts": dict(sorted(tier_counts.items())),
        "files": media_entries,
    }
    return shard_rec, media_files


def build_reproducible_tarball(root: Path, media_files: list[Path], out_path: Path) -> tuple[int, str]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_suffix(out_path.suffix + ".tmp")

    def _norm(ti: tarfile.TarInfo) -> tarfile.TarInfo:
        ti.uid = 0
        ti.gid = 0
        ti.uname = ""
        ti.gname = ""
        ti.mtime = 0
        return ti

    with tmp_path.open("wb") as raw_fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw_fh, mtime=0, compresslevel=6) as gz_fh:
            with tarfile.open(fileobj=gz_fh, mode="w", format=tarfile.PAX_FORMAT) as tf:
                for p in sorted(media_files, key=lambda x: x.relative_to(root).as_posix()):
                    rel = p.relative_to(root).as_posix()
                    tf.add(str(p), arcname=rel, recursive=False, filter=_norm)

    tmp_path.replace(out_path)
    return out_path.stat().st_size, sha256_file(out_path)


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Build deterministic shard manifest and media-only .tar.gz release shards.")
    ap.add_argument("--root", default=None, help="Vault root (default: $AI_VIDEO_VAULT_ROOT or repo root).")
    ap.add_argument("--category", action="append", default=[], help="Optional category nums (e.g. 01,27). Default: all.")
    ap.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
        help="Base URL placeholder for Hugging Face Datasets / Cloudflare R2 shard downloads.",
    )
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--manifest-only", action="store_true", help="Compute and write media_shards_manifest.json only.")
    mode.add_argument("--build-tarballs", metavar="OUT_DIR", help="Build per-category media-only .tar.gz shards in OUT_DIR.")
    ap.add_argument("--out", default=None, help="Manifest output path (default: <root>/media_shards_manifest.json or <OUT_DIR>/media_shards_manifest.json).")
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4), help="Parallel SHA-256 worker threads.")
    ap.add_argument("--json", action="store_true", help="Print JSON summary to stdout.")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    root = resolve_root(args.root)
    cat_dirs = find_category_dirs(root, args.category)
    if not cat_dirs:
        print(f"ERROR: no matching numbered categories under {root}", file=sys.stderr)
        return 1

    tar_out_dir = Path(args.build_tarballs).resolve() if args.build_tarballs else None
    if args.out:
        manifest_path = Path(args.out).resolve()
    elif tar_out_dir:
        manifest_path = tar_out_dir / "media_shards_manifest.json"
    else:
        manifest_path = root / "media_shards_manifest.json"

    shards: list[dict[str, Any]] = []
    total_tiers: Counter = Counter()
    built_tarballs = 0

    for cat_dir in cat_dirs:
        rec, media_files = scan_category(root, cat_dir, args.base_url, args.workers)
        total_tiers.update(rec["license_tier_counts"])
        if tar_out_dir and media_files and rec["shard_filename"]:
            tb_path = tar_out_dir / rec["shard_filename"]
            tb_size, tb_sha = build_reproducible_tarball(root, media_files, tb_path)
            rec["tarball_bytes"] = tb_size
            rec["tarball_sha256"] = tb_sha
            built_tarballs += 1
        shards.append(rec)

    manifest = {
        "schema_version": "1.0",
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "base_url": args.base_url.rstrip("/"),
        "binary_media_extensions": sorted(BINARY_MEDIA_EXTS),
        "totals": {
            "categories": len(shards),
            "shards_with_media": sum(1 for s in shards if s["has_binary_media"]),
            "primary_assets": sum(s["primary_asset_count"] for s in shards),
            "sidecars": sum(s["sidecar_count"] for s in shards),
            "binary_media_files": sum(s["binary_media_count"] for s in shards),
            "binary_media_bytes": sum(s["binary_media_bytes"] for s in shards),
            "git_tracked_files": sum(s["git_tracked_count"] for s in shards),
            "git_tracked_bytes": sum(s["git_tracked_bytes"] for s in shards),
            "tarballs_built": built_tarballs,
            "license_tier_counts": dict(sorted(total_tiers.items())),
        },
        "shards": shards,
    }

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary = {
        "ok": True,
        "mode": "build-tarballs" if tar_out_dir else "manifest-only",
        "manifest_path": str(manifest_path),
        "tarballs_dir": str(tar_out_dir) if tar_out_dir else None,
        "totals": manifest["totals"],
    }
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        t = manifest["totals"]
        print(
            f"[OK] wrote {manifest_path} | cats={t['categories']} "
            f"(media_shards={t['shards_with_media']}) | primary={t['primary_assets']} "
            f"sidecars={t['sidecars']} | media={t['binary_media_files']} files "
            f"({t['binary_media_bytes']/1048576:.2f} MB) | git_cats={t['git_tracked_bytes']/1048576:.2f} MB"
        )
        if tar_out_dir:
            print(f"  built {built_tarballs} media-only .tar.gz shard(s) in {tar_out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
