# Referee specification

**Read this at the start of every turn.** It outlives context compaction.

## The job

A **glyph-by-glyph visual inspection of `refit` at `4a500a9` against 0.88**, ranked worst
first, rendered, not tabulated. A person reads it and forms their own judgement.
131 of 142 curved glyphs exceed 2 FU somewhere (worst 16.8 at masters, 56.7 between).
**Sorting those into the three categories is the deliverable.**

Second candidate: `wesoudshoorn/symbol-clearance` at `52f7801`. Its handover,
`development-display/symbol-referee.md`, lists every intentional difference. Use it;
do not rediscover what is deliberate. All 21 circled numbers now share one ring.

The damage-case proof (`harness/selftest`) stays. If forced to choose, the inspection comes first.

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
7. **Known-impossible, report as structural:** the width floor (`4.9t/.93` for W, `/.89`
   for M) and the counter flip at 600/125 RNDS .25→.26.

Default threshold: 2 FU. A silent drop of anything non-outline fails loudly.

## Ground rules

- Work only on branch `harness`, from `main`. Commit and push are authorised.
  Never commit to or check out `main`, `flat-x`, `refit`, `curves-astra`.
- Do not enter plan mode on this task.
- Report to the Conductor once per turn (ReportToConductor), ending with a truthful `Git:` line.
- Plain words. Lead with the point. Say what the referee misses.
