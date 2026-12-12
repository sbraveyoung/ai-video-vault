#!/usr/bin/env python3
"""V11c: Generate 30 exact-bar BPM-labeled drum loops (drum_01..30.wav, 8-16s) and
40 broadcast audio idents & cliffhanger stingers (sting_01..40.wav, 2.0-5.0s).
Strictly ZERO human voices/speech. 48kHz 16-bit stereo WAV.
"""

from __future__ import annotations

import math
import sys
import wave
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
)
from build_v4_audio_pack2 import synth_conga, synth_guqin_note, synth_marimba, synth_upright_pizz
from build_v5_audio_pack3 import synth_cinema_piano, synth_crash_cymbal
from build_v7_audio_pack5 import synth_808_glide
from build_v8_audio_pack6 import synth_crystal_bowl, synth_music_box
from v11_score_engine import (
    _apply_filt,
    synth_brass_horn,
    synth_cello_solo,
    synth_gong,
    synth_harp_gliss,
    synth_ride_cymbal,
    synth_rim_tick,
    synth_riser,
    synth_shaker,
    synth_sub_impact,
    synth_taiko,
    synth_timpani,
)

DRUM_DIR = ROOT / "02_audio_音频素材" / "rhythm_drums_卡点鼓组与节拍循环"
STING_DIR = ROOT / "02_audio_音频素材" / "stingers_and_logos_片头片尾音效标识"


def _save_loop_wav(path: Path, stereo: np.ndarray, target_db: float = -1.5) -> None:
    arr = np.asarray(stereo, dtype=np.float64)
    arr = arr - np.mean(arr, axis=0, keepdims=True)
    fade_n = min(32, arr.shape[0] // 8)
    if fade_n > 1:
        r = np.linspace(0.0, 1.0, fade_n)[:, None]
        arr[:fade_n] *= r
        arr[-fade_n:] *= r[::-1]
    peak = float(np.max(np.abs(arr)))
    if peak > 1e-8:
        arr = np.tanh(arr / max(peak, 1.0) * 1.15)
        peak2 = float(np.max(np.abs(arr)))
        arr = arr * ((10.0 ** (target_db / 20.0)) / max(peak2, 1e-8))
    pcm = np.clip(arr * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def _metal_clank(dur: float = 0.22, f0: float = 420.0, seed: int = 1) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(seed)
    sig = sum((1.0 / (1 + 0.5 * i)) * np.sin(2 * math.pi * f0 * r * t) * np.exp(-t * (12 + 7 * i))
              for i, r in enumerate([1.0, 1.58, 2.31, 3.47]))
    nz = _apply_filt(rng.standard_normal(n), butter_band(1800.0, 8500.0, 2)) * np.exp(-t * 32.0) * 0.45
    return np.tanh((sig + nz) * 1.4) * 0.72


def _bell_tone(dur: float, freqs: list[float], dec: float = 2.6) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n, dtype=np.float64)
    for i, f in enumerate(freqs):
        sig += (1.0 / (1.0 + 0.35 * i)) * (np.sin(2 * math.pi * f * t) + 0.25 * np.sin(2 * math.pi * f * 2.76 * t) * np.exp(-t * dec * 2)) * np.exp(-t * dec)
    return sig * (1.0 - np.exp(-t * 240.0))


def _render_drum_loop(spec: tuple) -> tuple[str, float]:
    name, bpm, bars, fam, seed = spec
    beat = 60.0 / bpm
    bar_s = 4.0 * beat
    dur = bars * bar_s
    n_loop = int(round(dur * SR))
    buf = np.zeros((n_loop + int(1.8 * SR), 2), dtype=np.float64)
    swing = 0.08 * beat if fam in ("lofi", "jazz", "boombap") else (0.04 * beat if fam == "funk" else 0.0)
    k_lo = 38.0 + (seed % 7) * 1.8

    for bar in range(bars):
        t0 = bar * bar_s
        is_fill = (bar == bars - 1) or (bars == 8 and bar == 3)
        if fam == "trap":
            kicks = [0.0, 0.75, 2.5] if (seed % 2 == 0) else [0.0, 1.5, 2.25, 3.5]
            for b in kicks:
                place(buf, synth_kick(0.34, 132.0, k_lo), t0 + b * beat, gain=0.88)
                if b in (0.0, 2.5, 2.25):
                    place(buf, synth_808_glide(34 + (seed % 5), 34 + (seed % 5), beat * 1.1), t0 + b * beat, gain=0.52)
            place(buf, synth_snare_clap(0.22, seed + bar), t0 + 2.0 * beat, gain=0.76)
            for i in range(8):
                place(buf, synth_hihat(0.055, open_hat=(i == 6), seed=seed + i), t0 + i * 0.5 * beat, gain=0.40, pan=0.22 if i % 2 else -0.18)
            if is_fill or (bar % 2 == 1):
                for r in range(6):
                    place(buf, synth_hihat(0.04, False, seed + 50 + r), t0 + (3.0 + r * (1.0 / 6.0)) * beat, gain=0.30 + 0.04 * r, pan=-0.35 + 0.14 * r)
        elif fam == "taiko":
            pat = [0.0, 0.75, 1.5, 2.0, 3.0, 3.5] if (seed % 2 == 0) else [0.0, 1.0, 1.75, 2.5, 3.0]
            for j, b in enumerate(pat):
                place(buf, synth_taiko(0.62, 58.0 + (seed % 4) * 5.0 + (12.0 if j % 2 else 0.0), rim=(j % 3 == 2)), t0 + b * beat, gain=0.85, pan=-0.22 + 0.44 * (j % 2))
            for b in [1.0, 2.5, 3.5]:
                place(buf, synth_woodblock(0.075, 760.0 + (seed % 5) * 65.0), t0 + b * beat, gain=0.46, pan=0.26)
            if is_fill:
                for k in range(4):
                    place(buf, synth_taiko(0.42, 66.0 + k * 6.0), t0 + (3.0 + k * 0.25) * beat, gain=0.55 + 0.09 * k)
        elif fam == "pop":
            for b in [0.0, 1.0, 2.0, 3.0]:
                place(buf, synth_kick(0.32, 136.0, k_lo + 4.0), t0 + b * beat, gain=0.86)
            for b in [1.0, 3.0]:
                place(buf, synth_snare_clap(0.20, seed + bar), t0 + b * beat, gain=0.74, pan=0.05)
            for i in range(8):
                place(buf, synth_hihat(0.065, open_hat=(i % 2 == 1), seed=seed + i), t0 + i * 0.5 * beat, gain=0.44 if i % 2 else 0.24, pan=0.22)
            if is_fill:
                for k in range(4):
                    place(buf, synth_snare_clap(0.16, seed + 80 + k), t0 + (3.0 + k * 0.25) * beat, gain=0.42 + 0.1 * k)
        elif fam == "funk":
            for b in [0.0, 0.75, 2.0, 2.75]:
                place(buf, synth_kick(0.28, 128.0, 48.0), t0 + b * beat, gain=0.82)
            for b in [1.0, 3.0]:
                place(buf, synth_snare_clap(0.18, seed + bar), t0 + b * beat, gain=0.72)
            for b in [1.75, 3.75]:
                place(buf, synth_snare_clap(0.12, seed + 33), t0 + b * beat, gain=0.28, pan=-0.12)
            for i in range(16):
                off = swing if (i % 2 == 1) else 0.0
                place(buf, synth_hihat(0.05, open_hat=(i == 10), seed=seed + i), t0 + i * 0.25 * beat + off, gain=0.34, pan=0.22)
        elif fam == "cyber":
            for b in [0.0, 1.0, 2.0, 2.5, 3.0]:
                place(buf, synth_kick(0.34, 150.0, 40.0), t0 + b * beat, gain=0.86)
            for b in [1.0, 3.0]:
                place(buf, _metal_clank(0.24, 340.0 + (seed % 4) * 75.0, seed + bar), t0 + b * beat, gain=0.74, pan=-0.14)
                place(buf, synth_snare_clap(0.22, seed + bar), t0 + b * beat, gain=0.48, pan=0.14)
            for i in range(8):
                place(buf, synth_rim_tick(0.05, 1900.0 + (i % 3) * 380.0, seed + i), t0 + i * 0.5 * beat, gain=0.36, pan=-0.3 + 0.6 * (i % 2))
        elif fam in ("lofi", "jazz", "boombap"):
            kicks = [0.0, 2.5] if fam == "lofi" else ([0.0, 1.5, 2.75] if fam == "boombap" else [0.0, 2.0])
            for b in kicks:
                place(buf, synth_kick(0.34, 102.0, 46.0), t0 + b * beat, gain=0.78 if fam != "jazz" else 0.48)
            for b in [1.0, 3.0]:
                if fam == "jazz":
                    place(buf, synth_shaker(0.11, seed + int(b)), t0 + b * beat, gain=0.48, pan=-0.22)
                else:
                    place(buf, synth_snare_clap(0.22, seed + bar), t0 + b * beat, gain=0.68)
            for i in range(8):
                off = swing if (i % 2 == 1) else 0.0
                if fam == "jazz":
                    place(buf, synth_ride_cymbal(0.42, bell=(i in (2, 6)), seed=seed + i), t0 + i * 0.5 * beat + off, gain=0.46, pan=0.28)
                else:
                    place(buf, synth_hihat(0.075, open_hat=(i == 6), seed=seed + i), t0 + i * 0.5 * beat + off, gain=0.34, pan=0.18)
                    place(buf, synth_shaker(0.07, seed + 90 + i), t0 + i * 0.5 * beat + off, gain=0.24, pan=-0.24)
        elif fam == "wood":
            for i in range(8):
                f = 720.0 + ((i + seed) % 4) * 190.0
                place(buf, synth_woodblock(0.07, f), t0 + i * 0.5 * beat, gain=0.52 if i % 2 == 0 else 0.32, pan=-0.30 + 0.60 * (i % 2))
            for b, cf in [(0.0, 190.0), (1.5, 245.0), (2.0, 210.0), (3.0, 275.0)]:
                place(buf, synth_conga(0.22, cf), t0 + b * beat, gain=0.58, pan=-0.20 if b < 2 else 0.20)
            place(buf, synth_kick(0.26, 108.0, 50.0), t0, gain=0.56)
            place(buf, synth_rim_tick(0.05, 1620.0, seed + bar), t0 + 2.0 * beat, gain=0.46)
        else:  # hybrid cinematic
            for b in [0.0, 1.5, 2.0, 3.5]:
                place(buf, synth_taiko(0.58, 56.0), t0 + b * beat, gain=0.82)
                place(buf, synth_kick(0.36, 128.0, 38.0), t0 + b * beat, gain=0.56)
            for b in [1.0, 3.0]:
                place(buf, synth_snare_clap(0.28, seed + bar), t0 + b * beat, gain=0.74)
                place(buf, _metal_clank(0.22, 480.0, seed + bar), t0 + b * beat, gain=0.38, pan=0.24)
            for i in range(8):
                place(buf, synth_shaker(0.06, seed + i), t0 + i * 0.5 * beat, gain=0.36, pan=-0.25 if i % 2 else 0.25)
            if is_fill:
                for k in range(8):
                    place(buf, synth_timpani(41 + (k % 3) * 2, 0.45), t0 + (2.0 + k * 0.25) * beat, gain=0.35 + 0.06 * k)

    rev = add_stereo_reverb(buf, wet=0.14 if fam != "hybrid" else 0.24, decay_s=0.65 if fam != "hybrid" else 1.1)
    if fam == "lofi":
        rev = _apply_filt(rev, butter_low(5400.0, 2))
    out = rev[:n_loop].copy()
    spill = min(n_loop, rev.shape[0] - n_loop)
    out[:spill] += rev[n_loop : n_loop + spill]
    _save_loop_wav(DRUM_DIR / f"{name}.wav", out, target_db=-1.5)
    return name, dur


DRUMS_30: list[tuple] = [
    ("drum_01_陷阱说唱高速滚踩_TrapHiHatRoll_140bpm_8bar", 140, 8, "trap", 201),
    ("drum_02_暗黑808重击卡点_DarkTrap808Bounce_135bpm_8bar", 135, 8, "trap", 202),
    ("drum_03_快剪三连音陷阱鼓_TripletTrapCut_145bpm_8bar", 145, 8, "trap", 203),
    ("drum_04_潮流街舞硬核鼓组_StreetTrapPunch_130bpm_8bar", 130, 8, "trap", 204),
    ("drum_05_极速燃剪150陷阱_HyperTrapSprint_150bpm_8bar", 150, 8, "trap", 205),
    ("drum_06_古风战场大鼓齐鸣_TaikoWarMarch_120bpm_8bar", 120, 8, "taiko", 206),
    ("drum_07_武侠急促梆子战鼓_WuxiaClapperBattle_136bpm_8bar", 136, 8, "taiko", 207),
    ("drum_08_史诗重鼓回响卡点_EpicTaikoThunder_100bpm_4bar", 100, 4, "taiko", 208),
    ("drum_09_国潮电音太鼓节奏_GuochaoTaikoBeat_128bpm_8bar", 128, 8, "taiko", 209),
    ("drum_10_宫廷仪仗庄严鼓点_ImperialDrumCadence_90bpm_4bar", 90, 4, "taiko", 210),
    ("drum_11_抖音爆款四拍重卡_FourOnFloorPop_124bpm_8bar", 124, 8, "pop", 211),
    ("drum_12_轻快带货拍手节奏_UpbeatClapGroove_120bpm_4bar", 120, 4, "pop", 212),
    ("drum_13_都市时尚浩室节拍_ChicHousePulse_126bpm_8bar", 126, 8, "pop", 213),
    ("drum_14_放克切分弹跳鼓组_FunkSyncopatedKit_115bpm_4bar", 115, 4, "funk", 214),
    ("drum_15_高能电音双踩推进_EDMDriveKickHat_132bpm_8bar", 132, 8, "pop", 215),
    ("drum_16_赛博工业金属重击_CyberIndustrialStomp_122bpm_8bar", 122, 8, "cyber", 216),
    ("drum_17_故障科技微粒节拍_GlitchTechMicroBeat_128bpm_8bar", 128, 8, "cyber", 217),
    ("drum_18_暗黑机械脉冲鼓组_DarkMechPulse_110bpm_4bar", 110, 4, "cyber", 218),
    ("drum_19_高能机甲碎拍循环_CyberBreakbeat_142bpm_8bar", 142, 8, "cyber", 219),
    ("drum_20_复古磁带懒散碎拍_LofiDustySwing_80bpm_4bar", 80, 4, "lofi", 220),
    ("drum_21_深夜爵士轻扫鼓刷_MidnightJazzBrush_88bpm_4bar", 88, 4, "jazz", 221),
    ("drum_22_经典嘻哈重踩律动_BoomBapClassic_92bpm_4bar", 92, 4, "boombap", 222),
    ("drum_23_咖啡馆松弛沙锤鼓_CafeShakerGroove_96bpm_4bar", 96, 4, "lofi", 223),
    ("drum_24_科普干货木鱼滴答_ExplainerWoodClick_112bpm_4bar", 112, 4, "wood", 224),
    ("drum_25_财经倒计时精密节拍_FinanceClockPulse_105bpm_4bar", 105, 4, "wood", 225),
    ("drum_26_拉丁康加手鼓律动_LatinCongaGroove_118bpm_4bar", 118, 4, "wood", 226),
    ("drum_27_预告片混合史诗重击_TrailerHybridHits_125bpm_8bar", 125, 8, "hybrid", 227),
    ("drum_28_动作追逐高频军鼓_ActionChaseSnare_138bpm_8bar", 138, 8, "hybrid", 228),
    ("drum_29_悬疑心跳低频律动_SuspenseHeartbeatKit_85bpm_4bar", 85, 4, "hybrid", 229),
    ("drum_30_燃向反转渐强军鼓_ClimaxBuildDrums_148bpm_8bar", 148, 8, "hybrid", 230),
]


def _render_stinger(idx: int, name: str, dur: float, mode: str, notes: list[float]) -> tuple[str, float]:
    n = int(round(dur * SR))
    buf = np.zeros((n, 2), dtype=np.float64)
    seed = 3000 + idx * 19
    if mode == "boom":
        place(buf, synth_riser(min(0.85, dur * 0.25), 140.0, 2600.0, seed), 0.0, gain=0.45)
        t_hit = min(0.75, dur * 0.22)
        place(buf, synth_sub_impact(dur - t_hit, 118.0 - (idx % 4) * 8.0, 32.0, seed + 1), t_hit, gain=0.95)
        place(buf, synth_brass_horn(notes[0], dur - t_hit - 0.1, 1.15), t_hit, gain=0.58)
        place(buf, synth_crash_cymbal(min(2.2, dur - t_hit), seed + 2), t_hit, gain=0.46, pan=0.12)
        if idx == 7:
            for k, th in enumerate([0.1, 0.85, 1.65]):
                place(buf, synth_sub_impact(1.6, 125.0, 36.0, seed + k), th, gain=0.72 + 0.12 * k)
        elif idx == 6:
            place(buf, synth_cello_solo(notes[0] + 12, dur - 0.6), 0.4, gain=0.68)
    elif mode == "logo":
        place(buf, synth_shimmer_pad([m + 12 for m in notes], dur - 0.2), 0.15, gain=0.52)
        place(buf, synth_harp_gliss([m + 12 for m in notes] + [notes[0] + 24], min(1.4, dur * 0.45), -0.6, 0.6, seed), 0.05, gain=0.55)
        for i, m in enumerate(notes):
            t_n = 0.2 + i * 0.18
            place(buf, synth_cinema_piano(m + 12, dur - t_n - 0.1), t_n, gain=0.56, pan=-0.25 + 0.25 * i)
        if idx == 13:
            for m in notes[:3]:
                place(buf, synth_brass_horn(m, dur - 0.5, 1.25), 0.35, gain=0.48)
            place(buf, synth_timpani(notes[0] - 12, 1.4), 0.35, gain=0.65)
    elif mode == "chapter":
        step = min(0.24, (dur - 1.0) / max(len(notes), 1))
        for i, m in enumerate(notes):
            tn = 0.08 + i * step
            pan = -0.35 + 0.70 * (i / max(len(notes) - 1, 1))
            if idx == 15:
                place(buf, synth_karplus_pluck(m, dur - tn, 0.996, seed + i), tn, gain=0.58, pan=pan)
            elif idx == 17:
                place(buf, synth_acoustic_guitar(m, dur - tn, seed + i), tn, gain=0.62, pan=pan)
            elif idx == 18:
                place(buf, synth_music_box(m + 12, dur - tn), tn, gain=0.60, pan=pan)
            elif idx == 19:
                place(buf, synth_fm_epiano(m, dur - tn, 0.85), tn, gain=0.58, pan=pan)
            else:
                place(buf, synth_marimba(m, min(0.9, dur - tn)), tn, gain=0.68, pan=pan)
        place(buf, synth_warm_pad(notes[:3], dur - 0.3), 0.25, gain=0.28)
    elif mode == "suspense":
        place(buf, synth_riser(0.65, 220.0, 5200.0, seed), 0.0, gain=0.58)
        place(buf, synth_sub_impact(dur - 0.55, 95.0, 34.0, seed + 1), 0.55, gain=0.78)
        for i, m in enumerate(notes):
            sig = synth_bowed_string(m, dur - 0.5, tremolo_hz=9.5 if idx in (20, 24) else 0.0, accent=0.95)
            place(buf, sig, 0.45 + 0.04 * i, gain=0.52, pan=-0.3 + 0.3 * i)
        if idx in (21, 22):
            place(buf, synth_brass_horn(notes[0] - 12, dur - 0.5, 1.3), 0.50, gain=0.62)
        if idx == 25:
            place(buf, _metal_clank(dur - 0.4, 620.0, seed + 9), 0.35, gain=0.75)
    elif mode == "comedy":
        step = (dur - 0.65) / max(len(notes), 1)
        for i, m in enumerate(notes):
            tn = 0.06 + i * step
            pan = -0.3 + 0.6 * (i % 2)
            if idx in (26, 27, 30):
                place(buf, synth_upright_pizz(m, 0.55), tn, gain=0.78, pan=pan)
            elif idx == 28:
                place(buf, synth_marimba(m, 0.45), tn, gain=0.78, pan=pan)
            else:
                place(buf, synth_woodblock(0.08, midi_to_hz(m + 12)), tn, gain=0.78, pan=pan)
        place(buf, synth_woodblock(0.08, 1180.0), dur - 0.55, gain=0.62, pan=0.25)
    elif mode == "tech":
        freqs = [midi_to_hz(m) for m in notes]
        place(buf, _bell_tone(dur - 0.15, freqs, dec=2.4), 0.10, gain=0.62)
        for i, m in enumerate(notes):
            place(buf, synth_karplus_pluck(m + 12, 0.9, 0.994, seed + i), 0.06 + i * 0.12, gain=0.45, pan=-0.4 + 0.25 * i)
        place(buf, synth_supersaw_stab(notes[:3], min(1.4, dur * 0.45), 4200.0), 0.38, gain=0.35)
        if idx == 35:
            for k in range(5):
                place(buf, synth_rim_tick(0.05, 1800.0 + k * 420.0, seed + k), 0.08 + k * 0.08, gain=0.55)
    else:  # ancient
        place(buf, synth_gong(dur - 0.2, 108.0 + (idx % 3) * 14.0, seed), 0.15, gain=0.68)
        place(buf, synth_harp_gliss(notes, min(1.3, dur * 0.42), -0.65, 0.65, seed + 2), 0.05, gain=0.62)
        if idx == 37:
            place(buf, synth_bamboo_dizi(notes[-1], dur - 0.5, seed), 0.35, gain=0.64)
        elif idx == 38:
            place(buf, synth_taiko(0.7, 62.0), 0.15, gain=0.85)
            place(buf, _metal_clank(0.6, 880.0, seed + 5), 0.22, gain=0.65)
        elif idx == 39:
            place(buf, synth_guqin_note(notes[0], dur - 0.3, 2.0, harmonic=True), 0.25, gain=0.72)
            place(buf, synth_crystal_bowl(notes[0] + 12, dur - 0.2), 0.20, gain=0.48)
        elif idx == 40:
            for i, m in enumerate(notes[:4]):
                place(buf, _bell_tone(dur - 0.2 - i * 0.25, [midi_to_hz(m), midi_to_hz(m + 12)], 1.6), 0.15 + i * 0.25, gain=0.52, pan=-0.35 + 0.22 * i)

    out = add_stereo_reverb(buf, wet=0.32 if mode != "comedy" else 0.18, decay_s=min(1.8, dur * 0.48))
    tail = min(int(0.45 * SR), n // 4)
    out[-tail:] *= (np.linspace(1.0, 0.0, tail) ** 1.5)[:, None]
    save_stereo_wav(STING_DIR / f"{name}.wav", out, target_db=-1.5)
    return name, dur


STINGERS_40: list[tuple[int, str, float, str, list[float]]] = [
    (1, "sting_01_集尾悬念深渊重击_CliffhangerSubBoom_4s", 4.0, "boom", [38, 45]),
    (2, "sting_02_黑屏反转金属拖尾_DarkTwistMetalTail_4.5s", 4.5, "boom", [36, 42]),
    (3, "sting_03_爽剧高燃终结铜管_EpicBrassFinaleHit_3.5s", 3.5, "boom", [50, 57]),
    (4, "sting_04_宿命落幕低音共振_FateDropResonance_5s", 5.0, "boom", [40, 47]),
    (5, "sting_05_震慑揭晓断电轰鸣_ShockPowerDownBoom_3.5s", 3.5, "boom", [33, 40]),
    (6, "sting_06_悲情留白大提琴尾音_TragicCelloTail_4.5s", 4.5, "boom", [45, 52]),
    (7, "sting_07_预告片黑场三连重击_TrailerTripleHit_4s", 4.0, "boom", [38, 45]),
    (8, "sting_08_品牌璀璨星光和弦_BrandShimmerChord_3.5s", 3.5, "logo", [60, 64, 67, 71]),
    (9, "sting_09_高奢黑金质感片头_LuxuryGoldLogo_4s", 4.0, "logo", [53, 57, 60, 64]),
    (10, "sting_10_温暖电影钢琴标识_CinemaPianoIdent_4s", 4.0, "logo", [55, 59, 62, 67]),
    (11, "sting_11_清新治愈风铃开场_FreshChimeReveal_3s", 3.0, "logo", [62, 66, 69, 74]),
    (12, "sting_12_梦幻光晕琶音片头_DreamyArpLogo_3.5s", 3.5, "logo", [57, 61, 64, 69]),
    (13, "sting_13_宏大交响品牌定音_GrandBrandFanfare_4.5s", 4.5, "logo", [48, 55, 60, 64]),
    (14, "sting_14_章节切换马林巴上行_ChapterMarimbaRise_2.5s", 2.5, "chapter", [60, 64, 67, 72]),
    (15, "sting_15_竖琴滑奏优雅转章_HarpGlissChapter_3s", 3.0, "chapter", [60, 62, 64, 67, 69, 72, 76]),
    (16, "sting_16_科普专栏清亮双音_ExplainerChimeCue_2.2s", 2.2, "chapter", [69, 76, 81]),
    (17, "sting_17_纪录片温暖吉他转场_DocGuitarBreak_3s", 3.0, "chapter", [55, 59, 62, 67, 71]),
    (18, "sting_18_精致八音盒篇章开场_MusicBoxChapter_3.2s", 3.2, "chapter", [64, 67, 71, 76]),
    (19, "sting_19_电钢爵士轻巧过场_JazzEPianoSting_2.8s", 2.8, "chapter", [62, 65, 69, 72, 76]),
    (20, "sting_20_悬疑惊悚小提琴滑刺_SuspenseViolinStab_3s", 3.0, "suspense", [72, 73, 78]),
    (21, "sting_21_真相浮现铜管低吼_TruthBrassSwell_4s", 4.0, "suspense", [50, 51, 56]),
    (22, "sting_22_阴谋揭穿不协和弦_ConspiracyDissonance_3.5s", 3.5, "suspense", [57, 63, 64]),
    (23, "sting_23_心跳骤停反抽重击_ReverseSuckImpact_3s", 3.0, "suspense", [48, 54, 55]),
    (24, "sting_24_密室发现弦乐震音_MysteryTremoloCue_3.5s", 3.5, "suspense", [64, 65, 70]),
    (25, "sting_25_恐怖回廊金属刮擦_HorrorMetalScrape_4s", 4.0, "suspense", [60, 61, 66]),
    (26, "sting_26_搞笑尴尬拨弦收尾_ComedyPizzPunchline_2.2s", 2.2, "comedy", [67, 64, 62, 60, 55]),
    (27, "sting_27_翻车滑稽下行音阶_FailSlideDownSting_2.5s", 2.5, "comedy", [72, 70, 68, 66, 63, 60]),
    (28, "sting_28_俏皮马林巴眨眼梗_PlayfulMarimbaWink_2s", 2.0, "comedy", [69, 72, 76, 81]),
    (29, "sting_29_呆萌木鱼双响接梗_QuirkyWoodblockGag_2.2s", 2.2, "comedy", [60, 67, 64, 72]),
    (30, "sting_30_欢脱弹跳喜剧结尾_BouncyComedyOutro_2.8s", 2.8, "comedy", [60, 64, 67, 72, 76, 72]),
    (31, "sting_31_科技晶体光束标识_TechCrystalIdent_3s", 3.0, "tech", [64, 69, 71, 76]),
    (32, "sting_32_AI矩阵脉冲启动音_AIMatrixBootLogo_3.5s", 3.5, "tech", [60, 67, 72, 74]),
    (33, "sting_33_未来全息谐波片头_HoloHarmonicIdent_3.2s", 3.2, "tech", [62, 69, 74, 78]),
    (34, "sting_34_极简电子玻璃定音_MinimalGlassTech_2.5s", 2.5, "tech", [67, 74, 79]),
    (35, "sting_35_赛博故障能量标识_CyberGlitchLogo_3.5s", 3.5, "tech", [57, 64, 69, 72]),
    (36, "sting_36_古风铜锣古筝扫弦_AncientGongGuzheng_4.5s", 4.5, "ancient", [62, 64, 67, 69, 74, 76, 79]),
    (37, "sting_37_仙侠竹笛灵动飞花_XianxiaFluteFlourish_3.5s", 3.5, "ancient", [64, 67, 69, 74, 76, 79]),
    (38, "sting_38_武侠出鞘战鼓定音_WuxiaDrumBladeSting_3.2s", 3.2, "ancient", [57, 60, 64, 69, 72]),
    (39, "sting_39_禅意古琴泛音落款_ZenGuqinHarmonicEnd_4.5s", 4.5, "ancient", [62, 69, 74, 76]),
    (40, "sting_40_盛世宫廷编钟片头_ImperialChimeLogo_4.2s", 4.2, "ancient", [60, 62, 64, 67, 72]),
]


def main() -> None:
    DRUM_DIR.mkdir(parents=True, exist_ok=True)
    STING_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Building {len(DRUMS_30)} seamless BPM drum loops...")
    for sp in DRUMS_30:
        n, d = _render_drum_loop(sp)
        print(f"  OK {n} ({d:.3f}s)")
    print(f"Building {len(STINGERS_40)} broadcast stingers & idents...")
    for idx, name, dur, mode, notes in STINGERS_40:
        n, d = _render_stinger(idx, name, dur, mode, notes)
        print(f"  OK {n} ({d:.2f}s)")


if __name__ == "__main__":
    main()
