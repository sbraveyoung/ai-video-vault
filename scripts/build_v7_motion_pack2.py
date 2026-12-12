#!/usr/bin/env python3
"""Round 5 Motion Pack 2:
1) 12 new seamless 6.0s 30fps cyclic looping motion backgrounds (mbg_25..mbg_36) in
   09_motion_backgrounds_动态循环背景视频/ (6x 1080x1920 + 6x 1920x1080).
2) 16 new broadcast 60fps animated motion graphics overlays (mg_21..mg_36) in
   11_motion_graphics_动态包装与片头组件/ (8x 1080x1920 + 8x 1920x1080, pure black Screen/Add ready)
   PLUS 6 true alpha-channel VP9 yuva420p .webm companions (mg_21, 22, 25, 27, 30, 31).

Strictly ZERO people, ZERO faces, ZERO voices, ZERO readable title text.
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
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
MBG_DIR = ROOT / "09_motion_backgrounds_动态循环背景视频"
MG_DIR = ROOT / "11_motion_graphics_动态包装与片头组件"
FFMPEG = "/opt/homebrew/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"

MBG_FPS = 30
MBG_DUR = 6.0
MBG_FRAMES = int(MBG_FPS * MBG_DUR)  # 180
MG_FPS = 60


# ==================== COMMON MATH & ENCODING PRIMITIVES ====================


def clamp01(t: float) -> float:
    return 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)


def ease_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t: float) -> float:
    t = clamp01(t)
    return t * t * t


def ease_in_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_back(t: float, s: float = 1.4) -> float:
    t = clamp01(t)
    return 1.0 + (s + 1.0) * ((t - 1.0) ** 3) + s * ((t - 1.0) ** 2)


def envelope_in_hold_out(t: float, t_in: float, t_hold_end: float, t_end: float) -> float:
    if t < t_in:
        return ease_out_cubic(t / max(t_in, 1e-5))
    if t <= t_hold_end:
        return 1.0
    return 1.0 - ease_in_cubic((t - t_hold_end) / max(t_end - t_hold_end, 1e-5))


def open_mp4(out_path: Path, w: int, h: int, fps: int) -> subprocess.Popen:
    return subprocess.Popen(
        [
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high",
            "-crf", "18", "-preset", "medium", "-threads", "2", "-movflags", "+faststart",
            str(out_path),
        ],
        stdin=subprocess.PIPE,
    )


class DualEncoder:
    """Simultaneous H.264 yuv420p MP4 (on pure black) + optional VP9 yuva420p alpha WebM."""

    def __init__(self, mp4_path: Path, w: int, h: int, fps: int = MG_FPS, with_webm: bool = False):
        self.mp4_path = mp4_path
        self.webm_path = mp4_path.with_suffix(".webm") if with_webm else None
        self.w = w
        self.h = h
        self.p_mp4 = open_mp4(mp4_path, w, h, fps)
        self.p_webm = None
        if self.webm_path is not None:
            self.p_webm = subprocess.Popen(
                [
                    FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0",
                    "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "26",
                    "-auto-alt-ref", "0", "-deadline", "realtime", "-cpu-used", "5", "-threads", "2",
                    str(self.webm_path),
                ],
                stdin=subprocess.PIPE,
            )

    def write_rgba_pil(self, img: Image.Image) -> None:
        if img.size != (self.w, self.h):
            img = img.resize((self.w, self.h), Image.Resampling.BILINEAR)
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        if self.p_webm is not None and self.p_webm.stdin is not None:
            self.p_webm.stdin.write(img.tobytes())
        black = Image.new("RGB", (self.w, self.h), (0, 0, 0))
        black.paste(img, (0, 0), img)
        assert self.p_mp4.stdin is not None
        self.p_mp4.stdin.write(black.tobytes())

    def close(self) -> None:
        if self.p_mp4.stdin is not None:
            self.p_mp4.stdin.close()
        r1 = self.p_mp4.wait()
        r2 = 0
        if self.p_webm is not None:
            if self.p_webm.stdin is not None:
                self.p_webm.stdin.close()
            r2 = self.p_webm.wait()
        if r1 != 0:
            raise RuntimeError(f"MP4 failed ({r1}) for {self.mp4_path.name}")
        if r2 != 0:
            raise RuntimeError(f"WebM failed ({r2}) for {self.webm_path}")


def bloom_rgba(img: Image.Image, radius: float = 10.0, intensity: float = 0.85) -> Image.Image:
    w, h = img.size
    small = img.resize((max(1, w // 2), max(1, h // 2)), Image.Resampling.BILINEAR)
    blurred = small.filter(ImageFilter.GaussianBlur(radius=radius * 0.5)).resize((w, h), Image.Resampling.BILINEAR)
    ab_arr = np.asarray(img, dtype=np.float32)
    ag_arr = np.asarray(blurred, dtype=np.float32)
    out = np.empty_like(ab_arr)
    out[:, :, :3] = np.clip(ab_arr[:, :, :3] + ag_arr[:, :, :3] * intensity, 0, 255)
    ab = ab_arr[:, :, 3] / 255.0
    ag = np.clip((ag_arr[:, :, 3] / 255.0) * intensity, 0.0, 1.0)
    out[:, :, 3] = np.clip((1.0 - (1.0 - ab) * (1.0 - ag)) * 255.0, 0, 255)
    return Image.fromarray(out.astype(np.uint8), mode="RGBA")


def frame_to_bytes(arr_f32: np.ndarray, out_w: int, out_h: int, dither: np.ndarray | None = None) -> bytes:
    arr = np.clip(arr_f32 + dither if dither is not None else arr_f32, 0.0, 1.0)
    u8 = (arr * 255.0 + 0.5).astype(np.uint8)
    if u8.shape[1] == out_w and u8.shape[0] == out_h:
        return u8.tobytes()
    return np.asarray(Image.fromarray(u8, mode="RGB").resize((out_w, out_h), Image.Resampling.BILINEAR), dtype=np.uint8).tobytes()


def make_periodic_noise(h: int, w: int, beta: float = 2.5, seed: int = 42, cutoff: float = 0.24) -> np.ndarray:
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
    return (field - fmin) / (fmax - fmin) if fmax > fmin else field


def sample_periodic(tex: np.ndarray, x_idx: np.ndarray, y_idx: np.ndarray) -> np.ndarray:
    h, w = tex.shape
    xf = np.mod(x_idx.astype(np.float64), w)
    yf = np.mod(y_idx.astype(np.float64), h)
    x0 = np.floor(xf).astype(np.int32) % w
    y0 = np.floor(yf).astype(np.int32) % h
    x1 = (x0 + 1) % w
    y1 = (y0 + 1) % h
    tx = (xf - np.floor(xf)).astype(np.float32)
    ty = (yf - np.floor(yf)).astype(np.float32)
    return (tex[y0, x0] * (1.0 - tx) + tex[y0, x1] * tx) * (1.0 - ty) + (tex[y1, x0] * (1.0 - tx) + tex[y1, x1] * tx) * ty


def make_dither(rh: int, rw: int, seed: int, scale: float = 0.0020) -> np.ndarray:
    return np.random.default_rng(seed).uniform(-scale, scale, size=(rh, rw, 1)).astype(np.float32)


def add_disc(
    canvas: np.ndarray, cx: float, cy: float, radius: float,
    color: tuple[float, float, float], alpha: float, softness: float = 0.55, ring_boost: float = 0.0,
) -> None:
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
    canvas[y0:y1, x0:x1] += (mask * alpha)[:, :, None] * np.array(color, dtype=np.float32)[None, None, :]


def regular_polygon(cx: float, cy: float, r: float, sides: int, angle_deg: float) -> list[tuple[float, float]]:
    return [
        (cx + r * math.cos(math.radians(angle_deg + k * (360.0 / sides))),
         cy + r * math.sin(math.radians(angle_deg + k * (360.0 / sides))))
        for k in range(sides)
    ]


# ==================== PART 1: 12 MOTION BACKGROUNDS (mbg_25..mbg_36) ====================


def build_mbg_25_blue_green_mountain_mist() -> Path:
    """16x9 青绿山水云雾渐变循环 — Song-dynasty azurite-malachite layered peaks & drifting mist."""
    out_w, out_h, rw, rh = 1920, 1080, 960, 540
    out_path = MBG_DIR / "mbg_25_青绿山水云雾渐变循环_BlueGreenMountainMist_16x9_6s.mp4"
    mist_tex = make_periodic_noise(rh, rw, beta=2.7, seed=2501)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    x1d = xn[0]
    dither = make_dither(rh, rw, 251)

    # 4 periodic mountain ridge profiles (period = 1.0 in x so parallax scrolling is 100% seamless!)
    r_far = 0.44 - 0.11 * np.abs(np.sin(x1d * math.pi * 2.0 + 0.3)) - 0.05 * np.sin(x1d * math.pi * 6.0)
    r_mid1 = 0.56 - 0.13 * np.abs(np.cos(x1d * math.pi * 2.0 - 0.5)) - 0.04 * np.sin(x1d * math.pi * 8.0 + 1.0)
    r_mid2 = 0.68 - 0.12 * np.abs(np.sin(x1d * math.pi * 4.0 + 1.2)) - 0.03 * np.cos(x1d * math.pi * 10.0)
    r_near = 0.80 - 0.10 * np.abs(np.sin(x1d * math.pi * 2.0 + 2.4)) - 0.04 * np.cos(x1d * math.pi * 6.0)

    # Warm gold-celadon mineral sky backdrop
    sky = np.empty((rh, rw, 3), dtype=np.float32)
    sky[:, :, 0] = 0.90 - 0.16 * yn
    sky[:, :, 1] = 0.88 - 0.06 * yn
    sky[:, :, 2] = 0.78 + 0.05 * (1.0 - yn)

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            u = i / MBG_FRAMES
            ph = 2.0 * math.pi * u

            frame = sky.copy()
            # Subtle breathing golden morning sun behind ridges
            sun = np.exp(-(((xn - 0.52) / 0.36) ** 2 + ((yn - 0.30) / 0.28) ** 2)) * (0.16 + 0.04 * math.sin(ph))
            frame[:, :, 0] += sun * 0.95
            frame[:, :, 1] += sun * 0.82
            frame[:, :, 2] += sun * 0.45

            m1 = sample_periodic(mist_tex, xx - u * rw, yy + 10.0 * math.sin(ph))
            m2 = sample_periodic(mist_tex, xx - u * rw * 2.0, yy + rh * 0.4 - 8.0 * math.cos(ph))

            layers = [
                (r_far, 0.28, (0.38, 0.56, 0.58), 0.72),
                (r_mid1, 0.45, (0.18, 0.48, 0.46), 0.82),
                (r_mid2, 0.62, (0.10, 0.36, 0.38), 0.90),
                (r_near, 0.76, (0.06, 0.22, 0.26), 0.96),
            ]
            for idx_l, (ridge, mist_y, col, alpha) in enumerate(layers):
                # Gentle harmonic breathing of distant mountain silhouettes + gold mineral ridge rim
                shift_x = int(round((u * rw * (1 if idx_l % 2 == 0 else -1)) * 0.0))
                ry = np.roll(ridge, shift_x)[None, :] + 0.008 * math.sin(ph + idx_l * 1.3)
                mask = np.clip((yn - ry) / 0.012, 0.0, 1.0)
                grad = np.clip((yn - ry) / 0.30, 0.0, 1.0)
                # Mineral malachite-azurite shading fading into mist at ridge foot
                lr = col[0] + 0.14 * (1.0 - grad)
                lg = col[1] + 0.16 * (1.0 - grad)
                lb = col[2] + 0.12 * (1.0 - grad)
                a_m = (mask * alpha * (1.0 - grad * 0.42))[:, :, None]
                frame = frame * (1.0 - a_m) + np.stack([lr, lg, lb], axis=-1) * a_m

                # Drifting white valley mist veil between mountain ranges
                mv = np.exp(-(((yn - (mist_y + 0.08)) / 0.11) ** 2)) * (m1 if idx_l % 2 == 0 else m2)
                mv_a = np.clip(mv * 0.75, 0.0, 0.72)[:, :, None]
                frame = frame * (1.0 - mv_a) + np.array([0.93, 0.94, 0.90], dtype=np.float32) * mv_a

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_26_lava_black_gold_pulse() -> Path:
    """9x16 熔岩黑金暗涌脉动循环 — Volcanic obsidian crust with pulsing molten gold-orange veins."""
    out_w, out_h, rw, rh = 1080, 1920, 540, 960
    out_path = MBG_DIR / "mbg_26_熔岩黑金暗涌脉动循环_LavaBlackGoldPulse_9x16_6s.mp4"
    n1 = make_periodic_noise(rh, rw, beta=2.4, seed=2601)
    n2 = make_periodic_noise(rh, rw, beta=2.1, seed=2602)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    dither = make_dither(rh, rw, 262)

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            u = i / MBG_FRAMES
            ph = 2.0 * math.pi * u

            f1 = sample_periodic(n1, xx + 16.0 * math.cos(ph), yy - u * rh)
            f2 = sample_periodic(n2, xx - 18.0 * math.sin(ph), yy + 20.0 * math.cos(ph))
            ridge = np.abs(f1 - f2)
            # Incandescent molten cracks where f1 ≈ f2
            crack_core = np.exp(-((ridge / 0.042) ** 2))
            crack_glow = np.exp(-(ridge / 0.13))
            pulse = 0.68 + 0.32 * np.sin(ph * 2.0 - yn * 5.0 + f1 * 4.0)

            heat = np.clip(crack_core * 1.15 + crack_glow * 0.42, 0.0, 1.5) * pulse
            basalt = 0.03 + 0.05 * f1

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = basalt + 0.98 * np.power(np.clip(heat, 0, 1.3), 0.85)
            frame[:, :, 1] = basalt * 0.9 + 0.64 * np.power(np.clip(heat, 0, 1.3), 1.45)
            frame[:, :, 2] = basalt * 1.1 + 0.24 * np.power(np.clip(heat, 0, 1.3), 2.8)

            vig = 1.0 - 0.28 * ((xn - 0.5) ** 2 + (yn - 0.5) ** 2)
            frame *= vig[:, :, None]
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_27_holo_glass_refract_grid() -> Path:
    """16x9 全息玻璃折射网格循环 — Prismatic holographic glass cube tiles with iridescent wave refraction."""
    out_w, out_h, rw, rh = 1920, 1080, 960, 540
    out_path = MBG_DIR / "mbg_27_全息玻璃折射网格循环_HoloGlassRefractGrid_16x9_6s.mp4"
    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_dither(rh, rw, 273)

    # 16x9 glass square tile coordinates
    gx = x * 16.0
    gy = y * 9.0
    fx = np.mod(gx, 1.0) - 0.5
    fy = np.mod(gy, 1.0) - 0.5
    ix = np.floor(gx)
    iy = np.floor(gy)
    bevel = np.clip(1.0 - np.maximum(np.abs(fx), np.abs(fy)) * 2.0, 0.0, 1.0)
    edge_hi = np.exp(-((bevel / 0.08) ** 2))

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            ph = 2.0 * math.pi * (i / MBG_FRAMES)
            wave = np.sin(ix * 0.45 + iy * 0.55 - ph) + 0.5 * np.cos(ix * 0.30 - iy * 0.45 + ph)
            local_refract = fx * 0.45 * np.cos(wave) + fy * 0.45 * np.sin(wave)
            hue_t = (ix * 0.06 + iy * 0.08 + local_refract + 0.25 * math.sin(ph)) * 2.0 * math.pi

            # Smooth iridescent holographic spectral palette
            hr = 0.52 + 0.42 * np.sin(hue_t)
            hg = 0.55 + 0.40 * np.sin(hue_t + 2.1)
            hb = 0.68 + 0.30 * np.sin(hue_t + 4.2)

            spec = np.power(np.clip(0.5 + 0.5 * np.cos((fx + fy) * 5.0 + wave + ph), 0.0, 1.0), 4.0)
            tile_shade = 0.42 + 0.42 * (0.5 + 0.5 * wave) + 0.28 * spec

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = 0.08 + hr * tile_shade * 0.72 + edge_hi * 0.36
            frame[:, :, 1] = 0.11 + hg * tile_shade * 0.74 + edge_hi * 0.42
            frame[:, :, 2] = 0.18 + hb * tile_shade * 0.80 + edge_hi * 0.48
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_28_sakura_pink_bokeh() -> Path:
    """9x16 柔粉樱花散景流动循环 — Blush sakura pink & ivory floating glowing spring bokeh loop."""
    out_w, out_h, rw, rh = 1080, 1920, 540, 960
    out_path = MBG_DIR / "mbg_28_柔粉樱花散景流动循环_SakuraPinkBokehFlow_9x16_6s.mp4"
    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_dither(rh, rw, 284)

    rng = np.random.default_rng(2808)
    pal = [(1.0, 0.84, 0.89), (1.0, 0.72, 0.82), (1.0, 0.94, 0.96), (0.98, 0.68, 0.78), (1.0, 0.89, 0.85)]
    orbs = []
    for k in range(56):
        rad = float(rng.uniform(55, 125)) if k < 14 else (float(rng.uniform(22, 54)) if k < 36 else float(rng.uniform(7, 20)))
        alpha = float(rng.uniform(0.12, 0.22)) if k < 14 else float(rng.uniform(0.18, 0.36))
        orbs.append((
            float(rng.uniform(0, 1)) * rw, float(rng.uniform(0, 1)), float(rng.choice([1.0, 1.0, 2.0])),
            rad, alpha, float(rng.uniform(14, 38)), float(rng.uniform(0, 2 * math.pi)),
            pal[k % len(pal)], 0.78 if k < 14 else 0.32, 0.0 if k < 14 else 0.45,
        ))

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            u = i / MBG_FRAMES
            ph = 2.0 * math.pi * u
            sw = 0.5 + 0.5 * np.sin(x * 2.5 - y * 2.0 + ph)

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = 0.90 + 0.08 * (1.0 - y) + 0.04 * sw
            frame[:, :, 1] = 0.66 + 0.20 * (1.0 - y * 0.75) + 0.05 * sw
            frame[:, :, 2] = 0.74 + 0.16 * (1.0 - y * 0.65) + 0.04 * (1.0 - sw)

            for x0, y0, vy, rad, alpha, sway, p0, col, soft, ring in orbs:
                # Gently drift downward like sakura petals & bokeh (seamless vertical wrap)
                py = ((y0 + vy * u) % 1.0) * rh
                px = x0 + sway * math.sin(ph + p0)
                ef = min(py / 55.0, (rh - py) / 55.0, 1.0)
                if ef > 0.02:
                    add_disc(frame, px, py, rad, col, alpha * ef, softness=soft, ring_boost=ring)
            frame = frame / (0.86 + 0.32 * frame)
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_29_night_emerald_aurora() -> Path:
    """9x16 暗夜翡翠极光垂幕循环 — Deep midnight starfield with vertical swaying emerald aurora curtains."""
    out_w, out_h, rw, rh = 1080, 1920, 540, 960
    out_path = MBG_DIR / "mbg_29_暗夜翡翠极光垂幕循环_NightEmeraldAurora_9x16_6s.mp4"
    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_dither(rh, rw, 295)

    rng = np.random.default_rng(2909)
    st_x = rng.integers(2, rw - 2, size=120)
    st_y = rng.integers(2, rh - 2, size=120)
    st_p = rng.uniform(0, 2 * math.pi, size=120).astype(np.float32)

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            ph = 2.0 * math.pi * (i / MBG_FRAMES)
            # Tall vertical aurora drapery folds
            fold = np.sin(x * 7.5 + ph + 0.6 * np.sin(x * 3.2 - ph)) + 0.55 * np.cos(x * 13.0 - 2.0 * ph + y * 1.4)
            vert_streaks = np.power(0.5 + 0.5 * np.sin(x * 32.0 + fold * 2.2 + ph), 1.8)
            bottom_edge = 0.64 + 0.11 * np.sin(x * 4.5 + ph) + 0.05 * np.cos(x * 8.0 - ph)
            curtain_v = np.exp(-((np.maximum(bottom_edge - y, 0.0) / 0.34) ** 1.35)) * np.clip((bottom_edge - y + 0.06) / 0.07, 0.0, 1.0)
            aur = curtain_v * (0.45 + 0.55 * (0.5 + 0.5 * fold)) * (0.55 + 0.45 * vert_streaks)
            upper_teal = np.exp(-(((y - 0.25) / 0.22) ** 2)) * (0.5 + 0.5 * fold) * 0.42

            frame = np.zeros((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = 0.008 + aur * 0.06 + upper_teal * 0.18
            frame[:, :, 1] = 0.020 + 0.04 * (1.0 - y) + aur * 0.90 + upper_teal * 0.44
            frame[:, :, 2] = 0.048 + 0.06 * (1.0 - y) + aur * 0.52 + upper_teal * 0.72

            tw = 0.25 + 0.55 * (0.5 + 0.5 * np.sin(2.0 * ph + st_p))
            frame[st_y, st_x, 0] += tw * 0.85
            frame[st_y, st_x, 1] += tw * 0.96
            frame[st_y, st_x, 2] += tw * 1.00
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_30_vintage_orange_bokeh() -> Path:
    """16x9 复古胶片暖橙光斑循环 — Warm Kodak amber-orange analog film bokeh & breathing light leaks."""
    out_w, out_h, rw, rh = 1920, 1080, 960, 540
    out_path = MBG_DIR / "mbg_30_复古胶片暖橙光斑循环_VintageOrangeBokeh_16x9_6s.mp4"
    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]

    rng = np.random.default_rng(3030)
    grain = [rng.normal(0.0, 0.018, size=(rh, rw, 1)).astype(np.float32) for _ in range(30)]
    pal = [(1.0, 0.62, 0.20), (1.0, 0.78, 0.36), (0.96, 0.40, 0.14), (1.0, 0.88, 0.62)]
    orbs = []
    for k in range(44):
        rad = float(rng.uniform(45, 115)) if k < 14 else float(rng.uniform(14, 48))
        orbs.append((
            float(rng.uniform(0, 1)) * rw, float(rng.uniform(0, 1)) * rh, rad,
            float(rng.uniform(0.14, 0.30)), float(rng.uniform(18, 55)), float(rng.uniform(14, 42)),
            float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(0, 2 * math.pi)), pal[k % len(pal)],
            0.78 if k < 14 else 0.36, 0.0 if k < 14 else 0.45,
        ))

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            ph = 2.0 * math.pi * (i / MBG_FRAMES)
            frame = np.empty((rh, rw, 3), dtype=np.float32)
            # Warm dark umber-amber vintage gradient
            frame[:, :, 0] = 0.24 + 0.22 * (1.0 - x * 0.5) + 0.08 * np.sin(y * 3.0 + ph)
            frame[:, :, 1] = 0.10 + 0.11 * (1.0 - y * 0.6)
            frame[:, :, 2] = 0.04 + 0.04 * (1.0 - y)

            # Warm breathing film burn light leaks on left & right borders
            l1 = np.exp(-(((x - (0.06 + 0.08 * math.sin(ph))) / 0.28) ** 2 + ((y - 0.35) / 0.55) ** 2)) * (0.45 + 0.22 * math.sin(ph))
            l2 = np.exp(-(((x - (0.94 - 0.08 * math.cos(ph))) / 0.26) ** 2 + ((y - 0.68) / 0.50) ** 2)) * (0.38 + 0.20 * math.cos(ph))
            frame[:, :, 0] += (l1 + l2) * 0.96
            frame[:, :, 1] += l1 * 0.46 + l2 * 0.32
            frame[:, :, 2] += l1 * 0.10 + l2 * 0.08

            for x0, y0, rad, alpha, rx, ry, p1, p2, col, soft, ring in orbs:
                cx = x0 + rx * math.cos(ph + p1)
                cy = y0 + ry * math.sin(ph + p2)
                br = 0.68 + 0.32 * math.sin(ph + p1)
                add_disc(frame, cx, cy, rad, col, alpha * br, softness=soft, ring_boost=ring)

            frame = frame / (0.86 + 0.32 * frame) + grain[i % len(grain)]
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_31_deep_space_ring_warp() -> Path:
    """16x9 深空星环透视推进循环 — Advancing luminous sapphire/gold cosmic stargate rings & starfield."""
    out_w, out_h, rw, rh = 1920, 1080, 960, 540
    out_path = MBG_DIR / "mbg_31_深空星环透视推进循环_DeepSpaceRingWarp_16x9_6s.mp4"
    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    aspect = out_w / out_h
    dither = make_dither(rh, rw, 311)

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            u = i / MBG_FRAMES
            ph = 2.0 * math.pi * u
            cx = 0.5 + 0.025 * math.cos(ph)
            cy = 0.5 + 0.018 * math.sin(ph)
            dx = (x - cx) * aspect
            dy = y - cy
            r = np.sqrt(dx * dx + dy * dy) + 1e-4
            ang = np.arctan2(dy, dx)

            # Exact integer 6 rings advancing per 6s -> 100% seamless loop
            z = 1.05 / r - 6.0 * u
            dz = np.abs(np.mod(z + 0.5, 1.0) - 0.5)
            ring_w = np.clip(0.025 + 0.028 * (0.18 / np.maximum(r, 0.05)), 0.025, 0.14)
            # Segmented glowing orbital arcs (pi/3 * 6 = 2*pi -> 100% seamless!)
            seg = 0.55 + 0.45 * np.cos(ang * 6.0 + np.floor(z) * (math.pi / 3.0) + ph)
            ring_c = np.exp(-((dz / ring_w) ** 2)) * seg
            ring_g = np.exp(-dz / (ring_w * 4.5)) * (0.65 + 0.35 * seg)

            fog = 1.0 - np.exp(-((r / 0.12) ** 1.5))
            portal = np.exp(-((r / 0.16) ** 1.4)) * (0.75 + 0.25 * math.sin(ph))
            # (2*pi/3) * 6 = 4*pi -> 100% seamless gold/cyan cycle!
            gold_mix = 0.5 + 0.5 * np.sin(z * (2.0 * math.pi / 3.0))

            frame = np.zeros((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = 0.012 + (ring_g * 0.55 + ring_c * 0.85) * fog * (0.12 + 0.86 * gold_mix) + portal * 0.28
            frame[:, :, 1] = 0.020 + (ring_g * 0.62 + ring_c * 0.90) * fog * (0.82 - 0.12 * gold_mix) + portal * 0.68
            frame[:, :, 2] = 0.062 + (ring_g * 0.72 + ring_c * 0.95) * fog * (1.00 - 0.65 * gold_mix) + portal * 1.00
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_32_minimal_white_satin() -> Path:
    """9x16 极简纯白绸缎波浪循环 — Ultra-clean pearl-white & silver-ivory flowing silk satin waves."""
    out_w, out_h, rw, rh = 1080, 1920, 540, 960
    out_path = MBG_DIR / "mbg_32_极简纯白绸缎波浪循环_MinimalWhiteSatin_9x16_6s.mp4"
    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_dither(rh, rw, 322, scale=0.0018)

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            ph = 2.0 * math.pi * (i / MBG_FRAMES)
            wx = x * 3.8 + 0.45 * np.sin(y * 3.6 + ph)
            wy = y * 4.8 + 0.40 * np.cos(x * 3.2 - ph)
            h = 0.48 * np.sin(wx + wy * 0.65 + ph) + 0.30 * np.cos(wx * 1.7 - wy * 1.0 - ph) + 0.16 * np.sin(wy * 2.5 + ph)
            dy_h, dx_h = np.gradient(h)
            nx, ny = -dx_h * 12.0, -dy_h * 12.0
            inv_l = 1.0 / np.sqrt(nx * nx + ny * ny + 1.0)
            ndotl = np.clip((nx * (0.35 + 0.18 * math.cos(ph)) + ny * (-0.30 + 0.15 * math.sin(ph)) + 0.90) * inv_l, 0.0, 1.0)
            spec = np.power(ndotl, 5.0)
            val = 0.78 + 0.17 * ndotl + 0.09 * spec

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            # Subtle cool-silver valleys -> warm pearl-white highlights
            frame[:, :, 0] = np.clip(val * 0.985 + 0.015 * spec, 0.0, 1.0)
            frame[:, :, 1] = np.clip(val * 0.988 + 0.012 * spec, 0.0, 1.0)
            frame[:, :, 2] = np.clip(val * 1.005, 0.0, 1.0)
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_33_cyber_scanline_matrix() -> Path:
    """16x9 赛博霓虹扫描线矩阵循环 — Glyphless cyber matrix grid swept by neon radar scanlines."""
    out_w, out_h, rw, rh = 1920, 1080, 960, 540
    out_path = MBG_DIR / "mbg_33_赛博霓虹扫描线矩阵循环_CyberScanlineMatrix_16x9_6s.mp4"
    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_dither(rh, rw, 333)

    gx = np.exp(-((np.abs(np.mod(x * 24.0 + 0.5, 1.0) - 0.5) / 0.028) ** 2))
    gy = np.exp(-((np.abs(np.mod(y * 14.0 + 0.5, 1.0) - 0.5) / 0.028) ** 2))
    grid = np.maximum(gx, gy)
    nodes = gx * gy
    scanlines = 0.88 + 0.12 * np.sin(y * rh * math.pi * 0.5)

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            u = i / MBG_FRAMES
            ph = 2.0 * math.pi * u

            # Seamless wrapping horizontal & vertical neon radar sweeps
            dx_s = np.mod(x - u, 1.0)
            d_x = np.minimum(dx_s, 1.0 - dx_s)
            sweep_x = np.exp(-((d_x / 0.065) ** 2)) + 0.35 * np.exp(-dx_s / 0.16) * (dx_s < 0.4)

            dy_s = np.mod(y - u * 2.0, 1.0)
            d_y = np.minimum(dy_s, 1.0 - dy_s)
            sweep_y = np.exp(-((d_y / 0.055) ** 2))

            pulse_node = nodes * (0.4 + 0.8 * (0.5 + 0.5 * np.sin(x * 12.0 + y * 9.0 - 2.0 * ph)))

            frame = np.zeros((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = (0.015 + grid * 0.04 + sweep_y * 0.72 + pulse_node * 0.35 + sweep_x * grid * 0.25) * scanlines
            frame[:, :, 1] = (0.025 + grid * 0.14 + sweep_x * 0.55 + sweep_y * 0.14 + pulse_node * 0.85 + sweep_x * grid * 0.78) * scanlines
            frame[:, :, 2] = (0.055 + grid * 0.22 + sweep_x * 0.72 + sweep_y * 0.68 + pulse_node * 1.00 + sweep_x * grid * 0.92) * scanlines
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_34_dunhuang_ochre_gold_sand() -> Path:
    """9x16 敦煌赭石金沙流光循环 — Wind-sculpted Dunhuang ochre-gold desert ripples & drifting sand shimmer."""
    out_w, out_h, rw, rh = 1080, 1920, 540, 960
    out_path = MBG_DIR / "mbg_34_敦煌赭石金沙流光循环_DunhuangOchreGoldSand_9x16_6s.mp4"
    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_dither(rh, rw, 344)

    # Fine desert sand grain texture
    sand_grain = make_periodic_noise(rh, rw, beta=1.2, seed=3404, cutoff=0.40)

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            u = i / MBG_FRAMES
            ph = 2.0 * math.pi * u

            # Sweeping wind-carved sand dune ripples (exact integer phase flow)
            warp = 0.65 * np.sin(y * 5.2 + ph) + 0.35 * np.cos(x * 3.4 - ph)
            rip = np.sin((x * 11.0 + y * 6.5) + warp * 1.8 - 2.0 * ph) + 0.35 * np.sin((x * 23.0 + y * 13.0) - 4.0 * ph)
            dy_r, dx_r = np.gradient(rip)
            slope = np.clip(0.5 + 0.45 * dx_r * 8.0 + 0.25 * dy_r * 8.0, 0.0, 1.2)
            # Drifting golden wind dust veil
            dust = sample_periodic(sand_grain, np.arange(rw, dtype=np.float32)[None, :] - u * rw, np.arange(rh, dtype=np.float32)[:, None] + 24.0 * math.sin(ph))
            shimmer = np.power(np.clip(slope * 0.85, 0.0, 1.0), 3.0) * (0.65 + 0.35 * dust)

            # Deep terracotta-bronze shadow -> Dunhuang ochre -> warm sunlit gold ridge
            frame = np.empty((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = 0.26 + 0.56 * np.clip(slope, 0, 1) + 0.28 * shimmer + 0.06 * (dust - 0.5)
            frame[:, :, 1] = 0.12 + 0.38 * np.power(np.clip(slope, 0, 1), 1.15) + 0.26 * shimmer + 0.04 * (dust - 0.5)
            frame[:, :, 2] = 0.05 + 0.14 * np.power(np.clip(slope, 0, 1), 1.55) + 0.14 * shimmer
            vig = 1.0 - 0.22 * ((x - 0.5) ** 2 + (y - 0.5) ** 2)
            frame *= vig[:, :, None]
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_35_glacier_blue_facets() -> Path:
    """16x9 清冷冰川蓝白棱面循环 — Crisp Arctic glacial cobalt-cyan crystalline faceted ice planes."""
    out_w, out_h, rw, rh = 1920, 1080, 960, 540
    out_path = MBG_DIR / "mbg_35_清冷冰川蓝白棱面循环_GlacierBlueFacets_16x9_6s.mp4"
    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_dither(rh, rw, 355)

    a1 = x * 6.4 + y * 2.2
    a2 = -x * 4.8 + y * 5.6
    a3 = x * 2.6 - y * 6.8
    a4 = x * 8.2 - y * 1.8

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            ph = 2.0 * math.pi * (i / MBG_FRAMES)
            f1 = np.abs(np.mod((a1 + 0.28 * math.sin(ph)) / 2.0, 1.0) - 0.5) * 2.0
            f2 = np.abs(np.mod((a2 - 0.24 * math.cos(ph)) / 2.0, 1.0) - 0.5) * 2.0
            f3 = np.abs(np.mod((a3 + 0.22 * math.sin(ph + 1.0)) / 2.0, 1.0) - 0.5) * 2.0
            f4 = np.abs(np.mod((a4 - 0.18 * math.cos(2.0 * ph)) / 2.0, 1.0) - 0.5) * 2.0

            # Quantized crystalline facet shade (creates crisp polygonal ice planes!)
            facet = np.floor((0.40 * f1 + 0.35 * f2 + 0.25 * f3) * 6.0) / 6.0
            smooth_f = 0.45 * facet + 0.55 * (0.35 * f1 + 0.35 * f2 + 0.30 * f4)
            ridge = np.exp(-((np.abs(f1 - f2) / 0.04) ** 2)) + 0.7 * np.exp(-((np.abs(f2 - f3) / 0.045) ** 2))
            sweep = np.exp(-(((x * 0.8 - y * 0.35 - (0.35 + 0.40 * math.sin(ph))) / 0.18) ** 2)) * 0.32

            frame = np.empty((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = 0.06 + 0.56 * np.power(smooth_f, 1.6) + ridge * 0.26 + sweep * 0.65
            frame[:, :, 1] = 0.26 + 0.62 * np.power(smooth_f, 1.1) + ridge * 0.34 + sweep * 0.82
            frame[:, :, 2] = 0.48 + 0.50 * smooth_f + ridge * 0.38 + sweep * 0.92
            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


def build_mbg_36_champagne_spiral_dust() -> Path:
    """9x16 奢华香槟微粒螺旋循环 — Prestige obsidian-gold ascending 3D champagne particle helix."""
    out_w, out_h, rw, rh = 1080, 1920, 540, 960
    out_path = MBG_DIR / "mbg_36_奢华香槟微粒螺旋循环_ChampagneSpiralDust_9x16_6s.mp4"
    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]
    dither = make_dither(rh, rw, 366)

    rng = np.random.default_rng(3606)
    n_p = 150
    p_y0 = rng.uniform(0.0, 1.0, size=n_p).astype(np.float32)
    p_strand = rng.integers(0, 2, size=n_p)  # twin golden DNA-like luxury light helix
    p_jitter_r = rng.uniform(-32.0, 32.0, size=n_p).astype(np.float32)
    p_jitter_a = rng.uniform(-0.35, 0.35, size=n_p).astype(np.float32)
    p_rad = rng.uniform(2.0, 7.5, size=n_p).astype(np.float32)
    p_ph = rng.uniform(0, 2 * math.pi, size=n_p).astype(np.float32)

    proc = open_mp4(out_path, out_w, out_h, MBG_FPS)
    assert proc.stdin is not None
    try:
        for i in range(MBG_FRAMES):
            u = i / MBG_FRAMES
            ph = 2.0 * math.pi * u

            # Subtle central warm bronze vertical aura over obsidian velvet
            aura = np.exp(-(((x - 0.5) / 0.34) ** 2)) * (0.85 + 0.15 * math.sin(ph))
            frame = np.empty((rh, rw, 3), dtype=np.float32)
            frame[:, :, 0] = 0.025 + aura * 0.16
            frame[:, :, 1] = 0.020 + aura * 0.11
            frame[:, :, 2] = 0.018 + aura * 0.04

            # Glowing soft spiral core ribbon glow
            for st in (0, 1):
                ang_r = (y * 2.0 + u * 2.0) * 2.0 * math.pi + st * math.pi
                rx_line = 0.5 + 0.24 * np.cos(ang_r)
                depth_r = 0.55 + 0.45 * np.sin(ang_r)
                rib = np.exp(-(((x - rx_line) / 0.045) ** 2)) * depth_r * 0.24
                frame[:, :, 0] += rib * 0.98
                frame[:, :, 1] += rib * 0.78
                frame[:, :, 2] += rib * 0.34

            # 150 sparkling champagne gold particles ascending along twin helix (exact vertical wrap = 1.0!)
            for k in range(n_p):
                yn_k = (p_y0[k] - u) % 1.0
                py = yn_k * rh
                ang = (yn_k * 2.0 + u * 2.0) * 2.0 * math.pi + p_strand[k] * math.pi + p_jitter_a[k]
                radius_x = 135.0 + p_jitter_r[k]
                px = rw * 0.5 + radius_x * math.cos(ang)
                depth = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(ang))
                tw = 0.55 + 0.45 * math.sin(2.0 * ph + p_ph[k])
                ef = min(py / 48.0, (rh - py) / 48.0, 1.0)
                if ef > 0.02:
                    add_disc(
                        frame, float(px), float(py), float(p_rad[k] * (0.7 + 0.5 * depth)),
                        (1.0, 0.88, 0.52), 0.72 * depth * tw * ef, softness=0.58,
                    )

            proc.stdin.write(frame_to_bytes(frame, out_w, out_h, dither))
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {out_path.name}")
    return out_path


# ==================== PART 2: 16 MOTION GRAPHICS OVERLAYS (mg_21..mg_36) ====================


def _build_chapter_wipe(out_path: Path, w: int, h: int, vertical: bool) -> Path:
    rw, rh, dur = w // 2, h // 2, 3.5
    n_frames = int(MG_FPS * dur)
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=True)
    accent = (40, 238, 255) if vertical else (245, 200, 96)
    band_h = 260 if vertical else 190
    cy = rh // 2
    try:
        for i in range(n_frames):
            t = i / MG_FPS
            # Wipe in 0..0.65, hold 0.65..2.85, wipe out 2.85..3.5
            if t < 0.65:
                x_left, x_right = 0, int(rw * ease_out_cubic(t / 0.65))
                lead_x = x_right
                sweeping = True
            elif t <= 2.85:
                x_left, x_right = 0, rw
                lead_x = -1
                sweeping = False
            else:
                x_left, x_right = int(rw * ease_in_cubic((t - 2.85) / 0.65)), rw
                lead_x = x_left
                sweeping = True

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            if x_right > x_left + 4:
                y0, y1 = cy - band_h // 2, cy + band_h // 2
                draw.rectangle((x_left, y0, x_right, y1), fill=(12, 16, 26, 224))
                draw.line((x_left, y0, x_right, y0), fill=(accent[0], accent[1], accent[2], 245), width=3)
                draw.line((x_left, y1, x_right, y1), fill=(accent[0], accent[1], accent[2], 245), width=3)
                draw.line((x_left, y0 + 10, x_right, y0 + 10), fill=(255, 255, 255, 90), width=1)
                draw.line((x_left, y1 - 10, x_right, y1 - 10), fill=(255, 255, 255, 90), width=1)
                if sweeping and 0 <= lead_x <= rw:
                    draw.line((lead_x, y0 - 18, lead_x, y1 + 18), fill=(255, 255, 255, 255), width=5)
            enc.write_rgba_pil(bloom_rgba(img, radius=10.0, intensity=0.72))
    finally:
        enc.close()
    return out_path


def build_mg_21_chapter_wipe_16x9() -> Path:
    return _build_chapter_wipe(MG_DIR / "mg_21_极简章节切换擦除底卡_ChapterDividerWipe_16x9_3.5s.mp4", 1920, 1080, False)


def build_mg_22_chapter_wipe_9x16() -> Path:
    return _build_chapter_wipe(MG_DIR / "mg_22_竖屏章节转场擦除底卡_ChapterDividerWipe_9x16_3.5s.mp4", 1080, 1920, True)


def _draw_perimeter_trace(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, frac: float, col: tuple[int, int, int, int], width: int) -> None:
    """Draw a continuous animated rectangle perimeter from top-left clockwise up to fraction [0, 1]."""
    w = x1 - x0
    h = y1 - y0
    perim = 2.0 * (w + h)
    rem = clamp01(frac) * perim
    segs = [((x0, y0), (x1, y0), w), ((x1, y0), (x1, y1), h), ((x1, y1), (x0, y1), w), ((x0, y1), (x0, y0), h)]
    for (ax, ay), (bx, by), length in segs:
        if rem <= 0:
            break
        f = min(1.0, rem / max(length, 1e-5))
        draw.line((ax, ay, ax + (bx - ax) * f, ay + (by - ay) * f), fill=col, width=width)
        rem -= length


def _build_neon_quote_frame(out_path: Path, w: int, h: int, vertical: bool) -> Path:
    rw, rh, dur = w // 2, h // 2, 4.0
    n_frames = int(MG_FPS * dur)
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=False)
    box_w, box_h = (420, 320) if vertical else (660, 290)
    x0, y0 = (rw - box_w) // 2, (rh - box_h) // 2
    x1, y1 = x0 + box_w, y0 + box_h
    c1 = (35, 240, 255) if vertical else (55, 232, 255)
    c2 = (255, 65, 205) if vertical else (248, 202, 92)
    try:
        for i in range(n_frames):
            t = i / MG_FPS
            u = envelope_in_hold_out(t, 0.78, 3.22, dur)
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            if u > 0.01:
                _draw_perimeter_trace(draw, x0, y0, x1, y1, u, (c1[0], c1[1], c1[2], 250), 4)
                _draw_perimeter_trace(draw, x0 + 10, y0 + 10, x1 - 10, y1 - 10, max(0.0, u * 1.15 - 0.15), (c2[0], c2[1], c2[2], 210), 2)
                # Geometric quotation-bar double slashes at top-left & bottom-right corners
                qa = int(245 * clamp01((u - 0.3) / 0.5))
                if qa > 4:
                    for ox in (0, 14):
                        draw.polygon([(x0 + 24 + ox, y0 - 16), (x0 + 32 + ox, y0 - 16), (x0 + 26 + ox, y0 + 14), (x0 + 18 + ox, y0 + 14)], fill=(255, 255, 255, qa))
                        draw.polygon([(x1 - 38 + ox, y1 - 14), (x1 - 30 + ox, y1 - 14), (x1 - 36 + ox, y1 + 16), (x1 - 44 + ox, y1 + 16)], fill=(c2[0], c2[1], c2[2], qa))
            enc.write_rgba_pil(bloom_rgba(img, radius=13.0, intensity=0.92))
    finally:
        enc.close()
    return out_path


def build_mg_23_neon_quote_9x16() -> Path:
    return _build_neon_quote_frame(MG_DIR / "mg_23_霓虹发光空白金句框_NeonQuoteFrame_9x16_4s.mp4", 1080, 1920, True)


def build_mg_24_neon_quote_16x9() -> Path:
    return _build_neon_quote_frame(MG_DIR / "mg_24_霓虹发光空白金句框_NeonQuoteFrame_16x9_4s.mp4", 1920, 1080, False)


def build_mg_25_corner_badge_pulse() -> Path:
    """9x16 Floating Empty Corner Badge Pulse Ring (+ true alpha WebM)."""
    w, h, rw, rh, dur = 1080, 1920, 540, 960, 4.0
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_25_角落脉冲徽章光环组件_CornerBadgePulse_9x16_4s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=True)
    cx, cy, rad = rw - 108, 128, 56
    try:
        for i in range(n_frames):
            t = i / MG_FPS
            u = envelope_in_hold_out(t, 0.45, 3.55, dur)
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            if u > 0.01:
                # 2 rhythmic expanding radar pulse rings
                for off in (0.0, 0.5):
                    pu = (t * 0.9 + off) % 1.0
                    pr = rad + pu * 46
                    pa = int(190 * (1.0 - pu) ** 1.4 * u)
                    if pa > 2:
                        draw.ellipse((cx - pr, cy - pr, cx + pr, cy + pr), outline=(50, 238, 255, pa), width=3)
                # Empty dark frosted badge center + golden-cyan rotating segmented arc
                cur_r = int(rad * ease_out_back(u, 1.2))
                draw.ellipse((cx - cur_r, cy - cur_r, cx + cur_r, cy + cur_r), fill=(16, 26, 44, int(195 * u)), outline=(245, 205, 102, int(245 * u)), width=3)
                rot = t * 110.0
                for q in range(3):
                    a0 = rot + q * 120
                    draw.arc((cx - cur_r - 10, cy - cur_r - 10, cx + cur_r + 10, cy + cur_r + 10), start=a0, end=a0 + 72, fill=(45, 240, 255, int(235 * u)), width=4)
            enc.write_rgba_pil(bloom_rgba(img, radius=11.0, intensity=0.82))
    finally:
        enc.close()
    return out_path


def build_mg_26_speed_ramp_brackets() -> Path:
    """16x9 Dynamic Speed-Ramp Flash Focus Brackets (3s 60fps on pure black)."""
    w, h, rw, rh, dur = 1920, 1080, 960, 540, 3.0
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_26_变速冲刺高能闪切括号_SpeedRampBrackets_16x9_3s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=False)
    cx, cy = rw // 2, rh // 2
    try:
        for i in range(n_frames):
            t = i / MG_FPS
            u = envelope_in_hold_out(t, 0.32, 2.62, dur)
            # Snap inward rapidly from outer frame edges -> lock onto inner dynamic viewport -> rhythmic micro-zoom pulse!
            snap = ease_out_back(clamp01(t / 0.36), 1.3) if t < 2.6 else (1.0 - ease_in_cubic((t - 2.6) / 0.4))
            pulse = 1.0 + 0.03 * math.sin(t * 14.0)
            hx = int((460 - 155 * snap) * pulse)
            hy = int((255 - 88 * snap) * pulse)
            L = 62
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            if u > 0.01:
                flash = max(0.0, 1.0 - abs(t - 0.35) / 0.16)
                off = int(10 * flash + 3)
                for ox, col in ((-off, (255, 62, 165, int(205 * u))), (off, (35, 242, 255, int(205 * u))), (0, (255, 252, 245, int(250 * u)))):
                    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                        x0, y0 = cx + sx * hx + ox, cy + sy * hy
                        draw.line((x0, y0, x0 - sx * L, y0), fill=col, width=5)
                        draw.line((x0, y0, x0, y0 - sy * L), fill=col, width=5)
                # Speed dash accents on left/right center horizon
                dash_l = int(58 * u)
                draw.line((cx - hx - 36 - dash_l, cy, cx - hx - 22, cy), fill=(40, 242, 255, int(230 * u)), width=3)
                draw.line((cx + hx + 22, cy, cx + hx + 36 + dash_l, cy), fill=(255, 200, 78, int(230 * u)), width=3)
            enc.write_rgba_pil(bloom_rgba(img, radius=12.0, intensity=0.90))
    finally:
        enc.close()
    return out_path


def build_mg_27_vertical_stepper() -> Path:
    """9x16 Vertical 4-Node Chapter Timeline Stepper (+ true alpha WebM)."""
    w, h, rw, rh, dur = 1080, 1920, 540, 960, 4.5
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_27_竖屏章节节点步骤进度条_VerticalStepper_9x16_4.5s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=True)
    x_line = 82
    ys = [180, 380, 580, 780]
    try:
        for i in range(n_frames):
            t = i / MG_FPS
            prog = ease_in_out_cubic(clamp01(t / 3.9))
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            # Base dim track
            draw.line((x_line, ys[0], x_line, ys[-1]), fill=(85, 130, 165, 110), width=5)
            cur_y = ys[0] + (ys[-1] - ys[0]) * prog
            draw.line((x_line, ys[0], x_line, cur_y), fill=(40, 240, 255, 250), width=6)

            for idx, ny in enumerate(ys):
                node_t = idx / 3.0
                active = prog >= node_t - 0.01
                if active:
                    dt_n = clamp01((prog - node_t) * 6.0)
                    pr = 18 + 26 * dt_n
                    pa = int(190 * (1.0 - dt_n))
                    if pa > 2:
                        draw.ellipse((x_line - pr, ny - pr, x_line + pr, ny + pr), outline=(40, 240, 255, pa), width=3)
                    draw.ellipse((x_line - 15, ny - 15, x_line + 15, ny + 15), fill=(18, 30, 48, 235), outline=(45, 242, 255, 255), width=4)
                    draw.ellipse((x_line - 6, ny - 6, x_line + 6, ny + 6), fill=(255, 245, 210, 255))
                    # Subtle blank glass pill slot extending right from each lit milestone node
                    pill_w = int(190 * ease_out_cubic(clamp01((prog - node_t) * 4.5)))
                    if pill_w > 12:
                        draw.rounded_rectangle((x_line + 26, ny - 18, x_line + 26 + pill_w, ny + 18), radius=9, fill=(18, 30, 48, 170), outline=(80, 225, 255, 175), width=2)
                else:
                    draw.ellipse((x_line - 12, ny - 12, x_line + 12, ny + 12), fill=(16, 24, 38, 180), outline=(110, 150, 185, 145), width=2)
            enc.write_rgba_pil(bloom_rgba(img, radius=10.0, intensity=0.75))
    finally:
        enc.close()
    return out_path


def build_mg_28_horizontal_stepper() -> Path:
    """16x9 Horizontal 4-Node Chapter Timeline Stepper (4.5s 60fps on pure black)."""
    w, h, rw, rh, dur = 1920, 1080, 960, 540, 4.5
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_28_横屏章节节点步骤进度条_HorizontalStepper_16x9_4.5s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=False)
    y_line = rh - 82
    xs = [150, 370, 590, 810]
    try:
        for i in range(n_frames):
            t = i / MG_FPS
            prog = ease_in_out_cubic(clamp01(t / 3.9))
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            draw.line((xs[0], y_line, xs[-1], y_line), fill=(115, 105, 85, 120), width=4)
            cur_x = xs[0] + (xs[-1] - xs[0]) * prog
            draw.line((xs[0], y_line, cur_x, y_line), fill=(248, 204, 92, 255), width=5)

            for idx, nx in enumerate(xs):
                nt = idx / 3.0
                active = prog >= nt - 0.01
                pts = [(nx, y_line - 14), (nx + 14, y_line), (nx, y_line + 14), (nx - 14, y_line)]
                if active:
                    dt_n = clamp01((prog - nt) * 6.0)
                    pr = 16 + 26 * dt_n
                    pa = int(185 * (1.0 - dt_n))
                    if pa > 2:
                        draw.ellipse((nx - pr, y_line - pr, nx + pr, y_line + pr), outline=(255, 222, 125, pa), width=3)
                    draw.polygon(pts, fill=(255, 225, 130, 255), outline=(255, 252, 235, 255))
                    # Subtle blank glass tag card rising above each lit node
                    ch = int(34 * ease_out_cubic(clamp01((prog - nt) * 4.5)))
                    if ch > 6:
                        draw.rounded_rectangle((nx - 62, y_line - 24 - ch, nx + 62, y_line - 24), radius=7, fill=(24, 22, 26, 175), outline=(245, 202, 98, 190), width=2)
                else:
                    draw.polygon(pts, fill=(22, 22, 28, 200), outline=(145, 132, 105, 155))
            enc.write_rgba_pil(bloom_rgba(img, radius=11.0, intensity=0.82))
    finally:
        enc.close()
    return out_path


def build_mg_29_circular_audio_spectrum() -> Path:
    """9x16 Seamless 5s Looping Circular Audio Spectrum Ring (60fps on pure black)."""
    w, h, rw, rh, dur = 1080, 1920, 540, 960, 5.0
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_29_环形频谱音频律动光圈_CircularAudioSpectrum_9x16_5s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=False)
    cx, cy, r_base = rw // 2, rh // 2, 128
    n_bars = 72
    rng = np.random.default_rng(2929)
    f1 = rng.integers(2, 6, size=n_bars)
    f2 = rng.integers(5, 10, size=n_bars)
    p1 = rng.uniform(0, 2 * math.pi, size=n_bars)
    p2 = rng.uniform(0, 2 * math.pi, size=n_bars)
    try:
        for i in range(n_frames):
            ph = 2.0 * math.pi * (i / n_frames)
            beat = 0.70 + 0.30 * max(0.0, math.sin(4.0 * ph)) ** 2
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            draw.ellipse((cx - r_base, cy - r_base, cx + r_base, cy + r_base), outline=(210, 245, 255, 215), width=3)
            for k in range(n_bars):
                ang = (k / n_bars) * 2.0 * math.pi - math.pi * 0.5
                # Symmetric energy around vertical axis so visual balance is crisp
                sym_k = min(k, n_bars - k)
                amp = (
                    0.48 * (0.5 + 0.5 * math.sin(f1[sym_k] * ph + p1[sym_k]))
                    + 0.32 * (0.5 + 0.5 * math.cos(f2[sym_k] * ph + p2[sym_k]))
                    + 0.20 * (0.5 + 0.5 * math.sin(3.0 * ph + ang * 4.0))
                )
                bh = (12.0 + 96.0 * amp * beat)
                r0 = r_base - bh * 0.18
                r1 = r_base + bh
                tc = sym_k / (n_bars / 2.0)
                col = (int(35 + 215 * tc), int(238 - 110 * tc), int(255 - 85 * (tc ** 2)), 245)
                draw.line(
                    (cx + r0 * math.cos(ang), cy + r0 * math.sin(ang),
                     cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)),
                    fill=col,
                    width=5,
                )
            enc.write_rgba_pil(bloom_rgba(img, radius=13.0, intensity=0.92))
    finally:
        enc.close()
    return out_path


def build_mg_30_brush_lower_third() -> Path:
    """16x9 Organic Ink & Gold Calligraphic Brush-Stroke Empty Lower-Third (+ true alpha WebM)."""
    w, h, rw, rh, dur = 1920, 1080, 960, 540, 4.0
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_30_国风笔触空白字幕条滑入_BrushLowerThird_16x9_4s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=True)

    # Pre-synthesize an organic calligraphic sumi-ink & antique-gold dry-brush plaque
    bw, bh = 520, 112
    x_pos, y_pos = 58, rh - 160
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    xn, yn = xx / bw, yy / bh
    rng = np.random.default_rng(3003)
    bristle = np.sin(yn * 95.0 + rng.uniform(0, 6.28)) * 0.15 + np.sin(yn * 210.0) * 0.10
    # Organic tapered dry-brush mask along left/right & top/bottom edges
    edge_y = np.clip((0.46 - np.abs(yn - 0.5) + 0.04 * np.sin(xn * 18.0) + bristle * 0.06) / 0.10, 0.0, 1.0)
    edge_x = np.clip((xn - 0.02 + bristle * 0.04) / 0.06, 0.0, 1.0) * np.clip((0.97 - xn + bristle * 0.08) / 0.12, 0.0, 1.0)
    alpha_mask = np.clip(edge_y * edge_x * (0.90 + 0.10 * np.cos(xn * 25.0 + yn * 12.0)), 0.0, 1.0)

    brush_rgba = np.zeros((bh, bw, 4), dtype=np.uint8)
    # Deep sumi-ink charcoal interior with warm gold brush edge highlight along lower edge
    gold_band = np.exp(-(((yn - 0.84) / 0.08) ** 2)) * alpha_mask
    brush_rgba[:, :, 0] = np.clip((0.10 + 0.78 * gold_band) * 255, 0, 255).astype(np.uint8)
    brush_rgba[:, :, 1] = np.clip((0.11 + 0.58 * gold_band) * 255, 0, 255).astype(np.uint8)
    brush_rgba[:, :, 2] = np.clip((0.13 + 0.22 * gold_band) * 255, 0, 255).astype(np.uint8)
    brush_rgba[:, :, 3] = np.clip(alpha_mask * 238, 0, 255).astype(np.uint8)
    brush_pil = Image.fromarray(brush_rgba, mode="RGBA")

    try:
        for i in range(n_frames):
            t = i / MG_FPS
            u = envelope_in_hold_out(t, 0.62, 3.35, dur)
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            cw = int(bw * u)
            if cw > 4:
                crop = brush_pil.crop((0, 0, cw, bh))
                img.alpha_composite(crop, (x_pos, y_pos))
                # Subtle cinnabar-red seal square ornament on left end
                draw = ImageDraw.Draw(img)
                draw.rounded_rectangle((x_pos - 16, y_pos + 24, x_pos - 4, y_pos + bh - 24), radius=3, fill=(198, 46, 38, int(235 * u)))
            enc.write_rgba_pil(bloom_rgba(img, radius=6.0, intensity=0.38))
    finally:
        enc.close()
    return out_path


def build_mg_31_cyber_hud_telemetry() -> Path:
    """16x9 Glyphless Cyber HUD Telemetry Border (+ true alpha WebM, strictly zero readable text)."""
    w, h, rw, rh, dur = 1920, 1080, 960, 540, 5.0
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_31_赛博HUD抽象遥测边框_CyberHUDTelemetry_16x9_5s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=True)
    try:
        for i in range(n_frames):
            ph = 2.0 * math.pi * (i / n_frames)
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            cyan = (38, 236, 255, 225)
            amber = (255, 198, 72, 220)
            dim = (55, 165, 210, 110)

            # Outer chamfered sci-fi visor border
            m, ch = 22, 32
            pts = [
                (m + ch, m), (rw - m - ch, m), (rw - m, m + ch), (rw - m, rh - m - ch),
                (rw - m - ch, rh - m), (m + ch, rh - m), (m, rh - m - ch), (m, m + ch),
            ]
            draw.polygon(pts, outline=dim, width=2)
            # Thick glowing corner tech chevrons
            for x0, y0, sx, sy in ((m, m, 1, 1), (rw - m, m, -1, 1), (m, rh - m, 1, -1), (rw - m, rh - m, -1, -1)):
                draw.line((x0 + sx * ch, y0, x0 + sx * (ch + 68), y0), fill=cyan, width=3)
                draw.line((x0, y0 + sy * ch, x0, y0 + sy * (ch + 52)), fill=cyan, width=3)

            # Left margin animated telemetry equalizer bars (abstract, zero text)
            for k in range(14):
                by = 128 + k * 20
                bw_bar = int(14 + 34 * (0.5 + 0.5 * math.sin(2.0 * ph + k * 0.65)))
                draw.rectangle((40, by, 40 + bw_bar, by + 9), fill=cyan if k % 4 != 0 else amber)

            # Right margin rotating mini abstract radar dial + altitude tick strip
            rcx, rcy, rr = rw - 74, 118, 34
            draw.ellipse((rcx - rr, rcy - rr, rcx + rr, rcy + rr), outline=dim, width=2)
            draw.ellipse((rcx - rr // 2, rcy - rr // 2, rcx + rr // 2, rcy + rr // 2), outline=dim, width=1)
            sa = -math.pi * 0.5 + 2.0 * ph
            draw.line((rcx, rcy, rcx + rr * math.cos(sa), rcy + rr * math.sin(sa)), fill=cyan, width=3)
            for k in range(12):
                ty = 185 + k * 22
                tl = 22 if (k + i // 15) % 4 == 0 else 11
                draw.line((rw - 42 - tl, ty, rw - 42, ty), fill=cyan if tl > 15 else dim, width=2)

            # Bottom abstract telemetry oscilloscope waveform strip (zero digits!)
            wpts = []
            for s in range(42):
                wx = 340 + s * 7
                wy = rh - 44 + 10.0 * math.sin(s * 0.55 - 3.0 * ph) * math.cos(s * 0.2 + ph)
                wpts.append((wx, wy))
            draw.line(wpts, fill=amber, width=2)

            enc.write_rgba_pil(bloom_rgba(img, radius=8.0, intensity=0.62))
    finally:
        enc.close()
    return out_path


def build_mg_32_film_sprocket_scroll() -> Path:
    """9x16 Seamless 5s Looping 35mm Film Sprocket Scroll Overlay (60fps on pure black)."""
    w, h, rw, rh, dur = 1080, 1920, 540, 960, 5.0
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_32_复古胶片齿孔滚动叠加层_FilmSprocketScroll_9x16_5s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=False)
    pitch = 80  # 12 sprockets fit cleanly in 960px height
    try:
        for i in range(n_frames):
            u = i / n_frames
            # Scrolls exact integer 6 pitches per 5s -> 100% seamless loop
            offset = (u * 6.0 * pitch) % pitch
            flicker = 0.88 + 0.12 * math.sin(2.0 * math.pi * u * 12.0)
            amber = (240, 196, 125, int(210 * flicker))
            rail = (180, 132, 72, int(115 * flicker))

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            # Subtle warm vintage film rail lines
            draw.line((54, 0, 54, rh), fill=rail, width=2)
            draw.line((rw - 54, 0, rw - 54, rh), fill=rail, width=2)
            # Scrolling 35mm sprockets on left & right margins
            y_cur = -pitch + offset
            while y_cur < rh + pitch:
                draw.rounded_rectangle((14, y_cur, 42, y_cur + 44), radius=6, outline=amber, width=3)
                draw.rounded_rectangle((rw - 42, y_cur, rw - 14, y_cur + 44), radius=6, outline=amber, width=3)
                y_cur += pitch
            enc.write_rgba_pil(bloom_rgba(img, radius=8.0, intensity=0.58))
    finally:
        enc.close()
    return out_path


def build_mg_33_luxury_gold_flourish_frame() -> Path:
    """9x16 Animated Art-Deco Luxury Gold Corner Flourish Frame (4s 60fps on pure black)."""
    w, h, rw, rh, dur = 1080, 1920, 540, 960, 4.0
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_33_奢华鎏金雕花四角边框_LuxuryGoldFlourishFrame_9x16_4s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=False)
    m = 26
    try:
        for i in range(n_frames):
            t = i / MG_FPS
            u = envelope_in_hold_out(t, 0.75, 3.25, dur)
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            if u > 0.01:
                gold = (244, 198, 92, int(250 * u))
                pale = (255, 236, 178, int(225 * u))
                _draw_perimeter_trace(draw, m, m, rw - m, rh - m, u, gold, 3)
                _draw_perimeter_trace(draw, m + 10, m + 10, rw - m - 10, rh - m - 10, max(0.0, u * 1.15 - 0.15), pale, 1)

                # Art-Deco stepped geometric corner flourishes blooming at all 4 corners
                fl = ease_out_back(clamp01((u - 0.2) / 0.6), 1.1)
                if fl > 0.05:
                    sz = int(42 * fl)
                    for cx0, cy0, sx, sy in ((m, m, 1, 1), (rw - m, m, -1, 1), (m, rh - m, 1, -1), (rw - m, rh - m, -1, -1)):
                        # Stepped Art-Deco filigree corner bracket + diamond stud
                        draw.line((cx0 + sx * sz, cy0 + sy * 10, cx0 + sx * 10, cy0 + sy * sz), fill=pale, width=2)
                        draw.line((cx0 + sx * int(sz * 1.4), cy0 + sy * 4, cx0 + sx * 4, cy0 + sy * int(sz * 1.4)), fill=gold, width=2)
                        dx_c, dy_c = cx0 + sx * 18, cy0 + sy * 18
                        draw.polygon([(dx_c, dy_c - 7), (dx_c + 7, dy_c), (dx_c, dy_c + 7), (dx_c - 7, dy_c)], fill=pale)
            enc.write_rgba_pil(bloom_rgba(img, radius=11.0, intensity=0.85))
    finally:
        enc.close()
    return out_path


def build_mg_34_split_compare_slider() -> Path:
    """16x9 Animated Before/After Split-Compare Slider Bar (4s 60fps on pure black)."""
    w, h, rw, rh, dur = 1920, 1080, 960, 540, 4.0
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_34_前后对比动态滑动分割线_SplitCompareSlider_16x9_4s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=False)
    cy = rh // 2
    try:
        for i in range(n_frames):
            t = i / MG_FPS
            # Smooth periodic-like glide: center -> right -> left -> center
            u = t / dur
            sx = int(rw * (0.5 + 0.34 * math.sin(2.0 * math.pi * u)))
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            # Luminous vertical divider beam
            draw.line((sx, 0, sx, rh), fill=(40, 236, 255, 225), width=6)
            draw.line((sx, 0, sx, rh), fill=(255, 255, 255, 255), width=2)

            # Circular slider handle with left/right precision chevron arrows
            hr = 32
            draw.ellipse((sx - hr, cy - hr, sx + hr, cy + hr), fill=(12, 24, 38, 235), outline=(255, 255, 255, 255), width=3)
            draw.ellipse((sx - hr - 8, cy - hr - 8, sx + hr + 8, cy + hr + 8), outline=(40, 236, 255, 165), width=2)
            # Left chevron `<` & Right chevron `>`
            draw.line((sx - 8, cy - 11, sx - 19, cy, sx - 8, cy + 11), fill=(255, 255, 255, 255), width=3)
            draw.line((sx + 8, cy - 11, sx + 19, cy, sx + 8, cy + 11), fill=(255, 255, 255, 255), width=3)
            enc.write_rgba_pil(bloom_rgba(img, radius=12.0, intensity=0.88))
    finally:
        enc.close()
    return out_path


def build_mg_35_minimal_geo_outro_16x9() -> Path:
    """16x9 Minimalist Platinum-Gold Geometric Outro Stinger (3.5s 60fps on pure black)."""
    w, h, rw, rh, dur = 1920, 1080, 960, 540, 3.5
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_35_极简几何鎏金片尾收束_MinimalGeoOutro_16x9_3.5s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=False)
    cx, cy = rw // 2, rh // 2
    try:
        for i in range(n_frames):
            t = i / MG_FPS
            # Open & frame closing logo/card (0..2.5s), then gracefully converge to radiant star point (2.5..3.5s)
            if t < 0.65:
                u = ease_out_cubic(t / 0.65)
                scale = 1.18 - 0.18 * u
                alpha = u
            elif t <= 2.45:
                scale = 1.0
                alpha = 1.0
            else:
                out_u = ease_in_cubic((t - 2.45) / 1.05)
                scale = max(0.02, 1.0 - out_u * 0.98)
                alpha = 1.0 - out_u ** 1.4

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            if alpha > 0.01:
                r1 = 175 * scale
                r2 = 142 * scale
                gold = (248, 206, 102, int(250 * alpha))
                plat = (240, 246, 255, int(220 * alpha))
                draw.ellipse((cx - r1, cy - r1, cx + r1, cy + r1), outline=gold, width=3)
                draw.arc((cx - r2, cy - r2, cx + r2, cy + r2), start=t * 45, end=t * 45 + 240, fill=plat, width=2)
                draw.polygon(regular_polygon(cx, cy, r1 * 0.92, 4, 45 - t * 14.0), outline=(235, 185, 82, int(195 * alpha)), width=2)
                # Contracting star flash at final convergence
                if t > 2.8:
                    fl = math.sin(clamp01((t - 2.8) / 0.65) * math.pi)
                    draw.polygon([(cx - 110 * fl, cy), (cx, cy - 6 * fl), (cx + 110 * fl, cy), (cx, cy + 6 * fl)], fill=(255, 245, 205, int(245 * fl)))
                    draw.polygon([(cx, cy - 65 * fl), (cx + 5 * fl, cy), (cx, cy + 65 * fl), (cx - 5 * fl, cy)], fill=(255, 245, 205, int(245 * fl)))
            enc.write_rgba_pil(bloom_rgba(img, radius=13.0, intensity=0.90))
    finally:
        enc.close()
    return out_path


def build_mg_36_minimal_geo_outro_9x16() -> Path:
    """9x16 Minimalist Cyan-Violet Geometric Outro Stinger (3.5s 60fps on pure black)."""
    w, h, rw, rh, dur = 1080, 1920, 540, 960, 3.5
    n_frames = int(MG_FPS * dur)
    out_path = MG_DIR / "mg_36_极简几何流光片尾收束_MinimalGeoOutro_9x16_3.5s.mp4"
    enc = DualEncoder(out_path, w, h, MG_FPS, with_webm=False)
    cx, cy = rw // 2, rh // 2
    try:
        for i in range(n_frames):
            t = i / MG_FPS
            if t < 0.65:
                u = ease_out_cubic(t / 0.65)
                scale, alpha = 1.20 - 0.20 * u, u
            elif t <= 2.45:
                scale, alpha = 1.0, 1.0
            else:
                out_u = ease_in_cubic((t - 2.45) / 1.05)
                scale = max(0.02, 1.0 - out_u * 0.98)
                alpha = 1.0 - out_u ** 1.4

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            if alpha > 0.01:
                r_hex = 172 * scale
                r_in = 136 * scale
                draw.polygon(regular_polygon(cx, cy, r_hex, 6, 30 + t * 18.0), outline=(45, 238, 255, int(245 * alpha)), width=3)
                draw.polygon(regular_polygon(cx, cy, r_in, 6, -t * 22.0), outline=(210, 105, 255, int(225 * alpha)), width=2)
                draw.ellipse((cx - r_in * 0.85, cy - r_in * 0.85, cx + r_in * 0.85, cy + r_in * 0.85), outline=(245, 252, 255, int(190 * alpha)), width=2)
                if t > 2.8:
                    fl = math.sin(clamp01((t - 2.8) / 0.65) * math.pi)
                    draw.polygon([(cx - 85 * fl, cy), (cx, cy - 6 * fl), (cx + 85 * fl, cy), (cx, cy + 6 * fl)], fill=(230, 252, 255, int(245 * fl)))
                    draw.polygon([(cx, cy - 110 * fl), (cx + 6 * fl, cy), (cx, cy + 110 * fl), (cx - 6 * fl, cy)], fill=(230, 252, 255, int(245 * fl)))
            enc.write_rgba_pil(bloom_rgba(img, radius=13.0, intensity=0.92))
    finally:
        enc.close()
    return out_path


# ==================== REGISTRY & VERIFICATION ====================


MBG_BUILDERS: list[tuple[str, Callable[[], Path], tuple[int, int]]] = [
    ("mbg_25", build_mbg_25_blue_green_mountain_mist, (1920, 1080)),
    ("mbg_26", build_mbg_26_lava_black_gold_pulse, (1080, 1920)),
    ("mbg_27", build_mbg_27_holo_glass_refract_grid, (1920, 1080)),
    ("mbg_28", build_mbg_28_sakura_pink_bokeh, (1080, 1920)),
    ("mbg_29", build_mbg_29_night_emerald_aurora, (1080, 1920)),
    ("mbg_30", build_mbg_30_vintage_orange_bokeh, (1920, 1080)),
    ("mbg_31", build_mbg_31_deep_space_ring_warp, (1920, 1080)),
    ("mbg_32", build_mbg_32_minimal_white_satin, (1080, 1920)),
    ("mbg_33", build_mbg_33_cyber_scanline_matrix, (1920, 1080)),
    ("mbg_34", build_mbg_34_dunhuang_ochre_gold_sand, (1080, 1920)),
    ("mbg_35", build_mbg_35_glacier_blue_facets, (1920, 1080)),
    ("mbg_36", build_mbg_36_champagne_spiral_dust, (1080, 1920)),
]

MG_BUILDERS: list[tuple[str, Callable[[], Path], tuple[int, int], float, bool]] = [
    ("mg_21", build_mg_21_chapter_wipe_16x9, (1920, 1080), 3.5, True),
    ("mg_22", build_mg_22_chapter_wipe_9x16, (1080, 1920), 3.5, True),
    ("mg_23", build_mg_23_neon_quote_9x16, (1080, 1920), 4.0, False),
    ("mg_24", build_mg_24_neon_quote_16x9, (1920, 1080), 4.0, False),
    ("mg_25", build_mg_25_corner_badge_pulse, (1080, 1920), 4.0, True),
    ("mg_26", build_mg_26_speed_ramp_brackets, (1920, 1080), 3.0, False),
    ("mg_27", build_mg_27_vertical_stepper, (1080, 1920), 4.5, True),
    ("mg_28", build_mg_28_horizontal_stepper, (1920, 1080), 4.5, False),
    ("mg_29", build_mg_29_circular_audio_spectrum, (1080, 1920), 5.0, False),
    ("mg_30", build_mg_30_brush_lower_third, (1920, 1080), 4.0, True),
    ("mg_31", build_mg_31_cyber_hud_telemetry, (1920, 1080), 5.0, True),
    ("mg_32", build_mg_32_film_sprocket_scroll, (1080, 1920), 5.0, False),
    ("mg_33", build_mg_33_luxury_gold_flourish_frame, (1080, 1920), 4.0, False),
    ("mg_34", build_mg_34_split_compare_slider, (1920, 1080), 4.0, False),
    ("mg_35", build_mg_35_minimal_geo_outro_16x9, (1920, 1080), 3.5, False),
    ("mg_36", build_mg_36_minimal_geo_outro_9x16, (1080, 1920), 3.5, False),
]

ALL_TASKS: list[tuple[str, Callable[[], Path]]] = [(c, fn) for c, fn, _ in MBG_BUILDERS] + [(c, fn) for c, fn, *_ in MG_BUILDERS]


def _run_task(idx: int) -> tuple[str, str, float]:
    code, fn = ALL_TASKS[idx]
    t0 = time.time()
    p = fn()
    return code, str(p), time.time() - t0


def verify_all() -> None:
    print("\n--- Verifying mbg_25..36 (12 loops) via ffprobe, null decode & seamless loop check ---")
    for code, _, (exp_w, exp_h) in MBG_BUILDERS:
        matches = sorted(MBG_DIR.glob(f"{code}_*.mp4"))
        assert len(matches) == 1, f"{code}: expected 1 mp4, found {matches}"
        mp4 = matches[0]
        probe = json.loads(subprocess.check_output([FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)], text=True))
        vs = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
        assert vs["codec_name"] == "h264" and vs["pix_fmt"] == "yuv420p"
        assert (int(vs["width"]), int(vs["height"])) == (exp_w, exp_h)
        dur = float(probe["format"]["duration"])
        assert 5.95 <= dur <= 6.05 and int(vs["nb_frames"]) == MBG_FRAMES
        subprocess.check_call([FFMPEG, "-v", "error", "-i", str(mp4), "-f", "null", "-"], stdout=subprocess.DEVNULL)
        raw = subprocess.check_output([
            FFMPEG, "-v", "error", "-i", str(mp4),
            "-vf", f"select='eq(n,0)+eq(n,1)+eq(n,47)+eq(n,{MBG_FRAMES // 2})+eq(n,{MBG_FRAMES - 1})',scale=160:90",
            "-fps_mode", "vfr", "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ])
        arr = np.frombuffer(raw, dtype=np.uint8).reshape(5, 90, 160, 3).astype(np.float32)
        step_mae = float(np.mean(np.abs(arr[0] - arr[1])))
        loop_mae = float(np.mean(np.abs(arr[0] - arr[4])))
        motion_mae = max(float(np.mean(np.abs(arr[0] - arr[2]))), float(np.mean(np.abs(arr[0] - arr[3]))))
        assert loop_mae <= max(4.5, step_mae * 1.55), f"{mp4.name}: seam jump (loop={loop_mae:.2f} vs step={step_mae:.2f})"
        assert motion_mae > 1.8, f"{mp4.name}: static ({motion_mae:.2f})"
        print(f"[OK] {mp4.name}: {exp_w}x{exp_h} yuv420p 30fps {dur:.2f}s ({mp4.stat().st_size//1024} KB, step={step_mae:.2f}, loop={loop_mae:.2f}, motion={motion_mae:.2f})")

    print("\n--- Verifying mg_21..36 (16 MP4s + 6 VP9 Alpha WebMs) via ffprobe & null decode ---")
    webm_ok = 0
    for code, _, (exp_w, exp_h), exp_dur, has_webm in MG_BUILDERS:
        matches = sorted(MG_DIR.glob(f"{code}_*.mp4"))
        assert len(matches) == 1, f"{code}: expected 1 mp4, found {matches}"
        mp4 = matches[0]
        probe = json.loads(subprocess.check_output([FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)], text=True))
        vs = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
        assert vs["codec_name"] == "h264" and vs["pix_fmt"] == "yuv420p"
        assert (int(vs["width"]), int(vs["height"])) == (exp_w, exp_h)
        dur = float(probe["format"]["duration"])
        assert abs(dur - exp_dur) < 0.08
        subprocess.check_call([FFMPEG, "-v", "error", "-i", str(mp4), "-f", "null", "-"], stdout=subprocess.DEVNULL)
        info = f"[OK] {mp4.name}: {exp_w}x{exp_h} yuv420p 60fps {dur:.2f}s ({mp4.stat().st_size//1024} KB)"
        if has_webm:
            webm = mp4.with_suffix(".webm")
            assert webm.exists(), f"Missing WebM: {webm}"
            wp = json.loads(subprocess.check_output([FFPROBE, "-v", "error", "-c:v", "libvpx-vp9", "-show_streams", "-of", "json", str(webm)], text=True))
            wvs = [s for s in wp["streams"] if s["codec_type"] == "video"][0]
            assert wvs["codec_name"] == "vp9" and wvs["pix_fmt"] == "yuva420p"
            assert (int(wvs["width"]), int(wvs["height"])) == (exp_w, exp_h)
            subprocess.check_call([FFMPEG, "-v", "error", "-c:v", "libvpx-vp9", "-i", str(webm), "-f", "null", "-"], stdout=subprocess.DEVNULL)
            webm_ok += 1
            info += f" + WebM yuva420p ({webm.stat().st_size//1024} KB)"
        print(info)

    assert webm_ok == 6, f"Expected 6 new WebMs, verified {webm_ok}"
    print(f"\n[ALL DONE] Verified 12 new mbg MP4s + 16 new mg MP4s + {webm_ok} new alpha WebMs (34 files total).")


def main() -> None:
    MBG_DIR.mkdir(parents=True, exist_ok=True)
    MG_DIR.mkdir(parents=True, exist_ok=True)
    t_start = time.time()
    wanted = set(sys.argv[1:]) if len(sys.argv) > 1 else {c for c, _ in ALL_TASKS}
    indices = [idx for idx, (c, _) in enumerate(ALL_TASKS) if c in wanted]
    if indices:
        with concurrent.futures.ProcessPoolExecutor(max_workers=min(4, len(indices))) as ex:
            futs = [ex.submit(_run_task, idx) for idx in indices]
            for fut in concurrent.futures.as_completed(futs):
                code, path_str, elapsed = fut.result()
                print(f"[RENDERED] {code} -> {Path(path_str).name} ({elapsed:.1f}s)")
    verify_all()
    print(f"Total elapsed: {time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()
