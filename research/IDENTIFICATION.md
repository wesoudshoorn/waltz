# What this lettering is

**Verdict: vernacular toolmaker lettering. Not a typeface.**
Confidence: **high** (≈90%) that no commercial or foundry face was involved;
**high** that the mark dates to **1934–1938**; **medium** on the exact year.

---

## The mark

The beam reads `HUTA KRÓL. N.P. 28`.

- `HUTA KRÓL.` — Huta Królewska, the Royal Ironworks at Chorzów, Upper Silesia
  (German *Königshütte*, founded 1797, Polish from 19 June 1922).
- `N.P. 28` — **Normalprofil 28**: the German standard beam profile, 280 mm high.
  Not `№ 28`. A Polish local-history source records `KÖNIGSHÜTTE N.P. 28` on
  beams from the same works, which confirms both the reading and the convention.

The German profile code survives into the Polish-administered era. That is
normal for Upper Silesia: the plant, the rolls and the norms stayed German-built
after the border moved.

## Dating: 1934–1938

[walzzeichen.de](https://walzzeichen.de/walzzeichen-konigshutte-oder-k-h/)
gives the mark sequence for this works, taken from rails:

| mark | period |
|---|---|
| `KÖNIGSHÜTTE` | 1843 – 1920s |
| `KRÓL. HUTA` | c. 1920s – 1934/35 |
| **`HUTA KRÓL`** | **from 1934/35** |
| `HUTA J. PIŁSUDSKI` | from 1938 |
| `KÖNIGSHÜTTE` | 1939 – 1944 (German occupation) |
| `HUTA KOŚCIUSZKO` | from 1945 |

The reference photographs confirm the swap directly: a 1934 rail reads
`S. KRÓL.HUTA`, a 1935 rail reads `S.HUTA KRÓL.`, and 1936 and 1937 rails read
`HUTA KRÓL`. By 1939 it is `S.HUTA J.PIŁSUDSKI`. So `HUTA KRÓL.` on a beam
places it in a **four-year window, 1934–1938**.

Caveat worth stating: the dated sequence is from **rails**. Beam marks are not
separately catalogued, so the beam's date is an inference from the name, not a
documented fact.

## Why it is not a typeface

A rolling mark is not printed. It is **cut in reverse, by hand, into the
hardened finishing roll** by a mill toolmaker, and then rolled hot into the
steel. Nobody set type. There was no foundry specimen on the bench.

That is also why hunting for a commercial match is the wrong question. The
interesting constraint is the medium, not the lineage.

### Ruled out, with reasons

| candidate | why not |
|---|---|
| **DIN 1451** (1931, from the Prussian railway's *Musterzeichnung IV 44*, 1905) | Right era, right engineering idiom, wrong shapes. DIN's `R` has a curved leg springing from the bowl; this `R` has a **straight leg kicking out from the bowl's base**. DIN's `K` is normally proportioned; this `K` is **0.58 of cap height, markedly narrow**. DIN's `U` has a true semicircular bowl; this `U` is a **flat-bottomed rounded rectangle**. DIN is a drawn norm with a constant letter-width grid — this mark's widths swing from 0.58 (`U`) to 0.83 (`T`). |
| **Akzidenz-Grotesk** (1896/98) and **Royal-Grotesk** | Both are foundry text faces with subtle stroke modulation, closed apertures and a spurred `G`. This mark is strictly monoline with open apertures and a barred, spurless `G`. Also: no mill was buying Berthold matrices to cut a roll. |
| **Venus / Breite halbfette Grotesk / 19th-c. Steinschrift** | Too heavy, and they carry the slight flaring at terminals that a punchcutter gives and a milling cutter cannot. |

### The closest honest relatives

The **Prussian railway's engineering lettering of 1905** (*Musterzeichnung IV
44*), which became DIN 1451 in 1931, and the equivalent Polish **PN** technical
lettering norms. The mark sits in that family's idiom — monoline, all caps,
open, built from straight strokes — without being any of them. A mill toolmaker
cutting a roll in 1935 Upper Silesia knew that idiom from every drawing on the
site, and approximated it with the tools in his hand.

---

## The real identity: what the manufacturing forces

This is the useful output of the research, and it drives every parameter in
`tools/params.py`.

| constraint | why | what it forces in the letterform |
|---|---|---|
| Cut with a **rotating milling cutter** of one diameter | one cutter, one width | **strict monoline.** No thick/thin, no flaring. |
| A **sharp internal corner is a stress riser** that cracks a hardened roll under rolling load, and traps scale | the roll is the expensive part | **a minimum internal radius everywhere.** Every join is filleted. This is the single most characteristic feature. |
| The cutter cannot cut a corner tighter than its own radius | geometry | **every "curve" is a straight run plus a corner radius.** `O` is a rounded rectangle, not an ellipse. `U` has a flat bottom. This is visible in the artefact and in every reference photo. |
| **Adjacent cuts weaken the roll face** between them | material between grooves | **wide letterspacing, and generous open counters.** |
| The roll **wears** over its service life, and hot scale fills the groove | thousands of passes | **terminals and joins round and spread over time.** Fresh roll: crisp. Worn roll: soft, swollen, filled. |

That last row is the variable axis. See `research/MEASUREMENTS.md`.

---

## Sources

- [walzzeichen.de — Walzzeichen: KÖNIGSHÜTTE (u.A.)](https://walzzeichen.de/walzzeichen-konigshutte-oder-k-h/) — mark sequence and dates
- [Muzeum Hutnictwa w Chorzowie — kalendarium](https://muzeumhutnictwa.pl/kalendarium-krolewska/) — plant naming history
- [Huta „Kościuszko", pl.wikipedia](https://pl.wikipedia.org/wiki/Huta_%E2%80%9EKo%C5%9Bciuszko%E2%80%9D)
- [Normalprofile für Walzeisen, Lueger 1904](http://www.zeno.org/Lueger-1904/A/Normalprofile+f%C3%BCr+Walzeisen) — the `N.P.` convention
- [Rolling mark (Walzzeichen)](https://de.zxc.wiki/wiki/Walzzeichen) — how marks are cut into rolls
- [HistoricBridges.org — Iron and Steel Brands](https://historicbridges.org/info/brands/) — mill-brand practice
- [DIN 1451, en.wikipedia](https://en.wikipedia.org/wiki/DIN_1451) and [Typography.Guru on DIN 1451](https://typography.guru/journal/traffic-sign-typefaces-din-1451-germany-r33/) — the 1905 *Musterzeichnung IV 44* lineage
- [Stahlseite — Huta Krolewska](http://www.stahlseite.de/krolewska.htm) — plant context
- Twelve reference photographs supplied by Wes, in `source/refs/`.
