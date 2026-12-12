#!/usr/bin/env python3
"""Procedural glTF 2.0 3D Architectural Set Pieces Part A (model_57..model_64).
Strictly architectural/prop geometry — ZERO humans, faces, or animals.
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
from build_v5_3d_and_overlays_pack2 import add_arc_torus, add_cone, add_lathe, add_sphere


def _add_tube_segment(
    mb: MeshBuilder,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    radius: float,
    color: tuple[float, float, float],
    segs: int = 10,
) -> None:
    """Connect two 3D points with a clean cylinder strut."""
    v0 = np.array(p0, dtype=np.float64)
    v1 = np.array(p1, dtype=np.float64)
    d = v1 - v0
    length = float(np.linalg.norm(d))
    if length < 1e-5:
        return
    dn = d / length
    mid = tuple(((v0 + v1) * 0.5).tolist())
    # Align Y-axis cylinder to dn via Euler XYZ
    yaw = math.atan2(dn[0], dn[2])
    horiz = math.hypot(dn[0], dn[2])
    pitch = math.atan2(horiz, dn[1])
    # Direct basis construction for exact alignment without gimbal drift
    up = np.array([0.0, 1.0, 0.0]) if abs(dn[1]) < 0.99 else np.array([1.0, 0.0, 0.0])
    u = np.cross(up, dn)
    u /= np.linalg.norm(u)
    w = np.cross(dn, u)
    ang = np.linspace(0.0, 2.0 * math.pi, segs, endpoint=False)
    ca, sa = np.cos(ang)[:, None], np.sin(ang)[:, None]
    ring0 = v0[None, :] + radius * (ca * u[None, :] + sa * w[None, :])
    ring1 = v1[None, :] + radius * (ca * u[None, :] + sa * w[None, :])
    verts = np.vstack([ring0, ring1]).astype(np.float32)
    tris = []
    for k in range(segs):
        kn = (k + 1) % segs
        tris.append([k, k + segs, kn + segs])
        tris.append([k, kn + segs, kn])
    mb.add_mesh(verts, np.array(tris, dtype=np.uint32), color, smooth=True)


def build_model_57_moon_gate() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_57: Classical Chinese courtyard Moon Gate (月亮门) with tiled coping eaves & circular portal."""
    mb = MeshBuilder()
    plaster = (0.90, 0.89, 0.85)
    stone = (0.52, 0.54, 0.56)
    tile = (0.24, 0.27, 0.31)
    wood = (0.42, 0.16, 0.12)

    # Base plinth & stepped stone threshold
    mb.add_box((0.0, -0.82, 0.0), (2.75, 0.16, 0.62), stone)
    mb.add_box((0.0, -0.68, 0.0), (1.05, 0.12, 0.72), (0.64, 0.66, 0.68))

    # Build whitewashed courtyard wall around circular opening (r=0.72) using radial wedge blocks
    r_in = 0.72
    half_w = 1.30
    y_bot, y_top = -0.74, 0.94
    cy = 0.04
    n_seg = 36
    for k in range(n_seg):
        a0 = 2.0 * math.pi * k / n_seg
        a1 = 2.0 * math.pi * (k + 1) / n_seg
        am = 0.5 * (a0 + a1)
        x_in0, y_in0 = r_in * math.cos(a0), cy + r_in * math.sin(a0)
        x_in1, y_in1 = r_in * math.cos(a1), cy + r_in * math.sin(a1)
        # Skip bottom walk-through threshold sector
        if y_in0 < -0.58 and y_in1 < -0.58:
            continue
        # Project outer points cleanly onto rectangular courtyard wall boundary
        def outer_pt(ang: float) -> tuple[float, float]:
            ca, sa = math.cos(ang), math.sin(ang)
            tx = (half_w / abs(ca)) if abs(ca) > 1e-4 else 1e6
            ty = ((y_top - cy) / sa) if sa > 1e-4 else (((cy - y_bot) / (-sa)) if sa < -1e-4 else 1e6)
            t = min(tx, ty)
            return max(-half_w, min(half_w, t * ca)), max(y_bot, min(y_top, cy + t * sa))
        xo0, yo0 = outer_pt(a0)
        xo1, yo1 = outer_pt(a1)
        # Extruded wall wedge quad (z = -0.14..+0.14)
        poly = [(x_in0, y_in0), (xo0, yo0), (xo1, yo1), (x_in1, y_in1)]
        mb.add_extruded_polygon(poly, depth=0.28, color=plaster, center=(0.0, 0.0, 0.0))

    # Carved granite ring lining the circular moon gate opening
    mb.add_torus((0.0, cy, 0.0), major_r=r_in, minor_r=0.068, color=stone, u_segs=42, v_segs=12, rot_xyz=(math.pi * 0.5, 0.0, 0.0))

    # Traditional pitched gray-tile courtyard wall coping roof & ornamental ridge
    mb.add_box((0.0, 0.99, 0.0), (2.86, 0.09, 0.52), wood)
    mb.add_box((0.0, 1.07, 0.14), (2.94, 0.07, 0.36), tile, rot_xyz=(0.34, 0.0, 0.0))
    mb.add_box((0.0, 1.07, -0.14), (2.94, 0.07, 0.36), tile, rot_xyz=(-0.34, 0.0, 0.0))
    mb.add_box((0.0, 1.15, 0.0), (2.98, 0.09, 0.10), (0.32, 0.35, 0.40))
    for sx in (-1.38, 1.38):
        mb.add_box((sx, 1.22, 0.0), (0.14, 0.12, 0.12), tile, rot_xyz=(0.0, 0.0, 0.25 if sx > 0 else -0.25))
        # Flanking carved garden stone posts
        mb.add_box((sx * 0.88, -0.46, 0.32), (0.16, 0.56, 0.16), stone)
        add_sphere(mb, (sx * 0.88, -0.14, 0.32), 0.09, (0.72, 0.74, 0.76), u_segs=14, v_segs=10)

    return mb, 0.18, 0.62, (0.16, 0.42, -0.04)


def build_model_58_classical_arch_corridor() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_58: Classical 3-bay vaulted stone archway corridor with checkered marble floor."""
    mb = MeshBuilder()
    marble_l = (0.90, 0.88, 0.84)
    marble_d = (0.34, 0.36, 0.40)
    limestone = (0.82, 0.77, 0.68)
    gold_trim = (0.86, 0.72, 0.34)

    # Checkered marble corridor floor (4 x 6 tiles)
    for ix in range(4):
        for iz in range(6):
            tx = -0.66 + ix * 0.44
            tz = -1.10 + iz * 0.44
            col = marble_l if (ix + iz) % 2 == 0 else marble_d
            mb.add_box((tx, -0.86, tz), (0.43, 0.10, 0.43), col)

    # 4 structural arch frames spaced along Z forming a 3-bay perspective corridor
    z_bays = [-1.12, -0.37, 0.37, 1.12]
    for zb in z_bays:
        for sx in (-0.84, 0.84):
            # Plinth, fluted column, and capital
            mb.add_box((sx, -0.72, zb), (0.28, 0.18, 0.28), limestone)
            mb.add_cylinder((sx, -0.16, zb), 0.105, 0.095, 0.96, marble_l, segs=18)
            mb.add_box((sx, 0.36, zb), (0.26, 0.12, 0.26), gold_trim)
        # Overhead semicircular transverse vault arch
        add_arc_torus(mb, (0.0, 0.40, zb), major_r=0.84, minor_r=0.095, u_start=0.0, u_end=math.pi, color=limestone, u_segs=22, v_segs=10, rot_xyz=(-math.pi * 0.5, 0.0, 0.0))

    # Longitudinal side arcades + upper cornice beams + roof slab
    for sx in (-0.84, 0.84):
        mb.add_box((sx, 0.48, 0.0), (0.22, 0.14, 2.52), limestone)
        for ib in range(3):
            zm = 0.5 * (z_bays[ib] + z_bays[ib + 1])
            add_arc_torus(mb, (sx, 0.34, zm), major_r=0.37, minor_r=0.065, u_start=0.0, u_end=math.pi, color=marble_l, u_segs=16, v_segs=8, rot_xyz=(-math.pi * 0.5, math.pi * 0.5, 0.0))
    # Vaulted ceiling spine & coffered roof deck
    mb.add_box((0.0, 1.28, 0.0), (1.96, 0.12, 2.56), limestone)
    mb.add_box((0.0, 1.20, 0.0), (0.22, 0.09, 2.50), gold_trim)

    return mb, 0.24, 0.52, (0.14, 0.46, -0.04)


def build_model_59_spiral_staircase() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_59: Sculptural architectural spiral staircase with central brass column & helical railing."""
    mb = MeshBuilder()
    oak = (0.64, 0.42, 0.24)
    marble = (0.90, 0.89, 0.86)
    brass = (0.92, 0.76, 0.34)
    iron = (0.22, 0.24, 0.28)

    # Circular marble plinth + central brushed-brass core column
    mb.add_cylinder((0.0, -1.04, 0.0), 1.06, 1.02, 0.12, marble, segs=36)
    mb.add_cylinder((0.0, 0.04, 0.0), 0.14, 0.14, 2.16, brass, segs=24)
    add_sphere(mb, (0.0, 1.16, 0.0), 0.17, brass, u_segs=18, v_segs=12)

    n_steps = 18
    rail_pts = []
    for k in range(n_steps):
        ang = 2.0 * math.pi * k / n_steps
        y = -0.92 + 1.92 * (k / (n_steps - 1))
        ca, sa = math.cos(ang), math.sin(ang)
        # Cantilevered radial stair tread
        r_mid = 0.54
        mb.add_box((r_mid * ca, y, r_mid * sa), (0.78, 0.065, 0.26), oak, rot_xyz=(0.0, -ang, 0.0))
        # Subtle brass underside support bracket
        mb.add_box((0.46 * ca, y - 0.045, 0.46 * sa), (0.64, 0.025, 0.07), iron, rot_xyz=(0.0, -ang, 0.0))
        # Outer vertical iron baluster post
        r_rail = 0.89
        bx, bz = r_rail * ca, r_rail * sa
        mb.add_cylinder((bx, y + 0.26, bz), 0.018, 0.018, 0.52, iron, segs=8)
        rail_pts.append((bx, y + 0.52, bz))

    # Swept continuous helical brass handrail connecting baluster tops
    for k in range(len(rail_pts) - 1):
        _add_tube_segment(mb, rail_pts[k], rail_pts[k + 1], 0.032, brass, segs=10)
    # Top landing balcony arc deck
    mb.add_box((0.55, 1.02, 0.0), (0.85, 0.08, 0.55), marble)

    return mb, 0.56, 0.34, (0.24, 0.48, -0.06)


def build_model_60_scifi_glowing_tunnel() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_60: Modular sci-fi glowing energy bulkhead tunnel with neon rib conduits & grated catwalk."""
    mb = MeshBuilder()
    hull = (0.18, 0.22, 0.28)
    steel = (0.34, 0.40, 0.48)
    cyan = (0.14, 0.90, 1.00)
    magenta = (0.95, 0.24, 0.78)

    # 5 octagonal bulkhead rings along Z
    z_rings = [-1.20, -0.60, 0.0, 0.60, 1.20]
    r_out, r_in = 1.02, 0.82
    for idx, zr in enumerate(z_rings):
        glow = cyan if idx % 2 == 0 else magenta
        for k in range(8):
            a = math.pi / 8.0 + 2.0 * math.pi * k / 8.0
            ca, sa = math.cos(a), math.sin(a)
            # Heavy octagonal armor bulkhead segment
            mb.add_box((r_out * ca, r_out * sa, zr), (0.22, 0.82, 0.24), hull, rot_xyz=(0.0, 0.0, a))
            # Inner emissive neon conduit rib
            mb.add_box((r_in * ca, r_in * sa, zr), (0.06, 0.66, 0.08), glow, rot_xyz=(0.0, 0.0, a))

    # Longitudinal structural spine rails & overhead energy strip
    for k in range(8):
        a = 2.0 * math.pi * k / 8.0
        mb.add_box((0.94 * math.cos(a), 0.94 * math.sin(a), 0.0), (0.10, 0.10, 2.65), steel, rot_xyz=(0.0, 0.0, a))
    mb.add_box((0.0, 0.86, 0.0), (0.20, 0.05, 2.62), cyan)

    # Central metallic grated walkway deck + side safety light rails
    mb.add_box((0.0, -0.78, 0.0), (1.06, 0.10, 2.68), steel)
    for sx in (-0.48, 0.48):
        mb.add_box((sx, -0.71, 0.0), (0.05, 0.05, 2.66), cyan)
    for gz in np.linspace(-1.15, 1.15, 11):
        mb.add_box((0.0, -0.72, float(gz)), (0.86, 0.03, 0.06), (0.24, 0.28, 0.34))

    return mb, 0.66, 0.26, (0.12, 0.42, -0.04)


def build_model_61_broadcast_anchor_desk() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_61: Modern curved broadcast newsroom anchor desk with cyan LED front accent & dais."""
    mb = MeshBuilder()
    obsidian = (0.12, 0.15, 0.20)
    pearl = (0.90, 0.92, 0.95)
    glass = (0.58, 0.82, 0.95)
    cyan = (0.12, 0.88, 1.00)
    crimson = (0.92, 0.20, 0.26)

    # Illuminated circular studio floor dais
    mb.add_cylinder((0.0, -0.64, 0.0), 1.48, 1.44, 0.12, obsidian, segs=40)
    mb.add_torus((0.0, -0.58, 0.0), 1.44, 0.025, cyan, u_segs=42, v_segs=10)

    # Curved sweeping C-shaped broadcast desk built from 14 faceted arc segments
    n_seg = 14
    r_desk = 0.86
    for k in range(n_seg):
        u = -0.62 * math.pi + (1.24 * math.pi) * (k + 0.5) / n_seg
        cx, cz = r_desk * math.sin(u), r_desk * math.cos(u) - 0.18
        # Lower dark glossy body
        mb.add_box((cx, -0.24, cz), (0.28, 0.68, 0.38), obsidian, rot_xyz=(0.0, u, 0.0))
        # Outer white sculptural front fascia panel
        fx, fz = (r_desk + 0.19) * math.sin(u), (r_desk + 0.19) * math.cos(u) - 0.18
        mb.add_box((fx, -0.22, fz), (0.26, 0.48, 0.05), pearl, rot_xyz=(0.0, u, 0.0))
        # Glowing cyan & crimson broadcast LED accent stripes
        mb.add_box((fx * 1.02, -0.02, fz + 0.02 * math.cos(u)), (0.27, 0.045, 0.04), cyan, rot_xyz=(0.0, u, 0.0))
        if 4 <= k <= 9:
            mb.add_box((fx * 1.02, -0.44, fz + 0.02 * math.cos(u)), (0.27, 0.045, 0.04), crimson, rot_xyz=(0.0, u, 0.0))
        # Beveled translucent studio desktop surface
        mb.add_box((cx, 0.14, cz), (0.31, 0.06, 0.52), glass, rot_xyz=(0.0, u, 0.0))

    # Recessed sleek dual presenter tablets/monitors on desktop
    for sx in (-0.36, 0.36):
        mb.add_box((sx, 0.25, 0.58), (0.34, 0.20, 0.03), (0.16, 0.20, 0.26), rot_xyz=(-0.38, -sx * 0.45, 0.0))
        mb.add_box((sx, 0.25, 0.56), (0.30, 0.16, 0.02), (0.22, 0.65, 0.88), rot_xyz=(-0.38, -sx * 0.45, 0.0))

    return mb, 0.48, 0.22, (0.24, 0.48, -0.05)


def build_model_62_roman_colonnade() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_62: Roman marble temple colonnade with stepped stylobate, 6 fluted columns & pediment."""
    mb = MeshBuilder()
    marble = (0.92, 0.90, 0.86)
    cream = (0.84, 0.80, 0.74)
    gold = (0.88, 0.74, 0.36)
    terracotta = (0.68, 0.32, 0.22)

    # 3-tier stepped marble stylobate platform
    mb.add_box((0.0, -0.86, 0.0), (2.56, 0.12, 1.38), cream)
    mb.add_box((0.0, -0.74, 0.0), (2.38, 0.12, 1.22), marble)
    mb.add_box((0.0, -0.62, 0.0), (2.22, 0.12, 1.06), cream)

    # 6 front & side fluted Roman columns
    col_xs = [-0.94, -0.47, 0.0, 0.47, 0.94]
    for cx in col_xs:
        for cz in (-0.36, 0.36):
            if cz < 0 and cx in (-0.47, 0.47):
                continue  # open airy rear colonnade
            mb.add_box((cx, -0.52, cz), (0.22, 0.08, 0.22), cream)
            mb.add_torus((cx, -0.46, cz), 0.095, 0.025, marble, u_segs=20, v_segs=8)
            mb.add_cylinder((cx, 0.04, cz), 0.088, 0.078, 0.98, marble, segs=18)
            mb.add_torus((cx, 0.52, cz), 0.095, 0.024, gold, u_segs=20, v_segs=8)
            mb.add_box((cx, 0.57, cz), (0.24, 0.08, 0.24), cream)

    # Architrave, frieze & triangular pediment cornice
    mb.add_box((0.0, 0.67, 0.0), (2.34, 0.14, 1.08), marble)
    mb.add_box((0.0, 0.77, 0.0), (2.44, 0.08, 1.18), gold)
    # Triangular pediment prism extruded along Z
    ped = [(-1.24, 0.81), (1.24, 0.81), (0.0, 1.26)]
    mb.add_extruded_polygon(ped, depth=1.14, color=cream, center=(0.0, 0.0, 0.0))
    # Pitched terracotta roof slopes
    mb.add_box((-0.64, 1.07, 0.0), (1.38, 0.07, 1.28), terracotta, rot_xyz=(0.0, 0.0, 0.345))
    mb.add_box((0.64, 1.07, 0.0), (1.38, 0.07, 1.28), terracotta, rot_xyz=(0.0, 0.0, -0.345))

    return mb, 0.22, 0.58, (0.18, 0.46, -0.05)


def build_model_63_ornate_treasure_chest() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_63: Open ornate banded-oak treasure chest brimming with gold coins & faceted gems."""
    mb = MeshBuilder()
    oak = (0.36, 0.19, 0.10)
    dark_oak = (0.24, 0.12, 0.06)
    gold = (0.95, 0.78, 0.24)
    ruby = (0.92, 0.14, 0.24)
    sapphire = (0.16, 0.52, 0.96)
    emerald = (0.14, 0.84, 0.48)

    # Hollow-topped lower chest body (4 walls + floor)
    mb.add_box((0.0, -0.52, 0.0), (1.38, 0.10, 0.88), dark_oak)
    mb.add_box((0.0, -0.18, 0.40), (1.38, 0.64, 0.08), oak)
    mb.add_box((0.0, -0.18, -0.40), (1.38, 0.64, 0.08), oak)
    mb.add_box((-0.65, -0.18, 0.0), (0.08, 0.64, 0.84), oak)
    mb.add_box((0.65, -0.18, 0.0), (0.08, 0.64, 0.84), oak)

    # Gilded brass straps & ornate front lock escutcheon
    for sx in (-0.54, 0.0, 0.54):
        mb.add_box((sx, -0.18, 0.45), (0.09, 0.68, 0.04), gold)
        mb.add_box((sx, -0.18, -0.45), (0.09, 0.68, 0.04), gold)
    mb.add_box((0.0, 0.02, 0.48), (0.22, 0.24, 0.05), gold)
    mb.add_box((0.0, 0.14, 0.0), (1.44, 0.06, 0.92), gold)
    # Dark interior cutout illusion replaced by overflowing coin mound!
    add_sphere(mb, (0.0, 0.08, 0.0), 0.58, (0.86, 0.68, 0.18), u_segs=20, v_segs=10, scale_xyz=(1.02, 0.36, 0.60))
    rng = np.random.default_rng(63)
    for _ in range(28):
        cx, cz = float(rng.uniform(-0.50, 0.50)), float(rng.uniform(-0.28, 0.28))
        cy = 0.16 + 0.12 * max(0.0, 1.0 - (cx / 0.58) ** 2 - (cz / 0.34) ** 2)
        mb.add_cylinder((cx, cy, cz), 0.075, 0.075, 0.026, gold, segs=14, rot_xyz=(float(rng.uniform(-0.4, 0.4)), 0.0, float(rng.uniform(-0.4, 0.4))))
    # Sparkling jewel crystals crowning the gold pile
    for px, py, pz, col in [(-0.24, 0.30, 0.06, ruby), (0.22, 0.28, -0.04, sapphire), (0.02, 0.34, 0.10, emerald), (-0.08, 0.26, -0.14, ruby)]:
        mb.add_crystal_prism((px, py, pz), radius=0.075, body_h=0.06, tip_h=0.08, color=col, sides=6, rot_xyz=(0.25, 0.3, -0.2))

    # Open arched lid hinged cleanly at rear edge (y=0.16, z=-0.42), tilted back 68 deg
    lid_tilt = -1.12
    # Approximate barrel-vault lid built from 7 curved timber slats + brass bands
    r_lid = 0.44
    for s in range(7):
        a = -0.45 * math.pi + 0.90 * math.pi * s / 6.0
        # Local point on lid barrel before hinge rotation
        ly = r_lid * math.cos(a)
        lz = r_lid + r_lid * math.sin(a)
        # Rotate around hinge axis (0, 0.16, -0.42)
        cy_h = 0.16 + ly * math.cos(lid_tilt) - lz * math.sin(lid_tilt)
        cz_h = -0.42 + ly * math.sin(lid_tilt) + lz * math.cos(lid_tilt)
        mb.add_box((0.0, cy_h, cz_h), (1.38, 0.08, 0.17), oak, rot_xyz=(lid_tilt + a, 0.0, 0.0))
        if s in (0, 3, 6):
            for sx in (-0.54, 0.54):
                mb.add_box((sx, cy_h, cz_h), (0.10, 0.10, 0.19), gold, rot_xyz=(lid_tilt + a, 0.0, 0.0))

    return mb, 0.62, 0.30, (0.24, 0.48, -0.06)


def build_model_64_floating_stone_steps() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_64: Ascending Xianxia floating carved stone steps with glowing jade rune rings."""
    mb = MeshBuilder()
    slate = (0.42, 0.45, 0.49)
    moss = (0.28, 0.52, 0.36)
    jade = (0.18, 0.92, 0.78)
    gold = (0.94, 0.78, 0.30)

    n_steps = 9
    for k in range(n_steps):
        u = k / (n_steps - 1)
        ang = -0.85 * math.pi + u * 1.75 * math.pi
        rad = 0.72 - 0.16 * u
        y = -0.92 + 1.84 * u
        x, z = rad * math.cos(ang), rad * math.sin(ang)
        # Irregular polygonal hovering slate slab + mossy top cap + tapered rock belly
        mb.add_cylinder((x, y, z), 0.30, 0.35, 0.14, slate, segs=7, rot_xyz=(0.0, ang, 0.0), smooth=False)
        mb.add_cylinder((x, y + 0.075, z), 0.31, 0.29, 0.03, moss, segs=7, rot_xyz=(0.0, ang, 0.0), smooth=False)
        add_cone(mb, (x, y - 0.17, z), 0.24, 0.22, (0.30, 0.33, 0.38), segs=6, rot_xyz=(math.pi, ang, 0.0), smooth=False)
        # Glowing jade hovering levitation ring beneath alternating steps
        if k % 2 == 0:
            mb.add_torus((x, y - 0.12, z), major_r=0.38, minor_r=0.018, color=jade, u_segs=26, v_segs=8)
        # Tiny drifting companion rock shard
        mb.add_crystal_prism((x + 0.34 * math.cos(ang + 0.7), y - 0.16, z + 0.34 * math.sin(ang + 0.7)), radius=0.055, body_h=0.05, tip_h=0.06, color=slate, sides=5)

    # Top glowing Xianxia golden-jade destination portal ring
    mb.add_torus((0.0, 0.96, 0.0), major_r=0.46, minor_r=0.028, color=gold, u_segs=32, v_segs=10)
    mb.add_torus((0.0, 0.96, 0.0), major_r=0.36, minor_r=0.018, color=jade, u_segs=28, v_segs=8)

    return mb, 0.38, 0.44, (0.20, 0.44, -0.05)
