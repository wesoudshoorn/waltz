"""Build specimen/index.html — one self-contained file.

Fonts and photographs are base64-embedded, so the page opens from file:// on
any machine with no network and no loose assets.

    PYTHONPATH=tools ./.venv/bin/python tools/specimen.py
"""
from __future__ import annotations

import base64
import io
import os

import cv2

import charset as CS

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def b64_font(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def b64_img(path, width=1500, quality=82):
    im = cv2.imread(path)
    if im is None:
        raise SystemExit(f"missing image: {path}")
    h, w = im.shape[:2]
    if w > width:
        im = cv2.resize(im, (width, int(round(h * width / w))),
                        interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise SystemExit(f"encode failed: {path}")
    return base64.b64encode(buf.tobytes()).decode()


REFS = [
    ("1900-konigshutte-beam.png", "KÖNIGSHÜTTE ∙ 1900",
     "Beam web, near-frontal. The sharpest cut in the set and the best "
     "letterform source after the beam itself."),
    ("1901-konigshutte-rail.png", "KÖNIGSHÜTTE ∙ 1901",
     "Rail web. Same hand, a year later."),
    ("1934-1935-krolhuta-hutakrol.png", "KRÓL. HUTA → HUTA KRÓL ∙ 1934–35",
     "The changeover, on two rails photographed together. This is what dates "
     "the beam."),
    ("1934-hutakrol-sperenberg.png", "HUTA KRÓL. × 1934",
     "With the multiplication mark the mill set between name and year."),
    ("1936-hutakrol.png", "HUTA KRÓL × 1936", "Two years on, same punches."),
    ("1937-hutakrol-pkp.png", "P.K.P ⑳ 1937.S.HUTA KROL. →",
     "The full railway brand: works number in its surround, and the "
     "rolling-direction arrow."),
    ("1939-huta-pilsudski.png", "P.K.P ⑳ 1939 S.HUTA J.PIŁSUDSKI →",
     "After the 1938 rename. Gives Ł, J, D, I, S."),
    ("1941-konigshutte.png", "KÖNIGSHÜTTE 1941",
     "German again under occupation. The letterforms do not change."),
    ("1949-hk-blankensee.png", "H.K. 78 ∙ S.49", "Post-war, abbreviated."),
    ("1949-hk-blankensee-b.png", "H.K. ∙ S.49", "The same rail, second view."),
    ("1950-huta-kosciuszko.png", "P.K.R ⑳ 1950 ⊞S. HUTA KOSCIUSZKO",
     "The post-war name. Gives C, Z, O, R."),
    ("1958-bnde-asce.png", "B.N.D.E. 7540 A.S.C.E. Ⓚ 58",
     "A different works entirely — included because the idiom is identical. "
     "Gives E, 4, 5, 7, 0."),
]

# Checked letter by letter against the twelve plates and their index, not
# assumed. 6 came off (plate 03 reads 1936, so every digit is evidenced) and
# the LETTER X went on: the ✕ mark is evidenced, but no word on any plate
# contains an X. Seven letters, no digits.
EXTRAPOLATED = set("FMQVWXY")

ROWS = [
    ("Capitals", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    ("Polish", "ĄĆĘŁŃÓŚŹŻ"),
    ("Accented", "ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÔÕÖÙÚÛÜÝ"),
    ("Figures", "0123456789"),
    ("Punctuation", "., : ; ! ? ' \" ( ) [ ] / \\ - – — _ = + × ÷ % ° « » № → *"),
    ("Small caps (lowercase slots)", "abcdefghijklmnopqrstuvwxyz"),
]


def charset_html():
    out = []
    for label, chars in ROWS:
        cells = []
        for ch in chars:
            if ch == " ":
                continue
            mark = " extrap" if ch in EXTRAPOLATED else ""
            cells.append(f'<span class="cell{mark}">{escape(ch)}</span>')
        out.append(f'<div class="setrow"><h4>{label}</h4>'
                   f'<div class="cells">{"".join(cells)}</div></div>')
    return "\n".join(out)


def escape(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def lig_html():
    rows = []
    for name, comps, feat, why in CS.LIGATURES:
        txt = "".join(c if len(c) == 1 else {"Oacute": "Ó"}.get(c, c)
                      for c in comps)
        rows.append(
            f'<tr><td class="lg off">{escape(txt)}</td>'
            f'<td class="lg on">{escape(txt)}</td>'
            f'<td class="why">{escape(why)}</td></tr>')
    return "\n".join(rows)


def main():
    vf = b64_font(os.path.join(HERE, "fonts", "HutaKrol[CAST,wdth,wght].woff2"))
    beam = b64_img(os.path.join(HERE, "source", "beam.png"), 1600)
    overlay = b64_img(os.path.join(HERE, "proof", "overlay.png"), 1900, 86)
    rect = b64_img(os.path.join(HERE, "research", "rectified.png"), 1900, 86)
    refs = []
    for fn, title, note in REFS:
        refs.append((b64_img(os.path.join(HERE, "source", "refs", fn), 900, 78),
                     title, note))
    ref_html = "\n".join(
        f'<figure class="ref"><img src="data:image/jpeg;base64,{d}" alt="{escape(t)}">'
        f'<figcaption><b>{escape(t)}</b>{escape(n)}</figcaption></figure>'
        for d, t, n in refs)

    html = TEMPLATE.format(
        vf=vf, beam=beam, overlay=overlay, rect=rect,
        refs=ref_html, charset=charset_html(), ligs=lig_html())
    out = os.path.join(HERE, "specimen", "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write(html)
    print(f"wrote {out}  {os.path.getsize(out) / 1e6:.2f} MB")


TEMPLATE = r"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Huta Król — a typeface rolled into steel</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
@font-face {{
  font-family: "Huta Krol";
  src: url(data:font/woff2;base64,{vf}) format("woff2-variations");
  font-weight: 300 900;
  font-stretch: 85% 115%;
  font-display: block;
}}

:root {{
  --wght: 400;
  --cast: 55;
  --wdth: 100;
  --ink: #ece9e4;
  --dim: #8d8882;
  --rule: #332f2c;
  --red: #d8482e;
  --bg: #16181a;
  --panel: #1d2023;
}}

* {{ box-sizing: border-box; }}
html {{ background: var(--bg); }}
body {{
  margin: 0;
  background:
    radial-gradient(120% 80% at 50% -10%, #23262a 0%, var(--bg) 62%);
  color: var(--ink);
  font: 400 15px/1.6 ui-sans-serif, -apple-system, "Helvetica Neue", sans-serif;
  -webkit-font-smoothing: antialiased;
}}
.huta {{
  font-family: "Huta Krol";
  font-variation-settings: "wght" var(--wght), "CAST" var(--cast), "wdth" var(--wdth);
}}
.wrap {{ max-width: 1240px; margin: 0 auto; padding: 0 32px; }}
section {{ padding: 72px 0; border-top: 1px solid var(--rule); }}
section:first-of-type {{ border-top: 0; }}
h2 {{
  font: 600 11px/1 ui-sans-serif, sans-serif;
  letter-spacing: .22em; text-transform: uppercase;
  color: var(--dim); margin: 0 0 6px;
}}
h3 {{ font: 400 22px/1.35 ui-serif, Georgia, serif; margin: 0 0 28px; max-width: 62ch; }}
p {{ max-width: 68ch; color: #c3bfba; }}
small, .note {{ color: var(--dim); font-size: 13px; }}
b.k {{ color: var(--ink); font-weight: 600; }}

/* ---------- masthead ---------- */
.hero {{ padding: 64px 0 56px; }}
.hero .kicker {{
  font: 600 11px/1 ui-sans-serif, sans-serif; letter-spacing: .26em;
  text-transform: uppercase; color: var(--red); margin-bottom: 22px;
}}
.hero .title {{
  font-family: "Huta Krol";
  font-variation-settings: "wght" 500, "CAST" 62, "wdth" 100;
  font-size: clamp(42px, 8.4vw, 118px);
  line-height: .96; letter-spacing: .01em; margin: 0 0 10px;
}}
.hero .sub {{ color: var(--dim); max-width: 60ch; margin-top: 22px; }}
.shots {{ display: grid; gap: 14px; margin-top: 40px; }}
.shots img {{ width: 100%; display: block; border: 1px solid var(--rule); }}
figcaption {{ color: var(--dim); font-size: 12.5px; padding-top: 8px; }}
figcaption b {{ color: var(--ink); display: block; font-weight: 600; }}
.side-by-side {{ display: grid; grid-template-columns: 1fr; gap: 18px; }}
.render-strip {{
  background: #0f1113; border: 1px solid var(--rule); padding: 30px 26px;
  overflow: hidden;
}}
.render-strip .line {{
  font-family: "Huta Krol";
  font-variation-settings: "wght" 420, "CAST" 58, "wdth" 100;
  font-size: clamp(26px, 5.3vw, 74px); line-height: 1.1; white-space: nowrap;
}}

/* ---------- controls ---------- */
.controls {{
  position: sticky; top: 0; z-index: 10;
  background: rgba(22,24,26,.92); backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--rule);
  padding: 14px 0;
}}
.controls .wrap {{ display: flex; gap: 28px; align-items: center; flex-wrap: wrap; }}
.ctl {{ display: flex; gap: 10px; align-items: center; min-width: 210px; flex: 1; }}
.ctl label {{
  font: 600 10.5px/1 ui-sans-serif, sans-serif; letter-spacing: .14em;
  text-transform: uppercase; color: var(--dim); width: 44px;
}}
.ctl.lead label {{ color: var(--red); }}
.ctl input {{ flex: 1; accent-color: var(--red); }}
.ctl output {{
  font: 500 12px/1 ui-monospace, monospace; color: var(--ink);
  width: 34px; text-align: right;
}}
.ctl .ends {{ font-size: 10.5px; color: #6c6865; width: 100%; }}

/* ---------- character set ---------- */
.setrow {{ margin-bottom: 30px; }}
.setrow h4 {{
  font: 600 10.5px/1 ui-sans-serif, sans-serif; letter-spacing: .16em;
  text-transform: uppercase; color: var(--dim); margin: 0 0 12px;
}}
.cells {{ display: flex; flex-wrap: wrap; gap: 6px; }}
.cell {{
  font-family: "Huta Krol";
  font-variation-settings: "wght" var(--wght), "CAST" var(--cast), "wdth" var(--wdth);
  font-size: 34px; line-height: 1;
  min-width: 56px; height: 62px;
  display: flex; align-items: center; justify-content: center;
  background: var(--panel); border: 1px solid var(--rule);
}}
.cell.extrap {{ border-color: #6a3328; color: #f0a593; }}
.legend {{ display: flex; gap: 20px; align-items: center; margin-top: 10px; }}
.swatch {{ width: 13px; height: 13px; background: var(--panel);
  border: 1px solid #6a3328; display: inline-block; vertical-align: -2px; }}

/* ---------- sizes ---------- */
.size {{ border-top: 1px solid var(--rule); padding: 22px 0; display: grid;
  grid-template-columns: 54px 1fr; gap: 22px; align-items: baseline; }}
.size .px {{ font: 500 11px/1 ui-monospace, monospace; color: var(--dim); }}
.size .txt {{
  font-family: "Huta Krol";
  font-variation-settings: "wght" var(--wght), "CAST" var(--cast), "wdth" var(--wdth);
}}

/* ---------- tables ---------- */
table {{ width: 100%; border-collapse: collapse; }}
td, th {{ text-align: left; padding: 13px 10px; border-top: 1px solid var(--rule);
  vertical-align: middle; }}
th {{ font: 600 10.5px/1 ui-sans-serif, sans-serif; letter-spacing: .14em;
  text-transform: uppercase; color: var(--dim); border-top: 0; }}
.lg {{ font-family: "Huta Krol"; font-size: 40px; line-height: 1;
  font-variation-settings: "wght" var(--wght), "CAST" var(--cast), "wdth" var(--wdth);
  width: 130px; }}
.lg.off {{ font-feature-settings: "dlig" 0; color: var(--dim); }}
.lg.on {{ font-feature-settings: "dlig" 1; }}
.why {{ color: #c3bfba; font-size: 13.5px; }}

/* ---------- kerning ---------- */
.kern {{ font-family: "Huta Krol"; font-size: clamp(22px, 3.4vw, 42px);
  line-height: 1.5; margin: 0 0 4px; max-width: none;
  font-variation-settings: "wght" var(--wght), "CAST" var(--cast), "wdth" var(--wdth); }}
.kern.nokern {{ font-kerning: none; color: var(--dim); }}
.pairlabel {{ font: 500 10.5px/1 ui-monospace, monospace; color: var(--dim);
  margin: 26px 0 6px; }}

/* ---------- axis ramp ---------- */
.ramp {{ display: grid; gap: 2px; }}
.ramp .step {{ display: grid; grid-template-columns: 76px 1fr; gap: 18px;
  align-items: center; background: var(--panel); padding: 12px 16px; }}
.ramp .lab {{ font: 500 11px/1.4 ui-monospace, monospace; color: var(--dim); }}
.ramp .word {{ font-family: "Huta Krol"; font-size: clamp(26px, 4.6vw, 52px);
  line-height: 1.05; }}
.grid2 {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }}
.grid3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
.card {{ background: var(--panel); border: 1px solid var(--rule); padding: 20px; }}
.card .big {{ font-family: "Huta Krol"; font-size: 46px; line-height: 1.15;
  font-variation-settings: "wght" var(--wght), "CAST" var(--cast), "wdth" var(--wdth); }}
.ss02 {{ font-feature-settings: "ss02" 1; }}
.ss03 {{ font-feature-settings: "ss03" 1; }}
.ss01 {{ font-feature-settings: "ss01" 1; }}
.smcp {{ font-feature-settings: "c2sc" 1, "smcp" 1; }}
.ref {{ margin: 0; }}
.ref img {{ width: 100%; display: block; border: 1px solid var(--rule);
  filter: saturate(.35) contrast(1.06); }}
footer {{ padding: 60px 0 90px; color: var(--dim); font-size: 13px; }}
@media (max-width: 760px) {{
  .grid2, .grid3 {{ grid-template-columns: 1fr; }}
  .wrap {{ padding: 0 20px; }}
}}
</style>

<div class="controls">
  <div class="wrap">
    <div class="ctl lead">
      <label for="cast">Cast</label>
      <input id="cast" type="range" min="0" max="100" step="1" value="55">
      <output id="castv">55</output>
    </div>
    <div class="ctl">
      <label for="wght">Wght</label>
      <input id="wght" type="range" min="300" max="900" step="1" value="400">
      <output id="wghtv">400</output>
    </div>
    <div class="ctl">
      <label for="wdth">Wdth</label>
      <input id="wdth" type="range" min="85" max="115" step="1" value="100">
      <output id="wdthv">100</output>
    </div>
  </div>
</div>

<div class="wrap">

<header class="hero">
  <div class="kicker">Walzzeichen ∙ Huta Królewska, Chorzów ∙ c. 1934–38</div>
  <div class="title huta">HUTA KRÓL.<br>N.P. 28</div>
  <p class="sub">A typeface taken from a rolling mark on a steel beam. Not a
  revival of a typeface — there was never a typeface. These letters were cut in
  reverse, by hand, into a hardened steel finishing roll, and every decision in
  them was made by a toolmaker protecting that roll.</p>
</header>

<section>
  <h2>The artefact</h2>
  <h3>The photograph, and the same line set in the font.</h3>
  <div class="side-by-side">
    <figure class="shots">
      <img src="data:image/jpeg;base64,{beam}" alt="Cast lettering on a steel beam">
      <figcaption><b>Source</b>Raised capitals on the web of an I-beam,
      photographed at a steep oblique from below.</figcaption>
    </figure>
    <div class="render-strip">
      <div class="line">HUTA KRÓL. N.P. 28</div>
    </div>
  </div>
  <p style="margin-top:28px"><b class="k">N.P. 28</b> is not № 28. N.P. is
  <i>Normalprofil</i>, the German standard beam-profile code that survived into
  the Polish-administered mill; 28 is the beam's height in centimetres. The
  font carries both: a drawn № for the abbreviation, and an NP ligature for the
  artefact's own form.</p>
</section>

<section>
  <h2>Proof of fit</h2>
  <h3>The drawn letters laid over the perspective-corrected photograph.</h3>
  <figure class="shots">
    <img src="data:image/jpeg;base64,{rect}" alt="Perspective-corrected beam lettering">
    <figcaption><b>Rectified</b>Two-vanishing-point metric rectification, from
    hand-read landmarks and a focal-length prior. The two world axes come out
    87.4° apart instead of 90° — that is the error bar, stated rather than
    hidden.</figcaption>
  </figure>
  <figure class="shots" style="margin-top:22px">
    <img src="data:image/jpeg;base64,{overlay}" alt="Drawn outlines over the photograph">
    <figcaption><b>Overlay</b>Set at the photograph's own cap height on its own
    baseline, with the font's own advance widths and no per-letter nudging.
    Each word is placed at its own x — in a hand-cut mark the gaps between
    words are not a font metric. HUTA KRÓL. sits on the casting; N.P. 28 is in
    the area where the relief has almost gone, so alignment there is
    approximate.</figcaption>
  </figure>
</section>

<section>
  <h2>Two things the plates corrected</h2>
  <h3>Both were wrong in a way that only shows when you go back to the
  photograph instead of trusting the written description of it.</h3>
  <div class="grid2">
    <div class="card">
      <div class="big">AKVWXY</div>
      <p class="note"><b class="k">Feet square to the baseline.</b> A milling
      cutter leaves a butt end, square to the <i>stroke</i>, so a diagonal
      drawn down to the baseline stops on a slant. The castings do not: plate
      03 shows flat, horizontal feet on the A and the K. So every diagonal is
      now run <i>past</i> the line it ends on and the glyph is clipped back to
      it. Seven letters changed; nothing else did.</p>
    </div>
    <div class="card">
      <div class="big">HHHH&nbsp;SASSAFRAS</div>
      <p class="note"><b class="k">A millimetre of wander.</b> The castings
      wander about 4.5% of cap — baselines not level, heights varying, the odd
      letter a degree off vertical. Keeping all of it gives an unusable face;
      keeping none gives a dead one. So each letter carries a fixed wobble of
      its own: ±1% in height, ±0.4°. <b>Per letter, not per occurrence</b> —
      the toolmaker cut each letter into the roll exactly once, so every beam
      that roll stamped carried the same letter with the same wobble. A random
      jitter would be the lie here.</p>
    </div>
  </div>
</section>

<section>
  <h2>The axis that matters</h2>
  <h3>CAST is not a weight axis. It is the state of the roll: a small sharp
  cutter on fresh steel at one end, a worn roll with a large radius at the
  other.</h3>
  <div class="ramp">
    <div class="step"><div class="lab">CAST 0<br>fresh roll</div>
      <div class="word huta" style="font-variation-settings:'wght' 420,'CAST' 0,'wdth' 100">HUTA KRÓL. ÓGK</div></div>
    <div class="step"><div class="lab">CAST 25</div>
      <div class="word huta" style="font-variation-settings:'wght' 420,'CAST' 25,'wdth' 100">HUTA KRÓL. ÓGK</div></div>
    <div class="step"><div class="lab">CAST 55<br>the beam</div>
      <div class="word huta" style="font-variation-settings:'wght' 420,'CAST' 55,'wdth' 100">HUTA KRÓL. ÓGK</div></div>
    <div class="step"><div class="lab">CAST 80</div>
      <div class="word huta" style="font-variation-settings:'wght' 420,'CAST' 80,'wdth' 100">HUTA KRÓL. ÓGK</div></div>
    <div class="step"><div class="lab">CAST 100<br>worn out</div>
      <div class="word huta" style="font-variation-settings:'wght' 420,'CAST' 100,'wdth' 100">HUTA KRÓL. ÓGK</div></div>
  </div>
  <p style="margin-top:26px">Wear is staged, because a roll does not lose
  everything at once. Outer corners round over first and inner angles fill with
  scale. Only after the roll is about a third gone does fine detail start to
  die: the acute shortens and lies down, G's bar pulls back into its bowl, the
  arrow's head blunts. The stroke swelling comes last, and it is the coarsest
  effect of all.</p>
  <p><b class="k">Nothing reflows.</b> The black width of a letter is set by the
  width table, not by the stroke, so a letter fattens inwards and its outer box
  stays put. Pull wght or CAST and the line length does not change.</p>
</section>

<section>
  <h2>Character set</h2>
  <h3>Caps-only, with true small caps in the lowercase slots. A rolled mill
  brand has no lowercase; inventing one would be fiction dressed as revival.</h3>
  {charset}
  <div class="legend note"><span><span class="swatch"></span> no evidence in
  any of the twelve plates — extrapolated by stated rule, and named here so
  nobody mistakes it for a finding. Seven letters, no digits: the plate index
  was checked letter by letter rather than taken on trust, which put <b>6</b>
  back on the evidence (plate 03 reads 1936) and moved the <b>letter X</b> off
  it — the ✕ <i>mark</i> is evidenced, but no word on any plate contains
  an X.</span></div>
</section>

<section>
  <h2>The mill's own marks</h2>
  <h3>Six things the castings have that a text face does not.</h3>
  <div class="grid3">
    <div class="card">
      <div class="big ss02">20</div>
      <p class="note"><b class="k">ss02</b> — the works number Huta Królewska
      was given by the Ministry of Railways. The elongated <b>two-cell</b>
      frame of 1937–39: an inner cell tight around the digits and a second,
      empty cell beside it. Contextual, so a run of any length gets one
      frame. The frame is cut lighter than the digits, as on the rails. The
      empty cell is sized from the digits, not guessed: on plate 05 the void
      measures 39px against a 38px number.</p>
    </div>
    <div class="card">
      <div class="big ss03">20</div>
      <p class="note"><b class="k">ss03</b> — the same number in the oval
      ring of 1934–35. The <i>date</i> decides which surround, not taste, so
      neither is a variant of the other — plates 05 and 07 carry the boxed
      form, plates 06 and 08 the round one. A true ellipse: the ring curves
      over the digits rather than running straight across them, and its
      height is solved for, so the curve still clears the 2 and the 0 where
      it passes their outer edges.</p>
    </div>
    <div class="card">
      <div class="big">1937 →</div>
      <p class="note"><b class="k">U+2192</b> — the rolling direction, pointing
      at the head end of the ingot, which is the inferior end. A <b>drawn
      archery arrow</b>, 5–7× cap long: three paired barbs of fletching, a
      hairline shaft at a third of the letter stroke, and an open two-barb
      head. Not a symbol, and not short.</p>
    </div>
    <div class="card">
      <div class="big">HUTA × 1936</div>
      <p class="note"><b class="k">U+00D7</b> — not a maths sign. It is the
      Roman numeral <b>X, the production month</b> — October — set between
      name and year on the 1934 and 1936 castings. Measured off plate 03 at
      <b>95 × 81 px</b> beside caps of 81–89: the same height as the capitals
      and <b>1.17× as wide</b>, which is twice the width of an ordinary
      letter here. Crossing <i>above</i> centre.</p>
    </div>
    <div class="card">
      <div class="big ss01">TA TA</div>
      <p class="note"><b class="k">ss01</b> — the beam's own worn T, with the
      arm turned down at one end. Kept as an alternate, not made the default.</p>
    </div>
    <div class="card">
      <div class="big smcp">Chorzów</div>
      <p class="note"><b class="k">smcp / c2sc</b> — small caps are a redraw at
      x-height with the stroke compensated, not a shrunk capital. Figures come
      along with them.</p>
    </div>
  </div>
</section>

<section>
  <h2>Ligatures</h2>
  <h3>Discretionary only — a caps face must never auto-ligate common pairs.
  Every one of these exists because two letters actually collide.</h3>
  <table>
    <tr><th>Off</th><th>On</th><th>Why it exists</th></tr>
    {ligs}
  </table>
</section>

<section>
  <h2>Spacing and kerning</h2>
  <h3>Sidebearings come from four classes, not per-glyph guessing. Adjacent
  cuts weaken the roll face between them, so the default fit is open.</h3>

  <div class="pairlabel">KERNING OFF</div>
  <p class="kern nokern">AVAST LTVY PATAW TO. KRÓL</p>
  <div class="pairlabel">KERNING ON</div>
  <p class="kern">AVAST LTVY PATAW TO. KRÓL</p>

  <div class="pairlabel">POLISH</div>
  <p class="kern">ZAŻÓŁĆ GĘŚLĄ JAŹŃ</p>
  <p class="kern">ŁÓDŹ ∙ ŚWIĘTOKRZYSKIE ∙ CHORZÓW</p>
  <div class="pairlabel">DUTCH</div>
  <p class="kern">'S-HERTOGENBOSCH ∙ IJMUIDEN</p>
  <div class="pairlabel">GERMAN</div>
  <p class="kern">WALZWERK KÖNIGSHÜTTE OBERSCHLESIEN 1935</p>
</section>

<section>
  <h2>At size</h2>
  <h3>The same line, 10px to 120px. The counters have to survive at the bottom
  and the fillets have to look deliberate at the top.</h3>
  <div class="size"><div class="px">10</div><div class="txt" style="font-size:10px">HUTA KRÓLEWSKA ∙ CHORZÓW ∙ GÓRNY ŚLĄSK ∙ NORMALPROFIL 28 ∙ WALZWERK KÖNIGSHÜTTE 1935</div></div>
  <div class="size"><div class="px">16</div><div class="txt" style="font-size:16px">HUTA KRÓLEWSKA ∙ CHORZÓW ∙ GÓRNY ŚLĄSK ∙ NORMALPROFIL 28</div></div>
  <div class="size"><div class="px">24</div><div class="txt" style="font-size:24px">HUTA KRÓLEWSKA ∙ CHORZÓW ∙ GÓRNY ŚLĄSK</div></div>
  <div class="size"><div class="px">48</div><div class="txt" style="font-size:48px">HUTA KRÓLEWSKA 1935</div></div>
  <div class="size"><div class="px">120</div><div class="txt" style="font-size:120px;line-height:1.02">KRÓL.</div></div>
</section>

<section>
  <h2>Named instances</h2>
  <h3>Ten of them, plus the whole continuous space between.</h3>
  <div class="grid3">
    <div class="card"><div class="big" style="font-variation-settings:'wght' 300,'CAST' 55,'wdth' 100">Light</div></div>
    <div class="card"><div class="big" style="font-variation-settings:'wght' 400,'CAST' 55,'wdth' 100">Regular</div></div>
    <div class="card"><div class="big" style="font-variation-settings:'wght' 700,'CAST' 55,'wdth' 100">Bold</div></div>
    <div class="card"><div class="big" style="font-variation-settings:'wght' 900,'CAST' 55,'wdth' 100">Black</div></div>
    <div class="card"><div class="big" style="font-variation-settings:'wght' 400,'CAST' 0,'wdth' 100">Crisp</div></div>
    <div class="card"><div class="big" style="font-variation-settings:'wght' 400,'CAST' 100,'wdth' 100">Worn</div></div>
    <div class="card"><div class="big" style="font-variation-settings:'wght' 400,'CAST' 55,'wdth' 85">Condensed</div></div>
    <div class="card"><div class="big" style="font-variation-settings:'wght' 400,'CAST' 55,'wdth' 115">Expanded</div></div>
    <div class="card"><div class="big" style="font-variation-settings:'wght' 900,'CAST' 100,'wdth' 100">Black Worn</div></div>
    <div class="card"><div class="big" style="font-variation-settings:'wght' 300,'CAST' 0,'wdth' 100">Light Crisp</div></div>
  </div>
</section>

<section>
  <h2>The evidence</h2>
  <h3>Twelve plates, 1900 to 1958. The letterforms barely move in half a
  century, because the constraint never moved.</h3>
  <div class="grid2">{refs}</div>
</section>

<footer>
  <p>Huta Król ∙ drawn parametrically from cutter paths, built with fontTools,
  ufoLib2 and fontmake ∙ variable: wght 300–900, CAST 0–100, wdth 85–115 ∙
  232 glyphs ∙ fontbakery check-universal: 0 FAIL.</p>
</footer>

</div>

<script>
const root = document.documentElement;
for (const id of ["wght", "cast", "wdth"]) {{
  const el = document.getElementById(id);
  const out = document.getElementById(id + "v");
  const set = () => {{ root.style.setProperty("--" + id, el.value); out.value = el.value; }};
  el.addEventListener("input", set);
  set();
}}
</script>
</html>
"""


if __name__ == "__main__":
    main()
