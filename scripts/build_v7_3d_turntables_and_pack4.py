#!/usr/bin/env python3
"""Build V7 Round 5:
1) 12 new procedural glTF 2.0 3D models (model_45..model_56 with 1024x1024 previews)
2) 16 new crisp RGBA transparent PNG overlays & stickers (ui_65..ui_80)
3) 12 seamless 360-degree looping 3D turntable videos (turn_01..turn_12.mp4 + 4 VP9 yuva420p Alpha .webm)
   in 13_3d_turntables_3D模型动态旋转视频/

Does NOT modify any existing scripts or overwrite model_01..44 / ui_01..64.
Strictly ZERO human figures.
"""

from __future__ import annotations

import concurrent.futures
import json
import math
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_3d_models import (
    MeshBuilder,
    export_glb,
    export_obj_mtl,
    transform_points,
)
from build_v5_3d_and_overlays_pack2 import (
    add_arc_torus,
    add_cone,
    add_lathe,
    add_sphere,
    build_model_23_holo_globe,
    build_model_24_bronze_incense_burner,
    build_model_25_festive_red_lantern,
    build_model_26_cyber_portal_ring,
    build_model_27_cinema_clapperboard,
    build_model_28_marble_cylinder_podium,
    build_model_30_crystal_cluster,
    build_model_32_golden_trophy_base,
    render_preview_1024,
)
from build_v6_3d_and_overlays_pack3 import (
    build_model_33_xianxia_flying_sword,
    build_model_37_scifi_recon_drone,
    build_model_41_golden_crown_3d,
    build_model_43_minimalist_hourglass,
)
from build_overlays_and_luts import (
    FONT_HEITI,
    apply_rounded_mask,
    draw_centered_text,
    draw_star,
    load_font,
    make_gradient_rect,
)

FFMPEG_BIN = "/opt/homebrew/bin/ffmpeg"
FFPROBE_BIN = "/opt/homebrew/bin/ffprobe"

MODEL_DIR = ROOT / "05_3d_models_3D模型"
OVERLAY_DIR = ROOT / "01_images_图片素材" / "overlays_UI贴纸与字幕条_透明PNG"
TURN_DIR = ROOT / "13_3d_turntables_3D模型动态旋转视频"


# ==================== 1. 12 NEW PROCEDURAL 3D MODELS (model_45..model_56) ====================


def build_model_45_jade_token() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Carved celadon-jade royal token pendant with gilded cloud bezel & crimson silk tassel."""
    mb = MeshBuilder()
    jade = (0.38, 0.84, 0.72)
    jade_light = (0.64, 0.94, 0.84)
    gold = (0.94, 0.76, 0.28)
    crimson = (0.82, 0.14, 0.18)

    # Ornate chamfered imperial tablet silhouette (convex octagon-oval)
    plaque = [
        (-0.46, -0.58), (-0.28, -0.74), (0.28, -0.74), (0.46, -0.58),
        (0.46, 0.58), (0.28, 0.74), (-0.28, 0.74), (-0.46, 0.58),
    ]
    inner = [(x * 0.84, y * 0.85) for x, y in plaque]
    mb.add_extruded_polygon(plaque, depth=0.14, color=gold, center=(0.0, 0.14, -0.02))
    mb.add_extruded_polygon(inner, depth=0.06, color=jade, center=(0.0, 0.14, 0.08))
    mb.add_extruded_polygon(inner, depth=0.06, color=jade, center=(0.0, 0.14, -0.12))

    # Carved geometric relief medallion ring & lotus diamond in center front (+Z)
    mb.add_torus((0.0, 0.14, 0.12), major_r=0.24, minor_r=0.022, color=jade_light, u_segs=32, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_crystal_prism((0.0, 0.14, 0.12), radius=0.11, body_h=0.02, tip_h=0.05, color=gold, sides=4, rot_xyz=(math.pi / 2, 0.0, 0.0))
    # Corner gilded cloud scroll bosses
    for sx in (-0.30, 0.30):
        for sy in (-0.36, 0.64):
            add_sphere(mb, (sx, sy, 0.11), 0.042, gold, u_segs=12, v_segs=8)

    # Top gilded suspension ring + red braided cord
    mb.add_torus((0.0, 0.96, 0.0), major_r=0.11, minor_r=0.024, color=gold, u_segs=28, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_cylinder((0.0, 1.16, 0.0), 0.022, 0.022, 0.24, crimson, segs=12)

    # Bottom Chinese diamond knot + jade bead + flowing crimson tassel
    mb.add_crystal_prism((0.0, -0.72, 0.0), radius=0.09, body_h=0.02, tip_h=0.09, color=crimson, sides=4)
    add_sphere(mb, (0.0, -0.86, 0.0), 0.056, jade_light, u_segs=14, v_segs=8)
    mb.add_cylinder((0.0, -1.08, 0.0), 0.09, 0.036, 0.36, crimson, segs=18)

    return mb, 0.44, 0.24, (0.16, 0.34, -0.05)


def build_model_46_folding_fan_3d() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Opened classical Chinese folding fan with 15 mahogany ribs, gold-paper leaf & tassel."""
    mb = MeshBuilder()
    mahogany = (0.34, 0.14, 0.09)
    gold = (0.94, 0.78, 0.34)
    xuan = (0.94, 0.89, 0.76)
    jade_wash = (0.34, 0.68, 0.64)
    crimson = (0.82, 0.16, 0.18)

    pivot_y = -0.58
    n_ribs = 15
    ang_span = math.radians(136.0)
    angs = np.linspace(-ang_span * 0.5, ang_span * 0.5, n_ribs)

    # Pivot brass rivet pin at bottom
    mb.add_cylinder((0.0, pivot_y, 0.0), 0.055, 0.055, 0.14, gold, segs=18, rot_xyz=(math.pi / 2, 0.0, 0.0))

    # 15 radial mahogany ribs fanning out cleanly + pleated paper fan leaf segments between ribs
    for k, a in enumerate(angs):
        sa, ca = math.sin(a), math.cos(a)
        rib_len = 1.24 if k in (0, n_ribs - 1) else 1.18
        rib_w = 0.052 if k in (0, n_ribs - 1) else 0.026
        rib_t = 0.032 if k in (0, n_ribs - 1) else 0.016
        mx = sa * (rib_len * 0.5)
        my = pivot_y + ca * (rib_len * 0.5)
        # Slight alternating Z pleat depth for authentic folding fan geometry
        pz = 0.026 if k % 2 == 0 else -0.026
        if k in (0, n_ribs - 1):
            pz = 0.036
        mb.add_box((mx, my, pz), (rib_w, rib_len, rib_t), mahogany, rot_xyz=(0.0, 0.0, -a))

        # Pleated Xuan-paper & ink-jade landscape wash fan panel quad between rib k and k+1
        if k < n_ribs - 1:
            a2 = angs[k + 1]
            sa2, ca2 = math.sin(a2), math.cos(a2)
            pz2 = 0.026 if (k + 1) % 2 == 0 else -0.026
            r_in, r_mid, r_out = 0.56, 0.88, 1.22
            # Lower warm Xuan paper band
            v_lo = np.array([
                [r_in * sa, pivot_y + r_in * ca, pz],
                [r_mid * sa, pivot_y + r_mid * ca, pz],
                [r_mid * sa2, pivot_y + r_mid * ca2, pz2],
                [r_in * sa2, pivot_y + r_in * ca2, pz2],
            ], dtype=np.float32)
            mb.add_mesh(v_lo, np.array([[0, 1, 2], [0, 2, 3]], dtype=np.uint32), xuan, smooth=False)
            # Upper artistic blue-green ink landscape wash band
            v_hi = np.array([
                [r_mid * sa, pivot_y + r_mid * ca, pz],
                [r_out * sa, pivot_y + r_out * ca, pz],
                [r_out * sa2, pivot_y + r_out * ca2, pz2],
                [r_mid * sa2, pivot_y + r_mid * ca2, pz2],
            ], dtype=np.float32)
            col_top = jade_wash if (k % 3 != 0) else (0.24, 0.54, 0.54)
            mb.add_mesh(v_hi, np.array([[0, 1, 2], [0, 2, 3]], dtype=np.uint32), col_top, smooth=False)

    # Hanging jade pearl & crimson silk tassel from bottom pivot pin
    add_sphere(mb, (0.0, pivot_y - 0.14, 0.0), 0.048, jade_wash, u_segs=12, v_segs=8)
    mb.add_cylinder((0.0, pivot_y - 0.34, 0.0), 0.065, 0.025, 0.30, crimson, segs=16)

    return mb, 0.28, 0.48, (0.16, 0.30, -0.04)


def build_model_47_glazed_pagoda() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Five-story classical Chinese glazed-jade-and-gold hexagonal pagoda miniature."""
    mb = MeshBuilder()
    marble = (0.86, 0.85, 0.82)
    vermilion = (0.68, 0.14, 0.14)
    jade_roof = (0.14, 0.42, 0.44)
    gold = (0.95, 0.77, 0.28)

    # Stepped hexagonal marble plinth base
    mb.add_cylinder((0.0, -0.96, 0.0), 0.92, 0.86, 0.14, marble, segs=6, smooth=False)
    mb.add_cylinder((0.0, -0.84, 0.0), 0.78, 0.74, 0.10, (0.74, 0.73, 0.70), segs=6, smooth=False)

    # 5 tapering pagoda stories with vermilion walls, golden balcony rails & glazed hexagonal roofs
    y_cur = -0.78
    for tier in range(5):
        scale = 1.0 - tier * 0.14
        wall_r = 0.52 * scale
        wall_h = 0.24 * (0.96 ** tier)
        roof_r_bot = 0.78 * scale
        roof_r_top = 0.46 * scale
        roof_h = 0.14 * (0.94 ** tier)

        # Red timber story drum + subtle golden eaves cornice collar
        mb.add_cylinder((0.0, y_cur + wall_h * 0.5, 0.0), wall_r, wall_r * 0.97, wall_h, vermilion, segs=6, smooth=False)
        mb.add_cylinder((0.0, y_cur + 0.03, 0.0), wall_r * 1.08, wall_r * 1.08, 0.035, gold, segs=6, smooth=False)
        # Glazed hexagonal sweeping roof skirt
        ry = y_cur + wall_h + roof_h * 0.42
        mb.add_cylinder((0.0, ry, 0.0), roof_r_bot, roof_r_top, roof_h, jade_roof, segs=6, smooth=False)
        # 6 golden upturned roof corner tips per tier
        for k in range(6):
            ang = k * math.pi / 3.0
            tx, tz = roof_r_bot * 0.99 * math.cos(ang), roof_r_bot * 0.99 * math.sin(ang)
            mb.add_box((tx, ry - roof_h * 0.34, tz), (0.11 * scale, 0.026, 0.030), gold, rot_xyz=(0.0, -ang, 0.34))
        y_cur += wall_h + roof_h * 0.78

    # Steep crowning roof cone & towering gilded lotus spire (刹顶)
    add_cone(mb, (0.0, y_cur + 0.14, 0.0), 0.34, 0.26, jade_roof, segs=6, smooth=False)
    add_sphere(mb, (0.0, y_cur + 0.30, 0.0), 0.068, gold, u_segs=14, v_segs=10)
    add_cone(mb, (0.0, y_cur + 0.46, 0.0), 0.036, 0.24, gold, segs=12, smooth=True)

    return mb, 0.42, 0.34, (0.18, 0.48, -0.08)


def build_model_48_cyber_energy_core() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Futuristic gimbaled plasma reactor energy core suspended over a hexagonal emitter."""
    mb = MeshBuilder()
    titanium = (0.14, 0.17, 0.24)
    armor = (0.28, 0.34, 0.44)
    cyan = (0.06, 0.94, 1.00)
    magenta = (0.90, 0.24, 0.98)
    white_core = (0.76, 0.98, 1.00)

    # Heavy hexagonal emitter pedestal underneath
    mb.add_cylinder((0.0, -0.84, 0.0), 0.84, 0.74, 0.18, titanium, segs=6, smooth=False)
    mb.add_torus((0.0, -0.74, 0.0), major_r=0.72, minor_r=0.020, color=cyan, u_segs=42, v_segs=10)
    for k in range(3):
        ang = k * (2.0 * math.pi / 3.0)
        mb.add_box((0.58 * math.cos(ang), -0.62, 0.58 * math.sin(ang)), (0.14, 0.32, 0.12), armor, rot_xyz=(0.0, -ang, 0.38))

    # Central faceted glowing plasma icosa-crystal core
    cy = 0.14
    add_sphere(mb, (0.0, cy, 0.0), radius=0.28, color=white_core, u_segs=8, v_segs=5, smooth=False)
    mb.add_crystal_prism((0.0, cy, 0.0), radius=0.34, body_h=0.04, tip_h=0.36, color=cyan, sides=4)

    # Three articulated nested gyroscopic containment gimbal rings
    mb.add_torus((0.0, cy, 0.0), major_r=0.52, minor_r=0.032, color=cyan, u_segs=44, v_segs=12, rot_xyz=(0.42, 0.2, 0.25))
    mb.add_torus((0.0, cy, 0.0), major_r=0.68, minor_r=0.038, color=armor, u_segs=48, v_segs=12, rot_xyz=(-0.55, 0.35, -0.40))
    mb.add_torus((0.0, cy, 0.0), major_r=0.68, minor_r=0.016, color=magenta, u_segs=48, v_segs=8, rot_xyz=(-0.55, 0.35, -0.40))
    mb.add_torus((0.0, cy, 0.0), major_r=0.84, minor_r=0.030, color=titanium, u_segs=52, v_segs=12, rot_xyz=(1.15, -0.25, 0.65))
    # 6 glowing magnetic lock nodes perched on outer gimbal
    for k in range(6):
        ang = k * math.pi / 3.0
        add_sphere(mb, (0.84 * math.cos(ang), cy, 0.84 * math.sin(ang)), 0.06, magenta if k % 2 else cyan, u_segs=12, v_segs=8)

    return mb, 0.82, 0.18, (0.20, 0.46, -0.08)


def build_model_49_scifi_arch_podium() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Minimalist futuristic circular floating display stage framed by glowing portal arches."""
    mb = MeshBuilder()
    white = (0.90, 0.92, 0.95)
    slate = (0.18, 0.21, 0.28)
    cyan = (0.08, 0.92, 1.00)
    violet = (0.64, 0.34, 1.00)

    # Stepped circular matte-slate & alabaster futuristic showcase deck
    mb.add_cylinder((0.0, -0.78, 0.0), 1.24, 1.20, 0.14, slate, segs=52)
    mb.add_torus((0.0, -0.70, 0.0), major_r=1.20, minor_r=0.018, color=cyan, u_segs=52, v_segs=10)
    mb.add_cylinder((0.0, -0.56, 0.0), 0.78, 0.82, 0.18, white, segs=48)
    mb.add_torus((0.0, -0.47, 0.0), major_r=0.82, minor_r=0.020, color=cyan, u_segs=48, v_segs=10)

    # Twin concentric illuminated minimalist portal arches rising cleanly behind stage
    for az, ar, col_a, col_led in [(-0.46, 0.94, white, cyan), (-0.72, 1.12, slate, violet)]:
        # Vertical side arch pillars
        mb.add_box((-ar, -0.22, az), (0.14, 0.96, 0.12), col_a)
        mb.add_box((ar, -0.22, az), (0.14, 0.96, 0.12), col_a)
        # Seamless arched upper semi-torus arching cleanly UPWARD between left & right pillars
        add_arc_torus(mb, (0.0, 0.26, az), major_r=ar, minor_r=0.068, u_start=0.0, u_end=math.pi, color=col_a, u_segs=32, v_segs=12, rot_xyz=(-math.pi / 2, 0.0, 0.0))
        add_arc_torus(mb, (0.0, 0.26, az + 0.055), major_r=ar - 0.04, minor_r=0.018, u_start=0.0, u_end=math.pi, color=col_led, u_segs=32, v_segs=8, rot_xyz=(-math.pi / 2, 0.0, 0.0))

    return mb, 0.54, 0.28, (0.20, 0.40, -0.07)


def build_model_50_studio_mic_prop() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Luxury black-and-gold studio condenser broadcast microphone on circular stand."""
    mb = MeshBuilder()
    matte_black = (0.13, 0.14, 0.17)
    dark_metal = (0.22, 0.24, 0.29)
    gold = (0.94, 0.76, 0.30)
    gold_mesh = (0.86, 0.68, 0.26)
    led_green = (0.18, 0.96, 0.56)

    # Heavy circular weighted desktop microphone base + vertical chrome/black desk stand column
    mb.add_cylinder((0.0, -0.92, 0.0), 0.66, 0.60, 0.12, matte_black, segs=44)
    mb.add_torus((0.0, -0.86, 0.0), major_r=0.61, minor_r=0.018, color=gold, u_segs=44, v_segs=10)
    mb.add_cylinder((0.0, -0.62, 0.0), 0.075, 0.065, 0.48, dark_metal, segs=22)

    # U-shaped broadcast yoke bracket & spider shock-mount rings cradling the mic body
    mb.add_box((0.0, -0.36, 0.0), (0.68, 0.065, 0.08), dark_metal)
    for sx in (-0.34, 0.34):
        mb.add_box((sx, -0.06, 0.0), (0.065, 0.64, 0.08), dark_metal)
        mb.add_cylinder((sx * 1.12, 0.16, 0.0), 0.075, 0.075, 0.08, gold, segs=18, rot_xyz=(0.0, 0.0, math.pi / 2))
    mb.add_torus((0.0, -0.06, 0.0), major_r=0.29, minor_r=0.022, color=gold, u_segs=36, v_segs=10)

    # Cylindrical matte-obsidian condenser microphone body + gold trim collars + mute LED
    mb.add_cylinder((0.0, 0.14, 0.0), 0.21, 0.22, 0.72, matte_black, segs=36)
    mb.add_torus((0.0, -0.18, 0.0), major_r=0.22, minor_r=0.018, color=gold, u_segs=36, v_segs=8)
    mb.add_torus((0.0, 0.48, 0.0), major_r=0.23, minor_r=0.024, color=gold, u_segs=36, v_segs=10)
    add_sphere(mb, (0.0, 0.22, 0.22), 0.028, led_green, u_segs=10, v_segs=6)

    # Iconic domed gilded wire-mesh condenser acoustic grille head (y=0.50..1.04)
    mb.add_cylinder((0.0, 0.68, 0.0), 0.22, 0.22, 0.36, gold_mesh, segs=32)
    add_sphere(mb, (0.0, 0.86, 0.0), radius=0.22, color=gold_mesh, u_segs=28, v_segs=14)
    # Crisp horizontal acoustic grille rings + dual vertical structural gold guard bars
    for gy in (0.58, 0.68, 0.78):
        mb.add_torus((0.0, gy, 0.0), major_r=0.228, minor_r=0.010, color=gold, u_segs=32, v_segs=6)
    mb.add_torus((0.0, 0.76, 0.0), major_r=0.235, minor_r=0.016, color=matte_black, u_segs=32, v_segs=8, rot_xyz=(math.pi / 2, 0.0, 0.0))

    return mb, 0.74, 0.26, (0.16, 0.44, -0.06)


def build_model_51_minimalist_vase() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Nordic sculptural fluted ceramic vase with brushed-gold collar & minimalist branches."""
    mb = MeshBuilder()
    cream = (0.93, 0.89, 0.84)
    terracotta = (0.78, 0.48, 0.36)
    gold = (0.93, 0.76, 0.34)
    sage = (0.36, 0.56, 0.44)

    # Smooth sculpted multi-zone ceramic amphora body (lower terracotta + upper warm cream)
    lower_prof = [
        (0.38, -0.84),
        (0.56, -0.66),
        (0.66, -0.40),
        (0.64, -0.14),
    ]
    upper_prof = [
        (0.64, -0.14),
        (0.54, 0.12),
        (0.32, 0.38),
        (0.26, 0.60),
        (0.31, 0.76),
    ]
    add_lathe(mb, lower_prof, color=terracotta, segs=40, cap_top=False)
    add_lathe(mb, upper_prof, color=cream, segs=40, cap_bottom=False)

    # Architectural brushed-gold waist band & lip rim collar
    mb.add_torus((0.0, -0.14, 0.0), major_r=0.645, minor_r=0.020, color=gold, u_segs=44, v_segs=10)
    mb.add_torus((0.0, 0.76, 0.0), major_r=0.31, minor_r=0.026, color=gold, u_segs=40, v_segs=10)
    # Recessed dark interior throat opening
    mb.add_cylinder((0.0, 0.74, 0.0), 0.25, 0.25, 0.05, (0.20, 0.18, 0.17), segs=32)

    # Sculptural minimalist botanical sprigs arching cleanly from vase mouth
    for ang, tilt, h_s in [(0.3, 0.22, 0.72), (2.4, 0.28, 0.62), (4.5, 0.18, 0.80)]:
        ca, sa = math.cos(ang), math.sin(ang)
        mb.add_cylinder((0.12 * ca, 0.96, 0.12 * sa), 0.014, 0.010, h_s, (0.48, 0.36, 0.24), segs=8, rot_xyz=(-tilt * sa, 0.0, tilt * ca))
        # Minimalist circular eucalyptus-style sage leaf discs along sprig
        for u in (0.55, 0.85, 1.0):
            lx = (0.12 + u * h_s * math.sin(tilt)) * ca
            ly = 0.66 + u * h_s * math.cos(tilt)
            lz = (0.12 + u * h_s * math.sin(tilt)) * sa
            add_sphere(mb, (lx, ly, lz), 0.075, sage if u < 1.0 else gold, u_segs=12, v_segs=8, scale_xyz=(1.0, 0.45, 1.0))

    return mb, 0.24, 0.48, (0.18, 0.44, -0.07)


def build_model_52_faceted_ruby_gem() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Brilliant-cut luxury museum faceted crimson-ruby crystal suspended over gold ring stand."""
    mb = MeshBuilder()
    ruby = (0.88, 0.08, 0.22)
    ruby_bright = (1.00, 0.22, 0.36)
    ruby_deep = (0.58, 0.04, 0.14)
    gold = (0.95, 0.78, 0.30)

    # Exact classic brilliant-cut gemstone geometry (12-sided table + crown + girdle + pavilion culet)
    n = 12
    cy = 0.18
    r_table, y_table = 0.46, cy + 0.42
    r_girdle, y_g_top, y_g_bot = 0.84, cy + 0.08, cy + 0.00
    y_culet = cy - 0.74
    ang = np.linspace(0.0, 2.0 * math.pi, n, endpoint=False)
    ca, sa = np.cos(ang), np.sin(ang)

    ring_table = np.stack([r_table * ca, np.full(n, y_table), r_table * sa], axis=-1)
    ring_gtop = np.stack([r_girdle * ca, np.full(n, y_g_top), r_girdle * sa], axis=-1)
    ring_gbot = np.stack([r_girdle * ca, np.full(n, y_g_bot), r_girdle * sa], axis=-1)
    c_top = np.array([[0.0, y_table, 0.0]])
    c_bot = np.array([[0.0, y_culet, 0.0]])

    # Table flat crown facet (brightest ruby)
    v_tab = np.vstack([ring_table, c_top]).astype(np.float32)
    t_tab = np.array([[n, (k + 1) % n, k] for k in range(n)], dtype=np.uint32)
    mb.add_mesh(v_tab, t_tab, ruby_bright, smooth=False)

    # Crown bezel facets (table -> upper girdle)
    v_cr = np.vstack([ring_table, ring_gtop]).astype(np.float32)
    t_cr = []
    for k in range(n):
        kn = (k + 1) % n
        t_cr.append([k, kn, n + kn])
        t_cr.append([k, n + kn, n + k])
    mb.add_mesh(v_cr, np.array(t_cr, dtype=np.uint32), ruby, smooth=False)

    # Crisp faceted girdle belt + deep pavilion facets converging to sharp culet point
    v_pav = np.vstack([ring_gtop, ring_gbot, c_bot]).astype(np.float32)
    t_pav = []
    for k in range(n):
        kn = (k + 1) % n
        t_pav.append([k, kn, n + kn])
        t_pav.append([k, n + kn, n + k])
        t_pav.append([2 * n, n + k, n + kn])
    mb.add_mesh(v_pav, np.array(t_pav, dtype=np.uint32), ruby_deep, smooth=False)

    # Floating brushed-gold display cradle ring & delicate orbiting sparkle halo
    mb.add_torus((0.0, -0.78, 0.0), major_r=0.58, minor_r=0.028, color=gold, u_segs=44, v_segs=10)
    mb.add_torus((0.0, cy, 0.0), major_r=1.02, minor_r=0.016, color=gold, u_segs=48, v_segs=8, rot_xyz=(0.48, 0.25, 0.30))

    return mb, 0.56, 0.12, (0.28, 0.44, -0.09)


def build_model_53_gold_coins_stack() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """3D commercial growth icon: 3 ascending stacks of milled gold coins + rising emerald arrow."""
    mb = MeshBuilder()
    gold = (0.96, 0.78, 0.24)
    gold_hi = (1.00, 0.90, 0.48)
    gold_edge = (0.82, 0.62, 0.14)
    emerald = (0.14, 0.88, 0.56)
    obsidian = (0.14, 0.16, 0.22)

    # Sleek rounded display plinth plate
    mb.add_box((0.0, -0.78, 0.0), (1.84, 0.10, 0.94), obsidian)

    # 3 ascending stacks of distinct individual gold coins (3, 6, 9 coins!)
    stacks = [(-0.56, 0.10, 3), (0.0, 0.06, 6), (0.56, 0.02, 9)]
    coin_h = 0.095
    coin_gap = 0.112
    for sx, sz, n_coins in stacks:
        for i in range(n_coins):
            cy = -0.68 + i * coin_gap
            # Subtle organic horizontal micro-jitter for authentic stacked-coin realism
            jx = 0.018 * math.sin(i * 1.9 + sx * 3.0)
            jz = 0.015 * math.cos(i * 2.3 + sx * 2.0)
            mb.add_cylinder((sx + jx, cy, sz + jz), 0.24, 0.24, coin_h, gold if i % 2 == 0 else gold_edge, segs=32)
            mb.add_torus((sx + jx, cy + coin_h * 0.46, sz + jz), major_r=0.23, minor_r=0.014, color=gold_hi, u_segs=32, v_segs=6)
        # Decorative embossed geometric diamond emblem on top coin (strictly text-free)
        top_y = -0.68 + (n_coins - 1) * coin_gap + coin_h * 0.55
        mb.add_cylinder((sx, top_y, sz), 0.10, 0.10, 0.02, gold_hi, segs=4, smooth=False)

    # Rising vibrant emerald-gold 3D business growth trend arrow soaring across front (+Z=0.34)
    mb.add_box((-0.14, -0.08, 0.34), (1.16, 0.11, 0.08), emerald, rot_xyz=(0.0, 0.0, 0.56))
    arrow_tip = [(0.34, 0.08), (0.76, 0.46), (0.20, 0.42)]
    mb.add_extruded_polygon(arrow_tip, depth=0.10, color=emerald, center=(0.04, 0.06, 0.34))

    return mb, 0.86, 0.20, (0.22, 0.36, -0.07)


def build_model_54_brass_compass() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Vintage open-lid brass navigator's pocket compass with tilted hinged cover & rose needle."""
    mb = MeshBuilder()
    brass = (0.90, 0.72, 0.28)
    brass_dark = (0.62, 0.46, 0.16)
    emerald_dial = (0.08, 0.24, 0.22)
    crimson = (0.90, 0.18, 0.22)
    ivory = (0.96, 0.94, 0.88)

    # Main heavy turned brass pocket-compass lower housing
    mb.add_cylinder((0.0, -0.36, 0.0), 0.74, 0.76, 0.18, brass_dark, segs=44)
    mb.add_torus((0.0, -0.24, 0.0), major_r=0.75, minor_r=0.058, color=brass, u_segs=44, v_segs=12)
    # Recessed dark antique emerald dial plate
    mb.add_cylinder((0.0, -0.25, 0.0), 0.68, 0.68, 0.03, emerald_dial, segs=44)

    # 8-point gilded brass compass rose + cardinal tick markers
    for k in range(8):
        ang = k * math.pi / 4.0
        tl = 0.12 if k % 2 == 0 else 0.07
        mb.add_box((0.57 * math.cos(ang), -0.21, 0.57 * math.sin(ang)), (tl, 0.02, 0.025), brass, rot_xyz=(0.0, -ang, 0.0))

    # Crisp elevated diamond magnetized compass needle (crimson North / ivory South)
    rot_n = 0.52
    n_v = np.array([[0.0, -0.14, 0.0], [0.52, -0.18, 0.0], [0.0, -0.18, 0.075], [0.0, -0.18, -0.075]], dtype=np.float32)
    n_t = np.array([[0, 2, 1], [0, 1, 3], [2, 3, 1]], dtype=np.uint32)
    mb.add_mesh(transform_points(n_v, (0.0, rot_n, 0.0), (0.0, 0.0, 0.0)), n_t, crimson, smooth=False)
    mb.add_mesh(transform_points(n_v, (0.0, rot_n + math.pi, 0.0), (0.0, 0.0, 0.0)), n_t, ivory, smooth=False)
    mb.add_cylinder((0.0, -0.15, 0.0), 0.07, 0.05, 0.08, brass, segs=20)

    # Hinged open brass pocket-watch cover lid swung open at rear (-Z=-0.76) up to 102 deg
    mb.add_cylinder((0.0, -0.24, -0.78), 0.055, 0.055, 0.24, brass, segs=16, rot_xyz=(0.0, 0.0, math.pi / 2))
    lid_center = (0.0, 0.44, -0.90)
    mb.add_cylinder(lid_center, 0.72, 0.68, 0.08, brass, segs=44, rot_xyz=(1.38, 0.0, 0.0))
    mb.add_torus(lid_center, major_r=0.72, minor_r=0.040, color=brass_dark, u_segs=44, v_segs=10, rot_xyz=(1.38, 0.0, 0.0))
    # Front clasp stem & hanging watch-chain bail ring (+Z front)
    mb.add_cylinder((0.0, -0.28, 0.86), 0.07, 0.06, 0.16, brass, segs=16, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_torus((0.0, -0.28, 1.04), major_r=0.14, minor_r=0.026, color=brass, u_segs=28, v_segs=10)

    return mb, 0.84, 0.22, (0.42, 0.46, -0.10)


def build_model_55_space_satellite() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Orbital communications satellite with gold-foil bus, parabolic dish & twin solar wings."""
    mb = MeshBuilder()
    gold_foil = (0.94, 0.76, 0.24)
    hull = (0.86, 0.89, 0.94)
    titanium = (0.28, 0.32, 0.40)
    solar_blue = (0.10, 0.34, 0.76)
    cyan = (0.10, 0.90, 1.00)

    # Central octagonal gold-foil thermal-blanketed spacecraft bus
    mb.add_cylinder((0.0, 0.0, 0.0), 0.42, 0.42, 0.66, gold_foil, segs=8, smooth=False)
    mb.add_cylinder((0.0, 0.38, 0.0), 0.36, 0.30, 0.12, titanium, segs=8, smooth=False)
    mb.add_cylinder((0.0, -0.40, 0.0), 0.24, 0.34, 0.18, titanium, segs=16)

    # Large white concave parabolic high-gain comms dish mounted on +Z face
    dish_prof = [
        (0.06, 0.0),
        (0.22, 0.04),
        (0.40, 0.14),
        (0.52, 0.28),
    ]
    add_lathe(mb, dish_prof, color=hull, segs=32, center=(0.0, 0.04, 0.44), rot_xyz=(math.pi / 2, 0.0, 0.0), cap_top=False)
    mb.add_torus((0.0, 0.04, 0.72), major_r=0.52, minor_r=0.018, color=titanium, u_segs=32, v_segs=8, rot_xyz=(math.pi / 2, 0.0, 0.0))
    # Central feed-horn antenna needle & tripod struts projecting from dish
    mb.add_cylinder((0.0, 0.04, 0.72), 0.025, 0.045, 0.42, titanium, segs=12, rot_xyz=(math.pi / 2, 0.0, 0.0))
    add_sphere(mb, (0.0, 0.04, 0.94), 0.065, cyan, u_segs=14, v_segs=8)

    # Twin expansive folding sapphire-blue photovoltaic solar array wings along +/-X
    for sx in (-1.0, 1.0):
        # Connecting tubular boom yoke
        mb.add_cylinder((sx * 0.56, 0.0, 0.0), 0.036, 0.036, 0.38, hull, segs=12, rot_xyz=(0.0, 0.0, math.pi / 2))
        # 3 articulated solar wing panels per side
        for p_idx in range(3):
            px = sx * (0.86 + p_idx * 0.40)
            mb.add_box((px, 0.0, 0.0), (0.36, 0.56, 0.028), solar_blue, rot_xyz=(0.32, 0.0, 0.0))
            mb.add_box((px, 0.0, 0.0), (0.38, 0.026, 0.036), gold_foil, rot_xyz=(0.32, 0.0, 0.0))

    # Top telemetry whip antenna spire
    mb.add_cylinder((0.0, 0.64, 0.0), 0.018, 0.008, 0.42, hull, segs=10)
    add_sphere(mb, (0.0, 0.86, 0.0), 0.042, cyan, u_segs=12, v_segs=8)

    return mb, 0.78, 0.24, (0.28, 0.46, -0.09)


def build_model_56_acrylic_cube_stage() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Minimalist architectural transparent acrylic display cube frame on matte obsidian plinth."""
    mb = MeshBuilder()
    obsidian = (0.14, 0.16, 0.21)
    silver = (0.84, 0.88, 0.94)
    acrylic = (0.72, 0.90, 0.98)
    acrylic_hi = (0.88, 0.97, 1.00)
    gold = (0.94, 0.78, 0.34)

    # Stepped minimalist matte-slate square exhibition plinth
    mb.add_box((0.0, -0.78, 0.0), (1.46, 0.16, 1.46), obsidian)
    mb.add_box((0.0, -0.68, 0.0), (1.28, 0.05, 1.28), silver)

    # Sleek open-frame crystalline acrylic showcase cube (12 crisp beveled crystal edge rails + 8 chrome corner blocks)
    s = 0.58
    cy = 0.02
    r_rail = 0.024
    # Horizontal top & bottom edge rails
    for y in (cy - s, cy + s):
        for z in (-s, s):
            mb.add_box((0.0, y, z), (2 * s, r_rail * 2, r_rail * 2), acrylic_hi)
        for x in (-s, s):
            mb.add_box((x, y, 0.0), (r_rail * 2, r_rail * 2, 2 * s), acrylic_hi)
    # 4 vertical crystal corner posts
    for x in (-s, s):
        for z in (-s, s):
            mb.add_box((x, cy, z), (r_rail * 2, 2 * s, r_rail * 2), acrylic)
            for y in (cy - s, cy + s):
                mb.add_box((x, y, z), (0.09, 0.09, 0.09), silver)

    # Internal floating smoked-glass minimalist showcase mid-shelf + brushed-gold centerpiece riser
    mb.add_box((0.0, -0.18, 0.0), (0.86, 0.036, 0.86), (0.28, 0.36, 0.46))
    mb.add_torus((0.0, -0.15, 0.0), major_r=0.34, minor_r=0.018, color=gold, u_segs=40, v_segs=8)
    mb.add_cylinder((0.0, -0.02, 0.0), 0.24, 0.24, 0.24, (0.92, 0.91, 0.88), segs=36)

    return mb, 0.62, 0.18, (0.24, 0.48, -0.09)


def build_v7_3d_models() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("model_45_国风雕花玉佩令牌_JadeToken", build_model_45_jade_token),
        ("model_46_古风折扇展开道具_FoldingFan3D", build_model_46_folding_fan_3d),
        ("model_47_中式琉璃宝塔微缩_GlazedPagoda", build_model_47_glazed_pagoda),
        ("model_48_赛博全息能量核心_CyberEnergyCore", build_model_48_cyber_energy_core),
        ("model_49_未来极简悬浮展台弧门_SciFiArchPodium", build_model_49_scifi_arch_podium),
        ("model_50_黑金专业录音棚麦克风_StudioMicProp", build_model_50_studio_mic_prop),
        ("model_51_极简几何渐变花瓶_MinimalistVase", build_model_51_minimalist_vase),
        ("model_52_璀璨切面红宝石晶体_FacetedRubyGem", build_model_52_faceted_ruby_gem),
        ("model_53_立体金币堆叠商业图标_GoldCoinsStack", build_model_53_gold_coins_stack),
        ("model_54_复古指南针罗盘道具_BrassCompass", build_model_54_brass_compass),
        ("model_55_未来折叠卫星天线_SpaceSatellite", build_model_55_space_satellite),
        ("model_56_极简亚克力透明立方展台_AcrylicCubeStage", build_model_56_acrylic_cube_stage),
    ]
    for stem, fn in specs:
        mb, metallic, roughness, cam_rot = fn()
        pos, nrm, col, idx = mb.build()
        glb_p = MODEL_DIR / f"{stem}.glb"
        obj_p = MODEL_DIR / f"{stem}.obj"
        mtl_p = MODEL_DIR / f"{stem}.mtl"
        png_p = MODEL_DIR / f"{stem}_preview.png"
        export_glb(glb_p, pos, nrm, col, idx, metallic=metallic, roughness=roughness, name=stem)
        export_obj_mtl(obj_p, mtl_p, pos, nrm, col, idx, name=stem)
        render_preview_1024(png_p, pos, nrm, col, idx, cam_rot=cam_rot)
        print(f"[OK] {stem}: {len(pos)} verts, {len(idx)//3} tris -> .glb ({glb_p.stat().st_size//1024} KB) + .obj/.mtl + 1024px preview")


# ==================== 2. 16 NEW RGBA OVERLAYS & STICKERS (ui_65..ui_80) ====================


def build_ui_65_ink_corner_frame() -> None:
    """1080x1920 classical Chinese sumi-e ink brush corner frame (text-free RGBA)."""
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(6501)

    m = 56
    # Organic multi-bristle ink corner L-swooshes leaving 85%+ canvas crystal transparent
    for sx, sy, dx, dy in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        for b in range(12):
            off = (b - 6) * 2.2
            alp = int(rng.integers(140, 238))
            col = (18, 20, 24, alp)
            d.line([(sx + dx * off, sy + dy * 230), (sx + dx * off, sy + dy * off), (sx + dx * 230, sy + dy * off)], fill=col, width=int(rng.integers(2, 5)))
        # Delicate gold-leaf flecks near ink corners
        for _ in range(10):
            gx = sx + dx * float(rng.uniform(18, 130))
            gy = sy + dy * float(rng.uniform(18, 130))
            r = float(rng.uniform(2.0, 5.5))
            d.ellipse((gx - r, gy - r, gx + r, gy + r), fill=(232, 192, 98, int(rng.integers(140, 235))))
    # Hairline inner antique border
    d.rectangle((m + 24, m + 24, w - m - 24, h - m - 24), outline=(228, 188, 102, 155), width=2)
    img.save(OVERLAY_DIR / "ui_65_古风墨痕边角框_1080x1920.png")


def build_ui_66_cyber_scan_corner_hud() -> None:
    """1920x1080 cybernetic scanning data corner HUD brackets (text-free RGBA)."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cyan = (0, 240, 255, 242)
    violet = (176, 84, 255, 230)

    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    m, L = 54, 175
    for sx, sy, dx, dy in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        gd.line([(sx, sy + dy * L), (sx, sy), (sx + dx * L, sy)], fill=(0, 234, 255, 195), width=14)
    glow = glow.filter(ImageFilter.GaussianBlur(12))
    img.alpha_composite(glow)

    d = ImageDraw.Draw(img)
    for idx, (sx, sy, dx, dy) in enumerate([(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]):
        col = cyan if idx in (0, 3) else violet
        d.line([(sx, sy + dy * L), (sx, sy), (sx + dx * L, sy)], fill=col, width=5)
        # Abstract glowing telemetry equalizer micro-bars tucked neatly into each corner
        for k in range(6):
            bh = 10 + (k * 7) % 24
            bx = sx + dx * (28 + k * 16)
            by0 = sy + dy * 22
            by1 = sy + dy * (22 + bh)
            d.rectangle((min(bx, bx + dx * 8), min(by0, by1), max(bx, bx + dx * 8), max(by0, by1)), fill=col)
    img.save(OVERLAY_DIR / "ui_66_赛博扫描数据角框_1920x1080.png")


def build_ui_67_dual_knowledge_compare_16x9() -> None:
    """1920x1080 widescreen dual-column knowledge comparison frosted cards (RGBA)."""
    w, h = 1920, 1080
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    my = 160 * S
    ch = (h - 320) * S
    mx = 96 * S
    gap = 64 * S
    cw = (W - 2 * mx - gap) // 2

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for bx in (mx, mx + cw + gap):
        sd.rounded_rectangle((bx, my + 18, bx + cw, my + ch + 18), radius=34, fill=(0, 0, 0, 145))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    canvas.alpha_composite(shadow)

    for bx, grad_c, rim_c, label in [
        (mx, ((0, 186, 240, 240), (48, 114, 248, 240)), (90, 232, 255, 245), "观点对比 A"),
        (mx + cw + gap, ((248, 128, 42, 240), (236, 62, 86, 240)), (255, 186, 92, 245), "观点对比 B"),
    ]:
        body = make_gradient_rect(cw, ch, (14, 20, 34, 182), (22, 28, 44, 162), horizontal=False)
        body = apply_rounded_mask(body, radius=34)
        canvas.alpha_composite(body, (bx, my))

        hh = 96 * S
        hdr = make_gradient_rect(cw, hh, grad_c[0], grad_c[1], horizontal=True)
        hdr = apply_rounded_mask(hdr, radius=30)
        canvas.alpha_composite(hdr, (bx, my))

        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle((bx, my, bx + cw, my + ch), radius=34, outline=rim_c, width=5)
        draw_centered_text(d, (bx + cw / 2, my + hh / 2), label, load_font(FONT_HEITI, 38 * S), (255, 255, 255, 255))
        for r_i in range(1, 4):
            ry = my + hh + int((ch - hh) * r_i / 4.0)
            d.line((bx + 36 * S, ry, bx + cw - 36 * S, ry), fill=(255, 255, 255, 58), width=3)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_67_双栏知识对比卡片_1920x1080.png")


def build_ui_68_minimal_gradient_title_bar() -> None:
    """1920x240 sleek frosted gradient horizontal title strip (blank, text-free RGBA)."""
    w, h = 1920, 240
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    px, py = 72 * S, 46 * S
    bw, bh = (w - 144) * S, (h - 92) * S
    bar = make_gradient_rect(bw, bh, (14, 20, 36, 232), (24, 30, 48, 86), horizontal=True)
    bar = apply_rounded_mask(bar, radius=28 * S)
    canvas.alpha_composite(bar, (px, py))

    # Left glowing cyan-gold vertical anchor pill
    accent = make_gradient_rect(22 * S, bh - 28 * S, (0, 236, 255, 255), (255, 204, 84, 255), horizontal=False)
    accent = apply_rounded_mask(accent, radius=11 * S)
    canvas.alpha_composite(accent, (px + 18 * S, py + 14 * S))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((px, py, px + bw, py + bh), radius=28 * S, outline=(255, 255, 255, 118), width=4)
    d.line((px + 58 * S, py + bh - 16 * S, px + int(bw * 0.52), py + bh - 16 * S), fill=(255, 212, 108, 195), width=4)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_68_极简渐变标题底条_1920x240.png")


def build_ui_69_vintage_vignette_filter_9x16() -> None:
    """1080x1920 vertical vintage 35mm dark vignette & film-gate filter frame (text-free RGBA)."""
    w, h = 1080, 1920
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w * 0.5) / (w * 0.5)
    ny = (yy - h * 0.5) / (h * 0.5)
    r_ell = np.sqrt(nx * nx + ny * ny)
    vig = np.clip((r_ell - 0.62) / 0.72, 0.0, 1.0) ** 2.0
    a = np.where(r_ell > 0.62, np.clip(vig * 205.0, 0.0, 205.0), 0.0)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3] = 16, 13, 10, a.astype(np.uint8)
    img = Image.fromarray(arr, mode="RGBA")

    gate = Image.new("RGBA", (w, h), (10, 9, 8, 250))
    gm = Image.new("L", (w, h), 255)
    ImageDraw.Draw(gm).rounded_rectangle((36, 48, w - 36, h - 48), radius=46, fill=0)
    gm = gm.filter(ImageFilter.GaussianBlur(3.0))
    ga = np.array(gate.getchannel("A"), dtype=np.float32) * (np.array(gm, dtype=np.float32) / 255.0)
    gate.putalpha(Image.fromarray(np.clip(ga, 0, 255).astype(np.uint8), mode="L"))
    img.alpha_composite(gate)

    d = ImageDraw.Draw(img)
    d.rounded_rectangle((46, 58, w - 46, h - 58), radius=42, outline=(228, 192, 128, 110), width=2)
    img.save(OVERLAY_DIR / "ui_69_复古胶片暗角滤镜框_1080x1920.png")


def build_ui_70_tech_glow_ring_marker() -> None:
    """1024x1024 glowing segmented futuristic tech target-ring marker sticker (RGBA)."""
    w, h = 1024, 1024
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx, cy = W // 2, H // 2

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r, wd, col in [(365 * S, 24, (0, 236, 255, 200)), (296 * S, 16, (144, 96, 255, 190))]:
        gd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=wd)
    glow = glow.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(glow)

    d = ImageDraw.Draw(canvas)
    cyan = (68, 244, 255, 252)
    amber = (255, 198, 64, 245)
    violet = (182, 114, 255, 235)

    for a0, a1 in [(12, 78), (102, 168), (192, 258), (282, 348)]:
        d.arc((cx - 365 * S, cy - 365 * S, cx + 365 * S, cy + 365 * S), start=a0, end=a1, fill=cyan, width=12)
    for a0, a1 in [(35, 145), (215, 325)]:
        d.arc((cx - 296 * S, cy - 296 * S, cx + 296 * S, cy + 296 * S), start=a0, end=a1, fill=violet, width=8)
    # 4 cardinal inward pointer triangles
    for ang_deg in (0, 90, 180, 270):
        ang = math.radians(ang_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        tip = (cx + 258 * S * ca, cy + 258 * S * sa)
        b1 = (cx + 318 * S * ca - 22 * S * sa, cy + 318 * S * sa + 22 * S * ca)
        b2 = (cx + 318 * S * ca + 22 * S * sa, cy + 318 * S * sa - 22 * S * ca)
        d.polygon([tip, b1, b2], fill=amber)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_70_发光科技圆环标记贴纸_1024x1024.png")


def build_ui_71_handdrawn_arrow_bubble() -> None:
    """1024x1024 hand-drawn chalk/marker speech bubble paired with curved arrow sticker (RGBA)."""
    w, h = 1024, 1024
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Organic hand-drawn rounded oval speech bubble at upper-right
    cx, cy, rx, ry = 590 * S, 360 * S, 310 * S, 200 * S
    pts = []
    for i in range(140):
        th = 2.0 * math.pi * i / 139.0
        wob = 1.0 + 0.03 * math.sin(th * 4.0) + 0.02 * math.cos(th * 7.0)
        pts.append((cx + rx * wob * math.cos(th), cy + ry * wob * math.sin(th)))

    # Translucent dark charcoal chalk fill + energetic double white/yellow marker rim
    d = ImageDraw.Draw(canvas)
    d.polygon(pts, fill=(18, 22, 32, 204))
    d.line(pts, fill=(255, 252, 240, 250), width=16, joint="curve")
    pts_in = [(cx + (x - cx) * 0.94, cy + (y - cy) * 0.92) for x, y in pts]
    d.line(pts_in, fill=(255, 224, 72, 195), width=6, joint="curve")

    # Playful sweeping hand-drawn curved pointer arrow swooping from bottom-left up toward bubble
    arr_pts = []
    for i in range(80):
        u = i / 79.0
        x = (130 + 240 * u + 40 * math.sin(math.pi * u)) * S
        y = (870 - 330 * (u ** 0.85)) * S
        arr_pts.append((x, y))
    d.line(arr_pts, fill=(255, 226, 68, 252), width=18, joint="curve")
    ex, ey = arr_pts[-1]
    px, py = arr_pts[-4]
    ang = math.atan2(ey - py, ex - px)
    ah = 54 * S
    d.line([(ex - ah * math.cos(ang - 0.55), ey - ah * math.sin(ang - 0.55)), (ex, ey), (ex - ah * math.cos(ang + 0.55), ey - ah * math.sin(ang + 0.55))], fill=(255, 226, 68, 252), width=18, joint="curve")

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_71_手绘箭头气泡框_1024x1024.png")


def build_ui_72_black_gold_live_badge() -> None:
    """680x240 luxury black-gold livestream & e-commerce corner badge frame (RGBA)."""
    w, h = 680, 240
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    px, py = 36 * S, 40 * S
    bw, bh = (w - 72) * S, (h - 80) * S

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((px, py, px + bw, py + bh), radius=28 * S, outline=(245, 196, 86, 190), width=18)
    glow = glow.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(glow)

    body = make_gradient_rect(bw, bh, (14, 14, 18, 244), (36, 28, 16, 238), horizontal=True)
    body = apply_rounded_mask(body, radius=26 * S)
    canvas.alpha_composite(body, (px, py))

    # Left metallic gold crown-tag pill
    tw = int(bw * 0.44)
    tag = make_gradient_rect(tw, bh - 22, (255, 226, 136, 255), (206, 148, 42, 255), horizontal=True)
    tag = apply_rounded_mask(tag, radius=20 * S)
    canvas.alpha_composite(tag, (px + 11, py + 11))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((px, py, px + bw, py + bh), radius=26 * S, outline=(252, 214, 118, 255), width=6)
    draw_centered_text(d, (px + 11 + tw / 2, py + bh / 2), "精选好物", load_font(FONT_HEITI, 44 * S), (28, 18, 8, 255))
    draw_centered_text(d, (px + tw + (bw - tw) / 2, py + bh / 2), "品质严选", load_font(FONT_HEITI, 42 * S), (252, 222, 138, 255))

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_72_高端黑金直播带货角标框_680x240.png")


def build_ui_73_cinema_gradient_bars_16x9() -> None:
    """1920x1080 smooth top-and-bottom atmospheric cinema gradient black bars (RGBA)."""
    w, h = 1920, 1080
    yy = np.arange(h, dtype=np.float32)
    top_g = np.clip(1.0 - yy / 240.0, 0.0, 1.0) ** 1.55
    bot_g = np.clip(1.0 - (h - 1 - yy) / 260.0, 0.0, 1.0) ** 1.55
    alpha_1d = np.where(np.maximum(top_g, bot_g) > 0.015, np.clip(np.maximum(top_g, bot_g) * 245.0, 0.0, 245.0), 0.0)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0], arr[:, :, 1], arr[:, :, 2] = 6, 7, 10
    arr[:, :, 3] = np.repeat(alpha_1d[:, None].astype(np.uint8), w, axis=1)
    Image.fromarray(arr, mode="RGBA").save(OVERLAY_DIR / "ui_73_电影画幅上下渐变黑边_1920x1080.png")


def build_ui_74_countdown_ring_shell() -> None:
    """1024x1024 glowing circular countdown dial ring blank shell sticker (RGBA)."""
    w, h = 1024, 1024
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx, cy = W // 2, H // 2
    R = 340 * S

    # Frosted dark interior circle disc + outer glowing active arc
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.arc((cx - R, cy - R, cx + R, cy + R), start=-90, end=180, fill=(255, 138, 48, 220), width=42)
    glow = glow.filter(ImageFilter.GaussianBlur(26))
    canvas.alpha_composite(glow)

    d = ImageDraw.Draw(canvas)
    d.ellipse((cx - R + 32, cy - R + 32, cx + R - 32, cy + R - 32), fill=(12, 16, 26, 175))
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(255, 255, 255, 58), width=26)
    # 75% vibrant glowing countdown sweep arc
    d.arc((cx - R, cy - R, cx + R, cy + R), start=-90, end=180, fill=(255, 192, 58, 255), width=28)
    d.arc((cx - R, cy - R, cx + R, cy + R), start=-90, end=60, fill=(255, 86, 68, 255), width=28)
    # 12 crisp clock calibration ticks around outer perimeter
    for k in range(12):
        ang = -math.pi / 2 + k * math.pi / 6.0
        r1 = R + 28 * S
        r2 = R + (56 if k % 3 == 0 else 42) * S
        d.line((cx + r1 * math.cos(ang), cy + r1 * math.sin(ang), cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)), fill=(255, 232, 168, 235), width=8 if k % 3 == 0 else 5)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_74_倒计时圆环空壳贴纸_1024x1024.png")


def build_ui_75_minimal_callout_leader_lines() -> None:
    """1024x1024 clean product/HUD elbow callout annotation leader lines sticker sheet (RGBA)."""
    w, h = 1024, 1024
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    specs = [
        ([(140 * S, 260 * S), (290 * S, 130 * S), (880 * S, 130 * S)], (255, 255, 255, 248), (0, 234, 255, 255)),
        ([(884 * S, 470 * S), (724 * S, 360 * S), (140 * S, 360 * S)], (255, 255, 255, 248), (255, 206, 78, 255)),
        ([(140 * S, 600 * S), (290 * S, 710 * S), (880 * S, 710 * S)], (120, 244, 255, 248), (0, 234, 255, 255)),
        ([(884 * S, 810 * S), (724 * S, 910 * S), (140 * S, 910 * S)], (255, 224, 132, 248), (255, 186, 56, 255)),
    ]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for pts, _, _ in specs:
        sd.line(pts, fill=(0, 0, 0, 160), width=14)
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    canvas.alpha_composite(sh)

    d = ImageDraw.Draw(canvas)
    for pts, col_ln, col_dot in specs:
        d.line(pts, fill=col_ln, width=7)
        tx, ty = pts[0]
        d.ellipse((tx - 24, ty - 24, tx + 24, ty + 24), outline=col_dot, width=6)
        d.ellipse((tx - 10, ty - 10, tx + 10, ty + 10), fill=(255, 255, 255, 255))
        ex, ey = pts[-1]
        d.rectangle((ex - 8, ey - 8, ex + 8, ey + 8), fill=col_dot)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_75_极简折线指引标注线_1024x1024.png")


def build_ui_76_water_ripple_circle_frame() -> None:
    """1024x1024 dreamy aqua-gold concentric water-ripple circular frame (transparent cutout)."""
    w, h = 1024, 1024
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.5, h * 0.5
    rad = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    ang = np.arctan2(yy - cy, xx - cx)

    # Organic gentle water ripple modulation along concentric ring radii
    wob1 = 7.0 * np.sin(ang * 5.0 + 0.5) + 4.0 * np.cos(ang * 9.0)
    wob2 = 9.0 * np.cos(ang * 4.0 - 0.8) + 4.0 * np.sin(ang * 7.0)
    r1 = np.abs(rad - (346.0 + wob1))
    r2 = np.abs(rad - (388.0 + wob2))
    r3 = np.abs(rad - (426.0 - wob1 * 0.7))

    ring1 = np.exp(-((r1 / 9.5) ** 2)) + 0.55 * np.exp(-((r1 / 34.0) ** 2))
    ring2 = 0.72 * np.exp(-((r2 / 6.5) ** 2)) + 0.32 * np.exp(-((r2 / 24.0) ** 2))
    ring3 = 0.45 * np.exp(-((r3 / 5.0) ** 2))

    energy = np.clip(ring1 + ring2 + ring3, 0.0, 1.0)
    # Keep inner aperture strictly alpha == 0 inside r < 306
    energy = np.where(rad < 306.0, 0.0, energy)
    alpha = np.where(energy > 0.02, np.clip(energy * 248.0, 0.0, 248.0), 0.0)

    hi = np.clip(ring1 * 0.85, 0.0, 1.0)
    r = np.clip(110.0 + 145.0 * hi, 0, 255)
    g = np.clip(226.0 + 29.0 * hi, 0, 255)
    b = np.clip(242.0 + 13.0 * hi, 0, 255)

    arr = np.stack([r, g, b, alpha], axis=-1).astype(np.uint8)
    Image.fromarray(arr, mode="RGBA").save(OVERLAY_DIR / "ui_76_水波纹光晕圆形相框_1024x1024.png")


def build_ui_77_rule_of_thirds_grid() -> None:
    """1920x1080 crisp cinematography Rule-of-Thirds composition guide overlay (text-free RGBA)."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    xs = [w // 3, (2 * w) // 3]
    ys = [h // 3, (2 * h) // 3]

    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for x in xs:
        sd.line((x, 0, x, h), fill=(0, 0, 0, 155), width=6)
    for y in ys:
        sd.line((0, y, w, y), fill=(0, 0, 0, 155), width=6)
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    img.alpha_composite(shadow)

    d = ImageDraw.Draw(img)
    line_c = (248, 250, 255, 195)
    gold = (255, 218, 104, 250)
    for x in xs:
        d.line((x, 0, x, h), fill=line_c, width=2)
    for y in ys:
        d.line((0, y, w, y), fill=line_c, width=2)
    # 4 golden intersection power-point reticles
    for x in xs:
        for y in ys:
            d.ellipse((x - 16, y - 16, x + 16, y + 16), outline=gold, width=3)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=gold)
    # Subtle center crosshair
    cx, cy = w // 2, h // 2
    d.line((cx - 22, cy, cx + 22, cy), fill=gold, width=2)
    d.line((cx, cy - 22, cx, cy + 22), fill=gold, width=2)

    img.save(OVERLAY_DIR / "ui_77_网格构图三分法辅助透明层_1920x1080.png")


def build_ui_78_gilded_moon_stars_frame() -> None:
    """1080x1920 ethereal gilded celestial crescent-moon & starburst vertical frame (RGBA)."""
    w, h = 1080, 1920
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    m = 56 * S
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((m, m, W - m, H - m), radius=64, outline=(255, 206, 98, 175), width=14)
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    canvas.alpha_composite(glow)

    d = ImageDraw.Draw(canvas)
    gold = (248, 212, 122, 245)
    gold_hi = (255, 240, 182, 255)
    d.rounded_rectangle((m, m, W - m, H - m), radius=64, outline=gold, width=6)
    d.rounded_rectangle((m + 20, m + 20, W - m - 20, H - m - 20), radius=50, outline=(240, 200, 110, 145), width=2)

    # Top-center luminous crescent moon cutout drawn cleanly onto mask
    cx = W // 2
    moon_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon_layer)
    r_m = 46 * S
    md.ellipse((cx - r_m, m - r_m + 10 * S, cx + r_m, m + r_m + 10 * S), fill=gold_hi)
    # Subtract offset circle to carve crisp crescent
    mm = np.array(moon_layer.getchannel("A"), dtype=np.uint8)
    cut = Image.new("L", (W, H), 255)
    ImageDraw.Draw(cut).ellipse((cx - r_m + 22 * S, m - r_m - 6 * S, cx + r_m + 22 * S, m + r_m - 6 * S), fill=0)
    moon_layer.putalpha(Image.fromarray(np.minimum(mm, np.array(cut, dtype=np.uint8)), mode="L"))
    canvas.alpha_composite(moon_layer)

    d = ImageDraw.Draw(canvas)
    # Celestial starbursts at 4 corners & bottom center
    for sx, sy, rs in [(m + 42, m + 42, 34), (W - m - 42, m + 42, 34), (m + 42, H - m - 42, 34), (W - m - 42, H - m - 42, 34), (cx, H - m, 44)]:
        draw_star(d, sx, sy, rs * 1.2, rs * 0.35, gold_hi)
    for sx in (-1, 1):
        draw_star(d, cx + sx * 120 * S, m + 8 * S, 20 * S, 6 * S, gold)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_78_鎏金星月边框_1080x1920.png")


def build_ui_79_neon_double_vertical_frame() -> None:
    """1080x1920 cyberpunk double-line glowing neon vertical border (RGBA, text-free)."""
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((34, 34, w - 34, h - 34), radius=42, outline=(0, 238, 255, 225), width=16)
    gd.rounded_rectangle((54, 54, w - 54, h - 54), radius=32, outline=(232, 52, 255, 205), width=12)
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(glow)

    d = ImageDraw.Draw(img)
    d.rounded_rectangle((34, 34, w - 34, h - 34), radius=42, outline=(168, 252, 255, 255), width=5)
    d.rounded_rectangle((54, 54, w - 54, h - 54), radius=32, outline=(252, 162, 255, 245), width=3)
    img.save(OVERLAY_DIR / "ui_79_霓虹双线发光竖屏边框_1080x1920.png")


def build_ui_80_platinum_hairline_frame() -> None:
    """1920x1080 ultra-refined platinum-white & champagne-gold hairline frame (text-free RGBA)."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    mx, my = 72, 56
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rectangle((mx, my, w - mx, h - my), outline=(0, 0, 0, 150), width=7)
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    img.alpha_composite(shadow)

    d = ImageDraw.Draw(img)
    plat = (248, 250, 254, 242)
    gold = (238, 206, 134, 235)
    d.rectangle((mx, my, w - mx, h - my), outline=plat, width=2)
    d.rectangle((mx + 12, my + 12, w - mx - 12, h - my - 12), outline=gold, width=2)
    for cx, cy in [(mx, my), (w - mx, my), (mx, h - my), (w - mx, h - my)]:
        d.polygon([(cx, cy - 8), (cx + 8, cy), (cx, cy + 8), (cx - 8, cy)], fill=gold)
    img.save(OVERLAY_DIR / "ui_80_极简白金极细装饰框_1920x1080.png")


def build_v7_overlays() -> None:
    OVERLAY_DIR.mkdir(parents=True, exist_ok=True)
    build_ui_65_ink_corner_frame()
    build_ui_66_cyber_scan_corner_hud()
    build_ui_67_dual_knowledge_compare_16x9()
    build_ui_68_minimal_gradient_title_bar()
    build_ui_69_vintage_vignette_filter_9x16()
    build_ui_70_tech_glow_ring_marker()
    build_ui_71_handdrawn_arrow_bubble()
    build_ui_72_black_gold_live_badge()
    build_ui_73_cinema_gradient_bars_16x9()
    build_ui_74_countdown_ring_shell()
    build_ui_75_minimal_callout_leader_lines()
    build_ui_76_water_ripple_circle_frame()
    build_ui_77_rule_of_thirds_grid()
    build_ui_78_gilded_moon_stars_frame()
    build_ui_79_neon_double_vertical_frame()
    build_ui_80_platinum_hairline_frame()
    print("[OK] Generated 16 new crisp RGBA PNG overlays & stickers (ui_65..ui_80).")


# ==================== 3. 12 SEAMLESS 360-DEG 3D TURNTABLE VIDEOS (+ 4 VP9 ALPHA WEBM) ====================


TURNTABLE_SPECS: list[tuple[str, str, float, bool]] = [
    # (output_stem, builder_key, pitch_rad, make_alpha_webm)
    ("turn_01_仙侠悬浮青霜剑360旋转_1080x1080", "model_33", 0.16, True),
    ("turn_02_全息科技地球仪360旋转_1080x1080", "model_23", 0.22, True),
    ("turn_03_古风喜庆红灯笼360旋转_1080x1080", "model_25", 0.18, True),
    ("turn_04_国风青铜三足香炉360旋转_1080x1080", "model_24", 0.24, False),
    ("turn_05_多面体发光水晶簇360旋转_1080x1080", "model_30", 0.24, False),
    ("turn_06_鎏金几何皇冠360旋转_1080x1080", "model_41", 0.24, True),
    ("turn_07_电影场记打板360旋转_1080x1080", "model_27", 0.18, False),
    ("turn_08_科幻悬浮侦察无人机360旋转_1080x1080", "model_37", 0.30, False),
    ("turn_09_极简金框玻璃沙漏360旋转_1080x1080", "model_43", 0.20, False),
    ("turn_10_赛博全息传送门360旋转_1080x1080", "model_26", 0.20, False),
    ("turn_11_极简大理石圆柱展台360旋转_1080x1080", "model_28", 0.24, False),
    ("turn_12_鎏金几何奖杯底座360旋转_1080x1080", "model_32", 0.20, False),
]


def _get_builder_mesh(key: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    builders = {
        "model_33": build_model_33_xianxia_flying_sword,
        "model_23": build_model_23_holo_globe,
        "model_25": build_model_25_festive_red_lantern,
        "model_24": build_model_24_bronze_incense_burner,
        "model_30": build_model_30_crystal_cluster,
        "model_41": build_model_41_golden_crown_3d,
        "model_27": build_model_27_cinema_clapperboard,
        "model_37": build_model_37_scifi_recon_drone,
        "model_43": build_model_43_minimalist_hourglass,
        "model_26": build_model_26_cyber_portal_ring,
        "model_28": build_model_28_marble_cylinder_podium,
        "model_32": build_model_32_golden_trophy_base,
    }
    mb, *_ = builders[key]()
    return mb.build()


def render_one_turntable(spec: tuple[str, str, float, bool]) -> str:
    stem, mkey, pitch, make_webm = spec
    size = 1080
    fps = 30
    n_frames = 120  # exact 4.00s seamless 360° loop

    pos, nrm, col, idx = _get_builder_mesh(mkey)
    c_mid = (pos.min(axis=0) + pos.max(axis=0)) * 0.5
    span = float(np.max(pos.max(axis=0) - pos.min(axis=0)))
    scale = 2.05 / max(span, 1e-5)
    p0 = ((pos - c_mid) * scale).astype(np.float32)

    tris = idx.reshape(-1, 3)
    tri_base_col = ((col[tris[:, 0]] + col[tris[:, 1]] + col[tris[:, 2]]) / 3.0).astype(np.float32)
    # Precompute triangle normals in object space
    tri_nrm0 = ((nrm[tris[:, 0]] + nrm[tris[:, 1]] + nrm[tris[:, 2]]) / 3.0).astype(np.float32)
    nl = np.linalg.norm(tri_nrm0, axis=1, keepdims=True)
    tri_nrm0 = np.where(nl > 1e-6, tri_nrm0 / np.maximum(nl, 1e-6), np.array([[0.0, 1.0, 0.0]], dtype=np.float32))

    # Fixed key + rim studio lighting + specular half-vector
    l1 = np.array([0.52, 0.72, 0.46], dtype=np.float32)
    l1 /= np.linalg.norm(l1)
    l2 = np.array([-0.68, 0.30, 0.67], dtype=np.float32)
    l2 /= np.linalg.norm(l2)
    hv = l1 + np.array([0.0, 0.0, 1.0], dtype=np.float32)
    hv /= np.linalg.norm(hv)

    cp, sp = math.cos(pitch), math.sin(pitch)
    mx = np.array([[1.0, 0.0, 0.0], [0.0, cp, -sp], [0.0, sp, cp]], dtype=np.float32)

    mp4_path = TURN_DIR / f"{stem}.mp4"
    mp4_cmd = [
        FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size}x{size}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-movflags", "+faststart", str(mp4_path),
    ]
    mp4_proc = subprocess.Popen(mp4_cmd, stdin=subprocess.PIPE)

    webm_proc = None
    webm_path = TURN_DIR / f"{stem}_透明通道.webm"
    if make_webm:
        webm_cmd = [
            FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{size}x{size}", "-r", str(fps), "-i", "-",
            "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24",
            "-auto-alt-ref", "0", "-deadline", "good", "-cpu-used", "4", str(webm_path),
        ]
        webm_proc = subprocess.Popen(webm_cmd, stdin=subprocess.PIPE)

    cam_z = 4.25
    fov = 820.0
    half_s = size * 0.5
    spec_rgb = np.array([1.0, 0.96, 0.90], dtype=np.float32)

    for f in range(n_frames):
        yaw = 2.0 * math.pi * f / n_frames
        cy_a, sy_a = math.cos(yaw), math.sin(yaw)
        my = np.array([[cy_a, 0.0, sy_a], [0.0, 1.0, 0.0], [-sy_a, 0.0, cy_a]], dtype=np.float32)
        # Apply yaw around upright Y first, then camera pitch downward -> zero wobble / zero roll!
        rmat = mx @ my
        pr = p0 @ rmat.T
        tnr = tri_nrm0 @ rmat.T

        z_depth = np.maximum(cam_z - pr[:, 2], 0.5)
        inv_z = fov / z_depth
        px = half_s + pr[:, 0] * inv_z
        py = half_s - pr[:, 1] * inv_z

        # Vectorized lighting for all triangles at once
        nd1 = np.abs(tnr @ l1)
        nd2 = np.maximum(0.0, tnr @ l2)
        spec = (np.maximum(0.0, np.abs(tnr @ hv)) ** 20) * 0.40
        lit = tri_base_col * (0.26 + 0.68 * nd1[:, None] + 0.24 * nd2[:, None]) + spec[:, None] * spec_rgb[None, :]
        rgb_u8 = np.clip(lit * 255.0, 0.0, 255.0).astype(np.uint8)

        # Back-to-front painter sort
        tri_z = pr[tris, 2].mean(axis=1)
        order = np.argsort(tri_z)

        if make_webm:
            frame = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(frame)
            poly = draw.polygon
            px_l = px.tolist()
            py_l = py.tolist()
            t0 = tris[:, 0].tolist()
            t1 = tris[:, 1].tolist()
            t2 = tris[:, 2].tolist()
            r_l = rgb_u8[:, 0].tolist()
            g_l = rgb_u8[:, 1].tolist()
            b_l = rgb_u8[:, 2].tolist()
            for ti in order.tolist():
                i0, i1, i2 = t0[ti], t1[ti], t2[ti]
                poly(((px_l[i0], py_l[i0]), (px_l[i1], py_l[i1]), (px_l[i2], py_l[i2])), fill=(r_l[ti], g_l[ti], b_l[ti], 255))
            webm_proc.stdin.write(frame.tobytes())
            # Composite onto pure black for Screen/Add MP4
            black_bg = Image.new("RGB", (size, size), (0, 0, 0))
            black_bg.paste(frame, mask=frame.split()[3])
            mp4_proc.stdin.write(black_bg.tobytes())
        else:
            frame = Image.new("RGB", (size, size), (0, 0, 0))
            draw = ImageDraw.Draw(frame)
            poly = draw.polygon
            px_l = px.tolist()
            py_l = py.tolist()
            t0 = tris[:, 0].tolist()
            t1 = tris[:, 1].tolist()
            t2 = tris[:, 2].tolist()
            r_l = rgb_u8[:, 0].tolist()
            g_l = rgb_u8[:, 1].tolist()
            b_l = rgb_u8[:, 2].tolist()
            for ti in order.tolist():
                i0, i1, i2 = t0[ti], t1[ti], t2[ti]
                poly(((px_l[i0], py_l[i0]), (px_l[i1], py_l[i1]), (px_l[i2], py_l[i2])), fill=(r_l[ti], g_l[ti], b_l[ti]))
            mp4_proc.stdin.write(frame.tobytes())

    mp4_proc.stdin.close()
    assert mp4_proc.wait() == 0, f"FFmpeg MP4 failed for {stem}"
    msg = f"[OK TURN] {mp4_path.name} ({mp4_path.stat().st_size // 1024} KB)"
    if webm_proc is not None:
        webm_proc.stdin.close()
        assert webm_proc.wait() == 0, f"FFmpeg WebM failed for {stem}"
        msg += f" + {webm_path.name} ({webm_path.stat().st_size // 1024} KB)"
    return msg


def build_v7_turntables() -> None:
    TURN_DIR.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as ex:
        for res in ex.map(render_one_turntable, TURNTABLE_SPECS):
            print(res)


# ==================== SELF-VERIFICATION ====================


def ffprobe_json(path: Path) -> dict:
    res = subprocess.run(
        [FFPROBE_BIN, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)


def verify_v7_outputs() -> None:
    errors: list[str] = []

    model_stems = [
        "model_45_国风雕花玉佩令牌_JadeToken",
        "model_46_古风折扇展开道具_FoldingFan3D",
        "model_47_中式琉璃宝塔微缩_GlazedPagoda",
        "model_48_赛博全息能量核心_CyberEnergyCore",
        "model_49_未来极简悬浮展台弧门_SciFiArchPodium",
        "model_50_黑金专业录音棚麦克风_StudioMicProp",
        "model_51_极简几何渐变花瓶_MinimalistVase",
        "model_52_璀璨切面红宝石晶体_FacetedRubyGem",
        "model_53_立体金币堆叠商业图标_GoldCoinsStack",
        "model_54_复古指南针罗盘道具_BrassCompass",
        "model_55_未来折叠卫星天线_SpaceSatellite",
        "model_56_极简亚克力透明立方展台_AcrylicCubeStage",
    ]
    for stem in model_stems:
        glb = MODEL_DIR / f"{stem}.glb"
        if not glb.exists():
            errors.append(f"Missing GLB: {glb.name}")
            continue
        data = glb.read_bytes()
        magic, ver, total = struct.unpack_from("<III", data, 0)
        if magic != 0x46546C67 or ver != 2 or total != len(data):
            errors.append(f"Invalid GLB header: {glb.name}")
            continue
        c0_len, c0_type = struct.unpack_from("<II", data, 12)
        jobj = json.loads(data[20 : 20 + c0_len].decode("utf-8"))
        c1_len, c1_type = struct.unpack_from("<II", data, 20 + c0_len)
        accs = jobj.get("accessors", [])
        if c0_type != 0x4E4F534A or c1_type != 0x004E4942 or len(accs) < 4 or accs[0].get("count", 0) <= 0 or accs[3].get("count", 0) // 3 <= 20:
            errors.append(f"Invalid GLB geometry/chunks: {glb.name}")
        for bv in jobj.get("bufferViews", []):
            if bv["byteOffset"] + bv["byteLength"] > c1_len:
                errors.append(f"GLB bufferView out of bounds: {glb.name}")
        for ext in (".obj", ".mtl", "_preview.png"):
            comp = MODEL_DIR / f"{stem}{ext}"
            if not comp.exists() or comp.stat().st_size < 100:
                errors.append(f"Missing companion: {comp.name}")
        with Image.open(MODEL_DIR / f"{stem}_preview.png") as pim:
            if pim.size != (1024, 1024):
                errors.append(f"Bad preview size: {stem}")

    ui_expected = [
        ("ui_65_古风墨痕边角框_1080x1920.png", (1080, 1920)),
        ("ui_66_赛博扫描数据角框_1920x1080.png", (1920, 1080)),
        ("ui_67_双栏知识对比卡片_1920x1080.png", (1920, 1080)),
        ("ui_68_极简渐变标题底条_1920x240.png", (1920, 240)),
        ("ui_69_复古胶片暗角滤镜框_1080x1920.png", (1080, 1920)),
        ("ui_70_发光科技圆环标记贴纸_1024x1024.png", (1024, 1024)),
        ("ui_71_手绘箭头气泡框_1024x1024.png", (1024, 1024)),
        ("ui_72_高端黑金直播带货角标框_680x240.png", (680, 240)),
        ("ui_73_电影画幅上下渐变黑边_1920x1080.png", (1920, 1080)),
        ("ui_74_倒计时圆环空壳贴纸_1024x1024.png", (1024, 1024)),
        ("ui_75_极简折线指引标注线_1024x1024.png", (1024, 1024)),
        ("ui_76_水波纹光晕圆形相框_1024x1024.png", (1024, 1024)),
        ("ui_77_网格构图三分法辅助透明层_1920x1080.png", (1920, 1080)),
        ("ui_78_鎏金星月边框_1080x1920.png", (1080, 1920)),
        ("ui_79_霓虹双线发光竖屏边框_1080x1920.png", (1080, 1920)),
        ("ui_80_极简白金极细装饰框_1920x1080.png", (1920, 1080)),
    ]
    for fname, exp_wh in ui_expected:
        p = OVERLAY_DIR / fname
        if not p.exists() or p.stat().st_size < 5_000:
            errors.append(f"UI missing/too small: {fname}")
            continue
        with Image.open(p) as im:
            if im.size != exp_wh or im.mode != "RGBA":
                errors.append(f"UI wrong size/mode {fname}: {im.size} {im.mode}")
                continue
            a = np.asarray(im.getchannel("A"))
            if not (a == 0).any() or not (a > 180).any():
                errors.append(f"UI bad alpha range {fname}")

    # Verify all 12 turntable MP4s + 4 VP9 Alpha WebMs
    for stem, _mkey, _pitch, has_webm in TURNTABLE_SPECS:
        mp4 = TURN_DIR / f"{stem}.mp4"
        if not mp4.exists():
            errors.append(f"Missing turntable MP4: {mp4.name}")
        else:
            info = ffprobe_json(mp4)
            vs = [s for s in info["streams"] if s.get("codec_type") == "video"]
            if not vs or vs[0].get("codec_name") != "h264" or vs[0].get("pix_fmt") != "yuv420p" or vs[0].get("width") != 1080 or vs[0].get("height") != 1080:
                errors.append(f"Bad turntable MP4 stream {mp4.name}: {vs}")
            dur = float(info["format"].get("duration", 0))
            if not (3.8 <= dur <= 4.2):
                errors.append(f"Bad turntable MP4 duration {mp4.name}: {dur}")
        if has_webm:
            wm = TURN_DIR / f"{stem}_透明通道.webm"
            if not wm.exists():
                errors.append(f"Missing turntable WebM: {wm.name}")
            else:
                # Decode with libvpx-vp9 to verify yuva420p alpha plane
                dec = subprocess.run(
                    [FFPROBE_BIN, "-v", "error", "-c:v", "libvpx-vp9", "-print_format", "json", "-show_streams", "-show_format", str(wm)],
                    capture_output=True, text=True, check=True,
                )
                winfo = json.loads(dec.stdout)
                wvs = [s for s in winfo["streams"] if s.get("codec_type") == "video"]
                if not wvs or wvs[0].get("pix_fmt") != "yuva420p":
                    errors.append(f"Turntable WebM missing yuva420p alpha: {wm.name} ({wvs})")

    if errors:
        raise RuntimeError("V7 Round 5 verification failed:\n  - " + "\n  - ".join(errors))
    print("[ALL V7 ROUND 5: 12 3D MODELS + 16 RGBA OVERLAYS + 12 TURNTABLE MP4s + 4 VP9 ALPHA WEBMs VERIFIED OK]")


def main() -> None:
    build_v7_3d_models()
    build_v7_overlays()
    build_v7_turntables()
    verify_v7_outputs()


if __name__ == "__main__":
    main()
