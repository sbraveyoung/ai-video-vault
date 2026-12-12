#!/usr/bin/env python3
"""Build Deliverable 1: 22_infographic_and_data_videos_数据图表与科普动效视频/
32 pre-rendered 60fps 1080p animated data/explainer clips (info_01..info_32.mp4,
16x 1920x1080 + 16x 1080x1920, 4-5s, pure black Screen-ready BT.709 H.264)
+ 12 true VP9 yuva420p Alpha .webm companions.
"""

from __future__ import annotations

import concurrent.futures
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from v11_common import DIR_INFO, DualVideoEncoder, verify_mp4, verify_webm_alpha
from v11a_info_charts_a import (
    render_radar_5axis,
    render_ring_gauge,
    render_rising_bars,
    render_trend_curve,
)
from v11a_info_charts_b import (
    render_countdown,
    render_equalizer,
    render_latlon_radar,
    render_node_network,
    render_pie_donut,
    render_timeline,
    render_vs_bars,
)

FPS = 60

# Palettes: (primary, secondary, highlight)
P_CYAN = ((20, 175, 255), (0, 245, 220), (225, 252, 255))
P_GOLD = ((215, 145, 25), (255, 215, 85), (255, 250, 225))
P_BULL = ((20, 225, 130), (95, 255, 195), (235, 255, 245))
P_FIRE = ((255, 110, 45), (255, 200, 60), (255, 245, 220))
P_NEON = ((40, 215, 255), (185, 75, 255), (240, 230, 255))
P_VS = ((45, 165, 255), (255, 75, 115), (255, 215, 95))
P_MINT = ((30, 225, 175), (40, 165, 255), (255, 215, 90))
P_CANDLE = ((25, 230, 135), (255, 82, 105), (255, 215, 85))

# (stem, w, h, dur, with_webm, kind, param, pal)
# Exact count: 16x 1920x1080 + 16x 1080x1920 = 32 MP4s, 12 with VP9 Alpha WebM
SPECS: list[tuple[str, int, int, float, bool, str, object, tuple]] = [
    ("info_01_霓虹青蓝递增柱状图_RisingBarChart_16x9_5s", 1920, 1080, 5.0, True, "bars", "single", P_CYAN),
    ("info_02_鎏金阶梯递增柱状图_GoldStepBars_9x16_5s", 1080, 1920, 5.0, True, "bars", "gold", P_GOLD),
    ("info_03_双色对比分组柱状图_GroupedBarChart_16x9_5s", 1920, 1080, 5.0, False, "bars", "grouped", P_VS),
    ("info_04_堆叠分段增长柱状图_StackedBarGrowth_9x16_4s", 1080, 1920, 4.0, False, "bars", "stacked", P_MINT),
    ("info_05_翡翠绿牛市突破折线图_BullBreakoutCurve_16x9_5s", 1920, 1080, 5.0, True, "curve", "bull", P_BULL),
    ("info_06_烈焰橙双曲线增长走势_DualTrendLines_9x16_5s", 1080, 1920, 5.0, False, "curve", "dual", P_FIRE),
    ("info_07_青金K线波动趋势动画_CandlestickPulse_16x9_5s", 1920, 1080, 5.0, False, "curve", "candle", P_CANDLE),
    ("info_08_25占比霓虹环形仪表盘_RingGauge25_9x16_4s", 1080, 1920, 4.0, True, "ring", 25, P_CYAN),
    ("info_09_50占比科技环形仪表盘_RingGauge50_16x9_4s", 1920, 1080, 4.0, True, "ring", 50, P_NEON),
    ("info_10_75占比翡翠环形仪表盘_RingGauge75_9x16_4s", 1080, 1920, 4.0, True, "ring", 75, P_BULL),
    ("info_11_90占比鎏金环形仪表盘_RingGauge90_16x9_4s", 1920, 1080, 4.0, True, "ring", 90, P_GOLD),
    ("info_12_100满格能量环形仪表盘_RingGauge100_9x16_4s", 1080, 1920, 4.0, True, "ring", 100, P_FIRE),
    ("info_13_三环并列数据占比仪表_TripleRingGauges_16x9_5s", 1920, 1080, 5.0, False, "triple_ring", 0, P_MINT),
    ("info_14_五维青蓝雷达多边形图_RadarPolygon5Axis_16x9_5s", 1920, 1080, 5.0, True, "radar", False, P_CYAN),
    ("info_15_五维紫金双层对比雷达图_DualRadar5Axis_9x16_5s", 1080, 1920, 5.0, False, "radar", True, P_NEON),
    ("info_16_横向里程碑发光时间轴_HorizontalTimeline_16x9_5s", 1920, 1080, 5.0, True, "timeline", "horiz", P_CYAN),
    ("info_17_竖向阶段节点时间轴_VerticalTimeline_9x16_5s", 1080, 1920, 5.0, False, "timeline", "vert", P_GOLD),
    ("info_18_分支演进路线时间轨_BranchTimeline_16x9_5s", 1920, 1080, 5.0, False, "timeline", "branch", P_MINT),
    ("info_19_星空节点拓扑网络图_NodeNetworkGraph_16x9_5s", 1920, 1080, 5.0, False, "network", False, P_CYAN),
    ("info_20_核心辐射节点星图_HubConstellation_9x16_5s", 1080, 1920, 5.0, False, "network", True, P_NEON),
    ("info_21_全球经纬雷达网格扫描_GlobalLatLonRadar_16x9_5s", 1920, 1080, 5.0, False, "latlon", False, P_BULL),
    ("info_22_极地经纬同心雷达扫描_PolarRadarSweep_9x16_5s", 1080, 1920, 5.0, False, "latlon", True, P_CYAN),
    ("info_23_红蓝VS双条实力对比槽_DualBarVS_16x9_4s", 1920, 1080, 4.0, True, "vs", False, P_VS),
    ("info_24_上下多组VS对比进度条_MultiCompareBars_9x16_5s", 1080, 1920, 5.0, False, "vs", True, P_VS),
    ("info_25_极简青光3秒数字倒计时_DigitalCountdown3s_9x16_4s", 1080, 1920, 4.0, True, "countdown", 3, P_CYAN),
    ("info_26_赛博5秒高清数字倒计时_DigitalCountdown5s_16x9_5s", 1920, 1080, 5.0, False, "countdown", 5, P_NEON),
    ("info_27_竞速10秒节拍数字倒计时_DigitalCountdown10s_9x16_5s", 1080, 1920, 5.0, False, "countdown", 10, P_FIRE),
    ("info_28_霓虹四色环形甜甜圈图_AnimatedDonutChart_16x9_5s", 1920, 1080, 5.0, False, "pie", True, P_MINT),
    ("info_29_翡翠鎏金分割饼图动画_AnimatedPieChart_9x16_5s", 1080, 1920, 5.0, False, "pie", False, P_GOLD),
    ("info_30_32段青紫均衡器频谱柱_EqualizerSpectrum_16x9_5s", 1920, 1080, 5.0, False, "eq", "classic", P_NEON),
    ("info_31_环形镜像均衡器声谱_CircularSpectrum_9x16_5s", 1080, 1920, 5.0, False, "eq", "circular", P_CYAN),
    ("info_32_鎏金对称均衡器波形柱_MirrorSpectrumBars_9x16_4s", 1080, 1920, 4.0, False, "eq", "mirror", P_GOLD),
]


def _render_frame(kind: str, param: object, pal: tuple, w: int, h: int, t: float, dur: float):
    if kind == "bars":
        return render_rising_bars(w, h, t, dur, str(param), pal)
    if kind == "curve":
        return render_trend_curve(w, h, t, dur, str(param), pal)
    if kind == "ring":
        return render_ring_gauge(w, h, t, dur, int(param), pal, triple=False)
    if kind == "triple_ring":
        return render_ring_gauge(w, h, t, dur, 100, pal, triple=True)
    if kind == "radar":
        return render_radar_5axis(w, h, t, dur, bool(param), pal)
    if kind == "timeline":
        return render_timeline(w, h, t, dur, str(param), pal)
    if kind == "network":
        return render_node_network(w, h, t, dur, bool(param), pal)
    if kind == "latlon":
        return render_latlon_radar(w, h, t, dur, bool(param), pal)
    if kind == "vs":
        return render_vs_bars(w, h, t, dur, bool(param), pal)
    if kind == "countdown":
        return render_countdown(w, h, t, dur, int(param), pal)
    if kind == "pie":
        return render_pie_donut(w, h, t, dur, bool(param), pal)
    if kind == "eq":
        return render_equalizer(w, h, t, dur, str(param), pal)
    raise ValueError(f"Unknown kind: {kind}")


def build_one(spec: tuple) -> str:
    stem, w, h, dur, with_webm, kind, param, pal = spec
    mp4_path = DIR_INFO / f"{stem}.mp4"
    enc = DualVideoEncoder(mp4_path, w, h, fps=FPS, with_webm=with_webm)
    n_frames = int(round(dur * FPS))
    for f in range(n_frames):
        t = f / FPS
        img = _render_frame(kind, param, pal, w, h, t, dur)
        enc.write_rgba(img)
    enc.close()
    msg = f"[OK] {mp4_path.name} ({mp4_path.stat().st_size // 1024} KB)"
    if with_webm:
        wm = mp4_path.with_suffix(".webm")
        msg += f" + {wm.name} ({wm.stat().st_size // 1024} KB)"
    return msg


def verify_all() -> None:
    errs: list[str] = []
    n_land = sum(1 for s in SPECS if s[1] == 1920 and s[2] == 1080)
    n_port = sum(1 for s in SPECS if s[1] == 1080 and s[2] == 1920)
    n_webm = sum(1 for s in SPECS if s[4])
    assert len(SPECS) == 32 and n_land == 16 and n_port == 16 and n_webm == 12, (len(SPECS), n_land, n_port, n_webm)
    for stem, w, h, dur, with_webm, *_ in SPECS:
        mp4 = DIR_INFO / f"{stem}.mp4"
        errs += verify_mp4(mp4, exp_wh=(w, h), exp_fps=FPS, dur_range=(dur - 0.15, dur + 0.15))
        if with_webm:
            errs += verify_webm_alpha(mp4.with_suffix(".webm"), exp_wh=(w, h))
    if errs:
        raise RuntimeError("22_ verification failed:\n  " + "\n  ".join(errs))
    mp4s = len(list(DIR_INFO.glob("info_*.mp4")))
    webms = len(list(DIR_INFO.glob("info_*.webm")))
    print(f"[VERIFIED 22_] {mp4s} MP4s (16x 1920x1080 + 16x 1080x1920, 60fps BT.709) + {webms} VP9 yuva420p Alpha WebMs OK!")


def main() -> None:
    t0 = time.time()
    DIR_INFO.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as ex:
        for msg in ex.map(build_one, SPECS):
            print(msg, flush=True)
    verify_all()
    print(f"[DONE 22_] Elapsed: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
