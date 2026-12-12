#!/usr/bin/env python3
"""Synthesize original royalty-free BGM tracks, 10 high-frequency SFX, and 4 Chinese VO hooks."""

from __future__ import annotations

import math
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from scipy import signal

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"
VO_DIR = ROOT / "02_audio_音频素材" / "vo_配音钩子模板"

SR = 48000
EDGE_TTS = "/Users/sbraveyoung/.local/bin/edge-tts"


def midi_to_hz(note: float) -> float:
    return 440.0 * (2.0 ** ((note - 69.0) / 12.0))


def save_stereo_wav(path: Path, stereo: np.ndarray, target_db: float = -1.5) -> None:
    arr = np.asarray(stereo, dtype=np.float64)
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=-1)
    # Remove tiny DC offset
    arr = arr - np.mean(arr, axis=0, keepdims=True)
    # Gentle fade-in / fade-out (5ms) to eliminate clicks
    fade_n = min(int(0.005 * SR), arr.shape[0] // 4)
    if fade_n > 1:
        ramp = np.linspace(0.0, 1.0, fade_n)[:, None]
        arr[:fade_n] *= ramp
        arr[-fade_n:] *= ramp[::-1]
    # Soft analog-style saturation limiter + peak normalization
    peak = float(np.max(np.abs(arr)))
    if peak > 1e-8:
        arr = np.tanh(arr / max(peak, 1.0) * 1.15)
        peak2 = float(np.max(np.abs(arr)))
        target_lin = 10.0 ** (target_db / 20.0)
        arr = arr * (target_lin / max(peak2, 1e-8))
    pcm = np.clip(arr * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def wav_to_mp3(wav_path: Path, mp3_path: Path) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(wav_path),
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            "-ar",
            str(SR),
            str(mp3_path),
        ],
        check=True,
    )


def add_stereo_reverb(stereo: np.ndarray, wet: float = 0.28, decay_s: float = 1.2) -> np.ndarray:
    """Fast algorithmic stereo convolution reverb using exponentially decaying diffused noise IR."""
    ir_len = int(decay_s * SR)
    rng = np.random.default_rng(42)
    t = np.arange(ir_len, dtype=np.float64) / SR
    env = np.exp(-t * (5.2 / max(decay_s, 0.1)))
    # Pre-delay 18ms
    pre = int(0.018 * SR)
    ir_l = rng.standard_normal(ir_len) * env
    ir_r = rng.standard_normal(ir_len) * env
    ir_l[:pre] = 0.0
    ir_r[:pre] = 0.0
    # Warm lowpass damping on reverb tail
    b, a = signal.butter(2, 4200.0 / (SR / 2), btype="low")
    ir_l = signal.lfilter(b, a, ir_l)
    ir_r = signal.lfilter(b, a, ir_r)
    ir_l /= np.sqrt(np.sum(ir_l * ir_l) + 1e-12)
    ir_r /= np.sqrt(np.sum(ir_r * ir_r) + 1e-12)

    out_l = signal.fftconvolve(stereo[:, 0], ir_l, mode="full")[: stereo.shape[0]]
    out_r = signal.fftconvolve(stereo[:, 1], ir_r, mode="full")[: stereo.shape[0]]
    rev = np.stack([out_l, out_r], axis=-1)
    return stereo * (1.0 - wet * 0.45) + rev * wet


def place(buf: np.ndarray, sig: np.ndarray, start_s: float, gain: float = 1.0, pan: float = 0.0) -> None:
    idx = int(round(start_s * SR))
    if idx >= buf.shape[0]:
        return
    if sig.ndim == 1:
        lg = math.sqrt(max(0.0, 0.5 * (1.0 - pan))) * gain
        rg = math.sqrt(max(0.0, 0.5 * (1.0 + pan))) * gain
        n = min(sig.shape[0], buf.shape[0] - idx)
        if n > 0:
            buf[idx : idx + n, 0] += sig[:n] * lg
            buf[idx : idx + n, 1] += sig[:n] * rg
    else:
        n = min(sig.shape[0], buf.shape[0] - idx)
        if n > 0:
            buf[idx : idx + n] += sig[:n] * gain


def synth_kick(dur: float = 0.45, f0: float = 135.0, f1: float = 42.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    freq = f1 + (f0 - f1) * np.exp(-t * 28.0)
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-t * 7.5)
    click = np.sin(2.0 * math.pi * 1600.0 * t) * np.exp(-t * 140.0) * 0.25
    return np.tanh((body + click) * 1.4)


def synth_hihat(dur: float = 0.09, open_hat: bool = False, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = rng.standard_normal(n)
    b, a = signal.butter(3, 6800.0 / (SR / 2), btype="high")
    filt = signal.lfilter(b, a, noise)
    decay = 14.0 if open_hat else 46.0
    return filt * np.exp(-t * decay) * 0.45


def synth_snare_clap(dur: float = 0.24, seed: int = 7) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = rng.standard_normal(n)
    b, a = signal.butter(2, [1100.0 / (SR / 2), 6200.0 / (SR / 2)], btype="band")
    clap_env = (
        np.exp(-t * 22.0)
        + 0.65 * np.exp(-np.maximum(t - 0.011, 0.0) * 32.0) * (t >= 0.011)
        + 0.45 * np.exp(-np.maximum(t - 0.022, 0.0) * 38.0) * (t >= 0.022)
    )
    snap = signal.lfilter(b, a, noise) * clap_env * 0.55
    tone = np.sin(2.0 * math.pi * (190.0 * np.exp(-t * 14.0)) * t) * np.exp(-t * 24.0) * 0.4
    return snap + tone


def synth_fm_epiano(midi: float, dur: float, vel: float = 0.8) -> np.ndarray:
    """Warm Rhodes-like FM electric piano voice."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    mod_idx = 2.6 * np.exp(-t * 4.2) + 0.25 * np.exp(-t * 1.1)
    mod = np.sin(2.0 * math.pi * (f * 2.0) * t)
    tine = np.sin(2.0 * math.pi * (f * 7.0) * t) * np.exp(-t * 26.0) * 0.12
    car = np.sin(2.0 * math.pi * f * t + mod_idx * mod) + 0.22 * np.sin(4.0 * math.pi * f * t)
    env = (1.0 - np.exp(-t * 160.0)) * np.exp(-t * (1.8 / max(dur, 0.5)))
    # Smooth release tail
    rel = np.minimum(1.0, (dur - t) / 0.08)
    return (car + tine) * env * np.clip(rel, 0.0, 1.0) * vel * 0.35


def synth_warm_pad(midis: list[float], dur: float) -> np.ndarray:
    """Lush detuned stereo string pad."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros((n, 2), dtype=np.float64)
    attack = np.clip(t / min(0.75, dur * 0.3), 0.0, 1.0)
    release = np.clip((dur - t) / min(0.75, dur * 0.3), 0.0, 1.0)
    env = (attack ** 1.4) * (release ** 1.4)
    lfo = 0.0025 * np.sin(2.0 * math.pi * 0.35 * t)
    for idx, m in enumerate(midis):
        f = midi_to_hz(m)
        for det, pan in [(-0.0045, -0.55), (0.0, 0.0), (0.0045, 0.55)]:
            ff = f * (1.0 + det + lfo * (1 if idx % 2 == 0 else -1))
            ph = 2.0 * math.pi * np.cumsum(ff) / SR
            wave_v = (
                0.55 * np.sin(ph)
                + 0.28 * np.sin(2 * ph)
                + 0.12 * np.sin(3 * ph)
                + 0.06 * np.sin(4 * ph)
            )
            lg = math.sqrt(0.5 * (1.0 - pan))
            rg = math.sqrt(0.5 * (1.0 + pan))
            out[:, 0] += wave_v * lg
            out[:, 1] += wave_v * rg
    b, a = signal.butter(2, 2200.0 / (SR / 2), btype="low")
    out[:, 0] = signal.lfilter(b, a, out[:, 0]) * env / max(len(midis) * 2.4, 1.0)
    out[:, 1] = signal.lfilter(b, a, out[:, 1]) * env / max(len(midis) * 2.4, 1.0)
    return out


def synth_karplus_pluck(midi: float, dur: float, brightness: float = 0.996, seed: int = 11) -> np.ndarray:
    """Physical-modeling plucked string (Guzheng / Pipa pentatonic character)."""
    rng = np.random.default_rng(seed)
    f = midi_to_hz(midi)
    period = max(2, int(round(SR / f)))
    n = int(dur * SR)
    buf = rng.uniform(-1.0, 1.0, period)
    # Initial gentle shaping
    buf = buf - np.mean(buf)
    out = np.zeros(n, dtype=np.float64)
    ptr = 0
    for i in range(n):
        nxt = (ptr + 1) % period
        val = buf[ptr]
        out[i] = val
        buf[ptr] = brightness * 0.5 * (val + buf[nxt])
        ptr = nxt
    t = np.arange(n, dtype=np.float64) / SR
    fade = np.clip((dur - t) / 0.06, 0.0, 1.0)
    return out * fade * 0.55


def synth_saw_bass(midi: float, dur: float, cutoff_hz: float = 550.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    # Band-limited additive saw + sub sine
    ph = 2.0 * math.pi * f * t
    sig = 0.65 * np.sin(ph)
    for k in range(2, 10):
        sig += (0.55 / k) * np.sin(k * ph)
    b, a = signal.butter(3, min(cutoff_hz, SR * 0.4) / (SR / 2), btype="low")
    sig = signal.lfilter(b, a, sig)
    env = (1.0 - np.exp(-t * 90.0)) * np.exp(-t * 1.4) * np.clip((dur - t) / 0.03, 0.0, 1.0)
    return sig * env * 0.6


def build_bgm_01_suspense() -> None:
    """120 BPM, 16s dark suspense thriller heartbeat + ticking + rising strings."""
    bpm = 120.0
    beat = 60.0 / bpm
    dur = 16.0
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)

    chords = [
        [48, 55, 60, 63],  # Cm
        [44, 51, 56, 60],  # Ab
        [41, 48, 53, 56],  # Fm
        [43, 50, 55, 59],  # G
    ]
    roots = [36, 32, 29, 31]

    for bar in range(8):
        t0 = bar * 4 * beat
        c = chords[bar % 4]
        r = roots[bar % 4]
        # Growing suspense pad
        pad = synth_warm_pad(c, 4 * beat + 0.3)
        gain_grow = 0.42 + 0.05 * bar
        place(buf, pad, t0, gain=gain_grow)

        # Heartbeat double-thump every 2 beats
        for hb in (0, 2):
            bt = t0 + hb * beat
            place(buf, synth_kick(0.32, 92.0, 34.0), bt, gain=0.72)
            place(buf, synth_kick(0.24, 78.0, 30.0), bt + 0.19, gain=0.48)

        # Pulsing dark sub-bass 8th notes
        for eighth in range(8):
            st = t0 + eighth * (beat / 2)
            cutoff = 280.0 + 40.0 * bar + (140.0 if eighth % 2 == 0 else 0.0)
            place(buf, synth_saw_bass(r, beat * 0.48, cutoff_hz=cutoff), st, gain=0.45)

        # Tense clockwork 16th hi-hats from bar 2 onward
        if bar >= 2:
            for s16 in range(16):
                st = t0 + s16 * (beat / 4)
                accent = 0.38 if s16 % 4 == 0 else (0.22 if s16 % 2 == 0 else 0.12)
                pan = -0.35 if s16 % 2 == 0 else 0.35
                place(buf, synth_hihat(0.045, False, seed=bar * 20 + s16), st, gain=accent, pan=pan)

        # Sparse high piano suspense motif
        motif = [72, 75, 74, 79] if bar % 2 == 0 else [75, 72, 71, 67]
        for idx, note in enumerate(motif):
            nt = t0 + idx * beat + (0.5 * beat if bar >= 4 else 0.0)
            if nt < dur - 0.3:
                place(buf, synth_fm_epiano(note, 0.9, 0.7), nt, gain=0.55, pan=(-0.3 if idx % 2 == 0 else 0.3))

    out = add_stereo_reverb(buf, wet=0.34, decay_s=1.5)
    wav_p = BGM_DIR / "bgm_01_短剧悬疑反转心跳_120bpm_16s.wav"
    mp3_p = BGM_DIR / "bgm_01_短剧悬疑反转心跳_120bpm_16s.mp3"
    save_stereo_wav(wav_p, out)
    wav_to_mp3(wav_p, mp3_p)


def build_bgm_02_warm_story() -> None:
    """90 BPM, 16s warm WeChat Video Channels editorial electric piano & strings."""
    bpm = 90.0
    beat = 60.0 / bpm
    dur = 16.0
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)

    prog = [
        ([53, 57, 60, 64], 41, [69, 67, 64, 65]),  # Fmaj7
        ([50, 53, 57, 60], 38, [65, 64, 60, 62]),  # Dm7
        ([46, 53, 57, 62], 34, [69, 65, 62, 60]),  # Bbmaj7
        ([48, 55, 58, 62], 36, [67, 64, 62, 60]),  # C9
    ]

    for bar in range(6):
        t0 = bar * 4 * beat
        if t0 >= dur:
            break
        chord, bass_m, mel = prog[bar % 4]
        place(buf, synth_warm_pad(chord, min(4 * beat + 0.4, dur - t0)), t0, gain=0.42)
        # Warm electric piano arpeggiated chord
        for idx, note in enumerate(chord):
            place(buf, synth_fm_epiano(note, 2.2, 0.78), t0 + idx * 0.08, gain=0.65, pan=-0.25 + 0.16 * idx)
        # Gentle second chord restrike on beat 2.5
        for idx, note in enumerate(chord):
            place(buf, synth_fm_epiano(note, 1.4, 0.55), t0 + 2.5 * beat + idx * 0.04, gain=0.45, pan=0.2 - 0.12 * idx)
        # Smooth lyrical melody
        for idx, mnote in enumerate(mel):
            mt = t0 + idx * beat + 0.5 * beat
            if mt < dur - 0.2:
                place(buf, synth_fm_epiano(mnote, 1.0, 0.72), mt, gain=0.58, pan=0.18 if idx % 2 == 0 else -0.18)
        # Soft warm bass + mellow pulse kick
        place(buf, synth_saw_bass(bass_m, 2.0 * beat, cutoff_hz=320.0), t0, gain=0.48)
        place(buf, synth_saw_bass(bass_m, 1.8 * beat, cutoff_hz=300.0), t0 + 2.0 * beat, gain=0.42)
        place(buf, synth_kick(0.28, 95.0, 46.0), t0, gain=0.35)
        place(buf, synth_kick(0.25, 90.0, 45.0), t0 + 2.5 * beat, gain=0.28)
        for q in range(8):
            place(buf, synth_hihat(0.04, False, seed=100 + bar * 8 + q), t0 + q * 0.5 * beat, gain=0.12, pan=0.25)

    out = add_stereo_reverb(buf, wet=0.36, decay_s=1.7)
    wav_p = BGM_DIR / "bgm_02_视频号温暖叙事电钢弦乐_90bpm_16s.wav"
    mp3_p = BGM_DIR / "bgm_02_视频号温暖叙事电钢弦乐_90bpm_16s.mp3"
    save_stereo_wav(wav_p, out)
    wav_to_mp3(wav_p, mp3_p)


def build_bgm_03_guofeng_beat() -> None:
    """128 BPM, 15s Guofeng pentatonic plucked guzheng + punchy modern Douyin beat."""
    bpm = 128.0
    beat = 60.0 / bpm
    dur = 15.0
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)

    # A minor pentatonic melody (A, C, D, E, G)
    phrases = [
        [69, 72, 74, 76, 79, 76, 74, 72],
        [69, 67, 69, 72, 74, 72, 69, 64],
        [76, 79, 81, 79, 76, 74, 72, 74],
        [72, 69, 67, 69, 72, 76, 74, 69],
    ]
    bass_notes = [33, 29, 31, 33]  # A1, F1, G1, A1
    pads = [
        [57, 60, 64],
        [53, 57, 60],
        [55, 59, 62],
        [57, 60, 64],
    ]

    for bar in range(8):
        t0 = bar * 4 * beat
        if t0 >= dur:
            break
        place(buf, synth_warm_pad(pads[bar % 4], min(4 * beat + 0.2, dur - t0)), t0, gain=0.34)
        # 808 kick + clap pattern
        for kb in [0.0, 1.5, 2.5]:
            if t0 + kb * beat < dur:
                place(buf, synth_kick(0.45, 145.0, 44.0), t0 + kb * beat, gain=0.82)
        for cb in [1.0, 3.0]:
            if t0 + cb * beat < dur:
                place(buf, synth_snare_clap(0.22, seed=bar * 10 + int(cb)), t0 + cb * beat, gain=0.65)
        for s in range(8):
            st = t0 + s * 0.5 * beat
            if st < dur:
                place(buf, synth_hihat(0.06, s == 7, seed=300 + bar * 8 + s), st, gain=0.24, pan=-0.3 if s % 2 == 0 else 0.3)

        # Deep 808 bass glide feel
        place(buf, synth_saw_bass(bass_notes[bar % 4], 1.9 * beat, cutoff_hz=420.0), t0, gain=0.58)
        place(buf, synth_saw_bass(bass_notes[bar % 4], 1.8 * beat, cutoff_hz=380.0), t0 + 2.0 * beat, gain=0.52)

        # Karplus-Strong pentatonic plucked melody
        mel = phrases[bar % 4]
        for idx, note in enumerate(mel):
            nt = t0 + idx * 0.5 * beat
            if nt < dur - 0.1:
                pluck = synth_karplus_pluck(note, 0.85, brightness=0.995, seed=500 + bar * 10 + idx)
                place(buf, pluck, nt, gain=0.72, pan=-0.28 + 0.08 * idx)
                # Octave grace shimmer on downbeat
                if idx == 0:
                    grace = synth_karplus_pluck(note + 12, 0.7, brightness=0.994, seed=900 + bar)
                    place(buf, grace, nt + 0.03, gain=0.32, pan=0.45)

    out = add_stereo_reverb(buf, wet=0.25, decay_s=1.1)
    wav_p = BGM_DIR / "bgm_03_抖音国风电音卡点_128bpm_15s.wav"
    mp3_p = BGM_DIR / "bgm_03_抖音国风电音卡点_128bpm_15s.mp3"
    save_stereo_wav(wav_p, out)
    wav_to_mp3(wav_p, mp3_p)


def build_bgm_04_tech_pulse() -> None:
    """124 BPM, 16s sleek commercial / AI tech synthwave pulse."""
    bpm = 124.0
    beat = 60.0 / bpm
    dur = 16.0
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)

    chords = [
        ([52, 59, 64, 67], 40, [64, 67, 71, 76]),  # Em7
        ([48, 55, 60, 64], 36, [60, 64, 67, 72]),  # Cmaj7
        ([55, 62, 67, 71], 43, [67, 71, 74, 79]),  # Gmaj7
        ([50, 57, 62, 66], 38, [62, 66, 69, 74]),  # D
    ]

    for bar in range(9):
        t0 = bar * 4 * beat
        if t0 >= dur:
            break
        chord, bass_m, arp = chords[bar % 4]
        place(buf, synth_warm_pad(chord, min(4 * beat + 0.2, dur - t0)), t0, gain=0.30)
        # Four-on-the-floor clean tech kick + crisp claps on 2 & 4
        for b_idx in range(4):
            bt = t0 + b_idx * beat
            if bt < dur:
                place(buf, synth_kick(0.32, 130.0, 48.0), bt, gain=0.78)
                if b_idx in (1, 3):
                    place(buf, synth_snare_clap(0.18, seed=700 + bar * 4 + b_idx), bt, gain=0.58)
        # Driving sidechained 8th bass
        for e in range(8):
            st = t0 + e * 0.5 * beat
            if st < dur:
                duck = 0.45 if e % 2 == 0 else 0.72
                place(buf, synth_saw_bass(bass_m, 0.45 * beat, cutoff_hz=680.0), st, gain=duck * 0.65)
        # Ping-pong 16th arpeggio
        for s16 in range(16):
            st = t0 + s16 * 0.25 * beat
            if st < dur - 0.08:
                note = arp[s16 % 4] + (12 if (s16 // 4) % 2 == 1 else 0)
                pan = -0.55 if s16 % 2 == 0 else 0.55
                place(buf, synth_fm_epiano(note, 0.34, 0.75), st, gain=0.48, pan=pan)
                place(buf, synth_hihat(0.035, False, seed=800 + bar * 16 + s16), st, gain=0.14 if s16 % 2 else 0.08, pan=-pan * 0.6)

    out = add_stereo_reverb(buf, wet=0.26, decay_s=1.0)
    wav_p = BGM_DIR / "bgm_04_科技商业快节奏律动_124bpm_16s.wav"
    mp3_p = BGM_DIR / "bgm_04_科技商业快节奏律动_124bpm_16s.mp3"
    save_stereo_wav(wav_p, out)
    wav_to_mp3(wav_p, mp3_p)


def build_sfx_pack() -> None:
    rng = np.random.default_rng(2026)

    # 1. Cinematic Boom (2.2s)
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = 30.0 + 95.0 * np.exp(-t * 9.0)
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    sub = np.sin(ph) * np.exp(-t * 1.8)
    punch = np.tanh(np.sin(2.0 * math.pi * 160.0 * t) * 2.5) * np.exp(-t * 28.0) * 0.65
    rumble_b, rumble_a = signal.butter(2, 260.0 / (SR / 2), btype="low")
    rumble = signal.lfilter(rumble_b, rumble_a, rng.standard_normal(n)) * np.exp(-t * 2.2) * 0.45
    boom = np.stack([sub + punch + rumble, sub + punch + rumble * 0.92], axis=-1)
    save_stereo_wav(SFX_DIR / "sfx_01_重低音卡点冲击_CinematicBoom.wav", add_stereo_reverb(boom, wet=0.35, decay_s=1.4))

    # 2. Fast Whoosh (0.9s)
    dur = 0.9
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = rng.standard_normal(n)
    # Time-varying bandpass sweep via multi-band crossfade
    env = np.sin(math.pi * t / dur) ** 1.6
    b1, a1 = signal.butter(2, [220 / (SR / 2), 950 / (SR / 2)], btype="band")
    b2, a2 = signal.butter(2, [900 / (SR / 2), 3800 / (SR / 2)], btype="band")
    b3, a3 = signal.butter(2, [2600 / (SR / 2), 7500 / (SR / 2)], btype="band")
    n1 = signal.lfilter(b1, a1, noise)
    n2 = signal.lfilter(b2, a2, noise)
    n3 = signal.lfilter(b3, a3, noise)
    w_mid = np.exp(-((t - 0.45) / 0.16) ** 2)
    w_hi = np.exp(-((t - 0.50) / 0.10) ** 2)
    whoosh_mono = (n1 * 0.8 + n2 * w_mid * 1.6 + n3 * w_hi * 1.1) * env
    # Left-to-right stereo pan sweep
    pan = np.linspace(-0.85, 0.85, n)
    whoosh = np.stack([whoosh_mono * np.sqrt(0.5 * (1 - pan)), whoosh_mono * np.sqrt(0.5 * (1 + pan))], axis=-1)
    save_stereo_wav(SFX_DIR / "sfx_02_快速挥动转场_FastWhoosh.wav", whoosh)

    # 3. Tension Riser (3.0s)
    dur = 3.0
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    p = t / dur
    env = (p ** 1.9) * np.clip((dur - t) / 0.03, 0.0, 1.0)
    f_l = 70.0 * (2.0 ** (3.6 * p))
    f_r = 71.5 * (2.0 ** (3.62 * p))
    ph_l = 2.0 * math.pi * np.cumsum(f_l) / SR
    ph_r = 2.0 * math.pi * np.cumsum(f_r) / SR
    saw_l = sum((1.0 / k) * np.sin(k * ph_l) for k in range(1, 7))
    saw_r = sum((1.0 / k) * np.sin(k * ph_r) for k in range(1, 7))
    hb, ha = signal.butter(2, 1800.0 / (SR / 2), btype="high")
    hiss = signal.lfilter(hb, ha, rng.standard_normal(n)) * (p ** 2.6) * 0.45
    riser = np.stack([(saw_l * 0.55 + hiss) * env, (saw_r * 0.55 - hiss * 0.85) * env], axis=-1)
    save_stereo_wav(SFX_DIR / "sfx_03_悬疑情绪拉升_TensionRiser_3s.wav", add_stereo_reverb(riser, wet=0.25, decay_s=0.9))

    # 4. Drama Hit (1.8s)
    dur = 1.8
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    hit_low = np.sin(2.0 * math.pi * (85.0 * np.exp(-t * 4.0) + 38.0) * t) * np.exp(-t * 2.6)
    # Metallic dissonant FM clang
    fm1 = np.sin(2.0 * math.pi * 290.0 * t + 4.5 * np.exp(-t * 5.0) * np.sin(2.0 * math.pi * 417.0 * t)) * np.exp(-t * 3.2)
    fm2 = np.sin(2.0 * math.pi * 518.0 * t + 3.2 * np.exp(-t * 6.0) * np.sin(2.0 * math.pi * 733.0 * t)) * np.exp(-t * 4.0)
    dhit = np.stack([hit_low + 0.55 * fm1 + 0.35 * fm2, hit_low + 0.48 * fm1 + 0.42 * fm2], axis=-1)
    save_stereo_wav(SFX_DIR / "sfx_04_反转震惊重音_DramaHit.wav", add_stereo_reverb(dhit, wet=0.38, decay_s=1.4))

    # 5. Pop Bubble (0.35s)
    dur = 0.35
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = 340.0 + 780.0 * (1.0 - np.exp(-t * 38.0))
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    pop = np.sin(ph) * (1.0 - np.exp(-t * 320.0)) * np.exp(-t * 24.0)
    save_stereo_wav(SFX_DIR / "sfx_05_清脆气泡弹窗_PopBubble.wav", np.stack([pop, pop], axis=-1))

    # 6. Bright Ding (1.4s)
    dur = 1.4
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    # Double harmonic chime (E6 -> B6)
    def bell(t_arr: np.ndarray, f0: float) -> np.ndarray:
        mask = t_arr >= 0
        tt = np.maximum(t_arr, 0.0)
        s = (
            1.0 * np.sin(2 * math.pi * f0 * tt) * np.exp(-tt * 3.8)
            + 0.45 * np.sin(2 * math.pi * f0 * 2.0 * tt) * np.exp(-tt * 6.5)
            + 0.22 * np.sin(2 * math.pi * f0 * 3.01 * tt) * np.exp(-tt * 10.0)
        )
        return s * mask

    ding_l = bell(t, 1318.5) + 0.85 * bell(t - 0.11, 1975.5)
    ding_r = 0.9 * bell(t, 1318.5) + 1.0 * bell(t - 0.11, 1975.5)
    save_stereo_wav(SFX_DIR / "sfx_06_综艺叮咚提示_BrightDing.wav", add_stereo_reverb(np.stack([ding_l, ding_r], axis=-1), wet=0.25, decay_s=0.9))

    # 7. Glitch Zap (0.7s)
    dur = 0.7
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    step_f = np.repeat(rng.choice([180, 420, 860, 1450, 2600, 3900], size=28), n // 28 + 1)[:n]
    ph = 2.0 * math.pi * np.cumsum(step_f) / SR
    zap = np.sign(np.sin(ph)) * 0.45 + rng.standard_normal(n) * 0.25
    # Bitcrush & stutter gate
    zap = np.round(zap * 6.0) / 6.0
    gate = (np.sin(2.0 * math.pi * 29.0 * t) > -0.25).astype(np.float64)
    env = np.sin(math.pi * t / dur) ** 0.5
    save_stereo_wav(SFX_DIR / "sfx_07_数字故障电流_GlitchZap.wav", np.stack([zap * gate * env, np.roll(zap, 180) * gate * env], axis=-1))

    # 8. Camera Shutter + Flash Whine (0.8s)
    dur = 0.8
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    c1 = rng.standard_normal(n) * np.exp(-((t - 0.04) / 0.008) ** 2)
    c2 = rng.standard_normal(n) * np.exp(-((t - 0.13) / 0.011) ** 2) * 0.85
    cb, ca = signal.butter(2, [900 / (SR / 2), 6500 / (SR / 2)], btype="band")
    clicks = signal.lfilter(cb, ca, c1 + c2) * 1.6
    # Subtle flash recharge whine
    whine_f = 2200.0 + 3800.0 * np.clip((t - 0.15) / 0.6, 0.0, 1.0)
    whine = np.sin(2.0 * math.pi * np.cumsum(whine_f) / SR) * np.clip((t - 0.15) / 0.05, 0.0, 1.0) * np.exp(-np.maximum(t - 0.15, 0.0) * 5.0) * 0.08
    save_stereo_wav(SFX_DIR / "sfx_08_相机快门闪光_CameraShutter.wav", np.stack([clicks + whine, clicks * 0.94 + whine], axis=-1))

    # 9. Typewriter Tick Sequence (2.0s)
    dur = 2.0
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    times = [0.05, 0.14, 0.22, 0.31, 0.42, 0.51, 0.60, 0.72, 0.80, 0.88, 0.98, 1.08, 1.19, 1.28, 1.38, 1.49, 1.62]
    kb, ka = signal.butter(2, [1600 / (SR / 2), 7800 / (SR / 2)], btype="band")
    for idx, ts in enumerate(times):
        kn = int(0.05 * SR)
        kt = np.arange(kn, dtype=np.float64) / SR
        tick = signal.lfilter(kb, ka, rng.standard_normal(kn)) * np.exp(-kt * 110.0)
        thock = np.sin(2.0 * math.pi * (280.0 + (idx % 3) * 35.0) * kt) * np.exp(-kt * 95.0) * 0.35
        place(buf, tick + thock, ts, gain=0.85, pan=rng.uniform(-0.25, 0.25))
    # Final carriage return soft ding
    rn = int(0.28 * SR)
    rt = np.arange(rn, dtype=np.float64) / SR
    cding = np.sin(2.0 * math.pi * 2450.0 * rt) * np.exp(-rt * 11.0) * 0.35
    place(buf, cding, 1.70, gain=0.7)
    save_stereo_wav(SFX_DIR / "sfx_09_键盘打字字幕音_TypewriterTick_2s.wav", buf)

    # 10. Heartbeat Tension (4.0s, accelerating)
    dur = 4.0
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    t_cur = 0.08
    interval = 0.92
    while t_cur < dur - 0.35:
        place(buf, synth_kick(0.28, 86.0, 32.0), t_cur, gain=0.92)
        place(buf, synth_kick(0.22, 74.0, 28.0), t_cur + 0.18, gain=0.62)
        t_cur += interval
        interval = max(0.46, interval * 0.87)
    save_stereo_wav(SFX_DIR / "sfx_10_心跳加速悬念_HeartbeatTension_4s.wav", add_stereo_reverb(buf, wet=0.22, decay_s=0.7))


def synthesize_vo(text: str, voice: str, fallback_say_voice: str, out_mp3: Path, rate: str = "+5%") -> None:
    try:
        subprocess.run(
            [
                EDGE_TTS,
                "--voice",
                voice,
                "--rate",
                rate,
                "--text",
                text,
                "--write-media",
                str(out_mp3),
            ],
            check=True,
            timeout=25,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if out_mp3.exists() and out_mp3.stat().st_size > 2000:
            print(f"[OK] edge-tts -> {out_mp3.name} ({voice})")
            return
    except Exception as exc:
        print(f"[WARN] edge-tts failed for {out_mp3.name} ({exc}); falling back to macOS say ({fallback_say_voice}).")

    with tempfile.NamedTemporaryFile(suffix=".aiff", delete=False) as tf:
        aiff_path = Path(tf.name)
    try:
        subprocess.run(["say", "-v", fallback_say_voice, "-o", str(aiff_path), text], check=True, timeout=25)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(aiff_path),
                "-c:a",
                "libmp3lame",
                "-b:a",
                "192k",
                "-ar",
                str(SR),
                str(out_mp3),
            ],
            check=True,
        )
        print(f"[OK] say fallback -> {out_mp3.name} ({fallback_say_voice})")
    finally:
        if aiff_path.exists():
            aiff_path.unlink()


def build_vo_hooks() -> None:
    items = [
        (
            "三年前他们把我赶出家门，三年后，全城首富跪在门外求我回去。",
            "zh-CN-YunjianNeural",
            "Reed (中文（中国大陆）)",
            VO_DIR / "vo_01_短剧开场黄金3秒钩子_男低音.mp3",
            "+6%",
        ),
        (
            "千万别眨眼，接下来这三十秒，藏着整部剧最可怕的真相。",
            "zh-CN-XiaoxiaoNeural",
            "Tingting",
            VO_DIR / "vo_02_悬疑短剧旁白引子_女声.mp3",
            "+5%",
        ),
        (
            "真正拉开人与人差距的，往往不是努力程度，而是你看懂底层逻辑的速度。",
            "zh-CN-YunyangNeural",
            "Eddy (中文（中国大陆）)",
            VO_DIR / "vo_03_视频号深度中视频开场_沉稳男声.mp3",
            "+2%",
        ),
        (
            "觉得有用记得点赞收藏，关注我，下期带你解锁更多干货！",
            "zh-CN-XiaoyiNeural",
            "Sandy (中文（中国大陆）)",
            VO_DIR / "vo_04_短视频结尾互动引导_活力女声.mp3",
            "+8%",
        ),
    ]
    for text, voice, fb, path, rate in items:
        synthesize_vo(text, voice, fb, path, rate=rate)


def main() -> None:
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    VO_DIR.mkdir(parents=True, exist_ok=True)

    build_bgm_01_suspense()
    build_bgm_02_warm_story()
    build_bgm_03_guofeng_beat()
    build_bgm_04_tech_pulse()
    print("[OK] Generated 4 original stereo BGM tracks (WAV + MP3).")

    build_sfx_pack()
    print("[OK] Generated 10 broadcast-ready 48kHz stereo SFX WAV files.")

    build_vo_hooks()
    print("[OK] Generated 4 Chinese voiceover hook MP3 files.")


if __name__ == "__main__":
    main()
