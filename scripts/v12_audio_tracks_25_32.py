#!/usr/bin/env python3
"""V12a: Generate 8 full-length 50-60s structured instrumental scores (track_25..track_32).
Outputs 48kHz 16-bit stereo WAV + 192k MP3 into 02_audio_音频素材/full_tracks_完整结构长配乐_60s/.
Strictly ZERO human voices/speech.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_audio_pack import place, synth_hihat, synth_kick, synth_snare_clap
from build_v4_audio_pack2 import synth_upright_pizz
from v11_score_engine import (
    export_full_track,
    synth_brass_horn,
    synth_cello_solo,
    synth_gong,
    synth_harp_gliss,
    synth_ride_cymbal,
    synth_sub_impact,
    synth_taiko,
    synth_timpani,
)


def _hook_noir_jazz(buf, ctx):
    beat, bar = ctx["beat"], ctx["bar_s"]
    s_g, s_o = ctx["sec_starts"][1], ctx["sec_starts"][4]
    walk = [38, 41, 43, 45, 43, 41, 40, 38]
    for bar_i in range(s_g, s_o):
        t0 = bar_i * bar
        for k in range(4):
            m = walk[(bar_i * 4 + k) % len(walk)]
            place(buf, synth_upright_pizz(m, beat * 0.9), t0 + k * beat, gain=0.40, pan=-0.12)
        place(buf, synth_ride_cymbal(0.45, bell=True, seed=2500 + bar_i), t0 + 2.66 * beat, gain=0.28, pan=0.30)


def _hook_coronation(buf, ctx):
    bar = ctx["bar_s"]
    s_g, s_c, s_o = ctx["sec_starts"][1], ctx["sec_starts"][3], ctx["sec_starts"][4]
    place(buf, synth_gong(4.2, 98.0, seed=2601), s_g * bar, gain=0.52)
    place(buf, synth_gong(4.8, 92.0, seed=2602), s_c * bar, gain=0.62)
    fanfare = [53, 57, 60, 65, 64, 62, 60, 65]
    for i, bar_i in enumerate(range(s_c, s_o)):
        m = fanfare[i % len(fanfare)]
        place(buf, synth_brass_horn(m, bar * 0.88, brightness=1.2), bar_i * bar, gain=0.40, pan=-0.22)
        place(buf, synth_brass_horn(m + 7, bar * 0.88, brightness=1.12), bar_i * bar, gain=0.28, pan=0.22)
        place(buf, synth_taiko(0.66, 56.0), bar_i * bar, gain=0.52)


def _hook_street_hiphop(buf, ctx):
    beat, bar = ctx["beat"], ctx["bar_s"]
    s_g, s_b, s_c, s_o = ctx["sec_starts"][1], ctx["sec_starts"][2], ctx["sec_starts"][3], ctx["sec_starts"][4]
    for bar_i in list(range(s_g, s_b)) + list(range(s_c, s_o)):
        t0 = bar_i * bar
        for r in range(6):
            place(buf, synth_hihat(0.04, False, seed=2900 + bar_i * 7 + r),
                  t0 + (3.0 + r * (1.0 / 6.0)) * beat, gain=0.24 + 0.03 * r, pan=-0.3 + 0.12 * r)
        place(buf, synth_kick(0.32, 136.0, 39.0), t0 + 2.5 * beat, gain=0.52)
        if bar_i % 2 == 1:
            place(buf, synth_snare_clap(0.18, seed=2950 + bar_i), t0 + 3.5 * beat, gain=0.38, pan=0.14)


def _hook_ancient_tomb(buf, ctx):
    bar = ctx["bar_s"]
    s_g, s_b, s_c = ctx["sec_starts"][1], ctx["sec_starts"][2], ctx["sec_starts"][3]
    place(buf, synth_gong(5.2, 76.0, seed=3101), s_g * bar, gain=0.46)
    place(buf, synth_gong(5.5, 68.0, seed=3102), s_c * bar, gain=0.56)
    place(buf, synth_sub_impact(2.4, 82.0, 30.0, seed=3103), s_b * bar, gain=0.50)
    place(buf, synth_harp_gliss([45, 48, 52, 57, 60, 64], 2.2, -0.5, 0.5, seed=3104), s_b * bar + 1.5, gain=0.36)


TRACKS_25_32: list[tuple[str, dict]] = [
    (
        "track_25_黑色爵士侦探推理_NoirJazzDetective_96bpm_56s",
        {
            "bpm": 96, "dur_s": 56.0, "seed": 1225,
            "chords_groove": [[38, 41, 45], [43, 46, 50], [38, 41, 45], [45, 49, 52]],
            "chords_break": [[41, 45, 48], [40, 44, 47], [38, 41, 45], [45, 49, 52]],
            "chords_climax": [[38, 41, 45], [46, 50, 53], [43, 46, 50], [45, 49, 52]],
            "outro_chord": [38, 41, 45],
            "pad_kind": "warm", "bass_kind": "pizz", "arp_kind": "epiano",
            "lead_kind": "epiano", "break_kind": "piano", "counter_kind": "cello",
            "drum_style": "jazz", "fx_mode": "light", "reverb_wet": 0.34, "reverb_decay": 1.6,
            "warm_lp": 7800.0,
            "melody_a": [(0.0, 62, 1.5), (1.5, 65, 1.0), (2.5, 68, 1.5), (4.5, 69, 2.0),
                         (7.0, 67, 1.5), (8.5, 65, 1.5), (10.5, 64, 2.0), (13.0, 62, 2.5)],
            "melody_break": [(0.0, 69, 2.0), (2.5, 68, 1.5), (4.5, 65, 2.0), (7.5, 64, 2.0), (10.5, 62, 2.5)],
            "melody_climax": [(0.0, 74, 1.5), (1.5, 77, 1.0), (2.5, 80, 1.5), (4.5, 81, 2.0),
                              (7.0, 79, 1.5), (9.0, 77, 1.5), (11.0, 76, 2.0), (13.5, 74, 2.2)],
            "hook": _hook_noir_jazz,
        },
    ),
    (
        "track_26_盛世登基宫廷史诗_EpicPalaceCoronation_94bpm_60s",
        {
            "bpm": 94, "dur_s": 60.0, "seed": 1226,
            "chords_groove": [[41, 48, 53], [48, 55, 60], [46, 53, 58], [48, 55, 60]],
            "chords_break": [[45, 52, 57], [46, 53, 58], [41, 48, 53], [48, 55, 60]],
            "chords_climax": [[41, 48, 53], [46, 53, 58], [48, 55, 60], [53, 60, 65]],
            "outro_chord": [41, 48, 53],
            "pad_kind": "organ", "bass_kind": "cello", "arp_kind": "guzheng",
            "lead_kind": "brass", "break_kind": "dizi", "counter_kind": "bowed",
            "drum_style": "epic", "fx_mode": "ancient", "reverb_wet": 0.36, "reverb_decay": 2.2,
            "melody_a": [(0.0, 65, 2.0), (2.0, 67, 1.5), (3.5, 69, 2.0), (6.0, 72, 2.5),
                         (9.0, 74, 2.0), (11.5, 72, 1.5), (13.0, 69, 2.5)],
            "melody_break": [(0.0, 77, 2.0), (2.5, 74, 2.0), (5.0, 72, 2.5), (8.0, 69, 3.0)],
            "melody_climax": [(0.0, 77, 2.0), (2.0, 79, 1.5), (3.5, 81, 2.0), (6.0, 84, 2.5),
                              (9.0, 81, 2.0), (11.5, 79, 1.5), (13.0, 77, 2.8)],
            "hook": _hook_coronation,
        },
    ),
    (
        "track_27_数字链脉极客律动_DigitalBlockchainPulse_126bpm_54s",
        {
            "bpm": 126, "dur_s": 54.0, "seed": 1227,
            "chords_groove": [[45, 52, 57], [43, 50, 55], [41, 48, 53], [43, 50, 55]],
            "chords_break": [[41, 48, 53], [43, 50, 55], [45, 52, 57], [48, 55, 60]],
            "chords_climax": [[45, 52, 57], [48, 55, 60], [43, 50, 55], [45, 52, 57]],
            "outro_chord": [45, 52, 57],
            "pad_kind": "shimmer", "bass_kind": "saw", "arp_kind": "pluck",
            "lead_kind": "marimba", "break_kind": "pluck", "counter_kind": "supersaw",
            "drum_style": "house", "fx_mode": "cinema", "reverb_wet": 0.24, "reverb_decay": 1.2,
            "melody_a": [(0.0, 69, 0.75), (1.0, 72, 0.75), (2.0, 76, 1.0), (3.5, 74, 1.0),
                         (5.0, 72, 1.0), (6.5, 69, 1.5), (8.5, 67, 1.0), (10.0, 69, 1.5), (12.0, 76, 2.5)],
            "melody_break": [(0.0, 76, 1.5), (2.0, 79, 1.5), (4.0, 81, 2.0), (7.0, 76, 2.0), (10.0, 74, 2.5)],
            "melody_climax": [(0.0, 81, 1.0), (1.5, 84, 1.0), (3.0, 83, 1.0), (4.5, 81, 1.5),
                              (6.5, 79, 1.5), (8.5, 76, 1.5), (10.5, 79, 1.5), (12.5, 81, 2.5)],
        },
    ),
    (
        "track_28_雨夜咖啡馆独奏钢琴_GentleRainyCafePiano_82bpm_58s",
        {
            "bpm": 82, "dur_s": 58.0, "seed": 1228,
            "chords_groove": [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]],
            "chords_break": [[41, 45, 48], [43, 47, 50], [45, 48, 52], [43, 47, 50]],
            "chords_climax": [[48, 52, 55], [41, 45, 48], [45, 48, 52], [43, 47, 50]],
            "outro_chord": [48, 52, 55],
            "pad_kind": "warm", "bass_kind": "cello", "arp_kind": "piano",
            "lead_kind": "piano", "break_kind": "epiano", "counter_kind": "bowed",
            "drum_style": "jazz", "fx_mode": "light", "reverb_wet": 0.36, "reverb_decay": 1.8,
            "warm_lp": 7200.0,
            "melody_a": [(0.0, 72, 1.5), (1.5, 74, 1.5), (3.0, 76, 2.0), (5.5, 72, 1.5),
                         (7.5, 69, 2.0), (10.0, 67, 2.0), (12.5, 64, 3.0)],
            "melody_break": [(0.0, 76, 2.0), (2.5, 74, 2.0), (5.0, 72, 2.5), (8.5, 69, 3.0)],
            "melody_climax": [(0.0, 79, 1.5), (1.5, 76, 1.5), (3.0, 74, 2.0), (5.5, 72, 2.0),
                              (8.0, 74, 1.5), (10.0, 76, 2.0), (12.5, 72, 3.0)],
        },
    ),
    (
        "track_29_街头快剪说唱伴奏_FastCutStreetHipHop_134bpm_54s",
        {
            "bpm": 134, "dur_s": 54.0, "seed": 1229,
            "chords_groove": [[40, 43, 47], [40, 43, 48], [38, 41, 45], [39, 42, 47]],
            "chords_break": [[36, 40, 43], [38, 41, 45], [40, 43, 47], [39, 42, 47]],
            "chords_climax": [[40, 43, 47], [43, 47, 50], [41, 45, 48], [39, 42, 47]],
            "outro_chord": [40, 43, 47],
            "pad_kind": "drone", "bass_kind": "808", "arp_kind": "clav",
            "lead_kind": "pluck", "break_kind": "epiano", "counter_kind": "brass",
            "drum_style": "urban", "fx_mode": "cinema", "reverb_wet": 0.22, "reverb_decay": 1.0,
            "melody_a": [(0.0, 64, 1.0), (1.5, 67, 1.0), (3.0, 71, 1.0), (4.5, 67, 1.0),
                         (6.0, 64, 1.5), (8.0, 63, 1.0), (9.5, 64, 1.5), (12.0, 71, 2.5)],
            "melody_break": [(0.0, 76, 1.5), (2.5, 74, 1.5), (5.0, 71, 2.0), (8.0, 72, 2.0), (11.0, 71, 2.5)],
            "melody_climax": [(0.0, 76, 1.0), (1.0, 79, 1.0), (2.5, 83, 1.5), (4.5, 79, 1.0),
                              (6.0, 76, 1.5), (8.0, 75, 1.5), (10.0, 76, 1.5), (12.0, 83, 2.8)],
            "hook": _hook_street_hiphop,
        },
    ),
    (
        "track_30_史诗弦乐情感奔涌_EmotionalStringsSwell_78bpm_60s",
        {
            "bpm": 78, "dur_s": 60.0, "seed": 1230,
            "chords_groove": [[45, 48, 52], [41, 45, 48], [48, 52, 55], [43, 47, 50]],
            "chords_break": [[41, 45, 48], [43, 47, 50], [45, 48, 52], [48, 52, 55]],
            "chords_climax": [[45, 48, 52], [41, 45, 48], [48, 52, 55], [43, 47, 50]],
            "outro_chord": [45, 48, 52],
            "pad_kind": "shimmer", "bass_kind": "cello", "arp_kind": "piano",
            "lead_kind": "bowed", "break_kind": "cello", "counter_kind": "brass",
            "drum_style": "sparse", "fx_mode": "cinema", "climax_oct": 12, "reverb_wet": 0.42, "reverb_decay": 2.4,
            "melody_a": [(0.0, 69, 2.5), (2.5, 72, 2.0), (4.5, 76, 2.5), (7.5, 74, 2.0),
                         (10.0, 72, 2.0), (12.5, 69, 3.0)],
            "melody_break": [(0.0, 57, 2.5), (3.0, 60, 2.5), (6.0, 64, 2.5), (9.0, 62, 3.0)],
            "melody_climax": [(0.0, 69, 2.0), (2.0, 72, 1.5), (3.5, 76, 2.5), (6.5, 79, 2.5),
                              (9.5, 76, 2.0), (12.0, 72, 3.5)],
        },
    ),
    (
        "track_31_古墓秘境幽暗氛围_MysteriousAncientTomb_80bpm_58s",
        {
            "bpm": 80, "dur_s": 58.0, "seed": 1231,
            "chords_groove": [[40, 47, 52], [41, 48, 52], [38, 45, 50], [39, 46, 51]],
            "chords_break": [[40, 46, 52], [38, 45, 50], [41, 47, 52], [40, 47, 52]],
            "chords_climax": [[40, 47, 52], [41, 48, 53], [43, 50, 55], [40, 47, 52]],
            "outro_chord": [40, 47, 52],
            "pad_kind": "drone", "bass_kind": "reese", "arp_kind": "guqin",
            "lead_kind": "erhu", "break_kind": "dizi", "counter_kind": "tremolo",
            "drum_style": "sparse", "fx_mode": "ancient", "reverb_wet": 0.44, "reverb_decay": 2.6,
            "melody_a": [(0.0, 64, 2.5), (2.5, 65, 2.0), (5.0, 64, 2.0), (7.5, 62, 2.5),
                         (10.5, 59, 2.0), (13.0, 64, 2.5)],
            "melody_break": [(0.0, 76, 2.5), (3.0, 74, 2.5), (6.0, 71, 2.5), (9.5, 76, 3.0)],
            "melody_climax": [(0.0, 76, 2.0), (2.0, 77, 1.5), (4.0, 76, 2.0), (6.5, 74, 2.0),
                              (9.0, 71, 2.5), (12.0, 76, 3.5)],
            "hook": _hook_ancient_tomb,
        },
    ),
    (
        "track_32_活力旅拍独立吉他_EnergeticTravelIndieGuitar_122bpm_54s",
        {
            "bpm": 122, "dur_s": 54.0, "seed": 1232,
            "chords_groove": [[43, 47, 50], [50, 54, 57], [40, 43, 47], [48, 52, 55]],
            "chords_break": [[48, 52, 55], [43, 47, 50], [45, 48, 52], [50, 54, 57]],
            "chords_climax": [[43, 47, 50], [48, 52, 55], [50, 54, 57], [43, 47, 50]],
            "outro_chord": [43, 47, 50],
            "pad_kind": "warm", "bass_kind": "funk", "arp_kind": "ukulele",
            "lead_kind": "guitar", "break_kind": "piano", "counter_kind": "bowed",
            "drum_style": "acoustic", "fx_mode": "light", "reverb_wet": 0.26, "reverb_decay": 1.3,
            "melody_a": [(0.0, 67, 1.0), (1.0, 71, 1.0), (2.0, 74, 1.5), (3.5, 71, 1.0),
                         (5.0, 69, 1.5), (7.0, 67, 1.5), (9.0, 71, 1.5), (11.0, 74, 1.5), (13.0, 79, 2.5)],
            "melody_break": [(0.0, 79, 1.5), (2.0, 76, 1.5), (4.0, 74, 2.0), (7.0, 71, 2.0), (10.0, 74, 2.5)],
            "melody_climax": [(0.0, 79, 1.0), (1.0, 81, 1.0), (2.0, 83, 1.5), (4.0, 79, 1.5),
                              (6.0, 76, 1.5), (8.0, 74, 1.5), (10.0, 76, 1.5), (12.0, 79, 3.0)],
        },
    ),
]


def main() -> None:
    print(f"Building {len(TRACKS_25_32)} structured scores (track_25..32)...")
    for name, spec in TRACKS_25_32:
        n, dur, rms = export_full_track(name, spec)
        print(f"  OK {n} ({dur:.1f}s, rms={rms:.3f})")


if __name__ == "__main__":
    main()
