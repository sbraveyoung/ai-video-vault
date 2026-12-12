#!/usr/bin/env python3
"""Visual Frame Contact-Sheet & Anti-Occlusion Inspector (category 50).

Extracts up to 9 representative frames via FFmpeg (shot midpoints from --timeline/--receipt
or evenly spaced interior samples) and runs 4 deterministic Pillow + NumPy visual checks:
  1. Highlight Overexposure / Screen-Blend Clipping (% pixels with BT.709 Y > 250)
  2. Dead-Black Interior Frame Detection (0.6s < t < dur-0.6s with mean_luma < 3.5)
  3. Safe-Zone & Subject/Subtitle Occlusion Check (platform UI danger zones + 27_ prop center)
  4. Cut-to-Cut Luma Continuity (max delta-Luma between consecutive sampled frames)

Optionally renders an annotated 3x3 Contact Sheet PNG with timecode, mean luma, clip %,
and dashed safe-zone / danger-zone overlays.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

TOOL_VERSION = "1.0.0"
FONT_CANDIDATES = (
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)
AMBIENT_OVERLAY_PREFIXES = ("03_", "04_", "10_", "20_", "23_", "34_", "44_")
PROP_FOCUS_NORM = (0.25, 0.30, 0.50, 0.40)  # [x, y, w, h] -> [0.25..0.75, 0.30..0.70]


def _bin(name: str) -> str:
    brew = Path("/opt/homebrew/bin") / name
    return str(brew) if brew.exists() else (shutil.which(name) or name)


def _default_repo_root() -> Path:
    return Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parent.parent).resolve()


def _resolve_path(raw: str | Path, repo_root: Path) -> Path:
    p = Path(str(raw)).expanduser()
    return p.resolve() if p.is_absolute() else (repo_root / p).resolve()


def _load_json(path: Path | str | None) -> dict[str, Any] | None:
    if not path:
        return None
    p = Path(path).expanduser().resolve()
    if not p.is_file():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def _probe_video(video: Path, ffprobe_bin: str) -> dict[str, Any]:
    cp = subprocess.run(
        [ffprobe_bin, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)],
        capture_output=True, text=True, errors="replace",
    )
    if cp.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {cp.stderr.strip()[:300]}")
    info = json.loads(cp.stdout)
    vs = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    if not vs:
        raise RuntimeError(f"No video stream in {video}")
    fmt = info.get("format") or {}
    dur = float(fmt.get("duration") or vs.get("duration") or 0.0)
    fps = 30.0
    for key in ("avg_frame_rate", "r_frame_rate"):
        raw = str(vs.get(key) or "0/0")
        if "/" in raw:
            n, d = raw.split("/", 1)
            if float(d or 0):
                fps = float(n) / float(d)
                break
    return {"width": int(vs["width"]), "height": int(vs["height"]), "duration_sec": dur, "fps": round(fps, 3)}


def _shot_windows(
    timeline: dict[str, Any] | None,
    receipt: dict[str, Any] | None,
    dur: float,
    repo_root: Path,
) -> list[dict[str, Any]]:
    windows: list[dict[str, Any]] = []
    if receipt and isinstance(receipt.get("assets_used"), list):
        for item in receipt["assets_used"]:
            if item.get("role_in_edit") == "shot" and isinstance(item.get("timeline_window_sec"), list):
                s, e = float(item["timeline_window_sec"][0]), float(item["timeline_window_sec"][1])
                rel = str(item.get("relative_path") or "")
                aid = str(item.get("asset_id") or "")
                is_clue = rel.startswith("27_") or aid.startswith("cat27")
                if not is_clue and rel:
                    m = _load_json(Path(f"{_resolve_path(rel, repo_root)}.meta.json")) or {}
                    is_clue = m.get("narrative_role") == "story_clue_insert"
                windows.append({"start": s, "end": e, "path": rel, "is_story_clue": is_clue})
    elif timeline and isinstance(timeline.get("shots"), list):
        cur = 0.0
        for sh in timeline["shots"]:
            sd = float(sh.get("duration") or 3.0)
            rel = str(sh.get("path") or "")
            is_clue = rel.startswith("27_")
            if not is_clue and rel:
                m = _load_json(Path(f"{_resolve_path(rel, repo_root)}.meta.json")) or {}
                is_clue = m.get("narrative_role") == "story_clue_insert"
            windows.append({"start": cur, "end": min(dur, cur + sd), "path": rel, "is_story_clue": is_clue})
            cur += sd
    return windows


def _plan_timestamps(shots: list[dict[str, Any]], dur: float, max_frames: int) -> list[dict[str, Any]]:
    cap = max(1, min(9, int(max_frames)))
    hi = max(0.04, dur - 0.04)
    if shots:
        pts: list[dict[str, Any]] = []
        if len(shots) <= 3 and dur >= 1.5:
            fracs = (0.22, 0.50, 0.78)
            for idx, sh in enumerate(shots):
                s, e = sh["start"], max(sh["start"] + 0.1, sh["end"])
                for fi, f in enumerate(fracs):
                    t = max(0.04, min(hi, s + (e - s) * f))
                    pts.append({"t": round(t, 3), "shot_index": idx, "is_story_clue": sh["is_story_clue"],
                                "source": "shot_midpoint" if fi == 1 else "shot_sample"})
        else:
            for idx, sh in enumerate(shots):
                t = max(0.04, min(hi, (sh["start"] + sh["end"]) * 0.5))
                pts.append({"t": round(t, 3), "shot_index": idx, "is_story_clue": sh["is_story_clue"],
                            "source": "shot_midpoint"})
        if len(pts) > cap:
            picks = [round(i * (len(pts) - 1) / max(1, cap - 1)) for i in range(cap)]
            pts = [pts[i] for i in sorted(set(picks))]
        return pts[:cap]
    n = cap if dur >= cap else max(1, min(cap, max(3, int(round(dur))) if dur >= 1.2 else 1))
    return [{"t": round(max(0.04, min(hi, dur * (i + 0.5) / n)), 3), "shot_index": None,
             "is_story_clue": False, "source": "even_grid"} for i in range(n)]


def _rect_intersection(a: list[int], b: list[int]) -> int:
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    return max(0, x2 - x1) * max(0, y2 - y1)


def _time_overlaps(w1: tuple[float, float], w2: tuple[float, float]) -> bool:
    return min(w1[1], w2[1]) > max(w1[0], w2[0]) + 0.02


def _resolve_zones(profile: dict[str, Any] | None, w: int, h: int) -> tuple[list[int], list[dict[str, Any]]]:
    if profile and profile.get("ui_danger_zones_px"):
        res = profile.get("resolution") or {}
        sx = w / float(res.get("width") or w)
        sy = h / float(res.get("height") or h)
        zones = []
        for dz in profile["ui_danger_zones_px"]:
            bx, by, bw, bh = dz["bbox"]
            zones.append({"label": str(dz.get("label") or "ui_danger"),
                          "bbox": [int(round(bx * sx)), int(round(by * sy)), int(round(bw * sx)), int(round(bh * sy))]})
        sb = profile.get("ui_safe_bbox_px")
        if sb and len(sb) == 4:
            safe = [int(round(sb[0] * sx)), int(round(sb[1] * sy)), int(round(sb[2] * sx)), int(round(sb[3] * sy))]
        else:
            safe = [int(w * 0.06), int(h * 0.12), int(w * 0.80), int(h * 0.74)]
        return safe, zones
    ratio = w / float(max(1, h))
    if 0.70 <= ratio <= 0.80:
        top_h = int(round(h * 0.08))
        bot_y = int(round(h * 0.87))
        right_x = int(round(w * 0.88))
        left_x = int(round(w * 0.05))
        return (
            [left_x, top_h, max(1, right_x - left_x), max(1, bot_y - top_h)],
            [
                {"label": "default_3x4_xhs_top_8pct", "bbox": [0, 0, w, top_h]},
                {"label": "default_3x4_xhs_bottom_13pct", "bbox": [0, bot_y, w, h - bot_y]},
                {"label": "default_3x4_xhs_right_12pct", "bbox": [right_x, 0, w - right_x, h]},
            ],
        )
    if h > w:
        by, rx = int(round(h * 0.86)), int(round(w * 0.86))
        return (
            [int(w * 0.05), int(h * 0.10), int(w * 0.81), int(h * 0.76)],
            [{"label": "default_9x16_bottom_14pct", "bbox": [0, by, w, h - by]},
             {"label": "default_9x16_right_14pct", "bbox": [rx, 0, w - rx, h]}],
        )
    by = int(round(h * 0.90))
    return (
        [int(w * 0.05), int(h * 0.08), int(w * 0.90), int(h * 0.82)],
        [{"label": "default_16x9_bottom_10pct", "bbox": [0, by, w, h - by]}],
    )


def _parse_ass_minimal(ass_path: Path) -> dict[str, Any]:
    info: dict[str, Any] = {"play_res_x": 1080, "play_res_y": 1920, "styles": {}, "events": []}
    if not ass_path.is_file():
        return info
    sec, s_fmt, e_fmt = "", [], []
    for raw in ass_path.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith(";"):
            continue
        if line.startswith("[") and line.endswith("]"):
            sec = line.lower()
            continue
        if sec == "[script info]" and ":" in line:
            k, v = line.split(":", 1)
            if k.strip().lower() == "playresx":
                info["play_res_x"] = int(float(v.strip()))
            elif k.strip().lower() == "playresy":
                info["play_res_y"] = int(float(v.strip()))
        elif sec == "[v4+ styles]":
            if line.lower().startswith("format:"):
                s_fmt = [x.strip().lower() for x in line.split(":", 1)[1].split(",")]
            elif line.lower().startswith("style:"):
                row = dict(zip(s_fmt, [x.strip() for x in line.split(":", 1)[1].split(",")]))
                info["styles"][row.get("name", "Default")] = row
        elif sec == "[events]":
            if line.lower().startswith("format:"):
                e_fmt = [x.strip().lower() for x in line.split(":", 1)[1].split(",")]
            elif line.lower().startswith("dialogue:"):
                vals = line.split(":", 1)[1].strip().split(",", maxsplit=max(0, len(e_fmt) - 1))
                row = dict(zip(e_fmt, vals))
                txt = re.sub(r"\{[^}]*\}", "", row.get("text", "")).replace("\\N", "\n").strip()
                if txt:
                    def _t(s: str) -> float:
                        p = s.strip().split(":")
                        return int(p[0]) * 3600 + int(p[1]) * 60 + float(p[2]) if len(p) == 3 else 0.0
                    info["events"].append({"start": _t(row.get("start", "0:00:00.00")),
                                           "end": _t(row.get("end", "0:00:03.00")),
                                           "style": row.get("style", "Main"), "text": txt})
    return info


def _subtitle_boxes(
    timeline: dict[str, Any] | None,
    receipt: dict[str, Any] | None,
    w: int,
    h: int,
    dur: float,
    repo_root: Path,
) -> list[dict[str, Any]]:
    sub_cfg = (timeline or {}).get("subtitles") or {}
    sub_path = sub_cfg.get("path")
    sub_win = (0.0, dur)
    if not sub_path and receipt and isinstance(receipt.get("assets_used"), list):
        sub_item = next((x for x in receipt["assets_used"] if x.get("role_in_edit") == "subtitle"), None)
        if sub_item:
            sub_path = sub_item.get("relative_path")
            tw = sub_item.get("timeline_window_sec")
            if isinstance(tw, list) and len(tw) == 2:
                sub_win = (float(tw[0]), float(tw[1]))
    ass_info = _parse_ass_minimal(_resolve_path(sub_path, repo_root)) if sub_path else {
        "play_res_x": w, "play_res_y": h, "styles": {}, "events": []
    }
    events = list(sub_cfg.get("lines") or []) if sub_cfg.get("lines") else list(ass_info["events"])
    if not events and sub_path:
        events = [{"start": sub_win[0], "end": sub_win[1], "style": "Main", "text": "字幕安全区样本"}]
    scale_y = h / max(1, int(ass_info["play_res_y"]))
    styles = ass_info["styles"]
    default_st = next(iter(styles.values()), {})
    boxes: list[dict[str, Any]] = []
    for ev in events:
        txt = str(ev.get("text") or "").strip()
        if not txt:
            continue
        st = styles.get(ev.get("style", "Main"), default_st)
        fs = max(24, int(round(float(st.get("fontsize", 58)) * scale_y)))
        margin_v = int(round(float(st.get("marginv", 120)) * scale_y))
        align = int(float(st.get("alignment", 2)))
        lines = txt.splitlines() or [txt]
        max_chars = max(len(ln) for ln in lines)
        est_w = min(w - 64, max(fs * 2, int(round(max_chars * fs * 0.88))))
        est_h = int(round(len(lines) * fs * 1.2 + max(0, len(lines) - 1) * 10))
        x = max(32, (w - est_w) // 2)
        if align in (7, 8, 9):
            y = max(32, margin_v)
        elif align in (4, 5, 6):
            y = (h - est_h) // 2
        else:
            y = max(32, min(h - est_h - 48, h - margin_v - est_h))
        boxes.append({"start": float(ev.get("start", 0.0)), "end": float(ev.get("end", dur)),
                      "bbox": [x, y, est_w, est_h], "text": txt[:28]})
    return boxes


def _overlay_boxes(
    timeline: dict[str, Any] | None,
    receipt: dict[str, Any] | None,
    w: int,
    h: int,
    dur: float,
    repo_root: Path,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    if timeline is not None:
        raw_ovs = (timeline.get("overlays") or [])
    elif receipt and isinstance(receipt.get("assets_used"), list):
        raw_ovs = [
            {"path": x.get("relative_path"), "start": (x.get("timeline_window_sec") or [0.0, dur])[0],
             "end": (x.get("timeline_window_sec") or [0.0, dur])[1]}
            for x in receipt["assets_used"] if x.get("role_in_edit") == "overlay"
        ]
    else:
        raw_ovs = []
    for ov in raw_ovs:
        rel = str(ov.get("path") or "")
        ox, oy = int(ov.get("x", 0)), int(ov.get("y", 0))
        ow, oh = int(ov.get("width") or w), int(ov.get("height") or h)
        is_full = (ox == 0 and oy == 0 and ow >= w * 0.92 and oh >= h * 0.92)
        if is_full and rel.startswith(AMBIENT_OVERLAY_PREFIXES):
            continue
        bbox = [ox, oy, ow, oh]
        if is_full and rel:
            meta = _load_json(Path(f"{_resolve_path(rel, repo_root)}.meta.json")) or {}
            mt = meta.get("measured_tech") or {}
            cand = mt.get("text_safe_bbox_px") or mt.get("content_bbox_px")
            if isinstance(cand, list) and len(cand) == 4:
                bbox = [int(v) for v in cand]
            elif not rel.startswith(("22_", "24_", "30_", "42_", "46_")):
                continue
        s = max(0.0, float(ov.get("start", 0.0)))
        e = min(dur, float(ov["end"])) if ov.get("end") is not None else min(
            dur, s + float(ov.get("duration") or dur)
        )
        out.append({"start": s, "end": e, "bbox": bbox, "path": rel})
    return out


def _pick_font(size: int) -> Any:
    from PIL import ImageFont
    for fp in FONT_CANDIDATES:
        if os.path.isfile(fp):
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _dashed_rect(draw: Any, rect: list[int], color: tuple[int, int, int], width: int = 2, dash: int = 8) -> None:
    x, y, rw, rh = rect
    x2, y2 = x + rw, y + rh
    for cx in range(x, x2, dash * 2):
        draw.line([(cx, y), (min(x2, cx + dash), y)], fill=color, width=width)
        draw.line([(cx, y2), (min(x2, cx + dash), y2)], fill=color, width=width)
    for cy in range(y, y2, dash * 2):
        draw.line([(x, cy), (x, min(y2, cy + dash))], fill=color, width=width)
        draw.line([(x2, cy), (x2, min(y2, cy + dash))], fill=color, width=width)


def _render_contact_sheet(
    out_png: Path,
    frame_imgs: list[tuple[dict[str, Any], Any]],
    video_name: str,
    w: int,
    h: int,
    dur: float,
    profile_id: str | None,
    verdict: str,
    safe_bbox: list[int],
    danger_zones: list[dict[str, Any]],
) -> None:
    from PIL import Image, ImageDraw

    cols = 3
    rows = max(1, min(3, math.ceil(len(frame_imgs) / cols)))
    tile_w = 340 if h >= w else 440
    tile_h = max(180, int(round(tile_w * h / max(1, w))))
    pad, hdr_h = 16, 56
    sheet_w = cols * tile_w + (cols + 1) * pad
    sheet_h = hdr_h + rows * tile_h + (rows + 1) * pad

    sheet = Image.new("RGB", (sheet_w, sheet_h), (18, 20, 26))
    draw = ImageDraw.Draw(sheet)
    f_hdr, f_lbl = _pick_font(20), _pick_font(15)
    v_col = (72, 214, 130) if verdict == "PASS" else ((246, 186, 62) if verdict == "WARN" else (240, 82, 82))
    draw.rectangle([0, 0, sheet_w, hdr_h], fill=(26, 30, 40))
    draw.text((pad, 16), f"[{verdict}] {video_name}  {w}x{h}  {dur:.2f}s  profile={profile_id or 'auto'}",
              font=f_hdr, fill=v_col)

    sx, sy = tile_w / max(1, w), tile_h / max(1, h)
    for idx, (meta, img) in enumerate(frame_imgs[: cols * rows]):
        r, c = divmod(idx, cols)
        ox, oy = pad + c * (tile_w + pad), hdr_h + pad + r * (tile_h + pad)
        tile = img.resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        sheet.paste(tile, (ox, oy))

        for dz in danger_zones:
            bx, by, bw, bh = dz["bbox"]
            _dashed_rect(draw, [ox + int(bx * sx), oy + int(by * sy), int(bw * sx), int(bh * sy)], (235, 86, 86), 2, 7)
        sb = safe_bbox
        _dashed_rect(draw, [ox + int(sb[0] * sx), oy + int(sb[1] * sy), int(sb[2] * sx), int(sb[3] * sy)],
                     (64, 224, 176), 2, 8)
        if meta.get("is_story_clue"):
            px, py, pw, ph = PROP_FOCUS_NORM
            _dashed_rect(draw, [ox + int(px * tile_w), oy + int(py * tile_h), int(pw * tile_w), int(ph * tile_h)],
                         (248, 208, 72), 2, 6)

        tc = f"#{idx + 1} t={meta['t']:.2f}s"
        draw.rectangle([ox, oy, ox + tile_w, oy + 26], fill=(12, 14, 18))
        draw.text((ox + 8, oy + 5), tc, font=f_lbl, fill=(240, 244, 250))
        st_txt = "DARK" if meta["is_dead_black"] else ("CLIP" if meta["clip_pct"] >= 18.0 else "OK")
        st_col = (240, 82, 82) if st_txt != "OK" else (72, 214, 130)
        draw.text((ox + tile_w - 58, oy + 5), st_txt, font=f_lbl, fill=st_col)

        draw.rectangle([ox, oy + tile_h - 26, ox + tile_w, oy + tile_h], fill=(12, 14, 18))
        draw.text((ox + 8, oy + tile_h - 21), f"Y={meta['mean_luma']:.1f}  Clip={meta['clip_pct']:.1f}%",
                  font=f_lbl, fill=(224, 230, 240))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png, "PNG")


def inspect_video_frames(
    video_path: Path | str,
    *,
    profile: dict[str, Any] | None = None,
    profile_path: Path | str | None = None,
    timeline: dict[str, Any] | None = None,
    timeline_path: Path | str | None = None,
    receipt: dict[str, Any] | None = None,
    receipt_path: Path | str | None = None,
    contact_sheet_out: Path | str | None = None,
    max_frames: int = 9,
    repo_root: Path | None = None,
    ffmpeg_bin: str | None = None,
    ffprobe_bin: str | None = None,
) -> dict[str, Any]:
    import numpy as np
    from PIL import Image

    video = Path(video_path).expanduser().resolve()
    if not video.is_file():
        raise FileNotFoundError(f"Video file not found: {video}")
    root = (repo_root or _default_repo_root()).resolve()
    ff = ffmpeg_bin or _bin("ffmpeg")
    fp = ffprobe_bin or _bin("ffprobe")

    prof = profile if profile is not None else _load_json(profile_path)
    tl = timeline if timeline is not None else _load_json(timeline_path)
    rec_explicit = receipt is not None or receipt_path is not None
    rec = receipt if receipt is not None else _load_json(receipt_path)
    if rec is None and tl is None:
        sibling_rec = Path(f"{video}.receipt.json")
        if sibling_rec.is_file():
            rec = _load_json(sibling_rec)

    vinfo = _probe_video(video, fp)
    w, h, dur = vinfo["width"], vinfo["height"], vinfo["duration_sec"]
    shots = _shot_windows(tl, rec if (rec_explicit or tl is None) else None, dur, root)
    plan = _plan_timestamps(shots, dur, max_frames)
    safe_bbox, danger_zones = _resolve_zones(prof, w, h)
    prop_focus_px = [int(round(w * PROP_FOCUS_NORM[0])), int(round(h * PROP_FOCUS_NORM[1])),
                     int(round(w * PROP_FOCUS_NORM[2])), int(round(h * PROP_FOCUS_NORM[3]))]

    frames: list[dict[str, Any]] = []
    frame_imgs: list[tuple[dict[str, Any], Any]] = []
    with tempfile.TemporaryDirectory(prefix="ai_vqc_") as tmpd:
        for i, item in enumerate(plan):
            png = Path(tmpd) / f"f_{i:02d}.png"
            cp = subprocess.run(
                [ff, "-hide_banner", "-loglevel", "error", "-ss", f"{item['t']:.3f}",
                 "-i", str(video), "-frames:v", "1", "-f", "image2", str(png)],
                capture_output=True, text=True,
            )
            if cp.returncode != 0 or not png.is_file():
                continue
            img = Image.open(png).convert("RGB")
            arr = np.asarray(img, dtype=np.float32)
            luma = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
            mean_y = float(luma.mean())
            clip_pct = float((luma > 250.0).mean() * 100.0)
            is_int = (0.6 < item["t"] < dur - 0.6) if dur > 1.2 else True
            frec = {
                "index": len(frames), "t": item["t"], "source": item["source"], "shot_index": item["shot_index"],
                "is_story_clue": bool(item["is_story_clue"]), "is_interior": is_int,
                "mean_luma": round(mean_y, 2), "p95_luma": round(float(np.percentile(luma, 95)), 2),
                "clip_pct": round(clip_pct, 2), "is_dead_black": bool(is_int and mean_y < 3.5),
            }
            frames.append(frec)
            if contact_sheet_out:
                frame_imgs.append((frec, img.copy()))
            img.close()

    if not frames:
        raise RuntimeError(f"Failed to extract any frames from {video}")

    # 1. Highlight Overexposure / Screen-Blend Clipping
    max_clip = max(f["clip_pct"] for f in frames)
    clip_st = "PASS" if max_clip < 18.0 else ("WARN" if max_clip <= 35.0 else "FAIL")

    # 2. Dead-Black Frame Detection
    dead_blacks = [{"index": f["index"], "t": f["t"], "mean_luma": f["mean_luma"]} for f in frames if f["is_dead_black"]]
    black_st = "PASS" if not dead_blacks else "FAIL"

    # 3. Safe-Zone & Subject/Subtitle Occlusion Check
    clue_windows = [(sh["start"], sh["end"]) for sh in shots if sh["is_story_clue"]]
    sub_boxes = _subtitle_boxes(tl, rec, w, h, dur, root)
    ov_boxes = _overlay_boxes(tl, rec, w, h, dur, root)
    issues: list[dict[str, Any]] = []

    def _audit_box(kind_prefix: str, box: list[int], win: tuple[float, float], label: str) -> None:
        area = max(1, box[2] * box[3])
        for dz in danger_zones:
            inter = _rect_intersection(box, dz["bbox"])
            ratio = inter / area
            if ratio >= 0.02:
                issues.append({"kind": f"{kind_prefix}_in_ui_danger_zone", "zone": dz["label"],
                               "overlap_pct": round(ratio * 100.0, 1), "window": [round(win[0], 2), round(win[1], 2)],
                               "bbox_px": box, "label": label})
        for cw in clue_windows:
            if _time_overlaps(win, cw):
                inter = _rect_intersection(box, prop_focus_px)
                ratio = inter / area
                if ratio >= 0.02:
                    issues.append({"kind": f"{kind_prefix}_occludes_story_clue_prop", "zone": "cat27_prop_center",
                                   "overlap_pct": round(ratio * 100.0, 1), "window": [round(win[0], 2), round(win[1], 2)],
                                   "bbox_px": box, "prop_focus_px": prop_focus_px, "label": label})

    for sb in sub_boxes:
        _audit_box("subtitle", sb["bbox"], (sb["start"], sb["end"]), sb["text"])
    for ob in ov_boxes:
        _audit_box("overlay", ob["bbox"], (ob["start"], ob["end"]), Path(ob["path"]).name)

    max_ov = max((x["overlap_pct"] for x in issues), default=0.0)
    occl_st = "FAIL" if max_ov >= 25.0 else ("WARN" if issues else "PASS")

    # 4. Cut-to-Cut Luma Continuity
    deltas = [round(abs(frames[i]["mean_luma"] - frames[i - 1]["mean_luma"]), 2) for i in range(1, len(frames))]
    max_delta = max(deltas) if deltas else 0.0
    cont_st = "PASS" if max_delta <= 110.0 else "WARN"

    checks = [
        {"id": "visual_highlight_clipping", "status": clip_st, "expected": "< 18% pixels Y>250 (FAIL > 35%)",
         "actual": {"max_clip_pct": round(max_clip, 2), "frames_checked": len(frames)},
         "message": "" if clip_st == "PASS" else f"peak highlight clip {max_clip:.1f}%"},
        {"id": "visual_dead_black_frames", "status": black_st, "expected": "0 interior frames with mean_luma < 3.5",
         "actual": {"dead_black_count": len(dead_blacks), "flagged": dead_blacks},
         "message": "" if black_st == "PASS" else f"{len(dead_blacks)} dead-black interior frame(s)"},
        {"id": "visual_safe_zone_occlusion", "status": occl_st,
         "expected": "subtitles & graphic overlays clear of UI danger zones and 27_ prop center",
         "actual": {"issue_count": len(issues), "max_overlap_pct": max_ov, "issues": issues[:12],
                    "safe_bbox_px": safe_bbox, "danger_zones": danger_zones, "prop_focus_px": prop_focus_px},
         "message": "" if not issues else f"{len(issues)} overlap(s), max {max_ov:.1f}%"},
        {"id": "visual_luma_continuity", "status": cont_st, "expected": "max delta_luma <= 110",
         "actual": {"max_delta_luma": round(max_delta, 2), "deltas": deltas},
         "message": "" if cont_st == "PASS" else f"abrupt luma jump {max_delta:.1f}"},
    ]

    fails = [c["id"] for c in checks if c["status"] == "FAIL"]
    warns = [c["id"] for c in checks if c["status"] == "WARN"]
    verdict = "FAIL" if fails else ("WARN" if warns else "PASS")

    sheet_saved: str | None = None
    if contact_sheet_out:
        out_png = Path(contact_sheet_out).expanduser().resolve()
        _render_contact_sheet(out_png, frame_imgs, video.name, w, h, dur,
                              (prof or {}).get("profile_id"), verdict, safe_bbox, danger_zones)
        sheet_saved = str(out_png)

    return {
        "tool": "ai_visual_frame_inspector.py", "version": TOOL_VERSION,
        "generated_at": _dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "input": str(video), "video": vinfo, "verdict": verdict,
        "failed_checks": fails, "warn_checks": warns, "frames_sampled": len(frames),
        "contact_sheet_path": sheet_saved, "frames": frames, "checks": checks,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Visual Frame Contact-Sheet & Anti-Occlusion Inspector.")
    ap.add_argument("video", help="Input MP4/MOV video path.")
    ap.add_argument("--profile", default=None, help="Optional pub_profile_*.json for UI safe/danger zones.")
    ap.add_argument("--timeline", default=None, help="Optional .edit.json timeline for shots/subtitles/overlays.")
    ap.add_argument("--receipt", default=None, help="Optional <video>.receipt.json provenance file.")
    ap.add_argument("--contact-sheet-out", default=None, help="Output path for annotated 3x3 Contact Sheet PNG.")
    ap.add_argument("--max-frames", type=int, default=9, help="Maximum representative frames to sample (1..9).")
    ap.add_argument("--out", default=None, help="Write JSON report to path (default: stdout).")
    ap.add_argument("--quiet", action="store_true", help="Suppress stderr verdict line.")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    a = parse_args(argv)
    try:
        rep = inspect_video_frames(
            a.video, profile_path=a.profile, timeline_path=a.timeline, receipt_path=a.receipt,
            contact_sheet_out=a.contact_sheet_out, max_frames=a.max_frames,
        )
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    txt = json.dumps(rep, ensure_ascii=False, indent=2)
    if a.out:
        Path(a.out).expanduser().write_text(txt + "\n", encoding="utf-8")
    else:
        print(txt)
    if not a.quiet:
        print(f"[{rep['verdict']}] visual_inspect {Path(a.video).name}: frames={rep['frames_sampled']} "
              f"fails={rep['failed_checks']} warns={rep['warn_checks']}", file=sys.stderr)
    return 2 if rep["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
