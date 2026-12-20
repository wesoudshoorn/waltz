"""Proof of fit: the drawn letters laid over the rectified photograph.

This is the one image that shows whether the measurements were honoured. The
drawn string is set at the photo's own cap height on the photo's own baseline,
using the font's own advance widths, and nothing is nudged per letter — so any
drift between the red outline and the casting underneath is real.

    PYTHONPATH=tools ./.venv/bin/python tools/overlay.py [x0] [tracking]
"""
from __future__ import annotations

import json
import os
import sys

import cv2
import numpy as np

import build
import glyphs as G
from params import CAP, params_for, sidebearing

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Each word is placed at its own x, read off the rectified photograph. The
# gaps between words in a hand-cut mark are not a font metric — the toolmaker
# put the next word where it fitted — so forcing one tracking value across the
# whole line would only prove something about the photograph. Inside a word
# the pen runs on the font's own advances, untouched, and that is the part
# worth proving.
WORDS = [
    (35.0, ["H", "U", "T", "A"]),
    (1120.0, ["K", "R", "Oacute", "L", "period"]),
    (2262.0, ["N", "period", "P", "period"]),
    (3098.0, ["two", "eight"]),
]


def flatten(segs, n=12):
    pts = []
    for s in segs:
        if s[0] == "pt":
            pts.append(s[1])
        else:
            a, c1, c2, b = s[1], s[2], s[3], s[4]
            for i in range(n + 1):
                t = i / n
                u = 1 - t
                pts.append((u**3 * a[0] + 3 * u * u * t * c1[0]
                            + 3 * u * t * t * c2[0] + t**3 * b[0],
                            u**3 * a[1] + 3 * u * u * t * c1[1]
                            + 3 * u * t * t * c2[1] + t**3 * b[1]))
    return pts


def main():
    x0 = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
    track = float(sys.argv[2]) if len(sys.argv) > 2 else -4.0

    rect = json.load(open(os.path.join(HERE, "research", "rectify.json")))
    cap_px = (sum(rect["rect_baseline_y"]) / len(rect["rect_baseline_y"])
              - sum(rect["rect_capline_y"]) / len(rect["rect_capline_y"]))
    base_y = sum(rect["rect_baseline_y"]) / len(rect["rect_baseline_y"])
    scale = cap_px / CAP
    print(f"cap {cap_px:.1f}px  baseline y {base_y:.1f}  scale {scale:.4f}")

    img = cv2.imread(os.path.join(HERE, "research", "rectified.png"))
    img = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    img = cv2.convertScaleAbs(img, alpha=0.85, beta=30)
    over = img.copy()

    geo, p = build.draw_master(400, 55, 100)
    for wx, word in WORDS:
      pen_x = wx + x0
      for name in word:
        if name == "Oacute":
            # the composite only exists in the UFO; rebuild it here
            contours, adv = geo["O"]
            acc, aw = geo["acute"]
            dx = (adv - aw) / 2
            contours = list(contours) + [
                [(s[0],) + tuple((x + dx, y) for x, y in s[1:]) for s in c]
                for c in acc]
        else:
            contours, adv = geo[name]
        for segs in contours:
            pts = flatten(segs)
            poly = np.array([[pen_x + x * scale, base_y - y * scale]
                             for x, y in pts], dtype=np.int32)
            cv2.polylines(over, [poly], True, (40, 40, 235), 3, cv2.LINE_AA)
        pen_x += adv * scale + track

    # baseline and cap line, so the eye has something to judge against
    cv2.line(over, (0, int(base_y)), (over.shape[1], int(base_y)),
             (60, 190, 60), 1, cv2.LINE_AA)
    cv2.line(over, (0, int(base_y - cap_px)), (over.shape[1], int(base_y - cap_px)),
             (60, 190, 60), 1, cv2.LINE_AA)

    out = cv2.addWeighted(over, 0.85, img, 0.15, 0)
    path = os.path.join(HERE, "proof", "overlay.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cv2.imwrite(path, out)
    print("wrote", path, out.shape, "pen ended at", round(pen_x))


if __name__ == "__main__":
    main()
