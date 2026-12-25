"""The source construction: what each letter is supposed to look like.

harness/source/ holds a frozen copy of the drawing programs from the commit that
made 0.88 (main, 211a6e3). The referee never reads the candidate's copies, so a
rewritten generator cannot move the goalposts. From the drawings this module
rebuilds, independently of build.py, the outline and advance of any glyph at any
position, with no master borrowed from a neighbour.
"""
import hashlib, itertools, json, math, os, subprocess, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import geometry as G

ROOT = Path(__file__).resolve().parent.parent / 'source'
PINS = {
    'development-display/export.cjs': '338d938626918713e150e2f2185f67f7bf7589986ee0a05f1434d26a61888843',
    'development-display/mono.cjs': '309e2211d6be3bc11525c356004683dc0d0cd1fb2c5a6da1f2fdb5fdafea42d5',
    'dist/accents.js': 'd514a22706e29ad04dcf825c650c3fd49caaf45d69060158d008142c068934b1',
    'dist/clipper.js': '88110627a72ed55d3c082426422a3e3a427403190a2dfc2d98365e9406bc7866',
    'dist/geometry.js': 'ab1339f2ea1da7563a8a8986e655862a3e669dadb3099d538c22357311958d57',
    'dist/punctuation.js': 'be0edaad4100ee7c7c67a8e5df4308d8066d1df2a1dc13fdbc85b090d196eca4',
    'dist/specimen/display-forms.js': '4c7327e64d6b94cd99aae421dcc7d8bf27df578bfba13d542d82c497a3943cfa',
    'dist/specimen/proportions.js': '22ef50a90c948fceb7a7cb7bace252768fada85fb432ba7a297454bff4d94645',
}
# The masters, in build.py's order.
WEIGHTS = [400, 100, 200, 600, 800, 900, 950, 1000]
WIDTHS = [100, 80, 125]
GRID = list(itertools.product(WEIGHTS, WIDTHS))
MASTERS = [dict(wght=w, wdth=d, RNDS=r, XBAR=lift) for r, lift in [(50, 0), (0, 0), (60, 0), (50, 100)] for w, d in GRID]
DEFAULT = dict(wght=400, wdth=100, RNDS=50, HAND=0, XBAR=0, slnt=0)
QUAD = 8  # points per flattened cutter corner; these are a few units long
# posture.py: the small turn each sawn letter takes under hand setting.
ANGLES = dict(zip('AEFHIKLMNTVWXYZ', [-1.1, .9, -.85, 1.1, -1.4, .8, -1.1, .65, -.75, 1.35, -.8, .85, -1.15, .95, -.65]))
ANGLES.update({'Ł': ANGLES['L'], 'Ħ': ANGLES['H']})
LEAN = math.tan(math.radians(6))


def check_pins():
    for rel, want in PINS.items():
        got = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        if got != want:
            raise SystemExit(f'referee: harness/source/{rel} has been edited; the source construction is frozen')


def node_args(loc):
    n = lambda v: f'{v:g}'
    return n(loc['wght']), n(loc['wdth']), n(loc.get('RNDS', 50)), n(loc.get('XBAR', 0))


class Source:
    """Drawings are made on demand by Node and kept in .cache, one file per position."""

    def __init__(self, cmap):
        check_pins()
        self.cmap = dict(cmap)  # codepoint -> glyph name, taken from 0.88
        key = hashlib.sha256(''.join(sorted(PINS.values())).encode()).hexdigest()[:12]
        self.dir = G.CACHE / f'source-{key}'
        self.dir.mkdir(parents=True, exist_ok=True)
        self._loaded = {}
        self._scales = None
        self._wide = None
        self._names = None
        self._server = None
        self._drawn = {}

    # ---- running the frozen drawing programs
    def _run(self, script, args, name):
        out = self.dir / name
        if not out.exists():
            tmp = out.with_suffix(f'.{os.getpid()}.tmp')
            subprocess.run(['node', str(ROOT / 'development-display' / script), *args[:2], str(tmp), *args[2:]] if script == 'export.cjs'
                           else ['node', str(ROOT / 'development-display' / script), *args[:2], str(tmp), args[2]], check=True)
            os.replace(tmp, out)
        return out

    def _cut(self, loc):
        w, d, r, lift = node_args(loc)
        # Bowls and crossbar are separate drawings: the raised bar only redraws A E F H.
        return self._run('export.cjs', [w, d, r, lift], f'{w}-{d}-{r}-{lift}.json')

    def _mono(self, loc):
        w, d, _, lift = node_args(loc)
        return self._run('mono.cjs', [w, d, lift], f'mono-{w}-{d}-{lift}.json')

    def prepare(self, locations, jobs=8):
        """Draw every position needed, in parallel."""
        tasks = []
        for loc in locations:
            base = dict(loc, XBAR=0)
            tasks += [(self._cut, base), (self._mono, base)]
            lift = abs(loc.get('XBAR', 0))
            if lift:
                tasks += [(self._cut, dict(loc, XBAR=lift)), (self._mono, dict(loc, XBAR=lift))]
        unique = {(f.__name__, node_args(l)): (f, l) for f, l in tasks}
        with ThreadPoolExecutor(jobs) as pool:
            list(pool.map(lambda t: t[0](t[1]), unique.values()))

    def _json(self, path):
        if path not in self._loaded:
            if len(self._loaded) > 24:
                self._loaded.pop(next(iter(self._loaded)))
            self._loaded[path] = json.loads(path.read_text())
        return self._loaded[path]

    def _ask(self, args, keys):
        """Evaluate the drawing directly, in one long-lived Node process."""
        if self._server is None:
            self._server = subprocess.Popen(['node', str(ROOT / 'draw.cjs')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self._server.stdin.write(json.dumps(dict(args=args, keys=keys)) + '\n')
        self._server.stdin.flush()
        line = self._server.stdout.readline()
        if not line:
            raise RuntimeError(f'the drawing program failed at {args}')
        return json.loads(line)

    def _direct(self, args, key):
        known = self._drawn.get(args)
        if known is None:
            if len(self._drawn) > 40:
                self._drawn.pop(next(iter(self._drawn)))
            known = self._drawn[args] = dict(pitch=0, data={})
        if key not in known['data']:
            got = self._ask(list(args), [key])
            known['pitch'] = got['pitch']
            known['data'].update(got['data'])
        return known['data'][key], known['pitch']

    def want(self, names, loc):
        """Draw several glyphs at one position in a single request."""
        args = node_args(loc)
        if self.is_master(loc):
            return
        keys = sorted({self.names()[base] for base in (n[:-5] if n.endswith('.mono') else n for n in names) if base in self.names()})
        have = self._drawn.get(args, dict(data={}))['data']
        keys = [k for k in keys if k not in have]
        if keys:
            got = self._ask(list(args), keys)
            known = self._drawn.setdefault(args, dict(pitch=got['pitch'], data={}))
            known['pitch'] = got['pitch']
            known['data'].update(got['data'])

    def stroke(self, weight):
        """The drawing's stroke thickness t at a weight, in design units."""
        return self._ask([f'{weight:g}', '100', '50', '0'], [])['t']

    @staticmethod
    def is_master(loc):
        w, d, r, lift = loc.get('wght', 400), loc.get('wdth', 100), loc.get('RNDS', 50), loc.get('XBAR', 0)
        return w in WEIGHTS and d in WIDTHS and ((r in (0, 50, 60) and lift == 0) or (r == 50 and lift == 100))

    # ---- names
    def keyname(self, key):
        c, cut, v = key.rsplit('|', 2)
        base = self.cmap.get(ord(c)) if len(c) == 1 else 'OSFraction'
        return base and base + ('.beam' if cut == 'beam' else '') + ('.v' + v if v != '0' else '')

    def names(self):
        """{glyph name: source key} for everything the drawing programs make."""
        if self._names is None:
            data = self._json(self._cut(DEFAULT))
            out = {self.keyname(k): k for k in data}
            out.pop(None, None)
            # build.py draws K itself (kinsert.py), so the export is not K's source.
            for k in ('K', 'uni0136'):
                out.pop(k, None)
            self._names = out
        return self._names

    def covers(self, name):
        base = name[:-5] if name.endswith('.mono') else name
        return base in self.names()

    # ---- glyphs
    def _raw(self, name, loc):
        """(list of (n,3,2) corner arrays in font units, advance) for a proportional glyph."""
        key = self.names()[name]
        if self.is_master(loc):
            lift = loc.get('XBAR', 0)
            entry = self._json(self._cut(dict(loc, XBAR=0)))[key]
            if lift:
                entry = self._json(self._cut(dict(loc, XBAR=lift))).get(key, entry)
        else:
            entry, _ = self._direct(node_args(loc), key)
        rings = self._corners(entry)
        adv = round(entry['w'] * 10 + 114)
        if name == 'Q':
            adv += int(round(np.interp(loc['wght'], [100, 400, 800, 900, 1000], [12, 40, 60, 76, 92])))
        return rings, adv

    @staticmethod
    def _corners(entry):
        out = []
        for p in entry['p']:
            if len(p) < 3:
                continue
            r = np.array(p, dtype=np.float64).reshape(-1, 3, 2)
            r[:, :, 0] = r[:, :, 0] * 10 + 57
            r[:, :, 1] = 1000 - r[:, :, 1] * 10
            out.append(r)
        return out

    def _redrawn(self, name, loc):
        """(corners or None if the mono form is only a scaled copy, pitch). mono.cjs has no roundness."""
        key = self.names()[name]
        lift = loc.get('XBAR', 0)
        if self.redraws(name):
            record = self._json(self._mono(dict(loc, XBAR=0)))
            entry = record['data'][key]
            if lift:
                entry = self._json(self._mono(dict(loc, XBAR=lift)))['data'].get(key, entry)
            return self._corners(entry), record['pitch']
        if self.is_master(loc):
            return None, self._json(self._mono(dict(loc, XBAR=0)))['pitch']
        return None, self._direct(node_args(loc), key)[1]

    def prepare_mono(self, locations, names, jobs=8):
        """The redrawn mono forms can only come from mono.cjs; run it ahead, in parallel."""
        if not any(n.endswith('.mono') and self.redraws(n[:-5]) for n in names):
            return
        unique = {}
        for loc in locations:
            for lift in {0, loc.get('XBAR', 0)}:
                unique[node_args(dict(loc, XBAR=lift))[:2] + (lift,)] = dict(loc, XBAR=lift)
        with ThreadPoolExecutor(jobs) as pool:
            list(pool.map(self._mono, unique.values()))

    def redraws(self, base):
        if self._wide is None:
            self._wide = set(self._json(self._mono(DEFAULT))['data'])
        return self.names()[base] in self._wide

    def scale(self, base):
        """build.py's rule: one scale per glyph, the tightest fit over all 96 masters."""
        if self._scales is None:
            self.prepare(MASTERS)
            self._scales = {}
            path = self.dir / 'mono-scales.json'
            if path.exists():
                self._scales = json.loads(path.read_text())
            else:
                names = list(self.names())
                best = {n: 1.0 for n in names}
                for m in MASTERS:
                    pitch = self._json(self._mono(m))['pitch']
                    for n in names:
                        rings, _ = self._raw('arrowleft' if n in ('arrowright', 'uni27B3') else n, m)
                        x = np.concatenate([r[:, :, 0].ravel() for r in rings])
                        best[n] = min(best[n], (pitch - 44) / (round(x.max()) - round(x.min())))
                self._scales = {n: min(1.0, int(v * 16384) / 16384) for n, v in best.items()}
                tmp = path.with_suffix(f'.{os.getpid()}.tmp')
                tmp.write_text(json.dumps(self._scales))
                os.replace(tmp, path)
        return self._scales[base]

    def glyph(self, name, loc):
        """(rings, advance) as the source construction has it at `loc`."""
        loc = {**DEFAULT, **loc}
        if name.endswith('.mono'):
            base = name[:-5]
            corners, pitch = self._redrawn(base, loc)
            if corners is not None:
                x = np.concatenate([r[:, :, 0].ravel() for r in corners])
                shift = round((pitch - round(x.min()) - round(x.max())) / 2)
                corners = [r + np.array([shift, 0]) for r in corners]
            else:
                ref = 'arrowleft' if base in ('arrowright', 'uni27B3') else base
                raw, _ = self._raw(ref, loc)
                s = self.scale(base)
                sx = s if ref == base else -s
                x = np.concatenate([r[:, :, 0].ravel() for r in raw])
                move = np.array([(pitch - (round(x.min()) + round(x.max())) * sx) / 2, (1 - s) * 500])
                corners = [r * np.array([sx, s]) + move for r in raw]
            advance = pitch
        else:
            corners, advance = self._raw(name, loc)
        rings = [self._flatten(self._posture(r, name, advance, loc)) for r in corners]
        return rings, advance

    def _posture(self, r, name, advance, loc):
        hand, slnt = loc['HAND'] / 100, loc['slnt'] / 6
        if not hand and not slnt:
            return r
        out = r.copy()
        x, y = r[:, :, 0], r[:, :, 1]
        if slnt:
            out[:, :, 0] -= slnt * (y - 500) * LEAN
        if hand and not name.endswith('.mono'):
            c = next((chr(u) for u, n in self.cmap.items() if n == name.split('.')[0]), '')
            angle = math.radians(1.65 * ANGLES.get(unicodedata.normalize('NFD', c.upper())[0] if c else '', 0))
            out[:, :, 0] += hand * angle * (y - 500)
            out[:, :, 1] -= hand * angle * (x - advance / 2)
        return out

    @staticmethod
    def _flatten(r):
        """A cutter corner is a short quadratic a-c-z; straights join one corner to the next."""
        t = np.linspace(0, 1, QUAD)[None, :, None]
        a, c, z = r[:, 0:1], r[:, 1:2], r[:, 2:3]
        pts = ((1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * z).reshape(-1, 2)
        keep = np.ones(len(pts), dtype=bool)
        keep[1:] = np.abs(np.diff(pts, axis=0)).max(axis=1) > 1e-6
        return pts[keep]
