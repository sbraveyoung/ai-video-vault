#!/usr/bin/env python3
"""Generate beat-synced 26_ .edit.json timelines or FFmpeg concat commands from 31_ beatgrid_*.json."""

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
DEFAULT_FFMPEG = "/opt/homebrew/bin/ffmpeg"
MEDIA_EXTS = {".mp4", ".mov", ".mkv", ".png", ".jpg", ".jpeg", ".webp"}
STILL_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
MOTION_MAP = {
    "zoom_in": "zoom_in",
    "zoom_out": "zoom_out",
    "pan_left": "pan_left",
    "pan_right": "pan_right",
    "pan_up": "pan_up",
    "pan_down": "pan_down",
    "static": "static",
    "static_hero": "static",
    "punch_cut": "zoom_in",
    "whip_pan": "pan_right",
    "dolly_in": "zoom_in",
    "dolly_out": "zoom_out",
}


def rel_or_abs(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def collect_clips(clips_dir: Path) -> list[Path]:
    clips = [
        p for p in sorted(clips_dir.iterdir())
        if p.is_file() and p.suffix.lower() in MEDIA_EXTS and not p.name.startswith(".")
    ]
    if not clips:
        raise FileNotFoundError(f"No supported media files found in {clips_dir}")
    return clips


def build_edit_json(
    grid: dict[str, Any],
    clips: list[Path],
    root: Path,
    fps: int,
    aspect_override: str,
    include_transitions: bool,
    include_sfx: bool,
    bgm_override: str | None,
    recipe_id: str | None,
) -> dict[str, Any]:
    canvas_raw = grid.get("canvas") or {}
    aspect = grid.get("aspect_ratio", "9:16") if aspect_override == "auto" else aspect_override
    if aspect == "16:9":
        w, h = 1920, 1080
    elif aspect == "9:16":
        w, h = 1080, 1920
    else:
        w = int(canvas_raw.get("width", 1080))
        h = int(canvas_raw.get("height", 1920))

    cuts = list(grid.get("cuts") or [])
    if not cuts:
        raise ValueError("Beatgrid JSON contains no 'cuts' entries.")

    shots: list[dict[str, Any]] = []
    overlays: list[dict[str, Any]] = []
    sfx_list: list[dict[str, Any]] = []

    for idx, cut in enumerate(cuts):
        clip = clips[idx % len(clips)]
        dur = max(0.25, round(float(cut.get("shot_duration_sec", 1.0)), 4))
        hint = str(cut.get("camera_motion_hint", "zoom_in"))
        kb = MOTION_MAP.get(hint, "zoom_in")
        shot: dict[str, Any] = {
            "id": f"beat_shot_{idx + 1:02d}",
            "path": rel_or_abs(clip, root),
            "duration": dur,
            "trim_start": 0.0,
            "loop": clip.suffix.lower() not in STILL_EXTS,
            "ken_burns": kb,
            "zoom_amount": 0.12 if kb in ("zoom_in", "zoom_out") else 0.08,
            "notes": f"bar={cut.get('bar', 1)} beat={cut.get('beat_in_bar', 1)} energy={cut.get('shot_energy', 'groove')}",
        }
        shots.append(shot)

        if include_transitions and isinstance(cut.get("transition_asset"), dict):
            ta = cut["transition_asset"]
            tpath = ta.get("path")
            if tpath:
                overlays.append({
                    "path": tpath,
                    "mode": str(ta.get("mode", "screen_blend")),
                    "start": max(0.0, round(float(ta.get("overlay_start_sec", cut.get("time_sec", 0.0))), 4)),
                    "duration": round(float(ta.get("duration_sec", 1.0)), 4),
                    "opacity": 1.0,
                })

        if include_sfx and isinstance(cut.get("sfx_asset"), dict):
            sa = cut["sfx_asset"]
            spath = sa.get("path")
            if spath:
                sfx_list.append({
                    "path": spath,
                    "at": round(float(cut.get("time_sec", 0.0)), 4),
                    "align_peak": True,
                    "gain_db": float(sa.get("gain_db", -10.0)),
                })

    audio: dict[str, Any] = {
        "sfx": sfx_list,
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    backbone = grid.get("audio_backbone") or {}
    if bgm_override:
        audio["bgm"] = {
            "path": rel_or_abs(Path(bgm_override), root),
            "loop": True,
            "gain_db": -14.0,
            "fade_in": 0.25,
            "fade_out": 0.6,
        }
    elif isinstance(backbone.get("voice_pocket_submix_60s"), dict) and backbone["voice_pocket_submix_60s"].get("path"):
        vp = backbone["voice_pocket_submix_60s"]
        audio["bgm"] = {
            "path": vp["path"],
            "loop": True,
            "gain_db": float(vp.get("recommended_gain_db", -2.0)),
            "fade_in": 0.25,
            "fade_out": 0.6,
        }
    if isinstance(backbone.get("drum_loop"), dict) and backbone["drum_loop"].get("path"):
        dl = backbone["drum_loop"]
        audio["rhythm"] = {
            "path": dl["path"],
            "loop": bool(dl.get("loop", True)),
            "gain_db": float(dl.get("recommended_gain_db", -14.0)),
            "fade_in": 0.15,
            "fade_out": 0.5,
        }

    slug = recipe_id or f"auto_{grid.get('grid_id', 'beatgrid')}"
    return {
        "schema_version": "1.0",
        "recipe_id": slug,
        "title_zh": f"自动卡点时间线 · {grid.get('title_zh', slug)}",
        "title_en": f"Auto Beat-Cut Timeline: {grid.get('title_en', slug)}",
        "genre": str(grid.get("platform_profile", "short_drama_9x16")),
        "description_zh": f"由 ai_auto_beat_cutter.py 基于 {grid.get('bpm', 120)} BPM 节拍网格自动生成（{len(shots)} 镜）。",
        "description_en": f"Auto-generated beat-synced cut at {grid.get('bpm', 120)} BPM ({len(shots)} shots).",
        "canvas": {"width": w, "height": h, "fps": fps, "aspect_ratio": aspect},
        "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.0, "fade_out": 0.4},
        "shots": shots,
        "overlays": overlays,
        "audio": audio,
    }


def build_ffmpeg_concat_cmd(
    edit: dict[str, Any],
    root: Path,
    out_mp4: Path,
    ffmpeg_bin: str,
) -> list[str]:
    w = edit["canvas"]["width"]
    h = edit["canvas"]["height"]
    fps = edit["canvas"]["fps"]
    cmd = [ffmpeg_bin, "-y", "-hide_banner"]
    filter_parts: list[str] = []
    v_labels: list[str] = []
    total_dur = 0.0

    for idx, shot in enumerate(edit["shots"]):
        p = Path(shot["path"])
        if not p.is_absolute():
            p = root / p
        dur = float(shot["duration"])
        total_dur += dur
        if p.suffix.lower() in STILL_EXTS:
            cmd.extend(["-loop", "1", "-t", f"{dur:.4f}", "-i", str(p)])
            frames = max(1, int(round(dur * fps)))
            filter_parts.append(
                f"[{idx}:v]scale={w}:{h}:force_original_aspect_ratio=increase,"
                f"crop={w}:{h},setsar=1,"
                f"zoompan=z='1+0.08*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps={fps},"
                f"format=yuv420p[v{idx}]"
            )
        else:
            cmd.extend(["-stream_loop", "-1", "-t", f"{dur:.4f}", "-i", str(p)])
            filter_parts.append(
                f"[{idx}:v]scale={w}:{h}:force_original_aspect_ratio=increase,"
                f"crop={w}:{h},fps={fps},setsar=1,trim=duration={dur:.4f},setpts=PTS-STARTPTS,format=yuv420p[v{idx}]"
            )
        v_labels.append(f"[v{idx}]")

    bgm_spec = (edit.get("audio") or {}).get("bgm") or (edit.get("audio") or {}).get("rhythm")
    audio_idx: int | None = None
    if isinstance(bgm_spec, dict) and bgm_spec.get("path"):
        ap = Path(bgm_spec["path"])
        if not ap.is_absolute():
            ap = root / ap
        if ap.exists():
            audio_idx = len(edit["shots"])
            cmd.extend(["-stream_loop", "-1", "-t", f"{total_dur:.4f}", "-i", str(ap)])

    filter_parts.append(f"{''.join(v_labels)}concat=n={len(v_labels)}:v=1:a=0[vout]")
    if audio_idx is not None:
        filter_parts.append(
            f"[{audio_idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"afade=t=in:d=0.2,afade=t=out:st={max(0.0, total_dur - 0.5):.3f}:d=0.5[aout]"
        )
    else:
        filter_parts.append(f"anullsrc=r=48000:cl=stereo:d={total_dur:.4f}[aout]")

    cmd.extend([
        "-filter_complex", ";".join(filter_parts),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "18",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(out_mp4),
    ])
    return cmd


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Read any 31_ beatgrid_*.json + B-roll clips folder to emit a 26_ .edit.json or FFmpeg beat-cut MP4."
    )
    ap.add_argument("--grid", required=True, help="Path to 31_ beatgrid_*.json file.")
    ap.add_argument("--clips-dir", required=True, help="Directory of B-roll MP4s or still PNG/JPG images.")
    ap.add_argument("--output", required=True, help="Output path (.edit.json for edit-json mode, .mp4 for ffmpeg modes).")
    ap.add_argument("--mode", choices=["edit-json", "ffmpeg-cmd", "render"], default="edit-json",
                    help="Output mode: declarative .edit.json, printed FFmpeg command, or live FFmpeg render.")
    ap.add_argument("--aspect", choices=["auto", "9:16", "16:9"], default="auto", help="Target aspect ratio.")
    ap.add_argument("--fps", type=int, choices=[24, 25, 30, 60], default=30, help="Target frame rate.")
    ap.add_argument("--bgm", default=None, help="Optional override BGM WAV/MP3 path.")
    ap.add_argument("--recipe-id", default=None, help="Custom recipe_id slug for .edit.json.")
    ap.add_argument("--no-transitions", action="store_true", help="Omit beatgrid transition overlays.")
    ap.add_argument("--no-sfx", action="store_true", help="Omit beatgrid SFX cues.")
    ap.add_argument("--root", default=str(ROOT), help="Repository root for relative asset paths.")
    ap.add_argument("--ffmpeg", default=DEFAULT_FFMPEG, help="FFmpeg binary path.")
    ap.add_argument("--dry-run", action="store_true", help="Validate inputs and print plan without writing files.")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(args.root)
    grid_path = Path(args.grid)
    if not grid_path.exists():
        print(f"ERROR: beatgrid not found: {grid_path}", file=sys.stderr)
        return 1
    grid = json.loads(grid_path.read_text(encoding="utf-8"))
    clips = collect_clips(Path(args.clips_dir))
    edit = build_edit_json(
        grid=grid,
        clips=clips,
        root=root,
        fps=args.fps,
        aspect_override=args.aspect,
        include_transitions=not args.no_transitions,
        include_sfx=not args.no_sfx,
        bgm_override=args.bgm,
        recipe_id=args.recipe_id,
    )

    out_path = Path(args.output)
    if args.mode == "edit-json":
        summary = {
            "mode": "edit-json",
            "recipe_id": edit["recipe_id"],
            "bpm": grid.get("bpm"),
            "shots": len(edit["shots"]),
            "overlays": len(edit["overlays"]),
            "sfx": len(edit["audio"]["sfx"]),
            "total_duration_sec": round(sum(s["duration"] for s in edit["shots"]), 3),
            "output": str(out_path),
            "dry_run": args.dry_run,
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        if not args.dry_run:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(edit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return 0

    cmd = build_ffmpeg_concat_cmd(edit, root, out_path, args.ffmpeg)
    print("FFMPEG_CMD:", " ".join(shlex.quote(c) for c in cmd))
    if args.mode == "ffmpeg-cmd" or args.dry_run:
        return 0
    out_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(cmd)
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
