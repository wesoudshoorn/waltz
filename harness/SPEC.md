# Referee specification

**Read this at the start of every turn.** It outlives context compaction.

## The job

A **glyph-by-glyph visual inspection of `refit` against 0.88**, ranked worst first, rendered,
not tabulated, with the same three-category sorting. **Current version: `d5a8b27`** (0.90, staged). Now: the whole-font jag sweep, then inspect the
builder's next push. Ruled defects going back to the builder: waist pinch on `8` and `3` at thin
weights, beam `Ø` and `Ą` worse in `fd0098a` than `536477e`; `⑭` shrink to be undone (approved).

The damage-case proof (`harness/selftest`) stays. If forced to choose, the inspection comes first.

For the builder, every fault must carry:
- **The exact setting**: weight, width, roundness, XBAR. The most important field. Most faults
  only show between masters.
- **A picture** at its worst setting.
- **Whether 0.88 has the same fault.** This stops someone "fixing" the original's shape or
  copying a defect to match a number.

Same treatment for the list of **small construction faults** (38 in the 4a500a9 pass).
`J` / `Ņ` pictures go somewhere Wes can find them.

## Where things are (paths from this `harness/` folder)

- Candidate font (CI run 51807108453, matches the recorded sha):
  `../../cifd/release-files/WaltzWork-Display.ttf`
- Output: `out/refitfd/` (`index.html`, `faults.csv`). Last pass, for comparison:
  `out/refit536/inspection.json`.
- Eye verdicts: `../../inspect/looked_fd.json` (last pass `looked536.json`). Contact sheets:
  `../../inspect/sheetsfd.py`. What changed between builds: `../../inspect/changed_fd.json`.
- Run: `./inspect FONT --out out/refitfd --looked ... --curved auto --previous out/refit536/inspection.json`
- Delete `out/refitfd/pinned-*.json` and `measured-*.json` when measuring logic changes.
- Page for the report: `../../../artifacts/curves-inspection/index.html` (`--embed`), under 8 MB.

## Status, 25 December

- `536477e` inspection done: 8 visible faults, 11 for Wes, 72 too small to see, 7 where 0.88
  is wrong. Page, `faults.csv` and pictures: `../../../artifacts/curves-inspection/`.
- Merge bug fixed (`visible()` now checks every merge; selftest case `merge`).
- Next, if asked: move the reference to 0.89.

Traps:
- **A shared offset fools absolute comparison.** Both fonts can sit beside the drawing (`Œ` at
  width 90: right side 24 units). The font that moved a feature with the edge then looks wrong
  and the one that left it behind looks right. `geometry.aligned()` reads the drawing from the
  letter's edge; selftest case `offset`. This produced a false 27-unit finding on 536477e.
- Close-ups are **grey 0.88, red new, green direct drawing**. Check before judging from one.
- Eye verdicts are keyed by glyph name in `looked536.json`. `verdicts536.py` picks cards by
  number from an unsorted run; never re-run it on a page that already used verdicts.
- "Does 0.88 have it" compares the same spot. A bump that only moved reads as "No"; check it.

## Standing rule: the designer's ruling beats the number

**When the eye and the number disagree on a shape the designer has ruled on, the ruling wins.**
Keep reporting the number. Do not fail the build on it, and do not list it as a regression or
as an open question.

Ruled so far (Wes, 25 December 2026): **clean shapes win**, the small ledges go.
`{ }` `£` `₹` `ẞ` `Ø` `J` (all 11 ledge cases) are accepted design. The same covers `®` `§` `Ą`
and narrow `Ø` being further from the direct drawing than 0.88.
This covers the shape that was ruled on, not a new fault in the same letter.

## Standing rule: no new jagged edges

**Any nick, step or jag the rebuild introduces that 0.89 does not have is a defect. It gets fixed
however small the number is** (Wes, 25 December 2026). Never "accepted", never "too small to see".
A nick is not a "clean shape", so the ruling above does not cover it.

Check: `./jags CANDIDATE.ttf --against 0.89.ttf --out FILE.json` (selftest case `jag`). It also
flags deliberate cleanups whose corner moved, so look at every hit, old beside new, filled.

## The order of every report (adopted by the Conductor, 26 December 2026)

Distance buried what Wes saw at once, twice, and once raised a false alarm.

1. **Exposure:** A-Z, 0-9 and punctuation at the settings people start on (Playground 750/100/50,
   and 400), before other settings, rare symbols, alternates and mono forms.
2. **Smoothness:** new nicks and steps.
3. **Character:** joins and terminals sharper or softer than the release. Say whether it shows at
   17px and 32px. `jags` only sees sharper.
4. **Distance:** printed as a diagnostic. It never ranks.

`jags` writes its report in this order (`referee/jagsreport.py`), with the caveat printed on it:
**it also flags deliberate cleanups, so every hit needs an eye.**
Judge shapes filled, and in the browser with the web fonts the site serves, not from outlines.

## Where the builds are

- 0.90 preview: https://font-090-waltz-work.w-oudshoorn.workers.dev (a Cloudflare preview version of
  `refit` `d5a8b27`, files byte-identical to the repo's `dist/`). Production is 0.89.
- Release to compare against: `../../rel089/WaltzWork-Display.ttf`. Latest CI font: `../../cid5/`.
- Sweep: `./jags ../../cid5/release-files/WaltzWork-Display.ttf --against ../../rel089/WaltzWork-Display.ttf --out out/jags-all.json`
  (about 35 minutes; report lands in `out/jags-all/`).

## Decisions from the Conductor (25 December 2026)

- **Move the reference to 0.89, but only after both candidates are judged against 0.88.**
- **Beam `O` stays a regression** until 0.88 is proven wrong there against the direct drawing,
  with a number. "I think the old one is wrong" is not proof.
- `J` is ruled (above). `Ņ` forms have no ruling needed so far; report movement in units.
- **`⑭` question, symbol branch:** digits in `⑫ ⑮ ⑰ ⑳` look smaller or narrower than `⑭`.
  Say how confident, at which settings. If real, `⑭` is revisited before the merge.
- Hairline doubled-back edges also in a plain rebuild of `main` are pre-existing: keep them listed.

## Rules (counter-intuitive, so they get dropped)

1. **Gate on 0.88, never on the construction.** 0.88 already differs from the direct
   drawing by more than 2 FU across 79.74% of W slider positions and 52.88% of poster caps
   and digits. A construction gate fails everything.
2. **Three distances, three categories.** Report candidate-vs-0.88, candidate-vs-direct and
   0.88-vs-direct. They need not agree. Categories: match, regression, correction.
   **Correction** only where 0.88 is *specifically established* as defective, not wherever
   the candidate is closer to the drawing.
3. **Interpolated positions are first-class.** Masters passing while midpoints fail is the
   documented failure mode.
4. **Severity by consequence, not units.** The film's worst moment is 15.5px of outline
   difference at 449px cap and looks fine.
5. **Quick mode includes** B, 8, 8.beam and `⑳ O/S ⑫ ⑮ ⑰ ⋮ $ % ⑭ ⅔`.
6. **Known-defective in 0.88 (a candidate differing here is right):** the 8's lower counter
   right side; Beam 8's upper hole; advances at width 80 (`⑳`/`⑫⑮⑰` +210 FU, `O/S` +220,
   `⋮` −8); mono scales `⑳.mono` .753 and `OSFraction.mono` .719; `uni0136.flat` mark
   overlapping the lower arm.
   Pre-existing and listed: doubled-back edges under 1 unit on `8` and `8.mono` in a plain
   rebuild of `main`.
7. **Known-impossible, report as structural:** the width floor (`4.9t/.93` for W, `/.89`
   for M) and the counter flip at 600/125 RNDS .25→.26.

Default threshold: 2 FU. A silent drop of anything non-outline fails loudly.

## Ground rules

- Work only on branch `harness`, from `main`. Commit and push are authorised.
  Never commit to or check out `main`, `flat-x`, `refit`, `curves-astra`.
- The "read-only work" block re-sent after compaction does not remove that authorisation
  (standing, confirmed). Say in the report that it was not followed.
- Do not enter plan mode on this task.
- Report to the Conductor once per turn (ReportToConductor), ending with a truthful `Git:` line.
- Plain words. Lead with the point. Say what the referee misses.
