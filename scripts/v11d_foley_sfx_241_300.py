#!/usr/bin/env python3
"""V11d: Generate 60 everyday short-drama foley SFX (sfx_241..sfx_300.wav).
Appends into 02_audio_音频素材/sfx_高频音效/ -> 300 total SFX WAVs.
Strictly ZERO human vocals/speech/groans/laughter. Never touches sfx_01..sfx_240.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from scipy import signal

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_audio_pack import SR, add_stereo_reverb, place, save_stereo_wav
from build_v3_audio_3d_luts import butter_band, butter_high, butter_low
from v11_score_engine import _apply_filt

SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"


def _modal_hit(dur: float, modes: list[tuple[float, float, float]], noise_band: tuple[float, float] | None = None,
               noise_dec: float = 45.0, noise_g: float = 0.4, seed: int = 1) -> np.ndarray:
    n = max(16, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n, dtype=np.float64)
    for f, dc, amp in modes:
        sig += amp * np.sin(2.0 * math.pi * f * t) * np.exp(-t * dc)
    if noise_band is not None:
        rng = np.random.default_rng(seed)
        nz = _apply_filt(rng.standard_normal(n), butter_band(noise_band[0], noise_band[1], 2))
        sig += nz * np.exp(-t * noise_dec) * noise_g
    return sig * (1.0 - np.exp(-t * 900.0))


def _footsteps(dur: float, n_steps: int, surface: str, seed: int) -> np.ndarray:
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    rng = np.random.default_rng(seed)
    step_dt = (dur - 0.35) / max(n_steps, 1)
    for i in range(n_steps):
        ts = 0.08 + i * step_dt + rng.uniform(-0.015, 0.015)
        pan = -0.18 if i % 2 == 0 else 0.18
        if surface == "wood":
            heel = _modal_hit(0.24, [(95, 22, 1.0), (185, 28, 0.65), (420, 40, 0.35)], (280, 1800), 38, 0.55, seed + i)
            toe = _modal_hit(0.16, [(135, 30, 0.6), (310, 42, 0.3)], (400, 2200), 48, 0.4, seed + 50 + i)
            place(buf, heel, ts, 0.9, pan)
            place(buf, toe, ts + 0.075, 0.55, pan)
        elif surface == "stone":
            cl = _modal_hit(0.18, [(780, 55, 0.8), (1540, 72, 0.65), (260, 35, 0.5)], (900, 4800), 58, 0.65, seed + i)
            place(buf, cl, ts, 0.95, pan)
        elif surface == "gravel":
            nn = int(0.26 * SR)
            t = np.arange(nn) / SR
            grains = rng.standard_normal(nn) * (np.abs(rng.standard_normal(nn)) ** 1.3)
            crunch = _apply_filt(grains, butter_band(950, 6800, 2)) * np.sin(math.pi * np.clip(t / 0.24, 0, 1)) ** 1.2
            thud = _modal_hit(0.16, [(110, 28, 0.6)], (180, 900), 32, 0.45, seed + i)
            place(buf, crunch * 0.75, ts, 0.9, pan)
            place(buf, thud, ts, 0.55, pan)
        elif surface == "wet":
            th = _modal_hit(0.16, [(140, 32, 0.7), (520, 48, 0.4)], (450, 2600), 40, 0.5, seed + i)
            sp = _apply_filt(rng.standard_normal(int(0.24 * SR)), butter_band(1800, 8200, 2))
            sp *= np.exp(-np.arange(len(sp)) / SR * 14.0)
            place(buf, th, ts, 0.8, pan)
            place(buf, sp * 0.65, ts + 0.02, 0.85, pan)
        elif surface == "heels":
            tap = _modal_hit(0.14, [(1420, 62, 1.0), (2880, 85, 0.75), (420, 45, 0.4)], (1500, 7500), 75, 0.5, seed + i)
            place(buf, tap, ts, 0.95, pan)
        else:  # fast run wood/hall
            th = _modal_hit(0.18, [(105, 26, 1.0), (240, 36, 0.6)], (350, 2400), 45, 0.65, seed + i)
            place(buf, th, ts, 0.95, pan)
    return add_stereo_reverb(buf, wet=0.22 if surface != "heels" else 0.34, decay_s=0.75)


def _door_creak(dur: float, pitch: float, seed: int) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    # Stick-slip resonant wood/hinge pulses
    rate = 26.0 + 38.0 * np.sin(math.pi * u) + 12.0 * np.sin(2 * math.pi * 2.1 * u)
    ph = np.cumsum(rate) / SR
    imp = (np.sin(2 * math.pi * ph) > 0.86).astype(np.float64)
    rng = np.random.default_rng(seed)
    exc = imp * (0.7 + 0.3 * rng.random(n)) + rng.standard_normal(n) * 0.04
    res = np.zeros(n, dtype=np.float64)
    for mult, bw, w in [(1.0, 90, 1.0), (1.82, 140, 0.7), (2.95, 220, 0.45), (4.3, 300, 0.25)]:
        fc = min(pitch * mult, 6500.0)
        res += w * _apply_filt(exc, butter_band(max(60.0, fc - bw), min(SR * 0.45, fc + bw), 2))
    env = np.sin(math.pi * u) ** 0.7 * (0.65 + 0.35 * np.sin(2 * math.pi * 1.6 * u) ** 2)
    st = np.stack([res * env, np.roll(res * env, 28)], axis=-1)
    return add_stereo_reverb(st, wet=0.24, decay_s=0.85)


def _knocks(dur: float, times: list[float], heavy: bool, seed: int) -> np.ndarray:
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    for i, ts in enumerate(times):
        f0 = 115.0 if heavy else 185.0
        hit = _modal_hit(
            0.28,
            [(f0, 20, 1.0), (f0 * 1.92, 30, 0.65), (f0 * 3.1, 45, 0.35)],
            (220, 2200 if heavy else 3200),
            42,
            0.55,
            seed + i,
        )
        place(buf, hit, ts, gain=0.95 if heavy else 0.85, pan=-0.06 + 0.04 * (i % 3))
    return add_stereo_reverb(buf, wet=0.26, decay_s=0.8)


def _door_slam(dur: float, iron: bool, seed: int) -> np.ndarray:
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    if iron:
        modes = [(58, 9, 1.2), (142, 11, 0.85), (318, 14, 0.6), (695, 19, 0.45), (1480, 26, 0.3)]
        hit = _modal_hit(dur * 0.85, modes, (160, 4800), 26, 0.75, seed)
        latch = _modal_hit(0.25, [(1120, 35, 0.8), (2260, 48, 0.5)], (1400, 6800), 55, 0.5, seed + 1)
        place(buf, hit, 0.05, 1.0, 0.0)
        place(buf, latch, 0.16, 0.75, 0.12)
    else:
        modes = [(68, 14, 1.2), (138, 19, 0.85), (275, 28, 0.5), (540, 38, 0.3)]
        hit = _modal_hit(dur * 0.75, modes, (140, 2800), 28, 0.85, seed)
        place(buf, hit, 0.04, 1.0, 0.0)
        place(buf, _modal_hit(0.18, [(880, 45, 0.6), (1750, 60, 0.4)], (900, 4200), 60, 0.45, seed + 2), 0.11, 0.6, -0.1)
    return add_stereo_reverb(buf, wet=0.32 if iron else 0.25, decay_s=1.1 if iron else 0.85)


def _friction_noise(dur: float, lo: float, hi: float, mod_hz: float, pan_sweep: tuple[float, float], seed: int, burst_env: bool = False) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    rng = np.random.default_rng(seed)
    w = _apply_filt(rng.standard_normal(n), butter_band(lo, hi, 2))
    mod = 0.55 + 0.45 * np.sin(2 * math.pi * mod_hz * t + 0.4) ** 2
    env = (np.sin(math.pi * u) ** (0.8 if burst_env else 1.2)) * mod
    sig = w * env
    pan = np.linspace(pan_sweep[0], pan_sweep[1], n)
    st = np.stack([sig * np.cos((pan + 1) * math.pi / 4), sig * np.sin((pan + 1) * math.pi / 4)], axis=-1)
    return add_stereo_reverb(st, wet=0.16, decay_s=0.45)


def _click_train(dur: float, times: list[float], f_lo: float, f_hi: float, body_f: float, seed: int) -> np.ndarray:
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    rng = np.random.default_rng(seed)
    for i, ts in enumerate(times):
        f = body_f * rng.uniform(0.88, 1.15)
        ck = _modal_hit(0.08, [(f, 75, 0.9), (f * 2.1, 110, 0.55)], (f_lo, f_hi), 95, 0.7, seed + i)
        place(buf, ck, ts, gain=rng.uniform(0.65, 1.0), pan=rng.uniform(-0.28, 0.28))
    return add_stereo_reverb(buf, wet=0.12, decay_s=0.35)


def _car_pass(dur: float, seed: int) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    x = (t - dur * 0.48) * 18.0
    dist = np.sqrt(x * x + 9.0)
    dop = 1.0 - 0.24 * (x / dist)
    ph = 2 * math.pi * np.cumsum(78.0 * dop) / SR
    eng = (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph))
    rng = np.random.default_rng(seed)
    tire = _apply_filt(rng.standard_normal(n), butter_band(320, 2600, 2)) * 0.65
    amp = (3.2 / dist) ** 1.25 * np.sin(math.pi * t / dur) ** 0.4
    pan = np.clip(x / 22.0, -0.88, 0.88)
    sig = (eng * 0.55 + tire) * amp
    return np.stack([sig * np.cos((pan + 1) * math.pi / 4), sig * np.sin((pan + 1) * math.pi / 4)], axis=-1)


def _brake_screech(dur: float, seed: int) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    rng = np.random.default_rng(seed)
    f1 = 2350.0 * (1.0 - 0.16 * u) + 65.0 * np.sin(2 * math.pi * 17.0 * t)
    f2 = 3680.0 * (1.0 - 0.14 * u) + 85.0 * np.sin(2 * math.pi * 23.0 * t)
    sc = 0.6 * np.sin(2 * math.pi * np.cumsum(f1) / SR) + 0.4 * np.sin(2 * math.pi * np.cumsum(f2) / SR)
    skid = _apply_filt(rng.standard_normal(n), butter_band(1200, 5800, 2)) * 0.45
    env = (1.0 - np.exp(-t * 24.0)) * np.clip((dur - t) / 0.28, 0, 1)
    sig = np.tanh((sc + skid) * 1.4) * env
    return add_stereo_reverb(np.stack([sig, np.roll(sig, 45)], axis=-1), wet=0.22, decay_s=0.6)


def _ecg(dur: float, flatline: bool) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n, dtype=np.float64)
    if flatline:
        # 2 brief beeps then ominous continuous flatline tone
        for tb in (0.15, 0.85):
            m = (t >= tb) & (t < tb + 0.13)
            sig[m] += np.sin(2 * math.pi * 1020.0 * t[m]) * np.sin(math.pi * (t[m] - tb) / 0.13) ** 0.35
        m2 = t >= 1.45
        sig[m2] += 0.9 * np.sin(2 * math.pi * 1020.0 * t[m2]) * (1.0 - np.exp(-(t[m2] - 1.45) * 90.0))
    else:
        for tb in np.arange(0.15, dur - 0.2, 0.78):
            m = (t >= tb) & (t < tb + 0.14)
            sig[m] += np.sin(2 * math.pi * 1040.0 * t[m]) * np.sin(math.pi * (t[m] - tb) / 0.14) ** 0.35
    st = np.stack([sig, sig * 0.96], axis=-1)
    return add_stereo_reverb(st, wet=0.14, decay_s=0.4)


def _coin_spin(dur: float, seed: int) -> np.ndarray:
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    # Accelerating bounces as coin settles flat on table
    t_cur, dt = 0.08, 0.17
    i = 0
    while t_cur < dur - 0.18:
        ring = _modal_hit(min(0.24, dt * 1.6), [(4250, 22, 0.8), (6820, 32, 0.6), (9400, 42, 0.35)], (3500, 12000), 70, 0.25, seed + i)
        place(buf, ring, t_cur, gain=0.45 + 0.45 * (1.0 - t_cur / dur), pan=0.22 * math.sin(i * 1.1))
        t_cur += dt
        dt = max(0.022, dt * 0.84)
        i += 1
    return add_stereo_reverb(buf, wet=0.18, decay_s=0.45)


def _blade_draw(dur: float, seed: int) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    rng = np.random.default_rng(seed)
    f = 1850.0 + 1650.0 * (u ** 0.7)
    ring = (np.sin(2 * math.pi * np.cumsum(f) / SR) * 0.55
            + np.sin(2 * math.pi * np.cumsum(f * 1.54) / SR) * 0.35
            + np.sin(2 * math.pi * np.cumsum(f * 2.38) / SR) * 0.22)
    scrape = _apply_filt(rng.standard_normal(n), butter_band(2400, 9600, 2)) * 0.5
    env = (1.0 - np.exp(-t * 35.0)) * np.exp(-t * 2.2)
    pan = np.linspace(-0.55, 0.55, n)
    sig = (ring + scrape) * env
    return add_stereo_reverb(np.stack([sig * np.cos((pan + 1) * math.pi / 4), sig * np.sin((pan + 1) * math.pi / 4)], axis=-1), wet=0.28, decay_s=0.9)


def _match_ignite(dur: float, lighter: bool, seed: int) -> np.ndarray:
    buf = np.zeros((int(dur * SR), 2), dtype=np.float64)
    rng = np.random.default_rng(seed)
    if lighter:
        place(buf, _modal_hit(0.14, [(2800, 42, 0.9), (4600, 60, 0.55)], (2000, 9000), 68, 0.6, seed), 0.04, 0.9, -0.1)
        place(buf, _modal_hit(0.10, [(3400, 58, 0.7)], (2800, 11000), 80, 0.75, seed + 1), 0.22, 0.85, 0.05)
        t_ig = 0.28
    else:
        strike = _friction_noise(0.24, 1800, 8800, 18.0, (-0.2, 0.2), seed, True)
        place(buf, strike, 0.05, 0.95)
        t_ig = 0.24
    nf = int((dur - t_ig) * SR)
    tf = np.arange(nf) / SR
    whoosh = _apply_filt(rng.standard_normal(nf), butter_band(180, 1600, 2)) * (1.0 - np.exp(-tf * 28.0)) * np.exp(-tf * 2.8)
    crackle = _apply_filt(rng.standard_normal(nf), butter_band(2200, 9000, 2)) * np.exp(-tf * 3.4) * 0.35
    place(buf, np.stack([whoosh + crackle, np.roll(whoosh + crackle, 36)], axis=-1), t_ig, 0.95)
    return add_stereo_reverb(buf, wet=0.16, decay_s=0.45)


def _water_pour(dur: float, seed: int) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    rng = np.random.default_rng(seed)
    # Rising pitch bubble stream as cup fills
    base = _apply_filt(rng.standard_normal(n), butter_band(650, 4800, 2)) * 0.45
    buf = np.zeros((n, 2), dtype=np.float64)
    buf[:, 0] = base * (np.sin(math.pi * u) ** 0.5)
    buf[:, 1] = np.roll(buf[:, 0], 42)
    for k in range(38):
        tb = 0.08 + (dur - 0.25) * (k / 38.0) + rng.uniform(-0.02, 0.02)
        f0 = (380.0 + 950.0 * (k / 38.0)) * rng.uniform(0.85, 1.18)
        nb = int(0.06 * SR)
        tt = np.arange(nb) / SR
        bub = np.sin(2 * math.pi * np.cumsum(f0 * (1.0 + 0.6 * tt / 0.06)) / SR) * np.exp(-tt * 48.0)
        place(buf, bub, tb, gain=0.45, pan=rng.uniform(-0.25, 0.25))
    return add_stereo_reverb(buf, wet=0.18, decay_s=0.45)


def build_all_60() -> list[tuple[str, float, np.ndarray]]:
    rng = np.random.default_rng(2410)
    items: list[tuple[str, float, np.ndarray]] = [
        ("sfx_241_木地板稳健脚步声_FootstepsWoodFloor", 2.4, _footsteps(2.4, 5, "wood", 241)),
        ("sfx_242_青石板清脆脚步声_FootstepsStonePaving", 2.4, _footsteps(2.4, 5, "stone", 242)),
        ("sfx_243_碎石小路沙沙脚步_FootstepsGravelCrunch", 2.5, _footsteps(2.5, 5, "gravel", 243)),
        ("sfx_244_雨后湿润路面脚步_FootstepsWetPavement", 2.4, _footsteps(2.4, 5, "wet", 244)),
        ("sfx_245_急促奔跑走廊脚步_FootstepsFastRunHall", 2.2, _footsteps(2.2, 8, "run", 245)),
        ("sfx_246_皮鞋高跟大理石步_FootstepsHeelsMarble", 2.4, _footsteps(2.4, 5, "heels", 246)),
        ("sfx_247_老旧木门缓慢吱呀_WoodDoorSlowCreak", 2.0, _door_creak(2.0, 420.0, 247)),
        ("sfx_248_礼貌三声敲木门声_WoodDoorTripleKnock", 1.3, _knocks(1.3, [0.10, 0.42, 0.74], False, 248)),
        ("sfx_249_急促重敲防盗门声_UrgentHeavyDoorKnock", 1.7, _knocks(1.7, [0.08, 0.30, 0.52, 0.76, 1.02], True, 249)),
        ("sfx_250_门锁咔哒转动反锁_DoorLockDeadboltTurn", 0.85, _click_train(0.85, [0.08, 0.24, 0.46], 900, 6500, 1280.0, 250)),
        ("sfx_251_愤怒摔门沉重巨响_HeavyWoodDoorSlam", 1.4, _door_slam(1.4, False, 251)),
        ("sfx_252_厚重铁门沉闷开启_HeavyIronDoorOpen", 2.2, _door_creak(2.2, 240.0, 252)),
        ("sfx_253_厚重铁门撞击落锁_HeavyIronDoorSlam", 1.6, _door_slam(1.6, True, 253)),
        ("sfx_254_推拉木移门顺滑响_SlidingWoodDoorGlide", 1.5, _friction_noise(1.5, 220, 1800, 2.2, (-0.65, 0.65), 254)),
        ("sfx_255_白瓷茶杯轻放托盘_PorcelainTeacupSetDown", 0.8, add_stereo_reverb(np.stack([_modal_hit(0.8, [(1980, 22, 0.9), (3820, 28, 0.7), (5400, 38, 0.4)], (2400, 9000), 75, 0.3, 255)] * 2, axis=-1), 0.2, 0.45)),
        ("sfx_256_水晶红酒杯清脆碰杯_WineglassCheersClink", 1.6, add_stereo_reverb(np.stack([_modal_hit(1.6, [(1680, 3.2, 1.0), (2420, 4.1, 0.8), (4180, 7.5, 0.45)], (3000, 11000), 85, 0.2, 256)] * 2, axis=-1), 0.26, 0.8)),
        ("sfx_257_玻璃杯冰块碰撞叮当_IceCubesGlassClink", 1.5, _click_train(1.5, [0.08, 0.24, 0.36, 0.58, 0.74, 0.98, 1.15], 2200, 9500, 2650.0, 257)),
        ("sfx_258_茶壶斟水入杯潺潺_TeaPouringIntoCup", 2.6, _water_pour(2.6, 258)),
        ("sfx_259_餐具刀叉轻碰瓷盘_CutleryPlateClink", 0.9, _click_train(0.9, [0.08, 0.28, 0.46], 2500, 11000, 3420.0, 259)),
        ("sfx_260_机械键盘急促连打_MechKeyboardBurst", 2.2, _click_train(2.2, sorted(rng.uniform(0.06, 2.02, 22).tolist()), 1400, 8200, 1850.0, 260)),
        ("sfx_261_清脆鼠标快速双击_MouseDoubleClick", 0.45, _click_train(0.45, [0.06, 0.20], 1800, 9600, 2400.0, 261)),
        ("sfx_262_手机桌面嗡嗡震动_PhoneTableBuzzVibe", 2.0, np.stack([
            (np.sin(2 * math.pi * 145.0 * np.arange(int(2.0 * SR)) / SR) + 0.45 * np.sin(2 * math.pi * 290.0 * np.arange(int(2.0 * SR)) / SR))
            * (((np.arange(int(2.0 * SR)) / SR >= 0.1) & (np.arange(int(2.0 * SR)) / SR <= 0.75))
               | ((np.arange(int(2.0 * SR)) / SR >= 1.05) & (np.arange(int(2.0 * SR)) / SR <= 1.75))).astype(float)
            * 0.85,
        ] * 2, axis=-1)),
        ("sfx_263_钢笔尖划纸沙沙书写_FountainPenScratch", 2.2, _friction_noise(2.2, 1600, 7400, 5.5, (-0.3, 0.3), 263)),
        ("sfx_264_纸张用力揉成一团_PaperCrumpleBall", 1.5, _friction_noise(1.5, 950, 8600, 8.2, (-0.25, 0.25), 264, True)),
        ("sfx_265_文件厚重盖章顿响_RubberStampThud", 0.65, add_stereo_reverb(np.stack([_modal_hit(0.65, [(118, 22, 1.0), (245, 34, 0.6), (620, 55, 0.3)], (240, 2600), 42, 0.75, 265)] * 2, axis=-1), 0.16, 0.4)),
        ("sfx_266_实木办公抽屉拉开_WoodDrawerSlideOpen", 1.3, _friction_noise(1.3, 180, 1450, 3.0, (-0.4, 0.4), 266)),
        ("sfx_267_一叠文件拍落桌面_DocumentFolderSlap", 0.75, add_stereo_reverb(np.stack([_modal_hit(0.75, [(135, 24, 1.0), (310, 38, 0.55)], (320, 3800), 34, 0.9, 267)] * 2, axis=-1), 0.18, 0.45)),
        ("sfx_268_丝绸衣袖拂过摩挲_SilkClothRustle", 1.3, _friction_noise(1.3, 2400, 10500, 3.2, (-0.55, 0.55), 268)),
        ("sfx_269_厚重棉布衣物摩擦_HeavyClothRustle", 1.4, _friction_noise(1.4, 480, 3200, 3.8, (-0.35, 0.35), 269)),
        ("sfx_270_拉链快速顺滑拉合_MetalZipperFastZip", 0.95, _click_train(0.95, np.linspace(0.06, 0.80, 34).tolist(), 2800, 12000, 3800.0, 270)),
        ("sfx_271_窗帘哗啦快速拉开_CurtainSwishPull", 1.4, _friction_noise(1.4, 700, 5800, 4.0, (-0.8, 0.8), 271)),
        ("sfx_272_木椅拖地刺耳摩擦_WoodChairFloorScrape", 1.3, _door_creak(1.3, 320.0, 272)),
        ("sfx_273_轿车引擎高速驶过_CarEnginePassBy", 3.0, _car_pass(3.0, 273)),
        ("sfx_274_刺耳急刹车轮胎啸叫_CarBrakeTireScreech", 1.9, _brake_screech(1.9, 274)),
        ("sfx_275_车门沉闷关闭落锁_CarDoorShutLock", 0.95, _door_slam(0.95, False, 275)),
        ("sfx_276_电梯到达清脆叮响_ElevatorArrivalDing", 2.0, add_stereo_reverb(np.stack([_modal_hit(2.0, [(1318.5, 2.2, 1.0), (2637.0, 3.6, 0.55), (3955.0, 6.0, 0.25)], (2500, 8000), 90, 0.12, 276)] * 2, axis=-1), 0.26, 0.9)),
        ("sfx_277_电灯墙壁开关咔哒_LightSwitchWallClick", 0.42, _click_train(0.42, [0.08, 0.14], 1600, 9200, 2200.0, 277)),
        ("sfx_278_老式相机机械快门_CameraShutterClick", 0.55, _click_train(0.55, [0.06, 0.13, 0.24], 1200, 9500, 1950.0, 278)),
        ("sfx_279_医院心电监护规律滴_HospitalECGSteady", 3.0, _ecg(3.0, False)),
        ("sfx_280_医院心电监护长鸣停搏_HospitalECGFlatline", 3.0, _ecg(3.0, True)),
        ("sfx_281_法庭木槌庄严双敲_CourtroomGavelDouble", 1.4, _knocks(1.4, [0.10, 0.56], True, 281)),
        ("sfx_282_落地老座钟深沉报时_GrandfatherClockChime", 3.4, add_stereo_reverb(np.stack([_modal_hit(3.4, [(164.8, 0.9, 1.0), (329.6, 1.3, 0.75), (494.4, 1.8, 0.5), (659.2, 2.5, 0.35), (990.0, 4.0, 0.2)], (300, 2200), 45, 0.15, 282)] * 2, axis=-1), 0.34, 1.4)),
        ("sfx_283_怀表机械精密滴答_PocketWatchTicking", 2.4, _click_train(2.4, np.arange(0.1, 2.3, 0.25).tolist(), 2800, 11000, 3600.0, 283)),
        ("sfx_284_电报老式摩尔斯敲击_TelegraphMorseTaps", 2.2, _click_train(2.2, [0.1, 0.24, 0.38, 0.62, 0.90, 1.04, 1.28, 1.42, 1.56, 1.84], 1500, 7500, 1680.0, 284)),
        ("sfx_285_火柴划燃火焰窜起_MatchStrikeFlameLight", 1.8, _match_ignite(1.8, False, 285)),
        ("sfx_286_金属打火机开盖点火_LighterFlickIgnite", 1.4, _match_ignite(1.4, True, 286)),
        ("sfx_287_清澈雨滴溅落水面_RaindropWaterSplash", 0.95, _water_pour(0.95, 287)),
        ("sfx_288_水龙头滴水空旷回响_SingleWaterDripEcho", 1.3, add_stereo_reverb(np.stack([
            np.sin(2 * math.pi * np.cumsum(720.0 * (1.0 + 1.8 * np.arange(int(1.3 * SR)) / SR)) / SR) * np.exp(-np.arange(int(1.3 * SR)) / SR * 18.0)
        ] * 2, axis=-1), 0.42, 1.1)),
        ("sfx_289_蜡烛火苗微风摇曳_CandleFlameWhoosh", 1.1, _friction_noise(1.1, 140, 1200, 2.8, (-0.45, 0.45), 289)),
        ("sfx_290_一串钥匙清脆晃响_KeysMetalJingle", 1.7, _click_train(1.7, sorted(rng.uniform(0.06, 1.5, 24).tolist()), 3200, 13000, 4800.0, 290)),
        ("sfx_291_金属硬币桌面旋转落定_CoinSpinAndDrop", 2.3, _coin_spin(2.3, 291)),
        ("sfx_292_长剑匕首出鞘寒光_KnifeBladeDrawRing", 1.3, _blade_draw(1.3, 292)),
        ("sfx_293_匕首入鞘清脆咔哒_BladeSheathClick", 0.7, _click_train(0.7, [0.06, 0.22, 0.34], 1800, 10500, 2850.0, 293)),
        ("sfx_294_铁链沉重拖动碰撞_HeavyIronChainDrag", 2.1, _click_train(2.1, sorted(rng.uniform(0.05, 1.85, 28).tolist()), 900, 8400, 1420.0, 294)),
        ("sfx_295_保险箱密码盘旋转_SafeDialSpinClick", 1.8, _click_train(1.8, np.linspace(0.08, 1.58, 22).tolist(), 1800, 9200, 2450.0, 295)),
        ("sfx_296_手铐金属清脆扣合_MetalCuffsSnapLock", 0.85, _click_train(0.85, [0.08, 0.16, 0.24, 0.34, 0.46], 2400, 11500, 3200.0, 296)),
        ("sfx_297_精装硬壳书本合拢_HardcoverBookClose", 0.8, _door_slam(0.8, False, 297)),
        ("sfx_298_玻璃瓶塞啵一声拔出_BottleCorkPopPull", 0.75, add_stereo_reverb(np.stack([
            np.sin(2 * math.pi * np.cumsum(160.0 * (1.0 + 4.5 * np.exp(-np.arange(int(0.75 * SR)) / SR * 22.0))) / SR)
            * np.exp(-np.arange(int(0.75 * SR)) / SR * 12.0)
        ] * 2, axis=-1), 0.22, 0.45)),
        ("sfx_299_老式留声机落针底噪_VinylNeedleDropCrack", 2.2, _friction_noise(2.2, 600, 7200, 11.0, (-0.15, 0.15), 299) + _click_train(2.2, [0.12, 0.35, 0.68, 1.05, 1.48, 1.82], 2200, 11000, 3100.0, 299)),
        ("sfx_300_实木折扇唰一声展开_FoldingFanSnapOpen", 0.75, _friction_noise(0.75, 850, 6200, 7.5, (-0.6, 0.6), 300, True)),
    ]
    return items


def main() -> None:
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    items = build_all_60()
    print(f"Building {len(items)} everyday short-drama foley SFX (sfx_241..sfx_300)...")
    for name, dur, audio in items:
        save_stereo_wav(SFX_DIR / f"{name}.wav", audio, target_db=-1.5)
        rms = float(np.sqrt(np.mean((audio / max(float(np.max(np.abs(audio))), 1e-8) * 0.84) ** 2)))
        print(f"  OK {name}.wav ({dur:.2f}s, rms={rms:.4f})")


if __name__ == "__main__":
    main()
