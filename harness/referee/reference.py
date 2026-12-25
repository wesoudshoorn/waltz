"""Release 0.88, checked against checksums written here, not read from the repo."""
import hashlib, io, zipfile
from pathlib import Path

DIST = Path(__file__).resolve().parents[2] / 'dist'
# Copied from development-display/published.sha256 at 211a6e3. No published release may change.
PUBLISHED = {
    'WaltzWork-Display-0.81.ttf': '9d337fbd89b16904328c78bdbcb487f130181f950620ca0cb58f06c92d471ff3',
    'WaltzWork-Display-0.82.ttf': 'e4558bd4e81cfe42cc2624b135e03819c99f07a01350866c563fbc53693a4558',
    'WaltzWork-Display-0.83.ttf': '9234f701b076703ae5208cadf3603b28de5b956ef9c2316814e784d5c1824713',
    'WaltzWork-Display-0.84.ttf': 'ceaa8d1028833213e26c1d97449fb301ad7b3964e19771dac51fdb37dc0b43ba',
    'WaltzWork-Display-0.85.ttf': '83a38f51114a5c7ead2817c9cee3caedae32d34ac085b5b6ef525c77f3d39a09',
    'WaltzWork-Display-0.86.ttf': 'bef9b2bc65209a5a9364a5d3ea8b76557a685ec57b6274b7fb6b4e80b648298e',
    'WaltzWork-Display-0.87.ttf': 'c402a2f74b40b868a100fc176fb6cb4c0a88c67d8b25b4c0832277f72e3dab62',
    'WaltzWork-Display-0.88.ttf': '2030763bf50d511d929e86bc6d1c8790148525d45b2a3a16b7406c1625aabef5',
    'release/0.88/WaltzWork-Display.woff2': '68d7d45811541a9c8cec21b6e326e0dcfb3c204e97fd08843b05720478b346a8',
    'release/0.88/WaltzWork-Display-Latin.woff2': '3e5c6e49184f93601fb0781ccc5030f0ee3b1d71ed4216468712e16fbc6fb240',
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def published_problems(dist):
    """Published files under `dist` that are not what was published. Absent files are not listed."""
    out = []
    for name, want in PUBLISHED.items():
        if name.endswith('.ttf'):
            pack = dist / (name[:-4] + '.zip')
            if not pack.is_file():
                continue
            with zipfile.ZipFile(pack) as z:
                got = sha(z.read(name)) if name in z.namelist() else 'missing'
            label = f'{pack.name} → {name}'
        else:
            path = dist / name
            if not path.is_file():
                continue
            got, label = sha(path.read_bytes()), name
        if got != want:
            out.append(f'{label} is not the file that was published')
    return out


def load():
    name = 'WaltzWork-Display-0.88'
    with zipfile.ZipFile(DIST / (name + '.zip')) as z:
        data = z.read(name + '.ttf')
    if sha(data) != PUBLISHED[name + '.ttf']:
        raise SystemExit('referee: the 0.88 ZIP in dist/ is not the published release; nothing can be judged against it')
    return data
