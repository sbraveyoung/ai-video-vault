#!/usr/bin/env python3
"""Render 14 brand-new seamless 6-second 30fps universal motion-background loops (mbg_11..mbg_24).

Strictly ZERO people, ZERO text, ZERO watermarks.
All loops are mathematically periodic over 180 frames (6.00s @ 30fps) for seamless infinite looping.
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

FPS = 30
DURATION_S = 6.0
NUM_FRAMES = int(FPS * DURATION_S)  # 180 frames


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


def make_periodic_noise(h: int, w: int, beta: float = 2.4, seed: int = 42, cutoff: float = 0.25) -> np.ndarray:
    """Generate a mathematically 2D-periodic smooth noise field in [0, 1] via rFFT."""
    rng = np.random.default_rng(seed)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    freq = np.sqrt(fx * fx + fy * fy)
    amp = np.where(freq > 0, np.power(np.maximum(freq, 1e-6), -beta / 2.0), 0.0)
    amp *= np.exp(-((freq / cutoff) ** 2))
    phase = rng.uniform(0.0, 2.0 * math.pi, size=freq.shape)
    spec = amp * (np.cos(phase) + 1j * np.sin(phase))
    field = np.fft.irfft2(spec, s=(h, w)).astype(np.float32)
    fmin, fmax = float(field.min()), float(field.max())
    if fmax > fmin:
        field = (field - fmin) / (fmax - fmin)
    return field


def sample_periodic(tex: np.ndarray, x_idx: np.ndarray, y_idx: np.ndarray) -> np.ndarray:
    """Overflow-safe bilinear wrap-around sampling of a 2D periodic float32 texture."""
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
    inner = 1.0 - softness
    mask = np.clip((1.0 - d) / max(softness, 1e-3), 0.0, 1.0)
    mask = mask * mask * (3.0 - 2.0 * mask)
    if ring_boost > 0.0:
        ring = np.exp(-((d - (inner + softness * 0.35)) / max(softness * 0.35, 0.08)) ** 2)
        mask = mask * (1.0 + ring_boost * ring)
    w_a = (mask * alpha)[:, :, None]
    col = np.array(color, dtype=np.float32)[None, None, :]
    canvas[y0:y1, x0:x1] += w_a * col


# ==================== 14 SEAMLESS MOTION BACKGROUNDS (mbg_11..mbg_24) ====================


def build_mbg_11_ink_danqing_wash() -> Path:
    """9x16 水墨丹青宣纸墨晕流动 — Xuan paper with flowing sumi-ink, malachite & cinnabar wash."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_11_水墨丹青宣纸墨晕流动_InkDanqingWash_9x16_6s.mp4"

    n1 = make_periodic_noise(rh, rw, beta=2.7, seed=1101)
    n2 = make_periodic_noise(rh, rw, beta=2.4, seed=1102)
    n_warp = make_periodic_noise(rh, rw, beta=2.9, seed=1103)
    paper = make_periodic_noise(rh, rw, beta=1.35, seed=1104)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    yn = yy / rh
    xn = xx / rw
    dither = make_static_dither(rh, rw, seed=111)

    paper_rgb = np.empty((rh, rw, 3), dtype=np.float32)
    pt = 0.94 + 0.05 * (paper - 0.5)
    paper_rgb[:, :, 0] = pt * 0.965
    paper_rgb[:, :, 1] = pt * 0.935
    paper_rgb[:, :, 2] = pt * 0.875

    col_ink = np.array([0.11, 0.14, 0.16], dtype=np.float32)
    col_cyan = np.array([0.13, 0.43, 0.41], dtype=np.float32)  # 青绿石青
    col_vermilion = np.array([0.74, 0.24, 0.16], dtype=np.float32)  # 丹砂朱红

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            wx = sample_periodic(n_warp, xx + 32.0 * math.cos(ph), yy - u * rh)
            wy = sample_periodic(n_warp, xx - 28.0 * math.sin(ph), yy + 24.0 * math.cos(ph))

            ink_f = sample_periodic(n1, xx + (wx - 0.5) * 90.0, yy - u * rh + (wy - 0.5) * 85.0)
            dan_f = sample_periodic(n2, xx + 40.0 * math.sin(ph) + (wy - 0.5) * 70.0, yy + u * rh)

            # Diagonal composition leaving calm breathing area in upper center
            diag_env = 0.55 + 0.45 * np.sin((xn * 1.1 + yn * 1.6) * math.pi + 0.35 * math.sin(ph))
            ink_m = np.clip((ink_f - 0.34) * 2.2 * diag_env, 0.0, 1.0)
            ink_m = ink_m * ink_m * (3.0 - 2.0 * ink_m)

            cyan_m = np.clip((dan_f - 0.44) * 2.4, 0.0, 1.0) * (0.45 + 0.55 * ink_m)
            verm_zone = np.exp(-(((xn - (0.72 + 0.06 * math.sin(ph))) / 0.28) ** 2 + ((yn - 0.34) / 0.26) ** 2))
            verm_m = np.clip((dan_f - 0.46) * 2.6, 0.0, 1.0) * verm_zone * 0.72

            frame = paper_rgb.copy()
            frame = frame * (1.0 - cyan_m[:, :, None] * 0.55) + col_cyan * (cyan_m[:, :, None] * 0.55)
            frame = frame * (1.0 - verm_m[:, :, None] * 0.60) + col_vermilion * (verm_m[:, :, None] * 0.60)
            frame = frame * (1.0 - ink_m[:, :, None] * 0.76) + col_ink * (ink_m[:, :, None] * 0.76)

            vig = 1.0 - 0.14 * ((xn - 0.5) ** 2 + (yn - 0.5) ** 2)
            frame *= vig[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_12_obsidian_gold_ripples() -> Path:
    """16x9 鎏金黑曜石流体波纹 — Glossy obsidian liquid ripples with molten gold veins."""
    out_w, out_h = 1920, 1080
    rw, rh = 960, 540
    out_path = OUT_DIR / "mbg_12_鎏金黑曜石流体波纹_ObsidianGoldRipples_16x9_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    aspect = out_w / out_h
    dither = make_static_dither(rh, rw, seed=122)

    r1 = np.sqrt(((x - 0.30) * aspect) ** 2 + (y - 0.42) ** 2)
    r2 = np.sqrt(((x - 0.72) * aspect) ** 2 + (y - 0.62) ** 2)
    r3 = np.sqrt(((x - 0.50) * aspect) ** 2 + (y - 0.20) ** 2)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            ph = 2.0 * math.pi * (i / NUM_FRAMES)

            # Interfering radial + linear obsidian fluid waves (exact periodic phase)
            h = (
                0.38 * np.sin(r1 * 18.0 - 2.0 * ph)
                + 0.34 * np.sin(r2 * 16.0 - 2.0 * ph + 1.1)
                + 0.22 * np.cos(r3 * 22.0 + ph)
                + 0.26 * np.sin(x * 7.5 + y * 4.5 + ph + 0.5 * np.sin(y * 6.0 - ph))
            )

            dy_h, dx_h = np.gradient(h)
            nx = -dx_h * 18.0
            ny = -dy_h * 18.0
            nz = np.ones_like(nx)
            inv_l = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
            nx *= inv_l
            ny *= inv_l
            nz *= inv_l

            # Grazing specular key lights orbiting smoothly
            lx = 0.52 * math.cos(ph)
            ly = -0.35 + 0.25 * math.sin(ph)
            lz = 0.76
            ln = math.sqrt(lx * lx + ly * ly + lz * lz)
            ndotl = np.clip((nx * lx + ny * ly + nz * lz) / ln, 0.0, 1.0)

            spec = np.power(ndotl, 10.0)
            # Thin molten gold ridge veins where wave slopes align sharply
            gold_vein = np.exp(-((np.abs(h - 0.12 * math.sin(ph)) / 0.065) ** 2)) * (0.45 + 0.55 * ndotl)
            gloss = np.power(ndotl, 3.2) * 0.22

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            # Deep obsidian black-slate base + metallic gold specular & veins
            frame[:, :, 0] = 0.025 + gloss * 0.45 + spec * 1.05 + gold_vein * 0.88
            frame[:, :, 1] = 0.025 + gloss * 0.36 + spec * 0.84 + gold_vein * 0.64
            frame[:, :, 2] = 0.032 + gloss * 0.24 + spec * 0.38 + gold_vein * 0.18

            vig = 1.0 - 0.28 * ((x - 0.5) ** 2 + (y - 0.5) ** 2)
            frame *= vig[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_13_soft_aurora_curtain() -> Path:
    """9x16 极光丝带柔和渐变幕布 — Soft pastel aurora ribbons gently swaying on serene dusk canvas."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_13_极光丝带柔和渐变幕布_SoftAuroraCurtain_9x16_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_static_dither(rh, rw, seed=133)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            ph = 2.0 * math.pi * (i / NUM_FRAMES)

            # Soft silk vertical drapery displacement
            sway1 = np.sin(x * 4.2 + ph + 0.5 * np.sin(y * 3.0 - ph))
            sway2 = np.cos(x * 3.1 - ph + 0.6 * np.cos(y * 2.4 + ph))

            b1 = np.exp(-((y - (0.28 + 0.10 * sway1)) / 0.22) ** 2) * (0.78 + 0.22 * np.sin(x * 16.0 + ph))
            b2 = np.exp(-((y - (0.50 + 0.11 * sway2)) / 0.24) ** 2) * (0.80 + 0.20 * np.cos(x * 13.0 - ph))
            b3 = np.exp(-((y - (0.72 - 0.09 * sway1)) / 0.23) ** 2) * (0.82 + 0.18 * np.sin(x * 11.0 + 2.0 * ph))

            # Serene soft twilight canvas (luminous & gentle — great for white or dark UI typography)
            frame = np.empty((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = 0.10 + 0.12 * y + b1 * 0.22 + b2 * 0.36 + b3 * 0.58
            frame[:, :, 1] = 0.14 + 0.10 * (1.0 - y) + b1 * 0.64 + b2 * 0.44 + b3 * 0.30
            frame[:, :, 2] = 0.26 + 0.14 * (1.0 - np.abs(y - 0.5)) + b1 * 0.58 + b2 * 0.66 + b3 * 0.56

            # Soft pearl sheen across overlapping curtain fold
            pearl = np.power(np.clip((b1 + b2) * 0.5, 0.0, 1.0), 2.2) * 0.26
            frame += pearl[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_14_deep_sea_caustics() -> Path:
    """16x9 深海蓝绿焦散波光 — Shimmering underwater turquoise/teal caustic light webs & micro-bubbles."""
    out_w, out_h = 1920, 1080
    rw, rh = 960, 540
    out_path = OUT_DIR / "mbg_14_深海蓝绿焦散波光_DeepSeaCaustics_16x9_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    aspect = out_w / out_h
    xs = x * aspect
    dither = make_static_dither(rh, rw, seed=144)

    # 55 softly rising translucent underwater micro-bubbles (wrap seamlessly vertically!)
    rng = np.random.default_rng(1404)
    n_b = 55
    bx0 = rng.uniform(0.02, 0.98, size=n_b).astype(np.float32) * rw
    by0 = rng.uniform(0.0, 1.0, size=n_b).astype(np.float32)
    bvy = rng.choice([1.0, 1.0, 2.0], size=n_b).astype(np.float32)
    brad = rng.uniform(2.5, 9.0, size=n_b).astype(np.float32)
    bph = rng.uniform(0, 2 * math.pi, size=n_b).astype(np.float32)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            # Multi-wave interference caustic network (strictly periodic in ph)
            u1 = xs * 7.5 + 0.55 * np.sin(y * 8.0 + ph)
            v1 = y * 7.5 + 0.55 * np.cos(xs * 6.5 - ph)
            c1 = np.abs(np.sin(u1 + np.sin(v1 + ph)) + np.cos(v1 - np.cos(u1 - ph)))

            u2 = xs * 11.2 - 0.45 * np.cos(y * 10.5 - 2.0 * ph)
            v2 = y * 11.2 + 0.45 * np.sin(xs * 9.5 + ph)
            c2 = np.abs(np.sin(u2 * 0.9 + v2 * 0.6 + ph) + np.sin(v2 * 0.9 - u2 * 0.5 - ph))

            # Sharp bright caustic filaments where interference crosses zero
            web1 = np.exp(-((c1 / 0.34) ** 2))
            web2 = np.exp(-((c2 / 0.38) ** 2))
            caustic = np.clip(web1 * 0.72 + web2 * 0.52 + web1 * web2 * 0.65, 0.0, 1.4)

            # Volumetric descending sunlit water shafts from top
            shaft = np.power(0.5 + 0.5 * np.sin((xs * 3.8 - y * 1.4) + 0.4 * math.sin(ph)), 2.8)
            depth_fade = np.clip(1.15 - y * 0.72, 0.25, 1.0)

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            # Deep ocean gradient: luminous cyan-teal near top -> deep sapphire below
            frame[:, :, 0] = 0.015 + 0.055 * (1.0 - y) + caustic * depth_fade * 0.38 + shaft * (1.0 - y) * 0.14
            frame[:, :, 1] = 0.120 + 0.240 * (1.0 - y) + caustic * depth_fade * 0.64 + shaft * (1.0 - y) * 0.28
            frame[:, :, 2] = 0.210 + 0.280 * (1.0 - y * 0.85) + caustic * depth_fade * 0.66 + shaft * (1.0 - y) * 0.32

            # Rising sparkling micro-bubbles
            for k in range(n_b):
                py = ((by0[k] - bvy[k] * u) % 1.0) * rh
                px = bx0[k] + 12.0 * math.sin(ph + bph[k])
                ef = min(py / 36.0, (rh - py) / 36.0, 1.0)
                if ef > 0.02:
                    add_disc(
                        frame,
                        float(px),
                        float(py),
                        float(brad[k]),
                        (0.68, 0.96, 1.00),
                        0.28 * ef,
                        softness=0.35,
                        ring_boost=0.9,
                    )

            vig = 1.0 - 0.24 * ((x - 0.5) ** 2 + (y - 0.42) ** 2)
            frame *= vig[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_15_warm_caramel_bokeh() -> Path:
    """9x16 温暖焦糖奶油光斑散景 — Cozy toasted caramel, honey amber & cream glowing bokeh loop."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_15_温暖焦糖奶油光斑散景_WarmCaramelBokeh_9x16_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_static_dither(rh, rw, seed=155)

    rng = np.random.default_rng(1505)
    palette = [
        (1.00, 0.91, 0.72),  # warm cream milk
        (1.00, 0.76, 0.42),  # honey caramel
        (0.96, 0.60, 0.28),  # toasted amber
        (1.00, 0.84, 0.56),  # vanilla gold
        (0.92, 0.50, 0.26),  # cinnamon copper
    ]
    bokehs = []
    for idx in range(52):
        tier = 0 if idx < 15 else (1 if idx < 35 else 2)
        cx0 = float(rng.uniform(-0.04, 1.04)) * rw
        cy0 = float(rng.uniform(-0.04, 1.04)) * rh
        if tier == 0:
            rad, alpha, soft, ring = float(rng.uniform(72, 140)), float(rng.uniform(0.12, 0.22)), 0.84, 0.0
            rx, ry = float(rng.uniform(16, 40)), float(rng.uniform(22, 54))
        elif tier == 1:
            rad, alpha, soft, ring = float(rng.uniform(28, 64)), float(rng.uniform(0.16, 0.30)), 0.34, 0.50
            rx, ry = float(rng.uniform(20, 56)), float(rng.uniform(26, 68))
        else:
            rad, alpha, soft, ring = float(rng.uniform(9, 24)), float(rng.uniform(0.24, 0.45)), 0.28, 0.30
            rx, ry = float(rng.uniform(24, 70)), float(rng.uniform(28, 82))
        p1, p2, pb = float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(0, 2 * math.pi))
        fx = int(rng.choice([1, 1, 2]))
        fy = int(rng.choice([1, 2]))
        bokehs.append((cx0, cy0, rad, alpha, soft, ring, rx, ry, fx, fy, p1, p2, pb, palette[idx % len(palette)]))

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            ph = 2.0 * math.pi * (i / NUM_FRAMES)

            w_warm = 0.5 + 0.5 * np.sin(x * 2.2 + y * 2.4 + ph)
            frame = np.empty((rh, rw, 3), dtype=np.float32)
            # Rich espresso-caramel bottom to sunlit honey-cream top
            frame[:, :, 0] = 0.34 + 0.40 * (1.0 - y * 0.72) + 0.12 * w_warm
            frame[:, :, 1] = 0.20 + 0.32 * (1.0 - y * 0.78) + 0.08 * w_warm
            frame[:, :, 2] = 0.10 + 0.18 * (1.0 - y * 0.85) + 0.04 * w_warm

            # Gentle warm lens light leak breathing at top-right
            leak = np.exp(-(((x - (0.82 + 0.06 * math.sin(ph))) / 0.42) ** 2 + ((y - 0.16) / 0.34) ** 2)) * (0.26 + 0.08 * math.cos(ph))
            frame[:, :, 0] += leak * 1.00
            frame[:, :, 1] += leak * 0.74
            frame[:, :, 2] += leak * 0.36

            for cx0, cy0, rad, alpha, soft, ring, rx, ry, fx, fy, p1, p2, pb, col in bokehs:
                cx = cx0 + rx * math.cos(fx * ph + p1)
                cy = cy0 + ry * math.sin(fy * ph + p2)
                br = 0.68 + 0.32 * math.sin(ph + pb)
                add_disc(frame, cx, cy, rad, col, alpha * br, softness=soft, ring_boost=ring)

            frame = frame / (0.88 + 0.30 * frame)
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_16_cyber_violet_horizon() -> Path:
    """16x9 赛博紫蓝透视网格地平线 — Dual floor/ceiling cyber violet & electric-blue perspective horizon."""
    out_w, out_h = 1920, 1080
    rw, rh = 960, 540
    out_path = OUT_DIR / "mbg_16_赛博紫蓝透视网格地平线_CyberVioletHorizon_16x9_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    aspect = out_w / out_h
    y_h = 0.50
    dither = make_static_dither(rh, rw, seed=166, scale=0.0018)

    dy = np.abs(y - y_h)
    depth = 0.26 / (dy + 0.015)
    gx_world = (x - 0.5) * aspect * depth * 1.55

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            # Exact 12 grid cells scrolled per 6s -> seamless loop
            gz = depth - 12.0 * u
            dx_g = np.abs(np.mod(gx_world + 0.5, 1.0) - 0.5)
            dz_g = np.abs(np.mod(gz + 0.5, 1.0) - 0.5)

            lw_x = np.clip(0.018 + 0.013 * depth, 0.018, 0.17)
            lw_z = np.clip(0.022 + 0.015 * depth, 0.022, 0.20)
            lx = np.exp(-((dx_g / lw_x) ** 2)) + 0.35 * np.exp(-dx_g / (lw_x * 4.2))
            lz = np.exp(-((dz_g / lw_z) ** 2)) + 0.35 * np.exp(-dz_g / (lw_z * 4.2))

            # Stronger lower floor grid, softer ethereal upper ceiling cyber lattice
            is_floor = y > y_h
            plane_weight = np.where(is_floor, 1.0, 0.42)
            fade = np.clip(dy / 0.042, 0.0, 1.0)
            pulse = 0.72 + 0.28 * np.sin(gz * math.pi * 0.5 - ph)
            grid = np.clip(np.maximum(lx, lz), 0.0, 1.25) * fade * plane_weight * pulse

            # Horizon energy band & radial cyber portal glow
            h_band = np.exp(-((dy / 0.055) ** 1.4)) * (0.85 + 0.15 * math.sin(ph))
            h_core = np.exp(-((dy / 0.009) ** 1.6))
            rad_glow = np.exp(-(((x - 0.5) / 0.34) ** 2 + (dy / 0.22) ** 2)) * (0.52 + 0.14 * math.cos(ph))

            frame = np.zeros((rh, rw, 3), dtype=np.float32)
            # Deep cyber midnight-violet space
            frame[:, :, 0] = 0.035 + 0.06 * np.exp(-dy / 0.35)
            frame[:, :, 1] = 0.020 + 0.04 * np.exp(-dy / 0.35)
            frame[:, :, 2] = 0.110 + 0.14 * np.exp(-dy / 0.35)

            # Floor = electric blue-cyan -> violet; Ceiling = royal ultraviolet
            r_col = np.where(is_floor, 0.38 + 0.35 * (1.0 - fade), 0.58)
            g_col = np.where(is_floor, 0.52 * fade + 0.22, 0.28)
            b_col = np.where(is_floor, 1.00, 1.00)

            frame[:, :, 0] += grid * r_col + h_band * 0.46 + h_core * 0.65 + rad_glow * 0.35
            frame[:, :, 1] += grid * g_col + h_band * 0.32 + h_core * 0.88 + rad_glow * 0.52
            frame[:, :, 2] += grid * b_col + h_band * 0.96 + h_core * 1.00 + rad_glow * 0.98

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_17_morandi_frosted_glass() -> Path:
    """9x16 极简磨砂玻璃莫兰迪渐变 — Refined Morandi muted palette fluid mesh behind frosted reeded glass."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_17_极简磨砂玻璃莫兰迪渐变_MorandiFrostedGlass_9x16_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]

    rng = np.random.default_rng(1707)
    frost = rng.normal(0.0, 0.010, size=(rh, rw, 1)).astype(np.float32)
    # Soft diagonal architectural reeded-glass flutes
    diag_coord = x * 0.88 + y * 0.28
    flute_wave = np.sin(diag_coord * 2.0 * math.pi * 18.0)
    x_ref = x + 0.012 * flute_wave
    y_ref = y + 0.005 * flute_wave
    flute_hi = 0.028 * np.power(0.5 + 0.5 * np.cos(diag_coord * 2.0 * math.pi * 18.0), 4.0)

    # Morandi muted architectural tones (sage, dusty rose, misty slate, oat cream, clay taupe)
    blobs = [
        (0.28, 0.24, 0.22, 0.14, 1, 1, 0.2, 1.1, 0.42, 0.34, (0.64, 0.72, 0.67)),  # dusty sage green
        (0.74, 0.32, 0.20, 0.16, 1, 2, 1.7, 0.3, 0.40, 0.34, (0.82, 0.71, 0.70)),  # muted rose clay
        (0.30, 0.68, 0.24, 0.15, 1, 1, 3.1, 2.0, 0.44, 0.34, (0.62, 0.69, 0.77)),  # misty slate blue
        (0.72, 0.74, 0.22, 0.16, 2, 1, 0.8, 3.6, 0.42, 0.32, (0.87, 0.82, 0.74)),  # warm oat cream
        (0.50, 0.50, 0.24, 0.18, 1, 1, 4.4, 2.5, 0.38, 0.32, (0.76, 0.73, 0.78)),  # soft lilac grey
    ]

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            ph = 2.0 * math.pi * (i / NUM_FRAMES)

            acc = np.zeros((rh, rw, 3), dtype=np.float32)
            acc[:, :, 0] = 0.42
            acc[:, :, 1] = 0.41
            acc[:, :, 2] = 0.40
            w_sum = np.full((rh, rw), 0.52, dtype=np.float32)

            for cx0, cy0, rx, ry, fx, fy, px, py, sx, sy, col in blobs:
                cx = cx0 + rx * math.cos(fx * ph + px)
                cy = cy0 + ry * math.sin(fy * ph + py)
                dx = (x_ref - cx) / sx
                dy = (y_ref - cy) / sy
                g = np.exp(-(dx * dx + dy * dy))
                acc[:, :, 0] += g * col[0]
                acc[:, :, 1] += g * col[1]
                acc[:, :, 2] += g * col[2]
                w_sum += g

            frame = acc / w_sum[:, :, None] + flute_hi[:, :, None] + frost
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_18_cosmic_nebula_vortex() -> Path:
    """16x9 深空星云星尘慢速旋涡 — Slow hypnotic spiral galaxy nebula vortex & orbiting stardust."""
    out_w, out_h = 1920, 1080
    rw, rh = 960, 540
    out_path = OUT_DIR / "mbg_18_深空星云星尘慢速旋涡_CosmicNebulaVortex_16x9_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    aspect = out_w / out_h
    dx = (x - 0.5) * aspect
    dy = y - 0.5
    rad = np.sqrt(dx * dx + dy * dy) + 1e-4
    ang = np.arctan2(dy, dx)
    dither = make_static_dither(rh, rw, seed=188, scale=0.0018)

    neb_tex = make_periodic_noise(rh, rw, beta=2.5, seed=1808)

    # 480 slowly orbiting stardust particles around galactic center (integer 1/6th-arm symmetric orbit -> seamless!)
    # Wait: to be 100% seamless in 6s, each particle completes 1 full orbit OR oscillates cleanly;
    # better yet: spawn 3-fold symmetric arm stars where shifting angle by 2*pi/3 maps onto an identical star!
    # Or simpler: exact 1/3 or 1/2 revolution with 3-fold or 2-fold star triplets -> slow graceful drift + 100% EXACT seamless loop!
    rng = np.random.default_rng(1818)
    n_base = 160
    sr_base = np.power(rng.uniform(0.05, 0.98, size=n_base), 0.75).astype(np.float32) * 0.88
    sa_base = rng.uniform(0.0, 2.0 * math.pi, size=n_base).astype(np.float32)
    sb_base = rng.uniform(0.45, 1.0, size=n_base).astype(np.float32)
    st_base = rng.uniform(0.0, 1.0, size=n_base).astype(np.float32)
    # 6-fold rotational symmetry -> rotating by 2*pi/6 (60 deg in 6s = 10 deg/s, super smooth & slow!) is 100% IDENTICAL at t=6s!
    sym_n = 6
    sr = np.tile(sr_base, sym_n)
    sa = np.concatenate([sa_base + k * (2.0 * math.pi / sym_n) for k in range(sym_n)])
    sb = np.tile(sb_base, sym_n)
    st = np.tile(st_base, sym_n)
    star_col = np.empty((len(sr), 3), dtype=np.float32)
    for k in range(len(sr)):
        if st[k] < 0.4:
            star_col[k] = (0.72, 0.90, 1.00)
        elif st[k] < 0.75:
            star_col[k] = (0.98, 0.96, 1.00)
        else:
            star_col[k] = (1.00, 0.82, 0.58)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            # 3-armed spiral rotates by 2*pi/3 over 6s (slow 20 deg/s!), so arm k maps onto arm k+1 -> 100% seamless!
            rot = ph / 3.0
            spiral_a = ang - rot + 3.8 * np.log(rad + 0.14)
            arm1 = np.power(0.5 + 0.5 * np.cos(3.0 * spiral_a), 2.2)
            arm2 = np.power(0.5 + 0.5 * np.sin(3.0 * spiral_a + 1.4 - 1.2 * rad), 2.6)

            # Sample periodic nebula dust modulated along spiral
            tx = (ang / (2.0 * math.pi) * 3.0 - u) * (rw / 3.0) + rad * rw * 0.45
            ty = rad * rh * 1.4 - u * rh * 0.0 + 25.0 * np.sin(ph)
            dust = sample_periodic(neb_tex, tx, ty)

            env = np.exp(-((rad / 0.78) ** 1.45)) * np.clip(rad / 0.05, 0.25, 1.0)
            core = np.exp(-((rad / 0.16) ** 1.5)) * (0.92 + 0.08 * math.sin(ph))

            a1 = arm1 * env * (0.55 + 0.75 * dust)
            a2 = arm2 * env * (0.45 + 0.75 * (1.0 - dust))

            frame = np.zeros((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = 0.015 + a1 * 0.22 + a2 * 0.52 + core * 0.96
            frame[:, :, 1] = 0.018 + a1 * 0.44 + a2 * 0.16 + core * 0.78
            frame[:, :, 2] = 0.048 + a1 * 0.82 + a2 * 0.86 + core * 0.62

            # Slowly orbiting 6-fold symmetric starfield (rotates 60 deg/6s -> exact seamless loop!)
            cur_a = sa + ph / sym_n
            px = ((0.5 + (sr * np.cos(cur_a)) / aspect) * rw).astype(np.int32)
            py = ((0.5 + sr * np.sin(cur_a)) * rh).astype(np.int32)
            valid = (px >= 1) & (px < rw - 1) & (py >= 1) & (py < rh - 1)
            vx, vy = px[valid], py[valid]
            tw = sb[valid] * (0.68 + 0.32 * np.sin(ph + sr[valid] * 12.0))
            col = star_col[valid] * tw[:, None]
            np.add.at(frame, (vy, vx), col)
            np.add.at(frame, (vy - 1, vx), col * 0.25)
            np.add.at(frame, (vy + 1, vx), col * 0.25)
            np.add.at(frame, (vy, vx - 1), col * 0.25)
            np.add.at(frame, (vy, vx + 1), col * 0.25)

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_19_crimson_silk_gold_dust() -> Path:
    """9x16 喜庆绯红丝绸金粉波浪 — Festive imperial crimson flowing satin waves & shimmering gold dust."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_19_喜庆绯红丝绸金粉波浪_CrimsonSilkGoldDust_9x16_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_static_dither(rh, rw, seed=199)

    # 95 glittering festive gold-powder particles drifting gently upward (seamless wrap!)
    rng = np.random.default_rng(1909)
    n_g = 95
    gx0 = rng.uniform(0.02, 0.98, size=n_g).astype(np.float32) * rw
    gy0 = rng.uniform(0.0, 1.0, size=n_g).astype(np.float32)
    gvy = rng.choice([1.0, 1.0, 2.0], size=n_g).astype(np.float32)
    grad = rng.uniform(1.8, 5.5, size=n_g).astype(np.float32)
    gsway = rng.uniform(8.0, 22.0, size=n_g).astype(np.float32)
    gph = rng.uniform(0, 2 * math.pi, size=n_g).astype(np.float32)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            wx = x * 4.4 + 0.55 * np.sin(y * 4.8 - ph)
            wy = y * 5.8 + 0.45 * np.cos(x * 3.8 + ph)
            h = (
                0.45 * np.sin(wx * 1.2 + wy * 0.7 + ph)
                + 0.30 * np.cos(wx * 1.8 - wy * 1.1 - 2.0 * ph)
                + 0.18 * np.sin(wy * 2.9 + wx * 0.8 + ph)
            )
            dy_h, dx_h = np.gradient(h)
            nx, ny = -dx_h * 15.0, -dy_h * 15.0
            inv_l = 1.0 / np.sqrt(nx * nx + ny * ny + 1.0)
            ndotl = np.clip((nx * (0.35 + 0.25 * math.cos(ph)) + ny * (-0.30 + 0.20 * math.sin(ph)) + 0.85) * inv_l, 0.0, 1.0)
            spec = np.power(ndotl, 6.0)
            satin = 0.22 + 0.58 * np.power(ndotl, 1.6) + 0.20 * (0.5 + 0.5 * h)

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            # Deep royal burgundy -> vivid festive crimson -> warm satin gold-rose specular highlight
            frame[:, :, 0] = 0.16 + 0.72 * satin + 0.38 * spec
            frame[:, :, 1] = 0.02 + 0.12 * np.power(satin, 1.5) + 0.34 * spec
            frame[:, :, 2] = 0.025 + 0.07 * np.power(satin, 1.8) + 0.14 * spec

            # Drifting sparkling champagne-gold powder
            for k in range(n_g):
                py = ((gy0[k] - gvy[k] * u) % 1.0) * rh
                px = gx0[k] + gsway[k] * math.sin(ph + gph[k])
                tw = 0.40 + 0.60 * math.sin(2.0 * ph + gph[k])
                ef = min(py / 40.0, (rh - py) / 40.0, 1.0)
                if ef > 0.02:
                    add_disc(frame, float(px), float(py), float(grad[k]), (1.0, 0.86, 0.40), 0.62 * tw * ef, softness=0.62)

            vig = 1.0 - 0.25 * ((x - 0.5) ** 2 + (y - 0.5) ** 2)
            frame *= vig[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_20_dark_gold_finance_pulse() -> Path:
    """16x9 暗金科技金融数据光脉 — Sleek obsidian-navy fintech data light streams & gold pulse nodes."""
    out_w, out_h = 1920, 1080
    rw, rh = 960, 540
    out_path = OUT_DIR / "mbg_20_暗金科技金融数据光脉_DarkGoldFinancePulse_16x9_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_static_dither(rh, rw, seed=200, scale=0.0018)

    # Subtle static precision grid
    gx = np.exp(-((np.abs(np.mod(x * 16.0 + 0.5, 1.0) - 0.5) / 0.015) ** 2))
    gy = np.exp(-((np.abs(np.mod(y * 9.0 + 0.5, 1.0) - 0.5) / 0.015) ** 2))
    subtle_grid = np.maximum(gx, gy) * 0.055

    # 12 horizontal flowing financial trend waveforms + traveling luminous gold data pulses
    rng = np.random.default_rng(2020)
    tracks = []
    for k in range(12):
        y_base = 0.14 + (k / 11.0) * 0.72
        amp = float(rng.uniform(0.018, 0.052))
        freq = float(rng.choice([2.0, 3.0, 4.0]))
        speed = int(rng.choice([1, 2]))
        dir_sign = 1 if k % 2 == 0 else -1
        ph0 = float(rng.uniform(0, 2 * math.pi))
        thick = float(rng.uniform(0.0028, 0.0052))
        tracks.append((y_base, amp, freq, speed, dir_sign, ph0, thick))

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            # Deep obsidian charcoal-navy substrate
            frame = np.empty((rh, rw, 3), dtype=np.float32)
            rad_c = np.sqrt(((x - 0.5) * 1.2) ** 2 + (y - 0.5) ** 2)
            frame[:, :, 0] = 0.025 + 0.035 * np.exp(-rad_c * 2.0) + subtle_grid * 0.85
            frame[:, :, 1] = 0.030 + 0.032 * np.exp(-rad_c * 2.0) + subtle_grid * 0.68
            frame[:, :, 2] = 0.052 + 0.048 * np.exp(-rad_c * 2.0) + subtle_grid * 0.35

            # Render flowing golden data veins & traveling signal pulses
            for y_base, amp, freq, speed, dir_sign, ph0, thick in tracks:
                curve_y = (
                    y_base
                    + amp * np.sin(x * freq * math.pi + dir_sign * ph + ph0)
                    + (amp * 0.38) * np.cos(x * (freq * 2.0) * math.pi - ph + ph0)
                )
                dist = np.abs(y - curve_y)
                line = np.exp(-((dist / thick) ** 2))
                halo = np.exp(-(dist / (thick * 5.0))) * 0.28

                # Traveling bright golden data packet along the waveform (exact integer wrap!)
                px_norm = np.mod(x - dir_sign * speed * u + ph0 / (2.0 * math.pi), 1.0)
                # Periodic distance on [0, 1) circle
                d_pkt = np.minimum(px_norm, 1.0 - px_norm)
                packet = np.exp(-((d_pkt / 0.075) ** 2))
                packet_head = np.exp(-((d_pkt / 0.018) ** 2))

                energy = (line * (0.28 + 1.15 * packet) + halo * (0.22 + 0.85 * packet))
                frame[:, :, 0] += energy * 0.96 + line * packet_head * 0.60
                frame[:, :, 1] += energy * 0.72 + line * packet_head * 0.55
                frame[:, :, 2] += energy * 0.22 + line * packet_head * 0.36

            vig = 1.0 - 0.28 * ((x - 0.5) ** 2 + (y - 0.5) ** 2)
            frame *= vig[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_21_emerald_jade_silk() -> Path:
    """9x16 翡翠碧绿流光丝绸背景 — Imperial emerald jade flowing silk waves with luminous sheen."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_21_翡翠碧绿流光丝绸背景_EmeraldJadeSilk_9x16_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_static_dither(rh, rw, seed=211)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            ph = 2.0 * math.pi * (i / NUM_FRAMES)

            wx = x * 4.5 + 0.50 * np.sin(y * 4.2 + ph) + 0.22 * np.cos(x * 3.0 - ph)
            wy = y * 5.6 + 0.45 * np.cos(x * 4.4 - ph)
            h = (
                0.44 * np.sin(wx * 1.15 - wy * 0.75 + ph)
                + 0.30 * np.sin(wx * 1.85 + wy * 1.15 - 2.0 * ph)
                + 0.18 * np.cos(wy * 2.6 - wx * 1.2 + ph)
            )
            dy_h, dx_h = np.gradient(h)
            nx, ny = -dx_h * 16.0, -dy_h * 16.0
            inv_l = 1.0 / np.sqrt(nx * nx + ny * ny + 1.0)
            lx = 0.42 * math.cos(ph) - 0.15
            ly = -0.32 + 0.25 * math.sin(ph)
            ndotl = np.clip((nx * lx + ny * ly + 0.85) * inv_l, 0.0, 1.0)

            spec = np.power(ndotl, 6.5)
            jade = 0.16 + 0.56 * np.power(ndotl, 1.45) + 0.24 * (0.5 + 0.5 * h)
            sweep = np.exp(-(((x * 0.8 + y * 0.45 - (0.62 + 0.28 * math.sin(ph))) / 0.24) ** 2)) * 0.22

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            # Deep forest obsidian -> imperial emerald jade -> luminous mint-pearl specular ridge
            frame[:, :, 0] = 0.012 + 0.14 * np.power(jade, 1.7) + 0.42 * spec + sweep * 0.25
            frame[:, :, 1] = 0.065 + 0.68 * jade + 0.46 * spec + sweep * 0.75
            frame[:, :, 2] = 0.048 + 0.44 * np.power(jade, 1.15) + 0.38 * spec + sweep * 0.52

            vig = 1.0 - 0.26 * ((x - 0.5) ** 2 + (y - 0.5) ** 2)
            frame *= vig[:, :, None]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_22_vintage_sepia_film_grain() -> Path:
    """16x9 复古胶片暖褐纹理微噪幕布 — Authentic vintage warm sepia film backdrop with organic leaks & periodic grain."""
    out_w, out_h = 1920, 1080
    rw, rh = 960, 540
    out_path = OUT_DIR / "mbg_22_复古胶片暖褐纹理微噪幕布_VintageSepiaFilmGrain_16x9_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]

    # Precompute 30 cyclic grain tiles (repeats 6x smoothly over 180 frames -> authentic 30fps film grain & seamless loop!)
    rng = np.random.default_rng(2202)
    grain_cycle = [rng.normal(0.0, 0.024, size=(rh, rw, 1)).astype(np.float32) for _ in range(30)]
    patina = make_periodic_noise(rh, rw, beta=2.2, seed=2203)

    # Subtle periodic vertical cinema hairlines / dust flecks
    scratches = [
        (0.18, 0.0012, 0.08, 1.0, 0.4),
        (0.73, 0.0010, 0.07, 2.0, 2.1),
        (0.41, 0.0014, 0.05, 1.0, 4.2),
    ]

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            # Subtle analog projector lamp flicker (periodic)
            flicker = 1.0 + 0.025 * math.sin(6.0 * ph) + 0.015 * math.cos(10.0 * ph + 0.7)
            pat = sample_periodic(patina, np.arange(rw, dtype=np.float32)[None, :] + 18.0 * math.sin(ph), np.arange(rh, dtype=np.float32)[:, None] + 12.0 * math.cos(ph))

            # Warm vintage sepia/amber cinema paper base
            rad = np.sqrt(((x - 0.5) * 1.15) ** 2 + (y - 0.5) ** 2)
            base_l = (0.64 - 0.34 * np.power(rad, 1.45) + 0.08 * (pat - 0.5)) * flicker

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = base_l * 0.94
            frame[:, :, 1] = base_l * 0.76
            frame[:, :, 2] = base_l * 0.54

            # Gentle warm amber/rose vintage corner light leaks breathing in and out
            l1 = np.exp(-(((x - (0.10 + 0.08 * math.sin(ph))) / 0.32) ** 2 + ((y - 0.18) / 0.40) ** 2)) * (0.20 + 0.14 * math.sin(ph))
            l2 = np.exp(-(((x - (0.92 - 0.06 * math.cos(ph))) / 0.28) ** 2 + ((y - 0.82) / 0.38) ** 2)) * (0.18 + 0.12 * math.cos(ph))
            frame[:, :, 0] += (l1 + l2) * 0.95
            frame[:, :, 1] += l1 * 0.52 + l2 * 0.38
            frame[:, :, 2] += l1 * 0.16 + l2 * 0.12

            # Delicate drifting cinema hairline scratches
            for sx0, sw, amp, freq, p0 in scratches:
                sx = sx0 + 0.012 * math.sin(freq * ph + p0)
                vis = max(0.0, math.sin(2.0 * ph + p0)) * amp
                if vis > 0.005:
                    line = np.exp(-(((x - sx) / sw) ** 2)) * vis
                    frame -= line[:, :, None] * 0.65

            # Organic cyclic film grain
            frame += grain_cycle[i % len(grain_cycle)]

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_23_ice_blue_prism_diamond() -> Path:
    """9x16 清透冰蓝棱镜钻石折射 — Translucent ice-blue faceted crystal diamond & spectral prism caustics."""
    out_w, out_h = 1080, 1920
    rw, rh = 540, 960
    out_path = OUT_DIR / "mbg_23_清透冰蓝棱镜钻石折射_IceBluePrismDiamond_9x16_6s.mp4"

    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_static_dither(rh, rw, seed=233)

    # Faceted crystal geometric normal planes via intersecting angular wavelets
    p1 = x * 5.2 + y * 3.1
    p2 = -x * 4.4 + y * 5.0
    p3 = x * 2.1 - y * 6.4
    p4 = x * 6.8 + y * 1.4

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            ph = 2.0 * math.pi * (i / NUM_FRAMES)

            # Sharp crystal facet interference (triangle-wave faceted planes!)
            f1 = np.abs(np.mod((p1 + 0.35 * math.sin(ph)) / 2.0, 1.0) - 0.5) * 2.0
            f2 = np.abs(np.mod((p2 - 0.30 * math.cos(ph)) / 2.0, 1.0) - 0.5) * 2.0
            f3 = np.abs(np.mod((p3 + 0.25 * math.sin(2.0 * ph)) / 2.0, 1.0) - 0.5) * 2.0
            f4 = np.abs(np.mod((p4 - 0.22 * math.cos(ph)) / 2.0, 1.0) - 0.5) * 2.0

            # Diamond facet lighting + crisp specular bevel edges
            facet_l = 0.38 * f1 + 0.32 * f2 + 0.20 * f3 + 0.15 * f4
            edge1 = np.exp(-((np.abs(f1 - f2) / 0.045) ** 2))
            edge2 = np.exp(-((np.abs(f2 - f3) / 0.055) ** 2))
            bevel = np.clip(edge1 * 0.72 + edge2 * 0.55, 0.0, 1.2)

            # Sweeping iridescent dispersion beam across crystal facets
            beam_pos = 0.50 + 0.42 * math.sin(ph)
            d_beam = (x * 0.75 + y * 0.45) - beam_pos
            # Slight chromatic RGB prism dispersion!
            disp_r = np.exp(-(((d_beam - 0.032) / 0.14) ** 2)) * (0.45 + 0.55 * facet_l)
            disp_g = np.exp(-(((d_beam) / 0.14) ** 2)) * (0.45 + 0.55 * facet_l)
            disp_b = np.exp(-(((d_beam + 0.032) / 0.14) ** 2)) * (0.45 + 0.55 * facet_l)

            # Sparkling diamond specular glints at facet intersections
            sparkle = np.power(np.clip(edge1 * edge2 * (0.65 + 0.35 * np.sin(ph + x * 6.0)), 0.0, 1.0), 1.4)

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            # Crisp glacier ice-blue & translucent white crystal base
            frame[:, :, 0] = 0.46 + 0.28 * facet_l + disp_r * 0.24 + bevel * 0.24 + sparkle * 0.45
            frame[:, :, 1] = 0.68 + 0.22 * facet_l + disp_g * 0.24 + bevel * 0.28 + sparkle * 0.48
            frame[:, :, 2] = 0.84 + 0.16 * facet_l + disp_b * 0.22 + bevel * 0.26 + sparkle * 0.50

            # Soft sapphire edge framing
            edge_tint = 0.18 * ((x - 0.5) ** 2 + (y - 0.5) ** 2)
            frame[:, :, 0] -= edge_tint * 0.9
            frame[:, :, 1] -= edge_tint * 0.45

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_24_warm_sunset_clouds() -> Path:
    """16x9 暖橙日落云霞渐变呼吸 — Breathing golden-apricot, rose-coral & twilight sunset clouds."""
    out_w, out_h = 1920, 1080
    rw, rh = 960, 540
    out_path = OUT_DIR / "mbg_24_暖橙日落云霞渐变呼吸_WarmSunsetClouds_16x9_6s.mp4"

    c_lo = make_periodic_noise(rh, rw, beta=2.7, seed=2401)
    c_hi = make_periodic_noise(rh, rw, beta=2.3, seed=2402)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    yn = yy / rh
    xn = xx / rw
    dither = make_static_dither(rh, rw, seed=244)

    proc = open_ffmpeg_mp4(out_path, out_w, out_h)
    assert proc.stdin is not None
    try:
        for i in range(NUM_FRAMES):
            u = i / NUM_FRAMES
            ph = 2.0 * math.pi * u

            # Seamless periodic cloud drift (exact 1 full wrap across width in 6s!)
            n1 = sample_periodic(c_lo, xx - u * rw, yy + 14.0 * math.sin(ph))
            n2 = sample_periodic(c_hi, xx - u * rw * 2.0, yy - 10.0 * math.cos(ph))
            cloud = np.clip(n1 * 0.65 + n2 * 0.35, 0.0, 1.0)
            cloud_billow = cloud * cloud * (3.0 - 2.0 * cloud)

            # Warm breathing sunset glow centered low on horizon
            breathe = 0.88 + 0.12 * math.sin(ph)
            sun_glow = np.exp(-(((xn - 0.5) / 0.55) ** 2 + ((yn - 0.88) / 0.42) ** 2)) * breathe

            # Sky vertical gradient: twilight violet-indigo top -> rose coral mid -> liquid apricot-gold horizon
            sky_r = 0.24 + 0.62 * np.power(yn, 0.95) + 0.18 * sun_glow
            sky_g = 0.16 + 0.38 * np.power(yn, 1.35) + 0.24 * sun_glow
            sky_b = 0.38 + 0.12 * np.sin(yn * math.pi) - 0.18 * np.power(yn, 1.4) + 0.08 * sun_glow

            # Cloud lit undersides (warm peach-gold) vs dusky lavender-rose cloud tops
            lit = np.clip(yn * 0.85 + sun_glow * 0.65, 0.0, 1.0)
            cl_r = 0.62 + 0.38 * lit
            cl_g = 0.36 + 0.46 * lit
            cl_b = 0.46 + 0.16 * (1.0 - lit) + 0.18 * lit

            alpha_c = np.clip((cloud_billow - 0.24) * 1.35, 0.0, 0.82)
            frame = np.empty((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = sky_r * (1.0 - alpha_c) + cl_r * alpha_c
            frame[:, :, 1] = sky_g * (1.0 - alpha_c) + cl_g * alpha_c
            frame[:, :, 2] = sky_b * (1.0 - alpha_c) + cl_b * alpha_c

            # Luminous golden rim along bright cloud edges
            rim = np.exp(-(((cloud_billow - 0.56) / 0.10) ** 2)) * sun_glow * 0.28
            frame[:, :, 0] += rim * 1.00
            frame[:, :, 1] += rim * 0.78
            frame[:, :, 2] += rim * 0.42

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


BUILDERS: list[tuple[str, Callable[[], Path], tuple[int, int]]] = [
    ("mbg_11", build_mbg_11_ink_danqing_wash, (1080, 1920)),
    ("mbg_12", build_mbg_12_obsidian_gold_ripples, (1920, 1080)),
    ("mbg_13", build_mbg_13_soft_aurora_curtain, (1080, 1920)),
    ("mbg_14", build_mbg_14_deep_sea_caustics, (1920, 1080)),
    ("mbg_15", build_mbg_15_warm_caramel_bokeh, (1080, 1920)),
    ("mbg_16", build_mbg_16_cyber_violet_horizon, (1920, 1080)),
    ("mbg_17", build_mbg_17_morandi_frosted_glass, (1080, 1920)),
    ("mbg_18", build_mbg_18_cosmic_nebula_vortex, (1920, 1080)),
    ("mbg_19", build_mbg_19_crimson_silk_gold_dust, (1080, 1920)),
    ("mbg_20", build_mbg_20_dark_gold_finance_pulse, (1920, 1080)),
    ("mbg_21", build_mbg_21_emerald_jade_silk, (1080, 1920)),
    ("mbg_22", build_mbg_22_vintage_sepia_film_grain, (1920, 1080)),
    ("mbg_23", build_mbg_23_ice_blue_prism_diamond, (1080, 1920)),
    ("mbg_24", build_mbg_24_warm_sunset_clouds, (1920, 1080)),
]


def _run_one(idx: int) -> tuple[str, str, float]:
    code, fn, _ = BUILDERS[idx]
    t0 = time.time()
    p = fn()
    return code, str(p), time.time() - t0


def verify_all() -> None:
    print("\n--- Verifying mbg_11..mbg_24 via ffprobe, null decode & seamless loop check ---")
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
        subprocess.check_call(
            [FFMPEG, "-v", "error", "-i", str(mp4), "-f", "null", "-"],
            stdout=subprocess.DEVNULL,
        )
        raw_frames = subprocess.check_output(
            [
                FFMPEG,
                "-v",
                "error",
                "-i",
                str(mp4),
                "-vf",
                f"select='eq(n,0)+eq(n,1)+eq(n,{NUM_FRAMES // 2})+eq(n,{NUM_FRAMES - 1})',scale=160:90",
                "-fps_mode",
                "vfr",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-",
            ]
        )
        arr = np.frombuffer(raw_frames, dtype=np.uint8).reshape(4, 90, 160, 3).astype(np.float32)
        step_mae = float(np.mean(np.abs(arr[0] - arr[1])))
        loop_mae = float(np.mean(np.abs(arr[0] - arr[3])))
        motion_mae = float(np.mean(np.abs(arr[0] - arr[2])))
        assert loop_mae <= max(4.5, step_mae * 1.50), (
            f"{mp4.name}: seam jump too large (loop={loop_mae:.2f} vs step={step_mae:.2f})"
        )
        assert motion_mae > 2.0, f"{mp4.name}: motion too static ({motion_mae:.2f})"
        kb = mp4.stat().st_size // 1024
        print(
            f"[OK] {mp4.name}: {exp_w}x{exp_h} {vs['pix_fmt']} 30fps {dur:.2f}s "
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
    print(f"\n[ALL DONE] 14 seamless 30fps motion backgrounds (mbg_11..24) verified in {time.time() - t_start:.1f}s.")


if __name__ == "__main__":
    main()
