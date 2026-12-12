#!/usr/bin/env python3
"""Build Deliverable 3: 24_callout_and_kinetic_cards_动态信息卡与标注贴片/
28 pre-rendered 60fps animated clips (card_01..card_28.mp4, 14x 1920x1080 + 14x 1080x1920, 3-4s)
EACH muxed with crisp 48kHz stereo pop/whoosh/chime AAC SFX + 12 true VP9 yuva420p Alpha .webm companions.
Strictly ZERO humans, faces, body parts (NO hands/thumbs!), animals, or human voices.
"""

from __future__ import annotations

import concurrent.futures
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from v11_common import (
    DIR_CARDS,
    DualVideoEncoder,
    synth_card_sfx,
    verify_mp4,
    verify_webm_alpha,
)
from v11c_card_renderers import (
    render_callout_pointer,
    render_chapter_opener,
    render_icon_micro_badge,
    render_news_banner,
    render_star_rating,
    render_step_badge,
)

FPS = 60

P_CYAN = ((32, 200, 255), (0, 245, 215), (230, 252, 255))
P_GOLD = ((245, 185, 45), (255, 225, 110), (255, 250, 225))
P_NEON = ((165, 75, 255), (55, 225, 255), (245, 235, 255))
P_CORAL = ((255, 78, 108), (255, 175, 65), (255, 242, 235))
P_EMERALD = ((25, 228, 145), (85, 245, 200), (235, 255, 245))
P_NEWS = ((235, 38, 52), (255, 205, 65), (255, 245, 240))
P_FIN = ((30, 128, 245), (85, 215, 255), (225, 245, 255))

# 28 cards: exact 14x 1920x1080 + 14x 1080x1920, 12 with VP9 Alpha WebM
# (stem, w, h, dur, with_webm, kind, param, style_i, pal, sfx_cues)
SPECS: list[tuple[str, int, int, float, bool, str, object, int, tuple, list[tuple[float, str, float]]]] = [
    # 10 Numbered Step Badges (01..10): 5x 9:16 + 5x 16:9, 4 Alpha WebMs (#1..#4)
    ("card_01_数字步骤徽章01弹窗_StepBadge01_9x16_3s", 1080, 1920, 3.0, True, "step", 1, 0, P_CYAN, [(0.06, "pop", 520), (0.14, "chime", 880), (2.55, "out", 420)]),
    ("card_02_数字步骤徽章02弹窗_StepBadge02_16x9_3s", 1920, 1080, 3.0, False, "step", 2, 1, P_GOLD, [(0.06, "pop", 560), (0.14, "chime", 940), (2.55, "out", 440)]),
    ("card_03_数字步骤徽章03弹窗_StepBadge03_9x16_3s", 1080, 1920, 3.0, True, "step", 3, 2, P_NEON, [(0.06, "pop", 600), (0.14, "chime", 990), (2.55, "out", 460)]),
    ("card_04_数字步骤徽章04弹窗_StepBadge04_16x9_3s", 1920, 1080, 3.0, False, "step", 4, 3, P_CORAL, [(0.06, "pop", 540), (0.14, "chime", 900), (2.55, "out", 420)]),
    ("card_05_数字步骤徽章05弹窗_StepBadge05_9x16_3s", 1080, 1920, 3.0, True, "step", 5, 0, P_EMERALD, [(0.06, "pop", 580), (0.14, "chime", 960), (2.55, "out", 450)]),
    ("card_06_数字步骤徽章06弹窗_StepBadge06_16x9_3s", 1920, 1080, 3.0, False, "step", 6, 1, P_CYAN, [(0.06, "pop", 620), (0.14, "chime", 1040), (2.55, "out", 470)]),
    ("card_07_数字步骤徽章07弹窗_StepBadge07_9x16_3s", 1080, 1920, 3.0, False, "step", 7, 2, P_GOLD, [(0.06, "pop", 550), (0.14, "chime", 920), (2.55, "out", 430)]),
    ("card_08_数字步骤徽章08弹窗_StepBadge08_16x9_3s", 1920, 1080, 3.0, True, "step", 8, 3, P_NEON, [(0.06, "pop", 640), (0.14, "chime", 1080), (2.55, "out", 480)]),
    ("card_09_数字步骤徽章09弹窗_StepBadge09_9x16_3s", 1080, 1920, 3.0, False, "step", 9, 0, P_CORAL, [(0.06, "pop", 590), (0.14, "chime", 980), (2.55, "out", 450)]),
    ("card_10_数字步骤徽章10弹窗_StepBadge10_16x9_3s", 1920, 1080, 3.0, False, "step", 10, 1, P_EMERALD, [(0.06, "pop", 660), (0.14, "chime", 1120), (2.55, "out", 490)]),

    # 5 Chapter Openers (PART 01..PART 05): 3x 16:9 + 2x 9:16, 2 Alpha WebMs (#5..#6)
    ("card_11_章节片头卡片PART01_ChapterPart01_16x9_4s", 1920, 1080, 4.0, True, "chapter", 1, 0, P_GOLD, [(0.08, "whoosh", 280), (0.26, "sting", 330), (0.60, "shimmer", 880), (3.45, "out", 300)]),
    ("card_12_章节片头卡片PART02_ChapterPart02_9x16_4s", 1080, 1920, 4.0, False, "chapter", 2, 0, P_CYAN, [(0.08, "whoosh", 300), (0.26, "sting", 370), (0.60, "shimmer", 940), (3.45, "out", 310)]),
    ("card_13_章节片头卡片PART03_ChapterPart03_16x9_4s", 1920, 1080, 4.0, True, "chapter", 3, 0, P_NEON, [(0.08, "whoosh", 320), (0.26, "sting", 392), (0.60, "shimmer", 990), (3.45, "out", 320)]),
    ("card_14_章节片头卡片PART04_ChapterPart04_9x16_4s", 1080, 1920, 4.0, False, "chapter", 4, 0, P_CORAL, [(0.08, "whoosh", 290), (0.26, "sting", 349), (0.60, "shimmer", 910), (3.45, "out", 300)]),
    ("card_15_章节片头卡片PART05_ChapterPart05_16x9_4s", 1920, 1080, 4.0, False, "chapter", 5, 0, P_EMERALD, [(0.08, "whoosh", 330), (0.26, "sting", 440), (0.60, "shimmer", 1046), (3.45, "out", 330)]),

    # 5 Callout Pins & Spotlight Pointer Lines: 2x 16:9 + 3x 9:16, 3 Alpha WebMs (#7..#9)
    ("card_16_青光折线目标指引标注_CalloutPointerCyan_16x9_4s", 1920, 1080, 4.0, True, "callout", "pointer_cyan", 0, P_CYAN, [(0.12, "tick", 1200), (0.38, "whoosh", 420), (0.66, "pop", 680), (3.55, "out", 380)]),
    ("card_17_鎏金双段信息标注锚点_CalloutPinGold_9x16_4s", 1080, 1920, 4.0, True, "callout", "pin_gold", 0, P_GOLD, [(0.12, "tick", 1100), (0.38, "whoosh", 390), (0.66, "pop", 620), (3.55, "out", 360)]),
    ("card_18_发光圆环地图坐标图钉_MapPinPulse_9x16_3s", 1080, 1920, 3.0, False, "callout", "map_pin", 0, P_CORAL, [(0.10, "whoosh", 360), (0.28, "pop", 540), (0.45, "chime", 880), (2.55, "out", 350)]),
    ("card_19_聚光圆框追踪指引线_SpotlightPointer_16x9_4s", 1920, 1080, 4.0, True, "callout", "spotlight", 0, P_NEON, [(0.08, "whoosh", 350), (0.30, "tick", 1320), (0.80, "chime", 960), (3.55, "out", 360)]),
    ("card_20_竖屏双目标对比标注线_DualCalloutVert_9x16_4s", 1080, 1920, 4.0, False, "callout", "dual_vert", 0, P_EMERALD, [(0.12, "tick", 1150), (0.55, "tick", 1350), (0.98, "pop", 720), (3.55, "out", 380)]),

    # 3 Breaking-News Empty Banner Strips: 2x 16:9 + 1x 9:16, 1 Alpha WebM (#10)
    ("card_21_突发快讯红金空白横幅条_BreakingNewsStrip_16x9_4s", 1920, 1080, 4.0, True, "news", "breaking", 0, P_NEWS, [(0.04, "whoosh", 340), (0.16, "sting", 392), (0.52, "tick", 1280), (3.52, "out", 320)]),
    ("card_22_财经蓝白双层空白字幕带_FinanceTickerStrip_16x9_4s", 1920, 1080, 4.0, False, "news", "finance", 0, P_FIN, [(0.04, "whoosh", 360), (0.18, "chime", 784), (0.46, "chime", 988), (3.52, "out", 330)]),
    ("card_23_竖屏高能置顶空白提示条_AlertBannerVert_9x16_4s", 1080, 1920, 4.0, False, "news", "alert", 0, P_CORAL, [(0.04, "whoosh", 380), (0.16, "pop", 640), (0.34, "pop", 780), (3.52, "out", 340)]),

    # 2 Star-Rating Fill Animations: 1x 16:9 + 1x 9:16, 1 Alpha WebM (#11)
    ("card_24_五星鎏金逐颗点亮评分条_FiveStarRating_16x9_4s", 1920, 1080, 4.0, True, "stars", 5.0, 0, P_GOLD, [(0.28, "chime", 660), (0.64, "chime", 740), (1.00, "chime", 830), (1.36, "chime", 932), (1.72, "chime", 1108), (1.82, "shimmer", 1318), (3.55, "out", 380)]),
    ("card_25_四星半竖屏口碑点亮评分_StarRatingVert_9x16_4s", 1080, 1920, 4.0, False, "stars", 4.5, 0, P_GOLD, [(0.28, "chime", 660), (0.64, "chime", 740), (1.00, "chime", 830), (1.36, "chime", 932), (1.72, "chime", 1046), (3.55, "out", 380)]),

    # 3 Icon-Only (Zero Text, Zero Body Parts!) Interaction Micro-Badges: 1x 16:9 + 2x 9:16, 1 Alpha WebM (#12)
    ("card_26_爱心星星收藏三连无字微标_HeartStarBookmark_9x16_4s", 1080, 1920, 4.0, True, "icons", "heart_star_bookmark", 0, P_CORAL, [(0.25, "pop", 580), (0.72, "chime", 880), (1.18, "pop", 740), (1.30, "shimmer", 1175), (3.55, "out", 380)]),
    ("card_27_铃铛波动订阅提醒无字微标_BellSparkleBadge_16x9_3s", 1920, 1080, 3.0, False, "icons", "bell_sparkle", 0, P_GOLD, [(0.15, "pop", 520), (0.32, "chime", 1175), (0.58, "chime", 1397), (2.55, "out", 380)]),
    ("card_28_勾选分享钻石互动无字贴片_CheckShareDiamond_9x16_4s", 1080, 1920, 4.0, False, "icons", "check_share_diamond", 0, P_NEON, [(0.25, "pop", 560), (0.72, "whoosh", 520), (1.18, "chime", 1046), (1.32, "shimmer", 1318), (3.55, "out", 380)]),
]


def _render_card(kind: str, param: object, style_i: int, pal: tuple, w: int, h: int, t: float, dur: float):
    if kind == "step":
        return render_step_badge(w, h, t, dur, int(param), style_i, pal)
    if kind == "chapter":
        return render_chapter_opener(w, h, t, dur, int(param), pal)
    if kind == "callout":
        return render_callout_pointer(w, h, t, dur, str(param), pal)
    if kind == "news":
        return render_news_banner(w, h, t, dur, str(param), pal)
    if kind == "stars":
        return render_star_rating(w, h, t, dur, float(param), pal)
    if kind == "icons":
        return render_icon_micro_badge(w, h, t, dur, str(param), pal)
    raise ValueError(kind)


def build_one(spec_idx_tuple: tuple[int, tuple]) -> str:
    idx, spec = spec_idx_tuple
    stem, w, h, dur, with_webm, kind, param, style_i, pal, sfx_cues = spec
    mp4_path = DIR_CARDS / f"{stem}.mp4"
    with tempfile.TemporaryDirectory() as td:
        wav_path = Path(td) / f"sfx_{idx:02d}.wav"
        synth_card_sfx(wav_path, dur, sfx_cues, sr=48000, seed=1100 + idx)
        enc = DualVideoEncoder(mp4_path, w, h, fps=FPS, with_webm=with_webm, wav_path=wav_path)
        n_frames = int(round(dur * FPS))
        for f in range(n_frames):
            img = _render_card(kind, param, style_i, pal, w, h, f / FPS, dur)
            enc.write_rgba(img)
        enc.close()
    msg = f"[OK CARD] {mp4_path.name} ({mp4_path.stat().st_size // 1024} KB)"
    if with_webm:
        wm = mp4_path.with_suffix(".webm")
        msg += f" + {wm.name} ({wm.stat().st_size // 1024} KB)"
    return msg


def verify_all() -> None:
    errs: list[str] = []
    n_land = sum(1 for s in SPECS if s[1] == 1920 and s[2] == 1080)
    n_port = sum(1 for s in SPECS if s[1] == 1080 and s[2] == 1920)
    n_webm = sum(1 for s in SPECS if s[4])
    assert len(SPECS) == 28 and n_land == 14 and n_port == 14 and n_webm == 12, (len(SPECS), n_land, n_port, n_webm)
    for stem, w, h, dur, with_webm, *_ in SPECS:
        mp4 = DIR_CARDS / f"{stem}.mp4"
        errs += verify_mp4(mp4, exp_wh=(w, h), exp_fps=FPS, dur_range=(dur - 0.15, dur + 0.20), require_audio=True)
        if with_webm:
            errs += verify_webm_alpha(mp4.with_suffix(".webm"), exp_wh=(w, h))
    if errs:
        raise RuntimeError("24_ verification failed:\n  " + "\n  ".join(errs))
    mp4s = len(list(DIR_CARDS.glob("card_*.mp4")))
    webms = len(list(DIR_CARDS.glob("card_*.webm")))
    print(f"[VERIFIED 24_] {mp4s} 60fps MP4s (14x 1920x1080 + 14x 1080x1920, BT.709 + 48kHz stereo AAC SFX) + {webms} VP9 yuva420p Alpha WebMs OK!")


def main() -> None:
    t0 = time.time()
    DIR_CARDS.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as ex:
        for msg in ex.map(build_one, list(enumerate(SPECS, 1))):
            print(msg, flush=True)
    verify_all()
    print(f"[DONE 24_] Elapsed: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
