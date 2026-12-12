#!/usr/bin/env python3
"""Blender `bpy` procedural 3D commercial product stage generator: builds customizable
podium geometries (cylinder / stepped / prism / arch), PBR materials, studio 3-point
area lighting, and a 360-degree animated turntable camera rig.

Run inside Blender:
    blender --background --python blender_procedural_stage_generator.py -- \
        --style stepped --palette obsidian_gold --export-glb /tmp/stage.glb --save-blend /tmp/stage.blend

Or inspect / dry-run outside Blender with regular Python:
    python blender_procedural_stage_generator.py --style stepped --dry-run-json /tmp/stage_spec.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

PALETTES = {
    "obsidian_gold": {"base": (0.04, 0.045, 0.06, 1.0), "accent": (0.86, 0.68, 0.28, 1.0), "key_rgb": (1.0, 0.94, 0.84), "rim_rgb": (0.45, 0.72, 1.0), "metallic": 0.85, "roughness": 0.22},
    "white_jade": {"base": (0.91, 0.92, 0.90, 1.0), "accent": (0.76, 0.66, 0.44, 1.0), "key_rgb": (1.0, 0.97, 0.92), "rim_rgb": (0.78, 0.90, 1.0), "metallic": 0.15, "roughness": 0.18},
    "cyber_neon": {"base": (0.05, 0.06, 0.11, 1.0), "accent": (0.12, 0.88, 0.98, 1.0), "key_rgb": (0.68, 0.92, 1.0), "rim_rgb": (0.92, 0.24, 0.88), "metallic": 0.78, "roughness": 0.16},
    "terracotta_warm": {"base": (0.58, 0.34, 0.24, 1.0), "accent": (0.92, 0.78, 0.56, 1.0), "key_rgb": (1.0, 0.89, 0.76), "rim_rgb": (0.98, 0.66, 0.40), "metallic": 0.10, "roughness": 0.48},
}


def build_stage_spec(args: argparse.Namespace) -> dict:
    pal = PALETTES[args.palette]
    return {
        "style": args.style,
        "palette": args.palette,
        "colors": pal,
        "podium_radius": args.radius,
        "podium_height": args.height,
        "camera_distance": args.cam_dist,
        "camera_elevation": args.cam_elev,
        "turntable_frames": args.frames,
        "fps": args.fps,
        "lights": [
            {"name": "KeyLight", "type": "AREA", "energy": 650, "size": 3.2, "location": [4.2, -3.6, 5.2], "color": pal["key_rgb"]},
            {"name": "FillLight", "type": "AREA", "energy": 220, "size": 4.5, "location": [-4.8, -2.5, 3.0], "color": [0.85, 0.92, 1.0]},
            {"name": "RimLight", "type": "AREA", "energy": 520, "size": 2.4, "location": [0.2, 4.6, 4.2], "color": pal["rim_rgb"]},
        ],
    }


def run_in_blender(args: argparse.Namespace, spec: dict) -> None:
    import bpy  # type: ignore

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES" if args.engine == "cycles" else "BLENDER_EEVEE_NEXT"
    scene.render.fps = args.fps
    scene.frame_start = 1
    scene.frame_end = args.frames
    scene.render.resolution_x = 1080 if args.aspect == "9:16" else 1920
    scene.render.resolution_y = 1920 if args.aspect == "9:16" else 1080

    def make_pbr(name: str, rgba: tuple[float, ...], metallic: float, roughness: float):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        return mat

    pal = spec["colors"]
    mat_base = make_pbr("StageBase", tuple(pal["base"]), pal["metallic"], pal["roughness"])
    mat_accent = make_pbr("StageAccent", tuple(pal["accent"]), 0.92, 0.14)

    # Studio backdrop floor
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=12.0, depth=0.1, location=(0, 0, -0.05))
    bpy.context.active_object.data.materials.append(mat_base)

    # Customizable podium geometry
    r, h = args.radius, args.height
    if args.style == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=r, depth=h, location=(0, 0, h / 2))
        bpy.context.active_object.data.materials.append(mat_base)
        bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.01, minor_radius=0.025, location=(0, 0, h * 0.94))
        bpy.context.active_object.data.materials.append(mat_accent)
    elif args.style == "stepped":
        for tier, (rf, hf, z0) in enumerate(((1.45, 0.35, 0.0), (1.18, 0.35, 0.35), (0.92, 0.30, 0.70))):
            bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=r * rf, depth=h * hf, location=(0, 0, h * (z0 + hf / 2)))
            bpy.context.active_object.data.materials.append(mat_base if tier % 2 == 0 else mat_accent)
    elif args.style == "prism":
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=r * 1.08, depth=h, location=(0, 0, h / 2))
        bpy.context.active_object.data.materials.append(mat_base)
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=r * 1.12, depth=h * 0.08, location=(0, 0, h * 0.96))
        bpy.context.active_object.data.materials.append(mat_accent)
    else:  # arch
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=h, location=(0, 0, h / 2))
        bpy.context.active_object.data.materials.append(mat_base)
        bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.85, minor_radius=0.14, location=(0, r * 1.4, h + r * 0.6), rotation=(math.radians(90), 0, 0))
        bpy.context.active_object.data.materials.append(mat_accent)

    # 3-Point studio lighting
    for lcfg in spec["lights"]:
        ldata = bpy.data.lights.new(name=lcfg["name"], type=lcfg["type"])
        ldata.energy = lcfg["energy"]
        ldata.size = lcfg["size"]
        ldata.color = tuple(lcfg["color"])
        lobj = bpy.data.objects.new(name=lcfg["name"], object_data=ldata)
        bpy.context.collection.objects.link(lobj)
        lobj.location = tuple(lcfg["location"])
        direction = (-lcfg["location"][0], -lcfg["location"][1], h - lcfg["location"][2])
        lobj.rotation_euler = bpy.mathutils.Vector(direction).to_track_quat("-Z", "Y").to_euler() if hasattr(bpy, "mathutils") else (0.7, 0.0, 0.5)

    # 360-degree camera turntable rig
    pivot = bpy.data.objects.new("TurntablePivot", None)
    bpy.context.collection.objects.link(pivot)
    pivot.location = (0, 0, h * 0.9)

    cam_data = bpy.data.cameras.new("StudioCam")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("StudioCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.parent = pivot
    cam_obj.location = (0, -args.cam_dist, args.cam_elev)
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = pivot
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    scene.camera = cam_obj

    pivot.rotation_euler = (0, 0, 0)
    pivot.keyframe_insert(data_path="rotation_euler", frame=1)
    pivot.rotation_euler = (0, 0, math.tau)
    pivot.keyframe_insert(data_path="rotation_euler", frame=args.frames + 1)

    if args.save_blend:
        args.save_blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.save_blend.resolve()))
        print(f"[OK] Saved .blend -> {args.save_blend}")
    if args.export_glb:
        args.export_glb.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(args.export_glb.resolve()), export_format="GLB")
        print(f"[OK] Exported .glb -> {args.export_glb}")


def parse_args(argv: list[str]) -> argparse.Namespace:
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    ap = argparse.ArgumentParser(description="Generate procedural 3D studio product stages & 360-deg camera rigs in Blender.")
    ap.add_argument("--style", choices=("cylinder", "stepped", "prism", "arch"), default="stepped", help="Podium geometry style")
    ap.add_argument("--palette", choices=tuple(PALETTES.keys()), default="obsidian_gold", help="Material & 3-point lighting palette")
    ap.add_argument("--aspect", choices=("9:16", "16:9"), default="9:16", help="Render camera aspect ratio")
    ap.add_argument("--radius", type=float, default=1.2, help="Base podium radius in meters (default 1.2)")
    ap.add_argument("--height", type=float, default=0.75, help="Podium height in meters (default 0.75)")
    ap.add_argument("--cam-dist", type=float, default=4.8, help="Turntable camera orbit radius (default 4.8)")
    ap.add_argument("--cam-elev", type=float, default=1.55, help="Camera elevation offset (default 1.55)")
    ap.add_argument("--frames", type=int, default=120, help="360-degree turntable frame count (default 120)")
    ap.add_argument("--fps", type=int, default=30, help="Animation FPS (default 30)")
    ap.add_argument("--engine", choices=("eevee", "cycles"), default="eevee", help="Blender render engine")
    ap.add_argument("--save-blend", type=Path, default=None, help="Output .blend path (when run inside Blender)")
    ap.add_argument("--export-glb", type=Path, default=None, help="Output .glb path (when run inside Blender)")
    ap.add_argument("--dry-run-json", type=Path, default=None, help="Write scene rig specification JSON (works without Blender)")
    return ap.parse_args(argv)


def main() -> int:
    args = parse_args(sys.argv[1:])
    spec = build_stage_spec(args)
    if args.dry_run_json:
        args.dry_run_json.parent.mkdir(parents=True, exist_ok=True)
        args.dry_run_json.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[OK] Wrote procedural stage rig spec -> {args.dry_run_json}")
        return 0
    try:
        import bpy  # noqa: F401
    except ImportError:
        print("[INFO] `bpy` not available in standalone Python. Run inside Blender (`blender --background --python ... -- ...`) or pass `--dry-run-json <file>`.", file=sys.stderr)
        return 2
    run_in_blender(args, spec)
    return 0


if __name__ == "__main__":
    sys.exit(main())
