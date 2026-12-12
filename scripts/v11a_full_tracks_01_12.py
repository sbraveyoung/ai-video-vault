#!/usr/bin/env python3
"""V11a: Generate 12 full-length 48-60s structured instrumental scores (track_01..track_12).
Outputs 48kHz 16-bit stereo WAV + 192k MP3 into 02_audio_音频素材/full_tracks_完整结构长配乐_60s/.
Strictly ZERO human voices/speech.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_audio_pack import place
from v11_score_engine import (
    export_full_track,
    synth_brass_horn,
    synth_gong,
    synth_harp_gliss,
    synth_taiko,
    synth_timpani,
)


def _hook_courtroom(buf, ctx):
    b, bar = ctx["beat"], ctx["bar_s"]
    s_break, s_climax = ctx["sec_starts"][2], ctx["sec_starts"][3]
    for bar_i in (s_break, s_climax - 1):
        place(buf, synth_timpani(38, 1.1), bar_i * bar, gain=0.55)
        place(buf, synth_timpani(45, 0.9), bar_i * bar + 2.0 * b, gain=0.45, pan=0.18)


def _hook_epic_brass(buf, ctx):
    bar = ctx["bar_s"]
    s_climax, s_out = ctx["sec_starts"][3], ctx["sec_starts"][4]
    notes = [50, 53, 55, 57, 62, 60, 57, 55]
    for idx, bar_i in enumerate(range(s_climax, s_out)):
        m = notes[idx % len(notes)]
        place(buf, synth_brass_horn(m, bar * 0.92, brightness=1.25), bar_i * bar, gain=0.42, pan=-0.22)
        place(buf, synth_brass_horn(m + 12, bar * 0.92, brightness=1.15), bar_i * bar, gain=0.30, pan=0.22)


def _hook_wuxia_battle(buf, ctx):
    b, bar = ctx["beat"], ctx["bar_s"]
    s_g, s_c = ctx["sec_starts"][1], ctx["sec_starts"][3]
    place(buf, synth_gong(3.5, 114.0, seed=501), s_g * bar, gain=0.52)
    for step in range(8):
        place(buf, synth_taiko(0.42, 60.0 + 4.0 * step), (s_c - 1) * bar + step * 0.5 * b, gain=0.32 + 0.06 * step)


def _hook_guzheng_cascade(buf, ctx):
    bar = ctx["bar_s"]
    s_g, s_c = ctx["sec_starts"][1], ctx["sec_starts"][3]
    pent = [62, 64, 67, 69, 71, 74, 76, 79, 81]
    place(buf, synth_harp_gliss(pent, 1.35, -0.65, 0.65, seed=404), max(0.0, s_g * bar - 1.1), gain=0.46)
    place(buf, synth_harp_gliss(list(reversed(pent)), 1.35, 0.65, -0.65, seed=405), max(0.0, s_c * bar - 1.1), gain=0.52)


TRACKS_01_12: list[tuple[str, dict]] = [
    (
        "track_01_都市悬疑剧情张力_UrbanDramaTension_112bpm_56s",
        {
            "bpm": 112, "dur_s": 56.0, "seed": 1101,
            "chords_groove": [[45, 48, 52], [41, 45, 48], [43, 47, 50], [40, 44, 47]],
            "chords_break": [[41, 45, 52], [38, 41, 45], [40, 43, 47], [40, 44, 47]],
            "chords_climax": [[45, 48, 52], [48, 52, 55], [41, 45, 48], [40, 44, 47]],
            "outro_chord": [45, 48, 52],
            "pad_kind": "drone", "bass_kind": "reese", "arp_kind": "piano",
            "lead_kind": "piano", "break_kind": "cello", "counter_kind": "tremolo",
            "drum_style": "urban", "fx_mode": "cinema", "reverb_wet": 0.30, "reverb_decay": 1.6,
            "melody_a": [(0.0, 69, 1.5), (1.5, 72, 1.0), (2.5, 71, 1.5), (4.0, 69, 2.0), (6.5, 67, 1.5),
                         (8.0, 64, 2.0), (10.0, 67, 1.5), (12.0, 68, 2.5), (14.5, 64, 1.2)],
            "melody_break": [(0.0, 57, 3.0), (3.5, 60, 2.5), (6.5, 59, 3.0), (10.0, 56, 3.5)],
            "melody_climax": [(0.0, 76, 1.5), (1.5, 79, 1.0), (2.5, 76, 1.5), (4.0, 81, 2.5), (6.5, 79, 1.5),
                              (8.0, 77, 2.0), (10.0, 76, 1.5), (12.0, 76, 2.0), (14.0, 75, 1.8)],
        },
    ),
    (
        "track_02_法庭庭审对峙悬疑_CourtroomSuspense_100bpm_56s",
        {
            "bpm": 100, "dur_s": 56.0, "seed": 1102,
            "chords_groove": [[43, 46, 50], [43, 46, 51], [41, 45, 48], [42, 45, 50]],
            "chords_break": [[39, 43, 46], [38, 42, 45], [43, 46, 50], [38, 42, 48]],
            "chords_climax": [[43, 46, 50], [46, 50, 53], [48, 51, 55], [42, 45, 50]],
            "outro_chord": [43, 46, 50],
            "pad_kind": "organ", "bass_kind": "cello", "arp_kind": "pizz",
            "lead_kind": "bowed", "break_kind": "piano", "counter_kind": "brass",
            "drum_style": "ticking", "fx_mode": "cinema", "reverb_wet": 0.34, "reverb_decay": 1.8,
            "melody_a": [(0.0, 67, 1.5), (2.0, 70, 1.5), (4.0, 69, 2.0), (6.5, 67, 1.0),
                         (8.0, 65, 2.0), (10.0, 67, 1.5), (12.0, 66, 3.0)],
            "melody_break": [(0.0, 63, 2.0), (2.5, 62, 2.0), (5.0, 67, 2.5), (8.0, 66, 3.0)],
            "melody_climax": [(0.0, 74, 1.5), (1.5, 75, 1.0), (2.5, 74, 1.5), (4.0, 79, 2.5),
                              (7.0, 77, 1.5), (9.0, 75, 2.0), (11.5, 74, 2.5), (14.0, 73, 1.8)],
            "hook": _hook_courtroom,
        },
    ),
    (
        "track_03_爽剧反转高燃史诗_ReversalClimaxEpic_128bpm_60s",
        {
            "bpm": 128, "dur_s": 60.0, "seed": 1103,
            "chords_groove": [[50, 53, 57], [46, 50, 53], [48, 52, 55], [45, 48, 52]],
            "chords_break": [[46, 50, 53], [48, 52, 55], [50, 53, 57], [45, 49, 52]],
            "chords_climax": [[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]],
            "outro_chord": [50, 54, 57],
            "pad_kind": "shimmer", "bass_kind": "reese", "arp_kind": "pizz",
            "lead_kind": "bowed", "break_kind": "piano", "counter_kind": "supersaw",
            "drum_style": "epic", "fx_mode": "cinema", "climax_oct": 12, "reverb_wet": 0.32, "reverb_decay": 1.8,
            "melody_a": [(0.0, 62, 1.5), (1.5, 65, 1.0), (2.5, 69, 1.5), (4.0, 70, 2.0), (6.0, 69, 1.5),
                         (8.0, 67, 2.0), (10.0, 65, 1.5), (12.0, 64, 2.5), (14.5, 62, 1.2)],
            "melody_break": [(0.0, 70, 2.5), (3.0, 69, 2.0), (5.5, 67, 2.5), (8.5, 69, 3.0), (12.0, 73, 3.0)],
            "melody_climax": [(0.0, 69, 1.5), (1.5, 72, 1.0), (2.5, 74, 1.5), (4.0, 77, 2.0), (6.0, 76, 1.5),
                              (8.0, 74, 2.0), (10.0, 72, 1.5), (12.0, 74, 3.5)],
            "hook": _hook_epic_brass,
        },
    ),
    (
        "track_04_古风笛筝唯美绝恋_AncientGuzhengFluteRomance_88bpm_58s",
        {
            "bpm": 88, "dur_s": 58.0, "seed": 1104,
            "chords_groove": [[50, 55, 57], [46, 50, 55], [48, 53, 55], [45, 50, 52]],
            "chords_break": [[46, 50, 57], [48, 52, 57], [45, 50, 55], [50, 55, 57]],
            "chords_climax": [[50, 55, 57], [48, 53, 57], [46, 50, 55], [50, 55, 62]],
            "outro_chord": [50, 57, 62],
            "pad_kind": "shimmer", "bass_kind": "cello", "arp_kind": "guzheng",
            "lead_kind": "dizi", "break_kind": "guqin", "counter_kind": "erhu",
            "drum_style": "sparse", "fx_mode": "ancient", "reverb_wet": 0.36, "reverb_decay": 2.0,
            "melody_a": [(0.0, 74, 2.0), (2.0, 76, 1.5), (3.5, 79, 2.0), (6.0, 76, 1.5),
                         (8.0, 74, 2.0), (10.0, 72, 1.5), (12.0, 69, 3.0)],
            "melody_break": [(0.0, 62, 2.5), (3.0, 67, 2.0), (5.5, 69, 2.5), (8.5, 64, 3.0)],
            "melody_climax": [(0.0, 79, 2.0), (2.0, 81, 1.5), (3.5, 84, 2.5), (6.5, 81, 1.5),
                              (8.0, 79, 2.0), (10.0, 76, 1.5), (12.0, 74, 3.5)],
            "hook": _hook_guzheng_cascade,
        },
    ),
    (
        "track_05_武侠江湖战鼓交锋_WuxiaBattlePercussion_136bpm_56s",
        {
            "bpm": 136, "dur_s": 56.0, "seed": 1105,
            "chords_groove": [[45, 52, 57], [43, 50, 55], [41, 48, 53], [40, 47, 52]],
            "chords_break": [[45, 48, 52], [43, 47, 50], [45, 52, 57], [40, 47, 52]],
            "chords_climax": [[45, 52, 57], [48, 55, 60], [43, 50, 55], [45, 52, 57]],
            "outro_chord": [45, 52, 57],
            "pad_kind": "drone", "bass_kind": "saw", "arp_kind": "guzheng",
            "lead_kind": "erhu", "break_kind": "guqin", "counter_kind": "brass",
            "drum_style": "wuxia", "fx_mode": "ancient", "reverb_wet": 0.28, "reverb_decay": 1.5,
            "melody_a": [(0.0, 69, 1.0), (1.0, 72, 1.0), (2.0, 74, 1.5), (3.5, 76, 1.5), (5.5, 74, 1.0),
                         (7.0, 72, 1.5), (9.0, 69, 2.0), (11.5, 67, 1.5), (13.0, 69, 2.5)],
            "melody_break": [(0.0, 64, 2.0), (2.5, 67, 2.0), (5.0, 69, 2.5), (8.0, 72, 3.0)],
            "melody_climax": [(0.0, 76, 1.0), (1.0, 79, 1.0), (2.0, 81, 2.0), (4.5, 79, 1.5),
                              (6.0, 76, 1.5), (8.0, 74, 2.0), (10.5, 72, 1.5), (12.0, 76, 3.5)],
            "hook": _hook_wuxia_battle,
        },
    ),
    (
        "track_06_赛博暗黑合成波_CyberpunkNoirSynthwave_118bpm_60s",
        {
            "bpm": 118, "dur_s": 60.0, "seed": 1106,
            "chords_groove": [[48, 51, 55], [44, 48, 51], [46, 50, 53], [43, 46, 50]],
            "chords_break": [[44, 48, 55], [41, 44, 48], [43, 47, 50], [48, 51, 55]],
            "chords_climax": [[48, 51, 55], [44, 48, 51], [46, 50, 53], [50, 53, 55]],
            "outro_chord": [48, 51, 55],
            "pad_kind": "drone", "bass_kind": "reese", "arp_kind": "pluck",
            "lead_kind": "sawlead", "break_kind": "epiano", "counter_kind": "supersaw",
            "drum_style": "synthwave", "fx_mode": "cinema", "reverb_wet": 0.32, "reverb_decay": 1.6,
            "melody_a": [(0.0, 60, 1.5), (2.0, 63, 1.5), (4.0, 67, 2.0), (6.5, 65, 1.5),
                         (8.0, 63, 2.0), (10.5, 62, 1.5), (12.0, 60, 3.0)],
            "melody_break": [(0.0, 67, 2.5), (3.0, 68, 2.5), (6.0, 65, 2.5), (9.0, 67, 3.0)],
            "melody_climax": [(0.0, 72, 1.5), (1.5, 75, 1.5), (3.0, 74, 1.0), (4.0, 79, 2.5),
                              (7.0, 77, 1.5), (8.5, 75, 2.0), (11.0, 74, 1.5), (12.5, 72, 3.0)],
        },
    ),
    (
        "track_07_现代科技发布会_ModernTechKeynote_124bpm_56s",
        {
            "bpm": 124, "dur_s": 56.0, "seed": 1107,
            "chords_groove": [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]],
            "chords_break": [[45, 48, 55], [41, 45, 52], [48, 52, 55], [43, 47, 55]],
            "chords_climax": [[48, 52, 55], [43, 47, 50], [45, 48, 52], [41, 45, 48]],
            "outro_chord": [48, 52, 55],
            "pad_kind": "shimmer", "bass_kind": "saw", "arp_kind": "pluck",
            "lead_kind": "epiano", "break_kind": "piano", "counter_kind": "supersaw",
            "drum_style": "house", "fx_mode": "cinema", "reverb_wet": 0.28, "reverb_decay": 1.4,
            "melody_a": [(0.0, 72, 1.0), (1.0, 74, 1.0), (2.0, 76, 2.0), (4.5, 79, 1.5), (6.5, 76, 1.5),
                         (8.0, 74, 2.0), (10.5, 72, 1.5), (12.0, 74, 2.5)],
            "melody_break": [(0.0, 76, 2.5), (3.0, 72, 2.5), (6.0, 74, 2.5), (9.0, 79, 3.0)],
            "melody_climax": [(0.0, 76, 1.0), (1.0, 79, 1.0), (2.0, 81, 2.0), (4.0, 84, 2.5),
                              (7.0, 81, 1.5), (8.5, 79, 2.0), (11.0, 76, 1.5), (12.5, 79, 3.0)],
        },
    ),
    (
        "track_08_财经知识深度解说_FinancialExplainerPulse_116bpm_54s",
        {
            "bpm": 116, "dur_s": 54.0, "seed": 1108,
            "chords_groove": [[45, 48, 52], [48, 52, 55], [43, 47, 50], [41, 45, 48]],
            "chords_break": [[41, 45, 52], [43, 47, 52], [45, 48, 52], [43, 47, 50]],
            "chords_climax": [[45, 48, 52], [48, 52, 55], [43, 47, 50], [45, 48, 52]],
            "outro_chord": [45, 52, 57],
            "pad_kind": "warm", "bass_kind": "pizz", "arp_kind": "marimba",
            "lead_kind": "epiano", "break_kind": "marimba", "counter_kind": "bowed",
            "drum_style": "ticking", "fx_mode": "light", "reverb_wet": 0.24, "reverb_decay": 1.1,
            "melody_a": [(0.0, 69, 1.0), (1.5, 72, 1.0), (3.0, 71, 1.5), (5.0, 67, 1.5),
                         (7.0, 69, 1.5), (9.0, 72, 1.5), (11.0, 74, 2.0), (13.5, 72, 1.5)],
            "melody_break": [(0.0, 65, 1.5), (2.0, 67, 1.5), (4.0, 69, 2.0), (7.0, 71, 2.0), (10.0, 69, 2.5)],
            "melody_climax": [(0.0, 76, 1.0), (1.5, 79, 1.0), (3.0, 76, 1.5), (5.0, 74, 1.5),
                              (7.0, 72, 1.5), (9.0, 74, 2.0), (11.5, 76, 3.0)],
        },
    ),
    (
        "track_09_治愈木吉他钢琴纪录片_HealingAcousticDocumentary_84bpm_60s",
        {
            "bpm": 84, "dur_s": 60.0, "seed": 1109,
            "chords_groove": [[43, 47, 50], [40, 43, 47], [48, 52, 55], [45, 50, 54]],
            "chords_break": [[40, 43, 47], [48, 52, 55], [43, 47, 50], [45, 50, 54]],
            "chords_climax": [[43, 47, 50], [48, 52, 55], [40, 43, 47], [45, 50, 54]],
            "outro_chord": [43, 47, 50],
            "pad_kind": "warm", "bass_kind": "cello", "arp_kind": "guitar",
            "lead_kind": "piano", "break_kind": "guitar", "counter_kind": "bowed",
            "drum_style": "acoustic", "fx_mode": "light", "reverb_wet": 0.34, "reverb_decay": 1.8,
            "melody_a": [(0.0, 71, 1.5), (1.5, 74, 1.5), (3.0, 76, 2.0), (5.5, 74, 1.5),
                         (7.5, 71, 2.0), (10.0, 69, 1.5), (12.0, 71, 3.0)],
            "melody_break": [(0.0, 67, 2.0), (2.5, 71, 2.0), (5.0, 72, 2.5), (8.0, 74, 3.0)],
            "melody_climax": [(0.0, 79, 2.0), (2.0, 78, 1.5), (3.5, 76, 2.0), (6.0, 74, 2.0),
                              (8.5, 72, 1.5), (10.5, 74, 2.0), (12.5, 79, 3.0)],
        },
    ),
    (
        "track_10_高奢时尚商业秀场_LuxuryFashionCommercial_122bpm_54s",
        {
            "bpm": 122, "dur_s": 54.0, "seed": 1110,
            "chords_groove": [[41, 44, 48], [44, 48, 51], [46, 49, 53], [48, 51, 55]],
            "chords_break": [[41, 44, 51], [46, 49, 53], [44, 48, 51], [48, 51, 55]],
            "chords_climax": [[41, 44, 48], [46, 49, 53], [44, 48, 51], [48, 52, 55]],
            "outro_chord": [41, 48, 53],
            "pad_kind": "shimmer", "bass_kind": "808", "arp_kind": "clav",
            "lead_kind": "epiano", "break_kind": "pluck", "counter_kind": "supersaw",
            "drum_style": "house", "fx_mode": "cinema", "reverb_wet": 0.28, "reverb_decay": 1.4,
            "melody_a": [(0.0, 65, 1.5), (2.0, 68, 1.5), (4.0, 70, 2.0), (6.5, 68, 1.5),
                         (8.0, 72, 2.0), (10.5, 70, 1.5), (12.0, 68, 2.5)],
            "melody_break": [(0.0, 77, 2.0), (3.0, 75, 2.0), (6.0, 72, 2.5), (9.0, 70, 3.0)],
            "melody_climax": [(0.0, 77, 1.5), (1.5, 80, 1.5), (3.5, 79, 1.5), (5.5, 77, 2.0),
                              (8.0, 75, 2.0), (10.5, 77, 1.5), (12.0, 80, 3.0)],
        },
    ),
    (
        "track_11_轻松喜剧拨弦诙谐_LightheartedComedyPizzicato_120bpm_50s",
        {
            "bpm": 120, "dur_s": 50.0, "seed": 1111,
            "chords_groove": [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]],
            "chords_break": [[41, 45, 48], [43, 47, 50], [48, 52, 55], [43, 47, 50]],
            "chords_climax": [[48, 52, 55], [41, 45, 48], [43, 47, 50], [48, 52, 55]],
            "outro_chord": [48, 52, 55],
            "pad_kind": "warm", "bass_kind": "pizz", "arp_kind": "marimba",
            "lead_kind": "pizz", "break_kind": "musicbox", "counter_kind": "marimba",
            "drum_style": "comedy", "fx_mode": "light", "reverb_wet": 0.20, "reverb_decay": 0.9,
            "melody_a": [(0.0, 72, 0.5), (0.5, 76, 0.5), (1.0, 79, 1.0), (2.5, 76, 0.5), (3.0, 74, 1.0),
                         (4.5, 72, 0.5), (5.5, 69, 1.0), (7.0, 72, 1.0), (8.5, 74, 0.5), (9.5, 76, 1.0),
                         (11.0, 79, 1.0), (12.5, 76, 1.0), (14.0, 72, 1.5)],
            "melody_break": [(0.0, 77, 1.0), (1.5, 76, 1.0), (3.0, 74, 1.5), (5.5, 72, 1.5), (8.0, 74, 2.0)],
            "melody_climax": [(0.0, 84, 0.5), (0.5, 81, 0.5), (1.0, 79, 1.0), (2.5, 81, 0.5), (3.5, 84, 1.5),
                              (5.5, 79, 1.0), (7.0, 76, 1.0), (8.5, 79, 1.0), (10.0, 84, 2.0), (12.5, 79, 1.0), (14.0, 84, 1.5)],
        },
    ),
    (
        "track_12_深情大提琴宿命终章_HeartfeltCelloFinale_76bpm_60s",
        {
            "bpm": 76, "dur_s": 60.0, "seed": 1112,
            "chords_groove": [[45, 48, 52], [41, 45, 48], [48, 52, 55], [43, 47, 50]],
            "chords_break": [[38, 41, 45], [45, 48, 52], [41, 45, 48], [40, 44, 47]],
            "chords_climax": [[45, 48, 52], [41, 45, 48], [48, 52, 55], [43, 47, 50]],
            "outro_chord": [45, 49, 52],
            "pad_kind": "warm", "bass_kind": "cello", "arp_kind": "piano",
            "lead_kind": "cello", "break_kind": "piano", "counter_kind": "bowed",
            "drum_style": "sparse", "fx_mode": "cinema", "climax_oct": 12, "reverb_wet": 0.38, "reverb_decay": 2.2,
            "melody_a": [(0.0, 57, 2.5), (2.5, 60, 1.5), (4.0, 62, 2.5), (6.5, 60, 1.5),
                         (8.0, 59, 2.5), (10.5, 57, 1.5), (12.0, 55, 3.5)],
            "melody_break": [(0.0, 69, 2.5), (3.0, 67, 2.0), (5.5, 65, 2.5), (8.5, 64, 3.0)],
            "melody_climax": [(0.0, 64, 2.0), (2.0, 67, 1.5), (3.5, 69, 2.5), (6.0, 72, 2.0),
                              (8.0, 71, 2.0), (10.0, 69, 2.0), (12.0, 64, 3.5)],
        },
    ),
]


def main() -> None:
    print(f"Building {len(TRACKS_01_12)} full tracks (track_01..track_12)...")
    for name, spec in TRACKS_01_12:
        tname, dur, rms = export_full_track(name, spec)
        print(f"  OK {tname} ({dur:.1f}s, rms={rms:.4f})")


if __name__ == "__main__":
    main()
