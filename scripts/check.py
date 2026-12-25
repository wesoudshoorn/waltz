"""Check the checked-in static site before publishing. Requires only Python 3.10+."""
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit
from zipfile import BadZipFile, ZipFile

SITE = Path(__file__).resolve().parents[1] / 'dist'
MAX_FILES = 20_000
MAX_BYTES = 25 * 1024**2
sys.path.insert(0, str(SITE.parent / 'development-display'))
import release  # noqa: E402  The version is read from the font.

RELEASE = release.version()
FONT_HEADERS = {'.ttf': b'\0\1\0\0', '.woff': b'wOFF', '.woff2': b'wOF2'}
PRIVATE_FILE = re.compile(
    r'(^\.env(?:\.|$)|^\.dev\.vars(?:\.|$)|^\.npmrc$|^id_(?:rsa|ed25519|ecdsa)$|'
    r'\.(?:key|pem|p12|pfx|jks)$|^credentials\.json$)', re.I
)
CSS_URL = re.compile(r'''(?:url\(\s*|@import\s+)(?:["']([^"']+)["']|([^)"'\s]+))''', re.I)


def branch():
    """The branch being checked: CI names it, a checkout knows it."""
    import os
    import subprocess
    if os.environ.get('GITHUB_REF_NAME'):
        return os.environ['GITHUB_REF_NAME']
    try:
        return subprocess.run(['git', '-C', str(SITE), 'branch', '--show-current'], capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ''


def css_urls(css):
    for quoted, plain in CSS_URL.findall(re.sub(r'/\*.*?\*/', '', css, flags=re.S)):
        yield quoted or plain


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for name in ('src', 'href', 'poster', 'data-src'):
            if attrs.get(name):
                self.urls.append(attrs[name])
        if attrs.get('style'):
            self.urls.extend(css_urls(attrs['style']))
        if tag == 'meta' and attrs.get('property') == 'og:image':
            self.urls.append(urlsplit(attrs['content']).path)


def local_path(page, ref):
    url = urlsplit(ref)
    if url.scheme or url.netloc or not url.path:
        return None
    path = unquote(url.path)
    base = SITE if path.startswith('/') else page.parent
    dest = (base / path.lstrip('/')).resolve()
    if dest.is_dir():
        dest /= 'index.html'
    elif not dest.suffix and not dest.exists():
        dest = dest.with_suffix('.html')
    return dest


def check():
    errors = []
    files = set()
    for path in SITE.rglob('*'):
        rel = path.relative_to(SITE)
        if '.build' in rel.parts:
            continue
        if path.is_symlink() or path.name in ('.git', '.openai', '.wrangler') or PRIVATE_FILE.search(path.name):
            errors.append(f'{rel} must stay outside the public directory')
        elif path.is_file():
            files.add(path)
            if not 0 < path.stat().st_size <= MAX_BYTES:
                errors.append(f'{rel} is empty or exceeds the 25 MiB asset limit')
            if path.suffix in FONT_HEADERS:
                with path.open('rb') as font:
                    if font.read(4) != FONT_HEADERS[path.suffix]:
                        errors.append(f'{rel} has an invalid font header')
    if len(files) > MAX_FILES:
        errors.append(f'{len(files)} files exceeds the {MAX_FILES} asset limit')

    for name in ('index.html', 'WaltzWork-Display.ttf', 'WaltzWork-Display.woff2', 'WaltzWork-Display-Latin.woff2', 'WaltzWork-UI.woff2'):
        if SITE / name not in files:
            errors.append(f'Missing {name}')

    count = 0
    for path in sorted(files):
        if path.suffix not in ('.html', '.css', '.js', '.json', '.svg', '.vtt') and path.name not in ('_redirects', '_headers'):
            continue
        text = path.read_text(encoding='utf-8')
        rel = path.relative_to(SITE)
        if '.chatgpt.site' in text.lower():
            errors.append(f'{rel} still references the previous host')
        if 'data-unapproved' in text and branch() == 'main':
            errors.append(f'{rel} still shows wording its author has not approved. Use his words or remove the sentence.')
        if 'PRIVATE KEY-----' in text:
            errors.append(f'{rel} may contain an exposed private key')
        if path.suffix == '.html':
            parser = Links()
            parser.feed(text)
            refs = parser.urls
        elif path.suffix == '.css':
            refs = css_urls(text)
        else:
            continue
        for ref in refs:
            dest = local_path(path, ref)
            if dest is not None:
                count += 1
                if dest not in files:
                    errors.append(f'{rel} has a broken local reference to {ref}')

    # 0.85 supplies the original K contour used by the font build.
    for version in ('0.85', RELEASE):
        name = f'WaltzWork-Display-{version}'
        try:
            with ZipFile(SITE / (name + '.zip')) as archive:
                data = archive.read(name + '.ttf')
                if not data.startswith(FONT_HEADERS['.ttf']):
                    errors.append(f'{name}.zip contains an invalid TTF')
                if version == RELEASE and data != (SITE / 'WaltzWork-Display.ttf').read_bytes():
                    errors.append(f'{name}.zip differs from the downloadable TTF')
        except (OSError, KeyError, BadZipFile) as error:
            errors.append(f'Cannot check {name}.zip ({error})')

    # One version everywhere, releases never altered, generated files made from this font.
    errors.extend(release.problems())

    if errors:
        sys.exit('\n'.join(errors))
    print(f'Checked {len(files)} public files, {count} local references and the font releases.')


if __name__ == '__main__':
    check()
