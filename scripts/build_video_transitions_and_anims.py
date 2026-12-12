#!/usr/bin/env python3
"""Render 6 broadcast-grade 60fps video transitions and 6 motion-graphics VFX overlays."""

from __future__ import annotations

import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
TRANS_DIR = ROOT / "03_transitions_视频转场"
ANIM_DIR = ROOT / "04_animations_动画特效"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"

FONT_HEITI = "/System/Library/Fonts/STHeiti Medium.ttc"
FONT_HIRAGINO = "/System/Library/Fonts/Hiragino Sans GB.ttc"


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def smoothstep(edge0, edge1, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / np.maximum(edge1 - edge0, 1e-6), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def open_ffmpeg_mp4(
    out_path: Path,
    w: int,
    h: int,
    fps: int = 60,
    audio_path: Path | None = None,
    audio_delay_ms: int = 0,
) -> subprocess.Popen:
    cmd = [
        "ffmpeg",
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
    ]
    if audio_path and audio_path.exists():
        cmd.extend(["-i", str(audio_path)])
        if audio_delay_ms > 0:
            cmd.extend(["-filter_complex", f"[1:a]adelay={audio_delay_ms}|{audio_delay_ms},apad[aout]", "-map", "0:v", "-map", "[aout]"])
        else:
            cmd.extend(["-filter_complex", "[1:a]apad[aout]", "-map", "0:v", "-map", "[aout]"])
        cmd.extend(["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"])
    cmd.extend(
        [
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-profile:v",
            "high",
            "-crf",
            "18",
            "-movflags",
            "+faststart",
            str(out_path),
        ]
    )
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def open_ffmpeg_webm_alpha(out_path: Path, w: int, h: int, fps: int = 60) -> subprocess.Popen:
    cmd = [
        "ffmpeg",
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
        str(out_path),
    ]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def upscale_rgb(arr_f32: np.ndarray, w: int, h: int) -> bytes:
    u8 = np.clip(arr_f32 * 255.0, 0, 255).astype(np.uint8)
    if u8.shape[1] == w and u8.shape[0] == h:
        return u8.tobytes()
    img = Image.fromarray(u8, mode="RGB").resize((w, h), Image.Resampling.BILINEAR)
    return np.asarray(img, dtype=np.uint8).tobytes()


def make_fbm_field(rw: int, rh: int, seed: int = 7) -> np.ndarray:
    """Fast multi-octave smooth value-noise FBM field in [0, 1]."""
    rng = np.random.default_rng(seed)
    field = np.zeros((rh, rw), dtype=np.float32)
    amp = 0.55
    total_amp = 0.0
    for grid in (6, 12, 24, 48):
        g = rng.uniform(0.0, 1.0, (grid, max(2, int(grid * rw / rh)))).astype(np.float32)
        up = np.asarray(
            Image.fromarray((g * 255).astype(np.uint8), mode="L").resize((rw, rh), Image.Resampling.BICUBIC),
            dtype=np.float32,
        ) / 255.0
        field += up * amp
        total_amp += amp
        amp *= 0.5
    field /= max(total_amp, 1e-6)
    return np.clip(field, 0.0, 1.0)


# ==================== 6 VIDEO TRANSITIONS (1920x1080 @ 60fps) ====================


def build_trans_01_light_leak() -> None:
    """Warm amber/gold film light-leak burn peaking to pure white flash at midpoint."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = xx / rw
    yn = yy / rh

    out = TRANS_DIR / "trans_01_胶片漏光烧灼闪白_LightLeakBurn_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps, audio_path=SFX_DIR / "sfx_02_快速挥动转场_FastWhoosh.wav", audio_delay_ms=120)
    frames = int(fps * dur)
    for i in range(frames):
        t = i / (frames - 1)
        # Ensure strict pure black on first & last 2 frames
        env = math.sin(math.pi * t) ** 1.35 if 1 <= i <= frames - 2 else 0.0
        flash = math.exp(-((t - 0.5) / 0.13) ** 2)

        # Three drifting warm organic blobs
        b1 = np.exp(-(((xn - (0.15 + 0.72 * t)) / 0.34) ** 2 + ((yn - (0.35 + 0.15 * math.sin(t * 4))) / 0.45) ** 2))
        b2 = np.exp(-(((xn - (0.88 - 0.70 * t)) / 0.30) ** 2 + ((yn - (0.68 - 0.18 * t)) / 0.42) ** 2))
        b3 = np.exp(-(((xn - 0.5) / (0.28 + 0.45 * flash)) ** 2 + ((yn - 0.5) / (0.28 + 0.45 * flash)) ** 2))

        r = (b1 * 1.15 + b2 * 0.95 + b3 * 0.90) * env + flash * 0.98
        g = (b1 * 0.52 + b2 * 0.30 + b3 * 0.72) * env + flash * 0.92
        b = (b1 * 0.12 + b2 * 0.08 + b3 * 0.32) * env + flash * 0.82
        rgb = np.stack([r, g, b], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_02_cyber_glitch() -> None:
    """Cyberpunk RGB chromatic split & horizontal block glitch burst on black."""
    w, h, fps, dur = 1920, 1080, 60, 1.0
    rw, rh = 640, 360
    rng = np.random.default_rng(102)
    out = TRANS_DIR / "trans_02_赛博故障RGB撕裂_CyberGlitch_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps, audio_path=SFX_DIR / "sfx_07_数字故障电流_GlitchZap.wav", audio_delay_ms=100)
    frames = int(fps * dur)
    scan = (np.arange(rh) % 3 == 0).astype(np.float32)[:, None, None]

    for i in range(frames):
        t = i / (frames - 1)
        frame = np.zeros((rh, rw, 3), dtype=np.float32)
        if 2 <= i <= frames - 3:
            intensity = math.sin(math.pi * t) ** 0.7
            # Horizontal glitch strips
            n_strips = int(6 + 24 * intensity)
            for _ in range(n_strips):
                y0 = int(rng.integers(0, rh - 4))
                sh = int(rng.integers(3, max(6, int(36 * intensity))))
                x0 = int(rng.integers(0, rw // 2))
                sw = int(rng.integers(rw // 4, rw))
                x1 = min(rw, x0 + sw)
                y1 = min(rh, y0 + sh)
                palette = rng.choice([0, 1, 2, 3])
                if palette == 0:  # Cyan
                    col = np.array([0.05, 0.95, 1.0], dtype=np.float32)
                elif palette == 1:  # Magenta
                    col = np.array([1.0, 0.12, 0.72], dtype=np.float32)
                elif palette == 2:  # Electric white
                    col = np.array([0.96, 0.98, 1.0], dtype=np.float32)
                else:  # Neon lime/violet
                    col = np.array([0.55, 0.25, 1.0], dtype=np.float32)
                frame[y0:y1, x0:x1] = np.maximum(frame[y0:y1, x0:x1], col * intensity)

            # RGB horizontal chromatic tear
            shift = int(8 + 26 * intensity)
            r_ch = np.roll(frame[:, :, 0], shift, axis=1)
            b_ch = np.roll(frame[:, :, 2], -shift, axis=1)
            frame[:, :, 0] = r_ch
            frame[:, :, 2] = b_ch

            # Center flash burst at midpoint
            flash = math.exp(-((t - 0.5) / 0.08) ** 2)
            frame += flash * np.array([0.75, 0.95, 1.0], dtype=np.float32)
            frame *= (1.0 - 0.22 * scan)
        proc.stdin.write(upscale_rgb(frame, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_03_ink_luma_matte() -> None:
    """Organic Chinese ink-wash radial spread Luma Matte (#000000 -> #FFFFFF)."""
    w, h, fps, dur = 1920, 1080, 60, 1.4
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2) / (rh / 2)
    yn = (yy - rh / 2) / (rh / 2)
    dist = np.sqrt(xn * xn + yn * yn) / 2.15
    fbm = make_fbm_field(rw, rh, seed=33)
    # Organic threshold map
    ink_map = dist * 0.68 + fbm * 0.45

    out = TRANS_DIR / "trans_03_水墨晕染扩散遮罩_InkSpread_LumaMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    frames = int(fps * dur)
    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            thresh = -0.10 + 1.38 * t
            val = 1.0 - smoothstep(thresh - 0.06, thresh + 0.06, ink_map)
        rgb = np.repeat(val[:, :, None], 3, axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_04_diagonal_slash() -> None:
    """High-energy cyan/gold diagonal glowing whip-slash wipe on black + whoosh audio."""
    w, h, fps, dur = 1920, 1080, 60, 1.0
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = xx / rw
    yn = yy / rh
    diag = xn * 0.78 + yn * 0.34

    out = TRANS_DIR / "trans_04_斜向极速光刃擦除_DiagonalWhipSlash_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps, audio_path=SFX_DIR / "sfx_02_快速挥动转场_FastWhoosh.wav", audio_delay_ms=40)
    frames = int(fps * dur)
    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1 or i >= frames - 2:
            rgb = np.zeros((rh, rw, 3), dtype=np.float32)
        else:
            p = ease_in_out_cubic(t)
            pos = -0.35 + 1.85 * p
            d1 = np.abs(diag - pos)
            d2 = np.abs(diag - (pos - 0.10))
            d3 = np.abs(diag - (pos + 0.07))
            core = np.exp(-(d1 / 0.045) ** 2)
            glow = np.exp(-(d1 / 0.18) ** 2)
            trail_cyan = np.exp(-(d2 / 0.09) ** 2)
            lead_gold = np.exp(-(d3 / 0.06) ** 2)
            r = core * 1.0 + glow * 0.45 + lead_gold * 1.05 + trail_cyan * 0.12
            g = core * 1.0 + glow * 0.72 + lead_gold * 0.72 + trail_cyan * 0.85
            b = core * 1.0 + glow * 0.95 + lead_gold * 0.25 + trail_cyan * 1.15
            rgb = np.stack([r, g, b], axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_05_iris_matte() -> None:
    """Smooth cubic-bezier center circular iris aperture Luma Matte."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xn = (xx - rw / 2) / (rh / 2)
    yn = (yy - rh / 2) / (rh / 2)
    rad = np.sqrt(xn * xn + yn * yn)
    max_r = math.sqrt((rw / rh) ** 2 + 1.0) + 0.12

    out = TRANS_DIR / "trans_05_中心圆形虹膜开合_IrisZoomMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    frames = int(fps * dur)
    for i in range(frames):
        t = ease_in_out_cubic(i / (frames - 1))
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            r_cur = t * max_r
            val = 1.0 - smoothstep(r_cur - 0.05, r_cur + 0.05, rad)
        rgb = np.repeat(val[:, :, None], 3, axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_trans_06_venetian_matte() -> None:
    """8 staggered rhythmic diagonal Venetian slats Luma Matte."""
    w, h, fps, dur = 1920, 1080, 60, 1.2
    rw, rh = 640, 360
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    u = (xx / rw) * 0.85 + (yy / rh) * 0.25
    n_slats = 8
    slat_idx = np.floor(u * n_slats)
    slat_local = (u * n_slats) - slat_idx

    out = TRANS_DIR / "trans_06_百叶窗律动切片遮罩_VenetianSlatsMatte_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    frames = int(fps * dur)
    for i in range(frames):
        t = i / (frames - 1)
        if i <= 1:
            val = np.zeros((rh, rw), dtype=np.float32)
        elif i >= frames - 2:
            val = np.ones((rh, rw), dtype=np.float32)
        else:
            # Stagger each slat start slightly
            local_t = np.clip((t * 1.45) - (slat_idx / n_slats) * 0.42, 0.0, 1.0)
            local_t = local_t * local_t * (3.0 - 2.0 * local_t)
            val = 1.0 - smoothstep(local_t - 0.03, local_t + 0.03, slat_local)
        rgb = np.repeat(val[:, :, None], 3, axis=-1)
        proc.stdin.write(upscale_rgb(rgb, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


# ==================== 6 MOTION GRAPHICS & VFX ANIMATIONS ====================


def build_anim_01_countdown() -> None:
    """Cinematic 3-2-1 radar & neon progress ring countdown (1920x1080, 3.2s, 60fps + synced audio)."""
    w, h, fps, dur = 1920, 1080, 60, 3.2
    frames = int(fps * dur)
    cx, cy = w // 2, h // 2

    # Synthesize matching 3-2-1 beep + boom audio via numpy into temp wav
    import wave

    sr = 48000
    n_samp = int(dur * sr)
    abuf = np.zeros((n_samp, 2), dtype=np.float64)
    for beat_s in (0.0, 1.0, 2.0):
        idx = int(beat_s * sr)
        bn = int(0.22 * sr)
        bt = np.arange(bn) / sr
        beep = np.sin(2 * math.pi * 1046.5 * bt) * (1 - np.exp(-bt * 180)) * np.exp(-bt * 14) * 0.55
        abuf[idx : idx + bn, 0] += beep
        abuf[idx : idx + bn, 1] += beep
    # Zero-point cinematic drop at 3.0s
    idx0 = int(2.96 * sr)
    dn = n_samp - idx0
    dt = np.arange(dn) / sr
    drop = np.sin(2 * math.pi * (120 * np.exp(-dt * 12) + 42) * dt) * np.exp(-dt * 5.0) * 0.85
    abuf[idx0:, 0] += drop
    abuf[idx0:, 1] += drop
    tmp_wav = ANIM_DIR / "_tmp_countdown_audio.wav"
    pcm = np.clip(abuf * 30000, -32768, 32767).astype(np.int16)
    with wave.open(str(tmp_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    out = ANIM_DIR / "anim_01_电影级321倒计时开场_Countdown3s_1080p60.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps, audio_path=tmp_wav)
    font_sub = ImageFont.truetype(FONT_HIRAGINO, 34)

    for i in range(frames):
        t = i / fps
        img = Image.new("RGB", (w, h), (8, 11, 18))
        d = ImageDraw.Draw(img, "RGBA")

        # Subtle technical crosshairs & rings
        d.line((0, cy, w, cy), fill=(36, 98, 128, 70), width=2)
        d.line((cx, 0, cx, h), fill=(36, 98, 128, 70), width=2)
        for rad in (220, 320, 420):
            d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=(48, 150, 195, 75), width=2)

        if t < 3.0:
            digit = 3 - int(t)
            frac = t - int(t)
            # Radar sweep wedge
            sweep_deg = frac * 360.0 - 90.0
            d.pieslice((cx - 320, cy - 320, cx + 320, cy + 320), start=sweep_deg - 42, end=sweep_deg, fill=(0, 230, 255, 38))
            # Neon outer arc
            d.arc((cx - 320, cy - 320, cx + 320, cy + 320), start=-90, end=sweep_deg, fill=(0, 242, 255, 255), width=12)
            d.arc((cx - 350, cy - 350, cx + 350, cy + 350), start=sweep_deg - 90, end=sweep_deg + 10, fill=(255, 196, 68, 210), width=5)

            # Kinetic pop-in digit
            scale = 1.0 + 0.35 * math.exp(-frac * 9.0)
            f_num = ImageFont.truetype(FONT_HEITI, int(280 * scale))
            txt = str(digit)
            bb = d.textbbox((0, 0), txt, font=f_num)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            # Glow shadow
            d.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), txt, font=f_num, fill=(0, 220, 255, 110), stroke_width=14, stroke_fill=(0, 210, 255, 70))
            d.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), txt, font=f_num, fill=(245, 252, 255, 255))

            lbl = f"READY  ·  00:0{digit}"
            lbb = d.textbbox((0, 0), lbl, font=font_sub)
            d.text((cx - (lbb[2] - lbb[0]) / 2, cy + 380), lbl, font=font_sub, fill=(140, 232, 255, 210))
        else:
            # Final flash burst "GO"
            flash = max(0.0, 1.0 - (t - 3.0) / 0.2)
            c_val = int(255 * flash)
            d.rectangle((0, 0, w, h), fill=(int(c_val * 0.7), int(c_val * 0.92), c_val, 255))

        proc.stdin.write(np.asarray(img, dtype=np.uint8).tobytes())

    proc.stdin.close()
    proc.wait()
    if tmp_wav.exists():
        tmp_wav.unlink()
    print(f"[OK] {out.name}")


def build_anim_02_golden_particles() -> None:
    """9:16 1080x1920 5s rising warm golden bokeh & ember particles on pure black (Screen blend)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    rw, rh = 360, 640
    frames = int(fps * dur)
    rng = np.random.default_rng(202)
    n_part = 95
    x0 = rng.uniform(0.0, rw, n_part).astype(np.float32)
    y0 = rng.uniform(0.0, rh, n_part).astype(np.float32)
    vy = rng.uniform(45.0, 155.0, n_part).astype(np.float32)
    sway_amp = rng.uniform(6.0, 26.0, n_part).astype(np.float32)
    sway_freq = rng.uniform(0.7, 2.2, n_part).astype(np.float32)
    phase = rng.uniform(0.0, 2 * math.pi, n_part).astype(np.float32)
    rad = rng.choice([2.5, 4.0, 7.5, 14.0, 22.0], size=n_part, p=[0.35, 0.30, 0.18, 0.11, 0.06]).astype(np.float32)
    bright = rng.uniform(0.45, 1.0, n_part).astype(np.float32)
    warmth = rng.uniform(0.0, 1.0, n_part).astype(np.float32)

    out = ANIM_DIR / "anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)

    for i in range(frames):
        t = i / fps
        canvas = np.zeros((rh, rw, 3), dtype=np.float32)
        for p in range(n_part):
            px = (x0[p] + math.sin(t * sway_freq[p] + phase[p]) * sway_amp[p]) % rw
            py = (y0[p] - vy[p] * t) % rh
            r = rad[p]
            twinkle = 0.65 + 0.35 * math.sin(t * (2.5 + sway_freq[p]) + phase[p])
            amp = bright[p] * twinkle * (0.45 if r > 10 else 0.95)
            # Bounding box patch for ultra-fast Gaussian bokeh stamp
            pad = int(r * 2.8) + 2
            ix0, ix1 = max(0, int(px) - pad), min(rw, int(px) + pad + 1)
            iy0, iy1 = max(0, int(py) - pad), min(rh, int(py) + pad + 1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            gy, gx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
            d2 = ((gx - px) ** 2 + (gy - py) ** 2) / (r * r)
            gval = np.exp(-d2 * 1.45) * amp
            col = np.array([1.0, 0.72 + 0.18 * warmth[p], 0.25 + 0.25 * warmth[p]], dtype=np.float32)
            canvas[iy0:iy1, ix0:ix1] += gval[:, :, None] * col[None, None, :]
        proc.stdin.write(upscale_rgb(canvas, w, h))
    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_anim_03_cyber_hud() -> None:
    """9:16 1080x1920 5s sci-fi cyberpunk HUD reticle + scan wave + digital rain on black (Screen)."""
    w, h, fps, dur = 1080, 1920, 60, 5.0
    frames = int(fps * dur)
    rng = np.random.default_rng(303)
    drops_x = rng.integers(36, w - 36, size=48)
    drops_y0 = rng.uniform(0, h, size=48)
    drops_v = rng.uniform(220, 580, size=48)
    drops_len = rng.integers(60, 190, size=48)

    out = ANIM_DIR / "anim_03_赛博数字雨霓虹光斑_CyberMatrixHud_9x16_5s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)
    font_hud = ImageFont.truetype(FONT_HIRAGINO, 24)
    cx, cy = w // 2, int(h * 0.46)

    for i in range(frames):
        t = i / fps
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")

        # Rising/falling neon rain streaks
        for k in range(len(drops_x)):
            x = int(drops_x[k])
            y = int((drops_y0[k] + drops_v[k] * t) % (h + 200) - 100)
            L = int(drops_len[k])
            col = (0, 238, 255, 130) if k % 3 != 0 else (188, 66, 255, 135)
            d.line((x, y - L, x, y), fill=col, width=3)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(210, 252, 255, 220))

        # Horizontal scanning pulse line
        scan_y = int((t * 420) % h)
        d.rectangle((0, scan_y - 18, w, scan_y + 18), fill=(0, 220, 255, 24))
        d.line((0, scan_y, w, scan_y), fill=(0, 245, 255, 170), width=3)

        # Rotating sci-fi HUD reticle arcs
        a1 = (t * 65) % 360
        a2 = (-t * 92) % 360
        d.arc((cx - 260, cy - 260, cx + 260, cy + 260), start=a1, end=a1 + 95, fill=(0, 240, 255, 185), width=5)
        d.arc((cx - 260, cy - 260, cx + 260, cy + 260), start=a1 + 180, end=a1 + 275, fill=(0, 240, 255, 185), width=5)
        d.arc((cx - 190, cy - 190, cx + 190, cy + 190), start=a2, end=a2 + 120, fill=(210, 75, 255, 165), width=4)

        # Corner tech brackets + animated telemetry numbers
        m = 56
        for (bx, by, dx, dy) in [(m, 180, 1, 1), (w - m, 180, -1, 1), (m, 1520, 1, -1), (w - m, 1520, -1, -1)]:
            d.line((bx, by, bx + dx * 62, by), fill=(0, 245, 255, 210), width=4)
            d.line((bx, by, bx, by + dy * 62), fill=(0, 245, 255, 210), width=4)
        d.text((76, 200), f"AI.CORE // SYNC {(t / dur * 100):05.1f}%", font=font_hud, fill=(0, 242, 255, 185))
        d.text((76, 1468), f"SIG.LOCK  {int(4800 + 320 * math.sin(t * 7))} HZ", font=font_hud, fill=(216, 110, 255, 185))

        proc.stdin.write(np.asarray(img, dtype=np.uint8).tobytes())

    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def build_anim_04_vintage_film() -> None:
    """16:9 1920x1080 5s vintage 35mm film grain, vertical scratches & subtle flicker overlay (Screen)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    rw, rh = 640, 360
    frames = int(fps * dur)
    rng = np.random.default_rng(404)

    out = ANIM_DIR / "anim_04_老电影胶片颗粒划痕框_VintageFilmOverlay_16x9_5s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)

    scratch_x = [140.0, 482.0, 295.0]
    for i in range(frames):
        t = i / fps
        # Fine film grain on black (gentle low intensity so Screen blend adds authentic patina without washing out)
        grain = rng.uniform(0.0, 0.085, (rh, rw)).astype(np.float32)
        flicker = 0.025 + 0.022 * math.sin(t * 23.0) * math.cos(t * 11.0)
        canvas = np.stack([grain * 1.05 + flicker, grain * 0.96 + flicker * 0.85, grain * 0.82 + flicker * 0.6], axis=-1)

        # Vertical drifting film scratches
        for idx in range(len(scratch_x)):
            if rng.random() < 0.72:
                scratch_x[idx] = (scratch_x[idx] + rng.uniform(-1.5, 1.5)) % rw
                sx = int(scratch_x[idx])
                intensity = float(rng.uniform(0.22, 0.55))
                canvas[:, max(0, sx - 1) : min(rw, sx + 1), :] += intensity * np.array([0.95, 0.88, 0.72], dtype=np.float32)

        # Occasional dust specks
        for _ in range(int(rng.integers(2, 7))):
            dx = int(rng.integers(20, rw - 20))
            dy = int(rng.integers(20, rh - 20))
            dr = int(rng.integers(1, 3))
            canvas[dy - dr : dy + dr, dx - dr : dx + dr, :] += 0.45

        # Subtle vintage rounded gate border & warm edge glow
        canvas[:8, :, :] += 0.14
        canvas[-8:, :, :] += 0.14
        canvas[:, :10, :] += 0.14
        canvas[:, -10:, :] += 0.14

        proc.stdin.write(upscale_rgb(canvas, w, h))

    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def draw_vector_heart(d: ImageDraw.ImageDraw, cx: float, cy: float, size: float, fill: tuple) -> None:
    pts = []
    for k in range(40):
        a = 2 * math.pi * k / 40
        x = 16 * (math.sin(a) ** 3)
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * size / 18.0, cy + y * size / 18.0))
    d.polygon(pts, fill=fill)


def draw_vector_star(d: ImageDraw.ImageDraw, cx: float, cy: float, r_out: float, r_in: float, fill: tuple) -> None:
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = r_out if k % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    d.polygon(pts, fill=fill)


def build_anim_05_cta_sticker() -> None:
    """16:9 1920x1080 3s bouncy animated Like/Save/Follow sticker on #00FF00 chroma key + VP9 Alpha WebM."""
    w, h, fps, dur = 1920, 1080, 60, 3.0
    frames = int(fps * dur)

    out_mp4 = ANIM_DIR / "anim_05_点赞关注三连动态贴纸_绿幕抠图_16x9_3s.mp4"
    out_webm = ANIM_DIR / "anim_05_点赞关注三连动态贴纸_透明通道_16x9_3s.webm"

    proc_mp4 = open_ffmpeg_mp4(out_mp4, w, h, fps, audio_path=SFX_DIR / "sfx_06_综艺叮咚提示_BrightDing.wav", audio_delay_ms=520)
    proc_webm = open_ffmpeg_webm_alpha(out_webm, w, h, fps)

    font_lbl = ImageFont.truetype(FONT_HEITI, 44)
    font_btn = ImageFont.truetype(FONT_HEITI, 38)
    green_bg = Image.new("RGBA", (w, h), (0, 255, 0, 255))

    for i in range(frames):
        t = i / fps
        # Entry (0..0.45s), hold, exit (2.55..3.0s)
        if t < 0.45:
            p = ease_out_back(t / 0.45)
        elif t > 2.55:
            p = 1.0 - ease_in_out_cubic((t - 2.55) / 0.45)
        else:
            p = 1.0

        rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        if p > 0.01:
            d = ImageDraw.Draw(rgba, "RGBA")
            bar_w, bar_h = 1140, 170
            cx = w // 2
            # Slide up from bottom with spring overshoot
            cy = int(h - 190 + (1.0 - p) * 260)
            x0, y0 = cx - bar_w // 2, cy - bar_h // 2
            x1, y1 = cx + bar_w // 2, cy + bar_h // 2

            # Capsule shadow + body (no semi-transparent green fringing on outer edge for clean chroma key)
            d.rounded_rectangle((x0, y0, x1, y1), radius=85, fill=(18, 22, 34, 255), outline=(255, 208, 102, 255), width=5)

            # Sequential pulse highlights at t=0.65 (Like), 1.15 (Save), 1.65 (Follow)
            def pulse(t_hit: float) -> float:
                dt = t - t_hit
                if 0.0 <= dt <= 0.45:
                    return math.sin(math.pi * dt / 0.45)
                return 0.0

            p1, p2, p3 = pulse(0.65), pulse(1.15), pulse(1.65)

            # Button 1: 点赞
            bx1 = x0 + 175
            if p1 > 0:
                rr = int(38 + p1 * 48)
                d.ellipse((bx1 - rr, cy - rr, bx1 + rr, cy + rr), outline=(255, 86, 112, int(230 * (1 - p1 * 0.5))), width=5)
            draw_vector_heart(d, bx1, cy, 34 * (1.0 + 0.28 * p1), (255, 74, 102, 255))
            d.text((bx1 + 52, cy - 26), "点赞", font=font_lbl, fill=(255, 255, 255, 255))

            # Button 2: 收藏
            bx2 = x0 + 485
            if p2 > 0:
                rr = int(38 + p2 * 48)
                d.ellipse((bx2 - rr, cy - rr, bx2 + rr, cy + rr), outline=(255, 214, 72, int(230 * (1 - p2 * 0.5))), width=5)
            draw_vector_star(d, bx2, cy, 36 * (1.0 + 0.28 * p2), 16 * (1.0 + 0.28 * p2), (255, 208, 64, 255))
            d.text((bx2 + 52, cy - 26), "收藏", font=font_lbl, fill=(255, 255, 255, 255))

            # Button 3: 关注 pill
            px0, py0, px1, py1 = x0 + 755, y0 + 26, x1 - 28, y1 - 26
            col_btn = (255, 88, 72, 255) if t < 1.65 else (246, 152, 42, 255)
            d.rounded_rectangle((px0, py0, px1, py1), radius=58, fill=col_btn)
            if p3 > 0:
                d.rounded_rectangle((px0 - 8, py0 - 8, px1 + 8, py1 + 8), radius=64, outline=(255, 226, 140, 255), width=5)
            lbl3 = "已关注" if t >= 1.72 else "+ 关注"
            bb3 = d.textbbox((0, 0), lbl3, font=font_btn)
            d.text(((px0 + px1) / 2 - (bb3[2] - bb3[0]) / 2, cy - (bb3[3] - bb3[1]) / 2 - 4), lbl3, font=font_btn, fill=(255, 255, 255, 255))

        # Write RGBA frame to WebM
        proc_webm.stdin.write(np.asarray(rgba, dtype=np.uint8).tobytes())
        # Composite onto crisp #00FF00 green screen for MP4
        comp = Image.alpha_composite(green_bg, rgba).convert("RGB")
        proc_mp4.stdin.write(np.asarray(comp, dtype=np.uint8).tobytes())

    proc_mp4.stdin.close()
    proc_mp4.wait()
    proc_webm.stdin.close()
    proc_webm.wait()
    print(f"[OK] {out_mp4.name} + {out_webm.name}")


def build_anim_06_audio_spectrum() -> None:
    """16:9 1920x1080 5s glowing mirrored audio equalizer bars on pure black (Screen blend)."""
    w, h, fps, dur = 1920, 1080, 60, 5.0
    frames = int(fps * dur)
    n_bars = 48
    rng = np.random.default_rng(606)
    freqs = rng.uniform(1.8, 6.2, n_bars)
    phases = rng.uniform(0.0, 2 * math.pi, n_bars)

    out = ANIM_DIR / "anim_06_音频律动频谱波形条_黑底滤色_16x9_5s.mp4"
    proc = open_ffmpeg_mp4(out, w, h, fps)

    bar_w = 18
    gap = 14
    total_w = n_bars * (bar_w + gap) - gap
    x_start = (w - total_w) // 2
    cy = h // 2

    for i in range(frames):
        t = i / fps
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        # Subtle glowing horizon line
        d.line((x_start - 40, cy, x_start + total_w + 40, cy), fill=(0, 220, 255, 90), width=3)

        beat_pulse = 0.65 + 0.35 * (abs(math.sin(t * math.pi * 2.0)) ** 1.5)
        for b in range(n_bars):
            # Symmetric bell envelope stronger in center
            sym = abs(b - (n_bars - 1) / 2.0) / (n_bars / 2.0)
            bell = math.exp(-((sym / 0.72) ** 2))
            wave_v = 0.5 + 0.5 * math.sin(t * freqs[b] * 2.2 + phases[b]) * math.cos(t * 3.1 + b * 0.25)
            bh = int(24 + 290 * bell * (0.28 + 0.72 * wave_v) * beat_pulse)
            x0 = x_start + b * (bar_w + gap)
            x1 = x0 + bar_w
            # Gradient across bars: cyan -> violet -> warm gold
            u = b / max(n_bars - 1, 1)
            r = int(np.clip(35 + 220 * (u ** 1.2), 0, 255))
            g = int(np.clip(235 * (1.0 - abs(u - 0.35)), 40, 255))
            bl = int(np.clip(255 * (1.0 - u * 0.75), 55, 255))
            # Soft outer glow behind bar
            d.rounded_rectangle((x0 - 4, cy - bh - 4, x1 + 4, cy + bh + 4), radius=10, fill=(r, g, bl, 55))
            d.rounded_rectangle((x0, cy - bh, x1, cy + bh), radius=8, fill=(r, g, bl, 245))
        proc.stdin.write(np.asarray(img, dtype=np.uint8).tobytes())

    proc.stdin.close()
    proc.wait()
    print(f"[OK] {out.name}")


def main() -> None:
    TRANS_DIR.mkdir(parents=True, exist_ok=True)
    ANIM_DIR.mkdir(parents=True, exist_ok=True)

    build_trans_01_light_leak()
    build_trans_02_cyber_glitch()
    build_trans_03_ink_luma_matte()
    build_trans_04_diagonal_slash()
    build_trans_05_iris_matte()
    build_trans_06_venetian_matte()

    build_anim_01_countdown()
    build_anim_02_golden_particles()
    build_anim_03_cyber_hud()
    build_anim_04_vintage_film()
    build_anim_05_cta_sticker()
    build_anim_06_audio_spectrum()
    print("[OK] All 6 video transitions & 6 motion graphics VFX animations rendered.")


if __name__ == "__main__":
    main()
