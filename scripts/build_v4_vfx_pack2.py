#!/usr/bin/env python3
"""Render V4 Round-2 60fps transitions (trans_29..trans_40) and universal VFX animations (anim_29..anim_40).

Strict rules:
- Brand-new script; does NOT modify earlier scripts or trans_01..28 / anim_01..28.
- Pure visual VFX: ZERO people, ZERO fixed text/watermarks, ZERO vocals.
- Every MP4 encoded via /opt/homebrew/bin/ffmpeg with:
  -c:v libx264 -pix_fmt yuv420p -profile:v high -crf 18 -movflags +faststart
  (and -c:a aac -b:a 192k -ar 48000 if audio attached).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import math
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
    make_tileable_fbm,
    open_ffmpeg_mp4_v3,
)
from build_video_transitions_and_anims import (  # noqa: E402
    ANIM_DIR,
    SFX_DIR,
    TRANS_DIR,
    draw_vector_heart,
    ease_in_out_cubic,
    smoothstep,
    upscale_rgb,
)


# ==================== 12 NEW 1080p 60fps VIDEO TRANSITIONS (trans_29..trans_40) ====================


def build_trans_29_vert_blinds_matte() -> str:
    """12 staggered vertical blind strips sweeping open Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    frames = int(fps * dur)
    xx = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    n_slats = 12
    slat_idx = np.floor(xx * n_slats)
    slat_local = (xx * n_slats) - slat_idx

    out = TRANS_DIR / "trans_29_竖向百叶条擦除遮罩_VertBlinds_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            local_t = np.clip(t * 1.55 - (slat_idx / n_slats) * 0.52, 0.0, 1.0)
            local_t = local_t * local_t * (3.0 - 2.0 * local_t)
            v1d = 1.0 - smoothstep(local_t - 0.025, local_t + 0.025, slat_local)
            val = np.repeat(v1d, rh, axis=0)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_30_starburst_matte() -> str:
    """Rotating 8-pointed starburst radial expansion Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)

    out = TRANS_DIR / "trans_30_八角星芒展开遮罩_Starburst_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            rot = t * 0.85
            # Razor-sharp 8-pointed starburst polygon contour modulating normalized radius
            tri = 1.0 - np.abs(((4.0 * (ang - rot) / math.pi) % 1.0) - 0.5) * 2.0
            star_shape = 0.40 + 0.60 * (tri ** 1.35)
            eff_r = rad / np.maximum(star_shape, 0.12)
            cur_r = -0.05 + 4.80 * t
            val = 1.0 - smoothstep(cur_r - 0.06, cur_r + 0.06, eff_r)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_31_bokeh_flash() -> str:
    """Dreamy optical bokeh discs swelling into a warm-champagne flash on black (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 1.1
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(3101)

    n_b = 58
    bx0 = rng.uniform(0.05 * rw, 0.95 * rw, n_b).astype(np.float32)
    by0 = rng.uniform(0.05 * rh, 0.95 * rh, n_b).astype(np.float32)
    vx = rng.uniform(-75.0, 75.0, n_b).astype(np.float32)
    vy = rng.uniform(-45.0, 45.0, n_b).astype(np.float32)
    br = rng.uniform(16.0, 58.0, n_b).astype(np.float32)
    pal = np.array(
        [
            [1.00, 0.84, 0.50],  # Champagne gold
            [1.00, 0.64, 0.72],  # Rose blush
            [0.52, 0.90, 1.00],  # Dreamy cyan
            [1.00, 0.96, 0.86],  # Warm ivory
            [0.95, 0.72, 1.00],  # Soft violet
        ],
        dtype=np.float32,
    )
    cols = pal[rng.integers(0, len(pal), n_b)]

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    g_rad = np.sqrt(((xx - rw / 2.0) / (rh / 2.0)) ** 2 + ((yy - rh / 2.0) / (rh / 2.0)) ** 2)

    out = TRANS_DIR / "trans_31_镜头焦外散景闪切_BokehFlash_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_17_仙侠法术灵力绽放风铃_MagicShimmer.wav",
        audio_delay_ms=10,
    )

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            canvas = np.zeros((rh, rw, 3), dtype=np.float32)
        else:
            env = math.sin(math.pi * t) ** 0.78
            peak = math.exp(-((t - 0.50) / 0.14) ** 2)
            canvas = np.zeros((rh, rw, 3), dtype=np.float32)
            scale = 0.55 + 0.95 * peak
            for k in range(n_b):
                px = bx0[k] + vx[k] * (t - 0.5)
                py = by0[k] + vy[k] * (t - 0.5)
                r = float(br[k]) * scale
                pad = int(r * 1.4) + 2
                ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
                iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
                if ix1 <= ix0 or iy1 <= iy0:
                    continue
                gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
                dn = np.sqrt((gx - px) ** 2 + (gy - py) ** 2) / max(r, 1.0)
                disc = 1.0 - smoothstep(0.75, 1.12, dn)
                rim = np.exp(-(((dn - 0.90) / 0.14) ** 2)) * 0.42
                val = (disc * 0.58 + rim) * env * 0.65
                canvas[iy0:iy1, ix0:ix1] += val[:, :, None] * cols[k][None, None, :]

            # Soft Gaussian golden-white optical bloom peaking at midpoint
            bloom = np.exp(-((g_rad / (0.65 + 1.10 * peak)) ** 2)) * peak
            canvas += np.stack([bloom * 0.98, bloom * 0.90, bloom * 0.78], axis=-1)

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_32_vert_glitch_tear() -> str:
    """Cyberpunk vertical RGB column glitch tear & ripple burst on black (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 1.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(3202)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    yn = yy / rh
    scan_v = (np.arange(rw) % 4 == 0).astype(np.float32)[None, :, None]

    out = TRANS_DIR / "trans_32_故障垂直撕裂波纹_VertGlitchTear_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_07_数字故障电流_GlitchZap.wav",
        audio_delay_ms=50,
    )

    for i in range(frames):
        t = i / (frames - 1)
        frame = np.zeros((rh, rw, 3), dtype=np.float32)
        if 2 <= i <= frames - 3:
            env = math.sin(math.pi * t) ** 0.70
            # Vertical glitch tear strips
            n_cols = int(10 + 34 * env)
            for _ in range(n_cols):
                x0 = int(rng.integers(0, rw - 6))
                cw = int(rng.integers(3, max(7, int(30 * env))))
                y0 = int(rng.integers(0, rh // 2))
                ch = int(rng.integers(rh // 3, rh))
                x1, y1 = min(rw, x0 + cw), min(rh, y0 + ch)
                pick = int(rng.integers(0, 4))
                if pick == 0:
                    col = np.array([0.06, 0.95, 1.00], dtype=np.float32)
                elif pick == 1:
                    col = np.array([1.00, 0.14, 0.78], dtype=np.float32)
                elif pick == 2:
                    col = np.array([0.96, 0.98, 1.00], dtype=np.float32)
                else:
                    col = np.array([0.45, 0.30, 1.00], dtype=np.float32)
                frame[y0:y1, x0:x1] = np.maximum(frame[y0:y1, x0:x1], col * env)

            # Vertical RGB chromatic slip & ripple modulation
            vshift = int(10 + 28 * env)
            frame[:, :, 0] = np.roll(frame[:, :, 0], vshift, axis=0)
            frame[:, :, 2] = np.roll(frame[:, :, 2], -vshift, axis=0)
            ripple = 0.78 + 0.22 * np.sin(yn * 36.0 + t * 28.0)
            frame *= ripple[:, :, None]

            # Vertical center energy flash line at midpoint
            flash = math.exp(-((t - 0.50) / 0.10) ** 2)
            v_bar = np.exp(-(((xx / rw - 0.5) / (0.14 + 0.45 * flash)) ** 2)) * flash
            frame += v_bar[:, :, None] * np.array([0.75, 0.95, 1.05], dtype=np.float32)
            frame *= 1.0 - 0.18 * scan_v

        proc.stdin.write(upscale_rgb(frame, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_33_soft_mist_fade_matte() -> str:
    """Ethereal ultra-feathered soft mist veil rolling bottom-to-top Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.3
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    yn = 1.0 - yy / rh
    fbm1 = make_tileable_fbm(rw, rh, seed=331)
    fbm2 = make_tileable_fbm(rw, rh, seed=332)
    mist_map = yn * 0.52 + fbm1 * 0.30 + fbm2 * 0.24

    out = TRANS_DIR / "trans_33_柔光白雾渐隐擦除_SoftMistFade_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            th = -0.26 + 1.62 * t
            val = 1.0 - smoothstep(th - 0.26, th + 0.26, mist_map)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_34_radial_diamond_matte() -> str:
    """Crisp concentric diamond rhombus radiating outward from center Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.1
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = np.abs(xx - rw / 2.0) / (rw / 2.0)
    yn = np.abs(yy - rh / 2.0) / (rh / 2.0)
    diamond = xn + yn  # 0 at center, 2.0 at screen corners

    out = TRANS_DIR / "trans_34_菱形中心放射扩张_RadialDiamond_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            d_cur = -0.05 + 2.22 * t
            inner = 1.0 - smoothstep(d_cur - 0.04, d_cur + 0.04, diamond)
            lead = 1.0 - smoothstep(d_cur + 0.14 - 0.04, d_cur + 0.14 + 0.04, diamond)
            # Crisp double-step architectural bevel expansion (monotonic 0->1)
            val = 0.72 * inner + 0.28 * lead
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_35_electric_arc_sweep() -> str:
    """Crackling neon cyan/violet plasma lightning arcs sweeping across frame on black (Screen)."""
    w, h, fps, dur = 1920, 1080, 60, 1.1
    frames = int(fps * dur)
    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    gxn = gx / gw

    out = TRANS_DIR / "trans_35_霓虹电流弧光横扫_ElectricArcSweep_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_07_数字故障电流_GlitchZap.wav",
        audio_delay_ms=20,
    )
    black_bytes = bytes(w * h * 3)

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            proc.stdin.write(black_bytes)
            continue

        p = ease_in_out_cubic(t)
        env = math.sin(math.pi * t) ** 0.70
        front_x = -120.0 + (w + 240.0) * p
        rng = np.random.default_rng(35000 + i // 2)

        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # 4 intertwined jagged high-voltage vertical plasma arcs along the sweeping front
        for arc_k, (col_out, col_in, spread) in enumerate(
            [
                ((38, 178, 255), (235, 252, 255), 115.0),
                ((165, 62, 255), (240, 225, 255), 160.0),
                ((0, 245, 255), (255, 255, 255), 75.0),
                ((255, 72, 215), (255, 232, 250), 195.0),
            ]
        ):
            segs = 24
            pts = []
            for s in range(segs + 1):
                py = h * (s / segs)
                px = front_x + float(rng.uniform(-spread, spread)) * env
                pts.append((px, py))
                # Occasional horizontal fork discharge
                if 2 < s < segs - 2 and rng.random() < 0.32:
                    bx = px + float(rng.uniform(-240, 240))
                    by = py + float(rng.uniform(-110, 110))
                    mx = (px + bx) * 0.5 + float(rng.uniform(-45, 45))
                    my = (py + by) * 0.5 + float(rng.uniform(-45, 45))
                    d.line([(px, py), (mx, my), (bx, by)], fill=(col_out[0], col_out[1], col_out[2], int(210 * env)), width=5)
                    d.line([(px, py), (mx, my), (bx, by)], fill=(255, 255, 255, int(235 * env)), width=2)
            d.line(pts, fill=(col_out[0], col_out[1], col_out[2], int(230 * env)), width=14 if arc_k == 2 else 9)
            d.line(pts, fill=(col_in[0], col_in[1], col_in[2], int(255 * env)), width=5 if arc_k == 2 else 3)

        base_bytes = add_pil_bloom(img, radius=11.0, gain=0.90, scale=4)
        # Soft electric plasma curtain glow hugging the sweeping front
        arr = np.frombuffer(base_bytes, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
        fn = front_x / w
        curtain = np.exp(-(((gxn - fn) / 0.14) ** 2)) * env
        glow_f = np.stack([curtain * 0.35, curtain * 0.80, curtain * 1.15], axis=-1)
        glow_u8 = np.clip(glow_f * 255.0, 0, 255).astype(np.uint8)
        glow_up = np.asarray(Image.fromarray(glow_u8, mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
        out_arr = np.clip(arr + glow_up, 0, 255).astype(np.uint8)
        proc.stdin.write(out_arr.tobytes())

    close_ffmpeg(proc, out)
    return out.name


def build_trans_36_warm_film_overexpose() -> str:
    """Analog cinema film overexposure crimson-orange burn blooming to warm white on black (Screen)."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    fbm = make_tileable_fbm(rw, rh, seed=361)

    out = TRANS_DIR / "trans_36_胶片过曝暖橙灼烧_WarmFilmOverexpose_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_02_快速挥动转场_FastWhoosh.wav",
        audio_delay_ms=60,
    )

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            rgb = np.zeros((rh, rw, 3), dtype=np.float32)
        else:
            env = math.sin(math.pi * t) ** 0.90
            peak = math.exp(-((t - 0.50) / 0.16) ** 2)
            # Organic edge flare creeping from top-right & bottom-left + film emulsion grain
            f1 = np.exp(-(((xn - (0.85 - 0.45 * t)) / (0.38 + 0.35 * peak)) ** 2 + ((yn - (0.20 + 0.35 * t)) / (0.42 + 0.35 * peak)) ** 2))
            f2 = np.exp(-(((xn - (0.15 + 0.45 * t)) / (0.34 + 0.35 * peak)) ** 2 + ((yn - (0.82 - 0.32 * t)) / (0.42 + 0.35 * peak)) ** 2))
            organic = (f1 * 0.95 + f2 * 0.85) * (0.65 + 0.55 * fbm)
            exposure = organic * env + peak * (0.72 + 0.38 * fbm)

            # Film characteristic S-curve overexposure: deep crimson -> blazing orange -> hot golden white
            r = np.clip(exposure * 1.48, 0.0, 1.0)
            g = np.clip((exposure - 0.16) * 1.18, 0.0, 1.0)
            b = np.clip((exposure - 0.46) * 1.25, 0.0, 1.0)
            rgb = np.stack([r, g, b], axis=-1)

        proc.stdin.write(upscale_rgb(rgb, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_37_quad_steps_matte() -> str:
    """Sleek 4-quadrant split-screen staircase reveal Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    hx, hy = rw // 2, rh // 2

    out = TRANS_DIR / "trans_37_分屏四格阶梯展开_QuadSteps_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            val = np.zeros((rh, rw), dtype=np.float32)
            # 4 quadrants unfold in rhythmic staircase order: TL (left->right), TR (top->bottom), BL (bottom->top), BR (right->left)
            quads = [
                (0, hy, 0, hx, 0.00, 0.52, "lr"),
                (0, hy, hx, rw, 0.16, 0.68, "tb"),
                (hy, rh, 0, hx, 0.32, 0.84, "bt"),
                (hy, rh, hx, rw, 0.48, 1.00, "rl"),
            ]
            for y0, y1, x0, x1, t0, t1, mode in quads:
                p = ease_in_out_cubic((t - t0) / (t1 - t0))
                if p <= 0.0:
                    continue
                if p >= 1.0:
                    val[y0:y1, x0:x1] = 1.0
                    continue
                sub_x = (xx[y0:y1, x0:x1] - x0) / max(1, x1 - x0)
                sub_y = (yy[y0:y1, x0:x1] - y0) / max(1, y1 - y0)
                coord = {"lr": sub_x, "rl": 1.0 - sub_x, "tb": sub_y, "bt": 1.0 - sub_y}[mode]
                val[y0:y1, x0:x1] = 1.0 - smoothstep(p - 0.025, p + 0.025, coord)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_38_gold_dust_sweep() -> str:
    """Swirling dark-gold particle hurricane sweeping across screen on black (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 1.3
    frames = int(fps * dur)
    rng = np.random.default_rng(3808)

    n_p = 320
    # Each particle rides along a swirling golden tornado ribbon sweeping left -> right
    px_off = rng.normal(0.0, 260.0, n_p)
    py_base = rng.uniform(40.0, h - 40.0, n_p)
    swirl_a = rng.uniform(55.0, 210.0, n_p)
    swirl_f = rng.uniform(3.5, 9.0, n_p)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_p)
    rad = rng.choice([2.5, 4.0, 6.5, 11.0, 18.0], size=n_p, p=[0.35, 0.30, 0.19, 0.11, 0.05])
    warmth = rng.uniform(0.0, 1.0, n_p)

    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    gxn, gyn = gx / gw, gy / gh
    g_fbm = make_tileable_fbm(gw, gh, seed=388)

    out = TRANS_DIR / "trans_38_暗金粒子飓风横扫_GoldDustSweep_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_11_柔顺低频空气滑过_SoftAirSwoosh.wav",
        audio_delay_ms=20,
    )
    black_bytes = bytes(w * h * 3)

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            proc.stdin.write(black_bytes)
            continue

        p = ease_in_out_cubic(t)
        env = math.sin(math.pi * t) ** 0.72
        front_x = -340.0 + (w + 680.0) * p

        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        for k in range(n_p):
            px = front_x + px_off[k]
            if px < -40 or px > w + 40:
                continue
            py = (py_base[k] + math.sin(t * swirl_f[k] + ph[k]) * swirl_a[k]) % h
            r = float(rad[k])
            tw = 0.55 + 0.45 * math.sin(t * 16.0 + ph[k])
            alp = int(np.clip(255.0 * env * tw, 0, 255))
            # Dark-gold -> molten-amber -> champagne sparkle palette
            cg = int(152 + 88 * warmth[k])
            cb = int(32 + 125 * (warmth[k] ** 2))
            d.ellipse((px - r, py - r, px + r, py + r), fill=(255, cg, cb, alp))
            # Speed streak trail behind particle
            if r <= 7.0:
                d.line((px - r * 7.5, py + r * 0.8, px, py), fill=(255, cg, cb, int(alp * 0.65)), width=max(1, int(r * 0.6)))

        base_bytes = add_pil_bloom(img, radius=9.5, gain=0.86, scale=4)
        # Soft trailing golden stardust cloud ribbon
        arr = np.frombuffer(base_bytes, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
        fn = front_x / w
        ribbon_y = 0.5 + 0.16 * np.sin(gxn * 5.0 - t * 6.0)
        cloud = np.exp(-(((gxn - fn) / 0.22) ** 2)) * (0.45 + 0.55 * np.exp(-(((gyn - ribbon_y) / 0.42) ** 2)))
        tex = np.roll(g_fbm, int(t * gw * 1.5), axis=1)
        dust = cloud * (0.45 + 0.85 * tex) * env
        glow_f = np.stack([dust * 1.10, dust * 0.72, dust * 0.22], axis=-1)
        glow_u8 = np.clip(glow_f * 255.0, 0, 255).astype(np.uint8)
        glow_up = np.asarray(Image.fromarray(glow_u8, mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
        out_arr = np.clip(arr + glow_up, 0, 255).astype(np.uint8)
        proc.stdin.write(out_arr.tobytes())

    close_ffmpeg(proc, out)
    return out.name


def build_trans_39_sine_wave_wipe_matte() -> str:
    """Fluid undulating harmonic sine-wave curve wipe Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = TRANS_DIR / "trans_39_波浪正弦曲线擦除_SineWaveWipe_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            wave = (
                0.095 * np.sin(yn * math.pi * 3.0 + t * 9.0)
                + 0.045 * np.sin(yn * math.pi * 6.0 - t * 13.0)
            ) * math.sin(math.pi * t)
            front = -0.14 + 1.28 * t
            val = 1.0 - smoothstep(front - 0.032, front + 0.032, xn + wave)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_trans_40_radar_sweep_flash() -> str:
    """High-energy 360° rotating white-cyan radar searchlight flash on black (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 1.1
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = (np.arctan2(yn, xn) + 2.0 * math.pi) % (2.0 * math.pi)

    out = TRANS_DIR / "trans_40_高能白光雷达横扫_RadarSweepFlash_1080p60.mp4"
    proc = open_ffmpeg_mp4_v3(
        out,
        w,
        h,
        fps,
        audio_path=SFX_DIR / "sfx_18_科幻全息界面展开启动_SciFiHudOpen.wav",
        audio_delay_ms=10,
    )

    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            rgb = np.zeros((rh, rw, 3), dtype=np.float32)
        else:
            p = ease_in_out_cubic(t)
            env = math.sin(math.pi * t) ** 0.72
            peak = math.exp(-((t - 0.50) / 0.14) ** 2)
            sweep_a = (p * 2.0 * math.pi - math.pi / 2.0) % (2.0 * math.pi)
            delta = (sweep_a - ang) % (2.0 * math.pi)

            # Razor-bright leading searchlight beam + sweeping trailing wake
            beam = np.exp(-((delta / 0.14) ** 2)) * 1.15
            wake = np.exp(-(delta / 1.05)) * (delta < 2.8) * 0.72
            # Expanding concentric radar pulse rings
            rings = (
                np.exp(-(((rad - (0.3 + 1.8 * p)) / 0.045) ** 2))
                + np.exp(-(((rad - (0.1 + 1.3 * p)) / 0.035) ** 2)) * 0.75
            )
            core_flash = np.exp(-((rad / (0.40 + 1.15 * peak)) ** 2)) * peak

            r = (beam * 0.92 + wake * 0.48 + rings * 0.52) * env + core_flash * 0.96
            g = (beam * 1.02 + wake * 0.88 + rings * 0.96) * env + core_flash * 0.98
            b = (beam * 1.12 + wake * 1.10 + rings * 1.15) * env + core_flash * 1.04
            rgb = np.stack([r, g, b], axis=-1)

        proc.stdin.write(upscale_rgb(rgb, w, h))

    close_ffmpeg(proc, out)
    return out.name


# ==================== 12 NEW 60fps UNIVERSAL ANIMATIONS (anim_29..anim_40, Pure Black Screen Blend) ====================


def build_anim_29_fireflies() -> str:
    """9:16 1080x1920 5s glowing golden forest fireflies drifting & pulsing on black (Screen, seamless loop)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    rng = np.random.default_rng(2929)

    n_f = 78
    cx0 = rng.uniform(24.0, rw - 24.0, n_f).astype(np.float32)
    cy0 = rng.uniform(24.0, rh - 24.0, n_f).astype(np.float32)
    ax = rng.uniform(12.0, 42.0, n_f).astype(np.float32)
    ay = rng.uniform(16.0, 54.0, n_f).astype(np.float32)
    fx = rng.choice([1, 2], size=n_f).astype(np.float32)
    fy = rng.choice([1, 2], size=n_f).astype(np.float32)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_f).astype(np.float32)
    blink_cyc = rng.choice([1, 2, 3], size=n_f, p=[0.45, 0.40, 0.15]).astype(np.float32)
    rad = rng.choice([2.2, 3.6, 5.8, 10.5], size=n_f, p=[0.38, 0.34, 0.20, 0.08]).astype(np.float32)
    hue_t = rng.uniform(0.0, 1.0, n_f).astype(np.float32)

    out = ANIM_DIR / "anim_29_漂浮金色萤火虫森林光点_Fireflies_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        canvas = np.zeros((rh, rw, 3), dtype=np.float32)
        for k in range(n_f):
            px = cx0[k] + math.sin(2.0 * math.pi * fx[k] * u + ph[k]) * ax[k]
            py = cy0[k] + math.cos(2.0 * math.pi * fy[k] * u + ph[k] * 1.4) * ay[k]
            # Organic bioluminescent firefly pulse (gentle dark phase -> warm glowing peak)
            pulse = (0.5 + 0.5 * math.sin(2.0 * math.pi * blink_cyc[k] * u + ph[k])) ** 2.1
            amp = 0.18 + 0.92 * pulse
            r = float(rad[k])
            pad = int(r * 3.8) + 3
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            d2 = ((gx - px) ** 2 + (gy - py) ** 2) / (r * r)
            core = np.exp(-d2 * 2.2) * amp
            halo = np.exp(-d2 * 0.32) * amp * 0.38
            # Warm golden-amber to soft chartreuse firefly glow
            col_halo = np.array([1.0, 0.78 + 0.18 * hue_t[k], 0.18 + 0.16 * hue_t[k]], dtype=np.float32)
            col_core = np.array([1.0, 0.98, 0.82], dtype=np.float32)
            canvas[iy0:iy1, ix0:ix1] += core[:, :, None] * col_core + halo[:, :, None] * col_halo

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_30_dust_motes() -> str:
    """16:9 1920x1080 5s delicate floating sunlit dust motes on black (Screen, seamless loop)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(3030)

    n_m = 210
    x0 = rng.uniform(0.0, rw, n_m).astype(np.float32)
    y0 = rng.uniform(0.0, rh, n_m).astype(np.float32)
    vx_cyc = rng.choice([0, 1], size=n_m, p=[0.45, 0.55]).astype(np.float32)
    vy_cyc = rng.choice([-1, 0, 1], size=n_m, p=[0.35, 0.45, 0.20]).astype(np.float32)
    sway_a = rng.uniform(8.0, 32.0, n_m).astype(np.float32)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_m).astype(np.float32)
    rad = rng.choice([1.8, 2.8, 4.6, 8.2, 14.5], size=n_m, p=[0.36, 0.30, 0.18, 0.10, 0.06]).astype(np.float32)
    bright = rng.uniform(0.65, 1.15, n_m).astype(np.float32)

    out = ANIM_DIR / "anim_30_微尘浮游阳光粒子_DustMotes_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        canvas = np.zeros((rh, rw, 3), dtype=np.float32)
        for k in range(n_m):
            px = (x0[k] + vx_cyc[k] * rw * 0.25 * math.sin(2.0 * math.pi * u + ph[k]) + math.cos(2.0 * math.pi * u + ph[k]) * sway_a[k]) % rw
            py = (y0[k] + vy_cyc[k] * rh * 0.20 * math.cos(2.0 * math.pi * u + ph[k]) + math.sin(4.0 * math.pi * u + ph[k]) * (sway_a[k] * 0.4)) % rh
            r = float(rad[k])
            glint = 0.52 + 0.48 * (0.5 + 0.5 * math.sin(4.0 * math.pi * u + ph[k] * 2.1))
            amp = float(bright[k]) * glint * (0.45 if r > 6.5 else 1.15)
            pad = int(r * 2.8) + 2
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            d2 = ((gx - px) ** 2 + (gy - py) ** 2) / (r * r)
            gval = np.exp(-d2 * 1.45) * amp
            col = np.array([1.05, 0.95, 0.78], dtype=np.float32)
            canvas[iy0:iy1, ix0:ix1] += gval[:, :, None] * col

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_31_frost_sparkles() -> str:
    """9:16 1080x1920 5s crystalline ice-blue frost snowflakes & 6-point crystal star sparkles on black (Screen)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(3131)

    wrap_w, wrap_h = w + 160.0, h + 160.0
    n_c = 68
    x0 = rng.uniform(0.0, wrap_w, n_c)
    y0 = rng.uniform(0.0, wrap_h, n_c)
    vy_cyc = rng.choice([0, 1], size=n_c, p=[0.42, 0.58])
    sway = rng.uniform(16.0, 58.0, n_c)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_c)
    sz = rng.uniform(14.0, 44.0, n_c)
    tw_cyc = rng.choice([2, 3, 4], size=n_c)
    is_crystal = rng.random(n_c) < 0.45

    out = ANIM_DIR / "anim_31_冰晶寒霜星芒闪烁_FrostSparkles_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        for k in range(n_c):
            px = (x0[k] + math.sin(2.0 * math.pi * u + ph[k]) * sway[k]) % wrap_w - 80.0
            py = (y0[k] + vy_cyc[k] * wrap_h * u + math.cos(2.0 * math.pi * u + ph[k]) * 24.0) % wrap_h - 80.0
            tw = 0.25 + 0.75 * ((0.5 + 0.5 * math.sin(2.0 * math.pi * tw_cyc[k] * u + ph[k])) ** 1.6)
            s = float(sz[k]) * (0.85 + 0.22 * tw)
            rot = 2.0 * math.pi * u * (1 if k % 2 == 0 else -1) + ph[k]
            alp = int(245 * tw)

            if is_crystal[k]:
                # Intricate 6-axis hexagonal frost crystal with tiny branch chevrons
                for sp in range(6):
                    a = rot + sp * (math.pi / 3.0)
                    ca, sa = math.cos(a), math.sin(a)
                    d.line((px, py, px + ca * s, py + sa * s), fill=(182, 234, 255, alp), width=2)
                    # Side crystal barbs at 60% radius
                    bx, by = px + ca * (s * 0.58), py + sa * (s * 0.58)
                    for bsign in (-1.0, 1.0):
                        ba = a + bsign * 0.62
                        d.line((bx, by, bx + math.cos(ba) * (s * 0.34), by + math.sin(ba) * (s * 0.34)), fill=(215, 246, 255, int(alp * 0.85)), width=2)
                d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 255, 255, alp))
            else:
                # Razor-sharp 4-point diamond ice star glint
                for a_off in (0.0, math.pi / 2.0):
                    a = a_off + rot * 0.25
                    ca, sa = math.cos(a), math.sin(a)
                    d.line((px - ca * s, py - sa * s, px + ca * s, py + sa * s), fill=(155, 226, 255, alp), width=3)
                    d.line((px - ca * s * 0.65, py - sa * s * 0.65, px + ca * s * 0.65, py + sa * s * 0.65), fill=(255, 255, 255, alp), width=2)
                r0 = max(3.0, s * 0.16)
                d.ellipse((px - r0, py - r0, px + r0, py + r0), fill=(255, 255, 255, alp))

        proc.stdin.write(add_pil_bloom(img, radius=9.0, gain=0.80, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_32_super8_grain() -> str:
    """16:9 1920x1080 5s vintage Super-8mm film gate border, left sprocket pulse & warm organic grain on black (Screen, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 960, 540
    frames = int(fps * dur)
    rng = np.random.default_rng(3232)

    out = ANIM_DIR / "anim_32_复古8毫米电影边框噪点_Super8Grain_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    # Precompute soft rounded gate-border highlight mask
    mask_img = Image.new("L", (rw, rh), 0)
    md = ImageDraw.Draw(mask_img)
    md.rounded_rectangle((74, 24, rw - 32, rh - 24), radius=26, outline=255, width=4)
    # Single iconic Super-8 tall sprocket hole on left film strip margin
    md.rounded_rectangle((18, rh // 2 - 48, 52, rh // 2 + 48), radius=10, fill=230)
    border_base = np.asarray(mask_img, dtype=np.float32) / 255.0

    for i in range(frames):
        # 18fps authentic Super-8 gate jitter cadence (updates every ~3 frames)
        if i % 3 == 0:
            jx = int(rng.integers(-2, 3))
            jy = int(rng.integers(-2, 3))
            flicker = float(rng.uniform(0.015, 0.055))
            # Organic chunky 8mm film grain (2x2 blocks for authentic small-gauge texture)
            g_small = rng.uniform(0.0, 0.11, (rh // 2, rw // 2)).astype(np.float32)
            grain = np.repeat(np.repeat(g_small, 2, axis=0), 2, axis=1)
            canvas = np.stack(
                [
                    grain * 1.12 + flicker * 1.15,
                    grain * 0.96 + flicker * 0.92,
                    grain * 0.76 + flicker * 0.62,
                ],
                axis=-1,
            )
            # Shifted glowing vintage gate & sprocket outline
            b_cur = np.roll(np.roll(border_base, jx, axis=1), jy, axis=0)
            canvas[:, :, 0] += b_cur * 0.88
            canvas[:, :, 1] += b_cur * 0.72
            canvas[:, :, 2] += b_cur * 0.48

            # Occasional warm dust specks & tiny organic film hairs
            for _ in range(int(rng.integers(3, 9))):
                dx = int(rng.integers(84, rw - 42))
                dy = int(rng.integers(34, rh - 34))
                dr = int(rng.integers(1, 3))
                canvas[dy - dr : dy + dr, dx - dr : dx + dr, :] += np.array([0.55, 0.48, 0.36], dtype=np.float32)
            # Subtle warm light leak kiss on left sprocket edge
            if rng.random() < 0.38:
                canvas[:, :90, 0] += 0.16
                canvas[:, :90, 1] += 0.08
            cached = upscale_rgb(canvas, w, h)
        proc.stdin.write(cached)

    close_ffmpeg(proc, out)
    return out.name


def build_anim_33_ink_mist_edge() -> str:
    """16:9 1920x1080 5s poetic Chinese ink-wash pale mist curling around outer edges on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    fbm1 = make_tileable_fbm(rw, rh, seed=3311)
    fbm2 = make_tileable_fbm(rw, rh, seed=3312)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    # Open center (pure black) with lush mist framing bottom and left/right edges
    bottom_band = np.clip((yn - 0.48) / 0.52, 0.0, 1.0) ** 1.35
    side_band = (np.clip((0.24 - xn) / 0.24, 0.0, 1.0) ** 1.5 + np.clip((xn - 0.76) / 0.24, 0.0, 1.0) ** 1.5) * 0.85
    top_kiss = (np.clip((0.16 - yn) / 0.16, 0.0, 1.0) ** 1.8) * 0.45
    edge_mask = np.clip(np.maximum(bottom_band, np.maximum(side_band, top_kiss)), 0.0, 1.0)

    out = ANIM_DIR / "anim_33_水墨山水淡雾边缘晕染_InkMistEdge_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        s1 = int((u * rw) % rw)
        s2 = int((-u * rw) % rw)
        sy = int((-u * rh) % rh)
        layer = np.roll(fbm1, s1, axis=1) * 0.58 + np.roll(np.roll(fbm2, s2, axis=1), sy, axis=0) * 0.50
        breath = 0.85 + 0.15 * math.sin(2.0 * math.pi * u)
        mist = np.clip((layer - 0.26) * 1.85, 0.0, 1.0) * edge_mask * breath * 0.94
        # Delicate poetic silver-jade mist tone with crisp luminous crests
        rgb = np.stack([mist * 0.92, mist * 0.98, mist * 1.02], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_34_aurora_ribbon() -> str:
    """16:9 1920x1080 5s dreamy northern-lights aurora borealis silky ribbons waving on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = ANIM_DIR / "anim_34_梦幻极光彩带柔光飘动_AuroraRibbon_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        ph = 2.0 * math.pi * (i / frames)
        # Curtain 1 (emerald -> turquoise)
        y1 = 0.42 + 0.14 * np.sin(xn * 5.2 + ph) + 0.07 * np.cos(xn * 9.5 - ph)
        dy1 = yn - y1
        # Asymmetric aurora curtain: sharp bright bottom edge rising softly upward
        curt1 = np.where(dy1 < 0, np.exp(-((dy1 / 0.24) ** 2)), np.exp(-((dy1 / 0.055) ** 2)))
        rays1 = 0.55 + 0.45 * (0.5 + 0.5 * np.sin(xn * 42.0 + ph * 2.0 + np.sin(xn * 11.0 - ph) * 2.5)) ** 1.6
        a1 = curt1 * rays1 * (0.75 + 0.25 * np.sin(xn * 3.0 + ph))

        # Curtain 2 (cyan -> violet-magenta)
        y2 = 0.56 + 0.12 * np.cos(xn * 4.4 - ph) + 0.06 * np.sin(xn * 8.2 + ph)
        dy2 = yn - y2
        curt2 = np.where(dy2 < 0, np.exp(-((dy2 / 0.22) ** 2)), np.exp(-((dy2 / 0.060) ** 2)))
        rays2 = 0.50 + 0.50 * (0.5 + 0.5 * np.cos(xn * 34.0 - ph * 2.0 + np.cos(xn * 9.0 + ph) * 2.2)) ** 1.6
        a2 = curt2 * rays2 * 0.82

        # Altitude color shift: green base -> cyan mid -> ethereal violet upper tips
        alt1 = np.clip(-dy1 / 0.30, 0.0, 1.0)
        r = a1 * (0.14 + 0.62 * alt1) + a2 * (0.68 + 0.28 * np.clip(-dy2 / 0.28, 0.0, 1.0))
        g = a1 * (1.05 - 0.48 * alt1) + a2 * 0.42
        b = a1 * (0.62 + 0.45 * alt1) + a2 * 1.12
        # Soft edge fade near top/bottom
        vf = smoothstep(0.0, 0.12, yn) * (1.0 - smoothstep(0.76, 0.96, yn))
        rgb = np.stack([r * vf * 0.85, g * vf * 0.85, b * vf * 0.85], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_35_holo_grid() -> str:
    """16:9 1920x1080 5s cyberpunk scrolling 3D perspective holographic floor grid on black (Screen, ZERO text, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 960, 540
    frames = int(fps * dur)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    horizon = 0.46
    yn = yy / rh
    # Depth below horizon
    dy = np.maximum(yn - horizon, 1e-4)
    below = (yn > horizon).astype(np.float32)
    z = 1.0 / dy  # Perspective inverse depth
    wx = xn * z * 0.55

    # Distance fog near horizon so lines never alias
    fog = smoothstep(0.0, 0.14, yn - horizon) * below
    horiz_glow = np.exp(-(((yn - horizon) / 0.012) ** 2)) * np.exp(-((xn / 1.8) ** 2))

    out = ANIM_DIR / "anim_35_赛博全息扫描网格地面_HoloGrid_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        # Smooth forward scroll (exact 5 grid cells in 5.0s -> 100% seamless loop)
        z_scroll = z * 0.85 - u * 5.0
        gx = np.abs(np.sin(wx * math.pi))
        gz = np.abs(np.sin(z_scroll * math.pi))

        # Crisp anti-aliased perspective grid lines
        line_x = np.exp(-((gx / 0.055) ** 2))
        line_z = np.exp(-((gz / 0.065) ** 2))
        grid = np.maximum(line_x, line_z) * fog

        # Periodic glowing holographic scan pulse racing forward along Z
        scan_z = (1.0 - (u * 2.0 % 1.0)) * 18.0 + 1.5
        scan_pulse = np.exp(-(((z * 0.85 - scan_z) / 0.75) ** 2)) * fog

        r = grid * 0.22 + scan_pulse * 1.15 + horiz_glow * 0.85
        g = grid * 0.90 + scan_pulse * 0.45 + horiz_glow * 0.95
        b = grid * 1.15 + scan_pulse * 1.25 + horiz_glow * 1.15
        proc.stdin.write(upscale_rgb(np.stack([r, g, b], axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_36_neon_spark_rain() -> str:
    """9:16 1080x1920 5s neon pink & cyan glowing mini hearts + starlight sparkle rain on black (Screen, seamless)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(3636)

    wrap_h = h + 200.0
    n_items = 76
    x0 = rng.uniform(36.0, w - 36.0, n_items)
    y0 = rng.uniform(0.0, wrap_h, n_items)
    vy_cyc = rng.choice([1, 2, 3], size=n_items, p=[0.45, 0.40, 0.15])
    sway = rng.uniform(12.0, 44.0, n_items)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_items)
    sz = rng.uniform(10.0, 26.0, n_items)
    kind = rng.choice([0, 1, 2], size=n_items, p=[0.36, 0.34, 0.30])  # 0=heart, 1=4pt star, 2=neon streak drop
    pal = [
        (255, 62, 178),   # Neon pink
        (0, 242, 255),    # Electric cyan
        (206, 98, 255),   # Neon lavender
        (255, 138, 214),  # Pastel rose
    ]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_items)]

    out = ANIM_DIR / "anim_36_霓虹粉青心形星光雨_NeonSparkRain_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        for k in range(n_items):
            px = x0[k] + math.sin(2.0 * math.pi * u + ph[k]) * sway[k]
            py = (y0[k] + vy_cyc[k] * wrap_h * u) % wrap_h - 100.0
            tw = 0.60 + 0.40 * math.sin(6.0 * math.pi * u + ph[k])
            cr, cg, cb = cols[k]
            alp = int(240 * tw)
            s = float(sz[k])

            # Soft glowing rain tail behind every falling element
            tail_len = 48.0 + vy_cyc[k] * 36.0
            d.line((px, py - tail_len, px, py), fill=(cr, cg, cb, int(alp * 0.42)), width=2)

            if kind[k] == 0:
                draw_vector_heart(d, px, py, s * 0.92, (cr, cg, cb, alp))
                draw_vector_heart(d, px, py, s * 0.48, (255, 242, 252, alp))
            elif kind[k] == 1:
                d.line((px - s, py, px + s, py), fill=(cr, cg, cb, alp), width=3)
                d.line((px, py - s, px, py + s), fill=(cr, cg, cb, alp), width=3)
                d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 255, 255, alp))
            else:
                d.line((px, py - s * 2.4, px, py), fill=(cr, cg, cb, alp), width=4)
                d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 255, 255, alp))

        proc.stdin.write(add_pil_bloom(img, radius=9.5, gain=0.86, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_37_bottom_embers() -> str:
    """16:9 1920x1080 5s fiery bottom heat-glow & surging orange-gold embers rising on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(3737)

    fbm = make_tileable_fbm(rw, rh, seed=371)
    yy = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    bot_mask = np.clip((yy - 0.62) / 0.38, 0.0, 1.0) ** 1.85

    n_e = 155
    x0 = rng.uniform(0.0, rw, n_e).astype(np.float32)
    y0 = rng.uniform(0.0, rh, n_e).astype(np.float32)
    vy_cyc = rng.choice([1, 2], size=n_e, p=[0.55, 0.45]).astype(np.float32)
    sway = rng.uniform(10.0, 38.0, n_e).astype(np.float32)
    sway_c = rng.choice([1, 2, 3], size=n_e).astype(np.float32)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_e).astype(np.float32)
    rad = rng.choice([1.4, 2.3, 3.8, 6.4], size=n_e, p=[0.42, 0.32, 0.18, 0.08]).astype(np.float32)

    out = ANIM_DIR / "anim_37_烈焰底部上升热浪火星_BottomEmbers_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        # Seamless upward-rising lower heat haze & flame glow
        sy = int((-u * rh * 2) % rh)
        sx = int((u * rw) % rw)
        heat = np.roll(np.roll(fbm, sy, axis=0), sx, axis=1) * bot_mask * (0.72 + 0.28 * math.sin(6.0 * math.pi * u))
        canvas = np.stack([heat * 1.15, heat * 0.42, heat * 0.06], axis=-1)

        for k in range(n_e):
            # Each ember rises from bottom (rh) upward and fades gracefully as it climbs
            life = (y0[k] / rh + vy_cyc[k] * u) % 1.0
            py = rh * (1.0 - life)
            px = (x0[k] + math.sin(2.0 * math.pi * sway_c[k] * u + ph[k]) * sway[k]) % rw
            fade = math.sin(math.pi * min(1.0, life * 1.15)) * ((1.0 - life) ** 0.55)
            flick = 0.55 + 0.45 * math.sin(10.0 * math.pi * u + ph[k])
            amp = fade * flick * 1.15
            r = float(rad[k])
            pad = int(r * 2.8) + 2
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            d2 = ((gx - px) ** 2) / (r * r) + ((gy - py) ** 2) / ((r * 1.75) ** 2)
            gval = np.exp(-d2 * 1.55) * amp
            col = np.array([1.28, 0.58 - 0.24 * life, 0.12], dtype=np.float32)
            canvas[iy0:iy1, ix0:ix1] += gval[:, :, None] * col

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_38_lens_droplets() -> str:
    """9:16 1080x1920 5s shimmering raindrops & specular water beads gliding on camera lens on black (Screen, seamless)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(3838)

    # Static breathing/glistening beads on glass
    n_static = 44
    sx = rng.uniform(55.0, w - 55.0, n_static)
    sy = rng.uniform(60.0, h - 60.0, n_static)
    sr = rng.uniform(12.0, 54.0, n_static)
    sph = rng.uniform(0.0, 2.0 * math.pi, n_static)

    # Sliding glass droplets slowly rolling down the lens (seamless vertical wrap)
    n_slide = 14
    wrap_h = h + 220.0
    dx0 = rng.uniform(90.0, w - 90.0, n_slide)
    dy0 = rng.uniform(0.0, wrap_h, n_slide)
    dr = rng.uniform(16.0, 34.0, n_slide)
    dph = rng.uniform(0.0, 2.0 * math.pi, n_slide)

    out = ANIM_DIR / "anim_38_柔和雨滴镜头水珠反光_LensDroplets_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    def draw_droplet(d: ImageDraw.ImageDraw, px: float, py: float, r: float, shimmer: float, stretch_y: float = 1.08) -> None:
        ry = r * stretch_y
        # Subtle glassy refraction fill
        d.ellipse((px - r, py - ry, px + r, py + ry), fill=(128, 196, 235, int(34 * shimmer)))
        # Delicate lower-right caustic crescent rim (light refracting through water bead)
        d.arc((px - r, py - ry, px + r, py + ry), start=15, end=125, fill=(195, 238, 255, int(195 * shimmer)), width=max(2, int(r * 0.11)))
        d.arc((px - r, py - ry, px + r, py + ry), start=195, end=275, fill=(140, 210, 255, int(105 * shimmer)), width=max(1, int(r * 0.06)))
        # Crisp top-left specular catchlight highlight
        hr = max(2.8, r * 0.23)
        hx, hy = px - r * 0.34, py - ry * 0.34
        d.ellipse((hx - hr, hy - hr * 0.78, hx + hr, hy + hr * 0.78), fill=(245, 252, 255, int(235 * shimmer)))

    for i in range(frames):
        u = i / frames
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        for k in range(n_static):
            shim = 0.65 + 0.35 * math.sin(2.0 * math.pi * u + sph[k])
            draw_droplet(d, float(sx[k]), float(sy[k]), float(sr[k]), shim, stretch_y=1.06)

        for k in range(n_slide):
            py = (dy0[k] + wrap_h * u) % wrap_h - 110.0
            px = dx0[k] + math.sin(6.0 * math.pi * u + dph[k]) * 14.0
            r = float(dr[k])
            # Faint wet streak trail left behind sliding droplet
            for t_idx in range(1, 7):
                ty = py - t_idx * 28.0
                tr = max(2.5, r * (0.36 - t_idx * 0.045))
                d.ellipse((px - tr, ty - tr, px + tr, ty + tr), fill=(175, 224, 255, max(20, 115 - t_idx * 16)))
            draw_droplet(d, px, py, r, 1.0, stretch_y=1.32)

        proc.stdin.write(add_pil_bloom(img, radius=7.5, gain=0.65, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_39_pulse_focus_ring() -> str:
    """16:9 1920x1080 5s minimalist pulsing camera/UI concentric focus rings on black (Screen, ZERO text, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0

    out = ANIM_DIR / "anim_39_极简脉冲圆环聚焦光圈_PulseFocusRing_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        breath = 0.85 + 0.15 * math.sin(4.0 * math.pi * u)

        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # 3 clean minimalist expanding pulse rings radiating outward smoothly
        for w_idx in range(3):
            wp = (u * 2.0 + w_idx / 3.0) % 1.0
            r = 145.0 + wp * 335.0
            alp = int(210 * ((1.0 - wp) ** 1.5) * min(1.0, wp * 7.0))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(170, 238, 255, alp), width=3)

        # Primary sleek precision focus aperture ring
        r_main = 195.0 + 12.0 * math.sin(4.0 * math.pi * u)
        d.ellipse((cx - r_main, cy - r_main, cx + r_main, cy + r_main), outline=(235, 250, 255, int(235 * breath)), width=4)

        # Counter-rotating minimalist segmented focus arcs
        a_cw = u * 360.0
        a_ccw = -u * 360.0
        for s_off in (0, 90, 180, 270):
            d.arc((cx - 240, cy - 240, cx + 240, cy + 240), start=a_cw + s_off + 12, end=a_cw + s_off + 72, fill=(92, 232, 255, 215), width=5)
        for s_off in (45, 225):
            d.arc((cx - 140, cy - 140, cx + 140, cy + 140), start=a_ccw + s_off, end=a_ccw + s_off + 95, fill=(255, 255, 255, 195), width=3)

        # Crisp minimalist geometric center reticle ticks (4 orthogonal short lines, ZERO text)
        for ang_deg in (0, 90, 180, 270):
            ar = math.radians(ang_deg)
            d.line(
                (cx + math.cos(ar) * (r_main - 26), cy + math.sin(ar) * (r_main - 26), cx + math.cos(ar) * (r_main + 26), cy + math.sin(ar) * (r_main + 26)),
                fill=(255, 255, 255, 235),
                width=3,
            )
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=(255, 255, 255, 240))

        proc.stdin.write(add_pil_bloom(img, radius=9.0, gain=0.72, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_40_star_trails() -> str:
    """9:16 1080x1920 5s slow-rotating celestial night-sky star trails on black (Screen, seamless loop)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(4040)

    # Celestial pole positioned gracefully in upper third
    px, py = w * 0.50, h * 0.36
    n_stars = 195
    radii = rng.uniform(28.0, 1380.0, n_stars)
    a0 = rng.uniform(0.0, 360.0, n_stars)
    arc_len = rng.uniform(14.0, 54.0, n_stars)
    widths = rng.choice([2, 3, 4], size=n_stars, p=[0.55, 0.35, 0.10])
    bright = rng.uniform(0.45, 1.0, n_stars)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_stars)
    # Authentic astronomical blackbody starlight colors
    pal = [
        (182, 214, 255),  # Blue-white O/B star
        (242, 248, 255),  # Pure white A star
        (255, 242, 206),  # Warm yellow-white G star
        (255, 214, 156),  # Pale golden K star
        (158, 196, 255),  # Sapphire star
    ]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_stars)]

    out = ANIM_DIR / "anim_40_星轨慢速旋转夜空叠加_StarTrails_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        # Slow majestic celestial rotation (exact 36 deg sweep with breathing fade-in/out or full smooth drift)
        rot_deg = u * 36.0
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        for k in range(n_stars):
            r = float(radii[k])
            head_deg = a0[k] + rot_deg
            L = float(arc_len[k])
            tw = 0.76 + 0.24 * math.sin(4.0 * math.pi * u + ph[k])
            cr, cg, cb = cols[k]
            base_a = bright[k] * tw
            bbox = (px - r, py - r, px + r, py + r)

            # Tapered 3-step glowing star trail tail -> bright leading star head
            d.arc(bbox, start=head_deg - L, end=head_deg - L * 0.45, fill=(cr, cg, cb, int(135 * base_a)), width=max(2, int(widths[k])))
            d.arc(bbox, start=head_deg - L * 0.45, end=head_deg, fill=(cr, cg, cb, int(245 * base_a)), width=int(widths[k]) + 1)

            # Bright twinkling leading star head
            hr = math.radians(head_deg)
            hx, hy = px + math.cos(hr) * r, py + math.sin(hr) * r
            if -20 <= hx <= w + 20 and -20 <= hy <= h + 20:
                sr = widths[k] * 1.25
                d.ellipse((hx - sr, hy - sr, hx + sr, hy + sr), fill=(255, 255, 255, int(255 * base_a)))

        proc.stdin.write(add_pil_bloom(img, radius=8.5, gain=0.92, scale=4))

    close_ffmpeg(proc, out)
    return out.name


TASKS: dict[str, Callable[[], str]] = {
    "trans_29": build_trans_29_vert_blinds_matte,
    "trans_30": build_trans_30_starburst_matte,
    "trans_31": build_trans_31_bokeh_flash,
    "trans_32": build_trans_32_vert_glitch_tear,
    "trans_33": build_trans_33_soft_mist_fade_matte,
    "trans_34": build_trans_34_radial_diamond_matte,
    "trans_35": build_trans_35_electric_arc_sweep,
    "trans_36": build_trans_36_warm_film_overexpose,
    "trans_37": build_trans_37_quad_steps_matte,
    "trans_38": build_trans_38_gold_dust_sweep,
    "trans_39": build_trans_39_sine_wave_wipe_matte,
    "trans_40": build_trans_40_radar_sweep_flash,
    "anim_29": build_anim_29_fireflies,
    "anim_30": build_anim_30_dust_motes,
    "anim_31": build_anim_31_frost_sparkles,
    "anim_32": build_anim_32_super8_grain,
    "anim_33": build_anim_33_ink_mist_edge,
    "anim_34": build_anim_34_aurora_ribbon,
    "anim_35": build_anim_35_holo_grid,
    "anim_36": build_anim_36_neon_spark_rain,
    "anim_37": build_anim_37_bottom_embers,
    "anim_38": build_anim_38_lens_droplets,
    "anim_39": build_anim_39_pulse_focus_ring,
    "anim_40": build_anim_40_star_trails,
}


def _run_task(key: str) -> tuple[str, str, float]:
    t0 = time.perf_counter()
    fname = TASKS[key]()
    return key, fname, time.perf_counter() - t0


def main() -> int:
    parser = argparse.ArgumentParser(description="Render V4 Round-2 transitions (trans_29..40) & animations (anim_29..40).")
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

    print(f"[OK] Rendered {len(selected)} V4 VFX MP4s in {time.perf_counter() - t_start:.1f}s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
