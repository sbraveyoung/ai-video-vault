#!/usr/bin/env python3
"""Build V4 universal non-human 3D models (model_17..model_22) and text-free RGBA PNG overlays (ui_27..ui_34).

Imports core mesh/export/overlay helpers from build_3d_models.py and build_overlays_and_luts.py
without modifying any existing V1/V2/V3 files or scripts.
Strictly ZERO people, ZERO humans, ZERO text/letters/numbers.
"""

from __future__ import annotations

import json
import math
import struct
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
    render_preview_png,
    transform_points,
)
from build_overlays_and_luts import (
    apply_rounded_mask,
    make_gradient_rect,
)

MODEL_DIR = ROOT / "05_3d_models_3D模型"
OVERLAY_DIR = ROOT / "01_images_图片素材" / "overlays_UI贴纸与字幕条_透明PNG"


# ==================== SHARED 3D GEOMETRY HELPERS ====================


def add_sphere(
    mb: MeshBuilder,
    center: tuple[float, float, float],
    radius: float,
    color: tuple[float, float, float],
    u_segs: int = 20,
    v_segs: int = 12,
    scale_xyz: tuple[float, float, float] = (1.0, 1.0, 1.0),
    rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    smooth: bool = True,
) -> None:
    verts = []
    for iv in range(v_segs + 1):
        phi = math.pi * iv / v_segs
        sp, cp = math.sin(phi), math.cos(phi)
        for iu in range(u_segs):
            th = 2.0 * math.pi * iu / u_segs
            x = radius * sp * math.cos(th) * scale_xyz[0]
            y = radius * cp * scale_xyz[1]
            z = radius * sp * math.sin(th) * scale_xyz[2]
            verts.append([x, y, z])
    tris = []
    for iv in range(v_segs):
        for iu in range(u_segs):
            iun = (iu + 1) % u_segs
            a = iv * u_segs + iu
            b = (iv + 1) * u_segs + iu
            c = (iv + 1) * u_segs + iun
            d = iv * u_segs + iun
            if iv > 0:
                tris.append([a, b, d])
            if iv < v_segs - 1:
                tris.append([b, c, d])
    pts = transform_points(np.array(verts, dtype=np.float32), rot_xyz, center)
    mb.add_mesh(pts, np.array(tris, dtype=np.uint32), color, smooth=smooth)


def add_cone(
    mb: MeshBuilder,
    center: tuple[float, float, float],
    r_bottom: float,
    height: float,
    color: tuple[float, float, float],
    segs: int = 24,
    rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    smooth: bool = True,
) -> None:
    mb.add_cylinder(center, r_bottom, 0.002, height, color, segs=segs, rot_xyz=rot_xyz, smooth=smooth)


# ==================== 1. 6 NEW UNIVERSAL 3D MODELS (model_17..model_22) ====================


def build_model_17_ancient_pavilion() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Classical Chinese hexagonal double-eaves pavilion (古风飞檐亭台微缩)."""
    mb = MeshBuilder()
    marble = (0.86, 0.85, 0.82)
    marble_dark = (0.68, 0.67, 0.63)
    vermilion = (0.68, 0.14, 0.14)
    mahogany = (0.30, 0.13, 0.09)
    jade_tile = (0.14, 0.34, 0.36)
    jade_tile_dark = (0.10, 0.24, 0.27)
    gold = (0.94, 0.76, 0.30)

    # Stepped hexagonal stone terrace plinth
    mb.add_cylinder((0.0, -0.78, 0.0), 1.24, 1.20, 0.16, marble_dark, segs=6, smooth=False)
    mb.add_cylinder((0.0, -0.62, 0.0), 1.06, 1.04, 0.16, marble, segs=6, smooth=False)
    # Front and rear marble entrance steps (along +Z / -Z)
    for sz in (-1.0, 1.0):
        mb.add_box((0.0, -0.79, sz * 1.16), (0.48, 0.10, 0.22), marble)
        mb.add_box((0.0, -0.70, sz * 1.05), (0.44, 0.12, 0.18), marble_dark)

    # 6 vermilion columns + carved marble column bases + upper tie beams & low balustrades
    col_r = 0.76
    col_h = 0.88
    col_y = -0.10
    for k in range(6):
        ang = k * math.pi / 3.0
        ang_next = (k + 1) * math.pi / 3.0
        cx, cz = col_r * math.cos(ang), col_r * math.sin(ang)
        # Carved drum plinth + red pillar + golden capital collar
        mb.add_cylinder((cx, -0.51, cz), 0.082, 0.070, 0.08, marble_dark, segs=12, smooth=False)
        mb.add_cylinder((cx, col_y, cz), 0.056, 0.052, col_h, vermilion, segs=14, smooth=True)
        mb.add_cylinder((cx, 0.33, cz), 0.072, 0.078, 0.07, gold, segs=12, smooth=False)

        # Midpoint between column k and k+1 for upper architrave beam & railing
        nx, nz = col_r * math.cos(ang_next), col_r * math.sin(ang_next)
        mx, mz = 0.5 * (cx + nx), 0.5 * (cz + nz)
        seg_ang = math.atan2(nz - cz, nx - cx)
        seg_len = math.hypot(nx - cx, nz - cz)
        # Upper carved mahogany architrave + gold frieze accent
        mb.add_box((mx, 0.28, mz), (seg_len, 0.11, 0.068), mahogany, rot_xyz=(0.0, -seg_ang, 0.0))
        mb.add_box((mx, 0.21, mz), (seg_len * 0.90, 0.036, 0.076), gold, rot_xyz=(0.0, -seg_ang, 0.0))
        # Leave front & back bays open for entry, add wooden bench railings on the other 4 bays
        if k not in (1, 4):
            mb.add_box((mx, -0.34, mz), (seg_len * 0.92, 0.045, 0.07), vermilion, rot_xyz=(0.0, -seg_ang, 0.0))
            mb.add_box((mx, -0.45, mz), (seg_len * 0.92, 0.035, 0.055), mahogany, rot_xyz=(0.0, -seg_ang, 0.0))
            for frac in (-0.25, 0.0, 0.25):
                bx = mx + (nx - cx) * frac
                bz = mz + (nz - cz) * frac
                mb.add_box((bx, -0.42, bz), (0.032, 0.22, 0.032), vermilion, rot_xyz=(0.0, -seg_ang, 0.0))

    # Central decorative wooden lantern hanging beneath eaves
    mb.add_cylinder((0.0, 0.08, 0.0), 0.12, 0.12, 0.20, (0.98, 0.78, 0.34), segs=6, smooth=False)
    mb.add_cylinder((0.0, 0.22, 0.0), 0.015, 0.015, 0.18, gold, segs=8)

    # Lower hexagonal pagoda roof tier + 6 flush upturned flying eaves ridges
    mb.add_cylinder((0.0, 0.42, 0.0), 1.18, 0.68, 0.22, jade_tile, segs=6, smooth=False)
    mb.add_cylinder((0.0, 0.31, 0.0), 1.12, 1.16, 0.05, mahogany, segs=6, smooth=False)
    for k in range(6):
        ang = k * math.pi / 3.0
        # Ridge runs along slope from (r=0.68, y=0.53) down to (r=1.18, y=0.31)
        rx, rz = 0.93 * math.cos(ang), 0.93 * math.sin(ang)
        mb.add_box((rx, 0.435, rz), (0.56, 0.042, 0.042), jade_tile_dark, rot_xyz=(0.0, -ang, -0.41))
        # Upturned flying eaves wing tip (飞檐翘角) anchored directly at corner (r=1.18, y=0.32)
        tx, tz = 1.17 * math.cos(ang), 1.17 * math.sin(ang)
        mb.add_box((tx, 0.355, tz), (0.18, 0.040, 0.048), gold, rot_xyz=(0.0, -ang, 0.36))

    # Recessed upper clerestory drum between double eaves
    mb.add_cylinder((0.0, 0.59, 0.0), 0.56, 0.56, 0.16, vermilion, segs=6, smooth=False)
    mb.add_cylinder((0.0, 0.59, 0.0), 0.59, 0.59, 0.04, gold, segs=6, smooth=False)

    # Upper steep hexagonal roof tier + flush corner tips + golden lotus spire finial
    mb.add_cylinder((0.0, 0.84, 0.0), 0.90, 0.12, 0.38, jade_tile, segs=6, smooth=False)
    for k in range(6):
        ang = k * math.pi / 3.0
        # Upper ridge runs along slope from (r=0.14, y=1.03) down to (r=0.90, y=0.65)
        rx, rz = 0.52 * math.cos(ang), 0.52 * math.sin(ang)
        mb.add_box((rx, 0.855, rz), (0.84, 0.038, 0.038), jade_tile_dark, rot_xyz=(0.0, -ang, -0.46))
        tx, tz = 0.89 * math.cos(ang), 0.89 * math.sin(ang)
        mb.add_box((tx, 0.685, tz), (0.16, 0.036, 0.044), gold, rot_xyz=(0.0, -ang, 0.42))

    # Golden pagoda finial spire (宝顶)
    mb.add_cylinder((0.0, 1.07, 0.0), 0.16, 0.08, 0.10, gold, segs=12, smooth=False)
    add_sphere(mb, (0.0, 1.18, 0.0), 0.095, gold, u_segs=16, v_segs=10)
    add_cone(mb, (0.0, 1.32, 0.0), 0.055, 0.18, gold, segs=12, smooth=True)

    return mb, 0.34, 0.42, (0.20, 0.48, -0.09)


def build_model_18_ring_light_stage() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Minimalist modern circular display stage framed by a luminous studio ring light."""
    mb = MeshBuilder()
    slate = (0.16, 0.18, 0.23)
    charcoal = (0.10, 0.11, 0.15)
    cream = (0.92, 0.90, 0.87)
    gold = (0.92, 0.76, 0.38)
    led_glow = (1.00, 0.97, 0.90)

    # Stepped circular studio display podium (three cleanly stacked, zero-overlap tiers)
    mb.add_cylinder((0.0, -0.82, 0.0), 1.24, 1.22, 0.16, slate, segs=52)
    mb.add_torus((0.0, -0.74, 0.0), major_r=1.22, minor_r=0.018, color=gold, u_segs=52, v_segs=10)
    mb.add_cylinder((0.0, -0.60, 0.0), 0.88, 0.88, 0.24, cream, segs=52)
    mb.add_torus((0.0, -0.48, 0.0), major_r=0.88, minor_r=0.022, color=gold, u_segs=52, v_segs=10)
    # Raised dark obsidian velvet display stage platter cleanly above cream tier (y=-0.46..-0.36)
    mb.add_cylinder((0.0, -0.41, 0.0), 0.66, 0.64, 0.10, charcoal, segs=48)
    mb.add_torus((0.0, -0.36, 0.0), major_r=0.64, minor_r=0.015, color=gold, u_segs=48, v_segs=10)

    # Rear metallic support stanchion & dual curved bracket arms holding the elevated ring light
    mb.add_cylinder((0.0, -0.46, -0.68), 0.13, 0.10, 0.56, charcoal, segs=24)
    mb.add_box((-0.60, -0.08, -0.58), (0.085, 0.88, 0.09), slate, rot_xyz=(0.0, 0.0, 0.30))
    mb.add_box((0.60, -0.08, -0.58), (0.085, 0.88, 0.09), slate, rot_xyz=(0.0, 0.0, -0.30))
    # Side metallic swivel clamps
    mb.add_cylinder((-0.88, 0.48, -0.54), 0.072, 0.072, 0.14, gold, segs=18, rot_xyz=(0.0, 0.0, math.pi / 2))
    mb.add_cylinder((0.88, 0.48, -0.54), 0.072, 0.072, 0.14, gold, segs=18, rot_xyz=(0.0, 0.0, math.pi / 2))

    # Grand Studio Ring Light elevated cleanly above podium: outer metal housing + luminous front LED diffuser ring
    mb.add_torus((0.0, 0.50, -0.56), major_r=0.86, minor_r=0.084, color=charcoal, u_segs=56, v_segs=18, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_torus((0.0, 0.50, -0.47), major_r=0.84, minor_r=0.056, color=led_glow, u_segs=56, v_segs=16, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_torus((0.0, 0.50, -0.63), major_r=0.86, minor_r=0.022, color=gold, u_segs=56, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))

    # Minimalist sculptural flanking stage props (low architectural cylinder & stepped prism)
    mb.add_cylinder((-0.94, -0.60, 0.36), 0.18, 0.18, 0.26, cream, segs=32)
    mb.add_box((0.94, -0.64, 0.34), (0.26, 0.18, 0.26), (0.82, 0.79, 0.74), rot_xyz=(0.0, 0.35, 0.0))

    return mb, 0.62, 0.26, (0.20, 0.38, -0.07)


def build_model_19_crystal_obelisk() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Faceted sapphire-cyan crystal energy obelisk on an ancient rune pedestal."""
    mb = MeshBuilder()
    obsidian = (0.12, 0.14, 0.19)
    stone = (0.22, 0.26, 0.34)
    gold = (0.94, 0.76, 0.32)
    crys_deep = (0.08, 0.62, 0.88)
    crys_bright = (0.26, 0.92, 0.98)
    crys_core = (0.68, 0.98, 1.00)

    # Stepped octagonal/square dark obsidian ritual plinth
    mb.add_cylinder((0.0, -0.84, 0.0), 0.96, 0.88, 0.16, obsidian, segs=8, smooth=False)
    mb.add_cylinder((0.0, -0.69, 0.0), 0.72, 0.66, 0.14, stone, segs=4, rot_xyz=(0.0, math.pi / 4, 0.0), smooth=False)
    # Glowing cyan inlay band around pedestal
    mb.add_cylinder((0.0, -0.60, 0.0), 0.69, 0.69, 0.036, crys_bright, segs=4, rot_xyz=(0.0, math.pi / 4, 0.0), smooth=False)

    # 4 dark corner obelisk anchor pylons with gold caps
    for k in range(4):
        ang = k * math.pi / 2.0 + math.pi / 4.0
        px, pz = 0.64 * math.cos(ang), 0.64 * math.sin(ang)
        mb.add_cylinder((px, -0.50, pz), 0.09, 0.06, 0.44, obsidian, segs=4, rot_xyz=(0.0, ang, 0.0), smooth=False)
        add_cone(mb, (px, -0.22, pz), 0.065, 0.12, gold, segs=4, rot_xyz=(0.0, ang, 0.0), smooth=False)

    # Central towering tapered 4-sided crystal obelisk shaft + radiant pyramidal capstone
    mb.add_cylinder((0.0, 0.18, 0.0), 0.34, 0.20, 1.48, crys_deep, segs=4, rot_xyz=(0.0, math.pi / 4, 0.0), smooth=False)
    add_cone(mb, (0.0, 1.12, 0.0), 0.20, 0.40, crys_core, segs=4, rot_xyz=(0.0, math.pi / 4, 0.0), smooth=False)

    # Luminous recessed energy collar bands along the obelisk shaft
    for y_band, r_band, col_b in [(-0.26, 0.32, gold), (0.14, 0.28, crys_core), (0.54, 0.24, gold)]:
        mb.add_cylinder((0.0, y_band, 0.0), r_band, r_band, 0.052, col_b, segs=4, rot_xyz=(0.0, math.pi / 4, 0.0), smooth=False)

    # 4 angled satellite crystal prisms radiating outward from pedestal
    for k in range(4):
        ang = k * math.pi / 2.0
        sx, sz = 0.44 * math.cos(ang), 0.44 * math.sin(ang)
        rx = -0.34 * math.sin(ang)
        rz = 0.34 * math.cos(ang)
        mb.add_crystal_prism((sx, -0.34, sz), radius=0.11, body_h=0.42, tip_h=0.22, color=crys_bright, sides=6, rot_xyz=(rx, ang, rz))

    # Dual tilted levitating arcane halo rings around upper obelisk
    mb.add_torus((0.0, 0.44, 0.0), major_r=0.58, minor_r=0.022, color=crys_bright, u_segs=44, v_segs=10, rot_xyz=(0.48, 0.2, 0.32))
    mb.add_torus((0.0, 0.52, 0.0), major_r=0.46, minor_r=0.018, color=gold, u_segs=44, v_segs=10, rot_xyz=(-0.54, -0.3, -0.26))

    return mb, 0.58, 0.16, (0.18, 0.50, -0.09)


def build_model_20_cinema_camera_prop() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Vintage 35mm motion-picture cinema camera with dual film magazines & matte box."""
    mb = MeshBuilder()
    body_dark = (0.14, 0.15, 0.18)
    gunmetal = (0.26, 0.29, 0.34)
    silver = (0.82, 0.85, 0.89)
    brass = (0.90, 0.72, 0.28)
    lens_glass = (0.14, 0.48, 0.78)
    accent_red = (0.84, 0.18, 0.20)

    # Main classic boxy camera chassis (oriented facing +X so side profile + lens read cleanly at 3/4 view)
    mb.add_box((0.0, 0.0, 0.0), (0.96, 0.62, 0.52), body_dark)
    # Recessed side film gate door plate + chrome trim bars on +Z & -Z sides
    for sz in (-0.27, 0.27):
        mb.add_box((-0.04, 0.0, sz), (0.74, 0.46, 0.03), gunmetal)
        mb.add_box((-0.04, 0.22, sz * 1.04), (0.76, 0.032, 0.024), silver)
        mb.add_box((-0.04, -0.22, sz * 1.04), (0.76, 0.032, 0.024), silver)
    # Side manual hand-crank arm + brass handle on +Z side
    mb.add_cylinder((0.14, -0.04, 0.32), 0.055, 0.055, 0.09, silver, segs=18, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_box((0.14, -0.18, 0.37), (0.048, 0.30, 0.028), silver)
    mb.add_cylinder((0.14, -0.30, 0.44), 0.032, 0.036, 0.14, brass, segs=16, rot_xyz=(math.pi / 2, 0.0, 0.0))

    # Iconic dual top circular 35mm film magazine drums (front & rear reels)
    for mx, neck_rot in [(-0.32, 0.22), (0.30, -0.22)]:
        # Angled magazine neck bridge
        mb.add_box((mx * 0.72, 0.38, 0.0), (0.18, 0.22, 0.20), gunmetal, rot_xyz=(0.0, 0.0, neck_rot))
        # Circular film reel canister drum
        mb.add_cylinder((mx, 0.66, 0.0), 0.30, 0.30, 0.22, body_dark, segs=36, rot_xyz=(math.pi / 2, 0.0, 0.0))
        mb.add_torus((mx, 0.66, 0.11), major_r=0.28, minor_r=0.020, color=silver, u_segs=36, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))
        mb.add_torus((mx, 0.66, -0.11), major_r=0.28, minor_r=0.020, color=silver, u_segs=36, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))
        # Coaxial metallic spindle hub & red lock cap
        mb.add_cylinder((mx, 0.66, 0.0), 0.095, 0.095, 0.26, silver, segs=20, rot_xyz=(math.pi / 2, 0.0, 0.0))
        mb.add_cylinder((mx, 0.66, 0.0), 0.042, 0.042, 0.29, accent_red, segs=16, rot_xyz=(math.pi / 2, 0.0, 0.0))

    # Multi-stage cinema prime lens turret projecting toward +X
    mb.add_cylinder((0.52, 0.02, 0.0), 0.22, 0.22, 0.10, silver, segs=28, rot_xyz=(0.0, 0.0, math.pi / 2))
    mb.add_cylinder((0.68, 0.02, 0.0), 0.155, 0.175, 0.24, body_dark, segs=28, rot_xyz=(0.0, 0.0, math.pi / 2))
    # Brushed silver focus gear ring
    mb.add_cylinder((0.72, 0.02, 0.0), 0.185, 0.185, 0.065, silver, segs=28, rot_xyz=(0.0, 0.0, math.pi / 2))
    # Coated deep sapphire front objective lens glass
    mb.add_cylinder((0.81, 0.02, 0.0), 0.145, 0.145, 0.03, lens_glass, segs=28, rot_xyz=(0.0, 0.0, math.pi / 2))
    # Flared rectangular cinema matte box hood around front lens (+X = 0.90)
    mb.add_box((0.92, 0.24, 0.0), (0.20, 0.035, 0.48), body_dark, rot_xyz=(0.0, 0.0, 0.18))
    mb.add_box((0.92, -0.20, 0.0), (0.20, 0.035, 0.48), body_dark, rot_xyz=(0.0, 0.0, -0.18))
    mb.add_box((0.92, 0.02, 0.24), (0.20, 0.44, 0.035), body_dark, rot_xyz=(0.0, -0.16, 0.0))
    mb.add_box((0.92, 0.02, -0.24), (0.20, 0.44, 0.035), body_dark, rot_xyz=(0.0, 0.16, 0.0))
    # Twin chrome matte-box support rods underneath
    for sz in (-0.12, 0.12):
        mb.add_cylinder((0.68, -0.26, sz), 0.018, 0.018, 0.56, silver, segs=12, rot_xyz=(0.0, 0.0, math.pi / 2))

    # Rear optical viewfinder tube + flared rubber eyecup (-X side)
    mb.add_cylinder((-0.62, 0.10, 0.12), 0.055, 0.048, 0.30, gunmetal, segs=18, rot_xyz=(0.0, 0.0, math.pi / 2))
    mb.add_cylinder((-0.80, 0.10, 0.12), 0.095, 0.052, 0.10, body_dark, segs=20, rot_xyz=(0.0, 0.0, math.pi / 2))

    # Studio dovetail baseplate & quick-release tripod pedestal
    mb.add_box((0.04, -0.37, 0.0), (0.88, 0.10, 0.44), gunmetal)
    mb.add_cylinder((0.0, -0.50, 0.0), 0.26, 0.22, 0.18, body_dark, segs=24)
    mb.add_box((-0.34, -0.50, 0.0), (0.48, 0.045, 0.045), silver, rot_xyz=(0.0, 0.0, 0.22))

    return mb, 0.74, 0.26, (0.22, -0.56, 0.0)


def build_model_21_island_lighthouse() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Coastal cliff island diorama with red-and-white striped lighthouse & keeper cottage."""
    mb = MeshBuilder()
    ocean = (0.12, 0.46, 0.64)
    foam = (0.80, 0.91, 0.95)
    rock_dark = (0.30, 0.31, 0.34)
    rock_mid = (0.44, 0.44, 0.46)
    grass = (0.28, 0.56, 0.32)
    white = (0.94, 0.94, 0.92)
    crimson = (0.82, 0.18, 0.18)
    iron = (0.16, 0.18, 0.22)
    lantern_glow = (1.00, 0.88, 0.42)
    terracotta = (0.74, 0.30, 0.20)

    # Circular turquoise ocean base + subtle white surf collar around rocky island
    mb.add_cylinder((0.0, -0.78, 0.0), 1.32, 1.32, 0.10, ocean, segs=44)
    mb.add_cylinder((0.0, -0.72, 0.0), 1.02, 0.98, 0.04, foam, segs=14, smooth=False)

    # Multi-tiered faceted coastal cliff island mound + green grass crest
    mb.add_cylinder((-0.02, -0.56, 0.0), 0.94, 0.78, 0.30, rock_dark, segs=11, smooth=False)
    mb.add_cylinder((0.04, -0.34, -0.02), 0.76, 0.62, 0.22, rock_mid, segs=9, smooth=False)
    mb.add_cylinder((0.04, -0.21, -0.02), 0.62, 0.56, 0.07, grass, segs=12, smooth=False)
    # Extra coastal rock outcrops on left/front slope
    mb.add_cylinder((-0.66, -0.58, 0.34), 0.28, 0.14, 0.30, rock_dark, segs=7, smooth=False)
    mb.add_cylinder((0.64, -0.60, -0.32), 0.26, 0.12, 0.28, rock_mid, segs=7, smooth=False)

    # Iconic red-and-white striped tapered cylindrical lighthouse tower (stacked non-overlapping drums)
    lx, lz = -0.14, -0.06
    segments = [
        (-0.08, 0.25, 0.23, 0.20, white),
        (0.12, 0.23, 0.21, 0.20, crimson),
        (0.32, 0.21, 0.19, 0.20, white),
        (0.52, 0.19, 0.175, 0.20, crimson),
        (0.72, 0.175, 0.16, 0.20, white),
    ]
    for cy, rb, rt, h_seg, col in segments:
        mb.add_cylinder((lx, cy, lz), rb, rt, h_seg, col, segs=28)

    # Gallery walkway deck & perimeter iron railing ring + 10 stanchion posts
    mb.add_cylinder((lx, 0.85, lz), 0.25, 0.25, 0.06, iron, segs=28)
    mb.add_torus((lx, 0.97, lz), major_r=0.235, minor_r=0.012, color=iron, u_segs=28, v_segs=8)
    for k in range(10):
        ang = k * 2 * math.pi / 10.0
        px, pz = lx + 0.235 * math.cos(ang), lz + 0.235 * math.sin(ang)
        mb.add_cylinder((px, 0.92, pz), 0.009, 0.009, 0.11, iron, segs=8)

    # Glowing golden Fresnel lantern room + 6 dark vertical window mullions
    mb.add_cylinder((lx, 1.00, lz), 0.155, 0.155, 0.22, lantern_glow, segs=24)
    for k in range(6):
        ang = k * math.pi / 3.0
        mx, mz = lx + 0.162 * math.cos(ang), lz + 0.162 * math.sin(ang)
        mb.add_cylinder((mx, 1.00, mz), 0.012, 0.012, 0.23, iron, segs=8)

    # Red cupola dome roof + brass lightning spire
    add_cone(mb, (lx, 1.22, lz), 0.195, 0.22, crimson, segs=24, smooth=True)
    add_sphere(mb, (lx, 1.34, lz), 0.036, (0.94, 0.78, 0.30), u_segs=12, v_segs=8)
    mb.add_cylinder((lx, 1.44, lz), 0.010, 0.004, 0.16, iron, segs=8)

    # Quaint whitewashed keeper's cottage beside the lighthouse with pitched terracotta roof
    cx, cz = 0.28, 0.10
    mb.add_box((cx, -0.07, cz), (0.36, 0.22, 0.26), white)
    # Pitched triangular roof prism (extruded along Z)
    roof_tri = [(-0.22, 0.0), (0.22, 0.0), (0.0, 0.16)]
    mb.add_extruded_polygon(roof_tri, depth=0.30, color=terracotta, center=(cx, 0.04, cz))
    # Tiny brick chimney + warm lit cottage window
    mb.add_box((cx + 0.10, 0.14, cz - 0.06), (0.055, 0.14, 0.055), rock_mid)
    mb.add_box((cx, -0.06, cz + 0.135), (0.08, 0.08, 0.014), lantern_glow)

    return mb, 0.24, 0.56, (0.26, 0.46, -0.11)


def build_model_22_holo_pedestal() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Sci-fi holographic levitating multi-tier showcase pedestal."""
    mb = MeshBuilder()
    titanium = (0.16, 0.19, 0.25)
    armor = (0.30, 0.35, 0.44)
    cyan = (0.06, 0.92, 1.00)
    violet = (0.76, 0.30, 1.00)
    holo_glass = (0.18, 0.72, 0.88)

    # Heavy chamfered hexagonal emitter base housing
    mb.add_cylinder((0.0, -0.78, 0.0), 1.06, 0.96, 0.18, titanium, segs=6, smooth=False)
    mb.add_cylinder((0.0, -0.64, 0.0), 0.84, 0.78, 0.12, armor, segs=6, smooth=False)
    mb.add_torus((0.0, -0.58, 0.0), major_r=0.80, minor_r=0.022, color=cyan, u_segs=48, v_segs=10)

    # 6 perimeter angled holographic projector emitter pods around base
    for k in range(6):
        ang = k * math.pi / 3.0
        px, pz = 0.88 * math.cos(ang), 0.88 * math.sin(ang)
        mb.add_box((px, -0.62, pz), (0.18, 0.18, 0.14), titanium, rot_xyz=(0.0, -ang, 0.32))
        ex, ez = 0.81 * math.cos(ang), 0.81 * math.sin(ang)
        mb.add_box((ex, -0.54, ez), (0.09, 0.036, 0.09), cyan, rot_xyz=(0.0, -ang, 0.32))

    # Central floating projector core column (hovering cleanly above base)
    mb.add_cylinder((0.0, -0.34, 0.0), 0.24, 0.16, 0.36, titanium, segs=12, smooth=False)
    mb.add_torus((0.0, -0.34, 0.0), major_r=0.30, minor_r=0.018, color=violet, u_segs=36, v_segs=10)

    # Mid-level levitating dark circular display stage + glowing cyan ring
    mb.add_cylinder((0.0, -0.06, 0.0), 0.68, 0.74, 0.09, titanium, segs=36)
    mb.add_torus((0.0, -0.02, 0.0), major_r=0.75, minor_r=0.026, color=cyan, u_segs=48, v_segs=12)

    # Upper floating hexagonal holographic showcase platter
    mb.add_cylinder((0.0, 0.28, 0.0), 0.52, 0.54, 0.06, holo_glass, segs=6, smooth=False)
    mb.add_torus((0.0, 0.31, 0.0), major_r=0.56, minor_r=0.018, color=cyan, u_segs=42, v_segs=10)

    # Twin counter-tilted sci-fi holographic projection rings hovering above platter
    mb.add_torus((0.0, 0.66, 0.0), major_r=0.68, minor_r=0.018, color=cyan, u_segs=48, v_segs=10, rot_xyz=(0.30, 0.2, 0.22))
    mb.add_torus((0.0, 0.72, 0.0), major_r=0.58, minor_r=0.016, color=violet, u_segs=48, v_segs=10, rot_xyz=(-0.34, -0.2, -0.24))

    # 3 floating vertical holographic corner reticle pillars framing the showcase volume
    for k in range(3):
        ang = k * (2 * math.pi / 3.0) + math.pi / 6.0
        rx, rz = 0.72 * math.cos(ang), 0.72 * math.sin(ang)
        mb.add_box((rx, 0.68, rz), (0.032, 0.42, 0.065), cyan, rot_xyz=(0.0, -ang, 0.0))
        mb.add_box((rx * 0.94, 0.89, rz * 0.94), (0.12, 0.032, 0.055), violet, rot_xyz=(0.0, -ang, 0.0))
        mb.add_box((rx * 0.94, 0.47, rz * 0.94), (0.12, 0.032, 0.055), violet, rot_xyz=(0.0, -ang, 0.0))

    return mb, 0.76, 0.22, (0.28, 0.46, -0.12)


def build_v4_3d_models() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("model_17_古风飞檐亭台微缩_AncientPavilion", build_model_17_ancient_pavilion),
        ("model_18_现代环形灯极简展台_RingLightStage", build_model_18_ring_light_stage),
        ("model_19_水晶能量方尖碑_CrystalObelisk", build_model_19_crystal_obelisk),
        ("model_20_复古电影胶片机道具_CinemaCameraProp", build_model_20_cinema_camera_prop),
        ("model_21_海岛悬崖灯塔微缩_IslandLighthouse", build_model_21_island_lighthouse),
        ("model_22_全息悬浮多层展示台_HoloPedestal", build_model_22_holo_pedestal),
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
        render_preview_png(png_p, pos, nrm, col, idx, cam_rot=cam_rot)
        print(f"[OK] {stem}: {len(pos)} verts, {len(idx)//3} tris -> .glb ({glb_p.stat().st_size//1024} KB) + .obj/.mtl + preview.png")


# ==================== 2. 8 NEW TEXT-FREE RGBA PNG OVERLAYS (ui_27..ui_34) ====================


def build_ui_27_golden_spiral_guide() -> None:
    """1920x1080 Golden Ratio spiral & Fibonacci composition guide (strictly text-free RGBA)."""
    w, h = 1920, 1080
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    phi = (1.0 + math.sqrt(5.0)) / 2.0
    # Outer golden rectangle centered inside 1920x1080
    gh = 1000.0 * S
    gw = gh * phi
    x0 = (W - gw) * 0.5
    y0 = (H - gh) * 0.5
    x1 = x0 + gw
    y1 = y0 + gh

    # Collect Fibonacci subdivision lines & quarter-circle spiral arcs
    sub_lines: list[tuple[float, float, float, float]] = []
    arcs: list[tuple[tuple[float, float, float, float], float, float]] = []
    rx0, ry0, rx1, ry1 = x0, y0, x1, y1
    for step in range(9):
        rw, rh = rx1 - rx0, ry1 - ry0
        d_mod = step % 4
        if d_mod == 0:
            # Square on LEFT (side = rh); spiral from bottom-left to top-right around bottom-right corner
            s = rh
            sub_lines.append((rx0 + s, ry0, rx0 + s, ry1))
            cx, cy = rx0 + s, ry1
            arcs.append(((cx - s, cy - s, cx + s, cy + s), 180.0, 270.0))
            rx0 += s
        elif d_mod == 1:
            # Square on TOP (side = rw); spiral from top-left to bottom-right around bottom-left corner
            s = rw
            sub_lines.append((rx0, ry0 + s, rx1, ry0 + s))
            cx, cy = rx0, ry0 + s
            arcs.append(((cx - s, cy - s, cx + s, cy + s), 270.0, 360.0))
            ry0 += s
        elif d_mod == 2:
            # Square on RIGHT (side = rh); spiral from top-right to bottom-left around top-left corner
            s = rh
            sub_lines.append((rx1 - s, ry0, rx1 - s, ry1))
            cx, cy = rx1 - s, ry0
            arcs.append(((cx - s, cy - s, cx + s, cy + s), 0.0, 90.0))
            rx1 -= s
        else:
            # Square on BOTTOM (side = rw); spiral from bottom-right to top-left around top-right corner
            s = rw
            sub_lines.append((rx0, ry1 - s, rx1, ry1 - s))
            cx, cy = rx1, ry1 - s
            arcs.append(((cx - s, cy - s, cx + s, cy + s), 90.0, 180.0))
            ry1 -= s

    eye_x, eye_y = 0.5 * (rx0 + rx1), 0.5 * (ry0 + ry1)

    # Soft dark contrast shadow so golden guide reads clearly on bright & dark footage
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rectangle((x0, y0, x1, y1), outline=(0, 0, 0, 155), width=8)
    for ln in sub_lines:
        sd.line(ln, fill=(0, 0, 0, 120), width=6)
    for bbox, a0, a1 in arcs:
        sd.arc(bbox, start=a0, end=a1, fill=(0, 0, 0, 190), width=14)
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    canvas.alpha_composite(shadow)

    # Warm glow under the spiral curve
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for bbox, a0, a1 in arcs:
        gd.arc(bbox, start=a0, end=a1, fill=(255, 206, 92, 165), width=16)
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    canvas.alpha_composite(glow)

    d = ImageDraw.Draw(canvas)
    gold_main = (255, 226, 138, 245)
    gold_grid = (248, 214, 126, 155)
    gold_soft = (245, 218, 148, 82)

    # Subtle full-frame Phi rule-of-thirds / golden-mean lines (0.382 / 0.618)
    for f in (0.381966, 0.618034):
        d.line((W * f, 0, W * f, H), fill=gold_soft, width=2)
        d.line((0, H * f, W, H * f), fill=gold_soft, width=2)

    # Golden rectangle frame & Fibonacci square dividers
    d.rectangle((x0, y0, x1, y1), outline=gold_grid, width=4)
    for ln in sub_lines:
        d.line(ln, fill=gold_grid, width=3)

    # Crisp primary golden spiral curve
    for bbox, a0, a1 in arcs:
        d.arc(bbox, start=a0, end=a1, fill=gold_main, width=7)

    # Focal eye-point concentric target reticle
    for rad, wd, alp in [(36, 4, 240), (16, 3, 255)]:
        d.ellipse((eye_x - rad, eye_y - rad, eye_x + rad, eye_y + rad), outline=(255, 232, 154, alp), width=wd)
    d.ellipse((eye_x - 5, eye_y - 5, eye_x + 5, eye_y + 5), fill=(255, 246, 208, 255))
    d.line((eye_x - 56, eye_y, eye_x - 20, eye_y), fill=gold_main, width=3)
    d.line((eye_x + 20, eye_y, eye_x + 56, eye_y), fill=gold_main, width=3)
    d.line((eye_x, eye_y - 56, eye_x, eye_y - 20), fill=gold_main, width=3)
    d.line((eye_x, eye_y + 20, eye_x, eye_y + 56), fill=gold_main, width=3)

    # Minimalist corner brackets on full 16:9 canvas
    m, L = 44 * S, 42 * S
    for sx, sy, dx, dy in [(m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
        d.line((sx, sy, sx + dx * L, sy), fill=gold_main, width=5)
        d.line((sx, sy, sx, sy + dy * L), fill=gold_main, width=5)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_27_黄金螺旋构图参考线_1920x1080.png")


def build_ui_28_vertical_triple_filmstrip() -> None:
    """1080x1920 vertical 3-panel cinema 35mm filmstrip collage frame (RGBA, 3 clear viewports)."""
    w, h = 1080, 1920
    # Start with matte charcoal-black 35mm film stock base
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0] = 14
    arr[:, :, 1] = 15
    arr[:, :, 2] = 18
    arr[:, :, 3] = 248

    # Subtle authentic warm analog grain on the film frame rails
    rng = np.random.default_rng(2801)
    grain = rng.integers(-6, 7, size=(h, w, 1), dtype=np.int16)
    arr[:, :, :3] = np.clip(arr[:, :, :3].astype(np.int16) + grain, 0, 255).astype(np.uint8)

    img = Image.fromarray(arr, mode="RGBA")

    # Build alpha cutout mask for 3 large rounded cinema windows + authentic sprocket holes
    cut_mask = Image.new("L", (w, h), 255)
    cd = ImageDraw.Draw(cut_mask)

    # Three crisp vertical collage film frames (transparent inside)
    win_x0, win_x1 = 114, w - 114
    win_h = 548
    gaps = [86, 86 + win_h + 52, 86 + 2 * (win_h + 52)]  # 86..634, 686..1234, 1286..1834
    for wy0 in gaps:
        cd.rounded_rectangle((win_x0, wy0, win_x1, wy0 + win_h), radius=18, fill=0)

    # Authentic 35mm film sprocket holes along left and right edges (cut cleanly to transparent)
    hole_w, hole_h = 46, 30
    for sy in range(28, h - 36, 76):
        cd.rounded_rectangle((32, sy, 32 + hole_w, sy + hole_h), radius=7, fill=0)
        cd.rounded_rectangle((w - 32 - hole_w, sy, w - 32, sy + hole_h), radius=7, fill=0)

    # Apply cutout mask cleanly
    alpha_arr = np.array(img.getchannel("A"), dtype=np.float32) * (np.array(cut_mask, dtype=np.float32) / 255.0)
    img.putalpha(Image.fromarray(np.clip(alpha_arr, 0, 255).astype(np.uint8), mode="L"))

    # Add subtle vintage Kodak amber-gold inner frame rims & divider pip ornaments (zero text)
    d = ImageDraw.Draw(img)
    amber = (226, 178, 96, 170)
    amber_soft = (226, 178, 96, 85)
    for wy0 in gaps:
        d.rounded_rectangle((win_x0 - 3, wy0 - 3, win_x1 + 3, wy0 + win_h + 3), radius=20, outline=amber, width=2)
    # Subtle side rail lines & center geometric divider ticks
    d.line((96, 20, 96, h - 20), fill=amber_soft, width=2)
    d.line((w - 96, 20, w - 96, h - 20), fill=amber_soft, width=2)
    for dy in (gaps[0] + win_h + 26, gaps[1] + win_h + 26):
        d.line((w // 2 - 120, dy, w // 2 + 120, dy), fill=amber_soft, width=2)
        for dx in (-16, 0, 16):
            d.ellipse((w // 2 + dx - 3, dy - 3, w // 2 + dx + 3, dy + 3), fill=amber)

    img.save(OVERLAY_DIR / "ui_28_竖屏三格电影胶片拼贴框_1080x1920.png")


def build_ui_29_neon_speech_bubbles() -> None:
    """1080x640 sheet of 3 blank glowing neon dialogue bubbles (strictly text-free RGBA)."""
    w, h = 1080, 640
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def draw_neon_bubble(
        box: tuple[int, int, int, int],
        tail_pts: list[tuple[int, int]],
        c_fill_l: tuple[int, int, int, int],
        c_fill_r: tuple[int, int, int, int],
        c_glow: tuple[int, int, int],
        c_stroke: tuple[int, int, int, int],
        radius: int,
    ) -> None:
        x0, y0, x1, y1 = box
        bw, bh = x1 - x0, y1 - y0

        # Outer neon bloom
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.rounded_rectangle(box, radius=radius, outline=(*c_glow, 210), width=18)
        gd.polygon(tail_pts, outline=(*c_glow, 210), fill=(*c_glow, 110))
        glow = glow.filter(ImageFilter.GaussianBlur(24))
        canvas.alpha_composite(glow)

        # Dark translucent gradient bubble interior
        fill_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        grad = make_gradient_rect(bw, bh, c_fill_l, c_fill_r, horizontal=True)
        grad = apply_rounded_mask(grad, radius=radius)
        fill_layer.alpha_composite(grad, (x0, y0))
        fd = ImageDraw.Draw(fill_layer)
        fd.polygon(tail_pts, fill=c_fill_l)
        canvas.alpha_composite(fill_layer)

        # Crisp top inner glass highlight + neon double rim
        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle(box, radius=radius, outline=c_stroke, width=6)
        d.rounded_rectangle((x0 + 12, y0 + 12, x1 - 12, y1 - 12), radius=max(10, radius - 10), outline=(*c_glow, 110), width=2)
        d.line([tail_pts[0], tail_pts[1], tail_pts[2]], fill=c_stroke, width=6, joint="curve")
        # Subtle cyber corner accent bar (no text)
        d.line((x0 + 48, y0 + 22, x0 + 148, y0 + 22), fill=(255, 255, 255, 160), width=4)

    # Bubble 1 (top-left): Electric Cyan-Blue
    b1 = (56 * S, 46 * S, 512 * S, 260 * S)
    t1 = [(126 * S, 256 * S), (92 * S, 308 * S), (182 * S, 256 * S)]
    draw_neon_bubble(b1, t1, (8, 22, 42, 226), (14, 34, 62, 216), (0, 238, 255), (140, 252, 255, 255), 38 * S)

    # Bubble 2 (top-right): Neon Magenta-Violet
    b2 = (568 * S, 46 * S, 1024 * S, 260 * S)
    t2 = [(898 * S, 256 * S), (988 * S, 308 * S), (954 * S, 256 * S)]
    draw_neon_bubble(b2, t2, (34, 12, 48, 226), (52, 14, 56, 216), (232, 68, 255), (252, 168, 255, 255), 38 * S)

    # Bubble 3 (bottom-center wide callout): Warm Cyber Amber-Gold
    b3 = (150 * S, 360 * S, 930 * S, 562 * S)
    t3 = [(505 * S, 364 * S), (540 * S, 316 * S), (575 * S, 364 * S)]
    draw_neon_bubble(b3, t3, (34, 22, 10, 228), (52, 30, 12, 218), (255, 186, 48), (255, 232, 148, 255), 34 * S)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_29_霓虹发光空白对话气泡组_1080x640.png")


def build_ui_30_ancient_xuan_scroll() -> None:
    """1080x600 classical Chinese Xuan-paper horizontal scroll blank backdrop (RGBA, text-free)."""
    w, h = 1080, 600
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Scroll layout bounds
    sx0, sy0, sx1, sy1 = 106 * S, 92 * S, W - 106 * S, H - 92 * S
    sw, sh = sx1 - sx0, sy1 - sy0

    # Soft studio drop shadow behind scroll + wooden rollers
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rectangle((sx0 - 38 * S, sy0 - 16 * S, sx1 + 38 * S, sy1 + 26 * S), fill=(0, 0, 0, 130))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    canvas.alpha_composite(shadow)

    # Warm silk brocade backing (绫边)
    silk = make_gradient_rect(sw, sh, (216, 198, 162, 248), (206, 188, 150, 248), horizontal=False)
    canvas.alpha_composite(silk, (sx0, sy0))

    # Inner aged Xuan-paper sheet with gentle organic fiber texture
    px0, py0, px1, py1 = sx0 + 48 * S, sy0 + 34 * S, sx1 - 48 * S, sy1 - 34 * S
    pw, ph = px1 - px0, py1 - py0
    rng = np.random.default_rng(3009)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    # Subtle warm vignette toward edges of paper
    vx = ((xx / pw) - 0.5) * 2.0
    vy = ((yy / ph) - 0.5) * 2.0
    edge = np.clip((vx ** 2 + vy ** 2) * 0.45, 0.0, 1.0)
    fiber = rng.normal(0.0, 4.2, size=(ph, pw)).astype(np.float32)
    r = np.clip(248.0 - 14.0 * edge + fiber, 210, 255)
    g = np.clip(240.0 - 18.0 * edge + fiber * 0.9, 198, 252)
    b = np.clip(220.0 - 24.0 * edge + fiber * 0.8, 175, 238)
    a = np.full((ph, pw), 246.0, dtype=np.float32)
    paper = Image.fromarray(np.stack([r, g, b, a], axis=-1).astype(np.uint8), mode="RGBA")
    canvas.alpha_composite(paper, (px0, py0))

    d = ImageDraw.Draw(canvas)
    gold_line = (182, 142, 72, 235)
    cinnabar = (168, 52, 44, 195)
    # Classical double ruling lines & geometric cloud-fret corner squares (zero text!)
    d.rectangle((sx0 + 18 * S, sy0 + 14 * S, sx1 - 18 * S, sy1 - 14 * S), outline=gold_line, width=3)
    d.rectangle((px0, py0, px1, py1), outline=cinnabar, width=4)
    d.rectangle((px0 + 14, py0 + 14, px1 - 14, py1 - 14), outline=gold_line, width=2)

    # Geometric classical huiwen (回纹) corner L-flourishes inside Xuan-paper border
    for cx, cy, dx, dy in [(px0 + 28, py0 + 28, 1, 1), (px1 - 28, py0 + 28, -1, 1), (px0 + 28, py1 - 28, 1, -1), (px1 - 28, py1 - 28, -1, -1)]:
        pts = [
            (cx, cy + dy * 58), (cx, cy), (cx + dx * 58, cy),
            (cx + dx * 58, cy + dy * 28), (cx + dx * 28, cy + dy * 28),
            (cx + dx * 28, cy + dy * 44), (cx + dx * 44, cy + dy * 44),
        ]
        d.line(pts, fill=cinnabar, width=4)

    # Left & Right carved rosewood cylindrical scroll rollers with brass + jade finial endcaps
    for rx_center in (sx0 - 16 * S, sx1 + 16 * S):
        rw_half = 24 * S
        rod = make_gradient_rect(rw_half * 2, sh + 48 * S, (46, 22, 14, 255), (108, 56, 32, 255), horizontal=True)
        # Cylindrical specular shading across roller width
        rod_arr = np.array(rod, dtype=np.float32)
        u = np.linspace(-1.0, 1.0, rw_half * 2, dtype=np.float32)[None, :, None]
        shade = 0.55 + 0.55 * np.exp(-((u + 0.25) / 0.52) ** 2)
        rod_arr[:, :, :3] = np.clip(rod_arr[:, :, :3] * shade, 0, 255)
        rod = apply_rounded_mask(Image.fromarray(rod_arr.astype(np.uint8), mode="RGBA"), radius=12 * S)
        canvas.alpha_composite(rod, (rx_center - rw_half, sy0 - 24 * S))

        # Top and bottom antique brass collar + turned celadon-jade finial knobs
        for fy, dy_dir in [(sy0 - 26 * S, -1), (sy1 + 26 * S, 1)]:
            # Brass ferrule ring
            by0 = min(fy, fy + dy_dir * 16 * S)
            by1 = max(fy, fy + dy_dir * 16 * S)
            d.rounded_rectangle((rx_center - rw_half - 4, by0, rx_center + rw_half + 4, by1), radius=6, fill=(214, 174, 88, 255), outline=(138, 102, 36, 255), width=3)
            # Turned jade end-cap knob
            jy0 = min(fy + dy_dir * 16 * S, fy + dy_dir * 48 * S)
            jy1 = max(fy + dy_dir * 16 * S, fy + dy_dir * 48 * S)
            d.rounded_rectangle((rx_center - 16 * S, jy0, rx_center + 16 * S, jy1), radius=12 * S, fill=(76, 152, 130, 255), outline=(176, 226, 206, 235), width=3)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_30_古风宣纸卷轴空白底板_1080x600.png")


def build_ui_31_holo_data_hud_frame() -> None:
    """1920x1080 futuristic sci-fi holographic blank HUD/data panel frame (RGBA, text-free)."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cyan = (0, 238, 255, 240)
    cyan_mid = (0, 210, 245, 140)
    indigo = (128, 92, 255, 220)
    glass_dark = (8, 20, 38, 156)

    # Outer cyan glow layer
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    # Main chamfered outer HUD viewport outline
    m_x, m_y, ch = 46, 40, 34
    outer_poly = [
        (m_x + ch, m_y), (w - m_x - ch, m_y), (w - m_x, m_y + ch),
        (w - m_x, h - m_y - ch), (w - m_x - ch, h - m_y), (m_x + ch, h - m_y),
        (m_x, h - m_y - ch), (m_x, m_y + ch),
    ]
    gd.polygon(outer_poly, outline=(0, 235, 255, 185), width=10)
    # Side floating telemetry card outlines
    gd.rounded_rectangle((74, 156, 366, 368), radius=14, outline=(0, 235, 255, 165), width=8)
    gd.rounded_rectangle((w - 366, 156, w - 74, 368), radius=14, outline=(136, 94, 255, 165), width=8)
    gd.rounded_rectangle((74, h - 246, 470, h - 80), radius=14, outline=(0, 235, 255, 165), width=8)
    gd.rounded_rectangle((w - 470, h - 246, w - 74, h - 80), radius=14, outline=(136, 94, 255, 165), width=8)
    glow = glow.filter(ImageFilter.GaussianBlur(12))
    img.alpha_composite(glow)

    d = ImageDraw.Draw(img)
    # Crisp outer holographic viewport frame
    d.polygon(outer_poly, outline=cyan, width=3)

    # Top centered sleek trapezoidal header status bar (blank, ready for title)
    hdr = [(w // 2 - 320, m_y), (w // 2 + 320, m_y), (w // 2 + 286, m_y + 44), (w // 2 - 286, m_y + 44)]
    d.polygon(hdr, fill=(10, 26, 48, 210), outline=cyan, width=2)
    # Minimalist glowing geometric segments on left/right of header
    for side in (-1, 1):
        for k in range(5):
            bx = w // 2 + side * (350 + k * 24)
            d.rectangle((bx - 6, m_y + 12, bx + 6, m_y + 28), fill=(0, 238, 255, 220 - k * 32))

    # Four blank frosted cyber telemetry sub-panel boxes in corners (center stays 100% transparent!)
    panels = [
        (74, 156, 366, 368, cyan),
        (w - 366, 156, w - 74, 368, indigo),
        (74, h - 246, 470, h - 80, cyan),
        (w - 470, h - 246, w - 74, h - 80, indigo),
    ]
    for px0, py0, px1, py1, col in panels:
        d.rounded_rectangle((px0, py0, px1, py1), radius=14, fill=glass_dark, outline=col, width=2)
        # Sleek header accent strip inside each blank card (zero text)
        d.line((px0 + 18, py0 + 28, px1 - 18, py0 + 28), fill=(col[0], col[1], col[2], 125), width=2)
        d.rectangle((px0 + 18, py0 + 12, px0 + 62, py0 + 20), fill=col)
        for k in range(3):
            dx = px1 - 26 - k * 14
            d.ellipse((dx - 3, py0 + 13, dx + 3, py0 + 19), fill=col)

    # Bottom calibrated tick ruler bar along bottom margin
    by = h - m_y - 16
    d.line((540, by, w - 540, by), fill=cyan_mid, width=2)
    for tx in range(560, w - 559, 28):
        th = 14 if (tx - 560) % 140 == 0 else 7
        d.line((tx, by - th, tx, by), fill=cyan if th == 14 else cyan_mid, width=2)

    # Subtle side vertical reticle arcs framing the transparent center stage
    d.arc((410, 210, 1510, 870), start=155, end=205, fill=cyan_mid, width=3)
    d.arc((410, 210, 1510, 870), start=-25, end=25, fill=(136, 94, 255, 145), width=3)

    img.save(OVERLAY_DIR / "ui_31_科技全息空白数据面板框_1920x1080.png")


def build_ui_32_warm_sun_optical_flare() -> None:
    """1920x1080 cinematic top-right warm sunlight optical lens flare & anamorphic streak (RGBA)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # Primary radiant afternoon sun source tucked near top-right corner (1820, 72)
    sx, sy = 1835.0, 68.0
    dx, dy = xx - sx, yy - sy
    dist_sun = np.sqrt((dx / 860.0) ** 2 + (dy / 640.0) ** 2)
    sun_bloom = np.clip(1.0 - dist_sun, 0.0, 1.0) ** 2.15
    sun_core = np.exp(-((dx / 190.0) ** 2 + (dy / 160.0) ** 2))

    # Crisp radial sunburst rays emanating softly from top-right
    ang = np.arctan2(dy, dx)
    rays = (0.5 + 0.5 * np.cos(ang * 12.0 + 0.4)) ** 3.2 * np.clip(1.0 - np.sqrt(dx * dx + dy * dy) / 1080.0, 0.0, 1.0) ** 1.6

    # Horizontal warm anamorphic optical streak across upper-right sky
    streak = np.exp(-((dy / 26.0) ** 2)) * np.exp(-((dx / 980.0) ** 2)) * 0.65

    # Diagonal lens-flare chain toward bottom-left (through screen center (960, 540))
    # Parametric line from sun (1835, 68) through center (960, 540) to (85, 1012)
    orbs_r = np.zeros((h, w), dtype=np.float32)
    orbs_g = np.zeros((h, w), dtype=np.float32)
    orbs_b = np.zeros((h, w), dtype=np.float32)
    orbs_a = np.zeros((h, w), dtype=np.float32)
    flare_specs = [
        # (t_along_diag, radius, weight, rgb_tint, ring_only)
        (0.28, 125.0, 0.34, (1.00, 0.80, 0.44), False),
        (0.52, 74.0, 0.28, (1.00, 0.68, 0.48), False),
        (0.76, 165.0, 0.26, (1.00, 0.86, 0.58), True),
        (1.08, 92.0, 0.22, (0.98, 0.62, 0.52), False),
        (1.36, 140.0, 0.28, (1.00, 0.78, 0.42), True),
        (1.58, 58.0, 0.24, (1.00, 0.90, 0.68), False),
    ]
    for t_pos, rad, wt, tint, ring_only in flare_specs:
        fx = sx + (960.0 - sx) * t_pos
        fy = sy + (540.0 - sy) * t_pos
        df = np.sqrt((xx - fx) ** 2 + (yy - fy) ** 2) / rad
        if ring_only:
            prof = np.exp(-((df - 0.84) / 0.14) ** 2) * wt + np.clip(1.0 - df, 0.0, 1.0) * wt * 0.22
        else:
            prof = (np.clip(1.0 - df * df, 0.0, 1.0) ** 1.65) * wt
        orbs_a += prof
        orbs_r += prof * tint[0]
        orbs_g += prof * tint[1]
        orbs_b += prof * tint[2]

    base_energy = np.clip(sun_bloom * 0.92 + sun_core * 0.85 + rays * 0.36 + streak, 0.0, 1.4)
    total_energy = np.clip(base_energy + orbs_a, 0.0, 1.0)

    # Ensure strictly zero alpha in dark/unlit regions (like bottom-right / far-left)
    alpha = np.where(total_energy > 0.015, np.clip(total_energy * 244.0, 0.0, 244.0), 0.0)

    # Rich sunlit white-gold core -> warm amber -> peach flare tint
    hot = np.clip(sun_core * 1.15 + streak * 0.7, 0.0, 1.0)
    r = np.clip(255.0 * (0.96 + 0.04 * hot) + orbs_r * 35.0, 0, 255)
    g = np.clip(174.0 + 78.0 * hot + orbs_g * 45.0, 0, 255)
    b = np.clip(68.0 + 162.0 * (hot ** 1.6) + orbs_b * 52.0, 0, 255)

    arr = np.stack([r, g, b, alpha], axis=-1).astype(np.uint8)
    Image.fromarray(arr, mode="RGBA").save(OVERLAY_DIR / "ui_32_角落暖阳光学眩光叠加层_1920x1080.png")


def build_ui_33_diagonal_pk_split_frame() -> None:
    """1080x1920 dynamic diagonal split-screen comparison mask frame (RGBA, text-free)."""
    w, h = 1080, 1920
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Diagonal split beam endpoints (tilted cleanly across vertical 9:16 center)
    y_left = int(H * 0.545)
    y_right = int(H * 0.455)
    cx, cy = W // 2, H // 2
    beam_h = 26 * S

    # Neon cyan (upper zone accent) & crimson-amber (lower zone accent) outer glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.line((0, y_left - beam_h, W, y_right - beam_h), fill=(0, 232, 255, 225), width=26)
    gd.line((0, y_left + beam_h, W, y_right + beam_h), fill=(255, 76, 62, 225), width=26)
    # Upper & lower frame edge glows
    gd.line([(16, y_left - beam_h), (16, 16), (W - 16, 16), (W - 16, y_right - beam_h)], fill=(0, 224, 255, 180), width=18)
    gd.line([(16, y_left + beam_h), (16, H - 16), (W - 16, H - 16), (W - 16, y_right + beam_h)], fill=(255, 76, 62, 180), width=18)
    glow = glow.filter(ImageFilter.GaussianBlur(24))
    canvas.alpha_composite(glow)

    d = ImageDraw.Draw(canvas)
    # Bold dark obsidian diagonal separator bar
    slash_poly = [
        (0, y_left - beam_h),
        (W, y_right - beam_h),
        (W, y_right + beam_h),
        (0, y_left + beam_h),
    ]
    d.polygon(slash_poly, fill=(14, 16, 22, 248))

    # Crisp luminous top (cyan) & bottom (crimson-orange) edge rails along diagonal & perimeter
    cyan = (64, 242, 255, 255)
    crimson = (255, 96, 72, 255)
    d.line((0, y_left - beam_h, W, y_right - beam_h), fill=cyan, width=7)
    d.line((0, y_left + beam_h, W, y_right + beam_h), fill=crimson, width=7)
    d.line([(14, y_left - beam_h), (14, 14), (W - 14, 14), (W - 14, y_right - beam_h)], fill=cyan, width=10)
    d.line([(14, y_left + beam_h), (14, H - 14), (W - 14, H - 14), (W - 14, y_right + beam_h)], fill=crimson, width=10)

    # Central blank chamfered metallic diamond badge (ready for any icon/text, strictly blank!)
    R_out = 104 * S
    R_in = 80 * S
    dia_out = [(cx, cy - R_out), (cx + R_out, cy), (cx, cy + R_out), (cx - R_out, cy)]
    dia_in = [(cx, cy - R_in), (cx + R_in, cy), (cx, cy + R_in), (cx - R_in, cy)]
    d.polygon(dia_out, fill=(16, 18, 26, 252), outline=(242, 210, 128, 255), width=8)
    d.polygon(dia_in, fill=(24, 28, 40, 236), outline=(255, 255, 255, 165), width=3)
    # Minimalist diagonal split accent inside blank center emblem (zero letters)
    d.line((cx - 44 * S, cy + 44 * S, cx + 44 * S, cy - 44 * S), fill=(242, 210, 128, 210), width=4)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_33_斜切双画面PK对比遮罩框_1080x1920.png")


def build_ui_34_vintage_film_vignette_border() -> None:
    """1920x1080 vintage 35mm/Super-16 film gate matte border with soft vignette & dust (RGBA)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # Normalized radial distance from center for smooth optical vintage lens vignette
    nx = (xx - w * 0.5) / (w * 0.5)
    ny = (yy - h * 0.5) / (h * 0.5)
    r_ell = np.sqrt(nx * nx + ny * ny)
    # Center stays strictly alpha = 0 (r_ell < 0.62), smooth filmic dark vignette toward corners
    vig = np.clip((r_ell - 0.62) / 0.72, 0.0, 1.0) ** 1.95
    vig_alpha = np.where(r_ell > 0.62, np.clip(vig * 195.0, 0.0, 195.0), 0.0)

    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0] = 16  # subtle warm sepia-charcoal tint
    arr[:, :, 1] = 13
    arr[:, :, 2] = 11
    arr[:, :, 3] = vig_alpha.astype(np.uint8)
    img = Image.fromarray(arr, mode="RGBA")

    # Authentic rounded Super-16 / 35mm projector film-gate black matte perimeter
    gate = Image.new("RGBA", (w, h), (10, 9, 8, 250))
    gmask = Image.new("L", (w, h), 255)
    gd = ImageDraw.Draw(gmask)
    mx, my = 52, 42
    gd.rounded_rectangle((mx, my, w - mx, h - my), radius=54, fill=0)
    # Slightly feathered organic optical gate edge
    gmask = gmask.filter(ImageFilter.GaussianBlur(3.2))
    gate_a = np.array(gate.getchannel("A"), dtype=np.float32) * (np.array(gmask, dtype=np.float32) / 255.0)
    gate.putalpha(Image.fromarray(np.clip(gate_a, 0, 255).astype(np.uint8), mode="L"))
    img.alpha_composite(gate)

    # Subtle authentic warm analog dust specks, edge lint fibers & micro vertical emulsion scratches
    dust_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dust_layer)
    rng = np.random.default_rng(3407)

    # Place subtle specks predominantly near perimeter/outer ring so center subject remains spotless
    for _ in range(95):
        px = float(rng.uniform(40, w - 40))
        py = float(rng.uniform(30, h - 30))
        rn = math.hypot((px - w * 0.5) / (w * 0.5), (py - h * 0.5) / (h * 0.5))
        if rn < 0.56:
            continue
        rad = float(rng.uniform(1.0, 3.4))
        bright = int(rng.integers(195, 245))
        alp = int(rng.integers(60, 155))
        dd.ellipse((px - rad, py - rad, px + rad, py + rad), fill=(bright, int(bright * 0.94), int(bright * 0.84), alp))

    # A few delicate curved vintage film hair artifacts near edges
    for _ in range(9):
        side = int(rng.integers(0, 4))
        if side == 0:
            hx, hy = float(rng.uniform(70, 240)), float(rng.uniform(80, h - 80))
        elif side == 1:
            hx, hy = float(rng.uniform(w - 240, w - 70)), float(rng.uniform(80, h - 80))
        elif side == 2:
            hx, hy = float(rng.uniform(140, w - 140)), float(rng.uniform(60, 180))
        else:
            hx, hy = float(rng.uniform(140, w - 140)), float(rng.uniform(h - 180, h - 60))
        ang = float(rng.uniform(0, 2 * math.pi))
        pts = [(hx, hy)]
        for _step in range(5):
            ang += float(rng.uniform(-0.55, 0.55))
            hx += math.cos(ang) * float(rng.uniform(5, 11))
            hy += math.sin(ang) * float(rng.uniform(5, 11))
            pts.append((hx, hy))
        dd.line(pts, fill=(228, 214, 192, int(rng.integers(75, 145))), width=1)

    # 3 faint fine vertical film-transport micro-scratches near left/right margins
    for sx_sc in (134, 248, w - 168):
        dd.line((sx_sc, 56, sx_sc + 1, h - 56), fill=(235, 224, 204, 48), width=1)

    img.alpha_composite(dust_layer)
    img.save(OVERLAY_DIR / "ui_34_复古胶片暗角尘点边框_1920x1080.png")


def build_v4_overlays() -> None:
    OVERLAY_DIR.mkdir(parents=True, exist_ok=True)
    build_ui_27_golden_spiral_guide()
    build_ui_28_vertical_triple_filmstrip()
    build_ui_29_neon_speech_bubbles()
    build_ui_30_ancient_xuan_scroll()
    build_ui_31_holo_data_hud_frame()
    build_ui_32_warm_sun_optical_flare()
    build_ui_33_diagonal_pk_split_frame()
    build_ui_34_vintage_film_vignette_border()
    print("[OK] Generated 8 new text-free RGBA PNG overlays (ui_27..ui_34).")


# ==================== SELF-VERIFICATION ====================


def verify_v4_outputs() -> None:
    errors: list[str] = []

    model_stems = [
        "model_17_古风飞檐亭台微缩_AncientPavilion",
        "model_18_现代环形灯极简展台_RingLightStage",
        "model_19_水晶能量方尖碑_CrystalObelisk",
        "model_20_复古电影胶片机道具_CinemaCameraProp",
        "model_21_海岛悬崖灯塔微缩_IslandLighthouse",
        "model_22_全息悬浮多层展示台_HoloPedestal",
    ]
    for stem in model_stems:
        glb = MODEL_DIR / f"{stem}.glb"
        if not glb.exists():
            errors.append(f"Missing GLB: {glb.name}")
            continue
        data = glb.read_bytes()
        magic, version, total_len = struct.unpack_from("<III", data, 0)
        if magic != 0x46546C67 or version != 2 or total_len != len(data):
            errors.append(f"Invalid GLB header: {glb.name}")
            continue
        c0_len, c0_type = struct.unpack_from("<II", data, 12)
        if c0_type != 0x4E4F534A:
            errors.append(f"GLB chunk0 not JSON: {glb.name}")
            continue
        jobj = json.loads(data[20 : 20 + c0_len].decode("utf-8"))
        c1_off = 20 + c0_len
        c1_len, c1_type = struct.unpack_from("<II", data, c1_off)
        if c1_type != 0x004E4942:
            errors.append(f"GLB chunk1 not BIN: {glb.name}")
            continue
        accs = jobj.get("accessors", [])
        bvs = jobj.get("bufferViews", [])
        if len(accs) < 4 or "min" not in accs[0] or "max" not in accs[0] or accs[3].get("count", 0) // 3 <= 20:
            errors.append(f"GLB accessor/geometry invalid: {glb.name}")
        for bv in bvs:
            if bv["byteOffset"] + bv["byteLength"] > c1_len:
                errors.append(f"GLB bufferView out of bounds: {glb.name}")
        for ext in (".obj", ".mtl", "_preview.png"):
            comp = MODEL_DIR / f"{stem}{ext}"
            if not comp.exists() or comp.stat().st_size < 100:
                errors.append(f"Missing/empty companion: {comp.name}")
        prev = MODEL_DIR / f"{stem}_preview.png"
        if prev.exists():
            with Image.open(prev) as pim:
                if pim.size != (800, 800):
                    errors.append(f"Preview wrong size {prev.name}: {pim.size}")

    ui_expected = [
        ("ui_27_黄金螺旋构图参考线_1920x1080.png", (1920, 1080)),
        ("ui_28_竖屏三格电影胶片拼贴框_1080x1920.png", (1080, 1920)),
        ("ui_29_霓虹发光空白对话气泡组_1080x640.png", (1080, 640)),
        ("ui_30_古风宣纸卷轴空白底板_1080x600.png", (1080, 600)),
        ("ui_31_科技全息空白数据面板框_1920x1080.png", (1920, 1080)),
        ("ui_32_角落暖阳光学眩光叠加层_1920x1080.png", (1920, 1080)),
        ("ui_33_斜切双画面PK对比遮罩框_1080x1920.png", (1080, 1920)),
        ("ui_34_复古胶片暗角尘点边框_1920x1080.png", (1920, 1080)),
    ]
    for fname, exp_wh in ui_expected:
        p = OVERLAY_DIR / fname
        if not p.exists() or p.stat().st_size < 5_000:
            errors.append(f"UI missing or too small: {fname}")
            continue
        with Image.open(p) as im:
            if im.size != exp_wh:
                errors.append(f"UI wrong size {fname}: {im.size} != {exp_wh}")
            if im.mode != "RGBA":
                errors.append(f"UI not RGBA {fname}: {im.mode}")
                continue
            alpha = np.asarray(im.getchannel("A"))
            zero_pct = float((alpha == 0).mean() * 100.0)
            hi_pct = float((alpha > 180).mean() * 100.0)
            if not (alpha == 0).any() or not (alpha > 180).any():
                errors.append(f"UI invalid alpha range {fname}: min={alpha.min()}, max={alpha.max()}")
            else:
                print(f"[VERIFIED UI] {fname}: {im.size} RGBA, {p.stat().st_size//1024} KB, zero_alpha={zero_pct:.1f}%, >180_alpha={hi_pct:.1f}%")

    if errors:
        raise RuntimeError("V4 self-verification failed:\n  - " + "\n  - ".join(errors))
    print("[ALL V4 3D MODELS + OVERLAYS SELF-VERIFIED OK]")


def main() -> None:
    build_v4_3d_models()
    build_v4_overlays()
    verify_v4_outputs()


if __name__ == "__main__":
    main()
