#!/usr/bin/env python3
"""Compose any still image into a broadcast 30/60fps 9:16 or 16:9 dynamic B-roll MP4
with Ken Burns camera motion, optional .cube 3D LUT, optional black-bg Screen VFX,
and optional 48kHz stereo ambient audio (strict TV-range BT.709 yuv420p).
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

FFMPEG = "/opt/homebrew/bin/ffmpeg" if Path("/opt/homebrew/bin/ffmpeg").exists() else (shutil.which("ffmpeg") or "ffmpeg")
MOTIONS = ("zoom_in", "zoom_out", "pan_right", "pan_left", "tilt_up", "tilt_down", "diag_ne", "diag_sw", "breath_orbit")


def _even(v: float) -> int:
    n = int(round(v))
    return n if n % 2 == 0 else n + 1


def _motion_expr(motion: str, frames: int) -> tuple[str, str, str]:
    if motion == "zoom_out":
        return ("if(eq(on,1),1.14,max(zoom-0.00078,1.0))", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)")
    if motion == "pan_right":
        return ("if(eq(on,1),1.06,min(zoom+0.00045,1.14))", f"(iw-iw/zoom)*(0.25+0.50*on/{frames})", "ih/2-(ih/zoom/2)")
    if motion == "pan_left":
        return ("if(eq(on,1),1.06,min(zoom+0.00045,1.14))", f"(iw-iw/zoom)*(0.75-0.50*on/{frames})", "ih/2-(ih/zoom/2)")
    if motion == "tilt_up":
        return ("if(eq(on,1),1.06,min(zoom+0.00045,1.14))", "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*(0.75-0.50*on/{frames})")
    if motion == "tilt_down":
        return ("if(eq(on,1),1.06,min(zoom+0.00045,1.14))", "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*(0.25+0.50*on/{frames})")
    if motion == "diag_ne":
        return ("if(eq(on,1),1.06,min(zoom+0.00045,1.14))", f"(iw-iw/zoom)*(0.20+0.60*on/{frames})", f"(ih-ih/zoom)*(0.80-0.60*on/{frames})")
    if motion == "diag_sw":
        return ("if(eq(on,1),1.14,max(zoom-0.00045,1.06))", f"(iw-iw/zoom)*(0.80-0.60*on/{frames})", f"(ih-ih/zoom)*(0.20+0.60*on/{frames})")
    if motion == "breath_orbit":
        return (
            f"1.09+0.035*sin(6.2831853*on/{frames})",
            f"(iw-iw/zoom)*(0.50+0.32*sin(6.2831853*on/{frames}))",
            f"(ih-ih/zoom)*(0.50+0.32*cos(6.2831853*on/{frames}))",
        )
    return ("min(zoom+0.0008,1.14)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)")


def compose_broll(
    image: Path,
    output: Path,
    aspect: str,
    duration: float,
    fps: int,
    motion: str,
    lut: Path | None,
    vfx: Path | None,
    vfx_opacity: float,
    audio: Path | None,
    crf: int,
) -> None:
    if not image.exists():
        raise FileNotFoundError(f"Missing image: {image}")
    w, h = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    sw, sh = _even(w * 1.16), _even(h * 1.16)
    frames = int(round(duration * fps))
    z_e, x_e, y_e = _motion_expr(motion, frames)

    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(image)]
    next_idx = 1
    vfx_idx = None
    if vfx:
        if not vfx.exists():
            raise FileNotFoundError(f"Missing VFX overlay: {vfx}")
        cmd += ["-stream_loop", "-1", "-i", str(vfx)]
        vfx_idx = next_idx
        next_idx += 1

    aud_idx = None
    if audio:
        if not audio.exists():
            raise FileNotFoundError(f"Missing audio file: {audio}")
        cmd += ["-stream_loop", "-1", "-i", str(audio)]
        aud_idx = next_idx
        next_idx += 1

    base = (
        f"[0:v]format=rgb24,scale={sw}:{sh}:force_original_aspect_ratio=increase,"
        f"crop={sw}:{sh},setsar=1,"
        f"zoompan=z='{z_e}':x='{x_e}':y='{y_e}':d={frames}:s={w}x{h}:fps={fps},format=rgb24"
    )
    if lut:
        if not lut.exists():
            raise FileNotFoundError(f"Missing LUT: {lut}")
        lut_esc = str(lut.resolve()).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
        base += f",lut3d='{lut_esc}'"

    fc_parts: list[str] = []
    if vfx_idx is not None:
        fc_parts.append(f"{base},format=gbrp[base]")
        fc_parts.append(
            f"[{vfx_idx}:v]fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h},setsar=1,trim=duration={duration:.3f},setpts=PTS-STARTPTS,format=gbrp[fx]"
        )
        fc_parts.append(
            f"[base][fx]blend=all_mode=screen:all_opacity={vfx_opacity:.2f},"
            f"fade=t=in:st=0:d=0.45,fade=t=out:st={max(0.1, duration - 0.55):.2f}:d=0.55,"
            f"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"
        )
    else:
        fc_parts.append(
            f"{base},fade=t=in:st=0:d=0.45,fade=t=out:st={max(0.1, duration - 0.55):.2f}:d=0.55,"
            f"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"
        )

    if aud_idx is not None:
        fc_parts.append(
            f"[{aud_idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.45,afade=t=out:st={max(0.1, duration - 0.65):.2f}:d=0.65,volume=0.92[aout]"
        )

    output.parent.mkdir(parents=True, exist_ok=True)
    cmd += [
        "-filter_complex", ";".join(fc_parts),
        "-map", "[vout]",
        "-t", f"{duration:.3f}",
        "-r", str(fps),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-color_range", "tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-profile:v", "high", "-crf", str(crf), "-movflags", "+faststart",
    ]
    if aud_idx is not None:
        cmd += ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    cmd.append(str(output))

    subprocess.run(cmd, check=True)
    print(f"[OK] Composed dynamic B-roll -> {output} ({output.stat().st_size // 1024} KB)")


def main() -> int:
    ap = argparse.ArgumentParser(description="Turn any still image into a 30/60fps 9:16 or 16:9 dynamic B-roll MP4.")
    ap.add_argument("--image", type=Path, required=True, help="Source PNG/JPG still")
    ap.add_argument("--output", type=Path, required=True, help="Destination MP4 path")
    ap.add_argument("--aspect", choices=("9:16", "16:9"), default="9:16", help="Target aspect ratio")
    ap.add_argument("--duration", type=float, default=6.0, help="Clip duration in seconds (default 6.0)")
    ap.add_argument("--fps", type=int, choices=(30, 60), default=30, help="Frame rate (30 or 60)")
    ap.add_argument("--motion", choices=MOTIONS, default="zoom_in", help="Ken Burns camera motion")
    ap.add_argument("--lut", type=Path, default=None, help="Optional .cube 3D LUT path")
    ap.add_argument("--vfx", type=Path, default=None, help="Optional pure-black Screen VFX MP4")
    ap.add_argument("--vfx-opacity", type=float, default=0.58, help="VFX Screen blend opacity (default 0.58)")
    ap.add_argument("--audio", type=Path, default=None, help="Optional stereo ambience WAV/MP3")
    ap.add_argument("--crf", type=int, default=18, help="H.264 CRF quality (default 18)")
    args = ap.parse_args()

    compose_broll(args.image, args.output, args.aspect, args.duration, args.fps, args.motion, args.lut, args.vfx, args.vfx_opacity, args.audio, args.crf)
    return 0


if __name__ == "__main__":
    sys.exit(main())
