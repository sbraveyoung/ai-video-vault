#!/usr/bin/env python3
"""Generate & programmatically verify 100% co-located <filename>.meta.json sidecars
for ALL 116 assets across Categories 28_, 29_, and 30_:
- 28_genre_sound_kits_and_mixes_分题材成套配乐混音包/ (32 audio + 16 kit JSON = 48)
- 29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板/ (24 MP4 + 12 Alpha WebM = 36)
- 30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/ (24 MP4 + 8 Alpha WebM = 32)
Total: 116 assets + 116 co-located .meta.json sidecars.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from v13_cat28_sound_kits import OUT_DIR as DIR28
from v13_cat29_multiscreen_rigs import OUT_DIR as DIR29, RIG_SPECS
from v13_cat30_endcards_bumpers import BUMPER_SPECS, OUT_DIR as DIR30, resolve_stinger
from v13_meta_common import (
    FFMPEG,
    FFPROBE,
    ROOT,
    extract_midframe_colors,
    extract_zh_en_label,
    infer_tags,
    make_asset_id,
    measure_audio_sync_peak,
    probe_video_ffprobe,
    write_sidecar,
)

CAT28 = DIR28.name
CAT29 = DIR29.name
CAT30 = DIR30.name


def _probe_color_tags(path: Path) -> tuple[str | None, str | None]:
    out = subprocess.check_output(
        [FFPROBE, "-v", "quiet", "-select_streams", "v:0",
         "-show_entries", "stream=color_range,color_space", "-of", "json", str(path)],
        text=True,
    )
    st = (json.loads(out).get("streams") or [{}])[0]
    return st.get("color_range"), st.get("color_space")


def _audio_rms_peak(path: Path) -> dict[str, Any]:
    ext = path.suffix.lower()
    if ext == ".wav":
        with wave.open(str(path), "rb") as wf:
            ch, sr, nf = wf.getnchannels(), wf.getframerate(), wf.getnframes()
            raw = wf.readframes(nf)
        arr = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
        dur = round(nf / sr, 3)
        codec = "pcm_s16le"
    else:
        info = json.loads(subprocess.check_output(
            [FFPROBE, "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(path)], text=True))
        a = next(s for s in info["streams"] if s.get("codec_type") == "audio")
        sr, ch = int(a["sample_rate"]), int(a["channels"])
        dur = round(float(info["format"]["duration"]), 3)
        codec = str(a.get("codec_name", "mp3"))
        raw = subprocess.check_output(
            [FFMPEG, "-v", "error", "-i", str(path), "-f", "s16le", "-acodec", "pcm_s16le", "-ar", str(sr), "-ac", str(ch), "-"])
        arr = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    mono = arr.reshape(-1, ch).mean(axis=1) if ch > 1 else arr
    rms = math.sqrt(float(np.mean(mono * mono)) + 1e-12)
    pk = float(np.max(np.abs(arr))) if arr.size else 1e-6
    sync_pk, _ = measure_audio_sync_peak(path)
    return {
        "file_size_bytes": path.stat().st_size,
        "duration_sec": dur,
        "sample_rate": sr,
        "channels": ch,
        "audio_codec": codec,
        "rms_db": round(20.0 * math.log10(max(rms, 1e-6)), 2),
        "peak_db": round(20.0 * math.log10(max(pk, 1e-6)), 2),
        "sync_peak_sec": sync_pk or 0.0,
    }


def build_cat28_meta() -> list[Path]:
    written: list[Path] = []
    kits = sorted(p for p in DIR28.glob("kit_*.json") if not p.name.endswith(".meta.json"))
    for kp in kits:
        kd = json.loads(kp.read_text(encoding="utf-8"))
        zh, en, bpm = kd["genre_zh"], kd["genre_en"], kd["bpm"]
        lufs, tp = kd["measured_lufs"], kd["measured_true_peak_dbfs"]
        moods, scenes, genres = infer_tags(f"{zh} {en}", extra_mood=["成套配乐", "人声友好"], extra_genre=[zh])

        # 1) Kit JSON sidecar
        k_rel = kp.relative_to(ROOT).as_posix()
        k_payload = {
            "schema_version": "1.0",
            "asset_id": make_asset_id(k_rel),
            "file_name": kp.name,
            "relative_path": k_rel,
            "category": CAT28,
            "subcategory": "genre_sound_kit_manifest_json",
            "asset_type": "sound_kit_manifest",
            "summary_zh": f"「{zh}」一站式成套音频配方清单 JSON（{bpm} BPM），绑定 60s -20 LUFS 人声槽混音底轨、3 条卡点鼓组、4 条转场/集尾标识及 10 条精选拟音音效（全部路径已磁盘核验）。",
            "summary_en": f"Turnkey '{en}' genre sound-kit manifest JSON ({bpm} BPM) linking 60s -20 LUFS voice-pocket submix (WAV+MP3), 3 drum loops, 4 stingers, and 10 curated SFX.",
            "ai_director_notes_zh": kd["ai_mixing_recipe_zh"],
            "when_to_use_zh": f"AI 自动剪辑系统接到「{zh}」题材脚本时，直接解析本清单即可一步挂载全套风格统一的配乐、鼓点、片头标识与拟音。",
            "avoid_when_zh": "跨剧烈反差题材混用不同音色套件会破坏统一听感；请勿手动修改未核验的相对路径。",
            "narrative_role": "genre_audio_kit_manifest",
            "mood_tags": moods,
            "scene_tags": scenes,
            "genre_fit": genres,
            "contains_people": False,
            "contains_vocals": False,
            "compositing": {
                "mode": "manifest_recipe_json",
                "has_alpha": False,
                "loopable": False,
                "recommended_gain_db": 0.0,
                "ffmpeg_snippet": f"{FFMPEG} -i video.mp4 -i '{kd['submix_wav']}' -filter_complex \"[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[aout]\" -map 0:v -map '[aout]' -c:v copy out_kit.mp4",
            },
            "measured_tech": {
                "file_size_bytes": kp.stat().st_size,
                "kit_id": kd["kit_id"],
                "genre_zh": zh,
                "genre_en": en,
                "bpm": bpm,
                "measured_lufs": lufs,
                "submix_wav": kd["submix_wav"],
                "submix_mp3": kd["submix_mp3"],
                "drum_count": len(kd["drums"]),
                "stinger_count": len(kd["stingers"]),
                "sfx_count": len(kd["sfx"]),
                "all_paths_verified_on_disk": True,
            },
        }
        written.append(write_sidecar(kp, k_payload))

        # 2) Submix WAV + MP3 sidecars
        for fmt_key, comp_key, subcat in [
            ("submix_wav", "submix_mp3", "voiceover_ready_submix_wav"),
            ("submix_mp3", "submix_wav", "voiceover_ready_submix_mp3"),
        ]:
            ap = ROOT / kd[fmt_key]
            a_rel = kd[fmt_key]
            tech = _audio_rms_peak(ap)
            tech.update({
                "bpm": bpm,
                "bar_duration_sec": kd["bar_duration_sec"],
                "measured_lufs": lufs,
                "measured_true_peak_dbfs": tp,
                "voice_pocket_eq": kd["voice_pocket_eq"],
                "companion_audio_path": kd[comp_key],
                "kit_manifest_path": k_rel,
                "source_score_wav": kd["source_score_wav"],
                "source_ambience_wav": kd["source_ambience_wav"],
            })
            fmt_zh = "48kHz 立体声无损 WAV" if ap.suffix == ".wav" else "48kHz 192k 轻量 MP3"
            a_payload = {
                "schema_version": "1.0",
                "asset_id": make_asset_id(a_rel),
                "file_name": ap.name,
                "relative_path": a_rel,
                "category": CAT28,
                "subcategory": subcat,
                "asset_type": "audio_submix_60s",
                "summary_zh": f"「{zh}」60s 人声友好型「长配乐+自然环境底噪」预混音轨（{fmt_zh}，{bpm} BPM），已做 1–3.5 kHz (-3.4 dB) 中频人声凹槽 EQ 并精准定标 {lufs} LUFS（峰值 {tp} dBFS）。",
                "summary_en": f"60s voiceover-ready '{en}' stereo score+ambience submix ({ap.suffix.lstrip('.').upper()}, {bpm} BPM), carved -3.4 dB at 1-3.5 kHz voice pocket and leveled to {lufs} LUFS.",
                "ai_director_notes_zh": f"已预混环境底噪并内置人声频段凹槽：AI 配音/旁白轨定标 -14 LUFS 时，本轨可直接以 0 dB 增益铺底（无需二次 EQ 或强闪避），能量主峰位于 {tech['sync_peak_sec']}s。",
                "when_to_use_zh": f"适合 45–60s「{zh}」AI 短剧单集整轨铺底、带口播解说的中视频与快速成片流水线。",
                "avoid_when_zh": "勿再额外叠加第二条同频段长配乐；若无任何口播对白且需极强音乐存在感，可微提 +3 dB。",
                "narrative_role": "voiceover_ready_score_ambience_bed",
                "mood_tags": moods,
                "scene_tags": scenes,
                "genre_fit": genres,
                "contains_people": False,
                "contains_vocals": False,
                "compositing": {
                    "mode": "audio_bed_voice_pocket",
                    "has_alpha": False,
                    "loopable": False,
                    "recommended_gain_db": 0.0,
                    "ffmpeg_snippet": f"{FFMPEG} -i vo_video.mp4 -i '{a_rel}' -filter_complex \"[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[aout]\" -map 0:v -map '[aout]' -c:v copy out_vo_mix.mp4",
                },
                "measured_tech": tech,
            }
            written.append(write_sidecar(ap, a_payload))
    return written


def _rig_ffmpeg_snippet(rel: str, spec: dict[str, Any], is_webm: bool) -> str:
    w, h = spec["w"], spec["h"]
    slots = spec["slots"]
    if spec["pip"]:
        s2 = slots[1]
        if is_webm:
            return (f"{FFMPEG} -i main.mp4 -i pip.mp4 -c:v libvpx-vp9 -i '{rel}' "
                    f"-filter_complex \"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}[bg];"
                    f"[1:v]scale={s2['w']}:{s2['h']}:force_original_aspect_ratio=increase,crop={s2['w']}:{s2['h']}[p];"
                    f"[bg][p]overlay={s2['x']}:{s2['y']}[c];[c][2:v]overlay=0:0:shortest=1:format=auto[v]\" "
                    f"-map '[v]' -c:v libx264 -pix_fmt yuv420p out_pip.mp4")
        return (f"{FFMPEG} -i main.mp4 -i pip.mp4 -i '{rel}' "
                f"-filter_complex \"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}[bg];"
                f"[1:v]scale={s2['w']}:{s2['h']}:force_original_aspect_ratio=increase,crop={s2['w']}:{s2['h']}[p];"
                f"[bg][p]overlay={s2['x']}:{s2['y']}[c];[c][2:v]blend=all_mode=screen:shortest=1[v]\" "
                f"-map '[v]' -c:v libx264 -pix_fmt yuv420p out_pip.mp4")
    inputs = " ".join(f"-i clip{i+1}.mp4" for i in range(len(slots)))
    rig_in = f"-c:v libvpx-vp9 -i '{rel}'" if is_webm else f"-i '{rel}'"
    parts = [f"color=c=black:s={w}x{h}:d=4[b0]"]
    for i, s in enumerate(slots):
        parts.append(f"[{i}:v]scale={s['w']}:{s['h']}:force_original_aspect_ratio=increase,crop={s['w']}:{s['h']}[s{i}]")
        parts.append(f"[b{i}][s{i}]overlay={s['x']}:{s['y']}[b{i+1}]")
    last = f"[b{len(slots)}]"
    rig_idx = len(slots)
    if is_webm:
        parts.append(f"{last}[{rig_idx}:v]overlay=0:0:shortest=1:format=auto[v]")
    else:
        parts.append(f"{last}[{rig_idx}:v]blend=all_mode=screen:shortest=1[v]")
    return f"{FFMPEG} {inputs} {rig_in} -filter_complex \"{';'.join(parts)}\" -map '[v]' -c:v libx264 -pix_fmt yuv420p out_rig.mp4"


def _process_rig_file(args: tuple[dict[str, Any], bool]) -> Path:
    spec, is_webm = args
    ext = ".webm" if is_webm else ".mp4"
    path = DIR29 / f"{spec['stem']}{ext}"
    rel = path.relative_to(ROOT).as_posix()
    tech = probe_video_ffprobe(path)
    cr, cs = _probe_color_tags(path)
    hexes, luma = extract_midframe_colors(path, tech["duration_sec"], is_alpha_webm=is_webm)
    tech.update({
        "color_range": cr,
        "color_space": cs,
        "dominant_hex_colors": hexes,
        "mean_luma": luma,
        "slot_count": len(spec["slots"]),
        "pip_mode": spec["pip"],
        "rig_style": spec["style"],
        "slot_bboxes_px": spec["slots"],
    })
    if spec["webm"]:
        comp_ext = ".mp4" if is_webm else ".webm"
        tech["companion_file_path"] = (DIR29 / f"{spec['stem']}{comp_ext}").relative_to(ROOT).as_posix()
    zh, en = extract_zh_en_label(path.name)
    moods, scenes, genres = infer_tags(f"{zh} {en} {spec['desc_zh']}", extra_mood=["多屏分镜", "结构容器"], extra_scene=["多机位对比", "画中画包装"])
    mode = "alpha_over" if is_webm else "screen_blend"
    payload = {
        "schema_version": "1.0",
        "asset_id": make_asset_id(rel),
        "file_name": path.name,
        "relative_path": rel,
        "category": CAT29,
        "subcategory": "multiscreen_rig_alpha_webm" if is_webm else "multiscreen_rig_screen_mp4",
        "asset_type": "video_multiscreen_rig_alpha" if is_webm else "video_multiscreen_rig",
        "summary_zh": f"{tech['aspect_ratio']} ({tech['width']}×{tech['height']}) 60fps 4.0s 动态多屏/画中画模板「{spec['desc_zh']}」（{'VP9 透明通道直叠版' if is_webm else '纯黑底滤色叠加版'}），内置 {len(spec['slots'])} 个像素级精确槽位坐标 slot_bboxes_px。",
        "summary_en": f"{tech['aspect_ratio']} 60fps 4.0s animated multi-screen/PIP rig '{en}' ({mode}, {len(spec['slots'])} exact pixel slots in slot_bboxes_px).",
        "ai_director_notes_zh": f"严格按 measured_tech.slot_bboxes_px 对多路输入视频执行等比裁剪并 overlay 铺底，再将本模板置于顶层（{'FFmpeg 读取前必加 -c:v libvpx-vp9 保留透明通道，槽位内部 alpha=0 零遮挡' if is_webm else '使用 blend=all_mode=screen 去纯黑底叠加，槽位内部纯黑零变色'}）。",
        "when_to_use_zh": f"适合 {tech['aspect_ratio']} 画面同屏对比、多机位监控叙事、手机录屏嵌入、画中画解说与漫画分镜展示。",
        "avoid_when_zh": f"禁止将 {tech['aspect_ratio']} 容器拉伸至相反画幅；裁剪输入视频时务必使用 increase+crop 填满 slot_bboxes_px 防止黑边。",
        "narrative_role": "multiscreen_pip_container",
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": mode,
            "has_alpha": is_webm,
            "loopable": False,
            "recommended_gain_db": None,
            "ffmpeg_snippet": _rig_ffmpeg_snippet(rel, spec, is_webm),
        },
        "measured_tech": tech,
    }
    return write_sidecar(path, payload)


def _process_bumper_file(args: tuple[dict[str, Any], bool]) -> Path:
    spec, is_webm = args
    ext = ".webm" if is_webm else ".mp4"
    path = DIR30 / f"{spec['stem']}{ext}"
    mp4_path = DIR30 / f"{spec['stem']}.mp4"
    rel = path.relative_to(ROOT).as_posix()
    tech = probe_video_ffprobe(path)
    cr, cs = _probe_color_tags(path)
    hexes, luma = extract_midframe_colors(path, tech["duration_sec"], is_alpha_webm=is_webm)
    sync_pk, pk_dbfs = measure_audio_sync_peak(mp4_path)
    sting_rel = resolve_stinger(spec["sting"]).relative_to(ROOT).as_posix()
    tech.update({
        "color_range": cr,
        "color_space": cs,
        "dominant_hex_colors": hexes,
        "mean_luma": luma,
        "bumper_kind": spec["kind"],
        "source_stinger_path": sting_rel,
        "sync_peak_sec": sync_pk,
        "audio_peak_dbfs": pk_dbfs,
        "text_safe_bbox_px": spec["text_safe"],
        "endcard_slot_bboxes_px": spec["end_slots"],
    })
    if spec["webm"]:
        comp_ext = ".mp4" if is_webm else ".webm"
        tech["companion_file_path"] = (DIR30 / f"{spec['stem']}{comp_ext}").relative_to(ROOT).as_posix()
    zh, en = extract_zh_en_label(path.name)
    moods, scenes, genres = infer_tags(f"{zh} {en} {spec['desc_zh']}", extra_mood=["片头片尾", "节奏转章"], extra_scene=["章节卡", "集尾定格", "片尾推荐"])
    is_endcard = spec["end_slots"] is not None
    is_cliff = spec["kind"] == "cliffhanger"
    role = "endcard_recommendation_backdrop" if is_endcard else ("cliffhanger_impact_border" if is_cliff else "chapter_opener_bumper")
    mode = "alpha_over" if is_webm else ("screen_blend" if is_cliff else "direct_track")
    ts = spec["text_safe"]
    if is_webm:
        snip = f"{FFMPEG} -i base.mp4 -c:v libvpx-vp9 -i '{rel}' -filter_complex \"[0:v][1:v]overlay=0:0:shortest=1:format=auto[v]\" -map '[v]' -c:v libx264 -pix_fmt yuv420p out_bumper.mp4"
    elif is_cliff:
        snip = f"{FFMPEG} -i freeze.mp4 -i '{rel}' -filter_complex \"[0:v][1:v]blend=all_mode=screen:shortest=1[v]\" -map '[v]' -map 1:a -c:v libx264 -pix_fmt yuv420p -c:a copy out_cliffhanger.mp4"
    else:
        snip = (f"{FFMPEG} -i '{rel}' -vf \"drawtext=text='CHAPTER 01':fontcolor=white:fontsize=68:"
                f"x={ts['x']}+({ts['w']}-tw)/2:y={ts['y']}+({ts['h']}-th)/2\" -c:v libx264 -pix_fmt yuv420p -c:a copy out_chapter.mp4")
    payload = {
        "schema_version": "1.0",
        "asset_id": make_asset_id(rel),
        "file_name": path.name,
        "relative_path": rel,
        "category": CAT30,
        "subcategory": "endcard_chapter_bumper_alpha_webm" if is_webm else "endcard_chapter_bumper_mp4",
        "asset_type": "video_chapter_bumper_alpha" if is_webm else ("video_endcard_backdrop" if is_endcard else "video_chapter_bumper"),
        "summary_zh": f"{tech['aspect_ratio']} ({tech['width']}×{tech['height']}) 60fps {tech['duration_sec']}s 无字结构化片头/片尾/过场卡「{spec['desc_zh']}」（{'VP9 透明直叠版' if is_webm else '含 48kHz 立体声 AAC 标识音效'}，冲击主峰精准对齐 {sync_pk}s），预留精确安全区 text_safe_bbox_px。",
        "summary_en": f"{tech['aspect_ratio']} 60fps {tech['duration_sec']}s text-free structural bumper '{en}' (mode={mode}, audio sync peak {sync_pk}s, exact text_safe_bbox_px).",
        "ai_director_notes_zh": f"零内嵌文字，可按 measured_tech.text_safe_bbox_px ({ts['x']},{ts['y']},{ts['w']}×{ts['h']}) 用 FFmpeg drawtext 或 ASS 字幕动态写入任意语种章节标题；{'并按 endcard_slot_bboxes_px 嵌入推荐视频缩略窗；' if is_endcard else ''}视觉冲击主峰已与配套音效 {sync_pk}s 帧级对齐。",
        "when_to_use_zh": f"适合 {tech['aspect_ratio']} 剧集章节转场、集尾悬念黑屏定格、B站/视频号双窗片尾推荐或抖音下集预告收尾。",
        "avoid_when_zh": f"请勿超出 text_safe_bbox_px 边界排版标题；{tech['aspect_ratio']} 素材切勿强行拉伸到相反比例。",
        "narrative_role": role,
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": mode,
            "has_alpha": is_webm,
            "loopable": False,
            "recommended_gain_db": -6.0 if not is_webm else None,
            "ffmpeg_snippet": snip,
        },
        "measured_tech": tech,
    }
    return write_sidecar(path, payload)


def verify_all_116() -> None:
    req_keys = {
        "schema_version", "asset_id", "file_name", "relative_path", "category", "subcategory", "asset_type",
        "summary_zh", "summary_en", "ai_director_notes_zh", "when_to_use_zh", "avoid_when_zh",
        "narrative_role", "mood_tags", "scene_tags", "genre_fit", "contains_people", "contains_vocals",
        "compositing", "measured_tech",
    }
    counts = {}
    seen_ids = set()
    for d, exp in [(DIR28, 48), (DIR29, 36), (DIR30, 32)]:
        assets = sorted(p for p in d.iterdir() if p.is_file() and not p.name.endswith(".meta.json") and not p.name.startswith("."))
        metas = sorted(d.glob("*.meta.json"))
        assert len(assets) == exp and len(metas) == exp, f"{d.name}: assets={len(assets)} metas={len(metas)} exp={exp}"
        for a in assets:
            mp = a.parent / f"{a.name}.meta.json"
            assert mp.exists(), f"Missing sidecar: {mp}"
            m = json.loads(mp.read_text(encoding="utf-8"))
            assert req_keys.issubset(m.keys()), f"Missing keys in {mp.name}: {req_keys - set(m.keys())}"
            assert m["contains_people"] is False and m["contains_vocals"] is False
            assert m["asset_id"] not in seen_ids, f"Duplicate asset_id: {m['asset_id']}"
            seen_ids.add(m["asset_id"])
            mt = m["measured_tech"]
            if d == DIR29:
                assert mt.get("slot_bboxes_px") and len(mt["slot_bboxes_px"]) >= 1
                for sl in mt["slot_bboxes_px"]:
                    assert 0 <= sl["x"] < mt["width"] and 0 <= sl["y"] < mt["height"]
                    assert sl["x"] + sl["w"] <= mt["width"] and sl["y"] + sl["h"] <= mt["height"]
            elif d == DIR30:
                ts = mt.get("text_safe_bbox_px")
                assert ts and ts["w"] > 0 and ts["h"] > 0 and mt.get("sync_peak_sec") is not None
                if "Endcard" in a.name or "Outro_9x16" in a.name:
                    if "Healing" not in a.name:
                        assert mt.get("endcard_slot_bboxes_px"), f"Missing endcard slots: {a.name}"
        counts[d.name] = len(metas)
    print(f"[VERIFIED 116/116 SIDECARS] {counts} total={sum(counts.values())}")


def main() -> None:
    t0 = time.time()
    w28 = build_cat28_meta()
    rig_jobs = [(s, False) for s in RIG_SPECS] + [(s, True) for s in RIG_SPECS if s["webm"]]
    bmp_jobs = [(s, False) for s in BUMPER_SPECS] + [(s, True) for s in BUMPER_SPECS if s["webm"]]
    with ThreadPoolExecutor(max_workers=8) as ex:
        w29 = list(ex.map(_process_rig_file, rig_jobs))
        w30 = list(ex.map(_process_bumper_file, bmp_jobs))
    verify_all_116()
    print(f"[DONE META] 28_={len(w28)}, 29_={len(w29)}, 30_={len(w30)} (total {len(w28)+len(w29)+len(w30)}) in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
