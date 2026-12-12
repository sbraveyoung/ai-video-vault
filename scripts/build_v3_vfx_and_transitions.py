#!/usr/bin/env python3
"""Render V3 60fps transitions (trans_17..trans_28) and universal weather/light/HUD animations (anim_17..anim_28).

Strict rules:
- Pure visual VFX: ZERO people, ZERO fixed text/watermarks, ZERO vocals.
- Every MP4 encoded via /opt/homebrew/bin/ffmpeg with:
  -c:v libx264 -pix_fmt yuv420p -profile:v high -crf 18 -movflags +faststart
  (and -c:a aac -b:a 192k -ar 48000 if audio attached).
- Does not touch existing trans_01..trans_16 or anim_01..anim_16.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import math
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_video_transitions_and_anims import (  # noqa: E402
    ANIM_DIR,
    SFX_DIR,
    TRANS_DIR,
    ease_in_out_cubic,
    make_fbm_field,
    smoothstep,
    upscale_rgb,
)

FFMPEG_BIN = "/opt/homebrew/bin/ffmpeg"


def open_ffmpeg_mp4_v3(
    out_path: Path,
    w: int,
    h: int,
    fps: int = 60,
    audio_path: Path | None = None,
    audio_delay_ms: int = 0,
) -> subprocess.Popen:
    cmd = [
        FFMPEG_BIN,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(fps),
        "-i",
        "pipe:0",
    ]
    if audio_path and audio_path.exists():
        cmd.extend(["-i", str(audio_path)])
        if audio_delay_ms > 0:
            afilter = f"[1:a]adelay={audio_delay_ms}:all=1,apad[aout]"
        else:
            afilter = "[1:a]apad[aout]"
        cmd.extend(
            [
                "-filter_complex",
                afilter,
                "-map",
                "0:v",
                "-map",
                "[aout]",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-shortest",
            ]
        )
    cmd.extend(
        [
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-profile:v",
            "high",
            "-crf",
            "18",
            "-movflags",
            "+faststart",
            str(out_path),
        ]
    )
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def close_ffmpeg(proc: subprocess.Popen, out_path: Path) -> None:
    assert proc.stdin is not None
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed (rc={rc}) writing {out_path.name}")


def add_pil_bloom(img: Image.Image, radius: float = 10.0, gain: float = 0.80, scale: int = 4) -> bytes:
    """Fast cinema optical bloom on a full-res RGB PIL image using 1/scale Gaussian glow."""
    arr = np.asarray(img, dtype=np.float32)
    sw = max(16, img.width // scale)
    sh = max(16, img.height // scale)
    glow = (
        img.resize((sw, sh), Image.Resampling.BILINEAR)
        .filter(ImageFilter.GaussianBlur(radius=radius))
        .resize((img.width, img.height), Image.Resampling.BILINEAR)
    )
    out = np.clip(arr + np.asarray(glow, dtype=np.float32) * gain, 0.0, 255.0).astype(np.uint8)
    return out.tobytes()


def hsv_to_rgb_u8(h: float, s: float, v: float) -> tuple[int, int, int]:
    """Convert HSV in [0,1] to RGB uint8 tuple."""
    h = h % 1.0
    i = int(h * 6.0)
    f = h * 6.0 - i
    p = v * (1.0 - s)
    q = v * (1.0 - f * s)
    t = v * (1.0 - (1.0 - f) * s)
    r, g, b = (
        (v, t, p),
        (q, v, p),
        (p, v, t),
        (p, q, v),
        (t, p, v),
        (v, p, q),
    )[i % 6]
    return int(r * 255), int(g * 255), int(b * 255)


def make_tileable_fbm(rw: int, rh: int, seed: int = 7) -> np.ndarray:
    """Seamlessly periodic 2D FBM noise field in [0, 1] (zero seam under np.roll)."""
    rng = np.random.default_rng(seed)
    field = np.zeros((rh, rw), dtype=np.float32)
    amp = 0.55
    total_amp = 0.0
    for grid in (6, 12, 24, 48):
        gw = max(4, int(grid * rw / rh))
        gh = grid
        g = rng.uniform(0.0, 1.0, (gh, gw)).astype(np.float32)
        # Tile 3x3 before bicubic upscale and crop the exact center tile -> 100% periodic boundary
        tiled = np.tile(g, (3, 3))
        up = np.asarray(
            Image.fromarray((tiled * 255).astype(np.uint8), mode="L").resize((rw * 3, rh * 3), Image.Resampling.BICUBIC),
            dtype=np.float32,
        ) / 255.0
        field += up[rh : rh * 2, rw : rw * 2] * amp
        total_amp += amp
        amp *= 0.5
    field /= max(total_amp, 1e-6)
    return np.clip(field, 0.0, 1.0)


def sample_polyline_point(pts: list[tuple[float, float]], frac: float) -> tuple[float, float]:
    """Sample a closed polyline at normalized perimeter fraction in [0, 1)."""
    n = len(pts)
    seg_lens = []
    total = 0.0
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        seg_lens.append(L)
        total += L
    target = (frac % 1.0) * total
    acc = 0.0
    for i in range(n):
        L = seg_lens[i]
        if acc + L >= target or i == n - 1:
            u = (target - acc) / max(L, 1e-6)
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        acc += L
    return pts[0]


# ==================== 12 NEW 1080p 60fps VIDEO TRANSITIONS (trans_17..trans_28) ====================


def build_trans_17_warp_speed() -> str:
    """Hyperspace warp-speed starlight tunnel streaking from center on black (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0
    rng = np.random.default_rng(1701)

    n_stars = 260
    angles = rng.uniform(0.0, 2.0 * math.pi, n_stars)
    z0 = rng.uniform(0.15, 2.4, n_stars)
    speed = rng.uniform(1.5, 3.3, n_stars)
    widths = rng.choice([2, 3, 4, 6], size=n_stars, p=[0.42, 0.32, 0.18, 0.08])
    pal = [
        (255, 255, 255),
        (165, 232, 255),
        (88, 188, 255),
        (195, 175, 255),
        (255, 236, 188),
    ]
    colors = [pal[int(c)] for c in rng.integers(0, len(pal), n_stars)]

    out = TRANS_DIR / "trans_17_星际穿越星流拉伸_WarpSpeed_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_02_快速挥动转场_FastWhoosh.wav",
        audio_delay_ms=60,
    )
    black_bytes = bytes(w * h * 3)
    # Precompute soft feathered radial warp-core glow grid at 1/4 res
    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    g_rad = np.sqrt(((gx - gw / 2.0) / (gh / 2.0)) ** 2 + ((gy - gh / 2.0) / (gh / 2.0)) ** 2)

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            proc.stdin.write(black_bytes)
            continue

        env = math.sin(math.pi * t) ** 0.85
        warp = math.sin(math.pi * t) ** 1.35
        flash = math.exp(-((t - 0.50) / 0.11) ** 2)

        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # Radial hyperspace streaks
        for k in range(n_stars):
            z = (z0[k] - t * speed[k] * 1.45) % 2.4
            z = max(0.04, z)
            r_head = 155.0 / z
            streak_len = (24.0 + 420.0 * warp) * (1.0 / (z + 0.16))
            r_tail = max(8.0, r_head - streak_len)
            if r_tail > 1250:
                continue
            ca, sa = math.cos(angles[k]), math.sin(angles[k])
            x0, y0 = cx + ca * r_tail, cy + sa * r_tail
            x1, y1 = cx + ca * min(r_head, 1300.0), cy + sa * min(r_head, 1300.0)
            cr, cg, cb = colors[k]
            alpha = int(np.clip(255.0 * env * min(1.0, 0.35 + 0.75 * (1.0 - z / 2.4)), 0, 255))
            d.line((x0, y0, x1, y1), fill=(cr, cg, cb, alpha), width=int(widths[k]))

        # Soft Gaussian feathered warp flash glow (zero hard ellipse edge)
        base_bytes = add_pil_bloom(img, radius=11.0, gain=0.88, scale=4)
        if flash > 0.02:
            arr = np.frombuffer(base_bytes, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            core_g = np.exp(-((g_rad / (0.30 + 0.85 * flash)) ** 2)) * flash
            outer_g = np.exp(-((g_rad / (0.75 + 1.15 * flash)) ** 2)) * flash
            glow_f = np.stack(
                [
                    core_g * 0.95 + outer_g * 0.32,
                    core_g * 0.98 + outer_g * 0.68,
                    core_g * 1.00 + outer_g * 1.05,
                ],
                axis=-1,
            )
            glow_u8 = np.clip(glow_f * 255.0, 0, 255).astype(np.uint8)
            glow_up = np.asarray(Image.fromarray(glow_u8, mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            out_arr = np.clip(arr + glow_up, 0, 255).astype(np.uint8)
            proc.stdin.write(out_arr.tobytes())
        else:
            proc.stdin.write(base_bytes)

    close_ffmpeg(proc, out)
    return out.name


def build_trans_18_pixel_dissolve_matte() -> str:
    """Crisp mosaic pixel-block dissolve Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    frames = int(fps * dur)
    cols, rows = 32, 18  # Exact 60x60 blocks on 1920x1080
    rng = np.random.default_rng(1802)

    gy, gx = np.mgrid[0:rows, 0:cols].astype(np.float32)
    wave = (gx / (cols - 1)) * 0.48 + (gy / (rows - 1)) * 0.18
    jitter = rng.uniform(0.0, 0.44, (rows, cols)).astype(np.float32)
    block_thresh = wave + jitter
    # Sub-pixel mosaic (64x36) for crisp active edge fragmentation
    sub_thresh = np.repeat(np.repeat(block_thresh, 2, axis=0), 2, axis=1) + rng.uniform(
        -0.06, 0.06, (rows * 2, cols * 2)
    ).astype(np.float32)

    out = TRANS_DIR / "trans_18_像素马赛克溶解遮罩_PixelDissolve_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            grid = np.zeros((rows * 2, cols * 2), dtype=np.uint8)
        elif i >= frames - 2:
            grid = np.full((rows * 2, cols * 2), 255, dtype=np.uint8)
        else:
            cur = -0.08 + 1.28 * t
            diff = cur - sub_thresh
            # Stepped 4-level digital pixel transition for authentic pixel dissolve feel
            val = np.zeros_like(diff, dtype=np.float32)
            val = np.where(diff > 0.0, 0.35, val)
            val = np.where(diff > 0.04, 0.72, val)
            val = np.where(diff > 0.08, 1.0, val)
            grid = np.clip(val * 255.0, 0, 255).astype(np.uint8)
        # Nearest-neighbor upscale keeps razor-sharp 30x30 / 60x60 mosaic pixels
        frame_l = np.repeat(np.repeat(grid, 30, axis=0), 30, axis=1)
        frame_rgb = np.repeat(frame_l[:, :, None], 3, axis=-1)
        proc.stdin.write(frame_rgb.tobytes())

    close_ffmpeg(proc, out)
    return out.name


def build_trans_19_page_curl_matte() -> str:
    """Curved diagonal page-curl fold sweep Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = xx / rw
    yn = yy / rh
    # Diagonal axis from bottom-right (0) to top-left (1)
    u = (1.0 - xn) * 0.68 + (1.0 - yn) * 0.44
    # Perpendicular axis for realistic curved paper arc
    v = (xn - yn)

    out = TRANS_DIR / "trans_19_翻页卷曲阴影遮罩_PageCurl_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            # Parabolic page bend peaks mid-turn and flattens at edges
            bend = 0.095 * math.sin(math.pi * t) * (v * v)
            u_curved = u + bend
            edge = -0.18 + 1.56 * t
            # Asymmetric paper-curl shading band: crisp peel crease leading, softer curled shadow behind
            dist = edge - u_curved
            base_reveal = smoothstep(-0.025, 0.045, dist)
            # Subtle curved specular/shadow gradient along the curl cylinder (kept strictly monotonic)
            curl_roll = smoothstep(-0.02, 0.16, dist)
            val = 0.62 * base_reveal + 0.38 * curl_roll
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_20_bubble_rise() -> str:
    """Dense surging translucent underwater bubbles rising across frame on black (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 1.3
    frames = int(fps * dur)
    rng = np.random.default_rng(2004)

    n_bub = 195
    bx0 = rng.uniform(40, w - 40, n_bub)
    by0 = rng.uniform(h + 80, h + 1350, n_bub)
    vy = rng.uniform(1450, 2650, n_bub)
    rad = rng.choice([12, 20, 32, 48, 72, 105], size=n_bub, p=[0.24, 0.25, 0.22, 0.15, 0.09, 0.05])
    sway_a = rng.uniform(14, 52, n_bub)
    sway_f = rng.uniform(3.5, 8.5, n_bub)
    ph = rng.uniform(0, 2 * math.pi, n_bub)
    tint = rng.uniform(0.0, 1.0, n_bub)

    out = TRANS_DIR / "trans_20_水下气泡上涌转场_BubbleRise_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_13_清澈水滴落入空谷回响_WaterDropEcho.wav",
        audio_delay_ms=40,
    )
    black_bytes = bytes(w * h * 3)
    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    gyn = gy / gh
    g_fbm = make_tileable_fbm(gw, gh, seed=204)

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            proc.stdin.write(black_bytes)
            continue

        env = math.sin(math.pi * t) ** 0.72
        surge = math.exp(-((t - 0.50) / 0.16) ** 2)
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        for k in range(n_bub):
            py = by0[k] - vy[k] * (t * dur)
            if py < -130 or py > h + 130:
                continue
            px = bx0[k] + math.sin(t * dur * sway_f[k] + ph[k]) * sway_a[k]
            r = float(rad[k])
            # Soft translucent body
            body_a = int(np.clip((45 + 58 * surge) * env, 0, 155))
            rim_a = int(np.clip((195 + 60 * surge) * env, 0, 255))
            r_col = (int(120 + 80 * tint[k]), int(230 + 25 * tint[k]), 255)
            d.ellipse((px - r, py - r, px + r, py + r), fill=(r_col[0], r_col[1], r_col[2], body_a))
            # Glowing Fresnel bubble rim
            d.ellipse(
                (px - r, py - r, px + r, py + r),
                outline=(min(255, r_col[0] + 55), 250, 255, rim_a),
                width=max(2, int(r * 0.09)),
            )
            # Top-left curved specular glint dot
            sr = max(2.5, r * 0.24)
            sx, sy = px - r * 0.36, py - r * 0.36
            d.ellipse((sx - sr, sy - sr * 0.72, sx + sr, sy + sr * 0.72), fill=(245, 253, 255, rim_a))

        base_bytes = add_pil_bloom(img, radius=8.5, gain=0.78, scale=4)
        # Organic soft foaming aqua surge cloud moving upward (zero hard ellipse edge)
        if surge > 0.02:
            arr = np.frombuffer(base_bytes, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            band_yn = 1.15 - 1.30 * t
            foam_band = np.exp(-(((gyn - band_yn) / (0.28 + 0.22 * surge)) ** 2))
            foam_tex = np.roll(g_fbm, int(-t * gh * 1.4), axis=0)
            foam = foam_band * (0.45 + 0.75 * foam_tex) * surge * env
            glow_f = np.stack([foam * 0.36, foam * 0.85, foam * 1.05], axis=-1)
            glow_u8 = np.clip(glow_f * 255.0, 0, 255).astype(np.uint8)
            glow_up = np.asarray(Image.fromarray(glow_u8, mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            out_arr = np.clip(arr + glow_up, 0, 255).astype(np.uint8)
            proc.stdin.write(out_arr.tobytes())
        else:
            proc.stdin.write(base_bytes)

    close_ffmpeg(proc, out)
    return out.name


def build_trans_21_sand_sweep_matte() -> str:
    """Windblown granular golden-sand dune sweep Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.3
    rw, rh = 960, 540
    frames = int(fps * dur)
    rng = np.random.default_rng(2105)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    # Stretched horizontal wind-stream FBM + medium dune turbulence + crisp sand grain
    fbm_wind = make_fbm_field(rw // 3, rh, seed=211)
    fbm_wind = np.asarray(
        Image.fromarray((fbm_wind * 255).astype(np.uint8), mode="L").resize((rw, rh), Image.Resampling.BICUBIC),
        dtype=np.float32,
    ) / 255.0
    fbm_fine = make_fbm_field(rw, rh, seed=212)
    grain = rng.uniform(0.0, 1.0, (rh, rw)).astype(np.float32)

    sand_map = xn * 0.56 + yn * 0.08 + fbm_wind * 0.26 + fbm_fine * 0.14

    out = TRANS_DIR / "trans_21_金色流沙横扫遮罩_SandSweep_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            # Drifting grain shifts slightly rightward like flying sand particles
            shift = int(i * 7) % rw
            g_cur = np.roll(grain, shift, axis=1)
            front = -0.14 + 1.42 * t
            # Granular sand threshold along active sweeping edge
            dist_map = sand_map + (g_cur - 0.5) * 0.16
            val = 1.0 - smoothstep(front - 0.055, front + 0.055, dist_map)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_22_kaleido_prism() -> str:
    """Rotating 6-fold kaleidoscope crystal prism spectral light refraction on black (Screen)."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    frames = int(fps * dur)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)
    sector = math.pi / 3.0  # 6-fold kaleidoscope symmetry

    out = TRANS_DIR / "trans_22_万花筒三角折光_KaleidoPrism_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_17_仙侠法术灵力绽放风铃_MagicShimmer.wav",
        audio_delay_ms=20,
    )

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            rgb = np.zeros((rh, rw, 3), dtype=np.float32)
        else:
            p = ease_in_out_cubic(t)
            env = math.sin(math.pi * t) ** 0.85
            flash = math.exp(-((t - 0.5) / 0.13) ** 2)

            # Mirror-folded kaleidoscopic coordinates rotating smoothly
            a_rot = ang + p * 1.85
            a_fold = np.abs(((a_rot % sector) / sector) - 0.5) * 2.0
            kx = rad * np.cos(a_fold * (math.pi / 3.0))
            ky = rad * np.sin(a_fold * (math.pi / 3.0))

            # Triangular crystal facet lattice with chromatic RGB dispersion
            def facet(shift_x: float, shift_y: float) -> np.ndarray:
                u1 = np.abs(np.sin((kx + shift_x) * 4.5 - p * 4.2))
                u2 = np.abs(np.sin(((kx + shift_x) * 0.5 + (ky + shift_y) * 0.866) * 5.2 + p * 3.6))
                u3 = np.abs(np.sin(((kx + shift_x) * 0.5 - (ky + shift_y) * 0.866) * 5.2 - p * 2.8))
                edge = np.exp(-((u1 * u2 * u3) / 0.14) ** 1.4)
                diamond = (0.5 + 0.5 * np.cos(rad * 7.5 - p * 10.0 + a_fold * 4.0)) ** 2.6
                return (edge * 0.88 + diamond * 0.65) * np.exp(-rad * 0.35)

            # Strong chromatic spectral separation + localized central diamond flash
            core_f = flash * np.exp(-((rad / 0.88) ** 2))
            r = facet(0.11, 0.04) * 1.15 * env + core_f * 0.92
            g = facet(0.0, 0.0) * 0.92 * env + core_f * 0.78
            b = facet(-0.11, -0.04) * 1.25 * env + core_f * 0.98
            rgb = np.stack([r, g, b], axis=-1)

        proc.stdin.write(upscale_rgb(rgb, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_23_split_doors_matte() -> str:
    """Symmetrical dual sliding doors opening left & right from center Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.1
    rw, rh = 640, 360
    frames = int(fps * dur)
    xx = np.linspace(-1.0, 1.0, rw, dtype=np.float32)[None, :]
    ax = np.abs(xx)

    out = TRANS_DIR / "trans_23_双门左右拉开遮罩_SplitDoors_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_11_柔顺低频空气滑过_SoftAirSwoosh.wav",
        audio_delay_ms=40,
    )

    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            open_x = t * 1.05
            v1d = 1.0 - smoothstep(open_x - 0.022, open_x + 0.022, ax)
            val = np.repeat(v1d, rh, axis=0)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_24_laser_grid_scan() -> str:
    """Cyberpunk neon laser grid + high-energy scanning beam sweep on black (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    frames = int(fps * dur)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    # Crisp perspective/tech grid lattice
    gx = np.abs(np.sin(xn * math.pi * 16.0))
    gy = np.abs(np.sin(yn * math.pi * 9.0))
    grid_h = np.exp(-((gy / 0.09) ** 2))
    grid_v = np.exp(-((gx / 0.09) ** 2))
    grid = np.maximum(grid_h, grid_v)
    nodes = grid_h * grid_v

    out = TRANS_DIR / "trans_24_霓虹激光网格扫描_LaserGridScan_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_18_科幻全息界面展开启动_SciFiHudOpen.wav",
        audio_delay_ms=30,
    )

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            rgb = np.zeros((rh, rw, 3), dtype=np.float32)
        else:
            p = ease_in_out_cubic(t)
            env = math.sin(math.pi * t) ** 0.78
            # Primary vertical laser beam sweeping left->right + secondary diagonal counter-scan
            beam_x = -0.18 + 1.36 * p
            beam_y = 1.18 - 1.36 * p
            dx = np.abs(xn - beam_x)
            dy = np.abs(yn - beam_y)

            beam_core = np.exp(-((dx / 0.018) ** 2))
            beam_glow = np.exp(-((dx / 0.13) ** 2))
            beam2 = np.exp(-((dy / 0.026) ** 2)) * 0.72
            # Grid illuminates strongly near both laser beams
            grid_illum = grid * (0.20 + 1.15 * np.exp(-((dx / 0.24) ** 2)) + 0.75 * np.exp(-((dy / 0.22) ** 2)))
            node_spark = nodes * (1.2 * np.exp(-((dx / 0.18) ** 2)))
            flash = math.exp(-((t - 0.50) / 0.10) ** 2)
            # Localized laser-intersection starburst preserves high-contrast neon cyberpunk grid
            cross_glow = flash * np.exp(-((dx / 0.32) ** 2 + (dy / 0.32) ** 2))

            r = (beam_core * 0.95 + beam2 * 1.25 + grid_illum * 0.28 + node_spark * 1.05) * env + cross_glow * 0.90
            g = (beam_core * 1.05 + beam_glow * 0.72 + beam2 * 0.22 + grid_illum * 0.86 + node_spark * 0.95) * env + cross_glow * 0.92
            b = (beam_core * 1.15 + beam_glow * 1.08 + beam2 * 1.12 + grid_illum * 1.12 + node_spark * 1.15) * env + cross_glow * 1.05
            rgb = np.stack([r, g, b], axis=-1)

        proc.stdin.write(upscale_rgb(rgb, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_25_film_sprocket_flash() -> str:
    """35mm cinema film sprocket slip & warm amber/white gate flash on black (Screen, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 1.1
    frames = int(fps * dur)

    out = TRANS_DIR / "trans_25_胶片齿孔滑过闪白_FilmSprocketFlash_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_15_胶片放映机齿轮转动_FilmProjector_2s.wav",
        audio_delay_ms=0,
    )
    black_bytes = bytes(w * h * 3)

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            proc.stdin.write(black_bytes)
            continue

        p = ease_in_out_cubic(t)
        env = math.sin(math.pi * t) ** 0.72
        flash = math.exp(-((t - 0.50) / 0.13) ** 2)

        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # Warm glowing film edge strips on left & right margins
        strip_a = int(np.clip(110 * env, 0, 165))
        d.rectangle((0, 0, 148, h), fill=(195, 102, 28, strip_a))
        d.rectangle((w - 148, 0, w, h), fill=(195, 102, 28, strip_a))
        d.line((148, 0, 148, h), fill=(255, 200, 118, int(210 * env)), width=4)
        d.line((w - 148, 0, w - 148, h), fill=(255, 200, 118, int(210 * env)), width=4)

        # Rapidly sliding 35mm sprocket perforations (bright glowing gate holes)
        pitch = 135.0
        scroll_y = (p * 1950.0) % pitch
        hole_w, hole_h = 74, 52
        hole_a = int(np.clip(255 * env, 0, 255))
        for k in range(-2, 12):
            hy = int(k * pitch + scroll_y)
            if -hole_h <= hy <= h + hole_h:
                # Left & right sprocket holes with warm tungsten glow
                for hx in (37, w - 37 - hole_w):
                    d.rounded_rectangle(
                        (hx, hy, hx + hole_w, hy + hole_h),
                        radius=10,
                        fill=(255, 232, 182, hole_a),
                        outline=(255, 250, 230, hole_a),
                        width=3,
                    )

        # Rapidly sweeping horizontal cinema frame-divider line + burn glow
        frame_y = int(-160 + (h + 320) * p)
        d.rectangle((148, frame_y - 36, w - 148, frame_y + 36), fill=(255, 152, 58, int(140 * env)))
        d.rectangle((148, frame_y - 9, w - 148, frame_y + 9), fill=(255, 246, 224, int(245 * env)))

        # Center warm overexposure gate flash confined to film aperture so sprockets remain crisp
        if flash > 0.02:
            fa = int(np.clip(235 * flash, 0, 245))
            d.rectangle((148, 0, w - 148, h), fill=(255, int(218 + 37 * flash), int(148 + 92 * flash), fa))

        proc.stdin.write(add_pil_bloom(img, radius=10.0, gain=0.80, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_26_dual_smoke_matte() -> str:
    """Dual billowing ink/smoke fronts colliding from left and right edges Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.3
    rw, rh = 640, 360
    frames = int(fps * dur)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    # Distance inward from left or right border (0 at edges, 1 at center)
    d_edge = np.minimum(xn, 1.0 - xn) * 2.0
    fbm_l = make_fbm_field(rw, rh, seed=261)
    fbm_r = make_fbm_field(rw, rh, seed=262)
    # Blend left-seeded and right-seeded organic smoke plumes
    turb = np.where(xn < 0.5, fbm_l, fbm_r) * 0.65 + (fbm_l * 0.5 + fbm_r * 0.5) * 0.35
    curl = 0.08 * np.sin(yn * math.pi * 3.0 + turb * 4.5)
    smoke_map = d_edge * 0.64 + turb * 0.44 + curl

    out = TRANS_DIR / "trans_26_烟雾墨滴双向对冲遮罩_DualSmoke_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            thresh = -0.14 + 1.48 * t
            val = 1.0 - smoothstep(thresh - 0.11, thresh + 0.11, smoke_map)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_27_zoom_flare() -> str:
    """Hyper-fast radial zoom light streaks & anamorphic starburst flare on black (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 1.0
    rw, rh = 640, 360
    frames = int(fps * dur)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)

    out = TRANS_DIR / "trans_27_极速中心缩放眩光_ZoomFlare_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_02_快速挥动转场_FastWhoosh.wav",
        audio_delay_ms=20,
    )

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            rgb = np.zeros((rh, rw, 3), dtype=np.float32)
        else:
            env = math.sin(math.pi * t) ** 0.72
            peak = math.exp(-((t - 0.50) / 0.15) ** 2)
            # High-speed radial zoom beams expanding dynamically with zoom pulse
            rays = (
                0.55 * (0.5 + 0.5 * np.sin(ang * 14.0 + t * 5.0)) ** 3.2
                + 0.45 * (0.5 + 0.5 * np.sin(ang * 26.0 - t * 7.0 + 1.1)) ** 4.0
                + 0.35 * (0.5 + 0.5 * np.cos(ang * 6.0)) ** 8.0
            )
            radial_wave = np.exp(-(((rad - (0.2 + 1.8 * t)) / 0.55) ** 2))
            zoom_streaks = rays * (0.45 + 0.85 * radial_wave) * np.exp(-rad * 0.42)
            # Horizontal anamorphic cinema flare streak
            horiz = np.exp(-((yn / (0.04 + 0.08 * peak)) ** 2)) * np.exp(-((xn / (0.7 + 1.4 * peak)) ** 2))
            core = np.exp(-((rad / (0.22 + 0.95 * peak)) ** 2))

            r = (zoom_streaks * 1.10 + horiz * 0.55 + core * 1.15) * env + peak * 0.65
            g = (zoom_streaks * 0.88 + horiz * 0.92 + core * 1.05) * env + peak * 0.62
            b = (zoom_streaks * 0.62 + horiz * 1.25 + core * 0.92) * env + peak * 0.58
            rgb = np.stack([r, g, b], axis=-1)

        proc.stdin.write(upscale_rgb(rgb, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_28_glitch_blocks_matte() -> str:
    """Staggered cyber glitch-block jigsaw tile wipe Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.1
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(2808)

    # Partition height into varied horizontal glitch bands, each subdivided into jigsaw blocks
    thresh_map = np.zeros((rh, rw), dtype=np.float32)
    row_shift_amp = np.zeros(rh, dtype=np.int32)
    y = 0
    while y < rh:
        bh = int(rng.integers(10, 34))
        y1 = min(rh, y + bh)
        row_shift_amp[y:y1] = int(rng.integers(-36, 37))
        x = 0
        while x < rw:
            bw = int(rng.integers(32, 128))
            x1 = min(rw, x + bw)
            base_pos = (x / rw) * 0.35 + (y / rh) * 0.20 + float(rng.uniform(0.0, 0.48))
            thresh_map[y:y1, x:x1] = base_pos
            x = x1
        y = y1

    out = TRANS_DIR / "trans_28_故障色块拼图遮罩_GlitchBlocks_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_07_数字故障电流_GlitchZap.wav",
        audio_delay_ms=40,
    )

    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            cur = -0.05 + 1.15 * t
            val = (thresh_map <= cur).astype(np.float32)
            # Crisp momentary horizontal tear jitter near midpoint for authentic cyber glitch feel
            jitter_env = math.sin(math.pi * t) ** 1.4
            if jitter_env > 0.15 and (i % 2 == 0):
                jit_rng = np.random.default_rng(28000 + i)
                for _ in range(10):
                    sy = int(jit_rng.integers(0, rh - 12))
                    sh = int(jit_rng.integers(6, 22))
                    dx = int(jit_rng.integers(-48, 49) * jitter_env)
                    val[sy : sy + sh] = np.roll(val[sy : sy + sh], dx, axis=1)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


# ==================== 12 NEW 60fps UNIVERSAL ANIMATIONS (anim_17..anim_28, Pure Black Screen Blend) ====================


def _maple_leaf_local_pts() -> list[tuple[float, float]]:
    """Canonical 5-lobed autumn maple leaf silhouette centered at (0, 0), radius ~1."""
    return [
        (0.00, 1.05),   # Stem tip
        (0.05, 0.56),
        (0.45, 0.50),
        (0.32, 0.34),
        (0.84, 0.24),   # Lower-right lobe tip
        (0.55, 0.04),
        (0.96, -0.22),  # Mid-right lobe tip
        (0.52, -0.25),
        (0.64, -0.50),
        (0.30, -0.44),
        (0.00, -1.00),  # Top apex tip
        (-0.30, -0.44),
        (-0.64, -0.50),
        (-0.52, -0.25),
        (-0.96, -0.22), # Mid-left lobe tip
        (-0.55, 0.04),
        (-0.84, 0.24),  # Lower-left lobe tip
        (-0.32, 0.34),
        (-0.45, 0.50),
        (-0.05, 0.56),
    ]


def build_anim_17_autumn_leaves() -> str:
    """9:16 1080x1920 5s tumbling autumn red/amber maple leaves drifting on black (Screen, seamless loop)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(1717)
    base_leaf = _maple_leaf_local_pts()

    n_leaves = 56
    wrap_w, wrap_h = w + 180.0, h + 180.0
    x0 = rng.uniform(0.0, wrap_w, n_leaves)
    y0 = rng.uniform(0.0, wrap_h, n_leaves)
    # Integer loop wraps over 5.0s -> 100% seamless loop
    vy_cycles = rng.choice([1, 2], size=n_leaves, p=[0.62, 0.38])
    vx_cycles = rng.choice([-1, 0, -1], size=n_leaves)
    sway_amp = rng.uniform(36.0, 115.0, n_leaves)
    sway_cyc = rng.choice([1, 2, 3], size=n_leaves)
    spin_cyc = rng.choice([-2, -1, 1, 2], size=n_leaves)
    tumble_cyc = rng.choice([1, 2, 3], size=n_leaves)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_leaves)
    sizes = rng.uniform(22.0, 56.0, n_leaves)
    palette = [
        (242, 52, 36),   # Crimson maple
        (255, 92, 26),   # Flame orange-red
        (248, 138, 22),  # Autumn amber
        (255, 190, 46),  # Golden maple
        (218, 38, 48),   # Deep scarlet
    ]
    cols = [palette[int(c)] for c in rng.integers(0, len(palette), n_leaves)]

    out = ANIM_DIR / "anim_17_秋日红枫落叶飘舞_AutumnLeaves_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames  # [0, 1) periodic
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(n_leaves):
            px = (x0[k] + vx_cycles[k] * wrap_w * u + math.sin(2.0 * math.pi * sway_cyc[k] * u + ph[k]) * sway_amp[k]) % wrap_w - 90.0
            py = (y0[k] + vy_cycles[k] * wrap_h * u) % wrap_h - 90.0
            ang = 2.0 * math.pi * spin_cyc[k] * u + ph[k]
            ca, sa = math.cos(ang), math.sin(ang)
            # 3D tumbling pitch squash
            pitch = 0.34 + 0.66 * abs(math.cos(2.0 * math.pi * tumble_cyc[k] * u + ph[k] * 1.3))
            s = float(sizes[k])
            pts = []
            for lx, ly in base_leaf:
                sx = lx * s
                sy = ly * s * pitch
                pts.append((px + sx * ca - sy * sa, py + sx * sa + sy * ca))
            r, g, b = cols[k]
            alpha = int(175 + 70 * (s / 56.0))
            d.polygon(pts, fill=(r, g, b, alpha), outline=(min(255, r + 35), min(255, g + 55), min(255, b + 30), min(255, alpha + 20)))
            # Subtle bright central leaf vein
            v0 = (px - s * 0.55 * pitch * sa, py + s * 0.55 * pitch * ca)
            v1 = (px + s * 0.78 * pitch * sa, py - s * 0.78 * pitch * ca)
            d.line((v0, v1), fill=(255, 224, 148, int(alpha * 0.55)), width=2)

        proc.stdin.write(add_pil_bloom(img, radius=7.0, gain=0.45, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_18_dandelion_seeds() -> str:
    """9:16 1080x1920 5s delicate glowing white dandelion pappus seeds drifting on black (Screen, seamless loop)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(1818)

    wrap_w, wrap_h = w + 180.0, h + 180.0
    n_seeds = 46
    x0 = rng.uniform(0.0, wrap_w, n_seeds)
    y0 = rng.uniform(0.0, wrap_h, n_seeds)
    vx_cyc = rng.choice([1, 2], size=n_seeds, p=[0.72, 0.28])
    vy_cyc = rng.choice([-1, 0], size=n_seeds, p=[0.78, 0.22])
    sway_a = rng.uniform(22.0, 72.0, n_seeds)
    sway_cyc = rng.choice([1, 2], size=n_seeds)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_seeds)
    sz = rng.uniform(18.0, 44.0, n_seeds)
    tilt0 = rng.uniform(-0.45, 0.35, n_seeds)

    # Fine floating fluff motes
    n_motes = 64
    mx0 = rng.uniform(0.0, wrap_w, n_motes)
    my0 = rng.uniform(0.0, wrap_h, n_motes)
    mvx = rng.choice([1, 2], size=n_motes)
    mvy = rng.choice([-1, 0], size=n_motes)
    mr = rng.uniform(2.5, 9.5, n_motes)
    mph = rng.uniform(0.0, 2.0 * math.pi, n_motes)

    out = ANIM_DIR / "anim_18_蒲公英白色绒毛飘浮_DandelionSeeds_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # Soft drifting fluff motes
        for m in range(n_motes):
            mx = (mx0[m] + mvx[m] * wrap_w * u) % wrap_w - 90.0
            my = (my0[m] + mvy[m] * wrap_h * u + math.sin(2.0 * math.pi * u + mph[m]) * 32.0) % wrap_h - 90.0
            r = float(mr[m])
            tw = 0.55 + 0.45 * math.sin(4.0 * math.pi * u + mph[m])
            a = int(155 * tw)
            d.ellipse((mx - r, my - r, mx + r, my + r), fill=(242, 248, 255, a))

        # Detailed dandelion seed parachutes
        for k in range(n_seeds):
            px = (x0[k] + vx_cyc[k] * wrap_w * u + math.sin(2.0 * math.pi * sway_cyc[k] * u + ph[k]) * sway_a[k] * 0.45) % wrap_w - 90.0
            py = (y0[k] + vy_cyc[k] * wrap_h * u + math.cos(2.0 * math.pi * sway_cyc[k] * u + ph[k]) * sway_a[k]) % wrap_h - 90.0
            ang = tilt0[k] + 0.38 * math.sin(2.0 * math.pi * sway_cyc[k] * u + ph[k])
            ca, sa = math.cos(ang), math.sin(ang)
            s = float(sz[k])
            alpha = int(170 + 80 * (s / 44.0))

            # Stem from top pappus hub (0, -s*0.55) to seed bottom (0, +s*0.75)
            hub_x = px - (-s * 0.48) * sa
            hub_y = py + (-s * 0.48) * ca
            bot_x = px - (s * 0.72) * sa
            bot_y = py + (s * 0.72) * ca
            d.line((hub_x, hub_y, bot_x, bot_y), fill=(235, 244, 255, int(alpha * 0.85)), width=max(1, int(s * 0.05)))

            # Tiny glowing warm-white seed achene at base
            sr = max(2.5, s * 0.12)
            d.ellipse((bot_x - sr, bot_y - sr * 1.4, bot_x + sr, bot_y + sr * 1.4), fill=(255, 248, 226, alpha))

            # Umbrella pappus fine radiating white silk filaments (11 filaments fanning upward)
            for f_idx in range(11):
                fan = -1.25 + 2.50 * (f_idx / 10.0)
                fa = ang - math.pi / 2.0 + fan * 0.82
                flen = s * (0.68 + 0.28 * math.cos(fan * 0.8))
                fx = hub_x + math.cos(fa) * flen
                fy = hub_y + math.sin(fa) * flen
                d.line((hub_x, hub_y, fx, fy), fill=(246, 251, 255, int(alpha * 0.78)), width=1)
                d.ellipse((fx - 1.5, fy - 1.5, fx + 1.5, fy + 1.5), fill=(255, 255, 255, alpha))

            # Soft glowing crown hub
            hr = s * 0.16
            d.ellipse((hub_x - hr, hub_y - hr, hub_x + hr, hub_y + hr), fill=(255, 255, 255, int(alpha * 0.9)))

        proc.stdin.write(add_pil_bloom(img, radius=8.5, gain=0.68, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_19_water_caustics() -> str:
    """16:9 1920x1080 5s shimmering underwater sunlight caustic web ripples on black (Screen, seamless loop)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = xx / rw * 2.0 * math.pi
    yn = yy / rh * 2.0 * math.pi * (rh / rw)

    # Gentle top-down sunlight attenuation (brighter upper water, fades gracefully near bottom)
    depth_fade = np.clip(1.08 - 0.52 * (yy / rh), 0.35, 1.0).astype(np.float32)

    out = ANIM_DIR / "anim_19_水下阳光焦散波纹光影_WaterCaustics_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    def caustic_layer(x: np.ndarray, y: np.ndarray, phase: float) -> np.ndarray:
        # Domain-warped intersecting water wave crests -> authentic bright razor caustic filaments
        wx = x + 0.55 * np.sin(y * 1.7 + phase) + 0.35 * np.cos(x * 1.3 - y * 1.1 - phase)
        wy = y + 0.55 * np.cos(x * 1.6 - phase) + 0.35 * np.sin(x * 1.1 + y * 1.5 + phase)
        v1 = np.sin(wx * 2.4 + wy * 1.2 + phase)
        v2 = np.sin(wx * 1.3 - wy * 2.5 - phase)
        v3 = np.sin(wx * 1.8 + wy * 2.1 - 2.0 * phase)
        # Sharp bright ridges where wave sum crosses zero (optical focusing cusp)
        cusp1 = 1.0 / (1.0 + (np.abs(v1 + v2) * 3.8) ** 2.2)
        cusp2 = 1.0 / (1.0 + (np.abs(v2 + v3) * 4.0) ** 2.2)
        return np.clip((cusp1 * 0.68 + cusp2 * 0.56) ** 1.35, 0.0, 1.0)

    for i in range(frames):
        ph = 2.0 * math.pi * (i / frames)
        # Subtle RGB refractive dispersion across caustic webs
        c_r = caustic_layer(xn * 2.1 + 0.05, yn * 2.1 + 0.03, ph) * 0.72 + caustic_layer(xn * 3.4, yn * 3.4, -ph) * 0.38
        c_g = caustic_layer(xn * 2.1, yn * 2.1, ph) * 0.88 + caustic_layer(xn * 3.4, yn * 3.4, -ph) * 0.45
        c_b = caustic_layer(xn * 2.1 - 0.05, yn * 2.1 - 0.03, ph) * 0.96 + caustic_layer(xn * 3.4, yn * 3.4, -ph) * 0.52

        r = np.clip(c_r * 0.62 + (c_g ** 2.2) * 0.55, 0.0, 1.0) * depth_fade
        g = np.clip(c_g * 0.92 + (c_g ** 2.2) * 0.35, 0.0, 1.0) * depth_fade
        b = np.clip(c_b * 1.08 + (c_b ** 2.2) * 0.25, 0.0, 1.0) * depth_fade
        proc.stdin.write(upscale_rgb(np.stack([r, g, b], axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_20_gold_rune_circle() -> str:
    """9:16 1080x1920 5s ornate counter-rotating golden mystical geometric circle on black (Screen, ZERO text)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0
    rng = np.random.default_rng(2020)

    # Rising golden spirit sparks around the array (seamless periodic loop)
    n_sp = 42
    sp_ang = rng.uniform(0.0, 2.0 * math.pi, n_sp)
    sp_rad = rng.uniform(140.0, 460.0, n_sp)
    sp_y0 = rng.uniform(0.0, 720.0, n_sp)
    sp_r = rng.uniform(2.5, 6.5, n_sp)
    sp_ph = rng.uniform(0.0, 2.0 * math.pi, n_sp)

    out = ANIM_DIR / "anim_20_金色古风法阵旋转光环_GoldRuneCircle_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    def draw_regular_poly(d: ImageDraw.ImageDraw, r: float, sides: int, angle: float, col: tuple, width: int) -> None:
        pts = [(cx + math.cos(angle + 2 * math.pi * k / sides) * r, cy + math.sin(angle + 2 * math.pi * k / sides) * r) for k in range(sides)]
        pts.append(pts[0])
        d.line(pts, fill=col, width=width, joint="curve")

    for i in range(frames):
        u = i / frames
        a_cw = 2.0 * math.pi * u
        a_ccw = -2.0 * math.pi * u
        pulse = 0.84 + 0.16 * math.sin(4.0 * math.pi * u)

        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        gold_hi = (255, 232, 142, int(245 * pulse))
        gold_mid = (255, 192, 68, int(225 * pulse))
        gold_warm = (232, 138, 32, int(185 * pulse))

        # Concentric sacred rings
        for rad, col, wid in [
            (435, gold_mid, 5),
            (418, gold_warm, 2),
            (356, gold_hi, 4),
            (342, gold_warm, 2),
            (248, gold_mid, 3),
            (132, gold_hi, 4),
            (64, gold_mid, 3),
        ]:
            d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=col, width=wid)

        # 72 precision compass degree ticks between r=418 and r=435
        for k in range(72):
            ang = a_cw + 2.0 * math.pi * k / 72.0
            r_in = 406 if k % 6 == 0 else 418
            x0, y0 = cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in
            x1, y1 = cx + math.cos(ang) * 435, cy + math.sin(ang) * 435
            d.line((x0, y0, x1, y1), fill=gold_hi if k % 6 == 0 else gold_warm, width=3 if k % 6 == 0 else 2)

        # 12 pure abstract geometric diamond-chevron sigils in outer ring band (ZERO text/characters)
        for k in range(12):
            ang = a_ccw + 2.0 * math.pi * k / 12.0
            ca, sa = math.cos(ang), math.sin(ang)
            mx, my = cx + ca * 387, cy + sa * 387
            # Small radial diamond emblem
            tx, ty = -sa, ca
            p_out = (mx + ca * 18, my + sa * 18)
            p_in = (mx - ca * 18, my - sa * 18)
            p_l = (mx + tx * 11, my + ty * 11)
            p_r = (mx - tx * 11, my - ty * 11)
            d.polygon([p_out, p_l, p_in, p_r], outline=gold_hi, fill=(255, 206, 86, int(75 * pulse)))
            # Flanking geometric dot
            ang2 = ang + math.pi / 12.0
            dx, dy = cx + math.cos(ang2) * 387, cy + math.sin(ang2) * 387
            d.ellipse((dx - 5, dy - 5, dx + 5, dy + 5), fill=gold_hi)

        # Rotating sacred octagram (two offset squares) + inner hexagram (two offset triangles)
        draw_regular_poly(d, 342, 4, a_cw, gold_hi, 4)
        draw_regular_poly(d, 342, 4, a_cw + math.pi / 4.0, gold_mid, 4)
        draw_regular_poly(d, 248, 3, a_ccw * 2.0, gold_hi, 4)
        draw_regular_poly(d, 248, 3, a_ccw * 2.0 + math.pi, gold_mid, 4)

        # 8 decorative lotus-petal outer arcs
        for k in range(8):
            ang = a_cw + 2.0 * math.pi * k / 8.0
            px = cx + math.cos(ang) * 435
            py = cy + math.sin(ang) * 435
            d.ellipse((px - 28, py - 28, px + 28, py + 28), outline=gold_mid, width=3)
            d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=(255, 246, 205, 245))

        # Center glowing golden energy core + 6-spoke starburst
        for k in range(6):
            ang = a_ccw * 2.0 + math.pi * k / 3.0
            d.line(
                (cx + math.cos(ang) * 20, cy + math.sin(ang) * 20, cx + math.cos(ang) * 128, cy + math.sin(ang) * 128),
                fill=gold_mid,
                width=3,
            )
        d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=(255, 242, 185, int(210 * pulse)))

        # Rising golden spirit motes
        for k in range(n_sp):
            sy_off = (sp_y0[k] + u * 720.0) % 720.0
            fade = math.sin(math.pi * sy_off / 720.0)
            sx = cx + math.cos(sp_ang[k] + a_cw * 0.5) * sp_rad[k]
            sy = cy + 360.0 - sy_off
            sr = float(sp_r[k])
            a = int(210 * fade * (0.65 + 0.35 * math.sin(6.0 * math.pi * u + sp_ph[k])))
            d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 232, 140, a))

        proc.stdin.write(add_pil_bloom(img, radius=12.0, gain=0.88, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_21_vhs_tracking() -> str:
    """16:9 1920x1080 5s analog VHS tracking noise bands, RGB bleed & CRT scanlines on black (Screen, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 960, 540
    frames = int(fps * dur)
    rng = np.random.default_rng(2121)

    yy = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    scanlines = (np.arange(rh) % 3 == 0).astype(np.float32)[:, None, None]

    out = ANIM_DIR / "anim_21_复古VHS磁带噪波扫描线_VHSTracking_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        t = i / fps
        # Subtle baseline analog tape hiss + gentle CRT scanline sheen on pure black
        noise_coarse = rng.uniform(0.0, 1.0, (rh, rw // 4)).astype(np.float32)
        noise = np.repeat(noise_coarse, 4, axis=1)
        base = noise * 0.055 + scanlines[:, :, 0] * 0.045

        canvas = np.stack([base * 0.92, base * 0.98, base * 1.08], axis=-1)

        # Two rolling VHS tracking distortion bands sweeping vertically
        b1_y = (0.12 + u * 1.0) % 1.0
        b2_y = (0.68 - u * 2.0) % 1.0
        band1 = np.exp(-(((yy - b1_y) / 0.032) ** 2))
        band2 = np.exp(-(((yy - b2_y) / 0.018) ** 2)) * (0.55 + 0.45 * math.sin(t * 7.5))
        band_mask = np.clip(band1 + band2, 0.0, 1.0)

        # Horizontal streaky tape snow inside tracking bands
        streak_raw = rng.uniform(0.0, 1.0, (rh, rw // 12)).astype(np.float32)
        streak = np.repeat(streak_raw, 12, axis=1)
        snow = (streak > 0.56).astype(np.float32) * streak * band_mask

        # Chromatic RGB horizontal tracking bleed (classic VHS Y/C offset)
        canvas[:, :, 0] += np.roll(snow, 9, axis=1) * 0.72
        canvas[:, :, 1] += snow * 0.85
        canvas[:, :, 2] += np.roll(snow, -9, axis=1) * 0.92

        # Bottom head-switching VHS distortion strip (authentic analog tape bottom edge)
        head_y = rh - 18
        hs_noise = np.repeat(rng.uniform(0.0, 0.75, (18, rw // 16)).astype(np.float32), 16, axis=1)
        canvas[head_y:, :, 0] += np.roll(hs_noise, 6, axis=1) * 0.55
        canvas[head_y:, :, 1] += hs_noise * 0.65
        canvas[head_y:, :, 2] += np.roll(hs_noise, -6, axis=1) * 0.75

        # Crisp random horizontal white/cyan dropout hairlines (2-5 per frame)
        for _ in range(int(rng.integers(2, 6))):
            dy = int(rng.integers(10, rh - 24))
            dx0 = int(rng.integers(0, rw - 80))
            dlen = int(rng.integers(50, 320))
            dx1 = min(rw, dx0 + dlen)
            amp = float(rng.uniform(0.45, 0.95))
            canvas[dy : dy + 2, dx0:dx1, :] += np.array([amp * 0.9, amp, amp * 1.05], dtype=np.float32)

        # Darken alternating scanline troughs slightly for crisp CRT look
        canvas *= 1.0 - 0.28 * scanlines
        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_22_cosmic_stardust() -> str:
    """9:16 1080x1920 5s dreamy rising violet-blue stardust & twinkling star glints on black (Screen, seamless loop)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    rng = np.random.default_rng(2222)

    # Subtle drifting violet-indigo nebula mist veil (100% periodic tileable -> zero roll seam)
    fbm1 = make_tileable_fbm(rw, rh, seed=221)
    fbm2 = make_tileable_fbm(rw, rh, seed=222)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    edge_vig = np.exp(-(((xx / rw - 0.5) / 0.52) ** 2)) * 0.85

    n_part = 128
    x0 = rng.uniform(0.0, rw, n_part).astype(np.float32)
    y0 = rng.uniform(0.0, rh, n_part).astype(np.float32)
    # Integer vertical wrap cycles -> seamless 5s loop
    vy_cyc = rng.choice([1, 2], size=n_part, p=[0.68, 0.32]).astype(np.float32)
    sway_a = rng.uniform(5.0, 22.0, n_part).astype(np.float32)
    sway_cyc = rng.choice([1, 2], size=n_part).astype(np.float32)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_part).astype(np.float32)
    rad = rng.choice([1.6, 2.6, 4.4, 8.2, 14.0], size=n_part, p=[0.36, 0.30, 0.18, 0.11, 0.05]).astype(np.float32)
    tw_cyc = rng.choice([2, 3, 4], size=n_part).astype(np.float32)
    pal = np.array(
        [
            [0.62, 0.42, 1.00],  # Cosmic violet
            [0.32, 0.72, 1.00],  # Electric sky blue
            [0.88, 0.48, 1.00],  # Dreamy lavender-magenta
            [0.92, 0.96, 1.00],  # Diamond white
            [0.25, 0.92, 1.00],  # Cyan star
        ],
        dtype=np.float32,
    )
    p_cols = pal[rng.integers(0, len(pal), n_part)]
    is_cross = rng.random(n_part) < 0.22

    out = ANIM_DIR / "anim_22_梦幻紫蓝星尘上升微粒_CosmicStardust_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        # Gently rising cosmic nebula wisps
        sy1 = int((-u * rh) % rh)
        sy2 = int((-u * rh * 2) % rh)
        neb = np.clip((np.roll(fbm1, sy1, axis=0) * 0.55 + np.roll(fbm2, sy2, axis=0) * 0.45 - 0.44) * 1.4, 0.0, 1.0) * edge_vig * 0.30
        canvas = np.stack([neb * 0.58, neb * 0.32, neb * 1.08], axis=-1)

        for p in range(n_part):
            px = (x0[p] + math.sin(2.0 * math.pi * sway_cyc[p] * u + ph[p]) * sway_a[p]) % rw
            py = (y0[p] - vy_cyc[p] * rh * u) % rh
            r = float(rad[p])
            tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(2.0 * math.pi * tw_cyc[p] * u + ph[p]))
            amp = tw * (0.42 if r > 7.0 else 1.05)

            pad = int(r * 3.0) + 3
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            dx = gx - px
            dy = gy - py
            gval = np.exp(-((dx * dx + dy * dy) / (r * r)) * 1.55) * amp
            if is_cross[p] and r <= 5.0:
                # 4-point twinkling star diamond glint
                sp_h = np.exp(-((dy / 0.85) ** 2 + (dx / (r * 2.8)) ** 2)) * amp * 0.85
                sp_v = np.exp(-((dx / 0.85) ** 2 + (dy / (r * 2.8)) ** 2)) * amp * 0.85
                gval = np.maximum(gval, np.maximum(sp_h, sp_v))
            canvas[iy0:iy1, ix0:ix1] += gval[:, :, None] * p_cols[p][None, None, :]

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_23_tech_radar_rings() -> str:
    """16:9 1920x1080 5s futuristic sci-fi sonar radar rings & rotating sweep HUD on black (Screen, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0

    # 6 radar target positions (angle_deg, radius) — pinged brightly as sweep arm crosses them
    targets = [
        (35.0, 210.0),
        (112.0, 345.0),
        (168.0, 165.0),
        (228.0, 405.0),
        (292.0, 275.0),
        (338.0, 360.0),
    ]

    out = ANIM_DIR / "anim_23_科技数据雷达环形波纹_TechRadarRings_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames  # Seamless 5s loop (1 full radar rotation or 2 rotations)
        sweep_deg = (u * 720.0 - 90.0) % 360.0  # 2 full crisp sweeps in 5s

        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # Subtle precision crosshairs & radial axis lines
        d.line((cx - 520, cy, cx + 520, cy), fill=(0, 185, 225, 55), width=2)
        d.line((cx, cy - 490, cx, cy + 490), fill=(0, 185, 225, 55), width=2)
        for diag_a in (45, 135):
            ar = math.radians(diag_a)
            d.line(
                (cx - math.cos(ar) * 460, cy - math.sin(ar) * 460, cx + math.cos(ar) * 460, cy + math.sin(ar) * 460),
                fill=(0, 165, 215, 36),
                width=2,
            )

        # Static concentric telemetry rings + degree ticks
        for rad, alp, wid in [(120, 90, 2), (240, 110, 2), (360, 130, 3), (460, 175, 4)]:
            d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=(0, 228, 255, alp), width=wid)
        for k in range(72):
            ang = math.radians(k * 5.0)
            r0 = 442 if k % 6 == 0 else 450
            d.line(
                (cx + math.cos(ang) * r0, cy + math.sin(ang) * r0, cx + math.cos(ang) * 460, cy + math.sin(ang) * 460),
                fill=(45, 240, 255, 180 if k % 6 == 0 else 95),
                width=3 if k % 6 == 0 else 2,
            )

        # 3 staggered expanding glowing sonar wave ripples
        for w_idx in range(3):
            wp = (u * 2.0 + w_idx / 3.0) % 1.0
            wr = 25.0 + wp * 455.0
            wa = int(215 * ((1.0 - wp) ** 1.35) * min(1.0, wp * 6.0))
            d.ellipse((cx - wr, cy - wr, cx + wr, cy + wr), outline=(45, 245, 255, wa), width=4)

        # Rotating segmented orbital HUD arcs (pure geometry)
        a_rot = u * 360.0
        for start_off in (0, 120, 240):
            d.arc((cx - 492, cy - 492, cx + 492, cy + 492), start=a_rot + start_off, end=a_rot + start_off + 64, fill=(28, 170, 255, 195), width=6)
        for start_off in (30, 210):
            d.arc((cx - 300, cy - 300, cx + 300, cy + 300), start=-a_rot * 2.0 + start_off, end=-a_rot * 2.0 + start_off + 75, fill=(0, 255, 218, 155), width=4)

        # Radar rotating sweep trailing gradient fan (14 stepped slices for smooth tail)
        for s_idx in range(14):
            frac = 1.0 - s_idx / 14.0
            a_end = sweep_deg - s_idx * 4.0
            a_start = a_end - 4.2
            alp = int(68 * (frac ** 1.8))
            d.pieslice((cx - 458, cy - 458, cx + 458, cy + 458), start=a_start, end=a_end, fill=(0, 238, 255, alp))

        # Bright leading radar needle line
        sr = math.radians(sweep_deg)
        d.line((cx, cy, cx + math.cos(sr) * 460, cy + math.sin(sr) * 460), fill=(190, 252, 255, 255), width=4)

        # Pulsing target lock blips illuminated after sweep passes
        for t_deg, t_rad in targets:
            delta = (sweep_deg - t_deg) % 360.0
            decay = math.exp(-delta / 75.0)
            if decay > 0.06:
                tr = math.radians(t_deg)
                tx, ty = cx + math.cos(tr) * t_rad, cy + math.sin(tr) * t_rad
                ring_r = 12.0 + (1.0 - decay) * 32.0
                a_blip = int(255 * decay)
                d.ellipse((tx - ring_r, ty - ring_r, tx + ring_r, ty + ring_r), outline=(92, 255, 235, a_blip), width=3)
                d.ellipse((tx - 7, ty - 7, tx + 7, ty + 7), fill=(235, 255, 255, a_blip))

        # Center emitter node
        d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=(220, 252, 255, 255))

        proc.stdin.write(add_pil_bloom(img, radius=10.0, gain=0.78, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_24_soft_bokeh_glow() -> str:
    """9:16 1080x1920 5s dreamy pastel rainbow large soft bokeh circles breathing on black (Screen, seamless loop)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    rng = np.random.default_rng(2424)

    n_orbs = 38
    cx0 = rng.uniform(20.0, rw - 20.0, n_orbs).astype(np.float32)
    cy0 = rng.uniform(20.0, rh - 20.0, n_orbs).astype(np.float32)
    dx_a = rng.uniform(14.0, 42.0, n_orbs).astype(np.float32)
    dy_a = rng.uniform(18.0, 56.0, n_orbs).astype(np.float32)
    base_r = rng.uniform(18.0, 66.0, n_orbs).astype(np.float32)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_orbs).astype(np.float32)
    br_cyc = rng.choice([1, 2], size=n_orbs).astype(np.float32)
    # Dreamy pastel rainbow palette
    palette = np.array(
        [
            [1.00, 0.56, 0.72],  # Rose pink
            [1.00, 0.78, 0.44],  # Peach gold
            [0.44, 0.96, 0.86],  # Mint aqua
            [0.48, 0.76, 1.00],  # Sky blue
            [0.80, 0.58, 1.00],  # Soft lavender
            [1.00, 0.92, 0.68],  # Warm champagne
        ],
        dtype=np.float32,
    )
    cols = palette[rng.integers(0, len(palette), n_orbs)]
    alphas = rng.uniform(0.24, 0.52, n_orbs).astype(np.float32)

    out = ANIM_DIR / "anim_24_柔和七彩散景大光斑呼吸_SoftBokehGlow_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        canvas = np.zeros((rh, rw, 3), dtype=np.float32)
        for p in range(n_orbs):
            px = cx0[p] + math.sin(2.0 * math.pi * u + ph[p]) * dx_a[p]
            py = cy0[p] + math.cos(2.0 * math.pi * u + ph[p] * 1.3) * dy_a[p]
            breath = 0.52 + 0.48 * math.sin(2.0 * math.pi * br_cyc[p] * u + ph[p])
            r = float(base_r[p]) * (0.88 + 0.22 * breath)
            amp = float(alphas[p]) * (0.45 + 0.55 * breath)

            pad = int(r * 1.55) + 3
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            dn = np.sqrt((gx - px) ** 2 + (gy - py) ** 2) / max(r, 1.0)
            # Authentic cinema aperture bokeh disc: soft flat interior + subtle optical ring edge
            disc = 1.0 - smoothstep(0.76, 1.15, dn)
            rim = np.exp(-(((dn - 0.88) / 0.14) ** 2)) * 0.35
            halo = np.exp(-(dn * dn) * 1.1) * 0.24
            gval = (disc * 0.72 + rim + halo) * amp
            canvas[iy0:iy1, ix0:ix1] += gval[:, :, None] * cols[p][None, None, :]

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_25_gold_frame_glow() -> str:
    """16:9 1920x1080 5s cinematic luxury golden border frame with traveling light glints on black (Screen, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)

    # Outer and inner perimeter coordinates
    m_out_x, m_out_y = 56.0, 46.0
    m_in_x, m_in_y = 74.0, 64.0
    outer_pts = [
        (m_out_x, m_out_y),
        (w - m_out_x, m_out_y),
        (w - m_out_x, h - m_out_y),
        (m_out_x, h - m_out_y),
    ]
    inner_pts = [
        (m_in_x, m_in_y),
        (w - m_in_x, m_in_y),
        (w - m_in_x, h - m_in_y),
        (m_in_x, h - m_in_y),
    ]

    out = ANIM_DIR / "anim_25_电影宽幅金色边框流光_GoldFrameGlow_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        breath = 0.80 + 0.20 * math.sin(4.0 * math.pi * u)

        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # Subtle champagne-gold base double border
        d.rectangle((m_out_x, m_out_y, w - m_out_x, h - m_out_y), outline=(228, 174, 68, int(190 * breath)), width=4)
        d.rectangle((m_in_x, m_in_y, w - m_in_x, h - m_in_y), outline=(196, 138, 42, int(145 * breath)), width=2)

        # Luxury geometric corner brackets & diamond flourishes (pure shapes, zero text)
        corners = [
            (m_out_x, m_out_y, 1, 1),
            (w - m_out_x, m_out_y, -1, 1),
            (w - m_out_x, h - m_out_y, -1, -1),
            (m_out_x, h - m_out_y, 1, -1),
        ]
        for cx0, cy0, sx, sy in corners:
            # Stepped art-deco cinema corner accent
            d.line((cx0, cy0, cx0 + sx * 92, cy0), fill=(255, 224, 132, 240), width=6)
            d.line((cx0, cy0, cx0, cy0 + sy * 92), fill=(255, 224, 132, 240), width=6)
            d.line((cx0 + sx * 26, cy0 + sy * 26, cx0 + sx * 68, cy0 + sy * 26), fill=(255, 206, 98, 210), width=3)
            d.line((cx0 + sx * 26, cy0 + sy * 26, cx0 + sx * 26, cy0 + sy * 68), fill=(255, 206, 98, 210), width=3)
            # Corner diamond jewel
            dx, dy = cx0 + sx * 18, cy0 + sy * 18
            d.polygon([(dx, dy - 9), (dx + 9, dy), (dx, dy + 9), (dx - 9, dy)], fill=(255, 242, 186, 245))

        # Twin molten-gold traveling specular light comets racing around outer & inner frames
        for offset, path_pts, direction in [(0.0, outer_pts, 1.0), (0.5, outer_pts, 1.0), (0.25, inner_pts, -1.0), (0.75, inner_pts, -1.0)]:
            head_f = (offset + direction * u) % 1.0
            tail_steps = 28
            for s_idx in range(tail_steps):
                frac = 1.0 - s_idx / tail_steps
                p0 = sample_polyline_point(path_pts, (head_f - direction * (s_idx * 0.0042)) % 1.0)
                p1 = sample_polyline_point(path_pts, (head_f - direction * ((s_idx + 1) * 0.0042)) % 1.0)
                if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 120:
                    alp = int(255 * (frac ** 1.6))
                    col = (255, int(218 + 37 * frac), int(112 + 128 * frac), alp)
                    d.line((p0, p1), fill=col, width=max(2, int(9 * frac)))
            # Starburst glint right at comet head
            hx, hy = sample_polyline_point(path_pts, head_f)
            d.ellipse((hx - 12, hy - 12, hx + 12, hy + 12), fill=(255, 250, 224, 250))
            d.line((hx - 34, hy, hx + 34, hy), fill=(255, 244, 198, 215), width=3)
            d.line((hx, hy - 34, hx, hy + 34), fill=(255, 244, 198, 215), width=3)

        proc.stdin.write(add_pil_bloom(img, radius=11.0, gain=0.86, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_26_blizzard_wind() -> str:
    """9:16 1080x1920 5s fierce sideways blizzard wind streaks & icy blowing snow mist on black (Screen, seamless loop)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(2626)

    # Seamlessly periodic horizontally stretched blowing wind-mist FBM texture (ZERO roll seam)
    mw, mh = 270, 480
    fbm_mist = make_tileable_fbm(mw // 3, mh, seed=266)
    # Periodic horizontal stretch by 3x so wrap boundary remains 100% seamless
    tiled_h = np.tile(fbm_mist, (1, 3))
    up_h = np.asarray(
        Image.fromarray((tiled_h * 255).astype(np.uint8), mode="L").resize((mw * 3, mh), Image.Resampling.BICUBIC),
        dtype=np.float32,
    ) / 255.0
    fbm_mist = up_h[:, mw : mw * 2]

    # 290 wind-whipped snow streaks racing steeply across screen (seamless loop wrap)
    n_s = 290
    wrap_w, wrap_h = w + 240.0, h + 240.0
    x0 = rng.uniform(0.0, wrap_w, n_s)
    y0 = rng.uniform(0.0, wrap_h, n_s)
    vx_cyc = rng.choice([-4, -5, -6, -8], size=n_s, p=[0.25, 0.30, 0.25, 0.20])
    vy_cyc = rng.choice([1, 2], size=n_s, p=[0.65, 0.35])
    lengths = rng.uniform(34.0, 128.0, n_s)
    widths = rng.choice([2, 3, 5, 7], size=n_s, p=[0.42, 0.32, 0.18, 0.08])
    alphas = rng.integers(105, 240, n_s)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_s)

    out = ANIM_DIR / "anim_26_暴风雪横向急雪叠加层_BlizzardWind_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        gust = 0.72 + 0.28 * math.sin(4.0 * math.pi * u)

        # Blowing icy wind spindrift background layer
        sx = int((-u * mw * 3) % mw)
        sy = int((u * mh) % mh)
        mist = np.clip((np.roll(np.roll(fbm_mist, sx, axis=1), sy, axis=0) - 0.42) * 1.35, 0.0, 1.0) * 0.42 * gust
        mist_rgb = np.stack([mist * 0.80, mist * 0.92, mist * 1.08], axis=-1)
        mist_u8 = np.clip(mist_rgb * 255.0, 0, 255).astype(np.uint8)
        img = Image.fromarray(mist_u8, mode="RGB").resize((w, h), Image.Resampling.BILINEAR)
        d = ImageDraw.Draw(img, "RGBA")

        # High-velocity diagonal snow gale streaks
        for k in range(n_s):
            px = (x0[k] + vx_cyc[k] * wrap_w * u) % wrap_w - 120.0
            py = (y0[k] + vy_cyc[k] * wrap_h * u + math.sin(4.0 * math.pi * u + ph[k]) * 26.0) % wrap_h - 120.0
            L = float(lengths[k]) * (0.85 + 0.30 * gust)
            # Steep ~72-deg wind angle (sweeping hard right-to-left & slightly downward)
            dx = -L * 0.94
            dy = L * 0.34
            a = int(min(255, alphas[k] * (0.82 + 0.25 * gust)))
            d.line((px, py, px + dx, py + dy), fill=(224, 240, 255, a), width=int(widths[k]))
            if widths[k] >= 5:
                # Motion-blurred snowflake core dot at leading tip
                d.ellipse((px + dx - 4, py + dy - 4, px + dx + 4, py + dy + 4), fill=(246, 252, 255, a))

        proc.stdin.write(add_pil_bloom(img, radius=6.0, gain=0.42, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_27_circular_eq() -> str:
    """16:9 1920x1080 5s dual-channel mirrored circular audio spectrum equalizer on black (Screen, ZERO text, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0
    rng = np.random.default_rng(2727)

    n_half = 36  # 36 bars per channel -> 72 total bars symmetrically mirrored Left & Right
    # Exact integer harmonic frequencies over 5.0s -> 100% seamless loop
    f1 = rng.choice([2, 3, 4, 5, 6], size=n_half)
    f2 = rng.choice([4, 6, 8, 10], size=n_half)
    ph1 = rng.uniform(0.0, 2.0 * math.pi, n_half)
    ph2 = rng.uniform(0.0, 2.0 * math.pi, n_half)

    out = ANIM_DIR / "anim_27_双声道圆环音频律动光圈_CircularEQ_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        # 120 BPM energetic beat pulse (10 beats in 5.0s)
        beat_phase = (u * 10.0) % 1.0
        kick = math.exp(-beat_phase * 5.2)
        base_r = 215.0 + 18.0 * kick

        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # Expanding beat bass shock ring
        shock_r = base_r + 16.0 + beat_phase * 225.0
        shock_a = int(135 * ((1.0 - beat_phase) ** 1.6))
        d.ellipse((cx - shock_r, cy - shock_r, cx + shock_r, cy + shock_r), outline=(92, 212, 255, shock_a), width=3)

        # Inner core glowing aperture ring
        d.ellipse((cx - base_r, cy - base_r, cx + base_r, cy + base_r), outline=(145, 240, 255, 240), width=5)
        d.ellipse((cx - (base_r - 16), cy - (base_r - 16), cx + (base_r - 16), cy + (base_r - 16)), outline=(185, 88, 255, 165), width=3)

        # Dual-channel mirrored radial spectrum bars (Right channel: top->bottom clockwise; Left channel: mirrored)
        for k in range(n_half):
            frac = k / (n_half - 1)  # 0 at top (low bass), 1 at bottom (high treble)
            # Musical spectrum shape: punchy bass near top/sides, energetic mid-high shimmer
            bass_boost = math.exp(-((frac / 0.42) ** 2)) * kick * 0.65
            mid_wave = 0.5 + 0.5 * math.sin(2.0 * math.pi * f1[k] * u + ph1[k])
            hi_wave = 0.5 + 0.5 * math.cos(2.0 * math.pi * f2[k] * u + ph2[k])
            mag_r = np.clip(0.16 + 0.62 * mid_wave * (0.45 + 0.55 * hi_wave) + bass_boost, 0.08, 1.0)
            # Subtle stereo L/R phase variation for authentic dual-channel liveliness
            mid_l = 0.5 + 0.5 * math.sin(2.0 * math.pi * f1[k] * u + ph1[k] + 0.28)
            mag_l = np.clip(0.16 + 0.62 * mid_l * (0.45 + 0.55 * hi_wave) + bass_boost, 0.08, 1.0)

            # Color gradient along ring: electric cyan -> royal violet -> hot magenta -> warm gold
            hue = (0.52 + frac * 0.46) % 1.0
            cr, cg, cb = hsv_to_rgb_u8(hue, 0.86, 1.0)

            for side, mag in ((1.0, mag_r), (-1.0, mag_l)):
                ang = -math.pi / 2.0 + side * (frac * math.pi * 0.96 + 0.02 * math.pi)
                ca, sa = math.cos(ang), math.sin(ang)
                out_len = 22.0 + float(mag) * 195.0
                in_len = 10.0 + float(mag) * 58.0
                x_in, y_in = cx + ca * (base_r - in_len), cy + sa * (base_r - in_len)
                x_out, y_out = cx + ca * (base_r + out_len), cy + sa * (base_r + out_len)
                d.line((x_in, y_in, x_out, y_out), fill=(cr, cg, cb, 242), width=9)
                # Bright white-tinted peak cap dot
                px, py = cx + ca * (base_r + out_len + 12.0), cy + sa * (base_r + out_len + 12.0)
                d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 250, 255, 235))

        proc.stdin.write(add_pil_bloom(img, radius=11.0, gain=0.84, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_28_cyber_neon_frame() -> str:
    """9:16 1080x1920 5s cyberpunk chamfered neon cyan/magenta breathing border frame on black (Screen, ZERO text)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)

    # Chamfered octagonal-corner cyber perimeter frame
    mx, my, ch = 46.0, 56.0, 62.0
    outer_poly = [
        (mx + ch, my),
        (w - mx - ch, my),
        (w - mx, my + ch),
        (w - mx, h - my - ch),
        (w - mx - ch, h - my),
        (mx + ch, h - my),
        (mx, h - my - ch),
        (mx, my + ch),
    ]
    mx2, my2, ch2 = 66.0, 76.0, 52.0
    inner_poly = [
        (mx2 + ch2, my2),
        (w - mx2 - ch2, my2),
        (w - mx2, my2 + ch2),
        (w - mx2, h - my2 - ch2),
        (w - mx2 - ch2, h - my2),
        (mx2 + ch2, h - my2),
        (mx2, h - my2 - ch2),
        (mx2, my2 + ch2),
    ]

    out = ANIM_DIR / "anim_28_赛博霓虹边框呼吸流光_CyberNeonFrame_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        breath = 0.72 + 0.28 * math.sin(4.0 * math.pi * u)

        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # Outer neon tube rendered in fine gradient segments (cyan <-> violet <-> hot magenta)
        n_segs = 120
        for s_idx in range(n_segs):
            f0 = s_idx / n_segs
            f1 = (s_idx + 1) / n_segs
            p0 = sample_polyline_point(outer_poly, f0)
            p1 = sample_polyline_point(outer_poly, f1)
            mix = 0.5 + 0.5 * math.sin(2.0 * math.pi * (f0 - u))
            r = int(12 + 243 * mix)
            g = int(242 * (1.0 - 0.80 * mix))
            b = int(255 - 45 * mix)
            d.line((p0, p1), fill=(r, g, b, int(235 * breath)), width=8)
            d.line((p0, p1), fill=(min(255, r + 90), min(255, g + 90), 255, int(180 * breath)), width=3)

        # Inner subtle segmented tech hairline
        for k in range(len(inner_poly)):
            p0 = inner_poly[k]
            p1 = inner_poly[(k + 1) % len(inner_poly)]
            col = (0, 236, 255, int(135 * breath)) if k % 2 == 0 else (255, 58, 204, int(135 * breath))
            d.line((p0, p1), fill=col, width=3)

        # Geometric corner chevron accents on chamfered vertices (pure geometry, ZERO text)
        for v_idx, (vx, vy) in enumerate(outer_poly):
            col = (0, 248, 255, 245) if v_idx in (0, 1, 6, 7) else (255, 72, 212, 245)
            d.ellipse((vx - 6, vy - 6, vx + 6, vy + 6), fill=col)

        # 4 high-energy plasma light packets racing around the chamfered border
        for off, direction, base_col in [
            (0.00, 1.0, (0, 248, 255)),
            (0.50, 1.0, (255, 52, 206)),
            (0.25, -1.0, (148, 92, 255)),
            (0.75, -1.0, (0, 248, 255)),
        ]:
            head = (off + direction * u * 2.0) % 1.0
            for s_idx in range(22):
                frac = 1.0 - s_idx / 22.0
                p0 = sample_polyline_point(outer_poly, (head - direction * s_idx * 0.0045) % 1.0)
                p1 = sample_polyline_point(outer_poly, (head - direction * (s_idx + 1) * 0.0045) % 1.0)
                if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 120:
                    alp = int(255 * (frac ** 1.5))
                    cr = int(base_col[0] + (255 - base_col[0]) * (frac ** 2))
                    cg = int(base_col[1] + (255 - base_col[1]) * (frac ** 2))
                    cb = int(base_col[2] + (255 - base_col[2]) * (frac ** 2))
                    d.line((p0, p1), fill=(cr, cg, cb, alp), width=max(3, int(13 * frac)))
            hx, hy = sample_polyline_point(outer_poly, head)
            d.ellipse((hx - 11, hy - 11, hx + 11, hy + 11), fill=(255, 255, 255, 255))

        proc.stdin.write(add_pil_bloom(img, radius=14.0, gain=0.95, scale=4))

    close_ffmpeg(proc, out)
    return out.name


TASKS: dict[str, Callable[[], str]] = {
    "trans_17": build_trans_17_warp_speed,
    "trans_18": build_trans_18_pixel_dissolve_matte,
    "trans_19": build_trans_19_page_curl_matte,
    "trans_20": build_trans_20_bubble_rise,
    "trans_21": build_trans_21_sand_sweep_matte,
    "trans_22": build_trans_22_kaleido_prism,
    "trans_23": build_trans_23_split_doors_matte,
    "trans_24": build_trans_24_laser_grid_scan,
    "trans_25": build_trans_25_film_sprocket_flash,
    "trans_26": build_trans_26_dual_smoke_matte,
    "trans_27": build_trans_27_zoom_flare,
    "trans_28": build_trans_28_glitch_blocks_matte,
    "anim_17": build_anim_17_autumn_leaves,
    "anim_18": build_anim_18_dandelion_seeds,
    "anim_19": build_anim_19_water_caustics,
    "anim_20": build_anim_20_gold_rune_circle,
    "anim_21": build_anim_21_vhs_tracking,
    "anim_22": build_anim_22_cosmic_stardust,
    "anim_23": build_anim_23_tech_radar_rings,
    "anim_24": build_anim_24_soft_bokeh_glow,
    "anim_25": build_anim_25_gold_frame_glow,
    "anim_26": build_anim_26_blizzard_wind,
    "anim_27": build_anim_27_circular_eq,
    "anim_28": build_anim_28_cyber_neon_frame,
}


def _run_task(key: str) -> tuple[str, str, float]:
    t0 = time.perf_counter()
    fname = TASKS[key]()
    return key, fname, time.perf_counter() - t0


def main() -> int:
    parser = argparse.ArgumentParser(description="Render V3 60fps transitions (trans_17..28) & animations (anim_17..28).")
    parser.add_argument("--workers", type=int, default=6, help="Parallel worker processes (default: 6)")
    parser.add_argument("--only", nargs="*", default=None, help="Optional subset of task keys (e.g. trans_17 anim_20)")
    args = parser.parse_args()

    TRANS_DIR.mkdir(parents=True, exist_ok=True)
    ANIM_DIR.mkdir(parents=True, exist_ok=True)

    selected = args.only if args.only else list(TASKS.keys())
    unknown = [k for k in selected if k not in TASKS]
    if unknown:
        print(f"[ERR] Unknown task keys: {unknown}", file=sys.stderr)
        return 2

    t_start = time.perf_counter()
    with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futs = {pool.submit(_run_task, k): k for k in selected}
        for fut in concurrent.futures.as_completed(futs):
            key, fname, dt = fut.result()
            print(f"[OK] {key}: {fname} ({dt:.1f}s)", flush=True)

    print(f"[OK] Rendered {len(selected)} V3 VFX MP4s in {time.perf_counter() - t_start:.1f}s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
