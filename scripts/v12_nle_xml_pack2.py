#!/usr/bin/env python3
"""V12f: Generate 6 Premiere/FCPX XMEML v5 timeline templates (nle_07..12.xml)
in 16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/.
Dynamically resolves real existing workspace asset paths and verifies XML with ElementTree.
"""

from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
NLE_DIR = ROOT / "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化" / "nle_macros_and_scripts"


def _find(rel_dir: str, prefix: str, suffix: str = "") -> str:
    d = ROOT / rel_dir
    for p in sorted(d.iterdir()):
        if p.is_file() and p.name.startswith(prefix) and p.name.endswith(suffix):
            return f"{rel_dir}/{p.name}"
    raise FileNotFoundError(f"Asset not found: {rel_dir}/{prefix}*{suffix}")


def _clip_xml(cid: str, name: str, start: int, end: int, rel_path: str, fid: str, fps: int = 30) -> str:
    dur = end - start
    fname = Path(rel_path).name
    return (
        f'          <clipitem id="{cid}">\n'
        f'            <name>{name}</name>\n'
        f'            <duration>{dur}</duration>\n'
        f'            <rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>\n'
        f'            <start>{start}</start><end>{end}</end><in>0</in><out>{dur}</out>\n'
        f'            <file id="{fid}">\n'
        f'              <name>{fname}</name>\n'
        f'              <pathurl>file://localhost/{rel_path}</pathurl>\n'
        f'            </file>\n'
        f'          </clipitem>\n'
    )


def _build_xmeml(
    seq_id: str,
    seq_name: str,
    dur: int,
    w: int,
    h: int,
    v_tracks: list[list[tuple]],
    a_tracks: list[list[tuple]],
    markers: list[tuple[str, str, int]],
    fps: int = 30,
) -> str:
    vt_xml = ""
    for ti, track in enumerate(v_tracks, 1):
        items = "".join(_clip_xml(c[0], c[1], c[2], c[3], c[4], c[5], fps) for c in track)
        vt_xml += f"        <track>\n{items}        </track>\n"
    at_xml = ""
    for ti, track in enumerate(a_tracks, 1):
        items = "".join(_clip_xml(c[0], c[1], c[2], c[3], c[4], c[5], fps) for c in track)
        at_xml += f"        <track>\n{items}        </track>\n"
    mk_xml = "".join(
        f"    <marker><name>{m[0]}</name><comment>{m[1]}</comment><in>{m[2]}</in><out>-1</out></marker>\n"
        for m in markers
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<xmeml version="5">\n'
        f'  <sequence id="{seq_id}">\n'
        f'    <name>{seq_name}</name>\n'
        f'    <duration>{dur}</duration>\n'
        f'    <rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>\n'
        '    <media>\n'
        '      <video>\n'
        '        <format>\n'
        '          <samplecharacteristics>\n'
        f'            <rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>\n'
        f'            <width>{w}</width>\n'
        f'            <height>{h}</height>\n'
        '            <pixelaspectratio>square</pixelaspectratio>\n'
        '            <fielddominance>none</fielddominance>\n'
        '          </samplecharacteristics>\n'
        '        </format>\n'
        f'{vt_xml}'
        '      </video>\n'
        '      <audio>\n'
        '        <format><samplecharacteristics><samplerate>48000</samplerate><depth>16</depth></samplecharacteristics></format>\n'
        f'{at_xml}'
        '      </audio>\n'
        '    </media>\n'
        f'{mk_xml}'
        '  </sequence>\n'
        '</xmeml>\n'
    )


def main() -> None:
    NLE_DIR.mkdir(parents=True, exist_ok=True)
    B = "08_broll_videos_动态自然空镜视频"
    T = "03_transitions_视频转场"
    FT = "02_audio_音频素材/full_tracks_完整结构长配乐_60s"
    ST = "02_audio_音频素材/stingers_and_logos_片头片尾音效标识"
    SF = "02_audio_音频素材/sfx_高频音效"
    AM = "02_audio_音频素材/ambience_自然环境底噪"
    IN = "22_infographic_and_data_videos_数据图表与科普动效视频"

    # nle_07: 3-Act 60s Episode Skeleton (9:16, 1800 frames @30fps)
    b_ep = [_find(B, f"broll_{i:02d}_", ".mp4") for i in [1, 8, 12, 76, 84, 94, 5, 99, 6, 3]]
    t_ep = [_find(T, f"trans_{i:02d}_", ".mp4") for i in [1, 2, 4, 9]]
    v1_07 = [(f"v1-s{i+1}", f"ActShot_{i+1:02d}_6s", i * 180, (i + 1) * 180, p, f"fb-07-{i+1}") for i, p in enumerate(b_ep)]
    v2_07 = [
        ("v2-t1", "Act1_To_Act2_Transition", 342, 378, t_ep[0], "ft-07-1"),
        ("v2-t2", "Midpoint_Turn_Transition", 882, 918, t_ep[1], "ft-07-2"),
        ("v2-t3", "Act2_To_Climax_Transition", 1242, 1278, t_ep[2], "ft-07-3"),
        ("v2-t4", "Finale_Hit_Transition", 1602, 1638, t_ep[3], "ft-07-4"),
    ]
    a_07 = [
        [("a1-score", "FullScore_60s_Bed", 0, 1800, _find(FT, "track_03_", ".wav"), "fa-07-1")],
        [("a2-amb", "Ambience_Bed_Loop", 0, 1800, _find(AM, "amb_02_", ".wav"), "fa-07-2")],
        [
            ("a3-sfx1", "Hook_Impact", 0, 90, _find(SF, "sfx_01_", ".wav"), "fa-07-3"),
            ("a3-sfx2", "Midpoint_Riser", 810, 900, _find(SF, "sfx_03_", ".wav"), "fa-07-4"),
            ("a3-sting", "Episode_Cliffhanger_Sting", 1680, 1800, _find(ST, "sting_56_", ".wav"), "fa-07-5"),
        ],
    ]
    mk_07 = [
        ("ACT1_HOOK", "0-12s 黄金开场悬念建立", 0),
        ("ACT2_CONFLICT", "12-42s 冲突升级与线索中点", 360),
        ("ACT3_CLIMAX", "42-56s 高潮反转爆发", 1260),
        ("CLIFFHANGER", "56-60s 集尾定格钩子", 1680),
    ]

    # nle_08: 16:9 Infographic Explainer Skeleton (45s = 1350 frames)
    v1_08 = [
        ("v1-bg1", "Chapter01_Intro_16x9", 0, 300, _find(B, "broll_96_", ".mp4"), "fb-08-1"),
        ("v1-bg2", "Chapter02_Data1_16x9", 300, 600, _find(IN, "info_01_", ".mp4"), "fb-08-2"),
        ("v1-bg3", "Chapter03_Data2_16x9", 600, 900, _find(IN, "info_03_", ".mp4"), "fb-08-3"),
        ("v1-bg4", "Chapter04_Trend_16x9", 900, 1140, _find(IN, "info_05_", ".mp4"), "fb-08-4"),
        ("v1-bg5", "Chapter05_Summary_16x9", 1140, 1350, _find(B, "broll_95_", ".mp4"), "fb-08-5"),
    ]
    v2_08 = [
        ("v2-t1", "Chapter_Wipe_01", 282, 318, _find(T, "trans_06_", ".mp4"), "ft-08-1"),
        ("v2-t2", "Chapter_Wipe_02", 582, 618, _find(T, "trans_04_", ".mp4"), "ft-08-2"),
        ("v2-t3", "Chapter_Wipe_03", 882, 918, _find(T, "trans_01_", ".mp4"), "ft-08-3"),
    ]
    a_08 = [
        [("a1-score", "Finance_Explainer_Score", 0, 1350, _find(FT, "track_08_", ".wav"), "fa-08-1")],
        [
            ("a2-ident", "Finance_Ident_Open", 0, 84, _find(ST, "sting_45_", ".wav"), "fa-08-2"),
            ("a2-chime1", "Chart_Pop_Cue", 300, 360, _find(SF, "sfx_05_", ".wav"), "fa-08-3"),
            ("a2-outro", "Finance_Outro_Sting", 1254, 1350, _find(ST, "sting_46_", ".wav"), "fa-08-4"),
        ],
    ]
    mk_08 = [
        ("CH01_THESIS", "提出核心宏观议题", 0),
        ("CH02_BARS", "柱状数据可视化展开", 300),
        ("CH03_COMPARE", "分组横向对比", 600),
        ("CH04_TREND", "趋势突破曲线结论", 900),
        ("CH05_RECAP", "金句复盘收束", 1140),
    ]

    # nle_09: Before/After Comparison Timeline (16:9, 24s = 720 frames)
    v1_09 = [
        ("v1-before1", "Pair01_Before_Base", 0, 240, _find(B, "broll_01_", ".mp4"), "fb-09-1"),
        ("v1-before2", "Pair02_Before_Base", 240, 480, _find(B, "broll_05_", ".mp4"), "fb-09-2"),
        ("v1-before3", "Pair03_Before_Base", 480, 720, _find(B, "broll_08_", ".mp4"), "fb-09-3"),
    ]
    v2_09 = [
        ("v2-after1", "Pair01_After_TopCrop50", 0, 240, _find(B, "broll_06_", ".mp4"), "fb-09-4"),
        ("v2-after2", "Pair02_After_TopCrop50", 240, 480, _find(B, "broll_03_", ".mp4"), "fb-09-5"),
        ("v2-after3", "Pair03_After_TopCrop50", 480, 720, _find(B, "broll_94_", ".mp4"), "fb-09-6"),
    ]
    v3_09 = [
        ("v3-wipe1", "Center_Divider_Wipe_01", 222, 258, _find(T, "trans_04_", ".mp4"), "ft-09-1"),
        ("v3-wipe2", "Center_Divider_Wipe_02", 462, 498, _find(T, "trans_08_", ".mp4"), "ft-09-2"),
    ]
    a_09 = [
        [("a1-bgm", "Showcase_Pulse_Bed", 0, 720, _find(FT, "track_33_", ".wav"), "fa-09-1")],
        [
            ("a2-sw1", "Swipe_Reveal_01", 225, 270, _find(SF, "sfx_02_", ".wav"), "fa-09-2"),
            ("a2-sw2", "Swipe_Reveal_02", 465, 510, _find(SF, "sfx_02_", ".wav"), "fa-09-3"),
        ],
    ]
    mk_09 = [
        ("COMPARE_01", "第一组前后对比（V2右半裁剪）", 0),
        ("COMPARE_02", "第二组前后对比（LUT/画质对照）", 240),
        ("COMPARE_03", "第三组前后对比（终版展示）", 480),
    ]

    # nle_10: Multi-Track 4-Bus Audio Template (16:9, 60s = 1800 frames, 4 dedicated audio buses)
    v1_10 = [
        ("v1-guide", "Master_Reference_Picture_60s", 0, 1800, _find(B, "broll_96_", ".mp4"), "fb-10-1"),
    ]
    a_10 = [
        [("bus1-lead", "BUS1_LeadCue_DuckTrigger_-14LUFS", 0, 120, _find(ST, "sting_46_", ".wav"), "fa-10-1")],
        [("bus2-bgm", "BUS2_FullScore_DuckBed_-22dB", 0, 1800, _find(FT, "track_30_", ".wav"), "fa-10-2")],
        [("bus3-amb", "BUS3_Ambience_RoomTone_-28dB", 0, 1800, _find(AM, "amb_01_", ".wav"), "fa-10-3")],
        [
            ("bus4-sfx1", "BUS4_SFX_Boom_01", 0, 90, _find(SF, "sfx_01_", ".wav"), "fa-10-4"),
            ("bus4-sfx2", "BUS4_SFX_Riser_Mid", 810, 900, _find(SF, "sfx_03_", ".wav"), "fa-10-5"),
            ("bus4-sfx3", "BUS4_SFX_Sting_End", 1650, 1800, _find(ST, "sting_58_", ".wav"), "fa-10-6"),
        ],
    ]
    mk_10 = [
        ("BUS1_REF", "A1 主导提示轨（侧链闪避触发源）", 0),
        ("BUS2_SCORE", "A2 完整配乐轨（-22dB 侧链压缩）", 300),
        ("BUS3_AMB", "A3 环境底噪轨（-28dB 持续铺底）", 900),
        ("BUS4_SFX", "A4 卡点音效与Stinger独立总线", 1650),
    ]

    # nle_11: Rapid 15s Hook Montage (9:16, 15s = 450 frames, 10 fast 1.5s cuts!)
    b_11 = [_find(B, f"broll_{i:02d}_", ".mp4") for i in [1, 2, 3, 4, 5, 6, 7, 8, 76, 84]]
    v1_11 = [(f"v1-h{i+1}", f"FastHook_{i+1:02d}_1.5s", i * 45, (i + 1) * 45, p, f"fb-11-{i+1}") for i, p in enumerate(b_11)]
    v2_11 = [
        ("v2-flash1", "Beat_Flash_01", 80, 100, _find(T, "trans_01_", ".mp4"), "ft-11-1"),
        ("v2-flash2", "Beat_Flash_02", 170, 190, _find(T, "trans_02_", ".mp4"), "ft-11-2"),
        ("v2-flash3", "Beat_Flash_03", 260, 280, _find(T, "trans_04_", ".mp4"), "ft-11-3"),
        ("v2-flash4", "Beat_Flash_04", 350, 370, _find(T, "trans_09_", ".mp4"), "ft-11-4"),
    ]
    a_11 = [
        [("a1-drums", "Hyper_150BPM_DrumLoop", 0, 450, _find("02_audio_音频素材/rhythm_drums_卡点鼓组与节拍循环", "drum_47_", ".wav"), "fa-11-1")],
        [
            ("a2-hit1", "Hit_01", 0, 45, _find(SF, "sfx_01_", ".wav"), "fa-11-2"),
            ("a2-hit2", "Hit_05", 180, 225, _find(SF, "sfx_04_", ".wav"), "fa-11-3"),
            ("a2-end", "Hook_End_Sting", 360, 450, _find(ST, "sting_54_", ".wav"), "fa-11-4"),
        ],
    ]
    mk_11 = [(f"BEAT_{i+1:02d}", f"1.5s 极速卡点切换 #{i+1}", i * 45) for i in range(10)]

    # nle_12: Dual-Language Cinema Documentary Template (16:9, 48s = 1440 frames)
    b_12 = [_find(B, f"broll_{i:02d}_", ".mp4") for i in [1, 2, 3, 4, 5, 6]]
    v1_12 = [(f"v1-doc{i+1}", f"DocScene_{i+1:02d}_8s", i * 240, (i + 1) * 240, p, f"fb-12-{i+1}") for i, p in enumerate(b_12)]
    v2_12 = [
        ("v2-diss1", "Soft_Cloud_Wipe_01", 462, 498, _find(T, "trans_07_", ".mp4"), "ft-12-1"),
        ("v2-diss2", "Soft_Ink_Wipe_02", 942, 978, _find(T, "trans_03_", ".mp4"), "ft-12-2"),
    ]
    a_12 = [
        [("a1-doc-score", "Documentary_Strings_Bed", 0, 1440, _find(FT, "track_30_", ".wav"), "fa-12-1")],
        [("a2-doc-amb", "Nature_Wind_Stream_Amb", 0, 1440, _find(AM, "amb_07_", ".wav"), "fa-12-2")],
        [("a3-doc-outro", "Doc_Finale_Ident", 1320, 1440, _find(ST, "sting_42_", ".wav"), "fa-12-3")],
    ]
    mk_12 = [
        ("PROLOGUE", "0-16s 航拍序幕与双语大字幕", 0),
        ("CHAPTER_01", "16-32s 地貌演变中段叙事", 480),
        ("EPILOGUE", "32-48s 留白收束与片尾字幕", 960),
    ]

    specs = [
        ("nle_07_三幕式60秒竖屏短剧完整骨架_3Act60sEpisodeSkeleton.xml",
         _build_xmeml("seq-nle-07-3act-60s", "NLE_07_三幕式60秒竖屏短剧完整骨架", 1800, 1080, 1920, [v1_07, v2_07], a_07, mk_07)),
        ("nle_08_16x9横屏信息图数据科普骨架_16x9InfographicExplainer.xml",
         _build_xmeml("seq-nle-08-16x9-infographic", "NLE_08_16x9横屏信息图数据科普骨架", 1350, 1920, 1080, [v1_08, v2_08], a_08, mk_08)),
        ("nle_09_前后对比双画幅分屏时间线_BeforeAfterComparison.xml",
         _build_xmeml("seq-nle-09-before-after", "NLE_09_前后对比双画幅分屏时间线", 720, 1920, 1080, [v1_09, v2_09, v3_09], a_09, mk_09)),
        ("nle_10_四轨母带总线混音模板_MultiTrack4BusAudio.xml",
         _build_xmeml("seq-nle-10-4bus-audio", "NLE_10_四轨母带总线混音模板", 1800, 1920, 1080, [v1_10], a_10, mk_10)),
        ("nle_11_15秒极速黄金钩子快剪蒙太奇_Rapid15sHookMontage.xml",
         _build_xmeml("seq-nle-11-rapid-15s-hook", "NLE_11_15秒极速黄金钩子快剪蒙太奇", 450, 1080, 1920, [v1_11, v2_11], a_11, mk_11)),
        ("nle_12_双语宽银幕纪录片时间线模板_DualLangCinemaDoc.xml",
         _build_xmeml("seq-nle-12-duallang-doc", "NLE_12_双语宽银幕纪录片时间线模板", 1440, 1920, 1080, [v1_12, v2_12], a_12, mk_12)),
    ]

    for fname, xml_str in specs:
        ET.fromstring(xml_str)
        p = NLE_DIR / fname
        p.write_text(xml_str, encoding="utf-8")
        print(f"  OK {fname} ({p.stat().st_size} B)")


if __name__ == "__main__":
    main()
