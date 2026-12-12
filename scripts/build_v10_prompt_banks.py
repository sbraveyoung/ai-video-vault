#!/usr/bin/env python3
"""V10 Deliverable 2 (JSON Banks): Build & validate
- 15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典/prompt_bank_300_universal.json (300 prompts across 5 engines)
- 15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典/i2v_transition_pairs_120.json (120 FL2V transition pairs)
Strictly ZERO people/faces/human voices/fixed character names. Validates JSON, uniqueness, asset links & people-free QA.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from v10_prompt_data_pairs import MECHANISM_GROUPS
from v10_prompt_data_scenes import ENGINE_SPECS, SCENE_SEEDS

VAULT_DIR = ROOT / "15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典"
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"
BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"
AMB_DIR = ROOT / "02_audio_音频素材" / "ambience_自然环境底噪"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"

UNIVERSAL_NEGATIVE = (
    "people, person, human, face, hands, silhouette, crowd, pedestrian, figure, "
    "text, letters, typography, watermark, logo, signature, subtitle, billboard, "
    "signboard, calligraphy, UI overlay, morphing, flickering, warping, camera shake, "
    "ghosting, plastic CGI look, oversaturated HDR, blurry artifacts"
)

AUDIO_NEGATIVE = (
    "human voice, speech, talking, dialogue, narration, singing, vocals, lyrics, "
    "crowd chatter, footsteps, laughter, harsh clipping, abrupt audio cut"
)


def _index_prefix(folder: Path, ext: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in sorted(folder.glob(f"*{ext}")):
        parts = p.name.split("_")
        if len(parts) >= 2:
            out[f"{parts[0]}_{parts[1]}"] = p.name
    return out


def _resolve(idx: dict[str, str], prefix: str) -> str:
    if prefix not in idx:
        raise KeyError(f"Asset prefix not found on disk: {prefix}")
    return idx[prefix]


def build_prompt_bank_300(lut_map: dict[str, str], amb_map: dict[str, str], bgm_map: dict[str, str], sfx_map: dict[str, str]) -> dict:
    assert len(SCENE_SEEDS) == 60, f"Expected 60 scene seeds, got {len(SCENE_SEEDS)}"
    items: list[dict] = []
    pid = 1

    # 1. Nano Banana Pro / Flux (60 prompts)
    spec_t2i = ENGINE_SPECS[0]
    for i, s in enumerate(SCENE_SEEDS):
        code, dom_zh, dom_en, t_zh, t_en, set_en, set_zh, fg, lt, tex, snd, lut_id, amb_id, bgm_id, sfx_id = s
        lens_en, lens_zh = spec_t2i["lens_cycle"][i % len(spec_t2i["lens_cycle"])]
        prompt_en = (
            f"A pristine, completely uninhabited cinema still of {set_en}. "
            f"Foreground depth anchored by {fg}, illuminated by {lt}. "
            f"Rich natural tactile detail showing {tex}. Shot on a {lens_en} with balanced rule-of-thirds negative space, "
            f"natural 35mm film color latitude, completely deserted environment with zero people, zero signage, and zero watermarks."
        )
        flux_en = (
            f"{lens_en}, deserted {set_en}, foreground {fg}, {lt}, {tex}, "
            f"refined filmic color contrast, crisp optical clarity, generous typography negative space, completely uninhabited clean frame"
        )
        prompt_zh = (
            f"【Nano Banana Pro / Flux 空镜生图】{t_zh}（{lens_zh}）：{set_zh}。"
            f"前景锚定视觉层次，物理光影通透自然，材质微观肌理清晰，预留画面留白区，严格无人物、无文字招牌、无水印。"
        )
        items.append({
            "id": f"P{pid:03d}",
            "scene_code": code,
            "engine": spec_t2i["engine"],
            "mode": spec_t2i["mode"],
            "domain_zh": dom_zh,
            "domain_en": dom_en,
            "title_zh": f"{t_zh}（静态电影底图）",
            "title_en": f"{t_en} (Keyframe Still)",
            "aspect_ratios": spec_t2i["aspect_ratios"],
            "lens_en": lens_en,
            "prompt_en": prompt_en,
            "flux_compact_en": flux_en,
            "prompt_zh": prompt_zh,
            "negative_prompt": UNIVERSAL_NEGATIVE,
            "asset_pairing": {
                "lut_file": _resolve(lut_map, lut_id),
                "amb_file": _resolve(amb_map, amb_id),
                "bgm_file": _resolve(bgm_map, bgm_id),
                "sfx_file": _resolve(sfx_map, sfx_id),
            },
        })
        pid += 1

    # 2. Veo 3.1 (60 prompts)
    spec_veo = ENGINE_SPECS[1]
    for i, s in enumerate(SCENE_SEEDS):
        code, dom_zh, dom_en, t_zh, t_en, set_en, set_zh, fg, lt, tex, snd, lut_id, amb_id, bgm_id, sfx_id = s
        mv_en, mv_zh = spec_veo["move_cycle"][i % len(spec_veo["move_cycle"])]
        dur = 6 if i % 2 == 0 else 8
        prompt_en = (
            f"Cinematic {dur}-second empty-shot sequence capturing {set_en}. "
            f"The cinema camera executes a {mv_en}, gliding past {fg} with natural 3D depth parallax. "
            f"Sculpted by {lt}, highlighting {tex} under locked 180-degree shutter natural motion blur and steady horizon. "
            f"Completely empty uninhabited scene with zero people and zero readable text. "
            f"Diegetic soundscape only: {snd}; strictly no speech, no voices, no background music."
        )
        prompt_zh = (
            f"【Veo 3.1 电影运镜 {dur}s】{t_zh}（{mv_zh}）：{set_zh}。"
            f"平稳电影级惯性运动与清晰前景视差，自然物理流光微动，仅保留纯净立体声自然环境拟音，零人声、零人物。"
        )
        items.append({
            "id": f"P{pid:03d}",
            "scene_code": code,
            "engine": spec_veo["engine"],
            "mode": spec_veo["mode"],
            "domain_zh": dom_zh,
            "domain_en": dom_en,
            "title_zh": f"{t_zh}（Veo电影运镜）",
            "title_en": f"{t_en} (Veo 3.1 Motion)",
            "aspect_ratios": spec_veo["aspect_ratios"],
            "duration_s": dur,
            "camera_move_en": mv_en,
            "diegetic_audio_en": snd,
            "prompt_en": prompt_en,
            "prompt_zh": prompt_zh,
            "negative_prompt": f"{UNIVERSAL_NEGATIVE}, {AUDIO_NEGATIVE}",
            "asset_pairing": {
                "lut_file": _resolve(lut_map, lut_id),
                "amb_file": _resolve(amb_map, amb_id),
                "bgm_file": _resolve(bgm_map, bgm_id),
                "sfx_file": _resolve(sfx_map, sfx_id),
            },
        })
        pid += 1

    # 3. Seedance 2.0 (60 prompts)
    spec_sd = ENGINE_SPECS[2]
    for i, s in enumerate(SCENE_SEEDS):
        code, dom_zh, dom_en, t_zh, t_en, set_en, set_zh, fg, lt, tex, snd, lut_id, amb_id, bgm_id, sfx_id = s
        mv_en, mv_zh = spec_sd["move_cycle"][i % len(spec_sd["move_cycle"])]
        dur = 5 if i % 3 != 2 else 10
        plat = "抖音 9:16 竖屏优先" if i % 2 == 0 else "视频号 16:9 横屏优先"
        prompt_zh = (
            f"【Seedance 2.0 运镜空镜 {dur}s · {plat}】{t_zh}，完全无人物无文字招牌。"
            f"镜头执行{mv_zh}，从前景层次平滑过渡至主景：{set_zh}。"
            f"画面光影通透层次分明，次级微动丝滑自然，锁定地平线无果冻畸变，4K电影胶片成片质感。"
        )
        prompt_en = (
            f"High-retention {dur}s empty-shot choreography featuring {set_en}. "
            f"Starting cleanly behind {fg}, the stabilized camera performs a {mv_en}, settling smoothly for editorial framing. "
            f"Bathed in {lt} with crisp {tex}, fluid natural micro-motion, locked shutter clarity, zero people, zero text."
        )
        items.append({
            "id": f"P{pid:03d}",
            "scene_code": code,
            "engine": spec_sd["engine"],
            "mode": spec_sd["mode"],
            "domain_zh": dom_zh,
            "domain_en": dom_en,
            "title_zh": f"{t_zh}（Seedance节奏空镜）",
            "title_en": f"{t_en} (Seedance 2.0)",
            "aspect_ratios": spec_sd["aspect_ratios"],
            "platform_fit": plat,
            "duration_s": dur,
            "camera_move_zh": mv_zh,
            "camera_move_en": mv_en,
            "prompt_zh": prompt_zh,
            "prompt_en": prompt_en,
            "negative_prompt": UNIVERSAL_NEGATIVE,
            "asset_pairing": {
                "lut_file": _resolve(lut_map, lut_id),
                "amb_file": _resolve(amb_map, amb_id),
                "bgm_file": _resolve(bgm_map, bgm_id),
                "sfx_file": _resolve(sfx_map, sfx_id),
            },
        })
        pid += 1

    # 4. MiniMax H3 (60 prompts — official 3-field multimodal format + 17k+5 frame alignment!)
    spec_h3 = ENGINE_SPECS[3]
    for i, s in enumerate(SCENE_SEEDS):
        code, dom_zh, dom_en, t_zh, t_en, set_en, set_zh, fg, lt, tex, snd, lut_id, amb_id, bgm_id, sfx_id = s
        dur_s, frames, res_str = spec_h3["frame_presets"][i % len(spec_h3["frame_presets"])]
        t1 = round(dur_s * 0.35, 1)
        t2 = round(dur_s * 0.72, 1)
        imd = (
            f"0.0s-{t1}s: Establishing an uninhabited cinema frame of {set_en}, foreground depth anchored by {fg}. "
            f"Steady natural lighting of {lt} reveals {tex} while initial environmental acoustics begin with {snd}. "
            f"{t1}s-{t2}s: The stabilized camera glides gently forward through layered atmospheric depth, intensifying light play and subtle micro-motion across natural surfaces as stereo ambient richness swells evenly. "
            f"{t2}s-{dur_s:.2f}s: Motion eases smoothly into a poised rule-of-thirds settling frame with clean negative space, zero people, zero text, and unbroken organic atmosphere."
        )
        soundscape = (
            f"Immersive 48kHz stereo environmental field recording featuring {snd}. "
            f"Clean natural acoustic depth with strictly zero human voices, zero speech, and zero artificial harshness."
        )
        music_line = (
            "None. Pure environmental soundscape only, ready for external NLE BGM/Underbed layering."
            if i % 2 == 0
            else f"Subtle minimalist purely instrumental pad entering softly at {t1}s and decaying gently without percussion."
        )
        items.append({
            "id": f"P{pid:03d}",
            "scene_code": code,
            "engine": spec_h3["engine"],
            "mode": spec_h3["mode"],
            "domain_zh": dom_zh,
            "domain_en": dom_en,
            "title_zh": f"{t_zh}（H3声画多模态）",
            "title_en": f"{t_en} (MiniMax H3 T2VA)",
            "aspect_ratios": [res_str],
            "duration_s": dur_s,
            "h3_frames_17k_plus_5": frames,
            "h3_resolution_32mult": res_str,
            "integrated_multimodal_description": imd,
            "overall_soundscape": soundscape,
            "non_diegetic_music": music_line,
            "prompt_zh": f"【MiniMax H3 {frames}帧/{res_str}】{t_zh}：{set_zh}。三段式音画时间轴同步自然声景，严格无人物无人声。",
            "negative_prompt": f"{UNIVERSAL_NEGATIVE}, {AUDIO_NEGATIVE}",
            "asset_pairing": {
                "lut_file": _resolve(lut_map, lut_id),
                "amb_file": _resolve(amb_map, amb_id),
                "bgm_file": _resolve(bgm_map, bgm_id),
                "sfx_file": _resolve(sfx_map, sfx_id),
            },
        })
        pid += 1

    # 5. LTX-Video 2.3 / 2.5 (60 prompts — official present-tense single-shot & multi-shot named cuts!)
    spec_ltx = ENGINE_SPECS[4]
    for i, s in enumerate(SCENE_SEEDS):
        code, dom_zh, dom_en, t_zh, t_en, set_en, set_zh, fg, lt, tex, snd, lut_id, amb_id, bgm_id, sfx_id = s
        fmt = spec_ltx["formats"][i % len(spec_ltx["formats"])]
        if fmt == "single-shot":
            dur = 6
            prompt_en = (
                f"A cinematic wide establishing shot captures a completely deserted environment of {set_en}. "
                f"Near the lens edge, {fg} frames the layered spatial perspective while {lt} sculpts every surface. "
                f"Fine physical detail highlights {tex} as gentle natural air currents and subtle light shifts ripple naturally across the frame. "
                f"Mounted on a motorized slider, the camera pushes smoothly forward at constant calm speed before settling on balanced negative space with zero people and zero signage. "
                f"Clean natural stereo audio carries {snd} with zero human speech and zero distracting noise."
            )
            prompt_zh = f"【LTX-2.3/2.5 单镜连贯 {dur}s】{t_zh}：{set_zh}。严格现在时态流畅段落，单镜平滑推进配纯净自然环境声。"
        else:
            dur = 9
            prompt_en = (
                f"[Shot 1 — 0s to 4.5s] A wide establishing shot presents a deserted expanse of {set_en} bathed in {lt}. "
                f"The stabilized camera glides steadily forward past {fg} while crisp atmosphere moves organically across the horizon. "
                f"Audio: clear stereo natural soundscape of {snd}, zero voices. "
                f"Hard cut to: "
                f"[Shot 2 — 4.5s to 9.0s] An intimate 100mm macro close-up locks tightly onto {tex} inside the exact same light and palette. "
                f"The lens executes a slow millimeter-precision lateral drift holding shallow crystalline focus with zero people and zero text. "
                f"Audio continuity: the broad environmental ambience shifts immediately into crisp close-miked tactile acoustic detail while preserving the identical serene acoustic space."
            )
            prompt_zh = f"【LTX-2.5 多镜头精准切镜 {dur}s】{t_zh}：远景建立硬切至同光色微观材质特写（{set_zh}），声音由远场无缝切近场拟音。"
        items.append({
            "id": f"P{pid:03d}",
            "scene_code": code,
            "engine": spec_ltx["engine"],
            "mode": f"LTX {fmt}",
            "ltx_format": fmt,
            "domain_zh": dom_zh,
            "domain_en": dom_en,
            "title_zh": f"{t_zh}（LTX-{fmt}）",
            "title_en": f"{t_en} (LTX {fmt})",
            "aspect_ratios": spec_ltx["aspect_ratios"],
            "duration_s": dur,
            "prompt_en": prompt_en,
            "prompt_zh": prompt_zh,
            "negative_prompt": f"{UNIVERSAL_NEGATIVE}, {AUDIO_NEGATIVE}",
            "asset_pairing": {
                "lut_file": _resolve(lut_map, lut_id),
                "amb_file": _resolve(amb_map, amb_id),
                "bgm_file": _resolve(bgm_map, bgm_id),
                "sfx_file": _resolve(sfx_map, sfx_id),
            },
        })
        pid += 1

    return {
        "schema_version": "v10.0",
        "title": "Universal Strictly People-Free Cinema Prompt Bank (300 Prompts)",
        "policy": "Zero people, zero faces, zero human voices, zero fixed character names, zero readable signage/watermarks.",
        "total_prompts": len(items),
        "engine_breakdown": {
            "Nano Banana Pro / Flux": 60,
            "Veo 3.1": 60,
            "Seedance 2.0": 60,
            "MiniMax H3": 60,
            "LTX-Video 2.3 / 2.5": 60,
        },
        "prompts": items,
    }


def build_transition_pairs_120(lut_map: dict[str, str], bgm_map: dict[str, str], sfx_map: dict[str, str]) -> dict:
    # Select balanced slice across all 11 cinematographic mechanisms: 11x10 + 10x1 = exact 120 unique pairs!
    assert len(MECHANISM_GROUPS) == 11
    quotas = [11] * 10 + [10]
    pairs_out: list[dict] = []
    tid = 1
    mech_counts: dict[str, int] = {}

    for grp, quota in zip(MECHANISM_GROUPS, quotas):
        m_key, m_zh, m_en, mv_en, mv_zh, dur_s, h3_fr, plist = grp
        mech_counts[m_key] = quota
        for rec in plist[:quota]:
            t_zh, t_en, cat_zh, a_en, a_zh, b_en, b_zh, br_en, br_zh, lut_id, sfx_id, bgm_pair_str = rec
            b_ids = [f"bgm_{tok.replace('bgm_', '')}" for tok in bgm_pair_str.split("/")]
            first_en = f"Pristine uninhabited cinema frame: {a_en}. Shot on 35mm cinema prime, natural optical depth, clean framing, zero people, zero text, zero watermarks."
            last_en = f"Pristine uninhabited cinema frame: {b_en}. Matching focal length and aspect ratio, natural optical clarity, zero people, zero text, zero watermarks."
            bridge_en = (
                f"Seamless {dur_s:.2f}s first-to-last-frame physical transition via {m_en}. "
                f"Camera executes a {mv_en}. Mid-transition physics: {br_en}, converging cleanly into the exact composition and exposure of the supplied last frame with zero crossfade ghosting, zero morphing artifacts, and zero people."
            )
            h3_fl2va = {
                "integrated_multimodal_description": (
                    f"0.0s-1.6s: Starting directly from the supplied first frame showing {a_en}, camera initiates a {mv_en}. "
                    f"1.6s-3.6s: {br_en.capitalize()} with continuous physical momentum and zero digital fade artifacts. "
                    f"3.6s-{dur_s:.2f}s: Motion eases naturally and resolves accurately onto the supplied last frame revealing {b_en}, completely empty with zero people."
                ),
                "overall_soundscape": f"Clean organic environmental soundscape bridging both spaces seamlessly with a crisp spatial whoosh at the midpoint peak; zero human voices.",
                "non_diegetic_music": "None. Ready for paired NLE FullMix/Underbed BGM and synced transition SFX.",
            }
            pairs_out.append({
                "id": f"T{tid:03d}",
                "category_zh": cat_zh,
                "transition_mechanism_key": m_key,
                "transition_mechanism_zh": m_zh,
                "transition_mechanism_en": m_en,
                "title_zh": t_zh,
                "title_en": t_en,
                "aspect_ratios": ["16:9", "9:16"],
                "recommended_duration_s": dur_s,
                "h3_frames_17k_plus_5": h3_fr,
                "recommended_models": ["Seedance 2.0", "MiniMax H3 (FL2VA)", "Veo 3.1", "LTX-Video 2.5"],
                "first_frame_prompt_en": first_en,
                "first_frame_prompt_zh": f"【首帧】{a_zh}（严格无人物、无文字水印、35mm电影光影）。",
                "last_frame_prompt_en": last_en,
                "last_frame_prompt_zh": f"【尾帧】{b_zh}（同焦段同画幅匹配、严格无人物、无文字水印）。",
                "bridge_motion_prompt_en": bridge_en,
                "bridge_motion_prompt_zh": f"【{m_zh} · {dur_s:.1f}s】{mv_zh}。{br_zh}，全程物理衔接无淡入淡出鬼影。",
                "h3_fl2va_block": h3_fl2va,
                "negative_prompt": f"{UNIVERSAL_NEGATIVE}, crossfade smear, dissolve ghosting, abrupt jump cut",
                "asset_pairing": {
                    "lut_file": _resolve(lut_map, lut_id),
                    "sfx_file": _resolve(sfx_map, sfx_id),
                    "bgm_files": [_resolve(bgm_map, bid) for bid in b_ids],
                },
            })
            tid += 1

    return {
        "schema_version": "v10.0",
        "title": "First-Frame to Last-Frame Seamless I2V/FL2V Transition Pairs (120 Pairs)",
        "policy": "Strictly people-free, face-free, voice-free, watermark-free physical transition formulas.",
        "total_pairs": len(pairs_out),
        "mechanism_breakdown": mech_counts,
        "pairs": pairs_out,
    }


def qa_people_free(text: str, ctx: str) -> None:
    # Strip explicit safe negative statements before auditing positive text
    cleaned = re.sub(
        r"\b(zero|no|without)\s+(people|pedestrians|human\s+voices|human\s+speech|voices|speech|hands|faces|persons|crowds)\b",
        "", text, flags=re.IGNORECASE,
    )
    banned = re.compile(
        r"\b(man|woman|girl|boy|child|person|people|crowd|pedestrian|tourist|portrait|face|faces|actor|actress|hand|hands|finger|fingers|dialogue|singing|vocals|narrator|speaker)\b",
        re.IGNORECASE,
    )
    m = banned.search(cleaned)
    if m:
        raise AssertionError(f"People/voice token '{m.group(0)}' leaked in {ctx}: {text[:160]}")


def main() -> None:
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    lut_map = _index_prefix(LUT_DIR, ".cube")
    amb_map = _index_prefix(AMB_DIR, ".wav")
    bgm_map = _index_prefix(BGM_DIR, ".wav")
    sfx_map = _index_prefix(SFX_DIR, ".wav")

    bank_300 = build_prompt_bank_300(lut_map, amb_map, bgm_map, sfx_map)
    pairs_120 = build_transition_pairs_120(lut_map, bgm_map, sfx_map)

    p300 = VAULT_DIR / "prompt_bank_300_universal.json"
    p120 = VAULT_DIR / "i2v_transition_pairs_120.json"
    p300.write_text(json.dumps(bank_300, ensure_ascii=False, indent=2), encoding="utf-8")
    p120.write_text(json.dumps(pairs_120, ensure_ascii=False, indent=2), encoding="utf-8")

    # Reload via json.loads and audit thoroughly!
    d300 = json.loads(p300.read_text(encoding="utf-8"))
    d120 = json.loads(p120.read_text(encoding="utf-8"))
    assert d300["total_prompts"] == 300 and len(d300["prompts"]) == 300
    assert d120["total_pairs"] == 120 and len(d120["pairs"]) == 120

    seen_p: set[str] = set()
    for item in d300["prompts"]:
        body = item.get("prompt_en") or item.get("integrated_multimodal_description", "")
        assert body not in seen_p, f"Duplicate prompt in {item['id']}"
        seen_p.add(body)
        for k in ("prompt_en", "flux_compact_en", "integrated_multimodal_description", "overall_soundscape", "non_diegetic_music"):
            if k in item:
                qa_people_free(item[k], f"{item['id']}.{k}")

    seen_t: set[str] = set()
    for pair in d120["pairs"]:
        key = (pair["first_frame_prompt_en"], pair["last_frame_prompt_en"])
        assert key not in seen_t, f"Duplicate pair in {pair['id']}"
        seen_t.add(key)
        for k in ("first_frame_prompt_en", "last_frame_prompt_en", "bridge_motion_prompt_en"):
            qa_people_free(pair[k], f"{pair['id']}.{k}")
        qa_people_free(pair["h3_fl2va_block"]["integrated_multimodal_description"], f"{pair['id']}.h3")

    print(f"[PASS] {p300.name}: {len(d300['prompts'])} unique prompts ({p300.stat().st_size // 1024} KB), json.loads + people-free + disk asset links OK")
    print(f"[PASS] {p120.name}: {len(d120['pairs'])} unique FL2V pairs ({p120.stat().st_size // 1024} KB), json.loads + people-free + disk asset links OK")


if __name__ == "__main__":
    main()
