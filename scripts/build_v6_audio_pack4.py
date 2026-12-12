#!/usr/bin/env python3
"""Build V6 Round 4 cinema-grade Sound Design & Scoring Expansion:
- 12 loopable stereo instrumental BGMs (bgm_33..bgm_44, 48kHz WAV + 192k MP3, 16-20s)
- 10 seamless 10s 48kHz stereo natural/scene ambience WAVs (amb_31..amb_40)
- 35 cinematic risers, impacts, stingers, UI & foley SFX WAVs (sfx_76..sfx_110)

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
from build_v2_audio_pack import synth_bamboo_flute, synth_epic_brass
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
from build_v5_audio_pack3 import synth_cinema_piano, synth_crash_cymbal, synth_erhu

BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"
AMB_DIR = ROOT / "02_audio_音频素材" / "ambience_自然环境底噪"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"


# ==================== ADDITIONAL SPECIALIZED SYNTHS ====================


def synth_funk_slap_bass(midi: float, dur: float = 0.28, pop: bool = False) -> np.ndarray:
    """Bouncy punchy Funk slap/pop electric bass."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    ph = 2.0 * math.pi * f * t
    sig = sum((0.75 / (k ** 0.72)) * np.sin(k * ph) for k in range(1, 11))
    cutoff = 2600.0 if pop else 1550.0
    b, a = butter_low(cutoff, order=2)
    sig = signal.lfilter(b, a, sig)
    thump = np.sin(2.0 * math.pi * (f * 2.0 if pop else f * 1.5) * t) * np.exp(-t * 55.0) * 0.35
    env = (1.0 - np.exp(-t * 360.0)) * np.exp(-t * 5.2) * np.clip((dur - t) / 0.02, 0.0, 1.0)
    return np.tanh((sig + thump) * 1.4) * env * 0.65


def synth_clav_stab(midis: list[float], dur: float = 0.16) -> np.ndarray:
    """Crisp funky Clavinet/guitar muted rhythmic chord stab."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n, dtype=np.float64)
    for m in midis:
        f = midi_to_hz(m)
        ph = 2.0 * math.pi * f * t
        out += 0.5 * np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.2 * np.sin(5 * ph)
    b, a = butter_band(350.0, 4600.0, order=2)
    out = signal.lfilter(b, a, out)
    env = (1.0 - np.exp(-t * 450.0)) * np.exp(-t * 18.0) * np.clip((dur - t) / 0.015, 0.0, 1.0)
    return out * env / max(len(midis), 1) * 0.85


def synth_reese_bass(midi: float, dur: float, cutoff_hz: float = 680.0) -> np.ndarray:
    """Dark cyberpunk detuned Reese bass."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    out = np.zeros((n, 2), dtype=np.float64)
    for det, pan in [(-0.009, -0.55), (0.0, 0.0), (0.009, 0.55)]:
        ph = 2.0 * math.pi * f * (1.0 + det) * t
        saw = sum((0.65 / k) * np.sin(k * ph) for k in range(1, 10))
        out[:, 0] += saw * math.sqrt(0.5 * (1.0 - pan))
        out[:, 1] += saw * math.sqrt(0.5 * (1.0 + pan))
    b, a = butter_low(cutoff_hz, order=3)
    env = (1.0 - np.exp(-t * 90.0)) * np.clip((dur - t) / 0.04, 0.0, 1.0)
    out[:, 0] = np.tanh(signal.lfilter(b, a, out[:, 0]) * 1.35) * env * 0.45
    out[:, 1] = np.tanh(signal.lfilter(b, a, out[:, 1]) * 1.35) * env * 0.45
    return out


# ==================== 1. 12 LOOPABLE STEREO BGMs (bgm_33..bgm_44) ====================


def build_v6_bgms() -> None:
    # BGM 33: Imperial Palace Guzheng & Xiao Elegant (72 BPM, 18s)
    bpm, dur = 72.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.6) * SR), 2), dtype=np.float64)
    # G major pentatonic court elegance (G, A, B, D, E)
    chords = [[43, 50, 55, 59], [40, 47, 52, 55], [48, 55, 60, 64], [45, 52, 57, 62]]
    xiao_lines = [
        [(0.0, 74, 1.6), (1.75, 76, 0.75), (2.5, 79, 1.4)],
        [(0.0, 76, 1.4), (1.5, 74, 1.0), (2.5, 71, 1.4)],
        [(0.0, 72, 1.5), (1.5, 74, 1.0), (2.5, 76, 1.4)],
        [(0.0, 74, 1.8), (2.0, 69, 1.8)],
    ]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch = chords[bar % 4]
        place(buf, synth_warm_pad(ch, 4.3 * beat), t0, gain=0.34)
        # Graceful court Guzheng flowing 8-note arpeggio
        arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[1] + 24, ch[3] + 12, ch[2] + 12, ch[1] + 12]
        for i, an in enumerate(arp):
            place(buf, synth_karplus_pluck(an, 1.8, 0.9965, seed=3300 + bar * 10 + i), t0 + i * 0.5 * beat, gain=0.58, pan=-0.35 + 0.10 * i)
        for off, xn, xdur in xiao_lines[bar % 4]:
            place(buf, synth_bamboo_flute(xn, xdur * beat, seed=3380 + bar * 4 + int(off)), t0 + off * beat, gain=0.76, pan=0.18)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.48, decay_s=2.1), dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_33_古风宫廷筝箫幽雅_72bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 34: Xianxia Sea of Clouds Epic Strings (98 BPM, 20s)
    bpm, dur = 98.0, 20.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.6) * SR), 2), dtype=np.float64)
    prog = [
        ([45, 52, 57, 60], 33, [(0.0, 76, 2.0, 74), (2.0, 81, 2.0, 76)]),
        ([41, 48, 53, 57], 29, [(0.0, 79, 1.5, 76), (1.5, 76, 0.5, None), (2.0, 74, 2.0, 76)]),
        ([48, 55, 60, 64], 36, [(0.0, 76, 2.0, 72), (2.0, 79, 2.0, 76)]),
        ([43, 50, 55, 59], 31, [(0.0, 74, 1.5, 71), (1.5, 72, 0.5, None), (2.0, 69, 2.0, 72)]),
    ]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch, root, mel = prog[bar % 4]
        place(buf, synth_shimmer_pad(ch, 4.3 * beat), t0, gain=0.46)
        place(buf, synth_epic_brass(ch[:3], 4.0 * beat), t0, gain=0.38)
        for off, en, edur, sl in mel:
            place(buf, synth_erhu(en, edur * beat, slide_from=sl), t0 + off * beat, gain=0.72, pan=-0.16)
        for e in range(8):
            st = t0 + e * 0.5 * beat
            place(buf, synth_bowed_string(ch[e % 4] + 12, 0.45 * beat, accent=0.70), st, gain=0.42, pan=-0.48 if e % 2 == 0 else 0.48)
            place(buf, synth_karplus_pluck(ch[e % 4] + 24, 0.85, 0.995, seed=3400 + bar * 8 + e), st, gain=0.30, pan=0.40 if e % 2 == 0 else -0.40)
        for tb, tg in [(0.0, 0.92), (1.5, 0.65), (2.5, 0.80), (3.5, 0.62)]:
            place(buf, synth_kick(0.55, 112.0, 36.0), t0 + tb * beat, gain=tg)
        place(buf, synth_saw_bass(root, 3.8 * beat, cutoff_hz=300.0), t0, gain=0.48)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.46, decay_s=2.1), dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_34_仙侠云海史诗弦乐_98bpm_20s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 35: Jiangnan Misty Rain Silk & Bamboo Fresh (104 BPM, 16s)
    bpm, dur = 104.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.2) * SR), 2), dtype=np.float64)
    # D major pentatonic fresh Jiangnan melody (D, E, F#, A, B)
    pipa = [
        [62, 64, 66, 69, 71, 69, 66, 64],
        [66, 69, 71, 74, 71, 69, 66, 62],
        [69, 71, 74, 76, 74, 71, 69, 66],
        [66, 64, 62, 64, 66, 69, 66, 62],
    ]
    dizi = [
        [(0.0, 74, 1.0), (1.0, 76, 1.0), (2.0, 78, 1.0), (3.0, 74, 1.0)],
        [(0.0, 81, 1.5), (1.5, 78, 0.5), (2.0, 74, 2.0)],
        [(0.0, 76, 1.0), (1.0, 78, 1.0), (2.0, 81, 1.0), (3.0, 78, 1.0)],
        [(0.0, 74, 1.5), (1.5, 71, 0.5), (2.0, 69, 2.0)],
    ]
    pads = [[50, 57, 62], [47, 54, 59], [43, 50, 55], [45, 52, 57]]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.3:
            break
        place(buf, synth_warm_pad(pads[bar % 4], 4.2 * beat), t0, gain=0.28)
        for i, pn in enumerate(pipa[bar % 4]):
            place(buf, synth_karplus_pluck(pn, 0.72, 0.994, seed=3500 + bar * 10 + i), t0 + i * 0.5 * beat, gain=0.70, pan=-0.34 + 0.09 * i)
        for off, dn, ddur in dizi[bar % 4]:
            place(buf, synth_bamboo_dizi(dn, ddur * beat, seed=3580 + bar * 4 + int(off)), t0 + off * beat, gain=0.62, pan=0.26)
        for wb, wf in [(0.0, 880.0), (1.0, 1140.0), (2.0, 880.0), (3.0, 1140.0)]:
            place(buf, synth_woodblock(0.06, wf), t0 + wb * beat, gain=0.34, pan=0.30 if wb % 2 else -0.20)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.34, decay_s=1.3), dur, xfade_s=0.8)
    p = BGM_DIR / "bgm_35_江南烟雨丝竹清新_104bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 36: Cyber Rainy Night Dark Bassline (128 BPM, 16s)
    bpm, dur = 128.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    roots = [36, 36, 32, 34]  # C, C, Ab, Bb
    plucks = [[60, 63, 67, 72], [60, 63, 70, 67], [56, 60, 63, 68], [58, 62, 65, 70]]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        r = roots[bar % 4]
        pl = plucks[bar % 4]
        place(buf, synth_reese_bass(r, 3.9 * beat, cutoff_hz=720.0 + 140.0 * (bar % 2)), t0, gain=0.72)
        for b_i in range(4):
            bt = t0 + b_i * beat
            place(buf, synth_kick(0.32, 158.0, 40.0), bt, gain=0.92)
            if b_i in (1, 3):
                place(buf, synth_snare_clap(0.24, seed=3600 + bar * 4 + b_i), bt, gain=0.78)
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            if s16 % 2 == 1:
                place(buf, synth_saw_bass(r + 12, 0.22 * beat, cutoff_hz=1100.0), st, gain=0.48)
            if s16 % 3 in (0, 2):
                place(buf, synth_fm_epiano(pl[s16 % 4] + 12, 0.24, 0.80), st, gain=0.42, pan=-0.62 if s16 % 2 == 0 else 0.62)
            place(buf, synth_hihat(0.036, s16 == 14, seed=3660 + bar * 16 + s16), st, gain=0.18 if s16 % 2 == 0 else 0.10, pan=0.4 if s16 % 2 else -0.4)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.26, decay_s=1.0), dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_36_赛博雨夜暗黑Bassline_128bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 37: High-End Business Thriller Minimalist Tech Pulse (120 BPM, 16s)
    bpm, dur = 120.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    prog = [
        ([50, 57, 62, 65], 38, [69, 72, 74, 77]),  # Dm7
        ([46, 53, 58, 62], 34, [69, 70, 74, 77]),  # Bbmaj7
        ([48, 55, 60, 64], 36, [67, 72, 76, 72]),  # C
        ([45, 52, 57, 61], 33, [69, 73, 76, 73]),  # A
    ]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, arp = prog[bar % 4]
        place(buf, synth_shimmer_pad(ch, 4.1 * beat), t0, gain=0.30)
        for b_i in range(4):
            bt = t0 + b_i * beat
            place(buf, synth_kick(0.24, 126.0, 44.0), bt, gain=0.80)
            if b_i in (1, 3):
                place(buf, synth_woodblock(0.036, 1540.0), bt, gain=0.44, pan=0.22 if b_i == 1 else -0.22)
        for e in range(8):
            st = t0 + e * 0.5 * beat
            place(buf, synth_saw_bass(root, 0.42 * beat, cutoff_hz=420.0), st, gain=0.44 if e % 2 == 0 else 0.64)
            place(buf, synth_marimba(arp[e % 4], 0.34), st, gain=0.50, pan=-0.44 if e % 2 == 0 else 0.44)
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            place(buf, synth_hihat(0.03, False, seed=3700 + bar * 16 + s16), st, gain=0.16 if s16 % 4 == 0 else 0.09, pan=-0.35 if s16 % 2 else 0.35)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.26, decay_s=1.0), dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_37_高端商战极简科技脉冲_120bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 38: Stealth Suspense Low Heartbeat Beat (102 BPM, 18s)
    bpm, dur = 102.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.4) * SR), 2), dtype=np.float64)
    pizz_lines = [
        [33, 33, 36, 40, 33, 39, 40, 36],
        [33, 33, 36, 40, 34, 33, 31, 33],
        [29, 29, 33, 36, 29, 35, 36, 33],
        [32, 32, 35, 40, 35, 34, 33, 32],
    ]
    drones = [[57, 60], [57, 63], [53, 59], [56, 62]]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        for hb in (0.0, 2.0):
            place(buf, synth_kick(0.32, 86.0, 32.0), t0 + hb * beat, gain=0.88)
            place(buf, synth_kick(0.24, 74.0, 28.0), t0 + hb * beat + 0.19, gain=0.56)
        for e, pn in enumerate(pizz_lines[bar % 4]):
            place(buf, synth_upright_pizz(pn + 12, 0.44), t0 + e * 0.5 * beat, gain=0.76, pan=-0.18 if e % 2 == 0 else 0.18)
        for dn in drones[bar % 4]:
            place(buf, synth_bowed_string(dn + 12, 4.1 * beat, tremolo_hz=11.0, accent=0.48), t0, gain=0.40, pan=-0.42 if dn % 2 else 0.42)
        for s16 in range(16):
            if s16 % 2 == 0:
                place(buf, synth_woodblock(0.028, 1680.0 if s16 % 4 == 0 else 1380.0), t0 + s16 * 0.25 * beat, gain=0.22, pan=0.35 if s16 % 4 == 0 else -0.35)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.36, decay_s=1.4), dur, xfade_s=1.0)
    p = BGM_DIR / "bgm_38_悬疑潜行低频心跳节拍_102bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 39: War Drums Epic Trailer Percussion (114 BPM, 16s)
    bpm, dur = 114.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.2) * SR), 2), dtype=np.float64)
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        # Thunderous taiko main hits
        for hb, hg, f0, f1 in [(0.0, 1.0, 112.0, 34.0), (0.75, 0.72, 130.0, 44.0), (1.5, 0.88, 115.0, 36.0), (2.25, 0.68, 140.0, 48.0), (2.5, 0.86, 118.0, 38.0), (3.25, 0.75, 135.0, 46.0), (3.75, 0.82, 125.0, 40.0)]:
            place(buf, synth_kick(0.50, f0, f1), t0 + hb * beat, gain=hg)
        # Sharp military snare/rim impacts + metallic anvil accents
        for sb in (1.0, 3.0):
            place(buf, synth_snare_clap(0.24, seed=3900 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.80)
        if bar % 2 == 1:
            place(buf, synth_crash_cymbal(1.4, seed=3950 + bar), t0, gain=0.48, pan=0.25)
        # Fast tribal/war tom fills in 16ths
        for s16 in range(16):
            if s16 in (2, 5, 9, 11, 14, 15):
                place(buf, synth_conga(0.18, 145.0 + (s16 % 4) * 35.0), t0 + s16 * 0.25 * beat, gain=0.58, pan=-0.52 + (s16 / 15.0) * 1.04)
        # Menacing low brass pedal stab on downbeat
        place(buf, synth_epic_brass([38, 45, 50], 1.8 * beat), t0, gain=0.52)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.38, decay_s=1.5), dur, xfade_s=0.8)
    p = BGM_DIR / "bgm_39_战鼓史诗预告打击乐_114bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 40: Healing Ethereal Harp & Clear Spring (70 BPM, 20s)
    bpm, dur = 70.0, 20.0
    beat = 60.0 / bpm
    n_ext = int((dur + 1.6) * SR)
    buf = np.zeros((n_ext, 2), dtype=np.float64)
    rng = np.random.default_rng(4040)
    # Soft clear spring whisper bed
    bs, as_ = butter_band(550.0, 4200.0, 2)
    buf[:, 0] += signal.lfilter(bs, as_, rng.standard_normal(n_ext)) * 0.045
    buf[:, 1] += signal.lfilter(bs, as_, rng.standard_normal(n_ext)) * 0.045
    # Luminous Fmaj9 -> Dm9 -> Bbmaj9 -> C6 harp waves
    prog = [
        [53, 57, 60, 64, 67, 72, 67, 64],
        [50, 53, 57, 60, 64, 69, 64, 60],
        [46, 53, 57, 60, 62, 69, 62, 60],
        [48, 55, 57, 60, 64, 67, 64, 60],
    ]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        arp = prog[bar % 4]
        place(buf, synth_shimmer_pad(arp[:4], 4.4 * beat), t0, gain=0.38)
        for i, hn in enumerate(arp):
            place(buf, synth_karplus_pluck(hn, 2.2, 0.997, seed=4000 + bar * 10 + i), t0 + i * 0.5 * beat, gain=0.66, pan=-0.42 + 0.12 * i)
            if i in (0, 4):
                place(buf, synth_fm_epiano(hn + 12, 1.8, 0.60), t0 + i * 0.5 * beat + 0.06, gain=0.36, pan=0.32 if i == 0 else -0.32)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.50, decay_s=2.2), dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_40_治愈空灵竖琴清泉_70bpm_20s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 41: E-Commerce Upbeat Funk Slap Bass (118 BPM, 16s)
    bpm, dur = 118.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # Funky E minor / Dorian groove
    bass_bars = [
        [(0.0, 40, False), (0.75, 40, False), (1.0, 43, True), (1.5, 45, False), (2.0, 47, True), (2.75, 45, False), (3.0, 43, True), (3.5, 40, False)],
        [(0.0, 45, False), (0.75, 45, False), (1.0, 48, True), (1.5, 50, False), (2.0, 48, True), (2.5, 45, False), (3.0, 43, True), (3.5, 42, False)],
    ]
    chords = [[64, 67, 71, 74], [62, 67, 69, 72]]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        bline = bass_bars[bar % 2]
        ch = chords[bar % 2]
        for off, bn, is_pop in bline:
            place(buf, synth_funk_slap_bass(bn, 0.42 * beat, pop=is_pop), t0 + off * beat, gain=0.88, pan=-0.08)
        for off in (0.5, 1.25, 2.0, 2.75, 3.5):
            place(buf, synth_clav_stab(ch, 0.28 * beat), t0 + off * beat, gain=0.75, pan=0.35 if off < 2 else -0.35)
        for b_i in range(4):
            bt = t0 + b_i * beat
            place(buf, synth_kick(0.24, 136.0, 48.0), bt, gain=0.82)
            if b_i in (1, 3):
                place(buf, synth_snare_clap(0.18, seed=4100 + bar * 4 + b_i), bt, gain=0.68)
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            place(buf, synth_hihat(0.055 if s16 == 14 else 0.032, s16 == 14, seed=4150 + bar * 16 + s16), st, gain=0.22 if s16 % 2 == 0 else 0.12, pan=0.30)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.20, decay_s=0.75), dur, xfade_s=0.6)
    p = BGM_DIR / "bgm_41_电商带货轻快Funk贝斯_118bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 42: Vintage Vinyl Late-Night Lounge Jazz (80 BPM, 18s)
    bpm, dur = 80.0, 18.0
    beat = 60.0 / bpm
    n_ext = int((dur + 1.5) * SR)
    buf = np.zeros((n_ext, 2), dtype=np.float64)
    rng = np.random.default_rng(4242)
    prog = [
        ([50, 53, 57, 60, 64], [38, 41, 45, 43]),  # Dm9
        ([43, 53, 55, 59, 64], [43, 47, 50, 45]),  # G13
        ([48, 52, 55, 59, 62], [48, 47, 45, 43]),  # Cmaj9
        ([45, 52, 55, 59, 60], [45, 43, 41, 40]),  # Am9
    ]
    for bar in range(7):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch, walk = prog[bar % 4]
        for idx, cn in enumerate(ch):
            place(buf, synth_fm_epiano(cn, 3.0, 0.72), t0 + idx * 0.038, gain=0.60, pan=-0.30 + 0.14 * idx)
            place(buf, synth_fm_epiano(cn, 1.2, 0.50), t0 + 2.6 * beat + idx * 0.025, gain=0.38, pan=0.24)
        for bi, wn in enumerate(walk):
            place(buf, synth_upright_pizz(wn, 0.95 * beat), t0 + bi * beat, gain=0.78, pan=-0.12)
        for bi in range(4):
            bt = t0 + bi * beat
            place(buf, synth_hihat(0.08, True, seed=4200 + bar * 8 + bi), bt, gain=0.20, pan=0.35)
            if bi in (1, 3):
                place(buf, synth_hihat(0.04, False, seed=4240 + bar * 8 + bi), bt + 0.66 * beat, gain=0.14, pan=0.35)
                place(buf, synth_snare_clap(0.14, seed=4280 + bar * 4 + bi), bt, gain=0.32)
    crackle = (rng.random(n_ext) > 0.9982).astype(np.float64) * rng.uniform(-0.14, 0.14, n_ext)
    buf[:, 0] += crackle
    buf[:, 1] += np.roll(crackle, 80)
    blp, alp = butter_low(5200.0, 2)
    buf[:, 0] = signal.lfilter(blp, alp, buf[:, 0])
    buf[:, 1] = signal.lfilter(blp, alp, buf[:, 1])
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.32, decay_s=1.3), dur, xfade_s=1.0)
    p = BGM_DIR / "bgm_42_复古黑胶深夜爵士_80bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 43: Interstellar Cosmic Vast Ambient Pad (66 BPM, 20s)
    bpm, dur = 66.0, 20.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.8) * SR), 2), dtype=np.float64)
    prog = [
        ([40, 47, 52, 59, 64], 28, [76, 79, 83]),  # Em9
        ([36, 43, 48, 55, 59], 24, [72, 76, 79]),  # Cmaj7
        ([45, 52, 57, 64, 67], 33, [76, 81, 83]),  # Am7
        ([43, 50, 55, 62, 66], 31, [74, 78, 81]),  # Gmaj7
    ]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        ch, root, stars = prog[bar % 4]
        place(buf, synth_shimmer_pad(ch, 4.5 * beat), t0, gain=0.72)
        sn = int(4.4 * beat * SR)
        st = np.arange(sn) / SR
        sub = np.sin(2.0 * math.pi * midi_to_hz(root) * st) * (np.sin(math.pi * st / (4.4 * beat)) ** 0.7)
        place(buf, sub, t0, gain=0.38, pan=0.0)
        for i, sm in enumerate(stars):
            bt = t0 + (0.4 + i * 1.2) * beat
            if bt < dur + 0.5:
                cn = int(2.6 * SR)
                ct = np.arange(cn) / SR
                f = midi_to_hz(sm)
                chime = (0.75 * np.sin(2.0 * math.pi * f * ct) * np.exp(-ct * 1.3) + 0.25 * np.sin(4.0 * math.pi * f * ct) * np.exp(-ct * 2.5)) * (1.0 - np.exp(-ct * 45.0))
                place(buf, chime, bt, gain=0.28, pan=-0.55 + i * 0.55)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.54, decay_s=2.5), dur, xfade_s=1.4)
    p = BGM_DIR / "bgm_43_星际漫游浩瀚氛围Pad_66bpm_20s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 44: Warm Japanese Acoustic Guitar & Piano (92 BPM, 18s)
    bpm, dur = 92.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.5) * SR), 2), dtype=np.float64)
    # Bright nostalgic Japanese IV-V-iii-vi progression in C major (Fmaj7 -> G6 -> Em7 -> Am7)
    prog = [
        ([41, 48, 53, 57, 60], [69, 72, 76, 72]),
        ([43, 50, 55, 59, 64], [71, 74, 79, 74]),
        ([40, 47, 52, 55, 59], [71, 72, 76, 71]),
        ([45, 52, 55, 60, 64], [72, 74, 76, 72]),
    ]
    pat = [0, 2, 3, 4, 2, 3, 4, 3]
    for bar in range(7):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch, p_mel = prog[bar % 4]
        place(buf, synth_warm_pad(ch[:4], 4.2 * beat), t0, gain=0.24)
        for i, si in enumerate(pat):
            place(buf, synth_acoustic_guitar(ch[si], 1.6, seed=4400 + bar * 10 + i), t0 + i * 0.5 * beat, gain=0.68, pan=-0.30 + 0.08 * (i % 5))
        for i, mn in enumerate(p_mel):
            place(buf, synth_cinema_piano(mn, 1.5, 0.80), t0 + i * beat, gain=0.62, pan=0.24 if i % 2 == 0 else -0.14)
            place(buf, synth_cinema_piano(ch[i % 4] + 12, 1.2, 0.55), t0 + (i + 0.5) * beat, gain=0.38, pan=-0.20)
        place(buf, synth_kick(0.24, 96.0, 50.0), t0, gain=0.42)
        place(buf, synth_kick(0.22, 90.0, 48.0), t0 + 2.5 * beat, gain=0.34)
        for q in range(8):
            place(buf, synth_hihat(0.04, False, seed=4480 + bar * 8 + q), t0 + q * 0.5 * beat, gain=0.12, pan=0.25)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.36, decay_s=1.5), dur, xfade_s=1.1)
    p = BGM_DIR / "bgm_44_温暖日系木吉他钢琴_92bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))
    print("[OK] Generated 12 new loopable stereo BGMs (bgm_33..bgm_44, WAV + MP3).")


# ==================== 2. 10 SEAMLESS 10s AMBIENCE WAVs (amb_31..amb_40) ====================


def build_v6_ambience() -> None:
    dur = 10.0
    extra_dur = 11.4
    n = int(extra_dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(6061)

    # amb_31: Polar Snowy Night Aurora Breeze (10s)
    b_lo, a_lo = butter_low(280.0, 2)
    b_ar, a_ar = butter_band(340.0, 1400.0, 2)
    sw = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.16 * t)) ** 1.4
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    # Subtle crystalline polar sky shimmer
    shimmer = (0.04 * np.sin(2.0 * math.pi * 528.0 * t) + 0.03 * np.sin(2.0 * math.pi * 792.0 * t)) * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.22 * t))
    al = signal.lfilter(b_lo, a_lo, nl) * 0.55 + signal.lfilter(b_ar, a_ar, nl) * sw * 0.42 + shimmer
    ar = signal.lfilter(b_lo, a_lo, nr) * 0.55 + signal.lfilter(b_ar, a_ar, nr) * np.roll(sw, 9000) * 0.42 + np.roll(shimmer, 5000)
    out = make_loop_crossfade(add_stereo_reverb(np.stack([al, ar], axis=-1), wet=0.35, decay_s=1.5), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_31_极地雪夜极光微风_10s.wav", out, target_db=-4.5)

    # amb_32: Spring Sakura Grove Stream & Birds (10s)
    b_st, a_st = butter_band(420.0, 5200.0, 2)
    m_l = 0.65 + 0.35 * np.sin(2.0 * math.pi * 1.1 * t)
    m_r = 0.65 + 0.35 * np.cos(2.0 * math.pi * 1.0 * t)
    buf = np.stack([signal.lfilter(b_st, a_st, rng.standard_normal(n)) * m_l * 0.38, signal.lfilter(b_st, a_st, rng.standard_normal(n)) * m_r * 0.38], axis=-1)
    for ts in [0.5, 1.7, 2.9, 4.3, 5.5, 6.8, 8.1, 9.3]:
        cn = int(0.18 * SR)
        ct = np.arange(cn) / SR
        fb = float(rng.uniform(2600.0, 4100.0))
        fm = fb + 820.0 * np.sin(2.0 * math.pi * rng.uniform(16.0, 24.0) * ct) * np.exp(-ct * 5.0)
        bird = np.sin(2.0 * math.pi * np.cumsum(fm) / SR) * (np.sin(math.pi * ct / 0.18) ** 1.4)
        place(buf, bird, ts, gain=0.36, pan=float(rng.uniform(-0.75, 0.75)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.28, decay_s=1.0), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_32_春日樱林溪水清鸣_10s.wav", out, target_db=-4.5)

    # amb_33: Midsummer Wheatfield Breeze & Distant Cicadas (10s)
    b_wh, a_wh = butter_band(520.0, 3800.0, 2)
    sw = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.22 * t))
    buf = np.stack([signal.lfilter(b_wh, a_wh, rng.standard_normal(n)) * sw * 0.36, signal.lfilter(b_wh, a_wh, rng.standard_normal(n)) * np.roll(sw, 8000) * 0.36], axis=-1)
    b_ci, a_ci = butter_band(4200.0, 7400.0, 2)
    cic_mod = 0.55 + 0.45 * np.sin(2.0 * math.pi * 0.45 * t) * (0.7 + 0.3 * np.sin(2.0 * math.pi * 16.0 * t))
    buf[:, 0] += signal.lfilter(b_ci, a_ci, rng.standard_normal(n)) * cic_mod * 0.18
    buf[:, 1] += signal.lfilter(b_ci, a_ci, rng.standard_normal(n)) * np.roll(cic_mod, 6000) * 0.18
    out = make_loop_crossfade(buf, dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_33_盛夏麦田微风远蝉_10s.wav", out, target_db=-4.5)

    # amb_34: Fierce Rainstorm Angry Ocean & Distant Thunder (10s)
    b_rn, a_rn = butter_band(360.0, 7200.0, 2)
    b_oc, a_oc = butter_low(950.0, 2)
    oc_env = 0.40 + 0.60 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.22 * t)) ** 2.0
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    buf = np.stack([signal.lfilter(b_rn, a_rn, nl) * 0.38 + signal.lfilter(b_oc, a_oc, nl) * oc_env * 0.58, signal.lfilter(b_rn, a_rn, nr) * 0.38 + signal.lfilter(b_oc, a_oc, nr) * np.roll(oc_env, 10000) * 0.58], axis=-1)
    b_th, a_th = butter_low(150.0, 3)
    for ts in (1.2, 6.1):
        tn = int(3.6 * SR)
        tt = np.arange(tn) / SR
        rum = signal.lfilter(b_th, a_th, rng.standard_normal(tn)) * (1.0 - np.exp(-tt * 7.0)) * np.exp(-tt * 0.72) * (0.7 + 0.3 * np.sin(2.0 * math.pi * 2.2 * tt))
        place(buf, np.stack([rum, np.roll(rum, 1300)], axis=-1), ts, gain=2.2)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.34, decay_s=1.6), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_34_暴风骤雨怒海远雷_10s.wav", out, target_db=-4.0)

    # amb_35: Ancient Architecture Eaves Wind Chimes & Banner Breeze (10s)
    b_br, a_br = butter_band(200.0, 1200.0, 2)
    b_fl, a_fl = butter_band(90.0, 420.0, 2)
    gust = 0.42 + 0.58 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.24 * t)) ** 1.5
    flap = (0.5 + 0.5 * np.sin(2.0 * math.pi * 4.8 * t)) * gust
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    buf = np.stack([signal.lfilter(b_br, a_br, nl) * gust * 0.38 + signal.lfilter(b_fl, a_fl, nl) * flap * 0.30, signal.lfilter(b_br, a_br, nr) * np.roll(gust, 8000) * 0.38 + signal.lfilter(b_fl, a_fl, nr) * flap * 0.30], axis=-1)
    for ts, f, pan in [(0.8, 1180.0, -0.5), (1.9, 1480.0, 0.45), (3.4, 1320.0, -0.2), (5.2, 1660.0, 0.55), (6.9, 1180.0, -0.4), (8.6, 1480.0, 0.25)]:
        cn = int(1.3 * SR)
        ct = np.arange(cn) / SR
        bell = (np.sin(2 * math.pi * f * ct) * np.exp(-ct * 2.2) + 0.4 * np.sin(2 * math.pi * f * 2.52 * ct) * np.exp(-ct * 4.8)) * (1.0 - np.exp(-ct * 350.0))
        place(buf, bell, ts, gain=0.38, pan=pan)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.38, decay_s=1.4), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_35_古建筑风铃旗幡微风_10s.wav", out, target_db=-4.5)

    # amb_36: Deep Karst Cavern Water Drops Echo (10s)
    b_cv, a_cv = butter_low(220.0, 2)
    buf = np.stack([signal.lfilter(b_cv, a_cv, rng.standard_normal(n)) * 0.24, signal.lfilter(b_cv, a_cv, rng.standard_normal(n)) * 0.24], axis=-1)
    for ts in [0.4, 1.2, 2.1, 2.9, 3.8, 4.6, 5.5, 6.4, 7.3, 8.2, 9.1, 10.0]:
        dn = int(0.072 * SR)
        dt = np.arange(dn) / SR
        df = float(rng.uniform(540.0, 1240.0)) * (2.0 ** (dt / 0.04))
        drop = np.sin(2.0 * math.pi * np.cumsum(df) / SR) * np.sin(math.pi * dt / 0.072)
        place(buf, drop, ts, gain=float(rng.uniform(0.55, 0.90)), pan=float(rng.uniform(-0.78, 0.78)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.60, decay_s=2.2), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_36_幽深溶洞水滴回声_10s.wav", out, target_db=-4.5)

    # amb_37: Interstellar Space Station Cabin Low Hum (10s)
    b_hm, a_hm = butter_low(260.0, 3)
    b_vn, a_vn = butter_band(360.0, 1800.0, 2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    lfo = 0.004 * np.sin(2.0 * math.pi * 0.20 * t)
    reactor = 0.36 * np.sin(2.0 * math.pi * np.cumsum(62.0 * (1.0 + lfo)) / SR) + 0.22 * np.sin(2.0 * math.pi * 124.0 * t) + 0.10 * np.sin(2.0 * math.pi * 186.0 * t)
    sl = signal.lfilter(b_hm, a_hm, nl) * 0.55 + signal.lfilter(b_vn, a_vn, nl) * 0.16 + reactor
    sr_ = signal.lfilter(b_hm, a_hm, nr) * 0.55 + signal.lfilter(b_vn, a_vn, nr) * 0.16 + np.roll(reactor, 180)
    out = make_loop_crossfade(np.stack([sl, sr_], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_37_星际空间站舱内低频嗡鸣_10s.wav", out, target_db=-5.0)

    # amb_38: High-Rise Skyscraper Window Exterior Breeze (10s)
    b_w1, a_w1 = butter_band(150.0, 720.0, 2)
    b_w2, a_w2 = butter_band(680.0, 2100.0, 2)
    sw1 = 0.48 + 0.52 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.18 * t)) ** 1.4
    sw2 = 0.32 + 0.68 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.27 * t + 1.1)) ** 1.9
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    hl = signal.lfilter(b_w1, a_w1, nl) * sw1 * 0.72 + signal.lfilter(b_w2, a_w2, nl) * sw2 * 0.32
    hr = signal.lfilter(b_w1, a_w1, nr) * np.roll(sw1, 7000) * 0.72 + signal.lfilter(b_w2, a_w2, nr) * np.roll(sw2, 9000) * 0.32
    out = make_loop_crossfade(np.stack([hl, hr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_38_高空摩天楼窗外微风_10s.wav", out, target_db=-5.0)

    # amb_39: Tropical Rainforest Morning Mist Ecology (10s)
    b_fg, a_fg = butter_band(320.0, 4800.0, 2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    buf = np.stack([signal.lfilter(b_fg, a_fg, nl) * 0.30, signal.lfilter(b_fg, a_fg, nr) * 0.30], axis=-1)
    # Exotic tropical bird calls & humid insect chorus
    for ts in [0.6, 1.8, 3.2, 4.7, 6.1, 7.5, 8.9, 10.1]:
        cn = int(0.24 * SR)
        ct = np.arange(cn) / SR
        f0 = float(rng.uniform(1600.0, 3400.0))
        fm = f0 * (1.0 + 0.38 * np.sin(2.0 * math.pi * rng.uniform(8.0, 18.0) * ct))
        call = np.sin(2.0 * math.pi * np.cumsum(fm) / SR) * (np.sin(math.pi * ct / 0.24) ** 1.2)
        place(buf, call, ts, gain=0.38, pan=float(rng.uniform(-0.8, 0.8)))
    for _ in range(55):
        ts = float(rng.uniform(0.05, extra_dur - 0.12))
        dn = int(0.036 * SR)
        dt = np.arange(dn) / SR
        df = float(rng.uniform(820.0, 1950.0)) * (1.0 + 0.5 * dt / 0.036)
        place(buf, np.sin(2.0 * math.pi * np.cumsum(df) / SR) * np.exp(-dt * 120.0), ts, gain=0.22, pan=float(rng.uniform(-0.75, 0.75)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.32, decay_s=1.2), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_39_热带雨林晨雾自然生态_10s.wav", out, target_db=-4.5)

    # amb_40: Late Autumn Ginkgo Falling Leaves Wind (10s)
    b_aw, a_aw = butter_band(220.0, 1300.0, 2)
    b_gl, a_gl = butter_band(2000.0, 8600.0, 2)
    g_l = 0.40 + 0.60 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.21 * t)) ** 1.5
    g_r = 0.40 + 0.60 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.21 * t + 1.3)) ** 1.5
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    buf = np.stack([signal.lfilter(b_aw, a_aw, nl) * g_l * 0.46 + signal.lfilter(b_gl, a_gl, nl) * g_l * 0.24, signal.lfilter(b_aw, a_aw, nr) * g_r * 0.46 + signal.lfilter(b_gl, a_gl, nr) * g_r * 0.24], axis=-1)
    for _ in range(90):
        ts = float(rng.uniform(0.04, extra_dur - 0.16))
        cn = int(0.06 * SR)
        ct = np.arange(cn) / SR
        leaf = signal.lfilter(b_gl, a_gl, rng.standard_normal(cn)) * (np.sin(math.pi * ct / 0.06) ** 1.3)
        place(buf, leaf, ts, gain=float(rng.uniform(0.20, 0.50)), pan=float(rng.uniform(-0.82, 0.82)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.22, decay_s=0.8), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_40_深秋银杏风吹落叶沙沙_10s.wav", out, target_db=-4.5)
    print("[OK] Generated 10 new seamless 10s natural/scene ambience WAVs (amb_31..amb_40).")


# ==================== 3. 35 CINEMATIC RISERS, IMPACTS, UI & FOLEY SFX (sfx_76..sfx_110) ====================


def build_v6_sfx() -> None:
    rng = np.random.default_rng(6099)

    # --- (A) 6 Cinematic Risers & Swells (sfx_76..sfx_81) ---

    # sfx_76: Tension Riser (2.0s)
    dur = 2.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    env = (p ** 1.8) * np.clip((dur - t) / 0.025, 0.0, 1.0)
    ph_l = 2 * math.pi * np.cumsum(80.0 * (2.0 ** (3.5 * p))) / SR
    ph_r = 2 * math.pi * np.cumsum(81.5 * (2.0 ** (3.52 * p))) / SR
    sw_l = sum((1.0 / k) * np.sin(k * ph_l) for k in range(1, 7))
    sw_r = sum((1.0 / k) * np.sin(k * ph_r) for k in range(1, 7))
    hiss = signal.lfilter(*butter_high(2200.0, 2), rng.standard_normal(n)) * (p ** 2.4) * 0.55
    save_stereo_wav(SFX_DIR / "sfx_76_悬疑情绪拉升渐强_TensionRiser_2s.wav", add_stereo_reverb(np.stack([(sw_l * 0.6 + hiss) * env, (sw_r * 0.6 - hiss * 0.85) * env], axis=-1), wet=0.22, decay_s=0.7))

    # sfx_77: Reverse Cymbal Swell (2.4s)
    dur = 2.4
    n = int(dur * SR)
    t = np.arange(n) / SR
    cym_l = signal.lfilter(*butter_band(2400.0, 12800.0, 2), rng.standard_normal(n))
    cym_r = signal.lfilter(*butter_band(2400.0, 12800.0, 2), rng.standard_normal(n))
    sh = sum((0.25 / (i + 1)) * np.sin(2 * math.pi * f * t) for i, f in enumerate([3120.0, 4880.0, 6910.0]))
    env = ((t / dur) ** 2.6) * np.clip((dur - t) / 0.02, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_77_反向铙钹渐强铺垫_ReverseCymbalSwell.wav", np.stack([(cym_l + sh * 0.4) * env, (cym_r + sh * 0.4) * env], axis=-1))

    # sfx_78: Sci-Fi Synth Riser (3.2s)
    dur = 3.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    f_r = 110.0 * (2.0 ** (4.2 * p))
    ph = 2 * math.pi * np.cumsum(f_r) / SR
    pulse = 0.55 + 0.45 * np.sin(2 * math.pi * np.cumsum(6.0 + 38.0 * (p ** 1.4)) / SR)
    sig = (0.65 * np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.18 * np.sin(3 * ph)) * pulse * (p ** 1.5) * np.clip((dur - t) / 0.03, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_78_科幻合成器蓄能拉升_SciFiSynthRiser_3s.wav", add_stereo_reverb(np.stack([sig, np.roll(sig, 140)], axis=-1), wet=0.28, decay_s=0.9))

    # sfx_79: Horror String Screech Rise (2.6s)
    dur = 2.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    env = (0.12 + 0.88 * (p ** 1.7)) * np.clip((dur - t) / 0.03, 0.0, 1.0)
    trem = 0.72 + 0.28 * np.sin(2 * math.pi * 15.0 * t)
    sc_l = np.zeros(n)
    sc_r = np.zeros(n)
    for f0, f1, pan in [(460.0, 1420.0, -0.5), (488.0, 1510.0, 0.5), (690.0, 2180.0, -0.2), (732.0, 2310.0, 0.2)]:
        ph = 2 * math.pi * np.cumsum(f0 * ((f1 / f0) ** (p ** 1.3))) / SR
        v = sum((0.6 / k) * np.sin(k * ph) for k in range(1, 7))
        sc_l += v * math.sqrt(0.5 * (1.0 - pan))
        sc_r += v * math.sqrt(0.5 * (1.0 + pan))
    save_stereo_wav(SFX_DIR / "sfx_79_惊悚弦乐尖锐拉升_HorrorStringScreech.wav", add_stereo_reverb(np.stack([sc_l * env * trem, sc_r * env * trem], axis=-1), wet=0.35, decay_s=1.1))

    # sfx_80: Orchestral Drum Roll Build (2.5s)
    dur = 2.5
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    t_cur = 0.02
    step = 0.095
    idx = 0
    while t_cur < 2.15:
        g = 0.22 + 0.78 * ((t_cur / 2.15) ** 1.5)
        place(buf, synth_kick(0.24, 118.0, 46.0), t_cur, gain=g * 0.75)
        place(buf, synth_snare_clap(0.14, seed=8000 + idx), t_cur, gain=g * 0.65)
        t_cur += step
        step = max(0.038, step * 0.965)
        idx += 1
    place(buf, synth_kick(0.55, 110.0, 34.0), 2.16, gain=1.25)
    place(buf, synth_crash_cymbal(0.6, seed=8099), 2.16, gain=0.65)
    save_stereo_wav(SFX_DIR / "sfx_80_交响定音鼓滚奏渐强_OrchestralDrumRoll.wav", add_stereo_reverb(buf, wet=0.34, decay_s=1.2))

    # sfx_81: Sub-Frequency Buildup (3.0s)
    dur = 3.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    ph = 2 * math.pi * np.cumsum(34.0 + 78.0 * (p ** 1.7)) / SR
    sig = np.tanh((np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * (1.0 + 1.8 * p)) * (p ** 1.4) * np.clip((dur - t) / 0.03, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_81_深沉低频暗涌蓄力_SubFreqBuildup_3s.wav", np.stack([sig, sig * 0.97], axis=-1))

    # --- (B) 8 Heavy Hits & Sub-Drops (sfx_82..sfx_89) ---

    # sfx_82: Cinematic 808 Sub Drop (2.0s)
    dur = 2.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * math.pi * np.cumsum(28.0 + 88.0 * np.exp(-t * 2.4)) / SR
    sub = np.tanh((np.sin(ph) + 0.22 * np.sin(2 * ph)) * 1.6) * (1.0 - np.exp(-t * 280.0)) * np.exp(-t * 1.35)
    save_stereo_wav(SFX_DIR / "sfx_82_电影808低音下潜_Cinematic808Drop.wav", np.stack([sub, sub], axis=-1))

    # sfx_83: Epic Taiko Drum Slam (2.2s)
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * math.pi * np.cumsum(40.0 + 85.0 * np.exp(-t * 15.0)) / SR
    tk = np.tanh((np.sin(ph) * np.exp(-t * 2.0) + 0.35 * np.sin(1.58 * ph) * np.exp(-t * 4.2)) * 1.5)
    slap = signal.lfilter(*butter_band(380.0, 2600.0, 2), rng.standard_normal(n)) * np.exp(-t * 44.0) * 0.90
    save_stereo_wav(SFX_DIR / "sfx_83_史诗大鼓重击震撼_EpicTaikoSlam.wav", add_stereo_reverb(np.stack([tk + slap, tk + slap * 0.95], axis=-1), wet=0.42, decay_s=1.7))

    # sfx_84: Metallic Anvil Impact (2.0s)
    dur = 2.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * math.pi * (95.0 * np.exp(-t * 8.0) + 36.0) * t) * np.exp(-t * 2.4)
    met = sum(np.sin(2 * math.pi * f * t + 3.6 * np.exp(-t * 6.0) * np.sin(2 * math.pi * f * 1.47 * t)) * np.exp(-t * (2.0 + 0.7 * i)) for i, f in enumerate([410.0, 785.0, 1340.0, 2180.0])) * 0.48
    save_stereo_wav(SFX_DIR / "sfx_84_金属铁砧重锤撞击_MetallicAnvilImpact.wav", add_stereo_reverb(np.stack([sub + met, sub + met * 0.93], axis=-1), wet=0.40, decay_s=1.5))

    # sfx_85: Deep Bass Boom (2.2s)
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * math.pi * np.cumsum(30.0 + 92.0 * np.exp(-t * 10.0)) / SR
    bm = np.sin(ph) * np.exp(-t * 1.7) + signal.lfilter(*butter_low(240.0, 2), rng.standard_normal(n)) * np.exp(-t * 2.0) * 0.55
    save_stereo_wav(SFX_DIR / "sfx_85_深邃低音轰鸣冲击_DeepBassBoom.wav", add_stereo_reverb(np.stack([bm, bm * 0.96], axis=-1), wet=0.35, decay_s=1.4))

    # sfx_86: Ancient Temple Gong Hit (3.0s)
    dur = 3.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    gl = np.zeros(n)
    gr = np.zeros(n)
    for k in range(12):
        fg = 88.0 * (1.0 + 0.39 * k + 0.08 * (k ** 1.3))
        gl += (0.7 / (1.0 + 0.16 * k)) * np.sin(2 * math.pi * fg * t + k) * np.exp(-t * (0.75 + 0.12 * k))
        gr += (0.7 / (1.0 + 0.16 * k)) * np.sin(2 * math.pi * (fg * 1.003) * t + k * 1.4) * np.exp(-t * (0.75 + 0.12 * k))
    wash = signal.lfilter(*butter_band(1500.0, 8800.0, 2), rng.standard_normal(n)) * (1.0 - np.exp(-t * 12.0)) * np.exp(-t * 1.1) * 0.45
    save_stereo_wav(SFX_DIR / "sfx_86_古寺大铜锣定音重击_TempleGongHit.wav", add_stereo_reverb(np.stack([gl + wash, gr + wash * 0.92], axis=-1), wet=0.45, decay_s=2.0))

    # sfx_87: Sword Clash Clang (1.3s)
    dur = 1.3
    n = int(dur * SR)
    t = np.arange(n) / SR
    hit = signal.lfilter(*butter_band(2400.0, 10800.0, 2), rng.standard_normal(n)) * np.exp(-t * 36.0) * 1.3
    ring = sum((0.55 / (i + 1)) * np.sin(2 * math.pi * f * t + 2.2 * np.exp(-t * 10.0) * np.sin(2 * math.pi * f * 1.33 * t)) * np.exp(-t * (2.6 + i * 0.9)) for i, f in enumerate([1940.0, 3180.0, 4920.0, 6750.0]))
    save_stereo_wav(SFX_DIR / "sfx_87_冷兵器刀剑交锋铿锵_SwordClashClang.wav", add_stereo_reverb(np.stack([hit + ring, hit * 0.92 + ring], axis=-1), wet=0.30, decay_s=0.9))

    # sfx_88: Glass Shatter Impact (1.3s)
    dur = 1.3
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    place(buf, synth_kick(0.22, 130.0, 52.0), 0.01, gain=0.75)
    b_g, a_g = butter_band(2600.0, 11200.0, 2)
    burst = signal.lfilter(b_g, a_g, rng.standard_normal(int(0.26 * SR))) * np.exp(-np.arange(int(0.26 * SR)) / SR * 15.0)
    place(buf, burst, 0.015, gain=1.25)
    for _ in range(44):
        ts = float(rng.uniform(0.02, 0.90))
        sn = int(0.13 * SR)
        st = np.arange(sn) / SR
        f = float(rng.uniform(3200.0, 9800.0))
        sh = (np.sin(2 * math.pi * f * st) + 0.5 * np.sin(2 * math.pi * f * 1.48 * st)) * np.exp(-st * float(rng.uniform(25.0, 58.0)))
        place(buf, sh, ts, gain=float(rng.uniform(0.18, 0.46)), pan=float(rng.uniform(-0.85, 0.85)))
    save_stereo_wav(SFX_DIR / "sfx_88_玻璃爆裂冲击碎响_GlassShatterImpact.wav", add_stereo_reverb(buf, wet=0.26, decay_s=0.8))

    # sfx_89: Thunderclap Crack (2.6s)
    dur = 2.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    crk = np.exp(-((t - 0.04) / 0.022) ** 2) + 0.6 * np.exp(-((t - 0.22) / 0.032) ** 2)
    rol = (1.0 - np.exp(-t * 25.0)) * np.exp(-t * 0.92) * (0.68 + 0.32 * np.sin(2 * math.pi * 3.2 * t))
    tl = signal.lfilter(*butter_band(800.0, 8200.0, 2), nl) * crk * 1.4 + signal.lfilter(*butter_low(185.0, 3), nl) * rol * 2.2
    tr = signal.lfilter(*butter_band(800.0, 8200.0, 2), nr) * crk * 1.3 + signal.lfilter(*butter_low(185.0, 3), nr) * np.roll(rol, 1000) * 2.2
    save_stereo_wav(SFX_DIR / "sfx_89_霹雳惊雷炸裂轰响_ThunderclapCrack.wav", add_stereo_reverb(np.stack([tl, tr], axis=-1), wet=0.40, decay_s=1.8))

    # --- (C) 10 Modern Douyin/UI Micro-SFX (sfx_90..sfx_99) ---

    # sfx_90: Crisp Mouse Click (0.25s)
    dur = 0.25
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_mc, a_mc = butter_band(1600.0, 8800.0, 2)
    for ts, f_b, g in [(0.02, 2400.0, 1.0), (0.09, 1950.0, 0.72)]:
        cn = int(0.045 * SR)
        ct = np.arange(cn) / SR
        clk = signal.lfilter(b_mc, a_mc, rng.standard_normal(cn)) * np.exp(-ct * 115.0) + np.sin(2 * math.pi * f_b * ct) * np.exp(-ct * 95.0) * 0.75
        place(buf, clk, ts, gain=g, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_90_清脆鼠标左键点击_CrispMouseClick.wav", buf)

    # sfx_91: Glossy UI Pop (0.30s)
    dur = 0.30
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * math.pi * np.cumsum(380.0 + 960.0 * (1.0 - np.exp(-t * 45.0))) / SR
    pop = (0.82 * np.sin(ph) + 0.18 * np.sin(2 * ph)) * (1.0 - np.exp(-t * 400.0)) * np.exp(-t * 19.0)
    save_stereo_wav(SFX_DIR / "sfx_91_光泽UI气泡弹出_GlossyUIPop.wav", np.stack([pop, pop], axis=-1))

    # sfx_92: Swipe Left-Right Whoosh (0.45s)
    dur = 0.45
    n = int(dur * SR)
    t = np.arange(n) / SR
    sw = signal.lfilter(*butter_band(520.0, 4800.0, 2), rng.standard_normal(n)) * (np.sin(math.pi * t / dur) ** 1.5)
    pan = np.linspace(-0.92, 0.92, n)
    save_stereo_wav(SFX_DIR / "sfx_92_界面左右滑动挥风_SwipeWhooshLR.wav", np.stack([sw * np.sqrt(0.5 * (1.0 - pan)), sw * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_93: Toggle Switch Snap (0.28s)
    dur = 0.28
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * math.pi * np.cumsum(720.0 + 880.0 * np.exp(-t * 50.0)) / SR
    sn = (np.sin(ph) * 0.8 + signal.lfilter(*butter_band(2000.0, 7500.0, 2), rng.standard_normal(n)) * 0.5) * (1.0 - np.exp(-t * 600.0)) * np.exp(-t * 28.0)
    save_stereo_wav(SFX_DIR / "sfx_93_开关切换清脆咔哒_ToggleSwitchSnap.wav", np.stack([sn, sn], axis=-1))

    # sfx_94: UI Error Buzz Alert (0.50s)
    dur = 0.50
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_er, a_er = butter_low(1200.0, 2)
    for ts, f in [(0.02, 260.0), (0.19, 185.0)]:
        cn = int(0.15 * SR)
        ct = np.arange(cn) / SR
        bz = signal.lfilter(b_er, a_er, sum((0.65 / k) * np.sin(2 * math.pi * f * k * ct) for k in range(1, 7))) * (1.0 - np.exp(-ct * 280.0)) * np.clip((0.15 - ct) / 0.025, 0.0, 1.0)
        place(buf, bz, ts, gain=0.95, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_94_错误操作低音嗡报_UIErrorBuzzAlert.wav", buf)

    # sfx_95: Success Chime Triad (0.85s)
    dur = 0.85
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f, pan in [(0.02, 1046.5, -0.25), (0.12, 1318.5, 0.0), (0.22, 1568.0, 0.25)]:
        cn = int(0.60 * SR)
        ct = np.arange(cn) / SR
        ch = (np.sin(2 * math.pi * f * ct) + 0.35 * np.sin(4 * math.pi * f * ct)) * np.exp(-ct * 5.2) * (1.0 - np.exp(-ct * 420.0))
        place(buf, ch, ts, gain=0.72, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_95_任务成功三音和弦_SuccessChimeTriad.wav", add_stereo_reverb(buf, wet=0.24, decay_s=0.55))

    # sfx_96: Coin Reward Clink (0.80s)
    dur = 0.80
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f1, f2, pan in [(0.02, 2349.3, 3136.0, -0.20), (0.14, 2637.0, 3520.0, 0.22)]:
        cn = int(0.55 * SR)
        ct = np.arange(cn) / SR
        c = (np.sin(2 * math.pi * f1 * ct) + 0.55 * np.sin(2 * math.pi * f2 * ct)) * np.exp(-ct * 6.8) * (1.0 - np.exp(-ct * 480.0))
        place(buf, c, ts, gain=0.78, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_96_金币奖励叮当落袋_CoinRewardClink.wav", add_stereo_reverb(buf, wet=0.22, decay_s=0.5))

    # sfx_97: Mechanical Keyboard Rapid Keyburst (1.10s)
    dur = 1.10
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_k, a_k = butter_band(1500.0, 8200.0, 2)
    for idx, ts in enumerate([0.04, 0.14, 0.23, 0.34, 0.44, 0.56, 0.67, 0.79, 0.92]):
        cn = int(0.055 * SR)
        ct = np.arange(cn) / SR
        tk = signal.lfilter(b_k, a_k, rng.standard_normal(cn)) * np.exp(-ct * 115.0) + np.sin(2 * math.pi * (310.0 + (idx % 3) * 40.0) * ct) * np.exp(-ct * 85.0) * 0.55
        place(buf, tk, ts, gain=0.92, pan=float(rng.uniform(-0.22, 0.22)))
    save_stereo_wav(SFX_DIR / "sfx_97_机械键盘连击打字_MechKeyBurst.wav", buf)

    # sfx_98: Notification Shimmer Ping (0.80s)
    dur = 0.80
    n = int(dur * SR)
    t = np.arange(n) / SR
    sh = (np.sin(2 * math.pi * 1760.0 * t) * np.exp(-t * 4.5) + 0.45 * np.sin(2 * math.pi * 2637.0 * t) * np.exp(-t * 6.5) + 0.25 * np.sin(2 * math.pi * 3520.0 * t) * np.exp(-t * 9.5)) * (1.0 - np.exp(-t * 450.0))
    save_stereo_wav(SFX_DIR / "sfx_98_消息通知流光闪烁_NotifyShimmer.wav", add_stereo_reverb(np.stack([sh, sh * 0.95], axis=-1), wet=0.30, decay_s=0.6))

    # sfx_99: Spotlight Switch Clunk (0.45s)
    dur = 0.45
    n = int(dur * SR)
    t = np.arange(n) / SR
    clunk = synth_kick(0.14, 165.0, 62.0)
    b_sw, a_sw = butter_band(1200.0, 6200.0, 2)
    snap = signal.lfilter(b_sw, a_sw, rng.standard_normal(int(0.05 * SR))) * np.exp(-np.arange(int(0.05 * SR)) / SR * 120.0)
    hum = (0.35 * np.sin(2 * math.pi * 120.0 * t) + 0.15 * np.sin(2 * math.pi * 240.0 * t)) * (t >= 0.04) * np.exp(-np.maximum(t - 0.04, 0.0) * 3.5)
    buf = np.stack([hum, hum], axis=-1)
    place(buf, clunk, 0.02, gain=1.05)
    place(buf, snap, 0.02, gain=0.95)
    save_stereo_wav(SFX_DIR / "sfx_99_聚光灯重开关咔嗒_SpotlightSwitchClunk.wav", buf)

    # --- (D) 11 Foley & Transition SFX (sfx_100..sfx_110) ---

    # sfx_100: Camera Lens Zoom Servo Whirr (0.85s)
    dur = 0.85
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    f_m = 460.0 + 340.0 * np.sin(math.pi * p)
    ph = 2 * math.pi * np.cumsum(f_m) / SR
    servo = (0.55 * np.sin(ph) + 0.30 * np.sin(2 * ph) + 0.18 * np.sin(3 * ph)) * (0.75 + 0.25 * np.sin(2 * math.pi * 52.0 * t))
    whir_n = signal.lfilter(*butter_band(900.0, 4200.0, 2), rng.standard_normal(n)) * 0.28
    env = (np.sin(math.pi * p) ** 0.7) * np.clip((dur - t) / 0.04, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_100_镜头变焦马达微响_CameraLensZoom.wav", np.stack([(servo + whir_n) * env, (servo + whir_n) * env * 0.96], axis=-1))

    # sfx_101: Tape Rewind Screech (1.10s)
    dur = 1.10
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    f_rw = 1450.0 + 1350.0 * np.sin(math.pi * p) + 420.0 * np.sin(2 * math.pi * 24.0 * t)
    ph = 2 * math.pi * np.cumsum(f_rw) / SR
    sc = (0.6 * np.sin(ph) + 0.3 * np.sin(2 * ph) + signal.lfilter(*butter_band(1800.0, 7500.0, 2), rng.standard_normal(n)) * 0.35) * (np.sin(math.pi * p) ** 0.65)
    save_stereo_wav(SFX_DIR / "sfx_101_磁带高速倒带尖啸_TapeRewindScreech.wav", np.stack([sc, np.roll(sc, 70)], axis=-1))

    # sfx_102: Vinyl Scratch Stop (0.85s)
    dur = 0.85
    n = int(dur * SR)
    t = np.arange(n) / SR
    # Quick forward-back scratch zip then turntable power-down brake
    tb = np.maximum(t - 0.22, 0.0)
    f_v = np.where(t < 0.22, 620.0 + 520.0 * np.sin(2 * math.pi * 7.5 * t), 540.0 * np.maximum(0.07, 1.0 - (tb / 0.60) ** 1.5))
    ph = 2 * math.pi * np.cumsum(f_v) / SR
    sig = (0.55 * np.sin(ph) + 0.30 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * np.clip((dur - t) / 0.08, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_102_黑胶唱片刮碟急停_VinylScratchStop.wav", np.stack([sig, sig], axis=-1))

    # sfx_103: Crisp Paper Tear Rip (0.75s)
    dur = 0.75
    n = int(dur * SR)
    t = np.arange(n) / SR
    fibers = 0.55 + 0.45 * np.sin(2 * math.pi * (48.0 + 35.0 * t / dur) * t) * np.cos(2 * math.pi * 19.0 * t)
    rip = signal.lfilter(*butter_band(1400.0, 9600.0, 2), rng.standard_normal(n)) * fibers * (np.sin(math.pi * t / dur) ** 0.85)
    pan = np.linspace(-0.75, 0.75, n)
    save_stereo_wav(SFX_DIR / "sfx_103_纸张清脆撕裂声_PaperTearRip.wav", np.stack([rip * np.sqrt(0.5 * (1.0 - pan)), rip * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_104: Heavy Ink Seal Stamp Thud (0.55s)
    dur = 0.55
    n = int(dur * SR)
    t = np.arange(n) / SR
    thud = synth_kick(0.24, 155.0, 48.0)
    wood = synth_woodblock(0.10, 460.0)
    buf = np.zeros((n, 2), dtype=np.float64)
    place(buf, thud, 0.02, gain=1.1)
    place(buf, wood, 0.02, gain=0.72)
    save_stereo_wav(SFX_DIR / "sfx_104_玉玺印章盖章重落_InkStampThud.wav", add_stereo_reverb(buf, wet=0.22, decay_s=0.45))

    # sfx_105: Fire Torch Whoosh Transition (1.10s)
    dur = 1.10
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    env = (np.sin(math.pi * t / dur) ** 1.4) * (0.78 + 0.22 * np.sin(2 * math.pi * 11.0 * t))
    fl_l = (signal.lfilter(*butter_low(300.0, 2), nl) * 1.5 + signal.lfilter(*butter_band(280.0, 3100.0, 2), nl) * 1.0) * env
    fl_r = (signal.lfilter(*butter_low(300.0, 2), nr) * 1.5 + signal.lfilter(*butter_band(280.0, 3100.0, 2), nr) * 1.0) * env
    pan = np.linspace(-0.82, 0.82, n)
    save_stereo_wav(SFX_DIR / "sfx_105_火把呼啸挥过转场_FireTorchWhoosh.wav", np.stack([fl_l * np.sqrt(0.5 * (1.0 - pan)), fl_r * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_106: Water Plunge Splash (1.35s)
    dur = 1.35
    n = int(dur * SR)
    t = np.arange(n) / SR
    plop = np.sin(2 * math.pi * np.cumsum(140.0 + 380.0 * (1.0 - np.exp(-t * 24.0))) / SR) * np.exp(-t * 14.0) * 0.9
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    sp_env = (1.0 - np.exp(-np.maximum(t - 0.04, 0.0) * 28.0)) * np.exp(-np.maximum(t - 0.04, 0.0) * 2.5) * (t >= 0.04)
    sl = plop + (signal.lfilter(*butter_band(340.0, 6200.0, 2), nl) * 1.1) * sp_env
    sr_ = plop + (signal.lfilter(*butter_band(340.0, 6200.0, 2), nr) * 1.1) * sp_env
    save_stereo_wav(SFX_DIR / "sfx_106_重物入水飞溅水花_WaterPlungeSplash.wav", add_stereo_reverb(np.stack([sl, sr_], axis=-1), wet=0.22, decay_s=0.6))

    # sfx_107: Hologram Emitter Boot-Up Hum (1.30s)
    dur = 1.30
    n = int(dur * SR)
    t = np.arange(n) / SR
    f1 = 180.0 + 960.0 * (1.0 - np.exp(-t * 5.2))
    f2 = 270.0 + 1440.0 * (1.0 - np.exp(-t * 4.8))
    holo = (0.60 * np.sin(2 * math.pi * np.cumsum(f1) / SR) + 0.35 * np.sin(2 * math.pi * np.cumsum(f2) / SR)) * (0.78 + 0.22 * np.sin(2 * math.pi * 34.0 * t))
    env = (1.0 - np.exp(-t * 60.0)) * np.clip((dur - t) / 0.25, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_107_全息投影启动嗡鸣_HologramBootHum.wav", add_stereo_reverb(np.stack([holo * env, np.roll(holo, 90) * env], axis=-1), wet=0.28, decay_s=0.7))

    # sfx_108: Laser Beam Zap Pass (0.65s)
    dur = 0.65
    n = int(dur * SR)
    t = np.arange(n) / SR
    f_l = 160.0 + 3600.0 * np.exp(-t * 12.0)
    zap = np.tanh((np.sin(2 * math.pi * np.cumsum(f_l) / SR) + 0.4 * np.sin(4 * math.pi * np.cumsum(f_l) / SR)) * 1.8) * (1.0 - np.exp(-t * 320.0)) * np.exp(-t * 5.5)
    pan = np.linspace(-0.85, 0.85, n)
    save_stereo_wav(SFX_DIR / "sfx_108_激光束极速掠过_LaserZapPass.wav", np.stack([zap * np.sqrt(0.5 * (1.0 - pan)), zap * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_109: Atmospheric Wind Gust Transition (1.20s)
    dur = 1.20
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    env = np.sin(math.pi * t / dur) ** 1.6
    wl = (signal.lfilter(*butter_band(240.0, 1100.0, 2), nl) * 0.9 + signal.lfilter(*butter_band(1000.0, 3800.0, 2), nl) * 0.5) * env
    wr = (signal.lfilter(*butter_band(240.0, 1100.0, 2), nr) * 0.9 + signal.lfilter(*butter_band(1000.0, 3800.0, 2), nr) * 0.5) * env
    pan = np.linspace(-0.78, 0.78, n)
    save_stereo_wav(SFX_DIR / "sfx_109_阵风呼啸转场过渡_WindGustTrans.wav", np.stack([wl * np.sqrt(0.5 * (1.0 - pan)), wr * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_110: Dramatic Double Heartbeat Thump (1.05s)
    dur = 1.05
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    place(buf, synth_kick(0.32, 86.0, 32.0), 0.04, gain=1.05)
    place(buf, synth_kick(0.28, 72.0, 28.0), 0.27, gain=0.75)
    save_stereo_wav(SFX_DIR / "sfx_110_戏剧心跳双连重击_HeartbeatDouble.wav", add_stereo_reverb(buf, wet=0.25, decay_s=0.7))
    print("[OK] Generated 35 new cinematic/UI/foley 48kHz stereo SFX WAVs (sfx_76..sfx_110).")


# ==================== SELF-VERIFICATION SUITE ====================


def self_verify() -> None:
    errors: list[str] = []

    expected_bgms = [
        ("bgm_33_古风宫廷筝箫幽雅_72bpm_18s", 18.0),
        ("bgm_34_仙侠云海史诗弦乐_98bpm_20s", 20.0),
        ("bgm_35_江南烟雨丝竹清新_104bpm_16s", 16.0),
        ("bgm_36_赛博雨夜暗黑Bassline_128bpm_16s", 16.0),
        ("bgm_37_高端商战极简科技脉冲_120bpm_16s", 16.0),
        ("bgm_38_悬疑潜行低频心跳节拍_102bpm_18s", 18.0),
        ("bgm_39_战鼓史诗预告打击乐_114bpm_16s", 16.0),
        ("bgm_40_治愈空灵竖琴清泉_70bpm_20s", 20.0),
        ("bgm_41_电商带货轻快Funk贝斯_118bpm_16s", 16.0),
        ("bgm_42_复古黑胶深夜爵士_80bpm_18s", 18.0),
        ("bgm_43_星际漫游浩瀚氛围Pad_66bpm_20s", 20.0),
        ("bgm_44_温暖日系木吉他钢琴_92bpm_18s", 18.0),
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
        "amb_31_极地雪夜极光微风_10s.wav",
        "amb_32_春日樱林溪水清鸣_10s.wav",
        "amb_33_盛夏麦田微风远蝉_10s.wav",
        "amb_34_暴风骤雨怒海远雷_10s.wav",
        "amb_35_古建筑风铃旗幡微风_10s.wav",
        "amb_36_幽深溶洞水滴回声_10s.wav",
        "amb_37_星际空间站舱内低频嗡鸣_10s.wav",
        "amb_38_高空摩天楼窗外微风_10s.wav",
        "amb_39_热带雨林晨雾自然生态_10s.wav",
        "amb_40_深秋银杏风吹落叶沙沙_10s.wav",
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

    sfx_files = sorted(p for p in SFX_DIR.glob("sfx_*.wav") if int(p.name.split("_")[1]) >= 76)
    if len(sfx_files) != 35:
        errors.append(f"Expected 35 new SFX (sfx_76..sfx_110), found {len(sfx_files)}")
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
        print(f"[FAIL] V6 Round 4 audio self-verification found {len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("[PASS] ALL V6 Round 4 audio SELF-CHECKS PASSED (bgm_33..44 WAV+MP3, amb_31..40, sfx_76..110; all RMS > 0.03)!")


def main() -> None:
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    AMB_DIR.mkdir(parents=True, exist_ok=True)
    SFX_DIR.mkdir(parents=True, exist_ok=True)

    build_v6_bgms()
    build_v6_ambience()
    build_v6_sfx()
    self_verify()


if __name__ == "__main__":
    main()
