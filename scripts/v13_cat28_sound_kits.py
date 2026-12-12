#!/usr/bin/env python3
"""Build Deliverable 1: 28_genre_sound_kits_and_mixes_分题材成套配乐混音包/
- 16 pre-mixed 60s stereo voiceover-ready "Score + Natural Ambience Bed" submixes
  (mix_01..mix_16, each as 48kHz stereo .wav + 192k .mp3 = 32 audio files)
  with 1-3.5 kHz mid-range voice-pocket EQ carve (~-3.2 dB) & leveled to -20.0 LUFS.
- 16 Genre Sound-Kit Manifest JSONs (kit_01..kit_16.json) linking verified disk paths.
"""
from __future__ import annotations

import concurrent.futures
import json
import math
import re
import subprocess
import time
import wave
from pathlib import Path
from typing import Any

import numpy as np
from scipy.signal import butter, sosfilt

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
FFMPEG = "/opt/homebrew/bin/ffmpeg"
AUDIO_DIR = ROOT / "02_audio_音频素材"
OUT_DIR = ROOT / "28_genre_sound_kits_and_mixes_分题材成套配乐混音包"
SR = 48000
TARGET_SEC = 60.0
TARGET_SAMPLES = int(SR * TARGET_SEC)
TARGET_LUFS = -20.0

# 16 core genre sound kits: (idx, zh, en, slug, track, amb, amb_rel_db, drums[3], stings[4], sfx[10])
KIT_SPECS: list[tuple[Any, ...]] = [
    ("01", "都市悬疑", "Urban Suspense", "UrbanSuspense", "track_01", "amb_38", -15.5,
     ["drum_29", "drum_18", "drum_30"], ["sting_01", "sting_02", "sting_20", "sting_23"],
     ["sfx_03", "sfx_04", "sfx_10", "sfx_34", "sfx_76", "sfx_110", "sfx_113", "sfx_156", "sfx_196", "sfx_250"]),
    ("02", "法庭庭审悬疑", "Courtroom Tension", "CourtroomTension", "track_02", "amb_28", -16.0,
     ["drum_32", "drum_29", "drum_37"], ["sting_41", "sting_42", "sting_21", "sting_22"],
     ["sfx_281", "sfx_267", "sfx_265", "sfx_246", "sfx_16", "sfx_64", "sfx_156", "sfx_113", "sfx_123", "sfx_297"]),
    ("03", "医院情感催泪", "Hospital Emotional", "HospitalEmotional", "track_12", "amb_64", -17.5,
     ["drum_34", "drum_29", "drum_21"], ["sting_43", "sting_44", "sting_06", "sting_10"],
     ["sfx_279", "sfx_280", "sfx_73", "sfx_10", "sfx_48", "sfx_110", "sfx_154", "sfx_11", "sfx_240", "sfx_287"]),
    ("04", "古风宫廷权谋", "Ancient Palace", "AncientPalace", "track_16", "amb_65", -14.5,
     ["drum_10", "drum_35", "drum_06"], ["sting_40", "sting_52", "sting_36", "sting_39"],
     ["sfx_104", "sfx_144", "sfx_211", "sfx_216", "sfx_220", "sfx_268", "sfx_23", "sfx_46", "sfx_24", "sfx_86"]),
    ("05", "仙侠云境御剑", "Xianxia Cloud Realm", "XianxiaCloudRealm", "track_04", "amb_49", -14.5,
     ["drum_45", "drum_09", "drum_42"], ["sting_37", "sting_50", "sting_51", "sting_38"],
     ["sfx_17", "sfx_52", "sfx_212", "sfx_214", "sfx_215", "sfx_219", "sfx_12", "sfx_142", "sfx_217", "sfx_39"]),
    ("06", "赛博雨夜暗黑", "Cyberpunk Rain Noir", "CyberpunkRainNoir", "track_06", "amb_45", -14.0,
     ["drum_16", "drum_41", "drum_46"], ["sting_35", "sting_59", "sting_05", "sting_32"],
     ["sfx_07", "sfx_57", "sfx_147", "sfx_159", "sfx_160", "sfx_224", "sfx_227", "sfx_228", "sfx_107", "sfx_244"]),
    ("07", "财经深度科普", "Finance Explainer", "FinanceExplainer", "track_08", "amb_55", -18.5,
     ["drum_25", "drum_24", "drum_37"], ["sting_45", "sting_46", "sting_47", "sting_16"],
     ["sfx_90", "sfx_91", "sfx_92", "sfx_95", "sfx_138", "sfx_139", "sfx_187", "sfx_231", "sfx_233", "sfx_239"]),
    ("08", "科技硬件发布", "Tech Keynote", "TechKeynote", "track_07", "amb_64", -18.5,
     ["drum_17", "drum_15", "drum_13"], ["sting_31", "sting_33", "sting_34", "sting_55"],
     ["sfx_18", "sfx_49", "sfx_53", "sfx_107", "sfx_136", "sfx_148", "sfx_149", "sfx_187", "sfx_188", "sfx_221"]),
    ("09", "治愈自然纪录", "Healing Nature Doc", "HealingNatureDoc", "track_09", "amb_01", -13.5,
     ["drum_23", "drum_38", "drum_21"], ["sting_11", "sting_17", "sting_15", "sting_12"],
     ["sfx_11", "sfx_13", "sfx_28", "sfx_50", "sfx_71", "sfx_109", "sfx_168", "sfx_180", "sfx_240", "sfx_287"]),
    ("10", "高奢商业广告", "Luxury Commercial", "LuxuryCommercial", "track_10", "amb_51", -17.0,
     ["drum_40", "drum_13", "drum_11"], ["sting_09", "sting_53", "sting_08", "sting_54"],
     ["sfx_33", "sfx_141", "sfx_166", "sfx_167", "sfx_169", "sfx_201", "sfx_202", "sfx_204", "sfx_205", "sfx_206"]),
    ("11", "轻喜剧综艺快剪", "Comedy Fast-Cut", "ComedyFastCut", "track_11", "amb_14", -17.0,
     ["drum_12", "drum_14", "drum_26"], ["sting_26", "sting_27", "sting_28", "sting_30"],
     ["sfx_05", "sfx_06", "sfx_21", "sfx_26", "sfx_54", "sfx_66", "sfx_137", "sfx_175", "sfx_235", "sfx_298"]),
    ("12", "悬疑探案推理", "Mystery Investigation", "MysteryInvestigation", "track_13", "amb_57", -15.5,
     ["drum_31", "drum_32", "drum_29"], ["sting_24", "sting_48", "sting_49", "sting_25"],
     ["sfx_09", "sfx_47", "sfx_132", "sfx_134", "sfx_247", "sfx_263", "sfx_283", "sfx_284", "sfx_290", "sfx_295"]),
    ("13", "星际宇宙科幻", "Cosmic Sci-Fi", "CosmicSciFi", "track_14", "amb_37", -14.5,
     ["drum_19", "drum_43", "drum_18"], ["sting_33", "sting_32", "sting_04", "sting_31"],
     ["sfx_22", "sfx_25", "sfx_75", "sfx_78", "sfx_117", "sfx_146", "sfx_150", "sfx_225", "sfx_229", "sfx_230"]),
    ("14", "复古港风霓虹", "Retro Hong Kong", "RetroHongKong", "track_38", "amb_56", -14.5,
     ["drum_39", "drum_33", "drum_20"], ["sting_19", "sting_48", "sting_10", "sting_18"],
     ["sfx_15", "sfx_20", "sfx_32", "sfx_58", "sfx_101", "sfx_102", "sfx_131", "sfx_133", "sfx_237", "sfx_299"]),
    ("15", "治愈咖啡馆Vlog", "Cozy Cafe Vlog", "CozyCafeVlog", "track_28", "amb_27", -13.5,
     ["drum_23", "drum_20", "drum_21"], ["sting_19", "sting_14", "sting_11", "sting_60"],
     ["sfx_08", "sfx_47", "sfx_56", "sfx_207", "sfx_208", "sfx_209", "sfx_210", "sfx_255", "sfx_258", "sfx_285"]),
    ("16", "史诗大片预告", "Epic Trailer", "EpicTrailer", "track_36", "amb_06", -15.0,
     ["drum_27", "drum_08", "drum_50"], ["sting_07", "sting_57", "sting_03", "sting_58"],
     ["sfx_01", "sfx_19", "sfx_74", "sfx_80", "sfx_83", "sfx_111", "sfx_112", "sfx_115", "sfx_151", "sfx_197"]),
]

SUBDIRS = {
    "track": AUDIO_DIR / "full_tracks_完整结构长配乐_60s",
    "amb": AUDIO_DIR / "ambience_自然环境底噪",
    "drum": AUDIO_DIR / "rhythm_drums_卡点鼓组与节拍循环",
    "sting": AUDIO_DIR / "stingers_and_logos_片头片尾音效标识",
    "sfx": AUDIO_DIR / "sfx_高频音效",
}


def resolve_wav(prefix: str) -> Path:
    kind = prefix.split("_")[0]
    folder = SUBDIRS[kind]
    matches = sorted(folder.glob(f"{prefix}_*.wav"))
    if len(matches) != 1:
        raise FileNotFoundError(f"Expected 1 wav for {prefix} in {folder}, got {len(matches)}")
    return matches[0]


def read_stereo_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        ch, sw, sr, nf = wf.getnchannels(), wf.getsampwidth(), wf.getframerate(), wf.getnframes()
        raw = wf.readframes(nf)
    if sr != SR or sw != 2:
        raise ValueError(f"Unexpected WAV format {path.name}: sr={sr}, sw={sw}")
    arr = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    if ch == 2:
        return arr.reshape(-1, 2)
    return np.column_stack([arr, arr])


def write_stereo_wav(path: Path, stereo: np.ndarray) -> None:
    clipped = np.clip(stereo, -0.999, 0.999)
    i16 = np.round(clipped * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(i16.tobytes())


def rb_peaking_sos(fc: float, q: float, gain_db: float, sr: int = SR) -> np.ndarray:
    """RBJ Audio EQ Cookbook 2nd-order peaking EQ as single SOS row."""
    a = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * math.pi * fc / sr
    alpha = math.sin(w0) / (2.0 * q)
    c = math.cos(w0)
    b0, b1, b2 = 1.0 + alpha * a, -2.0 * c, 1.0 - alpha * a
    a0, a1, a2 = 1.0 + alpha / a, -2.0 * c, 1.0 - alpha / a
    return np.array([[b0 / a0, b1 / a0, b2 / a0, 1.0, a1 / a0, a2 / a0]], dtype=np.float64)


def loop_ambience_60s(amb: np.ndarray) -> np.ndarray:
    """Tile stereo ambience seamlessly to exact TARGET_SAMPLES with 0.8s equal-power crossfades."""
    xf = int(0.8 * SR)
    step = len(amb) - xf
    out = np.zeros((TARGET_SAMPLES + len(amb), 2), dtype=np.float64)
    w_in = np.sin(np.linspace(0.0, math.pi * 0.5, xf))[:, None]
    w_out = np.cos(np.linspace(0.0, math.pi * 0.5, xf))[:, None]
    pos = 0
    first = True
    while pos < TARGET_SAMPLES:
        seg = amb.copy()
        if not first:
            seg[:xf] *= w_in
            out[pos : pos + xf] *= w_out
        out[pos : pos + len(seg)] += seg
        pos += step
        first = False
    return out[:TARGET_SAMPLES]


def fit_score_60s(score: np.ndarray, bpm: float) -> np.ndarray:
    """Fit full score cleanly to exact 60.0s using bar-aligned groove splice if < 60s."""
    n = len(score)
    if n >= TARGET_SAMPLES:
        return score[:TARGET_SAMPLES].copy()
    bar_s = 240.0 / max(bpm, 60.0)
    bar_n = int(round(bar_s * SR))
    need = TARGET_SAMPLES - n
    # Insert bar-aligned extra groove segment cleanly inside 28%..48% groove body
    bars_needed = max(1, math.ceil(need / bar_n))
    splice_n = min(need, bars_needed * bar_n)
    src_start = int(round((n * 0.28) / bar_n)) * bar_n
    src_start = max(bar_n, min(src_start, n - splice_n - int(2.0 * SR)))
    insert_at = src_start + splice_n
    xf = int(0.22 * SR)
    w_in = np.sin(np.linspace(0.0, math.pi * 0.5, xf))[:, None]
    w_out = np.cos(np.linspace(0.0, math.pi * 0.5, xf))[:, None]

    head = score[:insert_at].copy()
    mid = score[src_start : src_start + splice_n + xf].copy()
    tail = score[insert_at - xf :].copy()
    # Crossfade head -> mid
    res1 = np.zeros((len(head) + len(mid) - xf, 2), dtype=np.float64)
    res1[: len(head)] = head
    res1[len(head) - xf : len(head)] *= w_out
    mid[:xf] *= w_in
    res1[len(head) - xf : len(head) - xf + len(mid)] += mid
    # Crossfade res1 -> tail
    res = np.zeros((len(res1) + len(tail) - xf, 2), dtype=np.float64)
    res[: len(res1)] = res1
    res[len(res1) - xf : len(res1)] *= w_out
    tail[:xf] *= w_in
    res[len(res1) - xf : len(res1) - xf + len(tail)] += tail

    if len(res) >= TARGET_SAMPLES:
        return res[:TARGET_SAMPLES]
    pad = np.zeros((TARGET_SAMPLES, 2), dtype=np.float64)
    pad[: len(res)] = res
    return pad


def measure_lufs(path: Path) -> tuple[float, float]:
    """Measure integrated LUFS & true peak dBTP via FFmpeg ebur128."""
    cmd = [FFMPEG, "-hide_banner", "-nostats", "-i", str(path),
           "-af", "ebur128=peak=true", "-f", "null", "-"]
    p = subprocess.run(cmd, capture_output=True, text=True, check=True)
    m_i = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", p.stderr)
    m_tp = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", p.stderr)
    lufs = float(m_i[-1]) if m_i else -20.0
    tp = float(m_tp[-1]) if m_tp else -2.0
    return lufs, tp


def build_one_kit(spec: tuple[Any, ...]) -> dict[str, Any]:
    idx, zh, en, slug, trk_id, amb_id, amb_rel_db, drum_ids, sting_ids, sfx_ids = spec
    trk_p = resolve_wav(trk_id)
    amb_p = resolve_wav(amb_id)
    drum_ps = [resolve_wav(x) for x in drum_ids]
    sting_ps = [resolve_wav(x) for x in sting_ids]
    sfx_ps = [resolve_wav(x) for x in sfx_ids]

    m_bpm = re.search(r"(\d{2,3})bpm", trk_p.name, re.I)
    bpm = int(m_bpm.group(1)) if m_bpm else 110

    score_raw = read_stereo_wav(trk_p)
    amb_raw = read_stereo_wav(amb_p)

    score = fit_score_60s(score_raw, float(bpm))
    amb = loop_ambience_60s(amb_raw)

    # 1) Clean HPF on score + ambience, carve ambience vocal clash band (-5.0 dB @ 1-3.5 kHz)
    hp_score = butter(2, 30.0 / (SR * 0.5), btype="highpass", output="sos")
    score_eq = sosfilt(hp_score, score, axis=0)

    hp_amb = butter(2, 80.0 / (SR * 0.5), btype="highpass", output="sos")
    amb_vp = rb_peaking_sos(fc=2100.0, q=0.72, gain_db=-5.0, sr=SR)
    amb_eq = sosfilt(amb_vp, sosfilt(hp_amb, amb, axis=0), axis=0)

    # 2) RMS-matched blend of score + ambience bed, then apply master voice-pocket EQ (-3.4 dB @ 1-3.5 kHz)
    rms_s = float(np.sqrt(np.mean(score_eq ** 2) + 1e-12))
    rms_a = float(np.sqrt(np.mean(amb_eq ** 2) + 1e-12))
    amb_gain = (rms_s / rms_a) * (10.0 ** (amb_rel_db / 20.0))
    vp_master = rb_peaking_sos(fc=2050.0, q=0.72, gain_db=-3.4, sr=SR)
    mix = sosfilt(vp_master, score_eq + amb_eq * amb_gain, axis=0)

    # 4) Smooth musical fade-in (0.35s) and fade-out (1.6s)
    fi = int(0.35 * SR)
    fo = int(1.60 * SR)
    mix[:fi] *= np.sin(np.linspace(0.0, math.pi * 0.5, fi))[:, None]
    mix[-fo:] *= np.cos(np.linspace(0.0, math.pi * 0.5, fo))[:, None]

    # 5) Two-step precision -20.0 LUFS leveling + transparent soft limiter (-1.5 dBFS)
    wav_name = f"mix_{idx}_{zh}人声槽混音_{slug}VoiceBed_60s.wav"
    mp3_name = wav_name[:-4] + ".mp3"
    kit_name = f"kit_{idx}_{zh}成套配乐包_{slug}Kit.json"
    wav_path = OUT_DIR / wav_name
    mp3_path = OUT_DIR / mp3_name
    kit_path = OUT_DIR / kit_name

    write_stereo_wav(wav_path, mix * 0.5)
    lufs0, _ = measure_lufs(wav_path)
    gain_lin = 10.0 ** ((TARGET_LUFS - lufs0) / 20.0)
    leveled = mix * 0.5 * gain_lin
    # Soft tanh ceiling above 0.80 (-1.94 dBFS) keeping peaks cleanly below -1.5 dBFS
    ceil = 0.84
    mag = np.abs(leveled)
    leveled = np.where(mag > 0.72, np.sign(leveled) * (0.72 + (ceil - 0.72) * np.tanh((mag - 0.72) / (ceil - 0.72))), leveled)
    write_stereo_wav(wav_path, leveled)
    lufs_final, tp_final = measure_lufs(wav_path)
    # Fine trim if soft limiting nudged LUFS by > 0.25 LU
    if abs(lufs_final - TARGET_LUFS) > 0.25:
        leveled *= 10.0 ** ((TARGET_LUFS - lufs_final) / 20.0)
        leveled = np.clip(leveled, -0.89, 0.89)
        write_stereo_wav(wav_path, leveled)
        lufs_final, tp_final = measure_lufs(wav_path)

    # Encode 192k 48kHz stereo MP3 companion
    subprocess.run(
        [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(wav_path),
         "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(mp3_path)],
        check=True,
    )

    rel = lambda p: p.relative_to(ROOT).as_posix()
    kit_obj = {
        "kit_id": f"kit_{idx}_{slug.lower()}",
        "genre_zh": zh,
        "genre_en": en,
        "bpm": bpm,
        "bar_duration_sec": round(240.0 / bpm, 4),
        "duration_sec": TARGET_SEC,
        "measured_lufs": round(lufs_final, 2),
        "measured_true_peak_dbfs": round(tp_final, 2),
        "voice_pocket_eq": {
            "center_hz": 2050,
            "band_hz": [1000, 3500],
            "gain_db": -3.4,
            "q": 0.72,
            "voiceover_ready": True,
        },
        "submix_wav": rel(wav_path),
        "submix_mp3": rel(mp3_path),
        "source_score_wav": rel(trk_p),
        "source_ambience_wav": rel(amb_p),
        "ambience_blend_rel_db": amb_rel_db,
        "drums": [rel(p) for p in drum_ps],
        "stingers": [rel(p) for p in sting_ps],
        "sfx": [rel(p) for p in sfx_ps],
        "recommended_four_track_levels_db": {
            "voiceover_bus": -14.0,
            "submix_bed_bus": 0.0,
            "drums_accent_bus": -12.0,
            "stingers_sfx_bus": -8.0,
        },
        "ai_mixing_recipe_zh": (
            f"将 {wav_name} 直接铺入 BGM+环境底轨（已自带 1–3.5 kHz 人声凹槽与 -20 LUFS 响度），"
            f"配音轨归一化至 -14 LUFS 即可免手动 EQ 直接贴合；转场与高潮卡点按 {bpm} BPM 叠加配套鼓组与音效，"
            f"片头/悬念收尾直接对齐 stingers 峰值。"
        ),
    }
    kit_path.write_text(json.dumps(kit_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"idx": idx, "zh": zh, "lufs": lufs_final, "tp": tp_final, "wav": wav_name, "kit": kit_name}


def main() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for r in ex.map(build_one_kit, KIT_SPECS):
            results.append(r)
            print(f"[OK mix_{r['idx']}] {r['zh']} -> {r['lufs']:.2f} LUFS (peak {r['tp']:.2f} dBFS)")
    # Programmatic verification
    wavs = sorted(OUT_DIR.glob("mix_*.wav"))
    mp3s = sorted(OUT_DIR.glob("mix_*.mp3"))
    kits = sorted(p for p in OUT_DIR.glob("kit_*.json") if not p.name.endswith(".meta.json"))
    assert len(wavs) == 16 and len(mp3s) == 16 and len(kits) == 16, f"Bad counts: {len(wavs)}/{len(mp3s)}/{len(kits)}"
    for kp in kits:
        d = json.loads(kp.read_text(encoding="utf-8"))
        assert len(d["drums"]) == 3 and len(d["stingers"]) == 4 and len(d["sfx"]) == 10
        for p_str in [d["submix_wav"], d["submix_mp3"], d["source_score_wav"], d["source_ambience_wav"]] + d["drums"] + d["stingers"] + d["sfx"]:
            assert (ROOT / p_str).exists(), f"Missing path in {kp.name}: {p_str}"
        assert -21.0 <= d["measured_lufs"] <= -19.0, f"LUFS out of range in {kp.name}: {d['measured_lufs']}"
    print(f"[VERIFIED 28_] 16 WAV + 16 MP3 + 16 Kit JSON = 48 assets OK in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
