"""Render glyphs straight from the cutter paths to a PNG, so they can be looked
at while the parameters are still being tuned — no font build in the loop."""
import math
import sys

import cv2
import numpy as np

import glyphs as G
import pen
from params import CAP, params_for

UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITS = ["zero", "one", "two", "three", "four", "five",
          "six", "seven", "eight", "nine"]
MARKS = ["period", "comma", "colon", "semicolon", "hyphen", "endash", "slash",
         "parenleft", "parenright", "bracketleft", "bracketright", "exclam",
         "question", "percent", "numero", "multiply", "quotedbl", "quotesingle",
         "plus", "minus", "equal", "asterisk", "degree", "guillemotleft",
         "guillemotright", "underscore"]
ACCENTS = ["acute", "grave", "dieresis", "dotaccent", "circumflex", "caron",
           "tilde", "breve", "ring", "ogonek", "cedilla"]


def flatten(segs, n=10):
    pts = []
    for s in segs:
        if s[0] == "pt":
            pts.append(s[1])
        else:
            if pts:
                pts.append(s[1])
            else:
                pts.append(s[1])
            a, c1, c2, b = s[1], s[2], s[3], s[4]
            for i in range(1, n + 1):
                t = i / n
                u = 1 - t
                pts.append((u**3 * a[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t**3 * b[0],
                            u**3 * a[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t**3 * b[1]))
    return pts


def glyph_contours(name, p):
    if name in UPPER:
        paths, extra, w = G.build(name, p)
    elif name in DIGITS:
        paths, extra, w = G.build(name, p)
    elif name in ACCENTS:
        paths, extra, w = G.build_accent(name, p)
    else:
        paths, extra, w = G.build_mark(name, p)
    width = p.sd if name in G.DIAGONALS else p.s
    return pen.cut(paths, width, p, extra=extra), w


def render(names, p, scale=0.14, pad=26, cols=13, title=""):
    cell_w = int(CAP * 1.25 * scale) + pad * 2
    cell_h = int(CAP * 1.65 * scale) + pad * 2
    rows = (len(names) + cols - 1) // cols
    img = np.full((rows * cell_h + 30, cols * cell_w, 3), 255, np.uint8)
    for i, name in enumerate(names):
        try:
            contours, w = glyph_contours(name, p)
        except Exception as e:                                   # noqa: BLE001
            print(f"  !! {name}: {e}")
            continue
        cx = (i % cols) * cell_w + pad
        cy = (i // cols) * cell_h + cell_h - pad
        polys = []
        for segs in contours:
            pts = flatten(segs)
            polys.append(np.array([[int(cx + x * scale), int(cy - y * scale)]
                                   for x, y in pts], np.int32))
        if polys:
            cv2.fillPoly(img, polys, (20, 20, 20), lineType=cv2.LINE_AA)
            # even-odd holes
            mask = np.zeros(img.shape[:2], np.uint8)
            cv2.fillPoly(mask, polys, 1, lineType=cv2.LINE_AA)
        # baseline + cap guides
        y0 = cy
        y1 = int(cy - CAP * scale)
        cv2.line(img, (cx - 6, y0), (cx + int(w * scale) + 6, y0), (210, 60, 60), 1)
        cv2.line(img, (cx - 6, y1), (cx + int(w * scale) + 6, y1), (210, 180, 180), 1)
        cv2.line(img, (cx + int(w * scale), y0 + 4), (cx + int(w * scale), y1), (190, 210, 230), 1)
    if title:
        cv2.putText(img, title, (8, img.shape[0] - 8), 0, 0.5, (0, 0, 0), 1)
    return img


def fill_eo(names, p, scale=0.16, pad=26, cols=13, title=""):
    """Render with correct even-odd holes using a per-glyph mask."""
    cell_w = int(CAP * 1.3 * scale) + pad * 2
    cell_h = int(CAP * 1.7 * scale) + pad * 2
    rows = (len(names) + cols - 1) // cols
    H, Wd = rows * cell_h + 34, cols * cell_w
    img = np.full((H, Wd, 3), 255, np.uint8)
    for i, name in enumerate(names):
        try:
            contours, w = glyph_contours(name, p)
        except Exception as e:                                   # noqa: BLE001
            print(f"  !! {name}: {e}")
            continue
        cx = (i % cols) * cell_w + pad
        cy = (i // cols) * cell_h + cell_h - pad
        sub = np.zeros((cell_h, cell_w), np.uint8)
        ox, oy = pad, cell_h - pad
        polys = [np.array([[int(ox + x * scale), int(oy - y * scale)]
                           for x, y in flatten(segs)], np.int32)
                 for segs in contours]
        polys = [q for q in polys if len(q) >= 3]
        for q in polys:                      # even-odd: XOR each contour in
            one = np.zeros_like(sub)
            cv2.fillPoly(one, [q], 255, lineType=cv2.LINE_8)
            sub = cv2.bitwise_xor(sub, one)
        y0, x0 = (i // cols) * cell_h, (i % cols) * cell_w
        region = img[y0:y0 + cell_h, x0:x0 + cell_w]
        region[sub > 0] = (25, 25, 25)
        cv2.line(img, (cx - 5, cy), (cx + int(w * scale) + 5, cy), (205, 70, 70), 1)
        cv2.line(img, (cx - 5, int(cy - CAP * scale)),
                 (cx + int(w * scale) + 5, int(cy - CAP * scale)), (225, 195, 195), 1)
        cv2.putText(img, name[:4], (cx, y0 + 12), 0, 0.33, (150, 150, 150), 1)
    if title:
        cv2.putText(img, title, (8, H - 8), 0, 0.5, (0, 0, 0), 1)
    return img


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "research/crops/preview.png"
    cast = float(sys.argv[2]) if len(sys.argv) > 2 else 55
    wght = float(sys.argv[3]) if len(sys.argv) > 3 else 400
    p = params_for(wght, cast)
    names = list(UPPER) + DIGITS + MARKS + ACCENTS
    img = fill_eo(names, p, title=f"wght {wght:.0f}  CAST {cast:.0f}")
    cv2.imwrite(out, img)
    print(out, img.shape)
