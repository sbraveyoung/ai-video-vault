#!/usr/bin/env python3
"""Build V3 universal non-vocal audio (bgm_11..16, amb_09..14, sfx_23..34),
blank RGBA PNG overlays (ui_19..26), 3D models (model_11..16), and 33^3 .cube LUTs (lut_11..15).

Strictly ZERO people, ZERO human vocals/speech, ZERO fixed text in overlays.
"""

from __future__ import annotations

import json
import math
import struct
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import signal

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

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
from build_overlays_and_luts import (
    apply_rounded_mask,
    make_gradient_rect,
    s_curve,
    write_cube_lut,
)
from build_3d_models import (
    MeshBuilder,
    export_glb,
    export_obj_mtl,
    render_preview_png,
    transform_points,
)

FFMPEG_BIN = "/opt/homebrew/bin/ffmpeg"
FFPROBE_BIN = "/opt/homebrew/bin/ffprobe"

BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"
AMB_DIR = ROOT / "02_audio_音频素材" / "ambience_自然环境底噪"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"
OVERLAY_DIR = ROOT / "01_images_图片素材" / "overlays_UI贴纸与字幕条_透明PNG"
MODEL_DIR = ROOT / "05_3d_models_3D模型"
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"


# ==================== AUDIO HELPERS ====================


def wav_to_mp3_v3(wav_path: Path, mp3_path: Path) -> None:
    subprocess.run(
        [
            FFMPEG_BIN,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(wav_path),
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            "-ar",
            str(SR),
            str(mp3_path),
        ],
        check=True,
    )


def make_loop_crossfade(buf: np.ndarray, target_dur_s: float, xfade_s: float = 1.2) -> np.ndarray:
    """Fold tail beyond target_dur_s smoothly into the beginning for seamless looping."""
    target_n = int(round(target_dur_s * SR))
    if buf.shape[0] <= target_n:
        return buf[:target_n]
    extra = min(buf.shape[0] - target_n, int(round(xfade_s * SR)))
    out = buf[:target_n].copy()
    if extra > 4:
        tail = buf[target_n : target_n + extra]
        # Equal-power crossfade
        u = np.linspace(0.0, 1.0, extra, dtype=np.float64)[:, None]
        w_in = np.sin(0.5 * math.pi * u)
        w_out = np.cos(0.5 * math.pi * u)
        out[:extra] = out[:extra] * w_in + tail * w_out
    return out


def butter_band(low_hz: float, high_hz: float, order: int = 2):
    nyq = SR * 0.5
    lo = max(1e-4, min(0.98, low_hz / nyq))
    hi = max(lo + 1e-3, min(0.99, high_hz / nyq))
    return signal.butter(order, [lo, hi], btype="band")


def butter_low(cut_hz: float, order: int = 2):
    return signal.butter(order, max(1e-4, min(0.99, cut_hz / (SR * 0.5))), btype="low")


def butter_high(cut_hz: float, order: int = 2):
    return signal.butter(order, max(1e-4, min(0.99, cut_hz / (SR * 0.5))), btype="high")


def synth_shimmer_pad(midis: list[float], dur: float) -> np.ndarray:
    """Ethereal deep-sea / cosmic shimmer synth pad with octave harmonic sheen."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros((n, 2), dtype=np.float64)
    att = np.clip(t / min(1.2, dur * 0.35), 0.0, 1.0) ** 1.5
    rel = np.clip((dur - t) / min(1.2, dur * 0.35), 0.0, 1.0) ** 1.5
    env = att * rel
    for idx, m in enumerate(midis):
        f = midi_to_hz(m)
        lfo = 0.004 * np.sin(2.0 * math.pi * (0.18 + 0.05 * idx) * t + idx)
        for det, pan, harm in [(-0.005, -0.65, 1.0), (0.0, 0.0, 1.0), (0.005, 0.65, 2.0)]:
            ff = f * harm * (1.0 + det + lfo)
            ph = 2.0 * math.pi * np.cumsum(ff) / SR
            amp = 0.65 if harm == 1.0 else 0.20
            sig = amp * (0.75 * np.sin(ph) + 0.20 * np.sin(2.0 * ph) + 0.08 * np.sin(3.0 * ph))
            out[:, 0] += sig * math.sqrt(0.5 * (1.0 - pan))
            out[:, 1] += sig * math.sqrt(0.5 * (1.0 + pan))
    b, a = butter_low(2800.0, order=2)
    out[:, 0] = signal.lfilter(b, a, out[:, 0]) * env / max(len(midis) * 2.2, 1.0)
    out[:, 1] = signal.lfilter(b, a, out[:, 1]) * env / max(len(midis) * 2.2, 1.0)
    return out


def synth_bowed_string(midi: float, dur: float, tremolo_hz: float = 0.0, accent: float = 0.8) -> np.ndarray:
    """Expressive classical bowed string voice (violin/viola/cello) with optional suspense tremolo."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    vib = 1.0 + 0.0055 * np.sin(2.0 * math.pi * 5.2 * t) * np.clip(t / 0.25, 0.0, 1.0)
    ph = 2.0 * math.pi * np.cumsum(f * vib) / SR
    # Rich saw-like bowed harmonic spectrum
    sig = np.zeros(n, dtype=np.float64)
    for k in range(1, 10):
        sig += ((-1.0) ** (k + 1)) * (0.75 / (k ** 0.92)) * np.sin(k * ph)
    # Violin/cello wooden body resonance shaping
    b_lp, a_lp = butter_low(min(4400.0, f * 9.5), order=2)
    sig = signal.lfilter(b_lp, a_lp, sig)
    att = np.clip(t / min(0.09, dur * 0.25), 0.0, 1.0) ** 1.1
    rel = np.clip((dur - t) / min(0.08, dur * 0.25), 0.0, 1.0)
    env = att * rel
    if tremolo_hz > 0.0:
        env = env * (0.68 + 0.32 * np.sin(2.0 * math.pi * tremolo_hz * t))
    return sig * env * accent * 0.42


def synth_bamboo_dizi(midi: float, dur: float, seed: int = 1) -> np.ndarray:
    """Bright Jiangnan Dizi bamboo flute with subtle membrane buzz & vibrato."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f0 = midi_to_hz(midi)
    vib = 1.0 + 0.007 * np.sin(2.0 * math.pi * 5.5 * t) * np.clip(t / 0.22, 0.0, 1.0)
    ph = 2.0 * math.pi * np.cumsum(f0 * vib) / SR
    tone = 0.65 * np.sin(ph) + 0.26 * np.sin(2.0 * ph) + 0.11 * np.sin(3.0 * ph) + 0.05 * np.sin(4.0 * ph)
    b, a = butter_band(max(300.0, f0 * 0.8), min(8200.0, f0 * 4.5), order=2)
    breath = signal.lfilter(b, a, rng.standard_normal(n)) * 0.12
    env = (np.clip(t / 0.07, 0.0, 1.0) ** 1.1) * np.clip((dur - t) / 0.12, 0.0, 1.0)
    return (tone + breath) * env * 0.42


def synth_supersaw_stab(midis: list[float], dur: float, cutoff_hz: float = 3600.0) -> np.ndarray:
    """Punchy electronic supersaw chord stab for sports/EDM tracks."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros((n, 2), dtype=np.float64)
    for m in midis:
        f = midi_to_hz(m)
        for det, pan in [(-0.009, -0.7), (-0.003, -0.25), (0.003, 0.25), (0.009, 0.7)]:
            ph = 2.0 * math.pi * f * (1.0 + det) * t
            saw = sum((0.6 / k) * np.sin(k * ph) for k in range(1, 8))
            out[:, 0] += saw * math.sqrt(0.5 * (1.0 - pan))
            out[:, 1] += saw * math.sqrt(0.5 * (1.0 + pan))
    b, a = butter_low(cutoff_hz, order=2)
    env = (1.0 - np.exp(-t * 220.0)) * np.exp(-t * (2.6 / max(dur, 0.15))) * np.clip((dur - t) / 0.03, 0.0, 1.0)
    out[:, 0] = signal.lfilter(b, a, out[:, 0]) * env / max(len(midis) * 3.0, 1.0)
    out[:, 1] = signal.lfilter(b, a, out[:, 1]) * env / max(len(midis) * 3.0, 1.0)
    return out


def synth_acoustic_guitar(midi: float, dur: float, seed: int = 1) -> np.ndarray:
    """Warm fingerpicked acoustic guitar note with wooden soundhole body warmth."""
    raw = synth_karplus_pluck(midi, dur, brightness=0.9965, seed=seed)
    # Soften harsh pluck brightness & add warm wood body around 220-450Hz
    b_lp, a_lp = butter_low(3800.0, order=2)
    b_body, a_body = butter_band(160.0, 520.0, order=2)
    warm = signal.lfilter(b_lp, a_lp, raw) + 0.35 * signal.lfilter(b_body, a_body, raw)
    return warm * 0.95


def synth_woodblock(dur: float = 0.08, freq: float = 920.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = (
        np.sin(2.0 * math.pi * freq * t) * np.exp(-t * 58.0)
        + 0.45 * np.sin(2.0 * math.pi * freq * 1.62 * t) * np.exp(-t * 85.0)
    )
    return sig * (1.0 - np.exp(-t * 800.0)) * 0.55


# ==================== 1. 6 NEW INSTRUMENTAL LOOPABLE BGMs (bgm_11..bgm_16) ====================


def build_v3_bgms() -> None:
    # BGM 11: Deep Sea Meditation Ethereal Synth (68 BPM, 18s)
    bpm, dur = 68.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.5) * SR), 2), dtype=np.float64)
    prog = [
        ([45, 52, 57, 60, 64], 33, [72, 76, 79]),  # Am9
        ([41, 48, 53, 57, 60], 29, [69, 72, 76]),  # Fmaj7
        ([48, 55, 60, 64, 67], 36, [74, 76, 79]),  # Cmaj7
        ([43, 50, 55, 59, 62], 31, [71, 74, 76]),  # G6
    ]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        ch, root, bells = prog[bar % 4]
        place(buf, synth_shimmer_pad(ch, 4.4 * beat), t0, gain=0.68)
        # Deep oceanic sub sine pulse
        sub_n = int(4.2 * beat * SR)
        st = np.arange(sub_n, dtype=np.float64) / SR
        sub = np.sin(2.0 * math.pi * midi_to_hz(root) * st) * np.sin(math.pi * st / (4.2 * beat)) ** 0.8
        place(buf, sub, t0, gain=0.34, pan=0.0)
        # Crystal underwater bell harmonics
        for idx, bn in enumerate(bells):
            bt = t0 + (0.5 + idx * 1.25) * beat
            if bt < dur + 0.4:
                cn = int(2.6 * SR)
                ct = np.arange(cn, dtype=np.float64) / SR
                f = midi_to_hz(bn)
                bell = (
                    0.75 * np.sin(2.0 * math.pi * f * ct) * np.exp(-ct * 1.45)
                    + 0.25 * np.sin(2.0 * math.pi * f * 2.0 * ct) * np.exp(-ct * 2.4)
                ) * (1.0 - np.exp(-ct * 50.0))
                place(buf, bell, bt, gain=0.28, pan=-0.45 + idx * 0.45)
    out = add_stereo_reverb(buf, wet=0.52, decay_s=2.4)
    out = make_loop_crossfade(out, dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_11_深海冥想空灵合成器_68bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 12: High-Energy Sports Beat-Sync Electronic Drums (136 BPM, 16s)
    bpm, dur = 136.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    prog = [
        ([52, 55, 59, 64], 40, [76, 74, 71, 76]),  # Em
        ([48, 52, 55, 60], 36, [72, 71, 67, 72]),  # C
        ([55, 59, 62, 67], 43, [74, 76, 79, 76]),  # G
        ([50, 54, 57, 62], 38, [74, 71, 69, 66]),  # D
    ]
    for bar in range(10):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, lead = prog[bar % 4]
        # Four-on-the-floor punchy workout kick + syncopated kick pickups
        for kb, g in [(0.0, 0.96), (1.0, 0.90), (2.0, 0.96), (2.75, 0.62), (3.0, 0.90), (3.5, 0.68)]:
            place(buf, synth_kick(0.28, 165.0, 44.0), t0 + kb * beat, gain=g)
        # Heavy snare/clap on 2 & 4
        for sb in (1.0, 3.0):
            place(buf, synth_snare_clap(0.20, seed=1200 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.80)
        # Driving 16th hi-hats with open hat lift
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            is_open = s16 in (6, 14)
            place(buf, synth_hihat(0.08 if is_open else 0.038, is_open, seed=1240 + bar * 16 + s16), st, gain=0.26 if s16 % 2 == 0 else 0.14, pan=-0.35 if s16 % 2 else 0.35)
        # Pumping octave bassline
        for e in range(8):
            st = t0 + e * 0.5 * beat
            note_b = root + (12 if e % 2 == 1 else 0)
            place(buf, synth_saw_bass(note_b, 0.42 * beat, cutoff_hz=880.0), st, gain=0.58)
        # Rhythmic supersaw brass-like stabs
        for pos_b, sdur in [(0.0, 0.65), (0.75, 0.45), (1.5, 0.55), (2.5, 0.65), (3.25, 0.45)]:
            place(buf, synth_supersaw_stab(ch, sdur * beat, cutoff_hz=4200.0), t0 + pos_b * beat, gain=0.62)
        # Bright cut-through lead synth hook
        for idx, ln in enumerate(lead):
            place(buf, synth_fm_epiano(ln, 0.55 * beat, 0.92), t0 + idx * beat, gain=0.54, pan=0.25 if idx % 2 else -0.25)
    out = add_stereo_reverb(buf, wet=0.20, decay_s=0.8)
    out = make_loop_crossfade(out, dur, xfade_s=0.6)
    p = BGM_DIR / "bgm_12_热血运动卡点电子鼓_136bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 13: Classical String Quartet Suspense & Tension (104 BPM, 16s)
    bpm, dur = 104.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.2) * SR), 2), dtype=np.float64)
    # Dark D harmonic minor tension progression: Dm -> Bb -> Gm -> A7(b9)
    prog = [
        (38, [50, 53, 57], [69, 70, 69, 65]),
        (34, [46, 50, 53], [70, 69, 67, 65]),
        (43, [50, 55, 58], [67, 70, 74, 73]),
        (33, [49, 52, 58], [73, 74, 76, 73]),
    ]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.3:
            break
        cello_r, viola_ch, vln_mel = prog[bar % 4]
        # Relentless cello spiccato 8th-note ostinato (center-right)
        for e in range(8):
            st = t0 + e * 0.5 * beat
            n_m = cello_r + (7 if e in (3, 6) else (12 if e == 7 else 0))
            acc = 0.95 if e % 2 == 0 else 0.65
            place(buf, synth_bowed_string(n_m, 0.38 * beat, tremolo_hz=0.0, accent=acc), st, gain=0.72, pan=0.28)
        # Viola tense sustained tremolo dyad (center-left)
        for vn in viola_ch:
            place(buf, synth_bowed_string(vn, 3.95 * beat, tremolo_hz=11.5, accent=0.55), t0, gain=0.45, pan=-0.28)
        # First Violin dramatic melodic suspense motif (left)
        for idx, mn in enumerate(vln_mel):
            mt = t0 + idx * beat
            place(buf, synth_bowed_string(mn, 0.92 * beat, tremolo_hz=8.5 if bar >= 4 else 0.0, accent=0.82), mt, gain=0.66, pan=-0.52)
        # Second Violin sharp pizzicato punctuation (right)
        for p_idx, pb in enumerate([0.5, 1.5, 2.5, 3.5]):
            pt = t0 + pb * beat
            pizz = synth_karplus_pluck(viola_ch[p_idx % len(viola_ch)] + 12, 0.42, brightness=0.986, seed=1300 + bar * 8 + p_idx)
            place(buf, pizz, pt, gain=0.55, pan=0.48)
    out = add_stereo_reverb(buf, wet=0.40, decay_s=1.6)
    out = make_loop_crossfade(out, dur, xfade_s=0.9)
    p = BGM_DIR / "bgm_13_古典弦乐悬疑紧张四重奏_104bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 14: Jiangnan Silk & Bamboo Pipa Light Lively Tune (108 BPM, 16s)
    bpm, dur = 108.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.2) * SR), 2), dtype=np.float64)
    # G pentatonic / E minor Jiangnan folk feel (E, G, A, B, D)
    pipa_bars = [
        [64, 67, 69, 71, 74, 71, 69, 67],
        [69, 71, 74, 76, 74, 71, 69, 64],
        [67, 69, 71, 74, 76, 79, 76, 74],
        [71, 69, 67, 64, 67, 69, 67, 64],
    ]
    dizi_bars = [
        [(0.0, 76, 1.0), (1.0, 79, 0.5), (1.5, 76, 0.5), (2.0, 74, 1.0), (3.0, 71, 1.0)],
        [(0.0, 74, 1.5), (1.5, 76, 0.5), (2.0, 79, 1.0), (3.0, 76, 1.0)],
        [(0.0, 81, 1.0), (1.0, 79, 1.0), (2.0, 76, 1.0), (3.0, 74, 1.0)],
        [(0.0, 76, 1.5), (1.5, 74, 0.5), (2.0, 71, 2.0)],
    ]
    chords = [[52, 59, 64], [55, 62, 67], [57, 64, 69], [52, 59, 64]]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.3:
            break
        # Soft silk string background pad
        place(buf, synth_warm_pad(chords[bar % 4], 4.2 * beat), t0, gain=0.28)
        # Bright crisp Pipa plucked 8th-note motif + lunzhi micro-roll on beat 1
        pnotes = pipa_bars[bar % 4]
        for idx, pn in enumerate(pnotes):
            nt = t0 + idx * 0.5 * beat
            pluck = synth_karplus_pluck(pn, 0.65, brightness=0.994, seed=1400 + bar * 10 + idx)
            place(buf, pluck, nt, gain=0.72, pan=-0.34 + 0.08 * idx)
            if idx == 0:
                for k in range(3):
                    tr = synth_karplus_pluck(pn + 12, 0.25, brightness=0.991, seed=1490 + bar * 4 + k)
                    place(buf, tr, nt + k * 0.045, gain=0.30, pan=-0.2)
        # Lively Jiangnan Dizi bamboo flute melody
        for off, dn, ddur in dizi_bars[bar % 4]:
            place(buf, synth_bamboo_dizi(dn, ddur * beat, seed=1550 + bar * 8 + int(off * 2)), t0 + off * beat, gain=0.62, pan=0.24)
        # Light traditional Bangzi woodblock rhythmic pulse
        for wb, wf, wg in [(0.0, 840.0, 0.42), (1.0, 1080.0, 0.32), (2.0, 860.0, 0.40), (2.5, 1140.0, 0.26), (3.0, 1080.0, 0.34)]:
            place(buf, synth_woodblock(0.075, wf), t0 + wb * beat, gain=wg, pan=0.35 if wb % 2 else -0.15)
    out = add_stereo_reverb(buf, wet=0.32, decay_s=1.25)
    out = make_loop_crossfade(out, dur, xfade_s=0.8)
    p = BGM_DIR / "bgm_14_江南丝竹琵琶轻快小调_108bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 15: Futuristic Tech Minimalist Pulse Groove (122 BPM, 16s)
    bpm, dur = 122.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # Clean F# minor minimalist chord cycle
    prog = [
        ([54, 61, 66, 69], 42, [66, 69, 73, 76, 73, 69]),
        ([50, 57, 62, 66], 38, [62, 66, 69, 73, 69, 66]),
        ([57, 64, 69, 73], 45, [69, 73, 76, 81, 76, 73]),
        ([52, 59, 64, 68], 40, [64, 68, 71, 76, 71, 68]),
    ]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, arp = prog[bar % 4]
        place(buf, synth_shimmer_pad(ch, 4.1 * beat), t0, gain=0.30)
        # Tight precision minimalist kick + micro-click groove
        for b_i in range(4):
            bt = t0 + b_i * beat
            place(buf, synth_kick(0.24, 122.0, 46.0), bt, gain=0.76)
            if b_i in (1, 3):
                place(buf, synth_woodblock(0.04, 1520.0), bt, gain=0.45, pan=0.18 if b_i == 1 else -0.18)
        # Clean pulsing sine-sub bass on offbeats + downbeat
        for e in range(8):
            st = t0 + e * 0.5 * beat
            gain_b = 0.38 if e % 2 == 0 else 0.64
            place(buf, synth_saw_bass(root, 0.40 * beat, cutoff_hz=420.0), st, gain=gain_b)
        # Polyrhythmic crystal ping-pong 16th pulses
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            if s16 % 3 in (0, 2):
                note = arp[s16 % len(arp)] + (12 if (s16 // 8) % 2 else 0)
                pan = -0.58 if s16 % 2 == 0 else 0.58
                place(buf, synth_fm_epiano(note, 0.28, 0.72), st, gain=0.46, pan=pan)
            if s16 % 2 == 1:
                place(buf, synth_hihat(0.03, False, seed=1500 + bar * 16 + s16), st, gain=0.16, pan=-0.42 if s16 % 4 == 1 else 0.42)
    out = add_stereo_reverb(buf, wet=0.28, decay_s=1.1)
    out = make_loop_crossfade(out, dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_15_未来科技极简脉冲律动_122bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 16: Warm Acoustic Guitar Travel Arpeggio Chords (96 BPM, 16s)
    bpm, dur = 96.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.2) * SR), 2), dtype=np.float64)
    # Warm G major travel progression: G -> D/F# -> Em7 -> Cadd9
    prog = [
        ([43, 50, 55, 59, 62, 67], 43, [71, 74, 71, 67]),
        ([42, 50, 57, 62, 66, 69], 42, [69, 71, 69, 66]),
        ([40, 47, 52, 55, 59, 64], 40, [67, 71, 74, 71]),
        ([48, 52, 55, 62, 64, 67], 36, [72, 71, 67, 69]),
    ]
    finger_pattern = [0, 2, 3, 4, 5, 4, 3, 2]
    for bar in range(7):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.3:
            break
        strings, root, mel = prog[bar % 4]
        # Fingerpicked acoustic guitar 8th-note arpeggio
        for idx, s_idx in enumerate(finger_pattern):
            nt = t0 + idx * 0.5 * beat
            g_note = synth_acoustic_guitar(strings[s_idx], 1.55, seed=1600 + bar * 12 + idx)
            place(buf, g_note, nt, gain=0.72, pan=-0.28 + 0.08 * (idx % 6))
            # Soft thumb bass string on beats 1 and 3
            if idx in (0, 4):
                thumb = synth_acoustic_guitar(strings[0], 1.8, seed=1690 + bar * 4 + idx)
                place(buf, thumb, nt, gain=0.58, pan=-0.12)
        # Warm electric bass foundation
        place(buf, synth_saw_bass(root, 2.0 * beat, cutoff_hz=260.0), t0, gain=0.42)
        place(buf, synth_saw_bass(root, 1.9 * beat, cutoff_hz=250.0), t0 + 2.0 * beat, gain=0.38)
        # Soft sunlit bell/kalimba top counter-melody
        for idx, mn in enumerate(mel):
            mt = t0 + (0.5 + idx) * beat
            place(buf, synth_fm_epiano(mn, 1.1, 0.58), mt, gain=0.36, pan=0.30 if idx % 2 == 0 else -0.22)
        # Gentle cajon-style acoustic kick & soft shaker
        for kb, kg in [(0.0, 0.45), (1.5, 0.30), (2.5, 0.40)]:
            place(buf, synth_kick(0.24, 96.0, 52.0), t0 + kb * beat, gain=kg)
        for q in range(8):
            place(buf, synth_hihat(0.045, False, seed=1750 + bar * 8 + q), t0 + q * 0.5 * beat, gain=0.14 if q % 2 == 0 else 0.08, pan=0.28)
    out = add_stereo_reverb(buf, wet=0.30, decay_s=1.2)
    out = make_loop_crossfade(out, dur, xfade_s=0.8)
    p = BGM_DIR / "bgm_16_温暖木吉他旅拍分解和弦_96bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))
    print("[OK] Generated 6 new loopable stereo BGMs (bgm_11..bgm_16, WAV + MP3).")


# ==================== 2. 6 NEW 10s NATURAL AMBIENCE WAVs (amb_09..amb_14) ====================


def build_v3_ambience() -> None:
    dur = 10.0
    extra_dur = 11.4
    n = int(extra_dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(2029)

    # amb_09: Bamboo Forest Rustling Breeze Leaves
    b_leaf, a_leaf = butter_band(950.0, 6200.0, order=2)
    b_air, a_air = butter_band(180.0, 900.0, order=2)
    sway_l = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.22 * t)) ** 1.4
    sway_r = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.22 * t + 1.1)) ** 1.4
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    l_ch = signal.lfilter(b_leaf, a_leaf, nl) * sway_l * 0.36 + signal.lfilter(b_air, a_air, nl) * sway_l * 0.26
    r_ch = signal.lfilter(b_leaf, a_leaf, nr) * sway_r * 0.36 + signal.lfilter(b_air, a_air, nr) * sway_r * 0.26
    buf = np.stack([l_ch, r_ch], axis=-1)
    # Soft hollow bamboo culm knocks in breeze
    for ts in [1.1, 2.8, 4.4, 6.3, 7.9, 9.2]:
        cn = int(0.14 * SR)
        ct = np.arange(cn) / SR
        f_b = float(rng.uniform(340.0, 560.0))
        knock = (np.sin(2 * math.pi * f_b * ct) + 0.4 * np.sin(2 * math.pi * f_b * 1.92 * ct)) * np.exp(-ct * 36.0)
        place(buf, knock, ts, gain=float(rng.uniform(0.14, 0.28)), pan=float(rng.uniform(-0.7, 0.7)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.28, decay_s=1.0), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_09_竹林沙沙微风吹叶_10s.wav", out, target_db=-6.0)

    # amb_10: Ethereal Karst Cave Water Drops Echo
    b_cav, a_cav = butter_low(240.0, order=2)
    cl = signal.lfilter(b_cav, a_cav, rng.standard_normal(n)) * 0.16
    cr = signal.lfilter(b_cav, a_cav, rng.standard_normal(n)) * 0.16
    buf = np.stack([cl, cr], axis=-1)
    drop_times = [0.35, 1.05, 1.85, 2.40, 3.15, 3.90, 4.75, 5.45, 6.20, 7.05, 7.80, 8.65, 9.45, 10.2]
    for ts in drop_times:
        dn = int(0.075 * SR)
        dt = np.arange(dn) / SR
        f0 = float(rng.uniform(520.0, 1180.0))
        df = f0 * (2.0 ** (dt / 0.042))
        drop = np.sin(2 * math.pi * np.cumsum(df) / SR) * np.sin(math.pi * dt / 0.075) ** 1.2
        place(buf, drop, ts, gain=float(rng.uniform(0.45, 0.85)), pan=float(rng.uniform(-0.75, 0.75)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.62, decay_s=2.2), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_10_空灵溶洞水滴回响_10s.wav", out, target_db=-5.0)

    # amb_11: Howling Blizzard Fierce Wind
    b_sub, a_sub = butter_low(190.0, order=2)
    b_mid, a_mid = butter_band(340.0, 860.0, order=3)
    b_hi, a_hi = butter_band(1800.0, 7200.0, order=2)
    g1 = 0.40 + 0.60 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.25 * t)) ** 1.6
    g2 = 0.25 + 0.75 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.34 * t + 1.3)) ** 2.2
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    # Whistling wind resonance modulation
    whistle_f = 580.0 + 180.0 * np.sin(2 * math.pi * 0.19 * t)
    whistle = np.sin(2 * math.pi * np.cumsum(whistle_f) / SR) * (0.04 + 0.07 * g2)
    bl_l = signal.lfilter(b_sub, a_sub, nl) * 0.55 + signal.lfilter(b_mid, a_mid, nl) * g1 * 0.85 + signal.lfilter(b_hi, a_hi, nl) * g2 * 0.40 + whistle
    bl_r = signal.lfilter(b_sub, a_sub, nr) * 0.55 + signal.lfilter(b_mid, a_mid, nr) * np.roll(g1, 9000) * 0.85 + signal.lfilter(b_hi, a_hi, nr) * np.roll(g2, 7000) * 0.40 + np.roll(whistle, 6000)
    out = make_loop_crossfade(np.stack([bl_l, bl_r], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_11_暴风雪凛冽呼啸风声_10s.wav", out, target_db=-4.5)

    # amb_12: Deep Ocean Underwater Low-Frequency Current
    b_deep, a_deep = butter_low(260.0, order=3)
    b_midu, a_midu = butter_band(180.0, 620.0, order=2)
    swell_l = 0.55 + 0.45 * np.sin(2 * math.pi * 0.14 * t)
    swell_r = 0.55 + 0.45 * np.cos(2 * math.pi * 0.14 * t + 0.4)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    ul = signal.lfilter(b_deep, a_deep, nl) * swell_l * 0.90 + signal.lfilter(b_midu, a_midu, nl) * 0.28
    ur = signal.lfilter(b_deep, a_deep, nr) * swell_r * 0.90 + signal.lfilter(b_midu, a_midu, nr) * 0.28
    buf = np.stack([ul, ur], axis=-1)
    # Soft underwater rising bubble clusters
    for _ in range(38):
        ts = float(rng.uniform(0.1, extra_dur - 0.2))
        bn = int(0.065 * SR)
        bt = np.arange(bn) / SR
        bf = rng.uniform(220.0, 520.0) * (1.0 + 0.9 * bt / 0.065)
        bub = np.sin(2 * math.pi * np.cumsum(bf) / SR) * np.sin(math.pi * bt / 0.065)
        place(buf, bub, ts, gain=float(rng.uniform(0.06, 0.16)), pan=float(rng.uniform(-0.6, 0.6)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.35, decay_s=1.5), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_12_深海水下低频暗流_10s.wav", out, target_db=-5.0)

    # amb_13: Arid Desert Gobi Blowing Wind & Sand
    b_dw, a_dw = butter_band(200.0, 1100.0, order=2)
    b_sand, a_sand = butter_band(2600.0, 9200.0, order=2)
    dust_env_l = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.18 * t)) ** 1.5
    dust_env_r = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.18 * t + 1.4)) ** 1.5
    sand_gust = 0.22 + 0.78 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.29 * t + 0.7)) ** 2.6
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    dl = signal.lfilter(b_dw, a_dw, nl) * dust_env_l * 0.65 + signal.lfilter(b_sand, a_sand, nl) * sand_gust * 0.42
    dr = signal.lfilter(b_dw, a_dw, nr) * dust_env_r * 0.65 + signal.lfilter(b_sand, a_sand, nr) * np.roll(sand_gust, 11000) * 0.42
    out = make_loop_crossfade(np.stack([dl, dr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_13_荒漠戈壁风沙吹拂_10s.wav", out, target_db=-5.5)

    # amb_14: Early Morning Meadow Breeze & Soft Insects
    b_gr, a_gr = butter_band(320.0, 3200.0, order=2)
    sway = 0.55 + 0.45 * np.sin(2 * math.pi * 0.15 * t)
    gl = signal.lfilter(b_gr, a_gr, rng.standard_normal(n)) * sway * 0.24
    gr = signal.lfilter(b_gr, a_gr, rng.standard_normal(n)) * (1.1 - 0.4 * sway) * 0.24
    buf = np.stack([gl, gr], axis=-1)
    # Soft morning meadow insect shimmer (lighter & higher than night crickets)
    for idx, (fc, rate, pan) in enumerate([(5200.0, 1.9, -0.52), (5680.0, 2.3, 0.48)]):
        trill = (np.sin(2 * math.pi * 34.0 * t) > 0).astype(np.float64)
        pulse = (np.sin(2 * math.pi * rate * t + idx * 1.4) > 0.45).astype(np.float64)
        bs, as_ = butter_low(55.0, order=2)
        env = signal.lfilter(bs, as_, trill * pulse)
        place(buf, np.sin(2 * math.pi * fc * t) * env * 0.12, 0.0, gain=1.0, pan=pan)
    # Gentle distant morning meadow bird warbles
    for ts in [0.9, 2.6, 4.7, 6.8, 8.8]:
        cn = int(0.22 * SR)
        ct = np.arange(cn) / SR
        fb = float(rng.uniform(2700.0, 3900.0))
        fm = fb + 650.0 * np.sin(2 * math.pi * 16.0 * ct) * np.exp(-ct * 5.0)
        bird = np.sin(2 * math.pi * np.cumsum(fm) / SR) * np.sin(math.pi * ct / 0.22) ** 1.5
        place(buf, bird, ts, gain=0.28, pan=float(rng.uniform(-0.7, 0.7)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.28, decay_s=1.0), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_14_清晨草甸微风虫鸣_10s.wav", out, target_db=-6.0)
    print("[OK] Generated 6 new seamless 10s natural ambience WAVs (amb_09..amb_14).")


# ==================== 3. 12 NEW 48kHz STEREO SFX WAVs (sfx_23..sfx_34) ====================


def build_v3_sfx() -> None:
    rng = np.random.default_rng(3099)

    # sfx_23: Ancient Temple Bronze Bell Resonance (3.2s)
    dur = 3.2
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f0 = 116.5  # Deep majestic temple bell fundamental
    partials = [
        (0.50, 0.55, 0.75),  # Hum
        (1.00, 1.00, 0.95),  # Prime
        (1.004, 0.42, 0.98), # Slow bronze warble beat
        (1.19, 0.48, 1.25),  # Minor tierce
        (1.50, 0.36, 1.65),  # Quint
        (2.01, 0.40, 2.10),  # Nominal
        (2.76, 0.22, 3.20),  # Upper metallic ring
        (3.62, 0.12, 4.80),  # Strike shimmer
    ]
    bell_l = np.zeros(n, dtype=np.float64)
    bell_r = np.zeros(n, dtype=np.float64)
    for ratio, amp, dec in partials:
        bell_l += amp * np.sin(2 * math.pi * f0 * ratio * t) * np.exp(-t * dec)
        bell_r += amp * np.sin(2 * math.pi * f0 * (ratio * 1.0012) * t + 0.3) * np.exp(-t * dec)
    # Soft wooden log striker thump
    thud = np.sin(2 * math.pi * (88.0 * np.exp(-t * 18.0) + 42.0) * t) * np.exp(-t * 22.0) * 0.75
    att = 1.0 - np.exp(-t * 240.0)
    bell = np.stack([(bell_l + thud) * att, (bell_r + thud) * att], axis=-1)
    save_stereo_wav(SFX_DIR / "sfx_23_古寺浑厚铜钟回响_TempleBell.wav", add_stereo_reverb(bell, wet=0.45, decay_s=2.2))

    # sfx_24: Bamboo Scroll Unroll / Page Turn (1.4s)
    dur = 1.4
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    # Paper/parchment friction sweep
    b_p, a_p = butter_band(1100.0, 5800.0, order=2)
    whoosh = signal.lfilter(b_p, a_p, rng.standard_normal(n)) * (np.sin(math.pi * t / dur) ** 1.3) * 0.55
    pan = np.linspace(-0.75, 0.75, n)
    buf[:, 0] += whoosh * np.sqrt(0.5 * (1.0 - pan))
    buf[:, 1] += whoosh * np.sqrt(0.5 * (1.0 + pan))
    # Cascading bamboo slat clacks as scroll unrolls
    for k in range(14):
        ts = 0.08 + k * 0.072 + float(rng.uniform(-0.008, 0.008))
        slat_f = float(rng.uniform(760.0, 1280.0))
        slat = synth_woodblock(0.045, slat_f)
        place(buf, slat, ts, gain=0.42 + 0.03 * (k % 3), pan=-0.65 + (k / 13.0) * 1.3)
    save_stereo_wav(SFX_DIR / "sfx_24_竹简书卷展开翻页_ScrollUnroll.wav", add_stereo_reverb(buf, wet=0.18, decay_s=0.5))

    # sfx_25: Sci-Fi Laser Charge & Fire (1.8s)
    dur = 1.8
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    t_fire = 0.92
    # Charge-up rising whine (0 .. 0.92s)
    ch_mask = t < t_fire
    p_ch = np.clip(t / t_fire, 0.0, 1.0)
    f_ch = 180.0 * (2.0 ** (3.9 * p_ch))
    ph_ch = 2 * math.pi * np.cumsum(f_ch) / SR
    pulse_ch = 0.65 + 0.35 * np.sin(2 * math.pi * (12.0 + 38.0 * p_ch) * t)
    charge = (0.65 * np.sin(ph_ch) + 0.3 * np.sin(2 * ph_ch)) * (p_ch ** 1.5) * pulse_ch * ch_mask
    # Laser blast descending sweep (0.92 .. 1.8s)
    tb = np.maximum(t - t_fire, 0.0)
    b_mask = t >= t_fire
    f_blast = 110.0 + 3400.0 * np.exp(-tb * 14.0)
    ph_b = 2 * math.pi * np.cumsum(f_blast) / SR
    blast = np.tanh((np.sin(ph_b) + 0.45 * np.sin(2 * ph_b)) * 1.9) * np.exp(-tb * 4.5) * b_mask
    sub_hit = np.sin(2 * math.pi * (95.0 * np.exp(-tb * 10.0) + 38.0) * tb) * np.exp(-tb * 5.0) * b_mask * 0.85
    b_z, a_z = butter_band(1200.0, 7500.0, order=2)
    zizz = signal.lfilter(b_z, a_z, rng.standard_normal(n)) * np.exp(-tb * 9.0) * b_mask * 0.45
    sig_l = charge * 0.72 + blast * 0.95 + sub_hit + zizz
    sig_r = charge * 0.72 + blast * 0.90 + sub_hit + np.roll(zizz, 60)
    save_stereo_wav(SFX_DIR / "sfx_25_科幻激光蓄能发射_LaserCharge.wav", add_stereo_reverb(np.stack([sig_l, sig_r], axis=-1), wet=0.25, decay_s=0.8))

    # sfx_26: Crisp Finger Snap Beat Marker (0.42s)
    dur = 0.42
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    # Pre-friction rub (0.015s) + sharp resonant snap crack (0.035s)
    sn = int(0.18 * SR)
    st = np.arange(sn, dtype=np.float64) / SR
    b_s1, a_s1 = butter_band(1600.0, 4800.0, order=3)
    b_s2, a_s2 = butter_band(3600.0, 9500.0, order=2)
    snap_body = signal.lfilter(b_s1, a_s1, rng.standard_normal(sn)) * np.exp(-st * 72.0) * 1.35
    snap_crack = signal.lfilter(b_s2, a_s2, rng.standard_normal(sn)) * np.exp(-st * 135.0) * 1.0
    cavity = (
        np.sin(2 * math.pi * 2350.0 * st) * np.exp(-st * 85.0) * 0.75
        + np.sin(2 * math.pi * 1180.0 * st) * np.exp(-st * 65.0) * 0.45
    )
    snap = np.tanh((snap_body + snap_crack + cavity) * 1.6)
    place(buf, snap, 0.03, gain=1.0, pan=0.05)
    save_stereo_wav(SFX_DIR / "sfx_26_清脆手指响指卡点_FingerSnap.wav", add_stereo_reverb(buf, wet=0.26, decay_s=0.35))

    # sfx_27: Deep War Drum Single Heavy Hit (2.2s)
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f_skin = 42.0 + 78.0 * np.exp(-t * 14.0)
    ph = 2 * math.pi * np.cumsum(f_skin) / SR
    body = np.sin(ph) * np.exp(-t * 2.1) + 0.35 * np.sin(1.59 * ph) * np.exp(-t * 4.5)
    b_sl, a_sl = butter_band(400.0, 2800.0, order=2)
    slap = signal.lfilter(b_sl, a_sl, rng.standard_normal(n)) * np.exp(-t * 48.0) * 0.85
    rumble = signal.lfilter(*butter_low(180.0, 2), rng.standard_normal(n)) * np.exp(-t * 3.0) * 0.35
    drum = np.tanh((body + slap + rumble) * 1.45)
    save_stereo_wav(SFX_DIR / "sfx_27_深沉战鼓单次重击_WarDrumHit.wav", add_stereo_reverb(np.stack([drum, drum * 0.96], axis=-1), wet=0.40, decay_s=1.7))

    # sfx_28: Crisp Metallic Wind Chimes in Gentle Breeze (2.2s)
    dur = 2.2
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    chime_notes = [(0.05, 84, -0.55), (0.19, 88, -0.25), (0.31, 91, 0.15), (0.48, 93, 0.45), (0.62, 96, 0.65), (0.85, 91, -0.10), (1.06, 88, 0.30)]
    for ts, nm, pan in chime_notes:
        cn = int(1.3 * SR)
        ct = np.arange(cn, dtype=np.float64) / SR
        f = midi_to_hz(nm)
        # Tubular aluminum wind-chime modes (1.0, 2.756, 5.404)
        ch = (
            1.0 * np.sin(2 * math.pi * f * ct) * np.exp(-ct * 2.8)
            + 0.38 * np.sin(2 * math.pi * f * 2.756 * ct) * np.exp(-ct * 6.0)
            + 0.16 * np.sin(2 * math.pi * f * 5.404 * ct) * np.exp(-ct * 11.0)
        ) * (1.0 - np.exp(-ct * 500.0))
        place(buf, ch, ts, gain=0.50, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_28_金属风铃清脆微风_WindChime.wav", add_stereo_reverb(buf, wet=0.38, decay_s=1.3))

    # sfx_29: Close-Range Thunder Crack & Booming Roll (3.0s)
    dur = 3.0
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    b_crk, a_crk = butter_band(750.0, 8200.0, order=2)
    b_rmb, a_rmb = butter_low(190.0, order=3)
    b_mid, a_mid = butter_band(150.0, 680.0, order=2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    # Blistering sharp initial crack at t=0.04s + secondary snap at 0.24s
    crack_env = np.exp(-((t - 0.04) / 0.025) ** 2) + 0.55 * np.exp(-((t - 0.24) / 0.035) ** 2)
    crack_l = signal.lfilter(b_crk, a_crk, nl) * crack_env * 1.4
    crack_r = signal.lfilter(b_crk, a_crk, nr) * crack_env * 1.3
    # Rolling jagged thunder decay
    jagged = 0.65 + 0.35 * np.sin(2 * math.pi * 3.1 * t) * np.cos(2 * math.pi * 1.7 * t)
    roll_env = (1.0 - np.exp(-t * 28.0)) * np.exp(-t * 0.85) * jagged
    boom_l = signal.lfilter(b_rmb, a_rmb, nl) * roll_env * 2.2 + signal.lfilter(b_mid, a_mid, nl) * roll_env * 0.75
    boom_r = signal.lfilter(b_rmb, a_rmb, nr) * np.roll(roll_env, 900) * 2.2 + signal.lfilter(b_mid, a_mid, nr) * np.roll(roll_env, 900) * 0.75
    th = np.stack([crack_l + boom_l, crack_r + boom_r], axis=-1)
    save_stereo_wav(SFX_DIR / "sfx_29_近景雷霆炸裂轰鸣_ThunderCrack.wav", add_stereo_reverb(th, wet=0.42, decay_s=2.0))

    # sfx_30: Rapid Surging Water Rush Transition (1.4s)
    dur = 1.4
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    b1, a1 = butter_band(260.0, 1400.0, order=2)
    b2, a2 = butter_band(1200.0, 5600.0, order=2)
    env = (np.sin(math.pi * t / dur) ** 1.4) * (0.78 + 0.22 * np.sin(2 * math.pi * 7.5 * t))
    w_mid = np.exp(-((t - 0.65) / 0.28) ** 2)
    wl = (signal.lfilter(b1, a1, nl) * 0.9 + signal.lfilter(b2, a2, nl) * (0.5 + 0.9 * w_mid)) * env
    wr = (signal.lfilter(b1, a1, nr) * 0.9 + signal.lfilter(b2, a2, nr) * (0.5 + 0.9 * w_mid)) * env
    pan = np.linspace(-0.8, 0.8, n)
    buf = np.stack([wl * np.sqrt(0.5 * (1.0 - pan)), wr * np.sqrt(0.5 * (1.0 + pan))], axis=-1)
    # Bubble droplets riding the rush
    for _ in range(36):
        ts = float(rng.uniform(0.15, 1.15))
        bn = int(0.04 * SR)
        bt = np.arange(bn) / SR
        bf = rng.uniform(500.0, 1600.0) + 700.0 * (bt / 0.04)
        bub = np.sin(2 * math.pi * np.cumsum(bf) / SR) * np.sin(math.pi * bt / 0.04)
        place(buf, bub, ts, gain=float(rng.uniform(0.12, 0.28)), pan=-0.7 + (ts / dur) * 1.4)
    save_stereo_wav(SFX_DIR / "sfx_30_水流急速涌过转场_WaterRush.wav", buf)

    # sfx_31: Short Abrupt Electronic Signal Glitch (0.6s)
    dur = 0.6
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    chunks = 24
    freqs = rng.choice([120, 310, 680, 1340, 2900, 5200], size=chunks)
    step_f = np.repeat(freqs, n // chunks + 1)[:n]
    ph = 2 * math.pi * np.cumsum(step_f) / SR
    raw = np.sign(np.sin(ph)) * 0.55 + rng.standard_normal(n) * 0.35
    # Heavy quantization bitcrush + harsh stutter dropout mask
    crushed = np.round(raw * 4.0) / 4.0
    stutter = np.repeat(rng.choice([0.0, 1.0, 1.0, 0.35], size=18), n // 18 + 1)[:n]
    stutter[: int(0.06 * SR)] = 1.0
    env = np.clip(t / 0.008, 0.0, 1.0) * np.clip((dur - t) / 0.025, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_31_电子故障短促断讯_ShortGlitch.wav", np.stack([crushed * stutter * env, np.roll(crushed, 240) * stutter * env], axis=-1))

    # sfx_32: Retro Film Reel Fast-Forward Clicking (1.6s)
    dur = 1.6
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_cl, a_cl = butter_band(1200.0, 6400.0, order=2)
    t_cur = 0.02
    step = 0.058
    idx = 0
    while t_cur < dur - 0.14:
        cn = int(0.022 * SR)
        ct = np.arange(cn, dtype=np.float64) / SR
        clk = signal.lfilter(b_cl, a_cl, rng.standard_normal(cn)) * np.exp(-ct * 210.0)
        sprocket = np.sin(2 * math.pi * (820.0 + (idx % 3) * 110.0) * ct) * np.exp(-ct * 160.0) * 0.42
        place(buf, clk + sprocket, t_cur, gain=0.82, pan=-0.16 if idx % 2 == 0 else 0.16)
        t_cur += step
        step = max(0.024, step * 0.945)
        idx += 1
    # Final mechanical reel stop clack
    cn = int(0.05 * SR)
    ct = np.arange(cn) / SR
    stop_clack = synth_woodblock(0.05, 580.0) + signal.lfilter(b_cl, a_cl, rng.standard_normal(cn)) * np.exp(-ct * 120.0) * 0.6
    place(buf, stop_clack, dur - 0.10, gain=1.0, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_32_复古胶片快进咔哒_FilmRollClick.wav", buf)

    # sfx_33: Sparkling Crystal Ping Resonance (1.8s)
    dur = 1.8
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f, pan, g in [(0.02, 2093.0, -0.15, 0.85), (0.08, 2637.0, 0.25, 0.65), (0.17, 3136.0, -0.35, 0.48), (0.28, 4186.0, 0.42, 0.38)]:
        cn = int(1.4 * SR)
        ct = np.arange(cn) / SR
        ping = (
            np.sin(2 * math.pi * f * ct) * np.exp(-ct * 2.4)
            + 0.35 * np.sin(2 * math.pi * f * 2.002 * ct) * np.exp(-ct * 4.5)
            + 0.14 * np.sin(2 * math.pi * f * 3.01 * ct) * np.exp(-ct * 7.5)
        ) * (1.0 - np.exp(-ct * 420.0))
        place(buf, ping, ts, gain=g, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_33_水晶清脆共鸣闪烁_CrystalPing.wav", add_stereo_reverb(buf, wet=0.48, decay_s=1.5))

    # sfx_34: Sustained Low-Frequency Dark Suspense Drone (3.0s)
    dur = 3.0
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = (np.clip(t / 0.45, 0.0, 1.0) ** 1.3) * np.clip((dur - t) / 0.45, 0.0, 1.0)
    lfo = 0.008 * np.sin(2 * math.pi * 0.45 * t)
    f_l = 46.25 * (1.0 + lfo)
    f_r = 46.85 * (1.0 - lfo)
    ph_l = 2 * math.pi * np.cumsum(f_l) / SR
    ph_r = 2 * math.pi * np.cumsum(f_r) / SR
    # Dark detuned sub + fifth + ominous minor-second metallic sheen
    dr_l = 0.72 * np.sin(ph_l) + 0.34 * np.sin(1.5 * ph_l) + 0.18 * np.sin(2.0 * ph_l) + 0.09 * np.sin(2 * math.pi * 138.6 * t) * (0.5 + 0.5 * np.sin(2 * math.pi * 0.7 * t))
    dr_r = 0.72 * np.sin(ph_r) + 0.34 * np.sin(1.5 * ph_r) + 0.18 * np.sin(2.0 * ph_r) + 0.09 * np.sin(2 * math.pi * 146.8 * t) * (0.5 + 0.5 * np.cos(2 * math.pi * 0.65 * t))
    b_dr, a_dr = butter_low(240.0, order=2)
    rum_l = signal.lfilter(b_dr, a_dr, rng.standard_normal(n)) * 0.32
    rum_r = signal.lfilter(b_dr, a_dr, rng.standard_normal(n)) * 0.32
    drone = np.stack([(dr_l + rum_l) * env, (dr_r + rum_r) * env], axis=-1)
    save_stereo_wav(SFX_DIR / "sfx_34_低频悬疑暗涌持续_DarkDrone_3s.wav", add_stereo_reverb(drone, wet=0.36, decay_s=1.5))
    print("[OK] Generated 12 new 48kHz stereo SFX WAVs (sfx_23..sfx_34).")


# ==================== 4. 8 NEW BLANK/UNIVERSAL RGBA PNG OVERLAYS (ui_19..ui_26) ====================


def build_ui_19_quad_split_16x9() -> None:
    """1920x1080 2x2 universal quad split-screen grid mask with transparent viewports."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (10, 12, 18, 255))
    pad = 34
    gap = 24
    pw = (w - pad * 2 - gap) // 2
    ph = (h - pad * 2 - gap) // 2
    boxes = [
        (pad, pad, pad + pw, pad + ph),
        (pad + pw + gap, pad, w - pad, pad + ph),
        (pad, pad + ph + gap, pad + pw, h - pad),
        (pad + pw + gap, pad + ph + gap, w - pad, h - pad),
    ]
    mask = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(mask)
    for b in boxes:
        md.rounded_rectangle(b, radius=22, fill=0)
    img.putalpha(mask)

    d = ImageDraw.Draw(img)
    gold = (232, 200, 128, 230)
    subtle = (210, 224, 245, 130)
    for b in boxes:
        d.rounded_rectangle(b, radius=22, outline=gold, width=3)
        # Subtle inner technical corner ticks
        x0, y0, x1, y1 = b
        L = 20
        for (cx, cy, dx, dy) in [(x0 + 14, y0 + 14, 1, 1), (x1 - 14, y0 + 14, -1, 1), (x0 + 14, y1 - 14, 1, -1), (x1 - 14, y1 - 14, -1, -1)]:
            d.line((cx, cy, cx + dx * L, cy), fill=subtle, width=2)
            d.line((cx, cy, cx, cy + dy * L), fill=subtle, width=2)

    # Center diamond intersection ornament
    cx, cy = w // 2, h // 2
    r = 14
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=(246, 214, 140, 248))
    d.polygon([(cx, cy - r + 5), (cx + r - 5, cy), (cx, cy + r - 5), (cx - r + 5, cy)], fill=(18, 22, 32, 255))
    img.save(OVERLAY_DIR / "ui_19_通用四分屏网格遮罩_1920x1080.png")


def build_ui_20_telescope_circle_mask() -> None:
    """1920x1080 circular telescope aperture darkfield mask (strictly text-free)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.5, h * 0.5
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    r_inner = 418.0
    r_feather = 456.0

    # Smooth circular optical aperture: strictly 0 inside, ramping to 255 outside
    t = np.clip((dist - r_inner) / (r_feather - r_inner), 0.0, 1.0)
    smooth_a = (t * t * (3.0 - 2.0 * t)) * 255.0
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0] = 6
    arr[:, :, 1] = 8
    arr[:, :, 2] = 12
    arr[:, :, 3] = np.clip(smooth_a, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGBA")

    # Crisp optical lens ring & geometric crosshair ticks (zero text/digits)
    d = ImageDraw.Draw(img)
    r_ring = 442
    d.ellipse((cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring), outline=(218, 192, 134, 185), width=3)
    r_outer = 466
    d.ellipse((cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer), outline=(185, 200, 225, 110), width=2)

    # 36 radial degree tick marks around optical perimeter
    for k in range(36):
        ang = 2 * math.pi * k / 36.0
        ca, sa = math.cos(ang), math.sin(ang)
        t_len = 22 if k % 9 == 0 else (12 if k % 3 == 0 else 7)
        col = (238, 210, 146, 225) if k % 9 == 0 else (210, 222, 240, 145)
        d.line(
            (cx + ca * (r_ring - t_len), cy + sa * (r_ring - t_len), cx + ca * r_ring, cy + sa * r_ring),
            fill=col,
            width=3 if k % 9 == 0 else 2,
        )
    # Minimal central optical hairline reticle ticks (leaving center open)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        d.line((cx + dx * 34, cy + dy * 34, cx + dx * 86, cy + dy * 86), fill=(230, 238, 250, 115), width=2)
    img.save(OVERLAY_DIR / "ui_20_圆形望远镜视窗暗场遮罩_1920x1080.png")


def build_ui_21_dual_vertical_scrim() -> None:
    """1080x1920 bidirectional top + bottom soft dark subtitle/title scrim gradient."""
    w, h = 1080, 1920
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)
    # Top scrim: 0..0.28 fades from 212 -> 0; middle 0.28..0.64 strictly 0; bottom 0.64..1.0 fades 0 -> 222
    top_a = np.clip((0.28 - y) / 0.28, 0.0, 1.0) ** 1.65 * 212.0
    bot_a = np.clip((y - 0.64) / 0.36, 0.0, 1.0) ** 1.55 * 222.0
    alpha_1d = np.maximum(top_a, bot_a)
    alpha_2d = np.repeat(alpha_1d[:, None], w, axis=1)

    # Subtle 1-LSB anti-banding triangular dither only where alpha > 2 (preserves pure alpha==0 center!)
    rng = np.random.default_rng(2100)
    dither = (rng.uniform(-0.75, 0.75, (h, w)) + rng.uniform(-0.75, 0.75, (h, w))).astype(np.float32)
    alpha_d = np.where(alpha_2d > 2.0, np.clip(alpha_2d + dither, 0.0, 255.0), 0.0).astype(np.uint8)

    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0] = 6
    arr[:, :, 1] = 8
    arr[:, :, 2] = 14
    arr[:, :, 3] = alpha_d
    Image.fromarray(arr, mode="RGBA").save(OVERLAY_DIR / "ui_21_上下双向柔和字幕暗场渐变_1080x1920.png")


def build_ui_22_classical_bookmark_plate() -> None:
    """600x1200 blank double-gold classical vertical bookmark backing plate (strictly text-free)."""
    w, h = 600, 1200
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Bookmark silhouette with classical swallowtail/pointed lower edge
    x0, y0, x1, y1 = 84 * S, 76 * S, (w - 84) * S, (h - 90) * S
    notch_y = y1 - 82 * S
    poly = [
        (x0 + 28 * S, y0),
        (x1 - 28 * S, y0),
        (x1, y0 + 28 * S),
        (x1, y1),
        (W // 2, notch_y),
        (x0, y1),
        (x0, y0 + 28 * S),
    ]

    # Soft drop shadow (clear inside eyelet hole so eyelet is 100% transparent)
    eye_cx, eye_cy, eye_r = W // 2, y0 + 68 * S, 18 * S
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.polygon([(px + 12, py + 18) for px, py in poly], fill=(0, 0, 0, 155))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    smask = Image.new("L", (W, H), 255)
    ImageDraw.Draw(smask).ellipse((eye_cx - eye_r, eye_cy - eye_r, eye_cx + eye_r, eye_cy + eye_r), fill=0)
    sa = np.array(shadow.getchannel("A"), dtype=np.float32) * (np.array(smask, dtype=np.float32) / 255.0)
    shadow.putalpha(Image.fromarray(np.clip(sa, 0, 255).astype(np.uint8), mode="L"))
    canvas.alpha_composite(shadow)

    # Silk ink-obsidian vertical gradient body masked to bookmark polygon
    body_grad = make_gradient_rect(W, H, (16, 20, 28, 228), (28, 24, 20, 218), horizontal=False)
    pmask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(pmask).polygon(poly, fill=255)
    # Punch delicate circular silk-cord eyelet near top center
    ImageDraw.Draw(pmask).ellipse((eye_cx - eye_r, eye_cy - eye_r, eye_cx + eye_r, eye_cy + eye_r), fill=0)
    a_cur = np.array(body_grad.getchannel("A"), dtype=np.float32)
    m_arr = np.array(pmask, dtype=np.float32) / 255.0
    body_grad.putalpha(Image.fromarray(np.clip(a_cur * m_arr, 0, 255).astype(np.uint8), mode="L"))
    canvas.alpha_composite(body_grad)

    # Double classical warm-gold borders & ornamental geometric fretwork
    d = ImageDraw.Draw(canvas)
    g1 = (242, 202, 118, 250)
    g2 = (206, 162, 82, 200)
    d.polygon(poly, outline=g1, width=6)

    # Inner rectangular double-line classical frame (open blank interior for text)
    ix0, iy0, ix1, iy1 = x0 + 28 * S, y0 + 126 * S, x1 - 28 * S, notch_y - 44 * S
    d.rectangle((ix0, iy0, ix1, iy1), outline=g1, width=4)
    d.rectangle((ix0 + 14 * S, iy0 + 14 * S, ix1 - 14 * S, iy1 - 14 * S), outline=g2, width=2)

    # Classical corner fretwork squares
    for (sx, sy, dx, dy) in [(ix0, iy0, 1, 1), (ix1, iy0, -1, 1), (ix0, iy1, 1, -1), (ix1, iy1, -1, -1)]:
        d.line(
            [(sx, sy + dy * 48 * S), (sx + dx * 24 * S, sy + dy * 48 * S), (sx + dx * 24 * S, sy + dy * 24 * S), (sx + dx * 48 * S, sy + dy * 24 * S), (sx + dx * 48 * S, sy)],
            fill=g1,
            width=4,
        )

    # Eyelet gilded double ring + top silk cord accent loop
    d.ellipse((eye_cx - eye_r - 6, eye_cy - eye_r - 6, eye_cx + eye_r + 6, eye_cy + eye_r + 6), outline=g1, width=6)
    d.ellipse((eye_cx - eye_r - 18, eye_cy - eye_r - 18, eye_cx + eye_r + 18, eye_cy + eye_r + 18), outline=g2, width=2)
    # Bottom central diamond seal ornament
    dcx, dcy = W // 2, iy1 + 22 * S
    d.polygon([(dcx, dcy - 14 * S), (dcx + 14 * S, dcy), (dcx, dcy + 14 * S), (dcx - 14 * S, dcy)], fill=g1)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_22_金色双线古典竖版书签底板_600x1200.png")


def build_ui_23_cyber_hex_corner_frame() -> None:
    """1920x1080 futuristic cybernetic hexagonal corner HUD frame (strictly text-free)."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)

    cyan = (0, 240, 255, 245)
    violet = (188, 76, 255, 235)
    cyan_soft = (0, 220, 255, 115)

    m = 46
    cham = 62
    arm_x = 240
    arm_y = 185

    def hex_poly(cx: float, cy: float, r: float) -> list[tuple[float, float]]:
        return [(cx + r * math.cos(k * math.pi / 3.0), cy + r * math.sin(k * math.pi / 3.0)) for k in range(6)]

    # Draw outer neon glow brackets first
    for (sx, sy, dx, dy) in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        pts = [
            (sx, sy + dy * arm_y),
            (sx, sy + dy * cham),
            (sx + dx * cham, sy),
            (sx + dx * arm_x, sy),
        ]
        gd.line(pts, fill=(0, 235, 255, 190), width=14, joint="curve")
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(glow)

    d = ImageDraw.Draw(img)
    # Crisp chamfered double brackets & decorative corner hexagons
    for idx, (sx, sy, dx, dy) in enumerate([(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]):
        col = cyan if idx in (0, 3) else violet
        pts = [
            (sx, sy + dy * arm_y),
            (sx, sy + dy * cham),
            (sx + dx * cham, sy),
            (sx + dx * arm_x, sy),
        ]
        d.line(pts, fill=col, width=5, joint="curve")
        # Inner offset tech line
        pts_in = [
            (sx + dx * 18, sy + dy * (arm_y - 34)),
            (sx + dx * 18, sy + dy * (cham + 10)),
            (sx + dx * (cham + 10), sy + dy * 18),
            (sx + dx * (arm_x - 36), sy + dy * 18),
        ]
        d.line(pts_in, fill=cyan_soft, width=2)
        # Cluster of 3 glowing micro-hexagons tucked in chamfer notch
        hx0, hy0 = sx + dx * 26, sy + dy * 26
        d.polygon(hex_poly(hx0, hy0, 15), outline=col, fill=(10, 28, 48, 210), width=2)
        d.polygon(hex_poly(hx0 + dx * 32, hy0 + dy * 6, 10), outline=cyan, fill=(0, 240, 255, 165), width=2)
        d.polygon(hex_poly(hx0 + dx * 6, hy0 + dy * 32, 10), outline=violet, fill=(188, 76, 255, 165), width=2)

    # Top & bottom minimalist geometric center tech bars
    cx = w // 2
    for cy_bar, c_bar in [(m, cyan), (h - m, violet)]:
        d.line((cx - 180, cy_bar, cx + 180, cy_bar), fill=(255, 255, 255, 110), width=2)
        d.polygon(hex_poly(cx, cy_bar, 10), fill=c_bar)
        for k in (-3, -2, 2, 3):
            x_seg = cx + k * 24
            d.rectangle((x_seg - 6, cy_bar - 3, x_seg + 6, cy_bar + 3), fill=c_bar)

    img.save(OVERLAY_DIR / "ui_23_赛博六边形科技边角框_1920x1080.png")


def build_ui_24_warm_gold_corner_glow() -> None:
    """1920x1080 soft warm golden corner light-leak & bokeh glow overlay (RGBA)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # Primary warm golden bloom radiating from top-left corner (peaks cleanly at (0,0))
    d1 = np.sqrt((xx / 960.0) ** 2 + (yy / 660.0) ** 2)
    g1 = np.clip(1.0 - d1, 0.0, 1.0) ** 2.15

    # Secondary softer rose-amber rim glow from bottom-right corner
    d2 = np.sqrt(((w - 1 - xx) / 820.0) ** 2 + ((h - 1 - yy) / 580.0) ** 2)
    g2 = np.clip(1.0 - d2, 0.0, 1.0) ** 2.4 * 0.72

    # Soft optical light-flare bokeh orbs near top-left diagonal
    orbs = np.zeros((h, w), dtype=np.float32)
    for ox, oy, rad, weight in [
        (140.0, 110.0, 180.0, 0.52),
        (350.0, 200.0, 120.0, 0.36),
        (520.0, 310.0, 82.0, 0.24),
        (1720.0, 930.0, 145.0, 0.36),
    ]:
        do = np.sqrt((xx - ox) ** 2 + (yy - oy) ** 2) / rad
        orbs += np.clip(1.0 - do * do, 0.0, 1.0) ** 1.8 * weight

    intensity = np.clip(g1 * 0.96 + g2 + orbs * 0.42, 0.0, 1.0)
    # Force pure zero alpha in unlit interior/opposite regions so transparent canvas is spotless
    alpha = np.where(intensity > 0.012, np.clip(intensity * 238.0, 0.0, 238.0), 0.0)

    # Rich sunlit champagne-gold -> warm amber color ramp
    core = np.clip(g1 * 1.15 + orbs * 0.6, 0.0, 1.0)
    r = np.clip(255.0 * (0.94 + 0.06 * core), 0, 255)
    g = np.clip(182.0 + 62.0 * core, 0, 255)
    b = np.clip(82.0 + 115.0 * (core ** 1.7), 0, 255)

    arr = np.stack([r, g, b, alpha], axis=-1).astype(np.uint8)
    Image.fromarray(arr, mode="RGBA").save(OVERLAY_DIR / "ui_24_角落柔和暖金光晕叠加层_1920x1080.png")


def build_ui_25_blank_chapter_badges() -> None:
    """1080x360 set of 4 blank geometric chapter-number badge plates (strictly text-free)."""
    w, h = 1080, 360
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cy = H // 2
    centers_x = [int(W * f) for f in (0.14, 0.38, 0.62, 0.86)]
    R = 112 * S

    def reg_poly(cx: float, cy_: float, r: float, sides: int, rot_offset: float = 0.0) -> list[tuple[float, float]]:
        return [
            (cx + r * math.cos(rot_offset + 2 * math.pi * k / sides), cy_ + r * math.sin(rot_offset + 2 * math.pi * k / sides))
            for k in range(sides)
        ]

    # Soft shadows behind all 4 badges
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.polygon(reg_poly(centers_x[0] + 8, cy + 14, R, 6, -math.pi / 2), fill=(0, 0, 0, 145))
    sd.polygon(reg_poly(centers_x[1] + 8, cy + 14, R * 1.04, 4, 0.0), fill=(0, 0, 0, 145))
    sd.polygon(reg_poly(centers_x[2] + 8, cy + 14, R, 8, math.pi / 8), fill=(0, 0, 0, 145))
    sd.ellipse((centers_x[3] - R + 8, cy - R + 14, centers_x[3] + R + 8, cy + R + 14), fill=(0, 0, 0, 145))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(shadow)

    d = ImageDraw.Draw(canvas)

    # 1. Champagne Gold Hexagon Badge
    cx = centers_x[0]
    d.polygon(reg_poly(cx, cy, R, 6, -math.pi / 2), fill=(24, 20, 16, 236), outline=(245, 205, 114, 255), width=8)
    d.polygon(reg_poly(cx, cy, R * 0.84, 6, -math.pi / 2), outline=(218, 174, 88, 185), width=3)
    for k in range(6):
        ang = -math.pi / 2 + k * math.pi / 3
        px, py = cx + (R * 0.92) * math.cos(ang), cy + (R * 0.92) * math.sin(ang)
        d.ellipse((px - 5, py - 5, px + 5, py + 5), fill=(255, 226, 152, 245))

    # 2. Obsidian-Crimson Gold Diamond Shield Badge
    cx = centers_x[1]
    d.polygon(reg_poly(cx, cy, R * 1.04, 4, 0.0), fill=(28, 14, 20, 236), outline=(238, 194, 112, 255), width=8)
    d.polygon(reg_poly(cx, cy, R * 0.84, 4, 0.0), fill=(46, 16, 26, 220), outline=(242, 82, 96, 225), width=4)

    # 3. Cyber Cyan-Violet Octagon Badge
    cx = centers_x[2]
    d.polygon(reg_poly(cx, cy, R, 8, math.pi / 8), fill=(10, 22, 38, 236), outline=(0, 238, 255, 255), width=8)
    d.polygon(reg_poly(cx, cy, R * 0.83, 8, math.pi / 8), outline=(188, 82, 255, 215), width=3)
    d.line((cx - 42 * S, cy - R + 18 * S, cx + 42 * S, cy - R + 18 * S), fill=(0, 245, 255, 245), width=5)
    d.line((cx - 42 * S, cy + R - 18 * S, cx + 42 * S, cy + R - 18 * S), fill=(196, 92, 255, 245), width=5)

    # 4. Minimalist Frosted Ring-Circle Badge
    cx = centers_x[3]
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(22, 26, 36, 220), outline=(244, 248, 255, 245), width=7)
    d.ellipse((cx - R * 0.84, cy - R * 0.84, cx + R * 0.84, cy + R * 0.84), outline=(232, 202, 134, 215), width=3)
    for ang in (0, math.pi / 2, math.pi, 1.5 * math.pi):
        px, py = cx + (R * 0.92) * math.cos(ang), cy + (R * 0.92) * math.sin(ang)
        d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=(246, 216, 146, 250))

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_25_空白章节序号几何徽章组_1080x360.png")


def build_ui_26_minimal_white_cinema_frame() -> None:
    """1920x1080 minimalist crisp white thin-line cinematic gallery frame (RGBA)."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Subtle dark hairline shadow behind white gallery lines so it stays visible even on bright snow/sky
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    mx, my = 68, 54
    sd.rectangle((mx, my, w - mx, h - my), outline=(0, 0, 0, 165), width=8)
    sd.rectangle((mx + 14, my + 14, w - mx - 14, h - my - 14), outline=(0, 0, 0, 110), width=4)
    shadow = shadow.filter(ImageFilter.GaussianBlur(5))
    img.alpha_composite(shadow)

    d = ImageDraw.Draw(img)
    white = (252, 253, 255, 242)
    soft = (242, 246, 252, 140)

    # Outer gallery thin frame & recessed secondary hairline
    d.rectangle((mx, my, w - mx, h - my), outline=white, width=3)
    d.rectangle((mx + 14, my + 14, w - mx - 14, h - my - 14), outline=soft, width=1)

    # Architectural corner right-angle reinforcements
    L = 36
    for (sx, sy, dx, dy) in [(mx, my, 1, 1), (w - mx, my, -1, 1), (mx, h - my, 1, -1), (w - mx, h - my, -1, -1)]:
        d.line((sx, sy, sx + dx * L, sy), fill=white, width=6)
        d.line((sx, sy, sx, sy + dy * L), fill=white, width=6)
        # Tiny corner registration square
        d.rectangle((min(sx, sx + dx * 14), min(sy, sy + dy * 14), max(sx, sx + dx * 14), max(sy, sy + dy * 14)), outline=white, width=2)

    # Minimalist top/bottom & side center gallery registration diamonds (zero text)
    cx, cy = w // 2, h // 2
    for (px, py) in [(cx, my), (cx, h - my), (mx, cy), (w - mx, cy)]:
        r = 7
        d.polygon([(px, py - r), (px + r, py), (px, py + r), (px - r, py)], fill=white)

    img.save(OVERLAY_DIR / "ui_26_极简白细线电影留白画框_1920x1080.png")


def build_v3_overlays() -> None:
    build_ui_19_quad_split_16x9()
    build_ui_20_telescope_circle_mask()
    build_ui_21_dual_vertical_scrim()
    build_ui_22_classical_bookmark_plate()
    build_ui_23_cyber_hex_corner_frame()
    build_ui_24_warm_gold_corner_glow()
    build_ui_25_blank_chapter_badges()
    build_ui_26_minimal_white_cinema_frame()
    print("[OK] Generated 8 new universal text-free RGBA PNG overlays (ui_19..ui_26).")


# ==================== 5. 6 NEW UNIVERSAL 3D MODELS (model_11..model_16) ====================


def add_sphere(
    mb: MeshBuilder,
    center: tuple[float, float, float],
    radius: float,
    color: tuple[float, float, float],
    u_segs: int = 20,
    v_segs: int = 12,
    scale_xyz: tuple[float, float, float] = (1.0, 1.0, 1.0),
    rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    smooth: bool = True,
) -> None:
    verts = []
    for iv in range(v_segs + 1):
        phi = math.pi * iv / v_segs
        sp, cp = math.sin(phi), math.cos(phi)
        for iu in range(u_segs):
            th = 2.0 * math.pi * iu / u_segs
            x = radius * sp * math.cos(th) * scale_xyz[0]
            y = radius * cp * scale_xyz[1]
            z = radius * sp * math.sin(th) * scale_xyz[2]
            verts.append([x, y, z])
    tris = []
    for iv in range(v_segs):
        for iu in range(u_segs):
            iun = (iu + 1) % u_segs
            a = iv * u_segs + iu
            b = (iv + 1) * u_segs + iu
            c = (iv + 1) * u_segs + iun
            d = iv * u_segs + iun
            if iv > 0:
                tris.append([a, b, d])
            if iv < v_segs - 1:
                tris.append([b, c, d])
    pts = transform_points(np.array(verts, dtype=np.float32), rot_xyz, center)
    mb.add_mesh(pts, np.array(tris, dtype=np.uint32), color, smooth=smooth)


def add_curved_petal(
    mb: MeshBuilder,
    angle_y: float,
    base_r: float,
    base_y: float,
    length: float,
    width: float,
    tilt_deg: float,
    curl: float,
    color: tuple[float, float, float],
) -> None:
    """Build a sculpted 3D curved lotus petal radially oriented at angle_y."""
    rows, cols = 6, 5
    verts = []
    tilt = math.radians(tilt_deg)
    for ir in range(rows + 1):
        u = ir / rows  # 0 at base -> 1 at pointed tip
        # Graceful pointed-oval petal width profile
        half_w = width * 0.5 * math.sin(math.pi * (u ** 0.85))
        # Outward & upward curved spine
        s_len = u * length
        rad = base_r + s_len * math.sin(tilt) - curl * (u ** 2.2) * 0.24
        py = base_y + s_len * math.cos(tilt) + curl * math.sin(math.pi * u) * 0.14
        for ic in range(cols + 1):
            v = (ic / cols) * 2.0 - 1.0  # -1..1 across width
            # Subtle concave cupping
            cup = (1.0 - v * v) * 0.045 * math.sin(math.pi * u)
            lx = rad - cup
            ly = py
            lz = v * half_w
            verts.append([lx, ly, lz])
    # Add thin backing face offset slightly for solid double-sided look
    tris = []
    stride = cols + 1
    for ir in range(rows):
        for ic in range(cols):
            a = ir * stride + ic
            b = (ir + 1) * stride + ic
            c = (ir + 1) * stride + ic + 1
            d = ir * stride + ic + 1
            tris.append([a, b, c])
            tris.append([a, c, d])
    pts = transform_points(np.array(verts, dtype=np.float32), (0.0, angle_y, 0.0), (0.0, 0.0, 0.0))
    mb.add_mesh(pts, np.array(tris, dtype=np.uint32), color, smooth=True)


def build_model_11_palace_lantern() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    crimson = (0.64, 0.12, 0.14)
    mahogany = (0.32, 0.12, 0.09)
    gold = (0.94, 0.74, 0.28)
    amber_silk = (0.98, 0.82, 0.44)
    tassel_red = (0.82, 0.14, 0.18)

    # Top suspension ring & carved lotus finial
    mb.add_torus((0.0, 1.08, 0.0), major_r=0.10, minor_r=0.02, color=gold, u_segs=24, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_cylinder((0.0, 0.90, 0.0), 0.18, 0.04, 0.24, gold, segs=8, smooth=False)

    # Stepped octagonal palace roof canopy
    mb.add_cylinder((0.0, 0.72, 0.0), 0.56, 0.22, 0.22, crimson, segs=8, smooth=False)
    mb.add_cylinder((0.0, 0.58, 0.0), 0.78, 0.54, 0.14, mahogany, segs=8, smooth=False)
    # 8 golden roof eaves ridges hugging the octagonal canopy slope
    for k in range(8):
        ang = k * math.pi / 4.0
        rx, rz = 0.56 * math.cos(ang), 0.56 * math.sin(ang)
        mb.add_box((rx, 0.65, rz), (0.36, 0.042, 0.042), gold, rot_xyz=(0.0, -ang, -0.34))
        # Tiny gold corner hanging bell bead at eaves tip
        ex, ez = 0.75 * math.cos(ang), 0.75 * math.sin(ang)
        add_sphere(mb, (ex, 0.55, ez), 0.038, gold, u_segs=10, v_segs=6, smooth=False)

    # Translucent glowing amber octagonal lantern core
    mb.add_cylinder((0.0, 0.06, 0.0), 0.44, 0.50, 0.86, amber_silk, segs=8, smooth=False)
    # Upper & lower carved wooden collar frames
    mb.add_cylinder((0.0, 0.48, 0.0), 0.55, 0.55, 0.07, mahogany, segs=8, smooth=False)
    mb.add_cylinder((0.0, -0.36, 0.0), 0.50, 0.50, 0.08, mahogany, segs=8, smooth=False)
    mb.add_cylinder((0.0, -0.45, 0.0), 0.36, 0.48, 0.12, crimson, segs=8, smooth=False)

    # 8 ornate vertical carved pillars & horizontal filigree rails
    for k in range(8):
        ang = k * math.pi / 4.0
        px, pz = 0.50 * math.cos(ang), 0.50 * math.sin(ang)
        mb.add_cylinder((px, 0.06, pz), 0.032, 0.036, 0.86, mahogany, segs=8, smooth=False)
        mb.add_box((px * 0.96, 0.06, pz * 0.96), (0.042, 0.08, 0.042), gold, rot_xyz=(0.0, -ang, 0.0))

    # Hanging Chinese knot & crimson silk tassel underneath
    add_sphere(mb, (0.0, -0.56, 0.0), 0.08, gold, u_segs=14, v_segs=10)
    mb.add_cylinder((0.0, -0.82, 0.0), 0.10, 0.045, 0.44, tassel_red, segs=16, smooth=True)
    return mb, 0.48, 0.34, (0.18, 0.44, 0.0)


def build_model_12_golden_compass() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    brass = (0.92, 0.74, 0.30)
    brass_dark = (0.64, 0.48, 0.18)
    navy = (0.10, 0.16, 0.28)
    crimson = (0.90, 0.18, 0.22)
    ivory = (0.96, 0.94, 0.88)

    # Main stepped nautical brass body casing (kept cleanly below navy dial for z-order clarity)
    mb.add_cylinder((0.0, -0.14, 0.0), 0.84, 0.86, 0.16, brass_dark, segs=48)
    mb.add_torus((0.0, 0.08, 0.0), major_r=0.84, minor_r=0.075, color=brass, u_segs=48, v_segs=14)
    # Recessed dark navy compass dial plate (cleanly above casing, cleanly below ticks/rose/needle)
    mb.add_cylinder((0.0, 0.06, 0.0), 0.78, 0.78, 0.035, navy, segs=48)

    # 12 perimeter brass degree tick bars & outer knurling studs
    for k in range(12):
        ang = k * math.pi / 6.0
        tx, tz = 0.66 * math.cos(ang), 0.66 * math.sin(ang)
        tl = 0.15 if k % 3 == 0 else 0.085
        mb.add_box((tx, 0.105, tz), (tl, 0.028, 0.030 if k % 3 == 0 else 0.018), brass, rot_xyz=(0.0, -ang, 0.0))
        kx, kz = 0.90 * math.cos(ang), 0.90 * math.sin(ang)
        mb.add_cylinder((kx, -0.02, kz), 0.032, 0.032, 0.14, brass, segs=10)

    # 8-point gilded compass rose star inset
    for k in range(8):
        ang = k * math.pi / 4.0
        r_len = 0.52 if k % 2 == 0 else 0.36
        r_wid = 0.088 if k % 2 == 0 else 0.058
        verts = np.array(
            [
                [0.0, 0.145, 0.0],
                [r_len, 0.11, 0.0],
                [0.14, 0.11, r_wid],
                [0.14, 0.11, -r_wid],
            ],
            dtype=np.float32,
        )
        tris = np.array([[0, 2, 1], [0, 1, 3]], dtype=np.uint32)
        pts = transform_points(verts, (0.0, ang, 0.0), (0.0, 0.0, 0.0))
        mb.add_mesh(pts, tris, brass if k % 2 == 0 else brass_dark, smooth=False)

    # Elevated rotating cardinal compass needle (crimson North / ivory South)
    needle_rot = 0.42
    n_verts_north = np.array([[0.0, 0.23, 0.0], [0.60, 0.18, 0.0], [0.0, 0.18, 0.082], [0.0, 0.18, -0.082]], dtype=np.float32)
    n_tris = np.array([[0, 2, 1], [0, 1, 3], [2, 3, 1]], dtype=np.uint32)
    mb.add_mesh(transform_points(n_verts_north, (0.0, needle_rot, 0.0), (0.0, 0.0, 0.0)), n_tris, crimson, smooth=False)
    mb.add_mesh(transform_points(n_verts_north, (0.0, needle_rot + math.pi, 0.0), (0.0, 0.0, 0.0)), n_tris, ivory, smooth=False)

    # Central brass pivot jewel cap
    mb.add_cylinder((0.0, 0.22, 0.0), 0.09, 0.06, 0.10, brass, segs=24)
    # Top pendant stem & suspension bail ring
    mb.add_cylinder((0.0, 0.02, -0.96), 0.09, 0.08, 0.22, brass, segs=18, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_torus((0.0, 0.02, -1.16), major_r=0.17, minor_r=0.032, color=brass, u_segs=32, v_segs=12)
    return mb, 0.82, 0.20, (0.86, 0.34, 0.0)


def build_model_13_stone_arch_bridge() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    stone = (0.72, 0.71, 0.67)
    stone_dark = (0.54, 0.54, 0.51)
    stone_light = (0.82, 0.80, 0.75)
    water = (0.18, 0.54, 0.56)
    moss = (0.28, 0.50, 0.32)

    # Canal water base slab + stone embankments
    mb.add_box((0.0, -0.42, 0.0), (2.40, 0.10, 1.36), water)
    mb.add_box((-0.94, -0.26, 0.0), (0.54, 0.26, 1.34), stone_dark)
    mb.add_box((0.94, -0.26, 0.0), (0.54, 0.26, 1.34), stone_dark)
    # Mossy bank trim
    mb.add_box((-0.98, -0.11, 0.0), (0.46, 0.05, 1.28), moss)
    mb.add_box((0.98, -0.11, 0.0), (0.46, 0.05, 1.28), moss)

    # Graceful semicircular single-arch stone ring (15 voussoir wedge blocks)
    arch_r = 0.62
    arch_cy = -0.32
    bridge_w = 0.62
    n_arch = 15
    for k in range(n_arch):
        a = math.pi * (k + 0.5) / n_arch
        ax = -arch_r * math.cos(a)
        ay = arch_cy + arch_r * math.sin(a)
        col = stone_light if k % 2 == 0 else stone
        mb.add_box((ax, ay, 0.0), (0.15, 0.14, bridge_w), col, rot_xyz=(0.0, 0.0, math.pi / 2 - a))

    # Spandrel side walls filling between arch and upper deck
    for side_x in (-1, 1):
        for step_i in range(4):
            sx = side_x * (0.48 + step_i * 0.14)
            sh = 0.34 - step_i * 0.06
            sy = -0.28 + sh * 0.5
            mb.add_box((sx, sy, 0.0), (0.15, sh, bridge_w * 0.94), stone_dark)

    # Curved arched pedestrian bridge deck + stepped approach slabs
    n_deck = 17
    for k in range(n_deck):
        u = -1.0 + 2.0 * k / (n_deck - 1)  # -1..1
        dx = u * 0.98
        dy = -0.06 + 0.44 * math.cos(u * math.pi * 0.5) ** 1.15
        slope = -0.44 * (math.pi * 0.5) * math.sin(u * math.pi * 0.5) * 0.85
        ang_z = math.atan(slope)
        mb.add_box((dx, dy, 0.0), (0.15, 0.075, bridge_w + 0.06), stone_light, rot_xyz=(0.0, 0.0, ang_z))
        # Carved stone balustrade posts & top rail on front & back edges
        if k % 2 == 0:
            for z_side in (-bridge_w * 0.5, bridge_w * 0.5):
                mb.add_box((dx, dy + 0.12, z_side), (0.06, 0.20, 0.06), stone)
                add_sphere(mb, (dx, dy + 0.24, z_side), 0.036, stone_light, u_segs=10, v_segs=6, smooth=False)
        for z_side in (-bridge_w * 0.5, bridge_w * 0.5):
            mb.add_box((dx, dy + 0.17, z_side), (0.15, 0.04, 0.05), stone_light, rot_xyz=(0.0, 0.0, ang_z))

    # Small classical Jiangnan stone garden lantern on one bank corner
    mb.add_cylinder((-0.96, 0.04, 0.44), 0.07, 0.05, 0.22, stone, segs=6, smooth=False)
    mb.add_cylinder((-0.96, 0.20, 0.44), 0.09, 0.02, 0.10, stone_dark, segs=6, smooth=False)
    return mb, 0.14, 0.72, (0.34, 0.48, 0.0)


def build_model_14_scifi_drone() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    chassis = (0.18, 0.21, 0.28)
    armor = (0.86, 0.89, 0.94)
    cyan = (0.06, 0.92, 1.0)
    dark = (0.10, 0.12, 0.16)
    blade_c = (0.28, 0.34, 0.44)

    # Aerodynamic faceted central fuselage
    mb.add_box((0.0, 0.06, 0.0), (0.48, 0.18, 0.78), chassis)
    mb.add_box((0.0, 0.16, -0.02), (0.36, 0.08, 0.62), armor)
    # Glowing cyan front sensor visor strip
    mb.add_box((0.0, 0.07, 0.39), (0.34, 0.055, 0.04), cyan)
    # Underside gimbal camera pod & sapphire lens
    mb.add_box((0.0, -0.08, 0.20), (0.16, 0.14, 0.16), dark)
    mb.add_cylinder((0.0, -0.09, 0.29), 0.062, 0.062, 0.08, dark, segs=20, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_cylinder((0.0, -0.09, 0.33), 0.046, 0.046, 0.02, cyan, segs=20, rot_xyz=(math.pi / 2, 0.0, 0.0))

    # 4 diagonal swept rotor arms + brushless motors + shroud rings + dual-blade propellers
    arm_angles = [math.pi * 0.25, math.pi * 0.75, math.pi * 1.25, math.pi * 1.75]
    for idx, ang in enumerate(arm_angles):
        ca, sa = math.cos(ang), math.sin(ang)
        # Swept diagonal arm
        mb.add_box((ca * 0.42, 0.06, sa * 0.42), (0.64, 0.055, 0.085), chassis, rot_xyz=(0.0, -ang, 0.0))
        # Motor nacelle at tip
        mx, mz = ca * 0.72, sa * 0.72
        mb.add_cylinder((mx, 0.09, mz), 0.085, 0.075, 0.14, dark, segs=20)
        mb.add_torus((mx, 0.11, mz), major_r=0.088, minor_r=0.015, color=cyan, u_segs=24, v_segs=8)
        # Protective ducted shroud ring around rotor
        mb.add_torus((mx, 0.16, mz), major_r=0.33, minor_r=0.022, color=armor, u_segs=32, v_segs=10)
        # Rotor hub + twin swept propeller blades
        mb.add_cylinder((mx, 0.18, mz), 0.036, 0.024, 0.06, armor, segs=14)
        rot_b = ang + 0.4 * idx
        mb.add_box((mx, 0.18, mz), (0.56, 0.014, 0.065), blade_c, rot_xyz=(0.08, rot_b, 0.0))
        mb.add_box((mx, 0.18, mz), (0.065, 0.014, 0.56), blade_c, rot_xyz=(0.0, rot_b, 0.08))

    # Twin sleek landing skids underneath
    for sx in (-0.28, 0.28):
        mb.add_box((sx, -0.22, 0.0), (0.04, 0.04, 0.66), dark)
        mb.add_box((sx * 0.85, -0.10, 0.18), (0.035, 0.24, 0.04), chassis, rot_xyz=(0.0, 0.0, -0.25 if sx > 0 else 0.25))
        mb.add_box((sx * 0.85, -0.10, -0.18), (0.035, 0.24, 0.04), chassis, rot_xyz=(0.0, 0.0, -0.25 if sx > 0 else 0.25))

    return mb, 0.72, 0.24, (0.36, 0.52, 0.0)


def build_model_15_jade_lotus_base() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    rosewood = (0.28, 0.14, 0.10)
    gold = (0.94, 0.76, 0.30)
    jade_deep = (0.14, 0.64, 0.52)
    jade_mid = (0.28, 0.80, 0.66)
    jade_light = (0.54, 0.92, 0.80)

    # Carved circular rosewood & gold plinth base
    mb.add_cylinder((0.0, -0.44, 0.0), 0.72, 0.66, 0.14, rosewood, segs=40)
    mb.add_torus((0.0, -0.37, 0.0), major_r=0.66, minor_r=0.025, color=gold, u_segs=40, v_segs=10)
    mb.add_cylinder((0.0, -0.30, 0.0), 0.52, 0.44, 0.16, jade_deep, segs=32)

    # Three concentric tiers of sculpted curved jade lotus petals
    # Outer tier (10 broad open petals)
    for k in range(10):
        ang = k * (2 * math.pi / 10.0)
        add_curved_petal(mb, ang, base_r=0.30, base_y=-0.26, length=0.68, width=0.40, tilt_deg=64.0, curl=0.42, color=jade_deep)
    # Middle tier (10 uplifted celadon petals, rotated half-step)
    for k in range(10):
        ang = (k + 0.5) * (2 * math.pi / 10.0)
        add_curved_petal(mb, ang, base_r=0.26, base_y=-0.20, length=0.58, width=0.34, tilt_deg=44.0, curl=0.36, color=jade_mid)
    # Inner tier (8 luminous pale pearl-jade petals)
    for k in range(8):
        ang = k * (2 * math.pi / 8.0)
        add_curved_petal(mb, ang, base_r=0.20, base_y=-0.12, length=0.44, width=0.27, tilt_deg=26.0, curl=0.28, color=jade_light)

    # Golden lotus seed-pod display stage at center
    mb.add_cylinder((0.0, -0.02, 0.0), 0.24, 0.34, 0.22, gold, segs=32)
    mb.add_torus((0.0, 0.09, 0.0), major_r=0.34, minor_r=0.024, color=(0.98, 0.86, 0.46), u_segs=32, v_segs=10)
    # Decorative golden lotus seeds embedded on platform top
    for k in range(6):
        ang = k * math.pi / 3.0
        add_sphere(mb, (0.18 * math.cos(ang), 0.10, 0.18 * math.sin(ang)), 0.036, (0.98, 0.88, 0.52), u_segs=10, v_segs=6)
    add_sphere(mb, (0.0, 0.10, 0.0), 0.042, (0.98, 0.90, 0.58), u_segs=10, v_segs=6)
    return mb, 0.36, 0.22, (0.58, 0.42, 0.0)


def build_model_16_retro_crt_monitor() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    walnut = (0.46, 0.27, 0.14)
    bezel = (0.16, 0.17, 0.20)
    screen = (0.18, 0.52, 0.60)
    screen_hi = (0.28, 0.68, 0.76)
    silver = (0.84, 0.86, 0.90)
    amber = (0.98, 0.64, 0.18)

    # Classic walnut wooden TV cabinet (main body sits cleanly behind z=0.25 front bay)
    mb.add_box((0.0, 0.08, -0.18), (1.38, 0.98, 0.78), walnut)
    # Walnut outer front frame molding around faceplate (non-overlapping top/bot/left/right strips)
    mb.add_box((0.0, 0.53, 0.28), (1.38, 0.08, 0.14), walnut)
    mb.add_box((0.0, -0.37, 0.28), (1.38, 0.08, 0.14), walnut)
    mb.add_box((-0.65, 0.08, 0.28), (0.08, 0.84, 0.14), walnut)
    mb.add_box((0.65, 0.08, 0.28), (0.08, 0.84, 0.14), walnut)
    # Recessed rear CRT tube housing
    mb.add_box((0.0, 0.06, -0.68), (0.86, 0.66, 0.26), (0.22, 0.20, 0.18))
    # Front surround split cleanly into left bezel bay & right control panel (disjoint X ranges -> zero Z-overlap!)
    mb.add_box((-0.16, 0.08, 0.30), (0.86, 0.82, 0.04), bezel)
    mb.add_box((0.44, 0.08, 0.32), (0.32, 0.82, 0.05), (0.20, 0.21, 0.25))

    # Chamfered retro rounded-corner CRT screen protruding cleanly forward (z=0.36..0.43)
    crt_poly = [
        (-0.37, -0.25), (-0.30, -0.31), (0.30, -0.31), (0.37, -0.25),
        (0.37, 0.25), (0.30, 0.31), (-0.30, 0.31), (-0.37, 0.25),
    ]
    mb.add_extruded_polygon(crt_poly, depth=0.05, color=screen, center=(-0.16, 0.08, 0.37))
    # Subtle inner luminous curved phosphor glass crown
    crt_inner = [(x * 0.86, y * 0.84) for x, y in crt_poly]
    mb.add_extruded_polygon(crt_inner, depth=0.04, color=screen_hi, center=(-0.16, 0.08, 0.41))

    # Crisp metallic silver TV frame surround around CRT screen
    mb.add_box((-0.16, 0.415, 0.385), (0.82, 0.04, 0.05), silver)
    mb.add_box((-0.16, -0.255, 0.385), (0.82, 0.04, 0.05), silver)
    mb.add_box((-0.555, 0.08, 0.385), (0.04, 0.71, 0.05), silver)
    mb.add_box((0.235, 0.08, 0.385), (0.04, 0.71, 0.05), silver)

    # Right control panel: two rotary metallic dials + amber power LED + speaker grille slats
    for y_dial in (0.30, 0.12):
        mb.add_cylinder((0.44, y_dial, 0.40), 0.075, 0.068, 0.08, silver, segs=24, rot_xyz=(math.pi / 2, 0.0, 0.0))
        mb.add_box((0.44, y_dial, 0.45), (0.025, 0.11, 0.025), bezel, rot_xyz=(0.0, 0.0, 0.5))
    add_sphere(mb, (0.44, -0.02, 0.39), 0.030, amber, u_segs=12, v_segs=8)
    for k in range(5):
        mb.add_box((0.44, -0.10 - k * 0.042, 0.385), (0.22, 0.018, 0.025), silver)

    # Top swivel antenna base + twin V-shaped metallic rabbit ears
    mb.add_cylinder((0.0, 0.60, 0.04), 0.14, 0.10, 0.07, bezel, segs=20)
    mb.add_cylinder((-0.26, 0.96, 0.04), 0.014, 0.009, 0.84, silver, segs=12, rot_xyz=(0.0, 0.0, 0.58))
    mb.add_cylinder((0.26, 0.96, 0.04), 0.014, 0.009, 0.84, silver, segs=12, rot_xyz=(0.0, 0.0, -0.58))
    add_sphere(mb, (-0.49, 1.31, 0.04), 0.032, silver, u_segs=10, v_segs=6)
    add_sphere(mb, (0.49, 1.31, 0.04), 0.032, silver, u_segs=10, v_segs=6)

    # Four angled mid-century tapered legs with brass tips
    for sx in (-0.52, 0.52):
        for sz in (-0.34, 0.22):
            rx = -0.16 if sz > 0 else 0.16
            rz = -0.16 if sx > 0 else 0.16
            mb.add_cylinder((sx, -0.52, sz), 0.026, 0.048, 0.34, walnut, segs=12, rot_xyz=(rx, 0.0, rz))
            mb.add_cylinder((sx * 1.06, -0.68, sz * 1.08), 0.024, 0.028, 0.06, (0.90, 0.74, 0.30), segs=12)

    return mb, 0.38, 0.40, (0.20, 0.44, 0.0)


def build_v3_3d_models() -> None:
    specs = [
        ("model_11_古风八角宫灯道具_PalaceLantern", build_model_11_palace_lantern),
        ("model_12_航海鎏金罗盘道具_GoldenCompass", build_model_12_golden_compass),
        ("model_13_江南单孔石拱桥微缩_StoneArchBridge", build_model_13_stone_arch_bridge),
        ("model_14_科幻四旋翼航拍无人机_SciFiDrone", build_model_14_scifi_drone),
        ("model_15_晶莹碧玉莲花底座_JadeLotusBase", build_model_15_jade_lotus_base),
        ("model_16_复古显像管电视道具_RetroCRTMonitor", build_model_16_retro_crt_monitor),
    ]
    for stem, fn in specs:
        mb, metallic, roughness, cam_rot = fn()
        pos, nrm, col, idx = mb.build()
        glb_p = MODEL_DIR / f"{stem}.glb"
        obj_p = MODEL_DIR / f"{stem}.obj"
        mtl_p = MODEL_DIR / f"{stem}.mtl"
        png_p = MODEL_DIR / f"{stem}_preview.png"
        export_glb(glb_p, pos, nrm, col, idx, metallic=metallic, roughness=roughness, name=stem)
        export_obj_mtl(obj_p, mtl_p, pos, nrm, col, idx, name=stem)
        render_preview_png(png_p, pos, nrm, col, idx, cam_rot=cam_rot)
        print(f"[OK] {stem}: {len(pos)} verts, {len(idx)//3} tris -> .glb ({glb_p.stat().st_size//1024} KB)")


# ==================== 6. 5 NEW 33x33x33 .CUBE 3D LUTs (lut_11..lut_15) ====================


def build_v3_luts() -> None:
    def lut_black_gold_luxury(rgb: np.ndarray) -> np.ndarray:
        r, g, b = s_curve(rgb[:, 0], 0.38), s_curve(rgb[:, 1], 0.36), s_curve(rgb[:, 2], 0.40)
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        # Identify warm tones (R > B) vs cool tones (B >= R)
        warm_mask = np.clip((r - b) * 1.8 + 0.25, 0.0, 1.0)
        hi = np.clip((luma - 0.35) / 0.65, 0.0, 1.0) ** 1.1
        # Deepen blacks & selectively desaturate cool channels while gilding warm highlights
        sat_factor = 0.28 + 0.88 * warm_mask
        base = np.stack([r, g, b], axis=-1)
        lum_col = luma[:, None]
        res = lum_col + (base - lum_col) * sat_factor[:, None]
        res[:, 0] = np.clip(res[:, 0] * 0.96 + 0.085 * hi, 0.0, 1.0)
        res[:, 1] = np.clip(res[:, 1] * 0.94 + 0.048 * hi, 0.0, 1.0)
        res[:, 2] = np.clip(res[:, 2] * 0.88 - 0.045 * hi, 0.0, 1.0)
        return res

    def lut_ink_wash_desat(rgb: np.ndarray) -> np.ndarray:
        r, g, b = s_curve(rgb[:, 0], 0.10), s_curve(rgb[:, 1], 0.10), s_curve(rgb[:, 2], 0.10)
        # Rice-paper lifted matte blacks & gentle highlight ceiling
        r = 0.045 + 0.91 * r
        g = 0.050 + 0.91 * g
        b = 0.054 + 0.90 * b
        res = np.stack([r, g, b], axis=-1)
        luma = (0.2126 * r + 0.7152 * g + 0.0722 * b)[:, None]
        # Poetic low-saturation ink-wash palette (38% color retention)
        res = luma + (res - luma) * 0.38
        sh = np.clip((0.55 - luma[:, 0]) / 0.55, 0.0, 1.0)
        hi = np.clip((luma[:, 0] - 0.55) / 0.45, 0.0, 1.0)
        # Cool slate-cyan ink shadows, soft antique paper warmth in highlights
        res[:, 0] += -0.028 * sh + 0.022 * hi
        res[:, 1] += 0.008 * sh + 0.012 * hi
        res[:, 2] += 0.032 * sh - 0.015 * hi
        return res

    def lut_autumn_caramel(rgb: np.ndarray) -> np.ndarray:
        r, g, b = s_curve(rgb[:, 0], 0.24), s_curve(rgb[:, 1], 0.22), s_curve(rgb[:, 2], 0.20)
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        sh = np.clip((0.50 - luma) / 0.50, 0.0, 1.0)
        mid = np.exp(-((luma - 0.50) / 0.32) ** 2)
        hi = np.clip((luma - 0.55) / 0.45, 0.0, 1.0)
        # Espresso-warm matte shadows, caramel amber midtones, creamy warm highlights
        r2 = 0.032 + 0.94 * r + 0.042 * sh + 0.075 * mid + 0.035 * hi
        g2 = 0.022 + 0.92 * g + 0.012 * sh + 0.024 * mid + 0.018 * hi
        b2 = 0.016 + 0.86 * b - 0.010 * sh - 0.055 * mid - 0.028 * hi
        res = np.stack([r2, g2, b2], axis=-1)
        lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
        return lum2 + (res - lum2) * 1.08

    def lut_cyber_violet_cyan(rgb: np.ndarray) -> np.ndarray:
        r, g, b = s_curve(rgb[:, 0], 0.38), s_curve(rgb[:, 1], 0.34), s_curve(rgb[:, 2], 0.40)
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        sh = np.clip((0.52 - luma) / 0.52, 0.0, 1.0)
        hi = np.clip((luma - 0.42) / 0.58, 0.0, 1.0)
        # Electric cyan shadows + neon violet/magenta highlights
        r2 = r - 0.055 * sh + 0.115 * hi
        g2 = g + 0.078 * sh - 0.050 * hi
        b2 = b + 0.118 * sh + 0.095 * hi
        res = np.stack([r2, g2, b2], axis=-1)
        lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
        return lum2 + (res - lum2) * 1.32

    def lut_creamy_bright_clean(rgb: np.ndarray) -> np.ndarray:
        # High-key airy gamma lift + silky soft S-curve
        r = np.power(np.clip(rgb[:, 0], 1e-6, 1.0), 0.86)
        g = np.power(np.clip(rgb[:, 1], 1e-6, 1.0), 0.87)
        b = np.power(np.clip(rgb[:, 2], 1e-6, 1.0), 0.88)
        r = 0.028 + 0.955 * s_curve(r, 0.08)
        g = 0.026 + 0.955 * s_curve(g, 0.08)
        b = 0.024 + 0.945 * s_curve(b, 0.08)
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        hi = np.clip((luma - 0.40) / 0.60, 0.0, 1.0)
        # Creamy peach-ivory warmth in bright highlights
        r2 = r + 0.032 * hi
        g2 = g + 0.018 * hi
        b2 = b - 0.008 * hi + 0.016 * (1.0 - hi)
        res = np.stack([r2, g2, b2], axis=-1)
        lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
        return lum2 + (res - lum2) * 0.94

    write_cube_lut(LUT_DIR / "lut_11_黑金奢华商业质感_BlackGoldLuxury.cube", "Black Gold Luxury", lut_black_gold_luxury)
    write_cube_lut(LUT_DIR / "lut_12_江南水墨青灰低饱和_InkWashDesat.cube", "Ink Wash Desat", lut_ink_wash_desat)
    write_cube_lut(LUT_DIR / "lut_13_秋日暖棕焦糖胶片_AutumnCaramel.cube", "Autumn Caramel Film", lut_autumn_caramel)
    write_cube_lut(LUT_DIR / "lut_14_赛博紫青高饱和夜景_CyberVioletCyan.cube", "Cyber Violet Cyan", lut_cyber_violet_cyan)
    write_cube_lut(LUT_DIR / "lut_15_高调清新奶油治愈风_CreamyBrightClean.cube", "Creamy Bright Clean", lut_creamy_bright_clean)
    print("[OK] Generated 5 new 33x33x33 .cube 3D LUTs (lut_11..lut_15).")


# ==================== SELF-VERIFICATION SUITE ====================


def self_verify() -> None:
    errors: list[str] = []

    expected_bgms = [
        ("bgm_11_深海冥想空灵合成器_68bpm_18s", 18.0),
        ("bgm_12_热血运动卡点电子鼓_136bpm_16s", 16.0),
        ("bgm_13_古典弦乐悬疑紧张四重奏_104bpm_16s", 16.0),
        ("bgm_14_江南丝竹琵琶轻快小调_108bpm_16s", 16.0),
        ("bgm_15_未来科技极简脉冲律动_122bpm_16s", 16.0),
        ("bgm_16_温暖木吉他旅拍分解和弦_96bpm_16s", 16.0),
    ]
    for stem, exp_dur in expected_bgms:
        for ext in (".wav", ".mp3"):
            p = BGM_DIR / f"{stem}{ext}"
            if not p.exists() or p.stat().st_size < 10_000:
                errors.append(f"Missing/small BGM: {p.name}")
                continue
            info = json.loads(
                subprocess.run(
                    [FFPROBE_BIN, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(p)],
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout
            )
            dur = float(info["format"]["duration"])
            if abs(dur - exp_dur) > 0.35:
                errors.append(f"BGM duration mismatch {p.name}: {dur:.2f}s != {exp_dur:.2f}s")
            if ext == ".wav":
                with wave.open(str(p), "rb") as wf:
                    if wf.getnchannels() != 2 or wf.getframerate() != 48000:
                        errors.append(f"BGM WAV format mismatch {p.name}")
                    s = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
                    rms = float(np.sqrt(np.mean(s * s)))
                    if not np.isfinite(rms) or rms < 0.02:
                        errors.append(f"BGM WAV low RMS {p.name}: {rms:.5f}")

    expected_amb = [
        "amb_09_竹林沙沙微风吹叶_10s.wav",
        "amb_10_空灵溶洞水滴回响_10s.wav",
        "amb_11_暴风雪凛冽呼啸风声_10s.wav",
        "amb_12_深海水下低频暗流_10s.wav",
        "amb_13_荒漠戈壁风沙吹拂_10s.wav",
        "amb_14_清晨草甸微风虫鸣_10s.wav",
    ]
    for name in expected_amb:
        p = AMB_DIR / name
        if not p.exists():
            errors.append(f"Missing AMB: {name}")
            continue
        with wave.open(str(p), "rb") as wf:
            dur = wf.getnframes() / wf.getframerate()
            if wf.getnchannels() != 2 or wf.getframerate() != 48000 or abs(dur - 10.0) > 0.05:
                errors.append(f"AMB format/dur mismatch {name}: ch={wf.getnchannels()}, sr={wf.getframerate()}, dur={dur:.2f}")
            s = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
            rms = float(np.sqrt(np.mean(s * s)))
            if not np.isfinite(rms) or rms < 0.01:
                errors.append(f"AMB low RMS {name}: {rms:.5f}")

    expected_sfx = [
        "sfx_23_古寺浑厚铜钟回响_TempleBell.wav",
        "sfx_24_竹简书卷展开翻页_ScrollUnroll.wav",
        "sfx_25_科幻激光蓄能发射_LaserCharge.wav",
        "sfx_26_清脆手指响指卡点_FingerSnap.wav",
        "sfx_27_深沉战鼓单次重击_WarDrumHit.wav",
        "sfx_28_金属风铃清脆微风_WindChime.wav",
        "sfx_29_近景雷霆炸裂轰鸣_ThunderCrack.wav",
        "sfx_30_水流急速涌过转场_WaterRush.wav",
        "sfx_31_电子故障短促断讯_ShortGlitch.wav",
        "sfx_32_复古胶片快进咔哒_FilmRollClick.wav",
        "sfx_33_水晶清脆共鸣闪烁_CrystalPing.wav",
        "sfx_34_低频悬疑暗涌持续_DarkDrone_3s.wav",
    ]
    for name in expected_sfx:
        p = SFX_DIR / name
        if not p.exists():
            errors.append(f"Missing SFX: {name}")
            continue
        with wave.open(str(p), "rb") as wf:
            dur = wf.getnframes() / wf.getframerate()
            if wf.getnchannels() != 2 or wf.getframerate() != 48000 or dur < 0.2:
                errors.append(f"SFX format/dur invalid {name}")
            s = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
            rms = float(np.sqrt(np.mean(s * s)))
            if not np.isfinite(rms) or rms < 0.008:
                errors.append(f"SFX low RMS {name}: {rms:.5f}")

    expected_ui = [
        ("ui_19_通用四分屏网格遮罩_1920x1080.png", (1920, 1080)),
        ("ui_20_圆形望远镜视窗暗场遮罩_1920x1080.png", (1920, 1080)),
        ("ui_21_上下双向柔和字幕暗场渐变_1080x1920.png", (1080, 1920)),
        ("ui_22_金色双线古典竖版书签底板_600x1200.png", (600, 1200)),
        ("ui_23_赛博六边形科技边角框_1920x1080.png", (1920, 1080)),
        ("ui_24_角落柔和暖金光晕叠加层_1920x1080.png", (1920, 1080)),
        ("ui_25_空白章节序号几何徽章组_1080x360.png", (1080, 360)),
        ("ui_26_极简白细线电影留白画框_1920x1080.png", (1920, 1080)),
    ]
    for name, exp_size in expected_ui:
        p = OVERLAY_DIR / name
        if not p.exists() or p.stat().st_size < 5_000:
            errors.append(f"Missing/small UI PNG: {name} ({p.stat().st_size if p.exists() else 0} B)")
            continue
        with Image.open(p) as im:
            if im.mode != "RGBA" or im.size != exp_size:
                errors.append(f"UI mode/size mismatch {name}: {im.mode} {im.size} != RGBA {exp_size}")
            else:
                a = np.asarray(im.getchannel("A"))
                if not (a == 0).any() or not (a > 180).any():
                    errors.append(f"UI alpha invalid range {name}: min={a.min()}, max={a.max()}")

    expected_models = [
        "model_11_古风八角宫灯道具_PalaceLantern",
        "model_12_航海鎏金罗盘道具_GoldenCompass",
        "model_13_江南单孔石拱桥微缩_StoneArchBridge",
        "model_14_科幻四旋翼航拍无人机_SciFiDrone",
        "model_15_晶莹碧玉莲花底座_JadeLotusBase",
        "model_16_复古显像管电视道具_RetroCRTMonitor",
    ]
    for stem in expected_models:
        glb = MODEL_DIR / f"{stem}.glb"
        if not glb.exists():
            errors.append(f"Missing GLB: {glb.name}")
            continue
        data = glb.read_bytes()
        magic, version, total_len = struct.unpack_from("<III", data, 0)
        if magic != 0x46546C67 or version != 2 or total_len != len(data):
            errors.append(f"Invalid GLB header: {glb.name}")
        c0_len, c0_type = struct.unpack_from("<II", data, 12)
        jobj = json.loads(data[20 : 20 + c0_len].decode("utf-8"))
        c1_off = 20 + c0_len
        c1_len, c1_type = struct.unpack_from("<II", data, c1_off)
        if c0_type != 0x4E4F534A or c1_type != 0x004E4942:
            errors.append(f"Invalid GLB chunks: {glb.name}")
        accs = jobj.get("accessors", [])
        if len(accs) < 4 or "min" not in accs[0] or "max" not in accs[0] or accs[3].get("count", 0) // 3 <= 20:
            errors.append(f"Invalid GLB geometry: {glb.name}")
        for bv in jobj.get("bufferViews", []):
            if bv["byteOffset"] + bv["byteLength"] > c1_len:
                errors.append(f"GLB bufferView out of bounds: {glb.name}")
        for ext in (".obj", ".mtl", "_preview.png"):
            comp = MODEL_DIR / f"{stem}{ext}"
            if not comp.exists() or comp.stat().st_size < 100:
                errors.append(f"Missing companion 3D file: {comp.name}")

    expected_luts = [
        "lut_11_黑金奢华商业质感_BlackGoldLuxury.cube",
        "lut_12_江南水墨青灰低饱和_InkWashDesat.cube",
        "lut_13_秋日暖棕焦糖胶片_AutumnCaramel.cube",
        "lut_14_赛博紫青高饱和夜景_CyberVioletCyan.cube",
        "lut_15_高调清新奶油治愈风_CreamyBrightClean.cube",
    ]
    for name in expected_luts:
        lut = LUT_DIR / name
        if not lut.exists():
            errors.append(f"Missing LUT: {name}")
            continue
        lut_esc = str(lut).replace("\\", "\\\\").replace(":", "\\:")
        res = subprocess.run(
            [
                FFMPEG_BIN,
                "-hide_banner",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                "testsrc=size=160x90:duration=0.1",
                "-vf",
                f"lut3d='{lut_esc}'",
                "-frames:v",
                "1",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            errors.append(f"FFmpeg lut3d failed on {name}: {res.stderr.strip()}")

    if errors:
        print(f"[FAIL] Self-verification found {len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("[PASS] ALL V3 audio-3d SELF-CHECKS PASSED (6 BGMs WAV+MP3, 6 AMBs, 12 SFX, 8 RGBA UI PNGs, 6 3D Models, 5 LUTs)!")


def main() -> None:
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    AMB_DIR.mkdir(parents=True, exist_ok=True)
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    OVERLAY_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    LUT_DIR.mkdir(parents=True, exist_ok=True)

    build_v3_bgms()
    build_v3_ambience()
    build_v3_sfx()
    build_v3_overlays()
    build_v3_3d_models()
    build_v3_luts()
    self_verify()


if __name__ == "__main__":
    main()
