#!/usr/bin/env python3
"""Build V4 Round 2 universal non-vocal audio pack:
- 6 loopable stereo instrumental BGMs (bgm_17..bgm_22, 48kHz WAV + 192k MP3)
- 6 seamless 10s 48kHz stereo natural ambience WAVs (amb_15..amb_20)
- 16 48kHz stereo universal SFX WAVs (sfx_35..sfx_50)

Strictly ZERO human vocals/speech. Does not modify any earlier files.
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
    synth_bowed_string,
    synth_shimmer_pad,
    synth_woodblock,
    wav_to_mp3_v3,
)

BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"
AMB_DIR = ROOT / "02_audio_音频素材" / "ambience_自然环境底噪"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"


# ==================== SPECIALIZED INSTRUMENT SYNTHS ====================


def synth_marimba(midi: float, dur: float = 0.55) -> np.ndarray:
    """Warm wooden rosewood marimba bar with characteristic 4th harmonic overtone."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    body = (
        1.0 * np.sin(2.0 * math.pi * f * t) * np.exp(-t * 6.8)
        + 0.32 * np.sin(2.0 * math.pi * (f * 3.98) * t) * np.exp(-t * 24.0)
        + 0.10 * np.sin(2.0 * math.pi * (f * 9.2) * t) * np.exp(-t * 65.0)
    )
    mallet = np.sin(2.0 * math.pi * (f * 2.0) * t) * np.exp(-t * 90.0) * 0.18
    env = 1.0 - np.exp(-t * 500.0)
    return (body + mallet) * env * 0.58


def synth_guqin_note(midi: float, dur: float, slide_semitones: float = 0.0, harmonic: bool = False) -> np.ndarray:
    """Deep meditative Chinese Guqin silk-string tone with optional subtle pitch slide or fanyin harmonic."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f0 = midi_to_hz(midi)
    if harmonic:
        # Pure crystalline fanyin harmonic overtone
        f = f0 * 2.0
        sig = (
            0.85 * np.sin(2.0 * math.pi * f * t) * np.exp(-t * 1.4)
            + 0.20 * np.sin(4.0 * math.pi * f * t) * np.exp(-t * 3.2)
        )
        return sig * (1.0 - np.exp(-t * 280.0)) * 0.42
    # Expressive pitch glide (chuo / zhu slide)
    f_start = midi_to_hz(midi - slide_semitones)
    freq = f0 + (f_start - f0) * np.exp(-t * 8.5)
    vib = 1.0 + 0.004 * np.sin(2.0 * math.pi * 4.2 * t) * np.clip((t - 0.25) / 0.5, 0.0, 1.0)
    ph = 2.0 * math.pi * np.cumsum(freq * vib) / SR
    sig = (
        0.65 * np.sin(ph) * np.exp(-t * 1.1)
        + 0.32 * np.sin(2.0 * ph) * np.exp(-t * 1.9)
        + 0.16 * np.sin(3.0 * ph) * np.exp(-t * 3.1)
        + 0.08 * np.sin(4.0 * ph) * np.exp(-t * 4.8)
    )
    b_w, a_w = butter_low(2400.0, order=2)
    sig = signal.lfilter(b_w, a_w, sig)
    env = (1.0 - np.exp(-t * 180.0)) * np.clip((dur - t) / 0.12, 0.0, 1.0)
    return sig * env * 0.56


def synth_upright_pizz(midi: float, dur: float = 0.55) -> np.ndarray:
    """Warm noir detective upright double-bass pizzicato pluck."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    # Slight pluck pitch sag on attack
    freq = f * (1.0 + 0.025 * np.exp(-t * 38.0))
    ph = 2.0 * math.pi * np.cumsum(freq) / SR
    sig = (
        0.82 * np.sin(ph) * np.exp(-t * 3.4)
        + 0.42 * np.sin(2.0 * ph) * np.exp(-t * 6.5)
        + 0.18 * np.sin(3.0 * ph) * np.exp(-t * 12.0)
    )
    finger = np.sin(2.0 * math.pi * 420.0 * t) * np.exp(-t * 80.0) * 0.15
    env = (1.0 - np.exp(-t * 260.0)) * np.clip((dur - t) / 0.04, 0.0, 1.0)
    return (sig + finger) * env * 0.72


def synth_conga(dur: float = 0.22, f0: float = 210.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = f0 * (0.78 + 0.35 * np.exp(-t * 26.0))
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 14.0) + 0.25 * np.sin(1.6 * ph) * np.exp(-t * 32.0)
    return body * (1.0 - np.exp(-t * 450.0)) * 0.62


# ==================== 1. 6 LOOPABLE STEREO BGMs (bgm_17..bgm_22) ====================


def build_v4_bgms() -> None:
    # BGM 17: Epic Snow Mountain Orchestral Brass & Strings (92 BPM, 18s)
    bpm, dur = 92.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.6) * SR), 2), dtype=np.float64)
    # Majestic C minor -> Ab -> Eb -> Bb heroic orchestral progression
    prog = [
        ([48, 55, 60, 63], 36, [(0.0, 67, 2.0), (2.0, 72, 2.0)]),
        ([44, 51, 56, 60], 32, [(0.0, 70, 1.5), (1.5, 68, 0.5), (2.0, 67, 2.0)]),
        ([51, 58, 63, 67], 39, [(0.0, 70, 2.0), (2.0, 75, 2.0)]),
        ([46, 53, 58, 62], 34, [(0.0, 74, 1.5), (1.5, 72, 0.5), (2.0, 70, 2.0)]),
    ]
    for bar in range(7):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        ch, root, horns = prog[bar % 4]
        place(buf, synth_warm_pad(ch, 4.3 * beat), t0, gain=0.50)
        place(buf, synth_epic_brass(ch[:3], 4.1 * beat), t0, gain=0.58)
        # Soaring French horn / brass melody
        for off, hm, hdur in horns:
            place(buf, synth_epic_brass([hm, hm - 12], hdur * beat), t0 + off * beat, gain=0.54)
        # Deep cinematic orchestral bass & timpani pulse
        place(buf, synth_saw_bass(root, 3.8 * beat, cutoff_hz=280.0), t0, gain=0.48)
        for tb, tg in [(0.0, 0.90), (2.0, 0.65), (3.0, 0.72), (3.5, 0.55)]:
            place(buf, synth_kick(0.55, 98.0, 34.0), t0 + tb * beat, gain=tg)
        # Sweeping orchestral violins octave doubling
        for e in range(4):
            place(buf, synth_bowed_string(ch[e % len(ch)] + 12, 1.05 * beat, accent=0.55), t0 + e * beat, gain=0.40, pan=-0.42 if e % 2 == 0 else 0.42)
    out = add_stereo_reverb(buf, wet=0.46, decay_s=2.2)
    out = make_loop_crossfade(out, dur, xfade_s=1.2)
    p = BGM_DIR / "bgm_17_史诗雪山交响铜管铺底_92bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 18: Minimalist Corporate Tech Presentation Light Groove (116 BPM, 16s)
    bpm, dur = 116.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # Clean uplifting D major corporate progression: D -> A -> Bm7 -> G
    prog = [
        ([50, 57, 62, 66], 38, [69, 74, 78, 74]),
        ([45, 52, 57, 61], 33, [69, 73, 76, 73]),
        ([47, 54, 59, 62], 35, [71, 74, 78, 74]),
        ([43, 50, 55, 59], 31, [67, 71, 74, 71]),
    ]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, arp = prog[bar % 4]
        place(buf, synth_warm_pad(ch, 4.1 * beat), t0, gain=0.28)
        # Subtle tight modern kick + crisp minimal rim/click
        for b_i in range(4):
            bt = t0 + b_i * beat
            place(buf, synth_kick(0.20, 118.0, 50.0), bt, gain=0.62 if b_i % 2 == 0 else 0.46)
            if b_i in (1, 3):
                place(buf, synth_woodblock(0.04, 1460.0), bt, gain=0.38, pan=0.16 if b_i == 1 else -0.16)
        # Clean muted pluck rhythmic chord accents
        for s_off in (0.0, 0.75, 1.5, 2.5, 3.25):
            for idx, cn in enumerate(ch):
                place(buf, synth_fm_epiano(cn, 0.36, 0.65), t0 + s_off * beat, gain=0.36, pan=-0.25 + 0.16 * idx)
        # Sparkling glassy marimba/tech arpeggio
        for e in range(8):
            st = t0 + e * 0.5 * beat
            place(buf, synth_marimba(arp[e % 4], 0.38), st, gain=0.40, pan=-0.38 if e % 2 == 0 else 0.38)
            place(buf, synth_hihat(0.032, False, seed=1800 + bar * 8 + e), st, gain=0.14, pan=0.32 if e % 2 else -0.32)
        place(buf, synth_saw_bass(root, 1.9 * beat, cutoff_hz=320.0), t0, gain=0.46)
        place(buf, synth_saw_bass(root, 1.8 * beat, cutoff_hz=300.0), t0 + 2.0 * beat, gain=0.42)
    out = add_stereo_reverb(buf, wet=0.26, decay_s=1.0)
    out = make_loop_crossfade(out, dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_18_极简科技商务演示轻律动_116bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 19: Eastern Zen Guqin & Flowing Water Meditation (64 BPM, 18s)
    bpm, dur = 64.0, 18.0
    beat = 60.0 / bpm
    n_ext = int((dur + 1.8) * SR)
    buf = np.zeros((n_ext, 2), dtype=np.float64)
    rng = np.random.default_rng(1919)
    # Subtle serene mountain brook bed underneath Guqin
    t_ext = np.arange(n_ext, dtype=np.float64) / SR
    bw, aw = butter_band(420.0, 3800.0, order=2)
    mod = 0.55 + 0.45 * np.sin(2.0 * math.pi * 0.25 * t_ext)
    buf[:, 0] += signal.lfilter(bw, aw, rng.standard_normal(n_ext)) * mod * 0.055
    buf[:, 1] += signal.lfilter(bw, aw, rng.standard_normal(n_ext)) * (1.1 - 0.4 * mod) * 0.055
    # F pentatonic Zen Guqin phrases (F, G, A, C, D)
    phrases = [
        [(0.0, 41, 3.2, 0.0, False), (0.75, 53, 2.2, 2.0, False), (1.75, 57, 1.8, 0.0, True), (2.75, 60, 2.2, 1.5, False)],
        [(0.0, 45, 3.0, 0.0, False), (1.0, 57, 2.0, -2.0, False), (2.0, 55, 2.2, 0.0, False), (3.0, 53, 1.8, 0.0, True)],
        [(0.0, 48, 3.0, 0.0, False), (0.8, 60, 2.0, 2.0, False), (1.9, 62, 1.8, 0.0, False), (2.9, 57, 2.0, 0.0, True)],
        [(0.0, 41, 3.4, 0.0, False), (1.2, 55, 2.0, 2.0, False), (2.4, 53, 2.5, 0.0, False)],
    ]
    pads = [[41, 48, 53], [45, 53, 57], [48, 55, 60], [41, 48, 53]]
    for bar in range(5):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.4:
            break
        place(buf, synth_shimmer_pad(pads[bar % 4], 4.4 * beat), t0, gain=0.22)
        for off, nm, ndur, slide, is_harm in phrases[bar % 4]:
            nt = t0 + off * beat
            if nt < dur + 0.5:
                note = synth_guqin_note(nm, ndur * beat, slide_semitones=slide, harmonic=is_harm)
                place(buf, note, nt, gain=0.88 if not is_harm else 0.58, pan=-0.18 if off < 1.5 else 0.22)
        # Soft distant Zen singing-bowl shimmer on bar 0 & 2
        if bar % 2 == 0:
            bn = int(3.2 * SR)
            bt = np.arange(bn, dtype=np.float64) / SR
            bowl = (np.sin(2 * math.pi * 349.2 * bt) * np.exp(-bt * 0.9) + 0.3 * np.sin(2 * math.pi * 698.4 * bt) * np.exp(-bt * 1.8)) * (1.0 - np.exp(-bt * 60.0))
            place(buf, bowl, t0 + 0.1, gain=0.22, pan=0.35 if bar == 0 else -0.35)
    out = add_stereo_reverb(buf, wet=0.50, decay_s=2.3)
    out = make_loop_crossfade(out, dur, xfade_s=1.3)
    p = BGM_DIR / "bgm_19_东方禅意古琴流水冥想_64bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 20: Urban Night Psychedelic Neon Synth (112 BPM, 16s)
    bpm, dur = 112.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.2) * SR), 2), dtype=np.float64)
    # Dreamy nocturnal F#m9 -> Dmaj7 -> Bm7 -> C#m7 neon chillwave
    prog = [
        ([54, 57, 61, 64, 68], 42, [69, 73, 76, 73]),
        ([50, 54, 57, 61, 64], 38, [66, 69, 73, 69]),
        ([47, 54, 57, 61, 62], 35, [69, 71, 74, 71]),
        ([49, 56, 59, 63, 64], 37, [68, 71, 76, 71]),
    ]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, arp = prog[bar % 4]
        place(buf, synth_shimmer_pad(ch, 4.2 * beat), t0, gain=0.52)
        # Deep retro neon drum pulse
        for kb in (0.0, 1.5, 2.0, 3.25):
            place(buf, synth_kick(0.32, 132.0, 42.0), t0 + kb * beat, gain=0.80)
        for sb in (1.0, 3.0):
            place(buf, synth_snare_clap(0.24, seed=2000 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.64)
        # Warm pulsing 8th analog bass
        for e in range(8):
            st = t0 + e * 0.5 * beat
            cutoff = 420.0 + 260.0 * math.sin(math.pi * e / 7.0)
            place(buf, synth_saw_bass(root, 0.45 * beat, cutoff_hz=cutoff), st, gain=0.54)
        # Psychedelic stereo ping-pong synth arp + dreamy top line
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            if s16 % 2 == 0:
                note = arp[(s16 // 2) % 4] + (12 if s16 >= 8 else 0)
                place(buf, synth_fm_epiano(note, 0.36, 0.78), st, gain=0.44, pan=-0.58 if (s16 // 2) % 2 == 0 else 0.58)
            place(buf, synth_hihat(0.04, s16 == 14, seed=2050 + bar * 16 + s16), st, gain=0.14 if s16 % 2 == 0 else 0.08, pan=0.4 if s16 % 2 else -0.4)
    out = add_stereo_reverb(buf, wet=0.40, decay_s=1.5)
    out = make_loop_crossfade(out, dur, xfade_s=0.8)
    p = BGM_DIR / "bgm_20_都市夜景迷幻霓虹合成器_112bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 21: Tropical Island Relaxed Marimba & Percussion (106 BPM, 16s)
    bpm, dur = 106.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # Sunny F major tropical progression: F -> C -> Dm -> Bb
    prog = [
        ([53, 57, 60], 41, [69, 72, 74, 72, 69, 65]),
        ([48, 52, 55], 36, [67, 72, 76, 72, 67, 64]),
        ([50, 53, 57], 38, [69, 74, 77, 74, 69, 65]),
        ([46, 50, 53], 34, [70, 74, 77, 74, 70, 65]),
    ]
    marimba_sync = [0.0, 0.75, 1.5, 2.0, 2.75, 3.5]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        ch, root, mel = prog[bar % 4]
        place(buf, synth_warm_pad(ch, 4.1 * beat), t0, gain=0.22)
        # Bouncy syncopated tropical marimba chords + sunny melody
        for idx, soff in enumerate(marimba_sync):
            st = t0 + soff * beat
            for k, cn in enumerate(ch):
                place(buf, synth_marimba(cn, 0.42), st + k * 0.012, gain=0.45, pan=-0.25 + 0.25 * k)
            place(buf, synth_marimba(mel[idx], 0.48), st, gain=0.58, pan=0.32 if idx % 2 == 0 else -0.32)
        # Warm tropical island bass
        for boff, bdur in [(0.0, 1.4), (1.5, 0.9), (2.5, 1.4)]:
            place(buf, synth_saw_bass(root, bdur * beat, cutoff_hz=280.0), t0 + boff * beat, gain=0.48)
        # Hand percussion: soft kick + pitched congas + breezy shaker
        for kb in (0.0, 2.0):
            place(buf, synth_kick(0.24, 110.0, 52.0), t0 + kb * beat, gain=0.56)
        for coff, cf, cpan in [(0.5, 195.0, -0.4), (1.0, 245.0, 0.35), (1.75, 210.0, -0.3), (2.5, 195.0, -0.4), (3.0, 260.0, 0.4), (3.5, 225.0, 0.2)]:
            place(buf, synth_conga(0.20, cf), t0 + coff * beat, gain=0.52, pan=cpan)
        for h_i in range(8):
            place(buf, synth_hihat(0.04, False, seed=2100 + bar * 8 + h_i), t0 + h_i * 0.5 * beat, gain=0.16 if h_i % 2 == 0 else 0.09, pan=0.25)
    out = add_stereo_reverb(buf, wet=0.24, decay_s=0.9)
    out = make_loop_crossfade(out, dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_21_热带海岛轻松马林巴打击乐_106bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 22: Suspense Detective Pizzicato Bass Beat (118 BPM, 16s)
    bpm, dur = 118.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int((dur + 1.0) * SR), 2), dtype=np.float64)
    # Noir E minor sneaky detective riff
    bass_riffs = [
        [40, 43, 47, 46, 45, 43, 42, 43],
        [40, 43, 47, 50, 49, 47, 45, 43],
        [45, 48, 52, 51, 50, 48, 47, 45],
        [47, 50, 54, 52, 50, 47, 46, 43],
    ]
    stabs = [[52, 55, 59, 62], [52, 55, 59, 66], [57, 60, 64, 67], [59, 62, 66, 69]]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.2:
            break
        riff = bass_riffs[bar % 4]
        ch = stabs[bar % 4]
        # Stalking upright double-bass pizzicato 8th-note line
        for e, bn in enumerate(riff):
            swing = 0.045 * beat if e % 2 == 1 else 0.0
            place(buf, synth_upright_pizz(bn, 0.48), t0 + e * 0.5 * beat + swing, gain=0.88, pan=-0.10)
        # Sneaky noir brushed snare/rim clicks + light kick
        for kb in (0.0, 2.5):
            place(buf, synth_kick(0.24, 102.0, 44.0), t0 + kb * beat, gain=0.62)
        for sb in (1.0, 3.0):
            place(buf, synth_snare_clap(0.15, seed=2200 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.46)
            place(buf, synth_woodblock(0.035, 1320.0), t0 + sb * beat, gain=0.30, pan=0.25)
        for h_i in range(8):
            swing = 0.045 * beat if h_i % 2 == 1 else 0.0
            place(buf, synth_hihat(0.04, h_i == 6, seed=2250 + bar * 8 + h_i), t0 + h_i * 0.5 * beat + swing, gain=0.18, pan=0.34)
        # Muted mysterious minor-9th electric piano stabs & detective vibes chime
        for stab_b in (0.5, 2.75):
            for idx, cn in enumerate(ch):
                place(buf, synth_fm_epiano(cn, 0.42, 0.65), t0 + stab_b * beat, gain=0.38, pan=-0.35 + 0.22 * idx)
        vibe_n = ch[-1] + 12
        place(buf, synth_fm_epiano(vibe_n, 1.2, 0.72), t0 + 1.5 * beat, gain=0.42, pan=0.45 if bar % 2 == 0 else -0.45)
    out = add_stereo_reverb(buf, wet=0.28, decay_s=1.0)
    out = make_loop_crossfade(out, dur, xfade_s=0.7)
    p = BGM_DIR / "bgm_22_悬疑侦探低音拨弦节拍_118bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))
    print("[OK] Generated 6 new loopable stereo BGMs (bgm_17..bgm_22, WAV + MP3).")


# ==================== 2. 6 SEAMLESS 10s NATURAL AMBIENCE WAVs (amb_15..amb_20) ====================


def build_v4_ambience() -> None:
    dur = 10.0
    extra_dur = 11.4
    n = int(extra_dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(4041)

    # amb_15: Roaring Waterfall & Mist Spray (10s)
    b_lo, a_lo = butter_low(280.0, order=2)
    b_mid, a_mid = butter_band(320.0, 2600.0, order=2)
    b_hi, a_hi = butter_band(2400.0, 9600.0, order=2)
    swell_l = 0.82 + 0.18 * np.sin(2.0 * math.pi * 0.28 * t) * np.cos(2.0 * math.pi * 0.11 * t)
    swell_r = 0.82 + 0.18 * np.cos(2.0 * math.pi * 0.25 * t) * np.sin(2.0 * math.pi * 0.13 * t)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    wl = (signal.lfilter(b_lo, a_lo, nl) * 0.75 + signal.lfilter(b_mid, a_mid, nl) * 0.65 + signal.lfilter(b_hi, a_hi, nl) * 0.36) * swell_l
    wr = (signal.lfilter(b_lo, a_lo, nr) * 0.75 + signal.lfilter(b_mid, a_mid, nr) * 0.65 + signal.lfilter(b_hi, a_hi, nr) * 0.36) * swell_r
    out = make_loop_crossfade(np.stack([wl, wr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_15_瀑布轰鸣水汽弥漫_10s.wav", out, target_db=-5.0)

    # amb_16: Autumn Wind & Rustling Dry Fallen Leaves (10s)
    b_w, a_w = butter_band(210.0, 1200.0, order=2)
    b_lf, a_lf = butter_band(2200.0, 8800.0, order=2)
    gust_l = 0.38 + 0.62 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.20 * t)) ** 1.6
    gust_r = 0.38 + 0.62 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.20 * t + 1.2)) ** 1.6
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    al = signal.lfilter(b_w, a_w, nl) * gust_l * 0.45 + signal.lfilter(b_lf, a_lf, nl) * gust_l * 0.22
    ar = signal.lfilter(b_w, a_w, nr) * gust_r * 0.45 + signal.lfilter(b_lf, a_lf, nr) * gust_r * 0.22
    buf = np.stack([al, ar], axis=-1)
    # Crisp dry fallen leaves skittering across ground
    for _ in range(85):
        ts = float(rng.uniform(0.05, extra_dur - 0.20))
        cn = int(0.065 * SR)
        ct = np.arange(cn) / SR
        crinkle = signal.lfilter(b_lf, a_lf, rng.standard_normal(cn)) * (np.sin(math.pi * ct / 0.065) ** 1.4) * (0.6 + 0.4 * np.sin(2 * math.pi * 42 * ct))
        place(buf, crinkle, ts, gain=float(rng.uniform(0.18, 0.48)), pan=float(rng.uniform(-0.8, 0.8)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.22, decay_s=0.8), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_16_秋风吹过落叶沙沙_10s.wav", out, target_db=-5.5)

    # amb_17: Polar Glacier Ice Sheet Deep Resonance (10s)
    b_sub, a_sub = butter_low(150.0, order=3)
    b_air, a_air = butter_band(360.0, 1400.0, order=2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    gl_l = signal.lfilter(b_sub, a_sub, nl) * 0.72 + signal.lfilter(b_air, a_air, nl) * 0.18
    gl_r = signal.lfilter(b_sub, a_sub, nr) * 0.72 + signal.lfilter(b_air, a_air, nr) * 0.18
    # Slow eerie glacial bass groan harmonics
    f_gr = 52.0 + 7.5 * np.sin(2.0 * math.pi * 0.13 * t)
    ph_gr = 2.0 * math.pi * np.cumsum(f_gr) / SR
    groan = (0.45 * np.sin(ph_gr) + 0.22 * np.sin(1.49 * ph_gr)) * (0.4 + 0.6 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.17 * t)))
    buf = np.stack([gl_l + groan * 0.35, gl_r + np.roll(groan, 4000) * 0.35], axis=-1)
    # Distant brittle ice-sheet tension stress cracks
    b_ic, a_ic = butter_band(1800.0, 9200.0, order=2)
    for ts in [1.2, 3.1, 4.9, 6.7, 8.6, 10.1]:
        cn = int(0.16 * SR)
        ct = np.arange(cn) / SR
        crack = signal.lfilter(b_ic, a_ic, rng.standard_normal(cn)) * np.exp(-ct * 48.0) + np.sin(2 * math.pi * rng.uniform(1100, 2600) * ct) * np.exp(-ct * 28.0) * 0.35
        place(buf, crack, ts, gain=float(rng.uniform(0.35, 0.72)), pan=float(rng.uniform(-0.75, 0.75)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.45, decay_s=1.9), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_17_极地冰川冰层低沉共鸣_10s.wav", out, target_db=-5.0)

    # amb_18: Quiet Teahouse Boiling Kettle Bubbling (10s)
    b_stm, a_stm = butter_band(1600.0, 7400.0, order=2)
    b_ket, a_ket = butter_band(140.0, 520.0, order=2)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    simmer = 0.78 + 0.22 * np.sin(2.0 * math.pi * 0.45 * t)
    kl = signal.lfilter(b_stm, a_stm, nl) * 0.22 * simmer + signal.lfilter(b_ket, a_ket, nl) * 0.34
    kr = signal.lfilter(b_stm, a_stm, nr) * 0.22 * simmer + signal.lfilter(b_ket, a_ket, nr) * 0.34
    buf = np.stack([kl, kr], axis=-1)
    # Warm rolling boiling kettle bubbles ("gu-du gu-du")
    for _ in range(135):
        ts = float(rng.uniform(0.03, extra_dur - 0.12))
        bn = int(0.055 * SR)
        bt = np.arange(bn) / SR
        bf = rng.uniform(260.0, 720.0) * (1.0 + 0.65 * bt / 0.055)
        bub = np.sin(2.0 * math.pi * np.cumsum(bf) / SR) * np.sin(math.pi * bt / 0.055) ** 1.3
        place(buf, bub, ts, gain=float(rng.uniform(0.16, 0.42)), pan=float(rng.uniform(-0.35, 0.35)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.18, decay_s=0.6), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_18_静谧茶室沸水咕嘟声_10s.wav", out, target_db=-6.0)

    # amb_19: High-Altitude Cloud Airflow Rushing (10s)
    b_c1, a_c1 = butter_band(120.0, 620.0, order=2)
    b_c2, a_c2 = butter_band(520.0, 2200.0, order=2)
    flow_l = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.14 * t)) ** 1.4
    flow_r = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.14 * t + 1.5)) ** 1.4
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    cl = signal.lfilter(b_c1, a_c1, nl) * flow_l * 0.78 + signal.lfilter(b_c2, a_c2, nl) * (1.0 - 0.3 * flow_l) * 0.34
    cr = signal.lfilter(b_c1, a_c1, nr) * flow_r * 0.78 + signal.lfilter(b_c2, a_c2, nr) * (1.0 - 0.3 * flow_r) * 0.34
    out = make_loop_crossfade(np.stack([cl, cr], axis=-1), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_19_高空云端气流呼啸_10s.wav", out, target_db=-5.0)

    # amb_20: Raindrops Gently Tapping Lotus Leaves (10s)
    b_r, a_r = butter_band(600.0, 5600.0, order=2)
    rl = signal.lfilter(b_r, a_r, rng.standard_normal(n)) * 0.16
    rr = signal.lfilter(b_r, a_r, rng.standard_normal(n)) * 0.16
    buf = np.stack([rl, rr], axis=-1)
    # Crisp organic drum-like taps of raindrops hitting taut broad lotus leaves
    b_tap, a_tap = butter_band(800.0, 4800.0, order=2)
    for _ in range(110):
        ts = float(rng.uniform(0.04, extra_dur - 0.12))
        dn = int(0.045 * SR)
        dt = np.arange(dn) / SR
        f_leaf = float(rng.uniform(480.0, 1280.0))
        # Hollow organic leaf pop + crisp droplet splash
        leaf_pop = np.sin(2.0 * math.pi * f_leaf * (1.0 + 0.25 * np.exp(-dt * 90.0)) * dt) * np.exp(-dt * 95.0)
        splash = signal.lfilter(b_tap, a_tap, rng.standard_normal(dn)) * np.exp(-dt * 160.0) * 0.55
        place(buf, leaf_pop + splash, ts, gain=float(rng.uniform(0.24, 0.72)), pan=float(rng.uniform(-0.82, 0.82)))
    out = make_loop_crossfade(add_stereo_reverb(buf, wet=0.30, decay_s=1.0), dur, xfade_s=1.2)
    save_stereo_wav(AMB_DIR / "amb_20_雨滴轻敲荷叶清脆声_10s.wav", out, target_db=-5.5)
    print("[OK] Generated 6 new seamless 10s natural ambience WAVs (amb_15..amb_20).")


# ==================== 3. 16 UNIVERSAL 48kHz STEREO SFX WAVs (sfx_35..sfx_50) ====================


def build_v4_sfx() -> None:
    rng = np.random.default_rng(4099)

    # sfx_35: Sub Drop Impact (2.0s)
    dur = 2.0
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = 26.0 + 88.0 * np.exp(-t * 2.2)
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    sub = np.tanh((np.sin(ph) + 0.25 * np.sin(2.0 * ph)) * 1.45) * (1.0 - np.exp(-t * 260.0)) * np.exp(-t * 1.45)
    hit = np.sin(2.0 * math.pi * 175.0 * t) * np.exp(-t * 42.0) * 0.65
    save_stereo_wav(SFX_DIR / "sfx_35_低音下潜震动冲击_SubDropImpact.wav", add_stereo_reverb(np.stack([sub + hit, sub + hit * 0.96], axis=-1), wet=0.22, decay_s=1.0))

    # sfx_36: Fast Pan Whoosh Left-to-Right (0.85s)
    dur = 0.85
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = rng.standard_normal(n)
    n1 = signal.lfilter(*butter_band(260.0, 1200.0, 2), noise)
    n2 = signal.lfilter(*butter_band(1100.0, 4600.0, 2), noise)
    n3 = signal.lfilter(*butter_band(3400.0, 9200.0, 2), noise)
    w_pk = np.exp(-((t - 0.42) / 0.14) ** 2)
    env = np.sin(math.pi * t / dur) ** 1.7
    mono = (n1 * 0.75 + n2 * w_pk * 1.7 + n3 * (w_pk ** 1.8) * 1.1) * env
    pan = np.linspace(-0.96, 0.96, n)
    save_stereo_wav(SFX_DIR / "sfx_36_极速风声左到右掠过_PanWhooshLR.wav", np.stack([mono * np.sqrt(0.5 * (1.0 - pan)), mono * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_37: Crisp Zen Wooden Fish Block Single Hit (0.75s)
    dur = 0.75
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    muyu = (
        1.0 * np.sin(2.0 * math.pi * 690.0 * t) * np.exp(-t * 22.0)
        + 0.48 * np.sin(2.0 * math.pi * 1495.0 * t) * np.exp(-t * 42.0)
        + 0.20 * np.sin(2.0 * math.pi * 2410.0 * t) * np.exp(-t * 68.0)
    ) * (1.0 - np.exp(-t * 750.0))
    buf = np.zeros((n, 2), dtype=np.float64)
    place(buf, muyu, 0.025, gain=1.0, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_37_清脆木鱼禅意单响_WoodenBlock.wav", add_stereo_reverb(buf, wet=0.34, decay_s=0.65))

    # sfx_38: Metallic Coin Spin & Settle (1.9s)
    dur = 1.9
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    # Initial coin drop metallic ping + accelerating table wobble taps
    t_cur = 0.03
    step = 0.135
    idx = 0
    while t_cur < 1.62:
        cn = int(0.18 * SR)
        ct = np.arange(cn) / SR
        f_base = 3420.0 + (idx % 3) * 140.0
        wob = (
            np.sin(2.0 * math.pi * f_base * ct) * np.exp(-ct * 28.0)
            + 0.55 * np.sin(2.0 * math.pi * (f_base * 1.54) * ct) * np.exp(-ct * 44.0)
            + 0.28 * np.sin(2.0 * math.pi * (f_base * 2.31) * ct) * np.exp(-ct * 62.0)
        )
        g = max(0.28, 1.0 - 0.42 * (t_cur / 1.62))
        place(buf, wob, t_cur, gain=g, pan=0.22 * math.sin(idx * 0.9))
        t_cur += step
        step = max(0.020, step * 0.86)
        idx += 1
    save_stereo_wav(SFX_DIR / "sfx_38_金属硬币旋转落地_CoinSpin.wav", add_stereo_reverb(buf, wet=0.24, decay_s=0.6))

    # sfx_39: Magic Star Glissando Shimmer (1.8s)
    dur = 1.8
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    # Sparkling ascending C Lydian starlight run
    notes = [72, 74, 76, 78, 79, 81, 83, 84, 86, 88, 90, 91, 93, 96]
    for i, nm in enumerate(notes):
        ts = 0.03 + i * 0.052
        cn = int(1.05 * SR)
        ct = np.arange(cn) / SR
        f = midi_to_hz(nm)
        star = (
            np.sin(2.0 * math.pi * f * ct) * np.exp(-ct * 3.4)
            + 0.40 * np.sin(2.0 * math.pi * f * 2.0 * ct) * np.exp(-ct * 6.2)
            + 0.16 * np.sin(2.0 * math.pi * f * 3.0 * ct) * np.exp(-ct * 9.5)
        ) * (1.0 - np.exp(-ct * 420.0))
        place(buf, star, ts, gain=0.44, pan=-0.72 + (i / (len(notes) - 1)) * 1.44)
    save_stereo_wav(SFX_DIR / "sfx_39_魔法星辰闪烁滑音_StarGlissando.wav", add_stereo_reverb(buf, wet=0.46, decay_s=1.3))

    # sfx_40: UI Confirm Double Beep (0.45s)
    dur = 0.45
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for ts, f, pan in [(0.02, 880.0, -0.10), (0.14, 1318.5, 0.10)]:
        cn = int(0.16 * SR)
        ct = np.arange(cn) / SR
        beep = (0.82 * np.sin(2.0 * math.pi * f * ct) + 0.18 * np.sin(4.0 * math.pi * f * ct)) * (1.0 - np.exp(-ct * 480.0)) * np.exp(-ct * 18.0)
        place(buf, beep, ts, gain=0.95, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_40_电子界面确认双哔声_UIConfirmBeep.wav", add_stereo_reverb(buf, wet=0.14, decay_s=0.3))

    # sfx_41: UI Error Low Double Buzz (0.55s)
    dur = 0.55
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_er, a_er = butter_low(1150.0, order=2)
    for ts, f in [(0.02, 240.0), (0.20, 175.0)]:
        cn = int(0.16 * SR)
        ct = np.arange(cn) / SR
        buzz = sum((0.65 / k) * np.sin(2.0 * math.pi * f * k * ct) for k in range(1, 7))
        buzz = signal.lfilter(b_er, a_er, buzz) * (1.0 - np.exp(-ct * 260.0)) * np.clip((0.16 - ct) / 0.03, 0.0, 1.0)
        place(buf, buzz, ts, gain=0.95, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_41_电子界面错误低提示_UIErrorBuzz.wav", buf)

    # sfx_42: Heavy Stone Door Slowly Grinding Open (2.8s)
    dur = 2.8
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    env = (np.clip(t / 0.25, 0.0, 1.0) ** 1.2) * np.clip((2.45 - t) / 0.35, 0.0, 1.0)
    grit = 0.72 + 0.28 * np.sin(2.0 * math.pi * 6.5 * t) * np.cos(2.0 * math.pi * 2.3 * t)
    sub_l = signal.lfilter(*butter_low(170.0, 3), nl) * 1.8 + signal.lfilter(*butter_band(180.0, 740.0, 2), nl) * 0.85
    sub_r = signal.lfilter(*butter_low(170.0, 3), nr) * 1.8 + signal.lfilter(*butter_band(180.0, 740.0, 2), nr) * 0.85
    buf = np.stack([sub_l * env * grit, sub_r * env * grit], axis=-1)
    # Heavy stone stop thud at t=2.25s
    place(buf, synth_kick(0.55, 84.0, 30.0), 2.22, gain=1.25)
    save_stereo_wav(SFX_DIR / "sfx_42_重型石门缓缓开启_StoneDoorRumble.wav", add_stereo_reverb(buf, wet=0.38, decay_s=1.4))

    # sfx_43: Arrow Zip Past Camera (0.75s)
    dur = 0.75
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    # Brief bowstring twang at start (0.02s)
    tn = int(0.14 * SR)
    tt = np.arange(tn) / SR
    twang = np.sin(2.0 * math.pi * (145.0 * (1.0 + 0.25 * np.exp(-tt * 30.0))) * tt) * np.exp(-tt * 28.0) * 0.55
    place(buf, twang, 0.02, gain=0.75, pan=-0.75)
    # High-velocity feathered arrow Doppler zip L -> R
    f_dop = 2850.0 / (1.0 + 0.55 * np.tanh((t - 0.34) * 14.0))
    whist = np.sin(2.0 * math.pi * np.cumsum(f_dop) / SR) * 0.28
    air = signal.lfilter(*butter_band(1400.0, 7800.0, 2), rng.standard_normal(n)) * 1.1
    z_env = np.exp(-((t - 0.34) / 0.13) ** 2)
    pan = np.clip((t - 0.12) / 0.45 * 1.8 - 0.9, -0.95, 0.95)
    zip_sig = (whist + air) * z_env
    buf[:, 0] += zip_sig * np.sqrt(0.5 * (1.0 - pan))
    buf[:, 1] += zip_sig * np.sqrt(0.5 * (1.0 + pan))
    save_stereo_wav(SFX_DIR / "sfx_43_弓箭破空疾驰呼啸_ArrowZip.wav", buf)

    # sfx_44: Instant Fire Ignite Torch Burst (1.4s)
    dur = 1.4
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    # Combustion woof (low-mid surge) + roaring flame body
    woof_env = (1.0 - np.exp(-t * 34.0)) * np.exp(-t * 3.1)
    flame_env = (1.0 - np.exp(-t * 16.0)) * np.exp(-t * 2.1) * (0.78 + 0.22 * np.sin(2.0 * math.pi * 11.0 * t))
    fl_l = signal.lfilter(*butter_low(280.0, 2), nl) * woof_env * 1.65 + signal.lfilter(*butter_band(260.0, 2800.0, 2), nl) * flame_env * 0.95
    fl_r = signal.lfilter(*butter_low(280.0, 2), nr) * woof_env * 1.65 + signal.lfilter(*butter_band(260.0, 2800.0, 2), nr) * flame_env * 0.95
    buf = np.stack([fl_l, fl_r], axis=-1)
    # Crisp spark crackles inside flame
    b_sp, a_sp = butter_band(3000.0, 9500.0, 2)
    for _ in range(28):
        ts = float(rng.uniform(0.06, 1.05))
        cn = int(0.02 * SR)
        ct = np.arange(cn) / SR
        spk = signal.lfilter(b_sp, a_sp, rng.standard_normal(cn)) * np.exp(-ct * 180.0)
        place(buf, spk, ts, gain=float(rng.uniform(0.25, 0.72)), pan=float(rng.uniform(-0.65, 0.65)))
    save_stereo_wav(SFX_DIR / "sfx_44_火焰瞬间燃起爆燃_FireIgnite.wav", add_stereo_reverb(buf, wet=0.22, decay_s=0.7))

    # sfx_45: Crisp Ice Crack & Fracture (1.2s)
    dur = 1.2
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    b_cr, a_cr = butter_band(2200.0, 11000.0, 2)
    # Main sudden ice fissure snap + cascading fractures
    for ts, g, pan in [(0.03, 1.15, 0.0), (0.11, 0.85, -0.35), (0.19, 0.95, 0.30), (0.29, 0.62, -0.55), (0.42, 0.48, 0.45)]:
        cn = int(0.14 * SR)
        ct = np.arange(cn) / SR
        snap = signal.lfilter(b_cr, a_cr, rng.standard_normal(cn)) * np.exp(-ct * 62.0)
        f_ice = float(rng.uniform(2600.0, 6200.0))
        ring = (np.sin(2.0 * math.pi * f_ice * ct) + 0.5 * np.sin(2.0 * math.pi * f_ice * 1.43 * ct)) * np.exp(-ct * 44.0) * 0.48
        place(buf, snap + ring, ts, gain=g, pan=pan)
    save_stereo_wav(SFX_DIR / "sfx_45_清脆冰块碎裂声_IceCrack.wav", add_stereo_reverb(buf, wet=0.26, decay_s=0.75))

    # sfx_46: Cinema Bronze Gong Crescendo Swell & Strike (3.4s)
    dur = 3.4
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    t_hit = 1.45
    # Dense shimmering tam-tam inharmonic metallic cluster
    gong_l = np.zeros(n, dtype=np.float64)
    gong_r = np.zeros(n, dtype=np.float64)
    for k in range(14):
        f_g = 92.0 * (1.0 + 0.37 * k + 0.09 * (k ** 1.35))
        amp = 0.65 / (1.0 + 0.16 * k)
        gong_l += amp * np.sin(2.0 * math.pi * f_g * t + k * 0.7)
        gong_r += amp * np.sin(2.0 * math.pi * (f_g * 1.003) * t + k * 1.3)
    b_sh, a_sh = butter_band(1600.0, 9200.0, 2)
    wash_l = signal.lfilter(b_sh, a_sh, rng.standard_normal(n)) * 0.55
    wash_r = signal.lfilter(b_sh, a_sh, rng.standard_normal(n)) * 0.55
    # Swell up to t_hit, then full resonant strike decay
    swell = np.where(t < t_hit, (np.clip(t / t_hit, 0.0, 1.0) ** 2.4) * 0.72, np.exp(-(t - t_hit) * 1.05))
    sub_boom = np.where(t >= t_hit, np.sin(2.0 * math.pi * 64.0 * np.maximum(t - t_hit, 0.0)) * np.exp(-np.maximum(t - t_hit, 0.0) * 1.4) * 0.9, 0.0)
    gl = (gong_l * 0.7 + wash_l) * swell + sub_boom
    gr = (gong_r * 0.7 + wash_r) * swell + sub_boom
    save_stereo_wav(SFX_DIR / "sfx_46_电影铜锣渐强定音_CinemaGongSwell.wav", add_stereo_reverb(np.stack([gl, gr], axis=-1), wet=0.45, decay_s=2.0))

    # sfx_47: Gentle Crisp Book Page Flip (0.75s)
    dur = 0.75
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = rng.standard_normal(n)
    b_p1, a_p1 = butter_band(1400.0, 6800.0, 2)
    b_p2, a_p2 = butter_band(400.0, 1600.0, 2)
    # Initial edge flick + airy paper turn + soft settle
    env = (
        0.55 * np.exp(-((t - 0.12) / 0.04) ** 2)
        + 1.00 * np.exp(-((t - 0.34) / 0.12) ** 2)
        + 0.45 * np.exp(-((t - 0.56) / 0.05) ** 2)
    )
    paper = (signal.lfilter(b_p1, a_p1, noise) * 0.85 + signal.lfilter(b_p2, a_p2, noise) * 0.40) * env
    pan = np.linspace(0.55, -0.55, n)
    save_stereo_wav(SFX_DIR / "sfx_47_轻柔翻书纸张沙沙_PageFlip.wav", np.stack([paper * np.sqrt(0.5 * (1.0 - pan)), paper * np.sqrt(0.5 * (1.0 + pan))], axis=-1))

    # sfx_48: Single Dramatic Double-Thump Heartbeat Ending (1.1s)
    dur = 1.1
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    place(buf, synth_kick(0.32, 82.0, 32.0), 0.05, gain=1.0)
    place(buf, synth_kick(0.28, 70.0, 28.0), 0.28, gain=0.72)
    save_stereo_wav(SFX_DIR / "sfx_48_心跳双响低频收尾_SingleHeartbeat.wav", add_stereo_reverb(buf, wet=0.28, decay_s=0.8))

    # sfx_49: High-Speed Digital Data Stream Telemetry Burst (1.3s)
    dur = 1.3
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    # Rapid crisp telemetry micro-packets sweeping frequency & stereo space
    for k in range(36):
        ts = 0.02 + k * 0.032
        cn = int(0.028 * SR)
        ct = np.arange(cn) / SR
        f = float(rng.choice([980.0, 1480.0, 1960.0, 2640.0, 3520.0, 4400.0, 5280.0]))
        pkt = (0.75 * np.sin(2.0 * math.pi * f * ct) + 0.25 * np.sin(4.0 * math.pi * f * ct)) * np.sin(math.pi * ct / 0.028)
        place(buf, pkt, ts, gain=0.55, pan=-0.65 + (k % 9) * 0.16)
    save_stereo_wav(SFX_DIR / "sfx_49_数据流高速传输音_DataStreamBurst.wav", add_stereo_reverb(buf, wet=0.20, decay_s=0.5))

    # sfx_50: Ethereal Concert Harp Arpeggio Sweep Transition (2.0s)
    dur = 2.0
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    # Lush ascending Eb major-9th concert harp glissando
    harp_notes = [51, 55, 58, 60, 62, 63, 67, 70, 72, 74, 75, 79, 82, 86]
    for i, nm in enumerate(harp_notes):
        ts = 0.03 + i * 0.056
        pluck = synth_karplus_pluck(nm, 1.35, brightness=0.9965, seed=5000 + i)
        place(buf, pluck, ts, gain=0.58, pan=-0.68 + (i / (len(harp_notes) - 1)) * 1.36)
    save_stereo_wav(SFX_DIR / "sfx_50_空灵竖琴琶音转场_HarpSweep.wav", add_stereo_reverb(buf, wet=0.45, decay_s=1.5))
    print("[OK] Generated 16 new universal 48kHz stereo SFX WAVs (sfx_35..sfx_50).")


# ==================== SELF-VERIFICATION SUITE ====================


def self_verify() -> None:
    errors: list[str] = []

    expected_bgms = [
        ("bgm_17_史诗雪山交响铜管铺底_92bpm_18s", 18.0),
        ("bgm_18_极简科技商务演示轻律动_116bpm_16s", 16.0),
        ("bgm_19_东方禅意古琴流水冥想_64bpm_18s", 18.0),
        ("bgm_20_都市夜景迷幻霓虹合成器_112bpm_16s", 16.0),
        ("bgm_21_热带海岛轻松马林巴打击乐_106bpm_16s", 16.0),
        ("bgm_22_悬疑侦探低音拨弦节拍_118bpm_16s", 16.0),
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
        "amb_15_瀑布轰鸣水汽弥漫_10s.wav",
        "amb_16_秋风吹过落叶沙沙_10s.wav",
        "amb_17_极地冰川冰层低沉共鸣_10s.wav",
        "amb_18_静谧茶室沸水咕嘟声_10s.wav",
        "amb_19_高空云端气流呼啸_10s.wav",
        "amb_20_雨滴轻敲荷叶清脆声_10s.wav",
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
        "sfx_35_低音下潜震动冲击_SubDropImpact.wav",
        "sfx_36_极速风声左到右掠过_PanWhooshLR.wav",
        "sfx_37_清脆木鱼禅意单响_WoodenBlock.wav",
        "sfx_38_金属硬币旋转落地_CoinSpin.wav",
        "sfx_39_魔法星辰闪烁滑音_StarGlissando.wav",
        "sfx_40_电子界面确认双哔声_UIConfirmBeep.wav",
        "sfx_41_电子界面错误低提示_UIErrorBuzz.wav",
        "sfx_42_重型石门缓缓开启_StoneDoorRumble.wav",
        "sfx_43_弓箭破空疾驰呼啸_ArrowZip.wav",
        "sfx_44_火焰瞬间燃起爆燃_FireIgnite.wav",
        "sfx_45_清脆冰块碎裂声_IceCrack.wav",
        "sfx_46_电影铜锣渐强定音_CinemaGongSwell.wav",
        "sfx_47_轻柔翻书纸张沙沙_PageFlip.wav",
        "sfx_48_心跳双响低频收尾_SingleHeartbeat.wav",
        "sfx_49_数据流高速传输音_DataStreamBurst.wav",
        "sfx_50_空灵竖琴琶音转场_HarpSweep.wav",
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

    if errors:
        print(f"[FAIL] V4 audio self-verification found {len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("[PASS] ALL V4 audio-3d Round 2 SELF-CHECKS PASSED (bgm_17..22 WAV+MP3, amb_15..20, sfx_35..50)!")


def main() -> None:
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    AMB_DIR.mkdir(parents=True, exist_ok=True)
    SFX_DIR.mkdir(parents=True, exist_ok=True)

    build_v4_bgms()
    build_v4_ambience()
    build_v4_sfx()
    self_verify()


if __name__ == "__main__":
    main()
