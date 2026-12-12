#!/usr/bin/env python3
"""Render V8 Round-6 Milestone-100 VFX pack:
- 12 new 60fps transitions (trans_89..trans_100, 6x 1920x1080 + 6x 1080x1920, 1.0-1.4s)
  ALL with bespoke stereo 48kHz 192k AAC procedural whoosh/impact SFX -> 100 total transitions!
- 12 new 60fps VFX overlays (anim_89..anim_100, 6x 1920x1080 + 6x 1080x1920, 5.0s, pure black Screen/Add)
  PLUS 6 true Alpha-channel VP9 .webm (yuva420p) companions -> 100 total anim MP4s + 25 Alpha WebMs!:
  anim_89 (GoldLeafRain), anim_90 (CyberHoloDataRing), anim_91 (PeachBlossomSwirl),
  anim_93 (ChampagneSilkRibbon), anim_95 (NeonPlasmaOrb), anim_98 (InkBambooSway).

Strict rules:
- Brand-new script; never touches earlier scripts or trans_01..88 / anim_01..88.
- Strictly ZERO people, ZERO fixed text/watermarks, ZERO vocals.
- Every MP4 encoded via /opt/homebrew/bin/ffmpeg with:
  -c:v libx264 -pix_fmt yuv420p -profile:v high -crf 18 -movflags +faststart
  (and -c:a aac -b:a 192k -ar 48000 on all 12 transitions).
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


# ==================== 12 NEW 60fps TRANSITIONS (trans_89..trans_100) ====================


def build_trans_89_ink_mountain_scroll() -> str:
    """16:9 1920x1080 1.4s sumi-e mountain ridge ink scroll wipe Luma Matte + brush SFX."""
    w, h, dur = 1920, 1080, 1.4
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    fbm = make_tileable_fbm(rw, rh, seed=891)
    # Layered Chinese shanshui mountain-ridge profile sweeping across screen
    ridge = 0.14 * np.sin(yn * math.pi * 3.5 + 0.6) + 0.08 * np.cos(yn * math.pi * 8.0) + fbm * 0.24
    scroll_map = xn * 0.72 + ridge

    out = TRANS_DIR / "trans_89_水墨山水卷轴擦除遮罩_InkMountainScroll_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                th = -0.20 + 1.48 * t
                val = 1.0 - smoothstep(th - 0.10, th + 0.10, scroll_map)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "ink_brush", 8901, render)


def build_trans_90_black_gold_diamond_gate() -> str:
    """9:16 1080x1920 1.2s luxury molten-gold diamond light portal parting symmetrically on black (Screen + shimmer SFX)."""
    w, h, dur = 1080, 1920, 1.2
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    ax = np.abs(xx - rw / 2.0) / (rw / 2.0)
    ay = np.abs(yy - rh / 2.0) / (rh / 2.0)
    dia = ax * 0.85 + ay * 0.85

    out = TRANS_DIR / "trans_90_奢华黑金菱形光门转场_BlackGoldDiamondGate_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.72
                peak = math.exp(-((t - 0.50) / 0.13) ** 2)
                r0 = p * 1.95
                edge1 = np.exp(-(((dia - r0) / 0.065) ** 2))
                edge2 = np.exp(-(((dia - r0 * 0.78) / 0.045) ** 2)) * 0.78
                glow = np.exp(-(((dia - r0) / 0.24) ** 2)) * 0.65
                core = np.exp(-((dia / (0.35 + 1.05 * peak)) ** 2)) * peak
                r = (edge1 * 1.20 + edge2 * 1.05 + glow * 1.05) * env + core * 1.08
                g = (edge1 * 0.96 + edge2 * 0.84 + glow * 0.72) * env + core * 0.92
                b = (edge1 * 0.45 + edge2 * 0.36 + glow * 0.20) * env + core * 0.52
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "shimmer_wind", 9002, render)


def build_trans_91_cyber_holo_slice_echo() -> str:
    """16:9 1920x1080 1.1s staggered holographic RGB slice echoes sweeping frame on black (Screen + sci-fi SFX)."""
    w, h, dur = 1920, 1080, 1.1
    rw, rh = 640, 360
    rng = np.random.default_rng(9103)
    n_sl = 18
    sl_h = rh // n_sl
    sl_dir = rng.choice([-1.0, 1.0], size=n_sl)
    sl_off = rng.uniform(0.0, 0.22, size=n_sl)
    xx = np.linspace(0.0, 1.0, rw, dtype=np.float32)

    out = TRANS_DIR / "trans_91_赛博全息切片重影转场_CyberHoloSliceEcho_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                frame = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                env = math.sin(math.pi * t) ** 0.72
                peak = math.exp(-((t - 0.50) / 0.11) ** 2)
                frame = np.zeros((rh, rw, 3), dtype=np.float32)
                for s in range(n_sl):
                    y0, y1 = s * sl_h, min(rh, (s + 1) * sl_h)
                    p = ease_in_out_cubic(np.clip(t * 1.24 - sl_off[s], 0.0, 1.0))
                    pos = (-0.25 + 1.50 * p) if sl_dir[s] > 0 else (1.25 - 1.50 * p)
                    # Triple RGB holographic echo trails per slice
                    rc = np.exp(-(((xx - (pos + 0.08)) / 0.12) ** 2))
                    gc = np.exp(-(((xx - pos) / 0.10) ** 2))
                    bc = np.exp(-(((xx - (pos - 0.08)) / 0.12) ** 2))
                    frame[y0:y1, :, 0] = (rc * 1.05 + peak * 0.55) * env
                    frame[y0:y1, :, 1] = (gc * 0.92 + peak * 0.85) * env
                    frame[y0:y1, :, 2] = (bc * 1.20 + peak * 0.98) * env
            proc.stdin.write(upscale_rgb(frame, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "sci_fi_scan", 9103, render)


def build_trans_92_dreamy_iris_aperture_9x16() -> str:
    """9:16 1080x1920 1.2s ultra-silky feathered dream-lens circular aperture Luma Matte + shimmer SFX."""
    w, h, dur = 1080, 1920, 1.2
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rw / 2.0)
    yn = (yy - rh / 2.0) / (rw / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    max_r = math.sqrt(1.0 + (rh / rw) ** 2) + 0.35

    out = TRANS_DIR / "trans_92_梦幻柔焦光圈开合遮罩_DreamyIrisAperture_LumaMatte_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                r_cur = -0.18 + (max_r + 0.36) * t
                val = 1.0 - smoothstep(r_cur - 0.28, r_cur + 0.28, rad)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "shimmer_wind", 9204, render)


def build_trans_93_flame_spark_blast() -> str:
    """16:9 1920x1080 1.1s explosive radial plasma fire & 240 white-hot sparks on black (Screen + impact SFX)."""
    w, h, dur = 1920, 1080, 1.1
    cx, cy = w / 2.0, h / 2.0
    rng = np.random.default_rng(9305)
    n_sp = 240
    ang = rng.uniform(0.0, 2.0 * math.pi, n_sp)
    spd = rng.uniform(620.0, 1950.0, n_sp)
    sz = rng.uniform(3.0, 12.0, n_sp)
    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    g_rad = np.sqrt(((gx - gw / 2.0) / (gh / 2.0)) ** 2 + ((gy - gh / 2.0) / (gh / 2.0)) ** 2)
    g_fbm = make_tileable_fbm(gw, gh, seed=935)

    out = TRANS_DIR / "trans_93_烈焰星火爆炸清屏转场_FlameSparkBlast_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                proc.stdin.write(black)
                continue
            env = math.sin(math.pi * t) ** 0.70
            peak = math.exp(-((t - 0.46) / 0.13) ** 2)
            p = ease_in_out_cubic(t)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            for k in range(n_sp):
                r1 = spd[k] * (p ** 0.92)
                r0 = max(0.0, r1 - 95.0 * env)
                ca, sa = math.cos(ang[k]), math.sin(ang[k])
                d.line((cx + ca * r0, cy + sa * r0, cx + ca * r1, cy + sa * r1), fill=(255, 165, 42, int(245 * env)), width=max(2, int(sz[k] * 0.55)))
                d.ellipse((cx + ca * r1 - sz[k] * 0.5, cy + sa * r1 - sz[k] * 0.5, cx + ca * r1 + sz[k] * 0.5, cy + sa * r1 + sz[k] * 0.5), fill=(255, 244, 195, int(255 * env)))
            base_b = add_pil_bloom(img, radius=10.0, gain=0.86, scale=4)
            arr = np.frombuffer(base_b, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            blast = np.exp(-((g_rad / (0.35 + 1.35 * peak)) ** 2)) * peak * (0.65 + 0.55 * g_fbm)
            glow = np.stack([np.clip(blast * 1.45, 0, 1), np.clip(blast * 0.95, 0, 1), np.clip((blast - 0.25) * 1.0, 0, 1)], axis=-1)
            glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())

    return _run_transition_with_sfx(out, w, h, dur, "whoosh_impact", 9305, render)


def build_trans_94_aurora_arc_sweep_9x16() -> str:
    """9:16 1080x1920 1.3s sweeping curved emerald-cyan-violet aurora ribbon arc on black (Screen + aurora SFX)."""
    w, h, dur = 1080, 1920, 1.3
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = TRANS_DIR / "trans_94_极光彩带弧形扫屏转场_AuroraArcSweep_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.78
                peak = math.exp(-((t - 0.50) / 0.16) ** 2)
                front = -0.22 + 1.44 * p
                arc = 0.16 * np.sin(xn * math.pi) + 0.05 * np.sin(xn * 12.0 + t * 9.0)
                d = (yn - arc) - front
                c1 = np.exp(-((d / 0.14) ** 2))
                c2 = np.exp(-(((d + 0.12) / 0.16) ** 2))
                rays = 0.60 + 0.40 * (0.5 + 0.5 * np.sin(xn * 34.0 + t * 12.0)) ** 1.6
                r = (c1 * 0.18 + c2 * 0.85) * rays * env + peak * 0.45 * np.exp(-((d / 0.45) ** 2))
                g = (c1 * 1.15 + c2 * 0.48) * rays * env + peak * 0.65 * np.exp(-((d / 0.45) ** 2))
                b = (c1 * 0.85 + c2 * 1.25) * rays * env + peak * 0.72 * np.exp(-((d / 0.45) ** 2))
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "aurora_sweep", 9406, render)


def build_trans_95_retro_film_vert_roll() -> str:
    """16:9 1920x1080 1.1s widescreen 35mm film vertical roll with sprockets & warm burn on black (Screen + film SFX)."""
    w, h, dur = 1920, 1080, 1.1
    gw, gh = w // 4, h // 4
    g_fbm = make_tileable_fbm(gw, gh, seed=957)

    out = TRANS_DIR / "trans_95_复古电影胶片竖滚转场_RetroFilmVertRoll_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                proc.stdin.write(black)
                continue
            p = ease_in_out_cubic(t)
            env = math.sin(math.pi * t) ** 0.72
            peak = math.exp(-((t - 0.50) / 0.14) ** 2)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            d.rectangle((0, 0, 140, h), fill=(185, 92, 26, int(115 * env)))
            d.rectangle((w - 140, 0, w, h), fill=(185, 92, 26, int(115 * env)))
            pitch = 135.0
            scroll = (p * 2400.0) % pitch
            for k in range(-2, 12):
                hy = int(k * pitch - scroll + pitch)
                if -60 <= hy <= h + 60:
                    for hx in (34, w - 34 - 72):
                        d.rounded_rectangle((hx, hy, hx + 72, hy + 52), radius=10, fill=(255, 232, 180, int(250 * env)))
            fy = int(h + 160 - (h + 320) * p)
            d.rectangle((140, fy - 34, w - 140, fy + 34), fill=(255, 145, 48, int(150 * env)))
            d.rectangle((140, fy - 8, w - 140, fy + 8), fill=(255, 248, 226, int(248 * env)))
            base_b = add_pil_bloom(img, radius=10.0, gain=0.82, scale=4)
            arr = np.frombuffer(base_b, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            tex = np.roll(g_fbm, int(-t * gh * 2.0), axis=0)
            burn = (0.48 + 0.72 * tex) * peak
            glow = np.stack([np.clip(burn * 1.40, 0, 1), np.clip((burn - 0.12) * 1.10, 0, 1), np.clip((burn - 0.40) * 1.0, 0, 1)], axis=-1)
            glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())

    return _run_transition_with_sfx(out, w, h, dur, "film_burn", 9507, render)


def build_trans_96_crystal_shard_scatter_9x16() -> str:
    """9:16 1080x1920 1.2s tumbling iridescent diamond crystal shards scattering radially on black (Screen + glass SFX)."""
    w, h, dur = 1080, 1920, 1.2
    cx, cy = w / 2.0, h / 2.0
    rng = np.random.default_rng(9608)
    n_c = 78
    ang = rng.uniform(0.0, 2.0 * math.pi, n_c)
    d0 = rng.uniform(20.0, 220.0, n_c)
    spd = rng.uniform(760.0, 1720.0, n_c)
    sz = rng.uniform(34.0, 118.0, n_c)
    spin = rng.uniform(-7.0, 7.0, n_c)
    hues = rng.uniform(0.45, 0.95, n_c)

    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    g_rad = np.sqrt(((gx - gw / 2.0) / (gw / 2.0)) ** 2 + ((gy - gh / 2.0) / (gh / 2.0)) ** 2)

    out = TRANS_DIR / "trans_96_水晶碎片立体散射转场_CrystalShardScatter_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                proc.stdin.write(black)
                continue
            env = math.sin(math.pi * t) ** 0.72
            peak = math.exp(-((t - 0.50) / 0.13) ** 2)
            p = ease_in_out_cubic(t)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            for k in range(n_c):
                dist = d0[k] + spd[k] * (p ** 1.05)
                px = cx + math.cos(ang[k]) * dist
                py = cy + math.sin(ang[k]) * dist
                if px < -160 or px > w + 160 or py < -160 or py > h + 160:
                    continue
                rot = spin[k] * t
                ca, sa = math.cos(rot), math.sin(rot)
                s = float(sz[k])
                pitch = 0.4 + 0.6 * abs(math.cos(rot * 1.4))
                diamond = [(0, -s), (s * 0.55 * pitch, 0), (0, s), (-s * 0.55 * pitch, 0)]
                pts = [(px + lx * ca - ly * sa, py + lx * sa + ly * ca) for lx, ly in diamond]
                cr, cg, cb = hsv_to_rgb_u8(float(hues[k] + t * 0.25), 0.75, 1.0)
                d.polygon(pts, fill=(cr, cg, cb, int(135 * env)), outline=(255, 255, 255, int(250 * env)), width=2)
            base_b = add_pil_bloom(img, radius=9.5, gain=0.86, scale=4)
            arr = np.frombuffer(base_b, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            gf = np.exp(-((g_rad / (0.45 + 1.05 * peak)) ** 2)) * peak
            glow = np.stack([gf * 0.92, gf * 0.95, gf * 1.08], axis=-1)
            glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())

    return _run_transition_with_sfx(out, w, h, dur, "glass_shatter", 9608, render)


def build_trans_97_emp_energy_wave() -> str:
    """16:9 1920x1080 1.1s electric plasma EMP ring & jagged discharge arcs blasting frame on black (Screen + thunder SFX)."""
    w, h, dur = 1920, 1080, 1.1
    cx, cy = w / 2.0, h / 2.0
    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    g_rad = np.sqrt(((gx - gw / 2.0) / (gh / 2.0)) ** 2 + ((gy - gh / 2.0) / (gh / 2.0)) ** 2)

    out = TRANS_DIR / "trans_97_电脉冲能量冲击波转场_EMPEnergyWave_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                proc.stdin.write(black)
                continue
            p = ease_in_out_cubic(t)
            env = math.sin(math.pi * t) ** 0.70
            peak = math.exp(-((t - 0.48) / 0.12) ** 2)
            rng = np.random.default_rng(97000 + i // 2)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            for scale_r, col in [(1.0, (0, 236, 255)), (0.72, (132, 92, 255))]:
                rad = 45.0 + p * 1240.0 * scale_r
                pts = []
                for s in range(72):
                    a = 2.0 * math.pi * s / 72.0
                    jit = float(rng.uniform(-34, 34)) * env
                    pts.append((cx + math.cos(a) * (rad + jit), cy + math.sin(a) * (rad + jit)))
                pts.append(pts[0])
                d.line(pts, fill=(col[0], col[1], col[2], int(235 * env)), width=14, joint="curve")
                d.line(pts, fill=(240, 252, 255, int(255 * env)), width=5, joint="curve")
            base_b = add_pil_bloom(img, radius=11.0, gain=0.90, scale=4)
            arr = np.frombuffer(base_b, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            gf = np.exp(-((g_rad / (0.40 + 1.15 * peak)) ** 2)) * peak
            glow = np.stack([gf * 0.65, gf * 0.94, gf * 1.15], axis=-1)
            glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())

    return _run_transition_with_sfx(out, w, h, dur, "thunder_flash", 9709, render)


def build_trans_98_liquid_mirror_dissolve_9x16() -> str:
    """9:16 1080x1920 1.4s symmetrical mirror-axis undulating liquid wave Luma Matte + water SFX."""
    w, h, dur = 1080, 1920, 1.4
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    ay = np.abs(yy / rh - 0.5) * 2.0
    xn = xx / rw
    fbm = make_tileable_fbm(rw, rh, seed=981)

    out = TRANS_DIR / "trans_98_液体水波镜面溶解遮罩_LiquidMirrorDissolve_LumaMatte_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                wave = (0.12 * np.sin(xn * math.pi * 5.0 + t * 10.0) + 0.08 * (fbm - 0.5)) * math.sin(math.pi * t)
                front = -0.14 + 1.30 * t
                val = 1.0 - smoothstep(front - 0.07, front + 0.07, ay + wave)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "water_ripple", 9810, render)


def build_trans_99_gold_curtain_rise() -> str:
    """16:9 1920x1080 1.3s luxurious rising wall of golden stardust & champagne bokeh on black (Screen + shimmer SFX)."""
    w, h, dur = 1920, 1080, 1.3
    rng = np.random.default_rng(9911)
    n_p = 320
    px0 = rng.uniform(20.0, w - 20.0, n_p)
    py_off = rng.normal(0.0, 210.0, n_p)
    rad = rng.choice([3.0, 5.5, 9.0, 18.0, 32.0], size=n_p, p=[0.35, 0.28, 0.18, 0.12, 0.07])
    ph = rng.uniform(0.0, 2.0 * math.pi, n_p)
    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    gyn = gy / gh
    g_fbm = make_tileable_fbm(gw, gh, seed=991)

    out = TRANS_DIR / "trans_99_金色粒子幕帘升起转场_GoldCurtainRise_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                proc.stdin.write(black)
                continue
            p = ease_in_out_cubic(t)
            env = math.sin(math.pi * t) ** 0.72
            front_y = h + 240.0 - (h + 480.0) * p
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            for k in range(n_p):
                py = front_y + py_off[k]
                if py < -50 or py > h + 50:
                    continue
                px = px0[k] + math.sin(t * 7.0 + ph[k]) * 35.0
                r = float(rad[k])
                alp = int(np.clip((180 if r > 15 else 255) * env, 0, 255))
                d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 216, 108, alp))
            base_b = add_pil_bloom(img, radius=9.5, gain=0.86, scale=4)
            arr = np.frombuffer(base_b, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            fn = front_y / h
            veil = np.exp(-(((gyn - fn) / 0.24) ** 2)) * (0.45 + 0.80 * np.roll(g_fbm, int(-t * gh * 1.4), axis=0)) * env
            glow = np.stack([veil * 1.15, veil * 0.82, veil * 0.28], axis=-1)
            glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())

    return _run_transition_with_sfx(out, w, h, dur, "shimmer_wind", 9911, render)


def build_trans_100_night_lightning_fissure_9x16() -> str:
    """9:16 1080x1920 1.1s dramatic diagonal lightning fissure splitting vertical frame on black (Screen + thunder SFX)."""
    w, h, dur = 1080, 1920, 1.1
    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    gdiag = (gx / gw) * 0.72 - (gy / gh) * 0.72

    out = TRANS_DIR / "trans_100_暗夜闪电双屏裂变转场_NightLightningFissure_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                proc.stdin.write(black)
                continue
            env = math.sin(math.pi * t) ** 0.68
            peak = math.exp(-((t - 0.48) / 0.12) ** 2)
            sep = max(0.0, (t - 0.36) / 0.64) ** 1.3 * 420.0
            rng = np.random.default_rng(100000 + i // 2)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            segs = 26
            base = [(w * (s / segs) + float(rng.uniform(-45, 45)), h * (s / segs) + float(rng.uniform(-45, 45))) for s in range(segs + 1)]
            for sign, col in [(-1.0, (0, 224, 255)), (1.0, (195, 72, 255))]:
                pts = [(x + sign * sep * 0.7, y - sign * sep * 0.7) for x, y in base]
                d.line(pts, fill=(col[0], col[1], col[2], int(238 * env)), width=16, joint="curve")
                d.line(pts, fill=(242, 253, 255, int(255 * env)), width=6, joint="curve")
            base_b = add_pil_bloom(img, radius=11.0, gain=0.90, scale=4)
            arr = np.frombuffer(base_b, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            flash = np.exp(-((gdiag / (0.14 + 0.85 * peak)) ** 2)) * peak
            glow = np.stack([flash * 0.80, flash * 0.92, flash * 1.15], axis=-1)
            glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())

    return _run_transition_with_sfx(out, w, h, dur, "thunder_flash", 10012, render)


# ==================== 12 NEW 60fps VFX OVERLAYS (anim_89..anim_100 + 6 VP9 Alpha WebMs) ====================


def build_anim_89_gold_leaf_rain_alpha() -> str:
    """9:16 1080x1920 5s tumbling torn gold-leaf foil rain (Screen MP4 + VP9 Alpha WebM #1)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(8989)

    wrap_w, wrap_h = w + 160.0, h + 160.0
    n_f = 96
    x0 = rng.uniform(0, wrap_w, n_f)
    y0 = rng.uniform(0, wrap_h, n_f)
    vy_c = rng.choice([1, 2], size=n_f, p=[0.62, 0.38])
    sway = rng.uniform(25, 85, n_f)
    spin_c = rng.choice([-2, -1, 1, 2], size=n_f)
    flip_c = rng.choice([2, 3, 4], size=n_f)
    ph = rng.uniform(0, 2 * math.pi, n_f)
    sz = rng.uniform(12, 30, n_f)
    # Irregular torn gold-leaf foil polygon silhouettes
    polys = []
    for k in range(n_f):
        nv = int(rng.integers(5, 8))
        angs = np.sort(rng.uniform(0, 2 * math.pi, nv))
        rs = rng.uniform(0.5, 1.0, nv) * sz[k]
        polys.append([(math.cos(a) * r, math.sin(a) * r) for a, r in zip(angs, rs)])

    out_mp4 = ANIM_DIR / "anim_89_古风金箔飘落雨叠加_GoldLeafRain_9x16_5s.mp4"
    out_webm = ANIM_DIR / "anim_89_古风金箔飘落雨叠加_透明通道_9x16_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        for k in range(n_f):
            px = (x0[k] + math.sin(2.0 * math.pi * u + ph[k]) * sway[k]) % wrap_w - 80.0
            py = (y0[k] + vy_c[k] * wrap_h * u) % wrap_h - 80.0
            ang = 2.0 * math.pi * spin_c[k] * u + ph[k]
            ca, sa = math.cos(ang), math.sin(ang)
            flip = abs(math.cos(2.0 * math.pi * flip_c[k] * u + ph[k]))
            pitch = 0.25 + 0.75 * flip
            pts = [(px + lx * ca - ly * pitch * sa, py + lx * sa + ly * pitch * ca) for lx, ly in polys[k]]
            g = int(172 + 78 * (flip ** 2))
            b = int(42 + 138 * (flip ** 3))
            d.polygon(pts, fill=(255, g, b, 248), outline=(255, 248, 205, 250))

        wb, mb = add_rgba_bloom(rgba, radius=7.5, gain=0.68, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_90_cyber_holo_data_ring_alpha() -> str:
    """16:9 1920x1080 5s futuristic rotating cyan/magenta holo telemetry rings (Screen MP4 + VP9 Alpha WebM #2, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0

    out_mp4 = ANIM_DIR / "anim_90_赛博全息数据流光环_CyberHoloDataRing_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_90_赛博全息数据流光环_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        a_cw = u * 360.0
        a_ccw = -u * 360.0
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")

        # Concentric segmented holo rings + radial telemetry bars (ZERO digits/text)
        for s_off in (0, 72, 144, 216, 288):
            d.arc((cx - 430, cy - 430, cx + 430, cy + 430), start=a_cw + s_off, end=a_cw + s_off + 46, fill=(0, 245, 255, 248), width=10)
        for s_off in (20, 140, 260):
            d.arc((cx - 345, cy - 345, cx + 345, cy + 345), start=a_ccw * 2.0 + s_off, end=a_ccw * 2.0 + s_off + 82, fill=(255, 58, 206, 242), width=8)
        d.ellipse((cx - 260, cy - 260, cx + 260, cy + 260), outline=(92, 236, 255, 220), width=4)
        d.ellipse((cx - 175, cy - 175, cx + 175, cy + 175), outline=(165, 92, 255, 220), width=3)

        # 48 pulsing abstract binary data-bar ticks around r=280..320
        for k in range(48):
            ang = math.radians(k * 7.5 + a_cw)
            bar_l = 16.0 + 26.0 * (0.5 + 0.5 * math.sin(4.0 * math.pi * u + k * 0.7))
            col = (0, 246, 255, 242) if k % 3 != 0 else (255, 86, 218, 242)
            d.line((cx + math.cos(ang) * 268, cy + math.sin(ang) * 268, cx + math.cos(ang) * (268 + bar_l), cy + math.sin(ang) * (268 + bar_l)), fill=col, width=5)

        wb, mb = add_rgba_bloom(rgba, radius=10.0, gain=0.84, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_91_peach_blossom_swirl_alpha() -> str:
    """9:16 1080x1920 5s spiraling romantic peach-pink blossom petals vortex (Screen MP4 + VP9 Alpha WebM #3)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(9191)

    n_p = 76
    y0 = rng.uniform(0.0, 1.0, n_p)
    vy_c = rng.choice([1, 2], size=n_p, p=[0.65, 0.35])
    a0 = rng.uniform(0.0, 2.0 * math.pi, n_p)
    rad = rng.uniform(160.0, 460.0, n_p)
    sz = rng.uniform(16.0, 36.0, n_p)
    spin_c = rng.choice([-2, -1, 1, 2], size=n_p)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_p)
    pal = [(255, 178, 202), (255, 138, 175), (255, 214, 226), (255, 158, 188)]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_p)]
    petal = [(-1.0, 0.0), (-0.42, -0.55), (0.38, -0.58), (0.98, -0.20), (0.72, 0.0), (0.98, 0.20), (0.38, 0.58), (-0.42, 0.55)]

    out_mp4 = ANIM_DIR / "anim_91_浪漫桃花瓣旋风叠加_PeachBlossomSwirl_9x16_5s.mp4"
    out_webm = ANIM_DIR / "anim_91_浪漫桃花瓣旋风叠加_透明通道_9x16_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        for k in range(n_p):
            life = (y0[k] + vy_c[k] * u) % 1.0
            py = -90.0 + (h + 180.0) * life
            orb_a = a0[k] + 2.0 * math.pi * u + life * 4.5
            px = w * 0.5 + math.cos(orb_a) * rad[k]
            ang = 2.0 * math.pi * spin_c[k] * u + ph[k]
            ca, sa = math.cos(ang), math.sin(ang)
            pitch = 0.35 + 0.65 * abs(math.cos(4.0 * math.pi * u + ph[k]))
            s = float(sz[k]) * (0.75 + 0.35 * (0.5 + 0.5 * math.sin(orb_a)))
            pts = [(px + lx * s * ca - ly * s * pitch * sa, py + lx * s * sa + ly * s * pitch * ca) for lx, ly in petal]
            cr, cg, cb = cols[k]
            d.polygon(pts, fill=(cr, cg, cb, 245), outline=(255, 240, 246, 250))

        wb, mb = add_rgba_bloom(rgba, radius=7.0, gain=0.52, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_92_galaxy_particle_falls() -> str:
    """16:9 1920x1080 5s cascading aurora-stardust galaxy particle waterfall on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(9292)

    wrap_h = h + 260.0
    n_p = 185
    x0 = rng.uniform(30.0, w - 30.0, n_p)
    y0 = rng.uniform(0.0, wrap_h, n_p)
    vy_c = rng.choice([1, 2, 3], size=n_p, p=[0.42, 0.42, 0.16])
    sway = rng.uniform(12.0, 48.0, n_p)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_p)
    rad = rng.uniform(2.5, 9.5, n_p)
    pal = [(152, 118, 255), (56, 224, 255), (86, 255, 198), (255, 162, 232), (255, 232, 152)]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_p)]

    out = ANIM_DIR / "anim_92_星河极光粒子瀑布叠加_GalaxyParticleFalls_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(n_p):
            py = (y0[k] + vy_c[k] * wrap_h * u) % wrap_h - 130.0
            px = x0[k] + math.sin(2.0 * math.pi * u + ph[k]) * sway[k]
            r = float(rad[k])
            cr, cg, cb = cols[k]
            tw = 0.55 + 0.45 * math.sin(6.0 * math.pi * u + ph[k])
            alp = int(242 * tw)
            tail = 45.0 + vy_c[k] * 42.0
            d.line((px, py - tail, px, py), fill=(cr, cg, cb, int(alp * 0.52)), width=max(2, int(r * 0.6)))
            d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 252, 255, alp))
        proc.stdin.write(add_pil_bloom(img, radius=9.5, gain=0.84, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_93_champagne_silk_ribbon_alpha() -> str:
    """16:9 1920x1080 5s luxurious twin molten champagne-gold silk ribbons waving (Screen MP4 + VP9 Alpha WebM #4)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)

    out_mp4 = ANIM_DIR / "anim_93_高端香槟金丝带流光_ChampagneSilkRibbon_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_93_高端香槟金丝带流光_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    n_pts = 110
    xs = np.linspace(-40.0, w + 40.0, n_pts)

    for i in range(frames):
        u = i / frames
        ph = 2.0 * math.pi * u
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")

        for y_base, amp, freq, p_off, col_a, col_b, thick in [
            (h * 0.42, 165.0, 2.2, 0.0, (255, 236, 168), (225, 162, 52), 26),
            (h * 0.58, 145.0, 2.6, 2.1, (255, 248, 212), (242, 188, 86), 18),
            (h * 0.50, 115.0, 3.2, 4.2, (255, 214, 102), (195, 126, 28), 12),
        ]:
            pts = []
            for x in xs:
                xn = x / w
                y = y_base + math.sin(xn * math.pi * freq + ph + p_off) * amp + math.cos(xn * math.pi * 4.0 - ph) * (amp * 0.25)
                pts.append((float(x), float(y)))
            for s in range(n_pts - 1):
                f = s / (n_pts - 1)
                glint = 0.5 + 0.5 * math.sin(f * math.pi * 3.0 - ph * 2.0 + p_off)
                cr = int(col_b[0] + (col_a[0] - col_b[0]) * glint)
                cg = int(col_b[1] + (col_a[1] - col_b[1]) * glint)
                cb = int(col_b[2] + (col_a[2] - col_b[2]) * glint)
                wid = max(3, int(thick * (0.45 + 0.65 * glint)))
                d.line((pts[s], pts[s + 1]), fill=(cr, cg, cb, 245), width=wid)

        wb, mb = add_rgba_bloom(rgba, radius=10.5, gain=0.84, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_94_dark_mist_rising_9x16() -> str:
    """9:16 1080x1920 5s moody atmospheric silver-slate smoke billowing upward from bottom on black (Screen, seamless)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    fbm1 = make_tileable_fbm(rw, rh, seed=941)
    fbm2 = make_tileable_fbm(rw, rh, seed=942)
    yn = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    bot = np.clip((yn - 0.34) / 0.66, 0.0, 1.0) ** 1.45

    out = ANIM_DIR / "anim_94_暗黑烟雾底部升腾叠加_DarkMistRising_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        sy1 = int((-u * rh) % rh)
        sy2 = int((-u * rh * 2) % rh)
        sx = int((u * rw) % rw)
        layer = np.roll(fbm1, sy1, axis=0) * 0.60 + np.roll(np.roll(fbm2, sy2, axis=0), sx, axis=1) * 0.48
        fog = np.clip((layer - 0.30) * 1.65, 0.0, 1.0) * bot * 0.85
        proc.stdin.write(upscale_rgb(np.stack([fog * 0.78, fog * 0.86, fog * 0.98], axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_95_neon_plasma_orb_alpha() -> str:
    """9:16 1080x1920 5s pulsing electric cyan-violet plasma energy orb + arcs (Screen MP4 + VP9 Alpha WebM #5)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0

    out_mp4 = ANIM_DIR / "anim_95_霓虹闪电能量球脉冲_NeonPlasmaOrb_9x16_5s.mp4"
    out_webm = ANIM_DIR / "anim_95_霓虹闪电能量球脉冲_透明通道_9x16_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rng = np.random.default_rng(95000 + i // 2)
        pulse = 1.0 + 0.12 * math.sin(6.0 * math.pi * u)
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")

        # Expanding electric pulse rings around orb
        for k in range(3):
            wp = (u * 2.0 + k / 3.0) % 1.0
            rr = 140.0 + wp * 340.0
            alp = int(230 * min(1.0, wp * 8.0) * ((1.0 - wp) ** 1.1))
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(0, 232, 255, alp), width=5)

        # 8 jagged electric tendrils shooting radially from plasma core
        for k in range(8):
            a0 = 2.0 * math.pi * k / 8.0 + u * math.pi
            pts = [(cx, cy)]
            for s in range(1, 9):
                f = s / 8.0
                r = 340.0 * pulse * f
                a = a0 + float(rng.uniform(-0.18, 0.18)) * f
                pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
            col = (0, 240, 255, 245) if k % 2 == 0 else (196, 72, 255, 245)
            d.line(pts, fill=col, width=9, joint="curve")
            d.line(pts, fill=(245, 252, 255, 255), width=3, joint="curve")

        # Radiant concentric plasma orb core
        r_core = 135.0 * pulse
        d.ellipse((cx - r_core, cy - r_core, cx + r_core, cy + r_core), fill=(48, 145, 255, 225), outline=(175, 245, 255, 255), width=6)
        d.ellipse((cx - r_core * 0.62, cy - r_core * 0.62, cx + r_core * 0.62, cy + r_core * 0.62), fill=(240, 252, 255, 255))

        wb, mb = add_rgba_bloom(rgba, radius=11.5, gain=0.90, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_96_rainbow_bokeh_breath_16x9() -> str:
    """16:9 1920x1080 5s widescreen dreamy pastel rainbow large bokeh circles breathing on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(9696)

    n_o = 42
    cx0 = rng.uniform(25, rw - 25, n_o).astype(np.float32)
    cy0 = rng.uniform(20, rh - 20, n_o).astype(np.float32)
    dx_a = rng.uniform(18, 52, n_o).astype(np.float32)
    dy_a = rng.uniform(12, 36, n_o).astype(np.float32)
    br = rng.uniform(18, 60, n_o).astype(np.float32)
    ph = rng.uniform(0, 2 * math.pi, n_o).astype(np.float32)
    bc = rng.choice([1, 2], size=n_o).astype(np.float32)
    pal = np.array([[1.0, 0.56, 0.74], [1.0, 0.80, 0.44], [0.42, 0.96, 0.86], [0.46, 0.76, 1.0], [0.82, 0.56, 1.0], [1.0, 0.94, 0.70]], dtype=np.float32)
    cols = pal[rng.integers(0, len(pal), n_o)]

    out = ANIM_DIR / "anim_96_梦幻彩虹光斑散景呼吸_RainbowBokehBreath_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        canvas = np.zeros((rh, rw, 3), dtype=np.float32)
        for k in range(n_o):
            px = cx0[k] + math.sin(2.0 * math.pi * u + ph[k]) * dx_a[k]
            py = cy0[k] + math.cos(2.0 * math.pi * u + ph[k] * 1.2) * dy_a[k]
            br_v = 0.50 + 0.50 * math.sin(2.0 * math.pi * bc[k] * u + ph[k])
            r = float(br[k]) * (0.86 + 0.22 * br_v)
            pad = int(r * 1.45) + 2
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            dn = np.sqrt((gx - px) ** 2 + (gy - py) ** 2) / r
            disc = 1.0 - smoothstep(0.75, 1.14, dn)
            rim = np.exp(-(((dn - 0.88) / 0.14) ** 2)) * 0.36
            val = (disc * 0.68 + rim) * (0.24 + 0.32 * br_v)
            canvas[iy0:iy1, ix0:ix1] += val[:, :, None] * cols[k]
        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_97_cool_blue_light_leak() -> str:
    """16:9 1920x1080 5s moody cinema cold-sapphire & ice-cyan optical light leaks on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    fbm = make_tileable_fbm(rw, rh, seed=977)

    out = ANIM_DIR / "anim_97_电影胶片漏光冷蓝渐变_CoolBlueLightLeak_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        ph = 2.0 * math.pi * (i / frames)
        b1 = np.exp(-(((xn - (0.06 + 0.14 * math.sin(ph))) / 0.38) ** 2 + ((yn - (0.45 + 0.25 * math.cos(ph))) / 0.54) ** 2)) * (0.55 + 0.45 * math.sin(ph))
        b2 = np.exp(-(((xn - (0.94 - 0.14 * math.cos(ph))) / 0.36) ** 2 + ((yn - (0.52 - 0.22 * math.sin(ph))) / 0.50) ** 2)) * (0.55 + 0.45 * math.cos(ph))
        tex = 0.72 + 0.38 * fbm
        r = (b1 * 0.12 + b2 * 0.26) * tex
        g = (b1 * 0.68 + b2 * 0.52) * tex
        b = (b1 * 1.18 + b2 * 1.12) * tex
        proc.stdin.write(upscale_rgb(np.stack([r, g, b], axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_98_ink_bamboo_sway_alpha() -> str:
    """9:16 1080x1920 5s poetic glowing silver-jade ink bamboo leaves swaying along edges (Screen MP4 + VP9 Alpha WebM #6)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)

    out_mp4 = ANIM_DIR / "anim_98_水墨竹影动态摇曳叠加_InkBambooSway_9x16_5s.mp4"
    out_webm = ANIM_DIR / "anim_98_水墨竹影动态摇曳叠加_透明通道_9x16_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    def draw_leaf(d: ImageDraw.ImageDraw, bx: float, by: float, ang: float, length: float, width: float, col: tuple) -> None:
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        pts = [
            (bx, by),
            (bx + ca * length * 0.32 + tx * width, by + sa * length * 0.32 + ty * width),
            (bx + ca * length, by + sa * length),
            (bx + ca * length * 0.32 - tx * width, by + sa * length * 0.32 - ty * width),
        ]
        d.polygon(pts, fill=col)

    branches = [
        # (base_x, base_y, dir_x, leaf_angles_deg, phase_offset)
        (0.0, 320.0, 1.0, [-25, 5, 34, 58], 0.0),
        (0.0, 680.0, 1.0, [-18, 12, 42], 1.4),
        (0.0, 1420.0, 1.0, [-35, -8, 22, 48], 2.7),
        (float(w), 420.0, -1.0, [145, 175, 205, 228], 0.8),
        (float(w), 980.0, -1.0, [152, 182, 212], 2.1),
        (float(w), 1560.0, -1.0, [138, 168, 198, 222], 3.5),
    ]

    for i in range(frames):
        u = i / frames
        ph = 2.0 * math.pi * u
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")

        for bx, by, sdir, leaf_angs, p_off in branches:
            sway = math.sin(ph + p_off) * 0.11 + math.sin(ph * 2.0 + p_off) * 0.035
            # Slender graceful bamboo twig extending inward from border
            tip_x = bx + sdir * 210.0 * math.cos(sway)
            tip_y = by + 65.0 + 210.0 * math.sin(sway) * 0.5
            mid_x = (bx + tip_x) * 0.5
            mid_y = (by + tip_y) * 0.5 - 18.0
            d.line([(bx, by), (mid_x, mid_y), (tip_x, tip_y)], fill=(192, 238, 222, 220), width=6, joint="curve")
            for idx_l, deg in enumerate(leaf_angs):
                a = math.radians(deg) + sway * (1.1 + 0.2 * idx_l)
                ox = mid_x if idx_l < 2 else tip_x
                oy = mid_y if idx_l < 2 else tip_y
                L = 165.0 + (idx_l % 2) * 55.0
                col = (212, 248, 234, 242) if idx_l % 2 == 0 else (162, 224, 208, 228)
                draw_leaf(d, ox, oy, a, L, 22.0, col)

        wb, mb = add_rgba_bloom(rgba, radius=7.5, gain=0.56, scale=4)
        proc_webm.stdin.write(wb)
        proc_mp4.stdin.write(mb)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_99_stardust_rune_ring_9x16() -> str:
    """9:16 1080x1920 5s celestial sapphire-gold sacred geometric stardust array on black (Screen, ZERO text)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0
    rng = np.random.default_rng(9999)

    n_st = 90
    st_r = rng.uniform(180.0, 495.0, n_st)
    st_a = rng.uniform(0.0, 2.0 * math.pi, n_st)
    st_sz = rng.uniform(2.5, 7.5, n_st)
    st_ph = rng.uniform(0.0, 2.0 * math.pi, n_st)

    out = ANIM_DIR / "anim_99_璀璨星尘环形法阵叠加_StardustRuneRing_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    def poly(d: ImageDraw.ImageDraw, r: float, sides: int, ang: float, col: tuple, wid: int) -> None:
        pts = [(cx + math.cos(ang + 2 * math.pi * k / sides) * r, cy + math.sin(ang + 2 * math.pi * k / sides) * r) for k in range(sides)]
        pts.append(pts[0])
        d.line(pts, fill=col, width=wid, joint="curve")

    for i in range(frames):
        u = i / frames
        a_cw = 2.0 * math.pi * u
        a_ccw = -2.0 * math.pi * u
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        c_blue = (95, 205, 255, 230)
        c_gold = (255, 218, 112, 238)
        for rad, col, wid in [(430, c_blue, 4), (365, c_gold, 4), (275, c_blue, 3), (155, c_gold, 3)]:
            d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=col, width=wid)
        poly(d, 365, 6, a_cw, c_gold, 3)
        poly(d, 275, 5, a_ccw * 2.0, c_blue, 3)

        # Constellation dots & glittering orbiting stardust
        for k in range(n_st):
            a = st_a[k] + (a_cw if k % 2 == 0 else a_ccw)
            px, py = cx + math.cos(a) * st_r[k], cy + math.sin(a) * st_r[k]
            tw = 0.45 + 0.55 * math.sin(6.0 * math.pi * u + st_ph[k])
            r = float(st_sz[k])
            col = (255, 238, 168, int(245 * tw)) if k % 2 == 0 else (155, 228, 255, int(245 * tw))
            d.ellipse((px - r, py - r, px + r, py + r), fill=col)

        proc.stdin.write(add_pil_bloom(img, radius=11.0, gain=0.86, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_100_tech_scan_mesh_16x9() -> str:
    """16:9 1920x1080 5s futuristic diamond-tech mesh illuminated by crossing cyan/magenta laser scans on black (Screen, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    u1 = np.abs(np.sin((xn * 18.0 + yn * 10.0) * math.pi))
    u2 = np.abs(np.sin((xn * 18.0 - yn * 10.0) * math.pi))
    mesh = np.maximum(np.exp(-((u1 / 0.08) ** 2)), np.exp(-((u2 / 0.08) ** 2)))
    nodes = np.exp(-((u1 / 0.14) ** 2)) * np.exp(-((u2 / 0.14) ** 2))

    out = ANIM_DIR / "anim_100_科技扫描光网叠加层_TechScanMesh_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        # Dual periodic opposing laser waves sweeping cleanly across the diamond tech mesh
        s1 = (u * 2.0) % 1.0
        s2 = (1.0 - (u * 2.0) % 1.0)
        d1 = np.minimum(np.abs(xn - s1), 1.0 - np.abs(xn - s1))
        d2 = np.minimum(np.abs(yn - s2), 1.0 - np.abs(yn - s2))
        w1 = np.exp(-((d1 / 0.08) ** 2))
        w2 = np.exp(-((d2 / 0.10) ** 2))

        r = mesh * (0.08 + 1.05 * w2) + nodes * (0.12 + 1.20 * w2) + w2 * 0.25
        g = mesh * (0.14 + 0.95 * w1 + 0.25 * w2) + nodes * (0.20 + 1.15 * w1) + w1 * 0.22
        b = mesh * (0.22 + 1.15 * w1 + 0.95 * w2) + nodes * (0.25 + 1.25 * (w1 + w2)) + (w1 + w2) * 0.28
        proc.stdin.write(upscale_rgb(np.stack([r, g, b], axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


TASKS: dict[str, Callable[[], str]] = {
    "trans_89": build_trans_89_ink_mountain_scroll,
    "trans_90": build_trans_90_black_gold_diamond_gate,
    "trans_91": build_trans_91_cyber_holo_slice_echo,
    "trans_92": build_trans_92_dreamy_iris_aperture_9x16,
    "trans_93": build_trans_93_flame_spark_blast,
    "trans_94": build_trans_94_aurora_arc_sweep_9x16,
    "trans_95": build_trans_95_retro_film_vert_roll,
    "trans_96": build_trans_96_crystal_shard_scatter_9x16,
    "trans_97": build_trans_97_emp_energy_wave,
    "trans_98": build_trans_98_liquid_mirror_dissolve_9x16,
    "trans_99": build_trans_99_gold_curtain_rise,
    "trans_100": build_trans_100_night_lightning_fissure_9x16,
    "anim_89": build_anim_89_gold_leaf_rain_alpha,
    "anim_90": build_anim_90_cyber_holo_data_ring_alpha,
    "anim_91": build_anim_91_peach_blossom_swirl_alpha,
    "anim_92": build_anim_92_galaxy_particle_falls,
    "anim_93": build_anim_93_champagne_silk_ribbon_alpha,
    "anim_94": build_anim_94_dark_mist_rising_9x16,
    "anim_95": build_anim_95_neon_plasma_orb_alpha,
    "anim_96": build_anim_96_rainbow_bokeh_breath_16x9,
    "anim_97": build_anim_97_cool_blue_light_leak,
    "anim_98": build_anim_98_ink_bamboo_sway_alpha,
    "anim_99": build_anim_99_stardust_rune_ring_9x16,
    "anim_100": build_anim_100_tech_scan_mesh_16x9,
}


def _run_task(key: str) -> tuple[str, str, float]:
    t0 = time.perf_counter()
    fname = TASKS[key]()
    return key, fname, time.perf_counter() - t0


def main() -> int:
    parser = argparse.ArgumentParser(description="Render V8 Round-6 Milestone-100 transitions (trans_89..100) & animations (anim_89..100 + 6 Alpha WebMs).")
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

    print(f"[OK] Rendered {len(selected)} V8 Milestone-100 tasks (24 MP4s + 6 VP9 Alpha WebMs when full) in {time.perf_counter() - t_start:.1f}s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
