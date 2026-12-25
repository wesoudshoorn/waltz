# Curves from the source drawing (work in progress)

The generator flattens every arc to ten straight steps before it draws the stroke. These scripts keep
the arc instead. The merged polygon is only used to see which edges are still visible; the outline is
rebuilt from the original lines and arcs, trimmed where they cross, as quadratic curves with the same
points at all 96 masters. Nothing here is fitted, and `build.py` does not use it yet.

- `curves.cjs`: one master as named edges and curves
- `assemble.py`: puts all 96 into an unshared build; `run.sh` does the whole route and prints sizes
- `measure.py`: distance from the shipped font, at masters and between them
- `check_master.py`, `three.py`, `sweep.py`, `sig.py`: diagnostics

- `sizes.py`, `extrapolate.py`, `overlay.py`: file sizes, prediction from a few glyphs, pictures

Status, 25 December 2026, three curves per quarter, all 96 masters, after sharing and slant:

| | 0.88 | curves |
|---|---|---|
| Points | 48,318 | 29,162 |
| WOFF2 | 984,656 | 667,044 |
| TTF | 4,755,172 | 3,017,416 |

142 glyphs are curves; 31 glyphs and mark parts are still polygons (ten of them, listed as SPECIAL in
`assemble.py`, are separate work). Inferred movements (IUP) make the WOFF2 larger, so they stay off.

The font does **not** meet the 2 unit target. Known wrong between masters: capital sharp s, OE,
question mark, sterling, comma. Any contour that has no common order at all 96 masters stops the build.
