#!/usr/bin/env python3
"""Multi-NLE Lossless Project Exporter for Declarative `.edit.json` Timelines.

Hydrates sibling `<asset>.meta.json` sidecars with zero `ffprobe` overhead (falling
back to `ffprobe` only for external unindexed files) and exports any `.edit.json`
timeline into three editable, multi-track NLE formats:
  1. Jianying Pro / CapCut Local Draft (`draft_content.json` + `draft_meta_info.json`)
  2. Final Cut Pro / DaVinci Resolve / Premiere FCPXML 1.10 (`<recipe_id>.fcpxml`)
  3. Pixar OpenTimelineIO Pure-JSON (`<recipe_id>.otio`, `Timeline.1` / `Clip.2`)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path
from typing import Any
from urllib.parse import quote

sys.dont_write_bytecode = True

ENGINE_DIR = Path(__file__).resolve().parent
US = 1_000_000  # Microsecond timebase for Jianying / CapCut
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".svg"}
AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".aif", ".aiff"}
WEBM_EXTS = {".webm"}
FFPROBE_BIN = (
    "/opt/homebrew/bin/ffprobe"
    if Path("/opt/homebrew/bin/ffprobe").exists()
    else (shutil.which("ffprobe") or "ffprobe")
)


def _default_repo_root() -> Path:
    env_root = os.environ.get("AI_VIDEO_VAULT_ROOT")
    if env_root:
        return Path(env_root).expanduser().resolve()
    if (ENGINE_DIR / "ai_catalog_index.jsonl").exists():
        return ENGINE_DIR
    return ENGINE_DIR.parent


def _uid() -> str:
    return str(uuid.uuid4()).upper()


def _sec_to_us(sec: float) -> int:
    return max(0, int(round(float(sec) * US)))


def _db_to_lin(gain_db: float) -> float:
    return round(10.0 ** (float(gain_db) / 20.0), 6)


def _file_url(path: Path) -> str:
    return "file://" + quote(str(path.resolve()), safe="/:")


def _blend_from_compositing(mode: str) -> str:
    m = (mode or "normal").lower()
    if "screen" in m or m == "add_blend":
        return "screen"
    if "overlay" in m:
        return "overlay"
    if "multiply" in m:
        return "multiply"
    return "normal"


def _fcpxml_blend(mode: str) -> str:
    m = (mode or "normal").lower()
    if m == "add_blend":
        return "add"
    if "screen" in m:
        return "screen"
    if "overlay" in m:
        return "overlay"
    if "multiply" in m:
        return "multiply"
    return "normal"


class AssetHydrator:
    """Zero-FFprobe sidecar hydrator with cached external-file ffprobe fallback."""

    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root.resolve()
        self._cache: dict[Path, dict[str, Any]] = {}
        self.ffprobe_fallbacks: int = 0

    def resolve_path(self, raw_path: str | Path) -> Path:
        p = Path(raw_path)
        return p.resolve() if p.is_absolute() else (self.repo_root / p).resolve()

    def _probe_external(self, path: Path) -> dict[str, Any]:
        self.ffprobe_fallbacks += 1
        info: dict[str, Any] = {"width": 0, "height": 0, "fps": 0.0, "duration_sec": 0.0, "has_audio": False}
        try:
            proc = subprocess.run(
                [FFPROBE_BIN, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(proc.stdout)
            info["duration_sec"] = float((data.get("format") or {}).get("duration") or 0.0)
            for st in data.get("streams") or []:
                ct = st.get("codec_type")
                if ct == "video" and not info["width"]:
                    info["width"] = int(st.get("width") or 0)
                    info["height"] = int(st.get("height") or 0)
                    rfr = str(st.get("r_frame_rate") or "0/1")
                    if "/" in rfr:
                        num, den = rfr.split("/", 1)
                        if float(den) > 0:
                            info["fps"] = float(num) / float(den)
                elif ct == "audio":
                    info["has_audio"] = True
                    info["sample_rate"] = int(st.get("sample_rate") or 48000)
                    info["channels"] = int(st.get("channels") or 2)
        except Exception:
            pass
        return info

    def hydrate(self, raw_path: str | Path) -> dict[str, Any]:
        path = self.resolve_path(raw_path)
        if path in self._cache:
            return self._cache[path]

        ext = path.suffix.lower()
        is_img = ext in IMAGE_EXTS
        is_audio = ext in AUDIO_EXTS
        meta_path = Path(f"{path}.meta.json")
        meta: dict[str, Any] = {}
        from_sidecar = False

        if meta_path.is_file():
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                from_sidecar = True
            except Exception:
                meta = {}

        mt = meta.get("measured_tech") or {}
        comp = meta.get("compositing") or {}

        if not from_sidecar and path.is_file() and ext not in {".cube", ".ass", ".srt", ".json", ".md"}:
            if is_img:
                try:
                    from PIL import Image
                    with Image.open(path) as im:
                        mt = {"width": im.width, "height": im.height, "duration_sec": 0.0}
                except Exception:
                    mt = self._probe_external(path)
            else:
                mt = self._probe_external(path)

        width = int(mt.get("width") or 0)
        height = int(mt.get("height") or 0)
        fps = float(mt.get("fps") or 0.0)
        duration_sec = float(mt.get("duration_sec") or 0.0)
        has_audio = bool(mt.get("has_audio", is_audio))
        has_video = not is_audio and ext not in {".cube", ".ass", ".srt"}
        sample_rate = int(mt.get("sample_rate") or mt.get("audio_sample_rate") or 48000)
        channels = int(mt.get("channels") or mt.get("audio_channels") or 2)

        record = {
            "raw_path": str(raw_path),
            "path": path,
            "name": path.name,
            "ext": ext,
            "is_image": is_img,
            "is_audio": is_audio,
            "is_webm": ext in WEBM_EXTS,
            "has_video": has_video,
            "has_audio": has_audio,
            "from_sidecar": from_sidecar,
            "asset_id": meta.get("asset_id"),
            "width": width,
            "height": height,
            "fps": fps,
            "duration_sec": duration_sec,
            "visual_cut_peak_sec": mt.get("visual_cut_peak_sec"),
            "sync_peak_sec": float(mt.get("sync_peak_sec") or 0.0),
            "recommended_intensity": mt.get("recommended_intensity"),
            "sample_rate": sample_rate,
            "channels": channels,
            "compositing_mode": comp.get("mode"),
            "has_alpha": bool(comp.get("has_alpha", mt.get("has_alpha", False))),
            "loopable": bool(comp.get("loopable", False)),
            "recommended_gain_db": comp.get("recommended_gain_db"),
        }
        self._cache[path] = record
        return record


# ---- Subtitle (.ass / .srt) Parsing ----

def _ass_time_to_sec(ts: str) -> float:
    parts = ts.strip().split(":")
    if len(parts) != 3:
        return 0.0
    return int(parts[0]) * 3600.0 + int(parts[1]) * 60.0 + float(parts[2])


def _srt_time_to_sec(ts: str) -> float:
    s = ts.strip().replace(",", ".")
    return _ass_time_to_sec(s)


def _ass_color_to_rgba(color_str: str, fallback: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    s = color_str.strip().upper().replace("&H", "").rstrip("&")
    if len(s) == 6:
        return (int(s[4:6], 16), int(s[2:4], 16), int(s[0:2], 16), 255)
    if len(s) == 8:
        return (int(s[6:8], 16), int(s[4:6], 16), int(s[2:4], 16), 255 - int(s[0:2], 16))
    return fallback


def _rgba_hex(rgba: tuple[int, int, int, int]) -> str:
    return f"#{rgba[0]:02X}{rgba[1]:02X}{rgba[2]:02X}"


def parse_ass_file(ass_path: Path) -> dict[str, Any]:
    info: dict[str, Any] = {"play_res_x": 1080, "play_res_y": 1920, "styles": {}, "events": []}
    if not ass_path.is_file():
        return info
    section = ""
    style_fmt: list[str] = []
    event_fmt: list[str] = []
    for raw in ass_path.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith(";"):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line.lower()
            continue
        if section == "[script info]" and ":" in line:
            k, v = line.split(":", 1)
            kl = k.strip().lower()
            if kl == "playresx":
                info["play_res_x"] = int(float(v.strip()))
            elif kl == "playresy":
                info["play_res_y"] = int(float(v.strip()))
        elif section == "[v4+ styles]":
            if line.lower().startswith("format:"):
                style_fmt = [x.strip().lower() for x in line.split(":", 1)[1].split(",")]
            elif line.lower().startswith("style:"):
                vals = [x.strip() for x in line.split(":", 1)[1].split(",")]
                row = dict(zip(style_fmt, vals))
                info["styles"][row.get("name", "Default")] = row
        elif section == "[events]":
            if line.lower().startswith("format:"):
                event_fmt = [x.strip().lower() for x in line.split(":", 1)[1].split(",")]
            elif line.lower().startswith("dialogue:"):
                payload = line.split(":", 1)[1].strip()
                vals = payload.split(",", maxsplit=max(0, len(event_fmt) - 1))
                row = dict(zip(event_fmt, vals))
                text = re.sub(r"\{[^}]*\}", "", row.get("text", "")).replace("\\N", "\n").replace("\\n", "\n").strip()
                if text:
                    info["events"].append({
                        "start": _ass_time_to_sec(row.get("start", "0:00:00.00")),
                        "end": _ass_time_to_sec(row.get("end", "0:00:03.00")),
                        "style": row.get("style", "Main"),
                        "text": text,
                    })
    return info


def parse_srt_file(srt_path: Path) -> list[dict[str, Any]]:
    if not srt_path.is_file():
        return []
    blocks = re.split(r"\r?\n\r?\n+", srt_path.read_text(encoding="utf-8-sig", errors="ignore").strip())
    events: list[dict[str, Any]] = []
    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        t_idx = next((i for i, ln in enumerate(lines) if "-->" in ln), -1)
        if t_idx < 0 or t_idx + 1 >= len(lines):
            continue
        s_str, e_str = lines[t_idx].split("-->", 1)
        text = "\n".join(lines[t_idx + 1 :]).strip()
        if text:
            events.append({"start": _srt_time_to_sec(s_str), "end": _srt_time_to_sec(e_str), "style": "Main", "text": text})
    return events


# ---- Motion, Ducking, Lane Packing & Timeline IR ----

def _ken_burns_spec(mode: str, amt: float) -> dict[str, Any] | None:
    m = (mode or "zoom_in").lower()
    a = max(0.0, float(amt))
    if m == "static" or a <= 1e-5:
        return None
    half = round(a * 0.5, 4)
    s1 = round(1.0 + a, 4)
    if m == "zoom_out":
        st, en = {"scale": s1, "x": 0.0, "y": 0.0}, {"scale": 1.0, "x": 0.0, "y": 0.0}
    elif m == "pan_right":
        st, en = {"scale": s1, "x": half, "y": 0.0}, {"scale": s1, "x": -half, "y": 0.0}
    elif m == "pan_left":
        st, en = {"scale": s1, "x": -half, "y": 0.0}, {"scale": s1, "x": half, "y": 0.0}
    elif m == "pan_down":
        st, en = {"scale": s1, "x": 0.0, "y": half}, {"scale": s1, "x": 0.0, "y": -half}
    elif m == "pan_up":
        st, en = {"scale": s1, "x": 0.0, "y": -half}, {"scale": s1, "x": 0.0, "y": half}
    else:
        st, en = {"scale": 1.0, "x": 0.0, "y": 0.0}, {"scale": s1, "x": 0.0, "y": 0.0}
    return {"mode": m, "zoom_amount": a, "start": st, "end": en}


def _build_duck_keyframes(
    base_gain_db: float,
    duck_windows: list[dict[str, Any]],
    seg_start: float,
    seg_end: float,
) -> list[dict[str, Any]]:
    if not duck_windows:
        return []
    pts: dict[float, float] = {}
    for win in duck_windows:
        s = float(win.get("start", 0.0))
        e = float(win.get("end", s + 1.0))
        duck_db = float(win.get("duck_db", -6.0))
        ramp = max(0.05, float(win.get("ramp_sec", 0.25)))
        s0, e1 = max(0.0, s - ramp), e + ramp
        if e1 < seg_start or s0 > seg_end:
            continue
        ducked = base_gain_db + duck_db
        for t_val, db_val in ((s0, base_gain_db), (s, ducked), (e, ducked), (e1, base_gain_db)):
            tc = round(max(seg_start, min(seg_end, t_val)), 4)
            pts[tc] = min(pts[tc], db_val) if tc in pts else db_val
    if not pts:
        return []
    pts.setdefault(round(seg_start, 4), base_gain_db)
    pts.setdefault(round(seg_end, 4), base_gain_db)
    return [
        {
            "t_timeline": t,
            "t_local": round(max(0.0, t - seg_start), 4),
            "gain_db": round(db, 3),
            "gain_linear": _db_to_lin(db),
        }
        for t, db in sorted(pts.items())
    ]


def _resolve_at_time(at_val: Any, cut_points: list[float], total_dur: float) -> float:
    if isinstance(at_val, (int, float)):
        return max(0.0, float(at_val))
    s = str(at_val).strip().lower()
    if s.startswith("cut:"):
        idx = int(s.split(":", 1)[1]) - 1
        return max(0.0, cut_points[idx]) if 0 <= idx < len(cut_points) else 0.0
    if s == "end":
        return cut_points[-1] if cut_points else total_dur
    return max(0.0, float(s))


def _tile_clip(
    tl_start: float,
    dur: float,
    trim_start: float,
    src_dur: float,
    want_loop: bool,
    is_img: bool,
) -> list[tuple[float, float, float]]:
    if is_img or src_dur <= 0.0:
        return [(tl_start, dur, trim_start)]
    avail = max(0.05, src_dur - trim_start)
    if not want_loop or dur <= avail + 1e-4:
        return [(tl_start, min(dur, avail) if not want_loop else dur, trim_start)]
    tiles: list[tuple[float, float, float]] = []
    rem, cur, src_off = dur, tl_start, trim_start
    while rem > 1e-3:
        chunk = min(rem, max(0.05, src_dur - src_off))
        tiles.append((cur, chunk, src_off))
        cur += chunk
        rem -= chunk
        src_off = 0.0
    return tiles


def _pack_zorder_lanes(items: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    """Pack timed overlays into minimal non-overlapping lanes preserving strict z-order."""
    lanes: list[list[dict[str, Any]]] = []
    lane_ends: list[float] = []
    for item in items:
        s, e = item["start"], item["end"]
        idx = len(lanes)
        while idx > 0 and lane_ends[idx - 1] <= s + 1e-4:
            idx -= 1
        if idx == len(lanes):
            lanes.append([item])
            lane_ends.append(e)
        else:
            lanes[idx].append(item)
            lane_ends[idx] = max(lane_ends[idx], e)
    return lanes


def _pack_nonoverlap_lanes(items: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    lanes: list[list[dict[str, Any]]] = []
    lane_ends: list[float] = []
    for item in sorted(items, key=lambda x: (x["start"], x["end"])):
        placed = False
        for i, lend in enumerate(lane_ends):
            if lend <= item["start"] + 1e-4:
                lanes[i].append(item)
                lane_ends[i] = item["end"]
                placed = True
                break
        if not placed:
            lanes.append([item])
            lane_ends.append(item["end"])
    return lanes


def resolve_timeline_ir(timeline: dict[str, Any], repo_root: Path) -> dict[str, Any]:
    """Hydrate all assets from sidecars and build a lossless NLE Intermediate Representation."""
    hydrator = AssetHydrator(repo_root)
    canvas = timeline.get("canvas") or {}
    w = int(canvas.get("width", 1080))
    h = int(canvas.get("height", 1920))
    fps = int(canvas.get("fps", 30))
    aspect = str(canvas.get("aspect_ratio") or ("9:16" if h > w else "16:9"))
    recipe_id = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(timeline.get("recipe_id") or "ai_edit_timeline")).strip("_") or "ai_edit_timeline"

    raw_shots = list(timeline.get("shots") or [])
    if not raw_shots:
        raise ValueError("Timeline must contain at least one shot in 'shots'.")

    # 1. Hydrate shots & compute exact cut points matching ai_timeline_renderer.py
    shots: list[dict[str, Any]] = []
    for si, sh in enumerate(raw_shots):
        media = hydrator.hydrate(sh["path"])
        dur = max(1.0 / fps, float(sh.get("duration") or media["duration_sec"] or 4.0))
        trim_s = max(0.0, float(sh.get("trim_start", 0.0)))
        kb = _ken_burns_spec(str(sh.get("ken_burns") or "zoom_in"), float(sh.get("zoom_amount", 0.10))) if (media["is_image"] or sh.get("ken_burns")) else None
        shot_lut = None
        if sh.get("lut") and sh["lut"].get("path"):
            lm = hydrator.hydrate(sh["lut"]["path"])
            inten = float(sh["lut"].get("intensity") if sh["lut"].get("intensity") is not None else (lm["recommended_intensity"] or 0.75))
            shot_lut = {"media": lm, "intensity": max(0.0, min(1.0, inten)), "stage": str(sh["lut"].get("stage", "shot"))}
        shots.append({
            "id": str(sh.get("id") or f"shot_{si + 1}"),
            "media": media,
            "nominal_dur": dur,
            "trim_start": trim_s,
            "source_start": trim_s,
            "loop": bool(sh.get("loop", False)),
            "ken_burns": kb,
            "lut": shot_lut,
            "start": 0.0,
            "end": dur,
            "duration": dur,
            "transition_after": None,
        })

    running_dur = shots[0]["nominal_dur"]
    cut_points: list[float] = []
    trans_overlays_raw: list[dict[str, Any]] = []
    extra_audio_events: list[dict[str, Any]] = []

    for si in range(1, len(shots)):
        prev_raw, cur_raw = raw_shots[si - 1], raw_shots[si]
        tr = prev_raw.get("transition_out") or cur_raw.get("transition_in") or {}
        tr_type = str(tr.get("type") or ("screen_overlay" if tr.get("path") else "cut")).lower()
        nxt_dur = shots[si]["nominal_dur"]
        tr_path_rel = tr.get("path")
        tr_media = hydrator.hydrate(tr_path_rel) if tr_path_rel else None

        if tr_type == "auto" and tr_media:
            tr_type = "luma_matte" if tr_media["compositing_mode"] == "luma_matte" else "screen_overlay"
        elif tr_type == "screen_overlay" and tr_media and tr_media["compositing_mode"] == "luma_matte" and not tr.get("force_screen"):
            tr_type = "luma_matte"

        if tr_type == "luma_matte" and tr_media:
            td = min(float(tr.get("duration") or tr_media["duration_sec"] or 1.0), running_dur * 0.45, nxt_dur * 0.45)
            offset = max(0.0, running_dur - td)
            peak = float(tr.get("cut_peak_sec") if tr.get("cut_peak_sec") is not None else (tr_media["visual_cut_peak_sec"] or td * 0.5))
            cut_t = offset + min(td, peak)
            shots[si - 1]["end"] = cut_t
            shots[si]["start"] = cut_t
            if not shots[si]["media"]["is_image"]:
                shots[si]["source_start"] = shots[si]["trim_start"] + max(0.0, cut_t - offset)
            shots[si]["end"] = offset + nxt_dur
            shots[si - 1]["transition_after"] = {"type": "luma_matte", "duration": td, "effect": "luma_matte", "path": str(tr_media["path"])}
            trans_overlays_raw.append({
                "media": tr_media,
                "compositing_mode": "luma_matte",
                "blend_mode": "normal",
                "fcpxml_blend": "normal",
                "start": offset,
                "end": offset + td,
                "duration": td,
                "opacity": float(tr.get("opacity", 1.0)),
                "x": 0, "y": 0, "width": w, "height": h, "scale_mode": "cover",
                "clip_scale": {"x": 1.0, "y": 1.0}, "clip_transform": {"x": 0.0, "y": 0.0},
                "loop": False, "cut_t": cut_t, "visual_cut_peak_sec": peak,
            })
            if tr.get("use_audio", True) and tr_media["has_audio"]:
                extra_audio_events.append({
                    "path": tr_path_rel, "at": cut_t, "align_peak": True,
                    "gain_db": tr.get("audio_gain_db", tr_media["recommended_gain_db"] if tr_media["recommended_gain_db"] is not None else -12.0),
                })
            running_dur = offset + nxt_dur
        elif tr_type == "xfade":
            td = min(float(tr.get("duration", 0.5)), running_dur * 0.45, nxt_dur * 0.45)
            offset = max(0.0, running_dur - td)
            cut_t = offset + td * 0.5
            shots[si - 1]["end"] = cut_t
            shots[si]["start"] = cut_t
            if not shots[si]["media"]["is_image"]:
                shots[si]["source_start"] = shots[si]["trim_start"] + max(0.0, cut_t - offset)
            shots[si]["end"] = offset + nxt_dur
            shots[si - 1]["transition_after"] = {"type": "xfade", "duration": td, "effect": str(tr.get("xfade_effect", "fade"))}
            running_dur = offset + nxt_dur
        else:
            micro = float(tr.get("micro_xfade", 0.12 if tr_media else 0.0))
            if micro > 0.01:
                td = min(micro, running_dur * 0.3, nxt_dur * 0.3)
                offset = max(0.0, running_dur - td)
                cut_t = offset + td * 0.5
                shots[si - 1]["end"] = cut_t
                shots[si]["start"] = cut_t
                if not shots[si]["media"]["is_image"]:
                    shots[si]["source_start"] = shots[si]["trim_start"] + max(0.0, cut_t - offset)
                shots[si]["end"] = offset + nxt_dur
                shots[si - 1]["transition_after"] = {"type": "micro_xfade", "duration": td, "effect": "fade"}
                running_dur = offset + nxt_dur
            else:
                cut_t = running_dur
                shots[si - 1]["end"] = cut_t
                shots[si]["start"] = cut_t
                shots[si]["end"] = cut_t + nxt_dur
                running_dur += nxt_dur

            if tr_media:
                tr_dur = float(tr.get("duration") or tr_media["duration_sec"] or 1.0)
                peak = float(
                    tr.get("cut_peak_sec")
                    if tr.get("cut_peak_sec") is not None
                    else (tr_media["visual_cut_peak_sec"] if tr_media["visual_cut_peak_sec"] is not None else tr_dur * 0.5)
                )
                ov_start = max(0.0, cut_t - peak)
                comp_mode = str(tr.get("mode") or tr_media["compositing_mode"] or ("alpha_over" if tr_media["is_webm"] else "screen_blend")).lower()
                trans_overlays_raw.append({
                    "media": tr_media,
                    "compositing_mode": comp_mode,
                    "blend_mode": _blend_from_compositing(comp_mode),
                    "fcpxml_blend": _fcpxml_blend(comp_mode),
                    "start": ov_start,
                    "end": min(running_dur + 2.0, ov_start + tr_dur),
                    "duration": tr_dur,
                    "opacity": max(0.0, min(1.0, float(tr.get("opacity", 1.0)))),
                    "x": 0, "y": 0, "width": w, "height": h, "scale_mode": "cover",
                    "clip_scale": {"x": 1.0, "y": 1.0}, "clip_transform": {"x": 0.0, "y": 0.0},
                    "loop": False, "cut_t": cut_t, "visual_cut_peak_sec": peak,
                })
                if tr.get("use_audio", True) and tr_media["has_audio"]:
                    extra_audio_events.append({
                        "path": tr_path_rel, "at": cut_t, "align_peak": True,
                        "gain_db": tr.get("audio_gain_db", tr_media["recommended_gain_db"] if tr_media["recommended_gain_db"] is not None else -12.0),
                    })
        cut_points.append(cut_t)

    total_dur = max(1.0 / fps, running_dur)
    for sh in shots:
        sh["end"] = min(total_dur, sh["end"])
        sh["duration"] = max(1.0 / fps, sh["end"] - sh["start"])

    # 2. Color LUTs (global + per-shot)
    luts: list[dict[str, Any]] = []
    gl = timeline.get("global_lut")
    global_lut_rec = None
    if gl and gl.get("path"):
        lm = hydrator.hydrate(gl["path"])
        inten = float(gl.get("intensity") if gl.get("intensity") is not None else (lm["recommended_intensity"] or 0.75))
        global_lut_rec = {
            "scope": "global", "media": lm, "intensity": max(0.0, min(1.0, inten)),
            "stage": str(gl.get("stage", "pre_overlays")), "start": 0.0, "end": total_dur, "duration": total_dur,
        }
        luts.append(global_lut_rec)
    for sh in shots:
        if sh["lut"]:
            luts.append({
                "scope": sh["id"], "media": sh["lut"]["media"], "intensity": sh["lut"]["intensity"],
                "stage": "shot", "start": sh["start"], "end": sh["end"], "duration": sh["duration"],
            })

    # 3. Timed Overlays -> z-order lanes + clean tiling for looped videos
    ov_items: list[dict[str, Any]] = []
    for ov in list(timeline.get("overlays") or []):
        if not ov or not ov.get("path"):
            continue
        media = hydrator.hydrate(ov["path"])
        mode = str(ov.get("mode") or "auto").lower()
        if mode == "auto":
            mode = str(media["compositing_mode"] or ("alpha_over" if (media["is_webm"] or media["has_alpha"] or media["is_image"]) else "screen_blend")).lower()
        start = max(0.0, float(ov.get("start", 0.0)))
        want_loop = bool(ov.get("loop", media["is_image"] or media["loopable"]))
        if ov.get("end") is not None:
            end = min(total_dur, float(ov["end"]))
        elif ov.get("duration") is not None:
            end = min(total_dur, start + float(ov["duration"]))
        else:
            src_d = media["duration_sec"]
            end = min(total_dur, start + src_d) if (src_d > 0 and not want_loop) else total_dur
        if end <= start + 0.02:
            continue
        ow, oh = int(ov.get("width") or w), int(ov.get("height") or h)
        ox, oy = int(ov.get("x", 0)), int(ov.get("y", 0))
        sx, sy = round(ow / max(1, w), 5), round(oh / max(1, h), 5)
        tx = round(((ox + ow / 2.0) - w / 2.0) / max(1.0, w / 2.0), 5)
        ty = round(-((oy + oh / 2.0) - h / 2.0) / max(1.0, h / 2.0), 5)
        ov_items.append({
            "media": media, "compositing_mode": mode, "blend_mode": _blend_from_compositing(mode),
            "fcpxml_blend": _fcpxml_blend(mode), "start": start, "end": end, "duration": end - start,
            "opacity": max(0.0, min(1.0, float(ov.get("opacity", 1.0)))),
            "x": ox, "y": oy, "width": ow, "height": oh,
            "scale_mode": str(ov.get("scale_mode", "cover" if (ow == w and oh == h) else "contain")),
            "clip_scale": {"x": sx, "y": sy}, "clip_transform": {"x": tx, "y": ty}, "loop": want_loop,
        })

    def _expand_lanes(packed: list[list[dict[str, Any]]]) -> list[list[dict[str, Any]]]:
        out_lanes: list[list[dict[str, Any]]] = []
        for lane in packed:
            segs: list[dict[str, Any]] = []
            for item in lane:
                m = item["media"]
                for t_s, t_d, src_s in _tile_clip(item["start"], item["duration"], 0.0, m["duration_sec"], item["loop"], m["is_image"]):
                    seg = dict(item)
                    seg.update({"start": t_s, "end": t_s + t_d, "duration": t_d, "source_start": src_s})
                    segs.append(seg)
            if segs:
                out_lanes.append(segs)
        return out_lanes

    overlay_lanes = _expand_lanes(_pack_zorder_lanes(ov_items))
    for tr_ov in trans_overlays_raw:
        tr_ov["end"] = min(total_dur, tr_ov["end"])
        tr_ov["duration"] = max(1.0 / fps, tr_ov["end"] - tr_ov["start"])
    transition_lanes = _expand_lanes(_pack_nonoverlap_lanes(trans_overlays_raw))

    # 4. Subtitles (inline lines or .ass/.srt events + [V4+ Styles])
    sub_cfg = timeline.get("subtitles") or {}
    ass_path: Path | None = None
    ass_info: dict[str, Any] = {"play_res_x": w, "play_res_y": h, "styles": {}, "events": []}
    if sub_cfg.get("path"):
        ass_path = hydrator.resolve_path(sub_cfg["path"])
        if ass_path.suffix.lower() == ".srt":
            ass_info["events"] = parse_srt_file(ass_path)
        else:
            ass_info = parse_ass_file(ass_path)
    raw_cues = list(sub_cfg.get("lines") or []) if sub_cfg.get("lines") else list(ass_info["events"])
    styles = ass_info["styles"]
    default_st = next(iter(styles.values()), {})
    scale_y = h / max(1, int(ass_info["play_res_y"]))
    sub_cues: list[dict[str, Any]] = []
    for ev in raw_cues:
        txt = str(ev.get("text", "")).strip()
        if not txt:
            continue
        s = max(0.0, float(ev.get("start", 0.0)))
        e = min(total_dur, float(ev.get("end", s + 3.0)))
        if e <= s + 0.02:
            continue
        st_name = str(ev.get("style", "Main"))
        st = styles.get(st_name, default_st)
        font_px = max(24, int(round(float(st.get("fontsize", 58)) * scale_y)))
        align = int(float(st.get("alignment", 2)))
        margin_v = int(round(float(st.get("marginv", 120)) * scale_y))
        if align in (7, 8, 9):
            y_norm = round(1.0 - (2.0 * margin_v / max(1, h)), 4)
        elif align in (4, 5, 6):
            y_norm = 0.0
        else:
            y_norm = round(-1.0 + (2.0 * margin_v / max(1, h)), 4)
        prim = _ass_color_to_rgba(st.get("primarycolour", "&H00FFFFFF"), (255, 255, 255, 255))
        outl = _ass_color_to_rgba(st.get("outlinecolour", "&H0012100E"), (18, 16, 14, 255))
        sub_cues.append({
            "start": s, "end": e, "duration": e - s, "text": txt, "style": st_name,
            "font_name": str(st.get("fontname") or "PingFang SC"), "font_size": font_px,
            "primary_rgba": prim, "primary_hex": _rgba_hex(prim), "outline_rgba": outl,
            "outline_hex": _rgba_hex(outl), "alignment": align, "margin_v": margin_v,
            "y_norm": max(-0.92, min(0.92, y_norm)), "bold": int(float(st.get("bold", 0))) != 0,
            "box_bg": bool(sub_cfg.get("box_bg", False) or int(float(st.get("borderstyle", 1))) == 3),
        })

    # 5. Multi-Track Audio (voiceover, bgm/music, ambience, rhythm/drums, sfx + transition audio)
    audio_cfg = timeline.get("audio") or {}
    audio_tracks: list[dict[str, Any]] = []

    def _add_audio_bed(cfg_or_list: Any, role: str, name: str, default_db: float, default_loop: bool) -> None:
        if not cfg_or_list:
            return
        cfgs = cfg_or_list if isinstance(cfg_or_list, list) else [cfg_or_list]
        segs: list[dict[str, Any]] = []
        for cfg in cfgs:
            if not isinstance(cfg, dict) or not cfg.get("path"):
                continue
            media = hydrator.hydrate(cfg["path"])
            gain_db = float(
                cfg.get("gain_db")
                if cfg.get("gain_db") is not None
                else (media["recommended_gain_db"] if media["recommended_gain_db"] is not None else default_db)
            )
            trim_s = max(0.0, float(cfg.get("trim_start", 0.0)))
            start_at = max(0.0, float(cfg.get("start", 0.0)))
            req_dur = float(cfg.get("duration") or max(0.05, total_dur - start_at))
            eff_dur = max(0.05, min(req_dur, total_dur - start_at))
            src_d = media["duration_sec"]
            want_loop = bool(cfg.get("loop", default_loop or (src_d > 0 and (src_d - trim_s) < eff_dur)))
            duck_wins = list(cfg.get("duck_windows") or [])
            fade_in, fade_out = float(cfg.get("fade_in", 0.35 if role != "voiceover" else 0.05)), float(cfg.get("fade_out", 0.8 if role != "voiceover" else 0.05))
            tiles = _tile_clip(start_at, eff_dur, trim_s, src_d, want_loop, False)
            for ti, (t_s, t_d, src_s) in enumerate(tiles):
                kfs = _build_duck_keyframes(gain_db, duck_wins, t_s, t_s + t_d)
                segs.append({
                    "media": media, "role": role, "start": t_s, "end": t_s + t_d, "duration": t_d,
                    "source_start": src_s, "gain_db": gain_db, "gain_linear": _db_to_lin(gain_db),
                    "fade_in": fade_in if ti == 0 else 0.0, "fade_out": fade_out if ti == len(tiles) - 1 else 0.0,
                    "duck_windows": duck_wins, "volume_keyframes": kfs, "sync_peak_sec": 0.0,
                })
        for li, lane in enumerate(_pack_nonoverlap_lanes(segs)):
            audio_tracks.append({"role": role, "name": name if li == 0 else f"{name} {li + 1}", "segments": lane})

    _add_audio_bed(audio_cfg.get("voiceover"), "voiceover", "Voiceover", default_db=0.0, default_loop=False)
    _add_audio_bed(audio_cfg.get("bgm") or audio_cfg.get("music"), "bgm", "BGM", default_db=-18.0, default_loop=False)
    _add_audio_bed(audio_cfg.get("ambience"), "ambience", "Ambience", default_db=-26.0, default_loop=True)
    _add_audio_bed(audio_cfg.get("rhythm") or audio_cfg.get("drums"), "rhythm", "Rhythm", default_db=-14.0, default_loop=True)

    sfx_segs: list[dict[str, Any]] = []
    for ev in list(audio_cfg.get("sfx") or []) + extra_audio_events:
        if not ev or not ev.get("path"):
            continue
        media = hydrator.hydrate(ev["path"])
        gain_db = float(
            ev.get("gain_db")
            if ev.get("gain_db") is not None
            else (media["recommended_gain_db"] if media["recommended_gain_db"] is not None else -10.0)
        )
        at_sec = _resolve_at_time(ev.get("at", 0.0), cut_points, total_dur)
        align_peak = bool(ev.get("align_peak", True))
        sync_peak = media["sync_peak_sec"]
        start_sec = at_sec - sync_peak if align_peak else at_sec
        trim_in = 0.0
        if start_sec < 0.0:
            trim_in, start_sec = -start_sec, 0.0
        if start_sec >= total_dur - 0.02:
            continue
        src_d = media["duration_sec"]
        avail = max(0.05, src_d - trim_in) if src_d > 0 else max(0.05, total_dur - start_sec)
        max_len = float(ev["duration"]) if ev.get("duration") else avail
        clip_len = max(0.05, min(max_len, avail, total_dur - start_sec))
        sfx_segs.append({
            "media": media, "role": "sfx", "start": start_sec, "end": start_sec + clip_len,
            "duration": clip_len, "source_start": trim_in, "gain_db": gain_db,
            "gain_linear": _db_to_lin(gain_db), "fade_in": 0.0, "fade_out": 0.0,
            "duck_windows": [], "volume_keyframes": [], "sync_peak_sec": sync_peak, "at_sec": at_sec,
        })
    for li, lane in enumerate(_pack_nonoverlap_lanes(sfx_segs)):
        audio_tracks.append({"role": "sfx", "name": f"SFX {li + 1}", "segments": lane})

    return {
        "recipe_id": recipe_id,
        "title_zh": str(timeline.get("title_zh") or recipe_id),
        "title_en": str(timeline.get("title_en") or recipe_id),
        "genre": str(timeline.get("genre") or ""),
        "canvas": {"width": w, "height": h, "fps": fps, "aspect_ratio": aspect},
        "video_master": dict(timeline.get("video_master") or {}),
        "audio_master": dict(audio_cfg.get("master") or {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}),
        "total_dur": total_dur,
        "cut_points": cut_points,
        "shots": shots,
        "global_lut": global_lut_rec,
        "luts": luts,
        "overlay_lanes": overlay_lanes,
        "transition_lanes": transition_lanes,
        "subtitles": {"ass_path": str(ass_path) if ass_path else None, "cues": sub_cues},
        "audio_tracks": audio_tracks,
        "ffprobe_fallbacks": hydrator.ffprobe_fallbacks,
    }


# ---- Exporter 1: Jianying Pro / CapCut Local Draft ----

def _jy_kf_group(prop: str, pairs: list[tuple[int, float]]) -> dict[str, Any]:
    return {
        "id": _uid(),
        "material_id": "",
        "property_type": prop,
        "keyframe_list": [
            {
                "id": _uid(),
                "time_offset": int(t_us),
                "values": [round(float(val), 6)],
                "curveType": "Line",
                "graphID": "",
                "left_control": {"x": 0.0, "y": 0.0},
                "right_control": {"x": 0.0, "y": 0.0},
            }
            for t_us, val in pairs
        ],
    }


def export_jianying_draft(ir: dict[str, Any], out_dir: Path, draft_name: str | None = None) -> dict[str, Any]:
    """Export resolved IR into Jianying Pro / CapCut draft_content.json + draft_meta_info.json."""
    canvas = ir["canvas"]
    w, h, fps, aspect = canvas["width"], canvas["height"], canvas["fps"], canvas["aspect_ratio"]
    total_us = max(100_000, _sec_to_us(ir["total_dur"]))
    folder_name = draft_name or f"jianying_{ir['recipe_id']}"

    videos_mat: list[dict[str, Any]] = []
    audios_mat: list[dict[str, Any]] = []
    texts_mat: list[dict[str, Any]] = []
    effects_mat: list[dict[str, Any]] = []
    transitions_mat: list[dict[str, Any]] = []
    audio_fades_mat: list[dict[str, Any]] = []
    video_mat_ids: dict[str, str] = {}
    audio_mat_ids: dict[tuple[str, str], str] = {}

    def _get_video_mat(media: dict[str, Any], fallback_dur_us: int) -> str:
        key = str(media["path"])
        if key in video_mat_ids:
            return video_mat_ids[key]
        mid = _uid()
        dur_us = _sec_to_us(media["duration_sec"]) if media["duration_sec"] > 0 else max(fallback_dur_us, 10_000_000)
        videos_mat.append({
            "id": mid,
            "type": "photo" if media["is_image"] else "video",
            "material_name": media["name"],
            "path": key,
            "duration": dur_us,
            "width": media["width"] or w,
            "height": media["height"] or h,
            "has_audio": media["has_audio"],
            "category_name": "local",
        })
        video_mat_ids[key] = mid
        return mid

    def _get_audio_mat(media: dict[str, Any], role: str, fallback_dur_us: int) -> str:
        mtype = "extract_music" if role == "bgm" else "sound"
        key = (str(media["path"]), mtype)
        if key in audio_mat_ids:
            return audio_mat_ids[key]
        mid = _uid()
        dur_us = _sec_to_us(media["duration_sec"]) if media["duration_sec"] > 0 else fallback_dur_us
        audios_mat.append({
            "id": mid,
            "type": mtype,
            "name": media["name"],
            "path": str(media["path"]),
            "duration": dur_us,
            "category_name": "local",
        })
        audio_mat_ids[key] = mid
        return mid

    tracks: list[dict[str, Any]] = []

    # 1. Main Video Track
    main_segs: list[dict[str, Any]] = []
    for sh in ir["shots"]:
        s_us, d_us = _sec_to_us(sh["start"]), max(33_333, _sec_to_us(sh["duration"]))
        src_us = _sec_to_us(sh["source_start"])
        mid = _get_video_mat(sh["media"], d_us)
        extra_refs: list[str] = []
        tr_after = sh.get("transition_after")
        if tr_after and tr_after["type"] in ("xfade", "micro_xfade"):
            tid = _uid()
            transitions_mat.append({
                "id": tid,
                "type": "transition",
                "name": tr_after.get("effect", "fade"),
                "effect_id": f"xfade_{tr_after.get('effect', 'fade')}",
                "duration": _sec_to_us(tr_after["duration"]),
                "is_overlap": True,
            })
            extra_refs.append(tid)
        kfs: list[dict[str, Any]] = []
        clip_scale = {"x": 1.0, "y": 1.0}
        clip_trans = {"x": 0.0, "y": 0.0}
        kb = sh.get("ken_burns")
        if kb:
            st, en = kb["start"], kb["end"]
            clip_scale = {"x": st["scale"], "y": st["scale"]}
            clip_trans = {"x": st["x"], "y": st["y"]}
            kfs.extend([
                _jy_kf_group("KFTypeScaleX", [(0, st["scale"]), (d_us, en["scale"])]),
                _jy_kf_group("KFTypeScaleY", [(0, st["scale"]), (d_us, en["scale"])]),
                _jy_kf_group("KFTypePositionX", [(0, st["x"]), (d_us, en["x"])]),
                _jy_kf_group("KFTypePositionY", [(0, st["y"]), (d_us, en["y"])]),
            ])
        main_segs.append({
            "id": _uid(),
            "material_id": mid,
            "source_timerange": {"start": src_us, "duration": d_us},
            "target_timerange": {"start": s_us, "duration": d_us},
            "volume": 0.0 if ir["audio_tracks"] else 1.0,
            "speed": 1.0,
            "blend_mode": "normal",
            "clip": {"alpha": 1.0, "flip": {"horizontal": False, "vertical": False}, "rotation": 0.0, "scale": clip_scale, "transform": clip_trans},
            "common_keyframes": kfs,
            "extra_material_refs": extra_refs,
        })
    tracks.append({"id": _uid(), "type": "video", "name": "Main Video", "attribute": 0, "flag": 0, "segments": main_segs})

    # 2. Overlay & Transition Video Tracks
    for li, lane in enumerate(ir["overlay_lanes"]):
        ov_segs = []
        for seg in lane:
            s_us, d_us = _sec_to_us(seg["start"]), max(33_333, _sec_to_us(seg["duration"]))
            mid = _get_video_mat(seg["media"], d_us)
            ov_segs.append({
                "id": _uid(),
                "material_id": mid,
                "source_timerange": {"start": _sec_to_us(seg["source_start"]), "duration": d_us},
                "target_timerange": {"start": s_us, "duration": d_us},
                "blend_mode": seg["blend_mode"],
                "volume": 0.0,
                "speed": 1.0,
                "clip": {
                    "alpha": round(seg["opacity"], 4),
                    "flip": {"horizontal": False, "vertical": False},
                    "rotation": 0.0,
                    "scale": dict(seg["clip_scale"]),
                    "transform": dict(seg["clip_transform"]),
                },
                "common_keyframes": [],
                "extra_material_refs": [],
                "extra_info": {"compositing_mode": seg["compositing_mode"], "scale_mode": seg["scale_mode"]},
            })
        tracks.append({"id": _uid(), "type": "video", "name": f"Overlay Lane {li + 1}", "attribute": 0, "flag": 0, "segments": ov_segs})

    for li, lane in enumerate(ir["transition_lanes"]):
        tr_segs = []
        for seg in lane:
            s_us, d_us = _sec_to_us(seg["start"]), max(33_333, _sec_to_us(seg["duration"]))
            mid = _get_video_mat(seg["media"], d_us)
            tr_segs.append({
                "id": _uid(),
                "material_id": mid,
                "source_timerange": {"start": _sec_to_us(seg["source_start"]), "duration": d_us},
                "target_timerange": {"start": s_us, "duration": d_us},
                "blend_mode": seg["blend_mode"],
                "volume": 0.0,
                "speed": 1.0,
                "clip": {
                    "alpha": round(seg["opacity"], 4),
                    "flip": {"horizontal": False, "vertical": False},
                    "rotation": 0.0,
                    "scale": {"x": 1.0, "y": 1.0},
                    "transform": {"x": 0.0, "y": 0.0},
                },
                "common_keyframes": [],
                "extra_material_refs": [],
                "extra_info": {"compositing_mode": seg["compositing_mode"], "visual_cut_peak_sec": seg.get("visual_cut_peak_sec")},
            })
        tracks.append({"id": _uid(), "type": "video", "name": f"Transition Overlays {li + 1}" if li else "Transition Overlays", "attribute": 0, "flag": 0, "segments": tr_segs})

    # 3. Color LUT Filter Track(s)
    global_luts = [x for x in ir["luts"] if x["scope"] == "global"]
    shot_luts = [x for x in ir["luts"] if x["scope"] != "global"]
    for tname, lut_group in (("Color LUT (Global)", global_luts), ("Color LUT (Shot)", shot_luts)):
        if not lut_group:
            continue
        f_segs = []
        for lut in lut_group:
            eid = _uid()
            lm = lut["media"]
            effects_mat.append({
                "id": eid,
                "type": "lut",
                "name": lm["name"],
                "path": str(lm["path"]),
                "value": round(lut["intensity"], 4),
                "effect_id": lm.get("asset_id") or eid,
                "resource_id": lm.get("asset_id") or eid,
                "category_name": "local",
                "stage": lut["stage"],
            })
            f_segs.append({
                "id": _uid(),
                "material_id": eid,
                "target_timerange": {"start": _sec_to_us(lut["start"]), "duration": max(33_333, _sec_to_us(lut["duration"]))},
                "intensity": round(lut["intensity"], 4),
                "extra_material_refs": [],
            })
        tracks.append({"id": _uid(), "type": "filter", "name": tname, "attribute": 0, "flag": 0, "segments": f_segs})

    # 4. Text / Subtitle Track
    if ir["subtitles"]["cues"]:
        txt_segs = []
        for cue in ir["subtitles"]["cues"]:
            tid = _uid()
            pr, pg, pb, _ = cue["primary_rgba"]
            or_, og, ob, _ = cue["outline_rgba"]
            rich = {
                "text": cue["text"],
                "styles": [{
                    "range": [0, len(cue["text"])],
                    "size": round(cue["font_size"] / 10.0, 2),
                    "bold": cue["bold"],
                    "font": {"id": "", "path": ""},
                    "fill": {"alpha": 1.0, "content": {"solid": {"color": [round(pr / 255.0, 4), round(pg / 255.0, 4), round(pb / 255.0, 4)]}}},
                    "strokes": [{"width": 0.08, "content": {"solid": {"color": [round(or_ / 255.0, 4), round(og / 255.0, 4), round(ob / 255.0, 4)]}}}],
                }],
            }
            texts_mat.append({
                "id": tid,
                "type": "text",
                "content": json.dumps(rich, ensure_ascii=False),
                "base_content": cue["text"],
                "font_name": cue["font_name"],
                "font_size": cue["font_size"],
                "text_color": cue["primary_hex"],
                "alignment": 1,
                "style_name": cue["style"],
            })
            txt_segs.append({
                "id": _uid(),
                "material_id": tid,
                "target_timerange": {"start": _sec_to_us(cue["start"]), "duration": max(33_333, _sec_to_us(cue["duration"]))},
                "clip": {"alpha": 1.0, "flip": {"horizontal": False, "vertical": False}, "rotation": 0.0, "scale": {"x": 1.0, "y": 1.0}, "transform": {"x": 0.0, "y": cue["y_norm"]}},
                "common_keyframes": [],
                "extra_material_refs": [],
            })
        tracks.append({"id": _uid(), "type": "text", "name": "Subtitles", "attribute": 0, "flag": 0, "segments": txt_segs})

    # 5. Multi-Track Audio
    for atrk in ir["audio_tracks"]:
        a_segs = []
        for seg in atrk["segments"]:
            s_us, d_us = _sec_to_us(seg["start"]), max(33_333, _sec_to_us(seg["duration"]))
            mid = _get_audio_mat(seg["media"], atrk["role"], d_us)
            extra_refs: list[str] = []
            if seg["fade_in"] > 0.0 or seg["fade_out"] > 0.0:
                fid = _uid()
                audio_fades_mat.append({
                    "id": fid, "type": "audio_fade",
                    "fade_in_duration": _sec_to_us(seg["fade_in"]),
                    "fade_out_duration": _sec_to_us(seg["fade_out"]),
                })
                extra_refs.append(fid)
            kfs: list[dict[str, Any]] = []
            if seg["volume_keyframes"]:
                pairs = [(_sec_to_us(k["t_local"]), min(2.0, k["gain_linear"])) for k in seg["volume_keyframes"]]
                kfs.append(_jy_kf_group("KFTypeVolume", pairs))
            a_segs.append({
                "id": _uid(),
                "material_id": mid,
                "source_timerange": {"start": _sec_to_us(seg["source_start"]), "duration": d_us},
                "target_timerange": {"start": s_us, "duration": d_us},
                "volume": min(2.0, seg["gain_linear"]),
                "speed": 1.0,
                "common_keyframes": kfs,
                "extra_material_refs": extra_refs,
                "extra_info": {"gain_db": seg["gain_db"], "role": atrk["role"], "sync_peak_sec": seg["sync_peak_sec"]},
            })
        tracks.append({"id": _uid(), "type": "audio", "name": atrk["name"], "attribute": 0, "flag": 0, "segments": a_segs})

    draft_id = _uid()
    now_us = int(time.time() * US)
    target_dir = (out_dir / folder_name).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    draft_content = {
        "id": draft_id,
        "version": 360000,
        "new_version": "110.0.0",
        "fps": float(fps),
        "duration": total_us,
        "canvas_config": {"width": w, "height": h, "ratio": aspect},
        "materials": {
            "videos": videos_mat,
            "audios": audios_mat,
            "texts": texts_mat,
            "effects": effects_mat,
            "transitions": transitions_mat,
            "audio_fades": audio_fades_mat,
        },
        "tracks": tracks,
        "extra_info": {
            "generator": "ai_nle_project_exporter.py",
            "recipe_id": ir["recipe_id"],
            "title_zh": ir["title_zh"],
            "title_en": ir["title_en"],
            "aspect": aspect,
            "audio_master": ir["audio_master"],
        },
    }
    draft_meta = {
        "draft_id": draft_id,
        "draft_name": folder_name,
        "draft_fold_path": str(target_dir),
        "draft_root_path": str(out_dir.resolve()),
        "tm_draft_create": now_us,
        "tm_draft_modified": now_us,
        "tm_duration": total_us,
        "draft_removable_storage_device": "",
        "draft_materials": [
            {"type": 0, "value": [{"file_Path": m["path"], "extra_info": m["material_name"]} for m in videos_mat]},
            {"type": 1, "value": [{"file_Path": m["path"], "extra_info": m["name"]} for m in audios_mat]},
        ],
    }

    content_path = target_dir / "draft_content.json"
    meta_path = target_dir / "draft_meta_info.json"
    content_path.write_text(json.dumps(draft_content, ensure_ascii=False, indent=2), encoding="utf-8")
    meta_path.write_text(json.dumps(draft_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "dir": str(target_dir),
        "draft_content": str(content_path),
        "draft_meta_info": str(meta_path),
        "track_counts": {t: sum(1 for x in tracks if x["type"] == t) for t in ("video", "filter", "text", "audio")},
        "materials": {k: len(v) for k, v in draft_content["materials"].items()},
    }


# ---- Exporter 2: Final Cut Pro / DaVinci Resolve / Premiere FCPXML 1.10 ----

def _fcpx_time(sec: float, fps: int, *, min_one: bool = False) -> str:
    frames = int(round(float(sec) * fps))
    if min_one:
        frames = max(1, frames)
    if frames <= 0:
        return "0s"
    frac = Fraction(frames, fps)
    return f"{frac.numerator}s" if frac.denominator == 1 else f"{frac.numerator}/{frac.denominator}s"


def _fcpx_ms_time(sec: float, *, min_one: bool = False) -> str:
    ms = int(round(float(sec) * 1000.0))
    if min_one:
        ms = max(1, ms)
    if ms <= 0:
        return "0s"
    frac = Fraction(ms, 1000)
    return f"{frac.numerator}s" if frac.denominator == 1 else f"{frac.numerator}/{frac.denominator}s"


def export_fcpxml_110(ir: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    """Export resolved IR into valid, importable FCPXML 1.10 (`<recipe_id>.fcpxml`)."""
    canvas = ir["canvas"]
    w, h, fps = canvas["width"], canvas["height"], canvas["fps"]
    fcpxml = ET.Element("fcpxml", {"version": "1.10"})
    resources = ET.SubElement(fcpxml, "resources")

    ET.SubElement(resources, "format", {
        "id": "r1",
        "name": f"FFVideoFormat{h}p{fps}",
        "frameDuration": f"1/{fps}s",
        "width": str(w),
        "height": str(h),
        "colorSpace": "1-1-1 (Rec. 709)",
    })

    asset_ids: dict[str, str] = {}
    res_counter = 2

    def _reg_asset(media: dict[str, Any]) -> str:
        nonlocal res_counter
        key = str(media["path"])
        if key in asset_ids:
            return asset_ids[key]
        rid = f"r{res_counter}"
        res_counter += 1
        url = _file_url(media["path"])
        dur_str = "0s" if media["is_image"] else _fcpx_ms_time(media["duration_sec"] or ir["total_dur"], min_one=True)
        attrs: dict[str, str] = {
            "id": rid,
            "name": media["name"],
            "uid": _uid(),
            "src": url,
            "start": "0s",
            "duration": dur_str,
            "hasVideo": "1" if media["has_video"] else "0",
            "hasAudio": "1" if media["has_audio"] else "0",
        }
        if media["has_video"]:
            attrs["format"] = "r1"
        if media["has_audio"]:
            attrs["audioSources"] = "1"
            attrs["audioChannels"] = str(media["channels"])
            attrs["audioRate"] = str(media["sample_rate"])
        a_el = ET.SubElement(resources, "asset", attrs)
        ET.SubElement(a_el, "media-rep", {"kind": "original-media", "src": url})
        asset_ids[key] = rid
        return rid

    title_fx_id: str | None = None
    if ir["subtitles"]["cues"]:
        title_fx_id = f"r{res_counter}"
        res_counter += 1
        ET.SubElement(resources, "effect", {
            "id": title_fx_id,
            "name": "Basic Title",
            "uid": ".../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti",
        })

    lut_fx_id: str | None = None
    if ir["luts"]:
        lut_fx_id = f"r{res_counter}"
        res_counter += 1
        ET.SubElement(resources, "effect", {
            "id": lut_fx_id,
            "name": "Custom LUT",
            "uid": ".../Effects.localized/Color.localized/Custom LUT.localized/Custom LUT.moef",
        })

    # Pre-register assets in deterministic order
    for sh in ir["shots"]:
        _reg_asset(sh["media"])
    for lane in ir["overlay_lanes"] + ir["transition_lanes"]:
        for seg in lane:
            _reg_asset(seg["media"])
    for atrk in ir["audio_tracks"]:
        for seg in atrk["segments"]:
            _reg_asset(seg["media"])

    library = ET.SubElement(fcpxml, "library")
    event = ET.SubElement(library, "event", {"name": ir["title_zh"]})
    project = ET.SubElement(event, "project", {"name": ir["recipe_id"]})
    seq = ET.SubElement(project, "sequence", {
        "format": "r1",
        "duration": _fcpx_time(ir["total_dur"], fps, min_one=True),
        "tcStart": "0s",
        "tcFormat": "NDF",
        "audioLayout": "stereo",
        "audioRate": "48k",
    })
    meta_el = ET.SubElement(seq, "metadata")
    ET.SubElement(meta_el, "md", {"key": "com.ai_video_vault.recipe_id", "value": ir["recipe_id"]})
    ET.SubElement(meta_el, "md", {"key": "com.ai_video_vault.target_lufs", "value": str(ir["audio_master"].get("target_lufs", -14.0))})
    if ir["global_lut"]:
        ET.SubElement(meta_el, "md", {"key": "com.ai_video_vault.global_lut", "value": _file_url(ir["global_lut"]["media"]["path"])})
        ET.SubElement(meta_el, "md", {"key": "com.ai_video_vault.global_lut_intensity", "value": f"{ir['global_lut']['intensity']:.3f}"})

    spine = ET.SubElement(seq, "spine")
    spine_entries: list[dict[str, Any]] = []
    cursor_frames = 0

    for sh in ir["shots"]:
        rid = _reg_asset(sh["media"])
        dur_frames = max(1, int(round(sh["duration"] * fps)))
        src_start = sh["source_start"]
        clip_el = ET.SubElement(spine, "asset-clip", {
            "ref": rid,
            "offset": _fcpx_time(cursor_frames / fps, fps),
            "name": sh["id"] + "_" + sh["media"]["name"],
            "duration": _fcpx_time(dur_frames / fps, fps, min_one=True),
            "start": _fcpx_time(src_start, fps),
            "format": "r1",
            "tcFormat": "NDF",
        })
        kb = sh.get("ken_burns")
        if kb:
            st, en = kb["start"], kb["end"]
            tr_el = ET.SubElement(clip_el, "adjust-transform", {
                "position": f"{st['x'] * 100:.2f} {st['y'] * 100:.2f}",
                "scale": f"{st['scale']:.4f} {st['scale']:.4f}",
            })
            t0_s = _fcpx_time(src_start, fps)
            t1_s = _fcpx_time(src_start + dur_frames / fps, fps, min_one=True)
            p_sc = ET.SubElement(tr_el, "param", {"name": "scale"})
            ka_sc = ET.SubElement(p_sc, "keyframeAnimation")
            ET.SubElement(ka_sc, "keyframe", {"time": t0_s, "value": f"{st['scale']:.4f} {st['scale']:.4f}"})
            ET.SubElement(ka_sc, "keyframe", {"time": t1_s, "value": f"{en['scale']:.4f} {en['scale']:.4f}"})
            p_pos = ET.SubElement(tr_el, "param", {"name": "position"})
            ka_pos = ET.SubElement(p_pos, "keyframeAnimation")
            ET.SubElement(ka_pos, "keyframe", {"time": t0_s, "value": f"{st['x'] * 100:.2f} {st['y'] * 100:.2f}"})
            ET.SubElement(ka_pos, "keyframe", {"time": t1_s, "value": f"{en['x'] * 100:.2f} {en['y'] * 100:.2f}"})

        spine_entries.append({
            "el": clip_el,
            "start": cursor_frames / fps,
            "end": (cursor_frames + dur_frames) / fps,
            "source_start": src_start,
            "shot": sh,
        })
        cursor_frames += dur_frames

    seq.set("duration", _fcpx_time(cursor_frames / fps, fps, min_one=True))

    def _find_anchor(t_sec: float) -> tuple[ET.Element, float]:
        for ent in spine_entries:
            if ent["start"] - 1e-4 <= t_sec < ent["end"] + 1e-4:
                return ent["el"], ent["source_start"] + max(0.0, t_sec - ent["start"])
        last = spine_entries[-1]
        return last["el"], last["source_start"] + max(0.0, t_sec - last["start"])

    # Positive Lanes: Overlays (1..K) + Transitions (K+1..M) + Subtitles (M+1)
    lane_num = 1
    connected_count = 0
    for lane in ir["overlay_lanes"] + ir["transition_lanes"]:
        for seg in lane:
            anchor_el, local_off = _find_anchor(seg["start"])
            rid = _reg_asset(seg["media"])
            ov_el = ET.SubElement(anchor_el, "asset-clip", {
                "ref": rid,
                "lane": str(lane_num),
                "offset": _fcpx_time(local_off, fps),
                "name": seg["media"]["name"],
                "duration": _fcpx_time(seg["duration"], fps, min_one=True),
                "start": _fcpx_time(seg["source_start"], fps),
                "format": "r1",
            })
            if seg["x"] != 0 or seg["y"] != 0 or seg["width"] != w or seg["height"] != h:
                px = seg["clip_transform"]["x"] * 50.0 * (w / max(1, h))
                py = seg["clip_transform"]["y"] * 50.0
                ET.SubElement(ov_el, "adjust-transform", {
                    "position": f"{px:.3f} {py:.3f}",
                    "scale": f"{seg['clip_scale']['x']:.4f} {seg['clip_scale']['y']:.4f}",
                })
            if seg["fcpxml_blend"] != "normal" or seg["opacity"] < 0.999:
                ET.SubElement(ov_el, "adjust-blend", {
                    "mode": seg["fcpxml_blend"],
                    "amount": f"{seg['opacity']:.3f}",
                })
            connected_count += 1
        lane_num += 1

    # Subtitle <title> lane
    title_count = 0
    if title_fx_id and ir["subtitles"]["cues"]:
        for ci, cue in enumerate(ir["subtitles"]["cues"], start=1):
            anchor_el, local_off = _find_anchor(cue["start"])
            t_el = ET.SubElement(anchor_el, "title", {
                "ref": title_fx_id,
                "lane": str(lane_num),
                "offset": _fcpx_time(local_off, fps),
                "name": f"Subtitle_{ci:02d}",
                "duration": _fcpx_time(cue["duration"], fps, min_one=True),
                "start": "3600s",
            })
            tx_el = ET.SubElement(t_el, "text")
            ts_ref = ET.SubElement(tx_el, "text-style", {"ref": f"ts{ci}"})
            ts_ref.text = cue["text"]
            pr, pg, pb, pa = cue["primary_rgba"]
            ts_def = ET.SubElement(t_el, "text-style-def", {"id": f"ts{ci}"})
            ET.SubElement(ts_def, "text-style", {
                "font": cue["font_name"],
                "fontSize": str(cue["font_size"]),
                "fontColor": f"{pr / 255.0:.3f} {pg / 255.0:.3f} {pb / 255.0:.3f} {pa / 255.0:.3f}",
                "alignment": "center",
            })
            title_count += 1

    # Negative Lanes (-1..-N): Multi-track audio with volume + ducking keyframes
    audio_clip_count = 0
    for ai, atrk in enumerate(ir["audio_tracks"], start=1):
        neg_lane = f"-{ai}"
        for seg in atrk["segments"]:
            anchor_el, local_off = _find_anchor(seg["start"])
            rid = _reg_asset(seg["media"])
            a_el = ET.SubElement(anchor_el, "asset-clip", {
                "ref": rid,
                "lane": neg_lane,
                "offset": _fcpx_ms_time(local_off),
                "name": seg["media"]["name"],
                "duration": _fcpx_ms_time(seg["duration"], min_one=True),
                "start": _fcpx_ms_time(seg["source_start"]),
                "audioRole": atrk["role"],
            })
            vol_el = ET.SubElement(a_el, "adjust-volume", {"amount": f"{seg['gain_db']:.2f}dB"})
            if seg["volume_keyframes"]:
                p_el = ET.SubElement(vol_el, "param", {"name": "amount"})
                ka = ET.SubElement(p_el, "keyframeAnimation")
                for kf in seg["volume_keyframes"]:
                    ET.SubElement(ka, "keyframe", {
                        "time": _fcpx_ms_time(seg["source_start"] + kf["t_local"]),
                        "value": f"{kf['gain_db']:.2f}dB",
                    })
            audio_clip_count += 1

    # Attach LUT <filter-video> onto primary spine clips
    if lut_fx_id:
        for ent in spine_entries:
            clip_el, sh = ent["el"], ent["shot"]
            if sh.get("lut"):
                lm = sh["lut"]["media"]
                fv = ET.SubElement(clip_el, "filter-video", {"ref": lut_fx_id, "name": lm["name"]})
                ET.SubElement(fv, "param", {"name": "LUT Path", "value": _file_url(lm["path"])})
                ET.SubElement(fv, "param", {"name": "Intensity", "value": f"{sh['lut']['intensity']:.3f}"})
            if ir["global_lut"]:
                lm = ir["global_lut"]["media"]
                fv = ET.SubElement(clip_el, "filter-video", {"ref": lut_fx_id, "name": lm["name"]})
                ET.SubElement(fv, "param", {"name": "LUT Path", "value": _file_url(lm["path"])})
                ET.SubElement(fv, "param", {"name": "Intensity", "value": f"{ir['global_lut']['intensity']:.3f}"})

    ET.indent(fcpxml, space="  ")
    xml_body = ET.tostring(fcpxml, encoding="unicode")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = (out_dir / f"{ir['recipe_id']}.fcpxml").resolve()
    out_path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n' + xml_body + "\n", encoding="utf-8")
    return {
        "path": str(out_path),
        "resources": len(asset_ids),
        "spine_clips": len(spine_entries),
        "overlay_clips": connected_count,
        "titles": title_count,
        "audio_clips": audio_clip_count,
    }


# ---- Exporter 3: Pixar OpenTimelineIO Pure-JSON (`Timeline.1`) ----

def _otio_rt(sec: float, rate: float) -> dict[str, Any]:
    return {"OTIO_SCHEMA": "RationalTime.1", "rate": float(rate), "value": round(float(sec) * float(rate), 4)}


def _otio_range(start_sec: float, dur_sec: float, rate: float) -> dict[str, Any]:
    return {
        "OTIO_SCHEMA": "TimeRange.1",
        "start_time": _otio_rt(start_sec, rate),
        "duration": _otio_rt(max(0.0, dur_sec), rate),
    }


def _otio_gap(dur_sec: float, rate: float) -> dict[str, Any]:
    return {
        "OTIO_SCHEMA": "Gap.1",
        "name": "",
        "source_range": _otio_range(0.0, dur_sec, rate),
        "effects": [],
        "markers": [],
        "enabled": True,
        "metadata": {},
    }


def _otio_ext_ref(media: dict[str, Any], fallback_dur: float, rate: float) -> dict[str, Any]:
    avail_d = media["duration_sec"] if media["duration_sec"] > 0 else max(fallback_dur, 10.0)
    return {
        "OTIO_SCHEMA": "ExternalReference.1",
        "name": media["name"],
        "target_url": _file_url(media["path"]),
        "available_range": _otio_range(0.0, avail_d, rate),
        "available_image_bounds": None,
        "metadata": {
            "ai_video_vault": {
                "asset_id": media.get("asset_id"),
                "relative_path": media["raw_path"],
                "width": media["width"],
                "height": media["height"],
                "compositing_mode": media["compositing_mode"],
                "has_alpha": media["has_alpha"],
            }
        },
    }


def _otio_effect(name: str, vault_meta: dict[str, Any]) -> dict[str, Any]:
    return {
        "OTIO_SCHEMA": "Effect.1",
        "name": name,
        "effect_name": name,
        "metadata": {"ai_video_vault": vault_meta},
    }


def _otio_clip(
    *,
    name: str,
    src_start: float,
    dur: float,
    rate: float,
    media_ref: dict[str, Any],
    vault_meta: dict[str, Any],
    effects: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "OTIO_SCHEMA": "Clip.2",
        "name": name,
        "source_range": _otio_range(src_start, dur, rate),
        "media_references": {"DEFAULT_MEDIA": media_ref},
        "active_media_reference_key": "DEFAULT_MEDIA",
        "effects": effects or [],
        "markers": [],
        "enabled": True,
        "metadata": {"ai_video_vault": vault_meta},
    }


def export_otio_json(ir: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    """Export resolved IR into spec-compliant pure-JSON OpenTimelineIO (`Timeline.1`)."""
    canvas = ir["canvas"]
    fps = float(canvas["fps"])
    tracks: list[dict[str, Any]] = []

    # 1. Main Video Track
    main_children: list[dict[str, Any]] = []
    for sh in ir["shots"]:
        effects: list[dict[str, Any]] = []
        lut_meta = None
        if sh.get("lut"):
            lut_meta = {
                "path": str(sh["lut"]["media"]["path"]),
                "raw_path": sh["lut"]["media"]["raw_path"],
                "intensity": sh["lut"]["intensity"],
            }
            effects.append(_otio_effect("LUT3D", lut_meta))
        if sh.get("ken_burns"):
            effects.append(_otio_effect("KenBurns", sh["ken_burns"]))
        main_children.append(_otio_clip(
            name=f"{sh['id']}_{sh['media']['name']}",
            src_start=sh["source_start"],
            dur=sh["duration"],
            rate=fps,
            media_ref=_otio_ext_ref(sh["media"], sh["duration"], fps),
            effects=effects,
            vault_meta={
                "shot_id": sh["id"],
                "compositing_mode": sh["media"]["compositing_mode"] or "direct_track",
                "lut": lut_meta,
                "ken_burns": sh.get("ken_burns"),
                "duck_windows": [],
                "gain_db": None,
            },
        ))
        tr_after = sh.get("transition_after")
        if tr_after and tr_after["type"] in ("xfade", "micro_xfade"):
            half_d = tr_after["duration"] * 0.5
            main_children.append({
                "OTIO_SCHEMA": "Transition.1",
                "name": tr_after.get("effect", "fade"),
                "transition_type": "SMPTE_Dissolve",
                "in_offset": _otio_rt(half_d, fps),
                "out_offset": _otio_rt(half_d, fps),
                "metadata": {"ai_video_vault": tr_after},
            })

    cut_markers = [
        {
            "OTIO_SCHEMA": "Marker.2",
            "name": f"cut:{ci}",
            "marked_range": _otio_range(ct, 1.0 / fps, fps),
            "color": "CYAN",
            "comment": f"Cut point #{ci} at {ct:.3f}s",
            "metadata": {},
        }
        for ci, ct in enumerate(ir["cut_points"], start=1)
    ]
    main_effects: list[dict[str, Any]] = []
    global_lut_meta = None
    if ir["global_lut"]:
        global_lut_meta = {
            "path": str(ir["global_lut"]["media"]["path"]),
            "raw_path": ir["global_lut"]["media"]["raw_path"],
            "intensity": ir["global_lut"]["intensity"],
            "stage": ir["global_lut"]["stage"],
        }
        main_effects.append(_otio_effect("GlobalLUT3D", global_lut_meta))

    tracks.append({
        "OTIO_SCHEMA": "Track.1",
        "name": "Main Video",
        "kind": "Video",
        "source_range": None,
        "children": main_children,
        "effects": main_effects,
        "markers": cut_markers,
        "enabled": True,
        "metadata": {"ai_video_vault": {"track_role": "main_video", "lut": global_lut_meta}},
    })

    # 2. Overlay & Transition Video Tracks (with Gap.1 alignment)
    def _build_sparse_video_track(name: str, role: str, segs: list[dict[str, Any]]) -> dict[str, Any]:
        children: list[dict[str, Any]] = []
        cursor = 0.0
        for seg in segs:
            gap_d = seg["start"] - cursor
            if gap_d > 1e-4:
                children.append(_otio_gap(gap_d, fps))
            effects = [_otio_effect("CompositingBlend", {"compositing_mode": seg["compositing_mode"], "blend_mode": seg["blend_mode"], "opacity": seg["opacity"]})]
            children.append(_otio_clip(
                name=seg["media"]["name"],
                src_start=seg["source_start"],
                dur=seg["duration"],
                rate=fps,
                media_ref=_otio_ext_ref(seg["media"], seg["duration"], fps),
                effects=effects,
                vault_meta={
                    "compositing_mode": seg["compositing_mode"],
                    "blend_mode": seg["blend_mode"],
                    "opacity": seg["opacity"],
                    "bbox_px": [seg["x"], seg["y"], seg["width"], seg["height"]],
                    "scale_mode": seg["scale_mode"],
                    "visual_cut_peak_sec": seg.get("visual_cut_peak_sec"),
                    "lut": None,
                    "ken_burns": None,
                    "duck_windows": [],
                    "gain_db": None,
                },
            ))
            cursor = seg["end"]
        return {
            "OTIO_SCHEMA": "Track.1",
            "name": name,
            "kind": "Video",
            "source_range": None,
            "children": children,
            "effects": [],
            "markers": [],
            "enabled": True,
            "metadata": {"ai_video_vault": {"track_role": role}},
        }

    for li, lane in enumerate(ir["overlay_lanes"], start=1):
        tracks.append(_build_sparse_video_track(f"Overlay Lane {li}", "overlay", lane))
    for li, lane in enumerate(ir["transition_lanes"], start=1):
        tname = f"Transition Overlays {li}" if li > 1 else "Transition Overlays"
        tracks.append(_build_sparse_video_track(tname, "transition_overlay", lane))

    # 3. Subtitles Track
    if ir["subtitles"]["cues"]:
        sub_children: list[dict[str, Any]] = []
        cursor = 0.0
        for ci, cue in enumerate(ir["subtitles"]["cues"], start=1):
            gap_d = cue["start"] - cursor
            if gap_d > 1e-4:
                sub_children.append(_otio_gap(gap_d, fps))
            gen_ref = {
                "OTIO_SCHEMA": "GeneratorReference.1",
                "name": f"Subtitle_{ci:02d}",
                "generator_kind": "Text",
                "available_range": _otio_range(0.0, cue["duration"], fps),
                "parameters": {
                    "text": cue["text"],
                    "style": cue["style"],
                    "font_name": cue["font_name"],
                    "font_size": cue["font_size"],
                    "primary_hex": cue["primary_hex"],
                    "ass_path": ir["subtitles"]["ass_path"],
                },
                "metadata": {},
            }
            sub_children.append(_otio_clip(
                name=f"Subtitle_{ci:02d}",
                src_start=0.0,
                dur=cue["duration"],
                rate=fps,
                media_ref=gen_ref,
                vault_meta={
                    "compositing_mode": "subtitle_burn_in",
                    "text": cue["text"],
                    "style": cue["style"],
                    "lut": None,
                    "ken_burns": None,
                    "duck_windows": [],
                    "gain_db": None,
                },
            ))
            cursor = cue["end"]
        tracks.append({
            "OTIO_SCHEMA": "Track.1",
            "name": "Subtitles",
            "kind": "Video",
            "source_range": None,
            "children": sub_children,
            "effects": [],
            "markers": [],
            "enabled": True,
            "metadata": {"ai_video_vault": {"track_role": "subtitles", "ass_path": ir["subtitles"]["ass_path"]}},
        })

    # 4. Multi-Track Audio
    for atrk in ir["audio_tracks"]:
        a_children: list[dict[str, Any]] = []
        cursor = 0.0
        for seg in atrk["segments"]:
            gap_d = seg["start"] - cursor
            if gap_d > 1e-4:
                a_children.append(_otio_gap(gap_d, fps))
            effects: list[dict[str, Any]] = [
                _otio_effect("AudioGain", {"gain_db": seg["gain_db"], "fade_in": seg["fade_in"], "fade_out": seg["fade_out"]})
            ]
            if seg["duck_windows"]:
                effects.append(_otio_effect("AudioDucking", {"duck_windows": seg["duck_windows"], "volume_keyframes": seg["volume_keyframes"]}))
            a_children.append(_otio_clip(
                name=seg["media"]["name"],
                src_start=seg["source_start"],
                dur=seg["duration"],
                rate=fps,
                media_ref=_otio_ext_ref(seg["media"], seg["duration"], fps),
                effects=effects,
                vault_meta={
                    "compositing_mode": seg["media"]["compositing_mode"] or "audio_bus",
                    "audio_role": atrk["role"],
                    "gain_db": seg["gain_db"],
                    "duck_windows": seg["duck_windows"],
                    "volume_keyframes": seg["volume_keyframes"],
                    "sync_peak_sec": seg["sync_peak_sec"],
                    "lut": None,
                    "ken_burns": None,
                },
            ))
            cursor = seg["end"]
        tracks.append({
            "OTIO_SCHEMA": "Track.1",
            "name": atrk["name"],
            "kind": "Audio",
            "source_range": None,
            "children": a_children,
            "effects": [],
            "markers": [],
            "enabled": True,
            "metadata": {"ai_video_vault": {"track_role": atrk["role"]}},
        })

    otio_doc = {
        "OTIO_SCHEMA": "Timeline.1",
        "name": ir["recipe_id"],
        "global_start_time": _otio_rt(0.0, fps),
        "tracks": {
            "OTIO_SCHEMA": "Stack.1",
            "name": "tracks",
            "source_range": None,
            "children": tracks,
            "effects": [],
            "markers": [],
            "enabled": True,
            "metadata": {},
        },
        "metadata": {
            "ai_video_vault": {
                "schema_version": "1.0",
                "recipe_id": ir["recipe_id"],
                "title_zh": ir["title_zh"],
                "title_en": ir["title_en"],
                "genre": ir["genre"],
                "canvas": canvas,
                "global_lut": global_lut_meta,
                "video_master": ir["video_master"],
                "audio_master": ir["audio_master"],
                "cut_points_sec": [round(c, 4) for c in ir["cut_points"]],
            }
        },
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = (out_dir / f"{ir['recipe_id']}.otio").resolve()
    out_path.write_text(json.dumps(otio_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "path": str(out_path),
        "track_count": len(tracks),
        "video_tracks": sum(1 for t in tracks if t["kind"] == "Video"),
        "audio_tracks": sum(1 for t in tracks if t["kind"] == "Audio"),
    }


# ---- Unified Public API & CLI ----

def export_edit_to_nle(
    timeline: dict[str, Any] | str | Path,
    out_dir: str | Path,
    *,
    formats: str | list[str] | tuple[str, ...] = "all",
    repo_root: str | Path | None = None,
    draft_name: str | None = None,
) -> dict[str, Any]:
    """Export a declarative `.edit.json` timeline to Jianying, FCPXML 1.10, and/or OTIO."""
    t0 = time.perf_counter()
    if isinstance(timeline, (str, Path)):
        tl_path = Path(timeline).resolve()
        tl_data = json.loads(tl_path.read_text(encoding="utf-8"))
    else:
        tl_data = timeline

    root = Path(repo_root).resolve() if repo_root else _default_repo_root()
    out_path = Path(out_dir).resolve()

    if isinstance(formats, str):
        toks = [t.strip().lower() for t in formats.split(",") if t.strip()]
    else:
        toks = [str(t).strip().lower() for t in formats if str(t).strip()]
    selected = ["jianying", "fcpxml", "otio"] if ("all" in toks or not toks) else toks
    valid = {"jianying", "fcpxml", "otio"}
    bad = [x for x in selected if x not in valid]
    if bad:
        raise ValueError(f"Unsupported NLE format(s): {bad}. Choose from jianying, fcpxml, otio, all.")

    ir = resolve_timeline_ir(tl_data, root)
    outputs: dict[str, Any] = {}
    if "jianying" in selected:
        outputs["jianying"] = export_jianying_draft(ir, out_path, draft_name=draft_name)
    if "fcpxml" in selected:
        outputs["fcpxml"] = export_fcpxml_110(ir, out_path)
    if "otio" in selected:
        outputs["otio"] = export_otio_json(ir, out_path)

    return {
        "status": "ok",
        "recipe_id": ir["recipe_id"],
        "canvas": ir["canvas"],
        "duration_sec": round(ir["total_dur"], 4),
        "cut_points_sec": [round(c, 4) for c in ir["cut_points"]],
        "ffprobe_fallbacks": ir["ffprobe_fallbacks"],
        "formats": selected,
        "outputs": outputs,
        "elapsed_sec": round(time.perf_counter() - t0, 4),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Zero-FFprobe multi-NLE exporter (.edit.json -> Jianying Pro draft, FCPXML 1.10, Pixar OTIO JSON)."
    )
    ap.add_argument("timeline_pos", nargs="?", default=None, help="Optional positional path to .edit.json")
    ap.add_argument("--timeline", dest="timeline_opt", default=None, help="Path to .edit.json timeline file")
    ap.add_argument(
        "--format",
        choices=("jianying", "fcpxml", "otio", "all"),
        default="all",
        help="Target NLE format (default: all)",
    )
    ap.add_argument("--out-dir", type=Path, required=True, help="Output directory for exported NLE project(s)")
    ap.add_argument("--root", type=Path, default=None, help="Repository root containing 01_..50_ assets")
    ap.add_argument("--draft-name", default=None, help="Optional override folder name for Jianying draft")
    args = ap.parse_args(argv)

    tl_arg = args.timeline_opt or args.timeline_pos
    if not tl_arg:
        ap.error("A timeline .edit.json path is required (--timeline <file> or positional).")

    res = export_edit_to_nle(
        tl_arg,
        args.out_dir,
        formats=args.format,
        repo_root=args.root,
        draft_name=args.draft_name,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
