#!/usr/bin/env python3
"""Generate Canvas2D Motion-Graphics Studios 19..24 into 17_html5_webgl_motion_templates_交互式动态视觉模板/."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from v10_canvas_shell import write_canvas_studio  # noqa: E402
from v10b_canvas_renderers_19_21 import SPECS_19_21  # noqa: E402
from v10b_canvas_renderers_22_24 import SPECS_22_24  # noqa: E402


def build_19_24() -> list[Path]:
    written: list[Path] = []
    for sp in SPECS_19_21 + SPECS_22_24:
        out_path = write_canvas_studio(sp)
        written.append(out_path)
        print(f"[OK] {out_path.name} ({out_path.stat().st_size / 1024:.1f} KB)")
    print(f"[OK] Generated {len(written)} Canvas2D studios (19..24).")
    return written


if __name__ == "__main__":
    build_19_24()
