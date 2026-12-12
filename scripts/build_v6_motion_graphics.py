#!/usr/bin/env python3
"""Render 20 broadcast-grade 60fps animated motion graphics components (mg_01..mg_20)
plus 10 true alpha-channel VP9 (yuva420p) .webm companions into
11_motion_graphics_动态包装与片头组件/.

Strictly ZERO people, ZERO faces, ZERO voices, ZERO placeholder title words.
MP4 encoding: H.264 High Profile, yuv420p, CRF 18, +faststart on pure black (Screen/Add ready).
WebM encoding: VP9 yuva420p true straight alpha channel for drag-and-drop compositing.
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
OUT_DIR = ROOT / "11_motion_graphics_动态包装与片头组件"
FFMPEG = "/opt/homebrew/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"

FONT_DIN = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
FONT_MONO = "/System/Library/Fonts/SFNSMono.ttf"

FPS = 60


# ==================== EASING & COLOR HELPERS ====================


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


def ease_out_expo(t: float) -> float:
    t = clamp01(t)
    return 1.0 if t >= 1.0 else 1.0 - (2.0 ** (-10.0 * t))


def ease_out_back(t: float, s: float = 1.45) -> float:
    t = clamp01(t)
    return 1.0 + (s + 1.0) * ((t - 1.0) ** 3) + s * ((t - 1.0) ** 2)


def envelope_in_hold_out(t: float, t_in: float, t_hold_end: float, t_end: float) -> float:
    if t < t_in:
        return ease_out_cubic(t / max(t_in, 1e-5))
    if t <= t_hold_end:
        return 1.0
    return 1.0 - ease_in_cubic((t - t_hold_end) / max(t_end - t_hold_end, 1e-5))


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


# ==================== DUAL MP4 + ALPHA WEBM ENCODER ====================


class DualEncoder:
    """Pipes RGBA PIL/numpy frames to H.264 yuv420p MP4 (on pure black) and optional VP9 yuva420p WebM."""

    def __init__(self, mp4_path: Path, w: int, h: int, fps: int = FPS, with_webm: bool = False):
        self.mp4_path = mp4_path
        self.webm_path = mp4_path.with_suffix(".webm") if with_webm else None
        self.w = w
        self.h = h

        mp4_cmd = [
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high",
            "-crf", "18", "-preset", "medium", "-threads", "2", "-movflags", "+faststart",
            str(mp4_path),
        ]
        self.p_mp4 = subprocess.Popen(mp4_cmd, stdin=subprocess.PIPE)
        self.p_webm = None
        if self.webm_path is not None:
            webm_cmd = [
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0",
                "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "26",
                "-auto-alt-ref", "0", "-deadline", "realtime", "-cpu-used", "5", "-threads", "2",
                str(self.webm_path),
            ]
            self.p_webm = subprocess.Popen(webm_cmd, stdin=subprocess.PIPE)

    def write_rgba_pil(self, img: Image.Image) -> None:
        if img.size != (self.w, self.h):
            img = img.resize((self.w, self.h), Image.Resampling.BILINEAR)
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        # Straight RGBA for VP9 alpha WebM
        if self.p_webm is not None and self.p_webm.stdin is not None:
            self.p_webm.stdin.write(img.tobytes())
        # Premultiplied onto pure black RGB24 for MP4
        black = Image.new("RGB", (self.w, self.h), (0, 0, 0))
        black.paste(img, (0, 0), img)
        assert self.p_mp4.stdin is not None
        self.p_mp4.stdin.write(black.tobytes())

    def write_rgba_array(self, rgba_u8: np.ndarray) -> None:
        if rgba_u8.shape[1] != self.w or rgba_u8.shape[0] != self.h:
            img = Image.fromarray(rgba_u8, mode="RGBA").resize((self.w, self.h), Image.Resampling.BILINEAR)
            self.write_rgba_pil(img)
            return
        if self.p_webm is not None and self.p_webm.stdin is not None:
            self.p_webm.stdin.write(rgba_u8.tobytes())
        a = rgba_u8[:, :, 3:4].astype(np.float32) / 255.0
        rgb = np.clip(rgba_u8[:, :, :3].astype(np.float32) * a + 0.5, 0, 255).astype(np.uint8)
        assert self.p_mp4.stdin is not None
        self.p_mp4.stdin.write(rgb.tobytes())

    def write_rgb_array(self, rgb_u8: np.ndarray) -> None:
        assert self.p_webm is None, "write_rgb_array cannot be used with WebM alpha"
        if rgb_u8.shape[1] != self.w or rgb_u8.shape[0] != self.h:
            img = Image.fromarray(rgb_u8, mode="RGB").resize((self.w, self.h), Image.Resampling.BILINEAR)
            rgb_bytes = img.tobytes()
        else:
            rgb_bytes = rgb_u8.tobytes()
        assert self.p_mp4.stdin is not None
        self.p_mp4.stdin.write(rgb_bytes)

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
            raise RuntimeError(f"MP4 ffmpeg failed ({r1}) for {self.mp4_path.name}")
        if r2 != 0:
            raise RuntimeError(f"WebM ffmpeg failed ({r2}) for {self.webm_path}")


def bloom_rgba(img: Image.Image, radius: float = 10.0, intensity: float = 0.85) -> Image.Image:
    """Fast downsampled luminous glow bloom preserving clean alpha."""
    w, h = img.size
    small = img.resize((max(1, w // 2), max(1, h // 2)), Image.Resampling.BILINEAR)
    blurred = small.filter(ImageFilter.GaussianBlur(radius=radius * 0.5)).resize((w, h), Image.Resampling.BILINEAR)
    a_base = np.asarray(img, dtype=np.float32)
    a_glow = np.asarray(blurred, dtype=np.float32)
    out = np.empty_like(a_base)
    # Additive luminous color + screen alpha
    out[:, :, :3] = np.clip(a_base[:, :, :3] + a_glow[:, :, :3] * intensity, 0, 255)
    ab = a_base[:, :, 3] / 255.0
    ag = np.clip((a_glow[:, :, 3] / 255.0) * intensity, 0.0, 1.0)
    out[:, :, 3] = np.clip((1.0 - (1.0 - ab) * (1.0 - ag)) * 255.0, 0, 255)
    return Image.fromarray(out.astype(np.uint8), mode="RGBA")


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((cx - tw / 2.0 - bbox[0], cy - th / 2.0 - bbox[1]), text, font=font, fill=fill)


# ==================== 20 BROADCAST MOTION GRAPHICS ====================


def build_mg_01_neon_countdown() -> Path:
    """9x16 Neon Cyan Ring 3-2-1 Countdown Bumper (+ true alpha WebM)."""
    w, h, dur = 1080, 1920, 3.0
    rw, rh = 540, 960
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_01_霓虹青环321倒计时片头_NeonCountdown_9x16_3s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=True)

    cx, cy = rw // 2, rh // 2
    r_main = 165
    r_outer = 205
    try:
        for i in range(n_frames):
            t = i / FPS
            sec_idx = min(2, int(t))
            digit = str(3 - sec_idx)
            local = t - sec_idx  # 0..1 per second

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            # Expanding shockwave pulse at start of each second
            p_wave = ease_out_expo(local / 0.55)
            wave_r = r_main + p_wave * 115
            wave_a = int(210 * (1.0 - clamp01(local / 0.55)) ** 1.5)
            if wave_a > 2:
                draw.ellipse(
                    (cx - wave_r, cy - wave_r, cx + wave_r, cy + wave_r),
                    outline=(40, 235, 255, wave_a),
                    width=4,
                )

            # Rotating outer precision tech tick dial (36 ticks)
            rot_deg = t * 42.0
            for k in range(36):
                ang = math.radians(k * 10.0 + rot_deg)
                r0 = r_outer - (10 if k % 3 == 0 else 5)
                r1 = r_outer + (6 if k % 3 == 0 else 2)
                c = (130, 195, 255, 190) if k % 3 == 0 else (70, 160, 235, 110)
                draw.line(
                    (cx + r0 * math.cos(ang), cy + r0 * math.sin(ang),
                     cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)),
                    fill=c,
                    width=2,
                )

            # Background track ring
            draw.ellipse(
                (cx - r_main, cy - r_main, cx + r_main, cy + r_main),
                outline=(35, 95, 130, 110),
                width=12,
            )

            # Sweeping neon cyan countdown progress arc (depletes 360 -> 0 each second)
            rem_deg = 360.0 * (1.0 - ease_in_out_cubic(local))
            if rem_deg > 1.5:
                draw.arc(
                    (cx - r_main, cy - r_main, cx + r_main, cy + r_main),
                    start=-90,
                    end=-90 + rem_deg,
                    fill=(30, 240, 255, 255),
                    width=13,
                )
                # Glowing orb at arc leading tip
                tip_ang = math.radians(-90 + rem_deg)
                tx = cx + r_main * math.cos(tip_ang)
                ty = cy + r_main * math.sin(tip_ang)
                draw.ellipse((tx - 10, ty - 10, tx + 10, ty + 10), fill=(220, 255, 255, 255))

            # Secondary inner magenta counter-arc
            inner_r = r_main - 26
            draw.arc(
                (cx - inner_r, cy - inner_r, cx + inner_r, cy + inner_r),
                start=90 - t * 140,
                end=230 - t * 140,
                fill=(185, 80, 255, 185),
                width=4,
            )

            # Bold animated digit with elastic scale-in & clean fade-out
            if local < 0.22:
                sc = 0.55 + 0.45 * ease_out_back(local / 0.22, 1.3)
                alpha_d = int(255 * clamp01(local / 0.10))
            elif local > 0.85:
                sc = 1.0 + 0.14 * ease_in_cubic((local - 0.85) / 0.15)
                alpha_d = int(255 * (1.0 - (local - 0.85) / 0.15))
            else:
                sc = 1.0
                alpha_d = 255

            font_sz = max(24, int(195 * sc))
            font_d = load_font(FONT_DIN, font_sz)
            draw_centered_text(draw, cx, cy - 4, digit, font_d, (240, 252, 255, alpha_d))

            out_img = bloom_rgba(img, radius=14.0, intensity=0.85)
            enc.write_rgba_pil(out_img)
    finally:
        enc.close()
    return out_path


def build_mg_02_retro_film_countdown() -> Path:
    """16x9 Retro Cinema Film Leader Countdown 3-2-1 (+ true alpha WebM)."""
    w, h, dur = 1920, 1080, 4.0
    rw, rh = 960, 540
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_02_复古胶片电影倒计时片头_RetroFilmCountdown_16x9_4s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=True)

    cx, cy = rw // 2, rh // 2
    r_big = 215
    r_mid = 165
    font_big = load_font(FONT_DIN, 220)
    rng = np.random.default_rng(202)
    try:
        for i in range(n_frames):
            t = i / FPS
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            # Final second 3.0..4.0 is clean flash out
            if t >= 3.0:
                fade = 1.0 - ease_out_cubic((t - 3.0) / 0.55)
                if fade > 0.01:
                    a_fl = int(230 * fade)
                    draw.ellipse((cx - r_big, cy - r_big, cx + r_big, cy + r_big), outline=(245, 224, 180, a_fl), width=5)
                    draw.line((0, cy, rw, cy), fill=(245, 224, 180, a_fl // 2), width=2)
                    draw.line((cx, 0, cx, rh), fill=(245, 224, 180, a_fl // 2), width=2)
                enc.write_rgba_pil(bloom_rgba(img, radius=8.0, intensity=0.5))
                continue

            sec_idx = int(t)
            digit = str(3 - sec_idx)
            local = t - sec_idx
            flicker = 0.88 + 0.12 * math.sin(i * 1.9)

            cream = (244, 226, 188, int(235 * flicker))
            amber = (232, 184, 110, int(190 * flicker))

            # Sweeping retro radar clock wedge
            sweep_deg = local * 360.0
            draw.pieslice(
                (cx - r_big, cy - r_big, cx + r_big, cy + r_big),
                start=-90,
                end=-90 + sweep_deg,
                fill=(210, 175, 115, int(68 * flicker)),
            )
            # Sweeping clock hand
            ang = math.radians(-90 + sweep_deg)
            draw.line((cx, cy, cx + r_big * math.cos(ang), cy + r_big * math.sin(ang)), fill=cream, width=4)

            # Target concentric circles & full-frame crosshairs
            draw.ellipse((cx - r_big, cy - r_big, cx + r_big, cy + r_big), outline=cream, width=5)
            draw.ellipse((cx - r_mid, cy - r_mid, cx + r_mid, cy + r_mid), outline=amber, width=3)
            draw.line((60, cy, rw - 60, cy), fill=amber, width=2)
            draw.line((cx, 35, cx, rh - 35), fill=amber, width=2)

            # Film sprocket marks on left & right margins
            for sy in range(30, rh - 20, 68):
                draw.rounded_rectangle((18, sy, 44, sy + 36), radius=5, outline=(225, 195, 145, 145), width=2)
                draw.rounded_rectangle((rw - 44, sy, rw - 18, sy + 36), radius=5, outline=(225, 195, 145, 145), width=2)

            # Occasional retro film scratch vertical jitter
            if rng.random() < 0.25:
                sx = int(rng.integers(120, rw - 120))
                draw.line((sx, 0, sx, rh), fill=(255, 240, 200, 65), width=1)

            # Vintage film registration corner ticks
            for x0, y0, dx, dy in ((75, 45, 28, 28), (rw - 75, 45, -28, 28), (75, rh - 45, 28, -28), (rw - 75, rh - 45, -28, -28)):
                draw.line((x0, y0, x0 + dx, y0), fill=cream, width=3)
                draw.line((x0, y0, x0, y0 + dy), fill=cream, width=3)

            # Classic centered bold countdown digit
            draw_centered_text(draw, cx, cy - 6, digit, font_big, (255, 244, 215, int(250 * flicker)))

            enc.write_rgba_pil(bloom_rgba(img, radius=7.0, intensity=0.45))
    finally:
        enc.close()
    return out_path


def build_mg_03_cyber_spectrum() -> Path:
    """9x16 Cyber Cyan Audio Spectrum Visualizer (5s seamless 60fps loop on pure black)."""
    w, h, dur = 1080, 1920, 5.0
    rw, rh = 540, 960
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_03_赛博青蓝频谱音频律动条_CyberSpectrum_9x16_5s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=False)

    n_bars = 44
    margin_x = 34
    span_w = rw - 2 * margin_x
    bar_step = span_w / n_bars
    bar_w = max(4, int(bar_step * 0.64))
    base_y = int(rh * 0.62)

    # Precompute smooth periodic multi-frequency musical energy per bar
    rng = np.random.default_rng(303)
    f1 = rng.integers(2, 6, size=n_bars)
    f2 = rng.integers(5, 11, size=n_bars)
    p1 = rng.uniform(0, 2 * math.pi, size=n_bars)
    p2 = rng.uniform(0, 2 * math.pi, size=n_bars)
    idx_norm = np.linspace(-1.0, 1.0, n_bars)
    env_center = 0.45 + 0.55 * np.exp(-((idx_norm / 0.68) ** 2))

    # Precompute heights across loop to calculate smooth peak-hold caps seamlessly
    heights = np.zeros((n_frames, n_bars), dtype=np.float32)
    for i in range(n_frames):
        ph = 2.0 * math.pi * (i / n_frames)
        beat = 0.68 + 0.32 * max(0.0, math.sin(4.0 * ph)) ** 2
        val = (
            0.46 * (0.5 + 0.5 * np.sin(f1 * ph + p1))
            + 0.34 * (0.5 + 0.5 * np.cos(f2 * ph + p2))
            + 0.20 * (0.5 + 0.5 * np.sin(3.0 * ph - np.abs(idx_norm) * 5.0))
        )
        heights[i] = np.clip(val * env_center * beat, 0.06, 1.0) * 290.0

    # Periodic smoothed peak-hold envelope (maximum over trailing 14 frames with gentle decay)
    peaks = np.zeros_like(heights)
    for i in range(n_frames):
        p_val = heights[i].copy()
        for lag in range(1, 16):
            decayed = heights[(i - lag) % n_frames] - lag * 4.2
            p_val = np.maximum(p_val, decayed)
        peaks[i] = p_val

    try:
        for i in range(n_frames):
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            # Glowing horizon baseline
            draw.line((margin_x - 10, base_y, rw - margin_x + 10, base_y), fill=(40, 220, 255, 220), width=3)

            for k in range(n_bars):
                x0 = int(margin_x + k * bar_step + (bar_step - bar_w) * 0.5)
                x1 = x0 + bar_w
                bh = float(heights[i, k])
                pk = float(peaks[i, k])
                t_c = k / max(n_bars - 1, 1)
                # Gradient from electric cyan -> neon azure -> royal violet
                r_c = int(15 + 175 * (t_c ** 1.4))
                g_c = int(242 - 145 * (t_c ** 1.1))
                b_c = 255

                # Main upward segmented spectrum bar
                draw.rounded_rectangle((x0, base_y - bh, x1, base_y - 3), radius=3, fill=(r_c, g_c, b_c, 245))
                # Floating peak-hold cap
                draw.rectangle((x0, base_y - pk - 5, x1, base_y - pk - 1), fill=(225, 252, 255, 255))
                # Soft mirrored reflection below baseline
                ref_h = bh * 0.36
                draw.rounded_rectangle((x0, base_y + 4, x1, base_y + 4 + ref_h), radius=2, fill=(r_c, g_c, b_c, 95))

            enc.write_rgba_pil(bloom_rgba(img, radius=12.0, intensity=0.9))
    finally:
        enc.close()
    return out_path


def build_mg_04_gold_audio_wave() -> Path:
    """16x9 Champagne Gold Symmetric Audio Wave Visualizer (5s seamless 60fps loop on pure black)."""
    w, h, dur = 1920, 1080, 5.0
    rw, rh = 960, 540
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_04_香槟鎏金对称声波律动_GoldAudioWave_16x9_5s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=False)

    cy = rh // 2

    n_bars = 72
    bx_pos = np.linspace(70, rw - 70, n_bars)
    bx_norm = np.linspace(-1.0, 1.0, n_bars)
    b_env = np.exp(-((bx_norm / 0.65) ** 2))
    rng = np.random.default_rng(404)
    bf = rng.integers(3, 9, size=n_bars)
    bp = rng.uniform(0, 2 * math.pi, size=n_bars)

    try:
        for i in range(n_frames):
            ph = 2.0 * math.pi * (i / n_frames)
            beat = 0.72 + 0.28 * (0.5 + 0.5 * math.sin(4.0 * ph))

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            # Fine symmetric champagne-gold equalizer micro-bars
            for k in range(n_bars):
                amp = (
                    0.50 * (0.5 + 0.5 * math.sin(bf[k] * ph + bp[k]))
                    + 0.50 * (0.5 + 0.5 * math.cos(3.0 * ph - abs(bx_norm[k]) * 7.0))
                )
                bh = 12.0 + 110.0 * amp * b_env[k] * beat
                xk = int(bx_pos[k])
                draw.rounded_rectangle((xk - 3, cy - bh, xk + 3, cy + bh), radius=3, fill=(215, 162, 62, 130))

            # 3 layered smooth silk champagne-gold sine harmonic ribbons (symmetric top & bottom)
            ribbon_specs = [
                (1.0, 88.0, 5.5, 2.0, 0.0, (255, 218, 128, 250), 4),
                (0.75, 62.0, 8.5, -3.0, 1.2, (245, 180, 68, 210), 3),
                (0.55, 44.0, 12.0, 4.0, 2.5, (255, 242, 195, 220), 2),
            ]
            xs = np.arange(0, rw, 4)
            for scale, max_a, kx, kt, p0, col, width in ribbon_specs:
                xf = xs / float(rw)
                ex = np.sin(xf * math.pi) ** 1.5
                wave = (
                    np.sin(xf * kx * math.pi + kt * ph + p0) * 0.65
                    + np.cos(xf * (kx * 1.6) * math.pi - 2.0 * ph) * 0.35
                )
                dy = wave * max_a * ex * beat
                pts_top = [(int(xs[m]), float(cy - dy[m])) for m in range(len(xs))]
                pts_bot = [(int(xs[m]), float(cy + dy[m])) for m in range(len(xs))]
                draw.line(pts_top, fill=col, width=width)
                draw.line(pts_bot, fill=(col[0], col[1], col[2], int(col[3] * 0.72)), width=max(1, width - 1))

            # Horizontal subtle golden axis glow
            draw.line((45, cy, rw - 45, cy), fill=(255, 232, 165, 180), width=2)

            enc.write_rgba_pil(bloom_rgba(img, radius=13.0, intensity=0.92))
    finally:
        enc.close()
    return out_path


def _render_glass_lower_third(out_path: Path, w: int, h: int, vertical: bool) -> Path:
    """Shared high-craft frosted glassmorphic empty lower-third slide-in/out (+ true alpha WebM)."""
    rw, rh = w // 2, h // 2
    dur = 4.0
    n_frames = int(FPS * dur)
    enc = DualEncoder(out_path, w, h, FPS, with_webm=True)

    # Safe lower-third geometry (completely empty reusable card!)
    if vertical:
        card_w, card_h = 440, 136
        x_target, y_target = (rw - card_w) // 2, int(rh * 0.70)
        accent_col = (45, 230, 255)
        sub_h = 40
    else:
        card_w, card_h = 460, 124
        x_target, y_target = 64, rh - 178
        accent_col = (245, 200, 98)
        sub_h = 36

    try:
        for i in range(n_frames):
            t = i / FPS
            # Slide-in 0..0.65s, hold 0.65..3.35s, slide-out 3.35..4.0s
            if t < 0.65:
                p = ease_out_cubic(t / 0.65)
                bar_p = ease_out_cubic(clamp01(t / 0.28))
                slide_p = ease_out_cubic(clamp01((t - 0.14) / 0.51))
            elif t <= 3.35:
                p = 1.0
                bar_p = 1.0
                slide_p = 1.0
            else:
                out_t = (t - 3.35) / 0.65
                p = 1.0 - ease_in_cubic(out_t)
                slide_p = 1.0 - ease_in_cubic(clamp01(out_t / 0.72))
                bar_p = 1.0 - ease_in_cubic(clamp01((out_t - 0.35) / 0.65))

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            # Main glass body reveals smoothly from left edge behind accent bar
            cur_w = int(card_w * slide_p)
            if cur_w > 12:
                x0, y0 = x_target + 14, y_target
                x1, y1 = x0 + cur_w, y0 + card_h - sub_h - 6
                # Translucent dark obsidian-glass fill with crisp bright specular rim
                glass_a = int(178 * p)
                draw.rounded_rectangle(
                    (x0, y0, x1, y1),
                    radius=14,
                    fill=(18, 28, 44, glass_a),
                    outline=(220, 240, 255, int(195 * p)),
                    width=2,
                )
                # Inner top bevel highlight
                draw.line((x0 + 14, y0 + 2, x1 - 14, y0 + 2), fill=(255, 255, 255, int(135 * p)), width=2)

                # Secondary slim subtitle glass pill underneath
                sub_w = int(card_w * 0.68 * slide_p)
                if sub_w > 14:
                    sy0, sy1 = y1 + 8, y0 + card_h
                    draw.rounded_rectangle(
                        (x0, sy0, x0 + sub_w, sy1),
                        radius=10,
                        fill=(26, 38, 56, int(160 * p)),
                        outline=(accent_col[0], accent_col[1], accent_col[2], int(165 * p)),
                        width=2,
                    )

                # Specular diagonal light sheen sweeping smoothly across glass panel during hold
                if 0.65 <= t <= 3.15:
                    sheen_u = ((t - 0.65) / 1.25) % 1.0
                    sx = x0 - 40 + sheen_u * (card_w + 120)
                    poly = [(sx, y0), (sx + 48, y0), (sx + 16, y1), (sx - 32, y1)]
                    # Clip sheen to card x-bounds cleanly via temp layer
                    sheen_layer = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
                    sdraw = ImageDraw.Draw(sheen_layer)
                    sdraw.polygon(poly, fill=(255, 255, 255, 42))
                    mask = Image.new("L", (rw, rh), 0)
                    mdraw = ImageDraw.Draw(mask)
                    mdraw.rounded_rectangle((x0, y0, x1, y1), radius=14, fill=255)
                    empty = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
                    sheen_clipped = Image.composite(sheen_layer, empty, mask)
                    img = Image.alpha_composite(img, sheen_clipped)
                    draw = ImageDraw.Draw(img)

            # Vertical luminous accent pillar on left edge
            bar_h = int(card_h * bar_p)
            if bar_h > 4:
                by0 = y_target + (card_h - bar_h) // 2
                draw.rounded_rectangle(
                    (x_target, by0, x_target + 8, by0 + bar_h),
                    radius=4,
                    fill=(accent_col[0], accent_col[1], accent_col[2], 255),
                )

            enc.write_rgba_pil(bloom_rgba(img, radius=8.0, intensity=0.55))
    finally:
        enc.close()
    return out_path


def build_mg_05_glass_lower_third_9x16() -> Path:
    return _render_glass_lower_third(
        OUT_DIR / "mg_05_玻璃态空白字幕条滑入_GlassLowerThird_9x16_4s.mp4", 1080, 1920, True
    )


def build_mg_06_glass_lower_third_16x9() -> Path:
    return _render_glass_lower_third(
        OUT_DIR / "mg_06_玻璃态空白字幕条滑入_GlassLowerThird_16x9_4s.mp4", 1920, 1080, False
    )


def build_mg_07_ink_scroll_card() -> Path:
    """9x16 Empty Ink-Wash Xuan Scroll Title Backdrop Card (4s 60fps on pure black)."""
    w, h, dur = 1080, 1920, 4.0
    rw, rh = 540, 960
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_07_水墨卷轴空白标题底卡_InkScrollCard_9x16_4s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=False)

    # Pre-generate Xuan paper scroll texture with poetic ink wash corners & gold hairline frame
    card_w, card_h = 440, 560
    yy, xx = np.mgrid[0:card_h, 0:card_w].astype(np.float32)
    xn, yn = xx / card_w, yy / card_h
    rng = np.random.default_rng(707)
    fiber = rng.normal(0.0, 0.022, size=(card_h, card_w)).astype(np.float32)
    # Soft sumi-ink mountain/cloud wash at top-right and bottom-left corners leaving clean blank center
    wash1 = np.exp(-(((xn - 0.85) / 0.42) ** 2 + ((yn - 0.14) / 0.25) ** 2)) * (0.65 + 0.35 * np.sin(xn * 12.0 + yn * 8.0))
    wash2 = np.exp(-(((xn - 0.14) / 0.44) ** 2 + ((yn - 0.88) / 0.24) ** 2)) * (0.65 + 0.35 * np.cos(xn * 10.0 - yn * 9.0))
    ink = np.clip((wash1 + wash2) * 0.62, 0.0, 0.72)

    paper = np.empty((card_h, card_w, 4), dtype=np.uint8)
    pr = np.clip((0.95 + fiber) * (1.0 - ink * 0.75) + 0.11 * ink * 0.75, 0, 1)
    pg = np.clip((0.92 + fiber) * (1.0 - ink * 0.70) + 0.16 * ink * 0.70, 0, 1)
    pb = np.clip((0.85 + fiber) * (1.0 - ink * 0.68) + 0.18 * ink * 0.68, 0, 1)
    paper[:, :, 0] = (pr * 255).astype(np.uint8)
    paper[:, :, 1] = (pg * 255).astype(np.uint8)
    paper[:, :, 2] = (pb * 255).astype(np.uint8)
    paper[:, :, 3] = 255
    scroll_img = Image.fromarray(paper, mode="RGBA")
    sdraw = ImageDraw.Draw(scroll_img)
    # Subtle classical inner gold-bronze double border
    sdraw.rectangle((16, 16, card_w - 16, card_h - 16), outline=(176, 142, 82, 210), width=2)
    sdraw.rectangle((24, 24, card_w - 24, card_h - 24), outline=(145, 118, 72, 135), width=1)

    cx, cy = rw // 2, rh // 2
    try:
        for i in range(n_frames):
            t = i / FPS
            u = envelope_in_hold_out(t, 0.78, 3.22, 4.0)
            cur_h = int(card_h * u)

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            y_top = cy - cur_h // 2
            y_bot = y_top + cur_h
            x_left = cx - card_w // 2

            if cur_h > 4:
                # Crop centered slice from scroll texture as it unrolls vertically
                src_y0 = (card_h - cur_h) // 2
                crop = scroll_img.crop((0, src_y0, card_w, src_y0 + cur_h))
                img.paste(crop, (x_left, y_top), crop)
                draw = ImageDraw.Draw(img)

            # Dark rosewood + gilded end-cap wooden scroll rollers at top & bottom
            alpha_r = int(255 * clamp01(u * 4.0))
            if alpha_r > 2:
                for ry in (y_top, y_bot):
                    # Rosewood cylinder
                    draw.rounded_rectangle(
                        (x_left - 22, ry - 11, x_left + card_w + 22, ry + 11),
                        radius=8,
                        fill=(58, 34, 22, alpha_r),
                        outline=(195, 152, 76, alpha_r),
                        width=2,
                    )
                    # Gilded end-caps
                    draw.rounded_rectangle(
                        (x_left - 32, ry - 13, x_left - 16, ry + 13),
                        radius=4,
                        fill=(218, 174, 84, alpha_r),
                    )
                    draw.rounded_rectangle(
                        (x_left + card_w + 16, ry - 13, x_left + card_w + 32, ry + 13),
                        radius=4,
                        fill=(218, 174, 84, alpha_r),
                    )

            enc.write_rgba_pil(bloom_rgba(img, radius=6.0, intensity=0.32))
    finally:
        enc.close()
    return out_path


def build_mg_08_black_gold_title_card() -> Path:
    """16x9 Black-Gold Luxury Ribbon Empty Title Card (4s 60fps on pure black)."""
    w, h, dur = 1920, 1080, 4.0
    rw, rh = 960, 540
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_08_黑金奢华丝带空白标题底卡_BlackGoldTitleCard_16x9_4s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=False)

    cx, cy = rw // 2, rh // 2
    card_w, card_h = 720, 260
    try:
        for i in range(n_frames):
            t = i / FPS
            u = envelope_in_hold_out(t, 0.72, 3.28, 4.0)
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            half_w = int((card_w // 2) * u)
            half_h = int((card_h // 2) * ease_out_cubic(clamp01(u * 1.45)))

            if half_w > 6 and half_h > 6:
                x0, y0, x1, y1 = cx - half_w, cy - half_h, cx + half_w, cy + half_h
                chamfer = min(22, half_w // 4, half_h // 4)
                poly = [
                    (x0 + chamfer, y0), (x1 - chamfer, y0), (x1, y0 + chamfer),
                    (x1, y1 - chamfer), (x1 - chamfer, y1), (x0 + chamfer, y1),
                    (x0, y1 - chamfer), (x0, y0 + chamfer),
                ]
                # Deep obsidian velvet card interior + rich double gold trim
                draw.polygon(poly, fill=(14, 12, 16, int(235 * u)))
                draw.polygon(poly, outline=(238, 192, 92, int(255 * u)), width=3)

                # Inner hairline frame
                if half_w > 32 and half_h > 24:
                    ix0, iy0, ix1, iy1 = x0 + 12, y0 + 12, x1 - 12, y1 - 12
                    draw.rectangle((ix0, iy0, ix1, iy1), outline=(215, 168, 76, int(165 * u)), width=1)

                # Side luxury ribbon wings extending smoothly
                wing = int(78 * u)
                draw.line((x0 - wing, cy, x0 - 10, cy), fill=(250, 212, 118, int(230 * u)), width=3)
                draw.line((x1 + 10, cy, x1 + wing, cy), fill=(250, 212, 118, int(230 * u)), width=3)
                # Tiny golden diamond ornaments at top/bottom centers
                for dy_d in (y0, y1):
                    d_pts = [(cx, dy_d - 8), (cx + 12, dy_d), (cx, dy_d + 8), (cx - 12, dy_d)]
                    draw.polygon(d_pts, fill=(255, 228, 145, int(255 * u)))

                # Travelling champagne-gold specular glint along top & bottom borders
                if 0.6 <= t <= 3.3:
                    gu = ((t - 0.6) / 1.35) % 1.0
                    gx = x0 + gu * (x1 - x0)
                    draw.ellipse((gx - 28, y0 - 5, gx + 28, y0 + 5), fill=(255, 248, 215, 220))
                    gx2 = x1 - gu * (x1 - x0)
                    draw.ellipse((gx2 - 28, y1 - 5, gx2 + 28, y1 + 5), fill=(255, 248, 215, 220))

            enc.write_rgba_pil(bloom_rgba(img, radius=11.0, intensity=0.82))
    finally:
        enc.close()
    return out_path


def build_mg_09_timeline_progress_bar() -> Path:
    """16x9 Bottom Timeline Loading Progress Bar (+ true alpha WebM)."""
    w, h, dur = 1920, 1080, 5.0
    rw, rh = 960, 540
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_09_底部时间轴加载进度条_TimelineProgressBar_16x9_5s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=True)

    bar_x0, bar_x1 = 68, rw - 68
    bar_y = rh - 46
    bar_h = 12
    bar_w = bar_x1 - bar_x0

    try:
        for i in range(n_frames):
            t = i / FPS
            prog = clamp01(t / (dur - 0.15))

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            # Translucent capsule track
            draw.rounded_rectangle(
                (bar_x0 - 4, bar_y - 4, bar_x1 + 4, bar_y + bar_h + 4),
                radius=10,
                fill=(16, 22, 34, 175),
                outline=(170, 210, 240, 130),
                width=1,
            )

            # Gradient cyan -> azure -> warm champagne gold fill
            fill_w = int(bar_w * prog)
            if fill_w > 4:
                # Draw sleek multi-stop horizontal fill segments
                n_seg = 48
                for s in range(n_seg):
                    sx0 = bar_x0 + int(fill_w * s / n_seg)
                    sx1 = bar_x0 + int(fill_w * (s + 1) / n_seg) + 1
                    if sx1 <= sx0:
                        continue
                    u_col = (sx0 - bar_x0) / max(bar_w, 1)
                    rc = int(20 + 235 * (u_col ** 1.25))
                    gc = int(225 - 20 * u_col)
                    bc = int(255 - 155 * (u_col ** 1.5))
                    draw.rectangle((sx0, bar_y, min(sx1, bar_x0 + fill_w), bar_y + bar_h), fill=(rc, gc, bc, 250))

                # Glowing leading head bead
                hx = bar_x0 + fill_w
                hy = bar_y + bar_h / 2.0
                draw.ellipse((hx - 11, hy - 11, hx + 11, hy + 11), fill=(245, 252, 255, 255))

            # Subtle chapter milestone markers at 25%, 50%, 75%
            for frac in (0.25, 0.50, 0.75):
                mx = bar_x0 + int(bar_w * frac)
                passed = prog >= frac
                col_m = (255, 240, 195, 245) if passed else (160, 190, 215, 140)
                draw.line((mx, bar_y - 8, mx, bar_y + bar_h + 8), fill=col_m, width=2)

            enc.write_rgba_pil(bloom_rgba(img, radius=9.0, intensity=0.72))
    finally:
        enc.close()
    return out_path


def build_mg_10_radial_progress_ring() -> Path:
    """9x16 Circular Radial Ring Progress Meter 0-100% (+ true alpha WebM)."""
    w, h, dur = 1080, 1920, 4.0
    rw, rh = 540, 960
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_10_环形径向能量进度环_RadialProgressRing_9x16_4s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=True)

    cx, cy = rw // 2, rh // 2
    r_main = 152
    r_ticks = 186
    font_pct = load_font(FONT_DIN, 92)
    try:
        for i in range(n_frames):
            t = i / FPS
            prog = ease_in_out_cubic(clamp01(t / 3.45))
            pct = int(round(prog * 100))

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            # Subtle circular frosted center disc
            draw.ellipse((cx - r_main + 18, cy - r_main + 18, cx + r_main - 18, cy + r_main - 18), fill=(12, 20, 34, 145))

            # Track ring
            draw.ellipse((cx - r_main, cy - r_main, cx + r_main, cy + r_main), outline=(42, 72, 108, 120), width=16)

            # Segmented outer precision dial (60 ticks, light up as progress sweeps past!)
            for k in range(60):
                ang = math.radians(-90 + k * 6.0)
                lit = (k / 60.0) <= prog
                c_tick = (65, 242, 255, 240) if lit else (75, 115, 150, 85)
                r0 = r_ticks - (9 if k % 5 == 0 else 4)
                r1 = r_ticks + (5 if k % 5 == 0 else 2)
                draw.line(
                    (cx + r0 * math.cos(ang), cy + r0 * math.sin(ang),
                     cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)),
                    fill=c_tick,
                    width=3 if k % 5 == 0 else 2,
                )

            # Smooth gradient arc drawn in crisp overlapping segments
            sweep = prog * 360.0
            if sweep > 1.0:
                segs = max(1, int(sweep / 4.0))
                for s in range(segs):
                    a0 = -90.0 + sweep * (s / segs)
                    a1 = -90.0 + sweep * ((s + 1) / segs) + 1.0
                    u_c = s / max(segs, 1)
                    rc = int(20 + 230 * (u_c ** 1.4))
                    gc = int(238 - 55 * u_c)
                    bc = int(255 - 115 * (u_c ** 1.6))
                    draw.arc(
                        (cx - r_main, cy - r_main, cx + r_main, cy + r_main),
                        start=a0,
                        end=a1,
                        fill=(rc, gc, bc, 255),
                        width=16,
                    )
                tip_a = math.radians(-90.0 + sweep)
                tx = cx + r_main * math.cos(tip_a)
                ty = cy + r_main * math.sin(tip_a)
                draw.ellipse((tx - 11, ty - 11, tx + 11, ty + 11), fill=(255, 255, 255, 255))

            # Crisp numeric percentage readout
            draw_centered_text(draw, cx, cy - 4, f"{pct}%", font_pct, (242, 250, 255, 250))

            enc.write_rgba_pil(bloom_rgba(img, radius=11.0, intensity=0.78))
    finally:
        enc.close()
    return out_path


def build_mg_11_hud_viewfinder_rec() -> Path:
    """16x9 Broadcast Camera HUD Viewfinder REC Frame (+ true alpha WebM)."""
    w, h, dur = 1920, 1080, 5.0
    rw, rh = 960, 540
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_11_科技取景器录制HUD边框_HUDViewfinderREC_16x9_5s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=True)

    font_rec = load_font(FONT_DIN, 22)
    font_tc = load_font(FONT_MONO, 20)
    font_sm = load_font(FONT_MONO, 14)

    cx, cy = rw // 2, rh // 2
    try:
        for i in range(n_frames):
            t = i / FPS
            sec = int(t)
            frm = i % FPS
            tc_str = f"00:00:{sec:02d}:{frm:02d}"
            blink = (i % 60) < 38

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            white = (242, 248, 255, 228)
            cyan = (65, 228, 255, 210)
            dim = (210, 228, 242, 115)

            # 4 crisp cinema viewfinder L-brackets
            m, L = 34, 46
            for x0, y0, sx, sy in ((m, m, 1, 1), (rw - m, m, -1, 1), (m, rh - m, 1, -1), (rw - m, rh - m, -1, -1)):
                draw.line((x0, y0, x0 + sx * L, y0), fill=white, width=3)
                draw.line((x0, y0, x0, y0 + sy * L), fill=white, width=3)

            # Subtle inner 16:9 safe ticks
            draw.line((cx - 18, cy, cx - 6, cy), fill=cyan, width=2)
            draw.line((cx + 6, cy, cx + 18, cy), fill=cyan, width=2)
            draw.line((cx, cy - 18, cx, cy - 6), fill=cyan, width=2)
            draw.line((cx, cy + 6, cx, cy + 18), fill=cyan, width=2)
            draw.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), outline=(65, 228, 255, 85), width=1)

            # Top-left blinking REC indicator
            if blink:
                draw.ellipse((62, 52, 78, 68), fill=(255, 42, 54, 255))
            else:
                draw.ellipse((62, 52, 78, 68), outline=(255, 65, 72, 160), width=2)
            draw.text((86, 48), "REC", font=font_rec, fill=white)

            # Top-right technical badges & battery icon
            draw.text((rw - 235, 52), "RAW 4K 60P", font=font_sm, fill=cyan)
            bx, by = rw - 102, 52
            draw.rounded_rectangle((bx, by, bx + 40, by + 18), radius=3, outline=white, width=2)
            draw.rectangle((bx + 41, by + 5, bx + 45, by + 13), fill=white)
            draw.rectangle((bx + 4, by + 4, bx + 33, by + 14), fill=(72, 238, 152, 235))

            # Bottom-left live SMPTE timecode
            draw.text((60, rh - 76), tc_str, font=font_tc, fill=white)
            draw.text((60, rh - 52), "ISO 800   F2.8   1/120", font=font_sm, fill=dim)

            # Bottom-center horizon exposure scale ticks
            for k in range(-6, 7):
                tx = cx + k * 20
                th = 10 if k % 3 == 0 else 5
                draw.line((tx, rh - 54 - th, tx, rh - 54), fill=white if k == 0 else dim, width=2)

            # Bottom-right animated stereo audio level meters (L/R)
            for ch_idx in range(2):
                ay = rh - 72 + ch_idx * 14
                lvl = 0.45 + 0.45 * abs(math.sin(t * (5.2 + ch_idx * 1.3) + math.sin(t * 11.0 + ch_idx)))
                for seg in range(14):
                    sx = rw - 210 + seg * 10
                    lit = (seg / 14.0) < lvl
                    if seg < 9:
                        sc = (70, 235, 165, 235 if lit else 45)
                    elif seg < 12:
                        sc = (255, 210, 75, 240 if lit else 45)
                    else:
                        sc = (255, 65, 72, 245 if lit else 45)
                    draw.rectangle((sx, ay, sx + 7, ay + 9), fill=sc)

            enc.write_rgba_pil(bloom_rgba(img, radius=6.0, intensity=0.45))
    finally:
        enc.close()
    return out_path


def build_mg_12_target_callout_bracket() -> Path:
    """9x16 Animated Target Lock Callout Bracket Pointer (+ true alpha WebM)."""
    w, h, dur = 1080, 1920, 4.0
    rw, rh = 540, 960
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_12_目标锁定科技指引标注框_TargetCalloutBracket_9x16_4s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=True)

    # Target anchor at lower-left, callout empty glass box at upper-right
    tx, ty = 158, 560
    ex, ey = 250, 405
    bx0, by0 = 250, 355
    bw, bh = 232, 100

    try:
        for i in range(n_frames):
            t = i / FPS
            # 0..0.35 lock reticle, 0.25..0.65 draw elbow line, 0.55..0.95 expand box, hold..3.25, retract 3.25..4.0
            if t <= 3.25:
                p_ret = ease_out_back(clamp01(t / 0.35), 1.2)
                p_line = ease_out_cubic(clamp01((t - 0.22) / 0.42))
                p_box = ease_out_cubic(clamp01((t - 0.52) / 0.42))
                a_all = 1.0
            else:
                out_u = (t - 3.25) / 0.75
                p_box = 1.0 - ease_in_cubic(clamp01(out_u / 0.50))
                p_line = 1.0 - ease_in_cubic(clamp01((out_u - 0.25) / 0.50))
                p_ret = 1.0 - ease_in_cubic(clamp01((out_u - 0.50) / 0.50))
                a_all = 1.0 - ease_in_cubic(clamp01((out_u - 0.55) / 0.45))

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            cyan = (40, 238, 255, int(250 * a_all))
            white = (240, 252, 255, int(245 * a_all))

            # Animated locking target reticle
            if p_ret > 0.02:
                r_out = int((44 - 14 * clamp01(p_ret)) + 2.5 * math.sin(t * 7.0))
                r_in = max(4, int(11 * clamp01(p_ret)))
                rot = t * 95.0
                draw.ellipse((tx - r_in, ty - r_in, tx + r_in, ty + r_in), fill=cyan)
                for q in range(4):
                    a0 = rot + q * 90 + 12
                    draw.arc((tx - r_out, ty - r_out, tx + r_out, ty + r_out), start=a0, end=a0 + 66, fill=cyan, width=3)
                # Pulsing outer radar ping ring
                ping_u = (t * 1.2) % 1.0
                pr = r_out + ping_u * 34
                pa = int(145 * (1.0 - ping_u) * a_all)
                if pa > 2:
                    draw.ellipse((tx - pr, ty - pr, tx + pr, ty + pr), outline=(40, 238, 255, pa), width=2)

            # Animated elbow leader line
            if p_line > 0.01:
                px = tx + (ex - tx) * p_line
                py = ty + (ey - ty) * p_line
                draw.line((tx, ty, px, py), fill=white, width=3)
                draw.ellipse((px - 4, py - 4, px + 4, py + 4), fill=cyan)

            # Animated empty glass callout box with glowing tech corner brackets
            if p_box > 0.02:
                cw = int(bw * p_box)
                x1 = bx0 + cw
                y1 = by0 + bh
                draw.rounded_rectangle(
                    (bx0, by0, x1, y1),
                    radius=8,
                    fill=(12, 26, 42, int(172 * p_box)),
                    outline=(40, 238, 255, int(210 * p_box)),
                    width=2,
                )
                # Accent top bar + corner ticks
                draw.rectangle((bx0 + 8, by0 + 6, bx0 + max(12, cw - 8), by0 + 10), fill=(40, 238, 255, int(190 * p_box)))
                if cw > 36:
                    for cx0, cy0, dx, dy in ((bx0 - 5, by0 - 5, 16, 16), (x1 + 5, y1 + 5, -16, -16)):
                        draw.line((cx0, cy0, cx0 + dx, cy0), fill=white, width=3)
                        draw.line((cx0, cy0, cx0, cy0 + dy), fill=white, width=3)

            enc.write_rgba_pil(bloom_rgba(img, radius=10.0, intensity=0.75))
    finally:
        enc.close()
    return out_path


def _render_cinema_letterbox(out_path: Path, w: int, h: int, vertical: bool) -> Path:
    """2.35:1 / Cinema Letterbox smooth open & close bars (+ true alpha WebM)."""
    rw, rh = w // 2, h // 2
    dur = 4.0
    n_frames = int(FPS * dur)
    enc = DualEncoder(out_path, w, h, FPS, with_webm=True)

    # 2.35:1 inside 16:9 -> bar height = (1080 - 1920/2.35)/2 = 131px (66px at half-res)
    # 9:16 editorial cinema crop -> bar height = 270px (135px at half-res)
    bar_max = 135 if vertical else 66
    try:
        for i in range(n_frames):
            t = i / FPS
            u = envelope_in_hold_out(t, 0.72, 3.28, 4.0)
            bh = int(round(bar_max * u))

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            if bh > 0:
                # Solid deep cinema matte bars (for WebM alpha) + subtle luminous champagne hairline trim (visible on Screen too!)
                draw.rectangle((0, 0, rw, bh), fill=(6, 7, 10, 255))
                draw.rectangle((0, rh - bh, rw, rh), fill=(6, 7, 10, 255))

                # Crisp glowing platinum-gold cinema hairline trim along inner edges
                trim_a = int(240 * clamp01(u * 2.0))
                draw.line((0, bh, rw, bh), fill=(242, 206, 130, trim_a), width=2)
                draw.line((0, rh - bh, rw, rh - bh), fill=(242, 206, 130, trim_a), width=2)

                # Travelling subtle anamorphic light glint along top & bottom hairlines during hold
                if 0.65 <= t <= 3.35:
                    gu = ((t - 0.65) / 1.35) % 1.0
                    gx1 = gu * rw
                    gx2 = (1.0 - gu) * rw
                    draw.ellipse((gx1 - 55, bh - 4, gx1 + 55, bh + 4), fill=(255, 244, 205, 215))
                    draw.ellipse((gx2 - 55, rh - bh - 4, gx2 + 55, rh - bh + 4), fill=(255, 244, 205, 215))

            enc.write_rgba_pil(bloom_rgba(img, radius=8.0, intensity=0.55))
    finally:
        enc.close()
    return out_path


def build_mg_13_cinema_letterbox_16x9() -> Path:
    return _render_cinema_letterbox(
        OUT_DIR / "mg_13_电影宽银幕遮幅平滑开合_CinemaLetterbox_16x9_4s.mp4", 1920, 1080, False
    )


def build_mg_14_cinema_letterbox_9x16() -> Path:
    return _render_cinema_letterbox(
        OUT_DIR / "mg_14_竖屏电影遮幅上下平滑开合_CinemaLetterbox_9x16_4s.mp4", 1080, 1920, True
    )


def build_mg_15_split_neon_2panel() -> Path:
    """9x16 Dynamic 2-Panel Neon Divider Wipe & Frame (4s 60fps on pure black)."""
    w, h, dur = 1080, 1920, 4.0
    rw, rh = 540, 960
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_15_双分屏霓虹动态光刃擦除_SplitNeon2Panel_9x16_4s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=False)

    cy = rh // 2
    m = 16
    try:
        for i in range(n_frames):
            t = i / FPS
            u = envelope_in_hold_out(t, 0.58, 3.42, 4.0)
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            # Horizontal neon laser blade slicing across center
            span = int((rw - 2 * m) * u)
            if span > 4:
                x0 = m
                x1 = m + span
                # Glowing dual-tone neon divider bar
                draw.line((x0, cy - 3, x1, cy - 3), fill=(35, 238, 255, 240), width=4)
                draw.line((x0, cy + 3, x1, cy + 3), fill=(255, 65, 195, 240), width=4)
                draw.line((x0, cy, x1, cy), fill=(255, 255, 255, 255), width=2)
                # Leading laser spark flare while drawing
                if u < 0.99:
                    draw.ellipse((x1 - 16, cy - 16, x1 + 16, cy + 16), fill=(255, 255, 255, 255))

            # Expanding upper & lower split-panel neon frames
            u_frame = envelope_in_hold_out(t - 0.16, 0.55, 3.12, 3.70) if t > 0.16 else 0.0
            if u_frame > 0.02:
                fh = int((cy - m - 10) * u_frame)
                a_f = int(235 * u_frame)
                # Upper cyan frame
                draw.rounded_rectangle((m, cy - 10 - fh, rw - m, cy - 10), radius=12, outline=(35, 238, 255, a_f), width=3)
                # Lower magenta frame
                draw.rounded_rectangle((m, cy + 10, rw - m, cy + 10 + fh), radius=12, outline=(255, 68, 200, a_f), width=3)

                # Travelling energy pulse beads along center divider during hold
                if 0.6 <= t <= 3.3:
                    pu = ((t - 0.6) * 0.9) % 1.0
                    px1 = m + pu * (rw - 2 * m)
                    px2 = rw - m - pu * (rw - 2 * m)
                    draw.ellipse((px1 - 24, cy - 6, px1 + 24, cy + 6), fill=(220, 255, 255, 235))
                    draw.ellipse((px2 - 24, cy - 6, px2 + 24, cy + 6), fill=(255, 215, 245, 235))

            enc.write_rgba_pil(bloom_rgba(img, radius=13.0, intensity=0.92))
    finally:
        enc.close()
    return out_path


def build_mg_16_split_neon_3col() -> Path:
    """16x9 Dynamic 3-Column Neon Divider Wipe & Frame (4s 60fps on pure black)."""
    w, h, dur = 1920, 1080, 4.0
    rw, rh = 960, 540
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_16_三分屏霓虹动态光柱擦除_SplitNeon3Col_16x9_4s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=False)

    m = 16
    x_div1 = rw // 3
    x_div2 = (2 * rw) // 3
    try:
        for i in range(n_frames):
            t = i / FPS
            u1 = envelope_in_hold_out(t, 0.50, 3.45, 4.0)
            u2 = envelope_in_hold_out(max(0.0, t - 0.12), 0.50, 3.35, 3.88)

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            # Vertical neon laser pillar 1 (top-to-bottom)
            h1 = int((rh - 2 * m) * u1)
            if h1 > 4:
                draw.line((x_div1, m, x_div1, m + h1), fill=(40, 235, 255, 255), width=6)
                draw.line((x_div1, m, x_div1, m + h1), fill=(255, 255, 255, 255), width=2)
                if u1 < 0.99:
                    draw.ellipse((x_div1 - 14, m + h1 - 14, x_div1 + 14, m + h1 + 14), fill=(245, 255, 255, 255))

            # Vertical neon laser pillar 2 (bottom-to-top for dynamic counter-motion!)
            h2 = int((rh - 2 * m) * u2)
            if h2 > 4:
                y_top2 = rh - m - h2
                draw.line((x_div2, rh - m, x_div2, y_top2), fill=(255, 195, 72, 255), width=6)
                draw.line((x_div2, rh - m, x_div2, y_top2), fill=(255, 252, 230, 255), width=2)
                if u2 < 0.99:
                    draw.ellipse((x_div2 - 14, y_top2 - 14, x_div2 + 14, y_top2 + 14), fill=(255, 250, 225, 255))

            # Triple column outer glowing borders
            uf = envelope_in_hold_out(max(0.0, t - 0.22), 0.50, 3.15, 3.72)
            if uf > 0.02:
                af = int(215 * uf)
                cols = [
                    (m, m, x_div1 - 8, rh - m, (40, 235, 255, af)),
                    (x_div1 + 8, m, x_div2 - 8, rh - m, (185, 145, 255, af)),
                    (x_div2 + 8, m, rw - m, rh - m, (255, 195, 72, af)),
                ]
                for cx0, cy0, cx1, cy1, col in cols:
                    draw.rounded_rectangle((cx0, cy0, cx1, cy1), radius=10, outline=col, width=3)

            enc.write_rgba_pil(bloom_rgba(img, radius=13.0, intensity=0.92))
    finally:
        enc.close()
    return out_path


def build_mg_17_golden_divider_swoosh() -> Path:
    """16x9 Sparkling Golden Divider Line Swoosh (3s 60fps on pure black)."""
    w, h, dur = 1920, 1080, 3.0
    rw, rh = 960, 540
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_17_流金闪耀分隔光带扫过_GoldenDividerSwoosh_16x9_3s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=False)

    cx, cy = rw // 2, rh // 2
    max_half = 420
    rng = np.random.default_rng(1717)
    n_sp = 65
    sp_side = rng.choice([-1.0, 1.0], size=n_sp)
    sp_dist = rng.uniform(0.05, 1.0, size=n_sp)
    sp_dy = rng.normal(0.0, 18.0, size=n_sp)
    sp_r = rng.uniform(1.5, 4.2, size=n_sp)
    sp_ph = rng.uniform(0, 2 * math.pi, size=n_sp)

    try:
        for i in range(n_frames):
            t = i / FPS
            u = envelope_in_hold_out(t, 0.55, 2.35, 3.0)
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            hw = max_half * u
            if hw > 4:
                # Tapered champagne-gold glowing spear bar (thick center -> needle tips)
                poly_outer = [(cx - hw, cy), (cx, cy - 6), (cx + hw, cy), (cx, cy + 6)]
                poly_core = [(cx - hw * 0.92, cy), (cx, cy - 2.5), (cx + hw * 0.92, cy), (cx, cy + 2.5)]
                draw.polygon(poly_outer, fill=(248, 192, 72, int(240 * u)))
                draw.polygon(poly_core, fill=(255, 250, 225, int(255 * u)))

                # 4-point shimmering central starburst diamond flare
                flare_s = (0.75 + 0.25 * math.sin(t * 9.0)) * u
                f_h = 85 * flare_s
                f_v = 28 * flare_s
                draw.polygon([(cx - f_h, cy), (cx, cy - 5), (cx + f_h, cy), (cx, cy + 5)], fill=(255, 242, 190, int(235 * u)))
                draw.polygon([(cx, cy - f_v), (cx + 4, cy), (cx, cy + f_v), (cx - 4, cy)], fill=(255, 248, 220, int(235 * u)))
                draw.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=(255, 255, 245, int(255 * u)))

                # Shimmering gold dust sparks trailing along the swoosh
                for k in range(n_sp):
                    if sp_dist[k] > u * 1.05:
                        continue
                    px = cx + sp_side[k] * sp_dist[k] * hw + sp_side[k] * (t * 14.0)
                    py = cy + sp_dy[k] * (0.4 + 0.6 * sp_dist[k]) - t * 6.0
                    tw = 0.45 + 0.55 * math.sin(t * 12.0 + sp_ph[k])
                    sa = int(235 * tw * u)
                    r = sp_r[k]
                    draw.ellipse((px - r, py - r, px + r, py + r), fill=(255, 226, 130, sa))

            enc.write_rgba_pil(bloom_rgba(img, radius=13.0, intensity=0.95))
    finally:
        enc.close()
    return out_path


def build_mg_18_cyber_glitch_underline() -> Path:
    """9x16 Cyber Glitch Accent Underline Bar (3s 60fps on pure black)."""
    w, h, dur = 1080, 1920, 3.0
    rw, rh = 540, 960
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_18_赛博故障荧光强调下划线_CyberGlitchUnderline_9x16_3s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=False)

    cx, cy = rw // 2, int(rh * 0.56)
    max_w = 400
    rng = np.random.default_rng(1818)
    try:
        for i in range(n_frames):
            t = i / FPS
            u = envelope_in_hold_out(t, 0.36, 2.55, 3.0)
            in_glitch = (t < 0.45) or (t > 2.48) or (1.35 <= t <= 1.50)

            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            cur_w = int(max_w * u)
            if cur_w > 6:
                x0 = cx - cur_w // 2
                x1 = x0 + cur_w
                gx = int(rng.integers(-14, 15)) if in_glitch else 0
                gy = int(rng.integers(-3, 4)) if in_glitch else 0

                # Chromatic RGB glitch shadow bars (cyan & hot magenta offsets)
                off = 9 if in_glitch else 3
                draw.rectangle((x0 - off + gx, cy - 5 + gy, x1 - off + gx, cy + 3 + gy), fill=(255, 20, 165, 210))
                draw.rectangle((x0 + off - gx, cy - 2 - gy, x1 + off - gx, cy + 6 - gy), fill=(20, 240, 255, 215))

                # Crisp white-cyan main underline + parallel slim accent rule
                draw.rectangle((x0, cy - 4, x1, cy + 4), fill=(242, 252, 255, 255))
                if cur_w > 64:
                    draw.rectangle((x0 + 28, cy + 12, x1 - 28, cy + 15), fill=(45, 235, 255, int(210 * u)))

                # Side cyber chevron brackets
                if cur_w > 80:
                    draw.line((x0 - 16, cy - 10, x0 - 6, cy, x0 - 16, cy + 10), fill=(255, 65, 200, 240), width=3)
                    draw.line((x1 + 16, cy - 10, x1 + 6, cy, x1 + 16, cy + 10), fill=(45, 235, 255, 240), width=3)

                # Digital micro-glitch rectangular bursts during glitch phases
                if in_glitch:
                    for _ in range(7):
                        rx = int(rng.integers(x0 - 20, x1 + 20))
                        ry = int(rng.integers(cy - 22, cy + 26))
                        rw_b = int(rng.integers(14, 58))
                        rh_b = int(rng.integers(2, 6))
                        col_b = (40, 242, 255, 225) if rng.random() < 0.5 else (255, 45, 185, 225)
                        draw.rectangle((rx, ry, rx + rw_b, ry + rh_b), fill=col_b)

            enc.write_rgba_pil(bloom_rgba(img, radius=11.0, intensity=0.88))
    finally:
        enc.close()
    return out_path


def _regular_polygon(cx: float, cy: float, r: float, sides: int, angle_deg: float) -> list[tuple[float, float]]:
    pts = []
    for k in range(sides):
        a = math.radians(angle_deg + k * (360.0 / sides))
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def build_mg_19_obsidian_gold_stinger() -> Path:
    """16x9 Obsidian-Gold Minimalist Geometric Intro Stinger (3.5s 60fps on pure black)."""
    w, h, dur = 1920, 1080, 3.5
    rw, rh = 960, 540
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_19_黑金极简几何片头定版_ObsidianGoldStinger_16x9_3.5s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=False)

    cx, cy = rw // 2, rh // 2
    rng = np.random.default_rng(1919)
    n_em = 45
    em_x = rng.uniform(cx - 240, cx + 240, size=n_em)
    em_y0 = rng.uniform(cy - 120, cy + 160, size=n_em)
    em_v = rng.uniform(18.0, 46.0, size=n_em)
    em_r = rng.uniform(1.5, 3.8, size=n_em)
    em_ph = rng.uniform(0, 2 * math.pi, size=n_em)

    try:
        for i in range(n_frames):
            t = i / FPS
            u = envelope_in_hold_out(t, 0.72, 2.75, 3.5)
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            if u > 0.01:
                gold = (242, 198, 96, int(250 * u))
                champagne = (255, 236, 175, int(245 * u))
                bronze = (178, 130, 52, int(190 * u))

                # Rotating interlocking luxury geometric octagon & diamond rings
                r1 = 185 * ease_out_back(clamp01(u), 1.1)
                r2 = 152 * ease_out_cubic(clamp01(u * 1.15))
                ang1 = 22.5 + t * 18.0
                ang2 = -t * 24.0

                p_oct = _regular_polygon(cx, cy, r1, 8, ang1)
                draw.polygon(p_oct, outline=gold, width=3)
                p_oct_in = _regular_polygon(cx, cy, r2, 8, ang2)
                draw.polygon(p_oct_in, fill=(10, 9, 12, int(215 * u)), outline=bronze, width=2)

                # Interlocking twin squares forming crisp 8-point luxury emblem star
                p_sq1 = _regular_polygon(cx, cy, r2 * 0.92, 4, 45 + t * 10.0)
                p_sq2 = _regular_polygon(cx, cy, r2 * 0.92, 4, t * 10.0)
                draw.polygon(p_sq1, outline=champagne, width=2)
                draw.polygon(p_sq2, outline=(228, 176, 74, int(180 * u)), width=2)

                # Bilateral horizontal gold framing spears
                bar_span = int(210 * u)
                draw.line((cx - r1 - bar_span, cy, cx - r1 - 14, cy), fill=gold, width=2)
                draw.line((cx + r1 + 14, cy, cx + r1 + bar_span, cy), fill=gold, width=2)

                # Initial radial gold flash burst at 0.35s
                if 0.15 <= t <= 0.75:
                    fl = math.sin(((t - 0.15) / 0.60) * math.pi)
                    rf = 40 + (t - 0.15) * 320
                    draw.ellipse((cx - rf, cy - rf, cx + rf, cy + rf), outline=(255, 232, 150, int(170 * fl)), width=4)

                # Gently rising luxury gold embers
                for k in range(n_em):
                    py = em_y0[k] - t * em_v[k]
                    px = em_x[k] + 8.0 * math.sin(t * 3.0 + em_ph[k])
                    tw = 0.45 + 0.55 * math.sin(t * 9.0 + em_ph[k])
                    a_e = int(210 * tw * u)
                    r = em_r[k]
                    draw.ellipse((px - r, py - r, px + r, py + r), fill=(255, 224, 128, a_e))

            enc.write_rgba_pil(bloom_rgba(img, radius=13.0, intensity=0.90))
    finally:
        enc.close()
    return out_path


def build_mg_20_iridescent_crystal_stinger() -> Path:
    """9x16 Iridescent Crystal Geometric Intro Stinger (3.5s 60fps on pure black)."""
    w, h, dur = 1080, 1920, 3.5
    rw, rh = 540, 960
    n_frames = int(FPS * dur)
    out_path = OUT_DIR / "mg_20_炫彩棱镜极简几何片头_IridescentCrystalStinger_9x16_3.5s.mp4"
    enc = DualEncoder(out_path, w, h, FPS, with_webm=False)

    cx, cy = rw // 2, rh // 2
    try:
        for i in range(n_frames):
            t = i / FPS
            u = envelope_in_hold_out(t, 0.70, 2.78, 3.5)
            img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            if u > 0.01:
                r_hex = 178 * ease_out_back(clamp01(u), 1.15)
                r_in = 136 * ease_out_cubic(clamp01(u * 1.12))

                # Chromatic RGB prism-shifted hexagonal crystal outlines (iridescent dispersion!)
                base_rot = 30.0 + t * 16.0
                for shift_deg, col in (
                    (-3.5, (45, 238, 255, int(215 * u))),
                    (0.0, (245, 250, 255, int(250 * u))),
                    (3.5, (235, 78, 255, int(215 * u))),
                ):
                    p_hex = _regular_polygon(cx, cy, r_hex, 6, base_rot + shift_deg)
                    draw.polygon(p_hex, outline=col, width=3)

                # Inner translucent iridescent diamond shards unfolding symmetrically
                p_tri1 = _regular_polygon(cx, cy, r_in, 3, -90 + t * 22.0)
                p_tri2 = _regular_polygon(cx, cy, r_in, 3, 90 - t * 22.0)
                draw.polygon(p_tri1, fill=(45, 195, 255, int(42 * u)), outline=(120, 245, 255, int(230 * u)), width=2)
                draw.polygon(p_tri2, fill=(195, 85, 255, int(42 * u)), outline=(235, 145, 255, int(230 * u)), width=2)

                # 6 radial crystal prism light rays extending from hexagon vertices
                verts = _regular_polygon(cx, cy, r_hex, 6, base_rot)
                for idx_v, (vx, vy) in enumerate(verts):
                    ang = math.atan2(vy - cy, vx - cx)
                    ray_l = 52 * u * (0.75 + 0.25 * math.sin(t * 7.0 + idx_v))
                    ex = vx + ray_l * math.cos(ang)
                    ey = vy + ray_l * math.sin(ang)
                    c_ray = (120, 248, 255, int(210 * u)) if idx_v % 2 == 0 else (245, 150, 255, int(210 * u))
                    draw.line((vx, vy, ex, ey), fill=c_ray, width=2)
                    # Sparkling vertex diamond star glint
                    draw.ellipse((vx - 5, vy - 5, vx + 5, vy + 5), fill=(255, 255, 255, int(250 * u)))

                # Vertical spectral light accents above & below emblem
                sp_l = int(125 * u)
                draw.line((cx, cy - r_hex - sp_l, cx, cy - r_hex - 16), fill=(110, 240, 255, int(205 * u)), width=2)
                draw.line((cx, cy + r_hex + 16, cx, cy + r_hex + sp_l), fill=(235, 130, 255, int(205 * u)), width=2)

            enc.write_rgba_pil(bloom_rgba(img, radius=14.0, intensity=0.95))
    finally:
        enc.close()
    return out_path


# ==================== REGISTRY & VERIFICATION ====================


BUILDERS: list[tuple[str, Callable[[], Path], tuple[int, int], float, bool]] = [
    ("mg_01", build_mg_01_neon_countdown, (1080, 1920), 3.0, True),
    ("mg_02", build_mg_02_retro_film_countdown, (1920, 1080), 4.0, True),
    ("mg_03", build_mg_03_cyber_spectrum, (1080, 1920), 5.0, False),
    ("mg_04", build_mg_04_gold_audio_wave, (1920, 1080), 5.0, False),
    ("mg_05", build_mg_05_glass_lower_third_9x16, (1080, 1920), 4.0, True),
    ("mg_06", build_mg_06_glass_lower_third_16x9, (1920, 1080), 4.0, True),
    ("mg_07", build_mg_07_ink_scroll_card, (1080, 1920), 4.0, False),
    ("mg_08", build_mg_08_black_gold_title_card, (1920, 1080), 4.0, False),
    ("mg_09", build_mg_09_timeline_progress_bar, (1920, 1080), 5.0, True),
    ("mg_10", build_mg_10_radial_progress_ring, (1080, 1920), 4.0, True),
    ("mg_11", build_mg_11_hud_viewfinder_rec, (1920, 1080), 5.0, True),
    ("mg_12", build_mg_12_target_callout_bracket, (1080, 1920), 4.0, True),
    ("mg_13", build_mg_13_cinema_letterbox_16x9, (1920, 1080), 4.0, True),
    ("mg_14", build_mg_14_cinema_letterbox_9x16, (1080, 1920), 4.0, True),
    ("mg_15", build_mg_15_split_neon_2panel, (1080, 1920), 4.0, False),
    ("mg_16", build_mg_16_split_neon_3col, (1920, 1080), 4.0, False),
    ("mg_17", build_mg_17_golden_divider_swoosh, (1920, 1080), 3.0, False),
    ("mg_18", build_mg_18_cyber_glitch_underline, (1080, 1920), 3.0, False),
    ("mg_19", build_mg_19_obsidian_gold_stinger, (1920, 1080), 3.5, False),
    ("mg_20", build_mg_20_iridescent_crystal_stinger, (1080, 1920), 3.5, False),
]


def _run_one(idx: int) -> tuple[str, str, float]:
    code, fn, *_ = BUILDERS[idx]
    t0 = time.time()
    p = fn()
    return code, str(p), time.time() - t0


def verify_all() -> None:
    print("\n--- Verifying mg_01..mg_20 MP4s + VP9 Alpha WebMs via ffprobe & null decode ---")
    mp4_count = 0
    webm_count = 0
    for code, _, (exp_w, exp_h), exp_dur, has_webm in BUILDERS:
        matches = sorted(OUT_DIR.glob(f"{code}_*.mp4"))
        assert len(matches) == 1, f"{code}: expected 1 mp4, found {matches}"
        mp4 = matches[0]
        probe = json.loads(
            subprocess.check_output(
                [FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)],
                text=True,
            )
        )
        vs = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
        assert vs["codec_name"] == "h264", f"{mp4.name}: codec={vs['codec_name']}"
        assert vs["pix_fmt"] == "yuv420p", f"{mp4.name}: pix_fmt={vs['pix_fmt']}"
        assert (int(vs["width"]), int(vs["height"])) == (exp_w, exp_h), f"{mp4.name}: size mismatch"
        dur = float(probe["format"]["duration"])
        assert abs(dur - exp_dur) < 0.08, f"{mp4.name}: dur={dur} != {exp_dur}"
        subprocess.check_call([FFMPEG, "-v", "error", "-i", str(mp4), "-f", "null", "-"], stdout=subprocess.DEVNULL)
        mp4_count += 1
        info = f"[OK] {mp4.name}: {exp_w}x{exp_h} yuv420p 60fps {dur:.2f}s ({mp4.stat().st_size // 1024} KB)"

        if has_webm:
            webm = mp4.with_suffix(".webm")
            assert webm.exists(), f"Missing WebM companion: {webm}"
            # Probe WebM with libvpx-vp9 decoder so yuva420p alpha_mode is confirmed!
            wprobe = json.loads(
                subprocess.check_output(
                    [
                        FFPROBE, "-v", "error", "-c:v", "libvpx-vp9",
                        "-show_streams", "-show_format", "-of", "json", str(webm),
                    ],
                    text=True,
                )
            )
            wvs = [s for s in wprobe["streams"] if s["codec_type"] == "video"][0]
            assert wvs["codec_name"] == "vp9", f"{webm.name}: codec={wvs['codec_name']}"
            assert wvs["pix_fmt"] == "yuva420p", f"{webm.name}: pix_fmt={wvs['pix_fmt']}"
            assert (int(wvs["width"]), int(wvs["height"])) == (exp_w, exp_h), f"{webm.name}: size mismatch"
            subprocess.check_call(
                [FFMPEG, "-v", "error", "-c:v", "libvpx-vp9", "-i", str(webm), "-f", "null", "-"],
                stdout=subprocess.DEVNULL,
            )
            webm_count += 1
            info += f" + WebM yuva420p ({webm.stat().st_size // 1024} KB)"
        print(info)

    print(f"\n[ALL DONE] Verified {mp4_count} H.264 MP4s + {webm_count} true-alpha VP9 WebMs in {OUT_DIR}")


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
    print(f"Total elapsed: {time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()
