#!/usr/bin/env python3
"""Build V7 Round 5 universal non-vocal audio pack:
- 12 loopable stereo instrumental BGMs (bgm_45..bgm_56, 48kHz WAV + 192k MP3, 16-20s)
- 10 seamless 10.0s 48kHz stereo natural/scene ambience WAVs (amb_41..amb_50)
- 40 crisp 48kHz stereo universal editing SFX WAVs (sfx_111..sfx_150)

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


# ==================== ADDITIONAL INSTRUMENT SYNTHS ====================


def synth_pipe_organ(midis: list[float], dur: float) -> np.ndarray:
    """Rich Gothic cathedral pipe organ chord using principal/bourdon/mixture harmonics."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros((n, 2), dtype=np.float64)
    env = (np.clip(t / 0.08, 0.0, 1.0) ** 1.1) * np.clip((dur - t) / 0.14, 0.0, 1.0)
    stops = [(0.5, 0.35), (1.0, 0.85), (2.0, 0.55), (3.0, 0.32), (4.0, 0.25), (6.0, 0.12)]
    for idx, m in enumerate(midis):
        f = midi_to_hz(m)
        pan = -0.35 + (idx / max(len(midis) - 1, 1)) * 0.70
        lg = math.sqrt(0.5 * (1.0 - pan))
        rg = math.sqrt(0.5 * (1.0 + pan))
        voice = np.zeros(n, dtype=np.float64)
        for mult, amp in stops:
            voice += amp * np.sin(2.0 * math.pi * f * mult * t + idx * 0.4)
        out[:, 0] += voice * lg
        out[:, 1] += voice * rg
    b, a = butter_low(3800.0, order=2)
    out[:, 0] = signal.lfilter(b, a, out[:, 0]) * env / max(len(midis) * 1.8, 1.0)
    out[:, 1] = signal.lfilter(b, a, out[:, 1]) * env / max(len(midis) * 1.8, 1.0)
    return out


def synth_ukulele_strum(midis: list[float], dur: float = 0.55, up: bool = False, seed: int = 1) -> np.ndarray:
    """Bright breezy Hawaiian nylon ukulele strum across 4 strings."""
    n = int(dur * SR)
    buf = np.zeros(n, dtype=np.float64)
    order = list(reversed(midis)) if up else list(midis)
    for i, m in enumerate(order):
        off = int(i * 0.011 * SR)
        rem = n - off
        if rem > 64:
            pl = synth_karplus_pluck(m, rem / SR, brightness=0.9935, seed=seed + i)
            buf[off : off + len(pl)] += pl[:rem] * 0.45
    b, a = butter_band(240.0, 6200.0, order=2)
    return signal.lfilter(b, a, buf) * 0.95


def synth_808_glide(midi_start: float, midi_end: float, dur: float) -> np.ndarray:
    """Heavy trap/esports 808 sub bass with smooth pitch glide & warm saturation."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f0, f1 = midi_to_hz(midi_start), midi_to_hz(midi_end)
    freq = f1 + (f0 - f1) * np.exp(-t * 14.0)
    ph = 2.0 * math.pi * np.cumsum(freq) / SR
    sig = np.tanh((np.sin(ph) + 0.25 * np.sin(2.0 * ph)) * 1.7)
    env = (1.0 - np.exp(-t * 280.0)) * np.exp(-t * (1.8 / max(dur, 0.2))) * np.clip((dur - t) / 0.03, 0.0, 1.0)
    return sig * env * 0.80


# ==================== 1. 12 LOOPABLE STEREO BGMs (bgm_45..bgm_56) ====================


def build_v7_bgms() -> None:
    # BGM 45: Dunhuang Desert Huqin & Pipa Epic (96 BPM, 18s)
    bpm, dur = 96.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.5) * SR), 2), dtype=np.float64)
    # D Phrygian-dominant Silk Road scale (D, Eb, F#, G, A, Bb, C)
    pipa_bars = [
        [62, 63, 66, 67, 69, 67, 66, 63],
        [62, 66, 69, 70, 69, 66, 63, 62],
        [69, 70, 72, 74, 72, 70, 69, 66],
        [67, 66, 63, 62, 66, 69, 66, 62],
    ]
    huqin_bars = [
        [(0.0, 69, 1.8, 66), (2.0, 70, 1.0, 69), (3.0, 69, 0.9, None)],
        [(0.0, 66, 1.6, 63), (1.75, 63, 0.75, None), (2.5, 62, 1.4, 63)],
        [(0.0, 74, 1.8, 70), (2.0, 72, 1.0, 74), (3.0, 70, 0.9, None)],
        [(0.0, 69, 1.5, 66), (1.5, 66, 0.5, None), (2.0, 62, 1.9, 66)],
    ]
    drones = [[38, 45, 50], [39, 46, 51], [38, 45, 50], [38, 45, 50]]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        place(buf, synth_warm_pad(drones[bar % 4], 4.3 * beat), t0, gain=0.42)
        for i, pn in enumerate(pipa_bars[bar % 4]):
            place(buf, synth_karplus_pluck(pn, 0.75, 0.994, seed=4500 + bar * 10 + i), t0 + i * 0.5 * beat, gain=0.72, pan=-0.35 + 0.10 * i)
        for off, hn, hdur, sl in huqin_bars[bar % 4]:
            place(buf, synth_erhu(hn, hdur * beat, slide_from=sl), t0 + off * beat, gain=0.76, pan=0.22)
        for tb, tg in [(0.0, 0.95), (1.5, 0.72), (2.25, 0.65), (2.75, 0.78), (3.5, 0.70)]:
            place(buf, synth_kick(0.48, 118.0, 38.0), t0 + tb * beat, gain=tg)
        for cb, cf in [(0.5, 190.0), (1.0, 240.0), (2.0, 210.0), (3.0, 250.0)]:
            place(buf, synth_conga(0.18, cf), t0 + cb * beat, gain=0.50, pan=-0.38 if cb % 2 else 0.38)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.42, decay_s=1.9), dur, xfade_s=1.1)
    p = BGM_DIR / "bgm_45_敦煌大漠胡琴琵琶史诗_96bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 46: Minimalist Aurora Ambient Synth (68 BPM, 20s)
    bpm, dur = 68.0, 20.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.8) * SR), 2), dtype=np.float64)
    prog = [
        ([47, 54, 59, 66, 68], 35, [78, 83, 85]),  # Bmaj9
        ([44, 51, 56, 63, 66], 32, [75, 78, 83]),  # G#m9
        ([40, 47, 52, 59, 63], 28, [76, 78, 83]),  # Emaj9
        ([42, 49, 54, 61, 66], 30, [78, 80, 85]),  # F#6
    ]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        ch, root, bells = prog[bar % 4]
        place(buf, synth_shimmer_pad(ch, 4.5 * beat), t0, gain=0.72)
        sn = int(4.4 * beat * SR)
        st = np.arange(sn) / SR
        place(buf, np.sin(2 * math.pi * midi_to_hz(root) * st) * (np.sin(math.pi * st / (4.4 * beat)) ** 0.7), t0, gain=0.35, pan=0.0)
        for i, bm in enumerate(bells):
            bt = t0 + (0.4 + i * 1.25) * beat
            if bt < dur + 0.5:
                cn = int(2.6 * SR)
                ct = np.arange(cn) / SR
                f = midi_to_hz(bm)
                gl = (0.75 * np.sin(2 * math.pi * f * ct) * np.exp(-ct * 1.35) + 0.25 * np.sin(4 * math.pi * f * ct) * np.exp(-ct * 2.4)) * (1.0 - np.exp(-ct * 50.0))
                place(buf, gl, bt, gain=0.28, pan=-0.5 + i * 0.5)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.55, decay_s=2.5), dur, xfade_s=1.4)
    p = BGM_DIR / "bgm_46_极简极光氛围合成_68bpm_20s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 47: High-Energy Esports Trap Instrumental Beat (140 BPM, 16s)
    bpm, dur = 140.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # Dark G minor trap cycle
    bass_seq = [
        [(0.0, 31, 31, 1.4), (1.5, 31, 34, 1.0), (2.75, 38, 31, 1.2)],
        [(0.0, 31, 31, 1.4), (1.5, 29, 29, 1.0), (2.75, 34, 31, 1.2)],
        [(0.0, 27, 27, 1.4), (1.5, 27, 31, 1.0), (2.75, 34, 27, 1.2)],
        [(0.0, 29, 29, 1.4), (1.5, 29, 34, 1.0), (2.75, 38, 31, 1.2)],
    ]
    stabs = [[55, 58, 62], [55, 58, 65], [51, 55, 58], [53, 57, 62]]
    for bar in range(10):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        for off, m0, m1, bdur in bass_seq[bar % 4]:
            place(buf, synth_808_glide(m0, m1, bdur * beat), t0 + off * beat, gain=0.88)
            place(buf, synth_kick(0.22, 162.0, 48.0), t0 + off * beat, gain=0.78)
        # Half-time massive trap snare/clap on beat 2 (3 in 4/4)
        place(buf, synth_snare_clap(0.24, seed=4700 + bar), t0 + 2.0 * beat, gain=0.88)
        # Signature rapid trap hi-hat 16th + 32nd triplet rolls
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            place(buf, synth_hihat(0.032, False, seed=4730 + bar * 16 + s16), st, gain=0.22 if s16 % 2 == 0 else 0.14, pan=-0.32 if s16 % 2 else 0.32)
            if s16 in (5, 11, 14, 15):
                place(buf, synth_hihat(0.025, False, seed=4790 + bar * 16 + s16), st + 0.125 * beat, gain=0.16, pan=0.40)
        # Aggressive brassy trap synth stabs
        for soff in (0.0, 1.5, 3.0):
            place(buf, synth_supersaw_stab(stabs[bar % 4], 0.55 * beat, cutoff_hz=3200.0), t0 + soff * beat, gain=0.58)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.22, decay_s=0.85), dur, xfade_s=0.6)
    p = BGM_DIR / "bgm_47_高能电竞Trap节拍_140bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 48: Retro Hong Kong 80s Nostalgic Synthpop (114 BPM, 16s)
    bpm, dur = 114.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.2) * SR), 2), dtype=np.float64)
    # Nostalgic Cantopop-style synth ballad progression (Fmaj7 -> Em7 -> Dm7 -> Cmaj7)
    prog = [
        ([53, 57, 60, 64], 41, [76, 74, 72, 69]),
        ([52, 55, 59, 62], 40, [74, 72, 71, 67]),
        ([50, 53, 57, 60], 38, [72, 74, 76, 72]),
        ([48, 52, 55, 59], 36, [74, 72, 67, 69]),
    ]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, mel = prog[bar % 4]
        place(buf, synth_shimmer_pad(ch, 4.2 * beat), t0, gain=0.46)
        for b_i in range(4):
            bt = t0 + b_i * beat
            place(buf, synth_kick(0.30, 132.0, 44.0), bt, gain=0.82)
            if b_i in (1, 3):
                place(buf, synth_snare_clap(0.28, seed=4800 + bar * 4 + b_i), bt, gain=0.72)
        for e in range(8):
            st = t0 + e * 0.5 * beat
            place(buf, synth_saw_bass(root + (12 if e % 2 == 1 else 0), 0.44 * beat, cutoff_hz=580.0), st, gain=0.52)
            place(buf, synth_hihat(0.04, e == 7, seed=4840 + bar * 8 + e), st, gain=0.18, pan=0.30 if e % 2 else -0.30)
        for i, mn in enumerate(mel):
            place(buf, synth_fm_epiano(mn, 1.1, 0.85), t0 + i * beat, gain=0.66, pan=0.20 if i % 2 == 0 else -0.20)
            place(buf, synth_fm_epiano(ch[i % 4] + 12, 0.55, 0.60), t0 + (i + 0.5) * beat, gain=0.38, pan=-0.35)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.36, decay_s=1.4), dur, xfade_s=0.8)
    p = BGM_DIR / "bgm_48_复古港风电音怀旧_114bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 49: Suspenseful Heartbeat & Pendulum Crescendo (100 BPM, 18s)
    bpm, dur = 100.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.4) * SR), 2), dtype=np.float64)
    chords = [[45, 48, 52], [45, 48, 51], [44, 48, 52], [43, 47, 52]]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        grow = 0.55 + 0.07 * bar
        for hb in (0.0, 2.0):
            place(buf, synth_kick(0.32, 86.0, 32.0), t0 + hb * beat, gain=0.88 * grow)
            place(buf, synth_kick(0.24, 74.0, 28.0), t0 + hb * beat + 0.19, gain=0.58 * grow)
        # Left-right metallic clock pendulum ticks on every beat
        for bi in range(4):
            bt = t0 + bi * beat
            f_tick = 1780.0 if bi % 2 == 0 else 1420.0
            place(buf, synth_woodblock(0.04, f_tick), bt, gain=0.45 * grow, pan=-0.42 if bi % 2 == 0 else 0.42)
        for cn in chords[bar % 4]:
            place(buf, synth_bowed_string(cn + 12, 4.1 * beat, tremolo_hz=12.0, accent=0.60), t0, gain=0.42 * grow, pan=-0.35 if cn % 2 else 0.35)
        for e in range(8):
            place(buf, synth_saw_bass(33 if bar % 2 == 0 else 32, 0.42 * beat, cutoff_hz=260.0 + 45.0 * bar), t0 + e * 0.5 * beat, gain=0.46 * grow)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.38, decay_s=1.5), dur, xfade_s=1.0)
    p = BGM_DIR / "bgm_49_悬疑心跳钟摆渐强_100bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 50: Warm Harp Lullaby Healing (66 BPM, 20s)
    bpm, dur = 66.0, 20.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.6) * SR), 2), dtype=np.float64)
    prog = [
        [48, 55, 60, 64, 67, 64, 60, 55],  # C
        [45, 52, 57, 60, 64, 60, 57, 52],  # Am
        [41, 48, 53, 57, 60, 57, 53, 48],  # F
        [43, 50, 55, 59, 62, 59, 55, 50],  # G
    ]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        arp = prog[bar % 4]
        place(buf, synth_warm_pad(arp[:4], 4.4 * beat), t0, gain=0.36)
        for i, hn in enumerate(arp):
            place(buf, synth_karplus_pluck(hn, 2.4, 0.997, seed=5000 + bar * 10 + i), t0 + i * 0.5 * beat, gain=0.68, pan=-0.34 + 0.09 * i)
        # Soft celesta-like lullaby top melody
        for idx, off in enumerate([0.0, 1.5, 2.5]):
            place(buf, synth_fm_epiano(arp[idx + 2] + 12, 1.9, 0.55), t0 + off * beat, gain=0.40, pan=0.25 if idx % 2 else -0.25)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.48, decay_s=2.2), dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_50_温暖竖琴摇篮治愈_66bpm_20s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 51: Business Interview Light Upbeat Piano (112 BPM, 16s)
    bpm, dur = 112.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    prog = [
        ([55, 59, 62, 66], 43, [71, 74, 76, 74]),  # Gmaj7
        ([50, 54, 57, 62], 38, [69, 71, 74, 71]),  # D
        ([52, 55, 59, 62], 40, [71, 74, 71, 67]),  # Em7
        ([48, 52, 55, 59], 36, [72, 71, 67, 69]),  # Cmaj7
    ]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, mel = prog[bar % 4]
        place(buf, synth_warm_pad(ch, 4.1 * beat), t0, gain=0.24)
        for off in (0.0, 0.75, 1.5, 2.5, 3.25):
            for idx, cn in enumerate(ch):
                place(buf, synth_cinema_piano(cn, 0.75, 0.72), t0 + off * beat, gain=0.48, pan=-0.24 + 0.14 * idx)
        for i, mn in enumerate(mel):
            place(buf, synth_cinema_piano(mn, 0.95, 0.80), t0 + (0.25 + i) * beat, gain=0.58, pan=0.22 if i % 2 == 0 else -0.18)
        place(buf, synth_upright_pizz(root, 1.8), t0, gain=0.62)
        place(buf, synth_upright_pizz(root, 1.5), t0 + 2.0 * beat, gain=0.56)
        for b_i in range(4):
            bt = t0 + b_i * beat
            if b_i in (0, 2):
                place(buf, synth_kick(0.22, 110.0, 50.0), bt, gain=0.54)
            else:
                place(buf, synth_snare_clap(0.14, seed=5100 + bar * 4 + b_i), bt, gain=0.38)
        for h_i in range(8):
            place(buf, synth_hihat(0.036, False, seed=5150 + bar * 8 + h_i), t0 + h_i * 0.5 * beat, gain=0.14, pan=0.28)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.26, decay_s=1.0), dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_51_商务访谈轻快钢琴_112bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 52: Tropical Island Carefree Ukulele (108 BPM, 16s)
    bpm, dur = 108.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # Sunny C -> G -> Am -> F ukulele chords
    prog = [
        ([60, 64, 67, 72], 48, [76, 79, 76, 72]),
        ([59, 62, 67, 71], 43, [74, 79, 74, 71]),
        ([57, 60, 64, 69], 45, [72, 76, 72, 69]),
        ([57, 60, 65, 69], 41, [72, 74, 72, 69]),
    ]
    # Island D-DU-UDU strum pattern
    strums = [(0.0, False), (1.0, False), (1.5, True), (2.5, True), (3.0, False), (3.5, True)]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, mel = prog[bar % 4]
        for idx, (soff, is_up) in enumerate(strums):
            place(buf, synth_ukulele_strum(ch, 0.52, up=is_up, seed=5200 + bar * 20 + idx * 4), t0 + soff * beat, gain=0.82, pan=-0.16 if not is_up else 0.16)
        for i, mn in enumerate(mel):
            place(buf, synth_marimba(mn, 0.44), t0 + (0.25 + i) * beat, gain=0.48, pan=0.30 if i % 2 == 0 else -0.30)
        place(buf, synth_saw_bass(root, 1.9 * beat, cutoff_hz=260.0), t0, gain=0.45)
        place(buf, synth_saw_bass(root, 1.8 * beat, cutoff_hz=260.0), t0 + 2.0 * beat, gain=0.42)
        for kb in (0.0, 2.0):
            place(buf, synth_kick(0.22, 108.0, 52.0), t0 + kb * beat, gain=0.50)
        for coff, cf in [(0.5, 200.0), (1.5, 250.0), (2.5, 210.0), (3.5, 260.0)]:
            place(buf, synth_conga(0.18, cf), t0 + coff * beat, gain=0.42, pan=-0.35 if coff < 2 else 0.35)
        for q in range(8):
            place(buf, synth_hihat(0.036, False, seed=5280 + bar * 8 + q), t0 + q * 0.5 * beat, gain=0.14, pan=0.25)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.24, decay_s=0.85), dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_52_热带海岛轻松尤克里里_108bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 53: Gothic Dark Pipe Organ & Cello (86 BPM, 18s)
    bpm, dur = 86.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.6) * SR), 2), dtype=np.float64)
    # Dramatic D minor Baroque Gothic progression: Dm -> Bb -> Gm7 -> A7
    prog = [
        ([38, 50, 53, 57, 62], [(0.0, 50, 2.0), (2.0, 53, 2.0)]),
        ([34, 46, 50, 53, 58], [(0.0, 53, 1.5), (1.5, 52, 0.5), (2.0, 50, 2.0)]),
        ([43, 46, 50, 55, 58], [(0.0, 55, 2.0), (2.0, 58, 2.0)]),
        ([33, 45, 49, 52, 57], [(0.0, 57, 1.5), (1.5, 55, 0.5), (2.0, 52, 2.0)]),
    ]
    for bar in range(7):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        org_ch, cel = prog[bar % 4]
        place(buf, synth_pipe_organ(org_ch, 4.15 * beat), t0, gain=0.76)
        for off, cn, cdur in cel:
            place(buf, synth_bowed_string(cn, cdur * beat, accent=0.88), t0 + off * beat, gain=0.72, pan=-0.24)
        for e in range(4):
            place(buf, synth_bowed_string(org_ch[0] + 12, 0.92 * beat, accent=0.75), t0 + e * beat, gain=0.52, pan=0.28)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.52, decay_s=2.4), dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_53_哥特暗黑管风琴大提琴_86bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 54: Futuristic Tech Hyper-Speed Arp Pulse (134 BPM, 16s)
    bpm, dur = 134.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    prog = [
        (36, [60, 67, 72, 75, 79, 75, 72, 67]),  # Cm
        (32, [56, 63, 68, 72, 75, 72, 68, 63]),  # Ab
        (34, [58, 65, 70, 74, 77, 74, 70, 65]),  # Bb
        (31, [55, 62, 67, 71, 74, 71, 67, 62]),  # G
    ]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        root, arp = prog[bar % 4]
        for b_i in range(4):
            bt = t0 + b_i * beat
            place(buf, synth_kick(0.24, 152.0, 44.0), bt, gain=0.86)
            if b_i in (1, 3):
                place(buf, synth_snare_clap(0.18, seed=5400 + bar * 4 + b_i), bt, gain=0.64)
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            note = arp[s16 % 8] + (12 if s16 >= 8 else 0)
            pan = -0.62 if s16 % 2 == 0 else 0.62
            place(buf, synth_fm_epiano(note, 0.20, 0.85), st, gain=0.52, pan=pan)
            if s16 % 2 == 0:
                place(buf, synth_saw_bass(root, 0.36 * beat, cutoff_hz=860.0), st, gain=0.56)
            place(buf, synth_hihat(0.03, s16 == 14, seed=5450 + bar * 16 + s16), st, gain=0.16 if s16 % 2 == 1 else 0.08, pan=-pan * 0.5)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.24, decay_s=0.95), dur, xfade_s=0.6)
    p = BGM_DIR / "bgm_54_未来科技极速Arp脉冲_134bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 55: Fresh Pastoral Flute & Strings (94 BPM, 18s)
    bpm, dur = 94.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.5) * SR), 2), dtype=np.float64)
    # Bright pastoral G major
    prog = [
        ([43, 50, 55, 59], [(0.0, 79, 1.0), (1.0, 78, 0.5), (1.5, 76, 0.5), (2.0, 74, 2.0)]),
        ([48, 55, 60, 64], [(0.0, 76, 1.0), (1.0, 79, 1.0), (2.0, 81, 1.5), (3.5, 79, 0.5)]),
        ([45, 52, 57, 60], [(0.0, 76, 1.5), (1.5, 74, 0.5), (2.0, 72, 2.0)]),
        ([50, 54, 57, 62], [(0.0, 74, 1.0), (1.0, 76, 1.0), (2.0, 78, 2.0)]),
    ]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch, fl_mel = prog[bar % 4]
        place(buf, synth_warm_pad(ch, 4.3 * beat), t0, gain=0.40)
        for off, fn, fdur in fl_mel:
            place(buf, synth_bamboo_dizi(fn, fdur * beat, seed=5500 + bar * 8 + int(off * 2)), t0 + off * beat, gain=0.64, pan=0.14)
        for i in range(8):
            st = t0 + i * 0.5 * beat
            place(buf, synth_acoustic_guitar(ch[i % 4] + 12, 1.2, seed=5560 + bar * 8 + i), st, gain=0.52, pan=-0.32 + 0.08 * i)
            if i % 2 == 0:
                place(buf, synth_bowed_string(ch[0], 0.95 * beat, accent=0.60), st, gain=0.42, pan=-0.25)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.38, decay_s=1.5), dur, xfade_s=1.1)
    p = BGM_DIR / "bgm_55_清新田园长笛弦乐_94bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 56: Grand Cinematic Finale Triumphant Symphony (102 BPM, 20s)
    bpm, dur = 102.0, 20.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.6) * SR), 2), dtype=np.float64)
    # Heroic C major triumphant progression: C -> G/B -> Am -> Fmaj7 -> C -> F -> G -> C
    prog = [
        ([48, 55, 60, 64], 36, [(0.0, 72, 2.0), (2.0, 76, 2.0)]),
        ([47, 55, 59, 62], 35, [(0.0, 74, 1.5), (1.5, 76, 0.5), (2.0, 79, 2.0)]),
        ([45, 52, 57, 60], 33, [(0.0, 81, 2.0), (2.0, 79, 2.0)]),
        ([41, 48, 53, 57], 29, [(0.0, 77, 1.5), (1.5, 76, 0.5), (2.0, 74, 2.0)]),
    ]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch, root, fanfare = prog[bar % 4]
        place(buf, synth_warm_pad(ch, 4.3 * beat), t0, gain=0.48)
        place(buf, synth_epic_brass(ch[:3], 4.1 * beat), t0, gain=0.62)
        for off, fm, fdur in fanfare:
            place(buf, synth_epic_brass([fm, fm - 12], fdur * beat), t0 + off * beat, gain=0.58)
            place(buf, synth_bowed_string(fm, fdur * beat, accent=0.85), t0 + off * beat, gain=0.54, pan=-0.38)
        if bar % 2 == 0:
            place(buf, synth_crash_cymbal(1.7, seed=5600 + bar), t0, gain=0.48, pan=0.20)
        for tb, tg in [(0.0, 0.96), (1.5, 0.72), (2.0, 0.80), (3.0, 0.85), (3.5, 0.72)]:
            place(buf, synth_kick(0.55, 114.0, 36.0), t0 + tb * beat, gain=tg)
        for e in range(8):
            place(buf, synth_bowed_string(ch[e % 4] + 12, 0.45 * beat, accent=0.72), t0 + e * 0.5 * beat, gain=0.42, pan=0.42 if e % 2 == 0 else -0.42)
        place(buf, synth_saw_bass(root, 3.8 * beat, cutoff_hz=300.0), t0, gain=0.48)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.46, decay_s=2.2), dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_56_宏大电影终章交响凯旋_102bpm_20s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))
    print("[OK] Generated 12 new loopable stereo BGMs (bgm_45..bgm_56, WAV + MP3).")


# ==================== 2. 10 SEAMLESS 10.0s AMBIENCE WAVs (amb_41..amb_50) ====================


def build_v7_ambience() -> None:
    dur = 10.0
    extra_dur = 11.4
    n = int(extra_dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(7071)

    # amb_41: Night Rain on Banana Leaves Courtyard (10s)
    b_rn, a_rn = butter_band(420.0, 5800.0, 2)
    buf = np.stack([signal.lfilter(b_rn, a_rn, rng.standard_normal(n)) * 0.24, signal.lfilter(b_rn, a_rn, rng.standard_normal(n)) * 0.24], axis=-1)
    b_sp, a_sp = butter_band(650.0, 4200.0, 2)
    for _ in range(125):
        ts = float(rng.uniform(0.03, extra_dur - 0.12))
        dn = int(0.05 * SR)
        dt = np.arange(dn) / SR
        f_b = float(rng.uniform(340.0, 960.0))
        leaf_thump = np.sin(2 * math.pi * f_b * (1.0 + 0.22 * np.exp(-dt * 85.0)) * dt) * np.exp(-dt * 88.0)
        spl = signal.lfilter(b_sp, a_sp, rng.standard_normal(dn)) * np.exp(-dt * 150.0) * 0.5
        place(buf, leaf_thump + spl, ts, gain=float(rng.uniform(0.24, 0.72)), pan=float(rng.uniform(-0.82, 0.82)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.30, decay_s=1.0), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_41_深夜雨打芭蕉庭院_10s.wav", out, target_db=-4.5)

    # amb_42: Mountain Valley Brook & Distant Birds (10s)
    b_st, a_st = butter_band(380.0, 5600.0, 2)
    ml = 0.65 + 0.35 * np.sin(2 * math.pi * 1.3 * t) * np.cos(2 * math.pi * 0.5 * t)
    mr = 0.65 + 0.35 * np.cos(2 * math.pi * 1.1 * t) * np.sin(2 * math.pi * 0.6 * t)
    buf = np.stack([signal.lfilter(b_st, a_st, rng.standard_normal(n)) * ml * 0.44, signal.lfilter(b_st, a_st, rng.standard_normal(n)) * mr * 0.44], axis=-1)
    for ts in [0.9, 2.4, 4.1, 5.9, 7.6, 9.2]:
        cn = int(0.20 * SR)
        ct = np.arange(cn) / SR
        fb = float(rng.uniform(2500.0, 3900.0))
        fm = fb + 750.0 * np.sin(2 * math.pi * 18.0 * ct) * np.exp(-ct * 5.0)
        place(buf, np.sin(2 * math.pi * np.cumsum(fm) / SR) * (np.sin(math.pi * ct / 0.20) ** 1.4), ts, gain=0.30, pan=float(rng.uniform(-0.75, 0.75)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.32, decay_s=1.2), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_42_山谷溪水潺潺远鸟_10s.wav", out, target_db=-4.5)

    # amb_43: Blizzard Howling Alpine Ridge (10s)
    b_lo, a_lo = butter_low(210.0, 2)
    b_md, a_md = butter_band(340.0, 920.0, 3)
    b_hi, a_hi = butter_band(1900.0, 7800.0, 2)
    g1 = 0.42 + 0.58 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.26 * t)) ** 1.5
    g2 = 0.28 + 0.72 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.36 * t + 1.2)) ** 2.1
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    wl = signal.lfilter(b_lo, a_lo, nl) * 0.58 + signal.lfilter(b_md, a_md, nl) * g1 * 0.88 + signal.lfilter(b_hi, a_hi, nl) * g2 * 0.42
    wr = signal.lfilter(b_lo, a_lo, nr) * 0.58 + signal.lfilter(b_md, a_md, nr) * np.roll(g1, 9000) * 0.88 + signal.lfilter(b_hi, a_hi, nr) * np.roll(g2, 7000) * 0.42
    out = make_loop_crossfade(np.stack([wl, wr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_43_暴风雪呼啸山脊_10s.wav", out, target_db=-4.5)

    # amb_44: Ancient Temple Dawn Wooden Fish, Distant Bell & Breeze (10s)
    b_bw, a_bw = butter_band(240.0, 1600.0, 2)
    sw = 0.55 + 0.45 * np.sin(2 * math.pi * 0.16 * t)
    buf = np.stack([signal.lfilter(b_bw, a_bw, rng.standard_normal(n)) * sw * 0.24, signal.lfilter(b_bw, a_bw, rng.standard_normal(n)) * (1.1 - 0.4 * sw) * 0.24], axis=-1)
    # Serene steady wooden-fish taps (every 1.0s)
    for k in range(11):
        ts = k * 1.0 + 0.25
        cn = int(0.18 * SR)
        ct = np.arange(cn) / SR
        my = (np.sin(2 * math.pi * 680.0 * ct) * np.exp(-ct * 24.0) + 0.4 * np.sin(2 * math.pi * 1470.0 * ct) * np.exp(-ct * 44.0)) * (1.0 - np.exp(-ct * 600.0))
        place(buf, my, ts, gain=0.45, pan=-0.22)
    # Distant resonant temple bronze bell at t=1.6s and t=6.8s
    for ts in (1.6, 6.8):
        bn = int(4.2 * SR)
        bt = np.arange(bn) / SR
        bell = (0.75 * np.sin(2 * math.pi * 146.8 * bt) * np.exp(-bt * 0.65) + 0.4 * np.sin(2 * math.pi * 174.6 * bt) * np.exp(-bt * 0.95) + 0.28 * np.sin(2 * math.pi * 294.0 * bt) * np.exp(-bt * 1.4)) * (1.0 - np.exp(-bt * 120.0))
        place(buf, bell, ts, gain=0.60, pan=0.35)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.46, decay_s=2.0), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_44_古刹清晨木鱼远钟微风_10s.wav", out, target_db=-4.5)

    # amb_45: Futuristic City Rainy Night Distant Hum (10s)
    b_lo, a_lo = butter_low(280.0, 2)
    b_rn, a_rn = butter_band(520.0, 5200.0, 2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    drone = 0.28 * np.sin(2 * math.pi * 60.0 * t) + 0.16 * np.sin(2 * math.pi * 120.0 * t) + 0.10 * np.sin(2 * math.pi * 180.0 * t)
    mod = 0.72 + 0.28 * np.sin(2 * math.pi * 0.19 * t)
    cl = signal.lfilter(b_lo, a_lo, nl) * 0.62 * mod + signal.lfilter(b_rn, a_rn, nl) * 0.28 + drone
    cr = signal.lfilter(b_lo, a_lo, nr) * 0.62 * np.roll(mod, 8000) + signal.lfilter(b_rn, a_rn, nr) * 0.28 + np.roll(drone, 160)
    out = make_loop_crossfade(np.stack([cl, cr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_45_未来城市雨夜远景低噪_10s.wav", out, target_db=-4.5)

    # amb_46: Spaceship Bridge Subtle Radar Pulses & Hum (10s)
    b_sp, a_sp = butter_low(240.0, 3)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    hm = 0.30 * np.sin(2 * math.pi * 55.0 * t) + 0.18 * np.sin(2 * math.pi * 110.0 * t)
    buf = np.stack([signal.lfilter(b_sp, a_sp, nl) * 0.55 + hm, signal.lfilter(b_sp, a_sp, nr) * 0.55 + hm], axis=-1)
    for ts in [0.8, 3.2, 5.6, 8.0, 10.4]:
        pn = int(0.85 * SR)
        pt = np.arange(pn) / SR
        ping = np.sin(2 * math.pi * 1480.0 * pt) * (1.0 - np.exp(-pt * 280.0)) * np.exp(-pt * 3.8)
        place(buf, ping, ts, gain=0.45, pan=0.22 if int(ts) % 2 else -0.22)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.35, decay_s=1.2), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_46_太空飞船舰桥微弱雷达脉冲_10s.wav", out, target_db=-4.5)

    # amb_47: Autumn Night Wind Rustling Rice Waves (10s)
    b_rw, a_rw = butter_band(750.0, 5600.0, 2)
    b_br, a_br = butter_band(180.0, 780.0, 2)
    wave_l = 0.40 + 0.60 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.24 * t)) ** 1.4
    wave_r = 0.40 + 0.60 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.24 * t + 1.3)) ** 1.4
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    rl = signal.lfilter(b_rw, a_rw, nl) * wave_l * 0.48 + signal.lfilter(b_br, a_br, nl) * wave_l * 0.34
    rr = signal.lfilter(b_rw, a_rw, nr) * wave_r * 0.48 + signal.lfilter(b_br, a_br, nr) * wave_r * 0.34
    out = make_loop_crossfade(np.stack([rl, rr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_47_秋夜风吹稻浪沙沙_10s.wav", out, target_db=-4.5)

    # amb_48: Empty Campsite Bonfire Crackling & Night Insects (10s)
    b_fr, a_fr = butter_low(210.0, 2)
    buf = np.stack([signal.lfilter(b_fr, a_fr, rng.standard_normal(n)) * 0.55, signal.lfilter(b_fr, a_fr, rng.standard_normal(n)) * 0.55], axis=-1)
    b_cr, a_cr = butter_band(2400.0, 9200.0, 2)
    for _ in range(145):
        ts = float(rng.uniform(0.02, extra_dur - 0.08))
        cn = int(0.022 * SR)
        ct = np.arange(cn) / SR
        pop = signal.lfilter(b_cr, a_cr, rng.standard_normal(cn)) * np.exp(-ct * 175.0)
        place(buf, pop, ts, gain=float(rng.uniform(0.28, 0.90)), pan=float(rng.uniform(-0.6, 0.6)))
    # Soft distant night crickets
    for idx, (fc, rate, pan) in enumerate([(4320.0, 2.4, -0.68), (4610.0, 2.9, 0.65)]):
        tr = (np.sin(2 * math.pi * 28.0 * t) > 0).astype(np.float64)
        pu = (np.sin(2 * math.pi * rate * t + idx) > 0.38).astype(np.float64)
        env = signal.lfilter(*butter_low(45.0, 2), tr * pu)
        place(buf, np.sin(2 * math.pi * fc * t) * env * 0.14, 0.0, gain=1.0, pan=pan)
    out = make_loop_crossfade(buf, dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_48_篝火晚会无人柴火噼啪虫鸣_10s.wav", out, target_db=-4.5)

    # amb_49: High-Altitude Sea of Clouds Howling Wind (10s)
    b_1, a_1 = butter_band(130.0, 650.0, 2)
    b_2, a_2 = butter_band(600.0, 2400.0, 2)
    f_l = 0.42 + 0.58 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.15 * t)) ** 1.4
    f_r = 0.42 + 0.58 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.15 * t + 1.4)) ** 1.4
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    cl = signal.lfilter(b_1, a_1, nl) * f_l * 0.80 + signal.lfilter(b_2, a_2, nl) * (1.0 - 0.3 * f_l) * 0.36
    cr = signal.lfilter(b_1, a_1, nr) * f_r * 0.80 + signal.lfilter(b_2, a_2, nr) * (1.0 - 0.3 * f_r) * 0.36
    out = make_loop_crossfade(np.stack([cl, cr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_49_高空云海呼啸风声_10s.wav", out, target_db=-4.5)

    # amb_50: Deep-Sea Submarine Sonar & Quiet Hydrostatic Pressure (10s)
    b_dp, a_dp = butter_low(210.0, 3)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    sw = 0.62 + 0.38 * np.sin(2 * math.pi * 0.13 * t)
    buf = np.stack([signal.lfilter(b_dp, a_dp, nl) * sw * 0.72, signal.lfilter(b_dp, a_dp, nr) * np.roll(sw, 9000) * 0.72], axis=-1)
    for ts in (1.2, 6.2):
        pn = int(2.2 * SR)
        pt = np.arange(pn) / SR
        ping = np.sin(2 * math.pi * 1140.0 * pt) * (1.0 - np.exp(-pt * 240.0)) * np.exp(-pt * 2.2)
        place(buf, ping, ts, gain=0.68, pan=0.0)
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.52, decay_s=2.0), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_50_深海潜艇声呐静谧水压_10s.wav", out, target_db=-4.5)
    print("[OK] Generated 10 new seamless 10.0s ambience WAVs (amb_41..amb_50).")


# ==================== 3. 40 CRISP 48kHz STEREO SFX WAVs (sfx_111..sfx_150) ====================


def build_v7_sfx() -> None:
    rng = np.random.default_rng(7099)

    # --- Trailer Braams & Multi-Stage Risers (sfx_111..sfx_118) ---

    # sfx_111: Deep Epic Trailer Braam (2.6s)
    dur = 2.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t * 26.0)) * np.exp(-t * 0.88) * np.clip((dur - t) / 0.18, 0.0, 1.0)
    bl, br = np.zeros(n), np.zeros(n)
    for f0 in (36.71, 55.0, 73.42, 87.31, 146.83):  # D minor braam
        for det, pan in [(-0.008, -0.65), (0.0, 0.0), (0.008, 0.65)]:
            ph = 2 * math.pi * f0 * (1.0 + det) * t
            s = sum((0.75 / (k ** 0.78)) * np.sin(k * ph) for k in range(1, 13))
            bl += s * math.sqrt(0.5 * (1.0 - pan))
            br += s * math.sqrt(0.5 * (1.0 + pan))
    b_l, a_l = butter_low(1550.0, 2)
    bl = np.tanh(signal.lfilter(b_l, a_l, bl) * 0.42) * env
    br = np.tanh(signal.lfilter(b_l, a_l, br) * 0.42) * env
    save_stereo_wav(SFX_DIR / "sfx_111_深沉史诗预告铜管_TrailerBraamDeep.wav", add_stereo_reverb(np.stack([bl, br], axis=-1), wet=0.45, decay_s=2.0))

    # sfx_112: Metallic Distorted Trailer Braam (2.5s)
    dur = 2.5
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t * 32.0)) * np.exp(-t * 0.95) * np.clip((dur - t) / 0.16, 0.0, 1.0)
    ph = 2 * math.pi * 41.20 * t  # E1
    raw = sum((0.8 / (k ** 0.7)) * np.sin(k * ph) for k in range(1, 15))
    fm = np.sin(2 * math.pi * 164.8 * t + 4.5 * np.exp(-t * 1.4) * np.sin(2 * math.pi * 233.1 * t)) * 0.55
    sig_l = np.tanh((raw * 0.35 + fm) * 2.2) * env
    sig_r = np.tanh((raw * 0.35 + np.roll(fm, 65)) * 2.2) * env
    save_stereo_wav(SFX_DIR / "sfx_112_金属撕裂预告低音_TrailerBraamMetal.wav", add_stereo_reverb(np.stack([sig_l, sig_r], axis=-1), wet=0.42, decay_s=1.8))

    # sfx_113: Two-Stage Suspense Riser (3.0s)
    dur = 3.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    # Stage 1 smooth build (0..1.5s), Stage 2 urgent double-slope surge (1.5..3.0s)
    p_s2 = np.maximum(p - 0.5, 0.0) / 0.5
    stage_e = np.where(p < 0.5, (p / 0.5) ** 1.3 * 0.45, 0.45 + 0.55 * (p_s2 ** 1.6)) * np.clip((dur - t) / 0.025, 0.0, 1.0)
    ph = 2 * math.pi * np.cumsum(75.0 * (2.0 ** (3.9 * p))) / SR
    sw = sum((1.0 / k) * np.sin(k * ph) for k in range(1, 7))
    hiss = signal.lfilter(*butter_high(2000.0, 2), rng.standard_normal(n)) * (p ** 2.0) * 0.5
    save_stereo_wav(SFX_DIR / "sfx_113_两段式悬疑情绪拉升_MultiStageRiser_3s.wav", add_stereo_reverb(np.stack([(sw * 0.6 + hiss) * stage_e, (sw * 0.6 - hiss * 0.8) * stage_e], axis=-1), wet=0.25, decay_s=0.8))

    # sfx_114: Urgent Alarm Pitch Riser (2.2s)
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    rate = 4.0 + 18.0 * (p ** 1.5)
    pulse = 0.45 + 0.55 * (np.sin(2 * math.pi * np.cumsum(rate) / SR) > 0).astype(np.float64)
    f_al = 420.0 * (2.0 ** (1.8 * p))
    al = np.sin(2 * math.pi * np.cumsum(f_al) / SR) * pulse * (0.25 + 0.75 * p) * np.clip((dur - t) / 0.02, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_114_急促高频警报拉升_AlarmPitchRiser_2s.wav", add_stereo_reverb(np.stack([al, al * 0.95], axis=-1), wet=0.20, decay_s=0.5))

    # sfx_115: Epic Orchestral String Swell (2.6s)
    dur = 2.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = ((t / dur) ** 1.8) * np.clip((dur - t) / 0.08, 0.0, 1.0)
    pad = synth_warm_pad([48, 55, 60, 64, 67, 72], dur)
    save_stereo_wav(SFX_DIR / "sfx_115_史诗弦乐齐奏渐强_EpicStringSwell.wav", add_stereo_reverb(pad * env[:, None], wet=0.45, decay_s=1.4))

    # sfx_116: Reverse Bass Suck Impact (1.6s)
    dur = 1.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    env = (p ** 2.4) * np.clip((dur - t) / 0.015, 0.0, 1.0)
    ph = 2 * math.pi * np.cumsum(38.0 + 120.0 * (p ** 2.2)) / SR
    rev_n = signal.lfilter(*butter_band(180.0, 3200.0, 2), rng.standard_normal(n)) * 0.65
    sig = (np.sin(ph) * 0.9 + rev_n) * env
    save_stereo_wav(SFX_DIR / "sfx_116_反向低音吸气冲击_ReverseBassSuck.wav", np.stack([sig, np.roll(sig, 60)], axis=-1))

    # sfx_117: Sci-Fi Warp Drive Riser (2.4s)
    dur = 2.4
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    f_w = 90.0 * (2.0 ** (4.4 * p))
    ph = 2 * math.pi * np.cumsum(f_w) / SR
    lfo = 0.65 + 0.35 * np.sin(2 * math.pi * np.cumsum(8.0 + 42.0 * p) / SR)
    sig = (0.65 * np.sin(ph) + 0.35 * np.sin(1.5 * ph)) * lfo * (p ** 1.4) * np.clip((dur - t) / 0.025, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_117_科幻超空间跃迁拉升_WarpDriveRiser.wav", add_stereo_reverb(np.stack([sig, np.roll(sig, 120)], axis=-1), wet=0.28, decay_s=0.8))

    # sfx_118: Dark Horror Metal Scrape Riser (2.2s)
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    env = (0.18 + 0.82 * (p ** 1.5)) * np.clip((dur - t) / 0.03, 0.0, 1.0)
    fm1 = np.sin(2 * math.pi * np.cumsum(320.0 + 780.0 * p) / SR + 4.0 * np.sin(2 * math.pi * 490.0 * t))
    fm2 = np.sin(2 * math.pi * np.cumsum(515.0 + 1140.0 * p) / SR + 3.5 * np.sin(2 * math.pi * 760.0 * t))
    save_stereo_wav(SFX_DIR / "sfx_118_黑暗恐怖金属刮擦拉升_DarkScrapeRiser.wav", add_stereo_reverb(np.stack([(fm1 + 0.6 * fm2) * env, (fm2 + 0.6 * fm1) * env], axis=-1), wet=0.36, decay_s=1.0))

    # --- Heavy Cinematic Hits & Bass Drops (sfx_119..sfx_124) ---

    # sfx_119: Titan Stomp Sub-Bass Hit (2.0s)
    dur = 2.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    stomp = np.tanh(np.sin(2 * math.pi * np.cumsum(28.0 + 98.0 * np.exp(-t * 11.0)) / SR) * 1.7) * np.exp(-t * 1.6)
    gravel = signal.lfilter(*butter_low(260.0, 2), rng.standard_normal(n)) * np.exp(-t * 2.2) * 0.7
    save_stereo_wav(SFX_DIR / "sfx_119_巨兽践踏次低音重击_TitanStompHit.wav", add_stereo_reverb(np.stack([stomp + gravel, stomp + gravel * 0.94], axis=-1), wet=0.34, decay_s=1.4))

    # sfx_120: Heavy 808 Drop (1.8s)
    dur = 1.8
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * math.pi * np.cumsum(27.0 + 82.0 * np.exp(-t * 2.6)) / SR
    sub = np.tanh((np.sin(ph) + 0.28 * np.sin(2 * ph)) * 1.7) * (1.0 - np.exp(-t * 300.0)) * np.exp(-t * 1.5)
    save_stereo_wav(SFX_DIR / "sfx_120_极速808低频骤降_Heavy808Drop.wav", np.stack([sub, sub], axis=-1))

    # sfx_121: Steel Slam Boom (2.0s)
    dur = 2.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * math.pi * (90.0 * np.exp(-t * 7.5) + 34.0) * t) * np.exp(-t * 2.0)
    steel = sum(np.sin(2 * math.pi * f * t + 3.2 * np.exp(-t * 7.0) * np.sin(2 * math.pi * f * 1.43 * t)) * np.exp(-t * (2.2 + 0.7 * i)) for i, f in enumerate([330.0, 618.0, 1085.0, 1790.0])) * 0.5
    save_stereo_wav(SFX_DIR / "sfx_121_钢铁撞击低音震撼_SteelSlamBoom.wav", add_stereo_reverb(np.stack([sub + steel, sub + steel * 0.93], axis=-1), wet=0.40, decay_s=1.5))

    # sfx_122: Punchy Thud Beat Hit (0.65s)
    dur = 0.65
    n = int(dur * SR)
    t = np.arange(n) / SR
    thud = synth_kick(0.45, 168.0, 44.0)
    slap = signal.lfilter(*butter_band(500.0, 3200.0, 2), rng.standard_normal(int(0.12 * SR))) * np.exp(-np.arange(int(0.12 * SR)) / SR * 55.0)
    buf = np.zeros((n, 2))
    place(buf, thud, 0.015, gain=1.05)
    place(buf, slap, 0.015, gain=0.75)
    save_stereo_wav(SFX_DIR / "sfx_122_干脆重拳闷击卡点_PunchyThudHit.wav", add_stereo_reverb(buf, wet=0.18, decay_s=0.45))

    # sfx_123: Abyssal Suspense Stinger (2.4s)
    dur = 2.4
    n = int(dur * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * math.pi * (62.0 * np.exp(-t * 3.0) + 32.0) * t) * np.exp(-t * 1.2)
    eerie = (np.sin(2 * math.pi * 233.1 * t) + 0.8 * np.sin(2 * math.pi * 246.9 * t)) * np.exp(-t * 1.6) * 0.45
    save_stereo_wav(SFX_DIR / "sfx_123_深渊回响悬念定音_AbyssalStinger.wav", add_stereo_reverb(np.stack([sub + eerie, sub + eerie * 0.92], axis=-1), wet=0.48, decay_s=1.8))

    # sfx_124: Cinema Drop Boom (1.9s)
    dur = 1.9
    n = int(dur * SR)
    t = np.arange(n) / SR
    bm = np.tanh(np.sin(2 * math.pi * np.cumsum(30.0 + 105.0 * np.exp(-t * 10.0)) / SR) * 1.5) * np.exp(-t * 1.8)
    save_stereo_wav(SFX_DIR / "sfx_124_电影转场重低音落地_CinemaDropBoom.wav", add_stereo_reverb(np.stack([bm, bm * 0.96], axis=-1), wet=0.35, decay_s=1.3))

    # --- Rapid Whip / Air / Fire / Water Whooshes (sfx_125..sfx_130) ---

    # sfx_125: Whip Pan Whoosh (0.55s)
    dur = 0.55
    n = int(dur * SR)
    t = np.arange(n) / SR
    wh = signal.lfilter(*butter_band(420.0, 5400.0, 2), rng.standard_normal(n)) * (np.sin(math.pi * t / dur) ** 1.8)
    crk = np.sin(2 * math.pi * np.cumsum(360.0 + 1400.0 * np.exp(-((t - 0.27) / 0.08) ** 2)) / SR) * np.exp(-((t - 0.27) / 0.09) ** 2) * 0.35
    pan = np.linspace(-0.95, 0.95, n)
    save_stereo_wav(SFX_DIR / "sfx_125_极速甩镜鞭响转场_WhipPanWhoosh.wav", np.stack([(wh + crk) * np.sqrt(0.5 * (1.0 - pan)), (wh + crk) * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_126: Deep Air Whoosh (0.90s)
    dur = 0.90
    n = int(dur * SR)
    t = np.arange(n) / SR
    w = signal.lfilter(*butter_band(150.0, 1450.0, 2), rng.standard_normal(n)) * (np.sin(math.pi * t / dur) ** 1.6)
    pan = np.linspace(-0.82, 0.82, n)
    save_stereo_wav(SFX_DIR / "sfx_126_重低音空气疾风掠过_DeepAirWhoosh.wav", np.stack([w * np.sqrt(0.5 * (1.0 - pan)), w * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_127: Fireball Whoosh (1.10s)
    dur = 1.10
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    env = (np.sin(math.pi * t / dur) ** 1.3) * (0.76 + 0.24 * np.sin(2 * math.pi * 13.0 * t))
    fl = (signal.lfilter(*butter_low(310.0, 2), nl) * 1.5 + signal.lfilter(*butter_band(300.0, 3400.0, 2), nl) * 0.95) * env
    fr = (signal.lfilter(*butter_low(310.0, 2), nr) * 1.5 + signal.lfilter(*butter_band(300.0, 3400.0, 2), nr) * 0.95) * env
    pan = np.linspace(-0.85, 0.85, n)
    save_stereo_wav(SFX_DIR / "sfx_127_烈焰流星呼啸划过_FireballWhoosh.wav", np.stack([fl * np.sqrt(0.5 * (1.0 - pan)), fr * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_128: Water Wave Whoosh (1.00s)
    dur = 1.00
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    env = np.sin(math.pi * t / dur) ** 1.3
    wl = (signal.lfilter(*butter_band(260.0, 1500.0, 2), nl) * 0.85 + signal.lfilter(*butter_band(1500.0, 6200.0, 2), nl) * 0.95) * env
    wr = (signal.lfilter(*butter_band(260.0, 1500.0, 2), nr) * 0.85 + signal.lfilter(*butter_band(1500.0, 6200.0, 2), nr) * 0.95) * env
    pan = np.linspace(0.85, -0.85, n)
    save_stereo_wav(SFX_DIR / "sfx_128_清澈水浪急速扫过_WaterWaveWhoosh.wav", np.stack([wl * np.sqrt(0.5 * (1.0 - pan)), wr * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_129: Stereo Cross Whoosh (0.85s)
    dur = 0.85
    n = int(dur * SR)
    t = np.arange(n) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    e1 = np.exp(-((t - 0.34) / 0.14) ** 2)
    e2 = np.exp(-((t - 0.50) / 0.14) ** 2)
    s1 = signal.lfilter(*butter_band(340.0, 3200.0, 2), nl) * e1
    s2 = signal.lfilter(*butter_band(750.0, 5600.0, 2), nr) * e2
    p1 = np.linspace(-0.9, 0.9, n)
    p2 = np.linspace(0.9, -0.9, n)
    l_ch = s1 * np.sqrt(0.5 * (1.0 - p1)) + s2 * np.sqrt(0.5 * (1.0 - p2))
    r_ch = s1 * np.sqrt(0.5 * (1.0 + p1)) + s2 * np.sqrt(0.5 * (1.0 + p2))
    save_stereo_wav(SFX_DIR / "sfx_129_双层交叉立体声挥风_StereoCrossWhoosh.wav", np.stack([l_ch, r_ch], axis=-1))

    # sfx_130: Short Cut Swoosh (0.42s)
    dur = 0.42
    n = int(dur * SR)
    t = np.arange(n) / SR
    sw = signal.lfilter(*butter_band(650.0, 5200.0, 2), rng.standard_normal(n)) * (np.sin(math.pi * t / dur) ** 1.5)
    pan = np.linspace(-0.75, 0.75, n)
    save_stereo_wav(SFX_DIR / "sfx_130_短促切镜清脆滑风_ShortCutSwoosh.wav", np.stack([sw * np.sqrt(0.5 * (1.0 - pan)), sw * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # --- Mechanical Camera / Film / Typewriter Foley (sfx_131..sfx_135) ---

    # sfx_131: Vintage DSLR Shutter Snap (0.45s)
    dur = 0.45
    n = int(dur * SR)
    t = np.arange(n) / SR
    b_sh, a_sh = butter_band(950.0, 7400.0, 2)
    c1 = rng.standard_normal(n) * np.exp(-((t - 0.03) / 0.007) ** 2)
    c2 = rng.standard_normal(n) * np.exp(-((t - 0.11) / 0.010) ** 2) * 0.88
    clk = signal.lfilter(b_sh, a_sh, c1 + c2) * 1.8 + np.sin(2 * math.pi * 310.0 * t) * np.exp(-t * 48.0) * 0.42
    save_stereo_wav(SFX_DIR / "sfx_131_复古单反清脆快门_VintageShutterSnap.wav", np.stack([clk, clk * 0.95], axis=-1))

    # sfx_132: Vintage Typewriter Carriage Bell Return (1.15s)
    dur = 1.15
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    # Crisp carriage bell ding + zipping ratchet return
    bn = int(0.65 * SR)
    bt = np.arange(bn) / SR
    bell = (np.sin(2 * math.pi * 2480.0 * bt) * np.exp(-bt * 6.5) + 0.4 * np.sin(2 * math.pi * 4980.0 * bt) * np.exp(-bt * 12.0)) * (1.0 - np.exp(-bt * 500.0))
    place(buf, bell, 0.02, gain=0.90, pan=0.20)
    b_r, a_r = butter_band(1500.0, 6800.0, 2)
    for k in range(11):
        ts = 0.24 + k * 0.048
        cn = int(0.024 * SR)
        ct = np.arange(cn) / SR
        rat = signal.lfilter(b_r, a_r, rng.standard_normal(cn)) * np.exp(-ct * 180.0)
        place(buf, rat, ts, gain=0.65, pan=0.45 - k * 0.09)
    place(buf, synth_woodblock(0.06, 480.0), 0.80, gain=0.95, pan=-0.35)
    save_stereo_wav(SFX_DIR / "sfx_132_老式打字机回车叮响_TypewriterBellReturn.wav", buf)

    # sfx_133: Film Reel Winding Chatter (1.40s)
    dur = 1.40
    n = int(dur * SR)
    t = np.arange(n) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    b_fl, a_fl = butter_band(1100.0, 5800.0, 2)
    t_cur = 0.02
    idx = 0
    while t_cur < 1.32:
        cn = int(0.018 * SR)
        ct = np.arange(cn) / SR
        place(buf, signal.lfilter(b_fl, a_fl, rng.standard_normal(cn)) * np.exp(-ct * 220.0), t_cur, gain=0.80, pan=-0.14 if idx % 2 else 0.14)
        t_cur += 1.0 / 28.0
        idx += 1
    buf += (0.14 * np.sin(2 * math.pi * 130.0 * t))[:, None]
    save_stereo_wav(SFX_DIR / "sfx_133_电影胶片卷轴过片声_FilmReelWind.wav", buf)

    # sfx_134: Clockwork Precision Gear Clicks (0.95s)
    dur = 0.95
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for k in range(8):
        ts = 0.03 + k * 0.105
        place(buf, synth_woodblock(0.045, 1650.0 + (k % 2) * 280.0), ts, gain=0.88, pan=-0.22 + (k / 7.0) * 0.44)
    save_stereo_wav(SFX_DIR / "sfx_134_机械齿轮精密咬合_ClockworkGearClick.wav", add_stereo_reverb(buf, wet=0.20, decay_s=0.4))

    # sfx_135: Metal Toggle Switch Flip (0.35s)
    dur = 0.35
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_sw, a_sw = butter_band(1800.0, 9200.0, 2)
    for ts, f in [(0.02, 2200.0), (0.075, 3100.0)]:
        cn = int(0.05 * SR)
        ct = np.arange(cn) / SR
        sw = signal.lfilter(b_sw, a_sw, rng.standard_normal(cn)) * np.exp(-ct * 115.0) + np.sin(2 * math.pi * f * ct) * np.exp(-ct * 85.0) * 0.65
        place(buf, sw, ts, gain=0.95)
    save_stereo_wav(SFX_DIR / "sfx_135_老式开关金属拨动_MetalSwitchFlip.wav", buf)

    # --- Clean UI Chimes / Clicks / Swipes / Pops (sfx_136..sfx_141) ---

    # sfx_136: Glass Tap Click (0.28s)
    dur = 0.28
    n = int(dur * SR)
    t = np.arange(n) / SR
    tap = (np.sin(2 * math.pi * 1980.0 * t) * np.exp(-t * 28.0) + 0.45 * np.sin(2 * math.pi * 3960.0 * t) * np.exp(-t * 48.0)) * (1.0 - np.exp(-t * 600.0))
    save_stereo_wav(SFX_DIR / "sfx_136_玻璃质感轻点确认_GlassTapClick.wav", np.stack([tap, tap], axis=-1))

    # sfx_137: Triple Bubble Pop Bounce (0.65s)
    dur = 0.65
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f0, pan in [(0.02, 340.0, -0.30), (0.16, 460.0, 0.0), (0.31, 610.0, 0.30)]:
        cn = int(0.22 * SR)
        ct = np.arange(cn) / SR
        ph = 2 * math.pi * np.cumsum(f0 + 780.0 * (1.0 - np.exp(-ct * 44.0))) / SR
        place(buf, np.sin(ph) * (1.0 - np.exp(-ct * 350.0)) * np.exp(-ct * 22.0), ts, gain=0.90, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_137_活力气泡三连弹跳_TripleBubblePop.wav", buf)

    # sfx_138: Card Swipe Out (0.38s)
    dur = 0.38
    n = int(dur * SR)
    t = np.arange(n) / SR
    sw = signal.lfilter(*butter_band(750.0, 5600.0, 2), rng.standard_normal(n)) * (np.sin(math.pi * t / dur) ** 1.4)
    pan = np.linspace(-0.85, 0.85, n)
    save_stereo_wav(SFX_DIR / "sfx_138_轻盈卡片滑出提示_CardSwipeOut.wav", np.stack([sw * np.sqrt(0.5 * (1.0 - pan)), sw * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_139: Clean Done Chime (0.95s)
    dur = 0.95
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f, pan in [(0.02, 880.0, -0.22), (0.12, 1108.7, 0.0), (0.22, 1318.5, 0.22), (0.32, 1760.0, 0.0)]:
        cn = int(0.55 * SR)
        ct = np.arange(cn) / SR
        place(buf, (np.sin(2 * math.pi * f * ct) + 0.3 * np.sin(4 * math.pi * f * ct)) * np.exp(-ct * 5.2) * (1.0 - np.exp(-ct * 400.0)), ts, gain=0.68, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_139_清新和弦完成提示_CleanDoneChime.wav", add_stereo_reverb(buf, wet=0.25, decay_s=0.6))

    # sfx_140: Soft Menu Tick (0.26s)
    dur = 0.26
    n = int(dur * SR)
    t = np.arange(n) / SR
    tk = (np.sin(2 * math.pi * 1240.0 * t) * np.exp(-t * 32.0) + 0.35 * np.sin(2 * math.pi * 2480.0 * t) * np.exp(-t * 54.0)) * (1.0 - np.exp(-t * 600.0))
    save_stereo_wav(SFX_DIR / "sfx_140_轻柔滴答菜单切换_SoftMenuTick.wav", np.stack([tk, tk], axis=-1))

    # sfx_141: Sparkle Accent Ding (0.85s)
    dur = 0.85
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f, pan in [(0.02, 2093.0, -0.15), (0.09, 3136.0, 0.25), (0.17, 4186.0, -0.25)]:
        cn = int(0.62 * SR)
        ct = np.arange(cn) / SR
        place(buf, (np.sin(2 * math.pi * f * ct) + 0.3 * np.sin(4 * math.pi * f * ct)) * np.exp(-ct * 4.8) * (1.0 - np.exp(-ct * 420.0)), ts, gain=0.72, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_141_晶莹亮点星光提示_SparkleAccentDing.wav", add_stereo_reverb(buf, wet=0.30, decay_s=0.65))

    # --- Ancient Blade / Bell / Drum Impacts (sfx_142..sfx_145) ---

    # sfx_142: Sword Slash Through Air (0.85s)
    dur = 0.85
    n = int(dur * SR)
    t = np.arange(n) / SR
    sw = signal.lfilter(*butter_band(620.0, 6800.0, 2), rng.standard_normal(n)) * np.exp(-((t - 0.28) / 0.10) ** 2) * 1.25
    edge = np.sin(2 * math.pi * np.cumsum(1850.0 * np.exp(-t * 3.0) + 640.0) / SR) * np.exp(-((t - 0.30) / 0.12) ** 2) * 0.45
    pan = np.linspace(-0.88, 0.88, n)
    save_stereo_wav(SFX_DIR / "sfx_142_青锋宝剑凌厉挥斩_SwordSlashAir.wav", np.stack([(sw + edge) * np.sqrt(0.5 * (1.0 - pan)), (sw + edge) * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_143: Dual Blade Clash Sparks (1.30s)
    dur = 1.30
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_cl, a_cl = butter_band(2400.0, 11200.0, 2)
    for ts, g, pan in [(0.02, 1.0, -0.25), (0.26, 0.88, 0.25)]:
        cn = int(0.95 * SR)
        ct = np.arange(cn) / SR
        hit = signal.lfilter(b_cl, a_cl, rng.standard_normal(cn)) * np.exp(-ct * 34.0)
        ring = sum((0.5 / (i + 1)) * np.sin(2 * math.pi * f * ct) * np.exp(-ct * (2.6 + i * 0.9)) for i, f in enumerate([2140.0, 3490.0, 5260.0]))
        place(buf, hit + ring, ts, gain=g, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_143_双剑拼杀火星四溅_DualBladeClash.wav", add_stereo_reverb(buf, wet=0.28, decay_s=0.9))

    # sfx_144: Ancient Bronze Bianzhong Chime Bell (2.20s)
    dur = 2.20
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = 392.0  # G4 ancient bronze chime bell
    bz_l = (np.sin(2 * math.pi * f0 * t) * np.exp(-t * 1.4) + 0.48 * np.sin(2 * math.pi * f0 * 2.02 * t) * np.exp(-t * 2.8) + 0.25 * np.sin(2 * math.pi * f0 * 3.18 * t) * np.exp(-t * 4.5)) * (1.0 - np.exp(-t * 420.0))
    bz_r = (np.sin(2 * math.pi * (f0 * 1.0015) * t) * np.exp(-t * 1.4) + 0.48 * np.sin(2 * math.pi * f0 * 2.02 * t) * np.exp(-t * 2.8) + 0.25 * np.sin(2 * math.pi * f0 * 3.18 * t) * np.exp(-t * 4.5)) * (1.0 - np.exp(-t * 420.0))
    save_stereo_wav(SFX_DIR / "sfx_144_青铜古编钟雅乐单击_BronzeBianzhongBell.wav", add_stereo_reverb(np.stack([bz_l, bz_r], axis=-1), wet=0.40, decay_s=1.5))

    # sfx_145: War Drum Triple Hit (1.85s)
    dur = 1.85
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, g, f0 in [(0.03, 0.85, 118.0), (0.34, 0.90, 112.0), (0.68, 1.15, 102.0)]:
        place(buf, synth_kick(0.75, f0, 34.0), ts, gain=g)
    save_stereo_wav(SFX_DIR / "sfx_145_千军万马战鼓三连击_WarDrumTripleHit.wav", add_stereo_reverb(buf, wet=0.40, decay_s=1.4))

    # --- Sci-Fi Warp / Glitch / Hologram Sweeps (sfx_146..sfx_150) ---

    # sfx_146: Hyper-Warp Light-Speed Jump (1.60s)
    dur = 1.60
    n = int(dur * SR)
    t = np.arange(n) / SR
    t_j = 0.65
    p_u = np.clip(t / t_j, 0.0, 1.0)
    up = np.sin(2 * math.pi * np.cumsum(140.0 * (2.0 ** (3.8 * p_u))) / SR) * (p_u ** 1.4) * (t < t_j)
    td = np.maximum(t - t_j, 0.0)
    dn = np.tanh(np.sin(2 * math.pi * np.cumsum(36.0 + 2400.0 * np.exp(-td * 9.5)) / SR) * 1.7) * np.exp(-td * 2.8) * (t >= t_j)
    save_stereo_wav(SFX_DIR / "sfx_146_超空间跃迁光速爆发_HyperWarpJump.wav", add_stereo_reverb(np.stack([up * 0.8 + dn, up * 0.8 + np.roll(dn, 70)], axis=-1), wet=0.30, decay_s=0.9))

    # sfx_147: Digital Signal Glitch Tear (0.70s)
    dur = 0.70
    n = int(dur * SR)
    t = np.arange(n) / SR
    step_f = np.repeat(rng.choice([150, 380, 790, 1650, 3100, 4800], size=26), n // 26 + 1)[:n]
    raw = np.sign(np.sin(2 * math.pi * np.cumsum(step_f) / SR)) * 0.55 + rng.standard_normal(n) * 0.35
    cr = np.round(raw * 5.0) / 5.0
    stut = np.repeat(rng.choice([0.1, 1.0, 1.0, 0.5], size=20), n // 20 + 1)[:n]
    env = np.clip(t / 0.01, 0.0, 1.0) * np.clip((dur - t) / 0.025, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_147_数字信号撕裂故障_DigitalGlitchTear.wav", np.stack([cr * stut * env, np.roll(cr, 210) * stut * env], axis=-1))

    # sfx_148: Hologram Shield Pulse Deploy (1.35s)
    dur = 1.35
    n = int(dur * SR)
    t = np.arange(n) / SR
    f1 = 160.0 + 780.0 * (1.0 - np.exp(-t * 6.0))
    f2 = 240.0 + 1170.0 * (1.0 - np.exp(-t * 5.5))
    sh = (0.6 * np.sin(2 * math.pi * np.cumsum(f1) / SR) + 0.4 * np.sin(2 * math.pi * np.cumsum(f2) / SR)) * (0.75 + 0.25 * np.sin(2 * math.pi * 26.0 * t))
    env = (1.0 - np.exp(-t * 70.0)) * np.exp(-t * 2.2)
    save_stereo_wav(SFX_DIR / "sfx_148_全息护盾展开脉冲_HoloShieldPulse.wav", add_stereo_reverb(np.stack([sh * env, np.roll(sh, 100) * env], axis=-1), wet=0.30, decay_s=0.8))

    # sfx_149: Quantum Scan Beam Sweep (1.25s)
    dur = 1.25
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    f_q = 640.0 + 1480.0 * np.sin(math.pi * p)
    q = (0.70 * np.sin(2 * math.pi * np.cumsum(f_q) / SR) + 0.30 * np.sin(2 * math.pi * np.cumsum(f_q * 1.5) / SR)) * (0.72 + 0.28 * np.sin(2 * math.pi * 44.0 * t)) * (np.sin(math.pi * p) ** 0.75)
    pan = np.linspace(-0.85, 0.85, n)
    save_stereo_wav(SFX_DIR / "sfx_149_量子扫描光束横扫_QuantumScanSweep.wav", np.stack([q * np.sqrt(0.5 * (1.0 - pan)), q * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_150: Sci-Fi Spaceship Low Flyby Whoosh (1.65s)
    dur = 1.65
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    f_dop = 115.0 / (1.0 + 0.42 * np.tanh((t - 0.82) * 5.2))
    ph = 2 * math.pi * np.cumsum(f_dop) / SR
    eng = (0.7 * np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.28 * np.sin(3 * ph)) + signal.lfilter(*butter_band(180.0, 2400.0, 2), rng.standard_normal(n)) * 0.45
    env = np.sin(math.pi * p) ** 1.4
    pan = np.linspace(-0.92, 0.92, n)
    save_stereo_wav(SFX_DIR / "sfx_150_科幻飞船低频掠过_SciFiFlybyWhoosh.wav", np.stack([eng * env * np.sqrt(0.5 * (1.0 - pan)), eng * env * np.sqrt(0.5 * (1.0 + pan))], axis=-1))
    print("[OK] Generated 40 new crisp 48kHz stereo SFX WAVs (sfx_111..sfx_150).")


# ==================== SELF-VERIFICATION SUITE ====================


def self_verify() -> None:
    errors: list[str] = []

    expected_bgms = [
        ("bgm_45_敦煌大漠胡琴琵琶史诗_96bpm_18s", 18.0),
        ("bgm_46_极简极光氛围合成_68bpm_20s", 20.0),
        ("bgm_47_高能电竞Trap节拍_140bpm_16s", 16.0),
        ("bgm_48_复古港风电音怀旧_114bpm_16s", 16.0),
        ("bgm_49_悬疑心跳钟摆渐强_100bpm_18s", 18.0),
        ("bgm_50_温暖竖琴摇篮治愈_66bpm_20s", 20.0),
        ("bgm_51_商务访谈轻快钢琴_112bpm_16s", 16.0),
        ("bgm_52_热带海岛轻松尤克里里_108bpm_16s", 16.0),
        ("bgm_53_哥特暗黑管风琴大提琴_86bpm_18s", 18.0),
        ("bgm_54_未来科技极速Arp脉冲_134bpm_16s", 16.0),
        ("bgm_55_清新田园长笛弦乐_94bpm_18s", 18.0),
        ("bgm_56_宏大电影终章交响凯旋_102bpm_20s", 20.0),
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

    amb_files = sorted(p for p in AMB_DIR.glob("amb_*.wav") if int(p.name.split("_")[1]) >= 41)
    if len(amb_files) != 10:
        errors.append(f"Expected 10 new AMB (amb_41..amb_50), found {len(amb_files)}")
    for p in amb_files:
        with wave.open(str(p), "rb") as wf:
            dur = wf.getnframes() / wf.getframerate()
            if wf.getnchannels() != 2 or wf.getframerate() != 48000 or abs(dur - 10.0) > 0.05:
                errors.append(f"AMB format/dur mismatch {p.name}: ch={wf.getnchannels()}, sr={wf.getframerate()}, dur={dur:.2f}")
            s = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
            rms = float(np.sqrt(np.mean(s * s)))
            if not np.isfinite(rms) or rms <= 0.03:
                errors.append(f"AMB low RMS {p.name}: {rms:.5f}")

    sfx_files = sorted(p for p in SFX_DIR.glob("sfx_*.wav") if int(p.name.split("_")[1]) >= 111)
    if len(sfx_files) != 40:
        errors.append(f"Expected 40 new SFX (sfx_111..sfx_150), found {len(sfx_files)}")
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
        print(f"[FAIL] V7 Round 5 audio self-verification found {len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("[PASS] ALL V7 Round 5 audio SELF-CHECKS PASSED (bgm_45..56 WAV+MP3, amb_41..50, sfx_111..150; all RMS > 0.03)!")


def main() -> None:
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    AMB_DIR.mkdir(parents=True, exist_ok=True)
    SFX_DIR.mkdir(parents=True, exist_ok=True)

    build_v7_bgms()
    build_v7_ambience()
    build_v7_sfx()
    self_verify()


if __name__ == "__main__":
    main()
