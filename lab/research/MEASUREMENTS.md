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
| baseline / cap-line wander | ±4.5% of cap | **kept, at a fifth of its measured size** — ±1% of cap, plus ±0.4° of rotation. See "A millimetre of wander" below. Reproducing all 4.5% is unusable at text size; reproducing none reads as interpolated. |
| stroke-width variation letter to letter | ±5% | **regularised to monoline**, with a deliberate +3% on diagonals as an optical correction — which is also what the measurement shows. |
| diagonal feet | cut flat, square to the **baseline** | **kept.** A butt cap is square to the stroke, so this had to be built: each diagonal runs past the line it ends on and the glyph is clipped back to it. `A K R V W X Y` and the `✕`. |
| left/right asymmetry within a letter (`A` legs) | real, ~4° | **kept**, as a fixed asymmetry in the `A`, `V`, `W`, `Y`. Not randomised. |
| the narrow `K` | 0.575 vs 0.63 for its neighbours | **kept, and held constant across every axis.** It is the face's signature. |
| the wide `T` and `A` | 0.82 vs 0.60 | **kept.** This is the rhythm. |
| rounded joins and terminals | radius varies with roll wear | **made the `CAST` axis.** Not averaged away — made playable. |
| per-letter rotation | ±2° | **kept at ±0.4°, fixed per letter.** *Random* rotation is the cheapest fake-vernacular trick. A fixed one is not random — see below. |

The principle: **keep what the hand and the machine decided, drop what the
accident of one casting decided.** A letterform is a decision. A wobble is an
accident.

---

## Revision 2 — the Walzzeichen research document

A dedicated research pass (`lab/walzzeichen-research.md`) went back to all
twelve plates and derived letterform characteristics **cause first**. It
corrected several things this file had guessed at. Every correction below is
now in the parametric model.

### What it corrected

| Thing | Was | Now | Why |
|---|---|---|---|
| `A` apex | pointed at 0.43w | **flat**, 1.35 × stroke long | A rotating cutter stalls one radius short of an acute vertex. Truncating turns one impossible internal corner into two obtuse ones. The flat is the cutter's footprint, not a stylistic clip. |
| `A` crossbar | 0.37 cap | **0.305 cap** | A mid-height bar under a wide apex leaves a thin land of roll surface, grooved both sides. That is the weakest geometry available and the first to break away. |
| Why `A` is wide | "the mill's rhythm" | **a consequence of the apex problem** | Spreading the feet opens the included angle at the vertex, so the cutter gets proportionally closer to the point. Widening was free — there is 2.67 m of roll circumference per mark. |
| `K` junction | 0.50 cap | **0.57 cap** | Measured across the castings: arm and leg meet the stem at one node at 55–60%. |
| Accents | sat on the cap line | **detached by 0.5 × stroke** | Two grooves that approach each other leave a thin land between them, which spalls. The toolmaker left air. |
| Acute weight | full stroke | **0.90 × stroke** | Measured. |
| The `×` | a maths separator | **Roman numeral X — the month, October** | Slot order matches the 2018 rolls (`HK 18 VII …`). Drawn square at digit height, crossing at 53.5%. |
| `X` crossing | 50% | **53.5%, ABOVE centre** | The reverse of the type convention of dropping it below centre. A signature worth keeping. |
| The arrow | short open chevron | **a drawn archery arrow, 5–7 × cap** | Three paired fletching barbs, hairline shaft at 0.3–0.5 stroke, open two-barb head at 20–25°. The old justification — "a barb is a sharp internal corner" — was a guess the photographs disprove. |
| `20` surround, form 2 | plain rounded rectangle | **two-cell frame with an empty right cell** | Documented by walzzeichen.de for 1937–38, and visible on the 1937 and 1939 rails. |
| `20` surround, form 1 | a stadium | **a true oval ring** | The ring curves over the digits. A stadium's straight rules are a different object. |
| Weight | one weight throughout | **three tiers** | Mill name 1.00, codes and works-number digits 0.6–0.8, frame and arrow shaft 0.3–0.5. Cut in separate passes at separate times. |

### What it confirmed

- Stroke : cap of 0.12–0.16 (this file measured 0.122–0.128).
- Minimum internal radius ≥ 0.5 × stroke, applied to every junction.
- `U` is a rectangle with large corner radii, not a semicircle.
- `O`, `Q`, `D`, `0` are superellipses, not circles.
- Spacing is wide because adjacent cuts weaken the roll face between them.
- Worn is **wider and shallower at the same time** — a fatter letter with a
  weaker shadow, not a blur and not a lighter weight.

### Where it disagrees with itself, and what was done

The `✕` geometry table gives width : own height as 0.95–1.05 (essentially
square) while the prose adds "not as wide as the `A`". Those cannot both hold,
since the `A` is 0.80 cap. The measured table was followed for the `×` mark,
which is drawn square. The **letter** `X` keeps the same skeleton — crossing
height, central node, blunt terminals — but its width is fitted so it can sit
beside `H` and `N` in running text. That is the one fitted number in the glyph,
and it is called out as fitted rather than measured.

---

## Revision 3 — the plate catalogue and the index

A parallel worker catalogued all twelve plates and wrote the index at
`REFERENCE-PACK-BRIEF.md` in this folder. Three of its claims contradicted work already built and
verified, so each was taken back to the photograph rather than resolved on
authority. All three measurements below were made this pass.

### The ✕ is wide, not tall

| source | claim |
|---|---|
| `walzzeichen-research.md` | square, 0.95–1.05 of its height |
| the plate index | "**taller than the cap height** of the letters beside it" |
| **plate 03, segmented** | **95 × 81 px**, against letters and digits of **81–89 px** in the same line |

So it is the **same height** as the capitals and **1.17× as wide**. Neither
written source had it right. It still reads as "the big X" because an ordinary
capital here is 0.55–0.80 cap wide, so the mark is about twice the width of its
neighbours. `X_MARK_W = 1.17`; the letter `X` is the index's own extrapolation
from it — "brought down to cap height and slightly narrowed" — at 0.72.

### The surround: both forms are real, and the date picks

The index says the `20` sits in "a stadium shape with the numeral pushed into
the left-hand half, right-hand half left empty". `ss03` had been changed *to* a
true oval ring on the strength of the research document. Going back to the
plates settles it without either source losing:

| plate | date | surround |
|---|---|---|
| 05 | 1937 | rounded rectangle, **divider stroke**, `20` left, empty cell right |
| 07 | 1939 | same |
| 06 | 1934, 1935 | **round** ⑳ |
| 08 | 1950 | **round** ⑳ |
| 12 | 1958, other mill | Ⓚ — a true circle round a single glyph |

The index's "stadium, numeral left, void right" and the built two-cell `ss02`
are the **same object**; the divider is plainly visible on plates 05 and 07 and
the cataloguer simply did not mention it. Nothing changed shape. What changed:
the empty cell is now sized from the measured digit width (plate 05: a 39px
void against a 38px number) instead of a fixed `cap × 0.46`, and the frame band
is derived from the digits' real ink — set by hand it was *negative*, which is
why the 2 and the 0 were welded to their own rules at every weight.

`ss03` stays an ellipse, and its height is now solved rather than chosen: an
ellipse closes in toward its ends, so a ring only as tall as the box is already
too low by the time it passes the outer edge of the digits. Both digits were
poking through the curve.

### A millimetre of wander

The brief asked twice for "about a millimetre of hand wander", and the previous
pass had recorded the wander as regularised away. It is now kept, at roughly a
fifth of its measured size:

| | measured on the plates | kept |
|---|---|---|
| vertical placement | ±4.5% of cap | **±1.0%** |
| rotation | ±2° | **±0.4°** |
| letter height | varies visibly | **±0.6%** |

Applied **per letter, not per occurrence**, seeded from the glyph name with
crc32 so it is identical on every build. That is not a compromise on
randomness — it is what the medium does. The toolmaker cut each letter into the
face of the roll exactly once, so a letter's wobble is a property of that
letter, and every beam the roll ever stamped carried it identically. A random
jitter would be the lie; a font reproduces the truth here exactly.

It is applied to the finished outline, after the fillet pass, identically at all
27 masters, so it cannot touch interpolation. It cost 20 units of ascender and
60 of descender.

### A weight bug the rendering exposed

Checking the ✕ against the letters beside it showed it cutting visibly lighter.
`stroke_for()` was being handed `sb_name` — the glyph whose *sidebearings* are
borrowed — so every glyph that borrows another's spacing was denied the
measured +3% diagonal boost. The `✕`, the `%`, the `4` and the `7` had all been
cut at the plain stroke. Fixed, and visible in the specimen.

### Plate 02 and the authority order

The index makes plate 02 (Königshütte, 1900) the authority for stroke weight,
fillet radius and proportion. Its relief is raised, unfilled and softly lit, and
it gives no clean threshold — three segmentation attempts returned edge widths,
not stroke widths. It was **not** re-measured numerically, and the metrics stay
where they were, on the rectified plate 01. That is also what the index's own
era rule says to do: "if you must choose one era, choose the 1930s Huta
Królewska form — that is the beam this project is built on." Plate 02 is used as
it can honestly be used: to corroborate the monoline, the generous fillets, the
flat terminals and the detached bar-shaped umlaut.

Authority order, as applied: **02 → 01 → 03 → 05 → the rest**, with plates
**08, 11 and 12** supplying symbols and construction logic only, never
proportions. The round surround is kept on the evidence of 06 and 08 but is
*sized* for the two-digit case the 1930s plates show, not tightened onto a
single glyph the way plate 12's Ⓚ is — 12 is another mill.
