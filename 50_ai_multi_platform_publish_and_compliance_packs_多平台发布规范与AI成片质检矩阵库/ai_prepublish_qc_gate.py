#!/usr/bin/env python3
"""AI pre-publish QC gate: probe an MP4/MOV against a pub_profile_*.json and emit a strict PASS/FAIL JSON report.

Checks: container + faststart (moov before mdat), codec/profile, resolution, fps (CFR), pix_fmt, BT.709 TV range,
bitrate ceiling/floor, keyframe interval, duration, file size, audio codec/rate/channels, EBU R128 integrated
loudness / true peak / LRA (ebur128 filter), volumedetect peaks, optional black/silence head scan, and the
zero-human / zero-vocal flags of a co-located .meta.json sidecar when present.
Exit codes: 0 = PASS (or --report-only), 2 = FAIL, 1 = tool/probe error.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import importlib.util
import json
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True

def _bin(name: str) -> str:
    brew = Path("/opt/homebrew/bin") / name
    return str(brew) if brew.exists() else (shutil.which(name) or name)


FFMPEG, FFPROBE = _bin("ffmpeg"), _bin("ffprobe")
TOOL_VERSION = "1.0.0"


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace")


def top_level_atoms(path: Path, limit: int = 64) -> list[tuple[str, int, int]]:
    """Walk ISO-BMFF top-level boxes -> [(type, offset, size)] without loading media into memory."""
    atoms: list[tuple[str, int, int]] = []
    size_total = path.stat().st_size
    with path.open("rb") as fh:
        off = 0
        while off < size_total and len(atoms) < limit:
            fh.seek(off)
            hdr = fh.read(8)
            if len(hdr) < 8:
                break
            size, typ = struct.unpack(">I4s", hdr)
            typ_s = typ.decode("latin-1")
            if size == 1:
                ext = fh.read(8)
                if len(ext) < 8:
                    break
                size = struct.unpack(">Q", ext)[0]
            elif size == 0:
                size = size_total - off
            if size < 8:
                break
            atoms.append((typ_s, off, size))
            off += size
    return atoms


def probe(path: Path) -> dict:
    cp = run([FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    if cp.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {cp.stderr.strip()[:400]}")
    return json.loads(cp.stdout)


def keyframe_intervals(path: Path, max_sec: float = 120.0) -> list[float]:
    cp = run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-skip_frame", "nokey", "-read_intervals",
              f"%+{max_sec}", "-show_entries", "frame=pts_time,best_effort_timestamp_time", "-of", "csv=p=0", str(path)])
    times: list[float] = []
    for line in cp.stdout.splitlines():
        for tok in line.split(","):
            try:
                times.append(float(tok))
                break
            except ValueError:
                continue
    times = sorted(set(times))
    return [round(b - a, 4) for a, b in zip(times, times[1:])]


def loudness(path: Path) -> dict:
    cp = run([FFMPEG, "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0",
              "-af", "ebur128=peak=true,volumedetect", "-f", "null", "-"])
    err = cp.stderr
    out: dict = {}
    summary = err[err.rfind("Summary:"):] if "Summary:" in err else err

    def grab(pat: str, text: str = summary):
        m = re.search(pat, text)
        return float(m.group(1)) if m else None

    out["integrated_lufs"] = grab(r"I:\s+(-?[\d.]+|-inf)\s+LUFS")
    out["lra_lu"] = grab(r"LRA:\s+(-?[\d.]+)\s+LU")
    out["true_peak_dbtp"] = grab(r"Peak:\s+(-?[\d.]+|-inf)\s+dBFS")
    out["mean_volume_db"] = grab(r"mean_volume:\s+(-?[\d.]+) dB", err)
    out["max_volume_db"] = grab(r"max_volume:\s+(-?[\d.]+) dB", err)
    return out


def head_scan(path: Path, seconds: float = 3.0) -> dict:
    cp = run([FFMPEG, "-hide_banner", "-nostats", "-t", str(seconds), "-i", str(path),
              "-vf", "blackdetect=d=0.5:pic_th=0.98", "-af", "silencedetect=n=-50dB:d=1.0", "-f", "null", "-"])
    return {"black_segments_in_head": len(re.findall(r"black_start", cp.stderr)),
            "silence_segments_in_head": len(re.findall(r"silence_start", cp.stderr)), "head_seconds": seconds}


def fps_of(stream: dict) -> float:
    for key in ("avg_frame_rate", "r_frame_rate"):
        val = stream.get(key, "0/0")
        try:
            num, den = val.split("/")
            if float(den):
                return float(num) / float(den)
        except (ValueError, ZeroDivisionError):
            continue
    return 0.0


class Gate:
    def __init__(self) -> None:
        self.checks: list[dict] = []

    def add(self, cid: str, ok: bool | None, expected, actual, severity: str = "fail", msg: str = "") -> None:
        status = "PASS" if ok else ("WARN" if severity == "warn" or ok is None else "FAIL")
        self.checks.append({"id": cid, "status": status, "expected": expected, "actual": actual, "message": msg})


def _run_visual_inspector(
    video: Path,
    prof: dict,
    timeline_path: Path | None,
    contact_sheet_out: Path | None,
) -> dict:
    insp_path = Path(__file__).resolve().parent / "ai_visual_frame_inspector.py"
    if not insp_path.is_file():
        raise RuntimeError(f"Visual frame inspector missing: {insp_path}")
    spec = importlib.util.spec_from_file_location("ai_visual_frame_inspector", insp_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load visual frame inspector: {insp_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.inspect_video_frames(
        video,
        profile=prof,
        timeline_path=timeline_path,
        contact_sheet_out=contact_sheet_out,
        ffmpeg_bin=FFMPEG,
        ffprobe_bin=FFPROBE,
    )


def evaluate(
    video: Path,
    prof: dict,
    deep: bool,
    *,
    visual_inspect: bool = False,
    timeline_path: Path | None = None,
    contact_sheet_out: Path | None = None,
) -> dict:
    g = Gate()
    info = probe(video)
    fmt = info.get("format", {})
    vs = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a_s = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    want_ext = prof.get("container", "mp4")
    fmt_name = fmt.get("format_name", "")
    g.add("container", ("mp4" in fmt_name or "mov" in fmt_name), want_ext, fmt_name)

    atoms = top_level_atoms(video)
    order = [a[0] for a in atoms]
    moov = next((a[1] for a in atoms if a[0] == "moov"), None)
    mdat = next((a[1] for a in atoms if a[0] == "mdat"), None)
    fast = moov is not None and mdat is not None and moov < mdat
    g.add("faststart_moov_before_mdat", fast, "moov offset < mdat offset",
          {"moov_offset": moov, "mdat_offset": mdat, "atom_order": order[:8]},
          "fail" if prof.get("qc_thresholds", {}).get("require_faststart", True) else "warn",
          "" if fast else "re-mux with -movflags +faststart")

    if vs is None:
        g.add("video_stream", False, "1 video stream", None)
        return {"gate": g, "probe": info, "loudness": None, "keyint": None, "head": None}
    th = prof.get("qc_thresholds", {})
    g.add("video_codec", vs.get("codec_name") == prof["codec"], prof["codec"], vs.get("codec_name"))
    want_prof = str(prof.get("codec_profile") or "").lower()
    got_prof = str(vs.get("profile") or "").lower()
    g.add("codec_profile", (not want_prof) or want_prof in got_prof, want_prof, got_prof, "warn")
    res = prof["resolution"]
    g.add("resolution", (vs.get("width"), vs.get("height")) == (res["width"], res["height"]),
          f"{res['width']}x{res['height']}", f"{vs.get('width')}x{vs.get('height')}")
    fps = fps_of(vs)
    g.add("fps", abs(fps - float(prof["fps"])) <= float(th.get("fps_tolerance", 0.02)) * max(1.0, prof["fps"] / 30),
          prof["fps"], round(fps, 3))
    g.add("pix_fmt", vs.get("pix_fmt") == prof["pix_fmt"], prof["pix_fmt"], vs.get("pix_fmt"))
    yuvj = str(vs.get("pix_fmt", "")).startswith("yuvj")
    g.add("no_full_range_yuvj", not yuvj, "not yuvj*", vs.get("pix_fmt"))
    g.add("color_space", vs.get("color_space") == prof.get("color_space", "bt709"), prof.get("color_space"),
          vs.get("color_space"), "fail" if th.get("require_bt709_tv", True) else "warn")
    g.add("color_range", vs.get("color_range") == prof.get("color_range", "tv"), prof.get("color_range"),
          vs.get("color_range"), "fail" if th.get("require_bt709_tv", True) else "warn")
    for tag, key in (("color_primaries", "color_primaries"), ("color_trc", "color_transfer")):
        got = vs.get(key)
        g.add(tag, got == prof.get(tag, "bt709"), prof.get(tag, "bt709"), got, "warn",
              "" if got else "untagged: players assume BT.709 for HD; re-tag with -color_primaries/-color_trc")

    dur = float(fmt.get("duration") or vs.get("duration") or 0)
    vbr = vs.get("bit_rate") or fmt.get("bit_rate")
    vbr_k = round(int(vbr) / 1000) if vbr else None
    ceiling, floor = th.get("bitrate_ceiling_kbps"), th.get("bitrate_floor_kbps")
    g.add("video_bitrate_ceiling", vbr_k is not None and (ceiling is None or vbr_k <= ceiling), f"<= {ceiling} kbps", vbr_k)
    g.add("video_bitrate_floor", vbr_k is not None and (floor is None or vbr_k >= floor), f">= {floor} kbps", vbr_k, "warn")
    mx, mn = prof.get("max_duration_sec"), prof.get("min_duration_sec") or 0
    g.add("duration", dur >= mn and (mx is None or dur <= mx), f"{mn}..{mx} s", round(dur, 3))
    size_mb = round(video.stat().st_size / 1048576, 2)
    lim = prof.get("max_file_size_mb")
    g.add("file_size", lim is None or size_mb <= lim, f"<= {lim} MB", size_mb)

    ki = keyframe_intervals(video)
    max_ki = max(ki) if ki else (round(dur, 3) if dur else None)
    lim_ki = th.get("max_keyint_sec")
    g.add("keyframe_interval", max_ki is not None and (lim_ki is None or max_ki <= lim_ki), f"<= {lim_ki} s", max_ki, "warn")

    ld = None
    if a_s is None:
        g.add("audio_stream", False, "1 stereo audio stream", None)
    else:
        g.add("audio_codec", a_s.get("codec_name") == prof["audio_codec"], prof["audio_codec"], a_s.get("codec_name"))
        g.add("audio_sample_rate", int(a_s.get("sample_rate") or 0) == int(prof["audio_sr_hz"]), prof["audio_sr_hz"],
              int(a_s.get("sample_rate") or 0))
        g.add("audio_channels", int(a_s.get("channels") or 0) == int(prof.get("audio_channels", 2)),
              prof.get("audio_channels", 2), a_s.get("channels"))
        ld = loudness(video)
        il, tp, lra = ld.get("integrated_lufs"), ld.get("true_peak_dbtp"), ld.get("lra_lu")
        tol = float(prof.get("lufs_tolerance_lu", 1.0))
        g.add("integrated_loudness", il is not None and abs(il - prof["target_lufs"]) <= tol,
              f"{prof['target_lufs']} ±{tol} LUFS", il)
        g.add("true_peak", tp is not None and tp <= prof["true_peak_dbtp"] + 0.05, f"<= {prof['true_peak_dbtp']} dBTP", tp,
              msg="" if tp is None or tp <= prof["true_peak_dbtp"] + 0.05 else "run dual-pass loudnorm (ai_multiplatform_transcoder.py)")
        g.add("loudness_range", lra is not None and lra <= prof.get("lra_max_lu", 20), f"<= {prof.get('lra_max_lu')} LU", lra, "warn")

    head = None
    if deep:
        head = head_scan(video)
        g.add("head_not_black", head["black_segments_in_head"] == 0, "no >=0.5 s black in first 3 s",
              head["black_segments_in_head"], "warn")
        g.add("head_not_silent", head["silence_segments_in_head"] == 0, "no >=1 s silence in first 3 s",
              head["silence_segments_in_head"], "warn")

    meta_path = Path(f"{video}.meta.json")
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            g.add("sidecar_zero_people", meta.get("contains_people") is False, False, meta.get("contains_people"))
            g.add("sidecar_zero_vocals", meta.get("contains_vocals") is False, False, meta.get("contains_vocals"), "warn")
        except (OSError, json.JSONDecodeError) as exc:
            g.add("sidecar_readable", False, "valid JSON", str(exc), "warn")
    else:
        g.add("sidecar_present", None, "<video>.meta.json with contains_people=false", "absent", "warn",
              "manual zero-human audit required (see pub_guide_16)")
    visual = None
    if visual_inspect:
        visual = _run_visual_inspector(video, prof, timeline_path, contact_sheet_out)
        for vc in visual.get("checks", []):
            g.checks.append(vc)

    return {"gate": g, "probe": {"format": fmt.get("format_name"), "duration_sec": round(dur, 3), "video_kbps": vbr_k,
                                  "width": vs.get("width"), "height": vs.get("height"), "fps": round(fps, 3),
                                  "pix_fmt": vs.get("pix_fmt"), "profile": vs.get("profile")},
            "loudness": ld, "keyint": {"max_sec": max_ki, "count": len(ki)}, "head": head,
            "visual_inspection": visual,
            "contact_sheet_path": visual.get("contact_sheet_path") if visual else None}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Strict pre-publish QC gate: MP4/MOV vs pub_profile_*.json -> PASS/FAIL JSON.")
    ap.add_argument("video", help="Rendered video to audit (MP4/MOV).")
    ap.add_argument("--profile", required=True, help="Path to a pub_profile_*.json delivery profile.")
    ap.add_argument("--out", default=None, help="Write the JSON report here (default: stdout).")
    ap.add_argument("--deep", action="store_true", help="Also scan first 3 s for black frames / silence.")
    ap.add_argument("--visual-inspect", action="store_true", help="Run visual frame clipping/black/safe-zone occlusion inspection.")
    ap.add_argument("--timeline", default=None, help="Optional .edit.json timeline path for --visual-inspect shot/subtitle/overlay analysis.")
    ap.add_argument("--contact-sheet-out", default=None, help="Optional annotated 3x3 Contact Sheet PNG output path for --visual-inspect.")
    ap.add_argument("--report-only", action="store_true", help="Always exit 0 after writing the report (audit mode).")
    ap.add_argument("--quiet", action="store_true", help="Suppress the one-line verdict on stderr.")
    return ap.parse_args()


def main() -> int:
    a = parse_args()
    video, prof_path = Path(a.video).expanduser().resolve(), Path(a.profile).expanduser().resolve()
    if not video.is_file() or not prof_path.is_file():
        print(json.dumps({"ok": False, "error": f"missing input: {video if not video.is_file() else prof_path}"}), file=sys.stderr)
        return 1
    tl_path = Path(a.timeline).expanduser().resolve() if a.timeline else None
    sheet_out = Path(a.contact_sheet_out).expanduser().resolve() if a.contact_sheet_out else None
    try:
        prof = json.loads(prof_path.read_text(encoding="utf-8"))
        res = evaluate(
            video,
            prof,
            a.deep,
            visual_inspect=a.visual_inspect,
            timeline_path=tl_path,
            contact_sheet_out=sheet_out,
        )
    except (RuntimeError, json.JSONDecodeError, KeyError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    checks = res["gate"].checks
    fails = [c["id"] for c in checks if c["status"] == "FAIL"]
    report = {
        "tool": "ai_prepublish_qc_gate.py", "version": TOOL_VERSION,
        "generated_at": _dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "input": str(video), "profile_id": prof.get("profile_id"), "profile_path": str(prof_path),
        "verdict": "FAIL" if fails else "PASS", "failed_checks": fails,
        "pass_count": sum(c["status"] == "PASS" for c in checks), "fail_count": len(fails),
        "warn_count": sum(c["status"] == "WARN" for c in checks),
        "probe": res["probe"], "loudness": res["loudness"], "keyframes": res["keyint"], "head_scan": res["head"],
        "checks": checks,
    }
    if a.visual_inspect:
        report["contact_sheet_path"] = res["contact_sheet_path"]
        report["visual_inspection"] = res["visual_inspection"]
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if a.out:
        Path(a.out).expanduser().write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    if not a.quiet:
        print(f"[{report['verdict']}] {video.name} vs {prof.get('profile_id')}: pass={report['pass_count']} "
              f"fail={report['fail_count']} warn={report['warn_count']} {fails}", file=sys.stderr)
    if a.report_only:
        return 0
    return 2 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
