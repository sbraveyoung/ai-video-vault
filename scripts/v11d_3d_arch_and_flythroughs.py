#!/usr/bin/env python3
"""Build Deliverable 4:
1) 16 new modular 3D architectural & stage set pieces (model_57..model_72 -> 72 total in 05_3d_models_3D模型/)
   each with valid glTF 2.0 .glb + .obj + .mtl + 1024x1024 _preview.png.
2) 12 new seamless 360-degree looping 3D turntable / architectural camera fly-through videos
   (turn_25..turn_36.mp4 + 4 VP9 yuva420p Alpha .webm -> 36 total in 13_3d_turntables_3D模型动态旋转视频/).
Never touches model_01..56 or turn_01..24. Strictly ZERO humans, faces, or animals.
"""

from __future__ import annotations

import concurrent.futures
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_3d_models import export_glb, export_obj_mtl
from build_v5_3d_and_overlays_pack2 import render_preview_1024
from v11_common import (
    DIR_MODELS,
    DIR_TURNS,
    FFMPEG,
    verify_glb_bundle,
    verify_mp4,
    verify_webm_alpha,
)
from v11d_3d_arch_models_a import (
    build_model_57_moon_gate,
    build_model_58_classical_arch_corridor,
    build_model_59_spiral_staircase,
    build_model_60_scifi_glowing_tunnel,
    build_model_61_broadcast_anchor_desk,
    build_model_62_roman_colonnade,
    build_model_63_ornate_treasure_chest,
    build_model_64_floating_stone_steps,
)
from v11d_3d_arch_models_b import (
    build_model_65_crystal_throne_pedestal,
    build_model_66_holo_command_table,
    build_model_67_vintage_street_lamp,
    build_model_68_arched_wooden_bridge,
    build_model_69_concert_spotlight_truss,
    build_model_70_retro_crt_tv,
    build_model_71_minimalist_bookshelf,
    build_model_72_zen_stone_lantern,
)

MODEL_SPECS: list[tuple[str, str, tuple[int, int, int], tuple[int, int, int]]] = [
    ("model_57_中式园林月洞门建筑_MoonGateArch", "m57", (14, 22, 30), (34, 46, 56)),
    ("model_58_古典拱廊长廊置景_ClassicalArchCorridor", "m58", (18, 16, 22), (42, 36, 46)),
    ("model_59_优雅螺旋楼梯建筑_SpiralStaircase", "m59", (16, 18, 28), (38, 36, 52)),
    ("model_60_科幻发光能量隧道_SciFiGlowingTunnel", "m60", (6, 10, 22), (16, 26, 54)),
    ("model_61_现代演播室新闻主播台_BroadcastAnchorDesk", "m61", (8, 14, 26), (20, 34, 58)),
    ("model_62_罗马大理石柱廊建筑_RomanMarbleColonnade", "m62", (16, 20, 32), (38, 44, 62)),
    ("model_63_华丽开启宝箱道具_OrnateTreasureChest", "m63", (20, 14, 18), (48, 32, 34)),
    ("model_64_仙侠悬浮石阶步道_FloatingStoneSteps", "m64", (8, 22, 26), (20, 48, 56)),
    ("model_65_水晶王座荣耀基座_CrystalThronePedestal", "m65", (14, 10, 28), (36, 22, 62)),
    ("model_66_科幻全息战术指挥台_HolographicCommandTable", "m66", (6, 14, 26), (14, 34, 58)),
    ("model_67_复古欧式铸铁街灯_VintageIronStreetLamp", "m67", (12, 14, 24), (32, 30, 44)),
    ("model_68_中式拱形园林木桥_ArchedWoodenBridge", "m68", (14, 20, 24), (34, 46, 50)),
    ("model_69_舞台演唱会聚光灯桁架_ConcertSpotlightTruss", "m69", (8, 10, 20), (24, 22, 46)),
    ("model_70_复古CRT显像管电视机_RetroCRTTelevision", "m70", (18, 16, 22), (44, 36, 42)),
    ("model_71_极简现代书架背景墙_MinimalistBookshelfWall", "m71", (16, 18, 24), (38, 40, 48)),
    ("model_72_日式枯山水石灯笼_ZenStoneLantern", "m72", (12, 18, 20), (30, 40, 42)),
]

# 12 seamless 360-degree looping architectural turntables & camera fly-throughs (turn_25..turn_36) + 4 VP9 Alpha WebMs
# (stem, mkey, pitch, make_webm, cam_mode) where cam_mode in {'orbit', 'dolly_orbit', 'tunnel_fly'}
TURN_SPECS: list[tuple[str, str, float, bool, str]] = [
    ("turn_25_中式月洞门360旋转_1080x1080", "m57", 0.16, True, "orbit"),
    ("turn_26_古典拱廊建筑漫游_1080x1080", "m58", 0.18, False, "dolly_orbit"),
    ("turn_27_优雅螺旋楼梯360旋转_1080x1080", "m59", 0.24, True, "orbit"),
    ("turn_28_科幻能量隧道穿梭漫游_1080x1080", "m60", 0.12, False, "tunnel_fly"),
    ("turn_29_现代新闻主播台360旋转_1080x1080", "m61", 0.24, False, "orbit"),
    ("turn_30_罗马大理石柱廊360旋转_1080x1080", "m62", 0.18, False, "dolly_orbit"),
    ("turn_31_华丽开启宝箱360旋转_1080x1080", "m63", 0.26, True, "orbit"),
    ("turn_32_仙侠悬浮石阶360旋转_1080x1080", "m64", 0.22, False, "orbit"),
    ("turn_33_水晶王座基座360旋转_1080x1080", "m65", 0.20, True, "orbit"),
    ("turn_34_全息战术指挥台360旋转_1080x1080", "m66", 0.28, False, "orbit"),
    ("turn_35_复古铸铁街灯360旋转_1080x1080", "m67", 0.16, False, "orbit"),
    ("turn_36_中式园林拱桥360旋转_1080x1080", "m68", 0.22, False, "dolly_orbit"),
]


def _build_by_key(key: str):
    builders = {
        "m57": build_model_57_moon_gate,
        "m58": build_model_58_classical_arch_corridor,
        "m59": build_model_59_spiral_staircase,
        "m60": build_model_60_scifi_glowing_tunnel,
        "m61": build_model_61_broadcast_anchor_desk,
        "m62": build_model_62_roman_colonnade,
        "m63": build_model_63_ornate_treasure_chest,
        "m64": build_model_64_floating_stone_steps,
        "m65": build_model_65_crystal_throne_pedestal,
        "m66": build_model_66_holo_command_table,
        "m67": build_model_67_vintage_street_lamp,
        "m68": build_model_68_arched_wooden_bridge,
        "m69": build_model_69_concert_spotlight_truss,
        "m70": build_model_70_retro_crt_tv,
        "m71": build_model_71_minimalist_bookshelf,
        "m72": build_model_72_zen_stone_lantern,
    }
    return builders[key]()


def export_one_model(spec: tuple[str, str, tuple[int, int, int], tuple[int, int, int]]) -> str:
    stem, key, bg_top, bg_bot = spec
    mb, metallic, rough, cam_rot = _build_by_key(key)
    pos, nrm, col, idx = mb.build()
    export_glb(DIR_MODELS / f"{stem}.glb", pos, nrm, col, idx, metallic=metallic, roughness=rough, name=stem)
    export_obj_mtl(DIR_MODELS / f"{stem}.obj", DIR_MODELS / f"{stem}.mtl", pos, nrm, col, idx, stem)
    render_preview_1024(DIR_MODELS / f"{stem}_preview.png", pos, nrm, col, idx, bg_top=bg_top, bg_bot=bg_bot, cam_rot=cam_rot)
    glb_kb = (DIR_MODELS / f"{stem}.glb").stat().st_size // 1024
    return f"[OK 3D] {stem} ({len(idx) // 3} tris, {glb_kb} KB GLB)"


def render_one_turn(spec: tuple[str, str, float, bool, str]) -> str:
    stem, key, pitch, make_webm, cam_mode = spec
    size = 1080
    fps = 30
    n_frames = 120

    mb, *_ = _build_by_key(key)
    pos, nrm, col, idx = mb.build()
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

    mp4_path = DIR_TURNS / f"{stem}.mp4"
    mp4_proc = subprocess.Popen(
        [
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size}x{size}", "-r", str(fps), "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-movflags", "+faststart", str(mp4_path),
        ],
        stdin=subprocess.PIPE,
    )

    webm_proc = None
    webm_path = DIR_TURNS / f"{stem}_透明通道.webm"
    if make_webm:
        webm_proc = subprocess.Popen(
            [
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{size}x{size}", "-r", str(fps), "-i", "-",
                "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24",
                "-auto-alt-ref", "0", "-deadline", "good", "-cpu-used", "4", str(webm_path),
            ],
            stdin=subprocess.PIPE,
        )

    fov, half_s = 820.0, size * 0.5
    t0, t1, t2 = tris[:, 0].tolist(), tris[:, 1].tolist(), tris[:, 2].tolist()

    for f in range(n_frames):
        ph = 2.0 * math.pi * f / n_frames
        if cam_mode == "tunnel_fly":
            # Dynamic seamless orbital fly-through swoop inspecting tunnel portal + full 360 reveal
            yaw = ph
            cur_pitch = pitch + 0.14 * math.sin(ph * 2.0)
            cam_z = 3.95 - 0.65 * math.cos(ph * 2.0)
        elif cam_mode == "dolly_orbit":
            yaw = ph
            cur_pitch = pitch + 0.08 * math.sin(ph)
            cam_z = 4.15 - 0.42 * math.sin(ph * 2.0)
        else:
            yaw = ph
            cur_pitch = pitch
            cam_z = 4.25

        cp, sp = math.cos(cur_pitch), math.sin(cur_pitch)
        mx = np.array([[1.0, 0.0, 0.0], [0.0, cp, -sp], [0.0, sp, cp]], dtype=np.float32)
        cy_a, sy_a = math.cos(yaw), math.sin(yaw)
        my = np.array([[cy_a, 0.0, sy_a], [0.0, 1.0, 0.0], [-sy_a, 0.0, cy_a]], dtype=np.float32)
        rmat = mx @ my
        pr = p0 @ rmat.T
        tnr = tri_nrm0 @ rmat.T

        inv_z = fov / np.maximum(cam_z - pr[:, 2], 0.55)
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
            assert webm_proc is not None and webm_proc.stdin is not None
            webm_proc.stdin.write(frame.tobytes())
            bg = Image.new("RGB", (size, size), (0, 0, 0))
            bg.paste(frame, mask=frame.split()[3])
            assert mp4_proc.stdin is not None
            mp4_proc.stdin.write(bg.tobytes())
        else:
            frame = Image.new("RGB", (size, size), (0, 0, 0))
            poly = ImageDraw.Draw(frame).polygon
            for ti in order:
                i0, i1, i2 = t0[ti], t1[ti], t2[ti]
                poly(((px_l[i0], py_l[i0]), (px_l[i1], py_l[i1]), (px_l[i2], py_l[i2])), fill=(r_l[ti], g_l[ti], b_l[ti]))
            assert mp4_proc.stdin is not None
            mp4_proc.stdin.write(frame.tobytes())

    assert mp4_proc.stdin is not None
    mp4_proc.stdin.close()
    assert mp4_proc.wait() == 0, f"FFmpeg MP4 failed: {stem}"
    msg = f"[OK TURN] {mp4_path.name} ({mp4_path.stat().st_size // 1024} KB)"
    if webm_proc is not None:
        assert webm_proc.stdin is not None
        webm_proc.stdin.close()
        assert webm_proc.wait() == 0, f"FFmpeg WebM failed: {stem}"
        msg += f" + {webm_path.name} ({webm_path.stat().st_size // 1024} KB)"
    return msg


def verify_all() -> None:
    errs: list[str] = []
    assert len(MODEL_SPECS) == 16 and len(TURN_SPECS) == 12
    assert sum(1 for s in TURN_SPECS if s[3]) == 4
    for stem, *_ in MODEL_SPECS:
        errs += verify_glb_bundle(DIR_MODELS, stem)
    for stem, _key, _pitch, has_webm, _mode in TURN_SPECS:
        mp4 = DIR_TURNS / f"{stem}.mp4"
        errs += verify_mp4(mp4, exp_wh=(1080, 1080), exp_fps=30, dur_range=(3.85, 4.15))
        if has_webm:
            errs += verify_webm_alpha(DIR_TURNS / f"{stem}_透明通道.webm", exp_wh=(1080, 1080))
    if errs:
        raise RuntimeError("3D Arch & Flythrough verification failed:\n  " + "\n  ".join(errs))
    tot_glb = len(list(DIR_MODELS.glob("model_*.glb")))
    tot_mp4 = len(list(DIR_TURNS.glob("turn_*.mp4")))
    tot_wm = len(list(DIR_TURNS.glob("turn_*.webm")))
    print(f"[VERIFIED 3D+TURN] 16 new GLBs+OBJ+MTL+1024px previews (total in 05_: {tot_glb} GLBs) + 12 new MP4s + 4 VP9 Alpha WebMs (total in 13_: {tot_mp4} MP4s + {tot_wm} WebMs) OK!")


def main() -> None:
    t0 = time.time()
    DIR_MODELS.mkdir(parents=True, exist_ok=True)
    DIR_TURNS.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as ex:
        for msg in ex.map(export_one_model, MODEL_SPECS):
            print(msg, flush=True)
        for msg in ex.map(render_one_turn, TURN_SPECS):
            print(msg, flush=True)
    verify_all()
    print(f"[DONE 3D+TURN] Elapsed: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
