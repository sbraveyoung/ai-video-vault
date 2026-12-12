#!/usr/bin/env python3
"""AI multi-platform transcoder: one master MP4 -> N pub_profile_*.json deliverables.

Per target profile it (1) adapts aspect ratio (blur_pad pillar/letterbox, crop, or black pad; honours a profile's
active_image_bbox_px for 2.39:1 mattes), (2) converts and tags BT.709 TV range (rejects yuvj/full-range drift),
(3) runs EBU R128 dual-pass loudnorm (measure -> linear apply) to the profile's LUFS / dBTP targets, (4) encodes
with the profile's exact ffmpeg_args (+faststart), and (5) optionally re-audits the result with
ai_prepublish_qc_gate.py. --dry-run prints the full command plan without encoding.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GATE = HERE / "ai_prepublish_qc_gate.py"


def _bin(name: str) -> str:
    brew = Path("/opt/homebrew/bin") / name
    return str(brew) if brew.exists() else (shutil.which(name) or name)


FFMPEG, FFPROBE = _bin("ffmpeg"), _bin("ffprobe")


def resolve_profiles(tokens: list[str]) -> list[Path]:
    out: list[Path] = []
    for tok in ",".join(tokens).split(","):
        tok = tok.strip()
        if not tok:
            continue
        p = Path(tok).expanduser()
        if p.is_file():
            out.append(p.resolve())
            continue
        hits = sorted(HERE.glob(f"pub_profile_{tok.zfill(2)}_*.json")) if tok.isdigit() else sorted(HERE.glob(f"pub_profile_*{tok}*.json"))
        if not hits:
            raise SystemExit(f"profile not found: {tok}")
        out.append(hits[0])
    return out


def probe_master(path: Path) -> dict:
    cp = subprocess.run([FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                        capture_output=True, text=True)
    if cp.returncode != 0:
        raise SystemExit(f"ffprobe failed on {path}: {cp.stderr.strip()[:300]}")
    d = json.loads(cp.stdout)
    v = next((s for s in d["streams"] if s.get("codec_type") == "video"), None)
    a = next((s for s in d["streams"] if s.get("codec_type") == "audio"), None)
    if v is None:
        raise SystemExit("master has no video stream")
    full_range = str(v.get("pix_fmt", "")).startswith("yuvj") or v.get("color_range") == "pc"
    return {"w": int(v["width"]), "h": int(v["height"]), "has_audio": a is not None, "full_range": full_range,
            "duration": float(d["format"].get("duration") or 0)}


def video_filter(m: dict, prof: dict, fit: str) -> str:
    W, H = prof["resolution"]["width"], prof["resolution"]["height"]
    pix = prof.get("pix_fmt", "yuv420p")
    active = prof.get("active_image_bbox_px")
    ax, ay, aw, ah = active if active else (0, 0, W, H)
    in_rng = "pc" if m["full_range"] else "tv"
    tag = f"in_range={in_rng}:out_range=tv:in_color_matrix=auto:out_color_matrix=bt709"
    src_ar, dst_ar = m["w"] / m["h"], aw / ah
    same = abs(src_ar - dst_ar) / dst_ar < 0.01
    if same or fit == "crop":
        core = f"[0:v]scale={aw}:{ah}:force_original_aspect_ratio=increase:flags=lanczos:{tag},crop={aw}:{ah}[fit]"
    elif fit == "pad_black":
        core = (f"[0:v]scale={aw}:{ah}:force_original_aspect_ratio=decrease:flags=lanczos:{tag},"
                f"pad={aw}:{ah}:(ow-iw)/2:(oh-ih)/2:black[fit]")
    else:  # blur_pad: blurred, dimmed fill behind the sharp centred image
        bw, bh = max(2, (aw // 4) // 2 * 2), max(2, (ah // 4) // 2 * 2)
        core = (f"[0:v]split=2[bgs][fgs];"
                f"[bgs]scale={bw}:{bh}:force_original_aspect_ratio=increase:{tag},crop={bw}:{bh},"
                f"boxblur=luma_radius=10:luma_power=2:chroma_radius=5:chroma_power=2,scale={aw}:{ah}:flags=bicubic,"
                f"eq=brightness=-0.05:saturation=0.85[bg];"
                f"[fgs]scale={aw}:{ah}:force_original_aspect_ratio=decrease:flags=lanczos:{tag}[fg];"
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2[fit]")
    tail = f"[fit]"
    if active:
        tail += f"pad={W}:{H}:{ax}:{ay}:black,"
    else:
        tail += ""
    # setparams stamps BT.709/TV on every frame: ffmpeg 7+ encoders inherit frame colour props, and output-side
    # -color_primaries alone can be overridden by "unknown" frame tags coming out of the filtergraph.
    tail += (f"setsar=1,fps={prof['fps']},format={pix},"
             "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[vout]")
    return core + ";" + tail


def tp_target(prof: dict, margin: float) -> float:
    """AAC/lossy re-encode overshoots inter-sample peaks by ~0.3-0.8 dB, so limit below the profile ceiling."""
    return round(float(prof["true_peak_dbtp"]) - (margin if prof.get("audio_codec") != "pcm_s24le" else 0.2), 2)


def measure_loudness(master: Path, prof: dict, trim: list[str], margin: float) -> dict | None:
    af = f"loudnorm=I={prof['target_lufs']}:TP={tp_target(prof, margin)}:LRA={prof['lra_max_lu']}:print_format=json"
    cp = subprocess.run([FFMPEG, "-hide_banner", "-nostats", *trim, "-i", str(master), "-map", "0:a:0", "-af", af,
                         "-f", "null", "-"], capture_output=True, text=True, errors="replace")
    m = re.search(r"\{\s*\"input_i\".*?\}", cp.stderr, re.S)
    return json.loads(m.group(0)) if m else None


def audio_filter(prof: dict, meas: dict | None, margin: float) -> str:
    base = f"loudnorm=I={prof['target_lufs']}:TP={tp_target(prof, margin)}:LRA={prof['lra_max_lu']}"
    if meas and meas.get("input_i") not in (None, "-inf"):
        base += (f":measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}"
                 f":measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true")
    return f"[0:a:0]{base},aresample=48000,aformat=channel_layouts=stereo[aout]"


def build_cmd(master: Path, m: dict, prof: dict, out: Path, fit: str, trim: list[str], meas: dict | None,
              preset: str | None, margin: float = 1.0) -> list[str]:
    args = list(prof["ffmpeg_args"])
    if preset and "-preset" in args:
        args[args.index("-preset") + 1] = preset
    graph = video_filter(m, prof, fit)
    cmd = [FFMPEG, "-hide_banner", "-y", *trim, "-i", str(master)]
    if m["has_audio"]:
        graph += ";" + audio_filter(prof, meas, margin)
        maps = ["-map", "[vout]", "-map", "[aout]"]
    else:  # platforms expect an audio track: add digital silence (gate will flag loudness)
        cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
        maps = ["-map", "[vout]", "-map", "1:a", "-shortest"]
    return cmd + ["-filter_complex", graph, *maps, *args, "-metadata", f"comment=pub_profile={prof['profile_id']}", str(out)]


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Transcode one master to one or more pub_profile_*.json deliverables "
                                             "(BT.709 TV tagging, blur pillar/letterbox, dual-pass loudnorm).")
    ap.add_argument("master", help="Master video (MP4/MOV).")
    ap.add_argument("--profile", action="append", required=True,
                    help="Profile path, number (01) or slug fragment (douyin_9x16_1080p30). Repeatable / comma list.")
    ap.add_argument("--out-dir", default="./publish_out", help="Output directory.")
    ap.add_argument("--fit", choices=["blur_pad", "crop", "pad_black"], default="blur_pad", help="Aspect adaptation mode.")
    ap.add_argument("--start", type=float, default=None, help="Trim start seconds (slice tests).")
    ap.add_argument("--duration", type=float, default=None, help="Trim duration seconds (slice tests).")
    ap.add_argument("--preset", default=None, help="Override x264/x265 preset (e.g. veryfast for previews).")
    ap.add_argument("--single-pass", action="store_true", help="Skip loudness measurement pass (dynamic loudnorm).")
    ap.add_argument("--tp-margin", type=float, default=1.0,
                    help="dB of extra true-peak headroom below the profile ceiling for lossy codec overshoot (default 1.0).")
    ap.add_argument("--qc", action="store_true", help="Run ai_prepublish_qc_gate.py on every output.")
    ap.add_argument("--dry-run", action="store_true", help="Print the JSON command plan only.")
    return ap.parse_args()


def main() -> int:
    a = parse_args()
    master = Path(a.master).expanduser().resolve()
    if not master.is_file():
        print(f"ERROR: master not found: {master}", file=sys.stderr)
        return 1
    profiles = resolve_profiles(a.profile)
    m = probe_master(master)
    trim: list[str] = []
    if a.start is not None:
        trim += ["-ss", f"{a.start:.3f}"]
    if a.duration is not None:
        trim += ["-t", f"{a.duration:.3f}"]
    out_dir = Path(a.out_dir).expanduser().resolve()
    plan, results = [], []
    for pp in profiles:
        prof = json.loads(pp.read_text(encoding="utf-8"))
        short = prof["profile_id"].replace("pub_profile_", "")
        out = out_dir / f"{master.stem}__{short}.{prof.get('container', 'mp4')}"
        meas = None
        if m["has_audio"] and not a.single_pass and not a.dry_run:
            meas = measure_loudness(master, prof, trim, a.tp_margin)
        cmd = build_cmd(master, m, prof, out, a.fit, trim, meas, a.preset, a.tp_margin)
        entry = {"profile_id": prof["profile_id"], "output": str(out), "fit": a.fit, "loudnorm_pass1": meas,
                 "cmd": cmd}
        plan.append(entry)
        if a.dry_run:
            continue
        out_dir.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        cp = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
        entry["encode_sec"] = round(time.time() - t0, 2)
        entry["returncode"] = cp.returncode
        if cp.returncode != 0:
            entry["stderr_tail"] = cp.stderr[-1200:]
            results.append(entry)
            continue
        if a.qc:
            qc_json = out.with_suffix(".qc.json")
            q = subprocess.run([sys.executable, "-B", str(GATE), str(out), "--profile", str(pp), "--out", str(qc_json), "--quiet"],
                               capture_output=True, text=True)
            rep = json.loads(qc_json.read_text(encoding="utf-8")) if qc_json.exists() else {}
            entry["qc"] = {"verdict": rep.get("verdict"), "failed_checks": rep.get("failed_checks"),
                           "loudness": rep.get("loudness"), "report": str(qc_json), "gate_exit": q.returncode}
        results.append(entry)
    if a.dry_run:
        print(json.dumps({"dry_run": True, "master": str(master), "master_probe": m, "jobs": plan}, ensure_ascii=False, indent=2))
        return 0
    summary = {"master": str(master), "jobs": [{k: v for k, v in r.items() if k != "cmd"} for r in results]}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    bad = [r for r in results if r.get("returncode") != 0 or (a.qc and r.get("qc", {}).get("verdict") != "PASS")]
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
