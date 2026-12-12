#!/usr/bin/env python3
"""Apple Silicon (MPS) ComfyUI MiniMax H3 & ACE-Step v1 3.5B Vault Producer.

Strictly defaults to read-only `--dry-run` (validating all 20 workflow graphs,
model combos, dynamic combos, and on-disk PNG anchors against live ComfyUI
`/object_info` and `/system_stats`). Actual `/upload/image` and `/prompt`
submission requires explicit `--execute-approved` (and `--dry-run` unset).
"""

from __future__ import annotations

import argparse
import json
import math
import mimetypes
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parents[2]).resolve()
DEFAULT_COMFY_URL = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
DEFAULT_FFMPEG = "/opt/homebrew/bin/ffmpeg" if Path("/opt/homebrew/bin/ffmpeg").exists() else (shutil.which("ffmpeg") or "ffmpeg")
DEFAULT_FFPROBE = "/opt/homebrew/bin/ffprobe" if Path("/opt/homebrew/bin/ffprobe").exists() else (shutil.which("ffprobe") or "ffprobe")

MAX_CONCURRENCY = 1  # Hard MPS sequential limit: never submit parallel jobs on Apple Silicon.

# Verified on-server ComfyUI model filenames (http://127.0.0.1:8188/object_info).
H3_UNET_MODEL = "minimax_h3_fl2va_pruned_int8_convrot.safetensors"
H3_VIDEO_VAE_MODEL = "minimax_h3_video_vae_fp16.safetensors"
H3_AUDIO_VAE_MODEL = "minimax_h3_audio_vae_fp32.safetensors"
H3_CLIP_MODEL = "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors"
ACESTEP_CKPT_MODEL = "ace_step_v1_3.5b.safetensors"

ZERO_VOCAL_TAG_SUFFIX = "instrumental, no vocals, no singing, no lyrics, no voice"

# h3-quick-start-mac exact geometry & cost constants.
OFFICIAL_ASPECTS: dict[str, float] = {
    "21:9": 21 / 9,
    "16:9": 16 / 9,
    "4:3": 4 / 3,
    "1:1": 1.0,
    "3:4": 3 / 4,
    "9:16": 9 / 16,
}
_BASE_COST = 800 * 448 * 124
_SAFE_COST = 3.0 * _BASE_COST
RES_DRAFT = (800, 448)
RES_BALANCED = (960, 544)
RES_HIGH = (1376, 768)


def snap17(n: int) -> int:
    """Snap frame count upward onto MiniMax H3's 17k+5 legal frame grid."""
    val = int(n)
    if val <= 5:
        return 5
    return int(math.ceil((val - 5) / 17.0)) * 17 + 5


def frames_for_sec(sec: float, fps: int = 24) -> int:
    """Convert target seconds at 24fps to the nearest upward legal 17k+5 frame count."""
    return snap17(int(round(float(sec) * fps)) + 1)


def sec_for_frames(n: int, fps: int = 24) -> float:
    """Convert legal frame count to effective duration in seconds ((n-1)/fps)."""
    return max(0.0, (snap17(n) - 1) / float(fps))


def fit_aspect(w: int, h: int, multiple: int = 32) -> tuple[int, int]:
    """Align canvas dimensions to a 32-multiple while preserving legal canvases verbatim."""
    if w % multiple == 0 and h % multiple == 0:
        return w, h
    target = min(OFFICIAL_ASPECTS.items(), key=lambda kv: abs(kv[1] - w / h))[1]
    if w >= h:
        nh = max(multiple, int(round(h / multiple)) * multiple)
        nw = int(round(nh * target if abs(w / h - target) > 1e-6 else w))
        nw = max(multiple, int(round(nw / multiple)) * multiple)
    else:
        nw = max(multiple, int(round(w / multiple)) * multiple)
        nh = int(round(nw / target if abs(w / h - target) > 1e-6 else h))
        nh = max(multiple, int(round(nh / multiple)) * multiple)
    return nw, nh


def auto_profile(w: int, h: int, frames: int) -> dict[str, Any]:
    """Compute relative H3 compute/memory cost against the 800x448x124 sweet-spot baseline."""
    snapped = snap17(frames)
    cost = float(w) * float(h) * snapped
    max_frames = snap17(int(_SAFE_COST / (float(w) * float(h))))
    cost_ratio = round(cost / _BASE_COST, 3)
    ok = cost < _SAFE_COST
    return {
        "ok": ok,
        "width": w,
        "height": h,
        "frames": snapped,
        "duration_sec": round(sec_for_frames(snapped, 24), 3),
        "cost_ratio": cost_ratio,
        "safe_limit_ratio": 3.0,
        "max_frames": max_frames,
        "advice": "" if ok else f"Exceeds 3.0x safety line ({cost_ratio:.2f}x); drop to {RES_BALANCED} or <= {max_frames} frames",
    }


def _http_get_json(url: str, timeout: int = 20) -> dict[str, Any]:
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_macos_swapusage() -> dict[str, Any]:
    """Query `sysctl vm.swapusage` on macOS without mutating system state."""
    if sys.platform != "darwin":
        return {"available": False, "raw": "", "total_gb": 0.0, "used_gb": 0.0, "free_gb": 0.0}
    try:
        raw = subprocess.check_output(["sysctl", "vm.swapusage"], text=True, timeout=5).strip()
    except Exception as exc:
        return {"available": False, "raw": str(exc), "total_gb": 0.0, "used_gb": 0.0, "free_gb": 0.0}
    parsed: dict[str, float] = {}
    for key in ("total", "used", "free"):
        m = re.search(rf"{key}\s*=\s*([0-9.]+)\s*([MGK])", raw)
        if m:
            val = float(m.group(1))
            unit = m.group(2)
            parsed[key] = round(val / 1024.0 if unit == "M" else (val if unit == "G" else val / (1024.0 * 1024.0)), 2)
    return {
        "available": True,
        "raw": raw,
        "total_gb": parsed.get("total", 0.0),
        "used_gb": parsed.get("used", 0.0),
        "free_gb": parsed.get("free", 0.0),
    }


def check_mps_memory_budget(comfy_url: str) -> dict[str, Any]:
    """Run Apple Silicon Unified-Memory GO/NO-GO precheck using ComfyUI `/system_stats` + swap."""
    stats = _http_get_json(f"{comfy_url}/system_stats", timeout=15)
    sys_info = stats.get("system", {})
    devices = stats.get("devices") or []
    dev0 = devices[0] if devices else {}
    gb = 1024.0 ** 3
    ram_total_gb = round(float(sys_info.get("ram_total", 0)) / gb, 2)
    ram_free_gb = round(float(sys_info.get("ram_free", 0)) / gb, 2)
    vram_total_gb = round(float(dev0.get("vram_total", 0)) / gb, 2)
    vram_free_gb = round(float(dev0.get("vram_free", 0)) / gb, 2)
    swap = parse_macos_swapusage()

    h3_peak_est_gb = 44.0
    acestep_peak_est_gb = 14.0
    h3_headroom_gb = round(vram_free_gb - h3_peak_est_gb, 2)
    acestep_headroom_gb = round(vram_free_gb - acestep_peak_est_gb, 2)
    swap_caution = swap["used_gb"] >= 8.0

    if vram_free_gb >= h3_peak_est_gb and ram_free_gb >= h3_peak_est_gb:
        verdict = "GO_WITH_SWAP_CAUTION" if swap_caution else "GO"
        go = True
    elif vram_free_gb >= acestep_peak_est_gb:
        verdict = "ACESTEP_ONLY_H3_TIGHT"
        go = False
    else:
        verdict = "NO_GO_LOW_UNIFIED_MEMORY"
        go = False

    notes = [
        f"Sequential MPS lock enforced: concurrency={MAX_CONCURRENCY}.",
        f"H3 FL2VA INT8 + Qwen3-VL-32B NVFP4 + FP16/FP32 VAEs est. peak ~{h3_peak_est_gb:.0f} GB (headroom {h3_headroom_gb:+.2f} GB).",
        f"ACE-Step v1 3.5B est. peak ~{acestep_peak_est_gb:.0f} GB (headroom {acestep_headroom_gb:+.2f} GB).",
    ]
    if swap_caution:
        notes.append(f"macOS swap currently used={swap['used_gb']:.2f} GB; close heavy browsers/IDEs before `--execute-approved`.")

    return {
        "go": go,
        "verdict": verdict,
        "concurrency": MAX_CONCURRENCY,
        "os": sys_info.get("os"),
        "comfyui_version": sys_info.get("comfyui_version"),
        "pytorch_version": sys_info.get("pytorch_version"),
        "device_name": dev0.get("name"),
        "device_type": dev0.get("type"),
        "ram_total_gb": ram_total_gb,
        "ram_free_gb": ram_free_gb,
        "vram_total_gb": vram_total_gb,
        "vram_free_gb": vram_free_gb,
        "swap": swap,
        "h3_peak_est_gb": h3_peak_est_gb,
        "acestep_peak_est_gb": acestep_peak_est_gb,
        "h3_headroom_gb": h3_headroom_gb,
        "acestep_headroom_gb": acestep_headroom_gb,
        "notes": notes,
    }


def inspect_png_header(path: Path) -> tuple[bool, int, int, str]:
    """Read only the 24-byte PNG signature + IHDR dimensions without decoding pixel buffers."""
    if not path.exists() or not path.is_file():
        return False, 0, 0, "file not found"
    try:
        with path.open("rb") as fh:
            hdr = fh.read(24)
        if len(hdr) < 24 or hdr[:8] != b"\x89PNG\r\n\x1a\n" or hdr[12:16] != b"IHDR":
            return False, 0, 0, "invalid PNG header"
        w, h = struct.unpack(">II", hdr[16:24])
        return True, int(w), int(h), "ok"
    except Exception as exc:
        return False, 0, 0, str(exc)


@dataclass(frozen=True)
class H3ShotSpec:
    job_id: str
    mode: str  # "i2va" or "fl2va"
    aspect: str
    width: int
    height: int
    frames: int
    seed: int
    steps: int
    shift_video: float
    shift_audio: float
    first_frame_rel: str
    last_frame_rel: str | None
    title_zh: str
    summary_en: str
    mood_tags: tuple[str, ...]
    scene_tags: tuple[str, ...]
    prompt: str


@dataclass(frozen=True)
class AceStepTrackSpec:
    job_id: str
    duration_sec: float
    bpm: int
    seed: int
    steps: int
    cfg: float
    title_zh: str
    summary_en: str
    mood_tags: tuple[str, ...]
    scene_tags: tuple[str, ...]
    tags: str
    lyrics: str = "[instrumental]\n"


def _fmt_i2va_prompt(body: str, soundscape: str, music: str = "N/A") -> str:
    return (
        "For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.\n\n"
        f"integrated_multimodal_description: [Shot 1] {body}\n\n"
        f"overall_soundscape: {soundscape}\n\n"
        f"non_diegetic_music: {music}"
    )


def _fmt_fl2va_prompt(duration_sec: float, body: str, soundscape: str, music: str = "N/A") -> str:
    return (
        f"How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the "
        f"0.00-second mark of the target video; Picture 2 (from Shot 1) aligns with the {duration_sec:.2f}-second "
        "mark of the target video.\n\n"
        f"integrated_multimodal_description: [Shot 1] {body}\n\n"
        f"overall_soundscape: {soundscape}\n\n"
        f"non_diegetic_music: {music}"
    )


H3_MANIFEST: tuple[H3ShotSpec, ...] = (
    H3ShotSpec(
        job_id="h3_01_candle_study_flicker_9x16",
        mode="i2va",
        aspect="9:16",
        width=544,
        height=960,
        frames=73,
        seed=310101,
        steps=20,
        shift_video=12.0,
        shift_audio=3.0,
        first_frame_rel="38_era_period_drama_sets_年代剧与民国古风实景空镜/multi_angle_period_rooms_年代古风四机位套图/eraroom_03_imperial_candlelit_scholar_study_a4_detail_corner_9x16.png",
        last_frame_rel=None,
        title_zh="古风烛火书房微曳与檀香轻烟特写空镜",
        summary_en="Zero-human MiniMax H3 I2VA shot: imperial scholar study candle flame flicker and curling incense smoke wisp (544x960, 73f @ 24fps).",
        mood_tags=("古风静谧", "暖烛氛围", "电影空镜"),
        scene_tags=("古风书房", "烛火摇曳", "无人物镜头"),
        prompt=_fmt_i2va_prompt(
            "Live-action, cinematic, preserving the exact imperial candlelit scholar study corner shown in <Picture 1>, including the red taper candle, carved wooden desk, inkstone, calligraphy scrolls, and dark lattice backdrop. The camera holds a static shot with minuscule breathing stillness as the candle flame flickers naturally in a faint indoor draft, casting softly shifting warm amber highlights across the aged paper and lacquered wood while a delicate translucent wisp of incense smoke curls lazily upward. Strictly empty room with zero people and zero animals.",
            "Quiet timber interior room tone with the delicate crackle of a burning candle wick and faint wooden house stillness; strictly no speech, no footsteps, and no human sounds.",
        ),
    ),
    H3ShotSpec(
        job_id="h3_02_jiangnan_canal_rain_9x16",
        mode="i2va",
        aspect="9:16",
        width=544,
        height=960,
        frames=73,
        seed=310102,
        steps=20,
        shift_video=12.0,
        shift_audio=3.0,
        first_frame_rel="38_era_period_drama_sets_年代剧与民国古风实景空镜/multi_angle_period_rooms_年代古风四机位套图/eraroom_02_jiangnan_waterside_teahouse_vip_a2_ots_focus_9x16.png",
        last_frame_rel=None,
        title_zh="江南临水茶楼夜雨涟漪与灯影微漾空镜",
        summary_en="Zero-human MiniMax H3 I2VA shot: Jiangnan waterside teahouse night canal rain ripples and lantern shimmer (544x960, 73f @ 24fps).",
        mood_tags=("江南夜雨", "古韵温润", "电影空镜"),
        scene_tags=("江南茶楼", "水波灯影", "无人物镜头"),
        prompt=_fmt_i2va_prompt(
            "Live-action, cinematic, opening on the exact Jiangnan waterside teahouse interior and wooden lattice window framed in <Picture 1>. The camera pushes in with small amplitude at slow speed toward the open waterside view as fine night rain drops softly into the dark canal outside, sending concentric ripples through the shimmering amber reflections of hanging paper lanterns while subtle steam rises from the ceramic tea service on the foreground table. Strictly empty room and deserted canal with zero people.",
            "Gentle steady night rainfall tapping against wooden roof eaves and rippling across calm canal water below, blended with soft wooden interior resonance; strictly zero voices or human movement.",
        ),
    ),
    H3ShotSpec(
        job_id="h3_03_travertine_caustics_3x4",
        mode="i2va",
        aspect="3:4",
        width=704,
        height=960,
        frames=73,
        seed=310103,
        steps=20,
        shift_video=12.0,
        shift_audio=3.0,
        first_frame_rel="01_images_图片素材/xiaohongshu_3x4_sets_小红书3比4原生画幅实景/xhs34_01_travertine_water_ripple_sunlit_podium_3x4.png",
        last_frame_rel=None,
        title_zh="洞石展台晴日水波焦散光斑3比4实景动效",
        summary_en="Zero-human MiniMax H3 I2VA shot: sunlit water caustics gently rippling around a travertine podium (704x960, 3:4, 73f @ 24fps).",
        mood_tags=("极简高级", "晴日治愈", "小红书3比4"),
        scene_tags=("洞石展台", "水波光斑", "无人物镜头"),
        prompt=_fmt_i2va_prompt(
            "Live-action, natural daylight studio photography, starting cleanly from the travertine stone podium and shallow sunlit water basin in <Picture 1>. The camera holds a locked static shot as gentle micro-ripples travel smoothly across the clear water surface, casting crisp luminous caustics that dance slowly across the porous cream travertine stone pedestal and warm sunlit wall behind it. Strictly empty studio set with no people, no hands, and no text.",
            "Soft crystalline lapping of shallow studio water with airy bright room ambience; strictly zero human sounds or voices.",
        ),
    ),
    H3ShotSpec(
        job_id="h3_04_penthouse_twilight_clouds_9x16",
        mode="i2va",
        aspect="9:16",
        width=544,
        height=960,
        frames=73,
        seed=310104,
        steps=20,
        shift_video=12.0,
        shift_audio=3.0,
        first_frame_rel="01_images_图片素材/multi_angle_room_packs_同场景四机位正反打套图/room_01_ceo_penthouse_office_a1_wide_9x16.png",
        last_frame_rel=None,
        title_zh="高层落地窗总裁办公室暮云缓行空镜",
        summary_en="Zero-human MiniMax H3 I2VA shot: twilight clouds drifting past floor-to-ceiling penthouse glass (544x960, 73f @ 24fps).",
        mood_tags=("都市冷峻", "高端商战", "电影空镜"),
        scene_tags=("高层办公室", "落地窗云流", "无人物镜头"),
        prompt=_fmt_i2va_prompt(
            "Live-action, cinematic architectural photography, preserving the exact penthouse executive office layout, desk, lighting, and floor-to-ceiling glass skyline from <Picture 1>. The camera trucks right with small amplitude at slow speed as luminous twilight clouds drift smoothly past the towering glass facade, distant city towers twinkle subtly in the deepening blue-gold dusk, and soft skyline reflections slide across the dark polished floor and glass desk. Strictly empty office with zero people.",
            "Hushed high-rise interior HVAC air tone insulated behind thick curtain-wall glass with a barely audible distant city wind hum; strictly zero speech or footsteps.",
        ),
    ),
    H3ShotSpec(
        job_id="h3_05_hospital_curtain_breeze_9x16",
        mode="i2va",
        aspect="9:16",
        width=544,
        height=960,
        frames=73,
        seed=310105,
        steps=20,
        shift_video=12.0,
        shift_audio=3.0,
        first_frame_rel="01_images_图片素材/multi_angle_room_packs_同场景四机位正反打套图/room_02_bright_vip_hospital_ward_a1_wide_9x16.png",
        last_frame_rel=None,
        title_zh="明亮病房清晨微风轻拂白纱窗帘空镜",
        summary_en="Zero-human MiniMax H3 I2VA shot: morning breeze gently billowing sheer white curtains in sunlit VIP ward (544x960, 73f @ 24fps).",
        mood_tags=("清晨温润", "平静疗愈", "电影空镜"),
        scene_tags=("明亮室内", "白纱微风", "无人物镜头"),
        prompt=_fmt_i2va_prompt(
            "Live-action, cinematic, beginning verbatim from the bright sunlit VIP hospital suite framed in <Picture 1>. The camera holds a gentle static shot as a fresh morning breeze enters by the window and softly billows the translucent sheer white curtains inward and back out, shifting delicate bands of warm golden sunlight slowly across the clean bed linens, wooden side cabinet, and pale floor. Strictly unoccupied room with zero people.",
            "Soft morning outdoor breeze fluttering light sheer linen fabric over a calm, quiet sunlit indoor room tone; strictly no voices, monitors beeping, or human sounds.",
        ),
    ),
    H3ShotSpec(
        job_id="h3_06_fireplace_amber_embers_3x4",
        mode="i2va",
        aspect="3:4",
        width=704,
        height=960,
        frames=73,
        seed=310106,
        steps=20,
        shift_video=12.0,
        shift_audio=3.0,
        first_frame_rel="01_images_图片素材/xiaohongshu_3x4_sets_小红书3比4原生画幅实景/xhs34_17_ivory_boucle_armchair_limestone_fireplace_3x4.png",
        last_frame_rel=None,
        title_zh="石灰岩壁炉暖琥珀炭火微燃3比4家居空镜",
        summary_en="Zero-human MiniMax H3 I2VA shot: sunlit limestone fireplace amber embers glowing softly beside ivory boucle chair (704x960, 3:4, 73f).",
        mood_tags=("温暖松弛", "居家美学", "小红书3比4"),
        scene_tags=("壁炉炭火", "奶油风客厅", "无人物镜头"),
        prompt=_fmt_i2va_prompt(
            "Live-action, architectural interior film, preserving the exact ivory boucle armchair, carved limestone fireplace, textured neutral wall, and warm daylight composition from <Picture 1>. The camera holds a locked static shot as soft amber hearth flames and glowing wood embers pulse and breathe gently inside the firebox, casting subtle warm orange highlights onto the hearthstone and textured ivory upholstery while fine warm dust motes float lazily in the sunlit air. Strictly empty room with zero people and zero pets.",
            "Gentle low crackle and soft warm pop of seasoned firewood embers inside a stone hearth with quiet living-room acoustics; strictly zero speech or human sounds.",
        ),
    ),
    H3ShotSpec(
        job_id="h3_07_jiangnan_day_to_night_fl2va_16x9",
        mode="fl2va",
        aspect="16:9",
        width=960,
        height=544,
        frames=73,
        seed=310107,
        steps=20,
        shift_video=12.0,
        shift_audio=3.0,
        first_frame_rel="18_matched_scene_pairs_同机位昼夜气象对照场景/pair_09a_江南水巷白昼石桥_16x9.png",
        last_frame_rel="18_matched_scene_pairs_同机位昼夜气象对照场景/pair_09b_同机位江南夜雨暖灯倒影_16x9.png",
        title_zh="江南水巷石桥白昼转夜雨暖灯FL2VA无缝延时",
        summary_en="Zero-human MiniMax H3 FL2VA continuous daylight-to-night-rain timelapse anchored to 18_ pair_09a/pair_09b (960x544, 16:9, 73f).",
        mood_tags=("时空流转", "江南水乡", "首尾帧延时"),
        scene_tags=("昼夜交替", "江南石桥", "无人物镜头"),
        prompt=_fmt_fl2va_prompt(
            3.0,
            "Live-action, cinematic locked-tripod timelapse beginning cleanly on the sunlit Jiangnan stone arch bridge and canal houses in Picture 1. The camera holds a completely static shot while daylight smoothly recedes across the whitewashed plaster walls and dark tiled roofs into deep indigo dusk; warm golden lanterns kindle sequentially under the riverside eaves, soft clouds gather overhead, and steady fine night rain begins stippling the dark canal water until the scene arrives cleanly on the glowing rainy night reflection composition of Picture 2. Strictly locked camera geometry, zero people, zero boats moving, and zero text.",
            "Calm daytime canal water lapping transitions seamlessly into soft evening breeze and gentle steady night rain pattering across stone paving and water surfaces; strictly zero voices or footsteps.",
        ),
    ),
    H3ShotSpec(
        job_id="h3_08_pourover_coffee_steam_3x4",
        mode="i2va",
        aspect="3:4",
        width=704,
        height=960,
        frames=73,
        seed=310108,
        steps=20,
        shift_video=12.0,
        shift_audio=3.0,
        first_frame_rel="01_images_图片素材/xiaohongshu_3x4_sets_小红书3比4原生画幅实景/xhs34_09_sunlit_wooden_pourover_coffee_bar_3x4.png",
        last_frame_rel=None,
        title_zh="晴日木质手冲咖啡吧热气袅袅与百叶窗光影3比4",
        summary_en="Zero-human MiniMax H3 I2VA shot: steaming pour-over coffee carafe and drifting Venetian sunbeams (704x960, 3:4, 73f @ 24fps).",
        mood_tags=("日常松弛", "咖啡氛围", "小红书3比4"),
        scene_tags=("手冲咖啡吧", "晨光蒸汽", "无人物镜头"),
        prompt=_fmt_i2va_prompt(
            "Live-action, sunlit lifestyle cinematography, starting directly from the warm wooden pour-over coffee bar, glass carafe, ceramic dripper, and diagonal Venetian-blind sunbeams in <Picture 1>. The camera pushes in with small amplitude at slow speed as delicate wispy steam rises continuously from the freshly brewed dark coffee inside the glass server and ceramic cup, catching bright golden light as tiny dust motes drift gently through the warm sunbeams. Strictly empty counter with zero people and zero hands.",
            "Quiet sunlit cafe morning stillness with subtle ceramic settle and delicate liquid drip inside the glass carafe; strictly zero voices, footsteps, or background music.",
        ),
    ),
)

ACESTEP_MANIFEST: tuple[AceStepTrackSpec, ...] = (
    AceStepTrackSpec(
        job_id="ace_01_solo_cello_suspense_60s",
        duration_sec=60.0,
        bpm=72,
        seed=420101,
        steps=50,
        cfg=5.0,
        title_zh="大提琴独奏低沉悬疑氛围纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: solo cello dark suspense chamber underscore (72 BPM).",
        mood_tags=("悬疑压迫", "深沉克制", "纯器乐无人声"),
        scene_tags=("短剧悬疑", "大提琴独奏", "配乐底轨"),
        tags=f"solo cello, dark cinematic suspense, slow tense bowed ostinato, deep woody resonance, chamber thriller score, 72 bpm, D minor, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
    AceStepTrackSpec(
        job_id="ace_02_jiangnan_guzheng_dizi_60s",
        duration_sec=60.0,
        bpm=78,
        seed=420102,
        steps=50,
        cfg=5.0,
        title_zh="江南古筝与竹笛水乡古风纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: Jiangnan guzheng and bamboo dizi flute pentatonic score (78 BPM).",
        mood_tags=("古风温润", "诗意水乡", "纯器乐无人声"),
        scene_tags=("年代古风", "古筝竹笛", "配乐底轨"),
        tags=f"traditional chinese guzheng zither, delicate bamboo dizi flute, pentatonic jiangnan folk melody, gentle flowing arpeggios, silk-and-bamboo acoustics, 78 bpm, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
    AceStepTrackSpec(
        job_id="ace_03_minimalist_felt_piano_60s",
        duration_sec=60.0,
        bpm=68,
        seed=420103,
        steps=50,
        cfg=5.0,
        title_zh="极简毛毡钢琴呼吸感留白纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: intimate minimalist felt piano reflective underscore (68 BPM).",
        mood_tags=("治愈留白", "温柔克制", "纯器乐无人声"),
        scene_tags=("口播铺底", "毛毡钢琴", "配乐底轨"),
        tags=f"minimalist felt piano solo, intimate close-miked hammer softness, warm sparse chords, contemplative modern classical, spacious room decay, 68 bpm, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
    AceStepTrackSpec(
        job_id="ace_04_dark_hybrid_orchestral_pulse_60s",
        duration_sec=60.0,
        bpm=112,
        seed=420104,
        steps=50,
        cfg=5.0,
        title_zh="暗黑混合管弦脉冲节奏推进纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: dark hybrid orchestral pulse with analog synth bass (112 BPM).",
        mood_tags=("高燃紧张", "商战权谋", "纯器乐无人声"),
        scene_tags=("短剧反转", "混合管弦", "配乐底轨"),
        tags=f"dark hybrid orchestral thriller, pulsing analog synth bass, tight staccato cellos and violas, muted taiko percussion pulse, modern drama tension, 112 bpm, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
    AceStepTrackSpec(
        job_id="ace_05_sunlit_acoustic_guitar_lifestyle_60s",
        duration_sec=60.0,
        bpm=96,
        seed=420105,
        steps=50,
        cfg=5.0,
        title_zh="晴日原声指弹吉他松弛生活纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: sunlit fingerpicked acoustic guitar lifestyle groove (96 BPM).",
        mood_tags=("清新松弛", "日常治愈", "纯器乐无人声"),
        scene_tags=("小红书生活", "原声吉他", "配乐底轨"),
        tags=f"sunlit acoustic fingerstyle guitar, warm nylon and steel strings, subtle shaker and brushed snare, breezy morning lifestyle vlog background, 96 bpm, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
    AceStepTrackSpec(
        job_id="ace_06_neoclassical_string_quartet_60s",
        duration_sec=60.0,
        bpm=84,
        seed=420106,
        steps=50,
        cfg=5.0,
        title_zh="新古典弦乐四重奏典雅叙事纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: neo-classical string quartet expressive chamber score (84 BPM).",
        mood_tags=("典雅叙事", "纪录质感", "纯器乐无人声"),
        scene_tags=("中视频科普", "弦乐四重奏", "配乐底轨"),
        tags=f"neo-classical string quartet, two violins viola cello, expressive legato melody over crisp pizzicato pulse, warm concert hall acoustic, 84 bpm, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
    AceStepTrackSpec(
        job_id="ace_07_lofi_vinyl_rhodes_study_60s",
        duration_sec=60.0,
        bpm=82,
        seed=420107,
        steps=50,
        cfg=5.0,
        title_zh="复古黑胶电钢Lo-Fi专注书房纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: warm lo-fi vinyl Rhodes electric piano study beat (82 BPM).",
        mood_tags=("放松专注", "复古松弛", "纯器乐无人声"),
        scene_tags=("知识口播", "Lo-Fi电钢", "配乐底轨"),
        tags=f"lo-fi chillhop, warm fender rhodes electric piano seventh chords, dusty vinyl crackle, soft muted boom-bap drums, mellow sub bass, cozy study atmosphere, 82 bpm, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
    AceStepTrackSpec(
        job_id="ace_08_heroic_brass_cinema_riser_60s",
        duration_sec=60.0,
        bpm=104,
        seed=420108,
        steps=50,
        cfg=5.0,
        title_zh="史诗铜管电影级渐强宏大纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: heroic orchestral brass cinema build and climax (104 BPM).",
        mood_tags=("宏大史诗", "振奋昂扬", "纯器乐无人声"),
        scene_tags=("片头高潮", "铜管管弦", "配乐底轨"),
        tags=f"heroic cinematic brass ensemble, noble french horns and trombones, sweeping orchestral strings, rolling orchestral timpani build, epic film trailer score, 104 bpm, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
    AceStepTrackSpec(
        job_id="ace_09_warm_jazz_coffee_trio_60s",
        duration_sec=60.0,
        bpm=92,
        seed=420109,
        steps=50,
        cfg=5.0,
        title_zh="暖调咖啡馆爵士三重奏优雅纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: warm acoustic jazz coffee shop piano-bass-drums trio (92 BPM).",
        mood_tags=("优雅惬意", "咖啡氛围", "纯器乐无人声"),
        scene_tags=("探店生活", "爵士三重奏", "配乐底轨"),
        tags=f"warm acoustic jazz trio, smooth grand piano voicings, mellow walking upright bass, gentle brushed snare swing, intimate cozy coffeehouse ambiance, 92 bpm, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
    AceStepTrackSpec(
        job_id="ace_10_ambient_modular_synth_science_60s",
        duration_sec=60.0,
        bpm=98,
        seed=420110,
        steps=50,
        cfg=5.0,
        title_zh="模块化合成器科技科普极简纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: ambient modular synth science and tech explainer bed (98 BPM).",
        mood_tags=("科技理性", "未来极简", "纯器乐无人声"),
        scene_tags=("科技科普", "模块合成器", "配乐底轨"),
        tags=f"ambient modular synthesizer, clean crystalline arpeggio sequence, airy analog pad, subtle glitch micro-percussion, science documentary explainer score, 98 bpm, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
    AceStepTrackSpec(
        job_id="ace_11_delicate_musicbox_mystery_60s",
        duration_sec=60.0,
        bpm=76,
        seed=420111,
        steps=50,
        cfg=5.0,
        title_zh="八音盒与钢片琴微诡悬疑纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: delicate celesta and antique music-box mystery score (76 BPM).",
        mood_tags=("悬疑诡谲", "细腻悬念", "纯器乐无人声"),
        scene_tags=("线索特写", "八音盒悬疑", "配乐底轨"),
        tags=f"delicate antique music box and celesta, eerie waltz phrasing in minor key, soft ghostly bowed glass harmonica pad, intimate mystery suspense, 76 bpm, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
    AceStepTrackSpec(
        job_id="ace_12_upright_bass_noir_detective_60s",
        duration_sec=60.0,
        bpm=86,
        seed=420112,
        steps=50,
        cfg=5.0,
        title_zh="低音提琴黑色电影侦探悬案纯配乐",
        summary_en="Zero-vocal ACE-Step 3.5B 60s pure instrumental: smoky upright bass noir detective jazz score (86 BPM).",
        mood_tags=("冷峻黑色", "侦探探案", "纯器乐无人声"),
        scene_tags=("都市刑侦", "低音提琴", "配乐底轨"),
        tags=f"film noir detective jazz, dark plucked upright double bass line, muted sparse bluesy piano chords, subtle rimshot groove, moody rainy midnight atmosphere, 86 bpm, {ZERO_VOCAL_TAG_SUFFIX}",
    ),
)


def build_h3_workflow(
    spec: H3ShotSpec,
    first_upload_name: str,
    last_upload_name: str | None = None,
) -> dict[str, dict[str, Any]]:
    """Build a ComfyUI 0.44.2 API workflow for MiniMax H3 I2VA or FL2VA."""
    w, h = fit_aspect(spec.width, spec.height, multiple=32)
    frames = snap17(spec.frames)
    wf: dict[str, dict[str, Any]] = {
        "1": {
            "class_type": "UNETLoader",
            "inputs": {"unet_name": H3_UNET_MODEL, "weight_dtype": "default"},
        },
        "2": {
            "class_type": "MiniMaxH3SigmaShift",
            "inputs": {
                "model": ["1", 0],
                "shift_video": float(spec.shift_video),
                "shift_audio": float(spec.shift_audio),
            },
        },
        "3": {
            "class_type": "CLIPLoader",
            "inputs": {"clip_name": H3_CLIP_MODEL, "type": "minimax", "device": "default"},
        },
        "4": {
            "class_type": "VAELoader",
            "inputs": {"vae_name": H3_VIDEO_VAE_MODEL},
        },
        "5": {
            "class_type": "VAELoader",
            "inputs": {"vae_name": H3_AUDIO_VAE_MODEL},
        },
        "6": {
            "class_type": "LoadImage",
            "inputs": {"image": first_upload_name},
        },
    }
    i2v_inputs: dict[str, Any] = {
        "clip": ["3", 0],
        "vae": ["4", 0],
        "prompt": spec.prompt,
        "width": w,
        "height": h,
        "length": frames,
        "first_frame": ["6", 0],
    }
    if last_upload_name is not None:
        wf["7"] = {"class_type": "LoadImage", "inputs": {"image": last_upload_name}}
        i2v_inputs["last_frame"] = ["7", 0]

    wf["8"] = {"class_type": "MiniMaxH3ImageToVideo", "inputs": i2v_inputs}
    wf["9"] = {"class_type": "BasicGuider", "inputs": {"model": ["2", 0], "conditioning": ["8", 0]}}
    wf["10"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": int(spec.seed)}}
    wf["11"] = {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}}
    wf["12"] = {
        "class_type": "BasicScheduler",
        "inputs": {"model": ["2", 0], "scheduler": "simple", "steps": int(spec.steps), "denoise": 1.0},
    }
    wf["13"] = {
        "class_type": "SamplerCustomAdvanced",
        "inputs": {
            "noise": ["10", 0],
            "guider": ["9", 0],
            "sampler": ["11", 0],
            "sigmas": ["12", 0],
            "latent_image": ["8", 1],
        },
    }
    wf["14"] = {"class_type": "VAEDecode", "inputs": {"samples": ["13", 0], "vae": ["4", 0]}}
    wf["15"] = {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["13", 0], "vae": ["5", 0]}}
    wf["16"] = {
        "class_type": "CreateVideo",
        "inputs": {
            "images": ["14", 0],
            "audio": ["15", 0],
            "fps": 24.0,
            "bit_depth": 8,
            "color_space": "sRGB",
            "chroma_subsampling": "420",
            "codec": "none",
        },
    }
    wf["17"] = {
        "class_type": "SaveVideo",
        "inputs": {
            "video": ["16", 0],
            "filename_prefix": f"vault_h3/{spec.job_id}",
            "format": "mp4",
            "format.codec": "h264",
            "format.codec.encoding": "re-encode",
            "format.codec.encoding.crf": 18.0,
        },
    }
    return wf


def build_h3_t2va_workflow(
    job_id: str,
    prompt: str,
    width: int = 960,
    height: int = 544,
    frames: int = 73,
    seed: int = 310999,
    steps: int = 20,
) -> dict[str, dict[str, Any]]:
    """Build a ComfyUI 0.44.2 API workflow for MiniMax H3 T2VA using EmptyMiniMaxH3LatentAV."""
    w, h = fit_aspect(width, height, multiple=32)
    f = snap17(frames)
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": H3_UNET_MODEL, "weight_dtype": "default"}},
        "2": {"class_type": "MiniMaxH3SigmaShift", "inputs": {"model": ["1", 0], "shift_video": 12.0, "shift_audio": 3.0}},
        "3": {"class_type": "CLIPLoader", "inputs": {"clip_name": H3_CLIP_MODEL, "type": "minimax", "device": "default"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": H3_VIDEO_VAE_MODEL}},
        "5": {"class_type": "VAELoader", "inputs": {"vae_name": H3_AUDIO_VAE_MODEL}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 0], "text": prompt}},
        "7": {"class_type": "EmptyMiniMaxH3LatentAV", "inputs": {"width": w, "height": h, "length": f}},
        "8": {"class_type": "BasicGuider", "inputs": {"model": ["2", 0], "conditioning": ["6", 0]}},
        "9": {"class_type": "RandomNoise", "inputs": {"noise_seed": int(seed)}},
        "10": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}},
        "11": {"class_type": "BasicScheduler", "inputs": {"model": ["2", 0], "scheduler": "simple", "steps": int(steps), "denoise": 1.0}},
        "12": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["9", 0], "guider": ["8", 0], "sampler": ["10", 0], "sigmas": ["11", 0], "latent_image": ["7", 0]}},
        "13": {"class_type": "VAEDecode", "inputs": {"samples": ["12", 0], "vae": ["4", 0]}},
        "14": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["12", 0], "vae": ["5", 0]}},
        "15": {"class_type": "CreateVideo", "inputs": {"images": ["13", 0], "audio": ["14", 0], "fps": 24.0, "bit_depth": 8, "color_space": "sRGB", "chroma_subsampling": "420", "codec": "none"}},
        "16": {"class_type": "SaveVideo", "inputs": {"video": ["15", 0], "filename_prefix": f"vault_h3/{job_id}", "format": "mp4", "format.codec": "h264", "format.codec.encoding": "re-encode", "format.codec.encoding.crf": 18.0}},
    }


def build_acestep_workflow(spec: AceStepTrackSpec) -> dict[str, dict[str, Any]]:
    """Build a ComfyUI 0.44.2 API workflow for ACE-Step v1 3.5B zero-vocal instrumental music."""
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ACESTEP_CKPT_MODEL}},
        "2": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["1", 0], "shift": 5.0}},
        "3": {"class_type": "LatentOperationTonemapReinhard", "inputs": {"multiplier": 1.0}},
        "4": {"class_type": "LatentApplyOperationCFG", "inputs": {"model": ["2", 0], "operation": ["3", 0]}},
        "5": {
            "class_type": "TextEncodeAceStepAudio",
            "inputs": {"clip": ["1", 1], "tags": spec.tags, "lyrics": spec.lyrics, "lyrics_strength": 0.99},
        },
        "6": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["5", 0]}},
        "7": {
            "class_type": "EmptyAceStepLatentAudio",
            "inputs": {"seconds": float(spec.duration_sec), "batch_size": 1},
        },
        "8": {
            "class_type": "KSampler",
            "inputs": {
                "model": ["4", 0],
                "seed": int(spec.seed),
                "steps": int(spec.steps),
                "cfg": float(spec.cfg),
                "sampler_name": "euler",
                "scheduler": "simple",
                "positive": ["5", 0],
                "negative": ["6", 0],
                "latent_image": ["7", 0],
                "denoise": 1.0,
            },
        },
        "9": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["8", 0], "vae": ["1", 2]}},
        "10": {"class_type": "SaveAudio", "inputs": {"audio": ["9", 0], "filename_prefix": f"vault_acestep/{spec.job_id}"}},
    }


def _expand_dynamic_inputs(
    schema_inputs: dict[str, Any],
    live_inputs: dict[str, Any],
    prefix: list[str] | None = None,
) -> tuple[dict[str, Any], dict[str, Any], list[str]]:
    """Mirror ComfyUI `_io.DynamicCombo._expand_schema_for_dynamic` dotted-key schema expansion."""
    req_out: dict[str, Any] = {}
    opt_out: dict[str, Any] = {}
    errors: list[str] = []
    prefix = prefix or []
    for section, dest in (("required", req_out), ("optional", opt_out)):
        for key, spec in (schema_inputs.get(section) or {}).items():
            full_key = ".".join(prefix + [key])
            dest[full_key] = spec
            if isinstance(spec, list) and spec and spec[0] == "COMFY_DYNAMICCOMBO_V3":
                opts = (spec[1] or {}).get("options", [])
                opt_keys = [o.get("key") for o in opts]
                if full_key in live_inputs:
                    chosen = live_inputs[full_key]
                    matched = next((o for o in opts if o.get("key") == chosen), None)
                    if matched is None:
                        errors.append(f"invalid dynamic combo '{full_key}={chosen}', valid={opt_keys}")
                    else:
                        sub_req, sub_opt, sub_err = _expand_dynamic_inputs(
                            matched.get("inputs") or {}, live_inputs, prefix + [key]
                        )
                        req_out.update(sub_req)
                        opt_out.update(sub_opt)
                        errors.extend(sub_err)
    return req_out, opt_out, errors


def _extract_combo_options(spec: Any) -> tuple[bool, list[Any]]:
    if not isinstance(spec, list) or not spec:
        return False, []
    first = spec[0]
    if isinstance(first, list):
        return True, first
    if first == "COMBO" and len(spec) > 1 and isinstance(spec[1], dict):
        return True, list(spec[1].get("options") or [])
    if first == "COMFY_DYNAMICCOMBO_V3" and len(spec) > 1 and isinstance(spec[1], dict):
        return True, [o.get("key") for o in (spec[1].get("options") or [])]
    return False, []


def _expected_link_type(spec: Any) -> str | None:
    if isinstance(spec, list) and spec and isinstance(spec[0], str):
        return spec[0]
    return None


def validate_workflow_against_object_info(
    workflow: dict[str, dict[str, Any]],
    object_info: dict[str, Any],
    load_image_sources: dict[str, Path] | None = None,
) -> dict[str, Any]:
    """Validate every node, required/dynamic input key, combo option, and typed link against live `/object_info`."""
    errors: list[str] = []
    warnings: list[str] = []
    load_image_sources = load_image_sources or {}
    output_nodes = 0

    # Acyclicity check.
    state: dict[str, int] = {}

    def dfs(nid: str) -> None:
        state[nid] = 1
        node = workflow.get(nid) or {}
        for val in (node.get("inputs") or {}).values():
            if isinstance(val, list) and len(val) == 2 and isinstance(val[0], str) and isinstance(val[1], int):
                src = val[0]
                if src in workflow:
                    if state.get(src, 0) == 1:
                        errors.append(f"dependency cycle involving node {nid} -> {src}")
                    elif state.get(src, 0) == 0:
                        dfs(src)
        state[nid] = 2

    for nid in workflow:
        if state.get(nid, 0) == 0:
            dfs(nid)

    for nid, node in workflow.items():
        ctype = node.get("class_type")
        if not ctype or ctype not in object_info:
            errors.append(f"node {nid}: unknown class_type '{ctype}'")
            continue
        info = object_info[ctype]
        if info.get("output_node"):
            output_nodes += 1
        live_inputs = node.get("inputs") or {}
        req_specs, opt_specs, dyn_errs = _expand_dynamic_inputs(info.get("input") or {}, live_inputs)
        errors.extend(f"node {nid} ({ctype}): {e}" for e in dyn_errs)
        all_specs = {**opt_specs, **req_specs}

        for rkey in req_specs:
            if rkey not in live_inputs:
                errors.append(f"node {nid} ({ctype}): missing required input '{rkey}'")

        for ikey, val in live_inputs.items():
            if ikey not in all_specs:
                errors.append(f"node {nid} ({ctype}): unexpected input key '{ikey}'")
                continue
            spec = all_specs[ikey]
            is_link = isinstance(val, list) and len(val) == 2 and isinstance(val[0], str) and isinstance(val[1], int)
            if is_link:
                src_id, slot = val[0], val[1]
                if src_id not in workflow:
                    errors.append(f"node {nid} ({ctype}).{ikey}: missing source node '{src_id}'")
                    continue
                src_type = workflow[src_id].get("class_type")
                src_info = object_info.get(src_type or "")
                if not src_info:
                    continue
                outputs = src_info.get("output") or []
                if slot < 0 or slot >= len(outputs):
                    errors.append(f"node {nid} ({ctype}).{ikey}: slot {slot} out of range for {src_type} (len={len(outputs)})")
                    continue
                got_t = outputs[slot]
                exp_t = _expected_link_type(spec)
                if exp_t and exp_t != "*" and got_t != "*" and got_t != exp_t:
                    errors.append(f"node {nid} ({ctype}).{ikey}: type mismatch {src_type}[{slot}]={got_t} != {exp_t}")
                continue

            is_combo, options = _extract_combo_options(spec)
            if is_combo:
                if ctype == "LoadImage" and ikey == "image":
                    src_path = load_image_sources.get(nid)
                    if src_path is None:
                        errors.append(f"node {nid} (LoadImage): missing local source mapping")
                    else:
                        ok_png, pw, ph, msg = inspect_png_header(src_path)
                        if not ok_png:
                            errors.append(f"node {nid} (LoadImage): source PNG invalid ({src_path}: {msg})")
                        elif val not in options:
                            warnings.append(f"node {nid} (LoadImage): staged_on_execute ({pw}x{ph} PNG verified on disk)")
                elif val not in options:
                    errors.append(f"node {nid} ({ctype}).{ikey}: value '{val}' not in live server combo ({len(options)} opts)")
            else:
                exp_t = _expected_link_type(spec)
                meta = spec[1] if isinstance(spec, list) and len(spec) > 1 and isinstance(spec[1], dict) else {}
                if exp_t == "INT":
                    if not isinstance(val, int) or isinstance(val, bool):
                        errors.append(f"node {nid} ({ctype}).{ikey}: expected INT, got {type(val).__name__}")
                    else:
                        if "min" in meta and val < meta["min"]:
                            errors.append(f"node {nid} ({ctype}).{ikey}: {val} < min {meta['min']}")
                        if "max" in meta and val > meta["max"]:
                            errors.append(f"node {nid} ({ctype}).{ikey}: {val} > max {meta['max']}")
                elif exp_t == "FLOAT":
                    if not isinstance(val, (int, float)) or isinstance(val, bool):
                        errors.append(f"node {nid} ({ctype}).{ikey}: expected FLOAT, got {type(val).__name__}")
                    else:
                        if "min" in meta and float(val) < float(meta["min"]):
                            errors.append(f"node {nid} ({ctype}).{ikey}: {val} < min {meta['min']}")
                        if "max" in meta and float(val) > float(meta["max"]):
                            errors.append(f"node {nid} ({ctype}).{ikey}: {val} > max {meta['max']}")
                elif exp_t == "STRING" and not isinstance(val, str):
                    errors.append(f"node {nid} ({ctype}).{ikey}: expected STRING, got {type(val).__name__}")
                elif exp_t == "BOOLEAN" and not isinstance(val, bool):
                    errors.append(f"node {nid} ({ctype}).{ikey}: expected BOOLEAN, got {type(val).__name__}")

    if output_nodes == 0:
        errors.append("workflow has no ComfyUI output_node")

    return {
        "ok": len(errors) == 0,
        "node_count": len(workflow),
        "output_nodes": output_nodes,
        "errors": errors,
        "warnings": warnings,
    }


def _verify_required_models_on_server(object_info: dict[str, Any]) -> dict[str, Any]:
    checks = [
        ("UNETLoader", "unet_name", H3_UNET_MODEL),
        ("VAELoader", "vae_name", H3_VIDEO_VAE_MODEL),
        ("VAELoader", "vae_name", H3_AUDIO_VAE_MODEL),
        ("CLIPLoader", "clip_name", H3_CLIP_MODEL),
        ("CheckpointLoaderSimple", "ckpt_name", ACESTEP_CKPT_MODEL),
    ]
    results: list[dict[str, Any]] = []
    ok = True
    for node_name, key, model_file in checks:
        spec = ((object_info.get(node_name) or {}).get("input") or {}).get("required", {}).get(key)
        _, opts = _extract_combo_options(spec)
        found = model_file in opts
        if not found:
            ok = False
        results.append({"node": node_name, "input": key, "model": model_file, "present": found})
    extra_nodes = ["EmptyMiniMaxH3LatentAV", "MiniMaxH3ImageToVideo", "MiniMaxH3SigmaShift", "TextEncodeAceStepAudio", "EmptyAceStepLatentAudio"]
    nodes_present = {n: (n in object_info) for n in extra_nodes}
    if not all(nodes_present.values()):
        ok = False
    return {"ok": ok, "models": results, "key_nodes": nodes_present}


def _select_jobs(only: str, ids: list[str]) -> tuple[list[H3ShotSpec], list[AceStepTrackSpec]]:
    id_set = {tok.strip() for item in ids for tok in item.split(",") if tok.strip()}
    h3_jobs = [] if only == "acestep" else [s for s in H3_MANIFEST if not id_set or s.job_id in id_set]
    ace_jobs = [] if only == "h3" else [s for s in ACESTEP_MANIFEST if not id_set or s.job_id in id_set]
    return h3_jobs, ace_jobs


def validate_manifest(
    root: Path,
    comfy_url: str,
    validate_8188: bool,
    only: str = "all",
    ids: list[str] | None = None,
    export_dir: Path | None = None,
) -> dict[str, Any]:
    """Build and deterministically validate all selected H3 & ACE-Step workflows (100% read-only)."""
    h3_jobs, ace_jobs = _select_jobs(only, ids or [])
    mem = check_mps_memory_budget(comfy_url) if validate_8188 else {"skipped": True, "concurrency": MAX_CONCURRENCY}
    object_info = _http_get_json(f"{comfy_url}/object_info", timeout=30) if validate_8188 else {}
    server_models = _verify_required_models_on_server(object_info) if validate_8188 else {"skipped": True}

    if export_dir is not None:
        export_dir.mkdir(parents=True, exist_ok=True)

    job_reports: list[dict[str, Any]] = []
    source_png_verified = 0
    total_errors = 0

    for spec in h3_jobs:
        errs: list[str] = []
        w, h = fit_aspect(spec.width, spec.height, multiple=32)
        frames = snap17(spec.frames)
        prof = auto_profile(w, h, frames)
        if (w, h) != (spec.width, spec.height):
            errs.append(f"non-32-aligned dimensions {spec.width}x{spec.height} != {w}x{h}")
        if frames != spec.frames:
            errs.append(f"non-17k+5 frame count {spec.frames} != {frames}")
        if not prof["ok"]:
            errs.append(prof["advice"])
        if prof["cost_ratio"] >= 1.2:
            errs.append(f"cost_ratio {prof['cost_ratio']} >= 1.2x ultra-safe budget")

        p1 = (root / spec.first_frame_rel).resolve()
        ok1, pw1, ph1, msg1 = inspect_png_header(p1)
        if not ok1:
            errs.append(f"missing/invalid first_frame: {spec.first_frame_rel} ({msg1})")
        else:
            source_png_verified += 1

        load_map: dict[str, Path] = {"6": p1}
        last_name: str | None = None
        if spec.last_frame_rel is not None:
            p2 = (root / spec.last_frame_rel).resolve()
            ok2, pw2, ph2, msg2 = inspect_png_header(p2)
            if not ok2:
                errs.append(f"missing/invalid last_frame: {spec.last_frame_rel} ({msg2})")
            else:
                source_png_verified += 1
            load_map["7"] = p2
            last_name = f"vault_h3_inputs/{p2.name}"

        first_name = f"vault_h3_inputs/{p1.name}"
        wf = build_h3_workflow(spec, first_name, last_name)
        if export_dir is not None:
            (export_dir / f"{spec.job_id}.api.json").write_text(
                json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )

        graph_res = (
            validate_workflow_against_object_info(wf, object_info, load_map)
            if validate_8188
            else {"ok": True, "node_count": len(wf), "output_nodes": 1, "errors": [], "warnings": []}
        )
        errs.extend(graph_res["errors"])
        if errs:
            total_errors += len(errs)

        job_reports.append({
            "job_id": spec.job_id,
            "pipeline": "minimax_h3",
            "mode": spec.mode,
            "aspect": spec.aspect,
            "canvas": f"{w}x{h}",
            "frames": frames,
            "duration_sec": prof["duration_sec"],
            "cost_ratio": prof["cost_ratio"],
            "source_images": [spec.first_frame_rel] + ([spec.last_frame_rel] if spec.last_frame_rel else []),
            "node_count": graph_res["node_count"],
            "ok": len(errs) == 0,
            "errors": errs,
            "warnings": graph_res["warnings"],
        })

    for spec in ace_jobs:
        errs = []
        if ZERO_VOCAL_TAG_SUFFIX not in spec.tags.lower():
            errs.append("missing mandatory zero-vocal tag guard in tags")
        if "[instrumental]" not in spec.lyrics.lower():
            errs.append("missing [instrumental] tag in lyrics")
        wf = build_acestep_workflow(spec)
        if export_dir is not None:
            (export_dir / f"{spec.job_id}.api.json").write_text(
                json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
        graph_res = (
            validate_workflow_against_object_info(wf, object_info)
            if validate_8188
            else {"ok": True, "node_count": len(wf), "output_nodes": 1, "errors": [], "warnings": []}
        )
        errs.extend(graph_res["errors"])
        if errs:
            total_errors += len(errs)

        job_reports.append({
            "job_id": spec.job_id,
            "pipeline": "acestep_v1_3.5b",
            "mode": "t2a_instrumental",
            "duration_sec": spec.duration_sec,
            "cutdowns_sec": [15, 30, 60],
            "target_lufs": -16.0,
            "bpm": spec.bpm,
            "node_count": graph_res["node_count"],
            "ok": len(errs) == 0,
            "errors": errs,
            "warnings": graph_res["warnings"],
        })

    passed = sum(1 for r in job_reports if r["ok"])
    all_ok = (
        total_errors == 0
        and passed == len(job_reports)
        and (server_models.get("ok", True) if validate_8188 else True)
    )
    h3_ratios = [r["cost_ratio"] for r in job_reports if r["pipeline"] == "minimax_h3"]
    return {
        "ok": all_ok,
        "mode": "dry_run",
        "validated_against_8188": validate_8188,
        "submitted_prompt_count": 0,
        "comfy_url": comfy_url,
        "concurrency": MAX_CONCURRENCY,
        "total_jobs": len(job_reports),
        "validated_jobs": passed,
        "h3_jobs": len(h3_jobs),
        "acestep_jobs": len(ace_jobs),
        "source_pngs_verified": source_png_verified,
        "h3_cost_ratio_range": [min(h3_ratios), max(h3_ratios)] if h3_ratios else [],
        "server_models": server_models,
        "mps_memory_budget": mem,
        "jobs": job_reports,
    }


def _upload_image_to_comfy(comfy_url: str, img_path: Path, subfolder: str = "vault_h3_inputs") -> str:
    boundary = f"----VaultProducer{uuid.uuid4().hex}"
    ctype = mimetypes.guess_type(img_path.name)[0] or "image/png"
    raw = img_path.read_bytes()
    parts = [
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"subfolder\"\r\n\r\n{subfolder}\r\n".encode(),
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n".encode(),
        (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{img_path.name}\"\r\n"
            f"Content-Type: {ctype}\r\n\r\n"
        ).encode()
        + raw
        + b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ]
    body = b"".join(parts)
    req = urllib.request.Request(
        f"{comfy_url}/upload/image",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        res = json.loads(resp.read().decode("utf-8"))
    sub = res.get("subfolder") or ""
    name = res["name"]
    return f"{sub}/{name}" if sub else name


def _submit_and_wait_prompt(comfy_url: str, workflow: dict[str, Any], poll_sec: float = 3.0, timeout_sec: float = 3600.0) -> dict[str, Any]:
    client_id = f"vault-mps-{uuid.uuid4().hex[:8]}"
    payload = json.dumps({"prompt": workflow, "client_id": client_id}).encode("utf-8")
    req = urllib.request.Request(
        f"{comfy_url}/prompt",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        queued = json.loads(resp.read().decode("utf-8"))
    prompt_id = queued["prompt_id"]
    deadline = time.time() + timeout_sec
    min_vram_free_gb: float | None = None
    while time.time() < deadline:
        time.sleep(poll_sec)
        try:
            st = _http_get_json(f"{comfy_url}/system_stats", timeout=10)
            dev0 = (st.get("devices") or [{}])[0]
            vf = round(float(dev0.get("vram_free", 0)) / (1024.0 ** 3), 2)
            min_vram_free_gb = vf if min_vram_free_gb is None else min(min_vram_free_gb, vf)
        except Exception:
            pass
        hist = _http_get_json(f"{comfy_url}/history/{prompt_id}", timeout=15)
        if prompt_id in hist:
            entry = hist[prompt_id]
            return {"prompt_id": prompt_id, "min_vram_free_gb": min_vram_free_gb, "outputs": entry.get("outputs", {}), "status": entry.get("status", {})}
    raise TimeoutError(f"ComfyUI prompt {prompt_id} timed out after {timeout_sec}s")


def _download_comfy_file(comfy_url: str, file_info: dict[str, Any], dest: Path) -> Path:
    qs = urllib.parse.urlencode({
        "filename": file_info["filename"],
        "subfolder": file_info.get("subfolder", ""),
        "type": file_info.get("type", "output"),
    })
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(f"{comfy_url}/view?{qs}", timeout=120) as resp:
        dest.write_bytes(resp.read())
    return dest


def _write_slim_sidecar(asset_path: Path, root: Path, payload: dict[str, Any]) -> Path:
    meta_path = Path(f"{asset_path}.meta.json")
    rel = asset_path.resolve().relative_to(root.resolve()).as_posix() if root.resolve() in asset_path.resolve().parents else asset_path.name
    payload = {
        "schema_version": "1.0",
        "file_name": asset_path.name,
        "relative_path": rel,
        "contains_people": False,
        "contains_vocals": False,
        **payload,
    }
    meta_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return meta_path


def _ffprobe_json(media_path: Path) -> dict[str, Any]:
    out = subprocess.check_output(
        [DEFAULT_FFPROBE, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(media_path)],
        text=True,
        timeout=30,
    )
    return json.loads(out)


def postprocess_h3_video(raw_mp4: Path, out_mp4: Path, spec: H3ShotSpec, root: Path) -> dict[str, Any]:
    """Normalize MiniMax H3 MP4 to Vault H.264 High yuv420p BT.709 TV + -14 LUFS 48kHz stereo and write sidecar."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            DEFAULT_FFMPEG, "-y", "-i", str(raw_mp4),
            "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "18",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-movflags", "+faststart",
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
            str(out_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    probe = _ffprobe_json(out_mp4)
    vstream = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), {})
    dur = round(float(probe.get("format", {}).get("duration", 0.0)), 3)
    _write_slim_sidecar(
        out_mp4,
        root,
        {
            "asset_id": f"08_h3_{spec.job_id}",
            "category": "08_broll_videos_动态自然空镜视频",
            "subcategory": "minimax_h3_mps_generated",
            "asset_type": "video_broll",
            "license_tier": "AI-Generated-Local-ComfyUI",
            "summary_zh": spec.title_zh,
            "summary_en": spec.summary_en,
            "ai_director_notes_zh": f"MiniMax H3 ({spec.mode.upper()}) Apple Silicon MPS 生成空镜，原生 24fps 同步环境声，可直接切入 B-Roll 轨道。",
            "when_to_use_zh": "短剧或小红书空镜转场、情绪定场与背景氛围铺垫。",
            "avoid_when_zh": "勿非等比拉伸跨画幅使用。",
            "avoid_tags": ["avoid_aspect_stretch"],
            "narrative_role": "broll_atmosphere",
            "mood_tags": list(spec.mood_tags),
            "scene_tags": list(spec.scene_tags),
            "genre_fit": ["short_drama_9x16", "xiaohongshu_3x4", "wechat_mid_16x9"],
            "compositing": {
                "mode": "direct_track",
                "has_alpha": False,
                "loopable": False,
                "recommended_gain_db": -20.0,
                "ffmpeg_snippet": f"{DEFAULT_FFMPEG} -i '{out_mp4.name}' -c:v copy -af 'volume=-20dB' -c:a aac out.mp4",
            },
            "measured_tech": {
                "file_size_bytes": out_mp4.stat().st_size,
                "width": int(vstream.get("width", spec.width)),
                "height": int(vstream.get("height", spec.height)),
                "aspect_ratio": spec.aspect,
                "fps": 24.0,
                "duration_sec": dur,
                "video_codec": "h264",
                "pix_fmt": "yuv420p",
                "has_audio": True,
                "audio_codec": "aac",
                "sample_rate": 48000,
                "channels": 2,
            },
        },
    )
    return {"output_mp4": str(out_mp4), "size_bytes": out_mp4.stat().st_size, "duration_sec": dur}


def postprocess_acestep_audio(raw_audio: Path, out_dir: Path, spec: AceStepTrackSpec, root: Path) -> dict[str, Any]:
    """Normalize ACE-Step output to -16 LUFS 48kHz stereo WAV (60s) + 15s/30s cutdowns + slimmed sidecars."""
    out_dir.mkdir(parents=True, exist_ok=True)
    # Pass 1: measure integrated loudness.
    p1 = subprocess.run(
        [DEFAULT_FFMPEG, "-y", "-i", str(raw_audio), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=True,
    )
    m = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p1.stderr)
    ln = json.loads(m.group(0)) if m else {}
    ln_filter = (
        f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={ln['input_i']}:measured_TP={ln['input_tp']}:"
        f"measured_LRA={ln['input_lra']}:measured_thresh={ln['input_thresh']}:offset={ln['target_offset']}:linear=true"
        if "input_i" in ln
        else "loudnorm=I=-16:TP=-1.5:LRA=11"
    )
    written: list[str] = []
    for dur in (60, 30, 15):
        stem = re.sub(r"_60s$", "", spec.job_id)
        wav_path = out_dir / f"{stem}_{dur}s.wav"
        fade_out_st = max(0.0, dur - 1.5)
        af = f"{ln_filter},atrim=0:{dur},afade=t=in:st=0:d=0.05,afade=t=out:st={fade_out_st:.2f}:d=1.5"
        subprocess.run(
            [DEFAULT_FFMPEG, "-y", "-i", str(raw_audio), "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(wav_path)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        _write_slim_sidecar(
            wav_path,
            root,
            {
                "asset_id": f"02_ace_{stem}_{dur}s",
                "category": "02_audio_音频素材",
                "subcategory": "acestep_v1_3.5b_instrumentals",
                "asset_type": "audio_bgm",
                "license_tier": "AI-Generated-Local-ComfyUI",
                "summary_zh": f"{spec.title_zh}（{dur}s 剪辑版，-16 LUFS 48kHz 立体声）",
                "summary_en": f"{spec.summary_en} ({dur}s cutdown, -16 LUFS, 48kHz stereo WAV).",
                "ai_director_notes_zh": f"ACE-Step v1 3.5B 纯器乐无人声底轨（{spec.bpm} BPM），已两遍响度标准化至 -16 LUFS，口播时压至 -22 dB 即可。",
                "when_to_use_zh": "短剧、科普口播及小红书视频纯器乐情绪铺底。",
                "avoid_when_zh": "严禁与高能量人声同电平硬叠造成频段掩蔽。",
                "avoid_tags": ["avoid_masking_voiceover"],
                "narrative_role": "music_bed",
                "mood_tags": list(spec.mood_tags),
                "scene_tags": list(spec.scene_tags),
                "genre_fit": ["short_drama_9x16", "douyin_short", "wechat_mid_16x9", "xiaohongshu_3x4"],
                "compositing": {
                    "mode": "audio_bus",
                    "has_alpha": False,
                    "loopable": False,
                    "recommended_gain_db": -22.0,
                    "ffmpeg_snippet": f"{DEFAULT_FFMPEG} -i video.mp4 -i '{wav_path.name}' -filter_complex \"[1:a]volume=-22dB[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]\" -map 0:v -map '[a]' -c:v copy out.mp4",
                },
                "measured_tech": {
                    "file_size_bytes": wav_path.stat().st_size,
                    "duration_sec": float(dur),
                    "sample_rate": 48000,
                    "channels": 2,
                    "audio_codec": "pcm_s16le",
                    "target_lufs": -16.0,
                    "bpm": spec.bpm,
                },
            },
        )
        written.append(str(wav_path))
    return {"outputs_wav": written}


def execute_approved_batch(
    root: Path,
    comfy_url: str,
    out_dir: Path,
    only: str,
    ids: list[str],
) -> dict[str, Any]:
    """Sequential (concurrency=1) live execution. ONLY reachable via explicit `--execute-approved`."""
    pre = validate_manifest(root, comfy_url, validate_8188=True, only=only, ids=ids)
    if not pre["ok"]:
        raise RuntimeError("Pre-execution validation against 8188 failed; aborting before any /prompt call.")
    if not pre["mps_memory_budget"].get("go", False) and only != "acestep":
        raise RuntimeError(f"MPS memory precheck NO-GO: {pre['mps_memory_budget'].get('verdict')}")

    h3_jobs, ace_jobs = _select_jobs(only, ids)
    results: list[dict[str, Any]] = []
    out_dir.mkdir(parents=True, exist_ok=True)

    for spec in h3_jobs:
        up1 = _upload_image_to_comfy(comfy_url, (root / spec.first_frame_rel).resolve())
        up2 = _upload_image_to_comfy(comfy_url, (root / spec.last_frame_rel).resolve()) if spec.last_frame_rel else None
        wf = build_h3_workflow(spec, up1, up2)
        run = _submit_and_wait_prompt(comfy_url, wf)
        node_out = run["outputs"].get("17", {})
        files = node_out.get("videos") or node_out.get("images") or []
        if not files:
            raise RuntimeError(f"No SaveVideo output returned for {spec.job_id}")
        raw_path = _download_comfy_file(comfy_url, files[0], out_dir / "raw_h3" / f"{spec.job_id}_raw.mp4")
        pp = postprocess_h3_video(raw_path, out_dir / "h3_videos" / f"{spec.job_id}.mp4", spec, root)
        results.append({"job_id": spec.job_id, "prompt_id": run["prompt_id"], "min_vram_free_gb": run["min_vram_free_gb"], **pp})

    for spec in ace_jobs:
        wf = build_acestep_workflow(spec)
        run = _submit_and_wait_prompt(comfy_url, wf)
        files = run["outputs"].get("10", {}).get("audio") or []
        if not files:
            raise RuntimeError(f"No SaveAudio output returned for {spec.job_id}")
        ext = Path(files[0]["filename"]).suffix or ".flac"
        raw_path = _download_comfy_file(comfy_url, files[0], out_dir / "raw_acestep" / f"{spec.job_id}_raw{ext}")
        pp = postprocess_acestep_audio(raw_path, out_dir / "acestep_wavs", spec, root)
        results.append({"job_id": spec.job_id, "prompt_id": run["prompt_id"], "min_vram_free_gb": run["min_vram_free_gb"], **pp})

    return {"ok": True, "mode": "execute_approved", "concurrency": MAX_CONCURRENCY, "submitted_prompt_count": len(results), "results": results}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Apple Silicon MPS ComfyUI MiniMax H3 (8 shots) & ACE-Step 3.5B (12 tracks) Vault Producer. Defaults to safe --dry-run."
    )
    ap.add_argument("--root", default=str(ROOT), help="AI Video Vault root directory.")
    ap.add_argument("--comfy-url", default=DEFAULT_COMFY_URL, help="ComfyUI base URL (default http://127.0.0.1:8188).")
    ap.add_argument("--dry-run", action="store_true", help="Read-only validation mode (default unless --execute-approved is explicitly passed).")
    ap.add_argument("--validate-against-8188", action="store_true", help="Validate all workflow graphs, models, and MPS memory against live ComfyUI /object_info & /system_stats.")
    ap.add_argument("--execute-approved", action="store_true", help="SAFETY GATE: Explicitly permit live /upload/image and sequential /prompt submission after user approval.")
    ap.add_argument("--only", choices=("all", "h3", "acestep"), default="all", help="Filter pipeline subset.")
    ap.add_argument("--ids", action="append", default=[], help="Comma-separated or repeatable job_id filter.")
    ap.add_argument("--export-workflows-dir", default=None, help="Optional directory to dump validated ComfyUI API workflow JSONs without executing.")
    ap.add_argument("--output-dir", default="/tmp/vault_mps_producer_out", help="Output directory when --execute-approved is set.")
    ap.add_argument("--json", action="store_true", help="Emit full machine-readable JSON report to stdout.")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    root = Path(args.root).resolve()
    comfy_url = args.comfy_url.rstrip("/")

    # Hard safety gate: --dry-run ALWAYS overrides, and absence of --execute-approved defaults to dry-run.
    live_exec = bool(args.execute_approved) and not bool(args.dry_run)

    if live_exec:
        report = execute_approved_batch(root, comfy_url, Path(args.output_dir).resolve(), args.only, args.ids)
    else:
        export_dir = Path(args.export_workflows_dir).resolve() if args.export_workflows_dir else None
        report = validate_manifest(
            root=root,
            comfy_url=comfy_url,
            validate_8188=bool(args.validate_against_8188),
            only=args.only,
            ids=args.ids,
            export_dir=export_dir,
        )

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        mem = report.get("mps_memory_budget", {})
        print(
            f"[{'PASS' if report['ok'] else 'FAIL'}] mode={report['mode']} "
            f"validated={report.get('validated_jobs', len(report.get('results', [])))}/{report.get('total_jobs', len(report.get('results', [])))} "
            f"submitted={report.get('submitted_prompt_count', 0)} concurrency={report.get('concurrency', MAX_CONCURRENCY)}"
        )
        if mem and not mem.get("skipped"):
            print(
                f"  MPS Memory: {mem['verdict']} | vram_free={mem['vram_free_gb']}/{mem['vram_total_gb']} GB | "
                f"ram_free={mem['ram_free_gb']}/{mem['ram_total_gb']} GB | swap_used={mem['swap']['used_gb']} GB"
            )
        for j in report.get("jobs", []):
            if not j["ok"]:
                print(f"  ERR {j['job_id']}: {'; '.join(j['errors'])}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
