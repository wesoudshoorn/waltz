"""Verify a Wrangler preview or public deployment against the local release."""
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'development-display'))
import release

# Cloudflare sometimes adds its analytics beacon just before the closing body.
# Accept that insertion only on HTML. Downloads always need an exact byte match.
BEACON = re.compile(
    rb'<script [^>]*src="https://static\.cloudflareinsights\.com/beacon\.min\.js[^"]*"'
    rb'[^>]*data-cf-beacon=[^>]*></script>\n?(?=</body>)'
)


def check(origin):
    def get(path, file=None, *, cache=None, mime=None, status=200):
        url = origin + '/' + path
        request = Request(url, headers={'User-Agent': 'Waltz-Works/1.0 release verification'})
        try:
            response = urlopen(request, timeout=20)
        except HTTPError as e:
            if e.code != status:
                raise
            response = e
        with response:
            source = release.dist / (file or path)
            body = response.read()
            if source.suffix == '.html':
                body = BEACON.sub(b'', body, count=1)
            if response.status != status or body != source.read_bytes():
                raise ValueError(f'{url} does not match the local release (HTTP {response.status})')
            headers = response.headers
            if cache and headers.get('Cache-Control') != cache:
                raise ValueError(f'{url} unexpected Cache-Control {headers.get("Cache-Control")}')
            if mime and (headers.get_content_type() != mime or headers.get_all('Access-Control-Allow-Origin') != ['*']):
                raise ValueError(f'{url} incorrect content type or cross-origin headers')
            return response.url

    immutable = 'public, max-age=31536000, immutable'
    daily = 'public, max-age=86400'
    revalidate = 'public, max-age=0, must-revalidate'
    get('', 'index.html', cache=revalidate)
    get('download', 'download.html', cache=revalidate)
    get('system.css', cache=revalidate)
    get('font-worker.js', cache=revalidate)
    get('film/share.jpg')
    get('missing-page-check', '404.html', status=404)
    for name in release.webfonts:
        get(name, cache=daily, mime='font/woff2')
        get(f'release/{release.version()}/{name}', cache=immutable, mime='font/woff2')
    get(release.font.name, cache=daily, mime='font/ttf')
    pack = release.archive() + '.zip'
    target = get('WaltzWorks-Display.zip', pack, cache=immutable, mime='application/zip')
    if target != origin + '/' + pack:
        raise ValueError(f'Unexpected ZIP redirect to {target}')
    print(f'{origin} verified Display {release.version()}, downloads, caching, CORS and 404.')


if __name__ == '__main__':
    failures = []
    for site in sys.argv[1:] or ['https://waltz.works', 'https://waltz-work.w-oudshoorn.workers.dev']:
        try:
            check(site.rstrip('/'))
        except (URLError, OSError, ValueError) as error:
            failures.append(f'{site} verification failed ({error})')
    if failures:
        sys.exit('\n'.join(failures))
