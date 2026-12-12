#!/usr/bin/env python3
"""Audio multi-track mixing (voiceover + BGM/ambience/rhythm/SFX), EBU R128 mastering,
and ASS subtitle rendering helpers for ai_timeline_renderer.py.

Keeps audio graph construction (foreground voiceover with optional room_ir afir stereo
convolution, BGM with timed ducking, ambience bed, rhythm bus, peak-aligned SFX/stingers,
loudnorm -14 LUFS + alimiter) and ASS subtitle burn-in (native libass when available,
clean Pillow RGBA PNG overlay fallback otherwise) modular and easy to test independently.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path
from typing import Any

FONT_CANDIDATES = [
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
]


def load_sidecar_meta(asset_path: Path) -> dict[str, Any]:
    """Load sibling <filename>.meta.json if present, else empty dict."""
    meta_path = Path(f"{asset_path}.meta.json")
    if meta_path.is_file():
        try:
            import json
            with meta_path.open("r", encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            return {}
    return {}


def ffmpeg_has_filter(ffmpeg_bin: str, filter_name: str) -> bool:
    try:
        out = subprocess.check_output(
            [ffmpeg_bin, "-hide_banner", "-filters"],
            stderr=subprocess.DEVNULL,
            text=True,
        )
        pat = re.compile(rf"\s{re.escape(filter_name)}\s")
        return bool(pat.search(out))
    except Exception:
        return False


def _duck_volume_expr(base_gain_db: float, duck_windows: list[dict[str, Any]]) -> str:
    """Build smooth per-frame FFmpeg volume expression combining base gain + duck windows."""
    base_lin = 10.0 ** (base_gain_db / 20.0)
    if not duck_windows:
        return f"{base_lin:.6f}"
    factors: list[str] = []
    for win in duck_windows:
        s = float(win.get("start", 0.0))
        e = float(win.get("end", s + 1.0))
        duck_db = float(win.get("duck_db", -6.0))
        ramp = max(0.05, float(win.get("ramp_sec", 0.25)))
        duck_lin = 10.0 ** (duck_db / 20.0)
        delta = 1.0 - duck_lin
        # Smooth linear ramp-in [s-ramp, s], hold [s, e], ramp-out [e, e+ramp]
        s0 = max(0.0, s - ramp)
        e1 = e + ramp
        expr = (
            f"if(between(t,{s:.3f},{e:.3f}),{duck_lin:.5f},"
            f"if(between(t,{s0:.3f},{s:.3f}),1-{delta:.5f}*(t-{s0:.3f})/{max(0.01, s-s0):.3f},"
            f"if(between(t,{e:.3f},{e1:.3f}),{duck_lin:.5f}+{delta:.5f}*(t-{e:.3f})/{ramp:.3f},1)))"
        )
        factors.append(f"({expr})")
    return f"{base_lin:.6f}*{'*'.join(factors)}"


def resolve_audio_path(raw_path: str | Path, repo_root: Path) -> Path:
    """Resolve either an existing external absolute path or a repo-relative asset path."""
    p = Path(str(raw_path)).expanduser()
    if p.is_absolute():
        return p.resolve()
    return (repo_root / p).resolve()


def normalize_voiceover_specs(vo_cfg: Any) -> list[dict[str, Any]]:
    """Normalize audio.voiceover (single dict or list of dicts) into a list of clip dicts."""
    if not vo_cfg:
        return []
    if isinstance(vo_cfg, dict):
        return [vo_cfg]
    if isinstance(vo_cfg, list):
        return [item for item in vo_cfg if isinstance(item, dict)]
    return []


def resolve_at_time(at_val: Any, cut_points: list[float]) -> float:
    """Resolve numeric timestamp or 'cut:N' (1-based) cut marker."""
    if isinstance(at_val, (int, float)):
        return max(0.0, float(at_val))
    s = str(at_val).strip().lower()
    if s.startswith("cut:"):
        idx = int(s.split(":", 1)[1]) - 1
        if 0 <= idx < len(cut_points):
            return max(0.0, cut_points[idx])
        return 0.0
    if s == "end":
        return cut_points[-1] if cut_points else 0.0
    return max(0.0, float(s))


def build_audio_filtergraph(
    *,
    audio_cfg: dict[str, Any],
    repo_root: Path,
    total_duration: float,
    cut_points: list[float],
    extra_audio_events: list[dict[str, Any]],
    next_input_idx: int,
) -> tuple[list[str], list[str], str, int]:
    """Build FFmpeg input args + filter_complex lines for 4-track audio mastering.

    Returns (input_args, filter_lines, out_label, new_next_input_idx).
    """
    input_args: list[str] = []
    filter_lines: list[str] = []
    idx = next_input_idx

    # Base silent clock track locks exact stereo 48kHz total_duration
    base_label = "[a_clock]"
    filter_lines.append(
        f"anullsrc=channel_layout=stereo:sample_rate=48000,atrim=0:{total_duration:.4f},asetpts=PTS-STARTPTS{base_label}"
    )
    mix_labels: list[str] = [base_label]

    # Foreground Track 0: First-class voiceover (single dict or list of dicts; repo-relative or external path)
    vo_specs = normalize_voiceover_specs(audio_cfg.get("voiceover"))
    for vi, vo in enumerate(vo_specs):
        if not vo.get("path"):
            continue
        vo_path = resolve_audio_path(vo["path"], repo_root)
        if not vo_path.is_file():
            raise FileNotFoundError(f"Voiceover asset missing: {vo_path}")
        meta = load_sidecar_meta(vo_path)
        comp = meta.get("compositing") or {}
        gain_db = float(
            vo["gain_db"]
            if vo.get("gain_db") is not None
            else (comp.get("recommended_gain_db") if comp.get("recommended_gain_db") is not None else 0.0)
        )
        trim_start = max(0.0, float(vo.get("trim_start", 0.0)))
        start_at = max(0.0, float(vo.get("start", 0.0)))
        if start_at >= total_duration - 0.02:
            continue
        remain = max(0.05, total_duration - start_at)
        eff_dur = min(float(vo["duration"]), remain) if vo.get("duration") is not None else remain
        fade_in = max(0.0, float(vo.get("fade_in", 0.0)))
        fade_out = max(0.0, float(vo.get("fade_out", 0.0)))

        if trim_start > 0.0:
            input_args.extend(["-ss", f"{trim_start:.4f}"])
        input_args.extend(["-i", str(vo_path)])
        vo_in_i = idx
        idx += 1

        post_chain = [f"volume={gain_db:.2f}dB"]
        if fade_in > 0.0:
            post_chain.append(f"afade=t=in:st=0:d={min(fade_in, eff_dur * 0.4):.3f}")
        if fade_out > 0.0:
            fout_d = min(fade_out, eff_dur * 0.45)
            post_chain.append(f"afade=t=out:st={max(0.0, eff_dur - fout_d):.3f}:d={fout_d:.3f}")
        if start_at > 0.001:
            ms = int(round(start_at * 1000))
            post_chain.append(f"adelay={ms}|{ms}")

        out_lbl = f"[a_vo_{vi}]"
        room_ir = vo.get("room_ir")
        if room_ir:
            ir_path = resolve_audio_path(room_ir, repo_root)
            if not ir_path.is_file():
                raise FileNotFoundError(f"Voiceover room_ir asset missing: {ir_path}")
            input_args.extend(["-i", str(ir_path)])
            ir_in_i = idx
            idx += 1
            dry_lbl = f"[a_vo_dry_{vi}]"
            ir_lbl = f"[a_vo_ir_{vi}]"
            filter_lines.append(
                f"[{vo_in_i}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                f"atrim=0:{eff_dur:.4f},asetpts=PTS-STARTPTS{dry_lbl}"
            )
            filter_lines.append(
                f"[{ir_in_i}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo{ir_lbl}"
            )
            conv_chain = ["afir=dry=10:wet=3", f"atrim=0:{eff_dur:.4f}", "asetpts=PTS-STARTPTS", *post_chain]
            filter_lines.append(f"{dry_lbl}{ir_lbl}{','.join(conv_chain)}{out_lbl}")
        else:
            vo_chain = [
                "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo",
                f"atrim=0:{eff_dur:.4f}",
                "asetpts=PTS-STARTPTS",
                *post_chain,
            ]
            filter_lines.append(f"[{vo_in_i}:a]{','.join(vo_chain)}{out_lbl}")
        mix_labels.append(out_lbl)

    def _add_bed_track(cfg: dict[str, Any] | None, tag: str, default_db: float, default_loop: bool) -> None:
        nonlocal idx
        if not cfg or not cfg.get("path"):
            return
        asset_path = (repo_root / cfg["path"]).resolve()
        if not asset_path.is_file():
            raise FileNotFoundError(f"Audio asset missing: {asset_path}")
        meta = load_sidecar_meta(asset_path)
        comp = meta.get("compositing") or {}
        mt = meta.get("measured_tech") or {}
        gain_db = float(
            cfg.get("gain_db")
            if cfg.get("gain_db") is not None
            else (comp.get("recommended_gain_db") if comp.get("recommended_gain_db") is not None else default_db)
        )
        trim_start = float(cfg.get("trim_start", 0.0))
        dur = float(cfg.get("duration") or total_duration)
        start_at = float(cfg.get("start", 0.0))
        src_dur = float(mt.get("duration_sec") or 0.0)
        want_loop = bool(cfg.get("loop", default_loop or (src_dur > 0 and (src_dur - trim_start) < dur)))
        fade_in = float(cfg.get("fade_in", 0.35))
        fade_out = float(cfg.get("fade_out", 0.8))
        duck_windows = list(cfg.get("duck_windows") or [])

        if want_loop:
            input_args.extend(["-stream_loop", "-1"])
        if trim_start > 0.0:
            input_args.extend(["-ss", f"{trim_start:.4f}"])
        input_args.extend(["-i", str(asset_path)])
        in_i = idx
        idx += 1

        chain = [
            f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo",
            f"atrim=0:{max(0.05, min(dur, total_duration - start_at)):.4f}",
            "asetpts=PTS-STARTPTS",
        ]
        if duck_windows:
            expr = _duck_volume_expr(gain_db, duck_windows)
            chain.append(f"volume='{expr}':eval=frame")
        else:
            chain.append(f"volume={gain_db:.2f}dB")

        eff_dur = max(0.05, min(dur, total_duration - start_at))
        if fade_in > 0.0:
            chain.append(f"afade=t=in:st=0:d={min(fade_in, eff_dur * 0.4):.3f}")
        if fade_out > 0.0:
            fout_d = min(fade_out, eff_dur * 0.45)
            chain.append(f"afade=t=out:st={max(0.0, eff_dur - fout_d):.3f}:d={fout_d:.3f}")
        if start_at > 0.001:
            ms = int(round(start_at * 1000))
            chain.append(f"adelay={ms}|{ms}")
        out_lbl = f"[{tag}]"
        filter_lines.append(f"[{in_i}:a]{','.join(chain)}{out_lbl}")
        mix_labels.append(out_lbl)

    # Track 1: BGM / Score
    bgm_cfg = audio_cfg.get("bgm") or audio_cfg.get("music")
    _add_bed_track(bgm_cfg, "a_bgm", default_db=-18.0, default_loop=False)

    # Track 2: Ambience Bed
    _add_bed_track(audio_cfg.get("ambience"), "a_amb", default_db=-26.0, default_loop=True)

    # Track 3: Optional Rhythm / Drum Loop
    _add_bed_track(audio_cfg.get("rhythm") or audio_cfg.get("drums"), "a_rhythm", default_db=-14.0, default_loop=True)

    # Track 4: Timestamped SFX / Stingers + Transition Audio Events
    all_sfx = list(audio_cfg.get("sfx") or []) + list(extra_audio_events)
    for k, ev in enumerate(all_sfx):
        if not ev or not ev.get("path"):
            continue
        asset_path = (repo_root / ev["path"]).resolve()
        if not asset_path.is_file():
            raise FileNotFoundError(f"SFX asset missing: {asset_path}")
        meta = load_sidecar_meta(asset_path)
        comp = meta.get("compositing") or {}
        mt = meta.get("measured_tech") or {}
        gain_db = float(
            ev.get("gain_db")
            if ev.get("gain_db") is not None
            else (comp.get("recommended_gain_db") if comp.get("recommended_gain_db") is not None else -10.0)
        )
        at_sec = resolve_at_time(ev.get("at", 0.0), cut_points)
        align_peak = bool(ev.get("align_peak", True))
        sync_peak = float(mt.get("sync_peak_sec") or 0.0)
        start_sec = at_sec - sync_peak if align_peak else at_sec
        trim_in = 0.0
        if start_sec < 0.0:
            trim_in = -start_sec
            start_sec = 0.0
        if start_sec >= total_duration - 0.02:
            continue

        if trim_in > 0.0:
            input_args.extend(["-ss", f"{trim_in:.4f}"])
        input_args.extend(["-i", str(asset_path)])
        in_i = idx
        idx += 1

        max_len = ev.get("duration")
        remain = max(0.05, total_duration - start_sec)
        clip_len = min(float(max_len), remain) if max_len else remain
        chain = [
            "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo",
            f"atrim=0:{clip_len:.4f}",
            "asetpts=PTS-STARTPTS",
            f"volume={gain_db:.2f}dB",
        ]
        if start_sec > 0.001:
            ms = int(round(start_sec * 1000))
            chain.append(f"adelay={ms}|{ms}")
        out_lbl = f"[a_sfx_{k}]"
        filter_lines.append(f"[{in_i}:a]{','.join(chain)}{out_lbl}")
        mix_labels.append(out_lbl)

    # Mix all stems & master with EBU R128 loudnorm + alimiter
    master_cfg = audio_cfg.get("master") or {}
    target_i = float(master_cfg.get("target_lufs", -14.0))
    target_tp = float(master_cfg.get("true_peak_db", -1.5))
    target_lra = float(master_cfg.get("lra", 11.0))
    lim_lin = min(0.95, 10.0 ** ((target_tp - 0.4) / 20.0))

    if len(mix_labels) == 1:
        filter_lines.append(f"{mix_labels[0]}anull[a_out]")
    else:
        joined = "".join(mix_labels)
        filter_lines.append(
            f"{joined}amix=inputs={len(mix_labels)}:duration=first:normalize=0:dropout_transition=0,"
            f"loudnorm=I={target_i:.1f}:TP={target_tp:.1f}:LRA={target_lra:.1f},"
            f"alimiter=limit={lim_lin:.4f}:attack=5:release=50:level=false,"
            f"atrim=0:{total_duration:.4f},asetpts=PTS-STARTPTS[a_out]"
        )
    return input_args, filter_lines, "[a_out]", idx


# ---- ASS Subtitle Parser & Pillow Fallback Renderer ----

def _ass_time_to_sec(ts: str) -> float:
    parts = ts.strip().split(":")
    if len(parts) != 3:
        return 0.0
    return int(parts[0]) * 3600.0 + int(parts[1]) * 60.0 + float(parts[2])


def _ass_color_to_rgba(color_str: str, fallback: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    s = color_str.strip().upper().replace("&H", "").rstrip("&")
    if len(s) == 6:
        bb, gg, rr = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
        return (rr, gg, bb, 255)
    if len(s) == 8:
        aa, bb, gg, rr = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), int(s[6:8], 16)
        return (rr, gg, bb, 255 - aa)
    return fallback


def parse_ass_file(ass_path: Path) -> dict[str, Any]:
    info: dict[str, Any] = {"play_res_x": 1080, "play_res_y": 1920, "styles": {}, "events": []}
    if not ass_path.is_file():
        return info
    section = ""
    style_fmt: list[str] = []
    event_fmt: list[str] = []
    with ass_path.open("r", encoding="utf-8-sig", errors="ignore") as fh:
        for raw in fh:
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
                        info["events"].append(
                            {
                                "start": _ass_time_to_sec(row.get("start", "0:00:00.00")),
                                "end": _ass_time_to_sec(row.get("end", "0:00:03.00")),
                                "style": row.get("style", "Main"),
                                "text": text,
                            }
                        )
    return info


def _pick_font(size: int) -> Any:
    from PIL import ImageFont

    for fp in FONT_CANDIDATES:
        if os.path.isfile(fp):
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_subtitles_to_pngs(
    sub_cfg: dict[str, Any],
    repo_root: Path,
    canvas_w: int,
    canvas_h: int,
    tmp_dir: Path,
) -> list[dict[str, Any]]:
    """Render ASS events (or inline lines styled by ASS preset) to timed RGBA PNGs."""
    from PIL import Image, ImageDraw

    ass_info: dict[str, Any] = {"play_res_x": canvas_w, "play_res_y": canvas_h, "styles": {}, "events": []}
    if sub_cfg.get("path"):
        ass_path = resolve_audio_path(sub_cfg["path"], repo_root)
        if ass_path.is_file():
            ass_info = parse_ass_file(ass_path)

    events = list(sub_cfg.get("lines") or []) if sub_cfg.get("lines") else list(ass_info["events"])
    if not events:
        return []

    scale_y = canvas_h / max(1, int(ass_info["play_res_y"]))
    styles = ass_info["styles"]
    default_style = next(iter(styles.values()), {})
    rendered: list[dict[str, Any]] = []

    for i, ev in enumerate(events):
        text = str(ev.get("text", "")).strip()
        if not text:
            continue
        start = float(ev.get("start", 0.0))
        end = float(ev.get("end", start + 3.0))
        st = styles.get(ev.get("style", "Main"), default_style)

        raw_fs = float(st.get("fontsize", 58))
        font_px = max(24, int(round(raw_fs * scale_y)))
        stroke_px = max(2, int(round(float(st.get("outline", 4)) * scale_y)))
        margin_v = int(round(float(st.get("marginv", 120)) * scale_y))
        align = int(float(st.get("alignment", 2)))
        primary = _ass_color_to_rgba(st.get("primarycolour", "&H00FFFFFF"), (255, 255, 255, 255))
        outline = _ass_color_to_rgba(st.get("outlinecolour", "&H0012100E"), (18, 16, 14, 255))
        back = _ass_color_to_rgba(st.get("backcolour", "&H88000000"), (0, 0, 0, 130))
        border_style = int(float(st.get("borderstyle", 1)))

        img = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        font = _pick_font(font_px)

        bbox = draw.multiline_textbbox((0, 0), text, font=font, stroke_width=stroke_px, align="center", spacing=10)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = max(32, (canvas_w - tw) // 2)
        if align in (7, 8, 9):
            y = max(32, margin_v)
        elif align in (4, 5, 6):
            y = (canvas_h - th) // 2
        else:
            y = max(32, min(canvas_h - th - 48, canvas_h - margin_v - th))

        if border_style == 3 or sub_cfg.get("box_bg", False):
            pad_x, pad_y = 26, 14
            draw.rounded_rectangle(
                [x - pad_x, y - pad_y, x + tw + pad_x, y + th + pad_y],
                radius=14,
                fill=(back[0], back[1], back[2], max(150, back[3])),
            )

        draw.multiline_text(
            (x, y),
            text,
            font=font,
            fill=primary,
            stroke_width=stroke_px,
            stroke_fill=outline,
            align="center",
            spacing=10,
        )
        png_path = tmp_dir / f"sub_{i:03d}.png"
        img.save(png_path, "PNG")
        rendered.append({"path": png_path, "start": start, "end": end})
    return rendered
