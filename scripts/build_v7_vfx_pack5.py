#!/usr/bin/env python3
"""Render V7 Round-5 VFX pack:
- 16 new 60fps transitions (trans_73..trans_88, 8x 1920x1080 + 8x 1080x1920, 1.0-1.4s)
  ALL with bespoke stereo 48kHz 192k AAC procedural whoosh/impact SFX.
- 16 new 60fps VFX overlays (anim_73..anim_88, 8x 1920x1080 + 8x 1080x1920, 5.0s, pure black Screen/Add)
  PLUS 6 true Alpha-channel VP9 .webm (yuva420p) companions:
  anim_73 (PlumSnowMix), anim_77 (GoldMagicSpiral), anim_78 (EMPPulseRings),
  anim_79 (UnderwaterBubbles), anim_82 (LightningEdgeFrame), anim_83 (DiamondGlintsWide).

Strict rules:
- Brand-new script; never touches earlier scripts or trans_01..72 / anim_01..72.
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


# ==================== 16 NEW 60fps TRANSITIONS (trans_73..trans_88) ====================


def build_trans_73_golden_scroll_unfurl() -> str:
    """16:9 1920x1080 1.3s imperial scroll unfurling smoothly from center Luma Matte + paper fold SFX."""
    w, h, dur = 1920, 1080, 1.3
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    ax = np.abs(xx / rw - 0.5) * 2.0
    yn = yy / rh
    # Subtle organic deckle paper bow along vertical scroll rollers
    bow = 0.025 * np.sin(yn * math.pi) * (1.0 - ax * 0.5)

    out = TRANS_DIR / "trans_73_金色卷轴展开遮罩_GoldenScrollUnfurl_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                edge = -0.02 + 1.12 * t
                d = edge - (ax - bow * math.sin(math.pi * t))
                # Rolled-scroll cylindrical bevel gradient (strictly monotonic 0->1)
                val = 0.65 * smoothstep(-0.02, 0.03, d) + 0.35 * smoothstep(-0.01, 0.14, d)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "paper_fold", 7301, render)


def build_trans_74_ink_splash_vert_wipe() -> str:
    """9:16 1080x1920 1.3s bold splashing sumi-e ink top-to-bottom wipe Luma Matte + brush SFX."""
    w, h, dur = 1080, 1920, 1.3
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    fbm1 = make_tileable_fbm(rw, rh, seed=741)
    fbm2 = make_tileable_fbm(rw, rh, seed=742)
    # Splash drip fingers stretching vertically downward
    drips = 0.14 * np.sin(xn * math.pi * 7.0 + fbm2 * 3.5) * np.sin(xn * math.pi)
    ink_map = yn * 0.58 + fbm1 * 0.34 + fbm2 * 0.18 + drips

    out = TRANS_DIR / "trans_74_水墨泼洒竖向擦除遮罩_InkSplashVertWipe_LumaMatte_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                th = -0.18 + 1.48 * t
                val = 1.0 - smoothstep(th - 0.07, th + 0.07, ink_map)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "ink_brush", 7402, render)


def build_trans_75_neon_glass_shatter_9x16() -> str:
    """9:16 1080x1920 1.1s neon cyan/magenta shattered glass shards exploding radially on black (Screen + glass SFX)."""
    w, h, dur = 1080, 1920, 1.1
    cx, cy = w / 2.0, h / 2.0
    rng = np.random.default_rng(7503)

    n_sh = 70
    ang = rng.uniform(0.0, 2.0 * math.pi, n_sh)
    dist0 = rng.uniform(25.0, 220.0, n_sh)
    spd = rng.uniform(820.0, 1750.0, n_sh)
    sz = rng.uniform(42.0, 145.0, n_sh)
    spin = rng.uniform(-6.0, 6.0, n_sh)
    polys = []
    for k in range(n_sh):
        nv = int(rng.integers(3, 6))
        a = np.sort(rng.uniform(0.0, 2.0 * math.pi, nv))
        r = rng.uniform(0.45, 1.0, nv) * sz[k]
        polys.append([(math.cos(ai) * ri, math.sin(ai) * ri) for ai, ri in zip(a, r)])

    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    g_rad = np.sqrt(((gx - gw / 2.0) / (gw / 2.0)) ** 2 + ((gy - gh / 2.0) / (gh / 2.0)) ** 2)

    out = TRANS_DIR / "trans_75_霓虹玻璃碎裂光闪_NeonGlassShatter_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                proc.stdin.write(black)
                continue
            env = math.sin(math.pi * t) ** 0.72
            peak = math.exp(-((t - 0.48) / 0.12) ** 2)
            p = ease_in_out_cubic(t)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            for k in range(n_sh):
                dist = dist0[k] + spd[k] * (p ** 1.1)
                px = cx + math.cos(ang[k]) * dist
                py = cy + math.sin(ang[k]) * dist
                if px < -200 or px > w + 200 or py < -200 or py > h + 200:
                    continue
                rot = spin[k] * t
                ca, sa = math.cos(rot), math.sin(rot)
                pts = [(px + lx * ca - ly * sa, py + lx * sa + ly * ca) for lx, ly in polys[k]]
                d.polygon([(x - 8, y) for x, y in pts], outline=(255, 42, 195, int(225 * env)), width=3)
                d.polygon([(x + 8, y) for x, y in pts], outline=(0, 245, 255, int(225 * env)), width=3)
                d.polygon(pts, fill=(175, 228, 255, int(90 * env)), outline=(255, 255, 255, int(250 * env)), width=2)
            base_b = add_pil_bloom(img, radius=9.5, gain=0.86, scale=4)
            if peak > 0.02:
                arr = np.frombuffer(base_b, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
                gf = np.exp(-((g_rad / (0.45 + 1.05 * peak)) ** 2)) * peak
                glow = np.stack([gf * 0.96, gf * 0.85, gf * 1.12], axis=-1)
                glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
                proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())
            else:
                proc.stdin.write(base_b)

    return _run_transition_with_sfx(out, w, h, dur, "glass_shatter", 7503, render)


def build_trans_76_holo_data_stream_scan() -> str:
    """16:9 1920x1080 1.2s horizontal glowing holographic data streams & cyan laser scan on black (Screen, ZERO text)."""
    w, h, dur = 1920, 1080, 1.2
    rw, rh = 640, 360
    rng = np.random.default_rng(7604)
    n_rows = 45
    row_delay = rng.uniform(0.0, 0.25, n_rows).astype(np.float32)
    row_len = rng.uniform(0.24, 0.65, n_rows).astype(np.float32)
    row_c = rng.choice([0, 1, 2], size=n_rows)
    pal = np.array([[0.05, 0.95, 1.0], [0.45, 0.58, 1.0], [0.18, 1.0, 0.78]], dtype=np.float32)
    r_rgb = pal[row_c]
    xx = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]

    out = TRANS_DIR / "trans_76_全息数据流横向扫描_HoloDataStreamScan_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                frame = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.72
                heads = -0.20 + 1.65 * np.clip(p * 1.28 - row_delay, 0.0, 1.0)
                dist = heads[:, None] - xx
                dash = 0.55 + 0.45 * (np.sin(xx * 85.0 - t * 24.0) > 0).astype(np.float32)
                bar = np.where((dist >= 0) & (dist <= row_len[:, None]), np.exp(-dist / (row_len[:, None] * 0.45)) * dash, 0.0)
                tip = np.exp(-((dist / 0.022) ** 2))
                c_rows = (bar[:, :, None] * r_rgb[:, None, :] + tip[:, :, None] * 0.95) * env
                frame = np.repeat(c_rows, rh // n_rows, axis=0)
                # Sweeping vertical master scanner laser beam
                bx = -0.15 + 1.30 * p
                laser = np.exp(-(((xx - bx) / 0.025) ** 2)) * env
                frame += laser[:, :, None] * np.array([0.65, 0.96, 1.15], dtype=np.float32)
            proc.stdin.write(upscale_rgb(frame, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "sci_fi_scan", 7604, render)


def build_trans_77_flame_vortex_engulf() -> str:
    """16:9 1920x1080 1.3s swirling fiery vortex engulfing frame on black (Screen + film_burn SFX)."""
    w, h, dur = 1920, 1080, 1.3
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)
    fbm = make_tileable_fbm(rw, rh, seed=775)

    out = TRANS_DIR / "trans_77_火焰旋涡吞噬转场_FlameVortexEngulf_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                env = math.sin(math.pi * t) ** 0.78
                peak = math.exp(-((t - 0.50) / 0.16) ** 2)
                swirl = 0.5 + 0.5 * np.sin(ang * 4.0 + rad * 4.8 - t * 14.0 + fbm * 4.5)
                fire = (swirl * 0.75 + fbm * 0.55) * np.exp(-rad * 0.25) * env + peak * (0.72 + 0.40 * fbm)
                r = np.clip(fire * 1.48, 0, 1)
                g = np.clip((fire - 0.18) * 1.15, 0, 1)
                b = np.clip((fire - 0.52) * 1.15, 0, 1)
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "film_burn", 7705, render)


def build_trans_78_frost_bloom_radial_matte() -> str:
    """16:9 1920x1080 1.3s 6-fold crystalline frost flower radial spread Luma Matte + crystal SFX."""
    w, h, dur = 1920, 1080, 1.3
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn) / 2.15
    ang = np.arctan2(yn, xn)
    fbm = make_tileable_fbm(rw, rh, seed=786)
    # 6-axis hexagonal dendritic frost crystal arms
    dendrite = 0.22 * (np.abs(np.cos(3.0 * ang)) ** 0.85) + 0.10 * np.abs(np.sin(9.0 * ang + rad * 6.0))
    frost_map = rad * 0.78 - dendrite + fbm * 0.36

    out = TRANS_DIR / "trans_78_冰晶霜花辐射扩散遮罩_FrostBloomRadial_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                th = -0.28 + 1.54 * t
                val = 1.0 - smoothstep(th - 0.06, th + 0.06, frost_map)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "glass_shatter", 7806, render)


def build_trans_79_vintage_film_melt_white_9x16() -> str:
    """9:16 1080x1920 1.1s vertical 16mm cellulose film melt-to-white overexposure burn on black (Screen + film SFX)."""
    w, h, dur = 1080, 1920, 1.1
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    fbm = make_tileable_fbm(rw, rh, seed=797)

    out = TRANS_DIR / "trans_79_老电影胶片过曝融白_VintageFilmMeltWhite_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                env = math.sin(math.pi * t) ** 0.80
                peak = math.exp(-((t - 0.50) / 0.16) ** 2)
                blob = np.exp(-(((xn - 0.5) / (0.35 + 0.65 * peak)) ** 2 + ((yn - (0.25 + 0.5 * t)) / (0.40 + 0.65 * peak)) ** 2))
                melt = (blob * 0.90 * env + peak * 0.92) * (0.65 + 0.52 * fbm)
                r = np.clip(melt * 1.45, 0, 1)
                g = np.clip((melt - 0.14) * 1.25, 0, 1)
                b = np.clip((melt - 0.36) * 1.32, 0, 1)
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "film_burn", 7907, render)


def build_trans_80_prism_kaleido_flash_9x16() -> str:
    """9:16 1080x1920 1.1s vertical 6-fold rainbow crystal prism kaleidoscope flash on black (Screen + shimmer SFX)."""
    w, h, dur = 1080, 1920, 1.1
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rw / 2.0)
    yn = (yy - rh / 2.0) / (rw / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)
    sec = math.pi / 3.0

    out = TRANS_DIR / "trans_80_棱镜万花筒旋转闪切_PrismKaleidoFlash_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.78
                peak = math.exp(-((t - 0.50) / 0.13) ** 2)
                ar = ang + p * 2.2
                af = np.abs(((ar % sec) / sec) - 0.5) * 2.0
                kx, ky = rad * np.cos(af * math.pi / 3.0), rad * np.sin(af * math.pi / 3.0)

                def fac(sx: float) -> np.ndarray:
                    u1 = np.abs(np.sin((kx + sx) * 5.2 - p * 4.5))
                    u2 = np.abs(np.sin((ky - sx) * 5.2 + p * 3.8))
                    return np.exp(-((u1 * u2) / 0.16) ** 1.3) * np.exp(-rad * 0.28)

                cf = peak * np.exp(-((rad / 1.05) ** 2))
                rgb = np.stack([fac(0.10) * 1.15 * env + cf * 0.94, fac(0.0) * 0.95 * env + cf * 0.88, fac(-0.10) * 1.25 * env + cf * 1.02], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "shimmer_wind", 8008, render)


def build_trans_81_pulse_ripple_impact() -> str:
    """16:9 1920x1080 1.1s widescreen multi-ring lens shockwave pulse impact on black (Screen + boom SFX)."""
    w, h, dur = 1920, 1080, 1.1
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)

    out = TRANS_DIR / "trans_81_脉冲波纹镜头冲击_PulseRippleImpact_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.72
                peak = math.exp(-((t - 0.48) / 0.12) ** 2)
                r1 = p * 2.55
                ring_a = np.exp(-(((rad - r1) / 0.08) ** 2))
                ring_b = np.exp(-(((rad - r1 * 0.76) / 0.06) ** 2)) * 0.82
                ring_c = np.exp(-(((rad - r1 * 0.52) / 0.05) ** 2)) * 0.62
                core = np.exp(-((rad / (0.35 + 1.05 * peak)) ** 2)) * peak * 0.90
                r = (ring_a * 0.55 + ring_b * 0.95 + ring_c * 0.45) * env + core * 0.92
                g = (ring_a * 0.95 + ring_b * 0.88 + ring_c * 0.90) * env + core * 0.98
                b = (ring_a * 1.25 + ring_b * 1.15 + ring_c * 1.25) * env + core * 1.08
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "whoosh_impact", 8109, render)


def build_trans_82_stardust_galaxy_sweep() -> str:
    """16:9 1920x1080 1.3s diagonal cosmic Milky Way stardust ribbon sweeping frame on black (Screen + aurora SFX)."""
    w, h, dur = 1920, 1080, 1.3
    rng = np.random.default_rng(8210)
    n_p = 320
    p_off = rng.normal(0.0, 260.0, n_p)
    py0 = rng.uniform(-100.0, h + 100.0, n_p)
    rad = rng.choice([2.0, 3.5, 6.0, 10.0, 16.0], size=n_p, p=[0.38, 0.30, 0.18, 0.09, 0.05])
    ph = rng.uniform(0.0, 2.0 * math.pi, n_p)
    pal = [(168, 128, 255), (88, 198, 255), (255, 138, 232), (246, 250, 255)]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_p)]

    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    gdiag = (gx / gw) * 0.78 + (gy / gh) * 0.32
    g_fbm = make_tileable_fbm(gw, gh, seed=821)

    out = TRANS_DIR / "trans_82_星尘银河斜向横扫_StardustGalaxySweep_16x9_60fps.mp4"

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
                if px < -40 or px > w + 40:
                    continue
                py = (py0[k] + math.sin(t * 7.0 + ph[k]) * 70.0) % h
                r = float(rad[k])
                cr, cg, cb = cols[k]
                alp = int(np.clip(255 * env * (0.55 + 0.45 * math.sin(t * 16.0 + ph[k])), 0, 255))
                d.ellipse((px - r, py - r, px + r, py + r), fill=(cr, cg, cb, alp))
            base_b = add_pil_bloom(img, radius=9.5, gain=0.86, scale=4)
            arr = np.frombuffer(base_b, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            fn = -0.22 + 1.54 * p
            band = np.exp(-(((gdiag - fn) / 0.22) ** 2)) * (0.45 + 0.85 * np.roll(g_fbm, int(t * gw * 1.4), axis=1)) * env
            glow = np.stack([band * 0.72, band * 0.56, band * 1.22], axis=-1)
            glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())

    return _run_transition_with_sfx(out, w, h, dur, "aurora_sweep", 8210, render)


def build_trans_83_cyber_pixel_reassemble_9x16() -> str:
    """9:16 1080x1920 1.1s digital pixel strips tearing & reassembling Luma Matte + VHS tear SFX."""
    w, h, dur = 1080, 1920, 1.1
    rw, rh = 360, 640
    rng = np.random.default_rng(8311)
    tmap = np.zeros((rh, rw), dtype=np.float32)
    y = 0
    while y < rh:
        bh = int(rng.integers(14, 42))
        y1 = min(rh, y + bh)
        x = 0
        while x < rw:
            bw = int(rng.integers(24, 96))
            x1 = min(rw, x + bw)
            tmap[y:y1, x:x1] = (y / rh) * 0.42 + float(rng.uniform(0.0, 0.52))
            x = x1
        y = y1

    out = TRANS_DIR / "trans_83_赛博像素撕裂重组遮罩_CyberPixelReassemble_LumaMatte_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                cur = -0.04 + 1.08 * t
                val = (tmap <= cur).astype(np.float32)
                jenv = math.sin(math.pi * t) ** 1.3
                if jenv > 0.15 and (i % 2 == 0):
                    jr = np.random.default_rng(83000 + i)
                    for _ in range(12):
                        sy = int(jr.integers(0, rh - 18))
                        sh = int(jr.integers(8, 28))
                        dx = int(jr.integers(-55, 56) * jenv)
                        val[sy : sy + sh] = np.roll(val[sy : sy + sh], dx, axis=1)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "vhs_tear", 8311, render)


def build_trans_84_silk_curtain_reveal() -> str:
    """16:9 1920x1080 1.4s flowing billowing satin silk curtain unveiling Luma Matte + shimmer SFX."""
    w, h, dur = 1920, 1080, 1.4
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = TRANS_DIR / "trans_84_丝绸幕布飘逸揭幕遮罩_SilkCurtainReveal_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                # Graceful diagonal billow fold like lifting silk drapery
                ripple = (0.08 * np.sin(xn * math.pi * 4.0 - t * 8.0) + 0.04 * np.cos(yn * math.pi * 5.0 + t * 6.0)) * math.sin(math.pi * t)
                axis = (1.0 - yn) * 0.72 + xn * 0.34 + ripple
                front = -0.18 + 1.46 * t
                val = 1.0 - smoothstep(front - 0.14, front + 0.14, axis)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "shimmer_wind", 8412, render)


def build_trans_85_lightning_split_halves_9x16() -> str:
    """9:16 1080x1920 1.1s vertical lightning crack splitting 9:16 into two glowing energy halves on black (Screen + thunder SFX)."""
    w, h, dur = 1080, 1920, 1.1
    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    gxn = (gx - gw / 2.0) / (gw / 2.0)

    out = TRANS_DIR / "trans_85_闪电劈裂双半开合_LightningSplitHalves_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                proc.stdin.write(black)
                continue
            env = math.sin(math.pi * t) ** 0.68
            peak = math.exp(-((t - 0.48) / 0.12) ** 2)
            split_sep = max(0.0, (t - 0.38) / 0.62) ** 1.3 * (w * 0.52)
            rng = np.random.default_rng(85000 + i // 2)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            segs = 26
            base_x = [w * 0.5 + float(rng.uniform(-55, 55)) * (1.0 - 0.5 * (t > 0.5)) for _ in range(segs + 1)]
            for sign, col in [(-1.0, (0, 225, 255)), (1.0, (165, 82, 255))]:
                pts = [(base_x[s] + sign * split_sep, h * (s / segs)) for s in range(segs + 1)]
                d.line(pts, fill=(col[0], col[1], col[2], int(235 * env)), width=16, joint="curve")
                d.line(pts, fill=(240, 252, 255, int(255 * env)), width=6, joint="curve")
            base_b = add_pil_bloom(img, radius=11.0, gain=0.90, scale=4)
            arr = np.frombuffer(base_b, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            gap = np.exp(-((gxn / (0.15 + 0.95 * peak)) ** 2)) * peak
            glow = np.stack([gap * 0.78, gap * 0.94, gap * 1.12], axis=-1)
            glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())

    return _run_transition_with_sfx(out, w, h, dur, "thunder_flash", 8513, render)


def build_trans_86_chromatic_halo_push_9x16() -> str:
    """9:16 1080x1920 1.0s RGB chromatic optical halo zooming forward into prismatic white flash on black (Screen + whoosh SFX)."""
    w, h, dur = 1080, 1920, 1.0
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rw / 2.0)
    yn = (yy - rh / 2.0) / (rw / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)

    out = TRANS_DIR / "trans_86_光晕色散推进闪白_ChromaticHaloPush_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.75
                peak = math.exp(-((t - 0.50) / 0.14) ** 2)
                rr = 0.25 + 1.85 * p
                hr = np.exp(-(((rad - (rr + 0.14)) / 0.18) ** 2))
                hg = np.exp(-(((rad - rr) / 0.18) ** 2))
                hb = np.exp(-(((rad - (rr - 0.14)) / 0.18) ** 2))
                core = np.exp(-((rad / (0.45 + 1.35 * peak)) ** 2)) * peak
                rgb = np.stack([hr * 1.15 * env + core * 1.02, hg * 1.05 * env + core * 0.98, hb * 1.20 * env + core * 1.04], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "whoosh_impact", 8614, render)


def build_trans_87_drop_ripple_expand_matte() -> str:
    """16:9 1920x1080 1.3s crystal-clear concentric water-drop ripple reveal Luma Matte + water SFX."""
    w, h, dur = 1920, 1080, 1.3
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)

    out = TRANS_DIR / "trans_87_水滴涟漪中心扩散遮罩_DropRippleExpand_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                r_cur = -0.10 + 2.45 * t
                # Concentric ripple ring harmonics oscillating along expanding liquid rim
                mod = 0.08 * np.sin(rad * 18.0 - t * 18.0) * math.sin(math.pi * t)
                val = 1.0 - smoothstep(r_cur - 0.07, r_cur + 0.07, rad + mod)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "water_ripple", 8715, render)


def build_trans_88_dark_smoke_pullout_9x16() -> str:
    """9:16 1080x1920 1.2s turbulent dark smoke pulling rapidly outward from center Luma Matte + smoke SFX."""
    w, h, dur = 1080, 1920, 1.2
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rw / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    fbm1 = make_tileable_fbm(rw, rh, seed=881)
    fbm2 = make_tileable_fbm(rw, rh, seed=882)
    smoke_map = rad * 0.62 + fbm1 * 0.30 + fbm2 * 0.22

    out = TRANS_DIR / "trans_88_暗黑烟幕快速抽离遮罩_DarkSmokePullout_LumaMatte_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                th = -0.10 + 1.72 * t
                val = 1.0 - smoothstep(th - 0.14, th + 0.14, smoke_map)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "smoke_swell", 8816, render)


# ==================== 16 NEW 60fps VFX OVERLAYS (anim_73..anim_88 + 6 VP9 Alpha WebMs) ====================


def build_anim_73_plum_snow_mix_alpha() -> str:
    """9:16 1080x1920 5s crimson plum-blossom petals dancing with winter snow (Screen MP4 + VP9 Alpha WebM #1)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(7373)

    wrap_w, wrap_h = w + 160.0, h + 160.0
    n_p = 46
    px0 = rng.uniform(0, wrap_w, n_p)
    py0 = rng.uniform(0, wrap_h, n_p)
    pvy = rng.choice([1, 2], size=n_p, p=[0.68, 0.32])
    pvx = rng.choice([-1, 0], size=n_p, p=[0.6, 0.4])
    psway = rng.uniform(30, 95, n_p)
    pph = rng.uniform(0, 2 * math.pi, n_p)
    psz = rng.uniform(14, 30, n_p)
    pspin = rng.choice([-2, -1, 1, 2], size=n_p)
    pcols = [(236, 44, 72), (255, 76, 106), (212, 26, 58), (255, 118, 142)]
    pc = [pcols[int(c)] for c in rng.integers(0, len(pcols), n_p)]

    n_s = 95
    sx0 = rng.uniform(0, wrap_w, n_s)
    sy0 = rng.uniform(0, wrap_h, n_s)
    svy = rng.choice([1, 2], size=n_s, p=[0.65, 0.35])
    sr = rng.uniform(3.5, 11.0, n_s)
    sph = rng.uniform(0, 2 * math.pi, n_s)

    out_mp4 = ANIM_DIR / "anim_73_红梅花瓣飘雪混合叠加_PlumSnowMix_9x16_5s.mp4"
    out_webm = ANIM_DIR / "anim_73_红梅花瓣飘雪混合叠加_透明通道_9x16_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        # Falling white snow crystals
        for k in range(n_s):
            x = (sx0[k] - wrap_w * 0.5 * u + math.sin(2.0 * math.pi * u + sph[k]) * 38.0) % wrap_w - 80.0
            y = (sy0[k] + svy[k] * wrap_h * u) % wrap_h - 80.0
            r = float(sr[k])
            d.ellipse((x - r, y - r, x + r, y + r), fill=(242, 248, 255, 225))
        # Rounded oval plum-blossom petals
        for k in range(n_p):
            x = (px0[k] + pvx[k] * wrap_w * u + math.sin(2.0 * math.pi * u + pph[k]) * psway[k]) % wrap_w - 80.0
            y = (py0[k] + pvy[k] * wrap_h * u) % wrap_h - 80.0
            ang = 2.0 * math.pi * pspin[k] * u + pph[k]
            ca, sa = math.cos(ang), math.sin(ang)
            pitch = 0.40 + 0.60 * abs(math.cos(4.0 * math.pi * u + pph[k]))
            s = float(psz[k])
            pts = []
            for j in range(12):
                a = 2.0 * math.pi * j / 12.0
                lx, ly = math.cos(a) * s, math.sin(a) * s * 0.78 * pitch
                pts.append((x + lx * ca - ly * sa, y + lx * sa + ly * ca))
            cr, cg, cb = pc[k]
            d.polygon(pts, fill=(cr, cg, cb, 248), outline=(255, 195, 210, 245))

        wb, mb = add_rgba_bloom(rgba, radius=6.5, gain=0.48, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_74_cyber_neon_rain_9x16() -> str:
    """9:16 1080x1920 5s slanted electric-cyan & hot-magenta cyberpunk rain streaks on black (Screen, seamless)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(7474)

    wrap_w, wrap_h = w + 220.0, h + 260.0
    n_d = 210
    x0 = rng.uniform(0, wrap_w, n_d)
    y0 = rng.uniform(0, wrap_h, n_d)
    vy_cyc = rng.choice([4, 5, 6, 7], size=n_d)
    length = rng.uniform(55.0, 155.0, n_d)
    wid = rng.choice([2, 3, 4], size=n_d, p=[0.52, 0.36, 0.12])
    pal = [(0, 242, 255), (255, 48, 195), (145, 92, 255), (195, 250, 255)]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_d)]

    out = ANIM_DIR / "anim_74_赛博霓虹雨滴斜落叠加_CyberNeonRain_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(n_d):
            py = (y0[k] + vy_cyc[k] * wrap_h * u) % wrap_h - 130.0
            px = (x0[k] - vy_cyc[k] * 0.25 * wrap_w * u) % wrap_w - 110.0
            L = float(length[k])
            cr, cg, cb = cols[k]
            d.line((px, py, px - L * 0.16, py + L), fill=(cr, cg, cb, 210), width=int(wid[k]))
            d.ellipse((px - L * 0.16 - 3, py + L - 3, px - L * 0.16 + 3, py + L + 3), fill=(255, 255, 255, 235))
        proc.stdin.write(add_pil_bloom(img, radius=7.5, gain=0.72, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_75_golden_incense_smoke_9x16() -> str:
    """9:16 1080x1920 5s warm golden-tinted curling ancient incense smoke & gold motes on black (Screen, seamless)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    rng = np.random.default_rng(7575)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, 1.0 - yy / rh
    fbm1 = make_tileable_fbm(rw, rh, seed=751)
    fbm2 = make_tileable_fbm(rw, rh, seed=752)

    n_g = 48
    gx0 = rng.uniform(0.28 * rw, 0.72 * rw, n_g).astype(np.float32)
    gy0 = rng.uniform(0.0, rh, n_g).astype(np.float32)
    gph = rng.uniform(0, 2 * math.pi, n_g).astype(np.float32)

    out = ANIM_DIR / "anim_75_古风金色香炉袅袅青烟_GoldenIncenseSmoke_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        ph = 2.0 * math.pi * u
        t1 = np.roll(fbm1, int(-u * rh * 2), axis=0)
        t2 = np.roll(fbm2, int(-u * rh), axis=0)
        cx = 0.50 + 0.15 * np.sin(yn * 5.2 + ph) * (0.2 + yn) + (t1 - 0.5) * 0.14
        w_cur = 0.065 * (0.5 + 2.2 * yn)
        plume = np.exp(-(((xn - cx) / w_cur) ** 2)) * (0.50 + 0.72 * t2)
        vfade = smoothstep(0.0, 0.12, yn) * (1.0 - smoothstep(0.72, 0.99, yn))
        val = np.clip(plume * vfade * 0.85, 0.0, 1.0)
        canvas = np.stack([val * 1.06, val * 0.86, val * 0.52], axis=-1)

        for k in range(n_g):
            life = (gy0[k] / rh + u) % 1.0
            py = rh * (1.0 - life)
            px = gx0[k] + math.sin(ph * 2.0 + gph[k]) * 18.0
            amp = math.sin(math.pi * life) * 0.95
            pad = 6
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            gv = np.exp(-(((gx - px) ** 2 + (gy - py) ** 2) / 5.5)) * amp
            canvas[iy0:iy1, ix0:ix1] += gv[:, :, None] * np.array([1.2, 0.92, 0.42], dtype=np.float32)

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_76_milky_way_flow() -> str:
    """16:9 1920x1080 5s diagonal flowing Milky Way cosmic nebula band & twinkling stars on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(7676)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    fbm1 = make_tileable_fbm(rw, rh, seed=761)
    fbm2 = make_tileable_fbm(rw, rh, seed=762)
    band_d = np.abs((yn - (0.72 - 0.46 * xn)))
    band_env = np.exp(-((band_d / 0.28) ** 2))

    n_st = 140
    sx = rng.uniform(8, rw - 8, n_st).astype(np.float32)
    sy = rng.uniform(8, rh - 8, n_st).astype(np.float32)
    sr = rng.choice([1.2, 2.0, 3.4], size=n_st, p=[0.55, 0.32, 0.13]).astype(np.float32)
    sph = rng.uniform(0, 2 * math.pi, n_st).astype(np.float32)

    out = ANIM_DIR / "anim_76_银河星云光带流动叠加_MilkyWayFlow_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        s1 = int((u * rw) % rw)
        s2 = int((-u * rh) % rh)
        n1 = np.roll(fbm1, s1, axis=1)
        n2 = np.roll(np.roll(fbm2, s1, axis=1), s2, axis=0)
        neb = band_env * np.clip((n1 * 0.6 + n2 * 0.5 - 0.25) * 1.4, 0, 1) * 0.85
        canvas = np.stack([neb * (0.48 + 0.55 * n2), neb * (0.42 + 0.45 * n1), neb * 1.18], axis=-1)

        for k in range(n_st):
            px = (sx[k] + rw * 0.10 * u) % rw
            py = sy[k]
            tw = 0.45 + 0.55 * math.sin(4.0 * math.pi * u + sph[k])
            r = float(sr[k])
            pad = int(r * 2.5) + 2
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            gv = np.exp(-(((gx - px) ** 2 + (gy - py) ** 2) / (r * r)) * 1.6) * tw
            canvas[iy0:iy1, ix0:ix1] += gv[:, :, None] * np.array([0.92, 0.96, 1.12], dtype=np.float32)

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_77_gold_magic_spiral_alpha() -> str:
    """9:16 1080x1920 5s dual counter-winding golden magic particle helices rising (Screen MP4 + VP9 Alpha WebM #2)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(7777)

    n_p = 150
    y0 = rng.uniform(0.0, 1.0, n_p)
    strand = rng.choice([0, 1], size=n_p)
    r_jit = rng.uniform(-42.0, 42.0, n_p)
    sz = rng.uniform(4.0, 15.0, n_p)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_p)

    out_mp4 = ANIM_DIR / "anim_77_金色魔法粒子螺旋升腾_GoldMagicSpiral_9x16_5s.mp4"
    out_webm = ANIM_DIR / "anim_77_金色魔法粒子螺旋升腾_透明通道_9x16_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")

        # Continuous glowing golden helical light threads
        for s_off, col in [(0.0, (255, 206, 72)), (math.pi, (255, 236, 148))]:
            pts = []
            for s in range(72):
                f = s / 71.0
                ang = f * 4.0 * math.pi - u * 4.0 * math.pi + s_off
                rad = 240.0 + 95.0 * math.sin(math.pi * f)
                pts.append((w * 0.5 + math.cos(ang) * rad, h * (1.0 - f)))
            d.line(pts, fill=(col[0], col[1], col[2], 195), width=6, joint="curve")

        # Rising sparkling golden magic orbs along both strands
        for k in range(n_p):
            life = (y0[k] + u) % 1.0
            ang = life * 4.0 * math.pi - u * 4.0 * math.pi + (math.pi if strand[k] else 0.0)
            rad = 240.0 + 95.0 * math.sin(math.pi * life) + r_jit[k]
            px = w * 0.5 + math.cos(ang) * rad
            py = h * (1.0 - life)
            depth = 0.5 + 0.5 * math.sin(ang)
            r = float(sz[k]) * (0.65 + 0.55 * depth)
            alp = int(255 * math.sin(math.pi * life) * (0.55 + 0.45 * depth))
            d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 224, 118, alp))
            if r > 8.0:
                d.ellipse((px - r * 0.45, py - r * 0.45, px + r * 0.45, py + r * 0.45), fill=(255, 255, 240, alp))

        wb, mb = add_rgba_bloom(rgba, radius=9.5, gain=0.84, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_78_emp_pulse_rings_alpha() -> str:
    """16:9 1920x1080 5s high-energy electromagnetic pulse concentric rings (Screen MP4 + VP9 Alpha WebM #3)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0

    out_mp4 = ANIM_DIR / "anim_78_高能电磁脉冲光环叠加_EMPPulseRings_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_78_高能电磁脉冲光环叠加_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")

        # 4 staggered high-energy EMP shockwave rings with full opaque core plateau
        for k in range(4):
            wp = (u * 2.0 + k / 4.0) % 1.0
            r = 55.0 + wp * 560.0
            fade = min(1.0, wp * 8.0) * min(1.0, ((1.0 - wp) * 1.65) ** 0.9)
            alp = int(255 * fade)
            col = (0, 236, 255, alp) if k % 2 == 0 else (72, 148, 255, alp)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=10)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(235, 252, 255, alp), width=4)
            # 12 radial EMP discharge ticks riding along ring circumference
            for t_idx in range(12):
                a = 2.0 * math.pi * t_idx / 12.0 + u * math.pi * (1 if k % 2 == 0 else -1)
                d.line((cx + math.cos(a) * (r - 18), cy + math.sin(a) * (r - 18), cx + math.cos(a) * (r + 18), cy + math.sin(a) * (r + 18)), fill=(220, 250, 255, alp), width=4)

        # Central pulsing EMP emitter ring
        cr = 52.0 + 14.0 * math.sin(8.0 * math.pi * u)
        d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), outline=(255, 255, 255, 255), width=6)

        wb, mb = add_rgba_bloom(rgba, radius=10.5, gain=0.86, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_79_underwater_bubbles_alpha() -> str:
    """16:9 1920x1080 5s rising crystal underwater bubble clusters (Screen MP4 + VP9 Alpha WebM #4)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(7979)

    wrap_h = h + 220.0
    n_b = 76
    x0 = rng.uniform(60.0, w - 60.0, n_b)
    y0 = rng.uniform(0.0, wrap_h, n_b)
    vy_cyc = rng.choice([1, 2], size=n_b, p=[0.65, 0.35])
    sway = rng.uniform(16.0, 55.0, n_b)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_b)
    rad = rng.uniform(12.0, 52.0, n_b)

    out_mp4 = ANIM_DIR / "anim_79_水下上升气泡群光斑_UnderwaterBubbles_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_79_水下上升气泡群光斑_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        for k in range(n_b):
            px = x0[k] + math.sin(2.0 * math.pi * u * 2.0 + ph[k]) * sway[k]
            py = (y0[k] - vy_cyc[k] * wrap_h * u) % wrap_h - 110.0
            r = float(rad[k])
            d.ellipse((px - r, py - r, px + r, py + r), fill=(115, 224, 255, 55), outline=(195, 246, 255, 238), width=max(2, int(r * 0.09)))
            sr = max(3.0, r * 0.24)
            d.ellipse((px - r * 0.35 - sr, py - r * 0.35 - sr * 0.72, px - r * 0.35 + sr, py - r * 0.35 + sr * 0.72), fill=(255, 255, 255, 255))

        wb, mb = add_rgba_bloom(rgba, radius=7.5, gain=0.68, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_80_warm_orange_light_leak() -> str:
    """16:9 1920x1080 5s organic cinema warm-orange & amber edge light leaks on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    fbm = make_tileable_fbm(rw, rh, seed=808)

    out = ANIM_DIR / "anim_80_电影胶片漏光暖橙渐变_WarmOrangeLightLeak_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        ph = 2.0 * math.pi * (i / frames)
        b1 = np.exp(-(((xn - (0.08 + 0.14 * math.sin(ph))) / 0.36) ** 2 + ((yn - (0.38 + 0.25 * math.cos(ph))) / 0.52) ** 2)) * (0.55 + 0.45 * math.sin(ph))
        b2 = np.exp(-(((xn - (0.92 - 0.12 * math.cos(ph))) / 0.34) ** 2 + ((yn - (0.62 - 0.24 * math.sin(ph))) / 0.48) ** 2)) * (0.55 + 0.45 * math.cos(ph))
        b3 = np.exp(-(((xn - (0.5 + 0.32 * math.sin(ph))) / 0.42) ** 2 + ((yn - 0.06) / 0.30) ** 2)) * 0.65
        tex = 0.72 + 0.38 * fbm
        r = (b1 * 1.15 + b2 * 1.05 + b3 * 0.95) * tex
        g = (b1 * 0.52 + b2 * 0.38 + b3 * 0.68) * tex
        b = (b1 * 0.12 + b2 * 0.08 + b3 * 0.24) * tex
        proc.stdin.write(upscale_rgb(np.stack([r, g, b], axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_81_aurora_wave_curtain_9x16() -> str:
    """9:16 1080x1920 5s vertical shimmering emerald-aqua-violet aurora light curtains on black (Screen, seamless)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = ANIM_DIR / "anim_81_极光波纹动态光幕叠加_AuroraWaveCurtain_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        ph = 2.0 * math.pi * (i / frames)
        y1 = 0.34 + 0.09 * np.sin(xn * 5.5 + ph) + 0.04 * np.cos(xn * 10.0 - ph)
        dy1 = yn - y1
        c1 = np.where(dy1 < 0, np.exp(-((dy1 / 0.22) ** 2)), np.exp(-((dy1 / 0.045) ** 2)))
        r1 = 0.55 + 0.45 * (0.5 + 0.5 * np.sin(xn * 36.0 + ph * 2.0)) ** 1.6
        a1 = c1 * r1

        y2 = 0.48 + 0.08 * np.cos(xn * 4.8 - ph)
        dy2 = yn - y2
        c2 = np.where(dy2 < 0, np.exp(-((dy2 / 0.20) ** 2)), np.exp(-((dy2 / 0.05) ** 2)))
        a2 = c2 * (0.55 + 0.45 * (0.5 + 0.5 * np.cos(xn * 30.0 - ph * 2.0)) ** 1.6) * 0.82

        alt = np.clip(-dy1 / 0.26, 0, 1)
        vf = smoothstep(0.0, 0.08, yn) * (1.0 - smoothstep(0.62, 0.82, yn))
        r = (a1 * (0.14 + 0.60 * alt) + a2 * 0.72) * vf * 0.88
        g = (a1 * (1.08 - 0.45 * alt) + a2 * 0.44) * vf * 0.88
        b = (a1 * (0.64 + 0.42 * alt) + a2 * 1.15) * vf * 0.88
        proc.stdin.write(upscale_rgb(np.stack([r, g, b], axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_82_lightning_edge_frame_alpha() -> str:
    """16:9 1920x1080 5s widescreen crackling high-voltage electric lightning border frame (Screen MP4 + VP9 Alpha WebM #5)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)

    out_mp4 = ANIM_DIR / "anim_82_闪电高压电流边缘画框_LightningEdgeFrame_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_82_闪电高压电流边缘画框_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    def arc(d: ImageDraw.ImageDraw, x0: float, y0: float, x1: float, y1: float, rng: np.random.Generator, col: tuple, wid: int) -> None:
        segs = 22
        pts = [(x0, y0)]
        for s in range(1, segs):
            f = s / segs
            jit = math.sin(math.pi * f) * 52.0
            pts.append((x0 + (x1 - x0) * f + float(rng.uniform(-jit * 0.5, jit * 0.5)), y0 + (y1 - y0) * f + float(rng.uniform(-jit * 0.5, jit * 0.5))))
        pts.append((x1, y1))
        d.line(pts, fill=(col[0], col[1], col[2], 235), width=wid * 2, joint="curve")
        d.line(pts, fill=(242, 253, 255, 255), width=max(3, wid // 2), joint="curve")

    wb, mb = b"", b""
    for i in range(frames):
        if i % 2 == 0:
            rng = np.random.default_rng(82000 + i // 2)
            rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(rgba, "RGBA")
            arc(d, 56, 48, w - 56, 48, rng, (0, 232, 255), 6)
            arc(d, 56, h - 48, w - 56, h - 48, rng, (168, 76, 255), 6)
            arc(d, 56, 48, 56, h - 48, rng, (48, 198, 255), 6)
            arc(d, w - 56, 48, w - 56, h - 48, rng, (215, 72, 255), 6)
            wb, mb = add_rgba_bloom(rgba, radius=10.5, gain=0.88, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_83_diamond_glints_wide_alpha() -> str:
    """16:9 1920x1080 5s widescreen luxury sparkling 8-point diamond star glints (Screen MP4 + VP9 Alpha WebM #6)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(8383)

    n_g = 72
    gx = rng.uniform(70.0, w - 70.0, n_g)
    gy = rng.uniform(60.0, h - 60.0, n_g)
    sz = rng.uniform(22.0, 82.0, n_g)
    cyc = rng.choice([1, 2, 3], size=n_g, p=[0.35, 0.45, 0.20])
    ph = rng.uniform(0.0, 2.0 * math.pi, n_g)
    rot0 = rng.uniform(0.0, math.pi / 4.0, n_g)
    pal = [(255, 255, 255), (212, 245, 255), (255, 242, 198), (242, 222, 255)]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_g)]

    out_mp4 = ANIM_DIR / "anim_83_横屏璀璨钻石星芒闪烁_DiamondGlintsWide_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_83_横屏璀璨钻石星芒闪烁_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        for k in range(n_g):
            flash = (0.5 + 0.5 * math.sin(2.0 * math.pi * cyc[k] * u + ph[k])) ** 3.0
            if flash < 0.08:
                continue
            s = float(sz[k]) * (0.38 + 0.85 * flash)
            ang = rot0[k] + u * math.pi * 0.5 * (1 if k % 2 == 0 else -1)
            alp = int(255 * flash)
            px, py = float(gx[k]), float(gy[k])
            cr, cg, cb = cols[k]
            for sc, a_off, wf in [(1.0, 0.0, 0.13), (0.58, math.pi / 4.0, 0.10)]:
                L, hw = s * sc, max(2.2, s * sc * wf)
                for j in range(2):
                    a = ang + a_off + j * (math.pi / 2.0)
                    ca, sa = math.cos(a), math.sin(a)
                    tx, ty = -sa, ca
                    d.polygon([(px + ca * L, py + sa * L), (px + tx * hw, py + ty * hw), (px - ca * L, py - sa * L), (px - tx * hw, py - ty * hw)], fill=(cr, cg, cb, alp))
            r0 = max(3.5, s * 0.15)
            d.ellipse((px - r0, py - r0, px + r0, py + r0), fill=(255, 255, 255, alp))

        wb, mb = add_rgba_bloom(rgba, radius=9.0, gain=0.82, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_84_abstract_ink_mist_9x16() -> str:
    """9:16 1080x1920 5s vertical seamless drifting ink-wash silver cloud mist framing top & bottom on black (Screen)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    fbm1 = make_tileable_fbm(rw, rh, seed=841)
    fbm2 = make_tileable_fbm(rw, rh, seed=842)
    yn = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    mask = np.clip(np.maximum(((yn - 0.56) / 0.44).clip(0, 1) ** 1.35, ((0.30 - yn) / 0.30).clip(0, 1) ** 1.65 * 0.72), 0, 1)

    out = ANIM_DIR / "anim_84_抽象水墨云雾飘散叠加_AbstractInkMist_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        s1 = int((u * rw) % rw)
        s2 = int((-u * rw) % rw)
        layer = np.roll(fbm1, s1, axis=1) * 0.58 + np.roll(fbm2, s2, axis=1) * 0.50
        mist = np.clip((layer - 0.28) * 1.75, 0.0, 1.0) * mask * (0.86 + 0.14 * math.sin(2.0 * math.pi * u)) * 0.90
        proc.stdin.write(upscale_rgb(np.stack([mist * 0.90, mist * 0.96, mist * 1.02], axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_85_neon_speed_frame_9x16() -> str:
    """9:16 1080x1920 5s neon cyan & hot-magenta radial speed-line energy burst frame on black (Screen)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0

    out = ANIM_DIR / "anim_85_霓虹速度线爆发能量框_NeonSpeedFrame_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)
    cached = b""
    for i in range(frames):
        if i % 3 == 0:
            rng = np.random.default_rng(85000 + i // 3)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            for k in range(110):
                ang = 2.0 * math.pi * k / 110.0 + float(rng.uniform(-0.02, 0.02))
                r_in = float(rng.uniform(370, 560))
                r_out = 1280.0
                hw = float(rng.uniform(0.005, 0.015))
                p0 = (cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in * 1.42)
                p1 = (cx + math.cos(ang - hw) * r_out, cy + math.sin(ang - hw) * r_out * 1.42)
                p2 = (cx + math.cos(ang + hw) * r_out, cy + math.sin(ang + hw) * r_out * 1.42)
                col = (0, 240, 255, 225) if k % 2 == 0 else (255, 52, 205, 225)
                d.polygon([p0, p1, p2], fill=col)
            cached = add_pil_bloom(img, radius=8.5, gain=0.78, scale=4)
        proc.stdin.write(cached)

    close_ffmpeg(proc, out)
    return out.name


def build_anim_86_warm_candle_fireflies_16x9() -> str:
    """16:9 1920x1080 5s cozy warm flickering golden candlelight & firefly sparks on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(8686)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    n_f = 88
    cx0 = rng.uniform(25, rw - 25, n_f).astype(np.float32)
    cy0 = rng.uniform(25, rh - 25, n_f).astype(np.float32)
    ax = rng.uniform(14, 48, n_f).astype(np.float32)
    ay = rng.uniform(10, 34, n_f).astype(np.float32)
    ph = rng.uniform(0, 2 * math.pi, n_f).astype(np.float32)
    rad = rng.choice([2.2, 3.8, 6.5, 11.5], size=n_f, p=[0.38, 0.32, 0.20, 0.10]).astype(np.float32)

    out = ANIM_DIR / "anim_86_暖金烛光萤火飘浮叠加_WarmCandleFireflies_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        pg = 2.0 * math.pi * u
        flick = 0.80 + 0.12 * math.sin(pg * 5.0) + 0.08 * math.cos(pg * 8.0)
        glow = np.exp(-(((xn - 0.5) / 0.62) ** 2 + ((yn - 0.94) / 0.42) ** 2)) * 0.48 * flick
        canvas = np.stack([glow * 1.15, glow * 0.56, glow * 0.14], axis=-1)

        for k in range(n_f):
            px = cx0[k] + math.sin(pg + ph[k]) * ax[k]
            py = cy0[k] + math.cos(pg + ph[k] * 1.3) * ay[k]
            pulse = 0.25 + 0.85 * ((0.5 + 0.5 * math.sin(2.0 * pg + ph[k])) ** 1.8)
            r = float(rad[k])
            pad = int(r * 3.4) + 2
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            d2 = ((gx - px) ** 2 + (gy - py) ** 2) / (r * r)
            gv = (np.exp(-d2 * 2.0) + np.exp(-d2 * 0.35) * 0.35) * pulse
            canvas[iy0:iy1, ix0:ix1] += gv[:, :, None] * np.array([1.15, 0.78, 0.24], dtype=np.float32)

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_87_holo_radar_grid_wave() -> str:
    """16:9 1920x1080 5s sci-fi holographic square grid illuminated by expanding radial sonar wave rings on black (Screen, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    rad = np.sqrt(((xx - rw / 2.0) / (rh / 2.0)) ** 2 + ((yy - rh / 2.0) / (rh / 2.0)) ** 2)
    gx = np.abs(np.sin(xn * math.pi * 24.0))
    gy = np.abs(np.sin(yn * math.pi * 14.0))
    grid = np.maximum(np.exp(-((gx / 0.08) ** 2)), np.exp(-((gy / 0.08) ** 2)))
    nodes = np.exp(-((gx / 0.14) ** 2)) * np.exp(-((gy / 0.14) ** 2))

    out = ANIM_DIR / "anim_87_全息雷达网格扫描波_HoloRadarGridWave_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        wave = np.zeros((rh, rw), dtype=np.float32)
        for k in range(3):
            wp = (u * 2.0 + k / 3.0) % 1.0
            r0 = wp * 2.35
            fade = (1.0 - wp) * min(1.0, wp * 8.0)
            wave += np.exp(-(((rad - r0) / 0.12) ** 2)) * fade
        lit = grid * (0.14 + 1.15 * wave) + nodes * (0.25 + 1.35 * wave) + wave * 0.25
        rgb = np.stack([lit * 0.18, lit * 0.88, lit * 1.18], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_88_retro_crt_film_frame_9x16() -> str:
    """9:16 1080x1920 5s vertical retro CRT phosphor scanlines, vintage film border & gentle tracking sheen on black (Screen, ZERO text)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    rng = np.random.default_rng(8888)
    yy = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    scan = (np.arange(rh) % 3 == 0).astype(np.float32)[:, None, None]

    # Rounded retro CRT bevel rim highlight mask
    m_img = Image.new("L", (rw, rh), 0)
    md = ImageDraw.Draw(m_img)
    md.rounded_rectangle((12, 16, rw - 12, rh - 16), radius=28, outline=255, width=4)
    rim = np.asarray(m_img, dtype=np.float32) / 255.0

    out = ANIM_DIR / "anim_88_复古CRT噪点胶片边框_RetroCRTFilmFrame_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        noise = np.repeat(rng.uniform(0.0, 0.08, (rh, rw // 2)).astype(np.float32), 2, axis=1)
        # Smooth rolling phosphor refresh scan bar
        bar_y = (u * 2.0) % 1.0
        bar = np.exp(-(((yy - bar_y) / 0.045) ** 2)) * 0.16
        base = noise + bar + scan[:, :, 0] * 0.055
        canvas = np.stack([base * 0.94 + rim * 0.58, base * 1.00 + rim * 0.72, base * 1.08 + rim * 0.85], axis=-1)
        # Brief subtle RGB horizontal dropout streaks
        for _ in range(int(rng.integers(1, 4))):
            dy = int(rng.integers(24, rh - 24))
            dx0 = int(rng.integers(16, rw - 70))
            dx1 = min(rw - 16, dx0 + int(rng.integers(35, 160)))
            canvas[dy : dy + 2, dx0:dx1, :] += np.array([0.45, 0.52, 0.58], dtype=np.float32)
        canvas *= 1.0 - 0.25 * scan
        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


TASKS: dict[str, Callable[[], str]] = {
    "trans_73": build_trans_73_golden_scroll_unfurl,
    "trans_74": build_trans_74_ink_splash_vert_wipe,
    "trans_75": build_trans_75_neon_glass_shatter_9x16,
    "trans_76": build_trans_76_holo_data_stream_scan,
    "trans_77": build_trans_77_flame_vortex_engulf,
    "trans_78": build_trans_78_frost_bloom_radial_matte,
    "trans_79": build_trans_79_vintage_film_melt_white_9x16,
    "trans_80": build_trans_80_prism_kaleido_flash_9x16,
    "trans_81": build_trans_81_pulse_ripple_impact,
    "trans_82": build_trans_82_stardust_galaxy_sweep,
    "trans_83": build_trans_83_cyber_pixel_reassemble_9x16,
    "trans_84": build_trans_84_silk_curtain_reveal,
    "trans_85": build_trans_85_lightning_split_halves_9x16,
    "trans_86": build_trans_86_chromatic_halo_push_9x16,
    "trans_87": build_trans_87_drop_ripple_expand_matte,
    "trans_88": build_trans_88_dark_smoke_pullout_9x16,
    "anim_73": build_anim_73_plum_snow_mix_alpha,
    "anim_74": build_anim_74_cyber_neon_rain_9x16,
    "anim_75": build_anim_75_golden_incense_smoke_9x16,
    "anim_76": build_anim_76_milky_way_flow,
    "anim_77": build_anim_77_gold_magic_spiral_alpha,
    "anim_78": build_anim_78_emp_pulse_rings_alpha,
    "anim_79": build_anim_79_underwater_bubbles_alpha,
    "anim_80": build_anim_80_warm_orange_light_leak,
    "anim_81": build_anim_81_aurora_wave_curtain_9x16,
    "anim_82": build_anim_82_lightning_edge_frame_alpha,
    "anim_83": build_anim_83_diamond_glints_wide_alpha,
    "anim_84": build_anim_84_abstract_ink_mist_9x16,
    "anim_85": build_anim_85_neon_speed_frame_9x16,
    "anim_86": build_anim_86_warm_candle_fireflies_16x9,
    "anim_87": build_anim_87_holo_radar_grid_wave,
    "anim_88": build_anim_88_retro_crt_film_frame_9x16,
}


def _run_task(key: str) -> tuple[str, str, float]:
    t0 = time.perf_counter()
    fname = TASKS[key]()
    return key, fname, time.perf_counter() - t0


def main() -> int:
    parser = argparse.ArgumentParser(description="Render V7 Round-5 transitions (trans_73..88) & animations (anim_73..88 + 6 Alpha WebMs).")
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

    print(f"[OK] Rendered {len(selected)} V7 Round-5 tasks (32 MP4s + 6 VP9 Alpha WebMs when full) in {time.perf_counter() - t_start:.1f}s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
