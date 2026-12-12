#!/usr/bin/env python3
"""Inspect Adobe/Iridas .cube 3D LUT files and blend two .cube LUTs into a custom hybrid .cube
using exact trilinear 3D interpolation (supports mismatched lattice sizes, e.g. 17^3 + 33^3 -> 33^3).
Pure Python standard library — zero third-party dependencies.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


class CubeLUT3D:
    def __init__(self, title: str, size: int, domain_min: tuple[float, float, float], domain_max: tuple[float, float, float], table: list[tuple[float, float, float]]) -> None:
        self.title = title
        self.size = size
        self.domain_min = domain_min
        self.domain_max = domain_max
        self.table = table

    @classmethod
    def load(cls, path: Path) -> "CubeLUT3D":
        title = path.stem
        size = 0
        dmin = (0.0, 0.0, 0.0)
        dmax = (1.0, 1.0, 1.0)
        rows: list[tuple[float, float, float]] = []
        for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            upper = line.upper()
            if upper.startswith("TITLE"):
                title = line.split(None, 1)[1].strip().strip('"') if len(line.split(None, 1)) > 1 else title
            elif upper.startswith("LUT_3D_SIZE"):
                size = int(line.split()[1])
            elif upper.startswith("DOMAIN_MIN"):
                parts = line.split()[1:4]
                dmin = (float(parts[0]), float(parts[1]), float(parts[2]))
            elif upper.startswith("DOMAIN_MAX"):
                parts = line.split()[1:4]
                dmax = (float(parts[0]), float(parts[1]), float(parts[2]))
            elif upper.startswith("LUT_1D_SIZE"):
                raise ValueError(f"1D LUTs are not supported; expected 3D .cube: {path}")
            else:
                parts = line.split()
                if len(parts) == 3:
                    rows.append((float(parts[0]), float(parts[1]), float(parts[2])))
        expected = size ** 3
        if size < 2 or len(rows) != expected:
            raise ValueError(f"Invalid 3D .cube '{path.name}': LUT_3D_SIZE={size} expects {expected} rows, found {len(rows)}")
        return cls(title, size, dmin, dmax, rows)

    def _at(self, ri: int, gi: int, bi: int) -> tuple[float, float, float]:
        n = self.size
        return self.table[bi * n * n + gi * n + ri]

    def sample(self, r: float, g: float, b: float) -> tuple[float, float, float]:
        """Trilinear 3D lookup for normalized RGB in [0, 1]."""
        n = self.size - 1
        rn = max(0.0, min(1.0, (r - self.domain_min[0]) / max(1e-8, self.domain_max[0] - self.domain_min[0]))) * n
        gn = max(0.0, min(1.0, (g - self.domain_min[1]) / max(1e-8, self.domain_max[1] - self.domain_min[1]))) * n
        bn = max(0.0, min(1.0, (b - self.domain_min[2]) / max(1e-8, self.domain_max[2] - self.domain_min[2]))) * n
        r0, g0, b0 = int(rn), int(gn), int(bn)
        r1, g1, b1 = min(n, r0 + 1), min(n, g0 + 1), min(n, b0 + 1)
        fr, fg, fb = rn - r0, gn - g0, bn - b0

        c000 = self._at(r0, g0, b0)
        c100 = self._at(r1, g0, b0)
        c010 = self._at(r0, g1, b0)
        c110 = self._at(r1, g1, b0)
        c001 = self._at(r0, g0, b1)
        c101 = self._at(r1, g0, b1)
        c011 = self._at(r0, g1, b1)
        c111 = self._at(r1, g1, b1)

        out = []
        for ch in range(3):
            c00 = c000[ch] * (1 - fr) + c100[ch] * fr
            c10 = c010[ch] * (1 - fr) + c110[ch] * fr
            c01 = c001[ch] * (1 - fr) + c101[ch] * fr
            c11 = c011[ch] * (1 - fr) + c111[ch] * fr
            c0 = c00 * (1 - fg) + c10 * fg
            c1 = c01 * (1 - fg) + c11 * fg
            out.append(c0 * (1 - fb) + c1 * fb)
        return (out[0], out[1], out[2])

    def inspect(self) -> dict:
        mins = [min(x[c] for x in self.table) for c in range(3)]
        maxs = [max(x[c] for x in self.table) for c in range(3)]
        means = [sum(x[c] for x in self.table) / len(self.table) for c in range(3)]
        clipped = sum(1 for r, g, b in self.table if min(r, g, b) < -1e-4 or max(r, g, b) > 1.0001)
        shadow = self.sample(0.15, 0.15, 0.15)
        midtone = self.sample(0.50, 0.50, 0.50)
        highlight = self.sample(0.85, 0.85, 0.85)
        return {
            "title": self.title,
            "lut_3d_size": self.size,
            "total_entries": len(self.table),
            "domain_min": list(self.domain_min),
            "domain_max": list(self.domain_max),
            "channel_min": [round(v, 4) for v in mins],
            "channel_max": [round(v, 4) for v in maxs],
            "channel_mean": [round(v, 4) for v in means],
            "out_of_range_entries": clipped,
            "neutral_ramp_probe": {
                "shadow_15pct": [round(v, 4) for v in shadow],
                "midtone_50pct": [round(v, 4) for v in midtone],
                "highlight_85pct": [round(v, 4) for v in highlight],
            },
        }

    def save(self, path: Path) -> None:
        lines = [
            f'TITLE "{self.title}"',
            f"LUT_3D_SIZE {self.size}",
            f"DOMAIN_MIN {self.domain_min[0]:.6f} {self.domain_min[1]:.6f} {self.domain_min[2]:.6f}",
            f"DOMAIN_MAX {self.domain_max[0]:.6f} {self.domain_max[1]:.6f} {self.domain_max[2]:.6f}",
        ]
        for r, g, b in self.table:
            lines.append(f"{max(0.0, min(1.0, r)):.6f} {max(0.0, min(1.0, g)):.6f} {max(0.0, min(1.0, b)):.6f}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def blend_luts(lut_a: CubeLUT3D, lut_b: CubeLUT3D, weight_b: float, strength: float, out_size: int, title: str) -> CubeLUT3D:
    w_b = max(0.0, min(1.0, weight_b))
    w_a = 1.0 - w_b
    st = max(0.0, min(1.0, strength))
    rows: list[tuple[float, float, float]] = []
    denom = float(out_size - 1)
    for bi in range(out_size):
        b = bi / denom
        for gi in range(out_size):
            g = gi / denom
            for ri in range(out_size):
                r = ri / denom
                ca = lut_a.sample(r, g, b)
                cb = lut_b.sample(r, g, b)
                mx = (ca[0] * w_a + cb[0] * w_b, ca[1] * w_a + cb[1] * w_b, ca[2] * w_a + cb[2] * w_b)
                fin = (r * (1 - st) + mx[0] * st, g * (1 - st) + mx[1] * st, b * (1 - st) + mx[2] * st)
                rows.append(fin)
    return CubeLUT3D(title, out_size, (0.0, 0.0, 0.0), (1.0, 1.0, 1.0), rows)


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Inspect .cube 3D LUT metrics or blend two .cube LUTs into a custom hybrid .cube.")
    sub = p.add_subparsers(dest="command", required=True)

    pi = sub.add_parser("inspect", help="Inspect one or more .cube 3D LUT files.")
    pi.add_argument("files", nargs="+", help="Path(s) to .cube file(s).")

    pb = sub.add_parser("blend", help="Blend two .cube 3D LUTs into a custom hybrid .cube.")
    pb.add_argument("--lut-a", required=True, help="Primary .cube LUT path.")
    pb.add_argument("--lut-b", required=True, help="Secondary .cube LUT path.")
    pb.add_argument("-o", "--output", required=True, help="Output hybrid .cube path.")
    pb.add_argument("--weight", type=float, default=0.5, help="Blend weight toward LUT B in [0.0..1.0] (default: 0.5).")
    pb.add_argument("--strength", type=float, default=1.0, help="Overall LUT intensity vs identity in [0.0..1.0] (default: 1.0).")
    pb.add_argument("--size", type=int, default=33, help="Output 3D lattice size (default: 33).")
    pb.add_argument("--title", default=None, help="Custom TITLE header for output .cube.")
    pb.add_argument("--dry-run", action="store_true", help="Compute hybrid stats without writing output .cube file.")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    if args.command == "inspect":
        out = []
        for f in args.files:
            lut = CubeLUT3D.load(Path(f))
            info = lut.inspect()
            info["file"] = f
            out.append(info)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    lut_a = CubeLUT3D.load(Path(args.lut_a))
    lut_b = CubeLUT3D.load(Path(args.lut_b))
    title = args.title or f"Hybrid {lut_a.title} ({int((1-args.weight)*100)}%) + {lut_b.title} ({int(args.weight*100)}%)"
    hybrid = blend_luts(lut_a, lut_b, args.weight, args.strength, args.size, title)
    report = hybrid.inspect()
    report["output"] = args.output
    report["dry_run"] = args.dry_run
    if not args.dry_run:
        hybrid.save(Path(args.output))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
