#!/usr/bin/env python3
"""V10 Deliverable 3c: Generate 50 crisp 48kHz stereo editing SFX WAVs (sfx_191..sfx_240).
Reaches 240 total SFX WAVs in 02_audio_音频素材/sfx_高频音效/.
Strictly ZERO human vocals/speech. Never touches sfx_01..sfx_190.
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

from build_audio_pack import SR, add_stereo_reverb, midi_to_hz, save_stereo_wav
from build_v3_audio_3d_luts import butter_band, butter_high, butter_low

SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"


def _stereo(mono: np.ndarray, pan: float = 0.0, width: float = 0.0) -> np.ndarray:
    if mono.ndim == 2:
        return mono
    l_g = math.cos((pan + 1.0) * math.pi / 4.0)
    r_g = math.sin((pan + 1.0) * math.pi / 4.0)
    if width > 0.0 and len(mono) > 64:
        d = max(1, int(width * 0.0012 * SR))
        r_sig = np.roll(mono, d)
        return np.stack([mono * l_g, r_sig * r_g], axis=-1)
    return np.stack([mono * l_g, mono * r_g], axis=-1)


def _sweep(dur: float, f0: float, f1: float, exp_curve: bool = True, phase_mod: float = 0.0) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    u = t / max(dur, 1e-6)
    if exp_curve:
        inst_f = f0 * ((f1 / max(f0, 1e-3)) ** u)
    else:
        inst_f = f0 + (f1 - f0) * u
    ph = 2.0 * math.pi * np.cumsum(inst_f) / SR
    if phase_mod > 0:
        ph += phase_mod * np.sin(2.0 * math.pi * 12.0 * t)
    return np.sin(ph)


def _filt(x: np.ndarray, ba: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    b, a = ba
    if x.ndim == 2:
        return np.stack([signal.lfilter(b, a, x[:, 0]), signal.lfilter(b, a, x[:, 1])], axis=-1)
    return signal.lfilter(b, a, x)


def _bell_chime(dur: float, freqs: list[float], decays: list[float], atk: float = 0.004) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    sig = np.zeros_like(t)
    for i, (f, dc) in enumerate(zip(freqs, decays)):
        sig += (1.0 / (1.0 + 0.45 * i)) * np.sin(2.0 * math.pi * f * t) * np.exp(-t * dc)
    return sig * (1.0 - np.exp(-t / max(atk, 1e-4)))


def _whoosh(dur: float, lo: float, hi: float, peak_pos: float, seed: int, pan_l2r: bool = True) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    env = np.exp(-((u - peak_pos) ** 2) / (2.0 * 0.19 ** 2))
    w = rng.standard_normal(n)
    body = _filt(w, butter_band(lo, hi, 2)) * env
    air = _filt(w, butter_high(hi * 0.7, 2)) * (env ** 1.6) * 0.35
    sub = _sweep(dur, lo * 0.8, lo * 0.35) * env * 0.30
    sig = body + air + sub
    pan = np.linspace(-0.75, 0.75, n) if pan_l2r else np.linspace(0.75, -0.75, n)
    return np.stack([sig * np.cos((pan + 1.0) * math.pi / 4.0), sig * np.sin((pan + 1.0) * math.pi / 4.0)], axis=-1)


def _hit(dur: float, f_hi: float, f_lo: float, crunch_hz: tuple[float, float], seed: int, tail_wet: float = 0.35) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    sub = _sweep(dur, f_hi, f_lo, exp_curve=True) * np.exp(-t * (4.5 / dur))
    click = _filt(rng.standard_normal(n), butter_band(*crunch_hz, 2)) * np.exp(-t * 28.0) * 0.9
    harm = np.sin(2.0 * math.pi * (f_lo * 2.02) * t) * np.exp(-t * 7.0) * 0.35
    st = _stereo(sub + click + harm, width=0.8)
    return add_stereo_reverb(st, wet=tail_wet, decay_s=min(1.4, dur * 0.8))


def _ui_chord(dur: float, midis: list[float], step_s: float = 0.055, wave_type: str = "sine") -> np.ndarray:
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for idx, m in enumerate(midis):
        s0 = int(idx * step_s * SR)
        rem = n - s0
        if rem <= 10:
            break
        t = np.arange(rem) / SR
        f = midi_to_hz(m)
        if wave_type == "glass":
            tone = (np.sin(2 * math.pi * f * t) + 0.32 * np.sin(2 * math.pi * f * 2.75 * t)) * np.exp(-t * 7.5)
        elif wave_type == "data":
            tone = (np.sign(np.sin(2 * math.pi * f * t)) * 0.4 + np.sin(2 * math.pi * f * t) * 0.6) * np.exp(-t * 14.0)
        else:
            tone = (np.sin(2 * math.pi * f * t) + 0.25 * np.sin(2 * math.pi * f * 2.0 * t)) * np.exp(-t * 6.0)
        tone *= (1.0 - np.exp(-t * 500.0))
        pan = -0.35 + 0.70 * (idx / max(len(midis) - 1, 1))
        st = _stereo(tone, pan=pan)
        buf[s0:s0 + rem] += st
    return add_stereo_reverb(buf, wet=0.22, decay_s=0.6)


def _spray_or_fabric(dur: float, band: tuple[float, float], mod_hz: float, seed: int, sharp_atk: bool = True) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    env = (1.0 - np.exp(-t * (120.0 if sharp_atk else 14.0))) * ((1.0 - u) ** 1.4)
    mod = 0.78 + 0.22 * np.sin(2.0 * math.pi * mod_hz * t)
    l = _filt(rng.standard_normal(n), butter_band(*band, 2)) * env * mod
    r = _filt(rng.standard_normal(n), butter_band(band[0] * 1.04, min(band[1] * 0.96, 18000.0), 2)) * env * mod
    return np.stack([l, r], axis=-1)


def _riser(dur: float, f0: float, f1: float, band: tuple[float, float], seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    env = (u ** 1.8) * np.clip((dur - t) / 0.04, 0.0, 1.0)
    tone = (_sweep(dur, f0, f1) + 0.5 * _sweep(dur, f0 * 1.5, f1 * 1.5) + 0.3 * _sweep(dur, f0 * 2.0, f1 * 2.0)) * env
    air = _filt(rng.standard_normal(n), butter_band(*band, 2)) * (u ** 2.2) * 0.55
    return add_stereo_reverb(_stereo(tone + air, width=1.1), wet=0.30, decay_s=0.9)


def _pulse_seq(dur: float, count: int, f_base: float, f_step: float, decay: float, pan_alt: bool = True) -> np.ndarray:
    n = int(dur * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    step = (dur - 0.12) / max(count, 1)
    for i in range(count):
        s0 = int((0.02 + i * step) * SR)
        ln = min(int(0.18 * SR), n - s0)
        if ln <= 10:
            break
        t = np.arange(ln) / SR
        f = f_base + i * f_step
        sig = (np.sin(2 * math.pi * f * t) + 0.35 * np.sin(2 * math.pi * f * 2.0 * t)) * np.exp(-t * decay)
        sig *= (1.0 - np.exp(-t * 600.0))
        pan = (-0.35 if i % 2 == 0 else 0.35) if pan_alt else 0.0
        buf[s0:s0 + ln] += _stereo(sig, pan=pan)
    return buf


def build_all_50() -> list[tuple[str, np.ndarray]]:
    sfx: list[tuple[str, np.ndarray]] = []
    # 191..200 Cinema Risers, Braams & Sub-Drops
    sfx.append(("sfx_191_电影紧张弦乐极速拉升_CinemaTensionRiser", _riser(2.2, 140.0, 980.0, (400.0, 4800.0), 191)))
    t192 = np.arange(int(1.8 * SR)) / SR
    braam = (np.tanh(2.8 * (np.sin(2 * math.pi * 55 * t192) + 0.7 * np.sin(2 * math.pi * 110.5 * t192) + 0.45 * np.sin(2 * math.pi * 165 * t192)))) * (1 - np.exp(-t192 * 25)) * np.exp(-t192 * 1.4)
    sfx.append(("sfx_192_史诗铜管低频震颤冲击_EpicSubBraam", add_stereo_reverb(_stereo(braam, width=1.4), wet=0.32, decay_s=1.2)))
    sfx.append(("sfx_193_深海潜艇重低音下坠_DeepSubDrop808", _stereo(_sweep(1.6, 130.0, 32.0) * np.exp(-np.linspace(0, 2.2, int(1.6 * SR))), width=0.5)))
    rev194 = _hit(1.1, 320.0, 70.0, (800.0, 4500.0), 194, 0.35)[::-1]
    sfx.append(("sfx_194_金属共鸣反向吸入转场_ReverseMetalSuckIn", rev194))
    sfx.append(("sfx_195_高频激光预警加速上升_HighTechAlertRiser", _riser(1.6, 480.0, 3600.0, (1200.0, 7500.0), 195)))
    p196 = _hit(0.7, 110.0, 38.0, (120.0, 480.0), 196, 0.25)
    b196 = np.zeros((int(1.2 * SR), 2))
    b196[:len(p196)] += p196
    b196[int(0.38 * SR):int(0.38 * SR) + len(p196)] += p196 * 0.85
    sfx.append(("sfx_196_暗黑悬疑低频心跳双震_DarkSubPulseDouble", b196))
    sfx.append(("sfx_197_终章大鼓混合重击定音_FinaleHybridSlam", _hit(2.0, 180.0, 36.0, (250.0, 3200.0), 197, 0.45)))
    sfx.append(("sfx_198_玻璃微粒时间停滞减速_TimeFreezeTapeStop", add_stereo_reverb(_stereo(_sweep(1.2, 1600.0, 95.0, phase_mod=1.2) * np.exp(-np.linspace(0, 2.0, int(1.2 * SR))), width=1.2), wet=0.35, decay_s=1.0)))
    sfx.append(("sfx_199_能量蓄力高频汇聚爆发_EnergyChargeBurst", np.concatenate([_riser(0.85, 220.0, 2400.0, (900.0, 6200.0), 199), _hit(0.75, 260.0, 46.0, (600.0, 5200.0), 1990, 0.35)], axis=0)))
    sfx.append(("sfx_200_宽银幕转场重风切镜_WidescreenCutWhoosh", _whoosh(0.85, 160.0, 2800.0, 0.48, 200, True)))

    # 201..210 E-Commerce & Luxury Product Foley
    sfx.append(("sfx_201_奢华香水喷雾细腻水雾_PerfumeMistSpray", _spray_or_fabric(0.65, (2800.0, 12500.0), 8.0, 201, True)))
    sfx.append(("sfx_202_化妆品磁吸瓶盖清脆闭合_MagneticCapSnap", _stereo(_bell_chime(0.32, [1950.0, 3820.0, 5600.0], [32.0, 48.0, 65.0], 0.001), width=0.4)))
    sfx.append(("sfx_203_玻璃精华滴管轻滴清响_SerumDropperPlink", add_stereo_reverb(_stereo(_sweep(0.35, 920.0, 2250.0) * np.exp(-np.linspace(0, 9.0, int(0.35 * SR))), width=0.5), wet=0.28, decay_s=0.5)))
    sfx.append(("sfx_204_丝绸面料轻盈滑过摩挲_SilkFabricGlide", _spray_or_fabric(0.95, (1400.0, 7200.0), 4.5, 204, False)))
    sfx.append(("sfx_205_珠宝金饰微距璀璨高光_JewelryGlintChime", _ui_chord(1.2, [84, 88, 91, 96, 100], 0.045, "glass")))
    sfx.append(("sfx_206_奢华礼盒硬纸滑盖开启_LuxuryBoxSlideOpen", _spray_or_fabric(0.80, (420.0, 2600.0), 2.5, 206, False)))
    sfx.append(("sfx_207_冰块落入威士忌杯清脆_IceCubeGlassClink", add_stereo_reverb(_stereo(_bell_chime(0.65, [2420.0, 4180.0, 6350.0], [10.0, 16.0, 24.0], 0.001), width=0.7), wet=0.25, decay_s=0.6)))
    sfx.append(("sfx_208_气泡水开罐嘶嘶涌起_SodaCanFizzPop", np.concatenate([_stereo(_bell_chime(0.14, [1450.0, 3100.0], [38.0, 55.0], 0.001)), _spray_or_fabric(0.85, (3200.0, 14000.0), 16.0, 208, True)], axis=0)))
    sfx.append(("sfx_209_陶瓷咖啡杯轻放托盘_CeramicCupSetDown", add_stereo_reverb(_stereo(_bell_chime(0.45, [1180.0, 2540.0, 4100.0], [18.0, 28.0, 42.0], 0.001), width=0.4), wet=0.22, decay_s=0.4)))
    sfx.append(("sfx_210_相机镜头对焦微动马达_LensAutofocusWhir", _pulse_seq(0.55, 4, 620.0, 140.0, 26.0, False)))

    # 211..220 Guofeng / Xianxia / Ancient Foley
    sfx.append(("sfx_211_宣纸画卷徐徐展开摩挲_ScrollPaperUnroll", _spray_or_fabric(1.25, (650.0, 4600.0), 3.2, 211, False)))
    sfx.append(("sfx_212_玉佩温润相撞清越叮咚_JadePendantClink", add_stereo_reverb(_stereo(_bell_chime(0.95, [2160.0, 3240.0, 5400.0], [6.5, 11.0, 19.0], 0.0015), width=0.6), wet=0.35, decay_s=0.8)))
    sfx.append(("sfx_213_毛笔蘸墨快速挥毫扫过_BrushInkStrokeSweep", _whoosh(0.55, 780.0, 4800.0, 0.35, 213, True)))
    sfx.append(("sfx_214_竹笛仙气高频飘渺呼啸_XianxiaSpiritWhoosh", add_stereo_reverb(_whoosh(1.2, 520.0, 4200.0, 0.45, 214, False) + _stereo(_sweep(1.2, 880.0, 1320.0) * np.sin(np.linspace(0, math.pi, int(1.2 * SR))) * 0.22, width=1.0), wet=0.42, decay_s=1.2)))
    sfx.append(("sfx_215_古琴泛音空灵单音余韵_GuqinHarmonicPluck", add_stereo_reverb(_stereo(_bell_chime(1.8, [587.3, 1174.7, 1762.0], [2.2, 3.8, 6.2], 0.003), width=0.7), wet=0.42, decay_s=1.4)))
    sfx.append(("sfx_216_檀木印章落纸沉稳盖印_WoodSealStampThud", _hit(0.42, 340.0, 95.0, (420.0, 1800.0), 216, 0.22)))
    sfx.append(("sfx_217_弓弦绷紧疾箭破空呼啸_ArrowBowReleaseZip", _whoosh(0.62, 680.0, 6400.0, 0.32, 217, True)))
    sfx.append(("sfx_218_寺院晨钟深沉悠远一撞_TempleBellDeepToll", add_stereo_reverb(_stereo(_bell_chime(2.4, [164.8, 330.5, 496.0, 825.0], [1.1, 1.8, 2.8, 4.5], 0.004), width=1.1), wet=0.48, decay_s=1.8)))
    sfx.append(("sfx_219_灵气结界水波扩散嗡鸣_SpiritBarrierRipple", add_stereo_reverb(_stereo(_sweep(1.4, 320.0, 740.0, phase_mod=2.6) * np.exp(-np.linspace(0, 2.8, int(1.4 * SR))), width=1.3), wet=0.44, decay_s=1.3)))
    sfx.append(("sfx_220_纸折扇利落甩开清脆响_FoldingFanSnapOpen", _hit(0.35, 920.0, 220.0, (1200.0, 5800.0), 220, 0.18)))

    # 221..230 Cyber / Sci-Fi / HUD / Data Foley
    sfx.append(("sfx_221_全息地图展开光波扫描_HoloMapExpandScan", add_stereo_reverb(_stereo(_sweep(1.1, 240.0, 1960.0, phase_mod=1.8) * np.sin(np.linspace(0, math.pi, int(1.1 * SR))), width=1.2), wet=0.34, decay_s=0.9)))
    sfx.append(("sfx_222_雷达锁定高频三连滴滴_RadarTargetLockBeep", _pulse_seq(0.68, 3, 1820.0, 320.0, 18.0, False)))
    sfx.append(("sfx_223_数据流极速滚动解码声_DataStreamDecodeRun", _pulse_seq(0.95, 11, 950.0, 145.0, 34.0, True)))
    sfx.append(("sfx_224_电磁脉冲断电低频宕机_EMPPowerDownDrop", add_stereo_reverb(_stereo(_sweep(1.3, 1400.0, 38.0, phase_mod=1.5) * np.exp(-np.linspace(0, 1.8, int(1.3 * SR))), width=1.1), wet=0.32, decay_s=1.1)))
    sfx.append(("sfx_225_量子引擎启动涡轮攀升_QuantumEngineSpinUp", _riser(1.7, 90.0, 1180.0, (240.0, 3600.0), 225)))
    sfx.append(("sfx_226_机械臂液压微动精准定位_ServoHydraulicMove", _whoosh(0.58, 320.0, 2200.0, 0.50, 226, True) + _stereo(_sweep(0.58, 420.0, 760.0) * 0.25, width=0.6)))
    sfx.append(("sfx_227_赛博全息弹窗晶体展开_CyberHoloWindowOpen", _ui_chord(0.75, [72, 79, 84, 88], 0.035, "data")))
    sfx.append(("sfx_228_网络加密破解清亮通过_CipherAccessGranted", _ui_chord(0.85, [69, 73, 76, 81], 0.055, "sine")))
    sfx.append(("sfx_229_高能离子光束蓄能发射_PlasmaBeamDischarge", _hit(1.1, 1850.0, 62.0, (900.0, 7200.0), 229, 0.36)))
    sfx.append(("sfx_230_卫星遥感数据回传脉冲_SatelliteTelemetryPing", add_stereo_reverb(_stereo(_bell_chime(1.1, [1760.0, 2640.0], [4.5, 8.5], 0.002), width=0.9), wet=0.40, decay_s=1.0)))

    # 231..240 Douyin / Editorial & Kinetic Text SFX
    sfx.append(("sfx_231_关键词荧光笔划过沙沙_HighlighterMarkerSwipe", _spray_or_fabric(0.48, (1600.0, 6800.0), 12.0, 231, True)))
    sfx.append(("sfx_232_干货重点红章盖下重敲_EditorialStampHit", _hit(0.38, 280.0, 72.0, (320.0, 1900.0), 232, 0.20)))
    sfx.append(("sfx_233_章节卡片清脆翻页翻转_ChapterCardFlip", _whoosh(0.36, 950.0, 5600.0, 0.42, 233, True)))
    sfx.append(("sfx_234_倒计时最后三秒清亮滴_CountdownTickClean", _pulse_seq(1.2, 3, 1240.0, 240.0, 22.0, False)))
    sfx.append(("sfx_235_弹幕气泡轻快弹性冒出_ElasticPopBounce", _stereo(_sweep(0.32, 340.0, 1480.0) * np.exp(-np.linspace(0, 10.0, int(0.32 * SR))), width=0.5)))
    sfx.append(("sfx_236_价格标签清亮闪现叮当_PriceTagSparkleDing", _ui_chord(0.75, [79, 86, 91], 0.045, "glass")))
    sfx.append(("sfx_237_胶片转场灼烧噪点闪切_FilmBurnFlashCut", _whoosh(0.60, 220.0, 5200.0, 0.45, 237, False)))
    sfx.append(("sfx_238_变速快进磁带高频呼啸_FastForwardTapeZip", _stereo(_sweep(0.55, 620.0, 4400.0, phase_mod=3.2) * np.sin(np.linspace(0, math.pi, int(0.55 * SR))), width=0.9)))
    sfx.append(("sfx_239_知识要点轻木敲击提示_KnowledgeWoodCue", add_stereo_reverb(_stereo(_bell_chime(0.36, [840.0, 1680.0], [18.0, 32.0], 0.001), width=0.4), wet=0.18, decay_s=0.35)))
    sfx.append(("sfx_240_柔和收尾光晕长音落幕_SoftOutroShimmer", _ui_chord(1.9, [60, 67, 72, 76, 79], 0.09, "glass")))
    return sfx


def main() -> None:
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    items = build_all_50()
    assert len(items) == 50, f"Expected 50 items, got {len(items)}"
    errors: list[str] = []
    min_rms = 999.0
    for name, audio in items:
        p = SFX_DIR / f"{name}.wav"
        save_stereo_wav(p, audio, target_db=-1.5)
        with wave.open(str(p), "rb") as wf:
            dur = wf.getnframes() / wf.getframerate()
            if wf.getnchannels() != 2 or wf.getframerate() != 48000 or dur < 0.2:
                errors.append(f"Invalid format/dur {p.name}: dur={dur:.2f}")
            s = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
            rms = float(np.sqrt(np.mean(s * s)))
            min_rms = min(min_rms, rms)
            if not np.isfinite(rms) or rms <= 0.03:
                errors.append(f"Low RMS {p.name}: {rms:.5f}")
    total = len(list(SFX_DIR.glob("sfx_*.wav")))
    if total != 240:
        errors.append(f"Expected 240 total SFX WAVs, found {total}")
    if errors:
        raise RuntimeError("SFX verify failed:\n" + "\n".join(errors))
    print(f"[VERIFIED] 50/50 new SFX (sfx_191..240) passed (48kHz stereo, min_RMS={min_rms:.4f}); total = {total} WAVs")


if __name__ == "__main__":
    main()
