#!/usr/bin/env python3
"""Generate WebGL2/GLSL Real-Time Transition & Luma-Matte Studios 25..36."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from v10c_webgl_shaders_25_30 import TRANSITIONS_25_30  # noqa: E402
from v10c_webgl_shaders_31_36 import TRANSITIONS_31_36  # noqa: E402
from v10c_webgl_shell import write_webgl_transition  # noqa: E402


def build_25_36() -> list[Path]:
    written: list[Path] = []
    for sp in TRANSITIONS_25_30 + TRANSITIONS_31_36:
        out_path = write_webgl_transition(sp)
        written.append(out_path)
        print(f"[OK] {out_path.name} ({out_path.stat().st_size / 1024:.1f} KB)")
    print(f"[OK] Generated {len(written)} WebGL2/GLSL transition studios (25..36).")
    return written


if __name__ == "__main__":
    build_25_36()
