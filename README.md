# Waltz Work

A display typeface of capitals, drawn from the lettering that steel mills pressed
into their beams and rails — letters cut in reverse, by hand, into a hardened
finishing roll. It ships as **Display 0.89** with six variable axes: weight,
width, roundness, hand setting, crossbar height and slant.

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

Then open <http://localhost:8000>.

Verified: the homepage renders in the real typeface, the console is clean,
`/specimen/` resolves and a missing path returns the 404 page. Python 3.13's
server already sends `font/woff2` correctly, and `dist/_headers` states it
explicitly for Cloudflare.

## Deploy to Cloudflare

`wrangler.jsonc` already points Cloudflare at `./dist` as the only served
directory. **Do not add a build command.** There is nothing to build.

### As a Worker with static assets (what `wrangler.jsonc` configures)

| Setting | Value |
| --- | --- |
| Production branch | `main` |
| Root directory | repository root — leave blank |
| Build command | *leave empty* |
| Deploy command | `npx wrangler deploy` |
| Static asset directory | `./dist` — comes from `wrangler.jsonc`, don't retype it |
| Environment variables | none |
| Secrets | none |

### As Cloudflare Pages

| Setting | Value |
| --- | --- |
| Production branch | `main` |
| Framework preset | None |
| Build command | *leave empty* |
| Build output directory | `dist` |
| Root directory | leave blank |
| Node version | not needed — nothing is built |

Node 24 and Python 3.10+ are needed only to run the checks below, not to deploy.

### Response headers

[`dist/_headers`](dist/_headers) sets the caching policy, and it follows how the
site versions its own assets:

- **A font under its plain name is kept for a day.** `WaltzWork-Display.woff2`
  always holds the newest release, so a longer cache would leave another site
  that links it on the old file. The site's own pages add a version query
  (`?v=089`) so a release reaches them at once.
- **Release archives and the fonts under `/release/0.89/` (and every earlier
  release folder) are immutable for a year.** The version is in the address and the file never changes.
- **Fonts also send `Access-Control-Allow-Origin: *`**, so the webfonts can be
  used from a subdomain or an external demo page. A cross-origin font request
  fails without it.
- **CSS and JS get five minutes, revalidated.** They are *not* content-hashed —
  `site.css` and `site.js` are referenced bare — so marking them immutable would
  strand visitors on a stale stylesheet after a deploy.
- **HTML always revalidates**, so a deploy is visible straight away.

No `_redirects` file is needed. `wrangler.jsonc` already handles trailing
slashes and serves `dist/404.html` for misses, and the one legacy URL
(`research.html` → `origins.html`) is a canonical stub.

## The fonts

All font binaries live in `dist/`, so the site can serve them directly.

| File | What it is |
| --- | --- |
| `WaltzWork-Display.woff2` · `.woff` | The shipped 0.89 webfont, six axes |
| `WaltzWork-Display-Latin.woff2` | The same font cut to basic Latin (105 characters, all six axes, every feature). The site loads this first; the full webfont arrives only for other characters |
| `WaltzWork-Display.ttf` | The same face, installable |
| `WaltzWork-Display-0.89.zip` | What the download button hands out — the TTF above and `OFL.txt` |
| `release/0.89/WaltzWork-Display.woff2` · `release/0.89/WaltzWork-Display-Latin.woff2` | The two webfonts again, at an address that names the release. Never changed, never removed. `release/0.88/` holds the same two files for 0.88 |
| `WaltzWork-Display-0.81 … 0.88.zip` | Earlier releases, deliberately kept reachable |
| `WaltzWork-UI.woff2` · `.woff` | The site's own interface face |
| `WaltzWork-VF.ttf` · `WaltzWork-0.6-VF.ttf` | The 0.6 release (identical files) |
| `WaltzWork-0.7-VF.ttf` · `WaltzWork-0.71-VF.ttf` | Four-axis development prototypes |
| `specimen/assets/HutaKrolewska-V5.1-VF.ttf` | Used by the specimen pages |

Formats: **WOFF2** for the web, **WOFF** as a fallback, **TTF** for installing,
and **ZIP** for the download. All of them are OFL 1.1 — see below.

### Linking the webfont from another site

Each webfont has two addresses. Pick one on purpose.

| Address | What you get | Cached |
| --- | --- | --- |
| `/release/0.89/WaltzWork-Display.woff2` | Exactly release 0.89, forever | One year, immutable |
| `/WaltzWork-Display.woff2` | Whatever the newest release is | One day |

- **The versioned address never breaks and never changes under you.** It also
  never improves: a fix reaches your site only when you edit the link to the
  next release. Use it when a page must keep looking the way you checked it.
- **The plain address follows the font.** A fix reaches you within a day, and
  so does every other change: a redrawn letter or new kerning can move your
  line breaks without warning. Use it when you want the latest and can live
  with that.
- The same holds for `WaltzWork-Display-Latin.woff2`, the basic-Latin cut. To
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
| **The typefaces** — every `.ttf`, `.woff2`, `.woff` and every `WaltzWork-Display-*.zip` | **SIL Open Font License 1.1** | [`OFL.txt`](OFL.txt) |
| **Everything else** — the website, the tooling, the checks and the `lab/` add-on | **MIT** | [`LICENSE`](LICENSE) |

[`NOTICE`](NOTICE) states the same split in full, including the third-party
carve-out. `LICENSE` is kept as the verbatim MIT text so GitHub detects it.

In plain words: **the fonts are OFL, everything else is MIT.**

**Reserved Font Name: "Waltz Work".** You may use, study, modify and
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
There are six such paths. Offline, `development-display/build.py` writes the four
into the release TTF, and `web-release.py` (the WOFF2 files and the Latin cut),
`ui-font.py` (the small UI face) and `release.py` (the ZIP and the `release/`
copies) carry them through. In the browser, `dist/font-cut.js` cuts the release
for the Download page and the Playground's "This style" and keeps its records,
and `dist/custom-export.js`, the Studio's "Export static TTF", writes a new font
and takes the notices from `dist/font-name.js`. A path that drops them still makes
a file that loads and looks right, so nobody sees it: that has happened in this
repository three times. `scripts/check-fonts.mjs` opens every
font file under `dist/` and builds a font the way the Studio does, and
`scripts/check-cut.mjs` cuts the release the way the Download page does. Both fail
if one of the four is missing. A new way of making a font goes in this list and in
those checks before it ships.

**Neither licence covers the third-party material.** The historical archive
photographs — the comparison scans on the origins pages and the ones in
`lab/source/refs/` — are reproduced for research and remain the property of
their respective owners. OFL and MIT cover Wes Oudshoorn's own work only.

### Third-party code

Two libraries ship with the site. Everything else is the author's own code, including the
Studio's **Export static TTF** (`dist/custom-export.js`), which writes its font by hand with
no library.

Both are copied unmodified from their npm packages, each in a folder named after its pinned
version, with the authors' `LICENSE` beside it. Neither loads with a page: a browser fetches
them only after a visitor presses a button that needs them.

- **[harfbuzzjs](https://github.com/harfbuzz/harfbuzzjs) 1.6.4 (MIT)**, in
  `dist/vendor/harfbuzzjs-1.6.4/`. Tarball SHA-256
  `79451cab97566a87d0d9ed21127bea01e87361f8d8dbf76256cb018b05fdcfd0`.
  HarfBuzz is the text engine Chrome and Firefox use themselves. It is here for two jobs.
  - **Copy SVG** in the Playground (`dist/svg-export.js`) uses `index.mjs`, `harfbuzz.js` and
    `harfbuzz.wasm`. They turn the current setting into outlines that match the proof on
    screen. Why a library: kerning, alternates and the six axes have to come out exactly as
    the browser draws them, and that means running the same engine, not a copy of its rules.
    It loads when a visitor presses the button, together with `WaltzWork-Display.ttf`.
  - **Cutting a smaller font** uses `harfbuzz-subset.wasm` (684 KB, 221 KB over the wire).
    It takes characters out of the release font and fixes axes at one value, in the visitor's
    browser, and keeps the name, licence and embedding records as they are. Why a library:
    removing an axis from a variable font rewrites every glyph and every kerning value.
    It loads on the first choice on the Download page that needs a new file, or the first
    press of **This style** in the Playground.
- **[woff2-encoder](https://github.com/itskyedo/woff2-encoder) 2.0.0 (MIT)**, in
  `dist/vendor/woff2-encoder-2.0.0/`. Tarball SHA-256
  `579d13c0474c84ae1e96a180178de3afcbe397fcb414329174420012389eaeba`.
  One file, `index.js` (1 MB, 362 KB over the wire): Google's WOFF2 compressor, built to run
  in a browser. Why a library: a browser can read WOFF2 but has no way to write it, and a cut
  font left as TTF is three to five times the size. It also unpacks the release webfont,
  which is what the cuts are made from. It loads together with the cutter, never before.
  The file has Google's WOFF2 encoder and Brotli compiled in (both MIT). The npm package does
  not carry their licences, so `LICENSE-woff2` and `LICENSE-brotli` sit beside it, copied from
  the commits the package's own build recipe names (google/woff2 `4721483`, google/brotli
  `533843e`).

To update one, replace its folder with the new version's files, change the folder name in the
script that loads it, and put the new tarball hash here and in `NOTICE`.

## The research add-on

[`lab/`](lab/) is a **separate, earlier investigation** into the same steel-mill
lettering, with its own parametric typeface (Huta Król), the tooling that drew
it, the measurements, an identification write-up and a specimen page. It is
supplementary. Waltz Work is the typeface that shipped; nothing in `lab/` was
merged into it.

Its best read is [`lab/walzzeichen-research.md`](lab/walzzeichen-research.md) —
1,170 lines on how the marks were actually cut and why the letters look the way
they do, with every claim tagged as evidence, inference or disputed.

`lab/` sits outside `dist/`, so it adds nothing to what Cloudflare serves.
Its code and writing are MIT; the Huta Król font binaries in `lab/fonts/` are
OFL 1.1 like the rest, though under their own name rather than the reserved
"Waltz Work" one.

## Checks before publishing

```sh
python3 scripts/check.py
python3 development-display/shell.py --check
node development-display/check-site.cjs
node scripts/check-beam.cjs
node development-display/check-pairs.cjs
node scripts/check-fonts.mjs
node scripts/check-cut.mjs
node development-display/film/wide/check.cjs   # also needs ffprobe
```

`scripts/check.py` is the useful one for a deploy: it validates links, font
headers and the contents of the download ZIP, refuses anything
credential-shaped, and enforces Cloudflare's 20,000-file and 25 MB-per-file
limits. `check-pairs.cjs` pins kerning values, so a kerning change must
update it. `check-fonts.mjs` opens every font file the site ships and builds one the
way the Studio does, and checks that each carries its copyright, licence and embedding
records. `check-cut.mjs` cuts the release font the way the Download page does and checks
the same, and that a cut keeps its variations and outlines. CI runs the first seven on
every push
([`.github/workflows/check.yml`](.github/workflows/check.yml)).

> `scripts/publish-github.sh` is the author's original one-time import script.
> It targets a **private** repository named `wesoudshoorn/waltz-work` and refuses
> to run against a public one, so it does not apply to this repository. It is
> kept as a record; don't run it.

## What's not in the repository

Two things are deliberately left out, both regenerable:

- **37 MB of uncompressed audio masters** under `development-display/film/wide/score/`.
  The finished audio is already in the delivered films in `dist/`. The scripts
  that rebuild the masters (`cue.py`, `band.py`, `remix/mix.py`) are checked in.
- **46 MB of UFO font masters** under `lab/sources/`. `lab/tools/build.py`
  writes them from the parametric system and the measurements; the built fonts
  are checked in.

---

## Review notes from the author

- `/` keeps the original steel hero. `/beam/` is the separate scroll experiment:
  turn the beam by scrolling, dragging the ticks or pressing the step button.
  Reduced motion allows direct navigation.
- `/motion/film/` plays the orchestral edit at 1080p and 50 fps. The colour
  change lands at 38.40 seconds. The master includes chapters; the English
  captions are `dist/motion/film/film.vtt`.
- `/playground.html` lets a visitor copy the selected CSS. Everyone downloads the
  same 0.89 ZIP. Earlier proofs and versioned releases stay directly accessible.
- The scroll illustration uses projected SVG geometry. In `dist/beam/`,
  `profile.js` holds the section and inscription, `sequence.js` composes the
  frames and `scroll.js` ties them to the page. To refresh the outlines after a
  font change, run `scripts/beam-profile.py` and `scripts/beam-headline.py` from
  the prepared film working directory, with the same import paths as
  `development-display/film/wide/build.sh`. The final I uses the actual cv09
  outline at weight 820, width 100.
- The public address is one value: `site` at the top of `development-display/shell.py`.
  Every canonical link, `og:url` and link-preview image address is written from it. To
  move the site to another domain, change that line and run `shell.py`.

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
masters: nothing overlaps and the closest pair stands 77 units apart.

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
- Use the five UI sizes in `dist/system.css` and its shared buttons, sliders,
  pickers and segmented controls. Use `--glyph-size` only to fit drawings of the
  typeface.
- Edit navigation and the download once in the shell template, then run
  `python development-display/shell.py` to refresh every page.
- To rebuild the variable font, run `python development-display/build.py`. **It
  needs fontTools 4.61.1 or older** — 4.62.0 moved `get_deltas_and_supports` onto
  a new class and the script's delta-rounding patch fails on it, with an
  `AttributeError` that does not mention the version. Install from
  [`development-display/requirements.txt`](development-display/requirements.txt)
  into a virtualenv, not system-wide. Then run
  `ui-font.py`, `web-release.py` (needs Brotli), `catalogue_data.py`,
  `pair_profiles.py`, `k-web.py` and `proof.py` from the same directory. Run
  `node development-display/marks.cjs` and `node development-display/photo-layers.cjs`
  after changing the underlying drawings, then refresh the shell. After any TTF
  change, run `node posters.cjs` to regenerate the four featured A3 prints.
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
  built font, and the `?v=` tag on every font address, the download name and
  the labels in the page shell follow when `shell.py` runs. Fonts are cached
  for a year and only that tag refreshes them, so the site check fails if two
  tags disagree, if a font link has none, or if the font changed and the
  version did not: `published.sha256` lists every release ever put out, and
  none of them may change.
- **Every generated file says which font made it.** Each generator notes its
  output in `development-display/generated.json`, with the checksum of the
  font it read. The site check fails if one is left over from an older font
  or was changed since.
- **Three generators run in CI, not on a laptop.** They stop unless HarfBuzz
  is exactly the version named in `development-display/requirements.txt`
  (8.3.0, the one Ubuntu 24.04 installs): it places the letters, and other
  versions round a position differently. The *Build the release files* job
  runs all three and keeps their output in its `release-files` artifact.
  - `development-display/poster_press.py` prints the four live posters. It
    needs Inkscape, ImageMagick (`convert`) and the HarfBuzz library.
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
  every guard in `build.py` runs on the combined result. This matters first
  for `wesoudshoorn/symbol-clearance` (the ten special symbols and the 21
  circled numbers): its winding guard only takes effect when the font is
  built, so artefacts made before the merge would skip it. The same holds
  when `refit` lands.
- **A release, in order.** Set `revision` and the date in `build.py`. Run
  `build.py`, `ui-font.py`, `web-release.py`, `catalogue_data.py`,
  `pair_profiles.py` and `k-web.py`, then `shell.py`. Put the new checksum in
  `build.sha256`, empty its `allow` list and push. The *Build the release
  files* job builds everything again, posters and beam headline included.
  Copy its `release-files` artifact over `dist/` (keep `generated.json`), run
  `python3 development-display/release.py publish` to list the release and its
  `/release/` folder in `published.sha256`, and push again. From then on the
  job fails unless the committed files are byte for byte the fonts it makes.

### Type Lab axes

Weight (`wght`) and Width (`wdth`) set the base proportions. Roundness (`RNDS`)
runs 0–60 with the original shapes at 50. Hand setting (`HAND`) adds small
rotations and a deterministic sequence of baseline offsets; its contextual GPOS
lookup is linked from `rclt` and explicitly enabled with `HSET` in exported CSS,
so apps without that positioning may show only the rotations. Crossbar height
(`XBAR`) raises and lowers the A, E, F and H bars. Slant (`slnt`) is a mechanical
oblique around half the cap height, −6° to +6°. `HAND`, `XBAR` and `slnt` all
default to 0.

### The Download page and "This style"

`dist/download.html` offers the whole font, or a smaller file with only the characters and
axes someone needs. The Playground's **This style** button hands over the setting on screen
as one static file. Both make the file in the visitor's browser; there is no server.

- **Without JavaScript the page is three plain links** to release files, and the button is
  the whole webfont. The choices replace the links only when the script runs.
- **Every size on the page is a real file's size.** `shell.py` writes the release sizes,
  the character count and the list of earlier releases from the files themselves. A cut's
  size is read from the cut. While one is being made the page says "Measuring". Never
  type a size in.
- **Opening the page fetches no font tools.** The first choice that needs a new file starts
  a worker (`font-worker.js`), which fetches the cutter (221 KB over the wire), the packer
  (362 KB) and the release webfont it cuts from (986 KB). The sample line draws in the
  page's small UI face until then, which is the same design at its default style.
  The page says what that first choice costs, and so does the Playground beside "This
  style". `shell.py` adds the figure up from the files the worker fetches, with scripts
  counted as gzip packs them, so it reads "up to". Every other page's footer links here as
  "Custom download".
- **The whole font is never rebuilt in the browser.** Untouched, the button is the release
  file. So is Basic Latin with every axis, which the release already has. The worker
  refuses to make either.
- **`dist/font-cut.js` does the cutting**, in the worker and in `scripts/check-cut.mjs`.
  HarfBuzz's subsetter runs in a fixed 65 MB of memory. That is too little to remove an
  axis from all 1,187 glyphs in one run while other axes stay variable: it returns a font
  without its variation table and reports no error. `cut()` notices, makes the same cut in
  parts of a few hundred glyphs, and joins their variation tables. The check proves the
  joined font equals a single run wherever a single run works.
- **Licence, copyright and the permission to embed stay in every cut.** The check fails
  if a cut loses one.
- **What a cut is called is one value**, `naming` in `dist/font-name.js`. The file name,
  the name inside the font and the CSS the pages hand out all read it. So does the
  Studio's export (`custom-export.js`), which names its font "Waltz Work Custom" plus a
  number. A cut is a changed
  version of the font and the licence reserves the name "Waltz Work"; whether a cut keeps
  the name is the author's decision, and until he makes it cuts keep the release's name.
- **The licence sentence on the page is a placeholder**, marked as one on the page itself.
  `scripts/check.py` fails on the `main` branch while it is there. Replace it with the
  author's words or remove it; do not take the mark off and leave the sentence.

### Playground and Hot steel

Both editors use the shipped variable font. The homepage demos load a type sample
and its settings into the Playground; the sample picker returns to your own
wording, and Reset style preserves the text. The mill's *Use playground* action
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
