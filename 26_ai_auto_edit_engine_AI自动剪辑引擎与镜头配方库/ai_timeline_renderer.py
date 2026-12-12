#!/usr/bin/env python3
"""Turnkey Declarative JSON-to-MP4 AI Auto-Edit Engine.

Reads a `.edit.json` timeline specification, automatically hydrates sibling
`<asset>.meta.json` sidecars (`compositing.mode`, `visual_cut_peak_sec`,
`sync_peak_sec`, `recommended_gain_db`, `recommended_intensity`), builds a single
deterministic FFmpeg filter_complex graph, and renders broadcast-grade BT.709 TV
`yuv420p` H.264 High + 48kHz stereo AAC (`loudnorm` -14 LUFS + `alimiter`) MP4.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

# Avoid polluting 26_/ with __pycache__ when executed as CLI or imported
sys.dont_write_bytecode = True

ENGINE_DIR = Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from ai_renderer_audio_subs import (  # noqa: E402
    build_audio_filtergraph,
    ffmpeg_has_filter,
    load_sidecar_meta,
    normalize_voiceover_specs,
    render_subtitles_to_pngs,
    resolve_at_time,
    resolve_audio_path,
)

def _bin(name: str) -> str:
    brew = Path("/opt/homebrew/bin") / name
    return str(brew) if brew.exists() else (shutil.which(name) or name)


FFMPEG_BIN = _bin("ffmpeg")
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
WEBM_EXTS = {".webm"}
CATEGORY_DIR_RE = re.compile(r"^(?:0[1-9]|[1-4]\d|50)_")
TEXT_CODE_EXTS = {".py", ".sh", ".glsl", ".html", ".js", ".jsx", ".xml", ".setting", ".md", ".json", ".ass", ".srt"}


def _default_repo_root() -> Path:
    env_root = os.environ.get("AI_VIDEO_VAULT_ROOT")
    if env_root:
        return Path(env_root).expanduser().resolve()
    if (ENGINE_DIR / "ai_catalog_index.jsonl").exists():
        return ENGINE_DIR
    return ENGINE_DIR.parent


def _is_inside_numbered_category(path: Path, repo_root: Path) -> bool:
    try:
        rel = path.resolve().relative_to(repo_root.resolve())
    except ValueError:
        return False
    return bool(rel.parts and CATEGORY_DIR_RE.match(rel.parts[0]))


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _sha256_head64k(path: Path) -> str | None:
    if not path.is_file():
        return None
    with path.open("rb") as fh:
        return hashlib.sha256(fh.read(65536)).hexdigest()


def _infer_license_tier(meta: dict[str, Any], asset_path: Path, is_repo_asset: bool) -> str:
    if meta.get("license_tier"):
        return str(meta["license_tier"])
    if not is_repo_asset:
        return "external_user_asset"
    sm = meta.get("source_model") or (meta.get("measured_tech") or {}).get("source_model")
    if sm == "gemini-nano-banana-3":
        return "AI-Generated-NanoBanana3"
    if meta.get("contains_people") or meta.get("contains_vocals"):
        return "Legacy-V1-Sample"
    if asset_path.suffix.lower() in TEXT_CODE_EXTS:
        return "MIT-Code-And-Docs"
    return "CC0-1.0-Procedural"


def _build_asset_provenance_record(
    role_in_edit: str,
    asset_path: Path,
    repo_root: Path,
    window_sec: tuple[float, float],
    effective_mode: str | None = None,
) -> dict[str, Any]:
    resolved = asset_path.resolve()
    root_res = repo_root.resolve()
    try:
        rel_path = resolved.relative_to(root_res).as_posix()
        is_repo_asset = True
    except ValueError:
        rel_path = str(resolved)
        is_repo_asset = False
    meta = load_sidecar_meta(resolved)
    comp = meta.get("compositing") or {}
    mt = meta.get("measured_tech") or {}
    source_model = meta.get("source_model") or mt.get("source_model")
    contains_vocals = meta["contains_vocals"] if "contains_vocals" in meta else (
        True if role_in_edit == "audio_voiceover" else None
    )
    return {
        "role_in_edit": role_in_edit,
        "asset_id": meta.get("asset_id"),
        "relative_path": rel_path,
        "sha256_head64k": _sha256_head64k(resolved),
        "source_model": source_model,
        "license_tier": _infer_license_tier(meta, resolved, is_repo_asset),
        "compositing_mode": comp.get("mode") or effective_mode,
        "contains_people": meta.get("contains_people"),
        "contains_vocals": contains_vocals,
        "timeline_window_sec": [round(max(0.0, window_sec[0]), 3), round(max(0.0, window_sec[1]), 3)],
    }


def _run_visual_inspection(
    out_path: Path,
    timeline: dict[str, Any],
    receipt_data: dict[str, Any] | None,
    repo_root: Path,
    ffmpeg_bin: str,
) -> dict[str, Any]:
    insp_file = (
        repo_root
        / "50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库"
        / "ai_visual_frame_inspector.py"
    )
    if not insp_file.is_file():
        raise FileNotFoundError(f"Visual frame inspector missing: {insp_file}")
    spec = importlib.util.spec_from_file_location("ai_visual_frame_inspector", insp_file)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load {insp_file}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.inspect_video_frames(
        out_path,
        timeline=timeline,
        receipt=receipt_data,
        repo_root=repo_root,
        ffmpeg_bin=ffmpeg_bin,
    )


def _esc_filter_path(p: Path) -> str:
    s = str(p).replace("\\", "/")
    for ch in (":", "'", "[", "]", ","):
        s = s.replace(ch, f"\\{ch}")
    return s


def _ken_burns_filter(w: int, h: int, fps: int, dur: float, mode: str, amt: float) -> str:
    frames = max(1, int(round(dur * fps)))
    sw, sh = int(w * 1.35) // 2 * 2, int(h * 1.35) // 2 * 2
    denom = max(1, frames - 1)
    m = (mode or "zoom_in").lower()
    if m == "static":
        return f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps={fps},trim=0:{dur:.4f},setpts=PTS-STARTPTS"
    if m == "zoom_out":
        z = f"max(1.0,{1.0+amt:.4f}-{amt:.4f}*on/{denom})"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif m == "pan_right":
        z = f"{1.0+amt:.4f}"
        x, y = f"(iw-iw/zoom)*on/{denom}", "ih/2-(ih/zoom/2)"
    elif m == "pan_left":
        z = f"{1.0+amt:.4f}"
        x, y = f"(iw-iw/zoom)*(1-on/{denom})", "ih/2-(ih/zoom/2)"
    elif m == "pan_down":
        z = f"{1.0+amt:.4f}"
        x, y = "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*on/{denom}"
    elif m == "pan_up":
        z = f"{1.0+amt:.4f}"
        x, y = "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*(1-on/{denom})"
    else:  # zoom_in
        z = f"min({1.0+amt:.4f},1.0+{amt:.4f}*on/{denom})"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    return (
        f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
        f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={w}x{h}:fps={fps},"
        f"setsar=1,trim=0:{dur:.4f},setpts=PTS-STARTPTS"
    )


def _apply_lut_chain(
    in_lbl: str,
    out_lbl: str,
    lut_cfg: dict[str, Any],
    repo_root: Path,
    uid: str,
    shot_dur: float | None = None,
) -> list[str]:
    lut_path = (repo_root / lut_cfg["path"]).resolve()
    if not lut_path.is_file():
        raise FileNotFoundError(f"LUT file missing: {lut_path}")
    meta = load_sidecar_meta(lut_path)
    mt = meta.get("measured_tech") or {}
    intensity = float(
        lut_cfg.get("intensity")
        if lut_cfg.get("intensity") is not None
        else (mt.get("recommended_intensity") if mt.get("recommended_intensity") is not None else 0.75)
    )
    intensity = max(0.0, min(1.0, intensity))
    esc = _esc_filter_path(lut_path)
    split_compare = bool(lut_cfg.get("split_compare", False))
    split_wipe = bool(lut_cfg.get("split_wipe", False))

    if split_compare or split_wipe:
        a, b = f"[{uid}_a]", f"[{uid}_b]"
        if split_wipe:
            d = max(0.5, float(shot_dur or 4.0))
            expr = f"if(lt(X,W*(0.12+0.76*min(1,T/{d:.3f}))),A*(1-{intensity:.3f})+B*{intensity:.3f},A)"
        else:
            expr = f"if(lt(X,W/2),A,A*(1-{intensity:.3f})+B*{intensity:.3f})"
        return [
            f"{in_lbl}format=gbrp,split=2{a}[{uid}_pre]",
            f"[{uid}_pre]lut3d=file='{esc}'{b}",
            f"{a}{b}blend=all_expr='{expr}',format=yuv420p{out_lbl}",
        ]

    if intensity >= 0.99:
        return [f"{in_lbl}format=gbrp,lut3d=file='{esc}',format=yuv420p{out_lbl}"]

    a, b = f"[{uid}_a]", f"[{uid}_b]"
    return [
        f"{in_lbl}format=gbrp,split=2{a}[{uid}_pre]",
        f"[{uid}_pre]lut3d=file='{esc}'{b}",
        f"{a}{b}blend=all_expr='A*{1.0-intensity:.4f}+B*{intensity:.4f}',format=yuv420p{out_lbl}",
    ]


def _append_overlay_stage(
    *,
    cur_lbl: str,
    ov: dict[str, Any],
    ov_idx: int,
    repo_root: Path,
    w: int,
    h: int,
    fps: int,
    total_dur: float,
    input_args: list[str],
    filter_lines: list[str],
    in_idx: int,
) -> tuple[str, int]:
    asset_path = (repo_root / ov["path"]).resolve()
    if not asset_path.is_file():
        raise FileNotFoundError(f"Overlay asset missing: {asset_path}")
    meta = load_sidecar_meta(asset_path)
    comp = meta.get("compositing") or {}
    mt = meta.get("measured_tech") or {}

    mode = str(ov.get("mode") or "auto").lower()
    if mode == "auto":
        mode = str(comp.get("mode") or ("alpha_over" if asset_path.suffix.lower() in WEBM_EXTS else "screen_blend")).lower()

    is_img = asset_path.suffix.lower() in IMAGE_EXTS
    is_webm = asset_path.suffix.lower() in WEBM_EXTS
    start = max(0.0, float(ov.get("start", 0.0)))
    if ov.get("end") is not None:
        end = min(total_dur, float(ov["end"]))
    elif ov.get("duration") is not None:
        end = min(total_dur, start + float(ov["duration"]))
    else:
        src_d = float(mt.get("duration_sec") or 0.0)
        end = min(total_dur, start + src_d) if (src_d > 0 and not ov.get("loop", comp.get("loopable", False))) else total_dur
    dur = max(0.05, end - start)
    opacity = max(0.0, min(1.0, float(ov.get("opacity", 1.0))))
    want_loop = bool(ov.get("loop", is_img or bool(comp.get("loopable", False))))

    if is_img:
        input_args.extend(["-loop", "1", "-framerate", str(fps), "-t", f"{dur:.4f}", "-i", str(asset_path)])
    else:
        if want_loop:
            input_args.extend(["-stream_loop", "-1"])
        if is_webm:
            input_args.extend(["-c:v", "libvpx-vp9"])
        input_args.extend(["-i", str(asset_path)])
    src_i = in_idx
    in_idx += 1

    ow = int(ov.get("width") or w)
    oh = int(ov.get("height") or h)
    ox = int(ov.get("x", 0))
    oy = int(ov.get("y", 0))
    scale_mode = str(ov.get("scale_mode", "cover" if (ow == w and oh == h) else "contain")).lower()
    if scale_mode == "stretch":
        sc = f"scale={ow}:{oh}"
    elif scale_mode == "contain":
        sc = f"scale={ow}:{oh}:force_original_aspect_ratio=decrease"
    else:
        sc = f"scale={ow}:{oh}:force_original_aspect_ratio=increase,crop={ow}:{oh}"

    out_lbl = f"[v_ov_{ov_idx}]"
    en = f"between(t,{start:.4f},{end:.4f})"

    if mode in ("alpha_over", "chroma_key", "direct_track"):
        ov_prep = f"[ovp_{ov_idx}]"
        chain = [sc, f"fps={fps}", f"trim=0:{dur:.4f}", f"setpts=PTS-STARTPTS+{start:.4f}/TB", "setsar=1"]
        if mode == "chroma_key":
            ck = ov.get("chroma_color", "0x00FF00")
            chain.append(f"colorkey={ck}:0.18:0.08")
        chain.append("format=rgba")
        if opacity < 0.99:
            chain.append(f"colorchannelmixer=aa={opacity:.3f}")
        filter_lines.append(f"[{src_i}:v]{','.join(chain)}{ov_prep}")
        filter_lines.append(
            f"{cur_lbl}{ov_prep}overlay=x={ox}:y={oy}:enable='{en}':eof_action=pass,format=yuv420p{out_lbl}"
        )
        return out_lbl, in_idx

    # Blend modes (screen_blend, overlay_blend, multiply_blend) via exact RGB black-padded canvas
    blend_mode = "screen"
    if "overlay" in mode:
        blend_mode = "overlay"
    elif "multiply" in mode:
        blend_mode = "multiply"

    pad_bg = "0x808080" if blend_mode == "overlay" else ("white" if blend_mode == "multiply" else "black")
    ov_raw = f"[ovr_{ov_idx}]"
    ov_canv = f"[ovc_{ov_idx}]"
    base_rgb = f"[brgb_{ov_idx}]"

    chain = [sc, f"fps={fps}", f"trim=0:{dur:.4f}", f"setpts=PTS-STARTPTS+{start:.4f}/TB", "setsar=1", "format=gbrp"]
    if blend_mode == "screen" and opacity < 0.99:
        chain.append(f"lutrgb=r='val*{opacity:.4f}':g='val*{opacity:.4f}':b='val*{opacity:.4f}'")
    filter_lines.append(f"[{src_i}:v]{','.join(chain)}{ov_raw}")
    filter_lines.append(
        f"color=c={pad_bg}:s={w}x{h}:r={fps}:d={total_dur:.4f},format=gbrp[ovbg_{ov_idx}]"
    )
    filter_lines.append(
        f"[ovbg_{ov_idx}]{ov_raw}overlay=x={ox}:y={oy}:eof_action=pass,format=gbrp{ov_canv}"
    )
    filter_lines.append(f"{cur_lbl}format=gbrp{base_rgb}")
    if blend_mode != "screen" and opacity < 0.99:
        filter_lines.append(
            f"{base_rgb}{ov_canv}blend=all_mode={blend_mode}:all_opacity={opacity:.4f}:enable='{en}':shortest=1,format=yuv420p{out_lbl}"
        )
    else:
        filter_lines.append(
            f"{base_rgb}{ov_canv}blend=all_mode={blend_mode}:enable='{en}':shortest=1,format=yuv420p{out_lbl}"
        )
    return out_lbl, in_idx


def render_timeline(
    timeline: dict[str, Any],
    out_path: Path,
    *,
    repo_root: Path | None = None,
    ffmpeg_bin: str = FFMPEG_BIN,
    dry_run: bool = False,
    emit_receipt: bool | None = None,
    receipt_path: Path | None = None,
    inspect_frames: bool = False,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    root = (repo_root or _default_repo_root()).resolve()
    canvas = timeline.get("canvas") or {}
    w = int(canvas.get("width", 1080))
    h = int(canvas.get("height", 1920))
    fps = int(canvas.get("fps", 30))
    shots = list(timeline.get("shots") or [])
    if not shots:
        raise ValueError("Timeline must contain at least one shot in 'shots'.")

    input_args: list[str] = []
    filter_lines: list[str] = []
    in_idx = 0
    shot_labels: list[str] = []
    shot_durs: list[float] = []
    shot_paths: list[Path] = []
    shot_lut_paths: list[Path | None] = []
    provenance_raw: list[tuple[str, Path, tuple[float, float], str | None]] = []

    # 1. Decode & normalize every shot
    for si, shot in enumerate(shots):
        asset_path = (root / shot["path"]).resolve()
        if not asset_path.is_file():
            raise FileNotFoundError(f"Shot {si} asset missing: {asset_path}")
        meta = load_sidecar_meta(asset_path)
        mt = meta.get("measured_tech") or {}
        dur = float(shot.get("duration") or mt.get("duration_sec") or 4.0)
        is_img = asset_path.suffix.lower() in IMAGE_EXTS
        lbl = f"[sh_{si}]"

        if is_img:
            input_args.extend(["-i", str(asset_path)])
            src_i = in_idx
            in_idx += 1
            kb_mode = str(shot.get("ken_burns") or "zoom_in")
            kb_amt = float(shot.get("zoom_amount", 0.10))
            kb_str = _ken_burns_filter(w, h, fps, dur, kb_mode, kb_amt)
            filter_lines.append(f"[{src_i}:v]{kb_str},format=yuv420p,settb=1/{fps}{lbl}")
        else:
            trim_s = float(shot.get("trim_start", 0.0))
            src_d = float(mt.get("duration_sec") or 0.0)
            need_loop = bool(shot.get("loop", False) or (src_d > 0 and (src_d - trim_s) < dur))
            if need_loop:
                input_args.extend(["-stream_loop", "-1"])
            if trim_s > 0.0:
                input_args.extend(["-ss", f"{trim_s:.4f}"])
            if asset_path.suffix.lower() in WEBM_EXTS:
                input_args.extend(["-c:v", "libvpx-vp9"])
            input_args.extend(["-i", str(asset_path)])
            src_i = in_idx
            in_idx += 1
            filter_lines.append(
                f"[{src_i}:v]scale={w}:{h}:force_original_aspect_ratio=increase,"
                f"crop={w}:{h},setsar=1,fps={fps},trim=0:{dur:.4f},setpts=PTS-STARTPTS,format=yuv420p,settb=1/{fps}{lbl}"
            )

        if shot.get("lut") and shot["lut"].get("path"):
            lut_lbl = f"[shl_{si}]"
            filter_lines.extend(_apply_lut_chain(lbl, lut_lbl, shot["lut"], root, f"slut{si}", shot_dur=dur))
            lbl = lut_lbl
            shot_lut_paths.append((root / shot["lut"]["path"]).resolve())
        else:
            shot_lut_paths.append(None)

        shot_labels.append(lbl)
        shot_durs.append(dur)
        shot_paths.append(asset_path)

    # 2. Stitch shots via hard-cut / xfade & schedule Screen transition overlays aligned to cut peaks
    cur_lbl = shot_labels[0]
    running_dur = shot_durs[0]
    shot_windows: list[tuple[float, float]] = [(0.0, shot_durs[0])]
    cut_points: list[float] = []
    trans_overlays: list[dict[str, Any]] = []
    extra_audio_events: list[dict[str, Any]] = []

    for si in range(1, len(shots)):
        tr = shots[si - 1].get("transition_out") or shots[si].get("transition_in") or {}
        tr_type = str(tr.get("type") or ("screen_overlay" if tr.get("path") else "cut")).lower()
        nxt_lbl = shot_labels[si]
        nxt_dur = shot_durs[si]

        tr_path_rel = tr.get("path")
        tr_meta = load_sidecar_meta((root / tr_path_rel).resolve()) if tr_path_rel else {}
        tr_comp = tr_meta.get("compositing") or {}
        tr_mt = tr_meta.get("measured_tech") or {}
        if tr_type == "auto" and tr_path_rel:
            tr_type = "luma_matte" if tr_comp.get("mode") == "luma_matte" else "screen_overlay"
        elif tr_type == "screen_overlay" and tr_comp.get("mode") == "luma_matte" and not tr.get("force_screen"):
            tr_type = "luma_matte"

        if tr_type == "luma_matte" and tr_path_rel:
            tr_path = (root / tr_path_rel).resolve()
            if not tr_path.is_file():
                raise FileNotFoundError(f"Transition matte missing: {tr_path}")
            td = min(float(tr.get("duration") or tr_mt.get("duration_sec") or 1.0), running_dur * 0.45, nxt_dur * 0.45)
            offset = max(0.0, running_dur - td)
            input_args.extend(["-i", str(tr_path)])
            m_i = in_idx
            in_idx += 1
            out_s = f"[st_{si}]"
            filter_lines.extend([
                f"{cur_lbl}split=2[lm_ca_{si}][lm_cb_{si}]",
                f"[lm_ca_{si}]trim=0:{offset:.4f},setpts=PTS-STARTPTS[lm_ch_{si}]",
                f"[lm_cb_{si}]trim={offset:.4f}:{running_dur:.4f},setpts=PTS-STARTPTS[lm_ct_{si}]",
                f"{nxt_lbl}split=2[lm_na_{si}][lm_nb_{si}]",
                f"[lm_na_{si}]trim=0:{td:.4f},setpts=PTS-STARTPTS,format=rgba[lm_nh_{si}]",
                f"[lm_nb_{si}]trim={td:.4f}:{nxt_dur:.4f},setpts=PTS-STARTPTS[lm_nt_{si}]",
                f"[{m_i}:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps={fps},trim=0:{td:.4f},setpts=PTS-STARTPTS,format=gray[lm_m_{si}]",
                f"[lm_nh_{si}][lm_m_{si}]alphamerge[lm_nm_{si}]",
                f"[lm_ct_{si}][lm_nm_{si}]overlay=0:0:shortest=1,format=yuv420p[lm_mid_{si}]",
                f"[lm_ch_{si}][lm_mid_{si}][lm_nt_{si}]concat=n=3:v=1:a=0,fps={fps},settb=1/{fps}{out_s}",
            ])
            peak = float(tr_mt.get("visual_cut_peak_sec") or (td * 0.5))
            cut_t = offset + min(td, peak)
            cut_points.append(cut_t)
            if tr.get("use_audio", True) and tr_mt.get("has_audio"):
                extra_audio_events.append({
                    "path": tr_path_rel,
                    "at": cut_t,
                    "align_peak": True,
                    "gain_db": tr.get("audio_gain_db", tr_comp.get("recommended_gain_db", -12.0)),
                })
            provenance_raw.append(("transition_luma_matte", tr_path, (offset, offset + td), "luma_matte"))
            shot_windows.append((offset, offset + nxt_dur))
            cur_lbl = out_s
            running_dur = offset + nxt_dur
        elif tr_type == "xfade":
            td = min(float(tr.get("duration", 0.5)), running_dur * 0.45, nxt_dur * 0.45)
            offset = max(0.0, running_dur - td)
            eff = str(tr.get("xfade_effect", "fade"))
            out_s = f"[st_{si}]"
            filter_lines.append(f"{cur_lbl}{nxt_lbl}xfade=transition={eff}:duration={td:.4f}:offset={offset:.4f},settb=1/{fps}{out_s}")
            cut_points.append(offset + td * 0.5)
            shot_windows.append((offset, offset + nxt_dur))
            cur_lbl = out_s
            running_dur = offset + nxt_dur
        else:
            # Cut or micro-xfade under a Screen transition flash/wipe
            micro = float(tr.get("micro_xfade", 0.12 if tr.get("path") else 0.0))
            if micro > 0.01:
                td = min(micro, running_dur * 0.3, nxt_dur * 0.3)
                offset = max(0.0, running_dur - td)
                out_s = f"[st_{si}]"
                filter_lines.append(f"{cur_lbl}{nxt_lbl}xfade=transition=fade:duration={td:.4f}:offset={offset:.4f},settb=1/{fps}{out_s}")
                cut_t = offset + td * 0.5
                shot_windows.append((offset, offset + nxt_dur))
                running_dur = offset + nxt_dur
            else:
                out_s = f"[st_{si}]"
                filter_lines.append(f"{cur_lbl}{nxt_lbl}concat=n=2:v=1:a=0,fps={fps},settb=1/{fps}{out_s}")
                cut_t = running_dur
                shot_windows.append((running_dur, running_dur + nxt_dur))
                running_dur += nxt_dur
            cut_points.append(cut_t)
            cur_lbl = out_s

            if tr.get("path"):
                tr_path = (root / tr["path"]).resolve()
                meta = load_sidecar_meta(tr_path)
                mt = meta.get("measured_tech") or {}
                comp = meta.get("compositing") or {}
                tr_dur = float(tr.get("duration") or mt.get("duration_sec") or 1.0)
                peak = float(
                    tr.get("cut_peak_sec")
                    if tr.get("cut_peak_sec") is not None
                    else (mt.get("visual_cut_peak_sec") if mt.get("visual_cut_peak_sec") is not None else tr_dur * 0.5)
                )
                ov_start = max(0.0, cut_t - peak)
                trans_overlays.append(
                    {
                        "path": tr["path"],
                        "mode": tr.get("mode") or comp.get("mode") or "screen_blend",
                        "start": ov_start,
                        "duration": tr_dur,
                        "opacity": float(tr.get("opacity", 1.0)),
                        "loop": False,
                    }
                )
                if tr.get("use_audio", True) and mt.get("has_audio"):
                    extra_audio_events.append(
                        {
                            "path": tr["path"],
                            "at": cut_t,
                            "align_peak": True,
                            "gain_db": tr.get("audio_gain_db", comp.get("recommended_gain_db", -12.0)),
                        }
                    )

    total_dur = running_dur
    for si, sp in enumerate(shot_paths):
        win = shot_windows[si]
        provenance_raw.append(("shot", sp, win, "direct_track"))
        if shot_lut_paths[si] is not None:
            provenance_raw.append(("shot_lut", shot_lut_paths[si], win, "lut3d_grade"))

    # 3. Global LUT (pre-overlays default so UI/subtitles stay unshifted)
    global_lut = timeline.get("global_lut")
    if global_lut and global_lut.get("path"):
        provenance_raw.append(("global_lut", (root / global_lut["path"]).resolve(), (0.0, total_dur), "lut3d_grade"))
    if global_lut and global_lut.get("path") and str(global_lut.get("stage", "pre_overlays")) == "pre_overlays":
        gl_lbl = "[v_glut]"
        filter_lines.extend(_apply_lut_chain(cur_lbl, gl_lbl, global_lut, root, "glut", shot_dur=total_dur))
        cur_lbl = gl_lbl

    # 4. Composite overlays + transition screen flashes
    user_overlays = list(timeline.get("overlays") or [])
    all_overlays = user_overlays + trans_overlays
    for oi, ov in enumerate(all_overlays):
        ov_path = (root / ov["path"]).resolve()
        ov_s = max(0.0, float(ov.get("start", 0.0)))
        if ov.get("end") is not None:
            ov_e = min(total_dur, float(ov["end"]))
        elif ov.get("duration") is not None:
            ov_e = min(total_dur, ov_s + float(ov["duration"]))
        else:
            ov_e = total_dur
        ov_role = "overlay" if oi < len(user_overlays) else "transition_overlay"
        provenance_raw.append((ov_role, ov_path, (ov_s, ov_e), str(ov.get("mode") or "auto")))
        cur_lbl, in_idx = _append_overlay_stage(
            cur_lbl=cur_lbl,
            ov=ov,
            ov_idx=oi,
            repo_root=root,
            w=w,
            h=h,
            fps=fps,
            total_dur=total_dur,
            input_args=input_args,
            filter_lines=filter_lines,
            in_idx=in_idx,
        )

    if global_lut and global_lut.get("path") and str(global_lut.get("stage", "pre_overlays")) == "post_overlays":
        gl_lbl = "[v_glut_post]"
        filter_lines.extend(_apply_lut_chain(cur_lbl, gl_lbl, global_lut, root, "glutp", shot_dur=total_dur))
        cur_lbl = gl_lbl

    # 5. Subtitles (.ass native if libass exists, else Pillow RGBA overlay fallback)
    sub_cfg = timeline.get("subtitles")
    tmp_ctx = tempfile.TemporaryDirectory(prefix="ai_edit_sub_")
    try:
        if sub_cfg and (sub_cfg.get("path") or sub_cfg.get("lines")):
            if sub_cfg.get("path"):
                sub_p = resolve_audio_path(sub_cfg["path"], root)
                sub_lines = list(sub_cfg.get("lines") or [])
                if sub_lines:
                    sub_w = (min(float(x.get("start", 0.0)) for x in sub_lines),
                             max(float(x.get("end", total_dur)) for x in sub_lines))
                else:
                    sub_w = (0.0, total_dur)
                provenance_raw.append(("subtitle", sub_p, sub_w, "subtitle_burn_in"))
            use_native = bool(sub_cfg.get("path") and not sub_cfg.get("lines") and ffmpeg_has_filter(ffmpeg_bin, "ass"))
            if use_native:
                esc_ass = _esc_filter_path(resolve_audio_path(sub_cfg["path"], root))
                sub_lbl = "[v_sub_ass]"
                filter_lines.append(f"{cur_lbl}ass='{esc_ass}',format=yuv420p{sub_lbl}")
                cur_lbl = sub_lbl
            else:
                png_items = render_subtitles_to_pngs(sub_cfg, root, w, h, Path(tmp_ctx.name))
                for pi, item in enumerate(png_items):
                    input_args.extend(["-loop", "1", "-framerate", str(fps), "-i", str(item["path"])])
                    s_i = in_idx
                    in_idx += 1
                    nxt_lbl = f"[v_sub_{pi}]"
                    en = f"between(t,{item['start']:.4f},{item['end']:.4f})"
                    filter_lines.append(
                        f"{cur_lbl}[{s_i}:v]overlay=0:0:enable='{en}':shortest=1,format=yuv420p{nxt_lbl}"
                    )
                    cur_lbl = nxt_lbl

        # Finalize video stream with clean fade-in/out & BT.709 TV range metadata
        v_fx = timeline.get("video_master") or {}
        fin_chain = [f"trim=0:{total_dur:.4f}", "setpts=PTS-STARTPTS"]
        if float(v_fx.get("fade_in", 0.0)) > 0.0:
            fin_chain.append(f"fade=t=in:st=0:d={float(v_fx['fade_in']):.3f}")
        if float(v_fx.get("fade_out", 0.0)) > 0.0:
            fd = float(v_fx["fade_out"])
            fin_chain.append(f"fade=t=out:st={max(0.0, total_dur-fd):.3f}:d={fd:.3f}")
        fin_chain.append("format=yuv420p")
        filter_lines.append(f"{cur_lbl}{','.join(fin_chain)}[v_out]")

        # 6. 4-track audio graph + EBU R128 mastering
        a_in, a_flt, a_out, in_idx = build_audio_filtergraph(
            audio_cfg=timeline.get("audio") or {},
            repo_root=root,
            total_duration=total_dur,
            cut_points=cut_points,
            extra_audio_events=extra_audio_events,
            next_input_idx=in_idx,
        )
        input_args.extend(a_in)
        filter_lines.extend(a_flt)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        graph_text = ";\n".join(filter_lines)

        cmd = [
            ffmpeg_bin,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            *input_args,
            "-filter_complex",
            graph_text,
            "-map",
            "[v_out]",
            "-map",
            a_out,
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-level:v",
            "4.1",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            str(int(v_fx.get("crf", 18))),
            "-preset",
            str(v_fx.get("preset", "medium")),
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_range",
            "tv",
            "-r",
            str(fps),
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-t",
            f"{total_dur:.4f}",
            str(out_path),
        ]

        if not dry_run:
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.returncode != 0:
                raise RuntimeError(f"FFmpeg render failed (rc={proc.returncode}):\n{proc.stderr}\nGraph:\n{graph_text}")
    finally:
        tmp_ctx.cleanup()

    # Record audio provenance items
    audio_cfg = timeline.get("audio") or {}
    for vo in normalize_voiceover_specs(audio_cfg.get("voiceover")):
        if not vo.get("path"):
            continue
        vs = max(0.0, float(vo.get("start", 0.0)))
        if vs < total_dur - 0.02:
            ve = min(total_dur, vs + float(vo["duration"])) if vo.get("duration") is not None else total_dur
            provenance_raw.append(("audio_voiceover", resolve_audio_path(vo["path"], root), (vs, ve), "audio_bus"))
            if vo.get("room_ir"):
                provenance_raw.append(
                    ("audio_voiceover_room_ir", resolve_audio_path(vo["room_ir"], root), (vs, ve), "convolution_ir_wav")
                )
    for role, bed in (
        ("audio_bgm", audio_cfg.get("bgm") or audio_cfg.get("music")),
        ("audio_ambience", audio_cfg.get("ambience")),
        ("audio_rhythm", audio_cfg.get("rhythm") or audio_cfg.get("drums")),
    ):
        if bed and bed.get("path"):
            bs = max(0.0, float(bed.get("start", 0.0)))
            be = min(total_dur, bs + float(bed.get("duration") or total_dur))
            provenance_raw.append((role, (root / bed["path"]).resolve(), (bs, be), "audio_bus"))
    for role, ev_list in (("audio_sfx", list(audio_cfg.get("sfx") or [])), ("transition_audio", extra_audio_events)):
        for ev in ev_list:
            if not ev or not ev.get("path"):
                continue
            ap = (root / ev["path"]).resolve()
            at_s = resolve_at_time(ev.get("at", 0.0), cut_points)
            mt = (load_sidecar_meta(ap).get("measured_tech") or {})
            st = max(0.0, at_s - float(mt.get("sync_peak_sec") or 0.0) if ev.get("align_peak", True) else at_s)
            if st < total_dur - 0.02:
                en = min(total_dur, st + float(ev.get("duration") or mt.get("duration_sec") or (total_dur - st)))
                provenance_raw.append((role, ap, (st, en), "audio_bus"))

    # Emit render provenance receipt when dry_run=False (default on unless inside 01_..50_)
    should_emit_receipt = False
    if not dry_run:
        if emit_receipt is None:
            should_emit_receipt = not _is_inside_numbered_category(out_path, root)
        else:
            should_emit_receipt = bool(emit_receipt)

    written_receipt_path: str | None = None
    receipt_data: dict[str, Any] | None = None
    if not dry_run and (should_emit_receipt or inspect_frames):
        assets_used = [
            _build_asset_provenance_record(role, ap, root, win, emode)
            for role, ap, win, emode in provenance_raw
        ]
        tl_canon = json.dumps(timeline, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        receipt_data = {
            "schema_version": "1.0",
            "rendered_at_utc": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "recipe_id": str(timeline.get("recipe_id") or out_path.stem),
            "timeline_sha256": hashlib.sha256(tl_canon).hexdigest(),
            "output_path": str(out_path.resolve()),
            "output_sha256": _sha256_file(out_path),
            "output_size_bytes": out_path.stat().st_size,
            "canvas": {
                "width": w,
                "height": h,
                "fps": fps,
                "aspect_ratio": canvas.get("aspect_ratio") or (f"{w}:{h}"),
            },
            "duration_sec": round(total_dur, 3),
            "cut_points_sec": [round(c, 3) for c in cut_points],
            "assets_used": assets_used,
            "ffmpeg_cmd": cmd,
        }
        if should_emit_receipt:
            target_rec = Path(receipt_path).expanduser().resolve() if receipt_path else Path(f"{out_path}.receipt.json")
            target_rec.parent.mkdir(parents=True, exist_ok=True)
            target_rec.write_text(json.dumps(receipt_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            written_receipt_path = str(target_rec)

    result: dict[str, Any] = {
        "status": "dry_run" if dry_run else "ok",
        "out_path": str(out_path),
        "width": w,
        "height": h,
        "fps": fps,
        "duration_sec": round(total_dur, 3),
        "cut_points_sec": [round(c, 3) for c in cut_points],
        "shots_count": len(shots),
        "overlays_count": len(all_overlays),
        "receipt_path": written_receipt_path,
        "elapsed_sec": round(time.perf_counter() - t0, 2),
    }
    if inspect_frames and not dry_run:
        result["visual_inspection"] = _run_visual_inspection(out_path, timeline, receipt_data, root, ffmpeg_bin)
        result["elapsed_sec"] = round(time.perf_counter() - t0, 2)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Declarative JSON-to-MP4 AI Auto-Edit Engine")
    parser.add_argument("timeline", nargs="?", default=None, help="Path to .edit.json timeline file")
    parser.add_argument("--timeline", dest="timeline_opt", default=None, help="Optional named path to .edit.json")
    parser.add_argument("--out", required=True, help="Output MP4 path")
    parser.add_argument("--root", default=None, help="Repository root containing 01_..50_ assets")
    parser.add_argument("--ffmpeg", default=FFMPEG_BIN, help="Path to ffmpeg binary")
    parser.add_argument("--dry-run", action="store_true", help="Validate assets & build graph without encoding")
    parser.add_argument("--no-receipt", action="store_true", help="Disable writing <out>.receipt.json provenance file")
    parser.add_argument("--receipt-out", default=None, help="Custom output path for provenance receipt JSON")
    parser.add_argument("--inspect-frames", action="store_true", help="Run visual frame inspector after rendering")
    args = parser.parse_args(argv)

    tl_arg = args.timeline_opt or args.timeline
    if not tl_arg:
        parser.error("A timeline .edit.json path is required (positional or --timeline).")
    tl_path = Path(tl_arg).resolve()
    with tl_path.open("r", encoding="utf-8") as fh:
        timeline = json.load(fh)

    emit_flag: bool | None = False if args.no_receipt else (True if args.receipt_out else None)
    res = render_timeline(
        timeline,
        Path(args.out).resolve(),
        repo_root=Path(args.root).resolve() if args.root else None,
        ffmpeg_bin=args.ffmpeg,
        dry_run=args.dry_run,
        emit_receipt=emit_flag,
        receipt_path=Path(args.receipt_out).resolve() if args.receipt_out else None,
        inspect_frames=args.inspect_frames,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
