#!/usr/bin/env python3
"""Render 10 seamless 6-second 60fps universal motion-background loops (mbg_01..mbg_10).

Strictly ZERO people, ZERO text, ZERO watermarks.
All loops are mathematically periodic over 360 frames (6.00s @ 60fps) for seamless playback.
Encoding: H.264 High Profile, yuv420p, CRF 18, +faststart via /opt/homebrew/bin/ffmpeg.
"""

from __future__ import annotations

import concurrent.futures
import json
import math
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
OUT_DIR = ROOT / "09_motion_backgrounds_动态循环背景视频"
FFMPEG = "/opt/homebrew/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"

FPS = 60
DURATION_S = 6.0
NUM_FRAMES = int(FPS * DURATION_S)  # 360 frames


def open_ffmpeg_mp4(out_path: Path, w: int, h: int, fps: int = FPS) -> subprocess.Popen:
    cmd = [
        FFMPEG,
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
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-profile:v",
        "high",
        "-crf",
        "18",
        "-preset",
        "medium",
        "-threads",
        "2",
        "-movflags",
        "+faststart",
        str(out_path),
    ]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def frame_to_bytes(arr_f32: np.ndarray, out_w: int, out_h: int, dither: np.ndarray | None = None) -> bytes:
    if dither is not None:
        arr = np.clip(arr_f32 + dither, 0.0, 1.0)
    else:
        arr = np.clip(arr_f32, 0.0, 1.0)
    u8 = (arr * 255.0 + 0.5).astype(np.uint8)
    if u8.shape[1] == out_w and u8.shape[0] == out_h:
        return u8.tobytes()
    img = Image.fromarray(u8, mode="RGB").resize((out_w, out_h), Image.Resampling.BILINEAR)
    return np.asarray(img, dtype=np.uint8).tobytes()


def make_periodic_noise(h: int, w: int, beta: float = 2.4, seed: int = 42) -> np.ndarray:
    """Generate a mathematically 2D-periodic smooth noise field in [0, 1] via rFFT."""
    rng = np.random.default_rng(seed)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    freq = np.sqrt(fx * fx + fy * fy)
    amp = np.where(freq > 0, np.power(np.maximum(freq, 1e-6), -beta / 2.0), 0.0)
    # Taper very high frequencies to avoid grid aliasing
    amp *= np.exp(-((freq / 0.25) ** 2))
    phase = rng.uniform(0.0, 2.0 * math.pi, size=freq.shape)
    spec = amp * (np.cos(phase) + 1j * np.sin(phase))
    field = np.fft.irfft2(spec, s=(h, w)).astype(np.float32)
    fmin, fmax = float(field.min()), float(field.max())
    if fmax > fmin:
        field = (field - fmin) / (fmax - fmin)
    return field


def sample_periodic(tex: np.ndarray, x_idx: np.ndarray, y_idx: np.ndarray) -> np.ndarray:
    """Bilinear wrap-around sampling of a 2D periodic float32 texture."""
    h, w = tex.shape
    xf = np.mod(x_idx.astype(np.float64), w)
    yf = np.mod(y_idx.astype(np.float64), h)
    x0 = np.floor(xf).astype(np.int32) % w
    y0 = np.floor(yf).astype(np.int32) % h
    x1 = (x0 + 1) % w
    y1 = (y0 + 1) % h
    tx = (xf - np.floor(xf)).astype(np.float32)
    ty = (yf - np.floor(yf)).astype(np.float32)
    v00 = tex[y0, x0]
    v10 = tex[y0, x1]
    v01 = tex[y1, x0]
    v11 = tex[y1, x1]
    return (v00 * (1.0 - tx) + v10 * tx) * (1.0 - ty) + (v01 * (1.0 - tx) + v11 * tx) * ty


def make_static_dither(rh: int, rw: int, seed: int = 101, scale: float = 0.0022) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.uniform(-scale, scale, size=(rh, rw, 1)).astype(np.float32)


def add_disc(
    canvas: np.ndarray,
    cx: float,
    cy: float,
    radius: float,
    color: tuple[float, float, float],
    alpha: float,
    softness: float = 0.55,
    ring_boost: float = 0.0,
) -> None:
    """Composite a smooth antialiased bokeh disc onto canvas (in-place)."""
    h, w, _ = canvas.shape
    r_pad = radius * (1.0 + softness * 0.6) + 2.0
    x0 = max(0, int(math.floor(cx - r_pad)))
    x1 = min(w, int(math.ceil(cx + r_pad)))
    y0 = max(0, int(math.floor(cy - r_pad)))
    y1 = min(h, int(math.ceil(cy + r_pad)))
    if x1 <= x0 or y1 <= y0:
        return
    yy = (np.arange(y0, y1, dtype=np.float32) - cy)[:, None]
    xx = (np.arange(x0, x1, dtype=np.float32) - cx)[None, :]
    d = np.sqrt(xx * xx + yy * yy) / max(radius, 1e-3)
    # Smooth radial profile
    inner = 1.0 - softness
    mask = np.clip((1.0 - d) / max(softness, 1e-3), 0.0, 1.0)
    mask = mask * mask * (3.0 - 2.0 * mask)
    if ring_boost > 0.0:
        ring = np.exp(-((d - (inner + softness * 0.35)) / max(softness * 0.35, 0.08)) ** 2)
        mask = mask * (1.0 + ring_boost * ring)
    w_a = (mask * alpha)[:, :, None]
    col = np.array(color, dtype=np.float32)[None, None, :]
    canvas[y0:y1, x0:x1] += w_a * col


# ==================== 10 SEAMLESS MOTION BACKGROUNDS ====================


def build_mbg_01_aurora_silk() -> Path:
    """Vertical 9:16 aurora silk gradient loop."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_01_极光流光丝绸渐变循环_AuroraSilk_9x16_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_static_dither(rh, rw, seed=11)

    # Subtle fixed stars with periodic twinkle
    rng = np.random.default_rng(101)
    n_stars = 90
    st_x = rng.integers(2, rw - 2, size=n_stars)
    st_y = rng.integers(2, int(rh * 0.65), size=n_stars)
    st_ph = rng.uniform(0, 2 * math.pi, size=n_stars).astype(np.float32)
    st_freq = rng.integers(1, 4, size=n_stars).astype(np.float32)
    st_amp = rng.uniform(0.18, 0.55, size=n_stars).astype(np.float32)

    # Precompute base sky gradient
    base = np.zeros((rh, rw, 3), dtype=np.float32)
    base[:, :, 0] = 0.015 + 0.035 * (1.0 - np.abs(y - 0.45) * 1.4).clip(0, 1)
    base[:, :, 1] = 0.035 + 0.060 * (1.0 - y * 0.65)
    base[:, :, 2] = 0.095 + 0.090 * (1.0 - np.abs(y - 0.35) * 1.2).clip(0, 1)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            ph = 2.0 * math.pi * (i / NUM_FRAMES)

            w1 = np.sin(x * 3.8 + ph + 0.85 * np.sin(y * 2.8 - ph))
            w2 = np.cos(x * 5.4 - 2.0 * ph + 0.65 * np.sin(x * 2.4 + y * 3.6 + ph))
            w3 = np.sin(x * 2.5 - ph + 0.9 * np.cos(y * 4.2 + ph))

            # Ribbon 1: luminous emerald-aqua silk
            c1 = 0.32 + 0.14 * w1 + 0.06 * w2
            r1 = np.exp(-((y - c1) / (0.14 + 0.035 * np.sin(x * 3.1 + ph))) ** 2)
            silk1 = 0.72 + 0.28 * np.sin(x * 22.0 + w1 * 3.2 - ph)
            r1 *= silk1

            # Ribbon 2: electric cyan-teal sweep
            c2 = 0.52 + 0.15 * w2 + 0.07 * w3
            r2 = np.exp(-((y - c2) / (0.17 + 0.04 * np.cos(x * 2.7 - ph))) ** 2)
            silk2 = 0.75 + 0.25 * np.cos(x * 18.0 - w2 * 3.5 + 2.0 * ph)
            r2 *= silk2

            # Ribbon 3: royal violet-magenta crown
            c3 = 0.68 + 0.13 * w3 - 0.06 * w1
            r3 = np.exp(-((y - c3) / 0.18) ** 2) * (0.78 + 0.22 * np.sin(x * 15.0 + y * 6.0 + ph))

            # Ribbon 4: delicate upper aurora sheen
            c4 = 0.18 + 0.08 * np.sin(x * 4.2 - ph) + 0.05 * w3
            r4 = np.exp(-((y - c4) / 0.10) ** 2) * (0.65 + 0.35 * np.sin(x * 26.0 + ph))

            frame = base.copy()
            # Emerald-teal
            frame[:, :, 0] += r1 * 0.06 + r2 * 0.10 + r3 * 0.44 + r4 * 0.12
            frame[:, :, 1] += r1 * 0.76 + r2 * 0.58 + r3 * 0.14 + r4 * 0.54
            frame[:, :, 2] += r1 * 0.58 + r2 * 0.86 + r3 * 0.78 + r4 * 0.76

            # Soft silk highlight ridge where ribbons overlap
            ridge = np.power(np.clip(r1 * 0.65 + r2 * 0.55 + r4 * 0.4, 0.0, 1.2), 2.4)
            frame[:, :, 0] += ridge * 0.28
            frame[:, :, 1] += ridge * 0.42
            frame[:, :, 2] += ridge * 0.36

            # Twinkling micro-stars
            tw = (0.5 + 0.5 * np.sin(st_freq * ph + st_ph)) * st_amp
            frame[st_y, st_x, 0] += tw * 0.85
            frame[st_y, st_x, 1] += tw * 0.95
            frame[st_y, st_x, 2] += tw * 1.00

            # Gentle cinematic vignette
            vig = 1.0 - 0.22 * ((x - 0.5) ** 2 + (y - 0.5) ** 2)
            frame *= vig[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}: {ret}")
    return out_path


def build_mbg_02_liquid_gold() -> Path:
    """Vertical 9:16 liquid champagne-gold satin wave loop."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_02_液态鎏金波浪循环背景_LiquidGoldWave_9x16_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_static_dither(rh, rw, seed=22)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            ph = 2.0 * math.pi * (i / NUM_FRAMES)

            # Domain warp for flowing metallic silk folds
            wx = x * 4.8 + 0.45 * np.sin(y * 5.0 - ph) + 0.25 * np.cos(x * 3.0 + y * 2.5 + ph)
            wy = y * 6.2 + 0.45 * np.cos(x * 4.0 + ph)

            h_field = (
                0.42 * np.sin(wx * 1.15 + wy * 0.65 + ph)
                + 0.28 * np.sin(wx * 1.9 - wy * 1.1 - 2.0 * ph)
                + 0.18 * np.cos(wx * 2.8 + wy * 1.65 + ph)
                + 0.12 * np.sin(wy * 3.1 - wx * 0.9 + 2.0 * ph)
            )

            # Surface normals via fast spatial gradient
            dy_h, dx_h = np.gradient(h_field)
            nx = -dx_h * 16.0
            ny = -dy_h * 16.0
            nz = np.ones_like(nx)
            inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
            nx *= inv_len
            ny *= inv_len
            nz *= inv_len

            # Two smoothly orbiting studio softbox lights (periodic)
            l1x = 0.45 * math.cos(ph) + 0.25
            l1y = -0.35 + 0.25 * math.sin(ph)
            l1z = 0.80
            l1_norm = math.sqrt(l1x * l1x + l1y * l1y + l1z * l1z)
            d1 = np.clip((nx * l1x + ny * l1y + nz * l1z) / l1_norm, 0.0, 1.0)

            l2x = -0.55 + 0.20 * math.sin(ph)
            l2y = 0.45 * math.cos(ph)
            l2z = 0.65
            l2_norm = math.sqrt(l2x * l2x + l2y * l2y + l2z * l2z)
            d2 = np.clip((nx * l2x + ny * l2y + nz * l2z) / l2_norm, 0.0, 1.0)

            # Metallic specular bands + rich warm sheen
            spec1 = np.power(d1, 5.5)
            spec2 = np.power(d2, 4.0) * 0.55
            sheen = np.power(np.clip(0.5 + 0.5 * h_field, 0.0, 1.0), 1.4)
            metal = np.clip(0.14 + 0.50 * d1 * d1 + 0.24 * sheen + 0.72 * spec1 + 0.42 * spec2, 0.0, 1.4)

            # Obsidian-bronze -> antique gold -> champagne specular ramp
            frame = np.empty((rh, rw, 3), dtype=np.float32)
            r_ch = 0.05 + 0.92 * np.power(np.clip(metal, 0.0, 1.0), 0.95) + 0.28 * np.power(spec1, 1.8)
            g_ch = 0.03 + 0.72 * np.power(np.clip(metal, 0.0, 1.0), 1.18) + 0.30 * np.power(spec1, 1.6)
            b_ch = 0.015 + 0.26 * np.power(np.clip(metal, 0.0, 1.0), 1.95) + 0.36 * np.power(spec1, 2.2)

            frame[:, :, 0] = r_ch
            frame[:, :, 1] = g_ch
            frame[:, :, 2] = b_ch

            vig = 1.0 - 0.30 * ((x - 0.5) ** 2 + (y - 0.5) ** 2)
            frame *= vig[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}: {ret}")
    return out_path


def build_mbg_03_cyber_grid_tunnel() -> Path:
    """Widescreen 16:9 infinite cyberpunk neon octagonal grid tunnel loop."""
    out_w, out_h = 1920, 1080
    rw, rh = 960, 540
    out_path = OUT_DIR / "mbg_03_赛博朋克霓虹网格隧道_CyberGridTunnel_16x9_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    aspect = out_w / out_h
    dither = make_static_dither(rh, rw, seed=33, scale=0.0018)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            # Subtle camera sway (periodic)
            cx = 0.5 + 0.032 * math.sin(ph)
            cy = 0.5 + 0.022 * math.sin(2.0 * ph)
            dx = (x - cx) * aspect
            dy = y - cy

            # Octagonal chamfered tunnel metric
            adx = np.abs(dx)
            ady = np.abs(dy)
            r = np.maximum(np.maximum(adx, ady), 0.74 * (adx + ady)) + 1e-4

            # Gentle periodic twist down the tunnel
            ang = np.arctan2(dy, dx) + 0.18 * np.sin(ph) * (1.0 - np.clip(r * 1.4, 0.0, 1.0))

            # Depth advances by exact integer 8 rings per 6s -> seamless loop
            z = 1.15 / r - 8.0 * u

            # Distance to nearest ring (transverse neon frame)
            dz = np.abs(np.mod(z + 0.5, 1.0) - 0.5)
            # Scale thickness smoothly with r so near rings stay sharp & far rings don't alias
            ring_w = np.clip(0.022 + 0.030 * (0.20 / np.maximum(r, 0.06)), 0.022, 0.14)
            ring_core = np.exp(-((dz / ring_w) ** 2))
            ring_glow = np.exp(-dz / (ring_w * 4.5))

            # Longitudinal neon rails (16 evenly spaced around perimeter)
            rail_coord = (ang / (2.0 * math.pi) + 0.5) * 16.0
            da = np.abs(np.mod(rail_coord + 0.5, 1.0) - 0.5)
            rail_w = np.clip(0.032 + 0.025 * (0.12 / np.maximum(r, 0.05)), 0.030, 0.16)
            rail_core = np.exp(-((da / rail_w) ** 2))
            rail_glow = np.exp(-da / (rail_w * 3.8))

            # Smooth perspective fog attenuation toward center
            fog = 1.0 - np.exp(-((r / 0.11) ** 1.6))
            edge_depth = np.clip(0.35 + 0.85 * r, 0.0, 1.25)

            # Traveling energy pulse wave along tunnel (exact integer period)
            pulse = 0.5 + 0.5 * np.sin(z * math.pi * 0.5 - ph)
            cyan_mix = 0.5 + 0.5 * np.cos(z * math.pi * 0.5 + ang * 2.0)

            # Combine grid intensity
            core = np.maximum(ring_core, rail_core * 0.88) * fog * edge_depth
            glow = (ring_glow * 0.52 + rail_glow * 0.34) * fog * (0.65 + 0.45 * pulse)

            # Center portal core bloom
            portal = np.exp(-((r / 0.14) ** 1.4)) * (0.65 + 0.25 * math.sin(2.0 * ph))
            halo = np.exp(-((r / 0.42) ** 1.3)) * 0.22

            frame = np.zeros((rh, rw, 3), dtype=np.float32)
            # Deep cyber navy-violet void
            frame[:, :, 0] = 0.02 + 0.03 * (1.0 - r).clip(0, 1)
            frame[:, :, 1] = 0.015 + 0.025 * (1.0 - r).clip(0, 1)
            frame[:, :, 2] = 0.065 + 0.08 * (1.0 - r).clip(0, 1)

            # Neon cyan (0.05, 0.92, 1.0) & hot magenta (0.98, 0.12, 0.78)
            nr = (1.0 - cyan_mix) * 0.98 + cyan_mix * 0.06
            ng = (1.0 - cyan_mix) * 0.14 + cyan_mix * 0.90
            nb = (1.0 - cyan_mix) * 0.82 + cyan_mix * 1.00

            frame[:, :, 0] += glow * nr * 0.75 + core * (0.55 + 0.45 * nr) + portal * 0.35 + halo * 0.30
            frame[:, :, 1] += glow * ng * 0.75 + core * (0.55 + 0.45 * ng) + portal * 0.82 + halo * 0.16
            frame[:, :, 2] += glow * nb * 0.85 + core * (0.70 + 0.30 * nb) + portal * 1.00 + halo * 0.52

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}: {ret}")
    return out_path


def build_mbg_04_dreamy_bokeh_pastel() -> Path:
    """Vertical 9:16 dreamy pastel macaron bokeh loop."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_04_梦幻柔焦马卡龙散景循环_DreamyBokehPastel_9x16_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_static_dither(rh, rw, seed=44)

    rng = np.random.default_rng(404)
    palette = [
        (1.00, 0.92, 0.86),  # warm cream
        (1.00, 0.76, 0.84),  # cherry sakura pink
        (0.84, 0.78, 1.00),  # soft lilac
        (0.74, 0.92, 1.00),  # dreamy sky cyan
        (1.00, 0.84, 0.70),  # apricot peach
        (0.98, 0.98, 1.00),  # pearl white
    ]

    # 54 layered bokeh discs in smooth periodic orbits
    bokehs = []
    for idx in range(54):
        tier = 0 if idx < 14 else (1 if idx < 36 else 2)
        cx0 = float(rng.uniform(-0.05, 1.05)) * rw
        cy0 = float(rng.uniform(-0.05, 1.05)) * rh
        if tier == 0:
            rad = float(rng.uniform(75, 145))
            alpha = float(rng.uniform(0.11, 0.20))
            soft = 0.82
            ring = 0.0
            rx = float(rng.uniform(18, 46))
            ry = float(rng.uniform(22, 54))
        elif tier == 1:
            rad = float(rng.uniform(32, 68))
            alpha = float(rng.uniform(0.14, 0.28))
            soft = 0.35
            ring = 0.45
            rx = float(rng.uniform(22, 60))
            ry = float(rng.uniform(28, 72))
        else:
            rad = float(rng.uniform(10, 26))
            alpha = float(rng.uniform(0.22, 0.42))
            soft = 0.28
            ring = 0.25
            rx = float(rng.uniform(26, 75))
            ry = float(rng.uniform(30, 85))
        fx = int(rng.choice([1, 1, 2]))
        fy = int(rng.choice([1, 2]))
        p1 = float(rng.uniform(0, 2 * math.pi))
        p2 = float(rng.uniform(0, 2 * math.pi))
        p_b = float(rng.uniform(0, 2 * math.pi))
        col = palette[idx % len(palette)]
        bokehs.append((cx0, cy0, rad, alpha, soft, ring, rx, ry, fx, fy, p1, p2, p_b, col))

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            ph = 2.0 * math.pi * (i / NUM_FRAMES)

            # Softly breathing pastel sky wash
            wave = 0.5 + 0.5 * np.sin(x * 2.4 + y * 2.1 + ph)
            wave2 = 0.5 + 0.5 * np.cos(x * 1.9 - y * 2.8 - ph)

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            # Base blend between blush lavender, soft sky, and warm apricot cream
            frame[:, :, 0] = 0.62 + 0.22 * (1.0 - y) + 0.10 * wave - 0.06 * wave2
            frame[:, :, 1] = 0.56 + 0.18 * wave2 + 0.12 * (1.0 - np.abs(y - 0.45)) + 0.05 * wave
            frame[:, :, 2] = 0.72 + 0.16 * y + 0.08 * wave2 - 0.05 * wave

            # Add periodic bokeh layers
            for cx0, cy0, rad, alpha, soft, ring, rx, ry, fx, fy, p1, p2, p_b, col in bokehs:
                cx = cx0 + rx * math.cos(fx * ph + p1)
                cy = cy0 + ry * math.sin(fy * ph + p2)
                breathe = 0.72 + 0.28 * math.sin(ph + p_b)
                add_disc(frame, cx, cy, rad, col, alpha * breathe, softness=soft, ring_boost=ring)

            # Gentle soft-shoulder highlight rolloff so pastels stay luminous, never clipped
            frame = frame / (0.85 + 0.35 * frame)
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}: {ret}")
    return out_path


def build_mbg_05_ink_cloud_drift() -> Path:
    """Widescreen 16:9 Song-dynasty ink wash & malachite cloud drift loop."""
    out_w, out_h = 1920, 1080
    rw, rh = 960, 540
    out_path = OUT_DIR / "mbg_05_东方水墨青岚流云循环_InkCloudDrift_16x9_6s.mp4"

    # Generate seamless periodic textures via FFT
    n_base = make_periodic_noise(rh, rw, beta=2.7, seed=501)
    n_detail = make_periodic_noise(rh, rw, beta=2.3, seed=502)
    n_warp = make_periodic_noise(rh, rw, beta=2.9, seed=503)
    paper = make_periodic_noise(rh, rw, beta=1.3, seed=504)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    yn = yy / rh
    xn = xx / rw
    dither = make_static_dither(rh, rw, seed=55, scale=0.0018)

    # Warm cream Xuan rice paper base
    paper_rgb = np.empty((rh, rw, 3), dtype=np.float32)
    p_tex = 0.945 + 0.045 * (paper - 0.5)
    paper_rgb[:, :, 0] = p_tex * 0.96
    paper_rgb[:, :, 1] = p_tex * 0.94
    paper_rgb[:, :, 2] = p_tex * 0.89

    # Subtle gold-leaf specks drifting seamlessly
    rng = np.random.default_rng(505)
    n_gold = 65
    gx0 = rng.uniform(0, rw, size=n_gold).astype(np.float32)
    gy0 = rng.uniform(0, rh, size=n_gold).astype(np.float32)
    gph = rng.uniform(0, 2 * math.pi, size=n_gold).astype(np.float32)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            # Seamless periodic scrolling (exact 1 tile wrap per 6s!)
            wx = sample_periodic(n_warp, xx + u * rw, yy + 18.0 * np.sin(ph))
            wy = sample_periodic(n_warp, xx - u * rw, yy + 0.5 * rh)

            # Domain-warped drifting ink & mineral cloud layers
            c1 = sample_periodic(n_base, xx - u * rw + (wx - 0.5) * 95.0, yy + (wy - 0.5) * 55.0)
            c2 = sample_periodic(n_detail, xx + u * rw + (wy - 0.5) * 70.0, yy - u * rh * 0.0 + (wx - 0.5) * 45.0)

            # Soft painterly band concentration (richer in lower/mid-lower ink mist, open breathing top)
            band = np.exp(-((yn - (0.58 + 0.06 * np.sin(xn * 2.0 * math.pi + ph))) / 0.36) ** 2)
            ink_density = np.clip((c1 * 0.65 + c2 * 0.35 - 0.28) * 1.95 * (0.45 + 0.75 * band), 0.0, 1.0)
            ink_soft = ink_density * ink_density * (3.0 - 2.0 * ink_density)

            # Mineral blue-green malachite accents inside mid-ink folds
            jade_mask = np.clip((c2 - 0.42) * 2.4, 0.0, 1.0) * ink_soft * (1.0 - ink_soft * 0.55)
            deep_ink = np.power(ink_soft, 2.2)

            # Compose on Xuan paper
            # Charcoal-slate sumi ink (0.14, 0.18, 0.20) + azurite-malachite (0.12, 0.42, 0.40)
            frame = paper_rgb.copy()
            # Mist slate layer
            mist_col = np.array([0.34, 0.42, 0.45], dtype=np.float32)
            deep_col = np.array([0.09, 0.12, 0.14], dtype=np.float32)
            jade_col = np.array([0.14, 0.46, 0.41], dtype=np.float32)

            frame = frame * (1.0 - ink_soft[:, :, None] * 0.78) + mist_col * (ink_soft[:, :, None] * 0.78)
            frame = frame * (1.0 - jade_mask[:, :, None] * 0.58) + jade_col * (jade_mask[:, :, None] * 0.58)
            frame = frame * (1.0 - deep_ink[:, :, None] * 0.72) + deep_col * (deep_ink[:, :, None] * 0.72)

            # Subtle gold-leaf shimmer specks
            gx = np.mod(gx0 + u * rw * 0.0 + 18.0 * np.cos(ph + gph), rw).astype(np.int32)
            gy = np.mod(gy0 + 10.0 * np.sin(ph + gph), rh).astype(np.int32)
            sh = (0.35 + 0.65 * np.maximum(0.0, np.sin(2.0 * ph + gph))) * 0.35
            frame[gy, gx, 0] = np.clip(frame[gy, gx, 0] + sh * 0.95, 0.0, 1.0)
            frame[gy, gx, 1] = np.clip(frame[gy, gx, 1] + sh * 0.78, 0.0, 1.0)
            frame[gy, gx, 2] = np.clip(frame[gy, gx, 2] + sh * 0.28, 0.0, 1.0)

            # Delicate warm edge patina
            vig = 1.0 - 0.12 * ((xn - 0.5) ** 2 + (yn - 0.5) ** 2)
            frame *= vig[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}: {ret}")
    return out_path


def build_mbg_06_deep_space_star_warp() -> Path:
    """Widescreen 16:9 deep space nebula & smooth starfield warp loop."""
    out_w, out_h = 1920, 1080
    rw, rh = 960, 540
    out_path = OUT_DIR / "mbg_06_深空星云穿梭光速星海_DeepSpaceStarWarp_16x9_6s.mp4"

    neb1 = make_periodic_noise(rh, rw, beta=2.8, seed=601)
    neb2 = make_periodic_noise(rh, rw, beta=2.5, seed=602)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    yn = yy / rh
    xn = xx / rw
    dither = make_static_dither(rh, rw, seed=66, scale=0.0018)

    # 750 3D warp stars (integer cycles per 6s -> seamless!)
    rng = np.random.default_rng(606)
    n_stars = 750
    angles = rng.uniform(0.0, 2.0 * math.pi, size=n_stars).astype(np.float32)
    radii = np.power(rng.uniform(0.04, 1.0, size=n_stars), 0.72).astype(np.float32) * 0.85
    sx = np.cos(angles) * radii * (out_w / out_h)
    sy = np.sin(angles) * radii
    z0 = rng.uniform(0.0, 1.0, size=n_stars).astype(np.float32)
    speeds = rng.choice([1.0, 1.0, 2.0], size=n_stars).astype(np.float32)
    tints = rng.uniform(0.0, 1.0, size=n_stars).astype(np.float32)
    brights = rng.uniform(0.55, 1.0, size=n_stars).astype(np.float32)

    # Star RGB palette (ice blue, pure white, soft gold, pale violet)
    star_rgb = np.empty((n_stars, 3), dtype=np.float32)
    for k in range(n_stars):
        t = tints[k]
        if t < 0.45:
            star_rgb[k] = (0.72, 0.88, 1.00)
        elif t < 0.75:
            star_rgb[k] = (0.98, 0.98, 1.00)
        elif t < 0.90:
            star_rgb[k] = (1.00, 0.88, 0.68)
        else:
            star_rgb[k] = (0.85, 0.72, 1.00)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            # Slowly breathing deep-space nebula backdrop
            n1 = sample_periodic(neb1, xx + 36.0 * math.cos(ph), yy + 22.0 * math.sin(ph))
            n2 = sample_periodic(neb2, xx - 28.0 * math.sin(ph), yy + 28.0 * math.cos(ph))
            rad_c = np.sqrt(((xn - 0.5) * 1.4) ** 2 + (yn - 0.5) ** 2)

            frame = np.zeros((rh, rw, 3), dtype=np.float32)
            # Deep obsidian indigo void
            frame[:, :, 0] = 0.012
            frame[:, :, 1] = 0.016
            frame[:, :, 2] = 0.042

            # Nebula gas clouds (teal + royal violet + subtle rose-gold dust)
            g1 = np.power(np.clip(n1 * 1.15 - 0.25, 0.0, 1.0), 2.0) * (0.85 + 0.15 * math.sin(ph))
            g2 = np.power(np.clip(n2 * 1.2 - 0.30, 0.0, 1.0), 2.2) * (0.85 + 0.15 * math.cos(ph))
            core_glow = np.exp(-((rad_c / 0.48) ** 2)) * 0.18

            frame[:, :, 0] += g1 * 0.18 + g2 * 0.32 + core_glow * 0.24
            frame[:, :, 1] += g1 * 0.28 + g2 * 0.12 + core_glow * 0.38
            frame[:, :, 2] += g1 * 0.52 + g2 * 0.56 + core_glow * 0.85

            # Vectorized star streak rendering
            z = np.mod(z0 - speeds * u, 1.0)
            z_eff = 0.05 + z * 0.95
            z_prev = z_eff + speeds * 0.022

            # Smooth fade in at far end (z->1) and near edge
            fade = np.clip((1.0 - z) * 4.5, 0.0, 1.0) * np.clip(z * 14.0, 0.0, 1.0) * brights

            x1 = (0.5 + sx / (z_eff * 2.1)) * rw
            y1 = (0.5 + sy / (z_eff * 2.1)) * rh
            x0 = (0.5 + sx / (z_prev * 2.1)) * rw
            y0 = (0.5 + sy / (z_prev * 2.1)) * rh

            # Sample 6 points along each star motion trail
            for step_t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
                px = (x0 * (1.0 - step_t) + x1 * step_t).astype(np.int32)
                py = (y0 * (1.0 - step_t) + y1 * step_t).astype(np.int32)
                valid = (px >= 1) & (px < rw - 1) & (py >= 1) & (py < rh - 1)
                if not np.any(valid):
                    continue
                vx = px[valid]
                vy = py[valid]
                w_st = fade[valid] * (0.28 + 0.72 * step_t)
                col = star_rgb[valid] * w_st[:, None]
                np.add.at(frame, (vy, vx), col)
                if step_t >= 0.8:
                    # Soft 4-neighbor bloom on star head
                    glow_col = col * 0.35
                    np.add.at(frame, (vy - 1, vx), glow_col)
                    np.add.at(frame, (vy + 1, vx), glow_col)
                    np.add.at(frame, (vy, vx - 1), glow_col)
                    np.add.at(frame, (vy, vx + 1), glow_col)

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}: {ret}")
    return out_path


def build_mbg_07_synthwave_sunset_grid() -> Path:
    """Widescreen 16:9 retro-futuristic synthwave sunset & scrolling neon grid loop."""
    out_w, out_h = 1920, 1080
    rw, rh = 960, 540
    out_path = OUT_DIR / "mbg_07_蒸汽波落日霓虹地平线_SynthwaveSunsetGrid_16x9_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    aspect = out_w / out_h
    y_h = 0.54  # horizon line
    dither = make_static_dither(rh, rw, seed=77, scale=0.0018)

    # Precompute static sky gradient
    sky_t = np.clip(y / y_h, 0.0, 1.0)
    sky = np.zeros((rh, rw, 3), dtype=np.float32)
    sky[:, :, 0] = 0.04 + 0.56 * np.power(sky_t, 2.2) + 0.35 * np.power(sky_t, 5.5)
    sky[:, :, 1] = 0.02 + 0.10 * np.power(sky_t, 2.8) + 0.28 * np.power(sky_t, 6.5)
    sky[:, :, 2] = 0.14 + 0.34 * np.sin(sky_t * math.pi * 0.85)

    # Sun disc geometry
    sun_cx, sun_cy, sun_r = 0.5, 0.39, 0.215
    sun_dx = (x - sun_cx) * aspect
    sun_dy = y - sun_cy
    sun_dist = np.sqrt(sun_dx * sun_dx + sun_dy * sun_dy)
    sun_disc = np.clip((sun_r - sun_dist) / 0.005, 0.0, 1.0)
    sun_halo = np.exp(-((sun_dist / 0.36) ** 1.7)) * 0.42

    # Sun vertical gradient (gold top -> coral -> hot magenta bottom)
    sun_v = np.clip((y - (sun_cy - sun_r)) / (2.0 * sun_r), 0.0, 1.0)
    sun_col = np.empty((rh, rw, 3), dtype=np.float32)
    sun_col[:, :, 0] = 1.00
    sun_col[:, :, 1] = np.clip(0.94 - 0.84 * np.power(sun_v, 1.15), 0.06, 0.98)
    sun_col[:, :, 2] = np.clip(0.28 + 0.44 * np.power(sun_v, 2.1), 0.15, 0.80)

    # Distant silhouette mountains along horizon
    x1d = x[0]
    mtn_h = (
        0.045 * np.abs(np.sin(x1d * 9.5 + 0.4))
        + 0.032 * np.abs(np.cos(x1d * 17.0 - 1.1))
        + 0.018 * np.abs(np.sin(x1d * 31.0 + 2.0))
    )
    # Dip mountains slightly in center to frame the sunset sun
    center_dip = 1.0 - 0.62 * np.exp(-(((x1d - 0.5) / 0.24) ** 2))
    mtn_y = y_h - mtn_h * center_dip
    mtn_mask = (y <= y_h) & (y >= mtn_y[None, :])
    mtn_rim = np.exp(-((np.abs(y - mtn_y[None, :]) / 0.0045) ** 2)) * (y <= y_h)

    # Perspective ground coordinates (below horizon)
    ground_mask = y > y_h
    gy_dist = np.maximum(y - y_h, 0.003)
    depth = 0.28 / (gy_dist + 0.012)
    gx_world = (x - 0.5) * aspect * depth * 1.45

    # Upper sky stars
    rng = np.random.default_rng(707)
    n_st = 110
    st_x = rng.integers(2, rw - 2, size=n_st)
    st_y = rng.integers(2, int(rh * 0.42), size=n_st)
    st_ph = rng.uniform(0, 2 * math.pi, size=n_st).astype(np.float32)
    st_f = rng.integers(1, 4, size=n_st).astype(np.float32)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            frame = sky.copy()

            # Twinkling upper stars
            tw = 0.30 + 0.55 * (0.5 + 0.5 * np.sin(st_f * ph + st_ph))
            frame[st_y, st_x, 0] += tw * 0.85
            frame[st_y, st_x, 1] += tw * 0.82
            frame[st_y, st_x, 2] += tw * 1.00

            # Sun atmospheric glow
            halo_pulse = 0.90 + 0.10 * math.sin(ph)
            frame[:, :, 0] += sun_halo * 0.95 * halo_pulse
            frame[:, :, 1] += sun_halo * 0.30 * halo_pulse
            frame[:, :, 2] += sun_halo * 0.55 * halo_pulse

            # Animated retro horizontal slices on lower half of sun (seamless exact integer scroll)
            slice_zone = np.clip((y - 0.37) / 0.24, 0.0, 1.0)
            stripe_phase = (y - 0.37) * 34.0 + 4.0 * u  # 4 full stripes per 6s
            stripe_val = np.mod(stripe_phase, 1.0)
            cut_width = 0.08 + 0.42 * np.power(slice_zone, 1.35)
            sun_cut = np.where(y > 0.375, np.clip((stripe_val - cut_width) / 0.07, 0.0, 1.0), 1.0)
            s_mask = (sun_disc * sun_cut)[:, :, None]
            frame = frame * (1.0 - s_mask) + sun_col * s_mask

            # Distant mountain silhouette & neon rim
            frame[mtn_mask] = (0.04, 0.015, 0.09)
            frame[:, :, 0] += mtn_rim * 0.92
            frame[:, :, 1] += mtn_rim * 0.20
            frame[:, :, 2] += mtn_rim * 0.78

            # Ground plane + seamlessly scrolling perspective neon grid (exact 10 cells per 6s)
            gz = depth - 10.0 * u
            dx_g = np.abs(np.mod(gx_world + 0.5, 1.0) - 0.5)
            dz_g = np.abs(np.mod(gz + 0.5, 1.0) - 0.5)

            # Anti-aliased line thickness widening slightly toward horizon to prevent flicker
            lw_x = np.clip(0.020 + 0.014 * depth, 0.020, 0.18)
            lw_z = np.clip(0.024 + 0.016 * depth, 0.024, 0.22)
            lx = np.exp(-((dx_g / lw_x) ** 2)) + 0.35 * np.exp(-dx_g / (lw_x * 4.0))
            lz = np.exp(-((dz_g / lw_z) ** 2)) + 0.35 * np.exp(-dz_g / (lw_z * 4.0))

            # Distance fade near horizon to prevent moire
            grid_fade = np.clip((y - y_h) / 0.045, 0.0, 1.0)
            grid_val = np.clip(np.maximum(lx, lz), 0.0, 1.3) * grid_fade

            # Ground reflection of sunset sun
            refl = np.exp(-(((x - 0.5) / 0.26) ** 2)) * np.exp(-((y - y_h) / 0.28)) * 0.45

            # Compose ground
            g_r = 0.04 + refl * 0.95 + grid_val * (0.28 + 0.65 * (1.0 - grid_fade * 0.5))
            g_g = 0.015 + refl * 0.22 + grid_val * (0.85 * grid_fade + 0.22 * (1.0 - grid_fade))
            g_b = 0.11 + refl * 0.52 + grid_val * 1.00

            gm = ground_mask
            frame[:, :, 0] = np.where(gm, g_r, frame[:, :, 0])
            frame[:, :, 1] = np.where(gm, g_g, frame[:, :, 1])
            frame[:, :, 2] = np.where(gm, g_b, frame[:, :, 2])

            # Bright horizon laser line glow
            h_glow = np.exp(-((np.abs(y - y_h) / 0.008) ** 1.5))
            frame[:, :, 0] += h_glow * 0.95
            frame[:, :, 1] += h_glow * 0.38
            frame[:, :, 2] += h_glow * 0.82

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}: {ret}")
    return out_path


def build_mbg_08_emerald_forest_dapple() -> Path:
    """Vertical 9:16 emerald forest dappled sunlight & swaying canopy loop."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_08_翡翠林荫光斑微风摇曳_EmeraldForestDapple_9x16_6s.mp4"

    canopy1 = make_periodic_noise(rh, rw, beta=2.4, seed=801)
    canopy2 = make_periodic_noise(rh, rw, beta=2.1, seed=802)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    yn = yy / rh
    xn = xx / rw
    dither = make_static_dither(rh, rw, seed=88)

    # Floating sunlit pollen motes & soft forest bokeh spots
    rng = np.random.default_rng(808)
    motes = []
    for idx in range(44):
        big = idx < 18
        cx0 = float(rng.uniform(0.0, 1.0)) * rw
        cy0 = float(rng.uniform(0.0, 1.0)) * rh
        rad = float(rng.uniform(28, 76)) if big else float(rng.uniform(5, 15))
        alpha = float(rng.uniform(0.10, 0.22)) if big else float(rng.uniform(0.24, 0.45))
        rx = float(rng.uniform(14, 42))
        ry = float(rng.uniform(18, 52))
        p1 = float(rng.uniform(0, 2 * math.pi))
        p2 = float(rng.uniform(0, 2 * math.pi))
        col = (0.94, 0.98, 0.70) if idx % 3 != 0 else (0.52, 0.96, 0.62)
        motes.append((cx0, cy0, rad, alpha, rx, ry, p1, p2, col, 0.70 if big else 0.42))

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            # Swaying canopy light filters (periodic breeze oscillation)
            sway_x = 34.0 * math.sin(ph) + 12.0 * math.sin(2.0 * ph)
            sway_y = 20.0 * math.cos(ph)
            c1 = sample_periodic(canopy1, xx + sway_x, yy + sway_y)
            c2 = sample_periodic(canopy2, xx - sway_x * 0.75 + 14.0 * math.cos(ph), yy + sway_y * 1.2)

            # Deep lush emerald-pine woodland canvas
            frame = np.empty((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = 0.025 + 0.065 * (1.0 - yn) + 0.04 * c1
            frame[:, :, 1] = 0.130 + 0.200 * (1.0 - yn * 0.75) + 0.12 * c1
            frame[:, :, 2] = 0.075 + 0.095 * (1.0 - yn * 0.65) + 0.05 * c2

            # Sunlit leaf-gap dappled highlights
            dapple = np.power(np.clip(c1 * 0.58 + c2 * 0.52 - 0.48, 0.0, 1.0) * 2.2, 1.9)
            frame[:, :, 0] += dapple * 0.44
            frame[:, :, 1] += dapple * 0.62
            frame[:, :, 2] += dapple * 0.24

            # Diagonal golden Tyndall sunbeams gently breathing
            diag = xn * 1.25 - yn * 0.55
            rays = (
                0.55 * np.power(0.5 + 0.5 * np.sin(diag * 11.0 + 0.45 * math.sin(ph)), 3.2)
                + 0.45 * np.power(0.5 + 0.5 * np.cos(diag * 17.0 - 0.35 * math.cos(ph)), 4.0)
            )
            ray_mask = np.clip(1.15 - yn * 0.95, 0.0, 1.0) * np.clip(1.15 - xn * 0.65, 0.0, 1.0)
            rays *= ray_mask * (0.78 + 0.22 * math.sin(ph))

            frame[:, :, 0] += rays * 0.36
            frame[:, :, 1] += rays * 0.44
            frame[:, :, 2] += rays * 0.20

            # Soft dappled bokeh & floating golden motes
            for cx0, cy0, rad, alpha, rx, ry, p1, p2, col, soft in motes:
                cx = cx0 + rx * math.cos(ph + p1)
                cy = cy0 + ry * math.sin(ph + p2)
                br = 0.68 + 0.32 * math.sin(ph + p1)
                add_disc(frame, cx, cy, rad, col, alpha * br, softness=soft)

            # Deep woodland edge vignette
            vig = 1.0 - 0.28 * ((xn - 0.5) ** 2 + (yn - 0.45) ** 2)
            frame *= vig[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}: {ret}")
    return out_path


def build_mbg_09_frosted_glass_blobs() -> Path:
    """Vertical 9:16 modern frosted-glass fluted mesh-gradient blobs loop."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_09_高级磨砂玻璃流光流体_FrostedGlassBlobs_9x16_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]

    # Static frosted silica micro-grain + subtle vertical fluted architectural glass ribs
    rng = np.random.default_rng(909)
    frost_grain = rng.normal(0.0, 0.011, size=(rh, rw, 1)).astype(np.float32)
    rib_x = np.sin(x * 2.0 * math.pi * 24.0)  # 24 vertical architectural glass flutes
    x_refract = x + 0.010 * rib_x  # optical refraction displacement!
    flute_spec = 0.032 * np.power(np.clip(0.5 + 0.5 * np.cos(x * 2.0 * math.pi * 24.0), 0.0, 1.0), 5.0)

    # 7 luminous fluid mesh blobs in closed harmonic Lissajous orbits
    # (cx0, cy0, rx, ry, fx, fy, px, py, sx, sy, color)
    blobs = [
        (0.32, 0.26, 0.24, 0.14, 1, 1, 0.0, 0.8, 0.36, 0.28, (0.18, 0.48, 0.98)),   # cobalt blue
        (0.72, 0.34, 0.22, 0.18, 1, 2, 1.4, 0.2, 0.34, 0.30, (0.68, 0.24, 0.96)),   # electric violet
        (0.28, 0.66, 0.25, 0.16, 1, 1, 2.7, 1.9, 0.38, 0.28, (0.06, 0.82, 0.86)),   # cyan mint
        (0.70, 0.72, 0.22, 0.15, 2, 1, 0.9, 3.1, 0.35, 0.26, (0.98, 0.36, 0.64)),   # vibrant rose
        (0.50, 0.48, 0.26, 0.20, 1, 1, 4.1, 2.2, 0.32, 0.26, (0.98, 0.64, 0.34)),   # warm coral-amber
        (0.48, 0.15, 0.28, 0.10, 1, 2, 5.2, 0.5, 0.40, 0.24, (0.34, 0.78, 1.00)),   # glacier blue
        (0.52, 0.86, 0.26, 0.10, 1, 1, 1.9, 4.5, 0.40, 0.24, (0.48, 0.30, 0.92)),   # deep iris
    ]

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            ph = 2.0 * math.pi * (i / NUM_FRAMES)

            # Deep obsidian-slate glass substrate
            acc = np.zeros((rh, rw, 3), dtype=np.float32)
            acc[:, :, 0] = 0.06
            acc[:, :, 1] = 0.08
            acc[:, :, 2] = 0.15
            w_sum = np.full((rh, rw), 0.35, dtype=np.float32)

            for cx0, cy0, rx, ry, fx, fy, px, py, sx, sy, col in blobs:
                cx = cx0 + rx * math.cos(fx * ph + px)
                cy = cy0 + ry * math.sin(fy * ph + py)
                dx = (x_refract - cx) / sx
                dy = (y - cy) / sy
                g = np.exp(-(dx * dx + dy * dy))
                acc[:, :, 0] += g * col[0]
                acc[:, :, 1] += g * col[1]
                acc[:, :, 2] += g * col[2]
                w_sum += g * 0.62

            frame = acc / w_sum[:, :, None]
            # Add frosted fluted glass highlight sheen + subtle moving diagonal glass glint
            glint = 0.065 * np.exp(-(((x_refract * 0.9 + y * 0.45 - (0.65 + 0.32 * math.sin(ph))) / 0.16) ** 2))
            frame = frame + flute_spec[:, :, None] + glint[:, :, None] + frost_grain

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h))
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}: {ret}")
    return out_path


def build_mbg_10_black_gold_curtain() -> Path:
    """Vertical 9:16 black-gold luxury velvet stage curtain & golden dust loop."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_10_黑金奢华幕布流光舞台_BlackGoldLuxuryCurtain_9x16_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_static_dither(rh, rw, seed=1010)

    # 85 rising golden champagne dust sparks (wrap seamlessly vertically by exact 1.0!)
    rng = np.random.default_rng(1010)
    n_sp = 85
    sp_x0 = rng.uniform(0.03, 0.97, size=n_sp).astype(np.float32) * rw
    sp_y0 = rng.uniform(0.0, 1.0, size=n_sp).astype(np.float32)
    sp_vy = rng.choice([1.0, 1.0, 2.0], size=n_sp).astype(np.float32)
    sp_rad = rng.uniform(2.2, 6.2, size=n_sp).astype(np.float32)
    sp_sway = rng.uniform(8.0, 24.0, size=n_sp).astype(np.float32)
    sp_ph = rng.uniform(0.0, 2.0 * math.pi, size=n_sp).astype(np.float32)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            # Graceful undulating heavy velvet curtain drapery folds
            sway = 0.55 * np.sin(y * 3.1 - ph) + 0.28 * np.cos(y * 5.2 + ph + x * 2.4)
            pleat_primary = np.sin(x * 23.0 + sway * 1.45 + 0.40 * np.sin(ph))
            pleat_secondary = 0.35 * np.sin(x * 46.0 - sway * 1.1 - 2.0 * ph)
            fabric_h = pleat_primary + pleat_secondary

            # Curtain surface slope -> velvet grazing sheen (fresnel-like highlights along crests)
            dy_f, dx_f = np.gradient(fabric_h)
            slope_x = dx_f * 14.0
            normal_z = 1.0 / np.sqrt(1.0 + slope_x * slope_x)
            grazing = np.power(1.0 - normal_z, 1.25)  # luminous satin edge along folds
            crest = np.clip(0.5 + 0.5 * pleat_primary, 0.0, 1.0)

            # Two gently sweeping golden gala stage spotlights from top corners
            lx1 = 0.25 + 0.16 * math.sin(ph)
            lx2 = 0.76 - 0.15 * math.cos(ph)
            spot1 = np.exp(-(((x - lx1) / (0.34 + 0.30 * y)) ** 2)) * np.exp(-((y - 0.22) ** 2) / 0.58)
            spot2 = np.exp(-(((x - lx2) / (0.36 + 0.28 * y)) ** 2)) * np.exp(-((y - 0.35) ** 2) / 0.62)
            # Sweeping diagonal golden beam shimmer
            sweep = np.exp(-(((x - (0.5 + 0.32 * math.sin(ph)) + (y - 0.5) * 0.25) / 0.22) ** 2)) * 0.45

            illum = np.clip(0.18 + 0.78 * spot1 + 0.65 * spot2 + sweep, 0.0, 1.6)
            velvet = illum * (0.20 + 0.52 * np.power(crest, 1.8) + 0.75 * grazing)
            gold_rim = np.power(np.clip(crest * grazing * illum * 1.65, 0.0, 1.2), 1.7)

            # Deep obsidian-black velvet -> warm antique bronze -> champagne gold highlights
            frame = np.empty((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = 0.018 + 0.76 * np.power(np.clip(velvet, 0.0, 1.0), 1.25) + 0.55 * gold_rim
            frame[:, :, 1] = 0.014 + 0.56 * np.power(np.clip(velvet, 0.0, 1.0), 1.48) + 0.44 * gold_rim
            frame[:, :, 2] = 0.012 + 0.18 * np.power(np.clip(velvet, 0.0, 1.0), 2.10) + 0.16 * gold_rim

            # Warm stage header glow at very top
            top_glow = np.exp(-((y / 0.18) ** 1.6)) * (0.14 + 0.04 * math.sin(2.0 * ph))
            frame[:, :, 0] += top_glow * 0.95
            frame[:, :, 1] += top_glow * 0.72
            frame[:, :, 2] += top_glow * 0.28

            # Rising champagne gold dust particles (seamless vertical wrap)
            for k in range(n_sp):
                py = ((sp_y0[k] - sp_vy[k] * u) % 1.0) * rh
                px = sp_x0[k] + sp_sway[k] * math.sin(ph + sp_ph[k])
                tw = 0.45 + 0.55 * math.sin(2.0 * ph + sp_ph[k])
                # Fade gracefully near top/bottom edges so wrap is invisible
                ef = min(py / 45.0, (rh - py) / 45.0, 1.0)
                if ef > 0.02:
                    add_disc(frame, float(px), float(py), float(sp_rad[k]), (1.0, 0.86, 0.46), 0.52 * tw * ef, softness=0.65)

            vig = 1.0 - 0.24 * ((x - 0.5) ** 2 + (y - 0.48) ** 2)
            frame *= vig[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}: {ret}")
    return out_path


BUILDERS: list[tuple[str, Callable[[], Path], tuple[int, int]]] = [
    ("mbg_01", build_mbg_01_aurora_silk, (1080, 1920)),
    ("mbg_02", build_mbg_02_liquid_gold, (1080, 1920)),
    ("mbg_03", build_mbg_03_cyber_grid_tunnel, (1920, 1080)),
    ("mbg_04", build_mbg_04_dreamy_bokeh_pastel, (1080, 1920)),
    ("mbg_05", build_mbg_05_ink_cloud_drift, (1920, 1080)),
    ("mbg_06", build_mbg_06_deep_space_star_warp, (1920, 1080)),
    ("mbg_07", build_mbg_07_synthwave_sunset_grid, (1920, 1080)),
    ("mbg_08", build_mbg_08_emerald_forest_dapple, (1080, 1920)),
    ("mbg_09", build_mbg_09_frosted_glass_blobs, (1080, 1920)),
    ("mbg_10", build_mbg_10_black_gold_curtain, (1080, 1920)),
]


def _run_one(idx: int) -> tuple[str, str, float]:
    code, fn, _ = BUILDERS[idx]
    t0 = time.time()
    p = fn()
    return code, str(p), time.time() - t0


def verify_all() -> None:
    print("\n--- Verifying mbg_01..mbg_10 via ffprobe & full decode ---")
    for code, _, (exp_w, exp_h) in BUILDERS:
        matches = sorted(OUT_DIR.glob(f"{code}_*.mp4"))
        assert len(matches) == 1, f"{code}: expected 1 mp4, found {matches}"
        mp4 = matches[0]
        probe = json.loads(
            subprocess.check_output(
                [FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)],
                text=True,
            )
        )
        vstreams = [s for s in probe["streams"] if s["codec_type"] == "video"]
        assert len(vstreams) == 1, f"{mp4.name}: missing video stream"
        vs = vstreams[0]
        assert vs["codec_name"] == "h264", f"{mp4.name}: codec={vs['codec_name']}"
        assert vs["pix_fmt"] == "yuv420p", f"{mp4.name}: pix_fmt={vs['pix_fmt']}"
        assert (int(vs["width"]), int(vs["height"])) == (exp_w, exp_h), f"{mp4.name}: wrong size"
        dur = float(probe["format"]["duration"])
        assert 5.95 <= dur <= 6.05, f"{mp4.name}: duration={dur}"
        assert int(vs["nb_frames"]) == NUM_FRAMES, f"{mp4.name}: nb_frames={vs['nb_frames']}"
        # Null decode check
        subprocess.check_call(
            [FFMPEG, "-v", "error", "-i", str(mp4), "-f", "null", "-"],
            stdout=subprocess.DEVNULL,
        )
        # Seamless loop continuity & motion check (compare frame 0, 1, 47, 180, 359)
        raw_frames = subprocess.check_output(
            [
                FFMPEG,
                "-v",
                "error",
                "-i",
                str(mp4),
                "-vf",
                "select='eq(n,0)+eq(n,1)+eq(n,47)+eq(n,180)+eq(n,359)',scale=160:90",
                "-fps_mode",
                "vfr",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-",
            ]
        )
        arr = np.frombuffer(raw_frames, dtype=np.uint8).reshape(5, 90, 160, 3).astype(np.float32)
        step_mae = float(np.mean(np.abs(arr[0] - arr[1])))
        loop_mae = float(np.mean(np.abs(arr[0] - arr[4])))
        motion_mae = max(float(np.mean(np.abs(arr[0] - arr[2]))), float(np.mean(np.abs(arr[0] - arr[3]))))
        assert loop_mae <= max(4.0, step_mae * 1.45), (
            f"{mp4.name}: seam jump too large (loop_mae={loop_mae:.2f} vs step_mae={step_mae:.2f})"
        )
        assert motion_mae > 2.5, f"{mp4.name}: motion too static ({motion_mae:.2f})"
        kb = mp4.stat().st_size // 1024
        print(
            f"[OK] {mp4.name}: {exp_w}x{exp_h} {vs['pix_fmt']} 60fps {dur:.2f}s "
            f"({kb} KB, step={step_mae:.2f}, loop={loop_mae:.2f}, motion={motion_mae:.2f})"
        )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t_start = time.time()
    wanted = set(sys.argv[1:]) if len(sys.argv) > 1 else {b[0] for b in BUILDERS}
    indices = [idx for idx, b in enumerate(BUILDERS) if b[0] in wanted]
    if indices:
        with concurrent.futures.ProcessPoolExecutor(max_workers=min(4, len(indices))) as ex:
            futs = [ex.submit(_run_one, idx) for idx in indices]
            for fut in concurrent.futures.as_completed(futs):
                code, path_str, elapsed = fut.result()
                print(f"[RENDERED] {code} -> {Path(path_str).name} ({elapsed:.1f}s)")
    verify_all()
    print(f"\n[ALL DONE] 10 seamless 60fps motion backgrounds verified in {time.time() - t_start:.1f}s.")


if __name__ == "__main__":
    main()
