#!/usr/bin/env python3
"""V11b: Generate 12 full-length 48-60s structured instrumental scores (track_13..track_24).
Outputs 48kHz 16-bit stereo WAV + 192k MP3 into 02_audio_音频素材/full_tracks_完整结构长配乐_60s/.
Strictly ZERO human voices/speech.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_audio_pack import place
from build_v8_audio_pack6 import synth_crystal_bowl
from v11_score_engine import (
    export_full_track,
    synth_brass_horn,
    synth_gong,
    synth_harp_gliss,
    synth_sub_impact,
    synth_taiko,
    synth_timpani,
)


def _hook_palace(buf, ctx):
    bar = ctx["bar_s"]
    s_g, s_c, s_o = ctx["sec_starts"][1], ctx["sec_starts"][3], ctx["sec_starts"][4]
    place(buf, synth_gong(4.0, 102.0, seed=1601), s_g * bar, gain=0.50)
    place(buf, synth_gong(4.5, 96.0, seed=1602), s_c * bar, gain=0.62)
    for bar_i in range(s_c, s_o):
        place(buf, synth_taiko(0.65, 58.0), bar_i * bar, gain=0.55)


def _hook_horror(buf, ctx):
    b, bar = ctx["beat"], ctx["bar_s"]
    s_b, s_c = ctx["sec_starts"][2], ctx["sec_starts"][3]
    place(buf, synth_gong(5.0, 74.0, seed=2101), s_b * bar, gain=0.45)
    for k in range(4):
        place(buf, synth_sub_impact(1.6, 85.0, 29.0, seed=2110 + k), (s_c + k) * bar + 2.0 * b, gain=0.52)


def _hook_heroic(buf, ctx):
    bar = ctx["bar_s"]
    s_c, s_o = ctx["sec_starts"][3], ctx["sec_starts"][4]
    fanfare = [55, 60, 62, 64, 67, 65, 64, 67]
    for i, bar_i in enumerate(range(s_c, s_o)):
        m = fanfare[i % len(fanfare)]
        place(buf, synth_brass_horn(m, bar * 0.9, brightness=1.22), bar_i * bar, gain=0.44, pan=-0.24)
        place(buf, synth_brass_horn(m + 7, bar * 0.9, brightness=1.15), bar_i * bar, gain=0.30, pan=0.24)
        place(buf, synth_timpani(m - 12, 0.95), bar_i * bar, gain=0.42)


def _hook_zen(buf, ctx):
    dur = ctx["dur_s"]
    bowls = [(2.0, 62), (12.0, 69), (24.0, 67), (36.0, 74), (48.0, 62)]
    for t_ev, m in bowls:
        if t_ev < dur - 5.0:
            place(buf, synth_crystal_bowl(m, 6.2), t_ev, gain=0.42, pan=-0.18 if m % 2 else 0.18)
    place(buf, synth_harp_gliss([62, 64, 67, 69, 74, 76], 2.0, -0.5, 0.5, seed=2401), 35.0, gain=0.35)


TRACKS_13_24: list[tuple[str, dict]] = [
    (
        "track_13_悬疑探案滴答推理_MysteryInvestigationTicking_108bpm_56s",
        {
            "bpm": 108, "dur_s": 56.0, "seed": 1113,
            "chords_groove": [[40, 43, 47], [40, 43, 48], [38, 42, 45], [39, 42, 47]],
            "chords_break": [[36, 40, 43], [38, 42, 45], [40, 43, 47], [39, 42, 47]],
            "chords_climax": [[40, 43, 47], [43, 47, 50], [45, 48, 52], [39, 42, 47]],
            "outro_chord": [40, 43, 47],
            "pad_kind": "drone", "bass_kind": "pizz", "arp_kind": "musicbox",
            "lead_kind": "piano", "break_kind": "musicbox", "counter_kind": "tremolo",
            "drum_style": "ticking", "fx_mode": "cinema", "reverb_wet": 0.30, "reverb_decay": 1.5,
            "melody_a": [(0.0, 64, 1.5), (1.5, 67, 1.0), (2.5, 66, 1.5), (4.0, 64, 2.0),
                         (6.5, 63, 1.5), (8.0, 64, 2.0), (10.5, 71, 2.0), (13.0, 69, 2.0)],
            "melody_break": [(0.0, 76, 1.5), (2.0, 75, 1.5), (4.0, 71, 2.0), (7.0, 72, 2.0), (10.0, 71, 2.5)],
            "melody_climax": [(0.0, 76, 1.5), (1.5, 79, 1.0), (2.5, 78, 1.5), (4.0, 76, 2.0),
                              (6.5, 75, 1.5), (8.5, 76, 2.0), (11.0, 83, 3.0)],
        },
    ),
    (
        "track_14_星际宇宙科幻奇观_CosmicSciFiWonder_90bpm_60s",
        {
            "bpm": 90, "dur_s": 60.0, "seed": 1114,
            "chords_groove": [[48, 55, 60], [46, 53, 58], [41, 48, 53], [43, 50, 55]],
            "chords_break": [[45, 52, 57], [41, 48, 53], [48, 55, 60], [43, 50, 55]],
            "chords_climax": [[48, 55, 60], [41, 48, 57], [46, 53, 58], [48, 55, 64]],
            "outro_chord": [48, 55, 60],
            "pad_kind": "shimmer", "bass_kind": "reese", "arp_kind": "pluck",
            "lead_kind": "bowed", "break_kind": "musicbox", "counter_kind": "brass",
            "drum_style": "sparse", "fx_mode": "cinema", "climax_oct": 12, "reverb_wet": 0.40, "reverb_decay": 2.4,
            "melody_a": [(0.0, 67, 2.5), (2.5, 72, 2.0), (4.5, 74, 2.0), (7.0, 72, 2.5),
                         (10.0, 70, 2.0), (12.0, 67, 3.5)],
            "melody_break": [(0.0, 79, 2.5), (3.0, 77, 2.5), (6.0, 74, 2.5), (9.0, 72, 3.0)],
            "melody_climax": [(0.0, 72, 2.0), (2.0, 74, 1.5), (3.5, 79, 2.5), (6.5, 77, 2.0),
                              (9.0, 74, 2.0), (11.5, 72, 3.5)],
        },
    ),
    (
        "track_15_温暖家庭怀旧记忆_WarmFamilyNostalgia_86bpm_58s",
        {
            "bpm": 86, "dur_s": 58.0, "seed": 1115,
            "chords_groove": [[41, 45, 48], [48, 52, 55], [38, 41, 45], [46, 50, 53]],
            "chords_break": [[46, 50, 53], [41, 45, 48], [43, 46, 50], [48, 52, 55]],
            "chords_climax": [[41, 45, 48], [48, 52, 55], [46, 50, 53], [41, 45, 48]],
            "outro_chord": [41, 45, 53],
            "pad_kind": "warm", "bass_kind": "cello", "arp_kind": "guitar",
            "lead_kind": "piano", "break_kind": "musicbox", "counter_kind": "bowed",
            "drum_style": "acoustic", "fx_mode": "light", "reverb_wet": 0.32, "reverb_decay": 1.6,
            "melody_a": [(0.0, 69, 1.5), (1.5, 72, 1.5), (3.0, 74, 2.0), (5.5, 72, 1.5),
                         (7.5, 69, 2.0), (10.0, 67, 1.5), (12.0, 65, 3.0)],
            "melody_break": [(0.0, 77, 2.0), (2.5, 74, 2.0), (5.0, 72, 2.5), (8.0, 69, 3.0)],
            "melody_climax": [(0.0, 77, 1.5), (1.5, 76, 1.5), (3.0, 74, 2.0), (5.5, 72, 2.0),
                              (8.0, 74, 2.0), (10.5, 72, 1.5), (12.0, 77, 3.5)],
        },
    ),
    (
        "track_16_历史宫廷宏伟气象_HistoricalPalaceGrandeur_92bpm_60s",
        {
            "bpm": 92, "dur_s": 60.0, "seed": 1116,
            "chords_groove": [[48, 55, 60], [45, 52, 57], [41, 48, 53], [43, 50, 55]],
            "chords_break": [[45, 50, 52], [43, 48, 50], [41, 48, 53], [43, 50, 55]],
            "chords_climax": [[48, 55, 60], [43, 50, 55], [45, 52, 57], [48, 55, 62]],
            "outro_chord": [48, 55, 60],
            "pad_kind": "organ", "bass_kind": "cello", "arp_kind": "guzheng",
            "lead_kind": "brass", "break_kind": "dizi", "counter_kind": "bowed",
            "drum_style": "epic", "fx_mode": "ancient", "reverb_wet": 0.36, "reverb_decay": 2.1,
            "melody_a": [(0.0, 60, 2.0), (2.0, 62, 1.5), (3.5, 64, 2.0), (6.0, 67, 2.0),
                         (8.5, 69, 2.0), (11.0, 67, 1.5), (12.5, 64, 3.0)],
            "melody_break": [(0.0, 72, 2.0), (2.5, 74, 2.0), (5.0, 76, 2.5), (8.0, 79, 3.0)],
            "melody_climax": [(0.0, 72, 2.0), (2.0, 74, 1.5), (3.5, 76, 2.0), (6.0, 79, 2.5),
                              (9.0, 81, 2.0), (11.5, 79, 1.5), (13.0, 72, 2.8)],
            "hook": _hook_palace,
        },
    ),
    (
        "track_17_运动健身肾上腺素_SportsFitnessAdrenaline_140bpm_54s",
        {
            "bpm": 140, "dur_s": 54.0, "seed": 1117,
            "chords_groove": [[40, 47, 52], [43, 50, 55], [45, 52, 57], [42, 49, 54]],
            "chords_break": [[40, 47, 52], [45, 52, 57], [43, 50, 55], [47, 54, 59]],
            "chords_climax": [[40, 47, 52], [43, 50, 55], [45, 52, 57], [47, 54, 59]],
            "outro_chord": [40, 47, 52],
            "pad_kind": "bright_drone", "bass_kind": "power", "arp_kind": "pluck",
            "lead_kind": "sawlead", "break_kind": "power", "counter_kind": "supersaw",
            "drum_style": "rock", "fx_mode": "cinema", "reverb_wet": 0.24, "reverb_decay": 1.2,
            "melody_a": [(0.0, 64, 1.0), (1.0, 67, 1.0), (2.0, 71, 1.5), (3.5, 69, 1.0), (5.0, 67, 1.5),
                         (7.0, 64, 1.5), (9.0, 67, 1.5), (11.0, 71, 2.0), (13.5, 74, 2.0)],
            "melody_break": [(0.0, 52, 2.0), (2.5, 55, 2.0), (5.0, 57, 2.0), (8.0, 59, 3.0)],
            "melody_climax": [(0.0, 76, 1.0), (1.0, 79, 1.0), (2.0, 83, 1.5), (4.0, 81, 1.5),
                              (6.0, 79, 1.5), (8.0, 76, 1.5), (10.0, 79, 2.0), (12.5, 83, 3.0)],
        },
    ),
    (
        "track_18_极简工业设计展台_MinimalistDesignShowcase_114bpm_52s",
        {
            "bpm": 114, "dur_s": 52.0, "seed": 1118,
            "chords_groove": [[50, 57, 62], [48, 55, 60], [45, 52, 57], [47, 54, 59]],
            "chords_break": [[45, 52, 57], [48, 55, 60], [50, 57, 62], [47, 54, 59]],
            "chords_climax": [[50, 57, 62], [48, 55, 60], [45, 52, 57], [50, 57, 64]],
            "outro_chord": [50, 57, 62],
            "pad_kind": "shimmer", "bass_kind": "808", "arp_kind": "pluck",
            "lead_kind": "epiano", "break_kind": "marimba", "counter_kind": "epiano",
            "drum_style": "ticking", "fx_mode": "light", "reverb_wet": 0.30, "reverb_decay": 1.4,
            "melody_a": [(0.0, 74, 1.5), (2.0, 76, 1.5), (4.0, 79, 2.0), (7.0, 76, 1.5),
                         (9.0, 74, 2.0), (12.0, 71, 2.5)],
            "melody_break": [(0.0, 76, 1.5), (2.5, 74, 1.5), (5.0, 71, 2.0), (8.0, 74, 2.5)],
            "melody_climax": [(0.0, 81, 1.5), (2.0, 79, 1.5), (4.0, 76, 2.0), (6.5, 79, 1.5),
                              (8.5, 81, 2.0), (11.0, 86, 3.0)],
        },
    ),
    (
        "track_19_雨夜午后爵士酒廊_RainyMidnightJazzLounge_92bpm_58s",
        {
            "bpm": 92, "dur_s": 58.0, "seed": 1119,
            "chords_groove": [[50, 53, 57, 60], [43, 47, 50, 53], [48, 52, 55, 59], [45, 48, 52, 55]],
            "chords_break": [[41, 45, 48, 52], [43, 47, 50, 53], [48, 52, 55, 59], [45, 49, 52, 55]],
            "chords_climax": [[50, 53, 57, 60], [43, 47, 50, 53], [48, 52, 55, 59], [48, 52, 55, 62]],
            "outro_chord": [48, 52, 55, 59],
            "pad_kind": "warm", "bass_kind": "pizz", "arp_kind": "epiano",
            "lead_kind": "epiano", "break_kind": "piano", "counter_kind": "cello",
            "drum_style": "jazz", "fx_mode": "light", "reverb_wet": 0.30, "reverb_decay": 1.5, "warm_lp": 7200.0,
            "melody_a": [(0.5, 72, 1.5), (2.0, 74, 1.0), (3.5, 76, 1.8), (6.0, 74, 1.5),
                         (8.0, 71, 2.0), (10.5, 72, 1.5), (12.5, 69, 2.5)],
            "melody_break": [(0.0, 76, 2.0), (2.5, 74, 2.0), (5.0, 72, 2.0), (8.0, 71, 3.0)],
            "melody_climax": [(0.0, 79, 1.5), (1.5, 77, 1.5), (3.0, 76, 2.0), (5.5, 74, 1.5),
                              (7.5, 72, 2.0), (10.0, 74, 1.5), (12.0, 76, 3.5)],
        },
    ),
    (
        "track_20_春日旅拍清新民谣_SpringTravelAcoustic_110bpm_54s",
        {
            "bpm": 110, "dur_s": 54.0, "seed": 1120,
            "chords_groove": [[48, 52, 55], [43, 47, 50], [45, 48, 52], [41, 45, 48]],
            "chords_break": [[41, 45, 48], [48, 52, 55], [43, 47, 50], [45, 48, 52]],
            "chords_climax": [[48, 52, 55], [43, 47, 50], [41, 45, 48], [43, 47, 50]],
            "outro_chord": [48, 52, 55],
            "pad_kind": "warm", "bass_kind": "pizz", "arp_kind": "ukulele",
            "lead_kind": "guitar", "break_kind": "dizi", "counter_kind": "marimba",
            "drum_style": "acoustic", "fx_mode": "light", "reverb_wet": 0.26, "reverb_decay": 1.3,
            "melody_a": [(0.0, 72, 1.0), (1.0, 76, 1.0), (2.0, 79, 1.5), (4.0, 76, 1.5),
                         (6.0, 74, 1.5), (8.0, 72, 2.0), (10.5, 74, 1.5), (12.0, 76, 2.5)],
            "melody_break": [(0.0, 77, 2.0), (2.5, 76, 2.0), (5.0, 74, 2.0), (8.0, 72, 3.0)],
            "melody_climax": [(0.0, 79, 1.0), (1.0, 81, 1.0), (2.0, 84, 2.0), (4.5, 81, 1.5),
                              (6.5, 79, 1.5), (8.5, 76, 2.0), (11.0, 79, 3.0)],
        },
    ),
    (
        "track_21_暗黑恐怖深渊递进_HorrorDarkDroneBuild_80bpm_56s",
        {
            "bpm": 80, "dur_s": 56.0, "seed": 1121,
            "chords_groove": [[36, 42, 43], [35, 41, 42], [36, 37, 42], [33, 39, 40]],
            "chords_break": [[36, 37, 43], [35, 36, 42], [34, 40, 41], [36, 42, 43]],
            "chords_climax": [[36, 42, 43], [37, 43, 44], [36, 42, 48], [35, 41, 47]],
            "outro_chord": [36, 42, 43],
            "pad_kind": "drone", "bass_kind": "reese", "arp_kind": "musicbox",
            "lead_kind": "tremolo", "break_kind": "musicbox", "counter_kind": "tremolo",
            "drum_style": "sparse", "fx_mode": "cinema", "reverb_wet": 0.44, "reverb_decay": 2.6,
            "melody_a": [(0.0, 66, 2.5), (3.0, 67, 2.0), (6.0, 61, 2.5), (9.5, 60, 3.0)],
            "melody_break": [(0.0, 73, 1.5), (2.0, 72, 1.5), (4.5, 66, 2.0), (7.5, 67, 2.5)],
            "melody_climax": [(0.0, 78, 2.0), (2.5, 79, 2.0), (5.0, 73, 2.5), (8.0, 72, 2.0), (10.5, 66, 3.5)],
            "hook": _hook_horror,
        },
    ),
    (
        "track_22_电商带货活力放克_EcommerceUpbeatFunk_120bpm_52s",
        {
            "bpm": 120, "dur_s": 52.0, "seed": 1122,
            "chords_groove": [[45, 48, 52, 55], [43, 47, 50, 53], [41, 45, 48, 52], [43, 47, 50, 55]],
            "chords_break": [[41, 45, 48, 52], [43, 47, 50, 53], [45, 48, 52, 55], [43, 47, 50, 55]],
            "chords_climax": [[45, 48, 52, 55], [48, 52, 55, 59], [41, 45, 48, 52], [43, 47, 50, 55]],
            "outro_chord": [45, 52, 57],
            "pad_kind": "warm", "bass_kind": "funk", "arp_kind": "clav",
            "lead_kind": "epiano", "break_kind": "marimba", "counter_kind": "brass",
            "drum_style": "funk", "fx_mode": "light", "reverb_wet": 0.22, "reverb_decay": 1.0,
            "melody_a": [(0.0, 69, 0.8), (1.0, 72, 0.8), (2.0, 74, 1.2), (3.5, 76, 1.0),
                         (5.0, 74, 1.0), (6.5, 72, 1.2), (8.0, 69, 1.5), (10.0, 72, 1.5), (12.0, 76, 2.0)],
            "melody_break": [(0.0, 77, 1.5), (2.0, 76, 1.5), (4.0, 72, 1.5), (6.5, 74, 2.0), (9.5, 76, 2.0)],
            "melody_climax": [(0.0, 81, 0.8), (1.0, 79, 0.8), (2.0, 76, 1.2), (3.5, 79, 1.0),
                              (5.0, 81, 1.5), (7.0, 84, 2.0), (10.0, 81, 1.5), (12.0, 79, 2.5)],
        },
    ),
    (
        "track_23_英雄凯旋交响胜利_HeroicVictoryOrchestral_116bpm_60s",
        {
            "bpm": 116, "dur_s": 60.0, "seed": 1123,
            "chords_groove": [[48, 52, 55], [43, 47, 50], [45, 48, 52], [41, 45, 48]],
            "chords_break": [[45, 48, 52], [41, 45, 48], [48, 52, 55], [43, 47, 50]],
            "chords_climax": [[48, 52, 55], [41, 45, 48], [43, 47, 50], [48, 52, 55]],
            "outro_chord": [48, 52, 55],
            "pad_kind": "shimmer", "bass_kind": "cello", "arp_kind": "pizz",
            "lead_kind": "brass", "break_kind": "bowed", "counter_kind": "bowed",
            "drum_style": "epic", "fx_mode": "cinema", "climax_oct": 12, "reverb_wet": 0.34, "reverb_decay": 1.9,
            "melody_a": [(0.0, 60, 1.5), (1.5, 64, 1.0), (2.5, 67, 1.5), (4.0, 72, 2.0),
                         (6.5, 71, 1.5), (8.0, 69, 2.0), (10.5, 67, 1.5), (12.0, 64, 3.0)],
            "melody_break": [(0.0, 69, 2.5), (3.0, 67, 2.0), (5.5, 65, 2.5), (8.5, 67, 3.0)],
            "melody_climax": [(0.0, 67, 1.5), (1.5, 69, 1.0), (2.5, 71, 1.5), (4.0, 72, 2.5),
                              (7.0, 74, 1.5), (8.5, 76, 2.5), (11.5, 72, 3.5)],
            "hook": _hook_heroic,
        },
    ),
    (
        "track_24_东方禅意冥想空灵_ZenMeditationAmbient_72bpm_60s",
        {
            "bpm": 72, "dur_s": 60.0, "seed": 1124,
            "chords_groove": [[50, 57, 62], [45, 52, 57], [43, 50, 55], [50, 57, 62]],
            "chords_break": [[45, 52, 57], [48, 55, 60], [43, 50, 55], [50, 57, 62]],
            "chords_climax": [[50, 57, 62], [48, 55, 60], [45, 52, 57], [50, 57, 64]],
            "outro_chord": [50, 57, 62],
            "pad_kind": "shimmer", "bass_kind": "cello", "arp_kind": "guqin",
            "lead_kind": "dizi", "break_kind": "bowl", "counter_kind": "bowed",
            "drum_style": "none", "fx_mode": "zen", "reverb_wet": 0.45, "reverb_decay": 2.6,
            "melody_a": [(0.0, 74, 3.0), (3.5, 76, 2.5), (6.5, 79, 3.0), (10.5, 74, 3.5)],
            "melody_break": [(0.0, 69, 4.0), (4.5, 74, 4.0), (9.0, 76, 4.5)],
            "melody_climax": [(0.0, 79, 3.0), (3.5, 81, 2.5), (6.5, 76, 3.0), (10.0, 74, 4.0)],
            "hook": _hook_zen,
        },
    ),
]


def main() -> None:
    print(f"Building {len(TRACKS_13_24)} full tracks (track_13..track_24)...")
    for name, spec in TRACKS_13_24:
        tname, dur, rms = export_full_track(name, spec)
        print(f"  OK {tname} ({dur:.1f}s, rms={rms:.4f})")


if __name__ == "__main__":
    main()
