# Walzzeichen / cechy hutnicze — research for the Huta Królewska beam typeface

**Subject:** the rolling mark on an I-beam reading `HUTA KRÓL. NP 28`, Huta Królewska
(formerly Königshütte, now Chorzów, Upper Silesia), c. 1934–38, plus twelve related marks on
rails and beams from the same mill and its neighbours.

**How to read this document.** Every claim is tagged:

- **[EVIDENCE]** — visible in the supplied photographs, or stated by a cited source.
- **[INFERENCE]** — my reasoning from mechanics or from the evidence. Not sourced. Treat as a
  hypothesis that happens to fit, not as a fact.
- **[DISPUTED]** — sources disagree, or the evidence contradicts a source.

---

## 0. Build parameters — the numbers in one place

Everything here is derived and argued in §4 and §5. This section is the lift-and-use summary
for a parametric model. **No absolute dimensions exist** — no supplied photograph contains a
scale — so everything is expressed as a ratio. The one absolute anchor is the modern Polish
rail spec (cap height 20–25 mm, relief 0.8–1.5 mm), which is **[EVIDENCE]** but **modern**, not
contemporary with the subject beam.

### 0.1 Core proportions

| Parameter | Value | Tag |
|---|---|---|
| Cap height (absolute anchor) | 20–25 mm | [EVIDENCE] — modern PKP spec |
| Relief height (how proud the letter stands) | 0.8–1.5 mm | [EVIDENCE] — modern PKP spec |
| **Depth : cap height** | **≈ 1 : 20** | [EVIDENCE] — from the two above |
| **Stroke width : cap height** | **0.12 – 0.16** | [EVIDENCE] — measured off the beam photograph |
| Stroke width, absolute | ≈ 2.5 – 4 mm | [INFERENCE] — the two above combined |
| **Depth : stroke width** | **≈ 1 : 3** | [INFERENCE] — arithmetic |
| Cutter diameter | = stroke width (one pass per stroke) | [INFERENCE] |
| **Minimum internal radius : stroke width** | **≥ 0.5** | [INFERENCE] |
| Minimum internal radius : cap height | 0.06 – 0.08 | [INFERENCE] |
| **Apply minimum radius to** | every junction, without exception | [INFERENCE] |
| Minimum counter width : stroke width | ≥ 1.5 | [INFERENCE] |
| Terminal shape | flat end, corner radius = 0.5 × stroke | [EVIDENCE] |

### 0.2 Draft (the release taper on every stroke wall)

| Parameter | Value | Tag |
|---|---|---|
| Draft angle per side | 5 – 10° (use 7°) | [INFERENCE] — general tooling practice, no Walzzeichen source found |
| Taper per side, absolute | 0.10 – 0.18 mm | [INFERENCE] — arithmetic at 7° |
| **Base is wider than top by** | **4 – 7 % of stroke width** | [INFERENCE] |
| Optical consequence | invisible as width; shows as a **soft bevelled shoulder** | [INFERENCE] |
| **Hard outline anywhere on the letter** | **none** — no surface is perpendicular to the base | [INFERENCE] |

### 0.3 Weight tiers within a single mark

Not one weight. Three were cut in separate passes, at separate times, with visibly different
depth. **[EVIDENCE — 2018 roll photographs and the 1937 rail]**

| Tier | Contents | Weight, relative to primary |
|---|---|---|
| Primary | mill name (`HUTA KRÓL`, `HK`) | **1.00** |
| Secondary | profile code, year, works number digits | **0.60 – 0.80** |
| Hairline | the `20` frame, month dots, arrow shaft | **0.30 – 0.50** |

### 0.4 Spacing

| Parameter | Value | Tag |
|---|---|---|
| Default sidebearing : stroke width | ≥ 0.8 – 1.0 | [INFERENCE] |
| Word space : letter space | 2 – 4 × | [EVIDENCE] |
| Element separator space (`1937 . S . HUTA KROL .`) : letter space | 4 – 6 × | [EVIDENCE] |
| Mark repeat distance along the product | 2.67 m (π × 850 mm roll) | [EVIDENCE] |

### 0.5 Variable axis endpoints

Axis runs **fresh cut (0)** → **worn roll (100)**. See §4.10 for the full characterisation and
§4.12 for the staging order.

| Parameter | At 0 (fresh) | At 100 (worn) | Tag |
|---|---|---|---|
| **Apparent stroke width** | nominal | **+10 to +25 %** | [INFERENCE] |
| **Apparent depth / relief** | nominal | **−40 to −60 %** | [INFERENCE] |
| Internal corner radius | 0.5 × stroke | grows toward 1.0 – 1.5 × stroke | [INFERENCE] |
| `A` apex | flat, two obtuse corners visible | merged into a single rounded cap | [EVIDENCE] |
| Counters | open, clean | filling; `8` upper counter closes first | [EVIDENCE] |
| Uniformity along the line | even | **uneven** — one end can be near-fresh | [EVIDENCE] |

> **The counter-intuitive rule: worn is WIDER and SHALLOWER at the same time.** A worn groove
> is a rounded trough, so the printed letter spreads while its shadow weakens. Do not implement
> worn as blur, and do not implement it as a lighter weight. It is a *fatter* letter with a
> *weaker* shadow.

### 0.6 The arrow

| Parameter | Value | Tag |
|---|---|---|
| **Shaft weight : letter stroke** | **0.30 – 0.50** | [EVIDENCE] |
| **Total length : cap height** | **5 – 7 ×** | [EVIDENCE] |
| **Head included angle** | **20 – 25°** | [EVIDENCE] |
| **Head length : cap height** | **1.0 – 1.5 ×** | [EVIDENCE] |
| Head fill | **open** — two barbs, not a solid triangle | [EVIDENCE] |
| Fletching barb count | 3 above + 3 below, paired | [EVIDENCE] |
| Fletching barb angle, back from shaft | 35 – 45° | [EVIDENCE] |
| Fletching barb length : cap height | 0.5 – 0.8 × | [EVIDENCE] |
| Fletching occupies | first ~20 % of total length | [EVIDENCE] |
| Vertical position | shaft on the optical centreline (mid-cap), not the baseline | [EVIDENCE] |
| Post-1970 / modern variant | fletching absent; plain shaft + head | [EVIDENCE] |

### 0.7 The `✕`

| Parameter | Value | Tag |
|---|---|---|
| Height : adjacent digit cap height | 1.00 – 1.05 | [EVIDENCE] |
| Width : own height | 0.95 – 1.05 (essentially square) | [EVIDENCE] |
| **Crossing point height** | **52 – 55 % of height — ABOVE optical centre** | [EVIDENCE] |
| Arm weight | equal, = letter stroke, no contrast | [EVIDENCE] |
| Terminals | square, blunt, standard corner radius | [EVIDENCE] |
| Overshoot past crossing | none — four segments from a central node | [EVIDENCE] |
| Central node | visible rounded blob (cutter cannot cut a clean 4-way) | [EVIDENCE] |
| Arm straightness | straight but hand-wobbled; not symmetrical | [EVIDENCE] |

> Note the crossing sits *above* centre. This is the reverse of the type-design convention of
> dropping it slightly below centre for optical correction. Preserve it — it is a signature.

### 0.8 The `20` surround — both forms

**Form 1 — the ring (1934, 1935, and again post-war)** **[EVIDENCE]**

| Parameter | Value |
|---|---|
| Shape | oval ring, slightly wider than tall |
| Ring weight : digit stroke | 0.70 – 0.90 |
| Clearance, digits → ring, sides : digit stroke | 0.40 – 0.60 |
| Clearance, top and bottom | tighter than the sides |
| Digit height : main-line cap height | 0.75 – 0.85 |

**Form 2 — the elongated two-cell frame (1937, 1939)** **[EVIDENCE]**

| Parameter | Value |
|---|---|
| Shape | **two-cell rounded rectangle** — not a stadium, not a plain rounded rect |
| Left cell | tight around `20` |
| Right cell | **empty**, and slightly wider than the left |
| **Total width : inner (left) cell width** | **2.2 – 2.5 ×** |
| **Corner radius : frame height** | **≈ 0.30** |
| Frame weight : digit stroke | 0.60 – 0.80 |
| Dividing stroke weight | = outer frame weight |
| Clearance, digits → inner frame, sides : digit stroke | ≈ 0.40 |
| Clearance, top and bottom : digit stroke | ≈ 0.30 |
| Digit height : main-line cap height | 0.75 – 0.85 |

**Related — the circled `K`, 1958 export rail** **[EVIDENCE]**

| Parameter | Value |
|---|---|
| Shape | true circle |
| Ring weight : letter stroke | ≈ 1.00 (heavier than the works-number frames) |
| Letter height : surrounding cap height | ≈ 0.60 |

### 0.9 Minor glyph parameters **[EVIDENCE]**

| Glyph | Parameter | Value |
|---|---|---|
| Period | diameter : stroke width | 1.0 – 1.2 |
| Period | seat | on the baseline |
| Month dot | diameter : stroke width | 0.8 – 1.2 |
| Month dots | arrangement | staggered cluster, not a line; count = month 1–12 |
| Hyphen | length : stroke width | ≈ 1.0 (very short) |
| Hyphen | height | mid-cap |
| Acute accent (`Ó`) | weight : stroke width | ≈ 0.90 |
| Acute accent | angle from horizontal | 40 – 50° |
| Acute accent | gap to letter : stroke width | ≈ 0.50 — **always detached** |
| `Ł` bar | angle from horizontal | 25 – 30° (shallower than the acute) |
| `Ł` bar | crossing height | ≈ 55 % of cap height |
| `O/S` fraction | superscript `O` : cap height | ≈ 0.55, set high |
| `O/S` fraction | subscript `S` : cap height | ≈ 0.45, set low |
| `O/S` fraction | virgule angle from horizontal | 60 – 65° |

### 0.10 Per-letter structural rules **[EVIDENCE for the observations, [INFERENCE] for the causes]**

| Letter | Rule |
|---|---|
| `A` | **Wide** — wider than `H`, `U`, `K`. **Flat apex**, flat length 1.2 – 1.5 × stroke. **Crossbar at 28 – 33 % of cap height.** |
| `K` | **Narrow** — about `H` width. Arm and leg meet the stem at a **single node at 55 – 60 %** of cap height. Short, steep diagonals. |
| `N` | Diagonal **stops short of both corners** — meets the left stem below the cap line, the right stem above the baseline. |
| `O`, `Q`, `D`, `0` | **Superellipse, not circle.** Straight-ish sides, large corner radii. |
| `P` | **Small, high bowl with an open aperture** — bowl does not close back onto the stem. (This is why `NP` reads as `№` at a distance.) |
| `R` | Small rounded bowl; short leg springing from the junction at a shallow angle. |
| `U` | **Rectangle with large corner radii**, not a semicircle. |
| `8` | Two stacked rounded forms; **upper counter noticeably smaller** than the lower. |
| `M`, `V`, `W`, `Z`, `X` | Same corner-retreat rule as `N`: pull diagonals back from acute corners. |
| All | No sharp internal corners anywhere. Blunt, square-cut terminals. |

---

## 1. Terminology glossary (DE / PL / EN)

### The mark itself

| German | Polish | English |
|---|---|---|
| Walzzeichen | cecha hutnicza; *walcmarka* (shop slang) | rolling mark, roll mark, mill mark |
| erhabenes Walzzeichen | cechowanie wypukłe | raised (rolled-in) marking |
| vertiefte Kennzeichnung | cechowanie wklęsłe | stamped / incised marking |
| Herstellerzeichen | znak walcowni | mill mark, maker's mark |
| Fabrikmarke | marka fabryczna | works number (the number in the surround) |
| Schmelznummer, Chargennummer | numer wytopu | heat number, charge number |
| Stahlgüte | gatunek stali | steel grade |
| Profilbezeichnung | oznaczenie profilu | profile designation |

### The plant and the process

| German | Polish | English |
|---|---|---|
| Hüttenwerk | huta | ironworks, steelworks |
| Walzwerk | walcownia | rolling mill (the department) |
| Walzgerüst | klatka walcownicza | rolling stand |
| Fertiggerüst | klatka wykańczająca | finishing stand |
| Stich | przepust, przepust walcowniczy | pass (one trip through a stand) |
| Kaliber | wykrój (kaliber) | roll pass, groove |
| **Fertigkaliber** | **wykrój wykańczający** | **finishing pass** — where the mark lives |
| Walze | walec | roll |
| Walzenballen | beczka walca | roll barrel |
| Walzendreherei | tokarnia walców | roll shop / roll-turning shop |
| Walzendreher | tokarz walców | roll turner |
| Kalibreur | kalibrator | roll-pass designer |
| Blockwalzwerk | zgniatacz | blooming mill |
| Zunder | zgorzelina | mill scale |
| Schmelze, Charge | wytop | heat |
| Schlagstempel, Prägestempel | wybijak, stempel | punch, stamping die |
| Werkzeugmacher | narzędziowiec | toolmaker |

### The product

| German | Polish | English |
|---|---|---|
| Träger, Doppel-T-Träger | dwuteownik | I-beam |
| Steg | środnik | web (of a beam) |
| Schienensteg | szyjka szyny | web of a rail |
| Flansch, Gurt | półka, stopka | flange |
| Schienenkopf / -fuß | główka / stopka szyny | rail head / foot |
| Normalprofil (NP) | dwuteownik normalny | standard I-section (now IPN) |
| Vignolschiene | szyna Vignolesa | flat-bottom (Vignole) rail |

### Steel-process letters found in marks **[EVIDENCE]**

- `B` / `B.ST.` = Bessemer-Stahl (Bessemer steel). Seen on the 1900 and 1901 Königshütte beams.
- `T` / `TH` = Thomas-Stahl.
- `M` / `SM` = Siemens-Martin-Stahl (Polish: *stal martenowska*). Seen as a lone `M` on
  `KRÓL. HUTA 1927 M` in the collector literature.

Source: [de.wikipedia, *Walzzeichen*](https://de.wikipedia.org/wiki/Walzzeichen);
[walzzeichen.de, *Sonderzeichen und Abkürzungen*](https://walzzeichen.de/sonderzeichen/).

> **Caution for the type designer:** `S` in the Polish interwar marks is **not** a steel-process
> letter. See §3.

---

## 2. The process — how the mark gets onto the steel

### 2.1 The mark is a negative cut into the finishing pass **[EVIDENCE]**

> *"Die Kennzeichnung wird als Negativform in das Fertigkaliber der Walze graviert und ergibt
> auf dem Produkt eine erhabene Schrift."*
> — [de.wikipedia, *Walzzeichen*](https://de.wikipedia.org/wiki/Walzzeichen)

The lettering is cut **into** the roll, mirror-reversed, as a groove. The hot steel flows into
the groove and comes out with raised letters. Everything about the letterforms follows from
this one fact: **you are not drawing letters, you are drawing the holes left where metal was
removed from a roll.**

The marked face is the flat part of the pass that forms the **web** — the only part of an
I-beam or rail section flat enough and lightly-enough loaded to carry lettering.

### 2.2 One mark per roll revolution **[EVIDENCE]**

A rolling-mill engineer posting as *torowy* on the Polish collector forum:

> *"Znakowanie to jest nadawane (wywalcowywane) już w trakcie procesu, odległości między
> cechami […] zależą od średnicy walca w danej walcowni. Co jeden pełny obrót walca jedna
> cecha jest nanoszona na szyjkę szyny."*
> ("The marking is applied during the process itself; the spacing between marks depends on the
> roll diameter at that mill. One mark is laid onto the rail web per full roll revolution.")
> — [forum.modelarstwo.info, thread *Szyneczki i…*, p. 24](https://forum.modelarstwo.info/threads/szyneczki-i.37551/page-24)

The same thread gives the roll diameter at **Huta Królewska / Kościuszko as 850 mm** (Huta
Katowice: 1100 mm), and states that rails were only ever rolled on the "big" mill —
the medium mills were too small
([p. 14](https://forum.modelarstwo.info/threads/szyneczki-i.37551/page-14)).

π × 850 mm ≈ **2.67 m**, which matches the German Wikipedia figure of "roughly 2–3 m" between
marks on beams and rails. Modern Polish practice specifies a 4 m repeat
([PKP PLK Id‑106](https://www.plk-sa.pl/files/public/user_upload/pdf/Akty_prawne_i_przepisy/Instrukcje/Wydruk/Id/Id-106.pdf);
[transportszynowy.pl](http://www.transportszynowy.pl/torytramszyny.php)).

**Why this matters for type:** the mark is not a label applied once. It is a *repeating
pattern*, the length of one roll circumference. Its total length had to fit comfortably inside
2.6 m with air around it. There was no pressure to set it tight.

### 2.3 Two different markings, two different technologies **[EVIDENCE]**

Same source (*torowy*, p. 24):

1. **Raised** (`znakowanie wypukłe`, *walcmarka*) — rolled in hot, on one side of the web.
   This is the typographic subject.
2. **Incised** (`znakowanie wklęsłe`) — punched into the *opposite* side of the web after
   rolling, while the steel is still hot, using hand-set steel punches. Carries the heat
   number, strand number and position in the strand — the traceability data that changes every
   few minutes and therefore cannot live on a roll.

A photograph in that post shows the mill's punch library: racks of flat steel bars with
**raised, mirror-reversed letters** (`HK 1470`, `HCS 88`, `188 KGL`). These are *wybijaki* —
punches for the incised mark, not roll inserts.

**This is the answer to the insert question.** The changing data was never on the roll. It was
punched separately. So the roll only ever had to carry slow-changing information: mill name,
year, month, profile, works number.

### 2.4 How the lettering got onto the roll: cut directly, not inserted **[EVIDENCE + INFERENCE]**

The brief hypothesised dovetailed letter inserts. The evidence points the other way.

Three photographs in the same forum post show the actual finishing-pass rolls at Huta
Kościuszko (the same rail mill, same works, photographed 2018). They show:

- `HK S49 18` cut into the collar face **[EVIDENCE]**
- `HK 18 VII S49 ▭` and `HK 18 VIII A08 ▭` cut into another collar **[EVIDENCE]**
- In every case the lettering is **incised directly into the roll surface**, mirror-reversed,
  with **no insert seam, no dovetail slot, no frame** anywhere around it. **[EVIDENCE]**

The German Wikipedia article shows the same thing from a different mill: a roll in the LVR
Zinkfabrik Altenberg museum with `THYSSEN 95 UIC 60` **milled** into the finishing pass.

Supporting argument from walzzeichen.de, explaining why mills counted months with *growing*
dots rather than Roman numerals:

> *"…da die Walze wie ein Stempel funktioniert, der zwar durch Erweiterungen verändert werden
> kann, aber keine 'Löschung' vorgenommen werden kann."*
> ("…because the roll works like a stamp, which can be altered by additions but from which
> nothing can be erased.")
> — [walzzeichen.de, *Sonderzeichen*](https://walzzeichen.de/sonderzeichen/)

That argument only makes sense if the characters are cut into the roll body. If the mill had
swappable inserts, changing `III` to `IV` would be trivial and nobody would have invented a
dot calendar. **[INFERENCE]**

**Consequence for the typeface:** the uneven baselines and inconsistent word spacing in the
evidence are *not* the loose tolerances of a modular insert system. They are the signature of
**freehand-guided cutting into a curved roll face, re-done from scratch every time the roll was
re-turned.** Every instance of the mark is a fresh hand-cut artefact. Two beams from the same
mill in the same year can carry visibly different letterforms. **[INFERENCE]**

Direct support, visible in the 2018 roll photographs: within a single mark, `HK` is cut
noticeably heavier and deeper than `S49` on the same roll, and the empty grade-box rectangle is
cut lighter still — three different passes, three different weights, one mark. **[EVIDENCE]**

### 2.5 Who cut them, with what, to what tolerance

**Honest gap.** I found no source naming the tool, the trade, or the tolerance for cutting
Walzzeichen specifically, at this mill or any other. What is supportable:

- The department is the **Walzendreherei / tokarnia walców** (roll shop), the trade
  **Walzendreher / tokarz walców**, and the man who designs the pass sequence is the
  **Kalibreur / kalibrator**. **[EVIDENCE — standard trade vocabulary]**
- Pass design works from the finished profile made about **2 % oversize** to allow for thermal
  shrinkage ([Lueger 1904, *Kalibrieren*](http://www.zeno.org/Lueger-1904/A/Kalibrieren)).
  **[EVIDENCE]**
- The grooves in the 2018 photographs have **rounded stroke ends and rounded internal
  corners of constant radius** — the signature of a rotating cutter (a ball-nose or
  round-nose end mill, or a hand-held pneumatic rotary graver), not a chisel and not a
  letter punch. **[INFERENCE from the photographs]**
- Tolerance was evidently loose: baselines wander by 3–5 % of cap height within a single word.
  **[EVIDENCE]**

### 2.6 Temperature **[EVIDENCE, general — not specific to this mill]**

The mark is impressed in the last pass, so at finishing temperature. Published hot-rolling
practice puts finishing temperatures in the range **850–1000 °C**; one study of low-carbon
steel gives ~850 °C as the target for minimising surface defects and roll wear
([McGill thesis](https://escholarship.mcgill.ca/downloads/8s45qd24n)), while Nippon Steel notes
that rolling above 900 °C with scale thicker than 20 μm produces red surface staining
([Nippon Steel technical report](https://www.nipponsteel.com/en/tech/report/nssmc/pdf/111-11.pdf)).

I found **no source** for the finishing temperature of 1930s Upper Silesian beam mills. Treat
900–1000 °C as the right order of magnitude, not a measured figure. **[INFERENCE]**

Scale matters typographically: a layer of hard oxide between the steel and the roll groove is
what makes the stroke edges fuzzy and the counters grainy. Our beam photograph shows exactly
this — the raised strokes have a pitted, crumbly edge, not a clean one. **[EVIDENCE]**

### 2.7 Roll wear and re-cutting

**Honest gap.** No source found quantifying roll life or re-cut intervals for interwar beam
rolls. What follows is reasoning. **[INFERENCE]**

- Rolls are periodically **re-turned** on a lathe to restore the worn pass. Re-turning removes
  surface material, which removes the mark. So the mark has to be re-cut after each re-turn.
- Between re-turns, wear makes the groove **shallower**, so the raised letter on the product
  gets **lower and softer**, and the groove's shoulders round over, so the letter gets
  **wider at its base and vaguer at its top**.
- Wear is not uniform along the roll barrel, so one end of a long mark can fade before the
  other.

This gives the variable axis a real physical basis. See §4.10 and §4.12.

---

## 3. The grammar of the mark — decoding every element

### 3.1 The beam in question

**Reading: `HUTA KRÓL. NP 28`** — with a correction.

The brief records this as `№ 28`. At high zoom the second glyph of that pair is a **full
cap-height stem with a small, high, open bowl** — a `P`, not a superscript `o`. The pair is
`NP`. **[EVIDENCE — see zoom of the number group]**

The misreading is understandable and worth recording in the typeface notes: this `P` has an
unusually small bowl sitting high on the stem, which at a distance reads as a raised `o`.

`NP` = **Normalprofil**. Profile numbers for German/Polish standard I-sections give the
**section height in centimetres** ([Lueger 1904, *Normalprofile für
Walzeisen*](http://www.zeno.org/Lueger-1904/A/Normalprofile+f%C3%BCr+Walzeisen)). So
**NP 28 = a 280 mm standard I-beam**, today's IPN 280 under DIN 1025‑1. **[EVIDENCE]**

Full decode:

| Element | Meaning |
|---|---|
| `HUTA KRÓL.` | Huta Królewska, the mill. Abbreviated with a terminal period. |
| `NP` | Normalprofil — standard I-section |
| `28` | section height, 280 mm |

Note what is *absent*: no year, no month, no steel grade, no works number. Beams carried a
much thinner mark than rails. **[EVIDENCE]** The dating of this beam to 1934–38 therefore rests
on the mill name form, not on the mark itself. See §3.4.

### 3.2 The Polish interwar rail grammar

Example, from the 1937 rail (`14feef56`):

```
P.K.P.  ⟦20⟧  ⋮⋮  1937 .  S .  HUTA KROL .   ⋙———→
```

| Element | Meaning | Source |
|---|---|---|
| `P.K.P.` | Polskie Koleje Państwowe — rolled on Polish rails from the late 1920s | walzzeichen.de |
| `⟦20⟧` | **works number 20 = Huta Królewska**, assigned by the Ministry of Railways. Bankowa = 1, Częstochowa = 3, Huta Pokój = 22 | walzzeichen.de |
| dots | **production month**, counted 1–12 | walzzeichen.de; Polish forum |
| `1937` | year | — |
| `S` | **rail weight class: 42.48 kg/m.** Not a steel-process letter. `L` = 36.05 kg/m, `C` = 47.97 kg/m | walzzeichen.de |
| `HUTA KROL.` | mill name | — |
| `⋙———→` | **rolling direction**, pointing toward the head end of the ingot | Polish forum |

All from [walzzeichen.de *Sonderzeichen*](https://walzzeichen.de/sonderzeichen/),
[walzzeichen.de *Königshütte*](https://walzzeichen.de/walzzeichen-konigshutte-oder-k-h/) and
[forum.modelarstwo.info p. 14](https://forum.modelarstwo.info/threads/szyneczki-i.37551/page-14).
**[EVIDENCE]**

### 3.3 The export / German-market rail grammar

Example, from `7f1c6f92` and `7425ad37`:

```
HUTA KROL .   ✕   1936
```

No `P.K.P.`, no works number, no dot calendar, no arrow. Instead a large `✕` between the mill
name and the year.

**The `✕` is almost certainly the Roman numeral X — October.** **[INFERENCE, well-supported]**

The reasoning chain:

1. Roman-numeral months are the standard alternative to dot calendars in European rolling
   marks ([walzzeichen.de](https://walzzeichen.de/sonderzeichen/)). **[EVIDENCE]**
2. This specific mill uses Roman months. The 2018 roll photographs from Huta Kościuszko show
   `HK 18 VII …` and `HK 18 VIII …` — maker, year, Roman month, profile. **[EVIDENCE]**
3. The Blankensee rail (`bd26aa93` / `e569bcea`) reads `H.K.  78  ✕  S.49` — maker, year,
   `✕`, profile. That is exactly the modern slot order with `✕` in the month position.
   **[EVIDENCE]**
4. The PKP rails use dots; the export rails use `✕`. Two marking conventions for two markets is
   consistent with walzzeichen.de's note that export rails kept the `HUTA KRÓL` wording after
   the works was renamed. **[INFERENCE]**

**Flag honestly:** two surviving export rails both reading October is a coincidence that makes
me less than certain. A rival reading — `✕` as an inspection or acceptance cross — cannot be
excluded from this evidence. I found no source that states either way.

### 3.4 Dating by mill name — the chronology

From [walzzeichen.de, *Walzzeichen: KÖNIGSHÜTTE oder K.H.*](https://walzzeichen.de/walzzeichen-konigshutte-oder-k-h/),
cross-checked against the photographs:

| Mark wording | Period | Evidence in our set |
|---|---|---|
| `KÖNIGSHÜTTE` | 1843 – c. 1925 | `93a7d0fa` (1900), `f91f70a7` (1901) |
| `KRÓL. HUTA` / `KRÓL.HUTA` | c. 1925 – 1934/35 | `d6ef8378` top (1934) |
| `HUTA KRÓL` / `HUTA KROL` | 1934/35 onward | `d6ef8378` bottom (1935), `7425ad37` (1934), `7f1c6f92` (1936), `14feef56` (1937), **and the subject beam** |
| `HUTA J. PIŁSUDSKI` | from 1938 (export rails kept `HUTA KRÓL`) | `a0575d29` (1939) |
| `KÖNIGSHÜTTE` again | 1939 – 1944/45, German occupation | `9d56e5cd` (1941) |
| `HUTA KOŚCIUSZKO`, later `HK` / `H.K.` | 1945 onward | `72c294ea` (1950), `edd0798c` (1958), `bd26aa93` (1978) |
| `AM HK` | ArcelorMittal era | — |

The 1934→1935 swap is visible as a direct before/after in a single photograph: `d6ef8378` shows
`P.K.P. ⑳ 1934 … S. KRÓL.HUTA` above and `… 1935. S-HUTA KROL.` below. **[EVIDENCE]**

**This is what dates the subject beam.** `HUTA KRÓL.` in that word order places it **1934/35 or
later**; the German re-naming places it **before 1939**. The brief's 1934–38 window is
well-founded.

**[DISPUTED] — the naming lag.** Polish sources date the works' renaming to **Huta
Piłsudskiego in 1935** ([pl.wikipedia, *Huta
Kościuszko*](https://pl.wikipedia.org/wiki/Huta_%E2%80%9EKo%C5%9Bciuszko%E2%80%9D);
[fotopolska](https://fotopolska.eu/Chorzow/b279,Huta_Krolewska_Sp_z_oo,48,48.html)); one gives
1936. Yet our 1937 PKP rail still reads `S.HUTA KROL.` and only the 1939 rail reads
`S.HUTA J.PIŁSUDSKI`. walzzeichen.de dates the mark change to 1938.

**The lag is itself a finding.** A corporate renaming does not change a mark; a roll re-cut
does. The mark follows the roll shop's schedule, not the letterhead. For dating purposes the
mark is a **lagging indicator by up to three years.** **[INFERENCE]**

### 3.5 Other decoded elements

- **`O/S` set as a fraction.** The 1900 and 1901 Königshütte beams read
  `KÖNIGSHÜTTE ᴼ⁄ₛ 1900 B.ST.`. At low resolution the fraction reads as a `%`. It is
  `O/S` = **Oberschlesien** (Upper Silesia), the place mark, set as a diagonal fraction with
  superscript `O` and subscript `S`. walzzeichen.de: *"Die Ortsmarke Oberschlesien ist im
  Walzzeichen teilweise als O/S im Bruch dargestellt."* Confirmed independently by the
  Wikimedia Commons filename `Rail Königshütte O-S 1901.jpg`. **[EVIDENCE]**
- **`B.ST.`** = Bessemer-Stahl. **[EVIDENCE — walzzeichen.de]**
- **`Ⓚ` in a circle** on the 1958 Brazilian export rail (`edd0798c`), which reads
  `B.N.D.E. 7540 A.S.C.E. Ⓚ 58`: a circled works mark for Huta Kościuszko. `B.N.D.E.` =
  Banco Nacional de Desenvolvimento Econômico, `A.S.C.E.` = American Society of Civil
  Engineers rail standard, `58` = 1958, `7540` = unknown. **[EVIDENCE — walzzeichen.de]**
- **The empty rectangle on modern rolls** (`▭` in `HK 18 VII S49 ▭`) is the modern **steel-grade
  line symbol** under EN 13674‑1 — a cell holding long and short dashes. Worth noting as the
  lineal descendant of the interwar works-number box. **[EVIDENCE]**

### 3.6 Standards — what actually governed the lettering

**[EVIDENCE]**

- **EN 13674‑1** (mandatory from Feb 2009) fixes the type and size of rail rolling marks and
  their left-to-right order: maker, steel grade, year, EN profile. The *old* order was maker,
  year + month, UIC profile, steel grade. The month was dropped.
- **Modern Polish practice** (PKP PLK Id‑106; transportszynowy.pl) is unusually specific and is
  the only hard geometry I found anywhere:
  - raised marks: **character height 20–25 mm, relief 0.8–1.5 mm**, repeated every 4 m, on one
    side of the web
  - stamped marks: **16 mm high, 10° slant, rounded edges, 0.5–1.5 mm deep**
- **Interwar Polish rails** carried works numbers assigned by the Ministry of Railways
  (walzzeichen.de). I could **not** find the governing PN norm number or its text.

**[EVIDENCE — negative result] — DIN 1451 did not govern these marks.**

DIN 1451 appeared as a *Vornorm* in 1931, chaired by the Siemens engineer Ludwig Goller
([en.wikipedia, *DIN 1451*](https://en.wikipedia.org/wiki/DIN_1451);
[DNB media history](https://mediengeschichte.dnb.de/DBSMZBN/Content/EN/FontDesign/05-din-1415-en.html)).
I found no source connecting it to Walzzeichen, and the forms disagree with it: DIN 1451's `A`
has a pointed apex and a mid-height bar; our `A` has a flat apex and a low bar. The Königshütte
mark of 1900 already looks like the 1937 one, three decades before DIN 1451 existed.

**Conclusion: these letterforms are a shop vernacular, not a drawn typeface.** They were
determined by the cutter and the roll, not by a standard. **[INFERENCE]**

---

## 4. Why the letters look the way they do — cause first

### 4.0 The one sentence everything follows from

**The letters are holes cut into a cylinder of hard metal that is about to be squeezed against
900 °C steel a few hundred thousand times.** Every shape decision below is a consequence of
one of three pressures:

1. **Cuttability** — a rotating cutter of finite diameter has to be able to reach the shape.
2. **Roll survival** — every cut is a notch in a load-bearing surface. Sharp notches start
   cracks; thin lands crush.
3. **Fill** — hot steel with scale on it will not flow into a thin, sharp, deep pocket.

### 4.1 The wide `A` — the mechanical explanation

This is the characteristic letter of the mark and the one the brief asks about. From the beam
photograph at zoom: the `A` is **markedly wider than the `H`, `U` or `K`**, its **apex is a
flat horizontal segment** roughly 1.2–1.5 stroke-widths long, and its **crossbar sits low**,
at roughly 28–33 % of cap height. **[EVIDENCE]**

Four mechanical pressures all push in the same direction, and they stack. **[INFERENCE —
mechanics reasoning, not sourced]**

**(a) The cutter cannot reach into an acute internal corner.**
At the apex of an `A`, two strokes meet at an acute angle. Cutting that groove with a rotating
tool of diameter *d*, the tool can only get as far into the vertex as its own radius allows. At
a 30° included angle the tool stalls roughly *d* short of the true point, leaving a rounded
blob. There are only three ways out: cut the point with a second, pointed tool (extra setup,
extra time, on every re-cut); accept the blob; or **change the letter so the corner is not
acute.**

**(b) Making the `A` wide is the cheapest way to open that corner.**
This is the key move, and it inverts the usual way a type designer thinks about it. The width
is not a style choice that happens to look good. **The width is a consequence of the apex
problem.** Spreading the feet widens the included angle at the vertex, which lets the cutter
get proportionally closer to the point and shrinks the leftover radius as a fraction of the
letter. A narrow `A` has a sharper, less reachable apex; a wide `A` has an apex the tool can
almost finish. Widening costs nothing — there is 2.6 m of roll circumference available
(§2.2) — so the mill took the free fix.

**(c) Flattening the apex converts one impossible corner into two possible ones.**
Truncating the vertex replaces a single acute internal corner with **two obtuse corners** and a
short straight run between them. Every one of those features is inside a round cutter's
comfortable envelope. The flat is not a stylistic clip. It is the shape the tool leaves when
you stop pretending the point is reachable and design for the tool instead.

**(d) The sharp vertex is also a stress riser in the roll, and it would not fill anyway.**
Two independent reasons to kill the point even if you could cut it:

- *In the roll:* an acute notch in a hard cast-iron or alloy-steel roll, under cyclic contact
  load, is a textbook crack initiation site. Rolls spall from exactly such notches. Rounding or
  flattening it removes the stress concentration.
- *In the product:* the matching feature on the beam would be a **thin wedge of steel** filling
  a sharp, narrow pocket. At 900–1000 °C, with scale in the way and perhaps a second's contact,
  steel does not flow into thin sharp pockets — the same reason forgings require generous
  fillets. A sharp apex prints as a mush or a void. A flat apex prints as a crisp, repeatable
  little plateau.

**(e) Why the crossbar is low.**
Two reasons, both about the triangular counter above it:

- A low bar makes the upper counter **large**, keeping the second cut well clear of the apex
  region. A mid-height bar in a very wide `A` would leave a thin land of roll surface between
  bar and apex — the weakest possible geometry, a narrow ridge of roll material with grooves on
  both sides, which crushes and breaks away first.
- A low bar also keeps the triangular pocket the steel must fill **closer to equilateral and
  larger**, which fills better than a wide shallow wedge.

**Summary for the build worker:** draw the `A` wide, flat-topped, low-barred, and understand it
as a *machining outcome*. The flat should be sized to the stroke width (it is the cutter's
footprint), not chosen by eye. The same logic applies in reverse to `V` and `W`, where the
acute vertex points down — see §4.11.

### 4.2 Minimum internal radius

**[INFERENCE + arithmetic, anchored on the cited 20–25 mm cap height]**

Working from the only hard numbers available (modern PKP spec: cap height 20–25 mm, relief
0.8–1.5 mm) and from the stroke-to-height ratio measured off the beam photograph (stroke ≈
12–16 % of cap height):

- stroke width ≈ **2.5–4 mm**
- the cutter diameter equals the stroke width, because each stroke is one pass → **cutter
  diameter 2.5–4 mm**
- therefore **every internal corner carries a radius of ≥ 1.25–2 mm**, which is
  **6–8 % of cap height**

That is a big radius in type terms. It means: no sharp internal corners anywhere. Not in `H`,
not in `T`, not in `E`, not where `R`'s leg meets its bowl. The `L`'s inside corner is a
generous quarter-round. The `U` is not a semicircle but a **rectangle with large corner radii**
— which is exactly what the beam photograph shows. **[EVIDENCE for the `U` shape]**

**Build rule:** set a single global minimum internal radius equal to ~0.5 × stroke width and
apply it to every junction without exception. Deviating from it is the fastest way to make the
face look drawn rather than cut.

### 4.3 Why monoline — and where the weight actually varies

**Monoline is forced.** One cutter, one pass per stroke, means every stroke is exactly cutter
width. Producing a thick/thin contrast would require either a second tool or multiple
overlapping passes — work nobody would do on a mark that gets re-cut every roll campaign.
**[INFERENCE]**

**But stroke width is not constant across a whole mark.** **[EVIDENCE]** In the 2018 roll
photographs, within a single mark:

- `HK` (the permanent mill identity) is cut **heaviest and deepest**
- `S49` / `A08` (the profile, which changes per order) is cut **lighter**
- the grade-box rectangle is cut **lighter still**

And on the 1937 rail, the thin frame around `20`, the month dots and the arrow shaft are all
visibly lighter than the main lettering. **[EVIDENCE]**

**Build implication:** this is a real feature worth keeping, not noise. The face wants (at
least) two weights that coexist in one line: a **primary** weight for the mill name, and a
**secondary** weight at roughly 0.6–0.8× for codes, frames, dots and the arrow. Ignoring this
and setting everything at one weight will look flatter than any real mark. Tiered figures in
§0.3.

### 4.4 Draft angle — and why you will barely see it

A groove in a roll must **release** the raised letter as the roll rotates away from the strip.
If the groove walls were vertical the letter would be pinched or sheared off. So the walls
taper outward toward the roll surface. **[INFERENCE — standard tooling practice; no source
found for Walzzeichen draft specifically]**

Typical die draft is **5–10° per side**. Do the arithmetic with the cited relief height:

- relief 0.8–1.5 mm × tan(7°) ≈ **0.10–0.18 mm of taper per side**
- against a stroke width of 2.5–4 mm, that is **4–7 % wider at the base than at the top**

**So the draft is optically invisible as a width difference.** It shows up as something else
entirely: a **soft bevelled shoulder** at the foot of every stroke. In raking light this reads
as a thin halo of half-tone around each letter, and it is why the marks photograph as *soft*
even when freshly rolled. It also means the letters have **no hard outline at all** — there is
nowhere on the letter where the surface is perpendicular to the base.

**Build implication:** if the typeface renders as flat filled shapes, it will read harder than
any real mark. Consider a subtle outer soft edge, or build the shoulder into the variable
axis's "worn" end.

### 4.5 Depth versus stroke width — the ratio that limits everything

From the cited spec: **cap height 20–25 mm, relief 0.8–1.5 mm.** That is a depth-to-height
ratio of about **1 : 20**, and a depth-to-stroke ratio of about **1 : 3**.

The letters are **extremely shallow relative to their size**. Consequences: **[INFERENCE]**

- All the visual weight comes from a ~1 mm shadow. The mark has almost no *substance*; it is a
  relief map, and it disappears entirely under paint, scale or a glancing light. Our subject
  beam is a perfect demonstration — thick grey paint has softened every edge to the point where
  the mark is only legible because of directional light. **[EVIDENCE]**
- A counter cannot be much narrower than the depth without the pocket simply not forming.
  At ~1 mm depth and ~3 mm stroke, a counter narrower than roughly 1.5× stroke width is at risk
  of filling with flowed metal or trapped scale.
- This is why **apertures stay open**. See §4.6.

### 4.6 Counters and apertures — why they stay open and rounded

Here is the thing that is easy to get backwards. **In the roll, a counter is an island.** The
letter is a groove; the counter of an `O` is a small patch of original roll surface left
standing, surrounded on all sides by a groove.

That island: **[INFERENCE]**

- carries full rolling load on a **reduced bearing area**, so it is the first feature to crush
  or spall
- has its own internal corners, which are external corners of the groove — chip-prone
- is undercut on all sides by the draft, so it sits on a narrowed base

So the mill wants counters **large, rounded, and few**. This predicts, and the evidence
confirms: **[EVIDENCE]**

- the `Ó` on the beam is drawn as a **rounded rectangle / superellipse**, not a circle — flat
  left and right sides with large corner radii, and a correspondingly large, rounded counter
- the `P` has a **small, high bowl with a visibly open aperture** at the bottom — the bowl does
  not close back onto the stem. That turns an enclosed island into an open bay, which is
  stronger in the roll and fills better.
- the `R` likewise has a small, rounded bowl and a short leg springing from the junction
- the `8` in `NP 28` is drawn as two stacked rounded forms with the **upper counter noticeably
  smaller** — because a small *upper* counter is tolerable but a small lower one is where the
  letter sits on the baseline and takes the most abuse

**Build rules:**

- `O`, `Q`, `D` → superellipse, not circle. Straight-ish sides, big corner radii.
- `P`, `R`, `B`, `a`-type bowls → keep the aperture open where you can. Where the bowl must
  close, give it the largest counter the width allows.
- Never let a counter get below ~1.5× stroke width in its narrowest dimension.
- Fully enclosed counters are not *forbidden* — `O`, `D`, `8`, `0` all exist in the evidence —
  but they are drawn as large as the letter permits. Small enclosed counters are what's avoided.

### 4.7 Why the spacing is wide

Three reinforcing causes: **[INFERENCE]**

**(a) Roll strength between adjacent cuts.** The strip of original roll surface between two
letters is a **land** that carries rolling load. Narrow that land and it becomes a thin ridge
with grooves on both sides — it crushes, work-hardens, cracks, and chips out. Letter-spacing on
a roll is literally structural spacing.

**(b) Metal flow bridges narrow gaps.** Steel at 900 °C flowing into two grooves separated by a
thin land will smear over the land. The letters merge into a legible-at-best smudge.

**(c) Scale trapping.** Mill scale falls into the grooves. The narrower the gap, the more
reliably a flake bridges two letters and prints as a bar between them.

**(d) And there was no reason not to.** 2.6 m of circumference, a mark maybe 400 mm long. Space
was free. **[EVIDENCE for the circumference]**

**Build rule:** set the default sidebearings at least 0.8–1.0 × stroke width, and **word space
very generously** — in the evidence, word spaces run 2–4 × the letter space, and in the PKP
rails the gap between elements (`1937 . S . HUTA KROL .`) is wider still, closer to 4–6 ×.
**[EVIDENCE]** The periods are doing separator duty, not sentence duty.

### 4.8 Diagonals and junctions

**[EVIDENCE from the photographs, with [INFERENCE] for the causes]**

**`K` is narrow.** On the beam, the arm and leg are short, they meet the stem at a **single
node** at roughly 55–60 % of cap height, and both run at a steep angle. The letter is markedly
narrower than `A` and about the same width as `H`.

Why: the three-way node is the weakest point in the letter — three grooves converging means the
most roll material removed in the smallest area, and the cutter leaves a rounded blob there no
matter what. Shortening the diagonals **reduces how much roll land is removed around that
already-weak node** and keeps the blob small relative to the letter. Unlike `A`, widening does
*not* help `K`, because the junction angles are set by how far the arm rises relative to how far
it reaches out — spreading the arm just makes it longer, not the corner more open. So the `K`
goes narrow for exactly the reason the `A` goes wide: both are the shape that minimises the
unreachable corner. **[INFERENCE]**

**`N`'s diagonal stops short of the corners.** At zoom on `NP 28`, the diagonal meets the left
stem **below** the cap line and the right stem **above** the baseline, rather than running
corner to corner. **[EVIDENCE]** Same cause as the `A`'s flat apex: pulling the diagonal back
converts two acute corners into two obtuse ones. This is a recurring move in the face and
should be applied consistently to `N`, `M`, `V`, `W`, `K`, `R`, `Z` and `X`.

**`R`'s leg** springs from the bowl/stem junction at a shallow angle and is short — again,
keeping the node compact.

**`Z`** (seen in `KOŚCIUSZKO`, `72c294ea`) has a diagonal that meets both horizontals short of
their ends, with rounded junctions. **[EVIDENCE, low confidence — that photograph is eroded]**

### 4.9 Terminals

All stroke ends in the evidence are **blunt and squared with rounded corners** — never pointed,
never flared, never rounded into a full half-circle. **[EVIDENCE]** This is simply the end of a
cutter pass: the tool plunges, travels, and lifts, leaving a flat end with the cutter's corner
radius at each side.

Exception worth noting: on the badly worn examples, terminals read as **fully round**, because
wear has eaten the corners. That is a variable-axis behaviour, not a different design.

### 4.10 The two ends of the variable axis — characterised concretely

The brief asks for an axis built on fresh-roll-to-worn-roll. Both endpoints, concretely.
Numbers collected in §0.5; staging in §4.12.

**Endpoint A — "fresh cut, clean impression"**

- Full relief (toward 1.5 mm). Deep, hard shadow; high contrast against the web.
- Stroke edges **crisp**, shoulders tight, draft bevel narrow.
- Internal corner radii at their **minimum** (0.5 × stroke) — corners look machined, not melted.
- Stroke width at its **nominal** (12–16 % of cap height).
- All fine features **present and separate**: the acute accent on `Ó` clearly detached; the
  period a distinct round dot; the arrow's hairline shaft and its fletching barbs all legible;
  the frame around `20` a clean thin line with visible clearance; the month dots individually
  countable.
- Counters **open and clean**.
- Baselines still irregular — this is a hand-cut mark, and cut quality does not fix that.

**Endpoint B — "worn roll, dirty impression"**

- Relief collapsed (toward 0.8 mm and below). Shallow, soft, low-contrast.
- Strokes **wider at the base and lower** — a worn groove is a rounded trough, so the printed
  letter spreads. Expect **+10 to +25 % apparent stroke width** with **−40 to −60 % apparent
  depth**.
- Corner radii **grown** — everything fillets over. Junctions turn into blobs; the `K` node, the
  `R` leg junction and the `A` apex corners all soften toward a single rounded mass.
- Counters **fill in**. The upper counter of `8` closes before the lower one.
- The `A`'s flat apex **merges into a single rounded cap** — the clipped look disappears,
  because wear does what the cutter refused to.
- **Non-uniform along the line.** Roll wear is not even across the barrel, so one end of the
  mark can be near-fresh while the other has nearly vanished. The subject beam shows this
  well: `HUTA KRÓL.` is far more legible than `NP 28`. **[EVIDENCE]**
- Add-on contamination, properly a separate axis or a layer: trapped scale breaking the strokes
  into pitted segments (visible on the subject beam **[EVIDENCE]**), paint rounding every edge
  (also the subject beam), rust eating the ridges (`7425ad37`, `7f1c6f92`), and over-rolling
  smearing one side of each stroke.

**A caution.** Do *not* implement "worn" as simple blurring or as a lighter weight. The physics
is the opposite of intuitive: **worn gets wider and softer at the same time.** A worn mark is a
*fatter* letter with a *weaker* shadow. Getting that inversion right is what will make the axis
convincing.

### 4.11 Letters genuinely absent from all the evidence

Collecting every glyph across all 13 photographs:

**Present:** `A B C D E G H I J K L M N O P R S T U Z` · `Ó Ö Ü Ł Ś` · `0 1 2 3 4 5 6 7 8 9` ·
`.` · `-` (in `S-HUTA KROL`, 1935) · `/` (in the `O/S` fraction) · the `✕` · the arrow · the
works-number surround · a circled `K`.

**Absent:** **`F`, `Q`, `V`, `W`, `X` (as a letter), `Y`**, and the Polish `Ą Ć Ę Ń Ź Ż`, and
German `ß`. No comma, no colon, no parentheses, no ampersand, no `°`.

Nearest-neighbour logic for each, with the mechanical constraint that applies:

| Missing | Build from | Constraint to respect |
|---|---|---|
| `F` | `E` minus the bottom arm; arm lengths from `T` | Arm length matches `E`'s middle arm, not its top |
| `V` | **`A` inverted, minus the crossbar** | The acute vertex is now at the *bottom* — **clip it flat**, same flat length as `A`'s apex. Width matched to `A`. This is the most important extrapolation in the set. |
| `W` | Two `V`s overlapped | Outer vertices clipped at the bottom, **centre vertex clipped at the top**. Very wide — wider than `A`. Keep the centre junction from becoming a blob by letting the two inner diagonals meet at a short flat, not a point. |
| `X` | **Direct evidence exists** — use the `✕` mark (§5.2) | Crossing point slightly above centre; equal arm weights; blunt square terminals |
| `Y` | Upper half of `V` + stem of `T` | Junction at ~40 % cap height; **clip the junction** rather than letting three strokes meet at a point |
| `Q` | `O` + tail | **Do not let the tail cross the bowl.** A crossing tail creates a tiny trapped pocket in the roll — the weakest possible island. Use a tangent or detached tail outside the bowl. |
| `Ą` `Ę` | `A` / `E` + ogonek | Diacritics in the evidence are **always separate strokes with a clear gap** (`Ó`, `Ö`, `Ü`, `Ł`). Draw the ogonek detached or only just touching, at full stroke weight. |
| `Ć` `Ń` `Ś` `Ź` | base letter + the `Ó` acute | Acute is a short slanted bar, ~0.9 × stroke weight, ~40–50° from horizontal, set right of centre, **detached** |
| `Ż` | `Z` + the period glyph raised | Use the existing round dot |
| `ß` | Not needed for Polish or for any mark in the evidence | If required, build from `B`; flag as pure invention |

**For the build worker:** mark every extrapolated glyph in the font's metadata or a sidecar
note. The evidence set is 20 letters wide. Anything beyond it is reconstruction, and the
typeface will be more honest and more useful if it says which is which.

### 4.12 Feature-death order — a specification for the axis

As the roll wears, the mark does not fade uniformly. Features die in a **definite order**, set
by how shallow and how narrow each cut is. The shallowest and narrowest go first. This is a
specification, not a suggestion: stage these as the axis moves rather than inventing an order.

**Primary order (the one the brief asks for):**

> **`20` frame → arrow → month dots → `Ó` accent**

**Full staging, including what happens after those four:**

| Axis position | What dies, and what it looks like | Why it is this one | Tag |
|---|---|---|---|
| **0–15** | Nothing dies. Corner radii begin to grow; shoulders soften. | — | [INFERENCE] |
| **15–30** | **1. The `20` frame.** The thin outer rectangle breaks up first, then disappears, leaving the digits apparently floating. The *dividing* stroke between the two cells goes before the outer frame, because it is the shortest run. | **Lightest cut in the entire mark** (0.6–0.8 × digit stroke) and the digits beside it are deeper, so it loses the contrast fight first. | [EVIDENCE for the weight; [INFERENCE] for the order |
| **25–40** | **2. The arrow.** Fletching barbs go first (shortest cuts), then the head's barbs, then the shaft — which breaks into dashes before it vanishes entirely. | **Shaft is a hairline** (0.3–0.5 × letter stroke). The barbs are shorter than the shaft, so they lose depth soonest. | [EVIDENCE for the weight; [INFERENCE] for the order |
| **35–55** | **3. The month dots.** They do not fade evenly — they go **shallow and merge**, so the count becomes unreadable *before* the dots disappear. A six-dot cluster reads as three blobs, then as one smear. | Small isolated pockets with the **worst area-to-perimeter ratio** in the mark; they both fill with flowed metal and lose depth. | [INFERENCE] |
| **45–65** | **4. The `Ó` acute accent.** It thins, loses its slant, and merges optically with the top of the `O` before disappearing. The `Ö`/`Ü` umlauts and the `Ł` bar go at the same point. | Short, detached, 0.9 × stroke weight, and sitting on the **outer edge of the mark band** where roll wear is worst. | [EVIDENCE for detachment and weight; [INFERENCE] for the order |
| **55–75** | **5. The periods and the hyphen.** Separators go. Word boundaries start to rely on spacing alone. | Same small-pocket problem as the dots, but larger and deeper, so later. | [INFERENCE] |
| **60–80** | **6. Counters begin to close.** Order within this stage: `8` upper → `9` → `8` lower → `P` → `R` → `0` → `O`. | Smallest enclosed counter closes first. | [EVIDENCE for relative counter sizes; [INFERENCE] for the order |
| **70–90** | **7. The `A` apex flat merges** into a single rounded cap. `K`'s node, `R`'s leg junction and `N`'s pulled-back diagonal corners all blob over. | Junctions have the most removed material in the least area, so they fillet fastest once radii grow. | [INFERENCE] |
| **85–100** | **8. Secondary-tier text goes.** Profile code and year (cut at 0.6–0.8 ×) fade well before the mill name (1.00 ×). The subject beam is at roughly this point: `HUTA KRÓL.` still reads clearly, `NP 28` is almost gone. | **The weight tiers of §0.3 were cut at different depths, so they die at different times.** | [EVIDENCE] |

**Two implementation notes:**

1. **The stages overlap deliberately.** Real marks never show a clean handover; at axis 35 the
   frame is gone, the arrow is half gone and the dots are just starting to merge. Overlapping
   the ranges is what makes it read as wear rather than as a slideshow.
2. **Wear is non-uniform along the line** (§4.10). The most convincing implementation applies a
   *gradient* of axis position across a set string — one end 20, the other end 80 — rather than
   one value for the whole line. The subject beam is direct evidence for this.

---

## 5. Extra-marks catalogue

Each entry gives the image it came from, the decode, and geometry as ratios (absolute
dimensions are unavailable — none of the photographs contains a scale). Numbers are collected
in §0.6–§0.9.

### 5.1 The arrow — rolling direction

**Found in:** `d6ef8378` (1934 and 1935 rails), `14feef56` (1937), `a0575d29` (1939).
Also on the 2018 Huta Kościuszko roll, in a simplified form.
**Absent from:** every beam in the set, and from the export `HUTA KROL ✕ 19xx` rails.

**Meaning [EVIDENCE]:** rolling direction. Polish forum, p. 14: *"Strzałka na szynie wskazuje
kierunek walcowania"* — the arrow shows the rolling direction. A second post adds that it points
toward **the head end of the ingot** (*strona głowy wlewka*), which is the metallurgically
inferior end, so the arrow is also a quality-orientation marker. The same source notes the
arrow **disappeared from Huta Kościuszko rails after 1945 and only returned in May 1970**, which
makes it a useful dating feature.

**Geometry [EVIDENCE — measured off the zooms of `14feef56` and `a0575d29`]:**

It is **a drawn archery arrow, not an arrow symbol.** Left to right:

1. **Nock and fletching.** Three swept-back barbs above the shaft and three below, paired, at
   roughly **35–45°** back from the shaft axis. Each barb is about **0.5–0.8 × cap height**
   long. They occupy the first ~20 % of the total length. The barbs read as a `⋙` at small
   sizes, which is how they get mistaken for a chevron glyph.
2. **Shaft.** A single straight **hairline**, weight roughly **0.3–0.5 × the letter stroke** —
   markedly lighter than the lettering. Sits at roughly mid-cap height, i.e. on the optical
   centreline of the text, not the baseline.
3. **Head.** Two short barbs forming an **open** arrowhead — not a filled triangle. Included
   angle roughly **20–25°**, so a narrow, shallow head. Head length roughly **1–1.5 × cap
   height**.

**Total length: very long — roughly 5–7 × cap height**, comparable to the width of
`HUTA KROL`. It is a substantial object in the line, not a terminal flourish.

On the 2018 roll the arrow has **lost the fletching**: it is a plain long shaft with a small
head. Worth building as two variants.

### 5.2 The big `✕` — Roman numeral month

**Found in:** `7425ad37` (`HUTA KROL. ✕ 1934`, Sperenberg military railway),
`7f1c6f92` (`HUTA KROL ✕ 1936`), `bd26aa93` / `e569bcea` (`H.K. 78 ✕ S.49`, 1978).

**Meaning [INFERENCE, well-supported — see §3.3]:** Roman numeral **X = October**, the
production month. Supported by the slot order matching the 2018 rolls (`HK 18 VII …`,
`HK 18 VIII …`), and by the general European convention of Roman-numeral months. **Flagged:**
a rival reading as an inspection or acceptance cross cannot be ruled out from this evidence.

**Geometry [EVIDENCE — measured off the zoom of `7f1c6f92`]:**

- **Height** ≈ the adjacent digits' cap height, possibly 2–5 % taller.
- **Width** ≈ **0.95–1.05 × height** — essentially square, so it is a *wide* `X` by normal type
  standards but not as wide as the `A`.
- **Crossing point at roughly 52–55 % of height** — **slightly above the optical centre**. The
  upper arms are therefore marginally shorter than the lower. This is the reverse of the
  type-design convention of putting the crossing slightly *below* centre for optical
  correction, and it is worth preserving as a signature.
- **Arms are equal weight**, both equal to the letter stroke. No thick/thin.
- **Arms are straight but visibly hand-wobbled** — neither is perfectly straight, and the two
  are not perfectly symmetrical about the crossing.
- **Terminals cut square and blunt**, with the usual corner radius. No overshoot past the
  crossing; the arms are four separate segments radiating from a rounded central node.
- There is a **visible rounded blob at the crossing** — the cutter cannot cut a clean four-way
  intersection. Preserve this: it is the same phenomenon as the `K` node.

### 5.3 The number in a rounded surround — the PKP works number

**Found in:** `d6ef8378` top (1934), `d6ef8378` bottom (1935), `14feef56` (1937),
`a0575d29` (1939), `72c294ea` (1950). Plus a circled `K` on `edd0798c` (1958).

**Meaning [EVIDENCE]:** the **works number assigned to the mill by the Polish Ministry of
Railways**. **Huta Królewska = 20.** Bankowa = 1, Częstochowa = 3, Huta Pokój = 22.
Source: [walzzeichen.de *Sonderzeichen*](https://walzzeichen.de/sonderzeichen/) and
[walzzeichen.de *Königshütte*](https://walzzeichen.de/walzzeichen-konigshutte-oder-k-h/).

**Wes remembered this correctly — it is `20`.**

**Two distinct forms, and the date decides which. [EVIDENCE]**

**Form 1 — the ring (1934, 1935, and again post-war).**

- An **oval ring**, slightly wider than tall, hugging the two digits.
- Ring stroke weight ≈ **0.7–0.9 × the digit stroke** — lighter than the digits.
- Clearance between digits and ring ≈ **0.4–0.6 × digit stroke** at the sides, tighter above
  and below.
- Digits inside are **smaller than the main line**, roughly **0.75–0.85 × cap height**.

**Form 2 — the elongated double frame (1937, 1939).**

This is the striking one, and it is documented:

> *"Der verwendete Rahmen für die Zahl '20' zur Kennzeichnung des Herstellerwerkes wurde
> kurzzeitig in den Jahren 1937 bis 1938 etwas verlängert. Danach kehrte man zum vorherigen
> Rahmen zurück."*
> — [walzzeichen.de, *Königshütte*](https://walzzeichen.de/walzzeichen-konigshutte-oder-k-h/)

Geometry, measured off the zooms of `14feef56` (1937) and `a0575d29` (1939):

- It is **not a stadium and not a plain rounded rectangle.** It is a **two-cell rounded
  rectangle**: an inner cell tight around `20`, and a second, **empty** cell to its right,
  sharing the dividing stroke.
- **Total width ≈ 2.2–2.5 × the inner cell width.** The empty right cell is slightly wider than
  the occupied left one.
- **Corner radius ≈ 0.3 × frame height** — noticeably rounded, but well short of a stadium.
- **Frame stroke weight ≈ 0.6–0.8 × digit stroke** — the lightest element in the whole mark
  apart from the arrow shaft. It is the first thing to vanish under wear (§4.12).
- **Clearance digits → inner frame ≈ 0.4 × digit stroke** at the sides, **≈ 0.3 ×** top and
  bottom. Tight.
- The dividing stroke between the cells is the **same weight as the outer frame**.

**[DISPUTED]:** walzzeichen.de dates the elongated frame to **1937–38 only**. Our 1939 rail
(`a0575d29`, `P.K.P. ⟦20⟧ … 1939 S.HUTA J.PIŁSUDSKI`) clearly still carries it. Either the
source's end date is a year early, or that roll had not yet been re-cut — which fits the
general lag argument in §3.4. Worth recording as an unresolved discrepancy.

**One digit vs two:** no single-digit example appears in our photographs. walzzeichen.de's
description of Huta Pokój's mark as `□22` implies the same frame style with the digits sized to
fit, and I would expect a one-digit code to keep the frame size and gain clearance rather than
shrink the frame. **[INFERENCE — untested, no evidence either way.]**

**Related: the circled `K`** on the 1958 Brazilian export rail (`edd0798c`) — a **true circle**,
ring weight ≈ 1.0 × letter stroke (heavier than the works-number frames), with generous
clearance, enclosing a `K` at ~0.6 × the surrounding cap height.

### 5.4 Everything else worth drawing

| Mark | Where | What it is | Geometry notes |
|---|---|---|---|
| **Month dots** | `d6ef8378` (1934, 1935), `14feef56` (1937), `a0575d29` (1939) | **Production month, counted 1–12.** A collector records `KRÓL. HUTA 1927 M ∷∷` with **12 dots = December** ([forum p. 62](https://forum.modelarstwo.info/threads/szyneczki-i.37551/page-62)) | Round dots, diameter ≈ **0.8–1.2 × stroke width**, in a staggered cluster rather than a line. Set after the works-number box or after the year. Huta Pokój grew its dots **around a small filled square** ([walzzeichen.de](https://walzzeichen.de/sonderzeichen/)) — a different mill's dialect, worth knowing. **The reason the count grows rather than using Roman numerals: material can be added to a roll, never removed.** See §2.4. |
| **`O/S` fraction** | `93a7d0fa` (1900), `f91f70a7` (1901) | **Oberschlesien** — the place mark, set as a diagonal fraction | Superscript `O` at ~0.55 × cap height sitting high; a **steep virgule** at ~60–65° from horizontal; subscript `S` at ~0.45 × cap height sitting low. Reads as `%` at a distance. A genuinely useful glyph to build. |
| **Period / full stop** | Everywhere | **Separator**, not punctuation | Round, baseline-seated, diameter ≈ **1.0–1.2 × stroke width**. Used between nearly every element: `P.K.P.`, `B.ST.`, `HUTA KROL.`, `1937 .`, `S .`. Generous space on both sides. |
| **Hyphen** | `d6ef8378` bottom (1935), `S-HUTA KROL` | Joining mark | Short, mid-height, same weight as the letters. Length ≈ 1 × stroke width — very short. |
| **Acute accent (`Ó`)** | Subject beam, `d6ef8378` | Polish diacritic | Short slanted bar, weight ≈ **0.9 × stroke**, angle ~**40–50°** from horizontal, **clearly detached** with a gap of ~0.5 × stroke, set right of the letter's centre. |
| **Umlaut (`Ö`, `Ü`)** | `93a7d0fa`, `f91f70a7`, `9d56e5cd` | German diacritic | Two short strokes (closer to short bars than round dots on the 1900/1901 beams), detached, matched spacing. |
| **`Ł` bar** | `a0575d29` (`PIŁSUDSKI`) | Polish diacritic | Short slanted bar crossing the stem at ~55 % cap height, at a shallower angle than the acute (~25–30°). |
| **Empty grade rectangle** | 2018 HK rolls | Modern **steel-grade line symbol** under EN 13674‑1 — holds long/short dashes | Plain rounded rectangle, light weight. Included here because it is the lineal descendant of the works-number box and shows how the convention evolved. |
| **Quotation marks around `S`** | Noted by walzzeichen.de, not visible in our photographs | Some mills rolled the weight-class letter **with its quote marks**: `"S"` | **[EVIDENCE — source only, no image]** Worth building the straight double quote for this reason alone. |

**Explicitly not found [EVIDENCE — negative result]:** no inspection stamps, no acceptance
marks, no commas, no colons, no parentheses, no ampersand, no degree sign, and no fractions
other than `O/S`. The `⋙` that looks like a chevron glyph in `14feef56` and `a0575d29` is the
**fletching of the arrow**, not a separate mark — confirmed at zoom.

---

## 6. Open questions and what the evidence cannot settle

Ranked by how much they would change the typeface.

1. **Is the `✕` the Roman month?** Strongly supported by slot order (§3.3) but not sourced, and
   weakened by two surviving export rails both reading October. *Resolution path:* find further
   `HUTA KRÓL`-era export rails with other Roman numerals in that position. Collector
   photographs on walzzeichen.de and the Polish forum are the place to look.

2. **`NP` or `№`?** I read `NP` (Normalprofil), from a full-height stem with a small high bowl.
   The reading is good but not certain, and the brief recorded `№`. *Resolution path:* a raking-
   light photograph of that glyph group, or any other Huta Królewska beam.

3. **Were letters ever set from inserts at this mill?** The evidence says cut directly (§2.4),
   but that evidence is a **2018** roll, eighty years after the subject beam. No interwar roll
   survives in the evidence. *Resolution path:* Muzeum Hutnictwa in Chorzów (opened 2021, on the
   Huta Królewska site) would be the obvious holder of period roll-shop material.

4. **Actual dimensions.** Every geometric figure in §0, §4 and §5 is a *ratio*, because no
   photograph contains a scale. The cap height / stroke / depth absolutes are extrapolated from
   a **modern** Polish rail spec (20–25 mm, 0.8–1.5 mm relief) and may not apply to a 1930s
   beam. *Resolution path:* one photograph of the subject beam with a rule in frame.

5. **The 1939 double frame.** Contradicts walzzeichen.de's 1937–38 window (§5.3).

6. **Roll life and re-cut interval.** No source found. The entire "fresh vs worn" axis, and the
   feature-death staging in §4.12, rest on mechanical reasoning plus visual comparison, not on
   documented roll-campaign data.

7. **The interwar Polish norm.** I could not find the PN norm number or text governing rail and
   beam marking in the 1930s. walzzeichen.de's statement that the works numbers were assigned by
   the Ministry of Railways is the closest thing to a documentary trail.

8. **Draft angle.** No source found for Walzzeichen draft specifically. The 5–10° figure is
   general tooling practice.

9. **Beam marking vs rail marking.** All the detailed sources — the norms, the collector
   literature, the forum — are about **rails**. The subject object is a **beam**, whose mark is
   far simpler (name + profile only, no year, no month, no works number). The process reasoning
   transfers cleanly; the grammar does not. Nobody appears to collect beam marks.

10. **`7540`** on the 1958 Brazilian export rail remains undecoded, per walzzeichen.de itself.

---

## Sources

- [de.wikipedia, *Walzzeichen*](https://de.wikipedia.org/wiki/Walzzeichen) — negative in the
  finishing pass; 2–3 m spacing; steel-process letters; EN 13674‑1 order
- [walzzeichen.de, *Sonderzeichen und Abkürzungen*](https://walzzeichen.de/sonderzeichen/) —
  PKP works numbers; `S`/`L`/`C` weight classes; `B.ST.`; month systems; the
  "a roll can be added to but not erased" argument
- [walzzeichen.de, *Walzzeichen: KÖNIGSHÜTTE oder K.H.*](https://walzzeichen.de/walzzeichen-konigshutte-oder-k-h/)
  — the full mark chronology; the 1937–38 elongated frame; `O/S` as a fraction
- [forum.modelarstwo.info, *Szyneczki i …*](https://forum.modelarstwo.info/threads/szyneczki-i.37551/)
  — pages [14](https://forum.modelarstwo.info/threads/szyneczki-i.37551/page-14),
  [17](https://forum.modelarstwo.info/threads/szyneczki-i.37551/page-17),
  [24](https://forum.modelarstwo.info/threads/szyneczki-i.37551/page-24),
  [62](https://forum.modelarstwo.info/threads/szyneczki-i.37551/page-62) — roll diameter
  850 mm; one mark per revolution; raised vs punched marking; photographs of the actual rolls
  and punch dies; arrow = rolling direction; dot calendars
- [transportszynowy.pl, *Rodzaje, charakterystyka i budowa szyn*](http://www.transportszynowy.pl/torytramszyny.php)
  — character height 20–25 mm, relief 0.8–1.5 mm, 4 m repeat; stamped marks 16 mm, 10° slant
- [PKP PLK, instrukcja Id‑106](https://www.plk-sa.pl/files/public/user_upload/pdf/Akty_prawne_i_przepisy/Instrukcje/Wydruk/Id/Id-106.pdf)
  — current raised-marking requirements
- [Lueger 1904, *Kalibrieren*](http://www.zeno.org/Lueger-1904/A/Kalibrieren) — finishing pass
  cut ~2 % oversize for shrinkage
- [Lueger 1904, *Normalprofile für Walzeisen*](http://www.zeno.org/Lueger-1904/A/Normalprofile+f%C3%BCr+Walzeisen)
  — profile number = section height in cm
- [en.wikipedia, *DIN 1451*](https://en.wikipedia.org/wiki/DIN_1451) and
  [DNB, *DIN 1451*](https://mediengeschichte.dnb.de/DBSMZBN/Content/EN/FontDesign/05-din-1415-en.html)
  — 1931 Vornorm, Ludwig Goller
- [pl.wikipedia, *Huta „Kościuszko"*](https://pl.wikipedia.org/wiki/Huta_%E2%80%9EKo%C5%9Bciuszko%E2%80%9D)
  and [fotopolska, Huta Królewska](https://fotopolska.eu/Chorzow/b279,Huta_Krolewska_Sp_z_oo,48,48.html)
  — 1935 renaming to Huta Piłsudskiego
- [stahlseite.de, Huta Królewska](http://www.stahlseite.de/krolewska.htm) — photo essay on the
  mill; no textual content on marks
- Nippon Steel and McGill sources cited inline in §2.6 for general hot-rolling temperatures

### The 13 supplied photographs, as catalogued

| File | Reading | Date | Carries |
|---|---|---|---|
| `431cf335…` | `HUTA KRÓL. NP 28` (beam) | 1934–38 | subject |
| `93a7d0fa…` | `KÖNIGSHÜTTE ᴼ⁄ₛ 1900 B.ST.` (beam) | 1900 | `O/S` fraction |
| `f91f70a7…` | `KÖNIGSHÜTTE ᴼ⁄ₛ 1901 B.ST.` (rail) | 1901 | `O/S` fraction |
| `9d56e5cd…` | `KÖNIGSHÜTTE 1941` | 1941 | occupation-era wording |
| `d6ef8378…` | `P.K.P. ⑳ 1934 ⋮ S. KRÓL.HUTA →` / `… 1935. S-HUTA KROL. →` | 1934, 1935 | ring frame, arrow, hyphen, the name swap |
| `14feef56…` | `P.K.P. ⟦20⟧ ⋮ 1937. S. HUTA KROL. ⋙———→` | 1937 | double frame, full arrow |
| `a0575d29…` | `P.K.P. ⟦20⟧ ⋮ 1939 S.HUTA J.PIŁSUDSKI ⋙———→` | 1939 | double frame, `Ł`, arrow |
| `7425ad37…` | `HUTA KROL. ✕ 1934` | 1934 | the `✕` |
| `7f1c6f92…` | `HUTA KROL ✕ 1936` | 1936 | the `✕` |
| `bd26aa93…` / `e569bcea…` (duplicates) | `H.K. 78 ✕ S.49 ——→` | 1978 | `✕` in the modern slot order |
| `72c294ea…` | `P.K.P. ⑳ 1950 ⋮ S. HUTA KOŚCIUSZKO.` | 1950 | `Ś`, `Z`, `C` |
| `edd0798c…` | `B.N.D.E. 7540 A.S.C.E. Ⓚ 58` | 1958 | circled `K`, `B`, `N`, `D`, `E` |
