# Waltz Works

A display typeface of capitals, drawn from the lettering that steel mills pressed
into their beams and rails — letters cut in reverse, by hand, into a hardened
finishing roll. The typeface has six variable axes — weight,
width, roundness, hand setting, crossbar height and slant.

**Display 0.93** is the current release: 0.92 with overshoot on the round letters
and digits. [waltz.works](https://waltz.works/) shows it once this is deployed.
The [original Cloudflare address](https://waltz-work.w-oudshoorn.workers.dev) stays
enabled for existing links. Merging alone does not deploy the site.

This repository holds the finished typeface, the website that presents it, the
tooling that drew both, and a separate research add-on in [`lab/`](lab/).

```
dist/                  the website. This, and only this, is deployed.
development-display/   the font, poster and film tooling (not served)
development-v07/       the 0.7 font engineering record (not served)
scripts/               pre-publish checks (not served)
lab/                   supplementary Huta Król research (not served)
```

## Run it locally

The site is plain HTML, CSS and JavaScript. **There is no build step.** Nothing
is compiled, bundled or installed to serve it.

```sh
python3 -m http.server 8000 --directory dist
```

Open <http://localhost:8000> or forward port 8000 from the cloud workspace.
Try `/specimen/`, `/playground.html` and `/download.html`. Python serves files
literally. It returns its own 404 for `/download` and missing paths. Open
`/404.html` directly to see the site's error page. Only the Worker applies
the configured routing and `_headers`.

## Deploy to Cloudflare

The `waltz-work` Worker serves only `dist/` as static assets. The browser
handles previews, subsetting and exports. No server code or build step is needed.
[wrangler.jsonc](wrangler.jsonc) declares the custom domain and keeps the
original workers.dev address enabled.

Run from the repository root with Node 24 and Python 3.10+.

```sh
scripts/deploy.sh --check       # same six offline checks as CI
scripts/deploy.sh --dry-run     # also validate the static upload with Wrangler
scripts/deploy.sh --production  # run checks, publish, then verify both hosts
```

Deploy an approved checkout. Wrangler 4.177.0 is pinned in the script and
supports the configured compatibility date. For access see
[CONTEXT.md](CONTEXT.md#authorized-cloudflare-work-only). When using Cloudflare
Workers Builds, use the repository root, production branch `main`, no build
command and `scripts/deploy.sh --production` as the deploy command. Only connect
it if every merge to main should go live.

To verify an existing deployment without uploading anything, run
`python3 scripts/check-host.py`. It compares both sites to the checkout,
including font and ZIP bytes, cache headers, cross-origin access and the
custom 404. For local checks use `npx wrangler@4.177.0 dev --local` and
`python3 scripts/check-host.py http://localhost:8787`.

### Response headers

[`dist/_headers`](dist/_headers) sets the caching policy, and it follows how the
site versions its own assets:

- **A font under its plain name is kept for a day.** `WaltzWorks-Display.woff2`
  always holds the newest release, so a longer cache would leave another site
  that links it on the old file. The site loads Display webfonts directly
  from the release folder. The UI font and TTF carry a version query.
- **Release archives and the fonts under `/release/0.93/` (and every earlier
  release folder) are immutable for a year.** The version is in the address and the file never changes.
- **Fonts also send `Access-Control-Allow-Origin: *`**, so the webfonts can be
  used from a subdomain or an external demo page. A cross-origin font request
  fails without it.
- **HTML, CSS and first-party scripts revalidate on each visit.** ETags allow
  unchanged files to be reused. Versioned font tools in `/vendor/` are cached
  for a year. Put upgrades in a new directory.
- **[The latest ZIP](https://waltz.works/WaltzWorks-Display.zip)** uses a temporary
  redirect to the current archive. For a permanent link use
  [the versioned ZIP](https://waltz.works/WaltzWorks-Display-0.93.zip).

### Link previews and search

Every page says what a chat, a feed or a search engine needs, and none of it is
typed into the pages. `development-display/shell.py` writes it from the page's own
title and description.

- **Link previews.** Each page has its own picture in `dist/share/`, 1200 by 630
  pixels, with the title, description and picture tags that Slack, iMessage,
  LinkedIn, X and the rest read. `python development-display/share.py` draws the
  pictures from `development-display/share/cards.html` with the site's own
  stylesheet and fonts; it needs Chrome and Pillow. The table `cards` in `shell.py`
  names the picture of each page and describes it in words. Draw them again after
  a new font: the site check asks for it.
- **Search.** `dist/sitemap.xml` lists every page that may be indexed and
  `dist/robots.txt` points to it. `shell.py` writes both, and leaves out any page
  marked `noindex`. The homepage also describes the site, the typeface, its maker
  and its licence as structured data.
- **One address.** Each page names `https://waltz.works/…` as its canonical
  address. The workers.dev address and every preview address send
  `X-Robots-Tag: noindex` (see `dist/_headers`), so only the public address is listed.
- **Icons.** `development-display/logo.py` writes the orange square as `icon.svg`,
  `favicon.ico`, `apple-touch-icon.png` and two sizes for `site.webmanifest`.

After a deploy, `scripts/check-host.py` reads all of these back from both hosts.

The Worker uses automatic trailing slashes and serves `dist/404.html` for
misses. Keep both legacy entry points. `research.html` redirects to
`origins.html` and `builder.html` opens `playground.html#letters`.

## The fonts

All font binaries live in `dist/`, so the site can serve them directly.

| File | What it is |
| --- | --- |
| `WaltzWorks-Display.woff2` · `.woff` | The 0.93 webfont, six axes |
| `WaltzWorks-Display-Latin.woff2` | The same font cut to basic Latin (105 characters, all six axes, every feature). The site loads this first; the full webfont arrives only for other characters |
| `WaltzWorks-Display.ttf` | The same face, installable |
| `WaltzWorks-Display-0.93.zip` | Full ZIP on `/download` with the TTF above and `OFL.txt` |
| `release/0.93/WaltzWorks-Display.woff2` · `release/0.93/WaltzWorks-Display-Latin.woff2` | The two webfonts again, at an address that names the release. Never changed, never removed. `release/0.91/` and `release/0.92/` hold the same two files for those releases. `release/0.88/`, `release/0.89/` and `release/0.90/` hold the same two files for those releases, as `WaltzWork-Display…` |
| `WaltzWork-Display-0.81 … 0.90.zip` | Earlier releases, from when the typeface was named Waltz Work. Deliberately kept reachable |
| `WaltzWorks-UI.woff2` · `.woff` | The site's own interface face |
| `WaltzWork-VF.ttf` · `WaltzWork-0.6-VF.ttf` | The 0.6 release (identical files) |
| `WaltzWork-0.7-VF.ttf` · `WaltzWork-0.71-VF.ttf` | Four-axis development prototypes |
| `specimen/assets/HutaKrolewska-V5.1-VF.ttf` | Used by the specimen pages |

Formats: **WOFF2** for the web, **WOFF** as a fallback, **TTF** for installing,
and **ZIP** for the download. All of them are OFL 1.1 — see below.

### Linking the webfont from another site

Each webfont has two addresses relative to `https://waltz.works`.

| Address | What you get | Cached |
| --- | --- | --- |
| `/release/0.93/WaltzWorks-Display.woff2` | Display 0.93 | One year, immutable |
| `/WaltzWorks-Display.woff2` | Current deployed font | One day |

- **The versioned address never breaks and never changes under you.** It also
  never improves: a fix reaches your site only when you edit the link to the
  next release. Use it when a page must keep looking the way you checked it.
- **The plain address follows the font.** A fix reaches you within a day, and
  so does every other change: a redrawn letter or new kerning can move your
  line breaks without warning. Use it when you want the latest and can live
  with that.
- The same holds for `WaltzWorks-Display-Latin.woff2`, the basic-Latin cut. To
  load it first and the full font only when needed, copy the two `@font-face`
  rules and their `unicode-range` values from [`dist/system.css`](dist/system.css),
  and take both files from the same release folder. Mixing releases in one
  family mixes two sets of letter shapes and kerning in one line.
- Every release from 0.88 on keeps its folder. `published.sha256` holds the
  checksums, and the site check fails if one is missing or altered.

## Licence

Two licences, split along one clear line:

| What | Licence | File |
| --- | --- | --- |
| **The typefaces** — every `.ttf`, `.woff2`, `.woff` and every `WaltzWorks-Display-*.zip` and `WaltzWork-Display-*.zip` | **SIL Open Font License 1.1** | [`OFL.txt`](OFL.txt) |
| **Everything else** — the website, the tooling, the checks and the `lab/` add-on | **MIT** | [`LICENSE`](LICENSE) |

[`NOTICE`](NOTICE) states the same split in full, including the third-party
carve-out. `LICENSE` is kept as the verbatim MIT text so GitHub detects it.

In plain words: **the fonts are OFL, everything else is MIT.**

**Reserved Font Name: "Waltz Works".** You may use, study, modify and
redistribute the typeface freely, including commercially, and you may bundle it
with anything. Two conditions matter in practice: you may not sell the font on
its own, and if you modify it you must release your version under a different
name. That is the normal arrangement for a released family — it keeps "Waltz
Work" meaning this specific set of drawings.

The font binaries carry this in their metadata, so it travels with the files:
copyright, the OFL notice and <https://openfontlicense.org> are in the name
table of every font, and `fsType` is `0` (installable embedding), which is what
the OFL expects. No trademark is claimed.

**Every path that makes a font file must put four things in it: the copyright
(name record 0), the licence notice (13), the licence URL (14) and `fsType` 0.**
Offline, `development-display/build.py` writes the four
into the release TTF. `ui-font.py` carries them into the UI face and
`web-release.py` into the webfonts, Latin cut, ZIP and versioned copies. In the browser, `dist/custom-export.js`, the Studio's
"Export static TTF", writes a new font and takes the notices and its name from
`dist/font-name.js`. The Download page uses `dist/font-cut.js` in a worker to
subset the release webfont, preserve the four records and rename the family to
Steel Cut Display. The worker returns TTF or encodes WOFF2. A path that drops them still makes a file that loads and
looks right, so nobody sees it: that has happened in this repository three times.
`scripts/check-fonts.mjs` opens every font file under `dist/`, builds a font the
way the Studio does, runs `scripts/check-cut.mjs` on both formats and fails if one of the four is missing. A new way of making
a font goes in this list and in that check before it ships.

**Neither licence covers the third-party material.** The historical archive
photographs — the comparison scans on the origins pages and the ones in
`lab/source/refs/` — are reproduced for research and remain the property of
their respective owners. OFL and MIT cover Wes Oudshoorn's own work only.

### Third-party code

The Playground loads harfbuzzjs 1.6.4 for **Copy SVG**. The Download page
loads its subsetter and woff2-encoder 2.0.0 on the first custom cut.
Both libraries live under `dist/vendor/` with their licences. [NOTICE](NOTICE)
records package checksums and the bundled WOFF2 and Brotli sources.
When updating, check paths in `dist/svg-export.js`, `dist/font-worker.js` and
`scripts/check-cut.mjs`.

## The research add-on

[`lab/`](lab/) is a **separate, earlier investigation** into the same steel-mill
lettering, with its own parametric typeface (Huta Król), the tooling that drew
it, the measurements, an identification write-up and a specimen page. It is
supplementary. Waltz Works is the typeface that shipped; nothing in `lab/` was
merged into it.

Its best read is [`lab/walzzeichen-research.md`](lab/walzzeichen-research.md) —
1,170 lines on how the marks were actually cut and why the letters look the way
they do, with every claim tagged as evidence, inference or disputed.

`lab/` sits outside `dist/`, so it adds nothing to what Cloudflare serves.
Its code and writing are MIT; the Huta Król font binaries in `lab/fonts/` are
OFL 1.1 like the rest, though under their own name rather than the reserved
"Waltz Works" one.

## Checks before publishing

```sh
python3 development-display/shell.py --check
node development-display/check-site.cjs
node scripts/check-beam.cjs
node development-display/check-pairs.cjs
node scripts/check-fonts.mjs
python3 scripts/check.py
python3 scripts/check-download.py   # optional, needs Playwright Chromium, fonttools and brotli
node development-display/film/wide/check.cjs   # also needs ffprobe
```

`scripts/check.py` is the useful one for a deploy: it validates links, font
headers and the contents of the download ZIP, refuses anything
credential-shaped, and enforces Cloudflare's 20,000-file and 25 MB-per-file
limits. `check-pairs.cjs` pins kerning values, so a kerning change must
update it. `check-fonts.mjs` opens every font file the site ships and builds one the
way the Studio does, and checks that each carries its copyright, licence and embedding
records. CI runs the first six on every push
([`.github/workflows/check.yml`](.github/workflows/check.yml)).

> `scripts/publish-github.sh` is the author's original one-time import script.
> It targets a **private** repository named `wesoudshoorn/waltz-work` and refuses
> to run against a public one, so it does not apply to this repository. It is
> kept as a record; don't run it.

## What's not in the repository

Two sets of masters are regenerable. See also [omitted proofs and caches](CONTEXT.md#left-out-and-how-to-get-it-back).

- **37 MB of uncompressed audio masters** under `development-display/film/wide/score/`.
  The finished audio is already in the delivered films in `dist/`. The scripts
  that rebuild the masters (`cue.py`, `band.py`, `effects.py`, `breaks.py`, `dance.py`, `remix/mix.py`) are checked in.
- **46 MB of UFO font masters** under `lab/sources/`. `lab/tools/build.py`
  writes them from the parametric system and the measurements; the built fonts
  are checked in.

---

## Review notes from the author

- `/` keeps the original steel hero. `/beam/` is the separate scroll experiment:
  turn the beam by scrolling, dragging the ticks or pressing the step button.
  Reduced motion allows direct navigation.
- `/motion/film/` plays the film at 1080p and 50 fps, with the breakbeat hip hop score. The colour
  change lands at 38.40 seconds. The master includes chapters; the English
  captions are `dist/motion/film/film.vtt`.
- **Download** is four steps: the whole typeface or a smaller file, then the
  characters (with a picture of what is kept), the styles and the format. Every
  axis is variable until it is fixed. A file made there downloads as a ZIP with
  the font, its CSS for the web and `OFL.txt`, written by `dist/zip.js`.
- **Download style** in the Playground opens `/download` with all six axes fixed.
  Letter choices and typesetting features travel as CSS. Desktop users select
  those features in their apps. Custom cuts are made in the browser as
  Steel Cut Display (TTF or WOFF2). The original ZIP and WOFF2 links work without
  JavaScript. Earlier proofs and versioned releases stay directly accessible.
- The scroll illustration uses projected SVG geometry. In `dist/beam/`,
  `profile.js` holds the section and inscription, `sequence.js` composes the
  frames and `scroll.js` ties them to the page. To refresh the outlines after a
  font change, run `scripts/beam-profile.py` and `scripts/beam-headline.py` from
  the prepared film working directory, with the same import paths as
  `development-display/film/wide/build.sh`. The final I uses the actual cv09
  outline at weight 820, width 100.
- `development-display/shell.py` sets `https://waltz.works` for canonical links,
  link previews, the sitemap and `robots.txt`. See
  [Link previews and search](#link-previews-and-search).

### Display 0.93

Overshoot. A round top or foot that stops exactly on the line looks shorter than a
flat one beside it. The round letters and digits now run a little past the cap line
and the baseline, and how far depends on the shape: the less of the edge lies along
the line, the further it goes. The amount is measured, not set per letter. Two units
inside the line, the share of the width the outline still covers is taken; at 55% or
more there is no overshoot, at 30% or less the full 15 units (1.5% of the cap
height), and in between it grows evenly. It is always a whole number of font units.

So it follows the axes by itself. At Roundness 0 the corners are tight and nothing
moves (a heavy 6 and 9 get up to 3 units). At the original roundness the O
overshoots 6 units at weight 400, 10 at 800 and 13 at 1000; at weight 1000, width 80
and Roundness 60 it reaches 14, the most anywhere. A wide, light O has long flat
sides along the lines and gets none.

| | Top | Foot |
|---|---|---|
| `O Q 0 C G S 3 6 8 9` | yes | yes |
| `2` | yes | flat |
| `U J 5` | flat | yes |

Both cuts, Poster and Beam, and the accented forms of these letters get it. The
marks do not move: an accent sits where it sat in 0.92, so `Ó Ö Ś` line up with
`É` as before. The cedilla and the ogonek hang from the lowered foot. `Œ` takes it
on its O half only. `Ø` and `Ǿ` are exempt: the slash already runs past both lines,
and their counters did not keep their shape when the ring moved. Digits inside a
ring or a fraction, and every other sign, are as in 0.92.

The arcs keep their radius. The straight parts beside them take up the difference,
so stroke weight and counters are unchanged apart from the few units of height.
The cut end of the hook of `J` moves down with its bowl, and keeps its slant and its
corners.

Kerning was measured again, as on every build. A round letter that reaches higher
comes slightly closer to an arm beside it, so 929 of about 12,100 kerning values
moved, 860 of them looser, nearly all by 1 to 3 units; the largest is `QJ`, 6 units
looser at weight 1000, width 80. Advance widths are as in 0.92, except that `Ś Ŝ Š Ş
Ș` differ by up to two units at some settings.

31 of the 1,154 glyph records differ from 0.92, and the accented letters built on
them follow; every other outline is the same. The full webfont is 601 KB (588 KB
before), the Latin cut 244 KB (234 KB), the TTF 2.80 MB (2.76 MB).

Two places are now smoother than in 0.92. Where the tail of `Q` leaves the bowl, at
Roundness 0, a handle a unit and a half long took its direction from rounding to
whole units; it now follows the curve it belongs to. The outline turns at most 20
degrees there, where 0.92 turns up to 38.

`Œ` has a notch in the cap line and the baseline where the O meets the E. At
Roundness 0 it is 20 units deep at weight 100 and closes as the stroke grows. In 0.92
it lingered two units deep at weight 400 and one at 600, and from there to 800 it was
a tick of a fraction of a unit. It now closes at weight 400, and from there up both
lines are level. Weights 100 and 200 are as they were.

### Display 0.92

A new ampersand. The old one was drawn with free curves at a thinner stroke than the
letters, capped at 15.5 units where the letters reach 23. The new one is an Et built
like the capitals: level and upright strokes at the weight of the other signs, quarter
turns, and a bar at the height of the arm of E that runs out to the right. The bar is
open in the middle, so the two bowls stay one space up to the heaviest weight. It is
74 units wide where the old one was 75, and grows where the stroke needs the room
(80 at weight 1000, 77 at weight 1000 and width 80).

`cv13` gives a second form: the bar is whole, the top bowl stops short of the right
side, and that side runs up past the bar as a tick. Both have a monospaced form.
Neither is kerned. The Glyphs page lists the alternate; the Playground's letter
picker does not offer it yet.

Nothing else is redrawn. The posters do not use the sign.

### Display 0.91

The typeface is renamed from Waltz Work to **Waltz Works**, the name of the site and
its address. Nothing is redrawn: every table in the font is byte for byte the one in
0.90 except `name` and `head` (the names, the version and the date). The family is
`Waltz Works Display`, the PostScript name `WaltzWorksDisplay-Regular`, the files
`WaltzWorks-Display…`, the CSS family `"Waltz Works"`, and the Reserved Font Name in
`OFL.txt` is "Waltz Works". Releases up to 0.90 stay at their addresses as
`WaltzWork-Display-…`, with the name and licence they were published under.

The film and its subtitles were made before the change and still say Waltz Work.

### Display 0.90

The font is about 40% smaller, with several faults fixed. The full webfont went
from 986 KB to 588 KB and the Latin cut from 437 KB to 235 KB. Every letter with a
bend is now drawn with true curves. Before, each arc was a row of short straight
lines; the O had 238 points and now has 40. The rebuild is described in
[`development-display/refit/`](development-display/refit/README.md).

Some shapes are cleaner by choice. The small ledges in `{ } £ ₹ ẞ Ø` are gone and
the J is redrawn. The ten symbols `⑳ O/S ⑫ ⑮ ⑰ ⋮ $ % ⑭ ⅔` have more room inside
at the heaviest and narrowest settings, except ⑭, which looks as it did in 0.89. The
digits in ⑩ to ⑳ all have the same height there. At
width 80, O/S, ⑳, ⑫, ⑮ and ⑰ are up to 220 units narrower at some weights, so a line
that uses them can set shorter there. `$` is also redrawn at every setting, see below.

The signs `, ; ~ ≈ $ ₩ ₺ ƒ × ✕` are redrawn. The tail of the comma and semicolon leaves
the dot along its edge. `~` and `≈` are two equal, round turns. The bar of `$` stands in
the middle of the S, so both holes are equally wide. `₩` has flat feet like the W and
keeps its holes open when heavy. `₺` is one stroke with two even bars, `ƒ` a straight
stem with the same turn at head and foot. The arms of `×` and `✕` keep one direction at
every weight.

Some of these signs take more room, so a line that uses them can set longer: `₩` by 80 to
339 units, `≈` by 8 to 165, `~` by up to 157, `₺` and `ƒ` by up to 96, `✕` by up to 79,
`×` by up to 56 and `$` by up to 54. Heavy weights gain the most; for `~ ≈ × ✕` so do
narrow widths. The comma and semicolon keep their width.

The flat cuts can now be switched one by one: stylistic set 14 (`ss14`) flattens K and Ķ,
set 15 (`ss15`) flattens X. Set 13 still does both, so existing CSS keeps working. The
Playground has a switch for each letter. The letters themselves did not change.
`python development-display/test-features.py` checks every combination in the TTF and the
three webfonts, in Poster, Beam and Monospaced.

No kerning rule changed. The values are measured from the outlines, so 569 of the 16,065
values moved by one unit and 24 by two.

### Display 0.89

Seventeen pairs that had no rule, or too weak a one, are kerned: AV and VA (with
AY and YA, which share their rule), BY, DY, BV, DV, BT, DT, PT, RT, FO, FC, FG,
FS, KV, KY, LU and LQ. Each takes the rule `spacing.py` already used for the
same shape, so the values follow the outlines at every weight and width. OY and
YO join the rule of OV, so O matches D and B beside Y. AW and WA take one rule
in place of two fixed values, and the three alternate W forms, whose outside
legs open like a V, now close on A as V does (they had the plain W's value and
stood about 90 units wider). Stylistic set 13 now
flattens X as well as K (`X.flat`), and the Playground names the option *K and
X*. The beam Ĺ, Ļ and Ľ have no returns and now kern as the plain L does; before,
A closed on them to 53 units. The download ZIP carries `OFL.txt` beside the
font. `python scripts/collision-scan.py` sets every kerned pair at all 96
masters: nothing overlaps and the closest pair stands 73 units apart.

Known and left alone: with hand setting at 100 and full slant, Q and the angled
X come within 9 units at their worst (0.88 did the same). The tail kern of Q is
measured with the letters at rest; `collision-scan.py` does not cover hand
setting either. The new pairs keep 36 units or more there, as O and V do.

### Display 0.88

The U opens progressively at heavier weights. Beam proportions stay intact at
standard width. The kerning table addresses RY, VY and the plain and barred I
families. `python development-display/proof_spacing.py` checks the binary
against shaped samples.

### Display 0.87

Barred I and Wide T have shorter bars. Classic M (`cv03 3`) complements Classic W
(`cv04 1`), leaving `cv03 1` and `2` as Wide and Extra. Maximum Hand setting
movement is 65% stronger. Kerning and Studio stay reachable by direct URL for
technical work. Poster uses the longer K with angled ends; Beam keeps its
original narrower K. Stylistic set 13 selects the flat-cut K and Ķ in either
style. The locked 0.85 ZIP supplies the source K outline for `kinsert.py` — keep
it when updating the download.

### Working on the site

- Use the showcase, editorial or workbench layout in
  `development-display/shell.py`. Build sections with `.pad`, `.chapter`,
  `.spread` and `.bench`.
- **One grid.** Twelve columns run between the page margins (`--pad`) with one
  gutter (`--gutter`). A `.spread` or `.bench` is two panes divided on a column
  line: set `--split` to the number of columns the first pane takes (6 for a
  spread, 8 for a bench, 7 below 1180px). `.bench.bleed` is the same division
  for a bench that runs to both edges of the window: each pane then keeps the
  page margin on both of its sides, and the Playground and the kerning bench
  are as tall as the window. Equal columns use
  `repeat(2|3|4|6, minmax(0,1fr))` with the gutter, which falls on the same
  lines. A stylesheet that divides a layout by loose fractions (`1.25fr 1fr`)
  fails `shell.py --check`.
- **Five widths.** 380, 540, 700, 900 and 1180 pixels, and the heights 540 and
  710. 700 is where a spread becomes one column, 900 where the menu folds and a
  bench stacks. `shell.py --check` rejects any other breakpoint.
- **One scale.** `dist/system.css` holds five UI sizes, five weights
  (`--light` to `--heavy`), four line heights (`--lead-*`) and four trackings
  (`--track*`), one rule colour (`--rule`) and one dialog backdrop (`--veil`).
  The check rejects a number in their place. Drawings of the typeface are the
  exception: size them with `--glyph-size` and weight them with
  `--glyph-weight`.
- **One of each control.** Buttons, keys, switches, sliders, pickers, text
  fields (`.field`), option cards (`.options`), code blocks (`.code`), dialogs,
  the page head (`.spread.page-head`) and the square full stop (`.fullstop`)
  are in `dist/system.css`. A page stylesheet may place them but not redraw
  them. Every title at the `--title` size ends in the full stop.
- The cover is one stylesheet, `dist/beam/beam.css`, loaded by the homepage and
  by `/beam/`. Its scripts draw in the palette of `system.css`; after editing a
  colour in `beam/profile.js`, run
  `python3 development-display/release.py record dist/beam/profile.js`.
- Edit navigation and the download once in the shell template, then run
  `python development-display/shell.py` to refresh every page.
- To rebuild the variable font, run `python development-display/build.py`. **It
  needs fontTools 4.61.1 or older** — 4.62.0 moved `get_deltas_and_supports` onto
  a new class and the script's delta-rounding patch fails on it, with an
  `AttributeError` that does not mention the version. Install from
  [`development-display/requirements.txt`](development-display/requirements.txt)
  into a virtualenv, not system-wide. Then run
  `ui-font.py`, `web-release.py` (needs Brotli), `catalogue_data.py`,
  `pair_profiles.py`, `k-web.py`, `test-features.py` and `proof.py` from the same directory. Run
  `node development-display/marks.cjs` and `node development-display/photo-layers.cjs`
  after changing the underlying drawings, then refresh the shell. The site's mark is WALTZ, a
  block, WORKS: the header sets it in live type, and `python development-display/logo.py` draws
  the same mark as curves (`dist/logo.svg`) and a square of the same orange as the browser-tab icon
  (`dist/icon.svg`). `--check` fails if either file is not what it draws, or if the header's
  markup and CSS no longer carry the same numbers. The typeface carries the same name, Waltz Works. After any TTF
  change, run `node posters.cjs` to regenerate the eight featured A3 prints.
- **The rebuild is the release, byte for byte, on every machine.** `build.py`
  writes a byte-identical TTF on Linux and macOS, Intel and ARM; the build date
  is fixed in `build.py` beside the version. The *Rebuild the font* workflow
  proves that against
  [`development-display/build.sha256`](development-display/build.sha256)
  whenever the font tooling changes, and from 0.89 on that checksum is the
  checksum of the font people download. 0.88 was the last release built before
  the outline matcher stopped letting the processor settle near-ties (see the
  note in `development-display/align.c`): no machine tried since gives its 8
  or its beam 8, which differ from a rebuild by at most 2.4 units on a
  1,400-unit em.

- **One version, written once.** `revision` in `build.py` is the only place the
  version is typed. `development-display/release.py` reads it back from the
  built font. Running `shell.py` updates release paths, version queries, the
  latest ZIP redirect, download names and labels in the page shell. The site check catches missing or inconsistent tags and checks
  published files against `development-display/published.sha256`.
- **Every generated file says which font made it.** Each generator notes its
  output in `development-display/generated.json`, with the checksum of the
  font it read. The site check fails if one is left over from an older font
  or was changed since.
- **Three generators run in CI, not on a laptop.** They stop unless HarfBuzz
  is exactly the version named in `development-display/requirements.txt`
  (8.3.0, the one Ubuntu 24.04 installs): it places the letters, and other
  versions round a position differently. The *Build the release files* job
  runs all three and keeps their output in its `release-files` artifact.
  - `development-display/poster_press.py` prints the eight live posters. It
    needs Pillow (`requirements-art.txt`), Inkscape, ImageMagick (`convert`)
    and the HarfBuzz library.
  - `scripts/beam-headline.py` and `scripts/beam-profile.py` set the beam
    page's headline and inscription. They need g++ and the HarfBuzz headers
    to compile the film's shaping helper, Inkscape, Pycairo and Pillow
    (`requirements-art.txt`), and a folder prepared by
    `development-display/film/prepare-beam.sh` with the film directories on
    `PYTHONPATH`. The workflow file shows the exact commands.
- **Eight posters are archive prints and cannot be regenerated.** `after`,
  `beam`, `coil`, `nerve`, `pressure`, `roll`, `scrap` and `stress` in
  `dist/specimen/posters/` were printed from a 0.87 build. Their recipes are
  no longer in `poster_press.py` or anywhere in the repository. They do not
  follow the font, and no check covers them. Do not look for their source.
- **Merging a branch that changes outlines means a fresh build.** Do not carry
  a branch's built fonts, `build.sha256` or generated files across a merge.
  Merge the source, then run the release steps below on the merged tree, so
  every guard in `build.py` runs on the combined result. The
  winding guard only takes effect when the font is built, so artefacts made
  before the merge would skip it.
- **A release, in order.** Set `revision` and the date in `build.py`. Run
  `build.py`, `ui-font.py`, `web-release.py`, `catalogue_data.py`,
  `pair_profiles.py` and `k-web.py`, then `shell.py`. Put the new checksum in
  `build.sha256`, empty its `allow` list and push. The *Build the release
  files* job builds everything again, posters and beam headline included.
  Follow [the release checklist](https://github.com/wesoudshoorn/waltz/issues/10)
  only when publication is approved. Verify the artifact against `SHA256SUMS`.
  Keep `generated.json` in `development-display/` and the checksums outside
  `dist/`. Check the versioned webfonts too, as the artifact omits the
  `release/` directory. `python3 development-display/release.py publish`
  records the final TTF, ZIP and both versioned webfonts in `published.sha256`.

### Type Lab axes

Weight (`wght`) and Width (`wdth`) set the base proportions. Roundness (`RNDS`)
runs 0–60 with the original shapes at 50. Hand setting (`HAND`) adds small
rotations and a deterministic sequence of baseline offsets; its contextual GPOS
lookup is linked from `rclt` and explicitly enabled with `HSET` in exported CSS,
so apps without that positioning may show only the rotations. Crossbar height
(`XBAR`) raises and lowers the A, E, F and H bars. Slant (`slnt`) is a mechanical
oblique around half the cap height, −6° to +6°. `HAND`, `XBAR` and `slnt` all
default to 0.

### Playground and Hot steel

Both editors use the checked-in variable font. The Playground offers five
text samples that preserve the settings and seven presets that change text
and style together. Choose Your text to restore your wording.
Reset style preserves the text. The mill's *Use playground* action
reads the current design through `dist/font-mask.js`. Use
`playground.html?sample=mill` for Classic M, Classic W, Barred I and Wide T;
other proof keys are `hand`, `wooop`, `names`, `bars`, `slant`, `reverse`,
`kerning` and `kiln`.

`dist/heat.html` shapes the 900-weight webfont by default: two generated
photographic textures, an extruded glyph mask with thermal shading and a WebGL
refraction pass. The temperature scale is artistic. The underlying 2D scene works
without WebGL. No server, upload or font generation is involved.

### 0.7 development

The browser engine includes cutter radius independent of stroke weight, angular
corner correction, industrial eccentricity and local character overrides.
`dist/custom-export.js` constructs a new static TrueType font from rendered glyph
paths and optional legacy kerning; it does not retain variable axes or GSUB
features — the complete VF provides those. `development-v07/` holds the font
engineering and validation scripts as a source record; they were run in the
original development workspace, so paths may need adjusting elsewhere.
