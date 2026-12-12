#!/usr/bin/env python3
"""Procedural glTF 2.0 3D Architectural & Stage Set Pieces Part B (model_65..model_72).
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
from v11d_3d_arch_models_a import _add_tube_segment


def build_model_65_crystal_throne_pedestal() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_65: Tiered obsidian-gold crystal throne pedestal crowned by fanned crystalline spires."""
    mb = MeshBuilder()
    obsidian = (0.14, 0.14, 0.20)
    gold = (0.94, 0.78, 0.30)
    amethyst = (0.62, 0.28, 0.96)
    ice = (0.36, 0.88, 1.00)

    # 3-tier octagonal obsidian-and-gold dais steps
    for lv, (r, y) in enumerate([(1.25, -0.92), (1.02, -0.78), (0.80, -0.64)]):
        mb.add_cylinder((0.0, y, 0.0), r, r * 0.97, 0.14, obsidian, segs=8, smooth=False)
        mb.add_torus((0.0, y + 0.07, 0.0), r * 0.97, 0.018, gold, u_segs=24, v_segs=8)

    # Sculpted geometric royal seat plinth & gilded armrests (pure architectural structure)
    mb.add_box((0.0, -0.34, -0.04), (0.76, 0.46, 0.64), obsidian)
    mb.add_box((0.0, -0.10, -0.02), (0.66, 0.08, 0.56), (0.36, 0.12, 0.48))
    for sx in (-0.42, 0.42):
        mb.add_box((sx, -0.16, 0.02), (0.12, 0.52, 0.68), obsidian)
        mb.add_box((sx, 0.12, 0.04), (0.15, 0.07, 0.72), gold)
        mb.add_crystal_prism((sx, 0.24, 0.32), radius=0.065, body_h=0.06, tip_h=0.10, color=ice, sides=6)

    # Fanned radiant crystalline backrest spires rising behind pedestal
    spire_specs = [
        (0.0, 0.76, -0.32, 0.14, 0.68, 0.32, 0.0, amethyst),
        (-0.22, 0.64, -0.30, 0.11, 0.54, 0.24, 0.18, ice),
        (0.22, 0.64, -0.30, 0.11, 0.54, 0.24, -0.18, ice),
        (-0.42, 0.46, -0.26, 0.09, 0.40, 0.20, 0.36, amethyst),
        (0.42, 0.46, -0.26, 0.09, 0.40, 0.20, -0.36, amethyst),
        (-0.56, 0.26, -0.20, 0.07, 0.28, 0.14, 0.54, gold),
        (0.56, 0.26, -0.20, 0.07, 0.28, 0.14, -0.54, gold),
    ]
    for sx, sy, sz, rad, bh, th, rz, col in spire_specs:
        mb.add_crystal_prism((sx, sy, sz), radius=rad, body_h=bh, tip_h=th, color=col, sides=6, rot_xyz=(-0.10, 0.0, rz))

    # Radiant floating halo arc behind spires
    add_arc_torus(mb, (0.0, 0.52, -0.36), 0.74, 0.025, 0.12 * math.pi, 0.88 * math.pi, gold, u_segs=26, v_segs=8, rot_xyz=(-math.pi * 0.5, 0.0, 0.0))
    return mb, 0.56, 0.24, (0.20, 0.46, -0.05)


def build_model_66_holo_command_table() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_66: Sci-fi octagonal holographic tactical command table with projected holo-city & rings."""
    mb = MeshBuilder()
    titanium = (0.20, 0.24, 0.30)
    slate = (0.12, 0.15, 0.20)
    cyan = (0.12, 0.90, 1.00)
    holo = (0.24, 0.82, 0.98)
    amber = (1.00, 0.72, 0.20)

    # Heavy angled octagonal pedestal base & projector column
    mb.add_cylinder((0.0, -0.82, 0.0), 0.84, 0.62, 0.18, slate, segs=8, smooth=False)
    mb.add_cylinder((0.0, -0.44, 0.0), 0.42, 0.52, 0.62, titanium, segs=8, smooth=False)
    # Angled octagonal console tabletop rim
    mb.add_cylinder((0.0, -0.08, 0.0), 0.92, 1.18, 0.18, titanium, segs=8, smooth=False)
    mb.add_cylinder((0.0, 0.02, 0.0), 0.98, 0.98, 0.04, slate, segs=8, smooth=False)
    mb.add_torus((0.0, 0.03, 0.0), 1.06, 0.024, cyan, u_segs=32, v_segs=8)

    # 8 angled perimeter tactical console touchpads
    for k in range(8):
        a = math.pi / 8.0 + 2.0 * math.pi * k / 8.0
        px, pz = 1.04 * math.cos(a), 1.04 * math.sin(a)
        mb.add_box((px, 0.04, pz), (0.18, 0.03, 0.34), amber if k % 2 == 0 else cyan, rot_xyz=(0.0, -a, -0.25))

    # Hovering glowing holographic city blocks / topographic spires above table
    rng = np.random.default_rng(66)
    for ix in range(-2, 3):
        for iz in range(-2, 3):
            if ix * ix + iz * iz > 5:
                continue
            bx, bz = ix * 0.24, iz * 0.24
            bh = float(rng.uniform(0.16, 0.56)) * (1.2 - 0.18 * math.hypot(ix, iz))
            mb.add_box((bx, 0.14 + bh * 0.5, bz), (0.14, bh, 0.14), holo)
    # Twin tilted holographic orbital radar rings hovering above projection
    mb.add_torus((0.0, 0.48, 0.0), 0.78, 0.015, cyan, u_segs=36, v_segs=8, rot_xyz=(0.24, 0.0, 0.14))
    mb.add_torus((0.0, 0.62, 0.0), 0.52, 0.014, amber, u_segs=32, v_segs=8, rot_xyz=(-0.22, 0.0, -0.18))
    add_sphere(mb, (0.0, 0.54, 0.0), 0.08, (0.85, 0.98, 1.0), u_segs=14, v_segs=10)

    return mb, 0.62, 0.26, (0.26, 0.48, -0.05)


def build_model_67_vintage_street_lamp() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_67: Classic European wrought-iron vintage street lamp with glowing warm hexagonal lantern."""
    mb = MeshBuilder()
    iron = (0.15, 0.17, 0.19)
    bronze = (0.36, 0.30, 0.22)
    amber_glow = (1.00, 0.84, 0.42)
    glass = (0.98, 0.94, 0.78)

    # Turned classical cast-iron plinth & fluted pole
    profile_base = [
        (0.32, -1.25), (0.30, -1.16), (0.24, -1.12), (0.22, -0.92),
        (0.25, -0.88), (0.16, -0.78), (0.11, -0.62), (0.085, -0.20),
        (0.068, 0.46), (0.11, 0.52), (0.075, 0.58),
    ]
    add_lathe(mb, profile_base, iron, segs=18)

    # Ornamental crossbar & double wrought-iron scroll brackets below lantern
    mb.add_box((0.0, 0.48, 0.0), (0.58, 0.045, 0.045), bronze)
    for sx in (-0.28, 0.28):
        add_sphere(mb, (sx, 0.48, 0.0), 0.042, bronze, u_segs=12, v_segs=8)
        add_arc_torus(mb, (sx * 0.65, 0.36, 0.0), 0.12, 0.018, 0.0, math.pi * 1.15, iron, u_segs=16, v_segs=8, rot_xyz=(math.pi * 0.5, 0.0, 0.0 if sx > 0 else math.pi))

    # Hexagonal glass lantern cage (bottom collar, 6 corner ribs, luminous warm glass core, peaked hood + finial)
    mb.add_cylinder((0.0, 0.62, 0.0), 0.14, 0.22, 0.08, iron, segs=6, smooth=False)
    mb.add_cylinder((0.0, 0.86, 0.0), 0.18, 0.24, 0.42, glass, segs=6, smooth=False)
    add_sphere(mb, (0.0, 0.86, 0.0), 0.11, amber_glow, u_segs=16, v_segs=12)
    for k in range(6):
        a = 2.0 * math.pi * k / 6.0
        _add_tube_segment(mb, (0.21 * math.cos(a), 0.64, 0.21 * math.sin(a)), (0.28 * math.cos(a), 1.07, 0.28 * math.sin(a)), 0.018, iron, segs=8)
    # Peaked hexagonal hood roof + spire finial
    mb.add_cylinder((0.0, 1.10, 0.0), 0.32, 0.28, 0.05, iron, segs=6, smooth=False)
    add_cone(mb, (0.0, 1.24, 0.0), 0.28, 0.24, bronze, segs=6, smooth=False)
    mb.add_cylinder((0.0, 1.40, 0.0), 0.022, 0.008, 0.14, bronze, segs=10)
    add_sphere(mb, (0.0, 1.37, 0.0), 0.036, bronze, u_segs=12, v_segs=8)

    return mb, 0.52, 0.36, (0.16, 0.45, -0.04)


def build_model_68_arched_wooden_bridge() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_68: Graceful cambered Chinese garden wooden arched bridge with vermilion railings & stone piers."""
    mb = MeshBuilder()
    cedar = (0.58, 0.36, 0.20)
    vermilion = (0.74, 0.16, 0.14)
    gold = (0.94, 0.78, 0.32)
    stone = (0.64, 0.65, 0.66)

    # Flanking carved granite bank abutments
    for sx in (-1.22, 1.22):
        mb.add_box((sx, -0.58, 0.0), (0.36, 0.34, 1.04), stone)

    # 19 cambered timber deck planks arcing smoothly across the span
    n_planks = 19
    rail_l: list[tuple[float, float, float]] = []
    rail_r: list[tuple[float, float, float]] = []
    for k in range(n_planks):
        u = -1.0 + 2.0 * k / (n_planks - 1)
        x = u * 1.18
        y = -0.38 + 0.48 * (1.0 - u * u)
        slope = -0.96 * u / 1.18
        pitch = math.atan(slope)
        mb.add_box((x, y, 0.0), (0.135, 0.055, 0.88), cedar, rot_xyz=(0.0, 0.0, pitch))
        # Twin supporting arch stringers underneath
        for sz in (-0.36, 0.36):
            mb.add_box((x, y - 0.07, sz), (0.15, 0.09, 0.08), (0.42, 0.24, 0.12), rot_xyz=(0.0, 0.0, pitch))
        rail_l.append((x, y + 0.34, -0.42))
        rail_r.append((x, y + 0.34, 0.42))
        # Vermilion vertical railing posts with gilded lotus-bud finials every 3rd plank
        if k % 3 == 0:
            for sz in (-0.42, 0.42):
                mb.add_box((x, y + 0.21, sz), (0.06, 0.42, 0.06), vermilion)
                add_sphere(mb, (x, y + 0.44, sz), 0.044, gold, u_segs=12, v_segs=8)

    # Swept curved top & mid vermilion rails
    for pts in (rail_l, rail_r):
        for k in range(len(pts) - 1):
            _add_tube_segment(mb, pts[k], pts[k + 1], 0.032, vermilion, segs=8)
            p0m = (pts[k][0], pts[k][1] - 0.16, pts[k][2])
            p1m = (pts[k + 1][0], pts[k + 1][1] - 0.16, pts[k + 1][2])
            _add_tube_segment(mb, p0m, p1m, 0.018, (0.82, 0.24, 0.18), segs=8)

    return mb, 0.34, 0.48, (0.20, 0.46, -0.05)


def build_model_69_concert_spotlight_truss() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_69: Modular stage concert aluminum box-truss gantry arch with 6 glowing par-can spotlights."""
    mb = MeshBuilder()
    alu = (0.72, 0.76, 0.80)
    dark = (0.14, 0.16, 0.19)
    lenses = [(0.14, 0.90, 1.00), (1.00, 0.72, 0.20), (0.96, 0.26, 0.76)]

    # Base steel ballast plates
    for sx in (-1.12, 1.12):
        mb.add_box((sx, -0.94, 0.0), (0.48, 0.08, 0.48), dark)

    # Two vertical box-truss towers (4 corner chords + diagonal cross-bracing)
    for sx in (-1.12, 1.12):
        for dx in (-0.11, 0.11):
            for dz in (-0.11, 0.11):
                mb.add_cylinder((sx + dx, -0.06, dz), 0.018, 0.018, 1.72, alu, segs=8)
        for iy in range(6):
            y0 = -0.88 + iy * 0.28
            y1 = y0 + 0.28
            _add_tube_segment(mb, (sx - 0.11, y0, 0.11), (sx + 0.11, y1, 0.11), 0.012, alu, segs=6)
            _add_tube_segment(mb, (sx + 0.11, y0, -0.11), (sx - 0.11, y1, -0.11), 0.012, alu, segs=6)
            _add_tube_segment(mb, (sx + 0.11, y0, 0.11), (sx + 0.11, y1, -0.11), 0.012, alu, segs=6)

    # Overhead horizontal box-truss bridge (4 chords + zigzag bracing)
    for dy in (-0.11, 0.11):
        for dz in (-0.11, 0.11):
            mb.add_cylinder((0.0, 0.86 + dy, dz), 0.019, 0.019, 2.48, alu, segs=8, rot_xyz=(0.0, 0.0, math.pi * 0.5))
    for ix in range(8):
        x0 = -1.12 + ix * 0.28
        x1 = x0 + 0.28
        _add_tube_segment(mb, (x0, 0.75, 0.11), (x1, 0.97, 0.11), 0.012, alu, segs=6)
        _add_tube_segment(mb, (x0, 0.97, -0.11), (x1, 0.75, -0.11), 0.012, alu, segs=6)
        _add_tube_segment(mb, (x0, 0.75, 0.11), (x1, 0.75, -0.11), 0.012, alu, segs=6)

    # 6 angled stage par-can spotlights suspended from underside of overhead truss
    for i, lx in enumerate([-0.82, -0.50, -0.18, 0.18, 0.50, 0.82]):
        col = lenses[i % 3]
        tilt = 0.35 if lx < 0 else -0.35
        mb.add_box((lx, 0.71, 0.0), (0.04, 0.10, 0.04), dark)
        mb.add_cylinder((lx, 0.60, 0.04), 0.075, 0.062, 0.18, dark, segs=16, rot_xyz=(0.45, 0.0, tilt * 0.4))
        mb.add_cylinder((lx, 0.54, 0.10), 0.068, 0.068, 0.025, col, segs=16, rot_xyz=(0.45, 0.0, tilt * 0.4))

    return mb, 0.68, 0.28, (0.16, 0.42, -0.04)


def build_model_70_retro_crt_tv() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_70: Retro mid-century walnut CRT television prop with rotary dials & rabbit-ear antennas."""
    mb = MeshBuilder()
    walnut = (0.44, 0.24, 0.13)
    dark_trim = (0.14, 0.15, 0.18)
    cream = (0.86, 0.82, 0.74)
    chrome = (0.84, 0.86, 0.90)
    # Tapered mid-century wooden legs
    for sx in (-0.54, 0.54):
        for sz in (-0.30, 0.30):
            mb.add_cylinder((sx, -0.68, sz), 0.032, 0.052, 0.42, walnut, segs=12, rot_xyz=(sz * 0.35, 0.0, -sx * 0.22))
    # Main walnut CRT cabinet + rear tapered cathode tube housing
    mb.add_box((0.0, 0.02, 0.0), (1.36, 1.00, 0.78), walnut)
    mb.add_box((0.0, 0.02, -0.46), (0.86, 0.68, 0.32), dark_trim)
    # Front cream bezel & dark CRT glass frame
    mb.add_box((0.0, 0.02, 0.40), (1.26, 0.88, 0.04), cream)
    mb.add_box((-0.14, 0.02, 0.43), (0.88, 0.72, 0.04), dark_trim)
    # Retro SMPTE-inspired glowing color test bars inside CRT screen
    bar_cols = [(0.92, 0.92, 0.94), (0.94, 0.84, 0.18), (0.16, 0.86, 0.92), (0.20, 0.86, 0.36), (0.88, 0.24, 0.84), (0.90, 0.20, 0.24), (0.18, 0.36, 0.92)]
    for i, bc in enumerate(bar_cols):
        bx = -0.50 + i * 0.12
        mb.add_box((bx, 0.02, 0.455), (0.115, 0.62, 0.02), bc)
    # Right-hand rotary VHF/UHF tuning dials + horizontal speaker louvers
    for dy in (0.24, 0.04):
        mb.add_cylinder((0.46, dy, 0.45), 0.072, 0.068, 0.06, chrome, segs=18, rot_xyz=(math.pi * 0.5, 0.0, 0.0))
        mb.add_box((0.46, dy, 0.485), (0.022, 0.11, 0.02), dark_trim)
    for k in range(5):
        mb.add_box((0.46, -0.14 - k * 0.045, 0.435), (0.20, 0.018, 0.02), dark_trim)
    # Top chrome rabbit-ear V-dipole antennas
    mb.add_cylinder((0.0, 0.56, 0.04), 0.10, 0.08, 0.08, dark_trim, segs=16)
    for sx in (-1, 1):
        _add_tube_segment(mb, (0.0, 0.59, 0.04), (sx * 0.56, 1.12, -0.06), 0.015, chrome, segs=8)
        add_sphere(mb, (sx * 0.56, 1.12, -0.06), 0.032, chrome, u_segs=10, v_segs=8)

    return mb, 0.40, 0.34, (0.18, 0.46, -0.04)


def build_model_71_minimalist_bookshelf() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_71: Modern matte-walnut & brass minimalist bookshelf wall with stacked books & vases."""
    mb = MeshBuilder()
    walnut = (0.48, 0.30, 0.18)
    brass = (0.90, 0.74, 0.34)
    back = (0.20, 0.22, 0.26)
    book_cols = [(0.82, 0.26, 0.24), (0.22, 0.46, 0.74), (0.26, 0.62, 0.48), (0.90, 0.76, 0.34), (0.86, 0.84, 0.78), (0.58, 0.32, 0.66)]

    # Back accent panel & outer vertical walnut frame stiles
    mb.add_box((0.0, 0.0, -0.22), (1.84, 2.08, 0.05), back)
    for sx in (-0.90, -0.30, 0.30, 0.90):
        col = walnut if abs(sx) > 0.5 else brass
        w = 0.06 if abs(sx) > 0.5 else 0.03
        mb.add_box((sx, 0.0, 0.0), (w, 2.12, 0.44), col)
    # 5 horizontal shelves
    ys = [-1.02, -0.51, 0.0, 0.51, 1.02]
    for yy in ys:
        mb.add_box((0.0, yy, 0.0), (1.86, 0.055, 0.46), walnut)

    # Populate bays cleanly with crisp hardcover book rows & minimalist ceramic vases/spheres
    rng = np.random.default_rng(71)
    for row_i, y_base in enumerate(ys[:-1]):
        for col_i, bx_c in enumerate([-0.60, 0.0, 0.60]):
            if (row_i + col_i) % 3 == 1:
                # Minimalist sculptural ceramic vase + brass orb accent
                vase_prof = [(0.08, 0.0), (0.14, 0.10), (0.12, 0.22), (0.06, 0.30), (0.08, 0.36)]
                add_lathe(mb, vase_prof, (0.88, 0.86, 0.82) if row_i % 2 == 0 else (0.24, 0.52, 0.58), segs=18, center=(bx_c - 0.08, y_base + 0.03, 0.02))
                add_sphere(mb, (bx_c + 0.14, y_base + 0.12, 0.04), 0.09, brass, u_segs=14, v_segs=10)
            else:
                # Neat row of 5 vertical hardcover books of varied heights & tasteful colors
                for bk in range(5):
                    bh = float(rng.uniform(0.28, 0.40))
                    bx = bx_c - 0.20 + bk * 0.095
                    bc = book_cols[(row_i * 5 + col_i * 3 + bk) % len(book_cols)]
                    mb.add_box((bx, y_base + 0.03 + bh * 0.5, 0.02), (0.072, bh, 0.28), bc)

    return mb, 0.28, 0.54, (0.16, 0.44, -0.04)


def build_model_72_zen_stone_lantern() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_72: Traditional Zen garden carved granite stone lantern (石灯笼 Tōrō) with warm inner glow."""
    mb = MeshBuilder()
    granite = (0.58, 0.59, 0.57)
    moss_stone = (0.46, 0.52, 0.44)
    dark_stone = (0.40, 0.42, 0.40)
    amber_glow = (1.00, 0.78, 0.32)

    # Kiso (hexagonal stepped granite base) + Sao (waisted carved pillar shaft) + Chudai (lotus platform)
    mb.add_cylinder((0.0, -1.04, 0.0), 0.56, 0.50, 0.16, dark_stone, segs=6, smooth=False)
    mb.add_cylinder((0.0, -0.88, 0.0), 0.42, 0.32, 0.16, granite, segs=6, smooth=False)
    add_lathe(mb, [(0.24, -0.80), (0.18, -0.58), (0.16, -0.22), (0.20, -0.06), (0.34, 0.06)], granite, segs=12, smooth=False)
    mb.add_cylinder((0.0, 0.12, 0.0), 0.44, 0.48, 0.12, moss_stone, segs=6, smooth=False)

    # Hibukuro (open-windowed hexagonal fire-box chamber with 6 corner stone mullions + warm amber core)
    for k in range(6):
        a = 2.0 * math.pi * k / 6.0
        mb.add_box((0.30 * math.cos(a), 0.38, 0.30 * math.sin(a)), (0.075, 0.40, 0.075), granite, rot_xyz=(0.0, -a, 0.0))
    # Glowing inner lantern core stone/flame orb
    add_sphere(mb, (0.0, 0.36, 0.0), 0.14, amber_glow, u_segs=16, v_segs=12)
    mb.add_cylinder((0.0, 0.22, 0.0), 0.16, 0.12, 0.08, dark_stone, segs=12)

    # Kasa (sweeping hexagonal pagoda roof with upturned ridge ribs) + Hoju (lotus bud finial)
    mb.add_cylinder((0.0, 0.62, 0.0), 0.72, 0.56, 0.10, moss_stone, segs=6, smooth=False)
    mb.add_cylinder((0.0, 0.76, 0.0), 0.56, 0.26, 0.18, granite, segs=6, smooth=False)
    add_cone(mb, (0.0, 0.94, 0.0), 0.26, 0.18, moss_stone, segs=6, smooth=False)
    # Upturned eave corner curls
    for k in range(6):
        a = 2.0 * math.pi * k / 6.0
        mb.add_box((0.68 * math.cos(a), 0.64, 0.68 * math.sin(a)), (0.12, 0.07, 0.09), granite, rot_xyz=(0.0, -a, 0.35))
    # Lotus jewel finial (Hoju)
    add_lathe(mb, [(0.14, 1.02), (0.10, 1.08), (0.13, 1.15), (0.08, 1.24), (0.01, 1.32)], granite, segs=16)

    return mb, 0.16, 0.74, (0.18, 0.46, -0.04)
