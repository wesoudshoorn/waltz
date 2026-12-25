"""Pictures a person can judge from: 0.88, the candidate, the source drawing, and a close-up."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import geometry as G

INK, PAPER, GREY, RED, GREEN, BLUE = (25, 25, 25), (255, 255, 255), (196, 196, 196), (214, 40, 40), (20, 140, 80), (60, 90, 200)
PANEL, HEAD, FOOT = 600, 120, 36
SS = 2  # drawn at twice the size and scaled down, for clean edges


def font(size):
    return ImageFont.load_default(size=size * SS)


class Frame:
    def __init__(self, draw, x0, y0, w, h, box):
        lo, hi = box
        scale = min(w / max(1, hi[0] - lo[0]), h / max(1, hi[1] - lo[1]))
        self.draw, self.scale = draw, scale
        self.dx = x0 + (w - (hi[0] - lo[0]) * scale) / 2 - lo[0] * scale
        self.dy = y0 + (h + (hi[1] - lo[1]) * scale) / 2 + lo[1] * scale

    def pts(self, ring):
        return [((self.dx + x * self.scale) * SS, (self.dy - y * self.scale) * SS) for x, y in ring]

    def fill(self, rings, colour=INK):
        shown = G.visible(rings)[0]
        order = sorted(shown, key=lambda r: -abs(G.area(r)))
        for i, r in enumerate(order):
            depth = sum(1 for q in order[:i] if G.inside(((r[0] + r[1]) / 2 + 0.01).tolist(), q))
            self.draw.polygon(self.pts(r), fill=PAPER if depth % 2 else colour)

    def line(self, rings, colour, width=2, dots=False):
        for r in rings:
            p = self.pts(r)
            self.draw.line(p + p[:1], fill=colour, width=width * SS, joint='curve')
            if dots:
                for x, y in p:
                    self.draw.ellipse((x - 3 * SS, y - 3 * SS, x + 3 * SS, y + 3 * SS), fill=colour)

    def rule(self, x, lo, hi, colour):
        self.draw.line(self.pts([(x, lo), (x, hi)]), fill=colour, width=SS)


def _clip(rings, centre, half):
    """Only the parts of each contour near the close-up, as open runs."""
    runs = []
    for r in rings:
        closed = np.vstack((r, r[:1]))
        a, b = closed[:-1], closed[1:]
        lo, hi = np.minimum(a, b), np.maximum(a, b)
        near = ((hi >= centre - half) & (lo <= centre + half)).all(axis=1)
        for i in np.nonzero(near)[0]:
            runs.append((a[i], b[i]))
    return runs


def panels(path, title, subtitle, ref, cand, src, adv, point, radius):
    """adv = (0.88 advance, candidate advance, source advance or None)."""
    columns = [('0.88 (shipped)', ref, adv[0]), ('candidate', cand, adv[1])]
    if src is not None:
        columns.append(('drawn directly here', src, adv[2]))
    width = PANEL * (len(columns) + 1)
    img = Image.new('RGB', (width * SS, (HEAD + PANEL + FOOT) * SS), PAPER)
    d = ImageDraw.Draw(img)
    d.text((20 * SS, 14 * SS), title, fill=INK, font=font(30))
    cut = subtitle.rfind(' ', 0, 190) if len(subtitle) > 190 else len(subtitle)
    d.text((20 * SS, 58 * SS), subtitle[:cut], fill=INK, font=font(19))
    d.text((20 * SS, 84 * SS), subtitle[cut:cut + 200].strip(), fill=INK, font=font(19))
    every = [r for _, rings, _ in columns for r in rings]
    if every:
        lo = np.min([r.min(axis=0) for r in every], axis=0)
        hi = np.max([r.max(axis=0) for r in every], axis=0)
        lo = np.minimum(lo, (0, 0))
        hi = np.maximum(hi, (max(a for _, _, a in columns if a is not None), 1000))
        for i, (name, rings, a) in enumerate(columns):
            f = Frame(d, i * PANEL + 30, HEAD + 40, PANEL - 60, PANEL - 70, (lo, hi))
            f.rule(0, lo[1], hi[1], BLUE)
            f.rule(a, lo[1], hi[1], BLUE)
            f.fill(rings)
            d.text(((i * PANEL + 20) * SS, HEAD * SS), f'{name} · advance {a}', fill=INK, font=font(20))
    # close-up
    x0 = len(columns) * PANEL
    centre = np.array(point)
    half = max(30.0, radius * 1.6)
    zoom = Image.new('RGB', (PANEL * SS, PANEL * SS), (250, 250, 247))
    z = ImageDraw.Draw(zoom)
    f = Frame(z, 0, 0, PANEL, PANEL, (centre - half, centre + half))
    for rings, colour, width_, dots in ((ref, (140, 140, 140), 5, True), (src or [], GREEN, 2, False), (cand, RED, 2, True)):
        for a, b in _clip(rings, centre, half * 1.5):
            p = f.pts([a, b])
            z.line(p, fill=colour, width=width_ * SS)
            if dots:
                for x, y in p:
                    k = (width_ + 1) * SS
                    z.ellipse((x - k, y - k, x + k, y + k), fill=colour)
    cx, cy = f.pts([centre])[0]
    z.ellipse((cx - 16 * SS, cy - 16 * SS, cx + 16 * SS, cy + 16 * SS), outline=INK, width=SS)
    img.paste(zoom, (x0 * SS, HEAD * SS))
    d = ImageDraw.Draw(img)
    d.text(((x0 + 14) * SS, (HEAD + 8) * SS), f'close-up, {2 * half:.0f} units wide', fill=INK, font=font(20))
    d.text((20 * SS, (HEAD + PANEL + 8) * SS), 'close-up: grey = 0.88, red = candidate' + (', green = drawn directly' if src is not None else '') +
           ' · blue rules = advance width', fill=INK, font=font(18))
    img.resize((width, HEAD + PANEL + FOOT), Image.LANCZOS).save(path, optimize=False)
