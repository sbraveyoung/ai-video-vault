#!/usr/bin/env python3
"""Build V5 Round 3 universal non-vocal audio pack:
- 10 loopable stereo instrumental BGMs (bgm_23..bgm_32, 48kHz WAV + 192k MP3, 16-20s)
- 10 seamless 10s 48kHz stereo natural/environmental ambience WAVs (amb_21..amb_30)
- 25 crisp 48kHz stereo universal editing SFX WAVs (sfx_51..sfx_75)

Strictly ZERO human vocals/speech/lyrics. Does not touch any earlier scripts or files.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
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
from build_v2_audio_pack import synth_epic_brass
from build_v3_audio_3d_luts import (
    FFPROBE_BIN,
    butter_band,
    butter_high,
    butter_low,
    make_loop_crossfade,
    synth_acoustic_guitar,
    synth_bamboo_dizi,
    synth_bowed_string,
    synth_shimmer_pad,
    synth_supersaw_stab,
    synth_woodblock,
    wav_to_mp3_v3,
)
from build_v4_audio_pack2 import synth_marimba, synth_upright_pizz

BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"
AMB_DIR = ROOT / "02_audio_音频素材" / "ambience_自然环境底噪"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"


# ==================== ADDITIONAL INSTRUMENT SYNTHS ====================


def synth_erhu(midi: float, dur: float, slide_from: float | None = None) -> np.ndarray:
    """Expressive bowed Chinese Erhu with silky vibrato & resonant nasal formant."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f1 = midi_to_hz(midi)
    if slide_from is not None:
        f0 = midi_to_hz(slide_from)
        freq = f1 + (f0 - f1) * np.exp(-t * 10.0)
    else:
        freq = np.full(n, f1, dtype=np.float64)
    vib = 1.0 + 0.0085 * np.sin(2.0 * math.pi * 5.6 * t) * np.clip(t / 0.25, 0.0, 1.0)
    ph = 2.0 * math.pi * np.cumsum(freq * vib) / SR
    sig = sum((0.72 / (k ** 0.85)) * np.sin(k * ph) for k in range(1, 9))
    # Erhu python-skin soundbox bandpass resonance + warmth
    b_res, a_res = butter_band(420.0, 2900.0, order=2)
    b_lp, a_lp = butter_low(3600.0, order=2)
    shaped = 0.65 * signal.lfilter(b_res, a_res, sig) + 0.45 * signal.lfilter(b_lp, a_lp, sig)
    env = (np.clip(t / 0.14, 0.0, 1.0) ** 1.2) * np.clip((dur - t) / 0.18, 0.0, 1.0)
    return shaped * env * 0.50


def synth_distorted_power_chord(root_midi: float, dur: float, seed: int = 1) -> np.ndarray:
    """Overdriven electric rock guitar power chord (root + 5th + octave) with cabinet filter."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    chord = (
        0.70 * synth_karplus_pluck(root_midi, dur, brightness=0.996, seed=seed)
        + 0.55 * synth_karplus_pluck(root_midi + 7, dur, brightness=0.995, seed=seed + 1)
        + 0.35 * synth_karplus_pluck(root_midi + 12, dur, brightness=0.994, seed=seed + 2)
    )
    # Tube amp asymmetric overdrive + 4x12 guitar cabinet lowpass/mid contour
    driven = np.tanh(chord * 5.5 + 0.18 * (chord ** 2))
    b_cab, a_cab = butter_band(110.0, 3800.0, order=2)
    cab = signal.lfilter(b_cab, a_cab, driven)
    env = (1.0 - np.exp(-t * 240.0)) * np.clip((dur - t) / 0.04, 0.0, 1.0)
    return cab * env * 0.55


def synth_cinema_piano(midi: float, dur: float, vel: float = 0.85) -> np.ndarray:
    """Warm felt/grand cinematic piano tone with rich body decay."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    sig = (
        1.00 * np.sin(2.0 * math.pi * f * t) * np.exp(-t * 1.15)
        + 0.46 * np.sin(2.0 * math.pi * f * 2.0004 * t) * np.exp(-t * 1.9)
        + 0.22 * np.sin(2.0 * math.pi * f * 3.0012 * t) * np.exp(-t * 3.1)
        + 0.10 * np.sin(2.0 * math.pi * f * 4.0025 * t) * np.exp(-t * 4.8)
        + 0.05 * np.sin(2.0 * math.pi * f * 5.004 * t) * np.exp(-t * 7.2)
    )
    hammer = np.sin(2.0 * math.pi * (f * 3.5) * t) * np.exp(-t * 85.0) * 0.10
    b_lp, a_lp = butter_low(min(4800.0, f * 9.0), order=2)
    tone = signal.lfilter(b_lp, a_lp, sig + hammer)
    env = (1.0 - np.exp(-t * 320.0)) * np.clip((dur - t) / 0.08, 0.0, 1.0)
    return tone * env * vel * 0.48


def synth_crash_cymbal(dur: float = 1.4, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = rng.standard_normal(n)
    b_hi, a_hi = butter_band(3400.0, 12500.0, order=2)
    cym = signal.lfilter(b_hi, a_hi, noise) * (1.0 - np.exp(-t * 220.0)) * np.exp(-t * 2.8)
    return cym * 0.42


# ==================== 1. 10 LOOPABLE STEREO BGMs (bgm_23..bgm_32) ====================


def build_v5_bgms() -> None:
    # BGM 23: Ethereal Guofeng Dizi Flute & Erhu (78 BPM, 18s)
    bpm, dur = 78.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.5) * SR), 2), dtype=np.float64)
    # A minor pentatonic ethereal Guofeng (A, C, D, E, G)
    chords = [[45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59], [45, 52, 57, 64]]
    erhu_lines = [
        [(0.0, 69, 1.8, 67), (2.0, 72, 1.8, 69)],
        [(0.0, 74, 1.5, 72), (1.5, 72, 0.5, None), (2.0, 69, 1.8, 72)],
        [(0.0, 67, 1.8, 64), (2.0, 69, 1.8, 67)],
        [(0.0, 72, 1.5, 69), (1.5, 74, 0.5, None), (2.0, 76, 1.9, 74)],
    ]
    dizi_lines = [
        [(0.5, 81, 1.0), (2.5, 79, 1.2)],
        [(0.5, 76, 1.2), (2.5, 74, 1.2)],
        [(0.5, 79, 1.2), (2.5, 76, 1.2)],
        [(0.5, 81, 1.4), (2.5, 79, 1.2)],
    ]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch = chords[bar % 4]
        place(buf, synth_shimmer_pad(ch, 4.3 * beat), t0, gain=0.40)
        # Flowing Guzheng pentatonic harp arpeggio
        arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[2] + 12, ch[1] + 12, ch[3] + 12, ch[2] + 12]
        for idx, an in enumerate(arp):
            place(buf, synth_karplus_pluck(an, 1.5, 0.996, seed=2300 + bar * 10 + idx), t0 + idx * 0.5 * beat, gain=0.46, pan=-0.38 + 0.11 * idx)
        for off, en, edur, sl in erhu_lines[bar % 4]:
            place(buf, synth_erhu(en, edur * beat, slide_from=sl), t0 + off * beat, gain=0.72, pan=-0.22)
        for off, dn, ddur in dizi_lines[bar % 4]:
            place(buf, synth_bamboo_dizi(dn, ddur * beat, seed=2360 + bar * 4 + int(off)), t0 + off * beat, gain=0.58, pan=0.28)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.46, decay_s=2.0), dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_23_古风笛子二胡空灵_78bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 24: Cyberpunk Synthwave Pulse (126 BPM, 16s)
    bpm, dur = 126.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    prog = [
        ([45, 52, 57, 60], 33, [69, 72, 76, 72]),  # Am
        ([41, 48, 53, 57], 29, [69, 72, 77, 72]),  # F
        ([48, 55, 60, 64], 36, [72, 76, 79, 76]),  # C
        ([43, 50, 55, 59], 31, [71, 74, 79, 74]),  # G
    ]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, arp = prog[bar % 4]
        place(buf, synth_supersaw_stab(ch, 3.9 * beat, cutoff_hz=2600.0), t0, gain=0.52)
        for b_i in range(4):
            bt = t0 + b_i * beat
            place(buf, synth_kick(0.30, 148.0, 44.0), bt, gain=0.88)
            if b_i in (1, 3):
                place(buf, synth_snare_clap(0.28, seed=2400 + bar * 4 + b_i), bt, gain=0.76)
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            if s16 % 2 == 0:
                place(buf, synth_saw_bass(root + (12 if s16 % 4 == 2 else 0), 0.42 * beat, cutoff_hz=760.0), st, gain=0.58)
            note = arp[s16 % 4] + (12 if (s16 // 4) % 2 else 0)
            place(buf, synth_fm_epiano(note, 0.24, 0.82), st, gain=0.42, pan=-0.58 if s16 % 2 == 0 else 0.58)
            place(buf, synth_hihat(0.036, s16 == 14, seed=2460 + bar * 16 + s16), st, gain=0.16 if s16 % 2 == 0 else 0.10, pan=0.35 if s16 % 2 else -0.35)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.28, decay_s=1.1), dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_24_赛博Synthwave脉冲_126bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 25: Guochao Pipa Electronic Beat (124 BPM, 16s)
    bpm, dur = 124.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # D minor pentatonic Guochao riff (D, F, G, A, C)
    riffs = [
        [62, 65, 67, 69, 72, 69, 67, 65],
        [62, 60, 62, 65, 69, 67, 65, 62],
        [69, 72, 74, 72, 69, 67, 65, 67],
        [65, 62, 60, 62, 65, 69, 67, 62],
    ]
    roots = [38, 34, 36, 38]  # D, Bb, C, D
    pads = [[50, 57, 62], [46, 53, 58], [48, 55, 60], [50, 57, 62]]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        place(buf, synth_warm_pad(pads[bar % 4], 4.1 * beat), t0, gain=0.34)
        for kb, kg in [(0.0, 0.94), (0.75, 0.65), (1.5, 0.85), (2.5, 0.88), (3.25, 0.60)]:
            place(buf, synth_kick(0.42, 148.0, 42.0), t0 + kb * beat, gain=kg)
        for sb in (1.0, 3.0):
            place(buf, synth_snare_clap(0.22, seed=2500 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.72)
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            acc = 0.24 if s16 % 2 == 0 else (0.20 if s16 >= 12 else 0.12)
            place(buf, synth_hihat(0.045, s16 == 14, seed=2530 + bar * 16 + s16), st, gain=acc, pan=-0.35 if s16 % 2 == 0 else 0.35)
        place(buf, synth_saw_bass(roots[bar % 4], 1.9 * beat, cutoff_hz=450.0), t0, gain=0.60)
        place(buf, synth_saw_bass(roots[bar % 4], 1.8 * beat, cutoff_hz=420.0), t0 + 2.0 * beat, gain=0.56)
        mel = riffs[bar % 4]
        for idx, pn in enumerate(mel):
            nt = t0 + idx * 0.5 * beat
            place(buf, synth_karplus_pluck(pn, 0.72, 0.995, seed=2580 + bar * 10 + idx), nt, gain=0.78, pan=-0.30 + 0.08 * idx)
            if idx in (0, 4):
                for k in range(3):
                    place(buf, synth_karplus_pluck(pn + 12, 0.28, 0.992, seed=2650 + bar * 8 + k), nt + k * 0.04, gain=0.32, pan=0.35)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.25, decay_s=1.0), dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_25_国潮琵琶电子_124bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 26: Healing Fingerstyle Acoustic Guitar (88 BPM, 18s)
    bpm, dur = 88.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.5) * SR), 2), dtype=np.float64)
    # Warm C major healing Travis-picking progression: Cmaj7 -> Am7 -> Fmaj7 -> G6
    prog = [
        ([48, 52, 55, 59, 64], [72, 71, 67, 64]),
        ([45, 52, 55, 60, 64], [72, 69, 67, 64]),
        ([41, 48, 53, 57, 64], [69, 67, 65, 64]),
        ([43, 50, 55, 59, 64], [67, 71, 74, 71]),
    ]
    pat = [0, 2, 3, 4, 1, 3, 2, 4]
    for bar in range(7):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        st_notes, mel = prog[bar % 4]
        place(buf, synth_warm_pad(st_notes[:4], 4.2 * beat), t0, gain=0.26)
        for idx, si in enumerate(pat):
            nt = t0 + idx * 0.5 * beat
            place(buf, synth_acoustic_guitar(st_notes[si], 1.75, seed=2600 + bar * 12 + idx), nt, gain=0.78, pan=-0.26 + 0.08 * (idx % 5))
            if idx in (0, 4):
                place(buf, synth_acoustic_guitar(st_notes[0], 2.0, seed=2690 + bar * 4 + idx), nt, gain=0.62, pan=-0.10)
        for idx, mn in enumerate(mel):
            place(buf, synth_acoustic_guitar(mn, 1.35, seed=2750 + bar * 6 + idx), t0 + (0.25 + idx) * beat, gain=0.52, pan=0.26)
        place(buf, synth_kick(0.24, 92.0, 48.0), t0, gain=0.38)
        place(buf, synth_kick(0.22, 88.0, 46.0), t0 + 2.5 * beat, gain=0.30)
        for q in range(8):
            place(buf, synth_hihat(0.04, False, seed=2780 + bar * 8 + q), t0 + q * 0.5 * beat, gain=0.11, pan=0.24)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.34, decay_s=1.4), dur, xfade_s=1.1)
    p = BGM_DIR / "bgm_26_治愈指弹木吉他_88bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 27: Grand Orchestral Epic Trailer (100 BPM, 20s)
    bpm, dur = 100.0, 20.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.6) * SR), 2), dtype=np.float64)
    prog = [
        ([45, 52, 57, 60], 33, [69, 72, 76, 72]),  # Am
        ([41, 48, 53, 57], 29, [69, 65, 69, 72]),  # F
        ([48, 55, 60, 64], 36, [72, 76, 79, 76]),  # C
        ([43, 50, 55, 59], 31, [74, 71, 67, 71]),  # G
    ]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch, root, ost = prog[bar % 4]
        grow = 0.72 + 0.04 * bar
        place(buf, synth_warm_pad(ch, 4.3 * beat), t0, gain=0.45 * grow)
        place(buf, synth_epic_brass(ch[:3], 4.0 * beat), t0, gain=0.58 * grow)
        if bar % 2 == 0:
            place(buf, synth_crash_cymbal(1.6, seed=2700 + bar), t0, gain=0.45, pan=0.15)
        for tb, tg in [(0.0, 0.98), (1.0, 0.62), (1.5, 0.78), (2.5, 0.88), (3.0, 0.72), (3.5, 0.82)]:
            place(buf, synth_kick(0.55, 118.0, 34.0), t0 + tb * beat, gain=tg * grow)
        for e in range(8):
            st = t0 + e * 0.5 * beat
            place(buf, synth_bowed_string(ost[e % 4], 0.44 * beat, accent=0.85), st, gain=0.52 * grow, pan=-0.42 if e % 2 == 0 else 0.42)
            place(buf, synth_saw_bass(root, 0.46 * beat, cutoff_hz=360.0), st, gain=0.48 * grow)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.42, decay_s=2.0), dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_27_宏大交响史诗预告_100bpm_20s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 28: Suspenseful Low Cello Tension (96 BPM, 18s)
    bpm, dur = 96.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.5) * SR), 2), dtype=np.float64)
    # Dark C minor / Phrygian cello tension
    cello_bars = [
        [36, 36, 43, 44, 36, 36, 42, 43],
        [36, 36, 43, 44, 36, 43, 44, 48],
        [37, 37, 44, 43, 37, 37, 43, 41],
        [35, 35, 42, 43, 35, 43, 42, 36],
    ]
    trem_notes = [[60, 63], [60, 66], [61, 67], [59, 66]]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        c_line = cello_bars[bar % 4]
        for e, cn in enumerate(c_line):
            st = t0 + e * 0.5 * beat
            place(buf, synth_bowed_string(cn, 0.46 * beat, accent=0.92 if e % 2 == 0 else 0.70), st, gain=0.84, pan=0.18 if e % 2 else -0.18)
        for tn in trem_notes[bar % 4]:
            place(buf, synth_bowed_string(tn + 12, 4.1 * beat, tremolo_hz=12.5, accent=0.55), t0, gain=0.44, pan=-0.45 if tn % 2 else 0.45)
        for hb in (0.0, 2.0):
            place(buf, synth_kick(0.32, 82.0, 32.0), t0 + hb * beat, gain=0.72)
            place(buf, synth_kick(0.24, 72.0, 28.0), t0 + hb * beat + 0.20, gain=0.45)
        for tk in range(8):
            place(buf, synth_woodblock(0.032, 1620.0 if tk % 2 == 0 else 1340.0), t0 + tk * 0.5 * beat, gain=0.22, pan=0.35 if tk % 2 else -0.35)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.42, decay_s=1.8), dur, xfade_s=1.1)
    p = BGM_DIR / "bgm_28_悬疑低音大提琴张力_96bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 29: Lo-Fi Rainy Night Rhodes Jazz (82 BPM, 18s)
    bpm, dur = 82.0, 18.0
    beat = 60.0 / bpm
    n_ext = int((dur + 1.5) * SR)
    buf = np.zeros((n_ext, 2), dtype=np.float64)
    rng = np.random.default_rng(2929)
    # Warm soft rainy night window texture under jazz groove
    br, ar = butter_band(500.0, 4800.0, order=2)
    buf[:, 0] += signal.lfilter(br, ar, rng.standard_normal(n_ext)) * 0.065
    buf[:, 1] += signal.lfilter(br, ar, rng.standard_normal(n_ext)) * 0.065
    # Lush jazz ii-V-I-vi9 in Bb major
    prog = [
        ([48, 55, 58, 62, 63], 36, [70, 69, 67, 65]),  # Cm9
        ([41, 51, 57, 60, 62], 29, [69, 67, 65, 62]),  # F13
        ([46, 53, 57, 60, 62], 34, [69, 70, 74, 72]),  # Bbmaj9
        ([43, 53, 57, 58, 62], 31, [70, 69, 65, 62]),  # Gm9
    ]
    for bar in range(7):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch, root, mel = prog[bar % 4]
        for idx, cn in enumerate(ch):
            place(buf, synth_fm_epiano(cn, 3.2, 0.72), t0 + idx * 0.032, gain=0.60, pan=-0.30 + 0.14 * idx)
            place(buf, synth_fm_epiano(cn, 1.4, 0.48), t0 + 2.5 * beat + idx * 0.025, gain=0.38, pan=0.25 - 0.10 * idx)
        for idx, mn in enumerate(mel):
            place(buf, synth_fm_epiano(mn, 1.0, 0.58), t0 + (0.5 + idx * 0.9) * beat, gain=0.44, pan=0.30 if idx % 2 else -0.25)
        place(buf, synth_upright_pizz(root + 12, 1.8), t0, gain=0.62)
        place(buf, synth_upright_pizz(root + 12, 1.4), t0 + 2.35 * beat, gain=0.52)
        for kb in (0.0, 2.35):
            place(buf, synth_kick(0.30, 102.0, 48.0), t0 + kb * beat, gain=0.68)
        for sb in (1.0, 3.0):
            place(buf, synth_snare_clap(0.16, seed=2900 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.45)
        for h_i in range(8):
            sw = 0.045 * beat if h_i % 2 == 1 else 0.0
            place(buf, synth_hihat(0.05, False, seed=2950 + bar * 8 + h_i), t0 + h_i * 0.5 * beat + sw, gain=0.17, pan=0.26)
    blp, alp = butter_low(5400.0, order=2)
    buf[:, 0] = signal.lfilter(blp, alp, buf[:, 0])
    buf[:, 1] = signal.lfilter(blp, alp, buf[:, 1])
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.30, decay_s=1.2), dur, xfade_s=1.0)
    p = BGM_DIR / "bgm_29_LoFi雨夜电钢爵士_82bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 30: Minimalist Tech Groove (120 BPM, 16s)
    bpm, dur = 120.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    prog = [
        ([52, 59, 64, 67], 40, [67, 71, 76, 71, 74, 71]),  # Em7
        ([48, 55, 60, 64], 36, [64, 67, 72, 67, 71, 67]),  # Cmaj7
        ([50, 57, 62, 66], 38, [66, 69, 74, 69, 72, 69]),  # D6
        ([47, 54, 59, 62], 35, [62, 66, 71, 66, 69, 66]),  # Bm7
    ]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, arp = prog[bar % 4]
        place(buf, synth_shimmer_pad(ch, 4.1 * beat), t0, gain=0.28)
        for b_i in range(4):
            bt = t0 + b_i * beat
            place(buf, synth_kick(0.22, 128.0, 48.0), bt, gain=0.78)
            if b_i in (1, 3):
                place(buf, synth_woodblock(0.036, 1580.0), bt, gain=0.44, pan=0.20 if b_i == 1 else -0.20)
        for e in range(8):
            st = t0 + e * 0.5 * beat
            place(buf, synth_saw_bass(root, 0.40 * beat, cutoff_hz=440.0), st, gain=0.40 if e % 2 == 0 else 0.64)
            place(buf, synth_marimba(arp[e % len(arp)], 0.34), st, gain=0.46, pan=-0.45 if e % 2 == 0 else 0.45)
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            if s16 % 3 == 0:
                place(buf, synth_fm_epiano(arp[s16 % len(arp)] + 12, 0.24, 0.68), st, gain=0.38, pan=0.52 if s16 % 2 else -0.52)
            if s16 % 2 == 1:
                place(buf, synth_hihat(0.03, False, seed=3000 + bar * 16 + s16), st, gain=0.16, pan=-0.38 if s16 % 4 == 1 else 0.38)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.24, decay_s=0.95), dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_30_科技极简律动_120bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 31: Energetic Distorted Rock Rhythm (138 BPM, 16s)
    bpm, dur = 138.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # High-energy E minor rock anthem progression: E5 -> G5 -> A5 -> C5/B5
    roots = [40, 43, 45, 48]
    lead_notes = [
        [64, 67, 69, 71],
        [71, 69, 67, 64],
        [69, 71, 74, 71],
        [72, 71, 69, 67],
    ]
    for bar in range(10):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        r = roots[bar % 4]
        if bar % 2 == 0:
            place(buf, synth_crash_cymbal(1.2, seed=3100 + bar), t0, gain=0.52, pan=0.22 if bar % 4 == 0 else -0.22)
        # Driving rock drums
        for kb in (0.0, 0.5, 2.0, 2.5, 3.5):
            place(buf, synth_kick(0.26, 152.0, 48.0), t0 + kb * beat, gain=0.92)
        for sb in (1.0, 3.0):
            place(buf, synth_snare_clap(0.24, seed=3120 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.84)
        for e in range(8):
            st = t0 + e * 0.5 * beat
            place(buf, synth_hihat(0.065, e % 4 == 2, seed=3160 + bar * 8 + e), st, gain=0.28, pan=0.30)
            place(buf, synth_saw_bass(r - 12 if r > 44 else r, 0.45 * beat, cutoff_hz=680.0), st, gain=0.60)
            # Chugging double-tracked distorted power-chord electric guitars (hard L/R)
            r_cur = 47 if (bar % 4 == 3 and e >= 4) else r
            dur_g = 0.48 * beat if e in (0, 2, 3, 5, 6) else 0.32 * beat
            g_l = synth_distorted_power_chord(r_cur, dur_g, seed=3200 + bar * 20 + e)
            g_r = synth_distorted_power_chord(r_cur, dur_g, seed=3400 + bar * 20 + e)
            place(buf, g_l, st, gain=0.72, pan=-0.62)
            place(buf, g_r, st + 0.006, gain=0.72, pan=0.62)
        for idx, ln in enumerate(lead_notes[bar % 4]):
            place(buf, synth_distorted_power_chord(ln, 0.85 * beat, seed=3600 + bar * 10 + idx), t0 + idx * beat, gain=0.45, pan=0.10)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.22, decay_s=0.85), dur, xfade_s=0.6)
    p = BGM_DIR / "bgm_31_热血摇滚失真节奏_138bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 32: Warm Cinematic Piano & Cello (74 BPM, 20s)
    bpm, dur = 74.0, 20.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.6) * SR), 2), dtype=np.float64)
    # Emotional G major cinematic progression: G -> D/F# -> Em7 -> Cadd9
    prog = [
        ([43, 50, 55, 59, 62], [(0.0, 55, 2.0), (2.0, 59, 2.0)], [67, 71, 74, 71]),
        ([42, 50, 57, 62, 66], [(0.0, 57, 1.5), (1.5, 59, 0.5), (2.0, 54, 2.0)], [69, 71, 69, 66]),
        ([40, 47, 52, 55, 59], [(0.0, 52, 2.0), (2.0, 55, 2.0)], [67, 71, 74, 71]),
        ([48, 52, 55, 62, 64], [(0.0, 55, 1.5), (1.5, 57, 0.5), (2.0, 59, 2.0)], [72, 71, 67, 69]),
    ]
    for bar in range(7):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        ch, cello_mel, piano_top = prog[bar % 4]
        place(buf, synth_warm_pad(ch[:4], 4.4 * beat), t0, gain=0.32)
        # Expressive broken piano chords
        arp = [ch[0], ch[1], ch[2], ch[3], ch[4], ch[3], ch[2], ch[3]]
        for idx, pn in enumerate(arp):
            place(buf, synth_cinema_piano(pn, 2.4, 0.80), t0 + idx * 0.5 * beat, gain=0.66, pan=-0.28 + 0.07 * idx)
        # Delicate upper piano sparkle notes
        for idx, tn in enumerate(piano_top):
            place(buf, synth_cinema_piano(tn, 1.8, 0.70), t0 + (0.5 + idx) * beat, gain=0.52, pan=0.22)
        # Warm singing solo cello melody
        for off, cn, cdur in cello_mel:
            place(buf, synth_bowed_string(cn, cdur * beat, accent=0.88), t0 + off * beat, gain=0.78, pan=-0.16)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.44, decay_s=2.1), dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_32_温暖电影钢琴大提琴_74bpm_20s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))
    print("[OK] Generated 10 new loopable stereo BGMs (bgm_23..bgm_32, WAV + MP3).")


# ==================== 2. 10 SEAMLESS 10s AMBIENCE WAVs (amb_21..amb_30) ====================


def build_v5_ambience() -> None:
    dur = 10.0
    extra_dur = 11.4
    n = int(extra_dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(5051)

    # amb_21: Summer Night Insects & Paddy-Field Frog Chorus (10s)
    b_air, a_air = butter_low(380.0, order=2)
    buf = np.stack([signal.lfilter(b_air, a_air, rng.standard_normal(n)) * 0.16, signal.lfilter(b_air, a_air, rng.standard_normal(n)) * 0.16], axis=-1)
    # Layered stereo summer crickets
    for idx, (fc, rate, pan) in enumerate([(4150.0, 2.5, -0.60), (4480.0, 3.0, 0.58), (3890.0, 2.1, 0.08)]):
        trill = (np.sin(2.0 * math.pi * 29.0 * t) > 0).astype(np.float64)
        pulse = (np.sin(2.0 * math.pi * rate * t + idx * 1.1) > 0.30).astype(np.float64)
        bs, as_ = butter_low(45.0, order=2)
        env = signal.lfilter(bs, as_, trill * pulse)
        place(buf, np.sin(2.0 * math.pi * fc * t) * env * 0.18, 0.0, gain=1.0, pan=pan)
    # Rhythmic paddy-field frog croaks (pulsed vocal-sac formant resonance — non-human nature!)
    for ts in [0.4, 1.3, 2.2, 3.5, 4.4, 5.6, 6.7, 7.6, 8.8, 9.7, 10.5]:
        fn = int(0.30 * SR)
        ft = np.arange(fn) / SR
        f0 = float(rng.uniform(210.0, 340.0))
        rib = (0.55 + 0.45 * np.sin(2.0 * math.pi * rng.uniform(28.0, 38.0) * ft))
        croak = (0.65 * np.sin(2.0 * math.pi * f0 * ft) + 0.45 * np.sin(2.0 * math.pi * f0 * 2.0 * ft) + 0.25 * np.sin(2.0 * math.pi * f0 * 3.0 * ft)) * rib * (np.sin(math.pi * ft / 0.30) ** 1.3)
        place(buf, croak, ts, gain=float(rng.uniform(0.28, 0.50)), pan=float(rng.uniform(-0.75, 0.75)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.28, decay_s=1.0), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_21_深夜夏虫稻田蛙鸣_10s.wav", out, target_db=-4.5)

    # amb_22: Plateau Howling Icy Wind (10s)
    b_lo, a_lo = butter_low(240.0, order=2)
    b_w1, a_w1 = butter_band(300.0, 740.0, order=3)
    b_w2, a_w2 = butter_band(760.0, 2200.0, order=2)
    g1 = 0.42 + 0.58 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.21 * t)) ** 1.6
    g2 = 0.30 + 0.70 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.31 * t + 1.4)) ** 2.0
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    wl = signal.lfilter(b_lo, a_lo, nl) * 0.60 + signal.lfilter(b_w1, a_w1, nl) * g1 * 0.85 + signal.lfilter(b_w2, a_w2, nl) * g2 * 0.45
    wr = signal.lfilter(b_lo, a_lo, nr) * 0.60 + signal.lfilter(b_w1, a_w1, nr) * np.roll(g1, 9500) * 0.85 + signal.lfilter(b_w2, a_w2, nr) * np.roll(g2, 7500) * 0.45
    out = make_loop_crossfade(np.stack([wl, wr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_22_高原呼啸寒风_10s.wav", out, target_db=-4.5)

    # amb_23: Ancient Temple Bronze Bell Echoing in Mountain Wind (10s)
    b_mw, a_mw = butter_band(220.0, 1500.0, order=2)
    sway = 0.55 + 0.45 * np.sin(2.0 * math.pi * 0.17 * t)
    buf = np.stack([signal.lfilter(b_mw, a_mw, rng.standard_normal(n)) * sway * 0.32, signal.lfilter(b_mw, a_mw, rng.standard_normal(n)) * (1.1 - 0.4 * sway) * 0.32], axis=-1)
    for ts, pan in [(0.8, -0.25), (5.8, 0.25)]:
        bn = int(4.4 * SR)
        bt = np.arange(bn) / SR
        f0 = 138.6
        bell = (
            0.75 * np.sin(2 * math.pi * f0 * bt) * np.exp(-bt * 0.65)
            + 0.45 * np.sin(2 * math.pi * f0 * 0.5 * bt) * np.exp(-bt * 0.50)
            + 0.38 * np.sin(2 * math.pi * f0 * 1.19 * bt) * np.exp(-bt * 0.95)
            + 0.26 * np.sin(2 * math.pi * f0 * 2.01 * bt) * np.exp(-bt * 1.50)
        ) * (1.0 - np.exp(-bt * 120.0))
        place(buf, bell, ts, gain=0.62, pan=pan)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.48, decay_s=2.2), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_23_古寺铜钟回荡山风_10s.wav", out, target_db=-4.5)

    # amb_24: Ocean Waves Crashing Against Rocks White-Noise Surf (10s)
    b_lo, a_lo = butter_low(1200.0, order=2)
    b_sp, a_sp = butter_band(1400.0, 7800.0, order=2)
    surge_l = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.24 * t - 0.5)) ** 2.0
    spray_l = 0.20 + 0.80 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.24 * t + 0.1)) ** 3.2
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    ol = signal.lfilter(b_lo, a_lo, nl) * surge_l * 0.85 + signal.lfilter(b_sp, a_sp, nl) * spray_l * 0.52
    or_ = signal.lfilter(b_lo, a_lo, nr) * np.roll(surge_l, 11000) * 0.85 + signal.lfilter(b_sp, a_sp, nr) * np.roll(spray_l, 11000) * 0.52
    out = make_loop_crossfade(np.stack([ol, or_], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_24_海浪拍打礁石白噪_10s.wav", out, target_db=-4.5)

    # amb_25: Emerald Bamboo Grove Rustling Wind (10s)
    b_fol, a_fol = butter_band(1100.0, 6800.0, order=2)
    b_brz, a_brz = butter_band(180.0, 950.0, order=2)
    w_l = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.25 * t)) ** 1.3
    w_r = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.25 * t + 1.2)) ** 1.3
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    buf = np.stack(
        [
            signal.lfilter(b_fol, a_fol, nl) * w_l * 0.42 + signal.lfilter(b_brz, a_brz, nl) * w_l * 0.30,
            signal.lfilter(b_fol, a_fol, nr) * w_r * 0.42 + signal.lfilter(b_brz, a_brz, nr) * w_r * 0.30,
        ],
        axis=-1,
    )
    for ts in [0.9, 2.5, 4.1, 6.0, 7.7, 9.4]:
        place(buf, synth_woodblock(0.08, float(rng.uniform(420.0, 640.0))), ts, gain=0.22, pan=float(rng.uniform(-0.7, 0.7)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.26, decay_s=1.0), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_25_翠竹林沙沙风声_10s.wav", out, target_db=-4.5)

    # amb_26: Fireplace Logs Crackling & Burning (10s)
    b_roar, a_roar = butter_low(220.0, order=2)
    b_fl, a_fl = butter_band(240.0, 1200.0, order=2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    fl_mod = 0.72 + 0.28 * np.sin(2.0 * math.pi * 0.9 * t) * np.cos(2.0 * math.pi * 0.35 * t)
    buf = np.stack(
        [
            signal.lfilter(b_roar, a_roar, nl) * 0.65 + signal.lfilter(b_fl, a_fl, nl) * fl_mod * 0.24,
            signal.lfilter(b_roar, a_roar, nr) * 0.65 + signal.lfilter(b_fl, a_fl, nr) * fl_mod * 0.24,
        ],
        axis=-1,
    )
    b_crk, a_crk = butter_band(2400.0, 9200.0, order=2)
    for _ in range(160):
        ts = float(rng.uniform(0.02, extra_dur - 0.08))
        cn = int(0.024 * SR)
        ct = np.arange(cn) / SR
        pop = signal.lfilter(b_crk, a_crk, rng.standard_normal(cn)) * np.exp(-ct * 170.0)
        place(buf, pop, ts, gain=float(rng.uniform(0.28, 0.95)), pan=float(rng.uniform(-0.65, 0.65)))
    out = make_loop_crossfade(buf, dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_26_壁炉柴火噼啪燃烧_10s.wav", out, target_db=-4.5)

    # amb_27: Quiet Study Room Rain Tapping Glass Window (10s)
    b_out, a_out = butter_band(260.0, 2400.0, order=2)
    buf = np.stack([signal.lfilter(b_out, a_out, rng.standard_normal(n)) * 0.34, signal.lfilter(b_out, a_out, rng.standard_normal(n)) * 0.34], axis=-1)
    for _ in range(115):
        ts = float(rng.uniform(0.04, extra_dur - 0.10))
        dn = int(0.032 * SR)
        dt = np.arange(dn) / SR
        df = float(rng.uniform(1200.0, 3200.0)) * (1.0 + 0.35 * dt / 0.032)
        tap = np.sin(2.0 * math.pi * np.cumsum(df) / SR) * np.exp(-dt * 150.0)
        place(buf, tap, ts, gain=float(rng.uniform(0.18, 0.45)), pan=float(rng.uniform(-0.75, 0.75)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.20, decay_s=0.6), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_27_安静书房雨打玻璃窗_10s.wav", out, target_db=-4.5)

    # amb_28: Vintage Mechanical Clockwork Ticking Suspense (10s)
    b_rm, a_rm = butter_low(240.0, order=2)
    buf = np.stack([signal.lfilter(b_rm, a_rm, rng.standard_normal(n)) * 0.14, signal.lfilter(b_rm, a_rm, rng.standard_normal(n)) * 0.14], axis=-1)
    b_tk, a_tk = butter_band(1800.0, 7600.0, order=2)
    for k in range(22):
        ts = k * 0.5 + 0.03
        if ts >= extra_dur - 0.08:
            break
        cn = int(0.05 * SR)
        ct = np.arange(cn) / SR
        f_body = 1720.0 if k % 2 == 0 else 1420.0
        tk = signal.lfilter(b_tk, a_tk, rng.standard_normal(cn)) * np.exp(-ct * 145.0) + np.sin(2.0 * math.pi * f_body * ct) * np.exp(-ct * 88.0) * 0.55
        place(buf, tk, ts, gain=0.92, pan=-0.18 if k % 2 == 0 else 0.18)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.28, decay_s=0.75), dur, xfade_s=1.0)
    save_stereo_wav(AMB_DIR / "amb_28_老式机械钟表滴答悬疑_10s.wav", out, target_db=-4.0)

    # amb_29: Glacier Crevasse Ice Cracking Deep Echoes (10s)
    b_gl, a_gl = butter_low(170.0, order=3)
    b_ca, a_ca = butter_band(400.0, 1600.0, order=2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    buf = np.stack([signal.lfilter(b_gl, a_gl, nl) * 0.68 + signal.lfilter(b_ca, a_ca, nl) * 0.18, signal.lfilter(b_gl, a_gl, nr) * 0.68 + signal.lfilter(b_ca, a_ca, nr) * 0.18], axis=-1)
    b_ic, a_ic = butter_band(1900.0, 9600.0, order=2)
    for ts in [0.7, 2.0, 3.3, 4.8, 6.2, 7.5, 8.9, 10.2]:
        cn = int(0.15 * SR)
        ct = np.arange(cn) / SR
        cr = signal.lfilter(b_ic, a_ic, rng.standard_normal(cn)) * np.exp(-ct * 52.0) + np.sin(2.0 * math.pi * rng.uniform(1400.0, 3200.0) * ct) * np.exp(-ct * 32.0) * 0.42
        place(buf, cr, ts, gain=float(rng.uniform(0.45, 0.85)), pan=float(rng.uniform(-0.78, 0.78)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.45, decay_s=1.8), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_29_冰川裂冰深沉微响_10s.wav", out, target_db=-4.5)

    # amb_30: Summer Night Downpour & Eaves Dripping (10s)
    b_st, a_st = butter_band(340.0, 6800.0, order=2)
    b_lo, a_lo = butter_low(280.0, order=2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    buf = np.stack(
        [
            signal.lfilter(b_st, a_st, nl) * 0.48 + signal.lfilter(b_lo, a_lo, nl) * 0.34,
            signal.lfilter(b_st, a_st, nr) * 0.48 + signal.lfilter(b_lo, a_lo, nr) * 0.34,
        ],
        axis=-1,
    )
    # Distinct heavy eaves droplets splashing onto stone
    for _ in range(95):
        ts = float(rng.uniform(0.05, extra_dur - 0.14))
        dn = int(0.055 * SR)
        dt = np.arange(dn) / SR
        f0 = float(rng.uniform(620.0, 1450.0))
        df = f0 * (2.0 ** (dt / 0.036))
        drop = np.sin(2.0 * math.pi * np.cumsum(df) / SR) * np.sin(math.pi * dt / 0.055)
        place(buf, drop, ts, gain=float(rng.uniform(0.32, 0.65)), pan=float(rng.uniform(-0.80, 0.80)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.28, decay_s=0.9), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_30_夏夜暴雨屋檐滴水_10s.wav", out, target_db=-4.5)
    print("[OK] Generated 10 new seamless 10s natural ambience WAVs (amb_21..amb_30).")


# ==================== 3. 25 CRISP 48kHz STEREO SFX WAVs (sfx_51..sfx_75) ====================


def build_v5_sfx() -> None:
    rng = np.random.default_rng(5099)

    # sfx_51: Blade Draw Cold Steel Shing (1.1s)
    dur = 1.1
    n = int(dur * SR)
    t = np.arange(n) / SR
    scrape = signal.lfilter(*butter_band(2600.0, 9600.0, 2), rng.standard_normal(n)) * np.exp(-((t - 0.16) / 0.09) ** 2) * 0.95
    ring = sum((0.60 / (i + 1)) * np.sin(2.0 * math.pi * f * t) * np.exp(-t * (2.2 + i * 0.8)) for i, f in enumerate([2320.0, 3680.0, 5420.0, 7120.0])) * (t >= 0.05)
    save_stereo_wav(SFX_DIR / "sfx_51_刀剑出鞘寒光_BladeDraw.wav", add_stereo_reverb(np.stack([scrape + ring, scrape * 0.92 + ring], axis=-1), wet=0.28, decay_s=0.9))

    # sfx_52: Rapid Guzheng Glissando Sweep (1.5s)
    dur = 1.5
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    gz_notes = [50, 52, 54, 57, 59, 62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86]
    for i, nm in enumerate(gz_notes):
        ts = 0.02 + i * 0.036
        pl = synth_karplus_pluck(nm, 0.95, 0.995, seed=5200 + i)
        place(buf, pl, ts, gain=0.60, pan=-0.72 + (i / (len(gz_notes) - 1)) * 1.44)
    save_stereo_wav(SFX_DIR / "sfx_52_古筝急促滑音_GuzhengGliss.wav", add_stereo_reverb(buf, wet=0.35, decay_s=1.1))

    # sfx_53: Sci-Fi Data Decode Cipher Resolve (1.2s)
    dur = 1.2
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for k in range(22):
        ts = 0.02 + k * 0.036
        cn = int(0.032 * SR)
        ct = np.arange(cn) / SR
        f = float(rng.choice([1046.5, 1318.5, 1568.0, 2093.0, 2637.0, 3136.0]))
        p_sig = (0.75 * np.sin(2.0 * math.pi * f * ct) + 0.25 * np.sin(4.0 * math.pi * f * ct)) * np.sin(math.pi * ct / 0.032)
        place(buf, p_sig, ts, gain=0.62, pan=-0.55 + (k % 7) * 0.18)
    # Clean resolved lock-on chord at t=0.82s
    cn = int(0.35 * SR)
    ct = np.arange(cn) / SR
    lock = (np.sin(2 * math.pi * 1046.5 * ct) + 0.8 * np.sin(2 * math.pi * 1568.0 * ct) + 0.6 * np.sin(2 * math.pi * 2093.0 * ct)) * np.exp(-ct * 9.0)
    place(buf, lock, 0.82, gain=0.85, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_53_科技数据解码_TechDecode.wav", add_stereo_reverb(buf, wet=0.20, decay_s=0.45))

    # sfx_54: Crisp Bubble Pop (0.30s)
    dur = 0.30
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 360.0 + 920.0 * (1.0 - np.exp(-t * 42.0))
    pop = np.sin(2.0 * math.pi * np.cumsum(f) / SR) * (1.0 - np.exp(-t * 360.0)) * np.exp(-t * 20.0)
    save_stereo_wav(SFX_DIR / "sfx_54_气泡清脆弹出_CrispBubblePop.wav", np.stack([pop, pop], axis=-1))

    # sfx_55: Fast Book Page Riffle Flip (1.1s)
    dur = 1.1
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_p, a_p = butter_band(1300.0, 7200.0, 2)
    for k in range(18):
        ts = 0.03 + k * 0.052 + float(rng.uniform(-0.005, 0.005))
        cn = int(0.055 * SR)
        ct = np.arange(cn) / SR
        pg = signal.lfilter(b_p, a_p, rng.standard_normal(cn)) * (np.sin(math.pi * ct / 0.055) ** 1.3)
        place(buf, pg, ts, gain=0.75 + 0.2 * math.sin(math.pi * k / 17.0), pan=-0.55 + (k / 17.0) * 1.1)
    save_stereo_wav(SFX_DIR / "sfx_55_书页快速翻动_FastPageRiffle.wav", buf)

    # sfx_56: DSLR Camera Rapid Shutter Burst (1.3s)
    dur = 1.3
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_sh, a_sh = butter_band(950.0, 7200.0, 2)
    for shot in range(4):
        ts = 0.04 + shot * 0.28
        cn = int(0.18 * SR)
        ct = np.arange(cn) / SR
        c1 = rng.standard_normal(cn) * np.exp(-((ct - 0.015) / 0.006) ** 2)
        c2 = rng.standard_normal(cn) * np.exp(-((ct - 0.068) / 0.009) ** 2) * 0.88
        mirror = np.sin(2.0 * math.pi * 320.0 * ct) * np.exp(-ct * 60.0) * 0.45
        click = signal.lfilter(b_sh, a_sh, c1 + c2) * 1.8 + mirror
        place(buf, click, ts, gain=1.0, pan=-0.10 + shot * 0.06)
    save_stereo_wav(SFX_DIR / "sfx_56_单反快门连拍_DSLRBurst.wav", buf)

    # sfx_57: Neon Tube Ballast Ignition & Hum (1.8s)
    dur = 1.8
    n = int(dur * SR)
    t = np.arange(n) / SR
    hum_raw = 0.55 * np.sin(2.0 * math.pi * 120.0 * t) + 0.32 * np.sin(2.0 * math.pi * 240.0 * t) + 0.18 * np.sin(2.0 * math.pi * 360.0 * t) + 0.12 * np.sin(2.0 * math.pi * 600.0 * t)
    # 3 brief starter flickers then locked-on steady neon buzz
    gate = (
        ((t >= 0.06) & (t < 0.14)).astype(np.float64) * 0.7
        + ((t >= 0.24) & (t < 0.34)).astype(np.float64) * 0.85
        + ((t >= 0.46) & (t < 0.54)).astype(np.float64) * 0.65
        + (t >= 0.62).astype(np.float64) * 1.0
    )
    bg, ag = butter_low(45.0, 2)
    env = signal.lfilter(bg, ag, gate)
    buf = np.stack([hum_raw * env, hum_raw * env * 0.96], axis=-1)
    b_sp, a_sp = butter_band(2400.0, 9500.0, 2)
    for ts in (0.06, 0.24, 0.46, 0.62):
        cn = int(0.03 * SR)
        ct = np.arange(cn) / SR
        zap = signal.lfilter(b_sp, a_sp, rng.standard_normal(cn)) * np.exp(-ct * 160.0)
        place(buf, zap, ts, gain=1.15, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_57_霓虹灯管启动嗡鸣_NeonTubeHum.wav", buf)

    # sfx_58: Film Projector Mechanical Clicking (1.6s)
    dur = 1.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    b_pr, a_pr = butter_band(1000.0, 5200.0, 2)
    t_cur = 0.0
    idx = 0
    while t_cur < dur - 0.03:
        cn = int(0.02 * SR)
        ct = np.arange(cn) / SR
        clk = signal.lfilter(b_pr, a_pr, rng.standard_normal(cn)) * np.exp(-ct * 200.0)
        place(buf, clk, t_cur, gain=0.85, pan=-0.12 if idx % 2 == 0 else 0.12)
        t_cur += 1.0 / 24.0
        idx += 1
    motor = 0.16 * np.sin(2.0 * math.pi * 118.0 * t) + 0.08 * np.sin(2.0 * math.pi * 236.0 * t)
    buf[:, 0] += motor
    buf[:, 1] += motor
    save_stereo_wav(SFX_DIR / "sfx_58_胶片放映机咔哒_ProjectorClick.wav", buf)

    # sfx_59: Heavy Sub-Bass Earthquake Shockwave Impact (2.2s)
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 28.0 + 96.0 * np.exp(-t * 7.5)
    sub = np.tanh(np.sin(2.0 * math.pi * np.cumsum(f) / SR) * 1.8) * np.exp(-t * 1.45)
    quake = signal.lfilter(*butter_low(180.0, 3), rng.standard_normal(n)) * (1.0 - np.exp(-t * 32.0)) * np.exp(-t * 1.35) * 1.3
    crack = signal.lfilter(*butter_band(300.0, 2200.0, 2), rng.standard_normal(n)) * np.exp(-t * 28.0) * 0.75
    save_stereo_wav(SFX_DIR / "sfx_59_重低音地震冲击_QuakeBassHit.wav", add_stereo_reverb(np.stack([sub + quake + crack, sub + quake * 0.94 + crack], axis=-1), wet=0.35, decay_s=1.4))

    # sfx_60: Water Splash Transition Sweep (1.2s)
    dur = 1.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    env = np.sin(math.pi * t / dur) ** 1.2
    w_l = (signal.lfilter(*butter_band(300.0, 1600.0, 2), nl) * 0.8 + signal.lfilter(*butter_band(1500.0, 6400.0, 2), nl) * 1.05) * env
    w_r = (signal.lfilter(*butter_band(300.0, 1600.0, 2), nr) * 0.8 + signal.lfilter(*butter_band(1500.0, 6400.0, 2), nr) * 1.05) * env
    pan = np.linspace(-0.85, 0.85, n)
    buf = np.stack([w_l * np.sqrt(0.5 * (1.0 - pan)), w_r * np.sqrt(0.5 * (1.0 + pan))], axis=-1)
    for _ in range(32):
        ts = float(rng.uniform(0.12, 0.98))
        bn = int(0.038 * SR)
        bt = np.arange(bn) / SR
        bf = rng.uniform(580.0, 1750.0) + 650.0 * (bt / 0.038)
        place(buf, np.sin(2.0 * math.pi * np.cumsum(bf) / SR) * np.sin(math.pi * bt / 0.038), ts, gain=0.22, pan=-0.7 + (ts / dur) * 1.4)
    save_stereo_wav(SFX_DIR / "sfx_60_水流哗啦转场_WaterSplashTrans.wav", buf)

    # sfx_61: Flame Whoosh Burst (1.3s)
    dur = 1.3
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    env = (1.0 - np.exp(-t * 28.0)) * np.exp(-t * 2.2) * (0.80 + 0.20 * np.sin(2.0 * math.pi * 12.0 * t))
    fl_l = (signal.lfilter(*butter_low(290.0, 2), nl) * 1.6 + signal.lfilter(*butter_band(300.0, 3200.0, 2), nl) * 1.0) * env
    fl_r = (signal.lfilter(*butter_low(290.0, 2), nr) * 1.6 + signal.lfilter(*butter_band(300.0, 3200.0, 2), nr) * 1.0) * env
    save_stereo_wav(SFX_DIR / "sfx_61_火焰呼啸爆燃_FlameWhooshBurst.wav", add_stereo_reverb(np.stack([fl_l, fl_r], axis=-1), wet=0.20, decay_s=0.6))

    # sfx_62: Crisp Glass Break Shatter (1.1s)
    dur = 1.1
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_g, a_g = butter_band(2800.0, 11500.0, 2)
    burst = signal.lfilter(b_g, a_g, rng.standard_normal(int(0.24 * SR))) * np.exp(-np.arange(int(0.24 * SR)) / SR * 16.0)
    place(buf, burst, 0.015, gain=1.2)
    for _ in range(42):
        ts = float(rng.uniform(0.02, 0.78))
        sn = int(0.12 * SR)
        st = np.arange(sn) / SR
        f = float(rng.uniform(3400.0, 9800.0))
        shard = (np.sin(2.0 * math.pi * f * st) + 0.52 * np.sin(2.0 * math.pi * f * 1.49 * st)) * np.exp(-st * float(rng.uniform(26.0, 58.0)))
        place(buf, shard, ts, gain=float(rng.uniform(0.18, 0.48)), pan=float(rng.uniform(-0.85, 0.85)))
    save_stereo_wav(SFX_DIR / "sfx_62_玻璃碎裂清脆_CrispGlassBreak.wav", add_stereo_reverb(buf, wet=0.24, decay_s=0.7))

    # sfx_63: Heavy Metal Clang Echo (2.0s)
    dur = 2.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    sub = np.sin(2.0 * math.pi * (96.0 * np.exp(-t * 7.0) + 36.0) * t) * np.exp(-t * 2.1)
    clang = sum(np.sin(2.0 * math.pi * f * t + 3.4 * np.exp(-t * 6.5) * np.sin(2.0 * math.pi * f * 1.414 * t)) * np.exp(-t * (2.2 + 0.8 * i)) for i, f in enumerate([355.0, 692.0, 1210.0, 1940.0])) * 0.48
    save_stereo_wav(SFX_DIR / "sfx_63_金属重击回响_HeavyMetalClang.wav", add_stereo_reverb(np.stack([sub + clang, sub + clang * 0.94], axis=-1), wet=0.40, decay_s=1.5))

    # sfx_64: Urgent Clock Countdown Ticks (2.5s)
    dur = 2.5
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_tk, a_tk = butter_band(1900.0, 7500.0, 2)
    for k in range(5):
        ts = k * 0.45 + 0.03
        cn = int(0.06 * SR)
        ct = np.arange(cn) / SR
        f_b = 1480.0 + k * 90.0
        tk = signal.lfilter(b_tk, a_tk, rng.standard_normal(cn)) * np.exp(-ct * 130.0) + np.sin(2.0 * math.pi * f_b * ct) * np.exp(-ct * 65.0) * 0.65
        place(buf, tk, ts, gain=0.75 + 0.06 * k, pan=-0.16 if k % 2 == 0 else 0.16)
    # Crisp countdown zero chime at t=2.05s
    cn = int(0.42 * SR)
    ct = np.arange(cn) / SR
    fin = (np.sin(2.0 * math.pi * 1760.0 * ct) + 0.4 * np.sin(2.0 * math.pi * 2637.0 * ct)) * np.exp(-ct * 6.5)
    place(buf, fin, 2.05, gain=0.92, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_64_时钟倒计时滴答_CountdownTicks.wav", add_stereo_reverb(buf, wet=0.22, decay_s=0.6))

    # sfx_65: Clean Glassy Notification Ping (0.65s)
    dur = 0.65
    n = int(dur * SR)
    t = np.arange(n) / SR
    ping = (
        1.0 * np.sin(2.0 * math.pi * 1567.98 * t) * np.exp(-t * 5.8)
        + 0.42 * np.sin(2.0 * math.pi * 2349.32 * t) * np.exp(-t * 8.5)
        + 0.16 * np.sin(2.0 * math.pi * 3135.96 * t) * np.exp(-t * 14.0)
    ) * (1.0 - np.exp(-t * 480.0))
    save_stereo_wav(SFX_DIR / "sfx_65_清脆通知提示音_CleanNotifyPing.wav", add_stereo_reverb(np.stack([ping, ping * 0.96], axis=-1), wet=0.22, decay_s=0.5))

    # sfx_66: Bright Highlight Ding-Dong (0.95s)
    dur = 0.95
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f, pan in [(0.02, 1567.98, -0.18), (0.18, 2093.0, 0.18)]:
        cn = int(0.72 * SR)
        ct = np.arange(cn) / SR
        ch = (np.sin(2.0 * math.pi * f * ct) * np.exp(-ct * 4.5) + 0.35 * np.sin(2.0 * math.pi * f * 2.0 * ct) * np.exp(-ct * 8.0)) * (1.0 - np.exp(-ct * 420.0))
        place(buf, ch, ts, gain=0.90, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_66_双音叮咚高亮_HighlightDingDong.wav", add_stereo_reverb(buf, wet=0.25, decay_s=0.7))

    # sfx_67: Magic Stardust Shimmer (1.6s)
    dur = 1.6
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    notes = [79, 83, 86, 88, 91, 93, 95, 98, 100, 103, 98, 95]
    for i, nm in enumerate(notes):
        ts = 0.02 + i * 0.06
        cn = int(0.85 * SR)
        ct = np.arange(cn) / SR
        f = midi_to_hz(nm)
        sp = (np.sin(2.0 * math.pi * f * ct) + 0.35 * np.sin(2.0 * math.pi * f * 2.0 * ct)) * np.exp(-ct * 4.2) * (1.0 - np.exp(-ct * 450.0))
        place(buf, sp, ts, gain=0.48, pan=-0.65 + (i / (len(notes) - 1)) * 1.3)
    save_stereo_wav(SFX_DIR / "sfx_67_魔法星尘闪烁_MagicStardust.wav", add_stereo_reverb(buf, wet=0.45, decay_s=1.2))

    # sfx_68: Radar Target Lock-On (1.2s)
    dur = 1.2
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f in [(0.04, 1320.0), (0.24, 1320.0), (0.40, 1480.0), (0.52, 1660.0)]:
        cn = int(0.08 * SR)
        ct = np.arange(cn) / SR
        bp = np.sin(2.0 * math.pi * f * ct) * (1.0 - np.exp(-ct * 400.0)) * np.clip((0.08 - ct) / 0.015, 0.0, 1.0)
        place(buf, bp, ts, gain=0.78, pan=0.0)
    # Target locked resonant confirmation chord (0.64..1.18s)
    cn = int(0.50 * SR)
    ct = np.arange(cn) / SR
    lock = (0.75 * np.sin(2.0 * math.pi * 1760.0 * ct) + 0.55 * np.sin(2.0 * math.pi * 2637.0 * ct)) * (0.85 + 0.15 * np.sin(2.0 * math.pi * 28.0 * ct)) * np.exp(-ct * 5.0)
    place(buf, lock, 0.64, gain=0.95, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_68_雷达目标锁定_RadarTargetLock.wav", add_stereo_reverb(buf, wet=0.18, decay_s=0.4))

    # sfx_69: Metallic Zipper Pull (0.90s)
    dur = 0.90
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    # Accelerating metallic teeth rate 65Hz -> 185Hz modulating broadband metallic noise
    tooth_rate = 68.0 + 115.0 * (p ** 1.1)
    teeth = 0.5 + 0.5 * np.sin(2.0 * math.pi * np.cumsum(tooth_rate) / SR)
    n_met = signal.lfilter(*butter_band(1800.0, 8800.0, 2), rng.standard_normal(n))
    n_tone = np.sin(2.0 * math.pi * np.cumsum(1400.0 + 1800.0 * p) / SR) * 0.18
    env = (np.sin(math.pi * p) ** 0.7) * (0.25 + 0.75 * (teeth ** 2.0))
    zip_sig = (n_met + n_tone) * env
    pan = np.linspace(-0.45, 0.45, n)
    save_stereo_wav(SFX_DIR / "sfx_69_拉链清脆拉开_ZipperPull.wav", np.stack([zip_sig * np.sqrt(0.5 * (1.0 - pan)), zip_sig * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_70: Crisp Temple Wooden Fish Knock (0.55s)
    dur = 0.55
    n = int(dur * SR)
    t = np.arange(n) / SR
    muyu = (
        1.0 * np.sin(2.0 * math.pi * 735.0 * t) * np.exp(-t * 18.0)
        + 0.45 * np.sin(2.0 * math.pi * 1580.0 * t) * np.exp(-t * 36.0)
        + 0.18 * np.sin(2.0 * math.pi * 2520.0 * t) * np.exp(-t * 62.0)
    ) * (1.0 - np.exp(-t * 800.0))
    buf = np.zeros((n, 2), dtype=np.float64)
    place(buf, muyu, 0.02, gain=1.0, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_70_清脆木鱼敲击_CrispMuyuTap.wav", add_stereo_reverb(buf, wet=0.30, decay_s=0.5))

    # sfx_71: Light Breezy Wind Chimes Swaying (1.8s)
    dur = 1.8
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    c_notes = [(0.03, 86, -0.5), (0.14, 90, -0.2), (0.26, 93, 0.2), (0.39, 98, 0.55), (0.55, 95, -0.15), (0.74, 90, 0.35), (0.94, 93, -0.30)]
    for ts, nm, pan in c_notes:
        cn = int(0.95 * SR)
        ct = np.arange(cn) / SR
        f = midi_to_hz(nm)
        ch = (np.sin(2.0 * math.pi * f * ct) * np.exp(-ct * 3.0) + 0.35 * np.sin(2.0 * math.pi * f * 2.756 * ct) * np.exp(-ct * 6.5)) * (1.0 - np.exp(-ct * 500.0))
        place(buf, ch, ts, gain=0.55, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_71_风铃轻盈摇曳_BreezyWindChime.wav", add_stereo_reverb(buf, wet=0.38, decay_s=1.1))

    # sfx_72: Close Deep Rumbling Thunder (2.6s)
    dur = 2.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    crk_env = np.exp(-((t - 0.05) / 0.03) ** 2) + 0.50 * np.exp(-((t - 0.28) / 0.04) ** 2)
    roll = (1.0 - np.exp(-t * 22.0)) * np.exp(-t * 0.90) * (0.68 + 0.32 * np.sin(2.0 * math.pi * 2.8 * t))
    tl = signal.lfilter(*butter_band(650.0, 6200.0, 2), nl) * crk_env * 1.2 + signal.lfilter(*butter_low(175.0, 3), nl) * roll * 2.3
    tr = signal.lfilter(*butter_band(650.0, 6200.0, 2), nr) * crk_env * 1.1 + signal.lfilter(*butter_low(175.0, 3), nr) * np.roll(roll, 1100) * 2.3
    save_stereo_wav(SFX_DIR / "sfx_72_近景沉闷雷鸣_CloseDeepThunder.wav", add_stereo_reverb(np.stack([tl, tr], axis=-1), wet=0.40, decay_s=1.7))

    # sfx_73: ECG Medical Monitor Alert Beeps (1.8s)
    dur = 1.8
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, bd in [(0.05, 0.11), (0.48, 0.11), (0.90, 0.11), (1.28, 0.44)]:
        cn = int(bd * SR)
        ct = np.arange(cn) / SR
        bp = (0.90 * np.sin(2.0 * math.pi * 2420.0 * ct) + 0.10 * np.sin(2.0 * math.pi * 4840.0 * ct)) * (1.0 - np.exp(-ct * 500.0)) * np.clip((bd - ct) / 0.015, 0.0, 1.0)
        place(buf, bp, ts, gain=0.90, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_73_心电图警报嘀声_ECGMonitorBeep.wav", add_stereo_reverb(buf, wet=0.14, decay_s=0.35))

    # sfx_74: Iconic Hollywood Trailer Low-Brass BRAAM (2.6s)
    dur = 2.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t * 28.0)) * np.exp(-t * 0.92) * np.clip((dur - t) / 0.18, 0.0, 1.0)
    br_l = np.zeros(n, dtype=np.float64)
    br_r = np.zeros(n, dtype=np.float64)
    # Massive stacked C1 + G1 + C2 + Eb2 detuned brass unison
    for f0 in (32.70, 49.00, 65.41, 77.78, 130.81):
        for det, pan in [(-0.008, -0.65), (0.0, 0.0), (0.008, 0.65)]:
            ph = 2.0 * math.pi * f0 * (1.0 + det) * t
            saw = sum((0.75 / (k ** 0.75)) * np.sin(k * ph) for k in range(1, 14))
            br_l += saw * math.sqrt(0.5 * (1.0 - pan))
            br_r += saw * math.sqrt(0.5 * (1.0 + pan))
    b_br, a_br = butter_low(1650.0, order=2)
    br_l = np.tanh(signal.lfilter(b_br, a_br, br_l) * 0.42) * env
    br_r = np.tanh(signal.lfilter(b_br, a_br, br_r) * 0.42) * env
    hit = np.sin(2.0 * math.pi * (86.0 * np.exp(-t * 14.0) + 34.0) * t) * np.exp(-t * 3.5) * 0.65
    save_stereo_wav(SFX_DIR / "sfx_74_好莱坞低音铜管Braam_HollywoodBraam.wav", add_stereo_reverb(np.stack([br_l + hit, br_r + hit], axis=-1), wet=0.45, decay_s=2.0))

    # sfx_75: Energy Power-Up Charge & Kinetic Blast (2.0s)
    dur = 2.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    t_blast = 1.02
    # Rising turbine energy charge (0 .. 1.02s)
    p_c = np.clip(t / t_blast, 0.0, 1.0)
    f_c = 140.0 * (2.0 ** (3.8 * p_c))
    ph_c = 2.0 * math.pi * np.cumsum(f_c) / SR
    pulse = 0.65 + 0.35 * np.sin(2.0 * math.pi * (10.0 + 36.0 * p_c) * t)
    charge = (0.65 * np.sin(ph_c) + 0.30 * np.sin(2.0 * ph_c)) * (p_c ** 1.4) * pulse * (t < t_blast)
    # Kinetic shockwave blast (1.02 .. 2.0s)
    tb = np.maximum(t - t_blast, 0.0)
    bm = (t >= t_blast).astype(np.float64)
    sub_b = np.sin(2.0 * math.pi * np.cumsum(30.0 + 135.0 * np.exp(-tb * 9.0)) / SR) * np.exp(-tb * 2.4) * bm
    plasma = np.tanh(np.sin(2.0 * math.pi * np.cumsum(90.0 + 2600.0 * np.exp(-tb * 11.0)) / SR) * 1.8) * np.exp(-tb * 3.8) * bm * 0.75
    blast_n = signal.lfilter(*butter_band(300.0, 6800.0, 2), rng.standard_normal(n)) * np.exp(-tb * 5.2) * bm * 0.65
    bl_l = charge * 0.75 + sub_b + plasma + blast_n
    bl_r = charge * 0.75 + sub_b + plasma * 0.94 + np.roll(blast_n, 85)
    save_stereo_wav(SFX_DIR / "sfx_75_能量蓄力爆发_EnergyChargeBlast.wav", add_stereo_reverb(np.stack([bl_l, bl_r], axis=-1), wet=0.30, decay_s=1.0))
    print("[OK] Generated 25 new crisp 48kHz stereo SFX WAVs (sfx_51..sfx_75).")


# ==================== SELF-VERIFICATION SUITE ====================


def self_verify() -> None:
    errors: list[str] = []

    expected_bgms = [
        ("bgm_23_古风笛子二胡空灵_78bpm_18s", 18.0),
        ("bgm_24_赛博Synthwave脉冲_126bpm_16s", 16.0),
        ("bgm_25_国潮琵琶电子_124bpm_16s", 16.0),
        ("bgm_26_治愈指弹木吉他_88bpm_18s", 18.0),
        ("bgm_27_宏大交响史诗预告_100bpm_20s", 20.0),
        ("bgm_28_悬疑低音大提琴张力_96bpm_18s", 18.0),
        ("bgm_29_LoFi雨夜电钢爵士_82bpm_18s", 18.0),
        ("bgm_30_科技极简律动_120bpm_16s", 16.0),
        ("bgm_31_热血摇滚失真节奏_138bpm_16s", 16.0),
        ("bgm_32_温暖电影钢琴大提琴_74bpm_20s", 20.0),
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
                    if not np.isfinite(rms) or rms <= 0.03:
                        errors.append(f"BGM WAV low RMS {p.name}: {rms:.5f}")

    expected_amb = [
        "amb_21_深夜夏虫稻田蛙鸣_10s.wav",
        "amb_22_高原呼啸寒风_10s.wav",
        "amb_23_古寺铜钟回荡山风_10s.wav",
        "amb_24_海浪拍打礁石白噪_10s.wav",
        "amb_25_翠竹林沙沙风声_10s.wav",
        "amb_26_壁炉柴火噼啪燃烧_10s.wav",
        "amb_27_安静书房雨打玻璃窗_10s.wav",
        "amb_28_老式机械钟表滴答悬疑_10s.wav",
        "amb_29_冰川裂冰深沉微响_10s.wav",
        "amb_30_夏夜暴雨屋檐滴水_10s.wav",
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
            if not np.isfinite(rms) or rms <= 0.03:
                errors.append(f"AMB low RMS {name}: {rms:.5f}")

    expected_sfx = [
        "sfx_51_刀剑出鞘寒光_BladeDraw.wav",
        "sfx_52_古筝急促滑音_GuzhengGliss.wav",
        "sfx_53_科技数据解码_TechDecode.wav",
        "sfx_54_气泡清脆弹出_CrispBubblePop.wav",
        "sfx_55_书页快速翻动_FastPageRiffle.wav",
        "sfx_56_单反快门连拍_DSLRBurst.wav",
        "sfx_57_霓虹灯管启动嗡鸣_NeonTubeHum.wav",
        "sfx_58_胶片放映机咔哒_ProjectorClick.wav",
        "sfx_59_重低音地震冲击_QuakeBassHit.wav",
        "sfx_60_水流哗啦转场_WaterSplashTrans.wav",
        "sfx_61_火焰呼啸爆燃_FlameWhooshBurst.wav",
        "sfx_62_玻璃碎裂清脆_CrispGlassBreak.wav",
        "sfx_63_金属重击回响_HeavyMetalClang.wav",
        "sfx_64_时钟倒计时滴答_CountdownTicks.wav",
        "sfx_65_清脆通知提示音_CleanNotifyPing.wav",
        "sfx_66_双音叮咚高亮_HighlightDingDong.wav",
        "sfx_67_魔法星尘闪烁_MagicStardust.wav",
        "sfx_68_雷达目标锁定_RadarTargetLock.wav",
        "sfx_69_拉链清脆拉开_ZipperPull.wav",
        "sfx_70_清脆木鱼敲击_CrispMuyuTap.wav",
        "sfx_71_风铃轻盈摇曳_BreezyWindChime.wav",
        "sfx_72_近景沉闷雷鸣_CloseDeepThunder.wav",
        "sfx_73_心电图警报嘀声_ECGMonitorBeep.wav",
        "sfx_74_好莱坞低音铜管Braam_HollywoodBraam.wav",
        "sfx_75_能量蓄力爆发_EnergyChargeBlast.wav",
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
            if not np.isfinite(rms) or rms <= 0.03:
                errors.append(f"SFX low RMS {name}: {rms:.5f}")

    if errors:
        print(f"[FAIL] V5 Round 3 audio self-verification found {len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("[PASS] ALL V5 Round 3 audio SELF-CHECKS PASSED (bgm_23..32 WAV+MP3, amb_21..30, sfx_51..75; all RMS > 0.03)!")


def main() -> None:
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    AMB_DIR.mkdir(parents=True, exist_ok=True)
    SFX_DIR.mkdir(parents=True, exist_ok=True)

    build_v5_bgms()
    build_v5_ambience()
    build_v5_sfx()
    self_verify()


if __name__ == "__main__":
    main()
