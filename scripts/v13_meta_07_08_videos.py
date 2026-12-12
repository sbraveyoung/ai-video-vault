#!/usr/bin/env python3
"""Generate co-located <filename>.meta.json sidecars for all 20 showcase demos (07_) and 164 b-rolls (08_)."""

from __future__ import annotations

import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from meta_schema_common import (
    FFMPEG,
    ROOT,
    color_desc_zh,
    extract_midframe_stats,
    extract_semantics,
    ffprobe_media,
    load_manifest_index,
    make_slug,
    write_meta_json,
)

DEMO_CAT = "07_showcase_demo_成片样片"
BROLL_CAT = "08_broll_videos_动态自然空镜视频"


def _clean_zh_subject(filename: str) -> str:
    stem = Path(filename).stem
    parts = stem.split("_")
    core = parts[2:] if len(parts) >= 3 and parts[1].isdigit() else parts
    kept = []
    for p in core:
        if re.fullmatch(r"\d+x\d+", p, re.I):
            continue
        if re.fullmatch(r"\d+(?:\.\d+)?s", p, re.I):
            continue
        kept.append(p)
    return "·".join(kept) if kept else stem


def _genre_fit_video(ar: str, name: str, is_demo: bool) -> list[str]:
    if ar == "9:16":
        base = ["short_drama_9x16", "douyin_short", "kuaishou_short", "xiaohongshu_9x16"]
    elif ar == "16:9":
        base = ["wechat_mid_16x9", "bilibili_16x9", "youtube_16x9", "documentary_16x9"]
    else:
        base = ["short_drama_9x16", "douyin_short", "wechat_mid_16x9"]
    if is_demo:
        base.append("showcase_reference")
    if any(k in name for k in ("古风", "仙侠", "国风", "敦煌", "宫墙", "江南", "水墨", "皇宫", "竹")):
        base.append("costume_xianxia")
    if any(k in name for k in ("赛博", "科技", "太空", "数据", "全息", "矩阵")):
        base.append("tech_scifi")
    if any(k in name for k in ("商业", "展台", "品牌", "TVC", "俯拍")):
        base.append("brand_tvc")
    return list(dict.fromkeys(base))[:6]


def _process_video(p: Path, cat_dir: str, manifest: dict[str, dict[str, Any]]) -> str:
    rel = p.relative_to(ROOT).as_posix()
    m_item = manifest.get(rel, {})
    is_demo = cat_dir == DEMO_CAT

    probe = ffprobe_media(p)
    dur = probe.get("duration_sec", 0.0)
    rgb_stats = extract_midframe_stats(p, dur)
    w = probe.get("width", 0)
    h = probe.get("height", 0)
    ar = probe.get("aspect_ratio", "unknown")
    fps = probe.get("fps", 0.0)
    has_audio = bool(probe.get("has_audio", False))
    acodec = probe.get("audio_codec")
    vcodec = probe.get("video_codec", "")
    pix_fmt = probe.get("pix_fmt", "")

    measured = {
        "file_size_bytes": probe["file_size_bytes"],
        "width": w,
        "height": h,
        "aspect_ratio": ar,
        "fps": fps,
        "duration_sec": dur,
        "video_codec": vcodec,
        "pix_fmt": pix_fmt,
        "has_audio": has_audio,
        "audio_codec": acodec,
        **rgb_stats,
    }
    if has_audio:
        measured["sample_rate"] = probe.get("sample_rate", 0)
        measured["channels"] = probe.get("channels", 0)

    zh_subj = _clean_zh_subject(p.name)
    usage = m_item.get("usage", "")
    sem = extract_semantics(p.name, usage)
    en_core = ", ".join(sem["en_terms"][:4]) if sem["en_terms"] else ("edited showcase demo" if is_demo else "atmospheric natural b-roll")
    opp_ar = "16:9 横屏" if ar == "9:16" else "9:16 竖屏"
    luma = rgb_stats["mean_luma"]
    sub_hint = "画面偏暗可直接压亮白/金色字幕" if luma < 90 else (
        "画面偏亮，叠加白字前请配暗场渐变遮罩（如 ui_14/ui_21）" if luma > 155 else "画面明度适中，适配描边或毛玻璃字幕条"
    )

    if is_demo:
        is_demo01 = p.name.startswith("demo_01_")
        is_demo02 = p.name.startswith("demo_02_")
        contains_people = is_demo01
        contains_vocals = is_demo01 or is_demo02
        vo_note = "（含 V1 演示中文配音与角色半身定妆画面）" if is_demo01 else (
            "（含 V1 演示中文口播配音）" if is_demo02 else "（纯音乐/环境音混音，无人物无人声）"
        )
        summary_zh = (
            f"全链路组装成片样片「{zh_subj}」{vo_note}（{w}x{h} / {ar}，{fps}fps，{dur}s，{vcodec}/{pix_fmt}），"
            f"实测中帧呈{color_desc_zh(rgb_stats)}，{'含 ' + str(acodec) + ' 立体声混音' if has_audio else '静音画面'}。"
        )
        summary_en = (
            f"Assembled showcase reference video ({en_core}, {w}x{h}, {ar}, {fps}fps, {dur}s, "
            f"{'with audio' if has_audio else 'silent'}); mid-frame {rgb_stats['color_temp_feel']} palette, mean luma {luma}."
        )
        director = (
            f"剪辑范本与节奏标杆：用于给 AI 导演对齐同类题材的镜头切换节奏、LUT 影调力度、转场叠化方式与音画混音比例；"
            f"可先提取关键帧或拆段作片头模板参考，{sub_hint}。"
        )
        when_use = f"风格定调参考、客户提案样片展示、AI 自动剪辑节奏/配色/字幕排版的 Golden Reference 基准对照。"
        if contains_vocals:
            avoid = (
                f"本样片已烘焙 V1 中文配音{'及主角定妆人像' if contains_people else ''}与片头贴片，"
                f"严禁当作无声干净空镜直接剪入其他短剧正片，也勿强行拉伸适配{opp_ar}。"
            )
        else:
            avoid = f"本样片已烘焙完整转场、调色与混音母带，请勿当作未调色原始底片二次套重 LUT，切勿直接拉伸适配{opp_ar}。"

        ff_snip = (
            f"{FFMPEG} -ss 0 -t {min(dur, 6.0):.1f} -i '{rel}' "
            f"-c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 192k showcase_excerpt.mp4"
        )
        moods = (sem["mood_tags"] + ["成片范本", "高质混剪", "视听基准"])[:5]
        scenes = (sem["scene_tags"] + ["样片参考", f"{ar}成片", "全链路演示"])[:5]
        payload = {
            "schema_version": "1.0",
            "asset_id": make_slug("07", p.name),
            "file_name": p.name,
            "relative_path": rel,
            "category": DEMO_CAT,
            "subcategory": DEMO_CAT,
            "asset_type": "video_showcase",
            "summary_zh": summary_zh,
            "summary_en": summary_en,
            "ai_director_notes_zh": director,
            "when_to_use_zh": when_use,
            "avoid_when_zh": avoid,
            "narrative_role": "showcase_reference",
            "mood_tags": list(dict.fromkeys(moods))[:5],
            "scene_tags": list(dict.fromkeys(scenes))[:5],
            "genre_fit": _genre_fit_video(ar, p.name, is_demo=True),
            "contains_people": contains_people,
            "contains_vocals": contains_vocals,
            "compositing": {
                "mode": "reference_or_tool",
                "has_alpha": False,
                "loopable": False,
                "recommended_gain_db": 0.0 if has_audio else None,
                "ffmpeg_snippet": ff_snip,
            },
            "measured_tech": measured,
        }
    else:
        is_split = "双屏" in p.name
        is_235 = "宽银幕235" in p.name or "235" in p.name
        is_tl = "延时" in p.name
        special_tag = (
            "（内置双屏对照构图）" if is_split else (
                "（已内置 2.35:1 电影宽银幕黑边）" if is_235 else (
                    "（昼夜/气象时空延时运镜）" if is_tl else ""
                )
            )
        )
        summary_zh = (
            f"无人物无人声动态空镜视频「{zh_subj}」{special_tag}（{w}x{h} / {ar}，{fps}fps，{dur}s，{vcodec}/{pix_fmt}），"
            f"自带原生运镜与{'立体声环境音' if has_audio else '纯视频轨'}，实测中帧呈{color_desc_zh(rgb_stats)}。"
        )
        summary_en = (
            f"Clean no-people, no-vocals dynamic B-roll clip ({en_core}, {w}x{h}, {ar}, {fps}fps, {dur}s, "
            f"{'embedded ambient audio' if has_audio else 'video only'}); mid-frame {rgb_stats['color_temp_feel']} tone, mean luma {luma}."
        )
        director = (
            f"情绪转场与定场空镜直用轨：建议截取 2.0-4.5s 段落以 0.4s 叠化或转场闪白切入，{sub_hint}；"
            f"{'内置环境音可直接压至 -24 dB 留作真实空间底噪，或加 -an 静音后改配四轨独立音频。' if has_audio else '本素材无音轨，请搭配 02_ambience 与 BGM 补齐听感。'}"
        )
        when_use = (
            f"短剧/中视频场景切换呼吸镜头、旁白金句铺底画面、时空流转提示及片头片尾氛围建立。"
            + (f"（{usage}）" if usage else "")
        )
        extra_avoid = (
            "画面已内置 2.35:1 遮幅黑边，严禁再次叠加 ui_02/ui_44 遮幅导致双层黑边；" if is_235 else (
                "画面已是双屏构图，勿再套用外部分屏遮罩（如 ui_10/ui_11）；" if is_split else ""
            )
        )
        avoid = f"{extra_avoid}严禁将 {ar} 空镜直接非等比拉伸到{opp_ar}画布；勿与高饱和冲突色调的 LUT 过度叠加导致色带断层。"

        audio_part = "-af 'volume=-24dB,afade=t=in:st=0:d=0.3,afade=t=out:st=4.5:d=0.5' -c:a aac -b:a 192k" if has_audio else "-an"
        ff_snip = (
            f"{FFMPEG} -ss 0 -t {min(dur, 5.0):.1f} -i '{rel}' "
            f"-vf 'fade=t=in:st=0:d=0.35,fade=t=out:st={max(0.5, min(dur, 5.0) - 0.45):.2f}:d=0.45,format=yuv420p' "
            f"-c:v libx264 -crf 18 {audio_part} broll_cut.mp4"
        )
        moods = (sem["mood_tags"] + ["电影空镜", "情绪过渡", "即拖直用"])[:5]
        scenes = (sem["scene_tags"] + ["动态空镜", f"{ar}视频", "无人物镜头"])[:5]
        payload = {
            "schema_version": "1.0",
            "asset_id": make_slug("08", p.name),
            "file_name": p.name,
            "relative_path": rel,
            "category": BROLL_CAT,
            "subcategory": BROLL_CAT,
            "asset_type": "video_broll",
            "summary_zh": summary_zh,
            "summary_en": summary_en,
            "ai_director_notes_zh": director,
            "when_to_use_zh": when_use,
            "avoid_when_zh": avoid,
            "narrative_role": "broll_atmosphere",
            "mood_tags": list(dict.fromkeys(moods))[:5],
            "scene_tags": list(dict.fromkeys(scenes))[:5],
            "genre_fit": _genre_fit_video(ar, p.name, is_demo=False),
            "contains_people": False,
            "contains_vocals": False,
            "compositing": {
                "mode": "direct_track",
                "has_alpha": False,
                "loopable": False,
                "recommended_gain_db": -24.0 if has_audio else None,
                "ffmpeg_snippet": ff_snip,
            },
            "measured_tech": measured,
        }

    write_meta_json(p, payload)
    return rel


def main() -> None:
    t0 = time.time()
    manifest = load_manifest_index()
    jobs: list[tuple[Path, str]] = []
    for cat in (DEMO_CAT, BROLL_CAT):
        base = ROOT / cat
        files = sorted([
            x for x in base.rglob("*")
            if x.is_file() and x.name != ".DS_Store" and not x.name.endswith(".meta.json")
        ])
        for f in files:
            jobs.append((f, cat))

    with ThreadPoolExecutor(max_workers=8) as ex:
        done = list(ex.map(lambda jc: _process_video(jc[0], jc[1], manifest), jobs))

    n_demo = sum(1 for r in done if r.startswith(DEMO_CAT))
    n_broll = sum(1 for r in done if r.startswith(BROLL_CAT))
    print(f"[OK] 07_showcase ({n_demo}) + 08_broll ({n_broll}) = {len(done)} sidecars in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
