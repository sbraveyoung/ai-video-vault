#!/usr/bin/env python3
"""Procedural glTF 2.0 3D Props Part B (model_77..model_80).
Strictly props/objects — ZERO humans, faces, or animals.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
import numpy as np

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_3d_models import MeshBuilder
from build_v5_3d_and_overlays_pack2 import add_arc_torus, add_lathe, add_sphere
from v12_models_73_76 import add_strut


def build_model_77_scifi_data_prism() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_77: Sci-Fi Holographic Data Prism Monolith with emitter base & gyro containment rings."""
    mb = MeshBuilder()
    obsidian = (0.11, 0.13, 0.17)
    titanium = (0.34, 0.38, 0.46)
    cyan = (0.14, 0.88, 0.98)
    electric = (0.38, 0.68, 1.00)
    magenta = (0.88, 0.34, 0.96)

    # Stepped octagonal holographic projector plinth
    mb.add_cylinder((0.0, -0.96, 0.0), 0.72, 0.64, 0.14, obsidian, segs=8, smooth=False)
    mb.add_cylinder((0.0, -0.84, 0.0), 0.56, 0.48, 0.12, titanium, segs=8, smooth=False)
    mb.add_cylinder((0.0, -0.75, 0.0), 0.38, 0.34, 0.06, obsidian, segs=8, smooth=False)
    mb.add_torus((0.0, -0.72, 0.0), 0.35, 0.022, cyan, u_segs=40, v_segs=12)
    mb.add_torus((0.0, -0.89, 0.0), 0.62, 0.016, electric, u_segs=40, v_segs=10)

    # Four angled emitter pylons on plinth pointing upward toward prism core
    for k in range(4):
        a = math.pi * 0.5 * k + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        add_strut(mb, (0.58 * ca, -0.88, 0.58 * sa), (0.36 * ca, -0.44, 0.36 * sa), 0.048, 0.026, titanium, segs=8)
        add_sphere(mb, (0.35 * ca, -0.42, 0.35 * sa), 0.036, cyan, u_segs=14, v_segs=10)

    # Levitating faceted hexagonal crystalline energy data prism core
    mb.add_crystal_prism((0.0, 0.16, 0.0), radius=0.34, body_h=0.82, tip_h=0.38, color=cyan, sides=6)
    # Inner glowing faceted accent shards & vertical energy rails
    for k in range(6):
        a = 2.0 * math.pi * k / 6.0
        ca, sa = math.cos(a), math.sin(a)
        add_strut(mb, (0.36 * ca, -0.24, 0.36 * sa), (0.36 * ca, 0.56, 0.36 * sa), 0.016, 0.016, obsidian, segs=8)
        if k % 2 == 0:
            mb.add_crystal_prism((0.52 * ca, 0.18 + 0.12 * (k - 2) * 0.25, 0.52 * sa), radius=0.075, body_h=0.22, tip_h=0.11, color=magenta, sides=6, rot_xyz=(0.15, a, 0.2))

    # Twin tilted holographic orbital gyro rings + orbiting data nodes
    mb.add_torus((0.0, 0.16, 0.0), 0.68, 0.020, electric, u_segs=56, v_segs=12, rot_xyz=(0.48, 0.0, 0.34))
    mb.add_torus((0.0, 0.16, 0.0), 0.80, 0.016, cyan, u_segs=56, v_segs=12, rot_xyz=(-0.54, 0.42, -0.28))
    mb.add_torus((0.0, 0.16, 0.0), 0.52, 0.012, magenta, u_segs=48, v_segs=10, rot_xyz=(0.08, 0.0, -0.14))
    for k in range(8):
        a = 2.0 * math.pi * k / 8.0
        mb.add_box((0.52 * math.cos(a), 0.16 + 0.07 * math.sin(a), 0.52 * math.sin(a)), (0.05, 0.05, 0.05), cyan, rot_xyz=(a, a * 0.5, 0.0))

    # Top crown collector spire
    mb.add_torus((0.0, 0.96, 0.0), 0.18, 0.014, electric, u_segs=32, v_segs=10)
    mb.add_crystal_prism((0.0, 1.02, 0.0), radius=0.06, body_h=0.08, tip_h=0.12, color=magenta, sides=6)

    return mb, 0.52, 0.20, (0.20, 0.48, -0.05)


def build_model_78_carved_wood_window() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_78: Classical Chinese Palace Carved Wooden Lattice Window Frame (古风雕花木窗棂)."""
    mb = MeshBuilder()
    redwood = (0.44, 0.14, 0.10)
    redwood_dk = (0.30, 0.09, 0.07)
    gilt = (0.82, 0.64, 0.28)
    paper = (0.94, 0.91, 0.83)

    W, H = 1.68, 1.96
    D_out = 0.16
    # Outer thick mortise-and-tenon palace frame
    mb.add_box((0.0, H * 0.5, 0.0), (W + 0.14, 0.14, D_out + 0.04), redwood_dk)  # carved lintel
    mb.add_box((0.0, -H * 0.5, 0.0), (W + 0.16, 0.14, D_out + 0.06), redwood_dk)  # projecting sill
    mb.add_box((-W * 0.5 + 0.06, 0.0, 0.0), (0.12, H - 0.10, D_out), redwood)
    mb.add_box((W * 0.5 - 0.06, 0.0, 0.0), (0.12, H - 0.10, D_out), redwood)

    # Inner recessed sub-frame moulding
    iw, ih = W - 0.24, H - 0.24
    mb.add_box((0.0, ih * 0.5, 0.0), (iw, 0.05, 0.10), redwood_dk)
    mb.add_box((0.0, -ih * 0.5, 0.0), (iw, 0.05, 0.10), redwood_dk)
    mb.add_box((-iw * 0.5, 0.0, 0.0), (0.05, ih, 0.10), redwood_dk)
    mb.add_box((iw * 0.5, 0.0, 0.0), (0.05, ih, 0.10), redwood_dk)

    # Subtle translucent warm Xuan-paper backing sheet recessed slightly behind lattice
    mb.add_box((0.0, 0.0, -0.028), (iw - 0.02, ih - 0.02, 0.012), paper)

    # Horizontal transoms dividing top decorative header, main center medallion panel, and bottom skirt
    for ty in (0.58, -0.58):
        mb.add_box((0.0, ty, 0.0), (iw, 0.055, 0.095), redwood)

    # Central octagonal medallion fretwork (八角团花窗心) + radiating lattice spokes
    r_oct = 0.42
    pts_oct = [(r_oct * math.cos(math.pi * 0.125 + k * math.pi * 0.25), r_oct * math.sin(math.pi * 0.125 + k * math.pi * 0.25)) for k in range(8)]
    for k in range(8):
        p0 = (pts_oct[k][0], pts_oct[k][1], 0.015)
        p1 = (pts_oct[(k + 1) % 8][0], pts_oct[(k + 1) % 8][1], 0.015)
        add_strut(mb, p0, p1, 0.022, 0.022, redwood, segs=8)
    # Inner concentric gilt octagonal emblem ring
    r_in = 0.21
    pts_in = [(r_in * math.cos(math.pi * 0.125 + k * math.pi * 0.25), r_in * math.sin(math.pi * 0.125 + k * math.pi * 0.25)) for k in range(8)]
    for k in range(8):
        add_strut(mb, (pts_in[k][0], pts_in[k][1], 0.018), (pts_in[(k + 1) % 8][0], pts_in[(k + 1) % 8][1], 0.018), 0.016, 0.016, gilt, segs=8)
        # Diagonal spoke from inner octagon to outer octagon
        add_strut(mb, (pts_in[k][0], pts_in[k][1], 0.015), (pts_oct[k][0], pts_oct[k][1], 0.015), 0.014, 0.014, redwood, segs=8)
    mb.add_box((0.0, 0.0, 0.020), (0.11, 0.11, 0.036), gilt, rot_xyz=(0.0, 0.0, math.pi * 0.25))

    # Main vertical & horizontal lattice mullions framing the central octagon
    for vx in (-0.54, -0.38, 0.38, 0.54):
        mb.add_box((vx, 0.0, 0.012), (0.034, 1.16, 0.056), redwood)
    for hy in (-0.40, 0.40):
        mb.add_box((-0.55, hy, 0.012), (0.34, 0.034, 0.056), redwood)
        mb.add_box((0.55, hy, 0.012), (0.34, 0.034, 0.056), redwood)
    # Cardinal connectors from octagon to transoms & outer frame
    mb.add_box((0.0, 0.49, 0.012), (0.042, 0.20, 0.060), redwood)
    mb.add_box((0.0, -0.49, 0.012), (0.042, 0.20, 0.060), redwood)
    mb.add_box((-0.56, 0.0, 0.012), (0.32, 0.042, 0.060), redwood)
    mb.add_box((0.56, 0.0, 0.012), (0.32, 0.042, 0.060), redwood)

    # Upper & lower classic Hui-wen / fretwork key-pattern grid bars
    for zone_y in (0.72, -0.72):
        mb.add_box((0.0, zone_y, 0.012), (iw - 0.06, 0.030, 0.050), redwood)
        for gx in (-0.56, -0.28, 0.0, 0.28, 0.56):
            mb.add_box((gx, zone_y, 0.012), (0.030, 0.26, 0.050), redwood)
            mb.add_box((gx, zone_y, 0.022), (0.075, 0.075, 0.030), gilt)

    # Corner brass hardware brackets on main frame
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            mb.add_box((sx * (W * 0.5 - 0.07), sy * (H * 0.5 - 0.07), 0.085), (0.14, 0.14, 0.018), gilt)

    return mb, 0.18, 0.52, (0.12, 0.36, -0.02)


def build_model_79_pourover_coffee_set() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_79: Minimalist Glass Pour-Over Coffee Server, V60 Dripper & Gooseneck Kettle on oak tray."""
    mb = MeshBuilder()
    oak = (0.64, 0.45, 0.26)
    oak_dk = (0.48, 0.32, 0.18)
    glass = (0.80, 0.88, 0.92)
    coffee = (0.20, 0.09, 0.04)
    ceramic = (0.94, 0.93, 0.90)
    matte_blk = (0.14, 0.15, 0.17)
    steel = (0.76, 0.78, 0.81)

    # Minimalist oval/rounded-corner oak serving tray
    mb.add_box((0.0, -0.56, 0.0), (2.10, 0.07, 1.12), oak)
    mb.add_box((0.0, -0.51, -0.54), (2.10, 0.06, 0.05), oak_dk)
    mb.add_box((0.0, -0.51, 0.54), (2.10, 0.06, 0.05), oak_dk)
    mb.add_box((-1.03, -0.51, 0.0), (0.05, 0.06, 1.12), oak_dk)
    mb.add_box((1.03, -0.51, 0.0), (0.05, 0.06, 1.12), oak_dk)

    # LEFT: Borosilicate Glass Range Server Carafe + Brewed Coffee + Fluted V60 Dripper
    cx = -0.46
    # Dark brewed coffee volume inside lower carafe
    add_lathe(mb, [(0.31, -0.48), (0.34, -0.36), (0.31, -0.18)], coffee, segs=36, center=(cx, 0.0, 0.0))
    # Ribbed clear glass carafe outer shell (beveled silhouette)
    carafe_prof = [
        (0.32, -0.51), (0.37, -0.44), (0.38, -0.26), (0.32, -0.06), (0.26, 0.06), (0.28, 0.11),
    ]
    add_lathe(mb, carafe_prof, glass, segs=40, center=(cx, 0.0, 0.0), cap_bottom=True, cap_top=False)
    # Glass server handle loop
    add_arc_torus(mb, (cx - 0.34, -0.20, 0.0), 0.17, 0.024, math.pi * 0.5, math.pi * 1.5, glass, u_segs=22, v_segs=10, rot_xyz=(math.pi * 0.5, 0.0, 0.0))
    # V60 Conical Ceramic Dripper seated atop carafe + collar flange + filter rim
    mb.add_cylinder((cx, 0.12, 0.0), 0.30, 0.30, 0.025, ceramic, segs=40)
    add_lathe(mb, [(0.11, 0.13), (0.22, 0.34), (0.35, 0.56), (0.33, 0.56)], ceramic, segs=40, center=(cx, 0.0, 0.0), cap_bottom=False, cap_top=False)
    # Spiral interior ridges hint + conical unbleached paper filter rim peaking out
    add_lathe(mb, [(0.26, 0.44), (0.34, 0.62), (0.33, 0.62)], (0.90, 0.84, 0.74), segs=36, center=(cx, 0.0, 0.0), cap_bottom=False, cap_top=False)
    # Dripper loop handle
    add_arc_torus(mb, (cx - 0.27, 0.35, 0.0), 0.12, 0.020, math.pi * 0.55, math.pi * 1.45, ceramic, u_segs=20, v_segs=10, rot_xyz=(math.pi * 0.5, 0.0, 0.0))

    # RIGHT: Matte-Black Stainless Gooseneck Pouring Kettle with walnut lid knob
    kx = 0.48
    kettle_prof = [
        (0.36, -0.51), (0.39, -0.44), (0.36, -0.14), (0.30, 0.18), (0.28, 0.22),
    ]
    add_lathe(mb, kettle_prof, matte_blk, segs=44, center=(kx, 0.0, 0.0))
    # Steel collar + domed lid + walnut spherical knob
    mb.add_torus((kx, 0.215, 0.0), 0.285, 0.012, steel, u_segs=40, v_segs=10)
    add_lathe(mb, [(0.27, 0.22), (0.22, 0.27), (0.04, 0.29)], matte_blk, segs=36, center=(kx, 0.0, 0.0))
    mb.add_cylinder((kx, 0.32, 0.0), 0.028, 0.024, 0.06, steel, segs=18)
    add_sphere(mb, (kx, 0.37, 0.0), 0.056, oak_dk, u_segs=18, v_segs=12)
    # Ergonomic matte-black counterbalanced handle (right side)
    h_pts = [
        (kx + 0.30, 0.14, 0.0), (kx + 0.50, 0.12, 0.0),
        (kx + 0.52, -0.18, 0.0), (kx + 0.44, -0.40, 0.0),
    ]
    for a, b in zip(h_pts[:-1], h_pts[1:]):
        add_strut(mb, a, b, 0.028, 0.026, matte_blk, segs=14)
    # Iconic slender curved gooseneck pouring spout reaching smoothly toward V60 dripper!
    s_pts = [
        (kx - 0.34, -0.40, 0.0),
        (kx - 0.48, -0.26, 0.0),
        (kx - 0.54, 0.02, 0.0),
        (kx - 0.58, 0.28, 0.0),
        (kx - 0.68, 0.38, 0.0),
    ]
    for i, (a, b) in enumerate(zip(s_pts[:-1], s_pts[1:])):
        r0 = 0.036 - i * 0.005
        r1 = 0.031 - i * 0.005
        add_strut(mb, a, b, r0, r1, matte_blk, segs=16)

    return mb, 0.38, 0.22, (0.22, 0.46, -0.04)


def build_model_80_cinema_stanchion() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_80: Red-Carpet Cinema VIP Gold Stanchion Posts with Draped Crimson Velvet Rope."""
    mb = MeshBuilder()
    gold = (0.88, 0.72, 0.28)
    gold_dk = (0.64, 0.50, 0.18)
    velvet = (0.68, 0.07, 0.10)
    velvet_hi = (0.80, 0.12, 0.15)
    rubber = (0.12, 0.12, 0.13)

    post_xs = (-0.88, 0.88)
    for px in post_xs:
        # Weighted domed brass base with black floor-protector rubber ring
        mb.add_cylinder((px, -0.94, 0.0), 0.32, 0.32, 0.035, rubber, segs=40)
        base_prof = [
            (0.31, -0.92), (0.30, -0.86), (0.24, -0.78), (0.14, -0.73), (0.09, -0.70),
        ]
        add_lathe(mb, base_prof, gold, segs=40, center=(px, 0.0, 0.0))
        mb.add_torus((px, -0.71, 0.0), 0.095, 0.016, gold_dk, u_segs=32, v_segs=10)

        # Tall polished cylindrical stanchion post with decorative neck collars
        mb.add_cylinder((px, 0.04, 0.0), 0.056, 0.054, 1.50, gold, segs=32)
        mb.add_torus((px, 0.66, 0.0), 0.078, 0.020, gold_dk, u_segs=32, v_segs=12)
        # 4-way rope hook attachment collar ring with 4 eyelets
        mb.add_cylinder((px, 0.74, 0.0), 0.074, 0.074, 0.06, gold_dk, segs=28)
        for k in range(4):
            a = k * math.pi * 0.5
            mb.add_torus((px + 0.088 * math.cos(a), 0.74, 0.088 * math.sin(a)), 0.024, 0.008, gold, u_segs=18, v_segs=8, rot_xyz=(0.0, a, math.pi * 0.5))

        # Classic spherical cinema finial crown atop stanchion
        add_lathe(mb, [(0.054, 0.77), (0.044, 0.83), (0.055, 0.87)], gold, segs=28, center=(px, 0.0, 0.0))
        add_sphere(mb, (px, 0.97, 0.0), 0.115, gold, u_segs=28, v_segs=18)
        mb.add_torus((px, 0.87, 0.0), 0.058, 0.012, gold_dk, u_segs=24, v_segs=8)

    # Lush catenary-draped crimson velvet rope spanning between the two stanchions
    n_seg = 28
    x_start, x_end = -0.77, 0.77
    y_attach = 0.72
    sag = 0.54
    rope_pts = []
    for i in range(n_seg + 1):
        u = i / float(n_seg)  # 0..1
        x = x_start + (x_end - x_start) * u
        # Authentic smooth catenary curve
        t = (u - 0.5) * 2.0  # -1..1
        y = y_attach - sag * (1.0 - t * t) * (1.0 - 0.12 * (1.0 - t * t))
        rope_pts.append((x, y, 0.0))

    # Build thick twisted-look crimson velvet rope with slight braid alternating shade
    for i in range(n_seg):
        col = velvet if (i % 2 == 0) else velvet_hi
        add_strut(mb, rope_pts[i], rope_pts[i + 1], 0.052, 0.052, col, segs=18)

    # Gold cylindrical snap-hook ferrules at both ends of velvet rope
    for idx_a, idx_b in [(0, 1), (n_seg, n_seg - 1)]:
        p0, p1 = rope_pts[idx_a], rope_pts[idx_b]
        p_fer = (
            p0[0] + (p1[0] - p0[0]) * 1.35,
            p0[1] + (p1[1] - p0[1]) * 1.35,
            0.0,
        )
        add_strut(mb, p0, p_fer, 0.060, 0.058, gold, segs=20)
        # Snap clasp link hooking onto post eyelet
        hook_x = -0.80 if idx_a == 0 else 0.80
        add_strut(mb, (hook_x, 0.74, 0.0), p0, 0.022, 0.028, gold_dk, segs=14)

    return mb, 0.78, 0.24, (0.16, 0.38, -0.04)
