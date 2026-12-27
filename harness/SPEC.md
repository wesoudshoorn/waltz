# The referee: handover

Read this first, and again at the start of every turn. It is written for someone with a fresh
clone and no history.

The referee is an independent check on a rebuild of the typeface **Waltz Work Display**. The
rebuild redraws the font with smooth curves and far fewer points. The referee asks one question:
**did anything get worse?** It does not fix the font. Another worker (the builder) does that.

## Before you judge anything

1. **A nick, step or jag that the rebuild introduces is a defect, however small in units.**
   It is never "accepted" and never "too small to see". (Wes, the designer, 25 December 2026.)
2. **The designer's ruling beats a number.** Where Wes has ruled on a shape, keep printing the
   number, but do not fail the build or list it as a regression or an open question. A ruling
   covers the shape that was ruled on, not a new fault in the same letter.
3. **Do not sort by distance.** See "The order of every report".
4. **Every hit needs an eye.** `jags` also flags deliberate cleanups.

## The order of every report

1. **Exposure.** A-Z, 0-9 and punctuation at the settings people start on (weight 750 and 400,
   width 100, roundness 50), before other settings, rare symbols, alternates and mono forms.
2. **Smoothness.** New nicks and steps.
3. **Character.** Joins and terminals sharper or softer than the release. Say whether it shows at
   17px and 32px.
4. **Distance.** A diagnostic. It is printed and it never ranks.

**Why, and do not relearn this.** On the Conductor's account of 25-26 December, distance ranking
twice buried faults that Wes caught by eye in seconds, and once manufactured a worry about the
`1` that turned out to be nothing (it is identical in 0.89 and 0.90, outline and spacing). What
this referee's own measurements add: small breaks in smooth edges are a few units each, so a
number ranks them low; a distance comparison produced a false "27 units wrong" on `Œ` and a
false "got worse" on beam `Ø`; and the missing `Ø` nick was also hidden by structure, see below.
Whoever inherits this will want to sort by the number again. The number is easy to produce and
it is not what the eye sees.

**Only `jags` writes its report in this order.** `check` and `inspect` were built earlier and
still rank by distance and severity. Use them to find candidates, then reorder by hand.

## A clean list does not mean a clean glyph

**`check` and `inspect` keep one fault per glyph for each kind of check: the largest.** Everything
smaller in that glyph is unlisted and unknown. Glyphs that changed the same way also share one
row. An eye verdict covers only the picture that was looked at. So:

- "Not listed" does not mean "not there".
- A fault that appears in the list after a fix may have been there all along: the fix removed a
  bigger one above it. **Never call something a regression by comparing two lists.** Measure both
  builds at the same setting, at the same spot, and look at both.
- This hid the `Ø` nick at 450/80/0 (square): 7.7 units, identical in `536477e`, `fd0098a` and
  `d5a8b27`, never listed, because `Ø`'s one row was at weight 280 where the rebuild looked
  cleaner. The `Ą` nick is the other case: it was measured on both builds and really is new in
  `fd0098a`. Only measuring tells the two apart.

`jags` is different: it lists every place it finds in a glyph. But each place is listed once, at
its worst **sampled** setting (the `Ø` bump is worst near 450, between samples at 400 and 500),
and faults within about 40 units count as one. Listing every fault in `inspect` is not done; it
is the first thing worth building.

**And a distance that grew is not a fault that grew.** Beam `Ø` at 955/115/20 went 9 → 19 units
from the drawing because `fd0098a` removed a notch. It got cleaner. Look before reporting.

## Set up from a fresh clone

Needs Python 3.11 to 3.13, node and a C compiler. The first run of any command installs pinned
libraries into `harness/.venv`. No Mac-only paths; not yet run on Linux.

```sh
git clone https://github.com/wesoudshoorn/waltz.git && cd waltz
git checkout harness
mkdir -p harness/out/fonts

# the release to compare against (0.89, what is live)
git show origin/main:dist/WaltzWork-Display-0.89.zip > harness/out/fonts/0.89.zip
unzip -p harness/out/fonts/0.89.zip WaltzWork-Display-0.89.ttf > harness/out/fonts/0.89.ttf

# the candidate (0.90, staged). For a newer build use origin/refit
git show d5a8b27:dist/WaltzWork-Display.ttf > harness/out/fonts/candidate.ttf

shasum -a 256 harness/out/fonts/*.ttf     # 0.89: a5c1994b…   d5a8b27: 5221a830…
```

Run `harness/selftest` once before trusting any result on a new machine.

## The commands

There are three that judge a font, and `selftest`, which judges the referee.

| Command | Question | Compares with | Rough time on a Mac laptop |
|---|---|---|---|
| `jags` | Is the new build jagged where the release is not? | what you pass to `--against` (use 0.89) | 40 min, all glyphs |
| `check` | Pass or fail: is it the same typeface? | **0.88**, from `dist/` | 90 s quick, 6 min `--full` |
| `inspect` | What changed, glyph by glyph? | **0.88** | 20 min |
| `selftest` | Does the referee still catch planted damage? | 0.88 plus damage | 30 min or more |

Note the two references. `check` and `inspect` are fixed to 0.88 (checksum in
`referee/reference.py`). Moving them to 0.89 is agreed, but only after both candidates were
judged against 0.88, and has not been done.

### jags: run this one first

```sh
harness/jags harness/out/fonts/candidate.ttf --against harness/out/fonts/0.89.ttf \
  --out harness/out/jags-all.json
```

Writes `jags-all.json`, and `jags-all/index.html` + `jags.csv`. `--glyphs A,B` limits it.
It always exits 0: it lists places, it does not pass or fail. To rebuild the report from the
JSON, from `harness/`:
`PYTHONPATH=. .venv/bin/python -m referee.jagsreport out/jags-all.json out/jags-all`

**Reading it.** Each pair shows the release left, the new build right, filled.
- "step or nick": the edge bends one way and straight back. "new point": a corner is sharper.
- The setting under the picture is where to look. "worst at" is the same place at its worst.
- "also in": the same fault repeated in accented or mono forms. Listed once.
- Decide each hit by eye: **real** (the new side has a break the old side lacks), or
  **cleanup** (the old side had the ledge and the new corner is clean).

**What it over-reports.** It looks for the release's flaw only within 22 units. A flaw that
**moved** reads as new. 0.89's thin `Ç Ş Ģ Ļ` have a bump above the cedilla that slides right as
weight rises; 0.90 keeps it over the stem. It came out as the worst new fault in the font and is
not new at all. Before reporting a hit, **zoom out to three times the area** and look for the same
break nearby in the release.

**What it misses.**
- Anything within 1 unit of the release outline, or under 14 degrees sharper. So it cannot
  prove "no nick of any size"; very fine ones need a large view.
- Joins that got **softer**. Character in that direction needs eyes.
- A new nick beside a corner the release already had within 22 units.
- Two faults within about 40 units are reported as one.
- Settings between its samples (416 quick-mode settings plus a grid of weight, width,
  roundness and crossbar).

### check

```sh
harness/check harness/out/fonts/candidate.ttf           # --full for every glyph
```

Exit 0 pass, 1 fail, 2 could not judge (**not** a pass). Report in `harness/out/<file>-<mode>/`.

**It fails on the live release too, so never read its FAIL alone.** Run it on 0.89 as well and
compare the rows:

```sh
harness/check harness/out/fonts/0.89.ttf
```

Tried from a fresh clone, 26 December (0.89 against 0.88, then `d5a8b27` against 0.88):

| Row | 0.89 | `d5a8b27` | Meaning |
|---|---|---|---|
| kerning, features, names | fail | fail | 0.89 changed these after 0.88. Not the rebuild |
| two `8` slips, collisions | fail | fail | Inherited. The rebuild roughly halves the `8` slips |
| known 0.88 defect (symbols) | fail | passes | The symbol fix |
| outlines vs 0.88, rendering | pass | **fail** | The rebuild and symbol fix. Look at these |

Kerning, 0.89 against `d5a8b27` directly: 227 of 1.1 million pair settings differ, none by more
than 2 units, only at heavy settings (`C` + `I.v1` and relatives).
`--declared harness/declared/symbol-clearance-52f7801.json` accepts the symbol redraw, but then
shapes inside that region are **not judged**. Quick mode covers 191 of 1,062 glyphs.

### inspect

```sh
harness/inspect harness/out/fonts/candidate.ttf --out harness/out/inspect --curved auto
```

Writes `index.html`, `faults.csv` (exact setting per fault, and whether 0.88 has it),
`inspection.json`. `--previous old/inspection.json` says what became of earlier faults.
`--looked file.json` adds what a person saw, which outranks the machine's label. The last eye
verdicts are `harness/verdicts/refit-536477e.json`; they are keyed by glyph name, so carry one
over only if that glyph is unchanged.

**Its labels are machine proposals** ("our bug", "your call", "too small", "0.88 is wrong",
"fine"). Never pass on "too small" for a nick: rule 1 overrides it. "Does 0.88 have it" compares
the same spot, so a bump that only moved reads as "No".

## What every fault must carry

- **The exact setting**: weight, width, roundness, XBAR. The most important field. Most faults
  only show between masters.
- **A picture** at its worst setting. Commit any picture you cite to `harness/pictures/`; the
  workspace it was made in does not last.
- **Whether the release has the same fault.** This stops someone "fixing" the original's shape
  or copying a defect to match a number.

Judge shapes filled, and in a browser with the web fonts the site serves, not from outlines.

## Known-defective in 0.88 (a candidate that differs here is right)

- `8`: the lower counter, right side. Beam `8`: the upper hole. (Points paired wrongly between
  square and round.)
- Ten symbols borrowed another master's drawing: `⑳` `⑫` `⑮` `⑰` `⑭` `⋮` `⅔` `$` `%` and the
  `O/S` fraction. Advances at width 80: `⑳`/`⑫⑮⑰` +210, `O/S` +220, `⋮` −8. Mono scales:
  `⑳.mono` .753, `OSFraction.mono` .719.
- `Ķ`'s mark overlaps the lower arm of the flat K at heavy narrow settings (`uni0136.flat`).
- Under 1 unit: doubled-back edges on `8` and `8.mono`, also in a plain rebuild of `main`.

The list the code uses is `referee/register.py`. Add to it only with proof. "I think the old one
is wrong" is not proof; beam `O` stays a regression until there is a number against it.

## Known-impossible regions (report as structural, do not ask for a fix)

- **The width floor.** Heavy `W` and `M` stop narrowing at width = 4.9 × stem / 0.93 (`W`) or
  / 0.89 (`M`). A straight blend between width masters cannot follow that bend.
- **The counter flip** on `8` at weight 600, width 125, between roundness .25 and .26: the
  drawing itself jumps.

The "direct drawing" (`harness/source/`, a frozen copy of the drawing programs) is a diagnostic.
**Never gate on it:** 0.88 itself misses it by more than 2 units across most of the design
space. A "correction" counts only where 0.88 is specifically established as defective, not
wherever the candidate is nearer the drawing.

## Rulings so far

- **Clean shapes win; the small ledges go** (25 December): `{ }` `£` `₹` `ẞ` `Ø` `J`, all 11
  ledge cases. The same covers `®` `§` `Ą` and narrow `Ø` being further from the drawing.
- **The thin-weight waist pinch on `8` and `3` is a defect** (26 December).
- **`⑭` is approved to change** (26 December): the shrink cost 10% of its height for no room.
- `Ņ` forms: no ruling needed so far; report movement in units.

## Traps (each one has already caused a wrong answer)

- **A shared offset fools absolute comparison.** Both fonts can sit beside the drawing (`Œ` at
  width 90: right side 24 units). The font that moved a feature with the edge then looks wrong
  and the one that left it behind looks right. `geometry.aligned()` reads the drawing from the
  letter's own edge; selftest case `offset`. This produced a false 27-unit finding.
- **The merge library can silently drop half a letter** when an outline crosses itself by a
  hair. Every merge is checked and retried (`visible()` in `referee/geometry.py`; case `merge`).
- In `inspect` close-ups, **grey is 0.88, red is new, green is the direct drawing**.
- **The em is 1400 units, not 1000.** Cap height is 1000. One unit is 0.07px at 100px. A test
  page that assumes 1000 draws the wrong spot.
- **In a test page, check the settings applied.** A quoting slip once dropped every
  `font-variation-settings` and the page showed the default weight without complaint.
- **"Nothing changed" is a valid answer.** The `1` complaint ended that way. Check the outline,
  the advance and which glyph is really on screen (`[0123]` draws `one.box`, not `one`).

## State on 26 December 2026

- 0.90 is staged, not released. Production is 0.89.
- `refit` `2bfce23` inspected (font sha256 `213737e9...`). Fixed since `7c3cd5f`: the `Ą` tail crack
  and nib, the low-roundness hard corner in the `Ø` family, the `&` nib (800/125), the `Ǿ` nick,
  the sloping cedilla flat, the blunt thin crotches in `B 6 9 Œ @ R Q`. No new step or nick against
  `7c3cd5f` on any changed glyph (setting by setting, every crossbar position).
- Left in `2bfce23`: the `Ø` crossing corners (about 25 degrees tighter than 0.89, also at starting
  settings, Wes's call); a `Q` spot (100/125, 1.6 units); a `₿` wobble (850/100); a few `Ø` spots up
  to 1.3 units; the wide rounded waist on `8` (roundness 60, width 100-125, about 9 units from 0.89).
- Circled numbers `⑩`-`⑳` are 460 tall. **`⑳` has the least room: 5.0 units at 600/80 (mono 4.6)**,
  next is 10.9. Narrowing its digit pair 2% at 600-900 gives about 11. Not ruled on.
- The declared file is narrowed to where each glyph really differs from 0.88: `⑫ ⑮ ⑰` above weight
  800, `⑭ $ %` above 900, `⅔` above 950, `⑳` above 200, all below width 100. `O/S` differs at every
  weight below width 100, so it stays. It passes on `2bfce23` with 0 regressions.
- **Doubled-back outlines** on `$ % ⅔ ⑳ O/S` (what `check` lists): looked at, **recommended to
  document, not fix. Not ruled on.** Each is a tooth at most 1 unit wide and 6.2 long (`$` 975/80/0
  slnt 6), so under half a pixel at 100px. In the browser at high zoom 0.89 has the same teeth on the
  same curves (`pictures/doubled-back-2bfce23-a.png`, `-b.png`). Counted over 234 settings (weight
  700-1000): **at width 100 and 112.5, `$ % ⅔ ⑳` are identical in both builds.** Below width 100,
  where the symbol fix redrew them, `$` and `O/S` have fewer, `%` and `⅔` 4-8 more, and **`⑳` about
  50% more** (116 against 74 at width 80). Rule 1 says any new nick is a defect, so those extra ones
  are Wes's call.
- Wes flagged nine by eye. **IDs verified by matching each screenshot against every glyph** (shape,
  size, baseline): `,` `;` `~` `$` `₩` U+20A9 `₺` `ƒ` `×` U+00D7 `✕` **U+2715, not `X`**. The first
  is the comma, not a quote. All width 100, upright, proportional; roundness, XBAR and HAND cannot be
  read from them. No second code points; `$` and `×` mono forms are identical outlines.
- **Every one of the nine is a shape 0.89 has.** `₩`, `×`, `✕` identical; comma, `;`, `~`, `₺` within
  about 3 units; `$` identical at width 100 (it differs only below, weight 905+, up to 41 units at 80:
  symbol redraw, Wes to keep or revert); `ƒ` differs at weight 225-350, up to 15 units, where 0.89 has
  a step on the bottom hook and the rebuild does not (`pictures/florin-weight-250.png`).
- For whoever draws the fixes: `✕` joins 27-34 units above its middle, `×` and `X` in the middle.
  From weight 400 to 1000 `×` and `✕` grow 7-8% taller and 2% narrower, so the arms steepen. The `$`
  holes swap size between 900 and 1000 at width 100.
- Shared cause at the heavy end: stroke thickness grows 40 font units per 100 weight above 800
  against 12.5 below, inside fixed drawing boxes.
- Unchanged, going to Wes: the `6` `9` wave.
- Older: whole-font `jags` eye verdicts for `d5a8b27` are in `harness/verdicts/jags-d5a8b27.json`.
  Not eye-reviewed: the `inspect` run on `fd0098a`; no `inspect` run since.
- In the live font, not a rebuild defect: the cedilla bump at weight 100-175.

### Comparing two builds: what `jags` alone misses

- A new fault within 40 units of an older one hides, because each place is listed once. Compare
  setting by setting.
- Joins that got blunter never show. Measure how far each changed glyph moved, and look.
- A short list of weights misses faults. Weights 100, 400, 750+ skipped the `ƒ` difference at 250.
  Sample every 25 before calling two glyphs "the same".
- Its samples are thin at the extremes of XBAR. The `Ą` crack needed a grid with XBAR -100..100.

## State on 27 December 2026

- Candidate `a71a67a`, font `efd0d1e4…`: see `records/0.90-efd0d1e4.md`. Outlines are identical to
  `ff7ea5b` (`019e7a82…`). It supersedes the `2bfce23` state above.
- `harness/release-check NEW.ttf --against OLD.ttf` (10 s): spacing of the redrawn signs, ⑳ room,
  the flat-cut switches. It has no exemption list; do not add a broad one.

## Ground rules

- Work only on branch `harness`. Commit and push there are authorised. Never commit to or check
  out `main`, `flat-x`, `refit`, `curves-astra` (other workers hold them). Reading them with
  `git show` is fine.
- No merge, release, domain or DNS change.
- Report once per turn, plain words, lead with the point, end with a truthful `Git:` line.
  Say what the referee misses. Say plainly when an earlier finding of yours was wrong.

### Only for the Conductor chat that built this

The "read-only work" block re-sent after compaction does not remove the write access above
(standing, confirmed by the Conductor). Say in the report that it was not followed. Do not
enter plan mode on this task.
