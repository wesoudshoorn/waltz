"""One font, asked for outlines, advances and pixels at any axis position."""
import io, re

import freetype
import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont

from . import geometry as G

DEFAULT = dict(wght=400, wdth=100, RNDS=50, HAND=0, XBAR=0, slnt=0)
HELPER = re.compile(r'(part|shared)\d+$')  # build.py's internal shared components: renumbered freely


class Font:
    def __init__(self, data):
        self.data = data
        self.tt = TTFont(io.BytesIO(data), recalcTimestamp=False, lazy=True)
        self.order = self.tt.getGlyphOrder()
        self.gid = {n: i for i, n in enumerate(self.order)}
        self.axes = [a.axisTag for a in self.tt['fvar'].axes]
        self.hb = hb.Font(hb.Face(data))
        self._at = None
        self._ft = None
        self._ft_at = None

    def names(self):
        return [n for n in self.order if not HELPER.match(n)]

    def at(self, loc):
        if loc != self._at:
            self.hb.set_variations({k: float(v) for k, v in loc.items() if k in self.axes})
            self._at = dict(loc)
        return self

    def outline(self, name):
        pen = G.Pen()
        self.hb.draw_glyph_with_pen(self.gid[name], pen)
        return pen.contours

    def advance(self, name):
        return self.hb.get_glyph_h_advance(self.gid[name])

    def bitmap(self, name, loc, size):
        """(coverage array, left, top) from FreeType, unhinted."""
        if self._ft is None:
            self._ft_file = io.BytesIO(self.data)
            self._ft = freetype.Face(self._ft_file)
        key = tuple(loc.get(a, DEFAULT.get(a, 0)) for a in self.axes), size
        if key != self._ft_at:
            self._ft.set_char_size(0, round(size * 64), 72, 72)
            self._ft.set_var_design_coords(key[0])
            self._ft_at = key
        self._ft.load_glyph(self.gid[name], freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_NO_BITMAP)
        slot = self._ft.glyph
        slot.render(freetype.FT_RENDER_MODE_NORMAL)
        b = slot.bitmap
        if not b.rows or not b.width:
            return np.zeros((0, 0), dtype=np.int16), 0, 0
        px = np.array(b.buffer, dtype=np.int16).reshape(b.rows, b.pitch)[:, :b.width]
        return px, slot.bitmap_left, slot.bitmap_top


def pixel_difference(a, b):
    """(largest coverage difference 0-255, summed difference in whole pixels) between
    two glyph bitmaps, placed by their origins."""
    (pa, la, ta), (pb, lb, tb) = a, b
    boxes = [(l, t, p) for p, l, t in (a, b) if p.size]
    if not boxes:
        return 0, 0.0
    left = min(l for l, _, _ in boxes)
    top = max(t for _, t, _ in boxes)
    width = max(l + p.shape[1] for l, _, p in boxes) - left
    height = top - min(t - p.shape[0] for _, t, p in boxes)
    canvas = np.zeros((height, width), dtype=np.int16)
    other = canvas.copy()
    for img, (p, l, t) in ((canvas, a), (other, b)):
        if p.size:
            img[top - t:top - t + p.shape[0], l - left:l - left + p.shape[1]] = p
    diff = np.abs(canvas - other)
    return int(diff.max()), round(float(diff.sum()) / 255, 1)
