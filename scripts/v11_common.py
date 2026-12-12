#!/usr/bin/env python3
"""Shared rendering, BT.709 H.264 / VP9 Alpha encoding, SFX synthesis, and verification utilities for v11."""

from __future__ import annotations

import json
import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
FFMPEG = "/opt/homebrew/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"

DIR_INFO = ROOT / "22_infographic_and_data_videos_数据图表与科普动效视频"
DIR_FG = ROOT / "23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层"
DIR_CARDS = ROOT / "24_callout_and_kinetic_cards_动态信息卡与标注贴片"
DIR_MODELS = ROOT / "05_3d_models_3D模型"
DIR_TURNS = ROOT / "13_3d_turntables_3D模型动态旋转视频"

FONT_SANS = "/System/Library/Fonts/Avenir Next.ttc"
FONT_HELV = "/System/Library/Fonts/HelveticaNeue.ttc"
FONT_MONO = "/System/Library/Fonts/Menlo.ttc"
FONT_CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"

_FONT_CACHE: dict[tuple[str, int, int], ImageFont.FreeTypeFont] = {}


def get_font(size: int, style: str = "bold") -> ImageFont.FreeTypeFont:
    """Load crisp macOS system font with index selection for bold/mono/cjk."""
    if style == "mono":
        candidates = [(FONT_MONO, 1), (FONT_MONO, 0), (FONT_HELV, 0)]
    elif style == "cjk":
        candidates = [(FONT_CJK, 1), (FONT_CJK, 0)]
    elif style == "regular":
        candidates = [(FONT_SANS, 0), (FONT_HELV, 0)]
    else:  # bold / heavy
        candidates = [(FONT_SANS, 7), (FONT_SANS, 6), (FONT_HELV, 1), (FONT_SANS, 0)]
    for path, idx in candidates:
        key = (path, idx, size)
        if key in _FONT_CACHE:
            return _FONT_CACHE[key]
        if Path(path).exists():
            try:
                f = ImageFont.truetype(path, size=size, index=idx)
                _FONT_CACHE[key] = f
                return f
            except Exception:
                continue
    return ImageFont.load_default()


# -------------------- Easing & Math --------------------

def clamp01(t: float) -> float:
    return 0.0 if t <= 0.0 else (1.0 if t >= 1.0 else t)


def ease_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t: float) -> float:
    t = clamp01(t)
    return t * t * t


def ease_in_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) * 0.5


def ease_out_back(t: float, s: float = 1.45) -> float:
    t = clamp01(t)
    return 1.0 + (s + 1.0) * ((t - 1.0) ** 3) + s * ((t - 1.0) ** 2)


def ease_out_quint(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 5


def envelope(t: float, t_in: float, t_hold_end: float, t_end: float) -> float:
    if t < t_in:
        return ease_out_cubic(t / max(t_in, 1e-5))
    if t <= t_hold_end:
        return 1.0
    return 1.0 - ease_in_cubic((t - t_hold_end) / max(t_end - t_hold_end, 1e-5))


# -------------------- Visual Effects --------------------

def bloom_rgba(img: Image.Image, radius: float = 10.0, intensity: float = 0.72) -> Image.Image:
    """Fast half-res Gaussian bloom keeping clean transparent alpha."""
    w, h = img.size
    small = img.resize((max(1, w // 2), max(1, h // 2)), Image.Resampling.BILINEAR)
    blurred = small.filter(ImageFilter.GaussianBlur(radius=radius * 0.5)).resize((w, h), Image.Resampling.BILINEAR)
    a1 = np.asarray(img, dtype=np.float32)
    a2 = np.asarray(blurred, dtype=np.float32)
    out = np.empty_like(a1)
    out[:, :, :3] = np.clip(a1[:, :, :3] + a2[:, :, :3] * intensity, 0.0, 255.0)
    al1 = a1[:, :, 3] * (1.0 / 255.0)
    al2 = np.clip(a2[:, :, 3] * (intensity / 255.0), 0.0, 1.0)
    out[:, :, 3] = np.clip((1.0 - (1.0 - al1) * (1.0 - al2)) * 255.0, 0.0, 255.0)
    return Image.fromarray(out.astype(np.uint8), mode="RGBA")


def draw_star_poly(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    fill: tuple[int, ...],
    outline: tuple[int, ...] | None = None,
    width: int = 2,
    points: int = 5,
    rot: float = -math.pi / 2.0,
) -> None:
    pts = []
    for i in range(points * 2):
        r = r_outer if i % 2 == 0 else r_inner
        a = rot + math.pi * i / points
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill, outline=outline)
    if outline is not None and width > 1:
        draw.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def draw_heart_poly(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    size: float,
    fill: tuple[int, ...],
    outline: tuple[int, ...] | None = None,
) -> None:
    """Clean geometric heart emblem (strictly abstract symbol, zero body parts)."""
    pts = []
    for k in range(48):
        t = 2.0 * math.pi * k / 48.0
        x = 16.0 * (math.sin(t) ** 3)
        y = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * (size / 17.5), cy + y * (size / 17.5)))
    draw.polygon(pts, fill=fill, outline=outline)


def draw_text_centered(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, ...],
    stroke_width: int = 0,
    stroke_fill: tuple[int, ...] | None = None,
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text(
        (cx - tw * 0.5 - bbox[0], cy - th * 0.5 - bbox[1]),
        text,
        font=font,
        fill=fill,
        stroke_width=stroke_width,
        stroke_fill=stroke_fill,
    )


# -------------------- Dual Encoder (BT.709 H.264 + VP9 Alpha) --------------------

class DualVideoEncoder:
    """Simultaneous BT.709 TV-range H.264 MP4 (pure black bg + optional AAC audio) and VP9 yuva420p Alpha WebM."""

    def __init__(
        self,
        mp4_path: Path,
        w: int,
        h: int,
        fps: int = 60,
        with_webm: bool = False,
        webm_path: Path | None = None,
        wav_path: Path | None = None,
    ) -> None:
        self.mp4_path = mp4_path
        self.webm_path = webm_path if (with_webm and webm_path is not None) else (mp4_path.with_suffix(".webm") if with_webm else None)
        self.w = w
        self.h = h

        mp4_cmd = [
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0",
        ]
        if wav_path is not None:
            mp4_cmd += ["-i", str(wav_path)]
        mp4_cmd += [
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18",
            "-preset", "medium", "-threads", "2",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-movflags", "+faststart",
        ]
        if wav_path is not None:
            mp4_cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest"]
        mp4_cmd.append(str(mp4_path))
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

    def write_rgba(self, img: Image.Image) -> None:
        if img.size != (self.w, self.h):
            img = img.resize((self.w, self.h), Image.Resampling.BILINEAR)
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        if self.p_webm is not None and self.p_webm.stdin is not None:
            self.p_webm.stdin.write(img.tobytes())
        # Fast premultiply onto pure black (0, 0, 0) using numpy
        arr = np.asarray(img, dtype=np.uint16)
        rgb = ((arr[:, :, :3] * arr[:, :, 3:4] + 127) // 255).astype(np.uint8)
        assert self.p_mp4.stdin is not None
        self.p_mp4.stdin.write(rgb.tobytes())

    def write_rgb_bytes(self, raw_rgb: bytes) -> None:
        assert self.p_mp4.stdin is not None
        self.p_mp4.stdin.write(raw_rgb)

    def close(self) -> None:
        if self.p_mp4.stdin is not None:
            self.p_mp4.stdin.close()
        rc1 = self.p_mp4.wait()
        rc2 = 0
        if self.p_webm is not None:
            if self.p_webm.stdin is not None:
                self.p_webm.stdin.close()
            rc2 = self.p_webm.wait()
        if rc1 != 0:
            raise RuntimeError(f"FFmpeg MP4 failed ({rc1}): {self.mp4_path.name}")
        if rc2 != 0:
            raise RuntimeError(f"FFmpeg WebM failed ({rc2}): {self.webm_path}")


# -------------------- Synthesized 48kHz Stereo Pop/Whoosh/Chime SFX --------------------

def write_stereo_wav(path: Path, left: np.ndarray, right: np.ndarray, sr: int = 48000) -> None:
    peak = max(float(np.max(np.abs(left))), float(np.max(np.abs(right))), 1e-6)
    gain = min(0.84 / peak, 1.0)
    l_i16 = np.clip(left * gain * 32767.0, -32767, 32767).astype(np.int16)
    r_i16 = np.clip(right * gain * 32767.0, -32767, 32767).astype(np.int16)
    inter = np.empty(len(l_i16) * 2, dtype=np.int16)
    inter[0::2] = l_i16
    inter[1::2] = r_i16
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(inter.tobytes())


def synth_card_sfx(path: Path, dur: float, cues: list[tuple[float, str, float]], sr: int = 48000, seed: int = 1) -> None:
    """Synthesize crisp stereo UI pop/whoosh/chime/click cues for kinetic cards.
    cues: list of (start_sec, kind, pitch_hz) where kind in {'pop','whoosh','chime','tick','sting','shimmer','out'}.
    """
    n = int(round(dur * sr))
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(seed)

    def add_seg(t0: float, sl: np.ndarray, sr_arr: np.ndarray) -> None:
        i0 = int(round(t0 * sr))
        if i0 >= n or i0 < 0:
            return
        i1 = min(n, i0 + len(sl))
        m = i1 - i0
        left[i0:i1] += sl[:m]
        right[i0:i1] += sr_arr[:m]

    for t0, kind, f0 in cues:
        if kind == "pop":
            m = int(0.14 * sr)
            t = np.arange(m) / sr
            freq = f0 * (0.65 + 1.35 * np.exp(-t * 42.0))
            phase = 2.0 * math.pi * np.cumsum(freq) / sr
            env = (1.0 - np.exp(-t * 320.0)) * np.exp(-t * 34.0)
            sig = (0.78 * np.sin(phase) + 0.22 * np.sin(2.0 * phase)) * env
            add_seg(t0, sig * 0.92, sig * 1.0)
        elif kind == "whoosh" or kind == "out":
            m = int(0.32 * sr)
            t = np.arange(m) / sr
            noise = rng.standard_normal(m)
            # Smooth moving average bandpass envelope
            win = 28
            k_smooth = np.ones(win) / win
            lp = np.convolve(noise, k_smooth, mode="same")
            hp = noise - lp
            shape = np.sin(math.pi * (t / 0.32)) ** 1.5
            pan_l = np.linspace(0.35, 1.0, m) if kind == "whoosh" else np.linspace(1.0, 0.35, m)
            pan_r = np.linspace(1.0, 0.35, m) if kind == "whoosh" else np.linspace(0.35, 1.0, m)
            sub_f = np.linspace(f0 * 0.6, f0 * 1.5, m) if kind == "whoosh" else np.linspace(f0 * 1.4, f0 * 0.55, m)
            sub = 0.22 * np.sin(2.0 * math.pi * np.cumsum(sub_f) / sr)
            body = (0.55 * lp + 0.28 * hp + sub) * shape * 0.72
            add_seg(t0, body * pan_l, body * pan_r)
        elif kind == "chime":
            m = int(0.45 * sr)
            t = np.arange(m) / sr
            env = (1.0 - np.exp(-t * 220.0)) * np.exp(-t * 8.5)
            s1 = np.sin(2.0 * math.pi * f0 * t)
            s2 = 0.42 * np.sin(2.0 * math.pi * (f0 * 1.5) * t + 0.2)
            s3 = 0.25 * np.sin(2.0 * math.pi * (f0 * 2.0) * t)
            add_seg(t0, (s1 + s2 * 0.9 + s3) * env * 0.55, (s1 + s2 * 1.1 + s3 * 0.85) * env * 0.55)
        elif kind == "tick":
            m = int(0.06 * sr)
            t = np.arange(m) / sr
            env = np.exp(-t * 95.0)
            sig = (np.sin(2.0 * math.pi * f0 * t) + 0.35 * rng.standard_normal(m) * np.exp(-t * 180.0)) * env * 0.65
            add_seg(t0, sig, sig * 0.95)
        elif kind == "sting":
            m = int(0.65 * sr)
            t = np.arange(m) / sr
            env = (1.0 - np.exp(-t * 140.0)) * np.exp(-t * 4.5)
            chord_l = (
                0.5 * np.sin(2.0 * math.pi * f0 * t)
                + 0.35 * np.sin(2.0 * math.pi * (f0 * 1.25) * t)
                + 0.30 * np.sin(2.0 * math.pi * (f0 * 1.5) * t)
                + 0.20 * np.sin(2.0 * math.pi * (f0 * 0.5) * t)
            ) * env
            chord_r = (
                0.5 * np.sin(2.0 * math.pi * (f0 * 1.003) * t)
                + 0.35 * np.sin(2.0 * math.pi * (f0 * 1.252) * t)
                + 0.30 * np.sin(2.0 * math.pi * (f0 * 1.498) * t)
                + 0.20 * np.sin(2.0 * math.pi * (f0 * 0.5) * t)
            ) * env
            add_seg(t0, chord_l * 0.62, chord_r * 0.62)
        elif kind == "shimmer":
            m = int(0.55 * sr)
            t = np.arange(m) / sr
            env = np.sin(math.pi * t / 0.55) ** 1.4 * np.exp(-t * 3.0)
            sl = (np.sin(2.0 * math.pi * f0 * t) + 0.5 * np.sin(2.0 * math.pi * f0 * 2.01 * t)) * env * 0.45
            sr_a = (np.sin(2.0 * math.pi * f0 * 1.005 * t) + 0.5 * np.sin(2.0 * math.pi * f0 * 1.99 * t)) * env * 0.45
            add_seg(t0, sl, sr_a)

    write_stereo_wav(path, left, right, sr=sr)


# -------------------- Programmatic Verification --------------------

def ffprobe_info(path: Path, vcodec: str | None = None) -> dict:
    cmd = [FFPROBE, "-v", "error"]
    if vcodec:
        cmd += ["-c:v", vcodec]
    cmd += ["-print_format", "json", "-show_format", "-show_streams", str(path)]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def verify_mp4(
    path: Path,
    exp_wh: tuple[int, int] | None = None,
    exp_fps: int | None = None,
    dur_range: tuple[float, float] = (2.8, 5.3),
    require_audio: bool = False,
) -> list[str]:
    errs: list[str] = []
    if not path.exists() or path.stat().st_size < 4096:
        return [f"Missing/tiny MP4: {path.name}"]
    info = ffprobe_info(path)
    vs = [s for s in info["streams"] if s.get("codec_type") == "video"]
    if not vs:
        return [f"No video stream: {path.name}"]
    v = vs[0]
    if v.get("codec_name") != "h264" or v.get("pix_fmt") != "yuv420p":
        errs.append(f"Bad codec/pix_fmt {path.name}: {v.get('codec_name')} {v.get('pix_fmt')}")
    if exp_wh and (v.get("width"), v.get("height")) != exp_wh:
        errs.append(f"Bad dims {path.name}: {(v.get('width'), v.get('height'))} != {exp_wh}")
    if exp_fps:
        fr = v.get("r_frame_rate", "0/1")
        num, den = map(int, fr.split("/"))
        fps = num / max(den, 1)
        if abs(fps - exp_fps) > 0.5:
            errs.append(f"Bad fps {path.name}: {fps} != {exp_fps}")
    dur = float(info["format"].get("duration", 0))
    if not (dur_range[0] <= dur <= dur_range[1]):
        errs.append(f"Bad dur {path.name}: {dur:.2f}s not in {dur_range}")
    if require_audio:
        aus = [s for s in info["streams"] if s.get("codec_type") == "audio"]
        if not aus or aus[0].get("codec_name") != "aac" or int(aus[0].get("sample_rate", 0)) != 48000 or int(aus[0].get("channels", 0)) != 2:
            errs.append(f"Bad/missing 48kHz stereo AAC audio in {path.name}: {aus}")
    return errs


def verify_webm_alpha(path: Path, exp_wh: tuple[int, int] | None = None) -> list[str]:
    errs: list[str] = []
    if not path.exists() or path.stat().st_size < 4096:
        return [f"Missing/tiny WebM: {path.name}"]
    info = ffprobe_info(path, vcodec="libvpx-vp9")
    vs = [s for s in info["streams"] if s.get("codec_type") == "video"]
    if not vs:
        return [f"No video stream in WebM: {path.name}"]
    v = vs[0]
    if v.get("codec_name") != "vp9" or v.get("pix_fmt") != "yuva420p":
        errs.append(f"WebM missing vp9/yuva420p: {path.name} ({v.get('codec_name')} {v.get('pix_fmt')})")
    if exp_wh and (v.get("width"), v.get("height")) != exp_wh:
        errs.append(f"WebM bad dims: {path.name}")
    return errs


def verify_png_rgba(path: Path, exp_wh: tuple[int, int]) -> list[str]:
    errs: list[str] = []
    if not path.exists() or path.stat().st_size < 4096:
        return [f"Missing/tiny PNG: {path.name}"]
    with Image.open(path) as im:
        if im.size != exp_wh or im.mode != "RGBA":
            return [f"Bad PNG size/mode {path.name}: {im.size} {im.mode}"]
        a = np.asarray(im.getchannel("A"))
        if int(a.min()) != 0 or int(a.max()) <= 180:
            errs.append(f"Bad alpha range {path.name}: min={int(a.min())}, max={int(a.max())}")
    return errs


def verify_glb_bundle(model_dir: Path, stem: str) -> list[str]:
    errs: list[str] = []
    glb = model_dir / f"{stem}.glb"
    if not glb.exists():
        return [f"Missing GLB: {glb.name}"]
    data = glb.read_bytes()
    magic, ver, total = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67 or ver != 2 or total != len(data):
        errs.append(f"Invalid GLB header: {glb.name}")
        return errs
    c0_len, c0_type = struct.unpack_from("<II", data, 12)
    jobj = json.loads(data[20 : 20 + c0_len].decode("utf-8"))
    c1_len, c1_type = struct.unpack_from("<II", data, 20 + c0_len)
    accs = jobj.get("accessors", [])
    if c0_type != 0x4E4F534A or c1_type != 0x004E4942 or len(accs) < 4 or accs[0].get("count", 0) <= 0 or accs[3].get("count", 0) // 3 <= 20:
        errs.append(f"Invalid GLB geometry: {glb.name}")
    for bv in jobj.get("bufferViews", []):
        if bv["byteOffset"] + bv["byteLength"] > c1_len:
            errs.append(f"GLB bufferView OOB: {glb.name}")
    for ext in (".obj", ".mtl", "_preview.png"):
        comp = model_dir / f"{stem}{ext}"
        if not comp.exists() or comp.stat().st_size < 100:
            errs.append(f"Missing companion: {comp.name}")
    prev = model_dir / f"{stem}_preview.png"
    if prev.exists():
        with Image.open(prev) as pim:
            if pim.size != (1024, 1024):
                errs.append(f"Bad preview dims {prev.name}: {pim.size}")
    return errs
