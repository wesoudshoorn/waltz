# Curves from the source drawing (work in progress)

The generator flattens every arc to ten straight steps before it draws the stroke. These scripts keep
the arc instead. The merged polygon is only used to see which edges are still visible; the outline is
rebuilt from the original lines and arcs, trimmed where they cross, as quadratic curves with the same
points at all 96 masters. Nothing here is fitted, and `build.py` does not use it yet.

- `curves.cjs`: one master as named edges and curves
- `assemble.py`: puts all 96 into an unshared build; `run.sh` does the whole route and prints sizes
- `measure.py`: distance from the shipped font, at masters and between them
- `check_master.py`, `three.py`, `sweep.py`, `sig.py`: diagnostics

Status, 25 December 2026: clean curves are within 1.8 units of 0.88 (three curves per quarter). The font
as a whole does **not** meet the 2 unit target. Known wrong between masters: capital sharp s, OE,
question mark, sterling, comma. 22 glyphs and mark parts are still polygons. The assembler still
borrows a neighbouring master when contour counts differ; that has to go.
