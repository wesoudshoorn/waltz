# Symbol referee — 0.88 vs 5e63f29

Compare the released 0.88 TTF to the output of `development-display/build.py`.
The tracked binaries are still 0.88. Verify the candidate against `build.sha256`.

## Advance changes at width 80 (FU)

| Symbol | Weight masters | 0.88 → candidate |
| --- | --- | --- |
| O/S (OSFraction) | 400, 600, 800, 900, 950, 1000 | 1214 → 994 |
| ⑳ (uni2473) | 400, 600, 800, 900, 950, 1000 | 1164 → 954 |
| ⑫ ⑮ ⑰ | 950, 1000 | 1164 → 954 |
| ⋮ | 1000 | 370 → 378 |

Expect interpolation from these masters across weight and width, including
200–400. RNDS and XBAR do not change the advances. Mono pitch stays fixed.

## Shared rings and mono

- ⓪–⑳ share one ellipse per setting. Nominal outer size in drawing units
  is (105 × wdth / 100 − 2) × 98. At 1000/80 all 21 measure 820 × 980 FU
  proportional and 759.1 × 907.2 FU mono. Check both sets at all 24 settings.
- ⑳, ⑫, ⑮ and ⑰ lose the borrowed 1030 FU rings at the masters listed above.
- Across the grid, ⑳.mono scales from .75336 to .92572 and O/S.mono
  (OSFraction.mono) from .71851 to .86298. Expect recentering. No other
  mono scale changes.

## Intentional ink changes

Width 80 masters and their mono forms, except ⋮. Include interpolated effects.

| Glyph | Expected change |
| --- | --- |
| ⑳ | Full height. At 400/600/800/900/950/1000, horizontal scales 1/.970/.910/.865/.80/.78 and dx +1.8/+2.3/+2.4/+2.4/+2.0/+2.0 drawing units. Through 900 unchanged from 9d5050d. |
| ⑫ ⑮ ⑰ | Shift left 2 units from 900. Shrink from 950. |
| ⑭ | Centred at .985/.905 for 950/1000. The 1 balances the tight right arm of the 4. Shifting left would crowd the 1. |
| O/S | Both letters at 92% of their 9d5050d sizes, anchored at the outside edges. Slash unchanged. At 1000/80 the two gaps are about 47/48 FU. |
| ⅔ | Numerator only at .95 at 1000. |
| % | Slash thickness capped at 19.2 at 950/1000. |
| $ | S width and bar position adjusted at 950/1000. Nearly closed upper counter predates the rebuild. |
| ⋮ | All widths, dot diameter capped at 16.5 from 950. Centres unchanged. |

## Comparison rules

Compare decomposed contours independently of component IDs and contour order.
Sharing changes glyph count from 1185 to 1187 and regroups components including
⅓. Expect point, delta and derived metric/index changes. Flag unexplained ink
or pixel differences. Existing eight and eight.beam build exceptions predate
this candidate. Track sub-unit retraces on ⑳ at 800/900/950 separately from
digit-to-ring contact.

GPOS, GDEF, GSUB, fvar, name and OS/2 match byte for byte. Flag changes to
kerning, features, axes or licence records. Separate advance shifts from kerning.
