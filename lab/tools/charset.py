"""The character set, and how each glyph is made.

Lowercase decision — the font is CAPS-ONLY, with true SMALL CAPS in the
lowercase slots.

A rolled mill brand has no lowercase. There never was one and there is no
evidence to extrapolate from, so drawing one would be invention dressed as
revival. Small caps are what a period foundry actually did to extend a titling
alphabet, they keep the font usable when somebody types lowercase, and they are
drawn at 500/700 of cap with the stroke compensated — not scaled capitals.
`c2sc` and `smcp` expose them deliberately.
"""

UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITS = ["zero", "one", "two", "three", "four", "five",
          "six", "seven", "eight", "nine"]
DIGIT_CHARS = "0123456789"

MARKS = [
    ("space", 0x0020), ("exclam", 0x0021), ("quotedbl", 0x0022),
    ("percent", 0x0025), ("quotesingle", 0x0027), ("parenleft", 0x0028),
    ("parenright", 0x0029), ("asterisk", 0x002A), ("plus", 0x002B),
    ("comma", 0x002C), ("hyphen", 0x002D), ("period", 0x002E),
    ("slash", 0x002F), ("colon", 0x003A), ("semicolon", 0x003B),
    ("equal", 0x003D), ("question", 0x003F), ("bracketleft", 0x005B),
    ("backslash", 0x005C), ("bracketright", 0x005D), ("underscore", 0x005F),
    ("degree", 0x00B0), ("multiply", 0x00D7), ("guillemotleft", 0x00AB),
    ("guillemotright", 0x00BB), ("endash", 0x2013), ("emdash", 0x2014),
    ("minus", 0x2212), ("numero", 0x2116),
    # the rolling-direction arrow that closes every P.K.P. mark
    ("arrowright", 0x2192),
]

ACCENTS = ["acute", "grave", "dieresis", "dotaccent", "circumflex", "caron",
           "tilde", "breve", "ring", "ogonek", "cedilla"]

# base, accent, unicode(upper), unicode(lower)
# anchor: "top" centres over the cap, "bottom" under the baseline
COMPOSITES = [
    # Polish
    ("A", "ogonek", 0x0104, 0x0105, "bottom"),
    ("C", "acute", 0x0106, 0x0107, "top"),
    ("E", "ogonek", 0x0118, 0x0119, "bottom"),
    ("N", "acute", 0x0143, 0x0144, "top"),
    ("O", "acute", 0x00D3, 0x00F3, "top"),
    ("S", "acute", 0x015A, 0x015B, "top"),
    ("Z", "acute", 0x0179, 0x017A, "top"),
    ("Z", "dotaccent", 0x017B, 0x017C, "top"),
    # Latin-1 / common European
    ("A", "grave", 0x00C0, 0x00E0, "top"),
    ("A", "acute", 0x00C1, 0x00E1, "top"),
    ("A", "circumflex", 0x00C2, 0x00E2, "top"),
    ("A", "tilde", 0x00C3, 0x00E3, "top"),
    ("A", "dieresis", 0x00C4, 0x00E4, "top"),
    ("A", "ring", 0x00C5, 0x00E5, "top"),
    ("C", "cedilla", 0x00C7, 0x00E7, "bottom"),
    ("E", "grave", 0x00C8, 0x00E8, "top"),
    ("E", "acute", 0x00C9, 0x00E9, "top"),
    ("E", "circumflex", 0x00CA, 0x00EA, "top"),
    ("E", "dieresis", 0x00CB, 0x00EB, "top"),
    ("I", "grave", 0x00CC, 0x00EC, "top"),
    ("I", "acute", 0x00CD, 0x00ED, "top"),
    ("I", "circumflex", 0x00CE, 0x00EE, "top"),
    ("I", "dieresis", 0x00CF, 0x00EF, "top"),
    ("N", "tilde", 0x00D1, 0x00F1, "top"),
    ("O", "grave", 0x00D2, 0x00F2, "top"),
    ("O", "circumflex", 0x00D4, 0x00F4, "top"),
    ("O", "tilde", 0x00D5, 0x00F5, "top"),
    ("O", "dieresis", 0x00D6, 0x00F6, "top"),
    ("U", "grave", 0x00D9, 0x00F9, "top"),
    ("U", "acute", 0x00DA, 0x00FA, "top"),
    ("U", "circumflex", 0x00DB, 0x00FB, "top"),
    ("U", "dieresis", 0x00DC, 0x00FC, "top"),
    ("Y", "acute", 0x00DD, 0x00FD, "top"),
    ("S", "caron", 0x0160, 0x0161, "top"),
    ("Z", "caron", 0x017D, 0x017E, "top"),
    ("C", "caron", 0x010C, 0x010D, "top"),
    ("E", "caron", 0x011A, 0x011B, "top"),
    ("A", "breve", 0x0102, 0x0103, "top"),
    ("G", "breve", 0x011E, 0x011F, "top"),
    ("U", "ring", 0x016E, 0x016F, "top"),
]

# Ł is not a composite — the bar cuts THROUGH the stem, so it is drawn.
SPECIAL = [("Lslash", 0x0141), ("lslash.sc", 0x0142)]

LIGATURES = [
    # (name, components, feature, why)
    ("N_P", ["N", "P"], "dlig",
     "the artefact's own form: HUTA KRÓL. N.P. 28"),
    ("I_J", ["I", "J"], "dlig", "Dutch digraph"),
    ("K_R", ["K", "R"], "dlig",
     "the narrow K leaves a hole against R's stem"),
    ("K_A", ["K", "A"], "dlig", "narrow K against A's splayed left leg"),
    ("K_O", ["K", "O"], "dlig", "narrow K against a round"),
    ("L_A", ["L", "A"], "dlig", "L's foot under A's left leg"),
    ("L_T", ["L", "T"], "dlig", "L's foot under T's arm"),
    ("T_A", ["T", "A"], "dlig", "T's arm over A's left leg"),
    ("A_V", ["A", "V"], "dlig", "facing diagonals"),
    ("A_W", ["A", "W"], "dlig", "facing diagonals"),
]

# Kerning pairs, in units at cap 700. Class kerning plus these exceptions.
KERN_CLASSES = {
    "O": list("OQGCD0"),
    "L": ["L"],
    "T": ["T"],
    "A": ["A"],
    "V": list("VWY"),
    "F": list("FP"),
    "R": ["R"],
    "K": ["K"],
    "period": ["period", "comma"],
    "quote": ["quotesingle", "quotedbl"],
    "flat": list("HIMNEBDPRU"),
}
