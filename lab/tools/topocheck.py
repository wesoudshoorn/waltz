"""Compatibility gate. Run before fontmake; it fails in seconds instead of
after a full master build.

Two things have to hold at all 27 masters:

  1. contour count per glyph is constant. Point counts can be harmonised by
     resampling; contour counts cannot.
  2. each contour's START POINT stays on the same part of the shape. A start
     point that jumps scrambles the point correspondence, so the glyph
     interpolates through a distorted intermediate even though it is formally
     "compatible". fontbakery only reports this as a WARN, which is easy to
     miss, and it is the subtler of the two bugs.

    PYTHONPATH=tools ./.venv/bin/python tools/topocheck.py
"""
from __future__ import annotations

import sys

import build

DRIFT = 0.20    # fraction of the contour perimeter the start may wander.
                # A square dot legitimately slides ~16% as its corner radius
                # grows; a start point that has jumped corners moves 25%+.


def main() -> int:
    counts: dict[str, dict[int, list[str]]] = {}
    starts: dict[str, list[tuple[str, list[tuple[float, float]], float]]] = {}
    locs = [(w, c, d) for w in build.MASTER_WGHT
            for c in build.MASTER_CAST for d in build.MASTER_WDTH]
    for wght, cast, wdth in locs:
        name_loc = f"w{wght} c{cast} d{wdth}"
        geo, _p = build.draw_master(wght, cast, wdth)
        for name, (contours, _adv) in geo.items():
            counts.setdefault(name, {}).setdefault(len(contours), []).append(name_loc)
            # Measure each start point against its own contour's PERIMETER, not
            # against the glyph's bounding box. As CAST rises the corner radius
            # grows and the start point slides a little way along its edge —
            # that is the same structural point and must not be flagged. A
            # start point that has jumped to a different corner moves on the
            # order of a quarter of the perimeter, which this separates
            # cleanly even for a shape as thin as a hyphen.
            pts = []
            for c in contours:
                if not c or len(c[0]) < 2:
                    continue
                poly = [s[1] for s in c if len(s) > 1]
                per = sum(((poly[i][0] - poly[i - 1][0]) ** 2
                           + (poly[i][1] - poly[i - 1][1]) ** 2) ** 0.5
                          for i in range(len(poly)))
                x0 = min(p[0] for p in poly)
                y0 = min(p[1] for p in poly)
                per = max(1.0, per)
                pts.append(((c[0][1][0] - x0) / per, (c[0][1][1] - y0) / per))
            starts.setdefault(name, []).append((name_loc, pts, 1.0))

    print(f"{len(counts)} glyphs x {len(locs)} masters")
    bad = {n: c for n, c in counts.items() if len(c) > 1}
    for name, c in sorted(bad.items()):
        for k in sorted(c):
            where = c[k]
            shown = ", ".join(where[:4]) + (f" (+{len(where) - 4} more)"
                                            if len(where) > 4 else "")
            print(f"  !! {name:12s} {k} contours at {len(where):2d}: {shown}")

    drift = []
    for name, rows in starts.items():
        if name in bad:
            continue
        ref_loc, ref, diag = rows[0]
        for loc, pts, _d in rows[1:]:
            if len(pts) != len(ref):
                continue
            for i, (a, b) in enumerate(zip(ref, pts)):
                d = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
                if d > DRIFT * diag:
                    drift.append((name, i, round(d * 100), 0, ref_loc, loc))
                    break
            else:
                continue
            break
    for name, i, d, diag, a, b in sorted(drift):
        print(f"  ~~ {name:12s} contour {i} start moves {d / 100:.0%} "
              f"of the perimeter, between {a} and {b}")

    if not bad and not drift:
        print("compatible: contour counts constant, start points stable")
        return 0
    print(f"FAIL: {len(bad)} contour-count, {len(drift)} start-point glyphs")
    return 1


if __name__ == "__main__":
    sys.exit(main())
