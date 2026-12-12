#!/usr/bin/env python3
"""V10 Deliverable 3b: Generate 10 seamless 10.0s 48kHz stereo scene ambience WAVs (amb_61..amb_70).
Reaches 70 total ambience WAVs in 02_audio_音频素材/ambience_自然环境底噪/.
Strictly ZERO human voices/speech. Never touches amb_01..amb_60.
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

from build_audio_pack import SR, add_stereo_reverb, place, save_stereo_wav
from build_v3_audio_3d_luts import butter_band, butter_high, butter_low, make_loop_crossfade

AMB_DIR = ROOT / "02_audio_音频素材" / "ambience_自然环境底噪"
DUR = 10.0
BUF_DUR = 12.2


def _pink_stereo(n: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = np.zeros((n, 2), dtype=np.float64)
    b, a = signal.butter(1, 0.04, btype="low")
    for ch in range(2):
        w = rng.standard_normal(n)
        pink = signal.lfilter(b, a, w) + 0.18 * w
        out[:, ch] = pink / (np.std(pink) + 1e-9)
    return out


def _filt_stereo(x: np.ndarray, ba: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    b, a = ba
    return np.stack([signal.lfilter(b, a, x[:, 0]), signal.lfilter(b, a, x[:, 1])], axis=-1)


def _finalize(name: str, buf: np.ndarray, target_db: float = -3.0, wet: float = 0.25) -> str:
    rev = add_stereo_reverb(buf, wet=wet, decay_s=1.4) if wet > 0 else buf
    loop = make_loop_crossfade(rev, DUR, xfade_s=1.6)
    save_stereo_wav(AMB_DIR / f"{name}.wav", loop, target_db=target_db)
    return name


def build_amb_61() -> str:
    """Volcanic lava geothermal rumble & viscous magma pops."""
    n = int(BUF_DUR * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(6101)
    p = _pink_stereo(n, 6102)
    rumble = _filt_stereo(p, butter_low(160.0, 2)) * (0.75 + 0.25 * np.sin(2 * math.pi * 0.17 * t)[:, None])
    hiss = _filt_stereo(p, butter_band(350.0, 1400.0, 2)) * 0.22
    buf = rumble + hiss
    for i in range(42):
        ts = float(rng.uniform(0.2, BUF_DUR - 0.6))
        d = float(rng.uniform(0.08, 0.24))
        tt = np.arange(int(d * SR)) / SR
        f0 = float(rng.uniform(65.0, 150.0))
        pop = np.sin(2 * math.pi * (f0 * (1.0 + 1.8 * tt / d)) * tt) * np.exp(-tt * 14.0)
        place(buf, pop, ts, gain=float(rng.uniform(0.25, 0.55)), pan=float(rng.uniform(-0.7, 0.7)))
    return _finalize("amb_61_火山熔岩地热低吼气泡_10s", buf, target_db=-2.8, wet=0.22)


def build_amb_62() -> str:
    """Heavy monsoon rain pattering on dense bamboo leaves."""
    n = int(BUF_DUR * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(6201)
    w = rng.standard_normal((n, 2))
    sheet = _filt_stereo(w, butter_band(700.0, 5600.0, 2)) * (0.52 + 0.14 * np.sin(2 * math.pi * 0.24 * t)[:, None])
    low_wash = _filt_stereo(w, butter_band(180.0, 620.0, 2)) * 0.35
    buf = sheet + low_wash
    for i in range(180):
        ts = float(rng.uniform(0.05, BUF_DUR - 0.2))
        tt = np.arange(int(0.045 * SR)) / SR
        f = float(rng.uniform(900.0, 3200.0))
        drop = (np.sin(2 * math.pi * f * tt) + 0.5 * rng.standard_normal(len(tt))) * np.exp(-tt * 95.0)
        place(buf, drop, ts, gain=float(rng.uniform(0.12, 0.34)), pan=float(rng.uniform(-0.85, 0.85)))
    return _finalize("amb_62_竹林大雨急骤叶面击打_10s", buf, target_db=-2.6, wet=0.20)


def build_amb_63() -> str:
    """Glacier crevasse sub-ice resonance & crystalline wind."""
    n = int(BUF_DUR * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(6301)
    p = _pink_stereo(n, 6302)
    wind_l = _filt_stereo(p, butter_band(240.0, 950.0, 2)) * (0.50 + 0.30 * np.sin(2 * math.pi * 0.16 * t)[:, None])
    deep = _filt_stereo(p, butter_low(110.0, 2)) * 0.65
    shimmer = np.stack([
        np.sin(2 * math.pi * 1760.0 * t + 1.5 * np.sin(0.4 * t)) * 0.04,
        np.sin(2 * math.pi * 1763.5 * t + 1.2 * np.sin(0.35 * t)) * 0.04,
    ], axis=-1)
    buf = wind_l + deep + shimmer
    for i in range(12):
        ts = float(rng.uniform(0.4, BUF_DUR - 1.0))
        tt = np.arange(int(0.45 * SR)) / SR
        f = float(rng.uniform(220.0, 620.0))
        creak = np.sin(2 * math.pi * f * tt * (1.0 - 0.3 * tt)) * np.exp(-tt * 7.5)
        place(buf, creak, ts, gain=float(rng.uniform(0.22, 0.45)), pan=float(rng.uniform(-0.6, 0.6)))
    return _finalize("amb_63_远古冰川裂隙冰晶回响_10s", buf, target_db=-3.2, wet=0.42)


def build_amb_64() -> str:
    """Luxury studio clean room tone & soft air-conditioning breath."""
    n = int(BUF_DUR * SR)
    t = np.arange(n) / SR
    p = _pink_stereo(n, 6401)
    air = _filt_stereo(p, butter_band(75.0, 620.0, 2)) * 0.65
    soft_hi = _filt_stereo(p, butter_band(650.0, 2200.0, 2)) * 0.16
    hum = np.stack([
        0.10 * np.sin(2 * math.pi * 60.0 * t) + 0.05 * np.sin(2 * math.pi * 120.0 * t),
        0.10 * np.sin(2 * math.pi * 60.2 * t + 0.4) + 0.05 * np.sin(2 * math.pi * 120.1 * t),
    ], axis=-1)
    buf = air + soft_hi + hum
    return _finalize("amb_64_高端摄影棚冷气空调极静底噪_10s", buf, target_db=-5.0, wet=0.08)


def build_amb_65() -> str:
    """Ancient wooden corridor midnight wind & distant iron eave bells."""
    n = int(BUF_DUR * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(6501)
    p = _pink_stereo(n, 6502)
    breeze = _filt_stereo(p, butter_band(160.0, 880.0, 2)) * (0.48 + 0.28 * np.sin(2 * math.pi * 0.21 * t)[:, None])
    buf = breeze
    bell_freqs = [1046.5, 1318.5, 1568.0, 2093.0]
    for i in range(11):
        ts = float(rng.uniform(0.3, BUF_DUR - 1.8))
        tt = np.arange(int(1.6 * SR)) / SR
        f = bell_freqs[i % len(bell_freqs)] * float(rng.uniform(0.99, 1.01))
        chime = (
            np.sin(2 * math.pi * f * tt) * np.exp(-tt * 2.2)
            + 0.45 * np.sin(2 * math.pi * (f * 2.41) * tt) * np.exp(-tt * 4.8)
        ) * (1.0 - np.exp(-tt * 220.0))
        place(buf, chime, ts, gain=float(rng.uniform(0.18, 0.34)), pan=float(rng.uniform(-0.65, 0.65)))
    return _finalize("amb_65_古木回廊深宵檐角铁马风铃_10s", buf, target_db=-3.0, wet=0.38)


def build_amb_66() -> str:
    """Heavy rain muffled against high-rise floor-to-ceiling glass + distant thunder."""
    n = int(BUF_DUR * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(6601)
    w = rng.standard_normal((n, 2))
    muffled = _filt_stereo(w, butter_band(120.0, 1450.0, 2)) * 0.58
    glass_tap = _filt_stereo(w, butter_band(1500.0, 3200.0, 2)) * 0.14
    buf = muffled + glass_tap
    for ts in (1.4, 6.2):
        tt = np.arange(int(3.6 * SR)) / SR
        th_noise = signal.lfilter(*butter_low(110.0, 2), rng.standard_normal(len(tt)))
        env = np.clip(tt / 0.35, 0.0, 1.0) * np.exp(-tt * 0.95)
        place(buf, th_noise * env, ts, gain=2.6, pan=-0.25 if ts < 4 else 0.25)
    return _finalize("amb_66_暴雨雷鸣高楼落地窗内闷响_10s", buf, target_db=-2.8, wet=0.28)


def build_amb_67() -> str:
    """Majestic cliffside waterfall roaring white mist & canyon rumble."""
    n = int(BUF_DUR * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(6701)
    w = rng.standard_normal((n, 2))
    roar = _filt_stereo(w, butter_low(420.0, 2)) * (0.78 + 0.10 * np.sin(2 * math.pi * 0.30 * t)[:, None])
    spray = _filt_stereo(w, butter_band(650.0, 5200.0, 2)) * (0.48 + 0.08 * np.cos(2 * math.pi * 0.22 * t)[:, None])
    buf = roar + spray
    return _finalize("amb_67_悬崖瀑布磅礴水雾轰鸣_10s", buf, target_db=-2.4, wet=0.22)


def build_amb_68() -> str:
    """Deserted midnight high-speed rail platform distant wind & electrical hum."""
    n = int(BUF_DUR * SR)
    t = np.arange(n) / SR
    p = _pink_stereo(n, 6801)
    wind = _filt_stereo(p, butter_band(140.0, 920.0, 2)) * (0.50 + 0.25 * np.sin(2 * math.pi * 0.19 * t)[:, None])
    grid = np.stack([
        0.16 * np.sin(2 * math.pi * 100.0 * t) + 0.08 * np.sin(2 * math.pi * 200.0 * t),
        0.16 * np.sin(2 * math.pi * 100.4 * t + 0.6) + 0.08 * np.sin(2 * math.pi * 200.2 * t),
    ], axis=-1)
    # Subtle distant train pass-by swell around t=5s
    swell = np.exp(-((t - 5.5) ** 2) / (2.0 * 1.4 ** 2))[:, None]
    passby = _filt_stereo(p, butter_band(90.0, 520.0, 2)) * swell * 0.95
    buf = wind + grid + passby
    return _finalize("amb_68_深夜无人高铁站台远风电流_10s", buf, target_db=-3.2, wet=0.32)


def build_amb_69() -> str:
    """Tropical coral shallows gentle lapping waves & surf fizz."""
    n = int(BUF_DUR * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(6901)
    w = rng.standard_normal((n, 2))
    wave_env = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * math.pi * 0.28 * t - 0.5)) ** 1.8)[:, None]
    wash = _filt_stereo(w, butter_band(220.0, 3200.0, 2)) * wave_env * 0.62
    deep = _filt_stereo(w, butter_low(220.0, 2)) * (0.50 + 0.25 * wave_env) * 0.45
    fizz = _filt_stereo(w, butter_high(2800.0, 2)) * (wave_env ** 2) * 0.14
    buf = wash + deep + fizz
    return _finalize("amb_69_热带珊瑚浅海微浪潮汐气泡_10s", buf, target_db=-2.8, wet=0.18)


def build_amb_70() -> str:
    """Ancient mechanical clocktower resonant pendulum & slow gear hum."""
    n = int(BUF_DUR * SR)
    t = np.arange(n) / SR
    p = _pink_stereo(n, 7001)
    stone_air = _filt_stereo(p, butter_band(65.0, 380.0, 2)) * 0.45
    gear = np.stack([
        0.12 * np.sin(2 * math.pi * 82.0 * t) * (0.7 + 0.3 * np.sin(2 * math.pi * 1.0 * t)),
        0.12 * np.sin(2 * math.pi * 82.4 * t) * (0.7 + 0.3 * np.cos(2 * math.pi * 1.0 * t)),
    ], axis=-1)
    buf = stone_air + gear
    for step in range(int(BUF_DUR)):
        ts = step + 0.25
        tt = np.arange(int(0.18 * SR)) / SR
        f = 720.0 if step % 2 == 0 else 560.0
        tick = (np.sin(2 * math.pi * f * tt) + 0.5 * np.sin(2 * math.pi * f * 2.15 * tt)) * np.exp(-tt * 38.0)
        place(buf, tick, ts, gain=0.68, pan=-0.18 if step % 2 == 0 else 0.18)
    return _finalize("amb_70_古老机械钟楼齿轮低沉走时_10s", buf, target_db=-3.0, wet=0.40)


def verify(names: list[str]) -> None:
    errors: list[str] = []
    for name in names:
        p = AMB_DIR / f"{name}.wav"
        if not p.exists():
            errors.append(f"Missing {p.name}")
            continue
        with wave.open(str(p), "rb") as wf:
            dur = wf.getnframes() / wf.getframerate()
            if wf.getnchannels() != 2 or wf.getframerate() != 48000 or abs(dur - 10.0) > 0.05:
                errors.append(f"Format/dur mismatch {p.name}: ch={wf.getnchannels()}, sr={wf.getframerate()}, dur={dur:.2f}")
            s = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
            rms = float(np.sqrt(np.mean(s * s)))
            if not np.isfinite(rms) or rms <= 0.03:
                errors.append(f"Low RMS {p.name}: {rms:.5f}")
            else:
                print(f"[PASS] {p.name} ({dur:.2f}s, 48kHz stereo, RMS={rms:.4f})")
    total = len(list(AMB_DIR.glob("amb_*.wav")))
    if total != 70:
        errors.append(f"Expected 70 total AMB WAVs, found {total}")
    if errors:
        raise RuntimeError("AMB verify failed:\n" + "\n".join(errors))
    print(f"[VERIFIED] 10/10 new ambiences (amb_61..70) passed; total = {total} WAVs")


def main() -> None:
    AMB_DIR.mkdir(parents=True, exist_ok=True)
    names = [fn() for fn in (
        build_amb_61, build_amb_62, build_amb_63, build_amb_64, build_amb_65,
        build_amb_66, build_amb_67, build_amb_68, build_amb_69, build_amb_70,
    )]
    verify(names)


if __name__ == "__main__":
    main()
