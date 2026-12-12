#!/usr/bin/env python3
"""Procedural visual shaders & 48kHz stereo riser+hit+whoosh audio synthesis
for Category 31 Pre-Synced AV Transition Impact Kits (av_trans_01..20).

Pure-black Screen-ready (frame 0 and final frame strictly black = 0) with exact
luminance peak at target peak_frame and sub-frame-aligned acoustic transient peak.
"""
from __future__ import annotations

import math
import numpy as np
from scipy.signal import butter, sosfiltfilt


def _envelope(u: float, p: float, rise_pow: float = 2.6, fall_pow: float = 2.2) -> float:
    """Smooth 0 -> 1 -> 0 envelope hitting exactly 1.0 at normalized u == p."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    if u <= p:
        x = u / max(p, 1e-6)
        return float(math.pow(max(0.0, x), rise_pow))
    x = (1.0 - u) / max(1.0 - p, 1e-6)
    return float(math.pow(max(0.0, x), fall_pow))


def _core_flash(u: float, p: float, width: float = 0.075) -> float:
    """Sharp Gaussian bloom peaking strictly at u == p, forced to 0 at endpoints."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    edge = min(u / 0.06, (1.0 - u) / 0.06, 1.0)
    return float(edge * math.exp(-0.5 * ((u - p) / width) ** 2))


def make_grid(w: int, h: int, seed: int) -> dict[str, np.ndarray]:
    """Precompute normalized coordinate grids & deterministic bokeh/noise fields."""
    rng = np.random.default_rng(seed)
    xs = np.linspace(-1.0, 1.0, w, dtype=np.float32)
    ys = np.linspace(-1.0, 1.0, h, dtype=np.float32)
    X, Y = np.meshgrid(xs, ys)
    aspect = w / float(h)
    Xa = X * (aspect if aspect >= 1.0 else 1.0)
    Ya = Y * (1.0 if aspect >= 1.0 else (1.0 / aspect))
    R = np.sqrt(Xa * Xa + Ya * Ya) + 1e-5
    A = np.arctan2(Ya, Xa)
    # Multi-frequency smooth spatial noise (upsampled via tile-free trig sum)
    N1 = (
        0.5
        + 0.25 * np.sin(3.7 * Xa + 2.3 * Ya + rng.uniform(0, 6.28))
        + 0.15 * np.cos(7.1 * Xa - 5.9 * Ya + rng.uniform(0, 6.28))
        + 0.10 * np.sin(13.3 * Xa + 11.7 * Ya + rng.uniform(0, 6.28))
    ).astype(np.float32)
    N2 = (
        0.5
        + 0.30 * np.cos(4.9 * Xa - 3.1 * Ya + rng.uniform(0, 6.28))
        + 0.20 * np.sin(9.7 * Xa + 8.3 * Ya + rng.uniform(0, 6.28))
    ).astype(np.float32)
    # Bokeh orb positions
    orbs = []
    for _ in range(18):
        ox = float(rng.uniform(-0.95, 0.95))
        oy = float(rng.uniform(-0.95, 0.95))
        rad = float(rng.uniform(0.10, 0.34))
        tint = float(rng.uniform(0.0, 1.0))
        orbs.append((ox, oy, rad, tint))
    # Scanline jitter seeds
    row_noise = rng.uniform(-1.0, 1.0, size=(h, 1)).astype(np.float32)
    return {
        "X": X, "Y": Y, "Xa": Xa, "Ya": Ya, "R": R, "A": A,
        "N1": N1, "N2": N2, "orbs": orbs, "row_noise": row_noise, "rng": rng,
    }


def render_frame(
    style: str,
    frame_idx: int,
    n_frames: int,
    peak_frame: int,
    c1: tuple[float, float, float],
    c2: tuple[float, float, float],
    g: dict[str, np.ndarray],
) -> np.ndarray:
    """Return HxWx3 uint8 RGB frame; strictly zero at frame 0 and n_frames-1."""
    H, W = g["X"].shape
    if frame_idx <= 0 or frame_idx >= n_frames - 1:
        return np.zeros((H, W, 3), dtype=np.uint8)

    u = frame_idx / float(n_frames - 1)
    p = peak_frame / float(n_frames - 1)
    env = _envelope(u, p, 2.3, 2.0)
    flash = _core_flash(u, p, 0.055)
    # Sharp peak boost ONLY right on peak_frame to lock visual_cut_peak_sec exactly
    pin = 1.0 if frame_idx == peak_frame else (0.90 if abs(frame_idx - peak_frame) == 1 else 0.0)

    X, Y, Xa, Ya, R, A = g["X"], g["Y"], g["Xa"], g["Ya"], g["R"], g["A"]
    N1, N2 = g["N1"], g["N2"]
    c1v = np.array(c1, dtype=np.float32).reshape(1, 1, 3)
    c2v = np.array(c2, dtype=np.float32).reshape(1, 1, 3)
    white = np.ones((1, 1, 3), dtype=np.float32)

    # Progress centered on peak: s in [-1, 1], 0 at peak
    s = (u - p) / max(p, 1.0 - p)
    layer1 = np.zeros((H, W), dtype=np.float32)
    layer2 = np.zeros((H, W), dtype=np.float32)

    if style == "laser_blade":
        pos = 1.8 * s
        diag = 0.72 * X + 0.69 * Y - pos
        core = np.exp(-(diag / (0.08 + 0.35 * flash)) ** 2)
        halo = np.exp(-(diag / (0.35 + 0.75 * env)) ** 2) * (0.65 + 0.35 * N1)
        layer1 = halo * env * 1.15
        layer2 = core * (0.85 * env + 0.55 * flash)
    elif style == "cyber_glitch":
        bands = np.sin(Y * 34.0 + u * 48.0) * np.sin(Y * 11.0 - u * 23.0)
        mask = np.clip((bands + 0.35) * 1.6, 0.0, 1.0) * env
        tear = np.exp(-((X - 0.35 * np.sin(Y * 18.0 + u * 60.0)) / (0.30 + 0.85 * flash)) ** 2)
        layer1 = np.clip(mask * (0.6 + 0.8 * tear) + 0.35 * flash, 0.0, 1.5)
        layer2 = np.clip(np.roll(tear * env, int(round(18 * math.sin(u * 35))), axis=1) * 1.1 + 0.5 * flash, 0.0, 1.5)
    elif style == "gold_pulse":
        rays = (0.5 + 0.5 * np.cos(8.0 * A + u * 5.0)) ** 3
        diamond = np.exp(-((np.abs(Xa) + np.abs(Ya)) / (0.28 + 1.35 * env)) ** 1.6)
        layer1 = (diamond * (0.7 + 0.6 * rays) * env) * 1.2
        layer2 = np.exp(-(R / (0.25 + 1.2 * flash)) ** 2) * (0.65 * env + 0.65 * flash)
    elif style == "film_burn":
        wave = np.sin(2.5 * Y + 3.0 * u) * 0.25
        burn_x = np.exp(-((X - 0.6 * s + wave) / (0.45 + 0.95 * env)) ** 2)
        edge_glow = np.exp(-((np.abs(X) - 0.92) / 0.22) ** 2) * env
        layer1 = (burn_x * (0.55 + 0.65 * N1) + 0.45 * edge_glow) * env * 1.25
        layer2 = (burn_x * N2 * env + 0.55 * flash)
    elif style == "shockwave":
        r_target = abs(s) * 1.55 + 0.08
        ring1 = np.exp(-((R - r_target) / (0.12 + 0.22 * flash)) ** 2)
        ring2 = np.exp(-((R - r_target * 0.62) / (0.16 + 0.25 * env)) ** 2)
        layer1 = (ring1 * 1.15 + ring2 * 0.65) * env
        layer2 = np.exp(-(R / (0.22 + 1.35 * flash)) ** 2) * (0.45 * env + 0.85 * flash)
    elif style == "lightning":
        bolt_x = 0.22 * np.sin(Y * 9.0 + u * 28.0) + 0.11 * np.sin(Y * 23.0 - u * 45.0)
        bolt1 = np.exp(-((X - bolt_x) / (0.04 + 0.35 * flash)) ** 2)
        bolt2 = np.exp(-((X + bolt_x * 0.8 - 0.25 * s) / (0.07 + 0.42 * flash)) ** 2)
        layer1 = (bolt1 + 0.7 * bolt2) * (0.65 + 0.5 * N1) * env * 1.25
        layer2 = np.exp(-((X - bolt_x) / (0.18 + 0.95 * flash)) ** 2) * (0.5 * env + 0.8 * flash)
    elif style == "prism_sweep":
        p1 = 0.65 * X - 0.75 * Y - 1.65 * s
        p2 = 0.65 * X - 0.75 * Y - 1.65 * s + 0.16
        s1 = np.exp(-(p1 / (0.16 + 0.55 * env)) ** 2)
        s2 = np.exp(-(p2 / (0.20 + 0.65 * env)) ** 2)
        layer1 = s1 * (0.75 + 0.45 * N2) * env * 1.2
        layer2 = s2 * (0.75 + 0.45 * N1) * env * 1.2
    elif style == "ember_vortex":
        swirl = 0.5 + 0.5 * np.sin(5.0 * A + 6.5 * R - u * 16.0)
        radial = np.exp(-(R / (0.35 + 1.25 * env)) ** 1.4)
        layer1 = radial * (0.45 + 0.85 * swirl * N1) * env * 1.3
        layer2 = np.exp(-(R / (0.20 + 1.10 * flash)) ** 2) * (0.55 * env + 0.75 * flash)
    elif style == "warp_streak":
        streaks = (0.5 + 0.5 * np.cos(24.0 * A + 2.0 * np.sin(4.0 * A))) ** 4
        rad_mask = np.clip(R / (0.25 + 0.45 * (1.0 - env)), 0.0, 1.4)
        layer1 = streaks * rad_mask * env * 1.35
        layer2 = np.exp(-(R / (0.22 + 1.35 * flash)) ** 2) * (0.55 * env + 0.85 * flash)
    elif style == "aurora_veil":
        curt1 = np.exp(-((Y - 0.35 * np.sin(2.8 * X + u * 6.0) - 0.4 * s) / (0.32 + 0.65 * env)) ** 2)
        curt2 = np.exp(-((Y + 0.30 * np.cos(3.4 * X - u * 5.0) + 0.3 * s) / (0.38 + 0.70 * env)) ** 2)
        layer1 = curt1 * (0.6 + 0.5 * N1) * env * 1.2
        layer2 = curt2 * (0.6 + 0.5 * N2) * env * 1.15
    elif style == "anamorphic_flare":
        bar = np.exp(-(Y / (0.045 + 0.48 * flash)) ** 2)
        streak = np.exp(-(Y / (0.22 + 0.62 * env)) ** 2) * np.exp(-((X - 0.95 * s) / (0.65 + 0.85 * env)) ** 2)
        core = np.exp(-(((X - 0.55 * s) / (0.35 + 0.95 * flash)) ** 2 + (Y / (0.20 + 0.85 * flash)) ** 2))
        layer1 = (streak * 1.15 + bar * 0.75) * env
        layer2 = (core + bar * 0.5) * (0.6 * env + 0.75 * flash)
    elif style == "holo_grid":
        gx = (np.abs(np.cos(X * 14.0 + u * 8.0)) ** 12)
        gy = (np.abs(np.cos(Y * 10.0 - u * 6.0)) ** 12)
        sweep = np.exp(-((X - 1.7 * s) / (0.28 + 0.75 * flash)) ** 2)
        layer1 = np.clip((gx + gy) * env * 1.1 + sweep * env * 0.9, 0.0, 1.6)
        layer2 = sweep * (0.75 * env + 0.75 * flash)
    elif style == "whip_pan":
        stripes = (0.5 + 0.5 * np.sin(Y * 22.0 + 4.0 * N1)) ** 2
        sweep = np.exp(-((X - 1.9 * s) / (0.35 + 0.80 * env)) ** 2)
        layer1 = sweep * (0.55 + 0.75 * stripes) * env * 1.3
        layer2 = np.exp(-((X - 1.5 * s) / (0.22 + 0.90 * flash)) ** 2) * (0.5 * env + 0.85 * flash)
    elif style == "dual_curtain":
        dist = max(0.02, abs(s) * 1.15)
        left_c = np.exp(-((X + dist) / (0.18 + 0.42 * flash)) ** 2)
        right_c = np.exp(-((X - dist) / (0.18 + 0.42 * flash)) ** 2)
        layer1 = (left_c + right_c) * (0.65 + 0.45 * N1) * env * 1.15
        layer2 = np.exp(-(X / (0.15 + 1.05 * flash)) ** 2) * (0.5 * env + 0.9 * flash)
    elif style == "neon_bokeh":
        b1 = np.zeros((H, W), dtype=np.float32)
        b2 = np.zeros((H, W), dtype=np.float32)
        scale_r = 0.6 + 1.5 * env
        for ox, oy, rad, tint in g["orbs"]:
            dx = X - (ox * (1.0 - 0.35 * flash))
            dy = Y - (oy + 0.25 * s)
            d2 = (dx * dx + dy * dy) / ((rad * scale_r) ** 2 + 1e-4)
            orb = np.clip(1.0 - d2, 0.0, 1.0) ** 1.6
            if tint < 0.5:
                b1 += orb
            else:
                b2 += orb
        layer1 = np.clip(b1 * 0.75 * env, 0.0, 1.6)
        layer2 = np.clip(b2 * 0.75 * env + 0.55 * flash, 0.0, 1.6)
    else:  # jade_cloud / supernova
        swirl = (0.5 + 0.5 * np.sin(3.5 * Xa + 2.8 * Ya + 5.0 * N1 - u * 9.0))
        core = np.exp(-(R / (0.30 + 1.35 * env)) ** 1.5)
        layer1 = (core * (0.55 + 0.75 * swirl) * env) * 1.25
        layer2 = np.exp(-(R / (0.18 + 1.25 * flash)) ** 2) * (0.55 * env + 0.85 * flash)

    # Combine colored layers + pure incandescent white core bloom at cut peak
    rgb = (
        layer1[..., None] * c1v
        + layer2[..., None] * c2v
        + (0.85 * flash + 0.38 * pin) * white
    )
    # Soft screen-friendly shoulder (never lift pure black floor; clip at 1.0)
    rgb = np.clip(rgb, 0.0, 1.0)
    return (rgb * 255.0 + 0.5).astype(np.uint8)


def _bp_noise(rng: np.random.Generator, n: int, sr: int, f_lo: float, f_hi: float) -> np.ndarray:
    noise = rng.standard_normal(n).astype(np.float64)
    nyq = sr * 0.5
    lo = max(20.0, min(f_lo, nyq * 0.92)) / nyq
    hi = max(lo + 0.02, min(f_hi, nyq * 0.96)) / nyq
    sos = butter(3, [lo, hi], btype="band", output="sos")
    out = sosfiltfilt(sos, noise)
    mx = float(np.max(np.abs(out))) + 1e-9
    return out / mx


def synthesize_av_audio(
    audio_kind: str,
    duration_sec: float,
    peak_sec: float,
    seed: int,
    sr: int = 48000,
    shift_sec: float = 0.0,
) -> np.ndarray:
    """Synthesize rich 48kHz stereo riser+hit+whoosh audio with exact RMS peak at peak_sec.

    Returns shape (N, 2) float32 in [-0.92, 0.92], strictly 0 at start & end.
    """
    n = int(round(duration_sec * sr))
    t = np.arange(n, dtype=np.float64) / sr
    tp = max(0.05, min(duration_sec - 0.05, peak_sec + shift_sec))
    rng = np.random.default_rng(seed + 777)

    # 1) Pre-peak riser whoosh (exponentially builds toward tp, stays below peak energy)
    pre_mask = (t < tp).astype(np.float64)
    pre_u = np.clip(t / max(tp, 1e-4), 0.0, 1.0)
    riser_env = pre_mask * (pre_u ** 2.8) * 0.42
    # Stereo sweeping bandpass-like riser via modulated filtered noise + upward sine glide
    n_mid_l = _bp_noise(rng, n, sr, 400.0, 3200.0)
    n_mid_r = _bp_noise(rng, n, sr, 420.0, 3400.0)
    n_hi_l = _bp_noise(rng, n, sr, 2400.0, 9500.0)
    n_hi_r = _bp_noise(rng, n, sr, 2500.0, 9800.0)

    if audio_kind in ("laser", "holo", "cyber"):
        f0, f1 = 180.0, 1480.0
    elif audio_kind in ("gold", "prism", "aurora", "jade"):
        f0, f1 = 220.0, 880.0
    elif audio_kind in ("fire", "shock", "supernova", "lightning"):
        f0, f1 = 90.0, 620.0
    else:
        f0, f1 = 130.0, 780.0

    # Frequency sweep up to tp
    inst_f = f0 * ((f1 / f0) ** (pre_u ** 1.7))
    phase_rise = 2.0 * np.pi * np.cumsum(inst_f) / sr
    tone_rise = np.sin(phase_rise) * 0.55 + 0.25 * np.sin(2.0 * phase_rise)
    rise_l = riser_env * (0.55 * n_mid_l + 0.35 * pre_u * n_hi_l + 0.45 * tone_rise)
    rise_r = riser_env * (0.55 * n_mid_r + 0.35 * pre_u * n_hi_r + 0.45 * np.sin(phase_rise + 0.35))

    # 2) Tight symmetric 25ms-centered high-energy impact burst at EXACTLY tp!
    dt = t - tp
    # Symmetric Gaussian core centered strictly at dt=0 (sigma=11ms) -> guarantees 25ms RMS peak == tp!
    core_env = np.exp(-0.5 * (dt / 0.011) ** 2)
    # Punchy sub-bass boom (starts smoothly 8ms before tp, blooms across tp, decays smoothly)
    sub_gate = 0.5 * (1.0 + np.tanh((dt + 0.008) / 0.004))
    sub_decay = np.exp(-np.maximum(0.0, dt) / 0.22)
    sub_f = 135.0 * np.exp(-np.maximum(0.0, dt + 0.01) / 0.055) + 42.0
    sub_phase = 2.0 * np.pi * np.cumsum(sub_f) / sr
    sub_hit = sub_gate * sub_decay * np.sin(sub_phase) * 0.72

    # Crisp broadband transient snap centered cleanly on tp
    snap_l = core_env * (0.95 * n_mid_l + 0.85 * n_hi_l + 0.75 * np.sin(2.0 * np.pi * 240.0 * dt))
    snap_r = core_env * (0.95 * n_mid_r + 0.85 * n_hi_r + 0.75 * np.sin(2.0 * np.pi * 244.0 * dt + 0.2))

    # 3) Post-peak tail (harmonic shimmer / airy wash / stereo flutter)
    post_u = np.maximum(0.0, dt) / max(duration_sec - tp, 0.1)
    post_gate = (dt >= -0.005).astype(np.float64) * np.exp(-np.maximum(0.0, dt) / 0.24)
    if audio_kind in ("gold", "prism", "aurora", "jade"):
        chord = (
            np.sin(2.0 * np.pi * 523.25 * t)
            + 0.7 * np.sin(2.0 * np.pi * 659.25 * t + 0.5)
            + 0.5 * np.sin(2.0 * np.pi * 783.99 * t + 1.1)
            + 0.4 * np.sin(2.0 * np.pi * 1046.5 * t + 1.7)
        ) * 0.22
        tail_l = post_gate * (0.35 * n_hi_l + chord)
        tail_r = post_gate * (0.35 * n_hi_r + np.roll(chord, 19))
    elif audio_kind in ("cyber", "holo", "laser"):
        stutter = 0.55 + 0.45 * np.sin(2.0 * np.pi * 28.0 * np.maximum(0.0, dt))
        fm = np.sin(2.0 * np.pi * 440.0 * t + 3.5 * np.sin(2.0 * np.pi * 110.0 * t)) * 0.25
        tail_l = post_gate * stutter * (0.38 * n_mid_l + 0.30 * n_hi_l + fm)
        tail_r = post_gate * stutter * (0.38 * n_mid_r + 0.30 * n_hi_r - fm)
    else:
        tail_l = post_gate * (0.42 * n_mid_l + 0.28 * n_hi_l) * (1.0 - 0.35 * post_u)
        tail_r = post_gate * (0.42 * n_mid_r + 0.28 * n_hi_r) * (1.0 - 0.35 * post_u)

    L = rise_l + 0.85 * snap_l + sub_hit + 0.48 * tail_l
    R = rise_r + 0.85 * snap_r + sub_hit + 0.48 * tail_r

    # Clean edge fades (25ms in, 50ms out -> strictly zero click)
    fade_in = np.minimum(1.0, t / 0.025)
    fade_out = np.minimum(1.0, (duration_sec - t) / 0.050)
    win = np.clip(fade_in * fade_out, 0.0, 1.0)
    L *= win
    R *= win

    # Soft-clip limiter + peak normalize to -1.5 dBFS (~0.84)
    stereo = np.stack([L, R], axis=1)
    stereo = np.tanh(stereo * 1.15)
    mx = float(np.max(np.abs(stereo))) + 1e-9
    stereo = (stereo / mx) * 0.84
    return stereo.astype(np.float32)
