#!/usr/bin/env python3
"""Generate Zero-CDN Interactive Studios 65..72 in 17_html5_webgl_motion_templates_交互式动态视觉模板/."""
from __future__ import annotations

from v12_studio_shell import write_studios
from v12c_render_65_68 import STUDIOS_65_68
from v12c_render_69_72 import STUDIOS_69_72


def main() -> None:
    write_studios(STUDIOS_65_68 + STUDIOS_69_72)


if __name__ == "__main__":
    main()
