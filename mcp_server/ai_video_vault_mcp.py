#!/usr/bin/env python3
"""Zero-dependency pure-stdlib MCP (JSON-RPC 2.0) stdio server for AI Video Vault.

Supports both standard newline-delimited JSON-RPC lines and LSP-style
Content-Length framed JSON-RPC headers over stdin/stdout. All diagnostic logs
are written strictly to stderr so stdout carries pure JSON-RPC frames only.
"""

from __future__ import annotations

import contextlib
import importlib.util
import inspect
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

SERVER_NAME = "ai-video-vault-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2024-11-05"

REPO_ROOT = Path(
    os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parent.parent
).resolve()

CAT26_DIR = REPO_ROOT / "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"
CAT50_DIR = (
    REPO_ROOT
    / "50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库"
)
DEFAULT_QC_PROFILE = CAT50_DIR / "pub_profile_01_douyin_9x16_1080p30.json"
CAT_DIR_RE = re.compile(r"^\d{2}_")

RESOURCES: dict[str, dict[str, str]] = {
    "vault://manual/agents": {
        "file": "AGENTS.md",
        "name": "AGENTS.md",
        "description": "AI Video Vault 50-category operating manual and verified CLI workflows.",
        "mimeType": "text/markdown",
    },
    "vault://manual/spec": {
        "file": "AI_EDITOR_INTEGRATION_SPEC.md",
        "name": "AI_EDITOR_INTEGRATION_SPEC.md",
        "description": "AI video editing integration specification and 24 compositing modes.",
        "mimeType": "text/markdown",
    },
    "vault://index/router": {
        "file": "ai_tag_router.json",
        "name": "ai_tag_router.json",
        "description": "50-category tag router, category aliases, and folder asset counts.",
        "mimeType": "application/json",
    },
}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "vault_doctor",
        "description": (
            "Run runtime and repository health diagnostics (Python, FFmpeg/ffprobe, "
            "filters, 50-category index integrity). Delegates to scripts/vault_doctor.py "
            "--json when present, else runs built-in diagnostics."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "strict": {
                    "type": "boolean",
                    "default": False,
                    "description": "Pass --strict to scripts/vault_doctor.py when available.",
                }
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "search_assets",
        "description": (
            "Fast (<50ms) multi-dimensional retrieval over ai_catalog_index.jsonl via "
            "26_/ai_asset_retriever.py. Defaults to no_people=true and no_vocals=true."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Free-text ZH/EN semantic query."},
                "category": {"type": "string", "description": "Category number(s) CSV, e.g. '08' or '27,38'."},
                "role": {"type": "string", "description": "Narrative role filter (CSV)."},
                "aspect": {"type": "string", "description": "Aspect ratio: '9:16', '16:9', '1:1', '3:4'."},
                "mood": {
                    "oneOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}],
                    "description": "Mood tag(s), string CSV or list.",
                },
                "scene": {
                    "oneOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}],
                    "description": "Scene tag(s), string CSV or list.",
                },
                "genre": {
                    "oneOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}],
                    "description": "Genre fit tag(s), string CSV or list.",
                },
                "compositing_mode": {"type": "string", "description": "Compositing mode filter (CSV)."},
                "min_dur": {"type": "number", "description": "Minimum duration in seconds."},
                "max_dur": {"type": "number", "description": "Maximum duration in seconds."},
                "bpm": {
                    "oneOf": [{"type": "string"}, {"type": "number"}],
                    "description": "Target BPM (e.g. 120) or range ('110-130').",
                },
                "bpm_tolerance": {"type": "number", "default": 12.0, "description": "BPM tolerance."},
                "has_alpha": {"type": "boolean", "description": "Require or exclude alpha channel."},
                "no_people": {"type": "boolean", "default": True, "description": "Exclude assets with people."},
                "no_vocals": {"type": "boolean", "default": True, "description": "Exclude assets with vocals."},
                "exclude_tags": {
                    "oneOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}],
                    "description": "Tags to hard-exclude (when supported by retriever).",
                },
                "luma_min": {"type": "number", "description": "Minimum mean luma (0-255)."},
                "luma_max": {"type": "number", "description": "Maximum mean luma (0-255)."},
                "match_luma": {"type": "number", "description": "Target mean luma (0-255)."},
                "color_temp": {
                    "type": "string",
                    "enum": ["warm", "cool", "neutral"],
                    "description": "Color temperature preference.",
                },
                "semantic": {"type": "boolean", "default": True, "description": "Enable semantic/synonym search."},
                "top_k": {"type": "integer", "default": 10, "minimum": 1, "maximum": 100},
                "with_meta": {"type": "boolean", "default": False, "description": "Hydrate full .meta.json sidecar."},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "vault_neural_search",
        "description": (
            "Cross-lingual neural vector search (ChromaDB + multilingual MiniLM) over all "
            "5,372 assets. Automatically uses the warm preview_hub daemon (127.0.0.1:18920 "
            "/api/neural_search, <100ms warm) with automatic .venv/scripts/chroma_search.py "
            "fallback. Defaults to excluding people and vocals (include_people=false, "
            "include_vocals=false)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Free-text ZH/EN semantic query."},
                "limit": {"type": "integer", "default": 10, "minimum": 1, "maximum": 100},
                "category": {
                    "type": "string",
                    "description": "Optional category number/prefix CSV, e.g. '08' or '02,41'.",
                },
                "aspect": {
                    "type": "string",
                    "description": "Optional aspect ratio filter: '9:16', '16:9', '3:4', '1:1'.",
                },
                "asset_type": {
                    "type": "string",
                    "description": "Optional asset_type filter (CSV).",
                },
                "include_people": {
                    "type": "boolean",
                    "default": False,
                    "description": "Include assets with contains_people=true (default false).",
                },
                "include_vocals": {
                    "type": "boolean",
                    "default": False,
                    "description": "Include assets with contains_vocals=true (default false).",
                },
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_asset_sidecar",
        "description": (
            "Fetch full sibling <asset>.meta.json sidecar by asset_id or relative_path. "
            "Strictly confined inside REPO_ROOT."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "asset_id": {"type": "string", "description": "Exact catalog asset_id."},
                "relative_path": {
                    "type": "string",
                    "description": "Repo-relative asset path (or .meta.json path).",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "validate_timeline",
        "description": (
            "Validate a .edit.json timeline file or inline timeline dict: checks all on-disk "
            "asset paths, audits sidecar contains_people/contains_vocals flags, and runs "
            "render_timeline(..., dry_run=True)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "timeline_path": {"type": "string", "description": "Path to .edit.json (repo-relative or absolute)."},
                "timeline": {"type": "object", "description": "Inline timeline_edit_schema v1.0 object."},
                "allow_people": {"type": "boolean", "default": False, "description": "Allow contains_people assets."},
                "allow_vocals": {"type": "boolean", "default": False, "description": "Allow contains_vocals assets."},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "render_timeline",
        "description": (
            "Render a .edit.json timeline file or inline timeline dict to a broadcast-grade "
            "BT.709 TV yuv420p H.264 + 48kHz stereo AAC MP4 via 26_/ai_timeline_renderer.py."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "timeline_path": {"type": "string", "description": "Path to .edit.json (repo-relative or absolute)."},
                "timeline": {"type": "object", "description": "Inline timeline_edit_schema v1.0 object."},
                "out_path": {
                    "type": "string",
                    "description": "Destination MP4 path (defaults to /tmp/ai_vault_render_<ts>.mp4).",
                },
                "emit_receipt": {
                    "type": "boolean",
                    "default": True,
                    "description": "Emit <out_path>.receipt.json provenance receipt when supported.",
                },
                "inspect_frames": {
                    "type": "boolean",
                    "default": False,
                    "description": "Run visual frame inspection after render when supported.",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "compile_voice_timeline",
        "description": (
            "Compile voiceover audio + script into an executable 26_ .edit.json and synced "
            ".ass subtitle file via 26_/voice_to_timeline_compiler.py (when installed)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "voice_path": {"type": "string", "description": "Path to voiceover audio (.wav/.mp3/.m4a)."},
                "script_text": {"type": "string", "description": "Inline script text (written to temp file)."},
                "script_path": {"type": "string", "description": "Path to script (.txt/.md/.json)."},
                "out_edit_json": {"type": "string", "description": "Output .edit.json path (default under /tmp/)."},
                "out_ass": {"type": "string", "description": "Output .ass subtitle path (default under /tmp/)."},
                "aspect": {"type": "string", "default": "9:16", "description": "Canvas aspect ('9:16' or '16:9')."},
                "genre": {"type": "string", "description": "Genre/style hint (e.g. 'suspense', 'period', 'explainer')."},
                "whisper_json": {"type": "string", "description": "Optional Whisper word/segment JSON path."},
                "transcript_srt": {"type": "string", "description": "Optional .srt transcript path."},
                "prosody_profile": {"type": "string", "description": "Optional 48_/vo_prosody_*.json path."},
                "room_ir": {"type": "string", "description": "Optional 36_ convolution room IR path."},
                "subtitle_style": {"type": "string", "description": "Optional 12_/preset_*.ass style template."},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "export_nle_project",
        "description": (
            "Export a .edit.json timeline to Jianying/CapCut draft, FCPXML 1.10, and/or "
            "OpenTimelineIO (.otio) via 26_/ai_nle_project_exporter.py (when installed)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "timeline_path": {"type": "string", "description": "Path to .edit.json (repo-relative or absolute)."},
                "fmt": {
                    "type": "string",
                    "enum": ["jianying", "fcpxml", "otio", "all"],
                    "default": "all",
                    "description": "Target NLE export format.",
                },
                "out_dir": {
                    "type": "string",
                    "description": "Output directory (default under /tmp/ai_nle_export_<ts>).",
                },
            },
            "required": ["timeline_path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "run_prepublish_qc",
        "description": (
            "Audit a rendered MP4/MOV against a 50_/pub_profile_*.json delivery profile "
            "using 50_/ai_prepublish_qc_gate.py."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "video_path": {"type": "string", "description": "Path to rendered MP4/MOV file."},
                "profile_path": {
                    "type": "string",
                    "description": (
                        "Path to pub_profile_*.json (repo-relative, basename in 50_/, or absolute). "
                        "Defaults to pub_profile_01_douyin_9x16_1080p30.json."
                    ),
                },
                "deep": {"type": "boolean", "default": False, "description": "Enable first-3s black/silence head scan."},
                "visual_inspect": {
                    "type": "boolean",
                    "default": False,
                    "description": "Enable visual frame & safe-zone inspection when supported.",
                },
                "timeline_path": {"type": "string", "description": "Optional .edit.json for occlusion checks."},
                "contact_sheet_out": {"type": "string", "description": "Optional 3x3 contact sheet PNG output path."},
            },
            "required": ["video_path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "run_director_autopilot",
        "description": (
            "Run the turnkey offline AI Director Autopilot (26_/ai_director_autopilot.py) using strictly "
            "verified vault assets (zero generative API calls, zero code-drawn characters) to produce a "
            "5-artifact platform bundle (timeline.edit.json + subtitles.ass, R128-mastered final_master.mp4 "
            "+ receipt, qc_report.json + visual_contact_sheet.png, nle_handoff/, platform_cover.png) "
            "plus bundle_manifest.json."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "Creative prompt or scene brief (ZH/EN) for asset orchestration.",
                },
                "script_path": {
                    "type": "string",
                    "description": "Optional script file path (.txt, 43_ .md, or .json).",
                },
                "recipe_path": {
                    "type": "string",
                    "description": "Optional existing .edit.json recipe path to adapt and master.",
                },
                "voice_path": {
                    "type": "string",
                    "description": "Optional voiceover audio path (.wav/.mp3/.m4a) compiled via voice_to_timeline_compiler.",
                },
                "platform": {
                    "type": "string",
                    "enum": ["douyin_9x16", "xiaohongshu_3x4", "wechat_16x9", "bilibili_16x9"],
                    "default": "douyin_9x16",
                    "description": "Target platform delivery profile.",
                },
                "room_pack": {
                    "type": "string",
                    "description": "Optional 4-angle continuity room_pack id (e.g. 'room_01', 'eraroom_02').",
                },
                "genre": {
                    "type": "string",
                    "enum": ["suspense", "period", "lifestyle", "tech_explainer"],
                    "description": "Optional genre override (auto-inferred from prompt/room_pack/platform if omitted).",
                },
                "title": {
                    "type": "string",
                    "description": "Chinese cover title and opener caption.",
                },
                "subtitle": {
                    "type": "string",
                    "description": "Optional cover subtitle or tagline.",
                },
                "out_dir": {
                    "type": "string",
                    "description": "Output bundle directory (defaults to /tmp/ai_autopilot_<ts>).",
                },
                "dry_run": {
                    "type": "boolean",
                    "default": False,
                    "description": "Compile and validate timeline + FFmpeg graph without encoding media.",
                },
            },
            "additionalProperties": False,
        },
    },
]


def _log(msg: str) -> None:
    sys.stderr.write(f"[{SERVER_NAME}] {msg}\n")
    sys.stderr.flush()


def _find_bin(name: str) -> str | None:
    brew = Path("/opt/homebrew/bin") / name
    if brew.exists():
        return str(brew)
    return shutil.which(name)


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _resolve_confined(path_str: str) -> Path:
    raw = str(path_str or "").strip()
    if not raw:
        raise ValueError("Path must be non-empty.")
    p = Path(raw)
    cand = p.resolve() if p.is_absolute() else (REPO_ROOT / raw).resolve()
    if not _is_within(cand, REPO_ROOT):
        raise ValueError(f"Path escapes REPO_ROOT and is forbidden: {path_str}")
    return cand


def _resolve_any_path(path_str: str) -> Path:
    raw = str(path_str or "").strip()
    if not raw:
        raise ValueError("Path must be non-empty.")
    p = Path(raw).expanduser()
    if p.is_absolute():
        return p.resolve()
    cand = (REPO_ROOT / p).resolve()
    if cand.exists():
        return cand
    return p.resolve()


_MODULE_CACHE: dict[str, Any] = {}
_HELP_CACHE: dict[str, str] = {}
_RETRIEVER_CACHE: dict[str, Any] = {"mtime": None, "instance": None, "id_map": {}}


def _load_py_module(name: str, path: Path) -> Any:
    key = f"{name}:{path}"
    mtime = path.stat().st_mtime
    cached = _MODULE_CACHE.get(key)
    if cached and cached[0] == mtime:
        return cached[1]
    if str(path.parent) not in sys.path:
        sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, str(path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module from {path}")
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    _MODULE_CACHE[key] = (mtime, mod)
    return mod


def _get_retriever() -> tuple[Any, dict[str, dict[str, Any]]]:
    idx_path = REPO_ROOT / "ai_catalog_index.jsonl"
    ret_path = CAT26_DIR / "ai_asset_retriever.py"
    mtime = (idx_path.stat().st_mtime if idx_path.exists() else 0.0, ret_path.stat().st_mtime)
    if _RETRIEVER_CACHE["instance"] is not None and _RETRIEVER_CACHE["mtime"] == mtime:
        return _RETRIEVER_CACHE["instance"], _RETRIEVER_CACHE["id_map"]
    mod = _load_py_module("ai_asset_retriever_mcp", ret_path)
    init_sig = inspect.signature(mod.AssetRetriever.__init__)
    kwargs: dict[str, Any] = {"index_path": idx_path, "repo_root": REPO_ROOT}
    sem_path = REPO_ROOT / "ai_semantic_index.npz"
    if "semantic_index_path" in init_sig.parameters and sem_path.is_file():
        kwargs["semantic_index_path"] = sem_path
    with contextlib.redirect_stdout(io.StringIO()):
        inst = mod.AssetRetriever(**kwargs)
    id_map: dict[str, dict[str, Any]] = {}
    for rec in getattr(inst, "_records", []):
        aid = rec.get("asset_id")
        if aid:
            id_map[str(aid)] = rec
    _RETRIEVER_CACHE.update({"mtime": mtime, "instance": inst, "id_map": id_map})
    return inst, id_map


def _probe_help(script_path: Path) -> str:
    key = f"{script_path}:{script_path.stat().st_mtime}"
    if key in _HELP_CACHE:
        return _HELP_CACHE[key]
    cp = subprocess.run(
        [sys.executable, "-B", str(script_path), "--help"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        errors="replace",
        timeout=15,
    )
    text = (cp.stdout or "") + "\n" + (cp.stderr or "")
    _HELP_CACHE[key] = text
    return text


def _load_timeline_input(args: dict[str, Any]) -> tuple[dict[str, Any], str | None]:
    tl = args.get("timeline")
    tl_path_raw = args.get("timeline_path")
    if tl is not None:
        if not isinstance(tl, dict):
            raise ValueError("'timeline' must be a JSON object.")
        return tl, None
    if tl_path_raw:
        p = _resolve_any_path(str(tl_path_raw))
        if not p.is_file():
            raise FileNotFoundError(f"Timeline file not found: {p}")
        with p.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            raise ValueError(f"Timeline JSON root must be an object: {p}")
        return data, str(p)
    raise ValueError("Provide either 'timeline_path' or inline 'timeline'.")


def _collect_timeline_assets(timeline: dict[str, Any]) -> list[tuple[str, str, bool]]:
    """Return list of (role, raw_path, is_voiceover_track)."""
    items: list[tuple[str, str, bool]] = []
    gl = timeline.get("global_lut")
    if isinstance(gl, dict) and gl.get("path"):
        items.append(("global_lut", str(gl["path"]), False))
    for i, shot in enumerate(timeline.get("shots") or []):
        if not isinstance(shot, dict):
            continue
        if shot.get("path"):
            items.append((f"shot[{i}]", str(shot["path"]), False))
        if isinstance(shot.get("lut"), dict) and shot["lut"].get("path"):
            items.append((f"shot[{i}].lut", str(shot["lut"]["path"]), False))
        for tr_key in ("transition_out", "transition_in"):
            tr = shot.get(tr_key)
            if isinstance(tr, dict) and tr.get("path"):
                items.append((f"shot[{i}].{tr_key}", str(tr["path"]), False))
    for i, ov in enumerate(timeline.get("overlays") or []):
        if isinstance(ov, dict) and ov.get("path"):
            items.append((f"overlay[{i}]", str(ov["path"]), False))
    sub = timeline.get("subtitles")
    if isinstance(sub, dict) and sub.get("path"):
        items.append(("subtitles", str(sub["path"]), False))
    aud = timeline.get("audio") or {}
    if isinstance(aud, dict):
        for k in ("bgm", "music", "ambience", "drums", "rhythm"):
            entry = aud.get(k)
            if isinstance(entry, dict) and entry.get("path"):
                items.append((f"audio.{k}", str(entry["path"]), False))
        for i, sfx in enumerate(aud.get("sfx") or []):
            if isinstance(sfx, dict) and sfx.get("path"):
                items.append((f"audio.sfx[{i}]", str(sfx["path"]), False))
        vo = aud.get("voiceover")
        vo_list = vo if isinstance(vo, list) else ([vo] if isinstance(vo, dict) else [])
        for i, v in enumerate(vo_list):
            if isinstance(v, dict):
                if v.get("path"):
                    items.append((f"audio.voiceover[{i}]", str(v["path"]), True))
                if v.get("room_ir"):
                    items.append((f"audio.voiceover[{i}].room_ir", str(v["room_ir"]), False))
    return items


def _tool_vault_doctor(args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    doc_script = REPO_ROOT / "scripts" / "vault_doctor.py"
    if doc_script.is_file():
        cmd = [sys.executable, "-B", str(doc_script), "--json"]
        if args.get("strict"):
            cmd.append("--strict")
        env = dict(os.environ)
        env["AI_VIDEO_VAULT_ROOT"] = str(REPO_ROOT)
        cp = subprocess.run(cmd, cwd=str(REPO_ROOT), env=env, capture_output=True, text=True, errors="replace", timeout=45)
        parsed: dict[str, Any]
        try:
            parsed = json.loads(cp.stdout) if cp.stdout.strip() else {}
        except json.JSONDecodeError:
            parsed = {"raw_stdout": cp.stdout[-2000:], "raw_stderr": cp.stderr[-1000:]}
        parsed.setdefault("ok", cp.returncode == 0)
        parsed["returncode"] = cp.returncode
        parsed["source"] = "scripts/vault_doctor.py"
        return parsed, False

    ffmpeg_bin = _find_bin("ffmpeg")
    ffprobe_bin = _find_bin("ffprobe")
    ff_ver = None
    if ffmpeg_bin:
        cp = subprocess.run([ffmpeg_bin, "-version"], capture_output=True, text=True, errors="replace", timeout=10)
        ff_ver = (cp.stdout.splitlines()[0] if cp.stdout else "").strip()
    cat_dirs = sorted(p.name for p in REPO_ROOT.iterdir() if p.is_dir() and CAT_DIR_RE.match(p.name))
    idx_path = REPO_ROOT / "ai_catalog_index.jsonl"
    router_path = REPO_ROOT / "ai_tag_router.json"
    idx_lines = sum(1 for _ in idx_path.open("rb")) if idx_path.is_file() else 0
    router_total = None
    if router_path.is_file():
        try:
            router_total = json.loads(router_path.read_text(encoding="utf-8")).get("total_assets")
        except Exception:
            router_total = None
    mods = {}
    for m in ("numpy", "scipy", "PIL", "torch"):
        mods[m] = importlib.util.find_spec(m) is not None
    ok = bool(ffmpeg_bin and ffprobe_bin and idx_lines > 0 and len(cat_dirs) >= 50)
    return {
        "ok": ok,
        "source": "builtin",
        "repo_root": str(REPO_ROOT),
        "python": {"version": platform.python_version(), "executable": sys.executable, "modules": mods},
        "ffmpeg": {"path": ffmpeg_bin, "ffprobe": ffprobe_bin, "version": ff_ver},
        "vault": {
            "category_count": len(cat_dirs),
            "index_exists": idx_path.is_file(),
            "index_records": idx_lines,
            "router_total_assets": router_total,
            "semantic_index_exists": (REPO_ROOT / "ai_semantic_index.npz").is_file(),
        },
    }, False


def _tool_search_assets(args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    ret, _ = _get_retriever()
    sig = inspect.signature(ret.search)
    accepts_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
    allowed = set(sig.parameters.keys())
    defaults: dict[str, Any] = {"no_people": True, "no_vocals": True, "top_k": 10}
    merged = {**defaults, **{k: v for k, v in args.items() if v is not None}}
    fwd: dict[str, Any] = {}
    ignored: list[str] = []
    for k, v in merged.items():
        if accepts_var_kw or k in allowed:
            fwd[k] = v
        else:
            ignored.append(k)
    with contextlib.redirect_stdout(io.StringIO()):
        res = ret.search(**fwd)
    if ignored:
        res["ignored_unsupported_filters"] = ignored
    res["ok"] = True
    return res, False


def _tool_vault_neural_search(args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    query = str(args.get("query") or "").strip()
    if not query:
        raise ValueError("'query' is required.")
    try:
        limit = int(args.get("limit") or 10)
    except (TypeError, ValueError):
        raise ValueError("'limit' must be an integer.") from None
    if limit < 1 or limit > 100:
        raise ValueError("'limit' must be between 1 and 100.")

    category = str(args.get("category") or "").strip() or None
    aspect = str(args.get("aspect") or "").strip() or None
    asset_type = str(args.get("asset_type") or "").strip() or None
    include_people = bool(args.get("include_people", False))
    include_vocals = bool(args.get("include_vocals", False))

    # 1) Prefer warm preview_hub /api/neural_search daemon (<100ms warm)
    preview_url = os.environ.get("AI_VIDEO_VAULT_PREVIEW_URL", "http://127.0.0.1:18920").strip().rstrip("/")
    if preview_url:
        params: dict[str, str] = {
            "q": query,
            "limit": str(limit),
            "include_people": "1" if include_people else "0",
            "include_vocals": "1" if include_vocals else "0",
        }
        if category:
            params["category"] = category
        if aspect:
            params["aspect"] = aspect
        if asset_type:
            params["asset_type"] = asset_type
        url = f"{preview_url}/api/neural_search?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=15.0) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    if isinstance(data, dict) and data.get("ok") is True and isinstance(data.get("items"), list):
                        data.setdefault("source", "preview_hub_daemon")
                        return data, False
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, ValueError):
            pass

    # 2) Seamless fallback to local .venv/bin/python -B scripts/chroma_search.py --direct
    venv_py = REPO_ROOT / ".venv" / "bin" / "python"
    script = REPO_ROOT / "scripts" / "chroma_search.py"
    if not venv_py.is_file():
        raise FileNotFoundError(
            f"neural-search venv missing: {venv_py} "
            "(create it with chromadb + sentence-transformers)"
        )
    cmd = [
        str(venv_py),
        "-B",
        str(script),
        query,
        "--limit",
        str(limit),
        "--root",
        str(REPO_ROOT),
        "--direct",
        "--json",
    ]
    if category:
        cmd.extend(["--category", category])
    if aspect:
        cmd.extend(["--aspect", aspect])
    if asset_type:
        cmd.extend(["--asset-type", asset_type])
    if include_people:
        cmd.append("--include-people")
    if include_vocals:
        cmd.append("--include-vocals")

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=180,
        cwd=str(REPO_ROOT),
    )
    out_lines = [ln for ln in proc.stdout.splitlines() if ln.strip()]
    if not out_lines:
        raise RuntimeError(f"chroma_search.py produced no output: {proc.stderr.strip()[:400]}")
    payload = json.loads(out_lines[-1])
    if not isinstance(payload, dict):
        raise RuntimeError(f"unexpected chroma_search.py payload: {out_lines[-1][:200]}")
    payload.setdefault("ok", proc.returncode == 0)
    return payload, not bool(payload.get("ok"))


def _tool_get_asset_sidecar(args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    asset_id = args.get("asset_id")
    rel_path = args.get("relative_path")
    if not asset_id and not rel_path:
        raise ValueError("Provide either 'asset_id' or 'relative_path'.")
    meta_path: Path | None = None
    matched_rel: str | None = None
    if asset_id:
        _, id_map = _get_retriever()
        rec = id_map.get(str(asset_id))
        if rec is None:
            raise FileNotFoundError(f"Unknown asset_id: {asset_id}")
        matched_rel = str(rec.get("relative_path") or "")
        meta_rel = str(rec.get("meta_path") or f"{matched_rel}.meta.json")
        meta_path = _resolve_confined(meta_rel)
    else:
        cand = _resolve_confined(str(rel_path))
        meta_path = cand if cand.name.endswith(".meta.json") else _resolve_confined(f"{cand}.meta.json")
        matched_rel = str(meta_path.relative_to(REPO_ROOT)).removesuffix(".meta.json")
    if not meta_path.is_file():
        raise FileNotFoundError(f"Sidecar not found inside REPO_ROOT: {meta_path.relative_to(REPO_ROOT)}")
    sidecar = json.loads(meta_path.read_text(encoding="utf-8"))
    return {
        "ok": True,
        "asset_id": sidecar.get("asset_id") or asset_id,
        "relative_path": sidecar.get("relative_path") or matched_rel,
        "meta_path": str(meta_path.relative_to(REPO_ROOT)),
        "sidecar": sidecar,
    }, False


def _tool_validate_timeline(args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    timeline, src_path = _load_timeline_input(args)
    allow_people = bool(args.get("allow_people", False))
    allow_vocals = bool(args.get("allow_vocals", False))
    refs = _collect_timeline_assets(timeline)
    missing: list[dict[str, str]] = []
    violations: list[dict[str, Any]] = []
    checked = 0
    for role, raw_p, is_vo in refs:
        checked += 1
        p = Path(raw_p).expanduser()
        abs_p = p.resolve() if p.is_absolute() else (REPO_ROOT / p).resolve()
        if not abs_p.is_file():
            missing.append({"role": role, "path": raw_p})
            continue
        meta_p = Path(f"{abs_p}.meta.json")
        if meta_p.is_file():
            try:
                meta = json.loads(meta_p.read_text(encoding="utf-8"))
            except Exception as exc:
                violations.append({"role": role, "path": raw_p, "issue": f"invalid_sidecar_json: {exc}"})
                continue
            if not allow_people and meta.get("contains_people") is True:
                violations.append({"role": role, "path": raw_p, "issue": "contains_people=true"})
            if not allow_vocals and not is_vo and meta.get("contains_vocals") is True:
                violations.append({"role": role, "path": raw_p, "issue": "contains_vocals=true"})
    dry_run_summary: dict[str, Any] | None = None
    errors: list[str] = []
    if not missing:
        ren_mod = _load_py_module("ai_timeline_renderer_mcp", CAT26_DIR / "ai_timeline_renderer.py")
        dummy_out = Path(tempfile.gettempdir()) / "ai_mcp_dryrun_noop.mp4"
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                dry_run_summary = ren_mod.render_timeline(
                    timeline, dummy_out, repo_root=REPO_ROOT, dry_run=True
                )
        except Exception as exc:
            errors.append(f"dry_run_failed: {exc}")
    valid = (len(missing) == 0) and (len(violations) == 0) and (len(errors) == 0)
    return {
        "ok": valid,
        "valid": valid,
        "source_path": src_path,
        "checked_assets_count": checked,
        "missing_assets": missing,
        "safety_violations": violations,
        "errors": errors,
        "dry_run_summary": dry_run_summary,
    }, False


def _tool_render_timeline(args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    timeline, src_path = _load_timeline_input(args)
    out_raw = args.get("out_path")
    if out_raw:
        out_path = Path(str(out_raw)).expanduser().resolve()
    else:
        ts = time.strftime("%Y%m%d_%H%M%S")
        out_path = Path(tempfile.gettempdir()) / f"ai_vault_render_{ts}_{os.getpid()}.mp4"
    ren_mod = _load_py_module("ai_timeline_renderer_mcp", CAT26_DIR / "ai_timeline_renderer.py")
    sig = inspect.signature(ren_mod.render_timeline)
    kwargs: dict[str, Any] = {"repo_root": REPO_ROOT, "dry_run": False}
    if "emit_receipt" in sig.parameters and args.get("emit_receipt") is not None:
        kwargs["emit_receipt"] = bool(args["emit_receipt"])
    if "inspect_frames" in sig.parameters and args.get("inspect_frames") is not None:
        kwargs["inspect_frames"] = bool(args["inspect_frames"])
    with contextlib.redirect_stdout(io.StringIO()):
        res = ren_mod.render_timeline(timeline, out_path, **kwargs)
    receipt_cand = Path(f"{out_path}.receipt.json")
    if "receipt_path" not in res:
        res["receipt_path"] = str(receipt_cand) if receipt_cand.is_file() else None
    res["source_path"] = src_path
    res["ok"] = True
    return res, False


def _tool_compile_voice_timeline(args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    compiler = CAT26_DIR / "voice_to_timeline_compiler.py"
    if not compiler.is_file():
        return {
            "ok": False,
            "available": False,
            "error": "voice_to_timeline_compiler.py is not present on disk yet.",
            "expected_path": str(compiler),
        }, True
    help_txt = _probe_help(compiler)
    ts = time.strftime("%Y%m%d_%H%M%S")
    out_edit = Path(args.get("out_edit_json") or (Path(tempfile.gettempdir()) / f"ai_voice_{ts}.edit.json")).expanduser().resolve()
    out_ass = Path(args.get("out_ass") or (Path(tempfile.gettempdir()) / f"ai_voice_{ts}.ass")).expanduser().resolve()
    tmp_dir: tempfile.TemporaryDirectory[str] | None = None
    try:
        script_path_str = args.get("script_path")
        if not script_path_str and args.get("script_text"):
            tmp_dir = tempfile.TemporaryDirectory(prefix="ai_mcp_script_")
            sp = Path(tmp_dir.name) / "script.txt"
            sp.write_text(str(args["script_text"]), encoding="utf-8")
            script_path_str = str(sp)
        cmd = [sys.executable, "-B", str(compiler)]
        if args.get("voice_path"):
            cmd.extend(["--voice", str(_resolve_any_path(str(args["voice_path"])))])
        if script_path_str:
            cmd.extend(["--script", str(_resolve_any_path(str(script_path_str)))])
        for flag_cands, val in (
            (("--out-edit-json", "--out-edit", "--out"), str(out_edit)),
            (("--out-ass",), str(out_ass)),
            (("--aspect",), args.get("aspect")),
            (("--genre",), args.get("genre")),
            (("--whisper-json",), args.get("whisper_json")),
            (("--transcript-srt",), args.get("transcript_srt")),
            (("--prosody-profile",), args.get("prosody_profile")),
            (("--room-ir",), args.get("room_ir")),
            (("--subtitle-style",), args.get("subtitle_style")),
        ):
            if val is None or val == "":
                continue
            chosen = next((f for f in flag_cands if f in help_txt), flag_cands[0])
            cmd.extend([chosen, str(val)])
        cp = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True, errors="replace", timeout=180)
        if cp.returncode != 0:
            return {
                "ok": False,
                "returncode": cp.returncode,
                "stderr": cp.stderr[-2000:],
                "stdout": cp.stdout[-1000:],
            }, True
        try:
            payload = json.loads(cp.stdout) if cp.stdout.strip() else {}
        except json.JSONDecodeError:
            payload = {"stdout": cp.stdout[-2000:]}
        payload.update({
            "ok": True,
            "out_edit_json": str(out_edit) if out_edit.is_file() else payload.get("out_edit_json"),
            "out_ass": str(out_ass) if out_ass.is_file() else payload.get("out_ass"),
        })
        return payload, False
    finally:
        if tmp_dir is not None:
            tmp_dir.cleanup()


def _tool_export_nle_project(args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    exporter = CAT26_DIR / "ai_nle_project_exporter.py"
    if not exporter.is_file():
        return {
            "ok": False,
            "available": False,
            "error": "ai_nle_project_exporter.py is not present on disk yet.",
            "expected_path": str(exporter),
        }, True
    tl_path = _resolve_any_path(str(args["timeline_path"]))
    if not tl_path.is_file():
        raise FileNotFoundError(f"Timeline file not found: {tl_path}")
    fmt = str(args.get("fmt") or "all").lower()
    ts = time.strftime("%Y%m%d_%H%M%S")
    out_dir = Path(args.get("out_dir") or (Path(tempfile.gettempdir()) / f"ai_nle_export_{ts}")).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, "-B", str(exporter),
        "--timeline", str(tl_path),
        "--format", fmt,
        "--out-dir", str(out_dir),
    ]
    cp = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True, errors="replace", timeout=120)
    if cp.returncode != 0:
        return {"ok": False, "returncode": cp.returncode, "stderr": cp.stderr[-2000:], "stdout": cp.stdout[-1000:]}, True
    try:
        payload = json.loads(cp.stdout) if cp.stdout.strip() else {}
    except json.JSONDecodeError:
        payload = {"stdout": cp.stdout[-2000:]}
    files = sorted(str(p.relative_to(out_dir)) for p in out_dir.rglob("*") if p.is_file())
    payload.update({"ok": True, "format": fmt, "out_dir": str(out_dir), "exported_files": files})
    return payload, False


def _tool_run_prepublish_qc(args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    gate = CAT50_DIR / "ai_prepublish_qc_gate.py"
    if not gate.is_file():
        raise FileNotFoundError(f"QC gate script missing: {gate}")
    video = _resolve_any_path(str(args["video_path"]))
    if not video.is_file():
        raise FileNotFoundError(f"Video file not found: {video}")
    prof_arg = args.get("profile_path")
    if not prof_arg:
        prof = DEFAULT_QC_PROFILE
    elif (CAT50_DIR / str(prof_arg)).is_file():
        prof = (CAT50_DIR / str(prof_arg)).resolve()
    else:
        prof = _resolve_any_path(str(prof_arg))
    if not prof.is_file():
        raise FileNotFoundError(f"Delivery profile not found: {prof}")
    cmd = [sys.executable, "-B", str(gate), str(video), "--profile", str(prof), "--quiet"]
    if args.get("deep"):
        cmd.append("--deep")
    notes: list[str] = []
    if args.get("visual_inspect") or args.get("timeline_path") or args.get("contact_sheet_out"):
        help_txt = _probe_help(gate)
        if args.get("visual_inspect"):
            if "--visual-inspect" in help_txt:
                cmd.append("--visual-inspect")
            else:
                notes.append("--visual-inspect not supported by current ai_prepublish_qc_gate.py")
        if args.get("timeline_path") and "--timeline" in help_txt:
            cmd.extend(["--timeline", str(_resolve_any_path(str(args["timeline_path"])))])
        if args.get("contact_sheet_out") and "--contact-sheet-out" in help_txt:
            cmd.extend(["--contact-sheet-out", str(Path(str(args["contact_sheet_out"])).expanduser().resolve())])
    cp = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True, errors="replace", timeout=180)
    if cp.returncode not in (0, 2):
        return {"ok": False, "returncode": cp.returncode, "stderr": cp.stderr[-2000:], "stdout": cp.stdout[-1000:]}, True
    report = json.loads(cp.stdout)
    report["ok"] = (report.get("verdict") == "PASS")
    report["returncode"] = cp.returncode
    if notes:
        report["notes"] = notes
    return report, False


def _tool_run_director_autopilot(args: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    ap_script = CAT26_DIR / "ai_director_autopilot.py"
    if not ap_script.is_file():
        return {
            "ok": False,
            "available": False,
            "error": "ai_director_autopilot.py is not present on disk.",
            "expected_path": str(ap_script),
        }, True
    mod = _load_py_module("ai_director_autopilot_mcp", ap_script)
    ts = time.strftime("%Y%m%d_%H%M%S")
    out_raw = args.get("out_dir")
    out_dir = (
        Path(str(out_raw)).expanduser().resolve()
        if out_raw
        else (Path(tempfile.gettempdir()) / f"ai_autopilot_{ts}_{os.getpid()}").resolve()
    )
    script_p = _resolve_any_path(str(args["script_path"])) if args.get("script_path") else None
    recipe_p = _resolve_any_path(str(args["recipe_path"])) if args.get("recipe_path") else None
    voice_p = _resolve_any_path(str(args["voice_path"])) if args.get("voice_path") else None
    with contextlib.redirect_stdout(io.StringIO()):
        res = mod.run_autopilot(
            out_dir=out_dir,
            platform=str(args.get("platform") or "douyin_9x16"),
            prompt=args.get("prompt"),
            script_path=script_p,
            recipe_path=recipe_p,
            voice_path=voice_p,
            room_pack=args.get("room_pack"),
            genre=args.get("genre"),
            title=args.get("title"),
            subtitle=args.get("subtitle"),
            dry_run=bool(args.get("dry_run", False)),
            repo_root=REPO_ROOT,
        )
    return res, False


TOOL_HANDLERS = {
    "vault_doctor": _tool_vault_doctor,
    "search_assets": _tool_search_assets,
    "vault_neural_search": _tool_vault_neural_search,
    "get_asset_sidecar": _tool_get_asset_sidecar,
    "validate_timeline": _tool_validate_timeline,
    "render_timeline": _tool_render_timeline,
    "compile_voice_timeline": _tool_compile_voice_timeline,
    "export_nle_project": _tool_export_nle_project,
    "run_prepublish_qc": _tool_run_prepublish_qc,
    "run_director_autopilot": _tool_run_director_autopilot,
}


def read_message(stream: Any) -> tuple[dict[str, Any] | None, str]:
    """Read one JSON-RPC message auto-detecting newline JSON vs Content-Length framing."""
    while True:
        line = stream.readline()
        if not line:
            return None, "jsonl"
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(b"{") or stripped.startswith(b"["):
            return json.loads(stripped.decode("utf-8")), "jsonl"
        headers: dict[str, str] = {}
        cur = line
        while True:
            s = cur.decode("ascii", errors="replace").strip()
            if not s:
                break
            if ":" in s:
                k, v = s.split(":", 1)
                headers[k.strip().lower()] = v.strip()
            cur = stream.readline()
            if not cur:
                return None, "lsp"
        if "content-length" in headers:
            length = int(headers["content-length"])
            body = stream.read(length)
            if not body or len(body) < length:
                return None, "lsp"
            return json.loads(body.decode("utf-8")), "lsp"
        raise ValueError(f"Unrecognized MCP stdio frame header: {stripped[:80]!r}")


def write_message(stream: Any, payload: dict[str, Any], mode: str) -> None:
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if mode == "lsp":
        header = f"Content-Length: {len(raw)}\r\n\r\n".encode("ascii")
        stream.write(header + raw)
    else:
        stream.write(raw + b"\n")
    stream.flush()


def _rpc_ok(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _rpc_err(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def handle_message(msg: dict[str, Any]) -> dict[str, Any] | None:
    if not isinstance(msg, dict):
        return _rpc_err(None, -32600, "Invalid Request: expected JSON object.")
    method = msg.get("method")
    req_id = msg.get("id")
    has_id = "id" in msg and req_id is not None
    params = msg.get("params") or {}

    if method == "initialize":
        return _rpc_ok(req_id, {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {
                "tools": {"listChanged": False},
                "resources": {"subscribe": False, "listChanged": False},
            },
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            "instructions": (
                "AI Video Vault MCP server (50 categories, 5,370+ assets, 1:1 .meta.json sidecars). "
                "Never read binary media directly; use search_assets -> get_asset_sidecar -> "
                "validate_timeline -> render_timeline -> run_prepublish_qc, or invoke "
                "run_director_autopilot for turnkey 5-artifact platform bundles."
            ),
        })
    if method in ("notifications/initialized", "initialized", "notifications/cancelled"):
        return _rpc_ok(req_id, {}) if has_id else None
    if method == "ping":
        return _rpc_ok(req_id, {}) if has_id else None
    if method == "tools/list":
        return _rpc_ok(req_id, {"tools": TOOLS})
    if method == "resources/list":
        res_list = [
            {"uri": uri, "name": info["name"], "description": info["description"], "mimeType": info["mimeType"]}
            for uri, info in RESOURCES.items()
        ]
        return _rpc_ok(req_id, {"resources": res_list})
    if method == "resources/read":
        uri = str(params.get("uri") or "")
        info = RESOURCES.get(uri)
        if not info:
            return _rpc_err(req_id, -32602, f"Unknown resource URI: {uri}")
        target = _resolve_confined(info["file"])
        if not target.is_file():
            return _rpc_err(req_id, -32002, f"Resource file missing: {info['file']}")
        text = target.read_text(encoding="utf-8")
        return _rpc_ok(req_id, {"contents": [{"uri": uri, "mimeType": info["mimeType"], "text": text}]})
    if method == "tools/call":
        name = str(params.get("name") or "")
        arguments = params.get("arguments") or {}
        handler = TOOL_HANDLERS.get(name)
        if handler is None:
            err_body = {"ok": False, "error": f"Unknown tool: {name}", "tool": name}
            return _rpc_ok(req_id, {
                "content": [{"type": "text", "text": json.dumps(err_body, ensure_ascii=False)}],
                "isError": True,
            })
        try:
            if not isinstance(arguments, dict):
                raise ValueError("Tool arguments must be a JSON object.")
            data, is_err = handler(arguments)
            return _rpc_ok(req_id, {
                "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}],
                "isError": bool(is_err),
            })
        except Exception as exc:
            _log(f"Tool '{name}' error: {exc}")
            err_body = {"ok": False, "tool": name, "error": str(exc), "error_type": type(exc).__name__}
            return _rpc_ok(req_id, {
                "content": [{"type": "text", "text": json.dumps(err_body, ensure_ascii=False)}],
                "isError": True,
            })
    if not has_id:
        return None
    return _rpc_err(req_id, -32601, f"Method not found: {method}")


def main() -> int:
    in_buf = sys.stdin.buffer
    out_buf = sys.stdout.buffer
    _log(f"Started v{SERVER_VERSION} (root={REPO_ROOT})")
    while True:
        mode = "jsonl"
        try:
            msg, mode = read_message(in_buf)
        except json.JSONDecodeError as exc:
            write_message(out_buf, _rpc_err(None, -32700, f"Parse error: {exc}"), mode)
            continue
        except Exception as exc:
            _log(f"Framing error: {exc}")
            write_message(out_buf, _rpc_err(None, -32600, f"Invalid framing: {exc}"), mode)
            continue
        if msg is None:
            break
        resp = handle_message(msg)
        if resp is not None:
            write_message(out_buf, resp, mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
