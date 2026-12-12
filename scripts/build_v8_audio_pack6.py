#!/usr/bin/env python3
"""Build V8 Round 6 calibration universal non-vocal audio pack:
- 12 loopable stereo instrumental BGMs (bgm_57..bgm_68, 48kHz WAV + 192k MP3, 16-20s)
- 10 seamless 10.0s 48kHz stereo natural/scene ambience WAVs (amb_51..amb_60)
- 40 crisp 48kHz stereo universal editing SFX WAVs (sfx_151..sfx_190)

Strictly ZERO human vocals/speech/lyrics. Does not touch earlier scripts or files.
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
from build_v4_audio_pack2 import synth_conga, synth_marimba, synth_upright_pizz
from build_v5_audio_pack3 import synth_cinema_piano, synth_crash_cymbal, synth_distorted_power_chord
from build_v6_audio_pack4 import synth_reese_bass
from build_v7_audio_pack5 import synth_808_glide

BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"
AMB_DIR = ROOT / "02_audio_音频素材" / "ambience_自然环境底噪"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"


# ==================== ADDITIONAL INSTRUMENT SYNTHS ====================


def synth_music_box(midi: float, dur: float = 1.6) -> np.ndarray:
    """Delicate metallic wind-up music box tine with glassy upper partial."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    sig = (
        1.0 * np.sin(2.0 * math.pi * f * t) * np.exp(-t * 2.5)
        + 0.34 * np.sin(2.0 * math.pi * (f * 2.001) * t) * np.exp(-t * 5.2)
        + 0.14 * np.sin(2.0 * math.pi * (f * 4.006) * t) * np.exp(-t * 11.0)
    )
    pl = np.sin(2.0 * math.pi * (f * 6.2) * t) * np.exp(-t * 140.0) * 0.16
    return (sig + pl) * (1.0 - np.exp(-t * 700.0)) * 0.48


def synth_crystal_bowl(midi: float, dur: float = 5.0) -> np.ndarray:
    """Resonant quartz crystal singing bowl with slow hypnotic harmonic beating."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    env = (np.clip(t / 0.65, 0.0, 1.0) ** 1.3) * np.exp(-t * 0.36) * np.clip((dur - t) / 0.55, 0.0, 1.0)
    l_ch = 0.80 * np.sin(2.0 * math.pi * f * t) + 0.32 * np.sin(2.0 * math.pi * (f * 1.0022) * t) + 0.18 * np.sin(2.0 * math.pi * (f * 2.76) * t)
    r_ch = 0.80 * np.sin(2.0 * math.pi * (f * 1.0011) * t + 0.4) + 0.32 * np.sin(2.0 * math.pi * (f * 0.9988) * t) + 0.18 * np.sin(2.0 * math.pi * (f * 2.764) * t)
    return np.stack([l_ch * env, r_ch * env], axis=-1) * 0.42


# ==================== 1. 12 LOOPABLE STEREO BGMs (bgm_57..bgm_68) ====================


def build_v8_bgms() -> None:
    # BGM 57: Guochao Guzheng Electronic Drum Beat (126 BPM, 16s)
    bpm, dur = 126.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # E minor pentatonic (E, G, A, B, D)
    riffs = [
        [64, 67, 69, 71, 74, 71, 69, 67],
        [64, 62, 64, 67, 71, 69, 67, 64],
        [71, 74, 76, 74, 71, 69, 67, 69],
        [67, 64, 62, 64, 67, 71, 69, 64],
    ]
    roots = [40, 36, 38, 40]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        r = roots[bar % 4]
        place(buf, synth_warm_pad([r + 12, r + 19, r + 24], 4.1 * beat), t0, gain=0.30)
        for kb, kg in [(0.0, 0.94), (0.75, 0.68), (1.5, 0.86), (2.5, 0.88), (3.25, 0.65)]:
            place(buf, synth_kick(0.36, 152.0, 42.0), t0 + kb * beat, gain=kg)
        for sb in (1.0, 3.0):
            place(buf, synth_snare_clap(0.22, seed=5700 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.76)
        place(buf, synth_808_glide(r, r, 1.9 * beat), t0, gain=0.68)
        place(buf, synth_808_glide(r, r + 3 if bar % 2 else r, 1.8 * beat), t0 + 2.0 * beat, gain=0.62)
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            place(buf, synth_hihat(0.04, s16 == 14, seed=5750 + bar * 16 + s16), st, gain=0.22 if s16 % 2 == 0 else 0.12, pan=-0.34 if s16 % 2 == 0 else 0.34)
        for i, gn in enumerate(riffs[bar % 4]):
            place(buf, synth_karplus_pluck(gn, 0.85, 0.996, seed=5800 + bar * 10 + i), t0 + i * 0.5 * beat, gain=0.78, pan=-0.35 + 0.10 * i)
            if i == 0:
                place(buf, synth_karplus_pluck(gn + 12, 0.70, 0.995, seed=5890 + bar), t0 + 0.025, gain=0.38, pan=0.40)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.26, decay_s=1.0), dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_57_国潮古筝电子鼓点_126bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 58: Minimalist Quiet-Luxury Piano & Cello (84 BPM, 18s)
    bpm, dur = 84.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.5) * SR), 2), dtype=np.float64)
    prog = [
        ([51, 58, 63, 67], [(0.0, 51, 2.0), (2.0, 55, 2.0)]),  # Ebmaj7
        ([48, 55, 60, 63], [(0.0, 55, 1.5), (1.5, 53, 0.5), (2.0, 51, 2.0)]),  # Cm7
        ([44, 51, 56, 60], [(0.0, 56, 2.0), (2.0, 55, 2.0)]),  # Abmaj7
        ([46, 53, 58, 62], [(0.0, 53, 2.0), (2.0, 50, 2.0)]),  # Bb
    ]
    for bar in range(7):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch, cel = prog[bar % 4]
        place(buf, synth_shimmer_pad(ch, 4.3 * beat), t0, gain=0.28)
        for i, pn in enumerate([ch[0], ch[1], ch[2], ch[3], ch[2], ch[3], ch[1], ch[2]]):
            place(buf, synth_cinema_piano(pn, 2.2, 0.78), t0 + i * 0.5 * beat, gain=0.68, pan=-0.26 + 0.07 * i)
        for off, cn, cdur in cel:
            place(buf, synth_bowed_string(cn, cdur * beat, accent=0.84), t0 + off * beat, gain=0.76, pan=0.22)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.42, decay_s=1.9), dur, xfade_s=1.1)
    p = BGM_DIR / "bgm_58_极简轻奢钢琴大提琴_84bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 59: Futuristic Industrial Cyber Electronic Pulse (130 BPM, 16s)
    bpm, dur = 130.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    roots = [34, 34, 37, 36]  # Bb, Bb, Db, C
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        r = roots[bar % 4]
        place(buf, synth_reese_bass(r, 3.9 * beat, cutoff_hz=880.0), t0, gain=0.76)
        for b_i in range(4):
            bt = t0 + b_i * beat
            place(buf, synth_kick(0.30, 165.0, 38.0), bt, gain=0.96)
            if b_i in (1, 3):
                place(buf, synth_snare_clap(0.24, seed=5900 + bar * 4 + b_i), bt, gain=0.82)
                place(buf, synth_woodblock(0.05, 780.0), bt, gain=0.45, pan=0.30 if b_i == 1 else -0.30)
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            if s16 % 2 == 1:
                place(buf, synth_saw_bass(r + 12, 0.20 * beat, cutoff_hz=1250.0), st, gain=0.50)
            note = r + 24 + [0, 3, 7, 10][s16 % 4]
            if s16 % 3 in (0, 2):
                place(buf, synth_fm_epiano(note, 0.20, 0.85), st, gain=0.42, pan=-0.62 if s16 % 2 == 0 else 0.62)
            place(buf, synth_hihat(0.035, s16 == 14, seed=5950 + bar * 16 + s16), st, gain=0.18 if s16 % 2 == 0 else 0.11, pan=0.38 if s16 % 2 else -0.38)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.22, decay_s=0.9), dur, xfade_s=0.6)
    p = BGM_DIR / "bgm_59_未来赛博工业电子脉冲_130bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 60: Tropical Upbeat Marimba & Xylophone (110 BPM, 16s)
    bpm, dur = 110.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    prog = [
        ([55, 59, 62], 43, [74, 79, 76, 74, 71, 67]),  # G
        ([50, 54, 57], 38, [74, 78, 74, 71, 69, 66]),  # D
        ([52, 55, 59], 40, [76, 79, 76, 74, 71, 67]),  # Em
        ([48, 52, 55], 36, [72, 76, 79, 76, 74, 72]),  # C
    ]
    offs = [0.0, 0.75, 1.5, 2.0, 2.75, 3.5]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, mel = prog[bar % 4]
        for idx, soff in enumerate(offs):
            st = t0 + soff * beat
            for k, cn in enumerate(ch):
                place(buf, synth_marimba(cn, 0.38), st + k * 0.010, gain=0.45, pan=-0.28 + 0.28 * k)
            place(buf, synth_marimba(mel[idx], 0.42), st, gain=0.60, pan=0.35 if idx % 2 == 0 else -0.35)
        place(buf, synth_saw_bass(root, 1.8 * beat, cutoff_hz=280.0), t0, gain=0.48)
        place(buf, synth_saw_bass(root, 1.8 * beat, cutoff_hz=280.0), t0 + 2.0 * beat, gain=0.44)
        for kb in (0.0, 2.0):
            place(buf, synth_kick(0.22, 114.0, 50.0), t0 + kb * beat, gain=0.58)
        for coff, cf, cp in [(0.5, 200.0, -0.4), (1.0, 255.0, 0.4), (1.75, 220.0, -0.3), (2.5, 205.0, -0.4), (3.0, 265.0, 0.4), (3.5, 230.0, 0.25)]:
            place(buf, synth_conga(0.18, cf), t0 + coff * beat, gain=0.50, pan=cp)
        for h_i in range(8):
            place(buf, synth_hihat(0.036, False, seed=6000 + bar * 8 + h_i), t0 + h_i * 0.5 * beat, gain=0.16, pan=0.25)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.22, decay_s=0.85), dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_60_热带风情马林巴木琴轻快_110bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 61: Eerie Suspenseful Piano & Music Box (76 BPM, 18s)
    bpm, dur = 76.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.5) * SR), 2), dtype=np.float64)
    # Haunting C minor / diminished waltz-feel music box over low dark cello
    mb_bars = [
        [72, 75, 79, 78, 75, 72, 71, 75],
        [72, 75, 80, 79, 75, 74, 71, 72],
        [75, 78, 81, 79, 75, 72, 74, 71],
        [72, 71, 72, 75, 74, 71, 67, 71],
    ]
    drones = [36, 36, 35, 36]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        place(buf, synth_bowed_string(drones[bar % 4], 4.3 * beat, tremolo_hz=7.5, accent=0.65), t0, gain=0.62, pan=-0.12)
        place(buf, synth_bowed_string(drones[bar % 4] + 7, 4.3 * beat, tremolo_hz=9.5, accent=0.42), t0, gain=0.40, pan=0.18)
        for i, mn in enumerate(mb_bars[bar % 4]):
            place(buf, synth_music_box(mn, 1.8), t0 + i * 0.5 * beat, gain=0.65, pan=-0.30 + 0.08 * i)
            if i in (0, 4):
                place(buf, synth_cinema_piano(mn - 12, 2.2, 0.72), t0 + i * 0.5 * beat, gain=0.55, pan=0.22)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.52, decay_s=2.2), dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_61_悬疑微弱钢琴八音盒诡谲_76bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 62: Energetic Anime Symphonic Rock Instrumental (142 BPM, 16s)
    bpm, dur = 142.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # Iconic anime heroic progression: F#m -> D -> E -> C#m/F#m
    roots = [42, 38, 40, 44]
    vln_leads = [
        [73, 76, 78, 76],
        [74, 73, 69, 73],
        [76, 78, 80, 78],
        [76, 73, 71, 73],
    ]
    for bar in range(10):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        r = roots[bar % 4]
        if bar % 2 == 0:
            place(buf, synth_crash_cymbal(1.2, seed=6200 + bar), t0, gain=0.50, pan=0.20)
        for kb in (0.0, 0.5, 1.5, 2.0, 2.5, 3.5):
            place(buf, synth_kick(0.24, 156.0, 46.0), t0 + kb * beat, gain=0.90)
        for sb in (1.0, 3.0):
            place(buf, synth_snare_clap(0.22, seed=6240 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.84)
        for e in range(8):
            st = t0 + e * 0.5 * beat
            place(buf, synth_hihat(0.06, e % 4 == 2, seed=6280 + bar * 8 + e), st, gain=0.24, pan=0.30)
            place(buf, synth_saw_bass(r, 0.44 * beat, cutoff_hz=720.0), st, gain=0.56)
            gl = synth_distorted_power_chord(r, 0.45 * beat, seed=6320 + bar * 16 + e)
            gr = synth_distorted_power_chord(r, 0.45 * beat, seed=6500 + bar * 16 + e)
            place(buf, gl, st, gain=0.68, pan=-0.62)
            place(buf, gr, st + 0.005, gain=0.68, pan=0.62)
        for idx, vn in enumerate(vln_leads[bar % 4]):
            place(buf, synth_bowed_string(vn, 0.96 * beat, accent=0.90), t0 + idx * beat, gain=0.72, pan=-0.16)
            place(buf, synth_bowed_string(vn - 12, 0.96 * beat, accent=0.70), t0 + idx * beat, gain=0.45, pan=0.24)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.26, decay_s=1.0), dur, xfade_s=0.6)
    p = BGM_DIR / "bgm_62_热血动漫交响摇滚纯器乐_142bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 63: Healing Rainy Night Warm Guitar & Rhodes (80 BPM, 18s)
    bpm, dur = 80.0, 18.0
    beat = 60.0 / bpm
    n_ext = int((dur + 1.5) * SR)
    buf = np.zeros((n_ext, 2), dtype=np.float64)
    rng = np.random.default_rng(6363)
    br, ar = butter_band(480.0, 4400.0, 2)
    buf[:, 0] += signal.lfilter(br, ar, rng.standard_normal(n_ext)) * 0.055
    buf[:, 1] += signal.lfilter(br, ar, rng.standard_normal(n_ext)) * 0.055
    prog = [
        ([50, 57, 62, 66], [69, 66, 62, 64]),  # Dmaj7
        ([47, 54, 59, 62], [66, 64, 62, 59]),  # Bm7
        ([43, 50, 55, 59], [66, 67, 69, 66]),  # Gmaj7
        ([45, 52, 57, 61], [64, 62, 61, 59]),  # A
    ]
    for bar in range(7):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch, mel = prog[bar % 4]
        for i, cn in enumerate(ch):
            place(buf, synth_fm_epiano(cn, 3.0, 0.72), t0 + i * 0.04, gain=0.58, pan=-0.28 + 0.16 * i)
        for i in range(8):
            place(buf, synth_acoustic_guitar(ch[i % 4] + 12, 1.5, seed=6300 + bar * 10 + i), t0 + i * 0.5 * beat, gain=0.58, pan=0.28 - 0.07 * i)
        for i, mn in enumerate(mel):
            place(buf, synth_fm_epiano(mn + 12, 1.4, 0.62), t0 + (0.5 + i * 0.9) * beat, gain=0.46, pan=-0.22 if i % 2 else 0.22)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.38, decay_s=1.6), dur, xfade_s=1.1)
    p = BGM_DIR / "bgm_63_治愈雨夜温暖吉他电钢_80bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 64: High-End Tech Keynote Launch Progressive Build (122 BPM, 18s)
    bpm, dur = 122.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.2) * SR), 2), dtype=np.float64)
    prog = [
        ([48, 55, 60, 64], 36, [64, 67, 72, 76]),  # Cmaj7
        ([50, 57, 62, 66], 38, [66, 69, 74, 78]),  # D
        ([52, 59, 64, 67], 40, [67, 71, 76, 79]),  # Em7
        ([55, 62, 67, 71], 43, [71, 74, 79, 83]),  # Gmaj7
    ]
    for bar in range(10):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.3:
            break
        ch, root, arp = prog[bar % 4]
        grow = 0.62 + 0.045 * bar
        place(buf, synth_shimmer_pad(ch, 4.2 * beat), t0, gain=0.36 * grow)
        for b_i in range(4):
            bt = t0 + b_i * beat
            place(buf, synth_kick(0.24, 130.0, 46.0), bt, gain=0.78 * grow)
            if bar >= 2 and b_i in (1, 3):
                place(buf, synth_snare_clap(0.18, seed=6400 + bar * 4 + b_i), bt, gain=0.56 * grow)
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            note = arp[s16 % 4] + (12 if s16 >= 8 else 0)
            place(buf, synth_fm_epiano(note, 0.24, 0.78), st, gain=0.45 * grow, pan=-0.55 if s16 % 2 == 0 else 0.55)
            if s16 % 2 == 0:
                place(buf, synth_saw_bass(root, 0.42 * beat, cutoff_hz=520.0 + 40.0 * bar), st, gain=0.52 * grow)
            place(buf, synth_hihat(0.032, s16 == 14, seed=6460 + bar * 16 + s16), st, gain=0.15 * grow, pan=0.35 if s16 % 2 else -0.35)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.28, decay_s=1.1), dur, xfade_s=0.8)
    p = BGM_DIR / "bgm_64_高端科技发布会开场递进_122bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 65: Chinese Wuxia Urgent Battle Pipa & War Drums (132 BPM, 16s)
    bpm, dur = 132.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # Intense A minor pentatonic martial chase
    pipa_runs = [
        [69, 72, 74, 76, 79, 76, 74, 72],
        [76, 74, 72, 69, 72, 74, 76, 79],
        [81, 79, 76, 74, 76, 79, 81, 76],
        [74, 72, 69, 67, 69, 72, 74, 69],
    ]
    dizi_cuts = [(0.0, 81, 0.75), (1.0, 79, 0.75), (2.0, 76, 1.0), (3.0, 81, 0.9)]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        # Roaring martial war drums
        for tb, tg in [(0.0, 1.0), (0.5, 0.65), (1.0, 0.80), (1.5, 0.78), (2.0, 0.96), (2.75, 0.72), (3.0, 0.85), (3.5, 0.82)]:
            place(buf, synth_kick(0.42, 125.0, 38.0), t0 + tb * beat, gain=tg)
        for wb in (0.5, 1.5, 2.5, 3.5):
            place(buf, synth_woodblock(0.05, 1120.0), t0 + wb * beat, gain=0.48, pan=-0.35 if wb < 2 else 0.35)
        # Blistering Pipa 8th & double-pick accent runs
        for i, pn in enumerate(pipa_runs[bar % 4]):
            nt = t0 + i * 0.5 * beat
            place(buf, synth_karplus_pluck(pn, 0.55, 0.994, seed=6500 + bar * 12 + i), nt, gain=0.80, pan=-0.32 + 0.09 * i)
            if i % 2 == 0:
                place(buf, synth_karplus_pluck(pn, 0.35, 0.992, seed=6580 + bar * 12 + i), nt + 0.25 * beat, gain=0.52, pan=-0.20 + 0.08 * i)
        if bar % 2 == 0:
            for off, dn, ddur in dizi_cuts:
                place(buf, synth_bamboo_dizi(dn, ddur * beat, seed=6640 + bar * 4 + int(off)), t0 + off * beat, gain=0.62, pan=0.25)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.30, decay_s=1.2), dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_65_中式武侠急促琵琶战鼓_132bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 66: Starry Meditation Ambient Synth & Crystal Bowls (64 BPM, 20s)
    bpm, dur = 64.0, 20.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.8) * SR), 2), dtype=np.float64)
    bowls = [60, 67, 64, 62, 69]  # C4, G4, E4, D4, A4
    pads = [[48, 55, 60, 64], [45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59]]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        place(buf, synth_shimmer_pad(pads[bar % 4], 4.6 * beat), t0, gain=0.58)
        place(buf, synth_crystal_bowl(bowls[bar % len(bowls)], 4.8 * beat), t0 + 0.15, gain=0.72)
        place(buf, synth_crystal_bowl(bowls[(bar + 2) % len(bowls)] + 12, 3.6 * beat), t0 + 1.8 * beat, gain=0.38)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.54, decay_s=2.5), dur, xfade_s=1.4)
    p = BGM_DIR / "bgm_66_星空冥想氛围合成水晶钵_64bpm_20s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 67: Light Comedy Playful Pizzicato Short Film Cue (116 BPM, 16s)
    bpm, dur = 116.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # Cheeky C major staccato pizzicato & marimba bounce
    bass_b = [[48, 52, 55, 52], [45, 48, 52, 48], [41, 45, 48, 45], [43, 47, 50, 47]]
    top_b = [[72, 76, 74, 72, 79, 76, 74, 72], [69, 72, 71, 69, 76, 72, 71, 69], [65, 69, 67, 65, 72, 69, 67, 65], [67, 71, 74, 71, 76, 74, 71, 67]]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        for i, bn in enumerate(bass_b[bar % 4]):
            place(buf, synth_upright_pizz(bn, 0.42), t0 + i * beat, gain=0.82, pan=-0.15)
        for i, tn in enumerate(top_b[bar % 4]):
            st = t0 + i * 0.5 * beat
            if i % 2 == 0 or i in (3, 7):
                place(buf, synth_karplus_pluck(tn, 0.32, 0.988, seed=6700 + bar * 10 + i), st, gain=0.68, pan=0.35 if i % 2 == 0 else -0.35)
                place(buf, synth_marimba(tn, 0.28), st, gain=0.45, pan=-0.25 if i % 2 == 0 else 0.25)
        for wb, wf in [(0.5, 1180.0), (1.5, 1460.0), (2.5, 1180.0), (3.5, 1580.0)]:
            place(buf, synth_woodblock(0.055, wf), t0 + wb * beat, gain=0.46, pan=0.32 if wb < 2 else -0.32)
        for h_i in range(8):
            place(buf, synth_hihat(0.03, False, seed=6760 + bar * 8 + h_i), t0 + h_i * 0.5 * beat, gain=0.14, pan=0.20)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.22, decay_s=0.75), dur, xfade_s=0.6)
    p = BGM_DIR / "bgm_67_轻喜剧俏皮拨弦短片配乐_116bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 68: Deeply Emotional Farewell Solo Cello & Strings (70 BPM, 20s)
    bpm, dur = 70.0, 20.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.6) * SR), 2), dtype=np.float64)
    # Poignant E minor farewell progression: Em -> Cmaj7 -> G -> D/F#
    prog = [
        ([40, 47, 52, 55], [(0.0, 52, 2.0), (2.0, 55, 1.5), (3.5, 57, 0.5)]),
        ([36, 48, 52, 55], [(0.0, 59, 2.5), (2.5, 57, 1.5)]),
        ([43, 50, 55, 59], [(0.0, 55, 2.0), (2.0, 54, 2.0)]),
        ([42, 50, 54, 57], [(0.0, 54, 1.5), (1.5, 52, 0.5), (2.0, 50, 2.0)]),
    ]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        ch, cel = prog[bar % 4]
        place(buf, synth_warm_pad(ch, 4.5 * beat), t0, gain=0.52)
        for off, cn, cdur in cel:
            place(buf, synth_bowed_string(cn, cdur * beat, accent=0.92), t0 + off * beat, gain=0.88, pan=-0.10)
        # Subtle high violin counter-harmony halo
        place(buf, synth_bowed_string(ch[-1] + 12, 4.3 * beat, accent=0.50), t0, gain=0.38, pan=0.36)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.48, decay_s=2.2), dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_68_深情告别大提琴独奏弦乐_70bpm_20s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))
    print("[OK] Generated 12 new loopable stereo BGMs (bgm_57..bgm_68, WAV + MP3).")


# ==================== 2. 10 SEAMLESS 10.0s AMBIENCE WAVs (amb_51..amb_60) ====================


def build_v8_ambience() -> None:
    dur = 10.0
    extra_dur = 11.4
    n = int(extra_dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(8081)

    # amb_51: Misty Lake Gentle Wavelets Lapping Shore (10s)
    b_lo, a_lo = butter_band(180.0, 1400.0, 2)
    b_hi, a_hi = butter_band(1400.0, 4800.0, 2)
    lap_l = 0.30 + 0.70 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.42 * t)) ** 2.2
    lap_r = 0.30 + 0.70 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.42 * t + 1.6)) ** 2.2
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    wl = signal.lfilter(b_lo, a_lo, nl) * lap_l * 0.65 + signal.lfilter(b_hi, a_hi, nl) * (lap_l ** 1.6) * 0.38
    wr = signal.lfilter(b_lo, a_lo, nr) * lap_r * 0.65 + signal.lfilter(b_hi, a_hi, nr) * (lap_r ** 1.6) * 0.38
    out = make_loop_crossfade(np.stack([wl, wr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_51_晨雾湖面轻柔微波水拍岸_10s.wav", out, target_db=-4.5)

    # amb_52: Alpine Pine Forest Wind Waves (Songtao) (10s)
    b_1, a_1 = butter_band(240.0, 1100.0, 2)
    b_2, a_2 = butter_band(1050.0, 4400.0, 2)
    sw_l = 0.38 + 0.62 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.18 * t)) ** 1.5
    sw_r = 0.38 + 0.62 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.18 * t + 1.3)) ** 1.5
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    pl = signal.lfilter(b_1, a_1, nl) * sw_l * 0.62 + signal.lfilter(b_2, a_2, nl) * sw_l * 0.40
    pr = signal.lfilter(b_1, a_1, nr) * sw_r * 0.62 + signal.lfilter(b_2, a_2, nr) * sw_r * 0.40
    out = make_loop_crossfade(np.stack([pl, pr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_52_高山松林阵风松涛_10s.wav", out, target_db=-4.5)

    # amb_53: Ancient Town Midnight Drizzle on Stone Slabs (10s)
    b_rn, a_rn = butter_band(480.0, 6200.0, 2)
    buf = np.stack([signal.lfilter(b_rn, a_rn, rng.standard_normal(n)) * 0.30, signal.lfilter(b_rn, a_rn, rng.standard_normal(n)) * 0.30], axis=-1)
    for _ in range(115):
        ts = float(rng.uniform(0.03, extra_dur - 0.10))
        dn = int(0.035 * SR)
        dt = np.arange(dn) / SR
        df = float(rng.uniform(950.0, 2600.0)) * (1.0 + 0.45 * dt / 0.035)
        place(buf, np.sin(2 * math.pi * np.cumsum(df) / SR) * np.exp(-dt * 140.0), ts, gain=float(rng.uniform(0.18, 0.48)), pan=float(rng.uniform(-0.80, 0.80)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.30, decay_s=0.9), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_53_古镇深夜细雨滴落石板_10s.wav", out, target_db=-4.5)

    # amb_54: Desert Night Wind & Singing Sand Gravel (10s)
    b_lo, a_lo = butter_band(160.0, 880.0, 2)
    b_sd, a_sd = butter_band(2400.0, 8800.0, 2)
    g1 = 0.38 + 0.62 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.17 * t)) ** 1.6
    g2 = 0.24 + 0.76 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.27 * t + 1.0)) ** 2.2
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    dl = signal.lfilter(b_lo, a_lo, nl) * g1 * 0.68 + signal.lfilter(b_sd, a_sd, nl) * g2 * 0.36
    dr = signal.lfilter(b_lo, a_lo, nr) * np.roll(g1, 8500) * 0.68 + signal.lfilter(b_sd, a_sd, nr) * np.roll(g2, 9500) * 0.36
    out = make_loop_crossfade(np.stack([dl, dr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_54_沙漠夜风沙砾低吟_10s.wav", out, target_db=-4.5)

    # amb_55: Data Center Server Room Minimal Electronic Hum (10s)
    b_fn, a_fn = butter_band(220.0, 2800.0, 2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    tone = 0.34 * np.sin(2 * math.pi * 120.0 * t) + 0.22 * np.sin(2 * math.pi * 240.0 * t) + 0.12 * np.sin(2 * math.pi * 360.0 * t)
    sl = signal.lfilter(b_fn, a_fn, nl) * 0.38 + tone
    sr_ = signal.lfilter(b_fn, a_fn, nr) * 0.38 + np.roll(tone, 90)
    out = make_loop_crossfade(np.stack([sl, sr_], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_55_机房数据中心极简电子嗡鸣_10s.wav", out, target_db=-4.5)

    # amb_56: Neon Rainy Night Distant Blurred Traffic Wash (10s, zero speech)
    b_tr, a_tr = butter_low(780.0, 2)
    b_rn, a_rn = butter_band(800.0, 4600.0, 2)
    pass_l = 0.52 + 0.48 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.23 * t)) ** 1.8
    pass_r = 0.52 + 0.48 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.23 * t - 0.9)) ** 1.8
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    cl = signal.lfilter(b_tr, a_tr, nl) * pass_l * 0.72 + signal.lfilter(b_rn, a_rn, nl) * 0.24
    cr = signal.lfilter(b_tr, a_tr, nr) * pass_r * 0.72 + signal.lfilter(b_rn, a_rn, nr) * 0.24
    out = make_loop_crossfade(np.stack([cl, cr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_56_霓虹雨夜远处车流模糊白噪_10s.wav", out, target_db=-4.5)

    # amb_57: Vintage Quiet Library Room Tone & Gentle Page Rustles (10s)
    b_rm, a_rm = butter_low(320.0, 2)
    buf = np.stack([signal.lfilter(b_rm, a_rm, rng.standard_normal(n)) * 0.24, signal.lfilter(b_rm, a_rm, rng.standard_normal(n)) * 0.24], axis=-1)
    b_pg, a_pg = butter_band(1300.0, 6200.0, 2)
    for ts in [1.1, 3.4, 5.8, 8.2, 10.3]:
        pn = int(0.32 * SR)
        pt = np.arange(pn) / SR
        pg = signal.lfilter(b_pg, a_pg, rng.standard_normal(pn)) * (np.sin(math.pi * pt / 0.32) ** 1.4)
        place(buf, pg, ts, gain=0.45, pan=float(rng.uniform(-0.65, 0.65)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.22, decay_s=0.7), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_57_老图书馆纸页微响安静底噪_10s.wav", out, target_db=-4.5)

    # amb_58: Early Morning Grassland Breeze & Rustling Grass (10s)
    b_gr, a_gr = butter_band(420.0, 4200.0, 2)
    sw = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.20 * t))
    gl = signal.lfilter(b_gr, a_gr, rng.standard_normal(n)) * sw * 0.42
    gr = signal.lfilter(b_gr, a_gr, rng.standard_normal(n)) * np.roll(sw, 9000) * 0.42
    out = make_loop_crossfade(np.stack([gl, gr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_58_清晨草原微风草叶沙沙_10s.wav", out, target_db=-4.5)

    # amb_59: Subterranean Karst Cave Dark River Echo (10s)
    b_rv, a_rv = butter_band(180.0, 1800.0, 2)
    b_lo, a_lo = butter_low(220.0, 2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    sw = 0.72 + 0.28 * np.sin(2 * math.pi * 0.32 * t)
    rl = signal.lfilter(b_lo, a_lo, nl) * 0.65 + signal.lfilter(b_rv, a_rv, nl) * sw * 0.48
    rr = signal.lfilter(b_lo, a_lo, nr) * 0.65 + signal.lfilter(b_rv, a_rv, nr) * np.roll(sw, 7000) * 0.48
    out = make_loop_crossfade(add_stereo_reverb(np.stack([rl, rr], axis=-1), wet=0.45, decay_s=1.8), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_59_溶洞地下暗河流水回声_10s.wav", out, target_db=-4.5)

    # amb_60: Snowy Night Warm Hearth Gentle Crackling (10s)
    b_ow, a_ow = butter_low(240.0, 2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    buf = np.stack([signal.lfilter(b_ow, a_ow, nl) * 0.52, signal.lfilter(b_ow, a_ow, nr) * 0.52], axis=-1)
    b_cr, a_cr = butter_band(2400.0, 8800.0, 2)
    for _ in range(110):
        ts = float(rng.uniform(0.02, extra_dur - 0.08))
        cn = int(0.022 * SR)
        ct = np.arange(cn) / SR
        pop = signal.lfilter(b_cr, a_cr, rng.standard_normal(cn)) * np.exp(-ct * 175.0)
        place(buf, pop, ts, gain=float(rng.uniform(0.24, 0.78)), pan=float(rng.uniform(-0.55, 0.55)))
    out = make_loop_crossfade(buf, dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_60_雪夜炉火微弱噼啪暖意_10s.wav", out, target_db=-4.5)
    print("[OK] Generated 10 new seamless 10.0s ambience WAVs (amb_51..amb_60).")


# ==================== 3. 40 CRISP 48kHz STEREO SFX WAVs (sfx_151..sfx_190) ====================


def build_v8_sfx() -> None:
    rng = np.random.default_rng(8099)

    # --- Cinematic trailer impacts & reversed swells (sfx_151..sfx_158) ---

    # sfx_151: Trailer Sub Impact (2.0s)
    dur = 2.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    sub = np.tanh(np.sin(2 * math.pi * np.cumsum(28.0 + 102.0 * np.exp(-t * 9.0)) / SR) * 1.7) * np.exp(-t * 1.55)
    save_stereo_wav(SFX_DIR / "sfx_151_电影预告超低频撞击_TrailerSubImpact.wav", add_stereo_reverb(np.stack([sub, sub * 0.96], axis=-1), wet=0.32, decay_s=1.3))

    # sfx_152: Brass Hybrid Hit (2.2s)
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    br = synth_epic_brass([36, 43, 48, 51], dur) * np.exp(-t * 1.2)[:, None]
    hit = synth_kick(0.6, 118.0, 34.0)
    place(br, hit, 0.0, gain=1.0)
    save_stereo_wav(SFX_DIR / "sfx_152_宏大铜管混合冲击音_BrassHybridHit.wav", add_stereo_reverb(br, wet=0.40, decay_s=1.6))

    # sfx_153: Reverse Metal Swell (2.0s)
    dur = 2.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    met = sum((0.5 / (i + 1)) * np.sin(2 * math.pi * f * t + 2.5 * p * np.sin(2 * math.pi * f * 1.42 * t)) for i, f in enumerate([440.0, 812.0, 1490.0]))
    env = (p ** 2.3) * np.clip((dur - t) / 0.02, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_153_反向金属吸气铺垫_ReverseMetalSwell.wav", np.stack([met * env, np.roll(met, 80) * env], axis=-1))

    # sfx_154: Reverse String Breath Swell (2.2s)
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    pad = synth_warm_pad([50, 57, 62, 65, 69], dur)
    env = (p ** 2.1) * np.clip((dur - t) / 0.025, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_154_反向弦乐呼吸渐强_ReverseStringBreath.wav", pad * env[:, None])

    # sfx_155: Seismic Crack Hit (2.1s)
    dur = 2.1
    n = int(dur * SR)
    t = np.arange(n) / SR
    bm = np.sin(2 * math.pi * np.cumsum(26.0 + 96.0 * np.exp(-t * 8.0)) / SR) * np.exp(-t * 1.5)
    rk = signal.lfilter(*butter_band(240.0, 2600.0, 2), rng.standard_normal(n)) * np.exp(-t * 9.0) * 0.95
    save_stereo_wav(SFX_DIR / "sfx_155_重低音地震碎裂冲击_SeismicCrackHit.wav", add_stereo_reverb(np.stack([bm + rk, bm + rk * 0.92], axis=-1), wet=0.38, decay_s=1.5))

    # sfx_156: Dramatic Suspense Piano Slam (2.0s)
    dur = 2.0
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for m, pan in [(24, -0.3), (36, 0.0), (43, 0.2), (48, -0.2), (51, 0.3)]:
        place(buf, synth_cinema_piano(m, dur - 0.02, 1.0), 0.015, gain=0.68, pan=pan)
    place(buf, synth_kick(0.35, 92.0, 34.0), 0.015, gain=0.85)
    save_stereo_wav(SFX_DIR / "sfx_156_戏剧悬念钢琴重砸_DramaPianoSlam.wav", add_stereo_reverb(buf, wet=0.42, decay_s=1.5))

    # sfx_157: Accelerating Reverse Swell (2.0s)
    dur = 2.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    env = (p ** 2.2) * np.clip((dur - t) / 0.02, 0.0, 1.0)
    ph = 2 * math.pi * np.cumsum(95.0 * (2.0 ** (3.6 * p))) / SR
    w = signal.lfilter(*butter_band(400.0, 6800.0, 2), rng.standard_normal(n)) * 0.75 + np.sin(ph) * 0.65
    save_stereo_wav(SFX_DIR / "sfx_157_双段加速反向拉升_AccelReverseSwell.wav", np.stack([w * env, np.roll(w, 60) * env], axis=-1))

    # sfx_158: Dark Abyss Hit (2.2s)
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * math.pi * np.cumsum(30.0 + 75.0 * np.exp(-t * 5.0)) / SR) * np.exp(-t * 1.3)
    dr = (np.sin(2 * math.pi * 110.0 * t) + 0.7 * np.sin(2 * math.pi * 116.5 * t)) * np.exp(-t * 1.5) * 0.45
    save_stereo_wav(SFX_DIR / "sfx_158_黑暗深渊低频收尾_DarkAbyssHit.wav", add_stereo_reverb(np.stack([sub + dr, sub + dr * 0.92], axis=-1), wet=0.45, decay_s=1.8))

    # --- Glitch digital stutters (sfx_159..sfx_162) ---

    # sfx_159: High-Freq Glitch Stutter (0.65s)
    dur = 0.65
    n = int(dur * SR)
    t = np.arange(n) / SR
    sf = np.repeat(rng.choice([880, 1520, 2760, 4300, 6100], size=24), n // 24 + 1)[:n]
    gl = np.round((np.sign(np.sin(2 * math.pi * np.cumsum(sf) / SR)) * 0.55 + rng.standard_normal(n) * 0.3) * 5.0) / 5.0
    gate = np.repeat(rng.choice([0.1, 1.0, 1.0, 0.4], size=18), n // 18 + 1)[:n]
    save_stereo_wav(SFX_DIR / "sfx_159_数字故障高频卡顿_HighGlitchStutter.wav", np.stack([gl * gate, np.roll(gl, 180) * gate], axis=-1))

    # sfx_160: Cyber Arc Glitch (0.80s)
    dur = 0.80
    n = int(dur * SR)
    t = np.arange(n) / SR
    buzz = np.tanh(np.sin(2 * math.pi * 140.0 * t + 6.0 * np.sin(2 * math.pi * 390.0 * t)) * 2.2)
    sp = signal.lfilter(*butter_band(2200.0, 10500.0, 2), rng.standard_normal(n)) * 0.65
    gate = (np.sin(2 * math.pi * 24.0 * t) > -0.35).astype(np.float64) * (np.sin(math.pi * t / dur) ** 0.5)
    save_stereo_wav(SFX_DIR / "sfx_160_赛博电弧电流断讯_CyberArcGlitch.wav", np.stack([(buzz + sp) * gate, (np.roll(buzz, 90) + sp) * gate], axis=-1))

    # sfx_161: Byte Corrupt Burst (0.75s)
    dur = 0.75
    n = int(dur * SR)
    t = np.arange(n) / SR
    sf = np.repeat(rng.choice([210, 440, 920, 1880, 3600], size=22), n // 22 + 1)[:n]
    sig = np.round(np.sin(2 * math.pi * np.cumsum(sf) / SR) * 3.0) / 3.0
    env = np.clip(t / 0.01, 0.0, 1.0) * np.clip((dur - t) / 0.03, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_161_字节损坏脉冲跳变_ByteCorruptBurst.wav", np.stack([sig * env, np.roll(sig, 260) * env], axis=-1))

    # sfx_162: Screen Tear Static Noise (0.50s)
    dur = 0.50
    n = int(dur * SR)
    t = np.arange(n) / SR
    ns = signal.lfilter(*butter_band(1200.0, 9800.0, 2), rng.standard_normal(n))
    st = (np.sin(2 * math.pi * 36.0 * t) > -0.2).astype(np.float64) * (np.sin(math.pi * t / dur) ** 0.5)
    save_stereo_wav(SFX_DIR / "sfx_162_屏幕撕裂短促噪点_ScreenTearNoise.wav", np.stack([ns * st, np.roll(ns, 150) * st], axis=-1))

    # --- Speed-ramp whooshes (sfx_163..sfx_166) ---

    # sfx_163: Speed Ramp Fast Whoosh (0.60s)
    dur = 0.60
    n = int(dur * SR)
    t = np.arange(n) / SR
    wh = signal.lfilter(*butter_band(360.0, 5200.0, 2), rng.standard_normal(n)) * (np.sin(math.pi * t / dur) ** 1.6)
    pan = np.linspace(-0.92, 0.92, n)
    save_stereo_wav(SFX_DIR / "sfx_163_变速快切极速挥风_SpeedRampWhoosh.wav", np.stack([wh * np.sqrt(0.5 * (1.0 - pan)), wh * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_164: Push-In Low Air Whoosh (0.80s)
    dur = 0.80
    n = int(dur * SR)
    t = np.arange(n) / SR
    wh = signal.lfilter(*butter_band(160.0, 1600.0, 2), rng.standard_normal(n)) * (np.sin(math.pi * t / dur) ** 1.5)
    save_stereo_wav(SFX_DIR / "sfx_164_低频推镜气流滑过_PushInAirWhoosh.wav", np.stack([wh, np.roll(wh, 120)], axis=-1))

    # sfx_165: Reverse Pull Whoosh (0.65s)
    dur = 0.65
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    wh = signal.lfilter(*butter_band(420.0, 6200.0, 2), rng.standard_normal(n)) * (p ** 1.9) * np.clip((dur - t) / 0.02, 0.0, 1.0)
    pan = np.linspace(0.85, -0.85, n)
    save_stereo_wav(SFX_DIR / "sfx_165_极速倒放回拉风声_ReversePullWhoosh.wav", np.stack([wh * np.sqrt(0.5 * (1.0 - pan)), wh * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_166: Anamorphic Flare Sweep (0.95s)
    dur = 0.95
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    env = np.sin(math.pi * p) ** 1.4
    ton = (np.sin(2 * math.pi * np.cumsum(320.0 + 980.0 * np.sin(math.pi * p)) / SR) * 0.45 + signal.lfilter(*butter_band(800.0, 6200.0, 2), rng.standard_normal(n)) * 0.65) * env
    pan = np.linspace(-0.88, 0.88, n)
    save_stereo_wav(SFX_DIR / "sfx_166_电影光效宽幅扫过_AnamorphicSweep.wav", add_stereo_reverb(np.stack([ton * np.sqrt(0.5 * (1.0 - pan)), ton * np.sqrt(0.5 * (1.0 + pan))], axis=-1), wet=0.25, decay_s=0.6))

    # --- Glass / crystal chimes (sfx_167..sfx_170) ---

    # sfx_167: Pure Crystal Bell (1.50s)
    dur = 1.50
    n = int(dur * SR)
    t = np.arange(n) / SR
    c = (np.sin(2 * math.pi * 2349.3 * t) * np.exp(-t * 2.2) + 0.36 * np.sin(2 * math.pi * 4700.0 * t) * np.exp(-t * 4.5)) * (1.0 - np.exp(-t * 450.0))
    save_stereo_wav(SFX_DIR / "sfx_167_清澈水晶高音单鸣_CrystalBellPure.wav", add_stereo_reverb(np.stack([c, c * 0.96], axis=-1), wet=0.40, decay_s=1.2))

    # sfx_168: Glass Harp Chord (1.90s)
    dur = 1.90
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f, pan in [(0.02, 1046.5, -0.4), (0.09, 1318.5, -0.15), (0.16, 1568.0, 0.15), (0.23, 1975.5, 0.4)]:
        cn = int(1.5 * SR)
        ct = np.arange(cn) / SR
        place(buf, np.sin(2 * math.pi * f * ct) * (1.0 - np.exp(-ct * 14.0)) * np.exp(-ct * 1.9), ts, gain=0.65, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_168_玻璃竖琴空灵和弦_GlassHarpChord.wav", add_stereo_reverb(buf, wet=0.45, decay_s=1.4))

    # sfx_169: Diamond Twinkle Sparkle (1.20s)
    dur = 1.20
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for i, nm in enumerate([88, 93, 95, 100, 105, 100]):
        ts = 0.02 + i * 0.07
        cn = int(0.65 * SR)
        ct = np.arange(cn) / SR
        f = midi_to_hz(nm)
        place(buf, (np.sin(2 * math.pi * f * ct) + 0.35 * np.sin(4 * math.pi * f * ct)) * np.exp(-ct * 5.2), ts, gain=0.58, pan=-0.55 + i * 0.22)
    save_stereo_wav(SFX_DIR / "sfx_169_璀璨钻石闪烁碎音_DiamondTwinkle.wav", add_stereo_reverb(buf, wet=0.38, decay_s=0.9))

    # sfx_170: Ice Crystal Clink (1.05s)
    dur = 1.05
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f, pan in [(0.02, 3520.0, -0.25), (0.12, 4186.0, 0.25), (0.24, 3951.0, -0.10)]:
        cn = int(0.60 * SR)
        ct = np.arange(cn) / SR
        place(buf, (np.sin(2 * math.pi * f * ct) + 0.45 * np.sin(2 * math.pi * f * 1.52 * ct)) * np.exp(-ct * 8.5), ts, gain=0.70, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_170_冰晶碰撞清脆叮当_IceCrystalClink.wav", add_stereo_reverb(buf, wet=0.32, decay_s=0.7))

    # --- Metallic sword / shield rings (sfx_171..sfx_174) ---

    # sfx_171: Sword Parry Ring (1.25s)
    dur = 1.25
    n = int(dur * SR)
    t = np.arange(n) / SR
    hit = signal.lfilter(*butter_band(2600.0, 11000.0, 2), rng.standard_normal(n)) * np.exp(-t * 38.0) * 1.3
    ring = sum((0.55 / (i + 1)) * np.sin(2 * math.pi * f * t) * np.exp(-t * (2.5 + i * 0.8)) for i, f in enumerate([2480.0, 3910.0, 5860.0, 7920.0]))
    save_stereo_wav(SFX_DIR / "sfx_171_长剑格挡清脆震鸣_SwordParryRing.wav", add_stereo_reverb(np.stack([hit + ring, hit * 0.92 + ring], axis=-1), wet=0.30, decay_s=0.9))

    # sfx_172: Heavy Shield Impact Clang (1.40s)
    dur = 1.40
    n = int(dur * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * math.pi * (115.0 * np.exp(-t * 10.0) + 42.0) * t) * np.exp(-t * 3.0)
    cl = sum(np.sin(2 * math.pi * f * t + 2.8 * np.exp(-t * 8.0) * np.sin(2 * math.pi * f * 1.39 * t)) * np.exp(-t * (3.2 + 0.8 * i)) for i, f in enumerate([520.0, 960.0, 1680.0])) * 0.55
    save_stereo_wav(SFX_DIR / "sfx_172_重盾撞击闷响金属_ShieldImpactClang.wav", add_stereo_reverb(np.stack([sub + cl, sub + cl * 0.94], axis=-1), wet=0.32, decay_s=1.0))

    # sfx_173: Dagger Flick Draw (0.65s)
    dur = 0.65
    n = int(dur * SR)
    t = np.arange(n) / SR
    sc = signal.lfilter(*butter_band(3400.0, 11800.0, 2), rng.standard_normal(n)) * np.exp(-((t - 0.10) / 0.05) ** 2) * 1.1
    rg = (np.sin(2 * math.pi * 4120.0 * t) * np.exp(-t * 5.2) + 0.5 * np.sin(2 * math.pi * 6240.0 * t) * np.exp(-t * 8.5)) * (t >= 0.04)
    save_stereo_wav(SFX_DIR / "sfx_173_匕首急速出鞘寒声_DaggerFlickDraw.wav", add_stereo_reverb(np.stack([sc + rg, sc * 0.92 + rg], axis=-1), wet=0.22, decay_s=0.5))

    # sfx_174: Sword Sheathe Lock Click (0.70s)
    dur = 0.70
    n = int(dur * SR)
    t = np.arange(n) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    slide = signal.lfilter(*butter_band(2000.0, 7200.0, 2), rng.standard_normal(int(0.28 * SR))) * np.sin(math.pi * np.arange(int(0.28 * SR)) / (0.28 * SR))
    place(buf, slide, 0.02, gain=0.65)
    lock = synth_woodblock(0.06, 1340.0) + np.sin(2 * math.pi * 3120.0 * np.arange(int(0.06 * SR)) / SR) * np.exp(-np.arange(int(0.06 * SR)) / SR * 55.0) * 0.6
    place(buf, lock, 0.30, gain=1.05)
    save_stereo_wav(SFX_DIR / "sfx_174_古剑归鞘清脆咔哒_SwordSheatheLock.wav", add_stereo_reverb(buf, wet=0.20, decay_s=0.45))

    # --- Wooden percussion ticks (sfx_175..sfx_177) ---

    # sfx_175: Bamboo Clapper Hit (0.45s)
    dur = 0.45
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    place(buf, synth_woodblock(0.14, 1080.0), 0.02, gain=1.05)
    save_stereo_wav(SFX_DIR / "sfx_175_清脆竹板节奏单敲_BambooClapperHit.wav", add_stereo_reverb(buf, wet=0.24, decay_s=0.4))

    # sfx_176: Wood Rim Double Tick (0.55s)
    dur = 0.55
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    place(buf, synth_woodblock(0.10, 960.0), 0.02, gain=0.95, pan=-0.2)
    place(buf, synth_woodblock(0.10, 1280.0), 0.16, gain=1.0, pan=0.2)
    save_stereo_wav(SFX_DIR / "sfx_176_木琴清亮双音节奏_WoodRimDoubleTick.wav", add_stereo_reverb(buf, wet=0.22, decay_s=0.4))

    # sfx_177: Suspense Wood Tick Sequence (1.35s)
    dur = 1.35
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for k in range(6):
        place(buf, synth_woodblock(0.07, 1340.0 if k % 2 == 0 else 1080.0), 0.03 + k * 0.21, gain=0.92, pan=-0.28 if k % 2 == 0 else 0.28)
    save_stereo_wav(SFX_DIR / "sfx_177_紧凑悬疑木质节拍_WoodTickSequence.wav", add_stereo_reverb(buf, wet=0.22, decay_s=0.5))

    # --- Water splash / bubble pops (sfx_178..sfx_180) ---

    # sfx_178: Clear Water Splash (1.10s)
    dur = 1.10
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    env = (1.0 - np.exp(-t * 32.0)) * np.exp(-t * 2.9)
    sl = signal.lfilter(*butter_band(360.0, 6600.0, 2), nl) * env
    sr_ = signal.lfilter(*butter_band(360.0, 6600.0, 2), nr) * env
    save_stereo_wav(SFX_DIR / "sfx_178_清澈水花飞溅声_ClearWaterSplash.wav", add_stereo_reverb(np.stack([sl, sr_], axis=-1), wet=0.22, decay_s=0.6))

    # sfx_179: Bubble Cluster Pop (0.90s)
    dur = 0.90
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for i, ts in enumerate([0.02, 0.11, 0.19, 0.29, 0.38, 0.50, 0.62]):
        cn = int(0.14 * SR)
        ct = np.arange(cn) / SR
        f0 = 320.0 + i * 75.0
        place(buf, np.sin(2 * math.pi * np.cumsum(f0 + 680.0 * (1.0 - np.exp(-ct * 44.0))) / SR) * np.exp(-ct * 26.0), ts, gain=0.80, pan=-0.5 + (i / 6.0) * 1.0)
    save_stereo_wav(SFX_DIR / "sfx_179_连串水泡上浮啵啵_BubbleClusterPop.wav", buf)

    # sfx_180: Single Pond Water Drop (0.85s)
    dur = 0.85
    n = int(dur * SR)
    dn = int(0.08 * SR)
    dt = np.arange(dn) / SR
    drop = np.sin(2 * math.pi * np.cumsum(620.0 * (2.0 ** (dt / 0.044))) / SR) * np.sin(math.pi * dt / 0.08)
    buf = np.zeros((n, 2), dtype=np.float64)
    place(buf, drop, 0.03, gain=1.0)
    save_stereo_wav(SFX_DIR / "sfx_180_清亮单滴水珠入潭_SinglePondDrop.wav", add_stereo_reverb(buf, wet=0.45, decay_s=0.85))

    # --- Fire ignition sweeps (sfx_181..sfx_182) ---

    # sfx_181: Fire Ignite Sweep (1.20s)
    dur = 1.20
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    env = (1.0 - np.exp(-t * 28.0)) * np.exp(-t * 2.4) * (0.78 + 0.22 * np.sin(2 * math.pi * 12.0 * t))
    fl = (signal.lfilter(*butter_low(280.0, 2), nl) * 1.6 + signal.lfilter(*butter_band(280.0, 3200.0, 2), nl) * 1.0) * env
    fr = (signal.lfilter(*butter_low(280.0, 2), nr) * 1.6 + signal.lfilter(*butter_band(280.0, 3200.0, 2), nr) * 1.0) * env
    pan = np.linspace(-0.75, 0.75, n)
    save_stereo_wav(SFX_DIR / "sfx_181_烈焰引燃爆裂转场_FireIgniteSweep.wav", np.stack([fl * np.sqrt(0.5 * (1.0 - pan)), fr * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_182: Fire Ring Expand Roar (1.40s)
    dur = 1.40
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    env = (1.0 - np.exp(-t * 18.0)) * np.exp(-t * 1.9)
    fl = (signal.lfilter(*butter_low(240.0, 2), nl) * 1.8 + signal.lfilter(*butter_band(260.0, 3600.0, 2), nl) * 0.9) * env
    fr = (signal.lfilter(*butter_low(240.0, 2), nr) * 1.8 + signal.lfilter(*butter_band(260.0, 3600.0, 2), nr) * 0.9) * env
    save_stereo_wav(SFX_DIR / "sfx_182_炽热火环轰鸣扩散_FireRingExpand.wav", add_stereo_reverb(np.stack([fl, fr], axis=-1), wet=0.25, decay_s=0.7))

    # --- Lightning / electricity crackles (sfx_183..sfx_185) ---

    # sfx_183: High Voltage Arc Snap (0.95s)
    dur = 0.95
    n = int(dur * SR)
    t = np.arange(n) / SR
    arc = np.tanh(np.sin(2 * math.pi * 120.0 * t + 7.5 * np.sin(2 * math.pi * 430.0 * t)) * 2.5) * 0.65 + signal.lfilter(*butter_band(2200.0, 11000.0, 2), rng.standard_normal(n)) * 0.85
    env = (1.0 - np.exp(-t * 240.0)) * np.exp(-t * 3.8) * (0.55 + 0.45 * (np.sin(2 * math.pi * 32.0 * t) > -0.2))
    save_stereo_wav(SFX_DIR / "sfx_183_高压电弧霹雳爆响_HighVoltArcSnap.wav", np.stack([arc * env, np.roll(arc, 95) * env], axis=-1))

    # sfx_184: Tesla Coil Electricity Crackle (1.25s)
    dur = 1.25
    n = int(dur * SR)
    t = np.arange(n) / SR
    tc = np.sign(np.sin(2 * math.pi * (180.0 + 40.0 * np.sin(2 * math.pi * 14.0 * t)) * t)) * 0.35 + signal.lfilter(*butter_band(2600.0, 11500.0, 2), rng.standard_normal(n)) * 0.75
    stut = (rng.random(n // 400 + 1) > 0.25).astype(np.float64)
    stut = np.repeat(stut, 400)[:n]
    env = np.sin(math.pi * t / dur) ** 0.5
    save_stereo_wav(SFX_DIR / "sfx_184_特斯拉电圈电流噼啪_TeslaCoilCrackle.wav", np.stack([tc * stut * env, np.roll(tc, 140) * stut * env], axis=-1))

    # sfx_185: Lightning Strike Zap & Thunder (1.80s)
    dur = 1.80
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    zap = signal.lfilter(*butter_band(1200.0, 9600.0, 2), nl) * np.exp(-t * 18.0) * 1.5
    th_l = signal.lfilter(*butter_low(190.0, 3), nl) * (1.0 - np.exp(-t * 28.0)) * np.exp(-t * 1.4) * 2.0
    th_r = signal.lfilter(*butter_low(190.0, 3), nr) * (1.0 - np.exp(-t * 28.0)) * np.exp(-t * 1.4) * 2.0
    save_stereo_wav(SFX_DIR / "sfx_185_闪电劈裂空气震荡_LightningStrikeZap.wav", add_stereo_reverb(np.stack([zap + th_l, zap * 0.92 + th_r], axis=-1), wet=0.35, decay_s=1.2))

    # --- Clean minimalist UI micro-SFX (sfx_186..sfx_190) ---

    # sfx_186: Soft Minimal UI Hover (0.26s)
    dur = 0.26
    n = int(dur * SR)
    t = np.arange(n) / SR
    hv = np.sin(2 * math.pi * np.cumsum(920.0 + 360.0 * (1.0 - np.exp(-t * 36.0))) / SR) * (1.0 - np.exp(-t * 350.0)) * np.exp(-t * 24.0)
    save_stereo_wav(SFX_DIR / "sfx_186_极简按钮悬停轻音_UIHoverSoft.wav", np.stack([hv, hv], axis=-1))

    # sfx_187: Clean Minimal UI Confirm (0.42s)
    dur = 0.42
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f, pan in [(0.02, 1046.5, -0.10), (0.12, 1568.0, 0.10)]:
        cn = int(0.24 * SR)
        ct = np.arange(cn) / SR
        place(buf, (0.82 * np.sin(2 * math.pi * f * ct) + 0.18 * np.sin(4 * math.pi * f * ct)) * np.exp(-ct * 14.0), ts, gain=0.95, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_187_极简界面清脆确认_UIConfirmClean.wav", buf)

    # sfx_188: Bright UI Unlock Triad (0.75s)
    dur = 0.75
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f, pan in [(0.02, 1174.7, -0.22), (0.10, 1480.0, 0.0), (0.18, 1760.0, 0.22)]:
        cn = int(0.50 * SR)
        ct = np.arange(cn) / SR
        place(buf, (np.sin(2 * math.pi * f * ct) + 0.35 * np.sin(4 * math.pi * f * ct)) * np.exp(-ct * 6.0), ts, gain=0.75, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_188_解锁成功明快三连_UIUnlockBright.wav", add_stereo_reverb(buf, wet=0.22, decay_s=0.45))

    # sfx_189: Popup Slide In (0.36s)
    dur = 0.36
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * math.pi * np.cumsum(420.0 + 720.0 * (t / dur)) / SR
    sl = (0.72 * np.sin(ph) + signal.lfilter(*butter_band(800.0, 4800.0, 2), rng.standard_normal(n)) * 0.40) * (np.sin(math.pi * t / dur) ** 1.3)
    save_stereo_wav(SFX_DIR / "sfx_189_轻盈弹窗滑入提示_UIPopupSlideIn.wav", np.stack([sl, sl], axis=-1))

    # sfx_190: Warm Task Complete Glow (0.95s)
    dur = 0.95
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f, pan in [(0.02, 784.0, -0.25), (0.11, 987.8, 0.0), (0.20, 1174.7, 0.25), (0.29, 1568.0, 0.0)]:
        cn = int(0.60 * SR)
        ct = np.arange(cn) / SR
        place(buf, (np.sin(2 * math.pi * f * ct) + 0.3 * np.sin(4 * math.pi * f * ct)) * np.exp(-ct * 4.8), ts, gain=0.68, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_190_柔和任务完成余韵_UICompleteGlow.wav", add_stereo_reverb(buf, wet=0.28, decay_s=0.65))
    print("[OK] Generated 40 new crisp 48kHz stereo SFX WAVs (sfx_151..sfx_190).")


# ==================== SELF-VERIFICATION SUITE ====================


def self_verify() -> None:
    errors: list[str] = []

    expected_bgms = [
        ("bgm_57_国潮古筝电子鼓点_126bpm_16s", 16.0),
        ("bgm_58_极简轻奢钢琴大提琴_84bpm_18s", 18.0),
        ("bgm_59_未来赛博工业电子脉冲_130bpm_16s", 16.0),
        ("bgm_60_热带风情马林巴木琴轻快_110bpm_16s", 16.0),
        ("bgm_61_悬疑微弱钢琴八音盒诡谲_76bpm_18s", 18.0),
        ("bgm_62_热血动漫交响摇滚纯器乐_142bpm_16s", 16.0),
        ("bgm_63_治愈雨夜温暖吉他电钢_80bpm_18s", 18.0),
        ("bgm_64_高端科技发布会开场递进_122bpm_18s", 18.0),
        ("bgm_65_中式武侠急促琵琶战鼓_132bpm_16s", 16.0),
        ("bgm_66_星空冥想氛围合成水晶钵_64bpm_20s", 20.0),
        ("bgm_67_轻喜剧俏皮拨弦短片配乐_116bpm_16s", 16.0),
        ("bgm_68_深情告别大提琴独奏弦乐_70bpm_20s", 20.0),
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

    amb_files = sorted(p for p in AMB_DIR.glob("amb_*.wav") if int(p.name.split("_")[1]) >= 51)
    if len(amb_files) != 10:
        errors.append(f"Expected 10 new AMB (amb_51..amb_60), found {len(amb_files)}")
    for p in amb_files:
        with wave.open(str(p), "rb") as wf:
            dur = wf.getnframes() / wf.getframerate()
            if wf.getnchannels() != 2 or wf.getframerate() != 48000 or abs(dur - 10.0) > 0.05:
                errors.append(f"AMB format/dur mismatch {p.name}: ch={wf.getnchannels()}, sr={wf.getframerate()}, dur={dur:.2f}")
            s = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
            rms = float(np.sqrt(np.mean(s * s)))
            if not np.isfinite(rms) or rms <= 0.03:
                errors.append(f"AMB low RMS {p.name}: {rms:.5f}")

    sfx_files = sorted(p for p in SFX_DIR.glob("sfx_*.wav") if int(p.name.split("_")[1]) >= 151)
    if len(sfx_files) != 40:
        errors.append(f"Expected 40 new SFX (sfx_151..sfx_190), found {len(sfx_files)}")
    for p in sfx_files:
        with wave.open(str(p), "rb") as wf:
            dur = wf.getnframes() / wf.getframerate()
            if wf.getnchannels() != 2 or wf.getframerate() != 48000 or dur < 0.2:
                errors.append(f"SFX format/dur invalid {p.name}: dur={dur:.2f}")
            s = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
            rms = float(np.sqrt(np.mean(s * s)))
            if not np.isfinite(rms) or rms <= 0.03:
                errors.append(f"SFX low RMS {p.name}: {rms:.5f}")

    if errors:
        print(f"[FAIL] V8 Round 6 audio self-verification found {len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("[PASS] ALL V8 Round 6 audio SELF-CHECKS PASSED (bgm_57..68 WAV+MP3, amb_51..60, sfx_151..190; all RMS > 0.03)!")


def main() -> None:
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    AMB_DIR.mkdir(parents=True, exist_ok=True)
    SFX_DIR.mkdir(parents=True, exist_ok=True)

    build_v8_bgms()
    build_v8_ambience()
    build_v8_sfx()
    self_verify()


if __name__ == "__main__":
    main()
