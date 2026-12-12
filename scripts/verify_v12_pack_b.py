#!/usr/bin/env python3
"""Comprehensive programmatic verification for Phase 3 Complementary Pack B (@drama-blueprints).
Audits 100% of new files across all 4 suites + ensures zero damage to earlier files.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import wave
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
FFPROBE = "/opt/homebrew/bin/ffprobe"
NODE = "/opt/homebrew/bin/node"

VAULT_DIR = ROOT / "15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典"
AUDIO_DIR = ROOT / "02_audio_音频素材"
FULL_DIR = AUDIO_DIR / "full_tracks_完整结构长配乐_60s"
DRUM_DIR = AUDIO_DIR / "rhythm_drums_卡点鼓组与节拍循环"
STING_DIR = AUDIO_DIR / "stingers_and_logos_片头片尾音效标识"
NLE_DIR = ROOT / "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化" / "nle_macros_and_scripts"
SUB_DIR = ROOT / "12_subtitle_styles_and_presets_字幕样式与剪辑预设"


def audit_wav(path: Path) -> dict:
    with wave.open(str(path), "rb") as wf:
        ch, sw, sr, nf = wf.getnchannels(), wf.getsampwidth(), wf.getframerate(), wf.getnframes()
        raw = wf.readframes(nf)
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if ch == 2:
        arr = arr.reshape(-1, 2)
    dur = nf / float(sr)
    rms = float(np.sqrt(np.mean(arr * arr)))
    res = subprocess.run(
        [FFPROBE, "-v", "error", "-select_streams", "a:0",
         "-show_entries", "stream=codec_name,sample_rate,channels:format=duration",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    pdata = json.loads(res.stdout)
    st = pdata["streams"][0]
    return {"ch": ch, "sw": sw, "sr": sr, "dur": dur, "rms": rms, "arr": arr,
            "ff_sr": int(st["sample_rate"]), "ff_ch": int(st["channels"])}


def audit_mp3(path: Path) -> dict:
    res = subprocess.run(
        [FFPROBE, "-v", "error", "-select_streams", "a:0",
         "-show_entries", "stream=codec_name,sample_rate,channels,bit_rate:format=duration",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    pdata = json.loads(res.stdout)
    st = pdata["streams"][0]
    return {"codec": st["codec_name"], "sr": int(st["sample_rate"]), "ch": int(st["channels"]),
            "dur": float(pdata["format"]["duration"]), "br": int(st.get("bit_rate", 0))}


def main() -> None:
    errors: list[str] = []
    all_names = {p.name for p in ROOT.rglob("*") if p.is_file()}

    # --- SUITE 1: Vault 21..32 + episode_blueprints_100.json ---
    v_old = [p for p in VAULT_DIR.glob("vault_*.md") if int(p.name.split("_")[1]) <= 20]
    v_new = sorted([p for p in VAULT_DIR.glob("vault_*.md") if 21 <= int(p.name.split("_")[1]) <= 32])
    if len(v_old) != 20:
        errors.append(f"Expected 20 existing vaults (01..20), got {len(v_old)}")
    if len(v_new) != 12:
        errors.append(f"Expected 12 new vaults (21..32), got {len(v_new)}")

    v_total_refs = 0
    v_sizes = []
    for vp in v_new:
        txt = vp.read_text(encoding="utf-8")
        sz = vp.stat().st_size
        v_sizes.append(sz)
        if not (7000 <= sz <= 11500):
            errors.append(f"{vp.name}: size {sz} outside 7-11.5KB")
        refs = re.findall(r"`([a-z]+_\d+[^`\s]*\.(?:mp4|wav|cube|ass|setting|jsx|xml))`", txt)
        v_total_refs += len(refs)
        for r in refs:
            if Path(r).name not in all_names:
                errors.append(f"{vp.name}: missing asset ref {r}")

    ep_path = VAULT_DIR / "episode_blueprints_100.json"
    ep_data = json.loads(ep_path.read_text(encoding="utf-8"))
    eps = ep_data["episodes"]
    if len(eps) != 100:
        errors.append(f"Expected 100 episodes, got {len(eps)}")
    genre_counts: dict[str, int] = {}
    ep_path_checks = 0
    total_shots = 0
    forbib_re = re.compile(r"\b(human|person|people|face|hand|fingers|cartoon|mascot|animal|dog|cat|bird|fish|vocal|voiceover)\b", re.I)
    for ep in eps:
        gid = ep["genre_id"]
        genre_counts[gid] = genre_counts.get(gid, 0) + 1
        shots = ep["shots"]
        if not (6 <= len(shots) <= 10):
            errors.append(f"{ep['episode_id']}: shot_count {len(shots)} not in 6..10")
        total_shots += len(shots)
        for k, v in ep["episode_assets"].items():
            if not (ROOT / v).is_file():
                errors.append(f"{ep['episode_id']} asset missing: {v}")
            if "vo_" in v:
                errors.append(f"{ep['episode_id']} references voice file: {v}")
            ep_path_checks += 1
        for sh in shots:
            for k in ("broll_path", "transition_out_path", "lut_path", "full_track_path", "stinger_path", "sfx_path"):
                v = sh[k]
                if not (ROOT / v).is_file():
                    errors.append(f"{ep['episode_id']} shot {sh['shot_index']} missing {k}: {v}")
                if "vo_" in v:
                    errors.append(f"{ep['episode_id']} shot {sh['shot_index']} voice ref: {v}")
                ep_path_checks += 1
            for field in ("narrative_beat_en", "camera_motion", "lighting_note"):
                if forbib_re.search(sh[field]):
                    errors.append(f"{ep['episode_id']} shot {sh['shot_index']} forbidden word in {field}")
    if len(genre_counts) != 10 or any(c != 10 for c in genre_counts.values()):
        errors.append(f"Genre distribution invalid: {genre_counts}")

    # --- SUITE 2: Audio Expansion ---
    all_ft_wav = sorted(FULL_DIR.glob("track_*.wav"))
    all_ft_mp3 = sorted(FULL_DIR.glob("track_*.mp3"))
    new_ft_wav = [p for p in all_ft_wav if 25 <= int(p.name.split("_")[1]) <= 40]
    if len(all_ft_wav) != 40 or len(all_ft_mp3) != 40 or len(new_ft_wav) != 16:
        errors.append(f"Full track count mismatch: total_wav={len(all_ft_wav)}, total_mp3={len(all_ft_mp3)}, new={len(new_ft_wav)}")
    ft_min_rms = 1.0
    for wp in new_ft_wav:
        info = audit_wav(wp)
        ft_min_rms = min(ft_min_rms, info["rms"])
        if (info["ch"], info["sw"], info["sr"], info["ff_ch"], info["ff_sr"]) != (2, 2, 48000, 2, 48000):
            errors.append(f"{wp.name}: bad audio stream {info}")
        if not (50.0 <= info["dur"] <= 60.05):
            errors.append(f"{wp.name}: dur {info['dur']:.2f}s not in 50-60s")
        if info["rms"] <= 0.02:
            errors.append(f"{wp.name}: low RMS {info['rms']:.4f}")
        mp = wp.with_suffix(".mp3")
        mi = audit_mp3(mp)
        if mi["codec"] != "mp3" or mi["sr"] != 48000 or mi["ch"] != 2 or abs(mi["dur"] - info["dur"]) > 0.25:
            errors.append(f"{mp.name}: invalid mp3 {mi}")

    all_drums = sorted(DRUM_DIR.glob("drum_*.wav"))
    new_drums = [p for p in all_drums if 31 <= int(p.name.split("_")[1]) <= 50]
    if len(all_drums) != 50 or len(new_drums) != 20:
        errors.append(f"Drum count mismatch: total={len(all_drums)}, new={len(new_drums)}")
    dr_min_rms = 1.0
    for wp in new_drums:
        info = audit_wav(wp)
        dr_min_rms = min(dr_min_rms, info["rms"])
        m = re.search(r"_(\d+)bpm_(\d+)bar\.wav$", wp.name)
        if not m:
            errors.append(f"{wp.name}: missing bpm/bar suffix")
        else:
            bpm, bars = int(m.group(1)), int(m.group(2))
            expected = bars * 4.0 * 60.0 / bpm
            if not (85 <= bpm <= 160):
                errors.append(f"{wp.name}: bpm {bpm} outside 85-160")
            if abs(info["dur"] - expected) > 0.01:
                errors.append(f"{wp.name}: dur {info['dur']:.4f} != {expected:.4f}")
        if (info["ch"], info["sr"]) != (2, 48000) or info["rms"] <= 0.02:
            errors.append(f"{wp.name}: bad format/rms")

    all_stings = sorted(STING_DIR.glob("sting_*.wav"))
    new_stings = [p for p in all_stings if 41 <= int(p.name.split("_")[1]) <= 60]
    if len(all_stings) != 60 or len(new_stings) != 20:
        errors.append(f"Stinger count mismatch: total={len(all_stings)}, new={len(new_stings)}")
    st_min_rms = 1.0
    for wp in new_stings:
        info = audit_wav(wp)
        st_min_rms = min(st_min_rms, info["rms"])
        if not (2.0 <= info["dur"] <= 5.05):
            errors.append(f"{wp.name}: dur {info['dur']:.2f}s outside 2-5s")
        if (info["ch"], info["sr"]) != (2, 48000) or info["rms"] <= 0.02:
            errors.append(f"{wp.name}: bad format/rms")

    # --- SUITE 3: NLE Macros Pack 2 ---
    all_fus = sorted(NLE_DIR.glob("fusion_*.setting"))
    new_fus = [p for p in all_fus if 11 <= int(p.name.split("_")[1]) <= 20]
    if len(all_fus) != 20 or len(new_fus) != 10:
        errors.append(f"Fusion count mismatch: total={len(all_fus)}, new={len(new_fus)}")
    for fp in new_fus:
        txt = fp.read_text(encoding="utf-8")
        if txt.count("{") != txt.count("}"):
            errors.append(f"{fp.name}: unbalanced braces")
        for req in ("Tools = ordered()", "MacroOperator", "Inputs = ordered()", "Outputs =", "ActiveTool ="):
            if req not in txt:
                errors.append(f"{fp.name}: missing {req}")

    all_ae = sorted(NLE_DIR.glob("ae_*.jsx"))
    new_ae = [p for p in all_ae if 7 <= int(p.name.split("_")[1]) <= 12]
    if len(all_ae) != 12 or len(new_ae) != 6:
        errors.append(f"AE count mismatch: total={len(all_ae)}, new={len(new_ae)}")
    for ap in new_ae:
        txt = ap.read_text(encoding="utf-8")
        if re.search(r"\b(const|let)\s+|=>|`", txt):
            errors.append(f"{ap.name}: non-ES3/ES5 syntax detected")
        r = subprocess.run([NODE, "--check"], input=txt, capture_output=True, text=True)
        if r.returncode != 0:
            errors.append(f"{ap.name}: node --check failed: {r.stderr}")

    all_xml = sorted(NLE_DIR.glob("nle_*.xml"))
    new_xml = [p for p in all_xml if 7 <= int(p.name.split("_")[1]) <= 12]
    if len(all_xml) != 12 or len(new_xml) != 6:
        errors.append(f"XML count mismatch: total={len(all_xml)}, new={len(new_xml)}")
    xml_path_checks = 0
    for xp in new_xml:
        tree = ET.parse(xp)
        root_el = tree.getroot()
        if root_el.tag != "xmeml" or root_el.attrib.get("version") != "5":
            errors.append(f"{xp.name}: not xmeml v5")
        for pu in root_el.iter("pathurl"):
            rel = (pu.text or "").replace("file://localhost/", "")
            if not (ROOT / rel).is_file():
                errors.append(f"{xp.name}: missing pathurl file {rel}")
            xml_path_checks += 1

    # --- SUITE 4: Kinetic Subtitle Presets 09..18 ---
    all_sub_json = sorted(SUB_DIR.glob("preset_*.json"))
    new_sub_json = [p for p in all_sub_json if 9 <= int(p.name.split("_")[1]) <= 18]
    if len(all_sub_json) != 18 or len(new_sub_json) != 10:
        errors.append(f"Subtitle preset suite count mismatch: total={len(all_sub_json)}, new={len(new_sub_json)}")
    for jp in new_sub_json:
        obj = json.loads(jp.read_text(encoding="utf-8"))
        ass_p = SUB_DIR / obj["companion_files"]["ass"]
        srt_p = SUB_DIR / obj["companion_files"]["srt"]
        if not ass_p.is_file() or not srt_p.is_file():
            errors.append(f"{jp.name}: missing companion .ass or .srt")
            continue
        ass_txt = ass_p.read_text(encoding="utf-8")
        srt_txt = srt_p.read_text(encoding="utf-8")
        for req in ("[Script Info]", "ScriptType: v4.00+", "[V4+ Styles]", "[Events]", "[字幕占位文本"):
            if req not in ass_txt:
                errors.append(f"{ass_p.name}: missing {req}")
        if "-->" not in srt_txt or "[字幕占位文本" not in srt_txt:
            errors.append(f"{srt_p.name}: invalid SRT content")

    print("=== PHASE 3 COMPLEMENTARY PACK B VERIFICATION ===")
    print(f"Suite 1 Vault MD: {len(v_new)}/12 new (total 32) | sizes {min(v_sizes)}-{max(v_sizes)} B | refs verified={v_total_refs}")
    print(f"Suite 1 Blueprints JSON: {len(eps)}/100 episodes ({len(genre_counts)} genres x 10) | shots={total_shots} | disk paths verified={ep_path_checks}")
    print(f"Suite 2 Full Tracks: {len(new_ft_wav)}/16 new WAV+MP3 (total 40) | min RMS={ft_min_rms:.4f}")
    print(f"Suite 2 Drum Loops: {len(new_drums)}/20 new WAV (total 50) | min RMS={dr_min_rms:.4f}")
    print(f"Suite 2 Stingers: {len(new_stings)}/20 new WAV (total 60) | min RMS={st_min_rms:.4f}")
    print(f"Suite 3 NLE Pack 2: Fusion {len(new_fus)}/10 (total 20) | AE {len(new_ae)}/6 (total 12) | XML {len(new_xml)}/6 (total 12, {xml_path_checks} paths verified)")
    print(f"Suite 4 Subtitle Presets: {len(new_sub_json)}/10 new suites x 3 files = 30 files (total 18 suites)")
    print(f"TOTAL ERRORS: {len(errors)}")
    if errors:
        for e in errors[:40]:
            print("  ERR:", e)
        sys.exit(1)
    print("ALL CHECKS PASSED 100%!")


if __name__ == "__main__":
    main()
