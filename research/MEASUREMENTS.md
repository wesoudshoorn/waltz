# Measurements

All ratios are **÷ cap height**. Everything here is measured off
`research/rectified.png`, never the raw photo.

## How the photo was flattened

`tools/rectify.py`. Two-vanishing-point metric rectification:

- `vp_h` from the lettering's cap-line and baseline (parallel in the world)
- `vp_v` from nine letter stems (parallel, and perpendicular to the baseline)
- focal length from the prior `f ≈ 0.85 × image width` (a phone main camera)

The two vanishing points are both far outside the frame, so solving for `f`
from their orthogonality is badly conditioned — a 10 px landmark error moves it
by hundreds. The prior is the more reliable input. **The error bar on that
assumption:** under `f = 0.85 W` the two measured world axes come out **87.4°
apart** instead of 90°. A 2.6° residual on a near-frontal plane is small, and it
is reported rather than hidden.

Result, in the rectified frame (cap height ≈ 270 px):

| check | before | after |
|---|---|---|
| cap-line flatness | spread 58 px across the line | **spread 46 px, mostly within ±12 px** |
| baseline flatness | sloping ~26 px | **388–427 px, mostly 412–420** |
| stems | lean from −0.02 to +0.06 dx/dy | vertical |

The residual ±12 px on a 270 px cap — about **±4.5%** — does not go away with a
better fit. **That is the letterforms' own wander**, not measurement error. It
is the first thing to decide about (see "Irregularity budget").

## Vertical proportions

| measure | ratio | units (cap = 700, upm = 1000) |
|---|---|---|
| cap height | 1.000 | 700 |
| stroke weight — vertical | 0.125 | 88 |
| stroke weight — horizontal | 0.122 | 85 |
| stroke weight — diagonal | 0.128 | 90 |
| overshoot, round letters | 0.014 | 10 |
| `H` crossbar, centre above baseline | 0.52 | 364 |
| `A` crossbar, centre above baseline | 0.37 | 259 |
| `R` bowl depth (below cap) | 0.47 | 329 |
| `P` bowl depth | 0.50 | 350 |
| `K` junction height | 0.50 | 350 |
| minimum internal radius (the fillet) | 0.045 | 32 |
| terminal corner radius | 0.022 | 15 |

**Monoline, with ~5% spread.** Vertical 0.125, horizontal 0.122, diagonal
0.128. The spread is well inside the measurement error. One cutter, one width —
exactly what the manufacturing story predicts. Treat as monoline, and put the
tiny diagonal thickening in as a deliberate optical correction instead.

## Widths

Measured on the rectified beam. `(est)` = read from the reference photographs
where the beam does not show the letter.

| glyph | width ÷ cap | note |
|---|---|---|
| `U` | **0.58** | the one Wes likes. Tall, straight-sided, **flat-bottomed** |
| `K` | **0.575** | the one Wes calls "a little narrow… cute as well". Kept. |
| `L` | 0.59 | |
| `P` | 0.60 (est) | |
| `R` | 0.61 | |
| `O` | 0.63 | a rounded rectangle, not an ellipse |
| `N` | 0.63 | |
| `H` | 0.63 (est, 1900 rail) | |
| `A` | **0.81** | wide, splayed, pointed apex |
| `T` | **0.83** | wide arm |
| `2` | 0.60 | |
| `8` | 0.60 | |
| `.` | stroke square | |

**The rhythm is the character.** Straight-sided letters cluster tight at
0.58–0.63; `T` and `A` jump to ~0.82. A normalised grotesque would level these.
The 1900 `KÖNIGSHÜTTE` rail shows the same jump (`T` ≈ 0.95 against `E` ≈ 0.74),
so it is a convention of the mill's lettering and not a one-off slip.

## Letterform details

Cross-checked across the beam and the twelve reference photographs
(`source/refs/`), 1900 → 1958, so paint, rust and damage in any one casting can
be told from the mill's actual convention.

| letter | detail | seen in |
|---|---|---|
| `U` | **flat bottom, rounded corners.** Not a semicircular bowl. Both stems dead straight. | beam, 1900, 1939 |
| `A` | **pointed apex**, no flat. Left leg steeper than the right. Crossbar low (0.37). | beam, 1936, 1939 |
| `K` | arm and leg meet the stem at **one point**, at half height. Narrow. | beam, 1900, 1936 |
| `R` | **straight leg**, kicking out from the bowl's base. No curve. | beam, 1934 |
| `O` | rounded rectangle: straight sides, flat top and bottom, large corner radius | beam, 1900, 1950 |
| `G` | horizontal bar, **no downward spur** | 1900 |
| `S` | narrow, flat-ish terminals, cut horizontally | 1900, 1950 |
| `T` | wide arm, centred stem | beam, 1900 |
| `Ó` | short, steep acute, sits right of the `O`'s centre | beam, 1936 |
| `Ł` | diagonal bar through the stem | 1939 |
| `1` | small flag, **no foot serif** | 1900, 1936, 1950 |
| `9` | straight tail | 1900, 1936 |
| `.` | small square dot | everywhere |
| `⑳` | works number in a **rounded-rectangle frame** | 1934, 1935, 1937, 1939 |
| terminals | cut square, corners softened by the cutter radius and by paint | everywhere |
| joins | **always filleted**, never a sharp internal corner | everywhere |

## Spacing

Measured gaps between adjacent letters on the rectified beam, ÷ cap:

`U|T` 0.22 · `T|A` 0.15 · `K|R` 0.185 · `R|Ó` 0.167 · `Ó|L` 0.39(?)

Mean inter-letter gap ≈ **0.185 cap ≈ 130 units**, so ~65 units a side for a
straight-sided letter. That is wide, and it is a manufacturing fact rather than
an aesthetic one: cuts too close together weaken the roll face between them.
The `Ó|L` reading is an outlier and is treated as noise.

## Irregularity budget

What the artefact actually does, and what this typeface does about it.

| trait | measured | decision |
|---|---|---|
| baseline / cap-line wander | ±4.5% of cap | **regularised.** A font that wobbles by 4.5% is unusable at text size and reads as a gimmick at display size. |
| stroke-width variation letter to letter | ±5% | **regularised to monoline**, with a deliberate +3% on diagonals as an optical correction — which is also what the measurement shows. |
| left/right asymmetry within a letter (`A` legs) | real, ~4° | **kept**, as a fixed asymmetry in the `A`, `V`, `W`, `Y`. Not randomised. |
| the narrow `K` | 0.575 vs 0.63 for its neighbours | **kept, and held constant across every axis.** It is the face's signature. |
| the wide `T` and `A` | 0.82 vs 0.60 | **kept.** This is the rhythm. |
| rounded joins and terminals | radius varies with roll wear | **made the `CAST` axis.** Not averaged away — made playable. |
| per-letter rotation | ±2° | **dropped.** Random rotation is the cheapest and most obvious fake-vernacular trick. |

The principle: **keep what the hand and the machine decided, drop what the
accident of one casting decided.** A letterform is a decision. A wobble is an
accident.
