# Pictures that carry a decision

Each picture here was shown to Wes Oudshoorn, the designer, or to the person coordinating the
work, and something was decided on it. They are kept so the reasoning survives. They are
lossless WebP copies of 2x screenshots.

These are a record, not a test. The rules that follow from them are written down in two files,
and those files win if a caption here disagrees:

- the builder's rules: [`development-display/refit/SPEC.md` on `refit`](https://github.com/wesoudshoorn/waltz/blob/refit/development-display/refit/SPEC.md)
- the referee's rules: [`harness/SPEC.md` on `harness`](https://github.com/wesoudshoorn/waltz/blob/harness/harness/SPEC.md)

Version words used below: **0.88** and **0.89** are published releases (0.89 is live). **0.90**,
"curves" and "new" all mean the rebuild on the `refit` branch, which redraws the font with smooth
curves and far fewer points. A setting such as 1000/117 means weight 1000, width 117.

## The rebuild with curves (0.90)

| Picture | What it shows | What was decided |
|---|---|---|
| [`refit-points.webp`](refit-points.webp) | The points of `O`, `B`, `8` in 0.88 (238, 247, 470, 494) and in the curves (40, 59, 90, 90) | Why the rebuild exists: the same shapes with about a sixth of the points |
| [`refit-notch.webp`](refit-notch.webp) | `B8693R` in 0.88 and the curves, three weights, text and headline sizes | The render the notch approval depended on |
| [`refit-notch-close.webp`](refit-notch-close.webp) | The notches where bowls meet, close up, at weights 800 and 1000 | Approved: notches where bowls meet round evenly |
| [`refit-corrected.webp`](refit-corrected.webp) | `Œ £ ẞ B ® & 2 0 Ç Ļ Ø ƒ` in 0.88 and the curves, heavy and thin | Glyphs where the curves differ from 0.88 on purpose. On the small ledges of 0.88 (`{ } £ ₹ ẞ Ø J`, eleven cases) Wes ruled on 25 December 2026: clean shapes win, restore nothing to match 0.88 |
| [`curves-sharp-s.webp`](curves-sharp-s.webp) | Inspection card for `ẞ`: a square step cut into the diagonal | First found as a fault of the rebuild, obvious at heading size, and redrawn. In the later passes 0.88 is the worse one at this spot (43 units from the drawing against 21). `ẞ` is one of the ledge cases above |
| [`curves-question.webp`](curves-question.webp) | Inspection card for `?` | Both fonts stray from the drawing between masters here. A known leftover, not a regression |
| [`curves-eight-fixed.webp`](curves-eight-fixed.webp) | Inspection card for `8`: the counter where 0.88 leans inward | 0.88 is the defective one. A build that differs here is right |
| [`refit-eight-gap.webp`](refit-eight-gap.webp) | Outline of `8`: 0.88, the curves and the direct drawing | The same `8` defect, as outlines |
| [`refit-eight-fixed.webp`](refit-eight-fixed.webp) | `@` tail, `&` and `∞` crossings, `Ç` mark, `2`, `₿`: 0.89, curves before, curves now | Dents the first curves had, removed |
| [`refit-four-fixed.webp`](refit-four-fixed.webp) | Beam `Ø` counter, `Ø` under the slash, `ł` foot, `Ą` foot: 0.89, before, now | More of the same, removed |
| [`refit-oslash.webp`](refit-oslash.webp) | `₹` bowl and slot, `Ø` inner corner and tip, barred `I` foot: 0.89, curves that morning, curves now | The slash letters after the fix in `fd0098a` |
| [`refit-two-nicks.webp`](refit-two-nicks.webp) | Tip of the narrow `Ø` counter at 450/80 and the leg of `Ą` at 1000/117: 0.89 beside the curves | Wes saw both in seconds. They had been filed as "small nicks we live with". Ruled 25 December 2026: any new nick is a defect, however small |
| [`refit-oe-notch.webp`](refit-oe-notch.webp) | The notch of `Œ` in the drawing, 0.89 and the curves at roundness 50, 45, 30, with its distance from the right edge | The curves keep the notch in place (543 to 546). 0.89 lets it slide (to 663 here). This is why a plain distance once read as "27 units wrong" |
| [`OE-notch-fd0098a.webp`](OE-notch-fd0098a.webp) | The bottom notch of `Œ`: direct drawing, 0.88, `fd0098a` at three settings | The notch is still 11 to 13 units too deep. 0.88 is worse, so this is an improvement that is not finished |
| [`joins-089-090.webp`](joins-089-090.webp) | Where two strokes meet in `3 8 6 9 R Q @ &`, 0.89 beside 0.90, at the Playground's default setting | 0.90 comes to a tighter point. A change of character to judge by eye |
| [`waist-089-090.webp`](waist-089-090.webp) | The waist of `8` and `3` at weight 100 and 750 | Ruled 26 December 2026: the pinch to a point at thin weights is a defect. Fine at 750 |
| [`reading-089-090.webp`](reading-089-090.webp) | Digits, capitals and a text line in 0.89 and 0.90 at 17px and 32px, weights 750 and 400 | The check at reading size: what people see first |
| [`frame-0123.webp`](frame-0123.webp) | Plain and framed `0123` in 0.89 and 0.90 | A worry about the `1` ended as "nothing changed": the frame draws its own narrow digits |

## The ten symbols

Ten symbols in 0.88 borrowed another master's drawing: `⑳ ⑫ ⑮ ⑰ ⑭ ⋮ ⅔ $ %` and the `O/S`
fraction. They were redrawn on the branch `wesoudshoorn/symbol-clearance` and merged into `refit`.

| Picture | What it shows | What was decided |
|---|---|---|
| [`waltz-rings-088.webp`](waltz-rings-088.webp) | The circled numbers in 0.88 at 1000/80, proportional and mono | The "before": `⑫ ⑮ ⑰ ⑳` are wider than their neighbours |
| [`waltz-symbols.webp`](waltz-symbols.webp) | The ten symbols, 0.88 above the rebuild, weights 400 and 1000 | The first rebuild |
| [`os-dollar.webp`](os-dollar.webp) | `O/S` and `$` at 1000/80, 0.88 and rebuild | The two that were not rings |
| [`twenty-study.webp`](twenty-study.webp) | `⑳` at 1000/80 in eleven ways: scaled, thinner ring, wider ring, width only | The options that were weighed |
| [`twenty-family.webp`](twenty-family.webp) | `⑲ ⑳ ⑫` at width 80, weights 600 to 1000: 0.88, first rebuild, full height | `⑳` keeps its full height. Geometry had won over looking here once, and that was wrong |
| [`top-comparison.webp`](top-comparison.webp) | `⑲ ⑳ ⑫` and `O/S`: 0.88, build `9d5050d`, revised | The revision that followed |
| [`top-rings.webp`](top-rings.webp) | `⑪` to `⑳`, revised, weights 900 to 1000 and mono | The revised family as a row |
| [`symbols-52f7801.webp`](symbols-52f7801.webp) | Narrow, heaviest weight: 0.88 above, build `52f7801` below | The build that was merged |
| [`circled14-52f7801.webp`](circled14-52f7801.webp) | `⑬ ⑭ ⑭ ⑮`: `⑭` as built is 416 units tall, undone it is 460 | `⑭` lost 10% of its height and gained no room in its ring. Approved to change back, 26 December 2026 |

## Shapes the designer flagged by eye (26 December 2026)

Drawn by the referee from the two web fonts: live 0.89 above, 0.90 at `2bfce23` below, width
100, roundness 50. One row of each sheet per picture. These are not faults of the rebuild.

| Picture | What it shows | What was decided |
|---|---|---|
| [`flagged-comma.webp`](flagged-comma.webp) | Comma and `;` at five weights | 0.89's shape, kept by the rebuild. Whether to redraw it is the designer's call |
| [`flagged-quotes.webp`](flagged-quotes.webp) | The quote marks at five weights | Identical in both. The designer's call |
| [`flagged-tilde.webp`](flagged-tilde.webp) | `~` at five weights | 0.89's shape. The designer's call |
| [`flagged-dollar.webp`](flagged-dollar.webp) | `$` at width 100 | 0.89's shape at this width. The designer's call |
| [`flagged-won.webp`](flagged-won.webp) | `₩` at five weights | Identical in both. The designer's call |
| [`flagged-lira.webp`](flagged-lira.webp) | `₺` at five weights | 0.89's shape. The designer's call |
| [`flagged-florin.webp`](flagged-florin.webp) | `ƒ` at five weights | 0.89's shape. The designer's call |
| [`flagged-times.webp`](flagged-times.webp) | `×` at five weights | Identical in both. The designer's call |
| [`flagged-wide-x.webp`](flagged-wide-x.webp) | `✕` at five weights | Identical in both. The designer's call |
| [`dollar-narrow-089-090.webp`](dollar-narrow-089-090.webp) | `$` at width 80, weight 900, 950 and 1000 | The one place where 0.90 changes one of these shapes. Open: keep the change or go back |

## Release 0.89, and how the font is built and served

| Picture | What it shows | What was decided |
|---|---|---|
| [`kerning-089-proof.webp`](kerning-089-proof.webp) | The newly kerned pairs in words, 0.88 in grey, 0.89 in black, the pair in orange | Shipped in 0.89: seventeen pairs, plus A and the beam `Ĺ` |
| [`kerning-089-w-pairs.webp`](kerning-089-w-pairs.webp) | `AVA AWA WAVE` before and after | WA and AW now match AV |
| [`flat-x-proof.webp`](flat-x-proof.webp) | The flat-cut `X` beside the flat-cut `K` | Shipped in 0.89 as part of stylistic set 13 |
| [`rebuild-vs-release.webp`](rebuild-vs-release.webp) | The release beside a rebuild from the same source, on a Mac and on Linux | The rebuild was not byte-identical. This led to the deterministic build and the `build.sha256` check in CI |
| [`engines-sliders-fonts.webp`](engines-sliders-fonts.webp) | The Playground sliders and the split web font in Safari's and Firefox's engines | The check that the split font and the sliders work outside Chrome. One slider mark in Firefox is known and left |
