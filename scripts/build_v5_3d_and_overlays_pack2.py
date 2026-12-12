#!/usr/bin/env python3
"""Build V5 Round 3 universal 3D models (model_23..model_32 with 1024x1024 previews)
and RGBA transparent PNG overlays (ui_35..ui_48).

Does NOT modify any existing scripts or overwrite model_01..22 / ui_01..34.
Strictly ZERO human figures.
"""

from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_3d_models import (
    MeshBuilder,
    export_glb,
    export_obj_mtl,
    rot_matrix,
    transform_points,
)
from build_overlays_and_luts import (
    FONT_HEITI,
    apply_rounded_mask,
    draw_centered_text,
    draw_heart,
    draw_plus_badge,
    draw_star,
    draw_warning_triangle,
    load_font,
    make_gradient_rect,
)

MODEL_DIR = ROOT / "05_3d_models_3D模型"
OVERLAY_DIR = ROOT / "01_images_图片素材" / "overlays_UI贴纸与字幕条_透明PNG"


# ==================== 3D GEOMETRY & 1024x1024 PREVIEW HELPERS ====================


def add_sphere(
    mb: MeshBuilder,
    center: tuple[float, float, float],
    radius: float,
    color: tuple[float, float, float],
    u_segs: int = 24,
    v_segs: int = 14,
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


def add_lathe(
    mb: MeshBuilder,
    profile_ry: list[tuple[float, float]],
    color: tuple[float, float, float],
    segs: int = 36,
    center: tuple[float, float, float] = (0.0, 0.0, 0.0),
    rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    smooth: bool = True,
    cap_bottom: bool = True,
    cap_top: bool = True,
) -> None:
    """Revolve a 2D (radius, y) profile around Y-axis into a watertight triangulated surface."""
    ang = np.linspace(0.0, 2.0 * math.pi, segs, endpoint=False)
    ca, sa = np.cos(ang), np.sin(ang)
    rings = []
    for r, y in profile_ry:
        ring = np.stack([r * ca, np.full(segs, y), r * sa], axis=-1)
        rings.append(ring)
    verts = np.vstack(rings).astype(np.float32)
    tris: list[list[int]] = []
    n_rings = len(profile_ry)
    for ir in range(n_rings - 1):
        b0 = ir * segs
        b1 = (ir + 1) * segs
        for k in range(segs):
            kn = (k + 1) % segs
            tris.append([b0 + k, b1 + k, b1 + kn])
            tris.append([b0 + k, b1 + kn, b0 + kn])

    extra = []
    if cap_bottom and profile_ry[0][0] > 1e-4:
        bi = len(verts) + len(extra)
        extra.append([0.0, profile_ry[0][1], 0.0])
        for k in range(segs):
            kn = (k + 1) % segs
            tris.append([bi, k, kn])
    if cap_top and profile_ry[-1][0] > 1e-4:
        ti = len(verts) + len(extra)
        extra.append([0.0, profile_ry[-1][1], 0.0])
        top0 = (n_rings - 1) * segs
        for k in range(segs):
            kn = (k + 1) % segs
            tris.append([ti, top0 + kn, top0 + k])
    if extra:
        verts = np.vstack([verts, np.array(extra, dtype=np.float32)])
    pts = transform_points(verts, rot_xyz, center)
    mb.add_mesh(pts, np.array(tris, dtype=np.uint32), color, smooth=smooth)


def add_arc_torus(
    mb: MeshBuilder,
    center: tuple[float, float, float],
    major_r: float,
    minor_r: float,
    u_start: float,
    u_end: float,
    color: tuple[float, float, float],
    u_segs: int = 28,
    v_segs: int = 12,
    rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> None:
    """Partial torus arc in the XZ plane from u_start to u_end radians."""
    verts = []
    for i in range(u_segs + 1):
        u = u_start + (u_end - u_start) * i / u_segs
        cu, su = math.cos(u), math.sin(u)
        for j in range(v_segs):
            v = 2.0 * math.pi * j / v_segs
            cv, sv = math.cos(v), math.sin(v)
            r = major_r + minor_r * cv
            verts.append([r * cu, minor_r * sv, r * su])
    tris = []
    for i in range(u_segs):
        for j in range(v_segs):
            jn = (j + 1) % v_segs
            a = i * v_segs + j
            b = (i + 1) * v_segs + j
            c = (i + 1) * v_segs + jn
            d = i * v_segs + jn
            tris.append([a, b, c])
            tris.append([a, c, d])
    pts = transform_points(np.array(verts, dtype=np.float32), rot_xyz, center)
    mb.add_mesh(pts, np.array(tris, dtype=np.uint32), color, smooth=True)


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


def render_preview_1024(
    path: Path,
    pos: np.ndarray,
    nrm: np.ndarray,
    col: np.ndarray,
    idx: np.ndarray,
    bg_top: tuple[int, int, int] = (12, 16, 28),
    bg_bot: tuple[int, int, int] = (26, 33, 52),
    cam_rot: tuple[float, float, float] = (0.20, 0.46, -0.09),
) -> None:
    """Crisp 1024x1024 studio-lit perspective preview render."""
    size = 1024
    t = np.linspace(0.0, 1.0, size, dtype=np.float32)[:, None, None]
    bg = (
        np.array(bg_top, dtype=np.float32)[None, None, :] * (1.0 - t)
        + np.array(bg_bot, dtype=np.float32)[None, None, :] * t
    )
    bg = np.repeat(bg, size, axis=1).astype(np.uint8)
    img = Image.fromarray(bg, mode="RGB")
    d = ImageDraw.Draw(img)

    # Soft studio floor pedestal ellipse
    d.ellipse((190, 725, 834, 920), fill=(bg_bot[0] + 15, bg_bot[1] + 19, bg_bot[2] + 26))

    c_mid = (pos.min(axis=0) + pos.max(axis=0)) * 0.5
    span = float(np.max(pos.max(axis=0) - pos.min(axis=0)))
    scale = 2.08 / max(span, 1e-5)
    p = (pos - c_mid) * scale
    rmat = rot_matrix(*cam_rot)
    pr = p @ rmat.T
    nr = nrm @ rmat.T

    cam_z = 4.25
    fov = 790.0
    z_depth = cam_z - pr[:, 2]
    px = size * 0.5 + pr[:, 0] * fov / np.maximum(z_depth, 0.5)
    py = size * 0.5 - pr[:, 1] * fov / np.maximum(z_depth, 0.5)

    tris = idx.reshape(-1, 3)
    tri_z = pr[tris, 2].mean(axis=1)
    order = np.argsort(tri_z)

    light1 = np.array([0.55, 0.72, 0.42], dtype=np.float32)
    light1 /= np.linalg.norm(light1)
    light2 = np.array([-0.68, 0.28, 0.68], dtype=np.float32)
    light2 /= np.linalg.norm(light2)
    view = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    half_v = light1 + view
    half_v /= np.linalg.norm(half_v)

    for ti in order:
        i0, i1, i2 = tris[ti]
        fn = (nr[i0] + nr[i1] + nr[i2]) / 3.0
        nlen = float(np.linalg.norm(fn))
        if nlen > 1e-6:
            fn /= nlen
        nd1 = abs(float(np.dot(fn, light1)))
        nd2 = max(0.0, float(np.dot(fn, light2)))
        spec = (max(0.0, abs(float(np.dot(fn, half_v)))) ** 20) * 0.40
        base = (col[i0] + col[i1] + col[i2]) / 3.0
        lit = base * (0.24 + 0.68 * nd1 + 0.24 * nd2) + np.array([1.0, 0.96, 0.90]) * spec
        rgb = tuple(int(np.clip(v * 255, 0, 255)) for v in lit)
        d.polygon(
            [(float(px[i0]), float(py[i0])), (float(px[i1]), float(py[i1])), (float(px[i2]), float(py[i2]))],
            fill=rgb,
        )

    img.save(path, format="PNG", optimize=True)


# ==================== 1. 10 NEW PROCEDURAL 3D MODELS (model_23..model_32) ====================


def build_model_23_holo_globe() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Holographic sci-fi desktop globe with meridian cradle, wireframe bands & orbital ring."""
    mb = MeshBuilder()
    titanium = (0.16, 0.20, 0.28)
    silver = (0.76, 0.82, 0.90)
    ocean = (0.08, 0.28, 0.56)
    cyan = (0.08, 0.92, 1.00)
    land = (0.16, 0.82, 0.72)
    gold = (0.96, 0.78, 0.30)

    # Stepped circular holographic emitter pedestal
    mb.add_cylinder((0.0, -0.94, 0.0), 0.72, 0.64, 0.14, titanium, segs=44)
    mb.add_torus((0.0, -0.87, 0.0), major_r=0.65, minor_r=0.020, color=cyan, u_segs=44, v_segs=10)
    mb.add_cylinder((0.0, -0.78, 0.0), 0.36, 0.24, 0.18, silver, segs=32)

    # Curved metallic meridian C-cradle arc embracing the tilted globe
    add_arc_torus(mb, (0.0, 0.08, 0.0), major_r=0.80, minor_r=0.036, u_start=-math.pi * 0.55, u_end=math.pi * 0.55, color=silver, u_segs=32, v_segs=12, rot_xyz=(math.pi / 2, 0.0, 0.0))
    # Polar axis axle pins
    tilt = 0.32
    for sgn in (-1.0, 1.0):
        px = -sgn * 0.72 * math.sin(tilt)
        py = 0.08 + sgn * 0.72 * math.cos(tilt)
        mb.add_cylinder((px, py, 0.0), 0.032, 0.032, 0.22, gold, segs=14, rot_xyz=(0.0, 0.0, tilt))

    # Central deep-sapphire holographic globe core
    add_sphere(mb, (0.0, 0.08, 0.0), radius=0.64, color=ocean, u_segs=30, v_segs=18)

    # Glowing holographic latitude rings & meridian wireframe arcs
    for lat_deg in (-42.0, 0.0, 42.0):
        lr = math.radians(lat_deg)
        ring_r = 0.655 * math.cos(lr)
        ring_y = 0.655 * math.sin(lr)
        # Rotate ring center by axial tilt
        cx = -ring_y * math.sin(tilt)
        cy = 0.08 + ring_y * math.cos(tilt)
        mb.add_torus((cx, cy, 0.0), major_r=ring_r, minor_r=0.012, color=cyan, u_segs=40, v_segs=8, rot_xyz=(0.0, 0.0, tilt))
    for k in range(3):
        ang = k * math.pi / 3.0
        mb.add_torus((0.0, 0.08, 0.0), major_r=0.655, minor_r=0.010, color=cyan, u_segs=40, v_segs=8, rot_xyz=(math.pi / 2, ang, tilt))

    # Sculptural raised stylized continental relief clusters hugging the globe
    land_patches = [
        (0.35, 0.25, 0.14), (0.55, 0.42, 0.12), (0.15, 0.62, 0.11),
        (-0.35, 1.35, 0.15), (-0.10, 1.55, 0.12), (0.40, 2.35, 0.15),
        (0.18, 2.62, 0.12), (-0.42, 3.65, 0.13), (0.28, 4.45, 0.16),
        (0.05, 4.72, 0.12), (-0.30, 5.45, 0.13),
    ]
    for lat, lon, rad in land_patches:
        x = 0.635 * math.cos(lat) * math.cos(lon)
        y = 0.635 * math.sin(lat)
        z = 0.635 * math.cos(lat) * math.sin(lon)
        add_sphere(mb, (x, 0.08 + y, z), radius=rad, color=land, u_segs=10, v_segs=6, scale_xyz=(1.0, 0.65, 1.0), smooth=False)

    # Outer tilted glowing orbital telemetry ring + miniature gold satellite node
    mb.add_torus((0.0, 0.08, 0.0), major_r=0.98, minor_r=0.016, color=gold, u_segs=52, v_segs=10, rot_xyz=(0.45, 0.18, -0.36))
    add_sphere(mb, (0.86, 0.44, 0.30), radius=0.068, color=gold, u_segs=14, v_segs=8)

    return mb, 0.68, 0.22, (0.20, 0.46, -0.09)


def build_model_24_bronze_incense_burner() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Classical Chinese patinated bronze tripod incense burner (国风青铜三足香炉)."""
    mb = MeshBuilder()
    bronze = (0.34, 0.44, 0.36)
    bronze_dark = (0.20, 0.27, 0.22)
    gold_bronze = (0.76, 0.60, 0.28)
    rosewood = (0.28, 0.13, 0.09)
    smoke = (0.86, 0.90, 0.94)

    # Carved rosewood circular stand underneath
    mb.add_cylinder((0.0, -0.78, 0.0), 0.72, 0.68, 0.10, rosewood, segs=40)
    mb.add_torus((0.0, -0.73, 0.0), major_r=0.68, minor_r=0.018, color=gold_bronze, u_segs=40, v_segs=10)

    # 3 graceful bronze tripod legs (三足) angled slightly outward
    for k in range(3):
        ang = k * (2.0 * math.pi / 3.0) + math.pi / 6.0
        lx, lz = 0.46 * math.cos(ang), 0.46 * math.sin(ang)
        rx = -0.18 * math.sin(ang)
        rz = 0.18 * math.cos(ang)
        mb.add_cylinder((lx, -0.50, lz), 0.068, 0.105, 0.50, bronze_dark, segs=16, rot_xyz=(rx, 0.0, rz))
        add_sphere(mb, (lx * 1.06, -0.70, lz * 1.06), 0.075, gold_bronze, u_segs=12, v_segs=8)

    # Wide sculpted cauldron body using smooth lathe profile
    belly_profile = [
        (0.28, -0.38),
        (0.56, -0.32),
        (0.74, -0.16),
        (0.76, 0.02),
        (0.66, 0.18),
        (0.58, 0.26),
        (0.66, 0.32),
        (0.62, 0.36),
    ]
    add_lathe(mb, belly_profile, color=bronze, segs=40)

    # Raised antique gilded bronze decorative neck & waist bands
    mb.add_torus((0.0, 0.02, 0.0), major_r=0.765, minor_r=0.026, color=gold_bronze, u_segs=40, v_segs=10)
    mb.add_torus((0.0, 0.32, 0.0), major_r=0.655, minor_r=0.028, color=gold_bronze, u_segs=40, v_segs=10)
    # 12 embossed bronze perimeter ridge bosses around waist band
    for k in range(12):
        ang = k * math.pi / 6.0
        mb.add_box((0.77 * math.cos(ang), 0.02, 0.77 * math.sin(ang)), (0.04, 0.12, 0.04), gold_bronze, rot_xyz=(0.0, -ang, 0.0))

    # Twin upturned imperial arched ear handles (朝天双耳) on +/-X sides
    for sx in (-1.0, 1.0):
        mb.add_torus((sx * 0.64, 0.44, 0.0), major_r=0.16, minor_r=0.036, color=gold_bronze, u_segs=28, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))

    # Domed openwork bronze censer lid + golden lotus-bud finial knob
    lid_profile = [
        (0.58, 0.35),
        (0.54, 0.46),
        (0.38, 0.60),
        (0.18, 0.68),
        (0.06, 0.70),
    ]
    add_lathe(mb, lid_profile, color=bronze_dark, segs=32)
    for k in range(8):
        ang = k * math.pi / 4.0
        mb.add_box((0.40 * math.cos(ang), 0.54, 0.40 * math.sin(ang)), (0.28, 0.026, 0.036), gold_bronze, rot_xyz=(0.0, -ang, -0.58))
    mb.add_cylinder((0.0, 0.74, 0.0), 0.10, 0.06, 0.09, gold_bronze, segs=16)
    add_sphere(mb, (0.0, 0.86, 0.0), 0.11, gold_bronze, u_segs=18, v_segs=12, scale_xyz=(0.88, 1.22, 0.88))

    # Stylized delicate incense wisps rising smoothly above finial
    for idx, (wx, wy, wz, rad) in enumerate([(0.05, 1.05, 0.02, 0.045), (-0.06, 1.18, 0.05, 0.055), (0.06, 1.32, -0.02, 0.048)]):
        add_sphere(mb, (wx, wy, wz), radius=rad, color=smoke, u_segs=12, v_segs=8, scale_xyz=(1.4, 0.85, 0.9))

    return mb, 0.76, 0.34, (0.22, 0.48, -0.09)


def build_model_25_festive_red_lantern() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Festive ribbed scarlet-red Chinese palace silk lantern with gold lotus caps & flowing tassel."""
    mb = MeshBuilder()
    scarlet = (0.86, 0.10, 0.12)
    crimson = (0.68, 0.07, 0.10)
    gold = (0.96, 0.76, 0.24)
    gold_bright = (1.00, 0.88, 0.44)
    wood = (0.30, 0.12, 0.08)

    # Top suspension ring & braided hanger stem
    mb.add_torus((0.0, 1.18, 0.0), major_r=0.10, minor_r=0.020, color=gold, u_segs=26, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_cylinder((0.0, 0.96, 0.0), 0.032, 0.032, 0.30, gold, segs=14)
    # Ornate top gilded lotus crown cap
    mb.add_cylinder((0.0, 0.74, 0.0), 0.44, 0.34, 0.14, gold, segs=24)
    mb.add_torus((0.0, 0.67, 0.0), major_r=0.45, minor_r=0.030, color=gold_bright, u_segs=32, v_segs=10)
    mb.add_cylinder((0.0, 0.84, 0.0), 0.24, 0.12, 0.10, wood, segs=16)

    # Plump ribbed ovoid scarlet silk lantern body (14 vertical meridian silk ribs)
    add_sphere(mb, (0.0, 0.16, 0.0), radius=0.72, color=scarlet, u_segs=28, v_segs=18, scale_xyz=(1.04, 0.78, 1.04))
    for k in range(14):
        ang = k * (2.0 * math.pi / 14.0)
        mb.add_torus((0.0, 0.16, 0.0), major_r=0.58, minor_r=0.024, color=crimson if k % 2 else gold, u_segs=32, v_segs=8, rot_xyz=(math.pi / 2, ang, 0.0))

    # Decorative equatorial gilded band around lantern belly
    mb.add_torus((0.0, 0.16, 0.0), major_r=0.755, minor_r=0.018, color=gold_bright, u_segs=44, v_segs=8)

    # Bottom gilded lotus collar cap
    mb.add_torus((0.0, -0.35, 0.0), major_r=0.43, minor_r=0.030, color=gold_bright, u_segs=32, v_segs=10)
    mb.add_cylinder((0.0, -0.43, 0.0), 0.34, 0.42, 0.14, gold, segs=24)

    # Geometric Chinese knot diamond pendant + layered flowing crimson silk tassel
    knot = [(0.0, 0.13), (0.11, 0.0), (0.0, -0.13), (-0.11, 0.0)]
    mb.add_extruded_polygon(knot, depth=0.055, color=crimson, center=(0.0, -0.62, 0.0))
    add_sphere(mb, (0.0, -0.78, 0.0), 0.072, gold, u_segs=16, v_segs=10)
    mb.add_cylinder((0.0, -1.04, 0.0), 0.12, 0.052, 0.44, scarlet, segs=24)
    # 6 perimeter golden tassel threads accenting the silk skirt
    for k in range(6):
        ang = k * math.pi / 3.0
        mb.add_cylinder((0.095 * math.cos(ang), -1.04, 0.095 * math.sin(ang)), 0.012, 0.008, 0.42, gold, segs=8)

    return mb, 0.42, 0.34, (0.18, 0.44, -0.07)


def build_model_26_cyber_portal_ring() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Sci-fi holographic circular stargate portal ring with glowing chevron emitter locks."""
    mb = MeshBuilder()
    titanium = (0.15, 0.18, 0.25)
    armor = (0.28, 0.33, 0.42)
    cyan = (0.06, 0.92, 1.00)
    magenta = (0.88, 0.22, 0.96)
    portal_core = (0.10, 0.56, 0.86)

    # Heavy chamfered base platform + glowing power conduit strip
    mb.add_box((0.0, -0.88, 0.0), (1.76, 0.18, 0.82), titanium)
    mb.add_box((0.0, -0.76, 0.0), (1.42, 0.09, 0.58), armor)
    mb.add_box((0.0, -0.71, 0.28), (1.28, 0.035, 0.04), cyan)
    # Angled side stabilizer buttresses locking onto ring
    for sx in (-1.0, 1.0):
        mb.add_box((sx * 0.72, -0.48, 0.0), (0.22, 0.54, 0.34), armor, rot_xyz=(0.0, 0.0, sx * 0.34))

    # Main standing mechanical portal torus frame (vertical XY plane -> rot_xyz=(pi/2, 0, 0))
    cy_ring = 0.16
    R_main = 0.86
    mb.add_torus((0.0, cy_ring, 0.0), major_r=R_main, minor_r=0.115, color=titanium, u_segs=48, v_segs=16, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_torus((0.0, cy_ring, 0.075), major_r=R_main - 0.07, minor_r=0.024, color=cyan, u_segs=48, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_torus((0.0, cy_ring, -0.075), major_r=R_main - 0.07, minor_r=0.024, color=magenta, u_segs=48, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))

    # 12 armored stargate chevron emitter blocks around outer ring circumference
    for k in range(12):
        ang = k * math.pi / 6.0
        cx = (R_main + 0.05) * math.cos(ang)
        cy = cy_ring + (R_main + 0.05) * math.sin(ang)
        mb.add_box((cx, cy, 0.0), (0.16, 0.16, 0.28), armor, rot_xyz=(0.0, 0.0, ang))
        # Luminous energy chevron tooth pointing inward
        ix = (R_main - 0.06) * math.cos(ang)
        iy = cy_ring + (R_main - 0.06) * math.sin(ang)
        mb.add_box((ix, iy, 0.0), (0.11, 0.06, 0.18), cyan if k % 2 == 0 else magenta, rot_xyz=(0.0, 0.0, ang))

    # Translucent-feel faceted event horizon energy disc + floating inner harmonic ring
    mb.add_cylinder((0.0, cy_ring, 0.0), 0.72, 0.72, 0.024, portal_core, segs=32, rot_xyz=(math.pi / 2, 0.0, 0.0), smooth=False)
    mb.add_torus((0.0, cy_ring, 0.04), major_r=0.52, minor_r=0.016, color=cyan, u_segs=40, v_segs=8, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_torus((0.0, cy_ring, -0.04), major_r=0.34, minor_r=0.014, color=magenta, u_segs=36, v_segs=8, rot_xyz=(math.pi / 2, 0.0, 0.0))

    return mb, 0.80, 0.22, (0.20, 0.44, -0.08)


def build_model_27_cinema_clapperboard() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Deluxe studio acrylic cinema clapperboard with SMPTE color chips & open hinged arm."""
    mb = MeshBuilder()
    slate = (0.14, 0.15, 0.19)
    white = (0.95, 0.96, 0.97)
    black = (0.07, 0.07, 0.09)
    brass = (0.92, 0.74, 0.28)
    wood = (0.34, 0.20, 0.12)

    # Studio wooden presentation base cradle stand
    mb.add_box((0.0, -0.78, -0.02), (1.30, 0.10, 0.46), wood)
    mb.add_box((-0.44, -0.68, -0.10), (0.12, 0.14, 0.14), brass)
    mb.add_box((0.44, -0.68, -0.10), (0.12, 0.14, 0.14), brass)

    # Main studio slate board with crisp white perimeter border frame
    mb.add_box((0.0, -0.14, 0.0), (1.68, 1.12, 0.09), slate)
    # Clean raised front grid dividers (strictly blank — zero text)
    for yb in (0.16, -0.08, -0.32):
        mb.add_box((0.0, yb, 0.052), (1.50, 0.026, 0.016), white)
    for xb in (-0.36, 0.36):
        mb.add_box((xb, 0.04, 0.052), (0.026, 0.24, 0.016), white)

    # Authentic SMPTE color calibration blocks along lower bar
    smpte = [
        (0.92, 0.20, 0.24), (0.96, 0.78, 0.16), (0.18, 0.78, 0.38),
        (0.14, 0.76, 0.92), (0.22, 0.42, 0.92), (0.84, 0.24, 0.84),
    ]
    for k, col in enumerate(smpte):
        cx = -0.58 + k * 0.232
        mb.add_box((cx, -0.50, 0.052), (0.20, 0.14, 0.018), col)

    # Fixed lower striped clapper bar (7 bold alternating blocks)
    for k in range(7):
        x = -0.72 + k * 0.24
        mb.add_box((x, 0.50, 0.0), (0.225, 0.15, 0.11), white if k % 2 == 0 else black)

    # Hinged open upper clapper arm tilted 24 deg
    hx, hy = -0.84, 0.59
    ang = 0.40
    for k in range(7):
        lx = 0.12 + k * 0.24
        ly = 0.095
        wx = hx + lx * math.cos(ang) - ly * math.sin(ang)
        wy = hy + lx * math.sin(ang) + ly * math.cos(ang)
        mb.add_box((wx, wy, 0.0), (0.225, 0.15, 0.11), black if k % 2 == 0 else white, rot_xyz=(0.0, 0.0, ang))

    # Brushed brass hinge bracket & 3 bolt studs
    mb.add_box((-0.80, 0.58, 0.0), (0.20, 0.26, 0.135), brass)
    for dy_b in (-0.06, 0.06):
        mb.add_cylinder((-0.80, 0.58 + dy_b, 0.075), 0.024, 0.024, 0.03, white, segs=12, rot_xyz=(math.pi / 2, 0.0, 0.0))

    return mb, 0.36, 0.38, (0.16, 0.42, -0.06)


def build_model_28_marble_cylinder_podium() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Minimalist fluted marble cylinder multi-pedestal studio display showcase."""
    mb = MeshBuilder()
    marble_white = (0.94, 0.93, 0.90)
    marble_warm = (0.85, 0.82, 0.77)
    nero_marble = (0.18, 0.19, 0.22)
    gold = (0.93, 0.76, 0.36)

    # Wide circular travertine studio floor plinth
    mb.add_cylinder((0.0, -0.82, 0.0), 1.24, 1.24, 0.12, marble_warm, segs=56)
    mb.add_torus((0.0, -0.76, 0.0), major_r=1.24, minor_r=0.016, color=gold, u_segs=56, v_segs=10)

    # Hero central tall fluted white-marble cylinder (18 vertical Doric flutes + gold crown inlay)
    mb.add_cylinder((0.0, -0.14, -0.06), 0.46, 0.46, 1.24, marble_white, segs=48)
    for k in range(18):
        ang = k * (2.0 * math.pi / 18.0)
        fx = 0.455 * math.cos(ang)
        fz = -0.06 + 0.455 * math.sin(ang)
        mb.add_cylinder((fx, -0.14, fz), 0.032, 0.032, 1.18, marble_warm, segs=10)
    mb.add_cylinder((0.0, 0.50, -0.06), 0.49, 0.49, 0.07, marble_white, segs=48)
    mb.add_torus((0.0, 0.535, -0.06), major_r=0.49, minor_r=0.018, color=gold, u_segs=48, v_segs=10)

    # Secondary mid-height smooth warm-greige cylinder offset left-front
    mb.add_cylinder((-0.66, -0.44, 0.34), 0.34, 0.34, 0.64, marble_warm, segs=40)
    mb.add_torus((-0.66, -0.12, 0.34), major_r=0.34, minor_r=0.015, color=gold, u_segs=40, v_segs=10)

    # Low wide charcoal Nero-Marquina step cylinder offset right-front
    mb.add_cylinder((0.68, -0.58, 0.36), 0.36, 0.36, 0.36, nero_marble, segs=40)
    mb.add_torus((0.68, -0.40, 0.36), major_r=0.36, minor_r=0.015, color=gold, u_segs=40, v_segs=10)

    # Minimalist golden architectural wire arch halo rising behind hero podium
    add_arc_torus(mb, (0.0, 0.24, -0.58), major_r=0.82, minor_r=0.022, u_start=0.0, u_end=math.pi, color=gold, u_segs=36, v_segs=10, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_cylinder((-0.82, -0.26, -0.58), 0.022, 0.022, 1.00, gold, segs=12)
    mb.add_cylinder((0.82, -0.26, -0.58), 0.022, 0.022, 1.00, gold, segs=12)

    return mb, 0.28, 0.44, (0.22, 0.42, -0.08)


def build_model_29_neon_guide_arrow() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Glowing floating 3D neon directional guide arrow with trailing velocity chevrons."""
    mb = MeshBuilder()
    chassis = (0.34, 0.40, 0.52)
    cyan = (0.08, 0.95, 1.00)
    mint = (0.28, 1.00, 0.82)
    violet = (0.76, 0.34, 1.00)

    # Split shaft + triangular arrowhead cleanly (convex pieces -> flawless triangulation in add_extruded_polygon!)
    # Outer metallic bevel chassis
    mb.add_box((-0.18, 0.14, 0.0), (0.70, 0.40, 0.18), chassis)
    head_outer = [(0.14, -0.48), (0.88, 0.0), (0.14, 0.48)]
    mb.add_extruded_polygon(head_outer, depth=0.18, color=chassis, center=(0.0, 0.14, 0.0))

    # Raised luminous electric-cyan core faces on both shaft and arrowhead (proud of z=+/-0.09)
    mb.add_box((-0.18, 0.14, 0.0), (0.62, 0.24, 0.23), cyan)
    head_inner = [(0.18, -0.34), (0.72, 0.0), (0.18, 0.34)]
    mb.add_extruded_polygon(head_inner, depth=0.23, color=cyan, center=(0.0, 0.14, 0.0))

    # 3 staggered trailing glowing velocity chevron fins behind the tail (-X) built as convex arm pairs
    for ox, sc, col in [(-0.68, 0.90, cyan), (-0.90, 0.74, mint), (-1.10, 0.58, violet)]:
        mb.add_box((ox, 0.14 + 0.14 * sc, 0.0), (0.34 * sc, 0.095 * sc, 0.11), col, rot_xyz=(0.0, 0.0, -0.68))
        mb.add_box((ox, 0.14 - 0.14 * sc, 0.0), (0.34 * sc, 0.095 * sc, 0.11), col, rot_xyz=(0.0, 0.0, 0.68))

    # Floating holographic projection ring & dark emitter disc underneath
    mb.add_cylinder((0.0, -0.74, 0.0), 0.54, 0.48, 0.08, (0.20, 0.24, 0.34), segs=36)
    mb.add_torus((0.0, -0.69, 0.0), major_r=0.52, minor_r=0.020, color=cyan, u_segs=42, v_segs=10)
    mb.add_torus((0.0, -0.52, 0.0), major_r=0.38, minor_r=0.015, color=violet, u_segs=36, v_segs=8)

    return mb, 0.68, 0.20, (0.18, 0.42, -0.07)


def build_model_30_crystal_cluster() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Multi-faceted luminous amethyst-and-cyan crystal cluster rooted in volcanic basalt rock."""
    mb = MeshBuilder()
    basalt = (0.16, 0.17, 0.21)
    basalt_mid = (0.24, 0.25, 0.30)
    amethyst = (0.64, 0.24, 0.94)
    violet_hi = (0.82, 0.42, 1.00)
    cyan_hi = (0.18, 0.90, 0.98)
    teal = (0.10, 0.72, 0.86)

    # Faceted multi-chunk volcanic basalt mineral matrix base
    mb.add_cylinder((0.0, -0.62, 0.0), 0.96, 0.82, 0.26, basalt, segs=9, smooth=False)
    mb.add_cylinder((0.08, -0.44, -0.06), 0.74, 0.56, 0.22, basalt_mid, segs=7, smooth=False)
    mb.add_cylinder((-0.34, -0.52, 0.28), 0.46, 0.28, 0.24, basalt, segs=6, smooth=False)

    # Dramatic bouquet of 11 varied hexagonal faceted crystal spires
    spires = [
        # (center, radius, body_h, tip_h, rot_xyz, color)
        ((0.00, 0.26, 0.00), 0.24, 0.96, 0.44, (0.04, 0.2, -0.05), amethyst),
        ((0.28, 0.10, 0.18), 0.18, 0.76, 0.36, (0.24, 0.4, -0.32), cyan_hi),
        ((-0.26, 0.12, 0.20), 0.17, 0.74, 0.34, (0.26, -0.3, 0.30), violet_hi),
        ((0.18, 0.04, -0.30), 0.16, 0.68, 0.32, (-0.36, 0.5, -0.20), teal),
        ((-0.28, 0.02, -0.24), 0.16, 0.66, 0.30, (-0.32, -0.5, 0.34), amethyst),
        ((0.52, -0.14, -0.06), 0.13, 0.50, 0.26, (-0.12, 0.2, -0.62), cyan_hi),
        ((-0.52, -0.12, 0.02), 0.13, 0.52, 0.24, (0.10, -0.2, 0.64), violet_hi),
        ((0.04, -0.10, 0.46), 0.13, 0.48, 0.24, (0.58, 0.1, -0.06), cyan_hi),
        ((-0.06, -0.14, -0.48), 0.12, 0.46, 0.22, (-0.60, 0.0, 0.08), violet_hi),
        ((0.36, -0.26, 0.38), 0.10, 0.36, 0.18, (0.48, 0.4, -0.48), teal),
        ((-0.40, -0.28, -0.34), 0.10, 0.34, 0.18, (-0.44, -0.3, 0.52), amethyst),
    ]
    for pos, rad, bh, th, rot, col in spires:
        mb.add_crystal_prism(pos, radius=rad, body_h=bh, tip_h=th, color=col, sides=6, rot_xyz=rot)

    return mb, 0.48, 0.14, (0.22, 0.48, -0.09)


def build_model_31_vintage_cinema_camera() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Classic Hollywood tripod-mounted 35mm cinema camera with rotating triple-lens turret."""
    mb = MeshBuilder()
    ebony = (0.12, 0.13, 0.16)
    bronze = (0.72, 0.56, 0.26)
    silver = (0.84, 0.86, 0.90)
    walnut = (0.44, 0.24, 0.13)
    glass = (0.14, 0.54, 0.84)

    # Full 3-leg hardwood & brass vintage studio tripod
    head_y = -0.12
    mb.add_cylinder((0.0, head_y, 0.0), 0.22, 0.20, 0.12, ebony, segs=24)
    # Pan handle extending toward -X
    mb.add_cylinder((-0.44, head_y - 0.12, -0.06), 0.022, 0.018, 0.72, silver, segs=12, rot_xyz=(0.0, 0.0, 1.24))
    mb.add_cylinder((-0.78, head_y - 0.24, -0.06), 0.032, 0.032, 0.18, ebony, segs=12, rot_xyz=(0.0, 0.0, 1.24))

    for k in range(3):
        ang = k * (2.0 * math.pi / 3.0) + math.pi / 6.0
        ca, sa = math.cos(ang), math.sin(ang)
        # Slanted wooden tripod leg from head (r=0.14, y=-0.16) to foot (r=0.66, y=-1.12)
        lx, ly, lz = 0.40 * ca, -0.64, 0.40 * sa
        rx = -0.46 * sa
        rz = 0.46 * ca
        mb.add_cylinder((lx, ly, lz), 0.026, 0.042, 1.08, walnut, segs=12, rot_xyz=(rx, 0.0, rz))
        # Brass foot ferrule
        mb.add_cylinder((0.64 * ca, -1.08, 0.64 * sa), 0.022, 0.030, 0.12, bronze, segs=12, rot_xyz=(rx, 0.0, rz))
    # Mid-height tripod spreader triangle ring
    mb.add_torus((0.0, -0.74, 0.0), major_r=0.44, minor_r=0.016, color=bronze, u_segs=24, v_segs=8)

    # Classic rounded-shoulder cinema camera body on fluid head (facing +X)
    by = 0.28
    mb.add_box((0.0, by, 0.0), (0.76, 0.48, 0.44), ebony)
    mb.add_box((0.0, by, 0.23), (0.58, 0.34, 0.028), (0.22, 0.24, 0.28))
    # Brass footage counter wheel & chrome side rail
    mb.add_cylinder((0.12, by - 0.02, 0.26), 0.09, 0.09, 0.04, bronze, segs=22, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_cylinder((-0.18, by + 0.06, 0.26), 0.045, 0.045, 0.05, silver, segs=16, rot_xyz=(math.pi / 2, 0.0, 0.0))

    # Twin vintage brass-trimmed 400ft film magazines on top
    for mx in (-0.24, 0.24):
        mb.add_cylinder((mx, by + 0.48, 0.0), 0.25, 0.25, 0.18, ebony, segs=32, rot_xyz=(math.pi / 2, 0.0, 0.0))
        mb.add_torus((mx, by + 0.48, 0.09), major_r=0.235, minor_r=0.018, color=bronze, u_segs=32, v_segs=8, rot_xyz=(math.pi / 2, 0.0, 0.0))
        mb.add_cylinder((mx, by + 0.48, 0.0), 0.075, 0.075, 0.22, silver, segs=18, rot_xyz=(math.pi / 2, 0.0, 0.0))

    # Iconic circular rotating 3-lens cinema turret nose (+X front)
    mb.add_cylinder((0.41, by, 0.0), 0.22, 0.22, 0.07, silver, segs=28, rot_xyz=(0.0, 0.0, math.pi / 2))
    turret_lenses = [
        # (dy, dz, radius, length)
        (0.08, 0.0, 0.088, 0.34),    # hero long telephoto prime
        (-0.07, 0.085, 0.068, 0.22),  # medium prime
        (-0.07, -0.085, 0.058, 0.16), # wide prime
    ]
    for dy, dz, rad, llen in turret_lenses:
        mb.add_cylinder((0.44 + llen * 0.5, by + dy, dz), rad, rad * 0.92, llen, ebony, segs=22, rot_xyz=(0.0, 0.0, math.pi / 2))
        mb.add_cylinder((0.44 + llen * 0.55, by + dy, dz), rad * 1.06, rad * 1.06, 0.036, bronze, segs=22, rot_xyz=(0.0, 0.0, math.pi / 2))
        mb.add_cylinder((0.44 + llen + 0.01, by + dy, dz), rad * 0.80, rad * 0.80, 0.02, glass, segs=20, rot_xyz=(0.0, 0.0, math.pi / 2))

    # Side optical finder scope tube
    mb.add_cylinder((-0.14, by + 0.14, 0.30), 0.042, 0.036, 0.54, silver, segs=16, rot_xyz=(0.0, 0.0, math.pi / 2))
    mb.add_cylinder((-0.44, by + 0.14, 0.30), 0.070, 0.040, 0.08, ebony, segs=18, rot_xyz=(0.0, 0.0, math.pi / 2))

    return mb, 0.72, 0.30, (0.18, -0.56, 0.08)


def build_model_32_golden_trophy_base() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    """Luxury gilded geometric award trophy with floating faceted crystal star & obsidian plinth."""
    mb = MeshBuilder()
    obsidian = (0.11, 0.12, 0.16)
    obsidian_hi = (0.19, 0.21, 0.27)
    gold = (0.95, 0.77, 0.28)
    gold_light = (1.00, 0.89, 0.48)
    gold_deep = (0.76, 0.56, 0.16)

    # Heavy multi-stepped octagonal obsidian award plinth
    mb.add_cylinder((0.0, -0.84, 0.0), 0.80, 0.76, 0.18, obsidian, segs=8, smooth=False)
    mb.add_cylinder((0.0, -0.73, 0.0), 0.74, 0.74, 0.036, gold, segs=8, smooth=False)
    mb.add_cylinder((0.0, -0.56, 0.0), 0.62, 0.56, 0.32, obsidian_hi, segs=8, smooth=False)
    # Blank brushed-gold front award plaque bar (zero text)
    mb.add_box((0.0, -0.56, 0.56), (0.44, 0.16, 0.032), gold_light)
    mb.add_cylinder((0.0, -0.38, 0.0), 0.54, 0.44, 0.08, gold, segs=8, smooth=False)

    # Fluted golden trophy waist pedestal stem
    stem_profile = [
        (0.38, -0.34),
        (0.20, -0.22),
        (0.14, -0.02),
        (0.24, 0.16),
        (0.34, 0.24),
    ]
    add_lathe(mb, stem_profile, color=gold_deep, segs=12, smooth=False)

    # 4 sweeping spiraling gilded geometric ribbon blades cradling the centerpiece
    for k in range(4):
        ang = k * math.pi / 2.0
        for step in range(5):
            u = step / 4.0
            a_seg = ang + u * 0.72
            rad = 0.26 + 0.26 * math.sin(u * math.pi * 0.82)
            py = 0.22 + u * 0.82
            mb.add_box(
                (rad * math.cos(a_seg), py, rad * math.sin(a_seg)),
                (0.08, 0.24, 0.16 * (1.0 - 0.35 * u)),
                gold if step % 2 == 0 else gold_light,
                rot_xyz=(0.18, -a_seg, -0.28 + 0.52 * u),
            )

    # Central hovering faceted diamond-crystal award emblem
    mb.add_crystal_prism((0.0, 0.66, 0.0), radius=0.25, body_h=0.14, tip_h=0.34, color=gold_light, sides=6)
    # Tilted luxury gilded laurel halo ring crowning the emblem
    mb.add_torus((0.0, 0.66, 0.0), major_r=0.56, minor_r=0.028, color=gold, u_segs=48, v_segs=12, rot_xyz=(math.pi / 2, 0.25, 0.14))

    return mb, 0.88, 0.18, (0.18, 0.46, -0.08)


def build_v5_3d_models() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("model_23_全息科技地球仪_HoloGlobe", build_model_23_holo_globe),
        ("model_24_国风青铜三足香炉_BronzeIncenseBurner", build_model_24_bronze_incense_burner),
        ("model_25_古风喜庆红灯笼_PalaceLantern", build_model_25_festive_red_lantern),
        ("model_26_赛博全息环形传送门_CyberPortalRing", build_model_26_cyber_portal_ring),
        ("model_27_电影场记打板_CinemaClapperboard", build_model_27_cinema_clapperboard),
        ("model_28_极简大理石圆柱展台_MarbleCylinderPodium", build_model_28_marble_cylinder_podium),
        ("model_29_发光悬浮指引箭头_NeonGuideArrow", build_model_29_neon_guide_arrow),
        ("model_30_多面体发光水晶簇_CrystalCluster", build_model_30_crystal_cluster),
        ("model_31_复古胶片电影摄影机_VintageCinemaCamera", build_model_31_vintage_cinema_camera),
        ("model_32_鎏金几何奖杯底座_GoldenTrophyBase", build_model_32_golden_trophy_base),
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


# ==================== 2. 14 NEW CRISP RGBA PNG OVERLAYS (ui_35..ui_48) ====================


def build_ui_35_douyin_top_title_frame() -> None:
    """1080x1920 Douyin 9:16 top headline banner frame positioned safely below status bar."""
    w, h = 1080, 1920
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    bx, by, bw, bh = 64 * S, 206 * S, (w - 128) * S, 206 * S
    # Soft shadow behind title banner
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((bx, by + 16, bx + bw, by + bh + 16), radius=34, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    canvas.alpha_composite(shadow)

    # Frosted dark glass banner card
    body = make_gradient_rect(bw, bh, (18, 20, 32, 224), (32, 24, 42, 214), horizontal=True)
    body = apply_rounded_mask(body, radius=34)
    canvas.alpha_composite(body, (bx, by))

    # Top glowing coral-gold accent ribbon pill overlapping top-center
    pw, ph = 330 * S, 64 * S
    px, py = (W - pw) // 2, by - ph // 2
    pill = make_gradient_rect(pw, ph, (255, 84, 72, 255), (255, 174, 52, 255), horizontal=True)
    pill = apply_rounded_mask(pill, radius=ph // 2)
    canvas.alpha_composite(pill, (px, py))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=34, outline=(255, 206, 114, 230), width=5)
    d.rounded_rectangle((bx + 14, by + 14, bx + bw - 14, by + bh - 14), radius=24, outline=(255, 255, 255, 58), width=2)
    # Crisp bottom center gold accent bar inside blank headline zone
    d.rounded_rectangle((W // 2 - 140 * S, by + bh - 26 * S, W // 2 + 140 * S, by + bh - 18 * S), radius=4, fill=(255, 204, 102, 230))

    draw_centered_text(d, (W / 2, py + ph / 2), "爆款干货 · 必看重点", load_font(FONT_HEITI, 30 * S), (255, 254, 248, 255))

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_35_抖音带货干货顶部标题框_1080x1920.png")


def build_ui_36_wechat_chapter_progress() -> None:
    """1920x1080 widescreen 4-chapter progress bar overlay along bottom safe margin."""
    w, h = 1920, 1080
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    mx = 76 * S
    bar_y = 972 * S
    bar_h = 68 * S
    total_w = W - 2 * mx
    gap = 16 * S
    seg_w = (total_w - 3 * gap) // 4

    # Soft bottom shadow bar
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((mx - 12, bar_y - 10, W - mx + 12, bar_y + bar_h + 18), radius=22, fill=(0, 0, 0, 145))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(shadow)

    labels = ["01  开篇引入", "02  核心拆解", "03  实战案例", "04  总结复盘"]
    f_lbl = load_font(FONT_HEITI, 24 * S)
    for i, lbl in enumerate(labels):
        sx = mx + i * (seg_w + gap)
        if i == 0:
            seg = make_gradient_rect(seg_w, bar_h, (0, 198, 232, 236), (52, 134, 248, 236), horizontal=True)
        else:
            seg = make_gradient_rect(seg_w, bar_h, (18, 24, 38, 206), (26, 32, 48, 196), horizontal=True)
        seg = apply_rounded_mask(seg, radius=16 * S)
        canvas.alpha_composite(seg, (sx, bar_y))

        d = ImageDraw.Draw(canvas)
        outline_col = (140, 244, 255, 245) if i == 0 else (255, 255, 255, 86)
        d.rounded_rectangle((sx, bar_y, sx + seg_w, bar_y + bar_h), radius=16 * S, outline=outline_col, width=3)
        txt_col = (255, 255, 255, 255) if i == 0 else (216, 224, 238, 215)
        draw_centered_text(d, (sx + seg_w / 2, bar_y + bar_h / 2), lbl, f_lbl, txt_col)

    # Fine overall progress rail right above the 4 chapter pills
    ry = bar_y - 18 * S
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((mx, ry, W - mx, ry + 8), radius=4, fill=(255, 255, 255, 70))
    d.rounded_rectangle((mx, ry, mx + seg_w, ry + 8), radius=4, fill=(68, 236, 255, 245))
    d.ellipse((mx + seg_w - 10, ry - 6, mx + seg_w + 10, ry + 14), fill=(255, 255, 255, 255), outline=(0, 224, 255, 255), width=3)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_36_视频号章节进度条_1920x1080.png")


def build_ui_37_countdown_energy_badge() -> None:
    """640x240 high-energy countdown corner badge plate."""
    w, h = 640, 240
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    px, py = 36 * S, 42 * S
    bw, bh = (w - 72) * S, (h - 84) * S

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((px, py, px + bw, py + bh), radius=28 * S, outline=(255, 78, 52, 220), width=18)
    glow = glow.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(glow)

    body = make_gradient_rect(bw, bh, (22, 12, 16, 238), (44, 16, 18, 232), horizontal=True)
    body = apply_rounded_mask(body, radius=26 * S)
    canvas.alpha_composite(body, (px, py))

    # Left crimson-orange countdown tag
    tw = int(bw * 0.56)
    tag = make_gradient_rect(tw, bh - 20, (236, 44, 58, 255), (255, 138, 36, 255), horizontal=True)
    tag = apply_rounded_mask(tag, radius=20 * S)
    canvas.alpha_composite(tag, (px + 10, py + 10))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((px, py, px + bw, py + bh), radius=26 * S, outline=(255, 208, 108, 250), width=6)
    # Recessed right digital timer slot (blank-friendly with subtle 3 countdown indicator dots)
    rx0 = px + tw + 24
    rx1 = px + bw - 22
    d.rounded_rectangle((rx0, py + 22, rx1, py + bh - 22), radius=14 * S, fill=(10, 8, 12, 230), outline=(255, 146, 72, 165), width=3)
    draw_centered_text(d, (px + 10 + tw / 2, py + bh / 2), "高能倒计时", load_font(FONT_HEITI, 44 * S), (255, 252, 244, 255))
    draw_centered_text(d, ((rx0 + rx1) / 2, py + bh / 2 - 4), "03", load_font(FONT_HEITI, 58 * S), (255, 224, 118, 255))

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_37_倒计时高能角标框_640x240.png")


def build_ui_38_glass_quote_card() -> None:
    """1080x640 frosted glassmorphism transparent quote card."""
    w, h = 1080, 640
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    px, py = 72 * S, 68 * S
    bw, bh = (w - 144) * S, (h - 136) * S

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((px + 10, py + 22, px + bw + 10, py + bh + 22), radius=42, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(28))
    canvas.alpha_composite(shadow)

    # Smoked translucent frosted glass card
    card = make_gradient_rect(bw, bh, (20, 24, 36, 198), (34, 38, 56, 178), horizontal=True)
    card = apply_rounded_mask(card, radius=42)
    canvas.alpha_composite(card, (px, py))

    # Diagonal subtle glass reflection highlight
    shine = make_gradient_rect(bw, bh // 2, (255, 255, 255, 36), (255, 255, 255, 0), horizontal=False)
    shine = apply_rounded_mask(shine, radius=42)
    canvas.alpha_composite(shine, (px, py))

    d = ImageDraw.Draw(canvas)
    gold = (242, 206, 128, 235)
    d.rounded_rectangle((px, py, px + bw, py + bh), radius=42, outline=gold, width=5)
    d.rounded_rectangle((px + 18, py + 18, px + bw - 18, py + bh - 18), radius=30, outline=(255, 255, 255, 58), width=2)

    # Sculpted golden geometric quotation marks at top-left & bottom-right
    f_q = load_font(FONT_HEITI, 120 * S)
    d.text((px + 42 * S, py + 14 * S), "“", font=f_q, fill=(248, 212, 126, 240))
    d.text((px + bw - 116 * S, py + bh - 132 * S), "”", font=f_q, fill=(248, 212, 126, 240))
    # Subtle minimalist golden author-attribution rule near bottom-center
    d.line((W // 2 - 120 * S, py + bh - 56 * S, W // 2 + 120 * S, py + bh - 56 * S), fill=(242, 206, 128, 165), width=4)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_38_金句引用玻璃态透明卡片_1080x640.png")


def build_ui_39_timeline_progress_bar() -> None:
    """1920x180 universal bottom timeline scrubber & progress indicator bar."""
    w, h = 1920, 180
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    mx = 96 * S
    cy = H // 2
    track_h = 24 * S
    track_w = W - 2 * mx

    # Frosted dark capsule shell
    shell = make_gradient_rect(track_w + 56 * S, 94 * S, (12, 16, 26, 215), (20, 26, 40, 208), horizontal=True)
    shell = apply_rounded_mask(shell, radius=47 * S)
    canvas.alpha_composite(shell, (mx - 28 * S, cy - 47 * S))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((mx - 28 * S, cy - 47 * S, W - mx + 28 * S, cy + 47 * S), radius=47 * S, outline=(255, 255, 255, 76), width=3)

    # Background track
    d.rounded_rectangle((mx, cy - track_h // 2, W - mx, cy + track_h // 2), radius=track_h // 2, fill=(255, 255, 255, 42))

    # Active cyan-to-gold gradient progress segment (42% fill)
    fill_w = int(track_w * 0.42)
    prog = make_gradient_rect(fill_w, track_h, (0, 226, 255, 255), (255, 204, 84, 255), horizontal=True)
    prog = apply_rounded_mask(prog, radius=track_h // 2)
    canvas.alpha_composite(prog, (mx, cy - track_h // 2))

    # Calibrated ruler tick marks above track + glowing circular playhead knob
    d = ImageDraw.Draw(canvas)
    for k in range(21):
        tx = mx + int(track_w * k / 20.0)
        th = 16 if k % 5 == 0 else 8
        d.line((tx, cy - track_h // 2 - 6 - th, tx, cy - track_h // 2 - 6), fill=(220, 236, 255, 165 if k % 5 == 0 else 90), width=3)
    kx = mx + fill_w
    d.ellipse((kx - 22 * S, cy - 22 * S, kx + 22 * S, cy + 22 * S), fill=(255, 255, 255, 255), outline=(255, 206, 92, 255), width=6)
    d.ellipse((kx - 8 * S, cy - 8 * S, kx + 8 * S, cy + 8 * S), fill=(0, 214, 255, 255))

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_39_底部时间轴进度指示条_1920x180.png")


def build_ui_40_vintage_timecode_rec_frame() -> None:
    """1920x1080 vintage film camera REC & timecode viewfinder frame."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Subtle contrast shadow behind HUD elements so white HUD reads over bright footage
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    m, L = 58, 72
    for sx, sy, dx, dy in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        sd.line((sx, sy, sx + dx * L, sy), fill=(0, 0, 0, 175), width=8)
        sd.line((sx, sy, sx, sy + dy * L), fill=(0, 0, 0, 175), width=8)
    shadow = shadow.filter(ImageFilter.GaussianBlur(5))
    img.alpha_composite(shadow)

    d = ImageDraw.Draw(img)
    white = (248, 246, 238, 238)
    warm_dim = (232, 224, 204, 175)
    rec_red = (255, 52, 58, 255)

    # Four viewfinder corner brackets
    for sx, sy, dx, dy in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        d.line((sx, sy, sx + dx * L, sy), fill=white, width=4)
        d.line((sx, sy, sx, sy + dy * L), fill=white, width=4)

    # Top-left glowing ● REC pill
    d.rounded_rectangle((108, 86, 252, 136), radius=10, fill=(14, 14, 18, 168), outline=(255, 255, 255, 86), width=2)
    d.ellipse((124, 100, 148, 124), fill=rec_red)
    f_md = load_font(FONT_HEITI, 28)
    f_sm = load_font(FONT_HEITI, 22)
    d.text((160, 96), "REC", font=f_md, fill=white)

    # Top-right battery icon & film format badge
    bx, by = w - 208, 94
    d.rounded_rectangle((bx, by, bx + 78, by + 34), radius=6, outline=white, width=3)
    d.rectangle((bx + 78, by + 9, bx + 86, by + 25), fill=white)
    for k in range(3):
        d.rectangle((bx + 7 + k * 22, by + 7, bx + 24 + k * 22, by + 27), fill=(84, 236, 142, 240))
    d.text((w - 376, 98), "35MM · 24FPS", font=f_sm, fill=warm_dim)

    # Bottom-left vintage film timecode plate
    d.rounded_rectangle((108, h - 138, 368, h - 86), radius=10, fill=(14, 14, 18, 168), outline=(255, 255, 255, 76), width=2)
    d.text((128, h - 126), "TC  00:00:12:08", font=f_md, fill=white)

    # Bottom-right stereo audio VU level meter bars
    d.text((w - 348, h - 126), "CH1/2", font=f_sm, fill=warm_dim)
    for row_i, level in enumerate([10, 8]):
        vy = h - 126 + row_i * 18
        for k in range(12):
            vx = w - 266 + k * 13
            col = (82, 236, 138, 220) if k < 8 else ((255, 212, 64, 225) if k < 10 else (255, 68, 68, 235))
            if k >= level:
                col = (255, 255, 255, 55)
            d.rectangle((vx, vy, vx + 9, vy + 11), fill=col)

    # Delicate center focus crosshair
    cx, cy = w // 2, h // 2
    d.line((cx - 28, cy, cx - 10, cy), fill=(255, 255, 255, 165), width=2)
    d.line((cx + 10, cy, cx + 28, cy), fill=(255, 255, 255, 165), width=2)
    d.line((cx, cy - 28, cx, cy - 10), fill=(255, 255, 255, 165), width=2)
    d.line((cx, cy + 10, cx, cy + 28), fill=(255, 255, 255, 165), width=2)

    img.save(OVERLAY_DIR / "ui_40_复古胶片时间码录制框_1920x1080.png")


def build_ui_41_highlighter_handdrawn_circle() -> None:
    """900x420 organic hand-drawn fluorescent highlighter circle emphasis sticker (RGBA)."""
    w, h = 900, 420
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    cx, cy = W * 0.50, H * 0.52
    rx, ry = W * 0.40, H * 0.36

    # Soft fluorescent glow layer
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)

    def sample_hand_loop(n_pts: int = 240) -> list[tuple[float, float]]:
        pts = []
        # Sweeps 1.16 full turns so ends overlap organically like real marker handwriting
        for i in range(n_pts):
            u = i / (n_pts - 1)
            th = -0.35 + u * (2.0 * math.pi * 1.15)
            # Subtle organic wobble + gentle spiral overlap drift
            wob = 1.0 + 0.035 * math.sin(th * 3.0 + 0.7) + 0.022 * math.cos(th * 5.0 - 0.4)
            rad_drift = 1.0 + 0.065 * (u - 0.5)
            x = cx + rx * wob * rad_drift * math.cos(th)
            y = cy + ry * wob * (1.0 - 0.04 * (u - 0.5)) * math.sin(th)
            pts.append((x, y))
        return pts

    loop_pts = sample_hand_loop()
    gd.line(loop_pts, fill=(255, 232, 32, 185), width=36, joint="curve")
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(glow)

    # Multi-pass variable-pressure fluorescent marker stroke
    d = ImageDraw.Draw(canvas)
    for i in range(len(loop_pts) - 1):
        u = i / max(len(loop_pts) - 2, 1)
        # Taper smoothly at pen-down and pen-lift ends
        taper = min(1.0, u * 10.0) * min(1.0, (1.0 - u) * 8.0)
        rad = max(5.0, (13.0 + 4.5 * math.sin(u * 14.0)) * taper)
        x0, y0 = loop_pts[i]
        d.ellipse((x0 - rad, y0 - rad, x0 + rad, y0 + rad), fill=(255, 240, 48, 240))
        # Subtle bright highlighter core sheen
        ir = rad * 0.48
        d.ellipse((x0 - ir, y0 - ir, x0 + ir, y0 + ir), fill=(255, 252, 172, 215))

    # Energetic hand-drawn emphasis tick marks at top-right corner
    ticks = [
        [(W * 0.85, H * 0.16), (W * 0.90, H * 0.09)],
        [(W * 0.89, H * 0.25), (W * 0.95, H * 0.22)],
        [(W * 0.80, H * 0.11), (W * 0.83, H * 0.04)],
    ]
    for p0, p1 in ticks:
        d.line([p0, p1], fill=(255, 238, 62, 245), width=11)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_41_荧光笔手绘圆圈重点标注贴纸_900x420.png")


def build_ui_42_five_star_rating_bar() -> None:
    """960x240 luxury 5-star review rating transparent capsule bar."""
    w, h = 960, 240
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    px, py = 44 * S, 42 * S
    bw, bh = (w - 88) * S, (h - 84) * S

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((px, py + 16, px + bw, py + bh + 16), radius=bh // 2, fill=(0, 0, 0, 145))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(shadow)

    body = make_gradient_rect(bw, bh, (18, 20, 30, 232), (34, 28, 22, 228), horizontal=True)
    body = apply_rounded_mask(body, radius=bh // 2)
    canvas.alpha_composite(body, (px, py))

    # Warm gold glow under the 5 stars
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cy = py + bh / 2
    for k in range(5):
        sx = px + (108 + k * 108) * S
        draw_star(gd, sx, cy, 46 * S, 21 * S, (255, 198, 42, 180))
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    canvas.alpha_composite(glow)

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((px, py, px + bw, py + bh), radius=bh // 2, outline=(248, 206, 98, 240), width=5)
    for k in range(5):
        sx = px + (108 + k * 108) * S
        draw_star(d, sx, cy, 42 * S, 19 * S, (255, 206, 56, 255))
        draw_star(d, sx, cy - 2 * S, 24 * S, 11 * S, (255, 244, 178, 220))

    # Right warm-gold recommendation badge pill
    d.line((px + 616 * S, py + 34, px + 616 * S, py + bh - 34), fill=(255, 220, 130, 105), width=3)
    draw_centered_text(d, (px + 744 * S, cy), "五星推荐", load_font(FONT_HEITI, 44 * S), (255, 226, 136, 255))

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_42_五星好评评分透明条_960x240.png")


def build_ui_43_dual_column_compare_9x16() -> None:
    """1080x1920 vertical 9:16 two-column comparison blank data card frame."""
    w, h = 1080, 1920
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Place cleanly inside Douyin safe zone (y=260..1460)
    top_y, bot_y = 280 * S, 1440 * S
    card_h = bot_y - top_y
    margin = 44 * S
    gap = 28 * S
    card_w = (W - 2 * margin - gap) // 2
    lx = margin
    rx = margin + card_w + gap

    # Soft backdrop shadow
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((lx, top_y + 16, lx + card_w, bot_y + 16), radius=30, fill=(0, 0, 0, 135))
    sd.rounded_rectangle((rx, top_y + 16, rx + card_w, bot_y + 16), radius=30, fill=(0, 0, 0, 135))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(shadow)

    # Left & Right translucent dark frosted cards + header bars
    for bx, c_top, c_edge, title in [
        (lx, ((0, 194, 240, 242), (38, 120, 248, 242)), (68, 234, 255, 245), "方案 A"),
        (rx, ((250, 92, 68, 242), (255, 164, 46, 242)), (255, 186, 84, 245), "方案 B"),
    ]:
        body = make_gradient_rect(card_w, card_h, (12, 18, 30, 176), (18, 24, 38, 152), horizontal=False)
        body = apply_rounded_mask(body, radius=30)
        canvas.alpha_composite(body, (bx, top_y))

        hdr_h = 104 * S
        hdr = make_gradient_rect(card_w, hdr_h, c_top[0], c_top[1], horizontal=True)
        hdr = apply_rounded_mask(hdr, radius=28)
        canvas.alpha_composite(hdr, (bx, top_y))

        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle((bx, top_y, bx + card_w, bot_y), radius=30, outline=c_edge, width=5)
        draw_centered_text(d, (bx + card_w / 2, top_y + hdr_h / 2), title, load_font(FONT_HEITI, 42 * S), (255, 255, 255, 255))
        # Subtle empty row divider hairlines ready for 4 comparison metrics
        for row_i in range(1, 4):
            ry = top_y + hdr_h + int((card_h - hdr_h) * row_i / 4.0)
            d.line((bx + 28 * S, ry, bx + card_w - 28 * S, ry), fill=(255, 255, 255, 58), width=3)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_43_双栏对比空数据框_1080x1920.png")


def build_ui_44_cinema_235_shimmer_letterbox() -> None:
    """1920x1080 2.35:1 widescreen cinema letterbox with warm optical shimmer hairline (text-free)."""
    w, h = 1920, 1080
    bar = 132
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Pure deep matte cinema bars
    d.rectangle((0, 0, w, bar), fill=(5, 6, 9, 255))
    d.rectangle((0, h - bar, w, h), fill=(5, 6, 9, 255))

    # Soft optical warm-champagne edge shimmer blooming delicately across center of both borders
    xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)
    horiz_env = 0.25 + 0.75 * np.exp(-(xx / 0.62) ** 2)
    yy = np.arange(h, dtype=np.float32)
    d_top = np.abs(yy - float(bar))
    d_bot = np.abs(yy - float(h - bar))
    glow_v = (np.exp(-(d_top / 5.5) ** 2) + np.exp(-(d_bot / 5.5) ** 2))[:, None] * horiz_env[None, :]
    core_v = (np.exp(-(d_top / 1.4) ** 2) + np.exp(-(d_bot / 1.4) ** 2))[:, None] * horiz_env[None, :]

    shimmer = np.zeros((h, w, 4), dtype=np.uint8)
    shimmer[:, :, 0] = np.clip(242.0 * (0.85 + 0.15 * core_v), 0, 255).astype(np.uint8)
    shimmer[:, :, 1] = np.clip(202.0 + 46.0 * core_v, 0, 255).astype(np.uint8)
    shimmer[:, :, 2] = np.clip(124.0 + 96.0 * core_v, 0, 255).astype(np.uint8)
    a_shim = np.clip(glow_v * 140.0 + core_v * 215.0, 0.0, 245.0)
    shimmer[:, :, 3] = np.where(a_shim > 4.0, a_shim, 0.0).astype(np.uint8)
    img.alpha_composite(Image.fromarray(shimmer, mode="RGBA"))

    img.save(OVERLAY_DIR / "ui_44_电影235宽银幕遮幅微光边_1920x1080.png")


def build_ui_45_hazard_corner_badge() -> None:
    """680x220 punchy red-and-black diagonal hazard stripe corner alert badge."""
    w, h = 680, 220
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    px, py = 36 * S, 36 * S
    bw, bh = (w - 72) * S, (h - 72) * S

    # Crimson outer warning glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((px, py, px + bw, py + bh), radius=24 * S, outline=(255, 42, 52, 220), width=18)
    glow = glow.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(glow)

    # Diagonal red-and-black hazard stripe body
    stripe_img = Image.new("RGBA", (bw, bh), (16, 12, 14, 246))
    sd = ImageDraw.Draw(stripe_img)
    sw = 28 * S
    for sx in range(-bh, bw + bh, sw * 2):
        pts = [(sx, bh), (sx + sw, bh), (sx + sw + bh, 0), (sx + bh, 0)]
        sd.polygon(pts, fill=(214, 28, 38, 242))
    stripe_img = apply_rounded_mask(stripe_img, radius=22 * S)
    canvas.alpha_composite(stripe_img, (px, py))

    # Dark inner plaque holding icon + bold warning label
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((px, py, px + bw, py + bh), radius=22 * S, outline=(255, 76, 76, 255), width=6)
    ix0, iy0, ix1, iy1 = px + 34 * S, py + 18 * S, px + bw - 34 * S, py + bh - 18 * S
    d.rounded_rectangle((ix0, iy0, ix1, iy1), radius=14 * S, fill=(14, 10, 12, 244), outline=(255, 198, 56, 235), width=4)
    draw_warning_triangle(d, ix0 + 68 * S, py + bh / 2, 62 * S, (255, 204, 40, 255), (18, 10, 12, 255))
    draw_centered_text(d, (ix0 + (ix1 - ix0) * 0.60, py + bh / 2), "高能预警", load_font(FONT_HEITI, 56 * S), (255, 242, 200, 255))

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_45_高能预警红黑斜纹角标_680x220.png")


def build_ui_46_textfree_cta_icon_bar() -> None:
    """1080x260 strictly text-free universal Like/Collect/Share/Follow CTA icon bar."""
    w, h = 1080, 260
    S = 2
    W, H = w * S, h * S
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    px, py = 64 * S, 44 * S
    bw, bh = (w - 128) * S, (h - 88) * S

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((px, py + 16, px + bw, py + bh + 16), radius=bh // 2, fill=(0, 0, 0, 145))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    canvas.alpha_composite(shadow)

    body = make_gradient_rect(bw, bh, (18, 22, 34, 228), (30, 34, 52, 222), horizontal=True)
    body = apply_rounded_mask(body, radius=bh // 2)
    canvas.alpha_composite(body, (px, py))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((px, py, px + bw, py + bh), radius=bh // 2, outline=(255, 255, 255, 92), width=4)

    cy = py + bh / 2
    xs = [px + bw * f for f in (0.14, 0.38, 0.62, 0.86)]
    r_ring = 58 * S

    # Subtle dividers between the 4 icon medallions
    for f in (0.26, 0.50, 0.74):
        dx = px + bw * f
        d.line((dx, py + 44, dx, py + bh - 44), fill=(255, 255, 255, 52), width=3)

    # 1. Heart (Like) in coral-rose medallion
    d.ellipse((xs[0] - r_ring, cy - r_ring, xs[0] + r_ring, cy + r_ring), fill=(255, 68, 98, 46), outline=(255, 86, 114, 235), width=4)
    draw_heart(d, xs[0], cy + 2 * S, 36 * S, (255, 78, 106, 255))

    # 2. Star (Collect / Favorite) in warm-gold medallion
    d.ellipse((xs[1] - r_ring, cy - r_ring, xs[1] + r_ring, cy + r_ring), fill=(255, 202, 58, 44), outline=(255, 210, 76, 235), width=4)
    draw_star(d, xs[1], cy, 38 * S, 17 * S, (255, 208, 64, 255))

    # 3. Curved Share Arrow (Forward) in sky-cyan medallion
    d.ellipse((xs[2] - r_ring, cy - r_ring, xs[2] + r_ring, cy + r_ring), fill=(0, 214, 255, 42), outline=(64, 228, 255, 235), width=4)
    cx3 = xs[2]
    # Stylized bold forward share arrow polygon
    share_pts = [
        (cx3 - 30 * S, cy + 22 * S), (cx3 - 26 * S, cy - 6 * S),
        (cx3 + 2 * S, cy - 12 * S), (cx3 + 2 * S, cy - 30 * S),
        (cx3 + 34 * S, cy - 2 * S), (cx3 + 2 * S, cy + 26 * S),
        (cx3 + 2 * S, cy + 8 * S), (cx3 - 14 * S, cy + 10 * S),
    ]
    d.polygon(share_pts, fill=(84, 234, 255, 255))

    # 4. Plus-Follow Badge in vibrant orange-red filled circle
    draw_plus_badge(d, xs[3], cy, r_ring * 0.94, (255, 92, 68, 255), (255, 255, 255, 255))

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_46_无字一键三连引导图标条_1080x260.png")


def build_ui_47_ink_xuan_drybrush_frame() -> None:
    """1080x1920 vertical Chinese ink-wash dry-brush (水墨宣纸飞白) decorative frame (text-free)."""
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = np.random.default_rng(4703)

    # Soft warm Xuan-paper edge mist framing outer border (center stays 100% transparent!)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge_dist = np.minimum(np.minimum(xx / 130.0, (w - 1 - xx) / 130.0), np.minimum(yy / 150.0, (h - 1 - yy) / 150.0))
    paper_edge = np.clip(1.0 - edge_dist, 0.0, 1.0) ** 2.1
    paper_arr = np.zeros((h, w, 4), dtype=np.uint8)
    paper_arr[:, :, 0] = 240
    paper_arr[:, :, 1] = 232
    paper_arr[:, :, 2] = 214
    paper_arr[:, :, 3] = np.where(paper_edge > 0.03, np.clip(paper_edge * 165.0, 0, 165), 0).astype(np.uint8)
    img.alpha_composite(Image.fromarray(paper_arr, mode="RGBA"))

    # Organic dry-brush (飞白) multi-bristle sumi-e ink strokes along all 4 borders
    ink_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(ink_layer)

    def draw_drybrush_edge(x0: float, y0: float, x1: float, y1: float, n_bristles: int = 16) -> None:
        length = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        nx, ny = -uy, ux  # perpendicular normal
        steps = int(length / 18)
        for b in range(n_bristles):
            offset = (b - n_bristles * 0.5) * 2.4 + float(rng.uniform(-1.5, 1.5))
            pts = []
            for s in range(steps + 1):
                u = s / steps
                # Natural dry-brush streak breaks (飞白 gaps)
                if rng.random() < 0.14 and 0.12 < u < 0.88:
                    if len(pts) >= 2:
                        alp = int(rng.integers(140, 238))
                        idraw.line(pts, fill=(20, 22, 26, alp), width=int(rng.integers(2, 5)))
                    pts = []
                    continue
                wob = math.sin(u * math.pi * 6.0 + b) * 3.5 + float(rng.uniform(-1.8, 1.8))
                px = x0 + ux * (u * length) + nx * (offset + wob)
                py = y0 + uy * (u * length) + ny * (offset + wob)
                pts.append((px, py))
            if len(pts) >= 2:
                alp = int(rng.integers(155, 242))
                idraw.line(pts, fill=(18, 20, 24, alp), width=int(rng.integers(2, 5)))

    m = 54
    draw_drybrush_edge(m - 12, m, w - m + 12, m, 18)
    draw_drybrush_edge(m - 12, h - m, w - m + 12, h - m, 18)
    draw_drybrush_edge(m, m - 12, m, h - m + 12, 16)
    draw_drybrush_edge(w - m, m - 12, w - m, h - m + 12, 16)

    # Organic ink-wash corner splatter droplets
    for cx0, cy0 in [(m + 18, m + 18), (w - m - 18, m + 18), (m + 18, h - m - 18), (w - m - 18, h - m - 18)]:
        for _ in range(14):
            ang = float(rng.uniform(0, 2 * math.pi))
            dist = float(rng.uniform(10, 62))
            rad = float(rng.uniform(2.0, 8.5))
            sx, sy = cx0 + math.cos(ang) * dist, cy0 + math.sin(ang) * dist
            idraw.ellipse((sx - rad, sy - rad, sx + rad, sy + rad), fill=(22, 24, 28, int(rng.integers(110, 225))))

    img.alpha_composite(ink_layer)

    # Refined vermilion inner ruling hairline + minimalist blank geometric red seal square at bottom-right
    d = ImageDraw.Draw(img)
    cinnabar = (182, 46, 42, 210)
    d.rectangle((86, 86, w - 86, h - 86), outline=cinnabar, width=2)
    # Blank decorative red seal geometric emblem (strictly zero characters!)
    sx0, sy0 = w - 152, h - 152
    d.rounded_rectangle((sx0, sy0, sx0 + 44, sy0 + 44), radius=6, fill=(184, 42, 38, 232), outline=(242, 212, 168, 210), width=2)
    d.rectangle((sx0 + 10, sy0 + 10, sx0 + 34, sy0 + 34), outline=(248, 236, 216, 225), width=2)

    img.save(OVERLAY_DIR / "ui_47_水墨宣纸飞白装饰画框_1080x1920.png")


def build_ui_48_tech_targeting_viewfinder() -> None:
    """1920x1080 futuristic sci-fi four-corner targeting viewfinder HUD (strictly text-free RGBA)."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cyan = (0, 238, 255, 245)
    cyan_mid = (0, 214, 248, 145)
    amber = (255, 186, 56, 230)

    # Subtle cyan neon glow behind corner brackets & targeting arcs
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    m, L = 62, 138
    for sx, sy, dx, dy in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        gd.line([(sx, sy + dy * L), (sx, sy), (sx + dx * L, sy)], fill=(0, 234, 255, 195), width=14)
    cx, cy = w // 2, h // 2
    r_ret = 210
    for a0, a1 in [(-28, 28), (62, 118), (152, 208), (242, 298)]:
        gd.arc((cx - r_ret, cy - r_ret, cx + r_ret, cy + r_ret), start=a0, end=a1, fill=(0, 234, 255, 165), width=10)
    glow = glow.filter(ImageFilter.GaussianBlur(12))
    img.alpha_composite(glow)

    d = ImageDraw.Draw(img)
    # Crisp heavy four-corner targeting brackets + inner chamfered notches
    for sx, sy, dx, dy in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        d.line([(sx, sy + dy * L), (sx, sy), (sx + dx * L, sy)], fill=cyan, width=5)
        d.line([(sx + dx * 20, sy + dy * 72), (sx + dx * 20, sy + dy * 20), (sx + dx * 72, sy + dy * 20)], fill=cyan_mid, width=2)
        d.rectangle((min(sx, sx + dx * 12), min(sy, sy + dy * 12), max(sx, sx + dx * 12), max(sy, sy + dy * 12)), fill=amber)

    # Segmented concentric targeting reticle arcs framing center without blocking focal point
    for a0, a1 in [(-28, 28), (62, 118), (152, 208), (242, 298)]:
        d.arc((cx - r_ret, cy - r_ret, cx + r_ret, cy + r_ret), start=a0, end=a1, fill=cyan, width=3)
    r_in = 148
    for a0, a1 in [(18, 72), (108, 162), (198, 252), (288, 342)]:
        d.arc((cx - r_in, cy - r_in, cx + r_in, cy + r_in), start=a0, end=a1, fill=cyan_mid, width=2)

    # Directional target crosshair ticks around reticle perimeter (center 100% open)
    for ang_deg in (0, 90, 180, 270):
        ang = math.radians(ang_deg)
        d.line(
            (cx + math.cos(ang) * 165, cy + math.sin(ang) * 165, cx + math.cos(ang) * 238, cy + math.sin(ang) * 238),
            fill=amber,
            width=3,
        )

    # Left & Right vertical side rangefinder tick scales
    for sx_bar, dx_tick in [(104, 1), (w - 104, -1)]:
        d.line((sx_bar, 280, sx_bar, h - 280), fill=cyan_mid, width=2)
        for ty in range(290, h - 289, 26):
            tl = 22 if (ty - 290) % 104 == 0 else 10
            col = amber if ty in (550,) else (cyan if tl == 22 else cyan_mid)
            d.line((sx_bar, ty, sx_bar + dx_tick * tl, ty), fill=col, width=2)

    # Top & bottom calibrated azimuth ticks
    for sy_bar, dy_tick in [(72, 1), (h - 72, -1)]:
        for tx in range(520, w - 519, 32):
            tl = 16 if (tx - 520) % 160 == 0 else 8
            d.line((tx, sy_bar, tx, sy_bar + dy_tick * tl), fill=cyan if tl == 16 else cyan_mid, width=2)

    img.save(OVERLAY_DIR / "ui_48_科技感四角瞄准取景框_1920x1080.png")


def build_v5_overlays() -> None:
    OVERLAY_DIR.mkdir(parents=True, exist_ok=True)
    build_ui_35_douyin_top_title_frame()
    build_ui_36_wechat_chapter_progress()
    build_ui_37_countdown_energy_badge()
    build_ui_38_glass_quote_card()
    build_ui_39_timeline_progress_bar()
    build_ui_40_vintage_timecode_rec_frame()
    build_ui_41_highlighter_handdrawn_circle()
    build_ui_42_five_star_rating_bar()
    build_ui_43_dual_column_compare_9x16()
    build_ui_44_cinema_235_shimmer_letterbox()
    build_ui_45_hazard_corner_badge()
    build_ui_46_textfree_cta_icon_bar()
    build_ui_47_ink_xuan_drybrush_frame()
    build_ui_48_tech_targeting_viewfinder()
    print("[OK] Generated 14 new crisp RGBA PNG overlays (ui_35..ui_48).")


# ==================== SELF-VERIFICATION ====================


def verify_v5_outputs() -> None:
    errors: list[str] = []

    model_stems = [
        "model_23_全息科技地球仪_HoloGlobe",
        "model_24_国风青铜三足香炉_BronzeIncenseBurner",
        "model_25_古风喜庆红灯笼_PalaceLantern",
        "model_26_赛博全息环形传送门_CyberPortalRing",
        "model_27_电影场记打板_CinemaClapperboard",
        "model_28_极简大理石圆柱展台_MarbleCylinderPodium",
        "model_29_发光悬浮指引箭头_NeonGuideArrow",
        "model_30_多面体发光水晶簇_CrystalCluster",
        "model_31_复古胶片电影摄影机_VintageCinemaCamera",
        "model_32_鎏金几何奖杯底座_GoldenTrophyBase",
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
        ("ui_35_抖音带货干货顶部标题框_1080x1920.png", (1080, 1920)),
        ("ui_36_视频号章节进度条_1920x1080.png", (1920, 1080)),
        ("ui_37_倒计时高能角标框_640x240.png", (640, 240)),
        ("ui_38_金句引用玻璃态透明卡片_1080x640.png", (1080, 640)),
        ("ui_39_底部时间轴进度指示条_1920x180.png", (1920, 180)),
        ("ui_40_复古胶片时间码录制框_1920x1080.png", (1920, 1080)),
        ("ui_41_荧光笔手绘圆圈重点标注贴纸_900x420.png", (900, 420)),
        ("ui_42_五星好评评分透明条_960x240.png", (960, 240)),
        ("ui_43_双栏对比空数据框_1080x1920.png", (1080, 1920)),
        ("ui_44_电影235宽银幕遮幅微光边_1920x1080.png", (1920, 1080)),
        ("ui_45_高能预警红黑斜纹角标_680x220.png", (680, 220)),
        ("ui_46_无字一键三连引导图标条_1080x260.png", (1080, 260)),
        ("ui_47_水墨宣纸飞白装饰画框_1080x1920.png", (1080, 1920)),
        ("ui_48_科技感四角瞄准取景框_1920x1080.png", (1920, 1080)),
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
        raise RuntimeError("V5 Round 3 verification failed:\n  - " + "\n  - ".join(errors))
    print("[ALL V5 ROUND 3 3D MODELS (10) + OVERLAYS (14) SELF-VERIFIED OK]")


def main() -> None:
    build_v5_3d_models()
    build_v5_overlays()
    verify_v5_outputs()


if __name__ == "__main__":
    main()
