"""Topology gate: every glyph must have the same contour count at every master.

Interpolation needs identical contour counts; point counts can be harmonised by
resampling, contour counts cannot. Run this before fontmake: it fails in seconds
instead of after a full master build.

    PYTHONPATH=tools ./.venv/bin/python tools/topocheck.py
"""
from __future__ import annotations

import sys

import build


def main() -> int:
    counts: dict[str, dict[int, list[str]]] = {}
    for wght in build.MASTER_WGHT:
        for cast in build.MASTER_CAST:
            for wdth in build.MASTER_WDTH:
                loc = f"w{wght} c{cast} d{wdth}"
                geo, _p = build.draw_master(wght, cast, wdth)
                for name, (contours, _adv) in geo.items():
                    counts.setdefault(name, {}).setdefault(len(contours), []).append(loc)

    bad = {n: c for n, c in counts.items() if len(c) > 1}
    print(f"{len(counts)} glyphs x {len(build.MASTER_WGHT) * len(build.MASTER_CAST) * len(build.MASTER_WDTH)} masters")
    if not bad:
        print("topology OK: contour counts constant everywhere")
        return 0
    print(f"!! {len(bad)} glyphs with varying contour counts:")
    for name, c in sorted(bad.items()):
        for k in sorted(c):
            locs = c[k]
            shown = ", ".join(locs[:4]) + (f" (+{len(locs) - 4} more)" if len(locs) > 4 else "")
            print(f"   {name:12s} {k} contours at {len(locs):2d}: {shown}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
