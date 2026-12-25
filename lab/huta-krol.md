# Huta Król

A variable typeface drawn from a rolling mark on a steel I-beam:
`HUTA KRÓL. N.P. 28`, Huta Królewska (Königshütte), Chorzów, c. 1934–38.

Not a revival of a typeface. There was never a typeface. These letters were cut
in reverse, by hand, into a hardened steel finishing roll, and every decision in
them was made by a toolmaker protecting that roll from cracking.

```
fonts/HutaKrol[CAST,wdth,wght].ttf     variable, 3 axes, 27 masters
fonts/HutaKrol[CAST,wdth,wght].woff2   same, for the web
fonts/static/*.ttf                     10 named instances
specimen/index.html                    self-contained specimen, opens from file://
research/IDENTIFICATION.md             the verdict and how it was reached
research/MEASUREMENTS.md               the numbers the drawing is built on
tools/                                 the parametric drawing system
```

---

## The verdict, in one line

**Vernacular toolmaker lettering, not a typeface.** ~90% confidence that no
foundry face was involved at any point; high confidence on the 1934–38 dating,
which comes from the mark sequence across twelve plates, not from the beam
alone.

The closest honest relatives are the Prussian railway's *Musterzeichnung IV 44*
(1905) and its descendant DIN 1451 (1931) — cousins, not parents. All three
answer the same question (how do you cut a legible letter into metal that must
survive heat and pressure) and arrive at similar answers independently. DIN 1451
is specifically ruled out: its R has a curved leg where this one is straight, its
K is normally proportioned where this one is 0.575 of cap height, its U is
semicircular where this one is flat-bottomed, and it runs on a constant width
grid where this swings from 0.55 to 0.83.

## The axis that actually matters

Weight is the boring axis. **CAST** is the real one: it is the state of the roll,
not the blackness of the letter.

At `CAST 0` a small sharp cutter on fresh steel gives minimum radii and crisp
terminals. At `CAST 100` the roll is worn: internal radii are five times larger,
terminals are round, strokes have swelled 13%.

Wear is **staged**, because a roll does not lose everything at once:

| stage | what changes | when |
|---|---|---|
| first | outer corners round over, inner angles fill with scale | from CAST 0 |
| second | fine detail dies — the acute shortens and lies down, G's bar pulls back into its bowl, the arrow's head blunts | only after CAST 35 |
| last | the stroke swells | the coarsest effect, late |

The second stage is gated by `wear_late = max(0, (CAST − 35) / 65)` in
`tools/params.py`. A feature that dies should die late, not fade from the first
notch.

**Nothing reflows.** Advance widths are constant along `wght` and `CAST`. A
letter fattens inwards and its outer box stays put, so pulling either slider
never changes line length. Only `wdth` moves the metrics, which is the one axis
where a user expects it to.

---

## What was kept, and what was regularised

A typeface that reproduces every wobble is unusable. One that keeps none is dead.
Here is where each line was drawn, and why.

### Kept

**The narrow K — 0.575 of cap height**, against a normal 0.70. Wes picked this
out of the photo first and he was right: it is the single most identifying thing
in the alphabet. It is **held constant across every axis**. Pull weight to 900,
pull CAST to 100, pull width to 115 — the K stays proportionally as narrow as it
is at Regular. Normalising it would have erased the face.

**The wide A and T — 0.80 and 0.83** against the same 0.70 normal. The A and T
are wide where everything else is narrow, and that lopsidedness is the rhythm of
the original line. The U at 0.58 against the A at 0.81 is a 40% swing. No type
designer with a width grid would ever do that; a toolmaker cutting letters one at
a time would do exactly that.

**The A's asymmetric legs.** The left leg is splayed harder than the right in
every casting where both are legible. Kept as a fixed asymmetry, not randomised.

**The flat-bottomed U.** The bowl is a shallow curve between two near-vertical
stems, not a semicircle. It is what you get when a cutter runs down, across and
up rather than swinging an arc.

**The flat apex of the A.** Not a clip, a machining outcome: a rotating cutter
stalls one radius short of an acute vertex, so truncating it converts one
impossible internal corner into two obtuse ones with a short straight run
between. The flat is sized to the stroke — it is the cutter's footprint — and
the bar sits low at 0.305 cap because a mid-height bar under a wide apex leaves
a thin land of roll surface, grooved on both sides, which is the first thing to
break away. The width and the flat and the low bar are one decision, not three.

**The detached accents.** The acute never touches the O. Two grooves that
approach each other leave a thin land between them, and a thin land under cyclic
load spalls, so the toolmaker left air — about half a stroke of it. The gap is
computed from the stroke, not fixed, because at the black masters a fixed height
welded the acute onto the letter and made a blob of it.

**The rounded joins — promoted into the CAST axis** rather than frozen at one
value. This is the biggest single judgement in the project: the irregularity that
mattered most was not kept as a constant, it was turned into the thing you can
move. Minimum internal radius is a real parameter (`join_radius`), because a
sharp internal corner is a stress riser that cracks the roll and traps scale.

**The feet, cut square to the baseline.** A milling cutter leaves a butt end,
square to the *stroke* — so a diagonal drawn down to the baseline stops on a
slant, and for a long time ours did. The castings do not: plate 03 shows flat,
horizontal feet on the A and the K. Every diagonal now runs *past* the line it
ends on and the glyph is clipped back to it. `A K R V W X Y` and the `✕`.

**A millimetre of hand wander — kept, at a fifth of its measured size.**
±1% of cap in height, ±0.4° of rotation, ±0.6% in letter height.

The important part is that it is **per letter, not per occurrence**. Every `H`
in a line is identical; the `H` and the `A` beside it are not. That is not a
compromise on realism, it is what the medium does: the toolmaker cut each
letter into the face of the roll exactly once, so a letter's wobble is a
property of that letter, and every beam the roll ever stamped carried it
identically. A random jitter would be the lie here. Seeded from the glyph name
so it is the same on every build, and applied to the finished outline so it
cannot touch interpolation.

### Regularised

**The other four fifths of the wander.** After rectification the residual is
±12px on a 270px cap — the letterforms' own vertical wander, not measurement
noise. Reproducing all of it is unusable at text size and reads as a gimmick
within two lines. Reproducing none of it reads as interpolated on a screen.
A fifth is the number.

**Stroke variation, ±5%.** Measured: vertical 0.125, horizontal 0.122, diagonal
0.128 of cap. That is monoline with a spread, and the spread is cutter deflection,
not intent. Flattened to true monoline, with one exception: diagonals keep a +3%
boost (`diag_boost`), because that one is an optical correction a human eye makes
and a monoline cutter does not.

**Per-letter rotation, from ±2° down to ±0.4°.** *Random* rotation is the
cheapest fake-vernacular trick there is: it makes kerning impossible and fools
nobody at 16px. A fixed, per-letter rotation is a different thing, and ±2° was
still too much to read as type. A fifth of it is visible side by side and
invisible in a paragraph, which is the right place to land.

---

## What is invented

**Seven letters. No digits.**

**F · M · Q · V · W · X · Y**

That list was not taken on trust. Every letter was looked for in the plates
before being declared absent, using the per-plate index of legible glyphs at
`lab/research/REFERENCE-PACK-BRIEF.md`. Two entries moved as a result:

- **`6` came off.** Plate 03 reads `1936` and the 6 is legible. Every digit
  0–9 now has a casting behind it.
- **The letter `X` went on.** The `✕` *mark* is evidenced — it is the Roman
  numeral for the production month, October, on the 1934 and 1936 castings —
  but no word on any plate contains a letter X. So the mark is **measured**
  (95 × 81 px on plate 03: cap height, 1.17× as wide, crossing at 53.5%) and
  the letter is the index's own extrapolation from it, "the same crossing
  brought down to cap height and slightly narrowed". Measured skeleton,
  invented letter. Both are true at once, and the specimen says so.

The rules used for the other six: F takes E's arms minus the foot; M is two
stems with a V between them reaching the baseline; Q is O plus a tail that
starts clear of the bowl floor; V, W, Y take the A's splayed stance, its
diagonal angle and its flat cut, now at the top.

**A third category worth naming.** `C`, `Z` and `Ś` appear only on plate 08 —
the same works fifteen years later under its postwar name, where the style has
drifted. Their *shapes* are evidence. Their *proportions* come from the 1930s
stock, because the plate authority order says 08 is good for extra letters and
not for proportion.

The × (U+00D7) and the → (U+2192) are evidenced, and drawn to their own
measurements rather than to type convention.

## Lowercase

**There is none, and that is the decision.**

The lowercase slots hold true small caps — a redraw at x-height with the stroke
compensated 7% so they do not look anaemic beside the capitals, not a shrunk
capital. Figures come with them.

A rolled mill brand is all-caps because a roll face is a scarce, expensive
surface and lowercase buys you nothing on it. Inventing a lowercase would be
fiction dressed as revival. Small caps give you the same utility — a second tier
for setting — without claiming evidence that does not exist.

---

## Three weights in one line

The castings do not carry one weight. Three were cut in separate passes, at
separate times, and they are visibly different in depth:

| tier | what | relative weight |
|---|---|---|
| primary | the mill name — `HUTA KRÓL`, `HK` | 1.00 |
| secondary | profile code, year, works-number digits | 0.6–0.8 |
| hairline | the works-number frame, the month dots, the arrow shaft | 0.3–0.5 |

This is why `pen.cut` takes a per-path width, why the framed digits are drawn at
0.78 stroke, and why the arrow's shaft is a third of the letter stroke and is
the first thing to disappear as the roll wears. Setting everything at one weight
reads flatter than any real mark.

## Two rules the drawing system learned the hard way

**No stroke edge may be exactly tangent to another.** Always overlap, or clear by
a fraction of stroke. The Q's tail originally started dead on the bowl's bottom
centreline, so the tail's upper offset edge landed exactly on the counter floor.
`skia-pathops` resolves coincident edges arbitrarily: at 26 of 27 masters it left
a 3437-unit sliver hole, and at exactly one master it swallowed the counter
entirely, which broke interpolation and stopped the build. Tangency was the cause
of every non-monotone topology bug in this project.

**Never add the same ink twice.** The framed digits began life as rules only,
with the full-size digit added as a *component* at assembly time. When they
started drawing their own digit at 0.82 cap, that component stayed — so every
framed digit carried a second, full-size digit stamped on top of the small one.
The UFO looked right when measured, because a contour count does not include
components. It took measuring the compiled `glyf` table to see four contours
where the source had three.

**Clamp a mitre by the mitre limit alone.** The offset routine also clamped mitre
length by `0.95 × max(segment_in, segment_out)`, which looks prudent. It is
catastrophic. A curve here is a polyline of short chords, so that clamp pulled
every arc vertex in to a fraction of half the stroke while the long straight runs
kept their full offset. Every round letter came out lumpy — rings thin along the
curves with tabs at the middle of each straight side — and raising arc resolution
made it worse, which is the tell. One line.

## The error bar

Rectification is a two-vanishing-point metric homography, from hand-read
landmarks and a focal-length prior of `f ≈ 0.85 × image width`. Under that prior
the two recovered world axes come out **87.4° apart instead of 90°**.

That 2.6° is the honest error bar on every measurement in
`research/MEASUREMENTS.md`. It is stated rather than hidden, and it is why the
width table is quoted to two decimal places and not three.

Automated segmentation of the photograph was tried and abandoned — the relief is
too shallow and the paint too even for any threshold to separate letter from
beam. The landmarks are eye-read off gridded 3× crops. That is less impressive
and more accurate.

---

## Validation

```
variable font   0 FAIL   3 WARN   97 PASS    (fontbakery check-universal)
10 statics      0 FAIL  19 WARN  683 PASS
```

The three remaining warnings, and why each stands:

- `interpolation-issues` — ±1 start-point index on ~14 glyphs whose contours were
  resampled to make them compatible. Visually clean across the whole designspace;
  fixing it would mean giving up the resampling that makes those glyphs
  interpolate at all.
- `missing-avar` — not needed. Masters sit at wght 300/400/900, which already
  makes the weight axis piecewise-linear where it needs to be.
- `overlapping-path-segments` — one duplicate point in `six.sc`, an artefact of
  resampling. Renders correctly everywhere.

`system_profiler SPFontsDataType` reports the static Regular as **Valid: Yes**,
so it genuinely installs rather than merely compiling.

## Building it

```bash
python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
PYTHONPATH=tools ./.venv/bin/python tools/topocheck.py   # gate: must pass first
PYTHONPATH=tools ./.venv/bin/python tools/build.py
PYTHONPATH=tools ./.venv/bin/python tools/specimen.py
```

`topocheck.py` checks contour counts and start-point stability across all 27
masters in a few seconds. Run it before `build.py` — a topology mismatch surfaces
there as one clear line instead of as a `fontmake` abort three minutes in.

### The tools

| file | what it does |
|---|---|
| `params.py` | every measured number, and the axis→parameter mapping |
| `pen.py` | cutter-path offsetting, boolean union, fillets, contour canonicalisation |
| `glyphs.py` | each glyph as the centreline path a cutter would follow |
| `charset.py` | the character set, ligatures with stated reasons, kern classes |
| `compat.py` | contour resampling and start-point alignment for interpolation |
| `topocheck.py` | the pre-build compatibility gate |
| `build.py` | UFOs → designspace → variable font + statics + features |
| `rectify.py` | the perspective correction |
| `overlay.py` | the proof-of-fit image |
| `specimen.py` | the self-contained specimen page |

Glyphs are written as code, not point by point: a glyph is a list of centrelines, and
the outline is what you get by offsetting each one by half the stroke, unioning
them, and running a global fillet pass whose radius is a function of the axes.
Change `stroke` and all 232 glyphs change together.
