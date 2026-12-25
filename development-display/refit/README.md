# Curves from the source drawing

The brief is in [SPEC.md](SPEC.md). Read it first.

The generator flattens every arc to ten straight steps before it draws the stroke. These scripts keep
the arc instead. The merged polygon is only used to see which edges are still visible; the outline is
rebuilt from the original lines and arcs, trimmed where they cross, as quadratic curves with the same
points at all 96 masters. Nothing here is fitted. `build.py` uses it for every contour with an arc.

- `curves.cjs`: one master as named edges and curves
- `outline.py`: matches the 96 drawings and hands `build.py` one outline per glyph
- `assemble.py`: the same for a loose test font; `run.sh` does the whole route and prints sizes
- `truth.py`: every font against the letter drawn directly
- `measure.py`: distance from the shipped font, at masters and between them
- `check_master.py`, `three.py`, `sweep.py`, `sig.py`: diagnostics

- `sizes.py`, `extrapolate.py`, `overlay.py`: file sizes, prediction from a few glyphs, pictures

- `edges.py`, `sort.py`, `sheet.py`, `render.py`: edge names, which drawing is at fault, pictures
- `pairs.py`: kerning tables before and after
- `grid.sh`, `local.py`: a glyph drawn directly at 2,812 settings, and where the new font is worse than the
  old one at the same spot
- `nicks.py`: steps and jags that the old font does not have, at and between masters
- `crossbar.py`: letters that move with the crossbar and did not before. Seconds; run it on every build

Status, 25 December 2026, full build, same font otherwise:

| | 0.89 | curves |
|---|---|---|
| Points | 48,354 | 26,972 |
| WOFF2 | 986,416 | 586,512 |
| Latin WOFF2 | 436,676 | 235,032 |
| Interface WOFF2 | 60,136 | 33,080 |
| TTF | 4,762,472 | 2,766,928 |

Ten symbols are still polygons (`SPECIAL` in `outline.py`, separate work) and hold 3,815 of the
points. Inferred movements (IUP) make the WOFF2 larger, so they stay off.

Kerning: 15,487 of 16,065 values unchanged, 560 move by 1 and 18 by 2 (1400 units per em).
