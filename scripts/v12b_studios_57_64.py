#!/usr/bin/env python3
"""Generate Zero-CDN Interactive Studios 57..64 in 17_html5_webgl_motion_templates_交互式动态视觉模板/."""
from __future__ import annotations

from v12_studio_shell import write_studios
from v12b_render_57_60 import STUDIOS_57_60
from v12b_render_61_64 import STUDIOS_61_64


def main() -> None:
    write_studios(STUDIOS_57_60 + STUDIOS_61_64)


if __name__ == "__main__":
    main()
