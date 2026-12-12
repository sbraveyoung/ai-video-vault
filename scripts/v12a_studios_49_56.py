#!/usr/bin/env python3
"""Generate Zero-CDN Interactive Studios 49..56 in 17_html5_webgl_motion_templates_交互式动态视觉模板/."""
from __future__ import annotations

from v12_studio_shell import write_studios
from v12a_render_49_52 import STUDIOS_49_52
from v12a_render_53_56 import STUDIOS_53_56


def main() -> None:
    write_studios(STUDIOS_49_52 + STUDIOS_53_56)


if __name__ == "__main__":
    main()
