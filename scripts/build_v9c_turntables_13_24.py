#!/usr/bin/env python3
"""Build Wave A Part 3: 12 more seamless 360-degree looping 3D turntable render videos
(turn_13..turn_24.mp4 + 4 VP9 yuva420p Alpha .webm companions) in 13_3d_turntables_3D模型动态旋转视频/
from signature models model_34, 35, 36, 38, 39, 40, 42, 44, 45, 47, 48, 52.

Reuses the proven BT.709 H.264 / VP9 Alpha pipeline pattern without modifying earlier scripts or files.
"""

from __future__ import annotations

import concurrent.futures
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_v6_3d_and_overlays_pack3 import (
    build_model_34_ancient_bronze_mirror,
    build_model_35_bamboo_scroll,
    build_model_36_jade_lotus_pedestal,
    build_model_38_orbital_ring_station,
    build_model_39_glass_display_dome,
    build_model_40_play_button_3d,
    build_model_42_neon_lightning_3d,
    build_model_44_vintage_typewriter,
)
from build_v7_3d_turntables_and_pack4 import (
    FFMPEG_BIN,
    FFPROBE_BIN,
    TURN_DIR,
    build_model_45_jade_token,
    build_model_47_glazed_pagoda,
    build_model_48_cyber_energy_core,
    build_model_52_faceted_ruby_gem,
    ffprobe_json,
)

TURNTABLE_PACK2: list[tuple[str, str, float, bool]] = [
    ("turn_13_古风鎏金八卦铜镜360旋转_1080x1080", "model_34", 0.18, True),
    ("turn_14_古典竹简书卷360旋转_1080x1080", "model_35", 0.20, False),
    ("turn_15_玉石莲花底座360旋转_1080x1080", "model_36", 0.36, True),
    ("turn_16_太空环形空间站360旋转_1080x1080", "model_38", 0.38, False),
    ("turn_17_极简透明玻璃展示罩360旋转_1080x1080", "model_39", 0.22, False),
    ("turn_18_立体金属播放键360旋转_1080x1080", "model_40", 0.16, True),
    ("turn_19_霓虹立体闪电360旋转_1080x1080", "model_42", 0.16, True),
    ("turn_20_复古胶片打字机360旋转_1080x1080", "model_44", 0.28, False),
    ("turn_21_国风雕花玉佩令牌360旋转_1080x1080", "model_45", 0.16, False),
    ("turn_22_中式琉璃宝塔360旋转_1080x1080", "model_47", 0.20, False),
    ("turn_23_赛博全息能量核心360旋转_1080x1080", "model_48", 0.22, False),
    ("turn_24_璀璨切面红宝石360旋转_1080x1080", "model_52", 0.26, False),
]


def _get_mesh_pack2(key: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    builders = {
        "model_34": build_model_34_ancient_bronze_mirror,
        "model_35": build_model_35_bamboo_scroll,
        "model_36": build_model_36_jade_lotus_pedestal,
        "model_38": build_model_38_orbital_ring_station,
        "model_39": build_model_39_glass_display_dome,
        "model_40": build_model_40_play_button_3d,
        "model_42": build_model_42_neon_lightning_3d,
        "model_44": build_model_44_vintage_typewriter,
        "model_45": build_model_45_jade_token,
        "model_47": build_model_47_glazed_pagoda,
        "model_48": build_model_48_cyber_energy_core,
        "model_52": build_model_52_faceted_ruby_gem,
    }
    mb, *_ = builders[key]()
    return mb.build()


def render_one_pack2(spec: tuple[str, str, float, bool]) -> str:
    stem, mkey, pitch, make_webm = spec
    size = 1080
    fps = 30
    n_frames = 120

    pos, nrm, col, idx = _get_mesh_pack2(mkey)
    c_mid = (pos.min(axis=0) + pos.max(axis=0)) * 0.5
    span = float(np.max(pos.max(axis=0) - pos.min(axis=0)))
    scale = 2.05 / max(span, 1e-5)
    p0 = ((pos - c_mid) * scale).astype(np.float32)

    tris = idx.reshape(-1, 3)
    tri_base_col = ((col[tris[:, 0]] + col[tris[:, 1]] + col[tris[:, 2]]) / 3.0).astype(np.float32)
    tri_nrm0 = ((nrm[tris[:, 0]] + nrm[tris[:, 1]] + nrm[tris[:, 2]]) / 3.0).astype(np.float32)
    nl = np.linalg.norm(tri_nrm0, axis=1, keepdims=True)
    tri_nrm0 = np.where(nl > 1e-6, tri_nrm0 / np.maximum(nl, 1e-6), np.array([[0.0, 1.0, 0.0]], dtype=np.float32))

    l1 = np.array([0.52, 0.72, 0.46], dtype=np.float32)
    l1 /= np.linalg.norm(l1)
    l2 = np.array([-0.68, 0.30, 0.67], dtype=np.float32)
    l2 /= np.linalg.norm(l2)
    hv = l1 + np.array([0.0, 0.0, 1.0], dtype=np.float32)
    hv /= np.linalg.norm(hv)
    spec_rgb = np.array([1.0, 0.96, 0.90], dtype=np.float32)

    cp, sp = math.cos(pitch), math.sin(pitch)
    mx = np.array([[1.0, 0.0, 0.0], [0.0, cp, -sp], [0.0, sp, cp]], dtype=np.float32)

    mp4_path = TURN_DIR / f"{stem}.mp4"
    mp4_proc = subprocess.Popen(
        [
            FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size}x{size}", "-r", str(fps), "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-movflags", "+faststart", str(mp4_path),
        ],
        stdin=subprocess.PIPE,
    )

    webm_proc = None
    webm_path = TURN_DIR / f"{stem}_透明通道.webm"
    if make_webm:
        webm_proc = subprocess.Popen(
            [
                FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
                "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{size}x{size}", "-r", str(fps), "-i", "-",
                "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24",
                "-auto-alt-ref", "0", "-deadline", "good", "-cpu-used", "4", str(webm_path),
            ],
            stdin=subprocess.PIPE,
        )

    cam_z, fov, half_s = 4.25, 820.0, size * 0.5
    t0, t1, t2 = tris[:, 0].tolist(), tris[:, 1].tolist(), tris[:, 2].tolist()

    for f in range(n_frames):
        yaw = 2.0 * math.pi * f / n_frames
        cy_a, sy_a = math.cos(yaw), math.sin(yaw)
        my = np.array([[cy_a, 0.0, sy_a], [0.0, 1.0, 0.0], [-sy_a, 0.0, cy_a]], dtype=np.float32)
        rmat = mx @ my
        pr = p0 @ rmat.T
        tnr = tri_nrm0 @ rmat.T

        inv_z = fov / np.maximum(cam_z - pr[:, 2], 0.5)
        px_l = (half_s + pr[:, 0] * inv_z).tolist()
        py_l = (half_s - pr[:, 1] * inv_z).tolist()

        nd1 = np.abs(tnr @ l1)
        nd2 = np.maximum(0.0, tnr @ l2)
        spec_v = (np.maximum(0.0, np.abs(tnr @ hv)) ** 20) * 0.40
        lit = tri_base_col * (0.26 + 0.68 * nd1[:, None] + 0.24 * nd2[:, None]) + spec_v[:, None] * spec_rgb[None, :]
        rgb_u8 = np.clip(lit * 255.0, 0.0, 255.0).astype(np.uint8)
        r_l, g_l, b_l = rgb_u8[:, 0].tolist(), rgb_u8[:, 1].tolist(), rgb_u8[:, 2].tolist()

        order = np.argsort(pr[tris, 2].mean(axis=1)).tolist()
        if make_webm:
            frame = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            poly = ImageDraw.Draw(frame).polygon
            for ti in order:
                i0, i1, i2 = t0[ti], t1[ti], t2[ti]
                poly(((px_l[i0], py_l[i0]), (px_l[i1], py_l[i1]), (px_l[i2], py_l[i2])), fill=(r_l[ti], g_l[ti], b_l[ti], 255))
            webm_proc.stdin.write(frame.tobytes())
            black_bg = Image.new("RGB", (size, size), (0, 0, 0))
            black_bg.paste(frame, mask=frame.split()[3])
            mp4_proc.stdin.write(black_bg.tobytes())
        else:
            frame = Image.new("RGB", (size, size), (0, 0, 0))
            poly = ImageDraw.Draw(frame).polygon
            for ti in order:
                i0, i1, i2 = t0[ti], t1[ti], t2[ti]
                poly(((px_l[i0], py_l[i0]), (px_l[i1], py_l[i1]), (px_l[i2], py_l[i2])), fill=(r_l[ti], g_l[ti], b_l[ti]))
            mp4_proc.stdin.write(frame.tobytes())

    mp4_proc.stdin.close()
    assert mp4_proc.wait() == 0, f"FFmpeg MP4 failed: {stem}"
    msg = f"[OK TURN] {mp4_path.name} ({mp4_path.stat().st_size // 1024} KB)"
    if webm_proc is not None:
        webm_proc.stdin.close()
        assert webm_proc.wait() == 0, f"FFmpeg WebM failed: {stem}"
        msg += f" + {webm_path.name} ({webm_path.stat().st_size // 1024} KB)"
    return msg


def verify_pack2() -> None:
    for stem, _mkey, _pitch, has_webm in TURNTABLE_PACK2:
        mp4 = TURN_DIR / f"{stem}.mp4"
        info = ffprobe_json(mp4)
        vs = [s for s in info["streams"] if s.get("codec_type") == "video"]
        assert vs and vs[0]["codec_name"] == "h264" and vs[0]["pix_fmt"] == "yuv420p" and vs[0]["width"] == 1080 and vs[0]["height"] == 1080
        dur = float(info["format"]["duration"])
        assert 3.8 <= dur <= 4.2, f"Bad dur {mp4.name}: {dur}"
        if has_webm:
            wm = TURN_DIR / f"{stem}_透明通道.webm"
            dec = subprocess.run(
                [FFPROBE_BIN, "-v", "error", "-c:v", "libvpx-vp9", "-print_format", "json", "-show_streams", str(wm)],
                capture_output=True, text=True, check=True,
            )
            wvs = [s for s in json.loads(dec.stdout)["streams"] if s.get("codec_type") == "video"]
            assert wvs and wvs[0]["pix_fmt"] == "yuva420p", f"Missing alpha on {wm.name}"
    total_mp4 = len(list(TURN_DIR.glob("turn_*.mp4")))
    total_webm = len(list(TURN_DIR.glob("turn_*.webm")))
    print(f"[VERIFIED] Pack 2 turntables OK! Totals in {TURN_DIR.name}: {total_mp4} MP4s + {total_webm} VP9 Alpha WebMs")


def main() -> None:
    TURN_DIR.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as ex:
        for res in ex.map(render_one_pack2, TURNTABLE_PACK2):
            print(res)
    verify_pack2()


if __name__ == "__main__":
    main()
