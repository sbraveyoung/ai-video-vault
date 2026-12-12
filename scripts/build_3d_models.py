#!/usr/bin/env python3
"""Programmatically build 5 spec-compliant glTF 2.0 (.glb) + Wavefront (.obj/.mtl) 3D models + rendered PNG previews."""

from __future__ import annotations

import json
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
MODEL_DIR = ROOT / "05_3d_models_3D模型"


class MeshBuilder:
    """Collects triangulated geometry with per-vertex flat/smooth normals and RGB vertex colors."""

    def __init__(self) -> None:
        self.positions: list[np.ndarray] = []
        self.normals: list[np.ndarray] = []
        self.colors: list[np.ndarray] = []
        self.indices: list[np.ndarray] = []
        self._vcount = 0

    def add_mesh(
        self,
        verts: np.ndarray,
        tris: np.ndarray,
        color: tuple[float, float, float],
        smooth: bool = False,
    ) -> None:
        verts = np.asarray(verts, dtype=np.float32)
        tris = np.asarray(tris, dtype=np.uint32)
        col = np.asarray(color, dtype=np.float32)

        if smooth:
            vnorms = np.zeros_like(verts)
            v0 = verts[tris[:, 0]]
            v1 = verts[tris[:, 1]]
            v2 = verts[tris[:, 2]]
            fn = np.cross(v1 - v0, v2 - v0)
            for k in range(3):
                np.add.at(vnorms, tris[:, k], fn)
            lens = np.linalg.norm(vnorms, axis=1, keepdims=True)
            vnorms = np.where(lens > 1e-8, vnorms / np.maximum(lens, 1e-8), np.array([[0, 1, 0]], dtype=np.float32))
            cols = np.repeat(col[None, :], len(verts), axis=0)
            self.positions.append(verts)
            self.normals.append(vnorms.astype(np.float32))
            self.colors.append(cols)
            self.indices.append(tris.ravel() + self._vcount)
            self._vcount += len(verts)
        else:
            # Flat-shaded faceted triangles for crisp edges (gems, trophies, clapperboard)
            v0 = verts[tris[:, 0]]
            v1 = verts[tris[:, 1]]
            v2 = verts[tris[:, 2]]
            fn = np.cross(v1 - v0, v2 - v0)
            lens = np.linalg.norm(fn, axis=1, keepdims=True)
            fn = np.where(lens > 1e-8, fn / np.maximum(lens, 1e-8), np.array([[0, 1, 0]], dtype=np.float32))
            flat_v = np.empty((len(tris) * 3, 3), dtype=np.float32)
            flat_v[0::3] = v0
            flat_v[1::3] = v1
            flat_v[2::3] = v2
            flat_n = np.repeat(fn.astype(np.float32), 3, axis=0)
            flat_c = np.repeat(col[None, :], len(flat_v), axis=0)
            flat_i = np.arange(len(flat_v), dtype=np.uint32) + self._vcount
            self.positions.append(flat_v)
            self.normals.append(flat_n)
            self.colors.append(flat_c)
            self.indices.append(flat_i)
            self._vcount += len(flat_v)

    def add_box(
        self,
        center: tuple[float, float, float],
        size: tuple[float, float, float],
        color: tuple[float, float, float],
        rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ) -> None:
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        v = np.array(
            [
                [-hx, -hy, -hz],
                [hx, -hy, -hz],
                [hx, hy, -hz],
                [-hx, hy, -hz],
                [-hx, -hy, hz],
                [hx, -hy, hz],
                [hx, hy, hz],
                [-hx, hy, hz],
            ],
            dtype=np.float32,
        )
        t = np.array(
            [
                [0, 2, 1], [0, 3, 2],  # -Z
                [4, 5, 6], [4, 6, 7],  # +Z
                [0, 1, 5], [0, 5, 4],  # -Y
                [3, 7, 6], [3, 6, 2],  # +Y
                [0, 4, 7], [0, 7, 3],  # -X
                [1, 2, 6], [1, 6, 5],  # +X
            ],
            dtype=np.uint32,
        )
        v = transform_points(v, rot_xyz, center)
        self.add_mesh(v, t, color, smooth=False)

    def add_cylinder(
        self,
        center: tuple[float, float, float],
        r_bottom: float,
        r_top: float,
        height: float,
        color: tuple[float, float, float],
        segs: int = 36,
        rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
        smooth: bool = True,
    ) -> None:
        ang = np.linspace(0, 2 * math.pi, segs, endpoint=False)
        ca, sa = np.cos(ang), np.sin(ang)
        hy = height / 2.0
        bot_ring = np.stack([r_bottom * ca, np.full(segs, -hy), r_bottom * sa], axis=-1)
        top_ring = np.stack([r_top * ca, np.full(segs, hy), r_top * sa], axis=-1)
        bot_c = np.array([[0.0, -hy, 0.0]])
        top_c = np.array([[0.0, hy, 0.0]])
        verts = np.vstack([bot_ring, top_ring, bot_c, top_c]).astype(np.float32)

        tris = []
        bi = 2 * segs
        ti = 2 * segs + 1
        for k in range(segs):
            kn = (k + 1) % segs
            # Side quad (outward CCW)
            tris.append([k, k + segs, kn + segs])
            tris.append([k, kn + segs, kn])
            # Bottom cap
            tris.append([bi, k, kn])
            # Top cap
            tris.append([ti, kn + segs, k + segs])
        v = transform_points(verts, rot_xyz, center)
        self.add_mesh(v, np.array(tris, dtype=np.uint32), color, smooth=smooth)

    def add_torus(
        self,
        center: tuple[float, float, float],
        major_r: float,
        minor_r: float,
        color: tuple[float, float, float],
        u_segs: int = 44,
        v_segs: int = 16,
        rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ) -> None:
        verts = []
        for i in range(u_segs):
            u = 2 * math.pi * i / u_segs
            cu, su = math.cos(u), math.sin(u)
            for j in range(v_segs):
                v = 2 * math.pi * j / v_segs
                cv, sv = math.cos(v), math.sin(v)
                r = major_r + minor_r * cv
                verts.append([r * cu, minor_r * sv, r * su])
        tris = []
        for i in range(u_segs):
            inxt = (i + 1) % u_segs
            for j in range(v_segs):
                jnxt = (j + 1) % v_segs
                a = i * v_segs + j
                b = inxt * v_segs + j
                c = inxt * v_segs + jnxt
                d = i * v_segs + jnxt
                tris.append([a, b, c])
                tris.append([a, c, d])
        pts = transform_points(np.array(verts, dtype=np.float32), rot_xyz, center)
        self.add_mesh(pts, np.array(tris, dtype=np.uint32), color, smooth=True)

    def add_crystal_prism(
        self,
        center: tuple[float, float, float],
        radius: float,
        body_h: float,
        tip_h: float,
        color: tuple[float, float, float],
        sides: int = 6,
        rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ) -> None:
        ang = np.linspace(0, 2 * math.pi, sides, endpoint=False)
        bot = np.stack([radius * 0.85 * np.cos(ang), np.full(sides, -body_h / 2), radius * 0.85 * np.sin(ang)], axis=-1)
        top = np.stack([radius * np.cos(ang), np.full(sides, body_h / 2), radius * np.sin(ang)], axis=-1)
        apex_top = np.array([[0.0, body_h / 2 + tip_h, 0.0]])
        apex_bot = np.array([[0.0, -body_h / 2 - tip_h * 0.65, 0.0]])
        verts = np.vstack([bot, top, apex_top, apex_bot]).astype(np.float32)
        tris = []
        it, ib = 2 * sides, 2 * sides + 1
        for k in range(sides):
            kn = (k + 1) % sides
            tris.append([k, k + sides, kn + sides])
            tris.append([k, kn + sides, kn])
            tris.append([it, kn + sides, k + sides])
            tris.append([ib, k, kn])
        pts = transform_points(verts, rot_xyz, center)
        self.add_mesh(pts, np.array(tris, dtype=np.uint32), color, smooth=False)

    def add_extruded_polygon(
        self,
        poly_2d: list[tuple[float, float]],
        depth: float,
        color: tuple[float, float, float],
        center: tuple[float, float, float] = (0.0, 0.0, 0.0),
        rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ) -> None:
        n = len(poly_2d)
        hz = depth / 2.0
        cx = sum(p[0] for p in poly_2d) / n
        cy = sum(p[1] for p in poly_2d) / n
        front = np.array([[x, y, hz] for x, y in poly_2d], dtype=np.float32)
        back = np.array([[x, y, -hz] for x, y in poly_2d], dtype=np.float32)
        cf = np.array([[cx, cy, hz]], dtype=np.float32)
        cb = np.array([[cx, cy, -hz]], dtype=np.float32)
        verts = np.vstack([front, back, cf, cb])
        tris = []
        icf, icb = 2 * n, 2 * n + 1
        for k in range(n):
            kn = (k + 1) % n
            tris.append([icf, k, kn])
            tris.append([icb, kn + n, k + n])
            tris.append([k, k + n, kn + n])
            tris.append([k, kn + n, kn])
        pts = transform_points(verts, rot_xyz, center)
        self.add_mesh(pts, np.array(tris, dtype=np.uint32), color, smooth=False)

    def build(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        pos = np.vstack(self.positions).astype(np.float32)
        nrm = np.vstack(self.normals).astype(np.float32)
        col = np.vstack(self.colors).astype(np.float32)
        idx = np.concatenate(self.indices).astype(np.uint32)
        return pos, nrm, col, idx


def rot_matrix(rx: float, ry: float, rz: float) -> np.ndarray:
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    mx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], dtype=np.float32)
    my = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float32)
    mz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], dtype=np.float32)
    return mz @ my @ mx


def transform_points(pts: np.ndarray, rot_xyz: tuple[float, float, float], offset: tuple[float, float, float]) -> np.ndarray:
    m = rot_matrix(*rot_xyz)
    return (pts @ m.T) + np.array(offset, dtype=np.float32)


def export_glb(
    path: Path,
    pos: np.ndarray,
    nrm: np.ndarray,
    col: np.ndarray,
    idx: np.ndarray,
    metallic: float = 0.45,
    roughness: float = 0.35,
    name: str = "AssetMesh",
) -> None:
    """Write strictly spec-compliant binary glTF 2.0 (.glb)."""
    pos_b = pos.astype("<f4").tobytes()
    nrm_b = nrm.astype("<f4").tobytes()
    col_b = col.astype("<f4").tobytes()
    idx_b = idx.astype("<u4").tobytes()

    def pad4(b: bytes, pad_byte: bytes = b"\x00") -> bytes:
        rem = len(b) % 4
        return b if rem == 0 else b + pad_byte * (4 - rem)

    off0 = 0
    off1 = off0 + len(pos_b)
    off2 = off1 + len(nrm_b)
    off3 = off2 + len(col_b)
    bin_blob = pad4(pos_b + nrm_b + col_b + idx_b, b"\x00")

    pos_min = [float(x) for x in pos.min(axis=0)]
    pos_max = [float(x) for x in pos.max(axis=0)]

    gltf = {
        "asset": {"version": "2.0", "generator": "AI-Video-Asset-Kit-Builder/1.0"},
        "scene": 0,
        "scenes": [{"name": name, "nodes": [0]}],
        "nodes": [{"name": name, "mesh": 0}],
        "materials": [
            {
                "name": f"{name}_PBR",
                "pbrMetallicRoughness": {
                    "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
                    "metallicFactor": float(metallic),
                    "roughnessFactor": float(roughness),
                },
                "doubleSided": True,
            }
        ],
        "meshes": [
            {
                "name": name,
                "primitives": [
                    {
                        "attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2},
                        "indices": 3,
                        "material": 0,
                        "mode": 4,
                    }
                ],
            }
        ],
        "buffers": [{"byteLength": len(bin_blob)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": off0, "byteLength": len(pos_b), "target": 34962},
            {"buffer": 0, "byteOffset": off1, "byteLength": len(nrm_b), "target": 34962},
            {"buffer": 0, "byteOffset": off2, "byteLength": len(col_b), "target": 34962},
            {"buffer": 0, "byteOffset": off3, "byteLength": len(idx_b), "target": 34963},
        ],
        "accessors": [
            {
                "bufferView": 0,
                "componentType": 5126,
                "count": int(len(pos)),
                "type": "VEC3",
                "min": pos_min,
                "max": pos_max,
            },
            {"bufferView": 1, "componentType": 5126, "count": int(len(nrm)), "type": "VEC3"},
            {"bufferView": 2, "componentType": 5126, "count": int(len(col)), "type": "VEC3"},
            {"bufferView": 3, "componentType": 5125, "count": int(len(idx)), "type": "SCALAR"},
        ],
    }

    json_bytes = pad4(json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode("utf-8"), b" ")
    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    chunk0 = struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    chunk1 = struct.pack("<II", len(bin_blob), 0x004E4942) + bin_blob
    path.write_bytes(header + chunk0 + chunk1)


def export_obj_mtl(
    obj_path: Path,
    mtl_path: Path,
    pos: np.ndarray,
    nrm: np.ndarray,
    col: np.ndarray,
    idx: np.ndarray,
    name: str,
) -> None:
    mtl_text = (
        f"newmtl {name}_mat\n"
        "Ka 0.15 0.15 0.15\n"
        "Kd 0.88 0.85 0.80\n"
        "Ks 0.55 0.55 0.55\n"
        "Ns 64.0\n"
        "d 1.0\n"
    )
    mtl_path.write_text(mtl_text, encoding="utf-8")

    lines = [f"# {name} - AI Video Asset Kit", f"mtllib {mtl_path.name}", f"o {name}", f"usemtl {name}_mat"]
    for p, c in zip(pos, col):
        lines.append(f"v {p[0]:.5f} {p[1]:.5f} {p[2]:.5f} {c[0]:.4f} {c[1]:.4f} {c[2]:.4f}")
    for n in nrm:
        lines.append(f"vn {n[0]:.5f} {n[1]:.5f} {n[2]:.5f}")
    tris = idx.reshape(-1, 3) + 1
    for t in tris:
        lines.append(f"f {t[0]}//{t[0]} {t[1]}//{t[1]} {t[2]}//{t[2]}")
    obj_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def render_preview_png(
    path: Path,
    pos: np.ndarray,
    nrm: np.ndarray,
    col: np.ndarray,
    idx: np.ndarray,
    bg_top: tuple[int, int, int] = (14, 18, 30),
    bg_bot: tuple[int, int, int] = (28, 34, 52),
    cam_rot: tuple[float, float, float] = (-0.28, 0.52, 0.0),
) -> None:
    """Painter's algorithm lit perspective render (800x800 PNG) for crisp local thumbnails."""
    size = 800
    # Smooth studio gradient background
    t = np.linspace(0.0, 1.0, size, dtype=np.float32)[:, None, None]
    bg = (
        np.array(bg_top, dtype=np.float32)[None, None, :] * (1 - t)
        + np.array(bg_bot, dtype=np.float32)[None, None, :] * t
    )
    bg = np.repeat(bg, size, axis=1).astype(np.uint8)
    img = Image.fromarray(bg, mode="RGB")
    d = ImageDraw.Draw(img)

    # Subtle floor studio glow ellipse
    d.ellipse((150, 560, 650, 720), fill=(bg_bot[0] + 14, bg_bot[1] + 18, bg_bot[2] + 24))

    # Normalize & center mesh
    c_mid = (pos.min(axis=0) + pos.max(axis=0)) * 0.5
    span = float(np.max(pos.max(axis=0) - pos.min(axis=0)))
    scale = 2.05 / max(span, 1e-5)
    p = (pos - c_mid) * scale
    rmat = rot_matrix(*cam_rot)
    pr = p @ rmat.T
    nr = nrm @ rmat.T

    # Perspective projection
    cam_z = 4.2
    fov = 620.0
    z_depth = cam_z - pr[:, 2]
    px = size * 0.5 + pr[:, 0] * fov / np.maximum(z_depth, 0.5)
    py = size * 0.5 - pr[:, 1] * fov / np.maximum(z_depth, 0.5)

    tris = idx.reshape(-1, 3)
    tri_z = pr[tris, 2].mean(axis=1)
    order = np.argsort(tri_z)  # back-to-front

    light1 = np.array([0.55, 0.72, 0.42], dtype=np.float32)
    light1 /= np.linalg.norm(light1)
    light2 = np.array([-0.65, 0.25, 0.71], dtype=np.float32)
    light2 /= np.linalg.norm(light2)
    view = np.array([0.0, 0.0, 1.0], dtype=np.float32)

    for ti in order:
        i0, i1, i2 = tris[ti]
        fn = (nr[i0] + nr[i1] + nr[i2]) / 3.0
        nlen = float(np.linalg.norm(fn))
        if nlen > 1e-6:
            fn /= nlen
        # Back-face soft skip via screen-space signed area
        x0, y0 = float(px[i0]), float(py[i0])
        x1, y1 = float(px[i1]), float(py[i1])
        x2, y2 = float(px[i2]), float(py[i2])
        # Lighting (key + rim + specular highlight)
        nd = abs(float(np.dot(fn, light1)))
        nd2 = max(0.0, float(np.dot(fn, light2)))
        half_v = light1 + view
        half_v /= np.linalg.norm(half_v)
        spec = (max(0.0, abs(float(np.dot(fn, half_v)))) ** 18) * 0.38
        base = (col[i0] + col[i1] + col[i2]) / 3.0
        lit = base * (0.24 + 0.68 * nd + 0.22 * nd2) + np.array([1.0, 0.96, 0.90]) * spec
        rgb = tuple(int(np.clip(v * 255, 0, 255)) for v in lit)
        d.polygon([(x0, y0), (x1, y1), (x2, y2)], fill=rgb)

    img.save(path, format="PNG")


# ==================== 5 CREATOR 3D MODELS ====================


def build_model_01_play_trophy() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    # Stepped obsidian base
    mb.add_box((0.0, -0.82, 0.0), (1.35, 0.18, 0.62), (0.12, 0.14, 0.19))
    mb.add_box((0.0, -0.68, 0.0), (1.10, 0.12, 0.48), (0.88, 0.68, 0.24))
    # Rounded shield plaque (octagonal chamfered silhouette)
    shield = [
        (-0.88, -0.45), (-0.70, -0.62), (0.70, -0.62), (0.88, -0.45),
        (0.88, 0.45), (0.70, 0.62), (-0.70, 0.62), (-0.88, 0.45),
    ]
    mb.add_extruded_polygon(shield, depth=0.18, color=(0.94, 0.74, 0.28), center=(0.0, 0.08, 0.0))
    # Inner ruby red inset plate
    inner = [(x * 0.84, y * 0.80) for x, y in shield]
    mb.add_extruded_polygon(inner, depth=0.21, color=(0.78, 0.12, 0.20), center=(0.0, 0.08, 0.0))
    # Raised metallic white play triangle
    tri = [(-0.22, -0.26), (0.34, 0.0), (-0.22, 0.26)]
    mb.add_extruded_polygon(tri, depth=0.28, color=(0.98, 0.97, 0.94), center=(0.02, 0.08, 0.02))
    return mb, 0.72, 0.24, (-0.18, 0.46, 0.0)


def build_model_02_xianxia_crystal() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    # Central luminous jade-cyan crystal spire
    mb.add_crystal_prism((0.0, 0.0, 0.0), radius=0.34, body_h=1.15, tip_h=0.58, color=(0.18, 0.88, 0.78), sides=6)
    # Four angled satellite crystal shards
    shards = [
        ((0.42, -0.22, 0.16), 0.16, 0.55, 0.28, (0.25, 0.15, -0.35), (0.28, 0.95, 0.85)),
        ((-0.40, -0.18, 0.22), 0.15, 0.52, 0.26, (0.20, -0.2, 0.38), (0.14, 0.78, 0.72)),
        ((0.18, -0.28, -0.40), 0.14, 0.46, 0.24, (-0.34, 0.4, -0.18), (0.22, 0.90, 0.82)),
        ((-0.26, -0.30, -0.32), 0.13, 0.44, 0.22, (-0.30, -0.3, 0.28), (0.32, 0.96, 0.88)),
    ]
    for pos, rad, bh, th, rot, col in shards:
        mb.add_crystal_prism(pos, radius=rad, body_h=bh, tip_h=th, color=col, sides=6, rot_xyz=rot)
    # Dual floating golden Xianxia halo rings
    mb.add_torus((0.0, 0.05, 0.0), major_r=0.88, minor_r=0.032, color=(0.95, 0.78, 0.30), rot_xyz=(0.55, 0.2, 0.35))
    mb.add_torus((0.0, -0.05, 0.0), major_r=0.72, minor_r=0.024, color=(0.98, 0.86, 0.48), rot_xyz=(-0.62, 0.4, -0.25))
    return mb, 0.55, 0.18, (-0.24, 0.55, 0.0)


def build_model_03_cyber_core() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    # Glowing cyan octahedron energy core
    mb.add_crystal_prism((0.0, 0.0, 0.0), radius=0.45, body_h=0.04, tip_h=0.52, color=(0.06, 0.92, 1.0), sides=4)
    # Outer dark titanium cube frame struts
    s = 0.76
    t = 0.09
    c_dark = (0.18, 0.22, 0.30)
    for y in (-s, s):
        for z in (-s, s):
            mb.add_box((0.0, y, z), (2 * s + t, t, t), c_dark)
    for x in (-s, s):
        for z in (-s, s):
            mb.add_box((x, 0.0, z), (t, 2 * s + t, t), c_dark)
    for x in (-s, s):
        for y in (-s, s):
            mb.add_box((x, y, 0.0), (t, t, 2 * s + t), c_dark)
    # Corner neon magenta accents
    for x in (-s, s):
        for y in (-s, s):
            for z in (-s, s):
                mb.add_box((x, y, z), (0.18, 0.18, 0.18), (0.95, 0.18, 0.68))
    # Orthogonal gyro rings
    mb.add_torus((0.0, 0.0, 0.0), major_r=0.64, minor_r=0.035, color=(0.10, 0.86, 0.98), rot_xyz=(0.0, 0.0, 0.0))
    mb.add_torus((0.0, 0.0, 0.0), major_r=0.64, minor_r=0.035, color=(0.82, 0.26, 0.96), rot_xyz=(math.pi / 2, 0.0, 0.0))
    return mb, 0.78, 0.22, (-0.32, 0.64, 0.0)


def build_model_04_product_podium() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    cream = (0.92, 0.89, 0.84)
    sand = (0.85, 0.80, 0.73)
    gold = (0.90, 0.74, 0.38)
    # Two-tier travertine cylindrical podium
    mb.add_cylinder((0.0, -0.52, 0.0), 1.15, 1.15, 0.24, sand, segs=48)
    mb.add_cylinder((0.0, -0.22, 0.0), 0.76, 0.76, 0.38, cream, segs=48)
    # Gold inlay ring around top rim
    mb.add_torus((0.0, -0.04, 0.0), major_r=0.76, minor_r=0.024, color=gold, u_segs=48, v_segs=12)
    # Minimalist rear architectural arch backdrop
    mb.add_box((-0.78, 0.28, -0.68), (0.24, 1.38, 0.18), cream)
    mb.add_box((0.78, 0.28, -0.68), (0.24, 1.38, 0.18), cream)
    # Semicircular arch segments at top
    arch_segs = 14
    for k in range(arch_segs):
        a = math.pi * (k + 0.5) / arch_segs
        ax = 0.78 * math.cos(a)
        ay = 0.95 + 0.78 * math.sin(a)
        mb.add_box((ax, ay, -0.68), (0.24, 0.22, 0.18), cream, rot_xyz=(0.0, 0.0, a - math.pi / 2))
    # Subtle side decorative sphere
    mb.add_cylinder((0.92, -0.26, 0.36), 0.20, 0.20, 0.28, sand, segs=32)
    return mb, 0.18, 0.62, (-0.25, 0.42, 0.0)


def build_model_05_clapperboard() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    slate_dark = (0.13, 0.14, 0.17)
    white = (0.95, 0.95, 0.96)
    gold = (0.92, 0.72, 0.26)
    # Main slate board
    mb.add_box((0.0, -0.16, 0.0), (1.68, 1.12, 0.10), slate_dark)
    # Crisp white horizontal field divider bars on front
    for y_bar in (0.14, -0.14, -0.42):
        mb.add_box((0.0, y_bar, 0.056), (1.50, 0.032, 0.014), white)
    mb.add_box((-0.26, 0.0, 0.056), (0.03, 0.28, 0.014), white)
    mb.add_box((0.26, 0.0, 0.056), (0.03, 0.28, 0.014), white)
    # Lower fixed striped clapper bar
    for k in range(6):
        x = -0.70 + k * 0.28
        col = white if k % 2 == 0 else (0.08, 0.08, 0.10)
        mb.add_box((x, 0.48, 0.0), (0.26, 0.16, 0.115), col)
    # Upper hinged open clapper arm tilted 16 deg
    hinge_x, hinge_y = -0.84, 0.58
    ang = 0.28
    for k in range(6):
        local_x = 0.14 + k * 0.28
        local_y = 0.11
        wx = hinge_x + local_x * math.cos(ang) - local_y * math.sin(ang)
        wy = hinge_y + local_x * math.sin(ang) + local_y * math.cos(ang)
        col = (0.08, 0.08, 0.10) if k % 2 == 0 else white
        mb.add_box((wx, wy, 0.0), (0.26, 0.16, 0.115), col, rot_xyz=(0.0, 0.0, ang))
    # Metallic hinge bracket & bolts
    mb.add_box((-0.80, 0.56, 0.0), (0.18, 0.24, 0.14), gold)
    return mb, 0.30, 0.45, (-0.16, 0.44, 0.0)


def main() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("model_01_短视频黄金播放奖牌盾_PlayButtonTrophy", build_model_01_play_trophy),
        ("model_02_古风仙侠灵石法宝水晶_XianxiaCrystalRelic", build_model_02_xianxia_crystal),
        ("model_03_赛博全息能量核心魔方_CyberEnergyCore", build_model_03_cyber_core),
        ("model_04_电商极简多阶产品展台_ProductPodiumStage", build_model_04_product_podium),
        ("model_05_短剧复古场记板道具_CinemaClapperboard", build_model_05_clapperboard),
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


if __name__ == "__main__":
    main()
