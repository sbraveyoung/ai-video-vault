#!/usr/bin/env python3
"""Build Wave A Part 1: 16 loopable stereo instrumental BGMs (bgm_69..bgm_84, WAV + MP3)
arranged as 8 paired FullMix + Underbed stem sets for seamless narration ducking.
Strictly ZERO vocals/speech/lyrics. Does not touch earlier scripts or files.
"""

from __future__ import annotations

import json
import subprocess
import sys
import wave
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
    synth_saw_bass,
    synth_snare_clap,
    synth_warm_pad,
)
from build_v2_audio_pack import synth_epic_brass
from build_v3_audio_3d_luts import (
    FFPROBE_BIN,
    make_loop_crossfade,
    synth_bowed_string,
    synth_shimmer_pad,
    synth_supersaw_stab,
    synth_woodblock,
    wav_to_mp3_v3,
)
from build_v4_audio_pack2 import synth_marimba, synth_upright_pizz
from build_v5_audio_pack3 import synth_cinema_piano, synth_crash_cymbal
from build_v6_audio_pack4 import synth_reese_bass

BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"


def save_pair(stem_full: str, stem_bed: str, full_buf: np.ndarray, bed_buf: np.ndarray, dur: float, wet: float, dec: float, xf: float) -> None:
    for stem, raw in [(stem_full, full_buf), (stem_bed, bed_buf)]:
        out = make_loop_crossfade(add_stereo_reverb(raw, wet=wet, decay_s=dec), dur, xfade_s=xf)
        p = BGM_DIR / stem
        save_stereo_wav(p.with_suffix(".wav"), out)
        wav_to_mp3_v3(p.with_suffix(".wav"), p.with_suffix(".mp3"))


def render_stem_pair(cfg: dict) -> None:
    bpm = cfg["bpm"]
    dur = cfg["dur"]
    beat = 60.0 / bpm
    n_ext = int((dur + 1.5) * SR)
    bed = np.zeros((n_ext, 2), dtype=np.float64)
    lead = np.zeros((n_ext, 2), dtype=np.float64)

    bars = int(dur / (4 * beat)) + 2
    prog = cfg["prog"]
    style = cfg["style"]
    seed0 = cfg["seed"]

    for bar in range(bars):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.3:
            break
        ch, root, mel = prog[bar % len(prog)]

        # --- UNDERBED LAYER (foundation pad / bass / drums) ---
        if style in ("electro", "tech", "runway"):
            place(bed, synth_shimmer_pad(ch, 4.1 * beat), t0, gain=0.28)
            for b_i in range(4):
                bt = t0 + b_i * beat
                place(bed, synth_kick(0.26, 146.0 if style == "electro" else 124.0, 44.0), bt, gain=0.84)
                if b_i in (1, 3):
                    if style == "tech":
                        place(bed, synth_woodblock(0.036, 1520.0), bt, gain=0.44, pan=0.2 if b_i == 1 else -0.2)
                    else:
                        place(bed, synth_snare_clap(0.20, seed=seed0 + bar * 4 + b_i), bt, gain=0.68)
            for e in range(8):
                st = t0 + e * 0.5 * beat
                b_note = root + (12 if (style == "electro" and e % 2 == 1) else 0)
                cut = 760.0 if style == "electro" else (520.0 if style == "runway" else 420.0)
                place(bed, synth_saw_bass(b_note, 0.42 * beat, cutoff_hz=cut), st, gain=0.54)
            for s16 in range(16):
                st = t0 + s16 * 0.25 * beat
                place(bed, synth_hihat(0.034, s16 == 14, seed=seed0 + 200 + bar * 16 + s16), st, gain=0.18 if s16 % 2 == 0 else 0.10, pan=-0.34 if s16 % 2 else 0.34)
        elif style == "guofeng":
            place(bed, synth_warm_pad(ch, 4.2 * beat), t0, gain=0.34)
            for kb, kg in [(0.0, 0.96), (0.75, 0.66), (1.5, 0.85), (2.5, 0.88), (3.25, 0.65)]:
                place(bed, synth_kick(0.45, 130.0, 38.0), t0 + kb * beat, gain=kg)
            for sb in (1.0, 3.0):
                place(bed, synth_snare_clap(0.22, seed=seed0 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.70)
            place(bed, synth_saw_bass(root, 1.9 * beat, cutoff_hz=380.0), t0, gain=0.56)
            place(bed, synth_saw_bass(root, 1.8 * beat, cutoff_hz=360.0), t0 + 2.0 * beat, gain=0.52)
        elif style == "healing":
            place(bed, synth_warm_pad(ch, 4.4 * beat), t0, gain=0.52)
            for i, cn in enumerate([ch[0], ch[1], ch[2], ch[3]]):
                place(bed, synth_bowed_string(cn, 1.15 * beat, accent=0.62), t0 + i * beat, gain=0.45, pan=-0.32 + 0.22 * i)
        elif style == "suspense":
            place(bed, synth_reese_bass(root, 3.9 * beat, cutoff_hz=440.0 + 60.0 * (bar % 2)), t0, gain=0.68)
            for hb in (0.0, 2.0):
                place(bed, synth_kick(0.32, 86.0, 32.0), t0 + hb * beat, gain=0.86)
                place(bed, synth_kick(0.24, 72.0, 28.0), t0 + hb * beat + 0.19, gain=0.54)
            for tk in range(8):
                place(bed, synth_woodblock(0.03, 1580.0 if tk % 2 == 0 else 1320.0), t0 + tk * 0.5 * beat, gain=0.26, pan=0.35 if tk % 2 else -0.35)
        elif style == "history":
            place(bed, synth_warm_pad(ch, 4.4 * beat), t0, gain=0.50)
            place(bed, synth_saw_bass(root, 3.8 * beat, cutoff_hz=280.0), t0, gain=0.48)
            for tb, tg in [(0.0, 0.90), (2.0, 0.68), (3.0, 0.76), (3.5, 0.60)]:
                place(bed, synth_kick(0.55, 108.0, 34.0), t0 + tb * beat, gain=tg)
        elif style == "space":
            place(bed, synth_shimmer_pad(ch, 4.5 * beat), t0, gain=0.70)
            sn = int(4.4 * beat * SR)
            st = np.arange(sn) / SR
            place(bed, np.sin(2.0 * np.pi * midi_to_hz(root) * st) * (np.sin(np.pi * st / (4.4 * beat)) ** 0.7), t0, gain=0.36, pan=0.0)

        # --- LEAD / TOP MELODIC LAYER (included only in FullMix) ---
        if style == "electro":
            for soff in (0.0, 0.75, 1.5, 2.5, 3.25):
                place(lead, synth_supersaw_stab(ch, 0.45 * beat, cutoff_hz=4000.0), t0 + soff * beat, gain=0.58)
            for i, mn in enumerate(mel):
                place(lead, synth_fm_epiano(mn, 0.45 * beat, 0.90), t0 + i * beat, gain=0.52, pan=0.32 if i % 2 else -0.32)
        elif style == "guofeng":
            for i, pn in enumerate(mel):
                place(lead, synth_karplus_pluck(pn, 0.75, 0.995, seed=seed0 + 400 + bar * 10 + i), t0 + i * 0.5 * beat, gain=0.78, pan=-0.34 + 0.09 * i)
        elif style == "runway":
            for i, mn in enumerate(mel):
                place(lead, synth_fm_epiano(mn, 0.45, 0.80), t0 + (0.5 + i) * beat, gain=0.56, pan=-0.42 if i % 2 == 0 else 0.42)
            for e in range(8):
                place(lead, synth_marimba(ch[e % len(ch)] + 12, 0.30), t0 + e * 0.5 * beat, gain=0.40, pan=0.45 if e % 2 else -0.45)
        elif style == "tech":
            for s16 in range(16):
                if s16 % 2 == 0:
                    place(lead, synth_marimba(mel[(s16 // 2) % len(mel)], 0.34), t0 + s16 * 0.25 * beat, gain=0.52, pan=-0.46 if (s16 // 2) % 2 == 0 else 0.46)
                elif s16 % 4 == 1:
                    place(lead, synth_fm_epiano(mel[s16 % len(mel)] + 12, 0.24, 0.72), t0 + s16 * 0.25 * beat, gain=0.36, pan=0.52)
        elif style == "healing":
            for i, mn in enumerate(mel):
                place(lead, synth_cinema_piano(mn, 2.2, 0.82), t0 + i * beat, gain=0.68, pan=0.22 if i % 2 == 0 else -0.18)
            place(lead, synth_bowed_string(mel[0] - 12, 2.0 * beat, accent=0.90), t0, gain=0.76, pan=-0.16)
            place(lead, synth_bowed_string(mel[2] - 12, 2.0 * beat, accent=0.86), t0 + 2.0 * beat, gain=0.72, pan=-0.16)
        elif style == "suspense":
            for i, mn in enumerate(mel):
                place(lead, synth_bowed_string(mn, 0.95 * beat, tremolo_hz=12.0, accent=0.75), t0 + i * beat, gain=0.58, pan=-0.45 if i % 2 == 0 else 0.45)
                place(lead, synth_upright_pizz(mn - 24, 0.42), t0 + (i + 0.5) * beat, gain=0.62, pan=0.28)
        elif style == "history":
            place(lead, synth_epic_brass(ch[:3], 4.0 * beat), t0, gain=0.64)
            if bar % 2 == 0:
                place(lead, synth_crash_cymbal(1.6, seed=seed0 + bar), t0, gain=0.44, pan=0.20)
            for i, mn in enumerate(mel):
                place(lead, synth_bowed_string(mn, 1.0 * beat, accent=0.85), t0 + i * beat, gain=0.58, pan=-0.38 if i % 2 == 0 else 0.38)
        elif style == "space":
            for i, mn in enumerate(mel):
                bt = t0 + (0.3 + i * 0.95) * beat
                if bt < dur + 0.4:
                    place(lead, synth_fm_epiano(mn, 2.0, 0.65), bt, gain=0.44, pan=-0.52 + (i / max(len(mel) - 1, 1)) * 1.04)

    save_pair(cfg["full"], cfg["bed"], bed + lead, bed, dur, cfg["wet"], cfg["dec"], cfg["xf"])


def main() -> None:
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        {
            "full": "bgm_69_快节奏卡点电音全混音_FullMix_132bpm_16s",
            "bed": "bgm_70_快节奏卡点电音铺底鼓组_Underbed_132bpm_16s",
            "bpm": 132.0, "dur": 16.0, "style": "electro", "seed": 6900, "wet": 0.22, "dec": 0.85, "xf": 0.6,
            "prog": [([52, 55, 59, 64], 40, [76, 74, 71, 76]), ([48, 52, 55, 60], 36, [72, 71, 67, 72]), ([55, 59, 62, 67], 43, [74, 76, 79, 76]), ([50, 54, 57, 62], 38, [74, 71, 69, 66])],
        },
        {
            "full": "bgm_71_古风短剧反转燃曲全混音_FullMix_124bpm_16s",
            "bed": "bgm_72_古风短剧反转铺底战鼓_Underbed_124bpm_16s",
            "bpm": 124.0, "dur": 16.0, "style": "guofeng", "seed": 7100, "wet": 0.30, "dec": 1.15, "xf": 0.7,
            "prog": [([50, 57, 62], 38, [62, 65, 67, 69, 72, 69, 67, 65]), ([46, 53, 58], 34, [62, 60, 62, 65, 69, 67, 65, 62]), ([48, 55, 60], 36, [69, 72, 74, 72, 69, 67, 65, 67]), ([50, 57, 62], 38, [65, 62, 60, 62, 65, 69, 67, 62])],
        },
        {
            "full": "bgm_73_轻奢时尚T台律动全混音_FullMix_120bpm_16s",
            "bed": "bgm_74_轻奢时尚T台铺底贝斯_Underbed_120bpm_16s",
            "bpm": 120.0, "dur": 16.0, "style": "runway", "seed": 7300, "wet": 0.26, "dec": 1.0, "xf": 0.7,
            "prog": [([53, 56, 60, 63], 41, [72, 75, 77, 75]), ([49, 53, 56, 60], 37, [72, 73, 77, 73]), ([51, 55, 58, 63], 39, [70, 75, 79, 75]), ([48, 55, 58, 60], 36, [72, 70, 67, 70])],
        },
        {
            "full": "bgm_75_科技数码开箱清爽全混音_FullMix_118bpm_16s",
            "bed": "bgm_76_科技数码开箱铺底轻律动_Underbed_118bpm_16s",
            "bpm": 118.0, "dur": 16.0, "style": "tech", "seed": 7500, "wet": 0.24, "dec": 0.9, "xf": 0.7,
            "prog": [([50, 57, 62, 66], 38, [69, 74, 78, 74]), ([45, 52, 57, 61], 33, [69, 73, 76, 73]), ([47, 54, 59, 62], 35, [71, 74, 78, 74]), ([43, 50, 55, 59], 31, [67, 71, 74, 71])],
        },
        {
            "full": "bgm_77_情感治愈大提琴钢琴全混音_FullMix_74bpm_18s",
            "bed": "bgm_78_情感治愈大提琴铺底弦乐_Underbed_74bpm_18s",
            "bpm": 74.0, "dur": 18.0, "style": "healing", "seed": 7700, "wet": 0.44, "dec": 2.0, "xf": 1.1,
            "prog": [([48, 55, 60, 64], 36, [72, 76, 79, 76]), ([45, 52, 57, 60], 33, [72, 74, 72, 69]), ([41, 48, 53, 57], 29, [69, 72, 74, 72]), ([43, 50, 55, 59], 31, [71, 74, 72, 67])],
        },
        {
            "full": "bgm_79_悬疑反转重低音全混音_FullMix_108bpm_16s",
            "bed": "bgm_80_悬疑反转重低音暗涌铺底_Underbed_108bpm_16s",
            "bpm": 108.0, "dur": 16.0, "style": "suspense", "seed": 7900, "wet": 0.36, "dec": 1.4, "xf": 0.8,
            "prog": [([48, 51, 55], 36, [72, 75, 74, 78]), ([44, 48, 51], 32, [75, 72, 71, 74]), ([41, 44, 48], 29, [72, 74, 77, 75]), ([43, 47, 50], 31, [74, 71, 68, 71])],
        },
        {
            "full": "bgm_81_历史纪录片交响全混音_FullMix_94bpm_20s",
            "bed": "bgm_82_历史纪录片低音弦乐铺底_Underbed_94bpm_20s",
            "bpm": 94.0, "dur": 20.0, "style": "history", "seed": 8100, "wet": 0.46, "dec": 2.1, "xf": 1.2,
            "prog": [([45, 52, 57, 60], 33, [69, 72, 76, 72]), ([41, 48, 53, 57], 29, [69, 72, 77, 72]), ([48, 55, 60, 64], 36, [72, 76, 79, 76]), ([43, 50, 55, 59], 31, [74, 71, 67, 71])],
        },
        {
            "full": "bgm_83_星际探索环境电子全混音_FullMix_70bpm_18s",
            "bed": "bgm_84_星际探索极简氛围铺底_Underbed_70bpm_18s",
            "bpm": 70.0, "dur": 18.0, "style": "space", "seed": 8300, "wet": 0.52, "dec": 2.4, "xf": 1.2,
            "prog": [([40, 47, 52, 59, 64], 28, [76, 79, 83, 79]), ([36, 43, 48, 55, 59], 24, [72, 76, 79, 76]), ([45, 52, 57, 64, 67], 33, [76, 81, 83, 81]), ([43, 50, 55, 62, 66], 31, [74, 78, 81, 78])],
        },
    ]

    for s in specs:
        render_stem_pair(s)

    # Self-verify bgm_69..bgm_84
    errors: list[str] = []
    for s in specs:
        for stem in (s["full"], s["bed"]):
            for ext in (".wav", ".mp3"):
                p = BGM_DIR / f"{stem}{ext}"
                if not p.exists() or p.stat().st_size < 10_000:
                    errors.append(f"Missing/small: {p.name}")
                    continue
                info = json.loads(subprocess.run([FFPROBE_BIN, "-v", "error", "-print_format", "json", "-show_format", str(p)], capture_output=True, text=True, check=True).stdout)
                dur = float(info["format"]["duration"])
                if abs(dur - s["dur"]) > 0.35:
                    errors.append(f"Dur mismatch {p.name}: {dur:.2f} != {s['dur']:.2f}")
                if ext == ".wav":
                    with wave.open(str(p), "rb") as wf:
                        assert wf.getnchannels() == 2 and wf.getframerate() == 48000
                        arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
                        rms = float(np.sqrt(np.mean(arr * arr)))
                        if not np.isfinite(rms) or rms <= 0.03:
                            errors.append(f"Low RMS {p.name}: {rms:.5f}")
    if errors:
        print("[FAIL]", errors)
        sys.exit(1)
    print("[PASS] build_v9a_bgm_stems_69_84: 16 paired BGMs (WAV+MP3, 84 total BGMs) verified!")


if __name__ == "__main__":
    main()
