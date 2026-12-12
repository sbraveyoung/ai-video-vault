#!/usr/bin/env python3
"""Generate Canvas2D Motion-Graphics Studios 13..18 into 17_html5_webgl_motion_templates_交互式动态视觉模板/."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from v10_canvas_shell import write_canvas_studio  # noqa: E402
from v10a_canvas_renderers_13_15 import SPECS_13_15  # noqa: E402
from v10a_canvas_renderers_16_18 import SPECS_16_18  # noqa: E402


def build_13_18() -> list[Path]:
    written: list[Path] = []
    for sp in SPECS_13_15 + SPECS_16_18:
        out_path = write_canvas_studio(sp)
        written.append(out_path)
        print(f"[OK] {out_path.name} ({out_path.stat().st_size / 1024:.1f} KB)")
    print(f"[OK] Generated {len(written)} Canvas2D studios (13..18).")
    return written


if __name__ == "__main__":
    build_13_18()
