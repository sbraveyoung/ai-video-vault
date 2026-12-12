#!/usr/bin/env python3
"""V12c: Generate 20 more exact-bar BPM-labeled drum loops (drum_31..50.wav, 85-160 BPM)
and 20 more broadcast 2-5s idents & episode stingers (sting_41..60.wav).
Strictly ZERO human voices/speech. 48kHz 16-bit stereo WAV.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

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
from v11c_rhythm_drums_and_stingers import (
    DRUM_DIR,
    STING_DIR,
    _bell_tone,
    _metal_clank,
    _save_loop_wav,
)


def _render_drum_pack2(spec: tuple) -> tuple[str, float]:
    name, bpm, bars, fam, seed = spec
    beat = 60.0 / bpm
    bar_s = 4.0 * beat
    dur = bars * bar_s
    n_loop = int(round(dur * SR))
    buf = np.zeros((n_loop + int(1.8 * SR), 2), dtype=np.float64)
    swing = 0.06 * beat if fam in ("dnb", "afro", "noir", "groove") else 0.0
    k_lo = 37.0 + (seed % 6) * 2.0

    for bar in range(bars):
        t0 = bar * bar_s
        is_fill = (bar == bars - 1) or (bars == 8 and bar == 3)
        if fam == "dnb":
            for b in [0.0, 2.5]:
                place(buf, synth_kick(0.28, 148.0, k_lo), t0 + b * beat, gain=0.90)
            for b in [1.0, 3.0]:
                place(buf, synth_snare_clap(0.18, seed + bar), t0 + b * beat, gain=0.82)
            for b in [1.75, 2.25, 3.75]:
                place(buf, synth_snare_clap(0.11, seed + 40 + bar), t0 + b * beat, gain=0.34, pan=-0.16)
            for i in range(16):
                place(buf, synth_hihat(0.04, open_hat=(i in (6, 14)), seed=seed + i),
                      t0 + i * 0.25 * beat, gain=0.36 if i % 2 == 0 else 0.22, pan=0.22 if i % 2 else -0.18)
        elif fam == "afro":
            for b in [0.0, 1.5, 2.5]:
                place(buf, synth_kick(0.32, 122.0, k_lo + 4.0), t0 + b * beat, gain=0.84)
            for b, cf in [(0.75, 195.0), (1.5, 255.0), (2.0, 220.0), (3.25, 280.0), (3.75, 205.0)]:
                place(buf, synth_conga(0.20, cf), t0 + b * beat, gain=0.60, pan=-0.25 if b < 2 else 0.25)
            for i in range(8):
                off = swing if i % 2 == 1 else 0.0
                place(buf, synth_shaker(0.06, seed + i), t0 + i * 0.5 * beat + off, gain=0.40, pan=0.26)
            place(buf, synth_rim_tick(0.05, 1480.0, seed + bar), t0 + 1.0 * beat, gain=0.48, pan=-0.20)
            place(buf, synth_rim_tick(0.05, 1620.0, seed + bar + 1), t0 + 3.0 * beat, gain=0.48, pan=0.20)
        elif fam == "synth":
            for b in [0.0, 1.0, 2.0, 3.0]:
                place(buf, synth_kick(0.36, 138.0, k_lo + 2.0), t0 + b * beat, gain=0.88)
            for b in [1.0, 3.0]:
                place(buf, synth_snare_clap(0.30, seed + bar), t0 + b * beat, gain=0.76)
            for i in range(8):
                place(buf, synth_hihat(0.06, open_hat=(i == 6), seed=seed + i), t0 + i * 0.5 * beat, gain=0.38, pan=-0.22 if i % 2 else 0.22)
            if is_fill:
                for k in range(4):
                    place(buf, synth_taiko(0.34, 88.0 - k * 10.0), t0 + (2.5 + k * 0.375) * beat, gain=0.58, pan=-0.35 + 0.22 * k)
        elif fam == "noir":
            for b in [0.0, 2.25]:
                place(buf, synth_kick(0.34, 96.0, 42.0), t0 + b * beat, gain=0.68)
            for b in [1.0, 3.0]:
                place(buf, synth_rim_tick(0.06, 1320.0, seed + bar), t0 + b * beat, gain=0.58, pan=-0.15)
            for i in range(8):
                off = swing if i % 2 == 1 else 0.0
                place(buf, synth_ride_cymbal(0.38, bell=(i in (2, 6)), seed=seed + i), t0 + i * 0.5 * beat + off, gain=0.44, pan=0.28)
            place(buf, synth_shaker(0.09, seed + 12), t0 + 1.5 * beat, gain=0.34, pan=-0.24)
        elif fam == "palace":
            for b in [0.0, 1.5, 2.0, 3.25]:
                place(buf, synth_taiko(0.60, 56.0 + (seed % 3) * 6.0), t0 + b * beat, gain=0.86)
            for b in [1.0, 2.5, 3.5]:
                place(buf, synth_woodblock(0.07, 820.0 + (seed % 4) * 70.0), t0 + b * beat, gain=0.52, pan=0.24)
            place(buf, synth_timpani(43, 0.72), t0 + 2.0 * beat, gain=0.56, pan=-0.22)
            if is_fill:
                for k in range(6):
                    place(buf, synth_taiko(0.38, 66.0 + k * 4.0, rim=(k % 2 == 1)), t0 + (2.5 + k * 0.25) * beat, gain=0.50 + 0.06 * k)
        elif fam == "clock":
            for i in range(16):
                f = 1950.0 if i % 4 == 0 else (1420.0 if i % 2 == 0 else 1120.0)
                place(buf, synth_rim_tick(0.042, f, seed + i), t0 + i * 0.25 * beat, gain=0.46 if i % 4 == 0 else 0.28, pan=-0.26 + 0.52 * (i % 2))
            for b in [0.0, 2.0]:
                place(buf, synth_kick(0.28, 108.0, 44.0), t0 + b * beat, gain=0.72)
            place(buf, synth_woodblock(0.065, 920.0), t0 + 1.0 * beat, gain=0.44, pan=0.20)
            place(buf, synth_woodblock(0.065, 760.0), t0 + 3.0 * beat, gain=0.44, pan=-0.20)
        elif fam == "groove":
            for b in [0.0, 0.75, 2.0, 2.75]:
                place(buf, synth_kick(0.30, 128.0, k_lo + 4.0), t0 + b * beat, gain=0.84)
            for b in [1.0, 3.0]:
                place(buf, synth_snare_clap(0.19, seed + bar), t0 + b * beat, gain=0.76)
            for i in range(8):
                off = swing if i % 2 == 1 else 0.0
                place(buf, synth_hihat(0.055, open_hat=(i == 5), seed=seed + i), t0 + i * 0.5 * beat + off, gain=0.38, pan=0.22)
                place(buf, synth_808_glide(36, 36, beat * 0.45), t0 + (0.0 if i == 0 else 2.0) * beat, gain=0.22 if i in (0, 4) else 0.0)
        else:  # industrial / trailer rock
            for b in [0.0, 0.5, 2.0, 2.5, 3.5]:
                place(buf, synth_kick(0.34, 146.0, 38.0), t0 + b * beat, gain=0.88)
            for b in [1.0, 3.0]:
                place(buf, _metal_clank(0.24, 360.0 + (seed % 5) * 65.0, seed + bar), t0 + b * beat, gain=0.72, pan=-0.18)
                place(buf, synth_snare_clap(0.26, seed + bar), t0 + b * beat, gain=0.68, pan=0.18)
            for i in range(8):
                place(buf, synth_hihat(0.07, open_hat=(i % 2 == 1), seed=seed + i), t0 + i * 0.5 * beat, gain=0.38)
            if is_fill:
                for k in range(4):
                    place(buf, synth_taiko(0.45, 58.0 + k * 6.0), t0 + (3.0 + k * 0.25) * beat, gain=0.62 + 0.07 * k)

    rev = add_stereo_reverb(buf, wet=0.16 if fam not in ("palace", "noir") else 0.24, decay_s=0.75)
    if fam == "noir":
        rev = _apply_filt(rev, butter_low(6200.0, 2))
    out = rev[:n_loop].copy()
    spill = min(n_loop, rev.shape[0] - n_loop)
    out[:spill] += rev[n_loop : n_loop + spill]
    _save_loop_wav(DRUM_DIR / f"{name}.wav", out, target_db=-1.5)
    return name, dur


DRUMS_31_50: list[tuple] = [
    ("drum_31_黑色探案鼓刷低频_NoirDetectiveRim_86bpm_4bar", 86, 4, "noir", 331),
    ("drum_32_深夜庭审钟摆滴答_CourtroomClockPulse_90bpm_4bar", 90, 4, "clock", 332),
    ("drum_33_复古灵魂爵士切分_RetroSoulPocket_94bpm_4bar", 94, 4, "groove", 333),
    ("drum_34_医疗急诊心跳秒针_HospitalMonitorTick_98bpm_4bar", 98, 4, "clock", 334),
    ("drum_35_宫廷祭礼编鼓仪仗_PalaceCeremonyTaiko_102bpm_4bar", 102, 4, "palace", 335),
    ("drum_36_热带康加夏日律动_TropicalAfroConga_106bpm_4bar", 106, 4, "afro", 336),
    ("drum_37_现代商战精密脉动_CorporateTechClock_110bpm_4bar", 110, 4, "clock", 337),
    ("drum_38_热带沙锤海岛节拍_IslandShakerGroove_114bpm_4bar", 114, 4, "afro", 338),
    ("drum_39_八零合成波复古重鼓_Retro80sGatedSnare_118bpm_8bar", 118, 8, "synth", 339),
    ("drum_40_时尚走秀低音弹跳_RunwayBounceKit_122bpm_8bar", 122, 8, "groove", 340),
    ("drum_41_霓虹公路合成推进_NeonDriveSynthKit_126bpm_8bar", 126, 8, "synth", 341),
    ("drum_42_武侠擂鼓急促变阵_WuxiaTimpaniCharge_130bpm_8bar", 130, 8, "palace", 342),
    ("drum_43_机甲重工铁砧战鼓_MechaAnvilIndustrial_134bpm_8bar", 134, 8, "ind", 343),
    ("drum_44_动作逃亡高速碎拍_ChaseBreakbeatDrive_138bpm_8bar", 138, 8, "dnb", 344),
    ("drum_45_仙侠破阵战鼓奔雷_XianxiaThunderDrums_142bpm_8bar", 142, 8, "palace", 345),
    ("drum_46_赛博追击金属踩镲_CyberChaseMetalKit_146bpm_8bar", 146, 8, "ind", 346),
    ("drum_47_极限卡点液态鼓贝_LiquidDnBFastCut_150bpm_8bar", 150, 8, "dnb", 347),
    ("drum_48_爆燃终局双踩冲击_FinaleHyperRockKit_154bpm_8bar", 154, 8, "ind", 348),
    ("drum_49_极速神经碎拍冲刺_NeuroDnBSprint_158bpm_8bar", 158, 8, "dnb", 349),
    ("drum_50_超高速预告片重击_Hyper160TrailerPulse_160bpm_8bar", 160, 8, "dnb", 350),
]


def _render_stinger_pack2(idx: int, name: str, dur: float, mode: str, notes: list[float]) -> tuple[str, float]:
    n = int(round(dur * SR))
    buf = np.zeros((n, 2), dtype=np.float64)
    seed = 4000 + idx * 23
    if mode == "legal":
        place(buf, synth_taiko(0.32, 115.0, rim=True), 0.12, gain=0.88)
        place(buf, synth_sub_impact(dur - 0.15, 110.0, 34.0, seed), 0.15, gain=0.86)
        place(buf, synth_cello_solo(notes[0], dur - 0.3), 0.25, gain=0.62, pan=-0.16)
        place(buf, synth_brass_horn(notes[1], dur - 0.45, 1.1), 0.35, gain=0.50, pan=0.18)
    elif mode == "medical":
        for k in range(3):
            place(buf, _bell_tone(0.24, [1320.0 + k * 240.0], dec=7.5), 0.10 + k * 0.42, gain=0.58)
        place(buf, synth_sub_impact(dur - 1.2, 92.0, 32.0, seed + 1), 1.35, gain=0.80)
        place(buf, synth_bowed_string(notes[0], dur - 1.2, tremolo_hz=8.5, accent=0.9), 1.30, gain=0.52)
    elif mode == "finance":
        for i, m in enumerate(notes):
            tn = 0.08 + i * 0.16
            place(buf, synth_marimba(m, 0.55), tn, gain=0.66, pan=-0.3 + 0.2 * i)
            place(buf, synth_cinema_piano(m + 12, dur - tn - 0.1), tn + 0.05, gain=0.44, pan=0.25 - 0.15 * i)
        place(buf, synth_shimmer_pad([x + 12 for x in notes[:3]], dur - 0.4), 0.35, gain=0.42)
    elif mode == "noir":
        place(buf, synth_upright_pizz(notes[0], 0.8), 0.10, gain=0.72)
        place(buf, synth_ride_cymbal(1.4, bell=True, seed=seed), 0.12, gain=0.52, pan=0.25)
        for i, m in enumerate(notes[1:]):
            place(buf, synth_fm_epiano(m, dur - 0.3 - i * 0.22, 0.8), 0.24 + i * 0.22, gain=0.58, pan=-0.25 + 0.25 * i)
    elif mode == "xianxia":
        place(buf, synth_gong(dur - 0.2, 104.0 + (idx % 3) * 12.0, seed), 0.12, gain=0.64)
        place(buf, synth_harp_gliss(notes, min(1.4, dur * 0.42), -0.6, 0.6, seed + 1), 0.04, gain=0.64)
        place(buf, synth_bamboo_dizi(notes[-1], dur - 0.45, seed + 2), 0.30, gain=0.62)
        place(buf, synth_crystal_bowl(notes[0] + 12, dur - 0.2), 0.18, gain=0.45)
    elif mode == "tvc":
        place(buf, synth_riser(0.55, 320.0, 4800.0, seed), 0.0, gain=0.42)
        place(buf, synth_supersaw_stab(notes[:3], dur - 0.55, 3800.0), 0.50, gain=0.48)
        place(buf, _bell_tone(dur - 0.5, [midi_to_hz(m + 12) for m in notes[:3]], 2.2), 0.52, gain=0.58)
        place(buf, synth_crash_cymbal(1.4, seed + 3), 0.50, gain=0.38, pan=0.14)
    else:  # trailer / reveal
        place(buf, synth_riser(min(1.1, dur * 0.32), 140.0, 3600.0, seed), 0.0, gain=0.54)
        th = min(1.0, dur * 0.30)
        place(buf, synth_sub_impact(dur - th, 126.0, 30.0, seed + 2), th, gain=0.95)
        place(buf, synth_taiko(0.68, 56.0), th, gain=0.74)
        place(buf, _metal_clank(0.75, 520.0, seed + 3), th + 0.02, gain=0.52, pan=-0.2)
        place(buf, synth_brass_horn(notes[0], dur - th - 0.1, 1.22), th, gain=0.58, pan=0.15)
        if len(notes) > 2:
            place(buf, synth_guqin_note(notes[2], dur - th - 0.1, 1.8, harmonic=True), th + 0.15, gain=0.48)

    out = add_stereo_reverb(buf, wet=0.32, decay_s=min(1.8, dur * 0.48))
    tail = min(int(0.45 * SR), n // 4)
    out[-tail:] *= (np.linspace(1.0, 0.0, tail) ** 1.5)[:, None]
    save_stereo_wav(STING_DIR / f"{name}.wav", out, target_db=-1.5)
    return name, dur


STINGERS_41_60: list[tuple[int, str, float, str, list[float]]] = [
    (41, "sting_41_法槌定音肃静重击_CourtroomGavelSting_3.5s", 3.5, "legal", [45, 52]),
    (42, "sting_42_证据确凿大提琴转折_EvidenceRevealCello_4s", 4.0, "legal", [43, 50]),
    (43, "sting_43_急诊警报心跳骤停_HospitalPulseDrop_3.5s", 3.5, "medical", [66, 67]),
    (44, "sting_44_监护仪长鸣悬疑截断_MonitorFlatlineSting_4s", 4.0, "medical", [64, 65]),
    (45, "sting_45_财经数据清亮片头_FinanceDataIdent_2.8s", 2.8, "finance", [60, 64, 67, 72]),
    (46, "sting_46_宏观研报钢琴定调_MacroReportPianoCue_3.2s", 3.2, "finance", [62, 66, 69, 74]),
    (47, "sting_47_季度财报数据上扬_QuarterlyRiseChime_2.5s", 2.5, "finance", [64, 67, 71, 76]),
    (48, "sting_48_黑爵士侦探线索浮现_NoirClueJazzSting_3.2s", 3.2, "noir", [38, 62, 65, 68, 72]),
    (49, "sting_49_雨夜推理电钢尾音_RainyMysteryEPiano_3.5s", 3.5, "noir", [40, 64, 67, 70, 74]),
    (50, "sting_50_仙侠渡劫金钟飞升_XianxiaAscensionBell_4.5s", 4.5, "xianxia", [62, 64, 67, 69, 74, 76]),
    (51, "sting_51_御剑破云笛声长鸣_SwordFlightFluteSting_3.8s", 3.8, "xianxia", [64, 67, 69, 71, 76, 79]),
    (52, "sting_52_深宫诏书玉磬定音_ImperialDecreeChime_4.2s", 4.2, "xianxia", [60, 62, 64, 67, 72, 74]),
    (53, "sting_53_高奢新品闪耀揭幕_LuxuryProductReveal_3s", 3.0, "tvc", [60, 64, 67, 71]),
    (54, "sting_54_电商大促璀璨光效标识_EcommerceFlashIdent_2.4s", 2.4, "tvc", [62, 66, 69, 74]),
    (55, "sting_55_科技硬件晶体启动音_HardwareCrystalBoot_3.2s", 3.2, "tvc", [64, 69, 71, 76]),
    (56, "sting_56_逆袭爽剧霸总登场重击_CEOEntranceBoom_4s", 4.0, "trailer", [45, 52, 69]),
    (57, "sting_57_三幕预告黑场双连炸_TrailerDoubleSlam_4.5s", 4.5, "trailer", [38, 45, 62]),
    (58, "sting_58_终章大结局宿命铜管_SeasonFinaleHorn_5s", 5.0, "trailer", [40, 47, 64]),
    (59, "sting_59_赛博断网脉冲冲击_CyberEMPKillSting_3s", 3.0, "trailer", [42, 48]),
    (60, "sting_60_开箱高光清脆转场定音_UnboxingSparkSting_2.2s", 2.2, "finance", [67, 71, 74, 79]),
]


def main() -> None:
    DRUM_DIR.mkdir(parents=True, exist_ok=True)
    STING_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Building {len(DRUMS_31_50)} BPM drum loops (drum_31..50)...")
    for sp in DRUMS_31_50:
        n, d = _render_drum_pack2(sp)
        print(f"  OK {n} ({d:.3f}s)")
    print(f"Building {len(STINGERS_41_60)} broadcast stingers (sting_41..60)...")
    for idx, name, dur, mode, notes in STINGERS_41_60:
        n, d = _render_stinger_pack2(idx, name, dur, mode, notes)
        print(f"  OK {n} ({d:.2f}s)")


if __name__ == "__main__":
    main()
