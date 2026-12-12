#!/usr/bin/env python3
"""Procedural glTF 2.0 3D Props Part A (model_73..model_76).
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
from build_v5_3d_and_overlays_pack2 import add_arc_torus, add_cone, add_lathe, add_sphere


def add_strut(
    mb: MeshBuilder,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    r0: float,
    r1: float,
    color: tuple[float, float, float],
    segs: int = 14,
) -> None:
    """Connect two 3D points with a smooth tapered cylinder."""
    v0 = np.array(p0, dtype=np.float64)
    v1 = np.array(p1, dtype=np.float64)
    d = v1 - v0
    length = float(np.linalg.norm(d))
    if length < 1e-5:
        return
    dn = d / length
    up = np.array([0.0, 1.0, 0.0]) if abs(dn[1]) < 0.98 else np.array([1.0, 0.0, 0.0])
    u = np.cross(up, dn)
    u /= np.linalg.norm(u)
    w = np.cross(dn, u)
    ang = np.linspace(0.0, 2.0 * math.pi, segs, endpoint=False)
    ca, sa = np.cos(ang)[:, None], np.sin(ang)[:, None]
    ring0 = v0[None, :] + r0 * (ca * u[None, :] + sa * w[None, :])
    ring1 = v1[None, :] + r1 * (ca * u[None, :] + sa * w[None, :])
    verts = np.vstack([ring0, ring1, v0[None, :], v1[None, :]]).astype(np.float32)
    tris = []
    bi, ti = 2 * segs, 2 * segs + 1
    for k in range(segs):
        kn = (k + 1) % segs
        tris.append([k, k + segs, kn + segs])
        tris.append([k, kn + segs, kn])
        tris.append([bi, k, kn])
        tris.append([ti, kn + segs, k + segs])
    mb.add_mesh(verts, np.array(tris, dtype=np.uint32), color, smooth=True)


def build_model_73_porcelain_vase() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_73: Classical Ming Blue-and-White Porcelain Baluster Vase on carved rosewood stand."""
    mb = MeshBuilder()
    porcelain = (0.94, 0.95, 0.97)
    cobalt = (0.11, 0.24, 0.58)
    cobalt_lt = (0.24, 0.42, 0.76)
    rosewood = (0.24, 0.11, 0.08)
    gold = (0.82, 0.68, 0.34)

    # Carved rosewood pedestal stand
    stand_prof = [(0.42, -1.08), (0.44, -1.03), (0.38, -0.96), (0.41, -0.92), (0.36, -0.88)]
    add_lathe(mb, stand_prof, rosewood, segs=40)
    for k in range(5):
        a = 2.0 * math.pi * k / 5.0
        mb.add_box((0.38 * math.cos(a), -1.05, 0.38 * math.sin(a)), (0.09, 0.10, 0.09), (0.18, 0.08, 0.06), rot_xyz=(0.0, -a, 0.0))

    # Porcelain vase body built as banded smooth lathe segments for crisp cobalt-blue decorative rings
    prof_full = [
        (0.28, -0.88), (0.30, -0.82), (0.33, -0.72), (0.40, -0.56), (0.49, -0.35),
        (0.57, -0.10), (0.60, 0.12), (0.56, 0.32), (0.44, 0.48), (0.28, 0.60),
        (0.21, 0.72), (0.20, 0.86), (0.23, 0.96), (0.29, 1.04), (0.31, 1.07),
    ]
    # Segment colors creating classic Ming porcelain decorative bands (foot, lotus, belly motif, shoulder ruyi, neck)
    band_cols = [
        porcelain, cobalt, porcelain, cobalt_lt, porcelain,
        cobalt, porcelain, cobalt, porcelain, cobalt_lt,
        porcelain, cobalt, porcelain, cobalt,
    ]
    for i in range(len(prof_full) - 1):
        sub = [prof_full[i], prof_full[i + 1]]
        add_lathe(mb, sub, band_cols[i], segs=48, cap_bottom=(i == 0), cap_top=(i == len(prof_full) - 2))

    # Recessed dark glazed mouth interior + subtle gilt rim ring
    mb.add_torus((0.0, 1.068, 0.0), 0.305, 0.015, gold, u_segs=44, v_segs=12)
    mb.add_cylinder((0.0, 1.045, 0.0), 0.25, 0.27, 0.04, (0.18, 0.22, 0.28), segs=36)

    # Relief cobalt medallion & lotus-petal sculptural rings around belly & shoulder
    for k in range(12):
        a = 2.0 * math.pi * k / 12.0
        add_sphere(mb, (0.595 * math.cos(a), 0.10, 0.595 * math.sin(a)), 0.065, cobalt, u_segs=14, v_segs=10, scale_xyz=(0.35, 1.15, 0.85), rot_xyz=(0.0, -a, 0.0))
        add_sphere(mb, (0.598 * math.cos(a), 0.10, 0.598 * math.sin(a)), 0.036, porcelain, u_segs=12, v_segs=8, scale_xyz=(0.32, 0.95, 0.75), rot_xyz=(0.0, -a, 0.0))
        add_sphere(mb, (0.375 * math.cos(a), -0.60, 0.375 * math.sin(a)), 0.055, cobalt_lt, u_segs=12, v_segs=8, scale_xyz=(0.30, 1.45, 0.70), rot_xyz=(0.0, -a, 0.0))

    # Decorative pair of stylized ceramic ring-handles on neck
    for side in (-1.0, 1.0):
        add_arc_torus(mb, (side * 0.26, 0.78, 0.0), 0.095, 0.020, -math.pi * 0.5, math.pi * 0.5, cobalt, u_segs=20, v_segs=10, rot_xyz=(math.pi * 0.5, 0.0 if side > 0 else math.pi, 0.0))

    return mb, 0.12, 0.16, (0.16, 0.42, -0.05)


def build_model_74_desk_lamp() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_74: Modern Minimalist Cantilever Architectural Desk Lamp (matte slate + brushed brass)."""
    mb = MeshBuilder()
    slate = (0.18, 0.20, 0.23)
    charcoal = (0.28, 0.31, 0.35)
    brass = (0.82, 0.66, 0.34)
    glow = (1.00, 0.94, 0.76)

    # Weighted circular pedestal base + subtle chamfer ring + brass touch switch
    add_lathe(mb, [(0.44, -0.92), (0.45, -0.88), (0.42, -0.82), (0.14, -0.80)], slate, segs=44)
    mb.add_torus((0.0, -0.82, 0.0), 0.415, 0.012, brass, u_segs=44, v_segs=10)
    mb.add_cylinder((0.24, -0.805, 0.12), 0.036, 0.034, 0.024, brass, segs=24)

    # Base swivel turret + lower twin cantilever rods
    mb.add_cylinder((-0.14, -0.72, 0.0), 0.075, 0.068, 0.18, charcoal, segs=28)
    mb.add_cylinder((-0.14, -0.60, 0.0), 0.055, 0.055, 0.12, brass, segs=24, rot_xyz=(math.pi * 0.5, 0.0, 0.0))

    j0 = (-0.14, -0.60, 0.0)
    j1 = (-0.52, 0.26, 0.0)
    j2 = (0.34, 0.84, 0.0)
    for dz in (-0.038, 0.038):
        add_strut(mb, (j0[0], j0[1], dz), (j1[0], j1[1], dz), 0.018, 0.018, slate, segs=14)
    # Cross tension brace
    add_strut(mb, (-0.33, -0.17, -0.038), (-0.33, -0.17, 0.038), 0.014, 0.014, brass, segs=12)

    # Middle elbow brass precision hinge + tension knob
    mb.add_cylinder(j1, 0.062, 0.062, 0.13, brass, segs=28, rot_xyz=(math.pi * 0.5, 0.0, 0.0))
    mb.add_cylinder((j1[0], j1[1], 0.085), 0.032, 0.032, 0.04, charcoal, segs=20, rot_xyz=(math.pi * 0.5, 0.0, 0.0))

    # Upper sleek cantilever boom + spring damper rod
    add_strut(mb, j1, j2, 0.022, 0.019, charcoal, segs=16)
    add_strut(mb, (j1[0] + 0.06, j1[1] - 0.05, 0.0), (j2[0] - 0.18, j2[1] - 0.08, 0.0), 0.010, 0.010, brass, segs=12)

    # Shade swivel knuckle + spun-aluminum cone shade + warm LED diffuser disc
    mb.add_cylinder(j2, 0.042, 0.042, 0.09, brass, segs=24, rot_xyz=(math.pi * 0.5, 0.0, 0.0))
    shade_prof = [
        (0.055, 0.20), (0.085, 0.16), (0.14, 0.07), (0.24, -0.05), (0.31, -0.16), (0.295, -0.16),
    ]
    add_lathe(mb, shade_prof, slate, segs=44, center=(0.46, 0.62, 0.0), rot_xyz=(0.0, 0.0, -0.34), cap_bottom=False, cap_top=True)
    # Brass top vent cap & warm white glowing LED interior diffuser
    mb.add_cylinder((0.53, 0.80, 0.0), 0.062, 0.048, 0.07, brass, segs=28, rot_xyz=(0.0, 0.0, -0.34))
    mb.add_cylinder((0.41, 0.50, 0.0), 0.255, 0.19, 0.035, glow, segs=36, rot_xyz=(0.0, 0.0, -0.34))
    mb.add_torus((0.40, 0.47, 0.0), 0.302, 0.010, brass, u_segs=40, v_segs=10, rot_xyz=(0.0, 0.0, -0.34))

    return mb, 0.62, 0.26, (0.18, 0.52, -0.06)


def build_model_75_vintage_turntable() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_75: Vintage Walnut Hi-Fi Vinyl Record Player with aluminum platter, LP & S-tonearm."""
    mb = MeshBuilder()
    walnut = (0.42, 0.23, 0.12)
    walnut_dk = (0.28, 0.14, 0.07)
    alu = (0.76, 0.78, 0.81)
    chrome = (0.86, 0.88, 0.90)
    vinyl = (0.09, 0.09, 0.10)
    label_red = (0.78, 0.18, 0.14)
    gold = (0.86, 0.72, 0.32)

    # Walnut plinth + beveled top plate + 4 vibration isolation feet
    mb.add_box((0.0, -0.12, 0.0), (1.96, 0.24, 1.52), walnut)
    mb.add_box((0.0, 0.01, 0.0), (1.84, 0.04, 1.40), (0.16, 0.16, 0.18))
    for fx in (-0.82, 0.82):
        for fz in (-0.60, 0.60):
            mb.add_cylinder((fx, -0.28, fz), 0.085, 0.10, 0.09, (0.12, 0.12, 0.14), segs=24)
            mb.add_torus((fx, -0.26, fz), 0.092, 0.010, gold, u_segs=24, v_segs=8)

    # Machined aluminum platter with strobe bevel + 12" black vinyl LP with concentric grooves
    px, pz = -0.22, -0.02
    mb.add_cylinder((px, 0.07, pz), 0.64, 0.61, 0.09, alu, segs=56)
    mb.add_cylinder((px, 0.125, pz), 0.585, 0.585, 0.022, vinyl, segs=56)
    # Concentric vinyl groove highlight rings + crimson center record label + steel spindle
    for rg in (0.54, 0.46, 0.38, 0.30, 0.23):
        mb.add_torus((px, 0.137, pz), rg, 0.004, (0.18, 0.18, 0.21), u_segs=48, v_segs=8)
    mb.add_cylinder((px, 0.139, pz), 0.195, 0.195, 0.008, label_red, segs=40)
    mb.add_cylinder((px, 0.144, pz), 0.075, 0.075, 0.006, gold, segs=28)
    mb.add_cylinder((px, 0.185, pz), 0.018, 0.014, 0.095, chrome, segs=18)

    # Tonearm circular gimbal base, counterweight, S-shaped chrome arm & headshell cartridge
    tx, tz = 0.66, -0.34
    mb.add_cylinder((tx, 0.08, tz), 0.19, 0.17, 0.11, alu, segs=36)
    mb.add_cylinder((tx, 0.18, tz), 0.085, 0.085, 0.12, chrome, segs=28)
    mb.add_torus((tx, 0.21, tz), 0.11, 0.016, (0.20, 0.20, 0.23), u_segs=28, v_segs=10, rot_xyz=(math.pi * 0.5, 0.2, 0.0))
    # Rear counterweight barrel
    add_strut(mb, (tx, 0.22, tz), (tx + 0.06, 0.22, tz - 0.24), 0.018, 0.018, chrome, segs=14)
    mb.add_cylinder((tx + 0.05, 0.22, tz - 0.19), 0.055, 0.055, 0.11, (0.24, 0.25, 0.27), segs=24, rot_xyz=(math.pi * 0.5, 0.0, -0.22))
    # S-curve arm segments curving neatly over vinyl platter
    pts_arm = [
        (tx, 0.22, tz),
        (tx - 0.04, 0.22, tz + 0.28),
        (tx - 0.14, 0.22, tz + 0.54),
        (tx - 0.30, 0.205, tz + 0.72),
    ]
    for a, b in zip(pts_arm[:-1], pts_arm[1:]):
        add_strut(mb, a, b, 0.015, 0.014, chrome, segs=14)
    # Headshell & cartridge
    mb.add_box((tx - 0.34, 0.19, tz + 0.77), (0.08, 0.045, 0.14), (0.14, 0.14, 0.16), rot_xyz=(0.0, 0.55, 0.0))
    mb.add_box((tx - 0.35, 0.162, tz + 0.78), (0.048, 0.032, 0.075), gold, rot_xyz=(0.0, 0.55, 0.0))

    # Front controls: Start/Stop rectangular metal button, RPM selector knobs & pitch fader
    mb.add_box((-0.78, 0.05, 0.54), (0.16, 0.04, 0.12), alu)
    mb.add_cylinder((-0.56, 0.06, 0.54), 0.045, 0.042, 0.05, chrome, segs=24)
    mb.add_box((0.76, 0.045, 0.36), (0.10, 0.03, 0.42), (0.11, 0.11, 0.13))
    mb.add_box((0.76, 0.078, 0.30), (0.07, 0.045, 0.08), alu)
    # Rear brass dust-cover hinges
    for hx in (-0.64, 0.64):
        mb.add_box((hx, 0.03, -0.74), (0.14, 0.09, 0.06), walnut_dk)

    return mb, 0.48, 0.28, (0.34, 0.50, -0.06)


def build_model_76_brass_telescope() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """model_76: Precision Brass Astronomical Refractor Telescope on mahogany tripod."""
    mb = MeshBuilder()
    brass = (0.85, 0.68, 0.30)
    brass_dk = (0.58, 0.44, 0.18)
    wood = (0.36, 0.16, 0.09)
    glass = (0.28, 0.56, 0.78)
    dark = (0.14, 0.15, 0.17)

    # Mahogany tripod hub & 3 tapered legs with brass ferrules + triangular accessory spreader
    hub_y = 0.04
    mb.add_cylinder((0.0, hub_y, 0.0), 0.14, 0.12, 0.14, brass_dk, segs=28)
    leg_spread = 0.72
    foot_y = -1.12
    for k in range(3):
        a = 2.0 * math.pi * k / 3.0 + math.pi / 6.0
        ca, sa = math.cos(a), math.sin(a)
        p_top = (0.10 * ca, hub_y - 0.04, 0.10 * sa)
        p_mid = (0.45 * ca, -0.58, 0.45 * sa)
        p_bot = (leg_spread * ca, foot_y, leg_spread * sa)
        add_strut(mb, p_top, p_bot, 0.036, 0.020, wood, segs=12)
        add_strut(mb, p_bot, (0.74 * ca, foot_y - 0.05, 0.74 * sa), 0.022, 0.008, brass, segs=12)
        # Spreader bar to center tray
        add_strut(mb, (0.0, -0.58, 0.0), p_mid, 0.014, 0.014, brass_dk, segs=10)
    mb.add_cylinder((0.0, -0.58, 0.0), 0.14, 0.15, 0.028, brass_dk, segs=24)

    # Alt-Azimuth / Equatorial Yoke Mount & Counterweight Rod
    mb.add_cylinder((0.0, 0.20, 0.0), 0.065, 0.065, 0.22, brass, segs=24)
    mb.add_box((0.0, 0.34, 0.0), (0.22, 0.08, 0.18), brass_dk)
    mb.add_box((-0.11, 0.44, 0.0), (0.04, 0.18, 0.14), brass)
    mb.add_box((0.11, 0.44, 0.0), (0.04, 0.18, 0.14), brass)
    # Brass counterweight bar + sliding weight
    add_strut(mb, (0.0, 0.32, 0.0), (0.22, -0.14, -0.26), 0.016, 0.016, brass, segs=12)
    mb.add_cylinder((0.17, -0.02, -0.20), 0.085, 0.085, 0.12, dark, segs=24, rot_xyz=(0.55, 0.0, 0.45))

    # Main Optical Refractor Tube angled cleanly skyward (pitch ~28 deg along +X/+Y)
    tilt = -0.46  # tilted skyward in XY plane (Z-rotation)
    cx, cy = 0.04, 0.56
    # Build along local Y axis then rotate into skyward axis (rot_z = -math.pi/2 + 0.46)
    rt = (0.0, 0.0, -math.pi * 0.5 + 0.46)
    tube_prof = [
        (0.062, -0.82), (0.072, -0.68), (0.105, -0.64), (0.122, -0.10),
        (0.132, 0.58), (0.152, 0.62), (0.156, 0.94), (0.142, 0.94),
    ]
    add_lathe(mb, tube_prof, brass, segs=36, center=(cx, cy, 0.0), rot_xyz=rt, cap_bottom=True, cap_top=False)
    # Recessed blue-coated objective lens glass at front aperture
    mb.add_cylinder((cx + 0.72 * math.cos(0.46), cy + 0.72 * math.sin(0.46), 0.0), 0.132, 0.132, 0.03, glass, segs=32, rot_xyz=rt)
    # Dark brass mounting rings & rack-and-pinion focus wheels
    for s in (-0.36, 0.18, 0.56):
        mb.add_torus((cx + s * math.cos(0.46), cy + s * math.sin(0.46), 0.0), 0.134, 0.016, brass_dk, u_segs=32, v_segs=10, rot_xyz=rt)
    # Star diagonal & angled eyepiece at rear
    ep_base = (cx - 0.84 * math.cos(0.46), cy - 0.84 * math.sin(0.46), 0.0)
    mb.add_box(ep_base, (0.09, 0.09, 0.09), dark, rot_xyz=(0.0, 0.0, 0.46))
    add_strut(mb, ep_base, (ep_base[0] - 0.08, ep_base[1] + 0.16, 0.0), 0.036, 0.044, dark, segs=18)
    # Twin brass focus knobs
    add_strut(mb, (cx - 0.66 * math.cos(0.46), cy - 0.66 * math.sin(0.46), -0.13), (cx - 0.66 * math.cos(0.46), cy - 0.66 * math.sin(0.46), 0.13), 0.012, 0.012, brass, segs=10)
    for kz in (-0.13, 0.13):
        mb.add_cylinder((cx - 0.66 * math.cos(0.46), cy - 0.66 * math.sin(0.46), kz), 0.044, 0.044, 0.028, brass, segs=22, rot_xyz=(math.pi * 0.5, 0.0, 0.0))

    # Parallel mini brass finder scope mounted atop tube
    f0 = (cx - 0.42 * math.cos(0.46) - 0.21 * math.sin(0.46), cy - 0.42 * math.sin(0.46) + 0.21 * math.cos(0.46), 0.0)
    f1 = (cx + 0.22 * math.cos(0.46) - 0.21 * math.sin(0.46), cy + 0.22 * math.sin(0.46) + 0.21 * math.cos(0.46), 0.0)
    add_strut(mb, f0, f1, 0.032, 0.038, brass, segs=18)
    for frac in (0.25, 0.75):
        fx = f0[0] + (f1[0] - f0[0]) * frac
        fy = f0[1] + (f1[1] - f0[1]) * frac
        add_strut(mb, (fx, fy, 0.0), (fx + 0.10 * math.sin(0.46), fy - 0.10 * math.cos(0.46), 0.0), 0.014, 0.014, brass_dk, segs=10)

    return mb, 0.78, 0.22, (0.16, 0.55, -0.04)
