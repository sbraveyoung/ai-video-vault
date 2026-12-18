#!/usr/bin/env python3
"""List, verify, and pull per-category binary media shards or curated presets.

Supports `media_shards_manifest.json` (per-category shards) and
`starter_pack_manifest.json` (`--preset starter` lightweight ~86 MB onboarding
pack), plus workflow category presets (`drama9x16`, `xhs34`, `explainer16x9`,
`overlays`). Works with any HTTPS static host (GitHub Releases, Hugging Face
Datasets, Cloudflare R2) or local file:// URLs for offline mirror sync.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path
from typing import Any


PRESET_SPECS: dict[str, dict[str, Any]] = {
    "starter": {
        "kind": "starter_pack",
        "description": "Lightweight onboarding pack (~86 MB): both 9:16 & 16:9 Autopilot demos, room_01, H3 B-roll, ACE-Step, alpha transitions, foley, LUTs, covers & HUDs.",
        "categories": [],
    },
    "drama9x16": {
        "kind": "category_bundle",
        "description": "9:16 vertical short-drama & suspense production bundle.",
        "categories": ["01", "02", "03", "08", "21", "27", "28", "33", "35", "41", "44"],
    },
    "xhs34": {
        "kind": "category_bundle",
        "description": "3:4 Xiaohongshu lifestyle & product showcase bundle.",
        "categories": ["01", "02", "12", "21", "23", "44"],
    },
    "explainer16x9": {
        "kind": "category_bundle",
        "description": "16:9 knowledge explainer, data chart & documentary bundle.",
        "categories": ["01", "02", "09", "14", "22", "24", "30", "42", "46"],
    },
    "overlays": {
        "kind": "category_bundle",
        "description": "Transitions, VFX, safezones, lens bokeh, callouts, mattes & alpha overlays.",
        "categories": ["03", "04", "11", "20", "21", "23", "24", "39", "42", "44", "46"],
    },
}


def resolve_root(root_arg: str | None) -> Path:
    if root_arg:
        return Path(root_arg).resolve()
    env_root = os.environ.get("AI_VIDEO_VAULT_ROOT")
    if env_root:
        return Path(env_root).resolve()
    return Path(__file__).resolve().parent.parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def fmt_bytes(n: int) -> str:
    if n >= 1024 ** 3:
        return f"{n / (1024 ** 3):.2f} GB"
    if n >= 1024 ** 2:
        return f"{n / (1024 ** 2):.2f} MB"
    if n >= 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n} B"


def select_shards(manifest: dict[str, Any], categories: list[str]) -> list[dict[str, Any]]:
    shards = manifest.get("shards") or []
    if not categories:
        return shards
    want: set[str] = set()
    for item in categories:
        for tok in item.split(","):
            t = tok.strip()
            if not t:
                continue
            if t.lower() == "all":
                return shards
            want.add(t.zfill(2) if t.isdigit() else t)
    return [s for s in shards if s.get("category_num") in want or s.get("category_dir") in want]


def verify_shard_files(root: Path, shard: dict[str, Any], fast: bool = False) -> dict[str, Any]:
    files = shard.get("files") or []
    missing: list[str] = []
    size_mismatch: list[str] = []
    hash_mismatch: list[str] = []
    verified = 0
    tree_hasher = hashlib.sha256()

    for ent in sorted(files, key=lambda x: x["relative_path"]):
        rel = ent["relative_path"]
        exp_sz = int(ent["size_bytes"])
        exp_sha = str(ent["sha256"])
        fpath = root / rel
        if not fpath.is_file():
            missing.append(rel)
            continue
        act_sz = fpath.stat().st_size
        if act_sz != exp_sz:
            size_mismatch.append(f"{rel} ({act_sz} != {exp_sz})")
            continue
        if fast:
            verified += 1
            continue
        act_sha = sha256_file(fpath)
        if act_sha != exp_sha:
            hash_mismatch.append(rel)
            continue
        verified += 1
        tree_hasher.update(f"{rel}\t{act_sz}\t{act_sha}\n".encode("utf-8"))

    tree_ok = True
    if not fast and not missing and not size_mismatch and not hash_mismatch:
        exp_tree = shard.get("tree_sha256")
        if exp_tree and tree_hasher.hexdigest() != exp_tree:
            tree_ok = False

    ok = (not missing and not size_mismatch and not hash_mismatch and tree_ok)
    return {
        "category_num": shard["category_num"],
        "category_dir": shard["category_dir"],
        "ok": ok,
        "expected_files": len(files),
        "verified_files": verified,
        "missing": missing[:20],
        "missing_count": len(missing),
        "size_mismatch": size_mismatch[:20],
        "hash_mismatch": hash_mismatch[:20],
        "tree_ok": tree_ok,
    }


def safe_extract_tar_gz(tar_path: Path, dest_root: Path) -> int:
    dest_resolved = dest_root.resolve()
    extracted = 0
    with tarfile.open(tar_path, mode="r:gz") as tf:
        members = tf.getmembers()
        for m in members:
            if m.islnk() or m.issym() or m.isdev():
                raise ValueError(f"Refusing unsafe tar member type: {m.name}")
            if os.path.isabs(m.name) or ".." in Path(m.name).parts:
                raise ValueError(f"Refusing path traversal member: {m.name}")
            target = (dest_resolved / m.name).resolve()
            if dest_resolved not in target.parents and target != dest_resolved:
                raise ValueError(f"Refusing out-of-root member: {m.name}")
        for m in members:
            if m.isfile():
                target = dest_resolved / m.name
                target.parent.mkdir(parents=True, exist_ok=True)
                src = tf.extractfile(m)
                if src is None:
                    continue
                with src, target.open("wb") as dst:
                    while True:
                        buf = src.read(1024 * 1024)
                        if not buf:
                            break
                        dst.write(buf)
                extracted += 1
    return extracted


def download_file(url: str, dest: Path) -> int:
    req = urllib.request.Request(url, headers={"User-Agent": "ai-video-vault-fetch/1.0"})
    total = 0
    with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as out:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
            total += len(chunk)
    return total


def load_starter_manifest(root: Path, starter_manifest_arg: str | None) -> tuple[Path, dict[str, Any] | None]:
    p = Path(starter_manifest_arg).resolve() if starter_manifest_arg else (root / "starter_pack_manifest.json")
    if not p.is_file():
        return p, None
    return p, json.loads(p.read_text(encoding="utf-8"))


def verify_starter_pack_files(root: Path, starter_manifest: dict[str, Any], fast: bool = False) -> dict[str, Any]:
    files = starter_manifest.get("files") or []
    missing: list[str] = []
    size_mismatch: list[str] = []
    hash_mismatch: list[str] = []
    verified = 0
    tree_hasher = hashlib.sha256()

    for ent in sorted(files, key=lambda x: x["relative_path"]):
        rel = ent["relative_path"]
        exp_sz = int(ent["size_bytes"])
        exp_sha = str(ent["sha256"])
        fpath = root / rel
        if not fpath.is_file():
            missing.append(rel)
            continue
        act_sz = fpath.stat().st_size
        if act_sz != exp_sz:
            size_mismatch.append(f"{rel} ({act_sz} != {exp_sz})")
            continue
        if fast:
            verified += 1
            continue
        act_sha = sha256_file(fpath)
        if act_sha != exp_sha:
            hash_mismatch.append(rel)
            continue
        verified += 1
        tree_hasher.update(f"{rel}\t{act_sz}\t{act_sha}\n".encode("utf-8"))

    tree_ok = True
    if not fast and not missing and not size_mismatch and not hash_mismatch:
        exp_tree = starter_manifest.get("tree_sha256")
        if exp_tree and tree_hasher.hexdigest() != exp_tree:
            tree_ok = False

    ok = (not missing and not size_mismatch and not hash_mismatch and tree_ok)
    return {
        "pack_id": starter_manifest.get("pack_id", "starter_pack"),
        "preset": "starter",
        "ok": ok,
        "mode": "fast-size" if fast else "full-sha256",
        "root": str(root),
        "expected_files": len(files),
        "verified_files": verified,
        "missing": missing[:20],
        "missing_count": len(missing),
        "size_mismatch": size_mismatch[:20],
        "hash_mismatch": hash_mismatch[:20],
        "tree_ok": tree_ok,
    }


def build_presets_summary(
    root: Path,
    manifest: dict[str, Any] | None,
    starter_manifest: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    shards_by_cat = {
        s["category_num"]: s
        for s in (manifest.get("shards") or [])
    } if manifest else {}
    out: list[dict[str, Any]] = []
    for name, spec in PRESET_SPECS.items():
        if spec["kind"] == "starter_pack":
            files = (starter_manifest or {}).get("files") or []
            present = sum(1 for ent in files if (root / ent["relative_path"]).is_file())
            out.append({
                "preset": name,
                "kind": spec["kind"],
                "description": spec["description"],
                "pack_id": (starter_manifest or {}).get("pack_id"),
                "tarball_filename": (starter_manifest or {}).get("tarball_filename"),
                "download_url": (starter_manifest or {}).get("download_url"),
                "categories": (starter_manifest or {}).get("categories_covered") or [],
                "file_count": int((starter_manifest or {}).get("file_count") or 0),
                "local_present": present,
                "size_bytes": int((starter_manifest or {}).get("tarball_bytes") or 0),
                "available": starter_manifest is not None,
            })
        else:
            cats = spec["categories"]
            matched = [shards_by_cat[c] for c in cats if c in shards_by_cat]
            total_bytes = sum(int(s.get("binary_media_bytes") or 0) for s in matched)
            total_files = sum(int(s.get("binary_media_count") or 0) for s in matched)
            present = sum(
                1
                for s in matched
                for ent in (s.get("files") or [])
                if (root / ent["relative_path"]).is_file()
            )
            out.append({
                "preset": name,
                "kind": spec["kind"],
                "description": spec["description"],
                "categories": cats,
                "file_count": total_files,
                "local_present": present,
                "size_bytes": total_bytes,
                "available": bool(matched),
            })
    return out


def cmd_starter_list(root: Path, starter_manifest: dict[str, Any], as_json: bool) -> int:
    files = starter_manifest.get("files") or []
    present = sum(1 for ent in files if (root / ent["relative_path"]).is_file())
    report = {
        "preset": "starter",
        "pack_id": starter_manifest.get("pack_id"),
        "version": starter_manifest.get("version"),
        "tarball_filename": starter_manifest.get("tarball_filename"),
        "download_url": starter_manifest.get("download_url"),
        "tarball_bytes": starter_manifest.get("tarball_bytes"),
        "tarball_sha256": starter_manifest.get("tarball_sha256"),
        "file_count": len(files),
        "local_present": present,
        "categories_covered": starter_manifest.get("categories_covered") or [],
        "role_counts": starter_manifest.get("role_counts") or {},
        "files": files,
    }
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    print(f"Starter Pack: {report['pack_id']} ({report['tarball_filename']})")
    print(f"Download URL: {report['download_url']}")
    print(
        f"Tarball Size: {fmt_bytes(int(report['tarball_bytes'] or 0))} | "
        f"Files: {present}/{len(files)} local | "
        f"Tarball SHA256: {str(report['tarball_sha256'] or '')[:16]}..."
    )
    print(f"Categories  : {','.join(report['categories_covered'])}")
    print("-" * 96)
    for ent in files:
        mark = "OK " if (root / ent["relative_path"]).is_file() else "MISS"
        print(f"  [{mark}] {ent.get('role', ''):<18} {fmt_bytes(int(ent['size_bytes'])):>9}  {ent['relative_path']}")
    return 0


def cmd_starter_verify(root: Path, starter_manifest: dict[str, Any], fast: bool, as_json: bool) -> int:
    report = verify_starter_pack_files(root, starter_manifest, fast=fast)
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if report["ok"] else "FAIL"
        print(
            f"[{status}] starter pack ({report['pack_id']}): verified "
            f"{report['verified_files']}/{report['expected_files']} files ({report['mode']})"
        )
        if not report["ok"]:
            print(
                f"  missing={report['missing_count']} size_err={len(report['size_mismatch'])} "
                f"sha_err={len(report['hash_mismatch'])} tree_ok={report['tree_ok']}"
            )
    return 0 if report["ok"] else 1


def cmd_starter_pull(
    root: Path,
    starter_manifest: dict[str, Any],
    base_url: str | None,
    as_json: bool,
) -> int:
    tarball_name = str(starter_manifest.get("tarball_filename") or "starter_pack_v1.2.0.tar.gz")
    if base_url:
        url = f"{base_url.rstrip('/')}/{tarball_name}"
    else:
        url = str(starter_manifest.get("download_url") or "")
    if not url:
        print("ERROR: download_url missing in starter_pack_manifest.json and no --base-url provided.", file=sys.stderr)
        return 1

    exp_tb_sha = str(starter_manifest.get("tarball_sha256") or "")
    exp_tb_bytes = starter_manifest.get("tarball_bytes")
    result: dict[str, Any] = {
        "preset": "starter",
        "pack_id": starter_manifest.get("pack_id"),
        "url": url,
        "root": str(root),
    }

    with tempfile.TemporaryDirectory(prefix="vault_starter_pull_") as tmpdir:
        dl_path = Path(tmpdir) / tarball_name
        try:
            dl_bytes = download_file(url, dl_path)
            result["downloaded_bytes"] = dl_bytes
            if exp_tb_bytes is not None and dl_bytes != int(exp_tb_bytes):
                result.update({
                    "ok": False,
                    "status": "fail_tarball_size",
                    "expected_bytes": int(exp_tb_bytes),
                    "actual_bytes": dl_bytes,
                })
            else:
                act_tb_sha = sha256_file(dl_path)
                result["tarball_sha256"] = act_tb_sha
                if exp_tb_sha and act_tb_sha != exp_tb_sha:
                    result.update({
                        "ok": False,
                        "status": "fail_tarball_sha256",
                        "expected_sha256": exp_tb_sha,
                        "actual_sha256": act_tb_sha,
                    })
                else:
                    extracted = safe_extract_tar_gz(dl_path, root)
                    ver = verify_starter_pack_files(root, starter_manifest, fast=False)
                    result.update({
                        "ok": bool(ver["ok"]),
                        "status": "ok" if ver["ok"] else "fail_verify",
                        "extracted_files": extracted,
                        "verified_files": ver["verified_files"],
                        "expected_files": ver["expected_files"],
                        "tree_ok": ver["tree_ok"],
                    })
                    if not ver["ok"]:
                        result["verification"] = ver
        except Exception as exc:
            result.update({"ok": False, "status": "fail_download", "error": str(exc)})

    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = result.get("status", "unknown")
        print(
            f"  [{status}] {result.get('pack_id')} -> "
            f"{result.get('verified_files', 0)}/{result.get('expected_files', 0)} file(s) "
            f"({fmt_bytes(int(result.get('downloaded_bytes') or 0))})"
        )
        print(f"Pull {'OK' if result.get('ok') else 'FAILED'}")
    return 0 if result.get("ok") else 1


def cmd_list(
    root: Path,
    manifest: dict[str, Any],
    shards: list[dict[str, Any]],
    as_json: bool,
    presets_summary: list[dict[str, Any]] | None = None,
) -> int:
    rows = []
    for s in shards:
        files = s.get("files") or []
        present = sum(1 for ent in files if (root / ent["relative_path"]).is_file())
        rows.append({
            "category_num": s["category_num"],
            "category_dir": s["category_dir"],
            "shard_filename": s.get("shard_filename"),
            "primary_assets": s["primary_asset_count"],
            "binary_media_count": s["binary_media_count"],
            "binary_media_bytes": s["binary_media_bytes"],
            "local_present": present,
            "tree_sha256_prefix": str(s.get("tree_sha256") or "")[:12],
        })
    if as_json:
        payload: dict[str, Any] = {
            "manifest_base_url": manifest.get("base_url"),
            "totals": manifest.get("totals"),
            "presets": presets_summary or [],
            "shards": rows,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    if presets_summary:
        print("Available Presets (--preset <name>):")
        print(f"{'Preset':<15} {'Files':>6} {'Local':>9} {'Size':>10}  {'Categories':<34}  Description")
        print("-" * 110)
        for pr in presets_summary:
            cats_s = ",".join(pr["categories"]) if pr["categories"] else "-"
            if len(cats_s) > 34:
                cats_s = cats_s[:31] + "..."
            loc_s = f"{pr['local_present']}/{pr['file_count']}"
            sz_s = fmt_bytes(int(pr["size_bytes"])) if pr["size_bytes"] else "n/a"
            print(f"{pr['preset']:<15} {pr['file_count']:>6} {loc_s:>9} {sz_s:>10}  {cats_s:<34}  {pr['description']}")
        print()

    print(f"Base URL: {manifest.get('base_url')}")
    print(f"{'Cat':<4} {'Shard':<20} {'Assets':>6} {'Media':>5} {'Local':>7} {'Size':>10}  {'TreeSHA':<12}  Directory")
    print("-" * 96)
    for r in rows:
        sf = r["shard_filename"] or "(git-only)"
        loc = f"{r['local_present']}/{r['binary_media_count']}" if r["binary_media_count"] else "git"
        print(
            f"{r['category_num']:<4} {sf:<20} {r['primary_assets']:>6} {r['binary_media_count']:>5} "
            f"{loc:>7} {fmt_bytes(r['binary_media_bytes']):>10}  {r['tree_sha256_prefix']:<12}  {r['category_dir']}"
        )
    tot = manifest.get("totals") or {}
    print("-" * 96)
    print(
        f"Total: {len(rows)} categories | {tot.get('binary_media_files', 0)} media files | "
        f"{fmt_bytes(int(tot.get('binary_media_bytes', 0)))}"
    )
    return 0


def cmd_verify(root: Path, shards: list[dict[str, Any]], fast: bool, as_json: bool) -> int:
    results = [verify_shard_files(root, s, fast=fast) for s in shards]
    all_ok = all(r["ok"] for r in results)
    total_exp = sum(r["expected_files"] for r in results)
    total_ok = sum(r["verified_files"] for r in results)
    report = {
        "ok": all_ok,
        "mode": "fast-size" if fast else "full-sha256",
        "root": str(root),
        "categories_checked": len(results),
        "expected_files": total_exp,
        "verified_files": total_ok,
        "failed_categories": [r for r in results if not r["ok"]],
    }
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if all_ok else "FAIL"
        print(f"[{status}] verified {total_ok}/{total_exp} binary media files across {len(results)} categories ({report['mode']})")
        for r in results:
            if not r["ok"]:
                print(
                    f"  FAIL {r['category_num']} ({r['category_dir']}): "
                    f"missing={r['missing_count']} size_err={len(r['size_mismatch'])} "
                    f"sha_err={len(r['hash_mismatch'])} tree_ok={r['tree_ok']}"
                )
    return 0 if all_ok else 1


def cmd_pull(root: Path, manifest: dict[str, Any], shards: list[dict[str, Any]], base_url: str | None, as_json: bool) -> int:
    effective_base = (base_url or manifest.get("base_url") or "").rstrip("/")
    if not effective_base:
        print("ERROR: --base-url required (none set in manifest).", file=sys.stderr)
        return 1

    pulled: list[dict[str, Any]] = []
    any_fail = False

    with tempfile.TemporaryDirectory(prefix="vault_shard_pull_") as tmpdir:
        tmp_root = Path(tmpdir)
        for s in shards:
            sf = s.get("shard_filename")
            if not sf or not s.get("has_binary_media"):
                pulled.append({"category_num": s["category_num"], "status": "skipped_git_only"})
                continue
            url = f"{effective_base}/{sf}"
            dl_path = tmp_root / sf
            try:
                dl_bytes = download_file(url, dl_path)
                exp_tb_sha = s.get("tarball_sha256")
                act_tb_sha = sha256_file(dl_path)
                if exp_tb_sha and act_tb_sha != exp_tb_sha:
                    any_fail = True
                    pulled.append({
                        "category_num": s["category_num"],
                        "status": "fail_tarball_sha256",
                        "url": url,
                        "expected": exp_tb_sha,
                        "actual": act_tb_sha,
                    })
                    continue
                extracted = safe_extract_tar_gz(dl_path, root)
                ver = verify_shard_files(root, s, fast=False)
                if not ver["ok"]:
                    any_fail = True
                pulled.append({
                    "category_num": s["category_num"],
                    "status": "ok" if ver["ok"] else "fail_verify",
                    "url": url,
                    "downloaded_bytes": dl_bytes,
                    "extracted_files": extracted,
                    "verified_files": ver["verified_files"],
                })
            except Exception as exc:
                any_fail = True
                pulled.append({"category_num": s["category_num"], "status": "fail_download", "url": url, "error": str(exc)})

    report = {"ok": not any_fail, "root": str(root), "base_url": effective_base, "results": pulled}
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for r in pulled:
            print(f"  [{r['status']}] cat {r['category_num']} -> {r.get('extracted_files', 0)} file(s)")
        print(f"Pull {'OK' if not any_fail else 'FAILED'}")
    return 0 if not any_fail else 1


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="List, verify, and download AI Video Vault binary media shards & presets.")
    ap.add_argument("--root", default=None, help="Vault root (default: $AI_VIDEO_VAULT_ROOT or repo root).")
    ap.add_argument("--manifest", default=None, help="Path to media_shards_manifest.json.")
    ap.add_argument("--starter-manifest", default=None, help="Path to starter_pack_manifest.json.")
    ap.add_argument(
        "--preset",
        choices=sorted(PRESET_SPECS.keys()),
        default=None,
        help="Named download/verify preset: starter (~86 MB onboarding pack), drama9x16, xhs34, explainer16x9, overlays.",
    )
    ap.add_argument("--category", action="append", default=[], help="Category numbers (e.g. 01,27 or all).")
    ap.add_argument("--base-url", default=None, help="Override base URL for --pull (HTTPS or file://).")
    ap.add_argument("--fast", action="store_true", help="With --verify, check existence & file size only.")
    ap.add_argument("--json", action="store_true", help="Output structured JSON.")
    act = ap.add_mutually_exclusive_group(required=True)
    act.add_argument("--list", action="store_true", help="List available presets, shards, and sizes.")
    act.add_argument("--verify", action="store_true", help="Verify local media files against manifest SHA-256.")
    act.add_argument("--pull", action="store_true", help="Download, verify SHA-256, and extract selected preset or shards.")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    root = resolve_root(args.root)
    starter_path, starter_manifest = load_starter_manifest(root, args.starter_manifest)

    if args.preset == "starter":
        if args.category:
            print("ERROR: --preset starter cannot be combined with --category.", file=sys.stderr)
            return 1
        if starter_manifest is None:
            print(f"ERROR: starter pack manifest not found: {starter_path}", file=sys.stderr)
            return 1
        if args.list:
            return cmd_starter_list(root, starter_manifest, args.json)
        if args.verify:
            return cmd_starter_verify(root, starter_manifest, args.fast, args.json)
        if args.pull:
            return cmd_starter_pull(root, starter_manifest, args.base_url, args.json)
        return 0

    manifest_path = Path(args.manifest).resolve() if args.manifest else (root / "media_shards_manifest.json")
    if not manifest_path.is_file():
        print(f"ERROR: manifest not found: {manifest_path}", file=sys.stderr)
        return 1
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    effective_categories = list(args.category)
    if args.preset:
        spec = PRESET_SPECS[args.preset]
        effective_categories.extend(spec["categories"])

    shards = select_shards(manifest, effective_categories)
    if not shards:
        print("ERROR: no matching shards selected.", file=sys.stderr)
        return 1

    if args.list:
        presets_summary = build_presets_summary(root, manifest, starter_manifest)
        return cmd_list(root, manifest, shards, args.json, presets_summary=presets_summary)
    if args.verify:
        return cmd_verify(root, shards, args.fast, args.json)
    if args.pull:
        if not effective_categories:
            print("ERROR: --pull requires --preset <name> or --category <nums|all>.", file=sys.stderr)
            return 1
        return cmd_pull(root, manifest, shards, args.base_url, args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
