#!/usr/bin/env python3
"""Shared synthesis & 5-section structured score engine for V11 Full Tracks (track_01..24).
Strictly instrumental / ZERO human voices or speech. 48kHz 16-bit stereo + 192k MP3.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from scipy import signal

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_audio_pack import (
    SR,
    add_stereo_reverb,
    midi_to_hz,
    place,
    save_stereo_wav,
    synth_fm_epiano,
    synth_hihat,
    synth_karplus_pluck,
    synth_kick,
    synth_saw_bass,
    synth_snare_clap,
    synth_warm_pad,
)
from build_v3_audio_3d_luts import (
    butter_band,
    butter_high,
    butter_low,
    synth_acoustic_guitar,
    synth_bamboo_dizi,
    synth_bowed_string,
    synth_shimmer_pad,
    synth_supersaw_stab,
    synth_woodblock,
    wav_to_mp3_v3,
)
from build_v4_audio_pack2 import synth_conga, synth_guqin_note, synth_marimba, synth_upright_pizz
from build_v5_audio_pack3 import (
    synth_cinema_piano,
    synth_crash_cymbal,
    synth_distorted_power_chord,
    synth_erhu,
)
from build_v6_audio_pack4 import synth_clav_stab, synth_funk_slap_bass, synth_reese_bass
from build_v7_audio_pack5 import synth_808_glide, synth_pipe_organ, synth_ukulele_strum
from build_v8_audio_pack6 import synth_crystal_bowl, synth_music_box

FULL_DIR = ROOT / "02_audio_音频素材" / "full_tracks_完整结构长配乐_60s"


def _apply_filt(x: np.ndarray, ba: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    b, a = ba
    if x.ndim == 2:
        return np.stack([signal.lfilter(b, a, x[:, 0]), signal.lfilter(b, a, x[:, 1])], axis=-1)
    return signal.lfilter(b, a, x)


def synth_brass_horn(midi: float, dur: float, brightness: float = 1.0) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    f0 = midi_to_hz(midi)
    vib = 1.0 + 0.004 * np.sin(2.0 * math.pi * 4.8 * t) * np.clip((t - 0.18) / 0.35, 0.0, 1.0)
    ph = 2.0 * math.pi * np.cumsum(f0 * vib) / SR
    sig = np.zeros(n, dtype=np.float64)
    for k in range(1, 8):
        if k * f0 > SR * 0.42:
            break
        w = (1.0 / (k ** 1.05)) * (brightness ** (0.3 * (k - 1)))
        sig += w * np.sin(k * ph + 0.15 * k)
    atk = 1.0 - np.exp(-t / 0.085)
    rel = np.clip((dur - t) / min(0.28, dur * 0.3), 0.0, 1.0)
    env = atk * (0.72 + 0.28 * np.exp(-t * 1.4)) * rel
    sig = _apply_filt(sig * env, butter_low(min(3200.0 * brightness, 7200.0), 2))
    return np.tanh(sig * 1.15) * 0.72


def synth_cello_solo(midi: float, dur: float, vib_hz: float = 5.1) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    f0 = midi_to_hz(midi)
    vib_d = np.clip((t - 0.22) / 0.45, 0.0, 1.0)
    vib = 1.0 + 0.0085 * vib_d * np.sin(2.0 * math.pi * vib_hz * t)
    ph = 2.0 * math.pi * np.cumsum(f0 * vib) / SR
    sig = (
        1.00 * np.sin(ph)
        + 0.62 * np.sin(2.0 * ph + 0.3)
        + 0.38 * np.sin(3.0 * ph + 0.7)
        + 0.22 * np.sin(4.0 * ph + 1.1)
        + 0.12 * np.sin(5.0 * ph)
        + 0.06 * np.sin(6.0 * ph)
    )
    atk = 1.0 - np.exp(-t / 0.11)
    rel = np.clip((dur - t) / min(0.32, dur * 0.35), 0.0, 1.0)
    sig = _apply_filt(sig, butter_low(2400.0, 2))
    return sig * atk * rel * 0.55


def synth_taiko(dur: float = 0.68, pitch_hz: float = 68.0, rim: bool = False) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(int(pitch_hz * 17) + (7 if rim else 0))
    freq = pitch_hz * (1.0 + 0.95 * np.exp(-t * 22.0))
    ph = 2.0 * math.pi * np.cumsum(freq) / SR
    body = (np.sin(ph) + 0.35 * np.sin(1.59 * ph) * np.exp(-t * 8.0)) * np.exp(-t * 4.8)
    slap = _apply_filt(rng.standard_normal(n), butter_band(350.0, 2200.0, 2)) * np.exp(-t * 36.0) * 0.55
    if rim:
        stick = np.sin(2.0 * math.pi * 1120.0 * t) * np.exp(-t * 48.0) * 0.65
        return np.tanh((body * 0.45 + slap + stick) * 1.4)
    return np.tanh((body * 1.25 + slap) * 1.35)


def synth_gong(dur: float = 3.6, base_hz: float = 112.0, seed: int = 1) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(seed)
    ratios = [1.0, 1.41, 1.73, 2.24, 2.86, 3.61, 4.48, 5.91]
    sig = np.zeros(n, dtype=np.float64)
    for i, r in enumerate(ratios):
        f = base_hz * r
        dc = 0.65 + 0.42 * i
        w = 1.0 / (1.0 + 0.35 * i)
        sig += w * np.sin(2.0 * math.pi * f * t + 0.5 * np.sin(2.0 * math.pi * (1.2 + 0.3 * i) * t)) * np.exp(-t * dc)
    wash = _apply_filt(rng.standard_normal(n), butter_band(420.0, 5200.0, 2)) * np.exp(-t * 1.5) * 0.42
    bloom = (1.0 - np.exp(-t / 0.035)) * (0.65 + 0.35 * (1.0 - np.exp(-t / 0.45)))
    rel = np.clip((dur - t) / min(0.5, dur * 0.25), 0.0, 1.0)
    return np.tanh((sig * 0.42 + wash) * bloom * rel)


def synth_timpani(midi: float = 43.0, dur: float = 1.0) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    f0 = midi_to_hz(midi)
    freq = f0 * (1.0 + 0.14 * np.exp(-t * 28.0))
    ph = 2.0 * math.pi * np.cumsum(freq) / SR
    sig = (np.sin(ph) + 0.42 * np.sin(1.50 * ph) * np.exp(-t * 5.0) + 0.18 * np.sin(2.0 * ph) * np.exp(-t * 9.0)) * np.exp(-t * 3.4)
    return np.tanh(sig * 1.25) * 0.85


def synth_riser(dur: float = 2.4, lo: float = 180.0, hi: float = 4200.0, seed: int = 1) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    u = t / max(dur, 1e-6)
    rng = np.random.default_rng(seed)
    w_l = rng.standard_normal(n)
    w_r = rng.standard_normal(n)
    lo_l = _apply_filt(w_l, butter_band(lo, lo * 3.5, 2))
    hi_l = _apply_filt(w_l, butter_band(hi * 0.45, hi, 2))
    lo_r = _apply_filt(w_r, butter_band(lo, lo * 3.5, 2))
    hi_r = _apply_filt(w_r, butter_band(hi * 0.45, hi, 2))
    sub = np.sin(2.0 * math.pi * np.cumsum(55.0 * (2.5 ** (u ** 1.7))) / SR) * 0.35
    env = (u ** 2.1) * np.clip((dur - t) / 0.04, 0.0, 1.0)
    l_ch = ((1.0 - u) * lo_l + u * hi_l + sub) * env
    r_ch = ((1.0 - u) * lo_r + u * hi_r + sub) * env
    return np.stack([l_ch, r_ch], axis=-1) * 0.55


def synth_sub_impact(dur: float = 1.9, f0: float = 115.0, f1: float = 34.0, seed: int = 1) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(seed)
    freq = f1 + (f0 - f1) * np.exp(-t * 14.0)
    sub = np.sin(2.0 * math.pi * np.cumsum(freq) / SR) * np.exp(-t * 2.1)
    punch = _apply_filt(rng.standard_normal(n), butter_band(180.0, 2800.0, 2)) * np.exp(-t * 22.0) * 0.6
    tail = _apply_filt(rng.standard_normal(n), butter_low(420.0, 2)) * np.exp(-t * 2.8) * 0.35
    l_ch = np.tanh((sub + punch + tail) * 1.25)
    r_ch = np.tanh((sub + punch * 0.95 + np.roll(tail, 240)) * 1.25)
    return np.stack([l_ch, r_ch], axis=-1) * 0.85


def synth_ride_cymbal(dur: float = 0.55, bell: bool = False, seed: int = 1) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(seed)
    wash = _apply_filt(rng.standard_normal(n), butter_band(5200.0, 12800.0, 2)) * np.exp(-t * (6.5 if bell else 9.0)) * 0.32
    ping_f = 2480.0 if bell else 4120.0
    ping = (np.sin(2.0 * math.pi * ping_f * t) + 0.45 * np.sin(2.0 * math.pi * ping_f * 1.48 * t)) * np.exp(-t * 18.0) * (0.28 if bell else 0.14)
    return wash + ping


def synth_rim_tick(dur: float = 0.065, freq: float = 1480.0, seed: int = 1) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(seed)
    click = np.sin(2.0 * math.pi * freq * t) * np.exp(-t * 72.0)
    nz = _apply_filt(rng.standard_normal(n), butter_band(1200.0, 5500.0, 2)) * np.exp(-t * 95.0) * 0.45
    return (click + nz) * 0.65


def synth_shaker(dur: float = 0.085, seed: int = 1) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(seed)
    env = np.sin(math.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.5
    return _apply_filt(rng.standard_normal(n), butter_band(4800.0, 13500.0, 2)) * env * 0.34


def synth_drone_pad(midis: list[float], dur: float, dark: bool = True) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    l_ch = np.zeros(n, dtype=np.float64)
    r_ch = np.zeros(n, dtype=np.float64)
    for i, m in enumerate(midis):
        f = midi_to_hz(m)
        det = 1.003 + 0.0012 * (i % 3)
        lfo = 0.72 + 0.28 * np.sin(2.0 * math.pi * (0.14 + 0.05 * i) * t + i)
        l_ch += (np.sin(2.0 * math.pi * f * t) + 0.35 * np.sin(2.0 * math.pi * f * 2.0 * t)) * lfo
        r_ch += (np.sin(2.0 * math.pi * f * det * t + 0.4) + 0.35 * np.sin(2.0 * math.pi * f * det * 2.0 * t)) * lfo
    env = (1.0 - np.exp(-t / 0.45)) * np.clip((dur - t) / min(0.65, dur * 0.25), 0.0, 1.0)
    cut = 950.0 if dark else 2600.0
    st = _apply_filt(np.stack([l_ch, r_ch], axis=-1), butter_low(cut, 2))
    return st * env[:, None] * (0.28 / max(len(midis), 1))


def synth_harp_gliss(midis: list[float], dur: float = 1.3, pan_from: float = -0.6, pan_to: float = 0.6, seed: int = 1) -> np.ndarray:
    n = max(16, int(dur * SR))
    buf = np.zeros((n, 2), dtype=np.float64)
    step = (dur * 0.62) / max(len(midis), 1)
    for idx, m in enumerate(midis):
        pl = synth_karplus_pluck(m, min(1.1, dur - idx * step + 0.15), brightness=0.996, seed=seed + idx)
        pan = pan_from + (pan_to - pan_from) * (idx / max(len(midis) - 1, 1))
        place(buf, pl, idx * step, gain=0.38, pan=pan)
    return buf


def synth_voice(kind: str, midi: float, dur: float, seed: int = 1) -> np.ndarray:
    """Unified melodic/harmonic voice dispatcher."""
    if kind == "piano":
        return synth_cinema_piano(midi, dur, vel=0.88)
    if kind == "epiano":
        return synth_fm_epiano(midi, dur, vel=0.82)
    if kind == "guitar":
        return synth_acoustic_guitar(midi, dur, seed=seed)
    if kind == "guzheng":
        return synth_karplus_pluck(midi, dur, brightness=0.995, seed=seed)
    if kind == "pluck":
        return synth_karplus_pluck(midi, dur, brightness=0.991, seed=seed)
    if kind == "dizi":
        return synth_bamboo_dizi(midi, dur, seed=seed)
    if kind == "erhu":
        return synth_erhu(midi, dur)
    if kind == "guqin":
        return synth_guqin_note(midi, dur, slide_semitones=0.0, harmonic=(seed % 3 == 0))
    if kind == "bowed":
        return synth_bowed_string(midi, dur, tremolo_hz=0.0, accent=0.82)
    if kind == "tremolo":
        return synth_bowed_string(midi, dur, tremolo_hz=8.5, accent=0.85)
    if kind == "cello":
        return synth_cello_solo(midi, dur)
    if kind == "brass":
        return synth_brass_horn(midi, dur, brightness=1.05)
    if kind == "marimba":
        return synth_marimba(midi, dur)
    if kind == "pizz":
        return synth_upright_pizz(midi, dur)
    if kind == "musicbox":
        return synth_music_box(midi, dur)
    if kind == "bowl":
        return synth_crystal_bowl(midi, dur)
    if kind == "sawlead":
        return synth_supersaw_stab([midi, midi + 12], dur, cutoff_hz=3200.0)
    if kind == "power":
        return synth_distorted_power_chord(midi, dur, seed=seed)
    return synth_cinema_piano(midi, dur, vel=0.8)


def place_drums_bar(buf: np.ndarray, t0: float, beat: float, style: str, intensity: float, bar_idx: int, seed: int) -> None:
    """Render 1 bar (4 beats) of genre-specific percussion scaled by section intensity (0..1.2)."""
    if intensity <= 0.05:
        return
    hi = intensity > 0.85
    if style == "urban":
        for b in [0.0, 1.5, 2.5]:
            place(buf, synth_kick(0.35, 118.0, 42.0), t0 + b * beat, gain=0.68 * intensity)
        for b in [1.0, 3.0]:
            place(buf, synth_snare_clap(0.20, seed=seed + bar_idx), t0 + b * beat, gain=0.45 * intensity, pan=-0.06)
        step = 0.5 if hi else 1.0
        for i in range(int(4.0 / step)):
            place(buf, synth_hihat(0.06, open_hat=(hi and i == 7), seed=seed + i), t0 + i * step * beat, gain=0.30 * intensity, pan=0.18)
    elif style == "ticking":
        for i in range(8 if hi else 4):
            f = 1650.0 if (i % 2 == 0) else 1240.0
            place(buf, synth_rim_tick(0.055, f, seed + i), t0 + i * (0.5 if hi else 1.0) * beat, gain=0.42 * intensity, pan=0.22 if i % 2 else -0.22)
        if intensity >= 0.65:
            place(buf, synth_kick(0.32, 96.0, 40.0), t0, gain=0.58 * intensity)
            place(buf, synth_woodblock(0.07, 740.0), t0 + 2.0 * beat, gain=0.35 * intensity, pan=0.12)
        if hi:
            place(buf, synth_timpani(43, 0.7), t0 + 3.0 * beat, gain=0.48 * intensity, pan=-0.15)
    elif style == "epic":
        for b in [0.0, 1.5, 2.0, 3.5] if hi else [0.0, 2.0]:
            place(buf, synth_taiko(0.55, 64.0), t0 + b * beat, gain=0.72 * intensity)
        for b in [1.0, 3.0]:
            place(buf, synth_snare_clap(0.24, seed=seed + bar_idx), t0 + b * beat, gain=0.52 * intensity)
            place(buf, synth_taiko(0.32, 118.0, rim=True), t0 + b * beat, gain=0.42 * intensity, pan=0.25)
        if hi:
            for i in range(8):
                place(buf, synth_shaker(0.06, seed + i), t0 + i * 0.5 * beat, gain=0.32 * intensity, pan=-0.25)
    elif style == "wuxia":
        pat = [0.0, 0.75, 1.5, 2.0, 2.75, 3.5] if hi else [0.0, 1.5, 2.0, 3.0]
        for j, b in enumerate(pat):
            place(buf, synth_taiko(0.52, 62.0 if j % 2 == 0 else 86.0, rim=(j % 3 == 2)), t0 + b * beat, gain=0.70 * intensity, pan=-0.15 + 0.3 * (j % 2))
        for b in [1.0, 2.5, 3.5]:
            place(buf, synth_woodblock(0.075, 860.0), t0 + b * beat, gain=0.42 * intensity, pan=0.28)
    elif style == "synthwave":
        for b in [0.0, 1.0, 2.0, 3.0]:
            place(buf, synth_kick(0.36, 132.0, 44.0), t0 + b * beat, gain=0.72 * intensity)
        for b in [1.0, 3.0]:
            place(buf, synth_snare_clap(0.32, seed=seed + bar_idx), t0 + b * beat, gain=0.62 * intensity)
        for i in range(8):
            place(buf, synth_hihat(0.07, open_hat=(i % 4 == 2 and hi), seed=seed + i), t0 + i * 0.5 * beat, gain=0.34 * intensity, pan=0.20)
    elif style == "house":
        for b in [0.0, 1.0, 2.0, 3.0]:
            place(buf, synth_kick(0.32, 128.0, 46.0), t0 + b * beat, gain=0.68 * intensity)
        for b in [1.0, 3.0]:
            place(buf, synth_snare_clap(0.18, seed=seed + bar_idx), t0 + b * beat, gain=0.46 * intensity, pan=0.05)
        for i in range(8):
            place(buf, synth_hihat(0.07, open_hat=(i % 2 == 1), seed=seed + i), t0 + i * 0.5 * beat, gain=(0.36 if i % 2 else 0.18) * intensity, pan=-0.18)
    elif style == "funk":
        for b in [0.0, 0.75, 2.0, 2.75]:
            place(buf, synth_kick(0.28, 126.0, 48.0), t0 + b * beat, gain=0.68 * intensity)
        for b in [1.0, 3.0]:
            place(buf, synth_snare_clap(0.19, seed=seed + bar_idx), t0 + b * beat, gain=0.56 * intensity)
        for i in range(16 if hi else 8):
            st = 0.25 if hi else 0.5
            place(buf, synth_hihat(0.05, open_hat=(i == 6), seed=seed + i), t0 + i * st * beat, gain=0.28 * intensity, pan=0.22)
    elif style == "jazz":
        place(buf, synth_kick(0.32, 92.0, 46.0), t0, gain=0.38 * intensity)
        for b in [0.0, 1.0, 1.66, 2.0, 3.0, 3.66]:
            place(buf, synth_ride_cymbal(0.38, bell=(b in (1.0, 3.0)), seed=seed + int(b * 10)), t0 + b * beat, gain=0.38 * intensity, pan=0.28)
        for b in [1.0, 3.0]:
            place(buf, synth_shaker(0.09, seed=seed + int(b)), t0 + b * beat, gain=0.30 * intensity, pan=-0.22)
    elif style == "acoustic":
        place(buf, synth_kick(0.30, 98.0, 48.0), t0, gain=0.46 * intensity)
        place(buf, synth_kick(0.28, 96.0, 48.0), t0 + 2.5 * beat, gain=0.38 * intensity)
        for b, f in [(1.0, 210.0), (2.0, 260.0), (3.0, 195.0), (3.5, 240.0)]:
            place(buf, synth_conga(0.20, f), t0 + b * beat, gain=0.40 * intensity, pan=-0.20 if b < 2 else 0.20)
        for i in range(8):
            place(buf, synth_shaker(0.07, seed + i), t0 + i * 0.5 * beat, gain=0.26 * intensity, pan=0.24)
    elif style == "rock":
        for b in [0.0, 0.5, 2.0, 2.5, 3.5] if hi else [0.0, 2.0, 2.5]:
            place(buf, synth_kick(0.34, 140.0, 44.0), t0 + b * beat, gain=0.76 * intensity)
        for b in [1.0, 3.0]:
            place(buf, synth_snare_clap(0.25, seed=seed + bar_idx), t0 + b * beat, gain=0.68 * intensity)
        for i in range(8):
            place(buf, synth_hihat(0.08, open_hat=(hi and i % 2 == 0), seed=seed + i), t0 + i * 0.5 * beat, gain=0.40 * intensity, pan=-0.16)
    elif style == "comedy":
        for b, f in [(0.0, 680.0), (1.0, 880.0), (2.0, 720.0), (3.0, 960.0), (3.5, 1080.0)]:
            place(buf, synth_woodblock(0.065, f), t0 + b * beat, gain=0.40 * intensity, pan=-0.25 + 0.15 * b)
        place(buf, synth_kick(0.24, 110.0, 52.0), t0, gain=0.42 * intensity)
        place(buf, synth_shaker(0.06, seed=seed), t0 + 1.5 * beat, gain=0.26 * intensity, pan=0.25)
    elif style == "sparse":
        place(buf, synth_timpani(41, 0.95), t0, gain=0.46 * intensity)
        if hi:
            place(buf, synth_taiko(0.65, 58.0), t0 + 2.0 * beat, gain=0.52 * intensity)


def render_structured_track(spec: dict) -> tuple[np.ndarray, float]:
    """Render a 48-60s 5-section structured instrumental score with clear dynamic arc."""
    bpm = float(spec["bpm"])
    dur_s = float(spec["dur_s"])
    seed = int(spec["seed"])
    beat = 60.0 / bpm
    bar_s = 4.0 * beat
    # Partition bars into 5 sections: Intro (~8s), Main Groove (~16s), Breakdown (~12s), Climax (~16s), Clean Tail (~4-8s)
    total_bars = max(12, int((dur_s - 2.4) / bar_s))
    b_intro = max(2, round(8.0 / bar_s))
    b_groove = max(4, round(16.0 / bar_s))
    b_break = max(3, round(12.0 / bar_s))
    b_climax = max(4, total_bars - b_intro - b_groove - b_break - 1)
    if b_intro + b_groove + b_break + b_climax >= total_bars:
        b_climax = max(3, total_bars - b_intro - b_groove - b_break - 1)
    sec_starts = (0, b_intro, b_intro + b_groove, b_intro + b_groove + b_break, b_intro + b_groove + b_break + b_climax)

    n = int(round(dur_s * SR))
    buf = np.zeros((n, 2), dtype=np.float64)

    chords_g = spec["chords_groove"]
    chords_b = spec["chords_break"]
    chords_c = spec.get("chords_climax", chords_g)
    outro_chord = spec["outro_chord"]
    pad_kind = spec.get("pad_kind", "warm")
    bass_kind = spec.get("bass_kind", "saw")
    arp_kind = spec.get("arp_kind", "pluck")
    lead_kind = spec["lead_kind"]
    break_kind = spec.get("break_kind", lead_kind)
    counter_kind = spec.get("counter_kind", "bowed")
    drum_style = spec.get("drum_style", "urban")
    mel_a = spec["melody_a"]
    mel_b = spec["melody_break"]
    mel_c = spec["melody_climax"]

    def _pad(notes: list[float], d: float) -> np.ndarray:
        if pad_kind == "shimmer":
            return synth_shimmer_pad(notes, d)
        if pad_kind == "organ":
            return synth_pipe_organ(notes, d)
        if pad_kind == "drone":
            return synth_drone_pad(notes, d, dark=True)
        if pad_kind == "bright_drone":
            return synth_drone_pad(notes, d, dark=False)
        return synth_warm_pad(notes, d)

    def _bass(root: float, d: float, idx: int) -> np.ndarray:
        if bass_kind == "reese":
            return synth_reese_bass(root, d, cutoff_hz=640.0)
        if bass_kind == "808":
            return synth_808_glide(root, root, d)
        if bass_kind == "funk":
            return synth_funk_slap_bass(root, min(d, 0.35), pop=(idx % 2 == 1))
        if bass_kind == "pizz":
            return synth_upright_pizz(root, min(d, 0.7))
        if bass_kind == "cello":
            return synth_cello_solo(root, d)
        if bass_kind == "power":
            return synth_distorted_power_chord(root, d, seed=seed + idx)
        return synth_saw_bass(root, d, cutoff_hz=520.0)

    def _place_phrase(phrase: list[tuple[float, float, float]], kind: str, t_base: float, gain: float, pan: float, octave_shift: int = 0) -> None:
        for k, (bt, m, db) in enumerate(phrase):
            t_ev = t_base + bt * beat
            if t_ev >= dur_s - 0.8:
                continue
            sig = synth_voice(kind, m + octave_shift, max(0.14, db * beat), seed=seed + k * 7)
            place(buf, sig, t_ev, gain=gain, pan=pan)

    # 1. Render bar-by-bar harmonic + rhythmic backbone across Intro -> Groove -> Breakdown -> Climax
    for bar in range(sec_starts[4]):
        t0 = bar * bar_s
        if bar < sec_starts[1]:
            sec, local = "intro", bar
            ch = chords_g[local % len(chords_g)]
            energy = 0.42 + 0.18 * (local / max(b_intro, 1))
        elif bar < sec_starts[2]:
            sec, local = "groove", bar - sec_starts[1]
            ch = chords_g[local % len(chords_g)]
            energy = 0.78
        elif bar < sec_starts[3]:
            sec, local = "break", bar - sec_starts[2]
            ch = chords_b[local % len(chords_b)]
            energy = 0.50
        else:
            sec, local = "climax", bar - sec_starts[3]
            ch = chords_c[local % len(chords_c)]
            energy = 1.05

        root = ch[0]
        # Pad bed
        pad_g = 0.28 if sec == "intro" else (0.32 if sec == "groove" else (0.38 if sec == "break" else 0.44))
        place(buf, _pad([n + 12 for n in ch], bar_s * 1.08), t0, gain=pad_g)

        # Bass foundation
        if sec in ("groove", "climax") or (sec == "intro" and local >= b_intro - 1):
            b_steps = [0.0, 2.0] if bass_kind in ("saw", "reese", "808", "cello") else [0.0, 1.0, 2.0, 3.0]
            if sec == "climax" and bass_kind in ("saw", "funk", "pizz", "power"):
                b_steps = [0.0, 0.75, 1.5, 2.0, 3.0] if bass_kind == "funk" else [0.0, 1.0, 2.0, 3.0]
            for j, bs in enumerate(b_steps):
                n_m = root - 12 if (root >= 48 and bass_kind != "cello") else root
                if bass_kind == "pizz" and j in (1, 3):
                    n_m += 7 if j == 1 else 5
                place(buf, _bass(n_m, beat * (1.8 if len(b_steps) == 2 else 0.85), bar * 8 + j), t0 + bs * beat, gain=0.42 * energy, pan=-0.06)
        elif sec == "break" and local % 2 == 0:
            place(buf, synth_cello_solo(root - 12 if root >= 48 else root, bar_s * 1.8), t0, gain=0.30, pan=-0.08)

        # Arp / rhythmic chord comping
        arp_notes = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24]
        if arp_kind == "clav":
            for bs in ([0.5, 1.5, 2.5, 3.5] if sec in ("groove", "climax") else [0.5, 2.5]):
                place(buf, synth_clav_stab([x + 12 for x in ch], 0.16), t0 + bs * beat, gain=0.34 * energy, pan=0.22)
        elif arp_kind == "ukulele":
            for j, bs in enumerate([0.0, 1.0, 1.5, 2.5, 3.0]):
                if sec == "break" and j > 1:
                    continue
                place(buf, synth_ukulele_strum([x + 12 for x in ch], 0.45, up=(j % 2 == 1), seed=seed + bar * 5 + j), t0 + bs * beat, gain=0.38 * energy, pan=0.22)
        elif arp_kind != "none":
            step_cnt = 8 if sec in ("groove", "climax") else 4
            for i in range(step_cnt):
                m_arp = arp_notes[(i + bar) % len(arp_notes)]
                sig_a = synth_voice(arp_kind, m_arp, min(0.85, beat * 1.1), seed=seed + bar * 13 + i)
                pan_a = -0.35 + 0.70 * (i / max(step_cnt - 1, 1))
                place(buf, sig_a, t0 + i * (4.0 / step_cnt) * beat, gain=(0.24 if sec == "break" else 0.30) * energy, pan=pan_a)

        # Drums / percussion per section
        if sec == "intro":
            if local >= b_intro // 2:
                place_drums_bar(buf, t0, beat, drum_style, 0.36, bar, seed + bar)
        elif sec == "groove":
            place_drums_bar(buf, t0, beat, drum_style, 0.76, bar, seed + bar)
        elif sec == "break":
            if drum_style in ("ticking", "jazz", "wuxia"):
                place_drums_bar(buf, t0, beat, drum_style, 0.34, bar, seed + bar)
        else:
            place_drums_bar(buf, t0, beat, drum_style, 1.04, bar, seed + bar)

        # Climax harmonic reinforcement (counter strings/brass/supersaw)
        if sec == "climax":
            if counter_kind == "supersaw":
                place(buf, synth_supersaw_stab([x + 12 for x in ch], bar_s * 0.92, cutoff_hz=3800.0), t0, gain=0.28)
            else:
                for ci, cn in enumerate(ch[:2]):
                    place(buf, synth_voice(counter_kind, cn + 12, bar_s * 0.95, seed=seed + bar + ci), t0, gain=0.28, pan=-0.32 if ci == 0 else 0.32)

    # 2. Melodic storytelling across sections (Intro motif -> Main Theme -> Breakdown Solo -> Climax Soar)
    _place_phrase(mel_a[: max(2, len(mel_a) // 2)], lead_kind, sec_starts[0] * bar_s + bar_s, gain=0.32, pan=0.06)
    g_bars = sec_starts[2] - sec_starts[1]
    for rep in range(max(1, g_bars // 4)):
        _place_phrase(mel_a, lead_kind, (sec_starts[1] + rep * 4) * bar_s, gain=0.50, pan=0.08)
    _place_phrase(mel_b, break_kind, sec_starts[2] * bar_s, gain=0.52, pan=-0.06)
    c_bars = sec_starts[4] - sec_starts[3]
    for rep in range(max(1, c_bars // 4)):
        _place_phrase(mel_c, lead_kind, (sec_starts[3] + rep * 4) * bar_s, gain=0.58, pan=0.04, octave_shift=spec.get("climax_oct", 0))
        if rep == 1:
            _place_phrase(mel_c, counter_kind, (sec_starts[3] + rep * 4) * bar_s, gain=0.34, pan=-0.26, octave_shift=0)

    # 3. Section transitions (risers, crashes, sub-impacts, glissandos)
    t_groove = sec_starts[1] * bar_s
    t_break = sec_starts[2] * bar_s
    t_climax = sec_starts[3] * bar_s
    t_outro = sec_starts[4] * bar_s
    fx_mode = spec.get("fx_mode", "cinema")
    if fx_mode != "zen":
        place(buf, synth_riser(min(2.0, bar_s), 220.0, 3200.0, seed=seed + 1), max(0.0, t_groove - min(2.0, bar_s)), gain=0.36)
        place(buf, synth_riser(min(3.2, bar_s * 1.5), 160.0, 4800.0, seed=seed + 2), max(0.0, t_climax - min(3.2, bar_s * 1.5)), gain=0.56)
        place(buf, synth_sub_impact(1.8, 118.0, 34.0, seed=seed + 3), t_climax, gain=0.68 if fx_mode == "cinema" else 0.42)
        place(buf, synth_crash_cymbal(1.6, seed=seed + 4), t_climax, gain=0.45, pan=0.12)
        place(buf, synth_crash_cymbal(1.2, seed=seed + 5), t_groove, gain=0.28, pan=-0.12)
    if fx_mode == "ancient":
        place(buf, synth_gong(3.2, 118.0, seed=seed + 6), t_climax, gain=0.55)
        place(buf, synth_harp_gliss([outro_chord[0] + k for k in (12, 14, 17, 19, 21, 24, 26, 29)], 1.3, seed=seed + 7), max(0.0, t_break - 1.2), gain=0.48)
    elif fx_mode == "zen":
        place(buf, synth_crystal_bowl(outro_chord[0] + 12, 5.5), t_groove, gain=0.38)
        place(buf, synth_crystal_bowl(outro_chord[0] + 19, 6.0), t_climax, gain=0.46)

    # 4. Section 5: Clean Tail Ending (resolved tonic chord + solo farewell + natural reverb decay)
    rem_s = max(2.2, dur_s - t_outro - 0.4)
    place(buf, _pad([x + 12 for x in outro_chord], rem_s), t_outro, gain=0.42)
    place(buf, synth_voice(lead_kind, outro_chord[0] + 24, min(rem_s, 3.6), seed=seed + 99), t_outro, gain=0.46, pan=0.05)
    place(buf, synth_cello_solo(outro_chord[0], min(rem_s, 3.8)), t_outro, gain=0.38, pan=-0.05)
    if fx_mode == "ancient":
        place(buf, synth_gong(min(rem_s, 4.2), 108.0, seed=seed + 88), t_outro, gain=0.46)
    elif fx_mode == "cinema":
        place(buf, synth_sub_impact(min(rem_s, 2.2), 90.0, 36.0, seed=seed + 89), t_outro, gain=0.42)

    # Optional custom track hook
    if "hook" in spec and callable(spec["hook"]):
        spec["hook"](buf, {"bpm": bpm, "beat": beat, "bar_s": bar_s, "dur_s": dur_s, "sec_starts": sec_starts})

    # Reverb + smooth clean ending fade (last 1.8s)
    wet = float(spec.get("reverb_wet", 0.28))
    decay_s = float(spec.get("reverb_decay", 1.5))
    out = add_stereo_reverb(buf, wet=wet, decay_s=decay_s)
    if "warm_lp" in spec:
        out = _apply_filt(out, butter_low(float(spec["warm_lp"]), 2))
    tail_fade = min(int(1.6 * SR), n // 6)
    if tail_fade > 1:
        ramp = np.linspace(1.0, 0.0, tail_fade) ** 1.6
        out[-tail_fade:] *= ramp[:, None]
    return out, dur_s


def export_full_track(name: str, spec: dict) -> tuple[str, float, float]:
    FULL_DIR.mkdir(parents=True, exist_ok=True)
    audio, dur_s = render_structured_track(spec)
    wp = FULL_DIR / f"{name}.wav"
    mp = FULL_DIR / f"{name}.mp3"
    save_stereo_wav(wp, audio, target_db=-1.5)
    wav_to_mp3_v3(wp, mp)
    rms = float(np.sqrt(np.mean((audio / max(float(np.max(np.abs(audio))), 1e-8) * 0.84) ** 2)))
    return name, dur_s, rms
