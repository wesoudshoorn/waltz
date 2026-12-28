"""Exercise browser downloads locally. Requires playwright, Chromium, fonttools and brotli.
Set WALTZ_BROWSER=chrome to use an installed Chrome instead of Playwright's Chromium."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import io

from fontTools.ttLib import TTFont
from playwright.sync_api import sync_playwright

dist = Path(__file__).resolve().parents[1] / 'dist'
source = TTFont(dist / 'WaltzWorks-Display.ttf')
all_chars = set(source.getBestCmap())
axes = [axis.axisTag for axis in source['fvar'].axes]
licence = (dist.parent / 'OFL.txt').read_bytes()
# The page shows a small letter once, as its capital. That holds while both are one drawing.
drawing = source.getBestCmap()
cells = [c for c in drawing if chr(c).strip() and not (chr(c).upper() != chr(c) and len(chr(c).upper()) == 1 and ord(chr(c).upper()) in drawing)]
for c in drawing:
    capital = chr(c).upper()
    if chr(c).strip() and c not in cells:
        assert drawing[c] == drawing[ord(capital)], f'{chr(c)} is not drawn as {capital}: the Download page hides it'


class Site(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=dist)

    def log_message(self, *args):
        pass


def download(page, selector):
    with page.expect_download() as event:
        page.click(selector)
    file = event.value
    path = Path(folder) / file.suggested_filename
    file.save_as(path)
    return path


def check(page, expected, variable, ext='woff2'):
    """The ZIP holds the font, its CSS for the web, and the licence. The font is also offered alone."""
    page.wait_for_selector('#get[href^="blob:"]')
    packed = download(page, '#get')
    path = download(page, '#font-only')
    font = TTFont(path)
    assert path.name.startswith('SteelCut-') and path.suffix == '.' + ext
    assert packed.name == path.stem + '.zip' and page.inner_text('#get').upper() == 'DOWNLOAD ZIP'
    with ZipFile(packed) as z:
        assert z.testzip() is None
        assert z.namelist() == [path.name] + ([path.stem + '.css'] if ext == 'woff2' else []) + ['OFL.txt']
        assert z.read(path.name) == path.read_bytes() and z.read('OFL.txt') == licence
        if ext == 'woff2':
            assert z.read(path.stem + '.css').decode() == page.text_content('#css') + '\n'
    assert page.evaluate('n=>WaltzFont.size(n)', packed.stat().st_size).lower() in page.inner_text('#fact-zip').lower()
    # What the page says it keeps is what the file holds.
    assert page.inner_text('#fact-characters') == str(len(expected))
    lit = page.locator('#glyphs span:not(.out)').evaluate_all('els=>els.map(e=>e.textContent.codePointAt(0))')
    assert set(lit) == expected & set(cells), 'the preview and the file differ'
    assert page.inner_text('#kept-note').upper().startswith(('ALL ' if expected == all_chars else '') + str(len(expected)))
    assert font.flavor == ('woff2' if ext == 'woff2' else None)
    assert page.inner_text('#size').lower() == page.evaluate('n=>WaltzFont.size(n)', path.stat().st_size).lower()
    assert set(font.getBestCmap()) == expected
    assert ('gvar' in font) == ('fvar' in font) == bool(variable)
    if variable:
        assert [a.axisTag for a in font['fvar'].axes] == variable
        assert any(font['gvar'].variations.values())
    for key in (0, 13, 14):
        assert font['name'].getDebugName(key) == source['name'].getDebugName(key)
    assert font['OS/2'].fsType == 0
    for record in font['name'].names:
        if record.nameID in (1, 3, 4, 6, 16):
            assert 'Waltz' not in record.toUnicode()
    family = font['name'].getDebugName(1)
    assert family == 'Steel Cut Display'
    if ext == 'woff2':
        css = page.text_content('#css')
        assert f'font-family: "{family}"' in css and f'./{path.name}"' in css
    else:
        assert page.is_hidden('#css-block')
    assert page.evaluate("""async () => {
        const face = new FontFace('Check', 'url(' + document.querySelector('#font-only').href + ')');
        return (await face.load()).status;
    }""") == 'loaded'
    if {75, 88} <= expected:
        features = {r.FeatureTag for r in font['GSUB'].table.FeatureList.FeatureRecord}
        assert {'ss14', 'ss15'} <= features
    print(path.name, len(expected), variable, path.stat().st_size)
    return font


with ThreadingHTTPServer(('127.0.0.1', 0), Site) as server, TemporaryDirectory() as folder, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}'
    browser = pw.chromium.launch(channel=os.environ.get('WALTZ_BROWSER'))
    page = browser.new_page(java_script_enabled=False)
    page.goto(url)
    page.click('.site-head .action')
    assert page.url == url + '/download.html'
    for selector in ['.originals [data-current]', '.originals .outline']:
        path = download(page, selector)
        assert path.read_bytes() == (dist / path.name).read_bytes()
    assert page.is_hidden('#need') and page.is_hidden('#builder')
    page.close()
    page = browser.new_page(viewport={'width': 1440, 'height': 940})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(url + '/playground.html?sample=kiln')
    page.click('[data-base=beam]')
    page.click('[data-letter=K] [data-option="1"]')
    page.click('[data-letter=X] [data-option="1"]')
    page.click('[data-letter=K] [data-option="0"]')
    for name, value in dict(wght=620, wdth=95, drift=40, bowl=20, xbar=-50, lean=3, tracking=4).items():
        page.locator('#' + name).evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input'))}", value)
    page.click('#this-style')
    font = check(page, all_chars, [])
    css = page.text_content('#css')
    assert '"ss14"' not in css and all(s in css for s in ['"ss15" 1', '"ss11" 1', '"HSET" 1', '0.04em', '620;', '95%;'])
    assert page.locator('.axis input').evaluate_all('els=>els.map(e=>+e.value)') == [620, 95, 20, 40, -50, 3]
    page.click('[data-format=ttf]')
    check(page, all_chars, [], 'ttf')
    # Back to every style: the release file as it is, and no Playground settings.
    page.click('#reset-styles')
    assert page.get_attribute('#get', 'href') == 'WaltzWorks-Display.ttf?v=' + page.evaluate("JSON.parse(document.querySelector('#choices').dataset.release).ttf.href.split('=')[1]")
    assert page.is_hidden('#font-only') and page.is_hidden('#reset-styles') and page.is_visible('#style-panel')
    assert page.locator('.axis [data-fix="0"][aria-pressed=true]').count() == len(axes)
    page.click('#fix-all')
    check(page, all_chars, [], 'ttf')
    page.click('#reset')
    assert 'Waltz Works Display' in page.text_content('#css') and page.is_hidden('#style-panel') and page.is_hidden('#reset')
    assert page.locator('#glyphs span').count() == len(cells) and page.locator('#glyphs .out').count() == 0
    # The first step: the whole typeface shows the release files, a smaller file the other three steps.
    page.click('[data-need=whole]')
    assert page.is_visible('.originals') and page.is_hidden('#builder')
    page.click('[data-need=smaller]')
    assert page.is_hidden('.originals') and page.is_visible('#builder')
    page.click('[data-scope=basic]')
    check(page, set(TTFont(dist / 'WaltzWorks-Display-Latin.woff2').getBestCmap()), axes)
    page.click('[data-scope=typed]')
    page.fill('#words', '🚂')
    page.wait_for_selector('.problem', state='attached')
    assert not page.get_attribute('#get', 'href')
    page.fill('#words', 'KxÉ7')
    wanted = set(map(ord, ' KkXxÉé7'))
    # Choosing styles fixes nothing by itself. Fix Width alone.
    page.click('[data-styles=choose]')
    assert page.text_content('#fact-axes').startswith('6 of 6')
    page.click('[data-axis=wdth] [data-fix="1"]')
    check(page, wanted, [a for a in axes if a != 'wdth'])
    page.click('[data-format=ttf]')
    check(page, wanted, [a for a in axes if a != 'wdth'], 'ttf')
    page.set_viewport_size({'width': 375, 'height': 812})
    page.goto(url + '/playground.html')
    page.click('.site-head .action')
    page.wait_for_selector('#need')
    assert page.url == url + '/download.html'
    # No width scrolls sideways: closed, and open with every control showing.
    for opened in (False, True):
        if opened:
            page.click('[data-need=smaller]')
            page.click('[data-scope=western]')
            page.click('[data-styles=choose]')
            page.click('#fix-all')
        for width in [320, 375, 768, 1024, 1440]:
            page.set_viewport_size({'width': width, 'height': 812})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), (width, opened)
        page.set_viewport_size({'width': 375, 'height': 812})
    page.wait_for_selector('#get[href^="blob:"]')
    with ZipFile(download(page, '#get')) as z:
        western = TTFont(io.BytesIO(z.read(z.namelist()[0])))
    assert 'fvar' not in western and {75, 88, 233, 8364} <= set(western.getBestCmap()) < all_chars
    assert not errors, errors
    browser.close()
    server.shutdown()
    print('Originals, Playground handoff, desktop and mobile downloads passed.')
