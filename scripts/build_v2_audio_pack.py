#!/usr/bin/env python3
"""Synthesize V2 strictly non-vocal universal audio: 6 instrumental BGMs, 8 natural ambience beds (10s), and 12 SFX."""

from __future__ import annotations

import math
import sys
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
    wav_to_mp3,
)

BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"
AMB_DIR = ROOT / "02_audio_音频素材" / "ambience_自然环境底噪"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"


def synth_bamboo_flute(midi: float, dur: float, seed: int = 1) -> np.ndarray:
    """Breathy Chinese Xiao / bamboo flute tone with gentle vibrato."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f0 = midi_to_hz(midi)
    vib = 1.0 + 0.006 * np.sin(2.0 * math.pi * 4.8 * t) * np.clip(t / 0.4, 0.0, 1.0)
    ph = 2.0 * math.pi * np.cumsum(f0 * vib) / SR
    tone = 0.72 * np.sin(ph) + 0.20 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    # Soft breath noise bandpassed around fundamental
    b, a = signal.butter(2, [max(180.0, f0 * 0.7) / (SR / 2), min(7500.0, f0 * 3.5) / (SR / 2)], btype="band")
    breath = signal.lfilter(b, a, rng.standard_normal(n)) * 0.14
    env = np.clip(t / 0.18, 0.0, 1.0) ** 1.3 * np.clip((dur - t) / 0.22, 0.0, 1.0)
    return (tone + breath) * env * 0.45


def synth_epic_brass(midis: list[float], dur: float) -> np.ndarray:
    """Rich cinematic brass/horn swell."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros((n, 2), dtype=np.float64)
    env = (np.clip(t / 0.35, 0.0, 1.0) ** 1.4) * np.clip((dur - t) / 0.25, 0.0, 1.0)
    for idx, m in enumerate(midis):
        f = midi_to_hz(m)
        for det, pan in [(-0.003, -0.45), (0.003, 0.45)]:
            ph = 2.0 * math.pi * f * (1.0 + det) * t
            s = sum((0.7 / (k ** 0.85)) * np.sin(k * ph) for k in range(1, 9))
            lg = math.sqrt(0.5 * (1.0 - pan))
            rg = math.sqrt(0.5 * (1.0 + pan))
            out[:, 0] += s * lg
            out[:, 1] += s * rg
    b, a = signal.butter(2, 1950.0 / (SR / 2), btype="low")
    out[:, 0] = signal.lfilter(b, a, out[:, 0]) * env / max(len(midis) * 2.0, 1.0)
    out[:, 1] = signal.lfilter(b, a, out[:, 1]) * env / max(len(midis) * 2.0, 1.0)
    return out


# ==================== 6 NEW INSTRUMENTAL BGM TRACKS ====================


def build_v2_bgms() -> None:
    # BGM 05: Ambient Nature Healing Piano (76 BPM, 18s)
    bpm, dur = 76.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    prog = [
        ([50, 57, 62, 66], [74, 73, 69, 66]),  # Dmaj7
        ([47, 54, 59, 62], [71, 69, 66, 62]),  # Bm7
        ([43, 50, 55, 59], [71, 74, 73, 69]),  # Gmaj7
        ([45, 52, 57, 61], [73, 69, 66, 64]),  # A
    ]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur:
            break
        ch, mel = prog[bar % 4]
        place(buf, synth_warm_pad(ch, min(4 * beat + 0.6, dur - t0)), t0, gain=0.40)
        for i, n_m in enumerate(ch):
            if t0 + i * 0.25 * beat < dur:
                place(buf, synth_fm_epiano(n_m, 2.8, 0.72), t0 + i * 0.25 * beat, gain=0.62, pan=-0.3 + 0.2 * i)
        for i, mn in enumerate(mel):
            mt = t0 + (0.5 + i * 0.9) * beat
            if mt < dur - 0.3:
                place(buf, synth_fm_epiano(mn, 1.8, 0.64), mt, gain=0.52, pan=0.28 if i % 2 else -0.28)
    out = add_stereo_reverb(buf, wet=0.45, decay_s=2.1)
    p = BGM_DIR / "bgm_05_空灵自然治愈钢琴环境曲_76bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 06: Epic Aerial Cinematic Strings & Taiko Drums (110 BPM, 16s)
    bpm, dur = 110.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    prog = [
        ([45, 52, 57, 60], 33, [69, 72, 76, 72]),  # Am
        ([41, 48, 53, 57], 29, [69, 65, 69, 72]),  # F
        ([48, 55, 60, 64], 36, [72, 76, 79, 76]),  # C
        ([43, 50, 55, 59], 31, [74, 71, 67, 71]),  # G
    ]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur:
            break
        ch, root, ost = prog[bar % 4]
        place(buf, synth_warm_pad(ch, min(4 * beat + 0.4, dur - t0)), t0, gain=0.48)
        place(buf, synth_epic_brass(ch[:3], min(3.8 * beat, dur - t0)), t0, gain=0.45 + 0.03 * bar)
        # Epic taiko / cinematic drum hits
        for hb, g_hit in [(0.0, 0.95), (1.5, 0.72), (2.5, 0.80), (3.25, 0.55), (3.75, 0.65)]:
            if t0 + hb * beat < dur:
                place(buf, synth_kick(0.55, 115.0, 36.0), t0 + hb * beat, gain=g_hit)
        # Driving 8th string ostinato
        for e in range(8):
            st = t0 + e * 0.5 * beat
            if st < dur - 0.1:
                place(buf, synth_karplus_pluck(ost[e % 4], 0.55, 0.992, seed=200 + bar * 8 + e), st, gain=0.42, pan=-0.35 if e % 2 else 0.35)
                place(buf, synth_saw_bass(root, 0.45 * beat, 360.0), st, gain=0.46)
    out = add_stereo_reverb(buf, wet=0.38, decay_s=1.8)
    p = BGM_DIR / "bgm_06_宏大史诗航拍弦乐战鼓_110bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 07: Cozy Lo-Fi Cafe Rhodes Groove (84 BPM, 16s)
    bpm, dur = 84.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    prog = [
        ([50, 53, 57, 60, 64], 38),  # Dm9
        ([43, 53, 55, 59, 64], 31),  # G13
        ([48, 52, 55, 59, 62], 36),  # Cmaj9
        ([45, 52, 55, 59, 60], 33),  # Am9
    ]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur:
            break
        ch, root = prog[bar % 4]
        for idx, n_m in enumerate(ch):
            place(buf, synth_fm_epiano(n_m, 3.2, 0.72), t0 + idx * 0.035, gain=0.58, pan=-0.3 + 0.14 * idx)
        place(buf, synth_saw_bass(root, 2.2 * beat, 260.0), t0, gain=0.50)
        place(buf, synth_saw_bass(root, 1.5 * beat, 240.0), t0 + 2.5 * beat, gain=0.44)
        # Laid-back swung boom-bap beat
        for kb in [0.0, 2.35]:
            if t0 + kb * beat < dur:
                place(buf, synth_kick(0.32, 105.0, 48.0), t0 + kb * beat, gain=0.68)
        for sb in [1.0, 3.0]:
            if t0 + sb * beat < dur:
                place(buf, synth_snare_clap(0.16, seed=410 + bar * 3 + int(sb)), t0 + sb * beat, gain=0.44)
        for h_i in range(8):
            swing = 0.04 * beat if h_i % 2 == 1 else 0.0
            st = t0 + h_i * 0.5 * beat + swing
            if st < dur:
                place(buf, synth_hihat(0.05, False, seed=450 + bar * 8 + h_i), st, gain=0.16, pan=0.22)
    # Subtle warm vinyl crackle texture
    rng = np.random.default_rng(707)
    crackle = (rng.random(buf.shape[0]) > 0.9985).astype(np.float64) * rng.uniform(-0.14, 0.14, buf.shape[0])
    buf[:, 0] += crackle
    buf[:, 1] += np.roll(crackle, 90)
    # Warm lo-fi lowpass rolloff at 5.2 kHz
    b_lp, a_lp = signal.butter(2, 5200.0 / (SR / 2), btype="low")
    buf[:, 0] = signal.lfilter(b_lp, a_lp, buf[:, 0])
    buf[:, 1] = signal.lfilter(b_lp, a_lp, buf[:, 1])
    out = add_stereo_reverb(buf, wet=0.28, decay_s=1.1)
    p = BGM_DIR / "bgm_07_轻松慵懒咖啡馆LoFi律动_84bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 08: Cyberpunk Dark Synthwave Drive (132 BPM, 16s)
    bpm, dur = 132.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    roots = [38, 38, 34, 36]  # D, D, Bb, C
    arps = [[62, 65, 69, 74], [62, 65, 69, 72], [58, 62, 65, 70], [60, 64, 67, 72]]
    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur:
            break
        r = roots[bar % 4]
        arp = arps[bar % 4]
        for b_i in range(4):
            bt = t0 + b_i * beat
            if bt < dur:
                place(buf, synth_kick(0.30, 155.0, 44.0), bt, gain=0.88)
                if b_i in (1, 3):
                    place(buf, synth_snare_clap(0.24, seed=820 + bar * 4 + b_i), bt, gain=0.74)
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            if st < dur - 0.05:
                place(buf, synth_saw_bass(r + (12 if s16 % 4 == 2 else 0), 0.22 * beat, 920.0), st, gain=0.52)
                note = arp[s16 % 4] + (12 if (s16 // 8) % 2 else 0)
                place(buf, synth_fm_epiano(note, 0.24, 0.8), st, gain=0.45, pan=-0.6 if s16 % 2 == 0 else 0.6)
    out = add_stereo_reverb(buf, wet=0.25, decay_s=0.9)
    p = BGM_DIR / "bgm_08_赛博暗夜合成器电音驱动_132bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 09: Guofeng Serene Bamboo Flute & Mountain Harp (72 BPM, 18s)
    bpm, dur = 72.0, 18.0
    beat = 60.0 / bpm
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    # D pentatonic (D, E, F#, A, B)
    chords = [[50, 57, 62], [47, 54, 59], [43, 50, 55], [45, 52, 57]]
    flute_lines = [
        [(0.0, 74, 1.5), (1.5, 76, 0.7), (2.25, 78, 1.5)],
        [(0.0, 81, 1.2), (1.25, 78, 1.0), (2.5, 74, 1.3)],
        [(0.0, 71, 1.5), (1.5, 74, 1.0), (2.5, 76, 1.4)],
        [(0.0, 74, 1.8), (2.0, 69, 1.8)],
    ]
    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur:
            break
        ch = chords[bar % 4]
        place(buf, synth_warm_pad(ch, min(4 * beat + 0.5, dur - t0)), t0, gain=0.34)
        # Gentle flowing guzheng arpeggio
        arp_notes = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24, ch[2] + 12, ch[1] + 12]
        for idx, an in enumerate(arp_notes):
            nt = t0 + idx * (4 * beat / 6.0)
            if nt < dur - 0.1:
                place(buf, synth_karplus_pluck(an, 1.6, 0.996, seed=910 + bar * 8 + idx), nt, gain=0.52, pan=-0.35 + 0.14 * idx)
        # Bamboo Xiao flute melody
        for off, fn, fdur in flute_lines[bar % 4]:
            ft = t0 + off * beat
            if ft < dur - 0.3:
                place(buf, synth_bamboo_flute(fn, min(fdur * beat, dur - ft), seed=950 + bar * 4 + int(off)), ft, gain=0.72, pan=0.12)
    out = add_stereo_reverb(buf, wet=0.46, decay_s=2.0)
    p = BGM_DIR / "bgm_09_古风悠远竹箫空山意境_72bpm_18s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3(p.with_suffix(".wav"), p.with_suffix(".mp3"))

    # BGM 10: Bright Upbeat Lifestyle Pluck & Groove (118 BPM, 16s)
    bpm, dur = 118.0, 16.0
    beat = 60.0 / bpm
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    prog = [
        ([60, 64, 67], 48, [72, 76, 79, 76]),  # C
        ([55, 59, 62], 43, [74, 71, 67, 71]),  # G
        ([57, 60, 64], 45, [72, 76, 72, 69]),  # Am
        ([53, 57, 60], 41, [69, 72, 74, 72]),  # F
    ]
    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur:
            break
        ch, root, mel = prog[bar % 4]
        for s in [0.0, 0.75, 1.5, 2.0, 2.75, 3.5]:
            st = t0 + s * beat
            if st < dur - 0.1:
                for k, cn in enumerate(ch):
                    place(buf, synth_karplus_pluck(cn, 0.45, 0.992, seed=1010 + bar * 20 + int(s * 4) + k), st + k * 0.014, gain=0.40, pan=-0.2 + 0.2 * k)
        for idx, mn in enumerate(mel):
            mt = t0 + idx * beat + 0.25 * beat
            if mt < dur - 0.1:
                place(buf, synth_fm_epiano(mn, 0.55, 0.75), mt, gain=0.45, pan=0.25 if idx % 2 else -0.25)
        place(buf, synth_saw_bass(root, 1.8 * beat, 340.0), t0, gain=0.46)
        place(buf, synth_saw_bass(root, 1.8 * beat, 340.0), t0 + 2.0 * beat, gain=0.42)
        for b_i in range(4):
            bt = t0 + b_i * beat
            if bt < dur:
                if b_i in (0, 2):
                    place(buf, synth_kick(0.22, 120.0, 54.0), bt, gain=0.60)
                else:
                    place(buf, synth_snare_clap(0.14, seed=1050 + bar * 4 + b_i), bt, gain=0.45)
        for h_i in range(8):
            st = t0 + h_i * 0.5 * beat
            if st < dur:
                place(buf, synth_hihat(0.035, False, seed=1080 + bar * 8 + h_i), st, gain=0.18, pan=-0.3 if h_i % 2 else 0.3)
    out = add_stereo_reverb(buf, wet=0.22, decay_s=0.85)
    p = BGM_DIR / "bgm_10_轻快生活综艺拨弦律动_118bpm_16s"
    save_stereo_wav(p.with_suffix(".wav"), out)
    wav_to_mp3(p.with_suffix(".wav"), p.with_suffix(".mp3"))
    print("[OK] Generated 6 new instrumental BGM tracks (bgm_05..bgm_10, WAV + MP3).")


# ==================== 8 SEAMLESS 10s NATURAL AMBIENCE FOLEY BEDS ====================


def build_nature_ambience() -> None:
    dur = 10.0
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(2027)

    # 1. Forest Birds & Gentle Wind Leaves
    b_wind, a_wind = signal.butter(2, [180 / (SR / 2), 1400 / (SR / 2)], btype="band")
    sway = 0.55 + 0.45 * np.sin(2 * math.pi * 0.18 * t) * np.cos(2 * math.pi * 0.07 * t)
    wl = signal.lfilter(b_wind, a_wind, rng.standard_normal(n)) * sway * 0.25
    wr = signal.lfilter(b_wind, a_wind, rng.standard_normal(n)) * (1.1 - 0.4 * sway) * 0.25
    buf = np.stack([wl, wr], axis=-1)
    # Procedural melodic bird chirps across stereo field
    for ts in [0.6, 1.3, 2.5, 3.8, 4.9, 6.2, 7.1, 8.4, 9.1]:
        cn = int(0.18 * SR)
        ct = np.arange(cn) / SR
        f_base = rng.uniform(2400, 3800)
        f_mod = f_base + rng.uniform(500, 1200) * np.sin(2 * math.pi * rng.uniform(14, 24) * ct) * np.exp(-ct * 6)
        chirp = np.sin(2 * math.pi * np.cumsum(f_mod) / SR) * np.sin(math.pi * ct / 0.18) ** 1.4
        place(buf, chirp, ts, gain=0.42, pan=float(rng.uniform(-0.75, 0.75)))
        if rng.random() > 0.35:
            place(buf, chirp * 0.8, ts + 0.21, gain=0.35, pan=float(rng.uniform(-0.75, 0.75)))
    save_stereo_wav(AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav", add_stereo_reverb(buf, wet=0.32, decay_s=1.2), target_db=-6.0)

    # 2. Gentle Rain Ambience
    b_r1, a_r1 = signal.butter(2, [450 / (SR / 2), 6800 / (SR / 2)], btype="band")
    rl = signal.lfilter(b_r1, a_r1, rng.standard_normal(n)) * 0.35
    rr = signal.lfilter(b_r1, a_r1, rng.standard_normal(n)) * 0.35
    # Distinct close window droplets
    buf = np.stack([rl, rr], axis=-1)
    for _ in range(95):
        dt = float(rng.uniform(0.05, dur - 0.15))
        dn = int(0.03 * SR)
        tt = np.arange(dn) / SR
        df = rng.uniform(900, 2400) * (1.0 + 0.55 * tt / 0.03)
        drop = np.sin(2 * math.pi * np.cumsum(df) / SR) * np.exp(-tt * 140)
        place(buf, drop, dt, gain=float(rng.uniform(0.12, 0.32)), pan=float(rng.uniform(-0.8, 0.8)))
    save_stereo_wav(AMB_DIR / "amb_02_温柔细雨淅沥环境音_10s.wav", buf, target_db=-6.0)

    # 3. Ocean Waves Crashing on Shore
    b_oc, a_oc = signal.butter(2, 1800 / (SR / 2), btype="low")
    b_fm, a_fm = signal.butter(2, [1200 / (SR / 2), 5500 / (SR / 2)], btype="band")
    wave_env = (0.30 + 0.70 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.20 * t - 0.8)) ** 2.2)
    foam_env = (0.5 + 0.5 * np.sin(2 * math.pi * 0.20 * t - 0.2)) ** 3.5
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    ol = signal.lfilter(b_oc, a_oc, nl) * wave_env + signal.lfilter(b_fm, a_fm, nl) * foam_env * 0.32
    or_ = signal.lfilter(b_oc, a_oc, nr) * np.roll(wave_env, 12000) + signal.lfilter(b_fm, a_fm, nr) * np.roll(foam_env, 12000) * 0.32
    save_stereo_wav(AMB_DIR / "amb_03_海岸浪花拍岸循环_10s.wav", np.stack([ol, or_], axis=-1), target_db=-5.0)

    # 4. Campfire / Fireplace Crackling
    b_rum, a_rum = signal.butter(2, 180 / (SR / 2), btype="low")
    fl = signal.lfilter(b_rum, a_rum, rng.standard_normal(n)) * 0.45
    fr = signal.lfilter(b_rum, a_rum, rng.standard_normal(n)) * 0.45
    buf = np.stack([fl, fr], axis=-1)
    b_cr, a_cr = signal.butter(2, [2200 / (SR / 2), 8500 / (SR / 2)], btype="band")
    for _ in range(130):
        ts = float(rng.uniform(0.02, dur - 0.08))
        cn = int(0.025 * SR)
        ct = np.arange(cn) / SR
        pop = signal.lfilter(b_cr, a_cr, rng.standard_normal(cn)) * np.exp(-ct * 180)
        place(buf, pop, ts, gain=float(rng.uniform(0.25, 0.95)), pan=float(rng.uniform(-0.7, 0.7)))
    save_stereo_wav(AMB_DIR / "amb_04_篝火壁炉柴火噼啪_10s.wav", buf, target_db=-5.0)

    # 5. Thunderstorm & Rolling Distant Thunder
    b_hr, a_hr = signal.butter(2, [350 / (SR / 2), 6500 / (SR / 2)], btype="band")
    buf = np.stack([signal.lfilter(b_hr, a_hr, rng.standard_normal(n)) * 0.34, signal.lfilter(b_hr, a_hr, rng.standard_normal(n)) * 0.34], axis=-1)
    b_th, a_th = signal.butter(3, 140 / (SR / 2), btype="low")
    for ts in (1.4, 5.8):
        tn = int(3.8 * SR)
        tt = np.arange(tn) / SR
        rum = signal.lfilter(b_th, a_th, rng.standard_normal(tn)) * (1 - np.exp(-tt * 8)) * np.exp(-tt * 0.75) * (0.7 + 0.3 * np.sin(2 * math.pi * 2.1 * tt))
        place(buf, np.stack([rum, np.roll(rum, 1400)], axis=-1), ts, gain=2.6)
    save_stereo_wav(AMB_DIR / "amb_05_雷雨交加远处闷雷_10s.wav", add_stereo_reverb(buf, wet=0.35, decay_s=1.8), target_db=-4.0)

    # 6. High Alpine Canyon Howling Wind
    b_w1, a_w1 = signal.butter(3, [260 / (SR / 2), 540 / (SR / 2)], btype="band")
    b_w2, a_w2 = signal.butter(3, [520 / (SR / 2), 980 / (SR / 2)], btype="band")
    gust1 = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.16 * t)) ** 1.8)
    gust2 = (0.25 + 0.75 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.23 * t + 1.5)) ** 2.4)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    wl = signal.lfilter(b_w1, a_w1, nl) * gust1 + signal.lfilter(b_w2, a_w2, nl) * gust2 * 0.6
    wr = signal.lfilter(b_w1, a_w1, nr) * gust1 + signal.lfilter(b_w2, a_w2, nr) * np.roll(gust2, 8000) * 0.6
    save_stereo_wav(AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav", np.stack([wl, wr], axis=-1), target_db=-5.0)

    # 7. Babbling Mountain Brook / Stream
    b_st, a_st = signal.butter(2, [400 / (SR / 2), 5800 / (SR / 2)], btype="band")
    mod_l = 0.65 + 0.35 * np.sin(2 * math.pi * 1.4 * t) * np.cos(2 * math.pi * 0.6 * t)
    mod_r = 0.65 + 0.35 * np.cos(2 * math.pi * 1.2 * t) * np.sin(2 * math.pi * 0.7 * t)
    sl = signal.lfilter(b_st, a_st, rng.standard_normal(n)) * mod_l * 0.45
    sr_ = signal.lfilter(b_st, a_st, rng.standard_normal(n)) * mod_r * 0.45
    buf = np.stack([sl, sr_], axis=-1)
    for _ in range(70):
        ts = float(rng.uniform(0.05, dur - 0.12))
        bn = int(0.05 * SR)
        bt = np.arange(bn) / SR
        bf = rng.uniform(550, 1400) + 600 * (bt / 0.05)
        bub = np.sin(2 * math.pi * np.cumsum(bf) / SR) * np.sin(math.pi * bt / 0.05)
        place(buf, bub, ts, gain=float(rng.uniform(0.08, 0.22)), pan=float(rng.uniform(-0.6, 0.6)))
    save_stereo_wav(AMB_DIR / "amb_07_山涧溪流潺潺流水_10s.wav", buf, target_db=-6.0)

    # 8. Summer Night Crickets in Quiet Field
    b_ng, a_ng = signal.butter(2, 320 / (SR / 2), btype="low")
    buf = np.stack([signal.lfilter(b_ng, a_ng, rng.standard_normal(n)) * 0.14, signal.lfilter(b_ng, a_ng, rng.standard_normal(n)) * 0.14], axis=-1)
    for c_idx, (f_c, rate, pan) in enumerate([(4250.0, 2.6, -0.55), (4520.0, 3.1, 0.50), (3980.0, 2.2, 0.10)]):
        trill = (np.sin(2 * math.pi * 28.0 * t) > 0).astype(np.float64)
        pulse = (np.sin(2 * math.pi * rate * t + c_idx) > 0.35).astype(np.float64)
        # Smooth gate
        b_s, a_s = signal.butter(2, 45.0 / (SR / 2), btype="low")
        env = signal.lfilter(b_s, a_s, trill * pulse)
        crick = np.sin(2 * math.pi * f_c * t) * env * 0.22
        place(buf, crick, 0.0, gain=1.0, pan=pan)
    save_stereo_wav(AMB_DIR / "amb_08_夏夜虫鸣静谧田野_10s.wav", add_stereo_reverb(buf, wet=0.25, decay_s=0.9), target_db=-6.0)
    print("[OK] Generated 8 seamless 10s natural ambience foley beds (amb_01..amb_08).")


# ==================== 12 NEW UNIVERSAL EDITING & FOLEY SFX ====================


def build_v2_sfx() -> None:
    rng = np.random.default_rng(3030)

    # 11. Soft Air Swoosh (0.8s)
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    b, a = signal.butter(2, [280 / (SR / 2), 1600 / (SR / 2)], btype="band")
    s = signal.lfilter(b, a, rng.standard_normal(n)) * (np.sin(math.pi * t / 0.8) ** 2.0)
    pan = np.linspace(-0.7, 0.7, n)
    save_stereo_wav(SFX_DIR / "sfx_11_柔顺低频空气滑过_SoftAirSwoosh.wav", np.stack([s * np.sqrt(0.5 * (1 - pan)), s * np.sqrt(0.5 * (1 + pan))], axis=-1))

    # 12. Sword Unsheathe Metallic Ring (1.2s)
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    scrape_b, scrape_a = signal.butter(2, [2800 / (SR / 2), 9000 / (SR / 2)], btype="band")
    scrape = signal.lfilter(scrape_b, scrape_a, rng.standard_normal(n)) * np.exp(-((t - 0.14) / 0.09) ** 2) * 0.85
    ring = sum(
        (0.55 / (i + 1)) * np.sin(2 * math.pi * f * t) * np.exp(-t * (2.4 + i * 0.9))
        for i, f in enumerate([2180.0, 3410.0, 5190.0, 6820.0])
    ) * (t >= 0.06)
    save_stereo_wav(SFX_DIR / "sfx_12_凌厉刀剑出鞘金属鸣响_SwordUnsheathe.wav", add_stereo_reverb(np.stack([scrape + ring, scrape * 0.9 + ring], axis=-1), wet=0.30, decay_s=1.0))

    # 13. Cave Water Drop Echo (1.5s)
    n = int(1.5 * SR)
    t = np.arange(n) / SR
    dn = int(0.08 * SR)
    dt = np.arange(dn) / SR
    df = 580.0 * (2.0 ** (dt / 0.045))
    drop = np.sin(2 * math.pi * np.cumsum(df) / SR) * np.sin(math.pi * dt / 0.08)
    buf = np.zeros((n, 2))
    place(buf, drop, 0.04, gain=1.0, pan=0.0)
    save_stereo_wav(SFX_DIR / "sfx_13_清澈水滴落入空谷回响_WaterDropEcho.wav", add_stereo_reverb(buf, wet=0.55, decay_s=1.4))

    # 14. Glass Shatter Impact (1.3s)
    n = int(1.3 * SR)
    buf = np.zeros((n, 2))
    b_g, a_g = signal.butter(2, [2600 / (SR / 2), 11000 / (SR / 2)], btype="band")
    burst = signal.lfilter(b_g, a_g, rng.standard_normal(int(0.25 * SR))) * np.exp(-np.arange(int(0.25 * SR)) / SR * 18)
    place(buf, burst, 0.02, gain=1.1)
    for _ in range(38):
        ts = float(rng.uniform(0.03, 0.85))
        sn = int(0.12 * SR)
        st = np.arange(sn) / SR
        f = rng.uniform(3200, 9600)
        shard = (np.sin(2 * math.pi * f * st) + 0.5 * np.sin(2 * math.pi * f * 1.47 * st)) * np.exp(-st * rng.uniform(28, 65))
        place(buf, shard, ts, gain=float(rng.uniform(0.15, 0.45)), pan=float(rng.uniform(-0.85, 0.85)))
    save_stereo_wav(SFX_DIR / "sfx_14_玻璃清脆碎裂冲击_GlassShatter.wav", add_stereo_reverb(buf, wet=0.25, decay_s=0.8))

    # 15. Vintage Film Projector Clicking (2.0s)
    n = int(2.0 * SR)
    buf = np.zeros((n, 2))
    b_p, a_p = signal.butter(2, [900 / (SR / 2), 4500 / (SR / 2)], btype="band")
    t_cur = 0.0
    while t_cur < 1.95:
        cn = int(0.02 * SR)
        ct = np.arange(cn) / SR
        clk = signal.lfilter(b_p, a_p, rng.standard_normal(cn)) * np.exp(-ct * 220)
        place(buf, clk, t_cur, gain=0.75, pan=float(rng.uniform(-0.15, 0.15)))
        t_cur += 1.0 / 24.0
    # Soft motor hum
    tt = np.arange(n) / SR
    hum = (np.sin(2 * math.pi * 120 * tt) * 0.08 + np.sin(2 * math.pi * 240 * tt) * 0.04)
    buf[:, 0] += hum
    buf[:, 1] += hum
    save_stereo_wav(SFX_DIR / "sfx_15_胶片放映机齿轮转动_FilmProjector_2s.wav", buf)

    # 16. Suspense Clock Ticking (3.0s)
    n = int(3.0 * SR)
    buf = np.zeros((n, 2))
    b_tk, a_tk = signal.butter(2, [1800 / (SR / 2), 7200 / (SR / 2)], btype="band")
    for k in range(6):
        ts = k * 0.5 + 0.02
        cn = int(0.045 * SR)
        ct = np.arange(cn) / SR
        f_body = 1650.0 if k % 2 == 0 else 1380.0
        tk = signal.lfilter(b_tk, a_tk, rng.standard_normal(cn)) * np.exp(-ct * 150) + np.sin(2 * math.pi * f_body * ct) * np.exp(-ct * 95) * 0.5
        place(buf, tk, ts, gain=0.9, pan=-0.18 if k % 2 == 0 else 0.18)
    save_stereo_wav(SFX_DIR / "sfx_16_倒计时钟表秒针滴答_ClockTicking_3s.wav", add_stereo_reverb(buf, wet=0.22, decay_s=0.6))

    # 17. Xianxia / Magic Shimmer Wind Chimes (2.0s)
    n = int(2.0 * SR)
    buf = np.zeros((n, 2))
    notes = [74, 78, 81, 86, 88, 90, 93, 98]
    for idx, nm in enumerate(notes):
        ts = 0.04 + idx * 0.065
        cn = int(1.2 * SR)
        ct = np.arange(cn) / SR
        f = midi_to_hz(nm)
        chime = (np.sin(2 * math.pi * f * ct) + 0.35 * np.sin(2 * math.pi * f * 2.0 * ct)) * np.exp(-ct * 3.8)
        place(buf, chime, ts, gain=0.52, pan=-0.6 + idx * 0.17)
    save_stereo_wav(SFX_DIR / "sfx_17_仙侠法术灵力绽放风铃_MagicShimmer.wav", add_stereo_reverb(buf, wet=0.45, decay_s=1.4))

    # 18. Sci-Fi Hologram HUD Open (1.0s)
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    f1 = 220.0 + 1320.0 * (1.0 - np.exp(-t * 7.0))
    f2 = 330.0 + 1980.0 * (1.0 - np.exp(-t * 6.5))
    hud = (np.sin(2 * math.pi * np.cumsum(f1) / SR) * 0.6 + np.sin(2 * math.pi * np.cumsum(f2) / SR) * 0.35)
    env = (1.0 - np.exp(-t * 90)) * np.exp(-t * 4.2)
    pulse = 0.78 + 0.22 * np.sin(2 * math.pi * 42 * t)
    save_stereo_wav(SFX_DIR / "sfx_18_科幻全息界面展开启动_SciFiHudOpen.wav", add_stereo_reverb(np.stack([hud * env * pulse, hud * env], axis=-1), wet=0.28, decay_s=0.8))

    # 19. Anvil Titan Metallic Slam (2.0s)
    n = int(2.0 * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * math.pi * (92 * np.exp(-t * 6) + 34) * t) * np.exp(-t * 2.0)
    metal = sum(np.sin(2 * math.pi * f * t + 3.2 * np.exp(-t * 7) * np.sin(2 * math.pi * f * 1.41 * t)) * np.exp(-t * (2.6 + i)) for i, f in enumerate([390.0, 742.0, 1285.0])) * 0.45
    save_stereo_wav(SFX_DIR / "sfx_19_重锤金属巨响定音_AnvilTitanHit.wav", add_stereo_reverb(np.stack([sub + metal, sub + metal * 0.93], axis=-1), wet=0.42, decay_s=1.6))

    # 20. Tape Rewind / Vinyl Stop (1.1s)
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    # Pitch down bend (vinyl brake)
    f = 420.0 * np.maximum(0.08, 1.0 - (t / 0.95) ** 1.6)
    ph = 2 * math.pi * np.cumsum(f) / SR
    sig = (0.55 * np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * np.clip((1.0 - t) / 0.15, 0.0, 1.0)
    save_stereo_wav(SFX_DIR / "sfx_20_磁带倒带急停变调_TapeRewindStop.wav", np.stack([sig, sig], axis=-1))

    # 21. Coin Sparkle Reward (1.2s)
    n = int(1.2 * SR)
    buf = np.zeros((n, 2))
    for i, (ts, f1, f2) in enumerate([(0.02, 1975.5, 2637.0), (0.14, 2349.3, 3136.0), (0.28, 2637.0, 3520.0)]):
        cn = int(0.7 * SR)
        ct = np.arange(cn) / SR
        c = (np.sin(2 * math.pi * f1 * ct) + 0.5 * np.sin(2 * math.pi * f2 * ct)) * np.exp(-ct * 6.5)
        place(buf, c, ts, gain=0.65, pan=-0.35 + i * 0.35)
    save_stereo_wav(SFX_DIR / "sfx_21_金币奖励清脆散落_CoinSparkle.wav", add_stereo_reverb(buf, wet=0.25, decay_s=0.8))

    # 22. Deep Ocean Sonar Ping (2.2s)
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    ping = np.sin(2 * math.pi * 1180.0 * t) * (1 - np.exp(-t * 220)) * np.exp(-t * 2.4)
    ping += 0.25 * np.sin(2 * math.pi * 1180.0 * np.maximum(t - 0.55, 0.0)) * (t >= 0.55) * np.exp(-np.maximum(t - 0.55, 0.0) * 2.4)
    save_stereo_wav(SFX_DIR / "sfx_22_深潜低频声呐脉冲回波_SonarPing.wav", add_stereo_reverb(np.stack([ping, ping * 0.92], axis=-1), wet=0.52, decay_s=1.8))
    print("[OK] Generated 12 new universal SFX WAV files (sfx_11..sfx_22).")


def main() -> None:
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    AMB_DIR.mkdir(parents=True, exist_ok=True)
    SFX_DIR.mkdir(parents=True, exist_ok=True)

    build_v2_bgms()
    build_nature_ambience()
    build_v2_sfx()


if __name__ == "__main__":
    main()
