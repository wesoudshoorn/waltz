"""Check the flat cuts of K and X in every shipped webfont and in the TTF: one by one, together, and in monospace.

Run with python development-display/test-features.py after build.py and web-release.py.
It shapes real text with the system HarfBuzz, as proof.py does.
"""
import ctypes as c, itertools, tempfile
from ctypes.util import find_library
from pathlib import Path
from fontTools.ttLib import TTFont

dist = Path(__file__).resolve().parent.parent / 'dist'
hb = c.CDLL(find_library('harfbuzz'))
P, I, U, S = c.c_void_p, c.c_int, c.c_uint, c.c_char_p
class Info(c.Structure): _fields_ = [(k, U) for k in ('glyph', 'mask', 'cluster', 'var1', 'var2')]
class Position(c.Structure): _fields_ = [(k, I) for k in ('advance', 'vertical', 'x', 'y', 'var')]
class Variation(c.Structure): _fields_ = [('tag', U), ('value', c.c_float)]
class Feature(c.Structure): _fields_ = [(k, U) for k in ('tag', 'value', 'start', 'end')]
def fn(name, result, *args):
    f = getattr(hb, 'hb_' + name); f.restype, f.argtypes = result, args; return f
def tag(t): return int.from_bytes(t.encode(), 'big')

def load(path):
    """HarfBuzz reads bare tables, so a webfont is unpacked first."""
    f = TTFont(path, recalcTimestamp=False); f.flavor = None
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / 'font.ttf'; f.save(out)
        data = out.read_bytes()
    keep = c.create_string_buffer(data, len(data))
    blob = fn('blob_create', P, P, U, I, P, P)(keep, len(data), 1, None, None)
    font = fn('font_create', P, P)(fn('face_create', P, P, U)(blob, 0)); fn('ot_font_set_funcs', None, P)(font)
    return f, font, keep

def shape(f, font, text, on):
    buf = fn('buffer_create', P)()
    fn('buffer_add_utf8', None, P, S, I, U, I)(buf, text.encode(), -1, 0, -1)
    fn('buffer_guess_segment_properties', None, P)(buf)
    fn('shape', None, P, P, P, U)(font, buf, (Feature * len(on))(*[Feature(tag(t), 1, 0, 2**32 - 1) for t in on]), len(on))
    n = U(); info = fn('buffer_get_glyph_infos', c.POINTER(Info), P, P)(buf, c.byref(n))
    pos = fn('buffer_get_glyph_positions', c.POINTER(Position), P, P)(buf, c.byref(n))
    names, wide = [f.getGlyphName(info[i].glyph) for i in range(n.value)], [pos[i].advance for i in range(n.value)]
    fn('buffer_destroy', None, P)(buf)
    return names, wide

NAMES = {'ss13': 'Flat-cut K and X', 'ss14': 'Flat-cut K', 'ss15': 'Flat-cut X'}
for file in ('WaltzWorks-Display.ttf', 'WaltzWorks-Display.woff', 'WaltzWorks-Display.woff2', 'WaltzWorks-Display-Latin.woff2'):
    f, font, keep = load(dist / file); cmap = f.getBestCmap(); order = set(f.getGlyphOrder())
    text = ''.join(ch for ch in 'KkĶķXxARVYZ18' if ord(ch) in cmap)
    assert ('Ķ' in text) != ('Latin' in file), file
    records = {(r.FeatureTag, f['name'].getDebugName(r.Feature.FeatureParams.UINameID)) for r in f['GSUB'].table.FeatureList.FeatureRecord if r.FeatureTag in NAMES}
    assert records == set(NAMES.items()), (file, records)
    cases = 0
    for weight, width in ((100, 80), (400, 100), (850, 90), (1000, 125)):
        fn('font_set_variations', None, P, P, U)(font, (Variation * 2)(Variation(tag('wght'), weight), Variation(tag('wdth'), width)), 2)
        seen = {}
        for beam, mono in itertools.product((0, 1), (0, 1)):
            for size in range(4):
                for flat in itertools.combinations(NAMES, size):
                    want = []
                    for ch in text:
                        g = cmap[ord(ch)]
                        if ch in 'KkĶķ' and {'ss13', 'ss14'} & set(flat) or ch in 'Xx' and {'ss13', 'ss15'} & set(flat): g += '.flat'
                        elif beam and g + '.beam' in order: g += '.beam'
                        want.append(g + '.mono' * mono)
                    # The order in which a page asks for the sets makes no difference.
                    for on in {flat, flat[::-1]}:
                        names, wide = shape(f, font, text, [*on, *['ss11'] * beam, *['ss12'] * mono])
                        assert names == want, (file, weight, width, on, beam, mono, names, want)
                        assert not mono or len(set(wide)) == 1, (file, on, wide)
                        # The same letters stand at the same distances, whichever sets chose them.
                        assert seen.setdefault(tuple(names), wide) == wide, (file, on, 'spacing')
                        cases += 1
    print('Passed', cases, 'cases of', text, 'in', file)
ui = TTFont(dist / 'WaltzWorks-UI.woff2')
assert not any('flat' in g for g in ui.getGlyphOrder()) and not {r.FeatureTag for r in ui['GSUB'].table.FeatureList.FeatureRecord} & set(NAMES)
print('The small UI cut has no flat letters and offers no flat sets')
