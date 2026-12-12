#!/usr/bin/env python3
"""Render V6 Round-4 VFX pack:
- 16 new 60fps transitions (trans_57..trans_72, 8x 1920x1080 + 8x 1080x1920, 1.0-1.3s)
  ALL with bespoke stereo 48kHz 192k AAC procedural whoosh/impact SFX.
- 16 new 60fps VFX overlays (anim_57..anim_72, 8x 1920x1080 + 8x 1080x1920, 5.0s, pure black Screen/Add)
  PLUS 6 true Alpha-channel VP9 .webm (yuva420p) companions:
  anim_57 (GoldenGinkgo), anim_58 (KoiLightRibbons), anim_62 (DiamondStarGlints),
  anim_64 (ElectricShockRings), anim_66 (SnowGlobeCrystals), anim_68 (HoloGlobeWireframe).

Strict rules:
- Brand-new script; never touches earlier scripts or trans_01..56 / anim_01..56.
- Strictly ZERO people, ZERO fixed text/watermarks, ZERO vocals.
- Every MP4 encoded via /opt/homebrew/bin/ffmpeg with:
  -c:v libx264 -pix_fmt yuv420p -profile:v high -crf 18 -movflags +faststart
  (and -c:a aac -b:a 192k -ar 48000 on all 16 transitions).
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
from PIL import Image, ImageDraw

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_v3_vfx_and_transitions import (  # noqa: E402
    add_pil_bloom,
    close_ffmpeg,
    hsv_to_rgb_u8,
    make_tileable_fbm,
    open_ffmpeg_mp4_v3,
)
from build_v5_vfx_pack3 import (  # noqa: E402
    _run_transition_with_sfx,
    add_rgba_bloom,
    open_ffmpeg_webm_alpha_v5,
)
from build_video_transitions_and_anims import (  # noqa: E402
    ANIM_DIR,
    TRANS_DIR,
    ease_in_out_cubic,
    smoothstep,
    upscale_rgb,
)


# ==================== 16 NEW 60fps TRANSITIONS (trans_57..trans_72) ====================


def build_trans_57_liquid_chrome_ripple() -> str:
    """16:9 1920x1080 1.2s specular liquid mercury chrome wave ripple on black (Screen + water SFX)."""
    w, h, dur = 1920, 1080, 1.2
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)
    fbm = make_tileable_fbm(rw, rh, seed=571)

    out = TRANS_DIR / "trans_57_液态铬金金属水波转场_LiquidChromeRipple_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                env = math.sin(math.pi * t) ** 0.78
                peak = math.exp(-((t - 0.50) / 0.14) ** 2)
                wave = np.sin(rad * 14.0 - t * 18.0 + (fbm - 0.5) * 4.0)
                # Specular chrome reflection bands (sharp metallic highlights + subtle blue/gold iridescence)
                spec = (0.5 + 0.5 * wave) ** 3.2
                ring_env = np.exp(-(((rad - (0.1 + 2.3 * t)) / 0.65) ** 2))
                irid = 0.5 + 0.5 * np.sin(ang * 4.0 + rad * 5.0 - t * 10.0)
                core = np.exp(-((rad / (0.45 + 1.05 * peak)) ** 2)) * peak
                m = (spec * (0.45 + 0.95 * ring_env)) * env
                r = m * (0.85 + 0.25 * irid) + core * 0.94
                g = m * 0.96 + core * 0.98
                b = m * (1.12 - 0.15 * irid) + core * 1.06
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "water_ripple", 5701, render)


def build_trans_58_fire_ring_burst() -> str:
    """9:16 1080x1920 1.1s turbulent plasma fire ring bursting radially from center on black (Screen + impact SFX)."""
    w, h, dur = 1080, 1920, 1.1
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rw / 2.0)
    yn = (yy - rh / 2.0) / (rw / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    fbm = make_tileable_fbm(rw, rh, seed=582)

    out = TRANS_DIR / "trans_58_炽烈火环中心爆发转场_FireRingBurst_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.70
                peak = math.exp(-((t - 0.48) / 0.13) ** 2)
                r0 = -0.10 + 2.65 * p
                turb = (np.roll(fbm, int(-t * rh * 1.2), axis=0) - 0.5) * 0.42
                d = np.abs(rad + turb - r0)
                hot = np.exp(-((d / 0.09) ** 2))
                flame = np.exp(-((d / 0.30) ** 2))
                core = np.exp(-((rad / (0.35 + 1.05 * peak)) ** 2)) * peak
                r = (hot * 1.25 + flame * 1.15) * env + core * 1.15
                g = (hot * 0.96 + flame * 0.44) * env + core * 0.85
                b = (hot * 0.42 + flame * 0.08) * env + core * 0.42
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "whoosh_impact", 5802, render)


def build_trans_59_kaleido_spin_shatter() -> str:
    """16:9 1920x1080 1.2s spinning 8-fold kaleidoscopic crystal facet shatter on black (Screen + glass SFX)."""
    w, h, dur = 1920, 1080, 1.2
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)
    sec = math.pi / 4.0  # 8-fold crystal kaleidoscope

    out = TRANS_DIR / "trans_59_万花筒旋转晶面碎裂_KaleidoSpinShatter_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.78
                peak = math.exp(-((t - 0.50) / 0.13) ** 2)
                ar = ang + p * 3.1
                af = np.abs(((ar % sec) / sec) - 0.5) * 2.0
                # Fracturing outward radial rings
                r_exp = np.maximum(0.0, rad - p * 0.65)
                def shard(sh: float) -> np.ndarray:
                    f1 = np.abs(np.cos((r_exp + sh) * 9.0 - p * 8.0))
                    f2 = np.abs(np.sin((af + sh) * 7.0 + r_exp * 5.0))
                    edge = np.exp(-((f1 * f2) / 0.12) ** 1.3)
                    return edge * np.exp(-rad * 0.25)
                cf = peak * np.exp(-((rad / 0.95) ** 2))
                r = shard(0.08) * 1.15 * env + cf * 0.95
                g = shard(0.0) * 0.95 * env + cf * 0.88
                b = shard(-0.08) * 1.25 * env + cf * 1.02
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "glass_shatter", 5903, render)


def build_trans_60_film_gate_weave_flash() -> str:
    """16:9 1920x1080 1.0s cinema film gate weave jitter + warm tungsten burn flash on black (Screen + film SFX)."""
    w, h, dur = 1920, 1080, 1.0
    rw, rh = 640, 360
    rng = np.random.default_rng(6004)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    fbm = make_tileable_fbm(rw, rh, seed=604)

    out = TRANS_DIR / "trans_60_电影片门微颤闪白转场_FilmGateWeaveFlash_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                env = math.sin(math.pi * t) ** 0.72
                peak = math.exp(-((t - 0.50) / 0.14) ** 2)
                wx = float(rng.uniform(-0.035, 0.035)) * env
                wy = float(rng.uniform(-0.045, 0.045)) * env
                # Gate aperture frame lines jittering vertically & horizontally
                edge_x = np.exp(-(((xn - (0.04 + wx)) / 0.015) ** 2)) + np.exp(-(((xn - (0.96 + wx)) / 0.015) ** 2))
                edge_y = np.exp(-(((yn - (0.05 + wy)) / 0.020) ** 2)) + np.exp(-(((yn - (0.95 + wy)) / 0.020) ** 2))
                gate = np.clip(edge_x + edge_y, 0.0, 1.0)
                leak = np.exp(-(((xn - (0.2 + 0.6 * t)) / 0.45) ** 2)) * (0.55 + 0.55 * fbm) * env
                burn = peak * (0.78 + 0.35 * fbm)
                r = np.clip((gate * 0.95 + leak * 1.15) * env + burn * 1.25, 0, 1)
                g = np.clip((gate * 0.72 + leak * 0.68) * env + burn * 1.05, 0, 1)
                b = np.clip((gate * 0.38 + leak * 0.22) * env + burn * 0.78, 0, 1)
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "film_burn", 6004, render)


def build_trans_61_radial_shockwave_9x16() -> str:
    """9:16 1080x1920 1.1s double-ring chromatic shockwave ripple blasting outward on black (Screen + boom SFX)."""
    w, h, dur = 1080, 1920, 1.1
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rw / 2.0)
    yn = (yy - rh / 2.0) / (rw / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)

    out = TRANS_DIR / "trans_61_径向冲击波畸变光环_RadialShockwave_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.72
                peak = math.exp(-((t - 0.50) / 0.13) ** 2)
                r0 = p * 2.55
                rip = 0.04 * np.sin(ang * 12.0 + t * 14.0)
                # Chromatic dispersion across expanding wave crest
                ring_r = np.exp(-(((rad - (r0 + 0.08) + rip) / 0.10) ** 2))
                ring_g = np.exp(-(((rad - r0 + rip) / 0.09) ** 2))
                ring_b = np.exp(-(((rad - (r0 - 0.08) + rip) / 0.10) ** 2))
                inner = np.exp(-(((rad - r0 * 0.72) / 0.07) ** 2)) * 0.72
                core = np.exp(-((rad / (0.35 + 0.95 * peak)) ** 2)) * peak * 0.78
                rgb = np.stack(
                    [
                        (ring_r * 1.10 + inner * 0.45) * env + core * 0.85,
                        (ring_g * 1.05 + inner * 0.92) * env + core * 0.96,
                        (ring_b * 1.25 + inner * 1.15) * env + core * 1.08,
                    ],
                    axis=-1,
                )
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "whoosh_impact", 6105, render)


def build_trans_62_hexagon_tile_flip_matte() -> str:
    """16:9 1920x1080 1.2s honeycomb hexagon matrix tile flip Luma Matte (#000 -> #FFF + fold SFX)."""
    w, h, dur = 1920, 1080, 1.2
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)

    # Exact axial-rounded hexagon grid centers for honeycomb tiling
    s = 36.0  # hex radius
    dx = s * 1.5
    dy = s * math.sqrt(3.0)
    # Candidate grid A (even cols) and grid B (offset half step)
    col_a = np.round(xx / dx)
    row_a = np.round(yy / dy)
    cx_a = col_a * dx
    cy_a = row_a * dy + (col_a % 2) * (dy * 0.5)
    # Evaluate neighboring shifted row too for exact Voronoi hex cells
    cy_a2 = (row_a - 1) * dy + (col_a % 2) * (dy * 0.5)
    da1 = (xx - cx_a) ** 2 + (yy - cy_a) ** 2
    da2 = (xx - cx_a) ** 2 + (yy - cy_a2) ** 2
    use1 = da1 <= da2
    best_cx = cx_a
    best_cy = np.where(use1, cy_a, cy_a2)
    best_d = np.sqrt(np.minimum(da1, da2))
    # Hex order sweeps smoothly left->right + slight diagonal
    order = (best_cx / rw) * 0.62 + (best_cy / rh) * 0.24
    local_r = best_d / (s * 1.02)

    out = TRANS_DIR / "trans_62_几何六边形矩阵翻转遮罩_HexagonTileFlip_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                local_t = np.clip(t * 2.05 - order, 0.0, 1.0)
                local_t = local_t * local_t * (3.0 - 2.0 * local_t)
                val = 1.0 - smoothstep(local_t * 1.15 - 0.05, local_t * 1.15 + 0.05, local_r)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "paper_fold", 6206, render)


def build_trans_63_watercolor_bleed_matte() -> str:
    """9:16 1080x1920 1.3s organic multi-drop watercolor pigment bleed Luma Matte + brush SFX."""
    w, h, dur = 1080, 1920, 1.3
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    fbm1 = make_tileable_fbm(rw, rh, seed=631)
    fbm2 = make_tileable_fbm(rw, rh, seed=632)
    # 3 organic pigment blooms soaking into textured cold-press paper
    d1 = np.sqrt((xn - 0.30) ** 2 + ((yn - 0.28) * 1.6) ** 2)
    d2 = np.sqrt((xn - 0.72) ** 2 + ((yn - 0.54) * 1.6) ** 2)
    d3 = np.sqrt((xn - 0.38) ** 2 + ((yn - 0.78) * 1.6) ** 2)
    wc_map = np.minimum(d1, np.minimum(d2, d3)) * 0.55 + fbm1 * 0.35 + fbm2 * 0.25

    out = TRANS_DIR / "trans_63_水彩晕染扩散溶解遮罩_WatercolorBleed_LumaMatte_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                th = -0.10 + 1.50 * t
                val = 1.0 - smoothstep(th - 0.14, th + 0.14, wc_map)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "ink_brush", 6307, render)


def build_trans_64_pixel_sort_cascade() -> str:
    """16:9 1920x1080 1.1s generative vertical pixel-sort neon light cascade on black (Screen + sci-fi SFX)."""
    w, h, dur = 1920, 1080, 1.1
    rw, rh = 640, 360
    rng = np.random.default_rng(6408)
    n_cols = 80  # 8px wide sorted columns at rw=640
    col_delay = rng.uniform(0.0, 0.32, n_cols).astype(np.float32)
    col_len = rng.uniform(0.28, 0.78, n_cols).astype(np.float32)
    col_hue = rng.uniform(0.45, 0.92, n_cols).astype(np.float32)
    col_rgb = np.array([hsv_to_rgb_u8(float(ch), 0.85, 1.0) for ch in col_hue], dtype=np.float32) / 255.0
    yy = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]

    out = TRANS_DIR / "trans_64_数字像素瀑布排序擦除_PixelSortCascade_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                frame = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.72
                # Head sweeps vertically down each sorted column
                heads = -0.25 + (1.75) * np.clip((p * 1.32) - col_delay, 0.0, 1.0)
                dist = heads[None, :] - yy  # >0 above head
                streak = np.where((dist >= 0.0) & (dist <= col_len[None, :]), np.exp(-dist / (col_len[None, :] * 0.45)), 0.0)
                tip = np.exp(-((dist / 0.025) ** 2))
                c_frame = (streak[:, :, None] * col_rgb[None, :, :] + tip[:, :, None] * 0.85) * env
                # Expand 80 columns -> rw=640 cleanly
                frame = np.repeat(c_frame, rw // n_cols, axis=1)
            proc.stdin.write(upscale_rgb(frame, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "sci_fi_scan", 6408, render)


def build_trans_65_gold_bokeh_curtain_9x16() -> str:
    """9:16 1080x1920 1.3s lush champagne-gold bokeh curtain sweeping vertically on black (Screen + shimmer SFX)."""
    w, h, dur = 1080, 1920, 1.3
    rw, rh = 360, 640
    rng = np.random.default_rng(6509)
    n_b = 72
    bx0 = rng.uniform(10.0, rw - 10.0, n_b).astype(np.float32)
    by_off = rng.normal(0.0, 115.0, n_b).astype(np.float32)
    br = rng.uniform(18.0, 64.0, n_b).astype(np.float32)
    pal = np.array([[1.00, 0.82, 0.36], [1.00, 0.92, 0.62], [0.98, 0.68, 0.24], [1.00, 0.98, 0.85]], dtype=np.float32)
    cols = pal[rng.integers(0, len(pal), n_b)]

    out = TRANS_DIR / "trans_65_金色散景光斑幕帘横扫_GoldBokehCurtain_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                canvas = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.72
                front_y = -150.0 + (rh + 300.0) * p
                canvas = np.zeros((rh, rw, 3), dtype=np.float32)
                for k in range(n_b):
                    py = front_y + by_off[k]
                    px = bx0[k]
                    r = float(br[k])
                    if py < -r * 1.4 or py > rh + r * 1.4:
                        continue
                    pad = int(r * 1.35) + 2
                    ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
                    iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
                    if ix1 <= ix0 or iy1 <= iy0:
                        continue
                    gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
                    dn = np.sqrt((gx - px) ** 2 + (gy - py) ** 2) / r
                    disc = 1.0 - smoothstep(0.75, 1.12, dn)
                    rim = np.exp(-(((dn - 0.88) / 0.14) ** 2)) * 0.42
                    canvas[iy0:iy1, ix0:ix1] += ((disc * 0.55 + rim) * env * 0.70)[:, :, None] * cols[k]
            proc.stdin.write(upscale_rgb(canvas, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "shimmer_wind", 6509, render)


def build_trans_66_emerald_laser_slice() -> str:
    """16:9 1920x1080 1.0s twin emerald-jade diagonal laser blades slicing frame on black (Screen + laser SFX)."""
    w, h, dur = 1920, 1080, 1.0
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    d1_ax = xn * 0.76 + yn * 0.38
    d2_ax = xn * 0.76 - yn * 0.38

    out = TRANS_DIR / "trans_66_翡翠激光斜切光刃转场_EmeraldLaserSlice_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.72
                p1 = -0.25 + 1.65 * p
                p2 = 1.05 - 1.65 * p
                b1 = np.exp(-(((d1_ax - p1) / 0.032) ** 2))
                g1 = np.exp(-(((d1_ax - p1) / 0.16) ** 2))
                b2 = np.exp(-(((d2_ax - p2) / 0.032) ** 2))
                g2 = np.exp(-(((d2_ax - p2) / 0.16) ** 2))
                cross = g1 * g2 * 1.4
                r = (b1 * 0.65 + b2 * 0.65 + g1 * 0.12 + g2 * 0.12 + cross * 0.85) * env
                g = (b1 * 1.15 + b2 * 1.15 + g1 * 1.05 + g2 * 1.05 + cross * 1.15) * env
                b = (b1 * 0.92 + b2 * 0.92 + g1 * 0.68 + g2 * 0.68 + cross * 0.98) * env
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "sci_fi_scan", 6610, render)


def build_trans_67_wind_petal_wipe_9x16() -> str:
    """9:16 1080x1920 1.3s dense swirling rose-sakura petal wind gust sweeping across black (Screen + shimmer SFX)."""
    w, h, dur = 1080, 1920, 1.3
    rng = np.random.default_rng(6711)
    n_p = 185
    p_off = rng.normal(0.0, 280.0, n_p)
    py0 = rng.uniform(-100.0, h + 100.0, n_p)
    sz = rng.uniform(18.0, 48.0, n_p)
    spin = rng.uniform(-7.0, 7.0, n_p)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_p)
    pal = [(255, 185, 212), (255, 152, 194), (255, 224, 238), (252, 126, 178)]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_p)]
    petal = [(-1.0, 0.0), (-0.45, -0.52), (0.35, -0.58), (0.98, -0.22), (0.72, 0.0), (0.98, 0.22), (0.35, 0.58), (-0.45, 0.52)]

    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    gdiag = (gx / gw) * 0.72 + (gy / gh) * 0.38

    out = TRANS_DIR / "trans_67_微风花瓣横扫转场_WindPetalWipe_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                proc.stdin.write(black)
                continue
            p = ease_in_out_cubic(t)
            env = math.sin(math.pi * t) ** 0.72
            front_x = -340.0 + (w + 680.0) * p
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            for k in range(n_p):
                px = front_x + p_off[k]
                if px < -80 or px > w + 80:
                    continue
                py = (py0[k] + (px - w * 0.5) * 0.35 + math.sin(t * 9.0 + ph[k]) * 75.0) % (h + 160.0) - 80.0
                ang = spin[k] * t + ph[k]
                ca, sa = math.cos(ang), math.sin(ang)
                pitch = 0.38 + 0.62 * abs(math.cos(t * 7.0 + ph[k]))
                s = float(sz[k])
                pts = [(px + lx * s * ca - ly * s * pitch * sa, py + lx * s * sa + ly * s * pitch * ca) for lx, ly in petal]
                cr, cg, cb = cols[k]
                d.polygon(pts, fill=(cr, cg, cb, int(245 * env)))

            base_bytes = add_pil_bloom(img, radius=8.5, gain=0.72, scale=4)
            arr = np.frombuffer(base_bytes, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            fn = -0.20 + 1.50 * p
            veil = np.exp(-(((gdiag - fn) / 0.22) ** 2)) * env * 0.72
            glow = np.stack([veil * 1.05, veil * 0.62, veil * 0.80], axis=-1)
            glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())

    return _run_transition_with_sfx(out, w, h, dur, "shimmer_wind", 6711, render)


def build_trans_68_smoke_vortex_clear_matte() -> str:
    """16:9 1920x1080 1.3s swirling cyclonic smoke vortex reveal Luma Matte (#000 -> #FFF + smoke SFX)."""
    w, h, dur = 1920, 1080, 1.3
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)
    fbm = make_tileable_fbm(rw, rh, seed=681)

    out = TRANS_DIR / "trans_68_烟雾漩涡消散遮罩_SmokeVortexClear_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                spiral = 0.22 * np.sin(ang * 3.0 + rad * 3.6 - t * 9.0)
                vmap = rad * 0.52 + spiral + fbm * 0.42
                th = -0.22 + 1.85 * t
                val = 1.0 - smoothstep(th - 0.14, th + 0.14, vmap)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "smoke_swell", 6812, render)


def build_trans_69_double_exposure_flash_9x16() -> str:
    """9:16 1080x1920 1.1s dreamy warm-champagne & ice-blue double-exposure cross flash on black (Screen + aurora SFX)."""
    w, h, dur = 1080, 1920, 1.1
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    fbm = make_tileable_fbm(rw, rh, seed=691)

    out = TRANS_DIR / "trans_69_双重曝光柔和交叉闪切_DoubleExposureFlash_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                env = math.sin(math.pi * t) ** 0.90
                peak = math.exp(-((t - 0.50) / 0.16) ** 2)
                # Warm lobe sweeping up-right + cool lobe sweeping down-left crossing at center
                l1 = np.exp(-(((xn - (0.18 + 0.64 * t)) / 0.46) ** 2 + ((yn - (0.78 - 0.56 * t)) / 0.36) ** 2))
                l2 = np.exp(-(((xn - (0.82 - 0.64 * t)) / 0.46) ** 2 + ((yn - (0.22 + 0.56 * t)) / 0.36) ** 2))
                soft = 0.68 + 0.45 * fbm
                r = (l1 * 1.15 + l2 * 0.48) * soft * env + peak * 0.72
                g = (l1 * 0.88 + l2 * 0.82) * soft * env + peak * 0.74
                b = (l1 * 0.54 + l2 * 1.18) * soft * env + peak * 0.78
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "aurora_sweep", 6913, render)


def build_trans_70_cyber_circuit_wipe_matte() -> str:
    """16:9 1920x1080 1.2s PCB cyber circuit trace progression Luma Matte (#000 -> #FFF + sci-fi SFX)."""
    w, h, dur = 1920, 1080, 1.2
    rw, rh = 640, 360
    rng = np.random.default_rng(7014)
    # Build orthogonal PCB trace distance map across 24 horizontal lanes with vertical crossbars
    tmap = np.ones((rh, rw), dtype=np.float32) * 0.85
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    # Quantized stepped circuit cells (16x9 blocks with crisp circuit runner delays)
    bx = np.floor(xn * 20.0)
    by = np.floor(yn * 12.0)
    cell_delay = rng.uniform(0.0, 0.28, (12, 20)).astype(np.float32)
    cell_d = cell_delay[np.clip(by.astype(int), 0, 11), np.clip(bx.astype(int), 0, 19)]
    # Trace lines inside each cell illuminate ahead of cell fill
    lx = (xn * 20.0) % 1.0
    ly = (yn * 12.0) % 1.0
    is_trace = ((np.abs(lx - 0.5) < 0.14) | (np.abs(ly - 0.5) < 0.14)).astype(np.float32)
    tmap = xn * 0.52 + cell_d - is_trace * 0.16

    out = TRANS_DIR / "trans_70_赛博电路走线推进遮罩_CyberCircuitWipe_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                th = -0.22 + 1.24 * t
                val = 1.0 - smoothstep(th - 0.035, th + 0.035, tmap)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "sci_fi_scan", 7014, render)


def build_trans_71_frost_freeze_shatter_9x16() -> str:
    """9:16 1080x1920 1.2s ice frost freezing inward from borders then shattering on black (Screen + glass SFX)."""
    w, h, dur = 1080, 1920, 1.2
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = np.abs(xx - rw / 2.0) / (rw / 2.0)
    yn = np.abs(yy - rh / 2.0) / (rh / 2.0)
    edge_d = np.maximum(xn, yn)  # 1.0 at border, 0.0 at center
    fbm1 = make_tileable_fbm(rw, rh, seed=711)
    fbm2 = make_tileable_fbm(rw, rh, seed=712)
    # Crystalline frost dendrite map
    frost_map = (1.0 - edge_d) * 0.55 + fbm1 * 0.35 + np.abs(fbm2 - 0.5) * 0.45

    out = TRANS_DIR / "trans_71_冰霜结晶冻结碎裂转场_FrostFreezeShatter_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                peak = math.exp(-((t - 0.52) / 0.11) ** 2)
                if t < 0.52:
                    p = ease_in_out_cubic(t / 0.52)
                    ice = 1.0 - smoothstep(p * 1.15 - 0.08, p * 1.15 + 0.08, frost_map)
                    crystal_vein = np.exp(-(((frost_map - p * 1.15) / 0.06) ** 2))
                else:
                    # Shatter break-apart outward after peak
                    p = ease_in_out_cubic((t - 0.52) / 0.48)
                    ice = (1.0 - smoothstep((1.0 - p) * 1.15 - 0.06, (1.0 - p) * 1.15 + 0.06, fbm2 * 0.7 + edge_d * 0.45)) * (1.0 - p * 0.85)
                    crystal_vein = np.exp(-(((fbm2 - (1.0 - p)) / 0.05) ** 2)) * (1.0 - p)
                r = np.clip(ice * 0.72 + crystal_vein * 0.95 + peak * 0.85, 0, 1)
                g = np.clip(ice * 0.92 + crystal_vein * 1.00 + peak * 0.96, 0, 1)
                b = np.clip(ice * 1.15 + crystal_vein * 1.10 + peak * 1.05, 0, 1)
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "glass_shatter", 7115, render)


def build_trans_72_tv_channel_static_snap() -> str:
    """16:9 1920x1080 1.0s analog TV channel-switch snow burst & horizontal sync roll on black (Screen + VHS SFX)."""
    w, h, dur = 1920, 1080, 1.0
    rw, rh = 640, 360
    rng = np.random.default_rng(7216)
    scan = (np.arange(rh) % 2 == 0).astype(np.float32)[:, None, None]
    yy = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]

    out = TRANS_DIR / "trans_72_复古电视切台雪花闪断_TVChannelStaticSnap_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                frame = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                env = math.sin(math.pi * t) ** 0.55
                # Crisp analog TV salt-and-pepper snow
                sn = np.repeat(rng.uniform(0.0, 1.0, (rh, rw // 2)).astype(np.float32), 2, axis=1)
                # Dark rolling horizontal vertical-hold sync bar
                bar_y = (t * 2.4) % 1.0
                sync_cut = 1.0 - 0.85 * np.exp(-(((yy - bar_y) / 0.045) ** 2))
                snow_b = sn * env * sync_cut
                # Subtle vintage NTSC chroma interference flicker
                frame = np.stack(
                    [
                        np.roll(snow_b, 3, axis=1) * 0.96,
                        snow_b * 1.00,
                        np.roll(snow_b, -3, axis=1) * 1.04,
                    ],
                    axis=-1,
                )
                frame *= 1.0 - 0.24 * scan
            proc.stdin.write(upscale_rgb(frame, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "vhs_tear", 7216, render)


# ==================== 16 NEW 60fps VFX OVERLAYS (anim_57..anim_72 + 6 VP9 Alpha WebMs) ====================


def _ginkgo_leaf_pts() -> list[tuple[float, float]]:
    """Iconic fan-shaped notched autumn ginkgo biloba leaf silhouette centered at (0,0)."""
    pts = [(0.0, 1.05), (0.06, 0.45)]
    # Right fan arc from +55 deg to +6 deg
    for k in range(7):
        a = math.radians(52 - k * 7.5)
        pts.append((math.sin(a) * 0.95, 0.35 - math.cos(a) * 1.25))
    # Characteristic center cleft notch
    pts.append((0.0, -0.52))
    # Left fan arc from -6 deg to -55 deg
    for k in range(7):
        a = math.radians(-7 - k * 7.5)
        pts.append((math.sin(a) * 0.95, 0.35 - math.cos(a) * 1.25))
    pts.append((-0.06, 0.45))
    return pts


def build_anim_57_golden_ginkgo_alpha() -> str:
    """9:16 1080x1920 5s tumbling golden autumn ginkgo leaves (Screen MP4 + VP9 Alpha WebM #1)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(5757)
    leaf = _ginkgo_leaf_pts()

    wrap_w, wrap_h = w + 180.0, h + 180.0
    n_l = 58
    x0 = rng.uniform(0.0, wrap_w, n_l)
    y0 = rng.uniform(0.0, wrap_h, n_l)
    vy_cyc = rng.choice([1, 2], size=n_l, p=[0.65, 0.35])
    vx_cyc = rng.choice([-1, 0], size=n_l, p=[0.55, 0.45])
    sway = rng.uniform(35.0, 115.0, n_l)
    sway_c = rng.choice([1, 2], size=n_l)
    spin_c = rng.choice([-2, -1, 1, 2], size=n_l)
    tumb_c = rng.choice([1, 2, 3], size=n_l)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_l)
    sz = rng.uniform(22.0, 52.0, n_l)
    pal = [(255, 214, 52), (248, 184, 34), (255, 232, 102), (236, 152, 26)]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_l)]

    out_mp4 = ANIM_DIR / "anim_57_金秋银杏叶飘落舞动_GoldenGinkgo_9x16_5s.mp4"
    out_webm = ANIM_DIR / "anim_57_金秋银杏叶飘落舞动_透明通道_9x16_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        for k in range(n_l):
            px = (x0[k] + vx_cyc[k] * wrap_w * u + math.sin(2.0 * math.pi * sway_c[k] * u + ph[k]) * sway[k]) % wrap_w - 90.0
            py = (y0[k] + vy_cyc[k] * wrap_h * u) % wrap_h - 90.0
            ang = 2.0 * math.pi * spin_c[k] * u + ph[k]
            ca, sa = math.cos(ang), math.sin(ang)
            pitch = 0.36 + 0.64 * abs(math.cos(2.0 * math.pi * tumb_c[k] * u + ph[k]))
            s = float(sz[k])
            pts = [(px + lx * s * ca - ly * s * pitch * sa, py + lx * s * sa + ly * s * pitch * ca) for lx, ly in leaf]
            cr, cg, cb = cols[k]
            d.polygon(pts, fill=(cr, cg, cb, 240), outline=(255, 245, 178, 248))

        wb, mb = add_rgba_bloom(rgba, radius=7.0, gain=0.52, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_58_koi_light_ribbons_alpha() -> str:
    """16:9 1920x1080 5s glowing abstract koi-like silk light ribbons swimming in Lissajous orbit (Screen MP4 + VP9 Alpha WebM #2)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0

    out_mp4 = ANIM_DIR / "anim_58_流光锦鲤抽象光带游动_KoiLightRibbons_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_58_流光锦鲤抽象光带游动_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    def koi_pos(phase: float, rx: float, ry: float) -> tuple[float, float]:
        # Graceful figure-8 yin-yang swim orbit
        return cx + math.sin(phase) * rx, cy + math.sin(phase * 2.0) * ry * 0.65 + math.cos(phase) * ry * 0.42

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")

        # Twin luminous silk koi ribbons (vermilion-gold & celadon-cyan-white)
        for ph_off, rx, ry, c_head, c_tail in [
            (0.0, 620.0, 320.0, (255, 224, 138), (255, 76, 42)),
            (math.pi, 580.0, 300.0, (230, 255, 252), (56, 212, 255)),
        ]:
            head_ph = 2.0 * math.pi * u + ph_off
            steps = 56
            pts = []
            for s in range(steps):
                frac = s / (steps - 1)  # 0 at head, 1 at tail tip
                p = head_ph - frac * 1.65
                bx, by = koi_pos(p, rx, ry)
                # Sinuous tail wiggle increases toward tail
                wig = math.sin(frac * 10.0 - u * 12.0 * math.pi) * (24.0 * frac)
                pts.append((bx, by + wig))

            for s in range(steps - 1):
                frac = s / (steps - 1)
                w_seg = max(2, int((1.0 - frac) * 34 * (0.45 + 0.55 * math.sin(math.pi * min(1.0, frac * 3.5)))))
                cr = int(c_head[0] * (1 - frac) + c_tail[0] * frac)
                cg = int(c_head[1] * (1 - frac) + c_tail[1] * frac)
                cb = int(c_head[2] * (1 - frac) + c_tail[2] * frac)
                alp = int(245 * ((1.0 - frac) ** 1.15))
                d.line((pts[s], pts[s + 1]), fill=(cr, cg, cb, alp), width=w_seg)
            # Glowing bright silk head & twin trailing whisker wisps
            hx, hy = pts[0]
            d.ellipse((hx - 20, hy - 20, hx + 20, hy + 20), fill=(255, 252, 240, 252))

        wb, mb = add_rgba_bloom(rgba, radius=11.0, gain=0.86, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_59_god_rays_dust_motes() -> str:
    """16:9 1920x1080 5s warm volumetric diagonal god-rays + drifting sunlit dust motes on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(5959)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    dx = xx / rw + 0.14
    dy = yy / rh + 0.20
    ang = np.arctan2(dy, dx)
    atten = np.exp(-np.sqrt(dx * dx + dy * dy) * 1.12)

    n_m = 135
    mx0 = rng.uniform(0, rw, n_m).astype(np.float32)
    my0 = rng.uniform(0, rh, n_m).astype(np.float32)
    mr = rng.choice([1.6, 2.6, 4.4, 7.8], size=n_m, p=[0.42, 0.30, 0.18, 0.10]).astype(np.float32)
    mph = rng.uniform(0, 2 * math.pi, n_m).astype(np.float32)

    out = ANIM_DIR / "anim_59_丁达尔体积光与浮游微尘_GodRaysDustMotes_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        ph = 2.0 * math.pi * u
        rays = (
            0.52 * (0.5 + 0.5 * np.sin(ang * 16.0 + ph)) ** 3.2
            + 0.42 * (0.5 + 0.5 * np.sin(ang * 27.0 - ph + 1.1)) ** 3.6
            + 0.28 * (0.5 + 0.5 * np.cos(ang * 10.0 + ph)) ** 2.4
        )
        val = rays * atten * (0.76 + 0.24 * math.sin(ph)) * 0.85
        canvas = np.stack([val * 1.08, val * 0.86, val * 0.48], axis=-1)

        for k in range(n_m):
            px = (mx0[k] + math.sin(ph + mph[k]) * 26.0 + rw * 0.18 * u) % rw
            py = (my0[k] + math.cos(ph + mph[k]) * 18.0 + rh * 0.12 * u) % rh
            r = float(mr[k])
            tw = 0.50 + 0.50 * math.sin(2.0 * ph + mph[k])
            pad = int(r * 2.5) + 2
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            gval = np.exp(-(((gx - px) ** 2 + (gy - py) ** 2) / (r * r)) * 1.55) * tw * 0.95
            canvas[iy0:iy1, ix0:ix1] += gval[:, :, None] * np.array([1.15, 0.98, 0.72], dtype=np.float32)

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_60_cyber_matrix_bars() -> str:
    """9:16 1080x1920 5s abstract glyphless cyber matrix light-bar & dot rain streams on black (Screen, ZERO text)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(6060)

    n_cols = 42
    col_x = np.linspace(30.0, w - 30.0, n_cols)
    wrap_h = h + 480.0
    y0 = rng.uniform(0.0, wrap_h, n_cols)
    vy_cyc = rng.choice([1, 2, 3], size=n_cols, p=[0.42, 0.42, 0.16])
    n_segs = rng.integers(8, 18, n_cols)
    is_cyan = rng.random(n_cols) < 0.55

    out = ANIM_DIR / "anim_60_赛博无字霓虹光柱雨流_CyberMatrixBars_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        for c in range(n_cols):
            cx = float(col_x[c])
            head_y = (y0[c] + vy_cyc[c] * wrap_h * u) % wrap_h - 140.0
            ns = int(n_segs[c])
            base_col = (0, 245, 228) if is_cyan[c] else (42, 255, 138)
            for s in range(ns):
                sy = head_y - s * 28.0
                if sy < -40 or sy > h + 40:
                    continue
                frac = 1.0 - s / ns
                alp = int(245 * (frac ** 1.4))
                if s == 0:
                    d.rounded_rectangle((cx - 5, sy - 10, cx + 5, sy + 10), radius=4, fill=(230, 255, 252, 255))
                elif (s + c) % 3 == 0:
                    d.ellipse((cx - 4, sy - 4, cx + 4, sy + 4), fill=(base_col[0], base_col[1], base_col[2], alp))
                else:
                    bh = 10 + ((s * 7 + c * 3) % 10)
                    d.rounded_rectangle((cx - 3, sy - bh * 0.5, cx + 3, sy + bh * 0.5), radius=2, fill=(base_col[0], base_col[1], base_col[2], alp))
        proc.stdin.write(add_pil_bloom(img, radius=8.5, gain=0.80, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_61_candle_flicker_bokeh() -> str:
    """9:16 1080x1920 5s cozy warm flickering candlelight glow & amber bokeh orbs on black (Screen, seamless)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    rng = np.random.default_rng(6161)

    n_b = 34
    bx0 = rng.uniform(20, rw - 20, n_b).astype(np.float32)
    by0 = rng.uniform(40, rh - 20, n_b).astype(np.float32)
    br = rng.uniform(16, 62, n_b).astype(np.float32)
    ph = rng.uniform(0, 2 * math.pi, n_b).astype(np.float32)
    fc = rng.choice([2, 3, 4], size=n_b).astype(np.float32)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = ANIM_DIR / "anim_61_温暖烛火摇曳散景光晕_CandleFlickerBokeh_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        ph_g = 2.0 * math.pi * u
        flick = 0.78 + 0.14 * math.sin(ph_g * 5.0) + 0.08 * math.cos(ph_g * 9.0 + 0.7)
        # Warm lower candlelight ambiance bloom gently dancing
        cx_l = 0.5 + 0.05 * math.sin(ph_g * 3.0)
        amb = np.exp(-(((xn - cx_l) / 0.58) ** 2 + ((yn - 0.88) / 0.48) ** 2)) * 0.55 * flick
        canvas = np.stack([amb * 1.15, amb * 0.56, amb * 0.14], axis=-1)

        for k in range(n_b):
            px = bx0[k] + math.sin(ph_g + ph[k]) * 12.0
            py = by0[k] + math.cos(ph_g + ph[k] * 1.2) * 18.0
            fl = 0.58 + 0.42 * math.sin(ph_g * fc[k] + ph[k])
            r = float(br[k]) * (0.90 + 0.14 * fl)
            pad = int(r * 1.45) + 2
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            dn = np.sqrt((gx - px) ** 2 + (gy - py) ** 2) / r
            disc = 1.0 - smoothstep(0.72, 1.15, dn)
            rim = np.exp(-(((dn - 0.86) / 0.15) ** 2)) * 0.34
            val = (disc * 0.65 + rim) * 0.38 * fl * flick
            canvas[iy0:iy1, ix0:ix1] += val[:, :, None] * np.array([1.08, 0.66, 0.22], dtype=np.float32)

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_62_diamond_star_glints_alpha() -> str:
    """9:16 1080x1920 5s sparkling luxury 4-point & 8-point diamond star glints (Screen MP4 + VP9 Alpha WebM #3)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(6262)

    n_g = 64
    gx = rng.uniform(55.0, w - 55.0, n_g)
    gy = rng.uniform(65.0, h - 65.0, n_g)
    sz = rng.uniform(22.0, 86.0, n_g)
    cyc = rng.choice([1, 2, 3], size=n_g, p=[0.35, 0.45, 0.20])
    ph = rng.uniform(0.0, 2.0 * math.pi, n_g)
    rot0 = rng.uniform(0.0, math.pi / 4.0, n_g)
    pal = [(255, 255, 255), (215, 245, 255), (255, 244, 205), (242, 224, 255)]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_g)]

    out_mp4 = ANIM_DIR / "anim_62_璀璨钻石星芒闪烁叠加_DiamondStarGlints_9x16_5s.mp4"
    out_webm = ANIM_DIR / "anim_62_璀璨钻石星芒闪烁叠加_透明通道_9x16_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    def draw_diamond_star(d: ImageDraw.ImageDraw, px: float, py: float, s: float, ang: float, col: tuple, alp: int) -> None:
        # Sharp tapered 4-point diamond flare + secondary 45-deg prism rays
        for scale_r, a_off, width_f in [(1.0, 0.0, 0.13), (0.58, math.pi / 4.0, 0.10)]:
            L = s * scale_r
            hw = max(2.2, L * width_f)
            for k in range(2):
                a = ang + a_off + k * (math.pi / 2.0)
                ca, sa = math.cos(a), math.sin(a)
                tx, ty = -sa, ca
                pts = [(px + ca * L, py + sa * L), (px + tx * hw, py + ty * hw), (px - ca * L, py - sa * L), (px - tx * hw, py - ty * hw)]
                d.polygon(pts, fill=(col[0], col[1], col[2], alp))
        cr = max(3.5, s * 0.14)
        d.ellipse((px - cr, py - cr, px + cr, py + cr), fill=(255, 255, 255, alp))

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        for k in range(n_g):
            # Crisp sparkle flash pulse (short glittering peaks)
            flash = (0.5 + 0.5 * math.sin(2.0 * math.pi * cyc[k] * u + ph[k])) ** 3.4
            if flash < 0.06:
                continue
            s = float(sz[k]) * (0.35 + 0.85 * flash)
            ang = rot0[k] + u * math.pi * 0.5 * (1 if k % 2 == 0 else -1)
            draw_diamond_star(d, float(gx[k]), float(gy[k]), s, ang, cols[k], int(255 * flash))

        wb, mb = add_rgba_bloom(rgba, radius=9.0, gain=0.82, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_63_mystical_smoke_tendrils() -> str:
    """9:16 1080x1920 5s silky curling incense smoke tendrils rising organically on black (Screen, seamless)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, 1.0 - yy / rh  # yn=0 at bottom, 1 at top
    fbm1 = make_tileable_fbm(rw, rh, seed=6310)
    fbm2 = make_tileable_fbm(rw, rh, seed=6320)

    out = ANIM_DIR / "anim_63_空灵青烟袅袅上升叠加_MysticalSmokeTendrils_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        ph = 2.0 * math.pi * u
        t1 = np.roll(fbm1, int(-u * rh * 2), axis=0)
        t2 = np.roll(fbm2, int(-u * rh), axis=0)
        # 3 intertwined curling incense smoke ribbons widening as they rise
        smoke = np.zeros((rh, rw), dtype=np.float32)
        for cx_b, freq, ph_o, wid in [(0.34, 4.2, 0.0, 0.08), (0.52, 3.6, 2.1, 0.10), (0.68, 4.8, 4.2, 0.08)]:
            center = cx_b + 0.14 * np.sin(yn * freq + ph + ph_o) * (0.3 + yn) + (t1 - 0.5) * 0.16
            w_cur = wid * (0.55 + 1.85 * yn)
            ribbon = np.exp(-(((xn - center) / w_cur) ** 2))
            smoke += ribbon * (0.45 + 0.75 * t2)
        vfade = smoothstep(0.0, 0.15, yn) * (1.0 - smoothstep(0.68, 0.98, yn))
        val = np.clip(smoke * vfade * 0.62, 0.0, 1.0)
        rgb = np.stack([val * 0.82, val * 0.94, val * 1.02], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_64_electric_shock_rings_alpha() -> str:
    """16:9 1920x1080 5s expanding crackling electric plasma shockwave rings (Screen MP4 + VP9 Alpha WebM #4)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0

    out_mp4 = ANIM_DIR / "anim_64_高压电流脉冲扩散光环_ElectricShockRings_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_64_高压电流脉冲扩散光环_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rng = np.random.default_rng(64000 + i // 2)
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")

        # 3 staggered jagged lightning shockwave rings expanding smoothly outward
        for k in range(3):
            wp = (u * 2.0 + k / 3.0) % 1.0
            rad = 60.0 + wp * 520.0
            fade = min(1.0, wp * 8.0) * min(1.0, ((1.0 - wp) * 1.65) ** 0.95)
            alp = int(255 * fade)
            if alp < 8:
                continue
            n_seg = 72
            pts = []
            for s in range(n_seg):
                a = 2.0 * math.pi * s / n_seg
                jit = float(rng.uniform(-22.0, 22.0)) * (0.4 + 0.6 * fade)
                pts.append((cx + math.cos(a) * (rad + jit), cy + math.sin(a) * (rad + jit)))
            pts.append(pts[0])
            col = (0, 232, 255, alp) if k % 2 == 0 else (175, 78, 255, alp)
            d.line(pts, fill=col, width=12, joint="curve")
            d.line(pts, fill=(240, 253, 255, alp), width=5, joint="curve")

        wb, mb = add_rgba_bloom(rgba, radius=10.5, gain=0.88, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_65_ink_drop_bloom_9x16() -> str:
    """9:16 1080x1920 5s slow-motion poetic ink drop radially blooming with organic tendrils on pure black (Screen/Matte)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rw / 2.0)
    yn = (yy - rh / 2.0) / (rw / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)
    fbm1 = make_tileable_fbm(rw, rh, seed=651)
    fbm2 = make_tileable_fbm(rw, rh, seed=652)
    ink = rad * 0.56 + fbm1 * 0.34 + fbm2 * 0.22 + 0.08 * np.sin(ang * 7.0 + fbm1 * 5.0)

    out = ANIM_DIR / "anim_65_水墨滴落纸面晕染扩散_InkDropBloom_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = i / (frames - 1)
        p = ease_in_out_cubic(t)
        th = 0.05 + 1.55 * p
        val = 1.0 - smoothstep(th - 0.10, th + 0.10, ink)
        # Subtle delicate water-bleed feathery outer halo around expanding ink rim
        rim = np.exp(-(((ink - th) / 0.12) ** 2)) * 0.35
        out_v = np.clip(val + rim, 0.0, 1.0)
        proc.stdin.write(upscale_rgb(np.repeat(out_v[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_66_snow_globe_crystals_alpha() -> str:
    """16:9 1920x1080 5s gentle swirling snow-globe crystal snowflakes & glitter (Screen MP4 + VP9 Alpha WebM #5)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(6666)

    wrap_w, wrap_h = w + 160.0, h + 160.0
    n_c = 110
    x0 = rng.uniform(0.0, wrap_w, n_c)
    y0 = rng.uniform(0.0, wrap_h, n_c)
    vy_cyc = rng.choice([1, 2], size=n_c, p=[0.74, 0.26])
    sway = rng.uniform(28.0, 95.0, n_c)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_c)
    sz = rng.uniform(5.0, 26.0, n_c)
    is_star = rng.random(n_c) < 0.38

    out_mp4 = ANIM_DIR / "anim_66_水晶雪花球浪漫细雪_SnowGlobeCrystals_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_66_水晶雪花球浪漫细雪_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        for k in range(n_c):
            px = (x0[k] + math.sin(2.0 * math.pi * u + ph[k]) * sway[k]) % wrap_w - 80.0
            py = (y0[k] + vy_cyc[k] * wrap_h * u) % wrap_h - 80.0
            tw = 0.55 + 0.45 * math.sin(4.0 * math.pi * u + ph[k])
            s = float(sz[k])
            alp = int(240 * tw)
            if is_star[k] and s > 10.0:
                rot = 2.0 * math.pi * u * (1 if k % 2 == 0 else -1) + ph[k]
                for sp in range(6):
                    a = rot + sp * (math.pi / 3.0)
                    d.line((px, py, px + math.cos(a) * s, py + math.sin(a) * s), fill=(224, 244, 255, alp), width=2)
                d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 255, 255, alp))
            else:
                r = max(2.5, s * 0.48)
                d.ellipse((px - r, py - r, px + r, py + r), fill=(235, 248, 255, int(alp * 0.90)))

        wb, mb = add_rgba_bloom(rgba, radius=7.0, gain=0.65, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_67_neon_heartbeat_wave() -> str:
    """16:9 1920x1080 5s glowing neon cyan/rose ECG heartbeat oscilloscope wave on black (Screen, ZERO text, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    cy = h * 0.50

    out = ANIM_DIR / "anim_67_霓虹心电图律动示波线_NeonHeartbeatWave_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    def ecg_y(phase: float) -> float:
        # Authentic P-QRS-T heartbeat waveform in [0, 1)
        p = phase % 1.0
        v = 0.0
        v += 0.14 * math.exp(-(((p - 0.18) / 0.032) ** 2))    # P wave
        v -= 0.16 * math.exp(-(((p - 0.31) / 0.014) ** 2))    # Q dip
        v += 1.00 * math.exp(-(((p - 0.34) / 0.015) ** 2))    # R sharp spike
        v -= 0.34 * math.exp(-(((p - 0.37) / 0.016) ** 2))    # S dip
        v += 0.24 * math.exp(-(((p - 0.54) / 0.048) ** 2))    # T recovery wave
        return cy - v * 285.0

    n_pts = 320
    xs = np.linspace(0.0, float(w), n_pts)

    for i in range(frames):
        u = i / frames
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # Subtle faint horizontal oscilloscope grid lines
        for gy_off in (-280, -140, 0, 140, 280):
            d.line((0, cy + gy_off, w, cy + gy_off), fill=(0, 145, 185, 32), width=2)

        # Sweeping bright tracer head moves smoothly across screen twice in 5s
        head_x = ((u * 2.0) % 1.0) * w
        # 4 full heartbeat cycles span screen width -> continuous scrolling + sweeping phosphor trail
        pts = [(float(x), ecg_y(float(x) / w * 3.0)) for x in xs]
        for k in range(n_pts - 1):
            x0, y0 = pts[k]
            x1, y1 = pts[k + 1]
            # Phosphor persistence decays smoothly behind head_x (wrapping around screen)
            dist = (head_x - x0) % w
            decay = math.exp(-dist / (w * 0.42))
            if decay < 0.04:
                continue
            # Spike peaks shift neon rose-magenta, baseline stays electric cyan
            spike_m = min(1.0, abs(y0 - cy) / 220.0)
            cr = int(20 + 235 * spike_m)
            cg = int(242 * (1.0 - 0.65 * spike_m))
            cb = int(255 - 55 * spike_m)
            alp = int(255 * decay)
            d.line((x0, y0, x1, y1), fill=(cr, cg, cb, alp), width=5)

        # Glowing phosphor beam head orb
        hy = ecg_y(head_x / w * 3.0)
        d.ellipse((head_x - 12, hy - 12, head_x + 12, hy + 12), fill=(255, 255, 255, 255))

        proc.stdin.write(add_pil_bloom(img, radius=10.5, gain=0.88, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_68_holo_globe_wireframe_alpha() -> str:
    """16:9 1920x1080 5s 3D rotating holographic wireframe globe (Screen MP4 + VP9 Alpha WebM #6, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0
    R = 345.0
    tilt = math.radians(21.0)
    ct, st = math.cos(tilt), math.sin(tilt)

    out_mp4 = ANIM_DIR / "anim_68_全息科技地球线框旋转_HoloGlobeWireframe_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_68_全息科技地球线框旋转_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    def proj(x: float, y: float, z: float) -> tuple[float, float, float]:
        # Tilt around X axis then weak perspective projection
        y1 = y * ct - z * st
        z1 = y * st + z * ct
        persp = 1550.0 / (1550.0 - z1)
        return cx + x * persp, cy + y1 * persp, z1

    for i in range(frames):
        u = i / frames
        rot = 2.0 * math.pi * u  # 1 exact seamless revolution in 5s
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")

        # Outer holographic rim ring + tilted orbital ring
        d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(0, 232, 255, 195), width=4)

        # 12 Longitude meridian rings rotating smoothly
        for m in range(12):
            lon = rot + m * (math.pi / 6.0)
            cl, sl = math.cos(lon), math.sin(lon)
            pts_f, pts_b = [], []
            for s in range(49):
                lat = -math.pi / 2.0 + math.pi * (s / 48.0)
                x = R * math.cos(lat) * cl
                y = R * math.sin(lat)
                z = R * math.cos(lat) * sl
                px, py, pz = proj(x, y, z)
                if pz >= 0:
                    pts_f.append((px, py))
                else:
                    pts_b.append((px, py))
            if len(pts_b) >= 2:
                d.line(pts_b, fill=(0, 165, 225, 78), width=2)
            if len(pts_f) >= 2:
                d.line(pts_f, fill=(52, 245, 255, 225), width=3)

        # 7 Latitude parallel circles
        for lat_deg in (-60, -40, -20, 0, 20, 40, 60):
            lat = math.radians(lat_deg)
            rr = R * math.cos(lat)
            yy = R * math.sin(lat)
            prev = None
            for s in range(65):
                lon = rot + 2.0 * math.pi * (s / 64.0)
                px, py, pz = proj(rr * math.cos(lon), yy, rr * math.sin(lon))
                if prev is not None:
                    is_eq = lat_deg == 0
                    alp = (235 if is_eq else 185) if pz >= 0 else (95 if is_eq else 65)
                    col = (145, 252, 255, alp) if is_eq else (0, 224, 255, alp)
                    d.line((prev, (px, py)), fill=col, width=4 if (is_eq and pz >= 0) else 2)
                prev = (px, py)

        # Tilted outer satellite orbit ring + orbiting glowing node
        orb_r = R * 1.32
        prev_o = None
        for s in range(73):
            oa = 2.0 * math.pi * (s / 72.0)
            px, py, pz = proj(orb_r * math.cos(oa), orb_r * 0.24 * math.sin(oa), orb_r * math.sin(oa))
            if prev_o is not None:
                d.line((prev_o, (px, py)), fill=(165, 92, 255, 195 if pz >= 0 else 72), width=3 if pz >= 0 else 2)
            prev_o = (px, py)
        sat_a = -2.0 * math.pi * u * 2.0
        sx, sy, _ = proj(orb_r * math.cos(sat_a), orb_r * 0.24 * math.sin(sat_a), orb_r * math.sin(sat_a))
        d.ellipse((sx - 10, sy - 10, sx + 10, sy + 10), fill=(255, 245, 255, 255))

        wb, mb = add_rgba_bloom(rgba, radius=9.5, gain=0.80, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_69_floating_soap_bubbles() -> str:
    """9:16 1080x1920 5s iridescent pastel rainbow floating bubbles rising gently on black (Screen, seamless)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(6969)

    wrap_w, wrap_h = w + 180.0, h + 220.0
    n_b = 54
    x0 = rng.uniform(0.0, wrap_w, n_b)
    y0 = rng.uniform(0.0, wrap_h, n_b)
    vy_cyc = rng.choice([1, 2], size=n_b, p=[0.74, 0.26])
    sway = rng.uniform(22.0, 75.0, n_b)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_b)
    rad = rng.uniform(18.0, 72.0, n_b)
    hue0 = rng.uniform(0.0, 1.0, n_b)

    out = ANIM_DIR / "anim_69_七彩霓虹轻盈光泡泡_FloatingSoapBubbles_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(n_b):
            px = (x0[k] + math.sin(2.0 * math.pi * u + ph[k]) * sway[k]) % wrap_w - 90.0
            py = (y0[k] - vy_cyc[k] * wrap_h * u) % wrap_h - 110.0
            r = float(rad[k])
            h1 = (hue0[k] + u) % 1.0
            h2 = (h1 + 0.35) % 1.0
            c1 = hsv_to_rgb_u8(h1, 0.72, 1.0)
            c2 = hsv_to_rgb_u8(h2, 0.75, 1.0)
            # Soft glassy interior tint
            d.ellipse((px - r, py - r, px + r, py + r), fill=(c1[0], c1[1], c1[2], 32))
            # Iridescent dual-color soap-film rim arcs
            d.arc((px - r, py - r, px + r, py + r), start=20, end=210, fill=(c1[0], c1[1], c1[2], 220), width=max(2, int(r * 0.08)))
            d.arc((px - r, py - r, px + r, py + r), start=200, end=380, fill=(c2[0], c2[1], c2[2], 220), width=max(2, int(r * 0.08)))
            # Crisp curved catchlight highlight
            sr = max(3.5, r * 0.22)
            d.ellipse((px - r * 0.38 - sr, py - r * 0.38 - sr * 0.7, px - r * 0.38 + sr, py - r * 0.38 + sr * 0.7), fill=(255, 255, 255, 240))
        proc.stdin.write(add_pil_bloom(img, radius=8.5, gain=0.72, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_70_gold_calligraphy_aura() -> str:
    """9:16 1080x1920 5s abstract swooping golden brushwork energy ribbons & gold dust aura on black (Screen, ZERO text)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0
    rng = np.random.default_rng(7070)

    n_sp = 84
    sp_a = rng.uniform(0.0, 2.0 * math.pi, n_sp)
    sp_r = rng.uniform(260.0, 490.0, n_sp)
    sp_y = rng.uniform(-720.0, 720.0, n_sp)
    sp_sz = rng.uniform(2.5, 7.5, n_sp)
    sp_ph = rng.uniform(0.0, 2.0 * math.pi, n_sp)

    out = ANIM_DIR / "anim_70_古风暗金流沙笔韵气场_GoldCalligraphyAura_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        ph = 2.0 * math.pi * u
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # 3 sweeping abstract calligraphic gold-ink brush aura ribbons spiraling gently around vertical frame
        for r_idx, (rx, ry, p_off, col_a, col_b) in enumerate(
            [
                (410.0, 680.0, 0.0, (255, 224, 118), (218, 134, 24)),
                (350.0, 560.0, 2.1, (255, 244, 185), (242, 168, 42)),
                (445.0, 740.0, 4.2, (248, 192, 66), (186, 98, 18)),
            ]
        ):
            steps = 64
            pts = []
            for s in range(steps):
                f = s / (steps - 1)
                a = ph + p_off - f * 2.4
                px = cx + math.cos(a) * rx * (0.85 + 0.15 * math.sin(a * 2.0))
                py = cy + math.sin(a) * ry * (0.90 + 0.10 * math.cos(a * 3.0))
                pts.append((px, py))
            for s in range(steps - 1):
                f = s / (steps - 1)
                taper = math.sin(math.pi * f) ** 1.1
                wid = max(2, int(22 * taper))
                cr = int(col_a[0] * (1 - f) + col_b[0] * f)
                cg = int(col_a[1] * (1 - f) + col_b[1] * f)
                cb = int(col_a[2] * (1 - f) + col_b[2] * f)
                d.line((pts[s], pts[s + 1]), fill=(cr, cg, cb, int(235 * taper)), width=wid)

        # Floating gold-leaf dust motes orbiting gently
        for k in range(n_sp):
            a = sp_a[k] + ph
            px = cx + math.cos(a) * sp_r[k]
            py = cy + sp_y[k] + math.sin(ph + sp_ph[k]) * 55.0
            r = float(sp_sz[k])
            tw = 0.45 + 0.55 * math.sin(3.0 * ph + sp_ph[k])
            d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 224, 128, int(235 * tw)))

        proc.stdin.write(add_pil_bloom(img, radius=10.5, gain=0.84, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_71_glitch_rgb_scan_bursts() -> str:
    """16:9 1920x1080 5s rhythmic cyberpunk RGB scanline glitch pulses on black (Screen, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(7171)
    scan = (np.arange(rh) % 3 == 0).astype(np.float32)[:, None, None]

    out = ANIM_DIR / "anim_71_赛博故障RGB扫描线脉冲_GlitchRGBScanBursts_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        # Rhythmic burst cadence (5 crisp glitch bursts across 5s + subtle baseline scanline pulse)
        burst = max(0.0, math.sin(10.0 * math.pi * u)) ** 2.2
        frame = np.zeros((rh, rw, 3), dtype=np.float32)
        # Subtle rolling horizontal cyber scanline always present so frame is never dead-blank
        sy = int((u * 3.0 * rh) % rh)
        frame[max(0, sy - 2) : min(rh, sy + 2), :, :] += np.array([0.08, 0.55, 0.68], dtype=np.float32)

        n_bars = int(4 + 18 * burst)
        for _ in range(n_bars):
            y0 = int(rng.integers(0, rh - 4))
            bh = int(rng.integers(2, max(5, int(22 * (0.3 + burst)))))
            x0 = int(rng.integers(0, rw // 2))
            bw = int(rng.integers(rw // 5, rw))
            x1, y1 = min(rw, x0 + bw), min(rh, y0 + bh)
            pick = int(rng.integers(0, 3))
            col = [
                np.array([0.05, 0.95, 1.00], dtype=np.float32),
                np.array([1.00, 0.14, 0.78], dtype=np.float32),
                np.array([0.92, 0.96, 1.00], dtype=np.float32),
            ][pick]
            frame[y0:y1, x0:x1] = np.maximum(frame[y0:y1, x0:x1], col * (0.28 + 0.72 * burst))

        shift = int(4 + 18 * burst)
        frame[:, :, 0] = np.roll(frame[:, :, 0], shift, axis=1)
        frame[:, :, 2] = np.roll(frame[:, :, 2], -shift, axis=1)
        frame *= 1.0 - 0.24 * scan
        proc.stdin.write(upscale_rgb(frame, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_72_anamorphic_flare_sweep() -> str:
    """16:9 1920x1080 5s dramatic Hollywood blue-cyan & warm-gold sweeping anamorphic lens flare on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = ANIM_DIR / "anim_72_电影宽幅变形炫光横扫_AnamorphicFlareSweep_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        ph = 2.0 * math.pi * (i / frames)
        # Dual sweeping optical flare points gliding gracefully across cinema frame
        lx = 0.50 + 0.36 * math.sin(ph)
        ly = 0.42 + 0.16 * math.cos(ph)
        streak_main = np.exp(-(((yn - ly) / 0.018) ** 2)) * np.exp(-(((xn - lx) / 0.72) ** 2))
        streak_wide = np.exp(-(((yn - ly) / 0.065) ** 2)) * np.exp(-(((xn - lx) / 0.90) ** 2)) * 0.42
        core = np.exp(-(((xn - lx) / 0.075) ** 2 + ((yn - ly) / 0.13) ** 2))

        # Mirror-axis optical lens ghost orbs
        gx1, gy1 = 1.0 - lx, 1.0 - ly
        ghost1 = np.exp(-(((xn - gx1) / 0.095) ** 2 + ((yn - gy1) / 0.17) ** 2)) * 0.48
        gx2, gy2 = 0.5 + (0.5 - lx) * 0.52, 0.5 + (0.5 - ly) * 0.52
        ghost2 = np.exp(-(((xn - gx2) / 0.055) ** 2 + ((yn - gy2) / 0.10) ** 2)) * 0.44

        r = core * 1.18 + streak_main * 0.35 + streak_wide * 0.25 + ghost1 * 1.05 + ghost2 * 0.32
        g = core * 0.98 + streak_main * 0.85 + streak_wide * 0.65 + ghost1 * 0.72 + ghost2 * 0.88
        b = core * 0.88 + streak_main * 1.25 + streak_wide * 1.15 + ghost1 * 0.38 + ghost2 * 1.18
        proc.stdin.write(upscale_rgb(np.stack([r, g, b], axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


TASKS: dict[str, Callable[[], str]] = {
    "trans_57": build_trans_57_liquid_chrome_ripple,
    "trans_58": build_trans_58_fire_ring_burst,
    "trans_59": build_trans_59_kaleido_spin_shatter,
    "trans_60": build_trans_60_film_gate_weave_flash,
    "trans_61": build_trans_61_radial_shockwave_9x16,
    "trans_62": build_trans_62_hexagon_tile_flip_matte,
    "trans_63": build_trans_63_watercolor_bleed_matte,
    "trans_64": build_trans_64_pixel_sort_cascade,
    "trans_65": build_trans_65_gold_bokeh_curtain_9x16,
    "trans_66": build_trans_66_emerald_laser_slice,
    "trans_67": build_trans_67_wind_petal_wipe_9x16,
    "trans_68": build_trans_68_smoke_vortex_clear_matte,
    "trans_69": build_trans_69_double_exposure_flash_9x16,
    "trans_70": build_trans_70_cyber_circuit_wipe_matte,
    "trans_71": build_trans_71_frost_freeze_shatter_9x16,
    "trans_72": build_trans_72_tv_channel_static_snap,
    "anim_57": build_anim_57_golden_ginkgo_alpha,
    "anim_58": build_anim_58_koi_light_ribbons_alpha,
    "anim_59": build_anim_59_god_rays_dust_motes,
    "anim_60": build_anim_60_cyber_matrix_bars,
    "anim_61": build_anim_61_candle_flicker_bokeh,
    "anim_62": build_anim_62_diamond_star_glints_alpha,
    "anim_63": build_anim_63_mystical_smoke_tendrils,
    "anim_64": build_anim_64_electric_shock_rings_alpha,
    "anim_65": build_anim_65_ink_drop_bloom_9x16,
    "anim_66": build_anim_66_snow_globe_crystals_alpha,
    "anim_67": build_anim_67_neon_heartbeat_wave,
    "anim_68": build_anim_68_holo_globe_wireframe_alpha,
    "anim_69": build_anim_69_floating_soap_bubbles,
    "anim_70": build_anim_70_gold_calligraphy_aura,
    "anim_71": build_anim_71_glitch_rgb_scan_bursts,
    "anim_72": build_anim_72_anamorphic_flare_sweep,
}


def _run_task(key: str) -> tuple[str, str, float]:
    t0 = time.perf_counter()
    fname = TASKS[key]()
    return key, fname, time.perf_counter() - t0


def main() -> int:
    parser = argparse.ArgumentParser(description="Render V6 Round-4 transitions (trans_57..72) & animations (anim_57..72 + 6 Alpha WebMs).")
    parser.add_argument("--workers", type=int, default=6, help="Parallel worker processes (default: 6)")
    parser.add_argument("--only", nargs="*", default=None, help="Optional subset of task keys")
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

    print(f"[OK] Rendered {len(selected)} V6 Round-4 tasks (32 MP4s + 6 VP9 Alpha WebMs when full) in {time.perf_counter() - t_start:.1f}s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
