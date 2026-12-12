#!/usr/bin/env python3
"""Render V5 Round-3 VFX pack:
- 16 new 60fps transitions (trans_41..trans_56, 8x 1920x1080 + 8x 1080x1920, 1.0-1.4s)
  ALL with bespoke stereo 48kHz 192k AAC procedural whoosh/impact SFX.
- 16 new 60fps looping/overlay VFX animations (anim_41..anim_56, 8x 1920x1080 + 8x 1080x1920, 4-5s, pure black Screen/Add)
  PLUS 4 true Alpha-channel VP9 .webm (yuva420p) companions (cherry blossoms, holographic HUD scanner, golden confetti, mystical rune circle).

Strict rules:
- Brand-new script; does NOT touch earlier scripts or trans_01..40 / anim_01..40.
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
import tempfile
import time
import wave
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.signal import butter, sosfilt

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_v3_vfx_and_transitions import (  # noqa: E402
    FFMPEG_BIN,
    add_pil_bloom,
    close_ffmpeg,
    hsv_to_rgb_u8,
    make_tileable_fbm,
    open_ffmpeg_mp4_v3,
)
from build_video_transitions_and_anims import (  # noqa: E402
    ANIM_DIR,
    TRANS_DIR,
    ease_in_out_cubic,
    smoothstep,
    upscale_rgb,
)


# ==================== VP9 ALPHA & PROCEDURAL STEREO SFX HELPERS ====================


def open_ffmpeg_webm_alpha_v5(out_path: Path, w: int, h: int, fps: int = 60) -> subprocess.Popen:
    cmd = [
        FFMPEG_BIN,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        f"{w}x{h}",
        "-r",
        str(fps),
        "-i",
        "pipe:0",
        "-c:v",
        "libvpx-vp9",
        "-pix_fmt",
        "yuva420p",
        "-b:v",
        "0",
        "-crf",
        "28",
        "-auto-alt-ref",
        "0",
        "-deadline",
        "realtime",
        "-cpu-used",
        "6",
        "-threads",
        "4",
        str(out_path),
    ]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def add_rgba_bloom(rgba: Image.Image, radius: float = 8.0, gain: float = 0.70, scale: int = 4) -> tuple[bytes, bytes]:
    """Return (straight_rgba_bytes_for_webm, black_bg_rgb_bytes_for_mp4) with clean luminous bloom."""
    arr = np.asarray(rgba, dtype=np.float32)
    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3:4] / 255.0
    premul = rgb * alpha

    sw, sh = max(16, rgba.width // scale), max(16, rgba.height // scale)
    pm_img = Image.fromarray(np.clip(premul, 0, 255).astype(np.uint8), mode="RGB")
    glow_rgb = np.asarray(
        pm_img.resize((sw, sh), Image.Resampling.BILINEAR)
        .filter(ImageFilter.GaussianBlur(radius=radius))
        .resize((rgba.width, rgba.height), Image.Resampling.BILINEAR),
        dtype=np.float32,
    )
    a_img = Image.fromarray(np.clip(arr[:, :, 3], 0, 255).astype(np.uint8), mode="L")
    glow_a = (
        np.asarray(
            a_img.resize((sw, sh), Image.Resampling.BILINEAR)
            .filter(ImageFilter.GaussianBlur(radius=radius))
            .resize((rgba.width, rgba.height), Image.Resampling.BILINEAR),
            dtype=np.float32,
        )[:, :, None]
        / 255.0
    )

    mp4_rgb = np.clip(premul + glow_rgb * gain, 0.0, 255.0).astype(np.uint8)
    out_a = np.clip(alpha + glow_a * (gain * 0.72), 0.0, 1.0)
    out_premul = np.clip(premul + glow_rgb * gain, 0.0, 255.0)
    safe_a = np.maximum(out_a, 1e-4)
    straight_rgb = np.where(out_a > 0.005, np.clip(out_premul / safe_a, 0.0, 255.0), 0.0)
    webm_rgba = np.concatenate([straight_rgb, out_a * 255.0], axis=-1).astype(np.uint8)
    return webm_rgba.tobytes(), mp4_rgb.tobytes()


def _bp(sig: np.ndarray, lo: float, hi: float, sr: int = 48000, order: int = 3) -> np.ndarray:
    nyq = sr * 0.5
    sos = butter(order, [max(20.0, lo) / nyq, min(nyq - 100.0, hi) / nyq], btype="bandpass", output="sos")
    return sosfilt(sos, sig)


def _lp(sig: np.ndarray, hi: float, sr: int = 48000, order: int = 3) -> np.ndarray:
    sos = butter(order, min(sr * 0.48, hi) / (sr * 0.5), btype="lowpass", output="sos")
    return sosfilt(sos, sig)


def synth_transition_sfx(kind: str, dur: float, wav_path: Path, seed: int) -> None:
    """Synthesize punchy 48kHz stereo procedural transition SFX (strictly ZERO vocals)."""
    sr = 48000
    n = int(round((dur + 0.08) * sr))
    t = np.arange(n, dtype=np.float64) / sr
    u = np.clip(t / dur, 0.0, 1.0)
    rng = np.random.default_rng(seed)

    noise_l = rng.standard_normal(n)
    noise_r = rng.standard_normal(n)
    mid = dur * 0.50
    env_bell = np.sin(np.pi * u) ** 1.3
    pan_l = np.sqrt(np.clip(1.0 - 0.7 * u, 0.15, 1.0))
    pan_r = np.sqrt(np.clip(0.3 + 0.7 * u, 0.15, 1.0))

    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    if kind == "ink_brush":
        sw_l = _bp(noise_l, 320, 2600, sr) * (np.sin(np.pi * u) ** 0.9)
        sw_r = _bp(noise_r, 380, 2900, sr) * (np.sin(np.pi * u) ** 0.9)
        sub = np.sin(2 * np.pi * (82 * np.exp(-t * 1.8) + 46) * t) * np.exp(-((t - mid) / 0.22) ** 2) * 0.55
        L = sw_l * pan_l * 0.85 + sub
        R = sw_r * pan_r * 0.85 + sub
    elif kind == "glass_shatter":
        dt = np.maximum(t - dur * 0.42, 0.0)
        hit = (t >= dur * 0.42).astype(np.float64)
        crack = _bp(noise_l, 900, 9500, sr) * np.exp(-dt * 22.0) * hit * 1.4
        crack_r = _bp(noise_r, 900, 9500, sr) * np.exp(-dt * 22.0) * hit * 1.4
        boom = np.sin(2 * np.pi * (110 * np.exp(-dt * 12) + 42) * dt) * np.exp(-dt * 8.0) * hit * 0.85
        L, R = crack + boom, crack_r + boom
        for _ in range(28):
            st = float(rng.uniform(dur * 0.40, dur * 0.78))
            freq = float(rng.uniform(2400, 8800))
            pan = float(rng.uniform(0.1, 0.9))
            d = np.maximum(t - st, 0.0)
            shard = (t >= st) * np.sin(2 * np.pi * freq * d) * np.exp(-d * float(rng.uniform(16, 38))) * 0.14
            L += shard * (1.0 - pan)
            R += shard * pan
    elif kind == "whoosh_impact":
        lo_l = _lp(noise_l, 650, sr) * env_bell
        lo_r = _lp(noise_r, 700, sr) * env_bell
        hi_l = _bp(noise_l, 900, 4600, sr) * np.exp(-((t - mid) / 0.16) ** 2)
        hi_r = _bp(noise_r, 950, 4800, sr) * np.exp(-((t - mid) / 0.16) ** 2)
        dt = np.maximum(t - mid * 0.92, 0.0)
        boom = (t >= mid * 0.92) * np.sin(2 * np.pi * (120 * np.exp(-dt * 11) + 38) * dt) * np.exp(-dt * 6.5) * 0.95
        L = (lo_l * 0.7 + hi_l * 1.1) * pan_l + boom
        R = (lo_r * 0.7 + hi_r * 1.1) * pan_r + boom
    elif kind == "sci_fi_scan":
        f_inst = 220.0 + 1350.0 * (np.sin(np.pi * u) ** 1.6)
        phase = 2 * np.pi * np.cumsum(f_inst) / sr
        tone_l = np.sin(phase) + 0.4 * np.sin(phase * 1.5 + 0.4)
        tone_r = np.sin(phase * 1.004) + 0.4 * np.sin(phase * 1.503)
        air_l = _bp(noise_l, 1400, 6500, sr) * env_bell * 0.45
        air_r = _bp(noise_r, 1400, 6500, sr) * env_bell * 0.45
        L = tone_l * env_bell * 0.48 * pan_l + air_l
        R = tone_r * env_bell * 0.48 * pan_r + air_r
    elif kind == "shimmer_wind":
        air_l = _bp(noise_l, 600, 5200, sr) * env_bell * 0.75 * pan_l
        air_r = _bp(noise_r, 650, 5400, sr) * env_bell * 0.75 * pan_r
        L, R = air_l.copy(), air_r.copy()
        for k, freq in enumerate([1046.5, 1318.5, 1568.0, 2093.0, 2637.0, 3136.0]):
            st = dur * (0.14 + 0.09 * k)
            d = np.maximum(t - st, 0.0)
            chime = (t >= st) * np.sin(2 * np.pi * freq * d) * np.exp(-d * 5.2) * 0.22
            L += chime * (0.85 if k % 2 == 0 else 0.45)
            R += chime * (0.45 if k % 2 == 0 else 0.85)
    elif kind == "film_burn":
        # 24Hz mechanical sprocket flutter + warm roaring burn whoosh
        flutter = (0.5 + 0.5 * np.sin(2 * np.pi * 24.0 * t)) ** 6
        clicks = _bp(noise_l, 1200, 5500, sr) * flutter * env_bell * 0.65
        fire_l = _lp(noise_l, 950, sr) * (np.sin(np.pi * u) ** 1.1) * 1.15
        fire_r = _lp(noise_r, 950, sr) * (np.sin(np.pi * u) ** 1.1) * 1.15
        L = fire_l + clicks
        R = fire_r + clicks * 0.85
    elif kind == "water_ripple":
        wash_l = _bp(noise_l, 280, 2400, sr) * env_bell * 0.75
        wash_r = _bp(noise_r, 300, 2500, sr) * env_bell * 0.75
        L, R = wash_l.copy(), wash_r.copy()
        for k, f0 in enumerate([340.0, 480.0, 620.0, 760.0]):
            st = dur * (0.18 + 0.14 * k)
            d = np.maximum(t - st, 0.0)
            freq = f0 * (1.0 + 1.8 * d)
            bloop = (t >= st) * np.sin(2 * np.pi * freq * d) * np.exp(-d * 10.5) * 0.35
            L += bloop * (0.8 if k % 2 == 0 else 0.4)
            R += bloop * (0.4 if k % 2 == 0 else 0.8)
    elif kind == "paper_fold":
        L = _bp(noise_l, 800, 5500, sr) * env_bell * 0.35
        R = _bp(noise_r, 800, 5500, sr) * env_bell * 0.35
        for st, p in [(0.18, 0.25), (0.38, 0.75), (0.56, 0.35), (0.72, 0.70)]:
            d = np.maximum(t - dur * st, 0.0)
            snap = (t >= dur * st) * _bp(noise_l, 1200, 7200, sr) * np.exp(-d * 34.0) * 1.35
            L += snap * (1.0 - p)
            R += snap * p
    elif kind == "crt_zap":
        # Descending cathode sweep + crisp electrical snap
        f_crt = 5800.0 * np.exp(-u * 3.8) + 280.0
        ph = 2 * np.pi * np.cumsum(f_crt) / sr
        whine = np.sin(ph) * env_bell * 0.45
        dt = np.maximum(t - mid, 0.0)
        snap = (t >= mid) * _bp(noise_l, 1800, 9000, sr) * np.exp(-dt * 28.0) * 1.5
        thud = (t >= mid) * np.sin(2 * np.pi * 65.0 * dt) * np.exp(-dt * 12.0) * 0.75
        L = whine + snap + thud
        R = whine * 0.92 + snap * 0.88 + thud
    elif kind == "smoke_swell":
        lo_l = _lp(noise_l, 480, sr) * (np.sin(np.pi * u) ** 1.0) * 1.25
        lo_r = _lp(noise_r, 520, sr) * (np.sin(np.pi * u) ** 1.0) * 1.25
        mid_l = _bp(noise_l, 400, 1800, sr) * env_bell * 0.55 * pan_l
        mid_r = _bp(noise_r, 420, 1850, sr) * env_bell * 0.55 * pan_r
        L, R = lo_l + mid_l, lo_r + mid_r
    elif kind == "thunder_flash":
        dt = np.maximum(t - dur * 0.44, 0.0)
        hit = (t >= dur * 0.44).astype(np.float64)
        crack_l = _bp(noise_l, 1100, 8800, sr) * np.exp(-dt * 26.0) * hit * 1.5
        crack_r = _bp(noise_r, 1100, 8800, sr) * np.exp(-dt * 26.0) * hit * 1.5
        rumble_l = _lp(noise_l, 260, sr) * np.exp(-dt * 3.2) * hit * 1.35
        rumble_r = _lp(noise_r, 260, sr) * np.exp(-dt * 3.2) * hit * 1.35
        sub = np.sin(2 * np.pi * (88 * np.exp(-dt * 9) + 36) * dt) * np.exp(-dt * 5.5) * hit * 0.9
        L = crack_l + rumble_l + sub
        R = crack_r + rumble_r + sub
    elif kind == "slide_shutter":
        L = _bp(noise_l, 450, 2600, sr) * env_bell * 0.30
        R = _bp(noise_r, 450, 2600, sr) * env_bell * 0.30
        for st in (0.28, 0.54):
            d = np.maximum(t - dur * st, 0.0)
            click = (t >= dur * st) * (_bp(noise_l, 1500, 7500, sr) * 1.4 + np.sin(2 * np.pi * 165.0 * d) * 0.7) * np.exp(-d * 42.0)
            L += click
            R += click * 0.92
    elif kind == "sonar_ping":
        L = _lp(noise_l, 420, sr) * env_bell * 0.38
        R = _lp(noise_r, 420, sr) * env_bell * 0.38
        for k, (st, gain, p) in enumerate([(0.16, 0.75, 0.5), (0.48, 0.38, 0.3), (0.76, 0.20, 0.7)]):
            d = np.maximum(t - dur * st, 0.0)
            ping = (t >= dur * st) * (np.sin(2 * np.pi * 1140.0 * d) + 0.25 * np.sin(2 * np.pi * 2280.0 * d)) * np.exp(-d * 4.5) * gain
            L += ping * (1.0 - p * 0.4)
            R += ping * (0.6 + p * 0.4)
    elif kind == "aurora_sweep":
        air_l = _bp(noise_l, 700, 4800, sr) * env_bell * 0.50 * pan_l
        air_r = _bp(noise_r, 750, 5000, sr) * env_bell * 0.50 * pan_r
        pad_l = (np.sin(2 * np.pi * 392.0 * t) + 0.7 * np.sin(2 * np.pi * 587.3 * t) + 0.5 * np.sin(2 * np.pi * 784.0 * t)) * env_bell * 0.32
        pad_r = (np.sin(2 * np.pi * 393.5 * t) + 0.7 * np.sin(2 * np.pi * 585.5 * t) + 0.5 * np.sin(2 * np.pi * 880.0 * t)) * env_bell * 0.32
        L, R = air_l + pad_l, air_r + pad_r
    else:  # "vhs_tear"
        buzz = (np.sin(2 * np.pi * 120.0 * t) * 0.35 + np.sin(2 * np.pi * 240.0 * t) * 0.2) * env_bell
        gate = (0.5 + 0.5 * np.sin(2 * np.pi * 19.0 * t)) ** 2
        st_l = _bp(noise_l, 1200, 8200, sr) * env_bell * gate * 0.95
        st_r = _bp(noise_r, 1200, 8200, sr) * env_bell * (1.0 - 0.5 * gate) * 0.95
        L = buzz + st_l
        R = buzz + st_r

    # Smooth 10ms fade-in/out to prevent clicks + normalize to -2.5 dBFS
    fade = min(480, n // 10)
    win = np.ones(n, dtype=np.float64)
    win[:fade] = np.linspace(0.0, 1.0, fade)
    win[-fade:] = np.linspace(1.0, 0.0, fade)
    L *= win
    R *= win
    peak = max(float(np.max(np.abs(L))), float(np.max(np.abs(R))), 1e-6)
    scale = 0.75 / peak
    pcm = np.clip(np.stack([L * scale, R * scale], axis=-1) * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _run_transition_with_sfx(out: Path, w: int, h: int, dur: float, sfx_kind: str, seed: int, render_fn: Callable[[subprocess.Popen, int], None]) -> str:
    fps = 60
    frames = int(round(fps * dur))
    with tempfile.NamedTemporaryFile(prefix="v5sfx_", suffix=".wav", delete=False) as tf:
        tmp_wav = Path(tf.name)
    try:
        synth_transition_sfx(sfx_kind, dur, tmp_wav, seed=seed)
        proc = open_ffmpeg_mp4_v3(out, w, h, fps, audio_path=tmp_wav)
        render_fn(proc, frames)
        close_ffmpeg(proc, out)
    finally:
        if tmp_wav.exists():
            tmp_wav.unlink()
    return out.name


# ==================== 16 NEW 60fps TRANSITIONS (trans_41..trans_56) ====================


def build_trans_41_ink_brush_reveal() -> str:
    """9:16 1080x1920 1.3s multi-bristle sumi-e ink brush sweep Luma Matte + brush swish SFX."""
    w, h, dur = 1080, 1920, 1.3
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    # Vertical bristle streak map + organic ink bleed FBM
    bristles = make_tileable_fbm(rw // 6, rh, seed=411)
    bristles = np.asarray(Image.fromarray((bristles * 255).astype(np.uint8), mode="L").resize((rw, rh), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0
    bleed = make_tileable_fbm(rw, rh, seed=412)
    brush_map = yn * 0.56 + xn * 0.14 + bristles * 0.28 + bleed * 0.22

    out = TRANS_DIR / "trans_41_水墨笔触横扫显影遮罩_InkBrushReveal_LumaMatte_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                th = -0.14 + 1.48 * t
                val = 1.0 - smoothstep(th - 0.08, th + 0.08, brush_map)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "ink_brush", 4101, render)


def build_trans_42_shattered_glass_rgb() -> str:
    """16:9 1920x1080 1.1s shattered Voronoi crystal shards RGB chromatic burst on black (Screen + shatter SFX)."""
    w, h, dur = 1920, 1080, 1.1
    frames = int(round(60 * dur))
    cx, cy = w / 2.0, h / 2.0
    rng = np.random.default_rng(4202)

    # Pre-generate 64 jagged crystal glass shards exploding radially from center
    n_sh = 64
    sh_ang = rng.uniform(0.0, 2.0 * math.pi, n_sh)
    sh_dist0 = rng.uniform(25.0, 260.0, n_sh)
    sh_speed = rng.uniform(750.0, 1650.0, n_sh)
    sh_sz = rng.uniform(45.0, 165.0, n_sh)
    sh_spin = rng.uniform(-5.5, 5.5, n_sh)
    sh_polys = []
    for k in range(n_sh):
        nv = int(rng.integers(3, 6))
        angs = np.sort(rng.uniform(0.0, 2.0 * math.pi, nv))
        rs = rng.uniform(0.45, 1.0, nv) * sh_sz[k]
        sh_polys.append([(math.cos(a) * r, math.sin(a) * r) for a, r in zip(angs, rs)])

    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    g_rad = np.sqrt(((gx - gw / 2.0) / (gh / 2.0)) ** 2 + ((gy - gh / 2.0) / (gh / 2.0)) ** 2)

    out = TRANS_DIR / "trans_42_碎裂玻璃RGB色散爆发_ShatteredGlassRGB_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, n_frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(n_frames):
            t = i / (n_frames - 1)
            if i <= 1 or i >= n_frames - 2:
                proc.stdin.write(black)
                continue
            env = math.sin(math.pi * t) ** 0.72
            peak = math.exp(-((t - 0.48) / 0.12) ** 2)
            p = ease_in_out_cubic(t)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")

            for k in range(n_sh):
                dist = sh_dist0[k] + sh_speed[k] * (p ** 1.15)
                px = cx + math.cos(sh_ang[k]) * dist
                py = cy + math.sin(sh_ang[k]) * dist
                if px < -220 or px > w + 220 or py < -220 or py > h + 220:
                    continue
                rot = sh_spin[k] * t
                ca, sa = math.cos(rot), math.sin(rot)
                pts = [(px + lx * ca - ly * sa, py + lx * sa + ly * ca) for lx, ly in sh_polys[k]]
                # RGB prismatic chromatic offset edges on every shard
                off = 9.0 * (0.4 + 0.6 * env)
                d.polygon([(x - off, y) for x, y in pts], outline=(255, 48, 128, int(210 * env)), width=3)
                d.polygon([(x + off, y) for x, y in pts], outline=(38, 225, 255, int(210 * env)), width=3)
                d.polygon(pts, fill=(195, 232, 255, int(85 * env)), outline=(255, 255, 255, int(245 * env)), width=2)

            base_bytes = add_pil_bloom(img, radius=9.0, gain=0.82, scale=4)
            if peak > 0.02:
                arr = np.frombuffer(base_bytes, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
                g_f = np.exp(-((g_rad / (0.42 + 0.95 * peak)) ** 2)) * peak
                glow = np.stack([g_f * 0.92, g_f * 0.98, g_f * 1.08], axis=-1)
                glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
                proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())
            else:
                proc.stdin.write(base_bytes)

    return _run_transition_with_sfx(out, w, h, dur, "glass_shatter", 4202, render)


def build_trans_43_whip_zoom_radial() -> str:
    """9:16 1080x1920 1.0s turbo radial zoom-blur vortex light tunnel on black (Screen + whip impact SFX)."""
    w, h, dur = 1080, 1920, 1.0
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rw / 2.0)
    yn = (yy - rh / 2.0) / (rw / 2.0)
    rad = np.sqrt(xn * xn + yn * yn)
    ang = np.arctan2(yn, xn)

    out = TRANS_DIR / "trans_43_极速径向甩镜旋转模糊_WhipZoomRadial_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                env = math.sin(math.pi * t) ** 0.72
                peak = math.exp(-((t - 0.50) / 0.14) ** 2)
                twist = ang + rad * (0.45 * math.sin(math.pi * t)) + t * 5.2
                streaks = (
                    0.55 * (0.5 + 0.5 * np.sin(twist * 18.0)) ** 3.2
                    + 0.45 * (0.5 + 0.5 * np.cos(twist * 31.0 - t * 9.0)) ** 4.2
                ) * np.exp(-rad * 0.25)
                ring = np.exp(-(((rad - (0.15 + 2.4 * t)) / 0.45) ** 2))
                core = np.exp(-((rad / (0.35 + 1.10 * peak)) ** 2)) * peak
                r = (streaks * (0.65 + 0.65 * ring) * 0.85) * env + core * 1.00
                g = (streaks * (0.65 + 0.65 * ring) * 1.02) * env + core * 0.96
                b = (streaks * (0.65 + 0.65 * ring) * 1.25) * env + core * 0.92
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "whoosh_impact", 4303, render)


def build_trans_44_neon_wireframe_scan() -> str:
    """16:9 1920x1080 1.2s neon wireframe perspective scan wave sweeping across black (Screen + sci-fi SFX)."""
    w, h, dur = 1920, 1080, 1.2
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    # Diagonal isometric wireframe triangle lattice
    u1 = np.abs(np.sin((xn * 12.0 + yn * 6.0) * math.pi))
    u2 = np.abs(np.sin((xn * 12.0 - yn * 6.0) * math.pi))
    u3 = np.abs(np.sin((yn * 12.0) * math.pi))
    wire = np.maximum(np.exp(-((u1 / 0.08) ** 2)), np.maximum(np.exp(-((u2 / 0.08) ** 2)), np.exp(-((u3 / 0.08) ** 2))))

    out = TRANS_DIR / "trans_44_霓虹线框扫描推进擦除_NeonWireframeScan_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.72
                front = -0.18 + 1.36 * p
                d = np.abs((xn * 0.85 + yn * 0.15) - front)
                beam = np.exp(-((d / 0.028) ** 2))
                halo = np.exp(-((d / 0.18) ** 2))
                w_lit = wire * (0.22 + 1.25 * halo)
                r = (beam * 1.05 + w_lit * 0.92 * np.clip(xn, 0.15, 1.0)) * env
                g = (beam * 1.00 + w_lit * 0.88 * (1.0 - 0.55 * xn)) * env
                b = (beam * 1.15 + w_lit * 1.18) * env
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "sci_fi_scan", 4404, render)


def build_trans_45_gold_dust_sweep_9x16() -> str:
    """9:16 1080x1920 1.3s vertical golden stardust cyclone sweeping upward on black (Screen + shimmer SFX)."""
    w, h, dur = 1080, 1920, 1.3
    rng = np.random.default_rng(4505)
    n_p = 300
    px_base = rng.uniform(40.0, w - 40.0, n_p)
    py_off = rng.normal(0.0, 320.0, n_p)
    swirl_a = rng.uniform(55.0, 210.0, n_p)
    swirl_f = rng.uniform(3.5, 9.0, n_p)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_p)
    rad = rng.choice([2.5, 4.5, 7.5, 12.0, 19.0], size=n_p, p=[0.35, 0.30, 0.19, 0.11, 0.05])
    warm = rng.uniform(0.0, 1.0, n_p)

    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    gyn = gy / gh
    g_fbm = make_tileable_fbm(gw, gh, seed=455)

    out = TRANS_DIR / "trans_45_竖屏鎏金粒子星尘横扫_GoldDustSweep_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                proc.stdin.write(black)
                continue
            p = ease_in_out_cubic(t)
            env = math.sin(math.pi * t) ** 0.72
            front_y = h + 320.0 - (h + 640.0) * p
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            for k in range(n_p):
                py = front_y + py_off[k]
                if py < -40 or py > h + 40:
                    continue
                px = (px_base[k] + math.sin(t * swirl_f[k] + ph[k]) * swirl_a[k]) % w
                r = float(rad[k])
                alp = int(np.clip(255.0 * env * (0.55 + 0.45 * math.sin(t * 16.0 + ph[k])), 0, 255))
                cg = int(162 + 82 * warm[k])
                cb = int(38 + 135 * (warm[k] ** 2))
                d.ellipse((px - r, py - r, px + r, py + r), fill=(255, cg, cb, alp))
                if r <= 8.0:
                    d.line((px, py, px - r * 1.4, py + r * 7.0), fill=(255, cg, cb, int(alp * 0.60)), width=max(1, int(r * 0.55)))

            base_bytes = add_pil_bloom(img, radius=9.5, gain=0.86, scale=4)
            arr = np.frombuffer(base_bytes, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            fn = front_y / h
            cloud = np.exp(-(((gyn - fn) / 0.22) ** 2)) * (0.45 + 0.85 * np.roll(g_fbm, int(-t * gh * 1.5), axis=0)) * env
            glow = np.stack([cloud * 1.12, cloud * 0.76, cloud * 0.24], axis=-1)
            glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())

    return _run_transition_with_sfx(out, w, h, dur, "shimmer_wind", 4505, render)


def build_trans_46_film_burn_sprocket_9x16() -> str:
    """9:16 1080x1920 1.2s vertical 35mm sprocket roll + warm amber film emulsion burn on black (Screen + film burn SFX)."""
    w, h, dur = 1080, 1920, 1.2
    gw, gh = w // 4, h // 4
    g_fbm = make_tileable_fbm(gw, gh, seed=466)

    out = TRANS_DIR / "trans_46_竖屏胶片灼烧齿孔滚过_FilmBurnSprocket_9x16_60fps.mp4"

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

            # Left & right vertical film margin strips + rapidly rolling sprocket holes
            d.rectangle((0, 0, 108, h), fill=(195, 86, 22, int(115 * env)))
            d.rectangle((w - 108, 0, w, h), fill=(195, 86, 22, int(115 * env)))
            pitch = 148.0
            scroll = (p * 2600.0) % pitch
            for k in range(-2, 16):
                hy = int(k * pitch + scroll)
                if -60 <= hy <= h + 60:
                    for hx in (22, w - 22 - 62):
                        d.rounded_rectangle((hx, hy, hx + 62, hy + 46), radius=9, fill=(255, 230, 178, int(250 * env)))

            # Horizontal glowing cinema gate divider rolling rapidly down frame
            fy = int(-180 + (h + 360) * p)
            d.rectangle((108, fy - 42, w - 108, fy + 42), fill=(255, 138, 42, int(150 * env)))
            d.rectangle((108, fy - 10, w - 108, fy + 10), fill=(255, 248, 226, int(248 * env)))

            base_bytes = add_pil_bloom(img, radius=10.0, gain=0.82, scale=4)
            # Organic warm crimson-orange emulsion burn glow across center aperture
            arr = np.frombuffer(base_bytes, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
            tex = np.roll(g_fbm, int(t * gh * 2.0), axis=0)
            burn = (0.45 + 0.75 * tex) * peak
            glow = np.stack([np.clip(burn * 1.45, 0, 1), np.clip((burn - 0.15) * 1.1, 0, 1), np.clip((burn - 0.45) * 1.0, 0, 1)], axis=-1)
            glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
            proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())

    return _run_transition_with_sfx(out, w, h, dur, "film_burn", 4606, render)


def build_trans_47_water_ripple_dissolve_9x16() -> str:
    """9:16 1080x1920 1.4s dual-source liquid ripple dissolve Luma Matte + water SFX."""
    w, h, dur = 1080, 1920, 1.4
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rw / 2.0)
    yn = (yy - rh / 2.0) / (rw / 2.0)
    r1 = np.sqrt((xn + 0.28) ** 2 + (yn + 0.42) ** 2)
    r2 = np.sqrt((xn - 0.28) ** 2 + (yn - 0.42) ** 2)
    r_min = np.minimum(r1, r2)
    fbm = make_tileable_fbm(rw, rh, seed=477)

    out = TRANS_DIR / "trans_47_竖屏液态水波荡漾溶解遮罩_WaterRippleDissolve_LumaMatte_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                rip = 0.14 * np.sin(r1 * 16.0 - t * 14.0) + 0.14 * np.sin(r2 * 16.0 - t * 14.0)
                dist = r_min + rip * (1.0 - 0.5 * t) + (fbm - 0.5) * 0.28
                cur = -0.15 + 2.85 * t
                val = 1.0 - smoothstep(cur - 0.08, cur + 0.08, dist)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "water_ripple", 4707, render)


def build_trans_48_origami_diamond_fold() -> str:
    """16:9 1920x1080 1.2s geometric origami triangular facet fold Luma Matte + paper fold SFX."""
    w, h, dur = 1920, 1080, 1.2
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    cell = 80.0
    ix = np.floor(xx / cell)
    iy = np.floor(yy / cell)
    lx = (xx % cell) / cell
    ly = (yy % cell) / cell
    # Alternate diagonal split to form folded origami diamond triangles
    parity = ((ix + iy) % 2) == 0
    diag = np.where(parity, lx + ly, (1.0 - lx) + ly)
    tri_id = (diag >= 1.0).astype(np.float32)
    fold_dist = np.abs(diag - 1.0)  # Distance from origami fold crease
    order = (ix / (rw / cell)) * 0.45 + (iy / (rh / cell)) * 0.22 + tri_id * 0.16

    out = TRANS_DIR / "trans_48_几何折纸菱形折叠遮罩_OrigamiDiamondFold_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                local = np.clip(t * 1.95 - order, 0.0, 1.0)
                local = local * local * (3.0 - 2.0 * local)
                val = 1.0 - smoothstep(local - 0.04, local + 0.04, fold_dist)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "paper_fold", 4808, render)


def build_trans_49_crt_poweroff_9x16() -> str:
    """9:16 1080x1920 1.0s vertical retro CRT horizontal line collapse & pinpoint spark on black (Screen + CRT zap SFX)."""
    w, h, dur = 1080, 1920, 1.0
    rw, rh = 360, 640
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rw / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)

    out = TRANS_DIR / "trans_49_竖屏CRT关机水平白线闪断_CRTPowerOffSnap_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                if t < 0.50:
                    p = ease_in_out_cubic(t / 0.50)
                    hy = max(0.010, 1.0 - 0.990 * p)
                    glow = np.exp(-((yn / hy) ** 4)) * np.exp(-((xn / 1.0) ** 8)) * (0.52 + 0.55 * p)
                else:
                    p = ease_in_out_cubic((t - 0.50) / 0.50)
                    hx = max(0.018, 1.0 - 0.982 * p)
                    hy = 0.010 + 0.030 * (1.0 - p)
                    glow = np.exp(-((yn / hy) ** 2)) * np.exp(-((xn / hx) ** 4)) * (1.0 - 0.85 * p)
                    dot = np.exp(-((xn / 0.08) ** 2 + (yn / 0.05) ** 2)) * math.sin(math.pi * p) * 1.25
                    glow = np.maximum(glow, dot)
                rgb = np.stack([glow * 0.90, glow * 0.98, glow * 1.12], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "crt_zap", 4909, render)


def build_trans_50_prism_chromatic_slice() -> str:
    """16:9 1920x1080 1.1s diagonal RGB prism chromatic blades slicing frame on black (Screen + shimmer SFX)."""
    w, h, dur = 1920, 1080, 1.1
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    diag = xn * 0.82 - yn * 0.35

    out = TRANS_DIR / "trans_50_棱镜色散光刃切片转场_PrismChromaticSlice_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.72
                r = np.zeros((rh, rw), dtype=np.float32)
                g = np.zeros((rh, rw), dtype=np.float32)
                b = np.zeros((rh, rw), dtype=np.float32)
                # 3 staggered racing diagonal prismatic blades with wide chromatic RGB split
                for b_off, amp in [(-0.20, 0.85), (0.0, 1.20), (0.20, 0.85)]:
                    pos = -0.55 + 1.85 * p + b_off
                    r += np.exp(-(((diag - (pos + 0.065)) / 0.068) ** 2)) * amp
                    g += np.exp(-(((diag - pos) / 0.060) ** 2)) * amp
                    b += np.exp(-(((diag - (pos - 0.065)) / 0.068) ** 2)) * amp
                peak = math.exp(-((t - 0.50) / 0.11) ** 2)
                core = np.exp(-(((diag - 0.25) / 0.55) ** 2)) * peak * 0.72
                rgb = np.stack([r * env + core, g * env + core, b * env + core], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "shimmer_wind", 5010, render)


def build_trans_51_volumetric_smoke_wipe() -> str:
    """16:9 1920x1080 1.4s layered volumetric billowing smoke wipe Luma Matte + deep smoke swell SFX."""
    w, h, dur = 1920, 1080, 1.4
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh
    fbm1 = make_tileable_fbm(rw, rh, seed=511)
    fbm2 = make_tileable_fbm(rw, rh, seed=512)
    fbm3 = make_tileable_fbm(rw, rh, seed=513)

    out = TRANS_DIR / "trans_51_体积云烟翻涌推进遮罩_VolumetricSmokeWipe_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                # 3 advecting smoke octaves create genuinely rolling volumetric cloud depth
                s1 = np.roll(fbm1, int(t * 70), axis=1)
                s2 = np.roll(fbm2, int(-t * 45), axis=0)
                smoke = (1.0 - xn) * 0.48 + yn * 0.12 + s1 * 0.26 + s2 * 0.20 + fbm3 * 0.14
                th = -0.18 + 1.56 * t
                val = 1.0 - smoothstep(th - 0.18, th + 0.18, smoke)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "smoke_swell", 5111, render)


def build_trans_52_lightning_bolt_flash() -> str:
    """9:16 1080x1920 1.0s branching vertical lightning bolt flash on black (Screen + thunderbolt SFX)."""
    w, h, dur = 1080, 1920, 1.0
    gw, gh = w // 4, h // 4
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    g_rad = np.sqrt(((gx - gw / 2.0) / (gw / 2.0)) ** 2 + ((gy - gh / 2.0) / (gh / 2.0)) ** 2)

    out = TRANS_DIR / "trans_52_高能分形闪电劈落闪白_LightningBoltFlash_9x16_60fps.mp4"

    def draw_jag(d: ImageDraw.ImageDraw, x0: float, y0: float, x1: float, y1: float, rng: np.random.Generator, wid: int, alp: int, depth: int = 0) -> None:
        segs = 16 if depth == 0 else 8
        pts = [(x0, y0)]
        for s in range(1, segs):
            f = s / segs
            jit = (1.0 - abs(f - 0.5) * 1.3) * (120.0 if depth == 0 else 48.0)
            px = x0 + (x1 - x0) * f + float(rng.uniform(-jit, jit))
            py = y0 + (y1 - y0) * f
            pts.append((px, py))
            if depth == 0 and s in (4, 8, 12) and rng.random() > 0.2:
                draw_jag(d, px, py, px + float(rng.uniform(-340, 340)), py + float(rng.uniform(220, 520)), rng, max(3, wid // 2), alp, depth=1)
        pts.append((x1, y1))
        d.line(pts, fill=(75, 165, 255, int(alp * 0.78)), width=wid * 3, joint="curve")
        d.line(pts, fill=(215, 242, 255, alp), width=wid, joint="curve")
        d.line(pts, fill=(255, 255, 255, alp), width=max(2, wid // 2), joint="curve")

    def render(proc: subprocess.Popen, frames: int) -> None:
        black = bytes(w * h * 3)
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                proc.stdin.write(black)
                continue
            env = math.sin(math.pi * t) ** 0.65
            peak = math.exp(-((t - 0.48) / 0.12) ** 2)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            rng = np.random.default_rng(52000 + i // 3)
            alp = int(np.clip(255 * env, 0, 255))
            draw_jag(d, w * 0.46, 0, w * 0.54, h, rng, wid=10, alp=alp)
            if peak > 0.25:
                draw_jag(d, w * 0.68, 0, w * 0.30, h, rng, wid=6, alp=int(alp * 0.8))

            base_bytes = add_pil_bloom(img, radius=12.0, gain=0.92, scale=4)
            if peak > 0.02:
                arr = np.frombuffer(base_bytes, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)
                fl = np.exp(-((g_rad / (0.65 + 1.20 * peak)) ** 2)) * peak
                glow = np.stack([fl * 0.82, fl * 0.94, fl * 1.10], axis=-1)
                glow_up = np.asarray(Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8), mode="RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
                proc.stdin.write(np.clip(arr + glow_up, 0, 255).astype(np.uint8).tobytes())
            else:
                proc.stdin.write(base_bytes)

    return _run_transition_with_sfx(out, w, h, dur, "thunder_flash", 5212, render)


def build_trans_53_slide_projector_shutter() -> str:
    """16:9 1920x1080 1.1s vintage slide projector dual-carriage shutter Luma Matte + mechanical clack SFX."""
    w, h, dur = 1920, 1080, 1.1
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = TRANS_DIR / "trans_53_复古幻灯片机械快门遮罩_SlideProjectorShutter_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                # Mechanical slide advances smoothly right->left with rounded-corner slide gate frame
                p = ease_in_out_cubic(t)
                slide_x = xn - (1.0 - p * 1.16)
                # Rounded slide edge curve along Y
                corner_bow = 0.06 * ((np.abs(yn - 0.5) * 2.0) ** 4)
                val = smoothstep(-0.02, 0.02, slide_x - corner_bow)
                # Subtle brief shutter-blade blink near 0.25 for vintage projector cadence
                blink = 1.0 - 0.35 * math.exp(-((t - 0.28) / 0.04) ** 2)
                val = np.clip(val * blink, 0.0, 1.0)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "slide_shutter", 5313, render)


def build_trans_54_sonar_radar_wipe() -> str:
    """16:9 1920x1080 1.3s concentric sonar radar clock+ring reveal Luma Matte + sonar ping SFX."""
    w, h, dur = 1920, 1080, 1.3
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    rad = np.sqrt(xn * xn + yn * yn) / 2.10
    clock = ((np.arctan2(yn, xn) + math.pi / 2.0) % (2.0 * math.pi)) / (2.0 * math.pi)
    sonar_map = clock * 0.62 + rad * 0.38

    out = TRANS_DIR / "trans_54_声呐雷达环形扩散遮罩_SonarRadarWipe_LumaMatte_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = ease_in_out_cubic(i / (frames - 1))
            if i <= 1:
                val = np.zeros((rh, rw), dtype=np.float32)
            elif i >= frames - 2:
                val = np.ones((rh, rw), dtype=np.float32)
            else:
                th = -0.06 + 1.18 * t
                val = 1.0 - smoothstep(th - 0.045, th + 0.045, sonar_map)
            proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    return _run_transition_with_sfx(out, w, h, dur, "sonar_ping", 5414, render)


def build_trans_55_aurora_ribbon_sweep() -> str:
    """16:9 1920x1080 1.4s emerald-cyan-violet aurora borealis ribbon sweep on black (Screen + aurora SFX)."""
    w, h, dur = 1920, 1080, 1.4
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = TRANS_DIR / "trans_55_极光丝带流光扫屏转场_AuroraRibbonSweep_16x9_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                rgb = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                p = ease_in_out_cubic(t)
                env = math.sin(math.pi * t) ** 0.78
                peak = math.exp(-((t - 0.50) / 0.16) ** 2)
                front = -0.25 + 1.50 * p
                wave = 0.12 * np.sin(yn * 7.5 + t * 8.0) + 0.06 * np.cos(yn * 13.0 - t * 11.0)
                d = (xn + wave) - front
                curt1 = np.exp(-((d / 0.16) ** 2))
                curt2 = np.exp(-(((d - 0.14) / 0.18) ** 2))
                rays = 0.62 + 0.38 * (0.5 + 0.5 * np.sin(yn * 38.0 + t * 14.0)) ** 1.6
                r = (curt1 * 0.18 + curt2 * 0.85) * rays * env + peak * 0.42 * np.exp(-((d / 0.55) ** 2))
                g = (curt1 * 1.15 + curt2 * 0.52) * rays * env + peak * 0.62 * np.exp(-((d / 0.55) ** 2))
                b = (curt1 * 0.85 + curt2 * 1.25) * rays * env + peak * 0.68 * np.exp(-((d / 0.55) ** 2))
                rgb = np.stack([r, g, b], axis=-1)
            proc.stdin.write(upscale_rgb(rgb, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "aurora_sweep", 5515, render)


def build_trans_56_vhs_glitch_tear_9x16() -> str:
    """9:16 1080x1920 1.1s vertical analog VHS horizontal tracking tear & static burst on black (Screen + VHS SFX)."""
    w, h, dur = 1080, 1920, 1.1
    rw, rh = 360, 640
    rng = np.random.default_rng(5616)
    scan = (np.arange(rh) % 3 == 0).astype(np.float32)[:, None, None]

    out = TRANS_DIR / "trans_56_复古VHS磁带故障撕裂_VHSGlitchTear_9x16_60fps.mp4"

    def render(proc: subprocess.Popen, frames: int) -> None:
        for i in range(frames):
            t = i / (frames - 1)
            if i <= 1 or i >= frames - 2:
                frame = np.zeros((rh, rw, 3), dtype=np.float32)
            else:
                env = math.sin(math.pi * t) ** 0.72
                peak = math.exp(-((t - 0.50) / 0.13) ** 2)
                # Coarse horizontal analog snow bands
                snow = np.repeat(rng.uniform(0.0, 1.0, (rh, rw // 10)).astype(np.float32), 10, axis=1)
                frame = np.zeros((rh, rw, 3), dtype=np.float32)
                n_bands = int(8 + 22 * env)
                for _ in range(n_bands):
                    y0 = int(rng.integers(0, rh - 12))
                    bh = int(rng.integers(8, max(16, int(52 * env))))
                    y1 = min(rh, y0 + bh)
                    strip = (snow[y0:y1] > 0.35).astype(np.float32) * snow[y0:y1] * env
                    frame[y0:y1, :, 0] = np.maximum(frame[y0:y1, :, 0], np.roll(strip, 12, axis=1) * 1.05)
                    frame[y0:y1, :, 1] = np.maximum(frame[y0:y1, :, 1], strip * 0.95)
                    frame[y0:y1, :, 2] = np.maximum(frame[y0:y1, :, 2], np.roll(strip, -12, axis=1) * 1.12)
                # Midpoint full tracking white snow flash
                frame += snow[:, :, None] * peak * 0.85
                frame *= 1.0 - 0.25 * scan
            proc.stdin.write(upscale_rgb(frame, w, h))

    return _run_transition_with_sfx(out, w, h, dur, "vhs_tear", 5616, render)


# ==================== 16 NEW 60fps VFX ANIMATIONS (anim_41..anim_56 + 4 VP9 Alpha WebMs) ====================


def build_anim_41_speed_lines_16x9() -> str:
    """16:9 1920x1080 4s widescreen anime impact radial speed lines on pure black (Screen)."""
    w, h, fps, dur = 1920, 1080, 60, 4.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0

    out = ANIM_DIR / "anim_41_横屏热血动漫冲击速度线_SpeedLines_16x9_4s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)
    cached = b""
    for i in range(frames):
        if i % 3 == 0:
            rng = np.random.default_rng(41000 + i // 3)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img)
            for k in range(130):
                ang = 2.0 * math.pi * k / 130.0 + float(rng.uniform(-0.022, 0.022))
                r_in = float(rng.uniform(340, 560))
                r_out = 1280.0
                hw = float(rng.uniform(0.004, 0.014))
                p0 = (cx + math.cos(ang) * r_in * 1.35, cy + math.sin(ang) * r_in)
                p1 = (cx + math.cos(ang - hw) * r_out * 1.35, cy + math.sin(ang - hw) * r_out)
                p2 = (cx + math.cos(ang + hw) * r_out * 1.35, cy + math.sin(ang + hw) * r_out)
                v = int(rng.integers(195, 255))
                d.polygon([p0, p1, p2], fill=(v, v, v))
            cached = np.asarray(img, dtype=np.uint8).tobytes()
        proc.stdin.write(cached)
    close_ffmpeg(proc, out)
    return out.name


def build_anim_42_cherry_blossoms_alpha() -> str:
    """16:9 1920x1080 5s tumbling pink sakura petals (Screen MP4 + true VP9 Alpha WebM companion #1)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(4242)

    wrap_w, wrap_h = w + 180.0, h + 180.0
    n_p = 74
    x0 = rng.uniform(0.0, wrap_w, n_p)
    y0 = rng.uniform(0.0, wrap_h, n_p)
    vx_cyc = rng.choice([-1, -2], size=n_p, p=[0.65, 0.35])
    vy_cyc = rng.choice([1, 2], size=n_p, p=[0.68, 0.32])
    sway = rng.uniform(35.0, 110.0, n_p)
    sway_c = rng.choice([1, 2], size=n_p)
    spin_c = rng.choice([-2, -1, 1, 2], size=n_p)
    tumb_c = rng.choice([1, 2, 3], size=n_p)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_p)
    sz = rng.uniform(14.0, 34.0, n_p)
    pal = [(255, 198, 220), (255, 168, 202), (255, 224, 236), (252, 146, 188)]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_p)]

    out_mp4 = ANIM_DIR / "anim_42_横屏唯美樱花花瓣飘舞_CherryBlossoms_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_42_横屏唯美樱花花瓣飘舞_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    # Authentic notched sakura petal silhouette
    petal_local = [(-1.0, 0.0), (-0.45, -0.52), (0.35, -0.58), (0.98, -0.22), (0.72, 0.0), (0.98, 0.22), (0.35, 0.58), (-0.45, 0.52)]

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        for k in range(n_p):
            px = (x0[k] + vx_cyc[k] * wrap_w * u + math.sin(2.0 * math.pi * sway_c[k] * u + ph[k]) * sway[k]) % wrap_w - 90.0
            py = (y0[k] + vy_cyc[k] * wrap_h * u) % wrap_h - 90.0
            ang = 2.0 * math.pi * spin_c[k] * u + ph[k]
            ca, sa = math.cos(ang), math.sin(ang)
            pitch = 0.35 + 0.65 * abs(math.cos(2.0 * math.pi * tumb_c[k] * u + ph[k]))
            s = float(sz[k])
            pts = [(px + lx * s * ca - ly * s * pitch * sa, py + lx * s * sa + ly * s * pitch * ca) for lx, ly in petal_local]
            cr, cg, cb = cols[k]
            d.polygon(pts, fill=(cr, cg, cb, 238), outline=(255, 240, 246, 245))

        webm_b, mp4_b = add_rgba_bloom(rgba, radius=6.0, gain=0.45, scale=4)
        proc_webm.stdin.write(webm_b)
        proc_mp4.stdin.write(mp4_b)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_43_ember_tornado() -> str:
    """9:16 1080x1920 5s swirling 3D helical fire-ember tornado vortex on black (Screen, seamless loop)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    rng = np.random.default_rng(4343)

    n_e = 175
    y_norm0 = rng.uniform(0.0, 1.0, n_e).astype(np.float32)
    vy_cyc = rng.choice([1, 2], size=n_e, p=[0.62, 0.38]).astype(np.float32)
    ang0 = rng.uniform(0.0, 2.0 * math.pi, n_e).astype(np.float32)
    spin_cyc = rng.choice([2, 3, 4], size=n_e).astype(np.float32)
    r_jit = rng.uniform(0.55, 1.35, n_e).astype(np.float32)
    rad = rng.choice([1.6, 2.6, 4.2, 7.2], size=n_e, p=[0.42, 0.32, 0.18, 0.08]).astype(np.float32)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_e).astype(np.float32)

    out = ANIM_DIR / "anim_43_炽焰火星龙卷风暴叠加_EmberTornado_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)
    yy_f, xx_f = np.mgrid[0:rh, 0:rw].astype(np.float32)
    yn_f = 1.0 - yy_f / rh  # 0 at bottom, 1 at top
    fbm_f = make_tileable_fbm(rw, rh, seed=433)

    for i in range(frames):
        u = i / frames
        # Soft glowing swirling orange-gold tornado funnel wisp core
        center_x = rw * 0.5 + np.sin(2.0 * math.pi * u + yn_f * 5.0) * 20.0
        half_w = 30.0 + 135.0 * (yn_f ** 1.1)
        funnel_env = np.exp(-(((xx_f - center_x) / half_w) ** 2)) * np.sin(math.pi * yn_f)
        tex = np.roll(np.roll(fbm_f, int(-u * rh * 2), axis=0), int(u * rw * 2), axis=1)
        wisp = funnel_env * np.clip((tex - 0.30) * 1.65, 0.0, 1.0) * 0.52
        canvas = np.stack([wisp * 1.25, wisp * 0.44, wisp * 0.08], axis=-1)

        for k in range(n_e):
            # Climb from bottom (life=0) to top (life=1) in widening helical funnel
            life = (y_norm0[k] + vy_cyc[k] * u) % 1.0
            py = rh * (1.0 - life)
            funnel_r = (26.0 + 132.0 * (life ** 1.1)) * r_jit[k]
            ang = ang0[k] + 2.0 * math.pi * spin_cyc[k] * u + life * 7.5
            px = rw * 0.5 + math.cos(ang) * funnel_r + math.sin(2.0 * math.pi * u + life * 4.0) * 18.0
            depth = 0.5 + 0.5 * math.sin(ang)  # Front of helix brighter & larger
            r = float(rad[k]) * (0.85 + 0.70 * depth)
            fade = math.sin(math.pi * life) * (0.55 + 0.45 * depth)
            flick = 0.65 + 0.35 * math.sin(10.0 * math.pi * u + ph[k])
            amp = fade * flick * 1.55
            pad = int(r * 2.8) + 2
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            d2 = ((gx - px) ** 2 + (gy - py) ** 2) / (r * r)
            gval = np.exp(-d2 * 1.45) * amp
            col = np.array([1.32, 0.58 + 0.28 * depth, 0.12 + 0.16 * depth], dtype=np.float32)
            canvas[iy0:iy1, ix0:ix1] += gval[:, :, None] * col

        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_44_holo_hud_scanner_alpha() -> str:
    """16:9 1920x1080 5s holographic circular HUD scanner (Screen MP4 + true VP9 Alpha WebM companion #2, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0

    out_mp4 = ANIM_DIR / "anim_44_科技全息环形雷达扫描仪_HoloHUDScanner_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_44_科技全息环形雷达扫描仪_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        a_cw = u * 360.0
        a_ccw = -u * 360.0
        pulse = 0.85 + 0.15 * math.sin(4.0 * math.pi * u)

        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")

        # Concentric glowing tech rings
        for rad, wid, alp in [(430, 3, 180), (350, 2, 130), (255, 4, 215), (150, 3, 195)]:
            d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=(0, 232, 255, int(alp * pulse)), width=wid)

        # Counter-rotating segmented orbital scanner arcs
        for s_off in (0, 90, 180, 270):
            d.arc((cx - 465, cy - 465, cx + 465, cy + 465), start=a_cw + s_off, end=a_cw + s_off + 54, fill=(38, 245, 255, 235), width=8)
        for s_off in (30, 150, 270):
            d.arc((cx - 310, cy - 310, cx + 310, cy + 310), start=a_ccw * 2.0 + s_off, end=a_ccw * 2.0 + s_off + 68, fill=(135, 92, 255, 220), width=6)

        # 60 precision radial tick marks (pure geometry, ZERO digits/text)
        for k in range(60):
            ang = math.radians(k * 6.0 + a_cw * 0.5)
            r0 = 365 if k % 5 == 0 else 376
            d.line(
                (cx + math.cos(ang) * r0, cy + math.sin(ang) * r0, cx + math.cos(ang) * 396, cy + math.sin(ang) * 396),
                fill=(130, 248, 255, 225 if k % 5 == 0 else 120),
                width=3 if k % 5 == 0 else 2,
            )

        # Sweeping holographic scanner beam wedge
        sweep = (u * 720.0 - 90.0) % 360.0
        for s_idx in range(10):
            frac = 1.0 - s_idx / 10.0
            d.pieslice((cx - 426, cy - 426, cx + 426, cy + 426), start=sweep - (s_idx + 1) * 4.5, end=sweep - s_idx * 4.5, fill=(0, 240, 255, int(62 * (frac ** 1.7))))
        sr = math.radians(sweep)
        d.line((cx, cy, cx + math.cos(sr) * 430, cy + math.sin(sr) * 430), fill=(225, 255, 255, 255), width=4)

        # Corner lock chevrons flanking scanner (pure geometry)
        for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            bx, by = cx + sx * 540, cy + sy * 360
            d.line((bx, by, bx - sx * 55, by), fill=(0, 242, 255, 220), width=4)
            d.line((bx, by, bx, by - sy * 55), fill=(0, 242, 255, 220), width=4)

        # Center target crosshair dot
        d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=(235, 255, 255, 250))

        webm_b, mp4_b = add_rgba_bloom(rgba, radius=9.0, gain=0.78, scale=4)
        proc_webm.stdin.write(webm_b)
        proc_mp4.stdin.write(mp4_b)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_45_golden_confetti_alpha() -> str:
    """9:16 1080x1920 5s tumbling metallic golden confetti ribbons (Screen MP4 + true VP9 Alpha WebM companion #3)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(4545)

    wrap_w, wrap_h = w + 160.0, h + 160.0
    n_c = 115
    x0 = rng.uniform(0.0, wrap_w, n_c)
    y0 = rng.uniform(0.0, wrap_h, n_c)
    vy_cyc = rng.choice([1, 2], size=n_c, p=[0.52, 0.48])
    sway = rng.uniform(28.0, 95.0, n_c)
    sway_c = rng.choice([1, 2, 3], size=n_c)
    spin_c = rng.choice([-3, -2, -1, 1, 2, 3], size=n_c)
    flip_c = rng.choice([2, 3, 4], size=n_c)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_c)
    cw = rng.uniform(14.0, 32.0, n_c)
    ch = rng.uniform(7.0, 16.0, n_c)
    pal = [
        (255, 214, 72),   # Pure gold
        (255, 240, 165),  # Champagne glint
        (238, 166, 42),   # Deep amber gold
        (255, 186, 138),  # Rose gold
        (255, 250, 224),  # Specular white-gold
    ]
    cols = [pal[int(c)] for c in rng.integers(0, len(pal), n_c)]

    out_mp4 = ANIM_DIR / "anim_45_鎏金庆典彩带金箔飘落_GoldenConfetti_9x16_5s.mp4"
    out_webm = ANIM_DIR / "anim_45_鎏金庆典彩带金箔飘落_透明通道_9x16_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    for i in range(frames):
        u = i / frames
        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")
        for k in range(n_c):
            px = (x0[k] + math.sin(2.0 * math.pi * sway_c[k] * u + ph[k]) * sway[k]) % wrap_w - 80.0
            py = (y0[k] + vy_cyc[k] * wrap_h * u) % wrap_h - 80.0
            ang = 2.0 * math.pi * spin_c[k] * u + ph[k]
            ca, sa = math.cos(ang), math.sin(ang)
            flip = math.cos(2.0 * math.pi * flip_c[k] * u + ph[k])
            # Specular flash when confetti face catches light head-on
            shine = abs(flip) ** 0.5
            hw = cw[k] * 0.5
            hh = max(2.2, ch[k] * 0.5 * abs(flip))
            rect = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
            pts = [(px + lx * ca - ly * sa, py + lx * sa + ly * ca) for lx, ly in rect]
            cr, cg, cb = cols[k]
            r = min(255, int(cr + (255 - cr) * 0.45 * (shine ** 3)))
            g = min(255, int(cg + (255 - cg) * 0.45 * (shine ** 3)))
            b = min(255, int(cb + (255 - cb) * 0.45 * (shine ** 3)))
            d.polygon(pts, fill=(r, g, b, 245))

        webm_b, mp4_b = add_rgba_bloom(rgba, radius=7.0, gain=0.62, scale=4)
        proc_webm.stdin.write(webm_b)
        proc_mp4.stdin.write(mp4_b)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_46_ink_splatter_reveal() -> str:
    """16:9 1920x1080 5s dramatic organic ink-splatter droplets blossoming across pure black (Screen/Luma Matte)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(4646)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rh / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    fbm = make_tileable_fbm(rw, rh, seed=464)

    # 9 staggered organic ink drop centers + splatter spray dots
    drops = [
        (0.0, 0.0, 0.00, 0.95),
        (-0.72, -0.32, 0.14, 0.72),
        (0.68, 0.28, 0.22, 0.78),
        (-0.52, 0.44, 0.34, 0.65),
        (0.58, -0.42, 0.42, 0.68),
        (-1.18, 0.06, 0.50, 0.62),
        (1.15, -0.05, 0.56, 0.66),
        (0.08, 0.68, 0.62, 0.58),
        (-0.12, -0.66, 0.66, 0.58),
    ]
    dist_fields = [np.sqrt((xn - dx) ** 2 + (yn - dy) ** 2) + (fbm - 0.5) * 0.48 for dx, dy, _, _ in drops]

    # Fine spray micro-splatters
    n_sp = 60
    spx = rng.uniform(-1.55, 1.55, n_sp)
    spy = rng.uniform(-0.88, 0.88, n_sp)
    spr = rng.uniform(0.015, 0.065, n_sp)
    spt = rng.uniform(0.06, 0.72, n_sp)
    spray_fields = [np.sqrt((xn - spx[k]) ** 2 + (yn - spy[k]) ** 2) for k in range(n_sp)]

    out = ANIM_DIR / "anim_46_水墨飞白泼墨扩散显影_InkSplatterReveal_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        t = i / (frames - 1)
        val = np.zeros((rh, rw), dtype=np.float32)
        for (_, _, t0, max_r), df in zip(drops, dist_fields):
            if t > t0:
                p = ease_in_out_cubic(min(1.0, (t - t0) / 0.42))
                r_cur = p * max_r * 1.45
                val = np.maximum(val, 1.0 - smoothstep(r_cur - 0.06, r_cur + 0.06, df))
        for k in range(n_sp):
            if t > spt[k]:
                p = min(1.0, (t - spt[k]) / 0.08)
                r_cur = spr[k] * p
                val = np.maximum(val, 1.0 - smoothstep(r_cur - 0.012, r_cur + 0.012, spray_fields[k]))
        proc.stdin.write(upscale_rgb(np.repeat(val[:, :, None], 3, axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_47_blizzard_snow_16x9() -> str:
    """16:9 1920x1080 5s widescreen fierce sideways blizzard wind & seamless blowing mist on black (Screen)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(4747)

    mw, mh = 480, 270
    fbm_raw = make_tileable_fbm(mw // 3, mh, seed=479)
    tiled = np.tile(fbm_raw, (1, 3))
    up = np.asarray(Image.fromarray((tiled * 255).astype(np.uint8), mode="L").resize((mw * 3, mh), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0
    fbm_mist = up[:, mw : mw * 2]

    n_s = 320
    wrap_w, wrap_h = w + 260.0, h + 200.0
    x0 = rng.uniform(0.0, wrap_w, n_s)
    y0 = rng.uniform(0.0, wrap_h, n_s)
    vx_cyc = rng.choice([-3, -4, -5, -6], size=n_s)
    vy_cyc = rng.choice([1, 2], size=n_s, p=[0.65, 0.35])
    lengths = rng.uniform(32.0, 125.0, n_s)
    widths = rng.choice([2, 3, 5, 6], size=n_s, p=[0.42, 0.32, 0.18, 0.08])
    alphas = rng.integers(110, 245, n_s)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_s)

    out = ANIM_DIR / "anim_47_横屏暴风雪急雪漫天飞舞_BlizzardSnow_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        gust = 0.72 + 0.28 * math.sin(4.0 * math.pi * u)
        sx = int((-u * mw * 3) % mw)
        sy = int((u * mh) % mh)
        mist = np.clip((np.roll(np.roll(fbm_mist, sx, axis=1), sy, axis=0) - 0.42) * 1.40, 0.0, 1.0) * 0.42 * gust
        mist_u8 = np.clip(np.stack([mist * 0.80, mist * 0.92, mist * 1.08], axis=-1) * 255.0, 0, 255).astype(np.uint8)
        img = Image.fromarray(mist_u8, mode="RGB").resize((w, h), Image.Resampling.BILINEAR)
        d = ImageDraw.Draw(img, "RGBA")

        for k in range(n_s):
            px = (x0[k] + vx_cyc[k] * wrap_w * u) % wrap_w - 130.0
            py = (y0[k] + vy_cyc[k] * wrap_h * u + math.sin(4.0 * math.pi * u + ph[k]) * 20.0) % wrap_h - 100.0
            L = float(lengths[k]) * (0.85 + 0.30 * gust)
            dx, dy = -L * 0.95, L * 0.30
            a = int(min(255, alphas[k] * (0.85 + 0.22 * gust)))
            d.line((px, py, px + dx, py + dy), fill=(224, 242, 255, a), width=int(widths[k]))

        proc.stdin.write(add_pil_bloom(img, radius=6.0, gain=0.42, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_48_rain_on_window_16x9() -> str:
    """16:9 1920x1080 5s atmospheric raindrops & sliding water trails on glass windowpane on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(4848)

    n_st = 72
    sx = rng.uniform(50.0, w - 50.0, n_st)
    sy = rng.uniform(45.0, h - 45.0, n_st)
    sr = rng.uniform(9.0, 42.0, n_st)
    sph = rng.uniform(0.0, 2.0 * math.pi, n_st)

    n_sl = 22
    wrap_h = h + 180.0
    dx0 = rng.uniform(80.0, w - 80.0, n_sl)
    dy0 = rng.uniform(0.0, wrap_h, n_sl)
    dr = rng.uniform(14.0, 28.0, n_sl)
    dph = rng.uniform(0.0, 2.0 * math.pi, n_sl)

    out = ANIM_DIR / "anim_48_横屏雨夜车窗水珠折射反光_RainOnWindow_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    def draw_drop(d: ImageDraw.ImageDraw, px: float, py: float, r: float, sh: float, sy_s: float = 1.08) -> None:
        ry = r * sy_s
        d.ellipse((px - r, py - ry, px + r, py + ry), fill=(125, 195, 240, int(38 * sh)))
        d.arc((px - r, py - ry, px + r, py + ry), start=15, end=130, fill=(205, 242, 255, int(205 * sh)), width=max(2, int(r * 0.11)))
        d.arc((px - r, py - ry, px + r, py + ry), start=195, end=275, fill=(145, 212, 255, int(110 * sh)), width=max(1, int(r * 0.06)))
        hr = max(2.4, r * 0.23)
        d.ellipse((px - r * 0.34 - hr, py - ry * 0.34 - hr * 0.78, px - r * 0.34 + hr, py - ry * 0.34 + hr * 0.78), fill=(248, 253, 255, int(240 * sh)))

    for i in range(frames):
        u = i / frames
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(n_st):
            draw_drop(d, float(sx[k]), float(sy[k]), float(sr[k]), 0.65 + 0.35 * math.sin(2.0 * math.pi * u + sph[k]))
        for k in range(n_sl):
            py = (dy0[k] + wrap_h * u) % wrap_h - 90.0
            px = dx0[k] + math.sin(6.0 * math.pi * u + dph[k]) * 12.0
            r = float(dr[k])
            for t_idx in range(1, 7):
                ty = py - t_idx * 24.0
                tr = max(2.2, r * (0.35 - t_idx * 0.04))
                d.ellipse((px - tr, ty - tr, px + tr, ty + tr), fill=(180, 228, 255, max(20, 120 - t_idx * 16)))
            draw_drop(d, px, py, r, 1.0, sy_s=1.34)
        proc.stdin.write(add_pil_bloom(img, radius=7.0, gain=0.65, scale=4))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_49_underwater_caustics_9x16() -> str:
    """9:16 1080x1920 5s vertical shimmering underwater sunlight caustic web on black (Screen, seamless)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = xx / rw * 2.0 * math.pi * (rw / rh)
    yn = yy / rh * 2.0 * math.pi
    depth_fade = np.clip(1.08 - 0.50 * (yy / rh), 0.36, 1.0).astype(np.float32)

    out = ANIM_DIR / "anim_49_竖屏水下阳光焦散光网_UnderwaterCaustics_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    def caustic(x: np.ndarray, y: np.ndarray, ph: float) -> np.ndarray:
        wx = x + 0.55 * np.sin(y * 1.7 + ph) + 0.35 * np.cos(x * 1.3 - y * 1.1 - ph)
        wy = y + 0.55 * np.cos(x * 1.6 - ph) + 0.35 * np.sin(x * 1.1 + y * 1.5 + ph)
        v1 = np.sin(wx * 2.4 + wy * 1.2 + ph)
        v2 = np.sin(wx * 1.3 - wy * 2.5 - ph)
        v3 = np.sin(wx * 1.8 + wy * 2.1 - 2.0 * ph)
        c1 = 1.0 / (1.0 + (np.abs(v1 + v2) * 3.8) ** 2.2)
        c2 = 1.0 / (1.0 + (np.abs(v2 + v3) * 4.0) ** 2.2)
        return np.clip((c1 * 0.68 + c2 * 0.56) ** 1.35, 0.0, 1.0)

    for i in range(frames):
        ph = 2.0 * math.pi * (i / frames)
        cr = caustic(xn * 2.3 + 0.05, yn * 2.3 + 0.03, ph) * 0.72 + caustic(xn * 3.6, yn * 3.6, -ph) * 0.38
        cg = caustic(xn * 2.3, yn * 2.3, ph) * 0.88 + caustic(xn * 3.6, yn * 3.6, -ph) * 0.45
        cb = caustic(xn * 2.3 - 0.05, yn * 2.3 - 0.03, ph) * 0.96 + caustic(xn * 3.6, yn * 3.6, -ph) * 0.52
        rgb = np.stack(
            [
                np.clip(cr * 0.62 + (cg ** 2.2) * 0.55, 0, 1) * depth_fade,
                np.clip(cg * 0.92 + (cg ** 2.2) * 0.35, 0, 1) * depth_fade,
                np.clip(cb * 1.08 + (cg ** 2.2) * 0.25, 0, 1) * depth_fade,
            ],
            axis=-1,
        )
        proc.stdin.write(upscale_rgb(rgb, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_50_neon_laser_grid_pulse_9x16() -> str:
    """9:16 1080x1920 5s vertical dual ceiling+floor cyberpunk neon laser grid pulse on black (Screen, seamless)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 540, 960
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2.0) / (rw / 2.0)
    yn = (yy - rh / 2.0) / (rh / 2.0)
    ay = np.maximum(np.abs(yn), 1e-4)
    z = 1.0 / ay
    wx = xn * z * 0.65
    fog = smoothstep(0.04, 0.26, np.abs(yn))
    horiz = np.exp(-((yn / 0.015) ** 2))

    out = ANIM_DIR / "anim_50_竖屏赛博霓虹激光脉冲网格_NeonLaserGridPulse_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        z_s = z * 0.72 - u * 5.0
        gx = np.abs(np.sin(wx * math.pi))
        gz = np.abs(np.sin(z_s * math.pi))
        grid = np.maximum(np.exp(-((gx / 0.06) ** 2)), np.exp(-((gz / 0.07) ** 2))) * fog
        # Dual synchronized bass pulse wave traveling along ceiling & floor
        pulse_z = (1.0 - (u * 2.0 % 1.0)) * 16.0 + 1.2
        wave = np.exp(-(((z * 0.72 - pulse_z) / 0.85) ** 2)) * fog
        is_top = (yn < 0).astype(np.float32)
        r = grid * (0.20 + 0.82 * is_top) + wave * 1.15 + horiz * 0.95
        g = grid * (0.95 - 0.55 * is_top) + wave * 0.55 + horiz * 0.85
        b = grid * 1.18 + wave * 1.25 + horiz * 1.18
        proc.stdin.write(upscale_rgb(np.stack([r, g, b], axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_51_retro_film_scratches_9x16() -> str:
    """9:16 1080x1920 5s vertical vintage 35mm film scratches, warm grain & subtle vignette border on black (Screen)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    rng = np.random.default_rng(5151)

    out = ANIM_DIR / "anim_51_竖屏复古胶片划痕暗角颗粒_RetroFilmScratches_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)
    scratch_x = [82.0, 214.0, 298.0]

    for i in range(frames):
        t = i / fps
        grain = rng.uniform(0.0, 0.085, (rh, rw)).astype(np.float32)
        flick = 0.024 + 0.020 * math.sin(t * 21.0) * math.cos(t * 13.0)
        canvas = np.stack([grain * 1.08 + flick * 1.1, grain * 0.96 + flick * 0.9, grain * 0.80 + flick * 0.65], axis=-1)

        for idx in range(len(scratch_x)):
            if rng.random() < 0.78:
                scratch_x[idx] = (scratch_x[idx] + rng.uniform(-1.6, 1.6)) % rw
                sx = int(scratch_x[idx])
                amp = float(rng.uniform(0.28, 0.65))
                canvas[:, max(0, sx - 1) : min(rw, sx + 1), :] += amp * np.array([1.0, 0.90, 0.72], dtype=np.float32)

        for _ in range(int(rng.integers(3, 8))):
            dx = int(rng.integers(16, rw - 16))
            dy = int(rng.integers(16, rh - 16))
            dr = int(rng.integers(1, 3))
            canvas[dy - dr : dy + dr, dx - dr : dx + dr, :] += 0.50

        # Warm vintage projector frame glow rim
        canvas[:8, :, :] += np.array([0.22, 0.16, 0.09], dtype=np.float32)
        canvas[-8:, :, :] += np.array([0.22, 0.16, 0.09], dtype=np.float32)
        canvas[:, :8, :] += np.array([0.22, 0.16, 0.09], dtype=np.float32)
        canvas[:, -8:, :] += np.array([0.22, 0.16, 0.09], dtype=np.float32)
        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_52_firefly_swarm_16x9() -> str:
    """16:9 1920x1080 5s widescreen enchanting forest firefly swarm pulsing on black (Screen, seamless loop)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(5252)

    n_f = 105
    cx0 = rng.uniform(28.0, rw - 28.0, n_f).astype(np.float32)
    cy0 = rng.uniform(24.0, rh - 24.0, n_f).astype(np.float32)
    ax = rng.uniform(16.0, 56.0, n_f).astype(np.float32)
    ay = rng.uniform(12.0, 38.0, n_f).astype(np.float32)
    fx = rng.choice([1, 2], size=n_f).astype(np.float32)
    fy = rng.choice([1, 2], size=n_f).astype(np.float32)
    ph = rng.uniform(0.0, 2.0 * math.pi, n_f).astype(np.float32)
    bl = rng.choice([1, 2, 3], size=n_f, p=[0.45, 0.40, 0.15]).astype(np.float32)
    rad = rng.choice([2.4, 3.8, 6.2, 10.5], size=n_f, p=[0.38, 0.34, 0.20, 0.08]).astype(np.float32)
    ht = rng.uniform(0.0, 1.0, n_f).astype(np.float32)

    out = ANIM_DIR / "anim_52_横屏夏夜森林萤火虫群舞_FireflySwarm_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        u = i / frames
        canvas = np.zeros((rh, rw, 3), dtype=np.float32)
        for k in range(n_f):
            px = cx0[k] + math.sin(2.0 * math.pi * fx[k] * u + ph[k]) * ax[k]
            py = cy0[k] + math.cos(2.0 * math.pi * fy[k] * u + ph[k] * 1.3) * ay[k]
            pulse = (0.5 + 0.5 * math.sin(2.0 * math.pi * bl[k] * u + ph[k])) ** 2.0
            amp = 0.20 + 0.95 * pulse
            r = float(rad[k])
            pad = int(r * 3.8) + 3
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            d2 = ((gx - px) ** 2 + (gy - py) ** 2) / (r * r)
            core = np.exp(-d2 * 2.2) * amp
            halo = np.exp(-d2 * 0.32) * amp * 0.40
            col_h = np.array([1.0, 0.80 + 0.16 * ht[k], 0.16 + 0.16 * ht[k]], dtype=np.float32)
            canvas[iy0:iy1, ix0:ix1] += core[:, :, None] * np.array([1.0, 0.98, 0.84], dtype=np.float32) + halo[:, :, None] * col_h
        proc.stdin.write(upscale_rgb(canvas, w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_53_electric_plasma_arcs() -> str:
    """9:16 1080x1920 5s crackling cyan/violet perimeter plasma lightning arcs on black (Screen)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)

    out = ANIM_DIR / "anim_53_高压霓虹等离子电弧放电_ElectricPlasmaArcs_9x16_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    def draw_arc(d: ImageDraw.ImageDraw, x0: float, y0: float, x1: float, y1: float, rng: np.random.Generator, col: tuple, wid: int) -> None:
        segs = 18
        pts = [(x0, y0)]
        for s in range(1, segs):
            f = s / segs
            jit = math.sin(math.pi * f) * 68.0
            px = x0 + (x1 - x0) * f + float(rng.uniform(-jit, jit))
            py = y0 + (y1 - y0) * f + float(rng.uniform(-jit * 0.35, jit * 0.35))
            pts.append((px, py))
            if s in (5, 11) and rng.random() < 0.45:
                d.line([(px, py), (px + float(rng.uniform(-110, 110)), py + float(rng.uniform(-110, 110)))], fill=(col[0], col[1], col[2], 185), width=max(2, wid // 2))
        pts.append((x1, y1))
        d.line(pts, fill=(col[0], col[1], col[2], 225), width=wid * 2, joint="curve")
        d.line(pts, fill=(240, 252, 255, 255), width=max(2, wid // 2), joint="curve")

    for i in range(frames):
        # Snappy 30Hz plasma arc jitter
        if i % 2 == 0:
            rng = np.random.default_rng(53000 + i // 2)
            u = i / frames
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img, "RGBA")
            # Perimeter high-voltage arcs framing the 9:16 edge so center stays open for subject
            draw_arc(d, 48, 80, 48, h - 80, rng, (0, 232, 255), 5)
            draw_arc(d, w - 48, 80, w - 48, h - 80, rng, (172, 68, 255), 5)
            draw_arc(d, 60, 88, w - 60, 88, rng, (45, 200, 255), 4)
            draw_arc(d, 60, h - 88, w - 60, h - 88, rng, (215, 72, 255), 4)
            # Periodic high-energy surge arc shooting diagonally across top/bottom corners
            if math.sin(8.0 * math.pi * u) > 0.35:
                draw_arc(d, 48, 380, w - 48, 160, rng, (0, 248, 255), 4)
            if math.cos(8.0 * math.pi * u) > 0.35:
                draw_arc(d, w - 48, h - 380, 48, h - 160, rng, (255, 62, 212), 4)
            cached = add_pil_bloom(img, radius=11.0, gain=0.90, scale=4)
        proc.stdin.write(cached)

    close_ffmpeg(proc, out)
    return out.name


def build_anim_54_anamorphic_gold_leaks() -> str:
    """16:9 1920x1080 5s cinema warm-gold anamorphic lens streaks & breathing edge light leaks on black (Screen, seamless)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn, yn = xx / rw, yy / rh

    out = ANIM_DIR / "anim_54_电影变形镜头暖金漏光_AnamorphicGoldLeaks_16x9_5s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    for i in range(frames):
        ph = 2.0 * math.pi * (i / frames)
        # Gliding warm amber optical source + horizontal anamorphic gold streaks
        lx = 0.25 + 0.50 * (0.5 + 0.5 * math.sin(ph - math.pi / 2.0))
        ly = 0.28 + 0.16 * math.sin(ph)
        streak = np.exp(-(((yn - ly) / 0.025) ** 2)) * np.exp(-(((xn - lx) / 0.62) ** 2))
        core = np.exp(-(((xn - lx) / 0.10) ** 2 + ((yn - ly) / 0.16) ** 2))
        # Breathing warm amber-crimson organic edge light leaks on left & right borders
        leak_l = np.exp(-(((xn - 0.04) / 0.24) ** 2 + ((yn - (0.55 + 0.22 * math.sin(ph))) / 0.45) ** 2)) * (0.55 + 0.45 * math.cos(ph))
        leak_r = np.exp(-(((xn - 0.96) / 0.26) ** 2 + ((yn - (0.42 - 0.20 * math.cos(ph))) / 0.48) ** 2)) * (0.55 + 0.45 * math.sin(ph))

        r = core * 1.15 + streak * 1.10 + leak_l * 1.05 + leak_r * 0.95
        g = core * 0.92 + streak * 0.78 + leak_l * 0.52 + leak_r * 0.36
        b = core * 0.55 + streak * 0.28 + leak_l * 0.12 + leak_r * 0.08
        proc.stdin.write(upscale_rgb(np.stack([r, g, b], axis=-1), w, h))

    close_ffmpeg(proc, out)
    return out.name


def build_anim_55_mystical_rune_circle_alpha() -> str:
    """16:9 1920x1080 5s widescreen ornate golden geometric magic circle (Screen MP4 + true VP9 Alpha WebM companion #4, ZERO text)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    cx, cy = w / 2.0, h / 2.0

    out_mp4 = ANIM_DIR / "anim_55_横屏神秘金色古风法阵光环_MysticalRuneCircle_16x9_5s.mp4"
    out_webm = ANIM_DIR / "anim_55_横屏神秘金色古风法阵光环_透明通道_16x9_5s.webm"
    proc_mp4 = open_ffmpeg_mp4_v3(out_mp4, w, h, fps)
    proc_webm = open_ffmpeg_webm_alpha_v5(out_webm, w, h, fps)

    def poly(d: ImageDraw.ImageDraw, r: float, sides: int, ang: float, col: tuple, wid: int) -> None:
        pts = [(cx + math.cos(ang + 2 * math.pi * k / sides) * r, cy + math.sin(ang + 2 * math.pi * k / sides) * r) for k in range(sides)]
        pts.append(pts[0])
        d.line(pts, fill=col, width=wid, joint="curve")

    for i in range(frames):
        u = i / frames
        a_cw = 2.0 * math.pi * u
        a_ccw = -2.0 * math.pi * u
        pulse = 0.85 + 0.15 * math.sin(4.0 * math.pi * u)

        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(rgba, "RGBA")

        g_hi = (255, 236, 152, int(248 * pulse))
        g_mid = (255, 194, 68, int(230 * pulse))
        g_warm = (232, 142, 34, int(195 * pulse))

        for rad, col, wid in [(445, g_mid, 5), (426, g_warm, 2), (358, g_hi, 4), (262, g_mid, 3), (144, g_hi, 4), (68, g_mid, 3)]:
            d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=col, width=wid)

        # 16 abstract geometric diamond-chevron sigils (pure geometry, ZERO text/characters)
        for k in range(16):
            ang = a_ccw + 2.0 * math.pi * k / 16.0
            ca, sa = math.cos(ang), math.sin(ang)
            mx, my = cx + ca * 392, cy + sa * 392
            tx, ty = -sa, ca
            d.polygon([(mx + ca * 20, my + sa * 20), (mx + tx * 11, my + ty * 11), (mx - ca * 20, my - sa * 20), (mx - tx * 11, my - ty * 11)], outline=g_hi, fill=(255, 206, 86, 85))

        # Rotating sacred dodecagram + inner hexagram
        poly(d, 358, 4, a_cw, g_hi, 4)
        poly(d, 358, 4, a_cw + math.pi / 4.0, g_mid, 4)
        poly(d, 262, 3, a_ccw * 2.0, g_hi, 4)
        poly(d, 262, 3, a_ccw * 2.0 + math.pi, g_mid, 4)

        # 8 orbiting glowing golden celestial orbs along outer ring
        for k in range(8):
            ang = a_cw + 2.0 * math.pi * k / 8.0
            ox, oy = cx + math.cos(ang) * 445, cy + math.sin(ang) * 445
            d.ellipse((ox - 24, oy - 24, ox + 24, oy + 24), outline=g_mid, width=3)
            d.ellipse((ox - 9, oy - 9, ox + 9, oy + 9), fill=(255, 248, 210, 250))

        # Center 8-ray golden core
        for k in range(8):
            ang = a_ccw * 2.0 + math.pi * k / 4.0
            d.line((cx + math.cos(ang) * 20, cy + math.sin(ang) * 20, cx + math.cos(ang) * 140, cy + math.sin(ang) * 140), fill=g_mid, width=3)
        d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=(255, 244, 190, int(225 * pulse)))

        webm_b, mp4_b = add_rgba_bloom(rgba, radius=11.0, gain=0.84, scale=4)
        proc_webm.stdin.write(webm_b)
        proc_mp4.stdin.write(mp4_b)

    close_ffmpeg(proc_mp4, out_mp4)
    close_ffmpeg(proc_webm, out_webm)
    return f"{out_mp4.name} + {out_webm.name}"


def build_anim_56_paper_tear_matte() -> str:
    """9:16 1080x1920 4s trendy 12fps stop-motion torn-paper rip reveal matte on pure black (Luma Matte / Screen)."""
    w, h, fps, dur = 1080, 1920, 60, 4.0
    frames = int(fps * dur)

    out = ANIM_DIR / "anim_56_定格撕纸边缘动画遮罩_PaperTearMatte_9x16_4s.mp4"
    proc = open_ffmpeg_mp4_v3(out, w, h, fps)

    def tear_edge_x(n_pts: int, base_y: float, rng: np.random.Generator, amp: float) -> list[tuple[float, float]]:
        pts = []
        y = base_y
        for k in range(n_pts + 1):
            x = w * (k / n_pts)
            y = base_y + float(rng.uniform(-amp, amp)) + math.sin(k * 0.55) * (amp * 0.45)
            pts.append((x, y))
        return pts

    cached = b""
    # 12fps snappy handmade stop-motion rhythm (updates every 5 frames)
    for i in range(frames):
        if i % 5 == 0:
            step = i // 5
            n_steps = frames // 5
            u = step / max(1, n_steps - 1)
            rng = np.random.default_rng(56000 + step)
            img = Image.new("RGB", (w, h), (0, 0, 0))
            d = ImageDraw.Draw(img)

            # Organic multi-stage paper rip opening vertically from top & bottom with crisp jagged white deckle edge
            rip_y_top = int(h * (0.08 + 0.44 * ease_in_out_cubic(u)))
            rip_y_bot = int(h * (0.92 - 0.44 * ease_in_out_cubic(u)))
            top_edge = tear_edge_x(54, float(rip_y_top), rng, 34.0)
            bot_edge = tear_edge_x(54, float(rip_y_bot), rng, 34.0)

            # White torn paper panels closing in / tearing open (deckle fiber highlight along tear border)
            d.polygon([(0, 0), (w, 0)] + list(reversed(top_edge)), fill=(255, 255, 255))
            d.polygon([(0, h), (w, h)] + list(reversed(bot_edge)), fill=(255, 255, 255))
            # Delicate fibrous deckle edge highlight band along both tears
            d.line(top_edge, fill=(215, 215, 215), width=8, joint="curve")
            d.line(bot_edge, fill=(215, 215, 215), width=8, joint="curve")
            cached = np.asarray(img, dtype=np.uint8).tobytes()
        proc.stdin.write(cached)

    close_ffmpeg(proc, out)
    return out.name


TASKS: dict[str, Callable[[], str]] = {
    "trans_41": build_trans_41_ink_brush_reveal,
    "trans_42": build_trans_42_shattered_glass_rgb,
    "trans_43": build_trans_43_whip_zoom_radial,
    "trans_44": build_trans_44_neon_wireframe_scan,
    "trans_45": build_trans_45_gold_dust_sweep_9x16,
    "trans_46": build_trans_46_film_burn_sprocket_9x16,
    "trans_47": build_trans_47_water_ripple_dissolve_9x16,
    "trans_48": build_trans_48_origami_diamond_fold,
    "trans_49": build_trans_49_crt_poweroff_9x16,
    "trans_50": build_trans_50_prism_chromatic_slice,
    "trans_51": build_trans_51_volumetric_smoke_wipe,
    "trans_52": build_trans_52_lightning_bolt_flash,
    "trans_53": build_trans_53_slide_projector_shutter,
    "trans_54": build_trans_54_sonar_radar_wipe,
    "trans_55": build_trans_55_aurora_ribbon_sweep,
    "trans_56": build_trans_56_vhs_glitch_tear_9x16,
    "anim_41": build_anim_41_speed_lines_16x9,
    "anim_42": build_anim_42_cherry_blossoms_alpha,
    "anim_43": build_anim_43_ember_tornado,
    "anim_44": build_anim_44_holo_hud_scanner_alpha,
    "anim_45": build_anim_45_golden_confetti_alpha,
    "anim_46": build_anim_46_ink_splatter_reveal,
    "anim_47": build_anim_47_blizzard_snow_16x9,
    "anim_48": build_anim_48_rain_on_window_16x9,
    "anim_49": build_anim_49_underwater_caustics_9x16,
    "anim_50": build_anim_50_neon_laser_grid_pulse_9x16,
    "anim_51": build_anim_51_retro_film_scratches_9x16,
    "anim_52": build_anim_52_firefly_swarm_16x9,
    "anim_53": build_anim_53_electric_plasma_arcs,
    "anim_54": build_anim_54_anamorphic_gold_leaks,
    "anim_55": build_anim_55_mystical_rune_circle_alpha,
    "anim_56": build_anim_56_paper_tear_matte,
}


def _run_task(key: str) -> tuple[str, str, float]:
    t0 = time.perf_counter()
    fname = TASKS[key]()
    return key, fname, time.perf_counter() - t0


def main() -> int:
    parser = argparse.ArgumentParser(description="Render V5 Round-3 transitions (trans_41..56) & animations (anim_41..56 + 4 Alpha WebMs).")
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

    print(f"[OK] Rendered {len(selected)} V5 Round-3 tasks (32 MP4s + 4 VP9 Alpha WebMs when full) in {time.perf_counter() - t_start:.1f}s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
