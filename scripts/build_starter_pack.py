#!/usr/bin/env python3
"""Deterministic Starter Pack builder for AI Video Vault v1.2.0.

Packages a lightweight (~70–100 MB, strictly <= 140 MB) onboarding media bundle
(`starter_pack_v1.2.0.tar.gz`) plus a compact committed manifest
(`starter_pack_manifest.json`, < 50 KB) so anyone with a fresh lightweight Git
clone can immediately run both 9:16 Douyin and 16:9 WeChat AI Director Autopilot
pipelines end-to-end with 0 QC failures, inspect showcase demos, and explore
curated MiniMax H3 B-roll, ACE-Step instrumentals, alpha WebM transitions,
foley SFX, LUTs, covers/safezones, and HUD/data overlays.

Usage:
  python3 -B scripts/build_starter_pack.py
  python3 -B scripts/build_starter_pack.py --out-dir /tmp/v120_release_assets --json
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import sys
import tarfile
from collections import Counter
from pathlib import Path
from typing import Any

PACK_ID = "starter_pack_v1.2.0"
PACK_VERSION = "1.2.0"
TARBALL_FILENAME = "starter_pack_v1.2.0.tar.gz"
DEFAULT_DOWNLOAD_URL = (
    "https://github.com/sbraveyoung/ai-video-vault/releases/download/v1.2.0/"
    f"{TARBALL_FILENAME}"
)
DEFAULT_OUT_DIR = "/tmp/v120_release_assets"
MAX_TARBALL_BYTES_DEFAULT = 140 * 1024 * 1024  # 140 MiB hard ceiling
MAX_MANIFEST_BYTES = 50 * 1024  # 50 KiB ceiling for repo-root manifest
CAT_RE = re.compile(r"^(\d{2})_")

# Ordered (role, relative_path) curated list.
# Includes EVERY binary asset selected by both turnkey Autopilot demo commands
# plus curated MiniMax H3 clips, ACE-Step instrumentals, alpha transitions,
# foley SFX, covers/safezones, LUTs, HUD/chart overlays, and demo_37 + demo_38.
STARTER_PACK_ITEMS: list[tuple[str, str]] = [
    # --- Autopilot 9:16 (douyin_9x16 + room_01) ---
    ("room_pack_01", "01_images_图片素材/multi_angle_room_packs_同场景四机位正反打套图/room_01_ceo_penthouse_office_a1_wide_9x16.png"),
    ("room_pack_01", "01_images_图片素材/multi_angle_room_packs_同场景四机位正反打套图/room_01_ceo_penthouse_office_a2_ots_focus_9x16.png"),
    ("room_pack_01", "01_images_图片素材/multi_angle_room_packs_同场景四机位正反打套图/room_01_ceo_penthouse_office_a3_reverse_door_9x16.png"),
    ("room_pack_01", "01_images_图片素材/multi_angle_room_packs_同场景四机位正反打套图/room_01_ceo_penthouse_office_a4_detail_corner_9x16.png"),
    ("transition_light", "03_transitions_视频转场/trans_127_霓虹赛博故障RGB爆闪_NeonCyberGlitchRGBBurst_9x16.mp4"),
    ("transition_light", "03_transitions_视频转场/trans_121_柯达绯红胶片烧灼闪白_KodakCrimsonFilmBurn_9x16.mp4"),
    ("transition_light", "03_transitions_视频转场/trans_52_高能分形闪电劈落闪白_LightningBoltFlash_9x16_60fps.mp4"),
    ("lut", "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube"),
    ("cover_safezone", "21_cover_and_thumbnail_templates_高点击率封面模板与安全区/cover_31_悬疑红警胶片边框_SuspenseRedAlert_9x16.png"),
    ("audio_bed", "28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_02_法庭庭审悬疑人声槽混音_CourtroomTensionVoiceBed_60s.mp3"),
    ("audio_ambience", "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_07_rainy_night_bedroom_30s.wav"),
    ("sfx_impact", "02_audio_音频素材/stingers_and_logos_片头片尾音效标识/sting_23_心跳骤停反抽重击_ReverseSuckImpact_3s.wav"),
    ("sfx_impact", "02_audio_音频素材/sfx_高频音效/sfx_35_低音下潜震动冲击_SubDropImpact.wav"),
    ("sfx_impact", "02_audio_音频素材/sfx_高频音效/sfx_85_深邃低音轰鸣冲击_DeepBassBoom.wav"),

    # --- Autopilot 16:9 (wechat_16x9 + tech/cyber prompt) ---
    ("broll_16x9", "08_broll_videos_动态自然空镜视频/broll_239_现代通透玻璃中庭科技总部缓推空镜_16x9_6s.mp4"),
    ("still_16x9", "01_images_图片素材/nature_scenery_自然风光与通用空镜/nat_33_赛博纯白未来实验室走廊_16x9.png"),
    ("broll_16x9", "08_broll_videos_动态自然空镜视频/broll_214_未来实验室白昼转赛博警戒暗夜延时_16x9_6s.mp4"),
    ("broll_16x9", "08_broll_videos_动态自然空镜视频/broll_115_双屏对比自然林海赛博都市_16x9_6s.mp4"),
    ("transition_light", "03_transitions_视频转场/trans_24_霓虹激光网格扫描_LaserGridScan_1080p60.mp4"),
    ("transition_light", "03_transitions_视频转场/trans_44_霓虹线框扫描推进擦除_NeonWireframeScan_16x9_60fps.mp4"),
    ("transition_light", "03_transitions_视频转场/trans_76_全息数据流横向扫描_HoloDataStreamScan_16x9_60fps.mp4"),
    ("lut", "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube"),
    ("cover_safezone", "21_cover_and_thumbnail_templates_高点击率封面模板与安全区/cover_36_科技霓虹青赛博角标边框_TechNeonCyanCyber_16x9.png"),
    ("hud_chart_overlay", "22_infographic_and_data_videos_数据图表与科普动效视频/info_01_霓虹青蓝递增柱状图_RisingBarChart_16x9_5s.webm"),
    ("audio_bed", "28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_07_财经深度科普人声槽混音_FinanceExplainerVoiceBed_60s.wav"),
    ("audio_ambience", "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav"),
    ("foley_sfx", "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_69_机械键盘疾速敲击簇_MechanicalKeyboardRapidTyping.wav"),
    ("sfx_ui", "02_audio_音频素材/sfx_高频音效/sfx_189_轻盈弹窗滑入提示_UIPopupSlideIn.wav"),
    ("sfx_ui", "02_audio_音频素材/sfx_高频音效/sfx_278_老式相机机械快门_CameraShutterClick.wav"),

    # --- Showcase Demos (demo_37 + demo_38) ---
    ("showcase_demo", "07_showcase_demo_成片样片/demo_37_autopilot_rehearsal_9x16_midnight_neon.mp4"),
    ("showcase_demo", "07_showcase_demo_成片样片/demo_38_autopilot_rehearsal_16x9_midnight_neon.mp4"),

    # --- Curated MiniMax H3 MPS B-Roll (4 clips across 9:16 / 16:9 / 3:4) ---
    ("broll_minimax_h3", "08_broll_videos_动态自然空镜视频/minimax_h3_mps_generated/h3_04_penthouse_twilight_clouds_9x16.mp4"),
    ("broll_minimax_h3", "08_broll_videos_动态自然空镜视频/minimax_h3_mps_generated/h3_07_jiangnan_day_to_night_fl2va_16x9.mp4"),
    ("broll_minimax_h3", "08_broll_videos_动态自然空镜视频/minimax_h3_mps_generated/h3_02_jiangnan_canal_rain_9x16.mp4"),
    ("broll_minimax_h3", "08_broll_videos_动态自然空镜视频/minimax_h3_mps_generated/h3_08_pourover_coffee_steam_3x4.mp4"),

    # --- Curated ACE-Step v1-3.5B Pure Instrumentals (3 tracks) ---
    ("audio_acestep", "02_audio_音频素材/acestep_v1_3.5b_instrumentals/ace_04_dark_hybrid_orchestral_pulse_15s.wav"),
    ("audio_acestep", "02_audio_音频素材/acestep_v1_3.5b_instrumentals/ace_10_ambient_modular_synth_science_15s.wav"),
    ("audio_acestep", "02_audio_音频素材/acestep_v1_3.5b_instrumentals/ace_01_solo_cello_suspense_15s.wav"),

    # --- Curated True-Alpha WebM Optical Transitions (4 transitions) ---
    ("transition_alpha", "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_03_拉丝钢金库机械快门_BrushedSteelVaultShutter_9x16.webm"),
    ("transition_alpha", "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_04_拉丝钢金库机械快门_BrushedSteelVaultShutter_16x9.webm"),
    ("transition_alpha", "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_07_水墨豪放斜扫笔触_SumiInkBrushCurtain_9x16.webm"),
    ("transition_alpha", "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_08_水墨豪放斜扫笔触_SumiInkBrushCurtain_16x9.webm"),

    # --- Curated Foley SFX (3 additional + foley_69 above = 4 foley) ---
    ("foley_sfx", "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav"),
    ("foley_sfx", "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_06_法庭木槌双击落锤_CourtroomGavelDoubleSlam.wav"),
    ("foley_sfx", "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_07_古董铁钥匙插入转动_AntiqueIronKeyInsertTurn.wav"),

    # --- Curated Covers & Platform Safezones (4 additional + 2 covers above = 6) ---
    ("cover_safezone", "21_cover_and_thumbnail_templates_高点击率封面模板与安全区/safe_01_抖音9比16全屏UI安全区遮罩_Douyin_9x16.png"),
    ("cover_safezone", "21_cover_and_thumbnail_templates_高点击率封面模板与安全区/safe_05_微信视频号16比9横屏安全区_WeChatChannels_16x9.png"),
    ("cover_safezone", "21_cover_and_thumbnail_templates_高点击率封面模板与安全区/safe_07_小红书3比4封面黄金安全区_Xiaohongshu_3x4.png"),
    ("cover_safezone", "21_cover_and_thumbnail_templates_高点击率封面模板与安全区/cover_25_暖杏奶油治愈系圆角3比4框_WarmCreamHealing_3x4.png"),

    # --- Curated LUT (1 additional + 2 above = 3 LUTs) ---
    ("lut", "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_01_都市短剧青橙电影感_TealAndOrange.cube"),

    # --- Curated HUD Overlays (2 additional + info_01 above = 3 HUD/chart overlays) ---
    ("hud_chart_overlay", "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_01_动态目标框引线标注_TargetBracketCallout_9x16.webm"),
    ("hud_chart_overlay", "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_02_动态目标框引线标注_TargetBracketCallout_16x9.webm"),
]

DEMO_COMMANDS = [
    (
        "python3 -B 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_director_autopilot.py "
        "--platform douyin_9x16 --room-pack room_01 --title \"Midnight Neon\" --out-dir /tmp/starter_out_9x16"
    ),
    (
        "python3 -B 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_director_autopilot.py "
        "--platform wechat_16x9 --prompt \"深夜霓虹都市数据中心算力暗流悬疑科技\" "
        "--title \"Midnight Neon\" --out-dir /tmp/starter_out_16x9"
    ),
]


def resolve_root(root_arg: str | None) -> Path:
    if root_arg:
        return Path(root_arg).resolve()
    env_root = os.environ.get("AI_VIDEO_VAULT_ROOT")
    if env_root:
        return Path(env_root).resolve()
    return Path(__file__).resolve().parent.parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def compute_tree_sha256(entries: list[dict[str, Any]]) -> str:
    h = hashlib.sha256()
    for ent in sorted(entries, key=lambda x: x["relative_path"]):
        h.update(f"{ent['relative_path']}\t{ent['size_bytes']}\t{ent['sha256']}\n".encode("utf-8"))
    return h.hexdigest()


def build_reproducible_tarball(root: Path, rel_paths: list[str], out_path: Path) -> tuple[int, str]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_name(out_path.name + ".tmp")

    def _norm(ti: tarfile.TarInfo) -> tarfile.TarInfo:
        ti.uid = 0
        ti.gid = 0
        ti.uname = ""
        ti.gname = ""
        ti.mtime = 0
        return ti

    with tmp_path.open("wb") as raw_fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw_fh, mtime=0, compresslevel=6) as gz_fh:
            with tarfile.open(fileobj=gz_fh, mode="w", format=tarfile.PAX_FORMAT) as tf:
                for rel in sorted(rel_paths):
                    tf.add(str(root / rel), arcname=rel, recursive=False, filter=_norm)

    tmp_path.replace(out_path)
    return out_path.stat().st_size, sha256_file(out_path)


def validate_and_collect(root: Path) -> list[dict[str, Any]]:
    seen: set[str] = set()
    entries: list[dict[str, Any]] = []
    missing: list[str] = []
    unsafe: list[str] = []

    for role, rel in STARTER_PACK_ITEMS:
        if rel in seen:
            continue
        seen.add(rel)
        abs_p = root / rel
        if not abs_p.is_file():
            missing.append(rel)
            continue

        # Enforce zero-people / zero-vocals safety contract from .meta.json
        meta_p = Path(f"{abs_p}.meta.json")
        if meta_p.is_file():
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            if meta.get("contains_people") is True or meta.get("contains_vocals") is True:
                unsafe.append(rel)
                continue

        m = CAT_RE.match(rel)
        cat_num = m.group(1) if m else "00"
        entries.append({
            "relative_path": rel,
            "size_bytes": abs_p.stat().st_size,
            "sha256": sha256_file(abs_p),
            "category_num": cat_num,
            "role": role,
        })

    if missing:
        raise FileNotFoundError(f"Starter pack missing {len(missing)} asset(s): {missing[:5]}")
    if unsafe:
        raise ValueError(f"Starter pack safety violation (people/vocals): {unsafe}")

    entries.sort(key=lambda e: e["relative_path"])
    return entries


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Build deterministic AI Video Vault Starter Pack tarball & manifest.")
    ap.add_argument("--root", default=None, help="Vault root (default: $AI_VIDEO_VAULT_ROOT or repo root).")
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR, help=f"Directory for {TARBALL_FILENAME} (default: {DEFAULT_OUT_DIR}).")
    ap.add_argument("--manifest-out", default=None, help="Manifest JSON output path (default: <root>/starter_pack_manifest.json).")
    ap.add_argument("--download-url", default=DEFAULT_DOWNLOAD_URL, help="Release download URL written into manifest.")
    ap.add_argument("--max-mb", type=float, default=140.0, help="Hard ceiling for tarball size in MiB (default: 140.0).")
    ap.add_argument("--json", action="store_true", help="Print JSON summary to stdout.")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    root = resolve_root(args.root)
    out_dir = Path(args.out_dir).expanduser().resolve()
    tarball_path = out_dir / TARBALL_FILENAME
    manifest_path = Path(args.manifest_out).expanduser().resolve() if args.manifest_out else (root / "starter_pack_manifest.json")

    entries = validate_and_collect(root)
    uncompressed_bytes = sum(e["size_bytes"] for e in entries)
    rel_paths = [e["relative_path"] for e in entries]
    tarball_bytes, tarball_sha256 = build_reproducible_tarball(root, rel_paths, tarball_path)

    max_bytes = int(args.max_mb * 1024 * 1024)
    if tarball_bytes > max_bytes:
        print(
            f"ERROR: {tarball_path.name} is {tarball_bytes / (1024 ** 2):.2f} MiB, "
            f"exceeding ceiling {args.max_mb:.1f} MiB.",
            file=sys.stderr,
        )
        return 1

    role_counts = dict(sorted(Counter(e["role"] for e in entries).items()))
    categories_covered = sorted({e["category_num"] for e in entries})
    manifest: dict[str, Any] = {
        "schema_version": "1.0",
        "pack_id": PACK_ID,
        "version": PACK_VERSION,
        "preset": "starter",
        "tarball_filename": TARBALL_FILENAME,
        "download_url": args.download_url,
        "tarball_bytes": tarball_bytes,
        "tarball_sha256": tarball_sha256,
        "uncompressed_bytes": uncompressed_bytes,
        "file_count": len(entries),
        "tree_sha256": compute_tree_sha256(entries),
        "categories_covered": categories_covered,
        "role_counts": role_counts,
        "demo_commands": DEMO_COMMANDS,
        "files": entries,
    }

    manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    manifest_bytes = len(manifest_text.encode("utf-8"))
    if manifest_bytes >= MAX_MANIFEST_BYTES:
        print(
            f"ERROR: starter_pack_manifest.json is {manifest_bytes} bytes (>= {MAX_MANIFEST_BYTES}).",
            file=sys.stderr,
        )
        return 1
    manifest_path.write_text(manifest_text, encoding="utf-8")

    summary = {
        "ok": True,
        "pack_id": PACK_ID,
        "tarball_path": str(tarball_path),
        "tarball_bytes": tarball_bytes,
        "tarball_mib": round(tarball_bytes / (1024 ** 2), 2),
        "uncompressed_mib": round(uncompressed_bytes / (1024 ** 2), 2),
        "tarball_sha256": tarball_sha256,
        "tree_sha256": manifest["tree_sha256"],
        "file_count": len(entries),
        "categories_covered": categories_covered,
        "manifest_path": str(manifest_path),
        "manifest_bytes": manifest_bytes,
        "download_url": args.download_url,
    }
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(
            f"[OK] Built {tarball_path.name}: {summary['tarball_mib']} MiB "
            f"({len(entries)} files, {summary['uncompressed_mib']} MiB raw) "
            f"sha256={tarball_sha256[:16]}... | manifest={manifest_bytes} B"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
