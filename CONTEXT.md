# Context: where things are, and what was decided

This file is for someone who opens the repository with no history. It says where the
research, the fault lists and the decisions live, and what state the work is in. The
[README](README.md) covers the site, the fonts, the licence and the release notes; this
file does not repeat them.

Updated 2 January 2027. The open work is tracked as
[GitHub issues](https://github.com/wesoudshoorn/waltz/issues); the list is at the end.

## State of the work

| | |
|---|---|
| **Hosting** | [waltz.works](https://waltz.works/) and [workers.dev](https://waltz-work.w-oudshoorn.workers.dev) share one static Worker, `waltz-work`. Use `python3 scripts/check-host.py` to verify a deployment against this checkout. |
| **Release** | Display **0.90** went live on 27 December 2026 with the Download page. The TTF, ZIP and webfonts are recorded in `published.sha256`. The rebuild uses smooth curves, ten redrawn signs, and a flat-cut K and X each with its own switch (`ss14`, `ss15`; `ss13` still turns on both for old CSS). Web font 587,908 bytes, 40.4% below the 986,416 of 0.89. Font sha256 `efd0d1e4…`. It still has open questions; see the issues |
| **Next release** | Display **0.91** is built on the branch `wesoudshoorn/poster-examples-redesign` and not yet deployed. It renames the typeface from Waltz Work to **Waltz Works** (family, PostScript name, file names, CSS family, Reserved Font Name). No outline changed: only the `name` and `head` tables differ from 0.90. Releases up to 0.90 keep their `WaltzWork-Display…` file names. The film and its subtitles still say Waltz Work |
| **Merged, not deployed** | Display **0.92**: a new ampersand, an Et of level and upright strokes with an open bar, and a second form with a tick behind `cv13`. Only `ampersand`, `ampersand.mono` and the two new alternates differ from 0.91. Neither form is kerned, and the Playground's letter picker does not offer the alternate yet. Recorded in `published.sha256`; the site still serves the release before it until a deploy. Font sha256 `75d67ae2…` |
| **Published, not deployed** | Display **0.93**: overshoot on the round letters and digits (`O Q 0 C G S U J 2 3 5 6 8 9` and their accented forms, not `Ø Ǿ`), up to 14 units, none at Roundness 0 or on a wide light O. Marks stay level. Kerning re-measured: 929 values moved, nearly all by 1 to 3 units. 31 glyph records differ from 0.92. Recorded in `published.sha256` on 2 January 2027, so this font may no longer change under 0.93. Not merged to `main` and not deployed. The referee ran on it on 1 January 2027 (`jags` and `release-check` against 0.92, `check` beside 0.92): it found the cut end of `J`'s hook gone level at width 100, since fixed. Its self-test passed on Linux, 35 of 35 cases. Font sha256 `dbdc946b…` |
| **Verified font** | The [27 December referee record](https://github.com/wesoudshoorn/waltz/blob/2f4b839a25d9027475d4f18e7742dd66b65ca877/harness/records/0.90-efd0d1e4.md) matches the TTF on `main` (`efd0d1e4…`). The whole-font scan and close inspection of seven changed signs found no release blocker. The other three were reviewed earlier and unchanged. Human kerning proof [#8](https://github.com/wesoudshoorn/waltz/issues/8) and designer decisions remain separate. |
| **Preview of 0.90** | The addresses of the previews are in the pull request [#25](https://github.com/wesoudshoorn/waltz/pull/25). A commit cannot name the address of its own upload, so it is not written here. A Cloudflare preview version: it can be removed at any time and is not production. **Every build has its own address; see "Previews: one address per build" below** |
| **Download** | The Download page (`/download`): the full ZIP and web font, or a smaller file cut in the browser in four steps (it downloads as a ZIP with its CSS and the licence), and "Download style" in the Playground. A cut file is named Steel Cut Display, because the licence reserves "Waltz Works" for the original. The older branch `download-builder` is superseded by this |

## Branches

| Branch | What it holds | Read first |
|---|---|---|
| `main` | The site with Display 0.90 | [README](README.md) |
| `candidate-0.90` | Everything for 0.90 in one place: the rebuilt font, the Playground fixes, the Download page, the header mark, the notes. Merged into `main` through the pull request [#25](https://github.com/wesoudshoorn/waltz/pull/25) | [README](https://github.com/wesoudshoorn/waltz/blob/candidate-0.90/README.md), "Display 0.90" |
| `refit`, `refit-symbols`, `refit-dollar`, `refit-flat-cuts` | The rebuild with curves, in four steps. All four are in `main` | [`development-display/refit/SPEC.md`](https://github.com/wesoudshoorn/waltz/blob/refit-flat-cuts/development-display/refit/SPEC.md) |
| `harness` | The referee: an independent check that a rebuild did not make anything worse. Fully pushed and self-contained, so the checking travels whether or not the font work lands | [`harness/SPEC.md`](https://github.com/wesoudshoorn/waltz/blob/harness/harness/SPEC.md) |
| `wesoudshoorn/symbol-clearance` | Ten symbols redrawn. Already merged into `refit` | the `refit` SPEC, "The merge with the symbol branch" |
| `download-builder` | The first Download page. Superseded by the one on `main` | its README, "The fonts" |
| `repro-check`, `wesoudshoorn/bezier-outlines` | Earlier experiments, kept for reference | — |

Read [the builder rules on main](development-display/refit/SPEC.md) before touching outlines.
The referee, its records and proof images live on `harness`. In a shallow
clone, fetch them separately with `git fetch origin harness` and read
`git show FETCH_HEAD:harness/SPEC.md`. The site needs no other branch.

## The referee, in short

The referee lives on `harness` and needs nothing from the other branches but the fonts it
compares. The full instructions are in [`harness/SPEC.md`](https://github.com/wesoudshoorn/waltz/blob/harness/harness/SPEC.md).

| Command | What it answers | Compares with |
|---|---|---|
| `harness/jags` | Is the new build jagged where the release is smooth? Run this one first | the font you pass, use 0.89 |
| `harness/check` | Is it the same typeface, row by row? | 0.88 |
| `harness/inspect` | What changed, glyph by glyph? | 0.88 |
| `harness/selftest` | Does the referee itself still work? It plants damage and checks each case | 0.88 plus damage |

Four things that cost an hour if nobody tells you:

- **It is proven from a fresh clone.** The referee's own run of `harness/selftest` from a new
  clone had all 35 cases behave as intended, at `87162cb` and again at `9ca85cf`.
- **Only on macOS so far.** Before you trust a verdict on Linux, run `harness/selftest` there.
- **`harness/check` fails on the previous 0.89 as well.** It demands 0.88 to within 2 units, and
  0.89 changed kerning and names after 0.88. So a FAIL alone means nothing, and the live font
  is not broken. Run it on 0.89 and on the new build, and compare the rows.
- **`check` and `inspect` keep one fault per glyph**, the largest. A clean row does not mean a
  clean glyph, and two lists cannot show a regression: measure both builds at the same spot.

For the current font use [the matching record](https://github.com/wesoudshoorn/waltz/blob/2f4b839a25d9027475d4f18e7742dd66b65ca877/harness/records/0.90-efd0d1e4.md).
Its 1,206 scan hits in 191 glyphs are places to inspect. The reviewer zoomed in
on all 253 hits for `~ ≈ ₺ ƒ , ; ✕`. The overlap scan excluded hand setting and slant.
Earlier issue descriptions and verdicts refer to different builds.

## Where to find things

| What | Where | What it is for |
|---|---|---|
| Research into the rolling marks | [`lab/walzzeichen-research.md`](lab/walzzeichen-research.md) | The history and the evidence behind the lettering: who rolled it, when, and what each mark means |
| Reference photographs | [`lab/source/beam.png`](lab/source/beam.png), [`lab/source/refs/`](lab/source/refs) | The twelve photographs of the original marks |
| Brief for the photographs | [`lab/research/REFERENCE-PACK-BRIEF.md`](lab/research/REFERENCE-PACK-BRIEF.md) | What each photograph shows, and which to trust for what. Other files in `lab/` cite it |
| Measurements and identification | [`lab/research/`](lab/research) | What the lettering is and when it dates from, and the proportions measured from the flattened photograph |
| Survey of font download pages | [`record/research/font-download-patterns.md`](record/research/font-download-patterns.md) | How fourteen foundries offer a download. The basis for the Download page |
| Fault list, rebuild at `536477e` | [`record/inspection/refit-536477e/`](record/inspection/refit-536477e) | `index.html` is the inspection page with a picture per fault (open it in a browser). `faults.csv` has the exact setting of each of the 98 faults. `eye-verdicts.json` is what a person saw for each |
| Fault list, rebuild at `fd0098a` | [`record/inspection/refit-fd0098a/`](record/inspection/refit-fd0098a) | `faults.csv` and `faults.json`: 94 faults with settings. `changed-glyphs.json`: the 159 glyphs that changed since `536477e`. **Not reviewed by eye**; see below |
| Pictures that carry a decision | [`record/decisions/`](record/decisions/README.md) | 32 comparison pictures, each with what was decided on it |
| Download page mockup | [`record/design/download-page-mockup-v3.html`](record/design/download-page-mockup-v3.html) | Design history |
| Logo, round two | [`record/design/logo-round-2-square-wordmark.svg`](record/design/logo-round-2-square-wordmark.svg) | **Where the mark in use began**: WALTZ, a square as tall as the capitals, WORKS. The mark now sets a block half as wide again, with more space around it. The designer went back to it after trying the roll. This file is the original drawing. The header sets it in live type; `development-display/logo.py` draws `dist/logo.svg` and `dist/icon.svg` and checks the header against them. The typeface has the same name, Waltz Works |
| Logo, round five | [`record/design/logo-round-5.html`](record/design/logo-round-5.html) | The stripped-back set of the W on a roll. Number 7, "Band", was refined into a header mark ([#26](https://github.com/wesoudshoorn/waltz/pull/26)) and then set aside for the square wordmark above. Kept as the record |
| Outline audit | [`record/reports/outline-audit.html`](record/reports/outline-audit.html) | What was done to the font up to 0.89, and a verdict on the quality of the outlines |
| Winding of the symbols | [`record/reports/symbols-winding.html`](record/reports/symbols-winding.html) | The check that the redrawn symbols hold their winding (which side is ink) in all 960 cases |
| Link previews, sitemap, icons | [README, "Link previews and search"](README.md#link-previews-and-search) | Which script writes the share pictures in `dist/share/`, the tags in each page, `sitemap.xml`, `robots.txt` and the icons |
| Release notes | [README, "Review notes from the author"](README.md#review-notes-from-the-author) | What changed in each release |

### How to read the two fault lists

- Each row has the glyph, the exact setting (weight, width, roundness, crossbar, hand, slant),
  the place in the glyph, the size in font units, and whether 0.88 has the same fault.
- The `group` column is a label: `ours` (a fault of the rebuild), `look` (needs a person),
  `small`, `theirs` (0.88 is the defective one).
- In the `536477e` list the groups are 8 ours, 11 look, 72 small, 7 theirs. A person looked at 84 of
  the 98 rows (`eye-verdicts.json`). The other 14, all small edges that double back, carry the
  machine's label only.
- In the `fd0098a` list the groups are the machine's proposal and **nobody has reviewed them**:
  69 ours, 17 small, 8 theirs. The jump from 8 to 69 is a change of rule, not of the font:
  after 25 December a new nick counts as a fault however small it is.
- Both lists compare with 0.88 and predate 0.90. See the referee record above for the comparison with 0.89.
- The `picture` column in the `fd0098a` list names files that are not checked in. See "Left out".
- **Each list keeps one row per glyph**, at the place where that glyph differs most. A second
  fault in the same glyph is not low in the list; it is not in the list. The nick in the
  counter tip of narrow `Ø` at 450/80/0 has no row in either list, and the designer found it
  by eye. So a list is where to start looking, never proof that the rest is clean. See
  [#1](https://github.com/wesoudshoorn/waltz/issues/1).

## How the rebuild actually went: two lessons

Read these before you trust a report or accept a fix. Both cost days.

**1. A clean report means "clean within what was examined".** Three times the problem was a
blind spot in the checking, not the font.

- The referee's lists keep one fault per glyph. A nick in narrow `Ø` sat in no list through
  three builds; the designer saw it by eye in seconds.
- The builder's scans after each fix all stood at Crossbar 0. So they reported `7c3cd5f` clean
  while a white crack ran through the tail of `Ą` at Crossbar -100. The referee found it with a
  grid from -100 to 100. The builder's scans now cover -100 to 100 as well.

- For a day nobody could know which build was on a viewer's screen: one preview address
  served three builds, and browsers keep a font for 24 hours. See "Previews: one address per
  build".

So every report must say what it examined: which axes, which values, one fault per glyph or
all. "Clean" without that cannot tell "nothing there" from "never looked". See
[#1](https://github.com/wesoudshoorn/waltz/issues/1).

**2. Fixes that reach further than intended are the recurring failure, not bad fixes.**

- The extra rounding for the waist of `8` and `3` was applied to every letter at weight 100.
  The thin crotches of `B 6 9 Œ @ R Q` got blunter before anyone noticed. `2bfce23` contains it
  to five: `8`, `3`, `Ø`, `Ǿ` and `₿`. See [#2](https://github.com/wesoudshoorn/waltz/issues/2).
- Undoing the shrink of `⑭` brought a narrowing nobody asked for. See
  [#6](https://github.com/wesoudshoorn/waltz/issues/6).
- Both nicks "moved once" when the place beside them was fixed.

So a fix is done when two things are shown: the fault is gone, and nothing else moved.

## Rulings that hold

These were made by Wes Oudshoorn, the designer. Do not reopen them on the strength of a number.

1. **The brief for the rebuild:** make the typeface smaller, simpler and cleaner without
   changing its core.
2. **Clean shapes win.** Where 0.88 has a small ledge and the curves are clean, the curves
   stay (25 December 2026).
3. **No new jagged edges.** A nick, step or jag that the rebuild adds is a defect, however
   small in units (25 December 2026).
4. **The waist of `8` and `3` pinching to a point at thin weights is a defect** (26 December 2026).
5. **`⑭` goes back to its full height** (26 December 2026).
6. **Order of judgement:** what people see first, then smoothness, then character. Distance
   from a reference is printed and never ranks. Judge shapes filled, in a browser, with the
   web fonts the site serves. A fault list does not replace looking: it holds one fault per
   glyph.
7. **What may be claimed for 0.90:** about 40% smaller, with several faults fixed. Not "more
   accurate".
8. **Every path that makes a font file** writes the copyright, the licence, the licence URL
   and `fsType` 0. `scripts/check-fonts.mjs` enforces it.
9. **The name "Waltz Works"** is a Reserved Font Name under the OFL. Whether a cut-down file
   may keep the name is an open question with the designer.

## Left out, and how to get it back

The repository is kept lean on purpose. `record/` adds about 9 MB. These were left out:

| Left out | Size | Why | How to get it back |
|---|---|---|---|
| The pictures of the `fd0098a` fault list | 9 MB | Regenerable | On `harness`: build or fetch the font of `fd0098a`, then `harness/inspect <font> --out harness/out/refitfd --curved auto`. The steps are in `harness/SPEC.md` |
| Loose pictures of the `536477e` list | 6 MB | The same pictures are inside `index.html` | Open the page |
| The referee's measurement caches | 25 MB each | Regenerable | Any `harness/inspect` run rebuilds them |
| Built fonts from CI runs | — | GitHub deletes them after a while | The build gives the same bytes on every machine (`build.sha256`). Rebuild from the commit |
| Screenshots of foundry sites | 3 MB | Other people's pages | The survey names each page |
| Logo rounds one to four | 3 MB | Superseded by round five | — |
| Working plans and one-off scripts | 0.3 MB | Superseded by the SPEC files | — |
| Screenshots of the site | 60 MB | The site itself is in `dist/` | Serve `dist/` and look |

The README lists two more, both older: the audio masters and the UFO masters.

## Running this from a fresh clone

Start at the repository root on current `origin/main`. Serving [the site](README.md#run-it-locally)
and running the six checks need only Python 3.10+ and Node (CI uses 24).
No package install, copied workspace files, local login or production access is needed.

```sh
git rev-parse --short HEAD
python3 -ESB -c "import hashlib,pathlib; print(hashlib.sha256(pathlib.Path('dist/WaltzWorks-Display.ttf').read_bytes()).hexdigest())"
python3 -ESB development-display/shell.py --check
node --no-global-search-paths development-display/check-site.cjs
node --no-global-search-paths scripts/check-beam.cjs
node --no-global-search-paths development-display/check-pairs.cjs
node --no-global-search-paths scripts/check-fonts.mjs
python3 -ESB scripts/check.py
```

All six checks should pass. The TTF should match [build.sha256](development-display/build.sha256)
and the published release must match [published.sha256](development-display/published.sha256).
Never run `release.py publish` to make a development check pass.
This smoke test does not rebuild the font or exercise a browser.

**Building the font needs more**, and CI is the reference for it
([font-build.yml](.github/workflows/font-build.yml)): Python 3.12, Node 24, the libraries in
`development-display/requirements.txt`, and HarfBuzz 8.3.0, which Ubuntu 24.04 installs.
Two things are loose: `numpy` and `scipy` have no pinned version there.

### Authorized Cloudflare work only

Preview uploads and production deploys need separate approval and Cloudflare access.

- Use `scripts/deploy.sh --dry-run` to check the upload, then `scripts/deploy.sh --production`
  for an approved deployment. The script checks the static site before upload and reads
  back the release from both hosts afterward. If a check fails after upload, inspect the
  deployment before retrying. Run `python3 scripts/check-host.py` to recheck without uploading.
- Deploys are manual. The account ID is in `wrangler.jsonc` (it is an identifier, not a
  credential), so only a token is needed: provide `CLOUDFLARE_API_TOKEN` in the environment,
  or use `npx wrangler@4.177.0 login --device` in a cloud terminal. A Conductor workspace
  holds the token as `CLOUDFLARE_WORKER_KEY`:
  `CLOUDFLARE_API_TOKEN="$CLOUDFLARE_WORKER_KEY" scripts/deploy.sh --production`.
  The token must allow editing Worker scripts and routes for that account and reading the
  `waltz.works` zone. Keep credentials outside the repository.
- To check access without changing anything: `npx wrangler@4.177.0 whoami`, then
  `npx wrangler@4.177.0 deployments status`.
- To show a build without publishing it: `npx wrangler@4.177.0 versions upload --tag <branch>-<commit>`.
  It leaves production alone. See the rule below for which address to hand out.
- The approved custom domain is in `wrangler.jsonc`. Further DNS changes need the designer.
- After a deploy, read the result from the live site. Do not trust the command's output.

### Previews: one address per build

**Rule: hand out the per-version address of a preview, and never a reusable alias.**

- Every upload prints a "Version Preview URL" like `https://64a12d50-waltz-work.w-oudshoorn.workers.dev`.
  The first part is the start of the version id. That address shows one build for ever.
- Do **not** pass `--preview-alias`. The alias `font-090` was used for three builds on
  25 December 2026 and must not be reused or handed out again.
- Versioned font paths are cached for one year. Reusing a preview address while
  revising a candidate can leave the browser displaying an earlier build of that version.
- Before you report a preview, download the font from the address you will hand out and
  compare its sha256 with the commit. The version string proves nothing.
- A judgement of a shape names the address it was made from. Then the build is known.

The first three builds of `refit`, each still at its own address (checked 26 December 2026). Later builds are listed in the pull request of their branch:

| Build of `refit` | Uploaded (UTC) | Address | Font sha256 |
|---|---|---|---|
| `d5a8b27` | 25 Dec 2026, 17:02 | https://c76f571b-waltz-work.w-oudshoorn.workers.dev | `5221a830…` |
| `7c3cd5f` | 25 Dec 2026, 19:19 | https://5c14fc9a-waltz-work.w-oudshoorn.workers.dev | `bac738a9…` |
| `2bfce23` | 25 Dec 2026, 20:59 | https://64a12d50-waltz-work.w-oudshoorn.workers.dev | `213737e9…` |

So two builds can be compared side by side in two tabs.

**Pushing needs access too:** write access to `wesoudshoorn/waltz` on GitHub.

**Screenshots** were made with a headless Chrome on one machine. No tool for them is in the
repository; any browser that can save a 2x screenshot will do.

The older `development-v07/` scripts are an engineering record and may need
path adjustments. The site checks use the tracked assets in `dist/`.

## Open work

Tracked as GitHub issues, written so that someone with no history can act on them. Labels:
`0.90`, `outline`, `release-blocker`, `needs-designer`, `site`, `method`, `design`. The original launch checklist is in the milestone
[Display 0.90](https://github.com/wesoudshoorn/waltz/milestone/1).

**The font**

| | |
|---|---|
| [#2](https://github.com/wesoudshoorn/waltz/issues/2) | `8` and `3`: the waist pinches to a point at thin weights |
| [#3](https://github.com/wesoudshoorn/waltz/issues/3) | Heavy `Ą`: a nib on the tail, new in `fd0098a` (the beam `Ø` half is withdrawn) |
| [#4](https://github.com/wesoudshoorn/waltz/issues/4) | Two nicks: the leg of `Ą` and the counter tip of narrow `Ø` |
| [#5](https://github.com/wesoudshoorn/waltz/issues/5) | `Œ`: the bottom notch is 11 to 13 units too deep |
| [#6](https://github.com/wesoudshoorn/waltz/issues/6) | `⑭` lost 10% of its height at 1000/80 and gained no room: undo the shrink |
| [#7](https://github.com/wesoudshoorn/waltz/issues/7) | 72 small construction faults in the rebuild, listed with their settings |
| [#8](https://github.com/wesoudshoorn/waltz/issues/8) | Kerning in 0.90 still needs human sign-off |
| [#9](https://github.com/wesoudshoorn/waltz/issues/9) | Ten symbols are still polygons: turn them into curves |
| [#10](https://github.com/wesoudshoorn/waltz/issues/10) | Publish Display 0.90: the steps, and what blocks them |
| [#14](https://github.com/wesoudshoorn/waltz/issues/14) | Beam `Ĺ` `Ļ` `Ľ` have no return where the plain beam `L` has one: bug or intent? |
| [#16](https://github.com/wesoudshoorn/waltz/issues/16) | `$` below width 100, weight 950 and up: the original issue concerns the narrow correction. Review the new all-width redraw on main |

**Design, not defects**

The designer decides whether to keep the redrawn signs.

| | |
|---|---|
| [#15](https://github.com/wesoudshoorn/waltz/issues/15) | Nine signs flagged in 0.89 now have redrawn candidates on main. With the dollar sign that makes ten |

**The site**

| | |
|---|---|
| [#11](https://github.com/wesoudshoorn/waltz/issues/11) | Download page design history |
| [#12](https://github.com/wesoudshoorn/waltz/issues/12) | Cloudflare custom domain for `waltz.works` |
| [#13](https://github.com/wesoudshoorn/waltz/issues/13) | Logo: pick one from the stripped-back set |

**The method**

| | |
|---|---|
| [#1](https://github.com/wesoudshoorn/waltz/issues/1) | Method: a clean report is clean only within what was examined, and distance must never rank |
