#!/usr/bin/env python3
"""V12b: Generate 8 full-length 50-60s structured instrumental scores (track_33..track_40).
Outputs 48kHz 16-bit stereo WAV + 192k MP3 into 02_audio_音频素材/full_tracks_完整结构长配乐_60s/.
Strictly ZERO human voices/speech.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_audio_pack import place, synth_kick
from build_v4_audio_pack2 import synth_conga, synth_marimba
from build_v8_audio_pack6 import synth_crystal_bowl
from v11_score_engine import (
    export_full_track,
    synth_brass_horn,
    synth_cello_solo,
    synth_gong,
    synth_harp_gliss,
    synth_sub_impact,
    synth_taiko,
    synth_timpani,
)


def _hook_heartbeat(buf, ctx):
    beat, bar = ctx["beat"], ctx["bar_s"]
    s_o = ctx["sec_starts"][4]
    for bar_i in range(s_o):
        t0 = bar_i * bar
        for off in [0.0, 2.0]:
            place(buf, synth_kick(0.30, 88.0, 34.0), t0 + off * beat, gain=0.58)
            place(buf, synth_kick(0.24, 78.0, 32.0), t0 + (off + 0.35) * beat, gain=0.44)


def _hook_hybrid_finale(buf, ctx):
    bar = ctx["bar_s"]
    s_c, s_o = ctx["sec_starts"][3], ctx["sec_starts"][4]
    for i, bar_i in enumerate(range(s_c, s_o)):
        t0 = bar_i * bar
        place(buf, synth_taiko(0.65, 54.0), t0, gain=0.62)
        place(buf, synth_sub_impact(1.4, 112.0, 32.0, seed=3600 + i), t0, gain=0.52)
        place(buf, synth_brass_horn(45 + (i % 4) * 2, bar * 0.85, brightness=1.25), t0, gain=0.38, pan=-0.2)
        place(buf, synth_timpani(38 + (i % 3) * 2, 0.9), t0 + bar * 0.5, gain=0.44, pan=0.2)


def _hook_tropical(buf, ctx):
    beat, bar = ctx["beat"], ctx["bar_s"]
    s_g, s_o = ctx["sec_starts"][1], ctx["sec_starts"][4]
    for bar_i in range(s_g, s_o):
        t0 = bar_i * bar
        for off, freq in [(0.5, 220.0), (1.5, 275.0), (2.25, 200.0), (3.5, 260.0)]:
            place(buf, synth_conga(0.18, freq), t0 + off * beat, gain=0.36, pan=-0.22 if off < 2 else 0.22)
        place(buf, synth_marimba(72 + (bar_i % 4) * 2, 0.35), t0 + 1.5 * beat, gain=0.28, pan=0.26)


def _hook_temple_bell(buf, ctx):
    dur = ctx["dur_s"]
    events = [(1.5, 60), (10.5, 67), (21.0, 64), (32.0, 69), (44.0, 60), (52.0, 67)]
    for t_ev, m in events:
        if t_ev < dur - 5.5:
            place(buf, synth_crystal_bowl(m, 6.8), t_ev, gain=0.45, pan=-0.2 if m % 2 else 0.2)
            place(buf, synth_gong(4.6, 118.0 + (m % 5) * 9.0, seed=3900 + m), t_ev + 0.08, gain=0.30)
    place(buf, synth_harp_gliss([60, 62, 64, 67, 69, 72, 74], 2.2, -0.5, 0.5, seed=3950), 34.0, gain=0.34)


def _hook_revelation(buf, ctx):
    bar = ctx["bar_s"]
    s_c, s_o = ctx["sec_starts"][3], ctx["sec_starts"][4]
    cello_line = [50, 53, 57, 55, 53, 52, 50, 57]
    for i, bar_i in enumerate(range(s_c, s_o)):
        m = cello_line[i % len(cello_line)]
        place(buf, synth_cello_solo(m, bar * 0.95), bar_i * bar, gain=0.52, pan=-0.18)


TRACKS_33_40: list[tuple[str, dict]] = [
    (
        "track_33_极简商务科技发布_CorporateInnovationMinimal_118bpm_54s",
        {
            "bpm": 118, "dur_s": 54.0, "seed": 1233,
            "chords_groove": [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]],
            "chords_break": [[41, 45, 48], [48, 52, 55], [43, 47, 50], [45, 48, 52]],
            "chords_climax": [[48, 52, 55], [43, 47, 50], [45, 48, 52], [41, 45, 48]],
            "outro_chord": [48, 52, 55],
            "pad_kind": "warm", "bass_kind": "saw", "arp_kind": "pluck",
            "lead_kind": "piano", "break_kind": "marimba", "counter_kind": "bowed",
            "drum_style": "house", "fx_mode": "light", "reverb_wet": 0.26, "reverb_decay": 1.3,
            "melody_a": [(0.0, 72, 1.0), (1.5, 74, 1.0), (3.0, 76, 1.5), (5.0, 79, 1.5),
                         (7.0, 76, 1.5), (9.0, 74, 1.5), (11.0, 72, 2.5)],
            "melody_break": [(0.0, 76, 1.5), (2.0, 79, 1.5), (4.5, 84, 2.0), (7.5, 79, 2.0), (10.5, 76, 2.5)],
            "melody_climax": [(0.0, 79, 1.0), (1.5, 81, 1.0), (3.0, 84, 1.5), (5.0, 83, 1.5),
                              (7.0, 79, 1.5), (9.0, 76, 1.5), (11.0, 84, 3.0)],
        },
    ),
    (
        "track_34_惊悚心跳低频压迫_DarkThrillerHeartbeatBass_90bpm_56s",
        {
            "bpm": 90, "dur_s": 56.0, "seed": 1234,
            "chords_groove": [[36, 39, 43], [36, 39, 44], [35, 38, 43], [36, 39, 42]],
            "chords_break": [[36, 42, 43], [35, 41, 43], [36, 39, 43], [35, 38, 43]],
            "chords_climax": [[36, 39, 43], [37, 40, 44], [39, 42, 46], [35, 38, 43]],
            "outro_chord": [36, 39, 43],
            "pad_kind": "drone", "bass_kind": "reese", "arp_kind": "musicbox",
            "lead_kind": "tremolo", "break_kind": "piano", "counter_kind": "brass",
            "drum_style": "ticking", "fx_mode": "cinema", "reverb_wet": 0.36, "reverb_decay": 1.9,
            "melody_a": [(0.0, 60, 2.0), (2.5, 63, 1.5), (4.5, 62, 2.0), (7.0, 60, 2.0),
                         (9.5, 59, 2.0), (12.0, 60, 3.0)],
            "melody_break": [(0.0, 72, 2.0), (2.5, 71, 2.0), (5.0, 67, 2.5), (8.5, 66, 3.0)],
            "melody_climax": [(0.0, 72, 1.5), (2.0, 75, 1.5), (4.0, 74, 2.0), (6.5, 72, 2.0),
                              (9.0, 71, 2.0), (11.5, 72, 3.2)],
            "hook": _hook_heartbeat,
        },
    ),
    (
        "track_35_春日竹笛雅集室内乐_SpringBambooFluteChamber_88bpm_58s",
        {
            "bpm": 88, "dur_s": 58.0, "seed": 1235,
            "chords_groove": [[43, 50, 55], [40, 47, 52], [45, 52, 57], [43, 50, 55]],
            "chords_break": [[45, 50, 55], [40, 47, 52], [43, 47, 50], [45, 50, 57]],
            "chords_climax": [[43, 50, 55], [48, 55, 60], [45, 52, 57], [43, 50, 55]],
            "outro_chord": [43, 50, 55],
            "pad_kind": "warm", "bass_kind": "cello", "arp_kind": "guzheng",
            "lead_kind": "dizi", "break_kind": "guqin", "counter_kind": "bowed",
            "drum_style": "acoustic", "fx_mode": "ancient", "reverb_wet": 0.36, "reverb_decay": 1.9,
            "melody_a": [(0.0, 67, 1.5), (1.5, 69, 1.5), (3.0, 71, 2.0), (5.5, 74, 2.0),
                         (8.0, 76, 2.0), (10.5, 74, 1.5), (12.5, 71, 2.8)],
            "melody_break": [(0.0, 74, 2.0), (2.5, 71, 2.0), (5.0, 69, 2.5), (8.5, 67, 3.0)],
            "melody_climax": [(0.0, 79, 1.5), (1.5, 81, 1.5), (3.0, 83, 2.0), (5.5, 86, 2.0),
                              (8.0, 83, 2.0), (10.5, 81, 1.5), (12.5, 79, 3.0)],
        },
    ),
    (
        "track_36_终局之战混合重鼓史诗_GrandFinaleHybridDrums_132bpm_60s",
        {
            "bpm": 132, "dur_s": 60.0, "seed": 1236,
            "chords_groove": [[38, 45, 50], [41, 48, 53], [46, 53, 58], [45, 52, 57]],
            "chords_break": [[46, 53, 58], [41, 48, 53], [43, 50, 55], [45, 52, 57]],
            "chords_climax": [[38, 45, 50], [46, 53, 58], [48, 55, 60], [50, 57, 62]],
            "outro_chord": [38, 45, 50],
            "pad_kind": "bright_drone", "bass_kind": "power", "arp_kind": "pluck",
            "lead_kind": "brass", "break_kind": "cello", "counter_kind": "tremolo",
            "drum_style": "epic", "fx_mode": "cinema", "reverb_wet": 0.34, "reverb_decay": 1.8,
            "melody_a": [(0.0, 62, 1.5), (1.5, 65, 1.5), (3.0, 69, 2.0), (5.5, 67, 1.5),
                         (7.5, 65, 1.5), (9.5, 64, 2.0), (12.0, 62, 3.0)],
            "melody_break": [(0.0, 58, 2.0), (2.5, 60, 2.0), (5.0, 62, 2.5), (8.0, 65, 3.0)],
            "melody_climax": [(0.0, 74, 1.5), (1.5, 77, 1.5), (3.0, 81, 2.0), (5.5, 79, 1.5),
                              (7.5, 77, 1.5), (9.5, 76, 1.5), (11.5, 74, 3.2)],
            "hook": _hook_hybrid_finale,
        },
    ),
    (
        "track_37_盛夏日落热带律动_TropicalSummerSunsetGroove_108bpm_54s",
        {
            "bpm": 108, "dur_s": 54.0, "seed": 1237,
            "chords_groove": [[41, 45, 48], [43, 47, 50], [45, 48, 52], [48, 52, 55]],
            "chords_break": [[41, 45, 48], [48, 52, 55], [43, 47, 50], [45, 48, 52]],
            "chords_climax": [[41, 45, 48], [43, 47, 50], [48, 52, 55], [45, 48, 52]],
            "outro_chord": [48, 52, 55],
            "pad_kind": "warm", "bass_kind": "funk", "arp_kind": "ukulele",
            "lead_kind": "marimba", "break_kind": "guitar", "counter_kind": "epiano",
            "drum_style": "funk", "fx_mode": "light", "reverb_wet": 0.28, "reverb_decay": 1.3,
            "melody_a": [(0.0, 69, 1.0), (1.5, 72, 1.0), (3.0, 74, 1.5), (5.0, 76, 1.5),
                         (7.0, 72, 1.5), (9.0, 69, 1.5), (11.0, 72, 2.5)],
            "melody_break": [(0.0, 76, 1.5), (2.0, 74, 1.5), (4.5, 72, 2.0), (7.5, 69, 2.5)],
            "melody_climax": [(0.0, 81, 1.0), (1.5, 79, 1.0), (3.0, 76, 1.5), (5.0, 74, 1.5),
                              (7.0, 76, 1.5), (9.0, 79, 1.5), (11.0, 84, 3.0)],
            "hook": _hook_tropical,
        },
    ),
    (
        "track_38_复古八零合成波驰骋_Retro80sSynthwaveDrive_120bpm_56s",
        {
            "bpm": 120, "dur_s": 56.0, "seed": 1238,
            "chords_groove": [[45, 48, 52], [41, 45, 48], [48, 52, 55], [43, 47, 50]],
            "chords_break": [[41, 45, 48], [43, 47, 50], [45, 48, 52], [43, 47, 50]],
            "chords_climax": [[45, 48, 52], [48, 52, 55], [41, 45, 48], [43, 47, 50]],
            "outro_chord": [45, 48, 52],
            "pad_kind": "shimmer", "bass_kind": "saw", "arp_kind": "pluck",
            "lead_kind": "sawlead", "break_kind": "epiano", "counter_kind": "supersaw",
            "drum_style": "synthwave", "fx_mode": "cinema", "reverb_wet": 0.34, "reverb_decay": 1.6,
            "melody_a": [(0.0, 69, 1.5), (1.5, 72, 1.0), (3.0, 76, 1.5), (5.0, 74, 1.5),
                         (7.0, 72, 1.5), (9.0, 69, 1.5), (11.0, 67, 1.5), (13.0, 69, 2.5)],
            "melody_break": [(0.0, 76, 2.0), (2.5, 74, 2.0), (5.0, 72, 2.5), (8.5, 69, 3.0)],
            "melody_climax": [(0.0, 81, 1.5), (1.5, 84, 1.0), (3.0, 88, 1.5), (5.0, 86, 1.5),
                              (7.0, 84, 1.5), (9.0, 81, 1.5), (11.0, 79, 1.5), (13.0, 81, 2.5)],
        },
    ),
    (
        "track_39_古刹钟磬禅定冥想_SereneTempleBellMeditation_72bpm_60s",
        {
            "bpm": 72, "dur_s": 60.0, "seed": 1239,
            "chords_groove": [[48, 55, 60], [45, 52, 57], [43, 50, 55], [48, 55, 60]],
            "chords_break": [[45, 50, 57], [43, 48, 55], [41, 48, 53], [48, 55, 60]],
            "chords_climax": [[48, 55, 60], [43, 50, 55], [45, 52, 57], [48, 55, 60]],
            "outro_chord": [48, 55, 60],
            "pad_kind": "shimmer", "bass_kind": "cello", "arp_kind": "guqin",
            "lead_kind": "bowl", "break_kind": "dizi", "counter_kind": "bowed",
            "drum_style": "sparse", "fx_mode": "zen", "reverb_wet": 0.46, "reverb_decay": 2.8,
            "melody_a": [(0.0, 60, 3.0), (3.5, 64, 3.0), (7.0, 67, 3.0), (11.0, 72, 3.5)],
            "melody_break": [(0.0, 72, 3.0), (3.5, 74, 3.0), (7.5, 76, 3.5)],
            "melody_climax": [(0.0, 72, 3.0), (3.5, 76, 3.0), (7.0, 79, 3.0), (11.0, 72, 3.5)],
            "hook": _hook_temple_bell,
        },
    ),
    (
        "track_40_真相大白钢琴大提琴_DramaticRevelationPianoCello_84bpm_58s",
        {
            "bpm": 84, "dur_s": 58.0, "seed": 1240,
            "chords_groove": [[38, 41, 45], [46, 50, 53], [41, 45, 48], [48, 52, 55]],
            "chords_break": [[43, 46, 50], [38, 41, 45], [46, 50, 53], [45, 49, 52]],
            "chords_climax": [[38, 41, 45], [46, 50, 53], [48, 52, 55], [50, 53, 57]],
            "outro_chord": [38, 41, 45],
            "pad_kind": "warm", "bass_kind": "cello", "arp_kind": "piano",
            "lead_kind": "piano", "break_kind": "cello", "counter_kind": "bowed",
            "drum_style": "sparse", "fx_mode": "cinema", "climax_oct": 12, "reverb_wet": 0.38, "reverb_decay": 2.2,
            "melody_a": [(0.0, 62, 2.0), (2.0, 65, 1.5), (3.5, 69, 2.0), (6.0, 67, 2.0),
                         (8.5, 65, 2.0), (11.0, 64, 1.5), (12.5, 62, 3.0)],
            "melody_break": [(0.0, 57, 2.5), (3.0, 58, 2.0), (5.5, 60, 2.5), (8.5, 62, 3.0)],
            "melody_climax": [(0.0, 62, 2.0), (2.0, 65, 1.5), (3.5, 69, 2.5), (6.5, 72, 2.0),
                              (9.0, 69, 2.0), (11.5, 67, 1.5), (13.0, 62, 3.0)],
            "hook": _hook_revelation,
        },
    ),
]


def main() -> None:
    print(f"Building {len(TRACKS_33_40)} structured scores (track_33..40)...")
    for name, spec in TRACKS_33_40:
        n, dur, rms = export_full_track(name, spec)
        print(f"  OK {n} ({dur:.1f}s, rms={rms:.3f})")


if __name__ == "__main__":
    main()
