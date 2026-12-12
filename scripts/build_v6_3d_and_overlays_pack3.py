#!/usr/bin/env python3
"""Build V6 Round 4 universal 3D models (model_33..model_44 with 1024x1024 previews)
and RGBA transparent PNG overlays & stickers (ui_49..ui_64).

Does NOT modify any existing scripts or overwrite model_01..32 / ui_01..48.
Strictly ZERO human figures.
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
    transform_points,
)
from build_v5_3d_and_overlays_pack2 import (
    add_arc_torus,
    add_cone,
    add_lathe,
    add_sphere,
    render_preview_1024,
)
from build_overlays_and_luts import (
    FONT_HEITI,
    apply_rounded_mask,
    draw_centered_text,
    draw_star,
    draw_warning_triangle,
    load_font,
    make_gradient_rect,
)

MODEL_DIR = ROOT / "05_3d_models_3D模型"
OVERLAY_DIR = ROOT / "01_images_图片素材" / "overlays_UI贴纸与字幕条_透明PNG"


# ==================== EXTRA 3D GEOMETRY HELPERS ====================


def add_curved_lotus_petal(
    mb: MeshBuilder,
    angle_y: float,
    base_r: float,
    base_y: float,
    length: float,
    width: float,
    tilt_deg: float,
    curl: float,
    color: tuple[float, float, float],
) -> None:
    rows, cols = 6, 5
    verts = []
    tilt = math.radians(tilt_deg)
    for ir in range(rows + 1):
        u = ir / rows
        half_w = width * 0.5 * math.sin(math.pi * (u ** 0.85))
        s_len = u * length
        rad = base_r + s_len * math.sin(tilt) - curl * (u ** 2.2) * 0.24
        py = base_y + s_len * math.cos(tilt) + curl * math.sin(math.pi * u) * 0.14
        for ic in range(cols + 1):
            v = (ic / cols) * 2.0 - 1.0
            cup = (1.0 - v * v) * 0.045 * math.sin(math.pi * u)
            verts.append([rad - cup, py, v * half_w])
    tris = []
    stride = cols + 1
    for ir in range(rows):
        for ic in range(cols):
            a = ir * stride + ic
            b = (ir + 1) * stride + ic
            c = (ir + 1) * stride + ic + 1
            d = ir * stride + ic + 1
            tris.append([a, b, c])
            tris.append([a, c, d])
    pts = transform_points(np.array(verts, dtype=np.float32), (0.0, angle_y, 0.0), (0.0, 0.0, 0.0))
    mb.add_mesh(pts, np.array(tris, dtype=np.uint32), color, smooth=True)


# ==================== 1. 12 NEW PROCEDURAL 3D MODELS (model_33..model_44) ====================


def build_model_33_xianxia_flying_sword() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Xianxia levitating frost-jade spirit sword with gilded cloud guard & dual energy halos."""
    mb = MeshBuilder()
    steel = (0.76, 0.90, 0.96)
    frost = (0.20, 0.92, 0.98)
    gold = (0.95, 0.77, 0.28)
    gold_dark = (0.72, 0.54, 0.18)
    jade = (0.24, 0.82, 0.68)
    hilt_wrap = (0.14, 0.22, 0.34)
    crimson = (0.84, 0.16, 0.18)

    # Double-edged tapering diamond-section sword blade (y=-0.22..1.35)
    # Constructed as crisp 4-faceted tapered blade + pointed leaf tip
    n_seg = 6
    blade_y = np.linspace(-0.22, 1.05, n_seg)
    blade_w = np.linspace(0.115, 0.072, n_seg)
    blade_t = np.linspace(0.038, 0.022, n_seg)
    for k in range(n_seg - 1):
        y0, y1 = float(blade_y[k]), float(blade_y[k + 1])
        w0, w1 = float(blade_w[k]), float(blade_w[k + 1])
        t0, t1 = float(blade_t[k]), float(blade_t[k + 1])
        verts = np.array([
            [-w0, y0, 0.0], [0.0, y0, t0], [w0, y0, 0.0], [0.0, y0, -t0],
            [-w1, y1, 0.0], [0.0, y1, t1], [w1, y1, 0.0], [0.0, y1, -t1],
        ], dtype=np.float32)
        tris = np.array([
            [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5],
            [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7],
        ], dtype=np.uint32)
        mb.add_mesh(verts, tris, steel, smooth=False)
    # Sharp diamond sword tip (y=1.05..1.38)
    wt, tt = float(blade_w[-1]), float(blade_t[-1])
    tip_v = np.array([[-wt, 1.05, 0.0], [0.0, 1.05, tt], [wt, 1.05, 0.0], [0.0, 1.05, -tt], [0.0, 1.38, 0.0]], dtype=np.float32)
    tip_t = np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], dtype=np.uint32)
    mb.add_mesh(tip_v, tip_t, frost, smooth=False)

    # Luminous frost-cyan central energy fuller spine along blade
    mb.add_box((0.0, 0.42, 0.0), (0.028, 1.18, 0.056), frost)

    # Ornate gilded cloud-wing Xianxia crossguard (护手)
    mb.add_box((0.0, -0.26, 0.0), (0.28, 0.11, 0.10), gold)
    for sx in (-1.0, 1.0):
        mb.add_box((sx * 0.24, -0.22, 0.0), (0.26, 0.075, 0.068), gold, rot_xyz=(0.0, 0.0, sx * 0.36))
        add_sphere(mb, (sx * 0.36, -0.17, 0.0), 0.048, gold_dark, u_segs=12, v_segs=8)
    # Central inlaid jade spirit jewel on crossguard
    mb.add_crystal_prism((0.0, -0.26, 0.0), radius=0.065, body_h=0.02, tip_h=0.075, color=jade, sides=4, rot_xyz=(math.pi / 2, 0.0, 0.0))

    # Cord-wrapped hilt grip + gold ring accents + ornate jade pommel + silk tassel
    mb.add_cylinder((0.0, -0.54, 0.0), 0.044, 0.048, 0.46, hilt_wrap, segs=16)
    for hy in (-0.38, -0.54, -0.70):
        mb.add_torus((0.0, hy, 0.0), major_r=0.049, minor_r=0.012, color=gold, u_segs=20, v_segs=8)
    add_sphere(mb, (0.0, -0.82, 0.0), 0.085, gold, u_segs=16, v_segs=10)
    add_sphere(mb, (0.0, -0.92, 0.0), 0.055, jade, u_segs=12, v_segs=8)
    mb.add_cylinder((0.0, -1.12, 0.0), 0.055, 0.024, 0.30, crimson, segs=14)

    # Dual hovering Xianxia sword-aura spirit halo rings
    mb.add_torus((0.0, 0.32, 0.0), major_r=0.52, minor_r=0.018, color=frost, u_segs=48, v_segs=10, rot_xyz=(0.56, 0.2, 0.34))
    mb.add_torus((0.0, 0.48, 0.0), major_r=0.40, minor_r=0.014, color=gold, u_segs=48, v_segs=10, rot_xyz=(-0.60, -0.3, -0.28))

    return mb, 0.80, 0.18, (0.16, 0.44, -0.24)


def build_model_34_ancient_bronze_mirror() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Gilded octagonal Bagua bronze mirror upright on a carved rosewood display stand."""
    mb = MeshBuilder()
    bronze = (0.58, 0.46, 0.24)
    bronze_dark = (0.34, 0.28, 0.16)
    gold = (0.94, 0.78, 0.34)
    mirror_silver = (0.86, 0.90, 0.94)
    rosewood = (0.28, 0.12, 0.08)

    # Carved rosewood display cradle stand at bottom
    mb.add_box((0.0, -0.84, 0.0), (1.16, 0.12, 0.42), rosewood)
    for sx in (-0.34, 0.34):
        mb.add_box((sx, -0.68, 0.0), (0.14, 0.24, 0.26), rosewood)
        mb.add_box((sx, -0.58, 0.0), (0.16, 0.05, 0.28), gold)

    # Main vertical octagonal bronze mirror body (cleanly behind front mirror face: z=-0.08..0.00)
    cy = 0.08
    mb.add_cylinder((0.0, cy, -0.04), 0.80, 0.80, 0.08, bronze_dark, segs=8, rot_xyz=(math.pi / 2, 0.0, math.pi / 8), smooth=False)
    mb.add_torus((0.0, cy, 0.00), major_r=0.77, minor_r=0.048, color=gold, u_segs=8, v_segs=12, rot_xyz=(math.pi / 2, 0.0, math.pi / 8))

    # Front (+Z) polished reflective mirror disc cleanly separated in front (z=0.03..0.06)
    mb.add_cylinder((0.0, cy, 0.045), 0.64, 0.64, 0.03, mirror_silver, segs=40, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_torus((0.0, cy, 0.062), major_r=0.64, minor_r=0.020, color=gold, u_segs=40, v_segs=8, rot_xyz=(math.pi / 2, 0.0, 0.0))

    # Rear ornate relief boss on back (-Z)
    mb.add_cylinder((0.0, cy, -0.095), 0.56, 0.56, 0.02, bronze, segs=32, rot_xyz=(math.pi / 2, 0.0, 0.0))
    add_sphere(mb, (0.0, cy, -0.12), 0.14, gold, u_segs=18, v_segs=10, scale_xyz=(1.0, 1.0, 0.55))

    # 8 geometric Bagua trigram bar reliefs arranged radially cleanly in front of mirror face (z=0.085)
    trigrams = [
        (1, 1, 1), (0, 1, 1), (1, 0, 1), (0, 0, 1),
        (1, 1, 0), (0, 1, 0), (1, 0, 0), (0, 0, 0),
    ]
    for k, lines in enumerate(trigrams):
        ang = k * math.pi / 4.0
        for row_i, solid in enumerate(lines):
            r_bar = 0.44 + row_i * 0.056
            bx = r_bar * math.cos(ang)
            by = cy + r_bar * math.sin(ang)
            if solid:
                mb.add_box((bx, by, 0.088), (0.022, 0.16, 0.022), gold, rot_xyz=(0.0, 0.0, ang))
            else:
                for off in (-0.050, 0.050):
                    ox = bx - off * math.sin(ang)
                    oy = by + off * math.cos(ang)
                    mb.add_box((ox, oy, 0.088), (0.022, 0.064, 0.022), gold, rot_xyz=(0.0, 0.0, ang))

    # Center golden dual-ring boss cleanly in front of mirror center (z=0.090)
    mb.add_torus((0.0, cy, 0.088), major_r=0.22, minor_r=0.018, color=gold, u_segs=36, v_segs=8, rot_xyz=(math.pi / 2, 0.0, 0.0))
    add_sphere(mb, (0.0, cy, 0.095), 0.075, gold, u_segs=16, v_segs=10, scale_xyz=(1.0, 1.0, 0.45))

    return mb, 0.82, 0.24, (0.18, 0.42, -0.07)


def build_model_35_bamboo_scroll() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Classical unrolled bamboo-slip scroll with coiled ends and crimson silk binding cords."""
    mb = MeshBuilder()
    bamboo = (0.82, 0.68, 0.38)
    bamboo_dark = (0.64, 0.50, 0.24)
    cord_red = (0.78, 0.14, 0.16)
    rosewood = (0.30, 0.14, 0.09)
    gold = (0.92, 0.74, 0.30)

    # Unrolled wave of 18 individual beveled bamboo slips spanning X in [-0.76, +0.76]
    n_slips = 18
    for k in range(n_slips):
        u = -1.0 + 2.0 * k / (n_slips - 1)
        sx = u * 0.76
        sz = 0.14 * math.sin(u * math.pi * 1.15)
        slope = 0.14 * (math.pi * 1.15 / 0.76) * math.cos(u * math.pi * 1.15)
        ry = -math.atan(slope)
        col = bamboo if k % 2 == 0 else (0.78, 0.63, 0.34)
        mb.add_box((sx, 0.02, sz), (0.076, 1.04, 0.028), col, rot_xyz=(0.0, ry, 0.0))
        # Subtle raised horizontal bamboo node ridge at mid-height on alternating slips
        if k % 3 == 0:
            mb.add_box((sx, 0.10, sz), (0.078, 0.022, 0.036), bamboo_dark, rot_xyz=(0.0, ry, 0.0))

    # Twin horizontal crimson silk binding cords weaving cleanly along top & bottom of all slips
    for cy_cord in (-0.32, 0.36):
        for k in range(n_slips - 1):
            u0 = -1.0 + 2.0 * k / (n_slips - 1)
            u1 = -1.0 + 2.0 * (k + 1) / (n_slips - 1)
            x0, z0 = u0 * 0.76, 0.14 * math.sin(u0 * math.pi * 1.15)
            x1, z1 = u1 * 0.76, 0.14 * math.sin(u1 * math.pi * 1.15)
            mx, mz = 0.5 * (x0 + x1), 0.5 * (z0 + z1)
            seg_len = math.hypot(x1 - x0, z1 - z0)
            seg_ang = math.atan2(z1 - z0, x1 - x0)
            mb.add_box((mx, cy_cord, mz), (seg_len + 0.02, 0.028, 0.044), cord_red, rot_xyz=(0.0, -seg_ang, 0.0))

    # Left & Right coiled rolled bamboo scroll bundles + rosewood scroll rods & gold caps
    for side, rx, rz in [(-1, -0.92, 0.06), (1, 0.92, -0.06)]:
        # Concentric spiral bundle of rolled bamboo slips
        mb.add_cylinder((rx, 0.02, rz), 0.16, 0.16, 1.06, bamboo_dark, segs=24)
        mb.add_cylinder((rx, 0.02, rz), 0.11, 0.11, 1.10, bamboo, segs=20)
        # Crimson silk tie bands around rolled ends
        mb.add_torus((rx, 0.36, rz), major_r=0.164, minor_r=0.016, color=cord_red, u_segs=24, v_segs=8)
        mb.add_torus((rx, -0.32, rz), major_r=0.164, minor_r=0.016, color=cord_red, u_segs=24, v_segs=8)
        # Rosewood axial rod projecting top & bottom with gold endcaps
        mb.add_cylinder((rx, 0.02, rz), 0.048, 0.048, 1.34, rosewood, segs=16)
        mb.add_cylinder((rx, 0.71, rz), 0.056, 0.044, 0.07, gold, segs=16)
        mb.add_cylinder((rx, -0.67, rz), 0.044, 0.056, 0.07, gold, segs=16)

    return mb, 0.24, 0.56, (0.20, 0.34, -0.06)


def build_model_36_jade_lotus_pedestal() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Carved Hetian white-celadon jade blooming lotus pedestal atop a hexagonal gold-bronze plinth."""
    mb = MeshBuilder()
    bronze = (0.30, 0.22, 0.14)
    gold = (0.94, 0.78, 0.32)
    jade_outer = (0.48, 0.84, 0.74)
    jade_mid = (0.68, 0.92, 0.84)
    jade_pearl = (0.86, 0.97, 0.93)

    # Hexagonal antique bronze-gold cloud pedestal base
    mb.add_cylinder((0.0, -0.58, 0.0), 0.86, 0.78, 0.16, bronze, segs=6, smooth=False)
    mb.add_cylinder((0.0, -0.46, 0.0), 0.72, 0.62, 0.10, gold, segs=6, smooth=False)
    mb.add_cylinder((0.0, -0.36, 0.0), 0.52, 0.44, 0.12, jade_outer, segs=24)

    # 3 lush tiers of luminous pale white-celadon jade petals
    for k in range(12):
        ang = k * (2.0 * math.pi / 12.0)
        add_curved_lotus_petal(mb, ang, base_r=0.30, base_y=-0.30, length=0.72, width=0.36, tilt_deg=68.0, curl=0.40, color=jade_outer)
    for k in range(10):
        ang = (k + 0.5) * (2.0 * math.pi / 10.0)
        add_curved_lotus_petal(mb, ang, base_r=0.26, base_y=-0.22, length=0.60, width=0.33, tilt_deg=46.0, curl=0.36, color=jade_mid)
    for k in range(8):
        ang = k * (2.0 * math.pi / 8.0)
        add_curved_lotus_petal(mb, ang, base_r=0.20, base_y=-0.12, length=0.44, width=0.28, tilt_deg=28.0, curl=0.28, color=jade_pearl)

    # Flat polished jade-and-gold showcase platter nestled in lotus heart
    mb.add_cylinder((0.0, 0.02, 0.0), 0.28, 0.36, 0.18, jade_pearl, segs=32)
    mb.add_torus((0.0, 0.11, 0.0), major_r=0.36, minor_r=0.024, color=gold, u_segs=36, v_segs=10)
    # Hovering delicate golden dewdrop halo ring above lotus stage
    mb.add_torus((0.0, 0.38, 0.0), major_r=0.58, minor_r=0.015, color=gold, u_segs=44, v_segs=8)

    return mb, 0.34, 0.20, (0.48, 0.42, -0.10)


def build_model_37_scifi_recon_drone() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Stealth twin-wing delta sci-fi reconnaissance drone with vectored ion thrusters."""
    mb = MeshBuilder()
    stealth = (0.14, 0.16, 0.22)
    armor = (0.34, 0.39, 0.48)
    cyan = (0.06, 0.94, 1.00)
    orange = (0.98, 0.46, 0.16)

    # Faceted stealth central nose-to-tail fuselage (facing +Z)
    mb.add_box((0.0, 0.04, 0.0), (0.48, 0.22, 1.06), stealth)
    mb.add_box((0.0, 0.14, -0.06), (0.34, 0.10, 0.82), armor)
    # Tapered stealth nose cone
    add_cone(mb, (0.0, 0.04, 0.72), 0.24, 0.40, stealth, segs=4, rot_xyz=(math.pi / 2, math.pi / 4, 0.0), smooth=False)
    # Glowing cyan cyclops optical scanner eye under nose
    add_sphere(mb, (0.0, -0.08, 0.46), 0.11, (0.08, 0.10, 0.14), u_segs=18, v_segs=10)
    add_sphere(mb, (0.0, -0.08, 0.54), 0.068, cyan, u_segs=16, v_segs=10)

    # Swept stealth delta wings (left & right) + upturned wingtip stabilizers
    for sx in (-1.0, 1.0):
        mb.add_box((sx * 0.62, 0.02, -0.14), (0.86, 0.055, 0.46), stealth, rot_xyz=(0.0, sx * 0.32, 0.0))
        mb.add_box((sx * 0.62, 0.055, -0.10), (0.72, 0.025, 0.18), armor, rot_xyz=(0.0, sx * 0.32, 0.0))
        # Wingtip canted vertical fin + glowing navigation strip
        mb.add_box((sx * 1.02, 0.12, -0.28), (0.045, 0.24, 0.34), armor, rot_xyz=(0.0, 0.0, -sx * 0.28))
        mb.add_box((sx * 1.04, 0.12, -0.16), (0.025, 0.035, 0.26), orange if sx < 0 else cyan)

        # Vectored circular ducted-fan ion thruster pod mounted in each wing
        tx, tz = sx * 0.56, -0.18
        mb.add_torus((tx, 0.02, tz), major_r=0.22, minor_r=0.048, color=armor, u_segs=28, v_segs=12)
        mb.add_torus((tx, 0.02, tz), major_r=0.17, minor_r=0.018, color=cyan, u_segs=28, v_segs=8)
        mb.add_cylinder((tx, 0.02, tz), 0.06, 0.06, 0.10, stealth, segs=14)

    # Dorsal micro-radar dome & twin rear thruster exhaust nozzles
    mb.add_cylinder((0.0, 0.24, -0.18), 0.15, 0.13, 0.07, armor, segs=24)
    mb.add_torus((0.0, 0.27, -0.18), major_r=0.13, minor_r=0.012, color=cyan, u_segs=24, v_segs=8)
    for sx in (-0.15, 0.15):
        mb.add_cylinder((sx, 0.04, -0.58), 0.072, 0.062, 0.18, armor, segs=18, rot_xyz=(math.pi / 2, 0.0, 0.0))
        mb.add_cylinder((sx, 0.04, -0.68), 0.056, 0.056, 0.03, cyan, segs=18, rot_xyz=(math.pi / 2, 0.0, 0.0))

    return mb, 0.78, 0.22, (0.34, 0.54, -0.10)


def build_model_38_orbital_ring_station() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Rotating Stanford-Torus orbital space station with docking tower & solar wing arrays."""
    mb = MeshBuilder()
    hull_white = (0.88, 0.90, 0.94)
    titanium = (0.30, 0.34, 0.42)
    solar_blue = (0.10, 0.32, 0.72)
    gold_foil = (0.92, 0.74, 0.28)
    cyan_win = (0.16, 0.90, 1.00)

    # Central axial docking spine & comms antenna spire
    mb.add_cylinder((0.0, 0.0, 0.0), 0.20, 0.20, 1.04, hull_white, segs=28)
    mb.add_cylinder((0.0, 0.58, 0.0), 0.15, 0.09, 0.18, titanium, segs=20)
    mb.add_cylinder((0.0, 0.84, 0.0), 0.016, 0.008, 0.36, hull_white, segs=10)
    mb.add_torus((0.0, 0.72, 0.0), major_r=0.14, minor_r=0.016, color=gold_foil, u_segs=24, v_segs=8)
    mb.add_cylinder((0.0, -0.58, 0.0), 0.14, 0.18, 0.18, gold_foil, segs=20)
    add_sphere(mb, (0.0, -0.70, 0.0), 0.10, cyan_win, u_segs=16, v_segs=10)

    # Grand rotating circular habitation wheel + 16 illuminated viewport module bays
    R_wheel = 0.90
    mb.add_torus((0.0, 0.0, 0.0), major_r=R_wheel, minor_r=0.115, color=hull_white, u_segs=48, v_segs=16)
    mb.add_torus((0.0, 0.0, 0.0), major_r=R_wheel + 0.10, minor_r=0.022, color=titanium, u_segs=48, v_segs=10)
    for k in range(16):
        ang = k * math.pi / 8.0
        mx, mz = R_wheel * math.cos(ang), R_wheel * math.sin(ang)
        if k % 2 == 0:
            mb.add_box((mx, 0.0, mz), (0.26, 0.26, 0.16), titanium, rot_xyz=(0.0, -ang, 0.0))
        else:
            mb.add_box(((R_wheel + 0.11) * math.cos(ang), 0.0, (R_wheel + 0.11) * math.sin(ang)), (0.03, 0.055, 0.14), cyan_win, rot_xyz=(0.0, -ang, 0.0))

    # 4 symmetrical pressurized radial access spokes connecting hub to wheel
    for k in range(4):
        ang = k * math.pi / 2.0
        sx, sz = 0.52 * math.cos(ang), 0.52 * math.sin(ang)
        mb.add_cylinder((sx, 0.0, sz), 0.068, 0.068, 0.78, hull_white, segs=16, rot_xyz=(0.0, -ang, math.pi / 2))
        mb.add_torus((0.46 * math.cos(ang), 0.0, 0.46 * math.sin(ang)), major_r=0.078, minor_r=0.015, color=gold_foil, u_segs=16, v_segs=8, rot_xyz=(0.0, -ang, math.pi / 2))

    # 2 sweeping opposite photovoltaic solar-array wings mounted on upper axial collar
    for sx in (-1.0, 1.0):
        mb.add_box((sx * 0.68, 0.34, 0.0), (0.86, 0.018, 0.26), solar_blue, rot_xyz=(0.35, 0.0, 0.0))
        mb.add_box((sx * 0.68, 0.34, 0.0), (0.88, 0.024, 0.032), gold_foil, rot_xyz=(0.35, 0.0, 0.0))

    return mb, 0.66, 0.28, (0.48, 0.52, -0.14)


def build_model_39_glass_display_dome() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Minimalist museum glass cloche display dome on turned walnut & brass pedestal."""
    mb = MeshBuilder()
    walnut = (0.36, 0.20, 0.12)
    brass = (0.92, 0.75, 0.32)
    velvet = (0.14, 0.16, 0.22)
    glass_rim = (0.72, 0.90, 0.98)
    glass_hi = (0.90, 0.97, 1.00)
    marble = (0.93, 0.92, 0.89)

    # Turned walnut & brass circular cloche base plinth
    mb.add_cylinder((0.0, -0.78, 0.0), 0.96, 0.92, 0.16, walnut, segs=48)
    mb.add_torus((0.0, -0.70, 0.0), major_r=0.92, minor_r=0.022, color=brass, u_segs=48, v_segs=10)
    mb.add_cylinder((0.0, -0.66, 0.0), 0.80, 0.80, 0.06, velvet, segs=48)

    # Interior minimalist white-marble display riser cube & subtle brass ring inside dome
    mb.add_cylinder((0.0, -0.44, 0.0), 0.34, 0.34, 0.36, marble, segs=36)
    mb.add_torus((0.0, -0.26, 0.0), major_r=0.34, minor_r=0.015, color=brass, u_segs=36, v_segs=8)
    # Floating tiny golden polyhedron specimen accent on riser so interior depth reads clearly
    mb.add_crystal_prism((0.0, -0.02, 0.0), radius=0.14, body_h=0.06, tip_h=0.16, color=brass, sides=6)

    # Architectural open-frame crystal glass cloche bell jar silhouette (thin glass-cage rings + curved ribs)
    # Keeps interior showcase visible in Painter's preview while reading unmistakably as a glass bell dome!
    mb.add_torus((0.0, -0.62, 0.0), major_r=0.78, minor_r=0.024, color=glass_rim, u_segs=48, v_segs=10)
    mb.add_torus((0.0, -0.10, 0.0), major_r=0.78, minor_r=0.012, color=glass_rim, u_segs=48, v_segs=8)
    mb.add_torus((0.0, 0.32, 0.0), major_r=0.77, minor_r=0.016, color=glass_hi, u_segs=48, v_segs=8)
    mb.add_torus((0.0, 0.68, 0.0), major_r=0.62, minor_r=0.014, color=glass_hi, u_segs=44, v_segs=8)
    mb.add_torus((0.0, 0.90, 0.0), major_r=0.36, minor_r=0.014, color=glass_hi, u_segs=36, v_segs=8)
    # 8 seamless curved glass-rib meridian tubes arching smoothly up to brass crown (exact 3D sweep!)
    dome_steps = 12
    for k in range(8):
        ang = k * math.pi / 4.0
        ca, sa = math.cos(ang), math.sin(ang)
        col_r = glass_hi if k % 2 == 0 else glass_rim
        # Vertical lower glass cylinder wall rib (y=-0.62..0.32)
        mb.add_cylinder((0.78 * ca, -0.15, 0.78 * sa), 0.015, 0.015, 0.94, col_r, segs=8)
        # Upper seamless curved hemisphere rib swept directly along meridian curve
        rad_t = 0.016
        t_segs = 8
        verts_rib = []
        for s in range(dome_steps + 1):
            el = (math.pi * 0.48) * (s / dome_steps)
            ce, se = math.cos(el), math.sin(el)
            cx_p, cy_p, cz_p = 0.78 * ce * ca, 0.32 + 0.78 * se, 0.78 * ce * sa
            # Outward radial normal & tangential binormal
            nr = np.array([ce * ca, se, ce * sa], dtype=np.float32)
            nb = np.array([-sa, 0.0, ca], dtype=np.float32)
            for j in range(t_segs):
                ph = 2.0 * math.pi * j / t_segs
                off = rad_t * (math.cos(ph) * nr + math.sin(ph) * nb)
                verts_rib.append([cx_p + off[0], cy_p + off[1], cz_p + off[2]])
        tris_rib = []
        for s in range(dome_steps):
            for j in range(t_segs):
                jn = (j + 1) % t_segs
                a, b = s * t_segs + j, (s + 1) * t_segs + j
                c, d = (s + 1) * t_segs + jn, s * t_segs + jn
                tris_rib.append([a, b, c])
                tris_rib.append([a, c, d])
        mb.add_mesh(np.array(verts_rib, dtype=np.float32), np.array(tris_rib, dtype=np.uint32), col_r, smooth=True)

    # Brushed-brass cloche crown finial ring on dome apex
    mb.add_cylinder((0.0, 1.12, 0.0), 0.11, 0.07, 0.07, brass, segs=20)
    mb.add_torus((0.0, 1.24, 0.0), major_r=0.095, minor_r=0.022, color=brass, u_segs=26, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))

    return mb, 0.56, 0.16, (0.20, 0.44, -0.08)


def build_model_40_play_button_3d() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Sculptural metallic 3D media play button icon with brushed-gold bezel & glowing triangle."""
    mb = MeshBuilder()
    obsidian = (0.14, 0.15, 0.20)
    ruby = (0.82, 0.14, 0.22)
    gold = (0.95, 0.77, 0.30)
    pearl = (0.98, 0.98, 0.96)

    # Rounded octagonal-squircle metallic body casing (convex -> watertight extrusion)
    squircle = []
    rx, ry = 0.96, 0.68
    for i in range(28):
        th = 2.0 * math.pi * i / 28
        ca, sa = math.cos(th), math.sin(th)
        # Superellipse exponent 3.4 gives crisp modern rounded-rectangle play-button silhouette
        x = rx * math.copysign(abs(ca) ** 0.58, ca)
        y = ry * math.copysign(abs(sa) ** 0.58, sa)
        squircle.append((x, y))
    # Cleanly layered front-to-back extrusion slabs (zero coplanar painter's overlap!)
    mb.add_extruded_polygon(squircle, depth=0.18, color=obsidian, center=(0.0, 0.0, -0.06))

    # Gleaming stepped gold rim plate & deep crimson metallic front face
    sq_gold = [(x * 0.93, y * 0.91) for x, y in squircle]
    sq_ruby = [(x * 0.85, y * 0.82) for x, y in squircle]
    mb.add_extruded_polygon(sq_gold, depth=0.06, color=gold, center=(0.0, 0.0, 0.06))
    mb.add_extruded_polygon(sq_ruby, depth=0.05, color=ruby, center=(0.0, 0.0, 0.12))

    # Boldly raised chamfered 3D metallic pearl-white play triangle (▶) cleanly in front
    tri_gold = [(-0.24, -0.34), (0.42, 0.0), (-0.24, 0.34)]
    tri_white = [(-0.19, -0.27), (0.33, 0.0), (-0.19, 0.27)]
    mb.add_extruded_polygon(tri_gold, depth=0.05, color=gold, center=(0.02, 0.0, 0.20))
    mb.add_extruded_polygon(tri_white, depth=0.04, color=pearl, center=(0.02, 0.0, 0.255))

    # Subtle tilted golden halo orbit ring framing the play icon
    mb.add_torus((0.0, 0.0, 0.0), major_r=1.12, minor_r=0.020, color=gold, u_segs=52, v_segs=10, rot_xyz=(0.68, 0.24, 0.22))

    return mb, 0.82, 0.20, (0.14, 0.24, -0.03)


def build_model_41_golden_crown_3d() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Luxury faceted gilded geometric royal crown emblem with inlaid ruby/sapphire jewels."""
    mb = MeshBuilder()
    gold = (0.96, 0.78, 0.26)
    gold_light = (1.00, 0.90, 0.48)
    gold_dark = (0.74, 0.56, 0.16)
    crimson = (0.68, 0.10, 0.18)
    ruby = (0.94, 0.14, 0.24)
    sapphire = (0.14, 0.54, 0.96)
    obsidian = (0.12, 0.13, 0.18)

    # Low stepped obsidian & velvet display cushion base
    mb.add_cylinder((0.0, -0.62, 0.0), 0.90, 0.86, 0.16, obsidian, segs=40)
    mb.add_torus((0.0, -0.54, 0.0), major_r=0.86, minor_r=0.018, color=gold, u_segs=40, v_segs=10)
    add_sphere(mb, (0.0, -0.44, 0.0), radius=0.68, color=crimson, u_segs=28, v_segs=14, scale_xyz=(1.0, 0.34, 1.0))

    # Crown circlet band (flaring smoothly upward)
    crown_band = [
        (0.62, -0.34),
        (0.66, -0.18),
        (0.72, -0.04),
    ]
    add_lathe(mb, crown_band, color=gold, segs=32, smooth=False, cap_bottom=False, cap_top=False)
    mb.add_torus((0.0, -0.34, 0.0), major_r=0.63, minor_r=0.036, color=gold_light, u_segs=36, v_segs=10)
    mb.add_torus((0.0, -0.04, 0.0), major_r=0.72, minor_r=0.032, color=gold_light, u_segs=36, v_segs=10)

    # 8 tall faceted royal crown spires with crowning golden pearl orbs + alternating gemstones
    n_pts = 8
    for k in range(n_pts):
        ang = k * (2.0 * math.pi / n_pts)
        ca, sa = math.cos(ang), math.sin(ang)
        h_peak = 0.56 if k % 2 == 0 else 0.42
        # Faceted pointed crown spike flaring gently outward
        px, pz = 0.76 * ca, 0.76 * sa
        rx = -0.18 * sa
        rz = 0.18 * ca
        add_cone(mb, (px, -0.04 + h_peak * 0.5, pz), 0.155, h_peak, gold if k % 2 == 0 else gold_dark, segs=4, rot_xyz=(rx, ang, rz), smooth=False)
        # Pearl orb at peak tip
        tip_r = 0.76 + 0.18 * h_peak * 0.65
        add_sphere(mb, (tip_r * ca, -0.04 + h_peak + 0.03, tip_r * sa), 0.056 if k % 2 == 0 else 0.044, gold_light, u_segs=14, v_segs=8)
        # Alternating inlaid ruby & sapphire diamond gems around circlet waist
        gem_col = ruby if k % 2 == 0 else sapphire
        mb.add_crystal_prism((0.68 * ca, -0.19, 0.68 * sa), radius=0.062, body_h=0.02, tip_h=0.06, color=gem_col, sides=4, rot_xyz=(0.0, -ang, math.pi / 2))

    # Central royal finial orb rising inside crown
    add_sphere(mb, (0.0, 0.22, 0.0), 0.12, gold_light, u_segs=18, v_segs=12)

    return mb, 0.88, 0.18, (0.24, 0.42, -0.08)


def build_model_42_neon_lightning_3d() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """High-energy beveled 3D neon electric lightning bolt with cyan shockwave rings."""
    mb = MeshBuilder()
    obsidian = (0.18, 0.22, 0.30)
    amber = (1.00, 0.80, 0.14)
    gold_hot = (1.00, 0.94, 0.54)
    cyan = (0.08, 0.92, 1.00)

    # Built from two overlapping convex quadrilateral/triangle prisms (100% watertight!)
    # Upper bolt half (top-right down to mid-left notch)
    upper_outer = [(-0.08, 0.96), (0.48, 0.96), (0.08, 0.06), (-0.42, 0.06)]
    upper_inner = [(-0.02, 0.88), (0.38, 0.88), (0.04, 0.12), (-0.32, 0.12)]
    # Lower bolt half (mid-right down to sharp bottom-left tip)
    lower_outer = [(-0.08, 0.18), (0.46, 0.18), (-0.28, -0.96)]
    lower_inner = [(-0.04, 0.12), (0.36, 0.12), (-0.22, -0.82)]

    # Outer dark metallic bevel shell
    mb.add_extruded_polygon(upper_outer, depth=0.18, color=obsidian)
    mb.add_extruded_polygon(lower_outer, depth=0.18, color=obsidian)
    # Glowing amber-gold mid bevel + white-gold blazing core face
    mb.add_extruded_polygon(upper_inner, depth=0.23, color=amber)
    mb.add_extruded_polygon(lower_inner, depth=0.23, color=amber)
    # Bright central highlight ridge bars
    mb.add_box((0.02, 0.48, 0.0), (0.14, 0.62, 0.255), gold_hot, rot_xyz=(0.0, 0.0, -0.34))
    mb.add_box((0.02, -0.30, 0.0), (0.14, 0.68, 0.255), gold_hot, rot_xyz=(0.0, 0.0, -0.44))

    # Dual electric-cyan energy shockwave rings & floating micro-spark crystals
    mb.add_torus((0.0, 0.02, 0.0), major_r=0.76, minor_r=0.022, color=cyan, u_segs=48, v_segs=10, rot_xyz=(0.56, 0.2, 0.38))
    mb.add_torus((0.0, -0.06, 0.0), major_r=0.62, minor_r=0.016, color=amber, u_segs=44, v_segs=10, rot_xyz=(-0.62, -0.3, -0.32))
    for sx, sy, sz, col in [(0.62, 0.56, 0.22, cyan), (-0.64, -0.42, 0.18, cyan), (0.58, -0.52, -0.20, gold_hot), (-0.58, 0.46, -0.18, gold_hot)]:
        mb.add_crystal_prism((sx, sy, sz), radius=0.065, body_h=0.02, tip_h=0.09, color=col, sides=4)

    return mb, 0.72, 0.18, (0.16, 0.42, -0.06)


def build_model_43_minimalist_hourglass() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Architectural brushed-gold frame luxury hourglass with crystal bulbs & golden sand."""
    mb = MeshBuilder()
    gold = (0.94, 0.76, 0.30)
    obsidian = (0.14, 0.15, 0.20)
    glass = (0.76, 0.90, 0.98)
    sand = (0.96, 0.78, 0.36)
    sand_hi = (1.00, 0.88, 0.52)

    # Top and bottom stepped brushed-gold & obsidian end plates
    for sgn in (-1.0, 1.0):
        mb.add_cylinder((0.0, sgn * 0.92, 0.0), 0.66, 0.66, 0.08, obsidian, segs=44)
        mb.add_torus((0.0, sgn * 0.92, 0.0), major_r=0.66, minor_r=0.026, color=gold, u_segs=44, v_segs=10)
        mb.add_cylinder((0.0, sgn * 0.85, 0.0), 0.54, 0.54, 0.06, gold, segs=44)

    # 3 slender vertical brushed-gold tension frame rods with mid collars
    for k in range(3):
        ang = k * (2.0 * math.pi / 3.0) + math.pi / 6.0
        rx, rz = 0.56 * math.cos(ang), 0.56 * math.sin(ang)
        mb.add_cylinder((rx, 0.0, rz), 0.026, 0.026, 1.76, gold, segs=14)
        mb.add_cylinder((rx, 0.0, rz), 0.044, 0.044, 0.08, obsidian, segs=14)

    # Golden sand inside upper & lower chambers + slender falling sand stream
    # Upper funneling golden sand cone
    mb.add_cylinder((0.0, 0.46, 0.0), 0.05, 0.34, 0.42, sand, segs=28)
    mb.add_cylinder((0.0, 0.67, 0.0), 0.34, 0.34, 0.02, sand_hi, segs=28)
    # Slender vertical falling golden sand stream through neck
    mb.add_cylinder((0.0, -0.06, 0.0), 0.018, 0.018, 0.72, sand_hi, segs=12)
    # Lower accumulating golden sand mound
    add_cone(mb, (0.0, -0.58, 0.0), 0.42, 0.48, sand, segs=32, smooth=True)

    # Delicate sculpted crystal glass hourglass frame rings & vertical glass ribs around sand
    # (Open-rib crystal cage shows the glowing golden sand inside clearly in preview!)
    for gy, gr in [(-0.78, 0.46), (-0.48, 0.48), (-0.22, 0.28), (0.0, 0.095), (0.22, 0.28), (0.48, 0.48), (0.78, 0.46)]:
        mb.add_torus((0.0, gy, 0.0), major_r=gr, minor_r=0.013, color=glass, u_segs=36, v_segs=8)
    # Sculpted curved crystal meridian ribs hugging hourglass waist
    profile_pts = [(-0.80, 0.45), (-0.54, 0.49), (-0.26, 0.32), (0.0, 0.095), (0.26, 0.32), (0.54, 0.49), (0.80, 0.45)]
    for k in range(6):
        ang = k * math.pi / 3.0
        ca, sa = math.cos(ang), math.sin(ang)
        for i in range(len(profile_pts) - 1):
            y0, r0 = profile_pts[i]
            y1, r1 = profile_pts[i + 1]
            my, mr = 0.5 * (y0 + y1), 0.5 * (r0 + r1)
            seg_len = math.hypot(r1 - r0, y1 - y0)
            tilt = math.atan2(r1 - r0, y1 - y0)
            mb.add_box((mr * ca, my, mr * sa), (0.018, seg_len, 0.018), glass, rot_xyz=(0.0, -ang, -tilt))

    return mb, 0.76, 0.20, (0.18, 0.44, -0.07)


def build_model_44_vintage_typewriter() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Retro mid-century sage-teal mechanical typewriter with platen roller, paper sheet & 40 keys."""
    mb = MeshBuilder()
    sage = (0.22, 0.50, 0.46)
    sage_dark = (0.15, 0.36, 0.34)
    chrome = (0.86, 0.89, 0.92)
    rubber = (0.12, 0.13, 0.16)
    ivory = (0.96, 0.95, 0.90)
    paper = (0.98, 0.97, 0.94)
    accent_red = (0.82, 0.18, 0.20)

    # Lower keyboard deck chassis + upper rear ribbon-spool hood casing (facing +Z)
    mb.add_box((0.0, -0.34, 0.12), (1.36, 0.26, 1.04), sage)
    mb.add_box((0.0, -0.10, -0.16), (1.26, 0.34, 0.54), sage)
    mb.add_box((0.0, 0.09, -0.16), (1.16, 0.06, 0.44), sage_dark)
    # Recessed dark keywell deck under keys
    mb.add_box((0.0, -0.20, 0.34), (1.22, 0.05, 0.56), rubber)
    # Chrome front emblem trim strip + side metallic accents
    mb.add_box((0.0, 0.02, 0.12), (0.86, 0.04, 0.03), chrome)
    for sx in (-0.69, 0.69):
        mb.add_box((sx, -0.34, 0.12), (0.03, 0.06, 0.96), chrome)

    # Cylindrical black rubber platen carriage roller + chrome knobs + return lever
    mb.add_cylinder((0.0, 0.22, -0.22), 0.145, 0.145, 1.38, rubber, segs=28, rot_xyz=(0.0, 0.0, math.pi / 2))
    for sx in (-0.76, 0.76):
        mb.add_cylinder((sx, 0.22, -0.22), 0.09, 0.09, 0.14, chrome, segs=20, rot_xyz=(0.0, 0.0, math.pi / 2))
        mb.add_cylinder((sx * 1.07, 0.22, -0.22), 0.105, 0.105, 0.05, rubber, segs=20, rot_xyz=(0.0, 0.0, math.pi / 2))
    # Shiny chrome carriage return lever sweeping forward on left side
    mb.add_box((-0.66, 0.34, -0.02), (0.04, 0.04, 0.48), chrome)
    mb.add_box((-0.62, 0.34, 0.22), (0.14, 0.055, 0.055), chrome)
    # Chrome paper bail bar across front of platen
    mb.add_cylinder((0.0, 0.32, -0.10), 0.015, 0.015, 1.18, chrome, segs=10, rot_xyz=(0.0, 0.0, math.pi / 2))

    # Crisp blank white sheet of typing paper rising gracefully out of platen roller
    mb.add_box((0.0, 0.56, -0.26), (0.86, 0.64, 0.016), paper, rot_xyz=(-0.18, 0.0, 0.0))

    # 4 terraced rows of round chrome-rimmed ivory typewriter keys (36 circular keys + spacebar)
    row_specs = [
        (0.14, -0.05, 10),
        (0.26, -0.09, 10),
        (0.38, -0.13, 9),
        (0.50, -0.17, 7),
    ]
    for rz, ry, n_keys in row_specs:
        span_x = (n_keys - 1) * 0.108
        for k in range(n_keys):
            kx = -span_x * 0.5 + k * 0.108
            key_top_col = accent_red if (n_keys == 10 and k == 9 and rz < 0.20) else ivory
            mb.add_cylinder((kx, ry - 0.025, rz), 0.038, 0.038, 0.045, chrome, segs=14)
            mb.add_cylinder((kx, ry, rz), 0.033, 0.033, 0.022, key_top_col, segs=14)
    # Classic wide front spacebar
    mb.add_box((0.0, -0.19, 0.61), (0.58, 0.05, 0.07), rubber)
    mb.add_box((0.0, -0.165, 0.61), (0.54, 0.015, 0.05), chrome)

    # 4 rubber desk feet underneath
    for sx in (-0.54, 0.54):
        for sz in (-0.30, 0.50):
            mb.add_cylinder((sx, -0.50, sz), 0.07, 0.08, 0.06, rubber, segs=14)

    return mb, 0.44, 0.36, (0.30, 0.46, -0.10)


def build_v6_3d_models() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("model_33_仙侠悬浮青霜剑_XianxiaFlyingSword", build_model_33_xianxia_flying_sword),
        ("model_34_古风鎏金八卦铜镜_AncientBronzeMirror", build_model_34_ancient_bronze_mirror),
        ("model_35_古典竹简书卷_BambooScroll", build_model_35_bamboo_scroll),
        ("model_36_玉石莲花底座_JadeLotusPedestal", build_model_36_jade_lotus_pedestal),
        ("model_37_科幻悬浮侦察无人机_SciFiDrone", build_model_37_scifi_recon_drone),
        ("model_38_太空环形空间站_OrbitalRingStation", build_model_38_orbital_ring_station),
        ("model_39_极简透明玻璃展示罩_GlassDisplayDome", build_model_39_glass_display_dome),
        ("model_40_立体金属质感播放键_PlayButton3D", build_model_40_play_button_3d),
        ("model_41_鎏金几何皇冠徽章_GoldenCrown3D", build_model_41_golden_crown_3d),
        ("model_42_霓虹立体闪电图标_NeonLightning3D", build_model_42_neon_lightning_3d),
        ("model_43_极简金框玻璃沙漏_MinimalistHourglass", build_model_43_minimalist_hourglass),
        ("model_44_复古胶片打字机道具_VintageTypewriter", build_model_44_vintage_typewriter),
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


# ==================== 2. 16 NEW CRISP RGBA OVERLAYS & STICKERS (ui_49..ui_64) ====================


def build_ui_49_guofeng_gold_cloud_frame() -> None:
    """1080x1920 classical Chinese gold-foil cloud-fret vertical frame (strictly text-free RGBA)."""
    w, h = 1080, 1920
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    m = 52 * S
    # Soft dark backdrop shadow behind gold filigree so it pops on bright backgrounds
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rectangle((m, m, W - m, H - m), outline=(0, 0, 0, 165), width=14)
    sd.rectangle((m + 24, m + 24, W - m - 24, H - m - 24), outline=(0, 0, 0, 130), width=6)
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    canvas.alpha_composite(shadow)

    d = ImageDraw.Draw(canvas)
    gold = (244, 206, 118, 245)
    gold_hi = (255, 234, 166, 255)
    gold_soft = (224, 180, 88, 175)

    # Outer & recessed double gold ruling frames
    d.rectangle((m, m, W - m, H - m), outline=gold, width=7)
    d.rectangle((m + 24, m + 24, W - m - 24, H - m - 24), outline=gold_soft, width=3)

    # Ornate corner classical huiwen + auspicious cloud-scroll filigree motifs
    for cx, cy, dx, dy in [(m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
        # Double-stepped Chinese fretwork corner ornament
        pts = [
            (cx, cy + dy * 170), (cx + dx * 48, cy + dy * 170),
            (cx + dx * 48, cy + dy * 116), (cx + dx * 88, cy + dy * 116),
            (cx + dx * 88, cy + dy * 88), (cx + dx * 116, cy + dy * 88),
            (cx + dx * 116, cy + dy * 48), (cx + dx * 170, cy + dy * 48),
            (cx + dx * 170, cy),
        ]
        d.line(pts, fill=gold_hi, width=6, joint="curve")
        # Auspicious cloud curl arcs tucked inside corner fret
        for r_c, ox, oy in [(34, 62, 62), (22, 108, 44), (22, 44, 108)]:
            ex, ey = cx + dx * ox, cy + dy * oy
            d.ellipse((ex - r_c, ey - r_c, ex + r_c, ey + r_c), outline=gold, width=4)
        # Corner solid diamond stud
        px, py = cx + dx * 24, cy + dy * 24
        d.polygon([(px, py - 10), (px + 10, py), (px, py + 10), (px - 10, py)], fill=gold_hi)

    # Top & bottom centered symmetric cloud-medallion filigree finials
    for cy_mid, dy_s in [(m, 1), (H - m, -1)]:
        cx_m = W // 2
        d.polygon([(cx_m, cy_mid - 16), (cx_m + 34, cy_mid), (cx_m, cy_mid + 16), (cx_m - 34, cy_mid)], fill=(30, 22, 14, 210), outline=gold_hi, width=4)
        for sx in (-1, 1):
            d.arc((cx_m + sx * 36 - 30, cy_mid - 20, cx_m + sx * 36 + 30, cy_mid + 20), start=0, end=360, fill=gold, width=4)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_49_古风烫金云纹竖屏边框_1080x1920.png")


def build_ui_50_guofeng_xuan_title_slip() -> None:
    """1080x1920 classical vertical Xuan-paper blank title slip tucked cleanly on upper-right."""
    w, h = 1080, 1920
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Vertical classical book-slip positioned cleanly at top-right safe area
    bx, by, bw, bh = 824 * S, 210 * S, 168 * S, 760 * S

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((bx + 10, by + 18, bx + bw + 10, by + bh + 18), radius=12, fill=(0, 0, 0, 140))
    shadow = shadow.filter(ImageFilter.GaussianBlur(20))
    canvas.alpha_composite(shadow)

    # Silk brocade outer slip + textured aged Xuan-paper interior
    silk = make_gradient_rect(bw, bh, (214, 194, 154, 244), (198, 178, 138, 244), horizontal=False)
    silk = apply_rounded_mask(silk, radius=10)
    canvas.alpha_composite(silk, (bx, by))

    rng = np.random.default_rng(5001)
    pw, ph = bw - 34, bh - 44
    fiber = rng.normal(0.0, 4.0, size=(ph, pw)).astype(np.float32)
    r = np.clip(248.0 + fiber, 224, 255)
    g = np.clip(241.0 + fiber * 0.9, 216, 252)
    b = np.clip(224.0 + fiber * 0.8, 196, 240)
    a = np.full((ph, pw), 246.0, dtype=np.float32)
    paper = Image.fromarray(np.stack([r, g, b, a], axis=-1).astype(np.uint8), mode="RGBA")
    canvas.alpha_composite(paper, (bx + 17, by + 22))

    d = ImageDraw.Draw(canvas)
    cinnabar = (176, 46, 42, 225)
    gold = (192, 152, 74, 230)
    d.rectangle((bx + 17, by + 22, bx + bw - 17, by + bh - 22), outline=cinnabar, width=4)
    d.rectangle((bx + 29, by + 34, bx + bw - 29, by + bh - 34), outline=gold, width=2)

    # Top hanging silk cord loop & wooden clip accent
    cx = bx + bw // 2
    d.rounded_rectangle((bx - 8, by - 14, bx + bw + 8, by + 10), radius=8, fill=(58, 28, 18, 252), outline=gold, width=3)
    d.rounded_rectangle((bx - 8, by + bh - 10, bx + bw + 8, by + bh + 14), radius=8, fill=(58, 28, 18, 252), outline=gold, width=3)

    # Tiny blank decorative vermilion seal square at bottom of slip (strictly zero characters!)
    ss = 52
    d.rounded_rectangle((cx - ss // 2, by + bh - 118, cx + ss // 2, by + bh - 118 + ss), radius=6, fill=(182, 42, 38, 232), outline=(244, 218, 174, 210), width=2)
    d.rectangle((cx - ss // 2 + 12, by + bh - 106, cx + ss // 2 - 12, by + bh - 118 + ss - 12), outline=(250, 240, 220, 225), width=2)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_50_古风宣纸题签空竖条_1080x1920.png")


def build_ui_51_cyber_glitch_tech_frame() -> None:
    """1920x1080 cyberpunk RGB-split glitch neon tech border frame (strictly text-free RGBA)."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    m = 44
    # Offset RGB chromatic aberration glitch glow layers
    for dx, dy, col in [(-7, -3, (0, 242, 255, 195)), (7, 3, (255, 36, 148, 195))]:
        gl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        gd.rectangle((m + dx, m + dy, w - m + dx, h - m + dy), outline=col, width=8)
        gl = gl.filter(ImageFilter.GaussianBlur(7))
        img.alpha_composite(gl)

    d = ImageDraw.Draw(img)
    cyan = (0, 245, 255, 245)
    magenta = (255, 42, 162, 240)
    white = (242, 250, 255, 245)

    # Primary perimeter thin neon rail + corner angled cyber armor plates
    d.rectangle((m, m, w - m, h - m), outline=(0, 238, 255, 170), width=3)
    L = 112
    for sx, sy, dx, dy in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        d.line([(sx, sy + dy * L), (sx, sy), (sx + dx * L, sy)], fill=white, width=7)
        d.line([(sx + dx * 6, sy + dy * (L - 12)), (sx + dx * 6, sy + dy * 6), (sx + dx * (L - 12), sy + dy * 6)], fill=cyan if sx < w // 2 else magenta, width=4)

    # Deliberate horizontal RGB digital glitch tear slices hugging edges (center stays 100% spotless!)
    rng = np.random.default_rng(5109)
    glitch_bars = [
        (26, 210, 180, 7, cyan), (34, 218, 120, 5, magenta),
        (w - 240, 320, 210, 8, magenta), (w - 190, 330, 140, 5, cyan),
        (22, 740, 160, 6, magenta), (38, 748, 95, 5, white),
        (w - 210, 820, 175, 7, cyan), (w - 165, 828, 110, 4, white),
        (460, 32, 240, 6, cyan), (510, 40, 160, 4, magenta),
        (1180, h - 42, 260, 6, magenta), (1230, h - 34, 150, 4, cyan),
    ]
    for gx, gy, gw, gh, gcol in glitch_bars:
        d.rectangle((gx, gy, gx + gw, gy + gh), fill=gcol)
    # Extra micro glitch blocks strictly in outermost 48px border
    for _ in range(28):
        side = int(rng.integers(0, 2))
        gx = int(rng.integers(14, 58)) if side == 0 else int(rng.integers(w - 78, w - 20))
        gy = int(rng.integers(90, h - 90))
        gw = int(rng.integers(16, 42))
        gh = int(rng.integers(3, 8))
        d.rectangle((gx, gy, gx + gw, gy + gh), fill=cyan if rng.random() > 0.5 else magenta)

    img.save(OVERLAY_DIR / "ui_51_赛博霓虹故障科技画框_1920x1080.png")


def build_ui_52_cinema_sprocket_side_frame() -> None:
    """1920x1080 widescreen 35mm film sprocket dual side-rail decorative border (RGBA)."""
    w, h = 1920, 1080
    rail_w = 132
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Matte deep film-stock black left & right sprocket tracks + thin top/bottom cinema gate lips
    d.rectangle((0, 0, rail_w, h), fill=(12, 13, 16, 250))
    d.rectangle((w - rail_w, 0, w, h), fill=(12, 13, 16, 250))
    d.rectangle((rail_w, 0, w - rail_w, 22), fill=(12, 13, 16, 246))
    d.rectangle((rail_w, h - 22, w - rail_w, h), fill=(12, 13, 16, 246))

    # Punch crisp transparent 35mm sprocket holes down both side rails
    mask = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(mask)
    hw, hh = 56, 38
    for sy in range(28, h - 42, 88):
        md.rounded_rectangle((32, sy, 32 + hw, sy + hh), radius=9, fill=0)
        md.rounded_rectangle((w - 32 - hw, sy, w - 32, sy + hh), radius=9, fill=0)
    a_arr = np.array(img.getchannel("A"), dtype=np.float32) * (np.array(mask, dtype=np.float32) / 255.0)
    img.putalpha(Image.fromarray(np.clip(a_arr, 0, 255).astype(np.uint8), mode="L"))

    # Warm vintage amber-gold film gate separator lines & minimalist diamond registration marks
    d = ImageDraw.Draw(img)
    amber = (228, 178, 92, 195)
    d.line((rail_w - 14, 18, rail_w - 14, h - 18), fill=amber, width=3)
    d.line((w - rail_w + 14, 18, w - rail_w + 14, h - 18), fill=amber, width=3)
    d.rounded_rectangle((rail_w, 22, w - rail_w, h - 22), radius=14, outline=(228, 178, 92, 125), width=2)

    img.save(OVERLAY_DIR / "ui_52_电影胶片齿孔双边装饰框_1920x1080.png")


def build_ui_53_frosted_double_subtitle_bar() -> None:
    """1080x1920 minimalist frosted glass two-line subtitle backdrop bar (Douyin safe zone, blank)."""
    w, h = 1080, 1920
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    bx, by, bw, bh = 68 * S, 1316 * S, (w - 136) * S, 206 * S
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((bx, by + 16, bx + bw, by + bh + 16), radius=34, fill=(0, 0, 0, 145))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    canvas.alpha_composite(shadow)

    plate = make_gradient_rect(bw, bh, (14, 18, 28, 196), (24, 28, 42, 182), horizontal=False)
    plate = apply_rounded_mask(plate, radius=34)
    canvas.alpha_composite(plate, (bx, by))

    shine = make_gradient_rect(bw, bh // 2, (255, 255, 255, 30), (255, 255, 255, 0), horizontal=False)
    shine = apply_rounded_mask(shine, radius=34)
    canvas.alpha_composite(shine, (bx, by))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=34, outline=(255, 255, 255, 118), width=4)
    # Subtle delicate center divider between line 1 & line 2 + champagne gold top pill marker
    d.line((bx + 68 * S, by + bh // 2, bx + bw - 68 * S, by + bh // 2), fill=(255, 255, 255, 52), width=2)
    d.rounded_rectangle((W // 2 - 84 * S, by - 4, W // 2 + 84 * S, by + 8), radius=6, fill=(246, 208, 122, 240))

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_53_极简毛玻璃底部双行字幕底栏_1080x1920.png")


def build_ui_54_frosted_lower_third_blank() -> None:
    """1920x1080 minimalist frosted glass bottom-left name/identity empty card (strictly blank)."""
    w, h = 1920, 1080
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    bx, by, bw, bh = 88 * S, 824 * S, 690 * S, 164 * S
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((bx + 10, by + 18, bx + bw + 10, by + bh + 18), radius=28, fill=(0, 0, 0, 145))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(shadow)

    card = make_gradient_rect(bw, bh, (18, 24, 38, 206), (28, 36, 56, 178), horizontal=True)
    card = apply_rounded_mask(card, radius=28)
    canvas.alpha_composite(card, (bx, by))

    shine = make_gradient_rect(bw, bh // 2, (255, 255, 255, 34), (255, 255, 255, 0), horizontal=False)
    shine = apply_rounded_mask(shine, radius=28)
    canvas.alpha_composite(shine, (bx, by))

    # Crisp icy-cyan vertical accent bar on left edge
    bar = make_gradient_rect(18, bh - 44, (84, 238, 255, 255), (92, 134, 255, 255), horizontal=False)
    bar = apply_rounded_mask(bar, radius=9)
    canvas.alpha_composite(bar, (bx + 26, by + 22))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=28, outline=(224, 242, 255, 140), width=4)
    # Subtle separator between upper name row & lower title row
    d.line((bx + 76, by + int(bh * 0.56), bx + bw - 68, by + int(bh * 0.56)), fill=(255, 255, 255, 68), width=2)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_54_极简毛玻璃左下角人名身份空卡_1920x1080.png")


def build_ui_55_ecommerce_price_card() -> None:
    """1024x1024 luxury crimson-and-gold transparent e-commerce price comparison card sticker."""
    w, h = 1024, 1024
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    bx, by, bw, bh = 112 * S, 180 * S, 800 * S, 680 * S

    # Warm crimson-gold outer bloom
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((bx, by, bx + bw, by + bh), radius=48, outline=(255, 168, 56, 175), width=22)
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    canvas.alpha_composite(glow)

    # Main luxury deep crimson-velvet card body
    body = make_gradient_rect(bw, bh, (132, 14, 24, 242), (76, 8, 16, 242), horizontal=False)
    body = apply_rounded_mask(body, radius=46)
    canvas.alpha_composite(body, (bx, by))

    # Top overlapping champagne-gold header ribbon pill
    pw, ph = 480 * S, 108 * S
    px, py = (W - pw) // 2, by - ph // 2 + 8
    pill = make_gradient_rect(pw, ph, (255, 224, 134, 255), (222, 160, 48, 255), horizontal=True)
    pill = apply_rounded_mask(pill, radius=ph // 2)
    canvas.alpha_composite(pill, (px, py))

    # Upper muted comparison box (原价区) & Lower high-contrast gold-bordered promo price box (到手价区)
    up_box = (bx + 54 * S, by + 116 * S, bx + bw - 54 * S, by + 290 * S)
    lo_box = (bx + 54 * S, by + 340 * S, bx + bw - 54 * S, by + bh - 62 * S)
    promo = make_gradient_rect(lo_box[2] - lo_box[0], lo_box[3] - lo_box[1], (224, 34, 46, 250), (252, 118, 36, 250), horizontal=True)
    promo = apply_rounded_mask(promo, radius=32)
    canvas.alpha_composite(promo, (lo_box[0], lo_box[1]))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=46, outline=(252, 214, 122, 255), width=8)
    d.rounded_rectangle(up_box, radius=26, fill=(44, 8, 14, 185), outline=(255, 206, 136, 125), width=4)
    d.rounded_rectangle(lo_box, radius=32, outline=(255, 232, 152, 255), width=6)

    # Clean structural tags (leaving spacious blank fields for any custom numbers)
    draw_centered_text(d, (W / 2, py + ph / 2), "限时特惠价", load_font(FONT_HEITI, 46 * S), (96, 20, 12, 255))
    d.text((up_box[0] + 34 * S, up_box[1] + 24 * S), "日常参考价", font=load_font(FONT_HEITI, 30 * S), fill=(235, 198, 176, 215))
    # Subtle diagonal strike-through guide line in upper empty area
    d.line((up_box[0] + 240 * S, up_box[1] + 105 * S, up_box[2] - 60 * S, up_box[1] + 105 * S), fill=(255, 180, 160, 120), width=4)
    d.text((lo_box[0] + 34 * S, lo_box[1] + 26 * S), "直播专享价", font=load_font(FONT_HEITI, 34 * S), fill=(255, 242, 192, 250))

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_55_电商价格对比透明红金卡片_1024x1024.png")


def build_ui_56_handdrawn_highlighter_underlines() -> None:
    """1024x1024 drag-and-drop sheet of 5 organic hand-drawn fluorescent marker underlines (RGBA)."""
    w, h = 1024, 1024
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def draw_brush_stroke(
        pts: list[tuple[float, float]],
        col_main: tuple[int, int, int],
        col_core: tuple[int, int, int],
        base_rad: float,
    ) -> None:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.line(pts, fill=(*col_main, 165), width=int(base_rad * 2.5), joint="curve")
        glow = glow.filter(ImageFilter.GaussianBlur(16))
        canvas.alpha_composite(glow)

        d = ImageDraw.Draw(canvas)
        n = len(pts)
        for i, (px, py) in enumerate(pts):
            u = i / max(n - 1, 1)
            taper = min(1.0, (u + 0.04) * 7.0) * min(1.0, (1.04 - u) * 7.0)
            rad = max(5.0, base_rad * (0.85 + 0.25 * math.sin(u * 9.0)) * taper)
            d.ellipse((px - rad, py - rad, px + rad, py + rad), fill=(*col_main, 238))
            cr = rad * 0.45
            d.ellipse((px - cr, py - cr, px + cr, py + cr), fill=(*col_core, 210))

    xs = np.linspace(110 * S, 914 * S, 160)
    # 1. Bright neon yellow gently arched swipe
    p1 = [(float(x), float(150 * S - 24 * S * math.sin(math.pi * i / 159))) for i, x in enumerate(xs)]
    draw_brush_stroke(p1, (255, 236, 38), (255, 252, 178), 22.0)

    # 2. Coral-red energetic double underline
    p2a = [(float(x), float(320 * S - 12 * S * math.sin(math.pi * i / 159))) for i, x in enumerate(xs)]
    p2b = [(float(x), float(368 * S - 10 * S * math.sin(math.pi * i / 159))) for i, x in enumerate(xs[12:-16])]
    draw_brush_stroke(p2a, (255, 76, 86), (255, 192, 188), 16.0)
    draw_brush_stroke(p2b, (255, 96, 78), (255, 206, 186), 13.0)

    # 3. Electric cyan playful wavy underline
    p3 = [(float(x), float(534 * S + 22 * S * math.sin(2.0 * math.pi * 4.5 * i / 159))) for i, x in enumerate(xs)]
    draw_brush_stroke(p3, (0, 232, 255), (178, 252, 255), 16.0)

    # 4. Fluorescent lime-green bold tapered marker swipe
    p4 = [(float(x), float(710 * S + 14 * S * math.cos(math.pi * i / 159))) for i, x in enumerate(xs)]
    draw_brush_stroke(p4, (112, 248, 72), (218, 255, 190), 25.0)

    # 5. Warm amber-gold sweeping curved flourish
    p5 = [(float(x), float(880 * S - 36 * S * math.sin(math.pi * i / 159) + 14 * S * math.sin(2 * math.pi * i / 159))) for i, x in enumerate(xs)]
    draw_brush_stroke(p5, (255, 184, 42), (255, 240, 172), 18.0)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_56_手绘高亮荧光下划线组贴纸_1024x1024.png")


def build_ui_57_dashed_callout_arrows() -> None:
    """1024x1024 drag-and-drop sticker sheet of 4 crisp dashed pointer/callout arrows (RGBA)."""
    w, h = 1024, 1024
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def draw_dashed_path(pts: list[tuple[float, float]], col: tuple[int, int, int, int], width: int, dash_len: float, gap_len: float) -> None:
        # Shadow pass
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        d = ImageDraw.Draw(canvas)

        acc = 0.0
        draw_on = True
        seg_cur: list[tuple[float, float]] = [pts[0]]
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            L = math.hypot(x1 - x0, y1 - y0)
            if L < 1e-4:
                continue
            pos = 0.0
            while pos < L:
                lim = dash_len if draw_on else gap_len
                rem = lim - acc
                step = min(rem, L - pos)
                pos += step
                acc += step
                nx = x0 + (x1 - x0) * (pos / L)
                ny = y0 + (y1 - y0) * (pos / L)
                if draw_on:
                    seg_cur.append((nx, ny))
                if acc >= lim - 1e-4:
                    if draw_on and len(seg_cur) >= 2:
                        sd.line(seg_cur, fill=(0, 0, 0, 150), width=width + 6, joint="curve")
                    draw_on = not draw_on
                    acc = 0.0
                    seg_cur = [(nx, ny)] if draw_on else []
        if draw_on and len(seg_cur) >= 2:
            sd.line(seg_cur, fill=(0, 0, 0, 150), width=width + 6, joint="curve")
        sh = sh.filter(ImageFilter.GaussianBlur(7))
        canvas.alpha_composite(sh)

        # Foreground crisp pass
        d = ImageDraw.Draw(canvas)
        acc = 0.0
        draw_on = True
        seg_cur = [pts[0]]
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            L = math.hypot(x1 - x0, y1 - y0)
            if L < 1e-4:
                continue
            pos = 0.0
            while pos < L:
                lim = dash_len if draw_on else gap_len
                rem = lim - acc
                step = min(rem, L - pos)
                pos += step
                acc += step
                nx = x0 + (x1 - x0) * (pos / L)
                ny = y0 + (y1 - y0) * (pos / L)
                if draw_on:
                    seg_cur.append((nx, ny))
                if acc >= lim - 1e-4:
                    if draw_on and len(seg_cur) >= 2:
                        d.line(seg_cur, fill=col, width=width, joint="curve")
                    draw_on = not draw_on
                    acc = 0.0
                    seg_cur = [(nx, ny)] if draw_on else []
        if draw_on and len(seg_cur) >= 2:
            d.line(seg_cur, fill=col, width=width, joint="curve")

        # Arrowhead at final point
        ex, ey = pts[-1]
        px, py = pts[-2]
        ang = math.atan2(ey - py, ex - px)
        ah = 36 * S
        p_l = (ex - ah * math.cos(ang - 0.52), ey - ah * math.sin(ang - 0.52))
        p_r = (ex - ah * math.cos(ang + 0.52), ey - ah * math.sin(ang + 0.52))
        d.line([p_l, (ex, ey), p_r], fill=col, width=width + 2, joint="curve")

    # 1. Top-left: Curved golden dashed arc arrow
    arc1 = []
    for i in range(60):
        u = i / 59.0
        th = math.pi * (0.95 - 0.72 * u)
        arc1.append((270 * S + 185 * S * math.cos(th), 340 * S - 210 * S * math.sin(th)))
    draw_dashed_path(arc1, (255, 222, 108, 255), 14, 34, 22)

    # 2. Top-right: Crisp cyan 90-deg L-bend callout leader arrow with start target dot
    l_pts = [(570 * S, 130 * S), (570 * S, 360 * S), (900 * S, 360 * S)]
    draw_dashed_path(l_pts, (64, 240, 255, 255), 13, 30, 20)
    d = ImageDraw.Draw(canvas)
    d.ellipse((570 * S - 20, 130 * S - 20, 570 * S + 20, 130 * S + 20), fill=(64, 240, 255, 255))

    # 3. Bottom-left: Pure white diagonal elbow leader pointer with glowing bullseye dot
    e_pts = [(110 * S, 890 * S), (280 * S, 640 * S), (465 * S, 640 * S)]
    draw_dashed_path(e_pts, (252, 254, 255, 255), 13, 28, 18)
    d = ImageDraw.Draw(canvas)
    d.ellipse((110 * S - 24, 890 * S - 24, 110 * S + 24, 890 * S + 24), outline=(252, 254, 255, 255), width=6)
    d.ellipse((110 * S - 10, 890 * S - 10, 110 * S + 10, 890 * S + 10), fill=(255, 92, 92, 255))

    # 4. Bottom-right: Coral-red dynamic S-curve dashed arrow
    s_pts = []
    for i in range(70):
        u = i / 69.0
        x = (560 + 340 * u) * S
        y = (870 - 270 * u + 72 * math.sin(2.0 * math.pi * u)) * S
        s_pts.append((x, y))
    draw_dashed_path(s_pts, (255, 96, 84, 255), 14, 32, 20)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_57_虚线指示箭头折线贴纸_1024x1024.png")


def build_ui_58_lens_halation_vignette_edge() -> None:
    """1920x1080 soft breathing lens-vignette & warm optical halation transparent border (RGBA)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    nx = (xx - w * 0.5) / (w * 0.5)
    ny = (yy - h * 0.5) / (h * 0.5)
    r_ell = np.sqrt(nx * nx + ny * ny)

    # Pure transparent center (r_ell < 0.64), smooth organic dark optical edge vignette toward corners
    vig = np.clip((r_ell - 0.64) / 0.72, 0.0, 1.0) ** 2.0
    # Warm golden optical halation bloom along left & right edges
    halo_l = np.exp(-((xx / 280.0) ** 2 + ((yy - h * 0.32) / 480.0) ** 2)) * 0.62
    halo_r = np.exp(-(((w - 1 - xx) / 260.0) ** 2 + ((yy - h * 0.72) / 460.0) ** 2)) * 0.54
    halo = np.clip(halo_l + halo_r, 0.0, 1.0)

    # Blend dark vignette & warm corner halation cleanly into RGBA
    a_vig = np.where(r_ell > 0.64, np.clip(vig * 228.0, 0.0, 228.0), 0.0)
    a_halo = np.where(halo > 0.025, np.clip(halo * 165.0, 0.0, 165.0), 0.0)
    alpha = np.clip(a_vig + a_halo * (1.0 - a_vig / 255.0), 0.0, 240.0)

    w_h = a_halo / np.maximum(a_vig + a_halo, 1e-4)
    r = np.clip(14.0 * (1.0 - w_h) + 255.0 * w_h, 0, 255)
    g = np.clip(12.0 * (1.0 - w_h) + 184.0 * w_h, 0, 255)
    b = np.clip(18.0 * (1.0 - w_h) + 102.0 * w_h, 0, 255)

    arr = np.stack([r, g, b, alpha], axis=-1).astype(np.uint8)
    Image.fromarray(arr, mode="RGBA").save(OVERLAY_DIR / "ui_58_镜头光晕暗角呼吸渐变透明边_1920x1080.png")


def build_ui_59_triple_vertical_compare_grid() -> None:
    """1080x1920 sleek 3-panel vertical comparison split-screen frame (RGBA, text-free)."""
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (14, 16, 22, 246))

    # Cut 3 crisp equal transparent rounded viewports stacked vertically
    mask = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(mask)
    mx = 42
    win_h = 576
    ys = [44, 44 + win_h + 52, 44 + 2 * (win_h + 52)]
    for wy in ys:
        md.rounded_rectangle((mx, wy, w - mx, wy + win_h), radius=24, fill=0)
    a_arr = np.array(img.getchannel("A"), dtype=np.float32) * (np.array(mask, dtype=np.float32) / 255.0)
    img.putalpha(Image.fromarray(np.clip(a_arr, 0, 255).astype(np.uint8), mode="L"))

    # Champagne-gold & icy-white architectural rim strokes + divider diamond ornaments
    d = ImageDraw.Draw(img)
    gold = (242, 206, 124, 235)
    for wy in ys:
        d.rounded_rectangle((mx - 2, wy - 2, w - mx + 2, wy + win_h + 2), radius=25, outline=gold, width=4)
    for dy in (ys[0] + win_h + 26, ys[1] + win_h + 26):
        d.line((180, dy, w - 180, dy), fill=(255, 255, 255, 95), width=2)
        d.polygon([(w // 2, dy - 8), (w // 2 + 12, dy), (w // 2, dy + 8), (w // 2 - 12, dy)], fill=gold)

    img.save(OVERLAY_DIR / "ui_59_三宫格竖屏对比分割画框_1080x1920.png")


def build_ui_60_polaroid_blank_frame() -> None:
    """1080x1920 authentic vintage Polaroid blank photo frame centered on transparent canvas."""
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Classic Polaroid aspect proportions centered cleanly in 9:16
    px0, py0, px1, py1 = 88, 310, 992, 1490
    pw, ph = px1 - px0, py1 - py0

    # Soft studio drop shadow
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((px0 + 8, py0 + 18, px1 + 8, py1 + 18), radius=10, fill=(0, 0, 0, 155))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    img.alpha_composite(shadow)

    # Warm vintage matte Polaroid cardstock with delicate paper grain
    rng = np.random.default_rng(6007)
    grain = rng.normal(0.0, 3.2, size=(ph, pw)).astype(np.float32)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    shade = 1.0 - 0.03 * (yy / ph)
    r = np.clip(246.0 * shade + grain, 224, 255)
    g = np.clip(243.0 * shade + grain, 220, 252)
    b = np.clip(236.0 * shade + grain, 212, 246)
    a = np.full((ph, pw), 252.0, dtype=np.float32)
    card = Image.fromarray(np.stack([r, g, b, a], axis=-1).astype(np.uint8), mode="RGBA")
    card = apply_rounded_mask(card, radius=10)
    img.alpha_composite(card, (px0, py0))

    # Cut pure transparent square Polaroid picture aperture cleanly
    wx0, wy0, wx1, wy1 = px0 + 58, py0 + 62, px1 - 58, py0 + 62 + (pw - 116)
    mask = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(mask)
    md.rectangle((wx0, wy0, wx1, wy1), fill=0)
    a_arr = np.array(img.getchannel("A"), dtype=np.float32) * (np.array(mask, dtype=np.float32) / 255.0)
    img.putalpha(Image.fromarray(np.clip(a_arr, 0, 255).astype(np.uint8), mode="L"))

    # Subtle inner recessed bezel shadow along aperture edges
    d = ImageDraw.Draw(img)
    d.rectangle((wx0 - 2, wy0 - 2, wx1 + 2, wy1 + 2), outline=(182, 176, 166, 215), width=3)
    d.rounded_rectangle((px0, py0, px1, py1), radius=10, outline=(255, 255, 255, 195), width=2)

    img.save(OVERLAY_DIR / "ui_60_拍立得复古相框留白空模板_1080x1920.png")


def build_ui_61_gradient_glow_focus_ring() -> None:
    """1024x1024 luminous sweep-gradient spotlight focus ring sticker (RGBA, text-free)."""
    w, h = 1024, 1024
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.5, h * 0.5
    dx, dy = xx - cx, yy - cy
    rad = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)  # -pi..pi

    # Smooth angular iridescent gradient (cyan -> electric violet -> warm gold -> cyan)
    u = (ang + math.pi) / (2.0 * math.pi)
    r_c = np.clip(128.0 + 127.0 * np.cos(2.0 * math.pi * (u - 0.12)), 20, 255)
    g_c = np.clip(138.0 + 116.0 * np.cos(2.0 * math.pi * (u - 0.48)), 40, 255)
    b_c = np.clip(152.0 + 102.0 * np.cos(2.0 * math.pi * (u - 0.78)), 50, 255)

    # Primary ring (R=356) + soft optical bloom + crisp delicate inner companion ring (R=318)
    d1 = np.abs(rad - 356.0)
    core1 = np.exp(-((d1 / 12.0) ** 2))
    glow1 = np.exp(-((d1 / 52.0) ** 2)) * 0.65
    d2 = np.abs(rad - 314.0)
    core2 = np.exp(-((d2 / 3.5) ** 2)) * 0.85

    energy = np.clip(core1 + glow1 + core2, 0.0, 1.0)
    # Pure zero alpha in interior center & outer corners
    alpha = np.where(energy > 0.02, np.clip(energy * 252.0, 0.0, 252.0), 0.0)
    # Brighten ring core toward gleaming white
    wh = np.clip(core1 * 0.72 + core2 * 0.55, 0.0, 1.0)
    r = np.clip(r_c * (1.0 - wh) + 255.0 * wh, 0, 255)
    g = np.clip(g_c * (1.0 - wh) + 255.0 * wh, 0, 255)
    b = np.clip(b_c * (1.0 - wh) + 255.0 * wh, 0, 255)

    img = Image.fromarray(np.stack([r, g, b, alpha], axis=-1).astype(np.uint8), mode="RGBA")
    # Add 2 delicate optical 4-point star glints perched cleanly on the ring highlight
    d = ImageDraw.Draw(img)
    for ga, gs in [(-0.72, 42), (2.35, 30)]:
        gx, gy = cx + 356.0 * math.cos(ga), cy + 356.0 * math.sin(ga)
        pts = [
            (gx, gy - gs), (gx + gs * 0.16, gy - gs * 0.16), (gx + gs, gy),
            (gx + gs * 0.16, gy + gs * 0.16), (gx, gy + gs),
            (gx - gs * 0.16, gy + gs * 0.16), (gx - gs, gy), (gx - gs * 0.16, gy - gs * 0.16),
        ]
        d.polygon(pts, fill=(255, 255, 255, 245))

    img.save(OVERLAY_DIR / "ui_61_渐变流光高亮聚焦圆环贴纸_1024x1024.png")


def build_ui_62_minimal_three_bar_data_widget() -> None:
    """1920x1080 minimalist 3-tier blank data progress bar HUD widget (RGBA, text-free)."""
    w, h = 1920, 1080
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Clean floating frosted glass data widget placed in lower-left safe area
    bx, by, bw, bh = 88 * S, 690 * S, 610 * S, 304 * S
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((bx + 10, by + 18, bx + bw + 10, by + bh + 18), radius=30, fill=(0, 0, 0, 145))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(shadow)

    panel = make_gradient_rect(bw, bh, (14, 20, 34, 212), (24, 30, 48, 194), horizontal=True)
    panel = apply_rounded_mask(panel, radius=30)
    canvas.alpha_composite(panel, (bx, by))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=30, outline=(255, 255, 255, 112), width=4)

    # Three clean blank metric tracks with distinct gradient progress fills (82%, 64%, 44%)
    bars = [
        (0.82, (0, 224, 255, 255), (68, 134, 255, 255)),
        (0.64, (58, 236, 162, 255), (0, 194, 224, 255)),
        (0.44, (255, 196, 62, 255), (255, 96, 84, 255)),
    ]
    tx = bx + 48 * S
    tw = bw - 96 * S
    th = 24 * S
    for idx, (frac, c1, c2) in enumerate(bars):
        ry = by + (76 + idx * 84) * S
        # Small glowing circular dot marker on left above empty label lane
        d.ellipse((tx, ry - 30 * S, tx + 16 * S, ry - 14 * S), fill=c1)
        d.rounded_rectangle((tx + 28 * S, ry - 26 * S, tx + 148 * S, ry - 18 * S), radius=4, fill=(255, 255, 255, 86))
        # Empty rounded track
        d.rounded_rectangle((tx, ry, tx + tw, ry + th), radius=th // 2, fill=(255, 255, 255, 38))
        # Active gradient bar fill
        fw = int(tw * frac)
        fill_img = make_gradient_rect(fw, th, c1, c2, horizontal=True)
        fill_img = apply_rounded_mask(fill_img, radius=th // 2)
        canvas.alpha_composite(fill_img, (tx, ry))
        d = ImageDraw.Draw(canvas)
        d.ellipse((tx + fw - 14 * S, ry + th // 2 - 14 * S, tx + fw + 14 * S, ry + th // 2 + 14 * S), fill=(255, 255, 255, 255), outline=c2, width=4)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_62_极简数据进度条三段空组件_1920x1080.png")


def build_ui_63_suspense_red_blue_pulse_badge() -> None:
    """1024x1024 suspense thriller red-and-blue dual siren pulse corner alert sticker (RGBA)."""
    w, h = 1024, 1024
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx, cy = W // 2, H // 2

    # Split left-crimson / right-electric-blue tactical siren outer glow arcs
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r_ring, wd in [(410 * S, 18), (332 * S, 24), (252 * S, 30)]:
        gd.arc((cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring), start=98, end=262, fill=(255, 36, 56, 210), width=wd)
        gd.arc((cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring), start=-82, end=82, fill=(32, 152, 255, 210), width=wd)
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    canvas.alpha_composite(glow)

    d = ImageDraw.Draw(canvas)
    # Crisp segmented concentric siren pulse rings
    for r_ring, wd, alp in [(410 * S, 7, 155), (332 * S, 10, 215), (252 * S, 14, 250)]:
        d.arc((cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring), start=102, end=258, fill=(255, 58, 72, alp), width=wd)
        d.arc((cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring), start=-78, end=78, fill=(56, 178, 255, alp), width=wd)

    # Central chamfered dark tactical octagonal badge housing crisp warning triangle icon
    R_oct = 196 * S
    oct_pts = [
        (cx + R_oct * math.cos(math.pi / 8 + k * math.pi / 4), cy + R_oct * math.sin(math.pi / 8 + k * math.pi / 4))
        for k in range(8)
    ]
    d.polygon(oct_pts, fill=(14, 16, 26, 246), outline=(255, 255, 255, 215), width=8)
    draw_warning_triangle(d, cx, cy + 8 * S, 186 * S, (255, 62, 68, 255), (255, 244, 212, 255))

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_63_悬疑红蓝警示脉冲角标贴纸_1024x1024.png")


def build_ui_64_gold_starburst_dividers() -> None:
    """1920x1080 luxury champagne-gold starburst ornamental divider-line collection (RGBA)."""
    w, h = 1920, 1080
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx = W // 2

    def draw_4pt_star(draw: ImageDraw.ImageDraw, x: float, y: float, r_big: float, r_small: float, fill: tuple[int, int, int, int]) -> None:
        pts = [
            (x, y - r_big), (x + r_small, y - r_small), (x + r_big, y),
            (x + r_small, y + r_small), (x, y + r_big),
            (x - r_small, y + r_small), (x - r_big, y), (x - r_small, y - r_small),
        ]
        draw.polygon(pts, fill=fill)

    def draw_tapered_gold_rule(y_pos: int, half_len: int, thickness: int) -> None:
        # Smooth alpha taper from center outward to transparent tips
        lw = half_len * 2
        t = np.linspace(-1.0, 1.0, lw, dtype=np.float32)
        env = np.clip(1.0 - np.abs(t) ** 1.65, 0.0, 1.0)
        arr = np.zeros((thickness, lw, 4), dtype=np.uint8)
        arr[:, :, 0] = 248
        arr[:, :, 1] = 212
        arr[:, :, 2] = 122
        arr[:, :, 3] = np.clip(env * 245.0, 0, 245).astype(np.uint8)[None, :]
        canvas.alpha_composite(Image.fromarray(arr, mode="RGBA"), (cx - half_len, y_pos - thickness // 2))

    gold_hi = (255, 236, 168, 255)
    gold = (242, 200, 108, 245)

    # Subtle warm glow layer behind the 4 dividers
    ys = [210 * S, 430 * S, 650 * S, 870 * S]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for y_p in ys:
        gd.line((cx - 640 * S, y_p, cx + 640 * S, y_p), fill=(255, 204, 88, 130), width=14)
        draw_4pt_star(gd, cx, y_p, 52 * S, 12 * S, (255, 214, 108, 175))
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    canvas.alpha_composite(glow)

    # Divider 1: Grand 4-point starburst centerpiece + dual side sparkle dots
    draw_tapered_gold_rule(ys[0], 780 * S, 6)
    d = ImageDraw.Draw(canvas)
    draw_4pt_star(d, cx, ys[0], 48 * S, 10 * S, gold_hi)
    for sx in (-1, 1):
        draw_4pt_star(d, cx + sx * 96 * S, ys[0], 20 * S, 5 * S, gold)
        d.ellipse((cx + sx * 158 * S - 7, ys[0] - 7, cx + sx * 158 * S + 7, ys[0] + 7), fill=gold_hi)

    # Divider 2: Double hairline + interlocking classical gold diamonds
    draw_tapered_gold_rule(ys[1] - 10, 740 * S, 4)
    draw_tapered_gold_rule(ys[1] + 10, 740 * S, 4)
    d = ImageDraw.Draw(canvas)
    for dx_off, r_d in [(0, 28 * S), (-46 * S, 16 * S), (46 * S, 16 * S)]:
        px = cx + dx_off
        d.polygon([(px, ys[1] - r_d), (px + r_d, ys[1]), (px, ys[1] + r_d), (px - r_d, ys[1])], fill=(28, 22, 14, 200), outline=gold_hi, width=5)

    # Divider 3: Celestial crescent-arc brackets + 5-point star triplet
    draw_tapered_gold_rule(ys[2], 760 * S, 5)
    d = ImageDraw.Draw(canvas)
    draw_star(d, cx, ys[2], 32 * S, 14 * S, gold_hi)
    for sx in (-1, 1):
        draw_star(d, cx + sx * 76 * S, ys[2], 18 * S, 8 * S, gold)
        d.arc((cx + sx * 124 * S - 26 * S, ys[2] - 26 * S, cx + sx * 124 * S + 26 * S, ys[2] + 26 * S), start=0, end=360, fill=gold, width=4)

    # Divider 4: Ultra-minimalist fine tapered luxury cinema hairline with twin pearl nodes
    draw_tapered_gold_rule(ys[3], 820 * S, 5)
    d = ImageDraw.Draw(canvas)
    d.polygon([(cx, ys[3] - 12 * S), (cx + 26 * S, ys[3]), (cx, ys[3] + 12 * S), (cx - 26 * S, ys[3])], fill=gold_hi)
    for sx in (-1, 1):
        d.ellipse((cx + sx * 52 * S - 8, ys[3] - 8, cx + sx * 52 * S + 8, ys[3] + 8), fill=gold)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_64_烫金星芒装饰分割线组_1920x1080.png")


def build_v6_overlays() -> None:
    OVERLAY_DIR.mkdir(parents=True, exist_ok=True)
    build_ui_49_guofeng_gold_cloud_frame()
    build_ui_50_guofeng_xuan_title_slip()
    build_ui_51_cyber_glitch_tech_frame()
    build_ui_52_cinema_sprocket_side_frame()
    build_ui_53_frosted_double_subtitle_bar()
    build_ui_54_frosted_lower_third_blank()
    build_ui_55_ecommerce_price_card()
    build_ui_56_handdrawn_highlighter_underlines()
    build_ui_57_dashed_callout_arrows()
    build_ui_58_lens_halation_vignette_edge()
    build_ui_59_triple_vertical_compare_grid()
    build_ui_60_polaroid_blank_frame()
    build_ui_61_gradient_glow_focus_ring()
    build_ui_62_minimal_three_bar_data_widget()
    build_ui_63_suspense_red_blue_pulse_badge()
    build_ui_64_gold_starburst_dividers()
    print("[OK] Generated 16 new crisp RGBA PNG overlays & stickers (ui_49..ui_64).")


# ==================== SELF-VERIFICATION ====================


def verify_v6_outputs() -> None:
    errors: list[str] = []

    model_stems = [
        "model_33_仙侠悬浮青霜剑_XianxiaFlyingSword",
        "model_34_古风鎏金八卦铜镜_AncientBronzeMirror",
        "model_35_古典竹简书卷_BambooScroll",
        "model_36_玉石莲花底座_JadeLotusPedestal",
        "model_37_科幻悬浮侦察无人机_SciFiDrone",
        "model_38_太空环形空间站_OrbitalRingStation",
        "model_39_极简透明玻璃展示罩_GlassDisplayDome",
        "model_40_立体金属质感播放键_PlayButton3D",
        "model_41_鎏金几何皇冠徽章_GoldenCrown3D",
        "model_42_霓虹立体闪电图标_NeonLightning3D",
        "model_43_极简金框玻璃沙漏_MinimalistHourglass",
        "model_44_复古胶片打字机道具_VintageTypewriter",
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
        if len(accs) < 4 or "min" not in accs[0] or "max" not in accs[0] or accs[0].get("count", 0) <= 0 or accs[3].get("count", 0) // 3 <= 20:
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
                if pim.size != (1024, 1024):
                    errors.append(f"Preview wrong size {prev.name}: {pim.size} != (1024, 1024)")

    ui_expected = [
        ("ui_49_古风烫金云纹竖屏边框_1080x1920.png", (1080, 1920)),
        ("ui_50_古风宣纸题签空竖条_1080x1920.png", (1080, 1920)),
        ("ui_51_赛博霓虹故障科技画框_1920x1080.png", (1920, 1080)),
        ("ui_52_电影胶片齿孔双边装饰框_1920x1080.png", (1920, 1080)),
        ("ui_53_极简毛玻璃底部双行字幕底栏_1080x1920.png", (1080, 1920)),
        ("ui_54_极简毛玻璃左下角人名身份空卡_1920x1080.png", (1920, 1080)),
        ("ui_55_电商价格对比透明红金卡片_1024x1024.png", (1024, 1024)),
        ("ui_56_手绘高亮荧光下划线组贴纸_1024x1024.png", (1024, 1024)),
        ("ui_57_虚线指示箭头折线贴纸_1024x1024.png", (1024, 1024)),
        ("ui_58_镜头光晕暗角呼吸渐变透明边_1920x1080.png", (1920, 1080)),
        ("ui_59_三宫格竖屏对比分割画框_1080x1920.png", (1080, 1920)),
        ("ui_60_拍立得复古相框留白空模板_1080x1920.png", (1080, 1920)),
        ("ui_61_渐变流光高亮聚焦圆环贴纸_1024x1024.png", (1024, 1024)),
        ("ui_62_极简数据进度条三段空组件_1920x1080.png", (1920, 1080)),
        ("ui_63_悬疑红蓝警示脉冲角标贴纸_1024x1024.png", (1024, 1024)),
        ("ui_64_烫金星芒装饰分割线组_1920x1080.png", (1920, 1080)),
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
        raise RuntimeError("V6 Round 4 verification failed:\n  - " + "\n  - ".join(errors))
    print("[ALL V6 ROUND 4 3D MODELS (12) + OVERLAYS (16) SELF-VERIFIED OK]")


def main() -> None:
    build_v6_3d_models()
    build_v6_overlays()
    verify_v6_outputs()


if __name__ == "__main__":
    main()
