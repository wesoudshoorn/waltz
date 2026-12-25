# Symbol candidate vs Waltz Work Display 0.88

Build the current branch with `development-display/build.py`. The tracked release
binaries are still 0.88. The candidate TTF hash is in `build.sha256`.

## Expected advance changes in font units

Only width 80 masters change. Values apply across RNDS and XBAR.

| Glyph | Weights | 0.88 → rebuilt |
| --- | --- | --- |
| O/S (OSFraction) | 400, 600, 800, 900, 950, 1000 | 1214 → 994 |
| ⑳ (uni2473) | 400, 600, 800, 900, 950, 1000 | 1164 → 954 |
| ⑫ ⑮ ⑰ | 950, 1000 | 1164 → 954 |
| ⋮ | 1000 | 370 → 378 |

Expect interpolation from changed masters, including between 200 and 400.
Mono pitch stays fixed. OSFraction.mono scales from 0.718506 to 0.862976
and uni2473.mono from 0.753357 to 0.925720 across the grid, with corresponding
recentering. No other mono scale changes.

## Expected ink and pixel changes

At width 80 the ten symbols use their own drawing instead of a donor.
Compare the following regions, including their mono forms and interpolated
positions. Do not ignore entire glyphs or unrelated pixel changes.

- ⑳ moves the pair right from 400 and narrows it from 600, preserving digit
  height. At 950 and 1000 the horizontal scales are .800 and .780 with
  dx +2.0. The 600–900 master drawings are unchanged from `9d5050d`. ⑫ ⑮ ⑰ move
  left from 900 and shrink from 950. ⑭ stays centred at .985/.905 at 950/1000.
  The outer rings retain their native dimensions.
- O/S scales both letters around their outside edges at all narrow weights.
  Each is 92% of its size in `9d5050d` so the slash stays visually separate.
  ⅔ shrinks only the numerator to .95 at 1000. Both slashes stay fixed.
- At 950/1000, % caps the slash at 19.2 and $ adjusts S width and bar position.
- The nearly closed upper counter of $ at 1000/80 predates these changes
  in 0.88. Its drawing is unchanged from `9d5050d`.
- At **all widths**, ⋮ caps dot diameter at 16.5 from 950, keeping centres.

Compare decomposed contours independent of component numbering and contour
order. Shared glyphs increase the glyph count from 1185 to 1187. Expect
component regrouping (including ⅓), point and delta layout changes, and
derived metrics and index tables. Flag changed ink outside the scope above.
The existing eight and eight.beam build exceptions predate this candidate.

GPOS, GDEF, GSUB, fvar, name and OS/2 match byte for byte. Flag changes to
kerning, feature behavior, axes or licence records. Distinguish shifted text
caused by advance changes from changed pair adjustments.

Diagnostic only: ⑳ has sub-unit, zero-area reversals in the variable outline
at 800, 900 and 950 at width 80. Similar reversals occur in 0.88, including
.501 FU at 900/80. Distinguish these from contact between digits and ring.
