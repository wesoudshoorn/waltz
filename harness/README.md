# The referee

Is this build the same typeface as release 0.88, and how much smaller is it?
**New here? Read [SPEC.md](SPEC.md) first.** It has the setup from a fresh clone, the rules, and how
to read the output.

```sh
harness/check path/to/WaltzWork-Display.ttf          # quick
harness/check path/to/WaltzWork-Display.ttf --full   # every glyph, more positions
harness/inspect path/to/WaltzWork-Display.ttf        # every changed glyph, old beside new, worst first
harness/jags NEW.ttf --against OLD.ttf --out x.json  # new nicks and steps the old build does not have
harness/selftest                                     # plants defects, checks each is caught
```

Exit 0 pass, 1 fail, 2 the referee could not judge (not a pass). The report lands in
`harness/out/<file>-<mode>/`: `report.html`, `report.txt`, `report.json`, `pictures/`.

Needs Python 3.11 to 3.13, node and a C compiler. The first run installs pinned libraries.
`dist/` must hold the 0.88 ZIP.

## What decides pass or fail

Shipped 0.88, checked against checksums written into `referee/reference.py`.

| Area | Default limit |
|---|---|
| Outlines, at the 96 masters and between them | 2 font units |
| Advances, kerning | 1 unit |
| Features, alternates, frames, ligatures, mono, hand setting | identical behaviour |
| Names, licence records, `fsType`, metrics, axes, character map | identical |
| Crossings, contour direction, counters, kinks, collisions | nothing new |
| Pixels at 12, 17, 22.4, 48, 96px | what the outline limit could cause |

Each glyph at each position is a **match**, a **correction**, a **defect kept** or a **regression**.

A correction is only possible where 0.88 is proven wrong. That list is `referee/register.py`.
Being closer to the drawing anywhere else is still a regression.

**0.88's own defects fail by default.** A build that simply reproduces 0.88 fails until they are
fixed. Pass `--accept-known-defects` to judge only for sameness.

## Changes you made on purpose

The referee cannot know what you meant. Tell it:

- `--redrawn symbols` (or names): new drawings for the ten symbols 0.88 got wrong, below width 100.
- `--declared declared/<file>.json`: a written list of intentional changes, by glyph and region.

Inside a declared region it still checks advances, parts, counters (including one all but closed),
collisions and doubled-back edges. **The shape itself is not judged**: a part of the wrong size or
in the wrong place passes if nothing else changes. Outside the region, 0.88 still rules.

## Inspection

`harness/inspect` gives no pass or fail. It renders every distinct change and proposes a reading.
`--looked notes.json` adds what a person saw, and that outranks the proposal. `--curved file.json`
(the output of the curve builder's `measure.py --json`) sorts those glyphs into match, regression
and correction.

For every fault it also searches weight, width, roundness and XBAR for the setting where the
fault is worst, draws it there, and says whether 0.88 does the same. That goes into `faults.csv`
and `faults.json` next to `index.html`.

## The direct drawing is a diagnostic

`harness/source/` is a frozen copy of the drawing programs. The report shows three distances
(candidate to 0.88, 0.88 to drawing, candidate to drawing). The drawing never passes or fails
anything: 0.88 itself misses it by more than 2 units across much of the design space.

## Reading a finding

A large number is not always a visible problem. Each finding says whether the whole glyph changed
size or the shape itself changed, how much pixels change at 17px and 48px, and has a picture.

## Flags

`--max-dev`, `--max-advance`, `--max-kern`, `--source-tolerance`, `--between-tolerance`,
`--defect-over`, `--pixel-slack`, `--max-kink`, `--max-wiggle`, `--min-saving`, `--new-version`,
`--accept-known-defects`, `--redrawn`, `--declared`, `--glyphs a,b`. See `harness/check --help`.

## Limits

- Quick mode checks 191 of 1,062 glyphs. Damage elsewhere is only caught by `--full`.
- Between masters it samples. A change narrower than the sample spacing is found only if the
  candidate's own variation data peaks there, and only the first 24 such peaks (96 in full mode).
- Shared helper shapes (`part###`, `shared###`) are judged through the glyphs that use them.
- A doubled-back edge of a quarter unit fails the integrity check. It is invisible; it is a
  construction fault all the same.
- Where the width floor stops any check against the drawing, a change inside 8's or Beam 8's
  defective half is reported as unverified, not failed, as long as it is a plain blend of the
  candidate's own masters and no farther from the drawing than 0.88. Judge those by eye.
- K, Ķ, the number frames and `.notdef` have no drawing, so nothing there can be a correction.
- The library that merges overlapping shapes can silently drop most of a letter when an outline
  crosses itself by a hair. Every merge is now checked and retried on a 1/16 unit grid
  (`visible()` in `referee/geometry.py`; retries are logged in `.cache/union-retries.log`).
- The report's "likely cause" cannot tell point pairing from a radius clamp.
- No true fix of 8 or Beam 8 exists yet, so their correction path is only tested for rejection.
- Results are the same run to run on one machine. Not yet compared across machines.
