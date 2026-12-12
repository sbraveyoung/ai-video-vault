#!/usr/bin/env python3
"""V10 Deliverable 3a: Generate 12 seamless loopable stereo instrumental BGMs (bgm_69..bgm_80).
6 paired themes x (Full-Mix + Underbed Ducking Stem) = 12 BGMs -> 80 total BGMs (48kHz WAV + 192k MP3).
Strictly ZERO vocals/speech. Never touches bgm_01..bgm_68.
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
from build_v3_audio_3d_luts import (
    FFPROBE_BIN,
    butter_low,
    make_loop_crossfade,
    synth_acoustic_guitar,
    synth_bamboo_dizi,
    synth_bowed_string,
    synth_shimmer_pad,
    synth_woodblock,
    wav_to_mp3_v3,
)
from build_v4_audio_pack2 import synth_marimba, synth_upright_pizz
from build_v5_audio_pack3 import synth_cinema_piano
from build_v6_audio_pack4 import synth_reese_bass
from build_v7_audio_pack5 import synth_808_glide

BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"


def _carve_underbed(stereo: np.ndarray) -> np.ndarray:
    """Gentle 1kHz-3.8kHz notch + warm low-pass for voiceover/narration headroom."""
    # High-shelf/low-pass attenuation above 3.6kHz + subtle mid pocket cut
    sos_lp = signal.butter(2, 3400.0 / (SR * 0.5), btype="low", output="sos")
    sos_bp = signal.butter(2, [950.0 / (SR * 0.5), 3200.0 / (SR * 0.5)], btype="band", output="sos")
    out = np.empty_like(stereo)
    for ch in range(2):
        x = stereo[:, ch]
        mid = signal.sosfiltfilt(sos_bp, x)
        warm = signal.sosfiltfilt(sos_lp, x - 0.52 * mid)
        out[:, ch] = 0.78 * warm + 0.22 * (x - 0.60 * mid)
    return out


def _export_pair(full_name: str, bed_name: str, full_buf: np.ndarray, bed_buf: np.ndarray, dur: float) -> list[tuple[str, float]]:
    full_loop = make_loop_crossfade(add_stereo_reverb(full_buf, wet=0.26, decay_s=1.2), dur, xfade_s=0.9)
    bed_loop = make_loop_crossfade(add_stereo_reverb(_carve_underbed(bed_buf), wet=0.34, decay_s=1.5), dur, xfade_s=1.0)
    for name, audio, tdb in [(full_name, full_loop, -1.5), (bed_name, bed_loop, -4.0)]:
        wp = BGM_DIR / f"{name}.wav"
        mp = BGM_DIR / f"{name}.mp3"
        save_stereo_wav(wp, audio, target_db=tdb)
        wav_to_mp3_v3(wp, mp)
    return [(full_name, dur), (bed_name, dur)]


def build_pair_1_xianxia() -> list[tuple[str, float]]:
    """bgm_69 & bgm_70: Xianxia Bamboo Flute & Guzheng (120 BPM, 16.0s, D minor pentatonic)."""
    bpm, dur = 120.0, 16.0
    beat = 60.0 / bpm
    n = int((dur + 1.5) * SR)
    full, bed = np.zeros((n, 2)), np.zeros((n, 2))
    roots = [50, 46, 48, 50, 45, 46, 48, 50]
    arp = [62, 65, 67, 69, 72, 69, 67, 65]
    flute_notes = [(0.0, 74, 1.8), (2.0, 77, 1.5), (4.0, 79, 2.2), (7.0, 74, 1.0),
                   (8.0, 72, 1.8), (10.0, 69, 1.8), (12.0, 74, 2.5), (15.0, 72, 0.9)]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        r = roots[bar % 8]
        pad = synth_shimmer_pad([r + 12, r + 19, r + 24], 4.2 * beat)
        place(full, pad, t0, gain=0.28)
        place(bed, pad, t0, gain=0.40)
        sub = synth_bowed_string(r, 3.8 * beat)
        place(full, sub, t0, gain=0.26, pan=-0.12)
        place(bed, sub, t0, gain=0.30, pan=-0.10)
        for i in range(8):
            note = arp[(i + bar * 2) % len(arp)]
            pl = synth_karplus_pluck(note, 1.1, brightness=0.995, seed=6900 + bar * 10 + i)
            pan = -0.35 + 0.70 * (i / 7.0)
            place(full, pl, t0 + i * 0.5 * beat, gain=0.42, pan=pan)
            if i % 2 == 0:
                place(bed, pl, t0 + i * 0.5 * beat, gain=0.22, pan=pan * 0.7)
        place(full, synth_kick(0.32, 118.0, 44.0), t0, gain=0.58)
        place(full, synth_woodblock(0.08, 680.0), t0 + 2.0 * beat, gain=0.26, pan=0.22)
        place(bed, synth_woodblock(0.08, 540.0), t0 + 2.0 * beat, gain=0.14, pan=0.18)
    for t_b, midi, d_b in flute_notes:
        dizi = synth_bamboo_dizi(midi, d_b * beat)
        place(full, dizi, t_b * beat, gain=0.46, pan=0.08)
        place(full, dizi, (t_b + 16.0) * beat, gain=0.46, pan=0.08)
    return _export_pair(
        "bgm_69_古风仙侠竹笛古筝_完整版FullMix_120bpm_16s",
        "bgm_70_古风仙侠竹笛古筝_铺底版Underbed_120bpm_16s",
        full, bed, dur,
    )


def build_pair_2_cyber() -> list[tuple[str, float]]:
    """bgm_71 & bgm_72: Cyber Neon Pulse Synthwave (128 BPM, 15.0s, F minor)."""
    bpm, dur = 128.0, 15.0
    beat = 60.0 / bpm
    n = int((dur + 1.5) * SR)
    full, bed = np.zeros((n, 2)), np.zeros((n, 2))
    roots = [41, 41, 37, 39, 41, 41, 44, 43]
    lead_seq = [65, 68, 72, 70, 68, 65, 63, 65]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        r = roots[bar % 8]
        pad = synth_warm_pad([r + 12, r + 15, r + 19], 4.1 * beat)
        place(full, pad, t0, gain=0.26)
        place(bed, pad, t0, gain=0.38)
        reese = synth_reese_bass(r, 3.9 * beat)
        place(full, reese, t0, gain=0.32)
        place(bed, reese, t0, gain=0.34)
        for i in range(16):
            tb = t0 + i * 0.25 * beat
            bs = synth_saw_bass(r + (12 if i % 4 == 2 else 0), 0.22 * beat)
            place(full, bs, tb, gain=0.34 if i % 2 == 0 else 0.24)
            if i % 4 == 0:
                place(bed, bs, tb, gain=0.20)
        for b_i in range(4):
            place(full, synth_kick(0.30, 150.0, 42.0), t0 + b_i * beat, gain=0.82)
            place(bed, synth_kick(0.28, 115.0, 42.0), t0 + b_i * beat, gain=0.36)
            place(full, synth_hihat(0.06, open_hat=False, seed=7100 + bar * 8 + b_i), t0 + (b_i + 0.5) * beat, gain=0.30, pan=0.25)
        for sb in (1.0, 3.0):
            place(full, synth_snare_clap(0.18, seed=7150 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.66)
        for k in range(8):
            note = lead_seq[(k + bar) % 8] + (12 if bar % 4 == 3 else 0)
            place(full, synth_fm_epiano(note, 0.42 * beat), t0 + k * 0.5 * beat, gain=0.34, pan=-0.28 + 0.56 * (k % 2))
    return _export_pair(
        "bgm_71_赛博都市霓虹脉冲_完整版FullMix_128bpm_15s",
        "bgm_72_赛博都市霓虹脉冲_铺底版Underbed_128bpm_15s",
        full, bed, dur,
    )


def build_pair_3_luxury() -> list[tuple[str, float]]:
    """bgm_73 & bgm_74: Luxury Black-Gold Commercial Groove (96 BPM, 20.0s, G minor)."""
    bpm, dur = 96.0, 20.0
    beat = 60.0 / bpm
    n = int((dur + 1.5) * SR)
    full, bed = np.zeros((n, 2)), np.zeros((n, 2))
    chords = [
        [55, 58, 62, 65], [51, 55, 58, 62],
        [48, 55, 58, 60], [50, 54, 57, 62],
    ]
    roots = [43, 39, 36, 38]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        ch = chords[bar % 4]
        r = roots[bar % 4]
        pad = synth_warm_pad(ch, 4.1 * beat)
        place(full, pad, t0, gain=0.28)
        place(bed, pad, t0, gain=0.40)
        g808 = synth_808_glide(r, r + (2 if bar % 2 else 0), 3.8 * beat)
        place(full, g808, t0, gain=0.52)
        place(bed, g808, t0, gain=0.42)
        for idx, m in enumerate(ch):
            ep = synth_fm_epiano(m + 12, 1.6 * beat)
            place(full, ep, t0 + idx * 0.75 * beat, gain=0.30, pan=-0.3 + 0.2 * idx)
            if idx % 2 == 0:
                place(bed, ep, t0 + idx * 1.5 * beat, gain=0.18, pan=-0.2 + 0.4 * (idx // 2))
        for kb, kg in [(0.0, 0.80), (1.5, 0.62), (2.75, 0.68)]:
            place(full, synth_kick(0.36, 132.0, 40.0), t0 + kb * beat, gain=kg)
        place(bed, synth_kick(0.32, 108.0, 40.0), t0, gain=0.34)
        for sb in (1.0, 3.0):
            place(full, synth_snare_clap(0.16, seed=7300 + bar * 4 + int(sb)), t0 + sb * beat, gain=0.54)
        for h in range(8):
            place(full, synth_hihat(0.05, open_hat=False, seed=7350 + bar * 10 + h), t0 + h * 0.5 * beat, gain=0.24, pan=0.30)
            if h % 2 == 0:
                place(bed, synth_hihat(0.04, open_hat=False, seed=7390 + bar * 10 + h), t0 + h * 0.5 * beat, gain=0.12, pan=0.22)
    return _export_pair(
        "bgm_73_高端黑金奢品节拍_完整版FullMix_96bpm_20s",
        "bgm_74_高端黑金奢品节拍_铺底版Underbed_96bpm_20s",
        full, bed, dur,
    )


def build_pair_4_suspense() -> list[tuple[str, float]]:
    """bgm_75 & bgm_76: Suspense Detective Clockwork Pulse (120 BPM, 16.0s, C minor)."""
    bpm, dur = 120.0, 16.0
    beat = 60.0 / bpm
    n = int((dur + 1.5) * SR)
    full, bed = np.zeros((n, 2)), np.zeros((n, 2))
    ost = [48, 51, 55, 54, 48, 51, 56, 55]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        drone = synth_reese_bass(36 if bar % 4 < 3 else 35, 4.1 * beat)
        place(full, drone, t0, gain=0.36)
        place(bed, drone, t0, gain=0.40)
        st = synth_bowed_string(60 + (3 if bar % 2 else 0), 3.9 * beat)
        place(full, st, t0, gain=0.32, pan=-0.22)
        place(bed, st, t0, gain=0.24, pan=-0.18)
        for i in range(8):
            tb = t0 + i * 0.5 * beat
            tick = synth_woodblock(0.045, 1150.0 if i % 2 == 0 else 860.0)
            place(full, tick, tb, gain=0.28, pan=-0.30 if i % 2 == 0 else 0.30)
            place(bed, tick, tb, gain=0.18, pan=-0.20 if i % 2 == 0 else 0.20)
            pz = synth_upright_pizz(ost[i], 0.36)
            place(full, pz, tb, gain=0.44, pan=0.14)
            if i % 2 == 0:
                place(bed, pz, tb, gain=0.24, pan=0.10)
        place(full, synth_cinema_piano(72 if bar % 2 == 0 else 75, 2.2 * beat), t0, gain=0.44, pan=0.12)
        place(full, synth_kick(0.38, 105.0, 36.0), t0, gain=0.72)
        place(full, synth_kick(0.32, 98.0, 36.0), t0 + 2.5 * beat, gain=0.56)
    return _export_pair(
        "bgm_75_悬疑探案暗黑时钟_完整版FullMix_120bpm_16s",
        "bgm_76_悬疑探案暗黑时钟_铺底版Underbed_120bpm_16s",
        full, bed, dur,
    )


def build_pair_5_editorial() -> list[tuple[str, float]]:
    """bgm_77 & bgm_78: Knowledge Explainer Minimal Groove (128 BPM, 15.0s, A major)."""
    bpm, dur = 128.0, 15.0
    beat = 60.0 / bpm
    n = int((dur + 1.5) * SR)
    full, bed = np.zeros((n, 2)), np.zeros((n, 2))
    chords = [[57, 61, 64], [52, 56, 59], [54, 57, 61], [50, 54, 57]]
    roots = [45, 40, 42, 38]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        ch = chords[bar % 4]
        r = roots[bar % 4]
        pad = synth_warm_pad(ch, 4.1 * beat)
        place(full, pad, t0, gain=0.22)
        place(bed, pad, t0, gain=0.36)
        place(full, synth_upright_pizz(r, 0.7), t0, gain=0.52)
        place(full, synth_upright_pizz(r + 7, 0.6), t0 + 2.0 * beat, gain=0.44)
        place(bed, synth_upright_pizz(r, 0.7), t0, gain=0.38)
        for i in range(8):
            m = ch[i % 3] + (12 if i >= 4 else 0)
            mar = synth_marimba(m, 0.42)
            place(full, mar, t0 + i * 0.5 * beat, gain=0.38, pan=-0.32 + 0.64 * (i / 7.0))
            if i % 2 == 0:
                place(bed, mar, t0 + i * 0.5 * beat, gain=0.22, pan=-0.2 + 0.4 * ((i // 2) % 2))
        for kb in (0.0, 2.0):
            place(full, synth_kick(0.24, 138.0, 48.0), t0 + kb * beat, gain=0.62)
            place(bed, synth_kick(0.22, 115.0, 48.0), t0 + kb * beat, gain=0.30)
        for sb in (1.0, 3.0):
            place(full, synth_woodblock(0.05, 940.0), t0 + sb * beat, gain=0.32, pan=0.25)
    return _export_pair(
        "bgm_77_知识科普极简律动_完整版FullMix_128bpm_15s",
        "bgm_78_知识科普极简律动_铺底版Underbed_128bpm_15s",
        full, bed, dur,
    )


def build_pair_6_healing() -> list[tuple[str, float]]:
    """bgm_79 & bgm_80: Healing Morning Acoustic Piano (80 BPM, 12.0s, C major)."""
    bpm, dur = 80.0, 12.0
    beat = 60.0 / bpm
    n = int((dur + 1.5) * SR)
    full, bed = np.zeros((n, 2)), np.zeros((n, 2))
    chords = [[60, 64, 67, 71], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 64]]
    mel = [76, 74, 72, 74, 79, 76, 74, 72, 76, 74, 72, 69, 72, 74, 76, 72]
    for bar in range(5):
        t0 = bar * 4 * beat
        if t0 >= dur + 0.5:
            break
        ch = chords[bar % 4]
        pad = synth_shimmer_pad(ch[:3], 4.2 * beat)
        place(full, pad, t0, gain=0.26)
        place(bed, pad, t0, gain=0.42)
        cello = synth_bowed_string(ch[0] - 12, 3.9 * beat)
        place(full, cello, t0, gain=0.30, pan=-0.16)
        place(bed, cello, t0, gain=0.34, pan=-0.12)
        for i, m in enumerate(ch):
            g = synth_acoustic_guitar(m, 1.8)
            place(full, g, t0 + i * 0.5 * beat, gain=0.32, pan=-0.28 + 0.18 * i)
            place(bed, g, t0 + i * 1.0 * beat, gain=0.22, pan=-0.22 + 0.15 * i)
            p = synth_cinema_piano(mel[(bar * 4 + i) % len(mel)], 1.4 * beat)
            place(full, p, t0 + i * beat, gain=0.46, pan=0.14)
    return _export_pair(
        "bgm_79_自然治愈清晨钢琴_完整版FullMix_80bpm_12s",
        "bgm_80_自然治愈清晨钢琴_铺底版Underbed_80bpm_12s",
        full, bed, dur,
    )


def verify(expected: list[tuple[str, float]]) -> None:
    errors: list[str] = []
    for stem, exp_dur in expected:
        for ext in (".wav", ".mp3"):
            p = BGM_DIR / f"{stem}{ext}"
            if not p.exists() or p.stat().st_size < 10_000:
                errors.append(f"Missing/small: {p.name}")
                continue
            info = json.loads(subprocess.run(
                [FFPROBE_BIN, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(p)],
                capture_output=True, text=True, check=True,
            ).stdout)
            dur = float(info["format"]["duration"])
            if abs(dur - exp_dur) > 0.35:
                errors.append(f"Duration mismatch {p.name}: {dur:.2f}s != {exp_dur:.2f}s")
            if ext == ".wav":
                with wave.open(str(p), "rb") as wf:
                    if wf.getnchannels() != 2 or wf.getframerate() != 48000:
                        errors.append(f"Format mismatch {p.name}")
                    s = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
                    rms = float(np.sqrt(np.mean(s * s)))
                    if not np.isfinite(rms) or rms <= 0.03:
                        errors.append(f"Low RMS {p.name}: {rms:.5f}")
                    else:
                        print(f"[PASS] {p.name} ({dur:.2f}s, 48kHz stereo, RMS={rms:.4f}) + MP3 OK")
    total_wav = len(list(BGM_DIR.glob("bgm_*.wav")))
    total_mp3 = len(list(BGM_DIR.glob("bgm_*.mp3")))
    if total_wav != 80 or total_mp3 != 80:
        errors.append(f"Expected 80 WAV + 80 MP3 total, found {total_wav} WAV + {total_mp3} MP3")
    if errors:
        raise RuntimeError("BGM verify failed:\n" + "\n".join(errors))
    print(f"[VERIFIED] 12/12 new BGMs (bgm_69..80) passed; totals = {total_wav} WAV + {total_mp3} MP3")


def main() -> None:
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    expected: list[tuple[str, float]] = []
    for builder in (
        build_pair_1_xianxia,
        build_pair_2_cyber,
        build_pair_3_luxury,
        build_pair_4_suspense,
        build_pair_5_editorial,
        build_pair_6_healing,
    ):
        expected.extend(builder())
    verify(expected)


if __name__ == "__main__":
    main()
