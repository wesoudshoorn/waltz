# Working spec for the curves

Read this at the start of every work session, before touching anything. It is the brief, kept here
because a chat forgets and a file does not. Change it only when the brief changes.

## The rule above the others

Wes: *"make the typeface smaller simpler cleaner without changing the core of the typeface"*.
Smaller and cleaner have to be earned. Changing the core is forbidden. If they conflict, the core wins.
Anything a reader would notice is shown (16, 24 and about 120 px, old beside new) before it lands.

## Plan mode

Plan mode can switch itself on in the middle of this task. Expect it. The coordinator has given standing
approval for the queue and does not want a plan for each step.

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
  the place found at the regular weight and width, so the pieces mean the same thing at every master.
  Finding it again at each master let it jump along the tail of `@`, which dented between two widths.
- 96 masters: weight 400 100 200 600 800 900 950 1000, width 100 80 125, RNDS 50 0 60, and XBAR 100
  at RNDS 50. Same contours, same points, same order in all of them.
- Two pieces meet halfway between their handles, so a drawn curve with a long and a short piece is cut
  where both handles are equally long. A bend back of less than 5 degrees does not count as an S.
- The 24 crossbar masters of a letter without a crossbar are copies of its plain masters. Solved on their
  own they borrowed from other neighbours, and broke beam `Ø` and `Ǿ`.
- What a corner does when the arc beside it vanishes is decided for the whole contour, not per master: which arc
  hosts it (`hosts`) and which side shares it. Most masters decide the side; the other side wins only when it is
  clearly smoother, measured at the masters **and between them** (`kink`). Decided per master, the outline changed its
  mind along the way. That one cause was behind every step in `Ø`, where the slash passes through the bowl and arcs
  come and go four times. The referee confirmed this one on `7c3cd5f`.
- At roundness 0 the bowl of `Ø` runs flat into the slash and its last arc is gone. That arc lies on the flat (`rests`).
  It used to fold into the corner, and between roundness 0 and 50 that bent the bowl into a hard corner beside the slash.
  The rule holds at every master where the arc is gone, or at none (`Ø`, `Ǿ`, beam `Ø`: confirmed by the referee on `2bfce23`, no setting left with a hard corner).
- A shared corner is cut halfway. Two cleverer places were tried: each cured narrow `Ø` at one weight and broke it at
  another.
- What vanishes lies down along its neighbour instead of shrinking to a point. A short slope lies on the straight beside
  it (`slopes`); a straight that carries an arc on lies along the end of that arc (`flats`). Only next to a master that
  draws it, and never across an arc drawn one or two masters away. Plain `Ą` needs one, its wide second form needs two:
  with one rule for both, one of them always had a nib. So the letter takes the one whose outline turns least between
  the masters (`turning`).
- A straight laid along an arc stays within half a unit of it, and takes its length from a master that differs in two ways
  at most. Without the first limit the bowl of `Ç` and `Ģ` sloped above the cedilla. Without the second, narrow `Ǿ` had a nick.
- One straight edge stays one edge. The leg of two `Ą` forms was cut in two at the crossbar masters alone. The build mirrors
  the crossbar, so at Crossbar -100 the outline folded over itself and a white crack ran through the tail.
- Two strokes that cross back and forth within ten units cross once. The specks between put a nib on `&`.
- A fix for one setting is checked along the whole range before the next one starts: every weight and width, roundness 10,
  25 and 40 as well, Crossbar -100, -50, 50 and 100, and a search for places where an outline crosses itself. Both nicks
  moved once, and the crack in `Ą` was missed because every scan stood at Crossbar 0.
- A stretch of two units that hardly turns is one point. Rounded piece by piece it becomes a step.
- Masters are matched by the **name** of each edge. An edge that is hidden at one master keeps its
  place with no length. A contour with no common order stops the build. No donor master, no quiet
  replacement by a polygon.
- Fold limit is a fixed 15 units. Tied to stroke width, names flip between weights.
- Notches where bowls meet round evenly. Approved from weight 200 up. Below it the rounding grows to a whole facet
  at weight 100 in `8` and `3`, as 0.89 has it; with half a facet their waist came to a point. `Ø`, `Ǿ` and the bars of
  `₿` get it too, or a corner shows at the crossing. No other letter: for a day every letter had it, and the thin crotches
  of `B 6 9 Œ @ R Q` were up to 9 units blunter than in 0.89.
  Two exceptions, both read off 0.89. The `8` at roundness 60, from width 100 up, has half a facet: 0.89 has a sharp waist
  there, and the wide one stood 9 units away. The tail of a thin `Q` gets three quarters: half left a corner of 1.6 units,
  a whole one was 3 units too round (both fixed, unverified).
  Drawn curves that cross (`& ∞`, the marks) do not: they use the edge length the drawing has there.

## The eye decides, the numbers inform

Wes, 25 December 2026, on the small ledges in 0.88, all 11 cases: clean shapes. The ledges are rubbish and
the new `J` is much better. So `{ } £ ₹ ẞ Ø J` keep the curves' version. Restore nothing to match 0.88.

**A nick is a defect at any size.** Wes, 25 December 2026: a nick or jag the rebuild introduces that 0.89 does not
have is a defect, regardless of its unit count. Smoothness and magnitude are different things, and only one of
them was being measured. `nicks.py` looks for the other one. Look at its list in pictures: many entries are in the
drawing too, or in 0.89 at another spot.

**Accepted, not defects.** These sit further from the direct drawing than 0.88, and stay as they are. A
cleaner shape does not lose to a distance once the designer has looked at both and chosen. Do not reopen
them on the strength of a number; only a new look by the designer reopens them.

| Glyph | Units further than 0.88 | What you see |
|---|---|---|
| `£` | 17.5 | 0.88 breaks the foot into two steps between masters. Ours is one corner |
| `₹` | 8.9 | 0.88 has a dent in the end of the arm. Ours has none |
| `{ }` | 8.3 | 0.88 has a step in the point. Ours is even |
| `®` | 8.1 | Outer corner of the R rounder, like its inside. Not one of the 11 cases |
| `§` | 7.3 | The long curve runs smooth. Not one of the 11 cases |

An accepted difference and a tolerated defect are not the same. `®` and `§` are on this list because the same shape
is drawn in another way: rounder, or as one curve instead of short lines. Nothing is broken. A nick is never on this
list. Narrow `Ø` and `Ą` once were, as "small nicks we live with". That was a tolerated defect under another name.
The referee confirmed on `7c3cd5f` that the steps in `Ø` are gone, and the nib of `Ą` at 1000/117. It found two others there:
the crack and a nib at 450 and 475/80 in `Ą`, and a hard corner in `Ø`. It confirmed on `2bfce23` that those are gone, and
so are the nib of `&`, the nick of `Ǿ`, the slope above the cedilla and the blunt crotches.

The same goes for every fault the builder closes: it reads "fixed, unverified" here until the referee has inspected that
exact commit. Only the referee's result changes the wording.

Open: at weight 150 the tip of a counter in `§` has a small double point. The drawing does not have it; 0.89 has two
bumps near it. That one is a nick, not a difference in drawing, so the row above does not cover it.

It works both ways. On `⑳` geometry once won over looking, and that was wrong.

## Three references

Judge a difference by three drawings: the curves, the published font, and the generator drawn directly
at that setting. The published font is not the truth.

- Curves further from the direct drawing: our fault. Fix it.
- Published font further: its fault. The curve may correct it, and the report says so.
- Look at interpolated settings too, not only masters. That is what people see.
- `sort.py` looks only where two fonts disagree. `truth.py` measures each font against the drawing, so it
  also finds places where both are wrong. Look at a picture before calling a miss correct: barred `Į`
  was once excused from its numbers alone, and its foot was really ours to fix.
- `truth.py` takes the worst of a whole glyph, so an old fault hides a new one. `local.py` compares spot by
  spot. Measure finished builds, not trial fonts: `№` was listed as 10 units off for a day, and only the
  trial font had that.
- Look along **every** axis. `measure.py` once skipped the crossbar for all letters but `A E F H`, so it missed
  37 units in beam `Ø`. The letter was in its list, with 19 units, and that read as the fix that was meant.
  A letter you are fixing is checked against the drawing, not only against the font before.
- Between two widths a whole half of a letter can sit beside the drawing. Then judge a detail by its place in
  the letter: the notch of `Œ` stays 546 units from the right edge in the drawing, 540 to 546 in the
  curves, and slides to 781 in 0.88.
- The harness worker's findings are a second opinion. If one flags a deliberate correction, say so.

## Build traps

- A fresh `WW_WORK` folder for any result that is reported. `WW_CACHE=1` only while working.
- The curve step comes after the polygon loop in `build.py` and before `kinsert`. It skips assignment,
  warp and the 0.19 culling of the polygon route.
- No inferred movements (IUP). They make the web font bigger, and must never come before sharing,
  slant or the K packer.
- Plain arithmetic only in `outline.py`; library dot products round differently per machine.
- Kerning is made new in every build: `build.py` calls `compile_pairs`, which measures the finished curves. It is
  never carried over. The rules in `spacing.py` are those of 0.89, unchanged. So nobody has to run it by hand, but the
  result has to be compared and looked at after any shape change.
- `k-web.py` needs unmoved parts in Ķ, and the page code needs a contour to end on the outline.
- `curves.cjs` patches `dist/geometry.js` and `dist/punctuation.js` by exact text and stops with
  "patch target moved" when they change.
- After a local build: `git checkout dist development-display/generated.json`.

## Must hold

Identical topology at 96 masters. Same bytes on Linux and macOS, Intel and ARM (`build.sha256`).
Kerning, features, alternates, frames, ligatures, mono, widths, names, licence text, `fsType` 0.

Flat cuts, added on 26 December 2026 because the designer wants a switch for each letter: `ss14` is K and Ķ, `ss15` is X.
`ss13` stays as both together, for pages that already use it. The three share one list of rules in `build.py` and stand
before `ss12`, or a flat letter gets no mono form. `build.py` stops when 14 and 15 together are not 13, and
`test-features.py` shapes every combination in every webfont. No outline changed for this.

## The merge with the symbol branch: done, 25 December 2026

Both sides of `build.py` were kept and everything was built fresh. At all 96 masters the 20 forms of the ten
symbols match the symbol branch and the other 953 glyphs match this one. If the symbol branch changes again
since (`⑭` did, on this branch: see below), merge its source and repeat every step below. Never carry its built files over.

`⑭` has changed here since. At 1000/80 its digits had been made 10% smaller. They are 460 units tall again, as in 0.89.
Only taking the shrink out is not enough: the digits then keep growing and run into the ring from weight 960. 0.89 never
showed that, because its build reused the 950 drawing there. So the digits now stop growing just before 950. Nothing is
narrowed on purpose, but the pair is 536 units wide and 0.89 had 544: `test-symbols.cjs` wants 5 units of room before the
corners are rounded, and stopping at exactly 950 leaves 2. A pair narrowed by 15% was on the branch for a day; nobody had
asked for it, and it is out.

`⑫ ⑮ ⑰` get the same treatment, chosen on 26 December 2026 from a picture of the whole set. They stood at 428, 428 and 444
units beside neighbours of 460. With only the shrink out they run into the ring too, from about weight 975 (`⑰` from 990).
Now all of `⑩` to `⑳` stand 460 tall at 1000/80, with strokes 3% (`⑫ ⑮`) and 7% (`⑰`) thinner than before. Measured
in the built font: `⑫ ⑮` are 491 wide with 16.1 units of room to the ring, `⑰` 490 with 15.1 (0.89: 540, 540 and 512).
The mono forms are 424 to 426 tall.

`⑳` was the tightest of the set: 5.0 units of room at 600/80, mono 4.7, and below 96 px its `0` read as touching the ring.
Its digits are 2% narrower from weight 600 to 900 at width 80, with their full height. It now has 10.6 units there and mono 9.8,
as much as `⑬` and `⑰` (fixed, unverified).

## The release: staged as 0.90, not published

The font, webfonts, ZIP, kerning tables, page shell and README are 0.90. It is the checked merge: only the
version in the `head` and `name` tables differs. The web font is 587,908 bytes, 40.3% below 0.89.
`check-pairs.cjs` now pins FO at 111 and OV at 142; the curves moved both by one unit.

Any change to an outline after this means: `build.py` in a new `WW_WORK` folder, `ui-font.py`, `web-release.py`,
`catalogue_data.py`, `pair_profiles.py`, `k-web.py`, `shell.py`, the new hash in `build.sha256`, a push, and the
posters and beam files from the CI artifact. The version stays 0.90 until it is published.

Publishing is `release.py publish`, a merge into `main` and a deploy. It waits for the referee and for the
ARM Mac in CI. Until `published.sha256` lists 0.90, `scripts/check.py` and "Same glyphs as the release" may
fail on this branch. That is correct; do not loosen them.

## Why the 238-point O was not an afternoon's job

The O alone is easy, and it is now 40 points. But the generator turns every arc into short straight
lines before it draws. The curves had to be rebuilt before that step, with the same points in the same
order at 96 masters. The hard part is letters where strokes meet, because edges appear and vanish as the
weight changes.

## Heavy weights are drawn differently, on purpose

Between 400 and 800 a stroke grows 1.25 units per 100 of weight. Above 800 it grows 4 units per 100. Symbols are drawn to
fixed points, so above 800 their gaps close and their angles shift. The designer noticed this in nine glyphs on
26 December 2026. All nine are 0.89's shapes, the same or within 2 to 4 units. It is how the typeface works, not a defect.

## Nine symbols redrawn, 26 December 2026

The designer then asked for them to be redrawn, although 0.89 has the same shapes (issue #15). This is design, not repair:
a difference from 0.89 in these glyphs is meant. The referee has to declare them.

| Glyph | What changed |
|---|---|
| `~` `≈` | Two equal turns with a short straight between them. The inside of a turn is round at every weight. When the stroke gets thick for its width the sign widens, so the stroke never has to stop growing. `≈` is the same wave twice, a little flatter, with the same stroke |
| `₩` | Flat feet and top, as on the `W`. Bars closer to the middle. Above 400 the outer stems take most of the new weight and the sign widens with them, so it keeps up with the digits and its holes stay open |
| `×` `✕` | The arms keep one direction and one height at every weight. `×` joins in its middle, `✕` above it, as before |
| `,` `;` | The tail leaves the dot along its edge. No nub when thin, no keyhole when black. Near weight 100 the dot stays 4.4 units wide, or the comma reads as a slash |
| `₺` | Stem and bowl are one stroke. Both bars cross the stem and stand out on the left by the same length. Gains weight up to 1000 |
| `ƒ` | A straight stem with the same quarter turn at head and foot. The foot stands 120 units below the baseline: ending on it, the sign read as a plain f. Gains weight up to 1000 |
| `$` | **Candidate, waits for the designer.** The bar stands in the middle of the S, so both holes are equal at every weight and width and no longer swap between 900 and 1000. Above 850 its strokes grow slower than those of the letters, and the S widens with them. This replaces the narrow correction of 0.90 (issue #16) |

`X`, its flat cut in set 13 and the quote marks did not change.

A second look on the same day found faults in the first redraw, all from fixing one thing and not measuring the next: `~` was
thinner than in 0.89 at width 80, `~ ₺ ƒ` stood still above 800, `ƒ` had lost its descender, the thin comma its head, and the
mono `✕` its room (10 units at 800/80). So a redrawn sign is measured at 400, 800 and 1000, at widths 80, 100 and 125, beside
the `L`, and its mono form against the edge of the cell.

## Overshoot, 31 December 2026 (Display 0.93)

Round tops and feet run past the cap line and the baseline. `reach()` in `dist/geometry.js` gives the amount from the
shape: the share of the width the outer edge still covers two units inside the line, 0 at 55% and the full 1.5 units
of the engine (15 of the font) at 30%. `display-forms.js` asks for it for letters and digits only (`o.overshoot`);
signs, ring digits and fractions do not get it. `glyph()` returns `rise` and `fall` so that marks can allow for it.

What it cost to learn:

- **Whole font units.** The amount is rounded to a tenth of an engine unit. With halves, two arcs that meet at the
  foot were rounded in different directions and left a step of one unit in `U` and `Ų`. A tenth is also a whole step
  of the grid the strokes are merged on, so marks stay where they were to the last digit.
- **Arcs keep their radius.** The straight beside the arc takes up the overshoot. A changed radius changes the stroke
  where it turns, and the counter with it.
- **A terminal moves with its arc.** The top of `2` and the hook of `J` start a straight later; their cut keeps its
  angle only when the start moves by the same amount. Add the overshoot after any limit on the start, not inside it: `J` caps
  its start at 74, and with the overshoot inside the cap the hook ended level and square at width 100, roundness 10
  to 50. The referee's `jags` found it; no scan here did, because the end had moved less than the overshoot.
- **Marks stay level, tails follow.** Accents are placed from the top of the letter less `rise`. The ogonek and the
  cedilla start from the foot plus `fall`, and the ogonek looks for the foot at that height: at a fixed height it
  slid some 30 units sideways.
- **`Ø` and `Ǿ` are exempt.** With a ring 1 unit taller the rounding at the tips of their counters switches between
  two cases, by up to 83 units at 600/80/50. The slash runs past both lines anyway. `Oslash*` are byte for byte 0.92.
- **A change at one roundness moves the others a little.** `Q` and `Œ` are drawn the same as before at roundness 0
  and still came out a unit different there, with a jag each. The masters were the same. The movements were not:
  each is what a master lacks after the ones before it, and those had changed.
- **Half a unit goes where the arithmetic falls.** The font library rounds each movement as it is solved, in
  floating point, so an exact half lands on 2.4999 or 2.5001 and two neighbours part by a whole unit. Where a handle
  is two or three units long that is a corner of up to 45 degrees. `level()` in `outline.py` solves the outside of
  `Q` and `Œ` again: a half goes the way its nearest neighbour went, and up when there is none (the rule of `settle()`
  without its exception for roundness). Also tried: always up, always down, towards zero, away from zero,
  towards the middle of the letter. None was better on both letters. The counters are left alone, so the two letters still share one.
- **A handle under two units has no direction of its own.** At the 900 masters, roundness 0, the last handle of the
  bowl of `Q` is 1.7 units long and was rounded 45 degrees off the curve into the tail. 0.92 has that corner too. For
  `Q` alone (`RULES`, `joins`) such a handle follows the long one across the join: six master points moved by one
  unit. As a rule for every letter it would move over a thousand places in more than forty glyphs, nearly all of them
  cedillas and ogoneks. Not done.
- **A notch cannot close through odd numbers.** Where the O of `Œ` meets the E, roundness 0, the notch is 20 units deep
  at weight 100, 10 at 200, 2 at 400, 1 at 600 and gone at 800. A master between two others also moves the ones
  beyond it, by half its movement at the next. So a point one unit off the line at 400 and on it at 600 needs half
  a unit at 800, and no rounding rule holds the line level: every one left it half a unit high or low somewhere, and
  between 600 and 800 the cap line carried a tick. For `Œ` alone (`RULES`, `level`) a dip of two units or less in a
  level line is level: 36 master points, at weights 400 and 600. The notch now closes at 400 and both lines are exactly
  level from there up. The drawing in `accents.js` still has the two units; the font does not.
- **The scan passing is not the measure.** With the masters corrected and the rounding left alone, `nicks.py` was clean
  and the join of `Q` turned 45 degrees at weight 950, worse than 0.92. Measure the turn at the join against the
  outline solved without rounding, over every weight.

Checked against 0.92 with `compare-fonts.py` (31 glyph records differ), `refit/crossbar.py` (none), `refit/nicks.py`
at 264 settings (only the `Aogonek…mono` entries that 0.92 lists against itself) and `refit/measure.py` at 300 random
places and the masters (nothing further than the overshoot itself, worst 14.2 units in `Œ`; run before the two fixes
above, which move points by one or two units). `Q` and `Œ` were scanned again at 9,990 settings, crossbar included:
none for either. Where the bowl of `Q` meets its tail the outline turns at most 20 degrees at
roundness 0, against 38 in 0.92.

The referee ran on 1 January 2027, on Linux, with its self-test not finished (the cases done behaved as expected).
`jags` against 0.92, all glyphs: `J` (the hook end above, fixed: the cut now has 0.92's slope within half a degree at
147 settings, and only `J` differs from the build before), the notch of `Œ` (in 0.92 too, shallower now) and the
corner where the ogonek leaves `Ų` (moved down with the bowl). `release-check` passed. `check` fails the same rows
for 0.92 and 0.93. Left open, low: at weights 850 to 950 and roundness 50 to 60 the outlines of `S 3 8 9` step back
0.25 to 0.5 units along their own line, with no sideways movement, as `O` and `0` do in 0.92; `Œ`, `Q`, `6` and the
beam `2` and `8` have fewer of these than before.

## What may be claimed

About 40% smaller, with several faults fixed. Not "more accurate". Not "same fidelity" either while the
referee still lists visible faults: a median hides a single bad spot.

## Next step after the release

Turn the ten symbols into curves too. They are the last polygons. They hold about 3,400 of the
26,530 points, which is the largest saving left. The saving itself is not measured yet.

## Known leftovers

- The README's 0.89 notes, as released, say that the closest kerned pair stands 77 units apart. That was the next pair
  down: `collision-scan.py` gives 73.2 for the released 0.89 font, and the same for 0.90. So 73.2 is not a change.
- On 25 December 2026 the CI job "Build the release files" ran past its 25 minutes once, in the font build step. The run
  before took 5 minutes and the second attempt passed. Cause unknown. If it happens again, find out why; do not switch the job off.
- Between masters both fonts stray from the direct drawing, by up to about 75 units in the worst tips
  (`?`, `Ø`, beam `Ø`). A slash that slides from an arc to a straight does not move in a straight line,
  and there is no master at that moment. More masters would fix it and would make the file bigger.
- `Œ`: the notch at the bottom is up to 11 to 13 units deeper than in the drawing. Only between two roundness masters;
  at the masters it is right. It is as deep as in 0.89, within 2 units. A master for it is ruled out, so this waits for
  the designer to accept it (issue #5).
- `6` at 1000/125/0 and `9` at 1000/100/0 have a wave of 1 to 2 units beside the rounded notch.
- `₿`: its counters wobbled by 0.8 unit at 850/100, because the font stores movements in whole units and exact halves went
  different ways. In its counters a half now follows its nearest neighbour (`settle`; fixed, unverified). Tried on `Ø` as
  well, and rounding all halves up too: both added as many small spots as they removed, so `Ø` keeps the plain rounding.
- `Ø` family: 14 small spots of 1.0 to 1.3 units were new in `2bfce23`. Nine are the tight crossing corner, within 3 degrees
  of what `7c3cd5f` had. Five are at weight 800, width 100 to 112, roundness 0 and 10, where two points that share a place
  end up half a unit apart. That is as fine as the format goes. The crossing corner itself is the designer's call.
- `Ą` at 200/125 has a nib of half a unit where the leg meets the tail: a corner of 3 units, rounded to whole units.
  0.89 has two there.
- In `Ø`, `Ǿ` and beam `Ø` the crossing of slash and bowl is 2 to 3 units tighter than in 0.89, in both rebuilds. That is the
  designer's call. This file once called every "new point" there a corner that the drawing has too. That was wrong: the hard
  corner at roundness 10 to 25 came from the build.
- The font stores movements in whole units. Halfway between, two points that share a place can end up one unit apart.
  0.89 has these too, at other settings (`Ø` 850/100/60 and `Ǿ` 925/100/60 now). Rounding halves up instead of to even
  removes most of them for about 1% more data, and moves every glyph by up to a unit. Not done.
- `Œ` 5.1 and `ẞ` 5.0 at 433 settings. At 2,812 settings `Œ` has 16.0 at weight 875, width 90, roundness 25:
  that is the half letter above, and a notch that shrinks faster in the drawing.
- `Ç Ģ Ş` have a small stub inside the bowl at the thinnest weight. The drawing has it, and so has 0.88: the
  mark starts higher than the thin bar is thick. Removing it changes the drawing, so it is a choice.
- `2` and `₿` stray between masters in both fonts, by up to 43 and 34 units.
- `Œ` at roundness 0, between weights 200 and 400: the notch is up to one unit shallower than in 0.92, because it now
  closes at 400. Whether it should close there, or the joint be drawn without it, is the designer's call (issue #5).
- `Q` at roundness 0, weight 950: a bump of about a unit where the tail leaves the bowl, the same in 0.92 and 0.93.
- `nicks.py` lists `Aogonek…mono` at 850/100 and 925/90 for 0.93. It lists the same when 0.92 is compared with itself.
