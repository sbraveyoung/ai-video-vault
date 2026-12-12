#!/usr/bin/env python3
"""Suite 4 Expansion Generator & Verifier:
Produces inside 15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典/:
  1) everyday_interior_and_insert_prompts_240.json (240 unique prompts, 48 x 5 engines, 30 x 8 domains)
  2) foley_and_stinger_cue_sheet_200.json (200 unique cues dynamically indexing real files in 02_audio_音频素材/)
Strictly ZERO humans, faces, hands, silhouettes, crowds, pets, animals, cartoons, or human voices.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from creator_apps_vault_cues_a import CUES_A
from creator_apps_vault_cues_b import CUES_B
from creator_apps_vault_scenes_a import SCENES_A
from creator_apps_vault_scenes_b import SCENES_B

VAULT_DIR = ROOT / "15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典"
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"
AUDIO_DIR = ROOT / "02_audio_音频素材"
AMB_DIR = AUDIO_DIR / "ambience_自然环境底噪"
BGM_DIR = AUDIO_DIR / "bgm_背景音乐"
SFX_DIR = AUDIO_DIR / "sfx_高频音效"

UNIVERSAL_NEGATIVE = (
    "people, person, human, face, hands, fingers, silhouette, crowd, pedestrian, figure, "
    "doctor, nurse, patient, judge, lawyer, passenger, pilot, staff, "
    "animal, pet, dog, cat, bird, fish, horse, cartoon, mascot, anime character, mannequin, "
    "readable text, letters, numbers, typography, watermark, logo, signature, subtitle, "
    "signboard, exit sign, UI overlay, morphing, flickering, warping, camera shake, "
    "ghosting, plastic CGI render, oversaturated HDR, blurry artifacts"
)

AUDIO_NEGATIVE = (
    "human voice, speech, talking, dialogue, narration, singing, vocals, lyrics, "
    "crowd chatter, footsteps, laughter, animal sounds, harsh clipping, abrupt audio cut"
)

VEO_MOVES = [
    ("slow motorized dolly push-in along the architectural axis", "沿建筑中轴匀速电动缓推"),
    ("stabilized lateral slider track with crisp foreground parallax", "平稳横向滑轨平推配清晰前景视差"),
    ("gentle elevated crane descent settling into rule-of-thirds balance", "轻柔摇臂微降稳落三分构图"),
    ("locked static tripod optical breathing with subtle rack focus", "固定三脚架平稳微移焦凝视"),
    ("controlled slow pull-back revealing layered spatial depth", "克制缓慢电动拉远揭示空间纵深"),
    ("millimeter-precision macro oblique glide over tabletop textures", "毫米级精准微距斜向滑移"),
]

SEEDANCE_MOVES = [
    ("fluid low-angle slider push-in with clean depth separation", "低机位丝滑滑轨推进"),
    ("poised lateral reveal passing foreground framing structure", "越过前景遮挡平稳横移揭示"),
    ("steady overhead architectural tilt locking onto focal centerpiece", "高位建筑平稳下摇锚定视觉中心"),
    ("subtle precision focus pull across layered props and reflections", "多层景深静物丝滑移焦"),
    ("smooth motorized arc orbit gliding fifteen degrees around centerpiece", "围绕主静物15度柔顺弧线环绕"),
    ("controlled slow reverse dolly expanding negative typography space", "恒速缓拉延展字幕留白空间"),
]

H3_PRESETS = [
    (5.17, 124, "1280x704"),
    (4.46, 107, "1280x704"),
    (5.88, 141, "704x1280"),
    (5.17, 124, "704x1280"),
]

STRICT_BANNED_RE = re.compile(
    r"\b("
    r"man|men|woman|women|girl|girls|boy|boys|child|children|person|persons|people|"
    r"human|humans|face|faces|hand|hands|finger|fingers|silhouette|silhouettes|"
    r"crowd|crowds|pedestrian|pedestrians|actor|actress|portrait|portraits|"
    r"pet|pets|dog|dogs|cat|cats|bird|birds|fish|animal|animals|horse|horses|"
    r"cartoon|cartoons|mascot|anime|voice|voices|vocal|vocals|speech|narrator|"
    r"dialogue|singing|doctor|nurse|patient|judge|lawyer|passenger|pilot|detective"
    r")\b",
    re.IGNORECASE,
)


def _scan_prefix_map(folder: Path, ext: str, max_num: int) -> dict[str, Path]:
    out: dict[str, Path] = {}
    for p in sorted(folder.glob(f"*{ext}")):
        parts = p.name.split("_")
        if len(parts) >= 2 and parts[1].isdigit():
            num = int(parts[1])
            if 1 <= num <= max_num:
                out[f"{parts[0]}_{parts[1]}"] = p
    return out


def _resolve(idx: dict[str, Path], prefix: str) -> Path:
    if prefix not in idx:
        raise KeyError(f"Asset prefix not found on disk: {prefix}")
    p = idx[prefix]
    if not p.is_file():
        raise FileNotFoundError(f"Resolved asset missing on disk: {p}")
    return p


def _make_pairing(
    lut_map: dict[str, Path],
    amb_map: dict[str, Path],
    bgm_map: dict[str, Path],
    sfx_map: dict[str, Path],
    lut_id: str,
    amb_id: str,
    bgm_id: str,
    sfx_id: str,
) -> dict[str, str]:
    lp = _resolve(lut_map, lut_id)
    ap = _resolve(amb_map, amb_id)
    bp = _resolve(bgm_map, bgm_id)
    sp = _resolve(sfx_map, sfx_id)
    return {
        "lut_file": lp.name,
        "lut_path": lp.relative_to(ROOT).as_posix(),
        "amb_file": ap.name,
        "amb_path": ap.relative_to(ROOT).as_posix(),
        "bgm_file": bp.name,
        "bgm_path": bp.relative_to(ROOT).as_posix(),
        "sfx_file": sp.name,
        "sfx_path": sp.relative_to(ROOT).as_posix(),
    }


def build_prompts_240(
    lut_map: dict[str, Path],
    amb_map: dict[str, Path],
    bgm_map: dict[str, Path],
    sfx_map: dict[str, Path],
) -> dict:
    scenes = SCENES_A + SCENES_B
    assert len(scenes) == 48, f"Expected 48 scene seeds, got {len(scenes)}"
    items: list[dict] = []
    pid = 1

    # 1. Nano Banana Pro / Flux (48 prompts)
    for s in scenes:
        code, d_zh, d_en, t_zh, t_en, set_en, set_zh, fg, lt, tex, snd, lens, lut_id, amb_id, bgm_id, sfx_id = s
        prompt_en = (
            f"Pristine, completely uninhabited cinema still capturing {set_en}. "
            f"Foreground depth anchored by {fg}, sculpted by {lt}. "
            f"Crisp physical tactile realism revealing {tex}. "
            f"Captured on a {lens} with balanced rule-of-thirds negative space, 35mm film color latitude, "
            f"unoccupied architectural stillness, unbranded surfaces, and clean unobstructed margins."
        )
        flux_en = (
            f"{lens}, unoccupied {set_en}, foreground {fg}, {lt}, {tex}, "
            f"refined 35mm filmic contrast, razor optical clarity, generous editorial negative space, "
            f"strictly deserted clean architectural frame"
        )
        prompt_zh = (
            f"【Nano Banana Pro / Flux 日常空镜生图】{t_zh}（{lens}）：{set_zh}。"
            f"前景纵深层次清晰，物理光影真实克制，微观材质肌理细腻，预留排版留白安全区，严格无人物、无动物、无可读文字水印。"
        )
        items.append({
            "id": f"E{pid:03d}",
            "scene_code": code,
            "engine": "Nano Banana Pro / Flux",
            "mode": "Text-to-Image Keyframe (T2I)",
            "domain_zh": d_zh,
            "domain_en": d_en,
            "title_zh": f"{t_zh}（静态电影底图）",
            "title_en": f"{t_en} (Keyframe Still)",
            "aspect_ratios": ["16:9", "9:16"],
            "lens_en": lens,
            "prompt_en": prompt_en,
            "flux_compact_en": flux_en,
            "prompt_zh": prompt_zh,
            "negative_prompt": UNIVERSAL_NEGATIVE,
            "asset_pairing": _make_pairing(lut_map, amb_map, bgm_map, sfx_map, lut_id, amb_id, bgm_id, sfx_id),
        })
        pid += 1

    # 2. Veo 3.1 (48 prompts)
    for i, s in enumerate(scenes):
        code, d_zh, d_en, t_zh, t_en, set_en, set_zh, fg, lt, tex, snd, lens, lut_id, amb_id, bgm_id, sfx_id = s
        mv_en, mv_zh = VEO_MOVES[i % len(VEO_MOVES)]
        dur = 6 if i % 2 == 0 else 8
        prompt_en = (
            f"Cinematic {dur}-second completely uninhabited interior sequence shot on a {lens}, presenting {set_en}. "
            f"The cinema camera executes a {mv_en}, gliding smoothly past {fg} with physical 3D parallax. "
            f"Illuminated by {lt}, highlighting {tex} with locked 180-degree shutter motion cadence and rock-steady horizon. "
            f"Strictly unoccupied architectural environment with unbranded clean surfaces. "
            f"Pure environmental diegetic acoustics only: {snd}; purely ambient room soundscape."
        )
        prompt_zh = (
            f"【Veo 3.1 电影运镜 {dur}s】{t_zh}（{mv_zh}）：{set_zh}。"
            f"电影级稳定惯性运镜与自然前景视差，细腻光影微动，仅保留纯净立体声环境拟音，严格无人物无人声。"
        )
        items.append({
            "id": f"E{pid:03d}",
            "scene_code": code,
            "engine": "Veo 3.1",
            "mode": "Text-to-Video + Native Diegetic Audio (T2V)",
            "domain_zh": d_zh,
            "domain_en": d_en,
            "title_zh": f"{t_zh}（Veo电影运镜）",
            "title_en": f"{t_en} (Veo 3.1 Motion)",
            "aspect_ratios": ["16:9", "9:16"],
            "lens_en": lens,
            "duration_s": dur,
            "camera_move_en": mv_en,
            "diegetic_audio_en": snd,
            "prompt_en": prompt_en,
            "prompt_zh": prompt_zh,
            "negative_prompt": f"{UNIVERSAL_NEGATIVE}, {AUDIO_NEGATIVE}",
            "asset_pairing": _make_pairing(lut_map, amb_map, bgm_map, sfx_map, lut_id, amb_id, bgm_id, sfx_id),
        })
        pid += 1

    # 3. Seedance 2.0 (48 prompts)
    for i, s in enumerate(scenes):
        code, d_zh, d_en, t_zh, t_en, set_en, set_zh, fg, lt, tex, snd, lens, lut_id, amb_id, bgm_id, sfx_id = s
        mv_en, mv_zh = SEEDANCE_MOVES[i % len(SEEDANCE_MOVES)]
        dur = 5 if i % 3 != 2 else 10
        plat = "抖音 9:16 竖屏优先" if i % 2 == 0 else "视频号 16:9 横屏优先"
        prompt_en = (
            f"High-retention {dur}s uninhabited empty-set shot framed on a {lens}, featuring {set_en}. "
            f"Beginning cleanly behind {fg}, the stabilized camera performs a {mv_en}, settling smoothly for crisp editorial layout. "
            f"Sculpted by {lt} revealing {tex}, organic micro-motion across reflections and air particles, "
            f"locked architectural straight lines, unoccupied stillness, unbranded surfaces."
        )
        prompt_zh = (
            f"【Seedance 2.0 运镜空镜 {dur}s · {plat}】{t_zh}，完全无人物无文字招牌。"
            f"镜头执行{mv_zh}，越过前景结构平稳过渡至主景：{set_zh}。"
            f"光影层次通透，建筑直线笔直无畸变，4K电影胶片级成片质感。"
        )
        items.append({
            "id": f"E{pid:03d}",
            "scene_code": code,
            "engine": "Seedance 2.0",
            "mode": "High-Retention Rhythmic Empty-Shot Video (T2V / I2V)",
            "domain_zh": d_zh,
            "domain_en": d_en,
            "title_zh": f"{t_zh}（Seedance节奏空镜）",
            "title_en": f"{t_en} (Seedance 2.0)",
            "aspect_ratios": ["9:16", "16:9"],
            "lens_en": lens,
            "platform_fit": plat,
            "duration_s": dur,
            "camera_move_zh": mv_zh,
            "camera_move_en": mv_en,
            "prompt_en": prompt_en,
            "prompt_zh": prompt_zh,
            "negative_prompt": UNIVERSAL_NEGATIVE,
            "asset_pairing": _make_pairing(lut_map, amb_map, bgm_map, sfx_map, lut_id, amb_id, bgm_id, sfx_id),
        })
        pid += 1

    # 4. MiniMax H3 (48 prompts — 17k+5 frame alignment & 32-mult resolution + unified prompt_en & lens_en)
    for i, s in enumerate(scenes):
        code, d_zh, d_en, t_zh, t_en, set_en, set_zh, fg, lt, tex, snd, lens, lut_id, amb_id, bgm_id, sfx_id = s
        dur_s, frames, res_str = H3_PRESETS[i % len(H3_PRESETS)]
        t1 = round(dur_s * 0.35, 1)
        t2 = round(dur_s * 0.72, 1)
        imd = (
            f"0.0s-{t1}s: Establishing an uninhabited {lens} cinema frame of {set_en}, foreground depth anchored by {fg}. "
            f"Controlled lighting of {lt} reveals {tex} while stereo room acoustics open cleanly with {snd}. "
            f"{t1}s-{t2}s: Stabilized camera glides gently forward through layered architectural depth, sharpening specular highlights "
            f"and subtle environmental micro-motion as stereo spatial resonance settles evenly. "
            f"{t2}s-{dur_s:.2f}s: Motion decelerates smoothly onto a poised rule-of-thirds frame with clean negative space, "
            f"strictly unoccupied interior stillness, and unbranded clean surfaces."
        )
        soundscape = (
            f"Immersive 48kHz stereo environmental field recording capturing {snd}. "
            f"Clean natural acoustic depth, purely ambient environmental spatial texture."
        )
        music_line = (
            "None. Pure environmental soundscape ready for external NLE FullMix/Underbed layering."
            if i % 2 == 0
            else f"Minimalist purely instrumental low acoustic pad fading softly in at {t1}s without percussion."
        )
        items.append({
            "id": f"E{pid:03d}",
            "scene_code": code,
            "engine": "MiniMax H3",
            "mode": "Multimodal Video+Audio (T2VA / 17k+5 Aligned)",
            "domain_zh": d_zh,
            "domain_en": d_en,
            "title_zh": f"{t_zh}（H3声画多模态）",
            "title_en": f"{t_en} (MiniMax H3 T2VA)",
            "aspect_ratios": [res_str],
            "lens_en": lens,
            "duration_s": dur_s,
            "h3_frames_17k_plus_5": frames,
            "h3_resolution_32mult": res_str,
            "prompt_en": imd,
            "integrated_multimodal_description": imd,
            "overall_soundscape": soundscape,
            "non_diegetic_music": music_line,
            "prompt_zh": f"【MiniMax H3 {frames}帧/{res_str}】{t_zh}：{set_zh}。三段式音画时间轴精准同步纯净空间声景，严格无人物无人声。",
            "negative_prompt": f"{UNIVERSAL_NEGATIVE}, {AUDIO_NEGATIVE}",
            "asset_pairing": _make_pairing(lut_map, amb_map, bgm_map, sfx_map, lut_id, amb_id, bgm_id, sfx_id),
        })
        pid += 1

    # 5. LTX-Video 2.3 / 2.5 (48 prompts — present-tense single-shot & multi-shot named cuts)
    for i, s in enumerate(scenes):
        code, d_zh, d_en, t_zh, t_en, set_en, set_zh, fg, lt, tex, snd, lens, lut_id, amb_id, bgm_id, sfx_id = s
        fmt = "single-shot" if i % 2 == 0 else "multi-shot"
        if fmt == "single-shot":
            dur = 6
            prompt_en = (
                f"A cinematic {lens} establishing shot captures a completely unoccupied interior of {set_en}. "
                f"Near the lens border, {fg} anchors deep spatial perspective while {lt} sculpts architectural contours. "
                f"Fine physical clarity reveals {tex} as gentle air drift and quiet light reflections shift naturally across surfaces. "
                f"Mounted on a motorized slider, the camera advances calmly before settling on balanced negative space in deserted stillness. "
                f"Clean natural stereo audio carries {snd} inside pure ambient room tone."
            )
            prompt_zh = f"【LTX-2.3/2.5 单镜连贯 {dur}s】{t_zh}：{set_zh}。现在时态流畅单镜推进，配纯净非人声空间环境音。"
        else:
            dur = 9
            prompt_en = (
                f"[Shot 1 — 0s to 4.5s] A wide {lens} establishing frame reveals an empty architectural expanse of {set_en} lit by {lt}. "
                f"The stabilized camera glides calmly past {fg} while subtle ambient reflections ripple across surfaces. "
                f"Audio: crisp stereo spatial ambience carrying {snd}, purely environmental room acoustics. "
                f"Hard cut to: "
                f"[Shot 2 — 4.5s to 9.0s] An intimate 100mm macro close-up locks tightly onto {tex} within the identical lighting and color temperature. "
                f"The lens executes a slow millimeter-precision lateral drift holding crystalline shallow focus across unoccupied still-life detail. "
                f"Audio continuity: the room bed shifts immediately into crisp close-miked tactile acoustic detail inside the same space."
            )
            prompt_zh = f"【LTX-2.5 多镜头精准切镜 {dur}s】{t_zh}：空镜全景硬切至同光色微距材质特写（{set_zh}），声场由远场无缝切近场拟音。"
        items.append({
            "id": f"E{pid:03d}",
            "scene_code": code,
            "engine": "LTX-Video 2.3 / 2.5",
            "mode": f"LTX {fmt}",
            "ltx_format": fmt,
            "domain_zh": d_zh,
            "domain_en": d_en,
            "title_zh": f"{t_zh}（LTX-{fmt}）",
            "title_en": f"{t_en} (LTX {fmt})",
            "aspect_ratios": ["16:9", "9:16"],
            "lens_en": lens,
            "duration_s": dur,
            "prompt_en": prompt_en,
            "prompt_zh": prompt_zh,
            "negative_prompt": f"{UNIVERSAL_NEGATIVE}, {AUDIO_NEGATIVE}",
            "asset_pairing": _make_pairing(lut_map, amb_map, bgm_map, sfx_map, lut_id, amb_id, bgm_id, sfx_id),
        })
        pid += 1

    eng_counts = dict(Counter(x["engine"] for x in items))
    dom_counts = dict(Counter(x["domain_en"] for x in items))
    return {
        "schema_version": "v11.0-suite4",
        "title": "Everyday Unoccupied Interior & Story-Clue Macro Insert Prompt Bank (240 Prompts)",
        "policy": "Strictly uninhabited empty sets, architecture, lighting, tabletop props & non-vocal acoustics; zero living subjects, zero signage, zero watermarks.",
        "total_prompts": len(items),
        "engine_breakdown": eng_counts,
        "domain_breakdown": dom_counts,
        "prompts": items,
    }


def build_cue_sheet_200(
    amb_map: dict[str, Path],
    bgm_map: dict[str, Path],
    sfx_map: dict[str, Path],
) -> dict:
    raw_cues = CUES_A + CUES_B
    assert len(raw_cues) == 200, f"Expected 200 cue definitions, got {len(raw_cues)}"

    combined_idx: dict[str, Path] = {}
    combined_idx.update(amb_map)
    combined_idx.update(bgm_map)
    combined_idx.update(sfx_map)

    cues_out: list[dict] = []
    seen_prefixes: set[str] = set()
    for idx_num, row in enumerate(raw_cues, start=1):
        prefix, cat, role, gain_db, duck_db, fin_ms, fout_ms, ctx_zh, ctx_en, visual_en, beat = row
        assert prefix not in seen_prefixes, f"Duplicate audio prefix in cue sheet: {prefix}"
        seen_prefixes.add(prefix)
        audio_path = _resolve(combined_idx, prefix)
        rel_to_audio = audio_path.relative_to(AUDIO_DIR).as_posix()
        rel_to_repo = audio_path.relative_to(ROOT).as_posix()
        cues_out.append({
            "cue_id": f"CUE{idx_num:03d}",
            "category": cat,
            "scene_context_zh": ctx_zh,
            "scene_context_en": ctx_en,
            "audio_file": audio_path.name,
            "relative_path": rel_to_audio,
            "repo_relative_path": rel_to_repo,
            "layer_role": role,
            "recommended_gain_db": gain_db,
            "duck_bgm_db": duck_db,
            "fade_in_ms": fin_ms,
            "fade_out_ms": fout_ms,
            "trigger_beat_note": beat,
            "paired_visual_action": visual_en,
        })

    return {
        "schema_version": "v11.0-suite4",
        "title": "Non-Vocal Cinema Foley, Ambience, BGM & Stinger Cue Sheet (200 Cues)",
        "audio_root_relative": "02_audio_音频素材",
        "policy": "100% disk-verified real audio assets inside 02_audio_音频素材/; strictly non-vocal instrumental, environmental, and foley cues.",
        "total_cues": len(cues_out),
        "category_breakdown": dict(Counter(c["category"] for c in cues_out)),
        "layer_role_breakdown": dict(Counter(c["layer_role"] for c in cues_out)),
        "cues": cues_out,
    }


def check_clean_text(text: str, ctx: str) -> None:
    m = STRICT_BANNED_RE.search(text)
    if m:
        raise AssertionError(f"Forbidden token '{m.group(0)}' found in {ctx}: {text[:180]}")


def main() -> None:
    lut_map = _scan_prefix_map(LUT_DIR, ".cube", 60)
    amb_map = _scan_prefix_map(AMB_DIR, ".wav", 70)
    bgm_map = _scan_prefix_map(BGM_DIR, ".wav", 80)
    sfx_map = _scan_prefix_map(SFX_DIR, ".wav", 240)

    prompts_240 = build_prompts_240(lut_map, amb_map, bgm_map, sfx_map)
    cues_200 = build_cue_sheet_200(amb_map, bgm_map, sfx_map)

    p240_path = VAULT_DIR / "everyday_interior_and_insert_prompts_240.json"
    c200_path = VAULT_DIR / "foley_and_stinger_cue_sheet_200.json"

    p240_path.write_text(json.dumps(prompts_240, ensure_ascii=False, indent=2), encoding="utf-8")
    c200_path.write_text(json.dumps(cues_200, ensure_ascii=False, indent=2), encoding="utf-8")

    # Reload & strictly verify both JSON files
    d240 = json.loads(p240_path.read_text(encoding="utf-8"))
    d200 = json.loads(c200_path.read_text(encoding="utf-8"))

    assert d240["total_prompts"] == 240 and len(d240["prompts"]) == 240
    assert all(v == 48 for v in d240["engine_breakdown"].values()) and len(d240["engine_breakdown"]) == 5
    assert all(v == 30 for v in d240["domain_breakdown"].values()) and len(d240["domain_breakdown"]) == 8

    seen_prompts: set[str] = set()
    for item in d240["prompts"]:
        assert item["prompt_en"] not in seen_prompts, f"Duplicate prompt_en: {item['id']}"
        seen_prompts.add(item["prompt_en"])
        for field in (
            "title_en", "prompt_en", "flux_compact_en",
            "integrated_multimodal_description", "overall_soundscape", "non_diegetic_music",
        ):
            if field in item:
                check_clean_text(item[field], f"{item['id']}.{field}")
        ap = item["asset_pairing"]
        for path_key in ("lut_path", "amb_path", "bgm_path", "sfx_path"):
            assert (ROOT / ap[path_key]).is_file(), f"Missing asset on disk: {ap[path_key]}"

    assert d200["total_cues"] == 200 and len(d200["cues"]) == 200
    seen_ids: set[str] = set()
    seen_paths: set[str] = set()
    for cue in d200["cues"]:
        assert cue["cue_id"] not in seen_ids
        seen_ids.add(cue["cue_id"])
        assert cue["relative_path"] not in seen_paths, f"Duplicate audio path: {cue['relative_path']}"
        seen_paths.add(cue["relative_path"])
        assert (AUDIO_DIR / cue["relative_path"]).is_file(), f"Missing audio file: {cue['relative_path']}"
        assert not cue["relative_path"].startswith("vo_"), f"Forbidden vocal asset: {cue['relative_path']}"
        for field in ("scene_context_en", "paired_visual_action", "trigger_beat_note"):
            check_clean_text(cue[field], f"{cue['cue_id']}.{field}")

    print(f"[PASS] {p240_path.name}: {len(d240['prompts'])} unique prompts ({p240_path.stat().st_size} bytes)")
    print("       Engines:", d240["engine_breakdown"])
    print("       Domains:", d240["domain_breakdown"])
    print(f"[PASS] {c200_path.name}: {len(d200['cues'])} unique cues ({c200_path.stat().st_size} bytes)")
    print("       Categories:", d200["category_breakdown"])
    print("       Roles:", d200["layer_role_breakdown"])


if __name__ == "__main__":
    main()
