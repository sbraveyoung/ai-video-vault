#!/usr/bin/env python3
"""Render V2 universal 60fps transitions (trans_07..trans_16) and 10 weather/atmosphere VFX animations (anim_07..anim_16)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_video_transitions_and_anims import (
    ANIM_DIR,
    SFX_DIR,
    TRANS_DIR,
    ease_in_out_cubic,
    make_fbm_field,
    open_ffmpeg_mp4,
    open_ffmpeg_webm_alpha,
    smoothstep,
    upscale_rgb,
)


# ==================== 10 NEW 1080p 60fps UNIVERSAL VIDEO TRANSITIONS ====================


def build_trans_07_cloud_mist_matte() -> None:
    """Billowing layered cloud & mist wipe Luma Matte (#000 -> #FFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.4
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = xx / rw
    fbm1 = make_fbm_field(rw, rh, seed=71)
    fbm2 = make_fbm_field(rw, rh, seed=72)
    cloud = xn * 0.55 + fbm1 * 0.35 + fbm2 * 0.25

    out = TRANS_DIR / "trans_07_云雾缭绕穿云遮罩_CloudMistWipe_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    frames = int(fps * dur)
    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            th = -0.15 + 1.48 * t
            val = 1.0 - smoothstep(th - 0.16, th + 0.16, cloud)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_08_whip_pan_blur() -> None:
    """Fast horizontal whip-pan speed-blur light streaks on black + whoosh audio (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 0.9
    rw, rh = 640, 360
    rng = np.random.default_rng(808)
    n_bands = 28
    by = rng.uniform(0.05, 0.95, n_bands).astype(np.float32)
    bh = rng.uniform(0.015, 0.065, n_bands).astype(np.float32)
    bx0 = rng.uniform(-0.8, 0.4, n_bands).astype(np.float32)
    cols = rng.choice(3, size=n_bands)
    pal = np.array([[1.0, 0.85, 0.55], [0.55, 0.88, 1.0], [1.0, 0.98, 0.96]], dtype=np.float32)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = TRANS_DIR / "trans_08_极速水平甩镜模糊光流_WhipPanBlur_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps, audio_path=SFX_DIR / "sfx_11_柔顺低频空气滑过_SoftAirSwoosh.wav", audio_delay_ms=20)
    frames = int(fps * dur)
    for i in range(frames):
        t = i / (frames - 1)
        frame = np.zeros((rh, rw, 3), dtype=np.float32)
        if 1 <= i <= frames - 2:
            env = math.sin(math.pi * t) ** 0.85
            shift = -0.7 + 2.4 * ease_in_out_cubic(t)
            for k in range(n_bands):
                cy = np.exp(-((yn - by[k]) / bh[k]) ** 2)
                cx = np.exp(-((xn - (bx0[k] + shift)) / 0.38) ** 2)
                frame += (cy * cx)[:, :, None] * pal[cols[k]] * (0.42 * env)
            # Soft directional flash center
            flash = math.exp(-((t - 0.5) / 0.14) ** 2) * 0.55
            frame += flash
        proc.stdin.write(upscale_rgb(frame, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_09_shockwave_ripple() -> None:
    """Expanding luminous shockwave energy ring on black + boom SFX (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 1.1
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2) / (rh / 2)
    yn = (yy - rh / 2) / (rh / 2)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)

    out = TRANS_DIR / "trans_09_中心冲击波扩散光环_ShockwaveRipple_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps, audio_path=SFX_DIR / "sfx_01_重低音卡点冲击_CinematicBoom.wav")
    frames = int(fps * dur)
    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            rgb = np.zeros((rh, rw, 3), dtype=np.float32)
        else:
            p = ease_in_out_cubic(t)
            r0 = p * 2.45
            wob = 0.03 * np.sin(ang * 10.0 + t * 12.0)
            ring1 = np.exp(-(((rad - r0 + wob) / 0.085) ** 2))
            ring2 = np.exp(-(((rad - r0 * 0.78) / 0.055) ** 2)) * 0.65
            fade = (1.0 - t) ** 0.65 * math.sin(math.pi * min(1.0, t * 4.0))
            r = (ring1 * 0.45 + ring2 * 1.0) * fade
            g = (ring1 * 0.90 + ring2 * 0.72) * fade
            b = (ring1 * 1.15 + ring2 * 0.35) * fade
            rgb = np.stack([r, g, b], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_10_diamond_grid_matte() -> None:
    """Staggered geometric diamond matrix wipe Luma Matte."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    cell = 60.0
    gx = (xx % cell) / cell - 0.5
    gy = (yy % cell) / cell - 0.5
    manhattan = np.abs(gx) + np.abs(gy)  # 0 at cell center, 1.0 at corners
    order_bias = (xx / rw) * 0.55 + (yy / rh) * 0.25

    out = TRANS_DIR / "trans_10_菱形矩阵交错开合遮罩_DiamondGridMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    frames = int(fps * dur)
    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            local = np.clip((t * 1.85) - order_bias, 0.0, 1.0)
            thresh = local * 1.08
            val = 1.0 - smoothstep(thresh - 0.05, thresh + 0.05, manhattan)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_11_cinema_shutter_matte() -> None:
    """Dual anamorphic cinema shutter slam + reopen Luma Matte with shutter sound."""
    w, h, fps, dur = 1920, 1080, 60, 1.0
    rw, rh = 640, 360
    yy = np.linspace(-1.0, 1.0, rh, dtype=np.float32)[:, None]
    ay = np.abs(yy)

    out = TRANS_DIR / "trans_11_双向电影快门上下合拢_CinemaShutterMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps, audio_path=SFX_DIR / "sfx_08_相机快门闪光_CameraShutter.wav", audio_delay_ms=140)
    frames = int(fps * dur)
    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            # Opens cleanly from center outward
            open_h = t * 1.06
            v1d = 1.0 - smoothstep(open_h - 0.03, open_h + 0.03, ay)
            val = np.repeat(v1d, rw, axis=1)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_12_prism_flare() -> None:
    """Dreamy spectral rainbow prism optical lens flare sweep on black (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 1.3
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    diag = xn * 0.85 - yn * 0.25

    out = TRANS_DIR / "trans_12_梦幻彩虹棱镜眩光扫掠_PrismFlareSweep_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps, audio_path=SFX_DIR / "sfx_17_仙侠法术灵力绽放风铃_MagicShimmer.wav")
    frames = int(fps * dur)
    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            rgb = np.zeros((rh, rw, 3), dtype=np.float32)
        else:
            env = math.sin(math.pi * t) ** 1.15
            pos = -0.35 + 1.55 * ease_in_out_cubic(t)
            r = np.exp(-((diag - (pos + 0.08)) / 0.16) ** 2) * 1.1
            g = np.exp(-((diag - pos) / 0.15) ** 2) * 0.95
            b = np.exp(-((diag - (pos - 0.08)) / 0.17) ** 2) * 1.15
            # Diagonal bokeh halo streaks
            streak = np.exp(-((yn - (0.3 + 0.4 * t)) / 0.22) ** 2) * np.exp(-((xn - (0.1 + 0.8 * t)) / 0.42) ** 2)
            rgb = np.stack([(r + streak * 0.65) * env, (g + streak * 0.72) * env, (b + streak * 0.90) * env], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_13_fire_burn() -> None:
    """Glowing ember & flame front burning diagonally across frame on black (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 1.3
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    fbm = make_fbm_field(rw, rh, seed=131)
    burn_map = (xx / rw) * 0.65 + (yy / rh) * 0.22 + fbm * 0.42

    out = TRANS_DIR / "trans_13_火焰灰烬燃烧推进转场_FireBurnEdge_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps, audio_path=SFX_DIR / "sfx_02_快速挥动转场_FastWhoosh.wav")
    frames = int(fps * dur)
    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            rgb = np.zeros((rh, rw, 3), dtype=np.float32)
        else:
            env = math.sin(math.pi * t) ** 0.75
            front = -0.12 + 1.50 * ease_in_out_cubic(t)
            dist = np.abs(burn_map - front)
            hot = np.exp(-(dist / 0.045) ** 2)
            flame = np.exp(-(dist / 0.14) ** 2)
            r = (hot * 1.15 + flame * 1.05) * env
            g = (hot * 0.92 + flame * 0.36) * env
            b = (hot * 0.42 + flame * 0.05) * env
            rgb = np.stack([r, g, b], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_14_spiral_vortex_matte() -> None:
    """Logarithmic spiral vortex wipe Luma Matte."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2) / (rh / 2)
    yn = (yy - rh / 2) / (rh / 2)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = (np.arctan2(yn, xn) + math.pi) / (2 * math.pi)
    swirl = (ang + rad * 0.45) % 1.0
    vortex_map = rad * 0.42 + swirl * 0.48

    out = TRANS_DIR / "trans_14_漩涡螺旋吸入遮罩_SpiralVortexMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    frames = int(fps * dur)
    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            th = -0.08 + 1.48 * t
            val = 1.0 - smoothstep(th - 0.06, th + 0.06, vortex_map)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_15_crt_shutdown() -> None:
    """Retro CRT TV horizontal line collapse & white spark flash on black + zap audio (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 0.9
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2) / (rw / 2)
    yn = (yy - rh / 2) / (rh / 2)

    out = TRANS_DIR / "trans_15_老电视关机白线闪烁_CRTShutdownFlash_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps, audio_path=SFX_DIR / "sfx_07_数字故障电流_GlitchZap.wav")
    frames = int(fps * dur)
    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            rgb = np.zeros((rh, rw, 3), dtype=np.float32)
        else:
            if t < 0.52:
                p = ease_in_out_cubic(t / 0.52)
                hy = max(0.014, 1.0 - 0.985 * p)
                hx = 1.0
                glow = np.exp(-((yn / hy) ** 4)) * np.exp(-((xn / hx) ** 8)) * (0.55 + 0.45 * p)
            else:
                p = ease_in_out_cubic((t - 0.52) / 0.48)
                hx = max(0.015, 1.0 - 0.985 * p)
                hy = 0.015 + 0.04 * (1.0 - p)
                glow = np.exp(-((yn / hy) ** 2)) * np.exp(-((xn / hx) ** 4)) * (1.0 - 0.85 * p)
                # Final star pinpoint
                dot = np.exp(-((xn / 0.06) ** 2 + (yn / 0.10) ** 2)) * math.sin(math.pi * p) * 1.2
                glow = np.maximum(glow, dot)
            rgb = np.stack([glow * 0.92, glow * 0.98, glow * 1.08], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_16_liquid_ripple_matte() -> None:
    """Concentric organic liquid water ripple Luma Matte."""
    w, h, fps, dur = 1920, 1080, 60, 1.3
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2) / (rh / 2)
    yn = (yy - rh / 2) / (rh / 2)
    rad = np.sqrt(xn * xn + yn * yn)
    fbm = make_fbm_field(rw, rh, seed=161)

    out = TRANS_DIR / "trans_16_液态水波纹荡漾扩散遮罩_LiquidRippleMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    frames = int(fps * dur)
    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            distorted = rad + 0.14 * np.sin(rad * 14.0 - t * 14.0) * (1.0 - t) + (fbm - 0.5) * 0.28
            r_cur = -0.1 + 2.35 * t
            val = 1.0 - smoothstep(r_cur - 0.08, r_cur + 0.08, distorted)
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


# ==================== 10 NEW UNIVERSAL WEATHER & ATMOSPHERE 60fps VFX OVERLAYS ====================


def build_anim_07_rain_streaks() -> None:
    """9:16 1080x1920 5s layered falling rain streaks on pure black (Screen blend)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(701)
    n_drops = 220
    x0 = rng.uniform(-100, w + 100, n_drops)
    y0 = rng.uniform(0, h, n_drops)
    vy = rng.uniform(1650, 3400, n_drops)
    length = rng.uniform(45, 135, n_drops)
    alpha = rng.integers(75, 210, n_drops)
    thick = rng.choice([1, 2, 3], size=n_drops, p=[0.55, 0.35, 0.10])

    out = ANIM_DIR / "anim_07_真实斜风细雨雨丝叠加层_RainStreaks_9x16_5s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    slant = -0.14  # gentle wind angle
    for i in range(frames):
        t = i / fps
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(n_drops):
            y = (y0[k] + vy[k] * t) % (h + 200) - 100
            x = (x0[k] + vy[k] * slant * t) % (w + 160) - 80
            L = length[k]
            dx = L * slant
            a = int(alpha[k])
            d.line((x, y, x + dx, y + L), fill=(195, 224, 255, a), width=int(thick[k]))
        proc.stdin.write(np.asarray(img, dtype=np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_anim_08_snowfall_bokeh() -> None:
    """9:16 1080x1920 5s multi-depth romantic falling snowflakes with foreground bokeh on black (Screen)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    rng = np.random.default_rng(802)
    n_flakes = 115
    x0 = rng.uniform(0, rw, n_flakes).astype(np.float32)
    y0 = rng.uniform(0, rh, n_flakes).astype(np.float32)
    vy = rng.uniform(55, 185, n_flakes).astype(np.float32)
    sway_a = rng.uniform(8, 28, n_flakes).astype(np.float32)
    sway_f = rng.uniform(0.8, 2.1, n_flakes).astype(np.float32)
    ph = rng.uniform(0, 2 * math.pi, n_flakes).astype(np.float32)
    rad = rng.choice([2.0, 3.5, 6.0, 11.0, 18.0], size=n_flakes, p=[0.36, 0.30, 0.18, 0.11, 0.05]).astype(np.float32)
    bright = rng.uniform(0.45, 0.95, n_flakes).astype(np.float32)

    out = ANIM_DIR / "anim_08_唯美漫天飘雪景深雪花_SnowfallBokeh_9x16_5s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    for i in range(frames):
        t = i / fps
        canvas = np.zeros((rh, rw, 3), dtype=np.float32)
        for p in range(n_flakes):
            px = (x0[p] + math.sin(t * sway_f[p] + ph[p]) * sway_a[p] - 12.0 * t) % rw
            py = (y0[p] + vy[p] * t) % rh
            r = rad[p]
            amp = bright[p] * (0.40 if r > 9 else 0.95)
            pad = int(r * 2.4) + 2
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            d2 = ((gx - px) ** 2 + (gy - py) ** 2) / (r * r)
            gval = np.exp(-d2 * 1.6) * amp
            canvas[iy0:iy1, ix0:ix1] += gval[:, :, None] * np.array([0.92, 0.97, 1.0], dtype=np.float32)
        proc.stdin.write(upscale_rgb(canvas, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_anim_09_falling_petals() -> None:
    """9:16 1080x1920 5s tumbling pink cherry blossom petals (Screen MP4 + native Alpha WebM)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(903)
    n_p = 58
    x0 = rng.uniform(0, w, n_p)
    y0 = rng.uniform(0, h, n_p)
    vy = rng.uniform(190, 460, n_p)
    vx = rng.uniform(-90, -25, n_p)
    sway = rng.uniform(35, 110, n_p)
    freq = rng.uniform(1.0, 2.6, n_p)
    ph = rng.uniform(0, 2 * math.pi, n_p)
    sz = rng.uniform(14, 34, n_p)
    spin = rng.uniform(1.5, 4.5, n_p)

    out_mp4 = ANIM_DIR / "anim_09_古风粉色樱花花瓣飘落_FallingPetals_9x16_5s.mp4"
    out_webm = ANIM_DIR / "anim_09_古风粉色樱花花瓣飘落_透明通道_9x16_5s.webm"
    proc_mp4 = open_ffmpeg_mp4(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha(out_webm, w, h, fps)
    black_bg = Image.new("RGBA", (w, h), (0, 0, 0, 255))

    for i in range(frames):
        t = i / fps
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        for k in range(n_p):
            px = (x0[k] + vx[k] * t + math.sin(t * freq[k] + ph[k]) * sway[k]) % w
            py = (y0[k] + vy[k] * t) % h
            ang = t * spin[k] + ph[k]
            ca, sa = math.cos(ang), math.sin(ang)
            rx = sz[k]
            ry = sz[k] * (0.35 + 0.45 * abs(math.sin(t * 2.2 + ph[k])))
            # Diamond-curved blossom petal polygon
            local = [(-rx, 0), (-rx * 0.2, -ry), (rx, 0), (-rx * 0.2, ry)]
            pts = [(px + lx * ca - ly * sa, py + lx * sa + ly * ca) for lx, ly in local]
            tint = 215 + int(35 * (k % 2))
            d.polygon(pts, fill=(255, tint - 25, tint, 232))
        proc_webm.stdin.write(np.asarray(rgba, dtype=np.uint8).tobytes())
        comp = Image.alpha_composite(black_bg, rgba).convert("RGB")
        proc_mp4.stdin.write(np.asarray(comp, dtype=np.uint8).tobytes())

    proc_mp4.stdin.close()
    proc_mp4.wait()
    proc_webm.stdin.close()
    proc_webm.wait()
    print(f"[OK] {out_mp4.name} + {out_webm.name}")


def build_anim_10_god_rays() -> None:
    """16:9 1920x1080 5s gently breathing diagonal warm golden Tyndall sunbeams on black (Screen)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    # Origin above top-left corner
    dx = xx / rw + 0.18
    dy = yy / rh + 0.22
    ang = np.arctan2(dy, dx)
    dist = np.sqrt(dx * dx + dy * dy)
    atten = np.exp(-dist * 1.15)

    out = ANIM_DIR / "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    frames = int(fps * dur)
    for i in range(frames):
        t = i / fps
        rays = (
            0.55 * (0.5 + 0.5 * np.sin(ang * 18.0 + t * 0.9)) ** 3.2
            + 0.45 * (0.5 + 0.5 * np.sin(ang * 29.0 - t * 1.3 + 1.2)) ** 3.8
            + 0.30 * (0.5 + 0.5 * np.sin(ang * 11.0 + t * 0.5 + 2.4)) ** 2.4
        )
        breath = 0.72 + 0.28 * math.sin(2 * math.pi * t / dur)
        val = rays * atten * breath * 0.95
        rgb = np.stack([val * 1.05, val * 0.84, val * 0.46], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_anim_11_rolling_fog() -> None:
    """16:9 1920x1080 5s organic multi-layer drifting ground fog & mist on black (Screen)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    fbm1 = make_fbm_field(rw, rh, seed=111)
    fbm2 = make_fbm_field(rw, rh, seed=112)
    y_mask = np.clip((np.linspace(0.0, 1.0, rh, dtype=np.float32) - 0.28) / 0.72, 0.0, 1.0) ** 1.45

    out = ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    frames = int(fps * dur)
    for i in range(frames):
        t = i / fps
        s1 = int((t * 48) % rw)
        s2 = int((-t * 28) % rw)
        layer = (np.roll(fbm1, s1, axis=1) * 0.62 + np.roll(fbm2, s2, axis=1) * 0.52)
        fog = np.clip((layer - 0.32) * 1.45, 0.0, 1.0) * y_mask[:, None] * 0.78
        rgb = np.stack([fog * 0.92, fog * 0.96, fog * 1.02], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_anim_12_fire_sparks() -> None:
    """9:16 1080x1920 5s swirling hot fire sparks & embers rising fast on black (Screen)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    rng = np.random.default_rng(1204)
    n_s = 120
    x0 = rng.uniform(0, rw, n_s).astype(np.float32)
    y0 = rng.uniform(0, rh, n_s).astype(np.float32)
    vy = rng.uniform(135, 340, n_s).astype(np.float32)
    vx = rng.uniform(-35, 45, n_s).astype(np.float32)
    sway = rng.uniform(12, 34, n_s).astype(np.float32)
    freq = rng.uniform(1.8, 4.2, n_s).astype(np.float32)
    ph = rng.uniform(0, 2 * math.pi, n_s).astype(np.float32)
    rad = rng.choice([1.8, 2.8, 4.5, 8.0], size=n_s, p=[0.45, 0.32, 0.16, 0.07]).astype(np.float32)

    out = ANIM_DIR / "anim_12_战场篝火火星余烬飞舞_FireSparksEmbers_9x16_5s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    for i in range(frames):
        t = i / fps
        canvas = np.zeros((rh, rw, 3), dtype=np.float32)
        for p in range(n_s):
            px = (x0[p] + vx[p] * t + math.sin(t * freq[p] + ph[p]) * sway[p]) % rw
            py = (y0[p] - vy[p] * t) % rh
            r = rad[p]
            flick = 0.55 + 0.45 * math.sin(t * 14.0 + ph[p])
            pad = int(r * 2.8) + 2
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            # Slightly elongated upward flame-spark trail
            d2 = ((gx - px) ** 2) / (r * r) + ((gy - py) ** 2) / ((r * 1.9) ** 2)
            gval = np.exp(-d2 * 1.55) * flick
            canvas[iy0:iy1, ix0:ix1] += gval[:, :, None] * np.array([1.25, 0.48, 0.08], dtype=np.float32)
        proc.stdin.write(upscale_rgb(canvas, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_anim_13_anamorphic_flare() -> None:
    """16:9 1920x1080 5s cinema anamorphic horizontal cyan/gold optical lens flare on black (Screen)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = ANIM_DIR / "anim_13_宽银幕蓝金变形镜头光晕_AnamorphicLensFlare_16x9_5s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    frames = int(fps * dur)
    for i in range(frames):
        t = i / fps
        lx = 0.22 + 0.56 * (0.5 + 0.5 * math.sin(2 * math.pi * t / dur - math.pi / 2))
        ly = 0.36 + 0.14 * math.sin(2 * math.pi * t / dur)
        # Main horizontal anamorphic streak
        streak = np.exp(-((yn - ly) / 0.022) ** 2) * np.exp(-((xn - lx) / 0.52) ** 2)
        core = np.exp(-(((xn - lx) / 0.07) ** 2 + ((yn - ly) / 0.11) ** 2))
        # Ghost reflection orbs opposite center
        gx1, gy1 = 1.0 - lx, 1.0 - ly
        orb1 = np.exp(-(((xn - gx1) / 0.09) ** 2 + ((yn - gy1) / 0.16) ** 2)) * 0.42
        gx2, gy2 = 0.5 + (0.5 - lx) * 0.45, 0.5 + (0.5 - ly) * 0.45
        orb2 = np.exp(-(((xn - gx2) / 0.05) ** 2 + ((yn - gy2) / 0.09) ** 2)) * 0.38

        r = core * 1.15 + streak * 0.28 + orb1 * 0.95 + orb2 * 0.25
        g = core * 0.95 + streak * 0.72 + orb1 * 0.62 + orb2 * 0.80
        b = core * 0.85 + streak * 1.20 + orb1 * 0.35 + orb2 * 1.10
        proc.stdin.write(upscale_rgb(np.stack([r, g, b], axis=-1), w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_anim_14_anime_speed_lines() -> None:
    """9:16 1080x1920 4s dynamic flickering radial white impact speed lines on black (Screen)."""
    w, h, fps, dur = 1080, 1920, 60, 4.0
    frames = int(fps * dur)
    cx, cy = w / 2, h / 2

    out = ANIM_DIR / "anim_14_漫画热血四周白色冲击速度线_AnimeSpeedLines_9x16_4s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    # Refresh pattern every 3 frames (20Hz crisp manga cadence)
    cached_bytes = b""
    for i in range(frames):
        if i % 3 == 0:
            rng = np.random.default_rng(1400 + i // 3)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img)
            for k in range(110):
                ang = 2 * math.pi * k / 110.0 + float(rng.uniform(-0.025, 0.025))
                r_in = float(rng.uniform(360, 580))
                r_out = 1280.0
                hw = float(rng.uniform(0.004, 0.015))
                p0 = (cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in * 1.40)
                p1 = (cx + math.cos(ang - hw) * r_out, cy + math.sin(ang - hw) * r_out * 1.40)
                p2 = (cx + math.cos(ang + hw) * r_out, cy + math.sin(ang + hw) * r_out * 1.40)
                v = int(rng.integers(190, 255))
                d.polygon([p0, p1, p2], fill=(v, v, v))
            cached_bytes = np.asarray(img, dtype=np.uint8).tobytes()
        proc.stdin.write(cached_bytes)
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_anim_15_progress_bar() -> None:
    """16:9 1920x1080 5s sleek glowing chapter reading progress bar (Green Screen MP4 + Alpha WebM)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    out_mp4 = ANIM_DIR / "anim_15_章节阅读发光进度条_绿幕抠图_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_15_章节阅读发光进度条_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha(out_webm, w, h, fps)
    green_bg = Image.new("RGBA", (w, h), (0, 255, 0, 255))

    x0, x1 = 180, w - 180
    bar_w = x1 - x0
    cy = h - 110

    for i in range(frames):
        p = i / (frames - 1)
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        # Track background capsule
        d.rounded_rectangle((x0, cy - 12, x1, cy + 12), radius=12, fill=(18, 24, 38, 255), outline=(92, 118, 160, 255), width=3)
        # Active luminous cyan-to-gold fill bar
        cur_x = x0 + max(24, int(bar_w * p))
        d.rounded_rectangle((x0 + 3, cy - 9, cur_x, cy + 9), radius=9, fill=(0, 226, 255, 255))
        # Segment milestone markers (4 quarters)
        for q in (0.25, 0.50, 0.75):
            mx = int(x0 + bar_w * q)
            col = (255, 214, 92, 255) if p >= q else (120, 140, 175, 255)
            d.ellipse((mx - 7, cy - 7, mx + 7, cy + 7), fill=col)
        # Glowing playhead orb
        d.ellipse((cur_x - 16, cy - 16, cur_x + 16, cy + 16), fill=(255, 232, 138, 255), outline=(255, 255, 255, 255), width=4)

        proc_webm.stdin.write(np.asarray(rgba, dtype=np.uint8).tobytes())
        comp = Image.alpha_composite(green_bg, rgba).convert("RGB")
        proc_mp4.stdin.write(np.asarray(comp, dtype=np.uint8).tobytes())

    proc_mp4.stdin.close()
    proc_mp4.wait()
    proc_webm.stdin.close()
    proc_webm.wait()
    print(f"[OK] {out_mp4.name} + {out_webm.name}")


def draw_bolt(d: ImageDraw.ImageDraw, x0: float, y0: float, x1: float, y1: float, rng: np.random.Generator, width: int, depth: int = 0) -> None:
    segs = 14
    pts = [(x0, y0)]
    for s in range(1, segs):
        f = s / segs
        jitter = (1.0 - abs(f - 0.5) * 1.4) * (90 if depth == 0 else 42)
        px = x0 + (x1 - x0) * f + float(rng.uniform(-jitter, jitter))
        py = y0 + (y1 - y0) * f
        pts.append((px, py))
        if depth == 0 and s in (4, 7, 10) and rng.random() > 0.25:
            bx = px + float(rng.uniform(-260, 260))
            by = py + float(rng.uniform(220, 480))
            draw_bolt(d, px, py, bx, by, rng, max(2, width // 2), depth=1)
    pts.append((x1, y1))
    # Outer electric blue-violet glow + white core
    d.line(pts, fill=(115, 165, 255), width=width * 3, joint="curve")
    d.line(pts, fill=(220, 240, 255), width=max(2, width), joint="curve")
    d.line(pts, fill=(255, 255, 255), width=max(1, width // 2), joint="curve")


def build_anim_16_lightning_bolts() -> None:
    """9:16 1080x1920 3s procedural branching lightning strikes + flash + thunder impact on black (Screen)."""
    w, h, fps, dur = 1080, 1920, 60, 3.0
    frames = int(fps * dur)
    out = ANIM_DIR / "anim_16_雷电交加分形闪电劈落_LightningBolts_9x16_3s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps, audio_path=SFX_DIR / "sfx_19_重锤金属巨响定音_AnvilTitanHit.wav", audio_delay_ms=260)

    # Strike windows (start_frame, end_frame, seed, x_start)
    strikes = [(16, 32, 1601, 520), (36, 44, 1602, 540), (104, 120, 1603, 360), (124, 134, 1604, 700)]
    for i in range(frames):
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img)
        for s0, s1, sd, sx in strikes:
            if s0 <= i <= s1:
                p = (i - s0) / max(s1 - s0, 1)
                flash_lvl = int(95 * math.exp(-p * 3.8))
                if flash_lvl > 5:
                    d.rectangle((0, 0, w, h), fill=(int(flash_lvl * 0.7), int(flash_lvl * 0.85), flash_lvl))
                rng = np.random.default_rng(sd + (i - s0) // 4)
                draw_bolt(d, sx, 0, sx + float(rng.uniform(-180, 180)), h * 0.82, rng, width=7)
        proc.stdin.write(np.asarray(img, dtype=np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def main() -> None:
    build_trans_07_cloud_mist_matte()
    build_trans_08_whip_pan_blur()
    build_trans_09_shockwave_ripple()
    build_trans_10_diamond_grid_matte()
    build_trans_11_cinema_shutter_matte()
    build_trans_12_prism_flare()
    build_trans_13_fire_burn()
    build_trans_14_spiral_vortex_matte()
    build_trans_15_crt_shutdown()
    build_trans_16_liquid_ripple_matte()

    build_anim_07_rain_streaks()
    build_anim_08_snowfall_bokeh()
    build_anim_09_falling_petals()
    build_anim_10_god_rays()
    build_anim_11_rolling_fog()
    build_anim_12_fire_sparks()
    build_anim_13_anamorphic_flare()
    build_anim_14_anime_speed_lines()
    build_anim_15_progress_bar()
    build_anim_16_lightning_bolts()
    print("[OK] Rendered all 10 new V2 transitions & 10 new V2 weather/atmosphere animations.")


if __name__ == "__main__":
    main()
