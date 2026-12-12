#!/usr/bin/env python3
"""Build 8 Final Universal 3D Props (model_73..model_80 -> Milestone 80 total glTF 2.0 3D models)
in 05_3d_models_3D模型/ with valid .glb + .obj + .mtl + 1024x1024 _preview.png.
Never touches model_01..72. Strictly ZERO humans, faces, or animals.
"""

from __future__ import annotations

import concurrent.futures
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_3d_models import export_glb, export_obj_mtl
from build_v5_3d_and_overlays_pack2 import render_preview_1024
from v11_common import DIR_MODELS, verify_glb_bundle
from v12_models_73_76 import (
    build_model_73_porcelain_vase,
    build_model_74_desk_lamp,
    build_model_75_vintage_turntable,
    build_model_76_brass_telescope,
)
from v12_models_77_80 import (
    build_model_77_scifi_data_prism,
    build_model_78_carved_wood_window,
    build_model_79_pourover_coffee_set,
    build_model_80_cinema_stanchion,
)

MODEL_SPECS: list[tuple[str, str, tuple[int, int, int], tuple[int, int, int]]] = [
    ("model_73_古典青花瓷瓶_BlueWhitePorcelainVase", "m73", (12, 18, 32), (28, 40, 62)),
    ("model_74_现代极简悬臂台灯_ModernDeskLamp", "m74", (16, 18, 22), (38, 40, 48)),
    ("model_75_复古黑胶唱片机_VintageTurntable", "m75", (20, 14, 14), (48, 34, 30)),
    ("model_76_高精密天文望远镜_BrassTelescope", "m76", (10, 14, 28), (24, 34, 58)),
    ("model_77_科幻全息数据棱柱_SciFiDataPrism", "m77", (6, 10, 24), (16, 26, 56)),
    ("model_78_古风雕花木窗棂_CarvedWoodWindow", "m78", (20, 14, 16), (48, 34, 34)),
    ("model_79_极简玻璃咖啡手冲壶_PourOverCoffeeSet", "m79", (18, 16, 16), (44, 38, 36)),
    ("model_80_电影院红丝绒隔离柱_CinemaVelvetStanchion", "m80", (20, 10, 14), (48, 24, 32)),
]


def _build_one(spec: tuple[str, str, tuple[int, int, int], tuple[int, int, int]]) -> str:
    stem, key, bg_top, bg_bot = spec
    builders = {
        "m73": build_model_73_porcelain_vase,
        "m74": build_model_74_desk_lamp,
        "m75": build_model_75_vintage_turntable,
        "m76": build_model_76_brass_telescope,
        "m77": build_model_77_scifi_data_prism,
        "m78": build_model_78_carved_wood_window,
        "m79": build_model_79_pourover_coffee_set,
        "m80": build_model_80_cinema_stanchion,
    }
    mb, metallic, rough, cam_rot = builders[key]()
    pos, nrm, col, idx = mb.build()
    export_glb(DIR_MODELS / f"{stem}.glb", pos, nrm, col, idx, metallic=metallic, roughness=rough, name=stem)
    export_obj_mtl(DIR_MODELS / f"{stem}.obj", DIR_MODELS / f"{stem}.mtl", pos, nrm, col, idx, stem)
    render_preview_1024(DIR_MODELS / f"{stem}_preview.png", pos, nrm, col, idx, bg_top=bg_top, bg_bot=bg_bot, cam_rot=cam_rot)
    errs = verify_glb_bundle(DIR_MODELS, stem)
    if errs:
        raise RuntimeError(f"Verification failed for {stem}: {errs}")
    glb_kb = (DIR_MODELS / f"{stem}.glb").stat().st_size // 1024
    return f"  [OK 3D] {stem} ({len(idx) // 3} tris, {glb_kb} KB GLB)"


def main() -> None:
    print("[v12_build_models_73_80] Building & verifying 8 final 3D models (model_73..model_80)...")
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as ex:
        for msg in ex.map(_build_one, MODEL_SPECS):
            print(msg)
    total_glbs = len(list(DIR_MODELS.glob("model_*.glb")))
    print(f"[v12_build_models_73_80] Done! Total .glb 3D models in folder: {total_glbs}")


if __name__ == "__main__":
    main()
