#!/usr/bin/env python3
"""Environment & integrity doctor for AI Video Asset Vault.

Dynamic root resolution (zero hardcoded user paths):
  1. --root CLI argument
  2. AI_VIDEO_VAULT_ROOT environment variable
  3. Parent directory of scripts/

Exit code:
  - Default: 0 if 0 FAIL checks, else 1.
  - --strict: 0 if 0 FAIL and 0 WARN checks, else 1.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

CAT_RE = re.compile(r"^(\d{2})_")
SKIP_DIRS = {"__pycache__", ".git", ".DS_Store", "node_modules", ".venv"}

CJK_FONT_CANDIDATES = {
    "Darwin": [
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
    ],
    "Linux": [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
    ],
    "Windows": [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/Deng.ttf",
    ],
}


def resolve_root(root_arg: str | None) -> Path:
    if root_arg:
        return Path(root_arg).resolve()
    env_root = os.environ.get("AI_VIDEO_VAULT_ROOT")
    if env_root:
        return Path(env_root).resolve()
    return Path(__file__).resolve().parent.parent


def find_binary(name: str, extra_dirs: tuple[str, ...] = ("/opt/homebrew/bin", "/usr/local/bin")) -> str | None:
    found = shutil.which(name)
    if found:
        return found
    for d in extra_dirs:
        cand = Path(d) / name
        if cand.is_file() and os.access(cand, os.X_OK):
            return str(cand)
    return None


def run_cmd_text(cmd: list[str], timeout: int = 10) -> tuple[int, str]:
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return res.returncode, (res.stdout or "") + ("\n" + res.stderr if res.stderr else "")
    except Exception as exc:
        return -1, str(exc)


def make_check(name: str, status: str, detail: str, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    item: dict[str, Any] = {"name": name, "status": status, "detail": detail}
    if extra:
        item["extra"] = extra
    return item


def check_python() -> dict[str, Any]:
    v = sys.version_info
    ver_str = f"{v.major}.{v.minor}.{v.micro}"
    ok = (v.major, v.minor) >= (3, 10)
    return make_check(
        "python_version",
        "PASS" if ok else "FAIL",
        f"Python {ver_str} ({sys.executable})" + ("" if ok else " — requires >= 3.10"),
        {"version": ver_str, "executable": sys.executable},
    )


def check_python_packages() -> list[dict[str, Any]]:
    specs = [
        ("numpy", "numpy", True),
        ("scipy", "scipy", False),
        ("PIL", "PIL", True),
        ("torch", "torch", False),
    ]
    out: list[dict[str, Any]] = []
    for label, mod_name, required in specs:
        try:
            mod = importlib.import_module(mod_name)
            ver = getattr(mod, "__version__", "installed")
            out.append(make_check(f"pkg_{label.lower()}", "PASS", f"{label} {ver}", {"version": str(ver)}))
        except Exception as exc:
            status = "FAIL" if required else "WARN"
            out.append(make_check(f"pkg_{label.lower()}", status, f"{label} unavailable ({exc})"))
    return out


def check_ffmpeg_and_caps() -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    ffmpeg = find_binary("ffmpeg")
    ffprobe = find_binary("ffprobe")

    if ffmpeg:
        rc, txt = run_cmd_text([ffmpeg, "-version"])
        first_line = txt.strip().splitlines()[0] if txt.strip() else "unknown"
        checks.append(make_check("ffmpeg", "PASS" if rc == 0 else "FAIL", f"{ffmpeg} ({first_line})", {"path": ffmpeg}))
    else:
        checks.append(make_check("ffmpeg", "FAIL", "ffmpeg not found on PATH or /opt/homebrew/bin"))

    if ffprobe:
        rc, txt = run_cmd_text([ffprobe, "-version"])
        first_line = txt.strip().splitlines()[0] if txt.strip() else "unknown"
        checks.append(make_check("ffprobe", "PASS" if rc == 0 else "FAIL", f"{ffprobe} ({first_line})", {"path": ffprobe}))
    else:
        checks.append(make_check("ffprobe", "FAIL", "ffprobe not found on PATH or /opt/homebrew/bin"))

    if not ffmpeg:
        checks.append(make_check("ffmpeg_capabilities", "FAIL", "Skipped because ffmpeg is missing"))
        return checks

    _, flt_out = run_cmd_text([ffmpeg, "-hide_banner", "-filters"])
    _, dec_out = run_cmd_text([ffmpeg, "-hide_banner", "-decoders"])

    def has_token(text: str, tok: str) -> bool:
        return bool(re.search(rf"(?:^|\s){re.escape(tok)}(?:\s|$)", text, re.MULTILINE))

    caps = {
        "lut3d": has_token(flt_out, "lut3d"),
        "afir": has_token(flt_out, "afir"),
        "loudnorm": has_token(flt_out, "loudnorm"),
        "blend": has_token(flt_out, "blend"),
        "libvpx-vp9": has_token(dec_out, "libvpx-vp9"),
        "ass_filter": has_token(flt_out, "ass"),
    }
    missing_req = [k for k in ("lut3d", "afir", "loudnorm", "blend", "libvpx-vp9") if not caps[k]]
    if missing_req:
        checks.append(make_check(
            "ffmpeg_core_caps", "FAIL",
            f"Missing required FFmpeg capabilities: {', '.join(missing_req)}", caps,
        ))
    else:
        checks.append(make_check(
            "ffmpeg_core_caps", "PASS",
            "All required FFmpeg capabilities present (lut3d, afir, loudnorm, blend, libvpx-vp9)", caps,
        ))

    if caps["ass_filter"]:
        checks.append(make_check("ffmpeg_ass_subtitle", "PASS", "libass filter 'ass' available natively in FFmpeg", caps))
    else:
        checks.append(make_check(
            "ffmpeg_ass_subtitle", "WARN",
            "FFmpeg built without libass 'ass' filter — renderer auto-falls back to Pillow anti-aliased RGBA PNG subtitle overlay",
            {"ass_filter": False, "pillow_fallback": True},
        ))
    return checks


def check_cjk_fonts() -> dict[str, Any]:
    sys_name = platform.system()
    candidates = list(CJK_FONT_CANDIDATES.get(sys_name, []))
    # Also allow cross-checked lists as secondary fallback
    for other, paths in CJK_FONT_CANDIDATES.items():
        if other != sys_name:
            candidates.extend(paths)
    found = [p for p in candidates if Path(p).is_file()]
    if found:
        return make_check(
            "cjk_fonts", "PASS",
            f"Found {len(found)} CJK font(s) (primary: {found[0]})",
            {"platform": sys_name, "fonts": found},
        )
    return make_check(
        "cjk_fonts", "WARN",
        f"No standard CJK font detected on {sys_name}; install Noto Sans CJK for subtitle rendering",
        {"platform": sys_name, "fonts": []},
    )


def check_tool_binary(name: str, version_flag: str = "--version") -> dict[str, Any]:
    path = find_binary(name)
    if not path:
        return make_check(name, "WARN", f"{name} not found on PATH")
    rc, txt = run_cmd_text([path, version_flag])
    first_line = txt.strip().splitlines()[0] if txt.strip() else "unknown"
    return make_check(name, "PASS" if rc == 0 else "WARN", f"{path} ({first_line})", {"path": path})


def check_vault_structure(root: Path, strict: bool) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    cat_dirs = sorted(
        [d for d in root.iterdir() if d.is_dir() and CAT_RE.match(d.name)],
        key=lambda p: int(p.name[:2]),
    ) if root.is_dir() else []
    nums = [int(d.name[:2]) for d in cat_dirs]
    expected = list(range(1, 51))
    if nums == expected:
        checks.append(make_check(
            "categories_50_contiguous", "PASS",
            "50 contiguous categories (01_..50_, 0 gaps)",
            {"count": len(cat_dirs)},
        ))
    else:
        missing = sorted(set(expected) - set(nums))
        checks.append(make_check(
            "categories_50_contiguous", "FAIL",
            f"Found {len(cat_dirs)} numbered categories; missing: {missing[:15]}",
            {"count": len(cat_dirs), "missing": missing},
        ))

    total_assets = 0
    total_metas = 0
    missing_sidecars: list[str] = []
    orphan_sidecars: list[str] = []

    for cat_dir in cat_dirs:
        assets: set[Path] = set()
        metas: set[Path] = set()
        for dp, dnames, fnames in os.walk(cat_dir):
            dnames[:] = sorted(d for d in dnames if d not in SKIP_DIRS and not d.startswith("."))
            for fn in sorted(fnames):
                if fn.startswith("."):
                    continue
                p = Path(dp) / fn
                if fn.endswith(".meta.json"):
                    metas.add(p)
                else:
                    assets.add(p)
        total_assets += len(assets)
        total_metas += len(metas)
        for a in assets:
            if Path(f"{a}.meta.json") not in metas:
                missing_sidecars.append(a.relative_to(root).as_posix())
        for m in metas:
            target = m.parent / m.name[: -len(".meta.json")]
            if target not in assets:
                orphan_sidecars.append(m.relative_to(root).as_posix())

    parity_ok = (len(missing_sidecars) == 0 and len(orphan_sidecars) == 0 and total_metas > 0)
    checks.append(make_check(
        "sidecar_parity_1to1",
        "PASS" if parity_ok else "FAIL",
        f"assets={total_assets}, sidecars={total_metas}, missing={len(missing_sidecars)}, orphans={len(orphan_sidecars)}",
        {
            "assets": total_assets,
            "sidecars": total_metas,
            "missing_count": len(missing_sidecars),
            "orphan_count": len(orphan_sidecars),
            "missing_sample": missing_sidecars[:5],
            "orphan_sample": orphan_sidecars[:5],
        },
    ))

    cat_idx = root / "ai_catalog_index.jsonl"
    if cat_idx.is_file() and cat_idx.stat().st_size > 0:
        with cat_idx.open("r", encoding="utf-8") as fh:
            lines = sum(1 for ln in fh if ln.strip())
        if lines == total_metas:
            checks.append(make_check(
                "ai_catalog_index", "PASS",
                f"ai_catalog_index.jsonl ({lines} records, matches {total_metas} sidecars)",
                {"records": lines, "bytes": cat_idx.stat().st_size},
            ))
        else:
            checks.append(make_check(
                "ai_catalog_index", "WARN" if not strict else "FAIL",
                f"ai_catalog_index.jsonl has {lines} records vs {total_metas} sidecars on disk — rebuild index",
                {"records": lines, "sidecars": total_metas},
            ))
    else:
        checks.append(make_check("ai_catalog_index", "FAIL", "ai_catalog_index.jsonl missing or empty"))

    sem_idx = root / "ai_semantic_index.npz"
    if sem_idx.is_file() and sem_idx.stat().st_size > 0:
        checks.append(make_check(
            "ai_semantic_index", "PASS",
            f"ai_semantic_index.npz present ({sem_idx.stat().st_size:,} bytes)",
            {"bytes": sem_idx.stat().st_size},
        ))
    else:
        checks.append(make_check(
            "ai_semantic_index", "WARN",
            "ai_semantic_index.npz not built yet (optional dense/hybrid semantic index)",
        ))

    chroma_dir = root / ".chroma"
    neural_venv_py = root / ".venv" / "bin" / "python"
    sqlite_file = chroma_dir / "chroma.sqlite3"
    chroma_files = (
        [p for p in chroma_dir.rglob("*") if p.is_file() and p.stat().st_size > 0]
        if chroma_dir.is_dir()
        else []
    )
    chroma_bytes = sum(p.stat().st_size for p in chroma_files)
    venv_ok = neural_venv_py.is_file()
    index_ok = (sqlite_file.is_file() and sqlite_file.stat().st_size > 0) or (len(chroma_files) > 0 and chroma_bytes > 0)
    dual_venv_note = "dual-venv: .venv (ChromaDB/MiniLM) isolated from ComfyUI .venv (core/MPS)"
    if venv_ok and index_ok:
        sqlite_bytes = sqlite_file.stat().st_size if sqlite_file.is_file() else 0
        checks.append(make_check(
            "chroma_neural_index",
            "PASS",
            f".venv + .chroma/ ready ({len(chroma_files)} files, {chroma_bytes:,} bytes, sqlite={sqlite_bytes:,} bytes; {dual_venv_note})",
            {
                "venv_python": str(neural_venv_py),
                "chroma_dir": str(chroma_dir),
                "file_count": len(chroma_files),
                "total_bytes": chroma_bytes,
                "sqlite_bytes": sqlite_bytes,
                "dual_venv_separation": dual_venv_note,
            },
        ))
    else:
        missing_bits = []
        if not venv_ok:
            missing_bits.append(".venv/bin/python missing")
        if not index_ok:
            missing_bits.append(".chroma/ index missing or empty (run .venv/bin/python -B scripts/build_chroma_index.py)")
        checks.append(make_check(
            "chroma_neural_index",
            "WARN",
            f"Optional ChromaDB neural index unavailable: {'; '.join(missing_bits)} ({dual_venv_note})",
            {
                "venv_present": venv_ok,
                "chroma_present": index_ok,
                "dual_venv_separation": dual_venv_note,
            },
        ))

    mcp_file = root / "mcp_server" / "ai_video_vault_mcp.py"
    if mcp_file.is_file():
        checks.append(make_check("mcp_server", "PASS", f"mcp_server/ai_video_vault_mcp.py present ({mcp_file.stat().st_size:,} bytes)"))
    else:
        checks.append(make_check("mcp_server", "WARN", "mcp_server/ai_video_vault_mcp.py not present yet"))

    skill_files = sorted(root.glob("skills/*/SKILL.md"))
    if skill_files:
        rel_skills = [p.relative_to(root).as_posix() for p in skill_files]
        checks.append(make_check("skills", "PASS", f"Found {len(skill_files)} skill(s): {', '.join(rel_skills)}", {"skills": rel_skills}))
    else:
        checks.append(make_check("skills", "WARN", "No skills/*/SKILL.md found yet"))

    lic = root / "LICENSE"
    if lic.is_file() and lic.stat().st_size > 0:
        checks.append(make_check("license", "PASS", f"LICENSE present ({lic.stat().st_size:,} bytes)"))
    else:
        checks.append(make_check("license", "FAIL", "LICENSE missing or empty"))

    return checks


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Health & environment doctor for AI Video Asset Vault.")
    ap.add_argument("--root", default=None, help="Vault root (default: $AI_VIDEO_VAULT_ROOT or repo root).")
    ap.add_argument("--json", action="store_true", help="Output structured JSON report.")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero on any WARN in addition to FAIL.")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    root = resolve_root(args.root)
    checks: list[dict[str, Any]] = []
    checks.append(check_python())
    checks.extend(check_python_packages())
    checks.extend(check_ffmpeg_and_caps())
    checks.append(check_cjk_fonts())
    checks.append(check_tool_binary("node", "--version"))
    checks.append(check_tool_binary("git", "--version"))
    checks.extend(check_vault_structure(root, args.strict))

    pass_cnt = sum(1 for c in checks if c["status"] == "PASS")
    warn_cnt = sum(1 for c in checks if c["status"] == "WARN")
    fail_cnt = sum(1 for c in checks if c["status"] == "FAIL")
    ok = (fail_cnt == 0) and (not args.strict or warn_cnt == 0)

    report = {
        "ok": ok,
        "strict": args.strict,
        "root": str(root),
        "platform": platform.platform(),
        "summary": {"pass": pass_cnt, "warn": warn_cnt, "fail": fail_cnt, "total": len(checks)},
        "checks": checks,
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"AI Video Vault Doctor — root: {root}")
        for c in checks:
            print(f"  [{c['status']:4s}] {c['name']:26s} {c['detail']}")
        print(f"Summary: PASS={pass_cnt} WARN={warn_cnt} FAIL={fail_cnt} -> {'OK' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
