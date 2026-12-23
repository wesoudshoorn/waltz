# Lab — Huta Król research

**This folder is supplementary. It is not the Waltz Work typeface, and it is not
part of the website.**

Waltz Work, in the repository root, is the finished face: six variable axes, a
shipped 0.88 release, a specimen site. This folder is an earlier, separate
investigation into the same subject matter — the rolling marks pressed into
steel beams at Huta Królewska (Königshütte) in Chorzów, Upper Silesia, in the
1930s.

It produced its own typeface, **Huta Król**, drawn parametrically from one
photographed beam. That font is *not* a draft of Waltz Work and was never merged
into it. The two were drawn independently, from overlapping evidence, and they
disagree in places. Where they disagree, Waltz Work is the one that shipped.

Nothing here is served. Cloudflare only ever sees `dist/`.

## What's worth reading

| Path | What it is |
| --- | --- |
| [`walzzeichen-research.md`](walzzeichen-research.md) | **Start here.** 1,170 lines on the rolling-mark technology itself: how the marks were cut, why the letterforms look the way they do, and what the evidence does and does not support. Every claim is tagged `[EVIDENCE]`, `[INFERENCE]` or `[DISPUTED]`. |
| [`huta-krol.md`](huta-krol.md) | The full write-up for this folder's own typeface: the verdict, the axes, what went wrong and how it was fixed. |
| [`research/IDENTIFICATION.md`](research/IDENTIFICATION.md) | The identification: vernacular toolmaker lettering, not a foundry face. ~90% confidence, and how that number was reached. |
| [`research/MEASUREMENTS.md`](research/MEASUREMENTS.md) | The numbers the drawing is built on. |
| [`shots/`](shots/) | Twelve 2× specimen screenshots — the fastest way to see what this font looks like. |
| [`specimen/index.html`](specimen/index.html) | A self-contained specimen page. Opens straight from `file://`. |

## What's in the rest of it

```
fonts/HutaKrol[CAST,wdth,wght].ttf   variable, 3 axes, 27 masters
fonts/HutaKrol[CAST,wdth,wght].woff2 same, for the web
fonts/static/*.ttf                   10 named instances
tools/                               the parametric drawing system
research/rectified*.png              the beam photograph, perspective-corrected
source/                              the beam photo and archive comparison scans
proof/overlay.png                    drawing measured against the photograph
requirements.txt                     Python dependencies for tools/
```

### Rebuilding the font

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python tools/build.py
```

`build.py` writes the UFO masters, the designspace and then the variable and
static fonts. **The UFO masters are not checked in** — they are 46 MB of
generated output that `build.py` reproduces from `tools/` and the measurements
in `research/`. The built fonts in `fonts/` are checked in, so you only need to
run the build if you want to change the drawing.

### History

The nine commits that made this are preserved above `lab/` in this repository's
history, imported with `git subtree`. They were developed in a separate local
repository before being folded in here.
