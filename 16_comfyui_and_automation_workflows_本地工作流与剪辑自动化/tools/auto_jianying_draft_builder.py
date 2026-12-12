#!/usr/bin/env python3
"""Generate an importable JianYing / CapCut draft skeleton (`draft_content.json` +
`draft_meta_info.json`) pre-wired to B-roll clips, Screen/Luma transitions, BGM, and SFX.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

FFPROBE = "/opt/homebrew/bin/ffprobe" if Path("/opt/homebrew/bin/ffprobe").exists() else (shutil.which("ffprobe") or "ffprobe")
US = 1_000_000  # JianYing / CapCut timestamps are in microseconds


def probe_media(path: Path) -> tuple[int, int, int]:
    """Return (duration_us, width, height) using ffprobe."""
    res = subprocess.run(
        [FFPROBE, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(res.stdout)
    dur_s = float(info.get("format", {}).get("duration", 0.0))
    w, h = 0, 0
    for st in info.get("streams", []):
        if st.get("codec_type") == "video":
            w = int(st.get("width", 0))
            h = int(st.get("height", 0))
            break
    return max(100_000, int(round(dur_s * US))), w, h


def _uid() -> str:
    return str(uuid.uuid4()).upper()


def build_draft(
    draft_name: str,
    out_dir: Path,
    brolls: list[Path],
    transitions: list[Path],
    bgm: Path | None,
    sfx_list: list[Path],
    aspect: str,
    clip_sec: float | None,
) -> Path:
    if not brolls:
        raise ValueError("At least one --broll video is required.")

    canvas_w, canvas_h = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    videos_mat: list[dict] = []
    audios_mat: list[dict] = []
    main_segments: list[dict] = []
    overlay_segments: list[dict] = []
    bgm_segments: list[dict] = []
    sfx_segments: list[dict] = []

    cursor_us = 0
    cut_points: list[int] = []

    for idx, bp in enumerate(brolls):
        bp = bp.resolve()
        if not bp.exists():
            raise FileNotFoundError(f"Missing B-roll: {bp}")
        dur_us, w, h = probe_media(bp)
        use_us = min(dur_us, int(round(clip_sec * US))) if clip_sec else dur_us
        mat_id = _uid()
        videos_mat.append(
            {
                "id": mat_id,
                "type": "video",
                "material_name": bp.name,
                "path": str(bp),
                "duration": dur_us,
                "width": w or canvas_w,
                "height": h or canvas_h,
                "category_name": "local",
            }
        )
        main_segments.append(
            {
                "id": _uid(),
                "material_id": mat_id,
                "source_timerange": {"start": 0, "duration": use_us},
                "target_timerange": {"start": cursor_us, "duration": use_us},
                "volume": 0.35 if bgm else 1.0,
                "speed": 1.0,
                "clip": {"alpha": 1.0, "flip": {"horizontal": False, "vertical": False}, "rotation": 0.0, "scale": {"x": 1.0, "y": 1.0}, "transform": {"x": 0.0, "y": 0.0}},
            }
        )
        cursor_us += use_us
        if idx < len(brolls) - 1:
            cut_points.append(cursor_us)

    total_us = cursor_us

    # Overlay Screen-blend transitions centered on cut points
    for idx, cut_us in enumerate(cut_points):
        if not transitions:
            break
        tp = transitions[idx % len(transitions)].resolve()
        if not tp.exists():
            raise FileNotFoundError(f"Missing transition: {tp}")
        t_dur, tw, th = probe_media(tp)
        mat_id = _uid()
        videos_mat.append(
            {
                "id": mat_id,
                "type": "video",
                "material_name": tp.name,
                "path": str(tp),
                "duration": t_dur,
                "width": tw or canvas_w,
                "height": th or canvas_h,
                "category_name": "local",
            }
        )
        start_us = max(0, cut_us - t_dur // 2)
        overlay_segments.append(
            {
                "id": _uid(),
                "material_id": mat_id,
                "source_timerange": {"start": 0, "duration": t_dur},
                "target_timerange": {"start": start_us, "duration": t_dur},
                "blend_mode": "screen",
                "volume": 0.85,
                "speed": 1.0,
            }
        )

    # Full-timeline instrumental BGM bed (looped if shorter than timeline)
    if bgm:
        bgm = bgm.resolve()
        if not bgm.exists():
            raise FileNotFoundError(f"Missing BGM: {bgm}")
        bgm_dur, _, _ = probe_media(bgm)
        pos_us = 0
        while pos_us < total_us:
            seg_dur = min(bgm_dur, total_us - pos_us)
            mat_id = _uid()
            audios_mat.append(
                {
                    "id": mat_id,
                    "type": "extract_music",
                    "name": bgm.name,
                    "path": str(bgm),
                    "duration": bgm_dur,
                    "category_name": "local",
                }
            )
            bgm_segments.append(
                {
                    "id": _uid(),
                    "material_id": mat_id,
                    "source_timerange": {"start": 0, "duration": seg_dur},
                    "target_timerange": {"start": pos_us, "duration": seg_dur},
                    "volume": 0.80,
                    "speed": 1.0,
                }
            )
            pos_us += seg_dur

    # Cut-aligned SFX track
    for idx, cut_us in enumerate(cut_points):
        if not sfx_list:
            break
        sp = sfx_list[idx % len(sfx_list)].resolve()
        if not sp.exists():
            raise FileNotFoundError(f"Missing SFX: {sp}")
        s_dur, _, _ = probe_media(sp)
        mat_id = _uid()
        audios_mat.append(
            {
                "id": mat_id,
                "type": "sound",
                "name": sp.name,
                "path": str(sp),
                "duration": s_dur,
                "category_name": "local",
            }
        )
        sfx_start = max(0, cut_us - min(180_000, s_dur // 3))
        sfx_segments.append(
            {
                "id": _uid(),
                "material_id": mat_id,
                "source_timerange": {"start": 0, "duration": s_dur},
                "target_timerange": {"start": sfx_start, "duration": s_dur},
                "volume": 0.78,
                "speed": 1.0,
            }
        )

    tracks: list[dict] = [{"id": _uid(), "type": "video", "attribute": 0, "flag": 0, "segments": main_segments}]
    if overlay_segments:
        tracks.append({"id": _uid(), "type": "video", "attribute": 0, "flag": 0, "segments": overlay_segments})
    if bgm_segments:
        tracks.append({"id": _uid(), "type": "audio", "attribute": 0, "flag": 0, "segments": bgm_segments})
    if sfx_segments:
        tracks.append({"id": _uid(), "type": "audio", "attribute": 0, "flag": 0, "segments": sfx_segments})

    draft_id = _uid()
    now_us = int(time.time() * US)
    draft_content = {
        "id": draft_id,
        "version": 360000,
        "new_version": "110.0.0",
        "fps": 30.0,
        "duration": total_us,
        "canvas_config": {"width": canvas_w, "height": canvas_h, "ratio": aspect},
        "materials": {"videos": videos_mat, "audios": audios_mat, "texts": [], "effects": [], "transitions": []},
        "tracks": tracks,
        "extra_info": {"generator": "auto_jianying_draft_builder.py", "aspect": aspect},
    }
    draft_meta = {
        "draft_id": draft_id,
        "draft_name": draft_name,
        "draft_fold_path": str((out_dir / draft_name).resolve()),
        "tm_draft_create": now_us,
        "tm_draft_modified": now_us,
        "tm_duration": total_us,
        "draft_removable_storage_device": "",
        "draft_root_path": str(out_dir.resolve()),
    }

    target_dir = out_dir / draft_name
    target_dir.mkdir(parents=True, exist_ok=True)
    (target_dir / "draft_content.json").write_text(json.dumps(draft_content, ensure_ascii=False, indent=2), encoding="utf-8")
    (target_dir / "draft_meta_info.json").write_text(json.dumps(draft_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return target_dir


def _load_nle_exporter(repo_root: Path | None = None) -> Any:
    """Dynamically load 26_/ai_nle_project_exporter.py without bytecode pollution."""
    candidates: list[Path] = []
    if repo_root:
        candidates.append(repo_root.resolve())
    env_root = os.environ.get("AI_VIDEO_VAULT_ROOT")
    if env_root:
        candidates.append(Path(env_root).expanduser().resolve())
    candidates.append(Path(__file__).resolve().parents[2])

    exporter_path: Path | None = None
    for base in candidates:
        p = base / "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库" / "ai_nle_project_exporter.py"
        if p.is_file():
            exporter_path = p
            break
    if exporter_path is None:
        raise FileNotFoundError("Cannot locate 26_/ai_nle_project_exporter.py relative to repository root.")

    spec = importlib.util.spec_from_file_location("ai_nle_project_exporter", exporter_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load module spec from {exporter_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def export_from_edit_json(
    edit_json: Path,
    out_dir: Path,
    export_format: str = "jianying",
    repo_root: Path | None = None,
    draft_name: str | None = None,
) -> dict[str, Any]:
    """Delegate declarative `.edit.json` NLE export to 26_/ai_nle_project_exporter.py."""
    mod = _load_nle_exporter(repo_root)
    return mod.export_edit_to_nle(
        edit_json,
        out_dir,
        formats=export_format,
        repo_root=repo_root,
        draft_name=draft_name,
    )


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Build a JianYing / CapCut draft (or FCPXML/OTIO via --from-edit-json) from declarative .edit.json or legacy B-rolls/transitions/BGM/SFX."
    )
    ap.add_argument("--name", default=None, help="Draft folder name (default: jianying_<recipe_id> or AI_Universal_Draft)")
    ap.add_argument("--out-dir", type=Path, required=True, help="Parent directory to write the draft / NLE output")
    ap.add_argument("--from-edit-json", type=Path, default=None, help="Declarative .edit.json timeline path (delegates to 26_/ai_nle_project_exporter.py)")
    ap.add_argument("--export-format", choices=("jianying", "fcpxml", "otio", "all"), default="jianying", help="NLE format(s) when using --from-edit-json (default: jianying)")
    ap.add_argument("--root", type=Path, default=None, help="Optional vault repository root override")
    ap.add_argument("--broll", type=Path, action="append", default=[], help="B-roll MP4 path (repeat for multiple clips; required in legacy mode)")
    ap.add_argument("--transition", type=Path, action="append", default=[], help="Transition MP4 path (cycled across cuts)")
    ap.add_argument("--bgm", type=Path, default=None, help="Instrumental BGM WAV/MP3 path")
    ap.add_argument("--sfx", type=Path, action="append", default=[], help="Cut-synced SFX WAV path (cycled across cuts)")
    ap.add_argument("--aspect", choices=("9:16", "16:9"), default="9:16", help="Canvas aspect ratio")
    ap.add_argument("--clip-sec", type=float, default=None, help="Optional trim duration per B-roll clip in seconds")
    args = ap.parse_args()

    if args.from_edit_json is not None:
        res = export_from_edit_json(
            args.from_edit_json,
            args.out_dir,
            export_format=args.export_format,
            repo_root=args.root,
            draft_name=args.name,
        )
        print(f"[OK] Exported {res['recipe_id']} ({', '.join(res['formats'])}) -> {args.out_dir.resolve()}")
        if "jianying" in res["outputs"]:
            jy = res["outputs"]["jianying"]
            print(f"     draft_content.json   : {jy['draft_content']}")
            print(f"     draft_meta_info.json : {jy['draft_meta_info']}")
        if "fcpxml" in res["outputs"]:
            print(f"     fcpxml               : {res['outputs']['fcpxml']['path']}")
        if "otio" in res["outputs"]:
            print(f"     otio                 : {res['outputs']['otio']['path']}")
        return 0

    if not args.broll:
        ap.error("Either --from-edit-json or at least one --broll video is required.")

    draft_name = args.name or "AI_Universal_Draft"
    out = build_draft(draft_name, args.out_dir, args.broll, args.transition, args.bgm, args.sfx, args.aspect, args.clip_sec)
    print(f"[OK] JianYing draft built -> {out}")
    print(f"     draft_content.json   : {out / 'draft_content.json'}")
    print(f"     draft_meta_info.json : {out / 'draft_meta_info.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
