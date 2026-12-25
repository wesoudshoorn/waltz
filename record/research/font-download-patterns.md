# How foundries actually ship a variable font download

Research for the Huta Królewska download experience. Every page below was driven live in a
browser on 24 December 2026, not read about. Every byte count was measured by fetching the
real file.

---

## The headline: nobody subsets on download. One foundry subsets on *serving*, and it isn't a foundry.

**Not one of the fourteen sites tested lets you choose characters or axes and hand you a
file.** No pick-your-glyphs. No pick-your-axes. No pin-an-instance-and-download. The
dominant pattern is brutally simple: **one button, one ZIP, everything in it, and the file
size is never mentioned.**

Three sites get close, and each one misses in a way that is more instructive than a hit
would have been:

- **Google Fonts has genuine dynamic subsetting** — and keeps it entirely out of the
  download path. Their CSS API takes a `text=` parameter and returns a built-to-order
  WOFF2. For six characters it served **7,624 bytes with all 13 variable axes intact**,
  against **1,684,624 bytes** for the same family's download. That is a **221× reduction**,
  available to anyone, today, and completely invisible on the page where you press
  Download.
- **Recursive built the axis picker you are describing** — with a live file-size bar
  reading "≈27kb → 281kb". It emits a Google Fonts CSS URL. It does not emit a file. Their
  actual download is an unconfigurable 50 MB ZIP.
- **ABC Dinamo generates custom font files on the fly** — "our website generates
  personalized font files for you on the fly", in their words. They use that machinery to
  change which *alternate characters* are the default and to put *your own name* in the
  font menu. Never to make the file smaller. And it sits behind checkout.

The gap is not technical. The pipes exist and two of these three organisations already own
them. The gap is that **the download is understood as a licence hand-off, not as a
performance decision** — so the place where you would choose a subset is the one place
nobody has put a control.

### The measured reality: what actually lands

Downloads completed into isolated directories and inspected with `unzip -l`. Nothing
installed, nothing executed.

| Source | ZIP | Unzipped | Files | The one variable file you probably wanted | Waste |
|---|---|---|---|---|---|
| **Recursive** 1.085 | 50.4 MB | 115.6 MB | 240 | `Recursive_VF_1.085.ttf` — 2.38 MB | 21× |
| **Inter** 4.1 | 33.7 MB | 61.9 MB | 157 | `InterVariable.ttf` — 880 KB | 38× |
| **Fraunces** 1.000 | 14.8 MB | 20.4 MB | 348 | `Fraunces[SOFT,WONK,opsz,wght].ttf` — 360 KB | 41× |
| **Fontshare** Satoshi | 2.17 MB | 3.27 MB | 63 | `Satoshi-Variable.woff2` — 42.6 KB | 51× |
| **Google Fonts** Roboto Flex | built in-browser | 1.69 MB | 3 | the 1.68 MB TTF *is* the download | 1× |
| **Klim** test fonts | 13.4 MB (stated) | — | — | gated behind email | — |

Read the last column again. **The best-regarded free variable font download on the web
gives you 38 times the file you came for, and says nothing about it.** Fraunces ships 348
files to deliver one 360 KB typeface.

Google Fonts is the only one that ships *just* the variable font — three files, no statics,
no WOFF, no EOT. That restraint is worth more than any builder.

---

## Site by site

### Google Fonts — 2 clicks, zero size information, and a subsetter they hide from you

Specimen page → **Get font** → **Download all (1)**. Two clicks. No dialog asks you
anything.

![Google Fonts specimen](screenshots/download-patterns/googlefonts-01-specimen@2x.png)

The selection page puts **Get embed code** *above* **Download all**. The web path is the
promoted one; downloading is the fallback.

![Google Fonts download panel](screenshots/download-patterns/googlefonts-03-download-panel@2x.png)

**What's in the box.** The ZIP is assembled in your browser from a JSON manifest
(`/download/list?family=…`). Three entries: `OFL.txt`, `README.txt`, and one font —

```
RobotoFlex-VariableFont_GRAD,XOPQ,XTRA,YOPQ,YTAS,YTDE,YTFI,YTLC,YTUC,opsz,slnt,wdth,wght.ttf
```

A 108-character filename that lists every axis. It is the *only* place the download tells
you the font is variable or what it can do. For our six axes that convention would read
`Walzzeichen-VariableFont_<six tags>.ttf`.

**The hidden subsetter.** The hosted CSS splits Roboto Flex into six `unicode-range`
blocks — cyrillic-ext, cyrillic, greek, vietnamese, latin-ext, latin — at 66, 104, 68, 54,
144 and **195 KB**. A browser downloads only the ranges the page actually uses.

Add `&text=HUTAKR` to a `css2` request and the server builds a font for exactly those six
characters: **7,624 bytes, axes preserved** (`font-weight: 100 1000; font-stretch: 25%
151%`). The older `css` v1 endpoint does the same but collapses the font to a single static
instance — 1,368 bytes. Both work right now. Neither is mentioned anywhere a designer would
look.

### Recursive — the builder already exists, and it builds a URL instead of a file

Landing → **Download ↓** is one click to a 50 MB ZIP. But **Get Recursive** opens the
panel that matters.

Every axis gets a **Value / Range** toggle. Pin Weight to 400, or keep 300–800. Five axes,
each independently pinnable or rangeable.

![Recursive configure panel](screenshots/download-patterns/recursive-02-get-panel@2x.png)

Then the part nobody else has: a **live file-size bar**.

![Recursive filesize readout](screenshots/download-patterns/recursive-03-filesize@2x.png)

> Filesize ≈27kb — 281kb
> *Estimated size of woff2 file with a basic Latin character set. Actual results may vary.*

This is exactly the control being proposed, built and shipped. **And its output is an HTML
`<link>` tag pointing at Google's CDN, not a file.** The configurator feeds the serving
path. The download path is untouched.

The ZIP is also instructive: it contains a `Recursive_Web/woff2_variable_subsets/` folder
with **pre-built character-range subsets and a ready `fonts.css`** — latin, latin-ext,
latin-1, vietnamese, english-basic, punctuation. So Recursive *does* ship subsets. They are
baked at build time and handed over as files, not chosen by the user.

### ABC Dinamo — a real on-the-fly font generator, pointed at naming instead of size

Dinamo runs **Font Customizer**, a genuine server-side font builder.

![Dinamo Font Customizer](screenshots/download-patterns/dinamo-03-font-customizer@2x.png)

What it does, in their words: choose which **alternate characters** are your defaults, and
change the **font's name** so it shows up in everyone's font menu as yours. "Say you like
Diatype's double-story a over the single-story a: make that choice, and our website
generates personalized font files for you on the fly."

Three things to take from it:

1. **The trigger is right before checkout**, not on a product page. It is a purchase
   upgrade, not a download step.
2. **It is free**, deliberately. They use custom generation as a reason to buy, not a
   paid add-on.
3. **You can re-customize forever** from your account and pull a fresh batch. The build
   is treated as a living artefact, not a one-shot.

Nothing in it touches character-set size or axis count.

**The free path is the worst one on the site.** Trial fonts sit behind
`/form/request-trial-fonts`: a checkbox list of ~45 typefaces, then full name, email, and a
**mandatory** tick box that bundles licence agreement with marketing consent — "I'm happy
with Dinamo's Licensing Terms *and want updates on new fonts*".

![Dinamo trial form](screenshots/download-patterns/dinamo-05-trial-form@2x.png)

One detail here is genuinely good and worth stealing: **"Select all typefaces (~1gb 😱)"**.
The size warning appears on the one control where it changes behaviour, written in the
voice of the site rather than as a spec.

![Dinamo trial form gate](screenshots/download-patterns/dinamo-06-trial-form-gate@2x.png)

*Not submitted — this is a marketing opt-in with personal details.*

### Inter — one click, best explanation, 38× the payload

Landing → **Download ↓**. One click. The download starts by itself on arrival and the page
you land on is entirely about what to do next.

![Inter download page](screenshots/download-patterns/inter-02-download@2x.png)

It does three things right. The download fires without a second press. Installation
instructions appear immediately with an OS switcher. And it explains the thing most people
don't understand, in plain language:

> Variable fonts is a new format which allows you to choose any weight and optical size.
> […] Static fonts works with older software and uses a fixed set of predefined mixtures
> of weight and optical size.

Then it hands you **33.7 MB, 157 files, 62 MB unpacked**, to deliver an 880 KB font. The
13 MB `Inter.ttc` and 36 hinted WOFF2 statics come along whether you want them or not.
The page never mentions a number.

**The gap between how well Inter explains variable fonts and how little it helps you pick
one is the single clearest opportunity in this whole survey.**

### Klim Type Foundry — the only site that states the size and shows the character set

Family page → **Download test fonts** → email + licence tick → download. Two clicks plus
an email address.

![Klim test fonts](screenshots/download-patterns/klim-02-test-fonts@2x.png)

Klim is the only foundry here that does all three of these:

- **Prints the exact character set as glyphs**, set in the actual font:
  `ABC…XYZ abc…xyz 0123456789 .,-`
- **States the size up front**: "The **13.4 MB** download includes:"
- **Says what's variable and what isn't**: "All of our retail fonts as OTF and WOFF2 /
  *Some* of our retail fonts as Variable Fonts (VF) TTF and WOFF2"

So the one foundry that subsets the character set does it as **an editorial decision made
once**, not as a control. They decided what a trial needs, cut it to that, and told you
plainly what you're getting. No builder. No choices. It reads as confident rather than
limited.

One blemish: "Subscribe to emails about new font releases" ships **pre-ticked**.

### Grilli Type — the best free-download page of the paid foundries

**Trials** → name + email + EULA tick → **Download ↓**.

![Grilli Type trials](screenshots/download-patterns/grillitype-01-trials@2x.png)

What makes it the best of the gated set:

- **Newsletter is separate and explicitly "(optional)"** — the opposite of Dinamo's bundle.
- **Every family states its axis count** in the catalogue: "GT Alpina — 3 variable axes •
  70 styles", "GT Standard — 4 variable axes • 336 styles".

![Grilli Type axis counts](screenshots/download-patterns/grillitype-02-axes-listed@2x.png)

That is the entire answer to "how do you explain axes to someone who doesn't care": **a
count, next to the style count, as a spec line.** No builder, no slider, no jargon. Anyone
can read "3 variable axes" and move on.

- **The reduced trial character set is shown as glyphs**, same as Klim.
- Clear do's and don'ts list ("Use in design mockups" / "Use in any final, shipped work").

Still no file size, anywhere.

### Fontshare — the only per-item picker found, and it is *slower* than taking everything

Fontshare is the closest thing to a builder in the free world, and it is a cautionary tale.

![Fontshare family page](screenshots/download-patterns/fontshare-01-family@2x.png)

**The whole family is one click**: "Download Family", top right. 2.17 MB, 63 files.

**The selective path takes five.** Press "+ Add Style" on the styles you want, the header
flips to "2 Styles Selected", open that, land on a **Review / Use** drawer…

![Fontshare selection drawer](screenshots/download-patterns/fontshare-03-selection-panel@2x.png)

…switch to **Use**, read a licence line, and press **Proceed**.

![Fontshare Use panel](screenshots/download-patterns/fontshare-04-use-panel@2x.png)

So the careful user who only wants two weights does **five interactions and a licence
gate**; the user who takes everything does **one**. The product actively punishes
precision. That inversion is the trap to avoid.

And the picker is by *style*, not by axis or character — on a font advertised as "10 styles
Variable". Pick two styles from a variable family and it is not obvious what you even get.

What lands is also worth seeing: 63 files including **`.eot`** — a format dead since IE11 —
and four parallel copies of every weight (OTF, TTF, WOFF, WOFF2). The actual variable WOFF2
is 42.6 KB of a 2.17 MB download.

### Fraunces — teaches axes beautifully, then drops you on GitHub

The best axis explainer found anywhere. Each axis gets a live slider and a sentence a
non-typographer can read:

![Fraunces axis explainer](screenshots/download-patterns/fraunces-02-axis-explainer@2x.png)

> The Softness axis controls the "wetness" or "inkiness" of the typeface.

Four axes — SOFT, WONK, opsz, wght — each with its own named section, demo and plain-English
explanation. It even addresses the "I don't know what to do with a design space" problem
head-on, under the heading **"Instance gratification"**: over 100 predefined named instances
so you can navigate by name instead of by number.

Then **Download** is a single link to `github.com/undercasetype/Fraunces/releases` — a raw
GitHub releases page. **14.8 MB, 348 files**, to deliver a 360 KB variable font named
`Fraunces[SOFT,WONK,opsz,wght].ttf`.

Note the naming convention differs from Google's: square brackets, not `-VariableFont_`.
There is no standard here, and both are machine-readable rather than human-readable.

### Type Network — account-gated even for trials

Store page gives an **Instance** dropdown and shows `font-variation-settings: "wght" 100`
live as you move the slider — developer-facing, and honest about the mechanism.

![Type Network buy panel](screenshots/download-patterns/typenetwork-02-buy@2x.png)

Every style carries **TRIAL | BUY**. Pressing TRIAL hits "Sign in to your account". The
account area has **Orders / Your fonts / Web projects / Saved carts / Favorites** — "Web
projects" being the distributor pattern: they host and subset your webfonts for you, after
you've paid.

**Gated.** Did not create an account, so what the trial file actually contains is unknown.

### The rest, verified in one line each

| Site | Path to a file | Size shown? | Notes |
|---|---|---|---|
| **Pangram Pangram** | "Try for Free" → email → wait for an email | No | **You never get a file.** "It usually takes 3 to 5 minutes to get your files depending on the traffic." Only "key weights", not the family. |
| **Lineto** | "Get Trial" → full account creation | No | **12 fields** to try a font: email, password ×2, first, last, company, industry, address ×2, zip, city, country, phone. |
| **Commercial Type** | Trial button + Add to Cart per style | No | Pure cart model, no size, no axis info surfaced. |
| **Displaay** | "Download Free Full Trials" | No | Trial separated from buy; link is prominent and honest ("Full Trials"). |
| **Underware** | "download fonts" link next to "licensing" | No | Download and licence presented as peers, which reads well. |
| **General Type Studio** | Licence page only | No | No trial or direct download surfaced from the homepage. |
| **Monotype / Fonts.com** | "Buy at MyFonts." | No | The largest distributor punts to a storefront. No trial path found. |
| **v-fonts.com** | Catalogue, not a download | No | Filters by **character set** (Latin, Cyrillic, Greek, Arabic, Hebrew) and by licence — character set treated as a *discovery* facet, never a build option. |
| **Literata** | via Google Fonts | No | Same two-click Google flow. |

---

## The patterns that recur

**1. One button, one ZIP, everything in it.** Six of eight free downloads are a single
link to a fixed archive. The archive contains every format the foundry has ever built,
including dead ones (Fontshare still ships `.eot`).

**2. File size is not treated as the user's problem.** Two sites out of fourteen mention a
number: Klim ("13.4 MB") and Dinamo ("~1gb 😱"). Both do it as a *warning attached to a
specific choice*, not as a spec. Recursive shows a live estimate, but only inside the
webfont configurator. Everyone else is silent, including the ones shipping 50 MB.

**3. The web path and the desktop path have split completely.** Every site offers "embed
code / webfont CSS" and "download the files" as two different products. All the
intelligence — subsetting, axis ranges, `unicode-range` — lives on the web side. The
download side is a filing cabinet. Google Fonts even orders the buttons that way: embed
first, download second.

**4. Axes are communicated as a count, not as a control.** Grilli Type's "3 variable axes •
70 styles" is the industry's answer. Fraunces goes further with a named section per axis.
Nobody asks you to choose among them outside Recursive's webfont panel.

**5. Static vs variable is handled by shipping both and explaining afterwards.** Inter's
explainer is the model: both are in the box, with a paragraph telling you which to use and
why. Klim is more honest ("*some* of our retail fonts as Variable Fonts"). Nobody makes you
choose up front, and that is correct — the choice depends on software you have and they
don't.

**6. Free faces gate with email; paid faces gate with an account.** The free/paid split is
sharp. Free-to-download (Google, Inter, Recursive, Fraunces, Fontshare): no form at all.
Trial-of-paid (Dinamo, Klim, Grilli, Pangram, Lineto, Type Network): email minimum,
account maximum. **Our situation maps to the first group — and the first group never asks
for anything.**

---

## The anti-patterns

**The form before the download.** Lineto demands twelve fields including a phone number and
a street address to *try* a typeface. Dinamo demands name, email, and a tick box that
bundles the licence agreement with marketing consent so you cannot accept one without the
other. The cost is real: the whole point of a trial is to lower friction to evaluation.

**The download that isn't a download.** Pangram Pangram's "Try for Free" takes your email
and tells you to go check your inbox in 3–5 minutes. The user came for a font and left with
a pending email. This is the worst flow found.

**The precise path that costs more than the greedy one.** Fontshare: one click for all ten
styles, five clicks and a licence gate for two. Any builder that is slower than "give me
everything" will be used by nobody, and will make the people who try it feel punished for
caring.

**The picker whose question nobody can answer.** "Which styles do you want?" on a variable
family is already confusing — if it's variable, what does picking two styles mean? Asking
"which of six axes do you want?" is worse. Most people downloading a typeface do not know
what an axis is, cannot predict which they'll use, and will tick all of them to be safe —
at which point the control has cost everyone time and saved nobody bytes.

**The pre-ticked newsletter.** Klim. Grilli Type gets this right by marking it "(optional)"
and leaving it clear.

**Shipping dead formats by default.** `.eot` in 2026 (Fontshare). Every byte of it is
waste, and it makes the folder harder to read for the person trying to find the one file
they need.

**The beautiful explainer that ends at a GitHub releases page.** Fraunces spends a long,
gorgeous page teaching you what SOFT and WONK do, then hands you off to a bare asset list.
The care stops exactly where the user has to act.

---

## What I'd recommend for us

**Don't build the builder.** Nobody in the business does character-set or axis subsetting on
download, and the two organisations closest to it — Google and Recursive — both deliberately
route that capability to the *serving* path instead. Asking a visitor to pick axes is asking
a question most of them cannot answer, and Fontshare shows what happens when the careful
path costs more clicks than the greedy one.

**Build the thing nobody has: one honest default, with its size on the button.** One click
from the typeface page to a small ZIP holding the 985 KB variable font, a plain-text
licence, and nothing else. Put the number on the control — "Download — 985 KB" — because two
sites out of fourteen mention size at all, and both do it at exactly the moment it changes
a decision. That alone puts us ahead of Inter, which ships 38× what you need in silence.

**Offer one pinned static instance as a second link, not a builder.** "Just the Regular —
120 KB" next to the variable download covers the real reason someone would want a subset,
costs one pre-built file, and asks nobody to understand the design space. Follow Klim:
decide what most people need, cut it once, and say plainly what you cut.

**Put the real subsetting on the web path, where it belongs and where Google proved it
works.** Serve the font yourself with `unicode-range` splitting, or expose a copyable
`<link>` with the axis ranges baked in, à la Recursive — and show the live byte estimate
there. Six axes, 1,185 glyphs and 96% variation data is a *hosting* problem, not a
*downloading* one.

**Explain the axes as Fraunces does and count them as Grilli does.** One named section per
axis with a slider and a sentence of plain English on the specimen page; "6 variable axes"
as a spec line next to the glyph count. That teaches the person who doesn't know what a
variable font is, without making them decide anything to get the file.

**The one genuinely debatable call:** whether to ship static instances in the main ZIP at
all. Everyone does, and it is where all their bloat comes from. Our 1,185 glyphs across six
axes would generate an enormous static set. I'd ship variable-only by default with statics
as a separate, clearly-labelled download, and accept that a small number of people on old
software will need the second link. That is a deliberate break from every site surveyed, so
it is worth a decision rather than a default.

---

*Method: each site driven live with a headless browser on 24 December 2026; screenshots at
2×. Free archives downloaded into isolated directories and inspected with `unzip -l`;
nothing installed or executed, payloads deleted after measurement. Paid and account-gated
flows (Type Network, Monotype, all checkout paths) were documented up to the wall and not
breached. Coverage: eight sites walked in full, nine verified in a single pass.*
