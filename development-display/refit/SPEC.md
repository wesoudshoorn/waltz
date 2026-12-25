# Working spec for the curves

Read this at the start of every work session, before touching anything. It is the brief, kept here
because a chat forgets and a file does not. Change it only when the brief changes.

## The rule above the others

Wes: *"make the typeface smaller simpler cleaner without changing the core of the typeface"*.
Smaller and cleaner have to be earned. Changing the core is forbidden. If they conflict, the core wins.
Anything a reader would notice is shown (16, 24 and about 120 px, old beside new) before it lands.

## What is ours

- Branch `refit` only. Never commit to `main`, never touch other branches. Rebase if `main` moves.
- The outlines of every glyph with an arc. Straight contours stay as `build.py` draws them.
- Not ours: ten symbols, `⑳ O/S ⑫ ⑮ ⑰ ⋮ $ % ⑭ ⅔` (`SPECIAL` in `outline.py`). They stay polygons.
  Their work is on `wesoudshoorn/symbol-clearance`. When the two meet, build the symbols **fresh**;
  never carry finished files over, or the winding check does not apply to them.
- No release, no deploy, no merge to `main`.

## How a curve is made

- Curves come from the generator's own lines and arcs. Nothing is fitted to the old polygons.
  The clipped polygon is a mask: it only says which edges are visible.
- Three quadratics per quarter turn, on one schedule shared by all masters. Drawn curves are cut at
  fixed places, so the pieces mean the same thing at every weight.
- 96 masters: weight 400 100 200 600 800 900 950 1000, width 100 80 125, RNDS 50 0 60, and XBAR 100
  at RNDS 50. Same contours, same points, same order in all of them.
- Masters are matched by the **name** of each edge. An edge that is hidden at one master keeps its
  place with no length. A contour with no common order stops the build. No donor master, no quiet
  replacement by a polygon.
- Fold limit is a fixed 15 units. Tied to stroke width, names flip between weights.
- Notches where bowls meet round evenly. Approved, on condition of the render in the first section.

## Three references

Judge a difference by three drawings: the curves, the published font, and the generator drawn directly
at that setting. The published font is not the truth.

- Curves further from the direct drawing: our fault. Fix it.
- Published font further: its fault. The curve may correct it, and the report says so.
- Look at interpolated settings too, not only masters. That is what people see.
- The harness worker's findings are a second opinion. If one flags a deliberate correction, say so.

## Build traps

- A fresh `WW_WORK` folder for any result that is reported. `WW_CACHE=1` only while working.
- The curve step comes after the polygon loop in `build.py` and before `kinsert`. It skips assignment,
  warp and the 0.19 culling of the polygon route.
- No inferred movements (IUP). They make the web font bigger, and must never come before sharing,
  slant or the K packer.
- Plain arithmetic only in `outline.py`; library dot products round differently per machine.
- `spacing.py` measures the final outlines, so kerning is compared again after any shape change.
- `k-web.py` needs unmoved parts in Ķ, and the page code needs a contour to end on the outline.
- `curves.cjs` patches `dist/geometry.js` and `dist/punctuation.js` by exact text and stops with
  "patch target moved" when they change.
- After a local build: `git checkout dist development-display/generated.json`.

## Must hold

Identical topology at 96 masters. Same bytes on Linux and macOS, Intel and ARM (`build.sha256`).
Kerning, features, alternates, frames, ligatures, mono, widths, names, licence text, `fsType` 0.

## At the release

- Run every step of the "Build the release files" job, then `shell.py`.
- `check-pairs.cjs` pins two numbers that the curves move by one unit: FO 112 to 111, OV 143 to 142.
  Change them together with `dist/spacing-data.js`, not before.
- Until then "Same glyphs as the release" and "The committed files are the ones this build makes" fail
  on this branch. That is correct; do not loosen them.
