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
- Masters are matched by the **name** of each edge. An edge that is hidden at one master keeps its
  place with no length. A contour with no common order stops the build. No donor master, no quiet
  replacement by a polygon.
- Fold limit is a fixed 15 units. Tied to stroke width, names flip between weights.
- Notches where bowls meet round evenly. Approved, on condition of the render in the first section.
  Drawn curves that cross (`& ∞`, the marks) do not: they use the edge length the drawing has there.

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

## The merge with the symbol branch

Not before Wes has said yes to the notches. `build.py` and `build.sha256` conflict, and they already do
between `main` and `wesoudshoorn/symbol-clearance` without this branch.

1. In `build.py` keep both sides: the flat X lines from `main`, and the symbol branch's changed
   `print('Compatible outlines ready'...)` line. The curve step after the loop stays as it is.
2. Build everything **fresh**, in a new `WW_WORK` folder. No finished symbol files are carried over.
3. Record the hash of that new font in `build.sha256`. Neither branch's old hash is right.
4. Check at all 96 masters: the ten symbols match a fresh build of the symbol branch, all other glyphs
   match this branch. A trial on 25 December 2026 gave 20 and 953 glyphs, no differences.

Then, in this order: the two `check-pairs.cjs` numbers below, then the release.

MERGED
Quote the merged number at the release, measured again on the real build.

## At the release

- Run every step of the "Build the release files" job, then `shell.py`.
- `check-pairs.cjs` pins two numbers that the curves move by one unit: FO 112 to 111, OV 143 to 142.
  Change them together with `dist/spacing-data.js`, not before.
- Until then "Same glyphs as the release" and "The committed files are the ones this build makes" fail
  on this branch. That is correct; do not loosen them.

## Why the 238-point O was not an afternoon's job

The O alone is easy, and it is now 40 points. But the generator turns every arc into short straight
lines before it draws. The curves had to be rebuilt before that step, with the same points in the same
order at 96 masters. The hard part is letters where strokes meet, because edges appear and vanish as the
weight changes.

## What may be claimed

About 40% smaller, with several faults fixed. Not "more accurate". Not "same fidelity" either while the
referee still lists visible faults: a median hides a single bad spot.

## Next step after the merge

Turn the ten symbols into curves too. They are the last polygons. After the merge they hold 3,373 of the
26,524 points, which is the largest saving left. It should bring the web font back under 590,000 bytes;
that takes 2.7 KB. The saving itself is not measured yet.

## Known leftovers

- Between masters both fonts stray from the direct drawing, by up to about 75 units in the worst tips
  (`?`, `Ø`, beam `Ø`). A slash that slides from an arc to a straight does not move in a straight line,
  and there is no master at that moment. More masters would fix it and would make the file bigger.
- Spots where the finished font is more than 5 units further from the drawing than 0.88, at 433 settings:
  `£` 17.5, `₹` 8.9, `{ }` 8.3, `®` 8.1, `§` 7.3, `Ą` 5.4, `Œ` 5.1. `ẞ` is at 5.0.
- `Ç Ģ Ş` have a small stub inside the bowl at the thinnest weight. The drawing has it, and so has 0.88: the
  mark starts higher than the thin bar is thick. Removing it changes the drawing, so it is a choice.
- `2` and `₿` stray between masters in both fonts, by up to 43 and 34 units.
