#!/usr/bin/env python3
"""Programmatic verification for V11 Complementary Audio Master Upgrade.
Audits 100% of new WAVs (154 files) and MP3s (24 files) plus untouched existing counts.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
AUDIO_ROOT = ROOT / "02_audio_音频素材"
FFPROBE = "/opt/homebrew/bin/ffprobe"

FULL_DIR = AUDIO_ROOT / "full_tracks_完整结构长配乐_60s"
DRUM_DIR = AUDIO_ROOT / "rhythm_drums_卡点鼓组与节拍循环"
STING_DIR = AUDIO_ROOT / "stingers_and_logos_片头片尾音效标识"
SFX_DIR = AUDIO_ROOT / "sfx_高频音效"
BGM_DIR = AUDIO_ROOT / "bgm_背景音乐"
AMB_DIR = AUDIO_ROOT / "ambience_自然环境底噪"
VO_DIR = AUDIO_ROOT / "vo_配音钩子模板"


def audit_wav(path: Path) -> dict:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        sr = wf.getframerate()
        nf = wf.getnframes()
        raw = wf.readframes(nf)
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if ch == 2:
        arr = arr.reshape(-1, 2)
    dur = nf / float(sr)
    rms = float(np.sqrt(np.mean(arr * arr)))
    peak = float(np.max(np.abs(arr))) if arr.size else 0.0
    return {"ch": ch, "sw": sw, "sr": sr, "dur": dur, "rms": rms, "peak": peak, "arr": arr}


def audit_mp3(path: Path) -> dict:
    cmd = [
        FFPROBE, "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=codec_name,sample_rate,channels,bit_rate:format=duration,size",
        "-of", "json", str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    st = data["streams"][0]
    fmt = data["format"]
    return {
        "codec": st["codec_name"],
        "sr": int(st["sample_rate"]),
        "ch": int(st["channels"]),
        "br": int(st.get("bit_rate", 0)),
        "dur": float(fmt["duration"]),
        "size": int(fmt["size"]),
    }


def main() -> None:
    errors: list[str] = []

    # 1. Check untouched existing audio dirs
    bgm_wavs = sorted(BGM_DIR.glob("*.wav"))
    bgm_mp3s = sorted(BGM_DIR.glob("*.mp3"))
    amb_wavs = sorted(AMB_DIR.glob("*.wav"))
    vo_mp3s = sorted(VO_DIR.glob("*.mp3"))
    if len(bgm_wavs) != 80 or len(bgm_mp3s) != 80:
        errors.append(f"BGM count mismatch: {len(bgm_wavs)} wav, {len(bgm_mp3s)} mp3")
    if len(amb_wavs) != 70:
        errors.append(f"AMB count mismatch: {len(amb_wavs)}")
    if len(vo_mp3s) != 4:
        errors.append(f"VO count mismatch: {len(vo_mp3s)}")

    # 2. Audit full_tracks (24 WAV + 24 MP3)
    ft_wavs = sorted(FULL_DIR.glob("track_*.wav"))
    ft_mp3s = sorted(FULL_DIR.glob("track_*.mp3"))
    if len(ft_wavs) != 24 or len(ft_mp3s) != 24:
        errors.append(f"full_tracks count mismatch: {len(ft_wavs)} wav, {len(ft_mp3s)} mp3")
    ft_min_rms, ft_durs = 1.0, []
    for wp in ft_wavs:
        info = audit_wav(wp)
        ft_min_rms = min(ft_min_rms, info["rms"])
        ft_durs.append(info["dur"])
        if (info["ch"], info["sw"], info["sr"]) != (2, 2, 48000):
            errors.append(f"{wp.name}: bad format {info['ch']}ch {info['sw']}B {info['sr']}Hz")
        if not (48.0 <= info["dur"] <= 60.05):
            errors.append(f"{wp.name}: duration {info['dur']:.2f}s out of 48-60s")
        if info["rms"] <= 0.02:
            errors.append(f"{wp.name}: low RMS {info['rms']:.4f}")
        # Verify clean tail fade at end (last 0.1s quieter than climax 36-48s)
        arr = info["arr"]
        climax_rms = float(np.sqrt(np.mean(arr[int(36 * 48000):int(46 * 48000)] ** 2)))
        end_rms = float(np.sqrt(np.mean(arr[-int(0.15 * 48000):] ** 2)))
        if end_rms >= climax_rms * 0.5:
            errors.append(f"{wp.name}: tail not faded cleanly (end={end_rms:.4f}, climax={climax_rms:.4f})")
        mp = wp.with_suffix(".mp3")
        if not mp.exists():
            errors.append(f"Missing MP3: {mp.name}")
        else:
            mi = audit_mp3(mp)
            if mi["codec"] != "mp3" or mi["sr"] != 48000 or mi["ch"] != 2:
                errors.append(f"{mp.name}: bad MP3 stream {mi}")
            if abs(mi["dur"] - info["dur"]) > 0.25:
                errors.append(f"{mp.name}: dur mismatch wav={info['dur']:.2f} mp3={mi['dur']:.2f}")

    # 3. Audit rhythm_drums (30 WAV)
    dr_wavs = sorted(DRUM_DIR.glob("drum_*.wav"))
    if len(dr_wavs) != 30:
        errors.append(f"rhythm_drums count mismatch: {len(dr_wavs)}")
    dr_min_rms, dr_durs = 1.0, []
    for wp in dr_wavs:
        info = audit_wav(wp)
        dr_min_rms = min(dr_min_rms, info["rms"])
        dr_durs.append(info["dur"])
        if (info["ch"], info["sw"], info["sr"]) != (2, 2, 48000):
            errors.append(f"{wp.name}: bad format")
        if not (7.99 <= info["dur"] <= 16.01):
            errors.append(f"{wp.name}: dur {info['dur']:.3f}s out of 8-16s")
        m = re.search(r"_(\d+)bpm_(\d+)bar", wp.name)
        if m:
            bpm, bars = int(m.group(1)), int(m.group(2))
            exp_d = bars * 4.0 * 60.0 / bpm
            if abs(info["dur"] - exp_d) > 0.002:
                errors.append(f"{wp.name}: bar math mismatch got={info['dur']:.4f} exp={exp_d:.4f}")
        if info["rms"] <= 0.02:
            errors.append(f"{wp.name}: low RMS {info['rms']:.4f}")

    # 4. Audit stingers_and_logos (40 WAV)
    st_wavs = sorted(STING_DIR.glob("sting_*.wav"))
    if len(st_wavs) != 40:
        errors.append(f"stingers count mismatch: {len(st_wavs)}")
    st_min_rms, st_durs = 1.0, []
    for wp in st_wavs:
        info = audit_wav(wp)
        st_min_rms = min(st_min_rms, info["rms"])
        st_durs.append(info["dur"])
        if (info["ch"], info["sw"], info["sr"]) != (2, 2, 48000):
            errors.append(f"{wp.name}: bad format")
        if not (1.99 <= info["dur"] <= 5.01):
            errors.append(f"{wp.name}: dur {info['dur']:.2f}s out of 2-5s")
        if info["rms"] <= 0.02:
            errors.append(f"{wp.name}: low RMS {info['rms']:.4f}")

    # 5. Audit SFX (300 total, 60 new sfx_241..sfx_300)
    all_sfx = sorted(SFX_DIR.glob("sfx_*.wav"))
    new_sfx = [p for p in all_sfx if 241 <= int(p.name.split("_")[1]) <= 300]
    if len(all_sfx) != 300 or len(new_sfx) != 60:
        errors.append(f"SFX count mismatch: total={len(all_sfx)} new(241..300)={len(new_sfx)}")
    sfx_min_rms, sfx_durs = 1.0, []
    low_rms_sfx = []
    for wp in new_sfx:
        info = audit_wav(wp)
        sfx_min_rms = min(sfx_min_rms, info["rms"])
        sfx_durs.append(info["dur"])
        if (info["ch"], info["sw"], info["sr"]) != (2, 2, 48000):
            errors.append(f"{wp.name}: bad format")
        if info["rms"] <= 0.02:
            low_rms_sfx.append((wp.name, info["rms"], info["dur"]))
            errors.append(f"{wp.name}: low RMS {info['rms']:.4f}")

    total_new_bytes = sum(p.stat().st_size for p in (ft_wavs + ft_mp3s + dr_wavs + st_wavs + new_sfx))
    print("=== V11 AUDIO VERIFICATION SUMMARY ===")
    print(f"full_tracks : {len(ft_wavs)} WAV + {len(ft_mp3s)} MP3 | dur {min(ft_durs):.1f}-{max(ft_durs):.1f}s | min_rms={ft_min_rms:.4f}")
    print(f"rhythm_drums: {len(dr_wavs)} WAV | dur {min(dr_durs):.3f}-{max(dr_durs):.3f}s | min_rms={dr_min_rms:.4f}")
    print(f"stingers    : {len(st_wavs)} WAV | dur {min(st_durs):.2f}-{max(st_durs):.2f}s | min_rms={st_min_rms:.4f}")
    print(f"sfx_241..300: {len(new_sfx)} new WAV (total SFX={len(all_sfx)}) | dur {min(sfx_durs):.2f}-{max(sfx_durs):.2f}s | min_rms={sfx_min_rms:.4f}")
    print(f"Untouched   : BGM={len(bgm_wavs)}+{len(bgm_mp3s)}, AMB={len(amb_wavs)}, VO={len(vo_mp3s)}")
    print(f"Total new   : {len(ft_wavs)+len(ft_mp3s)+len(dr_wavs)+len(st_wavs)+len(new_sfx)} files ({total_new_bytes / (1024**2):.1f} MB)")
    if low_rms_sfx:
        print("Low RMS SFX:", low_rms_sfx)
    if errors:
        print(f"FAILED with {len(errors)} error(s):")
        for e in errors[:30]:
            print("  -", e)
        sys.exit(1)
    print("ALL V11 AUDIO CHECKS PASSED (exit code 0)")


if __name__ == "__main__":
    main()
